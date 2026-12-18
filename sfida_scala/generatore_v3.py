#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generatore_v3.py — Lineare A, sfida alla cieca in scala (F16, 17/12/2026). Versione 3.2.

v3.2 (18/12, dopo la seconda revisione R2 del commit 9c91bf6: NON APPROVATO 14; difetti 1-11):
  - gli hash dei tre file stanno in congelamento.json (niente più hash incrociati); il
    generatore controlla anche sé stesso; correggi.py rideriva ogni blocco dai semi;
  - "inizio" scritto e inviato dentro il blocco protetto; un "inizio" rimasto senza esito
    (macchina spenta, push fallito) viene chiuso come "interrotto" all'avvio successivo;
    commit locali non inviati vengono inviati prima di ripartire;
  - modalità (prova o collaudo) scritta in stato, registro e impegni;
  - --n-blocco validato; errori di push del "fallito" stampati, non taciuti;
  - semi abbinati alle chiavi per sigla, non per ordine dei dizionari;
  - minimo di 2 segni scambiati registrato nella chiave;
  - controllo del LEGGIMI anche contro parole inglesi comuni;
  - installazione di faker/unidecode ricontrollata in un processo nuovo.

v3.3 (18/12, dopo la terza revisione R2 del commit 0744d90: NON APPROVATO 14, 18, 20):
  - un clone avanti rispetto a origin/main si accetta solo se i commit in più toccano soltanto
    sfida_scala/prova/ (resti di un tentativo); altrimenti si rifiuta;
  - un tentativo interrotto dopo che le consegne sono state inviate e le chiavi scritte e
    coerenti con gli impegni NON si butta: all'avvio successivo viene completato (stato e
    riga "completato (ripreso)"), così chi esegue non può vedere le chiavi e poi rifare il
    blocco; solo un tentativo senza chiavi complete diventa "interrotto";
  - negli impegni anche la versione di zlib; il correttore rifiuta di rigenerare con versioni
    diverse;
  - installazione: dopo pip il percorso dei pacchetti utente si aggiunge a sys.path e
    l'import si prova nello stesso processo.

v3.1 (17/12 sera, dopo la revisione R2 del commit 9b947b0: NON APPROVATO 11, 14, 18, 20):
  - rifiuta di girare con python -O (gli assert sono protezioni);
  - la prova vera richiede --repo, con origin uguale al repository ufficiale, allineato a
    origin/main prima di partire; N fissato nel codice (N_PROVA);
  - ogni tentativo scrive "inizio" (push) prima di generare e "fallito" se si interrompe;
    chiavi e stato vengono committati PRIMA del punteggio, che si calcola per ultimo:
    chi esegue non vede punteggi prima che il blocco sia chiuso nel registro;
  - una voce che dopo i cambi resta senza vocali fa passare al giro successivo invece di
    fermare il blocco;
  - controllo sintattico anche dell'esame pubblico (intestazioni fisse);
  - nell'impegno anche le versioni di python, numpy, scipy.

Da generatore-v2.py (SHA-256 6a4ec879...) con queste sole modifiche (F16a, ognuna
con un assert):
  (a) N pacchetti come parametro (--n); sigle P001, P002, ...
  (b) modalità sviluppo (--sviluppo SEME_HEX): semi derivati dal seme dato, chiavi
      scritte in chiaro accanto ai pacchetti; opzione --zero-mutazioni (nessun cambio
      fonetico, nessun segno scambiato) solo in sviluppo. Modalità prova (--prova-vera):
      semi da os.urandom, chiavi solo in memoria fino al commit delle consegne, mai stampate.
  (c) in modalità prova lo stesso processo, dopo aver scritto lo zip pubblico, lancia
      decifra.py sui file pubblici, scrive le consegne e il loro hash (e, con --repo, ne
      fa il commit e il push) PRIMA di passare le chiavi a correggi.py; poi scrive chiavi,
      punteggi (dalla v3.1: chiavi e stato prima del punteggio).
  (d) requisiti 1-11 della v2 invariati, salvo una conseguenza dichiarata di (a): con N
      maggiore delle 38 lingue ammesse le lingue non possono essere tutte diverse;
      l'estrazione diventa indipendente per pacchetto (dal seme del pacchetto):
      artificiale con p = 1/4, altrimenti famiglia uniforme tra le 9, poi lingua uniforme
      dentro la famiglia. È il priore usato dal decifratore.
  (e) esecuzione a blocchi (--n-blocco): ogni blocco estrae i suoi semi da
      os.urandom; un registro dei tentativi (con --repo, su GitHub) rifiuta di ripartire
      se la prova è già completa e annota ogni tentativo, anche fallito.

Uso (sviluppo):
    python generatore_v3.py --sviluppo <esadecimale> --n 20 --uscita <cartella>
Uso (prova, Claude o Gabriele; vedi sfida-scala.md):
    python generatore_v3.py --prova-vera --n 50 --uscita <cartella> --cache <cartella> --repo <clone ufficiale>
Il resto di questo testo è quello della v2.

--- testo della v2 ---
Scritto da Claude, da rileggere (ChatGPT, prompt R1) ed eseguire una volta sola
(Gabriele, Google Colab). Il segreto sta nei semi (os.urandom), non nel codice.

FONTI (tutte scaricate senza chiavi API, fissate a un commit o a una versione e
verificate con SHA-256):
  * Lessici reali: NorthEuraLex 4.1 in CLDF (lexibank/northeuralex, tag v4.1 =
    commit e9a8119f), file cldf/forms.csv (colonna Segments), languages.csv,
    parameters.csv. Esclusi greco moderno (ell) e farsi (pes).
  * Nomi di persona: liste di nomi della libreria Faker 40.69.0 (PyPI), per le
    lingue che hanno una localizzazione Faker; per l'arabo, popular-names-by-
    country-dataset (sigpwned, tag v1.2 = commit eb62e13d), colonna "Romanized
    Name", paesi arabofoni. Scelta dichiarata: Wikidata non era raggiungibile dalla
    macchina del collaudo, queste fonti sì (e anche da Colab).
  * Nomi di luogo: countries-states-cities-database (dr5hn, commit 50fb15c9),
    file contributions/cities/<PAESE>.json, campo "name" (romanizzato), solo
    città del paese (o degli stati indiani) dove la lingua è la principale.
  * Metodo per i nomi: nome romanizzato -> segmenti con le regole grafema-fonema
    della tabella REGOLE_GRAFIA (approssimate, dichiarate); per bengali, hindi e
    tamil dalla scrittura indiana con i nomi Unicode dei caratteri. Una lingua con
    meno di 80 nomi di persona validi o 15 nomi di luogo validi esce dall'insieme.

INSIEME DELLE LINGUE E PRIORE (per il protocollo di decifrazione): scenario
artificiale con probabilità 1/4, indipendente per pacchetto (seme del pacchetto).
Se reale: famiglia estratta uniformemente tra le famiglie NEL con almeno una
lingua ammessa e non ancora usata, poi lingua uniforme dentro la famiglia
(seme globale, pacchetti in ordine P01-P10, nessuna lingua ripetuta).
Le lingue ammesse sono quelle di NOMI_PER_LINGUA che passano i controlli: il
codice le elenca nella chiave ("insieme_lingue"). Al collaudo: 38 lingue in 9
famiglie (Afro-Asiatic 1, Dravidian 1, Indo-European 26, Japonic 1, Kartvelian 1,
Koreanic 1, Sino-Tibetan 1, Turkic 3, Uralic 3) — i serbatoi sono fissati da hash.

