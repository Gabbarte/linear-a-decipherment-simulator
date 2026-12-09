import sys;sys.path.insert(0,'/home/claude/scripts')
from load import loadmap
import re,json,collections
# Usage: la_words.py [include_sceptre]  -- by default the Knossos ivory sceptre (KN Zg 57-58) is excluded
INCL=len(sys.argv)>1
LA=loadmap('/home/claude/ext/lineara.xyz/LinearAInscriptions.js')
def norm(t): return '-'.join(p.replace('₂','2').replace('₃','3').lower() for p in t.split('-'))
out={};skipped=0
for k,v in LA:
    if not INCL and re.match(r'KN\s*Zg\s*5[78]',str(k).replace('KNZg','KN Zg')):
        skipped+=1; continue
    ws=[w.strip('[]?⸤⸥ ') for w in v.get('transliteratedWords',[])]
    ws=[norm(w) for w in ws if re.fullmatch(r'[A-Z₂₃*\d]+(-[A-Z₂₃*\d]+)+',w)]
    out[k]=dict(site=v.get('site',''),support=v.get('support',''),w=ws)
json.dump(out,open('/home/claude/work/la_words.json','w'))
tot=sum(len(d['w']) for d in out.values())
print('docs',len(out),'words',tot,'excluded sceptre entries',skipped)
