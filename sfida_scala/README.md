# sfida_scala/ — blind decipherment challenge at scale (F16, 17 December 2026)

N languages drawn at random (natural ones from NorthEuraLex, or invented ones with probability 1/4), deformed by 3-7 regular sound changes and 0-30% reassigned signs, written like Linear A (Linear B-type syllabary, defective spelling) in corpora of Linear A size, without a bilingual. A frozen decipherer, built only from this project's corpus-internal tools, has to say: family, language, natural or invented, the class of 10 words (personal name, place name, common word) and the meaning of 10 words. A frozen scorer compares the answers with the keys. Question: do the tools beat the prior, and by how much? Protocol, decision rules and predictions (in Italian): `claude/lineare-a/sfida-scala.md` in the project; summary below.

## Result: test run on 29 December 2026

Family: **negative**. The tools beat the prior by 0.21 nats [0.09; 0.33], below the threshold of 0.5 fixed in advance; they recognised the language in 5 of 33 natural-language archives, with no wrong family among the passes. Natural or invented: undetermined. Word classes (57% correct, chance 33%) and semantic fields: positive. Identity test: acceptable. All outcomes, predictions, checks and limits in **[`RESULTS.md`](RESULTS.md)**; the test itself, keys included, in `prova/`. The frozen files below were not changed.

## Frozen files: version 3.4 (23 December 2026), approved by the external review before the test

