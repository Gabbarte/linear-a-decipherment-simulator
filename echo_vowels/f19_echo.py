# F19 - echo vowels: excess of identical vowels between adjacent syllables (distance 1) vs distance 2.
# Protocol: claude/lineare-a/f19-vocali-eco.md (saved before any number). Run with PYTHONHASHSEED=0.
import os, sys, re, json, csv, collections
import numpy as np
if os.environ.get('PYTHONHASHSEED') != '0':
    os.environ['PYTHONHASHSEED'] = '0'; os.execv(sys.executable, [sys.executable] + sys.argv)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))
from corpora import load_la, load_lb
import conv

SEED = 20261220
UNKNOWN = {'a3', 'au', 'ra3', 'pa3', 'ai'}          # diphthongs or uncertain values: vowel unknown
SYL = re.compile(r'^[a-z]{0,3}[aeiou][23]?$')
VOW = 'aeiou'

def norm(s):
    return s.lower().replace('₂', '2').replace('₃', '3')

def parse_sign(s):
    s = norm(s)
    if not SYL.match(s): return None                  # logogram or non-syllabic sign: word excluded
    if s in UNKNOWN: return (s, None)
    base = s.rstrip('23')
    cons = base[:-1]
    if s == 'a2': cons = 'h'
    return (cons, base[-1])

def words_from_docs(docs, unit='types', site=None):
    ws = [w for d in docs if (site is None or d['site'].startswith(site)) for w in d['words']]
    if unit == 'types': ws = sorted(set(ws))
    out = []
    for w in ws:
        sy = [parse_sign(x) for x in w.split('-')]
        if any(x is None for x in sy): continue
        out.append(tuple(sy))
    return out

def words_from_keys(keys):
    # conv.key output: tuples of (C, v); C '' for vowel-only syllables
    return [tuple((c.lower(), v) for c, v in k) for k in keys if len(k) >= 2]

class Corpus:
    def __init__(self, words, keep_identical=False):
        cons, vow, pos, perm = [], [], [], []
        pa = {1: [], 2: []}; vmap = {v: i for i, v in enumerate(VOW)}
        for w in words:
            base = len(cons); n = len(w)
            for i, (c, v) in enumerate(w):
                cons.append(c); vow.append(vmap[v] if v in vmap else -1)
                pos.append(0 if i == 0 else (2 if i == n - 1 else 1))
                perm.append(c != '' and v in vmap)
            for d in (1, 2):
                for i in range(n - d):
                    a, b = base + i, base + i + d
                    if perm[a] and perm[b]: pa[d].append((a, b))
        self.cons = cons; self.vow = np.array(vow); self.pos = np.array(pos); self.perm = np.array(perm)
        self.keep = keep_identical; self.nwords = len(words)
        self.pairs = {}
        for d in (1, 2):
            arr = np.array(pa[d], dtype=int).reshape(-1, 2)
            samec = np.array([cons[a] == cons[b] for a, b in arr], dtype=bool)
            self.pairs[d] = (arr[:, 0], arr[:, 1], samec)
        self.groups = [np.where(self.perm & (self.pos == k))[0] for k in (0, 1, 2)]
    def E(self, V, d):
        a, b, samec = self.pairs[d]
        same = V[a] == V[b]
        if self.keep: return same.mean() if len(a) else np.nan
        elig = ~samec | ~same                           # identical syllables excluded
        return (same & ~samec).sum() / max(elig.sum(), 1)
    def npairs(self, d):
        a, b, samec = self.pairs[d]
        if self.keep: return len(a)
        return int((~samec | ~(self.vow[a] == self.vow[b])).sum())
    def test(self, nperm=10000, seed=SEED):
        rng = np.random.default_rng(seed)
        obs = {d: self.E(self.vow, d) for d in (1, 2)}
        null = {1: np.empty(nperm), 2: np.empty(nperm)}
        V = self.vow.copy()
        for k in range(nperm):
            for g in self.groups:
                V[g] = rng.permutation(self.vow[g])
            for d in (1, 2): null[d][k] = self.E(V, d)
        res = {}
        for d in (1, 2):
            m = null[d].mean()
            res[d] = dict(E=round(float(obs[d]), 4), null=round(float(m), 4), R=round(float(obs[d] / m), 3),
                          p_excess=round(float((1 + (null[d] >= obs[d]).sum()) / (nperm + 1)), 5),
                          p_deficit=round(float((1 + (null[d] <= obs[d]).sum()) / (nperm + 1)), 5),
                          pairs=self.npairs(d))
        return res

def by_c2(words):
    # descriptive: share of identical vowels at distance 1 by second consonant
    cnt = collections.defaultdict(lambda: [0, 0])
    for w in words:
        for i in range(len(w) - 1):
            (c1, v1), (c2, v2) = w[i], w[i + 1]
            if not c1 or not c2 or v1 is None or v2 is None: continue
            if c1 == c2 and v1 == v2: continue
            k = c2 if c2 in ('r', 'n', 'm', 's', 'w', 't') else 'other'
            cnt[k][0] += v1 == v2; cnt[k][1] += 1
    return {k: (round(a / b, 3), b) for k, (a, b) in sorted(cnt.items())}

def nel_words(lang, nel_dir):
    keys = []
    with open(os.path.join(nel_dir, 'cldf', 'forms.csv'), encoding='utf8') as f:
        seen = set()
        for r in csv.DictReader(f):
            if r['Language_ID'] != lang or r['Parameter_ID'] in seen: continue
            seen.add(r['Parameter_ID'])                 # one form per concept, the first
            keys.append(conv.key(r['Form'], ipa=True))
    return words_from_keys(keys)
