# Script del punto 96 (8/12/2026): logogrammi come bilingue interno

Servono anche `subdec.py`, `grid_lib.py` e `succ.py` delle sezioni 5-7 (cartella `src/` di questo repository), in /home/claude/sim. Dati: clone sparse (solo `*.js`) di mwenge/linearb.xyz e mwenge/lineara.xyz in /home/claude/ext; per `la_logo.py` il corpus della Lineare A in /home/claude/la/corpus.json è costruito con `src/build_la_corpus.py` (attenzione: quello script non esclude lo scettro KN Zg 57-58; le sue tre voci non contengono parole sillabiche di due o più segni). Ordine: `logo.py` (candidate LB), `logo_count.py` (conteggi, intero corpus e dosi 1-4x), `la_logo.py` (Lineare A), `logo_sim.py` (decifratore; la sessione si è interrotta e la griglia è stata completata con `logo_sim_rest.py`), `logo_sum.py` (tabella).

## logo.py
```python
# Punto 96: logogrammi come bilingue interno. Estrazione "cieca" di coppie parola sillabica - logogramma dalla Lineare B.
# Tre canali: (A) adiacenza: la parola sta subito prima di un logogramma in quasi tutte le sue occorrenze;
# (B) legatura L+S: la parola che comincia con S e compare nei documenti con L; (C) abbreviazione/monogramma:
# sillabogramma usato come logogramma (SA, NI, KO...) o monogramma (ME±RI) -> parola che ne è lo sviluppo.
import json,re,collections,sys
sys.path.insert(0,'/home/claude/sim')
LBW=re.compile(r"^[a-z][a-z0-9₂₃]*(-[a-z0-9₂₃]+)+$")
MEAS=set('Z V T S M N P Q L O B X'.split())
def clean(t): return t.strip('[]?⸤⸥ ')
def is_logo(t): return bool(re.match(r"^(\*\d+[A-Z]*|[A-Z][A-Z0-9]*)([;:+±].*)?$",t)) and t not in MEAS and not t.startswith('sigillum')
def base(t): return re.split(r'[;:+]',t)[0]
def load_docs():
    s=open('/home/claude/ext/linearb.xyz/LinearBInscriptions.js',encoding='utf8').read()
    L=json.loads(s[s.index('['):s.rindex(']')+1]); out=[]
    for k,v in L:
        toks=[clean(t) for t in v.get('transliteratedWords',[])]; toks=[t for t in toks if t]
        lab=v.get('label',''); m=re.match(r'([A-Z]+)\s+([A-Z][a-z]?)',lab)
        out.append(dict(id=k,site=v.get('site',''),series=(m.group(1)+' '+m.group(2) if m else '?'),toks=toks))
    return out
def adjacency(D,min_n=2,min_frac=0.6):
    occ=collections.Counter(); nxt=collections.defaultdict(collections.Counter); docs=collections.defaultdict(set)
    for d in D:
        T=d['toks']
        for i,t in enumerate(T):
            if not LBW.match(t): continue
            occ[t]+=1
            j=i+1
            if j<len(T) and is_logo(T[j]): nxt[t][base(T[j])]+=1; docs[(t,base(T[j]))].add(d['id'])
    out=[]
    for w,c in nxt.items():
        L,n=c.most_common(1)[0]
        if n>=min_n and n/occ[w]>=min_frac: out.append(dict(w=w,L=L,n=n,occ=occ[w],ndoc=len(docs[(w,L)]),canale='A'))
    return out
def ligatures(D):
    # L+S con L logogramma e S sillaba: cerca parole che iniziano con S nei documenti dove compare L (o L+S)
    lig=collections.Counter(); docsL=collections.defaultdict(list)
    for d in D:
        for t in d['toks']:
            if is_logo(t):
                docsL[base(t)].append(d)
                for p in t.split('+')[1:]:
                    if re.fullmatch(r'[A-Z]+[0-9]?',p) and not re.fullmatch(r'[A-Z]+VAS',p): lig[(base(t),p.lower())]+=1
    out=[]
    for (L,S),n in lig.items():
        c=collections.Counter(t for d in {id(x):x for x in docsL[L]}.values() for t in d['toks'] if LBW.match(t) and t.split('-')[0]==S)
        if c:
            w,m=c.most_common(1)[0]
            if m>=1: out.append(dict(w=w,L=L,S=S,n=n,m=m,canale='B'))
    return out
def abbreviations(D):
    # sillabogrammi isolati usati come logogrammi (seguiti da numero o misura) e monogrammi A±B±C
    ab=collections.Counter(); docsS=collections.defaultdict(list)
    for d in D:
        T=d['toks']
        for i,t in enumerate(T):
            if '±' in t: ab[('MONO',t)]+=1; docsS[t].append(d)
            elif re.fullmatch(r'[A-Z]{1,2}[0-9]?',t) and t not in MEAS and i+1<len(T) and (T[i+1].isdigit() or T[i+1] in MEAS):
                ab[('ABBR',t)]+=1; docsS[t].append(d)
    out=[]
    for (kind,t),n in ab.items():
        if n<2: continue
        if kind=='MONO':
            w=t.lower().replace('±','-'); out.append(dict(w=w,L=t,n=n,canale='C-mono')); continue
        S=t.lower(); c=collections.Counter(x for d in {id(x):x for x in docsS[t]}.values() for x in d['toks'] if LBW.match(x) and x.split('-')[0]==S)
        if c: w,m=c.most_common(1)[0]; out.append(dict(w=w,L=t,n=n,m=m,canale='C-abbr'))
    return out
if __name__=='__main__':
    D=load_docs()
    A=adjacency(D); B=ligatures(D); C=abbreviations(D)
    json.dump(dict(A=A,B=B,C=C),open('logo_cand.json','w'),ensure_ascii=False,indent=0)
    print('A',len(A),'B',len(B),'C',len(C))
def entry_assoc(D,min_doc=2,min_frac=0.5):
    # canale A2: la parola sta nella stessa voce del logogramma (tra la cifra precedente e il logogramma)
    occ=collections.Counter(); co=collections.defaultdict(collections.Counter); dd=collections.defaultdict(set)
    for d in D:
        T=d['toks']; buf=[]
        for t in T:
            if LBW.match(t): occ[t]+=1; buf.append(t)
            elif is_logo(t):
                for w in set(buf): co[w][base(t)]+=1; dd[(w,base(t))].add(d['id'])
                buf=[]
            elif t.isdigit(): buf=[]
    out=[]
    for w,c in co.items():
        L,n=c.most_common(1)[0]
        if len(dd[(w,L)])>=min_doc and n/occ[w]>=min_frac: out.append(dict(w=w,L=L,n=n,occ=occ[w],ndoc=len(dd[(w,L)]),canale='A2'))
    return out
```

