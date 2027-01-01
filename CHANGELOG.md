# Changelog

What changed, newest first.

## [0.1.12](https://github.com/patkusch/ownwords/releases/tag/v0.1.12) (2027-01-01)

Half-years like H1 2025 now match, and more words turned into their opposites are pointed out.

- "H1 2025" against "the first half of 2025" failed as a lost date. H1 and H2 now match the first and second half of a year.
- "Sales soared" turned into "Sales slumped" passed. Soared, surged, plunged, slumped, tumbled and similar words now count as a rise or a fall.
- Eight more pairs of opposites are pointed out: opened and closed, profit and loss, positive and negative, majority and minority, upheld and overturned, included and excluded, maximum and minimum, strengthen and weaken.

## [0.1.11](https://github.com/patkusch/ownwords/releases/tag/v0.1.11) (2027-01-01)

Claim checks catch more doubt words, limits and opposites, and a new script re-checks the saved trial rewrites.

- "The drug is thought to work" turned into "The drug works" passed. "Thought to", "believed to" and "said to be" now count as words of doubt.
- "As much as $5" turned into "$5" passed. "As much as", "as many as", "as high as" and their opposites now count like "up to".
- "One of the largest firms" turned into "the largest firm" passed. "One of the" and "among the" before a word like "largest" or "first" now count as a limit.
- Four more pairs of opposites are pointed out: true and false, supported and opposed, hired and fired, slightly and sharply.
- "Spring 2024" turned into "autumn 2024" passed. A season before a year is now part of the date. "Fall" is autumn.
- "In May", opening a sentence, was not read as the month, so moving it failed as a lost date.
- "As many as 40" was counted as the how-often word "many".
- The bench now catches 13 of 26 removed sentences with no number or name, up from 12.
- `scripts/trial_check.py`, or `make trial`, checks every saved trial rewrite again and counts pass, review and fail for each set. A test fails if a rewrite made with the skill ever fails again.
- The results page, open list, FAQ and security policy are brought up to date. With the checker as of 0.1.10, no saved rewrite made with the skill fails.

## [0.1.10](https://github.com/patkusch/ownwords/releases/tag/v0.1.10) (2026-12-31)

Two new checks, and nine fair rewrites that no longer fail.

- **New:** "J. Smith" written as "K. Smith" fails as a changed initial. Leaving the initial off, or one of two, is fine.
- **New:** "Acme paid the fine" turned into "Bolt paid the fine" is pointed out. A name that opens a sentence was not counted before. Only a sentence that is the same apart from its first word is looked at, and on the 120 saved rewrites it raised no false alarm.
- "The N.H.S. agreed" was pointed at as a new sentence, because its dots were read as full stops.
- "Half a percent" now matches 0.5%.
- "Half", "third" and "quarter" no longer count as new wording when the original gives the figure.
- "At 10.30" and "until 17.45" now match 10:30 and 17:45. A dot is read as a time only after "at", "until", "till" or "by".
- "J.R. Smith" against "J. R. Smith" failed as a lost name since 0.1.9. Initials in front of a name are no longer squeezed into one word.
- "Jan-Mar" was read as a name. It is now two months.
- "2 in the afternoon" now matches 2pm, and "9 in the morning" matches 9am.
- "Nineteenth" now matches 19th, up to "thirtieth".
- "31/12/2025" now matches "31 December 2025". A slash date is read this way only when one part is above 12, so "5/3/2025" still could be March or May.
- A test now fails if a kind of finding has no plain-English label.

## [0.1.9](https://github.com/patkusch/ownwords/releases/tag/v0.1.9) (2026-12-30)

Thirteen fixes. Each was a fair rewrite that failed, or a change that was missed.

