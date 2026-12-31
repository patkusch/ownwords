# Words this project uses

| Word | What it means here |
|---|---|
| Skill | A set of written instructions an AI assistant follows. Here it is [SKILL.md](../SKILL.md). |
| Checker | The small program that compares a rewrite with the original. |
| Lock | The check that fails a rewrite if something that must stay the same has changed. |
| Fact lock | The part that looks at numbers, dates, times, links, email addresses, citations, quotations and names. |
| Claim lock | The part that looks at how sure a claim is: words such as "may", "about", "often" and "not". |
| Sign | A pattern that often shows up in machine drafts, such as "it is important to note". |
| Check date | The day a sign must be looked at again. After that day it is no longer scored. |
| Finding | One thing the checker noticed, such as "a number is missing". |
| Waiver | Accepting one kind of finding as a false alarm, with a stated reason. The reason is printed in the report. |
| False alarm | The checker failed a rewrite that changed nothing in meaning. |
| Blind spot | A kind of change the checker is known to miss. They are listed on the [results page](RESULTS.md). |
| Review | The middle result. No fact changed, but there is something a person should look at. |
| New sentence, new part | A sentence, or a part of one between commas, made mostly of words the original did not use. Reported for review. |
| Reshaped date | A date that lost its day or year, while that day or year is still elsewhere in the text. Reported for review. |
| Swapped numbers, swapped names | Two numbers, or two names, that have each taken the other's place. Reported for review. |
| Changed initial | The letter in front of a surname changed, such as J. Smith written as K. Smith. Fails. Leaving the letter off is fine. |
| Changed first word | A sentence that is the same except for its first word, where that word looks like a name. Reported for review. |
| Out of place | Every fact is still in the rewrite, but one may now sit beside the wrong thing. The headline says so. |
| Unit converted | The same amount written in another unit, such as 90 minutes as 1.5 hours. Reported for review, so a person checks the sum. |
| Kept word | A word or phrase you told the tool to leave exactly as it is. If it goes missing, the rewrite fails. |
| Voice | How the rewrite should sound: your own, casual, professional, academic or simple. |
| School grade | The US school year a reader needs to follow the text easily. Lower is easier. |
| Slip | A small mistake added on purpose, such as a typo. Only added when asked for. |
| Human habit | A way people really write, such as contractions and uneven sentences. |
| Heavy word | A long or formal word with an everyday word that says the same thing. |
| Planted error | Damage done to a sample text on purpose, to see whether the checker notices. |
| Bench | The run that plants every kind of error and counts how many are caught. |
| Trial | The same drafts rewritten in different ways, so the ways can be compared. |
| Repeat run | The trial run again later with fresh assistants, to see whether a change helped or hurt. Kept in a folder named by date. |
| Held-out drafts | Drafts that are scored but never read while writing a rule. |
| Blind reader test | A reader sees two versions with no labels and picks one. |
| Ship rule | The conditions a change must meet before it goes in. See [SHIP-RULE.md](SHIP-RULE.md). |
