# Not done yet

What is still open, so nobody has to guess.

## Known misses

- **A reshaped date.** "3 March 2025 to June 2025" became "March 3 to June 2025" and the check passed.
- **A new sentence made of old words.** The added-text check compares words. A new claim built only from words the original used is not noticed.
- **Two numbers swapped, or a fact moved to the wrong subject.** The [results page](RESULTS.md#what-it-does-not-catch) has the counts.

## Not tested

- **No person has judged the rewrites.** Only a model has done the blind reader test. The sheet for a person is in `evals/reader`.
- **The reader test favours shorter text.** A test where both versions are the same length has not been run.
- **The four kinds of small mistake** have not been through a reader test since grammar and spacing were added.
- **The voice, strength and "sound like me" settings** on the page have not been measured. They are checked by the lock like any rewrite, but nobody has tested whether they sound the way they claim.

## Not built

- Other languages. The signs of machine drafting are English only.
- Uploading a file to the page.
- A hosted version. The page runs on your own computer only.

## Will not be built

- An AI-detector score, or anything tuned to get past a detector.
