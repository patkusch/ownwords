# Changes that were tried and not shipped

Newest first. Each entry says what was tried, the numbers, and which part of the [ship rule](SHIP-RULE.md) it failed.

| Date | What was tried | Result | Failed on |
|---|---|---|---|
| 2026-12-01 | Pointing at a sentence of the original that is missing from the rewrite | On the 80 saved rewrites made with the skill it pointed at 112 sentences in 51 texts. The skill cuts sentences that say nothing on purpose, so nearly all of these are the skill doing its job. | Too many false alarms. A removed sentence that held no number or name is still missed about half the time (13 of 26 caught). |
| 2026-11-27 | Not rejected, not proven: the plain-words step and the human habits | Tested together and apart. Facts held every time (13 or 14 of 16 outright). Heavy phrases fell to 1.2 per 1,000 words with plain words. A blind model reader preferred the first skill version each time (6 or 7 wins to 0). The first version is much shorter, and the shorter text won 24 of 26 decided pairs. | Open. The reader test is confounded by length, so it neither supports nor rejects either addition. Both stay because facts held. |
| 2026-11-26 | Adding small spelling and punctuation slips to every rewrite by default | A blind model reader preferred the clean rewrite in 10 of 16 pairs and the slips version in 1, with 5 ties. Against the machine draft the slips version drew 4 to 4. Facts were not harmed: 13 of 16 passed the lock outright. | Readers preferred the clean version. Kept as an option the person must ask for. |
| 2026-11-26 | Scoring lists of three ("X, Y and Z") as a sign | Not built. A plain pattern for it matches ordinary human sentences, and no study measures it. | Rule 5: no measured source, and rule 3 at risk |
