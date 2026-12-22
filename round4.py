# -*- coding: utf-8 -*-
"""Kaagvere: variandi 7 kaks arendust (7A lodžad mahu sees, 7B konsoolrõdud). 3 ja 2 korrust, katus ja sein samast materjalist."""
import json, os, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import concepts as C
from concepts import Vol, Variant, n, SOCLE, FH, XMAX, XMIN, HTOP, KT, tbl

SKIN = '#a8553f'
_st = C.storey_text
C.storey_text = lambda v: '2 k + katusekorrus, räästas langeb' if v.e0 != v.e1 else _st(v)
K_GROUND, K_UPPER = 0.80, 0.82      # tiiva alumine korter; ülemine kahetasandiline korter (oma trepp maast)


def R(x0, x1, y0, y1, side, levels):
    return dict(x0=x0, x1=x1, y0=y0, y1=y1, side=side, levels=levels)


def make(key, name, motto, ait, wing, nb, logg, balc):
    v = Variant(key, name, motto, [ait, wing])
    v.logg, v.balc, v.nb = logg, balc, nb
    ar = lambda r: (r['x1'] - r['x0']) * (r['y1'] - r['y0'])
    v.balc_area = sum(ar(b) for b in balc)
    v.logg_area = sum(ar(g) * len(g['levels']) for g in logg)
    v.out_area = v.logg_area + sum(ar(b) * len(b['levels']) for b in balc)
    v.house = v.foot
    v.foot = v.house + v.balc_area                       # määrus nr 57 § 19 lg 5
    v.share = v.three / v.foot * 100
    la = sum(ar(g) * len(g['levels']) for g in logg if g['x1'] <= ait.x1 + 1e-6)
    lw = v.logg_area - la
    bay = wing.foot / nb
    v.n_ait = K_FLAT_A = C.K_FLAT * ait.bta() - 0.85 * la
    v.n_ground = K_GROUND * bay
    v.n_upper = (K_UPPER * (wing.bta() - wing.foot) - 0.85 * lw) / nb
    v.bta = ait.bta() + wing.bta() - v.logg_area
    v.net = v.n_ait + nb * (v.n_ground + v.n_upper)
    v.units = ait.units + 2 * nb
    v.y0 = min([v.y0] + [b['y0'] for b in balc]); v.y1 = max([v.y1] + [b['y1'] for b in balc])
    v.x0 = min([v.x0] + [b['x0'] for b in balc]); v.x1 = max([v.x1] + [b['x1'] for b in balc])
    assert v.foot <= 400.0 and v.share <= 50.0 and v.ridge <= 14.0, (key, v.foot, v.share, v.ridge)
    assert 0 <= v.x0 and v.x1 <= C.ZL and 0 <= v.y0 and v.y1 <= C.ZD, (key, v.x0, v.x1, v.y0, v.y1)
    assert 45 <= v.n_ait / ait.units <= 90 and v.n_ground >= 40 and min(a.st for a in v.vols) == 2
    for g in logg:                                       # lodža peab mahtuma räästa alla
        vol = ait if g['x1'] <= ait.x1 + 1e-6 else wing
        for k in g['levels']:
            assert SOCLE + k * FH + 2.5 <= min(vol.e_at(g['x0']), vol.e_at(g['x1'])) + 1e-9, (key, g)
    return v


# ---- 7A: sirge räästas, kõik lodžad mahu sees
aA = Vol('ait', 2, 13.6, 4, 17, 3, 35, ridge='y', use='flats', units=7)
wA = Vol('tiib', 13.6, 39.2, 5.4, 15, 2, 38, use='boxes', units=4)
bw = 6.4
loggA = [R(5.3, 10.3, 14.8, 17, 'N', [1, 2]), R(5.3, 10.3, 4, 6.2, 'S', [1, 2]), R(2, 4, 8.3, 12.7, 'W', [1, 2]),
         R(37.2, 39.2, 8.2, 12.2, 'E', [1])]
