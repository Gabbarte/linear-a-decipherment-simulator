# Added in version 2 of the note (22 December 2026), after the published results: not pre-registered.
# How far does the null on Linear A depend on (A) the Linear B vowel values and (B) how common echo spelling was?
# Both are simulated on Linear B subsamples of the size of Linear A (494 whole-word types).
# (C) Sensitivity with a three-vowel system (e -> i, o -> u), as in Tsirkas 2026, section 6.3.
# (D) Bootstrap interval, by word, for R1 of Linear A.
import json
from multiprocessing import Pool
from f19_echo import *
LB = words_from_docs(load_lb(True), 'types'); LA = words_from_docs(load_la(True), 'types')
N = len(LA); SUBS, NPERM = 500, 500
M3 = {'e': 'i', 'o': 'u'}
VALUES = sorted({(c, v) for w in LB for c, v in w if c and v})
def remap(words, q, rng):
    """A share q of the CV values gets another vowel, the same one wherever the value occurs."""
    m = {}
    for i in rng.choice(len(VALUES), int(round(q * len(VALUES))), replace=False):
        c, v = VALUES[i]; m[(c, v)] = (c, str(rng.choice([x for x in VOW if x != v])))
    return [tuple(m.get(s, s) for s in w) for w in words]
def dilute(words, f, rng):
    """Each word keeps its vowels with probability f; the others have them reshuffled within position."""
    ws = [list(w) for w in words]; idx = [i for i in range(len(ws)) if rng.random() >= f]
    pos = lambda j, n: 0 if j == 0 else (2 if j == n - 1 else 1)
    for k in (0, 1, 2):
        sl = [(i, j) for i in idx for j in range(len(ws[i])) if pos(j, len(ws[i])) == k and ws[i][j][0] and ws[i][j][1]]
        vs = [ws[i][j][1] for i, j in sl]
        for (i, j), p in zip(sl, rng.permutation(len(vs))): ws[i][j] = (ws[i][j][0], vs[p])
    return [tuple(w) for w in ws]
def one(a):
    kind, x, k = a
    rng = np.random.default_rng([SEED, {'A': 7, 'B': 8, 'C': 10}[kind], int(round(x * 100)), k])
    ws = [LB[i] for i in rng.choice(len(LB), N, replace=False)]
    if kind == 'A': ws = remap(ws, x, rng)
    elif kind == 'B': ws = dilute(ws, x, rng)
    else: ws = [tuple((c, M3.get(v, v)) for c, v in w) for w in ws]
    r = Corpus(ws).test(nperm=NPERM, seed=SEED + 5000 + k)[1]; return r['R'], r['p_excess']
if __name__ == '__main__':
    out = {'n': N, 'subsamples': SUBS, 'nperm': NPERM, 'values': len(VALUES)}
    for nm, W in (('LA', LA), ('LB', LB)):
        out['three_vowels_' + nm] = Corpus([tuple((c, M3.get(v, v)) for c, v in w) for w in W]).test(nperm=10000 if nm == 'LA' else 2000)
        print(nm, '3 vowels', out['three_vowels_' + nm], flush=True)
    rng = np.random.default_rng([SEED, 9])
    b = [Corpus([LA[i] for i in rng.integers(0, N, N)]).test(nperm=200, seed=SEED + k)[1]['R'] for k in range(1000)]
    out['LA_R1_bootstrap'] = [round(float(x), 3) for x in np.percentile(b, [2.5, 50, 97.5])]; print('bootstrap', out['LA_R1_bootstrap'], flush=True)
    with Pool(2) as P:
        for kind, xs in (('A', (0, .1, .2, .3, .4)), ('B', (1, .75, .5, .35, .25, .1, 0)), ('C', (1,))):
            for x in xs:
                r = np.array(P.map(one, [(kind, x, k) for k in range(SUBS)], chunksize=10)); R, p = r[:, 0], r[:, 1]
                out[f'{kind}_{x}'] = dict(R_median=round(float(np.median(R)), 3), R_5=round(float(np.percentile(R, 5)), 3), R_95=round(float(np.percentile(R, 95)), 3),
                    power_p05=float((p < .05).mean()), power_p01=float((p < .01).mean()), share_R_le_LA=float((R <= 1.012).mean()))
                print(kind, x, out[f'{kind}_{x}'], flush=True)
                json.dump(out, open('res_step7_v2.json', 'w'), indent=1)