- "2.5m units" and "3bn users" now match "2.5 million" and "3 billion". "Bn" and "tn" always mean billions and trillions. "M" means million only before a plural such as "units" or "people", so "2.5m tall" stays metres.
- "FY24" now matches "fiscal 2024".
- "In '99" now matches 1999, and "since '05" matches 2005. A short year is read only after a word like "in", "since" or "from".
- "The late 90s" now matches "the late 1990s". "Her 30s" is an age, so only "the" in front counts.
- "U.S." now matches "US", and "E.U." matches "EU".
- "https://example.org/a" written as "example.org/a" now matches. Changing http to https still counts as a change.
- "3 pc" now matches 3%. "3 PCs" is left alone.
- "Ana thanked Bo" turned into "Bo thanked Ana" passed, because names of two letters were skipped. It is now pointed out. Mr, Dr and St are not names on their own.
- "O’Brien" with a curly apostrophe now matches "O'Brien".
- "5p" now matches "5 pence", and "5 bucks" matches "$5". "5pm" is still a time.
- "Phase II" and "World War II" now match "Phase 2" and "World War Two". "Henry VIII" stays a name.
- "4½%" now matches 4.5%, and "½ hour" matches "half an hour".
- "The nineties" now matches "the 1990s", and is no longer pointed at as new wording.

## [0.1.8](https://github.com/patkusch/ownwords/releases/tag/v0.1.8) (2026-12-30)

Five fixes: fewer false alarms on fair rewrites, from slash dates, numbers written as words, "isn't just", a sales slogan and "Featuring" before a name.

- "On 01/02/2024" rewritten as "On 1/2/2024" was failed as a changed date. A leading zero in a slash date no longer makes it a different date.
- "Up from 5 to 7" rewritten as "Up from five to seven" was pointed at as new wording. Numbers written as words (five, third, number) no longer count as new words: the fact check already compares them.
- "The real story isn't just about the numbers", cut from a rewrite, failed as a lost "not". "Isn't just" is now a figure of speech, like "is not just" already was.
- "Don't let the darkness hold you back!", cut from a rewrite, failed as a lost "not". That sales line no longer counts. A real "don't" still does.
- "Featuring Nadia Halabi" was read as the name "Featuring", so rewording it failed. Featuring, starring, introducing, presenting and including are no longer read as names.
- The bench now catches 12 of 26 removed sentences with no number or name, not 13. The one lost was only ever caught through the "isn't just" false alarm.
## [0.1.7](https://github.com/patkusch/ownwords/releases/tag/v0.1.7) (2026-12-29)

Ten fixes: fewer false alarms from the chatbot-leftover sign, and the fact and claim checks read more ways of writing the same day, length and amount.

- "Few people agree" rewritten as "Many people agree" passed. "Many", "most" and "lots of" against "few" now count as a pair of opposites, so the turn is pointed out.
- "Studies show that coffee helps.[1]" was scored as an unnamed source, because the citation sat after the full stop. A citation right after the stop now counts for the sentence before it.
- "Let me know if you would like the blue one or the red one" was scored as a sure chatbot leftover. That sign now needs a helper'\''s offer after it, such as "me to", "any changes" or "a shorter version". The curly ’ in "you’d" now counts too.
- "Certainly, I would never do that" was scored as a sure chatbot leftover. "Certainly," and "Sure," now count only before a helper'\''s offer: "I'\''d be happy to", "I can help", "I'\''ll rewrite", "I'\''ve revised".
- "That is a great question to ask your doctor" was scored as a sure chatbot leftover. "Great question" now counts only when it stands alone, followed by a stop, comma or the end of the line.
- "As an AI researcher, I study models" was scored as a sure chatbot leftover. "As an AI" now counts only when a comma follows it, as in "As an AI language model, I cannot".
- "It took 2 weeks" rewritten as "It took a fortnight" was failed for a lost number. "A fortnight" now reads as 2 weeks.
- "Open Mon-Fri" rewritten as "Open Monday to Friday" was failed for a new date, because only "Mon" was read. The day after the dash in "Mon-Fri" or "Sat–Sun" now reads as a day too.
- "We met on the first of May" rewritten as "We met on May 1" was failed for a new number, and "first" changed to "second" passed. "First" and "second" now read as 1st and 2nd next to a month name. On their own they are still words.
- "He is 6ft" rewritten as "He is 6 feet" was pointed at as new wording. Short forms of units (ft, km, kg, lb, hrs, mins, secs, yrs, wk, mi, cm, mm, ml) now count as the same words spelled out.
## [0.1.6](https://github.com/patkusch/ownwords/releases/tag/v0.1.6) (2026-12-28)