for i in range(4):
    xc = 13.6 + (i + .5) * bw
    loggA += [R(xc - 1.9, xc + 1.9, 13, 15, 'N', [1]), R(xc - 1.6, xc + 1.6, 5.4, 7.0, 'S', [1])]
vA = make('7A', 'Lodžad mahu sees', 'Sirge räästaga tiib; kõik rõdud on lõigatud mahu sisse, maja kasutab kogu 400 m²',
          aA, wA, 4, loggA, [])

# ---- 7B: langeva räästaga tiib, konsoolrõdud igal küljel
aB = Vol('ait', 2, 13.6, 3.4, 15.4, 3, 35, ridge='y', use='flats', units=7)
wB = Vol('langev tiib', 13.6, 30.4, 4.6, 14.2, 2, 38, knee=1.6, e1=SOCLE + 2 * FH, use='boxes', units=3)
bwB = 5.6
balcB = [R(5.3, 10.3, 15.4, 17.6, 'N', [1, 2]), R(5.3, 10.3, 1.4, 3.4, 'S', [1, 2]), R(0.2, 2, 7.4, 11.4, 'W', [1, 2]),
         R(30.4, 32.2, 7.4, 11.4, 'E', [1])]
for i in range(3):
    xc = 13.6 + (i + .5) * bwB
    balcB += [R(xc - 2.0, xc + 2.0, 14.2, 16.2, 'N', [1]), R(xc - 1.8, xc + 1.8, 3.0, 4.6, 'S', [1])]
vB = make('7B', 'Konsoolrõdud igal küljel', 'Langeva räästaga tiib; rõdud ulatuvad mahust välja ja loetakse ehitisealuse pinna sisse, maja on väiksem',
          aB, wB, 3, [], balcB)
V = [vA, vB]

