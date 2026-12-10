# Script F8 (9/12/2026) — economia simulata

Dati: mwenge/lineara.xyz e mwenge/linearb.xyz clonati in /home/claude/src/la e /home/claude/src/lb. Ordine: phase1.py, `runsim.py 30000 0`, valid.py, valid2.py, `fit2.py valid_py2.npy valid_kn.npy`. La versione di sim.py qui sotto è quella corretta per la copertura (v1: contributi con una sola merce ammessi, pool di individui fino a 20.000, di gruppi fino a 1.000); i priori della v0 non sono riportati qui. La stima per Hagia Triada non è stampata perché il modello non supera la validazione. Il corpus della Lineare A usato è solo Hagia Triada, tavolette: lo scettro non c'entra.

## load.py
```python
import json,re,collections
def _parse(path):
    s=open(path,encoding='utf8').read()
    s=s[s.index('new Map(')+8:]
    s=s[s.index('['):]
    s=re.sub(r',\s*([\]}])',r'\1',s)
    s=re.sub(r'\\u\{([0-9a-fA-F]+)\}',lambda m:chr(int(m.group(1),16)),s)
    L,_=json.JSONDecoder(strict=False).raw_decode(s)
    return L
def la(): return _parse('/home/claude/src/la/LinearAInscriptions.js')
def lb(): return _parse('/home/claude/src/lb/LinearBInscriptions.js')
```

## parse.py
```python
import re,collections,load
NUM=re.compile(r'^\d+$')
LAWORD=re.compile(r'^[A-Z][A-Z0-9₂₃*]*(-[A-Z0-9₂₃*]+)+$')
LBWORD=re.compile(r'^[a-z*][a-z0-9₂₃*]*(-[a-z0-9₂₃*]+)+$')
FRAC=re.compile(r'[⁄]|^[JEFKHLBDX]$|^≈')
LBUNITS={'T','V','Z','M','N','S','P','Q','L'}   # sottounita' metriche LB
LBNOISE={'[',']','mut.','vac.','vacat','inf.','sup.','/','vest.','⟦','⟧','⌞','⌟','•','deest','supra','lat.','\r','\xa0','v.↓','v.','qs','o','sup','inf','•~•','-'}
TOT={'LA':{'KU-RO','PO-TO-KU-RO'},'LB':{'to-so','to-sa','to-so-pa','to-sa-pa'}}
PEOPLE={'LA':{'VIR','MUL','VIR+[?]','VIR+KA','VIR+*313b'},'LB':{'VIR','MUL'}}
def toks(script,v):
    out=[]
    for t in v.get('transliteratedWords',[]):
        t=t.strip()
        if not t or t in LBNOISE or t in ('𐄁','—','\U0001076b'): continue
        if t=='\n': out.append(('NL',t));continue
        if NUM.match(t): out.append(('N',int(t)));continue
        if script=='LA':
            if FRAC.search(t): out.append(('F',t));continue
            if LAWORD.match(t) and '+' not in t: out.append(('W',t));continue
        else:
            if t in LBUNITS: out.append(('U',t));continue
            t2=t.strip('[]?')
            if LBWORD.match(t2): out.append(('W',t2));continue
            if re.fullmatch(r'[a-z0-9₂₃]+',t2): out.append(('S',t2));continue  # sillaba isolata
        if re.fullmatch(r'[A-Z][A-Z0-9₂₃]?',t) and script=='LA': out.append(('S',t));continue
        out.append(('L',t))   # logogramma / segno non sillabico
    return out
def entries(script,v):
    """divide il flusso in voci: ogni voce termina con un gruppo numerico (numero + frazioni/unita')"""
    T=toks(script,v);E=[];cur=[];i=0
    while i<len(T):
        k,x=T[i]
        if k=='N':
            q=x;i+=1
            while i<len(T) and T[i][0] in ('U','F','N') and not (T[i][0]=='N' and T[i-1][0]=='N'):
                if T[i][0]=='N': q=q  # cifra della sottounita': ignorata
                i+=1
            ws=[y for kk,y in cur if kk=='W'];ls=[y for kk,y in cur if kk in('L','S')]
            E.append(dict(words=ws,logos=ls,q=q,tot=any(w in TOT[script] for w in ws)))
            cur=[];continue
        if k!='NL': cur.append((k,x))
        i+=1
    return E
def corpus(script):
    if script=='LA':
        L=[(k,v) for k,v in load.la() if v.get('site')=='Haghia Triada' and v.get('support')=='Tablet']
    else:
        L=[(k,v) for k,v in load.lb() if v.get('site')=='Pylos']
    docs=[]
    for k,v in L:
        E=entries(script,v)
        lab=v.get('label','') or k
        m=re.match(r'PY\s+([A-Z][a-z]?)',lab)
        docs.append(dict(id=k,label=lab,series=m.group(1) if m else '',scribe=v.get('scribe',''),find=v.get('findspot',''),E=E))
    return docs
if __name__=='__main__':
    for s in ('LA','LB'):
        D=corpus(s);De=[d for d in D if d['E']]
        print(s,'doc',len(D),'con voci',len(De),'voci',sum(len(d['E']) for d in De))
```

