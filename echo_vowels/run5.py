# EXPLORATORY, added after the main results (not in the pre-registered protocol): same lexicons with clusters
# reduced by dropping pre-consonants (no echo vowels), to see the 'natural' adjacent-vowel baseline.
import json
from f19_echo import *
def key_noecho(s):
    cl=conv.to_classes(s,ipa=True); cl=[x for j,x in enumerate(cl) if not (j>0 and x.isupper() and cl[j-1]==x)]
    syl=[];pend=[]
    for x in cl:
        if x.isupper(): pend.append(x)
        else: syl.append((pend[-1] if pend else '',x)); pend=[]
    return tuple(syl)
if __name__=="__main__":
    out={}
    for lang in ['jpn','fin','tur','hun','kat','ita','eus','ell','kor']:
        keys=[];seen=set()
        for r in csv.DictReader(open('/home/claude/nel/cldf/forms.csv',encoding='utf8')):
            if r['Language_ID']!=lang or r['Parameter_ID'] in seen: continue
            seen.add(r['Parameter_ID']); keys.append(key_noecho(r['Form']))
        W=words_from_keys(keys); out[lang]=Corpus(W).test(nperm=2000)
        print(lang,len(W),out[lang][1]['R'],out[lang][1]['p_excess'],'|',out[lang][2]['R'],out[lang][2]['p_excess'],flush=True)
    json.dump(out,open('res_step5_exploratory.json','w'),indent=1)
