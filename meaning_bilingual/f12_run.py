# F12 (punto 121): griglia. Uso: python3 f12_run.py LINGUA_PERDUTA CONDIZIONE   (condizioni: main, mut, wrong, nobranch)
# Scrive results/raw_<lingua>_<cond>.json con gli esiti per campione (niente forme di NorthEuraLex).
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from f12_core import *
import json,random,time
KS=[10,20,50,100,200]; NS=100; THR=0.05/106
LI={l:i for i,l in enumerate(LOST)}; CI={'main':0,'mut':1,'wrong':2,'nobranch':3}
SUCC_CONS=None

def mutmap_struct(p,r,CONS,VOW='aeiou'):
    # identica a src/succ.py: ogni consonante (anche la vuota) e ogni vocale, con prob. p, diventa un'altra della sua serie
    mc={c:(r.choice([x for x in CONS if x!=c]) if r.random()<p else c) for c in CONS}
    mv={v:(r.choice([x for x in VOW if x!=v]) if r.random()<p else v) for v in VOW}
    return mc,mv

def pool_idx(lang,pool,params):
    P=params if pool=='a' else POOL_B
    return [lang.idx[c] for c in P if lang.code[lang.idx[c]]>=0]

def sample(lost,pool,k,cond,s,lang,params):
    seed=((LI[lost]*2+(pool=='b'))*1000+k)*10+CI[cond]
    r=random.Random(seed*1000+s); idx=pool_idx(lang,pool,params)
    return r.sample(idx,min(k,len(idx))),r

def run(lost,cond,KS=KS,NS=NS,pools=('a','b'),do_ned=None,verbose=True):
    K,params,meta=load(); LG={l:Lang(K[l],params) for l in K}
    fam=meta[lost]['family']; close=set(LOST[lost]['close'])
    cands=[l for l in sorted(LG) if l!=lost]
    if cond=='nobranch': cands=[l for l in cands if l not in close]
    rel=np.array([meta[c]['family']==fam for c in cands]); isclose=np.array([c in close for c in cands])
    target=isclose if cond!='nobranch' else rel                       # chi conta per (i)
    C=np.stack([LG[c].code for c in cands]); lost_L=LG[lost]
    if do_ned is None: do_ned=(cond=='main')
    if do_ned:
        t=time.time(); N=np.stack([ned_matrix(lost_L.sym,LG[c].sym) for c in cands])  # (m, nconc, nconc)
        if verbose: print('ned',round(time.time()-t,1),'s',flush=True)
    CONS=sorted(set(c for l in LG.values() for k in l.keys if k for c,v in k))
    res=[]
    for pool in pools:
        for k in KS:
            t=time.time(); rows=[]
            for s in range(NS):
                idx,r=sample(lost,pool,k,cond,s,lost_L,params); idx=np.array(idx)
                if cond=='mut':
                    rm=random.Random(((LI[lost]*2+(pool=='b'))*1000+k)*10+7)  # 10 mappe per cella, 10 campioni per mappa
                    for _ in range(s//10+1): mc,mv=mutmap_struct(0.1,rm,CONS)
                    L=np.array([cc(tuple((mc[c],mv[v]) for c,v in lost_L.keys[i])) for i in idx],dtype=np.int16)
                    nchg=np.mean([any((mc[c],mv[v])!=(c,v) for c,v in lost_L.keys[i]) for i in idx])
                else:
                    src=idx.copy()
                    if cond=='wrong':
                        w=int(round(0.2*len(idx))); pos=r.sample(range(len(idx)),w)
                        if w>=2:
                            for a,b in zip(pos,pos[1:]+pos[:1]): src[a]=idx[b]
                    L=lost_L.code[src]; nchg=0.0
                X,lam,keff,p_an,z=ccm_test(L,C[:,idx])
                X2,p=ccm_perm_all(L,C[:,idx],seed=(((LI[lost]*2+(pool=='b'))*1000+k)*10+CI[cond])*1000+s)  # regola di validazione: permutazioni
                assert (X2==X).all()
                o=np.lexsort((-z,p)); best=o[0]
                tie=len(o)>1 and p[o[1]]==p[best] and z[o[1]]==z[best]
                i_ok=bool(target[best]) and not tie if target.any() else None
                ii=bool((p[rel]<THR).any()) if rel.any() else None
                fp=bool((p[~rel]<THR).any()) if rel.any() else bool((p<THR).any())
                pmin_non=float(p[~rel].min()) if rel.any() else float(p.min())
                pmin_rel=float(p[rel].min()) if rel.any() else None
                row=dict(s=s,k=int(len(idx)),i=i_ok,i_sig=(bool(i_ok and p[best]<THR) if i_ok is not None else None),ii=ii,iii=fp,
                         best=cands[best],pbest=float(p[best]),pbest_an=float(p_an[best]),pmin_non=pmin_non,pmin_rel=pmin_rel,nchg=float(nchg))
                if rel.any():
                    jr=int(np.argmin(np.where(rel,p,2))); row.update(relbest=cands[jr],X=int(X[jr]),lam=float(lam[jr]),keff=int(keff[jr]))
                if do_ned:
                    ps=[]
                    for j in range(len(cands)):
                        v=C[j,idx]>=0; ii_=idx[v]
                        ps.append(ned_test(N[j][np.ix_(ii_,ii_)].astype(np.float32)/255)[1])
                    ps=np.array(ps); ob=int(np.argmin(ps))
                    row.update(ned_i=(bool(target[ob]) if target.any() else None),ned_ii=(bool((ps[rel]<THR).any()) if rel.any() else None),
                               ned_iii=(bool((ps[~rel]<THR).any()) if rel.any() else bool((ps<THR).any())))
                rows.append(row)
            res.append(dict(lost=lost,cond=cond,pool=pool,k=k,rows=rows))
            if verbose:
                f=lambda key:np.mean([x[key] for x in rows]) if rows[0][key] is not None else None
                print(lost,cond,pool,k,'keff',rows[0]['k'],'(i)',f('i'),'(ii)',f('ii'),'(iii)',f('iii'),round(time.time()-t,1),'s',flush=True)
    return res

if __name__=='__main__':
    lost,cond=sys.argv[1],sys.argv[2]
    res=run(lost,cond)
    json.dump(res,open(os.path.join(HERE,'results',f'raw_{lost}_{cond}.json'),'w'))
