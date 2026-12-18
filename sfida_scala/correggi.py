#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
correggi.py — Lineare A, sfida alla cieca in scala (F16a, 17/12/2026).

Correttore congelato (v3.1). Punteggi del §5 di sfida-dieci.md (S_F, Δ_F, Δ_F|reale, Brier di
P(artificiale) contro il Brier del priore nominale 0,25 calcolato sugli stessi pacchetti, cioè
sugli scenari realizzati (atteso 0,1875), classificazioni, significati con M0, calibrazione,
lingua) con intervalli bootstrap al 90% (10.000 ricampionamenti dei pacchetti, seme 123);
in più, fissati in sfida-scala.md: gli stessi punteggi separati per scenario e per famiglia,
la quota di pacchetti in cui il test di identità fa passare un candidato e, tra questi, la
quota con la famiglia sbagliata; le regole di decisione del §6 di sfida-scala.md.

Il correttore legge consegne e chiavi; non modifica le consegne (le riceve, ne calcola lo
SHA-256 canonico prima e dopo il punteggio e controlla che non cambi).

Uso (sviluppo): python correggi.py <consegne.json> <cartella_con_le_chiavi> <uscita.json>
Uso (prova):    python correggi.py --prova <repo>/sfida_scala/prova <uscita.json>

v3.1 (dopo la revisione R2): tutte le regole usano gli intervalli (anche I e "≤ 3% dal
resto"); l'aggregazione della prova controlla che ogni "inizio" del registro abbia un
"completato" o un "fallito" e riporta i tentativi falliti; rifiuta python -O.

v3.2 (seconda revisione R2): l'aggregazione della prova (1) controlla i tre file contro
congelamento.json; (2) RIDERIVA ogni blocco: rigenera lo zip pubblico e le chiavi dai semi
scritti nelle chiavi con il generatore congelato e rifà le consegne con il decifratore
congelato, byte per byte; (3) controlla la coerenza tra registro e stato (ogni "completato"
ha il suo blocco e viceversa, pacchetti P001-PN contigui, nessun tentativo ripetuto) e, se il
repository è disponibile, che registro e stato siano cresciuti solo per aggiunta in tutta la
storia git; (4) accetta solo blocchi della modalità richiesta (prova o collaudo); (5) conta i
tentativi "interrotto" insieme ai falliti. Riporta in più la quota di famiglie sbagliate tra i
soli pacchetti reali in cui passa un candidato (la regola I resta quella fissata, che conta
un passaggio in un pacchetto artificiale come sbagliato).
Uso (prova): python correggi.py --prova <repo>/sfida_scala/prova <uscita.json> <cache> [--collaudo]

v3.3 (terza revisione R2): il controllo della storia git è obbligatorio per la prova (una copia
senza .git è rifiutata); prima di rigenerare un blocco si controlla che python, numpy, scipy e
zlib siano quelli degli impegni; i tentativi "completato (ripreso)" contano come completati.
Note sui punteggi riportati senza regola: M_brier0 è il Brier di chi dà confidenza 0 a ogni
glossa, cioè mean((0 - esatto)^2) = quota di glosse esatte (per questo coincide con
un'accuratezza); M_fiducia_eccessiva usa l'approssimazione normale fissata nel §5.4 del
protocollo (somma delle confidenze contro esatti, soglia 2·sqrt(Σc(1−c))).
"""
import sys, os, json, math, hashlib, collections
import numpy as np

if sys.flags.optimize:
    raise SystemExit('FERMO: non eseguire con python -O')

SEME_BOOT = 123
N_BOOT = 10000
FAMIGLIE = ['Afro-Asiatic', 'Dravidian', 'Indo-European', 'Japonic', 'Kartvelian', 'Koreanic',
            'Sino-Tibetan', 'Turkic', 'Uralic']
P_ART = 0.25
CAMPI = ['merci', 'cibi e bevande', 'animali', 'piante', 'recipienti', 'tessuti', 'metalli',
         'ruoli e mestieri', 'parentela', 'dare e ricevere', 'totale', 'mancante']


def canonico(d):
    return json.dumps(d, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('utf-8')


def lnf(p):
    return math.log(max(p, 0.01))


def punteggia(consegna, chiave):
    """Punteggi di un pacchetto. Non modifica la consegna."""
    h0 = hashlib.sha256(canonico(consegna)).hexdigest()
    art = chiave['scenario'] == 'artificiale'
    fam_vera = 'artificiale' if art else chiave['lingua']['famiglia']
    lid = None if art else chiave['lingua']['nel_id']
    ins = chiave['insieme_lingue']
    assert sorted(ins) == FAMIGLIE
    Part = float(consegna['P_art'])
    pf = float(consegna['famiglia'].get(fam_vera, 0.0))
    pri_f = P_ART if art else (1 - P_ART) / len(FAMIGLIE)
    out = {'pacchetto': chiave['pacchetto'], 'scenario': chiave['scenario'], 'famiglia': fam_vera,
           'lingua': lid, 'P_art': Part}
    out['S_F'] = lnf(pf); out['S_F0'] = lnf(pri_f); out['dF'] = out['S_F'] - out['S_F0']
    if not art:
        out['dF_reale'] = lnf(pf / (1 - Part) if Part < 1 else 0.0) - lnf(1.0 / len(FAMIGLIE))
    pl = float(consegna['lingua'].get('artificiale' if art else lid, 0.0))
    pri_l = P_ART if art else (1 - P_ART) / len(FAMIGLIE) / len(ins[fam_vera])
    out['S_L'] = lnf(pl); out['S_L0'] = lnf(pri_l); out['dL'] = out['S_L'] - out['S_L0']
    y = 1.0 if art else 0.0
    out['B'] = (Part - y) ** 2; out['B0'] = (P_ART - y) ** 2; out['dB'] = out['B'] - out['B0']
    # classificazioni
    cl_k = chiave['esame']['classi']; cl_m = consegna['classi']
    assert [x['scritta'] for x in cl_k] == [x[0] for x in cl_m], 'classi non allineate'
    giuste = [int(m[1] == k['classe']) for k, m in zip(cl_k, cl_m)]
    out['C_giuste'] = sum(giuste); out['C_n'] = len(giuste)
    out['C_log'] = sum(math.log(max(m[2][k['classe']], 1e-6)) for k, m in zip(cl_k, cl_m)) / len(cl_k)
    out['C_per_classe'] = {c: [sum(g for g, k in zip(giuste, cl_k) if k['classe'] == c),
                               sum(1 for k in cl_k if k['classe'] == c)] for c in ('persona', 'luogo', 'comune')}
    # significati
    gl_k = chiave['esame']['glosse']; gl_m = consegna['significati']
    assert [x['scritta'] for x in gl_k] == [x[0] for x in gl_m], 'glosse non allineate'
    punti, esatti, conf, fonte, campi_k = [], [], [], [], []
    for k, m in zip(gl_k, gl_m):
        e = int(m[1] == k['concetto'])
        pt = 1.0 if e else (0.5 if m[2] == k['campo'] else 0.0)
        punti.append(pt); esatti.append(e); conf.append(float(m[3])); campi_k.append(k['campo'])
        why = m[4] if len(m) > 4 else ''
        fonte.append('struttura' if why.startswith(('totale', 'mancante', 'associata')) else 'resto')
    out['M_punti'] = sum(punti); out['M_n'] = len(punti); out['M_esatti'] = sum(esatti)
    out['M_esatti_struttura'] = sum(e for e, f in zip(esatti, fonte) if f == 'struttura')
    out['M_esatti_resto'] = sum(e for e, f in zip(esatti, fonte) if f == 'resto')
    out['M_brier'] = sum((c - e) ** 2 for c, e in zip(conf, esatti))
    out['M_conf'] = sum(conf); out['M_var'] = sum(c * (1 - c) for c in conf)
    out['campi_chiave'] = dict(collections.Counter(campi_k))
    # test di identità
    idr = consegna.get('diagnostica', {}).get('identita', {})
    cand = idr.get('candidato'); passati = idr.get('passati', [])
    out['I_passa'] = int(bool(passati))
    out['I_candidato'] = cand
    if passati:
        fc = consegna['diagnostica'].get('famiglia_candidato')
        if cand is None:
            out['I_famiglia_giusta'] = 0                     # conflitto tra famiglie
        else:
            fam_c = idr.get('famiglia_candidato') or fc
            out['I_famiglia_giusta'] = int((not art) and fam_c == fam_vera)
        out['I_lingua_giusta'] = int((not art) and cand is not None and cand.split(':', 1)[-1] == lid)
    assert hashlib.sha256(canonico(consegna)).hexdigest() == h0, 'la consegna è cambiata'
    return out


def ic(v, lo=5, hi=95):
    return [float(np.percentile(v, lo)), float(np.percentile(v, hi))]


def aggrega(punti):
    """punti: dict sigla -> punteggi. Medie, intervalli bootstrap al 90%, regole."""
    P = [punti[s] for s in sorted(punti)]
    n = len(P)
    rng = np.random.default_rng(SEME_BOOT)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    arr = lambda k: np.array([p.get(k, np.nan) for p in P], dtype=float)
    real = np.array([p['scenario'] == 'reale' for p in P])
    res = {'n': n, 'n_reali': int(real.sum()), 'n_artificiali': int((~real).sum())}

    def media_boot(v, mask=None):
        v = np.asarray(v, float)
        if mask is None:
            m = v[idx].mean(1)
            return float(v.mean()), ic(m)
        num = (v * mask)[idx].sum(1); den = mask[idx].sum(1)
        ok = den > 0
        m = num[ok] / den[ok]
        return float((v * mask).sum() / mask.sum()), ic(m)

    for k in ('dF', 'S_F', 'S_F0', 'dL', 'B', 'B0', 'dB'):
        res[k], res[k + '_ic90'] = media_boot(arr(k))
    vr = np.nan_to_num(arr('dF_reale'))
    res['dF_reale'], res['dF_reale_ic90'] = media_boot(vr, real.astype(float))
    res['B0_atteso'] = 0.1875
    # classificazioni
    cg, cn = arr('C_giuste'), arr('C_n')
    res['C_quota'] = float(cg.sum() / cn.sum()); res['C_quota_ic90'] = ic(cg[idx].sum(1) / cn[idx].sum(1))
    res['C_log'], res['C_log_ic90'] = media_boot(arr('C_log')); res['C_log0'] = math.log(1 / 3)
    pc = collections.defaultdict(lambda: [0, 0])
    for p in P:
        for c, (g, t) in p['C_per_classe'].items():
            pc[c][0] += g; pc[c][1] += t
    res['C_per_classe'] = {c: v for c, v in sorted(pc.items())}
    # significati
    mp, mn = arr('M_punti'), arr('M_n')
    camp = np.array([[p['campi_chiave'].get(c, 0) for c in CAMPI] for p in P], float)
    M = mp[idx].sum(1) / mn[idx].sum(1)
    cs = np.zeros((N_BOOT, len(CAMPI)))
    for j in range(0, N_BOOT, 1000):
        cs[j:j + 1000] = camp[idx[j:j + 1000]].sum(1)
    M0 = 0.5 * cs.max(1) / cs.sum(1)
    res['M'] = float(mp.sum() / mn.sum())
    tot_c = camp.sum(0)
    res['M0'] = float(0.5 * tot_c.max() / tot_c.sum()); res['M0_campo'] = CAMPI[int(tot_c.argmax())]
    res['dM'] = res['M'] - res['M0']; res['dM_ic90'] = ic(M - M0); res['M_ic90'] = ic(M)
    res['M_esatti'] = int(arr('M_esatti').sum()); res['M_n'] = int(mn.sum())
    res['M_esatti_struttura'] = int(arr('M_esatti_struttura').sum()); res['M_esatti_resto'] = int(arr('M_esatti_resto').sum())
    mr = arr('M_esatti_resto')
    res['M_quota_resto'] = float(mr.sum() / mn.sum()); res['M_quota_resto_ic90'] = ic(mr[idx].sum(1) / mn[idx].sum(1))
    # M_brier0: Brier delle confidenze tutte a 0 = mean((0 - e)^2) = quota di esatti (§5.4)
    res['M_brier'] = float(arr('M_brier').sum() / mn.sum()); res['M_brier0'] = float(arr('M_esatti').sum() / mn.sum())
    sc, sv = float(arr('M_conf').sum()), float(arr('M_var').sum())
    res['M_somma_conf'] = sc; res['M_fiducia_eccessiva'] = bool(sc - res['M_esatti'] > 2 * math.sqrt(sv))
    # test di identità
    ip = arr('I_passa')
    res['I_quota_passa'], res['I_quota_passa_ic90'] = media_boot(ip)
    npass = int(ip.sum()); res['I_n_passa'] = npass
    if npass:
        fg = np.nan_to_num(arr('I_famiglia_giusta'))
        sb = ((1 - fg) * ip)
        num = sb[idx].sum(1); den = ip[idx].sum(1); ok = den > 0
        res['I_quota_fam_sbagliata'] = float(sb.sum() / npass); res['I_quota_fam_sbagliata_ic90'] = ic(num[ok] / den[ok])
        res['I_lingua_giusta'] = int(np.nan_to_num(arr('I_lingua_giusta')).sum())
        ipr = ip * real
        if ipr.sum():
            res['I_n_passa_reali'] = int(ipr.sum())
            res['I_quota_fam_sbagliata_reali'] = float(((1 - fg) * ipr).sum() / ipr.sum())
    # per scenario e per famiglia (senza intervalli)
    grp = collections.defaultdict(list)
    for p in P:
        grp['scenario:' + p['scenario']].append(p); grp['famiglia:' + p['famiglia']].append(p)
    res['per_gruppo'] = {}
    for g, L in sorted(grp.items()):
        res['per_gruppo'][g] = {'n': len(L), 'dF': float(np.mean([p['dF'] for p in L])),
                                'dB': float(np.mean([p['dB'] for p in L])),
                                'P_art_media': float(np.mean([p['P_art'] for p in L])),
                                'C_quota': sum(p['C_giuste'] for p in L) / sum(p['C_n'] for p in L),
                                'M': sum(p['M_punti'] for p in L) / sum(p['M_n'] for p in L),
                                'I_quota_passa': float(np.mean([p['I_passa'] for p in L]))}
    res['regole'] = regole(res)
    return res


def regole(r):
    """Regole del §6 di sfida-scala.md (fissate prima della prova)."""
    o = {}
    lo, hi = r['dF_ic90']; lor, hir = r['dF_reale_ic90']
    if hi <= -0.5: o['F'] = 'F-danno'
    elif lo >= 0.5 and lor >= 0.5: o['F'] = 'F-pos'
    elif lo >= 0.5 and hir < 0.5: o['F'] = 'F-art'
    elif hi < 0.5: o['F'] = 'F-neg'
    else: o['F'] = 'F-indeterminato'
    lo, hi = r['dB_ic90']
    if hi <= -0.05: o['A'] = 'A-pos'
    elif lo >= 0.05: o['A'] = 'A-danno'
    elif lo > -0.05 and hi < 0.05: o['A'] = 'A-neg'
    else: o['A'] = 'A-indeterminato'
    lo, hi = r['C_quota_ic90']
    if lo >= 0.45: o['C'] = 'C-pos'
    elif lo > 1 / 3: o['C'] = 'C-debole'
    else: o['C'] = 'C-neg'
    lo, hi = r['dM_ic90']
    if lo >= 0.10: o['M'] = 'M-pos'
    elif hi < 0.10: o['M'] = 'M-neg'
    else: o['M'] = 'M-indeterminato'
    lo, hi = r['M_quota_resto_ic90']
    o['M-struttura'] = 'sì' if hi <= 0.03 else ('no' if lo > 0.03 else 'indeterminato')
    if r.get('I_n_passa', 0) >= 5:
        lo, hi = r['I_quota_fam_sbagliata_ic90']
        o['I'] = 'I-falsi' if lo > 0.2 else ('I-ok' if hi <= 0.2 else 'I-indeterminato')
    else:
        o['I'] = 'I-pochi'
    return o


FALLITI = []


def _storia(repo, rel):
    """versioni di un file in tutta la storia git (dalla più vecchia)."""
    import subprocess
    r = subprocess.run(['git', '-C', repo, 'log', '--reverse', '--format=%H', '--', rel], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    out = []
    for h in r.stdout.split():
        s = subprocess.run(['git', '-C', repo, 'show', '%s:%s' % (h, rel)], capture_output=True)
        out.append((h, s.stdout if s.returncode == 0 else None))
    return out


def controlla_storia(reg_dir):
    """v3.2: registro e stato crescono solo per aggiunta in tutta la storia git del repository."""
    import subprocess
    repo = subprocess.run(['git', '-C', reg_dir, 'rev-parse', '--show-toplevel'], capture_output=True, text=True)
    if repo.returncode != 0:
        return 'storia git non disponibile'
    repo = repo.stdout.strip()
    rel = lambda f: os.path.relpath(os.path.join(reg_dir, f), repo)
    prec = b''
    for h, b in _storia(repo, rel('registro_tentativi.tsv')):
        assert b is not None and b.startswith(prec), 'registro riscritto o cancellato al commit %s' % h
        prec = b
    assert open(os.path.join(reg_dir, 'registro_tentativi.tsv'), 'rb').read() == prec, 'registro diverso dall\'ultimo commit'
    prec = []
    for h, b in _storia(repo, rel('stato.json')):
        assert b is not None, 'stato cancellato al commit %s' % h
        bl = json.loads(b)['blocchi']
        assert bl[:len(prec)] == prec, 'blocchi tolti o cambiati nello stato al commit %s' % h
        prec = bl
    assert json.load(open(os.path.join(reg_dir, 'stato.json')))['blocchi'] == prec, 'stato diverso dall\'ultimo commit'
    return 'storia git controllata'


def aggrega_prova(reg_dir, cache, modalita='prova'):
    """Prova a blocchi (v3.2): controlli del congelamento, del registro, dello stato e della
    storia; rigenerazione di zip, chiavi e consegne; poi punteggi."""
    qui = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, qui)
    import generatore_v3 as G
    cong, sha_cong = G.controlla_congelamento(qui)
    stato = json.load(open(os.path.join(reg_dir, 'stato.json')))
    assert stato.get('modalita') == modalita, 'modalità dello stato: %s' % stato.get('modalita')
    assert stato['fatti'] == stato['n'], 'prova non completa: %d su %d' % (stato['fatti'], stato['n'])
    righe = G.righe_registro(os.path.join(reg_dir, 'registro_tentativi.tsv'))
    esiti = collections.defaultdict(list)
    for c in righe:
        if len(c) >= 6 and c[3].startswith('tentativo'):
            assert c[1] == modalita, 'riga del registro di un\'altra modalità: %s' % c
            esiti[c[3]].append(c[5])
    assert not G.senza_esito(righe), 'tentativi senza esito nel registro: %s' % G.senza_esito(righe)
    for t, e in esiti.items():
        assert e.count('inizio') == 1, 'tentativo ripetuto nel registro: %s' % t
    completati = sorted(t for t, e in esiti.items() if 'completato' in e)
    blocchi = {'tentativo %d' % b['tentativo']: b for b in stato['blocchi']}
    assert len(blocchi) == len(stato['blocchi']) and sorted(blocchi) == completati, \
        'registro e stato non coincidono: completati %s, blocchi %s' % (completati, sorted(blocchi))
    sha_compl = {c[3]: c[6] for c in righe if len(c) >= 7 and c[5] == 'completato'}
    attesi = 1
    for b in stato['blocchi']:
        assert sha_compl['tentativo %d' % b['tentativo']] == b['sha256_consegne']
        a_, z_ = [int(x[1:]) for x in b['pacchetti'].split('-')]
        assert a_ == attesi and z_ >= a_, 'pacchetti non contigui: %s' % b['pacchetti']
        attesi = z_ + 1
    assert attesi == stato['n'] + 1
    FALLITI[:] = sorted((t for t, e in esiti.items() if {'fallito', 'interrotto'} & set(e) and 'completato' not in e),
                        key=lambda t: int(t.split()[1]))
    STORIA[:] = [controlla_storia(reg_dir)]
    assert modalita == 'collaudo' or STORIA[0] == 'storia git controllata', \
        'la prova si aggrega solo da un clone git del repository (storia obbligatoria)'
    G.CARTELLA_CACHE = cache
    D = G.carica_dati()
    import decifra
    stato_dec = decifra.prepara(cache)
    punti = {}
    for b in stato['blocchi']:
        d = os.path.join(reg_dir, b['cartella'])
        imp = json.load(open(os.path.join(d, 'impegni.json')))
        assert imp.get('modalita') == modalita
        assert imp['versioni'] == G.versioni_ambiente(), \
            'ambiente diverso da quello della prova (%s contro %s): rigenerare con le stesse versioni' % (
                imp['versioni'], G.versioni_ambiente())
        assert imp['sha256_generatore'] == cong['generatore_v3.py'] and imp['sha256_decifra'] == cong['decifra.py'] \
            and imp['sha256_correggi'] == cong['correggi.py'] and imp['sha256_congelamento'] == sha_cong, \
            'blocco prodotto con file diversi da quelli congelati: ' + b['cartella']
        assert imp['impronta_pannello'] == stato_dec['impronta_pannello']
        zb = open(os.path.join(d, 'pubblico.zip'), 'rb').read()
        cb = open(os.path.join(d, 'consegne.json'), 'rb').read()
        assert hashlib.sha256(zb).hexdigest() == imp['sha256_zip'] == b['sha256_zip']
        assert hashlib.sha256(cb).hexdigest() == imp['sha256_consegne'] == b['sha256_consegne']
        cons = json.loads(cb)
        chiavi = {}
        for s in sorted(cons):
            kb = open(os.path.join(d, 'chiavi', s + '.json'), 'rb').read()
            assert hashlib.sha256(kb).hexdigest() == imp['sha256_chiavi'][s], 'chiave diversa dall\'impegno: ' + s
            assert s not in punti
            chiavi[s] = kb
        # rigenerazione (difetto 5): stessi semi -> stesso zip e stesse chiavi; stesso zip -> stesse consegne
        numeri = [int(s[1:]) for s in sorted(chiavi)]
        semi = [bytes.fromhex(json.loads(chiavi[s])['seme_pacchetto']) for s in sorted(chiavi)]
        zb2, ch2, _ = G.costruisci(D, numeri, semi, cong['generatore_v3.py'])
        assert zb2 == zb, 'zip non rigenerabile dai semi: ' + b['cartella']
        assert all(ch2[s] == chiavi[s] for s in chiavi), 'chiavi non rigenerabili dai semi: ' + b['cartella']
        pub = G.leggi_zip(zb)
        cons2 = {s: decifra.decifra(stato_dec, pub[s + '_corpus.txt'].decode('utf-8'), pub[s + '_esame.txt'].decode('utf-8'))
                 for s in sorted(chiavi)}
        assert canonico(cons2) == cb, 'consegne non rigenerabili dallo zip: ' + b['cartella']
        for s in sorted(cons):
            punti[s] = punteggia(cons[s], json.loads(chiavi[s]))
    assert len(punti) == stato['n']
    return punti


STORIA = []


if __name__ == '__main__':
    if sys.argv[1] == '--prova':
        punti = aggrega_prova(sys.argv[2], sys.argv[4], 'collaudo' if '--collaudo' in sys.argv[5:] else 'prova')
        usc = sys.argv[3]
    else:
        cons = json.load(open(sys.argv[1]))
        cart = sys.argv[2]; usc = sys.argv[3]
        punti = {}
        for s in sorted(cons):
            for nome in (s + '_chiave.json', s + '.json'):
                p = os.path.join(cart, nome)
                if os.path.exists(p):
                    punti[s] = punteggia(cons[s], json.load(open(p))); break
    agg = aggrega(punti)
    agg['tentativi_falliti'] = list(FALLITI)
    agg['storia'] = list(STORIA)
    json.dump({'per_pacchetto': punti, 'aggregato': agg}, open(usc, 'w'), indent=1, ensure_ascii=False, sort_keys=True)
    for k in ('n', 'n_reali', 'dF', 'dF_ic90', 'dF_reale', 'dF_reale_ic90', 'dL', 'B', 'B0', 'dB', 'dB_ic90', 'C_quota', 'C_quota_ic90',
              'M', 'M0', 'M0_campo', 'dM', 'dM_ic90', 'M_esatti', 'M_esatti_struttura', 'M_esatti_resto', 'M_brier', 'M_brier0',
              'M_fiducia_eccessiva', 'M_quota_resto_ic90', 'I_quota_passa', 'I_n_passa', 'I_quota_fam_sbagliata',
              'tentativi_falliti', 'regole'):
        print(k, agg.get(k))
