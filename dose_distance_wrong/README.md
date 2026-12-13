# Dose-distance curve against wrong languages, and a bilingual of names

Material for version 3 (in preparation) of Goi, G. (2026). *What would it take to decipher Linear A?
A simulation on Linear B*. Preprint, Zenodo, version 2: https://doi.org/10.5281/zenodo.25041758
(section 5.1 and the paragraph "Names only" of section 7 in version 3).

Run on 13 December 2026. Protocols and decision rules were written down before the runs. These are
the scripts as they were run; comments and printed labels are in Italian.

## 1. Dose-distance curve against 24 wrong languages (`f10x_run.py`)
Same pipeline as `wrong_languages/` (experiment F10), extended along the dose-distance curve of
section 5. Linear B is moved away from Greek by a sound-change map, sampled at 1, 2, 4 and 8 times the
size of Linear A (1,099 word tokens), and matched against LGPN names (right lexicon) and the same 24
wrong lexicons as F10. 5 maps × 20 samples per cell; 8,000 invented words per length from a Markov
model trained on the changed corpus; exact Poisson-binomial p.

- `python3 f10x_run.py MU MAPS [strutturato]`, e.g. `f10x_run.py 0.1 0,1,2` and `f10x_run.py 0.1 3,4`
  (random changes, as in `src/dose_dist.py`) or with `strutturato` (whole consonant or vowel classes,
  `mutmap_struct` of `src/succ.py`). About 50 seconds per map. Output `f10d_*.json` / `f10s_*.json`
  (per-sample p-values; not included, they rebuild in about 10 minutes).
- **Reproducibility.** The script re-executes itself with `PYTHONHASHSEED=0`. Without it, Python's
  string hashing changes the order of the sets used to train the Markov model, hence the invented
  words: runs before 13 December 2026 (including the figure of section 5 in versions 1-2) cannot be
  reproduced byte for byte, and cell values move by up to about 0.1 between runs. With the fixed seed a
  rerun gives identical files (checked with `cmp`).
- `emp_an.py 'f10d_0*.json' mu emp_115.json` and `emp_an.py 'f10s_0*.json' mu emp_116.json`: for each
  cell (change, dose, 3+/4+ syllables) Greek's power with three thresholds:
  - raw, p < 0.01;
  - Bonferroni for 25 tests, p < 0.0004;
  - empirical: the 5th percentile of the lowest p among the 24 wrong lexicons, estimated on one half
    of the samples (even/odd sample index within each map) and applied to the other half, both ways.
- `fp_an.py`: the most frequent false-positive lexicon per cell and the share of wrong attributions
  (a wrong lexicon at p < 0.01 and Greek not).

**Decision rules (fixed before the runs).** (a) If the median, over the 24 cells, of
d = (empirical − Bonferroni)/(raw − Bonferroni) is ≥ 0.5, the true curve is closer to the raw one and
the preprint uses the empirical threshold. Result: median d = 1.0 (random changes), 0.95 (structured).
(b) If structured changes give lower power than random ones at equal parameter, the preprint takes
the structured case as the realistic one. Result: lower in every cell.

Results, words of 3+ syllables, raw / Bonferroni / empirical (`results/emp_115.txt`, `emp_116.txt`):

| Sound change | Syllables changed | 1× | 2× | 4× | 8× |
|---|---|---|---|---|---|
| Random, μ = 0.1 | 8% | 0.65 / 0.25 / 0.58 | 0.83 / 0.44 / 0.74 | 0.99 / 0.79 / 0.99 | 1.00 / 0.95 / 1.00 |
| Random, μ = 0.2 | 20% | 0.35 / 0.05 / 0.36 | 0.60 / 0.21 / 0.54 | 0.76 / 0.45 / 0.69 | 0.80 / 0.47 / 0.80 |
| Random, μ = 0.3 | 26% | 0.26 / 0.04 / 0.18 | 0.45 / 0.09 / 0.28 | 0.60 / 0.16 / 0.37 | 0.62 / 0.13 / 0.34 |
| Structured, p = 0.1 | 22% | 0.29 / 0.04 / 0.26 | 0.31 / 0.05 / 0.42 | 0.42 / 0.14 / 0.50 | 0.38 / 0.08 / 0.58 |
| Structured, p = 0.2 | 42% | 0.19 / 0.02 / 0.10 | 0.22 / 0.01 / 0.20 | 0.30 / 0.05 / 0.34 | 0.24 / 0.02 / 0.41 |
| Structured, p = 0.3 | 57% | 0.09 / 0.00 / 0.09 | 0.12 / 0.00 / 0.10 | 0.14 / 0.01 / 0.09 | 0.12 / 0.00 / 0.02 |