TXT = {
 '7A': dict(
    idee='Torni kohal seisab 11,6 × 13 m kolmekorruseline otsaviiluga ait, selle küljes 25,6 m pikkune ja 9,6 m sügav kahekorruseline tiib sirge räästa ja harjaga. '
         'Katus ja sein on samast savikivist või tellisplaadist, räästal ei ole üleulatust ja renn on peidetud, nii et katus murdub otse seinaks. '
         'Iga rõdu on mahu sisse lõigatud lodža: aidal jõe, esiväljaku ja lääne poole, tiival jõe ja esiväljaku poole ning idaotsas.',
    pos=['Lodžad ei suurenda ehitisealust pinda, seega saab maja olla 396,6 m² ja mahutab kõige rohkem.',
         'Sirge räästas: kõik tiiva neli sektsiooni on ühesugused, seinad ja aknad standardmõõdus. Odavam kui langev räästas.',
         'Tiivas on kaks korterit üksteise peal, mõlemal oma välisuks maapinnalt (ülemisel oma trepp): 8 ühikut ilma teise trepikojata. Koos aida 7 korteriga kokku 15.',
         'Sügavad tumedad lodžad siledas kivipinnas on sama võte mis Krøyers Pladsil ja Lutsu tänava näitel.',
         'Alumistel korteritel on maapealne terrass nii jõe kui esiväljaku poole; need ei lähe ehitisealuse pinna arvestusse.'],
    neg=['Lodžad võtavad korteritelt sisepinda: kokku 120,5 m². Aida korterid on seetõttu väikesed (keskmiselt u 47 m²). Tiiva ülemine korter kaotab kahe lodžaga 12,7 m².',
         'Lodža on külmasild igas suunas: põrand, lagi ja kolm seina on välispiire. Soojustus ja hüdroisolatsioon on kallimad kui konsoolrõdul.',
         'Põhjapoolne lodža on kõige pimedam rõdutüüp. Jõevaade on olemas, päikest ei ole.',
         'Tiiva hari on +10,40 m ja idaotsas ei lange: maja on seal valitsejamajast (u 9 m) kõrgem. Varasemates variantides jäi idaots madalamaks.',
         'Peidetud renn ja üleulatuseta räästas on Eesti kliimas riskikoht: jää ja leke jooksevad seina sisse, mitte räästalt maha. Nõuab soojenduskaablit ja hooldust.'],
    mka='keskmine', kulu='keskmine'),
 '7B': dict(
    idee='Sama ait, kuid tiib on lühem (16,8 m) ja selle räästas langeb läänest itta +8,25 m pealt +6,65 m peale, nagu Krøyers Pladsil. Kaks täiskorrust on kogu pikkuses. '
         'Rõdud on konsoolsed ja igal küljel: aidal jõe, esiväljaku ja lääne poole, tiival jõe ja esiväljaku poole ning idaotsas. Katus ja sein on samast materjalist nagu variandis 7A.',
    pos=['Rõdud on päris rõdud: avatud kolmest küljest, valgemad kui lodžad, ja korterid ei kaota sisepinda.',
         'Langev räästas ja hari annavad Teie joonise langeva joone ka ilma ühekorruselise osata; idaots on +10,40 m, lääneots +12,00 m.',
         'Lühem maja jätab hoonestusalast rohkem vabaks ja vaade valitsejamajast jõele on laiem.',
         'Sama korterite ladumine mis 7A-s: tiivas kaks korterit üksteise peal, oma ustega.'],
    neg=['Rõdud võtavad 76,7 m² ehitisealusest pinnast. Maja ise on 300,5 m² ehk 96 m² väiksem kui 7A; ühikuid on 13, mitte 15.',
         'Tiiva sektsioonid on 5,6 m laiad ja iga sektsioon on eri kõrgusega: erimõõdus seinad, aknad ja ülemised trepid.',
         'Aida korterid on väikesed: keskmiselt u 50 m² netopinda.',
         'Kümme konsoolrõdu samast kivist kattega mahul: iga konsool läbib kivikatte ja soojustuse, kümme läbiviiku on kümme lekke- ja külmasilla kohta.',
         'Peidetud renn langeval räästal: vesi jookseb piki renni idaotsa, kogu katuse vesi ühes punktis. Sama jääoht mis 7A-s.'],
    mka='keskmine', kulu='keskmine kuni kõrge'),
}


def elev(var, side):
    s = C.elev(var, side).replace('fill="%s"' % C.WALL, 'fill="%s"' % SKIN)
    X = (lambda x: XMAX - x) if side == 'N' else (lambda x: x - XMIN)
    Y = lambda h: HTOP - h
    o = []
    for g in var.logg:
        if g['side'] != side:
            continue
        xl = min(X(g['x0']), X(g['x1']))
        for k in g['levels']:
            fl = SOCLE + k * FH
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="2.5" fill="#2a2420"/>' % (xl, Y(fl + 2.5), g['x1'] - g['x0']))
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="1.0" fill="none" stroke="#e8d9b8" stroke-width="0.1"/>' % (xl, Y(fl + 1.0), g['x1'] - g['x0']))
    for b in var.balc:
        for k in b['levels']:
            fl = SOCLE + k * FH
            if b['side'] == side:
                xl, w = min(X(b['x0']), X(b['x1'])), b['x1'] - b['x0']
            elif b['side'] in 'WE':                      # külgrõdu paistab profiilis
                xl, w = min(X(b['x0']), X(b['x1'])), b['x1'] - b['x0']
            else:
                continue
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="2.3" fill="#2a2420"/>' % (xl + .3, Y(fl + 2.4), max(0.1, w - .6)) if b['side'] == side else '')
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="0.22" fill="#2a2420"/>' % (xl, Y(fl), w))
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="1.05" fill="#e8d9b8" fill-opacity=".35" stroke="#2a2420" stroke-width="0.1"/>' % (xl, Y(fl + 1.05), w))
    return s.replace('</svg>', '\n'.join(o) + '</svg>')


