# -*- coding: utf-8 -*-
"""Kaagvere: vana keldri kasutamine panipaikadeks (torniosa all) ja kümme uut fassaadilahendust (F4-F13) variandi B jõepoolsel vaatel."""
import os, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import concepts as C
    import round6 as R6
    import round7 as R7
from concepts import n, KT, tbl
from round7 import rect, txt, area, CORE, EXT, TX0, TX1, TY0, TY1, IX0, IX1, IY0, IY1, INK, WALLC
VA, VB = R7.V

# ---------- kelder torniosa all: ristkülikud koordinaatidest ----------
CW, CD = 1.2, 2.75                                        # koridori laius, panipaiga sügavus
yA0, yA1 = CORE[3], CORE[3] + CW                          # koridor A trepikoja ees
yR1 = yA1 + CD                                            # 1. panipaigarea põhjaserv
yB1 = yR1 + CW                                            # koridor B
assert abs(yB1 + CD - IY1) < 1e-6, (yB1 + CD, IY1)
K = dict(
    corA=(IX0, yA0, IX1, yA1), link=(IX0, yA1, IX0 + CW, yR1), corB=(IX0, yR1, IX1, yB1),
    row1=(IX0 + CW, yA1, IX1, yR1), row2=(IX0, yB1, IX1, IY1),
    tech=(IX0, IY0, CORE[0], CORE[3]), se=(CORE[2], IY0, IX1, CORE[3]), core=CORE)
INT = (IX0, IY0, IX1, IY1)
assert abs(sum(area(r) for r in K.values()) - area(INT)) < 1e-6
SE_CELL = (CORE[2], IY0, CORE[2] + 1.1, CORE[3])
SE_REST = (CORE[2] + 1.1, IY0, IX1, CORE[3])
N1, N2 = 9, 10                                            # panipaiku reas (variant B, 20 ühikut)
c1 = area(K['row1']) / N1
c2 = area(K['row2']) / N2
STORE_B = [c1] * N1 + [c2] * N2 + [area(SE_CELL)]
assert len(STORE_B) == 20
STORE_A = [area(K['row1']) / 5, area(K['row2']) / 5]      # variant A: 5 + 5 suuremat
CEL_GROSS = (TX1 - TX0) * (TY1 - TY0)
cor = area(K['corA']) + area(K['link']) + area(K['corB'])


