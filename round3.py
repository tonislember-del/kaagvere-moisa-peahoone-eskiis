# -*- coding: utf-8 -*-
"""Kaagvere: variandid 3 ja 4 ning kaks uut (6 Viilurida, 7 Ait ja langev tiib). Pinnad koordinaatidest."""
import json, os, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import concepts as C
from concepts import Vol, Variant, n, SOCLE, FH, XMAX, XMIN, HTOP, KT, tbl

BRICK = '#c07a62'
_st = C.storey_text
def storey_text(v):
    if v.e0 != v.e1 and v.st == 2:
        return '2 k → 1 k + katusekorrus'
    if v.x1 - v.x0 < 8:
        return '%d k' % v.st
    return _st(v)
C.storey_text = storey_text
BW, BD = 6.0, 9.6            # viilurea ühe viilu laius ja maja sügavus
BAL_W, BAL_D = 4.4, 2.2      # rõdu
Y0 = 4.0
st6 = [3, 3, 3, 2, 2, 1]
un6 = [2, 3, 2, 1, 1, 1]
v6 = Variant('6', 'Viilurida', 'Kuus kitsast otsaviilu jõe poole, läänest itta 3, 3, 3, 2, 2 ja 1 korrust; igal viilul oma rõdu',
             [Vol('viil %d' % (i + 1), 2 + i * BW, 2 + (i + 1) * BW, Y0, Y0 + BD, st6[i], 45, ridge='y',
                  knee=(1.0 if st6[i] == 1 else 0.0), use=('flats' if st6[i] == 3 else 'boxes'), units=un6[i]) for i in range(6)])
v6.balc = []
for i, v in enumerate(v6.vols):
    xm = (v.x0 + v.x1) / 2
    lv = [1, 2] if v.st == 3 else ([1] if v.st == 2 else [])
    if lv:
        v6.balc.append(dict(x0=xm - BAL_W / 2, x1=xm + BAL_W / 2, y0=v.y1, y1=v.y1 + BAL_D, levels=lv))
v6.logg = []

v7 = Variant('7', 'Ait ja langev tiib', 'Torni kohal lai otsaviiluga maja jõe poole; selle küljes tiib, mille hari ja räästas langevad itta. Lodžad on mahu sees',
             [Vol('ait', 2, 13.6, 4, 17, 3, 35, ridge='y', use='flats', units=7),
              Vol('langev tiib', 13.6, 37.6, 5.4, 15, 2, 38, knee=1.0, e1=SOCLE + FH + 1.0, use='boxes', units=4)])
v7.balc = []
a, w = v7.vols
v7.logg = [dict(x0=5.3, x1=10.3, y=a.y1, d=2.2, levels=[1, 2]),
           dict(x0=14.8, x1=18.4, y=w.y1, d=2.0, levels=[1]),
           dict(x0=20.8, x1=24.4, y=w.y1, d=2.0, levels=[1])]
for g in v7.logg:                       # lodža peab mahtuma räästa alla
    vol = a if g['x0'] < a.x1 else w
    for k in g['levels']:
        assert SOCLE + k * FH + 2.5 <= min(vol.e_at(g['x0']), vol.e_at(g['x1'])) + 1e-9, g

for v in (v6, v7):
    v.brick = True
    v.balc_area = sum((b['x1'] - b['x0']) * (b['y1'] - b['y0']) for b in v.balc)             # projektsioon, üks kord
    v.out_area = sum((b['x1'] - b['x0']) * (b['y1'] - b['y0']) * len(b['levels']) for b in v.balc) \
        + sum((g['x1'] - g['x0']) * g['d'] * len(g['levels']) for g in v.logg)                # rõdu- ja lodžapind kokku
    v.logg_area = sum((g['x1'] - g['x0']) * g['d'] * len(g['levels']) for g in v.logg)
    v.house = v.foot
    v.foot = v.house + v.balc_area                # määrus nr 57 § 19 lg 5: rõdu ja lodža projektsioon loetakse sisse
    v.share = v.three / v.foot * 100
    v.bta -= v.logg_area
    v.net -= 0.85 * v.logg_area
    v.y1 = max([v.y1] + [b['y1'] for b in v.balc])
    assert v.foot <= 400.0 and v.share <= 50.0 and v.ridge <= 14.0 and v.y1 <= C.ZD, (v.key, v.foot, v.share)
