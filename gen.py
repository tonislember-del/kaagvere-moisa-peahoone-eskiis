# -*- coding: utf-8 -*-
import json, math, os
from model import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
os.makedirs(OUT, exist_ok=True)
SA, SB = summary(A), summary(B)
SUM = {'A': SA, 'B': SB}


def n(x, d=1):
    s = ('%.' + str(d) + 'f') % x
    a, _, b = s.partition('.')
    neg = a.startswith('-')
    a = a.lstrip('-')
    g = ''
    while len(a) > 3:
        g = ' ' + a[-3:] + g
        a = a[:-3]
    return ('−' if neg else '') + a + g + (',' + b if b else '')


def hue_color(i, k):
    h = (25 + i * 360.0 / k) % 360
    return 'hsl(%d 52%% 84%%)' % h


# ============================================================ SVG korruseplaan
S = 5.0   # mm meetri kohta = 1:200
INK, WALL, PAPER = '#1d2530', '#2a323d', '#fbfaf6'


def plan_svg(V, F, title, base=False):
    xmin, xmax, ymin, ymax = -4.5, V.L + 4.5, -4.2, V.D + 4.2
    ML, MR, MT, MB = 12, 12, 16, 30
    W = (xmax - xmin) * S + ML + MR
    H = (ymax - ymin) * S + MT + MB
    X = lambda x: round((x - xmin) * S + ML, 2)
    Y = lambda y: round((ymax - y) * S + MT, 2)
    o = []

    def R(r, **kw):
        at = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
        o.append('<rect x="%s" y="%s" width="%s" height="%s" %s/>' % (
            X(r[0]), Y(r[3]), round((r[2] - r[0]) * S, 2), round((r[3] - r[1]) * S, 2), at))

    def T(x, y, s, size=2.6, anchor='middle', weight=400, fill=INK, mm=False, extra=''):
        px, py = (x, y) if mm else (X(x), Y(y))
        o.append('<text x="%s" y="%s" font-size="%s" text-anchor="%s" font-weight="%s" fill="%s" %s>%s</text>' % (
            px, py, size, anchor, weight, fill, extra, s))

    def L(x0, y0, x1, y1, mm=False, **kw):
        at = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
        if not mm:
            x0, y0, x1, y1 = X(x0), Y(y0), X(x1), Y(y1)
        o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" %s/>' % (x0, y0, x1, y1, at))

    o.append('<svg xmlns="http://www.w3.org/2000/svg" width="%smm" height="%smm" viewBox="0 0 %s %s" '
             'font-family="IBM Plex Sans, Segoe UI, Helvetica, Arial, sans-serif">' % (round(W, 1), round(H, 1), round(W, 1), round(H, 1)))
    o.append('<defs><pattern id="hU" width="1.2" height="1.2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
             '<rect width="1.2" height="1.2" fill="#fff"/><line x1="0" y1="0" x2="0" y2="1.2" stroke="#b3261e" stroke-width="0.35"/></pattern>'
             '<pattern id="hR" width="2" height="2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
             '<line x1="0" y1="0" x2="0" y2="2" stroke="#9aa3ad" stroke-width="0.25"/></pattern></defs>')
    o.append('<rect width="100%%" height="100%%" fill="%s"/>' % PAPER)
    T(ML, 7, '%s · %s' % (V.title, title), 4.2, 'start', 600, mm=True)
    T(ML, 11.6, 'Kaagvere mõisa peahoone asukoht · eel-eskiis · M 1:200 (prindi 100% suuruses)', 2.5, 'start', 400, '#55606c', mm=True)
    T(X(V.AX), Y(ymax) + 1.2, 'TAGAVÄLJAK · park · Emajõgi (põhi) ↑', 2.5, fill='#55606c')
    T(X(V.AX), Y(ymin) + 1.0, '↓ ESIVÄLJAK (lõuna)', 2.5, fill='#55606c')
    # madalama tiiva katus 3. korruse plaanil
    if not base and len(F.parts) == 1:
        for p in (V.P_W, V.P_E):
            R(p, fill='url(#hR)', stroke='#9aa3ad', stroke_width=0.3)
            T((p[0] + p[2]) / 2, (p[1] + p[3]) / 2, 'tiiva katus (2 korrust)', 2.4, fill='#55606c')
    # terrassid, rõdud
    if not base:
        for r in F.terr:
            R(r, fill='#eef0ea', stroke='#8b96a1', stroke_width=0.25, stroke_dasharray='1.2 0.8')
            T((r[0] + r[2]) / 2, (r[1] + r[3]) / 2 - 0.3, 'terrass', 2.1, fill='#55606c')
        for r in F.balc:
            R(r, fill='#ffffff', stroke=INK, stroke_width=0.3)
            T((r[0] + r[2]) / 2, (r[1] + r[3]) / 2 - 0.3, 'rõdu', 2.0, fill='#55606c')
    # seinad (poché) ja ruumid
    parts = [V.P_W, V.P_C, V.P_E] if base else F.parts
    for p in parts:
        R(p, fill=WALL)
    if base:
        zs = basement(V)
        for i, (lab, r) in enumerate(zs):
            R(r, fill='#e7e9ec' if 'Trepp' not in lab else '#f4f1e8')
            cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            words, lines, cur = lab.split(' '), [], ''
            maxc = max(10, int((r[2] - r[0]) * S / 1.35))
            for w in words:
                if len(cur) + len(w) + 1 > maxc and cur:
                    lines.append(cur); cur = w
                else:
                    cur = (cur + ' ' + w).strip()
            lines.append(cur)
            for j, ln in enumerate(lines):
                T(cx, cy, ln, 2.4, weight=600, extra='dy="%s"' % round((j - len(lines) / 2) * 3.1 + 1, 2))
            T(cx, cy, n(area(r)) + ' m²', 2.4, extra='dy="%s"' % round((len(lines) / 2) * 3.1 + 2.2, 2))
    else:
        apts = F.apts()
        col = {}
        for i, s in enumerate(apts):
            col[s['id']] = hue_color(i, len(apts))
        for s in F.spaces:
            c = col.get(s['id'], '#f4f1e8')
            col[s['id']] = c
            for r in s['rects']:
                R(r, fill=c)
        for r, sid in F.openings:
            R((r[0] - 0.01, r[1], r[2] + 0.01, r[3]), fill=col[sid])
        for r in F.doors:
            R(r, fill='#ffffff', stroke=INK, stroke_width=0.2)
        for r in F.stairs:
            R(r, fill='#ffffff', stroke=INK, stroke_width=0.25)
            k = int((r[3] - r[1]) / 0.3)
            for i in range(1, k):
                L(r[0], r[1] + i * 0.3, r[2], r[1] + i * 0.3, stroke=INK, stroke_width=0.12)
            L((r[0] + r[2]) / 2, r[1], (r[0] + r[2]) / 2, r[3], stroke=INK, stroke_width=0.3)
        for r in F.lifts:
            R(r, fill='#ffffff', stroke=INK, stroke_width=0.25)
            L(r[0], r[1], r[2], r[3], stroke=INK, stroke_width=0.15)
            L(r[0], r[3], r[2], r[1], stroke=INK, stroke_width=0.15)
        for r, i, j in F.U:
            R(r, fill='url(#hU)', stroke='#b3261e', stroke_width=0.35, stroke_dasharray='1 0.6')
            cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            horiz = (r[2] - r[0]) > (r[3] - r[1])
            px, py = (X(cx), Y(cy) - 4.2) if horiz else (X(cx) + 4.2, Y(cy))
            o.append('<circle cx="%s" cy="%s" r="2" fill="#fff" stroke="#b3261e" stroke-width="0.3"/>' % (px, py))
            T(px, py + 0.95, 'U', 2.6, weight=700, fill='#b3261e', mm=True)
        for r, lab, i, j in F.Uv:
            R(r, fill='none', stroke='#b3261e', stroke_width=0.35, stroke_dasharray='1 0.6')
            cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            T(cx, cy, 'U↕', 2.3, weight=700, fill='#b3261e', extra='dy="-0.4"')
            T(cx, cy, lab, 1.9, fill='#b3261e', extra='dy="2.2"')
        for s in F.spaces:
            r = max(s['rects'], key=area)
            cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            if s['kind'] == 'apt':
                T(cx, cy, s['id'], 3.2, weight=700, extra='dy="-2.6"')
                T(cx, cy, n(s['area']) + ' m²', 2.8, weight=500, extra='dy="1.2"')
                T(cx, cy, '%d tuba' % s['rooms'], 2.3, fill='#3d4855', extra='dy="4.6"')
            elif s['id'].startswith('K'):
                T(cx, cy, 'koridor ' + n(s['area']) + ' m²', 2.2, fill='#3d4855', extra='dy="0.8"')
            else:
                lab = ('fuajee' if 'fuajee' in s['label'] else 'trepihall') if V is A else 'trepikoda'
                tx = r[2] - 1.0 if V is A else cx
                ty = 6.15 if V is A else 7.7
                T(tx, ty, lab, 2.0, fill='#3d4855', extra='dy="-0.6"')
                T(tx, ty, n(s['area']) + ' m²', 2.0, fill='#3d4855', extra='dy="2.2"')
        for x, y, d, lab in F.entr:
            sg = 1 if d == 'S' else -1
            px, py = X(x), Y(y) + sg * 1.0
            o.append('<path d="M%s %s l-2.2 %s h4.4 z" fill="%s"/>' % (px, py, sg * 3.6, INK))
            T(px, py + sg * 7.2 + (1 if sg > 0 else 0), lab, 2.2, weight=600, mm=True)
    # peatelg
    L(V.AX, ymin + 0.9, V.AX, ymax - 0.9, stroke='#b3261e', stroke_width=0.2, stroke_dasharray='4 1 0.6 1')
    # mõõtjooned
    def dim_h(x0, x1, ymm, txt):
        L(X(x0), ymm, X(x1), ymm, mm=True, stroke=INK, stroke_width=0.18)
        for x in (x0, x1):
            L(X(x), ymm - 1.3, X(x), ymm + 1.3, mm=True, stroke=INK, stroke_width=0.18)
            L(X(x) - 0.9, ymm + 0.9, X(x) + 0.9, ymm - 0.9, mm=True, stroke=INK, stroke_width=0.3)
        T((X(x0) + X(x1)) / 2, ymm - 1.1, txt, 2.3, mm=True)

    def dim_v(y0, y1, xmm, txt):
        L(xmm, Y(y0), xmm, Y(y1), mm=True, stroke=INK, stroke_width=0.18)
        for y in (y0, y1):
            L(xmm - 1.3, Y(y), xmm + 1.3, Y(y), mm=True, stroke=INK, stroke_width=0.18)
            L(xmm - 0.9, Y(y) + 0.9, xmm + 0.9, Y(y) - 0.9, mm=True, stroke=INK, stroke_width=0.3)
        ym_ = (Y(y0) + Y(y1)) / 2
        T(xmm - 1.1, ym_, txt, 2.3, mm=True, extra='transform="rotate(-90 %s %s)"' % (xmm - 1.1, ym_))

    yb = Y(ymin) + 5.5
    dim_h(0, V.WL, yb, n(V.WL, 2)); dim_h(V.WL, V.WL + V.CL, yb, n(V.CL, 2)); dim_h(V.WL + V.CL, V.L, yb, n(V.WL, 2))
    dim_h(0, V.L, yb + 5.5, n(V.L, 2) + ' m')
    dim_v(0, V.CD, X(xmax) + 1.5, n(V.CD, 2))
    dim_v(V.wy0, V.wy1, X(xmin) - 1.5, n(V.WD, 2))
    # mõõtkavajoon
    sx, sy = ML, H - 6.5
    for i in range(10):
        o.append('<rect x="%s" y="%s" width="%s" height="1.4" fill="%s" stroke="%s" stroke-width="0.15"/>' % (
            sx + i * S, sy, S, INK if i % 2 == 0 else '#fff', INK))
    for m in (0, 5, 10):
        T(sx + m * S, sy + 4.3, '%d' % m, 2.2, mm=True)
    T(sx + 10 * S + 2.5, sy + 1.5, 'm · M 1:200', 2.2, 'start', mm=True)
    # põhjakaar
    nx, ny = W - MR - 7, H - 13
    o.append('<circle cx="%s" cy="%s" r="5" fill="none" stroke="%s" stroke-width="0.25"/>' % (nx, ny, INK))
    o.append('<path d="M%s %s l-2.3 7.6 l2.3 -1.6 l2.3 1.6 z" fill="%s"/>' % (nx, ny - 4.4, INK))
    T(nx, ny - 6.2, 'N', 2.8, weight=700, mm=True)
    T(nx, ny + 8.6, 'põhjasuund [KONTROLLIMATA]', 1.9, fill='#55606c', mm=True)
    o.append('</svg>')
    return '\n'.join(o)