def cellar(nb1, nb2, label):
    W, H = 24.0, 20.0
    X = lambda x: x + 4.0
    Y = lambda y: 19.0 - y
    o = [R7.SVG % (W, H, int(W * 5)), '<rect width="%s" height="%s" fill="#fbfaf6"/>' % (W, H),
         '<defs><pattern id="old" width="0.6" height="0.6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="0.6" height="0.6" fill="#b9a48c"/><line x1="0" y1="0" x2="0" y2="0.6" stroke="#6b4a2f" stroke-width="0.12"/></pattern></defs>']
    o.append(rect((TX0, TY0, TX1, TY1), X, Y, 'fill="url(#old)" stroke="%s" stroke-width="0.08"' % INK))
    o.append(rect(INT, X, Y, 'fill="#f4f1ea"'))
    o.append(rect(K['core'], X, Y, 'fill="#d9dde3" stroke="%s" stroke-width="0.08"' % INK))
    o.append(txt(X(7.8), Y(6.7), 'trepp ja lift', 0.5))
    o.append(txt(X(7.8), Y(6.0), n(area(CORE), 1) + ' m²', 0.45, '#555'))
    for k in ('corA', 'link', 'corB'):
        o.append(rect(K[k], X, Y, 'fill="#fff" stroke="#999" stroke-width="0.03"'))
    o.append(txt(X(8.4), Y(yA0 + 0.42), 'koridor %s m²' % n(cor, 1), 0.45, '#555'))
    for (r, nb, hue) in ((K['row1'], nb1, '#e8d4a8'), (K['row2'], nb2, '#cfe0c0')):
        w = (r[2] - r[0]) / nb
        for i in range(nb):
            c = (r[0] + i * w, r[1], r[0] + (i + 1) * w, r[3])
            o.append(rect(c, X, Y, 'fill="%s" stroke="%s" stroke-width="0.05"' % (hue, INK)))
            o.append(txt(X((c[0] + c[2]) / 2), Y((c[1] + c[3]) / 2 - 0.15), n(area(c), 1), 0.42 if nb > 5 else 0.55))
    o.append(rect(K['tech'], X, Y, 'fill="#c9d6ea" stroke="%s" stroke-width="0.05"' % INK))
    o.append(txt(X((IX0 + CORE[0]) / 2), Y(6.8), 'tehnoruum', 0.5))
    o.append(txt(X((IX0 + CORE[0]) / 2), Y(6.1), n(area(K['tech']), 1) + ' m²', 0.45, '#555'))
    if nb1 > 5:
        o.append(rect(SE_CELL, X, Y, 'fill="#e8d4a8" stroke="%s" stroke-width="0.05"' % INK))
        o.append(txt(X(CORE[2] + 0.55), Y(6.4), n(area(SE_CELL), 1), 0.42))
        o.append(rect(SE_REST, X, Y, 'fill="#e6e1f0" stroke="%s" stroke-width="0.05"' % INK))
        o.append(txt(X((SE_REST[0] + SE_REST[2]) / 2), Y(6.8), 'kärud', 0.5))
        o.append(txt(X((SE_REST[0] + SE_REST[2]) / 2), Y(6.1), n(area(SE_REST), 1) + ' m²', 0.45, '#555'))
    else:
        o.append(rect(K['se'], X, Y, 'fill="#e6e1f0" stroke="%s" stroke-width="0.05"' % INK))
        o.append(txt(X((CORE[2] + IX1) / 2), Y(6.8), 'kärud, rattad', 0.48))
        o.append(txt(X((CORE[2] + IX1) / 2), Y(6.1), n(area(K['se']), 1) + ' m²', 0.45, '#555'))
    o.append(txt(X(7.8), Y(TY1 + 0.5), 'jõgi (põhi)', 0.5, '#2f5d50'))
    o.append(txt(X(7.8), Y(TY0 - 1.0), 'esiväljak (lõuna)', 0.5, '#2f5d50'))
    o.append(txt(X(TX1 + 0.4), Y(11.0), 'tiib → ida', 0.5, '#555', '500', 'start'))
    o.append(txt(X(TX1 + 0.4), Y(10.2), '(keldrita)', 0.45, '#555', '500', 'start'))
    o.append(txt(0.4, 0.9, 'Kelder torniosa all, 1:200. %s' % label, 0.6, INK, '600', 'start'))
    # mõõtkavajoon 5 m ja põhjanool
    o.append('<line x1="1" y1="19.2" x2="6" y2="19.2" stroke="%s" stroke-width="0.1"/>' % INK)
    for i in range(6):
        o.append('<line x1="%s" y1="19.0" x2="%s" y2="19.4" stroke="%s" stroke-width="0.06"/>' % (1 + i, 1 + i, INK))
    o.append(txt(3.5, 18.7, '5 m', 0.45))
    o.append('<path d="M21.5 4.2 L21.5 2.2 M21.1 2.9 L21.5 2.2 L21.9 2.9" stroke="%s" stroke-width="0.1" fill="none"/>' % INK)
    o.append(txt(21.5, 1.9, 'N', 0.6))
    o.append(txt(X(7.8), Y(TY0 - 0.5) + 0.0, '%s × %s m' % (n(TX1 - TX0, 1), n(TY1 - TY0, 1)), 0.45, '#555'))
    return ''.join(o) + '</svg>'


