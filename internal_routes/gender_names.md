# Script del filone F4 (punto 99, 9/12/2026)

Dati: clone sparse (solo *.js) di mwenge/linearb.xyz (commit 84e0b00) e mwenge/lineara.xyz (commit 9c81beb) in /home/claude/ext; `loadjs.py` di `roles_classifier.md` in /home/claude/f1; `load_f2.py` copiato come /home/claude/f2/load.py (esclude lo scettro). Ordine: `python3 test.py` (stampa e salva results.json). La simulazione di potenza è in fondo.

## lb.py
```python
import sys,re,collections; sys.path.insert(0,'/home/claude/f1')
from loadjs import loadmap
B=loadmap('/home/claude/ext/linearb.xyz/LinearBInscriptions.js')
WRE=re.compile(r'^[a-z0-9*]+(-[a-z0-9*]+)+$')
def clean(t):
    c=t.strip()
    return c if WRE.match(c) else None
def gendered(site, need_one=True):
    """parole pulite seguite subito da VIR/MUL (+ numero 1 se need_one). ritorna dict parola->Counter(genere) e esempi"""
    G=collections.defaultdict(collections.Counter); ex=collections.defaultdict(set)
    for k,v in B:
        if v.get('site')!=site: continue
        T=[t for t in v.get('transliteratedWords',[]) if t.strip() not in ('⌞','⌟','⟦','⟧')]
        for i,t in enumerate(T[:-1]):
            w=clean(t)
            if not w: continue
            nx=T[i+1].strip()
            if nx not in ('VIR','MUL'): continue
            num=T[i+2].strip() if i+2<len(T) else ''
            if need_one and num!='1': continue
            G[w][nx]+=1; ex[w].add(v.get('name',k))
    return G,ex

SKIPT={'[',']','?','/','⸤','⸥','vest.','•',',','.','𐄁'}
def gendered2(site=None, maxnum=2):
    """lookahead generoso: salta parentesi e segni di danno; accetta VIR/MUL anche con legature; numero <=maxnum o assente"""
    G=collections.defaultdict(collections.Counter); ex=collections.defaultdict(set)
    for k,v in B:
        if site and v.get('site')!=site: continue
        T=[t.strip() for t in v.get('transliteratedWords',[]) if t.strip() not in ('⌞','⌟','⟦','⟧','')]
        for i,t in enumerate(T):
            w=clean(t.strip('[]⸤⸥?'))
            if not w: continue
            j=i+1
            while j<len(T) and T[j] in SKIPT: j+=1
            if j>=len(T): continue
            nx=T[j]
            m=re.match(r'^(VIR|MUL)\b',nx)
            if not m: continue
            k2=j+1
            while k2<len(T) and T[k2] in SKIPT: k2+=1
            num=T[k2] if k2<len(T) else ''
            if re.fullmatch(r'\d+',num) and int(num)>maxnum: continue
            G[w][m.group(1)]+=1; ex[w].add(v.get('name',k))
    return G,ex
```

## score.py
```python
import sys,re,math,collections; sys.path.insert(0,'/home/claude/f4'); sys.path.insert(0,'/home/claude/f2'); sys.path.insert(0,'/home/claude/f1')
from lb import B, gendered2, clean
from loadjs import loadmap
from load import docs
LX=loadmap('/home/claude/ext/linearb.xyz/lexicon.js')
LEX={}
for k,v in LX:
    tr=(v.get('transcription') or '').strip(); t=(v.get('translation') or '').lower(); g=(v.get('greek') or '').strip()
    if re.fullmatch(r'[a-z0-9*]+(-[a-z0-9*]+)*',tr): LEX[tr]=(t,g)
def is_person(w):
    t=LEX.get(w,('',''))[0]; return 'personal name' in t
def kind(w):
    if w not in LEX: return 'unknown'
    t=LEX[w][0]
    if not t.strip(): return 'unknown'
    if 'personal' in t: return 'person'
    if re.search(r'place|ethnic|topon',t): return 'place'
    return 'common'
# --- Lineare A: parole di 2+ sillabe, normalizzate come in LB
LAW=collections.Counter()
for d in docs():
    for w in d['words']:
        if len(w)>=2: LAW['-'.join(s.lower() for s in w)]+=1
# --- riferimento greco: voci del lessico con interpretazione greca (nomi e parole)
GRW=collections.Counter({w:1 for w,(t,g) in LEX.items() if g and '-' in w})
BOS,EOS='^','$'
class LM:
    def __init__(s,words): 
        s.big=collections.defaultdict(collections.Counter); s.uni=collections.Counter()
        for w,c in words.items(): s.add(w,1)
    def seq(s,w): return [BOS]+w.split('-')+[EOS]
    def add(s,w,c):
        q=s.seq(w)
        for a,b in zip(q,q[1:]): s.big[a][b]+=c; s.uni[b]+=c
    def lp(s,w,V=400,lam=0.5):
        q=s.seq(w); T=sum(s.uni.values()); out=0
        for a,b in zip(q,q[1:]):
            pu=(s.uni[b]+1)/(T+V); ca=s.big.get(a,{}); na=sum(ca.values()) if ca else 0
            pb=(ca.get(b,0)+lam*V*pu)/(na+lam*V) if na else pu
            out+=math.log(pb)
        return out/ (len(q)-1)
LA_LM=LM(LAW); GR_LM=LM(GRW)
def score(w):
    """minoicita' = logP_LA - logP_GR per transizione, leave-one-out se la parola e' nei training"""
    if w in GRW: GR_LM.add(w,-1)
    c=LAW.get(w,0)
    if c: LA_LM.add(w,-1)
    s=LA_LM.lp(w)-GR_LM.lp(w)
    if w in GRW: GR_LM.add(w,1)
    if c: LA_LM.add(w,1)
    return s
```