def plan(var):
    s = C.plan(var)
    X = lambda x: x - XMIN
    Y = lambda y: 27.0 - y
    o = []
    for v in var.vols:                                   # terrassid ka esiväljaku poole
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="2.2" fill="url(#h%s)" stroke="#2f5d50" stroke-width="0.08"/>' % (X(v.x0), Y(v.y0), v.x1 - v.x0, var.key))
    for r, dash in [(g, ' stroke-dasharray="0.4 0.3"') for g in var.logg] + [(b, '') for b in var.balc]:
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#d8c9a6" stroke="#1d2530" stroke-width="0.14"%s/>' % (X(r['x0']), Y(r['y1']), r['x1'] - r['x0'], r['y1'] - r['y0'], dash))
    s = s.replace('terrassid ja rõdud jõe poole', 'lodžad mahu sees (katkendjoon); viirutus on maapealne terrass' if var.logg else 'konsoolrõdud (loetakse ehitisealuse pinna sisse); viirutus on maapealne terrass')
    for v in var.vols:                                   # sildid hoonestusala joone alla, et terrass ja rõdud neid ei kataks
        xm = (v.x0 + v.x1) / 2
        lab = '7 korterit' if v.use == 'flats' else '%d alumist + %d ülemist korterit' % (var.nb, var.nb)
        dim = n(v.x1 - v.x0, 1) + ' × ' + n(v.y1 - v.y0, 1) + ' m'
        for old in (('>7 korterit<' if v.use == 'flats' else '>%d boksi<' % var.nb), '>' + dim + '<'):
            assert old in s, old
            s = s.replace(old, '><', 1)
        for yy, t, size, fill, wt in ((-1.7, lab, 1.1, '#1d2530', '600'), (-3.1, dim, 1.0, '#5b6672', '400')):
            o.append('<text x="%.2f" y="%.2f" font-size="%s" text-anchor="middle" fill="%s" font-weight="%s" paint-order="stroke" stroke="#fbfaf6" stroke-width="0.45" stroke-linejoin="round">%s</text>' % (X(xm), Y(yy), size, fill, wt, t))
    return s.replace('</svg>', '\n'.join(o) + '</svg>')


body = ('<div class="note"><b>Lähteülesanne sellele lehele.</b> Variant 7, Teie kolme täpsustusega: katus läheb samast materjalist üle seinaks; igal küljel on suured rõdud või terrassid; korruseid on kolm (ait torni kohal) ja kaks (tiib), ühekorruselist osa ei ole. '
        'Kaks lahendust erinevad selle poolest, kus rõdud on: 7A-s mahu sees, 7B-s mahust väljas.</div>'
        '<div class="note" style="border-left-color:var(--bad);background:var(--bad-bg)"><b style="color:var(--bad)">Peamine valik on rõdu või ruutmeeter.</b> '
        'Rõdu ja lodža projektsioon loetakse ehitisealuse pinna sisse (määrus nr 57 § 19 lg 5). Kui rõdud on igal küljel ja konsoolsed, võtavad need 400 m²-st 76,7 m² ja majja mahub 13 ühikut. '
        'Kui need on mahu sisse lõigatud, mahub 15 ühikut, kuid korterid kaotavad 120,5 m² sisepinda ja rõdud on pimedamad. Kolmandat teed ei ole, kuni piir on 400 m².</div>'
        '<div class="note"><b>Mis muutus võrreldes variandiga 7.</b> Ühekorruseline idaots kadus, nagu soovisite. Selle hind: tiiva idaots on nüüd +10,40 m ehk valitsejamajast (u 9 m) kõrgem. '
        'Tiivas on bokside asemel kaks korterit üksteise peal, kummalgi oma välisuks; nii tõuseb ühikute arv 11 pealt 13–15 peale ilma teise trepikojata. '
        'Katuse ja seina ühine materjal eeldab üleulatuseta räästast ja peidetud renni; see on mõlema lahenduse suurim ehituslik risk.</div>')

