import json,collections,numpy as np
R=[]
for i in range(4): R+=json.load(open(f'bil_{i}.json'))
out={}
for kind,mu in [('casuale',0.2),('casuale',0.4),('casuale',0.6),('strutturato',0.4)]:
    row={}
    for bc,k,h in [('nessuno',0,0)]+[(b,kk,0) for b in ('comuni','nomi','topo') for kk in (10,20,50)]+[(b,25,5) for b in ('comuni','nomi','topo')]:
        rs=[r for r in R if r['kind']==kind and r['mu']==mu and r['bc']==bc and r['k']==k and r['h']==h]
        row[f'{bc}|{k}|{h}']=dict(rec=float(np.mean([r['rec'] for r in rs])),avail=float(np.mean([r['avail'] for r in rs])),
            avail_range=[min(r['avail'] for r in rs),max(r['avail'] for r in rs)],cv=float(np.mean([r['cv'] for r in rs])),ntest=float(np.mean([r['ntest'] for r in rs])),n=len(rs))
    out[f'{kind}|{mu}']=row
    f=lambda key:row[key]['rec']
    print(f"{kind} {mu}: none {f('nessuno|0|0'):.2f} | comuni {f('comuni|10|0'):.2f}/{f('comuni|20|0'):.2f}/{f('comuni|50|0'):.2f} (disp {row['comuni|50|0']['avail_range']}) | nomi {f('nomi|10|0'):.2f}/{f('nomi|20|0'):.2f}/{f('nomi|50|0'):.2f} (disp {row['nomi|50|0']['avail_range']}) | topo tutti {f('topo|50|0'):.2f} (disp {row['topo|50|0']['avail_range']}) | cv comuni {row['comuni|25|5']['cv']:.2f}/{row['comuni|25|5']['ntest']:.1f} nomi {row['nomi|25|5']['cv']:.2f}/{row['nomi|25|5']['ntest']:.1f}")
json.dump(out,open('bil_risultati.json','w'),indent=1)
