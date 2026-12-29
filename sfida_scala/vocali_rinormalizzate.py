#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vocali_rinormalizzate.py — F16, secondo calcolo dichiarato nel protocollo (PROTOCOL.md, "Vowel
measure"). NON fa parte dei file congelati e nessuna regola lo usa: si riporta accanto al risultato.

Il decifratore congelato divide l'entropia di tutte e 5 le vocali per ln(k), con k = vocali con
quota >= 3%: il valore può superare 1. Qui l'entropia si calcola solo sulle k vocali contate,
con le quote riportate a somma 1, e si divide per lo stesso ln(k). Il resto non cambia: gli altri
quattro indizi (C, N, A, I) sono letti dalle consegne; famiglia e lingua si ricalcolano con la
funzione posteriori() del decifratore congelato; punteggi, intervalli e regole sono quelli di
correggi.py.

Controllo: con la formula congelata lo script deve ridare le consegne pubblicate. Se no, si ferma.

Uso: python vocali_rinormalizzate.py <consegne.json> <zip pubblico o cartella> <cartella delle chiavi> <uscita.json>
"""
import sys, os, json, math, zipfile, collections

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import decifra as D
import correggi as C


def quote_vocali(corpus_txt, esame_txt):
    docs, _, _ = D.carica(corpus_txt, esame_txt)
    occ = set(x for d in docs for t, x in d['toks'] if t == 'W')
    types = sorted(w for w in occ if D.intact(w) and '*' not in w)
    vc = collections.Counter(s[-1] for w in types for s in D.sylls(w))
    n = sum(vc.values())
    return [vc[v] / n for v in 'aeiou']


def v_congelata(vs):
    k = sum(1 for x in vs if x >= 0.03)
    return D.ent(vs) / math.log(k) if k > 1 else 0.0


def v_rinormalizzata(vs):
    s = [x for x in vs if x >= 0.03]
    return D.ent([x / sum(s) for x in s]) / math.log(len(s)) if len(s) > 1 else 0.0


def rifai(consegna, V, insieme):
    """consegna con P(art), famiglia e lingua ricalcolate da un altro valore di V."""
    lr = consegna['diagnostica']['LR']; idr = consegna['diagnostica']['identita']
    LRV = 2 if V >= 0.97 else (0.6 if V <= 0.90 else 1)
    LR = min(4, max(0.25, LRV * lr['C'] * lr['N'] * lr['A'] * lr['I']))
    odds = LR * 0.25 / 0.75; Part = odds / (1 + odds)
    fam, lng = D.posteriori({'insieme': insieme}, Part, idr)
    return dict(consegna, P_art=round(Part, 4), famiglia={k: round(v, 5) for k, v in sorted(fam.items())},
                lingua={k: round(v, 6) for k, v in sorted(lng.items())})


def main():
    f_cons, pubblico, f_chiavi, uscita = sys.argv[1:5]
    cons = json.load(open(f_cons))
    if os.path.isdir(pubblico):
        leggi = lambda n: open(os.path.join(pubblico, n), encoding='utf-8').read()
    else:
        z = zipfile.ZipFile(pubblico); leggi = lambda n: z.read(n).decode('utf-8')
    chiavi = {}
    for s in cons:
        for n in (s + '.json', s + '_chiave.json'):
            p = os.path.join(f_chiavi, n)
            if os.path.exists(p):
                chiavi[s] = json.load(open(p))
    assert sorted(chiavi) == sorted(cons), 'chiavi mancanti'
    righe, nuove = {}, {}
    for s in sorted(cons):
        vs = quote_vocali(leggi(s + '_corpus.txt'), leggi(s + '_esame.txt'))
        va, vb = v_congelata(vs), v_rinormalizzata(vs)
        ins = chiavi[s]['insieme_lingue']
        a = rifai(cons[s], va, ins)
        assert round(va, 4) == cons[s]['diagnostica']['V'], (s, va, cons[s]['diagnostica']['V'])
        assert all(a[k] == cons[s][k] for k in ('P_art', 'famiglia', 'lingua')), 'formula congelata non riprodotta: ' + s
        b = rifai(cons[s], vb, ins); nuove[s] = b
        righe[s] = {'k': sum(1 for x in vs if x >= 0.03), 'V_congelata': round(va, 4), 'V_rinormalizzata': round(vb, 4),
                    'P_art_congelata': a['P_art'], 'P_art_rinormalizzata': b['P_art'], 'scenario': chiavi[s]['scenario']}
    agg = {n: C.aggrega({s: C.punteggia(c[s], chiavi[s]) for s in sorted(c)})
           for n, c in (('congelata', cons), ('rinormalizzata', nuove))}
    cambiati = [s for s, r in righe.items() if r['P_art_congelata'] != r['P_art_rinormalizzata']]
    json.dump({'per_pacchetto': righe, 'pacchetti_cambiati': cambiati, 'aggregato': agg}, open(uscita, 'w'),
              indent=1, ensure_ascii=False, sort_keys=True)
    print('formula congelata riprodotta su %d pacchetti; k < 5 in %d; V congelata > 1 in %d; P(art) cambia in %d: %s'
          % (len(cons), sum(r['k'] < 5 for r in righe.values()), sum(r['V_congelata'] > 1 for r in righe.values()),
             len(cambiati), ' '.join(cambiati)))
    for k in ('dF', 'dF_ic90', 'dF_reale', 'dF_reale_ic90', 'B', 'B0', 'dB', 'dB_ic90', 'regole'):
        print('%-14s congelata %s   rinormalizzata %s' % (k, agg['congelata'][k], agg['rinormalizzata'][k]))


if __name__ == '__main__':
    main()
