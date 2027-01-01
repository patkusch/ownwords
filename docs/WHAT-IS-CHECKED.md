# What the lock checks

The lock compares the original with the rewrite. It reports each of these if it went missing or appeared.

## Facts

- Numbers, including "12%", "$3 million" and numbers written as words
- Dates
- Times
- Links
- Email addresses
- Citations
- Quotations, word for word
- Names, and a person's initial: "J. Smith" written as "K. Smith" fails. Leaving the initial off is fine.

## Claims

- A word of doubt was removed, such as "may", "suggests" or "is thought to". The claim is now stronger.
- A word such as "about", "at least" or "as many as" was removed. A figure is now exact.
- A limit was removed, such as "only", "unless" or "one of the": "one of the largest firms" became "the largest firm".
- A word such as "some" or "often" was removed.
- A word of certainty was added, such as "definitely".
- The number of "not" words changed. A meaning may have flipped.

## Facts in the wrong place

- A month is still named, but the day or year that sat beside it now sits somewhere else.
- Two numbers have each taken the other's place.
- Two names have each taken the other's place.
- A quotation now sits beside a different person.
- A sentence is the same except for its first word, and that word looks like a name: "Acme paid the fine" to "Bolt paid the fine". A name that opens a sentence is not counted as a name otherwise, because every sentence opens with a capital.
- A word turned into its opposite: "rose" to "fell", "better" to "worse", "more" to "fewer", "higher" to "lower", "won" to "lost", "approved" to "rejected", "true" to "false", "supported" to "opposed", "hired" to "fired", "slightly" to "sharply", "opened" to "closed", "profit" to "loss", "positive" to "negative", "majority" to "minority", "upheld" to "overturned", "included" to "excluded", "maximum" to "minimum", "strengthen" to "weaken". "Soared" and "plunged" count as a rise and a fall.
- A number is still there but its unit changed, such as "12 weeks" to "12 months".
- An amount is written in another unit with the same value, such as "90 minutes" to "1.5 hours". This one is a point to look at, not a failure. Months, years and miles are not converted, because they do not divide exactly.

All of these are marked "review", because honest rewording can look the same.

## Words you asked to keep

- A word or phrase you named with `--keep`, or in the "Words to keep" box on the page, appears less often than in the original.

## Size

- The text got more than a fifth longer.
- More than half the words are gone.
- There are noticeably more sentences than before.
- A sentence in the rewrite uses words the original did not. It may be new, so a person should look.
- Part of a longer sentence does the same.

## What comes back

Each finding is marked "fail" or "review". One "fail" fails the rewrite. A "review" means no fact changed, but a person should look.

The report also says whether the rewrite came out plainer or heavier. That is a note, not a pass or a fail.

## What it does not check

It does not understand meaning. The blind spots are measured in the [results page](RESULTS.md#what-it-does-not-catch).
