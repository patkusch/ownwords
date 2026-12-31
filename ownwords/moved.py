"""Find facts that are still on the page but no longer in the right place.

The fact lock compares lists. A rewrite can keep every number and every date
and still say something different, by moving them. This looks for two ways
that happens:

- A date lost a part. "3 March 2025 to June 2025" becomes "March 3 to June
  2025". The year is still there, but it no longer belongs to the first date.
- Two numbers changed places. "12 clinics and 40 staff" becomes "40 clinics
  and 12 staff".

Both are reported for a person to look at. Neither fails a rewrite on its
own, because honest rewording can look the same.
"""
from __future__ import annotations

import re
from collections import Counter
from decimal import Decimal

from . import facts
from .added import SMALL, _stem

_MONTH = "|".join(sorted([*facts.MONTHS, "may"], key=len, reverse=True))
_DAY = r"(\d{1,2})(?:st|nd|rd|th)?"
_YEAR = r"((?:19|20)\d{2})"
_TO = r"\s*(?:to|and|until|through|-|–|—)\s*"
# "3 March 2025", "3rd of March", "March 3, 2025", "March 2025", "12 to 14 June", "June 12th to 14th, 2026"
DATE_RE = re.compile(
    rf"(?:\b(?:{_DAY}{_TO})?{_DAY}\s+(?:of\s+)?)?\b({_MONTH})\b\.?"
    rf"(?:\s+{_DAY}(?:{_TO}{_DAY})?\b(?!\s*(?:%|percent)))?(?:,?\s+{_YEAR}\b)?",
    re.I,
)
NUMBER_RE = re.compile(r"(?<![\w/:.-])(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?![\w/:-])")
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'’-]*")


def _dates(text: str) -> dict:
    """For each month named, the days and years written right beside it."""
    found: dict = {}
    for match in DATE_RE.finditer(facts.URL_RE.sub(" ", text)):
        first, second, month, third, fourth, year = match.groups()
        days = [d for d in (first, second, third, fourth) if d]
        if not month[0].isupper():
            continue
        if month.lower() == "may" and not (days or year):
            continue  # "may" the verb
        name = facts.MONTHS.get(month.lower(), "may")
        entry = found.setdefault(name, {"day": set(), "year": set(), "as": month})
        entry["day"].update(str(int(d)) for d in days if 1 <= int(d) <= 31)
        if year:
            entry["year"].add(year)
    return found


def dates_reshaped(before: str, after: str) -> list[str]:
    """Months still named whose day or year is still on the page, but no longer beside them."""
    was, now = _dates(before), _dates(after)
    lost = []
    for month, parts in was.items():
        if month not in now:
            continue  # a missing month is already a failed date
        for kind in ("day", "year"):
            for value in sorted(parts[kind] - now[month][kind]):
                if not re.search(rf"(?<![\w.,]){value}(?:st|nd|rd|th)?(?![\w%]|[.,]\d)", after):
                    continue  # the number itself is gone, and that already fails
                lost.append(f"{parts['as']} had the {kind} {value} beside it")
    return lost


def _neighbours(text: str, start: int, end: int) -> tuple:
    """The meaning-carrying word just before a place in the text, and the one just after."""
    def words(chunk: str) -> list:
        return [_stem(w) for w in WORD_RE.findall(chunk)
                if w.lower() not in SMALL and _stem(w) not in SMALL and w.lower() not in facts.MONTHS]
    left = words(re.split(r"[.!?\n]|\d", text[max(0, start - 80):start])[-1])
    right = words(re.split(r"[.!?\n]|\d", text[end:end + 80])[0])
    return (left[-1] if left else "", right[0] if right else "")


def _beside(text: str) -> dict:
    """For each number, the words beside every place it appears."""
    text = facts.URL_RE.sub(lambda m: " " * len(m.group(0)), text)
    found: dict = {}
    for match in NUMBER_RE.finditer(text):
        found.setdefault(match.group(0).replace(",", ""), []).append(_neighbours(text, match.start(), match.end()))
    return found


def _beside_names(text: str, names: set) -> dict:
    """For each name, the words beside every place it appears."""
    text = facts.URL_RE.sub(lambda m: " " * len(m.group(0)), text)
    found: dict = {}
    for name in names:
        for match in re.finditer(rf"(?<![\w'’-]){re.escape(name)}(?![\w-])", text):
            found.setdefault(name, []).append(_neighbours(text, match.start(), match.end()))
    return found


