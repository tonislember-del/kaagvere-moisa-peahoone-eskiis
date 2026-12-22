# -*- coding: utf-8 -*-
"""Kaagvere: variandid A (10) ja B (10 -> 20) lõpuni: korruseplaanid 1:200, lõiked, asendiplaan parkimise ja varjualusega, kolm välisviimistlust."""
import os, math, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import concepts as C
    import round6 as R6
from concepts import n, SOCLE, FH, KT, tbl
FL, TD = R6.FL, R6.TD
EXT, PW = 0.45, 0.30
INK, WALLC = '#1d2530', '#3b3f45'
HUES = ['#e8b4a0', '#f0d49a', '#b9d7a8', '#9fd0c8', '#a9c4e8', '#c9b3e3', '#e9b0cc', '#d6c7a1', '#b5cfb0', '#f2bf8f']
TX0, TX1, TY0, TY1 = 2.0, 13.6, 4.0, 17.0
IX0, IX1, IY0, IY1 = TX0 + EXT, TX1 - EXT, TY0 + EXT, TY1 - EXT
CORE = (5.6, IY0, 10.0, 8.65)                             # trepikoda ja lift koos seintega
DW = (7.65, 8.65, 7.95, IY1)                              # torniosa korteritevaheline sein
area = lambda r: max(0.0, r[2] - r[0]) * max(0.0, r[3] - r[1])


def clip(r, b):
    q = (max(r[0], b[0]), max(r[1], b[1]), min(r[2], b[2]), min(r[3], b[3]))
    return q if q[2] > q[0] + 1e-9 and q[3] > q[1] + 1e-9 else None


def part(level, pos, neg):
    """Üks tasand ühest ühikust: pos-ristkülikud miinus neg-ristkülikud (neg lõigatakse pos sisse)."""
    pos = [p for p in pos if p]
    ng = []
    for kind, r in neg:
        for p in pos:
            q = clip(r, p)
            if q:
                ng.append((kind, q))
    return dict(level=level, pos=pos, neg=ng, a=sum(area(p) for p in pos) - sum(area(q) for _, q in ng))


def model(v):
    a, w = v.ait, v.wing
    tst, nb, bw = a.st, v.nb, w.L / v.nb
    WY0, WY1 = w.y0, w.y1
    units, chk = [], []
    # ---- torniosa
    Wr = [(IX0, IY0, CORE[0], CORE[3]), (IX0, CORE[3], DW[0], IY1)]
    Er = [(CORE[2], IY0, IX1, CORE[3]), (DW[2], CORE[3], IX1, IY1)]
    lg = next(g for g in v.logg if g['side'] == 'N' and g['x1'] <= TX1)
    wt = v.roof[-1]
    for k in range(tst + 1):
        attic = k == tst
        neg = []
        if attic:
            d = max(0.0, (1.6 - a.knee) / a.t)
            ub = (TX0 + d, IY0, TX1 - d, IY1)
            ub = (max(ub[0], IX0), IY0, min(ub[2], IX1), IY1)
            neg = [('T', (wt['x0'], wt['y0'], wt['x1'], wt['y1']))]
        else:
            ub = (IX0, IY0, IX1, IY1)
            if k >= 1:
                neg = [('L', (lg['x0'], lg['y0'], lg['x1'], lg['y1']))]
        pw, pe = part(k, [clip(r, ub) for r in Wr], neg), part(k, [clip(r, ub) for r in Er], neg)
        nm = 'katusekorrus' if attic else '%d. korrus' % (k + 1)
        if v.split:
            o = len({u['off'] for u in units}) + 1
            units += [dict(id='%da' % o, off=o, where='Torniosa, ' + nm + ', läänepool', parts=[pw]),
                      dict(id='%db' % o, off=o, where='Torniosa, ' + nm + ', idapool', parts=[pe])]
        elif attic:
            mid = part(k, [clip(DW, ub)], [])
            both = dict(level=k, pos=pw['pos'] + pe['pos'] + mid['pos'], neg=pw['neg'] + pe['neg'], a=pw['a'] + pe['a'] + mid['a'])
            units.append(dict(id='K%d' % (len(units) + 1), off=len(units) + 1, where='Torniosa, katusekorrus', parts=[both]))
        else:
            for p, side in ((pw, 'läänepool'), (pe, 'idapool')):
                units.append(dict(id='K%d' % (len(units) + 1), off=len(units) + 1, where='Torniosa, %s, %s' % (nm, side), parts=[p]))
        if not attic:
            tot = pw['a'] + pe['a'] + sum(area(q) for _, q in pw['neg'] + pe['neg']) + area(CORE) + area(DW)
            assert abs(tot - area((IX0, IY0, IX1, IY1))) < 1e-6, (v.key, k, tot)
    # ---- tiib
    v.bayinfo = []
    for i in range(nb):
        bx0 = w.x0 + i * bw; xc = bx0 + bw / 2
        ix0, ix1 = bx0 + PW / 2, bx0 + bw - (EXT if i == nb - 1 else PW / 2)
        e = v.e_at(xc); ridge = e + w.rise
        rt = v.roof[i]
        lgs = [g for g in v.logg if g['side'] == 'S' and g['x0'] >= bx0 and g['x1'] <= bx0 + bw]
        lge = [g for g in v.logg if g['side'] == 'E'] if i == nb - 1 else []
        lv = {}
        for k in range(4):
            f = FL[k]
            if k and ridge - f < 2.5:
                break
            d = 0.0 if k == 0 else max(0.0, (1.6 - (e - f)) / w.t)
            ub = (ix0, max(WY0 + EXT, WY0 + d), ix1, min(WY1 - EXT, WY1 - d))
            if ub[3] - ub[1] < 2.4:
                break
            lv[k] = ub
        top = max(lv)
        v.bayinfo.append(dict(i=i + 1, x0=bx0, x1=bx0 + bw, ix0=ix0, ix1=ix1, e=e, ridge=ridge, lv=lv, rt=rt))
        stair = (ix0, 8.4, ix0 + 1.0, 12.0)
        entry = (ix1 - 1.1, WY0 + EXT, ix1, WY0 + EXT + 4.5)
        parts = []
        for k, ub in lv.items():
            neg = []
            if abs(rt['f'] - FL[k]) < 1e-6:
                neg.append(('T', (rt['x0'], rt['y0'], rt['x1'], rt['y1'])))
            if k == 1:
                neg += [('L', (g['x0'], g['y0'], g['x1'], g['y1'])) for g in lgs + lge]
            if v.split:
                if k == 0:
                    neg.append(('S', entry))
                elif k == 1:
                    neg.append(('S', (entry[0], entry[1], entry[2], entry[1] + 3.0)))
                if 1 <= k < top:
                    neg.append(('S', stair))
            elif k < top:
                neg.append(('S', stair))
            p = part(k, [ub], neg)
            parts.append(p)
            chk.append(abs(p['a'] + sum(area(q) for _, q in p['neg']) - area(ub)))
        if v.split:
            o = len({u['off'] for u in units}) + 1
            units += [dict(id='%da' % o, off=o, where='Tiib, sektsioon %d, alumine' % (i + 1), parts=parts[:1]),
                      dict(id='%db' % o, off=o, where='Tiib, sektsioon %d, ülemine' % (i + 1), parts=parts[1:])]
        else:
            units.append(dict(id='B%d' % (i + 1), off=len(units) + 1, where='Tiib, boks %d' % (i + 1), parts=parts))
    assert max(chk) < 1e-6
    for u in units:
        u['a'] = sum(p['a'] for p in u['parts'])
        u['rooms'] = 1 if u['a'] < 36 else 2 if u['a'] < 56 else 3 if u['a'] < 82 else 4 if u['a'] < 110 else 5
        u['col'] = HUES[(u['off'] - 1) % 10]
    v.units2 = units
    v.net2 = sum(u['a'] for u in units)
    v.nlev = 1 + max(p['level'] for u in units for p in u['parts'])
    v.noff = len({u['off'] for u in units})
    assert v.noff == 10 and len(units) == (20 if v.split else 10), (v.key, v.noff, len(units))
    v.common = area(CORE) * (tst + 1)
    v.lev_net = [sum(p['a'] for u in units for p in u['parts'] if p['level'] == k) for k in range(v.nlev)]
    assert abs(sum(v.lev_net) - v.net2) < 1e-6


SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="%smm" style="max-width:100%%;min-width:620px;height:auto;display:block" font-family="IBM Plex Sans,Arial,sans-serif">'
DEFS = ('<defs><pattern id="ter" width="0.5" height="0.5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="0.5" height="0.5" fill="#eef1e6"/><line x1="0" y1="0" x2="0" y2="0.5" stroke="#2f5d50" stroke-width="0.07"/></pattern>'
        '<pattern id="low" width="0.35" height="0.35" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><rect width="0.35" height="0.35" fill="#e4ddd0"/><line x1="0" y1="0" x2="0" y2="0.35" stroke="#a89f8d" stroke-width="0.05"/></pattern>'
        '<pattern id="rf" width="0.6" height="0.6" patternUnits="userSpaceOnUse"><rect width="0.6" height="0.6" fill="#c98d7b"/><line x1="0" y1="0" x2="0.6" y2="0" stroke="#a8553f" stroke-width="0.06"/></pattern></defs>')
rect = lambda r, X, Y, extra: '<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" %s/>' % (X(r[0]), Y(r[3]), r[2] - r[0], r[3] - r[1], extra)
txt = lambda x, y, s, size=0.62, fill=INK, wt='500', anc='middle': '<text x="%.2f" y="%.2f" font-size="%s" text-anchor="%s" fill="%s" font-weight="%s">%s</text>' % (x, y, size, anc, fill, wt, s)


