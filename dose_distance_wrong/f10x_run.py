# F10 esteso (punti 113 e 116; il commento originale diceva 112 per errore): dose x distanza contro lingue sbagliate.
# Protocollo fissato prima del calcolo (13/12/2026): il greco LB viene allontanato con la mutmap di dose_dist.py (mu = 0.1, 0.2, 0.3),
# 5 mappe x 20 campioni per dose (1, 2, 4, 8 x 1.099 parole); per ogni mappa Markov sul corpus mutato, q per il greco LGPN e i 24 lessici
# sbagliati con le stesse finte (8.000 per lunghezza). Misure: potenza del greco (p < 0,01), (a) greco passa e nessuno sbagliato passa,
# falsi positivi per lessico, distacco in z. Regola: il limite "lingue sbagliate" vale anche per la curva dose-distanza se in ogni cella
# il peggior falso positivo resta sotto il 5%; se un lessico sbagliato passa più spesso del greco, la curva va ridimensionata.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':  # set e dict di stringhe: ordine fisso, finte riproducibili (13/12 non lo era)
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
import pickle,json,random,time,numpy as np
sys.path.insert(0,'/home/claude/sim'); sys.path.insert(0,'/home/claude/allang')
from sim_core import load_lb,wkey,pb_pvalue,Markov
KIND=sys.argv[3] if len(sys.argv)>3 else 'casuale'
mu=float(sys.argv[1]); maps=[int(x) for x in sys.argv[2].split(',')]
S=pickle.load(open('/home/claude/f10/wrong_sets.pkl','rb')); S={'GRECO LGPN':pickle.load(open('/home/claude/sim/lgpn_keys.pkl','rb'))['full'],**S}
LA_TOK=pickle.load(open('/home/claude/f10/q.pkl','rb'))['LA_TOK']
LB=[d for d in load_lb() if d['words']]
LBk=[[k for k in (wkey(w) for w in d['words']) if k] for d in LB]
SYL=sorted(set(s for ws in LBk for k in ws for s in k)); CONS=sorted(set(c for c,v in SYL)); VOW='aeiou'
def mutmap(mu,r):
    m={}
    for c,v in SYL:
        if r.random()<mu:
            if r.random()<0.5: m[(c,v)]=(c,r.choice([x for x in VOW if x!=v]))
            else: m[(c,v)]=(r.choice([x for x in CONS if x!=c]),v)
        else: m[(c,v)]=(c,v)
    return m
def mutmap_struct(p,r):
    mc={c:(r.choice([x for x in CONS if x!=c]) if r.random()<p else c) for c in CONS}
    mv={v:(r.choice([x for x in VOW if x!=v]) if r.random()<p else v) for v in VOW}
    return {(c,v):(mc[c],mv[v]) for c,v in SYL}
DOSES=[1,2,4,8]; NS=20; out=[]; t=time.time()
PFX='f10d' if KIND=='casuale' else 'f10s'
fn=f'/home/claude/f10/{PFX}_{mu}_{sys.argv[2].replace(",","-")}.json'
for mi in maps:
    r=random.Random(100*mi+int(mu*1000)); m=mutmap(mu,r) if KIND=='casuale' else mutmap_struct(mu,r); chg=sum(m[x]!=x for x in SYL)/len(SYL)
    docs=[[tuple(m[s] for s in k) for k in ws] for ws in LBk]
    M=Markov(set(k for ws in docs for k in ws)); rg=np.random.default_rng(mi); FK={}
    for L in range(3,9):
        fs=[]
        while len(fs)<8000:
            f=M.gen(L,rg)
            if f is not None: fs.append(f)
        FK[L]=fs
    Q={nm:{L:(sum(f in T for f in FK[L])+0.5)/(len(FK[L])+1) for L in FK} for nm,T in S.items()}
    for f in DOSES:
        for s in range(NS):
            idx=list(range(len(docs)));r.shuffle(idx);types=set();n=0
            for i in idx:
                if n>=f*LA_TOK: break
                types.update(docs[i]);n+=len(docs[i])
            rec=dict(mu=mu,map=mi,f=f,kind=KIND,chg=chg)
            for minL in (3,4):
                ks=[k for k in types if len(k)>=minL]
                for nm,T in S.items():
                    qs=[Q[nm][min(len(k),8)] for k in ks]; h=sum(k in T for k in ks)
                    p,e=pb_pvalue(qs,h); v=float(sum(q*(1-q) for q in qs))
                    rec[f'{minL}|{nm}']=(h,round(e,3),p,(h-e)/np.sqrt(v) if v>0 else 0.0)
            out.append(rec)
        json.dump(out,open(fn,'w')); print(mu,mi,f,round(time.time()-t),flush=True)
