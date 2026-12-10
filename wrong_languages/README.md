# Does Greek separate from wrong languages at the size of Linear A?

Check of the limit stated in section 10 of the preprint, version 2 ("Invented lists, not wrong languages"):
Goi, G. (2026). *What would it take to decipher Linear A? A simulation on Linear B*, version 2.
Preprint, Zenodo, https://doi.org/10.5281/zenodo.25041758

Run on 10 December 2026. The protocol and the decision rule were written down before any sample was
computed. These are the scripts as they were run; comments and printed labels are in Italian.

## Question and protocol
The power reported in section 5 (Linear B samples cut to the size of Linear A, matched against LGPN
personal names: 72% with words of 3+ syllables, 78% with 4+, at p < 0.01 against invented lists) only
shows that Greek separates from invented word lists. Does it also separate from real wrong languages?

- Same pipeline as experiment 88 (`src/dose_lgpn.py`): Linear B documents sampled up to f × 1,099
  word tokens; distinct syllable keys of 3+ and 4+ syllables; expected matches from a first-order
  Markov model trained on the whole of Linear B (30,000 fakes per length, the same fakes for every
  lexicon); exact Poisson-binomial p-value.
- Right lexicon: LGPN (five volumes, full names).
- 24 wrong lexicons, in the same Linear-B-style syllable keys: Zgusta's indigenous names of Asia Minor;
  Akkadian and Sumerian personal, place and divine names (CDLI determinatives); Sanskrit
  (Monier-Williams), Akkadian and Sumerian word forms (CDLI); 14 NorthEuraLex languages, one per
  family (Italian, Finnish, Kazakh, Dargwa, Malayalam, Buryat, Evenki, Kalaallisut, Chukchi, Abkhaz,
  Japanese, Georgian, Basque, Standard Arabic; Modern Greek excluded).
- Doses 1×, 2×, 4×; 100 samples per dose (seed `Random(10 + 1000 × dose)`).
- Measures: (a) share of samples where Greek passes at p < 0.01 and no wrong lexicon passes;
  (b) false-positive rate of each wrong lexicon; (c) Greek's lead in z over the best wrong lexicon
  (for comparison with Howe, *linear-a-b*, F-036).
- Decision rule at 1×: the published estimate stands if (a) stays within 10 points of the published
  value (≥ 62% with 3+, ≥ 68% with 4+) and every wrong lexicon has false positives below 5%.

## Results (`f10_risultati.json`)

| Dose | Syllables | Greek alone | (a) Greek and no wrong language | Worst false-positive rate | Lead in z, median | Lead ≥ 2 |
|---|---|---|---|---|---|---|
| 1× | 3+ | 0.73 | **0.70** | 3% (Italian) | 1.28 | 17% |
| 1× | 4+ | 0.71 | **0.71** | 0% | 1.90 | 48% |
| 2× | 3+ | 0.97 | 0.90 | 4% (Italian) | 2.08 | 54% |
| 2× | 4+ | 0.94 | 0.94 | 0% | 3.38 | 75% |
| 4× | 3+ | 1.00 | 0.97 | 3% (Italian) | 3.21 | 89% |
| 4× | 4+ | 1.00 | 1.00 | 0% | 4.32 | 95% |

**The estimate of version 2 stands.** At the size of Linear A, Greek passes and no wrong language
passes in 70-71% of samples. The margin in z is narrow at 1× (partly an effect of taking the maximum
over 24 lexicons). Against Finnish and Sumerian alone, Howe's two wrong languages, Greek leads by
2 or more in 81-87% of samples at 1× (exploratory, `f10_extra.py`). The best wrong lexicons, Italian
and Zgusta, partly contain Greek: about half or more of their matches with Linear B are also LGPN names.

## How to run
1. `f10_targets.py` (about 2 minutes): builds the lexicons and the match probabilities.
2. `f10_run.py 1`, `f10_run.py 2`, `f10_run.py 4` (10-40 s each): samples and tests.
3. `f10_an.py`: measures and decision rule. `f10_extra.py`: exploratory checks.

Data: sparse clones (only `*.js`) of https://github.com/mwenge/linearb.xyz (commit 84e0b00) and
https://github.com/mwenge/lineara.xyz (commit 9c81beb). Modules `sim_core.py`, `corpora.py` and
`conv.py` from `src/`. The scripts use the absolute paths of the working session (`/home/claude/...`).

**Not included:** the LGPN keys and the OCR of Zgusta (both from printed volumes under copyright),
and the wrong-language key sets (`targets.pkl`, `names.pkl`), which were built from NorthEuraLex,
CDLI and Monier-Williams by the scripts of the language survey (points 73-76 of the working notes,
not yet in this repository). Only aggregated results are published.

The Knossos ivory sceptre (KN Zg 57-58) is excluded from the Linear A word count (it contributes no
counted word); its text is never read.
