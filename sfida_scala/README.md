# sfida_scala/ — blind decipherment challenge at scale (F16, 17 December 2026)

N languages drawn at random (natural ones from NorthEuraLex, or invented ones with probability 1/4), deformed by 3-7 regular sound changes and 0-30% reassigned signs, written like Linear A (Linear B-type syllabary, defective spelling) in corpora of Linear A size, without a bilingual. A frozen decipherer, built only from this project's corpus-internal tools, has to say: family, language, natural or invented, the class of 10 words (personal name, place name, common word) and the meaning of 10 words. A frozen scorer compares the answers with the keys. Question: do the tools beat the prior, and by how much? Protocol, decision rules and predictions (in Italian): `claude/lineare-a/sfida-scala.md` in the project; summary below.

## Frozen files: version 3.1 (17 December 2026, evening)

| file | SHA-256 |
|---|---|
| `generatore_v3.py` | `e913ae8f0ecf1a700b7180a2ff2ecbce547ae0f2dfe3a98d0135b230c50a4079` |
| `decifra.py` | `5f9d1e55f22e0b98482a93b5c54724d351bbbf9d5c4b323165d0790cec19ce86` |
| `correggi.py` | `ab9f74b4da7d94cc0cfb2d2d5e8ea6e3e31936f55bcab1bd51a948c8a42cd8b4` |

Version 3.0 (commit 9b947b0) was rejected by the external review (requirements 11, 14, 18, 20). Version 3.1 fixes: refusal to run under `python -O`; the test run requires `--repo` with `origin` equal to this repository and in sync with `origin/main`, and N fixed in the code (50); every attempt logs "inizio" before generating and "fallito" if it stops; keys and state are committed before any score is computed; the identity panel is rebuilt at every run and checked against a fixed fingerprint (SHA-256 `e388129d…`), no pickle cache; syntax check of the public exam file; all decision rules use the 90% intervals. Development deliveries are byte-identical to 3.0. `generatore_v3.py` checks the hashes of the other two before a test run. After the freeze the code is not changed: any error found later is declared, not silently fixed.

- `generatore_v3.py`: generator v2 (point 124 of the project, SHA-256 `6a4ec879…`) with N as a parameter, a development mode (seeds on the command line, keys written next to the packets) and a test mode (seeds from `os.urandom`; decipher, commit the deliveries and their hashes, then score with the keys held in memory). Languages are drawn independently per packet: invented with p = 1/4, otherwise one of 9 families uniformly, then one of its languages uniformly (38 languages).
- `decifra.py`: the decipherer of the ten-packet challenge (December 2026) with the changes declared in the protocol: prior = the generator's distribution; identity panel of 94 lexicons (38 generator languages, their personal and place names from the same public sources as the generator, 9 more NorthEuraLex languages, Monier-Williams Sanskrit, CDLI Akkadian and Sumerian words and names), Bonferroni over 94; votive formula as a fixed sequence that tolerates lost signs. It never opens a key.
- `correggi.py`: log score on family and language against the prior, Brier score of P(invented) against the prior, share of correct word classes, semantic points against the best constant field (M0), calibration, identity-test pass rate and share of wrong families among passes; 90% bootstrap intervals (10,000 resamples of packets, seed 123); decision rules on the intervals.

## Sources (pinned, downloadable from any machine)
NorthEuraLex CLDF at lexibank/northeuralex e9a8119f; Faker 40.69.0, popular-names-by-country-dataset eb62e13d and countries-states-cities-database 50fb15c9 (names, as in generator v2); CDLI `cdliatf_unblocked.atf` at cdli-gh/data d66b12b0 (SHA-256 `2896ec25…`); Monier-Williams `mw.txt` at sanskrit-lexicon/csl-orig 6fc1ae96 (`e4641dc4…`). Every downloaded file is checked against a SHA-256 in the code.

## Development set (keys seen; not part of the test)
Seeds `f16a0d01` (20 packets) and `f16a0d02` (20 packets with zero sound changes and zero reassigned signs). Results in `results/`.
- Control with zero deformation: the identity test names the right language in 16 of 18 natural-language packets (threshold 80%); log score on family +1.09 nats over the prior [0.87; 1.30].
- Development set: family +0.20 nats [0.01; 0.42]; Brier difference −0.004 [−0.05; 0.04]; word classes 61% [55; 68] (chance 33%); semantic points 0.23 against M0 = 0.09; identity test passed in 3 of 20 packets, always with the right language.
- N for the test set, by the rule fixed in advance (half-width of the 90% interval of the family score ≤ 0.25 nats with the development standard deviation inflated by 50%): **N = 50**. About 4 seconds per packet.

## Running
Development: `python generatore_v3.py --sviluppo <hex> --n 20 --uscita <dir> --cache <dir>`, then `python decifra.py <dir>/pacchetti out.json <cache>` and `python correggi.py out.json <dir>/pacchetti scores.json`.

Test (once): `PYTHONHASHSEED=0 python generatore_v3.py --prova-vera --n 50 --uscita <dir> --cache <dir> --repo <up-to-date clone of this repository with push rights>`. Before generating anything it appends a line to `sfida_scala/prova/registro_tentativi.tsv` and pushes it; it refuses to run if the test is already complete (and logs the refusal); it pushes the public zip, the deliveries and their hashes before scoring; then it pushes keys and scores. Aggregate with `python correggi.py --prova sfida_scala/prova results.json`. `--repo` is mandatory: on Colab or a home computer the clone needs push rights (a GitHub token).

## Limits
The decipherer knows the generator's code, its exact spelling rules and a panel that contains the true language and its name pools, so the test measures an upper bound of what these tools can do on Linear A: a negative result holds a fortiori, a positive one does not transfer. N = 50 follows the precision rule for the family score; per-family breakdowns have no intervals and few packets each.
