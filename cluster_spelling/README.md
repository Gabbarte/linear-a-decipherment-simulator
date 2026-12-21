# Cluster spelling and the name tests (F20, F21)

Author: Gabriele Goi. Date: 20 December 2026. Cited in section 8 of the preprint, version 4
(*What would it take to decipher Linear A? A simulation on Linear B*, Zenodo, DOI 10.5281/zenodo.25192954)
and in the note *Same-vowel adjacent syllables in Linear A: a permutation test* (Zenodo, https://doi.org/10.5281/zenodo.25480353; code in ../echo_vowels/).

- **F20** (`f20.py`, `run_ctrl.py`, `run_la.py`): reference names (LGPN I, LGPN VA, Zgusta 1964) rewritten in three spellings of consonant
  clusters (Linear B with echo vowels; last consonant only; first consonant only), matched exactly against Linear A word types of 3+ syllables
  (all words; persons). Null: 10,000 Markov fake lists (1,000 for the Linear B control). Results: `res_la.json`, `res_ctrl.json`.
- **F21** (`f21.py`, `run21_ctrl.py`, `run21_la.py`): brute force over 125 cluster-spelling rules (C1 >, =, < C2 in orthographic strength,
  after Woodard 1997 and Davis 2026, Hyp. 26; 5 strategies each: progressive, regressive, partial, filler -a-, filler -i-),
  3 name lists x 2 Linear A groups = 750 tests, family-wise p by max-T over 1,000 Markov fake lists. Results: `res21_la.json`
  (max z 1.07, family-wise p 0.957), `res21_ctrl.json` (Linear B control: the Linear B rule ranks 3rd of 125).

Run with PYTHONHASHSEED=0 (the scripts relaunch themselves). Dependencies, set by environment variables:
`ALLANG_DIR` (folder with `conv.py`), `LGPN_TEST` (the `tr()`/`load()` transliteration code used by `src/lgpn_targets.py`),
`LGPN_OCR_DIR` (OCR text of LGPN I, LGPN VA and Zgusta). LGPN and Zgusta are copyrighted and are not redistributed
(see the main README); the result files contain only Linear A and Linear B forms and counts.

Protocols, with decision rules written before any number, are in the author's project notes (f20-grafia-minoica.md, f21-brute-force-grafie.md).
