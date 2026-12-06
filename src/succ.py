import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Punto 92: statistiche di successo del decifratore (stabilità della mappa tra due metà; parole decodificate presenti nel lessico),
# bilingue piccolo (k = 0, 2, 5, 20), cambi fonetici casuali e strutturati (per classi intere).
import json,sys,random,collections,numpy as np,time
sys.path.insert(0,CODE)
from grid_sed import *
def mutmap_struct(p,r):
    # cambia intere classi: ogni consonante con prob p diventa un'altra consonante; ogni vocale con prob p un'altra vocale
    mc={c:(r.choice([x for x in CONS if x!=c]) if r.random()<p else c) for c in CONS}
    mv={v:(r.choice([x for x in VOW if x!=v]) if r.random()<p else v) for v in VOW}
    return {(c,v):(mc[c],mv[v]) for c,v in SYL}
def decode_stats(lost,seeds):
    d=SubDec(lost,KNOWN,set(x for w in lost for x in w)|set(x for w,_ in seeds for x in w),SK); M=d.run(seed_pairs=seeds); mp=d.mapping()
    dec=[tuple(mp[x] for x in w) for w in lost]; hit=np.mean([w in KN for w in dec])
    return mp,hit,M
def stability(lost,seeds,r):
    L=list(lost); r.shuffle(L); h=len(L)//2
    m1,_,_=decode_stats(sorted(L[:h]),seeds); m2,_,_=decode_stats(sorted(L[h:]),seeds)
    common=[a for a in m1 if a in m2 and (m1[a]!=a or m2[a]!=a)]
    agree=sum(m1[a]==m2[a] for a in common)
    return agree  # numero di cambi di suono (non identità) su cui le due metà concordano
def fakes_of(lost,seed):
    Mk=Markov(set(lost)); rr=np.random.default_rng(seed); fk=set()
    for w in lost:
        for _ in range(50):
            g=Mk.gen(len(w),rr)
            if g and g not in fk: fk.add(g); break
    return sorted(fk)
def one(kind,mu,f,k,seed,nf=3):
    r=random.Random(seed); m=mutmap(mu,r) if kind=='casuale' else mutmap_struct(mu,r)
    idx=list(range(len(LBk)));r.shuffle(idx);orig=set();n=0
    for i in idx:
        if n>=f*LA_TOK: break
        orig.update(kk for kk in LBk[i] if 3<=len(kk)<=5); n+=len(LBk[i])
    back={}
    for o in sorted(orig): back.setdefault(tuple(m[x] for x in o),o)
    lost=sorted(back); frac_changed=np.mean([w!=back[w] for w in lost])
    gold=[(l,back[l]) for l in lost if back[l] in KN and l!=back[l]]; r.shuffle(gold); seeds=gold[:k]
    mp,hit,M=decode_stats(lost,seeds); st=stability(lost,seeds,r)
    ss=set(w for w,_ in seeds)
    ok=sum(1 for w,kk,_,_ in M if w not in ss and back[w] in KN and kk==back[w] and w!=back[w]); tot=sum(1 for w in lost if w not in ss and back[w] in KN and w!=back[w])
    F=[]
    for j in range(nf):
        fk=fakes_of(lost,seed*10+j); _,fh,_=decode_stats(fk,seeds); fs=stability(fk,seeds,random.Random(seed*10+j)); F.append((fh,fs))
    return dict(kind=kind,mu=mu,f=f,k=k,seed=seed,n=len(lost),changed=frac_changed,rec=ok/max(1,tot),hit=hit,stab=st,fakes=F)
if __name__=='__main__':
    part=sys.argv[1]; res=[];t=time.time()
    if part=='A':
        jobs=[('casuale',mu,1,k,s) for mu in (0.2,0.4,0.6) for k in (0,2,5,20) for s in range(3)]+[('casuale',mu,4,0,s) for mu in (0.2,0.4,0.6) for s in range(3)]
    else:
        jobs=[('strutturato',p,1,k,s) for p in (0.2,0.4) for k in (0,5,20) for s in range(3)]+[('casuale',0.0,1,0,s) for s in range(3)]
    for j in jobs:
        res.append(one(*j[:4],seed=1000*j[4]+int(j[1]*100)+7*j[3]+j[2])); json.dump(res,open(f'succ_{part}.json','w'))
        print(j,round(time.time()-t),flush=True)
