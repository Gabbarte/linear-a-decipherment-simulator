# Script del filone F1 (punto 98, 8/12/2026 notte)

Dati: clone sparse (solo *.js) di mwenge/linearb.xyz (commit 84e0b00) e mwenge/lineara.xyz in /home/claude/ext; `load_f2.py` copiato come /home/claude/f2/load.py (esclude lo scettro). Moduli in /home/claude/f1. Ordine: eval.py (persone e luoghi contro la regola), eval2.py (parole comuni), eval3.py = eval2.py con le sole forme di 2+ sillabe, apply_la.py (Lineare A), apply_adm.py = apply_la.py sui soli documenti non Z.

## loadjs.py
```python
import json,re
def loadmap(path):
    s=open(path,encoding='utf8').read()
    a=s.index('new Map(')+len('new Map(')
    m=re.compile(r'\n\]\s*\);').search(s,a)
    body=s[a:m.start()+2].strip()
    body=re.sub(r'\\u\{([0-9a-fA-F]+)\}',lambda m:chr(int(m.group(1),16)),body)
    body=re.sub(r',\s*([\]}])',r'\1',body)
    return json.loads(body,strict=False)
```

## f1.py
```python
"""F1 - classificatore di ruoli (persona / luogo / parola comune) addestrato sulla Lineare B,
solo con variabili trasferibili alla Lineare A (contesto, numeri, logogrammi, frequenza, lunghezza)."""
import sys, re, json, math, random, collections
sys.path.insert(0, '/home/claude/f1'); sys.path.insert(0, '/home/claude/f2')
import numpy as np
from loadjs import loadmap
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier

# ---------- etichette dal lessico (correzioni di script-94) ----------
LX = loadmap('/home/claude/ext/linearb.xyz/lexicon.js')
FIX = {'pu-ro','pu-ri-jo','pu-ri-ja','a-mi-ni-so','a-mi-ni-so-de','pa-ki-ja-ne','pa-ki-ja-si','pa-ki-ja-pi','pa-ki-ja-na','pa-ki-ja-ni-ja',
 'ka-ra-do-ro','e-re-i','ti-ri-to','u-ta-no','u-ta-ni-jo','ko-no-si-ja','ko-no-si-jo','te-qa-i','te-qa-ja','te-qa-jo','te-qa-de','mu-ke-ne',
 'pi-*82','pe-to-no','me-ta-pa','a-pu2-we','a-ke-re-wa','ro-u-so','ri-jo','ti-mi-to-a-ke-e','ra-wa-ra-ta2','sa-ma-ra','a-si-ja-ti-ja',
 'e-ra-te-re-wa','e-ra-te-re-wa-pi','za-ma-e-wi-ja','e-sa-re-wi-ja','ku-pa-ri-so','ku-pa-ri-si-jo','a-ka-si-jo-ne'}
LAB = {}
for k, v in LX:
    tr = (v.get('transcription') or '').strip(); t = (v.get('translation') or '').lower()
    if not re.fullmatch(r'[a-z0-9*\-]+', tr) or not t: continue
    isp = 'personal' in t or 'anthroponym' in t or 'man’s name' in t or "man's name" in t
    isl = bool(re.search(r'place name|place/city|ethnic|topon|holy place|sanctuary', t)) and not re.search(r'goddess|god’s|god\'s', t)
    isg = bool(re.search(r'\bgod|goddess|theonym|month', t))
    if isp and isl: continue
    if isl: LAB[tr] = 'PLACE'
    elif isp: LAB[tr] = 'PERSON'
    elif isg: continue
    elif 'name' in t: continue
    else: LAB[tr] = 'COMMON'
for w in FIX: LAB[w] = 'PLACE'
def label(w):
    for x in [w] + [w[:-len(s)] for s in ['-qe', '-de', '-pi', '-te'] if w.endswith(s)]:
        if x in LAB: return LAB[x]
    return None

# ---------- tokenizzazione comune LB / LA ----------
SKIP = re.compile(r'^(?:\[|\]|mut\.|vac\.|inf\.|sup\.|vest\.|lat\.|v\.|v\.↓|v\.→|⟦|⟧|⌞|⌟|•|α|β|γ|δ|\xa0|𐝫+|—|𐄁|\?|,|\.)$')
NUMRE = re.compile(r'^[\d¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀-₉ ≈~\.]+$')
def tok_class(t, script):
    t = t.strip()
    if t in ('\n', '\r', '/', ''): return 'BRK'
    if SKIP.match(t): return None
    if NUMRE.match(t):
        try: return 'NUM1' if int(re.sub(r'\D', '', t) or 0) == 1 and re.fullmatch(r'\d+', t) else 'NUM'
        except Exception: return 'NUM'
    if re.match(r'^(VIR|MUL)', t): return 'LOGOP'
    if script == 'B':
        c = t.strip('[]?⸤⸥ ')
        if re.fullmatch(r'[a-z0-9*]+(-[a-z0-9*]+)*', c): return 'WORD'
        return 'LOGO'
    else:
        c = t.replace('₂', '2').replace('₃', '3').strip('[]?⸤⸥ ')
        parts = c.split('-')
        if all(re.fullmatch(r'(?:[KGTDPBMNRLSZJWQ]?[AEIOU][23]?|\*\d{2,3}[A-Z]?)', p) for p in parts):
            if len(parts) == 1 and re.match(r'^\*3\d\d', parts[0]) and parts[0] != '*301': return 'LOGO'
            return 'WORD'
        if re.search(r'𐝫|\[|\]', t): return None
        return 'LOGO'
def norm_word(t, script):
    c = t.strip('[]?⸤⸥ ').replace('₂', '2').replace('₃', '3')
    return c.lower()

def docs_from(script):
    out = []
    if script == 'B':
        for k, v in loadmap('/home/claude/ext/linearb.xyz/LinearBInscriptions.js'):
            out.append(dict(key=k, site=v.get('site', ''), toks=v.get('transliteratedWords', [])))
    else:
        from load import entries   # da F2: esclude KN Zg 57-58
        for e in entries(): out.append(dict(key=e['key'], site=e['site'], toks=e['toks']))
    res = []
    for d in out:
        seq = []
        for t in d['toks']:
            c = tok_class(t, script)
            if c is None: continue
            damaged = bool(re.search(r'[\[\]𐝫]', t)) or t.strip().startswith('-') or t.strip().endswith('-')
            seq.append((c, norm_word(t, script) if c == 'WORD' else t, damaged))
        d['seq'] = seq; res.append(d)
    return res

NEXT = ['NUM1', 'NUM', 'LOGOP', 'LOGO', 'WORD', 'BRK']
PREV = ['BRK', 'WORD', 'NUM', 'LOGO']
def occ_features(seq, i):
    nxt = seq[i + 1][0] if i + 1 < len(seq) else 'BRK'
    nx2 = seq[i + 2][0] if i + 2 < len(seq) else 'BRK'
    prv = seq[i - 1][0] if i > 0 else 'BRK'
    prv = {'NUM1': 'NUM', 'LOGOP': 'LOGO'}.get(prv, prv)
    # primo numero entro 3 token, prima di un'altra parola
    num = None
    for j in range(i + 1, min(i + 4, len(seq))):
        if seq[j][0] == 'WORD' or seq[j][0] == 'BRK': break
        if seq[j][0] in ('NUM', 'NUM1'): num = seq[j][0]; break
    return nxt, nx2, prv, num

def type_table(docs):
    """aggrega per tipo di parola; ritorna dict parola -> vettore e conteggi"""
    agg = collections.defaultdict(lambda: collections.Counter()); dset = collections.defaultdict(set)
    for d in docs:
        seq = d['seq']; first = True
        for i, (c, w, dmg) in enumerate(seq):
            if c != 'WORD':
                if c == 'BRK': pass
                continue
            if dmg: first = False; continue
            nxt, nx2, prv, num = occ_features(seq, i)
            a = agg[w]; a['n'] += 1; a['nx_' + nxt] += 1; a['pv_' + prv] += 1
            if nxt in ('LOGO', 'LOGOP'): a['nx2_' + nx2] += 1
            if num == 'NUM1': a['num1'] += 1
            elif num == 'NUM': a['numN'] += 1
            else: a['nonum'] += 1
            if first: a['docfirst'] += 1
            first = False
            dset[w].add(d['key'])
    return agg, dset

FEATS = ['nx_' + x for x in NEXT] + ['pv_' + x for x in PREV] + ['nx2_NUM1', 'nx2_NUM', 'num1', 'numN', 'nonum', 'docfirst']
def vec(w, a, nd, sylfeat=True):
    n = a['n']; v = [a[f] / n for f in FEATS]
    v += [math.log(n), math.log(nd), nd / n]
    L = len(w.split('-')); v += [int(L == k) for k in (1, 2, 3, 4)] + [int(L >= 5)]
    return v

def build(docs, labelled=True):
    agg, dset = type_table(docs); X = []; y = []; W = []
    for w, a in agg.items():
        lab = label(w) if labelled else None
        if labelled and lab is None: continue
        X.append(vec(w, a, len(dset[w]))); y.append(lab); W.append(w)
    return np.array(X), np.array(y), W, agg

def subsample(docs, target, rng):
    order = docs[:]; rng.shuffle(order); out = []; n = 0
    for d in order:
        k = sum(1 for c, w, dm in d['seq'] if c == 'WORD')
        if k == 0: continue
        out.append(d); n += k
        if n >= target: break
    return out

def rule_types(agg, variant='A'):
    """regola del punto 90 a livello di tipo: persona se la maggioranza delle occorrenze e' seguita da 1
    (variante B: anche VIR/MUL 1); ente/luogo se seguita da numero >=2 o logogramma"""
    per = set(); ent = set()
    for w, a in agg.items():
        p1 = a['nx_NUM1'] + (a['nx2_NUM1'] if variant == 'B' else 0)
        pe = a['nx_NUM'] + a['nx_LOGO'] + (a['nx_LOGOP'] if variant == 'A' else 0)
        if p1 > 0 and p1 >= pe: per.add(w)
        elif pe > 0: ent.add(w)
    return per, ent
```

