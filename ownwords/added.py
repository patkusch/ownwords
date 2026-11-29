"""Find sentences in a rewrite that came from nowhere.

A rewrite may reword a sentence. It may not add one. This looks at each
sentence of the rewrite and asks how many of its meaning-carrying words can
be found anywhere in the original. If most cannot, the sentence is reported
for a person to look at.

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
SENTENCE_RE = re.compile(r"(?<=[.!?])[\"'”’)*]*\s+|\n+")   # a dot inside "2.4" or "v0.3" does not end a sentence
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'’-]*")


def _stem(word: str) -> str:
    word = re.sub(r"['’](s|d|ll|ve|re|t|m)$", "", word.lower()).strip("'’-")
    for ending in ("ies", "ing", "ed", "es", "ly", "s"):
        if word.endswith(ending) and len(word) - len(ending) >= 3:
            return word[: -len(ending)]
    return word


def _content(text: str) -> list[str]:
    return [_stem(w) for w in WORD_RE.findall(text) if w.lower().strip("'’") not in SMALL and _stem(w) not in SMALL]


def _prose(text: str) -> str:
    """Leave out links, email addresses and quotations. The fact lock covers those."""
    for pattern in (facts.URL_RE, facts.EMAIL_RE, facts.QUOTE_RE):
        text = pattern.sub(" ", text)
    return text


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
