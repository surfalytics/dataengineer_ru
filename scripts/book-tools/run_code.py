#!/usr/bin/env python3
"""Run code files the way the page check runs them, and print their real output to paste on the page.

  python3 -I scripts/book-tools/run_code.py [-n 2] [--python <venv>/bin/python] <file> [<file> ...]

Takes .py, .c and .js files. C is compiled with clang (-std=c17 -Wall -Werror -O0 -lm), JS runs with node.
Header lines in the first 15 lines of a file set stdin, args, the exit code, compiler flags and more:
see scripts/book-tools/check_code.py. Each file runs -n times (default 2) and must give the same output.

Output per file:
  === <file>: ok (same x2)          then the real output
  === <file>: error: <detail>
Exit code 1 if any file fails or its output differs between runs.
"""
import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check_code import run_file  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("-n", type=int, default=2, help="runs per file (default 2)")
    ap.add_argument("--python", default=sys.executable, help="python for .py files (a venv python)")
    ap.add_argument("--cc", default="clang")
    a = ap.parse_args()
    bad = 0
    for f in a.files:
        if not f.endswith((".py", ".c", ".js")):
            continue        # a glob like lec01_* can catch data files
        r = run_file(f, runner=a.python, repeat=a.n, cc=a.cc)
        if r["status"] == "ok":
            note = "output varies: ran once, not compared" if r.get("varies") else f"same x{a.n}"
            print(f"=== {f}: ok ({note})")
            sys.stdout.write(r["stdout"] if r["stdout"].endswith("\n") or not r["stdout"] else r["stdout"] + "\n")
        else:
            bad += 1
            print(f"=== {f}: {r['status']}: {r['detail']}")
            if r.get("stdout"):
                sys.stdout.write(r["stdout"])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
