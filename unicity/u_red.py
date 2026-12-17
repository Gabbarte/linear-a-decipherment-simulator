# F15 step 3: redundancy D (bits per syllabic sign) = log2|A| - H_r; H_r from Markov (order 1, 2; CV by document) and compressors
from u_common import *
import math,bz2,lzma,random,collections
def markov_H(docs,n,alpha=0.5,folds=5):
    A=sorted(set(s for d in docs for k in d for s in k)); V=len(A); bits=0.0; N=0
    for f in range(folds):
        cnt=collections.defaultdict(collections.Counter)
        for i,d in enumerate(docs):
            if i%folds==f: continue
            for k in d:
                q=('^',)*n+tuple(k)
                for j in range(n,len(q)): cnt[q[j-n:j]][q[j]]+=1
        for i,d in enumerate(docs):
            if i%folds!=f: continue
            for k in d:
                q=('^',)*n+tuple(k)
                for j in range(n,len(q)):
                    c=cnt.get(q[j-n:j]); a=c[q[j]] if c else 0; t=sum(c.values()) if c else 0
                    bits-=math.log2((a+alpha)/(t+alpha*V)); N+=1
    return bits/N,V,N
def comp_H(docs):
    A=sorted(set(s for d in docs for k in d for s in k)); code={s:bytes([33+i]) for i,s in enumerate(A)}
    txt=b'\n'.join(b' '.join(b''.join(code[s] for s in k) for k in d) for d in docs); N=sum(len(k) for d in docs for k in d)
    z1=8*(len(bz2.compress(txt,9))-len(bz2.compress(b'',9)))/N
    z2=8*(len(lzma.compress(txt,preset=9|lzma.PRESET_EXTREME))-len(lzma.compress(b'',preset=9|lzma.PRESET_EXTREME)))/N
    return z1,z2
def red(docs):
    m1,V,N=markov_H(docs,1); m2,_,_=markov_H(docs,2); z1,z2=comp_H(docs); L=math.log2(V)
    return dict(A=V,syllables=N,log2A=L,H=dict(M1=m1,M2=m2,Z1=z1,Z2=z2),D=dict(M1=L-m1,M2=L-m2,Z1=L-z1,Z2=L-z2))
out={'LA':red(text_la()),'LB':red(text_lb())}
for l in NEL_LANGS: out['NEL_'+l]=red(text_nel(l))
# side: LB samples at 1x Linear A (1,099 tokens, all words as in the simulator dose), estimator bias on small texts
LBall=text_lb(False); r=random.Random(15); samp=[]
for s in range(10):
    idx=list(range(len(LBall))); r.shuffle(idx); dd=[]; n=0
    for i in idx:
        if n>=1099: break
        dd.append(LBall[i]); n+=len(LBall[i])
    samp.append(red(dd)['D'])
out['LB_1x_samples']={e:dict(mean=sum(x[e] for x in samp)/10,min=min(x[e] for x in samp),max=max(x[e] for x in samp)) for e in ('M1','M2','Z1','Z2')}
dump('redundancy.json',out)
for k,v in out.items():
    if 'D' in v: print(f"{k:10s} A={v['A']:3d} N={v['syllables']:6d} log2A={v['log2A']:.2f} "+' '.join(f"{e}:H={v['H'][e]:.2f}/D={v['D'][e]:.2f}" for e in v['D']))
    else: print(k,{e:round(x['mean'],2) for e,x in v.items()})
