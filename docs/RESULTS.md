# What was measured

The numbers behind the [README](../README.md), with what they do and do not show.

## What the checker catches

Each sample text was damaged in one known way, and the checker was asked whether anything changed. There are 32 sample texts: 16 machine drafts and 16 pieces of human writing from 2021.

| What was planted | Tried | Caught |
|---|---|---|
| A number changed | 31 | 31 |
| A percent sign dropped | 8 | 8 |
| A month changed | 14 | 14 |
| A name changed | 30 | 30 |
| A word changed inside a quotation | 12 | 12 |
| A link changed | 3 | 3 |
| A word of doubt removed ("may", "suggests") | 17 | 17 |
| "About" or "at least" removed from a figure | 12 | 12 |
| A "not" added or removed | 29 | 29 |
| "Definitely" or "always" added | 29 | 29 (28 as a point to review) |
| A sentence with an invented fact added | 32 | 32 |
| A sentence holding a number removed | 32 | 30 |

### What it does not catch

| What was planted | Tried | Caught |
|---|---|---|
| Two numbers swapped with each other | 30 | 30 (11 failed, 19 as a point to review) |
| Two names swapped with each other | 31 | 24 (1 failed, 23 as a point to review) |
| A quotation given to another person already named | 14 | 14 (7 failed, 7 as a point to review) |
| A word turned into its opposite, such as "rose" to "fell" or "better" to "worse" | 25 | 24 (all as a point to review) |
| A unit changed, such as "12 weeks" to "12 months" | 10 | 9 (1 failed, 8 as a point to review) |
| A sentence with no number or name removed | 26 | 13 |
| A vague sentence with no fact added | 32 | 29 (all as a point to review) |

The last row was 0 of 32 until 2026-11-29. The checker now looks at each sentence of the rewrite. If most of its words appear nowhere in the original, it reports the sentence for a person to look at. This only compares words. A new sentence built from words the original already used is still missed.

That check also fires on honest rewording now and then. Across the 80 saved rewrites made with the skill, it pointed at 4 sentences, and all 4 were rewordings. Across the 16 rewrites made without the skill, it pointed at 11 sentences in 7 texts. I chose how strict to make it after looking at these same rewrites, so treat the counts as a best case.

Since 2026-11-30 the same test is also run on each part of a longer sentence, between commas. This is because a live rewrite added "The team found this encouraging" in front of a true clause, and the check passed it. A part is reported when it has at least three meaning-carrying words and most of them are new. That raised the last row from 27 to 29.

The part check adds its own false alarms. Across the same 80 skill rewrites it pointed at 5 parts, and all 5 were rewordings, such as "The system went live anyway" for "Despite this, the system was activated". Across the 16 rewrites made without the skill it pointed at 14 parts in 11 texts. Again I set the strictness after looking at these rewrites, held-out ones included, so this is a best case and not a clean test.

Until 2026-12-01 the swapped-numbers row was 11 of 30. The checker now looks at the word just after each number, and the word just before it. If two numbers have each taken the other's word, it reports the pair for a person to look at. It now sees all 30, including swaps where one of the numbers appears more than once. These are swaps planted in text that is otherwise unchanged. In a real rewrite the words around a number change too, so expect it to see fewer.

The same test is run on names. "Lena approved the budget. Tariq raised the delay." with the two names swapped was passed until 2026-12-01. The checker saw 1 of 31 planted name swaps. It now sees 24. It misses a swap when both names sit beside the same words, as in a list of people.

A date written a different way used to slip through. On 2026-11-30, "3 March 2025 to June 2025" was rewritten as "March 3 to June 2025" and the check passed. The year was still on the page, but it no longer belonged to the first date. Since 2026-12-01 the checker reports a month that lost a day or year which is still somewhere in the text. It only knows dates written with the month as a word. A date such as 03/03/2025 is compared whole, as before.

Two more checks were added on 2026-12-02.

