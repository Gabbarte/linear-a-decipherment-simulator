import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Costruisce e salva le chiavi LGPN (5 volumi) una volta sola
import pickle,sys
sys.argv=['x','0']
src=open(DATA+'/work/lgpn_test.py').read().split('# --- gruppi da testare')[0]
exec(src)
ALLG=set().union(*[v[1] for v in TG.values()]); ALLS=set().union(*[v[2] for v in TG.values()])
pickle.dump(dict(full=ALLG,stem=ALLS,vols={k:(v[1],v[2]) for k,v in TG.items()}),open(CODE+'/lgpn_keys.pkl','wb'))
print('chiavi intere',len(ALLG),'radici',len(ALLS))
