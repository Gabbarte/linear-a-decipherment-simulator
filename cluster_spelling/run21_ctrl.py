from f21 import *
import time
t=time.time()
for n in ['knosos','paistos','sugrita','diktos','amnisos','kleonikos']:
    print(n, s2(key_rule(n,('prog','prog','omit'))), s2(key_rule(n,('prog','regr','omit'))), s2(key_rule(n,('regr','regr','regr'))))
T, tn = target_sets(['LGPN I (islands, Crete)']); M = membership(T); print('targets', len(T), round(time.time()-t))
lb = lb_person_names(); ws = [k for k in lb if len(k) >= 4]
real, F, mu, sd = run(ws, mk(lb), M, len(T), 1000, 21)
z = (real - mu) / sd; order = np.argsort(-z)
out = []
for i in order[:12]:
    print(tn[i][1], int(real[i]), round(mu[i],1), round(z[i],2)); out.append((tn[i][1], int(real[i]), float(mu[i]), float(z[i])))
lbrule = RULES.index(('prog','prog','omit')); print('LB rule rank', int(np.where(order==lbrule)[0][0])+1, 'z', round(z[lbrule],2))
json.dump(dict(top=out, lb_rule_rank=int(np.where(order==lbrule)[0][0])+1, z_lb=float(z[lbrule])), open('res21_ctrl.json','w'), indent=1)
print('time', round(time.time()-t))