def plan(v, L):
    a, w = v.ait, v.wing
    W, H = 47.0, 26.0
    X = lambda x: x + 3.0
    Y = lambda y: 23.2 - y
    names = ['1. korrus', '2. korrus', '3. korrus', '4. tasand']
    tl = 'katusekorrus' if L == a.st else names[L]
    o = [SVG % (W, H, int(W * 5)), DEFS, '<rect width="%s" height="%s" fill="#fbfaf6"/>' % (W, H)]
    has_t = L <= a.st
    bays = [b for b in v.bayinfo if L in b['lv']]
    if L == 0:                                            # maapealsed terrassid
        o.append(rect((TX0, TY1, TX1, TY1 + 2.6), X, Y, 'fill="url(#ter)" stroke="#2f5d50" stroke-width="0.06"'))
        o.append(rect((w.x0, w.y1, w.x1, w.y1 + 2.6), X, Y, 'fill="url(#ter)" stroke="#2f5d50" stroke-width="0.06"'))
        o.append(rect((w.x0, w.y0 - 2.2, w.x1, w.y0), X, Y, 'fill="url(#ter)" stroke="#2f5d50" stroke-width="0.06"'))
        o.append(rect((TX0, TY0 - 2.2, CORE[0], TY0), X, Y, 'fill="url(#ter)" stroke="#2f5d50" stroke-width="0.06"'))
        o.append(rect((CORE[2], TY0 - 2.2, TX1, TY0), X, Y, 'fill="url(#ter)" stroke="#2f5d50" stroke-width="0.06"'))
        o.append(txt(X(26), Y(w.y1 + 1.0), 'terrassid jõe poole', 0.6, '#2f5d50'))
        o.append(txt(X(26), Y(w.y0 - 1.5), 'terrassid esiväljaku poole', 0.6, '#2f5d50'))
    # katus seal, kus sellel tasandil ruumi ei ole
    o.append(rect((w.x0, w.y0, w.x1, w.y1), X, Y, 'fill="url(#rf)" stroke="%s" stroke-width="0.08"' % INK))
    if not has_t:
        o.append(rect((TX0, TY0, TX1, TY1), X, Y, 'fill="url(#rf)" stroke="%s" stroke-width="0.08"' % INK))
        o.append(txt(X(7.8), Y(10.3), 'torniosa katus', 0.6, '#6b2f20'))
    if has_t:
        o.append(rect((TX0, TY0, TX1, TY1), X, Y, 'fill="%s"' % WALLC))
        o.append(rect((IX0, IY0, IX1, IY1), X, Y, 'fill="url(#low)"'))
    for b in bays:
        o.append(rect((b['x0'], w.y0, b['x1'], w.y1), X, Y, 'fill="%s"' % WALLC))
        o.append(rect((b['ix0'], w.y0 + EXT, b['ix1'], w.y1 - EXT), X, Y, 'fill="url(#low)"'))
    for u in v.units2:
        for p in u['parts']:
            if p['level'] != L:
                continue
            col = u['col']
            if u['id'].endswith('b'):
                col = '#' + ''.join('%02x' % int(int(col[j:j + 2], 16) * 0.55 + 255 * 0.45) for j in (1, 3, 5))
            for r in p['pos']:
                o.append(rect(r, X, Y, 'fill="%s"' % col))
            for kind, q in p['neg']:
                if kind == 'S':
                    o.append(rect(q, X, Y, 'fill="#fbfaf6" stroke="%s" stroke-width="0.05"' % INK))
                    horiz = q[2] - q[0] > q[3] - q[1]
                    for j in range(1, 9):
                        if horiz:
                            xx = q[0] + (q[2] - q[0]) * j / 9; o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.03"/>' % (X(xx), Y(q[1]), X(xx), Y(q[3]), INK))
                        else:
                            yy = q[1] + (q[3] - q[1]) * j / 9; o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.03"/>' % (X(q[0]), Y(yy), X(q[2]), Y(yy), INK))
                else:
                    o.append(rect(q, X, Y, 'fill="url(#ter)" stroke="%s" stroke-width="0.07" stroke-dasharray="0.25 0.15"' % INK))
                    o.append(txt(X((q[0] + q[2]) / 2), Y((q[1] + q[3]) / 2) + 0.2, 'T' if kind == 'T' else 'L', 0.55, '#2f5d50', '700'))
            big = max(p['pos'], key=area)
            cx, cy = (big[0] + big[2]) / 2, (big[1] + big[3]) / 2
            xa, xb = big[0], big[2]                       # silt trepist, šahtist ja terrassist eemale
            for kind, q in p['neg']:
                lim = 0.05 if kind == 'S' else 0.9 if big[0] < TX1 and kind == 'T' else -1
                if q[0] - big[0] < lim: xa = max(xa, q[2])
                elif big[2] - q[2] < lim and kind == 'S': xb = min(xb, q[0])
            cx = (xa + xb) / 2
            if big[0] > TX1:
                cy = big[1] + (big[3] - big[1]) * (0.78 if L == 0 else 0.86 if L == 1 else 0.24)
                if L == 1: cx = (big[0] + big[2]) / 2
            o.append(txt(X(cx), Y(cy) - 0.1, u['id'], 0.78, INK, '700'))
            o.append(txt(X(cx), Y(cy) + 0.72, n(p['a'], 1) + ' m²', 0.56))
    if has_t:                                             # trepikoda, lift, vahesein, U
        o.append(rect(CORE, X, Y, 'fill="#d9dde2" stroke="%s" stroke-width="0.2"' % WALLC))
        for j in range(1, 11):
            yy = IY0 + 0.3 + j * 0.33
            o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.03"/>' % (X(5.9), Y(yy), X(8.3), Y(yy), INK))
        lift = (8.5, IY0 + 0.2, 9.8, IY0 + 1.9)
        o.append(rect(lift, X, Y, 'fill="#fbfaf6" stroke="%s" stroke-width="0.06"' % INK))
        o.append('<path d="M%.2f %.2f L%.2f %.2f M%.2f %.2f L%.2f %.2f" stroke="%s" stroke-width="0.04"/>' % (X(lift[0]), Y(lift[1]), X(lift[2]), Y(lift[3]), X(lift[0]), Y(lift[3]), X(lift[2]), Y(lift[1]), INK))
        o.append(txt(X(9.15), Y(7.3), 'lift', 0.45))
        o.append(txt(X(7.1), Y(8.0), 'trepp', 0.45))
        d = max(0.0, (1.6 - a.knee) / a.t) if L == a.st else 0
        dwy1 = IY1
        if not (L == a.st and not v.split):
            o.append(rect(DW, X, Y, 'fill="%s"' % WALLC))
            o.append(rect((DW[0] - 0.02, 11.4, DW[2] + 0.02, 12.4), X, Y, 'fill="#fbfaf6" stroke="#c0392b" stroke-width="0.07" stroke-dasharray="0.2 0.12"'))
            o.append(txt(X(DW[2] + 0.45), Y(11.7), 'U', 0.6, '#c0392b', '700'))
        for dx in (6.65, 8.95):                           # korteriuksed trepikojast
            o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#c0392b" stroke-width="0.14"/>' % (X(dx - 0.45), Y(CORE[3]), X(dx + 0.45), Y(CORE[3])))
        for sx in (5.0, 10.1):
            o.append(rect((sx, 8.75, sx + 0.5, 9.25), X, Y, 'fill="#2c4a6e"'))
    for i, b in enumerate(bays):                          # sektsioonide vaheseinad, šahtid, U
        o.append(rect((b['ix0'] + 1.05, 9.4, b['ix0'] + 1.55, 9.9), X, Y, 'fill="#2c4a6e"'))
        if b['i'] < v.nb and any(q['i'] == b['i'] + 1 for q in bays):
            o.append(rect((b['x1'] - 0.17, 7.6, b['x1'] + 0.17, 8.5), X, Y, 'fill="#fbfaf6" stroke="#c0392b" stroke-width="0.07" stroke-dasharray="0.2 0.12"'))
            o.append(txt(X(b['x1']) + 0.45, Y(7.9), 'U', 0.5, '#c0392b', '700'))
    if L == 0:                                            # sissepääsud
        tri = lambda x, y: '<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#c0392b"/>' % (X(x), Y(y), X(x - 0.35), Y(y - 0.7), X(x + 0.35), Y(y - 0.7))
        o.append(tri(7.8, TY0)); o.append(txt(X(7.8), Y(TY0 - 1.5), 'trepikoda', 0.5, '#c0392b'))
        for b in v.bayinfo:
            xc = (b['x0'] + b['x1']) / 2
            if v.split:
                o.append(tri(xc - 0.9, w.y0)); o.append(tri(b['ix1'] - 0.55, w.y0))
            else:
                o.append(tri(xc, w.y0))
    # mõõdud, mõõtkava, põhjakaar
    yb = -0.3 if L else -2.9
    o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#5b6672" stroke-width="0.05"/>' % (X(TX0), Y(yb + TY0), X(w.x1), Y(yb + TY0)))
    for xx in (TX0, TX1, w.x1):
        o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#5b6672" stroke-width="0.05"/>' % (X(xx), Y(yb + TY0 + 0.3), X(xx), Y(yb + TY0 - 0.3)))
    o.append(txt(X(7.8), Y(yb + TY0 - 0.9), n(TX1 - TX0, 1) + ' m', 0.55, '#5b6672'))
    o.append(txt(X((TX1 + w.x1) / 2), Y(yb + TY0 - 0.9), '%s m (%d × %s)' % (n(w.L, 1), v.nb, n(w.L / v.nb, 2)), 0.55, '#5b6672'))
    o.append(txt(X(w.x1 + 0.5), Y((w.y0 + w.y1) / 2), n(w.W, 1) + ' m', 0.55, '#5b6672', '500', 'start'))
    o.append(txt(X(TX0 - 0.4), Y(10.3), n(TY1 - TY0, 1) + ' m', 0.55, '#5b6672', '500', 'end'))
    o.append(txt(0.6, 1.3, 'Variant %s · %s · 1:200' % ('A' if v.key == '10' else 'B', tl), 0.95, INK, '700', 'start'))
    o.append(txt(0.6, 2.3, 'netopind sellel tasandil %s m²' % n(v.lev_net[L], 1), 0.6, '#5b6672', '500', 'start'))
    sx, sy = 33.0, 1.4
    o.append('<rect x="%s" y="%s" width="5" height="0.25" fill="%s"/><rect x="%s" y="%s" width="5" height="0.25" fill="#fbfaf6" stroke="%s" stroke-width="0.04"/>' % (sx, sy, INK, sx + 5, sy, INK))
    for m in (0, 5, 10):
        o.append(txt(sx + m, sy + 1.0, '%d' % m, 0.5, '#5b6672'))
    o.append(txt(sx + 11, sy + 1.0, 'm', 0.5, '#5b6672'))
    o.append('<polygon points="45,2.6 45.5,0.9 46,2.6 45.5,2.2" fill="%s"/>' % INK + txt(45.5, 0.7, 'N', 0.6, INK, '700'))
    o.append(txt(X(26), 25.5, 'esiväljak ↓' if L == 0 else '', 0.55, '#5b6672'))
    return ''.join(o) + '</svg>'


