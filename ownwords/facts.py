"""Fact lock: pull the hard facts out of a text and compare two versions.

A "fact" here is anything a rewrite has no business changing: numbers, dates,
times, links, email addresses, quoted words, citations and names.
"""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

MONTHS = {
    "january": "jan", "february": "feb", "march": "mar", "april": "apr",
    "june": "jun", "july": "jul", "august": "aug", "september": "sep",
    "october": "oct", "november": "nov", "december": "dec",
    "jan": "jan", "feb": "feb", "mar": "mar", "apr": "apr", "jun": "jun",
    "jul": "jul", "aug": "aug", "sep": "sep", "sept": "sep", "oct": "oct",
    "nov": "nov", "dec": "dec",
}
DAYS = {"monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"}

NUMBER_WORDS = {
    "zero": 0, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
    "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
    "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20,
    "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
    "eighty": 80, "ninety": 90, "dozen": 12, "twice": 2, "thrice": 3,
}
SCALES = {"hundred": 100, "thousand": 1000, "million": 10**6, "billion": 10**9,
          "trillion": 10**12}

URL_RE = re.compile(r"https?://[^\s<>\"')\]]+|www\.[^\s<>\"')\]]+", re.I)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
ISO_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
SLASH_DATE_RE = re.compile(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b")
TIME_RE = re.compile(r"\b\d{1,2}:\d{2}(?::\d{2})?(?:\s?[ap]\.?m\.?)?"
                     r"|\b\d{1,2}\.\d{2}\s?[ap]\.?m\.?(?![A-Za-z])"   # 3.30pm: a dot is a time only with am or pm
                     # "at 10.30" and "until 17.45" are times too: a clock hour and minutes after "at", "until" or "by"
                     r"|(?:(?<=\bat )|(?<=\buntil )|(?<=\btill )|(?<=\bby ))(?:[01]?\d|2[0-3])\.[0-5]\d\b(?![.,]?\d|\s?%)"
                     r"|\b\d{1,2}\s?[ap]\.?m\.?(?![A-Za-z])", re.I)
BRACKET_CITE_RE = re.compile(r"\[\d+(?:\s*[,–—-]\s*\d+)*\]")
AUTHOR_CITE_RE = re.compile(
    r"\(([A-Z][A-Za-z'’-]+(?:\s+et al\.?|\s+(?:and|&)\s+[A-Z][A-Za-z'’-]+)?),?\s+(\d{4}[a-z]?)\)"
)
# "like this", “like this”, «comme ça», »so« and „so“ (German closes with “)
QUOTE_RE = re.compile(r"[\"“«»„]([^\"“”«»„\n]{2,400})[\"”»«“]")
# 'like this' or ‘like this’. An opening mark never follows a letter (Ana's, the teams' work),
# and an apostrophe inside a word (don't) does not end the quotation.
SINGLE_QUOTE_RE = re.compile(r"(?<![\w'’])['‘](?=\w)((?:[^'‘’\"“”\n]|(?<=\w)['’](?=\w)){2,400}?)['’](?!\w)")
NUMBER_RE = re.compile(
    r"(?:(?<![\w.%])(?P<neg>[-−])(?=[$€£]?\d))?"   # a minus, not the dash in 10-20, 5%-10% or COVID-19
    r"(?P<cur>[$€£])?\s?(?P<num>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d{1,3}(?:[\u00a0\u2009\u202f]\d{3})+(?![\d,])|\d+(?:\.\d+)?)"
    r"(?P<ord>st|nd|rd|th)?"
    r"(?:(?P<sp>\s?)(?P<short>k|m|bn|tn)(?![A-Za-z]))?"   # £10k, $2 m, €3bn, $1tn: read only after a currency sign
    r"(?:\s?(?P<scale>hundred|thousand|million|billion|trillion)\b)?"
    r"(?:\s?(?P<unit>%|percent\b|per cent\b|pct\b|pc\b(?!['’])|dollars\b|euros\b|pounds\b))?",
    re.I,
)
DECADE_WORDS = {"thirties": 30, "forties": 40, "fifties": 50, "sixties": 60, "seventies": 70,
                "eighties": 80, "nineties": 90}
TENS = ("twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
UNITS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
WORD_NUMBER_RE = re.compile(
    # "twenty-five" and "forty two" are one number, not 20 and 5
    r"\b(?:(?P<tens>" + "|".join(TENS) + r")[\s-](?P<unit>" + "|".join(UNITS) + r")"
    r"|(?P<word>" + "|".join(NUMBER_WORDS) + r"))\b"
    r"(?:[\s-](?P<scale>hundred|thousand|million|billion|trillion)\b)?"
    r"(?:\s(?P<pct>percent\b|per cent\b|dollars\b|euros\b|pounds\b))?",
    re.I,
)
FRACTIONS = {"half": 2, "halves": 2, "third": 3, "thirds": 3, "quarter": 4, "quarters": 4,
             "fifth": 5, "fifths": 5}
COUNTS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4}
# "half" on its own, or a count in front of the rest: "a third", "two thirds". A count keeps out
# "came third" and "fifth try", which are places, not parts.
FRACTION_RE = re.compile(r"\b(?:(a|an|one|two|three|four)[\s-]+)?(half|halves|thirds?|quarters?|fifths?)\b", re.I)
ONE_SCALE_RE = re.compile(r"\b(?:one|a)\s+(hundred|thousand|million|billion|trillion)\b"
                          r"(?:\s(percent\b|per cent\b|dollars\b|euros\b|pounds\b))?", re.I)
MONTH_RE = re.compile(r"\b(" + "|".join(sorted(MONTHS, key=len, reverse=True)) + r")\b\.?", re.I)
MAY_RE = re.compile(
    r"(?:\b(?i:in|of|on|since|during|until|by|last|next|early|late|mid)\s+May\b)"   # "In May" opening a sentence too
    r"|(?:\bMay\s+\d)|(?:\d(?:st|nd|rd|th)?\s+May\b)"
)
DAY_RE = re.compile(r"\b(" + "|".join(DAYS) + r")\b", re.I)
# Mon, Tue, Thurs ... with a capital: "the sun" and "sat down" are not days
SHORT_DAYS = {"Mon": "monday", "Tue": "tuesday", "Tues": "tuesday", "Wed": "wednesday", "Thu": "thursday",
              "Thur": "thursday", "Thurs": "thursday", "Fri": "friday", "Sat": "saturday", "Sun": "sunday"}
# Only beside a date or in a list ("Mon 3 March", "on Tue", "Mon to Fri", "Tue, Thu"), so
# "Sat on it" and "Sun Microsystems" stay words.
_SD = "(?:" + "|".join(sorted(SHORT_DAYS, key=len, reverse=True)) + ")"
SHORT_DAY_RE = re.compile(
    r"(?:(?<=\bon )|(?<=\bevery )|(?<=\bfrom )|(?<=\buntil )|(?<=\bto )|(?<=\band )|(?<=, )|(?<=– )|(?<=- )|"
    + "|".join(f"(?<={d}{dash})" for d in SHORT_DAYS for dash in "-–") + ")"   # the end of "Mon-Fri" too
    r"\b(" + _SD + r")\b\.?"
    r"|\b(" + _SD + r")\b\.?(?=\s*\d|,|\s+(?:to|and|or)\b|\s?[-–]\s?" + _SD + r")")
TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9'’-]*")
SENTENCE_END = set(".!?:")
UNIT_NAMES = {"percent": "%", "per cent": "%", "pct": "%", "pc": "%", "%": "%", "dollars": "$",
              "euros": "€", "pounds": "£"}

# Capitalised words that are not names when they appear mid-sentence.
NOT_NAMES = {"I", "I'm", "I've", "I'll", "I'd", "OK", "A", "The", "An"}


def _canon(value: Decimal) -> str:
    value = value.normalize()
    text = format(value, "f")
    return text


def _mask(text: str, pattern: re.Pattern, out: set, clean=None) -> str:
    def repl(match: re.Match) -> str:
        found = match.group(0)
        if clean:
            found = clean(found)
        out.add(found)
        return " " * len(match.group(0))
    return pattern.sub(repl, text)


def _clean_url(url: str) -> str:
    """Capitals do not matter in https://Example.COM, but they can in the path after it."""
    url = url.rstrip(".,;:!?")
    return re.sub(r"^(?:[a-z][a-z0-9+.-]*://|www\.)[^/?#]*", lambda m: m.group(0).lower(), url, flags=re.I)


def _clean_quote(quote: str) -> str:
    quote = quote.replace("’", "'").replace("‘", "'")
    return " ".join(quote.split()).strip(" .,;:!?").lower()


def _numbers(text: str) -> tuple[set, bool]:
    found = set()
    # "4½" is 4.5; a "½" on its own reads like the word "half", "¼" like "a quarter"
    glyphs = {"½": (".5", "half"), "¼": (".25", "a quarter"), "¾": (".75", "three quarters")}
    text = re.sub(r"(\d)([½¼¾])", lambda m: m.group(1) + glyphs[m.group(2)][0], text)
    text = re.sub(r"[½¼¾]", lambda m: glyphs[m.group(0)][1], text)
    def year_range(match: re.Match) -> str:   # 2019-20 is 2019 to 2020; 2019-15 is not a range of years
        first, last = match.group(1), match.group(3)
        if int(last) != (int(first[2:]) + 1) % 100:
            return match.group(0)
        return f"{first}{match.group(2)}{first[:2]}{last}" if last != "00" else f"{first}{match.group(2)}{int(first[:2]) + 1}00"
    text = re.sub(r"\b((?:19|20)\d{2})([-–/])(\d{2})\b(?![-–/]\d)", year_range, text)
    # "minus 5" is -5, but "10 minus 3" is a sum
    text = re.sub(r"(?<![\d%])(?<!\d )\bminus\s+(?=\d)", "-", text, flags=re.I)
    # "twenty-first" is 21st. A one-word ordinal is still not read: "First," opens sentences and "a second" is time.
    text = re.sub(r"\b(" + "|".join(TENS) + r")[\s-](" + "|".join(ORDINAL_UNITS) + r")\b",
                  lambda m: f"{NUMBER_WORDS[m.group(1).lower()] + ORDINAL_UNITS[m.group(2).lower()]}th", text, flags=re.I)
    # "the first of May" and "May second" are dates: 1st and 2nd. Alone, "first" and "second" stay words.
    month = "(?:January|February|March|April|May|June|July|August|September|October|November|December)"
    text = re.sub(r"\b((?i:first|second))(?=\s+(?i:of)\s+" + month + r"\b)", lambda m: "1st" if m.group(1).lower() == "first" else "2nd", text)
    text = re.sub(r"\b(" + month + r")\s+(first|second)\b", lambda m: f"{m.group(1)} " + ("1st" if m.group(2).lower() == "first" else "2nd"), text)
    # "third" to "twelfth" alone are 3rd to 12th: "finished third" and "finished 3rd" are the same.
    # "First" and "second" stay words, "a third" or "two fifths" is a part, read below.
    def one_ordinal(match: re.Match) -> str:
        before = text[max(0, match.start() - 6):match.start()].lower().split()
        if before and before[-1] in COUNTS:
            return match.group(0)
        if text[match.end():match.end() + 1] == "," and re.search(r"(?:^|[.!?:\n])\s*$", text[:match.start()]):
            return match.group(0)   # "Third, we left" counts steps of a list, not a place
        return f"{LONE_ORDINALS[match.group(1).lower()]}th"
    text = re.sub(r"\b(" + "|".join(LONE_ORDINALS) + r")\b(?![\s-]+quarter)", one_ordinal, text, flags=re.I)
    # "50 cents" is $0.50 and "50 pence" is £0.50
    def small(word: str) -> int:   # 50, "fifty" or "fifty-five"
        if word.isdigit():
            return int(word)
        parts = re.split(r"[\s-]+", word.lower())
        return sum(NUMBER_WORDS.get(p, UNITS.get(p, 0)) for p in parts)
    words = "|".join(sorted([w for w in NUMBER_WORDS if w not in ("dozen", "twice", "thrice")] + list(UNITS), key=len, reverse=True))
    text = re.sub(rf"(?<![\d.,])(\d{{1,2}}|(?:{'|'.join(TENS)})[\s-](?:{'|'.join(UNITS)})|\b(?:{words}))\s?(cents?\b|¢|pence\b)",
                  lambda m: ("£" if m.group(2).lower() == "pence" else "$") + f"0.{small(m.group(1)):02d}", text, flags=re.I)
    # "5p" is 5 pence (but "5pm" is a time); "5 bucks" is $5
    text = re.sub(r"(?<![\d.,£$€])(\d{1,2})p\b(?![.'’]?\w)", lambda m: f"£0.{int(m.group(1)):02d}", text)
    text = re.sub(r"(?<![\d.,£$€])(\d+(?:\.\d+)?)\s+bucks\b", r"$\1", text, flags=re.I)
    # "two and a half" is 2.5 and "two dozen" is 24, not a half and a 2, or 12 and a 2
    count = r"\b(\d{1,3}|" + "|".join(CLOCK_HOURS) + r")"
    as_int = lambda x: int(x) if x.isdigit() else CLOCK_HOURS.index(x.lower()) + 1
    text = re.sub(count + r"\s+and\s+a\s+half\b", lambda m: f"{as_int(m.group(1))}.5", text, flags=re.I)
    text = re.sub(count + r"\s+dozen\b", lambda m: str(as_int(m.group(1)) * 12), text, flags=re.I)
    text = re.sub(r"\bhalf\s+a\s+dozen\b", "6", text, flags=re.I)
    text = re.sub(r"\b(?:a|one)\s+fortnight\b", "2 weeks", text, flags=re.I)   # a fortnight is 2 weeks
    # "doubled", "tripled" and "threefold" are 2 and 3, as "3x" already reads as 3. "Double room" is not a count.
    text = re.sub(r"\b(doubl|tripl|quadrupl)(?:ed|es|ing)\b|\b(two|three|four|five|ten)fold\b",
                  lambda m: str(TIMES[(m.group(1) or m.group(2)).lower()]), text, flags=re.I)
    def hundreds(match: re.Match) -> str:   # "two hundred and five" is 205, not 200 and 5
        head = NUMBER_WORDS.get(match.group(1).lower(), UNITS.get(match.group(1).lower()))
        if head is None or head > 9:
            return match.group(0)
        if match.group(2):
            tail = NUMBER_WORDS[match.group(2).lower()] + UNITS[match.group(3).lower()]
        else:
            tail = NUMBER_WORDS.get(match.group(4).lower(), UNITS.get(match.group(4).lower(), 100))
        return match.group(0) if tail >= 100 else str(head * 100 + tail)
    text = re.sub(r"\b(\w+)\s+hundred(?:\s+and)?\s+(?:(" + "|".join(TENS) + r")[\s-](" + "|".join(UNITS)
                  + r")|(\w+))\b(?!\s+(?:thousand|million|billion))", hundreds, text, flags=re.I)
    # "5-10%" and "5 to 10 percent" are 5% and 10%: the sign belongs to both ends of the range.
    # "$5-10" and "$5 to 10" are $5 and $10: the sign belongs to both ends of the range.
    text = re.sub(r"([$€£])(\d+(?:\.\d+)?(?:k|m|bn)?)\s?(?:[-–]|to)\s?(?=\d)", r"\1\2 to \1", text, flags=re.I)
    # "And" makes a range only after "between": "20 and 30%" are two numbers.
    pct_next = r"(?=\d+(?:\.\d+)?\s?(?:%|percent\b|per cent\b|pct\b))"
    text = re.sub(r"(?<![\d.])(\d+(?:\.\d+)?)\s?(?:[-–]|to)\s?" + pct_next, r"\1% to ", text, flags=re.I)
    text = re.sub(r"(\bbetween\s+\d+(?:\.\d+)?)\s+and\s+" + pct_next, r"\1% and ", text, flags=re.I)
    # '90s is the 1990s. '10s and '20s are left alone, because they can be 1920s or 2020s.
    text = re.sub(r"(?<!\w)['’‘]([3-9]0)(?=['’]?s\b)", r"19\1", text)
    # "the late 90s" is the 1990s. "Her 30s" is an age, so only "the" in front counts.
    text = re.sub(r"\b(the\s+(?:(?:early|mid|late)[\s-]+)?)([3-9]0)(?=['’]?s\b)", r"\g<1>19\2", text, flags=re.I)
    text = re.sub(r"\b(the\s+(?:(?:early|mid|late)[\s-]+)?)(" + "|".join(DECADE_WORDS) + r")\b",
                  lambda m: f"{m.group(1)}19{DECADE_WORDS[m.group(2).lower()]}s", text, flags=re.I)   # "the nineties"
    # "in '99" is 1999 and "since '05" is 2005: a year only after a word that leads into one.
    text = re.sub(r"\b((?:in|since|from|until|till|by|of|to|and|through)\s+)['’‘](\d{2})\b(?!['’]?s\b)",
                  lambda m: m.group(1) + ("19" if int(m.group(2)) >= 30 else "20") + m.group(2), text, flags=re.I)
    def one_in(match: re.Match) -> str:   # "1 in 4 people" and "one out of four" are a quarter, so 25% matches
        top, bottom = (int(x) if x.isdigit() else CLOCK_HOURS.index(x.lower()) + 1 for x in match.group(1, 2))
        if not 0 < top < bottom:
            return match.group(0)
        found.add(f"{top}/{bottom}")
        return " " * len(match.group(0))
    text = re.sub(r"\b(\d{1,3}|" + "|".join(CLOCK_HOURS) + r")\s+(?:in|out\s+of)\s+(\d{1,4}|" + "|".join(CLOCK_HOURS)
                  + r")\b(?!\s*(?:%|[.,:]\d|percent\b|per cent\b|(?:sec|min|hour|day|week|month|year|decade)s?\b))",
                  one_in, text, flags=re.I)
    def digit_fraction(match: re.Match) -> str:
        top, bottom = int(match.group(1)), int(match.group(2))
        if not 0 < top < bottom <= 10:   # 50/50 is a split, not a part
            return match.group(0)
        found.add(f"{top}/{bottom}")
        return " " * len(match.group(0))
    text = re.sub(r"(?<![\d/.])(\d{1,2})/(\d{1,2})(?![\d/])", digit_fraction, text)   # 3/4 is "three quarters"
    for match in NUMBER_RE.finditer(text):
        raw = re.sub(r"[,\u00a0\u2009\u202f]", "", match.group("num"))   # 1,200 and 1 200 are 1200
        try:
            value = Decimal(raw)
        except InvalidOperation:
            continue
        if match.group("neg"):
            value = -value
        short = (match.group("short") or "").lower()
        # after a currency sign, or "1.5k" with a decimal (a 1.5k run is rare; a 5k run is not)
        # "3bn people" and "2.5m users" are counts too; "2.5m tall" and "2m wide" stay metres.
        count_next = re.match(r"\s+(?:people|(?!(?:metres|meters|miles|feet|yards|inches|steps)\b)[a-z]{3,}s)\b",
                              text[match.end():match.end() + 30])
        if short and (match.group("cur") or (short == "k" and "." in match.group("num") and not match.group("sp"))
                      or short in ("bn", "tn") or (short == "m" and not match.group("sp") and count_next)):
            value *= {"k": 1000, "m": 10**6, "bn": 10**9, "tn": 10**12}[short]
        scale = (match.group("scale") or "").lower()
        if scale:
            value *= SCALES[scale]
        unit = UNIT_NAMES.get((match.group("unit") or "").lower(), "")
        if match.group("cur"):
            unit = match.group("cur")
        found.add(_canon(value) + unit)
    def half_scale(match: re.Match) -> str:   # "half a million" is 500,000, not a half and a million
        found.add(_canon(Decimal(SCALES[match.group(1).lower()]) / 2) + UNIT_NAMES.get((match.group(2) or "").lower(), ""))
        return " " * len(match.group(0))
    text = re.sub(r"\bhalf an?\s+(hundred|thousand|million|billion|trillion)\b"
                  r"(?:\s(percent\b|per cent\b|dollars\b|euros\b|pounds\b))?", half_scale, text, flags=re.I)
    def half_point(match: re.Match) -> str:   # "half a percent" is 0.5%
        found.add("0.5%")
        return " " * len(match.group(0))
    text = re.sub(r"\bhalf\s+(?:a|one)\s+(?:percent|per\s+cent|percentage\s+point)\b", half_point, text, flags=re.I)
    def fraction(match: re.Match) -> str:
        count, part = (match.group(1) or "").lower(), match.group(2).lower()
        if not count and part != "half":
            return match.group(0)
        found.add(f"{COUNTS.get(count, 1)}/{FRACTIONS[part]}")
        return " " * len(match.group(0))
    text = FRACTION_RE.sub(fraction, text)   # "two thirds" is one number, not 2 and a part
    for match in WORD_NUMBER_RE.finditer(text):
        if match.group("tens"):
            value = Decimal(NUMBER_WORDS[match.group("tens").lower()] + UNITS[match.group("unit").lower()])
        else:
            value = Decimal(NUMBER_WORDS[match.group("word").lower()])
        if match.group("scale"):
            value *= SCALES[match.group("scale").lower()]
        unit = UNIT_NAMES.get((match.group("pct") or "").lower(), "")
        found.add(_canon(value) + unit)
    for match in ONE_SCALE_RE.finditer(text):   # "one hundred", "a million"
        found.add(_canon(Decimal(SCALES[match.group(1).lower()])) + UNIT_NAMES.get((match.group(2) or "").lower(), ""))
    has_one = bool(re.search(r"\b(one|a single|once)\b", text, re.I))
    return found, has_one


# Common words that open sentences, labels and headings. Never names.
FUNCTION_WORDS = set("""a an the and but or so if as at by for from in into of on to up with
without i we you he she it they my our your his her its their this that these those here
there what when where which who why how while although because since until unless though
after before during over under about against between through all any both each every few
more most many much some such no not only own same other another new please thank thanks
dear hi hello yes ok okay get let see note also however therefore meanwhile then now today
tomorrow yesterday is are was were be been has have had do does did will would can could
should may might must first second third next last finally overall once one two three
featuring starring introducing presenting including""".split())   # words that lead into a name

BOLD_RE = re.compile(r"\*\*[^*\n]+\*\*|__[^_\n]+__")
HASHTAG_RE = re.compile(r"#\w+")


def _names(text: str) -> tuple[set, set]:
    """Return (names, every word seen) for one text.

    A name is a capitalised word in running prose that is not simply the first
    word of a sentence. Headings, bold labels, hashtags and short label lines
    are styling, so their capitals do not count.
    """
    names, words, lower_seen = set(), set(), set()
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        for match in TOKEN_RE.finditer(stripped):
            token = match.group(0).strip("'’-")
            if token:
                words.add(token.lower())
                words.add(re.split(r"['’]", token.lower())[0])
                if token[0].islower():
                    lower_seen.add(token.lower())
        if stripped.startswith("#"):
            continue
        body = HASHTAG_RE.sub(" ", BOLD_RE.sub(" . ", stripped))
        body = re.sub(r"^(?:[>*+\-•\d.)\s]|\.)+", "", body)
        plain = body.strip().rstrip("*_ ")
        tokens = list(TOKEN_RE.finditer(body))
        if not tokens:
            continue
        is_sentence = plain.endswith((".", "!", "?", '"', "”", ")")) or len(tokens) > 12
        if not is_sentence:
            # A short line with no full stop: a label, a subject line or a sign-off.
            bare_name = (len(tokens) <= 3 and not plain.endswith(":")
                         and all(t.group(0)[0].isupper() for t in tokens))
            if not bare_name:
                continue
        at_start = True
        position = 0
        for index, match in enumerate(tokens):
            token = match.group(0).strip("'’-")
            if token.endswith(("'s", "’s")):
                token = token[:-2]
            if not token:
                continue
            between = body[position:match.start()]
            if any(ch in SENTENCE_END for ch in between):
                at_start = True
            position = match.end()
            lower = token.lower()
            plain_word = re.split(r"['’]", lower)[0]
            capital = token[0].isupper()
            special = (token.isupper() and len(token) > 1 and not line.isupper()
                       or any(c.isupper() for c in token[1:]) or any(c.isdigit() for c in token))
            if (capital and token not in NOT_NAMES and plain_word not in FUNCTION_WORDS
                    and lower not in MONTHS and lower not in DAYS):
                if not at_start or special:
                    names.add(token)
                else:
                    nxt = tokens[index + 1] if index + 1 < len(tokens) else None
                    if (nxt and nxt.group(0)[0].isupper() and body[match.end():nxt.start()] == " "
                            and nxt.group(0).lower() not in FUNCTION_WORDS):
                        names.add(token)
            at_start = False
    return names, words, lower_seen


CLOCK_HOURS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
CLOCK_WORDS_RE = re.compile(r"\b(half|quarter)\s+(past|to)\s+(\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\b"
                            r"(?!\s*(?::|\.\d|%|percent\b|per cent\b))", re.I)


def _clock_words(match: re.Match) -> str:
    hour = match.group(3).lower()
    hour = int(hour) if hour.isdigit() else CLOCK_HOURS.index(hour) + 1
    if not 1 <= hour <= 12:
        return match.group(0)
    minutes = 30 if match.group(1).lower() == "half" else 15 if match.group(2).lower() == "past" else 45
    if match.group(2).lower() == "to":
        hour = hour - 1 or 12
    return f"{hour}:{minutes:02d}".ljust(len(match.group(0)))


def _clock(found: str) -> str:
    """'3pm', '3 p.m.' and '15:00' all become '15:00', so the same time written two ways matches."""
    text = re.sub(r"^(\d{1,2})\.(\d{2})", r"\1:\2", found.lower().strip())   # 3.30pm is 3:30pm
    text = re.sub(r"[\s.]", "", text)
    half = text[-2:] if text[-2:] in ("am", "pm") else ""
    parts = text.removesuffix(half).split(":")
    hour = int(parts[0])
    if half == "pm" and hour < 12:
        hour += 12
    if half == "am" and hour == 12:
        hour = 0
    return ":".join([f"{hour:02d}", *(parts[1:] or ["00"])])


ORDINAL_UNITS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7,
                 "eighth": 8, "ninth": 9}
