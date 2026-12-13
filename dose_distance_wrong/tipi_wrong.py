# Punto 119: sezione 6 (tipi di documento) contro i 24 lessici sbagliati di F10. Protocollo in sim-v3b.md.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
sys.path.insert(0,'/home/claude/sim'); sys.path.insert(0,'/home/claude/allang')
import pickle,json,random,collections,numpy as np
from sim_core import load_la,wkey,pb_pvalue,sample_docs
from roles_lb import load_lb_tok
P=pickle.load(open('/home/claude/f10/q.pkl','rb')); Q=P['Q']; LA_TOK=P['LA_TOK']
S=pickle.load(open('/home/claude/f10/wrong_sets.pkl','rb')); S={'GRECO LGPN':pickle.load(open('/home/claude/sim/lgpn_keys.pkl','rb'))['full'],**S}
D=[d for d in load_lb_tok() if d['words']]
G={'persone (A,B)':'AB','bestiame (C,D)':'CD','terre (E)':'E','derrate e tributi (F,G,M,N)':'FGMN','oggetti (J,K,L,R,S)':'JKLRS','vari e testi (O,P,Q,T,U,V)':'OPQTUV','tutto (riferimento)':None}
r=random.Random(11); out={}
for g,cl in G.items():
    pool=[d for d in D if (cl is None or d['cls'] in cl)]; tot=sum(len(d['words']) for d in pool)
    if tot<LA_TOK*1.15: out[g]=f'testo insufficiente ({tot})'; print(g,'insufficiente',tot); continue
    recs=[]
    for s in range(60):
        smp=sample_docs(pool,LA_TOK,r)
        ks=[k for k in set(k for k in (wkey(w) for d in smp for w in d['words']) if k) if len(k)>=3]
        rec={}
        for nm,T in S.items():
            qs=[Q[nm][min(len(k),8)] for k in ks]; h=sum(k in T for k in ks); p,e=pb_pvalue(qs,h); rec[nm]=(h,e,p)
        recs.append(rec)
    pg=np.array([x['GRECO LGPN'][2] for x in recs]); W=[n for n in S if n!='GRECO LGPN']
    pm=np.array([min(x[n][2] for n in W) for x in recs]); idx=np.arange(len(recs)); A=idx%2==0; B=~A
    tA,tB=np.quantile(pm[A],0.05),np.quantile(pm[B],0.05)
    fp={n:float(np.mean([x[n][2]<0.01 for x in recs])) for n in W}
    out[g]=dict(occ=tot,n=len(recs),greco=float(np.mean(pg<0.01)),a=float(np.mean((pg<0.01)&(pm>=0.01))),
        emp=float((np.mean(pg[B]<tA)+np.mean(pg[A]<tB))/2),any_wrong=float(np.mean(pm<0.01)),
        fp_max=max(fp.values()),fp_top=sorted(fp.items(),key=lambda t:-t[1])[:3],thr=[float(tA),float(tB)])
    o=out[g]; print(f"{g:32s} greco {o['greco']:.2f} (a) {o['a']:.2f} emp {o['emp']:.2f} qualche_sbagliata {o['any_wrong']:.2f} fp_max {o['fp_max']:.2f} {o['fp_top'][:2]}",flush=True)
json.dump(out,open('/home/claude/s119/tipi_wrong.json','w'),indent=1,ensure_ascii=False)
