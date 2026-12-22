# Same-vowel adjacent syllables in Linear A: a permutation test (code and results)

Author: Gabriele Goi. Date: 20 December 2026; version 2, 22 December 2026.

Note: Goi, G. (2026). *Same-vowel adjacent syllables in Linear A: a permutation test*. Zenodo. https://doi.org/10.5281/zenodo.25480353

Place this folder next to `src/` of github.com/Gabbarte/linear-a-decipherment-simulator (it imports `corpora.py` and `conv.py`).
Data, as in `src/config.py`: `data/lineara.xyz/` (mwenge/lineara.xyz, commit 9c81beba), then run `src/build_la_corpus.py`;
`data/ext/linearb.xyz/` (mwenge/linearb.xyz, commit 84e0b00e); NorthEuraLex CLDF (lexibank/northeuralex, commit e9a8119f) in a local folder (set its path in run2.py, run5.py and run6.py; default /home/claude/nel).

Run with PYTHONHASHSEED=0 (the scripts relaunch themselves if it is not set), in this order:
- run1.py: Linear B function control -> res_step1.json
- run2.py: calibration on 9 NorthEuraLex lexicons in Linear B spelling -> res_step2.json
- run3.py: Linear A, main analysis and sensitivities -> res_step3.json
- run4.py: power, 1,000 Linear B subsamples of 494 types -> res_step4.json
- run5.py, run6.py: exploratory checks added after the results (no-echo baselines; harmony power) -> res_step5/6_exploratory.json
- run7.py (added in version 2, exploratory, not pre-registered): stress tests on Linear B subsamples of the size of Linear A
  (A_x: a share x of the CV values gets another vowel; B_x: only a share x of the words keep their vowels; C_1: three vowels),
  bootstrap interval for R1 of Linear A, three-vowel variant (after Tsirkas 2026, section 6.3) -> res_step7_v2.json (about 2 minutes on 2 cores)

Version 2 also cites Tsirkas (2026, section 6.3), missed in version 1. run1.py-run6.py and their results are unchanged.

The Knossos ivory sceptre (KN Zg 57-58) is excluded and never printed.
