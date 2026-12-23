#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
estrazione.py — Lineare A, sfida alla cieca in scala (F16), versione 3.4 (23/12/2026).

I semi della prova non nascono sulla macchina di chi esegue: vengono da un numero casuale
pubblico che al momento dell'annuncio non esiste ancora. Fonte: drand, rete "quicknet"
(League of Entropy), un turno ogni 3 secondi; ogni turno è una firma BLS12-381 su G1 che
nessuno può prevedere né inventare. Questo file controlla la firma da solo, senza rete.

Ordine della prova:
  1. python estrazione.py --annuncia 2027-01-08T12:00:00Z annuncio.json
     fissa il turno futuro, N e l'hash di congelamento.json. annuncio.json va depositato in
     pubblico (Zenodo) con i file congelati PRIMA dell'ora del turno.
  2. dopo l'ora del turno: python estrazione.py --scarica annuncio.json estrazione.json
     (oppure --firma annuncio.json <firma esadecimale> estrazione.json, copiando la firma da
     https://api.drand.sh/<catena>/public/<turno>)
  3. generatore_v3.py --prova annuncio.json --estrazione estrazione.json ...
Rilanciare il passo 3 dà sempre gli stessi pacchetti: non c'è niente da scegliere.

Cosa questo codice NON può controllare, e va guardato da fuori: che annuncio.json sia stato
pubblicato prima dell'ora del turno, e che non esistano altri annunci per la stessa prova.
"""
import sys, os, json, hashlib, subprocess, datetime, urllib.request

CATENA = '52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971'
CHIAVE_PUBBLICA = ('83cf0f2896adee7eb8b5f01fcad3912212c437e0073e911fb90022d3e760183c8c4b450b6a0a6c3ac6a5776a2d106451'
                   '0d1fec758c921cc22b0e17e63aaf4bcb5ed66304de9cf809bd274ca73bab4af5a6e9c76a4bc09e76eae8991ef5ece45a')
GENESI = 1692803367                # ora Unix del turno 1
PERIODO = 3                        # secondi
DST = b'BLS_SIG_BLS12381G1_XMD:SHA-256_SSWU_RO_NUL_'
SPECCHI = ('https://api.drand.sh', 'https://api2.drand.sh', 'https://api3.drand.sh', 'https://drand.cloudflare.com')
PY_ECC_VERSIONE = '8.0.0'
# turno passato vero, per provare la verifica prima di usarla
TURNO_NOTO = 1000
FIRMA_NOTA = 'b44679b9a59af2ec876b1a6b1ad52ea9b1615fc3982b19576350f93447cb1125e342b73a8dd2bacbe47e4b6b63ed5e39'
N_PROVA = 50                       # fissato nel protocollo (sfida-scala.md, §4)
ETICHETTA = b'sfida-scala|v3.4|'
CAMPI_ANNUNCIO = {'modalita', 'catena', 'turno', 'ora_turno_utc', 'n', 'sha256_congelamento'}


def esigi(cond, msg):
    if not cond:
        raise SystemExit('FERMO: ' + msg)


def ora_turno(turno):
    return datetime.datetime.fromtimestamp(GENESI + (turno - 1) * PERIODO, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def turno_da_ora(testo):
    """primo turno che esce all'ora data o dopo."""
    t = datetime.datetime.strptime(testo, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
    s = int(t.timestamp()) - GENESI
    esigi(s >= 0, 'ora precedente alla nascita della rete')
    return -(-s // PERIODO) + 1


def _firma_valida(turno, firma_hex):
    """e(firma, G2) == e(H(sha256(turno)), chiave pubblica), schema bls-unchained-g1-rfc9380."""
    from py_ecc.bls.g2_primitives import pubkey_to_G1, signature_to_G2, subgroup_check
    from py_ecc.bls.hash_to_curve import hash_to_G1
    from py_ecc.optimized_bls12_381 import pairing, G2, is_inf
    b = bytes.fromhex(firma_hex)
    if len(b) != 48:
        return False
    try:
        S = pubkey_to_G1(b)                             # punto compresso su G1
    except (ValueError, AssertionError):
        return False
    P = signature_to_G2(bytes.fromhex(CHIAVE_PUBBLICA))  # punto compresso su G2
    if is_inf(S) or not subgroup_check(S) or not subgroup_check(P):
        return False
    H = hash_to_G1(hashlib.sha256(turno.to_bytes(8, 'big')).digest(), DST, hashlib.sha256)
    return pairing(G2, S) == pairing(P, H)


def verifica_firma(turno, firma_hex):
    import importlib, importlib.metadata
    try:
        v = importlib.metadata.version('py_ecc')
    except importlib.metadata.PackageNotFoundError:
        v = None
    if v != PY_ECC_VERSIONE:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'py_ecc==' + PY_ECC_VERSIONE], check=True)
        importlib.invalidate_caches()
        esigi(importlib.metadata.version('py_ecc') == PY_ECC_VERSIONE, 'versione di py_ecc diversa da quella fissata')
    esigi(_firma_valida(TURNO_NOTO, FIRMA_NOTA) and not _firma_valida(TURNO_NOTO + 1, FIRMA_NOTA),
          'la verifica della firma non funziona su questa macchina')
    return _firma_valida(turno, firma_hex)


def leggi_annuncio(percorso, sha_congelamento):
    a = json.load(open(percorso))
    esigi(isinstance(a, dict) and set(a) == CAMPI_ANNUNCIO, 'annuncio con campi diversi da quelli previsti')
    esigi(a['modalita'] in ('prova', 'collaudo'), 'modalità sconosciuta: %r' % a['modalita'])
    esigi(type(a['turno']) is int and a['turno'] >= 1, 'turno non valido')
    esigi(type(a['n']) is int and 1 <= a['n'] <= 300, 'N non valido')
    esigi(a['catena'] == CATENA, 'catena drand diversa da quella fissata')
    esigi(a['ora_turno_utc'] == ora_turno(a['turno']), 'ora e turno non corrispondono')
    esigi(a['modalita'] == 'collaudo' or a['n'] == N_PROVA, 'N diverso da quello del protocollo (%d)' % N_PROVA)
    esigi(a['sha256_congelamento'] == sha_congelamento, 'annuncio fatto per file congelati diversi')
    return a


def leggi_estrazione(percorso, annuncio):
    """controlla turno, firma e numero; restituisce i 32 byte del numero casuale."""
    e = json.load(open(percorso))
    esigi(e.get('turno') == annuncio['turno'], 'estrazione di un turno diverso da quello annunciato')
    esigi(verifica_firma(annuncio['turno'], e['firma']), 'firma non valida: non è l\'estrazione vera di quel turno')
    numero = hashlib.sha256(bytes.fromhex(e['firma'])).digest()       # definizione di drand
    esigi(e.get('numero') == numero.hex(), 'il numero non è quello che risulta dalla firma')
    return numero


def semi(numero, n):
    """un seme per pacchetto, P001..Pn, solo dal numero estratto."""
    return [hashlib.sha256(ETICHETTA + numero + k.to_bytes(2, 'big')).digest() for k in range(1, n + 1)]


def scrivi_estrazione(turno, firma_hex, percorso):
    firma_hex = firma_hex.strip().lower()
    esigi(verifica_firma(turno, firma_hex), 'firma non valida per il turno %d' % turno)
    esigi(not os.path.exists(percorso), 'esiste già: ' + percorso)
    open(percorso, 'w').write(json.dumps({'turno': turno, 'firma': firma_hex,
                                          'numero': hashlib.sha256(bytes.fromhex(firma_hex)).hexdigest()}, indent=1, sort_keys=True))


def main():
    arg = sys.argv[1:]
    qui = os.path.dirname(os.path.abspath(__file__))
    sha_cong = hashlib.sha256(open(os.path.join(qui, 'congelamento.json'), 'rb').read()).hexdigest()
    if len(arg) == 3 and arg[0] == '--annuncia':
        r = turno_da_ora(arg[1])
        adesso = datetime.datetime.now(datetime.timezone.utc).timestamp()
        esigi(GENESI + (r - 1) * PERIODO > adesso + 3600, 'il turno deve stare almeno un\'ora nel futuro')
        esigi(not os.path.exists(arg[2]), 'esiste già: ' + arg[2])
        open(arg[2], 'w').write(json.dumps({'modalita': 'prova', 'catena': CATENA, 'turno': r, 'ora_turno_utc': ora_turno(r),
                                            'n': N_PROVA, 'sha256_congelamento': sha_cong}, indent=1, sort_keys=True))
        print('turno %d, esce il %s; da pubblicare prima di quell\'ora: %s' % (r, ora_turno(r), arg[2]))
    elif len(arg) == 3 and arg[0] == '--scarica':
        a = leggi_annuncio(arg[1], sha_cong)
        errori = []
        for s in SPECCHI:
            try:
                with urllib.request.urlopen('%s/%s/public/%d' % (s, CATENA, a['turno']), timeout=20) as f:
                    d = json.load(f)
                break
            except Exception as e:                       # uno specchio non risponde: si prova il successivo
                errori.append('%s: %s' % (s, e))
        else:
            esigi(False, 'nessuno specchio risponde (il turno è già uscito?): ' + '; '.join(errori))
        esigi(d['round'] == a['turno'], 'lo specchio ha risposto con un altro turno')
        scrivi_estrazione(a['turno'], d['signature'], arg[2])
        print('estrazione del turno %d verificata: %s' % (a['turno'], arg[2]))
    elif len(arg) == 4 and arg[0] == '--firma':
        a = leggi_annuncio(arg[1], sha_cong)
        scrivi_estrazione(a['turno'], arg[2], arg[3])
        print('estrazione del turno %d verificata: %s' % (a['turno'], arg[3]))
    else:
        esigi(False, 'uso: --annuncia ORA_UTC FILE | --scarica ANNUNCIO FILE | --firma ANNUNCIO FIRMA FILE')


if __name__ == '__main__':
    main()