## eval.py
```python
import sys,random,collections,json; sys.path.insert(0,'/home/claude/f1')
from f1 import *
B=docs_from('B'); A=docs_from('A')
NLA=sum(1 for d in A for c,w,dm in d['seq'] if c=='WORD' and not dm)
bysite=collections.defaultdict(list)
for d in B: bysite[d['site']].append(d)
print('LA word tokens',NLA,'| LB',{s:sum(1 for d in bysite[s] for c,w,dm in d['seq'] if c=='WORD') for s in ['Knossos','Pylos']})
print('labels',collections.Counter(LAB.values()))
rng=random.Random(11)
def train_set(site,reps=12,size=NLA):
    Xs=[];ys=[]
    for _ in range(reps):
        X,y,W,_=build(subsample(bysite[site],size,rng)); Xs.append(X); ys.append(y)
    return np.vstack(Xs),np.concatenate(ys)
def prec_at(scores,y,cls,k):
    if k==0: return float('nan')
    idx=np.argsort(-scores)[:k]; return float(np.mean(y[idx]==cls))
out={}
for tr,te in [('Pylos','Knossos'),('Knossos','Pylos')]:
    X,y=train_set(tr)
    models={'logreg':LogisticRegression(max_iter=3000,C=1.0),'gbm':GradientBoostingClassifier(n_estimators=200,max_depth=3,random_state=0)}
    for m in models.values(): m.fit(X,y)
    R=collections.defaultdict(list)
    for size,reps in [(NLA,40),(10**9,1)]:
        for _ in range(reps):
            sub=bysite[te] if size>10**8 else subsample(bysite[te],size,rng)
            Xt,yt,Wt,agg=build(sub)
            tag='full' if size>10**8 else 'LA'
            R[tag+'_base_P'].append(np.mean(yt=='PERSON')); R[tag+'_base_L'].append(np.mean(yt=='PLACE')); R[tag+'_base_C'].append(np.mean(yt=='COMMON'))
            for var in 'AB':
                per,ent=rule_types(agg,var)
                mp=np.array([w in per for w in Wt]); me=np.array([w in ent for w in Wt])
                kp,ke=int(mp.sum()),int(me.sum())
                R[f'{tag}_rule{var}_P'].append(np.mean(yt[mp]=='PERSON') if kp else np.nan)
                R[f'{tag}_rule{var}_L'].append(np.mean(yt[me]=='PLACE') if ke else np.nan)
                R[f'{tag}_k{var}'].append((kp,ke))
                for name,m in models.items():
                    pr=m.predict_proba(Xt); cl=list(m.classes_)
                    R[f'{tag}_{name}{var}_P'].append(prec_at(pr[:,cl.index('PERSON')],yt,'PERSON',kp))
                    R[f'{tag}_{name}{var}_L'].append(prec_at(pr[:,cl.index('PLACE')],yt,'PLACE',ke))
            k20=max(1,int(0.2*len(yt)))
            for name,m in models.items():
                pr=m.predict_proba(Xt); cl=list(m.classes_)
                R[f'{tag}_{name}_C@20%'].append(prec_at(pr[:,cl.index('COMMON')],yt,'COMMON',k20))
                R[f'{tag}_{name}_L@10%'].append(prec_at(pr[:,cl.index('PLACE')],yt,'PLACE',max(1,int(.1*len(yt)))))
                R[f'{tag}_{name}_P@20%'].append(prec_at(pr[:,cl.index('PERSON')],yt,'PERSON',k20))
            R[tag+'_ntypes'].append(len(yt))
    res={k:(round(float(np.nanmean([x for x in v])),3) if not isinstance(v[0],tuple) else tuple(np.mean(v,axis=0).round(1))) for k,v in R.items()}
    out[f'{tr}->{te}']=res
    print('\n###',tr,'->',te)
    for k,v in res.items(): print(' ',k,v)
json.dump(out,open('/home/claude/f1/eval1.json','w'),indent=1,default=str)
```

