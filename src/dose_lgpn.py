import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Esperimento 1: curva di dose per lo strumento "parole contro LGPN"
import json,pickle,random,collections,numpy as np,sys,time
sys.path.insert(0,CODE)
from sim_core import *
T=pickle.load(open(CODE+'/lgpn_keys.pkl','rb'))
LB=[d for d in load_lb() if d['words']]; LA=load_la()
LA_TOK=sum(len(d['words']) for d in LA)
pn,_=lb_names(); PN=set(wkey(w) for w in pn)-{None}
allkeys=[k for k in (wkey(w) for d in LB for w in d['words']) if k]
M=Markov(set(allkeys))
lengths=range(2,9)
Q={m:hitprob(M,T[m],lengths,N=30000) for m in ('full','stem')}
print('q per lunghezza',{m:{L:round(v,4) for L,v in Q[m].items()} for m in Q},flush=True)
def test(types,mode,minL):
    ks=[k for k in types if len(k)>=minL]
    S=T[mode]; hits=[k for k in ks if (k if mode=='full' else k[:-1]) in S] if mode=='full' else [k for k in ks if k in S]
    qs=[Q[mode][min(len(k),8)] for k in ks]
    p,exp=pb_pvalue(qs,len(hits)); return len(ks),len(hits),exp,p
# nota: come in lgpn_final.py, in modalità 'stem' la parola intera si confronta con le radici dei nomi greci
VAR=[('tutte 3+','full',3,False),('tutte 4+','full',4,False),('tutte 3+ radici','stem',3,False),
     ('nomi (oracolo) 3+','full',3,True),('nomi (oracolo) 3+ radici','stem',3,True)]
DOSES=[0.1,0.25,0.5,1,2,4,8]; NS=100
res=collections.defaultdict(list); r=random.Random(7)
for f in DOSES:
    for s in range(NS):
        smp=sample_docs(LB,f*LA_TOK,r)
        types=set(k for k in (wkey(w) for d in smp for w in d['words']) if k)
        for name,mode,minL,orc in VAR:
            ty=[k for k in types if k in PN] if orc else types
            n,h,e,p=test(ty,mode,minL); res[(name,f)].append((n,h,e,p))
    print(f,'fatto',flush=True)
out={}
for (name,f),v in res.items():
    a=np.array(v); out[f'{name}|{f}']=dict(n=float(a[:,0].mean()),hits=float(a[:,1].mean()),exp=float(a[:,2].mean()),
        pow01=float((a[:,3]<0.01).mean()),pow05=float((a[:,3]<0.05).mean()))
json.dump(out,open(CODE+'/dose_lgpn.json','w'),indent=1)
for name,*_ in VAR:
    print(name); 
    for f in DOSES:
        o=out[f'{name}|{f}'];print(f'  dose {f:5}: tipi {o["n"]:7.1f} colpi {o["hits"]:6.1f} attesi {o["exp"]:6.1f}  potenza(p<.01) {o["pow01"]:.2f}  (p<.05) {o["pow05"]:.2f}')
