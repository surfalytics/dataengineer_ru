#!/usr/bin/env python3
"""Check that the code on a lecture page is the code in the files, and its output is real.

  python3 -I scripts/lecture-tools/check_code.py <page.md> <code dir> --prefix lec01 [--python <venv>/bin/python]

For every <code dir>/<prefix>_*.py, *.c and *.js: the file's text must be a block on the page
(```python, ```c, ```js), and the program's real output must be in a ```text block on the page.
C is compiled with clang, JS runs with node. A file with «не запускается: <причина>» in a comment in its
first 3 lines is not run; only its code is compared. Directive lines in a file (// stdin: 3, // args: Alice...)
set how it runs: see scripts/book-tools/check_code.py. The page may show the code without them.
Lines of a ```text block that start with "$ " show a command and are not compared.
Prints one line per file and exits 1 if any file differs. Run it after every edit of a page with code.
"""
import argparse
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "book-tools"))
from check_code import NOTRUN, missing_lines, run_file, strip_directives  # noqa: E402

FENCE = {".py": ("python", "py"), ".c": ("c",), ".js": ("js", "javascript")}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page")
    ap.add_argument("code_dir")
    ap.add_argument("--prefix", required=True, help="file prefix, e.g. lec01")
    ap.add_argument("--python", default=sys.executable, help="python of the venv with requirements.txt")
    a = ap.parse_args()

    text = pathlib.Path(a.page).read_text(encoding="utf-8")
    blocks = re.findall(r"^```(\w*)[^\n]*\n(.*?)^```", text, flags=re.S | re.M)
    outs = [b for lang, b in blocks if lang in ("text", "txt")]
    files = sorted(p for p in pathlib.Path(a.code_dir).glob(f"{a.prefix}_*") if p.suffix in FENCE)
    if not files:
        sys.exit(f"no {a.prefix}_*.py, .c or .js in {a.code_dir}")
    bad = 0
    for f in files:
        src = f.read_text(encoding="utf-8")
        shown = {s.rstrip("\n") + "\n" for s in (src, strip_directives(src))}   # with or without directive lines
        code_ok = any(b in shown for lang, b in blocks if lang in FENCE[f.suffix])
        head = "\n".join(strip_directives(src).splitlines()[:3]).lower()
        if NOTRUN.search(head):     # needs a GPU, a paid API, a library we do not install: the page says so
            print(f"{'ok  ' if code_ok else 'DIFF'}  {f.name}: code {'ok' if code_ok else 'not on page or changed'}, not run ({head.splitlines()[0][:60]})")
            bad += not code_ok
            continue
        r = run_file(f, runner=a.python, repeat=1)
        if r["status"] != "ok":
            print(f"FAIL  {f.name}: {r['detail']}")
            bad += 1
            continue
        res = r["stdout"]
        if r.get("varies") or not res.strip():
            out_ok = True
        else:   # the whole output is one text block (commands like "$ ./hello" may stand between lines)
            out_ok = any(not missing_lines(res, o) for o in outs)
        bad += not (code_ok and out_ok)
        print(f"{'ok  ' if code_ok and out_ok else 'DIFF'}  {f.name}: code {'ok' if code_ok else 'not on page or changed'}, "
              f"output {'ok' if out_ok else 'not on page or changed'}{' (varies: not compared)' if r.get('varies') else ''}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