## stats.py
```python
import numpy as np,collections
NAMES=['logEdoc','f1entry','fword','fq1','fq20','medlogq','sdlogq','ftot','hapax','rec3','logos_doc','fixedq','fpeople','f2words','fnoword_after']
def stats(docs,people):
    """docs: lista di liste di voci {words,logos,q,tot}"""
    D=[E for E in docs if E]
    n=np.array([len(E) for E in D]);Q=np.array([max(e['q'],1) for E in D for e in E if not e['tot']],float)
    allE=[e for E in D for e in E if not e['tot']]
    first=collections.defaultdict(set)
    for i,E in enumerate(D):
        for e in E:
            if e['words'] and not e['tot']: first[e['words'][0]].add(i)
    nd=np.array([len(s) for s in first.values()]) if first else np.array([1])
    fixed=[];na=[]
    for E in D:
        qs=[e['q'] for e in E if not e['tot']]
        if len(qs)>=3: fixed.append(collections.Counter(qs).most_common(1)[0][1]/len(qs)>=0.5)
        for a,b in zip(E,E[1:]):
            if a['words'] and not a['tot']: na.append(not b['words'])
    return np.array([
        np.log(n.mean()), (n==1).mean(),
        np.mean([bool(e['words']) for e in allE]), (Q==1).mean(), (Q>=20).mean(),
        np.median(np.log(Q)), np.log(Q).std(),
        np.mean([any(e['tot'] for e in E) for E in D]),
        (nd==1).mean(), (nd>=3).mean(),
        np.mean([len(set(l for e in E for l in e['logos'])) for E in D]),
        np.mean(fixed) if fixed else 0,
        np.mean([any(l in people for l in e['logos']) for e in allE]),
        np.mean([len(e['words'])>=2 for e in allE]),
        np.mean(na) if na else 0])
```

## phase1.py
```python
import parse,stats,numpy as np,collections,json
TYPES={'ind':'Ea Eb Ed En Eo Ep Eq Er Es Fr Fn Jn Qa Ae','grp':'Aa Ab Ac Ad An Aq','con':'Ma Mb Mn Na Ng Nn Un Vn','herd':'Cn Cc Cr','inv':'Sa Sh Ta Tn Va Ja La Ub'}
S2T={s:t for t,v in TYPES.items() for s in v.split()}
LA=[d for d in parse.corpus('LA') if d['E']];LB=[d for d in parse.corpus('LB') if d['E']]
sa=stats.stats([d['E'] for d in LA],parse.PEOPLE['LA'])
LBt=[d for d in LB if d['series'] in S2T]
sb=stats.stats([d['E'] for d in LBt],parse.PEOPLE['LB'])
print('Pilo tipati',len(LBt),'voci',sum(len(d['E']) for d in LBt),collections.Counter(S2T[d['series']] for d in LBt))
for t in TYPES:
    D=[d['E'] for d in LBt if S2T[d['series']]==t]
    print(t,np.round(stats.stats(D,parse.PEOPLE['LB']),2))
print('%-14s %7s %7s'%('stat','HT','Pilo'))
for n,a,b in zip(stats.NAMES,sa,sb): print('%-14s %7.3f %7.3f'%(n,a,b))
```