LONE_ORDINALS = {"third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9,
                 "tenth": 10, "eleventh": 11, "twelfth": 12, "thirteenth": 13, "fourteenth": 14, "fifteenth": 15,
                 "sixteenth": 16, "seventeenth": 17, "eighteenth": 18, "nineteenth": 19, "twentieth": 20,
                 "thirtieth": 30}
TIMES = {"doubl": 2, "tripl": 3, "quadrupl": 4, "two": 2, "three": 3, "four": 4, "five": 5, "ten": 10}
QUARTER_WORDS = {"first": 1, "second": 2, "third": 3, "fourth": 4}
CODE_SIGNS = {"USD": "$", "GBP": "£", "EUR": "€"}
MONTH_ABBR = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _iso_in_words(match: re.Match) -> str:
    year, month, day = (int(x) for x in match.group(0).split("-"))
    if not (1 <= month <= 12 and 1 <= day <= 31):
        return match.group(0)
    return f"{day} {MONTH_ABBR[month - 1]} {year}"


def _slash_in_words(match: re.Match) -> str:
    """31/12/2025 and 12/31/2025 can only be 31 December 2025. 5/3/2025 could be March or May, so it stays."""
    first, second, year = (int(x) for x in match.group(0).split("/"))
    if len(match.group(0).split("/")[2]) != 4:
        return match.group(0)
    if 12 < first <= 31 and 1 <= second <= 12:
        day, month = first, second
    elif 12 < second <= 31 and 1 <= first <= 12:
        day, month = second, first
    else:
        return match.group(0)
    return f"{day} {MONTH_ABBR[month - 1]} {year}"


