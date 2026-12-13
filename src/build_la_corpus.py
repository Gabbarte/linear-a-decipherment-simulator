# Costruisce DATA/la/corpus.json dal file LinearAInscriptions.js di lineara.xyz (mwenge/lineara.xyz, pubblico dominio)
import os,sys,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import DATA
src=os.path.join(DATA,'lineara.xyz','LinearAInscriptions.js')
s=open(src,encoding='utf8').read()
s=s[s.index('new Map(')+8:s.rindex(')')]
s=re.sub(r',\s*([\]}])',r'\1',s)
s=re.sub(r'\\u\{([0-9a-fA-F]+)\}',lambda m:chr(int(m.group(1),16)),s)  # escape JS \u{...}
L,_=json.JSONDecoder(strict=False).raw_decode(s)  # il file prosegue con altro codice JS dopo la mappa
# w = Unicode layer, aligned with t: only there lineara.xyz keeps the break mark U+1076B (defect D1 in Tsirkas 2026).
# The Knossos ivory sceptre (KN Zg 57-58, partial transcription) is excluded and never printed.
EXCLUDE={'KNZg57a','KNZg57b','KNZg58'}
out={k:dict(t=v.get('transliteratedWords',[]),w=v.get('words',[]),site=v.get('site',''),support=v.get('support',''),scribe=v.get('scribe','')) for k,v in L if k not in EXCLUDE}
os.makedirs(os.path.join(DATA,'la'),exist_ok=True)
json.dump(out,open(os.path.join(DATA,'la','corpus.json'),'w'),ensure_ascii=False)
print('documenti',len(out))
