import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
import json,sys,random,collections,numpy as np,time
sys.path.insert(0,CODE)
from dose_sed import *
def stat(M,q=0.1):
    sc=sorted([s for _,_,s,_ in M],reverse=True); return float(np.mean(sc[:max(5,int(len(sc)*q))]))
def fake_run(lost,seed):
    Mk=Markov(set(lost)); rr=np.random.default_rng(seed); fk=set()
    for w in lost:
        for _ in range(50):
            g=Mk.gen(len(w),rr)
            if g and g not in fk: fk.add(g); break
    fk=sorted(fk); d=SubDec(fk,KNOWN,set(x for w in fk for x in w),SK); return stat(d.run())
def one_full(mu,f,kbil,seed,nfake):
    r=random.Random(seed); m=mutmap(mu,r)
    idx=list(range(len(LBk)));r.shuffle(idx);orig=set();n=0
    for i in idx:
        if n>=f*LA_TOK: break
        orig.update(k for k in LBk[i] if 3<=len(k)<=5); n+=len(LBk[i])
    orig=sorted(orig); lost=[tuple(m[x] for x in k) for k in orig]; back={}
    for l,o in zip(lost,orig): back.setdefault(l,o)
    lostu=sorted(back)
    gold=[(l,back[l]) for l in lostu if back[l] in KN]; r.shuffle(gold); seeds=gold[:kbil]
    d=SubDec(lostu,KNOWN,set(x for w in lostu for x in w),SK); M=d.run(seed_pairs=seeds); mp=d.mapping()
    freq=collections.Counter(x for w in lostu for x in w); inv=collections.defaultdict(collections.Counter)
    for w in lostu:
        for a,b in zip(w,back[w]): inv[a][b]+=freq[a]*0+1
    truth={a:inv[a].most_common(1)[0][0] for a in freq}
    ch=[a for a in freq if truth[a]!=a]
    acc_ch=sum(freq[a] for a in ch if mp.get(a)==truth[a])/max(1,sum(freq[a] for a in ch))
    acc_un=sum(freq[a] for a in freq if truth[a]==a and mp.get(a)==a)/max(1,sum(freq[a] for a in freq if truth[a]==a))
    ss=set(w for w,_ in seeds)
    ok=sum(1 for w,kk,_,_ in M if w not in ss and back[w] in KN and kk==back[w]); tot=sum(1 for w in lostu if w not in ss and back[w] in KN)
    base=sum(1 for w in lostu if w not in ss and back[w] in KN and w==back[w])   # parole rimaste identiche (le trova anche chi non decifra)
    out=dict(mu=mu,f=f,k=kbil,seed=seed,n=len(lostu),acc_ch=acc_ch,acc_un=acc_un,ok=ok,tot=tot,base=base,stat=stat(M))
    if nfake: out['fakes']=[fake_run(lostu,seed*10+j) for j in range(nfake)]
    return out
if __name__=='__main__':
    res=[];t=time.time()    
    for mu in [0.2,0.3,0.4,0.6]:
        for f in [1,2,4,8]:
            for k in [0,10,50]:
                for s in range(4):
                    res.append(one_full(mu,f,k,1000*s+int(mu*100)+f,3 if k==0 else 0))
            print(mu,f,round(time.time()-t),flush=True)
            json.dump(res,open(CODE+'/grid_sed.json','w'))
    