# -*- coding: utf-8 -*-
"""Kaagvere peahoone: 5 ideevarianti (astmeline maht, kuni 400 m2). Pinnad arvutatakse koordinaatidest."""
import json, math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'gen.py'), encoding='utf-8').read()
CSS = re.search(r'CSS = """(.*?)"""', src, re.S).group(1)
FONTS = re.search(r"FONTS = '(.*?)'\n", src).group(1)
KT = '<span class="kt">[KONTROLLIMATA]</span>'

SOCLE, FH = 0.45, 3.10
ZL, ZD = 65.0, 18.0            # hoonestusala põhiosa, mõõdetud ET eskiisjooniselt [KONTROLLIMATA]
VM = dict(x0=70.6, x1=84.2, y0=-56.0, y1=-37.0, h=9.0)   # valitsejamaja, ET eskiisjooniselt ja tabelist 1
K_FLAT, K_BOX = 0.70, 0.85     # netopind / BTA: trepikojaga korterid; oma uksega boksid


def n(x, d=1):
    s = ('%.' + str(d) + 'f') % x
    return s.replace('.', ',')


class Vol:
    def __init__(s, name, x0, x1, y0, y1, st, pitch, ridge='x', knee=0.0, hip=False, use='flats', units=0, e1=None):
        s.name, s.x0, s.x1, s.y0, s.y1, s.st, s.pitch, s.ridge, s.knee, s.hip, s.use, s.units = \
            name, x0, x1, y0, y1, st, pitch, ridge, knee, hip, use, units
        s.t = math.tan(math.radians(pitch))
        s.e0 = SOCLE + st * FH + knee          # räästas lääne- (või lõuna-) otsas
        s.e1 = s.e0 if e1 is None else e1      # räästas teises otsas (kaldharjaga variant)
        s.L = (x1 - x0) if ridge == 'x' else (y1 - y0)     # pikkus piki harja
        s.W = (y1 - y0) if ridge == 'x' else (x1 - x0)     # sille risti harjaga
        s.rise = s.W / 2 * s.t
        s.r0, s.r1 = s.e0 + s.rise, s.e1 + s.rise
        s.foot = (x1 - x0) * (y1 - y0)

    def e_at(s, x):
        if s.ridge != 'x' or s.e0 == s.e1:
            return s.e0
        return s.e0 + (s.e1 - s.e0) * (x - s.x0) / (s.x1 - s.x0)

    def strip(s, clear):
        """Kasutatav laius tasandil, kus seina juures on vaba kõrgus `clear` (piir 1,6 m)."""
        return max(0.0, s.W - 2 * max(0.0, (1.6 - clear) / s.t))

    def bta(s):
        if s.e0 != s.e1:                       # kaldhari: integreeri korruste kaupa
            tot, N = 0.0, 760
            dx = s.L / N
            for i in range(N):
                e = s.e_at(s.x0 + (i + .5) * dx)
                tot += s.W * dx
                for k in (1, 2, 3):
                    tot += s.strip(e - (SOCLE + k * FH)) * dx
            return tot
        full = s.foot * s.st
        if s.hip:
            d = max(0.0, (1.6 - s.knee) / s.t)
            att = max(0, s.L - 2 * d) * max(0, s.W - 2 * d)
        else:
            att = s.strip(s.knee) * s.L
        return full + att

    def three_len(s):
        """Pikkus, kus on kolm täiskorrust (kolmanda korruse sein vähemalt 2,5 m)."""
        if s.e0 == s.e1:
            return s.L if s.st >= 3 else 0.0
        need = SOCLE + 2 * FH + 2.5
        return max(0.0, min(s.L, (s.e0 - need) / (s.e0 - s.e1) * s.L))

    def net(s):
        return (K_FLAT if s.use == 'flats' else K_BOX) * s.bta()


class Variant:
    def __init__(s, key, name, motto, vols, plinth=False):
        s.key, s.name, s.motto, s.vols, s.plinth = key, name, motto, vols, plinth
        s.foot = sum(v.foot for v in vols)
        s.three = sum(v.three_len() * (v.W if v.ridge == 'x' else (v.x1 - v.x0)) if v.ridge == 'x'
                      else (v.foot if v.st >= 3 else 0) for v in vols)
        s.share = s.three / s.foot * 100
        s.bta = sum(v.bta() for v in vols)
        s.net = sum(v.net() for v in vols)
        s.units = sum(v.units for v in vols)
        s.ridge = max(max(v.r0, v.r1) for v in vols)
        s.x0, s.x1 = min(v.x0 for v in vols), max(v.x1 for v in vols)
        s.y0, s.y1 = min(v.y0 for v in vols), max(v.y1 for v in vols)
        # väliskest (lihtsustatud): seinad + katus, ühised seinad maha
        wall = roof = 0.0
        for v in vols:
            roof += v.foot / math.cos(math.radians(v.pitch))
            wall += 2 * v.L * (v.e0 + v.e1) / 2 + v.W * (v.e0 + v.e1)
            if not v.hip:
                wall += 2 * v.W * v.rise / 2
        for i, a in enumerate(vols):
            for b in vols[i + 1:]:
                if abs(a.x1 - b.x0) < 1e-6:
                    ov = min(a.y1, b.y1) - max(a.y0, b.y0)
                    if ov > 0:
                        wall -= 2 * ov * min(a.e_at(a.x1), b.e_at(b.x0))
        s.env = wall + roof
        assert s.foot <= 400.0, (key, s.foot)
        assert s.share <= 50.0, (key, s.share)
        assert s.ridge <= 14.0, (key, s.ridge)
        assert 0 <= s.x0 and s.x1 <= ZL and 0 <= s.y0 and s.y1 <= ZD, key
        for v in vols:
            if v.use == 'flats' and v.units:
                assert 45 <= v.net() / v.units <= 90, (key, v.name, v.net() / v.units)


