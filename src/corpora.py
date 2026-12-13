import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Carica Lineare A e Lineare B come liste di documenti {id, site, series, words[]} (solo parole sillabiche 2+ sillabe)
import json,re,collections,sys
sys.path.insert(0,CODE)
LAW=re.compile(r"^[A-Z][A-Z0-9₂₃]*(-[A-Z0-9₂₃]+)+$")
LBW=re.compile(r"^[a-z][a-z0-9₂₃]*(-[a-z0-9₂₃]+)+$")
BR='\U0001076b'   # break mark of lineara.xyz, kept only in the Unicode layer 'words'
def _complete(flag):
    # complete-words-only option (F11, 13/12/2026): argument, or environment variable LA_COMPLETE_ONLY=1.
    # Default off: every figure published with the preprint was computed with fragments counted as words.
    return flag if flag is not None else os.environ.get('LA_COMPLETE_ONLY')=='1'
def load_la(complete=None):
    complete=_complete(complete)
    d=json.load(open(DATA+'/la/corpus.json'));docs=[]
    for k,v in d.items():
        if k.startswith(('KNZg57','KNZg58')): continue   # sceptre, excluded
        uni=v.get('w')
        if complete and uni is None: raise SystemExit('corpus.json has no Unicode layer: rebuild it with build_la_corpus.py')
        ws=[];frag=0
        for i,t in enumerate(v['t']):
            if not (isinstance(t,str) and LAW.match(t) and '+' not in t): continue
            broken=bool(uni) and i<len(uni) and isinstance(uni[i],str) and BR in uni[i]
            frag+=broken
            if complete and broken: continue
            ws.append(t)
        docs.append(dict(id=k,site=v.get('site',''),support=v.get('support',''),words=ws,fragments=frag))
    return docs
def load_lb(complete=None):
    complete=_complete(complete)
    s=open(DATA+'/ext/linearb.xyz/LinearBInscriptions.js',encoding='utf8').read()
    L=json.loads(s[s.index('['):s.rindex(']')+1]);docs=[]
    for k,v in L:
        toks=v.get('transliteratedWords',[]); ws=[];frag=0
        for i,t in enumerate(toks):
            if not isinstance(t,str): continue
            w=t.strip('[]?')
            if not LBW.match(w): continue
            # fragment: bracket inside the token, or ']' just before / '[' just after (linearb.xyz marks breaks as tokens)
            broken=('[' in t or ']' in t or (i>0 and toks[i-1]==']') or (i+1<len(toks) and toks[i+1]=='['))
            frag+=broken
            if complete and broken: continue
            ws.append(w)
        lab=v.get('label','');m=re.match(r'([A-Z]+)\s+([A-Z][a-z]?)',lab)
        docs.append(dict(id=k,site=v.get('site',''),series=(m.group(2) if m else '?'),label=lab,words=ws,fragments=frag))
    return docs
def lb_names():
    s=open(DATA+'/ext/linearb.xyz/lexicon.js',encoding='utf8').read(); L=json.loads(s[s.index('['):s.rindex(']')+1])
    pn=set();topo=set()
    for k,v in L:
        t=(v.get('transcription') or '').strip(); txt=(v.get('translation') or '')+' '+' '.join(map(str,v.get('interpretations',[])))
        if not re.fullmatch(r'[a-z]+(-[a-z0-9]+)+',t): continue
        if re.search(r"anthroponym|personal name|man.s name|woman.s name",txt,re.I): pn.add(t)
        if re.search(r"toponym|place.name",txt,re.I): topo.add(t)
    return pn,topo
if __name__=='__main__':
    for nm,D in (('LA',load_la(False)),('LA, complete words only',load_la(True)),('LB',load_lb(False)),('LB, complete words only',load_lb(True))):
        nd=len(D); wd=[d for d in D if d['words']]; tok=sum(len(d['words']) for d in D)
        typ=len(set(w for d in D for w in d['words']))
        L=collections.Counter(len(w.split('-')) for d in D for w in d['words'])
        one=sum(len(d['words'])==1 for d in wd)
        print(nm,'doc',nd,'doc con parole',len(wd),'token',tok,'tipi',typ,'doc con 1 parola',one,'lunghezze',sorted(L.items()))
    D=load_lb();print(collections.Counter(d['site'] for d in D).most_common(6))
    print(collections.Counter((d['site'][:2],d['series']) for d in D if d['words']).most_common(25))
    pn,tp=lb_names();print('LB antroponimi',len(pn),'toponimi',len(tp))