## eval2.py
```python
import sys,random,collections; sys.path.insert(0,'/home/claude/f1')
from f1 import *
B=docs_from('B'); A=docs_from('A')
NLA=sum(1 for d in A for c,w,dm in d['seq'] if c=='WORD' and not dm)
bysite=collections.defaultdict(list)
for d in B: bysite[d['site']].append(d)
rng=random.Random(5)
for tr,te in [('Pylos','Knossos'),('Knossos','Pylos')]:
    Xs=[];ys=[]
    for _ in range(12):
        X,y,W,_=build(subsample(bysite[tr],NLA,rng)); Xs.append(X); ys.append(y)
    m=LogisticRegression(max_iter=3000).fit(np.vstack(Xs),np.concatenate(ys)); cl=list(m.classes_)
    r=collections.defaultdict(list)
    for _ in range(40):
        Xt,yt,Wt,agg=build(subsample(bysite[te],NLA,rng))
        # regola banale per "parola comune": mai seguita da numero o logogramma
        rc=np.array([agg[w]['nonum']==agg[w]['n'] and agg[w]['nx_LOGO']+agg[w]['nx_LOGOP']==0 for w in Wt])
        k=int(rc.sum()); pc=m.predict_proba(Xt)[:,cl.index('COMMON')]
        r['base'].append(np.mean(yt=='COMMON')); r['ruleC'].append(np.mean(yt[rc]=='COMMON')); r['k'].append(k)
        r['clfC@k'].append(np.mean(yt[np.argsort(-pc)[:k]]=='COMMON'))
        k2=max(1,int(.1*len(yt))); r['clfC@10%'].append(np.mean(yt[np.argsort(-pc)[:k2]]=='COMMON'))
        # precisione della regola ristretta alle top-k2 parole piu' frequenti tra quelle della regola
        idx=[i for i in np.argsort(-Xt[:,len(FEATS)]) if rc[i]][:k2]; r['ruleC_freq@10%'].append(np.mean(yt[idx]=='COMMON'))
    print(tr,'->',te,{k:round(float(np.mean(v)),3) for k,v in r.items()})
```

