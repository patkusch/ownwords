"""Add a few small, human slips to a text: spelling, grammar, punctuation, spacing.

The slips never touch a fact. Numbers, names, quotations, links, citations,
code and headings are left exactly as they are, and so are the small words
that carry how sure a claim is.
"""
from __future__ import annotations

import random
import re

from . import claims, facts

# Misspellings people really make. Lower-case words only.
MISSPELL = {
    "the": "teh", "because": "becuase", "separate": "seperate",
    "receive": "recieve", "received": "recieved", "until": "untill",
    "tomorrow": "tommorow", "occurred": "occured", "necessary": "neccessary",
    "which": "wich", "their": "thier", "really": "realy", "beginning": "begining",
    "different": "diffrent", "immediately": "immediatly", "happened": "happend",
    "experience": "experiance", "already": "allready", "address": "adress",
    "weird": "wierd", "friend": "freind", "government": "goverment",
    "accommodate": "accomodate", "business": "buisness", "calendar": "calender",
    "finally": "finaly", "interesting": "intresting", "successful": "succesful",
    "with": "wiht", "that": "taht", "from": "form", "just": "jsut", "about": "abuot",
}
APOSTROPHE = {"it's": "its", "that's": "thats", "let's": "lets", "you're": "youre",
              "they're": "theyre", "we've": "weve", "i'm": "im", "there's": "theres",
              "what's": "whats", "i've": "ive"}
# Word mix-ups people really make. The wrong word sounds the same or nearly the same.
MIXUP = {"you're": "your", "they're": "their", "their": "there", "its": "it's", "than": "then",
         "too": "to", "affect": "effect", "lose": "loose", "who's": "whose", "a lot": "alot",
         "there are": "there's", "every day": "everyday", "into": "in to"}
DOUBLED = ("the", "to", "and", "of", "in", "that", "is")
# Slips that look odd if they turn up more than once in a text.
ONCE = {"doubled word", "small first letter", "doubled comma", "space before comma", "have as of", "full stop"}
SMALL_START = ("The", "It", "We", "This", "That", "But", "And", "So", "They", "There")
JOINERS = "but|and|so|which|because"

# The four kinds a person can ask for, and the slips that belong to each.
KINDS = {
    "spelling": ("spelling",),
    "grammar": ("word mix-up", "have as of", "doubled word", "small i", "small first letter"),
    "punctuation": ("apostrophe", "comma", "inner comma", "doubled comma", "full stop"),
    "spacing": ("spacing", "no space", "extra space", "space before comma"),
}

OPENERS = ["However", "So", "Also", "Then", "Still", "Now", "Unfortunately",
           "Luckily", "Honestly", "Overall", "Finally", "Meanwhile", "Of course"]

_KEEP_WORDS = {w for group in (claims.DOUBT, claims.ROUGHLY, claims.OFTEN, claims.CERTAIN)
               for phrase in group for w in phrase.split()}
_PROTECT = [facts.URL_RE, facts.EMAIL_RE, facts.QUOTE_RE, facts.BRACKET_CITE_RE,
            facts.AUTHOR_CITE_RE, re.compile(r"`[^`\n]+`"), re.compile(r"```.*?```", re.S),
            re.compile(r"\*\*[^*\n]+\*\*"), re.compile(r"(?m)^\s*#.*$"),
            re.compile(r"\[[^\]\n]*\]\([^)\n]*\)"), re.compile(r"\S*\d\S*")]


def _protected(text: str) -> list[bool]:
    mask = [False] * len(text)
    for pattern in _PROTECT:
        for match in pattern.finditer(text):
            for index in range(match.start(), match.end()):
                mask[index] = True
    return mask


