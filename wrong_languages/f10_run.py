# F10, passo 2: campioni LB a una dose (argomento), test contro il greco e i 24 lessici sbagliati; salva f10_dose_<f>.json
import sys,pickle,json,random,time,numpy as np
sys.path.insert(0,'/home/claude/sim'); sys.path.insert(0,'/home/claude/allang')
from sim_core import load_lb,wkey,pb_pvalue,sample_docs
f=float(sys.argv[1]); NS=int(sys.argv[2]) if len(sys.argv)>2 else 100
P=pickle.load(open('/home/claude/f10/q.pkl','rb')); Q=P['Q']; LA_TOK=P['LA_TOK']
S=pickle.load(open('/home/claude/f10/wrong_sets.pkl','rb')); S['GRECO LGPN']=pickle.load(open('/home/claude/sim/lgpn_keys.pkl','rb'))['full']
LB=[d for d in load_lb() if d['words']]
# stesso seme per ogni dose, spostato per dose: Random(10 + 1000*f)
r=random.Random(10+int(1000*f)); out=[]; t=time.time()
for s in range(NS):
    smp=sample_docs(LB,f*LA_TOK,r)
    types=set(k for k in (wkey(w) for d in smp for w in d['words']) if k)
    rec={}
    for minL in (3,4):
        ks=[k for k in types if len(k)>=minL]
        for nm,T in S.items():
            qs=[Q[nm][min(len(k),8)] for k in ks]; h=sum(k in T for k in ks)
            p,e=pb_pvalue(qs,h); v=float(sum(q*(1-q) for q in qs))
            rec[f'{minL}|{nm}']=(len(ks),h,round(e,3),p,(h-e)/np.sqrt(v) if v>0 else 0.0)
    out.append(rec)
    if s%20==19: print(f,s+1,round(time.time()-t),flush=True); json.dump(out,open(f'/home/claude/f10/f10_dose_{f}.json','w'))
json.dump(out,open(f'/home/claude/f10/f10_dose_{f}.json','w'))
print('fatto',f,round(time.time()-t))
