# Punto 111: bilingue di soli nomi propri contro bilingue di parole comuni.
# Lingua "perduta" = Lineare B alla taglia della LA con cambi fonetici (casuali mu o strutturati p).
# Bilingue di k coppie (parola perduta, parola greca giusta) pescate da una sola classe:
#   comuni = in LSJ e non nomi; nomi = antroponimi LB (lessico linearb.xyz); topo = toponimi LB.
# Misure: parole cambiate ritrovate fuori dal bilingue (rec), sillabe cambiate giuste (accch),
# validazione incrociata: h coppie della stessa classe tenute da parte, quante ritrovate (cv).
# I nomi come bilingue funzionano solo se l'onomastica della lingua imparentata è la stessa: caso ottimista.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
sys.path.insert(0,'/home/claude/sim'); sys.path.insert(0,'/home/claude/bil')
import json,random,collections,time,numpy as np
import grid_sed as G
from succ import mutmap_struct
from subdec import SubDec
from corpora import lb_names
from sim_core import wkey
pn,tp=lb_names()
PN=set(k for k in (wkey(w) for w in pn) if k); TP=set(k for k in (wkey(w) for w in tp) if k)
def cls(o):
    if o in TP: return 'topo'
    if o in PN: return 'nomi'
    if o in G.LSJ: return 'comuni'
    return None
def sample(kind,mu,seed):
    r=random.Random(seed); m=G.mutmap(mu,r) if kind=='casuale' else mutmap_struct(mu,r)
    idx=list(range(len(G.LBk)));r.shuffle(idx);orig=set();n=0
    for i in idx:
        if n>=G.LA_TOK: break
        orig.update(kk for kk in G.LBk[i] if 3<=len(kk)<=5); n+=len(G.LBk[i])
    back={}
    for o in sorted(orig): back.setdefault(tuple(m[x] for x in o),o)
    return r,back
def run(kind,mu,bc,k,h,seed):
    r,back=sample(kind,mu,seed); lost=sorted(back)
    gold=[(l,back[l]) for l in lost if back[l] in G.KN and l!=back[l]]
    pool=[g for g in gold if cls(g[1])==bc] if bc!='nessuno' else []
    avail=len(pool); r.shuffle(pool)
    train,test=pool[:max(0,k-h)],pool[max(0,k-h):k]
    d=SubDec(lost,G.KNOWN,set(x for w in lost for x in w),G.SK); M=d.run(seed_pairs=train); mp=d.mapping()
    best={w:kk for w,kk,_,_ in M}; ss=set(w for w,_ in train)|set(w for w,_ in test)
    ev=[(l,o) for l,o in gold if l not in ss]
    rec=np.mean([best.get(l)==o for l,o in ev]) if ev else 0
    bycls={c:float(np.mean([best.get(l)==o for l,o in ev if cls(o)==c] or [np.nan])) for c in ('comuni','nomi','topo')}
    freq=collections.Counter(x for w in lost for x in w); inv=collections.defaultdict(collections.Counter)
    for w in lost:
        for a,b in zip(w,back[w]): inv[a][b]+=1
    ch=[a for a in freq if inv[a].most_common(1)[0][0]!=a]
    accch=sum(freq[a] for a in ch if mp.get(a)==inv[a].most_common(1)[0][0])/max(1,sum(freq[a] for a in ch))
    cv=sum(best.get(l)==o for l,o in test)
    return dict(kind=kind,mu=mu,bc=bc,k=k,h=h,seed=seed,avail=avail,used=len(train),rec=float(rec),bycls=bycls,accch=accch,cv=int(cv),ntest=len(test),
                comp=dict(collections.Counter(cls(o) for _,o in gold)))
if __name__=='__main__':
    part=sys.argv[1]; out=[]; t=time.time()
    conds=[('casuale',0.2),('casuale',0.4),('casuale',0.6),('strutturato',0.4)]
    kind,mu=conds[int(part)]
    jobs=[('nessuno',0,0)]+[(bc,k,0) for bc in ('comuni','nomi','topo') for k in (10,20,50)]+[(bc,25,5) for bc in ('comuni','nomi','topo')]
    for s in range(int(sys.argv[2]) if len(sys.argv)>2 else 4):
        for bc,k,h in jobs:
            out.append(run(kind,mu,bc,k,h,9000+s*101+int(mu*100)))
        json.dump(out,open(f'bil_{part}.json','w')); print(kind,mu,s,round(time.time()-t),flush=True)
