# Punto 117 (13/12/2026): A-DU counted consistently. Two scenarios, same Bayesian model as topo_v2.py.
# (A) unfavourable: observed = secure toponyms + A-DU, expected corrected for the recognisable share (as in v2).
# (B) consistent: observed = secure + A-DU, expected = FULL toponym rate of each archive (no correction).
# Complete words only on both sides. Run after topo_lex.py and la_words_complete.py.
import re,json,collections,numpy as np
src=open('/home/claude/scripts/topo_v2.py').read().split("r=random.Random(7)")[0]
exec(src)   # D (LB complete words by site), LA, law, N, kn, ten, allt, s, obs, CR
ht=[w for k,d in LA.items() if k.startswith('HT') for w in d['w']]
adu_all=[(k,w) for k,d in LA.items() for w in d['w'] if w=='a-du']
oh=sum(any(re.match(r,w) for r in CR) for w in ht)
print('A-DU complete occurrences',len(adu_all),sorted(set(k for k,_ in adu_all)))
adu_la=len(adu_all); adu_ht=sum(k.startswith('HT') for k,_ in adu_all)
rng=np.random.default_rng(1); sb=rng.beta(ten+.5,allt-ten+.5,200000)
res={}
for lab,Nw,o0,oa in (('LA',N,obs,obs+adu_la),('HT',len(ht),oh,oh+adu_ht)):
    for site in ['Knossos','Pylos','Thebes','Mycenae']:
        ws=[w for _,x in D[site] for w in x]; n=len(ws); t=sum(istopo(w) for w in ws)
        g=rng.gamma(t+.5,1/n,200000)*Nw
        lamA=g*sb; lamB=g
        xA=rng.poisson(lamA); xB=rng.poisson(lamB)
        eA=t/n*Nw*s; eB=t/n*Nw
        r=dict(words=Nw,obs_secure=o0,obs_with_adu=oa,expA=round(eA,1),ratioA=round(eA/oa,2),PA=float((xA<=oa).mean()),
               expB=round(eB,1),ratioB=round(eB/oa,2),PB=float((xB<=oa).mean()),ICB=[round(float(q),1) for q in np.quantile(lamB,[.025,.975])])
        res[f'{lab}|{site}']=r
        print(f"{lab} N={Nw} obs {o0}->{oa} vs {site:8s} A: exp {eA:5.1f} {eA/oa:4.1f}x P={r['PA']:.4f} | B (full rate): exp {eB:5.1f} {r['ICB']} {eB/oa:4.1f}x P={r['PB']:.5f}")
json.dump(res,open('/home/claude/work/topo_v3_adu.json','w'),indent=1)
