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


def _beside(text: str) -> dict:
    """For each number, the meaning-carrying word just before it and the one just after."""
    text = facts.URL_RE.sub(lambda m: " " * len(m.group(0)), text)
    found: dict = {}
    for match in NUMBER_RE.finditer(text):
        def words(chunk: str) -> list:
            return [_stem(w) for w in WORD_RE.findall(chunk)
                    if w.lower() not in SMALL and _stem(w) not in SMALL and w.lower() not in facts.MONTHS]
        left = words(re.split(r"[.!?\n]|\d", text[max(0, match.start() - 80):match.start()])[-1])
        right = words(re.split(r"[.!?\n]|\d", text[match.end():match.end() + 80])[0])
        key = match.group(0).replace(",", "")
        found.setdefault(key, []).append((left[-1] if left else "", right[0] if right else ""))
    return found


def numbers_swapped(before: str, after: str) -> list[str]:
    """Pairs of numbers that each now sit where the other one sat."""
    was, now = _beside(before), _beside(after)
    shared = sorted(n for n in was if n in now and len(was[n]) == 1 and len(now[n]) == 1)
    pairs = []
    for i, a in enumerate(shared):
        for b in shared[i + 1:]:
            if was[a][0] != was[b][0] and now[a][0] == was[b][0] and now[b][0] == was[a][0]:
                pairs.append(f"{a} and {b}")   # both neighbours match, even where one side has no word
                continue
            for side in (1, 0):   # the word after the number first, then the word before
                a_was, b_was, a_now, b_now = was[a][0][side], was[b][0][side], now[a][0][side], now[b][0][side]
                if a_was and b_was and a_was != b_was and a_now == b_was and b_now == a_was:
                    pairs.append(f"{a} and {b}")
                    break
    return pairs
