import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Nucleo del simulatore: chiavi sillabiche, modello di Markov, p-value esatto (Poisson-binomiale), campionatore
import re,random,collections,pickle,numpy as np,sys
sys.path.insert(0,CODE); sys.path.insert(0,CODE)
from corpora import load_la,load_lb,lb_names
from conv import la_key
CMAP={'q':'K','z':'S','pt':'T','dw':'D','nw':'N','tw':'T','tj':'T','rj':'R','pj':'P','sw':'S','kw':'K','ts':'S','j':'J','w':'W'}
def syl(s):
    s=re.sub(r'[0-9₂₃]','',s.lower()); v=s[-1]; c=s[:-1]
    if v not in 'aeiou': return None
    if c=='': return ('',v)
    c=CMAP.get(c,c[0]); c=CMAP.get(c,c.upper())
    return (c,v)
def wkey(w):
    out=[]
    for p in w.split('-'):
        if not p: return None
        if p[-1]=='i' and len(p)>=2 and p[-2] in 'aeou' and len(p)<=2: out+= [('',p[0]),('','i')]; continue  # ai, au
        k=syl(p)
        if k is None: return None
        out.append(k)
    return tuple(out)
class Markov:
    def __init__(s,keys):
        t=collections.defaultdict(collections.Counter)
        for k in keys:
            q=('^',)+k+('$',)
            for a,b in zip(q,q[1:]): t[a][b]+=1
        s.t={a:(list(c),np.array(list(c.values()),float)/sum(c.values())) for a,c in t.items()}
    def gen(s,n,r):
        for _ in range(200):
            o=[];cur='^'
            while True:
                it,pp=s.t[cur]; nx=it[r.choice(len(it),p=pp)]
                if nx=='$' or len(o)>n: break
                o.append(nx);cur=nx
            if len(o)==n: return tuple(o)
        return None
def hitprob(model,S,lengths,N=20000,seed=1):
    """q[L] = probabilità che una parola finta di lunghezza L cada nel bersaglio S"""
    r=np.random.default_rng(seed);q={}
    for L in lengths:
        h=0;n=0
        for _ in range(N):
            f=model.gen(L,r)
            if f is None: continue
            n+=1;h+=f in S
        q[L]=(h+0.5)/(n+1)
    return q
def pb_pvalue(qs,k):
    """P(X>=k) con X somma di Bernoulli(qs)"""
    dist=np.zeros(len(qs)+2);dist[0]=1
    for q in qs:
        dist[1:]=dist[1:]*(1-q)+dist[:-1]*q; dist[0]*=(1-q)
    return float(dist[k:].sum()), float(sum(qs))
def sample_docs(docs,target_tokens,r,weights=None):
    idx=list(range(len(docs))); r.shuffle(idx); out=[];n=0
    for i in idx:
        if n>=target_tokens: break
        out.append(docs[i]);n+=len(docs[i]['words'])
    return out