# ============================================================ Asendiplaan 1:500
def site_svg(V):
    SS = 2.0
    ox, oy = (OLD_L - V.L) / 2, (OLD_D - V.D) / 2
    xmin, xmax, ymin, ymax = -28, OLD_L + 28, -24, OLD_D + 30
    ML, MR, MT, MB = 8, 8, 14, 20
    W = (xmax - xmin) * SS + ML + MR
    H = (ymax - ymin) * SS + MT + MB
    X = lambda x: round((x - xmin) * SS + ML, 2)
    Y = lambda y: round((ymax - y) * SS + MT, 2)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%smm" height="%smm" viewBox="0 0 %s %s" '
         'font-family="IBM Plex Sans, Segoe UI, Helvetica, Arial, sans-serif">' % (round(W, 1), round(H, 1), round(W, 1), round(H, 1)),
         '<defs><pattern id="hP" width="2.5" height="2.5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
         '<line x1="0" y1="0" x2="0" y2="2.5" stroke="#9aa3ad" stroke-width="0.25"/></pattern></defs>',
         '<rect width="100%%" height="100%%" fill="%s"/>' % PAPER]

    def R(r, **kw):
        at = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
        o.append('<rect x="%s" y="%s" width="%s" height="%s" %s/>' % (
            X(r[0]), Y(r[3]), round((r[2] - r[0]) * SS, 2), round((r[3] - r[1]) * SS, 2), at))

    def T(x, y, s, size=2.5, anchor='middle', weight=400, fill=INK, extra=''):
        o.append('<text x="%s" y="%s" font-size="%s" text-anchor="%s" font-weight="%s" fill="%s" %s>%s</text>' % (
            X(x), Y(y), size, anchor, weight, fill, extra, s))

    def L(x0, y0, x1, y1, **kw):
        at = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
        o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" %s/>' % (X(x0), Y(y0), X(x1), Y(y1), at))

    s = SUM[V.key]
    o.append('<text x="%s" y="8" font-size="4.2" font-weight="600" fill="%s">%s · asendiplaani skeem · M 1:500</text>' % (ML, INK, V.title))
    # väljakud
    T(OLD_L / 2, OLD_D + 24, 'EMAJÕGI', 3.0, weight=600, fill='#2c5f8a')
    T(OLD_L / 2, OLD_D + 19.5, 'park · K1 krundi põhjaosa (ET 5.2 p2: üks krunt peahoone alaga)', 2.3, fill='#3f6b4f')
    T(OLD_L / 2 + 14, OLD_D + 6.5, 'TAGAVÄLJAK', 2.6, 'start', 600, '#55606c')
    T(OLD_L / 2 + 14, -8.5, 'ESIVÄLJAK', 2.6, 'start', 600, '#55606c')
    # vana kontuur
    R((0, 0, OLD_L, OLD_D), fill='none', stroke='#55606c', stroke_width=0.45, stroke_dasharray='3 1.5')
    T(0.5, OLD_D + 1.2, 'lammutatud koolimaja gabariit 87 × 18 m (ehitisealune 1 443 m², EHR 104039296; täpne kuju [KONTROLLIMATA])', 2.1, 'start', fill='#55606c')
    # parkla (tinglik)
    npk = 12 if V is A else 26
    half = npk // 2
    pw = half * 2.5
    for sgn in (-1, 1):
        x0 = -4 - pw if sgn < 0 else OLD_L + 4
        R((x0, -13, x0 + pw, -8), fill='url(#hP)', stroke='#8b96a1', stroke_width=0.25)
        for i in range(1, half):
            L(x0 + i * 2.5, -13, x0 + i * 2.5, -8, stroke='#8b96a1', stroke_width=0.2)
        T(x0 + pw / 2, -16.2, 'avatud parkla %d kohta (asukoht tinglik)' % half, 2.1, fill='#55606c')
    # hoone
    for p in V.parts3d:
        r = p['r']
        rr = (r[0] + ox, r[1] + oy, r[2] + ox, r[3] + oy)
        R(rr, fill='#c9d3cf' if p['fl'] == 2 else '#8fa69d', stroke=INK, stroke_width=0.4)
        # katus: hari ja kelbajooned
        run = (rr[3] - rr[1]) / 2
        zm = (rr[1] + rr[3]) / 2
        xa = rr[0] + run if p['hipW'] else rr[0]
        xb = rr[2] - run if p['hipE'] else rr[2]
        if xa > xb:
            xa = xb = (rr[0] + rr[2]) / 2
        L(xa, zm, xb, zm, stroke='#8a3b2a', stroke_width=0.9)
        if p['hipW']:
            L(rr[0], rr[1], xa, zm, stroke='#8a3b2a', stroke_width=0.3); L(rr[0], rr[3], xa, zm, stroke='#8a3b2a', stroke_width=0.3)
        if p['hipE']:
            L(rr[2], rr[1], xb, zm, stroke='#8a3b2a', stroke_width=0.3); L(rr[2], rr[3], xb, zm, stroke='#8a3b2a', stroke_width=0.3)
    cx = OLD_L / 2
    T(cx - 4.5, oy + V.D * 0.76, '3 k', 2.6, weight=700)
    T(ox + V.WL / 2 + 1.5, oy + V.D * 0.74, '2 k', 2.4, weight=600)
    T(ox + V.L - V.WL / 2 - 1.5, oy + V.D * 0.74, '2 k', 2.4, weight=600)
    # peatelg
    L(cx, -20, cx, OLD_D + 16.5, stroke='#b3261e', stroke_width=0.35, stroke_dasharray='5 1.2 0.8 1.2')
    o.append('<path d="M%s %s l-1.6 4.5 h3.2 z" fill="#b3261e"/>' % (X(cx), Y(OLD_D + 18)))
    T(cx - 1.5, OLD_D + 12.5, 'peatelg: esiväljak → tagaväljak → Emajõgi', 2.2, 'end', fill='#b3261e')
    # harja suuna selgitus
    T(OLD_L + 1, oy + V.D / 2 - 0.6, '← katuseharja suund →', 2.1, 'start', fill='#8a3b2a')
    T(OLD_L + 1, oy + V.D / 2 - 3.6, 'piki ajaloolist pikitelge', 2.0, 'start', fill='#8a3b2a')
    T(OLD_L + 1, oy + V.D / 2 - 6.4, '[KONTROLLIMATA]', 2.0, 'start', fill='#8a3b2a')
    # mõõdud
    T(cx + 1.5, -3.6, 'uus hoone %s × %s m · ehitisealune %s m²' % (n(V.L, 2), n(V.D, 2), n(s['foot'], 2)), 2.4, 'start', 600)
    T(ox / 2, OLD_D / 2 - 0.8, 'varu %s m' % n(ox, 2), 2.0, fill='#55606c')
    T(OLD_L - ox / 2, OLD_D / 2 - 0.8 + (7 if V is B else 0) * 0, '', 2.0)
    # mõõtkavajoon 0-50 m
    sx, sy = ML, H - 8
    for i in range(5):
        o.append('<rect x="%s" y="%s" width="%s" height="1.4" fill="%s" stroke="%s" stroke-width="0.15"/>' % (
            sx + i * 10 * SS, sy, 10 * SS, INK if i % 2 == 0 else '#fff', INK))
    for m in (0, 10, 20, 30, 40, 50):
        o.append('<text x="%s" y="%s" font-size="2.2" text-anchor="middle" fill="%s">%d</text>' % (sx + m * SS, sy + 4.4, INK, m))
    o.append('<text x="%s" y="%s" font-size="2.2" fill="%s">m · M 1:500</text>' % (sx + 50 * SS + 3, sy + 1.5, INK))
    nx, ny = W - MR - 8, H - 14
    o.append('<circle cx="%s" cy="%s" r="5" fill="none" stroke="%s" stroke-width="0.25"/>' % (nx, ny, INK))
    o.append('<path d="M%s %s l-2.3 7.6 l2.3 -1.6 l2.3 1.6 z" fill="%s"/>' % (nx, ny - 4.4, INK))
    o.append('<text x="%s" y="%s" font-size="2.8" font-weight="700" text-anchor="middle" fill="%s">N</text>' % (nx, ny - 6.2, INK))
    o.append('<text x="%s" y="%s" font-size="1.9" text-anchor="middle" fill="#55606c">[KONTROLLIMATA]</text>' % (nx, ny + 8.6))
    o.append('</svg>')
    return '\n'.join(o)