## logo_gold.py
```python
# Verità per il punto 96: parole micenee che nominano il referente del logogramma (S = stesso referente) o un suo
# iponimo/tipo stretto (H). Dal lessico miceneo standard (Docs², DMic). Tutto il resto conta come sbagliato.
# PICT = logogrammi pittografici (significato leggibile dal disegno, senza conoscere la lingua).
GOLD={
 'AES':{'ka-ko':'S'}, 'AUR':{'ku-ru-so':'S'},
 'ARM':{'to-ra-ka':'S','to-ra-ke':'S','to-ra-ko':'S'},
 'TUN':{'ki-to':'S','ki-to-ne':'S'},
 'TELA':{'pa-we-a':'S','pa-we-a2':'S','pa-wo':'S','te-pa':'H','tu-na-no':'H','ri-ta':'H'},
 'GAL':{'ko-ru':'S','ko-ru-to':'S','ko-ru-te':'S'},
 '*201VAS':{'ti-ri-po':'S','ti-ri-po-de':'S','ti-ri-po-di-ko':'H'},
 '*202VAS':{'di-pa':'S','di-pa-e':'S'}, '*214VAS':{'di-pa':'S','di-pa-e':'S'},
 '*210VAS':{'ka-ra-re-we':'S'}, '*212VAS':{'u-do-ro':'S'}, '*209VAS':{'a-pi-po-re-we':'S','a-po-re-we':'S'},
 '*204VAS':{'qe-to':'H'}, '*220':{'to-pe-za':'S','to-pe-zo':'S'},
 'ROTA':{'a-mo':'S','a-mo-ta':'S','a-mo-te':'S','wo-ka':'H'}, 'CUR':{'i-qi-ja':'S','a-mo-ta':'H','wo-ka':'H'},
 'EQU':{'i-qo':'S','i-qo-i':'S','po-ro':'H'},
 'OLE':{'e-ra-wo':'S','e-ra3-wo':'S','e-rai-wo':'S'}, 'OLIV':{'e-ra-wa':'S'},
 'VIN':{'wo-no':'S','wo-i-no':'S'}, 'ME±RI':{'me-ri':'S'}, 'ME':{'me-ri':'S'},
 'GRA':{'si-to':'S','pe-mo':'H','pe-ma':'H'}, 'HORD':{'ki-ri-ta':'S'},
 'CYP':{'ku-pa-ro':'S','ku-pa-ro2':'S'},
 'AROM':{'ko-ri-ja-do-no':'H','ko-ri-a2-da-na':'H','ku-pa-ro2':'H','ki-ta-no':'H','ma-ra-tu-wo':'H','ku-mi-no':'H','sa-sa-ma':'H','se-ri-no':'H','ka-na-ko':'H','mi-ta':'H'},
 'PE':{'mi-ta':'H'}, 'ARB':{'su-za':'H'}, 'NI':{'su-za':'H','su-ko':'H'},
 'PUG':{'pa-ka-na':'S','pi-ri-je':'H'}, 'HASTA':{'e-ke-a':'S'},
 'TU±RO2':{'tu-ro2':'S'}, 'A±RE±PA':{'a-re-pa':'S'}, 'KA±PO':{'ka-po':'S'}, 'DI±PTE':{'di-pte':'S','di-pte-ra':'S'},
 'SUS':{'si-a2-ro':'H'}, 'BOS':{'qo-o':'S','si-a2-ro':'H'},
}
PICT=set('VIR MUL OVIS BOS SUS CAP CERV EQU GRA HORD OLIV VIN ARB TELA TUN ARM GAL ROTA CUR PUG HASTA JAC *220'.split())|{l for l in GOLD if l.endswith('VAS')}
# nome greco "di riferimento" (grafia LB) per ogni logogramma a significato noto: è la parola che il decifratore
# metterebbe come traduzione. Per i logogrammi senza parola attestata uso una forma ricostruita.
CANON={'AES':'ka-ko','AUR':'ku-ru-so','ARM':'to-ra-ka','TUN':'ki-to','TELA':'pa-we-a','GAL':'ko-ru','*201VAS':'ti-ri-po',
 '*202VAS':'di-pa','*214VAS':'di-pa','*210VAS':'ka-ra-re-we','*212VAS':'u-do-ro','*209VAS':'a-pi-po-re-we','*220':'to-pe-za',
 'ROTA':'a-mo','CUR':'i-qi-ja','EQU':'i-qo','OLE':'e-ra-wo','OLIV':'e-ra-wa','VIN':'wo-no','GRA':'si-to','HORD':'ki-ri-ta',
 'CYP':'ku-pa-ro','AROM':'a-ro-ma','ARB':'de-de-re-a','PUG':'pa-ka-na','HASTA':'e-ke-a','SUS':'su-o','BOS':'qo-o',
 'VIR':'a-ne-ra','MUL':'ku-na-ke','OVIS':'o-wi-e','CAP':'a-i-ke','CERV':'e-ra-po','LANA':'e-ri-o','ME±RI':'me-ri','ME':'me-ri'}
def label(w,L):
    g=GOLD.get(L,{}).get(w)
    return g or '-'
```

