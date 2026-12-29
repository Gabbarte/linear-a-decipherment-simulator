#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
riscontro.py — F16, riscontro indipendente dei punteggi e lettura descrittiva della prova.

NON fa parte dei file congelati e nessuna regola lo usa. Scritto il 29/12/2026, dopo la prova.
1. Ricalcola le sei misure da PROTOCOL.md, senza importare correggi.py, e le confronta con i
   punteggi del correttore congelato.
2. Controlla quanto le regole dipendono dal seme del bootstrap (300 semi) e da un solo pacchetto.
3. Scompone i risultati (da dove viene il guadagno, classi, significati). È lettura descrittiva:
   niente di quello che esce dal punto 3 era stato fissato prima della prova.

Uso: python riscontro.py <cartella della prova> <punteggi.json> <vocali.json> <uscita.json>
"""
import sys, os, json, math, collections
import numpy as np
from scipy import stats

cart, f_punti, f_vocali, uscita = sys.argv[1:5]
D = json.load(open(os.path.join(cart, 'consegne.json')))
sigle = sorted(D); n = len(sigle)
K = {s: json.load(open(os.path.join(cart, 'chiavi', s + '.json'))) for s in sigle}
A = json.load(open(f_punti))['aggregato']
VOC = json.load(open(f_vocali))['per_pacchetto']
FAM = sorted(K[sigle[0]]['insieme_lingue'])
assert len(FAM) == 9
STRUTTURA = ('totale', 'mancante', 'associata')
out = {}


def ln(p):
    return math.log(max(p, 0.01))


# ---------- 1. misure ricalcolate
righe = []
for s in sigle:
    d, k = D[s], K[s]
    art = k['scenario'] == 'artificiale'
    fam = 'artificiale' if art else k['lingua']['famiglia']
    prior = 0.25 if art else 0.75 / 9
    glosse = list(zip(d['significati'], k['esame']['glosse']))
    esatte = [m[1] == g['concetto'] for m, g in glosse]
    campo = [m[2] == g['campo'] for m, g in glosse]
    strutt = [(m[4] if len(m) > 4 else '').startswith(STRUTTURA) for m, _ in glosse]
    idr = d['diagnostica']['identita']
    righe.append({
        's': s, 'art': art, 'fam': fam, 'lingua': None if art else k['lingua']['nel_id'], 'P_art': d['P_art'],
        'dF': ln(d['famiglia'].get(fam, 0.0)) - ln(prior),
        'dF_reale': 0.0 if art else ln(d['famiglia'].get(fam, 0.0) / (1 - d['P_art'])) - ln(1 / 9),
        'dB': (d['P_art'] - art) ** 2 - (0.25 - art) ** 2,
        'C': sum(m[1] == c['classe'] for m, c in zip(d['classi'], k['esame']['classi'])), 'Cn': len(d['classi']),
        'M': sum(1.0 if e else 0.5 * f for e, f in zip(esatte, campo)), 'Mn': len(glosse),
        'esatti': sum(esatte), 'esatti_resto': sum(e and not t for e, t in zip(esatte, strutt)),
        'campi': collections.Counter(g['campo'] for _, g in glosse),
        'passa': bool(idr['passati']), 'candidato': idr['candidato'], 'fam_candidato': idr['famiglia_candidato'],
        'cambi': len(k['cambi']), 'quota_scambi': k['quota_scambi_estratta']})
col = lambda c: np.array([r[c] for r in righe], float)
reale = col('art') == 0; passa = col('passa') == 1
nomi_campi = sorted({c for r in righe for c in r['campi']})
CM = np.array([[r['campi'][c] for c in nomi_campi] for r in righe], float)


def misure(w):
    """w: pesi dei pacchetti, una riga per ricampionamento."""
    wr = w * reale; cs = w @ CM
    return {'dF': (w @ col('dF')) / w.sum(1), 'dF_reale': (wr @ col('dF_reale')) / wr.sum(1),
            'dB': (w @ col('dB')) / w.sum(1), 'C_quota': (w @ col('C')) / (w @ col('Cn')),
            'dM': (w @ col('M')) / (w @ col('Mn')) - 0.5 * cs.max(1) / cs.sum(1),
            'M_quota_resto': (w @ col('esatti_resto')) / (w @ col('Mn'))}


mie = {k: float(v[0]) for k, v in misure(np.ones((1, n))).items()}
scarto = max(abs(v - A[k]) for k, v in mie.items())
assert scarto < 1e-9, 'misure diverse da quelle del correttore'
out['misure_ricalcolate'] = mie; out['scarto_massimo_dal_correttore'] = scarto


# ---------- 2. stabilità delle regole (PROTOCOL.md, "Decision rules")
def regole(q):
    lo, hi = (lambda k: q[k][0]), (lambda k: q[k][1])
    return {'F': 'F-danno' if hi('dF') <= -.5 else 'F-pos' if lo('dF') >= .5 and lo('dF_reale') >= .5 else
                 'F-art' if lo('dF') >= .5 and hi('dF_reale') < .5 else 'F-neg' if hi('dF') < .5 else 'F-indeterminato',
            'A': 'A-pos' if hi('dB') <= -.05 else 'A-danno' if lo('dB') >= .05 else
                 'A-neg' if lo('dB') > -.05 and hi('dB') < .05 else 'A-indeterminato',
            'C': 'C-pos' if lo('C_quota') >= .45 else 'C-debole' if lo('C_quota') > 1 / 3 else 'C-neg',
            'M': 'M-pos' if lo('dM') >= .10 else 'M-neg' if hi('dM') < .10 else 'M-indeterminato',
            'M-struttura': 'sì' if hi('M_quota_resto') <= .03 else 'no' if lo('M_quota_resto') > .03 else 'indeterminato'}


pct = lambda m: {k: np.percentile(v, [5, 95]) for k, v in m.items()}
semi = collections.defaultdict(collections.Counter); senza = collections.defaultdict(collections.Counter)
estremi = collections.defaultdict(list)
for seme in range(1000, 1300):
    w = np.random.default_rng(seme).multinomial(n, np.full(n, 1 / n), size=10000).astype(float)
    q = pct(misure(w))
    for k, v in regole(q).items(): semi[k][v] += 1
    for k, v in q.items(): estremi[k].append(v)
g = np.random.default_rng(5)
for j in range(n):
    p = np.full(n, 1 / (n - 1)); p[j] = 0
    for k, v in regole(pct(misure(g.multinomial(n - 1, p, size=4000).astype(float)))).items(): senza[k][v] += 1
out['regole_300_semi'] = {k: dict(v) for k, v in semi.items()}
out['regole_senza_un_pacchetto'] = {k: dict(v) for k, v in senza.items()}
out['estremi_300_semi'] = {k: {'lo': [float(np.min(v, 0)[0]), float(np.max(v, 0)[0])],
                               'hi': [float(np.min(v, 0)[1]), float(np.max(v, 0)[1])]} for k, v in estremi.items()}

# ---------- 3. lettura descrittiva
np_, ns = int(passa.sum()), int((passa & [r['fam_candidato'] != r['fam'] for r in righe]).sum())
out['identita'] = {
    'passaggi': [{k: r[k] for k in ('s', 'fam', 'lingua', 'candidato', 'cambi', 'quota_scambi')} for r in righe if r['passa']],
    'reali': int(reale.sum()), 'passaggi_reali': int((passa & reale).sum()), 'famiglie_sbagliate': ns,
    'limite_superiore_esatto_95_quota_sbagliata': float(stats.beta.ppf(0.95, ns + 1, np_ - ns)),
    'guadagno_per_passaggio_dato_reale': math.log(5 / 13) - math.log(1 / 9),
    'quota_di_passaggi_per_la_soglia_0.5': 0.5 / (math.log(5 / 13) - math.log(1 / 9)),
    'dF_reale_massimo_senza_passaggio': float(np.abs(col('dF_reale')[reale & ~passa]).max())}
out['guadagno_famiglia'] = {nome: {'n': int(m.sum()), 'media': float(col('dF')[m].mean()), 'somma': float(col('dF')[m].sum())}
                            for nome, m in (('passa', passa), ('reale, non passa', reale & ~passa), ('inventata', ~reale))}


def auc(p):
    return float(stats.mannwhitneyu(p[~reale], p[reale]).statistic / ((~reale).sum() * reale.sum()))


def ic_auc(p):
    idx = np.random.default_rng(77).integers(0, n, size=(10000, n)); v = []
    for i in idx:
        y = ~reale[i]
        if 0 < y.sum() < n:
            v.append((stats.rankdata(p[i])[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum()))
    return [float(x) for x in np.percentile(v, [5, 95])]


P2 = np.array([VOC[s]['P_art_rinormalizzata'] for s in sigle])
out['reale_o_inventata'] = {'AUC': auc(col('P_art')), 'AUC_ic90': ic_auc(col('P_art')),
                            'AUC_vocali_rinormalizzate': auc(P2), 'AUC_vocali_rinormalizzate_ic90': ic_auc(P2),
                            'inventate': int((~reale).sum()), 'P(>= inventate | p = 1/4)': float(stats.binom.sf((~reale).sum() - 1, n, .25))}
conf = collections.Counter((c['classe'], m[1]) for s in sigle for m, c in zip(D[s]['classi'], K[s]['esame']['classi']))
CL = ('persona', 'luogo', 'comune')
out['classi_vera_per_risposta'] = {t: {r: conf[(t, r)] for r in CL} for t in CL}
resto = collections.Counter(); dati = collections.Counter()
for s in sigle:
    for m, gk in zip(D[s]['significati'], K[s]['esame']['glosse']):
        dati[m[1]] += 1
        if m[1] == gk['concetto'] and not (m[4] if len(m) > 4 else '').startswith(STRUTTURA):
            resto[m[1] + ' | ' + (m[4] if len(m) > 4 else '')] += 1
out['concetti_esatti_dal_resto'] = dict(resto.most_common())
out['risposte_date'] = dict(dati.most_common(6))
# controllo a rimescolamento: la risposta di un pacchetto contro la chiave di un altro
fam = [r['fam'] for r in righe]
MF = np.array([[ln(D[s]['famiglia'].get(f, 0.0)) - ln(0.25 if f == 'artificiale' else 0.75 / 9) for f in fam] for s in sigle])
MB = np.array([[(D[s]['P_art'] - (f == 'artificiale')) ** 2 - (0.25 - (f == 'artificiale')) ** 2 for f in fam] for s in sigle])
g = np.random.default_rng(78); pf, pb = [], []
for _ in range(20000):
    q = g.permutation(n); pf.append(MF[np.arange(n), q].mean()); pb.append(MB[np.arange(n), q].mean())
pf, pb = np.array(pf), np.array(pb)
out['rimescolamento'] = {'dF_medio': float(pf.mean()), 'dF_massimo': float(pf.max()),
                         'p_dF': float((1 + (pf >= mie['dF'] - 1e-12).sum()) / 20001),
                         'dB_medio': float(pb.mean()), 'p_dB': float((1 + (pb <= mie['dB'] + 1e-12).sum()) / 20001)}
json.dump(out, open(uscita, 'w'), indent=1, ensure_ascii=False, sort_keys=True)
print(json.dumps(out, indent=1, ensure_ascii=False, sort_keys=True))
