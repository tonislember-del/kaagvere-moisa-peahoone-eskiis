# -*- coding: utf-8 -*-
"""Kaagvere: viis fassaadilahendust Golden Gate'i ja Rotermanni kvartali põhimõttel (vana kivi all, uus materjal peal), variandi B jõepoolsel vaatel."""
import os, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import concepts as C
    import round6 as R6
    import round8 as R8
from concepts import n, KT, tbl, SOCLE
R4 = R6.R4
VB = R8.VB
FL = R6.FL
XN = lambda x: R4.XMAX - x                                 # vaade jõe poolt: ida vasakul
YH = lambda h: R4.HTOP - h
A = R8.A
STONE = ('<pattern id="%s" width="1.1" height="0.7" patternUnits="userSpaceOnUse"><rect width="1.1" height="0.7" fill="%s"/>'
         '<path d="M0 0H1.1M0 0.35H1.1M0.45 0V0.35M0.9 0.35V0.7M0.2 0.35V0.7" stroke="%s" stroke-width="0.04" fill="none"/></pattern>')


def facade(f):
    s = R6.elev(VB, 'N')
    q = 'g' + f['key']
    d = [R8.pat(q + 'u', f['up'], f['uk'], f['ul']), STONE % (q + 's', f['stone'], f['sl']), R8.pat(q + 'r', f['roof'], f['rk'], f['rl'])]
    zone = ['<rect x="-50" y="-20" width="300" height="100" fill="url(#%su)"/>' % q,
            '<rect x="-50" y="%.2f" width="300" height="%.2f" fill="url(#%ss)"/>' % (YH(f['h']), f['h'] + 5, q, )]
    if f.get('tower'):                                     # torniosa üleni kivist
        zone.append('<rect x="%.2f" y="-20" width="%.2f" height="100" fill="url(#%ss)"/>' % (XN(R8.TX1), R8.TX1 - R8.TX0, q))
    d.append('<pattern id="%sw" x="-50" y="-20" width="300" height="100" patternUnits="userSpaceOnUse"><g transform="translate(50,20)">%s</g></pattern>' % (q, ''.join(zone)))
    assert 'fill="%s"' % R4.SKIN in s and 'fill="%s"' % C.ROOF in s
    s = s.replace('fill="%s"' % R4.SKIN, 'fill="url(#%sw)"' % q).replace('fill="%s"' % C.ROOF, 'fill="url(#%sr)"' % q)
    s = s.replace('fill="#2a2420"', 'fill="%s"' % f['cut']).replace('stroke="%s"' % C.ROOF, 'stroke="%s"' % f['roof']).replace('u 35 m lõuna pool', 'kagus')
    i = s.index('>') + 1
    return s[:i] + '<defs>' + ''.join(d) + '</defs>' + s[i:]


