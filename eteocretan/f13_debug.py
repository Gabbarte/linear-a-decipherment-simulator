# F13: search for an error after rule 1 failed (16/12). Checks: Greek rewriting, LB list, key, permutation null on identical lists.
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':
    os.environ['PYTHONHASHSEED']='0'; os.execv(sys.executable,[sys.executable]+sys.argv)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from f13_core import *
s2=lambda k:'-'.join(c.lower()+v for c,v in k)
LA,_=load_side('LA'); LB,_=load_side('LB'); TLB=Target(LB)
# 1. rewriting of known Greek words whose Mycenaean spelling is certain
test={'πατήρ':'pa-te','ποιμήν':'po-me','χαλκεύς':'ka-ke-u','τρίπους':'ti-ri-po','κεραμεύς':'ke-ra-me-u','ἱερεύς':'i-je-re-u',
      'ἄρουρα':'a-ro-u-ra','δοῦλος':'do-e-ro','θεός':'te-o','χρυσός':'ku-ru-so','φάσγανον':'pa-ka-na','ἔλαιον':'e-ra-wo','ἵππος':'i-qo',
      'βασιλεύς':'qa-si-re-u','ἐλέφας':'e-re-pa','κύανος':'ku-wa-no','τέκτων':'te-ko-to','ἄμπυξ':'a-pu-ke'}
print('1. greek -> key  |  Mycenaean spelling  |  key in LB?')
for g,m in test.items():
    kk=key(latin(g)); print(f'  {g:10s} {s2(kk):14s} {m:12s} same={s2(kk)==m}  inLB={kk in LB}  mycInLB={la_type_key(m) in LB}')
# 2. LB list: share of types that are anthroponyms/toponyms
pn,tp=corpora.lb_names(); lbt={s2(k) for k in LB}
print('2. LB types',len(LB),' with lexicon tag anthroponym',sum(1 for w in pn if la_type_key(w) in LB),' toponym',sum(1 for w in tp if la_type_key(w) in LB))
# 3. Odyssey 19: hits in one sample of 44 types
ody=[w for w in odyssey19() if w]; ot=list(dict.fromkeys(w for w in ody if len(w)>=2))
hits=[s2(w) for w in ot if w in LB]; print('3. Odyssey 19 types 2+',len(ot),' exact in LB',len(hits),f'({len(hits)/len(ot):.3f})',hits[:40])
# 4. permutation null on an identical list: 44 LB types against LB -> must give p ~ 1/1000
r=np.random.default_rng(5); B=bins(sorted(LB)); 
import collections
C=json.load(open(os.path.join(RES,'corpus.json'))); prof=profile(list(dict.fromkeys(key(t['w']) for t in C['tokens'])))
ps=[perm_p(sample_profile(B,prof,r),TLB,999,r,'a')[2] for _ in range(20)]; print('4. LB vs LB at S2 profile: power',np.mean(np.array(ps)<0.05))
# 5. hit rate of permuted Greek words (why the null is high): random 2-3 syllable keys in LB
print('5. LB coverage of 2-syllable key space: ',len({k for k in LB if len(k)==2}),'of', len({(c,v) for k in LB for c,v in k})**2)
