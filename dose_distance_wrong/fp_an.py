# falsi positivi per lessico (p<0,01) e attribuzione sbagliata (uno sbagliato < soglia e greco no) per tipo di cambio
import json,glob,sys,collections,numpy as np
G='GRECO LGPN'
for pfx in ('f10d','f10s'):
  R=[];[R.extend(json.load(open(f))) for f in sorted(glob.glob(pfx+'_0*.json'))]
  print('==',pfx)
  for mu in (0.1,0.2,0.3):
    for minL in (3,4):
      row=[]
      for f in (1,2,4,8):
        rs=[r for r in R if r['mu']==mu and r['f']==f]
        c=collections.Counter()
        for r in rs:
          for k,v in r.items():
            if k.startswith(f'{minL}|') and k!=f'{minL}|{G}' and v[2]<0.01: c[k.split('|',1)[1]]+=1
        top=c.most_common(1)[0] if c else ('-',0)
        wa=np.mean([min(v[2] for k,v in r.items() if k.startswith(f'{minL}|') and k!=f'{minL}|{G}')<0.01 and r[f'{minL}|{G}'][2]>=0.01 for r in rs])
        row.append(f"{f}x top {top[0][:22]} {top[1]}% attr.sbagl {wa:.2f}")
      print(mu,minL,' | '.join(row))