# ---------- fassaadid ----------
def pat(pid, fill, kind, lc):
    if kind == 'h':
        body, w, h = '<line x1="0" y1="0" x2="0.5" y2="0" stroke="%s" stroke-width="0.06"/>' % lc, 0.5, 0.5
    elif kind == 'v':
        body, w, h = '<line x1="0" y1="0" x2="0" y2="0.5" stroke="%s" stroke-width="0.05"/>' % lc, 0.22, 0.5
    elif kind == 'vw':
        body, w, h = '<line x1="0" y1="0" x2="0" y2="0.5" stroke="%s" stroke-width="0.07"/>' % lc, 0.6, 0.5
    elif kind == 'slat':
        body, w, h = '<rect x="0" y="0" width="0.14" height="0.5" fill="%s"/>' % lc, 0.28, 0.5
    elif kind == 'brick':
        body = ('<path d="M0 0H0.6M0 0.15H0.6M0 0.3H0.6M0.3 0V0.15M0 0.15V0.3M0.6 0.15V0.3" stroke="%s" stroke-width="0.03" fill="none"/>' % lc)
        w, h = 0.6, 0.3
    elif kind == 'relief':
        body = ('<path d="M0 0H0.6M0 0.15H0.6M0 0.3H0.6M0.3 0V0.15M0 0.15V0.3" stroke="%s" stroke-width="0.03" fill="none"/><rect x="0.32" y="0.02" width="0.26" height="0.11" fill="%s" fill-opacity=".55"/>' % (lc, lc))
        w, h = 0.6, 0.3
    elif kind == 'panel':
        body, w, h = '<path d="M0 0H1.2M0 0V3.1" stroke="%s" stroke-width="0.04" fill="none"/>' % lc, 1.2, 3.1
    else:
        body, w, h = '', 1, 1
    return '<pattern id="%s" width="%s" height="%s" patternUnits="userSpaceOnUse"><rect width="%s" height="%s" fill="%s"/>%s</pattern>' % (pid, w, h, w, h, fill, body)


def facade(v, f):
    s = R6.elev(v, 'N')
    pid = 'q' + f['key']
    defs = '<defs>' + pat(pid + 'w', f['wall'], f['wk'], f['wl']) + pat(pid + 'r', f['roof'], f['rk'], f['rl']) + '</defs>'
    assert 'fill="%s"' % R6.R4.SKIN in s and 'fill="%s"' % C.ROOF in s and 'fill="#2a2420"' in s
    s = s.replace('fill="%s"' % R6.R4.SKIN, 'fill="url(#%sw)"' % pid).replace('fill="%s"' % C.ROOF, 'fill="url(#%sr)"' % pid)
    s = s.replace('fill="#2a2420"', 'fill="%s"' % f['cut']).replace('stroke="%s"' % C.ROOF, 'stroke="%s"' % f['roof']).replace('u 35 m lõuna pool', 'kagus')
    i = s.index('>') + 1
    return s[:i] + defs + s[i:]


