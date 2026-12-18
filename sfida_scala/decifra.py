#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
decifra.py — Lineare A, sfida alla cieca in scala (F16a, 17/12/2026).

Decifratore congelato: dal codice della sfida dieci (script-sfida-dieci.md: parse, strut,
ident, estimate, fam), con le modifiche D1 della v2 e quelle registrate in sfida-scala.md:
  (a) priore di famiglia e di lingua = distribuzione del generatore v3 (1/4 artificiale;
      poi 9 famiglie uniformi, lingua uniforme dentro la famiglia);
  (b) pannello del test di identità = le 38 lingue NorthEuraLex del generatore + i lessici
      del punto 103 recuperabili (9 lingue NEL in più, sanscrito Monier-Williams, accadico e
      sumerico CDLI, 6 lessici di nomi CDLI) + i lessici di nomi delle 38 lingue (registro
      16:43): 94 lessici; Bonferroni sul numero effettivo;
  (c) formula votiva come sequenza fissa, riconosciuta anche con segni perduti.
Input: i soli file pubblici di un pacchetto (corpus, esame). Nessun parametro viene dalle
chiavi: questo file non apre chiavi, non conosce i semi e non legge la cartella delle chiavi.
Output: la consegna nel formato del §8.3 di sfida-dieci.md (concetti come ID NorthEuraLex).

Uso da riga di comando (sviluppo): python decifra.py <cartella_pacchetti> <uscita.json> [cache]

