# Scripts

| Script | What it is for |
|---|---|
| `ownwords` | Runs the checker. This is the one most people need. `ownwords web` opens the page for your browser. `ownwords check` takes two files or two folders, and `--diff` and `--html` show or save what changed. `--keep-file` reads words to keep from a file; `--quiet` prints only the verdict. `ownwords score` takes a file or a folder. |
| `bench.py` | Damages each sample text in a known way and counts how often the checker notices. CI runs it with `--gate`. |
| `trial_report.py` | Compares rewrites made with the skill against rewrites made without it. |
| `trial_check.py` | Checks every saved trial rewrite again and counts pass, review and fail for each set. Run it after changing the checker. `--list` prints one line per rewrite, to compare two runs. |
| `reader_test.py` | Runs the blind reader test, with a local model or a person as the reader. |
| `make_ai_samples.py` | Wrote the machine drafts in `evals/ai`. Needs a local model. |
| `fetch_human_samples.py` | Fetched the human samples in `evals/human` from Wikipedia. |

`make check` runs the tests and the bench together. `make web` opens the page.

The last two were used once to build the sample sets. You do not need to run them again.
