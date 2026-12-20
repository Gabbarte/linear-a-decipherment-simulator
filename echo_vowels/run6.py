# EXPLORATORY: power to see vowel harmony at LA size (494 words), no-echo spelling, Turkish/Hungarian/Finnish.
import json
from run5 import key_noecho
from f19_echo import *
out={}
for lang in ['tur','hun','fin']:
    keys=[];seen=set()
    for r in csv.DictReader(open('/home/claude/nel/cldf/forms.csv',encoding='utf8')):
        if r['Language_ID']!=lang or r['Parameter_ID'] in seen: continue
        seen.add(r['Parameter_ID']); keys.append(key_noecho(r['Form']))
    W=words_from_keys(keys); rng=np.random.default_rng(SEED+7); ps=[]
    for k in range(300):
        idx=rng.choice(len(W),min(494,len(W)),replace=False)
        ps.append(Corpus([W[i] for i in idx]).test(nperm=500,seed=SEED+900+k)[2]['p_excess'])
    ps=np.array(ps); out[lang]=dict(power_p01=float((ps<0.01).mean()),power_p05=float((ps<0.05).mean())); print(lang,out[lang],flush=True)
json.dump(out,open('res_step6_exploratory.json','w'),indent=1)