def section(v, bi):
    """Ristlõige läbi tiiva sektsiooni, põhjast lõunasse; mõõtkava 1:200."""
    w = v.wing; b = v.bayinfo[bi]; rt = b['rt']
    e, r, t = b['e'], b['ridge'], w.t
    W, H = 30.0, 17.5
    X = lambda y: 22.0 - (y - w.y0)                       # jõgi vasakul
    Y = lambda h: 15.5 - h
    ym = (w.y0 + w.y1) / 2
    roof = lambda y: e + (min(y - w.y0, w.y1 - y)) * t
    o = [SVG % (W, H, int(W * 5)), DEFS, '<rect width="%s" height="%s" fill="#fbfaf6"/>' % (W, H)]
    o.append('<line x1="0" y1="%.2f" x2="%s" y2="%.2f" stroke="%s" stroke-width="0.12"/>' % (Y(0), W, Y(0), INK))
    f = rt['f']; par = rt['par']
    pts = [(w.y0, 0), (w.y0, e), (ym, r), (rt['y0'], roof(rt['y0'])), (rt['y0'], f), (rt['y1'], f), (rt['y1'], f + par)]
    pts += [(w.y1, e), (w.y1, 0)] if rt['y1'] < w.y1 - 1e-6 else [(w.y1, f + par), (w.y1, 0)]
    if rt['y1'] < w.y1 - 1e-6:
        pts.insert(7, (rt['y1'], roof(rt['y1'])))
    o.append('<polygon points="%s" fill="#f3ece0" stroke="%s" stroke-width="0.3" stroke-linejoin="miter"/>' % (' '.join('%.2f,%.2f' % (X(y), Y(h)) for y, h in pts), '#a8553f'))
    for k, ub in b['lv'].items():
        if k == 0:
            o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.25"/>' % (X(w.y0), Y(SOCLE), X(w.y1), Y(SOCLE), WALLC))
            continue
        fl = FL[k]
        ya = w.y0 + max(0.0, (fl - e) / t); yb = w.y1 - max(0.0, (fl - e) / t)
        if abs(fl - f) < 1e-6:
            yb = min(yb, rt['y1'])
        elif fl > f:
            yb = min(yb, rt['y0'])
        o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.25"/>' % (X(ya), Y(fl), X(yb), Y(fl), WALLC))
        o.append(txt(X((ya + yb) / 2), Y(fl + 1.2), ['', '2. tasand', '3. tasand', '4. tasand'][k], 0.5, '#5b6672'))
    o.append(txt(X(ym), Y(SOCLE + 1.2), '1. korrus', 0.5, '#5b6672'))
    o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="0.12" fill="url(#ter)" stroke="#2f5d50" stroke-width="0.05"/>' % (X(rt['y1']), Y(f) - 0.12, rt['y1'] - rt['y0']))
    o.append(txt(X(rt['y1']) - 0.5, Y(f + 0.9), 'katuseterrass +%s' % n(f, 2), 0.5, '#2f5d50', '700', 'end'))
    o.append('<rect x="%.2f" y="%.2f" width="2.6" height="0.12" fill="url(#ter)" stroke="#2f5d50" stroke-width="0.05"/>' % (X(w.y1 + 2.6), Y(0.15)))
    o.append('<rect x="%.2f" y="%.2f" width="2.2" height="0.12" fill="url(#ter)" stroke="#2f5d50" stroke-width="0.05"/>' % (X(w.y0), Y(0.15)))
    o.append('<rect x="%.2f" y="%.2f" width="0.3" height="2.6" fill="#33475a"/>' % (X(w.y1) - 0.15, Y(SOCLE + 2.7)))
    lgs = [g for g in v.logg if g['side'] == 'S' and g['x0'] >= b['x0'] and g['x1'] <= b['x1']]
    if lgs:
        o.append('<rect x="%.2f" y="%.2f" width="1.5" height="2.5" fill="#fbfaf6" stroke="%s" stroke-width="0.1"/>' % (X(w.y0 + 1.5), Y(FL[1] + 2.5), '#a8553f'))
        o.append(txt(X(w.y0 + 0.75), Y(FL[1] + 1.1), 'lodža', 0.45, '#2f5d50', '700'))
    for h, lab, xx in ((r, 'hari +%s' % n(r, 2), X(ym)), (e, 'räästas +%s' % n(e, 2), X(w.y0) + 2.6)):
        o.append(txt(xx, Y(h) - 0.35, lab, 0.55, INK, '700'))
    o.append(txt(X(w.y1 + 1.3), Y(0) + 0.9, 'jõe poole', 0.5, '#5b6672'))
    o.append(txt(X(w.y0 - 1.1), Y(0) + 0.9, 'esiväljak', 0.5, '#5b6672'))
    o.append(txt(X(ym), Y(0) + 0.9, n(w.W, 1) + ' m', 0.5, '#5b6672'))
    o.append(txt(0.5, 1.2, 'Variant %s · lõige läbi sektsiooni %d · 1:200' % ('A' if v.key == '10' else 'B', bi + 1), 0.8, INK, '700', 'start'))
    return ''.join(o) + '</svg>'


