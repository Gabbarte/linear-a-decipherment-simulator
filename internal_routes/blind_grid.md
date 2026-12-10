# Script del filone F3 (punto 100, 9/12/2026)

Dati: clone sparse di mwenge/linearb.xyz (84e0b00) e mwenge/lineara.xyz (9c81beb) in /home/claude/ext; `loadjs.py` di `roles_classifier.md` in /home/claude/f1; `load_f2.py` copiato come /home/claude/f2/load.py. Ordine: `python3 inventory.py` (segni ignoti e coppie minime LA); `python3 calib.py 1300 6`, `2600 6`, `5200 2`, `0 1` (0 = corpus intero; pochi secondi ciascuno). La statistica "i partner condividono C/V" è in fondo.

## common.py
```python
import sys,collections; sys.path.insert(0,'/home/claude/f2')
def min_pairs(words, minlen=3):
    """coppie di tipi che differiscono in una sola posizione; ritorna dict segno->lista (cornice, partner, pos, len)"""
    bylen=collections.defaultdict(list)
    for w in set(words): bylen[len(w)].append(w)
    mp=collections.defaultdict(list)
    for L,ws in bylen.items():
        if L<minlen: continue
        idx=collections.defaultdict(set)
        for w in ws:
            for i in range(L): idx[(tuple(w[:i]),tuple(w[i+1:]))].add(w[i])
        for (a,b),sy in idx.items():
            if len(sy)<2: continue
            for s in sy:
                for t in sy-{s}: mp[s].append(('-'.join(a+('_',)+b),t,len(a),L))
    return mp
```

## grid.py
```python
"""F3 - griglia cieca: predire consonante e vocale di un segno nascosto (Lineare B come banco di prova)."""
import sys,re,math,random,collections; sys.path.insert(0,'/home/claude/f1'); sys.path.insert(0,'/home/claude/f3')
import numpy as np
from loadjs import loadmap
from common import min_pairs
PLAIN=re.compile(r'^([dkmnpqrstwjz]?)([aeiou])$')
def cv(s):
    m=PLAIN.match(s); return (m.group(1) or '0', m.group(2)) if m else None
def lb_docs():
    B=loadmap('/home/claude/ext/linearb.xyz/LinearBInscriptions.js'); out=[]
    for k,v in B:
        ws=[]
        for t in v.get('transliteratedWords',[]):
            c=t.strip()
            if re.fullmatch(r'[a-z0-9*]+(-[a-z0-9*]+)+',c): ws.append(tuple(c.split('-')))
        if ws: out.append(ws)
    return out
def subsample(docs,target,rng):
    o=docs[:]; rng.shuffle(o); out=[]; n=0
    for d in o:
        out.append(d); n+=len(d)
        if n>=target: break
    return [w for d in out for w in d]
def ctx_vectors(words):
    V=collections.defaultdict(collections.Counter); f=collections.Counter()
    for w in words:
        q=('^',)+w+('$',)
        for i in range(1,len(q)-1):
            s=q[i]; f[s]+=1
            V[s]['L:'+q[i-1]]+=1; V[s]['R:'+q[i+1]]+=1
            V[s]['P:'+('I' if i==1 else 'F' if i==len(q)-2 else 'M')]+=1
    return V,f
def cos(a,b):
    num=sum(a[k]*b.get(k,0) for k in a); da=math.sqrt(sum(x*x for x in a.values())); db=math.sqrt(sum(x*x for x in b.values()))
    return num/(da*db) if da and db else 0
def predict(target,words,known,k=5):
    """known: dict segno->(C,V) dei segni noti (target escluso). Ritorna (C,V) da kNN e da coppie minime"""
    V,f=ctx_vectors(words)
    # i contesti che contengono segni noti si leggono come classi? no: contesti = segni (cieco sui valori)
    sims=sorted(((cos(V[target],V[s]),s) for s in known if s in V and s!=target),reverse=True)[:k]
    cC=collections.Counter(); cV=collections.Counter()
    for sim,s in sims: cC[known[s][0]]+=sim; cV[known[s][1]]+=sim
    knn=(cC.most_common(1)[0][0] if cC else None, cV.most_common(1)[0][0] if cV else None)
    mp=min_pairs(words,3).get(target,[])
    pC=collections.Counter(known[t][0] for _,t,_,_ in mp if t in known); pV=collections.Counter(known[t][1] for _,t,_,_ in mp if t in known)
    pairs=(pC.most_common(1)[0][0] if pC else None, pV.most_common(1)[0][0] if pV else None, len(mp))
    return knn,pairs,f[target]
```

## calib.py
```python
import sys,random,collections,json; sys.path.insert(0,'/home/claude/f3')
from grid import *
D=lb_docs()
def run(target,R,seed):
    rng=random.Random(seed); res=collections.defaultdict(list)
    for r in range(R):
        words=subsample(D,target,rng) if target else [w for d in D for w in d]
        f=collections.Counter(s for w in words for s in w)
        plain={s:cv(s) for s in f if cv(s)}
        for s in plain:
            known={k:v for k,v in plain.items() if k!=s}
            knn,pairs,fr=predict(s,words,known)
            b='1-10' if fr<=10 else '11-40' if fr<=40 else '41+'
            tc,tv=plain[s]
            res['knnC_'+b].append(knn[0]==tc); res['knnV_'+b].append(knn[1]==tv)
            rnd=known[rng.choice(list(known))]
            res['rndC_'+b].append(rnd[0]==tc); res['rndV_'+b].append(rnd[1]==tv)
            if pairs[2]: res['prC_'+b].append(pairs[0]==tc); res['prV_'+b].append(pairs[1]==tv)
            res['npairs_'+b].append(pairs[2])
    return {k:(round(sum(v)/len(v),3),len(v)) for k,v in sorted(res.items())}
if __name__=='__main__':
    t=int(sys.argv[1]); R=int(sys.argv[2])
    print(t,json.dumps(run(t,R,1)))
```

## inventory.py
```python
import sys,collections; sys.path.insert(0,'/home/claude/f2'); sys.path.insert(0,'/home/claude/f3')
from load import docs
from common import min_pairs
words=[tuple(w) for d in docs() for w in d['words'] if len(w)>=2]
mp=min_pairs(words,3)
unk=collections.Counter(s for w in words for s in w if s.startswith('*'))
for s,c in unk.most_common(25): print(s,c,len(mp[s]),mp[s])
```

## coppie LB per posizione (inline)
```python
import sys,collections,random; sys.path.insert(0,'/home/claude/f3')
from grid import *
allw=[w for d in lb_docs() for w in d]; mp=min_pairs(allw,3); st=collections.defaultdict(lambda:[0,0,0])
for s,L in mp.items():
    a=cv(s)
    if not a: continue
    for _,t,pos,Ln in L:
        b=cv(t)
        if not b: continue
        k='final' if pos==Ln-1 else 'initial' if pos==0 else 'medial'; x=st[k]; x[0]+=1; x[1]+=a[0]==b[0]; x[2]+=a[1]==b[1]
print(dict(st))   # caso: coppie di segni estratte per frequenza (C 0,073, V 0,217)
```
