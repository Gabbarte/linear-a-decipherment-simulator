import json,sys,time
from f19_echo import *
out={}
t=time.time()
LB=words_from_docs(load_lb(True),'types'); LA=words_from_docs(load_la(True),'types')
print('LB tipi interi',len(LB),'LA tipi interi',len(LA))
out['LB_types_complete']=Corpus(LB).test(); print('LB',out['LB_types_complete'],round(time.time()-t))
out['LB_byC2']=by_c2(LB); print(out['LB_byC2'])
json.dump(out,open('res_step1.json','w'),indent=1)