A = lambda url, t: '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, t)
FAC = [
    dict(key='F4', name='Tume keraamiline katusekivi katusel ja seinal', wall='#3d4043', roof='#36393c', wk='h', wl='#5a5e62', rk='h', rl='#55595d', cut='#b98a5a',
         txt='Antratsiithall savikivi katab katuse ja jookseb samas reas seinale; lodžade ja terrassilõigete palged on õlitatud puit. See on Teie „katus jookseb seinaks“ kõige otsesem ehitatud kuju Eestis.',
         ref='Tallinn, Klaussoni kommivabriku uus kolmekorruseline elamu: ' + A('https://www.wienerberger.ee/inspiratsioon/klaussoni-kommivabrik-vanast-tehasest-moodsateks-kodudeks.html', 'Arhitektuuribüroo Luhse ja Tuhal (Ra Luhse), 2020') + '; katus ja fassaad tumehallist keraamilisest katusekivist.',
         cost='kallis', mka='Naturaalne materjal, ühtne maht. Tume toon on mõisapargis võõram kui punane savikivi.'),
    dict(key='F5', name='Hele L-profiili fassaadikivi, katus samast kivist', wall='#b8a48e', roof='#a8937c', wk='h', wl='#8e7b66', rk='h', rl='#806e5a', cut='#3a332d',
         txt='Sama põhimõte heledas liivakarva toonis: lame L-profiiliga savikivi seinal ja katusel annab sileda, peaaegu laudisetaolise rütmi. Lõiked on tumedad, piirded metallist.',
         ref='Tallinn, Kopli 2, Kaamose Elu Maja: ' + A('https://www.wienerberger.ee/inspiratsioon/intervjuu-tomomi-hayashiga-kaamose-elu-maja-arhitektuurse-lahenduse-autoriga.html', 'HGA (Tomomi Hayashi), 2025') + '; nurgamahu fassaadil L-profiili katuse- ja fassaadikivi. Sama büroo Krulli „Kolmik“ (Volta 1b/1c) kasutab fassaadil katusekive, kuid on alles ehitamisel.',
         cost='kallis', mka='Hele kivi on lähedal valitsejamaja krohvile; toon tuleb kohapeal proovida.'),
    dict(key='F6', name='Klinkertellis mustrilaotises, kivikatus', wall='#8f4f3a', roof='#7c4433', wk='relief', wl='#5e3023', rk='h', rl='#5e3023', cut='#2a2420',
         txt='Sein on klinkertellisest, kus iga teine kivi on reast väljas, nii et pind varjutab päeva jooksul eri moodi. Katus on samatooniline savikivi; räästas on peidetud.',
         ref='Tallinn, Tartu mnt 52 korterelamu T52: ' + A('https://arhitektuuripreemiad.ee/objekt/korterelamu-t52', 'Martin Aunin, Marti Kahu, Margid Saar, 2017') + '; klinkertellisplaadist vooder erilahendusega laotises (Kultuurkapitali preemia nominent 2018).',
         cost='keskmine', mka='T52-l on tellisplaat betoonelemendil. ET keelab matkivad materjalid: siin peaks olema päris tellis või tuleb plaat MKA-ga kokku leppida.'),
    dict(key='F7', name='Tumepunane tellis, suured terasraamis aknad', wall='#7a3b30', roof='#3a3d40', wk='brick', wl='#552821', rk='vw', rl='#585c60', cut='#1f2327',
         txt='Sile tumepunane tellissein, katusel tume valtsplekk. Jõepoolsed avad on tehaseakna jaotusega terasraamis, lõiked ja piirded mustast terasest.',
         ref='Tallinn, Volta kvartali elamud: ' + A('https://koko.ee/projects/architecture/2021-volta-quarter-position-7-8', 'KOKO arhitektid (Raivo Kotov jt), 2023') + '; tellis, klaas ja metall, aknad tehaseakende eeskujul.',
         cost='keskmine', mka='Tööstuslik keel sobib Kalamajja; mõisapargis võib mõjuda võõralt. Katus ja sein ei ole sama materjal.'),
    dict(key='F8', name='Hallinev termomänd seinal ja katusel', wall='#a79f93', roof='#9a9287', wk='v', wl='#857d72', rk='v', rl='#7a7268', cut='#5d4a38',
         txt='Kitsas püstine termomännist laudis, õlitamata, nii et see hallineb pargi puutüvede tooni. Sama liist jätkub katusel valtspleki peal, räästajoont ei ole.',
         ref='Paide riigigümnaasiumi juurdeehitus ajaloolise koolimaja kõrval: ' + A('https://thermory.com/case-studies/paide-state-high-school-by-salto-architects', 'Salto (Ralf Lõoke, Maarja Kask, Helina Lass, Ragnar Põllukivi), 2021') + '; eri kaldega katused, õlitamata termomänd. Katusel samast puidust: väikemaja ' + A('https://thermory.com/case-studies/small-house-piil-arsenit', 'Piil, Arsenit, 2023') + '.',
         cost='keskmine', mka='Paides valiti puit just selleks, et uus maht ei võistleks ajaloolise tellishoonega. Puitkate katusel on korterelamu mõõdus Eestis katsetamata.'),
    dict(key='F9', name='Õlitatud termosaar, terrassid samast puidust', wall='#7b5a3e', roof='#4a4038', wk='v', wl='#5c4029', rk='vw', rl='#6a5e54', cut='#c9a77c',
         txt='Soe pruun kitsas püstlaudis; terrasside ja lodžade põrand, lagi ja piire on samast lauast, nii et lõige mõjub välja uuristatuna. Katus tume valtsplekk.',
         ref='Maidla mõisakompleksi maal, Maidla Nature Villa: ' + A('https://thermory.com/case-studies/maidla-nature-resort', 'b210 (Mari Hunt), 2020') + '; termosaar fassaadil, terrassil ja astmetel, peidetud kinnitusega.',
         cost='kallis', mka='Ainus leitud eeskuju, mis seisab mõisaansamblis. Pruun toon püsib ainult regulaarse õlitamisega.'),
    dict(key='F10', name='Tume õlitatud puit ja klaas vahelduva rütmiga', wall='#3b332d', roof='#35302b', wk='slat', wl='#2a2420', rk='vw', rl='#544c45', cut='#8fa7b3',
         txt='Tumedaks õlitatud termomänni ribid; ribi ja klaasi vahekord muutub piki maja, torniosa juures tihedam ja ida poole hõredam, mis rõhutab langevat harja.',
         ref='Rakvere riigigümnaasium pargi ja väljaku vahel: ' + A('https://thermory.com/case-studies/rakvere-state-upper-secondary-school-salto-architects', 'Salto, 2022') + '; tumedaks õlitatud termomänd ja järk-järgult muutuva suurusega klaaspinnad. Allika järgi valiti mänd saare asemel eelarve pärast.',
         cost='keskmine', mka='Palju klaasi jõe poole vastab Teie soovile; MKA jaoks võib klaasi osakaal olla liiga suur.'),
    dict(key='F11', name='Peitsitud puit, lodžade ees puidust lükandrestid', wall='#6b6f5e', roof='#3c3f3a', wk='v', wl='#4e5245', rk='vw', rl='#5a5e57', cut='#a9ad98',
         txt='Hallikasroheliseks peitsitud laudis; iga lodža ees on puitribidest lükandpaneel, mille elanik lükkab ette või eest ära. Suletuna on maja üks sile maht, avatuna tekivad sügavad varjud.',
         ref='Tartu, Vallikraavi 5 elamu: ' + A('https://ajakirimaja.ee/vallikraavi-elavad-hinged', 'Arhitektuuriklubi (Kaido Kepp, Tõnis Taru), 2022') + '; peitsitud puit, kõigil korteritel vähemalt 15 m² lodža, mida saab puitžalusiist lükanditega sulgeda.',
         cost='keskmine', mka='Lahendab otse variandi 7A mure, et lodžad on pimedad augud. Tartu muinsuskaitsealal juba kooskõlastatud võte.'),
    dict(key='F12', name='Krohv ja vask: torniosa viil vasest', wall='#d8d2c4', roof='#7d5a3c', wk='plain', wl='#d8d2c4', rk='vw', rl='#5f4630', cut='#7d5a3c',
         txt='Sile hele mineraalkrohv nagu mõisaansambli hoonetel; katus ning terrassilõigete palged on vasest, mis tumeneb pruuniks ja hiljem roheliseks.',
         ref='Tartu kaubamaja kvartal „Kvartal“: ' + A('https://archello.com/project/tartu-department-building-kvartal', 'Kadarik Tüür Arhitektid, 2015') + '; nurgamahtudel betoon, tellis, puit ja vaskpaneelid. Krohvitud uue korterelamu eeskuju ma Eestist allikaga ei leidnud.',
         cost='kallis', mka='Krohv on mõisale kõige omasem, kuid katus ei jookse seinaks. Vask on kallis ja vargusohtlik.'),
    dict(key='F13', name='Tsementkiudplaat ja puit', wall='#e4e2dc', roof='#4b4e52', wk='panel', wl='#a9a8a2', rk='vw', rl='#6a6d71', cut='#b98a5a',
         txt='Valge massvärvitud tsementkiudplaat suurte tahvlitena, katus tumehall plekk, lõiked ja rõdude tagaseinad puitlaudisest.',
         ref='Tallinn, Kalma 4–14, Kotzebue Park: ' + A('https://www.swisspearl.com/ee/news/kozebue-park', 'Ülo Peil (Arhitektibüroo Peil)') + '; valge ja tumehall tsementkiudplaat koos puitlaudisega. Valmimisaastat allikas ei anna.',
         cost='odav', mka='Kõige odavam ja hooldusvabam, kuid ET p 5.3.5 nõuab naturaalseid materjale: plaat on tehismaterjal ja siin kõige suurema riskiga.'),
]
assert len(FAC) == 10