## sim.py
```python
import numpy as np
TY=['ind','grp','con','herd','inv']
def prior(rng):
    p=dict(mix=rng.dirichlet(np.ones(5)))
    for t,(lo,hi) in zip(TY,[(.5,6),(1,8),(1,8),(1,10),(.5,6)]): p['m_'+t]=rng.uniform(lo,hi)
    for t,(lo,hi) in zip(TY,[(0,1.5),(.5,2.5),(1,3),(2,4.5),(0,1.5)]):
        p['mu_'+t]=rng.uniform(lo,hi);p['s_'+t]=rng.uniform(.4,1.5)
    for t in TY: p['p2_'+t]=rng.uniform(0,.8); p['fix_'+t]=rng.uniform(0,.7) if t in('ind','grp','inv') else 0
    p.update(N_ind=np.exp(rng.uniform(np.log(100),np.log(20000))),a_ind=rng.uniform(0,1.2),
             N_grp=np.exp(rng.uniform(np.log(10),np.log(1000))),a_grp=rng.uniform(.5,1.5),
             N_obj=np.exp(rng.uniform(np.log(20),np.log(500))),a_obj=rng.uniform(.3,1.2),
             ppl=rng.uniform(0,1),plog=rng.uniform(0,1),lam_l=rng.uniform(0,3),kcom=rng.uniform(0,5),
             pnw=rng.uniform(.3,1),ptot=rng.uniform(0,.5),perr=rng.uniform(0,.5),
             pdrop=rng.uniform(0,.3),pdw=rng.uniform(0,.4),p1=rng.uniform(0,.6))
    return p
def zipf_sampler(rng,N,a):
    N=int(N);w=1/np.arange(1,N+1)**a;w/=w.sum();return lambda k=None: rng.choice(N,size=k,p=w)
def simulate(p,rng,target_docs=175):
    zi=zipf_sampler(rng,p['N_ind'],p['a_ind']);zg=zipf_sampler(rng,p['N_grp'],p['a_grp']);zo=zipf_sampler(rng,p['N_obj'],p['a_obj'])
    ratios=rng.uniform(.1,1,size=8)
    docs=[];types=rng.choice(5,size=target_docs,p=p['mix'])
    for ti in types:
        t=TY[ti]
        n=1 if rng.random()<p['p1'] else 1+rng.poisson(p['m_'+t])
        E=[];fixq=None
        if t in('ind','grp','inv') and rng.random()<p['fix_'+t]: fixq=max(1,int(round(np.exp(rng.normal(p['mu_'+t]*.5,.3)))))
        q=lambda: max(1,int(round(np.exp(rng.normal(p['mu_'+t],p['s_'+t])))))
        com='C%d'%rng.integers(6)
        if t=='con':
            k=min(8,1+rng.poisson(p['kcom']));npl=max(1,int(round(n/k)))
            for j in range(npl):
                base=q()
                for c in range(k):
                    w=['G%d'%zg()] if c==0 else ([] if rng.random()<p['pnw'] else ['K%d'%c])
                    E.append(dict(words=w,logos=['C%d'%c],q=max(1,int(round(base*(1 if c==0 else ratios[c])))),tot=False))
        else:
            for j in range(n):
                if t=='ind': w=['I%d'%zi()]+(['G%d'%zg()] if rng.random()<p['p2_ind'] else [])
                elif t=='grp': w=['G%d'%zg()]+(['I%d'%zi()] if rng.random()<p['p2_grp'] else [])
                elif t=='herd': w=['I%d'%zi()]+(['G%d'%zg()] if rng.random()<p['p2_herd'] else [])
                else: w=['O%d'%zo()]+(['A%d'%rng.integers(30)] if rng.random()<p['p2_inv'] else [])
                lg=[]
                if t=='grp' and rng.random()<p['ppl']: lg=['VIR']
                elif t=='inv': lg=['B%d'%rng.integers(int(p['N_obj']//3)+2)]
                elif t=='herd': lg=['H%d'%rng.integers(3)]
                elif j==0 or rng.random()<p['plog']: lg=[com]
                E.append(dict(words=w,logos=lg,q=fixq if fixq else q(),tot=False))
        # abbreviazioni / segni accessori
        for _ in range(rng.poisson(p['lam_l'])):
            if E: E[rng.integers(len(E))]['logos'].append('X%d'%rng.integers(40))
        # danni
        E=[e for e in E if rng.random()>p['pdrop']]
        for e in E:
            if e['words'] and rng.random()<p['pdw']: e['words']=[]
        if len(E)>=2 and rng.random()<p['ptot']:
            s=sum(e['q'] for e in E)
            if rng.random()<p['perr']: s=max(1,s+int(rng.choice([-10,-5,-1,1,5,10])))
            E.append(dict(words=['TOT'],logos=[],q=s,tot=True))
        docs.append(E)
    return docs,np.bincount(types,minlength=5)/len(types)
```

## runsim.py
```python
import sim,stats,numpy as np,sys,multiprocessing as mp,time
def one(seed):
    rng=np.random.default_rng(seed);p=sim.prior(rng);docs,mix=sim.simulate(p,rng)
    try: s=stats.stats(docs,{'VIR'})
    except Exception as e: return None
    return np.concatenate([s,mix,p['mix']])
if __name__=='__main__':
    N=int(sys.argv[1]);off=int(sys.argv[2]) if len(sys.argv)>2 else 0;t=time.time()
    with mp.Pool() as P: R=[r for r in P.map(one,range(off,off+N),chunksize=50) if r is not None]
    R=np.array(R);np.save('sims_%d.npy'%off,R);print(R.shape,time.time()-t,'s')
```