RIGENERAZIONE DICHIARATA: con 3-7 cambi e la grafia tipo Lineare B molte parole
reali diventano omografe. Se per un pacchetto nessun corpus (8 tentativi) dà un
esame filtrato valido, cambi, permutazione e formula si riestraggono dallo stesso
seme con un'etichetta nuova ("giro" 1, 2, ..., al massimo 30; il giro è nella
chiave). Al collaudo (120 pacchetti) circa 1 su 10 ha avuto bisogno di un giro in
più: lieve selezione verso deformazioni meno distruttive, uguale nei due scenari.
Vocabolario usato nel corpus: 20-35 voci di merce e 3-6 ruoli per pacchetto,
estratti a caso dal lessico (uguale nei due scenari).
"""

# ============================================================================
# COSTANTI
# ============================================================================
CARTELLA_CACHE = 'cache-sfida-scala'     # sovrascritta da --cache
NOME_ZIP = 'pubblico.zip'

N_PACCHETTI = None          # (a) parametro: --n (fissato nel protocollo, sfida-scala.md)
N_MIN, N_MAX = 1, 300
P_ARTIFICIALE = 0.25
N_CONCETTI = 150
N_PERSONE = 80
N_LUOGHI = 15
QUOTA_SCAMBI_MAX = 0.30
N_CAMBI_MIN, N_CAMBI_MAX = 3, 7
DOC_MIN, DOC_MAX = 250, 350
PAROLE_MIN, PAROLE_MAX = 900, 1100
SITI_MIN, SITI_MAX = 3, 5
QUOTA_PERDUTI = 0.30
QUOTA_PERSONE = 0.40
QUOTA_VOTIVI = (0.03, 0.07)
FORMULA_MIN, FORMULA_MAX = 5, 8
GIRI_MAX, TENTATIVI_CORPUS = 30, 8
N_GLOSSE, N_CLASSI = 10, 10

NEL = 'https://raw.githubusercontent.com/lexibank/northeuralex/e9a8119f25cf6078299132d8c4e7db338d46ff23/cldf/'
SIG = 'https://raw.githubusercontent.com/sigpwned/popular-names-by-country-dataset/eb62e13d4d62dd96cdfae79d293a02066352205f/'
CSC = 'https://raw.githubusercontent.com/dr5hn/countries-states-cities-database/50fb15c9333edbfca97748ee11fc3031d960d57d/contributions/cities/'
FAKER_VERSIONE = '40.69.0'
UNIDECODE_VERSIONE = '1.4.0'

# SHA-256 dei file scaricati (fissati al collaudo). Un file diverso ferma tutto.
SHA_FILE = {
    'citta_AM.json': '4773f3189e257db7bf5bdf93d6b25f7c2dbd071d2dedb3088bebfe738bf8d5f0',
    'citta_AZ.json': '07d081d4e3fe0db4222b81b7b2630e40043011e381cdcb7510dca8fdeda247be',
    'citta_BD.json': '2bc0b22267b9fc1590b83a5177cb022310352611dd1d3c6124f5948f7d435412',
    'citta_BG.json': '813b1914db46100101f444626994d7b81989493547362ad334bb4d42d1630960',
    'citta_CN.json': '3d79060e4aabbced66c03adc361621442ebd4d8cc19db0f9356bcf9e69a9c0e7',
    'citta_CZ.json': '16b8fe582b7a400fcd199c50d168af7b377894963e7acd9ed3b563602c6a3cb5',
    'citta_DE.json': '2eff0e605cbca483316c728e457c5545347e1ea59ab3fbe8954698fd091fd009',
    'citta_DK.json': 'c1c66497df4666037e56cabf396fdf7c232395077d6f42dba542e68d3dc3fff3',
    'citta_EE.json': 'f38ab4b55c8d78a245a934ab723aabb1d532d546baf4db4078466cd684c7259b',
    'citta_ES.json': '493a57dcd9eb97783f2bc6e7c4c700b3170a7e9dd08ab3faf37b5ebf206a52f3',
    'citta_FI.json': '8e8f2c1523140b71e5e37112a864c2af11570bd1da7ccf5d8039782b20a05d56',
    'citta_FR.json': 'b23d9c52809e7e5dac3ef1665e78dccf6dc2cc471fc2cba6a44e4fa5e5d32547',
    'citta_GB.json': '8150b83661f987b882dcef5090c78b7159ed36facfb93361a86353bc55ed9f0d',
    'citta_GE.json': '97b6a54ace8ed3f04b217b70757d79a4e1a656c9866867955f87217cb3990a81',
    'citta_HR.json': '4c7247646541b2aed3704055371a77dd615cc5a5a1ab93f3702d806b946caa3b',
    'citta_HU.json': '5e264f942196d5cec1b865a2ef80c83b41a0530be8bddbcf889a3e43448f61d6',
    'citta_IE.json': 'b27aebe55baf348f3c549e32f558c698176946a60b61344d29215d06b8c76e85',
    'citta_IN.json': '4abcd57425301b43093133c06ab2122bd86e138baa52f890721a6cbb9ea24baa',
    'citta_IS.json': '684d902700c12b2db05a5dac0a26eb9eea0942d3510df3cdff8a0b6269cb0a4e',
    'citta_IT.json': 'c27adec221c8cd6f41b8bee98ba5e0d7469fe95e6cb71616165945e026e979b1',
    'citta_JP.json': '63ec2acadb52468afaf4f43e86fac7dcfe614572eaeffe571331306fd0db4594',
    'citta_KR.json': '26c3be913717ab9473ded42ae9d0779a38dc70f32fba3ba5a32d73d37307c856',
    'citta_LT.json': 'bc5e0d45354619d78334e2df32275b2e3dfb21e9122a17d279f58d78d0a4def5',
    'citta_LV.json': '02cf966c5eabcbbce22c8ff3c135f5a280011f5d8c0af8433e5266cde464d3e3',
    'citta_NL.json': 'e99a5805a9cefe6f4d0d9f27a0ab8ebb25333719c01f7f66170762aeb7aa1fd2',
    'citta_NO.json': '1d4a67976c3956d83b4e8f414bbb767381392d7db64e0e7134cb5cbb9ce58316',
    'citta_PL.json': '5c17f089463d2b538426ffe9973f95168303481e5e0fc16c126a97463e6546a7',
    'citta_PT.json': 'af670d4bc9f67f5e4303f950e145374916a14983afc20f50c84e7e25a8b88ffe',
    'citta_RO.json': '08d14d59c55a73a80a5b9178ab53ff2449aafc74ec99226e5751ca0e8616f252',
    'citta_RU.json': '5024bf63ac2c4f0afc6de1287cbe5ae33885f0806c95ddaf9101d90634b05192',
    'citta_SA.json': '48e3b3361c1f32a1059360f34ee5873b5f10d3da16f48c844b2851fc591d8289',
    'citta_SE.json': 'b65bfbd9035500831c1575b1f958883b2e48b18f908fef343ba66a4a03213aae',
    'citta_SI.json': '3269b6b7eadfc17031e398537b55408692ff0e5e8512bb80c21ea3186d900a5c',
    'citta_SK.json': 'e52166ca8957c6f056993c94d2d4a91dd8f3012c94cfa5f147d7f889cda16657',
    'citta_TR.json': 'b11a6ad1f0cd923b87ceef3db1ce34c83ef072fb4255e60ac84b805c19c0097c',
    'citta_UA.json': '4d51c5a5f6166bd98e05e2254b2c2353e92e3f90fc494bc16d2cb00173c3906c',
    'citta_UZ.json': '1fed39c7e12280ea0ff863dba5209416fd2f2990cce4607729dcdf534dc88531',
    'nel_forms.csv': '30601828761662c5bf8a3f1e4d8f07aa7de485a48ce2e165dd5e8f4017f21565',
    'nel_languages.csv': '47f2b7190b3ebe5d978805474a65c7b63707190eb1a2ac400234a64cb7c20df0',
    'nel_parameters.csv': 'b32bacf932a08b511e762d0fb14093314cb43d791626737a53a90f8a7213206b',
    'sig_forenames.csv': 'b55fbdd0cbc8ddfa7345322e9ebd479cc52fa1f90a5ee7e382a68b5487b01292',
}
# SHA-256 dei serbatoi di nomi estratti da Faker/sigpwned (fissato al collaudo).
SHA_SERBATOI_NOMI = 'a18784a8f69195735dc3566471e36920fcc124474277775e961c4f84a3e6e66b'

import os, sys, io, re, csv, json, hashlib, random, zipfile, unicodedata, argparse, subprocess, urllib.request


def esigi(cond, msg):
    """Controllo che resta attivo anche con python -O (v3.1)."""
    if not cond:
        raise SystemExit('FERMO: ' + msg)


esigi(not sys.flags.optimize, 'non eseguire con python -O: gli assert sono controlli della prova')
REPO_UFFICIALE = 'github.com/Gabbarte/linear-a-decipherment-simulator'
N_PROVA = 50                       # fissato nel protocollo (sfida-scala.md, §4)

# ============================================================================
# SILLABARIO, LOGOGRAMMI (prompt H1, passo 2-3)
# ============================================================================
SILLABARIO = ('a e i o u da de di do du ja je jo ju ka ke ki ko ku ma me mi mo mu '
              'na ne ni no nu pa pe pi po pu qa qe qi qo ra re ri ro ru sa se si so su '
              'ta te ti to tu wa we wi wo za ze zo').split()
assert len(SILLABARIO) == 60 and len(set(SILLABARIO)) == 60
SEGNI_SENZA_VALORE = ['*30%d' % i for i in range(1, 9)]
SILLABE_MANCANTI = {'ji': 'i', 'wu': 'u', 'qu': 'ku', 'zi': 'si', 'zu': 'su'}   # regola fissa
for _s, _r in SILLABE_MANCANTI.items():
    assert _s not in SILLABARIO and _r in SILLABARIO
LOGOGRAMMI = {'GRA': 'grano', 'VIN': 'vino', 'OLE': 'olio', 'FIC': 'fichi', 'OVIS': 'pecora',
              'CAP': 'capra', 'SUS': 'maiale', 'BOS': 'bue', 'TELA': 'tessuto', 'VAS': 'vaso'}
LOGO_CONCETTO = {'176_grain': 'GRA', '351_corn': 'GRA', '357_oil': 'OLE', '137_sheep': 'OVIS',
                 '138_pig': 'SUS', '134_cow': 'BOS', '135_bull': 'BOS', '365_cloth': 'TELA',
                 '345_pot': 'VAS', '344_cup': 'VAS'}

# ============================================================================
# TABELLA FISSA CONCETTO NEL -> CAMPO
# NEL non ha "total" né "missing": al loro posto i concetti NEL più vicini,
# dichiarati qui (639_everything = "tutto"; 263_gap = "lacuna, mancanza").
# ============================================================================
CAMPI = ['merci', 'cibi e bevande', 'animali', 'piante', 'recipienti', 'tessuti', 'metalli',
         'ruoli e mestieri', 'parentela', 'dare e ricevere', 'totale', 'mancante']
CONCETTO_TOTALE = '639_everything'
CONCETTO_MANCANTE = '263_gap'
_T = {
    'merci': '426_ware 422_money 270_item 271_thing 292_load 338_bundle 285_heap 256_piece 257_part '
             '258_half 425_price 428_wealth 299_wood 300_board 301_slab 64_stone 190_clay 191_sand '
             '188_coal 183_ash 189_glass 304_stick 303_pole 122_horn 124_fur 123_feather',
    'cibi e bevande': '348_food 347_meal 349_dish 350_meat 351_corn 352_mush 353_bread 354_slice 355_fat '
                      '356_butter 357_oil 358_salt 359_soup 360_honey 361_milk 63_water 129_egg 176_grain '
                      '171_berry 172_apple 173_mushroom 174_onion 175_seed',
    'animali': '132_animal 133_flock 134_cow 135_bull 136_horse 137_sheep 138_pig 139_dog 140_cat 141_bear '
               '143_elk 144_fox 145_hare 146_mouse 147_wolf 148_bird 150_chicken 151_cock 152_goose '
               '153_eagle 154_duck 160_fish 163_snake 157_crow 159_swan 156_crane 164_worm',
    'piante': '109_flower 110_grass 111_root 112_tree 113_trunk 114_bark 116_twig 117_leaf 118_birch '
              '119_pine 120_willow 121_fir 177_hay 178_peelhusk',
    'recipienti': '316_box 337_pouch 339_bag 340_bucket 342_dishes 343_sack 344_cup 345_pot 346_kettle 341_coverlid',
    'tessuti': '365_cloth 364_wool 363_leather 367_thread 366_needle 371_clothes 372_shirt 376_belt '
               '387_blanket 389_scarf 390_towel 381_ribbon 384_strap 385_string',
    'metalli': '185_iron 186_gold 187_silver 380_ring 328_knife 329_nail 331_hook',
    'ruoli e mestieri': '417_worker 418_boss 419_master 420_doctor 421_teacher 432_king 246_guest 251_friend '
                        '252_companion 436_enemy 192_human 193_man 194_woman 243_people',
    'parentela': '195_child 196_boy 197_girl 198_family 199_grandfather 200_grandmother 201_parents '
                 '202_father 203_mother 204_son 205_daughter 206_brother 207_sister 208_uncle 209_aunt '
                 '210_husband 211_wife',
    'dare e ricevere': '898_give 900_give 899_hand 886_receive 885_get 887_take 883_bring 882_send 1011_buy '
                       '1012_sell 1013_payfor 1014_pay 1010_own 876_keep 884_add 881_divide 1004_count '
                       '1005_calculate 1003_measure 247_gift',
    'totale': CONCETTO_TOTALE,
    'mancante': CONCETTO_MANCANTE,
}
TABELLA_CONCETTI = []          # [(id_concetto_NEL, campo)] in ordine fisso
for _c in CAMPI:
    for _p in _T[_c].split():
        TABELLA_CONCETTI.append((_p, _c))
CAMPO_DI = dict(TABELLA_CONCETTI)
assert len(CAMPO_DI) == len(TABELLA_CONCETTI), 'concetto ripetuto nella tabella'
assert len(TABELLA_CONCETTI) > N_CONCETTI
CAMPI_MERCE = ['merci', 'cibi e bevande', 'animali', 'piante', 'recipienti', 'tessuti', 'metalli']

LINGUE_ESCLUSE = {'ell', 'pes'}   # greco moderno, farsi

# ============================================================================
# FONTI DEI NOMI PER LINGUA (NEL ID -> fonte persone, paese/stati dei luoghi, regole di grafia)
# Le lingue NEL che non sono qui non hanno una fonte di nomi: escono dall'insieme.
# ============================================================================
_FF = ['first_names_female', 'first_names_male', 'first_names']
NOMI_PER_LINGUA = {
    'fin': (('faker', 'fi_FI', _FF), ('FI', None), 'fi'),
    'ekk': (('faker', 'et_EE', ['first_names_female_est', 'first_names_male_est', 'last_names_est']), ('EE', None), 'et'),
    'hun': (('faker', 'hu_HU', _FF), ('HU', None), 'hu'),
    'ben': (('faker', 'bn_BD', _FF), ('BD', None), 'indic_bn'),
    'hin': (('faker', 'hi_IN', _FF), ('IN', ['UP', 'MP', 'BR', 'RJ', 'HR', 'UK', 'JH', 'CT', 'DL', 'HP']), 'indic_hi'),
    'hye': (('faker', 'hy_AM', _FF), ('AM', None), 'cyr'),
    'bul': (('faker', 'bg_BG', _FF), ('BG', None), 'cyr'),
    'hrv': (('faker', 'hr_HR', _FF), ('HR', None), 'sla'),
    'slv': (('faker', 'sl_SI', _FF), ('SI', None), 'sla'),
    'slk': (('faker', 'sk_SK', _FF), ('SK', None), 'sla'),
    'ces': (('faker', 'cs_CZ', _FF), ('CZ', None), 'sla'),
    'pol': (('faker', 'pl_PL', _FF), ('PL', None), 'pl'),
    'ukr': (('faker', 'uk_UA', _FF), ('UA', None), 'cyr'),
    'rus': (('faker', 'ru_RU', _FF), ('RU', None), 'cyr'),
    'lit': (('faker', 'lt_LT', _FF + ['last_names']), ('LT', None), 'sla'),
    'lav': (('faker', 'lv_LV', _FF), ('LV', None), 'sla'),
    'isl': (('faker', 'is_IS', _FF), ('IS', None), 'is'),
    'nor': (('faker', 'no_NO', _FF), ('NO', None), 'sca'),
    'swe': (('faker', 'sv_SE', _FF), ('SE', None), 'sca'),
    'dan': (('faker', 'da_DK', _FF), ('DK', None), 'sca'),
    'deu': (('faker', 'de_DE', _FF), ('DE', None), 'de'),
    'nld': (('faker', 'nl_NL', _FF), ('NL', None), 'nl'),
    'eng': (('faker', 'en_GB', _FF), ('GB', None), 'en'),
    'gle': (('faker', 'ga_IE', _FF), ('IE', None), 'ga'),
    'fra': (('faker', 'fr_FR', _FF), ('FR', None), 'fr'),
    'spa': (('faker', 'es_ES', _FF), ('ES', None), 'es'),
    'por': (('faker', 'pt_PT', _FF), ('PT', None), 'pt'),
    'ita': (('faker', 'it_IT', _FF), ('IT', None), 'it'),
    'ron': (('faker', 'ro_RO', _FF), ('RO', None), 'ro'),
    'tur': (('faker', 'tr_TR', _FF), ('TR', None), 'tr'),
    'azj': (('faker', 'az_AZ', _FF), ('AZ', None), 'az'),
    'uzn': (('faker', 'uz_UZ', _FF), ('UZ', None), 'uz'),
    'kor': (('faker', 'ko_KR', _FF + ['last_names']), ('KR', None), 'ko'),
    'jpn': (('faker_roma', 'ja_JP', ['first_romanized_names_female', 'first_romanized_names_male', 'last_romanized_names']), ('JP', None), 'ja'),
    'kat': (('faker', 'ka_GE', _FF), ('GE', None), 'cyr'),
    'tam': (('faker', 'ta_IN', _FF), ('IN', ['TN']), 'indic_ta'),
    'arb': (('sigpwned', 'AE DZ EG IQ JO KW LB LY MA SA TN', None), ('SA', None), 'ar'),
    'cmn': (('faker_roma', 'zh_CN', ['first_romanized_names', 'last_romanized_names']), ('CN', None), 'zh'),
}

# ============================================================================
# SEGMENTI: forma ridotta comune (IPA di NEL e nomi romanizzati finiscono qui)
# ============================================================================
VOCALI = ['a', 'e', 'i', 'o', 'u']
CONSONANTI = ['p', 'b', 'f', 'v', 't', 'th', 'd', 'dh', 'k', 'g', 'x', 'gh', 'kw', 'gw', 'ts', 'dz',
              'tsh', 'dzh', 's', 'z', 'sh', 'zh', 'm', 'n', 'ny', 'ng', 'r', 'l', 'j', 'w', 'h', '?']
_IPA_V = {'a': 'a', 'ɑ': 'a', 'ɐ': 'a', 'ʌ': 'a', 'æ': 'e', 'ɛ': 'e', 'e': 'e', 'ə': 'e', 'ɜ': 'e', 'ɘ': 'e',
          'ø': 'e', 'œ': 'e', 'ɶ': 'e', 'i': 'i', 'ɪ': 'i', 'ɨ': 'i', 'y': 'i', 'ʏ': 'i', 'o': 'o', 'ɔ': 'o',
          'ɒ': 'o', 'ɤ': 'o', 'ɵ': 'o', 'ɞ': 'o', 'u': 'u', 'ʊ': 'u', 'ɯ': 'u', 'ʉ': 'u'}
_IPA_C = {'p': 'p', 'b': 'b', 'f': 'f', 'ɸ': 'f', 'v': 'v', 'β': 'v', 'ʋ': 'v', 't': 't', 'ʈ': 't', 'θ': 'th',
          'd': 'd', 'ɖ': 'd', 'ð': 'dh', 'k': 'k', 'g': 'g', 'ɡ': 'g', 'c': 'k', 'ɟ': 'g', 'q': 'k', 'ɢ': 'g',
          'x': 'x', 'χ': 'x', 'ɣ': 'gh', 'ʁ': 'gh', 's': 's', 'z': 'z', 'ʃ': 'sh', 'ʒ': 'zh', 'ɕ': 'sh',
          'ʑ': 'zh', 'ʂ': 'sh', 'ʐ': 'zh', 'ç': 'sh', 'ʝ': 'j', 'ɧ': 'sh', 'm': 'm', 'ɱ': 'm', 'n': 'n',
          'ɳ': 'n', 'ɲ': 'ny', 'ŋ': 'ng', 'ɴ': 'ng', 'r': 'r', 'ɾ': 'r', 'ɹ': 'r', 'ɻ': 'r', 'ʀ': 'r', 'ɽ': 'r',
          'ɺ': 'l', 'l': 'l', 'ɭ': 'l', 'ʎ': 'l', 'ɫ': 'l', 'ʟ': 'l', 'ɬ': 'sh', 'ɮ': 'l', 'j': 'j', 'ɥ': 'j',
          'w': 'w', 'ʍ': 'w', 'h': 'h', 'ɦ': 'h', 'ʔ': '?', 'ħ': 'h', 'ʕ': 'h', 'ʜ': 'h', 'ʢ': 'h', 'ʡ': '?',
          'ʘ': '?'}
_IPA_AFFR = {('t', 's'): 'ts', ('d', 'z'): 'dz', ('t', 'ʃ'): 'tsh', ('t', 'ɕ'): 'tsh', ('ʈ', 'ʂ'): 'tsh',
             ('d', 'ʒ'): 'dzh', ('d', 'ʑ'): 'dzh', ('ɖ', 'ʐ'): 'dzh', ('c', 'ç'): 'tsh', ('ɟ', 'ʝ'): 'dzh',
             ('p', 'f'): 'f', ('k', 'x'): 'x', ('t', 'ɬ'): 'tsh', ('d', 'ɮ'): 'dzh', ('q', 'χ'): 'x',
             ('t', 'θ'): 'th', ('d', 'ð'): 'dh'}
_IPA_SCARTO = set('ːˑʲʰʷˠˤʼ’ˀ²³⁴¹⁵ˈˌ͡‿') | {'+', '_', '#'}


def nel_a_ridotta(segments):
    """Colonna Segments di NEL -> lista di segmenti ridotti. Errore su simboli ignoti."""
    out = []
    for tok in segments.split():
        if tok in ('+', '_', '#'):
            continue
        labiale = 'ʷ' in tok
        base = [ch for ch in unicodedata.normalize('NFD', tok)
                if unicodedata.category(ch) != 'Mn' and ch not in _IPA_SCARTO]
        if not base:
            continue
        i = 0
        while i < len(base):
            ch = base[i]
            if i + 1 < len(base) and (ch, base[i + 1]) in _IPA_AFFR:
                out.append(_IPA_AFFR[(ch, base[i + 1])]); i += 2; continue
            if ch in _IPA_V:
                out.append(_IPA_V[ch])
            elif ch in _IPA_C:
                s = _IPA_C[ch]
                if labiale and s in ('k', 'g'):
                    s = s + 'w'
                out.append(s)
            else:
                raise ValueError('simbolo IPA non classificato: %r in %r' % (ch, segments))
            i += 1
    return out


# --- nomi romanizzati -> segmenti ridotti --------------------------------------
_BASE_LAT = {'a': ['a'], 'e': ['e'], 'i': ['i'], 'o': ['o'], 'u': ['u'], 'b': ['b'], 'c': ['k'], 'd': ['d'],
             'f': ['f'], 'g': ['g'], 'h': ['h'], 'j': ['j'], 'k': ['k'], 'l': ['l'], 'm': ['m'], 'n': ['n'],
             'p': ['p'], 'q': ['k'], 'r': ['r'], 's': ['s'], 't': ['t'], 'v': ['v'], 'w': ['w'], 'x': ['k', 's'],
             'z': ['z'], 'ä': ['e'], 'æ': ['e'], 'ö': ['e'], 'ø': ['e'], 'œ': ['e'], 'ü': ['i'], 'å': ['o'],
             'õ': ['o'], 'ı': ['i'], 'ə': ['e'], 'ă': ['e'], 'â': ['i'], 'î': ['i'], 'š': ['sh'], 'č': ['tsh'],
             'ć': ['tsh'], 'ž': ['zh'], 'ź': ['zh'], 'ż': ['zh'], 'ś': ['sh'], 'ł': ['w'], 'ń': ['ny'],
             'ň': ['ny'], 'ñ': ['ny'], 'ř': ['r'], 'đ': ['dzh'], 'ð': ['dh'], 'þ': ['th'], 'ß': ['s'],
             'ş': ['sh'], 'ș': ['sh'], 'ţ': ['ts'], 'ț': ['ts'], 'ç': ['tsh'], 'ğ': ['gh'], 'ģ': ['g'],
             'ķ': ['k'], 'ļ': ['l'], 'ņ': ['ny'], 'ŋ': ['ng'], 'ŭ': ['u']}
_GEN = {'tsch': ['tsh'], 'sch': ['sh'], 'sh': ['sh'], 'ch': ['tsh'], 'zh': ['zh'], 'kh': ['x'], 'gh': ['gh'],
        'th': ['t'], 'ph': ['f'], 'ts': ['ts'], 'tz': ['ts'], 'dzh': ['dzh'], 'dz': ['dz'], 'dj': ['dzh'],
        'ny': ['ny'], 'nj': ['ny'], 'qu': ['kw'], 'ck': ['k']}
REGOLE_GRAFIA = {
    'fi': {}, 'et': {},
    'hu': {'sz': ['s'], 's': ['sh'], 'cs': ['tsh'], 'zs': ['zh'], 'dzs': ['dzh'], 'gy': ['g'], 'ty': ['k'],
           'ly': ['j'], 'c': ['ts']},
    'pl': {'sz': ['sh'], 'cz': ['tsh'], 'rz': ['zh'], 'ch': ['x'], 'w': ['v'], 'c': ['ts'], 'dż': ['dzh'],
           'dź': ['dzh'], 'ó': ['u']},
    'sla': {'c': ['ts'], 'ch': ['x'], 'dž': ['dzh'], 'lj': ['l', 'j']},
    'cyr': {'shch': ['sh', 'tsh'], 'ia': ['j', 'a'], 'iu': ['j', 'u'], 'ie': ['j', 'e'], 'y': ['i']},
    'de': {'ch': ['x'], 'z': ['ts'], 'w': ['v'], 'v': ['f'], 'ei': ['a', 'i'], 'eu': ['o', 'i'], 'ie': ['i']},
    'nl': {'ij': ['e', 'i'], 'oe': ['u'], 'ch': ['x'], 'g': ['x'], 'w': ['v'], 'sch': ['s', 'x']},
    'en': {'th': ['th'], 'j': ['dzh'], 'wh': ['w'], 'ee': ['i'], 'oo': ['u'], 'ce': ['s', 'e'], 'ci': ['s', 'i']},
    'ga': {'bh': ['v'], 'mh': ['v'], 'dh': ['gh'], 'ch': ['x'], 'th': ['h'], 'sh': ['h'], 'fh': []},
    'fr': {'ch': ['sh'], 'ou': ['u'], 'eau': ['o'], 'au': ['o'], 'ai': ['e'], 'oi': ['w', 'a'], 'j': ['zh'],
           'gn': ['ny'], 'qu': ['k'], 'ç': ['s'], 'ce': ['s', 'e'], 'ci': ['s', 'i'], 'ge': ['zh', 'e'],
           'gi': ['zh', 'i'], 'h': []},
    'es': {'j': ['x'], 'll': ['j'], 'ch': ['tsh'], 'ce': ['th', 'e'], 'ci': ['th', 'i'], 'z': ['th'],
           'qu': ['k'], 'gue': ['g', 'e'], 'gui': ['g', 'i'], 'ge': ['x', 'e'], 'gi': ['x', 'i'], 'h': [],
           'v': ['b']},
    'pt': {'lh': ['l', 'j'], 'nh': ['ny'], 'ch': ['sh'], 'j': ['zh'], 'ç': ['s'], 'ce': ['s', 'e'],
           'ci': ['s', 'i'], 'qu': ['k'], 'h': [], 'x': ['sh']},
    'it': {'ch': ['k'], 'gh': ['g'], 'ce': ['tsh', 'e'], 'ci': ['tsh', 'i'], 'ge': ['dzh', 'e'],
           'gi': ['dzh', 'i'], 'gn': ['ny'], 'gli': ['l', 'j', 'i'], 'sce': ['sh', 'e'], 'sci': ['sh', 'i'],
           'z': ['ts'], 'h': []},
    'ro': {'ce': ['tsh', 'e'], 'ci': ['tsh', 'i'], 'ge': ['dzh', 'e'], 'gi': ['dzh', 'i'], 'ch': ['k'],
           'gh': ['g']},
    'tr': {'c': ['dzh'], 'j': ['zh']},
    'az': {'c': ['dzh'], 'j': ['zh'], 'x': ['x'], 'q': ['g']},
    'uz': {"o'": ['o'], "g'": ['gh'], 'x': ['x'], 'q': ['k'], 'j': ['dzh']},
    'is': {'hv': ['kw'], 'au': ['e', 'i']},
    'sca': {'skj': ['sh'], 'sj': ['sh'], 'kj': ['tsh'], 'tj': ['tsh']},
    'ja': {'j': ['dzh']},
    'zh': {'zh': ['dzh'], 'q': ['tsh'], 'x': ['sh'], 'j': ['dzh'], 'c': ['ts'], 'z': ['dz']},
    'ko': {'eo': ['o'], 'eu': ['u'], 'ae': ['e'], 'oe': ['e'], 'j': ['dzh']},
    'ar': {'th': ['th'], 'dh': ['dh'], 'j': ['dzh'], 'ou': ['u']},
    'in': {'aa': ['a'], 'ee': ['i'], 'oo': ['u'], 'th': ['t'], 'dh': ['d'], 'bh': ['b'], 'ph': ['p'],
           'gh': ['g'], 'kh': ['k'], 'zh': ['l'], 'j': ['dzh'], 'v': ['v'], 'y': ['j']},
}


def latino_a_ridotta(nome, regole):
    """Nome in alfabeto latino -> segmenti ridotti; None se contiene caratteri non previsti."""
    s = unicodedata.normalize('NFC', nome.strip().lower())
    s = s.replace('`', '').replace('ʻ', "'").replace('’', "'")
    if regole != 'uz':
        s = s.replace("'", '')
    if not s or re.search(r"[\s\-0-9.()/,]", s):
        return None
    tab = dict(_GEN)
    tab.update(REGOLE_GRAFIA.get(regole, {}))
    chiavi = sorted(tab, key=lambda k: (-len(k), k))
    out, i = [], 0
    while i < len(s):
        for k in chiavi:
            if s.startswith(k, i):
                out.extend(tab[k]); i += len(k); break
        else:
            ch = s[i]
            if ch == 'y':
                nxt = s[i + 1] if i + 1 < len(s) else ''
                out.append('j' if nxt in 'aeiouäöüåæø' else 'i')
            elif ch in _BASE_LAT:
                out.extend(_BASE_LAT[ch])
            else:
                d = unicodedata.normalize('NFD', ch)[0]
                if d in _BASE_LAT and d != ch:
                    out.extend(_BASE_LAT[d])
                else:
                    return None
            i += 1
    # consonanti doppie scritte -> una
    res = []
    for t in out:
        if res and t == res[-1] and t not in VOCALI:
            continue
        res.append(t)
    if not any(t in VOCALI for t in res) or len(res) < 2:
        return None
    return res


_INDIC_CONS = {'K': 'k', 'KH': 'k', 'G': 'g', 'GH': 'g', 'NG': 'ng', 'C': 'tsh', 'CH': 'tsh', 'J': 'dzh',
               'JH': 'dzh', 'NY': 'ny', 'TT': 't', 'TTH': 't', 'DD': 'd', 'DDH': 'd', 'NN': 'n', 'T': 't',
               'TH': 't', 'D': 'd', 'DH': 'd', 'N': 'n', 'NNN': 'n', 'P': 'p', 'PH': 'p', 'B': 'b', 'BH': 'b',
               'M': 'm', 'Y': 'j', 'YY': 'j', 'R': 'r', 'RR': 'r', 'L': 'l', 'LL': 'l', 'LLL': 'l', 'V': 'v',
               'SH': 'sh', 'SS': 'sh', 'S': 's', 'H': 'h', 'F': 'f', 'Z': 'z', 'Q': 'k', 'KHH': 'x', 'GHH': 'gh',
               'DDDH': 'd', 'RH': 'r'}
_INDIC_VOC = {'A': ['a'], 'AA': ['a'], 'I': ['i'], 'II': ['i'], 'U': ['u'], 'UU': ['u'], 'E': ['e'],
              'EE': ['e'], 'AI': ['a', 'i'], 'O': ['o'], 'OO': ['o'], 'AU': ['a', 'u'], 'VOCALIC R': ['r', 'i'],
              'SHORT E': ['e'], 'SHORT O': ['o'], 'CANDRA E': ['e'], 'CANDRA O': ['o']}


def indic_a_ridotta(nome, regole):
    """Nome in scrittura indiana -> segmenti ridotti, dai nomi Unicode dei caratteri.
    Vocale inerente: 'a' (hindi, tamil), 'o' (bengali); cade in fine di parola in hindi e bengali."""
    inerente = 'o' if regole == 'indic_bn' else 'a'
    cade_finale = regole in ('indic_bn', 'indic_hi')
    out, pend = [], False      # pend: ultima consonante ancora senza vocale
    for ch in unicodedata.normalize('NFC', nome.strip()):
        nm = unicodedata.name(ch, '')
        parti = nm.split(' ', 1)
        if len(parti) < 2 or parti[0] not in ('DEVANAGARI', 'BENGALI', 'TAMIL'):
            return None
        resto = parti[1]
        if resto.startswith('LETTER '):
            x = resto[7:]
            if x in _INDIC_VOC:
                if pend: out.append(inerente)
                out.extend(_INDIC_VOC[x]); pend = False
            else:
                c = x[:-1] if x.endswith('A') else x
                c = {'KHANDA T': 'T'}.get(x, c)
                if c not in _INDIC_CONS:
                    return None
                if pend: out.append(inerente)
                out.append(_INDIC_CONS[c]); pend = True
        elif resto.startswith('VOWEL SIGN '):
            x = resto[11:]
            if x in ('AU LENGTH MARK',):
                continue
            if x not in _INDIC_VOC:
                return None
            out.extend(_INDIC_VOC[x]); pend = False
        elif resto.startswith('SIGN VIRAMA'):
            pend = False
        elif resto.startswith('SIGN ANUSVARA'):
            if pend: out.append(inerente); pend = False
            out.append('n')
        elif resto.startswith('SIGN VISARGA'):
            if pend: out.append(inerente); pend = False
            out.append('h')
        elif resto.startswith(('SIGN NUKTA', 'SIGN CANDRABINDU', 'SIGN AVAGRAHA')):
            continue
        elif resto.startswith('LETTER KHANDA TA'):
            if pend: out.append(inerente)
            out.append('t'); pend = False
        else:
            return None
    if pend and not cade_finale:
        out.append(inerente)
    res = []
    for t in out:
        if res and t == res[-1] and t not in VOCALI:
            continue
        res.append(t)
    if not any(t in VOCALI for t in res) or len(res) < 2:
        return None
    return res


# ============================================================================
# CAMBI FONETICI REGOLARI (menu; 3-7 estratti, in ordine, senza eccezioni)
# ============================================================================
_FRONT = ('i', 'e')
_OCCLUSIVE_SORDE = {'p': 'b', 't': 'd', 'k': 'g'}
_OCCLUSIVE_SONORE = {'b': 'v', 'd': 'dh', 'g': 'gh'}


def _v(t): return t in VOCALI


def c_lenizione(w, par):
    out = list(w)
    for i in range(1, len(w) - 1):
        if _v(w[i - 1]) and _v(w[i + 1]):
            if w[i] in _OCCLUSIVE_SORDE: out[i] = _OCCLUSIVE_SORDE[w[i]]
            elif w[i] in _OCCLUSIVE_SONORE: out[i] = _OCCLUSIVE_SONORE[w[i]]
    return out


def c_palatalizzazione(w, par):
    m = {'k': 'tsh', 'g': 'dzh', 't': 'ts', 'd': 'dz'}
    return [m[t] if t in m and i + 1 < len(w) and w[i + 1] in _FRONT else t for i, t in enumerate(w)]


def c_apocope_vocale(w, par):
    if w and _v(w[-1]) and sum(_v(t) for t in w) >= 2:
        return w[:-1]
    return list(w)


def c_caduta_consonante_finale(w, par):
    if w and not _v(w[-1]):
        return w[:-1]
    return list(w)


def c_spostamento_vocalico(w, par):
    m = par['mappa']
    return [m.get(t, t) for t in w]


def c_caduta_h(w, par):
    return [t for t in w if t not in ('h', '?', 'x', 'gh')]


def c_semplificazione_gruppi(w, par):
    return [t for i, t in enumerate(w) if _v(t) or i + 1 >= len(w) or _v(w[i + 1])]


def c_sincope(w, par):
    vi = [i for i, t in enumerate(w) if _v(t)]
    if len(vi) >= 3:
        j = vi[1]
        if 0 < j < len(w) - 1 and not _v(w[j - 1]) and not _v(w[j + 1]):
            return w[:j] + w[j + 1:]
    return list(w)


def c_rotacismo(w, par):
    return [('r' if t in ('s', 'z') and 0 < i < len(w) - 1 and _v(w[i - 1]) and _v(w[i + 1]) else t)
            for i, t in enumerate(w)]


def c_caduta_nasale(w, par):
    return [t for i, t in enumerate(w)
            if not (t in ('n', 'm', 'ng', 'ny') and i + 1 < len(w) and not _v(w[i + 1]))]


MENU_CAMBI = {
    'lenizione': c_lenizione,                     # p t k > b d g, b d g > v dh gh tra vocali
    'palatalizzazione': c_palatalizzazione,       # k g t d > tsh dzh ts dz davanti a i e
    'caduta_vocale_finale': c_apocope_vocale,
    'caduta_consonante_finale': c_caduta_consonante_finale,
    'spostamento_vocalico': c_spostamento_vocalico,
    'caduta_h': c_caduta_h,                       # h, ?, x, gh > zero
    'semplificazione_gruppi': c_semplificazione_gruppi,   # C1C2 > C2
    'sincope': c_sincope,
    'rotacismo': c_rotacismo,                     # s z > r tra vocali
    'caduta_nasale_davanti_consonante': c_caduta_nasale,
}
ORDINE_MENU = sorted(MENU_CAMBI)


def estrai_cambi(rng):
    n = rng.randint(N_CAMBI_MIN, N_CAMBI_MAX)
    nomi = rng.sample(ORDINE_MENU, n)
    cambi = []
    for nm in nomi:
        par = {}
        if nm == 'spostamento_vocalico':
            catena = rng.sample(VOCALI, rng.randint(2, 3))
            par['mappa'] = {catena[i]: catena[(i + 1) % len(catena)] for i in range(len(catena))}
        cambi.append({'cambio': nm, 'parametri': par})
    return cambi


def applica_cambi(w, cambi):
    for c in cambi:
        w = MENU_CAMBI[c['cambio']](list(w), c['parametri'])
    return list(w)


# ============================================================================
# GRAFIA (prompt H1, passo 2)
# ============================================================================
SERIE = {'p': 'p', 'b': 'p', 'f': 'p', 'v': 'w', 't': 't', 'th': 't', 'd': 'd', 'dh': 'd', 'k': 'k', 'g': 'k',
         'x': 'k', 'gh': 'k', 'kw': 'q', 'gw': 'q', 'ts': 'z', 'dz': 'z', 'tsh': 'z', 'dzh': 'z', 's': 's',
         'z': 's', 'sh': 's', 'zh': 's', 'm': 'm', 'n': 'n', 'ny': 'n', 'ng': 'n', 'r': 'r', 'l': 'r', 'j': 'j',
         'w': 'w', 'h': None, '?': None}
assert set(SERIE) == set(CONSONANTI)
OCCLUSIVE_SERIE = {'p', 't', 'd', 'k', 'q', 'z'}
OMISSIBILI = {'s', 'm', 'n', 'r'}


def scrivi(w):
    """Segmenti -> sillabe (valori veri). Consonanti finali non scritte; gruppi: s m n r
    davanti a occlusiva omessi, altrimenti vocale d'eco; h e ? non scritti; l=r; sorde,
    sonore e aspirate confuse tranne d; sillabe mancanti con SILLABE_MANCANTI."""
    seq = []
    for t in w:
        if t in VOCALI:
            seq.append(('V', t))
        else:
            s = SERIE[t]
            if s is not None:
                seq.append(('C', s))
    out, grp = [], []
    for kind, x in seq:
        if kind == 'C':
            grp.append(x); continue
        for j, c in enumerate(grp[:-1]):
            if c in OMISSIBILI and grp[j + 1] in OCCLUSIVE_SERIE:
                continue
            out.append(c + x)          # vocale d'eco
        out.append((grp[-1] if grp else '') + x)
        grp = []
    res = [SILLABE_MANCANTI.get(s, s) for s in out]
    for s in res:
        assert s in SILLABARIO, s
    return res


# ============================================================================
# CASUALITÀ: tutto da semi registrati
# ============================================================================
def rng_da(seme, etichetta):
    return random.Random(int.from_bytes(hashlib.sha256(seme + b'|' + etichetta.encode()).digest(), 'big'))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canonico(d):
    return json.dumps(d, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('utf-8')


# ============================================================================
# DATI: scaricamento verificato
# ============================================================================
def scarica(url, nome):
    os.makedirs(CARTELLA_CACHE, exist_ok=True)
    p = os.path.join(CARTELLA_CACHE, nome)
    if not os.path.exists(p):
        with urllib.request.urlopen(url, timeout=120) as r:
            dati = r.read()
        with open(p, 'wb') as f:
            f.write(dati)
    with open(p, 'rb') as f:
        dati = f.read()
    h = sha(dati)
    assert SHA_FILE.get(nome) == h, 'file scaricato diverso da quello del collaudo: %s %s' % (nome, h)
    return dati, h


def assicura_pacchetti():
    def versione(mod):
        import importlib.metadata
        try:
            return importlib.metadata.version(mod)
        except importlib.metadata.PackageNotFoundError:     # non installato: lo si installa sotto
            return None
    req = []
    if versione('faker') != FAKER_VERSIONE: req.append('faker==' + FAKER_VERSIONE)
    if versione('unidecode') != UNIDECODE_VERSIONE: req.append('unidecode==' + UNIDECODE_VERSIONE)
    if req:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q'] + req, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for m in list(sys.modules):
            if m.startswith(('faker', 'unidecode')):
                del sys.modules[m]
        import importlib, site
        for d in [site.getusersitepackages()] + list(site.getsitepackages()):
            if os.path.isdir(d) and d not in sys.path:
                sys.path.append(d)
        importlib.invalidate_caches()
        try:
            import faker, unidecode      # noqa: F401  (v3.3: import nello stesso processo)
        except ImportError as e:
            esigi(False, 'pacchetti installati ma non importabili in questo processo: %s; rilanciare il comando' % e)
        r = subprocess.run([sys.executable, '-c', 'import importlib.metadata as m; '
                            'print(m.version("faker"), m.version("unidecode"))'], capture_output=True, text=True)
        esigi(r.returncode == 0 and r.stdout.split() == [FAKER_VERSIONE, UNIDECODE_VERSIONE],
              'installazione di faker/unidecode non riuscita: ' + (r.stdout + r.stderr)[-300:])
        return
    esigi(versione('faker') == FAKER_VERSIONE and versione('unidecode') == UNIDECODE_VERSIONE,
          'versioni di faker/unidecode diverse da quelle fissate')


def leggi_csv(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))


def carica_dati():
    assicura_pacchetti()
    import importlib
    from unidecode import unidecode
    hashes = {}
    dati = {}
    for f in ('forms.csv', 'languages.csv', 'parameters.csv'):
        b, hashes['NEL/' + f] = scarica(NEL + f, 'nel_' + f)
        dati[f] = leggi_csv(b)
    b, hashes['sigpwned/common-forenames-by-country.csv'] = scarica(SIG + 'common-forenames-by-country.csv', 'sig_forenames.csv')
    forenames = leggi_csv(b)
    paesi = sorted({v[1][0] for v in NOMI_PER_LINGUA.values()})
    citta = {}
    for p in paesi:
        b, hashes['dr5hn/' + p + '.json'] = scarica(CSC + p + '.json', 'citta_' + p + '.json')
        citta[p] = json.loads(b.decode('utf-8'))

    lingue = {r['ID']: r for r in dati['languages.csv']}
    parametri = {r['ID']: r for r in dati['parameters.csv']}
    for p, _ in TABELLA_CONCETTI:
        assert p in parametri, 'concetto non in NEL: ' + p

    # forme: per (lingua, concetto) la prima forma (indice più basso) con segmenti ridotti non vuoti
    def indice(r):
        return int(r['ID'].rsplit('-', 1)[1])
    forme = {}
    for r in sorted(dati['forms.csv'], key=lambda r: (r['Language_ID'], r['Parameter_ID'], indice(r))):
        k = (r['Language_ID'], r['Parameter_ID'])
        if k in forme or r['Parameter_ID'] not in CAMPO_DI:
            continue
        rid = nel_a_ridotta(r['Segments'])
        if rid and any(t in VOCALI for t in rid):
            forme[k] = (r, rid)
    # controllo: ogni simbolo di NEL è classificato (anche fuori tabella)
    for r in dati['forms.csv']:
        nel_a_ridotta(r['Segments'])

    # serbatoi di nomi
    serbatoi = {}
    for lid in sorted(NOMI_PER_LINGUA):
        (tipo, loc, attrs), (paese, stati), regole = NOMI_PER_LINGUA[lid]
        grezzi = []
        if tipo in ('faker', 'faker_roma'):
            P = importlib.import_module('faker.providers.person.' + loc).Provider
            for a in attrs:
                v = getattr(P, a, None) or ()
                grezzi.extend(list(v.keys()) if isinstance(v, dict) else list(v))
        else:
            cc = loc.split()
            grezzi = [r['Romanized Name'] for r in forenames if r['Country'] in cc]
        persone = []
        visti = set()
        for g in grezzi:
            if g in visti:
                continue
            visti.add(g)
            if regole.startswith('indic'):
                rid = indic_a_ridotta(g, regole)
                roman = None
            else:
                roman = unidecode(g) if regole in ('cyr', 'ko') else g
                rid = latino_a_ridotta(roman, regole)
            if rid:
                persone.append({'originale': g, 'romanizzato': roman, 'ridotta': rid})
        luoghi = []
        visti = set()
        reg_luoghi = {'cyr': 'en', 'indic_bn': 'in', 'indic_hi': 'in', 'indic_ta': 'in'}.get(regole, regole)
        for c in citta[paese]:
            if stati and c.get('state_code') not in stati:
                continue
            nm = re.sub(r'(?i)[\s-](shi|ku|gun|machi|mura|cho|city|district|town|village)$', '', c['name'].strip())
            if nm in visti:
                continue
            visti.add(nm)
            rid = latino_a_ridotta(nm, reg_luoghi)
            if rid:
                luoghi.append({'originale': c['name'], 'pulito': nm, 'wikidata': c.get('wikiDataId'),
                               'id_dr5hn': c.get('id'), 'stato': c.get('state_code'), 'ridotta': rid})
        serbatoi[lid] = {'persone': sorted(persone, key=lambda x: x['originale']),
                         'luoghi': sorted(luoghi, key=lambda x: x['pulito']),
                         'fonte_persone': {'tipo': tipo, 'locale_o_paesi': loc, 'attributi': attrs,
                                           'faker': FAKER_VERSIONE, 'unidecode': UNIDECODE_VERSIONE},
                         'fonte_luoghi': {'url': CSC + paese + '.json', 'stati': stati},
                         'regole_grafia': regole, 'regole_grafia_luoghi': reg_luoghi}
    h_serb = sha(canonico(serbatoi))
    assert h_serb == SHA_SERBATOI_NOMI, 'serbatoi di nomi diversi dal collaudo: ' + h_serb

    # lingue ammesse
    ammesse = []
    for lid in sorted(lingue):
        if lid in LINGUE_ESCLUSE or lid not in NOMI_PER_LINGUA:
            continue
        disp = [p for p, _ in TABELLA_CONCETTI if (lid, p) in forme]
        if (lid, CONCETTO_TOTALE) not in forme or (lid, CONCETTO_MANCANTE) not in forme:
            continue
        if len(disp) < N_CONCETTI:
            continue
        if len(serbatoi[lid]['persone']) < N_PERSONE or len(serbatoi[lid]['luoghi']) < N_LUOGHI:
            continue
        ammesse.append(lid)
    assert 'ell' not in ammesse and 'pes' not in ammesse
    assert len(ammesse) == 38, 'lingue ammesse diverse dal collaudo della v2: %d' % len(ammesse)

    # distribuzioni di lunghezza (per lo scenario artificiale), sull'insieme delle lingue ammesse
    lung_lessico = sorted(len(forme[(l, p)][1]) for l in ammesse for p, _ in TABELLA_CONCETTI if (l, p) in forme)
    lung_persone = sorted(len(x['ridotta']) for l in ammesse for x in serbatoi[l]['persone'])
    lung_luoghi = sorted(len(x['ridotta']) for l in ammesse for x in serbatoi[l]['luoghi'])
    return {'lingue': lingue, 'parametri': parametri, 'forme': forme, 'serbatoi': serbatoi,
            'ammesse': ammesse, 'hash_file': hashes, 'hash_serbatoi': h_serb,
            'lung_lessico': lung_lessico, 'lung_persone': lung_persone, 'lung_luoghi': lung_luoghi}


# ============================================================================
# LINGUA DEL PACCHETTO
# ============================================================================
def scegli_concetti(rng, disponibili):
    """totale + mancante + 148 concetti estratti dalla tabella fissa (tra quelli disponibili)."""
    altri = [p for p, _ in TABELLA_CONCETTI if p in disponibili and p not in (CONCETTO_TOTALE, CONCETTO_MANCANTE)]
    scelti = [CONCETTO_TOTALE, CONCETTO_MANCANTE] + rng.sample(altri, N_CONCETTI - 2)
    ordine = {p: i for i, (p, _) in enumerate(TABELLA_CONCETTI)}
    return sorted(scelti, key=lambda p: ordine[p])


def lingua_reale(rng, D, lid):
    disp = {p for p, _ in TABELLA_CONCETTI if (lid, p) in D['forme']}
    concetti = scegli_concetti(rng, disp)
    lessico = []
    for p in concetti:
        riga, rid = D['forme'][(lid, p)]
        lessico.append({'concetto': p, 'campo': CAMPO_DI[p], 'glossa_nel': D['parametri'][p]['Name'],
                        'concepticon': D['parametri'][p]['Concepticon_Gloss'],
                        'riga_forms_csv': dict(riga), 'ridotta': rid})
    S = D['serbatoi'][lid]
    persone = [dict(x, fonte=S['fonte_persone']) for x in rng.sample(S['persone'], N_PERSONE)]
    luoghi = [dict(x, fonte=S['fonte_luoghi']) for x in rng.sample(S['luoghi'], N_LUOGHI)]
    return lessico, persone, luoghi


def lingua_artificiale(rng, D):
    vocali = sorted(rng.sample(VOCALI, rng.randint(3, 5)))
    cons = rng.sample(CONSONANTI, rng.randint(8, 22))
    av, ac = rng.uniform(0.3, 1.2), rng.uniform(0.3, 1.2)
    pv = [1.0 / (i + 1) ** av for i in range(len(vocali))]; rng.shuffle(pv)
    pc = [1.0 / (i + 1) ** ac for i in range(len(cons))]
    p_senza_attacco, p_coda, p_gruppo = rng.uniform(0.05, 0.3), rng.uniform(0.0, 0.45), rng.uniform(0.0, 0.25)

    def sillaba():
        s = []
        if rng.random() >= p_senza_attacco:
            s.append(rng.choices(cons, pc)[0])
            if rng.random() < p_gruppo:
                s.append(rng.choices(cons, pc)[0])
        s.append(rng.choices(vocali, pv)[0])
        if rng.random() < p_coda:
            s.append(rng.choices(cons, pc)[0])
        return s

    def parola(L):
        w = []
        while len(w) < L:
            w.extend(sillaba())
        w = w[:L]
        if not any(t in VOCALI for t in w):
            w[-1] = rng.choices(vocali, pv)[0]
        return w

    suff_p = [sillaba() for _ in range(3)]
    suff_l = [sillaba() for _ in range(2)]
    concetti = scegli_concetti(rng, set(CAMPO_DI))
    lessico = [{'concetto': p, 'campo': CAMPO_DI[p], 'glossa_nel': D['parametri'][p]['Name'],
                'concepticon': D['parametri'][p]['Concepticon_Gloss'], 'riga_forms_csv': None,
                'ridotta': parola(rng.choice(D['lung_lessico']))} for p in concetti]

    def nome(lunghezze, suff):
        L = rng.choice(lunghezze)
        if rng.random() < 0.5:
            sf = rng.choice(suff)
            return parola(max(1, L - len(sf))) + sf
        return parola(L)
    persone = [{'originale': None, 'ridotta': nome(D['lung_persone'], suff_p), 'fonte': 'generato'} for _ in range(N_PERSONE)]
    luoghi = [{'originale': None, 'ridotta': nome(D['lung_luoghi'], suff_l), 'fonte': 'generato'} for _ in range(N_LUOGHI)]
    inventario = {'vocali': vocali, 'pesi_vocali': pv, 'consonanti': cons, 'pesi_consonanti': pc,
                  'p_senza_attacco': p_senza_attacco, 'p_coda': p_coda, 'p_gruppo': p_gruppo,
                  'suffissi_persone': suff_p, 'suffissi_luoghi': suff_l}
    return lessico, persone, luoghi, inventario


# ============================================================================
# CORPUS (prompt H1, passo 3)
# ============================================================================
def genera_corpus(rng, L):
    """L: dizionario con le voci del pacchetto (forme scritte non vuote). Restituisce documenti
    come liste di elementi strutturati, prima dei danni."""
    merci = L['merci']; ruoli = L['ruoli']; parenti = L['parenti']
    persone, luoghi, formula = L['persone'], L['luoghi'], L['formula']
    # pesi alla Zipf, ordine casuale
    def zipf(xs):
        w = [1.0 / (i + 1) ** rng.uniform(0.6, 1.1) for i in range(len(xs))]
        return list(xs), w
    # vocabolario usato: un sottoinsieme a caso del lessico (come in un archivio vero, poche voci ricorrono)
    merci = rng.sample(merci, min(len(merci), rng.randint(20, 35)))
    ruoli = rng.sample(ruoli, min(len(ruoli), rng.randint(3, 6)))
    Zp, Zl, Zm, Zr = zipf(persone), zipf(luoghi), zipf(merci), zipf(ruoli)
    pick = lambda z: rng.choices(z[0], z[1])[0]
    figlio = parenti[0] if parenti else None

    n_doc = rng.randint(DOC_MIN, DOC_MAX)
    obiettivo = rng.randint(PAROLE_MIN, PAROLE_MAX)
    q_vot = rng.uniform(*QUOTA_VOTIVI)
    q_eti = rng.uniform(0.10, 0.30)
    q_nomi = rng.uniform(0.3, 0.7) * (1 - q_vot - q_eti)
    q_mer = 1 - q_vot - q_eti - q_nomi
    tipi = rng.choices(['nomi', 'merci', 'votivo', 'etichetta'], [q_nomi, q_mer, q_vot, q_eti], k=n_doc)
    n_siti = rng.randint(SITI_MIN, SITI_MAX)
    pesi_siti = [rng.uniform(0.5, 2.0) for _ in range(n_siti)]

    def riga_nome():
        r = {'parole': [('P', pick(Zp))], 'num': rng.randint(1, 20)}
        u = rng.random()
        if u < 0.15 and ruoli:
            r['parole'].append(('C', pick(Zr)))
        elif u < 0.23 and figlio:
            r['parole'] += [('C', figlio), ('P', pick(Zp))]
        return r

    def riga_merce():
        parole = []
        logo = rng.choice(sorted(LOGOGRAMMI))
        if rng.random() < 0.6 and merci:
            m = pick(Zm)
            parole.append(('C', m))
            if m['concetto'] in LOGO_CONCETTO and rng.random() < 0.8:
                logo = LOGO_CONCETTO[m['concetto']]
        return {'parole': parole, 'logo': logo, 'num': max(1, int(rng.paretovariate(1.2) * 3))}

    docs = []
    for t in tipi:
        d = {'tipo': t, 'sito': rng.choices(range(1, n_siti + 1), pesi_siti)[0], 'testa': [], 'righe': [],
             'totale': False, 'mancante': None, 'coda': [], 'interrotto': None}
        if t == 'nomi':
            u = rng.random()
            if u < 0.3: d['testa'] = [('L', pick(Zl))]
            elif u < 0.5 and ruoli: d['testa'] = [('C', pick(Zr))]
            d['righe'] = [riga_nome() for _ in range(rng.randint(2, 6))]
            d['totale'] = rng.random() < 0.5
        elif t == 'merci':
            u = rng.random()
            if u < 0.35: d['testa'] = [('L', pick(Zl))]
            elif u < 0.6: d['testa'] = [('P', pick(Zp))]
            d['righe'] = [riga_merce() for _ in range(rng.randint(1, 5))]
            d['totale'] = rng.random() < 0.5
            if d['totale'] and rng.random() < 0.25:
                d['mancante'] = rng.randint(1, 30)
        elif t == 'votivo':
            if rng.random() < 0.5: d['testa'] = [('P', pick(Zp))]
            d['coda'] = [('C', x) for x in formula]
            if rng.random() < 0.3: d['coda'].append(('L', pick(Zl)))
        else:
            k = rng.randint(1, 2)
            for _ in range(k):
                u = rng.random()
                d['testa'].append(('L', pick(Zl)) if u < 0.35 else (('P', pick(Zp)) if u < 0.7 or not merci else ('C', pick(Zm))))
        if t in ('nomi', 'merci') and rng.random() < 0.06:
            d['interrotto'] = rng.random()
        docs.append(d)

    def conta(docs):
        n = np = 0
        for d in docs:
            for k, x in elementi_parola(d):
                n += 1; np += (k == 'P')
        return n, np

    # aggiustamento: numero di parole nell'intervallo, quota di nomi di persona vicina a QUOTA_PERSONE
    for _ in range(20000):
        n, np = conta(docs)
        if abs(n - obiettivo) <= 2 and abs(np / n - QUOTA_PERSONE) < 0.02:
            break
        q = np / n
        if n < obiettivo or (n <= PAROLE_MAX - 6 and abs(q - QUOTA_PERSONE) >= 0.02 and rng.random() < 0.5):
            tipo = 'nomi' if q < QUOTA_PERSONE else 'merci'
            cand = [d for d in docs if d['tipo'] == tipo and len(d['righe']) < 12]
            if cand:
                d = rng.choice(cand)
                d['righe'].append(riga_nome() if tipo == 'nomi' else riga_merce())
        else:
            tipo = 'merci' if q < QUOTA_PERSONE else 'nomi'
            cand = [d for d in docs if d['tipo'] == tipo and len(d['righe']) > 1]
            if cand:
                rng.choice(cand)['righe'].pop()
    return docs, {'n_doc': n_doc, 'obiettivo_parole': obiettivo, 'quote_tipi': {
        'nomi': q_nomi, 'merci': q_mer, 'votivo': q_vot, 'etichetta': q_eti}, 'n_siti': n_siti, 'pesi_siti': pesi_siti}


def righe_visibili(d):
    """Righe e chiusura effettivamente scritte (un documento interrotto perde la fine)."""
    righe = list(d['righe'])
    chiusura = True
    if d['interrotto'] is not None:
        k = max(1, int(len(righe) * d['interrotto']))
        if k < len(righe) or d['totale']:
            righe = righe[:k]; chiusura = False
    return righe, chiusura


def elementi_parola(d):
    out = list(d['testa'])
    righe, chiusura = righe_visibili(d)
    for r in righe:
        out.extend(r['parole'])
    if chiusura and d['totale']:
        out.append(('C', TOTALE_SEGNAPOSTO))
        if d['mancante'] is not None:
            out.append(('C', MANCANTE_SEGNAPOSTO))
    out.extend(d['coda'])
    return out


TOTALE_SEGNAPOSTO = {'concetto': '__totale__'}
MANCANTE_SEGNAPOSTO = {'concetto': '__mancante__'}


def rendi_documento(d, sigla, L, rng_danni, danni):
    """Documento -> lista di token pubblici. danni: registro dei segni perduti (per la chiave)."""
    toks = [sigla]

    def parola(k, x):
        if x is TOTALE_SEGNAPOSTO: x = L['totale']
        if x is MANCANTE_SEGNAPOSTO: x = L['mancante']
        segni = x['scritta'].split('-')
        perso = None
        if rng_danni.random() < QUOTA_PERDUTI:
            perso = rng_danni.randrange(len(segni))
            segni[perso] = '[ ]'
        danni.append({'sigla': sigla, 'classe': k, 'scritta': x['scritta'], 'perso': perso})
        return '-'.join(segni)

    for k, x in d['testa']:
        toks.append(parola(k, x))
    righe, chiusura = righe_visibili(d)
    somma = 0
    for r in righe:
        for k, x in r['parole']:
            toks.append(parola(k, x))
        if 'logo' in r:
            toks.append(r['logo'])
        toks.append(str(r['num']))
        somma += r['num']
    d['pos_totale'] = None
    if chiusura and d['totale']:
        d['pos_totale'] = len(toks)                   # posizione della parola per "totale"
        toks.append(parola('C', TOTALE_SEGNAPOSTO)); toks.append(str(somma))
        if d['mancante'] is not None:
            toks.append(parola('C', MANCANTE_SEGNAPOSTO)); toks.append(str(d['mancante']))
    for k, x in d['coda']:
        toks.append(parola(k, x))
    if not chiusura:
        toks.append('[...]')
    return toks


# ============================================================================
# CONTROLLO SINTATTICO DEI FILE PUBBLICI
# ============================================================================
_SEGNO = '(?:' + '|'.join(sorted(SILLABARIO, key=len, reverse=True)) + r'|\[ \]|\*30[1-8])'
RE_PAROLA = re.compile('^' + _SEGNO + '(?:-' + _SEGNO + ')*$')
RE_SIGLA = re.compile(r'^S[1-5]-\d{3}$')


def token_riga(riga):
    return riga.replace('[ ]', '[_]').split(' ')


def controlla_corpus_pubblico(testo):
    righe = testo.split('\n')
    assert righe[-1] == ''
    for riga in righe[:-1]:
        t = [x.replace('[_]', '[ ]') for x in token_riga(riga)]
        assert RE_SIGLA.match(t[0]), riga
        for i, x in enumerate(t[1:], 1):
            assert (RE_PAROLA.match(x) or x.isdigit() or x in LOGOGRAMMI or (x == '[...]' and i == len(t) - 1)), (x, riga)


def controlla_esame_pubblico(testo):
    """v3.1: l'esame contiene solo le due intestazioni fisse e righe "numero parola"."""
    righe = testo.split('\n')
    esigi(righe[-1] == '', 'esame senza a capo finale')
    righe = righe[:-1]
    esigi(len(righe) == 22, 'esame: righe %d' % len(righe))
    esigi(righe[0] == 'PAROLE DA GLOSSARE', 'esame: intestazione 1')
    esigi(righe[11] == 'PAROLE DA CLASSIFICARE (persona, luogo, parola comune)', 'esame: intestazione 2')
    for i, r in enumerate(righe[1:11], 1):
        n, w = r.split(' ', 1)
        esigi(n == str(i) and RE_PAROLA.match(w) is not None, 'esame: ' + r)
    for i, r in enumerate(righe[12:22], 1):
        n, w = r.split(' ', 1)
        esigi(n == str(i) and RE_PAROLA.match(w) is not None, 'esame: ' + r)


