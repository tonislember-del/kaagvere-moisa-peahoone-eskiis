# -*- coding: utf-8 -*-
"""Kaagvere: lahenduse 7C kaks arendust. V10: 10 ametlikku ühikut. V20: 10 ametlikku ühikut, igaüks jagatav kaheks (20)."""
import json, os, math, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import concepts as C
    import round4 as R4
from concepts import Vol, Variant, n, SOCLE, FH, XMAX, XMIN, HTOP, KT, tbl
R = R4.R
TD, PAR, PITCH = 2.4, 1.0, 38
FL = [SOCLE + k * FH for k in range(4)]                 # põrandate kõrgused: 1., 2., 3. korrus, pööning
K_GROUND, K_UPPER = 0.80, 0.82
ar = lambda r: (r['x1'] - r['x0']) * (r['y1'] - r['y0'])


def build(key, name, motto, tst, tknee, wst, wknee_e, nb, wx1, wy0, wy1, split):
    ait = Vol('torniosa', 2, 13.6, 4, 17, tst, 35, ridge='y', knee=tknee, use='flats', units=8 if split else 5)
    XC, WX0 = (ait.x0 + ait.x1) / 2, ait.x1
    e_east = FL[wst] + wknee_e
    rise = (wy1 - wy0) / 2 * math.tan(math.radians(PITCH))
    slope = (ait.r0 - (e_east + rise)) / (wx1 - XC)     # tiiva hari algab torniosa harja keskpunktist
    e_at = lambda x: e_east + slope * (wx1 - x)
    wing = Vol('langev tiib', WX0, wx1, wy0, wy1, wst, PITCH, knee=e_at(WX0) - FL[wst], e1=e_east, use='boxes', units=nb)
    v = Variant(key, name, motto, [ait, wing])
    v.ait, v.wing, v.XC, v.slope, v.nb, v.split, v.e_at = ait, wing, XC, slope, nb, split, e_at
    bw = (wx1 - WX0) / nb
    v.roof, v.logg, v.balc, v.bays = [], [], [], []

    def terrace(em, t, half):                             # kõrgeim tasand, kuhu terrass 1,0 m rinnatisega katusesse mahub
        for f in (FL[3], FL[2], FL[1]):
            off = (f + PAR - em) / t
            if 0 <= off and off + TD <= half - 0.4:
                return f, off, False, PAR
            if off < 0:
                return f, 0.0, em - f > 1.3, min(em - f, 1.1)
        raise AssertionError(em)
    for i in range(nb):
        x0 = WX0 + i * bw; xc = x0 + bw / 2
        f, off, cut, par = terrace(e_at(xc), wing.t, wing.W / 2)
        rt = dict(x0=xc - min(2.0, bw / 2 - 0.5), x1=xc + min(2.0, bw / 2 - 0.5), y0=wy1 - off - TD, y1=wy1 - off, side='N', f=f, cut=cut, par=par)
        v.roof.append(rt)
        lg = None
        if min(e_at(x0), e_at(x0 + bw)) >= FL[1] + 2.5:   # esiväljaku poole lodža teisel korrusel, kui räästas lubab
            lg = R(xc - 1.5, xc + 1.5, wy0, wy0 + 1.5, 'S', [1]); v.logg.append(lg)
        b = Vol('b', x0, x0 + bw, wy0, wy1, wst, PITCH, knee=e_at(x0) - FL[wst], e1=e_at(x0 + bw))
        open_ = ar(rt) + (ar(lg) if lg else 0)
        g = K_GROUND * b.foot
        u = K_UPPER * (b.bta() - b.foot) - 0.85 * open_
        v.bays.append(dict(i=i + 1, ground=g, upper=u, whole=g + u, f=f, cut=cut, lg=bool(lg), em=e_at(xc)))
    tf = FL[tst]                                          # torniosa katusekorruse põrand
    off = max(0.0, (tf + PAR - ait.e0) / ait.t)
    v.roof.append(dict(x0=ait.x0 + off, x1=ait.x0 + off + TD, y0=8.0, y1=13.0, side='W', f=tf, cut=False, par=PAR))
    lv = list(range(1, tst))
    tl = [R(5.3, 10.3, 14.8, 17, 'N', lv), R(5.3, 10.3, 4, 6.2, 'S', lv)]
    v.logg += tl + [R(wx1 - 2.0, wx1, (wy0 + wy1) / 2 - 2, (wy0 + wy1) / 2 + 2, 'E', [1])]
    l_floor = sum(ar(g) for g in tl)                      # lodžapind ühel torniosa korrusel (2. korrusest alates)
    v.tower = [dict(k=k + 1, net=C.K_FLAT * (ait.foot - (l_floor if k >= 1 else 0))) for k in range(tst)]
    att = ait.bta() - ait.foot * tst - ar(v.roof[-1])
    v.tower.append(dict(k=0, net=C.K_FLAT * att))
    v.n_ait = sum(t['net'] for t in v.tower)
    v.bays[-1]['upper'] -= 0.85 * 8.0; v.bays[-1]['whole'] -= 0.85 * 8.0     # idaotsa lodža
    v.n_wing = sum(b['whole'] for b in v.bays)
    v.net = v.n_ait + v.n_wing
    v.t_area = sum(ar(r) for r in v.roof); v.l_area = sum(ar(g) * len(g['levels']) for g in v.logg)
    v.bta = ait.bta() + wing.bta() - v.t_area - v.l_area
    v.share = v.three / v.foot * 100
    assert v.foot <= 400.0 and v.ridge <= 14.0 and v.share <= 50.0, (key, v.foot, v.ridge, v.share)
    assert 0 <= v.x0 and v.x1 <= C.ZL and 0 <= v.y0 and v.y1 <= C.ZD
    for r in v.roof[:-1]:
        back = e_at((r['x0'] + r['x1']) / 2) + (wy1 - r['y0']) * wing.t
        assert back - r['f'] >= 2.3 and r['y0'] > (wy0 + wy1) / 2, (key, r)
    return v


