import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
import sys,json,numpy as np
sys.path.insert(0,CODE)
from grid_sed import *
LAk=sorted(set(k for d in load_la() for w in d['words'] for k in [wkey(w.lower())] if k and 3<=len(k)<=5))
d=SubDec(LAk,KNOWN,set(x for w in LAk for x in w),SK); M=d.run(); s=stat(M)
fk=[fake_run(LAk,j) for j in range(10)]
mp=d.mapping(); changed={ '-'.join(a):'-'.join(b) for a,b in mp.items() if a!=b}
top=sorted(M,key=lambda x:-x[2])[:15]
out=dict(n=len(LAk),stat=s,fakes=fk,z=(s-np.mean(fk))/np.std(fk),changed=len(changed),ex=[('-'.join(c.lower()+v for c,v in w),'-'.join(c.lower()+v for c,v in k)) for w,k,_,_ in top])
print(json.dumps(out,ensure_ascii=False)); json.dump(out,open(CODE+'/la_sed.json','w'),ensure_ascii=False)
