# F12: aggregati per cella, soglia empirica incrociata (punto 115), regole di decisione del protocollo.
import os,sys,json,glob,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(HERE,'results')
THR=0.05/106; KS=[10,20,50,100,200]
def m(rows,key):
    v=[r[key] for r in rows if r.get(key) is not None]; return round(float(np.mean(v)),3) if v else None
def emp(rows):
    # soglia = 5° percentile di pmin_non su una metà (pari/dispari), applicata all'altra; media dei due versi
    out={'ii':[],'iii':[],'thr':[]}
    for a,b in ((0,1),(1,0)):
        A=[r for r in rows if r['s']%2==a]; B=[r for r in rows if r['s']%2==b]
        t=float(np.percentile([r['pmin_non'] for r in A],5)); out['thr'].append(t)
        out['iii'].append(np.mean([r['pmin_non']<t for r in B]))
        if B[0]['pmin_rel'] is not None: out['ii'].append(np.mean([r['pmin_rel']<t for r in B]))
    return dict(thr_emp=[float(x) for x in out['thr']],iii_emp=round(float(np.mean(out['iii'])),3),ii_emp=(round(float(np.mean(out['ii'])),3) if out['ii'] else None))
cells=[]
for fn in sorted(glob.glob(f'{R}/raw_*.json')):
    for c in json.load(open(fn)):
        rows=c['rows']
        d=dict(lost=c['lost'],cond=c['cond'],pool=c['pool'],k=c['k'],k_eff=rows[0]['k'],n=len(rows),
               i=m(rows,'i'),i_sig=m(rows,'i_sig'),ii=m(rows,'ii'),iii=m(rows,'iii'),
               ned_i=m(rows,'ned_i'),ned_ii=m(rows,'ned_ii'),ned_iii=m(rows,'ned_iii'),nchg=m(rows,'nchg'),
               X_rel=m(rows,'X'),lam_rel=m(rows,'lam'),keff_rel=m(rows,'keff'),
               floor_best=round(float(np.mean([r['pbest']<=1.5/10000 for r in rows])),3))
        d.update(emp(rows)); cells.append(d)
json.dump(cells,open(f'{R}/f12_cells.json','w'),indent=0)
C={(c['lost'],c['cond'],c['pool'],c['k']):c for c in cells}
dec={}
# k*: (i) >= 0.8 e (iii) <= 0.05, bacino b, principale, latino e finnico
ks={}
for L in ['lat','fin']:
    ok=[k for k in KS if C[(L,'main','b',k)]['i']>=0.8 and C[(L,'main','b',k)]['iii']<=0.05]
    ks[L]=min(ok) if ok else None
dec['k_star_per_lang']=ks
dec['k_star']=(max(ks.values()) if all(v is not None for v in ks.values()) else None)
k=dec['k_star']
dec['rule_k']=('k*<=50: "bilingual of about k* glossed words"; Perfect bilinguals closed for close relatives' if k is not None and k<=50 else
               '50<k*<=200' if k is not None else 'k* beyond 200 / beyond the pool: limit stays')
dec['nobranch_ii_k200']={L:C[(L,'nobranch','b',200)]['ii'] for L in ['lat','fin','tur']}
dec['nobranch_ii_k200_poolA']={L:C[(L,'nobranch','a',200)]['ii'] for L in ['lat','fin','tur']}
dec['rule_nobranch']='bilingual does NOT reveal another-branch relative' if any(v<0.5 for v in dec['nobranch_ii_k200'].values()) else 'bilingual reveals another-branch relative at k=200 (ii>=0.5)'
iso={}
for L in ['eus','ket']:
    for pool in 'ab':
        for kk in KS:
            v=C[(L,'main',pool,kk)]['iii']
            if v>0.05: iso.setdefault(L,[]).append((pool,kk,v))
dec['isolates_iii_over_005']=iso; dec['rule_isolates']='switch to empirical threshold (declared)' if iso else 'Bonferroni holds'
dec['loans_i_a_minus_b_k50']={L:round(C[(L,'main','a',50)]['i']-C[(L,'main','b',50)]['i'],3) for L in ['lat','fin']}
dec['rule_loans']='confirmed' if any(-v>0.2 for v in dec['loans_i_a_minus_b_k50'].values()) else 'not triggered on (i)'
json.dump(dec,open(f'{R}/f12_decisions.json','w'),indent=1)
print(json.dumps(dec,indent=1))
print('lost cond pool k keff | i i_sig ii iii | ii_emp iii_emp thr | ned_i ned_iii | X/lam rel | floor')
for c in cells:
    print(c['lost'],c['cond'],c['pool'],c['k'],c['k_eff'],'|',c['i'],c['i_sig'],c['ii'],c['iii'],'|',c['ii_emp'],c['iii_emp'],['%.0e'%t for t in c['thr_emp']],'|',c['ned_i'],c['ned_iii'],'|',c['X_rel'],c['lam_rel'],'|',c['floor_best'],c['nchg'])
