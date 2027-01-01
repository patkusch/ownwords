"""Claim lock: notice when a rewrite makes a claim stronger, weaker or opposite.

It counts three kinds of small words before and after: words that soften a
claim, words that harden it, and words that negate it.
"""
from __future__ import annotations

import re

# Words that soften a claim, in three groups.
DOUBT = ["may", "might", "could", "possibly", "perhaps", "potentially", "likely",
         "unlikely", "probably", "appears", "appear", "appeared", "seems", "seem",
         "seemed", "suggests", "suggest", "suggested", "indicates", "indicate",
         "indicated", "preliminary", "arguably", "reportedly", "allegedly",
         "thought to", "believed to", "said to be"]   # "it is thought to work" is not "it works"
ROUGHLY = ["approximately", "roughly", "nearly", "almost", "up to", "at least",
           "at most", "estimated", "an estimated", "more than", "less than",
           "fewer than", "over", "under", "about", "around",
           "approx", "c.", "circa", "~", "or so", "some (before a number)",
           "as much as", "as many as", "as high as", "as little as", "as few as", "as low as"]
OFTEN = ["some", "most", "many", "few", "several", "often", "usually",
         "sometimes", "generally", "typically", "tends to", "tend to", "largely",
         "mainly", "mostly", "partly", "in part", "rarely", "occasionally"]
# Words that harden a claim.
CERTAIN = ["proves", "prove", "proved", "proven", "demonstrates", "demonstrate",
           "demonstrated", "confirms", "confirm", "confirmed", "establishes",
           "guarantees", "guarantee", "guaranteed", "always", "all", "every",
           "definitely", "certainly", "clearly", "undoubtedly", "obviously",
           "must", "entirely", "completely", "fully", "the only", "never fails"]
# Words that say which way something went. A rewrite that turns one kind into
# the other has turned the claim round.
UP = ["rise", "rises", "rose", "risen", "rising", "increase", "increases", "increased", "increasing",
      "grow", "grows", "grew", "grown", "growing", "growth", "climb", "climbs", "climbed", "climbing",
      "gain", "gains", "gained", "jump", "jumps", "jumped", "surge", "surges", "surged",
      "soar", "soars", "soared", "soaring", "spiked", "rocketed", "higher", "faster",
      "go up", "goes up", "went up", "gone up", "going up"]
DOWN = ["fall", "falls", "fell", "fallen", "falling", "decrease", "decreases", "decreased", "decreasing",
        "decline", "declines", "declined", "declining", "drop", "drops", "dropped", "dropping",
        "shrink", "shrinks", "shrank", "shrunk", "reduce", "reduces", "reduced", "reduction",
        "plunge", "plunges", "plunged", "slump", "slumped", "tumbled", "plummeted", "sank", "dipped",
        "lower", "slower", "go down", "goes down", "went down", "gone down", "going down"]
# Left out on purpose: "better" and "worse" (more delays is worse, so the two axes cross),
# and "behind", "above", "later" (they mostly mean something else, as in "the reasons behind").
NEGATION_RE = re.compile(
    r"\b(?:not|no(?!\.\s?\d)|never|none|neither|nor|without|cannot|lacks?|lacked|fails? to|failed to"
    r"|hardly|barely|scarcely|nobody|nothing|nowhere)\b"   # "it hardly rained" is nearly "it did not rain"
    r"|n['’]t\b", re.I)
# "Not just X but Y" is a figure of speech, not a real negation.
RHETORICAL_RE = re.compile(
    r"(?:\bnot|n['’]t)\s+(?:just|only|merely|simply|solely)\b|\bno longer just\b"   # "isn’t just" too
    r"|\b(?:do not|don['’]t)\s+(?:hesitate|miss|forget)\b|\bwithout further ado\b|\bno doubt\b"
    r"|\blook no further\b|\bnothing (?:short of|less than)\b"
    r"|\b(?:do not|don['’]t) let\s+(?:\S+\s+){0,4}?hold you back\b", re.I)   # a sales slogan
SENTENCE_RE = re.compile(r"[^.!?\n]+[.!?]+|[^.!?\n]+$", re.M)
NUMBER_NEXT = re.compile(r"\s+(?:[$€£]?\d|a\s|an\s|one\b|two\b|three\b|half\b)", re.I)