for var in V:
    t = TXT[var.key]
    a, w = var.vols
    rows = [
        ['Ehitisealune pind', n(var.foot, 1) + ' m²' + ((' (maja %s + rõdud %s)' % (n(var.house, 1), n(var.balc_area, 1))) if var.balc_area else ' (lodžad sees)')],
        ['Ait', '%s × %s m, 3 korrust ja katusekorrus' % (n(a.x1 - a.x0, 1), n(a.y1 - a.y0, 1))],
        ['Tiib', '%s × %s m, 2 korrust ja katusekorrus' % (n(w.x1 - w.x0, 1), n(w.y1 - w.y0, 1))],
        ['Kolmekorruseline osa', n(var.share, 1) + ' %'],
        ['Harja kõrgused läänest itta', C.ridges(var)],
        ['Räästas', '+%s / +%s' % (n(a.e0, 2), n(w.e0, 2)) + ((' → +%s' % n(w.e1, 2)) if w.e0 != w.e1 else '')],
        ['BTA (hinnang)', n(var.bta, 0) + ' m²'],
        ['Netopind (hinnang)', n(var.net, 0) + ' m²'],
        ['Ühikuid', 'u %d' % var.units],
        ['Aida korterid', '7 × u %s m²' % n(var.n_ait / 7, 0)],
        ['Tiiva alumised korterid', '%d × u %s m²' % (var.nb, n(var.n_ground, 0))],
        ['Tiiva ülemised korterid (2 tasandit)', '%d × u %s m²' % (var.nb, n(var.n_upper, 0))],
        ['Rõdu- ja lodžapind kokku', n(var.out_area, 1) + ' m²'],
        ['Ehituskulu teise suhtes', t['kulu']],
        ['MKA risk', t['mka']],
    ]
    body += ('<section id="v%s"><h2>Lahendus %s. %s</h2><p class="lead">%s</p><p>%s</p>'
             '<h3>Vaade jõe poolt (tagaväljakult lõunasse; lääs paremal)</h3><div class="sheet">%s</div>'
             '<h3>Vaade esiväljakult (põhja poole; lääs vasakul)</h3><div class="sheet">%s</div>'
             '<h3>Katuseplaan hoonestusalal</h3><div class="sheet">%s</div>'
             '<div class="grid"><div class="card"><h3>Näitajad</h3>%s</div>'
             '<div class="card"><h3>Tugevused</h3><ul>%s</ul><h3>Nõrgad kohad</h3><ul>%s</ul></div></div></section>'
             % (var.key, var.key, var.name, var.motto, t['idee'], elev(var, 'N'), elev(var, 'S'), plan(var),
                tbl(['Näitaja', 'Väärtus'], rows, (1,)),
                ''.join('<li>%s</li>' % x for x in t['pos']), ''.join('<li>%s</li>' % x for x in t['neg'])))

body += ('<section><h2>Mahumudel</h2><div class="bar"><div style="display:flex;gap:6px;flex-wrap:wrap">'
         + ''.join('<button type="button" id="c-%s" aria-pressed="%s">%s. %s</button>' % (v.key, 'true' if v.key == '7A' else 'false', v.key, v.name) for v in V)
         + '</div><div style="display:flex;gap:6px;flex-wrap:wrap"><button type="button" id="v-iso" aria-pressed="true">Ülevaade</button>'
           '<button type="button" id="v-north" aria-pressed="false">Jõe poolt</button><button type="button" id="v-south" aria-pressed="false">Esiväljakult</button></div></div>'
           '<div id="stage" style="position:relative;height:520px;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:var(--surface)">'
           '<div id="labels" style="position:absolute;inset:0;pointer-events:none"></div>'
           '<p id="fallback" style="position:absolute;inset:0;margin:auto;height:3em;text-align:center;color:var(--muted);display:none">3D-mudelit ei saanud laadida. Kõrgused on vaadetel ja tabelis.</p></div>'
           '<small>Hiirega saab pöörata ja suumida; lääne- ja idakülje rõdud on näha ainult siin. Katus ja sein on sama tooni, sest need on samast materjalist. Hall maja kagus on valitsejamaja ' + KT + '.</small></section>')