Ten fixes to the fact and claim checks: more ways of writing the same number are read as the same, and words turned into their opposites are caught.

- "It costs $0.50" rewritten as "It costs 50 cents" was failed. Cents and pence, in figures or in words, now read as $0.50 and £0.20.
- "It weighs 2 lbs" rewritten as "2 pounds" was failed, because "pounds" was read as money. When the other text writes the same number with lb or lbs, the two now match.
- "It took 2.5 hours" rewritten as "two and a half hours", and "24 staff" as "2 dozen staff", were failed. "Two and a half" now reads as 2.5, "two dozen" as 24 and "half a dozen" as 6.
- "Temperatures hit 40C" rewritten as "40°C" was failed for a lost number and a lost name "C". A number with C or F right after it now reads as a temperature.
- "The drug is effective" rewritten as "The drug is ineffective" passed. A word that one text writes with "un-", "non-", "in-" or "im-" and the other without now fails as an opposite word. "Unclear" rewritten as "not clear", and "inefficient" as "less efficient", still pass.
- "Costs went up" rewritten as "Costs went down" passed. "Go up", "went up", "gone up" and the same with "down" now count as a direction, like "rose" and "fell".
- "In Q1 2024" rewritten as "In the first quarter of 2024" was pointed at as new wording. Q1 to Q4 now count as the same words as "first quarter" to "fourth quarter".
- "1 in 4 people" rewritten as "25% of people" or "one out of four people" was failed. "1 in 4" and "1 out of 4" now read as a quarter. "2 in 3 days" is still two numbers.
- "Prices rose 50%" rewritten as "Prices rose by half" was failed. A part (half, a third, a quarter) now matches the same share written in percent, to the nearest whole percent.
- "We met at 9:30" rewritten as "We met at half past nine" was failed for a lost time and a new number. "Half past", "quarter past" and "quarter to" an hour now read as clock times.
## [0.1.5](https://github.com/patkusch/ownwords/releases/tag/v0.1.5) (2026-12-27)

Twelve fixes: fewer false alarms from the signs of machine drafting, and the fact check reads ordinals, money ranges, short forms and percent spellings as the same facts.

- "Great question, said the teacher" was scored as a sure chatbot leftover. "Great question" in quotation marks or followed by "said", "asked" and the like is now left alone.
- "40 percent" rewritten as "40 per cent" or "40%" was flagged as new wording. The three spellings now count as one word.
- "He finished third" changed to "He finished fourth" passed, because one-word ordinals were not read. "Third" to "twelfth" now read as 3rd to 12th. "A third" is still a part, and "Third," at the start of a list step is left alone.
- A paragraph that opens with "Overall," or "Ultimately," was scored as a stock ending wherever it stood. Those openers now count only in the last paragraph, where a stock ending sits.
- "Studies show the drug works (Smith 2020)" was scored as an unnamed source, though the citation names it. The unnamed-source sign no longer counts when the same sentence carries a citation such as [3] or (Smith 2020).
- An editor's note in brackets, such as "[Name withheld]", was scored as a template placeholder left in by a chatbot. A placeholder now has to look like one: [Name], [Your Name/Department], [Insert link here].
- "Of course, I know him" and "Absolutely, I agree" were scored as chatbot leftovers. That sign now needs the helper'\''s next words ("Sure, I can help", "Certainly! Here is"), not any "I".
- "Here is the post office" or "Here is the email address for the school" was scored as a chatbot leftover. That sign now needs the colon a chatbot puts before its draft ("Here's a polished version of your post:"). The AI samples score the same as before.
- "I hope this helps my brother with his homework" was scored as a chatbot leftover. "I hope this helps" now counts only as a sign-off, when the sentence ends there.
- Words per sentence counted the words of very short sentences but not the sentences, so "Ana came to the big town today. Bo left." was 9 words per sentence instead of 4.5. Short sentences that end with a full stop now count; headings still do not.
- "Tickets cost $5-10" rewritten as "$5 to $10" was failed, because the 10 had no dollar sign. In a money range, the currency sign now belongs to both ends.
- "Tue, Thurs and Sat" rewritten as "Tuesday, Thursday and Saturday" was pointed at as new wording. The new-wording check now knows common short forms (day and month names, dept, govt, approx, info, admin, mgmt) as the same words spelled out.