## logo_count.py
```python
# Punto 96: quante coppie, quante giuste; intero corpus LB e campioni della taglia della Lineare A (1x = 1.099 parole)
import json,random,collections,sys
sys.path.insert(0,'/home/claude/sim')
from logo import *
from logo_gold import GOLD,PICT,label
def extract(D):
    P={}
    for x in adjacency(D)+entry_assoc(D)+ligatures(D)+abbreviations(D):
        k=(x['w'],x['L']); P.setdefault(k,[]).append(x['canale'])
    return P
def summarize(P):
    words=collections.defaultdict(set)
    for (w,L),ch in P.items(): words[w].add(L)
    lab={k:label(*k) for k in P}
    S=set(w for (w,L),l in lab.items() if l=='S'); H=set(w for (w,L),l in lab.items() if l=='H')-S
    Sp=set(w for (w,L),l in lab.items() if l=='S' and L in PICT); Hp=set(w for (w,L),l in lab.items() if l=='H' and L in PICT)-Sp
    return dict(coppie=len(P),parole=len(words),giuste=len(S),affini=len(H),giuste_pict=len(Sp),affini_pict=len(Hp),
                prec=(len(S)+len(H))/max(1,len(words)),S=sorted(S),H=sorted(H))
def top1(P,D):
    # regola cieca "una glossa per logogramma": la parola associata al logogramma nel maggior numero di documenti
    cnt=collections.Counter()
    for d in D:
        ws=set(t for t in d['toks'] if LBW.match(t)); ls=set(base(t) for t in d['toks'] if is_logo(t))
        for w in ws:
            for L in ls:
                if (w,L) in P: cnt[(w,L)]+=1
    best={}
    for (w,L),c in cnt.items():
        if c>best.get(L,(None,0))[1]: best[L]=(w,c)
    return {(w,L):P[(w,L)] for L,(w,c) in best.items()}
if __name__=='__main__':
    D=load_docs(); P=extract(D); s=summarize(P)
    print('INTERO CORPUS LB:',{k:v for k,v in s.items()})
    T=top1(P,D); st=summarize(T); print('TOP1 per logogramma:',{k:v for k,v in st.items() if k not in('S','H')})
    json.dump(dict(full=s,top1=st,top1_pairs=[[w,L,label(w,L)] for (w,L) in T]),open('logo_count.json','w'),ensure_ascii=False)
    tok=lambda d: sum(LBW.match(t) is not None for t in d['toks'])
    out=[]
    for f in (1,2,4):
        R=[]
        for s_ in range(20):
            r=random.Random(100+s_+f*1000); idx=list(range(len(D))); r.shuffle(idx); smp=[];n=0
            for i in idx:
                if n>=f*1099: break
                smp.append(D[i]); n+=tok(D[i])
            ss=summarize(extract(smp)); R.append(ss)
        m=lambda k: sum(x[k] for x in R)/len(R)
        row=dict(dose=f,**{k:round(m(k),2) for k in ('coppie','parole','giuste','affini','giuste_pict','affini_pict','prec')}); out.append(row); print(row,flush=True)
    json.dump(out,open('logo_count_dose.json','w'))
```