def _candidates(text: str) -> dict[str, list[tuple[int, int, str, str]]]:
    """Every slip that could be made, grouped by kind: (start, end, new, note)."""
    mask = _protected(text)
    free = lambda a, b: not any(mask[a:b])
    near = lambda a, b: free(max(a - 1, 0), min(b + 1, len(text)))
    out = {slip: [] for group in KINDS.values() for slip in group}
    for match in re.finditer(r"[A-Za-z]+(?:['’][A-Za-z]+)?", text):
        word, a, b = match.group(0), match.start(), match.end()
        if not free(a, b):
            continue
        plain = word.replace("’", "'")
        if plain in MISSPELL and plain not in _KEEP_WORDS:
            out["spelling"].append((a, b, MISSPELL[plain], f"\"{word}\" spelled \"{MISSPELL[plain]}\""))
        if plain.lower() in APOSTROPHE and (plain.islower() or plain in ("I'm", "I've")):
            new = APOSTROPHE[plain.lower()]
            out["apostrophe"].append((a, b, new, f"apostrophe dropped from \"{word}\""))
        if word == "I" and a > 0 and text[a - 1] == " " and text[b:b + 1] == " " and text[a - 2:a - 1] not in ".!?":
            out["small i"].append((a, b, "i", "\"I\" written as a small \"i\""))
    for opener in OPENERS:
        for match in re.finditer(rf"(?:(?<=[.!?]\s)|(?m:^)){opener},(?= )", text):
            comma = match.end() - 1
            if free(match.start(), match.end()):
                out["comma"].append((comma, comma + 1, "", f"comma dropped after \"{opener}\""))
    for match in re.finditer(r"(?<=[a-z]{4})\. (?=[A-Z])", text):
        if free(match.start(), match.end()):
            out["spacing"].append((match.start(), match.end(), ".  ", "two spaces after a full stop"))
    # Grammar: the wrong one of two words that sound alike.
    for right, wrong in MIXUP.items():
        if set(right.split()) & _KEEP_WORDS:
            continue
        for match in re.finditer(rf"(?<![\w'’]){re.escape(right)}(?![\w'’])", text):
            if near(match.start(), match.end()):
                out["word mix-up"].append((match.start(), match.end(), wrong, f"\"{right}\" written as \"{wrong}\""))
    for match in re.finditer(r"\b(?:should|could|would|must) (have)\b", text):
        if near(match.start(1), match.end(1)):
            out["have as of"].append((match.start(1), match.end(1), "of", "\"have\" written as \"of\""))
    for match in re.finditer(rf"(?<=[a-z] )(?:{'|'.join(DOUBLED)})(?= [a-z])", text):
        if near(match.start(), match.end()):
            word = match.group(0)
            out["doubled word"].append((match.start(), match.end(), f"{word} {word}", f"\"{word}\" typed twice"))
    for match in re.finditer(rf"(?<=[a-z]{{4}}\. )(?:{'|'.join(SMALL_START)})\b", text):
        if near(match.start(), match.end()):
            word = match.group(0)
            out["small first letter"].append((match.start(), match.end(), word.lower(),
                                              f"no capital on \"{word}\" at the start of a sentence"))
    # Punctuation.
    for match in re.finditer(rf"(?<=[a-z]),(?= (?:{JOINERS})\b)", text):
        if near(match.start(), match.end()):
            out["inner comma"].append((match.start(), match.end(), "", "comma dropped in the middle of a sentence"))
    for match in re.finditer(r"(?<=[a-z]),(?= [a-z])", text):
        if near(match.start(), match.end()):
            out["doubled comma"].append((match.start(), match.end(), ",,", "comma typed twice"))
            out["space before comma"].append((match.start(), match.end(), " ,", "space put before a comma"))
    # Spacing.
    for match in re.finditer(r"(?<=[a-z]), (?=[a-z])", text):
        if near(match.start(), match.end()):
            out["no space"].append((match.start(), match.end(), ",", "no space after a comma"))
    for match in re.finditer(r"(?<=[a-z]{3}) (?=[a-z]{3})", text):
        left = re.search(r"[a-z]+$", text[:match.start()]).group(0)
        right = re.match(r"[a-z]+", text[match.end():]).group(0)
        if near(match.start() - 2, match.end() + 2) and not {left, right} & _KEEP_WORDS:
            out["extra space"].append((match.start(), match.end(), "  ", "two spaces between words"))
    stripped = text.rstrip()
    if stripped.endswith(".") and not stripped.endswith("..") and free(len(stripped) - 1, len(stripped)):
        last_line = stripped.splitlines()[-1]
        if len(last_line.split()) > 4:
            out["full stop"].append((len(stripped) - 1, len(stripped), "", "last full stop left off"))
    return out


def _safe(before: str, after: str) -> bool:
    """True when the lock finds nothing at all between the two texts."""
    return not facts.compare(before, after) and not claims.compare(before, after)


def _apply(text: str, chosen: list[tuple[int, int, str, str]]) -> str:
    out, position = [], 0
    for start, end, new, _ in sorted(chosen):
        out += [text[position:start], new]
        position = end
    return "".join(out) + text[position:]


def add(text: str, seed: int = 0, every: int = 90, most: int = 8,
        kinds: tuple[str, ...] | list[str] | None = None) -> tuple[str, list[str]]:
    """Return the text with a few slips, and a list saying what each one is.

    `every` is roughly how many words there are per slip. `kinds` picks from
    "spelling", "grammar", "punctuation" and "spacing". Leave it out for all four.
    """
    rng = random.Random(seed)
    allowed = {slip for kind in (kinds or KINDS) for slip in KINDS.get(kind, ())}
    pools = {kind: items for kind, items in _candidates(text).items() if items and kind in allowed}
    for items in pools.values():
        rng.shuffle(items)
    if "spelling" in pools:
        # Order by word, not by occurrence, so a common word is not picked every time.
        order = {}
        for item in pools["spelling"]:
            order.setdefault(text[item[0]:item[1]].lower(), rng.random())
        pools["spelling"].sort(key=lambda item: order[text[item[0]:item[1]].lower()])
    wanted = max(1, min(most, round(claims.words(text) / max(every, 1))))
    # Take the four kinds in turn, so that asking for all of them gives a mix.
    groups = [[slip for slip in KINDS[kind] if slip in pools] for kind in KINDS]
    groups = [group for group in groups if group]
    for group in groups:
        rng.shuffle(group)
    rng.shuffle(groups)
    if kinds:
        wanted = max(wanted, len(groups))   # at least one of each kind that was asked for
    chosen, used_words, turn = [], set(), 0
    while len(chosen) < wanted and any(pools[slip] for group in groups for slip in group):
        group = groups[turn % len(groups)]
        turn += 1
        group.append(group.pop(0))          # a different slip of this kind next time
        for kind in group:
            picked = False
            while pools[kind]:
                item = pools[kind].pop()
                word = text[item[0]:item[1]].lower()
                overlaps = any(item[0] - 2 < c[1] and c[0] < item[1] + 2 for c in chosen)
                if overlaps or (kind in ("spelling", "word mix-up") and word in used_words):
                    continue
                if kind in ONCE and kind in used_words:
                    pools[kind].clear()
                    break
                # Keep a slip only if the lock still finds nothing.
                if not _safe(text, _apply(text, chosen + [item])):
                    continue
                used_words.update((word, kind))
                chosen.append(item)
                picked = True
                break
            if picked:
                break
    chosen.sort()
    notes = [f"line {text.count(chr(10), 0, start) + 1}: {note}" for start, _, _, note in chosen]
    return _apply(text, chosen), notes
