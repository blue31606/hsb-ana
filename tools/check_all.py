#!/usr/bin/env python3
"""Run every check on docs/blocks/.

  1. gen_blocks.py: the pages, diagrams and viewer are what the generator makes from the RTL,
     blocks_notes.py, blocks_detail.py and blocks_text/ (with --regen: rewrite them);
  2. check_links.py: relative links and anchors resolve; source permalinks point at the pinned
     commit, inside the file, and at lines that contain the identifiers named before them.

Usage:
  python3 tools/check_all.py <path-to-holoscan-sensor-bridge> [--regen] [--verbose]
Exit code 1 if any check fails.
"""
import subprocess
import sys
from pathlib import Path

T = Path(__file__).resolve().parent


def run(cmd, verbose):
    res = subprocess.run([sys.executable] + cmd, capture_output=True, text=True)
    if verbose or res.returncode:
        print(res.stdout + res.stderr)
    return res.returncode == 0, res.stdout


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    up, verbose = args[0], "--verbose" in sys.argv
    failed = []
    gen = [str(T / "gen_blocks.py"), up] + (["--write"] if "--regen" in sys.argv else [])
    for name, cmd in (("gen_blocks.py", gen), ("check_links.py", [str(T / "check_links.py"), up])):
        ok, out = run(cmd, verbose)
        last = [l for l in out.strip().split("\n") if l][:1]
        print(f"{'ok  ' if ok else 'FAIL'} {name:16s} {last[0] if last else ''}")
        if not ok:
            failed.append(name)
    print("\nFAILED: " + (", ".join(failed) if failed else "none"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
