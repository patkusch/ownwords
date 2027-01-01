#!/usr/bin/env python3
"""Check every saved trial rewrite again, and count the results for each set.

Run it after changing the checker. If a count moves, look at why before you commit.
Add --list to print one line per rewrite, so two runs can be compared line by line.

Usage: trial_check.py [--list]
"""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ownwords.cli import check  # noqa: E402

TRIAL = ROOT / "evals" / "trial"


def results() -> list[tuple[str, str, str]]:
    """(set, draft, verdict) for every saved rewrite that has an original to check against."""
    out = []
    for folder in sorted(p for p in TRIAL.iterdir() if p.is_dir()):
        for rewrite in sorted(folder.glob("*.txt")):
            if rewrite.name.endswith(".original.txt"):
                continue
            original = TRIAL / "with" / rewrite.name.replace(".txt", ".original.txt")
            if original.exists():
                verdict = check(original.read_text(encoding="utf-8"), rewrite.read_text(encoding="utf-8"))["verdict"]
                out.append((folder.name, rewrite.stem, verdict))
    return out


def main() -> int:
    found = results()
    if "--list" in sys.argv[1:]:
        for folder, draft, verdict in found:
            print(f"{folder}/{draft} {verdict.upper()}")
        return 0
    counts = Counter((folder, verdict) for folder, _, verdict in found)
    print(f"{'set':24} pass  review  fail")
    for folder in sorted({f for f, _, _ in found}):
        print(f"{folder:24} {counts[folder, 'pass']:4} {counts[folder, 'review']:7} {counts[folder, 'fail']:5}")
    print(f"\n{len(found)} rewrites checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