head = ['', 'Ehitisealune', 'sh rõdud', 'Maja', '3 k osa', 'Kõrgeim hari', 'Idaotsa hari', 'Ühikuid', 'Netopind', 'Rõdu/lodža']
rows = [['<a href="#v%s">%s. %s</a>' % (v.key, v.key, v.name), n(v.foot, 1), n(v.balc_area, 1), n(v.house, 1), n(v.share, 1) + ' %', '+' + n(v.ridge, 2),
         '+' + n(v.vols[1].r1, 2), 'u %d' % v.units, n(v.net, 0), n(v.out_area, 1)] for v in V]
body += ('<section><h2>Võrdlus ja soovitus</h2>' + tbl(head, rows, (1, 2, 3, 4, 5, 6, 7, 8, 9)) +
         '<p><b>Soovitan lahendust 7A, kahe muudatusega 7B-st.</b> 7A annab kaks ühikut ja umbes 70 m² netopinda rohkem ning sirge räästaga tiib on odavam. '
         'Lodžade pimedust saab leevendada nii: aida jõepoolne ja läänepoolne rõdu teha poolenisti konsoolne (1,1 m sees, 1,1 m väljas). See võtab ehitisealusest pinnast umbes 10 m², mis tuleb tiiva pikkusest maha (u 1 m). '
         'Langeva räästa võib 7B-st üle võtta ainult siis, kui MKA peab idaotsa +10,40 m liiga kõrgeks; muidu on see kulu ilma kasuta.</p>'
         '<p>Mõlemas lahenduses soovitan savikivi katusel ja seinal, mitte tellisplaati: savikivi on valitsejamajal juba olemas (ET tabel 1), odavam ja seinal riputatav samale roovile. Hinnapäringut ei ole tehtud ' + KT + '.</p>'
         '<p>Pinnad ja ühikute arv on hinnang mahust: aidas netopind 0,70 × BTA, tiiva alumisel korteril 0,80 × sektsiooni pind, ülemisel 0,82 × (teine korrus + katusekorrus üle 1,6 m); lodžad maha arvatud. Korruseplaan võib neid muuta.</p></section>')

body += ('<section><h2>Mis on kontrollimata</h2><ul>'
         '<li>Kehtiv ET versioon ja MKA 11.12.2026 kiri: 400 m², 14 m ja 50 % on Teie tekstist.</li>'
         '<li>Kas MKA lubab katusekivi seinal. ET p 5.3.5 nõuab naturaalseid materjale ja keelab matkivad; savikivi seinal ei ole matkiv, kuid on mõisasüdames ebatavaline. ' + KT + '</li>'
         '<li>Kaks korterit üksteise peal eraldi välisustega: tuleohutus, heliisolatsioon ja ligipääsetavus (ülemisse korterisse ainult trepp). ' + KT + '</li>'
         '<li>Aida seitse korterit ühe trepikojaga, lift, insolatsioon, parkimisnorm. ' + KT + '</li>'
         '<li>Keldrimüürid aida all (ET p 5.1.5) ja hoonestusala täpsed mõõdud DGN-failist. ' + KT + '</li></ul></section>')

DATA = dict(zone=[C.ZL, C.ZD], vm=C.VM, socle=SOCLE, fh=FH, variants=[
    dict(key=v.key, name=v.name, plinth=False, balc=v.balc, logg=v.logg,
         vols=[dict(x0=a.x0, x1=a.x1, y0=a.y0, y1=a.y1, e0=a.e0, e1=a.e1, r0=a.r0, r1=a.r1, dir=a.ridge, hip=a.hip, st=a.st) for a in v.vols]) for v in V])