def parole_intere(testo):
    """Conteggio delle forme intere (senza segni perduti) nel corpus pubblicato."""
    from collections import Counter
    c = Counter()
    for riga in testo.split('\n'):
        if not riga:
            continue
        for x in token_riga(riga)[1:]:
            if '[_]' in x or x == '[...]' or x.isdigit() or x in LOGOGRAMMI:
                continue
            c[x] += 1
    return c


LEGGIMI = """LEGGIMI

Contenuto: per ogni pacchetto Pnnn (P001, P002, ...) due file.
  Pnnn_corpus.txt  una riga per documento: sigla del documento (sito e numero, per esempio S1-001),
                 poi le parole, i numeri e i logogrammi nell'ordine in cui sono scritti.
  Pnnn_esame.txt dieci parole da glossare e dieci parole da classificare (nome di persona,
                 nome di luogo o parola comune).
I pacchetti sono indipendenti tra loro.

Scrittura. Le parole sono scritte con i segni sillabici separati da trattini. I segni sono
esattamente questi 60:
  a e i o u; da de di do du; ja je jo ju; ka ke ki ko ku; ma me mi mo mu; na ne ni no nu;
  pa pe pi po pu; qa qe qi qo; ra re ri ro ru; sa se si so su; ta te ti to tu; wa we wi wo; za ze zo.
I nomi dei segni sono convenzionali: il valore di un segno nei pacchetti può non essere quello del
suo nome. Esistono anche i segni *301-*308, senza valore noto.
Un segno perduto è scritto [ ] dentro la parola (per esempio pa-[ ]-te). Un documento che si
interrompe termina con [...].
Numeri: interi, in cifre arabe.
Logogrammi: GRA grano, VIN vino, OLE olio, FIC fichi, OVIS pecora, CAP capra, SUS maiale,
BOS bue, TELA tessuto, VAS vaso.
"""


