# F12 (punto 121): bilingue di significati. Dati, codici CCM (Turchin et al. 2010) sulla chiave LB, distanza di edit, test.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':  # set e dict di stringhe: ordine fisso (lezione del 13/12)
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
import csv,pickle,ctypes,numpy as np
from scipy.stats import poisson,norm
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'..','src'))
from conv import key
NEL=os.environ.get('NEL_CLDF','/home/claude/ext/northeuralex/cldf')
WORK=os.environ.get('F12_WORK','/home/claude/f12')

# ---- lingue perdute e parenti (protocollo, §3) ----
LOST={'lat':dict(close=['fra','cat','spa','por','ita','ron'],family='Indo-European'),
      'fin':dict(close=['krl','olo','vep','ekk','liv'],family='Uralic'),
      'tur':dict(close=['azj'],family='Turkic'),
      'heb':dict(close=['arb'],family='Afro-Asiatic'),
      'eus':dict(close=[],family='Basque'),
      'ket':dict(close=[],family='Yeniseian')}
POOL_B=('132_animal 133_flock 134_cow 135_bull 136_horse 137_sheep 138_pig 139_dog 140_cat 141_bear 142_squirrel 143_elk 144_fox 145_hare '
 '146_mouse 147_wolf 148_bird 149_swarm 150_chicken 151_cock 152_goose 153_eagle 154_duck 155_owl 156_crane 157_crow 158_cuckoo 159_swan '
 '160_fish 161_perch 162_pike 163_snake 164_worm 165_spider 166_ant 167_louse 168_gnat 169_fly 170_butterfly '
 '122_horn 123_feather 124_fur 129_egg 363_leather 364_wool '
 '109_flower 110_grass 111_root 112_tree 114_bark 117_leaf 118_birch 119_pine 120_willow 121_fir 171_berry 172_apple 173_mushroom 174_onion '
 '175_seed 176_grain 177_hay 178_peelhusk 299_wood '
 '347_meal 348_food 349_dish 350_meat 351_corn 352_mush 353_bread 355_fat 356_butter 357_oil 358_salt 359_soup 360_honey 361_milk '
 '316_box 337_pouch 339_bag 340_bucket 341_coverlid 342_dishes 343_sack 344_cup 345_pot 346_kettle '
 '365_cloth 367_thread 371_clothes 372_shirt 376_belt 381_ribbon 384_strap 385_string 387_blanket '
 '64_stone 183_ash 185_iron 186_gold 187_silver 188_coal 190_clay 191_sand '
 '426_ware 247_gift 292_load 338_bundle 328_knife 366_needle 380_ring 439_bow 440_arrow 287_boat 288_oar 330_net 331_hook 324_spade 327_spoon '
 '192_human 193_man 194_woman 195_child 196_boy 197_girl 202_father 203_mother 204_son 205_daughter 206_brother 207_sister 210_husband '
 '211_wife 243_people 246_guest 251_friend 417_worker 418_boss 419_master 432_king 416_god 436_enemy').split()
assert len(POOL_B)==143 and len(set(POOL_B))==143

def build():
    """chiavi LB della prima forma per lingua e concetto"""
    langs=list(csv.DictReader(open(f'{NEL}/languages.csv')))
    params=[p['ID'] for p in csv.DictReader(open(f'{NEL}/parameters.csv'))]
    K={l['ID']:{} for l in langs}
    for r in csv.DictReader(open(f'{NEL}/forms.csv')):
        d=K[r['Language_ID']]
        if r['Parameter_ID'] in d: continue          # solo la prima forma
        d[r['Parameter_ID']]=key(r['Segments'].replace(' ',''),ipa=True)
    meta={l['ID']:dict(name=l['Name'],family=l['Family'],sub=l['Subfamily']) for l in langs}
    pickle.dump(dict(K=K,params=params,meta=meta),open(f'{WORK}/nel_keys.pkl','wb'))
    return K,params,meta

def load():
    if not os.path.exists(f'{WORK}/nel_keys.pkl'): return build()
    d=pickle.load(open(f'{WORK}/nel_keys.pkl','rb')); return d['K'],d['params'],d['meta']

