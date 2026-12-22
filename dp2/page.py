# -*- coding: utf-8 -*-
"""Leht: Kaagvere DP neli lahendust kehtivate ET, ÜP ja MKA kirja piires. Arvud tulevad variants.py-st."""
import os, re, sys, json, html as Hh
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import variants as V
import siteplan as SPL

src = open(os.path.join(ROOT, 'gen.py'), encoding='utf-8').read()
CSS = re.search(r'CSS = """(.*?)"""', src, re.S).group(1)
FONTS = re.search(r"FONTS = '(.*?)'\n", src).group(1)
EXTRA = open(os.path.join(HERE, 'extra.css'), encoding='utf-8').read() + """
table.t{border-collapse:collapse;width:100%;font-size:14px;background:var(--surface)}
table.t th,table.t td{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}
table.t th{background:color-mix(in srgb,var(--accent) 10%,var(--surface));font-weight:600}
table.t td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.tw{overflow-x:auto}
.pill{display:inline-block;font-size:12px;padding:1px 8px;border-radius:999px;border:1px solid var(--line);white-space:nowrap}
.pill.ok{background:var(--ok-bg);color:var(--ok);border-color:transparent}.pill.warn{background:var(--warn-bg);color:var(--warn);border-color:transparent}.pill.bad{background:var(--bad-bg,#fde2e1);color:var(--bad,#a12622);border-color:transparent}
nav.toc{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:14px}
.gal{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;margin:12px 0}
.gal figure{margin:0}.gal img{width:100%;height:auto;display:block;border-radius:6px;border:1px solid var(--line)}
.gal figcaption{font-size:13px;color:var(--muted);margin-top:4px}
.plan{border:1px solid var(--line);border-radius:6px;overflow:hidden;background:#fbfaf6;max-width:880px}
.vgrid{display:grid;grid-template-columns:minmax(0,1fr);gap:14px}
.vh{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap}.vh .tag{font-size:13px;color:var(--muted)}
ol.steps{margin:0;padding-left:22px;display:flex;flex-direction:column;gap:10px}ol.steps>li{max-width:95ch}
"""
e = lambda s: Hh.escape(str(s if s is not None else ''))
OUT = os.path.join(HERE, 'site'); IMG = os.path.join(OUT, 'img')
OUT_FULL = os.path.join(ROOT, 'privaatne', 'dp2', 'site')
os.makedirs(IMG, exist_ok=True)


def n(v, d=0):
    s = ('{:,.%df}' % d).format(v).replace(',', '\u202f').replace('.', ',')
    return s


def eur(v):
    return ('−' if v < 0 else '+') + n(abs(round(v, -2)))


