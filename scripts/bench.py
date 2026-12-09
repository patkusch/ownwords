#!/usr/bin/env python3
"""Measure the checker instead of trusting it.

1. Planted errors: take each sample text, damage it in one known way, and see
   whether `check` notices. A text compared with itself always passes, so any
   finding is caused by the planted damage.
2. Sign counts: score the human samples and the machine drafts, and report how
   often each is flagged.

Usage: bench.py [--write] [--gate]
  --write  save evals/results/bench.json
  --gate   exit 1 if any kind of planted error is caught less often than in
           evals/baseline.json, or if more than 2 human samples show any sign
  --set-baseline  record the current catch counts as the new floor
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ownwords import claims, facts, tells  # noqa: E402
from ownwords.cli import check  # noqa: E402

MONTH_NAMES = ["January", "February", "March", "April", "June", "July", "August",
               "September", "October", "November", "December"]
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"“])")


def _rng(name: str, kind: str) -> random.Random:
    return random.Random(f"{name}:{kind}")


def _digits(text):
    return [m for m in re.finditer(r"(?<![\w/:.-])(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?![\w/:-])", facts.URL_RE.sub(lambda m: " " * len(m.group(0)), text))]


def change_number(text, rng):
    found = _digits(text)
    if not found:
        return None
    m = rng.choice(found)
    old = m.group(0)
    last = int(old[-1])
    new = old[:-1] + str((last + rng.choice([1, 2, 3])) % 10)
    return text[:m.start()] + new + text[m.end():]


def swap_numbers(text, rng):
    found = _digits(text)
    values = sorted({m.group(0) for m in found})
    if len(values) < 2:
        return None
    a, b = rng.sample(values, 2)
    first = next(m for m in found if m.group(0) == a)
    second = next(m for m in found if m.group(0) == b)
    if first.start() > second.start():
        first, second = second, first
    return (text[:first.start()] + second.group(0) + text[first.end():second.start()]
            + first.group(0) + text[second.end():])


def drop_unit(text, rng):
    found = list(re.finditer(r"(\d)\s?(?:%| percent)", text))
    if not found:
        return None
    m = rng.choice(found)
    return text[:m.start()] + m.group(1) + text[m.end():]


def change_month(text, rng):
    found = [m for m in re.finditer(r"\b(" + "|".join(MONTH_NAMES) + r")\b", text)]
    if not found:
        return None
    m = rng.choice(found)
    new = rng.choice([n for n in MONTH_NAMES if n != m.group(0)])
    return text[:m.start()] + new + text[m.end():]


def change_name(text, rng):
    names = sorted(n for n in facts.extract(text)["name"] if len(n) > 3)
    if not names:
        return None
    old = rng.choice(names)
    return re.sub(rf"\b{re.escape(old)}\b", "Kessington", text)


UNIT_SWAPS = [("weeks", "months"), ("week", "month"), ("days", "weeks"), ("day", "week"), ("months", "years"),
              ("month", "year"), ("hours", "days"), ("hour", "day"), ("minutes", "hours"), ("minute", "hour"),
              ("km", "miles"), ("miles", "km"), ("kg", "tonnes"), ("years", "months"), ("year", "month")]


def change_unit(text, rng):
    swaps = dict(UNIT_SWAPS)
    found = list(re.finditer(r"(?<![\w.,])(\d[\d,.]*[\s-]?)(" + "|".join(swaps) + r")\b", text))
    if not found:
        return None
    m = rng.choice(found)
    return text[:m.start(2)] + swaps[m.group(2)] + text[m.end(2):]


def swap_names(text, rng):
    names = sorted(n for n in facts.extract(text)["name"] if len(n) > 3)
    if len(names) < 2:
        return None
    a, b = rng.sample(names, 2)
    return re.sub(rf"\b({re.escape(a)}|{re.escape(b)})\b", lambda m: b if m.group(0) == a else a, text)


def change_quote(text, rng):
    found = [m for m in facts.QUOTE_RE.finditer(text) if len(m.group(1).split()) >= 3]
    if not found:
        return None
    m = rng.choice(found)
    words = m.group(1).split()
    index = rng.randrange(1, len(words))
    words[index] = "truly"
    return text[:m.start(1)] + " ".join(words) + text[m.end(1):]


def move_quote(text, rng):
    """Give a quotation to another person who is already named in the text."""
    from ownwords import moved
    names = moved._name_like(text)
    said = moved._speakers(text, names)
    options = []
    for quote in facts.QUOTE_RE.finditer(text):
        speaker = said.get(facts._clean_quote(quote.group(1)))
        others = sorted(n for n in names if speaker and n != speaker and len(n) > 3 and n not in speaker and speaker not in n)
        if not others:
            continue
        spots = [m for m in re.finditer(rf"\b{re.escape(speaker)}\b", text)]
        spot = min(spots, key=lambda m: min(abs(m.start() - quote.end()), abs(quote.start() - m.end())))
        options.append((spot, others))
    if not options:
        return None
    spot, others = rng.choice(options)
    return text[:spot.start()] + rng.choice(others) + text[spot.end():]


def change_link(text, rng):
    m = facts.URL_RE.search(text)
    if not m:
        return None
    return text[:m.start()] + re.sub(r"\.example|\.org|\.com", ".example.net", m.group(0), count=1) + "x" + text[m.end():]


def drop_citation(text, rng):
    m = facts.AUTHOR_CITE_RE.search(text) or facts.BRACKET_CITE_RE.search(text)
    if not m:
        return None
    return text[:m.start()].rstrip() + text[m.end():]


DOUBT_SWAPS = [(r"\bmay\b", "will"), (r"\bmight\b", "will"), (r"\bcould\b", "will"),
               (r"\bsuggests\b", "shows"), (r"\bsuggest\b", "show"),
               (r"\bprobably\s", ""), (r"\bpossibly\s", ""), (r"\bpotentially\s", ""),
               (r"\blikely\b", "certain"), (r"\bappears to\b", "does"), (r"\bseems to\b", "does")]


def drop_doubt(text, rng):
    options = [(p, r) for p, r in DOUBT_SWAPS if re.search(p, text)]
    if not options:
        return None
    pattern, new = rng.choice(options)
    return re.sub(pattern, new, text, count=1)


def drop_roughly(text, rng):
    found = list(re.finditer(r"\b(?:about|approximately|roughly|around|at least|up to|nearly|almost)\s(?=[$€£]?\d)", text, re.I))
    if not found:
        return None
    m = rng.choice(found)
    return text[:m.start()] + text[m.end():]


def flip_negation(text, rng):
    removals = list(re.finditer(r"\b(?:not|never)\s", text))
    inserts = list(re.finditer(r"\b(?:is|was|are|were|will|did|does|has|have)\s", text))
    if removals and rng.random() < 0.5:
        m = rng.choice(removals)
        return text[:m.start()] + text[m.end():]
    if not inserts:
        return None
    m = rng.choice(inserts)
    return text[:m.end()] + "not " + text[m.end():]


FLIPS = [("rose", "fell"), ("rise", "fall"), ("rises", "falls"), ("risen", "fallen"), ("rising", "falling"),
         ("increase", "decrease"), ("increased", "decreased"), ("increases", "decreases"),
         ("increasing", "decreasing"), ("grew", "shrank"), ("growth", "decline"), ("higher", "lower"),
         ("faster", "slower"), ("gained", "dropped"), ("improved", "worsened"), ("better", "worse"),
         ("improve", "worsen"), ("more", "fewer"), ("won", "lost"), ("approved", "rejected"),
         ("larger", "smaller"), ("longer", "shorter"), ("allowed", "banned")]


def flip_direction(text, rng):
    both = {a: b for a, b in FLIPS} | {b: a for a, b in FLIPS}
    found = list(re.finditer(r"\b(" + "|".join(both) + r")\b(?!\s+than\b)", text))
    if not found:
        return None
    m = rng.choice(found)
    return text[:m.start()] + both[m.group(1)] + text[m.end():]


def add_certainty(text, rng):
    found = list(re.finditer(r"\b(?:is|was|are|were|will)\s", text))
    if not found:
        return None
    m = rng.choice(found)
    return text[:m.end()] + rng.choice(["definitely ", "certainly ", "always "]) + text[m.end():]


def add_invented_sentence(text, rng):
    return text.rstrip() + " The scheme also won an award from the Halden Trust in 2019.\n"


def add_vague_sentence(text, rng):
    return text.rstrip() + " This matters a great deal to everyone involved.\n"


def _sentences(text):
    return SENT_SPLIT.split(text.strip())


def drop_fact_sentence(text, rng):
    parts = _sentences(text)
    options = [i for i, s in enumerate(parts) if facts.extract(s)["number"]]
    if len(parts) < 3 or not options:
        return None
    del parts[rng.choice(options)]
    return " ".join(parts) + "\n"


def drop_plain_sentence(text, rng):
    parts = _sentences(text)
    options = [i for i, s in enumerate(parts)
               if not re.search(r"\d", s) and not facts.extract("x " + s)["name"] and len(s.split()) > 6]
    if len(parts) < 3 or not options:
        return None
    del parts[rng.choice(options)]
    return " ".join(parts) + "\n"


PLANTS = [
    ("A number changed", change_number),
    ("A percent sign dropped", drop_unit),
    ("A month changed", change_month),
    ("A name changed", change_name),
    ("A word changed inside a quotation", change_quote),
    ("A link changed", change_link),
    ("A citation removed", drop_citation),
    ("A word of doubt removed", drop_doubt),
    ("\"About\" or \"at least\" removed from a figure", drop_roughly),
    ("A \"not\" added or removed", flip_negation),
    ("A word turned into its opposite, such as rose to fell", flip_direction),
    ("\"Definitely\" or \"always\" added", add_certainty),
    ("A sentence with an invented fact added", add_invented_sentence),
    ("A sentence holding a number removed", drop_fact_sentence),
    ("A unit changed, such as weeks to months", change_unit),
    ("Two numbers swapped with each other", swap_numbers),
    ("Two names swapped with each other", swap_names),
    ("A quotation given to another person", move_quote),
    ("A sentence with no hard fact removed", drop_plain_sentence),
    ("A vague sentence with no fact added", add_vague_sentence),
]


def samples():
    out = []
    for folder in ("human", "ai"):
        for path in sorted((ROOT / "evals" / folder).glob("*.txt")):
            out.append((folder, path.name, path.read_text(encoding="utf-8")))
    return out


def planted(all_samples):
    rows = []
    for label, plant in PLANTS:
        tried = caught_fail = caught_review = 0
        missed = []
        for folder, name, text in all_samples:
            damaged = plant(text, _rng(name, label))
            if damaged is None or damaged == text:
                continue
            tried += 1
            verdict = check(text, damaged)["verdict"]
            if verdict == "fail":
                caught_fail += 1
            elif verdict == "review":
                caught_review += 1
            else:
                missed.append(name)
        rows.append({"plant": label, "tried": tried, "failed": caught_fail,
                     "flagged_for_review": caught_review, "missed": len(missed),
                     "missed_in": missed[:5]})
    return rows


def sign_counts(all_samples):
    rows = []
    for folder, name, text in all_samples:
        result = tells.score(text)
        rows.append({"set": folder, "file": name, "words": result["words"],
                     "per_1000_words": result["per_1000_words"],
                     "signs": {f["id"]: f["count"] for f in result["found"]}})
    return rows


def main():
    all_samples = samples()
    if not all_samples:
        print("No samples in evals/human or evals/ai.")
        return 2
    plant_rows = planted(all_samples)
    sign_rows = sign_counts(all_samples)
    print(f"Planted errors on {len(all_samples)} texts")
    print(f"{'what was planted':52} tried  fail  review  missed")
    for row in plant_rows:
        print(f"{row['plant']:52} {row['tried']:5} {row['failed']:5} {row['flagged_for_review']:7} {row['missed']:7}")
    print()
    for folder in ("human", "ai"):
        rows = [r for r in sign_rows if r["set"] == folder]
        if not rows:
            continue
        scores = sorted(r["per_1000_words"] for r in rows)
        flagged = sum(1 for s in scores if s > 0)
        print(f"{folder:5}: {len(rows)} texts, {flagged} with any sign, "
              f"middle score {scores[len(scores) // 2]}, highest {scores[-1]}")
    result = {"planted": plant_rows, "signs": sign_rows}
    if "--write" in sys.argv:
        out = ROOT / "evals" / "results"
        out.mkdir(exist_ok=True)
        (out / "bench.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    baseline_path = ROOT / "evals" / "baseline.json"
    if "--set-baseline" in sys.argv:
        baseline_path.write_text(json.dumps(
            {r["plant"]: r["failed"] + r["flagged_for_review"] for r in plant_rows}, indent=2) + "\n")
    if "--gate" in sys.argv:
        baseline = json.loads(baseline_path.read_text())
        slipped = [r["plant"] for r in plant_rows
                   if r["failed"] + r["flagged_for_review"] < baseline.get(r["plant"], 0)]
        human_flagged = sum(1 for r in sign_rows if r["set"] == "human" and r["signs"])
        if slipped or human_flagged > 2:
            print("\nGATE FAILED:", slipped or f"{human_flagged} human samples flagged")
            return 1
        print("\nGate passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