V = [
    Variant('1', 'Astang', 'Üks sirge maja, üks katusetüüp, kolm astet',
            [Vol('kõrge osa', 2, 14, 3.5, 14.5, 3, 35, use='flats', units=5),
             Vol('keskosa', 14, 26, 3.5, 14.5, 2, 35, use='flats', units=4),
             Vol('madal osa', 26, 38, 3.5, 14.5, 1, 35, knee=1.0, use='boxes', units=2)]),
    Variant('2', 'Kolm viilu', 'Kolm otsviiluga maja külg külje kõrval, viilud jõe ja esiväljaku poole',
            [Vol('kõrge maja', 2, 13, 3, 15, 3, 35, ridge='y', use='flats', units=5),
             Vol('keskmine maja', 13, 24, 3, 15, 2, 35, ridge='y', use='boxes', units=2),
             Vol('madal maja', 24, 35, 3, 15, 1, 35, ridge='y', knee=1.0, use='boxes', units=2)]),
    Variant('3', 'Torn ja rida', 'Kelpkatusega tornmaja korteritega, selle küljes langev bokside rida',
            [Vol('tornmaja', 2, 13, 3, 15.5, 3, 35, ridge='y', hip=True, use='flats', units=5),
             Vol('rida, 2 korrust', 13, 28, 4.5, 14, 2, 40, use='boxes', units=3),
             Vol('rida, 1 korrus', 28, 40, 4.5, 14, 1, 40, knee=1.0, use='boxes', units=2)]),
    Variant('4', 'Langev hari', 'Üks katus, mille hari ja räästas langevad ühtlaselt läänest itta',
            [Vol('kogu maja', 2, 40, 3.75, 14.25, 3, 35, e1=SOCLE + FH + 1.0, use='flats', units=0)]),
    Variant('5', 'Nurk ja sokkel', 'L-kujuline maja; vana maja pikkust märgib madal kivisokkel',
            [Vol('ristiviil', 2, 13, 1, 17, 3, 35, ridge='y', use='flats', units=7),
             Vol('tiib, 2 korrust', 13, 24, 7, 17, 2, 38, use='boxes', units=2),
             Vol('tiib, 1 korrus', 24, 35, 7, 17, 1, 38, knee=1.0, use='boxes', units=2)], plinth=True),
]
v4 = V[3]
v4.units = round(0.72 * v4.bta / 66)
v4.net = 0.72 * v4.bta
v4.vols[0].units = v4.units

# ------------------------------------------------------------------ SVG
INK, WALL, ROOF, WIN, PAPER = '#1d2530', '#e9dfcf', '#9c4a36', '#3a4450', '#fbfaf6'
XMIN, XMAX, HTOP = -3.0, 88.0, 17.5


def storey_text(v):
    if v.e0 != v.e1:
        return '3 k → 1 k + katusekorrus'
    return '%d k + katusekorrus' % v.st