for v in C.V:
    v.brick, v.balc, v.logg, v.balc_area, v.out_area, v.house = False, [], [], 0.0, 0.0, v.foot
V = [C.V[2], C.V[3], v6, v7]

C.TXT['6'] = dict(
    idee='Eeskuju on Riverview jõepoolne külg: viis kõrvuti kitsast tellisviilu, igaühe ees üksteise kohal tumeda piirdega rõdud (monteeritavad betoonplaadid puitlaudisega) ja viilu tipus üks kõrge aken. '
         'Kaagveres on viile kuus, igaüks 6,0 m lai ja 9,6 m sügav, 45° katusega. Kolm läänepoolset on kolmekorruselised (torni koht), kaks keskmist kahekorruselised, idapoolseim ühekorruseline põlvseinaga.',
    pos=['Iga ühik on läbi maja ja 6 m lai: elutuba ja sissepääs lõunas, rõdu või terrass jõe poole. Ühegi korteri ainus külg ei ole põhi.',
         'Kolmes kõrges viilus on seitse korterit ühe trepikoja ja liftiga (kaks korrusel, üks katuse all); kolm madalat viilu on oma uksega boksid.',
         'Viilud loevad jõe poolt selgelt langeva reana, nagu Teie joonisel, ja kitsas samm ei meenuta ei mõisa ega tavalist ridaelamut.',
         '6 m sille puitsarikatega on odav; kõik kuus viilu on sama laiuse ja sama katusekaldega.'],
    neg=['Viilude vahel on viis sisemist neelu. Iga neel on plekkrenn, kuhu koguneb lumi ja lehed; see on selle variandi peamine hooldus- ja lekkekoht. Riverview\'s on sama lahendus, kuid Gdański talv on pehmem.',
         'Rõdud loetakse ehitisealuse pinna sisse (määrus nr 57 § 19 lg 5). Viis rõdurida võtavad 48,4 m² ehk maja ise saab olla ainult 345,6 m².',
         'Rõdud on põhjaküljel ja suurema osa päevast varjus. Päikest saavad ainult lõunapoolsed maapealsed terrassid.',
         'Kuus viilu võib MKA silmis lugeda kuue majana. Ühe terviku peab tegema üks tellis, üks räästa- ja soklijoon ning ühesugused avad.'],
    mka='keskmine', kulu='keskmine')
C.TXT['7'] = dict(
    idee='Eeskuju on Krøyers Plads: tellisest maht, mille otsaviil on vee poole, räästas ja hari langevad ühes suunas ning katus ja sein on samast materjalist. '
         'Kaagveres seisab torni kohal 11,6 × 13 m kolmekorruseline otsaviiluga maja («ait»), viil jõe ja esiväljaku poole. Selle küljes on 24 m pikkune ja 9,6 m sügav tiib, mille räästas langeb +7,65 m pealt +4,55 m peale. '
         'See ühendab variandi 3 (kõrge maht ja rida) ja variandi 4 (langev hari).',
    pos=['Lodžad on lõigatud mahu sisse, nagu Krøyers Pladsil, nii et need ei suurenda ehitisealust pinda ja maja ise saab olla 381,2 m².',
         '11 ühikut, rohkem kui variantides 3 ja 6: aidas seitse korterit ühe trepikoja ja liftiga, tiivas neli läbi maja boksi.',
         'Ainult üks sisenurk ja mitte ühtegi neelu; langev räästas on ainult tiival, kus on kõige rohkem kaks korrust.',
         'Selge peamaht ja selgelt alluv tiib: loeb ühe majana, mitte reana.'],
    neg=['Langeva räästaga tiivas on iga boks eri kõrgusega: seinad, aknad ja trepid on erimõõdus (sama puudus mis variandil 4, kuid kahel korrusel kolme asemel).',
         'Aida viil on 11,6 m lai ja hari +13,81 m: ÜP 14 m piirini jääb 0,19 m. Paksem katus või kõrgem sokkel viib üle piiri.',
         'Sissepoole lõigatud lodža on põhjaküljel veel varjulisem kui konsoolrõdu ja võtab korterilt 7–11 m² sisepinda.',
         'Kahel idapoolsel boksil ei ole ülemise korruse lodžat, sest räästas on seal liiga madal; neil on ainult maapealne terrass.',
         'Krøyers Pladsil on katus ja sein samast tellisest. Kaagveres tähendaks see tellisplaati katusel, mis on kallim kui savikivi; ET lubab mõlemat, hinda ei ole küsitud ' + KT + '.'],
    mka='väike kuni keskmine', kulu='keskmine kuni kõrge')