# ---- asendiplaan (ET eskiisjoonise järgi: parklad läänes P-23 ja P-10, hoonestusala idaotsas P-12)
ST = 2.6                                                  # parkimiskoha laius
CP = dict(x0=44.0, x1=65.0, y0=11.0, y1=18.0)             # varjualune hoonestusala idaosa põhjaservas
CP_N = int((CP['x1'] - 44.0) // ST)
CP_AREA = (CP['x1'] - CP['x0']) * (CP['y1'] - CP['y0'])
VMR = (70.6, -37.5, 84.2, -19.0)


def site(v):
    w = v.wing
    W, H = 118.0, 96.0
    X = lambda x: x + 24.0
    Y = lambda y: 44.0 - y
    o = [SVG % (W, H, int(W * 2)), DEFS, '<rect width="%s" height="%s" fill="#eef1e6"/>' % (W, H)]
    o.append('<rect x="0" y="0" width="%s" height="5" fill="#bcd6e6"/>' % W + txt(W / 2, 3.2, 'EMAJÕGI', 1.6, '#3d6a85', '700'))
    for k in range(3):                                    # tagaväljaku terrassid
        o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#8aa07c" stroke-width="0.25" stroke-dasharray="0.3 0.5"/>' % (X(4), Y(23 + k * 5), X(64), Y(23 + k * 5)))
    o.append(txt(X(33), Y(31), 'astmeliselt langev tagaväljak (terrassid säilivad)', 1.4, '#5b7350'))
    o.append('<ellipse cx="%.2f" cy="%.2f" rx="32" ry="26" fill="none" stroke="#b9b3a3" stroke-width="3.5"/>' % (X(30), Y(-27)))
    o.append('<circle cx="%.2f" cy="%.2f" r="13" fill="#d98b6a" fill-opacity=".55"/>' % (X(29), Y(-30)) + txt(X(29), Y(-30) + 0.5, 'künnapuu', 1.4, '#6b2f20', '700'))
    o.append(rect((0, 0, C.ZL, C.ZD), X, Y, 'fill="#fff7d6" stroke="#c9a400" stroke-width="0.35" stroke-dasharray="1.2 0.6"'))
    o.append(txt(X(32.5), Y(-1.6), 'hoonestusala u 65 × 18 m', 1.3, '#8a7200'))
    o.append(rect((TX0, TY0, TX1, TY1), X, Y, 'fill="#a8553f" stroke="%s" stroke-width="0.2"' % INK))
    o.append(rect((w.x0, w.y0, w.x1, w.y1), X, Y, 'fill="#a8553f" stroke="%s" stroke-width="0.2"' % INK))
    o.append('<path d="M%.2f %.2f L%.2f %.2f M%.2f %.2f L%.2f %.2f" stroke="#fbfaf6" stroke-width="0.3"/>' % (X(7.8), Y(TY0), X(7.8), Y(TY1), X(7.8), Y((w.y0 + w.y1) / 2), X(w.x1), Y((w.y0 + w.y1) / 2)))
    o.append(txt(X(7.8), Y(18.2), 'torniosa', 1.2, INK, '700') + txt(X(27), Y(16.2), 'tiib, hari langeb itta →', 1.2, INK, '700'))
    stall = lambda x, y0, y1, cov=False: rect((x, y0, x + ST, y1), X, Y, 'fill="%s" stroke="#6d6a61" stroke-width="0.1"' % ('#cfc8b8' if cov else '#dedbd2'))
    # idaõu: varjualune (põhjarida) ja lahtine rida
    o.append(rect((44.0, 0.0, 65.0, 11.0), X, Y, 'fill="#e9e6dc"'))
    for i in range(CP_N):
        o.append(stall(44.0 + i * ST, 11.1, 16.4, True)); o.append(stall(44.0 + i * ST, 0.0, 5.0))
    o.append(rect((CP['x0'], CP['y0'], CP['x1'], CP['y1']), X, Y, 'fill="#6f5a4a" fill-opacity=".35" stroke="%s" stroke-width="0.3"' % INK))
    o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.6"/>' % (X(CP['x0']), Y(CP['y1']), X(CP['x1']), Y(CP['y1']), INK))
    o.append(txt(X(53.3), Y(19.2), 'varjualune: %d autot, taga panipaigad ja rattad (%s m²)' % (CP_N, n(CP_AREA, 0)), 1.2, INK, '700'))
    o.append(txt(X(54.5), Y(7.6), 'sõidutee 6 m', 1.0, '#5b6672') + txt(X(54.5), Y(-1.6), '%d lahtist kohta' % CP_N, 1.1, '#5b6672'))
    trees = [(42.0, 2.5), (66.8, 8.0)]
    west = v.split
    # lääneparkla ET joonise järgi
    lot = (-16.5, -11.0, 0.0, 18.0)
    o.append(rect(lot, X, Y, 'fill="%s" stroke="#6d6a61" stroke-width="0.15" %s' % ('#e9e6dc' if west else 'none', '' if west else 'stroke-dasharray="1 0.7"')))
    nw = 0
    if west:
        for col in (-16.5, -4.5):
            for j in range(11):
                y0 = -10.6 + j * ST
                o.append(rect((col, y0, col + 4.5, y0 + ST), X, Y, 'fill="#dedbd2" stroke="#6d6a61" stroke-width="0.1"')); nw += 1
        nw += 1
        o.append(txt(X(-8.25), Y(3.5), 'P-23', 1.5, INK, '700') + txt(X(-8.25), Y(1.4), '23 kohta', 1.1, '#5b6672'))
        trees += [(-8.25, 19.5), (-8.25, -12.5)]
    else:
        o.append(txt(X(-8.25), Y(4.5), 'ET parkla P-23', 1.1, '#5b6672') + txt(X(-8.25), Y(2.6), 'jääb haljasalaks', 1.1, '#5b6672') + txt(X(-8.25), Y(0.7), '(reserv)', 1.1, '#5b6672'))
    o.append(rect((-16.5, -26.0, 0.0, -13.5), X, Y, 'fill="none" stroke="#6d6a61" stroke-width="0.15" stroke-dasharray="1 0.7"'))
    o.append(txt(X(-8.25), Y(-19.3), 'P-10 (reserv)', 1.1, '#5b6672'))
    for tx, ty in trees:
        o.append('<circle cx="%.2f" cy="%.2f" r="2.2" fill="#6fae5f" fill-opacity=".8" stroke="#3f7a33" stroke-width="0.15"/>' % (X(tx), Y(ty)))
    o.append(rect(VMR, X, Y, 'fill="#c9c9c4" stroke="#5b6672" stroke-width="0.25"') + txt(X(77.4), Y(-28.5), 'valitsejamaja', 1.2, INK, '700'))
    o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#c0392b" stroke-width="0.25" stroke-dasharray="1.6 0.6 0.3 0.6"/>' % (X(32.5), Y(38), X(32.5), Y(-50)))
    o.append(txt(X(33.5), Y(-48), 'ala kesktelg: esiväljak – tagaväljak – jõgi', 1.2, '#c0392b', '500', 'start'))
    o.append('<path d="M%.2f %.2f L%.2f %.2f" stroke="#b9b3a3" stroke-width="3.2"/>' % (X(60), Y(-18), X(66.5), Y(-0.5)))
    o.append(txt(X(69), Y(-9), 'juurdepääs lõunast', 1.1, '#5b6672', '500', 'start'))
    o.append(txt(1.5, 9.0, 'Variant %s · asendiplaani skeem · 1:500' % ('A' if v.key == '10' else 'B'), 2.0, INK, '700', 'start'))
    sx, sy = 84.0, 90.0
    o.append('<rect x="%s" y="%s" width="10" height="0.5" fill="%s"/><rect x="%s" y="%s" width="10" height="0.5" fill="#fbfaf6" stroke="%s" stroke-width="0.08"/>' % (sx, sy, INK, sx + 10, sy, INK))
    for m in (0, 10, 20):
        o.append(txt(sx + m, sy + 2.2, '%d' % m, 1.1, '#5b6672'))
    o.append(txt(sx + 22.5, sy + 2.2, 'm', 1.1, '#5b6672'))
    o.append('<polygon points="110,13 111.5,8 113,13 111.5,12" fill="%s"/>' % INK + txt(111.5, 7.3, 'N', 1.4, INK, '700'))
    v.park = dict(cov=CP_N, east=CP_N, west=nw, total=2 * CP_N + nw, trees=len(trees))
    return ''.join(o) + '</svg>'


# ---- välisviimistlus: kolm lahendust samal mahul
FAC = [
    dict(key='F1', name='Savikivi katusel ja seinal', wall='#a8553f', roof='#9c4a36', lines='h', lc='#7f3a2a',
         txt='Punane savikivi katusel jätkub samas reas seinal; lodžad ja terrassilõiked on tumedad, piirded õlitatud tamm. Savikivi on valitsejamajal juba olemas (ET tabel 1).',
         ref='Eeskuju on Gdański Riverview ja Kopenhaageni Krøyers Plads. Eestist ei leidnud ma ehitatud korterelamut, kus katusekivi jätkub seinal; see oleks siin uudne.',
         risk='Kõige raskem kate: seinal vajab roovitust ja iga kivi kinnitust. MKA jaoks kõige lähemal olemasolevale.'),
    dict(key='F2', name='Tume valtsplekk katusel ja seinal, puit lõigetes', wall='#3a3f44', roof='#33373c', lines='v', lc='#565c63',
         txt='Katuse valtsplekk jätkub seinal püstvaltsidena, nii et räästajoon kaob. Kõik sisselõiked (lodžad, katuseterrassid, sissepääsud) on seest soojatoonilise puiduga vooderdatud.',
         ref='Tartus Kastani 127a (9 korterit, 2 korrust ja katusekorrus, valmis 2022): tumehall katuseplekk jätkub osaliselt fassaadikattena, katuses on rõdud-terrassid.',
         risk='Kõige odavam ja kõige lihtsam langeva räästaga. ET p 5.3.5 nõuab kvaliteetseid naturaalseid materjale: profiilplekk ei sobi, tsink- või terasvalts tuleb MKA-ga kokku leppida.'),
    dict(key='F3', name='Söestatud puitlaudis, corten-terasest lõiked', wall='#2b2623', roof='#3b3531', lines='v', lc='#4a423d',
         txt='Sein on söestatud lehise- või kuuselaudis eri laiusega laudadest, katus tume valtsplekk samas toonis. Terrassilõigete ja sissepääsude palged on roostepruunist corten-terasest.',
         ref='Tallinnas Loodusmaja Taru (Kavakava, 2026): tulekaitsega kuuse- ja lehiselaudis, söestatud Jaapani tehnikas, seitse eri laiust. Tallinnas Kalasadama 4a „Katla maja“ (Nordprojekt, 2018): tellisplaat ja corten-kassetid.',
         risk='Puitfassaad kolmekorruselisel korterelamul nõuab tuletõkestust ja hooldust; söestatud pind määrib esimestel aastatel. Mõisapargis kõige vaoshoitum, kuid kõige kaugemal kivist mõisaansamblist.'),
]


def facade(v, f):
    s = R6.elev(v, 'N')
    pid = 'p' + f['key']
    ln = ('<line x1="0" y1="0" x2="0.5" y2="0" stroke="%s" stroke-width="0.06"/>' if f['lines'] == 'h' else '<line x1="0" y1="0" x2="0" y2="0.5" stroke="%s" stroke-width="0.06"/>') % f['lc']
    defs = ('<defs><pattern id="%sw" width="0.5" height="0.5" patternUnits="userSpaceOnUse"><rect width="0.5" height="0.5" fill="%s"/>%s</pattern>'
            '<pattern id="%sr" width="0.5" height="0.5" patternUnits="userSpaceOnUse"><rect width="0.5" height="0.5" fill="%s"/>%s</pattern></defs>') % (pid, f['wall'], ln, pid, f['roof'], ln)
    s = s.replace('fill="%s"' % R6.R4.SKIN, 'fill="url(#%sw)"' % pid).replace('fill="%s"' % C.ROOF, 'fill="url(#%sr)"' % pid)
    if f['key'] != 'F1':
        s = s.replace('fill="#2a2420"', 'fill="%s"' % ('#b98a5a' if f['key'] == 'F2' else '#a35a2c'))
    s = s.replace('stroke="%s"' % C.ROOF, 'stroke="%s"' % f['roof']).replace('u 35 m lõuna pool', 'kagus')
    i = s.index('>') + 1
    return s[:i] + defs + s[i:]


V = R6.V
for v in V:
    model(v)
sites = {v.key: site(v) for v in V}
VA, VB = V

body = ('<div class="note"><b>Mis sellel lehel on.</b> Mõlema variandi kõigi tasandite plaanid mõõtkavas 1:200 (pinnad on arvutatud ristkülikute koordinaatidest ja summad kontrollitud), lõige, asendiplaani skeem parkimise ja autode varjualusega ning kolm välisviimistlust. '
        'See on eskiis arhitektile ülesande andmiseks: ruumijaotust korterite sees ei ole joonistatud.</div>'
        '<div class="note" style="border-left-color:var(--bad);background:var(--bad-bg)"><b style="color:var(--bad)">Kolm asja, mis võivad lahendust muuta.</b> '
        '(1) Kehtiv ET versioon ja MKA 11.12.2026 kiri on endiselt puudu; 400 m² ja 14 m on Teie tekstist. '
        '(2) Varjualune on hoone: kas MKA lubab selle hoonestusala idaossa, kus ET joonisel on lahtine parkla P-12, ei ole teada ' + KT + '. '
        '(3) Parkimisnormi ei leidnud ma ei ET-st ega ÜP seletuskirja väljavõtetest; kohtade arv on siin võetud ET joonisel lubatud parklatest, mitte normist ' + KT + '.</div>')

for v in V:
    L = 'A' if v.key == '10' else 'B'
    body += '<section id="p%s"><h2>Variant %s. %s: korruseplaanid</h2><p class="lead">%s</p>' % (v.key, L, v.name, v.motto)
    body += ('<p>Tähised: <b>U</b> ettevalmistatud ukseava koht (punane katkendjoon)%s; <b>T</b> katuse sisse lõigatud terrass; <b>L</b> lodža; sinine ruut on märgruumide šaht; punane kolmnurk on sissepääs; '
             'kaldviirutus on katusealune osa, mille vaba kõrgus on alla 1,6 m ja mida netopinna hulka ei loeta; hele tellisetoon on katus.</p>'
             % ('; B-s on torniosa ava esialgu lahti ja jagamisel suletakse' if v.split else ''))
    for k in range(v.nlev):
        body += '<div class="sheet">%s</div>' % plan(v, k)
    bi = 1
    body += '<h3>Lõige</h3><div class="sheet">%s</div>' % section(v, bi)
    if v.split:
        rows = []
        for o in sorted({u['off'] for u in v.units2}):
            us = [u for u in v.units2 if u['off'] == o]
            rows.append(['%d' % o, us[0]['where'].rsplit(',', 1)[0], n(sum(u['a'] for u in us), 1), '%s: %s m², %d tuba' % (us[0]['id'], n(us[0]['a'], 1), us[0]['rooms']),
                         '%s: %s m², %d tuba' % (us[1]['id'], n(us[1]['a'], 1), us[1]['rooms'])])
        ut = tbl(['Ametlik ühik', 'Asukoht', 'Neto m²', 'Jagatuna: esimene', 'Jagatuna: teine'], rows, (2,))
    else:
        ut = tbl(['Ühik', 'Asukoht', 'Neto m²', 'Tube (hinnang)', 'Tasandeid'], [[u['id'], u['where'], n(u['a'], 1), '%d' % u['rooms'], '%d' % len(u['parts'])] for u in v.units2], (2, 3, 4))
    names = ['1. korrus', '2. korrus', '3. korrus', '4. tasand']
    foot = v.foot
    lrows = [[names[k] if k != v.ait.st else names[k] + ' (torniosa katusekorrus)', n(v.lev_net[k], 1)] for k in range(v.nlev)]
    lrows += [['<b>Korterite netopind kokku</b>', '<b>%s</b>' % n(v.net2, 1)], ['Trepikoda ja lift (ühiskasutatav, %d tasandit × %s m²)' % (v.ait.st + 1, n(area(CORE), 1)), n(v.common, 1)],
              ['Ehitisealune pind', n(foot, 1)], ['BTA (mahu hinnang eelmiselt lehelt)', n(v.bta, 0)]]
    body += '<div class="grid"><div class="card"><h3>Ühikud</h3>%s</div><div class="card"><h3>Pinnad tasandite kaupa, m²</h3>%s</div></div></section>' % (ut, tbl(['Tasand', 'm²'], lrows, (1,)))

# asendiplaan ja parkimine
body += '<section id="asend"><h2>Asendiplaan, parkimine ja varjualune</h2>'
body += ('<p>ET p 5.4.5 lubab peahoone juures parkida eskiisjoonisel tähistatud aladel ja hoonestusalal. ET joonisel on kolm parklat: läänes P-23 ja P-10 ning hoonestusala idaotsas P-12 (kokku 45 kohta). '
         'MKA 31.01.2025 kiri keelab parkimisplatsi esiväljakul. ÜP lubab korterelamu krundile ühe ühiskasutatava abihoone kõrgusega kuni 5 m; varikatus loetakse ehitisealuse pinna hulka.</p>'
         '<p><b>Varjualune</b> on mõlemas variandis sama: üks pikk madal hoone hoonestusala idaosa põhjaservas (%s × %s m, %s m²). Selles on %d autokohta ning tagaseina ääres 1,5 m sügavune riba panipaikadele, jalgratastele ja prügile. '
         'Tagasein on pargi poole kinnine nagu aiamüür, nii et tagaväljakult autosid ei paista; avatud külg on lõunasse. Selle vastas on %d lahtist kohta.</p>'
         % (n(CP['x1'] - CP['x0'], 1), n(CP['y1'] - CP['y0'], 1), n(CP_AREA, 0), CP_N, CP_N))
for v in V:
    p = v.park
    L = 'A' if v.key == '10' else 'B'
    nflat = 20 if v.split else 10
    prow = [['Varjualuses', '%d' % p['cov']], ['Lahtised kohad idaõues', '%d' % p['east']], ['Lääneparkla P-23', ('%d' % p['west']) if p['west'] else '0 (jääb haljasalaks)'],
            ['<b>Kokku</b>', '<b>%d</b>' % p['total']], ['Kohti ühiku kohta (%d ühikut)' % nflat, n(p['total'] / nflat, 2)],
            ['Puid parklas (ET p 5.4.7: 1 puu 10 koha kohta)', '%d' % p['trees']],
            ['K1 ehitisealune pind kokku (ÜP: kuni 1 000 m²)', n(v.foot + CP_AREA, 1) + ' m²'], ['Reserv: P-10 ET joonisel', '10']]
    body += '<h3>Variant %s</h3><div class="sheet">%s</div><div class="grid"><div class="card">%s</div><div class="card"><ul>%s</ul></div></div>' % (
        L, sites[v.key], tbl(['Parkimine', 'Kohti'], prow, (1,)),
        ''.join('<li>%s</li>' % x for x in ([
            'Parkimine on arvestatud kohe 20 korteri järgi: %d kohta ehk %s kohta korteri kohta; koos reserviga P-10 kuni %d.' % (p['total'], n(p['total'] / 20, 2), p['total'] + 10),
            'Varjualuse all on ainult %d kohta 20 korteri peale. Rohkem ei mahu ühte abihoonesse hoonestusalal ilma parkimishalli ehitamata.' % p['cov'],
            'Kui katusealuseid kohti on vaja rohkem, on valik: küsida MKA-lt varjualust lääneparkla lääneserva (12 kohta, väljaspool hoonestusala) või pikendada idapoolset üle kogu idaõue (hall, u 420 m²). Kumbagi ei soovita ilma MKA seisukohata.',
            'Lääneparkla on torniosa lääneseinast 2 m kaugusel: läänepoolsete korterite aknad ja katuseterrass avanevad parklale. Vahele on vaja hekki või müüri.'] if v.split else [
            '%d kohta 10 ühikule ehk %s kohta ühiku kohta, kõik hoonestusala idaosas. Lääneparklat ei ole vaja ehitada; see jääb haljasalaks ja reserviks.' % (p['total'], n(p['total'] / 10, 2)),
            'Peaaegu iga ühik saab katusealuse koha (%d kohta 10 ühikule).' % p['cov'],
            'Torniosa lääneküljele ei tule parklat, nii et sealne katuseterrass ja aknad avanevad parki.'])
            + ['Varjualune võtab ära vaate valitsejamajast üle hoonestusala idaosa jõele; ET joonisel on samal kohal lahtine parkla P-12.']))
body += ('<p>Asendiplaan on skeem: parklate ja valitsejamaja asukoht on mõõdetud ET eskiisjooniselt (lk 26), mitte geoaluselt ' + KT + '. '
         'Valitsejamaja on selle mõõtmise järgi hoonestusalast u 19 m lõuna pool; varasematel lehtedel oli see märgitud kaugemale.</p></section>')

# välisviimistlus
body += '<section id="fassaad"><h2>Kolm välisviimistlust</h2><p>Sama maht (variant B, vaade jõe poolt), kolm materjalilahendust. Pindu ega plaane need ei muuda.</p>'
for f in FAC:
    body += ('<h3>%s. %s</h3><div class="sheet">%s</div><div class="grid"><div class="card"><p>%s</p><p><b>Ehitatud eeskuju.</b> %s</p></div><div class="card"><p><b>Hind ja risk.</b> %s</p></div></div>'
             % (f['key'], f['name'], facade(VB, f), f['txt'], f['ref'], f['risk']))
body += ('<p><b>Soovitus:</b> F1, kui eesmärk on MKA kooskõlastus kõige väiksema vaidlusega; F2, kui eelarve on määrav ja langev räästas jääb. F3 on kõige uudsem, kuid kolmekorruselisel puitfassaadil on tuleohutuse lisakulu. '
         'Kõigis kolmes: jõepoolne esimene korrus on klaasist kogu sektsiooni laiuses ja torniosa viilutipp on klaasist.</p></section>')

# kontrolltabel
ok, no, q = '<span style="color:var(--ok,#2f6b3a)">vastab</span>', '<b style="color:var(--bad)">ei vasta</b>', 'kontrollimata'
rows = [
    ['Üks arhitektuurne tervik, mitte kaks galeriiga ühendatud mahtu', 'MKA 11.12.2026 (Teie tekstist)', 'üks maht', 'üks maht', ok + ' (MKA hinnang puudub)'],
    ['Ühe hoone ehitisealune pind kuni 400 m²', 'ET 5.3 p3 (Teie tekstist)', n(VA.foot, 1), n(VB.foot, 1), ok],
    ['Kõrgus kuni 19 m; korterelamu hari kuni 14 m', 'ET 5.3 p3; ÜP', '+' + n(VA.ridge, 2), '+' + n(VB.ridge, 2), ok],
    ['Kuni 3 täiskorrust ja katusekorrus', 'ET 5.3 p3; ÜP', '2 + katusekorrus', '3 + katusekorrus', ok],
    ['Kolmekorruseline osa kuni 50 %', 'ÜP (Teie tekstist)', n(VA.share, 1) + ' %', n(VB.share, 1) + ' %', ok],
    ['Viil- või kelpkatus; hari piki või risti ajaloolise harjaga', 'ET 5.3 p3', 'viil, hari kaldu', 'viil, hari kaldu', q + ': kas kaldu hari sobib'],
    ['Kuni 2 püstakut', 'ÜP', '1 trepikoda', '1 trepikoda', ok],
    ['Üks põhihoone ja üks ühiskasutatav abihoone, abihoone kuni 5 m', 'ÜP', 'hoone + varjualune', 'hoone + varjualune', ok + '; varjualuse asukoht ' + q],
    ['Krundi ehitisealune pind kuni 20 % ja kuni 1 000 m²', 'ÜP', n(VA.foot + CP_AREA, 1), n(VB.foot + CP_AREA, 1), ok],
    ['Koormusindeks vähemalt 250 m² krunti korteri kohta', 'ÜP', '17 988 / 10 = 1 799', '17 988 / 20 = 899', ok],
    ['Parkimine ET joonisel tähistatud aladel või hoonestusalal, mitte esiväljakul', 'ET 5.4 p5; MKA 31.01.2025 p19', 'hoonestusala idaosa', 'idaosa ja P-23', ok],
    ['Iga 10 parkimiskoha kohta vähemalt 1 puu', 'ET 5.4 p7', '%d kohta, %d puud' % (VA.park['total'], VA.park['trees']), '%d kohta, %d puud' % (VB.park['total'], VB.park['trees']), ok],
    ['Teede ja parklate alune maa ei ole suurem haljastusest', 'ÜP', 'jah', 'jah', ok + ' (krunt 17 988 m²)'],
    ['Kvaliteetsed naturaalsed materjalid, matkivad keelatud', 'ET 5.3 p5–6', 'F1–F3', 'F1–F3', 'F1 ' + ok + '; F2 ja F3 ' + q],
    ['Naaberkorterid ühendatavad (U)', 'lähteülesanne', 'torniosas ja bokside vahel', 'igas ametlikus ühikus ja sektsioonide vahel', ok],
    ['10 ametlikku ühikut', 'Teie sõnum', '10', '10', ok],
    ['20 ühikut pärast jagamist', 'Teie sõnum', 'ei jagune', '20, väikseim %s m²' % n(min(u['a'] for u in VB.units2), 1), 'A ' + no + '; B vastab kahe väga väikese ühikuga'],
    ['Korterite arvu muutmine pärast ehitust', 'vald, ehitusluba', '–', 'vajab luba', q],
]
body += '<section><h2>Kontrolltabel</h2>' + tbl(['Nõue', 'Allikas', 'Variant A', 'Variant B', 'Hinnang'], rows) + '</section>'
small = sorted(VB.units2, key=lambda u: u['a'])[:4]
body += ('<section><h2>Nõrgad kohad, mis plaanidest välja tulid</h2><ul>'
         '<li><b>B väikseimad ühikud:</b> %s. Torniosa katusekorrus jaguneb halvasti, sest räästas on põranda kõrgusel; realistlik on jätta see üheks korteriks (19 ühikut).</li>'
         '<li><b>B tiiva alumine korter on u %s m²</b> ja 4,1 m lai, sest ülemise korteri sissepääs ja trepp võtavad sealt 5 m². See on stuudio.</li>'
         '<li><b>Torniosa idapoolne korter</b> piirneb idast tiivaga ja lõunast trepikojaga: aknad on ainult jõe poole ja kitsal lõunaseinal.</li>'
         '<li><b>Tiiva ülemistel tasanditel ei kattu terrass alati korrusega</b> (vt lõiget): osas sektsioonides lõigatakse räästas terrassi kohal maha. Iga sektsioon on eri kõrgusega.</li>'
         '<li><b>A idapoolsed boksid on kahetasandilised</b> ja teine tasand on osalt alla 1,6 m kõrge; pinnad vähenevad läänest itta %s m² pealt %s m² peale.</li>'
         '<li><b>Keldrit, panipaiku ja tehnoruumi ei ole plaanil.</b> Panipaigad mahuvad varjualuse otsa ainult osaliselt; soojasõlm ja elektrikilp vajavad torniosa esimesel korrusel u 8 m², mis tuleb ühe korteri arvelt %s.</li>'
         '</ul></section>'
         % (', '.join('%s %s m²' % (u['id'], n(u['a'], 1)) for u in small), n(next(u['a'] for u in VB.units2 if u['id'] == '5a'), 0),
            n(next(u['a'] for u in VA.units2 if u['id'] == 'B1'), 0), n(next(u['a'] for u in VA.units2 if u['id'] == 'B5'), 0), KT))
body += ('<section><h2>Mis on kontrollimata</h2><ul>'
         '<li>Kehtiv ET versioon, MKA 11.12.2026 kiri ja ÜP täistekst (parkimisnorm, abihoone tingimused) ' + KT + '.</li>'
         '<li>Varjualuse lubatavus hoonestusalal ja selle katusekuju nõuded; korterite arvu hilisem muutmine ' + KT + '.</li>'
         '<li>Tuleohutus (üks trepikoda, kaks korterit üksteise peal tiivas), ligipääsetavus, insolatsioon, heliisolatsioon ' + KT + '.</li>'
         '<li>Kandekonstruktsioon: eeldatud on kandvad sektsioonidevahelised seinad ja torniosa trepikoja südamik; arvutatud ei ole ' + KT + '.</li>'
         '<li>Kõik mõõdud hoonestusala, parklate ja valitsejamaja kohta on ET jooniselt; DGN-faili ei ole avatud ' + KT + '.</li></ul></section>')

title = 'Kaagvere peahoone: plaanid, parkimine ja välisviimistlus (variandid A ja B)'
search = ('Kaagvere mõisa peahoone variantide A (10 ühikut) ja B (10 ametlikku ühikut, jagatav 20-ks) korruseplaanid 1:200 pindadega, lõiked, asendiplaan parkimise ja autode varjualusega, '
          'kolm välisviimistlust Eesti eeskujudega, kontrolltabel ET, MKA ja ÜP nõuete vastu.')
html = ('<!DOCTYPE html>\n<html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title>\n<meta name="claude:search" content="%s">\n%s<style>%s\nh3{margin-top:10px}a{color:var(--accent)}.sheet{overflow-x:auto;margin-bottom:10px}</style></head>\n<body><main>'
        '<header><span class="eyebrow">Kaagvere mõis · Mõisaköögi tee 7 · eskiis 14.12.2026</span><h1>%s</h1>'
        '<p class="lead">Korruseplaanid, lõiked, asendiplaan parkimise ja varjualusega ning kolm fassaadilahendust.</p></header>%s</main></body></html>'
        % (title, search, C.FONTS, C.CSS, title, body))
open(os.path.join(C.HERE, 'out', '13-plaanid.html'), 'w', encoding='utf-8').write(html)
for v in V:
    print(v.key, 'net %.1f lev %s common %.1f park %s' % (v.net2, [round(x, 1) for x in v.lev_net], v.common, v.park))
    print('  ', [(u['id'], round(u['a'], 1), u['rooms']) for u in v.units2])
