import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Carica Lineare A e Lineare B come liste di documenti {id, site, series, words[]} (solo parole sillabiche 2+ sillabe)
import json,re,collections,sys
sys.path.insert(0,CODE)
LAW=re.compile(r"^[A-Z][A-Z0-9₂₃]*(-[A-Z0-9₂₃]+)+$")
LBW=re.compile(r"^[a-z][a-z0-9₂₃]*(-[a-z0-9₂₃]+)+$")
def load_la():
    d=json.load(open(DATA+'/la/corpus.json'));docs=[]
    for k,v in d.items():
        ws=[t for t in v['t'] if LAW.match(t) and '+' not in t]
        docs.append(dict(id=k,site=v.get('site',''),support=v.get('support',''),words=ws))
    return docs
def load_lb():
    s=open(DATA+'/ext/linearb.xyz/LinearBInscriptions.js',encoding='utf8').read()
    L=json.loads(s[s.index('['):s.rindex(']')+1]);docs=[]
    for k,v in L:
        ws=[t.strip('[]?') for t in v.get('transliteratedWords',[])]
        ws=[t for t in ws if LBW.match(t)]
        lab=v.get('label','');m=re.match(r'([A-Z]+)\s+([A-Z][a-z]?)',lab)
        docs.append(dict(id=k,site=v.get('site',''),series=(m.group(2) if m else '?'),label=lab,words=ws))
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
    for nm,D in (('LA',load_la()),('LB',load_lb())):
        nd=len(D); wd=[d for d in D if d['words']]; tok=sum(len(d['words']) for d in D)
        typ=len(set(w for d in D for w in d['words']))
        L=collections.Counter(len(w.split('-')) for d in D for w in d['words'])
        one=sum(len(d['words'])==1 for d in wd)
        print(nm,'doc',nd,'doc con parole',len(wd),'token',tok,'tipi',typ,'doc con 1 parola',one,'lunghezze',sorted(L.items()))
    D=load_lb();print(collections.Counter(d['site'] for d in D).most_common(6))
    print(collections.Counter((d['site'][:2],d['series']) for d in D if d['words']).most_common(25))
    pn,tp=lb_names();print('LB antroponimi',len(pn),'toponimi',len(tp))