C.TXT['3'] = dict(C.TXT['3'])
C.TXT['4'] = dict(C.TXT['4'])
C.TXT['4']['pos'] = C.TXT['4']['pos'] + ['Näide 1 (Krøyers Plads) on sama võtte ehitatud tõestus: langev räästas ja hari ühel tellismahul, mis läbis Kopenhaageni siselinnas pärast viit tagasilükatud projekti.']


def overlay_elev(var, svg, side):
    if not (var.balc or var.logg):
        return svg
    o = []
    X = (lambda x: XMAX - x) if side == 'N' else (lambda x: x - XMIN)
    Y = lambda h: HTOP - h
    if side == 'N':
        for g in var.logg:
            for k in g['levels']:
                fl = SOCLE + k * FH
                o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="2.5" fill="#2a2420"/>' % (X(g['x1']), Y(fl + 2.5), g['x1'] - g['x0']))
                o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="1.0" fill="none" stroke="#e8d9b8" stroke-width="0.1"/>' % (X(g['x1']), Y(fl + 1.0), g['x1'] - g['x0']))
        for b in var.balc:
            for k in b['levels']:
                fl = SOCLE + k * FH
                o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="0.22" fill="#2a2420"/>' % (X(b['x1']), Y(fl), b['x1'] - b['x0']))
                o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="1.05" fill="#2a2420" fill-opacity=".28" stroke="#2a2420" stroke-width="0.1"/>' % (X(b['x1']), Y(fl + 1.05), b['x1'] - b['x0']))
    return svg.replace('</svg>', '\n'.join(o) + '</svg>')


def overlay_plan(var, svg):
    if not (var.balc or var.logg):
        return svg
    X = lambda x: x - XMIN
    Y = lambda y: 27.0 - y
    o = []
    for b in var.balc:
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#d8c9a6" stroke="#1d2530" stroke-width="0.14"/>' % (X(b['x0']), Y(b['y1']), b['x1'] - b['x0'], b['y1'] - b['y0']))
    for g in var.logg:
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#d8c9a6" stroke="#1d2530" stroke-width="0.14" stroke-dasharray="0.4 0.3"/>' % (X(g['x0']), Y(g['y']), g['x1'] - g['x0'], g['d']))
    lab = 'rõdud 2. ja 3. korrusel (loetakse ehitisealuse pinna sisse)' if var.balc else 'lodžad mahu sees (katkendjoon), maapinnal terrassid'
    svg = svg.replace('terrassid ja rõdud jõe poole', lab)
    return svg.replace('</svg>', '\n'.join(o) + '</svg>')


def E(var, side):
    s = C.elev(var, side)
    if var.brick:
        s = s.replace('fill="%s"' % C.WALL, 'fill="%s"' % BRICK)
    return overlay_elev(var, s, side)


def units_text(var):
    if var.key == '4':
        return 'u %d' % var.units
    fl = sum(v.units for v in var.vols if v.use == 'flats')
    bx = sum(v.units for v in var.vols if v.use == 'boxes')
    return 'u %d (%d korterit, %d boksi)' % (var.units, fl, bx)


