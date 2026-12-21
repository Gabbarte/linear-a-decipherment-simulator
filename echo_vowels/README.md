# Same-vowel adjacent syllables in Linear A: a permutation test (code and results)

Author: Gabriele Goi. Date: 20 December 2026.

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

The Knossos ivory sceptre (KN Zg 57-58) is excluded and never printed.
