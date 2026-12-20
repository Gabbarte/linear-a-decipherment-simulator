import json,time
from f19_echo import *
out={}
for lang in ['jpn','fin','tur','hun','kat','ita','eus','ell','kor']:
    t=time.time(); W=nel_words(lang,'/home/claude/nel')
    out[lang]=Corpus(W).test(nperm=5000); print(lang,len(W),out[lang][1]['R'],out[lang][1]['p_excess'],'|',out[lang][2]['R'],out[lang][2]['p_excess'],round(time.time()-t),flush=True)
json.dump(out,open('res_step2.json','w'),indent=1)