## valid.py
```python
import parse,stats,numpy as np,collections,phase1 as P1
from phase1 import S2T,LA,LBt,sa,sb
rng=np.random.default_rng(7)
TY=['ind','grp','con','herd','inv']
pools={t:[d['E'] for d in LBt if S2T[d['series']]==t] for t in TY}
def pseudo(n=175):
    while True:
        mix=rng.dirichlet(np.ones(5));c=rng.multinomial(n,mix)
        if all(c[i]<=len(pools[t]) for i,t in enumerate(TY)): break
    docs=[];[docs.extend(pools[t][j] for j in rng.choice(len(pools[t]),c[i],replace=False)) for i,t in enumerate(TY)]
    return stats.stats(docs,parse.PEOPLE['LB']),c/n
V=[pseudo() for _ in range(30)]
np.save('valid.npy',np.array([np.concatenate([s,m]) for s,m in V]))
np.save('obs.npy',np.array([sa,sb]))
```

## valid2.py
```python
import load,parse,stats,numpy as np,re,collections
from phase1 import S2T,LBt
TY=['ind','grp','con','herd','inv']
KT={'herd':'Da Db Dc Dd De Df Dg Dh Dk Dl Dm Dn Do Dp Dq Dv','grp':'Ag Ai Ak Am Ap As B Bg Bk Bo','con':'Ga Lc Mc Nc Np','inv':'Ld Ra Sc Sd Se Sf Sk So','ind':'E Fh Fp Fs Gg Od Og Uf'}
K2T={s:t for t,v in KT.items() for s in v.split()}
KN=[]
for k,v in load.lb():
    if v.get('site')!='Knossos': continue
    m=re.match(r'KN\s+([A-Z][a-z]?)\b',v.get('label',''));E=parse.entries('LB',v)
    if E and m and m.group(1) in K2T: KN.append((K2T[m.group(1)],E))
PY=[(S2T[d['series']],d['E']) for d in LBt]
def make(D,rng,n=175,N=30):
    pools={t:[E for tt,E in D if tt==t] for t in TY};out=[]
    for _ in range(N):
        while True:
            mix=rng.dirichlet(np.ones(5));c=rng.multinomial(n,mix)
            if all(c[i]<=len(pools[t]) for i,t in enumerate(TY)): break
        docs=[]
        for i,t in enumerate(TY): docs+= [pools[t][j] for j in rng.choice(len(pools[t]),c[i],replace=False)]
        out.append(np.concatenate([stats.stats(docs,parse.PEOPLE['LB']),c/n]))
    return np.array(out)
if __name__=='__main__':
    print('Cnosso doc per tipo',collections.Counter(t for t,E in KN))
    np.save('valid_py2.npy',make(PY,np.random.default_rng(11)))
    np.save('valid_kn.npy',make(KN,np.random.default_rng(12)))
```

## fit2.py
```python
import numpy as np,stats,glob,sys
from sklearn.ensemble import RandomForestRegressor
S=np.vstack([np.load(f) for f in sorted(glob.glob('sims_*.npy'))]);S=S[np.isfinite(S).all(1)]
X=S[:,:15];Y=S[:,15:20];O=np.load('obs.npy');TY=['ind','grp','con','herd','inv']
mu,sd=X.mean(0),X.std(0);Z=(X-mu)/sd
ref=[np.sort(np.sqrt(((Z-Z[i])**2).sum(1)))[1] for i in np.random.default_rng(0).choice(len(Z),300,replace=False)]
nn=lambda v: np.sqrt((((Z-(v-mu)/sd))**2).sum(1)).min()
print('NN sim mediana %.2f 95%% %.2f | HT %.2f Pilo %.2f'%(np.median(ref),np.quantile(ref,.95),nn(O[0]),nn(O[1])))
rf=RandomForestRegressor(500,min_samples_leaf=5,n_jobs=-1,random_state=0).fit(X,Y)
for f in sys.argv[1:]:
    V=np.load(f);Xv,Yv=V[:,:15],V[:,15:20];P=rf.predict(Xv)
    base=np.abs(Yv-Y.mean(0)).mean(0);err=np.abs(Yv-P).mean(0)
    print(f,'NN val mediana %.2f'%np.median([nn(v) for v in Xv]))
    ok=0
    for i,t in enumerate(TY):
        r=err[i]/base[i];ok+=r<=.5
        print('  %-5s MAE %.3f base %.3f rapporto %.2f corr %.2f'%(t,err[i],base[i],r,np.corrcoef(P[:,i],Yv[:,i])[0,1]))
    print('  tipi che passano (rapporto<=0,5):',ok,'/5')
```
