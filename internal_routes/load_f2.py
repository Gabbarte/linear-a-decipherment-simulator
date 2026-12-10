import re,ast,json,collections
SRC='/home/claude/ext/lineara.xyz/LinearAInscriptions.js'
EXCLUDE={'KNZg57a','KNZg57b','KNZg58'}   # scettro di Anetaki: escluso, mai stampato
SYL=re.compile(r'^(?:[KGTDPBMNRLSZJWQ]?[AEIOU][23]?|\*\d{2,3}[A-Z]?)$')
def entries():
    s=open(SRC,encoding='utf-8').read()
    for m in re.finditer(r'\["([^"]+)",\{',s):
        key=m.group(1); i=m.end(); j=s.find('\n}]',i)
        blk=s[i-1:j+2]
        if key in EXCLUDE: continue
        def g(f):
            mm=re.search(r'"%s"\s*:\s*"([^"]*)"'%f,blk); return mm.group(1) if mm else ''
        mm=re.search(r'"transliteratedWords"\s*:\s*(\[.*?\n    \])',blk,re.S)
        toks=[]
        if mm:
            try: toks=json.loads(mm.group(1))
            except Exception:
                try: toks=ast.literal_eval(mm.group(1))
                except Exception: toks=[]
        yield dict(key=key,site=g('site'),support=g('support'),context=g('context'),scribe=g('scribe'),toks=toks)
def clean_word(t):
    """returns list of syllables if token is a clean syllabic word, else None"""
    t=t.strip().replace('₂','2').replace('₃','3')
    if not t or '\n'==t: return None
    parts=t.split('-')
    if all(SYL.match(p) for p in parts):
        if len(parts)==1 and re.match(r'^\*3\d\d',parts[0]) and parts[0] not in ('*301',): return None
        return parts
    return None
def docs():
    out=[]
    for e in entries():
        words=[];damaged=0;seq=[]  # seq: syllables with None as word boundary marker
        for t in e['toks']:
            w=clean_word(t)
            if w: words.append(w); seq.extend(w); seq.append('|')
            elif t.strip() and t!='\n':
                if re.search(r'[𐝫\[\]?]',t): damaged+=1
                seq.append('#')   # non-syllabic token / break
        e['words']=words; e['seq']=seq; e['damaged']=damaged
        out.append(e)
    return out
if __name__=='__main__':
    D=docs(); print('docs',len(D),'excluded present?',any(d['key'] in EXCLUDE for d in D))
    nw=sum(len(d['words']) for d in D); ns=sum(len(w) for d in D for w in d['words'])
    print('words',nw,'syllables',ns)