INGLESE_COMUNE = set('''the and for are but not you all any can had her was one our out day get has him his how
man new now old see two way who boy did its let put say she too use that with have this will your from they know
want been good much some time very when come here just like long make many over such take than them well were
what word which their there would other about could these first water after where right think three years
language languages family families real artificial change changes sound sounds sign signs key keys word words
name names place places person people common meaning meanings english translation gloss glosses'''.split())


def controlla_leggimi(D):
    vietate = set()
    for p in D['parametri'].values():
        vietate |= {w.lower() for w in re.findall(r'[A-Za-z]+', p['Name'] + ' ' + p['Concepticon_Gloss']) if len(w) >= 3}
    for l in D['lingue'].values():
        vietate |= {w.lower() for w in re.findall(r'[A-Za-z]+', l['Name'] + ' ' + l['Family'] + ' ' + (l['Subfamily'] or '')) if len(w) >= 3}
    for c in CAMPI:
        vietate |= {w for w in c.split() if len(w) >= 3}
    vietate |= {'reale', 'artificiale', 'lingua', 'lingue', 'famiglia', 'scenario', 'cambi'}
    vietate |= INGLESE_COMUNE              # v3.2: anche parole inglesi comuni (difetto 9)
    # parole italiane comuni che coincidono con glosse inglesi a 3+ lettere vengono segnalate:
    parole = {w.lower() for w in re.findall(r'[A-Za-zàèéìòù]+', LEGGIMI) if len(w) >= 3}
    parole -= {x.lower() for x in LOGOGRAMMI}
    trovate = sorted(parole & vietate)
    assert not trovate, 'LEGGIMI contiene parole vietate: %s' % trovate


