# F12: controllo di funzionamento (latino contro italiano, tutti i concetti comuni) e validazione del p analitico.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from f12_core import *
import json,random,time
K,params,meta=load()
LG={l:Lang(K[l],params) for l in K}
out={}
def full(a,b):
    L=LG[a].code; C=LG[b].code[None,:]; X,lam,keff,p,z=ccm_test(L,C)
    return dict(X=int(X[0]),lam=float(lam[0]),keff=int(keff[0]),p=float(p[0]),z=float(z[0]))
for a,b in [('lat','ita'),('lat','spa'),('lat','ron'),('fin','ekk'),('fin','hun'),('lat','fin'),('eus','ket')]:
    out[f'{a}>{b}']=full(a,b); print(a,b,out[f'{a}>{b}'])
# rango dell'italiano nel pannello pieno del latino, tutti i concetti
cands=[l for l in LG if l!='lat']; L=LG['lat'].code; C=np.stack([LG[c].code for c in cands])
X,lam,keff,p,z=ccm_test(L,C); o=np.lexsort((-z,p))
out['lat_panel_top5']=[(cands[i],float(p[i]),int(X[i]),round(float(lam[i]),1)) for i in o[:5]]; print(out['lat_panel_top5'])
json.dump(out,open(os.path.join(HERE,'results','f12_check.json'),'w'),indent=1)
