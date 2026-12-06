import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
import json,glob,collections,numpy as np
R=[]
for f in ['grid_sed.json','grid_sed_06.json']:
    try: R+=json.load(open(f))
    except Exception: pass
seen=set();U=[]
for r in R:
    k=(r['mu'],r['f'],r['k'],r['seed'])
    if k not in seen: seen.add(k);U.append(r)
g=collections.defaultdict(list)
for r in U: g[(r['mu'],r['f'],r['k'])].append(r)
# soglia di rivelazione: 99° percentile delle statistiche delle liste finte allo stesso mu e dose
print('mu dose k | n | suoni cambiati recuperati | suoni intatti tenuti | parole giuste (base identica) / con corrispondente | rivelato')
for key in sorted(g):
    L=g[key]; mu,f,k=key
    fk=[x for r in g[(mu,f,0)] for x in r.get('fakes',[])]
    thr=np.percentile(fk,99) if fk else np.nan
    det=np.mean([r['stat']>thr for r in L]) if k==0 and fk else float('nan')
    print(f"{mu} {f}x k={k:2d} | {np.mean([r['n'] for r in L]):5.0f} | {np.mean([r['acc_ch'] for r in L]):.2f} | {np.mean([r['acc_un'] for r in L]):.2f} | {np.mean([r['ok'] for r in L]):5.1f} ({np.mean([r['base'] for r in L]):5.1f}) / {np.mean([r['tot'] for r in L]):5.1f} | {det:.2f}  z={np.mean([(r['stat']-np.mean(fk))/np.std(fk) for r in L]) if fk else 0:.1f}")
