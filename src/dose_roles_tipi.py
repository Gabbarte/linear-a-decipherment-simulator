import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Punto 90: (a) curva di dose con i nomi trovati dalla regola di posizione (niente oracolo);
# (b) valore per tipo di documento a dose fissa (1x e 2x la Lineare A).
import json,pickle,random,collections,numpy as np,sys
sys.path.insert(0,CODE)
from sim_core import *
from roles_lb import load_lb_tok,roles
T=pickle.load(open(CODE+'/lgpn_keys.pkl','rb'))['full']
D=[d for d in load_lb_tok() if d['words']]; LA_TOK=sum(len(d['words']) for d in load_la())
pn,tp=lb_names(); PN=set(k for k in (wkey(w) for w in pn) if k)
M=Markov(set(k for d in D for w in d['words'] for k in [wkey(w)] if k)); Q=hitprob(M,T,range(3,9),N=30000)
def test(keys):
    ks=[k for k in keys if k and len(k)>=3]; h=sum(k in T for k in ks)
    p,e=pb_pvalue([Q[min(len(k),8)] for k in ks],h); return len(ks),h,e,p
def run(smp):
    types=set(k for k in (wkey(w) for d in smp for w in d['words']) if k)
    rA=roles(smp,'A'); rB=roles(smp,'B')
    out={'tutte':test(types),'oracolo':test([k for k in types if k in PN]),
         'ruoli A':test([wkey(w) for w,x in rA.items() if x=='PN']),'ruoli B':test([wkey(w) for w,x in rB.items() if x=='PN'])}
    return out
def summ(L):
    a=np.array(L); return dict(n=round(a[:,0].mean(),1),hits=round(a[:,1].mean(),1),exp=round(a[:,2].mean(),1),pow01=round((a[:,3]<.01).mean(),2),pow05=round((a[:,3]<.05).mean(),2))
res={};r=random.Random(11)
for f in [0.5,1,2,4,8]:
    acc=collections.defaultdict(list)
    for s in range(60):
        for k,v in run(sample_docs(D,f*LA_TOK,r)).items(): acc[k].append(v)
    res[f'dose|{f}']={k:summ(v) for k,v in acc.items()}; print('dose',f,{k:(v['n'],v['pow01']) for k,v in res[f'dose|{f}'].items()},flush=True)
G={'persone (A,B)':'AB','bestiame (C,D)':'CD','terre (E)':'E','derrate e tributi (F,G,M,N)':'FGMN','oggetti (J,K,L,R,S)':'JKLRS','vari e testi (O,P,Q,T,U,V)':'OPQTUV','tutto (riferimento)':None}
for f in [1,2]:
    for g,cl in G.items():
        pool=[d for d in D if (cl is None or d['cls'] in cl)]
        tot=sum(len(d['words']) for d in pool)
        if tot<f*LA_TOK*1.15: res[f'tipo|{g}|{f}']='testo insufficiente (%d occorrenze)'%tot; print(g,f,'insufficiente',tot); continue
        acc=collections.defaultdict(list)
        for s in range(60):
            for k,v in run(sample_docs(pool,f*LA_TOK,r)).items(): acc[k].append(v)
        res[f'tipo|{g}|{f}']={k:summ(v) for k,v in acc.items()}
        print(f,g,'occ.',tot,{k:(v['n'],v['hits'],v['exp'],v['pow01']) for k,v in res[f'tipo|{g}|{f}'].items()},flush=True)
json.dump(res,open(CODE+'/dose_roles_tipi.json','w'),indent=1,ensure_ascii=False)