def _count(text: str, words: list[str]) -> dict:
    counts = {}
    for word in words:
        if word == "may":
            # Lower case only, so the month of May is not counted.
            hits = len(re.findall(r"\bmay\b", text))
        elif word in ("over", "under", "about", "around"):
            hits = sum(1 for m in re.finditer(rf"\b{word}\b", text, re.I)
                       if NUMBER_NEXT.match(text, m.end()))
        elif word in ("approx", "c.", "circa"):
            # "approx. 50", "c. 1850" and "circa 50": only right before a number
            hits = len(re.findall(rf"(?<!\w){re.escape(word)}\.?\s?(?=[$€£]?\d)", text, re.I))
        elif word == "~":
            hits = len(re.findall(r"~\s?(?=[$€£]?\d)", text))
        elif word == "or so":
            hits = len(re.findall(r"\d[\d,.]*%?\s+(?:\w+\s+)?or so\b", text, re.I))
        elif word == "some (before a number)":
            hits = len(re.findall(r"\bsome\s+(?=[$€£]?\d)", text, re.I))
        elif word == "most":
            # "The most significant" is a comparison, not a count.
            hits = len(re.findall(r"(?<!\bthe )\bmost\b", text, re.I))
        elif word in ("many", "few"):
            # "as many as 40" limits a figure; it is not a how-often word
            hits = len(re.findall(rf"(?<!\bas )\b{word}\b(?!\s+as\b)", text, re.I))
        elif word == "all":
            hits = len(re.findall(r"\ball\b(?!\s+(?:right|in all))", text, re.I))
        else:
            hits = len(re.findall(rf"\b{re.escape(word)}\b", text, re.I))
        if hits:
            counts[word] = hits
    # Longer phrases contain shorter ones ("an estimated" holds "estimated").
    if "an estimated" in counts and "estimated" in counts:
        counts["estimated"] -= counts["an estimated"]
        if counts["estimated"] <= 0:
            del counts["estimated"]
    return counts


def _negations(text: str) -> int:
    return len(NEGATION_RE.findall(text)) - len(RHETORICAL_RE.findall(text))


def _lost(before: dict, after: dict) -> list[str]:
    return sorted(w for w, n in before.items() if after.get(w, 0) < n)


def _gained(before: dict, after: dict) -> list[str]:
    return sorted(w for w, n in after.items() if before.get(w, 0) < n)