## la_logo.py
```python
# Punto 96 (c): stessa estrazione cieca sulla Lineare A (lineara.xyz, letture di Younger).
import json,re,collections,sys
sys.path.insert(0,'/home/claude/sim')
LAW=re.compile(r"^[A-Z][A-Z0-9₂₃]*(-[A-Z0-9₂₃]+)+$")
def clean(t): return t.strip().strip('[]?')
def is_logo(t):
    if not t or LAW.match(t) or '-' in t and not t.endswith('-VS'): return False
    return bool(re.match(r"^(\*\d+[A-Za-z]*|[A-Z][A-Z0-9₂₃]*[a-z]?)((\+|-VS).*)?$",t))
def base(t): return re.split(r'\+',t)[0]
def is_num(t): return bool(re.fullmatch(r'[0-9]+',t)) or bool(re.search(r'[⁄\U00010740-\U0001077F]',t))
def load():
    d=json.load(open('/home/claude/la/corpus.json'))
    return [dict(id=k,site=v.get('site',''),toks=[clean(t) for t in v['t'] if clean(t)]) for k,v in d.items()]
def adjacency(D,min_n=2,min_frac=0.6):
    occ=collections.Counter(); nxt=collections.defaultdict(collections.Counter); dd=collections.defaultdict(set)
    for d in D:
        T=[t for t in d['toks'] if t!='𐄁']
        for i,t in enumerate(T):
            if not LAW.match(t): continue
            occ[t]+=1
            if i+1<len(T) and is_logo(T[i+1]): nxt[t][base(T[i+1])]+=1; dd[(t,base(T[i+1]))].add(d['id'])
    return [dict(w=w,L=c.most_common(1)[0][0],n=c.most_common(1)[0][1],occ=occ[w],canale='A') for w,c in nxt.items()
            if c.most_common(1)[0][1]>=min_n and c.most_common(1)[0][1]/occ[w]>=min_frac]
def entry_assoc(D,min_doc=2,min_frac=0.5):
    occ=collections.Counter(); co=collections.defaultdict(collections.Counter); dd=collections.defaultdict(set)
    for d in D:
        buf=[]
        for t in d['toks']:
            if LAW.match(t): occ[t]+=1; buf.append(t)
            elif is_logo(t):
                for w in set(buf): co[w][base(t)]+=1; dd[(w,base(t))].add(d['id'])
                buf=[]
            elif is_num(t): buf=[]
    out=[]
    for w,c in co.items():
        L,n=c.most_common(1)[0]
        if len(dd[(w,L)])>=min_doc and n/occ[w]>=min_frac: out.append(dict(w=w,L=L,n=n,occ=occ[w],ndoc=len(dd[(w,L)]),canale='A2'))
    return out
def ligatures(D):
    lig=collections.Counter(); docsL=collections.defaultdict(dict)
    for d in D:
        for t in d['toks']:
            if is_logo(t) and '+' in t:
                for p in t.split('+')[1:]:
                    if re.fullmatch(r'[A-Z]+[0-9₂₃]?',p): lig[(base(t),p)]+=1; docsL[(base(t),p)][d['id']]=d
                docsL[base(t)][d['id']]=d
    out=[]
    for (L,S),n in lig.items():
        c=collections.Counter(t for d in docsL[L].values() for t in d['toks'] if LAW.match(t) and t.split('-')[0]==S)
        out.append(dict(w=(c.most_common(1)[0][0] if c else None),L=L,S=S,n=n,m=(c.most_common(1)[0][1] if c else 0),canale='B'))
    return out
def abbreviations(D):
    ab=collections.Counter(); docs=collections.defaultdict(dict)
    for d in D:
        T=[t for t in d['toks'] if t!='𐄁']
        for i,t in enumerate(T):
            if re.fullmatch(r'[A-Z]{1,2}[0-9₂₃]?',t) and i+1<len(T) and is_num(T[i+1]): ab[t]+=1; docs[t][d['id']]=d
    out=[]
    for S,n in ab.items():
        c=collections.Counter(x for d in docs[S].values() for x in d['toks'] if LAW.match(x) and x.split('-')[0]==S)
        out.append(dict(w=(c.most_common(1)[0][0] if c else None),L=S,n=n,m=(c.most_common(1)[0][1] if c else 0),canale='C-abbr'))
    return out
if __name__=='__main__':
    D=load(); A=adjacency(D); A2=entry_assoc(D); B=ligatures(D); C=abbreviations(D)
    P={}
    for x in A+A2+B+C:
        if x['w']: P.setdefault((x['w'],x['L']),[]).append(x['canale'])
    print('coppie',len(P),'parole',len(set(w for w,_ in P)))
    json.dump(dict(A=A,A2=A2,B=B,C=C,pairs=[[w,L,ch] for (w,L),ch in P.items()]),open('la_logo.json','w'),ensure_ascii=False)
```

