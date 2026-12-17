# F15 step 4 (K3): bits per word form b(l) in LB spelling, order-1 syllable Markov with end symbol, Laplace 0.5, 5-fold CV by concept
from u_common import *
import math,collections,statistics
def bits_by_len(forms,alpha=0.5,folds=5):
    A=sorted(set(s for k in forms for s in k)); V=len(A)+1   # + end symbol
    acc=collections.defaultdict(list)
    for f in range(folds):
        cnt=collections.defaultdict(collections.Counter)
        for i,k in enumerate(forms):
            if i%folds==f: continue
            q=('^',)+tuple(k)+('$',)
            for a,b in zip(q,q[1:]): cnt[a][b]+=1
        for i,k in enumerate(forms):
            if i%folds!=f: continue
            q=('^',)+tuple(k)+('$',); b=0.0
            for x,y in zip(q,q[1:]):
                c=cnt.get(x); a=c[y] if c else 0; t=sum(c.values()) if c else 0
                b-=math.log2((a+alpha)/(t+alpha*V))
            acc[min(len(k),5)].append(b)
    return {l:sum(v)/len(v) for l,v in sorted(acc.items())},{l:len(v) for l,v in sorted(acc.items())}
out={}
for l in NEL_LANGS:
    forms=[d[0] for d in text_nel(l)]; b,n=bits_by_len(forms); out[l]=dict(b=b,n=n)
med={L:statistics.median(out[l]['b'][L] for l in NEL_LANGS) for L in (2,3,4,5)}
out['median']=med; out['min']={L:min(out[l]['b'][L] for l in NEL_LANGS) for L in (2,3,4,5)}; out['max']={L:max(out[l]['b'][L] for l in NEL_LANGS) for L in (2,3,4,5)}
# side: Greek of Linear B (types of T_LB as a lexicon)
lbtypes=sorted(set(k for d in text_lb() for k in d)); out['LB_types']=dict(zip(('b','n'),bits_by_len(lbtypes)))
dump('bits_per_form.json',out)
for k in NEL_LANGS+['median','min','max']: print(k,{L:round(v,1) for L,v in (out[k]['b'] if 'b' in out[k] else out[k]).items()})
print('LB types',{L:round(v,1) for L,v in out['LB_types']['b'].items()})
