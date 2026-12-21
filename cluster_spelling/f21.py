# F21 - brute force over 125 cluster-spelling rules built on Davis's (2026) orthographic-strength hierarchy.
# Protocol: claude/lineare-a/f21-brute-force-grafie.md (saved before any number). Run with PYTHONHASHSEED=0.
import os, sys
if os.environ.get('PYTHONHASHSEED') != '0':
    os.environ['PYTHONHASHSEED'] = '0'; os.execv(sys.executable, [sys.executable] + sys.argv)
import itertools, json, random, collections
import numpy as np
from f20 import conv, la_key, NAMES, LISTS, mk, gen, s2, lb_person_names

STRENGTH = {'P': 4, 'T': 4, 'D': 4, 'K': 4, 'S': 3, 'M': 2, 'N': 2, 'W': 1, 'J': 1, 'R': 0}
STRATS = ['prog', 'regr', 'omit', 'fill_a', 'fill_i']
RULES = list(itertools.product(STRATS, repeat=3))          # (C1>C2, C1=C2, C1<C2)

def key_rule(s, rule):
    cl = conv.to_classes(s)
    cl = [x for j, x in enumerate(cl) if not (j > 0 and x.isupper() and cl[j-1] == x)]
    syl, pend, prev = [], [], None
    for x in cl:
        if x.isupper(): pend.append(x); continue
        for c1, c2 in zip(pend, pend[1:]):
            a, b = STRENGTH.get(c1, 0), STRENGTH.get(c2, 0)
            st = rule[0] if a > b else (rule[1] if a == b else rule[2])
            if st == 'omit': continue
            v = {'prog': x, 'regr': prev or x, 'fill_a': 'a', 'fill_i': 'i'}[st]
            syl.append((c1, v))
        syl.append((pend[-1] if pend else '', x))
        pend, prev = [], x
    return tuple(syl)                                     # final consonants dropped

def target_sets(lists):
    T, names = [], []
    for lab in lists:
        for r in RULES:
            T.append(set(k for k in (key_rule(n, r) for n in NAMES[lab]) if len(k) >= 2)); names.append((lab, r))
    return T, names

def membership(T):
    M = collections.defaultdict(list)
    for i, S in enumerate(T):
        for k in S: M[k].append(i)
    return {k: np.array(v) for k, v in M.items()}

def counts(ws, M, n):
    c = np.zeros(n)
    for w in ws:
        idx = M.get(w)
        if idx is not None: c[idx] += 1
    return c

def run(ws, trm, M, n, nf, seed):
    r = random.Random(seed)
    real = counts(ws, M, n)
    F = np.array([counts([gen(trm, len(k), r) for k in ws], M, n) for _ in range(nf)])
    mu, sd = F.mean(0), np.maximum(F.std(0), 0.5)          # sd floor 0.5 for near-empty targets (declared)
    return real, F, mu, sd
