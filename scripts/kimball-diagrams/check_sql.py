#!/usr/bin/env python3
"""Run all ```sql blocks of a chapter (in order, one in-memory DuckDB session).
A block with "-- не запускается: <причина>" in its first 3 lines is skipped (MySQL, PostgreSQL, triggers).
Usage: check_sql.py <chapter.md> [...]   Exit code 1 on any SQL error."""
import re, subprocess, sys

fence = re.compile(r"```sql\n(.*?)```", re.S)
notrun = re.compile(r"--.*(не запускается|не запускаем|not run)")
bad = 0
for path in sys.argv[1:]:
    text = open(path, encoding="utf-8").read()
    found = fence.findall(text)
    blocks = [b for b in found if not notrun.search("\n".join(b.splitlines()[:3]))]
    if not blocks:
        print(f"WARN {path}: no sql blocks"); bad += 1; continue
    script = "\n".join(blocks)
    r = subprocess.run(["duckdb", "-bail", ":memory:"], input=script, text=True, capture_output=True)
    if r.returncode != 0:
        print(f"FAIL {path}\n{r.stderr.strip()[:1500]}"); bad += 1
    else:
        print(f"OK   {path} ({len(blocks)} blocks" + (f", {len(found) - len(blocks)} not run" if len(found) > len(blocks) else "") + ")")
sys.exit(1 if bad else 0)
