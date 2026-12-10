# Version 2: Linear A words of 2+ syllables, complete words only.
# lineara.xyz keeps the break mark (U+1076B) only in the Unicode layer ('words'), not in 'transliteratedWords';
# a word whose Unicode form carries it is a fragment and is excluded. The Knossos ivory sceptre (KN Zg 57-58) is excluded.
import sys;sys.path.insert(0,'/home/claude/scripts')
from load import loadmap
import re,json
BR='\U0001076b'
def norm(t): return '-'.join(p.replace('₂','2').replace('₃','3').lower() for p in t.split('-'))
LA=loadmap('/home/claude/ext/lineara.xyz/LinearAInscriptions.js')
tot=comp=0; out={}
for k,v in LA:
    if re.match(r'KN\s*Zg\s*5[78]',str(k).replace('KNZg','KN Zg')): continue
    keep=[]
    for raw,tl in zip(v.get('words',[]),v.get('transliteratedWords',[])):
        if not isinstance(tl,str): continue
        w=tl.strip('[]?⸤⸥ ')
        if not re.fullmatch(r'[A-Z₂₃*\d]+(-[A-Z₂₃*\d]+)+',w): continue
        tot+=1
        if isinstance(raw,str) and BR in raw: continue
        comp+=1; keep.append(norm(w))
    out[k]=dict(site=v.get('site',''),support=v.get('support',''),w=keep)
json.dump(out,open('/home/claude/work/la_words_complete.json','w'))
print('Linear A words (2+ syllables)',tot,'complete',comp,'fragments',tot-comp)