## eval3.py
```python
import sys,random,collections; sys.path.insert(0,'/home/claude/f1')
from f1 import *
B=docs_from('B'); A=docs_from('A')
NLA=sum(1 for d in A for c,w,dm in d['seq'] if c=='WORD' and not dm)
bysite=collections.defaultdict(list)
for d in B: bysite[d['site']].append(d)
rng=random.Random(5)
for tr,te in [('Pylos','Knossos'),('Knossos','Pylos')]:
    Xs=[];ys=[]
    for _ in range(12):
        X,y,W,_=build(subsample(bysite[tr],NLA,rng)); kp=np.array(['-' in w for w in W]); Xs.append(X[kp]); ys.append(y[kp])
    m=LogisticRegression(max_iter=3000).fit(np.vstack(Xs),np.concatenate(ys)); cl=list(m.classes_)
    r=collections.defaultdict(list)
    for _ in range(40):
        Xt,yt,Wt,agg=build(subsample(bysite[te],NLA,rng)); keep=np.array(['-' in w for w in Wt]); Xt,yt,Wt=Xt[keep],yt[keep],[w for w,kk in zip(Wt,keep) if kk]
        rc=np.array([agg[w]['nonum']==agg[w]['n'] and agg[w]['nx_LOGO']+agg[w]['nx_LOGOP']==0 for w in Wt])
        k=int(rc.sum()); pc=m.predict_proba(Xt)[:,cl.index('COMMON')]
        r['base'].append(np.mean(yt=='COMMON')); r['ruleC'].append(np.mean(yt[rc]=='COMMON')); r['k'].append(k)
        r['clfC@k'].append(np.mean(yt[np.argsort(-pc)[:k]]=='COMMON'))
        k2=max(1,int(.1*len(yt))); r['clfC@10%'].append(np.mean(yt[np.argsort(-pc)[:k2]]=='COMMON'))
        idx=[i for i in np.argsort(-Xt[:,len(FEATS)]) if rc[i]][:k2]; r['ruleC_freq@10%'].append(np.mean(yt[idx]=='COMMON'))
    print(tr,'->',te,{k:round(float(np.mean(v)),3) for k,v in r.items()})
```