def words(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9][\w'’-]*", text))


def sentences(text: str) -> int:
    return sum(1 for s in SENTENCE_RE.findall(text) if words(s) >= 3)


# "Better" and "worse" are their own pair, and so are "more" and "fewer". They are kept
# apart from up and down, because more delays is worse and the pairs would cross.
BETTER = ["improve", "improves", "improved", "improving", "improvement", "improvements", "better"]
WORSE = ["worsen", "worsens", "worsened", "worsening", "worse", "deteriorate", "deteriorated"]
MORE = ["more"]
FEWER = ["fewer", "less"]
HIGHER = ["higher", "highest"]
LOWER = ["lower", "lowest"]   # not "least": "at least" is a different thing
FASTER = ["faster", "quicker", "fastest", "quickest"]
SLOWER = ["slower", "slowest"]
LARGER = ["larger", "bigger", "largest", "biggest", "longer", "longest"]
SMALLER = ["smaller", "smallest", "shorter", "shortest"]
WON = ["won", "wins", "winning", "victory", "beat", "beaten"]
LOST = ["lost", "loses", "losing", "defeat", "defeated"]
APPROVED = ["approved", "approve", "approves", "accepted", "granted", "allowed", "permitted", "passed"]
REFUSED = ["rejected", "reject", "rejects", "declined", "refused", "denied", "banned", "prohibited", "failed"]
MUST = ["must", "required", "mandatory", "compulsory"]
MAY = ["may", "optional", "voluntary"]   # "must sign" turned into "may sign" is no longer a rule
ALL = ["all", "every", "everyone", "always"]
SOME = ["some", "sometimes", "occasionally"]   # "all staff" turned into "some staff" is a smaller claim
MANY = ["many", "most", "lots of", "a lot of"]
FEW = ["few", "hardly any"]   # "few agree" turned into "many agree" says the opposite
ABOVE = ["more than", "over", "at least", "above", "upwards of"]
BELOW = ["less than", "fewer than", "under", "at most", "below", "up to"]   # "over 50" turned into "under 50"
TRUE = ["true", "correct", "accurate"]
FALSE = ["false", "incorrect", "inaccurate", "untrue"]   # "the claim is true" turned into "the claim is false"
FOR = ["supported", "support", "supports", "backed", "backs", "favoured", "favored", "endorsed", "welcomed"]
AGAINST = ["opposed", "oppose", "opposes", "resisted", "objected", "criticised", "criticized"]   # staff backed the plan, or fought it
HIRED = ["hired", "hires", "hiring", "recruited", "recruits", "took on"]
FIRED = ["fired", "fires", "dismissed", "sacked", "laid off", "lays off", "let go"]
GENTLY = ["slightly", "marginally", "modestly", "a little", "somewhat"]
SHARPLY = ["sharply", "dramatically", "substantially", "steeply", "markedly", "hugely"]   # "rose slightly" is not "rose sharply"
OPENED = ["opened", "opens", "reopened", "launched"]
CLOSED = ["closed", "closes", "shut", "shuts"]   # a shop that opened, or one that closed
PROFIT = ["profit", "profits", "surplus"]
LOSS = ["loss", "losses", "deficit"]   # a profit is not a loss
POSITIVE = ["positive"]
NEGATIVE = ["negative"]   # a positive result, or a negative one
MAJORITY = ["majority"]
MINORITY = ["minority"]   # most people, or a few
UPHELD = ["upheld", "upholds"]
OVERTURNED = ["overturned", "overturns", "quashed", "struck down"]   # a court that kept a ruling, or threw it out
INCLUDED = ["included", "includes"]
EXCLUDED = ["excluded", "excludes"]   # who was in the study, or left out
MAXIMUM = ["maximum", "max"]
MINIMUM = ["minimum"]   # the top fee, or the bottom one. Not "min": "5 min" is minutes
STRONGER = ["strengthen", "strengthens", "strengthened", "stronger"]
WEAKER = ["weaken", "weakens", "weakened", "weaker"]   # rules that made a law stronger, or weaker
PAIRS = [(ABOVE, BELOW), (ALL, SOME), (MANY, FEW), (MUST, MAY), (UP, DOWN), (BETTER, WORSE), (MORE, FEWER), (HIGHER, LOWER), (FASTER, SLOWER), (LARGER, SMALLER), (WON, LOST),
         (APPROVED, REFUSED), (TRUE, FALSE), (FOR, AGAINST), (HIRED, FIRED), (GENTLY, SHARPLY),
         (OPENED, CLOSED),
         (PROFIT, LOSS),
         (POSITIVE, NEGATIVE),
         (MAJORITY, MINORITY),
         (UPHELD, OVERTURNED),
         (INCLUDED, EXCLUDED),
         (MAXIMUM, MINIMUM),
         (STRONGER, WEAKER)]


NOT_JUST_BEFORE = re.compile(r"\b(?:not|never|no|n['’]t)\s+(?:\w+\s+)?$", re.I)


def _ways(text: str, one: list, other: list) -> list[tuple]:
    """Each word from one pair of opposites, with the meaning-carrying words around it."""
    from .added import _content
    side = {w: "one" for w in one} | {w: "other" for w in other}
    pattern = re.compile(r"\b(" + "|".join(sorted(side, key=len, reverse=True)) + r")\b(?!\s+than\b)", re.I)
    own = set(_content(" ".join(side)))
    found = []
    for match in pattern.finditer(text):
        left = re.split(r"[.!?\n]", text[max(0, match.start() - 60):match.start()])[-1]
        if NOT_JUST_BEFORE.search(left):
            continue   # "did not reduce" says nothing went down, so it is not a direction
        right = re.split(r"[.!?\n]", text[match.end():match.end() + 60])[0]
        near = set(_content(left)[-3:] + _content(right)[:3]) - own
        found.append((match.group(1).lower(), side[match.group(1).lower()], near))
    return found


def turned_round(before: str, after: str) -> list[str]:
    """Places where the rewrite says "fell" about the thing the original said "rose" about."""
    out = []
    for one, other in PAIRS:
        was, now = _ways(before, one, other), _ways(after, one, other)
        count = {(when, way): sum(1 for _, w, _ in found if w == way)
                 for when, found in (("was", was), ("now", now)) for way in ("one", "other")}
        for word, way, near in now:
            against = "other" if way == "one" else "one"
            if not (count["now", way] > count["was", way] and count["now", against] < count["was", against]):
                continue
            opposite = [w for w, o, n in was if o == against and n & near]
            same = [w for w, o, n in was if o == way and n & near]
            if opposite and not same:
                out.append(f'"{opposite[0]}" before, "{word}" after')
    return list(dict.fromkeys(out))


# Words that narrow a claim: "only Ana came" and "staff sign unless exempt" say less than
# "Ana came" and "staff sign". "Not only" is a figure of speech, so it is not counted.
LIMIT_RE = re.compile(r"(?<!\bnot )(?<!\bif )\b(?:only|unless|except|excluding|apart from|solely)\b"
                      # "one of the largest" and "among the first" say less than "the largest" and "the first"
                      r"|\b(?:one of the|among the)\s+(?:\w+est|first|last|best|worst|top|leading|biggest)\b", re.I)


def _limits(text: str) -> int:
    return len(LIMIT_RE.findall(text))


# "Unsafe" and "safe", "ineffective" and "effective" say opposite things. "In-" and "im-" make an opposite
# only on words shaped like adjectives, so "inform" is not "form" turned round.
PREFIX_RE = re.compile(r"^(?:un|non-?)(?P<a>[a-z]{4,})$"
                       r"|^(?:in|im|il|ir)(?P<b>[a-z]{3,}(?:ible|able|ive|ent|ant|al|ate|ete|ect|ure|ise|ure|ic|ar))$")


def opposites(before: str, after: str) -> list[str]:
    """Words one text writes with "un-" or "in-" and the other writes without."""
    texts = {"before": before, "after": after}
    a = {w.lower() for w in re.findall(r"[A-Za-z][a-z-]+", before)}
    b = {w.lower() for w in re.findall(r"[A-Za-z][a-z-]+", after)}
    out = []
    for one, other, side, label in ((a, b, "after", "{w} before, {root} after"), (b, a, "before", "{root} before, {w} after")):
        for w in sorted(one - other):
            match = PREFIX_RE.match(w)
            root = match and (match.group("a") or match.group("b"))
            if not (root and root in other and root not in one):
                continue
            if re.search(rf"\bless\s+(?:and\s+less\s+)?{root}\b", texts[side], re.I):
                continue   # "less efficient" is near enough "inefficient"
            out.append(label.format(w=w, root=root))
    return out


def compare(before: str, after: str) -> list[dict]:
    findings = []
    doubt_a, doubt_b = _count(before, DOUBT), _count(after, DOUBT)
    rough_a, rough_b = _count(before, ROUGHLY), _count(after, ROUGHLY)
    often_a, often_b = _count(before, OFTEN), _count(after, OFTEN)
    sure_a, sure_b = _count(before, CERTAIN), _count(after, CERTAIN)

    doubt_dropped = sum(doubt_b.values()) < sum(doubt_a.values())
    if doubt_dropped:
        findings.append({"level": "fail", "kind": "doubt-removed",
                         "detail": ", ".join(_lost(doubt_a, doubt_b))})
    if sum(rough_b.values()) < sum(rough_a.values()):
        findings.append({"level": "fail", "kind": "roughly-removed",
                         "detail": ", ".join(_lost(rough_a, rough_b))})
    if sum(often_b.values()) < sum(often_a.values()):
        findings.append({"level": "review", "kind": "how-often-removed",
                         "detail": ", ".join(_lost(often_a, often_b))})
    if sum(sure_b.values()) > sum(sure_a.values()):
        findings.append({"level": "fail" if doubt_dropped else "review",
                         "kind": "certainty-added",
                         "detail": ", ".join(_gained(sure_a, sure_b))})
    limits_a, limits_b = _limits(before), _limits(after)
    if limits_b < limits_a:
        findings.append({"level": "review", "kind": "limit-removed",
                         "detail": f"{limits_a} before, {limits_b} after"})
    for detail in turned_round(before, after):
        findings.append({"level": "review", "kind": "direction-changed", "detail": detail})
    neg_a, neg_b = _negations(before), _negations(after)
    # "unclear" rewritten as "not clear" keeps the meaning: the "un-" and the "not" are one negation each.
    turned = opposites(before, after)
    lost_prefix = sum(1 for d in turned if PREFIX_RE.match(d.split()[0]))
    if neg_a + lost_prefix == neg_b + len(turned) - lost_prefix:
        turned, neg_b = [], neg_a
    for detail in turned:
        findings.append({"level": "fail", "kind": "opposite-word", "detail": detail})
    if neg_a != neg_b:
        findings.append({"level": "fail", "kind": "negation-changed",
                         "detail": f"{neg_a} before, {neg_b} after"})

    words_a, words_b = words(before), words(after)
    if words_a and not words_b:   # nothing left at all: no single fact check would say so
        findings.append({"level": "fail", "kind": "text-gone", "detail": f"{words_a} words before, none after"})
    sent_a, sent_b = sentences(before), sentences(after)
    if words_a >= 20:
        if words_b > words_a * 1.2:
            findings.append({"level": "review", "kind": "text-grew",
                             "detail": f"{words_a} words before, {words_b} after"})
        if words_b < words_a * 0.5:
            findings.append({"level": "review", "kind": "text-halved",
                             "detail": f"{words_a} words before, {words_b} after"})
    if sent_b > sent_a * 1.34 + 1:
        findings.append({"level": "review", "kind": "sentences-added",
                         "detail": f"{sent_a} before, {sent_b} after"})
    from . import added
    for sentence in added.new_sentences(before, after)[:5]:
        findings.append({"level": "review", "kind": "sentence-new", "detail": f'"{sentence}"'})
    for part in added.new_parts(before, after)[:5]:
        findings.append({"level": "review", "kind": "part-new", "detail": f'"{part}"'})
    return findings
