<h1 align="center">ownwords</h1>

<p align="center"><b>Make machine-sounding text read like a person wrote it.<br>Without changing a single fact.</b></p>

<p align="center">
  <a href="https://github.com/patkusch/ownwords/actions/workflows/tests.yml"><img src="https://github.com/patkusch/ownwords/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/installs-nothing-brightgreen" alt="Nothing to install">
  <img src="https://img.shields.io/badge/licence-MIT-lightgrey" alt="MIT licence">
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/rewrite-dark.png">
    <img src="docs/img/rewrite-light.png" alt="The ownwords page. A stiff draft on the left, a plainer rewrite on the right, and a green banner saying every number, date, name, link, quotation and word of doubt is still there." width="900">
  </picture>
</p>

<p align="center"><i>A real run on a local model. Nothing left the computer.</i></p>

## Before and after

A piece of the run above:

> **Before.** It is important to note that the pilot ran from 3 March 2025 to June 2025 across 12 clinics, serving as a testament to the team's dedication. About 1,200 patients took part, and wait times may have fallen by 15%, highlighting the need for further work.

> **After.** The pilot ran from 3 March 2025 to June 2025 across 12 clinics. About 1,200 patients took part, and wait times may have fallen by 15%.

The padding is gone. "About" and "may" are still there, because they are part of the claim.

## What it does

- **Cuts the padding.** Sentences that say nothing go. Heavy words become everyday words.
- **Keeps your facts.** Every rewrite is checked. If a number, name, date, quotation, link or claim changed, it fails.
- **Stays on your computer.** The check sends your text nowhere.

It does not help text get past AI detectors, and it is not meant to.

## It catches what other tools let through

Most rewriting tools hand back whatever the model wrote. This one checks it first.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/failed-dark.png">
    <img src="docs/img/failed-light.png" alt="The ownwords page showing a failed check. A red banner says do not use this rewrite, and a list shows a changed number, a changed quotation and two removed words of doubt." width="900">
  </picture>
</p>

Here "about 1,200" became "1,300", "may have fallen" became "fell", and a quotation was changed. The page lists each one.

## Use it in your browser

```bash
git clone https://github.com/patkusch/ownwords
```

```bash
python3 ownwords/scripts/ownwords web
```

Open http://127.0.0.1:8787, paste your text, and press Rewrite.

On the page you can also:

- **Pick a voice:** keep your own, casual, professional, academic, or as simple as possible.
- **Say how much to change:** a little, a fair amount, or a lot.
- **Open a text file** in place of pasting.
- **Name words to keep.** The rewrite fails if one goes missing.
- **Paste your own writing,** so the rewrite copies your habits.
- **See what changed,** word by word, and ask for another version.
- **Add small mistakes on purpose:** spelling, grammar, punctuation or spacing. Off unless you tick a box.

The rewrite is written by a model on your own computer, through [Ollama](https://ollama.com). If you have no model, the second tab still checks a rewrite you already have.

## Use it with an AI assistant

Copy this folder to where your assistant keeps its skills. For Claude Code:

```bash
git clone https://github.com/patkusch/ownwords ~/.claude/skills/ownwords
```

Then ask it to "humanize this" or "what makes this read as AI?".

## Check a rewrite yourself

```bash
python3 scripts/ownwords check examples/before.txt examples/bad-rewrite.txt
```

It lists each thing that changed.

- Add `--diff` to see every word that was cut or added.
- Add `--html report.html` to save the result as a page you can send or print.
- Give two folders in place of two files to check every rewrite at once. Files are paired by name. With folders, `--html` takes a folder and writes one page per file plus an index page.
- Add `--keep-file words.txt` to keep the words listed in a file, one per line.
- Add `--quiet` to print only PASS, REVIEW or FAIL.

More commands are in [scripts/README.md](scripts/README.md).

## How well it works

- **Changed facts are caught.** Of 217 planted changes to numbers, names, dates, quotations, links and claims, the check caught all 217.
- **The skill keeps facts.** Without the skill, 2 of 16 rewrites kept every fact. With it, 12 of 16 did. A repeat on the 8 held-out drafts in December gave 0 of 8 without the skill and 8 of 8 with it. The skill was allowed to run the check, so that side is no surprise.
- **It has blind spots.** It flags many honest rewordings as possibly new, misses two names swapped with each other about one time in four, and misses a fact moved onto the wrong subject. Read the rewrite once yourself.
- **Nobody has shown it reads better to people.** Only a small local model has judged so far, and that test favours shorter text.

Every number, and what it does not show, is in [docs/RESULTS.md](docs/RESULTS.md).

## More to read

- [What was measured](docs/RESULTS.md)
- [The page in your browser](docs/PAGE.md)
- [Questions people ask](docs/FAQ.md)
- [What the lock checks](docs/WHAT-IS-CHECKED.md)
- [Words this project uses](docs/GLOSSARY.md)
- [Not done yet](docs/OPEN.md)
- [How it is allowed to change](docs/SHIP-RULE.md)
- [What changed and when](CHANGELOG.md)
- [How to contribute](CONTRIBUTING.md)
- [Reporting a security problem](SECURITY.md)

The ideas come from Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), [slop-guard](https://github.com/eric-tramel/slop-guard) and [academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer). No code or text was copied from them.

## Licence

MIT for the code and the skill. The human samples in `evals/human` are excerpts from Wikipedia under CC BY-SA 4.0. Their sources are listed in [evals/human/SOURCES.md](evals/human/SOURCES.md).
