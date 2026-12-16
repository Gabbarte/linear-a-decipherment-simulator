# F13, EXPLORATORY (after the protocol, no weight in the decision): does the Greek control regain power if the key imitates
# two Linear B spelling rules that conv.key lacks? (1) -i of a diphthong omitted before a consonant or at the end (po-me);
# (2) glide between vowels: i+V -> i-jV, u+V -> u-wV (i-je-re-u, ku-wa-no). Applied to the Greek side only, then also to Eteocretan.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from f13_core import *
s2=lambda k:'-'.join(c.lower()+v for c,v in k)
def lbplus(k):
    k=list(k); out=[]
    for i,(c,v) in enumerate(k):
        if c=='' and out:
            pv=out[-1][1]; nxt=k[i+1] if i+1<len(k) else None
            if v=='i' and pv in 'aeo' and (nxt is None or nxt[0]!=''): continue      # rule 1
            if pv=='i': c='J'
            elif pv=='u': c='W'
        out.append((c,v))
    return tuple(out)
test={'ποιμήν':'po-me','ἱερεύς':'i-je-re-u','κύανος':'ku-wa-no','τρίπους':'ti-ri-po','δοῦλος':'do-e-ro'}
for g,m in test.items(): print(g, s2(lbplus(key(latin(g)))), m)
LA,_=load_side('LA'); LB,_=load_side('LB'); TLA=Target(LA); TLB=Target(LB)
ody=[lbplus(w) for w in odyssey19() if w]; ot=list(dict.fromkeys(w for w in ody if len(w)>=2)); OB=bins(ot)
print('Odyssey types 2+ exact in LB:',sum(w in LB for w in ot),'of',len(ot))
C=json.load(open(os.path.join(RES,'corpus.json')))
S2=list(dict.fromkeys(key(t['w']) for t in C['tokens'])); prof=profile(S2)
out={}
for nm,T in (('greek_vs_LB',TLB),('greek_vs_LA',TLA)):
    r=np.random.default_rng(31); ps=[]
    for _ in range(200):
        ps.append(perm_p(sample_profile(OB,prof,r),T,999,r,'a')[2])
    out[nm]=float((np.array(ps)<0.05).mean()); print('S2 profile, conv+LB rules',nm,'power',out[nm],flush=True)
E=[lbplus(w) for w in S2]
for nm,T in (('ecr_S2_a_vs_LA',TLA),('ecr_S2_b_vs_LA',TLA)):
    o,m,p=perm_p(E,T,9999,np.random.default_rng(32),'a' if '_a_' in nm else 'b'); out[nm]=dict(obs=o,perm_mean=m,p_perm=p); print(nm,out[nm])
json.dump(out,open(os.path.join(RES,'explore_lbplus.json'),'w'),indent=1)