## [0.1.4](https://github.com/patkusch/ownwords/releases/tag/v0.1.4) (2026-12-27)

Fifteen fixes to the fact check: more ways of writing the same fact are read as the same, and a few more real changes are caught.

- "20°C" rewritten as "20 degrees Celsius", or written with the ℃ sign, was failed as a lost name. A temperature is now one fact with its scale, however it is written, and 20°C changed to 20°F still fails. Angles (90 degrees, 360°) are left as plain numbers.
- "1.5k fans" rewritten as "1,500 fans" was failed as a changed number. A number with a decimal point and k after it is now read as thousands. A whole number with k and no currency sign ("a 5k run") is still read as it is.
- "2019-20" rewritten as "2019 to 2020" was failed, because the 20 was read as twenty. A year followed by the next year in two digits (2019-20, 1998–99, 2019/20) is now read as both full years.
- "5 km" changed to "5 mi", or "5 ml" to "5 l", passed, because "mi" and "l" were not known as units. They now are, so the change is pointed at, and "5 mi" still matches "5 miles".
- Dropping "approx.", "c.", "circa", "~", "or so" or "some" in front of a number ("~50 staff" to "50 staff") passed, though a rough number had become an exact one. It now fails like a dropped "about".
- A social handle changed by a letter (@patkusch to @patkush) passed. An @handle is now checked like a name. Email addresses and "@ 5pm" are not taken for handles.
- A citation range written with a long dash, [3–5], against the same range with a hyphen, [3-5], was failed as a changed citation. Any dash between the numbers now means the same.
- A quotation in guillemets («comme ça», »so«) or German quotation marks („so“) was not checked, so changing its words passed. It is now checked like one in English quotation marks, and the same words in different marks still match.
- "Over 50 staff" changed to "under 50 staff", "more than" to "less than", or "at least" to "at most", passed, because each side still had one word of the same kind. These are now pointed at for review, like "rose" turned into "fell".
- "Nobody came" changed to "everybody came", or "nothing changed" to "everything changed", passed. Nobody, nothing and nowhere now count as a "not". "Nothing short of" and "nothing less than" are figures of speech and are not counted.
- "FY2024" rewritten as "fiscal year 2024" was failed as a lost name. "FY" before a four-digit year now just marks the year, so the year itself is checked; FY2024 changed to FY2025 fails.
- "Q3 2024" rewritten as "the third quarter of 2024" was failed as a lost number and a lost name. Q1 to Q4, "the third quarter" and "the 3rd quarter" are now the same quarter of the year, and Q3 changed to Q4 fails. "A quarter of staff" is still a fraction.
- "Mon 3 March" rewritten as "Monday 3 March" was failed as a lost name and an added day. Short day names (Mon, Tue, Thurs, Sat ...) are now days when they sit beside a date or in a list: "Mon 3 March", "on Tue", "Mon to Fri". "Sat on it" and "Sun Microsystems" are left alone.
- "3,5%", as most of Europe writes it, rewritten as "3.5%" was failed. A comma followed by one or two digits and a per cent sign is now read as a decimal point; "1,500%" is still fifteen hundred per cent.
- "$3 bn" with a space, or "$1tn", rewritten as "$3 billion" or "$1 trillion" was failed as a changed number. After a currency sign, k, m, bn and now tn are read with or without a space.

## [0.1.3](https://github.com/patkusch/ownwords/releases/tag/v0.1.3) (2026-12-26)

Twenty fixes: the fact check reads more ways of writing the same fact, catches a few more real changes, and four command options refuse values that made no sense.

