"""Command line for ownwords.

  ownwords check BEFORE AFTER   did the rewrite keep every fact and claim?
  ownwords score FILE           which signs of machine drafting are in this text?
  ownwords tells                list the signs, their sources and check dates
  ownwords kept REWRITE FINAL   record what the person changed in a rewrite
  ownwords quirks FILE          add a few small human slips, never to a fact
  ownwords web                  open a page in your browser: paste text, get a rewrite
"""
from __future__ import annotations

import argparse
import datetime
import difflib
import json
import re
import sys
from collections import Counter
from pathlib import Path

from . import __version__, claims, facts, plain, quirks, tells

EXIT_OK, EXIT_FAIL, EXIT_USAGE, EXIT_REVIEW = 0, 1, 2, 3

PLAIN = {
    "number-lost": "A number is missing", "number-added": "A number appeared",
    "date-lost": "A date is missing", "date-added": "A date appeared",
    "time-lost": "A time is missing", "time-added": "A time appeared",
    "link-lost": "A link is missing", "link-added": "A link appeared",
    "email-lost": "An email address is missing", "email-added": "An email address appeared",
    "citation-lost": "A citation is missing", "citation-added": "A citation appeared",
    "quote-lost": "A quotation was changed or removed", "quote-added": "A quotation appeared",
    "name-lost": "A name is missing", "name-added": "A name appeared",
    "initial-changed": "A person's initial changed",
    "opener-changed": "The first word of a sentence changed. If it is a name, a fact changed",
    "doubt-removed": "A word of doubt was removed, so the claim is now stronger",
    "roughly-removed": "A word such as \"about\" or \"at least\" was removed, so a figure is now exact",
    "how-often-removed": "A word such as \"some\" or \"often\" was removed",
    "certainty-added": "A word of certainty was added",
    "limit-removed": "A word such as \"only\", \"unless\" or \"except\" was removed, so the claim is now wider",
    "negation-changed": "The number of \"not\" words changed, so a meaning may have flipped",
    "opposite-word": "A word became its opposite, such as safe and unsafe",
    "text-grew": "The text got more than a fifth longer",
    "text-gone": "The rewrite is empty",
    "text-halved": "More than half the words are gone",
    "sentences-added": "There are noticeably more sentences than before",
    "kept-word-lost": "A word you asked to keep is missing",
    "date-reshaped": "A date lost a part that is still on the page, so check which date it belongs to",
    "numbers-swapped": "Two numbers may have changed places",
    "names-swapped": "Two names may have changed places",
    "direction-changed": "A word turned into its opposite, so check which way it went",
    "speaker-changed": "A quotation now sits beside a different person",
    "unit-changed": "A number is still there but now measures something else",
    "unit-converted": "An amount is written in another unit; check the sum",
    "part-new": "Part of a sentence uses words the original did not, so it may be new",
    "sentence-new": "A sentence uses words the original did not, so it may be new",
}


def kept_words(before: str, after: str, keep: list[str]) -> list[dict]:
    """A word or phrase the person asked to keep must be in the rewrite as often as in the original."""
    count = lambda text, phrase: len(re.findall(rf"(?<!\w){re.escape(phrase)}(?!\w)", text, re.I))
    out = []
    for phrase in dict.fromkeys(p.strip() for p in keep if p.strip()):
        was, now = count(before, phrase), count(after, phrase)
        if now < was:
            out.append({"level": "fail", "kind": "kept-word-lost",
                        "detail": f'"{phrase}" ({was} before, {now} after)'})
    return out


def check(before: str, after: str, waive: dict | None = None, keep: list[str] | None = None) -> dict:
    waive = waive or {}
    findings = facts.compare(before, after) + claims.compare(before, after) + kept_words(before, after, keep or [])
    waived = []
    kept = []
    for finding in findings:
        reason = waive.get(finding["kind"])
        if reason:
            waived.append({**finding, "reason": reason})
        else:
            kept.append(finding)
    fails = [f for f in kept if f["level"] == "fail"]
    reviews = [f for f in kept if f["level"] == "review"]
    verdict = "fail" if fails else "review" if reviews else "pass"
    return {"verdict": verdict, "unchanged": before.strip() == after.strip(),
            "fail": fails, "review": reviews, "waived": waived,
            "plain": plain.compare(before, after)}


# Findings where every fact is still on the page, but one may now say something different.
OUT_OF_PLACE = {"unit-changed", "date-reshaped", "numbers-swapped", "names-swapped", "speaker-changed", "direction-changed"}


def out_of_place(result: dict) -> bool:
    return any(f["kind"] in OUT_OF_PLACE for f in result["review"])


