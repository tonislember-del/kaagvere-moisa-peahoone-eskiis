# -*- coding: utf-8 -*-
"""Kaagvere: lahendus 7C. Üks korrus vähem (torniosa 2 k, tiib 1 k, mõlemal katusekorrus), tiiva langev hari algab torniosa harjast, terrassid katuse sees."""
import json, os, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import concepts as C
    import round4 as R4
from concepts import Vol, Variant, n, SOCLE, FH, XMAX, XMIN, HTOP, KT, tbl
R = R4.R
SKIN = R4.SKIN
TD, PAR = 2.4, 1.0                      # katuseterrassi sügavus; rinnatise kõrgus
F1, F2 = SOCLE + FH, SOCLE + 2 * FH     # teise ja kolmanda tasandi põrand

ait = Vol('torniosa', 2, 13.6, 4, 17, 2, 35, ridge='y', knee=1.0, use='flats', units=5)
XC = (ait.x0 + ait.x1) / 2              # torniosa hari
WX0, WX1, WY0, WY1, PITCH, NB = 13.6, 39.2, 5.4, 15.0, 38, 4
E_EAST = F1 + 1.0                       # idaotsas 1 k + 1,0 m põlvsein
rise = (WY1 - WY0) / 2 * C.math.tan(C.math.radians(PITCH))
slope = (ait.r0 - (E_EAST + rise)) / (WX1 - XC)          # tiiva hari algab torniosa harjast (x = XC)
e_at = lambda x: E_EAST + slope * (WX1 - x)
wing = Vol('langev tiib', WX0, WX1, WY0, WY1, 1, PITCH, knee=e_at(WX0) - F1, e1=E_EAST, use='boxes', units=NB)
assert abs(wing.r0 + slope * (WX0 - XC) - ait.r0) < 1e-9
C.storey_text = lambda v: ('2 k → 1 k + katusekorrus, hari langeb' if v.e0 != v.e1 else '2 k + katusekorrus')

v = Variant('7C', 'Üks langev hari', 'Torniosa 2 korrust, tiib langeb 2 korruselt 1 peale; tiiva hari jookseb torniosa harjast välja ja terrassid on lõigatud katuse sisse', [ait, wing])
bw = (WX1 - WX0) / NB
# katuseterrassid: tiival jõepoolses katusepinnas üks sektsiooni kohta, torniosal läänepoolses katusepinnas
v.roof = []
for i in range(NB):
    xc = WX0 + (i + .5) * bw
    em = e_at(xc)
    off2 = (F2 + PAR - em) / wing.t                       # kui kaugel räästast on katus kolmanda tasandi rinnatise kõrgusel
    if 0 <= off2 and off2 + TD <= wing.W / 2 - 0.4:
        f, off, cut = F2, off2, False
    else:
        f, off, cut = F1, 0.0, em - F1 > 1.3              # teise tasandi terrass; räästas lõigatakse, kui rinnatis tuleks üle 1,3 m
    v.roof.append(dict(x0=xc - 2.0, x1=xc + 2.0, y0=WY1 - off - TD, y1=WY1 - off, side='N', f=f, cut=cut, par=min(em - f, 1.1) if f == F1 else PAR))
v.roof.append(dict(x0=ait.x0, x1=ait.x0 + TD, y0=8.0, y1=13.0, side='W', f=F2, cut=False, par=ait.e0 - F2))
v.logg = [R(5.3, 10.3, 14.8, 17, 'N', [1]), R(5.3, 10.3, 4, 6.2, 'S', [1]), R(37.2, 39.2, 8.2, 12.2, 'E', [1])]
v.balc = []
ar = lambda r: (r['x1'] - r['x0']) * (r['y1'] - r['y0'])
t_ait = sum(ar(r) for r in v.roof if r['side'] == 'W'); t_wing = sum(ar(r) for r in v.roof if r['side'] == 'N')
l_ait = sum(ar(g) for g in v.logg if g['x1'] <= ait.x1); l_wing = sum(ar(g) for g in v.logg) - l_ait
v.out_area = t_ait + t_wing + l_ait + l_wing
bta_a, bta_w = ait.bta() - t_ait - l_ait, wing.bta() - t_wing - l_wing
v.bta = bta_a + bta_w
v.n_ait, v.n_wing = C.K_FLAT * bta_a, C.K_BOX * bta_w
v.net = v.n_ait + v.n_wing
v.units = ait.units + NB
x2 = WX0 + (e_at(WX0) - (F1 + 2.5)) / slope              # kuhu maani on tiivas kaks täiskorrust (teise korruse sein vähemalt 2,5 m)
v.two_len = min(wing.L, x2 - WX0)
v.two_share = (ait.foot + v.two_len * wing.W) / v.foot * 100
assert v.foot <= 400.0 and v.ridge <= 14.0 and v.three == 0 and 0 <= v.x0 and v.x1 <= C.ZL and 0 <= v.y0 and v.y1 <= C.ZD
assert 45 <= v.n_ait / ait.units <= 90 and wing.r1 < 9.0
for r in v.roof:                                          # terrassi tagasein peab jääma harja alla ja andma uksekõrguse
    vol = ait if r['side'] == 'W' else wing
    if r['side'] == 'N':
        back = wing.e_at((r['x0'] + r['x1']) / 2) + (WY1 - r['y0']) * wing.t
        assert back - r['f'] >= 2.3 and r['y0'] > (WY0 + WY1) / 2, r
    else:
        assert ait.e0 + TD * ait.t - r['f'] >= 2.3