# ============================================================ HTML raam
CSS = """
:root{--bg:#f1f2ef;--surface:#ffffff;--ink:#1d2530;--muted:#5b6672;--line:#d5d9d6;--accent:#2f5d50;
--ok:#1f6b45;--ok-bg:#dff0e6;--warn:#8a5a00;--warn-bg:#fbeecb;--bad:#a1271f;--bad-bg:#f8dcd8;--sheet:#fbfaf6;
--f-display:'IBM Plex Serif',Georgia,serif;--f-body:'IBM Plex Sans','Segoe UI',Helvetica,Arial,sans-serif;--f-mono:'IBM Plex Mono',ui-monospace,Menlo,monospace;
/* paigutus: üks veerg, tehniline leht; joonised omaette keritavatel paberlehtedel */}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;--bg:#14181d;--surface:#1c2228;--ink:#e6e9ec;--muted:#9aa5b0;--line:#2f3841;--accent:#7fc0aa;
--ok:#8fd9b0;--ok-bg:#173526;--warn:#f0c869;--warn-bg:#3a2e10;--bad:#f2a199;--bad-bg:#40191a;}}
:root[data-theme="dark"]{color-scheme:dark;--bg:#14181d;--surface:#1c2228;--ink:#e6e9ec;--muted:#9aa5b0;--line:#2f3841;--accent:#7fc0aa;
--ok:#8fd9b0;--ok-bg:#173526;--warn:#f0c869;--warn-bg:#3a2e10;--bad:#f2a199;--bad-bg:#40191a;}
*{box-sizing:border-box}html,body{margin:0}
body{background:var(--bg);color:var(--ink);font-family:var(--f-body);font-size:15px;line-height:1.5}
main{max-width:1180px;margin:0 auto;padding:28px 20px 56px;display:flex;flex-direction:column;gap:22px}
h1{font-family:var(--f-display);font-weight:600;font-size:28px;line-height:1.2;margin:0;text-wrap:balance}
h2{font-family:var(--f-display);font-weight:600;font-size:20px;margin:0;text-wrap:balance}
h3{font-size:15px;font-weight:600;margin:0}
p{margin:0;max-width:72ch}.lead{color:var(--muted)}
.eyebrow{font-family:var(--f-mono);font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--accent)}
header{display:flex;flex-direction:column;gap:8px}
.note{border-left:3px solid var(--warn);background:var(--warn-bg);color:var(--ink);padding:10px 14px;border-radius:0 6px 6px 0;font-size:14px}
.note b{color:var(--warn)}
section{display:flex;flex-direction:column;gap:12px}
.sheet{background:var(--sheet);border:1px solid var(--line);border-radius:6px;overflow-x:auto;padding:6px}
.sheet svg{display:block}
.bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between}
button{font:inherit;font-size:13px;padding:6px 12px;border:1px solid var(--line);background:var(--surface);color:var(--ink);border-radius:6px;cursor:pointer}
button:hover{border-color:var(--accent)}button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
button[aria-pressed="true"]{background:var(--accent);color:var(--bg);border-color:var(--accent)}
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:6px;background:var(--surface)}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{padding:8px 12px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}
th{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);font-weight:600;white-space:nowrap}
tr:last-child td{border-bottom:0}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;font-family:var(--f-mono);font-size:13px;white-space:nowrap}
tr.sum td{font-weight:600;background:color-mix(in srgb,var(--accent) 8%,transparent)}
.pill{display:inline-block;padding:2px 9px;border-radius:999px;font-size:12px;font-weight:600;white-space:nowrap}
.pill.ok{background:var(--ok-bg);color:var(--ok)}.pill.warn{background:var(--warn-bg);color:var(--warn)}.pill.bad{background:var(--bad-bg);color:var(--bad)}
.kt{font-family:var(--f-mono);font-size:12px;color:var(--warn);font-weight:600}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:16px;display:flex;flex-direction:column;gap:8px}
ul{margin:0;padding-left:20px;display:flex;flex-direction:column;gap:6px;max-width:75ch}
.legend{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:13px;color:var(--muted)}
.legend span{display:inline-flex;align-items:center;gap:6px}
.sw{width:22px;height:12px;display:inline-block;border:1px solid var(--line)}
small{color:var(--muted)}
"""
FONTS = '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Serif:wght@600&display=swap" rel="stylesheet">'
SRC_NOTE = ('<div class="note"><b>Lähtefailid puuduvad.</b> Eritingimused 24139ET1 ja Muinsuskaitseameti seisukoht 5-10/2273-1 ei jõudnud töösessiooni. '
            'Kõik normid ja lähteandmed on võetud ülesande tekstist; viited dokumendipunktidele on edastatud kujul ja originaaliga võrdlemata. '
            'Märge <span class="kt">[KONTROLLIMATA]</span> tähistab eeldust, mille kohta mõõt või allikas puudub.</div>')
