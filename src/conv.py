import unicodedata,re
# classi consonantiche secondo la grafia LB: P T D K R S M N W J ; h e gutturali cadono
VOW={'a':'a','e':'e','i':'i','o':'o','u':'u'}
def ipa_map():
    m={}
    for c in 'pbɸ': m[c]='P'
    for c in 'f': m[c]='P'
    for c in 'tθʈ': m[c]='T'
    for c in 'dðɖ': m[c]='D'
    for c in 'kgqɡɢcɟ': m[c]='K'
    for c in 'rlɾɫʎɭɽɹʁɬɮʀ': m[c]='R'
    for c in 'szʃʒɕʑʂʐ': m[c]='S'
    for c in 'm': m[c]='M'
    for c in 'nɲŋɳ': m[c]='N'
    for c in 'wvʋβ': m[c]='W'
    for c in 'jy': m[c]='J'
    for c in 'xχhɦʔħʕɣ': m[c]=''
    for c in 'aɑæɐäą': m[c]='a'
    for c in 'eɛəɘœ': m[c]='e'
    for c in 'iɪɨɯ': m[c]='i'
    for c in 'oɔøɵɒ': m[c]='o'
    for c in 'uʊʉ': m[c]='u'
    return m
IPA=ipa_map()
def strip(s):
    s=unicodedata.normalize('NFD',s)
    return ''.join(c for c in s if unicodedata.category(c)!='Mn')
def to_classes(s, table=None, ipa=False):
    """ritorna lista di simboli: consonanti maiuscole o vocali minuscole"""
    s=s.lower()
    if not ipa:
        s=s.replace('š','S').replace('ṣ','S').replace('ś','S').replace('ṭ','t').replace('ḫ','h').replace('ḥ','h').replace('ẖ','h')
        s=s.replace('sh','S').replace('ch','S').replace('ts','S').replace('ph','p').replace('th','t').replace('kh','k')
        s=strip(s).replace('S','s')
    out=[]
    for c in s:
        if c in 'ːˑʰʲʷˠˤ̃ ': continue
        if ipa and c=='y': out.append('i'); continue   # in IPA y è vocale
        v=IPA.get(c)
        if v is None:
            if c in 'aeiou': v=c
            else: continue
        if v=='' : continue
        out.append(v)
    return out
def lb_syllables(cl):
    cl=[x for j,x in enumerate(cl) if not (j>0 and x.isupper() and cl[j-1]==x)]
    """applica la grafia LB: cluster ridotti, consonanti finali cadute, dittonghi spezzati"""
    syl=[];i=0;n=len(cl)
    pend=[]
    for x in cl:
        if x.isupper(): pend.append(x)
        else:
            # vocale: scrivi i consonanti pendenti
            if pend:
                pre=pend[:-1]; last=pend[-1]
                for c in pre:
                    if c in 'RNMSW': continue        # omessi davanti a consonante
                    syl.append((c,x))                # vocale d'eco
                syl.append((last,x))
                pend=[]
            else:
                syl.append(('',x))
    return tuple(syl)        # consonanti finali (pend) cadono
def key(s, ipa=False):
    return lb_syllables(to_classes(s, ipa=ipa))
def la_key(w):
    out=[]
    for p in w.split('-'):
        c=p[:-1].upper(); v=p[-1]
        c={'Q':'K','Z':'S','':''}.get(c,c)
        out.append((c,v))
    return tuple(out)
def skeleton(k):
    return tuple(c for c,v in k if c)