ncut = sum(1 for r in v.roof if r['cut'])
n3 = sum(1 for r in v.roof if r['side'] == 'N' and r['f'] == F2)


def elev(side):
    s = R4.elev(v, side)
    X = (lambda x: XMAX - x) if side == 'N' else (lambda x: x - XMIN)
    Y = lambda h: HTOP - h
    o = ['<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="%s" stroke="#1d2530" stroke-width="0.12"/>'
         % (X(XC), Y(ait.r0), X(WX0), Y(wing.r0), X(WX0), Y(ait.e0), C.ROOF)]      # tiiva katus torniosa idapoolse katusepinna kohal
    if side == 'N':
        for r in v.roof:
            if r['side'] != 'N':
                continue
            xm = (r['x0'] + r['x1']) / 2
            lo = r['f'] + r['par']; hi = wing.e_at(xm) + (WY1 - r['y0']) * wing.t
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#2a2420"/>' % (X(r['x1']), Y(hi), r['x1'] - r['x0'], hi - lo))
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#e8d9b8" fill-opacity=".45" stroke="#2a2420" stroke-width="0.08"/>' % (X(r['x1']), Y(lo), r['x1'] - r['x0'], min(r['par'], 1.0)))
    return s.replace('</svg>', '\n'.join(o) + '</svg>')


def plan():
    s = C.plan(v)
    X = lambda x: x - XMIN
    Y = lambda y: 27.0 - y
    o = ['<rect x="%.2f" y="%.2f" width="%.2f" height="2.2" fill="url(#h%s)" stroke="#2f5d50" stroke-width="0.08"/>' % (X(a.x0), Y(a.y0), a.x1 - a.x0, v.key) for a in v.vols]
    o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="%s" fill-opacity=".55" stroke="#fbfaf6" stroke-width="0.12"/>' % (X(XC), Y((WY0 + WY1) / 2), X(WX0), Y(WY0), X(WX0), Y(WY1), C.ROOF))
    o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#fbfaf6" stroke-width="0.3"/>' % (X(XC), Y((WY0 + WY1) / 2), X(WX0), Y((WY0 + WY1) / 2)))
    for r in v.roof:
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#2a2420" stroke="#e8d9b8" stroke-width="0.14"/>' % (X(r['x0']), Y(r['y1']), r['x1'] - r['x0'], r['y1'] - r['y0']))
    for g in v.logg:
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#d8c9a6" stroke="#1d2530" stroke-width="0.14" stroke-dasharray="0.4 0.3"/>' % (X(g['x0']), Y(g['y1']), g['x1'] - g['x0'], g['y1'] - g['y0']))
    s = s.replace('terrassid ja rõdud jõe poole', 'tumedad ristkülikud: katuse sisse lõigatud terrassid; katkendjoon: lodža; viirutus: maapealne terrass')
    for a, lab in ((ait, '5 korterit'), (wing, '4 läbi maja boksi')):
        dim = n(a.x1 - a.x0, 1) + ' × ' + n(a.y1 - a.y0, 1) + ' m'
        for old in ('>%d korterit<' % a.units if a.use == 'flats' else '>%d boksi<' % a.units, '>' + dim + '<'):
            assert old in s, old
            s = s.replace(old, '><', 1)
        for yy, t, size, fill, wt in ((-1.7, lab, 1.1, '#1d2530', '600'), (-3.1, dim, 1.0, '#5b6672', '400')):
            o.append('<text x="%.2f" y="%.2f" font-size="%s" text-anchor="middle" fill="%s" font-weight="%s" paint-order="stroke" stroke="#fbfaf6" stroke-width="0.45" stroke-linejoin="round">%s</text>' % (X((a.x0 + a.x1) / 2), Y(yy), size, fill, wt, t))
    return s.replace('</svg>', '\n'.join(o) + '</svg>')