# ============================================================================
# UN PACCHETTO
# ============================================================================
def costruisci_pacchetto(k, seme, D, lingua_id, zero=False):
    sigla_p = 'P%03d' % k
    scenario = 'artificiale' if lingua_id is None else 'reale'
    rl = rng_da(seme, 'lingua')
    if scenario == 'reale':
        lessico, persone, luoghi = lingua_reale(rl, D, lingua_id)
        inventario = None
    else:
        lessico, persone, luoghi, inventario = lingua_artificiale(rl, D)
    from collections import Counter
    voci = []
    for x in lessico:
        x['classe'] = 'comune'; voci.append(x)
    for x in persone:
        x['classe'] = 'persona'; voci.append(x)
    for x in luoghi:
        x['classe'] = 'luogo'; voci.append(x)

    lex = {x['concetto']: x for x in lessico}
    totale, mancante = lex[CONCETTO_TOTALE], lex[CONCETTO_MANCANTE]
    ultimo_errore, riuscito = None, False
    # Giro 0: cambi, permutazione e formula dal seme. Se nessun corpus dà un esame valido
    # (troppi omografi), giro successivo: nuove estrazioni dallo stesso seme con etichetta
    # diversa. Il giro usato è nella chiave. Effetto dichiarato: i pacchetti con troppi
    # omografi sono rigenerati (selezione verso deformazioni meno distruttive).
    for giro in range(GIRI_MAX):
        et = (lambda b: b) if giro == 0 else (lambda b, g=giro: '%s#%d' % (b, g))
        cambi = estrai_cambi(rng_da(seme, et('cambi')))
        rp = rng_da(seme, et('permutazione'))
        q = rp.uniform(0.0, QUOTA_SCAMBI_MAX)
        n_sc = int(round(q * len(SILLABARIO)))
        n_sc_sorteggiato = n_sc
        if n_sc == 1:                 # minimo 2 (una permutazione di un segno solo non esiste)
            n_sc = 2
        if zero:                      # (b) solo sviluppo: controllo di funzionamento
            cambi, q, n_sc, n_sc_sorteggiato = [], 0.0, 0, 0
        scelti = rp.sample(SILLABARIO, n_sc) if n_sc else []
        perm = {s: s for s in SILLABARIO}
        for i, s in enumerate(scelti):
            perm[s] = scelti[(i + 1) % len(scelti)]      # un ciclo: ogni segno scelto cambia
        assert sorted(perm.values()) == sorted(SILLABARIO)        # permutazione vera
        assert sum(perm[s] != s for s in SILLABARIO) == n_sc <= int(QUOTA_SCAMBI_MAX * 60)
        vuota = False
        for x in voci:
            x['dopo_cambi'] = applica_cambi(x['ridotta'], cambi)
            x['valori_veri'] = scrivi(x['dopo_cambi'])
            x['scritta'] = '-'.join(perm[s] for s in x['valori_veri'])
            if not x['scritta']:
                vuota = True
                continue
            assert all(s in SILLABARIO for s in x['scritta'].split('-'))
        if vuota:                     # v3.1: voce senza vocali dopo i cambi -> giro successivo
            ultimo_errore = 'voce vuota dopo i cambi'
            continue
        assert all(x['scritta'] for x in voci)                                     # nessuna voce vuota
        # omografi: forma scritta uguale a quella di un'altra voce (lessico, persone, luoghi)
        cnt = Counter(x['scritta'] for x in voci)
        for x in voci:
            x['omografo'] = cnt[x['scritta']] > 1
        rf = rng_da(seme, et('formula'))
        tutte_comuni = [x for x in lessico if x['concetto'] not in (CONCETTO_TOTALE, CONCETTO_MANCANTE)]
        formula = rf.sample(tutte_comuni, rf.randint(FORMULA_MIN, FORMULA_MAX))
        kin_pref = [x for x in lessico if x['concetto'] in ('204_son', '205_daughter')]
        kin = kin_pref or [x for x in lessico if x['campo'] == 'parentela']
        for tentativo in range(TENTATIVI_CORPUS):
            Lp = {'totale': totale, 'mancante': mancante,
                  'merci': [x for x in lessico if x['campo'] in CAMPI_MERCE],
                  'ruoli': [x for x in lessico if x['campo'] == 'ruoli e mestieri'],
                  'parenti': kin[:1], 'persone': list(persone), 'luoghi': list(luoghi), 'formula': formula}
            rc = rng_da(seme, et('corpus%d' % tentativo))
            docs, param_corpus = genera_corpus(rc, Lp)
            num, righe, danni = {}, [], []
            rd = rng_da(seme, et('danni%d' % tentativo))
            for d in docs:
                num[d['sito']] = num.get(d['sito'], 0) + 1
                sig = 'S%d-%03d' % (d['sito'], num[d['sito']])
                d['sigla'] = sig
                righe.append(' '.join(rendi_documento(d, sig, Lp, rd, danni)))
            testo_corpus = '\n'.join(righe) + '\n'
            n_parole = len(danni)
            n_persone = sum(1 for z in danni if z['classe'] == 'P')
            n_persi = sum(1 for z in danni if z['perso'] is not None)
            ok = (DOC_MIN <= len(docs) <= DOC_MAX and PAROLE_MIN <= n_parole <= PAROLE_MAX
                  and SITI_MIN <= len(num) <= SITI_MAX and 0.32 <= n_persone / n_parole <= 0.48
                  and 0.25 <= n_persi / n_parole <= 0.35
                  and any(d['tipo'] == 'votivo' for d in docs))
            if not ok:
                ultimo_errore = 'corpus fuori dagli intervalli'; continue
            freq = parole_intere(testo_corpus)

            def ammessa(x):
                return not x['omografo'] and freq[x['scritta']] >= 2
            rg = rng_da(seme, et('esame%d' % tentativo))
            cand_g = [x for x in lessico if ammessa(x)]
            if len(cand_g) < N_GLOSSE:
                ultimo_errore = 'meno di 10 lemmi ammessi per le glosse'; continue
            glosse = rg.sample(cand_g, N_GLOSSE)
            usate = {x['scritta'] for x in glosse}
            pool = {'persona': [x for x in persone if ammessa(x) and x['scritta'] not in usate],
                    'luogo': [x for x in luoghi if ammessa(x) and x['scritta'] not in usate],
                    'comune': [x for x in lessico if ammessa(x) and x['scritta'] not in usate]}
            classi = []
            for _ in range(N_CLASSI):
                disp = [c for c in ('persona', 'luogo', 'comune') if pool[c]]
                if not disp:
                    break
                c = rg.choice(disp)
                x = pool[c].pop(rg.randrange(len(pool[c])))
                classi.append(x)
                for cc in pool:
                    pool[cc] = [y for y in pool[cc] if y['scritta'] != x['scritta']]
            if len(classi) < N_CLASSI:
                ultimo_errore = 'meno di 10 voci ammesse per le classi'; continue
            riuscito = True
            break
        if riuscito:
            break
    if not riuscito:
        raise AssertionError('%s: nessun giro valido (%s)' % (sigla_p, ultimo_errore))

    # --- controlli del pacchetto (requisiti 1, 5, 6, 7) ---
    if scenario == 'reale':
        for x in lessico:
            r = x['riga_forms_csv']
            assert r is not None and r['Language_ID'] == lingua_id and r['Parameter_ID'] == x['concetto']
            assert nel_a_ridotta(r['Segments']) == x['ridotta'] and x['ridotta']
            assert D['forme'][(lingua_id, x['concetto'])][0]['ID'] == r['ID']
        for x in persone + luoghi:
            assert x['fonte'] != 'generato' and x['originale']
    assert len(lessico) == N_CONCETTI and len({x['concetto'] for x in lessico}) == N_CONCETTI
    assert all(x['concetto'] in CAMPO_DI and x['campo'] == CAMPO_DI[x['concetto']] for x in lessico)
    assert len(persone) == N_PERSONE and len(luoghi) == N_LUOGHI
    assert (zero and cambi == [] and n_sc == 0) or (N_CAMBI_MIN <= len(cambi) <= N_CAMBI_MAX and len({c['cambio'] for c in cambi}) == len(cambi))
    assert FORMULA_MIN <= len(formula) <= FORMULA_MAX
    for d in docs:
        if d['tipo'] == 'votivo':
            assert [x for _, x in d['coda']][:len(formula)] == formula      # formula fissa, in ordine
    controlla_corpus_pubblico(testo_corpus)
    # i totali tornano, verificato sul testo pubblicato: il numero dopo la parola per "totale"
    # è la somma dei numeri che la precedono nel documento
    n_tot = 0
    for riga, d in zip(testo_corpus.split('\n'), docs):
        t = token_riga(riga)
        if d['pos_totale'] is not None:
            i = d['pos_totale']
            assert int(t[i + 1]) == sum(int(x) for x in t[1:i] if x.isdigit())
            n_tot += 1
    assert n_tot >= 1
    esame_forme = [x['scritta'] for x in glosse] + [x['scritta'] for x in classi]
    assert len(set(esame_forme)) == len(esame_forme) == N_GLOSSE + N_CLASSI      # nessuna forma ripetuta
    for x in glosse + classi:
        assert x['scritta'] and not x['omografo'] and freq[x['scritta']] >= 2     # non vuote, non omografe, freq >= 2
        assert sum(1 for y in voci if y['scritta'] == x['scritta']) == 1
    # ogni parola del corpus viene da una voce del pacchetto (nessuna parola inventata)
    insieme = {x['scritta'] for x in voci if x['scritta']}
    for z in danni:
        assert z['scritta'] in insieme

    testo_esame = ('PAROLE DA GLOSSARE\n' + ''.join('%d %s\n' % (i + 1, x['scritta']) for i, x in enumerate(glosse))
                   + 'PAROLE DA CLASSIFICARE (persona, luogo, parola comune)\n'
                   + ''.join('%d %s\n' % (i + 1, x['scritta']) for i, x in enumerate(classi)))
    for riga in testo_esame.split('\n'):
        if riga and riga[0].isdigit():
            assert RE_PAROLA.match(riga.split(' ', 1)[1])

    def voce_chiave(x):
        out = {kk: x[kk] for kk in ('classe', 'ridotta', 'dopo_cambi', 'valori_veri', 'scritta', 'omografo')}
        for kk in ('concetto', 'campo', 'glossa_nel', 'concepticon', 'riga_forms_csv', 'originale', 'romanizzato',
                   'pulito', 'wikidata', 'id_dr5hn', 'stato', 'fonte'):
            if kk in x:
                out[kk] = x[kk]
        return out
    lingua = None
    if scenario == 'reale':
        r = D['lingue'][lingua_id]
        lingua = {'nel_id': lingua_id, 'nome': r['Name'], 'glottocode': r['Glottocode'], 'famiglia': r['Family'],
                  'sottofamiglia': r['Subfamily'], 'riga_languages_csv': dict(r)}
    chiave = {
        'pacchetto': sigla_p, 'scenario': scenario, 'lingua': lingua, 'zero_mutazioni': zero,
        'famiglia': lingua['famiglia'] if lingua else 'artificiale',
        'inventario_artificiale': inventario,
        'tabella_concetti': [[p, c] for p, c in TABELLA_CONCETTI],
        'concetti_sostitutivi': {'totale': CONCETTO_TOTALE, 'mancante': CONCETTO_MANCANTE},
        'lessico': [voce_chiave(x) for x in lessico],
        'persone': [voce_chiave(x) for x in persone],
        'luoghi': [voce_chiave(x) for x in luoghi],
        'cambi': cambi, 'sillabe_mancanti': SILLABE_MANCANTI,
        'grafia': 'consonanti finali omesse; s m n r davanti a occlusiva omesse, altrimenti vocale d\'eco; '
                  'h e occlusiva glottidale non scritte; l=r; sorde, sonore e aspirate confuse tranne d',
        'quota_scambi_estratta': q, 'segni_scambiati': n_sc,
        'segni_scambiati_sorteggiati': n_sc_sorteggiato,
        'permutazione': {s: perm[s] for s in SILLABARIO if perm[s] != s},
        'formula_votiva': [x['scritta'] for x in formula],
        'formula_concetti': [x['concetto'] for x in formula],
        'parola_figlio': kin[0]['scritta'] if kin else None,
        'corpus': dict(param_corpus, giro=giro, tentativo=tentativo, documenti=len(docs), parole=n_parole,
                       quota_persone=n_persone / n_parole, quota_segni_perduti=n_persi / n_parole,
                       siti=len(num), tipi={t: sum(1 for d in docs if d['tipo'] == t) for t in ('nomi', 'merci', 'votivo', 'etichetta')},
                       documenti_interrotti=sum(1 for d in docs if not righe_visibili(d)[1])),
        'segni_perduti': danni,
        'esame': {
            'glosse': [{'n': i + 1, 'scritta': x['scritta'], 'concetto': x['concetto'], 'glossa_nel': x['glossa_nel'],
                        'concepticon': x['concepticon'], 'campo': x['campo'], 'frequenza_intera': freq[x['scritta']],
                        'riga_forms_csv': x['riga_forms_csv']} for i, x in enumerate(glosse)],
            'classi': [{'n': i + 1, 'scritta': x['scritta'], 'classe': x['classe'], 'frequenza_intera': freq[x['scritta']],
                        'concetto': x.get('concetto'), 'originale': x.get('originale')} for i, x in enumerate(classi)],
        },
    }
    return testo_corpus, testo_esame, chiave


