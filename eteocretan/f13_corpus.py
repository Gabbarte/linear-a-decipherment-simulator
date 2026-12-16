# F13: Eteocretan corpus -> word sets S1 (division certain), P (probable), S2 (division uncertain), text for (c); Dreros Greek apart.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
import csv,re,json,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
HERE=os.path.dirname(os.path.abspath(__file__))
REPO=os.environ.get('LA_REPO','/home/claude/linear-a-decipherment-simulator')
sys.path.insert(0,os.path.join(REPO,'src'))
from conv import key
ECR=os.environ.get('ECR_REPO','/home/claude/ext/Eteocretan')   # hawkinsnick/Eteocretan v1.1.0, commit 307fea9
# one reading per inscription (same choice as point 78): Conway (BSA 8 and 10, public domain) for Praisos 1-3, es.wikipedia oldid 174295509 for the rest
USE={'ECR-DREROS-1-WIKIPEDIA-174295509','ECR-DREROS-2-WIKIPEDIA-174295509','ECR-PRAISOS-4-WIKIPEDIA-174295509',
     'ECR-PRAISOS-5-WIKIPEDIA-174295509','ECR-PRAISOS-6-WIKIPEDIA-174295509','ECR-PRAISOS-1-CONWAY-135',
     'ECR-PRAISOS-2-CONWAY-127-II','ECR-PRAISOS-3-CONWAY-117'}
from f13_corpus_lib import latin
LAC=re.compile(r'\[trace\]|vacat|vac\.?|[-.?]+')
def tokens(text):
    """split a line: divisors | · (certain), spaces (editorial), lacunae - . ? [trace] vac. Returns list of (word, left, right)
    where left/right is 'div' (interpunct), 'lac' (lacuna or trace), 'edge' (line start/end, intact), 'space' (editorial space)."""
    t=text.strip()
    parts=re.split(r'(\|\|?|·|\s+|\[trace\]|vacat|vac\.?|[-.?]+)',t)
    out=[];prev='edge';cur=None
    seq=[p for p in parts if p!='' ]
    items=[]
    for p in seq:
        if re.fullmatch(r'\|\|?|·',p): items.append(('S','div'))
        elif re.fullmatch(r'\s+',p): items.append(('S','space'))
        elif re.fullmatch(r'\[trace\]|vacat|vac\.?',p): items.append(('S','vac' if p.startswith('vac') else 'lac'))
        elif re.fullmatch(r'[-.?]+',p): items.append(('S','lac'))
        else: items.append(('W',p))
    for i,(k,v) in enumerate(items):
        if k!='W': continue
        L=items[i-1][1] if i>0 else 'edge'; R=items[i+1][1] if i+1<len(items) else 'edge'
        # a separator pair 'space'+'vac' counts as vac
        if R=='space' and i+2<len(items) and items[i+2][1]=='vac': R='vac'
        if L=='space' and i>1 and items[i-2][1] in ('lac',): L='lac'
        out.append((v,L,R))
    return out
rows=[r for r in csv.DictReader(open(f'{ECR}/exports/lines.csv',encoding='utf8')) if r['record_id'] in USE]
S1=[];P=[];S2=[];TEXT=[];GRC=[];meta=[]
for r in rows:
    lat=latin(r['text'])
    if r['partition']=='grc':
        GRC+= [re.sub(r'[^a-z]','',s) for s in re.split(r'[-.?|\s]+',lat) if re.sub(r'[^a-z]','',s)]
        continue
    for w,L,R in tokens(lat.replace('[trace]','[trace]')):
        w=re.sub(r'[^a-z]','',w)
        if not w: continue
        meta.append(dict(rec=r['record_id'],line=r['line_label'],w=w,L=L,R=R))
        S2.append(w)
        if L=='div' and R=='div': S1.append(w)
        elif (L=='div' and R in ('edge','vac')) or (R=='div' and L in ('edge',)): P.append(w)
    TEXT.append(re.sub(r'[^a-z]','',lat))
k=lambda w:key(w)
info=dict(source='hawkinsnick/Eteocretan v1.1.0 commit 307fea9 exports/lines.csv',records=sorted(USE),
  n_inscriptions=len(set(r['record_id'] for r in rows)),
  letters=sum(len(t) for t in TEXT), syllables_LB=sum(len(key(t)) for t in TEXT),
  S1=[(w,'-'.join(c.lower()+v for c,v in k(w))) for w in S1],
  P=[(w,'-'.join(c.lower()+v for c,v in k(w))) for w in P],
  S2_tokens=len(S2), S2_types=len(set(S2)), S2_2syl_types=len({w for w in S2 if len(k(w))>=2}),
  dreros_greek=GRC, tokens=meta)
json.dump(info,open(os.path.join(HERE,'results','corpus.json'),'w'),ensure_ascii=False,indent=1)
for x in ('n_inscriptions','letters','syllables_LB','S1','P','S2_tokens','S2_types','S2_2syl_types','dreros_greek'): print(x,info[x])
