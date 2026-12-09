import sys;sys.path.insert(0,'/home/claude/scripts')
from load import loadmap
import re,json,collections
LX=loadmap('/home/claude/ext/linearb.xyz/lexicon.js')
topo={};amb={}
for k,v in LX:
    tr=(v.get('transcription') or '').strip()
    t=(v.get('translation') or '').lower()
    if not re.fullmatch(r'[a-z0-9\-]+',tr) or '-' not in tr: continue
    if re.search(r'personal',t) and re.search(r'ethnic|place',t): amb[tr]=t; continue
    if re.search(r'place name|place/city|ethnic|topon|holy place|sanctuary',t) and not re.search(r'goddess|god’s|god\'s',t):
        topo[tr]=(v.get('greek') or '',t)
json.dump(dict(topo=topo,amb=amb),open('/home/claude/work/lb_topo_all.json','w'),ensure_ascii=False)
print(len(topo),len(amb))