PL = SOCLE + 0.75                                          # kivisokli kõrgus maapinnast: sokkel ja aknalaua alune
G1F = FL[1]                                                # esimene korrus üleni kivist
FAC = [
    dict(key='G1', name='Vana kivi sokliks, corten-teras peal', h=PL, stone='#b5ab9c', sl='#7d7466', up='#9a4f2c', uk='panel', ul='#6e3519', roof='#7c4126', rk='vw', rl='#5e2f18', cut='#2a2420',
         txt='Keldrimüüride nähtav osa (maakivi ja paekivi) jääb u %s m kõrguseks sokliks. Selle peal on roostepruun corten-teras suurte tahvlitena; katus on sama tooni valtsplekk, nii et katus ja sein loevad ühe mahuna.' % n(PL, 1),
         ref='Rotermanni Vana ja Uus Jahuladu, Rotermanni 8: ' + A('https://www.hga.ee/projects/jahuladu', 'HGA (Hanno Grossschmidt, Tomomi Hayashi, Yoko Azukawa), 2006–2009') + '. Corten valiti, sest see sobib paekivimüüride, telliskaarte ja roostes metalliga. Kultuurkapitali aastapreemia 2009, Tallinna parim uushoone ajaloolises keskkonnas 2008.',
         cost='keskmine', mka='Kõige paremini põhjendatav: auhinnatud eeskuju muinsuskaitsealuste paekivihoonete vahel. Roostevesi määrib kivisoklit, kui veeninad on halvasti lahendatud.'),
    dict(key='G2', name='Vana kivi sokliks, pronksikarva metall peal', h=PL, stone='#b5ab9c', sl='#7d7466', up='#8a6a3f', uk='vw', ul='#6a4f2c', roof='#5c4830', rk='vw', rl='#463622', cut='#2f2a25',
         txt='Sama põhimõte, kuid ülaosa on pronkspruun anodeeritud metall püstise jaotusega. Kuldset tooni ma Kaagverre ei joonistanud: ET keelab erksad värvid.',
         ref='Golden Gate, Ahtri 6: ' + A('https://www.arhitekt11.ee/2025/08/03/golden-gate-on-soorumaa-triumfikaar', 'Arhitekt11 (Illimar Truverk, Sigrit Nasari, Patrick Parbo) ja Raivo Puusepp, 2025') + '. Uus fassaad on kuldne ja pronkspruun anodeeritud alumiiniumkomposiit; paekivi on seal säilitatud vana hoone, mille müürid „lõikavad majja sisse“ ja on uuest teadlikult eri joonel.',
         cost='keskmine', mka='Alumiiniumkomposiit on tehismaterjal ja ET p 5.3.5 vastu; siin peaks see olema päris pronks, messing või tsink, mis teeb lahenduse kalliks.'),
    dict(key='G3', name='Esimene korrus kivist, kerge ülaosa', h=G1F, stone='#c2b8a8', sl='#8a8072', up='#d9d6cf', uk='vw', ul='#b3b0a8', roof='#8f9396', rk='vw', rl='#6f7376', cut='#5d6266',
         txt='Kogu esimene korrus (kuni %s m) on paekivist müür suurte avadega jõe poole; ülemised korrused ja katus on heledast tsingist, mis istub kivile nagu eraldi maht.' % n(G1F, 2),
         ref='Roseni 7 laudsepatöökoda: ' + A('https://www.archiweb.cz/en/b/roseni-7-rekonstrukce-byvalych-truhlaren', 'KOKO (Andrus Kõresaar, Raivo Kotov, Jelena Grisjuk), 2009') + '. Madal paekivihoone sai peale kolm uut torni; Mies van der Rohe preemia finalist.',
         cost='kallis', mka='Kivikorrus markeerib ajaloolist peahoonet selgelt. Kaagveres ei ole seda kivikorrust alles: see tuleks uuesti laduda, mis on kallis ja võib mõjuda matkimisena.'),
    dict(key='G4', name='Torniosa üleni kivist, tiib cortenist', h=PL, tower=True, stone='#bdb3a3', sl='#857b6d', up='#9a4f2c', uk='panel', ul='#6e3519', roof='#6b3a24', rk='vw', rl='#522a18', cut='#2a2420',
         txt='Torniosa on täiskõrguses paekivist ja loeb „vana majana“; tiib on corten-terasest ja lõikab sellesse sisse. Kivisokkel jätkub tiiva all.',
         ref='Minu tuletis kahest eeskujust: Golden Gate’i „maja majas“ (paekivimüürid uue mahu sees) ja Jahulao corten paekivi kõrval. Uut täiskõrguses paekivifassaadiga elamut ma Eestist allikaga ei leidnud ' + KT + '.',
         cost='kallis', mka='Vastab kõige otsesemalt nõudele markeerida ajaloolist peahoonet, kuid uus paekivimüür kolme korruse kõrguses on kõige kallim sein ja katus ei jookse torniosal seinaks.'),
    dict(key='G5', name='Kivisokkel ja toorbetoon', h=PL, stone='#b5ab9c', sl='#7d7466', up='#bfbdb8', uk='panel', ul='#9a9892', roof='#55585b', rk='vw', rl='#3f4245', cut='#6b4a2f',
         txt='Vana kivi jääb sokliks, selle peal on laudisraketisega valatud helehall betoon; lõigete palged on puidust. Uus ja vana on selgelt eristatud ja detaile on vähe.',
         ref='Rotermanni viljaelevaator: ' + A('https://ajakirimaja.ee/rotermanni-kvartal-20-aastat-hiljem', 'KOKO, 2016') + '. Põhimõte oli eristada selgelt uusi ja vanu konstruktsioone ning eksponeerida ehedaid kivi- ja betoonpindu; Muinsuskaitseameti parima restaureeritud hoone preemia 2016.',
         cost='keskmine', mka='Aus ja naturaalne, kuid betoon mõisapargis on karm; langeva räästa ja katuselõigetega betoonsein nõuab väga täpset tööd.'),
]
body = ('<div class="note" style="border-left-color:var(--bad);background:var(--bad-bg)"><b style="color:var(--bad)">Parandus eeskuju kohta.</b> Golden Gate’i uus fassaad ei ole paekivist. See on kuldne ja pronkspruun anodeeritud alumiiniumkomposiit; paekivi on seal vana kaubajaama müürid, mis säilitati uue maja sees. '
        'Sama kehtib Rotermanni kvartalis: paekivi on vanadel hoonetel, uued mahud on cortenist, klaasist ja metallist. Kaagverre ülekantav ei ole seega „paekivifassaad“, vaid põhimõte: <b>vana kivi jääb nähtavale ja uus materjal seisab selle peal või kõrval, selgelt eristatuna</b>.</div>'
        '<div class="note"><b>Miks see Kaagverre sobib.</b> Teil on vana kivi olemas: ET järgi on lääneosas mõisaaegsed maakivimüürid. Kui uuring (ET p 5.1.5) lubab, tõusevad need maapinnast soklina välja ja uus maja seisab nende peal. '
        'See täidab ka MKA nõuet markeerida ajaloolist peahoonet. Kui müürid ei kõlba, tuleb sokkel uuest kivist laduda ja siis on see juba kujundusvõte, mitte säilitamine ' + KT + '.</div>'
        '<section><h2>Viis lahendust</h2><p>Kõik on joonistatud variandi B jõepoolsele vaatele. Kivi on hall mustriga ala; joonis näitab tooni ja jaotust, mitte detaili. Eeskujude andmed on lingitud lehtedelt, fotosid ma ei vaadanud.</p>')