def elev(var, side):
    mir = side == 'N'
    X = (lambda x: XMAX - x) if mir else (lambda x: x - XMIN)
    Y = lambda h: HTOP - h
    W, H = XMAX - XMIN, HTOP + 5.8
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" style="width:100%%;min-width:520px;height:auto" font-family="IBM Plex Sans,Arial,sans-serif">' % (W, H),
         '<rect width="%s" height="%s" fill="%s"/>' % (W, H, PAPER)]
    def poly(pts, fill, sw=0.12, extra=''):
        o.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round" %s/>' % (
            ' '.join('%.2f,%.2f' % (X(x), Y(h)) for x, h in pts), fill, INK, sw, extra))
    def txt(x, h, s, size=1.25, anchor='middle', fill=INK, w='400'):
        o.append('<text x="%.2f" y="%.2f" font-size="%s" text-anchor="%s" fill="%s" font-weight="%s" paint-order="stroke" stroke="#fbfaf6" stroke-width="0.45" stroke-linejoin="round">%s</text>' % (X(x), Y(h), size, anchor, fill, w, s))
    # piirjooned
    for h, lab, col in ((14.0, 'ÜP: hari kuni 14 m', '#a1271f'), (9.0, 'valitsejamaja kõrgus u 9 m', '#5b6672')):
        o.append('<line x1="0" x2="%s" y1="%.2f" y2="%.2f" stroke="%s" stroke-width="0.08" stroke-dasharray="0.8 0.5"/>' % (W, Y(h), Y(h), col))
        o.append('<text x="%.2f" y="%.2f" font-size="1.05" fill="%s" text-anchor="%s">%s</text>' % (
            (0.4 if mir else W - 0.4), Y(h) - 0.35, col, 'start' if mir else 'end', lab))
    # hoonestusala ulatus
    o.append('<line x1="%.2f" x2="%.2f" y1="%.2f" y2="%.2f" stroke="#5b6672" stroke-width="0.1" stroke-dasharray="0.5 0.4"/>' % (X(0), X(ZL), Y(-3.7), Y(-3.7)))
    for x in (0, ZL):
        o.append('<line x1="%.2f" x2="%.2f" y1="%.2f" y2="%.2f" stroke="#5b6672" stroke-width="0.1"/>' % (X(x), X(x), Y(-3.2), Y(-4.2)))
    txt(ZL / 2, -4.9, 'hoonestusala u %s m (ET eskiisjoonis)' % n(ZL, 0), 1.05, fill='#5b6672')
    # valitsejamaja siluett (kaugemal lõuna pool)
    vm = VM
    poly([(vm['x0'], 0), (vm['x1'], 0), (vm['x1'], 3.4), ((vm['x0'] + vm['x1']) / 2, vm['h']), (vm['x0'], 3.4)], '#d9dcd8', 0.08, 'stroke-dasharray="0.5 0.35"')
    txt((vm['x0'] + vm['x1']) / 2, -1.5, 'valitsejamaja', 1.1, fill='#5b6672')
    txt((vm['x0'] + vm['x1']) / 2, -2.9, 'u 35 m lõuna pool', 1.0, fill='#5b6672')
    if var.plinth:
        poly([(var.x0, 0), (ZL - 1, 0), (ZL - 1, 0.9), (var.x0, 0.9)], '#b9b4a8', 0.08)
    o.append('<line x1="0" x2="%s" y1="%.2f" y2="%.2f" stroke="%s" stroke-width="0.18"/>' % (W, Y(0), Y(0), INK))
    vols = sorted(var.vols, key=(lambda v: (v.y1, v.r0)) if mir else (lambda v: (-v.y0, v.r0)))
    for v in vols:
        xm = (v.x0 + v.x1) / 2
        if v.ridge == 'x':
            poly([(v.x0, 0), (v.x1, 0), (v.x1, v.e1), (v.x0, v.e0)], WALL)
            poly([(v.x0 - .3, v.e0), (v.x1 + .3, v.e1), (v.x1 + .3, v.r1), (v.x0 - .3, v.r0)], ROOF)
        elif v.hip:
            poly([(v.x0, 0), (v.x1, 0), (v.x1, v.e0), (v.x0, v.e0)], WALL)
            poly([(v.x0 - .3, v.e0), (v.x1 + .3, v.e0), (xm, v.r0)], ROOF)
        else:
            poly([(v.x0, 0), (v.x1, 0), (v.x1, v.e0), (xm, v.r0), (v.x0, v.e0)], WALL)
            o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="0.55" stroke-linejoin="round"/>' % (
                ' '.join('%.2f,%.2f' % (X(x), Y(h)) for x, h in ((v.x0 - .3, v.e0 - .2), (xm, v.r0), (v.x1 + .3, v.e0 - .2))), ROOF))
            if v.rise > 2.5:
                o.append('<rect x="%.2f" y="%.2f" width="1.4" height="1.5" fill="%s"/>' % (X(xm) - .7, Y(SOCLE + v.st * FH + v.knee + 2.0), WIN))
        poly([(v.x0, 0), (v.x1, 0), (v.x1, SOCLE), (v.x0, SOCLE)], '#a9a498', 0.06)
        nb = max(2, round((v.x1 - v.x0) / 3.0))
        bw = (v.x1 - v.x0) / nb
        for i in range(nb + 1):
            x = v.x0 + i * bw
            o.append('<line x1="%.2f" x2="%.2f" y1="%.2f" y2="%.2f" stroke="%s" stroke-width="0.09" opacity=".55"/>' % (X(x), X(x), Y(SOCLE), Y(v.e_at(x)), INK))
        ww, wh, sill = (1.8, 2.25, 0.1) if mir else (1.1, 1.6, 0.9)
        for i in range(nb):
            xc = v.x0 + (i + .5) * bw
            k = 0
            while SOCLE + k * FH + sill + wh <= v.e_at(xc) - 0.05:
                o.append('<rect x="%.2f" y="%.2f" width="%s" height="%s" fill="%s"/>' % (X(xc) - ww / 2, Y(SOCLE + k * FH + sill + wh), ww, wh, WIN))
                if mir and k > 0:
                    o.append('<line x1="%.2f" x2="%.2f" y1="%.2f" y2="%.2f" stroke="%s" stroke-width="0.22"/>' % (
                        X(xc) - ww / 2 - .15, X(xc) + ww / 2 + .15, Y(SOCLE + k * FH + 1.05), Y(SOCLE + k * FH + 1.05), PAPER))
                k += 1
            if v.ridge == 'x':
                rh = v.e_at(xc) + v.rise * .42
                o.append('<rect x="%.2f" y="%.2f" width="0.8" height="1.0" fill="%s" opacity=".9"/>' % (X(xc) - .4, Y(rh + .5), WIN))
        txt(xm if v.e0 == v.e1 else v.x0 + 3.5, max(v.r0, v.r1) + 0.6 if v.e0 == v.e1 else v.r0 + 0.6, '+' + n(v.r0, 2), 1.2, w='600')
        if v.e0 != v.e1:
            txt(v.x1 - 3.5, v.r1 + 0.9, '+' + n(v.r1, 2), 1.2, w='600')
        txt(xm, -1.5, storey_text(v), 1.05)
    txt(XMIN + 4, HTOP - 1.6, 'LÄÄS', 1.1, fill='#5b6672', w='600')
    txt(XMAX - 4, HTOP - 1.6, 'IDA', 1.1, fill='#5b6672', w='600')
    o.append('</svg>')
    return '\n'.join(o)


