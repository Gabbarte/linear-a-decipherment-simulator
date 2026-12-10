# F10, passo 4 (esplorativo, dopo i risultati): distacco solo da finnico e sumerico CDLI (le lingue di Howe F-036);
# quali parole LB cadono nell'italiano e in Zgusta (intera Lineare B, 3+ sillabe)
import sys,json,pickle,collections,numpy as np
sys.path.insert(0,'/home/claude/sim')
from sim_core import load_lb,wkey
for f in (1.0,2.0,4.0):
    D=json.load(open(f'f10_dose_{f}.json'))
    for m in (3,4):
        L=np.array([x[f'{m}|GRECO LGPN'][4]-max(x[f'{m}|NEL Finnish'][4],x[f'{m}|sumerico CDLI'][4]) for x in D])
        print(f'dose {f} {m}+: distacco da finnico/sumerico mediana {np.median(L):.2f} [{L.min():.2f},{L.max():.2f}] >=2 {np.mean(L>=2):.2f}')
S=pickle.load(open('wrong_sets.pkl','rb')); G=pickle.load(open('/home/claude/sim/lgpn_keys.pkl','rb'))['full']
LET={'P':'p','T':'t','D':'d','K':'k','R':'r','S':'s','M':'m','N':'n','W':'w','J':'j','':''}
s2=lambda k:'-'.join(LET.get(c,c.lower())+v for c,v in k)
ty=set(k for d in load_lb() for w in d['words'] for k in [wkey(w)] if k and len(k)>=3)
for nm in ('NEL Italian','Zgusta (nomi Asia Minore)','NEL Kazakh'):
    h=sorted(k for k in ty if k in S[nm]); print(nm,len(h),'di cui anche in LGPN',sum(k in G for k in h),[s2(k) for k in h][:25])