## logo_sim.py
```python
# Punto 96 (b): le coppie parola-logogramma come bilingue per subdec, con validazione incrociata (punto 93).
import json,sys,random,collections,numpy as np,time
sys.path.insert(0,'/home/claude/sim')
import grid_lib as G
from succ import mutmap_struct
from subdec import SubDec
from logo import load_docs,LBW
from logo_count import extract,top1
from logo_gold import label,CANON
D=load_docs(); P=extract(D); T=top1(P,D)
def K(w): return G.wkey(w)
ALL=sorted(set(k for ws in G.LBk for k in ws if 3<=len(k)<=5))
def pairsets():
    orac=sorted(set((w,w) for (w,L) in P if label(w,L)=='S'))
    blind=sorted(set((w,CANON[L]) for (w,L) in T if L in CANON))
    return dict(oracolo=orac,cieco=blind)
PS=pairsets()
def run(kind,mu,pset,seed,hfrac=0.25,k_ref=None):
    r=random.Random(seed); m=(G.mutmap(mu,r) if kind=='casuale' else mutmap_struct(mu,r)) if mu>0 else {x:x for x in G.SYL}
    mut=lambda k: tuple(m.get(x,x) for x in k)
    back={}
    for o in ALL: back.setdefault(mut(o),o)
    lost=sorted(back)
    if pset=='rif':
        gold=[(l,back[l]) for l in lost if back[l] in G.KN and l!=back[l]]; r.shuffle(gold); pairs=gold[:k_ref]; truth={l:o for l,o in pairs}
        lab={l:'S' for l,_ in pairs}
    else:
        pairs=[];truth={};lab={}
        for w,t in PS[pset]:
            kw,kt=K(w),K(t)
            if not kw or not kt: continue
            l=mut(kw); pairs.append((l,kt)); truth[l]=kt; lab[l]='S' if kw==kt or label(w,[L for (ww,L) in P if ww==w][0])=='S' else '-'
    r2=random.Random(seed+1); r2.shuffle(pairs); h=max(1,int(round(len(pairs)*hfrac)))
    LS=set(lost); test=[p for p in pairs if p[0] in LS and 3<=len(p[1])<=5][:h]; tset=set(l for l,_ in test); train=[p for p in pairs if p[0] not in tset]
    KNOWN=sorted(set(G.KNOWN)|set(t for _,t in pairs if 3<=len(t)<=5))
    d=SubDec(lost,KNOWN,set(x for w in lost for x in w)|set(x for w,_ in pairs for x in w),G.SK|set(x for _,t in pairs for x in t))
    M=d.run(seed_pairs=train); best={w:kk for w,kk,_,_ in M}
    cv_ok=sum(best.get(l)==t for l,t in test); cv_ok_right=sum(best.get(l)==t for l,t in test if lab.get(l)=='S'); n_right=sum(lab.get(l)=='S' for l,_ in test)
    seedset=set(l for l,_ in train)
    ch=[l for l in lost if l not in seedset and back[l] in G.KN and l!=back[l]]
    rec=sum(best.get(l)==back[l] for l in ch)/max(1,len(ch))
    return dict(kind=kind,mu=mu,pset=pset,k=len(pairs),k_ref=k_ref,h=len(test),h_giuste=n_right,cv_ok=cv_ok,cv_ok_giuste=cv_ok_right,rec=rec,nch=len(ch))
if __name__=='__main__':
    out=[];t=time.time()
    x=run('casuale',0.0,'oracolo',9000); out.append(x); print('controllo mu=0',x,flush=True)
    for kind,mu in [('casuale',0.2),('casuale',0.4),('strutturato',0.2),('strutturato',0.4)]:
        for pset,kr in [('nessuno',0),('oracolo',None),('cieco',None),('rif',17),('rif',50)]:
            for s in range(3):
                x=run(kind,mu,'rif' if pset=='nessuno' else pset,9000+s*17+int(mu*100),k_ref=kr); x['pset']=pset
                out.append(x); json.dump(out,open('logo_sim.json','w'))
            print(kind,mu,pset,kr,[(o['cv_ok'],o['h'],o['h_giuste'],round(o['rec'],3)) for o in out[-3:]],round(time.time()-t),flush=True)
```