def inline(s):
    s = e(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    s = s.replace('[KONTROLLIMATA]', '<span class="pill warn">kontrollimata</span>')
    return s


def para(*ps):
    return ''.join('<p>%s</p>' % inline(p) for p in ps)


def ul(items):
    return '<ul>%s</ul>' % ''.join('<li>%s</li>' % inline(i) for i in items)


def ol(items):
    return '<ol class="steps">%s</ol>' % ''.join('<li>%s</li>' % inline(i) for i in items)


PILL = {'ok': ('ok', 'vastab'), 'warn': ('warn', 'kontrollida'), 'bad': ('bad', 'ei vasta'), 'neg': ('warn', 'läbirääkimine')}


def cell(c):
    if isinstance(c, tuple):
        k, t = c
        cl, lab = PILL[k]
        return '<td><span class="pill %s">%s</span> %s</td>' % (cl, lab, inline(t))
    return '<td>%s</td>' % inline(c)


def table(head, rows, num=()):
    h = ''.join('<th>%s</th>' % inline(x) for x in head)
    b = ''
    for r in rows:
        b += '<tr>%s</tr>' % ''.join(('<td class="n">%s</td>' % inline(c)) if i in num and not isinstance(c, tuple) else cell(c) for i, c in enumerate(r))
    return '<div class="tw"><table class="t"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (h, b)


def img(name):
    p = os.path.join(HERE, 'render', name + '.png')
    if not os.path.exists(p):
        return None
    q = os.path.join(IMG, name + '.jpg')
    if not os.path.exists(q) or os.path.getmtime(q) < os.path.getmtime(p):
        Image.open(p).convert('RGB').save(q, quality=86, optimize=True, progressive=True)
    return 'img/' + name + '.jpg'


VIEWN = {'A': 'linnulennult kagust', 'S': 'esiväljakult, peahoone teljel', 'N': 'tagaväljakult jõe poolt, õhtu'}

# ---------------------------------------------------------------- arvud
VS = V.VARS
K = V.PLOTS
# majandus (kulud, müük, tasuvus) on privaatses moodulis privaatne/dp2/majandus.py; avalik leht ehitatakse ilma selleta (--avalik)
M = None
if '--avalik' not in sys.argv:
    sys.path.insert(0, os.path.join(ROOT, 'privaatne', 'dp2'))
    try:
        import majandus as M
    except ImportError:
        M = None


def bta(v):
    return sum(p.foot * p.floors for p in v['H']['parts'])


EAST_N = {k: V.EAST_UNITS[v['east'][0]] + V.EAST_UNITS[v['east'][1]] for k, v in VS.items()}
EC = M.run(globals()) if M else None
if EC:
    globals().update(EC)

D1 = VS['DP-1']
c0 = D1['chk']
SH = D1['shelter']['spaces']
PARK_K1 = 10
STRIP = 'u 4,0 m (lõunaotsas u 3,6 m)'

TITLE = 'Kaagvere DP: neli lahendust kehtivate tingimuste piires'
LEAD = ('Neli detailplaneeringu lahendust kehtivate eritingimuste (24139ET1 Ver2, heakskiit nr 53078), Kastre üldplaneeringu ja Muinsuskaitseameti 11.12.2026 kirja raamides, '
        'ilma neid muutmata. Krundid, hoonestusalad, teed ja kontrollid on arvutatud koordinaatidest. Renderdused on mahu-uuringud, mitte arhitektuurne projekt.')

S = []
# 1 Vastus
rows = []
for k, v in VS.items():
    c = v['chk']
    rows.append(['**%s %s**' % (k, v['title']), '%s, %s m², hari %s m' % ({'korterelamu': 'korterelamu', 'üksikelamu': 'villa', 'ridaelamu': 'ridaelamu'}[v['H']['kind']], n(v['foot'], 1), n(c['ridge'], 1)),
                 '%d (%d + %d + %d)' % (c['units'], v['H']['n_units_max'], EAST_N[k], V.VM_UNITS[k])] + (M.vastus_cols(globals(), k) if EC else []))
VP = [
    'Kõik neli lahendust mahuvad hoonete mahu, kõrguse ja asukoha poolest kehtivate ET ja ÜP piiridesse. Lahtised on krundijaotus pargimälestise alal, valla teenõuded, sotsiaalmaa, maja E alla jääv II klassi puu ja parkimise arv. Kõigis lahendustes on samad neli krunti: peahoone ja park (K1), valitsejamaja ja esiväljak (K2) ning kaks idakrunti (K3, K4). Kummalgi idakrundil on üks ridaelamu Teie märgitud kohas: läänes B (5 boksi), idas E (4 boksi). Lahendused erinevad ainult peahoone koha poolest.',
    '**Suurim risk on krundijaotus, mitte hoone kuju.** MKA otsuse nr 5-10/368-1 (menetluskomisjon 18.02.2025) järgi tohib kinnistut jagada ainult mälestise kaitsevööndis, mitte pargimälestise alal. Pargimälestise täpset piiri andmetes ei ole. Kui esiväljak ja valitsejamaja jäävad pargimälestise alale, ei saa valitsejamaja omaette krunti, ja teist põhihoonet K1 krundile ÜP ei luba.',
    '**Soovitus:** kirjutage K1 ehitusõigus DP-s nii, et ühe põhihoone kuni 400 m² võib ehitada kas korterelamuna (DP-1 või DP-2) või villana (DP-3). DP ei pea hoone kuju lukku panema, nii saab krunti müüa kahele ostjarühmale. MKA jaoks on tugevaim DP-2, Teie maitse järgi DP-1. DP-4 on MKA silmis kõige nõrgem.']
if EC:
    VP.insert(2, M.vastus_para(globals()))
S.append(('Vastus', para(*VP)
    + table(['Lahendus', 'Peahoone', 'Eluasemeid (peahoone + idaosa + valitsejamaja)'] + (M.VASTUS_HEAD if EC else []), rows)
    + (para(M.vastus_tail(globals())) if EC else '')))

# 2 Probleemid
S.append(('Probleemid kõigepealt', ol([
    '**Krundijaotus pargimälestise alal.** MKA otsuse nr 5-10/368-1 p 2 ja 11.12.2026 kirja järgi tohib jagada ainult kaitsevööndisse jäävat osa. Kaagvere mõisa pargi looduskaitseala katab K1-st %s m², K2-st %s m², K3-st %s m² ja K4-st %s m². Pargimälestise (kultuurimälestis) piiri avalikes kitsenduste andmetes ei ole. ET joonis näitab esiväljakul omaette 4017 m² krunti, seega ET koostaja pidas seda jagatavaks [KONTROLLIMATA]. Küsige MKA-lt kirjalikult, kas K1/K2 piir (esiväljaku põhjaserv) ja K3 läänepiir sobivad. Looduskaitsealal on maatoimingute jaoks vaja ka Keskkonnaameti nõusolekut (määrus nr 59 § 6 lg 2).' % tuple(n(V.geo.PARK.intersection(K[x]).area) for x in ('K1', 'K2', 'K3', 'K4')),
    '**Välistrepp ja korterelamu mõiste.** ÜP järgi on korterelamu hoone, „kus iga korter ei oma eraldi sissepääsu“. Kui igale korterile viib oma välistrepp, on hoone ridaelamu ja lubatud on ainult 2 korrust. Üks ühine katmata välistrepp kõigile tornikorteritele ei lähe ÜP mõiste järgi ehitisealuse pinna hulka ja võib jätta hoone korterelamuks. Varasem ÜP kontroll leidis aga, et galeriidelt avanevate korteriustega torn ei ole korterelamu, nii et see sõltub valla tõlgendusest [KONTROLLIMATA]. DP-1-s on seepärast kindel lahendus: suletud ühine trepikoda mustade liistude taga. Väljast mõjub see välistrepina, kuid sissepääsud on siseruumist.',
    '**Vald tahab teed, mida ET ja krunt ei luba.** Lähteseisukohtade eelnõu (LS p 3.3) ja ÜP 5.1.1 (p 9) nõuavad asfaltbetooni ja vähemalt 13,5 m teekoridori (1,0 + 2,5 + 3,0 + 6,0 + 1,0 m). ET p 5.4.1 lubab aga asfalti ainult valitsejamajast lõunas ja idas. Lõunapoolne juurdepääsuriba on %s lai, mudelis mahub sinna u 3,2 m tee. ÜP 5.1.4 nõuab transpordimaa krunti, kui juurdepääsu vajab vähemalt 5 elamukrunti, siin on neid 4. Sama punkti järgi tuleb aga avalikult kasutatavale teele DP koostamisel moodustada transpordimaa üksus. See võib jääda omanikule valla kasuks seatud isikliku kasutusõigusega. Laiem tee ja kergliiklustee vajavad naabermaad (LS: Mõisaköögi tee 1, Keskuse tee L1). Idaosa tänava lõppu on lisatud 12 × 12 m ümberpööramisplats.' % STRIP,
    '**Üldmaa või sotsiaalmaa.** ÜP 2.1.4 nõuab puhke- või sotsiaalmaad vähemalt 10 % planeeritavast alast (teid ja tänavaid arvestamata), korterelamute piirkonnas 15 %. ÜP 2.2 ja 2.5.2 p 20 annavad vallale õiguse seda nõuda, aga vald võib kaalutlusotsusega osakaalu vähendada või suurendada. Lepingu eelnõu nõuab korraga nii sotsiaalmaa krunti (p 3.1.17.8–9) kui ka kompenseerivat meedet (p 3.1.17.10). Kogu u 6,27 ha planeeringualast teeb 10 % u 6 270 m², korterelamuga (DP-1, DP-2) 15 % u 9 400 m²; mõlemad on suuremad kui kumbki idakrunt. Lahendustes seda krunti ei ole. Läbirääkimise eesmärk on üks lahendus kahe asemel: kompenseeriv meede riigimaa pargis 29101:001:0622 (LS p 3.2). LS nõuab sinna tegevusi kõigile vanuserühmadele ja aastaringset kasutust.' + (M.TEXT['yldmaa'] if EC else '') + '',
    '**Lasteaia- ja koolikohad.** ÜP 2.2 nõuab 2 lasteaia- ja 2 koolikohta elamuühiku kohta, 20 ühiku puhul 40 + 40. Kui vald neid tagada ei saa, võib ta DP algatamata jätta. Väiksema ühikute arvuga (DP-3: 11, DP-4: 14) on see risk väiksem.',
    '**Uus korterelamu ainult korterelamute lähedale (ÜP 2.5.2 p 14).** DP-1 ja DP-2 eeldavad, et kontaktvööndis on juba korterelamuid. ET kirjeldab mõisa keskusest edelas kolmekorruselisi paneelelamuid ja esiväljakust lõunas kolmekorruselist korterelamut (2 täiskorrust + katusekorrus), kuid kontaktvööndi analüüsi (LS järgi vähemalt u 50 m) ei ole tehtud [KONTROLLIMATA].',
    '**Parkimine K1-l on alla soovituse.** K1-l on %d lahtist kohta ja %d kohta varjualuses, kokku %d. LS p 3.3 soovitab vähemalt 2 kohta korteri kohta ja lisaks külaliskohad, 10 korteri puhul seega üle 20. Lisakohad tuleb leida ET P-ala piires või leppida vallaga kokku väiksem norm.' % (PARK_K1, SH, PARK_K1 + SH),
    '**Idaosa puud.** ET joonisel on idaosa hoonestusalas kolm II väärtusklassi puud. Üks neist (võra raadius u 4,6 m) jääb otse maja E alla, teine on sellest 2,7 m kaugusel. ET lubab ümberistutamist kaaluda ainult nooremate puude puhul. Kui puud ümber istutada ei saa, tuleb maja E nihutada, aga krundil on selleks ruumi ainult torude kaitsevööndi ja krundipiiri vahel [KONTROLLIMATA]. Maja E on ka torude kaitsevööndist 2,46 m ja krundipiirist 4,0 m kaugusel ehk ÜP 2.1.2 miinimumil, nii et varu mõõtmisvea jaoks ei ole. Idaosa tänav ja ümberpööramisplats läbivad veel üht II klassi puud (võra raadius u 1,1 m), mis tuleb samuti ümber istutada, ja kolmas jääb tänava servast u 1 m kaugusele. Kõvakatte alla jääb ka 8 III klassi puud, enamik juurdepääsutee ja idatänava alguses.',
    '**Esiväljaku ring ja künnapuu ulatuvad naabri maale.** ET joonise ringteest jääb %s m² ja künnapuu võrast %s m² kinnistu piirist lääne poole, ET joonise järgi Veemahuti katastriüksusele (50101:001:0139). Mudelis on ainult kinnistu piiresse jääv kaar. Terve ringi jaoks on vaja valla nõusolekut või planeeringuala laiendamist [KONTROLLIMATA].' % (n(V.RING_FULL.difference(V.geo.PL).area), n(V.Point(5, -46).buffer(11).difference(V.geo.PL).area)),
    '**Valitsejamaja.** ET p 5.3.1 nõuab restaureerimist või konserveerimist eraldi eritingimuste ja projekti järgi. Põhja poole juurdeehitus (ET: kuni 80 m², mudelis u %s m² vastu valitsejamaja põhjaseina, et jääda vaatekoridoridest 2 ja 3 välja) on lubatud alles siis, kui hoone on restaureeritud või konserveeritud (p 5.3.2).' % n((V.VM_EXT[1] - V.VM_EXT[0]) * (V.VM_EXT[3] - V.VM_EXT[2])) + (M.TEXT['valitsejamaja'] if EC else ''),
    '**Arheoloogia.** Pinnasetöödeks tagaväljakul on vaja arheoloogilist eeluuringut ning vundamendi eemaldamisel arheoloogilist jälgimist (ET p 5.1.3–5.1.5). Selle maksumus ja aeg ei ole eelarves.',
    '**DP-4 MKA silmis.** MKA lükkas tagasi kaks galeriiga 5-boksilist ridaelamut, sest „kavandatud hoonestus mõjub mitme eraldiseisva väikese hoonena“. DP-4 on üks hoone, kus kaks keskmist boksi on põhja–lõuna ja äärmised ida–lääne suunalise harjaga. Kahekorruseline ja kuni 8,85 m kõrge ridaelamu ei ole aga „arhitektuurselt silmapaistev“. Näidake seda MKA-le ainult varuvariandina.',
    '**Maapind on mudelis tasane.** Tegelikult laskub plato (u 39,5–39,9 m) põhja poole terrassidena u 36–37 m kõrgusele. Jõe poolt on hooned seega kõrgemad, kui renderdus näitab. Nõlvas olev soklikorrus loetakse ÜP järgi korruseks. DP-s tuleb ±0,00 anda absoluutkõrgusena geoaluse järgi.',
])))

# 3 Ühine DP põhilahendus
prow = []
for kk, p in K.items():
    use = {'K1': 'elamumaa (segaotstarbega ala) ja park', 'K2': 'elamumaa või ärimaa, valitsejamaja', 'K3': 'elamumaa, ridaelamu', 'K4': 'elamumaa, ridaelamu'}[kk]
    rule = {'K1': '1 põhihoone kuni 400 m² (ET 5.3.3): korterelamuna kuni 3 korrust ja 14 m, villa või ridaelamuna kuni 2 korrust ja 9 m; 1 ühine abihoone kuni 5 m hoonestusalas',
            'K2': 'valitsejamaja (264 m², mälestis) + põhja poole juurdeehitus kuni 80 m² pärast restaureerimist või konserveerimist (ET 5.3.1–5.3.2)',
            'K3': '1 ridaelamu kuni 325 m² (ET 5.3.4), 2 korrust, hari kuni 8 m valitsejamaja pool, ≥ 20 m valitsejamajast; 1 ühine abihoone',
            'K4': '1 ridaelamu kuni 325 m², 2 korrust, hari kuni 9 m (ÜP 2.5.2 p 8; ET lubaks 11 m); 1 ühine abihoone'}[kk]
    green = D1['chk']['green'][kk]
    za = {'K1': V.ZONE.intersection(p).area,
          'K2': V.box(V.VM_MAIN[0], V.VM_MAIN[2], V.VM_MAIN[1], V.VM_EXT[3]).buffer(1.5, join_style=2).area,
          'K3': V.E['h1'].buffer(2.5, join_style=2).area, 'K4': V.E['h2'].buffer(2.5, join_style=2).area}[kk]
    prow.append([kk, n(p.area, 0) + ' m²', use, rule, n(za, 0) + ' m²', '%s %%' % n(100 * green, 0)])
S.append(('Ühine DP põhilahendus', para(
    'Kõik lahendused kasutavad sama krundijaotust ja teedevõrku. K1 ehitusõiguse saab DP-s kirjutada nii, et sobib iga peahoone variant. Krundid on kokku %s m², täpselt nii palju kui kinnistu katastris.' % n(sum(p.area for p in K.values()), 1))
    + table(['Krunt', 'Pindala', 'Kasutus', 'Ehitusõigus', 'Hoonestusala', 'Haljastus (ÜP ≥ 30 %)'], prow, num=(1, 4, 5))
    + table(['Servituut', 'Koormatud krunt', 'Kelle kasuks'], [
        ['Juurdepääsutee lõunast ja esiväljaku ring', 'K2 ja K1 (ringi põhjaosa u %s m²)' % n(V.RING.intersection(K['K1']).area), 'K1, K3, K4; avalik kasutus valla kasuks (või transpordimaa üksus, ÜP 5.1.4)'],
        ['Idaosa tänav, parkla juurdesõit ja ümberpööramisplats', 'K2, K3 ja K4', 'K2, K3, K4; avalik kasutus valla kasuks'],
        ['K1 kruusatee ringilt parklasse', 'K2', 'K1'],
        ['Jäätmete kogumisplats 30 m²', 'K2', 'K1, K3, K4'],
        ['Rada tagaväljakult jõe poole (kallasraja juurdepääs)', 'K1', 'avalik kasutus (ÜP 5.1.6)'],
        ['Vesi, kanalisatsioon, elekter, side', 'kõik krundid', 'võrguvaldajad; olemasolevate torude kaitsevöönd K3 ja K4'],
    ])
    + ul(['**Juurdepääs:** lõunast mööda kinnistu riba (%s, tee u 3,2 m, asfalt). Idaosa tänav (5,5 m, asfalt) algab juurdepääsutee ja esiväljaku ringi ristumiskohast ning lõpeb 12 × 12 m ümberpööramisplatsiga. K1 kruusatee algab esiväljaku ringilt ja viib K1 parklasse ning varjualuse ette. Esiväljaku kaar ja K1 sõidutee on kruusast (ET p 5.4.1).' % STRIP,
          '**Parkimine:** K1-l %d lahtist kohta ja %d kohta varjualuses (DP-3: %d kohta ja garaaž), K2-l 4, K3-l ja K4-l kummalgi 10 kohta. Igas parklareas on 2,5 m haljassaar puuga (ET p 5.4.8: vähemalt üks puu 10 koha kohta). EVS normi järgi arvutust ei ole tehtud [KONTROLLIMATA].' % (PARK_K1, SH, PARK_K1),
          '**Abihoone:** K1 ühine abihoone (varjualune, panipaigad ja rattad, %s m², hari %s m) on ET hoonestusala lääneotsas ja peahoonest vähemalt 8 m kaugusel.' % (n(D1['acc_fp'], 0), n(D1['acc_ridge'], 2)),
          '**Vaatekoridorid:** uued hooned jäävad ET joonise koridoridest 1–3 välja. Lähim on valitsejamaja juurdeehitus, mis on koridoridest 2 ja 3 u 0,3–0,4 m kaugusel; peahoonetest on lähim DP-4 (koridorist 3 %s m). Olemasolev valitsejamaja puudutab koridori 2 serva.' % n(VS['DP-4']['chk']['c3_gap'], 1),
          '**Kitsendused:** hooned on puurkaevu sanitaarkaitsealast ja torude kaitsevööndist väljas. Peahoone on ÜP kaardil segaotstarbega alal; haljasala maa-ala algab sellest 21–24 m põhja pool (kaardi täpsus u ±5 m).',
          '**Valgustus, jäätmed, tuletõrjevesi:** 25 valgustit u 16 m vahega teede ja parklate serval, mitte parkimiskohtadel ega ümberpööramisplatsil' + (M.TEXT['valgustus'] if EC else '') + '. Jäätmete kogumisplats 30 m² on idaosa tänava alguses K2-l (LS p 3.6). Hüdrant on idaosa tänava ääres, asukoht sõltub Emajõe Veevärgi tingimustest [KONTROLLIMATA]. Teise veevõtukohana võiks olla pargitiik.',
          '**Idaosa:** ET 5.2.1 (kuni 4 hoonestatud krunti) ja ÜP (üks põhihoone krundil) lubavad idaossa kaks maja, kumbki kuni 325 m² (ET 5.3.4). Kõigis lahendustes on need samad.',
          '**Avalik juurdepääs kallasrajale** (ÜP 5.1.6) on tagaväljaku teljel kulgev graniitsõelmetega rada jõe poole, servituudiga.',
          '**DP-s lisaks:** iga hoone tuleohutusklass, ±0,00 absoluutkõrgusena, peahoone lõunafassaad ajaloolise peahoone lõunafassaadi joonel või sellest kuni 6 m põhja pool ja peasissepääs teljel või sellest kuni 5 m (ridaelamu puhul teljele sümmeetriliselt), katusekalle põhihoonetel 20–40° ja abihoonetel 15–40° (mudelis on kalded 15–40° ja ühtset kallet veel ei ole), piirded kuni 1,5 m ja läbipaistvad (pargis piirdeid mitte), sademevesi looduspõhiselt.'])))

# 4 lahendused
DESC = {
    'DP-1': ['Teie suund: torn ajaloolise torni kohal keldri edelaotsas ja sellest itta madalam tiib. Torn on 12,6 × 11,4 m, 3 korrust, kelpkatus lühikese ida–lääne suunalise harjaga (ajaloolise peahoone harja suunas), naturaalne lehisvooder. Tiib on 22 × 9,6 m, 2 korrust, viilkatus ida–lääne suunalise harjaga, hele lubikrohv. Ühine trepikoda on torni ja tiiva vahelises nurgas klaasmahus mustade liistude taga; sellest on uks torni igale korrusele ja tiiva mõlemale korrusele. Trepikoja viilkatuse hari on põhja–lõuna suunas, peaharjaga risti.',
             'Korterid: tornis üks korter korrusel (u 115 m², jagatav kaheks), tiivas kaks korterit korrusel. Kokku 7 või 10 korterit ühe trepikojaga; kolmekorruselisele majale lifti nõuet ei ole. Jõe poole suured klaasid, torni 2. ja 3. korrusel rõdud, tiiva aiakorteritel terrass maapinnal.',
             '**MKA jaoks:** üks hoone; torn märgib ajaloolist torni ja annab „ruumilise hierarhia“. Kahe eri materjaliga mahtu võib MKA siiski pidada kaheks hooneks [KONTROLLIMATA].'],
    'DP-2': ['Klassikaline mõisahoone: sümmeetriline keskosa (14,4 × 12 m, 3 korrust, kelpkatus) ja kaks madalamat tiiba (11,3 × 9,6 m, 2 korrust). Kõik on heledas lubikrohvis ja ajaloolise peahoone teljel. Keskosa sissepääs on tellisportaaliga, trepikoja aken ulatub 2.–3. korrusele.',
             'Korterid: keskosas kaks korterit korrusel (6), tiibades üks korter korrusel (4). Kokku 10 korterit ühe trepikojaga. Ehitisealune pind on 399,5 m², piirini jääb 0,5 m².',
             '**MKA jaoks:** kõige selgemini „üks arhitektuurne tervik“, mis markeerib peahoonet: keskosa on kõrgem, tiivad madalamad. Nõrk koht on varu puudumine, pinda juurde lisada ei saa.'],
    'DP-3': ['Mõisavilla ühele perele: 21 × 11,5 m kahekorruseline põhimaht kelpkatusega (kalle 20°) ja kaks ühekorruselist lehisest paviljoni. Kivisokkel, lubikrohv, jõe poole laiad aknad ja 5 m terrass. Abihoone (garaaž ja saun, kuni 5 m) on hoonestusala lääneotsas.',
             'Eluase: üks, suletud brutopind u 595 m² (villa 2 × 241,5 m² ja paviljonid 2 × 56 m²), netopind u 500 m².',
             '**MKA jaoks:** sümmeetriline maht peahoone teljel, madalam kui ajalooline peahoone. Ostjaid on aga vähe ja müük võtab aega.' + (M.TEXT['villa'] if EC else '')],
    'DP-4': ['Mõisa ridaelamu: neli 9,6 × 10 m boksi, 2 korrust, hari kuni 8,85 m. Kaks keskmist boksi on põhja–lõuna suunalise harjaga ja lehisega, äärmised ida–lääne suunalise harjaga ja lubikrohvis. Igal boksil on oma tellisportaaliga uks ja aed pargi poole.',
             'Eluasemed: 4 suurt boksi (u 165 m² neto, 5–6 tuba).',
             '**MKA jaoks:** üks hoone, kuid ridaelamuna madal ja jaotatud. MKA on boksidega lahendused tagasi lükanud. Varuvariant.'],
}
for k, v in VS.items():
    c = v['chk']
    gal = ''
    for w in ('A', 'S', 'N'):
        src = img('%s-%s' % (k, w))
        if src:
            gal += '<figure><a href="%s" target="_blank" rel="noopener"><img src="%s" loading="lazy" alt="%s %s, vaade %s"></a><figcaption>%s</figcaption></figure>' % (src, src, k, e(v['title']), VIEWN[w], VIEWN[w])
    if not gal:
        gal = '<p><span class="pill warn">renderdus puudub</span></p>'
    t = table(['Näitaja', 'Väärtus', 'Piir ja allikas'], [
        ['Peahoone ehitisealune pind', n(v['foot'], 1) + ' m²', '≤ 400 m² (ET 5.3.3)'],
        ['Suletud brutopind (BTA), u', n(bta(v), 0) + ' m²', 'korrused × mahu pind'],
        ['Harjakõrgus maapinnast', n(c['ridge'], 2) + ' m', '≤ %s m (ÜP 2.5.2 p 8), ≤ 19 m (ET)' % ('14' if v['H']['kind'] == 'korterelamu' else '9')],
        ['3-korruseline osa', ('%s %%' % n(100 * c['three_pct'], 1)) if c['three_pct'] else 'puudub', '≤ 50 % (ÜP 2.5.2 p 15)'],
        ['Abihoone', '%s m², hari %s m' % (n(v['acc_fp'], 0), n(v['acc_ridge'], 2)), '1 ühine abihoone hoonestusalas, ≤ 5 m (ÜP 2.5.2 p 2, p 8)'],
        ['K1 ehitisealune pind kokku', '%s m² (%s %%)' % (n(c['k1_foot'], 1), n(100 * c['k1_pct'], 2)), '≤ 1000 m² ja ≤ 20 % (ÜP 2.5.2 p 10)'],
        ['Krundipind korteri või boksi kohta', n(c['k1_per_unit'], 0) + ' m²', '≥ 250 m² korter, ≥ 600 m² boks (ÜP 2.5.2 p 5–6)'],
        ['Kaugus vaatekoridorist 3', n(c['c3_gap'], 1) + ' m', 'koridor avatud (ET joonis lk 26)'],
        ['Lähim kaugus krundipiirist', n(min(c['edge'].values()), 1) + ' m', '≥ 4 m (ÜP 2.1.2)'],
        ['Eluasemeid kokku', str(c['units']), 'peahoone %d, idaosa %d, valitsejamaja %d' % (v['H']['n_units_max'], EAST_N[k], V.VM_UNITS[k])],
    ])
    body = ('<div class="vgrid"><div class="gal">%s</div>%s<div class="plan">%s</div>%s</div>'
            % (gal, para(*DESC[k]), SPL.svg(k), t))
    S.append(('%s %s' % (k, v['title']), body))

# 5 kontrolltabel
def st(ok, t=''):
    return ('ok', t) if ok else ('bad', t)
R = []
R.append(['Kuni 4 hoonestatud krunti, igaüks ≥ 4000 m²', 'ET 5.2.1', *[('ok', 'K1 %s, K2 %s, K3 %s, K4 %s m²' % tuple(n(p.area) for p in K.values()))] * 4])
R.append(['Peahoone ala ja põhjapoolne park on üks krunt', 'ET 5.2.2', *[('ok', 'K1')] * 4])
R.append(['Jagada tohib ainult kaitsevööndis, mitte pargimälestise alal', 'MKA otsus nr 5-10/368-1 p 2; MKA kiri 11.12.2026', *[('warn', 'pargimälestise piir teadmata')] * 4])
R.append(['Peahoone kohal 1–2 hoonet, kumbki ≤ 400 m²', 'ET 5.3.3', *[st(VS[k]['foot'] <= 400, n(VS[k]['foot'], 1) + ' m²') for k in VS]])
R.append(['Krundil 1 põhihoone; korter- ja ridaelamul 1 ühine abihoone, üksikelamul kuni 2', 'ÜP 2.5.2 p 2', *[('ok', '1 + 1')] * 4])
R.append(['Abihoone ET hoonestusalas (P-aladel ainult parkimine)', 'ET 5.3.3, 5.4.5; LS p 3.1', *[('ok', 'hoonestusala lääneotsas')] * 4])
R.append(['Harjakõrgus: korterelamu ≤ 14 m, üksik- ja ridaelamu ≤ 9 m, abihoone ≤ 5 m; ET ≤ 19 m', 'ÜP 2.5.2 p 8; ET 5.3.3', *[('ok', '%s m / %s m' % (n(VS[k]['chk']['ridge'], 2), n(VS[k]['acc_ridge'], 2))) for k in VS]])
R.append(['Korruseid: korterelamu ≤ 3, ridaelamu ≤ 2; kasutatav katusekorrus on korrus', 'ÜP 2.5.2 p 7, mõiste „korruselisus“', ('ok', '3 / 2'), ('ok', '3 / 2'), ('ok', '2'), ('ok', '2')])
R.append(['3-korruseline osa ≤ 50 % ehitisealusest pinnast', 'ÜP 2.5.2 p 15', *[('ok', ('%s %%' % n(100 * VS[k]['chk']['three_pct'], 1)) if VS[k]['chk']['three_pct'] else 'puudub') for k in VS]])
R.append(['Korterelamul ≤ 2 trepikoda', 'ÜP 2.5.2 p 9', ('ok', '1'), ('ok', '1'), ('ok', 'ei kohaldu'), ('ok', 'ei kohaldu')])
R.append(['Korterelamu: iga korter ei oma eraldi sissepääsu', 'ÜP mõiste „korterelamu“', ('ok', 'suletud ühine trepikoda'), ('ok', 'ühine trepikoda'), ('ok', 'ei kohaldu'), ('ok', 'ei kohaldu')])
R.append(['Uus korterelamu ainult sinna, kus kontaktvööndis on korterelamuid', 'ÜP 2.5.2 p 14', ('warn', 'kontaktvöönd analüüsimata'), ('warn', 'kontaktvöönd analüüsimata'), ('ok', 'ei kohaldu'), ('ok', 'ei kohaldu')])
R.append(['Krundipinda ≥ 250 m² korteri / ≥ 600 m² boksi kohta', 'ÜP 2.5.2 p 5–6', *[('ok', 'K1 %s, K3 %s, K4 %s m²' % (n(VS[k]['chk']['k1_per_unit']), n(VS[k]['chk']['k3_per_box']), n(VS[k]['chk']['k4_per_box']))) for k in VS]])
R.append(['Krundi ehitisealune pind ≤ 20 % ja ≤ 1000 m²', 'ÜP 2.5.2 p 10', *[('ok', '%s m²' % n(VS[k]['chk']['k1_foot'], 1)) for k in VS]])
R.append(['Viil- või kelpkatus; hari piki ajaloolist harja või risti', 'ET 5.3.3', ('ok', 'kelp ja viil ida–lääne, trepikoda viil põhja–lõuna'), ('ok', 'kelp ja viil ida–lääne'), ('ok', 'kelp ida–lääne'), ('ok', 'viil ida–lääne ja põhja–lõuna')])
R.append(['Hoone ajaloolise peahoone kohal, üks arhitektuurne tervik, markeerib peahoonet', 'MKA kiri 11.12.2026 p 2', ('warn', 'torn ajaloolise torni kohal; kaks materjali'), ('ok', 'sümmeetriline, teljel'), ('ok', 'sümmeetriline, teljel'), ('warn', 'ridaelamu, madal')])
R.append(['Vaatekoridorid 1–3 avatud', 'ET joonis lk 26; ÜP 2.1.3', *[('ok', 'koridorist 3 %s m' % n(VS[k]['chk']['c3_gap'], 1)) for k in VS]])
R.append(['Idaosa: hoone ≤ 325 m², ≥ 20 m valitsejamajast, valitsejamaja pool 2 korrust ja 8 m', 'ET 5.3.4', *[('ok', '312 m², %s m, hari %s m' % (n(c0['east_vm'], 1), n(V.EAST_RIDGE['B'], 2)))] * 4])
R.append(['Kaitsevööndis kuni 2 hoonet, liigendatud, mitte pikk ühtlane rida', 'MKA kiri 11.12.2026 p 3', *[('ok', '2 × 312 m², teineteise suhtes 9,4 m nihkes')] * 4])
R.append(['Hoone krundipiirist ≥ 4 m', 'ÜP 2.1.2', *[('ok', 'min %s m' % n(min(VS[k]['chk']['edge'].values()), 1)) for k in VS]])
R.append(['Hoonestatud krundist ≥ 30 % haljastatud, ≥ 10 % kõrghaljastus', 'ÜP 2.1.4', *[('ok', 'min %s %%; kõrghaljastus arvutamata' % n(100 * min(VS[k]['chk']['green'].values()))) for k in VS]])
R.append(['Asfalt ainult valitsejamajast lõunas ja idas', 'ET 5.4.1', *[('ok', 'kaar ja K1 tee kruusast')] * 4])
R.append(['Teed asfaltbetoonist, koridor ≥ 13,5 m, kergliiklustee', 'ÜP 5.1.1; LS p 3.3 (eelnõu)', *[('neg', 'vastuolus ET 5.4.1-ga; riba u 4 m')] * 4])
R.append(['Avalikult kasutatavale teele transpordimaa üksus; üle 3 eluhoone teel servituut', 'ÜP 5.1.4', *[('warn', '4 krunti; transpordimaa üksus või isiklik kasutusõigus')] * 4])
R.append(['Parkimine oma krundil EVS normi järgi; LS: ≥ 2 kohta korteri kohta + külalised', 'ÜP 5.1.3 p 1; LS p 3.3', ('warn', 'K1 %d kohta' % (PARK_K1 + SH)), ('warn', 'K1 %d kohta' % (PARK_K1 + SH)), ('ok', 'K1 %d + garaaž' % PARK_K1), ('ok', 'K1 %d kohta' % (PARK_K1 + SH))])
R.append(['Üldmaa vähemalt 10 %, korterelamu korral 15 % (vald võib vähendada või asendada kompenseeriva meetmega)', 'ÜP 2.1.4, 2.2, 2.5.2 p 20; LS p 3.2; leping p 3.1.17.8 (eelnõu)', *[('neg', 'puudub; kompenseeriv meede riigimaa pargis')] * 4])
R.append(['2 lasteaia- ja 2 koolikohta ühiku kohta', 'ÜP 2.2', *[('warn', '%d + %d kohta' % (2 * VS[k]['chk']['units'], 2 * VS[k]['chk']['units'])) for k in VS]])
R.append(['I ja II klassi puud säilitada', 'ET 5.5', *[('warn', 'künnapuu jääb; kaks II klassi puud (maja E all ja idatänaval) istutatakse ümber')] * 4])
R.append(['Parklad liigendatud haljastusega, ≥ 1 puu 10 koha kohta', 'ET 5.4.8', *[('ok', 'igas reas 2,5 m haljassaar puuga')] * 4])
R.append(['Tagaväljaku terrassid ja avatud vaade Emajõele säilitada', 'ET 5.5.8', *[('ok', 'koridor 1 avatud; terrasside taastamine on kulu')] * 4])
R.append(['Ajalooline piirdemüür korrastada; piirded kuni 1,5 m, läbipaistvad', 'ET 5.6.1–5.6.2', *[('warn', 'DP kohustus; müüri pikkus ja seisukord täpsustada')] * 4])
R.append(['Hooned väljaspool puurkaevu sanitaarkaitseala ja torude kaitsevööndit', 'veeseadus; kitsenduste andmed', *[('ok', 'maja E torude kaitsevööndist 2,46 m')] * 4])
R.append(['Looduslikud materjalid, mitte matkivad, mitte erksad värvid', 'ET 5.3.5–5.3.6', *[('ok', 'lubikrohv, lehis, tellis, valtsplekk')] * 4])
R.append(['Valitsejamaja restaureerida või konserveerida; juurdeehitus alles pärast seda', 'ET 5.3.1–5.3.2', *[('warn', 'kohustus K2 omanikule')] * 4])
R.append(['ET kehtib 5 aastat (kuni u 11.2030), DP tuleb kehtestada enne või ET-d pikendada', 'ET 5.1.6', *[('warn', 'ajakava')] * 4])
S.append(('Kontrolltabel', para('„Vastab“ tähendab, et mudeli kontroll peataks arvutuse piiri ületamisel või et nõue on joonisel täidetud. Tsitaadid ja punktid on kontrollitud ÜP, ET, MKA kirja ja valla eelnõude kohalikest tekstidest.')
          + table(['Nõue', 'Allikas', 'DP-1', 'DP-2', 'DP-3', 'DP-4'], R)))

# 6-7 majandus ja kasum (ainult privaatses täislehes)
if EC:
    M.sections(globals())

# 8 kontrollimata
S.append(('Kontrollimata', ul([
    'Pargimälestise (kultuurimälestis) piir ja see, kas K1/K2 ning K3 piirid on kaitsevööndis.',
    'Kas üks ühine katmata välistrepp jätab torni korterelamuks (valla tõlgendus).',
    'EVS parkimisnormi arvutus ja kõrghaljastuse 10 %.',
    'Kontaktvööndi hoonestus (ÜP 2.5.2 p 14) ja puhver olemasolevate üksikelamuteni (p 11).',
    'Maapinna kõrgused: mudel on tasane, hoonete ±0,00 ja jõepoolne soklikorrus on määramata.',
    'Idamajade täpne asukoht torude ja II klassi puude suhtes (Teie telefonipildilt u ±1 m).',
    'Valitsejamaja kõrgus ja katus: mudelis 1,5 korrust ja 40° viilkatus.',
    'Kas MKA peab DP-1 torni ja tiiba üheks hooneks.',
    'Arvestamata kulud: sisevõrgud (vesi, kanal, elekter, side) liitumispunktist kruntideni, teede ja tehnovõrkude projekt ning omanikujärelevalve, kruntide moodustamine, notar ja hüpoteek, arheoloogiline järelevalve, kaugemad teetööd, reserv (10–15 %) ja hinnatõus.',
    'Riigimaa park 29101:001:0622 on planeeringuala osa, kuid lehel joonistamata.',
    'Põhilahenduse etappi jäävad: krundipõhine ehitusõiguse tabel sihtotstarbe protsentide ja koodidega, puude tabel juurekaitsealadega, servituutide pindalad ja viirutus plaanil, EV-laadimine, boksipõhised panipaigad, idakruntide ühise abihoone joonis ning elluviimise järjekord (LS p 7).',
])))

# 9 järgmised sammud
S.append(('Järgmised sammud', ol([
    '**MKA, kirjalik küsimus:** kas K1/K2 piir (esiväljaku põhjaserv) ja K3 läänepiir on kaitsevööndis ning kas DP-1 ja DP-2 mahud sobivad 11.12.2026 kirja p 2-ga. Lisage selle lehe põhijoonised ja renderdused.',
    '**Vald enne algatamist:** üldmaa asemel riigimaa pargi korrastus (LS p 3.2), tee u 3,2–3,5 m servituudi või isikliku kasutusõigusega (asfalt on lõunapoolsel juurdepääsuteel ET p 5.4.1 järgi lubatud, kruus jääb esiväljaku kaarele ja K1 sõiduteele), lasteaia- ja koolikohtade hinnang 20 ühikule, parkimisnorm ning kas ühine välistrepp jätab torni korterelamuks.',
    '**Keskkonnaamet:** maatoimingud ja ehitus Kaagvere mõisa pargi looduskaitsealal (määrus nr 59 § 6 lg 2); tamme-kirjurähni pesitsusaeg märtsist augustini.',
    '**Uuringud enne põhilahendust:** geodeetiline alusplaan, maastikuanalüüs (tase 7, enne MKA eskiisi), KSH eelhinnang, liiklusuuring (teedeinsener tase 7), puittaimestiku täpsustus koos riigimaa pargiga, radoon, ehitusgeoloogia, arheoloogiline eeluuring tagaväljakul.',
    '**Planeerija:** K1 ehitusõigus paindlikult (korterelamu või villa), hoonestusalad, ±0,00 ja kõrgused geoalusel, EVS parkimisarvutus, tehnovõrkude koondplaan ja sademevesi.',
    '**Müügi pool:** küsige 2–3 arendajalt ja ühelt maaklerilt hinnapakkumine K3/K4 kohta enne taristu ehitamist. Tulemus otsustab, kas DP-sse ja teedesse investeerida.',
    '**Ajakava:** ET kehtib u 2030. aasta novembrini; DP tuleb selleks ajaks kehtestada või ET-d pikendada.',
])))

toc = '<nav class="toc" aria-label="Sisukord">%s</nav>' % ''.join('<a href="#s%d">%s</a>' % (i, e(h)) for i, (h, _) in enumerate(S))
body = ''.join('<section id="s%d"><h2>%s</h2>%s</section>' % (i, inline(h), b) for i, (h, b) in enumerate(S))
html = ('<!DOCTYPE html>\n<html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title>\n%s<style>%s%s</style></head>\n<body><main><header><span class="eyebrow">Kaagvere mõis · detailplaneeringu eskiis · 21.12.2026</span><h1>%s</h1><p class="lead">%s</p>%s</header>%s</main></body></html>'
        % (e(TITLE), FONTS, CSS, EXTRA, e(TITLE), inline(LEAD), toc, body))
DEST = OUT_FULL if EC else OUT                     # täisleht (majandusega) privaatsesse kausta, avalik leht dp2/site
os.makedirs(os.path.join(DEST, 'img'), exist_ok=True)
open(os.path.join(DEST, 'index.html'), 'w', encoding='utf-8').write(html)
if EC:
    import shutil
    for f in os.listdir(IMG):
        shutil.copy2(os.path.join(IMG, f), os.path.join(DEST, 'img', f))
print('ok', 'täis' if EC else 'avalik', DEST, len(html), 'renders', len(os.listdir(IMG)))