# ---------- leht ----------
body = ('<div class="note"><b>Mis sellel lehel on.</b> (1) Mida ET fotodel vana keldri kohta näha on ja kuidas see panipaikadeks sobib, koos torniosa keldri plaaniga. (2) Kümme uut välisviimistlust (F4–F13) lisaks eelmise lehe kolmele, '
        'kõik joonistatud variandi B jõepoolsele vaatele ja igaüks Eestis ehitatud eeskujuga.</div>'
        '<div class="note" style="border-left-color:var(--bad);background:var(--bad-bg)"><b style="color:var(--bad)">Enne kui keldriga arvestada.</b> '
        'ET p 5.1.5 nõuab, et vundamendi ja keldri kohta selgitataks täiendavate uuringutega välja algupärase peahoone säilinud väärtuslikud maa-alused konstruktsioonid ja nähtaks ette nende säilitamise tingimused. '
        'Seega ei otsusta keldri saatust Teie ega arhitekt üksi: mõisaaegsed müürid võib MKA nõuda säilitada, aga võib ka keelata neisse uusi avasid ja koormusi. Uuring tuleb tellida enne projekti.</div>')

body += ('<section id="kelder"><h2>Vana kelder panipaikadeks</h2>'
         '<h3>Mida ET fotod näitavad</h3><ul>'
         '<li><b>Pilt 6</b> (vaade idast läände): keldri vaheseinad on punasest tellisest, osal on krohv ja värv alles, ehk ruumid olid kasutuses. Müüride pealsed on lammutamisel murtud umbes maapinna kõrguselt ja on ebatasased.</li>'
         '<li><b>Pilt 7 ja 8</b> (vaade põhjast lõunasse): läänepoolsetes müürides on maakivi ja tellis segamini, sees on avad ja nišid. Põrandal on osalt betoon, osalt lammutusrusu.</li>'
         '<li>ET tekst: „Lammutatud koolihoonest säilitati esialgu keldri müürid, millest osa on mõisaaegsed. Vanemad maakividest müürid on lääneosas.“</li>'
         '<li>Müüride kõrgus on fotolt hinnates 1,5–2 m; mõõtu ega keldri plaani ET-s ei ole ' + KT + '.</li></ul>'
         '<h3>Mida see lahenduse jaoks tähendab</h3><ul>'
         '<li><b>Vanemad müürid on lääneosas ehk torniosa all.</b> See sobib: torniosas on trepikoda ja lift, mis saavad keldrisse ulatuda. Tiiva alla ma keldrit ei näe, sest seal on iga boks oma uksega ja ühist treppi ei ole.</li>'
         '<li><b>Uus maja ei saa vanadele müüridele toetuda ilma uuringuta.</b> Fotodel on müürid murtud ja eri materjalist; nende kandevõime ja vundamendi sügavus on teadmata. Realistlik lahendus on uus kandekonstruktsioon '
         '(lintvundament või vaiad vanade müüride kõrval või vahel) ja vanad müürid jäävad keldri nähtavaks, mittekandvaks seinaks. See on kallim kui tühjale platsile ehitamine, mitte odavam.</li>'
         '<li><b>Vana jalajälg on palju suurem kui uus maja</b> (1 443 m² vastu u 400 m²). Müürid, mis jäävad uue maja alt välja, tuleb kas konserveerida ja täita või jätta madalate tugimüüridena terrasside ja aia osaks. '
         'Viimane aitaks täita MKA nõuet, et hoonestus markeeriks ajaloolist peahoonet.</li>'
         '<li><b>Vana keldri seinte asukoht ei pruugi uue plaaniga klappida.</b> Allolev plaan on joonistatud uue torniosa mõõtu (%s × %s m); pärast mõõdistust tuleb torniosa tõenäoliselt nihutada või selle mõõtu muuta, et välisseinad langeksid vanadele müüridele ' % (n(TX1 - TX0, 1), n(TY1 - TY0, 1)) + KT + '.</li>'
         '<li><b>Niiskus.</b> Maakivimüür ilma hüdroisolatsioonita jõe lähedal on niiske; panipaigad vajavad ventilatsiooni ja drenaaži ' + KT + '.</li></ul>')
