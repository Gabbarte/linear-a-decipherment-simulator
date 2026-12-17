# unicity/ — Shannon's unicity distance for Linear A (F15, 17 December 2026)

Question: how much text would a computationally unlimited decipherer need before only one key (sign values, language, lexicon) fits the Linear A corpus, and does that number predict the power curves measured on Linear B (sections 5 and 7 of the preprint)?

**Priority.** The idea and the formula U = H(K)/D for a syllabic script are Barber's (*Archaeological Decipherment*, Princeton 1974, ch. XIII, pp. 203-208: "a syllabic script with 100 sign-types, treated as a simple substitution cipher, would have a unicity distance of about 225 signs", with the redundancy of English borrowed; the key "language" is called "probably beyond calculation"), after Shannon (1949). Howe (*linear-a-b*, 2026) invokes the argument without a number for Linear A. New here are only the numbers: redundancy measured in Linear B spelling, the language and lexicon keys, and the comparison with measured curves. The protocol and decision rules were fixed before any number (project document `f15-unicita.md`).

## Run
```
export LA_DATA=/path/to/data            # data/la/corpus.json from src/build_la_corpus.py, data/ext/linearb.xyz
export NEL_CLDF=/path/to/northeuralex/cldf
python3 u_counts.py; python3 u_red.py; python3 u_bits.py; python3 u_unicity.py   # about 20 s in all
```
Every script re-launches itself with `PYTHONHASHSEED=0`. The Knossos sceptre (KN Zg 57-58) is excluded. Inputs: lineara.xyz 9c81beb, linearb.xyz 84e0b00, NorthEuraLex 0.9 (CLDF, commit e9a8119, CC BY 4.0; raw data not redistributed).

## Files
- `u_common.py` loaders: Linear A words of 2+ signs (complete words = no break mark), Linear B complete words, 10 NorthEuraLex languages of 10 families in Linear B spelling.
- `u_counts.py` → `results/counts.json`: corpus counts.
- `u_red.py` → `results/redundancy.json`: redundancy D = log2|A| − H_r per written syllable; H_r from order-1 and order-2 syllable Markov models (Laplace 0.5, 5-fold cross-validation by document, word boundaries given) and from bz2/lzma (upper bounds on H_r, so lower bounds on D).
- `u_bits.py` → `results/bits_per_form.json`: bits per word form by length (order-1 Markov with an end symbol), for the lexicon key.
- `u_unicity.py` → `results/unicity.json`: key entropies, U for every key × every D, decisions.

## Results (decision rules fixed in advance; none fired)
- Corpus: 2,800 signs in 930 complete words (3,956 with fragments). D (bits per sign): Linear A 0.69 (M1), 0.75 (M2); Linear B 1.19, 1.59; compressors negative on Linear A (too little text), 0.79-1.01 on Linear B. Linear B samples at Linear A size give 0.82 (M1): the estimator is biased low on small texts.
- Barber redone with our corpus (130 sign types, measured D): U = 460-1,054 signs, not 225 (Barber's borrowed redundancy, 2.3 bits per sign, is two to three times the measured one).
- Sign values with the right language among 107 candidates (K0): U = 4-10 signs; plus 67 unknown *NNN signs (K1): 246-572; plus 10-30% of changed Linear B values (K2): 254-702. The corpus is 4-11 times these with the Markov and Linear B estimates (the rule asked for at least 2 with all eight estimates; the Linear A compressor estimates are infinite).
- Language without relatives, lexicon as part of the key (K3, 491 word types, 12.7-27 bits per form): U = 5,377-12,307 signs, 2-4 times the corpus (rule: 10 times). Meaning key (log2 1,016 per type): 3,092-7,077.
- Curves: Shannon predicts the knee of the dose × distance curves at 0.01-0.03 times Linear A; measured 0.84, 1.59, 2.48 (μ = 0.1, 0.2, 0.3), and 0.59 even with no key at all (μ = 0). Off by about two orders of magnitude: the knee is set by the detection test (the judge), not by key information.
- F12: log2 106 / log2 143 predicts about 1 glossed word against the measured 10 (20 for significance). Side calculation fixed in advance: with the information a glossed word actually carries (KL divergence between the class-match rate of the best relative and of chance, 0.94 bits for Latin, 1.62 for Finnish) the prediction is 7 and 4 words for identification, 12 and 7 for significance.

Reading: at the size of Linear A the bound of information theory is not what blocks a decipherment of the sign values, and for a language without relatives it is only a factor 2-4 short; the measured limits come from the tests, which need tens to hundreds of times the theoretical minimum, as Barber (1974, p. 238) expected ("the practical minimum is much higher").
