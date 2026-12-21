from f20 import *
for lab in LISTS: print(lab, 'names', len(NAMES[lab]), {m: len(KEYS[(lab,m)]) for m in MODES})
print('examples:', [(n, s2(key_var(n,'echo')), s2(key_var(n,'last')), s2(key_var(n,'first'))) for n in ['knosos','alexandros','phaistos'.replace('ph','p'),'kleonikos']])
lb = lb_person_names(); TRLB = mk(lb)
out = {}
for m in (3, 4):
    ws = [k for k in lb if len(k) >= m]
    tg = {f'LGPN I / {mo}': KEYS[('LGPN I (islands, Crete)', mo)] for mo in MODES}
    out[f'LB persons {m}+'] = test(ws, TRLB, tg, 1000, 20)
    for k, v in out[f'LB persons {m}+'].items(): print(f'LB persons {m}+', k, v['n'], v['obs'], 'vs', v['null'], 'p', v['p'], v['hits'][:8], flush=True)
json.dump(out, open('res_ctrl.json', 'w'), indent=1, ensure_ascii=False)