def _swapped(was: dict, now: dict) -> list[str]:
    """Pairs that each now sit where the other one sat."""
    shared = sorted(k for k in was if k in now)
    moved_from = {k: Counter(was[k]) - Counter(now[k]) for k in shared}   # places it left
    moved_to = {k: Counter(now[k]) - Counter(was[k]) for k in shared}     # places it turned up
    pairs = []
    for i, a in enumerate(shared):
        for b in shared[i + 1:]:
            # Both neighbours match, even where one side has no word.
            if moved_to[a] & moved_from[b] and moved_to[b] & moved_from[a]:
                pairs.append(f"{a} and {b}")
                continue
            if not (len(was[a]) == len(now[a]) == len(was[b]) == len(now[b]) == 1):
                continue
            for side in (1, 0):   # the word after first, then the word before
                a_was, b_was, a_now, b_now = was[a][0][side], was[b][0][side], now[a][0][side], now[b][0][side]
                if a_was and b_was and a_was != b_was and a_now == b_was and b_now == a_was:
                    pairs.append(f"{a} and {b}")
                    break
    return pairs


def numbers_swapped(before: str, after: str) -> list[str]:
    """Pairs of numbers that each now sit where the other one sat."""
    return _swapped(_beside(before), _beside(after))


def _name_like(text: str) -> set:
    """Names, plus capitalised words that open a sentence and are never written small."""
    found = facts.extract(text)
    openers = {m.group(1) for m in re.finditer(r"(?:^|[.!?]\s+|\n)([A-Z][a-z]{2,})\b", text)}
    titles = {"Mr", "Ms", "Dr", "St", "Jr", "Sr", "Mt", "Mx"}   # "Bo" is a name; "Dr" is not one on its own
    return {n for n in found["name"] if len(n) > 1 and n not in titles} | {
        w for w in openers if w.lower() not in found["_lower"] and w.lower() not in facts.FUNCTION_WORDS
        and w.lower() not in SMALL and w.lower() not in facts.MONTHS}


def names_swapped(before: str, after: str) -> list[str]:
    """Pairs of names that each now sit where the other one sat."""
    names = _name_like(before)
    return _swapped(_beside_names(before, names), _beside_names(after, names))


def _speakers(text: str, names: set) -> dict:
    """For each quotation, the name written nearest to it in the same sentence."""
    found: dict = {}
    if not names:
        return found
    name_re = re.compile(r"(?<![\w'’-])(" + "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True)) + r")(?![\w-])")
    for quote in facts.QUOTE_RE.finditer(text):
        words = facts._clean_quote(quote.group(1))
        if len(words.split()) < 2:
            continue
        left = text[max(0, quote.start() - 120):quote.start()]
        left = re.split(r"[.!?]\s|\n", left)[-1]
        right = re.split(r"[.!?]\s|\n", text[quote.end():quote.end() + 120])[0]
        before, after = name_re.findall(left), name_re.findall(right)
        nearest = None
        if before:
            nearest = (len(left) - left.rfind(before[-1]), before[-1])
        if after and (nearest is None or right.find(after[0]) < nearest[0]):
            nearest = (right.find(after[0]), after[0])
        if nearest:
            found[words] = nearest[1]
    return found


def speakers_changed(before: str, after: str) -> list[str]:
    """Quotations that now sit beside a different person from the original."""
    names = _name_like(before)
    was, now = _speakers(before, names), _speakers(after, names)
    def same_person(a: str, b: str) -> bool:
        # "Tariq" and "Aziz" are one person if the original writes them side by side.
        return a == b or bool(re.search(rf"\b(?:{re.escape(a)}\s+{re.escape(b)}|{re.escape(b)}\s+{re.escape(a)})\b", before))
    return [f"{was[q]} before, {now[q]} after" for q in was if q in now and not same_person(was[q], now[q])]


# Words that say what a number measures. Each line is one kind of measure.
_UNIT_LINES = """
second seconds sec secs | minute minutes min mins | hour hours hr hrs | day days | week weeks | month months | year years yr yrs | decade decades
mm millimetre millimetres millimeter millimeters | cm centimetre centimetres centimeter centimeters | metre metres meter meters | km kilometre kilometres kilometer kilometers | mile miles mi | foot feet ft | inch inches | yard yards
mg milligram milligrams | gram grams | kg kilogram kilograms kilo kilos | tonne tonnes ton tons | lb lbs | ounce ounces oz
ml millilitre millilitres milliliter milliliters | litre litres liter liters l | gallon gallons | pint pints
"""
UNITS = {word: names.split()[0] for line in _UNIT_LINES.strip().splitlines()
         for names in line.split("|") for word in names.split()}