KT = '<span class="kt">[KONTROLLIMATA]</span>'


def page(fname, title, search, eyebrow, lead, body, extra_head='', extra_tail=''):
    html = ('<!DOCTYPE html>\n<html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>%s</title>\n<meta name="claude:search" content="%s">\n%s<style>%s</style>%s</head>\n<body><main>'
            '<header><span class="eyebrow">%s</span><h1>%s</h1><p class="lead">%s</p></header>%s\n%s</main>%s</body></html>'
            % (title, search, FONTS, CSS, extra_head, eyebrow, title, lead, SRC_NOTE, body, extra_tail))
    with open(os.path.join(OUT, fname), 'w', encoding='utf-8') as f:
        f.write(html)
    return html


def table(head, rows, numcols=(), cls=None):
    h = ''.join('<th%s>%s</th>' % (' class="num"' if i in numcols else '', c) for i, c in enumerate(head))
    b = ''
    for ri, r in enumerate(rows):
        rc = (cls or {}).get(ri, '')
        b += '<tr%s>' % (' class="%s"' % rc if rc else '') + ''.join(
            '<td%s>%s</td>' % (' class="num"' if i in numcols else '', c) for i, c in enumerate(r)) + '</tr>'
    return '<div class="tw"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (h, b)


EYE = 'Kaagvere mõis · Mõisaköögi tee 7 · eel-eskiis 14.12.2026'

# ------------------------------------------------------------ 1. korruseplaanid
COPYJS = """<script>
document.querySelectorAll('button[data-copy]').forEach(function(b){b.addEventListener('click',function(){
var s=document.getElementById(b.dataset.copy).querySelector('svg');var t=new XMLSerializer().serializeToString(s);
navigator.clipboard.writeText(t).then(function(){b.textContent='SVG kopeeritud';},function(){b.textContent='Kopeerimine ei õnnestunud';});
setTimeout(function(){b.textContent='Kopeeri SVG';},2000);});});
</script>"""
body = ('<section><h2>Kuidas plaane lugeda</h2><div class="legend">'
        '<span><i class="sw" style="background:#2a323d"></i>välissein 450 mm, kandev ja korteritevaheline sein 250 mm, koridorisein 200 mm</span>'
        '<span><i class="sw" style="background:hsl(25 52% 84%)"></i>korter (igaüks oma värviga), number, netopind, tubade arv</span>'
        '<span><i class="sw" style="background:#f4f1e8"></i>ühiskasutatav pind; triibuline ristkülik = trepp, ristiga ruut = lift; kolmnurk = sissepääs</span>'
        '<span><i class="sw" style="border:1.5px dashed #b3261e;background:#fff"></i>U = ettevalmistatud ühendusukse koht seinas; U↕ = ettevalmistatud trepiava koht vahelaes</span>'
        '<span><i class="sw" style="border-top:2px dashed #b3261e;border-bottom:0;border-left:0;border-right:0;height:2px"></i>peatelg</span></div>'
        '<p>Joonised on mõõtkavas 1:200 (1 m = 5 mm), kui printida 100% suuruses; variant A mahub A4 rõhtlehele, variant B A3 rõhtlehele. '
        'Korterisiseseid vaheseinu ei ole joonistatud. Tubade arv on hinnang pinna ja fassaadipikkuse järgi. '
        'Kahekorruseline lahendus koosneb 1. ja 2. korruse plaanist, kolmekorruseline lisab keskosale 3. korruse.</p></section>')
i = 0
for V, bld in ((A, build_A), (B, build_B)):
    s = SUM[V.key]
    body += '<section><h2>%s: ehitisealune pind %s m², %s × %s m</h2>' % (V.title, n(s['foot'], 2), n(V.L, 2), n(V.D, 2))
    for fl in (1, 2, 3):
        i += 1
        F = s['f'][fl - 1]
        cap = '%s · %d korterit · BTA %s m² · korterite netopind %s m²' % (F.name, len(F.apts()), n(F.gross, 2), n(F.net, 2))
        body += ('<div class="bar"><h3>%s</h3><button type="button" data-copy="s%d">Kopeeri SVG</button></div>'
                 '<div class="sheet" id="s%d">%s</div>' % (cap, i, i, plan_svg(V, F, F.name + (' (ainult keskosa)' if fl == 3 else ''))))
    i += 1
    body += ('<div class="bar"><h3>Kelder (skeem): panipaigad, tehnoruumid, jalgrattad %s</h3><button type="button" data-copy="s%d">Kopeeri SVG</button></div>'
             '<div class="sheet" id="s%d">%s</div>' % (KT, i, i, plan_svg(V, s['f'][0], 'kelder (skeem, sõltub säilinud keldrimüüride uuringust)', base=True)))
    body += '</section>'
body += ('<section><h2>Eeldused</h2><ul>'
         '<li>Ilmakaared: ülesande järgi jääb park peahoone alast põhja; esiväljak on eeldatud lõunasse ja tagaväljak pargi ning Emajõe poole. Täpne asimuut ' + KT + '.</li>'
         '<li>Keldri tsoonid on tinglikud. Alles olevate keldrimüüride, sealhulgas mõisaaegsete, asukoht ja seisukord ' + KT + '; uut keldrit ei tohi kavandada enne müüride uuringut.</li>'
         '<li>Rõdud on konsoolsed, kuni 1,5 m sügavad, maapinnale toetumata; terrassid on maapinnal. Kas sellised rõdud arvatakse ehitisealuse pinna hulka ' + KT + '. Variandis A on varu ainult 2,6 m².</li>'
         '<li>Tuleohutus (evakuatsioonitee pikkus, ühe trepikojaga lahendus variandis A), insolatsioon ja parkimisnorm ' + KT + '.</li></ul></section>')
page('1-korruseplaanid.html', 'Kaagvere peahoone korruseplaanid',
     'Kaagvere mõisa endise peahoone asukohale kavandatava korterelamu eel-eskiisi korruseplaanid kahes variandis, mõõtkavas 1:200. '
     'Iga korruse SVG-joonisel on seinad, värvilised korterid netopinnaga, trepikojad, liftid, rõdud ja ühendususte kohad. Jooniseid saab kerida ja SVG-na kopeerida.',
     EYE, 'Variant A (ehitisealune pind kuni 400 m²) ja variant B (umbes 830 m²): 1., 2. ja 3. korrus ning keldri skeem. Põhi on üleval.', body, extra_tail=COPYJS)

# ------------------------------------------------------------ 2. asendiplaan
body = ''
for V in (A, B):
    s = SUM[V.key]
    ox = (OLD_L - V.L) / 2
    oy = (OLD_D - V.D) / 2
    body += ('<section><h2>%s</h2><div class="sheet">%s</div><p>Hoone on paigutatud lammutatud koolimaja gabariidi keskele: otstes jääb varu %s m, '
             'esi- ja tagaküljel %s m. Peasissepääs%s.</p></section>'
             % (V.title, site_svg(V), n(ox, 2), n(oy, 2),
                ' on peateljel esiväljaku poolt, tagaväljakule pääseb sama fuajee kaudu' if V is A else
                'e on kaks, sümmeetriliselt kummalgi pool keskosa; peateljel on keskosa rõdu, mitte uks'))
body += ('<section><h2>Eeldused</h2><ul>'
         '<li>Vana koolimaja mõõdud 87 × 18 m annavad 1 566 m², ehitisealune pind on aga 1 443 m². Hoone ei olnud seega täisristkülik. '
         'Joonisel on gabariitristkülik; tegeliku vundamendi kuju ' + KT + ', mistõttu uue hoone püsimine vana jalajälje sees on tõendatud ainult gabariidi suhtes.</li>'
         '<li>Hoone asend gabariidi sees (tsentreeritud) on eeldus. Kui ajalooline peahoone oli koolimajast lühem ja paiknes nihkes, tuleb hoone siduda ajaloolise peahoone, mitte koolimaja teljega ' + KT + '.</li>'
         '<li>Katuseharja suund on eeldatud piki 87 m pikkust külge. Ajaloolise peahoone harja suund ' + KT + '.</li>'
         '<li>Parklad on joonisel tinglikult esiväljaku servades väljaspool peatelge. Parkla asukoht kaitsevööndis ja esiväljaku suhtes vajab Muinsuskaitseameti seisukohta; '
         'kohtade arv on eeldatud üks koht korteri kohta pluss külalised ' + KT + '.</li>'
         '<li>Kaitsevööndi idaosa kuni kaks hoonet ei ole sellel skeemil, sest nende asukoht ei kuulu ülesandesse.</li></ul></section>')