body = ('<div class="note"><b>Mis on uut.</b> Variandid 3 ja 4 on samad mis eelmisel lehel. Variandid 6 ja 7 on uued ja tulevad Teie valitud eeskujudest: 6 näitest 3 (Riverview, Gdańsk), 7 näitest 1 (Krøyers Plads, Kopenhaagen). '
        'Vaatasin enne joonistamist mõlema fotosid (cobe.dk, archeyes.com); pilte siia lehele ei ole pandud, lingid on eeskujude lehel.</div>'
        '<div class="note" style="border-left-color:var(--bad);background:var(--bad-bg)"><b style="color:var(--bad)">Rõdu sööb maja.</b> '
        'Määruse «Ehitise tehniliste andmete loetelu ja arvestamise alused» § 19 lg 5 järgi loetakse hoonealuse pinna sisse ka rõdu ja lodža projektsioon; terrassi ei loeta (lg 6 p 3). '
        '400 m² piiri juures tähendab iga ruutmeeter konsoolrõdu üht ruutmeetrit vähem maja. Seepärast on variandis 6 rõdud 4,4 × 2,2 m ja maja 345,6 m²; variandis 7 on lodžad mahu sees. '
        'Maapealsed terrassid on kõigis variantides tasuta. Varasem lahtine küsimus selle kohta on sellega vastatud.</div>'
        '<div class="note"><b>Mida eeskujudest sai võtta ja mida mitte.</b> Mõlemad on punasest tellisest, otsaviiluga vee poole, tumedate terasrõdudega. '
        'Kumbki ei lahenda põhjapoolset rõdu: Kaagveres on jõgi põhjas ja jõepoolne rõdu on varjus. Mõlemas uues variandis on seetõttu kõik ühikud läbi maja ja päike tuleb lõunast. '
        'Riverview valmis 2020 (apa.com.pl); eeskujude lehel puudus aasta.</div>')

for var in V:
    t = C.TXT[var.key]
    rows = [
        ['Ehitisealune pind', n(var.foot, 1) + ' m²' + ((' (maja %s + rõdud %s)' % (n(var.house, 1), n(var.balc_area, 1))) if var.balc_area else '')],
        ['Gabariit', n(var.x1 - var.x0, 1) + ' × ' + n(var.y1 - var.y0, 1) + ' m'],
        ['Kolmekorruseline osa', n(var.share, 1) + ' %'],
        ['Harja kõrgused läänest itta', C.ridges(var)],
        ['BTA (hinnang)', n(var.bta, 0) + ' m²'],
        ['Netopind (hinnang)', n(var.net, 0) + ' m²'],
        ['Ühikuid', units_text(var)],
        ['Keskmine ühik', 'u ' + n(var.net / var.units, 0) + ' m²'],
        ['Rõdu- ja lodžapind kokku', (n(var.out_area, 1) + ' m²') if var.out_area else 'ei ole joonistatud'],
        ['Väliskest / BTA', n(var.env / var.bta, 2)],
        ['Ehituskulu teiste suhtes', t['kulu']],
        ['MKA risk', t['mka']],
    ]
    body += ('<section id="v%s"><h2>Variant %s. %s%s</h2><p class="lead">%s</p><p>%s</p>'
             '<h3>Vaade jõe poolt (tagaväljakult lõunasse; lääs paremal)</h3><div class="sheet">%s</div>'
             '<h3>Vaade esiväljakult (põhja poole; lääs vasakul)</h3><div class="sheet">%s</div>'
             '<h3>Katuseplaan hoonestusalal</h3><div class="sheet">%s</div>'
             '<div class="grid"><div class="card"><h3>Näitajad</h3>%s</div>'
             '<div class="card"><h3>Tugevused</h3><ul>%s</ul><h3>Nõrgad kohad</h3><ul>%s</ul></div></div></section>'
             % (var.key, var.key, var.name, ' <small style="font-weight:400;color:var(--muted)">uus</small>' if var.brick else '', var.motto, t['idee'],
                E(var, 'N'), E(var, 'S'), overlay_plan(var, C.plan(var)),
                tbl(['Näitaja', 'Väärtus'], rows, (1,)),
                ''.join('<li>%s</li>' % x for x in t['pos']), ''.join('<li>%s</li>' % x for x in t['neg'])))

body += ('<section><h2>Mahumudel</h2><div class="bar"><div style="display:flex;gap:6px;flex-wrap:wrap">'
         + ''.join('<button type="button" id="c-%s" aria-pressed="%s">%s. %s</button>' % (v.key, 'true' if v.key == '6' else 'false', v.key, v.name) for v in V)
         + '</div><div style="display:flex;gap:6px;flex-wrap:wrap"><button type="button" id="v-iso" aria-pressed="true">Ülevaade</button>'
           '<button type="button" id="v-north" aria-pressed="false">Jõe poolt</button><button type="button" id="v-south" aria-pressed="false">Esiväljakult</button></div></div>'
           '<div id="stage" style="position:relative;height:520px;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:var(--surface)">'
           '<div id="labels" style="position:absolute;inset:0;pointer-events:none"></div>'
           '<p id="fallback" style="position:absolute;inset:0;margin:auto;height:3em;text-align:center;color:var(--muted);display:none">3D-mudelit ei saanud laadida. Kõrgused on vaadetel ja tabelis.</p></div>'
           '<small>Hiirega saab pöörata ja suumida. Katkendjoon on hoonestusala põhiosa (u 65 × 18 m), hall maja kagus on valitsejamaja ' + KT + '. Tumedad pinnad jõepoolsel küljel on rõdud ja lodžad.</small></section>')