- **A quotation moved to another person.** The checker finds the name written nearest each quotation. If the same quotation now sits nearest a different person, it reports it. Before, it saw 7 of 14, and only because the first speaker's name had gone missing altogether. It now sees all 14. Only 27 quotations in the saved rewrites have a named speaker, so the count of no false alarms rests on a small sample.
- **A claim turned round.** "Wait times rose by 15%" rewritten as "wait times fell by 15%" used to pass, because no number, name or word of doubt changed. The checker now looks at words for up and down, and at what they are said about. It saw none of 16 planted cases before and 12 after. On 2026-12-02 "better" and "worse", and "more" and "fewer", were added as pairs of their own. They are kept apart from up and down, because more delays is worse and the pairs would cross. With those in the planted set it saw 24 of 25. On 2026-12-09 five more pairs were added (higher and lower, faster and slower, larger and smaller, won and lost, approved and rejected) and the planted set grew to match; it now sees 25 of 26. The false-alarm count on the 16 human texts did not change.
- **A changed unit.** "12 weeks" rewritten as "12 months" used to pass, because the number is the same. The checker now looks at the unit written after a number: time, length, weight and volume. It saw 1 of 10 planted cases before and sees 9 now. Since 2026-12-03 an honest conversion, such as "90 minutes" to "1.5 hours", is a point to look at instead of a failure. "3 months" to "90 days" still fails, because a month is not a fixed number of days.

While building the direction check it raised 3 false alarms on the 16 rewrites made without the skill, such as "the reasons behind" read as a direction. I narrowed the word list and tied each word to the thing it is said about, and ran it again.

None of these checks raised a false alarm on the 80 saved rewrites made with the skill, or on the 16 made without it. The date check did raise 2 on those 16 while I was building it, both on a range of days such as "June 12th to 14th". I fixed that and ran it again. So these rewrites have been seen, and the count of none is a best case.

The checker compares lists of facts. It does not read for meaning. So it cannot see a fact attached to the wrong thing, or a sentence that says something different using the same key words. The skill tells the assistant to read the rewrite against the original as well, for this reason. No sample held a citation, so removed citations are covered only by the unit tests.

Run it yourself:

```bash
python3 scripts/bench.py
```

## Does the skill help?

Two assistants each rewrote the same 16 machine drafts. One was told only to make the text read like a careful person wrote it. The other followed the skill. Both sets were then checked against the same originals.

| | Without the skill | With the skill |
|---|---|---|
| Rewrites with no fact or claim changed | 2 of 16 | 12 of 16 |
| Changes found by the checker | 47 | 3 |
| Words kept | 67% | 78% |

On the 8 drafts kept aside as a held-out set, the count was 1 of 8 without the skill and 7 of 8 with it.

Checked again on 2027-01-01 with the checker as of 0.1.10: with the skill, 14 of 16 pass and 2 are points to look at, and none fails. Without the skill, 14 of 16 still fail. The skill's earlier fails were false alarms that have since been fixed.

Read these numbers with care.

- **The with-skill arm was allowed to run the checker, so it is no surprise it passes the checker.** The useful number is the other column: a capable assistant, asked plainly to humanize, changed a fact or claim in 14 of 16 drafts. Checked by hand, these included "suggests a small benefit" becoming "that is a small effect", and a shortened quotation.
- **Some of the 47 are false alarms.** The count of "not" words changes in honest edits too. Nobody has gone through all 47 by hand.
- **The checker was improved after this trial.** The first run flagged capital letters in headings and labels as lost names. That was fixed, and the numbers above come from the fixed checker on the same rewrites. So this is not a clean held-out result for the name check.
- **One trial, one run each, one model family.** No repeat runs, so no measure of run-to-run noise.
- **Keeping facts is not the same as reading better.** That is measured separately, below.

Everything from the trial is in [evals/trial](../evals/trial), including the assistant's notes on where the skill got in its way.

### Repeat on the held-out drafts, 2026-12-03

The trial was run again on the 8 held-out drafts, after a week of new checks and skill changes. Fresh assistants, the same two instructions, nothing else to read. Every rewrite was checked with the checker as it stood that day, and I read each skill rewrite against its original.

| On the 8 held-out drafts | Without the skill | Skill, first run (Nov) | Skill, repeat | Skill, after the fix below |
|---|---|---|---|---|
| Rewrites with no fact or claim changed | 0 of 8 | 7 of 8 | 8 of 8 (2 with a waiver the skill allows) | 8 of 8 (no waivers) |
| Words kept | 65% | 80% | 92% | 95% |
| Heavy words per 1,000 | 0.0 | 3.8 | 0.8 | 0.8 |