page('2-asendiplaan.html', 'Kaagvere peahoone asendiplaan',
     'Asendiplaani skeem mõõtkavas 1:500: uus hoone kahes variandis lammutatud koolimaja 87 × 18 m kontuuri sees. '
     'Näha on peatelg esiväljakult tagaväljakule ja Emajõele, katuseharja suund, korruselisus ja tinglik parkla.',
     EYE, 'Uus hoone vana koolimaja gabariidi sees, peatelg ja katuseharja suund. Põhi on üleval.', body)

# ------------------------------------------------------------ 3. pindade tabel
def pairs(V):
    s = SUM[V.key]
    ar = {a['id']: a for f in s['f'] for a in f.apts()}
    seen, out = set(), []
    for f in s['f']:
        for r, i, j in f.U:
            k = frozenset((i, j))
            if k not in seen:
                seen.add(k); out.append((i, j, 'kõrvuti, uks seinas', ar[i]['area'] + ar[j]['area']))
        for r, lab, i, j in f.Uv:
            k = frozenset((i, j))
            if k not in seen:
                seen.add(k); out.append((i, j, 'kohakuti, trepp vahelaes (%s)' % lab, ar[i]['area'] + ar[j]['area']))
    return out, ar


body = '<section><h2>Mahunäitajad</h2>'
rows = []
def both(label, fa, fb, note=''):
    rows.append([label, fa, fb, note])
both('Hoone gabariit', '%s × %s m' % (n(A.L, 2), n(A.D, 2)), '%s × %s m' % (n(B.L, 2), n(B.D, 2)), 'B gabariitristkülik 65,5 × 14,7 = 962,85 m²; 830 m² saavutatakse tiibade tagasiastega')
both('Keskosa', '%s × %s = %s m²' % (n(A.CL, 2), n(A.CD, 2), n(area(A.P_C), 2)), '%s × %s = %s m²' % (n(B.CL, 2), n(B.CD, 2), n(area(B.P_C), 2)), '3 korrust')
both('Tiivad (2 tk)', '2 × %s × %s = %s m²' % (n(A.WL, 2), n(A.WD, 2), n(2 * area(A.P_W), 2)), '2 × %s × %s = %s m²' % (n(B.WL, 2), n(B.WD, 2), n(2 * area(B.P_W), 2)), '2 korrust')
both('<b>Ehitisealune pind</b>', '<b>%s m²</b>' % n(SA['foot'], 2), '<b>%s m²</b>' % n(SB['foot'], 2), 'rõdudeta ' + KT)
both('Kolmekorruselise osa osakaal', n(100 * SA['share3']) + ' %', n(100 * SB['share3']) + ' %', 'ÜP piir 50%')
for k in (0, 1, 2):
    both('BTA %d. korrus' % (k + 1), n(SA['f'][k].gross, 2), n(SB['f'][k].gross, 2), '')
both('<b>BTA kokku, 3-korruseline lahendus</b>', '<b>%s</b>' % n(SA['vers']['3']['bta'], 2), '<b>%s</b>' % n(SB['vers']['3']['bta'], 2), 'maapealne suletud brutopind, keldrita')
both('BTA kokku, 2-korruseline lahendus', n(SA['vers']['2']['bta'], 2), n(SB['vers']['2']['bta'], 2), '')
both('Korterite netopind kokku (3 k)', n(SA['vers']['3']['net'], 2), n(SB['vers']['3']['net'], 2), '')
both('Ühiskasutatav pind kokku (3 k)', n(SA['vers']['3']['comm'], 2), n(SB['vers']['3']['comm'], 2), 'trepikojad, fuajee, koridorid')
wa = SA['vers']['3']['bta'] - SA['vers']['3']['net'] - SA['vers']['3']['comm']
wb = SB['vers']['3']['bta'] - SB['vers']['3']['net'] - SB['vers']['3']['comm']
both('Seinad ja konstruktsioonid (3 k)', '%s (%s %%)' % (n(wa, 2), n(100 * wa / SA['vers']['3']['bta'])), '%s (%s %%)' % (n(wb, 2), n(100 * wb / SB['vers']['3']['bta'])), 'BTA − netopind − ühispind')
both('Kontrollsumma: neto + ühis + seinad', n(SA['vers']['3']['net'] + SA['vers']['3']['comm'] + wa, 2), n(SB['vers']['3']['net'] + SB['vers']['3']['comm'] + wb, 2), 'võrdub BTA-ga')
both('Netopinna osakaal BTA-st (3 k)', n(100 * SA['vers']['3']['net'] / SA['vers']['3']['bta']) + ' %', n(100 * SB['vers']['3']['net'] / SB['vers']['3']['bta']) + ' %', '')
both('Korterite arv (3 k)', '%d' % SA['vers']['3']['n'], '%d' % SB['vers']['3']['n'], '')
both('Keskmine korter (3 k)', n(SA['vers']['3']['net'] / SA['vers']['3']['n']) + ' m²', n(SB['vers']['3']['net'] / SB['vers']['3']['n']) + ' m²', '')
both('Trepikodasid (püstakuid)', '1', '2', '')
ha, hb = heights(A), heights(B)
both('Keskosa räästas / hari', '+%s / +%s m' % (n(ha[1]['eave'], 2), n(ha[1]['ridge'], 2)), '+%s / +%s m' % (n(hb[1]['eave'], 2), n(hb[1]['ridge'], 2)), 'sokkel 0,45 m, korrus 3,10 m, kelpkatus 27°')
both('Tiibade räästas / hari', '+%s / +%s m' % (n(ha[0]['eave'], 2), n(ha[0]['ridge'], 2)), '+%s / +%s m' % (n(hb[0]['eave'], 2), n(hb[0]['ridge'], 2)), '')
body += table(['Näitaja', 'Variant A', 'Variant B', 'Märkus'], rows, numcols=(1, 2)) + '</section>'

body += '<section><h2>Kahe- ja kolmekorruseline lahendus</h2><p>Sama plaan kolmes kõrguslikus lahenduses. Kolmas rida kordab 18. sajandi peahoone siluetti, kus keskosa oli kahe- ja otsad ühekorruselised.</p>'
rows = []
for key in ('3', '2', '21'):
    va, vb = SA['vers'][key], SB['vers'][key]
    hA, hB = heights(A, key), heights(B, key)
    rows.append([va['name'], '%d' % va['n'], n(va['net'], 2), n(va['net'] / va['n']), '+' + n(hA[1]['ridge'], 2),
                 '%d' % vb['n'], n(vb['net'], 2), n(vb['net'] / vb['n']), '+' + n(hB[1]['ridge'], 2)])
body += table(['Lahendus', 'A kortereid', 'A neto m²', 'A keskm. m²', 'A hari m', 'B kortereid', 'B neto m²', 'B keskm. m²', 'B hari m'], rows, numcols=(1, 2, 3, 4, 5, 6, 7, 8))
body += ('<p>Kahekorruselises lahenduses on keskosa ja tiivad sama räästakõrgusega; keskosa eristub ainult suurema sügavuse ja kõrgema katuse kaudu. '
         'Nõue, et keskosa oleks selgelt kõrgem, on täidetud kolmekorruselises ja 2/1-lahenduses.</p></section>')

