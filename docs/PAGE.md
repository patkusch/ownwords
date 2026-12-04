# The page in your browser

Paste text, get a rewrite, and see the check beside it.

## Start it

```bash
python3 scripts/ownwords web
```

Then open http://127.0.0.1:8787. Stop it with Ctrl-C.

## What you need

The rewrite is written by a model on your own computer, through [Ollama](https://ollama.com). Install Ollama, then fetch the model once. It is a large download.

```bash
ollama pull gemma3:12b
```

With no model, the page still works. The second tab checks a rewrite you already have.

## Open a file

Press "Open a text file" to load a plain text or Markdown file into the box. Your browser reads the file. Nothing is sent until you press Rewrite.

## Handy extras

- **Cmd+Enter** (Ctrl+Enter on Windows) starts the rewrite, or the check, from the box you are typing in.
- **Marked text.** A sentence the check asks you to look at is marked in the rewrite itself, so you can find it quickly.
- **Save as a file** saves the rewrite as a plain text file. Your browser makes the file; nothing is sent anywhere.
- **Save the report** appears after a check. It saves the same one-page report as `ownwords check --html`, made on your own computer. The file name carries the day, so reports from different days do not overwrite each other.
- **Words to keep** on the check tab works like `--keep`: the check fails if one of those words is gone.
- **Your choices are remembered** in this browser: the voice, how much to change, and the small-mistake settings. Your text is never kept.

## Change the settings

| To do this | Add this |
|---|---|
| Use another port | `--port 9000` |
| Use another model | `--model gemma3:4b` |
| Reach a model server somewhere else | `--ollama http://127.0.0.1:11434` |

A smaller model answers faster but leaves more stock phrases in. In one short test the 12B model left none and the 4B model left three.

## What the colours mean

- **Green:** every fact and claim checked is still there.
- **Amber:** no fact changed, but there is something to look at, such as a sentence that may be new or two names that may have changed places.
- **Amber, "Look closely":** every fact is still there, but one may be in the wrong place. Two numbers may have swapped, or a quotation may have moved to another person.
- **Red:** something changed. The page lists what.

## If something looks wrong

- **The page says the model is not running.** Start Ollama, then reload the page.
- **The page did not change after an update.** Stop it and start it again.
- **The rewrite takes a long time.** A paragraph takes about a quarter of a minute on the 12B model. Long text takes longer, and the page takes at most 20,000 characters.

## Where your text goes

Nowhere. The page only answers your own computer, and it does not write your text to a file or a log. The only thing your browser keeps is your choice of settings, under the name "ownwords-settings". Clear your browser's data for the page to remove it.