def _print_check(result: dict) -> None:
    headline = {"pass": "PASS: every fact and claim checked is still there.",
                "review": "REVIEW: no facts changed, but look at the points below.",
                "fail": "FAIL: the rewrite changed something it must not change."}
    if result["verdict"] == "review" and out_of_place(result):
        headline["review"] = "REVIEW: every fact is still there, but one may be in the wrong place. Look at the points below."
    print(headline[result["verdict"]])
    for level in ("fail", "review"):
        for finding in result[level]:
            print(f"  [{level}] {PLAIN.get(finding['kind'], finding['kind'])}: {finding['detail']}  ({finding['kind']})")
    for note in result.get("plain", []):
        print(f"  [{note.split(':')[0]}] {note.split(': ', 1)[1]}")
    for finding in result["waived"]:
        print(f"  [waived] {PLAIN.get(finding['kind'], finding['kind'])}: "
              f"{finding['detail']} (reason given: {finding['reason']})")


def _print_score(result: dict, name: str) -> None:
    if not result["words"]:
        print(f"{name}: no text to score (the file is empty).")
        return
    print(f"{name}: {result['per_1000_words']} points per 1,000 words "
          f"({result['words']} words)")
    if not result["found"]:
        print("  No scored signs found. The scorer only knows a short list, so read the text yourself too.")
    for item in result["found"]:
        print(f"  {item['label']} x{item['count']}: {item['why']}")
        for hit in item["hits"][:5]:
            print(f"      line {hit['line']}: {hit['text']}")
        if len(item["hits"]) > 5:
            print(f"      and {len(item['hits']) - 5} more")
    m = result.get("plain")
    if m:
        print(f"  Reading level: school grade {m['reading_grade']} (US)")
        print(f"  How plain it is: {m['words_per_sentence']} words per sentence, "
              f"{m['long_words_percent']}% long words, "
              f"{m['sentences_over_30_words']} sentences over 30 words")
        for item in m["heavy_words"][:8]:
            print(f"      line {item['line']}: \"{item['text']}\" could be \"{item['plainer']}\"")
        for item in m["noun_heavy_phrases"][:5]:
            print(f"      line {item['line']}: \"{item['text']}\" hides a verb")
        extra = len(m["heavy_words"]) + len(m["noun_heavy_phrases"]) - min(len(m["heavy_words"]), 8) - min(len(m["noun_heavy_phrases"]), 5)
        if extra > 0:
            print(f"      and {extra} more")
    if result["stale_not_scored"]:
        print("  Not scored because their check date has passed: "
              + ", ".join(result["stale_not_scored"]))