def plan(var):
    YT, YB = 27.0, -9.0
    X = lambda x: x - XMIN
    Y = lambda y: YT - y
    W, H = XMAX - XMIN, YT - YB
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" style="width:100%%;min-width:520px;height:auto" font-family="IBM Plex Sans,Arial,sans-serif">' % (W, H),
         '<defs><pattern id="h%s" width="0.9" height="0.9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="0.9" stroke="#2f5d50" stroke-width="0.14"/></pattern>'
         '<pattern id="s%s" width="1.6" height="1.6" patternUnits="userSpaceOnUse"><circle cx="0.5" cy="0.5" r="0.28" fill="#8d887c"/><circle cx="1.25" cy="1.2" r="0.22" fill="#8d887c"/></pattern></defs>' % (var.key, var.key),
         '<rect width="%s" height="%s" fill="%s"/>' % (W, H, PAPER)]
    def rect(x0, y0, x1, y1, fill, stroke=INK, sw=0.12, extra=''):
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="%s" stroke-width="%s" %s/>' % (X(x0), Y(y1), x1 - x0, y1 - y0, fill, stroke, sw, extra))
    def line(x0, y0, x1, y1, col=INK, sw=0.14, dash=''):
        o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%s" %s/>' % (X(x0), Y(y0), X(x1), Y(y1), col, sw, ('stroke-dasharray="%s"' % dash) if dash else ''))
    def txt(x, y, s, size=1.15, anchor='middle', fill=INK, w='400'):
        o.append('<text x="%.2f" y="%.2f" font-size="%s" text-anchor="%s" fill="%s" font-weight="%s" paint-order="stroke" stroke="#fbfaf6" stroke-width="0.45" stroke-linejoin="round">%s</text>' % (X(x), Y(y), size, anchor, fill, w, s))
    if var.plinth:
        rect(var.x0, 1, ZL - 1, 17, 'url(#s%s)' % var.key, '#6f6a5f', 0.12, 'fill-opacity=".45"')
    rect(0, 0, ZL, ZD, 'none', '#5b6672', 0.14, 'stroke-dasharray="0.9 0.6"')
    txt(ZL - 0.6, ZD + 0.7, 'hoonestusala põhiosa u %s × %s m' % (n(ZL, 0), n(ZD, 0)), 1.05, 'end', '#5b6672')
    line(ZL / 2, YB + 1.5, ZL / 2, YT - 2.6, '#a1271f', 0.12, '1.4 0.5 0.3 0.5')
    txt(ZL / 2 + 0.6, YB + 2.2, 'ala kesktelg', 1.0, 'start', '#a1271f')
    for v in var.vols:
        rect(v.x0, v.y1, v.x1, v.y1 + 2.6, 'url(#h%s)' % var.key, '#2f5d50', 0.08)       # terrassid jõe poole
        rect(v.x0, v.y0, v.x1, v.y1, '#b06a58', INK, 0.16)
        xm, ym = (v.x0 + v.x1) / 2, (v.y0 + v.y1) / 2
        if v.hip:
            run = v.W / 2
            a, b = v.y0 + run, v.y1 - run
            line(xm, a, xm, b, PAPER, 0.3)
            for (cx, cy), (rx, ry) in (((v.x0, v.y0), (xm, a)), ((v.x1, v.y0), (xm, a)), ((v.x0, v.y1), (xm, b)), ((v.x1, v.y1), (xm, b))):
                line(cx, cy, rx, ry, PAPER, 0.16)
        elif v.ridge == 'x':
            line(v.x0, ym, v.x1, ym, PAPER, 0.3)
        else:
            line(xm, v.y0, xm, v.y1, PAPER, 0.3)
        if v.use == 'boxes' and v.units > 1:
            for i in range(1, v.units):
                x = v.x0 + (v.x1 - v.x0) * i / v.units
                line(x, v.y0, x, v.y1, INK, 0.1, '0.5 0.4')
        lab = ('%d korterit' % v.units) if v.use == 'flats' else ('%d boksi' % v.units)
        if var.key == '4':
            lab = 'u %d ühikut' % v.units
        txt(xm, v.y0 - 1.5, lab, 1.1, w='600')
        txt(xm, v.y0 - 2.9, n(v.x1 - v.x0, 1) + ' × ' + n(v.y1 - v.y0, 1) + ' m', 1.0, fill='#5b6672')
    txt(var.x0 + 0.3, var.y1 + 3.9, 'terrassid ja rõdud jõe poole', 1.0, 'start', '#2f5d50')
    txt((ZL + var.x1) / 2 + 2, ZD / 2 + 1.2, 'idaosa jääb vabaks:' if not var.plinth else 'sokkel, hoonet ei ole:', 1.05, fill='#5b6672')
    txt((ZL + var.x1) / 2 + 2, ZD / 2 - 0.4, 'vaade valitsejamajast jõele', 1.05, fill='#5b6672')
    txt(ZL / 2, YT - 1.2, '↑ tagaväljaku terrassid · Emajõgi (põhi)', 1.2, fill='#5b6672', w='600')
    txt(14, YB + 0.9, '↓ esiväljak · künnapuu', 1.2, fill='#5b6672', w='600')
    txt(XMAX - 1, YB + 0.9, 'valitsejamaja ↘ u 45 m', 1.2, 'end', '#5b6672', '600')
    # mõõtkavajoon ja põhjakaar
    sx, sy = 68.5, 24.2
    for i in range(2):
        rect(sx + i * 5, sy, sx + i * 5 + 5, sy + 0.5, INK if i == 0 else '#fff', INK, 0.08)
    for m in (0, 5, 10):
        txt(sx + m, sy - 1.3, str(m), 1.0)
    txt(sx + 11, sy, 'm', 1.0, 'start')
    nx, ny = 85.5, 21.5
    o.append('<path d="M%.2f %.2f l-1 3.2 l1 -0.7 l1 0.7 z" fill="%s"/>' % (X(nx), Y(ny + 3), INK))
    txt(nx, ny + 3.5, 'N', 1.3, w='700')
    o.append('</svg>')
    return '\n'.join(o)