head = ['', 'Ehitisealune', 'sh rõdud', '3 k osa', 'Kõrgeim hari', 'BTA', 'Ühikuid', 'Keskm. ühik', 'Rõdu/lodža', 'Kulu', 'MKA risk']
rows = [['<a href="#v%s">%s. %s</a>' % (v.key, v.key, v.name), n(v.foot, 1), n(v.balc_area, 1), n(v.share, 1) + ' %', '+' + n(v.ridge, 2), n(v.bta, 0), 'u %d' % v.units,
         'u ' + n(v.net / v.units, 0), n(v.out_area, 1) if v.out_area else '–', C.TXT[v.key]['kulu'], C.TXT[v.key]['mka']] for v in V]
body += ('<section><h2>Võrdlus ja soovitus</h2>' + tbl(head, rows, (1, 2, 3, 4, 5, 6, 7, 8)) +
         '<p><b>Soovitan edasi minna variandiga 7 ja hoida varianti 6 teisena.</b> Variant 7 annab 11 ühikut kindlamalt kui variant 4 oma hinnangulise 12-ga, ei kaota rõdude tõttu maja pinda, loeb ühe majana ja selles ei ole neelusid. '
         'Selle hind on langeva räästaga tiib, mis on kallim kui sirge, ja harja 0,19 m varu 14 m piirini. '
         'Variant 6 on jõe poolt kõige ilmekam ja kõige odavama katusega, kuid viis neelu on Eesti talves püsiv hoolduskoht ja rõdud võtavad majalt 48 m².</p>'
         '<p>Variandid 3 ja 4 jäävad kehtima, kuid neile ei ole rõdusid joonistatud. Kui variandile 3 lisada samasugused konsoolrõdud, tuleb maja 394 m² pealt umbes 350 m² peale lühendada; mahu sisse lõigatud lodžadega pind ei muutu. '
         'Variant 7 on sisuliselt variandi 3 ja 4 ühendus: kui see sobib, ei ole kolme eraldi edasi vaja arendada.</p>'
         '<p>Ühikute arv ja pinnad on hinnang mahust, mitte korruseplaanist. Variantides 3 ja 4 on arvestatud nagu eelmisel lehel; 6 ja 7 puhul on lodžade pind BTA-st maha võetud.</p></section>')

body += ('<section><h2>Lahtised küsimused</h2><ul>'
         '<li>Kehtiv ET versioon ja MKA 11.12.2026 kiri on endiselt üles laadimata; 400 m² ja 14 m piir on Teie tekstist.</li>'
         '<li>Keldrimüüride uuring (ET p 5.1.5): mõlemas uues variandis seisab kõrge osa lääneotsas vanimate müüride kohal. ' + KT + '</li>'
         '<li>Tellisfassaad kogu majal: mõlemad eeskujud on tellisest; hinda ei ole küsitud. ' + KT + '</li>'
         '<li>Lift, tuleohutus (üks trepikoda seitsmele korterile), insolatsioon ja parkimisnorm on kontrollimata. ' + KT + '</li>'
         '<li>Hoonestusala mõõdud ja torni täpne koht tuleb võtta DGN-failist. ' + KT + '</li></ul></section>')

DATA = dict(zone=[C.ZL, C.ZD], vm=C.VM, socle=SOCLE, fh=FH, variants=[
    dict(key=v.key, name=v.name, plinth=False, brick=v.brick,
         balc=[dict(b) for b in v.balc], logg=[dict(g) for g in v.logg],
         vols=[dict(x0=a.x0, x1=a.x1, y0=a.y0, y1=a.y1, e0=a.e0, e1=a.e1, r0=a.r0, r1=a.r1, dir=a.ridge, hip=a.hip, st=a.st) for a in v.vols]) for v in V])
