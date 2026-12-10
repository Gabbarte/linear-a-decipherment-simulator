# Section 8 of the preprint (version 2): five routes from inside the corpus

Goi, G. (2026). *What would it take to decipher Linear A? A simulation on Linear B*, version 2.
Preprint, Zenodo, https://doi.org/10.5281/zenodo.25041758

These are the working scripts as they were run (8-9 December 2026), copied from the project notes;
only some diagnostic prints and comments were trimmed. Comments and printed labels are in Italian.
`gender_names.md` and `blind_grid.md` were rerun on 10 December 2026 and gave the figures of the
paper unchanged; the other three were not rerun. Each file is a Markdown document with
the Python modules in code blocks, the order in which to run them and the data commits used.

| File | Route in section 8 | Main result |
|---|---|---|
| `logograms.md` | Logograms as an internal bilingual | about 3 correct and 2 related pairs among 52 candidates at the size of Linear A |
| `roles_classifier.md` | Word roles from administrative context | +0 to 6 points over the positional rule (criterion: +15) |
| `blind_grid.md` | Sound class of signs without a Linear B value | about 19% of the grid against 16% by chance (criterion: 30%) |
| `gender_names.md` | A Minoan gender marker in names | 61-106 names, 16-22 female (criterion: 150 names) |
| `simulated_economy.md` | Shares of document types from a simulated economy | 0 of 5 types pass on Pylos and on Knossos held out |
| `load_f2.py` | Linear A loader used by the first four | excludes the Knossos sceptre (KN Zg 57-58) |

Data: sparse clones (only `*.js`) of https://github.com/mwenge/linearb.xyz (commit 84e0b00) and
https://github.com/mwenge/lineara.xyz (commit 9c81beb), placed in `/home/claude/ext`
(`simulated_economy.md` uses `/home/claude/src/la` and `/home/claude/src/lb`). Copy `load_f2.py`
to `/home/claude/f2/load.py`. `logograms.md` also needs `subdec.py`, `grid_lib.py` and `succ.py`
from `src/` of this repository (sections 5-7).

Requirements: Python 3, numpy, scipy, scikit-learn.

The Knossos ivory sceptre (KN Zg 57-58) is excluded from every count and its text is never read:
it is the target of a pre-registered protocol (https://doi.org/10.5281/zenodo.25000997).