V10 = build('10', '10 ühikut', 'Torniosa 2 korrust ja katusekorrus (5 korterit), tiivas 5 läbi maja boksi; hari langeb torniosast idaotsa',
            2, 1.0, 1, 1.0, 5, 39.2, 5.4, 15.0, False)
V20 = build('20', '10 ühikut, jagatav 20-ks', 'Torniosa 3 korrust ja katusekorrus, tiib 2 korrust ja katusekorrus; iga ametlik ühik on ette valmistatud kaheks jagamiseks',
            3, 0.0, 2, 0.0, 6, 40.0, 5.6, 15.0, True)
V = [V10, V20]
# ametlikud ühikud ja jagamine
for v in V:
    v.units_list = []
    if v.split:
        for t in v.tower:
            nm = 'Torniosa, katusekorrus' if t['k'] == 0 else 'Torniosa, %d. korrus' % t['k']
            v.units_list.append([nm, t['net'], [t['net'] / 2, t['net'] / 2], 'jõepoolne ja esiväljakupoolne pool'])
        for b in v.bays:
            v.units_list.append(['Tiib, sektsioon %d' % b['i'], b['whole'], [b['ground'], b['upper']], 'alumine korter ja ülemine kahetasandiline'])
    else:
        t = v.tower
        for nm, net in (('Torniosa, 1. korrus, 2 korterit', t[0]['net'] / 2), ('Torniosa, 2. korrus, 2 korterit', t[1]['net'] / 2), ('Torniosa, katusekorrus', t[2]['net'])):
            v.units_list.append([nm, net, None, ''])
        for b in v.bays:
            v.units_list.append(['Tiib, boks %d' % b['i'], b['whole'], None, ''])
    v.official = sum(2 if '2 korterit' in u[0] else 1 for u in v.units_list)
    v.potential = sum(len(u[2]) for u in v.units_list if u[2]) if v.split else v.official
    v.smallest = min([x for u in v.units_list if u[2] for x in u[2]] or [u[1] for u in v.units_list])
    assert v.official == 10 and abs(sum(u[1] * (2 if '2 korterit' in u[0] else 1) for u in v.units_list) - v.net) < 1e-6, (v.key, v.official)
assert V20.potential == 20 and V20.smallest >= 25


