import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Punto 91: decifratore a sostituzione sillabica sulla Lineare B "allontanata" (mu), per dose di testo e bilingue simulato (k parole note).
import json,pickle,random,collections,numpy as np,sys,time
sys.path.insert(0,CODE)
from sim_core import *
from subdec import SubDec
LSJ=pickle.load(open(CODE+'/lsj_keys.pkl','rb'))
# nomi LGPN opzionali: le chiavi derivano da OCR di volumi sotto copyright e non sono nel repository (vedi README)
LG=pickle.load(open(CODE+'/lgpn_keys.pkl','rb'))['full'] if os.path.exists(CODE+'/lgpn_keys.pkl') else set()
KN=set(k for k in LSJ|LG if 3<=len(k)<=5); KNOWN=sorted(KN)
LB=[d for d in load_lb() if d['words']]; LA_TOK=sum(len(d['words']) for d in load_la())
LBk=[[k for k in (wkey(w) for w in d['words']) if k] for d in LB]
SYL=sorted(set(x for ws in LBk for k in ws for x in k)|set(x for k in KN for x in k)); CONS=sorted(set(c for c,v in SYL)); VOW='aeiou'
SK=set(x for k in KN for x in k)
def mutmap(mu,r):
    m={}
    for c,v in SYL:
        if r.random()<mu:
            m[(c,v)]=(c,r.choice([x for x in VOW if x!=v])) if r.random()<0.5 else (r.choice([x for x in CONS if x!=c]),v)
        else: m[(c,v)]=(c,v)
    return m
def one(mu,f,kbil,seed,identity=5.0):
    r=random.Random(seed); m=mutmap(mu,r)
    idx=list(range(len(LBk)));r.shuffle(idx);orig=set();n=0
    for i in idx:
        if n>=f*LA_TOK: break
        orig.update(k for k in LBk[i] if 3<=len(k)<=5); n+=len(LBk[i])
    orig=sorted(orig); lost=[tuple(m[x] for x in k) for k in orig]; back=dict(zip(lost,orig))
    gold=[(l,o) for l,o in zip(lost,orig) if o in KN]; r.shuffle(gold); seeds=gold[:kbil]
    SLo=set(x for w in lost for x in w)
    d=SubDec(sorted(set(lost)),KNOWN,SLo,SK,identity=identity); M=d.run(seed_pairs=seeds)
    mp=d.mapping()
    # verità: per ogni sillaba perduta, le sillabe originali che la producono (pesate per frequenza nel campione)
    freq=collections.Counter(x for w in lost for x in w); inv=collections.defaultdict(collections.Counter)
    for w in lost:
        for a,b in zip(w,back[w]): inv[a][b]+=1
    acc=sum(freq[a] for a in freq if mp.get(a)==inv[a].most_common(1)[0][0])/sum(freq.values())
    changed=[a for a in freq if inv[a].most_common(1)[0][0]!=a]
    accch=(sum(freq[a] for a in changed if mp.get(a)==inv[a].most_common(1)[0][0])/max(1,sum(freq[a] for a in changed)))
    # parole decifrate correttamente (abbinamento = parola greca giusta), tra quelle che hanno un corrispondente nel lessico
    seedset=set(w for w,_ in seeds); ok=sum(1 for w,kk,_,_ in M if back[w] in KN and kk==back[w] and w not in seedset)
    tot=sum(1 for w in lost if back[w] in KN and w not in seedset)
    return dict(acc=acc,acc_changed=accch,words_ok=ok,words_tot=tot,nlost=len(lost))
if __name__=='__main__':
    t=time.time(); print(one(0.3,1,0,1)); print('sec',time.time()-t)
