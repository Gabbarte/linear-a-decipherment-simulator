import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
import sys,json,random,numpy as np
sys.path.insert(0,CODE)
from succ import *
LAk=sorted(set(k for d in load_la() for w in d['words'] for k in [wkey(w.lower())] if k and 3<=len(k)<=5))
_,hit,_=decode_stats(LAk,[]); st=stability(LAk,[],random.Random(1))
F=[]
for j in range(8):
    fk=fakes_of(LAk,500+j); _,fh,_=decode_stats(fk,[]); F.append((fh,stability(fk,[],random.Random(500+j))))
out=dict(n=len(LAk),hit=hit,stab=st,fakes=F,z_hit=(hit-np.mean([x[0] for x in F]))/np.std([x[0] for x in F]),z_stab=(st-np.mean([x[1] for x in F]))/(np.std([x[1] for x in F])+1e-9))
print(json.dumps(out)); json.dump(out,open('la_succ.json','w'))
