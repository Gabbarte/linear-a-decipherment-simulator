import json
from f19_echo import *
LB=words_from_docs(load_lb(True),'types'); n=494
rng=np.random.default_rng(SEED+1); ps=[];Rs=[]
for k in range(1000):
    idx=rng.choice(len(LB),n,replace=False); r=Corpus([LB[i] for i in idx]).test(nperm=1000,seed=SEED+100+k)[1]
    ps.append(r['p_excess']);Rs.append(r['R'])
ps=np.array(ps);Rs=np.array(Rs)
out=dict(n=n,sub=1000,nperm=1000,power_p01=float((ps<0.01).mean()),power_p05=float((ps<0.05).mean()),
 R_median=float(np.median(Rs)),R_5pct=float(np.percentile(Rs,5)),R_min=float(Rs.min()),share_R_le_1012=float((Rs<=1.012).mean()))
print(out); json.dump(out,open('res_step4.json','w'),indent=1)
