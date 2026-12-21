from f21 import *
import time
t=time.time()
T, tn = target_sets(list(LISTS)); M = membership(T); n=len(T); print('targets', n, round(time.time()-t), flush=True)
role = json.load(open('/home/claude/allang/roles.json')); W = json.load(open('/home/claude/allang/la_words.json'))
LAALL = sorted(set(la_key(w) for w in W) | set(la_key(w) for w in role)); TRLA = mk(LAALL)
groups = {'LA all 3+': sorted(set(la_key(w) for w in W if len(w.split('-')) >= 3)),
          'LA persons 3+': sorted(set(la_key(w) for w, x in role.items() if x == 'PN' and len(w.split('-')) >= 3))}
Zr, Zf, info = [], [], []
res = {}
for g, ws in groups.items():
    real, F, mu, sd = run(ws, TRLA, M, n, 1000, 21)
    Zr.append((real - mu) / sd); Zf.append((F - mu) / sd)
    for i in range(n): info.append((g, tn[i][0], tn[i][1], int(real[i]), float(mu[i]), [s2(w) for w in ws if i in set(M.get(w, []))]))
    print(g, len(ws), round(time.time()-t), flush=True)
Zr = np.concatenate(Zr); Zf = np.concatenate(Zf, axis=1)
maxreal = Zr.max(); maxfake = Zf.max(1)
p_fam = (1 + (maxfake >= maxreal).sum()) / (len(maxfake) + 1)
best = np.argsort(-Zr)[:10]
print('max z real', round(maxreal,2), 'family p', round(p_fam,4), 'fake max-z median', round(np.median(maxfake),2), '95th', round(np.percentile(maxfake,95),2))
top=[]
for i in best:
    g, lab, r, o, m, hits = info[i]; p_single = (1 + (Zf[:, i] >= Zr[i]).sum()) / (Zf.shape[0] + 1)
    print(g, '|', lab, '|', r, o, 'vs', round(m,1), 'z', round(Zr[i],2), 'p single', round(p_single,4), hits[:12]); top.append((g, lab, r, o, m, float(Zr[i]), float(p_single), hits))
dav = []
for gi, g in enumerate(groups):
    for lab in LISTS:
        i = gi * n + tn.index((lab, ('prog', 'regr', 'omit')))
        p_single = (1 + (Zf[:, i] >= Zr[i]).sum()) / (Zf.shape[0] + 1)
        print('DAVIS central', g, lab, info[i][3], 'vs', round(info[i][4],1), 'p', round(p_single,4), info[i][5][:10]); dav.append((g, lab, info[i][3], info[i][4], float(p_single), info[i][5]))
json.dump(dict(max_z=float(maxreal), p_family=float(p_fam), fake_maxz_median=float(np.median(maxfake)), fake_maxz_95=float(np.percentile(maxfake,95)), top=top, davis_central=dav), open('res21_la.json','w'), indent=1, ensure_ascii=False)
print('time', round(time.time()-t))