# ------------------------------------------------------------------ tekstid
TXT = {
    '1': dict(
        idee='Kõige lihtsam tõlgendus Teie joonisest: üks sirge 36 m pikkune ja 11 m sügav maja, mille viilkatus astub kaks korda alla. '
             'Kõrge lääneosa seisab torni kohal, madal idaots jääb valitsejamaja harjast (u 9 m) madalamaks.',
        pos=['Odavaim ehitada: üks sille, üks katusetüüp, sirged seinad, üks trepikoda ja lift kõrges osas.',
             'Astmed loevad selgelt nii jõe kui esiväljaku poolt; hari järgib vana maja suunda (ET p 5.3.3).',
             'Kõige rohkem ühikuid (11), sest kaks kõrgemat osa on korterid korruse kaupa.'],
        neg=['Kõige tavalisem kuju: ilma hea fassaadita mõjub ridaelamuna, mille MKA juba 11.12.2026 tagasi lükkas (kahe 5-boksilise mahu näol).',
             'Üheksa korterit ühe trepikoja peal tähendab, et osa kortereid avaneb ainult põhja (jõgi, aga päikest ei ole) või ainult lõunasse (päike, aga jõge ei ole).',
             'Ühtlane 11 m sügavus ei rõhuta torni; „torn“ on ainult kõrgem ots.'],
        mka='keskmine', kulu='madalaim'),
    '2': dict(
        idee='Kolm iseseisva viiluga maja seisavad külg külje kõrval ja pööravad otsviilud jõe ning esiväljaku poole. '
             'Harjad on vana maja harjaga risti, mida ET p 5.3.3 lubab. See on Lutsu tänava näitele kõige lähemal: vertikaalne rütm, selged viilud, sügavad avad.',
        pos=['Tugevaim siluett jõe poolt: kolm järjest madalamat viilu, igaühel suur viiluaken ja lodža.',
             'Selgelt tänapäevane ja mitte mõisa moodi, kuid kolme maja rütm ja kivikatus seovad selle valitsejamajaga.',
             'Iga maja on eraldi konstruktsioon: saab ehitada etapiti.'],
        neg=['Kõige vähem ühikuid (9) ja need on suured: kaks keskmist boksi on umbes 145 m² netopinnaga.',
             'Majade vahel jookseb madalama maja katus vastu kõrgema maja seina. Sinna tuleb sisemine plekkrenn, mis on lume ja lekke koht ning vajab hooldust.',
             'Loeb kolme majana. MKA nõuab üht arhitektuurset tervikut; seda tuleb tõestada ühtse sokli, materjali ja räästajoonega.'],
        mka='keskmine kuni suur', kulu='keskmine'),
    '3': dict(
        idee='Teie mõte kõige otsesemal kujul. Torni kohal seisab 11 × 12,5 m kelpkatusega kolmekorruseline tornmaja, mis astub fassaadist 1,5 m ette. '
             'Sellest ida poole jookseb kitsam (9,5 m) viilkatusega rida: kolm kahekorruselist ja kaks pooleteisekorruselist boksi.',
        pos=['Hübriid tekib loomulikult: tornmajas on viis korterit ühe trepikoja ja liftiga, reas viis oma ukse ja oma maapealse jõeterrassiga boksi.',
             'Kõik boksid on läbi maja: elutuba ja sissepääs lõunas, terrass ja vaade põhjas. Teist trepikoda ei ole vaja.',
             'Torn loeb tornina (kelpkatus, eenduv maht), mitte lihtsalt kõrgema otsana. See markeerib ajaloolist peahoonet ilma seda kopeerimata.',
             'Kitsam rida on odavam sille ja jätab terrasside ette rohkem ruumi.'],
        neg=['Kaks katusetüüpi (kelp ja viil) ning kaks sillet: veidi kallim kui variant 1.',
             'Tornmaja viis korterit on väikesed (keskmiselt u 65 m²) ja neist osa avaneb ühele poole.',
             'Bokside rida võib MKA silmis jälle ridaelamut meenutada; torn peab olema selgelt peamine maht.'],
        mka='väike kuni keskmine', kulu='madal kuni keskmine'),
    '4': dict(
        idee='Võistlustöö moodi julge variant: üks 38 m pikkune viilkatus, mille hari langeb ühtlaselt +13,43 m pealt +8,23 m peale ja räästas koos sellega. '
             'Astmeid ei ole, on üks kaldu joon nagu Teie rohelisel joonel, kui see sirgeks tõmmata.',
        pos=['Kõige stiilsem ja kõige vähem mõisa moodi; väga selge üks tervik (MKA põhinõue).',
             'Katusetasapinnad on tasapinnalised, sarikad ühepikkused.'],
        neg=['Kallim ja riskantsem ehitada: iga ristlõige on eri kõrgusega, vahelaed lõpevad kaldkatuse all, aknad ja seinapaneelid on kõik erimõõdus.',
             'Pinda on mahu järgi palju (BTA hinnang 1095 m²), kuid kolm täiskorrust on ainult esimesel 4,4 meetril. Ülejäänud ülemised korrused lõpevad kaldlae all ja iga korter tuleb eri kujuga. Ühikute arv (u 12) on siin kõige ebakindlam.',
             'ET nõuab viil- või kelpkatust ja harja suuna järgimist. Kaldu hari on viilkatus, kuid ebatavaline; MKA seisukoht tuleb enne küsida.'],
        mka='suur (vorm on tundmatu)', kulu='kõrgeim'),
    '5': dict(
        idee='Kõrge osa on ristiviiluga plokk (11 × 16 m, hari risti vana harjaga), mis ulatub esiväljaku poole nagu vana maja läänetiib. '
             'Selle küljest jookseb jõe äärt mööda madal astmeline tiib. Vana maja ülejäänud pikkust märgib madal maakivist sokkel-terrass säilinud keldrimüüride kohal.',
        pos=['Vastab kõige paremini nõudele markeerida ajaloolist peahoonet: sokkel näitab kogu vana maja ulatust, kuigi hoone ise on 396 m².',
             'L-kuju annab lõunasse tuulevarjulise päikeselise õue; tiiva boksid saavad lõunaõue ja põhjaterrassi.',
             'Seitse korterit kõrges osas, mis avanevad kolme ilmakaarde (lääs, põhi, lõuna).',
             'Kuju kordab ET eskiisjoonise pruuni hoonestusala (põhiosa ja läänetiib).'],
        neg=['Sokkel on lisakulu ja selle hind sõltub keldrimüüride seisukorrast, mida ei ole veel uuritud (ET p 5.1.5).',
             'Kas sokkel-terrass arvatakse ehitisealuse pinna hulka, on lahtine. Kui jah, ei mahu lahendus 400 m² sisse.',
             'Kolmekorruseline osa on 44,4 % ehitisealusest pinnast: ÜP 50 % piirile lähedal, varu väike.',
             'Kaks harjasuunda ja sisenurk: rohkem katusesõlmi kui variantides 1 ja 3.'],
        mka='väike', kulu='keskmine kuni kõrge'),
}