## apply_la.py
```python
import sys,random,collections,json; sys.path.insert(0,'/home/claude/f1')
from f1 import *
B=docs_from('B'); A=docs_from('A')
NLA=sum(1 for d in A for c,w,dm in d['seq'] if c=='WORD' and not dm)
bysite=collections.defaultdict(list)
for d in B: bysite[d['site']].append(d)
rng=random.Random(9); Xs=[];ys=[]
for s in ['Pylos','Knossos']:
    for _ in range(12):
        X,y,W,_=build(subsample(bysite[s],NLA,rng)); Xs.append(X); ys.append(y)
m=LogisticRegression(max_iter=3000).fit(np.vstack(Xs),np.concatenate(ys)); cl=list(m.classes_)
X,_,W,agg=build(A,labelled=False)
P=m.predict_proba(X); pc=P[:,cl.index('COMMON')]; pp=P[:,cl.index('PERSON')]; pl=P[:,cl.index('PLACE')]
order=np.argsort(-pc); k=max(1,int(.1*len(W)))
rows=[dict(w=W[i].upper(),pC=round(float(pc[i]),3),pP=round(float(pp[i]),3),pL=round(float(pl[i]),3),n=int(agg[W[i]]['n'])) for i in order]
json.dump(rows,open('/home/claude/f1/la_ranked.json','w'),ensure_ascii=False)
print('LA types',len(W),'top10%',k)
print(', '.join(f"{r['w']} {r['pC']:.2f} ({r['n']})" for r in rows[:k]))
# controlli: dove finiscono parole note
for w in ['KU-RO','PO-TO-KU-RO','KI-RO','SA-RA2','A-DU','KA-PA','PA-I-TO','SU-KI-RI-TA','DA-RE','A-SA-SA-RA-ME','KU-NI-SU','TE','KU-PA3-NU','SE-TO-I-JA']:
    for i,r in enumerate(rows):
        if r['w']==w: print(w,'rank',i+1,'/',len(rows),'pC',r['pC'],'pP',r['pP'],'pL',r['pL'],'n',r['n']); break
```
