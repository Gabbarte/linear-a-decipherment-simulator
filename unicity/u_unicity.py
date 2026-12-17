# F15 steps 4-6: key entropies H(K), unicity U = H(K)/D, comparison with corpus, with the measured curves and with F12 k*; decision rules
from u_common import *
import math
C=json.load(open(os.path.join(RES,'counts.json'))); R=json.load(open(os.path.join(RES,'redundancy.json'))); B=json.load(open(os.path.join(RES,'bits_per_form.json')))
lg=math.log2; h=lambda p:0 if p in (0,1) else -p*lg(p)-(1-p)*lg(1-p); lfact=lambda n:math.lgamma(n+1)/math.log(2)
EST=[(t,e) for t in ('LA','LB') for e in ('M1','M2','Z1','Z2')]
D={f'{t}_{e}':R[t]['D'][e] for t,e in EST}
corpus=dict(whole=C['la_signs_whole'],all=C['la_signs_all'])
S=C['T_LB_syll_types']; NC=len(C['T_LB_cons_classes']); ns=C['T_LA_syll_types']; m=C['nnn_types_whole']
mut_rand=lambda p,n: n*(h(p)+p*(1+0.5*2+0.5*lg(NC-1)))
mut_struct=lambda p: NC*(h(p)+p*lg(NC-1))+5*(h(p)+2*p)
H={}
H['KB_barber_redo']=lfact(C['sign_types_whole'])
for N in (107,7000): H[f'K0_N{N}']=lg(N)
for N in (107,7000): H[f'K1_N{N}']=lg(N)+m*lg(S)
for p in (0.1,0.2,0.3):
    H[f'K2_rand_p{p}']=H['K1_N107']+mut_rand(p,ns); H[f'K2_struct_p{p}']=H['K1_N107']+mut_struct(p)
types=C['T_LA_type_lengths']; Lbin=lambda l:str(min(int(l),5))
for nm in ('median','min','max'): H[f'K3_{nm}']=sum(n*B[nm][Lbin(l)] for l,n in types.items())
H['K3b_meaning']=sum(types.values())*lg(1016)
U={k:{d:(hk/v if v>0 else None) for d,v in D.items()} for k,hk in H.items()}   # None = infinite (D <= 0)
ratio={k:{d:(corpus['whole']/u if u else 0.0) for d,u in U[k].items()} for k in H}  # corpus / U
barber_orig=math.lgamma(101)/math.log(10)/0.7
# ---- curves (points 89/118), knee at power 0.5, parole 3+, p<0.01 ----
DD=json.load(open(os.path.join(HERE,'..','dose_distance_wrong','results','dose_dist_hash0.json')))
doses=[0.5,1,2,4,8]
def knee(mu):
    ks=[k for k in DD if k.split('|')[1]=='3' and float(k.split('|')[0])==mu]
    pw={float(k.split('|')[2]):DD[k]['pow01'] for k in ks}; ys=[pw[x] for x in doses]
    if ys[0]>=0.5: return dict(knee='<=0.5',pow=ys)
    for (x0,y0),(x1,y1) in zip(zip(doses,ys),zip(doses[1:],ys[1:])):
        if y0<0.5<=y1: return dict(knee=2**(lg(x0)+(0.5-y0)/(y1-y0)*(lg(x1)-lg(x0))),pow=ys)
    return dict(knee='>8',pow=ys)
LBall=text_lb(False); SYL=len(set(s for d in LBall for k in d for s in k)); NCall=len(set(c for d in LBall for k in d for c,v in k))
syl_per_dose=1099*C['LB_all_mean_syll_per_word']
curves={}
for mu in (0.0,0.1,0.2,0.3):
    hc=SYL*(h(mu)+mu*(1+0.5*2+0.5*lg(NCall-1))); kn=knee(mu)
    pred={e:(hc/R['LB']['D'][e]/syl_per_dose if R['LB']['D'][e]>0 else None) for e in ('M1','M2','Z1','Z2')}
    pred25={e:((hc+lg(25))/R['LB']['D'][e]/syl_per_dose) for e in ('M1',)}
    fac=(pred['M1']/kn['knee'] if isinstance(kn['knee'],float) else None)
    curves[str(mu)]=dict(H_bits=hc,knee=kn['knee'],power=kn['pow'],dose_pred=pred,dose_pred_plus_log25=pred25,
                         ratio_pred_over_knee=fac,within2=(fac is not None and 0.5<=fac<=2))
# ---- F12 ----
F=json.load(open(os.path.join(HERE,'..','meaning_bilingual','results','f12_cells.json')))
f12=dict(bits_per_word=lg(143),H_lang=lg(106),pred_words=lg(106)/lg(143),kstar=10,kstar_sig=20)
f12['ratio']=f12['pred_words']/10; f12['within2']=0.5<=f12['ratio']<=2
kl={}
for lost in ('lat','fin'):
    c=[x for x in F if x['lost']==lost and x['cond']=='main' and x['pool']=='b' and x['k']==10][0]
    p1=c['X_rel']/c['keff_rel']; p0=c['lam_rel']/c['keff_rel']
    K=p1*lg(p1/p0)+(1-p1)*lg((1-p1)/(1-p0))
    kl[lost]=dict(p1=p1,p0=p0,KL=K,n_id=lg(106)/K,n_sig=lg(106/0.05)/K,X=c['X_rel'],lam=c['lam_rel'],keff=c['keff_rel'])
f12['KL_side']=kl
# ---- decision rules ----
dec={}
for k in H:
    if k.startswith(('K0','K1','K2','KB')):
        dec[k]=dict(corpus_ge_2U_all8=all(ratio[k][d]>=2 for d in D),n_est_ge2=sum(ratio[k][d]>=2 for d in D))
for k in ('K3_median',):
    dec[k]=dict(U_ge_10corpus_all8=all((U[k][d] is None) or U[k][d]>=10*corpus['whole'] for d in D),
                n_est=sum((U[k][d] is None) or U[k][d]>=10*corpus['whole'] for d in D))
nw=sum(curves[str(mu)]['within2'] for mu in (0.1,0.2,0.3))
dec['curves']=dict(within2_count=nw,rule_fires=nw>=2)
dec['F12']=dict(ratio=f12['ratio'],accord=f12['within2'])
out=dict(H_bits=H,D=D,U_signs=U,corpus_over_U=ratio,corpus=corpus,barber_original_U=barber_orig,
         params=dict(S=S,NC=NC,ns=ns,m=m,SYL_LB_all=SYL,NC_LB_all=NCall,syl_per_dose=syl_per_dose),curves=curves,F12=f12,decisions=dec)
dump('unicity.json',out)
f=lambda x:'inf' if x is None else f'{x:,.0f}'
print('corpus',corpus,'Barber original',round(barber_orig,1))
for k,hk in H.items(): print(f'{k:16s} H={hk:8.1f}  U:',' '.join(f'{d}={f(U[k][d])}' for d in D))
for mu,c in curves.items(): print('curve',mu,'H',round(c['H_bits'],1),'knee',c['knee'],'pred',{e:(round(v,2) if v else None) for e,v in c['dose_pred'].items()},'ratio',c['ratio_pred_over_knee'],'power',c['power'])
print('F12',json.dumps(f12,indent=0)); print(json.dumps(dec,indent=0))
