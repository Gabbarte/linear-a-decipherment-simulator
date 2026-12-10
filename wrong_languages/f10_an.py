# F10, passo 3: misure (a), (b), (c) e regola di decisione; salva f10_risultati.json
import json,pickle,numpy as np
W=pickle.load(open('/home/claude/f10/q.pkl','rb'))['W']; NAMES=[k for k,v in W.items() if v=='nomi']; WORDS=[k for k,v in W.items() if v=='parole']
REF={3:0.72,4:0.78}; R={}
for f in (1.0,2.0,4.0):
    D=json.load(open(f'/home/claude/f10/f10_dose_{f}.json')); n=len(D)
    for m in (3,4):
        g=lambda rec,nm: rec[f'{m}|{nm}']
        gp=np.array([g(x,'GRECO LGPN')[3]<0.01 for x in D])
        wp={nm:np.array([g(x,nm)[3]<0.01 for x in D]) for nm in W}
        anyw=np.any(np.array(list(wp.values())),axis=0)
        zg=np.array([g(x,'GRECO LGPN')[4] for x in D])
        def lead(grp):
            zb=np.array([max(g(x,nm)[4] for nm in grp) for x in D]); return zg-zb
        L=lead(list(W)); LN=lead(NAMES); LW=lead(WORDS)
        best=[max(W,key=lambda nm:g(x,nm)[4]) for x in D]
        R[f'{f}|{m}']=dict(n=n,tipi=float(np.mean([g(x,'GRECO LGPN')[0] for x in D])),
            greco_solo=float(gp.mean()),a=float((gp&~anyw).mean()),
            fp={nm:float(v.mean()) for nm,v in wp.items()},
            colpi_attesi_greco=(float(np.mean([g(x,'GRECO LGPN')[1] for x in D])),float(np.mean([g(x,'GRECO LGPN')[2] for x in D]))),
            z_greco_med=float(np.median(zg)),
            lead_med=float(np.median(L)),lead_min=float(L.min()),lead_max=float(L.max()),lead_ge2=float((L>=2).mean()),
            lead_nomi_med=float(np.median(LN)),lead_nomi_ge2=float((LN>=2).mean()),
            lead_parole_med=float(np.median(LW)),lead_parole_ge2=float((LW>=2).mean()),
            miglior_sbagliato={b:best.count(b) for b in set(best)},
            z_med={nm:float(np.median([g(x,nm)[4] for x in D])) for nm in W},
            colpi_attesi={nm:(float(np.mean([g(x,nm)[1] for x in D])),float(np.mean([g(x,nm)[2] for x in D]))) for nm in W})
for k,v in R.items():
    print(f"\n== dose {k}: tipi {v['tipi']:.0f}  greco solo {v['greco_solo']:.2f}  (a) {v['a']:.2f}  z greco {v['z_greco_med']:.2f}  colpi/attesi greco {v['colpi_attesi_greco'][0]:.1f}/{v['colpi_attesi_greco'][1]:.1f}")
    print(f"   distacco z: mediana {v['lead_med']:.2f} [{v['lead_min']:.2f}, {v['lead_max']:.2f}]  >=2: {v['lead_ge2']:.2f} | solo nomi {v['lead_nomi_med']:.2f} ({v['lead_nomi_ge2']:.2f}) | solo parole {v['lead_parole_med']:.2f} ({v['lead_parole_ge2']:.2f})")
    print('   FP>0:',{nm:fp for nm,fp in v['fp'].items() if fp>0})
    print('   miglior sbagliato:',sorted(v['miglior_sbagliato'].items(),key=lambda x:-x[1])[:4])
    print('   z mediani top:',sorted(((round(z,2),nm) for nm,z in v['z_med'].items()),reverse=True)[:5])
ok_a=all(R[f'1.0|{m}']['a']>=REF[m]-0.10 for m in (3,4)); ok_fp=all(max(R[f'1.0|{m}']['fp'].values())<0.05 for m in (3,4))
R['regola']=dict(a_ok=ok_a,fp_ok=ok_fp,verdetto='regge' if ok_a and ok_fp else 'v3')
print('\nREGOLA',R['regola'])
json.dump(R,open('/home/claude/f10/f10_risultati.json','w'),indent=1,ensure_ascii=False)
