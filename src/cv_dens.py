import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Punto 93: (a) validazione incrociata sul bilingue: si tengono da parte h coppie note e si guarda se il decifratore,
# addestrato sulle altre, le ritrova; (b) densità del lessico: le statistiche interne funzionano con un lessico più piccolo?
import json,sys,random,collections,numpy as np,time
sys.path.insert(0,CODE)
import grid_sed as G
from succ import mutmap_struct,fakes_of
from subdec import SubDec
def sample(kind,mu,seed):
    r=random.Random(seed); m=G.mutmap(mu,r) if kind=='casuale' else mutmap_struct(mu,r)
    idx=list(range(len(G.LBk)));r.shuffle(idx);orig=set();n=0
    for i in idx:
        if n>=G.LA_TOK: break
        orig.update(kk for kk in G.LBk[i] if 3<=len(kk)<=5); n+=len(G.LBk[i])
    back={}
    for o in sorted(orig): back.setdefault(tuple(m[x] for x in o),o)
    return r,back
def cv(kind,mu,k,h,seed):
    r,back=sample(kind,mu,seed); lost=sorted(back)
    gold=[(l,back[l]) for l in lost if back[l] in G.KN and l!=back[l]]; r.shuffle(gold)
    train,test=gold[:k-h],gold[k-h:k]
    d=SubDec(lost,G.KNOWN,set(x for w in lost for x in w),G.SK); M=d.run(seed_pairs=train)
    best={w:kk for w,kk,_,_ in M}
    ok=sum(best.get(l)==o for l,o in test)
    # nullo: probabilità che il miglior abbinamento coincida con una parola greca qualsiasi del lessico della stessa lunghezza ~ 1/N
    return ok
def dens(frac,mu,seed):
    r,back=sample('casuale',mu,seed); lost=sorted(back)
    rr=random.Random(seed+99); KN2=set(k for k in G.KNOWN if rr.random()<frac); K2=sorted(KN2)
    def hit(L):
        d=SubDec(L,K2,set(x for w in L for x in w),G.SK); d.run(); mp=d.mapping()
        return np.mean([tuple(mp[x] for x in w) in KN2 for w in L]), np.mean([w in KN2 for w in L])
    hr,raw=hit(lost); F=[hit(fakes_of(lost,seed*7+j)) for j in range(3)]
    return dict(frac=frac,mu=mu,hit=hr,raw=raw,fh=[f[0] for f in F],fraw=[f[1] for f in F])
if __name__=='__main__':
    part=sys.argv[1]; out=[];t=time.time()
    if part=='cv':
        for kind,mu in [('casuale',0.2),('casuale',0.4),('casuale',0.6),('strutturato',0.2),('strutturato',0.4)]:
            for k,h in [(20,5),(50,10)]:
                for s in range(4):
                    out.append(dict(kind=kind,mu=mu,k=k,h=h,ok=cv(kind,mu,k,h,5000+s*31+int(mu*100)+k)))
                print(kind,mu,k,round(time.time()-t),flush=True); json.dump(out,open('cv.json','w'))
    else:
        for frac in (1.0,0.1,0.02):
            for mu in (0.0,0.2):
                for s in range(3):
                    out.append(dens(frac,mu,7000+s)); json.dump(out,open('dens.json','w'))
                print(frac,mu,round(time.time()-t),flush=True)
