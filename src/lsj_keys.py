import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import CODE,DATA
# Lemmi di LSJ (Perseus, betacode) -> chiavi sillabiche in grafia LB (stessa funzione key dei punti 73-80)
import re,glob,pickle,sys
sys.path.insert(0,CODE)
from conv import key
B={'a':'a','b':'b','g':'g','d':'d','e':'e','z':'z','h':'e','q':'t','i':'i','k':'k','l':'l','m':'m','n':'n','c':'ks','o':'o','p':'p','r':'r','s':'s','t':'t','u':'u','f':'p','x':'k','y':'ps','w':'o','v':'w'}
def tr(b):
    b=re.sub(r'[^a-z]','',b.lower())
    s=''.join(B.get(c,'') for c in b)
    return s.replace('ou','u').replace('gg','ng').replace('gk','nk')
keys=set();n=0
for f in glob.glob(DATA+'/lex/lexica/CTS_XML_TEI/perseus/pdllex/grc/lsj/*.xml'):
    for k in re.findall(r'<entryFree[^>]*key="([^"]+)"',open(f,encoding='utf8').read()):
        n+=1; t=tr(re.sub(r'\d','',k))
        if len(t)>=3:
            kk=key(t)
            if len(kk)>=2: keys.add(kk)
pickle.dump(keys,open(CODE+'/lsj_keys.pkl','wb'))
print('lemmi',n,'chiavi',len(keys))
