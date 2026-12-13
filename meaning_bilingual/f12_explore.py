# F12, analisi esplorative (decise dopo aver visto i risultati, non entrano nelle regole):
# (1) chi sono i candidati di altra famiglia sotto soglia (k = 50, condizione principale);
# (2) quali concetti danno le corrispondenze con il peggior "falso positivo" (tutto il bacino b);
# (3) soglia empirica incrociata sul p analitico (Poisson), che non ha il pavimento 1e-4 delle permutazioni.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from f12_run import *
import collections
K,params,meta=load(); LG={l:Lang(K[l],params) for l in K}
out={'fp_by_candidate':{},'fp_concepts':{},'emp_analytic':[]}
for lost in LOST:
    for cond in (['main','nobranch'] if LOST[lost]['close'] else ['main']):
        close=set(LOST[lost]['close']); fam=meta[lost]['family']
        cands=[l for l in sorted(LG) if l!=lost and not (cond=='nobranch' and l in close)]
        rel=np.array([meta[c]['family']==fam for c in cands]); C=np.stack([LG[c].code for c in cands])
        for pool in 'ab':
            for k in KS:
                rows=[]
                for s in range(NS):
                    idx,_=sample(lost,pool,k,cond,s,LG[lost],params); idx=np.array(idx)
                    X,lam,keff,pa,z=ccm_test(LG[lost].code[idx],C[:,idx])
                    if k==50 and cond=='main':
                        X2,pp=ccm_perm_all(LG[lost].code[idx],C[:,idx],seed=(((LI[lost]*2+(pool=='b'))*1000+k)*10+CI[cond])*1000+s)
                        for j in np.where((~rel)&(pp<THR))[0]:
                            key=f'{lost}_{pool}'; out['fp_by_candidate'].setdefault(key,collections.Counter())[cands[j]+' ('+meta[cands[j]]['family']+')']+=1
                    rows.append((s,float(pa[rel].min()) if rel.any() else None,float(pa[~rel].min()) if rel.any() else float(pa.min())))
                e={'lost':lost,'cond':cond,'pool':pool,'k':k}; ii=[];iii=[];th=[]
                for a,b in ((0,1),(1,0)):
                    A=[r for r in rows if r[0]%2==a]; B=[r for r in rows if r[0]%2==b]
                    t=float(np.percentile([r[2] for r in A],5)); th.append(t)
                    iii.append(np.mean([r[2]<t for r in B]))
                    if B[0][1] is not None: ii.append(np.mean([r[1]<t for r in B]))
                e.update(thr=th,iii_emp_an=round(float(np.mean(iii)),3),ii_emp_an=(round(float(np.mean(ii)),3) if ii else None))
                out['emp_analytic'].append(e)
    # (2) concetti del peggior falso positivo sul bacino b intero
    fam=meta[lost]['family']; idx=np.array(pool_idx(LG[lost],'b',params))
    cands=[l for l in sorted(LG) if l!=lost and meta[l]['family']!=fam]; C=np.stack([LG[c].code for c in cands])
    X,lam,keff,pa,z=ccm_test(LG[lost].code[idx],C[:,idx]); j=int(np.argmin(pa)); cj=LG[cands[j]]
    hits=[params[i] for i in idx if LG[lost].code[i]==cj.code[i] and cj.code[i]>=0]
    out['fp_concepts'][lost]=dict(cand=cands[j],family=meta[cands[j]]['family'],X=int(X[j]),lam=round(float(lam[j]),2),p_an=float(pa[j]),concepts=hits)
    print(lost,out['fp_concepts'][lost],flush=True)
out['fp_by_candidate']={k:v.most_common(8) for k,v in out['fp_by_candidate'].items()}
json.dump(out,open(os.path.join(HERE,'results','f12_explore.json'),'w'),indent=1)
for k,v in out['fp_by_candidate'].items(): print(k,v)
for e in out['emp_analytic']: print(e['lost'],e['cond'],e['pool'],e['k'],'ii_emp_an',e['ii_emp_an'],'iii',e['iii_emp_an'],['%.0e'%t for t in e['thr']])
