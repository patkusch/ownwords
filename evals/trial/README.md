# The trial: with the skill and without it

Two agents each rewrote the 16 machine drafts in `evals/ai`.

- `without/`: told only to make the text read like a careful person wrote it.
- `with/`: told to follow `SKILL.md`. Each draft has the saved original, the rewrite and the hand-over notes.

`python3 scripts/trial_report.py` checks both sets against the same originals. `python3 scripts/trial_check.py` (or `make trial`) checks every saved rewrite again with the checker as it stands now, and counts the results for each set.

To repeat it, give two fresh agents the same two instructions and run the report again. Neither agent may see the other's folder, and the first may not see the skill.

## Repeat runs

`with-2026-12-03/` and `without-2026-12-03/` repeat the trial on the held-out drafts, 09 to 16, after a week of new checks and skill changes. The same two instructions were used. Each agent worked in its own folder with only the drafts, and the skill arm had the skill and the checker as they stood that day. The skill arm's hand-over notes are kept beside each rewrite.

`with-2026-12-03-rerun/` is the skill arm again, the same day, after one change to the skill: keep an honest rewording that the "may be new" check flags, instead of rewording it back towards the original. Its notes list every checker run in order.

