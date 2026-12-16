# F13 block 1: functioning control (Greek, Odyssey 19) and calibration (Basque, Finnish). Rules 1-3 of the protocol.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from f13_core import *
import time
t0=time.time()
C=json.load(open(os.path.join(RES,'corpus.json')))
k=lambda w:key(w)
S1=[k(w) for w,_ in C['S1']]; P=[k(w) for w,_ in C['P']]
S2=[k(t['w']) for t in C['tokens']]; S2=list(dict.fromkeys(S2))     # types, first-occurrence order
sets={'S1':S1,'S1+P':S1+P,'S2':S2}
LA,LAtok=load_side('LA'); LB,LBtok=load_side('LB')
TLA=Target(LA); TLB=Target(LB)
pLA=dist([s for w in LAtok for s in w]); pLB=dist([s for w in LBtok for s in w])
ody=odyssey19(); ody=[w for w in ody if w]
otypes=list(dict.fromkeys(w for w in ody if len(w)>=2)); OB=bins(otypes)
NK=nel_keys()
out=dict(n_LA_types=len(LA),n_LA_tokens=len(LAtok),n_LB_types=len(LB),n_LB_tokens=len(LBtok),
         ody_words=len(ody),ody_types_2plus=len(otypes),js_LA_LB=js(pLA,pLB))
print({k:v for k,v in out.items()},flush=True)
# (c) Greek: 1,000 samples of 237 syllables
rng=np.random.default_rng(1301)
D=[]; JA=[]; JB=[]
for _ in range(1000):
    q=dist(syl_sample(ody,C['syllables_LB'],rng)); a=js(q,pLA); b=js(q,pLB); JA.append(a); JB.append(b); D.append(b-a)
D=np.array(D)
out['greek_c']=dict(frac_D_neg=float((D<0).mean()),D_median=float(np.median(D)),JS_LA_median=float(np.median(JA)),JS_LB_median=float(np.median(JB)))
print('greek (c)',out['greek_c'],round(time.time()-t0),'s',flush=True)
# (a) power: Greek vs LB and vs LA; Basque and Finnish vs LA (calibration)
def power(B,prof,T,ns=200,nperm=999,seed=0):
    r=np.random.default_rng(seed); ps=[];hits=[]
    for _ in range(ns):
        ws=sample_profile(B,prof,r)
        if ws is None: return None
        o,m,p=perm_p(ws,T,nperm,r,'a'); ps.append(p); hits.append(o)
    ps=np.array(ps); return dict(power=float((ps<0.05).mean()),hits_mean=float(np.mean(hits)),p_median=float(np.median(ps)))
out['power']={}
for nm,ws in sets.items():
    prof=profile(ws); d={}
    d['greek_vs_LB']=power(OB,prof,TLB,seed=11)
    d['greek_vs_LA']=power(OB,prof,TLA,seed=12)
    for j,l in enumerate(['eus','fin']):
        d[f'{l}_vs_LA']=power(bins([w for w in NK[l] if len(w)>=2]),prof,TLA,seed=20+j)
    d['n']=len(prof); out['power'][nm]=d
    print(nm,d,round(time.time()-t0),'s',flush=True)
g=out['greek_c']; pw=out['power']
out['rule1_pass']=bool(g['frac_D_neg']>=0.95 and pw['S2']['greek_vs_LB']['power']>=0.5 and pw['S2']['greek_vs_LB']['power']>pw['S2']['greek_vs_LA']['power'])
out['rule1_c_part']=bool(g['frac_D_neg']>=0.95)
out['rule2_S1_informative']=bool(pw['S1']['greek_vs_LB']['power']>=0.2)
out['rule3_perm_calibrated']=bool(all(pw[s][f'{l}_vs_LA']['power']<=0.10 for s in pw for l in ('eus','fin')))
print('rules',out['rule1_pass'],out['rule1_c_part'],out['rule2_S1_informative'],out['rule3_perm_calibrated'])
json.dump(out,open(os.path.join(RES,'controls.json'),'w'),indent=1)