for f in FAC:
    body += ('<h3>%s. %s</h3><div class="sheet">%s</div><div class="grid"><div class="card"><p>%s</p><p><b>Eeskuju.</b> %s</p></div>'
             '<div class="card"><p><b>Hind:</b> %s.</p><p><b>MKA silmis.</b> %s</p></div></div>' % (f['key'], f['name'], facade(f), f['txt'], f['ref'], f['cost'], f['mka']))
body += ('<h3>Võrdlus</h3>%s<p><b>Soovitus: G1.</b> Sellel on auhinnatud eeskuju just sellises olukorras (uus maht kaitsealuste kivihoonete kõrval), mõlemad materjalid on naturaalsed, katus ja sein on sama tooni ning corten ei vaja hooldust. '
         'G4 on kõige tugevam vastus MKA-le, kuid kõige kallim; seda tasub hoida tagavaraks, kui MKA peab G1 liiga tööstuslikuks. G2 kuldsel kujul Kaagveres läbi ei lähe.</p></section>'
         % tbl(['Nr', 'Lahendus', 'Kivi', 'Hind'], [[f['key'], f['name'], 'torniosa ja sokkel' if f.get('tower') else ('1. korrus' if f['h'] > 2 else 'sokkel u %s m' % n(PL, 1)), f['cost']] for f in FAC]))
body += ('<section><h2>Nõrgad kohad ja kontrollimata</h2><ul>'
         '<li><b>Kõik viis sõltuvad keldrimüüride uuringust.</b> Kas müürid ulatuvad maapinnast kõrgemale, kas nad on uue maja joonel ja kas MKA lubab neile peale ehitada, ei ole teada ' + KT + '.</li>'
         '<li><b>Eeskujud on linna tööstuskvartalist ja ärihooned.</b> Mõisapargis võib corten ja betoon mõjuda võõralt; elamu eeskuju selles keeles ma ei leidnud.</li>'
         '<li><b>Jõe poole on esimene korrus peaaegu üleni klaas</b>, nii et kivisoklit on seal näha vähe; kivi mõjub rohkem otstes ja esiväljaku poolel, mida sellel lehel joonistatud ei ole.</li>'
         '<li>Sokli kõrgus (%s m) on minu valik, mitte mõõdetud müürikõrgus; hinnajärjestus on hinnang ' % n(PL, 1) + KT + '.</li>'
         '<li>Kehtiv ET versioon ja MKA 11.12.2026 kiri on endiselt puudu.</li></ul></section>')
title = 'Kaagvere peahoone: viis fassaadi Golden Gate’i ja Rotermanni põhimõttel'
search = 'Kaagvere mõisa peahoone viis fassaadilahendust G1–G5: vana kivi sokliks ja uus materjal peal (corten, pronks, tsink, paekivi, betoon), eeskujud Golden Gate ja Rotermanni kvartal Tallinnas.'
html = ('<!DOCTYPE html>\n<html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title>\n<meta name="claude:search" content="%s">\n%s<style>%s\nh3{margin-top:14px}a{color:var(--accent)}.sheet{overflow-x:auto;margin-bottom:10px}</style></head>\n<body><main>'
        '<header><span class="eyebrow">Kaagvere mõis · Mõisaköögi tee 7 · eskiis 14.12.2026</span><h1>%s</h1>'
        '<p class="lead">Vana kivi all, uus materjal peal: viis lahendust variandi B mahul.</p></header>%s</main></body></html>'
        % (title, search, C.FONTS, C.CSS, title, body))
open(os.path.join(C.HERE, 'out', '15-kivi-ja-uus.html'), 'w', encoding='utf-8').write(html)
print('ok', PL, G1F)