v3.1 (dopo la revisione R2): il pannello non si legge più da un pickle in cache; si
ricostruisce a ogni esecuzione dalle fonti fissate e la sua impronta (SHA-256 del contenuto
canonico) deve essere SHA_PANNELLO; le voci scartate dalla grafia si contano e sono parte
dell'impronta; rifiuta python -O.
v3.2 (seconda revisione R2): anche i caratteri che la traslitterazione scarta (CDLI, sanscrito)
si contano e sono parte dell'impronta del pannello.
v3.3 (terza revisione R2): nell'impronta anche i token CDLI scartati e le voci più corte di 3
sillabe (k1) o di 3 consonanti (k2). L'impronta copre l'intero contenuto del pannello, quindi
fissa anche i lessici di nomi derivati da Faker (i cui serbatoi il generatore controlla con
SHA_SERBATOI_NOMI); le fonti scaricate restano in cache solo come file, ognuno controllato da
SHA-256 a ogni lettura.
"""
import os, sys, re, io, csv, json, math, hashlib, collections, urllib.request
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import generatore_v3 as G          # solo funzioni pubbliche di grafia e la tabella dei concetti
G.esigi(not sys.flags.optimize, 'non eseguire con python -O')

SEME = 123
N_FINTE = 30000
LUNGHEZZE = range(3, 9)

# ---------------------------------------------------------------- fonti del pannello
NEL = G.NEL                                                  # stesso commit del generatore
CDLI_URL = 'https://media.githubusercontent.com/media/cdli-gh/data/d66b12b065af39a57d640576b4c7e098db5dac7f/cdliatf_unblocked.atf'
MW_URL = 'https://raw.githubusercontent.com/sanskrit-lexicon/csl-orig/6fc1ae9665faeac7297a693c717f944a2e98217d/v02/mw/mw.txt'
SHA_FONTI = {
    'cdli_atf.atf': '2896ec253767fa07fcaa5424af6fc25d6a047dc30b99c95f99d57ce75384d836',
    'mw.txt': 'e4641dc4384de459408368a9b34b2a13c90a19b0ecd4671f92c055b7578d0129',
}
# lingue NorthEuraLex del punto 103 che non sono tra le 38 del generatore
NEL_103 = {'kaz': 'kazako', 'dar': 'dargwa', 'mal': 'malayalam', 'bua': 'buriato', 'evn': 'evenki',
           'kal': 'groenlandese', 'ckt': 'ciukci', 'abk': 'abcaso', 'eus': 'basco'}


def scarica(url, nome, cache):
    os.makedirs(cache, exist_ok=True)
    p = os.path.join(cache, nome)
    if not os.path.exists(p):
        with urllib.request.urlopen(url, timeout=600) as r:
            open(p, 'wb').write(r.read())
    b = open(p, 'rb').read()
    atteso = SHA_FONTI.get(nome) or G.SHA_FILE.get(nome)
    assert hashlib.sha256(b).hexdigest() == atteso, 'fonte diversa da quella fissata: ' + nome
    return b


# ---------------------------------------------------------------- chiavi sillabiche
def skey_sillabe(sil):
    """sillabe scritte -> chiave k1 (serie, vocale), con q = k e z = s (come la v1)."""
    out = []
    for p in sil:
        c = p[:-1].upper()
        c = {'Q': 'K', 'Z': 'S'}.get(c, c)
        out.append((c, p[-1]))
    return tuple(out)


def skey(w):
    return skey_sillabe(w.split('-'))


def sk2(k):
    return tuple('T' if c == 'D' else c for c, v in k if c)


_TR = {'a': 'a', 'e': 'e', 'i': 'i', 'o': 'o', 'u': 'u', 'p': 'p', 'b': 'b', 'f': 'f', 'v': 'v', 't': 't',
       'd': 'd', 'k': 'k', 'g': 'g', 'q': 'k', 'c': 'k', 's': 's', 'z': 'z', 'm': 'm', 'n': 'n', 'r': 'r',
       'l': 'l', 'j': 'j', 'y': 'j', 'w': 'w', 'h': 'h', 'x': 'x'}


def translit_a_ridotta(s):
    """traslitterazione latina (CDLI, sanscrito dopo la mappa SLP1) -> segmenti ridotti."""
    s = s.lower().replace('š', '§').replace('sh', '§').replace('ṣ', 's').replace('ṭ', 't')
    s = s.replace('ḫ', 'h').replace('ḥ', 'h').replace('ŋ', 'ñ')
    out = []
    for ch in s:
        if ch == '§': out.append('sh')
        elif ch == 'ñ': out.append('ng')
        elif ch in _TR: out.append(_TR[ch])
        else: CARATTERI_SCARTATI[ch] += 1          # v3.2: contati, entrano nell'impronta
    return out


SCARTATE = collections.Counter()
CARATTERI_SCARTATI = collections.Counter()


def chiave_da_ridotta(rid, lessico='?'):
    if not rid or not any(t in G.VOCALI for t in rid):
        SCARTATE[lessico, 'senza vocali'] += 1
        return None
    try:
        return skey_sillabe(G.scrivi(rid))
    except AssertionError:
        SCARTATE[lessico, 'grafia'] += 1
        return None


# ---------------------------------------------------------------- pannello
def costruisci_pannello(cache):
    SCARTATE.clear(); CARATTERI_SCARTATI.clear()
    forms = G.leggi_csv(scarica(NEL + 'forms.csv', 'nel_forms.csv', cache))
    langs = {r['ID']: r for r in G.leggi_csv(scarica(NEL + 'languages.csv', 'nel_languages.csv', cache))}
    gen = sorted(l for l in G.NOMI_PER_LINGUA if l not in G.LINGUE_ESCLUSE)
    S = collections.defaultdict(set)
    fam = {}
    for r in forms:
        lid = r['Language_ID']
        if lid in G.LINGUE_ESCLUSE or not (lid in G.NOMI_PER_LINGUA or lid in NEL_103):
            continue
        nm = 'NEL:' + lid
        fam[nm] = langs[lid]['Family']
        k = chiave_da_ridotta(G.nel_a_ridotta(r['Segments']), nm)
        if k:
            S[nm].add(k)
    # CDLI (come build.py della sfida dieci)
    def cdli_word(tok):
        if re.search(r'[A-Z]', tok): return None
        tok = re.sub(r'\{[^}]*\}', '', tok); tok = re.sub(r'[\[\]#!?<>()\*\|]', '', tok)
        tok = re.sub(r'\d+', '', tok).replace('sz', 'š').replace('s,', 'ṣ').replace('t,', 'ṭ').replace("'", '')
        if not re.fullmatch(r'[a-zšṣṭŋḫ\-]+', tok) or '-' not in tok: return None
        return tok.replace('-', '')

    def clean(tok):
        tok = re.sub(r'\{[^}]*\}', '', tok); tok = re.sub(r'[\[\]#!?<>()\*\|]', '', tok)
        tok = re.sub(r'\d+', '', tok).replace('sz', 'š').replace('s,', 'ṣ').replace('t,', 'ṭ').replace("'", '')
        if re.search(r'[A-Z]', tok) or not re.fullmatch(r'[a-zšṣṭŋḫ\-]+', tok): return None
        return tok.replace('-', '')
    AKK = ('akk', 'sux', 'akk-x-oldbab', 'akk-x-stdbab', 'akk-x-neoass', 'akk-x-oldass', 'akk-x-neobab',
           'akk-x-midbab', 'akk-x-midass', 'akk-x-earakk', 'akk-x-ltebab')
    lang = None
    testo = scarica(CDLI_URL, 'cdli_atf.atf', cache).decode('utf8', errors='ignore')
    for line in testo.split('\n'):
        if line.startswith('&'): lang = None; continue
        if line.startswith('#atf: lang'): lang = line.split()[-1].strip(); continue
        if not lang or not re.match(r"^\d+'?\.", line): continue
        toks = line.split()[1:]
        if lang in AKK:
            nm = 'CDLI:sumerico' if lang == 'sux' else 'CDLI:accadico'
            for tok in toks:
                w = cdli_word(tok)
                if w:
                    k = chiave_da_ridotta(translit_a_ridotta(w), nm)
                    if k: S[nm].add(k)
                else:
                    SCARTATE[nm, 'token non parola'] += 1      # v3.3: contati
        Lg = 'sum' if lang == 'sux' else ('akk' if lang.startswith('akk') else None)
        if Lg:
            for tok in toks:
                cat = None
                if '{ki}' in tok: cat = 'GN'
                elif tok.startswith('{d}'): cat = 'DN'
                elif re.match(r'\{(disz|m|f|munus)\}', tok) and len(tok) > 6: cat = 'PN'
                if not cat: continue
                w = clean(tok)
                if w:
                    k = chiave_da_ridotta(translit_a_ridotta(w), 'nomi %s:%s' % (Lg, cat))
                    if k: S['nomi %s:%s' % (Lg, cat)].add(k)
                else:
                    SCARTATE['nomi %s:%s' % (Lg, cat), 'token non parola'] += 1
    del testo
    slp = {'A': 'a', 'I': 'i', 'U': 'u', 'f': 'ri', 'F': 'ri', 'x': 'li', 'E': 'ai', 'O': 'au', 'K': 'k', 'G': 'g',
           'N': 'n', 'c': 's', 'C': 's', 'j': 's', 'J': 's', 'Y': 'n', 'w': 't', 'W': 't', 'q': 'd', 'Q': 'd',
           'R': 'n', 'T': 't', 'D': 'd', 'P': 'p', 'B': 'b', 'S': 's', 'z': 's', 'M': '', 'H': '', 'h': ''}
    mw = scarica(MW_URL, 'mw.txt', cache).decode('utf8')
    for m in re.finditer(r'<k1>([^<\s]+)', mw):
        k = chiave_da_ridotta(translit_a_ridotta(''.join(slp.get(c, c) for c in m.group(1))), 'sanscrito')
        if k: S['sanscrito'].add(k)
    del mw
    fam['CDLI:accadico'] = 'Afro-Asiatic'; fam['CDLI:sumerico'] = 'Sumerian'; fam['sanscrito'] = 'Indo-European'
    # lessici di nomi (persone e luoghi) delle 38 lingue, dalle fonti pubbliche del generatore
    # (registro 16:43: test onomastico come il punto 88 e la lezione L7 della v1)
    vecchia = G.CARTELLA_CACHE
    G.CARTELLA_CACHE = cache
    Dg = G.carica_dati()
    G.CARTELLA_CACHE = vecchia
    for lid in Dg['ammesse']:
        nm = 'nomi:' + lid
        fam[nm] = langs[lid]['Family']
        for x in Dg['serbatoi'][lid]['persone'] + Dg['serbatoi'][lid]['luoghi']:
            k = chiave_da_ridotta(x['ridotta'], nm)
            if k:
                S[nm].add(k)
    for nm in list(S):
        if nm.startswith('nomi '):
            fam[nm] = 'Afro-Asiatic' if nm.startswith('nomi akk') else 'Sumerian'
    pann = {}
    for nm in sorted(S):
        k1 = frozenset(k for k in S[nm] if len(k) >= 3)
        k2 = frozenset(s for s in (sk2(k) for k in S[nm]) if len(s) >= 3)
        SCARTATE[nm, 'chiave k1 sotto 3 sillabe'] += sum(1 for k in S[nm] if len(k) < 3)      # v3.3
        SCARTATE[nm, 'scheletro k2 sotto 3 consonanti'] += sum(1 for k in S[nm] if len(sk2(k)) < 3)
        pann[nm] = (fam[nm], k1, k2)
    return pann


def impronta_pannello(pann):
    """SHA-256 del contenuto canonico del pannello e delle voci scartate (v3.1)."""
    h = hashlib.sha256()
    for nm in sorted(pann):
        fam, k1, k2 = pann[nm]
        h.update(json.dumps([nm, fam, sorted('-'.join(c + v for c, v in k) for k in k1),
                             sorted('-'.join(k) for k in k2)], ensure_ascii=True).encode())
    h.update(json.dumps(sorted([list(k) + [n] for k, n in SCARTATE.items()]), ensure_ascii=True).encode())
    h.update(json.dumps(sorted([[c, n] for c, n in CARATTERI_SCARTATI.items()]), ensure_ascii=True).encode())
    return h.hexdigest()


SHA_PANNELLO = 'f4f062c9d55af6ba50ac0fffbbeb64434c54e377bda503b6f1b33dc92da75372'     # fissato al congelamento della v3.3


# ---------------------------------------------------------------- stato del decifratore
FAMIGLIE_GEN = ['Afro-Asiatic', 'Dravidian', 'Indo-European', 'Japonic', 'Kartvelian', 'Koreanic',
                'Sino-Tibetan', 'Turkic', 'Uralic']


def prepara(cache):
    """Carica pannello e insieme delle lingue del generatore (dal codice pubblico e da NEL)."""
    pann = costruisci_pannello(cache)
    langs = {r['ID']: r for r in G.leggi_csv(scarica(NEL + 'languages.csv', 'nel_languages.csv', cache))}
    # insieme delle lingue del generatore: le 38 lingue NEL della tabella dei nomi che sono
    # nel pannello (l'elenco esatto è nel codice pubblico del generatore e nelle sue chiavi
    # di sviluppo: 38 lingue in 9 famiglie, collaudo v2)
    ins = {}
    for l in sorted(G.NOMI_PER_LINGUA):
        if l in G.LINGUE_ESCLUSE:
            continue
        ins.setdefault(langs[l]['Family'], []).append(l)
    assert sorted(ins) == FAMIGLIE_GEN and sum(len(v) for v in ins.values()) == 38, ins
    G.esigi(len(pann) == 94, 'pannello: %d lessici' % len(pann))
    imp = impronta_pannello(pann)
    G.esigi(SHA_PANNELLO is None or imp == SHA_PANNELLO, 'pannello diverso da quello fissato: ' + imp)
    return {'pannello': pann, 'insieme': ins, 'impronta_pannello': imp, 'scartate': sum(SCARTATE.values()),
            'caratteri_scartati': sum(CARATTERI_SCARTATI.values()),
            'nomi_lingue': {l: langs[l]['Name'] for v in ins.values() for l in v}}


# ---------------------------------------------------------------- parser
SYL = set(G.SILLABARIO) | set(G.SEGNI_SENZA_VALORE)
LOGO = set(G.LOGOGRAMMI)


def carica(corpus_txt, esame_txt):
    docs = []
    for l in corpus_txt.split('\n'):
        if not l.strip():
            continue
        l = l.replace('[ ]', '[_]')
        t = l.split(); toks = []
        for x in t[1:]:
            if x == '[...]': toks.append(('BRK', x))
            elif re.fullmatch(r'\d+', x): toks.append(('NUM', int(x)))
            elif x in LOGO: toks.append(('LOG', x))
            else: toks.append(('W', x.replace('[_]', '[ ]')))
        docs.append(dict(id=t[0], site=t[0].split('-')[0], toks=toks))
    gl, cl, sez = [], [], None
    for l in esame_txt.split('\n'):
        if l.startswith('PAROLE DA GLOSSARE'): sez = gl; continue
        if l.startswith('PAROLE DA CLASSIFICARE'): sez = cl; continue
        m = re.match(r'^(\d+)\.? (.*)$', l)        # registro 16:5x: la v2 scrive "1 parola", senza punto
        if m and sez is not None:
            sez.append(m.group(2).strip())
    assert len(gl) == 10 and len(cl) == 10, (len(gl), len(cl))
    return docs, gl, cl


def intact(w): return '[ ]' not in w
def sylls(w): return w.split('-')


def compatibile(a, b):
    x, y = a.split('-'), b.split('-')
    return len(x) == len(y) and all(p == q or p == '[ ]' or q == '[ ]' for p, q in zip(x, y))


# ---------------------------------------------------------------- passo 2: struttura (strut.py)
def analizza(docs, gl, cl):
    from scipy.stats import fisher_exact
    R = dict(gl=gl, cl=cl)
    words = lambda d: [x for t, x in d['toks'] if t == 'W']
    occ = collections.Counter(w for d in docs for w in words(d))
    # (c) formula: sequenza di 4+ parole intere consecutive presente in 2+ documenti; si
    # contano i documenti con una sequenza compatibile (segni perduti come jolly); formula
    # se compatibile in 3+ documenti; si tiene la più lunga
    runs = []
    for d in docs:
        run = []
        for t, x in d['toks']:
            if t == 'W': run.append(x)
            else:
                if run: runs.append((d['id'], run)); run = []
        if run: runs.append((d['id'], run))
    seqc = collections.defaultdict(set)
    for i, r in runs:
        for n in range(4, len(r) + 1):
            for j in range(len(r) - n + 1):
                s = tuple(r[j:j + n])
                if all(intact(w) for w in s):
                    seqc[s].add(i)
    cand = [s for s, v in seqc.items() if len(v) >= 2]
    forms = []
    for s in sorted(cand, key=lambda s: (-len(s), s)):
        dd = set()
        for i, r in runs:
            for j in range(len(r) - len(s) + 1):
                if all(compatibile(a, b) for a, b in zip(s, r[j:j + len(s)])):
                    dd.add(i); break
        if len(dd) >= 3:
            forms.append((s, dd))
    forms = [(s, dd) for s, dd in forms if not any(len(o) > len(s) and any(o[k:k + len(s)] == s for k in range(len(o) - len(s) + 1)) for o, _ in forms)]
    R['formule'] = [(s, len(dd)) for s, dd in forms]
    fseq = forms[0][0] if forms else ()
    fwords = set(w for s, _ in forms for w in s)
    fdocs = set(i for _, dd in forms for i in dd)
    for d in docs:
        ws = words(d); ts = [t for t, _ in d['toks']]
        if d['id'] in fdocs: d['type'] = 'votivo'
        elif 'LOG' in ts: d['type'] = 'merci'
        elif 'NUM' in ts: d['type'] = 'nomi'
        elif 1 <= len(ws) <= 2: d['type'] = 'etichetta'
        else: d['type'] = 'altro'
    R['tipi_doc'] = collections.Counter(d['type'] for d in docs)
    # totali (parola seguita dal numero, ovunque nel documento, con somma dei numeri precedenti:
    # la v1 guardava solo l'ultima posizione; il "mancante" segue il totale — registro)
    totc = collections.defaultdict(lambda: [0, 0])
    for d in docs:
        tk = d['toks']
        if d['type'] not in ('merci', 'nomi'): continue
        for i in range(1, len(tk) - 1):
            if tk[i][0] == 'W' and tk[i + 1][0] == 'NUM' and (i + 2 == len(tk) or (i + 3 <= len(tk) and tk[i + 2][0] == 'W')):
                prev = [x for t, x in tk[:i] if t == 'NUM']
                if len(prev) >= 1:
                    w = tk[i][1]; totc[w][1] += 1; totc[w][0] += (sum(prev) == tk[i + 1][1])
    tot = [w for w, (a, b) in totc.items() if b >= 5 and a / b >= 0.8]
    R['totale'] = {w: totc[w] for w in tot}
    mc = collections.Counter()
    for d in docs:
        tk = d['toks']
        if len(tk) >= 2 and tk[-1][0] == 'NUM' and tk[-2][0] == 'W' and len(tk) >= 4 and tk[-3][0] == 'NUM':
            w = tk[-2][1]
            if not any(compatibile(w, t) for t in tot) and len(tk) >= 4 and tk[-4][0] == 'W' and any(compatibile(tk[-4][1], t) for t in tot):
                mc[w] += 1
    manc = [w for w, c in mc.items() if c >= 5]
    R['mancante'] = {w: mc[w] for w in manc}
    # logogrammi
    ev = []
    for d in docs:
        tk = d['toks']
        for i, (t, x) in enumerate(tk):
            if t != 'LOG': continue
            adj = set()
            if i > 0 and tk[i - 1][0] == 'W': adj.add(tk[i - 1][1])
            if i + 1 < len(tk) and tk[i + 1][0] == 'W': adj.add(tk[i + 1][1])
            ev.append((x, adj))
    logc = collections.Counter(x for x, _ in ev)
    assoc = {}
    for w in sorted(set(w for _, a in ev for w in a)):
        for L in sorted(logc):
            a = sum(1 for x, ad in ev if x == L and w in ad); b = sum(1 for x, ad in ev if x != L and w in ad)
            c = logc[L] - a; dd = len(ev) - logc[L] - b
            if a >= 3:
                p = fisher_exact([[a, b], [c, dd]], alternative='greater')[1]
                if p < 0.01 and (w not in assoc or p < assoc[w][1]): assoc[w] = (L, p, a, b)
    R['logo'] = assoc
    # liste nome + numero
    first = collections.Counter(); nonfirst = collections.defaultdict(set); between = collections.Counter()
    for d in docs:
        if d['type'] != 'nomi': continue
        ent = []; cur = []
        for t, x in d['toks']:
            if t == 'W': cur.append(x)
            elif t == 'NUM':
                if cur: ent.append(cur); cur = []
        if cur: ent.append(cur)
        for e in ent:
            first[e[0]] += 1
            for w in e[1:]: nonfirst[w].add(d['id'])
        for e in ent:
            if len(e) == 3: between[e[1]] += 1
    R['first'] = first
    roles = [w for w, s in nonfirst.items() if len(s) >= 3]
    kin = [w for w, c in between.items() if c >= 3]
    R['ruoli'] = {w: len(nonfirst[w]) for w in roles}; R['parentela'] = {w: between[w] for w in kin}
    nome = set(w for w in occ if first[w] / occ[w] >= 0.5)
    comuni = set(tot) | set(manc) | fwords | set(assoc) | set(roles) | set(kin)
    R['nome'] = nome; R['comuni'] = comuni
    sec = collections.defaultdict(set)
    for d in docs:
        if d['type'] == 'merci' and len(d['toks']) >= 2 and d['toks'][1][0] == 'W':
            sec[d['toks'][1][1]].add(d['id'])
    R['seconda'] = {w: len(s) for w, s in sec.items() if len(s) >= 3}
    pos = collections.defaultdict(collections.Counter); inlab = collections.Counter(); firstnn = collections.Counter()
    wd = collections.defaultdict(set); ws_ = collections.defaultdict(set)
    for d in docs:
        tk = d['toks']
        for i, (t, x) in enumerate(tk):
            if t != 'W': continue
            lab = 'first' if i == 0 else ('last' if i == len(tk) - 1 else ('second' if i == 1 else 'i%d' % i))
            pos[x][lab] += 1; wd[x].add(d['id']); ws_[x].add(d['site'])
            if d['type'] == 'etichetta': inlab[x] += 1
            elif i == 0 and not (len(tk) > 1 and tk[1][0] == 'NUM'): firstnn[x] += 1
    nform = collections.Counter(x for d in docs if d['id'] in fdocs for t, x in d['toks'] if t == 'W')
    R.update(nform=nform, occ=occ, pos=pos, inlab=inlab, firstnn=firstnn, wd=wd, ws=ws_, docs=docs, fwords=fwords, fseq=fseq)
    near = collections.Counter()
    for d in docs:
        wl = words(d)
        for i, w in enumerate(wl):
            for j in (i - 1, i + 1):
                if 0 <= j < len(wl) and (wl[j] in R['ruoli'] or wl[j] in R['parentela']): near[w] += 1
    R['near'] = near
    return R


# ---------------------------------------------------------------- passo 3: identità (ident.py)
def pb_pvalue(qs, k):
    d = np.zeros(len(qs) + 1); d[0] = 1
    for q in qs:
        d[1:] = d[1:] * (1 - q) + d[:-1] * q; d[0] *= (1 - q)
    return float(min(1.0, max(0.0, d[k:].sum()))), float(sum(qs))


class CondMarkov:
    def __init__(s, keys):
        st = sorted(set(x for k in keys for x in k)); s.st = st; idx = {x: i for i, x in enumerate(st)}
        n = len(st); s.A = np.zeros((n, n)); s.S = np.zeros(n); s.E = np.zeros(n)
        for k in keys:
            s.S[idx[k[0]]] += 1; s.E[idx[k[-1]]] += 1
            for a, b in zip(k, k[1:]): s.A[idx[a], idx[b]] += 1
        tot_out = s.A.sum(1) + s.E
        s.A = s.A / np.maximum(tot_out, 1)[:, None]; s.E = s.E / np.maximum(tot_out, 1); s.S = s.S / s.S.sum()

    def gen(s, L, n, rng):
        beta = [s.E.copy()]
        for _ in range(L - 1): beta.append(s.A @ beta[-1])
        p = s.S * beta[L - 1]
        if p.sum() <= 0:
            return []
        p = p / p.sum()
        cur = rng.choice(len(p), size=n, p=p); out = [cur]
        for r in range(L - 2, -1, -1):
            W = s.A[cur] * beta[r][None, :]; W /= W.sum(1, keepdims=True)
            u = rng.random(n)[:, None]; cur = (W.cumsum(1) < u).sum(1); cur = np.minimum(cur, len(s.st) - 1); out.append(cur)
        M = np.stack(out, 1)
        return [tuple(s.st[i] for i in row) for row in M]


def identita(stato, docs):
    pann = stato['pannello']; NC = len(pann)
    types = sorted(set(x for d in docs for t, x in d['toks'] if t == 'W' and intact(x) and '*' not in x))
    keys = [skey(w) for w in types]
    M = CondMarkov(keys); rng = np.random.default_rng(SEME)
    FK = {L: M.gen(L, N_FINTE, rng) for L in LUNGHEZZE}
    FC1 = {L: collections.Counter(FK[L]) for L in FK}
    FC2 = {}
    for L in FK:
        c = collections.Counter()
        for f, n in FC1[L].items():
            c[sk2(f)] += n
        FC2[L] = c
    k1 = sorted(set(k for k in keys if len(k) >= 3))
    k2w = sorted(set(k for k in keys if len(sk2(k)) >= 3))
    res = {}
    for nm, (fam, S1, S2) in pann.items():
        q = {L: (sum(n for f, n in FC1[L].items() if f in S1) + 0.5) / (len(FK[L]) + 1) for L in FK if FK[L]}
        qs = [q[min(len(k), 8)] for k in k1 if min(len(k), 8) in q]; hits = [k for k in k1 if k in S1]
        p, e = pb_pvalue(qs, len(hits)); v = sum(x * (1 - x) for x in qs)
        res['k1|' + nm] = dict(fam=fam, n=len(k1), h=len(hits), e=e, p=p, z=(len(hits) - e) / math.sqrt(v) if v > 0 else 0.0,
                               hits=['-'.join(c.lower() + w for c, w in k) for k in hits])
        cache = {}; qs = []
        for k in k2w:
            Lk = min(len(k), 8); sl = len(sk2(k))
            if (Lk, sl) not in cache:
                tot = sum(n for f, n in FC2.get(Lk, {}).items() if len(f) == sl)
                hit = sum(n for f, n in FC2.get(Lk, {}).items() if len(f) == sl and f in S2)
                if tot < 100:
                    tot = sum(n for LL in FC2 for f, n in FC2[LL].items() if len(f) == sl)
                    hit = sum(n for LL in FC2 for f, n in FC2[LL].items() if len(f) == sl and f in S2)
                cache[(Lk, sl)] = (hit + 0.5) / (tot + 1)
            qs.append(cache[(Lk, sl)])
        hits = [k for k in k2w if sk2(k) in S2]
        p, e = pb_pvalue(qs, len(hits)); v = sum(x * (1 - x) for x in qs)
        res['k2|' + nm] = dict(fam=fam, n=len(k2w), h=len(hits), e=e, p=p, z=(len(hits) - e) / math.sqrt(v) if v > 0 else 0.0,
                               hits=['-'.join(c.lower() + w for c, w in k) for k in hits])
    out = {'NC': NC, 'pass': {}}
    for kk in ('k1', 'k2'):
        Rr = {nm[3:]: r for nm, r in res.items() if nm.startswith(kk)}
        ps = []
        for nm, r in sorted(Rr.items()):
            if r['p'] < 0.01 / NC and len(set(r['hits'])) >= 2:
                other = max([x['z'] for m, x in Rr.items() if x['fam'] != r['fam']])
                if r['z'] - other >= 2: ps.append(nm)
        out['pass'][kk] = ps
        top = sorted(Rr.items(), key=lambda x: (x[1]['p'], x[0]))[:5]
        out['top_' + kk] = [[nm, r['fam'], r['n'], r['h'], round(r['e'], 3), float('%.3g' % r['p']), round(float(r['z']), 2), r['hits'][:6]] for nm, r in top]
    # candidato unico: passa in una chiave (o in tutte e due con la stessa famiglia)
    passati = sorted(set(out['pass']['k1']) | set(out['pass']['k2']))
    fams = sorted(set(pann[nm][0] for nm in passati))
    out['passati'] = passati
    out['candidato'] = None
    if len(fams) == 1:
        # se passano più lessici della stessa famiglia, quello con il p più piccolo
        best = min(passati, key=lambda nm: (min(res.get('k1|' + nm, {'p': 1})['p'], res.get('k2|' + nm, {'p': 1})['p']), nm))
        out['candidato'] = best
        out['famiglia_candidato'] = fams[0]
    elif len(fams) > 1:
        out['conflitto'] = fams
    return out


# ---------------------------------------------------------------- passo 4-6: stime (estimate.py)
def ent(p):
    p = [x for x in p if x > 0]; return -sum(x * math.log(x) for x in p)


def jsd(a, b):
    keys = sorted(set(a) | set(b)); A = sum(a.values()); B = sum(b.values())
    p = np.array([a[k] / A for k in keys]); q = np.array([b[k] / B for k in keys]); m = (p + q) / 2
    f = lambda x, y: sum(xi * math.log(xi / yi) for xi, yi in zip(x, y) if xi > 0)
    return 0.5 * f(p, m) + 0.5 * f(q, m)


def affix(types):
    ts = [tuple(w.split('-')) for w in types]; S = set(ts)
    multi = [t for t in ts if len(t) >= 2]
    stems = collections.Counter(t[:-1] for t in multi)
    a = sum(1 for t in multi if stems[t[:-1]] >= 2) / max(len(multi), 1)
    b = sum(1 for t in ts if len(t) >= 2 and t[:-1] in S) / max(len(ts), 1)
    return a, b


# concetti di risposta (tabella del §4.4 della v1 tradotta negli ID NorthEuraLex del generatore)
C_TOTALE, C_MANCANTE = G.CONCETTO_TOTALE, G.CONCETTO_MANCANTE
C_DARE, C_RICEVERE, C_FIGLIO, C_LAVORATORE, C_VASO = '898_give', '886_receive', '204_son', '417_worker', '345_pot'
LOGF = {'GRA': '176_grain', 'OLE': '357_oil', 'OVIS': '137_sheep', 'SUS': '138_pig', 'BOS': '134_cow',
        'TELA': '365_cloth', 'VAS': '345_pot', 'VIN': '361_milk', 'FIC': '172_apple', 'CAP': '137_sheep'}
for _c in (C_TOTALE, C_MANCANTE, C_DARE, C_RICEVERE, C_FIGLIO, C_LAVORATORE, C_VASO) + tuple(LOGF.values()):
    assert _c in G.CAMPO_DI, _c


def campo(c): return G.CAMPO_DI[c]


def posteriori(stato, Part, idr):
    """famiglia e lingua: priore del generatore x fattori del §3.4 (5 alla famiglia e alla lingua
    del candidato che passa), riscalato a 1 - P(art)."""
    ins = stato['insieme']
    pf = {f: 1.0 / len(ins) for f in ins}
    cand = idr.get('candidato')
    fc = idr.get('famiglia_candidato')
    if cand and fc in pf:
        pf[fc] *= 5
    s = sum(pf.values())
    fam = {f: (1 - Part) * v / s for f, v in pf.items()}
    fam['artificiale'] = Part
    lng = {}
    for f, ls in ins.items():
        w = {l: 1.0 for l in ls}
        if cand and cand.split(':', 1)[0] in ('NEL', 'nomi') and cand.split(':', 1)[1] in w:
            w[cand.split(':', 1)[1]] *= 5
        t = sum(w.values())
        for l in ls:
            lng[l] = fam[f] * w[l] / t
    lng['artificiale'] = Part
    return fam, lng


def decifra(stato, corpus_txt, esame_txt):
    docs, gl, cl = carica(corpus_txt, esame_txt)
    R = analizza(docs, gl, cl)
    occ = R['occ']
    idr = identita(stato, docs)
    types = sorted(w for w in occ if intact(w) and '*' not in w)
    syl = [s for w in types for s in sylls(w) if not s.startswith('*')]
    vc = collections.Counter(s[-1] for s in syl); n = sum(vc.values())
    vs = [vc[v] / n for v in 'aeiou']; kv = sum(1 for x in vs if x >= 0.03)
    V = ent(vs) / math.log(kv) if kv > 1 else 0.0
    sc = collections.Counter(s[:-1] for s in syl); cs = [c / n for c in sc.values() if c / n >= 0.02]; cs = [c / sum(cs) for c in cs]
    C = ent(cs) / math.log(len(cs)) if len(cs) > 1 else 0.0
    LRV = 2 if V >= 0.97 else (0.6 if V <= 0.90 else 1); LRC = 2 if C >= 0.95 else (0.6 if C <= 0.85 else 1)
    nome = [w for w in types if w in R['nome']]; com = [w for w in types if w in R['comuni']]
    if len(nome) < 8 or len(com) < 8:
        zN = None; LRN = 1
    else:
        cnt = lambda ws: collections.Counter(s for w in ws for s in sylls(w))
        obs = jsd(cnt(nome), cnt(com)); allw = nome + com; rg = np.random.default_rng(SEME); null = []
        for _ in range(1000):
            perm = list(rg.permutation(allw)); null.append(jsd(cnt(perm[:len(nome)]), cnt(perm[len(nome):])))
        sd = float(np.std(null))
        zN = (obs - float(np.mean(null))) / sd if sd > 0 else 0.0
        LRN = 0.5 if zN >= 2 else (1.5 if zN < 1 else 1)
    a0, b0 = affix(types)
    Mk = CondMarkov([tuple(w.split('-')) for w in types]); rg = np.random.default_rng(SEME)
    lens = collections.Counter(len(w.split('-')) for w in types); na = []
    for _ in range(200):
        fk = []
        for L, c in sorted(lens.items()):
            fk += ['-'.join(x) for x in Mk.gen(L, c, rg)]
        na.append(affix(sorted(set(fk)))[0])
    sdA = float(np.std(na))
    zA = (a0 - float(np.mean(na))) / sdA if sdA > 0 else 0.0
    LRA = 0.67 if zA >= 2 else 1
    LRI = 0.25 if (idr['passati'] and 'conflitto' not in idr) else 1
    LR = min(4, max(0.25, LRV * LRC * LRN * LRA * LRI)); odds = LR * 0.25 / 0.75; Part = odds / (1 + odds)
    fam, lng = posteriori(stato, Part, idr)
    # --- significati (tabella del §4.4 della v1) ---
    tot = R['totale']; manc = R['mancante']; logo = R['logo']; nxn = R['parentela']; roles = R['ruoli']; sec = R['seconda']
    fseq = R['fseq']

    def verbo_formula(w):
        if not fseq or w not in fseq: return False
        i = fseq.index(w)
        return i == 1 or i == len(fseq) - 2

    def rules(w):
        o = occ[w] or 1; out = []
        if w in tot:
            out.append((C_TOTALE, 0.90 * min(1, tot[w][1] / o), 'totale, s=%d/%d' % (tot[w][1], o)))
        if w in manc: out.append((C_MANCANTE, 0.50 * min(1, manc[w] / o), 'mancante'))
        if w in logo:
            L = logo[w][0]; a = logo[w][2]
            out.append((LOGF[L], 0.35 * min(1, a / o), 'associata a %s (p=%.3g), s=%d/%d' % (L, logo[w][1], a, o)))
        if verbo_formula(w): out.append((C_DARE, 0.15 * min(1, R['nform'][w] / o), 'formula, posizione di verbo'))
        if w in sec: out.append((C_DARE if w in R['fwords'] else C_RICEVERE, 0.15 * min(1, sec[w] / o), 'seconda posizione nelle merci'))
        if w in nxn: out.append((C_FIGLIO, 0.25 * min(1, nxn[w] / o), 'N X N'))
        if w in roles: out.append((C_LAVORATORE, 0.05, 'ricorrente non iniziale nelle liste di nomi'))
        if w and R['inlab'][w] / o >= 0.5: out.append((C_VASO, 0.03, 'etichetta (%d/%d)' % (R['inlab'][w], o)))
        out.append((C_LAVORATORE, 0.02, 'nessuna evidenza'))
        return out
    FALL = [C_LAVORATORE, C_VASO, C_FIGLIO]
    mult = collections.Counter(gl); seen = collections.defaultdict(list); sig = []
    for w in gl:
        rs = rules(w); used = [c for c, _, _ in seen[w]]
        pick = None
        for r in rs:
            if r[0] not in used: pick = r; break
        if pick is None:
            for c in FALL:
                if c not in used: pick = (c, 0.02, 'ripiego per voce ripetuta'); break
        c, conf, why = pick
        if mult[w] > 1: conf = conf / mult[w]; why += '; voce ripetuta x%d' % mult[w]
        seen[w].append(pick); sig.append([w, c, campo(c), round(conf, 4), why])
    # --- classificazioni (§4.5 della v1) ---
    cls = []
    for w in R['cl']:
        o = occ[w] or 1; p = {'persona': 0.4, 'luogo': 0.2, 'comune': 0.4}; why = []
        if R['first'][w] / o >= 0.5: p['persona'] *= 3; why.append('prima posizione %d/%d' % (R['first'][w], o))
        if R['near'][w] > 0: p['persona'] *= 2; why.append('accanto a ruolo/parentela')
        lab = R['inlab'][w] + R['firstnn'][w]
        if len(R['ws'][w]) >= 2 and len(R['wd'][w]) >= 3 and lab / o >= 0.5: p['luogo'] *= 3; why.append('etichette/prima senza numero')
        if w in R['comuni']: p['comune'] *= 4; why.append('comune sicura')
        pc = R['pos'][w]
        if sum(pc.values()) >= 3:
            lab2, c2 = sorted(pc.items(), key=lambda x: (-x[1], x[0]))[0]
            if lab2 != 'first' and c2 / sum(pc.values()) >= 0.7: p['comune'] *= 2; why.append('posizione fissa')
        if w in gl: p['comune'] *= 2; why.append('anche tra le glosse')
        s = sum(p.values()); p = {k: v / s for k, v in p.items()}
        best = max(p.values()); ans = [k for k in ('comune', 'persona', 'luogo') if abs(p[k] - best) < 1e-12][0]
        cls.append([w, ans, {k: round(v, 4) for k, v in p.items()}, '; '.join(why) or 'nessun indizio'])
    return {'P_art': round(Part, 4),
            'famiglia': {k: round(v, 5) for k, v in sorted(fam.items())},
            'lingua': {k: round(v, 6) for k, v in sorted(lng.items())},
            'significati': sig, 'classi': cls,
            'diagnostica': {'V': round(V, 4), 'C': round(C, 4), 'zN': None if zN is None else round(float(zN), 3),
                            'zA': round(float(zA), 3), 'LR': {'V': LRV, 'C': LRC, 'N': LRN, 'A': LRA, 'I': LRI, 'tot': LR},
                            'identita': dict({k: idr[k] for k in ('NC', 'pass', 'passati', 'candidato', 'top_k1', 'top_k2')},
                                             famiglia_candidato=idr.get('famiglia_candidato')),
                            'conflitto': idr.get('conflitto'),
                            'totale': sorted(tot), 'mancante': sorted(manc), 'formula': list(fseq),
                            'logo': {w: v[0] for w, v in sorted(logo.items())}, 'ruoli': sorted(roles),
                            'parentela': sorted(nxn), 'tipi_doc': dict(sorted(R['tipi_doc'].items()))}}


if __name__ == '__main__':
    import time
    cart, usc = sys.argv[1], sys.argv[2]
    cache = sys.argv[3] if len(sys.argv) > 3 else 'cache-sfida-scala'
    st = prepara(cache)
    out = {}
    for f in sorted(os.listdir(cart)):
        if f.endswith('_corpus.txt'):
            sig = f[:-len('_corpus.txt')]
            t = time.time()
            out[sig] = decifra(st, open(os.path.join(cart, f)).read(), open(os.path.join(cart, sig + '_esame.txt')).read())
            print(sig, '%.1fs' % (time.time() - t), 'P_art', out[sig]['P_art'], 'passa', out[sig]['diagnostica']['identita']['passati'], flush=True)
    json.dump(out, open(usc, 'w'), ensure_ascii=False, indent=1, sort_keys=True)