A = R4.vA
d_units, d_net = A.units - v.units, A.net - v.net
body = ('<div class="note"><b>Lähteülesanne sellele lehele.</b> Lahendus 7A, Teie kolme muudatusega: üks korrus vähem (torniosa 2 korrust, tiib 1 korrus, mõlemal katusekorrus); tiiva langev joon on torniosaga seotud; rõdude asemel on terrassid lõigatud viilkatuse sisse.</div>'
        '<div class="note" style="border-left-color:var(--bad);background:var(--bad-bg)"><b style="color:var(--bad)">Korruse äravõtmise hind.</b> '
        'Ühikuid jääb u %d (7A-s u %d) ja netopinda u %s m² (7A-s u %s m²). Vundament, katus ja liftiga trepikoda jäävad sama suureks, seega ühe ruutmeetri ehitushind pigem tõuseb kui langeb. '
        'Maja on lihtsam ehitada ainult selles mõttes, et torniosa on madalam; langev hari ja katuseterrassid teevad katuse keerulisemaks kui 7A-s.</div>'
        '<div class="note"><b>Kuidas langev joon on torniosaga seotud.</b> Torniosa hari jookseb risti jõega (viil jõe ja esiväljaku poole). Tiiva hari algab täpselt torniosa harja keskpunktist kõrgusel +%s m ja langeb ühe sirge joonena idaotsa +%s m peale. '
        'Torniosa idapoolsel katusepinnal tekib kaks neelu, nagu ristviiluga katusel. Tiiva lääneots on seetõttu kahekorruseline ja idaots ühekorruseline katusekorrusega; idaots jääb valitsejamajast (u 9 m) jälle madalamaks.</div>'
        % (v.units, A.units, n(v.net, 0), n(A.net, 0), n(ait.r0, 2), n(wing.r1, 2)))
rows = [
    ['Ehitisealune pind (rõdusid ei ole)', n(v.foot, 1) + ' m²'],
    ['Torniosa: 2 korrust ja katusekorrus', '%s × %s m' % (n(ait.x1 - ait.x0, 1), n(ait.y1 - ait.y0, 1))],
    ['Tiib: läänes 2 korrust, idas 1 korrus ja katusekorrus', '%s × %s m' % (n(wing.L, 1), n(wing.W, 1))],
    ['Kolmekorruseline osa', '0 %'],
    ['Kahekorruseline osa (torniosa ja tiiva läänepoolsed %s m)' % n(v.two_len, 1), n(v.two_share, 1) + ' %'],
    ['Hari: torniosa → tiiva algus → idaots', '+%s → +%s → +%s' % (n(ait.r0, 2), n(wing.r0, 2), n(wing.r1, 2))],
    ['Räästas: torniosa / tiib', '+%s / +%s → +%s' % (n(ait.e0, 2), n(wing.e0, 2), n(wing.e1, 2))],
    ['Harja langus', n(slope * 100, 1) + ' cm/m'],
    ['BTA (hinnang)', n(v.bta, 0) + ' m²'],
    ['Netopind (hinnang)', n(v.net, 0) + ' m²'],
    ['Ühikuid', 'u %d' % v.units],
    ['Torniosa korterid (2 + 2 + 1 katusekorrusel)', '5 × u %s m²' % n(v.n_ait / 5, 0)],
    ['Tiiva boksid (keskmine; läänepoolsed suuremad)', '4 × u %s m²' % n(v.n_wing / NB, 0)],
    ['Katuseterrassid: tiival 4 × %s m², torniosal %s m²' % (n(t_wing / NB, 1), n(t_ait, 1)), '%d tk, %s m²' % (len(v.roof), n(t_ait + t_wing, 1))],
    ['Lodžad', '%d tk, %s m²' % (len(v.logg), n(l_ait + l_wing, 1))],
]
pos = ['Üks joon torniosa harjast idaotsani: Teie joonise langev siluett on nüüd katuse enda kuju, mitte kahe eraldi mahu kõrvutus.',
       'Idaotsa hari on +%s m ehk valitsejamajast madalam; 7A-s oli see +10,40 m.' % n(wing.r1, 2),
       'Katuseterrassid ei suurenda ehitisealust pinda ja katus jääb väljast terve mahuna: fassaadi ees ei ole ühtegi konsooli. Sile kivipind tumedate lõigetega sobib mõttega „katus jookseb seinaks“.',
       'Katuseterrassil on varjatud asukoht (külgedelt katus, taga sein) ja vaade jõele üle räästa; põhjaküljel on see parem kui lodža, sest ülevalt on taevas lahti.',
       'Kõrgeim punkt on +%s m: ÜP 14 m piirini jääb %s m varu (7A-s 0,19 m).' % (n(ait.r0, 2), n(14 - ait.r0, 2)),
       'Maapealsed terrassid jäävad alles nii jõe kui esiväljaku poole.']