def elev(v, side):
    C.storey_text = lambda a: (('%d k, hari langeb' % a.st) if a.e0 != a.e1 else '%d k + katusekorrus' % a.st)
    s = R4.elev(v, side)
    a, w = v.ait, v.wing
    X = (lambda x: XMAX - x) if side == 'N' else (lambda x: x - XMIN)
    Y = lambda h: HTOP - h
    o = ['<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="%s" stroke="#1d2530" stroke-width="0.12"/>'
         % (X(v.XC), Y(a.r0), X(w.x0), Y(w.r0), X(w.x0), Y(a.e0), C.ROOF)]
    if side == 'N':
        bw = w.L / v.nb
        glass = lambda x0, x1, h0, h1: ('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#33475a" stroke="#e8d9b8" stroke-width="0.1"/>' % (X(x1), Y(h1), x1 - x0, h1 - h0)
                                        + '<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#e8d9b8" stroke-width="0.08"/>' % (X((x0 + x1) / 2), Y(h1), X((x0 + x1) / 2), Y(h0)))
        for i in range(v.nb):                             # jõe poole esimesel korrusel suured klaaspinnad
            x0 = w.x0 + i * bw
            o.append(glass(x0 + 0.5, x0 + bw - 0.5, SOCLE + 0.05, SOCLE + 2.75))
        o.append(glass(a.x0 + 1.0, a.x1 - 1.0, SOCLE + 0.05, SOCLE + 2.75))
        o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#33475a" stroke="#e8d9b8" stroke-width="0.1"/>'
                 % (X(v.XC), Y(a.r0 - 0.7), X(v.XC - 2.2), Y(a.r0 - 0.7 - 2.2 * a.t), X(v.XC + 2.2), Y(a.r0 - 0.7 - 2.2 * a.t)))   # viilutipu aken
        for r in v.roof:
            if r['side'] != 'N':
                continue
            xm = (r['x0'] + r['x1']) / 2
            lo = r['f'] + r['par']; hi = v.e_at(xm) + (w.y1 - r['y0']) * w.t
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#2a2420"/>' % (X(r['x1']), Y(hi), r['x1'] - r['x0'], hi - lo))
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#e8d9b8" fill-opacity=".45" stroke="#2a2420" stroke-width="0.08"/>' % (X(r['x1']), Y(lo), r['x1'] - r['x0'], min(r['par'], 1.0)))
    return s.replace('</svg>', '\n'.join(o) + '</svg>')


def plan(v):
    s = C.plan(v)
    a, w = v.ait, v.wing
    X = lambda x: x - XMIN
    Y = lambda y: 27.0 - y
    ym = (w.y0 + w.y1) / 2
    o = ['<rect x="%.2f" y="%.2f" width="%.2f" height="2.2" fill="url(#h%s)" stroke="#2f5d50" stroke-width="0.08"/>' % (X(q.x0), Y(q.y0), q.x1 - q.x0, v.key) for q in v.vols]
    o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="%s" fill-opacity=".55" stroke="#fbfaf6" stroke-width="0.12"/>' % (X(v.XC), Y(ym), X(w.x0), Y(w.y0), X(w.x0), Y(w.y1), C.ROOF))
    o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#fbfaf6" stroke-width="0.3"/>' % (X(v.XC), Y(ym), X(w.x0), Y(ym)))
    for r in v.roof:
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#2a2420" stroke="#e8d9b8" stroke-width="0.14"/>' % (X(r['x0']), Y(r['y1']), r['x1'] - r['x0'], r['y1'] - r['y0']))
    for g in v.logg:
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#d8c9a6" stroke="#1d2530" stroke-width="0.14" stroke-dasharray="0.4 0.3"/>' % (X(g['x0']), Y(g['y1']), g['x1'] - g['x0'], g['y1'] - g['y0']))
    if v.split:                                           # torniosa jagamisjoon ja ühendusukse koht
        o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#c0392b" stroke-width="0.22" stroke-dasharray="0.7 0.4"/>' % (X(a.x0), Y(10.5), X(a.x1), Y(10.5)))
        o.append('<text x="%.2f" y="%.2f" font-size="1.0" fill="#c0392b" font-weight="700">U</text>' % (X(a.x0 + 2.9), Y(10.8)))
    s = s.replace('terrassid ja rõdud jõe poole', 'tume: katuseterrass; katkendjoonega kast: lodža; viirutus: maapealne terrass' + ('; punane katkendjoon: jagamise koht' if v.split else ''))
    labs = ((a, '4 korterit → 8' if v.split else '5 korterit'), (w, '%d sektsiooni → %d korterit' % (v.nb, 2 * v.nb) if v.split else '%d läbi maja boksi' % v.nb))
    for q, lab in labs:
        dim = n(q.x1 - q.x0, 1) + ' × ' + n(q.y1 - q.y0, 1) + ' m'
        for old in ('>%d korterit<' % q.units if q.use == 'flats' else '>%d boksi<' % q.units, '>' + dim + '<'):
            assert old in s, old
            s = s.replace(old, '><', 1)
        for yy, t, size, fill, wt in ((-1.7, lab, 1.1, '#1d2530', '600'), (-3.1, dim, 1.0, '#5b6672', '400')):
            o.append('<text x="%.2f" y="%.2f" font-size="%s" text-anchor="middle" fill="%s" font-weight="%s" paint-order="stroke" stroke="#fbfaf6" stroke-width="0.45" stroke-linejoin="round">%s</text>' % (X((q.x0 + q.x1) / 2), Y(yy), size, fill, wt, t))
    return s.replace('</svg>', '\n'.join(o) + '</svg>')