for V in (A, B):
    s = SUM[V.key]
    body += '<section><h2>%s: korterite loetelu</h2>' % V.title
    rows, cls = [], {}
    for f in s['f']:
        for a in f.apts():
            rows.append([a['id'], f.name, a['pos'], a['asp'], '%d' % a['rooms'], n(a['area'], 2)])
        cls[len(rows)] = 'sum'
        rows.append(['', f.name + ' kokku', '%d korterit' % len(f.apts()), '', '', n(f.net, 2)])
    cls[len(rows)] = 'sum'
    v3 = s['vers']['3']
    rows.append(['', 'Kokku 3-korruseline lahendus', '%d korterit' % v3['n'], '', '', n(v3['net'], 2)])
    body += table(['Korter', 'Korrus', 'Asend', 'Aknad (ilmakaar)', 'Tube', 'Netopind m²'], rows, numcols=(4, 5), cls=cls)
    pr, ar = pairs(V)
    body += '<h3>Ühendatud korteripaaride võimalikud suurused</h3>'
    rows = [['%s + %s' % (i, j), kind, n(ar[i]['area'], 2) + ' + ' + n(ar[j]['area'], 2), n(t, 2)] for i, j, kind, t in pr]
    body += table(['Paar', 'Ühenduse liik', 'Liidetavad m²', 'Ühendatud netopind m²'], rows, numcols=(2, 3))
    if V is B:
        body += ('<p>Kolme korteri liitmine on samuti ette valmistatud: tiiva otsakorter koos mõlema sisemise korteriga annab %s m² '
                 '(lisaks saab liita koridori lõpuosa). Neli paari liites väheneb 24 korterit 20-ks.</p>'
                 % n(ar['B-101']['area'] + ar['B-102']['area'] + ar['B-103']['area'], 2))
    body += '</section>'

body += '<section><h2>Kelder ja parkimine</h2>'
rows = []
for V in (A, B):
    for lab, r in basement(V):
        rows.append([V.title, lab, n(area(r), 2)])
body += table(['Variant', 'Tsoon', 'Pind m²'], rows, numcols=(2,))
body += ('<ul><li>Panipaigad, tehnoruumid ja jalgrattaruum on hoone keldris, et krundile ei lisanduks abihooneid. '
         'ET 5.3 p3 lubab peahoone asukohale ühe või kaks hoonet; abihoone loetaks tõenäoliselt üheks neist.</li>'
         '<li>Autod pargivad krundil avatud parklas, mis ei ole ehitisealune pind: variant A 12 kohta, variant B 26 kohta ' + KT + '.</li>'
         '<li>K1 ehitisealune pind kokku: variant A %s m², variant B %s m² (piir 1 000 m²; B varu %s m²). '
         'Eeldus: K1 krundil ei ole teisi hooneid ' % (n(SA['foot'], 2), n(SB['foot'], 2), n(1000 - SB['foot'], 2)) + KT + '.</li></ul></section>')
body += ('<section><h2>Arvutusreeglid</h2><ul>'
         '<li>Kõik pinnad on arvutatud mudeli koordinaatidest. Ehitisealune pind ja BTA on välisseinte välispindade järgi.</li>'
         '<li>Korteri netopind on korterit piiravate seinte sisepindade vaheline pind. Korterisiseseid vaheseinu ei ole maha arvatud; tegelik netopind tuleb umbes 4–5% väiksem.</li>'
         '<li>Korterisiseste kandvate seinte avade pinda (kuni 0,6 m² korteri kohta) ei ole netopinna hulka arvatud.</li>'
         '<li>Kontroll: iga korruse BTA = korterite netopind + ühispind + seinad. Programm kontrollib ka, et ruumid ei kattu ega ulatu välisseintest välja.</li></ul></section>')
page('3-pindade-tabel.html', 'Kaagvere peahoone pindade tabel',
     'Pindade tabel Kaagvere mõisa peahoone asukoha korterelamu eel-eskiisile: ehitisealune pind, suletud brutopind korruste kaupa, netopind, ühispind, '
     'iga korteri pind ja tubade arv ning ühendatud korteripaaride suurused variantides A ja B.',
     EYE, 'Variantide A ja B pinnad on arvutatud samast koordinaatmudelist, millest on joonistatud plaanid ja 3D-mudel.', body)

# ------------------------------------------------------------ 5. kontrolltabel
OK, BAD, WARN = '<span class="pill ok">vastab</span>', '<span class="pill bad">ei vasta</span>', '<span class="pill warn">vajab ET muutmist</span>'
ha3, hb3 = heights(A)[1]['ridge'], heights(B)[1]['ridge']
C = [
 ('Hoonestus on tajutav ühe arhitektuurse tervikuna ja markeerib ajaloolist peahoonet', 'MKA seisukoht 5-10/2273-1 (11.12.2026)',
  'Üks sümmeetriline kolmeosaline hoone, kõrgem keskosa, peasissepääs teljel', 'Üks sümmeetriline kolmeosaline hoone, 26 m laiune kõrgem keskosa; teljel rõdu, mitte uks', OK, OK,
  'Hinnanguline; otsustab Muinsuskaitseamet'),
 ('Mitte kaks galeriiga ühendatud ridaelamumahtu', 'MKA seisukoht 5-10/2273-1', 'Üks maht, galeriid ei ole', 'Üks maht, galeriid ei ole', OK, OK, ''),
 ('Peahoone asukohal üks või kaks uut hoonet', 'ET 24139ET1 p 5.3 p3', '1 hoone, abihooneid ei ole', '1 hoone, abihooneid ei ole', OK, OK, ''),
 ('Kinnistul üks põhihoone', 'Kastre ÜP', '1 põhihoone K1-l', '1 põhihoone K1-l', OK, OK, 'Kaitsevööndi idaosa kaks hoonet on eraldi küsimus ' + KT),
 ('Uushoonestuse ehitisealune pind kokku kuni 1 440 m²', 'ET p 5.3 p3', n(SA['foot'], 2) + ' m²', n(SB['foot'], 2) + ' m²', OK, OK, ''),
 ('Ühe hoone suurim ehitisealune pind kuni 400 m²', 'ET p 5.3 p3', n(SA['foot'], 2) + ' m² (varu 2,6 m²)', n(SB['foot'], 2) + ' m²', OK, WARN,
  'Rõdude arvestus ' + KT + '; A varu on väike'),
 ('Uus hoone kuni lammutatud koolihoone mahus (1 440 m², 3 korrust + katusekorrus)', 'ET lk 21', n(SA['foot'], 2) + ' m², 3 korrust', n(SB['foot'], 2) + ' m², 3 korrust', OK, OK,
  'ET lk 21 ja p 5.3 p3 on omavahel pinges: tekst lubab ühte kuni 1 440 m² hoonet, punkt piirab ühe hoone 400 m²-ga'),
 ('Täiskorruseid kuni 3 + katusekorrus', 'ET p 5.3 p3', '3 keskel, 2 tiibades; katusekorrust ei kasutata', '3 keskel, 2 tiibades; katusekorrust ei kasutata', OK, OK, ''),
 ('Korterelamu kuni 3 korrust', 'Kastre ÜP', '3', '3', OK, OK, 'Kas ÜP loeb katusekorruse korruseks ' + KT + '; seetõttu on katusealune jäetud kasutamata'),
 ('Kõrgus kuni 19 m', 'ET p 5.3 p3', '+' + n(ha3, 2) + ' m', '+' + n(hb3, 2) + ' m', OK, OK, 'Mõõdetud tinglikust maapinnast ±0,00; maapinna kõrgused ' + KT),
 ('Harjakõrgus kuni 14 m', 'Kastre ÜP', '+%s m (varu %s m)' % (n(ha3, 2), n(14 - ha3, 2)), '+%s m (varu %s m)' % (n(hb3, 2), n(14 - hb3, 2)), OK, OK,
  'B varu on 20 cm: korruse kõrgus 3,10 m ja katusekalle 27° on selle piiri järgi valitud'),
 ('Katus viil- või kelpkatus', 'ET p 5.3 p3', 'Kelpkatus 27°', 'Kelpkatus 27°', OK, OK, 'Vähim lubatud kalle ' + KT),
 ('Katuseharja suund järgib ajaloolise peahoone harja suunda ja/või on sellega risti', 'ET p 5.3 p3', 'Harjad piki pikitelge', 'Harjad piki pikitelge', OK, OK,
  'Ajaloolise harja suund eeldatud piki 87 m külge ' + KT),
 ('Hoone on vana koolimaja jalajälje sees', 'Ülesande lähteandmed; ET tabel 1', 'Gabariidi 87 × 18 m sees, varu otstes 27,2 m', 'Gabariidi 87 × 18 m sees, varu otstes 10,75 m', OK, OK,
  'Tegeliku 1 443 m² jalajälje kuju ' + KT),
 ('Krundi K1 ehitisealune pind kuni 1 000 m² ja kuni 20%', 'Kastre ÜP', '%s m² (%s %%)' % (n(SA['foot'], 2), n(100 * SA['foot'] / K1_AREA)), '%s m² (%s %%)' % (n(SB['foot'], 2), n(100 * SB['foot'] / K1_AREA)), OK, OK,
  'Eeldus: K1-l ei ole teisi hooneid ' + KT),
 ('Kolmekorruseline osa kuni 50% ehitisealusest pinnast', 'Kastre ÜP', n(100 * SA['share3']) + ' %', n(100 * SB['share3']) + ' %', OK, OK, ''),
 ('Kuni 2 püstakut', 'Kastre ÜP', '1 trepikoda', '2 trepikoda', OK, OK, 'Püstak on tõlgendatud trepikojana ' + KT),
 ('Vähemalt 250 m² krundipinda korteri kohta', 'Kastre ÜP', '%s m² korteri kohta (10 korterit)' % n(K1_AREA / 10), '%s m² korteri kohta (24 korterit)' % n(K1_AREA / 24), OK, OK, 'K1 = 17 988 m²'),
 ('Umbes 20 korterit', 'Ülesande eesmärk', '10 (2 korrusega 8)', '24 (2 korrusega 20; paare liites 20)', BAD, OK,
  'A-s tuleks 20 korteri keskmiseks pinnaks umbes 34 m²; puuduvad 10 ühikut peaksid tulema kaitsevööndi idaosa hoonetest'),
 ('Korterid korruse kaupa, mitte läbi kahe korruse boksid', 'Ülesande eesmärk', 'Kõik korterid ühel korrusel', 'Kõik korterid ühel korrusel', OK, OK, ''),
 ('Naaberkorterid on hiljem ühendatavad', 'Ülesande eesmärk', '2 ühendust seinas korruse kohta, 6 trepiava kohta vahelaes', '8 ühendust seinas 1.–2. korrusel, 4 kolmandal; 10 trepiava kohta', OK, OK, 'Avade kohad tuleb kandekonstruktsioonis ette näha sillustega'),
 ('Kvaliteetsed ja naturaalsed materjalid; matkivad materjalid ja erksad värvid keelatud', 'ET p 5.3 p5–p6', 'Kavatsus: lubikrohv, looduskivist sokkel, savikivi- või valtsplekk-katus, puitaknad', 'Sama', OK, OK,
  'Eel-eskiis materjale ei tõenda; kontrollitakse projektis'),
 ('Peahoone alune ala ja põhja jääv park jäävad üheks krundiks', 'ET p 5.2 p2', 'Krundijaotust ei muudeta', 'Krundijaotust ei muudeta', OK, OK, ''),
 ('Parkimine, tehnoruumid, panipaigad, jalgrattad hoones või krundil', 'Ülesande eesmärk', 'Kelder + avatud parkla 12 kohta', 'Kelder + avatud parkla 26 kohta', OK, OK,
  'Kelder sõltub keldrimüüride uuringust; parkla asukoht vajab MKA seisukohta ' + KT),
]
rows = [[a, b, c, e, d, f, g] for a, b, c, d, e, f, g in C]
na = sum(1 for r in C if r[4] == OK); nb = sum(1 for r in C if r[5] == OK)
body = ('<section><h2>Kokkuvõte</h2><div class="grid">'
        '<div class="card"><h3>Variant A</h3><p>%d nõuet %d-st on täidetud. Täitmata on 20 korteri eesmärk: hoonesse mahub mõistliku suurusega 10 korterit.</p></div>'
        '<div class="card"><h3>Variant B</h3><p>%d nõuet %d-st on täidetud. Üks nõue vajab eritingimuste muutmist: ühe hoone ehitisealune pind ületab 400 m² piiri.</p></div>'
        '</div></section>' % (na, len(C), nb, len(C)))