# ============================================================================
# SCELTA DELLA LINGUA (d): indipendente per pacchetto, dal seme del pacchetto
# ============================================================================
def scegli_lingua(D, seme):
    """artificiale con p = 1/4 (stessa etichetta 'scenario' della v2); altrimenti famiglia
    uniforme tra le famiglie delle lingue ammesse, poi lingua uniforme dentro la famiglia."""
    if rng_da(seme, 'scenario').random() < P_ARTIFICIALE:
        return None
    fam = sorted({D['lingue'][l]['Family'] for l in D['ammesse']})
    assert len(fam) == 9, fam
    f = rng_da(seme, 'famiglia').choice(fam)
    return rng_da(seme, 'lingua_in_famiglia').choice(sorted(l for l in D['ammesse'] if D['lingue'][l]['Family'] == f))


def insieme_lingue(D):
    fa = {}
    for l in D['ammesse']:
        fa.setdefault(D['lingue'][l]['Family'], []).append(l)
    return {f: sorted(v) for f, v in sorted(fa.items())}


# ============================================================================
# UN BLOCCO DI PACCHETTI
# ============================================================================
def zip_deterministico(file_pubblici):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        for nome in sorted(file_pubblici):
            zi = zipfile.ZipInfo(nome, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, file_pubblici[nome], compresslevel=9)
    return buf.getvalue()