`results/f10_rerun_2026-12-13.json`: F10 (`wrong_languages/`) rerun with `PYTHONHASHSEED=0`; at 1×,
Greek passes and no wrong lexicon passes in 70% (3+) and 73% (4+) of samples (10 December: 70%, 71%).

## 2. A bilingual of names only (`bil_names.py`, `bil_avail.py`, `bil_an.py`)
The decipherer of section 7 (`src/grid_sed.py`, `src/subdec.py`) on Linear B at the size of Linear A
with random (μ = 0.2, 0.4, 0.6) or structured (p = 0.4) sound changes, given a bilingual of k pairs drawn
from one class only: common words (LSJ, not names), personal names, or place names (linearb.xyz
lexicon). 4 replicates per cell. `python3 bil_names.py PART` with PART = 0-3 (about 2 minutes each),
then `bil_an.py`. The decipherer is deterministic: the rerun reproduced the first run exactly.

**Note:** `bil_names.py` imports `grid_sed`, which must have the `if __name__ == '__main__':` guard
(as in `src/grid_sed.py`); an older copy without it reruns the whole grid experiment at import and
takes hours.

Result (`results/bil_risultati.json`): at equal numbers of pairs, personal names recover about as many
changed words as common words (random 0.4, k = 20: 0.59 against 0.60; structured 0.4: 0.31 against
0.28). This holds only because the related language shares the onomastics of the target. Place names
are too few: 4-10 usable pairs per sample on average.

## 3. A-DU counted consistently (`../toponyms/topo_v3_adu.py`)
Sensitivity for a version 3 of *How rarely does Linear A name places?*
(https://doi.org/10.5281/zenodo.25055744): A-DU (7 complete occurrences, all at Hagia Triada) added to
the observed toponyms, against the expected count corrected for the recognisable share (as in v2) and
against the full toponym rate of each archive. Run after `topo_lex.py` and `la_words_complete.py`;
output `results/topo_v3_adu.json`.

## 4. Section 5 rerun with fixed hashing (`results/dose_*_hash0.json`, `_hash1.json`)
`src/dose_lgpn.py` and `src/dose_dist.py`, unchanged, run with `PYTHONHASHSEED=0` and `=1`. Dose curve (experiment 88):
power at the size of Linear A 0.75 / 0.78 (3+ syllables; published 0.72) and 0.82 / 0.81 (4+; published 0.78), 0.97 / 0.99
at 2×; Linear A itself (`src/calib_la.py`) 27 matches against 28.3 / 29.1 expected. All within the ±0.07 stated in
version 2. Dose × distance (experiment 89, 3+, seed 0): 10% of syllables changed 0.87 at 2× (published 0.85); 20% 0.77 at
4× and 0.76 at 8× (published 0.88, 0.92); 30% 0.61 and 0.64 (published about 0.5). Two seeds differ by at most 0.09.
Version 3 redraws the figure of section 5 from the seed-0 run.

## 5. Document types against wrong languages (`tipi_wrong.py`, `results/tipi_wrong.json`)
Section 6 of the preprint (60 samples at 1× per class of Linear B series) against the 24 wrong lexicons. Greek passes and
no wrong lexicon passes: objects 0.92, mixed texts 0.83, land registers 0.70, personnel 0.57, commodities 0.18,
livestock 0.08. Single classes raise false positives: Akkadian personal names 23% (land registers), Italian 15% (mixed
texts), Basque 12% (personnel). The decision rule fixed before the run (≥ 0.80 for the varied classes, no lexicon above
5%) fails: the order holds, the margins shrink.

## Data and paths
Sparse clones of https://github.com/mwenge/lineara.xyz and https://github.com/mwenge/linearb.xyz;
modules from `src/`; `q.pkl` and `wrong_sets.pkl` from `wrong_languages/f10_targets.py`. The scripts
use the absolute paths of the working session (`/home/claude/...`). The Knossos sceptre (KN Zg 57-58)
is excluded from every count. LGPN keys, the OCR of Zgusta and the wrong-language key sets are not
included (see `wrong_languages/README.md`).