def kept(rewrite: str, final: str) -> dict:
    """List the sentences the person removed from, and added to, a rewrite."""
    split = lambda text: [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    a, b = split(rewrite), split(final)
    removed, added = [], []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            removed += a[i1:i2]
            added += b[j1:j2]
    return {"date": datetime.date.today().isoformat(), "sentences_in_rewrite": len(a),
            "sentences_changed": len(removed), "removed": removed, "added": added}


TEXT_FILES = (".txt", ".md", ".markdown")


def _check_folders(args, waive: dict) -> int:
    """Check every rewrite in one folder against the file of the same name in another."""
    before, after = Path(args.before), Path(args.after)
    if not (before.is_dir() and after.is_dir()):
        print("Give two folders, or two files, not one of each.", file=sys.stderr)
        return EXIT_USAGE
    names = sorted(p.name for p in after.iterdir() if p.suffix.lower() in TEXT_FILES and (before / p.name).is_file())
    if not names:
        print(f"No file in {after} has a file of the same name in {before}.", file=sys.stderr)
        return EXIT_USAGE
    results = {name: check(_read(str(before / name)), _read(str(after / name)),
                           waive, keep=args.keep) for name in names}
    alone = sorted(p.name for p in after.iterdir() if p.suffix.lower() in TEXT_FILES and p.name not in results)
    verdicts = {r["verdict"] for r in results.values()}
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    elif args.quiet:
        # One word for the whole folder: the worst result of any file.
        print("FAIL" if "fail" in verdicts else "REVIEW" if "review" in verdicts else "PASS")
    else:
        width = max(len(name) for name in names)
        for name, result in results.items():
            points = Counter(f["kind"] for f in result["fail"] + result["review"])
            print((f"{name:<{width}}  {result['verdict'].upper():<6}  "
                   + ", ".join(kind if n == 1 else f"{kind} x{n}" for kind, n in points.items())).rstrip())
        counts = {v: sum(1 for r in results.values() if r["verdict"] == v) for v in ("pass", "review", "fail")}
        print(f"\n{len(results)} checked: {counts['pass']} passed, {counts['review']} to look at, {counts['fail']} failed.")
        if alone:
            print(f"Not checked, because {before} has no file of the same name: " + ", ".join(alone))
        no_rewrite = sorted(p.name for p in before.iterdir() if p.suffix.lower() in TEXT_FILES and p.name not in results)
        if no_rewrite:
            print(f"Not checked, because {after} has no rewrite of: " + ", ".join(no_rewrite))
        if not args.html:
            print("Run the check on one pair of files to see each point in full, or add --html FOLDER.")
    if args.html:
            from . import report
            folder = Path(args.html)
            folder.mkdir(parents=True, exist_ok=True)
            links = {name: Path(name).stem + ".html" for name in results}
            for name, result in results.items():
                (folder / links[name]).write_text(
                    report.page(_read(str(before / name)), _read(str(after / name)),
                                result, PLAIN, out_of_place(result), (str(before / name), str(after / name))),
                    encoding="utf-8")
            (folder / "index.html").write_text(report.index(results, links, (str(before), str(after))), encoding="utf-8")
            print(f"Reports saved in {folder}. Open index.html first.", file=sys.stderr if args.json or args.quiet else sys.stdout)
    if "fail" in verdicts or (args.strict and "review" in verdicts):
        return EXIT_FAIL
    return EXIT_REVIEW if "review" in verdicts else EXIT_OK


def word_changes(before: str, after: str, colour: bool = False) -> str:
    """The rewrite with every cut word in [-...-] and every added word in {+...+}."""
    a, b = re.split(r"(\s+)", before), re.split(r"(\s+)", after)
    cut, add = ("[-", "-]"), ("{+", "+}")
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            out.append("".join(b[j1:j2]))
            continue
        gone, new = "".join(a[i1:i2]).strip(), "".join(b[j1:j2])
        lead, word, trail = new[:len(new) - len(new.lstrip())], new.strip(), new[len(new.rstrip()):]
        parts = ([cut[0] + gone + cut[1]] if gone else []) + ([add[0] + word + add[1]] if word else [])
        if not word and gone:
            # A cut between two kept words keeps one space on each side of the mark.
            out.append(cut[0] + gone + cut[1] + (" " if not lead else lead))
            continue
        out.append(lead + " ".join(parts) + trail)
    text = "".join(out)
    text = re.sub(r"(?<=\S)(\[-|\{\+)", r" \1", text)        # a space before every mark
    text = re.sub(r"(-\]|\+\})[ \t]{2,}", r"\1 ", text)       # and only one after it
    if colour:
        text = (text.replace("[-", "\033[31m[-").replace("-]", "-]\033[0m")
                .replace("{+", "\033[32m{+").replace("+}", "+}\033[0m"))
    return text


def _read(path: str) -> str:
    if path == "-":
        return sys.stdin.read().removeprefix("\ufeff")
    try:
        return Path(path).read_text(encoding="utf-8-sig")   # Notepad often starts a file with a byte-order mark
    except UnicodeDecodeError:
        raise OSError(f"{path} is not UTF-8 text. Save it as UTF-8 and try again.") from None
    except FileNotFoundError:
        raise OSError(f"{path}: there is no such file. Check the name and the folder.") from None
    except IsADirectoryError:
        raise OSError(f"{path} is a folder. Give a file here.") from None
    except PermissionError:
        raise OSError(f"{path}: this file cannot be opened (no permission to read it).") from None


def _points(value: str) -> float:
    try:
        points = float(value)
    except ValueError:
        points = -1
    if not (0 <= points < float("inf")):   # "nan" passed every file, "-1" failed every file
        raise argparse.ArgumentTypeError("--fail-over must be a number of points, 0 or more")
    return points


def _words(value: str) -> int:
    if not value.isdigit() or int(value) < 1:   # 0 or -5 put a slip on almost every word
        raise argparse.ArgumentTypeError("--every must be a whole number of words, 1 or more")
    return int(value)


def _show(text: str, stream) -> None:
    """Print the text as it is. On a screen, end the line, so the next prompt does not stick to it;
    into a pipe or a file, add nothing, so the text stays exactly as it was."""
    stream.write(text)
    if stream.isatty() and not text.endswith("\n"):
        stream.write("\n")


def _port(value: str) -> int:
    if not value.isdigit() or int(value) > 65535:   # 99999 crashed with a Python error
        raise argparse.ArgumentTypeError("--port must be a number from 0 to 65535")
    return int(value)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ownwords", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="compare a rewrite with the original")
    p_check.add_argument("before", help="the original, or a folder of originals")
    p_check.add_argument("after", help="the rewrite, or a folder of rewrites with the same file names")
    p_check.add_argument("--waive", action="append", default=[], metavar="KIND=REASON",
                         help="accept one kind of finding, with a reason that is shown in the report")
    p_check.add_argument("--keep", action="append", default=[], metavar="WORDS",
                         help="a word or phrase the rewrite must keep exactly; may be given more than once")
    p_check.add_argument("--strict", action="store_true", help="treat review points as failures")
    p_check.add_argument("--keep-file", metavar="FILE",
                         help="a file of words or phrases to keep exactly, one per line")
    p_check.add_argument("--json", action="store_true", help="print the result as JSON, for other programs")
    p_check.add_argument("--quiet", action="store_true", help="print only PASS, REVIEW or FAIL (for two folders, the worst result)")
    p_check.add_argument("--diff", action="store_true", help="also show every word that was cut or added")
    p_check.add_argument("--html", metavar="FILE", help="also save the check as a page you can open, send or print (for two folders, give a folder)")

    p_score = sub.add_parser("score", help="count signs of machine drafting")
    p_score.add_argument("files", nargs="+", help="files, or folders of .txt and .md files")
    p_score.add_argument("--fail-over", type=_points, metavar="POINTS",
                         help="exit 1 if any file scores above this many points per 1,000 words")
    p_score.add_argument("--json", action="store_true", help="print the result as JSON, for other programs")

    p_tells = sub.add_parser("tells", help="list the signs and their check dates")
    p_tells.add_argument("--json", action="store_true", help="print the result as JSON, for other programs")

    p_kept = sub.add_parser("kept", help="record what the person changed in a rewrite")
    p_kept.add_argument("rewrite")
    p_kept.add_argument("final")
    p_kept.add_argument("--log", default=".ownwords/kept.jsonl",
                        help="file to add the record to (default: .ownwords/kept.jsonl)")

    p_quirks = sub.add_parser("quirks", help="add a few small human slips, never to a fact")
    p_quirks.add_argument("file")
    p_quirks.add_argument("-o", "--out", help="where to save the result (default: print it)")
    p_quirks.add_argument("--seed", type=int, default=0, help="change this to get different slips")
    p_quirks.add_argument("--kinds", default=None, metavar="LIST",
                          help="which slips to add, with commas between: spelling, grammar, "
                               "punctuation, spacing (default: all four)")
    p_quirks.add_argument("--every", type=_words, default=90, metavar="WORDS",
                          help="roughly one slip per this many words (default 90)")

    p_web = sub.add_parser("web", help="open a page in your browser: paste text, get a rewrite")
    p_web.add_argument("--port", type=_port, default=8787)
    p_web.add_argument("--model", default="gemma3:12b", help="the local model that writes the rewrite")
    p_web.add_argument("--ollama", default="http://127.0.0.1:11434", metavar="URL",
                       help="where the local model answers")

    args = parser.parse_args(argv)
    try:
        return _main(args)
    except OSError as error:
        if error.filename:
            print(f"Could not save {error.filename}: {error.strerror}", file=sys.stderr)
        else:
            print(error, file=sys.stderr)
        return EXIT_USAGE


def _main(args) -> int:

    if args.command == "web":
        from . import web
        try:
            return web.run(args.port, args.model, args.ollama)
        except OSError as error:
            print(f"Could not open the page on port {args.port}: {error}", file=sys.stderr)
            return EXIT_USAGE

    if args.command == "quirks":
        try:
            original = _read(args.file)
        except OSError as error:
            print(error, file=sys.stderr)
            return EXIT_USAGE
        kinds = [k.strip().lower() for k in (args.kinds or "").split(",") if k.strip()]
        if args.kinds is not None and not kinds:   # an empty list was taken to mean every kind
            print(f"--kinds needs at least one kind. Choose from: {', '.join(quirks.KINDS)}.", file=sys.stderr)
            return EXIT_USAGE
        unknown = [k for k in kinds if k not in quirks.KINDS]
        if unknown:
            print(f"Unknown kind: {', '.join(unknown)}. Choose from: {', '.join(quirks.KINDS)}.", file=sys.stderr)
            return EXIT_USAGE
        changed, notes = quirks.add(original, seed=args.seed, every=args.every, kinds=kinds or None)
        if check(original, changed)["verdict"] != "pass":
            print("A slip would have touched a fact, so nothing was changed.", file=sys.stderr)
            changed, notes = original, []
        if args.out:
            Path(args.out).write_text(changed, encoding="utf-8")
        else:
            _show(changed, sys.stdout)
        print(f"{len(notes)} slips added on purpose:", file=sys.stderr)
        for note in notes:
            print("  " + note, file=sys.stderr)
        return EXIT_OK

    if args.command == "kept":
        try:
            record = kept(_read(args.rewrite), _read(args.final))
        except OSError as error:
            print(error, file=sys.stderr)
            return EXIT_USAGE
        log = Path(args.log)
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(f"The person changed {record['sentences_changed']} of "
              f"{record['sentences_in_rewrite']} sentences. Saved to {log}.")
        return EXIT_OK

    if args.command == "check":
        waive = {}
        for item in args.waive:
            kind, _, reason = item.partition("=")
            if not kind.strip():
                print(f"--waive needs a kind before the =, written as KIND=reason: {item}", file=sys.stderr)
                return EXIT_USAGE
            if not reason.strip():
                print(f"--waive needs a reason, written as KIND=reason: {item}", file=sys.stderr)
                return EXIT_USAGE
            if kind.strip() not in PLAIN:
                close = difflib.get_close_matches(kind.strip(), PLAIN, n=1)
                print(f"--waive: {kind.strip()} is not a kind of finding." + (f" Did you mean {close[0]}?" if close else "")
                      + " The kind is the word in brackets at the end of each point.", file=sys.stderr)
                return EXIT_USAGE
            waive[kind.strip()] = reason.strip()
        if args.keep_file:
            try:
                lines = _read(args.keep_file).splitlines()
            except OSError as error:
                print(error, file=sys.stderr)
                return EXIT_USAGE
            # One word or phrase per line. Blank lines and lines starting with # are skipped.
            args.keep = list(args.keep) + [line.strip() for line in lines
                                           if line.strip() and not line.strip().startswith("#")]
        if args.before == "-" and args.after == "-":
            print("Only one of the two texts can be read from - (piped in); give the other as a file.", file=sys.stderr)
            return EXIT_USAGE
        if Path(args.before).is_dir() or Path(args.after).is_dir():
            return _check_folders(args, waive)
        try:
            before_text, after_text = _read(args.before), _read(args.after)
            result = check(before_text, after_text, waive, keep=args.keep)
        except OSError as error:
            print(error, file=sys.stderr)
            return EXIT_USAGE
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif args.quiet:
            print(result["verdict"].upper())
        else:
            _print_check(result)
        if args.html:
            from . import report
            Path(args.html).write_text(report.page(before_text, after_text, result, PLAIN,
                                                   out_of_place(result), (args.before, args.after)),
                                       encoding="utf-8")
            print(f"\nReport saved to {args.html}", file=sys.stderr if args.json or args.quiet else sys.stdout)
        if not (args.json or args.quiet):
            if args.diff:
                print("\nWhat changed, word by word: [-cut-] {+added+}\n")
                print(word_changes(before_text, after_text, colour=sys.stdout.isatty()))
        if result["verdict"] == "fail" or (args.strict and result["verdict"] == "review"):
            return EXIT_FAIL
        return EXIT_REVIEW if result["verdict"] == "review" else EXIT_OK

    if args.command == "score":
        results, over = {}, False
        files = []
        for name in args.files:
            if Path(name).is_dir():
                found = sorted(str(p) for p in Path(name).iterdir() if p.suffix.lower() in TEXT_FILES)
                if not found:
                    print(f"No .txt or .md file in {name}.", file=sys.stderr)
                    return EXIT_USAGE
                files += found
            else:
                files.append(name)
        for name in files:
            try:
                text = _read(name)
                results[name] = tells.score(text)
                results[name]["plain"] = plain.measure(text)
            except OSError as error:
                print(error, file=sys.stderr)
                return EXIT_USAGE
            if args.fail_over is not None and results[name]["per_1000_words"] > args.fail_over:
                over = True
        if args.json:
            print(json.dumps(results, indent=2, ensure_ascii=False))
        else:
            for name, result in results.items():
                _print_score(result, name)
        return EXIT_FAIL if over else EXIT_OK

    data = tells.load()
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return EXIT_OK
    print("Signs that are scored:")
    for tell in data["tells"]:
        state = "CHECK DATE PASSED, not scored" if tells.is_stale(tell) else f"check again by {tell['review_by']}"
        print(f"  {tell['label']} ({tell['evidence']}; {state})\n      {tell['why']}\n      {tell['source']}")
    print("\nSigns that are deliberately not scored:")
    for item in data["do_not_enforce"]:
        print(f"  {item['sign']}: {item['why']}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