- "quirks" printing to the screen left off the last line break, so the next prompt stuck to the end of the text. On a screen it now ends the line; into a pipe or a file the text is still written exactly as it is.
- "quirks --kinds ''" was taken to mean every kind of slip. An empty --kinds is now refused, with the kinds to choose from. Leaving --kinds out still means every kind.
- "quirks --every 0" or a negative number put slips on almost every word. --every now takes a whole number of words, 1 or more.
- "score --fail-over nan" let every file pass, and a negative number failed every file. --fail-over now takes only a number of points, 0 or more.
- "ownwords web --port 99999" stopped with a Python error. A port outside 0 to 65535 is now refused with a plain message.
- "Zero errors" rewritten as "0 errors" was failed as an added number, and "zero" changed to "2" was missed. "Zero" is now the number 0.
- "Minus 5 degrees" rewritten as "-5 degrees" was failed, and dropping the "minus" passed. "Minus" before a number is now a minus sign. "10 minus 3" is still a sum.
- "300 BC" rewritten as "300 BCE", or "AD 410" as "410 CE", was failed as a lost and an added name. BC and BCE now mean the same, and so do AD and CE; 300 BC changed to 300 AD still fails.
- "3 o'clock" rewritten as "3:00" was failed as a changed number and an added time. "O'clock" after a number now makes it a time.
- "3.30pm", as British writing has it, rewritten as "3:30pm" was failed. A dot between hour and minutes is now read as a time when am or pm follows. Without am or pm, 3.30 stays a number, since it may be a price.
- "Room No. 5" rewritten as "room number 5" was failed as a dropped "no". "No." before a number is now read as "number".
- "Only Ana came" rewritten as "Ana came", or a dropped "unless" or "except", passed, though the claim had become wider. It is now pointed at for review (limit-removed). "Not only" is a figure of speech and is not counted.
- "It hardly rained" rewritten as "it rained" passed. Hardly, barely and scarcely now count as a "not", so dropping one fails; swapping one for another is fine.
- "Sales doubled" changed to "sales tripled" passed. Doubled, tripled, quadrupled and twofold to tenfold are now numbers, so the change is caught, and "tripled" still matches "threefold" or "3x". "Double room" and "double-check" are not counts.
- "The twenty-first century" rewritten as "the 21st century" was failed. Ordinals in two words, such as twenty-first and thirty-second, are now read as numbers. "First" and "second" on their own still are not, because "First," opens many sentences and "a second" is also a length of time.
- "Acme Inc." rewritten as "Acme", or "Acme Ltd" as "Acme Limited", was failed as a lost name. Company endings (Inc, Ltd, Limited, LLC, plc, Corp, GmbH) are no longer names of their own; the company name itself is still checked.
- "Two hundred and five people" rewritten as "205 people" was failed, because the words were read as 200 and 5. A number in words with "hundred" in it is now read as one number.
- "USD 40", "40 GBP" or "EUR40" rewritten with a currency sign ($40, £40, €40) was failed as a changed number and a lost name. The codes USD, GBP and EUR next to an amount now mean the same as the sign.
- www.example.com and https://www.example.com were taken as two different links. They now match. A change from http to https is still pointed out.
- "The '90s" and "the 1990s" were taken as two different numbers. They now match, for the '30s to the '90s. The '10s and '20s are left alone, because they could be this century or the last.

## [0.1.2](https://github.com/patkusch/ownwords/releases/tag/v0.1.2) (2026-12-24)

Ten fixes to the commands and the page.

### 2026-12-24, after 0.1.1

