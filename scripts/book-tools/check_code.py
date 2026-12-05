#!/usr/bin/env python3
"""Check the code blocks of a summary page without an LLM: run them and compare their output with the page.

  check_code.py <page.md> --code-dir scripts/<book>-code [--runner CMD] [--sql-runner CMD] [--cc clang] [--repeat 2] [--json]

What it does, block by block (in page order):
- ```python, ```c, ```js: finds the file in --code-dir (.py, .c, .js) that the block equals (exact)
  or is cut from (excerpt: at least 80% of the block's code lines are in the file).
  Python runs with --runner (default: python3), --repeat times with different PYTHONHASHSEED values.
  C is compiled with --cc (default: clang -std=c17 -Wall -Werror -O0 ... -lm) and the program runs
  --repeat times. JavaScript runs with node. The output must be the same each time.
  The ```text block right under it must be part of the real output: each of its lines must be in
  the output ("..." lines are skipped, so a page may show a cut; lines that start with "$ " show
  a command, like "$ ./hello", and are skipped too).
  A code block that matches no file is "unmatched": an agent has to check it.
- ```sql: all sql blocks run in order in one DuckDB session (duckdb CLI). The ```text block under
  a sql block must be part of that block's output.
  With --sql-runner CMD (for example scripts/trino-code/trino-sql), each sql block goes to CMD on
  stdin instead, one call per block, in page order. The first failing block stops the run.
- A code block with "# не запускается: <причина>" (or "// не запускается: ...", or
  "-- не запускается: ..." in sql) in its first 3 lines: "notrun", not a problem. A marked sql
  block is not sent to DuckDB (MySQL or PostgreSQL syntax, triggers, GRANT).
- Other languages (bash, html, css, yaml, scala...): counted as "other", not run.

A file can set how it runs with directive lines, usually at the top ("#" in Python, "//" in C and JS):
  # runner-env: SPARK_IMAGE=learning-spark:4.2.0-delta   environment variable for the run
  // stdin: 3                one line of input; several stdin lines give several input lines
  // args: Alice Bob         command-line arguments
  // exit: 1                 the expected exit code (default 0), or "any"
  // cflags: -fsanitize=address -g    extra compiler flags (C)
  // file: hello.c           the file name the compiler sees, so its messages say hello.c (C)
  // expect: compile-error   the code must NOT compile; the compiler message is the output (C)
  // output: varies          the output differs between runs (addresses, garbage values):
                             run once, check the exit code, do not compare the output
The page shows the code without these lines: a block may equal the file with or without them.
C is compiled without them, so compiler messages give the line numbers of the code on the page.
The Python runner gets "-E -s <script> [args]" (it must accept python3 arguments): like -I, it ignores
PYTHON* variables and the user site-packages, but the script's folder stays importable, as with "python3 file.py".
C and JS programs run in an empty temp folder, so files they write do not land in the repo.
C and JS output = stdout + stderr. Python output = stdout.

Exit code 0 when no block is diff, error, unstable or unmatched.
"""
import argparse
import json
import os
import pathlib
import re
import shlex
import subprocess
import sys
import tempfile

FENCE = re.compile(r"^```(\w*)[^\n]*\n(.*?)^```", re.S | re.M)
SKIP = {"...", "…", "[...]"}
# a block that cannot run here says so in a comment in its first 3 lines
NOTRUN = re.compile(r"(#|//|--).*(не запускается|не запускаем|not run)")
# code fence language -> file suffix in the code dir
LANG = {"python": ".py", "py": ".py", "c": ".c", "js": ".js", "javascript": ".js"}
OUTPUT_OF = set(LANG) | {"sql"}
CFLAGS = ["-std=c17", "-Wall", "-Werror", "-O0"]
HEADER = re.compile(r"^\s*(?:#|//)\s*(runner-env|stdin|args|exit|cflags|file|expect|output):\s?(.*?)\s*$")


def blocks(text):
    out = []
    for m in FENCE.finditer(text):
        out.append({"lang": m.group(1).lower(), "body": m.group(2), "line": text.count("\n", 0, m.start()) + 1,
                    "start": m.start(), "end": m.end()})
    # the output block is the next block, if it is ```text and only prose (no other code) lies between
    for i, b in enumerate(out):
        b["out"] = None
        if b["lang"] in OUTPUT_OF and i + 1 < len(out) and out[i + 1]["lang"] in ("text", "txt", ""):
            b["out"] = out[i + 1]
    return out


def code_lines(s, suffix=".py"):
    """Code lines without comments and extra spaces, so a page excerpt matches its file."""
    out = []
    for l in s.splitlines():
        if suffix == ".py":
            l = re.sub(r"\s+#\s.*$", "", l).strip()      # inline comment: code  # text
            if l.startswith("#"):
                continue
        else:                                            # C, JS: // and one-line /* */ comments; #include stays
            l = re.sub(r"/\*.*?\*/", "", l)
            l = re.sub(r"(^|\s)//.*$", "", l).strip()
        if l:
            out.append(re.sub(r"\s+", " ", l))
    return out