def facts(v):
    a, w = v.ait, v.wing
    return [
        ['Ehitisealune pind (rõdusid ei ole)', n(v.foot, 1) + ' m²'],
        ['Torniosa: %d korrust ja katusekorrus' % a.st, '%s × %s m' % (n(a.x1 - a.x0, 1), n(a.y1 - a.y0, 1))],
        ['Tiib: %d sektsiooni laiusega %s m' % (v.nb, n(w.L / v.nb, 2)), '%s × %s m' % (n(w.L, 1), n(w.W, 1))],
        ['Kolmekorruseline osa (ÜP: kuni 50 %)', n(v.share, 1) + ' %'],
        ['Hari: torniosa → tiiva algus → idaots', '+%s → +%s → +%s' % (n(a.r0, 2), n(w.r0, 2), n(w.r1, 2))],
        ['Räästas: torniosa / tiib', '+%s / +%s → +%s' % (n(a.e0, 2), n(w.e0, 2), n(w.e1, 2))],
        ['BTA (hinnang)', n(v.bta, 0) + ' m²'],
        ['Netopind (hinnang)', n(v.net, 0) + ' m²'],
        ['Ametlikke ühikuid', '%d' % v.official],
        ['Ühikuid pärast jagamist', ('%d' % v.potential) if v.split else 'ei ole ette nähtud'],
        ['Ametliku ühiku keskmine netopind', n(v.net / v.official, 0) + ' m²'],
        ['Väikseim ühik' + (' pärast jagamist' if v.split else ''), n(v.smallest, 0) + ' m²'],
        ['Katuseterrassid', '%d tk, %s m²' % (len(v.roof), n(v.t_area, 1))],
        ['Lodžad', '%d tk, %s m²' % (sum(len(g['levels']) for g in v.logg), n(v.l_area, 1))],
    ]


def units_tbl(v):
    if v.split:
        rows = [[u[0], n(u[1], 0), n(u[2][0], 0) + ' + ' + n(u[2][1], 0), u[3]] for u in v.units_list]
        return tbl(['Ametlik ühik', 'Neto m²', 'Jagatuna m²', 'Kuidas jaguneb'], rows, (1, 2))
    return tbl(['Ühik', 'Neto m² (üks ühik)'], [[u[0], n(u[1], 0)] for u in v.units_list], (1,))