def tbl(head, rows, numcols=()):
    h = ''.join('<th%s>%s</th>' % (' class="num"' if i in numcols else '', c) for i, c in enumerate(head))
    b = ''.join('<tr>' + ''.join('<td%s>%s</td>' % (' class="num"' if i in numcols else '', c) for i, c in enumerate(r)) + '</tr>' for r in rows)
    return '<div class="tw"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (h, b)


def ridges(var):
    out = []
    for v in var.vols:
        out.append('+' + n(v.r0, 2) if v.e0 == v.e1 else '+%s → +%s' % (n(v.r0, 2), n(v.r1, 2)))
    return ' / '.join(out)


body = ('<div class="note"><b>Mida lugesin ja mida mitte.</b> Loetud: eritingimused 24139ET1 (Ver2, 16.04.2025, 28 lk koos eskiisjoonise ja '
        'Muinsuskaitseameti 31.01.2025 otsusega nr 5-10/368-1) ning geoaluse PDF (GEO 6839). Lugemata: Muinsuskaitseameti seisukoht 5-10/2273-1 (11.12.2026), '
        'sest seda faili ei ole lisatud; DGN-faili, sest teisendaja ei olnud kättesaadav. Märge ' + KT + ' tähistab mõõtu või eeldust, mida failidest ei saanud kontrollida.</div>'
        '<div class="note" style="border-left-color:var(--bad);background:var(--bad-bg)"><b style="color:var(--bad)">Vastuolu, mis tuleb enne edasiminekut lahendada.</b> '
        'Üleslaaditud ET (Ver2) punkt 5.3.3 lubab peahoone asukohale kuni <b style="color:var(--bad)">1000 m²</b> ehitisealust pinda ega sea ühe hoone 400 m² piiri. '
        'Ühe hoone piir (350 m²) on seal ainult idaosa kohta (p 5.3.4). Teie nimetatud 1440 m² ja 400 m² peavad tulema hilisemast, 14.11.2025 kooskõlastatud versioonist, mida mul ei ole. '
        'Kõik viis varianti on tehtud 400 m² järgi, nagu soovisite.</div>')

body += ('<section><h2>Neli asja, mis kehtivad kõigi viie variandi kohta</h2><ul>'
         '<li><b>Jõgi on põhjas.</b> Jõele avanevad rõdud ja terrassid on suurema osa päevast varjus. Seepärast peavad ühikud olema läbi maja: elutuba ja päike lõunas, terrass ja vaade põhjas. '
         'Pikas ühe trepikojaga majas see korterite kaupa ei õnnestu. Madalas osas oma uksega boksid lahendavad selle ilma teise trepikojata. See on hübriidi tegelik põhjendus.</li>'
         '<li><b>400 m² peale mahub 9–11 ühikut, mitte 20.</b> Ülejäänu peab tulema idaosa hoonetest.</li>'
         '<li><b>Maja katab 33–38 m umbes 65 m pikkusest hoonestusalast ja on asümmeetriline.</b> ET p 5.5.9 nõuab, et pargi teljelisus jääks tajutavaks, ja Teie sõnul nõuab MKA 11.12.2026 kiri, et hoone markeeriks ajaloolist peahoonet. '
         'Astmeline pool maja on selle suhtes risk. Variant 5 vastab sellele sokliga; teistes tuleb see lahendada haljastuse ja teljele jääva sissepääsu või läbikäiguga.</li>'
         '<li><b>Kõrge osa satub vanimatele müüridele.</b> ET lk 11 järgi on vanemad maakivimüürid just lääneosas, kuhu Teie mõtte järgi tuleb torn. '
         'ET p 5.1.5 nõuab enne uuringut ja võib nõuda müüride säilitamist. Kuni uuringuni on kõrge osa täpne koht lahtine.</li></ul></section>')

body += ('<section><h2>Mida failid koha kohta ütlevad</h2>' + tbl(['Küsimus', 'Vastus failist', 'Allikas'], [
    ['Ilmakaared', 'Emajõgi ja tagaväljaku kolm terrassi on põhjas, esiväljak künnapuuga lõunas. Varasem eeldus sai kinnituse.', 'ET lk 16; eskiisjoonise põhjanool'],
    ['Kus oli torn', 'Lääneotsas: esiväljakult vaadates vasakul (pilt 1), tagaväljakult vaadates paremal (pilt 2). Täpset kohta plaanil ei ole ' + KT + '.', 'ET lk 9'],
    ['Kus on valitsejamaja', 'Hoonestusalast kagus: u 70 m ala lääneservast ida poole ja u 35 m ala lõunaservast lõuna poole. Langus käib seega läänest itta. 265 m², kõrgus u 9 m, 1 korrus ja katusealune, punane kivikatus.', 'ET tabel 1; eskiisjoonis, mõõdetud mõõtkavajoonelt ' + KT],
    ['Hoonestusala suurus', 'Põhiosa u 65 × 18 m, lisaks läänetiib lõuna poole. 87 m pikkust mõõtu failidest ei leidnud.', 'Eskiisjoonis, mõõdetud ' + KT],
    ['Vaade valitsejamajast jõele', 'Tekib, kui koolimaja idatiiva kohale uut hoonet ei ehitata. Kõik viis varianti jätavad idaosa vabaks.', 'ET ptk 3, vaade 3'],
    ['Kas peab olema mõisa moodi', 'Ei. MKA soovitab loobuda ajaloolise eeskujul taastamisest ja eelistada tänapäevast arhitektuurikeelt. See toetab Teie seisukohta.', 'MKA 31.01.2025 otsus, p 10; ET p 5.3.3'],
    ['Katus ja kõrgus', 'Viil- või kelpkatus; hari vana harja suunas ja/või sellega risti; kuni 19 m, kuni 3 täiskorrust ja katusealune korrus. ÜP 14 m harjapiir on Teie tekstist, failis seda ei ole.', 'ET p 5.3.3'],
    ['Terrassid ja kaevetööd', 'Tagaväljaku astmeline reljeef tuleb säilitada või taastada, kogu tagaväljak jääb autentseks. Peahoonest jõe poole kaevamine nõuab arheoloogilist eeluuringut. Maapealsed terrassid peavad jääma vahetult maja äärde.', 'ET p 5.1.3, 5.5.8, 5.5.9'],
    ['Materjalid', 'Kvaliteetsed ja naturaalsed; matkivad materjalid (plastaknad, plastlaudis, kivimustriga plekk) ja erksad värvid keelatud.', 'ET p 5.3.5, 5.3.6, lk 22'],
]) + '</section>')

