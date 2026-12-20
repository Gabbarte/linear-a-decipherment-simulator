import json
from f19_echo import *
out={}
LAd_c=load_la(True); LAd_f=load_la(False)
cases={'LA_types_complete':(words_from_docs(LAd_c,'types'),False),
 'LA_tokens_complete':(words_from_docs(LAd_c,'tokens'),False),
 'LA_types_withfrag':(words_from_docs(LAd_f,'types'),False),
 'LA_types_complete_HT':(words_from_docs(LAd_c,'types',site='Haghia'),False),
 'LA_types_complete_keepidentical':(words_from_docs(LAd_c,'types'),True),
 'LB_types_complete_keepidentical':(words_from_docs(load_lb(True),'types'),True)}
print(collections.Counter(d['site'] for d in LAd_c).most_common(4))
for k,(W,keep) in cases.items():
    out[k]=Corpus(W,keep_identical=keep).test(); out[k]['nwords']=len(W)
    print(k,len(W),out[k],flush=True)
out['LA_byC2']=by_c2(cases['LA_types_complete'][0]); print(out['LA_byC2'])
json.dump(out,open('res_step3.json','w'),indent=1)