d_net = V20.net - V10.net
TXT = {
 '10': dict(
    idee='Lahendus 7C viie sektsiooniga: torniosas on viis korterit ühe trepikoja ja liftiga, tiivas viis läbi maja boksi, igaühel oma uks esiväljaku poolt. '
         'Tiiva hari algab torniosa harja keskpunktist ja langeb ühe joonena idaotsa. Jõe poole on esimesel korrusel maapealne terrass ja kogu sektsiooni laiune klaaspind, ülal katuse sisse lõigatud terrass. '
         'Esiväljaku poole on maapealne terrass ja seal, kus räästas lubab, teise korruse lodža.',
    pos=['Kõige madalam ja väikseim maht: kõrgeim punkt +%s m, idaots +%s m ehk valitsejamajast (u 9 m) madalam.' % (n(V10.ait.r0, 2), n(V10.wing.r1, 2)),
         'Suured ühikud: boksid keskmiselt u %s m², korterid u %s m². Sobib pereelamuks, mitte üürikorteriks.' % (n(V10.n_wing / 5, 0), n(V10.n_ait / 5, 0)),
         'Üks trepikoda viiele korterile; boksid ei vaja trepikoda ega lifti.',
         'Ühikute arv on ametlikult ja tegelikult sama: jagamise ettevalmistust ei ole vaja, seega ei ole ka topelt märgruume ega lisauksi.'],
    neg=['Jagada ei saa: bokside ülemine tasand idaotsas on ainult katusekorrus ja eraldi korteriks liiga väike.',
         'Kolm idapoolset boksi ei saa esiväljaku poole lodžat, sest räästas on seal alla 6 m; neil on lõuna pool ainult maapealne terrass.',
         'Torniosa ei ole tiivast selgelt kõrgem (vahe %s m).' % n(V10.ait.r0 - V10.wing.r0, 2),
         'Sektsioonid on 5,12 m laiad ja kõik eri kõrgusega; katuses on kuus terrassilõiget ja kaks neelu.',
         'Netopind on u %s m² väiksem kui teisel variandil, vundament ja katus on sama suured.' % n(d_net, 0)],
    kulu='madalam'),
 '20': dict(
    idee='Torniosa saab kolmanda korruse (hari +%s m) ja tiib on kogu pikkuses kahekorruseline katusekorrusega; hari langeb torniosast idaotsa %s m. '
         'Ametlikult on 10 ühikut: torniosas neli kogu korrust hõlmavat korterit, tiivas kuus läbi maja sektsiooni. Iga ühik on ehitatud nii, et selle saab hiljem kaheks jagada: '
         'torniosa korter jõepoolseks ja esiväljakupoolseks pooleks, tiiva sektsioon alumiseks korteriks ja ülemiseks kahetasandiliseks korteriks. '
         'Välisilme on sama mis esimesel variandil: klaaspinnad ja terrassid jõe poole, lodžad esiväljaku poole, katuseterrassid ülal.'
         % (n(V20.ait.r0, 2), n(V20.ait.r0 - V20.wing.r1, 2)),
    pos=['20 ühikut mahub: netopind u %s m², jagatuna keskmiselt u %s m² ühiku kohta.' % (n(V20.net, 0), n(V20.net / 20, 0)),
         'Torniosa on selgelt kõrgeim (+%s m) ja langus idaotsani on %s m: Teie joonise siluett on tugevam kui madalal variandil.' % (n(V20.ait.r0, 2), n(V20.ait.r0 - V20.wing.r1, 2)),
         'Jagamine ei muuda fassaadi: tiiva ülemise korteri uks ja trepp on esiväljaku poolel algusest peale olemas (esialgu sama pere teine sissepääs), torniosas avaneb mõlema poole uks samasse trepikotta.',
         'Kõik kuus sektsiooni saavad esiväljaku poole lodža ja jõe poole katuseterrassi; alumisel korrusel on terrass mõlemale poole.',
         'Müüa saab mõlemat pidi: suur ühik (u %s m²) või hiljem kaks väikest.' % n(V20.net / 10, 0)],
    neg=['20 tuleb täis ainult siis, kui torniosa katusekorrus jagatakse kaheks u %s m² stuudioks. Ilma selleta on realistlik arv 19.' % n(V20.tower[-1]['net'] / 2, 0),
         'Tiiva sektsioon on ainult %s m lai. Alumine korter on jagatuna u %s m² ja sinna tuleb mahutada ka ülemise korteri trepp: sisuliselt stuudio.' % (n(V20.wing.L / 6, 2), n(V20.bays[0]['ground'], 0)),
         'Jagamise ettevalmistus maksab kohe: 20 märgruumi püstikut, 20 elektri- ja veemõõtja kohta, 20 ventilatsiooniseadme kohta, heli- ja tulepidav vahelagi ning vahesein (EI 60) juba 10 ühiku sees.',
         'Idaotsa hari on +%s m ehk valitsejamajast (u 9 m) kõrgem.' % n(V20.wing.r1, 2),
         'Torniosa esiväljakupoolne pool jääb jagatuna jõevaateta ja jõepoolne pool päikeseta.',
         'Harja varu ÜP 14 m piirini on %s m; kolmekorruseline osa on %s %% (piir 50 %%).' % (n(14 - V20.ait.r0, 2), n(V20.share, 1)),
         'Kuus sektsiooni eri kõrgusega, seitse terrassilõiget ja kaks neelu: kõige keerulisem katus seni joonistatutest.'],
    kulu='kõrgem'),
}

