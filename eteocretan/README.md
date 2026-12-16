# Eteocretan against Linear A in Linear B spelling (F13, 16 December 2026)

Question: do the Eteocretan forms (non-Greek inscriptions in the Greek alphabet from Praisos and Dreros, late 7th to 3rd century BC), rewritten in Linear B spelling, resemble Linear A words more than chance and more than unrelated lexica?

The protocol and the decision rules were fixed before any comparison (Italian working document `f13-eteocretese.md` in the project; summary below). Comments in the code are in English.

## Prior work
A quantitative comparison with an explicit null already exists for a different measure: D. Bourdeau (24 September 2026; republished under CC BY 4.0 at ciphers.jic.io/en/cipher/lineara) searched Linear A words of 3+ signs *inside* the continuous Eteocretan text, both in Linear B spelling, against random word lists of Hawaiian, Māori and Yoruba, and found none. Our own point 78 (5 December 2026, not published) repeated that substring test independently with a Markov null (0 of 478 words). **This folder does not repeat the substring test.** It adds a word-by-word comparison on words whose division is marked by interpuncts, a syllable-distribution comparison, and a Greek functioning control. Other work found (EduardoNeville/labrys, Whalen's drafts, plasma-ai/kaphtor, marius-vrancianu/aegean-scripts) has no explicit null for forms.

## Data
- Eteocretan: hawkinsnick/Eteocretan v1.1.0, commit 307fea9, `exports/lines.csv` (project data CC BY-NC 4.0 in `LICENSING.md`, CC BY-SA 4.0 in `CITATION.cff`: the repository is inconsistent, so we take the stricter reading; readings of R. S. Conway, *BSA* 8 and 10, public domain, and of Spanish Wikipedia, revision 174295509, CC BY-SA 4.0). One reading per inscription: Conway for Praisos 1-3, Wikipedia for Dreros 1-2 and Praisos 4-6. 8 inscriptions, 475 letters, 237 syllables in Linear B spelling. **The inscription texts are not redistributed here**; `f13_corpus.py` rebuilds them locally.
- Word sets: **S1** (interpunct on both sides, main measure) 7 words, 4 with 2+ syllables; **S1+P** (interpunct on one side, intact line end or vacat on the other) 6 words with 2+ syllables; **S2** (all segments between any separators, division uncertain) 44 types with 2+ syllables.
- Linear A: complete words only (`src/corpora.py`, `load_la(True)`), types whose signs are all CV/V syllabograms: 480 types, 708 tokens. Linear B: `load_lb(True)`, 3,155 types, 8,498 tokens.
- Generic-lexicon null: NorthEuraLex (lexibank/northeuralex commit e9a8119, CC BY 4.0), 107 languages, first form per concept, as in `meaning_bilingual/`.
- Greek control: *Odyssey* 19, Perseus `tlg0012.tlg002.perseus-grc2.xml` (PerseusDL/canonical-greekLit commit daa9bbe, CC BY-SA 4.0).

## Method
Greek letters → Latin letters (fixed table in `f13_corpus_lib.py`: long vowels as short, aspirates as plain stops, all sibilants S, ξ = k+s, digamma W) → `src/conv.py` `key` (the same function as in `meaning_bilingual/`).
- (a) Eteocretan words of 2+ syllables whose key equals a Linear A key; (b) words of 3+ syllables with a Linear A word of 3+ syllables at character edit distance ≤ 1 on the F12 `sym` string; (c) Jensen-Shannon divergence between syllable frequencies of the whole Eteocretan text and of Linear A tokens.
- Nulls: syllables permuted across the words of the set, lengths kept (9,999); 100 samples per NorthEuraLex language with the same length profile (lengths ≥ 6 pooled).
- Controls: Greek must look like Linear B, not like Linear A ((c) D = JS(Greek, LB) − JS(Greek, LA) < 0 in ≥ 95% of 1,000 samples; (a) power against LB ≥ 0.5 at the size of S2); Basque and Finnish for calibration.

## Results (`results/controls.json`, `results/f13_summary.json`, `results/explore_lbplus.json`)
| | result |
|---|---|
| Greek control (c) | D < 0 in 100% of samples (median −0.126): passes |
| Greek control (a), power against LB at 4 / 6 / 44 words | 0.105 / 0.105 / 0.255 (against LA 0.01-0.015): **fails the 0.5 rule** |
| Calibration (Basque, Finnish against LA) | p < 0.05 in 1-2% of samples: calibrated |
| (a) S1 | 0 matches (permutation mean 0.002, lexicon mean 0.01); p = 1. Known in advance from the substring test |
| (b) S1 | 0 (permutation 0.18, lexicon 0.38); p = 1 |
| (a) / (b) S2 (secondary) | 1 and 2 matches; p_perm 0.51 and 0.29 |
| (c) | JS(Eteocretan, LA) = 0.193; 36th of 107 languages; p_lex = 0.36. Its vowel profile resembles Mycenaean Greek more than Linear A (JS with Linear B 0.152; D = −0.041, median NorthEuraLex language +0.014). This is about vowel frequencies, not kinship |

- **The search for an error after the Greek control failed found none**: the rewriting is correct letter by letter, and 44 Linear B words against Linear B are detected in 100% of samples. The misses come from Linear B spelling rules that `conv.key` does not imitate (omitted -i of diphthongs, *po-me*; glides, *i-je-re-u*, *ku-wa-no*; labiovelars, *i-qo*; the digamma lost in Homer, *e-ra-wo*). An exploratory key with the first two rules (`f13_explore.py`, outside the protocol) raises the power only to 0.40. By rule 1, measures (a) and (b) have no power even for Greek against Greek at this size and are not interpreted; (c) is interpreted.
- **Reading:** in Linear B spelling, the few Eteocretan words with certain division do not resemble Linear A words; at this size even Homeric Greek against Linear B is found in only 10-26% of samples, so this says nothing about kinship. The syllable frequencies of Eteocretan are not closer to Linear A than those of an ordinary unrelated lexicon, and its vowels look more like those of Mycenaean Greek than like those of Linear A (more *e* and *o*, far fewer *u*). **This is not a claim of kinship with Greek**: Linear B is used here only as a common spelling and as the Greek control; part of the *e* are filler vowels added when consonant clusters are rewritten in Linear B spelling, and the rest may reflect centuries of contact with Greek.

## Run
```bash
export LA_DATA=/path/to/data   # lineara.xyz, ext/linearb.xyz, ext/northeuralex (cldf), ext/canonical-greekLit (tlg0012/tlg002)
export ECR_REPO=/path/to/hawkinsnick/Eteocretan
python3 src/build_la_corpus.py
cd eteocretan
python3 f13_corpus.py && python3 f13_controls.py && python3 f13_main.py && python3 f13_explore.py   # about 2 minutes in all
```
Each script re-launches itself with `PYTHONHASHSEED=0`. Seeds are fixed in the code; two runs give identical JSON (checked on 16 December 2026).

## Limits
Eight inscriptions and four certain words of 2+ syllables; about a thousand years between Linear A and Eteocretan; readings differ between editors and Duhoux 1982 (the standard edition) was not used; possible Greek loans and names in the Praisos texts; Linear B spelling squeezes every language into the same 60 syllables, which is the main risk for (c); the Greek control is Homeric, not Cretan Doric.