**Preregistration deposited on Zenodo on 23 December 2026: [10.5281/zenodo.25568727](https://doi.org/10.5281/zenodo.25568727).** Announced draw: drand quicknet, round 35217412, 28 December 2026, 11:00:00 UTC (`annuncio.json`). Protocol, decision rules and predictions in English: `PROTOCOL.md`. This is the only announcement for this test; the deposited copy is the reference.

| file | SHA-256 |
|---|---|
| `generatore_v3.py` | `3fbc9176c1a8b7c7d9b646977755183935bde2b189cbd60c74bbc6609f035fa5` |
| `decifra.py` | `a830445db523d650d5eba92f7423aba62c9bca5820323b8119d1a3877bdf8117` |
| `correggi.py` | `76566f479fbf318d80a6cbc38d49fb8a76bd7f1b54a3cea783d0bd3211e5c1e8` |
| `estrazione.py` | `b1286ec225e0b33016b440413e9a90e138ec78734896cc2e44859e1c90a49eaf` |
| `congelamento.json` | `2652daad7be11244f50089d0a30770fc86185eddbd66ffeed9dcf129a17fa784` |

**Version 3.4** (23/12/2026, after a fourth review of 3.3 split into three independent chats). The reviewer of the scorer found, and we reproduced, a way to rerun the 3.3 test without a trace: redirect only the push URL of the clone, look at the scores, discard the clone, start again, publish the run one likes. **Version 3.3 must not be used for the test.** The remedy is not a better log. The packet seeds no longer come from the machine that runs the test but from a future public random number: round R of the drand "quicknet" beacon (League of Entropy), with R announced and deposited together with the frozen files before it is drawn. Rerunning gives the same packets, so there is nothing to select, and anyone can redo the test. New file `estrazione.py` (announcement, download, offline check of the beacon's BLS signature, seeds). Log, state, blocks, commits and pushes are gone from the generator; `correggi.py --prova` redoes zip, keys and deliveries from the beacon and compares them byte for byte. Packet construction, `decifra.py`, scoring and decision rules are unchanged (same development zip `8be35484…`, identical deliveries).

Not checkable by the code, to be checked from outside: that `annuncio.json` was public before the time of round R, and that no other announcement was made for this test. Rule fixed now: if the frozen code stops on the announced round before writing any output, the error is published and a second round is announced; 300 packets built for this check gave no failure. Declared limits from the review: the vowel-uniformity measure can exceed 1 (rare vowels enter the entropy but not its normaliser; no decision rule changes on 80 development packets, nor on the test; the renormalised version is reported next to the main result in `RESULTS.md`); words longer than 8 syllables use the 8-syllable rate; a panel language that is not among the generator's 38 moves the family but not the language; keys and deliveries depend on the Python, NumPy, SciPy and zlib versions recorded in `impegni.json`.

Review of 3.4 (23/12/2026, Perplexity Computer, a model other than the author of the code): first answer "not approved", on the condition that the identity panel might be swapped after the draw (`decifra.py` had not been attached); with `decifra.py` in hand the reviewer withdrew the objection (`SHA_PANNELLO` is fixed in the frozen file) and gave the verdict "approved". Whoever verifies the test must use their own copy of the deposited files, hash them outside the program, and compare `annuncio.json` with the deposited one.

**Version 3.3** (18/12/2026, after a third review of 3.2): a clone ahead of `origin/main` is accepted only if the extra commits touch `sfida_scala/prova/` alone; an attempt interrupted after its deliveries were pushed and its keys written (and matching the commitments) is completed at the next start ("completato, ripreso") instead of being discarded, so whoever runs the test cannot see keys and then redo the block; the aggregator requires the git history for a real test and refuses to re-derive with python/numpy/scipy/zlib versions different from the commitments; discarded CDLI tokens and keys shorter than 3 syllables/consonants are counted in the panel fingerprint (now `f4f062c9…`); packages installed by pip are imported in the same process. Development outputs unchanged.

**Version 3.2** (18/12/2026) after a second external review of 3.1 (commit 9c91bf6: requirement 14 and further defects): the three hashes live in `congelamento.json` (the generator also checks itself); the "inizio" line is written inside the protected block, and an "inizio" left without outcome (machine switched off, failed push) is closed as "interrotto" at the next start, after pushing any leftover files of that attempt; mode (test or rehearsal) is recorded in state, log and commitments, and the aggregator accepts only the requested mode; `--n-blocco` is validated; seeds are paired with keys by packet label; the minimum of 2 swapped signs is recorded in the key; characters dropped by the CDLI/Sanskrit transliteration are counted in the panel fingerprint (now `e9bb47b0…`); the aggregator **re-derives every block** (regenerates the public zip and the keys from the seeds with the frozen generator, re-runs the frozen decipherer, compares byte for byte), checks that log and state agree, and checks in the git history that both only grew by appending. Development outputs: same zip, byte-identical deliveries, same rule outcomes. Residual risk, declared: the aggregator proves that every block is what the frozen code produces from the recorded seeds, not that the seeds came from `os.urandom`; a force-push on GitHub is not visible from a clone and is checked by the reviewer on GitHub.

Version 3.0 (commit 9b947b0) was rejected by the external review (requirements 11, 14, 18, 20). Version 3.1 fixes: refusal to run under `python -O`; the test run requires `--repo` with `origin` equal to this repository and in sync with `origin/main`, and N fixed in the code (50); every attempt logs "inizio" before generating and "fallito" if it stops; keys and state are committed before any score is computed; the identity panel is rebuilt at every run and checked against a fixed fingerprint (SHA-256 `e388129d…`), no pickle cache; syntax check of the public exam file; all decision rules use the 90% intervals. Development deliveries are byte-identical to 3.0. `generatore_v3.py` checks the hashes of the other two before a test run. After the freeze the code is not changed: any error found later is declared, not silently fixed.

- `generatore_v3.py`: generator v2 (point 124 of the project, SHA-256 `6a4ec879…`) with N as a parameter, a development mode (seeds on the command line, keys written next to the packets) and a test mode (seeds from the announced drand round). Languages are drawn independently per packet: invented with p = 1/4, otherwise one of 9 families uniformly, then one of its languages uniformly (38 languages).
- `decifra.py`: the decipherer of the ten-packet challenge (December 2026) with the changes declared in the protocol: prior = the generator's distribution; identity panel of 94 lexicons (38 generator languages, their personal and place names from the same public sources as the generator, 9 more NorthEuraLex languages, Monier-Williams Sanskrit, CDLI Akkadian and Sumerian words and names), Bonferroni over 94; votive formula as a fixed sequence that tolerates lost signs. It never opens a key.
- `correggi.py`: log score on family and language against the prior, Brier score of P(invented) against the prior, share of correct word classes, semantic points against the best constant field (M0), calibration, identity-test pass rate and share of wrong families among passes; 90% bootstrap intervals (10,000 resamples of packets, seed 123); decision rules on the intervals.

Written for the report, not frozen, used by no rule:
- `vocali_rinormalizzate.py`: the second calculation declared in the protocol (corrected vowel measure).
- `riscontro.py`: independent recalculation of the measures from `PROTOCOL.md`, stability of the rules, descriptive figures.

## Sources (pinned, downloadable from any machine)
NorthEuraLex CLDF at lexibank/northeuralex e9a8119f; Faker 40.69.0, popular-names-by-country-dataset eb62e13d and countries-states-cities-database 50fb15c9 (names, as in generator v2); CDLI `cdliatf_unblocked.atf` at cdli-gh/data d66b12b0 (SHA-256 `2896ec25…`); Monier-Williams `mw.txt` at sanskrit-lexicon/csl-orig 6fc1ae96 (`e4641dc4…`). Every downloaded file is checked against a SHA-256 in the code.

## Development set (keys seen; not part of the test)
Seeds `f16a0d01` (20 packets) and `f16a0d02` (20 packets with zero sound changes and zero reassigned signs). Results in `results/`.
- Control with zero deformation: the identity test names the right language in 16 of 18 natural-language packets (threshold 80%); log score on family +1.09 nats over the prior [0.87; 1.30].
- Development set: family +0.20 nats [0.01; 0.42]; Brier difference −0.004 [−0.05; 0.04]; word classes 61% [55; 68] (chance 33%); semantic points 0.23 against M0 = 0.09; identity test passed in 3 of 20 packets, always with the right language.
- N for the test set, by the rule fixed in advance (half-width of the 90% interval of the family score ≤ 0.25 nats with the development standard deviation inflated by 50%): **N = 50**. About 4 seconds per packet.

## Running
Development: `python generatore_v3.py --sviluppo <hex> --n 20 --uscita <dir> --cache <dir>`, then `python decifra.py <dir>/pacchetti out.json <cache>` and `python correggi.py out.json <dir>/pacchetti scores.json`.

Check of the published test: `PYTHONHASHSEED=0 python correggi.py --prova prova out.json cache`.

How a test is run:
1. `python estrazione.py --annuncia 2027-01-08T12:00:00Z annuncio.json` (example time), then deposit `annuncio.json` and the frozen files in public before that time;
2. after it: `python estrazione.py --scarica annuncio.json estrazione.json`;
3. `PYTHONHASHSEED=0 python generatore_v3.py --prova annuncio.json --estrazione estrazione.json --uscita prova --cache cache`;
4. `python correggi.py --prova prova results.json cache`.

## Limits
The decipherer knows the generator's code, its exact spelling rules and a panel that contains the true language and its name pools, so the test measures an upper bound of what these tools can do on Linear A: a negative result holds a fortiori, a positive one does not transfer. N = 50 follows the precision rule for the family score; per-family breakdowns have no intervals and few packets each.
