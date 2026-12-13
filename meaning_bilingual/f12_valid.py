# F12: validazione del p analitico (Poisson, media ΣM/k) contro 9.999 permutazioni dei significati.
# Latino e finnico, k = 20, 50, 100, bacino (a), primi 10 campioni della griglia, tutte le 106 candidate.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from f12_run import *
K,params,meta=load(); LG={l:Lang(K[l],params) for l in K}
rng=np.random.default_rng(0); NP=9999; out=[]
for lost in ['lat','fin']:
    cands=[l for l in sorted(LG) if l!=lost]; C=np.stack([LG[c].code for c in cands])
    for k in [20,50,100]:
        t=time.time()
        for s in range(10):
            idx,_=sample(lost,'a',k,'main',s,LG[lost],params); idx=np.array(idx)
            L=LG[lost].code[idx]; X,lam,keff,p,z=ccm_test(L,C[:,idx])
            for j in range(len(cands)):
                v=C[j,idx]>=0; Lc=L[v]; Cc=C[j,idx][v]; n=len(Lc)
                P=np.argsort(rng.random((NP,n)),axis=1)
                xs=(Lc[P]==Cc[None,:]).sum(1); pp=(1+(xs>=X[j]).sum())/(NP+1)
                out.append(dict(lost=lost,k=k,s=s,cand=cands[j],X=int(X[j]),lam=float(lam[j]),p_an=float(p[j]),p_perm=float(pp)))
        print(lost,k,round(time.time()-t,1),'s',flush=True)
THR=0.05/106
band=[o for o in out if THR/10<=o['p_perm']<=THR*10]
bad=[o for o in band if max(o['p_an'],o['p_perm'])/max(min(o['p_an'],o['p_perm']),1e-300)>2]
summ=dict(n_pairs=len(out),n_band=len(band),n_bad=len(bad),frac_bad=(len(bad)/len(band) if band else None),
          use_permutations=(len(band)>0 and len(bad)/len(band)>0.10),
          ratio_median=float(np.median([o['p_an']/o['p_perm'] for o in band])) if band else None,
          examples=sorted(band,key=lambda o:o['p_perm'])[:15])
band2=[o for o in band if o['p_perm']>1/(NP+1)*1.5]
bad2=[o for o in band2 if max(o['p_an'],o['p_perm'])/max(min(o['p_an'],o['p_perm']),1e-300)>2]
summ.update(n_band_above_floor=len(band2),n_bad_above_floor=len(bad2),
  frac_an_smaller_above_floor=(float(np.mean([o['p_an']<o['p_perm'] for o in band2])) if band2 else None),
  ratio_median_above_floor=(float(np.median([o['p_an']/o['p_perm'] for o in band2])) if band2 else None),
  examples_above_floor=sorted(band2,key=lambda o:o['p_perm'])[:15])
print({k:v for k,v in summ.items() if not k.startswith('examples')})
json.dump(summ,open(os.path.join(HERE,'results','f12_valid.json'),'w'),indent=1)