neg = ['Ühikuid on u %d, mitte %d, ja netopinda u %s m² vähem. 20 ühiku eesmärgist on see alla poole.' % (v.units, A.units, n(d_net, 0)),
       'Torniosa ei ole enam selgelt kõrgem: selle hari on tiiva algusest ainult %s m kõrgemal. Torni mõju tuleb jõepoolsest viilust, mitte kõrgusest.' % n(ait.r0 - wing.r0, 2),
       'Langev hari tähendab, et tiiva neli sektsiooni on kõik eri kõrgusega: eri sarikad, eri seinakõrgused, eri trepid. See on kallim kui 7A sirge räästas.',
       'Katuseterrass on lameda katuse tükk viilkatuse sees: hüdroisolatsioon, äravool läbi räästaseina, lumi ja jää jäävad lõike sisse. Viis sellist lõiget ja kaks neelu on katuse peamised lekkekohad.',
       'Terrassi tase ei klapi igal pool korrusega: %d läänepoolses sektsioonis on terrass kolmandal tasandil (pööningutoa ees, sügaval katuses), %d idapoolses sektsioonis tuleb räästas terrassi kohal 1,1 m rinnatiseni maha lõigata, muidu jääb rinnatis kuni 2 m kõrgeks.' % (n3, ncut),
       'Terrassi all on köetav ruum: terrassi põrand vajab täissoojustust ja 4 m² terrassi võtab katusekorruselt umbes 10 m² kasutatavat pinda.',
       'Peidetud renn langeval räästal: kogu tiiva jõepoolne vesi jookseb idaotsa ühte punkti. Sama jääoht mis varem.']
body += ('<section id="v7C"><h2>Lahendus 7C. %s</h2><p class="lead">%s</p>'
         '<h3>Vaade jõe poolt (tagaväljakult lõunasse; lääs paremal)</h3><div class="sheet">%s</div>'
         '<h3>Vaade esiväljakult (põhja poole; lääs vasakul)</h3><div class="sheet">%s</div>'
         '<h3>Katuseplaan hoonestusalal</h3><div class="sheet">%s</div>'
         '<div class="grid"><div class="card"><h3>Näitajad</h3>%s</div>'
         '<div class="card"><h3>Tugevused</h3><ul>%s</ul><h3>Nõrgad kohad</h3><ul>%s</ul></div></div></section>'
         % (v.name, v.motto, elev('N'), elev('S'), plan(), tbl(['Näitaja', 'Väärtus'], rows, (1,)),
            ''.join('<li>%s</li>' % x for x in pos), ''.join('<li>%s</li>' % x for x in neg)))
body += ('<section><h2>Mahumudel</h2><div class="bar"><div style="display:flex;gap:6px;flex-wrap:wrap"><button type="button" id="c-7C" aria-pressed="true">7C. %s</button></div>'
         '<div style="display:flex;gap:6px;flex-wrap:wrap"><button type="button" id="v-iso" aria-pressed="true">Ülevaade</button>'
         '<button type="button" id="v-north" aria-pressed="false">Jõe poolt</button><button type="button" id="v-south" aria-pressed="false">Esiväljakult</button></div></div>'
         '<div id="stage" style="position:relative;height:520px;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:var(--surface)">'
         '<div id="labels" style="position:absolute;inset:0;pointer-events:none"></div>'
         '<p id="fallback" style="position:absolute;inset:0;margin:auto;height:3em;text-align:center;color:var(--muted);display:none">3D-mudelit ei saanud laadida. Kõrgused on vaadetel ja tabelis.</p></div>'
         '<small>Hiirega saab pöörata ja suumida. Tumedad pinnad katusel on terrassilõiked. Hall maja kagus on valitsejamaja ' % v.name + KT + '.</small></section>')