rowsB = [['Panipaigad, 1. rida', '%d' % N1, n(c1, 1), n(area(K['row1']), 1)], ['Panipaigad, 2. rida', '%d' % N2, n(c2, 1), n(area(K['row2']), 1)], ['Panipaik trepikoja kõrval', '1', n(area(SE_CELL), 1), n(area(SE_CELL), 1)],
         ['<b>Panipaiku kokku</b>', '<b>20</b>', '', '<b>%s</b>' % n(sum(STORE_B), 1)], ['Kärud', '', '', n(area(SE_REST), 1)], ['Tehnoruum (soojasõlm, elekter, vesi)', '', '', n(area(K['tech']), 1)],
         ['Koridorid', '', '', n(cor, 1)], ['Trepp ja lift', '', '', n(area(CORE), 1)], ['<b>Keldri sisepind</b>', '', '', '<b>%s</b>' % n(area(INT), 1)], ['Keldri pind välisseintega', '', '', n(CEL_GROSS, 1)]]
rowsA = [['Panipaigad, 1. rida', '5', n(STORE_A[0], 1), n(area(K['row1']), 1)], ['Panipaigad, 2. rida', '5', n(STORE_A[1], 1), n(area(K['row2']), 1)],
         ['<b>Panipaiku kokku</b>', '<b>10</b>', '', '<b>%s</b>' % n(area(K['row1']) + area(K['row2']), 1)], ['Kärud ja rattad', '', '', n(area(K['se']), 1)], ['Tehnoruum', '', '', n(area(K['tech']), 1)],
         ['Koridorid', '', '', n(cor, 1)], ['Trepp ja lift', '', '', n(area(CORE), 1)], ['<b>Keldri sisepind</b>', '', '', '<b>%s</b>' % n(area(INT), 1)]]
