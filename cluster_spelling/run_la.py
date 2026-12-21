from f20 import *
import time
role = json.load(open('/home/claude/allang/roles.json')); W = json.load(open('/home/claude/allang/la_words.json'))
LAALL = sorted(set(la_key(w) for w in W) | set(la_key(w) for w in role)); TRLA = mk(LAALL)
groups = {'LA all 3+': sorted(set(la_key(w) for w in W if len(w.split('-')) >= 3)),
          'LA persons 3+': sorted(set(la_key(w) for w, x in role.items() if x == 'PN' and len(w.split('-')) >= 3))}
tg = {f'{lab} / {m}': KEYS[(lab, m)] for lab in LISTS for m in MODES}
out = {}
for g, ws in groups.items():
    t = time.time(); out[g] = test(ws, TRLA, tg, 10000, 20)
    for k, v in out[g].items(): print(f'{g:14s} | {k:34s} | {v["obs"]:3d} vs {v["null"]:6.2f} p={v["p"]:.5f} {v["hits"][:10]}', flush=True)
    print('time', round(time.time() - t))
json.dump(out, open('res_la.json', 'w'), indent=1, ensure_ascii=False)
