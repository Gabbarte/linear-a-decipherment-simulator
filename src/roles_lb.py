import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Ruoli per posizione sulla Lineare B, con la stessa regola usata per la Lineare A (allang/roles.py):
# parola seguita da "1" -> persona; da numero >=2 o da logogramma -> ente/luogo. Variante B: anche "VIR/MUL 1" -> persona.
import json,re,collections
NUM=re.compile(r'^\d+$'); LOGO=re.compile(r'^[A-Z*][A-Z0-9*+:]*')
LBW=re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)+$")
def load_lb_tok():
    s=open(DATA+'/ext/linearb.xyz/LinearBInscriptions.js',encoding='utf8').read()
    L=json.loads(s[s.index('['):s.rindex(']')+1]);docs=[]
    for k,v in L:
        toks=[t for t in v.get('transliteratedWords',[]) if t not in ('/','•',',')]
        lab=v.get('label','');m=re.match(r'([A-Z]+)\s+([A-Z])([a-z]?)',lab)
        cls=m.group(2) if m else '?'
        lines=[[]]
        for t in toks:
            if t=='\n': lines.append([]); continue
            lines[-1].append(t.strip('[]?'))
        ws=[t for l in lines for t in l if LBW.match(t)]
        docs.append(dict(id=k,label=lab,cls=cls,site=v.get('site',''),lines=[l for l in lines if l],words=ws))
    return docs
def roles(docs,variant='A'):
    PN=collections.Counter();ENT=collections.Counter()
    for d in docs:
        for l in d['lines']:
            for i,t in enumerate(l):
                if not LBW.match(t): continue
                nx=l[i+1] if i+1<len(l) else None; nn=l[i+2] if i+2<len(l) else None
                if nx is None: continue
                if NUM.match(nx):
                    (PN if int(nx)==1 else ENT)[t]+=1
                elif LOGO.match(nx) and not LBW.match(nx):
                    if variant=='B' and nx in ('VIR','MUL') and nn=='1': PN[t]+=1
                    else: ENT[t]+=1
    r={}
    for w in set(PN)|set(ENT): r[w]='PN' if PN[w]>=ENT[w] else 'ENT'
    return r
if __name__=='__main__':
    import sys; sys.path.insert(0,CODE)
    from corpora import lb_names
    D=load_lb_tok(); pn,tp=lb_names()
    print('classi',collections.Counter(d['cls'] for d in D if d['words']).most_common())
    print('token per classe',sorted(((c,sum(len(d['words']) for d in D if d['cls']==c)) for c in set(d['cls'] for d in D)),key=lambda x:-x[1]))
    for var in 'AB':
        r=roles(D,var); P=[w for w,x in r.items() if x=='PN']; E=[w for w,x in r.items() if x=='ENT']
        print(var,'PN',len(P),'precisione (antroponimi lessico)',round(sum(w in pn for w in P)/len(P),2),
              '| ENT',len(E),'quota antroponimi',round(sum(w in pn for w in E)/len(E),2),'quota toponimi',round(sum(w in tp for w in E)/len(E),2),
              '| richiamo antroponimi',round(sum(w in P for w in pn)/len(pn),2))
