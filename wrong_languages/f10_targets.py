# F10, passo 1: lessici (giusto + 24 sbagliati) e probabilità q_S[L] con le stesse finte di Markov per tutti
import sys,pickle,re,json,time,numpy as np
sys.path.insert(0,'/home/claude/sim'); sys.path.insert(0,'/home/claude/allang')
from sim_core import *
from conv import key
src=open('/home/claude/work/lgpn_test.py').read().split('# --- gruppi da testare')[0]
TR=src.split('VOL=')[0]; exec(TR)            # funzioni tr() e load() del punto 80
SC=('KNZg57','KNZg58')
LB=[d for d in load_lb() if d['words']]
LA=[d for d in load_la() if not d['id'].startswith(SC)]
LA_TOK=sum(len(d['words']) for d in LA)
GR=pickle.load(open('/home/claude/sim/lgpn_keys.pkl','rb'))['full']
T,_=pickle.load(open('/home/claude/allang/targets.pkl','rb')); N,_=pickle.load(open('/home/claude/allang/names.pkl','rb'))
Z=set(k for k in (key(n) for n in load('/home/claude/lgpn/zgusta.ocr.txt')) if len(k)>=2)
W={'Zgusta (nomi Asia Minore)':('nomi',Z)}
for c,lab in (('PN','persone'),('GN','luoghi'),('DN','divinità')):
    W[f'accadico nomi {lab}']=('nomi',N['akk:'+c]); W[f'sumerico nomi {lab}']=('nomi',N['sum:'+c])
for k,lab in (('sanscrito','sanscrito'),('CDLI:accadico','accadico CDLI'),('CDLI:sumerico','sumerico CDLI')): W[lab]=('parole',T[k])
NEL=['Indo-European:Italian','Uralic:Finnish','Turkic:Kazakh','Nakh-Daghestanian:Dargwa','Dravidian:Malayalam','Mongolic-Khitan:Buryat',
     'Tungusic:Evenki','Eskimo-Aleut:Kalaallisut','Chukotko-Kamchatkan:Chukchi','Abkhaz-Adyge:Abkhaz','Japonic:Japanese',
     'Kartvelian:Georgian','Basque:Basque','Afro-Asiatic:Standard Arabic']
for n in NEL: W['NEL '+n.split(':')[1]]=('parole',T['NEL:'+n])
assert len(W)==24
M=Markov(set(k for d in LB for w in d['words'] for k in [wkey(w)] if k))
r=np.random.default_rng(1); FK={}
t=time.time()
for L in range(3,9):
    fs=[];n=0
    while n<30000:
        f=M.gen(L,r)
        if f is None: continue
        fs.append(f); n+=1
    FK[L]=fs
print('finte',time.time()-t,flush=True)
Q={}
for nm,S in [('GRECO LGPN',GR)]+[(k,v[1]) for k,v in W.items()]:
    Q[nm]={L:(sum(f in S for f in FK[L])+0.5)/(len(FK[L])+1) for L in FK}
    print(f'{nm:32s} chiavi {len(S):7d}  q3 {Q[nm][3]:.4f} q4 {Q[nm][4]:.5f}',flush=True)
pickle.dump(dict(Q=Q,W={k:v[0] for k,v in W.items()},LA_TOK=LA_TOK,sizes={k:len(v[1]) for k,v in W.items()}),open('/home/claude/f10/q.pkl','wb'))
pickle.dump({k:v[1] for k,v in W.items()},open('/home/claude/f10/wrong_sets.pkl','wb'))
print('LA_TOK',LA_TOK)
