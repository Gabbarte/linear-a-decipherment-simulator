# F13 block 2: Eteocretan observed values with both nulls; Dreros Greek; Holm. Protocol sections 2.3-2.7.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from f13_core import *
import time
t0=time.time(); s2=lambda k:'-'.join(c.lower()+v for c,v in k)
C=json.load(open(os.path.join(RES,'corpus.json')))
k=lambda w:key(w)
S1=[k(w) for w,_ in C['S1']]; P=[k(w) for w,_ in C['P']]
S2=list(dict.fromkeys(k(t['w']) for t in C['tokens']))
sets={'S1':S1,'S1+P':S1+P,'S2':S2}
LA,LAtok=load_side('LA'); LB,LBtok=load_side('LB'); TLA=Target(LA); TLB=Target(LB)
pLA=dist([s for w in LAtok for s in w]); pLB=dist([s for w in LBtok for s in w])
NK=nel_keys(); langs=sorted(NK)
out=dict(nel_languages=len(langs),sets={})
for nm,ws in sets.items():
    d={}
    for which in ('a','b'):
        rng=np.random.default_rng(100+(which=='b'))
        o,m,p=perm_p(ws,TLA,9999,rng,which)
        hits=[s2(w) for w in ws if len(w)>=(2 if which=='a' else 3) and (TLA.exact(w) if which=='a' else TLA.ed1(w))]
        oB,mB,pB=perm_p(ws,TLB,9999,np.random.default_rng(200+(which=='b')),which)
        hitsB=[s2(w) for w in ws if len(w)>=(2 if which=='a' else 3) and (TLB.exact(w) if which=='a' else TLB.ed1(w))]
        # generic-lexicon null: 100 samples per NEL language with the same length profile
        prof=[min(len(w),6) for w in ws if len(w)>=(2 if which=='a' else 3)]
        rl=np.random.default_rng(300+(which=='b')); lex=[]
        for l in langs:
            B=bins([w for w in NK[l] if len(w)>=2])
            for _ in range(100):
                smp=sample_profile(B,prof,rl)
                if smp is None: continue
                lex.append(count_a(smp,TLA) if which=='a' else count_b(smp,TLA))
        lex=np.array(lex); plex=(1+(lex>=o).sum())/(1+len(lex))
        d[which]=dict(n=len(prof),obs=o,hits=hits,perm_mean=m,p_perm=p,lex_mean=float(lex.mean()) if len(lex) else None,n_lex=int(len(lex)),p_lex=float(plex),
                      vs_LB=dict(obs=oB,hits=hitsB,perm_mean=mB,p_perm=pB))
        print(nm,which,{x:y for x,y in d[which].items()},round(time.time()-t0),'s',flush=True)
    out['sets'][nm]=d
# (c): whole Eteocretan text, 237 syllables
lat=[]
import csv as _csv
TEXT=[]
from f13_corpus_lib import latin
USE=set(C['records'])
for r in _csv.DictReader(open(os.environ.get('ECR_REPO','/home/claude/ext/Eteocretan')+'/exports/lines.csv',encoding='utf8')):
    if r['record_id'] in USE and r['partition']=='ecr': TEXT.append(re.sub(r'[^a-z]','',latin(r['text'])))
syl=[s for t in TEXT for s in key(t)]; assert len(syl)==C['syllables_LB']
pE=dist(syl); jA=js(pE,pLA); jB=js(pE,pLB)
rl=np.random.default_rng(400); J=[];DD=[]
for l in langs:
    ws=[w for w in NK[l] if w]
    for _ in range(100):
        o=list(ws); rl.shuffle(o); q=dist(syl_sample(o,len(syl),rl)); a=js(q,pLA); J.append(a); DD.append(js(q,pLB)-a)
J=np.array(J); DD=np.array(DD)
out['c']=dict(syllables=len(syl),JS_LA=jA,JS_LB=jB,D=jB-jA,p_lex=float((1+(J<=jA).sum())/(1+len(J))),panel_JS_LA_median=float(np.median(J)),
              panel_JS_LA_p05=float(np.percentile(J,5)),p_lex_D=float((1+(DD>=jB-jA).sum())/(1+len(DD))),panel_D_median=float(np.median(DD)))
# per-language mean JS, rank of Eteocretan
mean_l={l:float(J[i*100:(i+1)*100].mean()) for i,l in enumerate(langs)}
out['c']['rank_among_languages']=int(1+sum(v<jA for v in mean_l.values())); out['c']['closest_languages']=sorted(mean_l.items(),key=lambda x:x[1])[:5]
print('c',out['c'],flush=True)
# Dreros Greek (reported, no weight)
G=[key(w) for w in C['dreros_greek']]; gsyl=[s for w in G for s in w]; q=dist(gsyl)
out['dreros_greek']=dict(syllables=len(gsyl),JS_LA=js(q,pLA),JS_LB=js(q,pLB),
     a_vs_LB=perm_p(G,TLB,9999,np.random.default_rng(500),'a'),a_vs_LA=perm_p(G,TLA,9999,np.random.default_rng(501),'a'))
print('dreros greek',out['dreros_greek'])
pa=out['sets']['S1']['a']; pb=out['sets']['S1']['b']
prim=[max(pa['p_perm'],pa['p_lex']),max(pb['p_perm'],pb['p_lex']),out['c']['p_lex']]
out['holm_primary']=dict(zip(['a_S1','b_S1','c'],holm(prim)))
print('holm',out['holm_primary'],round(time.time()-t0),'s')
json.dump(out,open(os.path.join(RES,'main.json'),'w'),indent=1,ensure_ascii=False)
