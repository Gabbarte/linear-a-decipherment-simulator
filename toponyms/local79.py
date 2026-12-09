import sys;sys.path.insert(0,'/home/claude/scripts')
from load import loadmap
import re,json,collections,random,math
import numpy as np
LB=loadmap('/home/claude/ext/linearb.xyz/LinearBInscriptions.js')
T=set(json.load(open('/home/claude/work/lb_topo_all.json'))['topo'])
# corrections: well-known toponyms mislabelled in the linearb.xyz lexicon
FIX={'pu-ro','pu-ri-jo','pu-ri-ja','a-mi-ni-so','a-mi-ni-so-de','pa-ki-ja-ne','pa-ki-ja-si','pa-ki-ja-pi','pa-ki-ja-na','pa-ki-ja-ni-ja',
     'ka-ra-do-ro','e-re-i','ti-ri-to','u-ta-no','u-ta-ni-jo','ko-no-si-ja','ko-no-si-jo','te-qa-i','te-qa-ja','te-qa-jo','te-qa-de','mu-ke-ne',
     'pi-*82','pe-to-no','me-ta-pa','a-pu2-we','a-ke-re-wa','ro-u-so','ri-jo','ti-mi-to-a-ke-e','ra-wa-ra-ta2','sa-ma-ra','a-si-ja-ti-ja',
     'e-ra-te-re-wa','e-ra-te-re-wa-pi','za-ma-e-wi-ja','e-sa-re-wi-ja','ku-pa-ri-so','ku-pa-ri-si-jo','a-ka-si-jo-ne'}
T|=FIX
def clean(w): return w.strip('[]?⸤⸥ ')
def isword(w): return re.fullmatch(r'[a-z0-9*]+(-[a-z0-9*]+)+',w)
def variants(w):
    o=[w]
    for s in ['-qe','-de','-pi','-te','-ja']:
        if w.endswith(s): o.append(w[:-len(s)])
    return o
def istopo(w): return any(x in T for x in variants(w))
CRET={'Knossos':r'^ko-no-s','Amnisos':r'^a-mi-ni-s','Kydonia':r'^ku-do-ni','Lyktos':r'^ru-ki-t','Phaistos':r'^pa-i-t',
   'Siteia':r'^se-to-i','Sybrita':r'^su-ki-ri-t','Tylissos':r'^tu-ri-s','Lato':r'^ra-to$|^ra-ti-j','Itanos':r'^u-ta-n'}
docs=collections.defaultdict(list)  # site -> list of (label, words)
for k,v in LB:
    s=v.get('site','')
    ws=[clean(w) for w in v.get('transliteratedWords',[])]; ws=[w for w in ws if isword(w)]
    if ws: docs[s].append(((v.get('label') or k),ws))
res={}
print('=== toponym density (linearb.xyz lexicon + corrections), per 1000 words')
for s in ['Knossos','Pylos','Thebes','Mycenae','Tiryns','Khania']:
    ws=[w for _,x in docs[s] for w in x]; n=len(ws); t=sum(istopo(w) for w in ws)
    res[s]=dict(n=n,topo=t,d=1000*t/max(n,1)); print(f'{s:8s} words {n:5d} toponyms {t:4d}  {1000*t/max(n,1):6.1f}')
kn=[w for _,x in docs['Knossos'] for w in x]
ten=sum(any(re.match(r,w) for r in CRET.values()) for w in kn)
alltopo=sum(istopo(w) or any(re.match(r,w) for r in CRET.values()) for w in kn)
s_kn=ten/alltopo
print(f'\nKnossos: 10 classical toponyms = {ten} of {alltopo} toponyms ({100*s_kn:.0f}%)')
LA=json.load(open('/home/claude/work/la_words.json'))
law=[w for d in LA.values() for w in d['w']]; NLA=len(law)
obs10=sum(any(re.match(r,w) for r in CRET.values()) for w in law)
print(f'LA words {NLA}, occurrences of the 10 toponyms {obs10}')
r=random.Random(7)
def resample(s,target=NLA,B=4000):
    D=docs[s]; out=[]
    for _ in range(B):
        n=0;t=0
        while n<target:
            lab,x=r.choice(D); n+=len(x); t+=sum(istopo(w) for w in x)
        out.append(t*target/n)
    return np.array(out)
print('\n=== expected in LA (recognisable toponyms), per reference archive')
for s in ['Knossos','Pylos','Thebes','Mycenae']:
    sim=resample(s)*s_kn
    lam=res[s]['d']/1000*NLA*s_kn
    p=(sim<=obs10).mean()
    res[s].update(exp=round(lam,1),q05=round(float(np.quantile(sim,0.05)),1),q01=round(float(np.quantile(sim,0.01)),1),p_le_obs=float(p))
    print(f'{s:8s} expected {lam:5.1f}  (resampling 5th perc. {np.quantile(sim,0.05):5.1f})  P(<= {obs10}) = {p:.4f}  ratio {lam/max(obs10,1):.1f}x')
json.dump(dict(res=res,s_kn=s_kn,ten=ten,alltopo=alltopo,NLA=NLA,obs=obs10),open('/home/claude/work/local79.json','w'))
