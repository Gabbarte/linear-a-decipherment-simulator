import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
import pickle,sys,numpy as np
sys.path.insert(0,CODE)
from sim_core import *
T=pickle.load(open(CODE+'/lgpn_keys.pkl','rb'))
LA=load_la()
LAk=set(k for k in (wkey(w.lower()) for d in LA for w in d['words']) if k)
print('tipi LA',len(LAk),list(LAk)[:3])
MA=Markov(LAk); lengths=range(2,9)
for mode in ('full','stem'):
    Q=hitprob(MA,T[mode],lengths,N=30000,seed=3)
    for minL in (3,4):
        ks=[k for k in LAk if len(k)>=minL]; hits=[k for k in ks if k in T[mode]]
        p,e=pb_pvalue([Q[min(len(k),8)] for k in ks],len(hits))
        print('LA reale',mode,f'{minL}+',len(ks),'colpi',len(hits),'attesi',round(e,1),'p',round(p,3),['-'.join(c.lower()+v for c,v in k) for k in hits][:12])
