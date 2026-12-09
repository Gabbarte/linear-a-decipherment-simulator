# Code for "How rarely does Linear A name places?" (Goi 2026, v1, DOI 10.5281/zenodo.25024937)

Requirements: Python 3, numpy.

1. Clone the corpora into /home/claude/ext (or edit the paths):
   git clone --depth 1 https://github.com/mwenge/linearb.xyz
   git clone --depth 1 https://github.com/mwenge/lineara.xyz
2. mkdir -p /home/claude/work
3. Run in order: topo_lex.py, la_words.py, local79.py, bayes.py

Output (rerun 9 December 2026): Linear A 1,349 words, 5 occurrences of the ten Cretan toponyms;
Knossos 903 toponyms in 5,317 words, Pylos 599/6,640, Thebes 45/724, Mycenae 12/327;
recognisable share 259/919 (28%); expected 64.6, 34.3, 23.6, 14.0 (Table 1).

la_words.py excludes the Knossos ivory sceptre entries (KN Zg 57-58) by default; they contain
no complete words and do not change the counts.
