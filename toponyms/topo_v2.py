# Version 2 of Goi (2026), 'How rarely does Linear A name places?': all figures with complete words only, on both sides.
# Prints Table 1 (expected counts, Bayesian 95% interval, 5th percentile of document resampling, ratios and P for 5, 9, 14
# observed = Table 2), Hagia Triada against Pylos and Mycenae, and the check without the correction.
# Run after topo_lex.py and la_words_complete.py. About 2 minutes.
# Linear B side: a word is a fragment if it contains a bracket or has ']' before it or '[' after it in transliteratedWords.
import sys,re,json,collections,random
import numpy as np
src=open('/home/claude/scripts/local79.py').read().split("res={}")[0]
exec(src)  # defines LB, T, istopo, CRET, clean, isword
def lbdocs(complete):
    D=collections.defaultdict(list)
    for k,v in LB:
        s=v.get('site',''); toks=v.get('transliteratedWords',[]); ws=[]
        for i,t in enumerate(toks):
            if not isinstance(t,str): continue
            w=clean(t)
            if not isword(w): continue
            dmg=('[' in t or ']' in t or (i>0 and toks[i-1]==']') or (i+1<len(toks) and toks[i+1]=='['))
            if complete and dmg: continue
            ws.append(w)
        if ws: D[s].append(((v.get('label') or k),ws))
    return D

D=lbdocs(True); CR=list(CRET.values())
LA=json.load(open('/home/claude/work/la_words_complete.json'))
law=[w for d in LA.values() for w in d['w']]; N=len(law)
kn=[w for _,x in D['Knossos'] for w in x]
ten=sum(any(re.match(r,w) for r in CR) for w in kn); allt=sum(istopo(w) or any(re.match(r,w) for r in CR) for w in kn); s=ten/allt
obs=sum(any(re.match(r,w) for r in CR) for w in law)
print('LA',N,'obs',obs,'share',ten,allt,round(s,3))
r=random.Random(7)
def resample(site,target=N,B=4000):
    Ds=D[site]; out=[]
    for _ in range(B):
        n=t=0
        while n<target:
            lab,x=r.choice(Ds); n+=len(x); t+=sum(istopo(w) for w in x)
        out.append(t*target/n)
    return np.array(out)
rng=np.random.default_rng(1); sb=rng.beta(ten+.5,allt-ten+.5,200000)
for site in ['Knossos','Pylos','Thebes','Mycenae']:
    ws=[w for _,x in D[site] for w in x]; n=len(ws); t=sum(istopo(w) for w in ws); e=t/n*N*s
    lam=rng.gamma(t+.5,1/n,200000)*N*sb; x=rng.poisson(lam); sim=resample(site)*s
    print(f'{site} n={n} t={t} per1000={1000*t/n:.0f} exp={e:.1f} IC={np.round(np.quantile(lam,[.025,.975]),1)} p5res={np.quantile(sim,.05):.1f} '
          + ' '.join(f'[{o}: {e/o:.1f}x P={float((x<=o).mean()):.4f}]' for o in (5,9,14)) + f' fullrate={t/n*N:.0f}')
# HT
ht=[w for k,d in LA.items() if k.startswith('HT') for w in d['w']]; oh=sum(any(re.match(r,w) for r in CR) for w in ht)
for site in ['Pylos','Mycenae']:
    ws=[w for _,x in D[site] for w in x]; n=len(ws); t=sum(istopo(w) for w in ws); e=t/n*len(ht)*s
    lam=rng.gamma(t+.5,1/n,200000)*len(ht)*sb; x=rng.poisson(lam)
    print(f'HT {len(ht)} obs {oh} vs {site}: exp {e:.1f} ratio3 {e/3:.1f} P3 {float((x<=3).mean()):.4f} ratio5 {e/5:.1f} P5 {float((x<=5).mean()):.4f} P10 {float((x<=10).mean()):.3f} ratio10 {e/10:.1f}')
# controllo senza correzione (local79b)
knt=collections.Counter(w for w in kn if istopo(w) or any(re.match(rx,w) for rx in CR)); KS=set(knt)
hits=[w for w in law if w in KS]
def mk(keys):
    tr=collections.defaultdict(list)
    for k in keys:
        q=('^',)+k+('$',)
        for a,b in zip(q,q[1:]): tr[a].append(b)
    return tr
def gen(tr,n,rr):
    for _ in range(3000):
        o=[];cur='^'
        while len(o)<=n:
            nx=rr.choice(tr[cur])
            if nx=='$': break
            o.append(nx);cur=nx
        if len(o)==n: return tuple(o)
    return tuple(o)
K=[tuple(w.split('-')) for w in law]; tr=mk(K); rr=random.Random(3); KSt={tuple(w.split('-')) for w in KS}
fk=np.array([sum(gen(tr,len(k),rr) in KSt for k in K) for _ in range(300)])
h3=[h for h in hits if h.count('-')>=2]; K3=[k for k in K if len(k)>=3]
fk3=np.array([sum(gen(tr,len(k),rr) in KSt for k in K3) for _ in range(300)])
print('Knossos toponym forms',len(KS),'identical Linear A words',len(hits),collections.Counter(hits).most_common(),'chance',round(fk.mean(),1),'+-',round(fk.std(),1))
print('3+ syllables',len(h3),collections.Counter(h3).most_common(),'chance',round(fk3.mean(),2))