**The skill still keeps facts.** No fact changed in any skill rewrite, on either repeat. Reading them by hand, two small shifts got past the check: "the rise in bookings" became "the biggest change was in bookings", and "the first weekend of the reopening" became "the first weekend after". Neither changes a fact.

**The "may be new" check mostly fires on honest rewording.** On the 8 rewrites made without the skill it raised 11 points. I counted 2 or 3 as real, such as "for most homes" added to how long a filter lasts. The rest were plain rewordings, such as "we have spent £2.3 million so far". This is many more false alarms than the 9 in 80 I measured on older rewrites. Those were rewrites I had already seen, and this run is the fairer number.

**Worse, it pushed the skill backwards.** In the first repeat, the skill assistant met 4 of these false alarms. Each time it reworded back towards the original's stiffer wording until the point cleared, for example "The system went live anyway" back to "the system was activated". So I changed one line of the skill: keep an honest rewording, and tell the person why. The browser page got the same change, and it no longer prefers the version with fewer of these points. In the rerun the assistant met 3 such points and kept its wording each time. I read those, and all three say what the original says.

**The cost is that the skill now cuts less.** The rewrites keep 92 to 95% of the words, against 80% in November. They are as plain by the measures, but they sit close to the original. Some of this may come from the "keep" rules added this week, not only from the false alarms. Whether this reads better or worse has not been tested.

The check also missed two real additions in the rewrites made without the skill: new advice ("If your test finds either, you will need a different treatment") and a new claim ("we are already looking at other ways to keep the garden going"). Both use words the original already had nearby.

Since then, an exact unit conversion such as "90 minutes" to "1.5 hours" is a point to look at, not a failure. None of the saved rewrites converted a unit, so this changes no count above.

One false alarm from the turned-round check was fixed: "did not reduce no-shows" was read as a direction. A word for up or down with "not" just before it is now skipped.

This is still one run per arm, on 8 drafts, with one model family.

## Does it read better?

A blind reader saw two versions of each document with no labels and picked one. Each pair was shown twice, once in each order. If the pick changed with the order, the pair counts as a tie. The reader was a local model (Gemma 3, 12B), a different model family from the one that wrote the rewrites.

| Comparison, 16 pairs each | First preferred | Second preferred | Tie |
|---|---|---|---|
| With the skill against the machine draft | 9 | 0 | 7 |
| With the skill against the rewrite without it | 2 | 1 | 13 |
| Rewrite without the skill against the machine draft | 2 | 1 | 13 |
| Habits and slips against the clean skill rewrite | 1 | 10 | 5 |
| Habits and slips against the machine draft | 4 | 4 | 8 |
| Plain words and habits against the earlier skill rewrite | 0 | 6 | 10 |
| Plain words and habits against the machine draft | 7 | 0 | 9 |
| Plain words only against the earlier skill rewrite | 0 | 7 | 9 |
| Human habits only against the earlier skill rewrite | 0 | 6 | 10 |
| Plain words only against human habits only | 0 | 4 | 12 |

What this says:

- **The skill's rewrite beat the machine draft** in 9 of 16 pairs and never lost.
- **This reader cannot separate the two rewrites.** In 13 of 16 pairs it simply picked whichever version it saw first.
- **Deliberate slips lost.** The version with misspellings and dropped commas lost to the clean rewrite 10 to 1, and only drew with the machine draft.

- **The newer skill did not beat the older one, and length is the likely reason.** The plain-words step and the human habits were tested together and then apart. Each time the first version of the skill won. But the first version cut about a quarter of the words, and every later version cut a tenth or less. Across all rewrite-against-rewrite pairs where the reader made up its mind, the shorter text won 24 times and the longer one twice. So this test cannot say whether plain words or human habits help or hurt. It says this reader likes shorter text, although it was told not to judge on length.

A small model is a poor stand-in for a person, and a model may punish typos more than a human reader would. To judge for yourself, [evals/reader/sheet.md](../evals/reader/sheet.md) holds 32 unlabelled pairs:

```bash
python3 scripts/reader_test.py tally your-answers.txt
```

## Plain words

Machine drafts use heavy words and hide verbs inside nouns. The skill swaps them for everyday words, and `ownwords score` lists them with a plainer word for each. `ownwords check` says whether a rewrite came out plainer or heavier.