body = ('<div class="note"><b>Lähteülesanne sellele lehele.</b> Lahendus 7C kahes variandis. Esimene: 10 ühikut. Teine: ametlikult 10 ühikut, kuid pind ja ülesehitus lubavad pärast ehitust teha 20; torniosa on selleks kolmekorruseline. '
        'Mõlemas on jõe poole esimesel korrusel terrassid ja suured aknad, esiväljaku poole lodžad ja terrassid, katus ja sein samast materjalist.</div>'
        '<div class="note" style="border-left-color:var(--bad);background:var(--bad-bg)"><b style="color:var(--bad)">Jagamine 20-ks ei ole ainult ehituslik küsimus.</b> '
        'Korteriomandite arvu muutmine pärast ehitust nõuab ehitusprojekti muudatust ja kasutusluba 20 korterile: parkimiskohad, tuleohutus ja heliisolatsioon arvestatakse siis 20 korteri järgi. '
        'Kui detailplaneering või ehitusluba fikseerib korterite arvuks 10, ei saa hiljem ilma selle muutmiseta jagada. ÜP koormusindeks (250 m² krunti korteri kohta) lubab K1 krundil 20 korterit (17 988 / 20 = 899 m²). '
        'Soovitan parkimise ja tehnovõrgud kohe 20 korteri järgi kavandada ja küsida vallalt enne projekteerimist, kas jagamine on lubatav ' + KT + '.</div>'
        '<div class="note"><b>Rõdud esiväljaku poole on mahu sees.</b> Väljaulatuv rõdu loetakse ehitisealuse pinna sisse (määrus nr 57 § 19 lg 5) ja mõlemad variandid kasutavad 400 m² peaaegu ära. '
        'Seepärast on esiväljaku pool lodžad ja maapealsed terrassid; jõe pool maapealsed terrassid ja katuseterrassid.</div>')
for v in V:
    t = TXT[v.key]
    body += ('<section id="v%s"><h2>Variant %s. %s</h2><p class="lead">%s</p><p>%s</p>'
             '<h3>Vaade jõe poolt (tagaväljakult lõunasse; lääs paremal)</h3><div class="sheet">%s</div>'
             '<h3>Vaade esiväljakult (põhja poole; lääs vasakul)</h3><div class="sheet">%s</div>'
             '<h3>Katuseplaan hoonestusalal</h3><div class="sheet">%s</div>'
             '<div class="grid"><div class="card"><h3>Näitajad</h3>%s<h3 style="margin-top:14px">Ühikud</h3>%s</div>'
             '<div class="card"><h3>Tugevused</h3><ul>%s</ul><h3>Nõrgad kohad</h3><ul>%s</ul></div></div></section>'
             % (v.key, 'A' if v.key == '10' else 'B', v.name, v.motto, t['idee'], elev(v, 'N'), elev(v, 'S'), plan(v),
                tbl(['Näitaja', 'Väärtus'], facts(v), (1,)), units_tbl(v),
                ''.join('<li>%s</li>' % x for x in t['pos']), ''.join('<li>%s</li>' % x for x in t['neg'])))
body += ('<section><h2>Mahumudel</h2><div class="bar"><div style="display:flex;gap:6px;flex-wrap:wrap">'
         + ''.join('<button type="button" id="c-%s" aria-pressed="%s">%s</button>' % (v.key, 'true' if v.key == '10' else 'false', v.name) for v in V)
         + '</div><div style="display:flex;gap:6px;flex-wrap:wrap"><button type="button" id="v-iso" aria-pressed="true">Ülevaade</button>'
           '<button type="button" id="v-north" aria-pressed="false">Jõe poolt</button><button type="button" id="v-south" aria-pressed="false">Esiväljakult</button></div></div>'
           '<div id="stage" style="position:relative;height:520px;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:var(--surface)">'
           '<div id="labels" style="position:absolute;inset:0;pointer-events:none"></div>'
           '<p id="fallback" style="position:absolute;inset:0;margin:auto;height:3em;text-align:center;color:var(--muted);display:none">3D-mudelit ei saanud laadida. Kõrgused on vaadetel ja tabelis.</p></div>'
           '<small>Hiirega saab pöörata ja suumida. Tumedad pinnad on terrassilõiked ja lodžad. Hall maja kagus on valitsejamaja ' + KT + '.</small></section>')