body += ('<h3>Keldri plaan</h3><p>Kelder on ainult torniosa all ja mõlemas variandis sama kujuga; erineb panipaikade arv. Vaheseinad on võrkseinad ja nende paksust ei ole arvestatud. Viirutatud välissein on vana müür, kui uuring seda lubab, muidu uus ' + KT + '. '
         'Ehitisealust pinda kelder ei muuda, sest see jääb hoone alla.</p>'
         '<div class="grid"><div class="card"><div class="sheet">%s</div>%s</div><div class="card"><div class="sheet">%s</div>%s</div></div>'
         % (cellar(N1, N2, 'Variant B: 20 panipaika'), tbl(['Variant B', 'tk', 'm²/tk', 'm²'], rowsB, (1, 2, 3)), cellar(5, 5, 'Variant A: 10 panipaika'), tbl(['Variant A', 'tk', 'm²/tk', 'm²'], rowsA, (1, 2, 3))))
body += ('<h3>Mida see eelmisel lehel muudab</h3><ul>'
         '<li>Tehnoruum tuleb keldrisse (%s m²) ja torniosa esimese korruse korterist ei pea selleks pinda võtma.</li>'
         '<li>Varjualuse tagaseina äärne 1,5 m riba ei pea enam panipaiku mahutama; sinna jäävad jalgrattad ja prügi. Varjualust võib selle võrra kitsamaks teha, kuid autokohti see juurde ei anna (%d kohta).</li>'
         '<li>B-s on panipaik %s m² korteri kohta. See on väike; kui pärast jagamist jääb 10 ühikut, saab iga ühik kaks kõrvuti panipaika.</li>'
         '<li>Keldrisse viib lift, nii et panipaigad on ligipääsetavad; tiiva boksidest tuleb keldrisse minna õue kaudu torniosa ukse juurde.</li></ul></section>'
         % (n(area(K['tech']), 1), R7.CP_N, n(c1, 1)))

body += ('<section id="fassaadid"><h2>Kümme uut välisviimistlust</h2>'
         '<p>Kõik on joonistatud samale mahule (variant B, vaade jõe poolt), et võrrelda saaks ainult materjali. Joonis näitab tooni ja jaotust, mitte detaili. '
         'Eeskujude arhitekt, koht ja aasta on võetud lingitud lehtedelt; fotosid ma ei vaadanud, kirjeldus tuleb allika tekstist. „Hind“ on minu järjestus (odav, keskmine, kallis), mitte kalkulatsioon ' + KT + '.</p>')
for f in FAC:
    body += ('<h3>%s. %s</h3><div class="sheet">%s</div><div class="grid"><div class="card"><p>%s</p><p><b>Eeskuju Eestis.</b> %s</p></div>'
             '<div class="card"><p><b>Hind:</b> %s.</p><p><b>MKA silmis.</b> %s</p></div></div>' % (f['key'], f['name'], facade(VB, f), f['txt'], f['ref'], f['cost'], f['mka']))