def costruisci(D, numeri, semi, sha_generatore, zero=False):
    """numeri: numeri globali dei pacchetti (1 -> P001); semi: un seme per pacchetto."""
    assert len(numeri) == len(semi) and len(set(numeri)) == len(numeri)
    assert all(N_MIN <= k <= N_MAX for k in numeri)
    file_pubblici = {'LEGGIMI.txt': LEGGIMI.encode('utf-8')}
    chiavi = {}
    for k, seme in zip(numeri, semi):
        lid = scegli_lingua(D, seme)
        tc, te, ch = costruisci_pacchetto(k, seme, D, lid, zero=zero)
        file_pubblici['P%03d_corpus.txt' % k] = tc.encode('utf-8')
        file_pubblici['P%03d_esame.txt' % k] = te.encode('utf-8')
        chiavi['P%03d' % k] = ch
    controlla_leggimi(D)
    for nome, b in file_pubblici.items():
        if nome.endswith('_corpus.txt'):
            controlla_corpus_pubblico(b.decode('utf-8'))
        if nome.endswith('_esame.txt'):
            controlla_esame_pubblico(b.decode('utf-8'))
    zip_bytes = zip_deterministico(file_pubblici)
    sha_zip = sha(zip_bytes)
    comuni = {'sha256_zip': sha_zip, 'sha256_generatore': sha_generatore,
              'insieme_lingue': insieme_lingue(D), 'hash_file_sorgente': D['hash_file'],
              'hash_serbatoi_nomi': D['hash_serbatoi'], 'python': sys.version.split()[0],
              'p_artificiale': P_ARTIFICIALE}
    chiavi_b = {}
    seme_di = {'P%03d' % k: s for k, s in zip(numeri, semi)}      # v3.2: abbinamento per sigla
    esigi(sorted(seme_di) == sorted(chiavi), 'sigle e semi non corrispondono')
    for sig in sorted(chiavi):
        ch = dict(chiavi[sig], **comuni)
        ch['seme_pacchetto'] = seme_di[sig].hex()
        assert ch['sha256_zip'] == sha_zip and ch['sha256_generatore'] == sha_generatore
        chiavi_b[sig] = canonico(ch)
    return zip_bytes, chiavi_b, file_pubblici


def leggi_zip(zip_bytes):
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        return {n: z.read(n) for n in z.namelist()}


# ============================================================================
# REGISTRO E GIT (modalità prova con --repo)
# ============================================================================
def git(repo, *args):
    r = subprocess.run(['git', '-C', repo] + list(args), capture_output=True, text=True)
    esigi(r.returncode == 0, 'git %s: %s' % (' '.join(args), r.stderr[-500:]))
    return r.stdout


def commit_e_push(repo, percorsi, messaggio):
    git(repo, 'add', '--', *percorsi)
    git(repo, 'commit', '-q', '-m', messaggio)
    git(repo, '-c', 'push.negotiate=true', 'push', '-q', 'origin', 'HEAD:main')
    return git(repo, 'rev-parse', 'HEAD').strip()


def ora():
    import datetime
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


# ============================================================================
# MAIN
# ============================================================================
FILE_CONGELATI = ('generatore_v3.py', 'decifra.py', 'correggi.py')


def controlla_congelamento(qui):
    """v3.2: gli SHA-256 dei tre file stanno in congelamento.json (lo SHA-256 di questo file è
    pubblicato in sfida-scala.md e nel README). Restituisce gli hash e quello di congelamento.json."""
    p = os.path.join(qui, 'congelamento.json')
    esigi(os.path.exists(p), 'manca congelamento.json')
    b = open(p, 'rb').read()
    cong = json.loads(b)
    for nome in FILE_CONGELATI:
        h = sha(open(os.path.join(qui, nome), 'rb').read())
        esigi(cong.get(nome) == h, 'file non congelato o cambiato: %s %s' % (nome, h))
    return cong, sha(b)


def versioni_ambiente():
    import numpy, scipy, zlib
    return {'python': sys.version.split()[0], 'numpy': numpy.__version__, 'scipy': scipy.__version__,
            'zlib': zlib.ZLIB_RUNTIME_VERSION}


def blocco_completo(bdir):
    """v3.3: il tentativo ha consegne, impegni e tutte le chiavi coerenti con gli impegni?"""
    try:
        imp = json.load(open(os.path.join(bdir, 'impegni.json')))
        cb = open(os.path.join(bdir, 'consegne.json'), 'rb').read()
        if sha(cb) != imp['sha256_consegne']:
            return None
        for s_, h in imp['sha256_chiavi'].items():
            if sha(open(os.path.join(bdir, 'chiavi', s_ + '.json'), 'rb').read()) != h:
                return None
        return imp
    except (OSError, ValueError, KeyError):
        return None


def righe_registro(p_reg):
    return [r.rstrip('\n').split('\t') for r in open(p_reg)] if os.path.exists(p_reg) else []


def senza_esito(righe):
    """tentativi con "inizio" e nessun esito (completato, fallito, interrotto)."""
    es = {}
    for c in righe:
        if len(c) >= 6 and c[3].startswith('tentativo'):
            es.setdefault(c[3], []).append(c[5])
    return sorted((t for t, e in es.items() if 'inizio' in e and not {'completato', 'fallito', 'interrotto'} & set(e)),
                  key=lambda t: int(t.split()[1]))


