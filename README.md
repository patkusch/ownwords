# ownwords

[![tests](https://github.com/patkusch/ownwords/actions/workflows/tests.yml/badge.svg)](https://github.com/patkusch/ownwords/actions/workflows/tests.yml)

**Make machine-sounding text read like a person wrote it, without changing what it says.**

Paste in a stiff draft. Get back a plainer one. A check then proves that no number, name, date, quotation, link or claim changed.

## What it does

- **Cuts the padding.** Sentences that say nothing go. Heavy words become everyday words.
- **Keeps your facts.** If "about 1,200" became "1,300", or "may" became "will", the rewrite fails and is fixed before you see it.
- **Stays on your computer.** The check sends your text nowhere.

It does not help text get past AI detectors, and it is not meant to.

## Use it in your browser

```bash
git clone https://github.com/patkusch/ownwords
```

```bash
python3 ownwords/scripts/ownwords web
```

Open http://127.0.0.1:8787, paste your text, and press Rewrite.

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

It lists each thing that changed. More commands are in [scripts/README.md](scripts/README.md).

## How well it works

- **Changed facts are caught.** Of 217 planted changes to numbers, names, dates, quotations, links and claims, the check caught all 217.
- **The skill keeps facts.** Without the skill, 2 of 16 rewrites kept every fact. With it, 12 of 16 did. The skill was allowed to run the check, so that side is no surprise.
- **It has blind spots.** It misses two numbers swapped with each other about two times in three. Read the rewrite once yourself.
- **Nobody has shown it reads better to people.** Only a small local model has judged so far, and that test favours shorter text.

Every number, and what it does not show, is in [docs/RESULTS.md](docs/RESULTS.md).

## More to read

- [What was measured](docs/RESULTS.md)
- [Questions people ask](docs/FAQ.md)
- [What the lock checks](docs/WHAT-IS-CHECKED.md)
- [Words this project uses](docs/GLOSSARY.md)
- [How it is allowed to change](docs/SHIP-RULE.md)
- [What changed and when](CHANGELOG.md)
- [How to contribute](CONTRIBUTING.md)

The ideas come from Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), [slop-guard](https://github.com/eric-tramel/slop-guard) and [academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer). No code or text was copied from them.

## Licence

MIT for the code and the skill. The human samples in `evals/human` are excerpts from Wikipedia under CC BY-SA 4.0. Their sources are listed in [evals/human/SOURCES.md](evals/human/SOURCES.md).