CL={'P':1,'T':2,'D':2,'K':3,'R':4,'S':5,'M':6,'N':7,'W':8,'J':9}   # D unita a T (Dolgopolsky); 0 = '#'
def cc(k):
    """codice CCM: prime due consonanti della chiave; prima sillaba senza consonante -> '#'; mancanti -> '#'"""
    if not k: return -1
    cs=[CL[c] for c,v in k if c]
    if k[0][0]=='': c1=0; rest=cs
    else: c1=cs[0]; rest=cs[1:]
    c2=rest[0] if rest else 0
    return c1*10+c2
def sym(k):
    return ''.join(('T' if c=='D' else c)+v for c,v in k)[:63]

class Lang:
    def __init__(s,keys,params):
        s.params=params; s.idx={p:i for i,p in enumerate(params)}
        s.keys=[keys.get(p) for p in params]
        s.code=np.array([cc(k) if k else -1 for k in s.keys],dtype=np.int16)
        s.sym=[sym(k) if k else '' for k in s.keys]

_lib=ctypes.CDLL(os.path.join(WORK,'ned.so'))
def _pack(strs):
    b=''.join(strs).encode(); lens=np.array([len(x) for x in strs],dtype=np.int32)
    off=np.concatenate([[0],np.cumsum(lens)[:-1]]).astype(np.int32); return b,off,lens
def ned_matrix(symA,symB):
    bA,oA,lA=_pack(symA); bB,oB,lB=_pack(symB); out=np.zeros((len(symA),len(symB)),dtype=np.uint8)
    P=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    _lib.ned_all(len(symA),P(oA),P(lA),ctypes.c_char_p(bA),len(symB),P(oB),P(lB),ctypes.c_char_p(bB),P(out))
    return out

def ccm_test(L,C):
    """L: codici della perduta sui concetti campionati (k,); C: codici delle candidate (m,k). Ritorna X, lam, keff, p, z."""
    valid=(C>=0)&(L[None,:]>=0)
    X=((C==L[None,:])&valid).sum(1); keff=valid.sum(1)
    m=C.shape[0]; lam=np.zeros(m)
    for j in range(m):
        v=valid[j]
        if v.sum()==0: continue
        nl=np.bincount(L[v],minlength=100); nc=np.bincount(C[j,v],minlength=100)
        lam[j]=(nl*nc).sum()/v.sum()
    p=np.where(keff>0,poisson.sf(X-1,np.maximum(lam,1e-12)),1.0)
    z=(X-lam)/np.sqrt(np.maximum(lam,1e-12))
    return X,lam,keff,p,z

def ccm_perm_all(L,C,seed,nperm=9999):
    """p di permutazione (9.999) per tutte le candidate, in C"""
    L=np.ascontiguousarray(L,dtype=np.int16); C=np.ascontiguousarray(C,dtype=np.int16)
    m,k=C.shape; X=np.zeros(m,dtype=np.int32); p=np.zeros(m)
    P=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    _lib.perm_all(k,P(L),m,P(C),nperm,ctypes.c_uint64(seed),P(X),P(p)); return X,p

def ccm_perm(Lc,Cc,nperm,rng):
    """p di permutazione (Kessler 2001) per una coppia: Lc,Cc codici gia' ristretti ai concetti validi in entrambe"""
    x=(Lc==Cc).sum(); n=len(Lc); cnt=0
    for _ in range(nperm):
        cnt+=((Lc[rng.permutation(n)]==Cc).sum()>=x)
    return (cnt+1)/(nperm+1)

def ned_test(D):
    """D: matrice k x k di distanze (perduta x candidata, stessi concetti). Media della diagonale contro permutazione
    (media e varianza esatte, Hoeffding); p = coda bassa normale."""
    n=D.shape[0]
    if n<3: return np.nan,1.0
    obs=np.trace(D)/n
    r=D.mean(1,keepdims=True); c=D.mean(0,keepdims=True); g=D.mean()
    d=D-r-c+g; var=(d**2).sum()/(n-1)/n**2
    z=(obs-g)/np.sqrt(max(var,1e-15)); return z,norm.cdf(z)