body += '<section><h2>Nõuded ridade kaupa</h2>' + table(['Nõue', 'Allikas (dokument ja punkt)', 'Variant A', 'A hinnang', 'Variant B', 'B hinnang', 'Märkus'], rows) + '</section>'
body += ('<section><h2>Mida see tabel ei tõenda</h2><ul>'
         '<li>Allikaviited on ülesande tekstist. Eritingimuste ja Muinsuskaitseameti kirja sõnastust ei saanud kontrollida, sest failid puudusid.</li>'
         '<li>Kastre üldplaneeringu nõuded on võetud ülesandes antud kujul; üldplaneeringu teksti ei ole loetud.</li>'
         '<li>Hinnang „vastab“ koos märkega ' + KT + ' tähendab, et vastavus kehtib nimetatud eeldusel.</li></ul></section>')
page('5-kontrolltabel.html', 'Kaagvere peahoone nõuete kontrolltabel',
     'Kontrolltabel, mis võrdleb Kaagvere peahoone eel-eskiisi variante A ja B muinsuskaitse eritingimuste, Muinsuskaitseameti seisukoha ja Kastre üldplaneeringu nõuetega. '
     'Iga nõue on eraldi real koos allika, mõlema variandi näitaja ja hinnanguga vastab, ei vasta või vajab eritingimuste muutmist.',
     EYE, 'Iga eritingimuste, Muinsuskaitseameti ja üldplaneeringu nõue eraldi real, mõlema variandi kohta.', body)

# ------------------------------------------------------------ 6. võrdlus
v3a, v3b = SA['vers']['3'], SB['vers']['3']
rows = [
 ['Ehitisealune pind', n(SA['foot'], 2) + ' m²', n(SB['foot'], 2) + ' m²'],
 ['Kortereid, 3-korruseline', '%d' % v3a['n'], '%d' % v3b['n']],
 ['Kortereid, 2-korruseline', '%d' % SA['vers']['2']['n'], '%d' % SB['vers']['2']['n']],
 ['Keskmine korter (3 k)', n(v3a['net'] / v3a['n']) + ' m²', n(v3b['net'] / v3b['n']) + ' m²'],
 ['Korterite suurusvahemik', '54,8–71,3 m²', '47,3–82,4 m²'],
 ['Korterite netopind kokku (3 k)', n(v3a['net'], 2) + ' m²', n(v3b['net'], 2) + ' m²'],
 ['Netopinna osakaal BTA-st', n(100 * v3a['net'] / v3a['bta']) + ' %', n(100 * v3b['net'] / v3b['bta']) + ' %'],
 ['Ainult põhja avanevaid kortereid', '0 (kõik nurga- või läbi maja korterid)', '10 korterit 24-st'],
 ['Trepikodasid', '1', '2'],
 ['Harja kõrgus', '+' + n(ha3, 2) + ' m', '+' + n(hb3, 2) + ' m'],
 ['Hoone pikkus võrreldes vana gabariidiga (87 m)', n(100 * A.L / 87) + ' %', n(100 * B.L / 87) + ' %'],
 ['Eritingimuste muutmine', 'ei ole vaja', 'vaja: ET p 5.3 p3 (ühe hoone 400 m² piir)'],
]
body = '<section><h2>Arvud kõrvuti</h2>' + table(['Näitaja', 'Variant A', 'Variant B'], rows, numcols=(1, 2)) + '</section>'
body += ('<section><h2>Soovitus</h2><p>Arhitektile tasub lähteülesandeks anda variant B ja küsida Muinsuskaitseametilt eritingimuste punkti 5.3 p3 muutmist. '
         'Põhjendus on eritingimustes endas: lk 21 lubab uut hoonet lammutatud koolihoone mahus kuni 1 440 m², ja Muinsuskaitseameti 11.12.2026 nõue ühe arhitektuurse terviku kohta '
         'on 400 m² piiriga raskesti ühitatav. Variant A jääb varuvariandiks juhuks, kui eritingimusi ei muudeta; siis tuleb 20 ühiku eesmärk jagada peahoone ja kaitsevööndi idaosa hoonete vahel.</p></section>')