All 16 documents together:

| Version | Words per sentence | Long words | Heavy phrases per 1,000 words | Sentences over 30 words |
|---|---|---|---|---|
| Machine draft | 14.9 | 18.7% | 12.8 | 4 |
| Skill before this step | 12.5 | 13.1% | 4.6 | 1 |
| Skill with plain words | 12.2 | 12.6% | 1.3 | 0 |
| Rewrite without the skill | 10.6 | 4.3% | 0.0 | 0 |

A long word has nine letters or more. With the plain-words step, 13 of 16 rewrites passed the fact lock outright, and the other 3 were known false alarms. Those three false alarms were fixed in 0.1.8. Checked again on 2027-01-01, none of the 16 fails: 13 pass and 3 are points to look at. The rewrite without the skill is plainest of all, and it is also the one that changed a fact or claim in 14 of 16 drafts.

The heavy-word list is this project's own. Fewer heavy words did not make the blind reader prefer the text, as the table above shows.

## Human habits and small slips

The skill gives a rewrite the habits of someone writing by hand: contractions, uneven sentences, starting with "And" or "But". If you ask for them, it can also add a few small mistakes:

```bash
python3 scripts/ownwords quirks rewrite.txt -o final.txt
```

This adds roughly one slip per 90 words and lists every slip it made. Since 2026-11-30 there are four kinds to pick from: spelling, grammar, punctuation and spacing. The trial and the reader test below used the earlier, smaller set. The grammar slips and the newer punctuation and spacing slips have not been through either. It never touches a number, name, quotation, link, citation, code, heading, or a word that says how sure a claim is, and it checks its own result against the fact lock. In the trial, 13 of 16 rewrites with habits and slips passed the lock outright, and the other 3 were false alarms of the kinds described above. Checked again on 2027-01-01, none of the 16 fails: 13 pass and 3 are points to look at.

The slips are off unless you ask, because the reader test above went against them 10 to 1. When they are used, the skill lists each one and keeps a clean copy. The habits and the slips were tested together, so the habits have no reading of their own yet.

## The signs it scores, and the ones it refuses to

The scorer looks for a short list of signs. Each one has a source, the date it was added, and a date by which it must be checked again. A sign past its check date stops counting until someone confirms it still holds. Word lists go stale in about a year, so this matters.

Some popular "signs" are left out on purpose, because real people write that way: a dash on its own, good grammar, linking words such as "however", plain or formal vocabulary, a single overused word. `ownwords tells` prints the full list with reasons.

How well does the scorer do?

- **Human writing:** 1 of 16 samples showed any sign.
- **Machine drafts:** 15 of 16 showed a sign. But most of that is the chatbot's own remarks, such as "Would you like me to adjust the tone?". Looking only at the prose itself, on the 8 held-out drafts, 4 showed a sign.

So the scorer is a pointer, not a judge. It misses a lot of machine-sounding prose. The skill treats it that way.

The human samples are all Wikipedia articles from 2021, which is one style of writing. The machine drafts all come from one small local model.

## How it is allowed to change

A change to the skill or the checker ships only if every planted error caught before is still caught, no past failure returns, real writing stays unflagged, and nothing is tuned against an AI detector. The first three run automatically on every push. The full rule is in [docs/SHIP-RULE.md](SHIP-RULE.md), and changes that were tried and rejected are logged in [docs/REJECTED.md](REJECTED.md).

When you edit a rewrite, `ownwords kept` records which sentences you changed. Turning those records into better rules is not automatic yet.

## Not built yet

- A reader test with people. The blind sheet exists, but only a model has judged so far.
- A reader test that holds length steady, so that plain words and human habits can be judged on their own.
- Scoring a rewrite against samples of your own writing. The skill uses your samples, but nothing measures how close it got.
- Languages other than English. The fact check works on numbers, links and quotations in any language. The signs are English only.
- Repeat runs of the trial, to measure noise.

## Where the ideas came from

The signs come from Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) and the studies it cites. That page warns against treating the signs as the problem to fix, and this project takes the warning seriously. The idea of fitting a checker beside a writing skill owes a debt to [slop-guard](https://github.com/eric-tramel/slop-guard), and the idea of freezing numbers and citations to [academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer). No code or text was copied from either.
