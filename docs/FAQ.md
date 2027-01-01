# Questions people ask

**Will this get my text past an AI detector?**
No. It is not built for that and is never tuned against a detector.

**Does my text leave my computer?**
The checker sends nothing anywhere. It reads the two files and prints a report. On the browser page, the rewrite is written by a model running on your own computer, so the text stays there too. If you use the skill with an AI assistant instead, the rewrite is done by that assistant, under its own terms.

**What do I need to install?**
Python 3.10 or newer. Nothing else.

**Can I use the checker without the skill?**
Yes. Give it any original and any rewrite, whoever or whatever wrote them.

**The checker failed my rewrite, but the meaning is the same. What now?**
That is a false alarm. Run the check again with `--waive` and a reason. The reason is printed in the report, so nothing is hidden. Please also open an issue so the false alarm can be fixed.

**The checker passed a rewrite that changed something. How?**
It compares key items, not meaning. It misses a fact moved onto the wrong subject, and about one in four swaps of two names. The [results page](RESULTS.md) lists what it misses and how often. Read the rewrite once yourself.

**It says "look at" a sentence that seems fine. Why?**
The sentence, or part of it, uses words the original did not. That is how a new claim usually shows up, but an honest rewording can look the same. Nothing has failed. Read the sentence, and keep it if it says what you meant. Do not reword it back towards the original just to clear the point. In a repeat trial, about 8 in 11 of these points were honest rewordings.

**It says a fact may be in the wrong place. What does that mean?**
Every number, name and quotation is still there, but one may now say something different. Two numbers may have swapped, a quotation may sit beside another person, or "rose" may have become "fell". Compare that line with your original.

**I wrote 90 minutes as 1.5 hours. Why does it ask me to look?**
The number changed, so it cannot be sure the amount did not. It checks the sum for time, metric length, weight and volume, and only asks you to look. If the sum is wrong, it fails.

**I wrote 5/3/2025 as 5 March 2025. Why did it fail?**
Because 5/3/2025 could also be 3 May. The checker does not guess which way round you meant. When one part is above 12, such as 31/12/2025, there is only one answer, and it matches 31 December 2025.

**Why did "J. Smith" to "K. Smith" fail, when "Smith" on its own passes?**
Leaving an initial off keeps the person the same. Changing it may name someone else.

**It passed, but a sentence was added. How?**
The check only compares words. A new sentence built from words the original already used is not noticed.

**Can I send someone the result?**
Yes. `ownwords check original.txt rewrite.txt --html report.html` saves one page with the verdict, every point, and what changed word by word. It opens in any browser, needs no internet, and prints cleanly.

**Can I check many rewrites at once?**
Yes. Give two folders in place of two files. Each rewrite is checked against the original with the same file name, and you get one line per file. Add `--html reports` to save one page per file, with an index page that lists them all. `ownwords score` takes a folder too.

**I keep the same words safe every time. Do I have to type them each time?**
No. Put them in a file, one per line, and add `--keep-file words.txt`. Lines that start with # are skipped.

**Can I use it in a script?**
Yes. `--quiet` prints only PASS, REVIEW or FAIL, and the exit code says the same: 0 passed, 3 look at it, 1 failed, 2 the command was wrong. For two folders it gives the worst result of any file. Add `--strict` to count a point to look at as a failure, and `--json` to get every point in a form another program can read.

**Can I choose how it sounds?**
On the page, yes. Pick a voice, say how much to change, name words to keep, or paste your own writing for it to copy. The check runs the same way whatever you pick.

**Does it give me an AI-detector score?**
No, and it will not. Detectors are unreliable, and chasing their score makes writing worse.

**Does it work in other languages?**
Partly. Numbers, links and quotations are checked in any language. The signs of machine drafting are English only.

**Will the rewrite be shorter?**
Usually. Sentences that say nothing are cut. Nothing that carries a fact is cut.

**Can it add typos so the text looks more human?**
Only if you ask. You can pick spelling, grammar, punctuation or spacing mistakes, or any mix. None of them touches a number, a name, a quotation or a link. In a blind test, a reader preferred the clean version 10 times and the version with slips once.

**Why do the signs have dates?**
The words machines overuse change from year to year. Each sign has a day it must be checked again. After that day it is no longer scored.