## gender.py
```python
import sys; sys.path.insert(0,'/home/claude/f4')
from score import *
def table(site=None):
    G,ex=gendered2(site)
    rows=[]
    for w,c in G.items():
        if len(c)>1: continue
        k=kind(w)
        if k in('common','place'): continue
        rows.append(dict(w=w,g='M' if 'VIR' in c else 'F',kind=k,greek=bool(LEX.get(w,('',''))[1]),s=score(w),fin=w.split('-')[-1],nsyl=len(w.split('-'))))
    return rows
```

## test.py
```python
import sys,json,collections; sys.path.insert(0,'/home/claude/f4')
from gender import *
from scipy.stats import fisher_exact
EXTRA_COMMON={'e-e-si','qi-ri-ja-to','me-ni-jo','do-e-ra','do-e-ro','ka-ra-we','ko-u-re-ja','de-di-ku-ja'}
R=[r for r in table(None) if r['w'] not in EXTRA_COMMON]
out={}
for thr in (0,-0.3,-0.5,None):
    S=R if thr is None else [r for r in R if r['s']>thr]
    M=[r for r in S if r['g']=='M']; F=[r for r in S if r['g']=='F']
    def v(r): return r['fin'][-1]
    tab={g:collections.Counter(v(r) for r in L) for g,L in (('M',M),('F',F))}
    # test 1: finale in -o (adattamento greco maschile) x genere ; test 2: finale in -u/-i x genere
    res={}
    for lab,cls in (('o',{'o'}),('u|i',{'u','i'}),('a',{'a'})):
        a=sum(v(r) in cls for r in F); b=len(F)-a; c=sum(v(r) in cls for r in M); d=len(M)-c
        res[lab]=dict(F=f'{a}/{len(F)}',M=f'{c}/{len(M)}',p=round(fisher_exact([[a,b],[c,d]])[1],4))
    out[str(thr)]=dict(n=len(S),M=len(M),F=len(F),finals={g:dict(t.most_common()) for g,t in tab.items()},tests=res)
    print(thr,json.dumps(out[str(thr)],ensure_ascii=False))
hiF=sorted([(round(r['s'],2),r['w']) for r in R if r['g']=='F' and r['s']>-0.3],reverse=True)
hiM=sorted([(round(r['s'],2),r['w']) for r in R if r['g']=='M' and r['s']>0],reverse=True)
print('F high',hiF); print('M high(>0)',hiM)
out['F_high']=hiF; out['M_high0']=hiM
json.dump(out,open('/home/claude/f4/results.json','w'),ensure_ascii=False,indent=1)
```

## potenza (inline)
```python
import numpy as np
from scipy.stats import fisher_exact
rng=np.random.default_rng(1)
for nF,nM,p0 in [(16,45,0.27),(17,89,0.16)]:
    for pF in [0.4,0.5,0.6,0.7,0.8]:
        hits=sum(fisher_exact([[a:=rng.binomial(nF,pF),nF-a],[c:=rng.binomial(nM,p0),nM-c]])[1]<0.05 for _ in range(1000))
        print(nF,nM,p0,pF,hits/1000)
```