js = open(os.path.join(C.HERE, 'concepts3d.js'), encoding='utf-8').read()
js = js.replace("const state = { key: '3', view: 'iso' };", "const state = { key: '6', view: 'iso' };\n"
                "  M.brick = new THREE.MeshLambertMaterial({ color: 0xb9705a, side: THREE.DoubleSide });\n"
                "  M.dark = new THREE.MeshLambertMaterial({ color: 0x2a2420, side: THREE.DoubleSide });\n"
                "  M.deck = new THREE.MeshLambertMaterial({ color: 0xd8c9a6 });")
assert 'M.brick' in js
js = js.replace("const res = volume(grp, o, [M.wall, M.roof]);", "const res = volume(grp, o, [v.brick ? M.brick : M.wall, M.roof]);")
hook = "    const plain = 'background:transparent"
extra = """    (v.balc || []).forEach(function (b) { b.levels.forEach(function (k) {
      const fl = DATA.socle + k * DATA.fh, w = b.x1 - b.x0, d = b.y1 - b.y0;
      const s = new THREE.Mesh(new THREE.BoxGeometry(w, 0.22, d), M.deck); s.position.copy(P((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2, fl - 0.11)); grp.add(s);
      const r = new THREE.Mesh(new THREE.BoxGeometry(w, 1.05, 0.06), M.dark); r.position.copy(P((b.x0 + b.x1) / 2, b.y1, fl + 0.52)); grp.add(r);
      [b.x0, b.x1].forEach(function (x) { const q = new THREE.Mesh(new THREE.BoxGeometry(0.06, 1.05, d), M.dark); q.position.copy(P(x, (b.y0 + b.y1) / 2, fl + 0.52)); grp.add(q); });
    }); });
    (v.logg || []).forEach(function (g) { g.levels.forEach(function (k) {
      const fl = DATA.socle + k * DATA.fh;
      const q = new THREE.Mesh(new THREE.BoxGeometry(g.x1 - g.x0, 2.5, 0.12), M.dark); q.position.copy(P((g.x0 + g.x1) / 2, g.y + 0.03, fl + 1.25)); grp.add(q);
    }); });
"""
assert hook in js
js = js.replace(hook, extra + hook)
tail = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
        '<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>'
        '<script>const DATA=' + json.dumps(DATA) + ';</script><script>' + js + '</script>')
title = 'Kaagvere peahoone: variandid 3, 4, 6 ja 7'
search = ('Kaagvere mõisa peahoone mahuvariandid pärast eeskujude valikut: senised 3 (Torn ja rida) ja 4 (Langev hari) ning uued 6 (Viilurida, Riverview eeskujul) ja 7 (Ait ja langev tiib, Krøyers Pladsi eeskujul), '
          'kõik kuni 400 m² ehitisealuse pinnaga, rõdude ja lodžadega jõe poole; vaated, katuseplaanid, näitajad, mahumudel ja soovitus.')
html = ('<!DOCTYPE html>\n<html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title>\n<meta name="claude:search" content="%s">\n%s<style>%s\nh3{margin-top:6px}a{color:var(--accent)}</style></head>\n<body><main>'
        '<header><span class="eyebrow">Kaagvere mõis · Mõisaköögi tee 7 · mahuvariandid 14.12.2026</span><h1>%s</h1>'
        '<p class="lead">Kaks uut varianti Teie valitud eeskujude põhjal, kahe senise kõrval. Ehitisealune pind kuni 400 m² koos rõdudega, hari kuni 14 m, torni koht läänes kõrgeim.</p></header>%s</main>%s</body></html>'
        % (title, search, C.FONTS, C.CSS, title, body, tail))
open(os.path.join(C.HERE, 'out', '9-variandid-3-4-6-7.html'), 'w', encoding='utf-8').write(html)
for v in V:
    print(v.key, v.name, 'foot %.1f (maja %.1f, rõdud %.1f)' % (v.foot, v.house, v.balc_area), 'share %.1f' % v.share, 'ridge %.2f' % v.ridge, C.ridges(v),
          'BTA %.0f net %.0f units %d avg %.0f out %.1f env/BTA %.2f' % (v.bta, v.net, v.units, v.net / v.units, v.out_area, v.env / v.bta),
          [('%s %.0f/%d' % (a.name, a.net(), a.units)) for a in v.vols])