body += ('<section><div class="grid">'
         '<div class="card"><h3>Variant A: tugevused Muinsuskaitseameti silmis</h3><ul>'
         '<li>Vastab kehtivatele eritingimustele, uut kooskõlastusringi ei ole vaja.</li>'
         '<li>Üks kompaktne sümmeetriline maht, peasissepääs ja läbiv fuajee peateljel.</li>'
         '<li>Kõik korterid on nurgakorterid või läbi maja, 55–71 m².</li>'
         '<li>Väike maht koormab parki ja vaateid kõige vähem.</li></ul></div>'
         '<div class="card"><h3>Variant A: nõrgad kohad</h3><ul>'
         '<li>Hoone on 32,6 m pikk, ajaloolise peahoone koht oli 87 m. Maht võib mõjuda villana, mitte peahoone markeeringuna; just seda tervikut Muinsuskaitseamet nõuab.</li>'
         '<li>10 korterit, mitte 20. Kakskümmend ühikut mahuks ainult umbes 34 m² suurustena.</li>'
         '<li>Ehitisealuse pinna varu on 2,6 m²; kui rõdud loetakse ehitisealuse pinna hulka, tuleb hoonet lühendada.</li>'
         '<li>Ühispind on suur: üks trepikoda ja fuajee võtavad 16,7% suletud brutopinnast.</li>'
         '<li>Keskosa on ruudulähedane (15 × 13 m), kelpkatuse hari on ainult 2 m pikk ja katus mõjub telkkatusena.</li></ul></div>'
         '<div class="card"><h3>Variant B: tugevused Muinsuskaitseameti silmis</h3><ul>'
         '<li>65,5 m pikkune kolmeosaline maht täidab peahoone koha ja loeb selgelt ühe hoonena, mitte kahe ridaelamuna.</li>'
         '<li>Proportsioon vastab mõisa peahoonele: 26 m laiune kolmekorruseline keskosa, madalamad 19,75 m tiivad, keskosa 1,7 m eenduv.</li>'
         '<li>Jääb vana koolimaja gabariidi ja eritingimuste lk 21 mahu sisse (829 m² lubatud 1 440-st).</li>'
         '<li>24 korterit katavad 20 ühiku eesmärgi üksi; idaosa hooned ei ole selleks vajalikud.</li></ul></div>'
         '<div class="card"><h3>Variant B: nõrgad kohad</h3><ul>'
         '<li>Vajab eritingimuste muutmist; ajakulu ja tulemus ei ole ette teada.</li>'
         '<li>Peateljel ei ole sissepääsu: kaks trepikoda on keskosa otstes. Kui Muinsuskaitseamet nõuab teljel ust, kaob keskosast üks korter korruse kohta.</li>'
         '<li>10 korterit 24-st avanevad ainult põhja. Vaade on pargile ja Emajõele, kuid päikest ei ole; ühendusuks lõunapoolse naabriga lahendab selle ainult liitmisel.</li>'
         '<li>Tiiva sisemised korterid on 4,3 m sügavad ja 11 m laiad: valgust on palju, kuid plaan on ahtake.</li>'
         '<li>Harja kõrguse varu üldplaneeringu 14 m piirini on 20 cm. Kõrgemad korrused või järsem katus ei mahu.</li>'
         '<li>26 parkimiskohta esiväljaku lähedal on Muinsuskaitseameti jaoks tõenäoliselt suurem küsimus kui hoone ise.</li></ul></div>'
         '</div></section>')
body += ('<section><h2>Mõlema variandi ühised riskid</h2><ul>'
         '<li>Üldplaneering lubab kinnistul ühe põhihoone, Muinsuskaitseamet aga nõustub idaosas veel kuni kahe hoonega. Koos peahoonega teeb see kinnistul kuni kolm hoonet; see vastuolu tuleb lahendada enne, kui 20 ühikut hoonete vahel jagada.</li>'
         '<li>Alles olevad keldrimüürid, osalt mõisaaegsed, võivad muuta hoone asendit ja keldri kasutust. Müüride mõõdistus peaks eelnema arhitekti tööle.</li>'
         '<li>Korruse kõrgus 3,10 m on mõisa peahoone kohta madal. Selle tingib üldplaneeringu 14 m harjakõrgus; eritingimuste 19 m lubaks esinduslikumaid korruseid.</li>'
         '<li>Kahekorruselises lahenduses kaob keskosa ja tiibade kõrguste vahe. Silueti nõue on täidetud ainult siis, kui keskosa on tiibadest korruse võrra kõrgem.</li></ul></section>')
page('6-vordlus.html', 'Kaagvere peahoone variantide võrdlus',
     'Lühike võrdlus Kaagvere mõisa peahoone asukoha korterelamu eel-eskiisi variantidest A ja B: korterite arv, keskmine korteri suurus ning tugevused ja nõrgad kohad Muinsuskaitseameti seisukohalt. '
     'Lehel on võrdlustabel, soovitus ja ühised riskid.',
     EYE, 'Variant A (kuni 400 m², eritingimusi muutmata) ja variant B (umbes 830 m², eritingimuste muutmisega).', body)

# ------------------------------------------------------------ 4. 3D mudel
D3 = dict(socle=SOCLE, fh=FH, corn=CORN, pitch=PITCH, oldL=OLD_L, oldD=OLD_D, variants=[])
for V in (A, B):
    D3['variants'].append(dict(key=V.key, L=V.L, D=V.D, ox=(OLD_L - V.L) / 2, oy=(OLD_D - V.D) / 2, foot=SUM[V.key]['foot'],
                               parts=[dict(x0=p['r'][0], y0=p['r'][1], x1=p['r'][2], y1=p['r'][3], fl=p['fl'], hipW=p['hipW'], hipE=p['hipE']) for p in V.parts3d]))
rows = []
for key, nm in (('3', '3 korrust keskel, 2 tiibades'), ('2', '2 korrust kogu hoones')):
    for V in (A, B):
        h = heights(V, key)
        rows.append([V.title, nm, '%d / %d' % (h[1]['fl'], h[0]['fl']), '+' + n(h[1]['eave'], 2), '+' + n(h[1]['ridge'], 2), '+' + n(h[0]['eave'], 2), '+' + n(h[0]['ridge'], 2)])
JS3 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model3d.js'), encoding='utf-8').read()
body = ('<section><div class="bar"><div class="bar" role="group" aria-label="Vaade">'
        '<button type="button" id="v-iso" aria-pressed="true">Ülevaade</button>'
        '<button type="button" id="v-front" aria-pressed="false">Vaade esiväljakult</button>'
        '<button type="button" id="v-back" aria-pressed="false">Vaade tagaväljakult</button></div>'
        '<div class="bar" role="group" aria-label="Fookus">'
        '<button type="button" id="f-both" aria-pressed="true">Mõlemad</button>'
        '<button type="button" id="f-A" aria-pressed="false">Variant A</button>'
        '<button type="button" id="f-B" aria-pressed="false">Variant B</button></div>'
        '<div class="bar" role="group" aria-label="Korruselisus">'
        '<button type="button" id="m-3" aria-pressed="true">3 korrust keskel</button>'
        '<button type="button" id="m-2" aria-pressed="false">2 korrust</button></div></div>'
        '<div id="stage" style="position:relative;height:540px;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:var(--surface)">'
        '<div id="labels" style="position:absolute;inset:0;pointer-events:none;font-size:12px"></div>'
        '<p id="fallback" style="position:absolute;inset:0;margin:auto;height:3em;text-align:center;color:var(--muted);display:none">3D-mudelit ei saanud laadida. Kõrgused on allolevas tabelis.</p></div>'
        '<p><small>Pööra hiirega lohistades, suumi rullikuga, nihuta parema klahviga. Katkendjoon maapinnal on lammutatud koolimaja gabariit 87 × 18 m. '
        'Aknad on tinglikud ja näitavad ainult korruste jaotust.</small></p></section>'
        '<section><h2>Kõrgused</h2>' + table(['Variant', 'Lahendus', 'Korruseid kesk / tiib', 'Keskosa räästas m', 'Keskosa hari m', 'Tiiva räästas m', 'Tiiva hari m'], rows, numcols=(2, 3, 4, 5, 6)) +
        '<p>Sokkel 0,45 m, korruse kõrgus 3,10 m, karniis 0,30 m, kelpkatuse kalle 27°. Kõrgused on tinglikust maapinnast ±0,00; maapinna tegelikud kõrgused ' + KT + '. '
        'Üldplaneeringu harjakõrguse piir on 14 m, eritingimuste kõrguspiir 19 m.</p></section>')
tail = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
        '<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>'
        '<script>const DATA=%s;\n%s</script>' % (json.dumps(D3), JS3))
page('4-mahumudel.html', 'Kaagvere peahoone mahumudel',
     'Pööratav kolmemõõtmeline mahumudel Kaagvere mõisa peahoone asukoha korterelamu eel-eskiisist, variandid A ja B kõrvuti. '
     'Näha on korrused, kelpkatuse kuju ja kalle, harja ja räästa kõrgused ning vana koolimaja kontuur; nuppudega saab valida vaate esiväljakult või tagaväljakult ja kahe- või kolmekorruselise lahenduse.',
     EYE, 'Variandid A ja B kõrvuti samas mõõtkavas: korrused, katuse kuju, keskosa ja tiibade kõrgused.', body, extra_tail=tail)
print('ok', os.listdir(OUT))