def extract(text: str) -> dict:
    """Pull every hard fact out of a text, grouped by kind."""
    facts = {k: set() for k in ("link", "email", "date", "time", "citation",
                                "quote", "number", "name")}
    for match in [*QUOTE_RE.finditer(text), *SINGLE_QUOTE_RE.finditer(text)]:
        quote = _clean_quote(match.group(1))
        if len(quote.split()) >= 2:
            facts["quote"].add(quote)
    work = _mask(text, URL_RE, facts["link"], clean=_clean_url)
    work = _mask(work, EMAIL_RE, facts["email"], clean=str.lower)
    work = re.sub(r"(€\s?\d+),(\d{2})(?![\d,])", r"\1.\2", work)
    work = re.sub(r"(?<![\d,.])(\d+),(\d{1,2})(?=\s?%)", r"\1.\2", work)   # 3,5% is 3.5%; 1,500% is still 1500   # €3,50 is €3.50; €3,500 is still 3500
    # 300 BC and 300 BCE are the same year, and a year before Christ is kept apart from AD 300.
    # The era letters are not names.
    work = re.sub(r"\b(\d{1,4})\s?(?:BCE|BC|B\.C\.)", lambda m: "-" + m.group(1), work)
    work = re.sub(r"\b(?:AD|A\.D\.)\s?(\d{1,4})\b|\b(\d{1,4})\s?(?:CE|AD|A\.D\.)(?!\w)",
                  lambda m: m.group(1) or m.group(2), work)
    work = re.sub(r"\bUS(?=\$\d)", "  ", work)
    # USD 40, 40 USD and USD40 are $40 (and so on for GBP and EUR); "the EUR team" is left alone
    work = re.sub(r"\b(USD|GBP|EUR)\s?(?=\d)", lambda m: CODE_SIGNS[m.group(1)], work)
    work = re.sub(r"(?<![\w.,])(\d[\d,]*(?:\.\d+)?)\s?(USD|GBP|EUR)\b", lambda m: CODE_SIGNS[m.group(2)] + m.group(1), work)   # US$40 is $40: "US" here is not a name
    work = ISO_DATE_RE.sub(_iso_in_words, work)   # 2025-03-03 reads as 3 Mar 2025, so either form matches
    work = _mask(work, ISO_DATE_RE, facts["date"])     # what is left is not a real date
    work = SLASH_DATE_RE.sub(_slash_in_words, work)
    work = _mask(work, SLASH_DATE_RE, facts["date"],
                 clean=lambda d: "/".join(str(int(x)) for x in d.split("/")))   # 01/02/2024 is 1/2/2024
    work = re.sub(r"\b24/7\b", "    ", work)  # an idiom, not two numbers
    work = re.sub(r"\b(\d{1,2})\s?o['’]clock\b", lambda m: f"{m.group(1)}:00" + " " * (len(m.group(0)) - len(m.group(1)) - 3), work, flags=re.I)   # 3 o'clock is 3:00
    work = re.sub(CLOCK_WORDS_RE, _clock_words, work)   # half past nine is 9:30, quarter to ten is 9:45
    # "2 in the afternoon" is 2pm and "9 in the morning" is 9am ("at night" can be either side of midnight)
    def part_of_day(match: re.Match) -> str:
        hour, minutes, part = int(match.group(1)), match.group(2) or "00", match.group(3).lower()
        if not 1 <= hour <= 12:
            return match.group(0)
        if part != "morning" and hour < 12:
            hour += 12
        facts["time"].add(f"{hour:02d}:{minutes}")
        return " " * len(match.group(0))
    work = re.sub(r"\b(\d{1,2})(?:[:.](\d{2}))?\s+in\s+the\s+(morning|afternoon|evening)\b", part_of_day, work, flags=re.I)
    work = _mask(work, TIME_RE, facts["time"], clean=_clock)
    for match in re.finditer(r"\b(noon|midday|midnight)\b", work, re.I):   # noon is 12:00, midnight 00:00
        facts["time"].add("00:00" if match.group(1).lower() == "midnight" else "12:00")
    work = _mask(work, BRACKET_CITE_RE, facts["citation"], clean=lambda s: re.sub(r"[–—]", "-", re.sub(r"\s", "", s)))   # [3–5] is [3-5]
    for match in AUTHOR_CITE_RE.finditer(work):
        facts["citation"].add(f"({' '.join(match.group(1).split())} {match.group(2)})".replace("et al.", "et al"))
    for match in MONTH_RE.finditer(work):
        word = match.group(1)
        if word[0].isupper():
            facts["date"].add(MONTHS[word.lower()])
    if MAY_RE.search(work):
        facts["date"].add("may")
    # "spring 2024" and "autumn 2024" are different dates; "fall 2024" is autumn
    for match in re.finditer(r"\b(spring|summer|autumn|fall|winter)(?:\s+of)?\s+(?=(?:19|20)\d{2}\b)", work, re.I):
        facts["date"].add({"fall": "autumn"}.get(match.group(1).lower(), match.group(1).lower()))
    # "Jan-Mar" is two months, not a name
    month_word = "(?:" + "|".join(sorted([*MONTHS, "may"], key=len, reverse=True)) + r")\.?"
    work = re.sub(rf"\b({month_word})([-–])(?={month_word}\b)", lambda m: m.group(1) + " ", work, flags=re.I)
    work = re.sub(r"\bFY\s?(?=\d{4}\b)", lambda m: " " * len(m.group(0)), work)   # FY2024 is the year 2024, not a name
    work = re.sub(r"\bFY(\s?)(\d{2})\b", r"\g<1>20\2", work)   # FY24 is the year 2024
    # Q3, "the third quarter" and "the 3rd quarter" are one fact: quarter 3
    def quarter(match: re.Match) -> str:
        n = match.group(1) or match.group(2) or str(QUARTER_WORDS[match.group(3).lower()])
        facts["date"].add(f"q{n}")
        return " " * len(match.group(0))
    work = re.sub(r"\bQ([1-4])\b|\b([1-4])(?:st|nd|rd|th)\s+quarter\b|\b(first|second|third|fourth)\s+quarter\b",
                  quarter, work, flags=re.I)
    # H1 2025 and "the first half of 2025" are one fact: half-year 1
    def half_year(match: re.Match) -> str:
        facts["date"].add("h" + (match.group(1) or ("1" if match.group(2).lower() == "first" else "2")))
        return " " * len(match.group(0))
    work = re.sub(r"\bH([12])\b(?=\s+(?:of\s+)?\d{4}\b)|\b(first|second)\s+half(?=\s+of\s+\d{4}\b)",
                  half_year, work, flags=re.I)
    for match in SHORT_DAY_RE.finditer(work):
        facts["date"].add(SHORT_DAYS[match.group(1) or match.group(2)])
    work = SHORT_DAY_RE.sub(lambda m: " " * len(m.group(0)), work)   # so "Mon" is not also a name
    for match in DAY_RE.finditer(work):
        if match.group(1)[0].isupper():
            facts["date"].add(match.group(1).lower())
    # U.S., U.K. and E.U. are US, UK and EU: the dots are not ends of sentences
    work = re.sub(r"(?<![\w.])((?:[A-Z]\.){2,4})(?![\w])(?!\s+[A-Z][a-z])",   # "J.R. Smith" keeps its initials
                  lambda m: m.group(1).replace(".", "").ljust(len(m.group(1))), work)
    work = work.replace("’", "'")   # O’Brien and O'Brien are one name
    # "Phase II" and "World War II" are Phase 2 and World War 2. "Henry VIII" is left as a name.
    roman = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10,
             "XI": 11, "XII": 12}
    work = re.sub(r"\b((?:Phase|Stage|Part|Chapter|Volume|Vol\.|Book|Act|Season|Series|Level|Grade|Type|Class"
                  r"|Article|Title|War)\s+)(XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I)\b(?!['’]\w)",
                  lambda m: m.group(1) + str(roman[m.group(2)]), work)
    # "Acme Inc." and "Acme Limited" are Acme: the ending is not a second name
    work = re.sub(r"(?<=[A-Za-z])(\s+(?:Inc|Ltd|Limited|LLC|plc|PLC|Corp|GmbH)\b\.?)",
                  lambda m: " " * len(m.group(1)), work)
    # 20°C, 20 °C, 20℃, 20C, "20 degrees Celsius" and "20 degrees C" are one fact: 20°C
    def temperature(match: re.Match) -> str:
        scale = "F" if (match.group(3) or "").upper().startswith("F") or match.group(2) == "℉" else "C"
        temps.add(f"{match.group(1)}°{scale}")
        return " " * len(match.group(0))
    temps: set = set()
    work = re.sub(r"(-?\d+(?:\.\d+)?)\s?(?:°\s?|degrees?\s+|(℃|℉))(?:(Celsius|centigrade|Fahrenheit|C|F)\b)?",
                  lambda m: temperature(m) if (m.group(2) or m.group(3)) else m.group(0), work)
    def bare_temperature(match: re.Match) -> str:   # 40C, written with no degree sign, is 40°C
        temps.add(f"{match.group(1)}°{match.group(2)}")
        return " " * len(match.group(0))
    work = re.sub(r"(?<![\w.,-])(-?\d{1,3}(?:\.\d+)?)([CF])\b(?!['’]s)", bare_temperature, work)
    facts["number"], has_one = _numbers(work)
    facts["number"] |= temps
    handles = set(re.findall(r"(?<![\w.@])@[A-Za-z0-9_]{2,30}\b", work))   # @patkusch; emails are already masked
    names, words, lower_seen = _names(work)
    facts["name"] = names | handles
    words = words | {h.lower() for h in handles}
    facts["_words"] = words
    facts["_lower"] = lower_seen
    facts["_has_one"] = has_one
    return facts


