# Punto 112, solo disponibilita' delle coppie (nessun decifratore): quante parole cambiate di 3-5 sillabe hanno il corrispondente greco nel lessico, per classe
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
sys.path.insert(0,'/home/claude/sim'); sys.path.insert(0,'/home/claude/bil')
import json,collections,numpy as np
src=open('/home/claude/bil/bil_names.py').read().split("def run(")[0]
exec(src)
out={}
for kind,mu in [('casuale',0.2),('casuale',0.4),('casuale',0.6),('strutturato',0.4)]:
    C=collections.defaultdict(list)
    for s in range(4):
        r,back=sample(kind,mu,9000+s*101+int(mu*100))
        gold=[(l,back[l]) for l in sorted(back) if back[l] in G.KN and l!=back[l]]
        c=collections.Counter(cls(o) for _,o in gold)
        for k in ('comuni','nomi','topo'): C[k].append(c.get(k,0))
    out[f'{kind}|{mu}']={k:v for k,v in C.items()}
    print(kind,mu,{k:(min(v),max(v)) for k,v in C.items()})
json.dump(out,open('/home/claude/bil/bil_avail.json','w'))