def find_script(body, scripts, suffix=".py", min_share=0.8):
    """exact: same text; excerpt: at least min_share of the block's code lines are in one file."""
    scripts = {p: s for p, s in scripts.items() if p.suffix == suffix}
    want = body.strip()
    for p, src in scripts.items():
        if want in (src.strip(), strip_directives(src).strip()):
            return p, "exact"
    lines = code_lines(body, suffix)
    if not lines:
        return None, None
    best, share = None, 0.0
    for p, src in scripts.items():
        have = set(code_lines(src, suffix))
        s = sum(l in have for l in lines) / len(lines)
        if s > share:
            best, share = p, s
    return (best, "excerpt") if share >= min_share else (None, None)


BOX = re.compile(r"[│┃|┌┐└┘├┤┬┴┼─═╞╡╪+]")


def cells(line):
    """Table row as cells: the same row in box, column or '|' format gives the same cells."""
    return " ".join(BOX.sub(" ", line).split())


def missing_lines(expected, actual):
    have = {cells(l) for l in actual.splitlines()}
    miss = []
    for l in expected.splitlines():
        c = cells(l)
        if not c or l.strip() in SKIP or l.startswith("$ "):
            continue
        if c not in have:
            miss.append(l.rstrip())
    return miss


def strip_directives(src):
    """The code as the page shows it: without directive lines and the blank lines right after them."""
    lines = [l for l in src.splitlines(keepends=True) if not HEADER.match(l)]
    return "".join(lines).lstrip("\n")


def headers(src):
    """Run settings from the directive lines of a file (see the module docstring)."""
    h = {"env": {}, "stdin": [], "args": [], "exit": "0", "cflags": [], "file": "", "expect": "", "output": ""}
    for l in src.splitlines():
        m = HEADER.match(l)
        if not m:
            continue
        k, v = m.groups()
        if k == "runner-env":
            kv = re.match(r"(\w+)=(\S+)", v)
            if kv:
                h["env"][kv.group(1)] = kv.group(2)
        elif k == "stdin":
            h["stdin"].append(v)
        elif k in ("args", "cflags"):
            h[k] += shlex.split(v)
        else:
            h[k] = v
    return h


def _exit_ok(code, want):
    return want == "any" or code == int(want)


def _last(s, default):
    return (s.strip().splitlines() or [default])[-1][:300]


def run_file(path, runner="python3", repeat=2, timeout=600, cc="clang"):
    """Run one .py, .c or .js file as the page check does. Returns {status, detail?, stdout?, varies?}."""
    path = pathlib.Path(path)
    src = path.read_text(encoding="utf-8")
    h = headers(src)
    stdin = "".join(x + "\n" for x in h["stdin"])     # empty input = EOF, so a program never waits for a keyboard
    varies = h["output"] == "varies"
    with tempfile.TemporaryDirectory() as tmp:
        cwd = tmp
        if path.suffix == ".c":
            name = h["file"] or path.name
            pathlib.Path(tmp, name).write_text(strip_directives(src), encoding="utf-8")
            exe = os.path.join(tmp, "prog")
            try:
                c = subprocess.run([*shlex.split(cc), *CFLAGS, *h["cflags"], "-o", exe, name, "-lm"],
                                   cwd=tmp, capture_output=True, text=True, timeout=timeout)
            except FileNotFoundError:
                return {"status": "error", "detail": f"compiler not found: {cc}"}
            if h["expect"] == "compile-error":
                if c.returncode == 0:
                    return {"status": "error", "detail": "it compiled, but the header says expect: compile-error"}
                return {"status": "ok", "stdout": c.stderr}
            if c.returncode != 0:
                err = [l for l in c.stderr.splitlines() if "error" in l] or c.stderr.splitlines() or ["compile failed"]
                return {"status": "error", "detail": "compile: " + err[0][:300]}
            cmd = [exe, *h["args"]]
        elif path.suffix == ".js":
            cmd = ["node", str(path.resolve()), *h["args"]]
        else:
            cmd, cwd = shlex.split(runner) + ["-E", "-s", str(path), *h["args"]], None
        outs = []
        for seed in range(1, (1 if varies else repeat) + 1):
            env = {**os.environ, **h["env"], "PYTHONHASHSEED": str(seed * 7919)}
            try:
                r = subprocess.run(cmd, input=stdin, capture_output=True, text=True, env=env, timeout=timeout, cwd=cwd)
            except subprocess.TimeoutExpired:
                return {"status": "error", "detail": f"timeout {timeout}s"}
            if not _exit_ok(r.returncode, h["exit"]):
                return {"status": "error", "detail": f"exit {r.returncode}: " + _last(r.stderr, "no stderr")}
            outs.append(r.stdout if path.suffix == ".py" else r.stdout + r.stderr)
    if any(o != outs[0] for o in outs[1:]):
        return {"status": "unstable", "detail": "output differs between runs", "stdout": outs[0]}
    return {"status": "ok", "stdout": outs[0], "varies": varies}


