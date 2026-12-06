import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
import json,collections,numpy as np
R=[]
for p in 'AB':
    try: R+=json.load(open(f'succ_{p}.json'))
    except Exception: pass
g=collections.defaultdict(list)
for r in R: g[(r['kind'],r['mu'],r['f'],r['k'])].append(r)
print('tipo mu dose k | sillabe-parole cambiate | recuperate | hit vero vs finte | stabilità vero vs finte | rivelato(hit) rivelato(stab)')
for key in sorted(g):
    L=g[key]
    fh=[x[0] for r in L for x in r['fakes']]; fs=[x[1] for r in L for x in r['fakes']]
    dh=np.mean([r['hit']>max(x[0] for x in r['fakes']) for r in L]); ds=np.mean([r['stab']>max(x[1] for x in r['fakes']) for r in L])
    zh=np.mean([(r['hit']-np.mean(fh))/(np.std(fh)+1e-9) for r in L]); zs=np.mean([(r['stab']-np.mean(fs))/(np.std(fs)+1e-9) for r in L])
    print(f"{key[0][:5]} {key[1]} {key[2]}x k={key[3]:2d} | {np.mean([r['changed'] for r in L]):.2f} | {np.mean([r['rec'] for r in L]):.2f} | {np.mean([r['hit'] for r in L]):.3f} vs {np.mean(fh):.3f} (z {zh:.1f}) | {np.mean([r['stab'] for r in L]):.1f} vs {np.mean(fs):.1f} (z {zs:.1f}) | {dh:.2f} {ds:.2f}")