head = ['', 'Ehitisealune', 'Kõrgeim hari', 'Idaotsa hari', '3 k osa', 'Ametlikke', 'Jagatuna', 'Netopind', 'Väikseim ühik']
rows = [['<a href="#v%s">%s. %s</a>' % (v.key, 'A' if v.key == '10' else 'B', v.name), n(v.foot, 1), '+' + n(v.ridge, 2), '+' + n(v.wing.r1, 2), n(v.share, 1) + ' %',
         '%d' % v.official, ('%d' % v.potential) if v.split else '–', n(v.net, 0), n(v.smallest, 0)] for v in V]
body += ('<section><h2>Võrdlus ja soovitus</h2>' + tbl(head, rows, (1, 2, 3, 4, 5, 6, 7, 8)) +
         '<p><b>Kui 20 ühiku võimalus on päriselt oluline, on B ainus, mis selle annab</b>; A-d ei saa hiljem jagada. B hind on kõrgem ja keerulisem maja ning väga kitsad sektsioonid.</p>'
         '<p><b>Minu soovitus B kohta:</b> jagada ainult see, mis jaguneb hästi. Torniosa kolm täiskorrust jagunevad kuueks ilma probleemita (u %s m² pooled); katusekorrus jääks üheks korteriks. Tiivas teeksin viis laiemat sektsiooni (5,3 m) kuue kitsa asemel: '
         'siis on ametlikke ühikuid 9 ja jagatuna 17, kuid tiiva alumine korter on u 7 m² suurem ja elamisväärne. Seda varianti ei ole siin joonistatud.</p>'
         '<p><b>„Lahedam kui Gdańsk“.</b> Mahus on see juba olemas: langev hari, mis kasvab torniosa harjast, ja katuse sisse lõigatud terrassid. Fassaadis teeksin kolm asja, mida Riverview ei tee: '
         'jõepoolne esimene korrus täiesti klaasist kivimahu all (maht „hõljub“ terrassi kohal); torniosa viilutipp klaasist läbi kahe tasandi; katusekivi sama rütm seinal ilma räästajooneta. Need on fassaadi otsused ega muuda pindu.</p>'
         '<p>Pinnad on hinnang mahust: torniosas netopind 0,70 × BTA, tiiva alumisel korteril 0,80 × sektsiooni pind, ülemisel 0,82 × ülemiste tasandite pind (katusekorrus alates 1,6 m vabast kõrgusest); terrassid ja lodžad maha arvatud. A boksi pind on alumise ja ülemise osa summa. Korruseplaan võib neid muuta.</p></section>'
         % n(V20.tower[1]['net'] / 2, 0))
body += ('<section><h2>Mis on kontrollimata</h2><ul>'
         '<li>Kas vald ja MKA lubavad korterite arvu hiljem 10-lt 20-le muuta ning mis parkimisnorm siis kehtib. ' + KT + '</li>'
         '<li>Kehtiv ET versioon ja MKA 11.12.2026 kiri: 400 m², 14 m ja 50 % on Teie tekstist.</li>'
         '<li>Kas MKA aktsepteerib katuse sisse lõigatud terrasse, kaldu harja ja katusekivi seinal. ' + KT + '</li>'
         '<li>Tuleohutus: torniosa kaheksa korterit ühe trepikojaga, tiivas kaks korterit üksteise peal; ligipääsetavus ülemisse korterisse ainult trepiga. ' + KT + '</li>'
         '<li>Terrasside tase ja rinnatis on arvutatud räästa kõrgusest; lõiget ega korruseplaani ei ole joonistatud. ' + KT + '</li>'
         '<li>Hoonestusala ja valitsejamaja mõõdud on ET jooniselt, mitte DGN-ist. ' + KT + '</li></ul></section>')