cmp = [[f['key'], f['name'], f['cost'], 'jah' if f['key'] in ('F4', 'F5', 'F8') else ('osaliselt' if f['key'] in ('F6', 'F10') else 'ei')] for f in FAC]
body += ('<h3>Võrdlus</h3>%s'
         '<p><b>Soovitus.</b> Teie soovile „katus jookseb seinaks sama materjaliga“ vastavad päriselt ainult F4, F5 ja F8. Neist soovitan F5 (hele kivi) või eelmise lehe F1 (punane savikivi): mõlemal on nüüd Tallinnas ehitatud eeskuju, materjal on naturaalne ja hooldust ei vaja. '
         'Kui lodžad tunduvad liiga tumedad, lisage F11 lükandrestid ükskõik millisele neist; see on võte, mitte eraldi materjal. F13 ei soovita: see on odavaim, kuid ET materjalinõudega kõige suuremas vastuolus.</p>'
         '<p><b>Mida ma ei leidnud.</b> Paekivist või dolomiidist fassaadiga uut korterelamut, lubikrohviga uut elamut ja puitsindliga suuremat hoonet ma Eestist allikaga ei leidnud. '
         'Puitsindli kohta ütleb <a href="https://ojs.utlib.ee/index.php/SV/article/view/26186" target="_blank" rel="noopener">Leele Välja uurimus (Studia Vernacula 17, 2025)</a>, et Eestis piirdub see seni eramute ja abihoonetega. Viis kümnest lahendusest on puit, sest sellised on Eesti ehitatud näited.</p></section>'
         % tbl(['Nr', 'Lahendus', 'Hind', 'Katus ja sein sama materjal'], cmp))
body += ('<section><h2>Mis on kontrollimata</h2><ul>'
         '<li>Keldri müüride ulatus, kõrgus, seisukord ja asukoht uue maja suhtes; ET-s on ainult neli fotot ja üks lause ' + KT + '.</li>'
         '<li>Kas MKA lubab vanadesse müüridesse avasid ja uue maja nende peale või kõrvale ' + KT + '.</li>'
         '<li>Kehtiv ET versioon ja MKA 11.12.2026 kiri on endiselt puudu.</li>'
         '<li>Fassaadieeskujude fotosid ei ole vaadatud; Kotzebue Pargi valmimisaasta puudub; hinnajärjestus on hinnang ' + KT + '.</li>'
         '<li>Kas panipaiga suurusele on nõue (ÜP või ehitusnorm) ' + KT + '.</li></ul></section>')

title = 'Kaagvere peahoone: vana kelder ja kümme fassaadilahendust'
search = ('Kaagvere mõisa peahoone: lammutatud koolimaja keldrimüüride kasutamine panipaikadeks (torniosa keldri plaan 1:200, 10 või 20 panipaika, tehnoruum) ja kümme välisviimistlust F4–F13 Eestis ehitatud eeskujudega.')
html = ('<!DOCTYPE html>\n<html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title>\n<meta name="claude:search" content="%s">\n%s<style>%s\nh3{margin-top:14px}a{color:var(--accent)}.sheet{overflow-x:auto;margin-bottom:10px}</style></head>\n<body><main>'
        '<header><span class="eyebrow">Kaagvere mõis · Mõisaköögi tee 7 · eskiis 14.12.2026</span><h1>%s</h1>'
        '<p class="lead">Panipaigad vanas keldris ja kümme uut fassaadi variandi B mahul.</p></header>%s</main></body></html>'
        % (title, search, C.FONTS, C.CSS, title, body))
open(os.path.join(C.HERE, 'out', '14-kelder-ja-fassaadid.html'), 'w', encoding='utf-8').write(html)
print('interior %.2f gross %.2f cor %.2f tech %.2f se %.2f core %.2f' % (area(INT), CEL_GROSS, cor, area(K['tech']), area(K['se']), area(CORE)))
print('B cells', round(c1, 2), round(c2, 2), round(area(SE_CELL), 2), 'sum', round(sum(STORE_B), 2), 'A cells', [round(x, 2) for x in STORE_A])
