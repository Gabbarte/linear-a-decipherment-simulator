# F20 - Greek and Anatolian names rewritten in three spellings (LB with echo vowels; last consonant only; first consonant only).
# Protocol: claude/lineare-a/f20-grafia-minoica.md (saved before any number). Run with PYTHONHASHSEED=0.
import os, sys
if os.environ.get('PYTHONHASHSEED') != '0':
    os.environ['PYTHONHASHSEED'] = '0'; os.execv(sys.executable, [sys.executable] + sys.argv)
import re, json, random, collections, unicodedata
import numpy as np
sys.path.insert(0, os.environ.get('ALLANG_DIR', '/home/claude/allang'))   # folder with conv.py (see src/)
import conv
from conv import la_key
src = open(os.environ.get('LGPN_TEST', '/home/claude/z05n/work/lgpn_test.py')).read()
exec(src[src.index('G={'):src.index('VOL={')])          # tr() and load(), as in point 80

def key_var(s, mode):
    if mode == 'echo': return conv.key(s)
    cl = conv.to_classes(s)
    cl = [x for j, x in enumerate(cl) if not (j > 0 and x.isupper() and cl[j-1] == x)]
    syl, pend = [], []
    for x in cl:
        if x.isupper(): pend.append(x)
        else:
            if pend: syl.append((pend[-1] if mode == 'last' else pend[0], x)); pend = []
            else: syl.append(('', x))
    return tuple(syl)                                   # final consonants dropped

LISTS = {'LGPN I (islands, Crete)': 'namfor1', 'LGPN VA (coastal Asia Minor)': 'v5arev', 'Zgusta (Anatolian)': 'zgusta'}
MODES = ['echo', 'last', 'first']
NAMES = {lab: load(os.path.join(os.environ.get('LGPN_OCR_DIR', '/home/claude/lgpn'), f'{b}.ocr.txt')) for lab, b in LISTS.items()}
KEYS = {(lab, m): set(k for k in (key_var(n, m) for n in NAMES[lab]) if len(k) >= 2) for lab in LISTS for m in MODES}

def mk(keys):
    t = collections.defaultdict(list)
    for k in keys:
        q = ('^',) + k + ('$',)
        for a, b in zip(q, q[1:]): t[a].append(b)
    return t
def gen(trm, n, r):
    for _ in range(5000):
        o = []; cur = '^'
        while len(o) <= n:
            nx = r.choice(trm[cur])
            if nx == '$': break
            o.append(nx); cur = nx
        if len(o) == n: return tuple(o)
    return tuple(o)
LET = {'P':'p','T':'t','D':'d','K':'k','R':'r','S':'s','M':'m','N':'n','W':'w','J':'j','':''}
s2 = lambda k: '-'.join(LET[c] + v for c, v in k)

def lb_person_names():
    s = open('/home/claude/ext/linearb.xyz/lexicon.js', encoding='utf8').read(); L = json.loads(s[s.index('['):s.rindex(']')+1])
    out = set()
    for k, v in L:
        t = (v.get('transcription') or '').strip(); txt = (v.get('translation') or '') + ' ' + ' '.join(map(str, v.get('interpretations', [])))
        if re.fullmatch(r'[a-z]+(-[a-z]+)+', t) and re.search(r'anthroponym|personal name', txt, re.I):
            try: out.add(la_key(t))
            except Exception: pass
    return sorted(out)

def test(ws, trm, targets, nf, seed):
    r = random.Random(seed)
    fakes = [[gen(trm, len(k), r) for k in ws] for _ in range(nf)]
    res = {}
    for name, S in targets.items():
        real = [w for w in ws if w in S]
        fk = np.array([sum(k in S for k in F) for F in fakes])
        res[name] = dict(n=len(ws), obs=len(real), null=round(float(fk.mean()), 2),
                         p=round(float((1 + (fk >= len(real)).sum()) / (nf + 1)), 5), hits=[s2(w) for w in real])
    return res
