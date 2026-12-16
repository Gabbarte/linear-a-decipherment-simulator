# F13 (16/12/2026): Eteocretan vs Linear A in Linear B spelling. Data, keys, measures (a) (b) (c), nulls. Protocol: f13-eteocretese.md
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':   # sets/dicts of strings: fixed order (lesson of 13/12)
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
import re,json,csv,unicodedata,collections,math
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
REPO=os.environ.get('LA_REPO',os.path.dirname(HERE) if os.path.exists(os.path.join(os.path.dirname(HERE),'src','conv.py')) else '/home/claude/linear-a-decipherment-simulator')
sys.path.insert(0,os.path.join(REPO,'src'))
os.environ.setdefault('LA_DATA','/home/claude/data')
from conv import key,la_key
import corpora
NEL=os.environ.get('NEL_CLDF','/home/claude/data/ext/northeuralex/cldf')
ODY=os.environ.get('ODYSSEY','/home/claude/data/ext/canonical-greekLit/data/tlg0012/tlg002/tlg0012.tlg002.perseus-grc2.xml')
RES=os.path.join(HERE,'results')
from f13_corpus_lib import latin

SYL=re.compile(r'^[djkmnpqrstwz]?[aeiou]$')
def la_type_key(w):
    """LA or LB word (2+ signs) -> LB key, or None if a sign is not a plain CV/V syllabogram (subscripts removed, as in point 78)"""
    ps=w.lower().replace('₂','').replace('₃','').split('-')
    if not all(SYL.match(p) for p in ps): return None
    return la_key('-'.join(ps))
def load_side(which):
    D=corpora.load_la(True) if which=='LA' else corpora.load_lb(True)
    toks=[la_type_key(w) for d in D for w in d['words']]
    toks=[k for k in toks if k and len(k)>=2]
    return set(toks),toks
def sym(k):  # as in meaning_bilingual/f12_core.py: consonant class letter + vowel, D merged with T
    return ''.join(('T' if c=='D' else c)+v for c,v in k)
ALPH=sorted(set('PTKRSMNWJaeiou'))
class Target:
    def __init__(s,types):
        s.types=set(types); s.sym3={sym(k) for k in s.types if len(k)>=3}; s._c={}
    def exact(s,k): return k in s.types
    def ed1(s,k):
        """some target word of 3+ syllables at character edit distance <= 1 on sym (k of 3+ syllables)"""
        x=sym(k); r=s._c.get(x)
        if r is not None: return r
        T=s.sym3; r=x in T
        if not r:
            n=len(x)
            for i in range(n+1):
                for c in ALPH:
                    if x[:i]+c+x[i:] in T: r=True; break
                if r: break
                if i<n:
                    if x[:i]+x[i+1:] in T: r=True; break
                    for c in ALPH:
                        if c!=x[i] and x[:i]+c+x[i+1:] in T: r=True; break
                    if r: break
        s._c[x]=r; return r
def count_a(words,T): return sum(T.exact(k) for k in words if len(k)>=2)
def count_b(words,T): return sum(T.ed1(k) for k in words if len(k)>=3)
def perm_p(words,T,nperm,rng,which='a'):
    """permutation null: syllables shuffled across the words of the set, lengths kept"""
    words=[k for k in words if len(k)>=(2 if which=='a' else 3)]
    f=count_a if which=='a' else count_b
    obs=f(words,T)
    if not words: return obs,float('nan'),1.0
    pool=[s for k in words for s in k]; lens=[len(k) for k in words]; cut=np.cumsum([0]+lens)
    ge=0; tot=0.0
    for _ in range(nperm):
        o=rng.permutation(len(pool)); P=[pool[i] for i in o]
        ws=[tuple(P[cut[j]:cut[j+1]]) for j in range(len(lens))]
        x=f(ws,T); tot+=x; ge+=(x>=obs)
    return obs,tot/nperm,(1+ge)/(nperm+1)
def dist(keys_or_syls):
    c=collections.Counter(keys_or_syls); n=sum(c.values()); return {k:v/n for k,v in c.items()}
def js(p,q):
    ks=set(p)|set(q); r=0.0
    for k in ks:
        a=p.get(k,0.0); b=q.get(k,0.0); m=(a+b)/2
        if a>0: r+=0.5*a*math.log2(a/m)
        if b>0: r+=0.5*b*math.log2(b/m)
    return r
# ---- NorthEuraLex panel (same keys as F12: first form per concept, key(Segments, ipa=True))
def nel_keys():
    f=os.path.join(os.environ.get('F13_WORK','/tmp'),'f13_nel_keys.json')
    if os.path.exists(f): return {l:[tuple(map(tuple,k)) for k in v] for l,v in json.load(open(f)).items()}
    K=collections.defaultdict(dict)
    for r in csv.DictReader(open(f'{NEL}/forms.csv',encoding='utf8')):
        d=K[r['Language_ID']]
        if r['Parameter_ID'] in d: continue
        d[r['Parameter_ID']]=key(r['Segments'].replace(' ',''),ipa=True)
    out={l:[k for k in d.values() if k] for l,d in K.items()}
    json.dump(out,open(f,'w')); return out
# ---- Odyssey 19 (Perseus), word sequence in LB key
def odyssey19():
    s=open(ODY,encoding='utf8').read()
    a=s.index('<div n="19" type="textpart" subtype="book">'); b=s.index('<div n="20" type="textpart" subtype="book">')
    s=re.sub(r'<[^>]+>',' ',s[a:b])
    s=unicodedata.normalize('NFD',s.lower()); s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    ws=[w for w in re.findall(r'[α-ωϝς]+',s)]
    return [key(latin(w)) for w in ws]
# ---- samples with a length profile (lengths >= 6 pooled, declared)
def bins(words):
    B=collections.defaultdict(list)
    for k in words: B[min(len(k),6)].append(k)
    return B
def profile(words): return [min(len(k),6) for k in words if len(k)>=2]
def sample_profile(B,prof,rng):
    out=[]
    for L in prof:
        c=B.get(L) or []
        if not c: return None
        out.append(c[rng.integers(len(c))])
    return out
def syl_sample(words,n,rng):
    """consecutive words from a random start until n syllables; cut to exactly n"""
    i=rng.integers(len(words)); out=[]
    while len(out)<n:
        out+=list(words[i%len(words)]); i+=1
    return out[:n]
def holm(ps):
    o=np.argsort(ps); m=len(ps); adj=np.zeros(m); run=0
    for r,i in enumerate(o):
        run=max(run,min(1,(m-r)*ps[i])); adj[i]=run
    return adj.tolist()