head = ['', 'Ehitisealune', 'Korrused', 'Kõrgeim hari', 'Idaotsa hari', 'Ühikuid', 'Netopind', 'Välispind']
cmp_rows = [['7A. Lodžad mahu sees (eelmine leht)', n(A.foot, 1), '3 ja 2', '+' + n(A.ridge, 2), '+' + n(A.vols[1].r1, 2), 'u %d' % A.units, n(A.net, 0), n(A.out_area, 1)],
            ['<a href="#v7C">7C. %s</a>' % v.name, n(v.foot, 1), '2 ja 2 → 1', '+' + n(v.ridge, 2), '+' + n(wing.r1, 2), 'u %d' % v.units, n(v.net, 0), n(v.out_area, 1)]]
body += ('<section><h2>Võrdlus lahendusega 7A ja soovitus</h2>' + tbl(head, cmp_rows, (1, 2, 3, 4, 5, 6, 7)) +
         '<p><b>Vormina on 7C parem kui 7A, majandusena halvem.</b> Langev hari, mis kasvab torniosa harjast välja, on selgem ja omanäolisem kuju ning idaots on jälle valitsejamajast madalam. Hind on u %d ühikut ja u %s m² müüdavat pinda.</p>'
         '<p><b>Kui ühikute arv loeb, soovitan vahevarianti:</b> jätta torniosale kolm korrust (nagu 7A-s, hari +13,81 m) ja võtta korrus maha ainult tiivalt. Langev hari algab siis kõrgemalt ja langus on järsem, torniosa jääb selgelt kõrgemaks ning ühikuid on u %d. Seda ei ole siin joonistatud.</p>'
         '<p><b>Ehitatavuse kohta:</b> kõige rohkem lihtsustaks ehitust sirge räästas ja vähem katuselõikeid, mitte madalam torniosa. Kui eelarve on määrav, tasub katuseterrassid jätta ainult tiiva kahele idapoolsele sektsioonile ja torniosale ning anda läänepoolsetele sektsioonidele jõepoolne lodža.</p>'
         '<p>Pinnad ja ühikute arv on hinnang mahust: torniosas netopind 0,70 × BTA, tiivas 0,85 × BTA; katusekorruse pind on arvestatud alates 1,6 m vabast kõrgusest, terrassid ja lodžad on maha arvatud. Korruseplaan võib neid muuta.</p></section>'
         % (d_units, n(d_net, 0), 7 + NB))
body += ('<section><h2>Mis on kontrollimata</h2><ul>'
         '<li>Kehtiv ET versioon ja MKA 11.12.2026 kiri: 400 m² ja 14 m on Teie tekstist.</li>'
         '<li>Kas MKA aktsepteerib katuse sisse lõigatud terrasse mõisasüdames; ET p 5.3.3 nõuab viil- või kelpkatust, lõigete kohta ei ütle midagi. ' + KT + '</li>'
         '<li>Kas kaldu hari loetakse viilkatuseks ja „harja suunda järgivaks“ (sama küsimus oli variandil 4). ' + KT + '</li>'
         '<li>Terrasside täpne tase ja rinnatis igas sektsioonis: siin on need arvutatud räästa kõrgusest, lõiget ei ole joonistatud. ' + KT + '</li>'
         '<li>Hoonestusala ja valitsejamaja mõõdud on ET jooniselt, mitte DGN-ist; keldrimüürid torniosa all (ET p 5.1.5). ' + KT + '</li></ul></section>')

# ---- 3D: tiib joonistatakse torniosa harjani, et ristviil ja neelud tekiksid
wr = dict(x0=XC, x1=WX1, y0=WY0, y1=WY1, e0=e_at(XC), e1=E_EAST, r0=ait.r0 - 0.001, r1=wing.r1, dir='x', hip=False, st=0, nol=True)
ar3 = dict(x0=ait.x0, x1=ait.x1, y0=ait.y0, y1=ait.y1, e0=ait.e0, e1=ait.e1, r0=ait.r0, r1=ait.r1, dir='y', hip=False, st=ait.st)
quads = []
for r in v.roof:
    if r['side'] == 'N':
        h = lambda x, y: wing.e_at(x) + (WY1 - y) * wing.t + 0.06
    else:
        h = lambda x, y: ait.e0 + (x - ait.x0) * ait.t + 0.06
    quads.append([[x, y, h(x, y)] for x, y in ((r['x0'], r['y0']), (r['x1'], r['y0']), (r['x1'], r['y1']), (r['x0'], r['y1']))])
