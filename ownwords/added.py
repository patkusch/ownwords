"""Find sentences in a rewrite that came from nowhere.

A rewrite may reword a sentence. It may not add one. This looks at each
sentence of the rewrite and asks how many of its meaning-carrying words can
be found anywhere in the original. If most cannot, the sentence is reported
for a person to look at.

It also looks inside longer sentences. A part between commas that is mostly
new words is reported too, because a rewrite can tuck a new claim in front of
a true one.

It only compares words. A new sentence built from words the original already
used is not noticed.
"""
from __future__ import annotations

import re

from . import facts

# Words that carry no meaning of their own. They are ignored.
SMALL = set("""
a about above after again all also am an and any are aren as at be because been before being below
between both but by can cannot could couldn did didn do does doesn doing don down during each either
few for from further had hadn has hasn have haven having he her here hers herself him himself his how
i if in into is isn it its itself just ll me more most much must my myself neither no nor not now of
off on once one only or other our ours ourselves out over own re s same shall she should shouldn so
some such t than that the their theirs them themselves then there these they this those through to too
under until up us ve very was wasn we were weren what when where which while who whom whose why will
with won would wouldn you your yours yourself yourselves yet ever still even though although whether
may might per via upon within without among around against let lets got get gets getting d m
""".split())
MOSTLY_NEW = 0.75
PART_MOSTLY_NEW = 0.6      # for a part of a sentence, with at least two new words out of three or more
SENTENCE_RE = re.compile(r"(?<=[.!?])[\"'”’)*]*\s+|\n+")   # a dot inside "2.4" or "v0.3" does not end a sentence
CLAUSE_RE = re.compile(r"[,;:]\s+|\s+[—–-]\s+")
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'’-]*")


# Short forms a rewrite often spells out: "Thurs" and "Thursday" are the same word.
SHORT_FORMS = {"mon": "monday", "tue": "tuesday", "tues": "tuesday", "wed": "wednesday", "thu": "thursday",
               "thur": "thursday", "thurs": "thursday", "fri": "friday", "sat": "saturday", "sun": "sunday",
               "jan": "january", "feb": "february", "mar": "march", "apr": "april", "jun": "june", "jul": "july",
               "aug": "august", "sep": "september", "sept": "september", "oct": "october", "nov": "november",
               "dec": "december", "dept": "department", "govt": "government", "approx": "approximately",
               "info": "information", "admin": "administration", "mgmt": "management",
               "ft": "feet", "foot": "feet", "km": "kilometre", "kms": "kilometre", "kg": "kilogram", "kgs": "kilogram",
               "lb": "pound", "lbs": "pound", "hr": "hour", "hrs": "hour", "min": "minute", "mins": "minute",
               "sec": "second", "secs": "second", "yr": "year", "yrs": "year", "wk": "week", "wks": "week",
               "fortnight": "week", "mi": "mile", "cm": "centimetre", "mm": "millimetre", "ml": "millilitre"}


def _stem(word: str) -> str:
    word = re.sub(r"['’](s|d|ll|ve|re|t|m)$", "", word.lower()).strip("'’-")
    word = SHORT_FORMS.get(word, word)
    for ending in ("ies", "ing", "ed", "es", "ly", "s"):
        if word.endswith(ending) and len(word) - len(ending) >= 3:
            return word[: -len(ending)]
    return word


# Numbers written as words ("five", "third", "number") are facts: the fact lock checks them, so they
# are not new wording when the other text writes them in figures.
NUMBER_TALK = set(facts.NUMBER_WORDS) | set(facts.UNITS) | set(facts.ORDINAL_UNITS) | set(facts.LONE_ORDINALS) \
    | set(facts.TENS) | set(facts.DECADE_WORDS) | {_stem(w) for w in facts.DECADE_WORDS} | set(facts.FRACTIONS) | {"number", "numb"}


def _content(text: str) -> list[str]:
    text = re.sub(r"%|\bper\s+cent\b|\bpct\b", " percent", text, flags=re.I)   # one word, three spellings
    text = re.sub(r"\bQ([1-4])\b", lambda m: " " + ("first", "second", "third", "fourth")[int(m.group(1)) - 1] + " quarter",
                  text, flags=re.I)   # Q1 is the first quarter
    return [_stem(w) for w in WORD_RE.findall(text) if w.lower().strip("'’") not in SMALL | NUMBER_TALK
            and _stem(w) not in SMALL]


def _prose(text: str) -> str:
    """Leave out links, email addresses and quotations. The fact lock covers those."""
    for pattern in (facts.URL_RE, facts.EMAIL_RE, facts.QUOTE_RE, facts.CLOCK_WORDS_RE):
        text = pattern.sub(" ", text)
    # N.H.S. is NHS: its dots do not end a sentence
    return re.sub(r"(?<![\w.])((?:[A-Z]\.){2,4})(?=\s+[a-z])", lambda m: m.group(1).replace(".", ""), text)


def new_sentences(before: str, after: str, share: float = MOSTLY_NEW) -> list[str]:
    """Sentences in `after` whose words are mostly absent from `before`."""
    known = set(_content(before))
    starts = {w[:5] for w in known if len(w) >= 5}
    out = []
    for sentence in SENTENCE_RE.split(_prose(after)):
        sentence = sentence.strip()
        if len(WORD_RE.findall(sentence)) < 3:
            continue
        content = _content(sentence)
        if not content:
            continue
        fresh = [w for w in content if w not in known and not (len(w) >= 5 and w[:5] in starts)]
        if len(fresh) / len(content) >= share:
            out.append(sentence)
    return out


def new_parts(before: str, after: str, share: float = PART_MOSTLY_NEW) -> list[str]:
    """Parts of longer sentences in `after` whose words are mostly absent from `before`.

    A sentence already reported whole by `new_sentences` is left out.
    """
    known = set(_content(before))
    starts = {w[:5] for w in known if len(w) >= 5}
    whole = set(new_sentences(before, after))
    out = []
    for sentence in SENTENCE_RE.split(_prose(after)):
        sentence = sentence.strip()
        parts = CLAUSE_RE.split(sentence)
        if sentence in whole or len(parts) < 2:
            continue
        for part in parts:
            content = _content(part)
            if len(content) < 3:
                continue
            fresh = [w for w in content if w not in known and not (len(w) >= 5 and w[:5] in starts)]
            if len(fresh) >= 2 and len(fresh) / len(content) >= share:
                out.append(part.strip())
    return out


def new_text(before: str, after: str) -> list[str]:
    """Every sentence or part of a sentence that may be new."""
    return new_sentences(before, after) + new_parts(before, after)
