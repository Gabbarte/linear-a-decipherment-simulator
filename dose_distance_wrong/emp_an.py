# Punti 115-116: soglia empirica "migliore delle 24 sbagliate", grezza, Bonferroni, empirica incrociata (pari/dispari dentro ogni mappa)
import json,glob,sys,numpy as np
pat=sys.argv[1]; key=sys.argv[2] if len(sys.argv)>2 else 'mu'
R=[]
for fn in sorted(glob.glob(pat)): R+=json.load(open(fn))
G='GRECO LGPN'
def cell(recs,minL):
    pg=np.array([r[f'{minL}|{G}'][2] for r in recs])
    pm=np.array([min(v[2] for k,v in r.items() if k.startswith(f'{minL}|') and k!=f'{minL}|{G}') for r in recs])
    return pg,pm
out={}
for mu in sorted(set(r[key] for r in R)):
  for f in (1,2,4,8):
    recs=[r for r in R if r[key]==mu and r['f']==f]
    # indice del campione dentro la mappa
    cnt={};idx=[]
    for r in recs: c=cnt.get(r['map'],0); idx.append(c); cnt[r['map']]=c+1
    idx=np.array(idx)
    for minL in (3,4):
        pg,pm=cell(recs,minL)
        thr_all=np.quantile(pm,0.05)
        A=idx%2==0;B=~A
        tA=np.quantile(pm[A],0.05); tB=np.quantile(pm[B],0.05)
        emp_x=(np.mean(pg[B]<tA)+np.mean(pg[A]<tB))/2
        fpx=(np.mean(pm[B]<tA)+np.mean(pm[A]<tB))/2
        out[f'{mu}|{f}|{minL}']=dict(n=len(recs),raw=float(np.mean(pg<0.01)),bonf=float(np.mean(pg<0.0004)),
            emp_in=float(np.mean(pg<thr_all)),emp_x=float(emp_x),thr=float(thr_all),thrA=float(tA),thrB=float(tB),fp_x=float(fpx),
            any_wrong_001=float(np.mean(pm<0.01)),any_wrong_bonf=float(np.mean(pm<0.0004)))
json.dump(out,open(sys.argv[3],'w'),indent=1)
ds=[]
print(f"{'cella':14s} {'n':>3s} grezza Bonf  emp(x) emp(in) soglia    fp_x  sbagl<0,01")
for k,v in out.items():
    d=(v['emp_x']-v['bonf'])/(v['raw']-v['bonf']) if v['raw']>v['bonf'] else float('nan'); ds.append(d)
    print(f"{k:14s} {v['n']:3d} {v['raw']:.2f}  {v['bonf']:.2f}  {v['emp_x']:.2f}  {v['emp_in']:.2f}  {v['thr']:.1e} {v['fp_x']:.2f}  {v['any_wrong_001']:.2f}  d={d:.2f}")
ds=np.array(ds); print('mediana d',np.nanmedian(ds),'celle valide',np.sum(~np.isnan(ds)))
