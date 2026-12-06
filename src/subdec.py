import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Decifratore a sostituzione sillabica (hard-EM, parole della stessa lunghezza, niente inserzioni/cancellazioni).
# Famiglia Knight/Snyder: impara P(sillaba nota | sillaba perduta) accoppiando parole perdute e parole del lessico noto.
import numpy as np,collections
class SubDec:
    def __init__(s,lost,known,syl_lost,syl_known,identity=5.0,smooth=0.1):
        s.SL=sorted(syl_lost); s.SK=sorted(syl_known); s.il={x:i for i,x in enumerate(s.SL)}; s.ik={x:i for i,x in enumerate(s.SK)}
        s.lost=lost; s.byL={}
        for L in sorted(set(len(w) for w in lost)):
            kw=[k for k in known if len(k)==L]
            if kw: s.byL[L]=(kw,np.array([[s.ik[x] for x in k] for k in kw]))
        s.prior=np.full((len(s.SL),len(s.SK)),smooth)
        if identity:
            for a,i in s.il.items():
                if a in s.ik: s.prior[i,s.ik[a]]+=identity
        s.set_counts(np.zeros_like(s.prior))
    def set_counts(s,C):
        P=s.prior+C; s.logP=np.log(P/P.sum(1,keepdims=True))
    def best(s):
        out=[]
        for L,(kw,K) in s.byL.items():
            ws=[w for w in s.lost if len(w)==L]
            if not ws: continue
            A=np.array([[s.il[x] for x in w] for w in ws])
            S=np.zeros((len(ws),len(kw)))
            for p in range(L): S+=s.logP[A[:,p]][:,K[:,p]]
            S/=L
            top2=np.argpartition(-S,1,axis=1)[:,:2] if S.shape[1]>1 else np.zeros((len(ws),2),int)
            for i,w in enumerate(ws):
                a,b=top2[i]; 
                if S[i,b]>S[i,a]: a,b=b,a
                out.append((w,kw[a],S[i,a],S[i,a]-S[i,b]))
        return out
    def run(s,rounds=6,frac0=0.1,seed_pairs=(),seed_w=3.0):
        for r in range(rounds):
            M=s.best(); M.sort(key=lambda x:-x[3])
            k=int(len(M)*min(1,frac0*(r+1)))
            C=np.zeros_like(s.prior)
            for w,kk,_,_ in M[:k]:
                for a,b in zip(w,kk): C[s.il[a],s.ik[b]]+=1
            for w,kk in seed_pairs:
                for a,b in zip(w,kk): C[s.il[a],s.ik[b]]+=seed_w
            s.set_counts(C)
        return s.best()
    def mapping(s):
        return {a:s.SK[int(np.argmax(s.logP[i]))] for a,i in s.il.items()}
