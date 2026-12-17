# F15 step 1: corpus counts (sceptre excluded, never printed)
from u_common import *
import collections,subprocess
toks=la_tokens()
allw=[(p,b) for _,ws in toks for p,b in ws]; whole=[p for p,b in allw if not b]
nnn=lambda W:collections.Counter(x for p in W for x in p if x.startswith('*'))
T=text_la(); LB=text_lb()
rev=lambda p:subprocess.run(['git','-C',p,'log','-1','--format=%h %ci'],capture_output=True,text=True).stdout.strip()
c=dict(
 commits=dict(lineara=rev('/home/claude/ext/lineara.xyz'),linearb=rev('/home/claude/ext/linearb.xyz'),northeuralex=rev('/home/claude/ext/northeuralex')),
 la_documents=len(toks), la_docs_with_words=sum(1 for _,ws in toks if ws),
 la_word_tokens_all=len(allw), la_signs_all=sum(len(p) for p,_ in allw),
 la_word_tokens_whole=len(whole), la_signs_whole=sum(len(p) for p in whole),
 la_fragments=sum(b for _,b in allw),
 nnn_types_whole=len(nnn(whole)), nnn_occ_whole=sum(nnn(whole).values()),
 nnn_types_all=len(nnn([p for p,_ in allw])), nnn_occ_all=sum(nnn([p for p,_ in allw]).values()),
 sign_types_whole=len(set(x for p in whole for x in p)), sign_types_all=len(set(x for p,_ in allw for x in p)),
 T_LA_tokens=sum(map(len,T)), T_LA_syllables=sum(len(k) for d in T for k in d), T_LA_types=len(set(k for d in T for k in d)),
 T_LA_syll_types=len(set(s for d in T for k in d for s in k)),
 T_LA_type_lengths=dict(sorted(collections.Counter(len(k) for k in set(k for d in T for k in d)).items())),
 T_LB_tokens=sum(map(len,LB)), T_LB_syllables=sum(len(k) for d in LB for k in d), T_LB_syll_types=len(set(s for d in LB for k in d for s in k)),
 T_LB_cons_classes=sorted(set(c for d in LB for k in d for c,v in k)),
)
LBall=text_lb(False); n=sum(map(len,LBall)); c['LB_all_mean_syll_per_word']=sum(len(k) for d in LBall for k in d)/n; c['LB_all_tokens']=n
dump('counts.json',c); print(json.dumps(c,ensure_ascii=False,indent=0))
