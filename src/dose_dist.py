import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Esperimento 1b: dose x distanza linguistica. Il greco viene "allontanato" con cambi fonetici regolari:
# ogni sillaba (C,V) del sillabario viene sostituita, ovunque, con probabilità mu (nuova vocale o nuova classe consonantica).
import json,pickle,random,collections,numpy as np,sys
sys.path.insert(0,CODE)
from sim_core import *
T=pickle.load(open(CODE+'/lgpn_keys.pkl','rb'))['full']
LB=[d for d in load_lb() if d['words']]; LA_TOK=sum(len(d['words']) for d in load_la())
LBk=[[k for k in (wkey(w) for w in d['words']) if k] for d in LB]
SYL=sorted(set(s for ws in LBk for k in ws for s in k)); CONS=sorted(set(c for c,v in SYL)); VOW='aeiou'
def mutmap(mu,r):
    m={}
    for c,v in SYL:
        if r.random()<mu:
            if r.random()<0.5: m[(c,v)]=(c,r.choice([x for x in VOW if x!=v]))
            else: m[(c,v)]=(r.choice([x for x in CONS if x!=c]),v)
        else: m[(c,v)]=(c,v)
    return m
DOSES=[0.5,1,2,4,8]; MUS=[0,0.05,0.1,0.2,0.3]; NMAP=5; NS=20
out={}
for mu in MUS:
    acc=collections.defaultdict(list)
    for mi in range(NMAP):
        r=random.Random(100*mi+int(mu*1000)); m=mutmap(mu,r)
        docs=[[tuple(m[s] for s in k) for k in ws] for ws in LBk]
        M=Markov(set(k for ws in docs for k in ws)); Q=hitprob(M,T,range(3,9),N=8000,seed=mi)
        for f in DOSES:
            for s in range(NS):
                idx=list(range(len(docs)));r.shuffle(idx);types=set();n=0
                for i in idx:
                    if n>=f*LA_TOK: break
                    types.update(docs[i]);n+=len(docs[i])
                for minL in (3,4):
                    ks=[k for k in types if len(k)>=minL];h=sum(k in T for k in ks)
                    p,e=pb_pvalue([Q[min(len(k),8)] for k in ks],h);acc[(minL,f)].append((h,e,p))
    for (minL,f),v in acc.items():
        a=np.array(v);out[f'{mu}|{minL}|{f}']=dict(hits=a[:,0].mean(),exp=a[:,1].mean(),pow01=(a[:,2]<0.01).mean(),pow05=(a[:,2]<0.05).mean())
    print('mu',mu,{f'{minL}+ x{f}':round(out[f"{mu}|{minL}|{f}"]["pow01"],2) for minL in (3,4) for f in DOSES},flush=True)
json.dump(out,open(CODE+'/dose_dist.json','w'),indent=1)