DATA = dict(zone=[C.ZL, C.ZD], vm=C.VM, socle=SOCLE, fh=FH, variants=[dict(key='7C', name=v.name, plinth=False, balc=[], logg=v.logg, quads=quads, vols=[ar3, wr])])
js = open(os.path.join(C.HERE, 'concepts3d.js'), encoding='utf-8').read()
js = js.replace("const state = { key: '3', view: 'iso' };", "const state = { key: '7C', view: 'iso' };\n"
                "  M.skin = new THREE.MeshLambertMaterial({ color: 0xa8553f, side: THREE.DoubleSide });\n"
                "  M.dark = new THREE.MeshLambertMaterial({ color: 0x2a2420, side: THREE.DoubleSide });")
js = js.replace("const res = volume(grp, o, [M.wall, M.roof]);", "const res = volume(grp, o, [M.skin, M.skin]);")
js = js.replace("const cx = 34, cy = 4, dist = 118 /", "const cx = 30, cy = 6, dist = 84 /")
js = js.replace("else { addLabel('+' + fmt(o.r0)", "else { if (!o.nol) addLabel('+' + fmt(o.r0)")
assert 'if (!o.nol)' in js
assert 'M.skin, M.skin' in js and 'dist = 84' in js
hook = "    const plain = 'background:transparent"
extra = """    (v.quads || []).forEach(function (q) { const p = q.map(function (c) { return P(c[0], c[1], c[2]); }); grp.add(mesh([p[0], p[1], p[2], p[0], p[2], p[3]], M.dark)); });
    (v.logg || []).forEach(function (g) { g.levels.forEach(function (k) {
      const fl = DATA.socle + k * DATA.fh, e = 0.07;
      const q = new THREE.Mesh(new THREE.BoxGeometry(g.x1 - g.x0 + (g.side === 'W' || g.side === 'E' ? 2 * e : -0.3), 2.5, g.y1 - g.y0 + (g.side === 'N' || g.side === 'S' ? 2 * e : -0.3)), M.dark);
      q.position.copy(P((g.x0 + g.x1) / 2, (g.y0 + g.y1) / 2, fl + 1.25)); grp.add(q);
    }); });
"""
assert hook in js
js = js.replace(hook, extra + hook)
tail = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
        '<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>'
        '<script>const DATA=' + json.dumps(DATA) + ';</script><script>' + js + '</script>')
title = 'Kaagvere peahoone: lahendus 7C, üks langev hari'
search = ('Kaagvere mõisa peahoone lahendus 7C: torniosa kaks korrust, tiib langeb kahelt korruselt ühele, tiiva hari algab torniosa harjast, terrassid on lõigatud viilkatuse sisse. '
          'Vaated, katuseplaan, näitajad, mahumudel ja võrdlus lahendusega 7A.')
html = ('<!DOCTYPE html>\n<html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title>\n<meta name="claude:search" content="%s">\n%s<style>%s\nh3{margin-top:6px}a{color:var(--accent)}</style></head>\n<body><main>'
        '<header><span class="eyebrow">Kaagvere mõis · Mõisaköögi tee 7 · variandi 7 arendus 14.12.2026</span><h1>%s</h1>'
        '<p class="lead">Üks korrus vähem, langev hari seotud torniosaga, terrassid viilkatuse sees.</p></header>%s</main>%s</body></html>'
        % (title, search, C.FONTS, C.CSS, title, body, tail))
open(os.path.join(C.HERE, 'out', '11-variant-7C.html'), 'w', encoding='utf-8').write(html)
print('foot %.1f ridge %.2f wing r0 %.2f r1 %.2f e0 %.2f e1 %.2f slope %.4f' % (v.foot, v.ridge, wing.r0, wing.r1, wing.e0, wing.e1, slope),
      'BTA %.0f net %.0f units %d ait %.1f wing %.1f' % (v.bta, v.net, v.units, v.n_ait / 5, v.n_wing / NB), 'two %.1f m %.1f%%' % (v.two_len, v.two_share),
      'terr', [(round(r['f'], 2), round(r['y1'] - r['y0'], 1), r['cut'], round(r['par'], 2)) for r in v.roof], 'out %.1f' % v.out_area, 'dU %d dN %.0f' % (d_units, d_net))
