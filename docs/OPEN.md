# Not done yet

What is still open, so nobody has to guess.

## Known misses

- **A new sentence made of old words.** The added-text check compares words. A new claim built only from words the original used is not noticed.
- **A removed sentence with no number or name in it.** Caught about half the time. A check for this was tried and raised far too many false alarms. See [what was turned down](REJECTED.md).
- **Some swapped names.** 7 of 31 planted swaps are still missed, where both names sit beside the same words.
- **Swapped numbers in a heavily reworded sentence.** All 30 planted swaps are seen, but those were planted in text that was otherwise unchanged.
- **A claim turned round in other words.** "Rose" to "fell", "better" to "worse", "more" to "fewer", "higher" to "lower", "faster" to "slower", "larger" to "smaller", "won" to "lost" and "approved" to "rejected" are seen 25 times in 26 planted cases. "Before" to "after" is not looked at, because rewrites move those around all the time. When both opposite words sit in the same sentence ("the higher high water and the lower high water") a swap is not noticed.
- **A dropped direction word.** "The rise in bookings" becoming "the change in bookings" is missed. A check for it was tried and raised too many false alarms.
- **Some honest conversions still fail.** "90 minutes" to "1.5 hours" is now a point to look at. "3 months" to "90 days", or km to miles, still fails, because those do not convert exactly.
- **A fact moved to the wrong subject in any other way.** The checker does not read for meaning.
- **A reshaped date written in digits,** such as 03/03/2025. Only dates with the month as a word are looked at part by part.
- **A slash date that could be two days.** "5/3/2025" could be 5 March or 3 May, so it is not matched with either in words. "31/12/2025" can only be one day, and is matched.
- **The same amount of time in other words.** "24 hours" against "a day" fails as a lost number.
- **Half-years.** "H1 2025" against "the first half of 2025" fails.
- **A changed name at the start of a sentence** is seen only when the rest of the sentence is word for word the same.

The [results page](RESULTS.md#what-it-does-not-catch) has the counts.

## Found in the repeat trial, 2026-12-03

- **The "may be new" check raises many false alarms on fresh rewrites:** about 8 of 11 points. The skill and the page now both say to keep an honest rewording. The page's version has been tested with a stand-in model only. Two real runs with the 12B model did not reach that step.
- **The skill now cuts much less:** 95% of words kept, against 80% before. Whether that reads worse is not tested.
- **Three unclear spots in the skill were fixed on 2026-12-03:** a bracketed writing note is a blank to keep, labels normal for the document are not a sign, and the original's own formatting stays. These lines have not had a trial run.

## Not tested

- **No person has judged the rewrites.** Only a model has done the blind reader test. The sheet for a person is in `evals/reader`.
- **The reader test favours shorter text.** A test where both versions are the same length has not been run.
- **The four kinds of small mistake** have not been through a reader test since grammar and spacing were added.
- **The voice, strength and "sound like me" settings** on the page have not been measured. They are checked by the lock like any rewrite, but nobody has tested whether they sound the way they claim.

## Not built

- Other languages. The signs of machine drafting are English only.
- Opening a Word or PDF file on the page. It opens plain text files only.
- A hosted version. The page runs on your own computer only.

## Will not be built

- An AI-detector score, or anything tuned to get past a detector.
