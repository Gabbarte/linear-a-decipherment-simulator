# Code for "How rarely does Linear A name places?" (Goi 2026)

Version 2 (10 December 2026): DOI 10.5281/zenodo.25055744. Version 1 (9 December 2026): DOI 10.5281/zenodo.25024937.

Requirements: Python 3, numpy.

1. Clone the corpora into /home/claude/ext (or edit the paths):
   git clone --depth 1 https://github.com/mwenge/linearb.xyz
   git clone --depth 1 https://github.com/mwenge/lineara.xyz
   (version 2 was computed on lineara.xyz commit 9c81beb)
2. mkdir -p /home/claude/work /home/claude/scripts and copy these files into /home/claude/scripts
3. Version 2 (complete words only, all figures of Tables 1-2 and section 4):
   python3 topo_lex.py; python3 la_words_complete.py; python3 topo_v2.py
4. Version 1 (fragments counted as words), for comparison:
   python3 la_words.py; python3 local79.py; python3 bayes.py

What changed in version 2: lineara.xyz keeps the break mark (U+1076B) only in the Unicode layer ('words') and drops it
from 'transliteratedWords' (defect D1 in Tsirkas 2026). la_words_complete.py reads both layers and excludes fragments
(419 of 1,349 Linear A words). On the Linear B side topo_v2.py excludes words with a bracket inside them or next to them.

Output of version 2 (rerun 10 December 2026): Linear A 930 complete words, 5 occurrences of the ten Cretan toponyms;
Knossos 579 toponyms in 2,879 words, Pylos 537/5,622, Thebes 34/414, Mycenae 7/234; recognisable share 162/584 (28%);
expected 51.9, 24.6, 21.2, 7.7 (Table 1). Hagia Triada: 544 words, 3 observed, 14.4 expected at the Pylos rate.
Check without the correction: 12 Linear A words identical to 123 Knossos toponym forms, 3.4 +- 1.9 by chance.

The Knossos ivory sceptre (KN Zg 57-58) is excluded by default; it contains no complete words.