variants = []
for v in V:
    a, w = v.ait, v.wing
    wr = dict(x0=v.XC, x1=w.x1, y0=w.y0, y1=w.y1, e0=v.e_at(v.XC), e1=w.e1, r0=a.r0 - 0.001, r1=w.r1, dir='x', hip=False, st=0, nol=True)
    a3 = dict(x0=a.x0, x1=a.x1, y0=a.y0, y1=a.y1, e0=a.e0, e1=a.e1, r0=a.r0, r1=a.r1, dir='y', hip=False, st=a.st)
    quads = []
    for r in v.roof:
        h = (lambda x, y: v.e_at(x) + (w.y1 - y) * w.t + 0.06) if r['side'] == 'N' else (lambda x, y: a.e0 + (x - a.x0) * a.t + 0.06)
        quads.append([[x, y, h(x, y)] for x, y in ((r['x0'], r['y0']), (r['x1'], r['y0']), (r['x1'], r['y1']), (r['x0'], r['y1']))])
    variants.append(dict(key=v.key, name=v.name, plinth=False, balc=[], logg=v.logg, quads=quads, vols=[a3, wr]))
DATA = dict(zone=[C.ZL, C.ZD], vm=C.VM, socle=SOCLE, fh=FH, variants=variants)
js = open(os.path.join(C.HERE, 'concepts3d.js'), encoding='utf-8').read()
js = js.replace("const state = { key: '3', view: 'iso' };", "const state = { key: '10', view: 'iso' };\n"
                "  M.skin = new THREE.MeshLambertMaterial({ color: 0xa8553f, side: THREE.DoubleSide });\n"
                "  M.dark = new THREE.MeshLambertMaterial({ color: 0x2a2420, side: THREE.DoubleSide });")
js = js.replace("const res = volume(grp, o, [M.wall, M.roof]);", "const res = volume(grp, o, [M.skin, M.skin]);")
js = js.replace("const cx = 34, cy = 4, dist = 118 /", "const cx = 30, cy = 6, dist = 84 /")
js = js.replace("else { addLabel('+' + fmt(o.r0)", "else { if (!o.nol) addLabel('+' + fmt(o.r0)")
assert 'M.skin, M.skin' in js and 'dist = 84' in js and 'if (!o.nol)' in js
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
title = 'Kaagvere peahoone: 10 ühikut ja 10 → 20 ühikut'
search = ('Kaagvere mõisa peahoone lahenduse 7C kaks varianti: A 10 ühikut (torniosa 2 korrust) ja B 10 ametlikku ühikut, mis on ette valmistatud 20-ks jagamiseks (torniosa 3 korrust). '
          'Langev hari seotud torniosaga, jõe poole terrassid ja klaaspinnad, katuseterrassid; vaated, katuseplaanid, ühikute tabelid, mahumudel, võrdlus.')
html = ('<!DOCTYPE html>\n<html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title>\n<meta name="claude:search" content="%s">\n%s<style>%s\nh3{margin-top:6px}a{color:var(--accent)}</style></head>\n<body><main>'
        '<header><span class="eyebrow">Kaagvere mõis · Mõisaköögi tee 7 · lahenduse 7C arendus 14.12.2026</span><h1>%s</h1>'
        '<p class="lead">Kaks varianti samast kujust: A on 10 ühikut, B on 10 ametlikku ühikut, mille saab hiljem jagada 20-ks.</p></header>%s</main>%s</body></html>'
        % (title, search, C.FONTS, C.CSS, title, body, tail))
open(os.path.join(C.HERE, 'out', '12-variandid-10-ja-20.html'), 'w', encoding='utf-8').write(html)
for v in V:
    print(v.key, 'foot %.1f ridge %.2f wing %.2f>%.2f e %.2f>%.2f share %.1f BTA %.0f net %.0f off %d pot %d min %.1f' % (v.foot, v.ridge, v.wing.r0, v.wing.r1, v.wing.e0, v.wing.e1, v.share, v.bta, v.net, v.official, v.potential, v.smallest))
    print('  tower', [round(t['net']) for t in v.tower], 'bays', [(round(b['ground']), round(b['upper']), round(b['f'], 2), b['cut'], b['lg']) for b in v.bays])
