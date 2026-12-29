# Result of the blind challenge (F16), run on 29 December 2026

Preregistration: [10.5281/zenodo.25568727](https://doi.org/10.5281/zenodo.25568727), 23 December 2026 (`PROTOCOL.md`, left here as deposited). Draw: drand quicknet, round 35217412, 28 December 2026, 11:00:00 UTC, number `2ebfb8392b6e4c64f828f4456ec6871fe36cc3e58758d0bd03b9ff48725075e1`. One announcement, one run of the frozen code, no error. 50 packets: 33 natural languages, 17 invented.

**In short.** At the size of Linear A, and without a bilingual, the tools recognised the language in 5 of 33 natural-language archives and said nothing about the family of the other 28. The gain over the prior is well below the threshold fixed in advance. Word classes and semantic fields do better than chance.

## Outcomes of the rules

Square brackets: 90% bootstrap intervals over packets.

| Rule | Measure | Result | Outcome | Prediction of 17 December |
|---|---|---|---|---|
| Family | log-score gain over the prior | +0.21 nats [0.09; 0.33]; natural only +0.19 [0.07; 0.32] | **negative** | negative 0.80 |
| Natural or invented | Brier score minus that of the prior | -0.035 [-0.069; -0.003] | **undetermined** | negative 0.70, undetermined 0.25 |
| Word classes | share correct (chance 1/3) | 57.2% [53.0; 61.2] | **positive** | positive 0.85 |
| Meanings | points above the best constant field (0.218 against 0.086) | 0.132 [0.106; 0.152] | **positive** | positive 0.50 |
| Exact meanings from other clues | share of the words asked | 4.6% [3.2; 6.0] | **at most 3%: no** | "at most 3%: yes" 0.40 |
| Identity test | wrong families among the passes | 0 of 5 [0; 0]; passes in 5 of 50 packets | **acceptable** | acceptable 0.60; pass rate 10-20% |

The outcome judged most likely came out for every rule except natural or invented.

Sentence fixed in advance for a negative family rule, with the numbers filled in:

> At the size of Linear A, corpus-internal evidence did not point to the language family of randomly drawn languages, deformed by three to seven sound changes and up to 30% reassigned signs: over 50 blind corpora the mean log score on the family beat the prior by 0.21 nats [0.09; 0.33] (threshold 0.5), although the comparison lexicons contained the true language and its personal names.

## Second calculation, declared in the protocol: the vowel measure

With the corrected formula P(invented) changes in 3 packets (P013, P024, P036). Family gain +0.19 [0.07; 0.31]; natural or invented -0.024 [-0.057; 0.006]. All six outcomes stay the same. (`vocali_rinormalizzate.py`, `results/test_N50_vowels.json`)

## Reading the numbers

Written after the test. No rule depends on this section.

- **On natural languages the family gain comes from the identity test alone.** The decipherer moves the family only when a lexicon passes that test (function `posteriori` in `decifra.py`); otherwise it repeats the prior. One pass is worth 1.24 nats, so a gain of 0.5 on natural languages needed a pass in about 40% of the archives. There were 5 in 33 (15%). The overall figure also counts the invented languages, where a higher P(invented) brings +0.35 nats on average.
- **All five passes named the right language:** Korean, Tamil (twice), Estonian, Japanese. Four of the five came from the lists of names, one (Korean) from the vocabulary. No invented language passed.
- **Zero errors in five is weak evidence.** The bootstrap interval is [0; 0] only because there was no error to resample. An exact one-sided 95% limit for the share of wrong families is 45%. The rule applied with the minimum number of passes.
- **Natural or invented: a faint signal.** The area under the ROC curve is 0.72 [0.60; 0.84], or 0.67 [0.54; 0.80] with the corrected vowel measure. The size is not settled by 50 packets.
- **Word classes work for people, not for places.** Personal names 158 of 172 right (92%), common words 99 of 152 (65%), place names 29 of 176 (16%, below chance): 131 place names were taken for personal names.
- **Exact meanings are few and of two kinds.** 63 of 500: 40 from totals, deficits and logograms; the other 23 are only two concepts, "son" (13 of 17 answers, from the pattern name-X-name) and "worker" (10 of 326 answers: it is the default).
- 17 invented languages were drawn where 12.5 were expected (probability of 17 or more: 0.10).

## What it says about Linear A

The test is an upper bound: the decipherer knew the spelling rules, and its lexicons contained the true language and its names. For Minoan neither holds. The negative result on the family therefore applies all the more to Linear A. The positive results on word classes and semantic fields do not transfer as numbers.

## Checks

- Environment equal to the planned one: Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1, PYTHONHASHSEED=0 (zlib version in `prova/impegni.json`).
- Before the test the development set was run again: same zip, deliveries identical byte for byte to the published ones.
- `correggi.py --prova` rebuilt the zip, the keys and the deliveries from the draw and found them identical byte for byte.
- `riscontro.py`, written from `PROTOCOL.md` without using `correggi.py`, gives the same six measures. The outcomes of the first five rules do not change with 300 other bootstrap seeds, nor when any single packet is left out.
- Shuffled control (each answer scored against another packet's key, 20,000 times): mean family gain -0.04, never above 0.17 (observed 0.21).

## Other limits

Six of the nine families have a single language, so family and language coincide there. Code, protocol and this page were written with an AI system (Claude, Anthropic) under the author's direction. This is not a peer review.

## Files

| File | Content |
|---|---|
| `prova/` | the test as the frozen code wrote it: announcement, draw, public zip, deliveries, commitments, keys |
| `results/test_N50_scores.json` | scores by packet, aggregates and rules (`correggi.py --prova`) |
| `results/test_N50_vowels.json` | second calculation with the corrected vowel measure |
| `results/test_N50_crosscheck.json` | independent recalculation and the figures of "Reading the numbers" |

The keys quote words from NorthEuraLex (Dellert et al. 2020, CC BY 4.0), personal names from Faker (MIT) and popular-names-by-country-dataset (CC0), and place names from countries-states-cities-database (ODbL 1.0), at the commits listed in `README.md`.

To check the test: `PYTHONHASHSEED=0 python correggi.py --prova prova out.json cache` (about 3 minutes, 140 MB of sources to download, same Python, NumPy, SciPy and zlib versions).