body += ('<section><h2>Ühine lähteülesanne</h2><p>Kõik variandid on kontrollitud samade piiride vastu: ehitisealune pind kuni 400 m², kolmekorruseline osa kuni 50 % (ÜP), '
         'hari kuni 14 m (ÜP) ja kuni 19 m (ET), viil- või kelpkatus, harjad piki või risti, hoone hoonestusala sees. '
         'Korrusekõrgus 3,10 m, sokkel 0,45 m. Madalaim osa on igas variandis ühe korruse ja põlvseinaga katusekorrusega, harjaga +8,2…+8,5 m ehk valitsejamajast (u 9 m) madalam. '
         'Materjalid on kõigil samad ja valitsejamaja järgi: punane savikivikatus, lubikrohv või tellis, maakivisokkel; Lutsu tänava näitest rütmilised lisenid ja sügavad tumedad avad. '
         'BTA ja ühikute arv on hinnang mahust (katusekorrus arvestatud 1,6 m kõrgusest; netopind 0,70 × BTA korteritel ja 0,85 × BTA boksidel), mitte korruseplaanist.</p></section>')

for var in V:
    t = TXT[var.key]
    rows = [
        ['Ehitisealune pind', n(var.foot, 1) + ' m²'],
        ['Gabariit', n(var.x1 - var.x0, 1) + ' × ' + n(var.y1 - var.y0, 1) + ' m'],
        ['Kolmekorruseline osa', n(var.share, 1) + ' %'],
        ['Harja kõrgused läänest itta', ridges(var)],
        ['BTA (hinnang)', n(var.bta, 0) + ' m²'],
        ['Netopind (hinnang)', n(var.net, 0) + ' m²'],
        ['Ühikuid', ('u %d' % var.units) + ' (' + ', '.join(('%d korterit' if v.use == 'flats' else '%d boksi') % v.units for v in var.vols if var.key != '4') + ')' if var.key != '4' else 'u %d' % var.units],
        ['Keskmine ühik', 'u ' + n(var.net / var.units, 0) + ' m²'],
        ['Väliskest / BTA', n(var.env / var.bta, 2)],
        ['Ehituskulu teiste suhtes', t['kulu']],
        ['MKA risk', t['mka']],
    ]
    body += ('<section id="v%s"><h2>Variant %s. %s</h2><p class="lead">%s</p><p>%s</p>'
             '<h3>Vaade jõe poolt (tagaväljakult lõunasse; lääs paremal)</h3><div class="sheet">%s</div>'
             '<h3>Vaade esiväljakult (põhja poole; lääs vasakul)</h3><div class="sheet">%s</div>'
             '<h3>Katuseplaan hoonestusalal</h3><div class="sheet">%s</div>'
             '<div class="grid"><div class="card"><h3>Näitajad</h3>%s</div>'
             '<div class="card"><h3>Tugevused</h3><ul>%s</ul><h3>Nõrgad kohad</h3><ul>%s</ul></div></div></section>'
             % (var.key, var.key, var.name, var.motto, t['idee'], elev(var, 'N'), elev(var, 'S'), plan(var),
                tbl(['Näitaja', 'Väärtus'], rows, (1,)),
                ''.join('<li>%s</li>' % x for x in t['pos']), ''.join('<li>%s</li>' % x for x in t['neg'])))

body += ('<section><h2>Mahumudel</h2><div class="bar"><div style="display:flex;gap:6px;flex-wrap:wrap">'
         + ''.join('<button type="button" id="c-%s" aria-pressed="%s">%s. %s</button>' % (v.key, 'true' if v.key == '3' else 'false', v.key, v.name) for v in V)
         + '</div><div style="display:flex;gap:6px;flex-wrap:wrap"><button type="button" id="v-iso" aria-pressed="true">Ülevaade</button>'
           '<button type="button" id="v-north" aria-pressed="false">Jõe poolt</button><button type="button" id="v-south" aria-pressed="false">Esiväljakult</button></div></div>'
           '<div id="stage" style="position:relative;height:520px;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:var(--surface)">'
           '<div id="labels" style="position:absolute;inset:0;pointer-events:none"></div>'
           '<p id="fallback" style="position:absolute;inset:0;margin:auto;height:3em;text-align:center;color:var(--muted);display:none">3D-mudelit ei saanud laadida. Kõrgused on vaadetel ja tabelis.</p></div>'
           '<small>Hiirega saab pöörata ja suumida. Katkendjoon on hoonestusala põhiosa (u 65 × 18 m), hall maja kagus on valitsejamaja oma tegelikul kaugusel ' + KT + '.</small></section>')

