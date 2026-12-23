---
title: "A blind decipherment challenge at the size of Linear A: preregistration"
author: "Gabriele Goi (independent researcher, Milan), ORCID 0009-0001-7814-3752"
date: "23 December 2026. Protocol, frozen code and announced random draw. The test has not been run."
---

## The announced draw

The 50 test packets do not exist yet. Their seeds come from a public random number that will be drawn after this deposit:

- source: drand, network "quicknet" (League of Entropy);
- **round 35217412, drawn on 28 December 2026 at 11:00:00 UTC** (12:00 in Italy).

The full chain identifier and the hash of the frozen files are in `annuncio.json` and in the last section. The seed of packet k is SHA-256("sfida-scala|v3.4|" + the 32 random bytes + k in two bytes). Running the test again gives the same packets and the same answers, so there is no result to choose from. This is the only announcement for this test. The result will be published whatever it is.

## Question

Can corpus-internal evidence identify the language family of an unknown script at the size of Linear A? Here the true answer is known. Each of 50 packets holds an artificial administrative archive of about the size of the Linear A corpus, without a bilingual. Its language is drawn at random: invented with probability 1/4; otherwise one of 9 families with equal probability, then one of the languages of that family (38 languages in all, from NorthEuraLex). The language is deformed by 3 to 7 regular sound changes, 0 to 30% of the signs are reassigned, and it is written with the defective spelling of a Linear B-type syllabary. A frozen decipherer then states the probability that the language is invented, the family, the language, the meaning of 10 words and the class of 10 others (personal name, place name, common word).

## Measures

Intervals are 90% bootstrap intervals over packets (10,000 resamples, seed 123), written [lo; hi].

- **Family.** Gain = mean over packets of ln max(p(true family), 0.01), minus the same quantity for the prior (0.25 for "invented", 0.75/9 for each family). It is also computed on natural-language packets alone, conditional on "natural".
- **Natural or invented.** D = Brier score of P(invented) minus the Brier score of the constant answer 0.25.
- **Word classes.** Share correct (chance 1/3).
- **Meanings.** 1 point for the exact concept, 0.5 for the right semantic field; minus M0, the score of always answering the most frequent field.
- **Identity test.** Match of word forms against 94 lexicons, Bonferroni threshold 0.01/94. Reported: share of packets where a lexicon passes, and share of wrong families among them.

## Decision rules (fixed on 17 December 2026)

| Rule | Outcome | Condition |
|:---------------------|:-------------------|:--------------------------------------|
| Family | harmful | hi(gain) <= -0.5 |
| | positive | lo(gain) >= 0.5 and lo(gain, natural only) >= 0.5 |
| | artificial only | lo(gain) >= 0.5 and hi(gain, natural only) < 0.5 |
| | negative | hi(gain) < 0.5 |
| Natural or invented | positive | hi(D) <= -0.05 |
| | harmful | lo(D) >= 0.05 |
| | negative | lo(D) > -0.05 and hi(D) < 0.05 |
| Word classes | positive | lo >= 0.45 |
| | weak | 1/3 < lo < 0.45 |
| | negative | lo <= 1/3 |
| Meanings | positive | lo >= 0.10 |
| | negative | hi < 0.10 |
| Exact meanings from other clues | at most 3%: yes | hi <= 3% |
| | at most 3%: no | lo > 3% |
| Identity test | false affiliations | lo(share of wrong families) > 0.2 |
| | acceptable | hi(share of wrong families) <= 0.2 |

Rules are read from top to bottom. Every other case is "undetermined". "Exact meanings from other clues" counts, among all words asked, the exact concepts that do not come from totals, deficits or logograms. The identity rule applies only if at least 5 packets pass; a pass in an invented-language packet counts as a wrong family.

## Predictions (written on 17 December 2026, before any test)

| Rule | Prediction |
|:---------------------|:----------------------------------------------------------|
| Family | negative 0.80, undetermined 0.15, positive 0.05 |
| Natural or invented | negative 0.70, undetermined 0.25 |
| Word classes | positive 0.85 |
| Meanings | positive 0.50, undetermined 0.40, negative 0.10 |
| Exact meanings from other clues | at most 3%: yes, 0.40 |
| Identity test | acceptable 0.60, fewer than 5 passes 0.20, false affiliations 0.20 |

## What had been seen before this deposit

The decipherer was tuned on 20 development packets with known keys. During the external review of the code, 80 development packets (the same 20 and 60 new ones) were scored. On those 80 the outcomes were: family negative (gain 0.23 nats [0.12; 0.34]), natural or invented negative, word classes positive, meanings positive, exact meanings at most 3%: no, identity test acceptable. Neither the rules nor the predictions were changed afterwards. No development packet enters the test.

## Declared limits

- **Upper bound.** The decipherer knows the spelling rules, and its lexicons contain the true language and its names. None of this holds for Minoan. A negative result therefore holds all the more for Linear A; a positive one would not transfer.
- **Vowel measure.** One of the clues for "invented" divides the entropy of all five vowels by the logarithm of the number of vowels above 3%, so it can exceed 1. On the 80 development packets the corrected formula changed no outcome. The test will be reported with both; the rules use the frozen one.
- **Extra lexicons.** A lexicon of a language outside the 38 (for example Kazakh) moves the family but not the language.
- **Long words.** Words of more than 8 syllables use the match rate of 8-syllable words (none occurred in the 80 development packets).
- **Small groups.** Six of the nine families have a single language; figures per family have no intervals.
- **Environment.** Planned run: Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1, PYTHONHASHSEED=0. Actual versions are recorded with the result; any difference will be stated.
- **Authorship.** Code, protocol and text were written with an AI system (Claude, Anthropic) under the author's direction. The code was reviewed by two other AI systems (ChatGPT and Perplexity). The review found a way to rerun an earlier version unseen, which is why the seeds now come from a public draw. This is not a peer review.

## If the program stops

If the frozen code stops before writing any output, the error is published and one further round is announced. 300 packets built as a check gave no failure.

## How to verify

1. Download the files of this record and compute their SHA-256 yourself, outside the program.
2. Check that this record was created before the time of the draw.
3. Fetch the draw and check its signature: `python estrazione.py --scarica annuncio.json estrazione.json`
4. Run the test: `python generatore_v3.py --prova annuncio.json --estrazione estrazione.json --uscita prova --cache cache` (with PYTHONHASHSEED=0)
5. Score it: `python correggi.py --prova prova results.json cache`

Drand chain:

    52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971

SHA-256 of the frozen files and of the announcement:

    generatore_v3.py
    3fbc9176c1a8b7c7d9b646977755183935bde2b189cbd60c74bbc6609f035fa5
    decifra.py
    a830445db523d650d5eba92f7423aba62c9bca5820323b8119d1a3877bdf8117
    correggi.py
    76566f479fbf318d80a6cbc38d49fb8a76bd7f1b54a3cea783d0bd3211e5c1e8
    estrazione.py
    b1286ec225e0b33016b440413e9a90e138ec78734896cc2e44859e1c90a49eaf
    congelamento.json
    2652daad7be11244f50089d0a30770fc86185eddbd66ffeed9dcf129a17fa784
    annuncio.json
    dfe76223bbd633fac5fc1a50e45e1e9c97099f01a474d52bc96e33203c4703df
    

Code repository: <https://github.com/Gabbarte/linear-a-decipherment-simulator> (folder `sfida_scala`).