def compare(before: str, after: str) -> list[dict]:
    """List every fact that was lost or added between two versions."""
    a, b = extract(before), extract(after)
    # https://example.org/a written as example.org/a is the same link with the start left off.
    for one, other_text, text_one in ((a["link"], after, before), (b["link"], before, after)):
        for link in list(one):
            bare = link.split("://", 1)[-1]
            if "://" in link and not bare.lower().startswith("www.") and re.search(rf"(?<![\w./]){re.escape(bare)}(?![\w/])", other_text, re.I):
                one.discard(link)
    # www.example.com is the same link with https:// or http:// put in front of it, or taken off.
    # http:// changed to https:// is still a changed link.
    for one, other in ((a["link"], b["link"]), (b["link"], a["link"])):
        for link in [x for x in one if x.startswith("www.")]:
            full = {"https://" + link, "http://" + link} & other
            if full and link not in other:
                one.remove(link)
                one.update(full)
    findings = []
    for kind in ("number", "date", "time", "link", "email", "citation", "quote"):
        for item in sorted(a[kind] - b[kind]):
            if kind == "number" and item == "1" and b["_has_one"]:
                continue
            findings.append({"level": "fail", "kind": f"{kind}-lost", "detail": item})
        for item in sorted(b[kind] - a[kind]):
            if kind == "number" and item == "1" and a["_has_one"]:
                continue
            findings.append({"level": "fail", "kind": f"{kind}-added", "detail": item})
    # "2 lbs" and "2 pounds" are one weight: "pounds" is read as money, but here the other text says lbs.
    texts = {"lost": before, "added": after}
    for one, other in (("lost", "added"), ("added", "lost")):
        for plain in [f for f in findings if f["kind"] == f"number-{one}" and re.fullmatch(r"\d+(?:\.\d+)?", f["detail"])]:
            money = {"level": "fail", "kind": f"number-{other}", "detail": plain["detail"] + "£"}
            if money in findings and re.search(rf"(?<![\d.]){re.escape(plain['detail'])}\s?lbs?\b", texts[one], re.I):
                findings.remove(plain)
                findings.remove(money)
    # "Half" is 50%, "a third" is 33%: a part written as a share is the same number.
    for one, other in (("lost", "added"), ("added", "lost")):
        parts = [f for f in findings if f["kind"] == f"number-{one}" and re.fullmatch(r"\d+/\d+", f["detail"])]
        for part in parts:
            top, bottom = (int(x) for x in part["detail"].split("/"))
            for share in [f for f in findings if f["kind"] == f"number-{other}" and re.fullmatch(r"\d+(?:\.\d+)?%", f["detail"])]:
                if abs(Decimal(share["detail"][:-1]) - Decimal(100 * top) / bottom) < Decimal("0.5"):
                    findings.remove(part)
                    findings.remove(share)
                    break
    # The same amount in another unit is not a changed number, but a person should look.
    from . import moved
    for lost, added, detail in moved.conversions(before, after):
        gone = {"level": "fail", "kind": "number-lost", "detail": lost}
        new = {"level": "fail", "kind": "number-added", "detail": added}
        if gone in findings and new in findings:
            findings.remove(gone)
            findings.remove(new)
            findings.append({"level": "review", "kind": "unit-converted", "detail": detail})
    # A capitalised word that either text also writes in lower case is an
    # ordinary word, not a name.
    ordinary = a["_lower"] | b["_lower"]
    for name in sorted(a["name"]):
        if name.lower() in ordinary:
            continue
        if name.lower() not in b["_words"]:
            findings.append({"level": "fail", "kind": "name-lost", "detail": name})
    for name in sorted(b["name"]):
        if name.lower() in ordinary:
            continue
        if name.lower() not in a["_words"]:
            findings.append({"level": "fail", "kind": "name-added", "detail": name})
    from . import moved
    for detail in moved.dates_reshaped(before, after):
        findings.append({"level": "review", "kind": "date-reshaped", "detail": detail})
    for detail in moved.numbers_swapped(before, after):
        findings.append({"level": "review", "kind": "numbers-swapped", "detail": detail})
    for detail in moved.names_swapped(before, after):
        findings.append({"level": "review", "kind": "names-swapped", "detail": detail})
    for detail in moved.units_changed(before, after):
        findings.append({"level": "review", "kind": "unit-changed", "detail": detail})
    for detail in moved.speakers_changed(before, after):
        findings.append({"level": "review", "kind": "speaker-changed", "detail": detail})
    for detail in moved.openers_changed(before, after):
        findings.append({"level": "review", "kind": "opener-changed", "detail": detail})
    for detail in initials_changed(before, after):
        findings.append({"level": "fail", "kind": "initial-changed", "detail": detail})
    return findings


INITIALS_RE = re.compile(r"\b((?:[A-Z]\.\s?){1,3})([A-Z][a-z'’-]{1,})")


def initials_changed(before: str, after: str) -> list[str]:
    """J. Smith written as K. Smith. Leaving the initial off, or one of two, is fine."""
    def found(text: str) -> dict:
        out: dict = {}
        for match in INITIALS_RE.finditer(text):
            out.setdefault(match.group(2), []).append((re.sub(r"[\s.]", "", match.group(1)), match.group(0).strip()))
        return out
    was, now = found(before), found(after)
    out = []
    for surname in sorted(set(was) & set(now)):
        for letters, written in now[surname]:
            # each letter kept must have stood in front of this surname in the original, in the same order
            def kept_in(old: str) -> bool:
                rest = iter(old)
                return all(letter in rest for letter in letters)
            if not any(kept_in(old) for old, _ in was[surname]):
                out.append(f"{was[surname][0][1]} before, {written} after")
    return out