js = open(os.path.join(C.HERE, 'concepts3d.js'), encoding='utf-8').read()
js = js.replace("const state = { key: '3', view: 'iso' };", "const state = { key: '7A', view: 'iso' };\n"
                "  M.skin = new THREE.MeshLambertMaterial({ color: 0xa8553f, side: THREE.DoubleSide });\n"
                "  M.dark = new THREE.MeshLambertMaterial({ color: 0x2a2420, side: THREE.DoubleSide });\n"
                "  M.deck = new THREE.MeshLambertMaterial({ color: 0xd8c9a6 });")
assert 'M.skin' in js
js = js.replace("const res = volume(grp, o, [M.wall, M.roof]);", "const res = volume(grp, o, [M.skin, M.skin]);")
assert 'M.skin, M.skin' in js
js = js.replace("const cx = 34, cy = 4, dist = 118 /", "const cx = 30, cy = 6, dist = 84 /")
hook = "    const plain = 'background:transparent"
extra = """    (v.balc || []).forEach(function (b) { b.levels.forEach(function (k) {
      const fl = DATA.socle + k * DATA.fh, w = b.x1 - b.x0, d = b.y1 - b.y0, cx = (b.x0 + b.x1) / 2, cy = (b.y0 + b.y1) / 2;
      const s = new THREE.Mesh(new THREE.BoxGeometry(w, 0.22, d), M.deck); s.position.copy(P(cx, cy, fl - 0.11)); grp.add(s);
      const rail = function (bw, bd, x, y) { const q = new THREE.Mesh(new THREE.BoxGeometry(bw, 1.05, bd), M.dark); q.position.copy(P(x, y, fl + 0.52)); grp.add(q); };
      if (b.side !== 'S') rail(w, 0.06, cx, b.y1); if (b.side !== 'N') rail(w, 0.06, cx, b.y0);
      if (b.side !== 'E') rail(0.06, d, b.x0, cy); if (b.side !== 'W') rail(0.06, d, b.x1, cy);
    }); });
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
title = 'Kaagvere peahoone: variant 7, lahendused 7A ja 7B'
search = ('Kaagvere mõisa peahoone variandi 7 (Ait ja langev tiib) kaks arendust: 7A lodžadega mahu sees ja 7B konsoolrõdudega igal küljel. Kolm ja kaks korrust, katus ja sein samast materjalist, '
          'ehitisealune pind kuni 400 m² koos rõdudega; vaated, katuseplaanid, näitajad, mahumudel, võrdlus ja soovitus.')
html = ('<!DOCTYPE html>\n<html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title>\n<meta name="claude:search" content="%s">\n%s<style>%s\nh3{margin-top:6px}a{color:var(--accent)}</style></head>\n<body><main>'
        '<header><span class="eyebrow">Kaagvere mõis · Mõisaköögi tee 7 · variandi 7 arendus 14.12.2026</span><h1>%s</h1>'
        '<p class="lead">Kolm ja kaks korrust, katus ja sein samast materjalist, rõdud või terrassid igal küljel. Kaks lahendust, mis erinevad rõdude asukoha poolest.</p></header>%s</main>%s</body></html>'
        % (title, search, C.FONTS, C.CSS, title, body, tail))
open(os.path.join(C.HERE, 'out', '10-variant-7AB.html'), 'w', encoding='utf-8').write(html)
for v in V:
    a, w = v.vols
    print(v.key, 'foot %.1f maja %.1f rõdud %.1f share %.1f ridge %.2f' % (v.foot, v.house, v.balc_area, v.share, v.ridge), C.ridges(v),
          'räästas %.2f %.2f %.2f' % (a.e0, w.e0, w.e1), 'BTA %.0f net %.0f units %d' % (v.bta, v.net, v.units),
          'ait %.1f ground %.1f upper %.1f' % (v.n_ait / 7, v.n_ground, v.n_upper), 'out %.1f logg %.1f' % (v.out_area, v.logg_area))
