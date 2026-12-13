# meaning_bilingual — how many glossed words identify a relative? (F12, point 121)

Question: without meanings, form-only comparison (Linear B spelling, length-matched Markov null) sees only near-identical languages
(Latin → Italian p = 0.002, Latin → Spanish p = 0.82). A bilingual gives meanings. How many glossed words are needed to recognise
a relative when the "lost" language is written in Linear B spelling?

Protocol and decision rules were fixed and saved before any number (project document `f12-bilingue-significati.md`).

## Data
NorthEuraLex 0.9, CLDF from lexibank (`github.com/lexibank/northeuralex`, folder `cldf/`, commit e9a8119f, 2024-08-08), CC BY 4.0,
Dellert et al. 2020, *Language Resources and Evaluation*, doi:10.1007/s10579-019-09480-6. **Raw NorthEuraLex data are not included here.**
First form per language and concept; every form (lost language and candidates) is passed through `src/conv.py` `key(..., ipa=True)`
(Linear B spelling: clusters reduced, final consonants dropped).

## Method
- Lost languages: Latin, Finnish, Turkish, Modern Hebrew, plus two isolates (Basque, Ket) as "no relative" controls; each is removed
  from the panel, leaving 106 candidates. Close relatives = same branch (NorthEuraLex/Glottolog subfamily), distant = same family.
- Main measure: Consonant Class Matching (Turchin, Peiros & Gell-Mann 2010) on the Linear B key: first two consonant classes
  (D merged with T), vowel-initial = "#". Null: permutation of meanings (Kessler 2001), 9,999 permutations (C code in `ned.c`),
  because the Poisson approximation failed the pre-set validation rule (mostly through the permutation floor; the Poisson was the more conservative one).
- Secondary: normalised edit distance on keys, permutation mean/variance (Hoeffding), normal approximation.
- Threshold 0.05/106. Grid k = 10, 20, 50, 100, 200 glossed concepts; pool (a) all 1,016 concepts, pool (b) 143 "Linear A-like"
  concepts (goods, foods, animals, plants, vessels, textiles, materials, social roles; no numerals). 100 samples per cell.
- Conditions: main; sign values changed with `mutmap_struct` p = 0.1 (10 maps × 10 samples); 20% wrong glosses; panel without the close branch.
- Outcomes: (i) the lowest-p candidate is a relative; (ii) at least one relative below threshold; (iii) false positive: a candidate
  of another family below threshold (isolates: any candidate).

## Main results (pool b, main condition; (i) / (ii) / (iii))
| lost | k = 10 | 20 | 50 | 100 |
|---|---|---|---|---|
| Latin | 0.91 / 0.64 / 0.01 | 0.98 / 0.99 / 0.05 | 1.00 / 1.00 / 0.28 | 1.00 / 1.00 / 0.51 |
| Finnish | 0.90 / 0.96 / 0.00 | 0.97 / 1.00 / 0.17 | 1.00 / 1.00 / 0.52 | 1.00 / 1.00 / 0.96 |
| Hebrew (relative: Arabic) | 0.24 / 0.00 / 0.00 | 0.36 / 0.10 / 0.03 | 0.70 / 0.51 / 0.19 | 0.99 / 1.00 / 0.31 |
| Latin, no Romance in panel | 0.62 / 0.04 / 0.01 | 0.74 / 0.27 / 0.08 | 0.86 / 0.81 / 0.21 | 0.98 / 1.00 / 0.59 |

- Decision rules: k* = 10 (smallest k with (i) ≥ 0.8 and (iii) ≤ 0.05 for Latin and Finnish, pool b); significance as well needs about 20.
  A relative in another branch is found too ((ii) = 1.00 at k = 200), but needs about 50-100 words.
- **False positives are contact languages**: at k = 50 the unrelated candidates below threshold are mostly known contact languages
  (Spanish for Basque, Russian for Finnish, Lezgian, Kurdish and Persian for Turkish, Selkup for Ket). Administrative vocabulary
  (pool b) raises them (Latin 0.28 vs 0.13 in pool a; Finnish 0.52 vs 0.11). The permutation test detects a historical connection,
  not specifically descent; the rank of the relative ((i)) is what holds.
- Isolate rule triggered: with Bonferroni, Basque and Ket exceed 5% false positives from k = 20-50; the cross-validated empirical
  threshold on permutation p hits the 1e-4 floor from k ≈ 20-100 (declared); on the analytic p it keeps false positives at 0-12%.

Full tables: `results/f12_cells.json`; rules: `results/f12_decisions.json`; exploratory analyses: `results/f12_explore.json`;
sanity check (Latin vs Italian, all concepts: 347 matches vs 23.8 expected): `results/f12_check.json`; p validation: `results/f12_valid.json`.

## Run
```
gcc -O3 -march=native -shared -fPIC -o $F12_WORK/ned.so ned.c      # F12_WORK defaults to /home/claude/f12
python3 f12_check.py; python3 f12_valid.py
for L in lat fin tur heb eus ket; do for C in main mut wrong; do python3 f12_run.py $L $C; done; done
for L in lat fin tur heb; do python3 f12_run.py $L nobranch; done
python3 f12_an.py; python3 f12_explore.py
```
`NEL_CLDF` points to the NorthEuraLex `cldf/` folder. Scripts relaunch themselves with `PYTHONHASHSEED=0`. Each (language, condition)
run takes 2-5 minutes on two cores; per-sample outputs (`raw_*.json`) are not committed.

## Limits
Latin is an ancestor of the Romance languages and Finnish-Estonian is a very close pair: k* = 10 holds for near-sisters; the
realistic Minoan case is at least as far as Hebrew-Arabic (about 100 words) and the relative may have no lexicon at all.
Modern forms, modern loans; both sides in Linear B spelling; first form per concept without manual curation.