## logo_sim_rest.py
```python
import json,sys,time
from logo_sim import run
kind,mu=sys.argv[1],float(sys.argv[2]); psets=sys.argv[3].split(',')
out=json.load(open('logo_sim.json')); t=time.time()
for ps in psets:
    pset,kr={'nessuno':('nessuno',0),'oracolo':('oracolo',None),'cieco':('cieco',None),'rif17':('rif',17),'rif50':('rif',50)}[ps]
    for s in range(3):
        x=run(kind,mu,'rif' if pset=='nessuno' else pset,9000+s*17+int(mu*100),k_ref=kr); x['pset']=pset
        out.append(x); json.dump(out,open('logo_sim.json','w'))
    print(kind,mu,pset,kr,[(o['cv_ok'],o['h'],o['h_giuste'],round(o['rec'],3)) for o in out[-3:]],round(time.time()-t),flush=True)
```

## logo_sum.py
```python
import json,collections,numpy as np
X=json.load(open('logo_sim.json'))
G=collections.defaultdict(list)
for x in X:
    if x['mu']==0: continue
    G[(x['kind'],x['mu'],x['pset']+('' if x['pset']!='rif' else str(x['k_ref'])))].append(x)
for k,v in G.items():
    v2=[x for x in v if x['nch']>0]
    if not v2: continue
    print(k[0],k[1],k[2],'k=%d'%v2[0]['k'],'rec %.2f'%np.mean([x['rec'] for x in v2]),
          'CV %s/%d (giuste %.1f)'%('+'.join(str(x['cv_ok']) for x in v2),v2[0]['h'],np.mean([x['h_giuste'] for x in v2])),'escluse',len(v)-len(v2))
```