def run_sql(sql_blocks, runner=None):
    """Run sql blocks in one session; return the output of each block (or an error)."""
    if runner:
        res = {}
        for i, b in enumerate(sql_blocks):
            r = subprocess.run(shlex.split(runner), input=b["body"], text=True, capture_output=True)
            if r.returncode != 0:
                return res, (r.stderr or r.stdout).strip()
            res[i] = r.stdout
        return res, ""
    script = ""
    for i, b in enumerate(sql_blocks):
        script += f"\n.print @@BLOCK {i}@@\n" + b["body"]
    script += "\n.print @@END@@\n"
    r = subprocess.run(["duckdb", "-bail", ":memory:"], input=script, text=True, capture_output=True)
    parts = re.split(r"^@@BLOCK (\d+)@@$", r.stdout, flags=re.M)
    res = {int(parts[k]): parts[k + 1].replace("@@END@@", "") for k in range(1, len(parts) - 1, 2)}
    err = r.stderr.strip() if r.returncode != 0 else ""
    return res, err


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page")
    ap.add_argument("--code-dir", required=True)
    ap.add_argument("--runner", default="python3")
    ap.add_argument("--sql-runner", default=None, help="command that runs SQL from stdin (default: duckdb)")
    ap.add_argument("--cc", default="clang")
    ap.add_argument("--repeat", type=int, default=2)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    page = pathlib.Path(a.page)
    text = page.read_text(encoding="utf-8")
    code_dir = pathlib.Path(a.code_dir)
    scripts = {p: p.read_text(encoding="utf-8") for p in sorted(code_dir.glob("*"))
               if p.suffix in (".py", ".c", ".js")}
    bl = blocks(text)

    results, runs = [], {}
    # A sql block marked "-- не запускается" in its first lines is not run (MySQL, PostgreSQL, triggers).
    skip_sql = lambda b: NOTRUN.search("\n".join(b["body"].splitlines()[:3]).lower())
    sql_bl = [b for b in bl if b["lang"] == "sql" and not skip_sql(b)]
    sql_out, sql_err = run_sql(sql_bl, a.sql_runner) if sql_bl else ({}, "")
    for b in bl:
        if b["lang"] in ("text", "txt", "") or any(b is x["out"] for x in bl if x["out"]):
            continue
        r = {"line": b["line"], "lang": b["lang"] or "none"}
        if b["lang"] in LANG:
            path, how = find_script(b["body"], scripts, LANG[b["lang"]])
            head = "\n".join(b["body"].splitlines()[:3]).lower()
            if NOTRUN.search(head):
                r.update(status="notrun", detail=head.splitlines()[0][:120])
            elif not path:
                r.update(status="unmatched", detail=f"no {LANG[b['lang']]} file in code dir has this code")
            else:
                r.update(script=str(path), match=how)
                if path not in runs:
                    runs[path] = run_file(path, a.runner, a.repeat, a.timeout, a.cc)
                run = runs[path]
                r["status"] = run["status"]
                if run["status"] in ("error", "unstable"):
                    r["detail"] = run["detail"]
                elif b["out"] and not run.get("varies"):
                    miss = missing_lines(b["out"]["body"], run["stdout"])
                    if miss:
                        r.update(status="diff", detail=f"{len(miss)} output lines not in real output, first: {miss[0][:120]}")
        elif b["lang"] == "sql" and skip_sql(b):
            r.update(status="notrun", detail=b["body"].splitlines()[0][:120])
        elif b["lang"] == "sql":
            i = sql_bl.index(b)
            if i not in sql_out:
                r.update(status="error", detail=(sql_err.splitlines() or ["sql did not run"])[-1][:300])
            else:
                r["status"] = "ok"
                if b["out"]:
                    miss = missing_lines(b["out"]["body"], sql_out[i])
                    if miss:
                        r.update(status="diff", detail=f"{len(miss)} output lines not in real output, first: {miss[0][:120]}")
        else:
            r["status"] = "other"
        results.append(r)

    prefix = re.match(r"(\d+)-", page.name)
    unused = []
    if prefix:
        used = {pathlib.Path(r["script"]) for r in results if r.get("script")}
        unused = [str(p) for p in scripts if re.match(rf"(ch|lec){prefix.group(1)}_", p.name) and p not in used]
    count = {}
    for r in results:
        count[r["status"]] = count.get(r["status"], 0) + 1
    bad = [r for r in results if r["status"] in ("diff", "error", "unstable", "unmatched")]
    summary = {"page": str(page), "blocks": len(results), "count": count, "problems": bad, "unusedScripts": unused}
    if a.json:
        print(json.dumps(summary, ensure_ascii=False))
    else:
        for r in bad:
            print(f"{r['status'].upper():9} L{r['line']} {r['lang']} {r.get('script', '')} {r.get('detail', '')}")
        for u in unused:
            print(f"INFO      script not used on the page: {u}")
        print("-- " + ", ".join(f"{v} {k}" for k, v in sorted(count.items())))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