- On the page, "another": true was taken as "version 1", because Python counts true as the number 1. Only a whole number asks for another version now.
- "--waive =because" said "--waive:  is not a kind of finding", with a blank where the kind should be. It now says a kind is needed before the =, and both waive messages show the form to use: KIND=reason.
- A folder check said nothing about an original that had no rewrite in the other folder, so a missing rewrite was easy to miss. It now lists them: "Not checked, because the other folder has no rewrite of: two.txt".
- The page answered "Nothing here" when its address had a question mark after it (http://127.0.0.1:8787/?from=bookmark). It now opens.
- On the page, JSON nested thousands of levels deep broke the request off with no answer. It is now refused with "That could not be read."
- On the page, a request with a length of -1 made the server wait for ever. A negative length is now refused at once.
- A file saved with a byte-order mark, as Windows Notepad often does, showed a stray invisible character as a change in the word-by-word view. The mark is now dropped when a file, a folder of files or a words-to-keep file is read.
- Scoring an empty file printed "0.0 points" and "school grade 0.0", as if it were a very plain text. It now says there is no text to score. An empty text was also counted as 1 word.
- An empty rewrite passed, because no fact check had anything to compare. It now fails: "The rewrite is empty".
- A file that does not exist was reported as "[Errno 2] No such file or directory". It is now "nope.txt: there is no such file", and a folder or a file you may not read is named in plain words too.

## [0.1.1](https://github.com/patkusch/ownwords/releases/tag/v0.1.1) (2026-12-24)

Twelve fixes to the fact check.

### 2026-12-24

- "Up 5-10%" rewritten as "up 5% to 10%" was failed, because the 5 had no per cent sign. In a range, the sign now belongs to both ends. "5%-10%" is no longer read as 5% and minus 10%.
- "Half a million users" rewritten as "500,000 users" was failed, because it was read as a half and a million. "Half a million", "half a billion" and so on are now the number they stand for.
- A link whose address only changed case (https://Example.COM/x to https://example.com/x) was failed as a changed link. Capitals in the address part are now ignored; a change of case in the path after it still fails, because it can lead somewhere else.
- "All staff left" changed to "some staff left", or "always" to "sometimes", passed. It is now pointed at for review, as a claim that got smaller.
- "Staff must sign" changed to "staff may sign", or "required" to "optional", passed, though a rule had become a choice. It is now pointed at for review, like "rose" turned into "fell".
- "€3,50", the way most of Europe writes it, rewritten as "€3.50" was failed. After a euro sign, a comma followed by two digits is now read as the decimal point; "€3,500" is still three thousand five hundred.
- "Half (1/2) of staff" rewritten as "half of staff" was failed, because 1/2 was read as the numbers 1 and 2. A fraction in digits, up to tenths, is now one number, the same as it is in words (3/4 is three quarters). 50/50 is still two numbers.
- "Once a week" changed to "twice a week" passed. "Twice" and "thrice" are now 2 and 3, so the change is caught and "two times" still matches. "Once" is left alone, because it often means "when".
- "1 200 staff" with a narrow or non-breaking space between the thousands, as French and some style guides write it, rewritten as "1,200 staff" was failed. Those spaces now group thousands like a comma; an ordinary space still separates two numbers.
- "$40" rewritten as "US$40" was failed, because "US" was taken for an added name. "US$" is now read as a dollar sign.
- "12 pct", as news writing often has it, rewritten as "12%" was failed as a changed number. "Pct" now means per cent.
- "At noon" rewritten as "at 12pm" was failed as an added time. Noon and midday are now 12:00, and midnight is 00:00, so either way of writing them matches; noon changed to midnight fails.

## [0.1.0](https://github.com/patkusch/ownwords/releases/tag/v0.1.0) (2026-12-23)

The first numbered release. Everything below, back to the start, is in it.

### 2026-12-23

- "3pm" rewritten as "15:00" was failed as a lost number, because a time with no minutes was not read as a time. "3pm", "3 p.m." and "15:00" are now all the same time; 3am and 3pm are still different.
- "A dozen eggs" rewritten as "twelve eggs" was failed as an added number. "Dozen" is now 12. "Dozens of" still means many, not a count.
- "2025-03-03" rewritten as "3 March 2025" was failed as a lost date and two added numbers. A date written as year-month-day now reads as the same date in words. Changing its day, month or year still fails.
- A quotation in single quotes, 'like this' or ‘like this’, as British writing often has, was not checked, so changing its words passed. It is now checked like one in double quotes. Apostrophes (don't, the teams' work, the '90s) are not taken for quotation marks.
- "Five dollars" rewritten as "5 dollars" was failed, and "five dollars" changed to "five euros" was not noticed, because dollars, euros and pounds after a number word were not read. They now are, as they already were after digits.
- "Twenty-five people" rewritten as "25 people" was failed, because the words were read as 20 and 5. "Twenty-five" and "forty two" are now read as one number.
- "One hundred people" rewritten as "100 people", or "a million users" as "1,000,000 users", was failed as an added number, because "one hundred" and "a million" were not read as numbers. They now are.
- "£10k" rewritten as "£10,000", or "$2m" as "$2 million", was failed as a changed number. After a currency sign, k, m and bn are now read as thousand, million and billion. Without a sign they are left alone, because 5k may be a run and 2m may be metres.
- Fractions in words were not facts, so "half the staff" rewritten as "a third of the staff" passed. "Half", and "a third", "two thirds", "a quarter" and so on (with a count in front) are now numbers. "Came third" and "fifth try" are left alone.
- A minus sign that went missing, as in "-5 million" rewritten to "5 million", was not noticed, so a loss could become a profit and still pass. A number now keeps its minus sign (`-` or `−`). The hyphen in 10-20 or COVID-19 is not read as one.

### 2026-12-16

- A report, rewrite or log that could not be saved (for example into a folder that does not exist) crashed with a Python error. It now says what could not be saved.
- A file saved in another encoding, such as Latin-1, crashed with a Python error. It now says the file is not UTF-8 text.
- `--html` was silently skipped when `--quiet` or `--json` was also given. The report is now saved either way.
- A misspelt `--waive` kind, such as `number-lsot`, was accepted and then waived nothing, so the check still failed with no hint why. It is now refused, with the closest kind suggested.
- `ownwords check - -` read the piped text as the original and an empty rewrite, and reported that most words were gone. It is now refused.
- When the original was piped in with `-`, the HTML report and the `--diff` view read it a second time and got nothing, so both showed an empty original.

### 2026-12-09

- The turned-round check knows more opposites: higher and lower, faster and slower, larger and smaller, won and lost, approved and rejected. The planted set has them too, and the check sees 25 of 26 planted cases.

### 2026-12-04

- `ownwords check` takes two folders as well as two files. Each rewrite is checked against the original with the same name, with one line per file.
- `ownwords check --diff` shows every word that was cut or added.
- `ownwords check --html report.html` saves the check as one page you can open, send or print. It runs no script and loads nothing from the internet.
- On the page, the text the check points at is marked in the rewrite.
- On the page, Cmd+Enter (Ctrl+Enter) starts a rewrite or a check.
- On the page, "Save as a file" saves the rewrite as plain text.
- The page remembers your settings between visits. It never keeps your text.
- With two folders, `--html` takes a folder and saves one page per file, plus an index page.
- `ownwords check --keep-file words.txt` reads the words to keep from a file, one per line.
- `ownwords check --quiet` prints only PASS, REVIEW or FAIL. For two folders it prints the worst result of any file.
- `ownwords score` takes a folder and scores every text file in it.
- On the page, the check tab has its own words-to-keep box, and "Save the report" saves the one-page report.

### 2026-12-03

- An amount written in another unit with the same value, such as "90 minutes" as "1.5 hours", is now a point to look at, not a failure. A wrong sum still fails.
- A check for a dropped direction word was tried and turned down: 8 points on the skill rewrites, 1 real.
- The skill now says what to do with a bracketed writing note, that labels normal for the document are not a sign, and that the original's formatting stays. These came from the trial assistant's notes, and have not had a trial run.
- The README, FAQ and ship rule carry the repeat trial.
- Ran the trial again on the 8 held-out drafts, with fresh assistants. The skill still changed no fact in any of them. The rewrites made without the skill changed a fact in 7 of 8.
- Found that the "may be new" check mostly flags honest rewording on fresh text, and that this pushed the skill back towards stiff wording. The skill now says to keep an honest rewording and tell the person. A rerun confirmed it does.
- Found that the skill now cuts much less than in November: 95% of words kept against 80%. Not yet judged by a reader.
- The browser page now asks the model the same way: cut a sentence that adds something, keep one that says the same thing in other words. It no longer prefers the version closest to the draft.
- "Did not reduce" is no longer read as a claim that something went down.
- The trial report now picks up repeat runs on its own.

### 2026-12-02

- The check now notices a changed unit, such as "12 weeks" rewritten as "12 months". It sees 9 of 10 planted cases, up from 1.
- The turned-round check now also knows "better" and "worse", and "more" and "fewer". It sees 24 of 25 planted cases.
- The page can open a plain text file, so you do not have to paste.
- The check now notices a quotation given to another person who is already named. It sees 14 of 14 planted cases, up from 7.
- The check now notices a claim turned round, such as "rose" rewritten as "fell". It sees 12 of 16 planted cases, up from none.
- When a fact may be in the wrong place, the headline now says so. Before, it said "No fact changed", which was true and misleading.
- The page was opened in a real browser and checked: the new points show, the word count matches the checker's, and there are no errors.
- The skill tells the assistant what to do about both new points. This wording has not had a trial run on the held-out drafts.

### 2026-12-01

- The check now notices a date that lost its year or day to another date. "3 March 2025 to June 2025" rewritten as "March 3 to June 2025" is pointed at.
- The check now notices two numbers that changed places. It sees 30 of 30 planted swaps, up from 11.
- The check now notices two names that changed places. It sees 24 of 31 planted swaps, up from 1.
- Number swaps where one number appears more than once are now seen too. All 30 planted swaps are noticed.
- On the page, a reshaped date or a swap is sent back to the model to put right before you see the rewrite.
- All of these are marked "review", not "fail". None raised a false alarm on the 96 saved rewrites, which had been seen while building them.
- The skill now tells the assistant what to do when the check reports either one. This wording has not been through a trial run with the held-out drafts yet.
- A check for sentences removed from the original was tried and turned down. It pointed at 112 sentences in 80 good rewrites.

### 2026-11-30

- Added a page listing what is not done yet, and an index for the docs folder.
- The tucked-in opinion from a live rewrite is now a saved case that must stay noticed.
- CI now installs the package and checks the page comes with it.
- The page no longer answers the browser's request for an icon with an error.
- Added a guide to the browser page, and an example of a rewrite that slips in an opinion.
- The results page now says a reshaped date can slip through: "3 March 2025 to June 2025" became "March 3 to June 2025" and passed.
- The word count on the page now matches the checker's.
- A test now checks that every link between the pages leads somewhere.
- The check now also looks inside longer sentences. A part between commas that is mostly new words is pointed at, so a new claim tucked in front of a true one is noticed.
- The page lets you pick a voice: keep your own, casual, professional, academic, or as simple as possible.
- The page lets you say how much to change: a little, a fair amount, or a lot.
- You can name words to keep exactly. If one goes missing the rewrite fails and is sent back. `ownwords check --keep "front light"` does the same on the command line.
- You can paste a sample of your own writing, and the rewrite copies its habits.
- "Show what changed" marks every word that was cut or added. "Another version" asks for a different rewrite.
- The before-and-after table and `ownwords score` now show the school grade needed to read the text.
- These came from looking at what QuillBot, Grammarly and the open humanizer skills offer. A detector score was left out on purpose.
- Small mistakes now come in four kinds you can pick from: spelling, grammar, punctuation and spacing. Grammar and most of the punctuation and spacing mistakes are new.
- `ownwords quirks --kinds grammar,spacing` adds only the kinds you name.
- The browser page has a tick box for each kind, and a choice of a few, some or a lot. All are off unless you tick one.
- Each mistake is tried against the lock before it is kept, so one that would touch a fact or a claim is skipped.

### 2026-11-29

- The check now points at sentences in a rewrite that use words the original did not. It notices 27 of 32 planted empty sentences, up from none.
- The browser page asks the model to cut any sentence it added.
- The README is shorter. The measurements moved to `docs/RESULTS.md`.
- Added a page for your browser: `ownwords web`. Paste text, get a rewrite, and see the check beside it. The text stays on your computer.
- The page can also check a rewrite you already have, with no model needed.

### 2026-11-27

- Added pages for common questions, what the lock checks, and the words the project uses.
- The README now explains the result codes.
- Added a plain-words step to the skill: everyday words, verbs in place of nouns, one idea per sentence.
- `ownwords score` now also says how plain a text is.
- `ownwords check` now says whether a rewrite came out plainer or heavier.
- Small slips (typos, dropped commas) are now added only when the person asks. A blind reader preferred clean rewrites 10 to 1.
- Tested plain words and human habits apart. Both kept the facts. The reader test could not judge either, because it favours shorter text.

### 2026-11-26

- First version: the skill, the fact lock, the claim lock, and the dated list of signs.
- Planted-error bench, with a gate in CI so the checker cannot get worse unnoticed.
- Two-way trial: rewrites with the skill against rewrites without it.
- Blind reader test, with a local model as the reader and a sheet for a person.
- `ownwords quirks` adds small slips and never touches a fact.
- `ownwords kept` records what a person changed in a rewrite.