def main():
    global CARTELLA_CACHE
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, required=True, help='numero totale di pacchetti della prova')
    ap.add_argument('--uscita', required=True)
    ap.add_argument('--cache', help='cartella dei file scaricati')
    ap.add_argument('--sviluppo', help='seme di sviluppo esadecimale (chiavi in chiaro)')
    ap.add_argument('--zero-mutazioni', action='store_true', help='solo sviluppo: niente cambi né scambi')
    ap.add_argument('--prova-vera', action='store_true', help='semi da os.urandom, decifra e corregge')
    ap.add_argument('--n-blocco', type=int, help='pacchetti in questo blocco (prova); default: tutti i restanti')
    ap.add_argument('--repo', help='clone del repository: registro, commit e push (prova)')
    ap.add_argument('--collaudo-prova', help='solo collaudo del percorso di prova: semi da questo seme, '
                    'repository di collaudo (mai quello vero)')
    a = ap.parse_args()
    if a.cache:
        CARTELLA_CACHE = a.cache
    assert N_MIN <= a.n <= N_MAX
    assert (bool(a.sviluppo) + bool(a.prova_vera) + bool(a.collaudo_prova)) == 1, \
        'scegliere --sviluppo, --prova-vera oppure --collaudo-prova'
    assert not (a.zero_mutazioni and not a.sviluppo), '--zero-mutazioni solo in sviluppo'
    qui = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.abspath(__file__), 'rb') as f:
        sha_gen = sha(f.read())
    D = carica_dati()

    if a.sviluppo:
        base = hashlib.sha256(b'sviluppo|' + bytes.fromhex(a.sviluppo)).digest()
        numeri = list(range(1, a.n + 1))
        semi = [hashlib.sha256(base + k.to_bytes(2, 'big')).digest() for k in numeri]
        zb, ch, fp = costruisci(D, numeri, semi, sha_gen, zero=a.zero_mutazioni)
        zb2, ch2, _ = costruisci(D, numeri, semi, sha_gen, zero=a.zero_mutazioni)
        assert zb == zb2 and ch == ch2, 'rigenerazione dagli stessi semi: byte diversi'
        cart = os.path.join(a.uscita, 'pacchetti')
        os.makedirs(cart, exist_ok=True)
        for n, b in fp.items():
            open(os.path.join(cart, n), 'wb').write(b)
        for sig, b in ch.items():                      # (b) chiavi in chiaro accanto ai pacchetti
            open(os.path.join(cart, sig + '_chiave.json'), 'wb').write(b)
        open(os.path.join(a.uscita, NOME_ZIP), 'wb').write(zb)
        print('sviluppo: %d pacchetti in %s; SHA-256 generatore %s; zip %s' % (len(numeri), cart, sha_gen, sha(zb)))
        return

    # ---------------- modalità prova (v3.2) ----------------
    esigi(a.repo is not None, 'la prova richiede --repo (registro durevole su GitHub)')
    modalita = 'collaudo' if a.collaudo_prova else 'prova'
    url = git(a.repo, 'remote', 'get-url', 'origin').strip()
    url_n = url.lower().replace('https://', '').replace('http://', '').replace('git@github.com:', 'github.com/')
    url_n = url_n.split('@')[-1] if '@' in url_n else url_n          # token nell'URL
    url_n = url_n[:-4] if url_n.endswith('.git') else url_n
    if a.collaudo_prova:
        esigi(url_n != REPO_UFFICIALE.lower() and 'linear-a-decipherment-simulator' not in url_n,
              'il collaudo non scrive nel repository vero')
    else:
        esigi(url_n == REPO_UFFICIALE.lower(), 'origin non è il repository ufficiale: ' + url_n)
        esigi(a.n == N_PROVA, 'N diverso da quello fissato nel protocollo (%d)' % N_PROVA)
    cong, sha_cong = controlla_congelamento(qui)                  # v3.2: anche il generatore stesso
    esigi(cong['generatore_v3.py'] == sha_gen, 'generatore diverso da congelamento.json')
    reg_dir = os.path.join(a.repo, 'sfida_scala', 'prova')
    os.makedirs(reg_dir, exist_ok=True)
    p_stato = os.path.join(reg_dir, 'stato.json')
    p_reg = os.path.join(reg_dir, 'registro_tentativi.tsv')
    # allineamento: righe del registro non inviate (push fallito l'ultima volta) si inviano ora
    git(a.repo, 'fetch', '-q', 'origin', 'main')
    sporchi = git(a.repo, 'status', '--porcelain', '--', os.path.relpath(reg_dir, a.repo)).strip()
    if sporchi:                # resti di un tentativo interrotto: si pubblicano così come sono,
        if os.path.exists(p_stato) and git(a.repo, 'ls-files', '--', p_stato).strip():
            git(a.repo, 'checkout', '--', p_stato)       # salvo lo stato: vale solo quello già inviato
        elif os.path.exists(p_stato):
            os.remove(p_stato)
        git(a.repo, 'add', '--', reg_dir)
        git(a.repo, 'commit', '-q', '-m', 'sfida_scala: file di un tentativo precedente non inviati:\n' + sporchi)
    head = git(a.repo, 'rev-parse', 'HEAD').strip(); orig = git(a.repo, 'rev-parse', 'origin/main').strip()
    if head != orig:
        esigi(subprocess.run(['git', '-C', a.repo, 'merge-base', '--is-ancestor', orig, head]).returncode == 0,
              'il clone non è allineato a origin/main: fare git pull prima')
        rel_prova = os.path.relpath(reg_dir, a.repo).replace(os.sep, '/') + '/'
        extra = [f for f in git(a.repo, 'diff', '--name-only', orig, head).split() if f]
        esigi(all(f.startswith(rel_prova) for f in extra),
              'il clone ha commit locali fuori da sfida_scala/prova: ' + ', '.join(extra[:5]))
        git(a.repo, '-c', 'push.negotiate=true', 'push', '-q', 'origin', 'HEAD:main')
    sys.path.insert(0, qui)
    import decifra, correggi, numpy, scipy
    righe = righe_registro(p_reg)
    stato = json.load(open(p_stato)) if os.path.exists(p_stato) else {'n': a.n, 'fatti': 0, 'blocchi': [], 'modalita': modalita}
    # v3.3: un tentativo con consegne inviate e chiavi complete conta (completato, ripreso);
    # gli altri tentativi senza esito diventano "interrotto"
    inizi = {c[3]: c for c in righe if len(c) >= 6 and c[5] == 'inizio'}
    compl = {c[3] for c in righe if len(c) >= 6 and c[5] == 'completato'}
    in_stato = {'tentativo %d' % b['tentativo'] for b in stato['blocchi']}
    ripresi, interrotti = [], []
    for tnt in sorted(inizi, key=lambda t: int(t.split()[1])):
        if tnt in in_stato:
            continue
        n_t = int(tnt.split()[1])
        bdir_t = os.path.join(reg_dir, 'tentativo_%02d' % n_t)
        imp_t = blocco_completo(bdir_t)
        es_t = {c[5] for c in righe if len(c) >= 6 and c[3] == tnt}
        if imp_t is not None and imp_t.get('modalita') == modalita:
            a_, z_ = [int(x[1:]) for x in inizi[tnt][4].split('-')]
            esigi(a_ == stato['fatti'] + 1, 'tentativo ripreso non contiguo: ' + tnt)
            stato['fatti'] += z_ - a_ + 1
            stato['blocchi'].append({'blocco': len(stato['blocchi']) + 1, 'tentativo': n_t, 'cartella': os.path.basename(bdir_t),
                                     'pacchetti': inizi[tnt][4], 'sha256_consegne': imp_t['sha256_consegne'],
                                     'sha256_zip': imp_t['sha256_zip']})
            if tnt not in compl:
                open(p_reg, 'a').write('\t'.join([ora()] + inizi[tnt][1:5] + ['completato', imp_t['sha256_consegne'],
                                                                             'ripreso all\'avvio successivo']) + '\n')
            ripresi.append(tnt)
        elif not {'completato', 'fallito', 'interrotto'} & es_t:
            open(p_reg, 'a').write('\t'.join([ora(), modalita, '-', tnt, '-', 'interrotto',
                                               'nessun esito registrato; chiuso all\'avvio successivo']) + '\n')
            interrotti.append(tnt)
    if ripresi or interrotti:
        if ripresi:
            open(p_stato, 'w').write(json.dumps(stato, indent=1, sort_keys=True))
        commit_e_push(a.repo, [p_reg] + ([p_stato] if ripresi else []),
                      'sfida_scala: tentativi ripresi %s, interrotti %s' % (ripresi, interrotti))
        righe = righe_registro(p_reg)
    if stato['n'] != a.n or stato['fatti'] >= stato['n'] or stato.get('modalita') != modalita:
        open(p_reg, 'a').write('\t'.join([ora(), modalita, 'rifiutato', 'n %d, fatti %d su %d, modalità dello stato %s'
                                           % (a.n, stato['fatti'], stato['n'], stato.get('modalita')), sha_gen]) + '\n')
        commit_e_push(a.repo, [p_reg], 'sfida_scala: tentativo rifiutato')
    esigi(stato.get('modalita') == modalita, 'modalità diversa da quella della prova già iniziata')
    esigi(stato['n'] == a.n, 'N diverso da quello della prova già iniziata')
    esigi(stato['fatti'] < stato['n'], 'prova già completa: non si riparte')
    esigi(a.n_blocco is None or 1 <= a.n_blocco <= a.n, '--n-blocco deve stare tra 1 e N')
    k0 = stato['fatti'] + 1
    nb = min(a.n_blocco or (a.n - stato['fatti']), a.n - stato['fatti'])
    esigi(nb >= 1, 'blocco vuoto')
    blocco = len(stato['blocchi']) + 1
    tentativo = sum(1 for c in righe if len(c) >= 6 and c[5] == 'inizio') + 1
    etichetta = [modalita, 'blocco %d' % blocco, 'tentativo %d' % tentativo, 'P%03d-P%03d' % (k0, k0 + nb - 1)]
    fase = 'inizio'
    cb = None
    try:
        open(p_reg, 'a').write('\t'.join([ora()] + etichetta + ['inizio', sha_gen, cong['decifra.py'],
                                                               cong['correggi.py'], sha_cong]) + '\n')
        commit_e_push(a.repo, [p_reg], 'sfida_scala: tentativo %d, blocco %d (P%03d-P%03d)' % (tentativo, blocco, k0, k0 + nb - 1))
        fase = 'generazione'
        numeri = list(range(k0, k0 + nb))
        if a.collaudo_prova:
            base = hashlib.sha256(b'collaudo|' + bytes.fromhex(a.collaudo_prova)).digest()
            semi = [hashlib.sha256(base + k.to_bytes(2, 'big')).digest() for k in numeri]
        else:
            semi = [os.urandom(32) for _ in numeri]
        zb, ch, _ = costruisci(D, numeri, semi, sha_gen)
        zb2, ch2, _ = costruisci(D, numeri, semi, sha_gen)
        esigi(zb == zb2 and ch == ch2, 'rigenerazione dagli stessi semi: byte diversi')
        del semi
        bdir = os.path.join(reg_dir, 'tentativo_%02d' % tentativo)
        esigi(not os.path.exists(bdir), 'cartella del tentativo già presente')
        os.makedirs(bdir)
        open(os.path.join(bdir, 'pubblico.zip'), 'wb').write(zb)
        fase = 'decifrazione'
        pub = leggi_zip(zb)                    # il decifratore vede solo i file pubblici
        stato_dec = decifra.prepara(CARTELLA_CACHE)
        consegne = {}
        for k in numeri:
            sig = 'P%03d' % k
            consegne[sig] = decifra.decifra(stato_dec, pub[sig + '_corpus.txt'].decode('utf-8'),
                                            pub[sig + '_esame.txt'].decode('utf-8'))
        cb = canonico(consegne)
        open(os.path.join(bdir, 'consegne.json'), 'wb').write(cb)
        impegni = {'modalita': modalita, 'sha256_generatore': sha_gen, 'sha256_decifra': cong['decifra.py'],
                   'sha256_correggi': cong['correggi.py'], 'sha256_congelamento': sha_cong,
                   'impronta_pannello': stato_dec['impronta_pannello'],
                   'sha256_zip': sha(zb), 'sha256_consegne': sha(cb),
                   'sha256_chiavi': {s_: sha(b) for s_, b in ch.items()},
                   'versioni': versioni_ambiente()}
        open(os.path.join(bdir, 'impegni.json'), 'w').write(json.dumps(impegni, indent=1, sort_keys=True))
        fase = 'commit delle consegne'
        commit_e_push(a.repo, [bdir], 'sfida_scala: consegne del tentativo %d, prima delle chiavi' % tentativo)
        fase = 'chiavi e stato'
        kdir = os.path.join(bdir, 'chiavi')
        os.makedirs(kdir)
        for sig, b in ch.items():
            open(os.path.join(kdir, sig + '.json'), 'wb').write(b)
        stato['fatti'] += nb
        stato['blocchi'].append({'blocco': blocco, 'tentativo': tentativo, 'cartella': os.path.basename(bdir),
                                 'pacchetti': 'P%03d-P%03d' % (k0, k0 + nb - 1),
                                 'sha256_consegne': sha(cb), 'sha256_zip': sha(zb)})
        open(p_stato, 'w').write(json.dumps(stato, indent=1, sort_keys=True))
        open(p_reg, 'a').write('\t'.join([ora()] + etichetta + ['completato', sha(cb)]) + '\n')
        commit_e_push(a.repo, [bdir, p_stato, p_reg], 'sfida_scala: chiavi del tentativo %d, blocco chiuso prima del punteggio' % tentativo)
        fase = 'punteggio'
        punti = {sig: correggi.punteggia(consegne[sig], json.loads(ch[sig].decode('utf-8'))) for sig in consegne}
        open(os.path.join(bdir, 'punteggi.json'), 'w').write(json.dumps(punti, indent=1, sort_keys=True, ensure_ascii=False))
        commit_e_push(a.repo, [bdir], 'sfida_scala: punteggi del tentativo %d' % tentativo)
    except BaseException as e:                 # il tentativo fallito resta nel registro
        open(p_reg, 'a').write('\t'.join([ora()] + etichetta + ['fallito', fase, type(e).__name__]) + '\n')
        try:
            commit_e_push(a.repo, [p_reg], 'sfida_scala: tentativo %d fallito (%s)' % (tentativo, fase))
        except BaseException as e2:            # v3.2: non taciuto; la riga si invia all'avvio successivo
            print('ATTENZIONE: riga "fallito" scritta ma non inviata (%s: %s); il prossimo avvio la invia'
                  % (type(e2).__name__, e2), file=sys.stderr)
        raise
    print('tentativo %d, blocco %d: P%03d-P%03d; consegne %s; fatti %d su %d'
          % (tentativo, blocco, k0, k0 + nb - 1, sha(cb), stato['fatti'], stato['n']))

if __name__ == '__main__':
    main()
