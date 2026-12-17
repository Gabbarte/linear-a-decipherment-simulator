# F15 (17/12/2026): Shannon's unicity distance for Linear A. Shared loaders and texts.
# Protocol: claude/lineare-a/f15-unicita.md (project), written before any number.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':  # fixed set/dict order (lesson of 13/12)
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
import json,re,csv
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'..','src'))
from config import DATA
from corpora import load_lb,BR
from sim_core import wkey
from conv import key
RES=os.path.join(HERE,'results'); os.makedirs(RES,exist_ok=True)
NEL=os.environ.get('NEL_CLDF','/home/claude/ext/northeuralex/cldf')
NEL_LANGS=['ita','fin','kaz','mal','jpn','kat','eus','arb','ckt','kal']   # fixed in the protocol, 10 families
COMP=re.compile(r'^(\*\d+[A-Z]*|[A-Z]+[0-9₂₃]*)$')
def la_tokens():
    """per document: list of (components, broken) for syllabic words of 2+ signs (no ligatures); sceptre excluded upstream"""
    d=json.load(open(DATA+'/la/corpus.json')); out=[]
    for k,v in d.items():
        if k.startswith(('KNZg57','KNZg58')): continue
        uni=v.get('w') or []; ws=[]
        for i,t in enumerate(v['t']):
            if not isinstance(t,str) or '+' in t: continue
            parts=t.split('-')
            if len(parts)<2 or not all(COMP.match(p) for p in parts): continue
            broken=i<len(uni) and isinstance(uni[i],str) and BR in uni[i]
            ws.append((parts,broken))
        out.append((k,ws))
    return out
def text_la():
    """T_LA: complete words, 2+ syllables, no *NNN, wkey keys; list of documents (lists of keys)"""
    docs=[]
    for k,ws in la_tokens():
        ks=[]
        for parts,br in ws:
            if br or any(p.startswith('*') for p in parts): continue
            kk=wkey('-'.join(parts).lower())
            if kk and len(kk)>=2: ks.append(kk)
        if ks: docs.append(ks)
    return docs
def text_lb(complete=True):
    docs=[]
    for d in load_lb(complete):
        ks=[kk for kk in (wkey(w) for w in d['words']) if kk and len(kk)>=2]
        if ks: docs.append(ks)
    return docs
def text_nel(lang):
    """first form per concept (as f12_core.build), conv.key ipa=True, keys of 2+ syllables; one 'document' per concept"""
    seen={};
    for r in csv.DictReader(open(f'{NEL}/forms.csv')):
        if r['Language_ID']!=lang or r['Parameter_ID'] in seen: continue
        seen[r['Parameter_ID']]=key(r['Segments'].replace(' ',''),ipa=True)
    return [[k] for k in seen.values() if len(k)>=2]
def dump(name,obj):
    json.dump(obj,open(os.path.join(RES,name),'w'),indent=1,ensure_ascii=False,sort_keys=True)
