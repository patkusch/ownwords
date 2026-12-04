"""Write a check as one HTML page that can be saved, sent or printed.

The page holds everything it needs. It loads nothing from the internet and runs
no script, so it opens the same way anywhere.
"""
from __future__ import annotations

import datetime
import difflib
import html
import re

from . import plain, tells

TITLES = {
    "pass": ("Passed", "Every number, date, name, link, quotation and word of doubt checked is still there."),
    "review": ("Passed, with points to look at", "No fact changed. Read the points below before you use it."),
    "fail": ("Failed", "The rewrite changed something it must not change. The problems are listed below."),
}
PLACE = ("Look closely before you use this",
         "Every fact is still there, but one may be in the wrong place. The points below say which.")

STYLE = """
body { font: 16px/1.55 Georgia, serif; color: #1d1b18; background: #faf8f4; margin: 0; }
main { max-width: 980px; margin: 0 auto; padding: 32px 20px 48px; }
h1 { font-size: 28px; margin: 0 0 4px; } h2 { font: 600 13px/1.4 system-ui, sans-serif; letter-spacing: .06em;
text-transform: uppercase; color: #6b655c; margin: 28px 0 8px; }
.small { color: #6b655c; font: 13px/1.5 system-ui, sans-serif; }
.banner { border-radius: 10px; padding: 14px 18px; margin: 20px 0; font-family: system-ui, sans-serif; }
.banner b { display: block; font-size: 18px; }
.pass { background: #e6f3ea; color: #1f6b3a; } .review { background: #fbf0d4; color: #7a5200; }
.fail { background: #fbe6e3; color: #9b1c1c; }
ul { padding-left: 0; list-style: none; } li { margin: 6px 0; }
.tag { display: inline-block; min-width: 64px; font: 600 12px/1.8 system-ui, sans-serif; border-radius: 6px;
text-align: center; margin-right: 8px; }
table { border-collapse: collapse; font: 14px/1.5 system-ui, sans-serif; }
td, th { padding: 4px 14px 4px 0; text-align: left; border-bottom: 1px solid #e3ddd2; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.text { white-space: pre-wrap; background: #fff; border: 1px solid #e3ddd2; border-radius: 10px; padding: 14px; }
ins { background: #dff0e3; text-decoration: none; } del { background: #f8dcd8; color: #7a2a22; }
@media (max-width: 700px) { .two { grid-template-columns: 1fr; } }
@media print { body { background: #fff; } .text { border-color: #bbb; } }
"""


def _changes(before: str, after: str) -> str:
    a, b = re.split(r"(\s+)", before), re.split(r"(\s+)", after)
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            out.append(html.escape("".join(b[j1:j2])))
            continue
        gone, new = "".join(a[i1:i2]).strip(), "".join(b[j1:j2])
        if gone:
            out.append(f"<del>{html.escape(gone)}</del> ")
        if new.strip():
            out.append(f"<ins>{html.escape(new.strip())}</ins>" + html.escape(new[len(new.rstrip()):]))
    return re.sub(r"(?<=[^\s>])(<ins>|<del>)", r" \1", "".join(out))


def _row(label: str, before, after) -> str:
    return f"<tr><td>{html.escape(label)}</td><td>{html.escape(str(before))}</td><td>{html.escape(str(after))}</td></tr>"


def page(before: str, after: str, result: dict, labels: dict, out_of_place: bool = False,
         names: tuple[str, str] = ("the original", "the rewrite")) -> str:
    """The whole report as one HTML page."""
    verdict = result["verdict"]
    title, detail = PLACE if verdict == "review" and out_of_place else TITLES[verdict]
    points = []
    for level in ("fail", "review"):
        for f in result[level]:
            word = "Changed" if level == "fail" else "Look at"
            points.append(f'<li><span class="tag {level}">{word}</span>'
                          f'{html.escape(labels.get(f["kind"], f["kind"]))}: {html.escape(str(f["detail"]))}</li>')
    for f in result.get("waived", []):
        points.append(f'<li><span class="tag review">Waived</span>{html.escape(labels.get(f["kind"], f["kind"]))}: '
                      f'{html.escape(str(f["detail"]))}. Reason given: {html.escape(f["reason"])}</li>')
    notes = "".join(f'<li><span class="tag">{html.escape(n.split(":")[0].capitalize())}</span>'
                    f"{html.escape(n.split(': ', 1)[-1])}</li>" for n in result.get("plain", []))
    m_a, m_b = plain.measure(before), plain.measure(after)
    s_a, s_b = tells.score(before), tells.score(after)
    table = "".join([
        "<tr><th></th><th>Before</th><th>After</th></tr>",
        _row("Words", m_a["words"], m_b["words"]),
        _row("Words per sentence", m_a["words_per_sentence"], m_b["words_per_sentence"]),
        _row("School grade needed to read it (US)", m_a["reading_grade"], m_b["reading_grade"]),
        _row("Heavy words per 1,000 words", m_a["heavy_per_1000_words"], m_b["heavy_per_1000_words"]),
        _row("Signs of machine drafting, points per 1,000 words", s_a["per_1000_words"], s_b["per_1000_words"]),
    ])
    when = datetime.date.today().isoformat()
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>ownwords check: {html.escape(title)}</title><style>{STYLE}</style></head>
<body><main>
<h1>ownwords check</h1>
<div class="small">{html.escape(names[0])} against {html.escape(names[1])}, checked on {when}</div>
<div class="banner {verdict}"><b>{html.escape(title)}.</b>{html.escape(detail)}</div>
<h2>What the check found</h2>
<ul>{"".join(points) or "<li>Nothing to report.</li>"}{notes}</ul>
<h2>Before and after</h2>
<table>{table}</table>
<h2>What changed, word by word</h2>
<div class="text">{_changes(before, after)}</div>
<h2>The two texts</h2>
<div class="two"><div><div class="small">Before</div><div class="text">{html.escape(before)}</div></div>
<div><div class="small">After</div><div class="text">{html.escape(after)}</div></div></div>
<p class="small">The check compares numbers, dates, names, links, quotations and words of doubt. It does not understand
meaning, so read the rewrite once yourself. It does not hide that a text was machine-drafted and is not meant to.</p>
</main></body></html>
"""


def index(results: dict, links: dict, names: tuple[str, str]) -> str:
    """One page listing every file of a folder check, each linked to its own report."""
    rows = []
    for name, result in results.items():
        verdict = result["verdict"]
        word = {"pass": "Passed", "review": "Look at", "fail": "Failed"}[verdict]
        count = len(result["fail"]) + len(result["review"])
        rows.append(f'<tr><td><a href="{html.escape(links[name])}">{html.escape(name)}</a></td>'
                    f'<td><span class="tag {verdict}">{word}</span></td><td>{count}</td></tr>')
    counts = {v: sum(1 for r in results.values() if r["verdict"] == v) for v in ("pass", "review", "fail")}
    when = datetime.date.today().isoformat()
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>ownwords check: {len(results)} files</title><style>{STYLE}</style></head>
<body><main>
<h1>ownwords check</h1>
<div class="small">{html.escape(names[0])} against {html.escape(names[1])}, checked on {when}</div>
<div class="banner {"fail" if counts["fail"] else "review" if counts["review"] else "pass"}"><b>{len(results)} checked.</b>
{counts["pass"]} passed, {counts["review"]} to look at, {counts["fail"]} failed.</div>
<table><tr><th>File</th><th>Result</th><th>Points</th></tr>{"".join(rows)}</table>
<p class="small">Open a file to see each point and what changed, word by word.</p>
</main></body></html>
"""