UNIT_RE = re.compile(r"(?<![\w.,])(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?[\s-]?(" + "|".join(sorted(UNITS, key=len, reverse=True)) + r")\b", re.I)


def _units(text: str) -> dict:
    """For each number with a unit after it, the units it is written with."""
    found: dict = {}
    for match in UNIT_RE.finditer(facts.URL_RE.sub(" ", text)):
        number = match.group(1).replace(",", "") + (match.group(2) or "")
        found.setdefault(number, {}).setdefault(UNITS[match.group(3).lower()], match.group(3))
    return found


def units_changed(before: str, after: str) -> list[str]:
    """Numbers that are still there but now measure something else: "12 weeks" to "12 months"."""
    was, now = _units(before), _units(after)
    out = []
    for number in sorted(was):
        if number not in now:
            continue
        gone, new = sorted(set(was[number]) - set(now[number])), sorted(set(now[number]) - set(was[number]))
        if gone and new:
            out.append(f"{number} {was[number][gone[0]]} before, {number} {now[number][new[0]]} after")
    return out


# How big each unit is, for the units that convert exactly. Months, years and miles are
# left out: a month is not a fixed number of days, and a mile is not a round number of km.
SIZE = {"second": ("time", 1), "minute": ("time", 60), "hour": ("time", 3600), "day": ("time", 86400),
        "week": ("time", 604800),
        "mm": ("length", Decimal("0.001")), "cm": ("length", Decimal("0.01")), "metre": ("length", 1),
        "km": ("length", 1000),
        "mg": ("weight", Decimal("0.001")), "gram": ("weight", 1), "kg": ("weight", 1000),
        "tonne": ("weight", 1000000),
        "ml": ("volume", Decimal("0.001")), "litre": ("volume", 1)}


def _amounts(text: str) -> list[tuple]:
    """Each number with a unit after it: (number as the fact lock writes it, kind, size in base units, as written)."""
    found = []
    for match in UNIT_RE.finditer(facts.URL_RE.sub(" ", text)):
        unit = UNITS[match.group(3).lower()]
        if unit not in SIZE:
            continue
        value = Decimal(match.group(1).replace(",", "") + (match.group(2) or ""))
        kind, size = SIZE[unit]
        found.append((facts._canon(value), kind, value * Decimal(size), match.group(0)))
    return found


def conversions(before: str, after: str) -> list[tuple]:
    """Amounts written in another unit with the same value: "90 minutes" to "1.5 hours"."""
    was, now = _amounts(before), _amounts(after)
    out = []
    for number, kind, base, written in was:
        for other, kind_now, base_now, written_now in now:
            if kind == kind_now and base == base_now and number != other:
                out.append((number, other, f"{written} before, {written_now} after"))
                break
    return out



_SENTENCE_RE = re.compile(r"[^.!?\n]+[.!?]?")


def _openers(text: str) -> dict:
    """For each sentence of four words or more: the words after the first, and the first word."""
    out: dict = {}
    for sentence in _SENTENCE_RE.findall(text.replace("’", "'")):
        words = re.findall(r"[A-Za-z][\w'-]*", sentence)
        if len(words) >= 4:
            out.setdefault(tuple(w.lower() for w in words[1:]), []).append(words[0])
    return out


def openers_changed(before: str, after: str) -> list[str]:
    """A sentence that is the same but for its first word, where that word looks like a name.

    "Acme paid the fine" to "Bolt paid the fine". A name that opens a sentence is not counted as
    a name by the fact lock, because every sentence opens with a capital letter.
    """
    plain = before.replace("’", "'")
    small_words = {w.lower() for w in re.findall(r"\b[a-z][\w'-]*", plain)}
    every_word = {w.lower() for w in re.findall(r"[A-Za-z][\w'-]*", plain)}
    common = facts.FUNCTION_WORDS | SMALL | set(facts.MONTHS) | set(facts.DAYS)
    was, now = _openers(before), _openers(after)
    out = []
    for rest, firsts in now.items():
        for old in was.get(rest, []):
            for new in firsts:
                if (old != new and old[0].isupper() and new[0].isupper() and old.lower() not in small_words
                        and old.lower() not in common and new.lower() not in common
                        and new.lower() not in every_word):
                    out.append(f"{old} before, {new} after")
    return out