head = ['', 'Ehitisealune', '3 k osa', 'Kõrgeim hari', 'BTA', 'Ühikuid', 'Keskm. ühik', 'Väliskest/BTA', 'Kulu', 'MKA risk']
rows = [['<a href="#v%s">%s. %s</a>' % (v.key, v.key, v.name), n(v.foot, 1), n(v.share, 1) + ' %', '+' + n(v.ridge, 2), n(v.bta, 0), 'u %d' % v.units,
         'u ' + n(v.net / v.units, 0), n(v.env / v.bta, 2), TXT[v.key]['kulu'], TXT[v.key]['mka']] for v in V]
body += ('<section><h2>Võrdlus ja soovitus</h2>' + tbl(head, rows, (1, 2, 3, 4, 5, 6, 7)) +
         '<p><b>Soovitan edasi minna variandiga 3 (Torn ja rida).</b> See teeb Teie joonise kõige selgemalt teoks, annab hübriidi ilma teise trepikojata, hoiab kõik boksid läbi maja ja jääb kulult variandi 1 lähedale. '
         'Kui MKA nõuab ajaloolise peahoone tugevamat markeerimist, saab variandile 3 lisada variandi 5 kivisokli. '
         'Variant 1 on varulahendus, kui eelarve on määrav. Varianti 4 ei soovita: see on kõige kallim ja selle vormi vastuvõetavus MKA-le on teadmata. '
         'Variant 2 on arhitektuurselt tugev, kuid annab kõige vähem ja kõige suuremaid ühikuid ning sisemised rennid on hoolduskoht.</p>'
         '<p>Näitaja „väliskest / BTA“ on seina- ja katusepinna suhe suletud brutopinda: mida väiksem, seda vähem fassaadi ja katust ühe müüdava ruutmeetri kohta. '
         'See on lihtsustatud võrdlusarv, mitte eelarve; hinnatasemeid ei ole kasutatud ' + KT + '. Variandi 4 väikseim arv ei tähenda väikseimat kulu: arv ei näe erimõõdus seinu, aknaid ja vahelagesid, mille tõttu hindan selle kõige kallimaks.</p></section>')

body += ('<section><h2>Lahtised küsimused enne detailset joonistamist</h2><ul>'
         '<li>Milline ET versioon kehtib (1000 m² või 1440/400 m²) ja mida täpselt ütleb MKA 11.12.2026 kiri? Palun laadige mõlemad üles.</li>'
         '<li>Keldrimüüride uuring (ET p 5.1.5): kus täpselt on mõisaaegsed müürid ja kas neile tohib ehitada? ' + KT + '</li>'
         '<li>Torni täpne asukoht ja hoonestusala täpsed mõõdud tuleb võtta DGN-failist. ' + KT + '</li>'
         '<li>Kas maapealsed terrassid ja konsoolsed rõdud arvatakse ehitisealuse pinna hulka? Variantidel on varu 1–6 m². ' + KT + '</li>'
         '<li>Lifti nõue kolme korruse ja katusekorrusega osas, tuleohutus (üks trepikoda), insolatsioon ja parkimisnorm. ET eskiisjoonisel on peahoone juures parkimisalad P-23, P-12 ja P-10. ' + KT + '</li>'
         '<li>Tellis- või krohvfassaad: tellisvooder kogu majal on kallim; hinnapäringut ei ole tehtud. ' + KT + '</li></ul></section>')

DATA = dict(zone=[ZL, ZD], vm=VM, socle=SOCLE, fh=FH, variants=[
    dict(key=v.key, name=v.name, plinth=v.plinth, vols=[dict(x0=a.x0, x1=a.x1, y0=a.y0, y1=a.y1, e0=a.e0, e1=a.e1, r0=a.r0, r1=a.r1,
                                                             dir=a.ridge, hip=a.hip, st=a.st) for a in v.vols]) for v in V])
tail = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
        '<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>'
        '<script>const DATA=' + json.dumps(DATA) + ';</script><script>' + open(os.path.join(HERE, 'concepts3d.js'), encoding='utf-8').read() + '</script>')

title = 'Kaagvere peahoone: viis ideevarianti'
search = ('Viis võistlustöö laadis mahulist ideevarianti Kaagvere mõisa endise peahoone asukohale: astmeline, torni kohal kõrgeim ja valitsejamaja poole langev korterelamu kuni 400 m² ehitisealuse pinnaga. '
          'Igal variandil on vaated jõe ja esiväljaku poolt, katuseplaan, näitajad, tugevused ja nõrgad kohad; lõpus pööratav mahumudel, võrdlus ja soovitus.')
html = ('<!DOCTYPE html>\n<html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title>\n<meta name="claude:search" content="%s">\n%s<style>%s\nh3{margin-top:6px}a{color:var(--accent)}</style></head>\n<body><main>'
        '<header><span class="eyebrow">Kaagvere mõis · Mõisaköögi tee 7 · ideevariandid 14.12.2026</span><h1>%s</h1>'
        '<p class="lead">Astmeline maht: torni kohal kõrgeim, valitsejamaja poole langev. Ehitisealune pind kuni 400 m², jõe poole terrassid ja rõdud. '
        'See on valikuleht, mitte projekt: korruseplaanid joonistan pärast seda, kui olete suuna valinud.</p></header>%s</main>%s</body></html>'
        % (title, search, FONTS, CSS, title, body, tail))
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
open(os.path.join(HERE, 'out', '7-ideevariandid.html'), 'w', encoding='utf-8').write(html)

for v in V:
    print(v.key, v.name, 'foot %.1f' % v.foot, 'share %.1f' % v.share, 'ridge %.2f' % v.ridge, 'BTA %.0f' % v.bta, 'net %.0f' % v.net,
          'units', v.units, 'avg %.0f' % (v.net / v.units), 'env/BTA %.2f' % (v.env / v.bta),
          [('%s %.0f/%d' % (a.name, a.net(), a.units)) for a in v.vols])
