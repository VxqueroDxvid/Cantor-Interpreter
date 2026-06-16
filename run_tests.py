#!/usr/bin/env python3
"""Run all .cantor tests found in examples/ and tests/.

For each .cantor file that has a matching .inp and .out, runs the interpreter
and compares the output. Reports PASS/FAIL for each test and a final summary.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

TEST_DIRS = ["tests"]
INTERPRETER = [sys.executable, "cantor.py"]


def run_test(cantor: Path) -> tuple[bool, str]:
    """Run one test. Returns (passed, detail_message)."""
    inp_file = cantor.with_suffix(".inp")
    out_file = cantor.with_suffix(".out")

    if not inp_file.exists() or not out_file.exists():
        return True, f"SKIP {cantor}  (no .inp/.out)"

    inp = inp_file.read_text(encoding="utf-8").strip()
    expected = out_file.read_text(encoding="utf-8").strip()

    result = subprocess.run(
        INTERPRETER + [str(cantor)],
        input=inp,
        capture_output=True,
        text=True,
    )
    actual = result.stdout.strip()

    if actual == expected:
        return True, f"PASS {cantor.name}"
    return False, f"FAIL {cantor.name}  expected=[{expected}]  got=[{actual}]"


def main() -> int:
    passed = failed = skipped = 0

    for folder in TEST_DIRS:
        path = Path(folder)
        if not path.exists():
            continue
        for cantor in sorted(path.glob("*.cantor")):
            ok, msg = run_test(cantor)
            print(msg)
            if "SKIP" in msg:
                skipped += 1
            elif ok:
                passed += 1
            else:
                failed += 1

    total = passed + failed
    print(f"\n{passed}/{total} tests passats", end="")
    if skipped:
        print(f"  ({skipped} omesos sense .inp/.out)", end="")
    print()
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
