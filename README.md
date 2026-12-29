# What would it take to decipher Linear A?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24891273.svg)](https://doi.org/10.5281/zenodo.24891273)

*A decipherment simulator built on Linear B (Mycenaean Greek), with a syllabic substitution decipherer.*

The simulator treats Linear B as if it were still undeciphered, cuts it down to the size of the Linear A corpus, and measures when standard methods can still "see" the Greek language behind it. It answers questions like: *if new tablets were found tomorrow, how close would we get? How much more text, of what kind, or how large a bilingual would be needed?*

Author: **Gabriele Goi** (independent researcher). The code and analyses were developed with the help of Claude (Anthropic), an AI assistant. Status: working paper. The numbers are preliminary and come from few replicates.

**Paper:** Goi, G. (2026). *What would it take to decipher Linear A? A simulation on Linear B*. Preprint, Zenodo. Version 3 (14 December 2026): https://doi.org/10.5281/zenodo.25192954 (version 2: https://doi.org/10.5281/zenodo.25041758; version 1: https://doi.org/10.5281/zenodo.24895701)

**Companion note:** Goi, G. (2026). *How rarely does Linear A name places? A quantitative comparison with Linear B archives*. Preprint, Zenodo. Version 2, https://doi.org/10.5281/zenodo.25055744 (version 1: 10.5281/zenodo.25024937; code in `toponyms/`)

## Main results (December 2026)

| # | Question | Result |
|---|---|---|
| 88 | Can a Linear-A-sized corpus of Greek be matched against Greek personal names (LGPN)? | Yes: 72-78% of the time at p < 0.01. Real Linear A, through the same pipeline, gives 27 matches against 28.5 expected by chance (p = 0.64). |
| 89 | And if the language is only *related* to the target? | 10% of syllables changed: about 2× the current text is needed. 20%: about 4×. 30% or more: even 8× the text does not help. |
| 90 | Which kind of document is worth most? | At equal word counts, varied inventories and texts reach a power of 0.87-0.98; repetitive livestock and commodity series only 0.12-0.13. Most of Linear A is of the second kind. |
| 91 | Can a decipherer recover a distant relative? | Not without a bilingual, whatever the amount of text. With 10 known word pairs it recovers 22-49% of the changed words; with 50 pairs, 50-73%. |
| 92 | Can a decipherer tell that it has succeeded? | No. Once decoded, invented word lists land in the Greek lexicon as often as real ones (25-35%). Real Linear A gives 24.8%, invented lists 20-30%. Reducing the lexicon to 10% or 2% of its size does not fix this. |
| 93 | What does work as a check? | Holding out part of the bilingual. With 20 pairs (5 held out), 1.5-3.2 of the 5 are recovered. With 50 pairs (10 held out), 2.8-7 of the 10. Chance gives roughly 0. |

**In short:** with Linear A's corpus, lexical tests only detect a language that is almost identical to the target. For a distant relative the limiting factor is the external anchor, not the amount of text. About 20-50 bilingual word pairs are needed, and a few of them must be kept aside to verify the result. Any claimed decipherment of Linear A that rests on a high share of "dictionary words" should be checked against invented word lists of the same shape.

## Repository layout

```
src/        code (Python 3, numpy only)
toponyms/   code of the companion note on place names, versions 1 and 2 (same scripts as deposited on Zenodo)
internal_routes/  working scripts of section 8 of version 2 (five routes from inside the corpus)
wrong_languages/  check of the section-10 limit: Greek against 24 wrong-language lexicons (10 Dec 2026)
dose_distance_wrong/  dose-distance curve against the 24 wrong lexicons, structured sound changes, bilingual of names (13 Dec 2026)
meaning_bilingual/  bilingual of meanings: how many glossed words identify a relative in Linear B spelling (NorthEuraLex, 13 Dec 2026)
eteocretan/  Eteocretan against Linear A in Linear B spelling: words with certain division, syllable distribution, Greek control (16 Dec 2026)
unicity/  Shannon's unicity distance for Linear A: redundancy in Linear B spelling, key scenarios, comparison with the measured curves (17 Dec 2026)
sfida_scala/  blind decipherment challenge at scale: generator v3, frozen decipherer and scorer, protocol for N = 50 random deformed languages (v3.4, seeds from a pre-announced public random beacon); test run on 29 Dec 2026, result in sfida_scala/RESULTS.md
results/    aggregated results (JSON) of the experiments above
data/       (not included) corpora and lexica, downloaded as described below
```

Main modules:
- `corpora.py`: loads Linear A and Linear B
- `sim_core.py`: syllable keys, Markov null model, exact Poisson-binomial p-values, corpus sampler
- `subdec.py`: **the decipherer**, a hard-EM syllabic substitution model in the Knight/Snyder tradition
- `roles_lb.py`: positional role rule (personal name vs entity)

The experiment scripts are named after the points above: `dose_lgpn.py` (88), `dose_dist.py` (89), `dose_roles_tipi.py` (90), `grid_sed.py` (91), `succ.py` (92) and `cv_dens.py` (93). Comments in the code are in Italian.

## Data and how to reproduce

Set `LA_DATA` to a data folder (default `./data`) and fill it as follows:

```bash
export LA_DATA=$PWD/data
git clone --depth 1 https://github.com/mwenge/lineara.xyz $LA_DATA/lineara.xyz          # Linear A (public domain)
git clone --depth 1 https://github.com/mwenge/linearb.xyz $LA_DATA/ext/linearb.xyz      # Linear B
git clone --depth 1 --filter=blob:none --sparse https://github.com/PerseusDL/lexica $LA_DATA/lex/lexica
git -C $LA_DATA/lex/lexica sparse-checkout set CTS_XML_TEI/perseus/pdllex/grc/lsj        # LSJ, CC BY-SA 4.0
python3 src/build_la_corpus.py   # -> data/la/corpus.json
python3 src/lsj_keys.py          # -> src/lsj_keys.pkl
python3 src/dose_sed.py          # quick test of the decipherer (~2 s)
```

**What is not included:** experiments 88-90 match against personal names from the *Lexicon of Greek Personal Names* (LGPN). They used syllable keys extracted from scans of the printed volumes. Those volumes are under copyright, so neither the scans nor the keys are published here; only the aggregated results are. To reproduce those experiments, build an equivalent list of names, for example from the LGPN online database, and save it as `src/lgpn_keys.pkl` in the format written by `lgpn_targets.py`. The decipherer (91-93) runs without LGPN, using LSJ only; its results then change slightly.

## Limits (read before citing)
- **Complete words only (13 December 2026).** `src/corpora.py` (`load_la(complete=True)`, `load_lb(complete=True)`, or `LA_COMPLETE_ONLY=1`) and `internal_routes/load_f2.py` (`docs(complete=True)`) can drop words broken by damage; lineara.xyz keeps the break mark only in its Unicode layer, so `src/build_la_corpus.py` now stores that layer too. The default is off and reproduces the published counts (Linear A 1,099 tokens, Linear B 12,829); complete words only: 737 and 8,985.
- Experiment 88 was checked against 24 wrong-language lexicons on 10 December 2026 (`wrong_languages/`): at the size of Linear A, Greek passes and no wrong language passes in 70-71% of samples, false positives 0-3%. The margin in z is narrow at 1×. On 13 December 2026 the check was extended along the dose-distance curve (`dose_distance_wrong/`): with an empirical threshold from the best wrong lexicon the curve stays close to the raw one for random sound changes; structured changes lower it at every dose. Runs before that date did not fix Python's string hashing and are not reproducible byte for byte (cells move by up to about 0.1).
- Section 10 limit "Perfect bilinguals" was quantified on 13 December 2026 (`meaning_bilingual/`): with meanings, about 10 glossed words in Linear B spelling put a close relative first among 106 candidate languages (about 20 for significance); a relative in another branch needs 50-100; administrative vocabulary also makes contact languages significant, so the rank of the relative, not the threshold, is what holds.
- Eteocretan was compared with Linear A on 16 December 2026 (`eteocretan/`): no resemblance beyond chance, but at this corpus size even Homeric Greek against Linear B is detected in only 10-26% of samples, so the result says nothing about kinship. The substring version of the test was done first by D. Bourdeau (2026).
- Shannon's unicity distance was computed on 17 December 2026 (`unicity/`), after Barber (1974, pp. 203-208), who first applied it to a syllabic script: with measured redundancy (0.7-1.6 bits per sign) the sign-value keys need 250-1,050 signs and the corpus has 2,800 in complete words; a language without relatives, with the lexicon as part of the key, needs 5,400-12,300 (2-4 times the corpus). The measured power curves sit about a hundred times above the theoretical bound: the tests, not the information in the text, set the limit.
- The tools that work from inside the corpus were put to a preregistered blind test on 29 December 2026 (`sfida_scala/`, preregistration https://doi.org/10.5281/zenodo.25568727): 50 synthetic archives of Linear A size, in deformed natural or invented languages, without a bilingual. The language was recognised in 5 of 33 natural-language archives (no wrong family); the gain on the family over the prior, 0.21 nats [0.09; 0.33], stays below the threshold of 0.5 fixed in advance. This is an upper bound for Linear A, because the lexicons contained the true language.
- Simulated sound changes are regular and either uniform (each syllable changed with probability μ) or structured (whole consonant or vowel classes). Real languages change in more complex ways.
- The simulated bilingual pairs words with the *correct* related language (Greek). A real Minoan bilingual would give meanings, and the related language would still have to be found.
- Each cell has only 3-4 replicates, so individual figures vary by about ±0.1.
- The decipherer does not handle inserted or deleted syllables.

## Licences
- Code: MIT (see `LICENSE`).
- Aggregated results in `results/`: CC BY 4.0.
- The keys of the blind test (`sfida_scala/prova/chiavi/`) quote short excerpts from their sources: words from NorthEuraLex (Dellert et al. 2020, via lexibank/northeuralex, CC BY 4.0), personal names from Faker (MIT) and popular-names-by-country-dataset (CC0), place names from countries-states-cities-database (ODbL 1.0). They keep those licences.
- The other data sources keep their own licences and none is redistributed here: lineara.xyz (public-domain dedication by its author), linearb.xyz (no explicit licence found), Perseus LSJ (CC BY-SA 4.0), LGPN (© LGPN, Oxford).

## How to cite
Paper: Goi, G. (2026). *What would it take to decipher Linear A? A simulation on Linear B*. Preprint, version 3. Zenodo. https://doi.org/10.5281/zenodo.25192954

Software: Goi, G. (2026). *What would it take to decipher Linear A? A decipherment simulator on Linear B* (software). Zenodo. https://doi.org/10.5281/zenodo.24891273

Companion note on place names: Goi, G. (2026). *How rarely does Linear A name places? A quantitative comparison with Linear B archives*. Preprint, version 2. Zenodo. https://doi.org/10.5281/zenodo.25055744

The software DOI always points to the latest version; version 0.1.0 is https://doi.org/10.5281/zenodo.24891274. See also `CITATION.cff`.
