# -*- coding: utf-8 -*-
"""Kaagvere: idaosa kaks 5 boksiga ridaelamut omaniku märgitud kohtadel (variandid S ja L), valitsejamaja kaitsekatusega varjualusena, tellisaktsendid G1-l."""
import os, math, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import concepts as C
    import round6 as R6
    import round9 as R9
from concepts import n, KT, tbl
INK = '#1d2530'
A = R9.A
EXT, PW = 0.45, 0.30
BR = '<pattern id="brk" width="0.6" height="0.3" patternUnits="userSpaceOnUse"><rect width="0.6" height="0.3" fill="#9b4a3a"/><path d="M0 0H0.6M0 0.15H0.6M0.3 0V0.15M0 0.15V0.3" stroke="#6e3026" stroke-width="0.03" fill="none"/></pattern>'

# ---------- ridaelamu mudel ----------
class Row:
    def __init__(s, key, name, widths, depth, sock, fh, knee, ridge_e, ridge_w, stair):
        s.key, s.name, s.w, s.d, s.sock, s.fh, s.knee, s.stair = key, name, widths, depth, sock, fh, knee, stair
        s.L = sum(widths)
        s.foot = s.L * depth
        s.eave = sock + fh + (0.3 + knee if knee else fh)        # räästa kõrgus: põlvsein või täiskorrus
        s.ridge = {'E': ridge_e, 'W': ridge_w}
        s.pitch = {k: math.degrees(math.atan((v - s.eave) / (depth / 2))) for k, v in s.ridge.items()}
        di = depth - 2 * EXT
        s.units = []
        for i, w in enumerate(widths):
            end = i in (0, len(widths) - 1)
            wi = w - (EXT + PW / 2 if end else PW)
            a1 = wi * di
            net = {}
            for k in 'EW':
                if knee:                                         # katusealune: arvesse läheb osa kõrgusega >= 1,6 m
                    ins = max(0.0, (1.6 - knee) / math.tan(math.radians(s.pitch[k])))
                    a2 = wi * (di - 2 * ins)
                else:
                    a2 = a1
                net[k] = a1 + a2 - stair
            s.units.append(dict(i=i + 1, w=w, wi=wi, a1=a1, net=net, end=end))

S = Row('S', 'Variant S: väiksem', [6.6, 6.0, 6.0, 6.0, 6.6], 10.0, 0.30, 2.95, 1.2, 7.90, 7.90, 4.5)
L = Row('L', 'Variant L: avaram', [7.5] * 5, 10.6, 0.30, 2.90, 0.0, 8.95, 8.00, 5.0)
LIM = dict(et1=350.0, mka1=400.0, up_k=2, up_h=9.0, et_w=8.0, box=600.0, plot=4000.0, cov=0.20)
import site2 as SITE2
_SS = SITE2.run([(31.2, 10.0), (31.2, 10.0)], 'Variant S: mõlemad majad 31,2 × 10,0 m', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'asend-SS.png'))
_SL = SITE2.run([(31.2, 10.0), (37.5, 10.6)], 'Soovitus: S läänes (31,2 × 10,0 m), L idas (37,5 × 10,6 m)', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'asend-SL.png'))
PLOTS = (round(_SL[1]['W'].area), round(_SL[1]['E'].area))
for r in (S, L):
    assert r.foot <= LIM['mka1'] and max(r.ridge.values()) <= LIM['up_h'] and r.ridge['W'] <= LIM['et_w']
    assert 5 * LIM['box'] <= min(PLOTS) and r.foot <= LIM['cov'] * min(PLOTS)
    assert min(r.pitch.values()) > 15

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="%smm" style="max-width:100%%;min-width:560px;height:auto;display:block" font-family="IBM Plex Sans,Arial,sans-serif">'
T = lambda x, y, s, size=0.6, fill=INK, wt='500', anc='middle': '<text x="%.2f" y="%.2f" font-size="%s" text-anchor="%s" fill="%s" font-weight="%s">%s</text>' % (x, y, size, anc, fill, wt, s)


def relev(r, side):
    """Lõunavaade (sissepääsude pool). Boksid on vaheldumisi 0,8 m ette ja taha nihutatud; nihet näitab toon."""
    W, H = r.L + 8, 13.5
    X = lambda x: x + 4
    Y = lambda h: 11.5 - h
    o = [SVG % (W, H, int(W * 5)), '<defs>' + BR + '<pattern id="cor" width="1.2" height="3" patternUnits="userSpaceOnUse"><rect width="1.2" height="3" fill="#9a4f2c"/><path d="M0 0V3" stroke="#6e3519" stroke-width="0.04"/></pattern>'
         '<pattern id="rf" width="0.6" height="3" patternUnits="userSpaceOnUse"><rect width="0.6" height="3" fill="#7c4126"/><path d="M0 0V3" stroke="#5e2f18" stroke-width="0.06"/></pattern></defs>',
         '<rect width="%s" height="%s" fill="#fbfaf6"/>' % (W, H)]
    rg, ev = r.ridge[side], r.eave
    x = 0.0
    for u in r.units:
        back = u['i'] % 2 == 0
        op = ' fill-opacity=".82"' if back else ''
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="url(#rf)" stroke="%s" stroke-width="0.08"%s/>' % (X(x), Y(rg), u['w'], rg - ev, INK, op))
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="url(#cor)" stroke="%s" stroke-width="0.08"%s/>' % (X(x), Y(ev), u['w'], ev - 0.6, INK, op))
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="0.6" fill="#b5ab9c" stroke="%s" stroke-width="0.06"/>' % (X(x), Y(0.6), u['w'], INK))
        # tellisportaal ja uks
        o.append('<rect x="%.2f" y="%.2f" width="2.0" height="%.2f" fill="url(#brk)" stroke="%s" stroke-width="0.06"/>' % (X(x + 0.6), Y(r.sock + 2.7), 2.7 + r.sock, INK))
        o.append('<rect x="%.2f" y="%.2f" width="1.0" height="2.2" fill="#2a2420"/>' % (X(x + 1.1), Y(r.sock + 2.2)))
        # aknad
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="1.6" fill="#33475a" stroke="#e8d9b8" stroke-width="0.08"/>' % (X(x + 3.2), Y(r.sock + 2.5), u['w'] - 3.9))
        y2 = r.sock + r.fh + 0.3
        if r.knee:                                               # katuseaken (vintskapp) põlvseinaga variandis
            o.append('<rect x="%.2f" y="%.2f" width="1.6" height="1.7" fill="#33475a" stroke="#e8d9b8" stroke-width="0.08"/>' % (X(x + u['w'] / 2 - 0.8), Y(ev + 1.2)))
        else:
            o.append('<rect x="%.2f" y="%.2f" width="1.2" height="1.5" fill="#33475a" stroke="#e8d9b8" stroke-width="0.08"/>' % (X(x + 0.9), Y(y2 + 2.3)))
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="1.5" fill="#33475a" stroke="#e8d9b8" stroke-width="0.08"/>' % (X(x + 3.2), Y(y2 + 2.3), u['w'] - 3.9))
        o.append(T(X(x + u['w'] / 2), Y(-0.9), '%d' % u['i'], 0.6, '#555'))
        x += u['w']
    o.append('<line x1="1" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.12"/>' % (Y(0), W - 1, Y(0), INK))
    lim = LIM['et_w'] if side == 'W' else LIM['up_h']
    o.append('<line x1="1" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#b3261e" stroke-width="0.06" stroke-dasharray="0.5 0.3"/>' % (Y(lim), W - 1, Y(lim)))
    o.append(T(1.1, Y(lim) - 0.2, ('ET: valitsejamaja pool kuni 8 m' if side == 'W' else 'ÜP: hari kuni 9 m'), 0.5, '#b3261e', '500', 'start'))
    o.append(T(X(r.L) + 0.3, Y(rg) + 0.2, '+' + n(rg, 2), 0.55, INK, '600', 'start'))
    o.append(T(X(r.L) + 0.3, Y(ev) + 0.2, '+' + n(ev, 2), 0.5, '#555', '500', 'start'))
    o.append(T(1.0, 1.0, '%s, %s maja, lõunavaade 1:200. Katusekalle %s°' % (r.name, 'läänepoolne' if side == 'W' else 'idapoolne', n(r.pitch[side], 0)), 0.6, INK, '600', 'start'))
    return ''.join(o) + '</svg>'


def rplan(r):
    W, H = r.L + 8, r.d + 9
    X = lambda x: x + 4
    Y = lambda y: r.d + 5 - y
    o = [SVG % (W, H, int(W * 5)), '<rect width="%s" height="%s" fill="#fbfaf6"/>' % (W, H)]
    hues = ['#e8b4a0', '#f0d49a', '#b9d7a8', '#9fd0c8', '#a9c4e8']
    x = 0.0
    for u in r.units:
        dy = 0.8 if u['i'] % 2 == 0 else 0.0
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#3b3f45"/>' % (X(x), Y(r.d + dy), u['w'], r.d))
        xi = x + (EXT if u['i'] == 1 else PW / 2)
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>' % (X(xi), Y(r.d + dy - EXT), u['wi'], r.d - 2 * EXT, hues[u['i'] - 1]))
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="3.0" fill="#eef1e6" stroke="#2f5d50" stroke-width="0.05"/>' % (X(x + 0.3), Y(r.d + dy + 3.0), u['w'] - 0.6))
        o.append(T(X(x + u['w'] / 2), Y(r.d + dy + 1.3), 'terrass', 0.45, '#2f5d50'))
        o.append(T(X(x + u['w'] / 2), Y(dy + r.d / 2 + 0.6), 'boks %d' % u['i'], 0.6, INK, '600'))
        o.append(T(X(x + u['w'] / 2), Y(dy + r.d / 2 - 0.3), n(u['net']['E'], 1) + ' m²', 0.6))
        o.append(T(X(x + u['w'] / 2), Y(dy + r.d / 2 - 1.2), '1. k ' + n(u['a1'], 1), 0.45, '#555'))
        o.append('<path d="M%.2f %.2f l0.45 0.7 l-0.9 0 z" fill="#b3261e"/>' % (X(x + 1.6), Y(dy) + 0.15))
        o.append(T(X(x + u['w'] / 2), Y(dy) + 1.7, n(u['w'], 1), 0.45, '#555'))
        x += u['w']
    o.append(T(X(r.L / 2), 1.0, '%s: esimese korruse skeem 1:200, %s × %s m' % (r.name, n(r.L, 1), n(r.d, 1)), 0.6, INK, '600'))
    o.append(T(X(r.L / 2), Y(-3.0), 'sissepääsud ja parkimine (lõuna)', 0.5, '#555'))
    o.append('<line x1="1" y1="%.2f" x2="6" y2="%.2f" stroke="%s" stroke-width="0.1"/>' % (H - 0.6, H - 0.6, INK) + T(3.5, H - 0.9, '5 m', 0.45))
    o.append('<path d="M%.2f 3.6 l0 -2 m-0.4 0.7 l0.4 -0.7 l0.4 0.7" stroke="%s" stroke-width="0.1" fill="none"/>' % (W - 1.5, INK) + T(W - 1.5, 4.4, 'N', 0.55))
    return ''.join(o) + '</svg>'


# ---------- asendiskeem ET joonise järgi (mõõdetud Teie pildilt, 5 px = 1 m) ----------
P = lambda px, py: (px / 5.0, (1500 - py) / 5.0)
def site():
    W, H = 148.0, 86.0
    X = lambda x: x - 20
    Y = lambda y: 84 - y
    R = lambda x0, y0, x1, y1, ex: '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" %s/>' % (X(x0), Y(y1), x1 - x0, y1 - y0, ex)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" style="width:100%%;min-width:620px;height:auto;display:block" font-family="IBM Plex Sans,Arial,sans-serif">' % (W, H), '<rect width="%s" height="%s" fill="#fbfaf6"/>' % (W, H)]
    o.append(R(51, 6, 163, 80, 'fill="#f1efe6" stroke="#b3261e" stroke-width="0.25"'))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#b3261e" stroke-width="0.2" stroke-dasharray="1 0.8"/>' % (X(51), Y(40), X(163), Y(36)))
    o.append(T(X(100), Y(38.5) - 0.3, 'ET krundipiir (põhjas 4 115 m², lõunas 4 410 m²)', 1.5, '#b3261e'))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1f6f4a" stroke-width="0.35" stroke-dasharray="2 1"/>' % (X(113.5), Y(6), X(113.5), Y(80)))
    o.append(T(X(114.3), Y(76), 'pakutav uus piir: lääne- ja idakrunt', 1.5, '#1f6f4a', '500', 'start'))
    o.append(R(27, 55, 41, 72, 'fill="#e8508a" stroke="%s" stroke-width="0.2"' % INK) + T(X(34), Y(64), 'valitseja-', 1.5) + T(X(34), Y(62), 'maja', 1.5))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="0.15"/>' % (X(41), Y(58), X(56), Y(58), INK) + T(X(48.5), Y(58.8), '15 m', 1.4))
    for (x0, y0, x1, y1) in ((55, 60, 80, 72), (144, 47, 157, 67), (78, 14, 101, 29), (138, 7, 154, 33)):
        o.append(R(x0, y0, x1, y1, 'fill="none" stroke="#a9762f" stroke-width="0.2" stroke-dasharray="1 0.6"'))
    o.append(T(X(67.5), Y(66), 'ET näitlik 320 m²', 1.3, '#a9762f'))
    o.append(R(90, 55, 106, 74, 'fill="#d9d9d6" stroke="#888" stroke-width="0.15"') + T(X(98), Y(64), 'P-14', 1.5, '#555'))
    o.append(R(55, 40, 73, 50, 'fill="#d9d9d6" stroke="#888" stroke-width="0.15"') + T(X(64), Y(44.5), 'P-9 + P-9', 1.5, '#555'))
    for (px, py, rad) in ((650, 1262, 2.5), (680, 1310, 4.5), (617, 1410, 3.0)):
        x, y = P(px, py)
        o.append('<circle cx="%.1f" cy="%.1f" r="%s" fill="#8f96e8" fill-opacity=".7" stroke="#3b3fa8" stroke-width="0.2"/>' % (X(x), Y(y), rad))
    o.append(T(X(137), Y(31.5), 'II väärtusklassi puud', 1.4, '#3b3fa8', '500', 'start'))
    H1 = (74.0, 44.6, 74.0 + S.L, 54.6)
    H2 = (128.0, 37.4, 128.0 + S.L, 47.4)
    H2b = (128.0, 52.0, 128.0 + S.L, 62.0)
    o.append(R(*H1, ex='fill="#9a4f2c" stroke="%s" stroke-width="0.25"' % INK) + T(X(H1[0] + S.L / 2), Y(49), 'RIDAELAMU 1', 1.7, '#fff', '600'))
    o.append(R(*H2, ex='fill="#9a4f2c" stroke="%s" stroke-width="0.25"' % INK) + T(X(H2[0] + S.L / 2), Y(41.6), 'RIDAELAMU 2', 1.7, '#fff', '600'))
    o.append(R(*H2b, ex='fill="none" stroke="#1f6f4a" stroke-width="0.3" stroke-dasharray="1.2 0.7"') + T(X(H2b[0] + S.L / 2), Y(56.4), 'varukoht 2b, kui puid ei saa ümber istutada', 1.4, '#1f6f4a', '600'))
    o.append(T(2, 3, 'Idaosa asendiskeem 1:500 (mõõdetud ET eskiisjooniselt, täpsus u ±1 m)', 2.0, INK, '600', 'start'))
    o.append('<line x1="4" y1="82" x2="29" y2="82" stroke="%s" stroke-width="0.3"/>' % INK + T(16.5, 81, '25 m', 1.5))
    o.append('<path d="M143 9 l0 -5 m-1 1.8 l1 -1.8 l1 1.8" stroke="%s" stroke-width="0.3" fill="none"/>' % INK + T(143, 11.5, 'N', 1.8))
    return ''.join(o) + '</svg>', H1, H2, H2b


def vmaja():
    W, H = 30.0, 14.0
    o = [SVG % (W, H, int(W * 5)), '<defs>' + BR + '</defs><rect width="%s" height="%s" fill="#fbfaf6"/>' % (W, H)]
    gx, gy, w = 6.0, 12.0, 14.0
    o.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f" fill="none" stroke="#888" stroke-width="0.08" stroke-dasharray="0.4 0.3"/>' % (gx, gy - 4.0, gx + w / 2, gy - 9.0, gx + w, gy - 4.0))
    o.append(T(gx + w / 2, gy - 9.3, 'endine katusekuju, u 9 m (ET tabel 1)', 0.5, '#555'))
    for x in (gx, gx + w - 0.8):
        o.append('<rect x="%.2f" y="%.2f" width="0.8" height="4.0" fill="url(#brk)" stroke="%s" stroke-width="0.06"/>' % (x, gy - 4.0, INK))
        o.append('<rect x="%.2f" y="%.2f" width="1.0" height="0.15" fill="#555"/>' % (x - 0.1, gy - 4.15))
    o.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f" fill="none" stroke="#7c4126" stroke-width="0.25"/>' % (gx + 1.4, gy - 4.6, gx + w / 2, gy - 8.4, gx + w - 1.4, gy - 4.6))
    for x in (gx + 2.2, gx + w - 2.2):
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#7c4126" stroke-width="0.18"/>' % (x, gy, x, gy - 5.0))
    o.append('<line x1="2" y1="%s" x2="28" y2="%s" stroke="%s" stroke-width="0.12"/>' % (gy, gy, INK))
    o.append(T(gx + w + 0.6, gy - 2.0, 'konserveeritud müür,', 0.5, INK, '500', 'start') + T(gx + w + 0.6, gy - 1.3, 'pealt kaetud', 0.5, INK, '500', 'start'))
    o.append(T(gx + w + 0.6, gy - 6.5, 'uus kerge katus oma postidel,', 0.5, '#7c4126', '500', 'start') + T(gx + w + 0.6, gy - 5.8, 'müüri ei puuduta', 0.5, '#7c4126', '500', 'start'))
    o.append(T(gx + w / 2, gy - 1.0, 'rattad, kärud, prügi', 0.55))
    o.append(T(1.0, 1.0, 'Valitsejamaja: põhimõtteline ristlõige, laius u 14 m. Müüri kõrgus on eeldus [KONTROLLIMATA]', 0.55, INK, '600', 'start'))
    return ''.join(o) + '</svg>'


def brick_main():
    f = dict(R9.FAC[0]); f['cut'] = 'url(#brk)'
    s = R9.facade(f)
    return s.replace('<defs>', '<defs>' + BR, 1)


urow = lambda r: tbl(['Boks', 'Laius m', '1. korrus m²', 'Neto m² (ida maja)', 'Neto m² (lääne maja)', 'Tube'],
                     [['%d' % u['i'], n(u['w'], 1), n(u['a1'], 1), n(u['net']['E'], 1), n(u['net']['W'], 1), ('4' if r is S else ('5–6' if not u['end'] else '5'))] for u in r.units], (1, 2, 3, 4))
tot = lambda r, k: sum(u['net'][k] for u in r.units)
cmp = [['Maja mõõt', '%s × %s m' % (n(S.L, 1), n(S.d, 1)), '%s × %s m' % (n(L.L, 1), n(L.d, 1))],
       ['Ehitisealune pind', n(S.foot, 1) + ' m²', n(L.foot, 1) + ' m²'],
       ['ET Ver2: üks hoone kuni 350 m²', 'vastab', '<b>ei vasta</b>'],
       ['MKA (Teie tekst): kuni 400 m²', 'vastab', 'vastab, varu %s m²' % n(400 - L.foot, 1)],
       ['Korruseid (ÜP: kuni 2)', '2 (teine on katusealune, põlvsein %s m)' % n(S.knee, 1), '2 täiskorrust'],
       ['Hari, idapoolne maja (ÜP: kuni 9 m)', n(S.ridge['E'], 2) + ' m', n(L.ridge['E'], 2) + ' m'],
       ['Hari, läänepoolne maja (ET: kuni 8 m)', n(S.ridge['W'], 2) + ' m', n(L.ridge['W'], 2) + ' m, katusekalle ainult %s°' % n(L.pitch['W'], 0)],
       ['Boksi netopind', '%s–%s m²' % (n(min(u['net']['E'] for u in S.units), 0), n(max(u['net']['E'] for u in S.units), 0)), '%s–%s m²' % (n(min(u['net']['E'] for u in L.units), 0), n(max(u['net']['E'] for u in L.units), 0))],
       ['Tube', '4 (3 magamistuba)', '5–6 (4 magamistuba, kabinet)'],
       ['Netopind maja kohta', n(tot(S, 'E'), 0) + ' m²', n(tot(L, 'E'), 0) + ' m²'],
       ['Krundipinda boksi kohta (ÜP: vähemalt 600 m²)', n(min(PLOTS) / 5, 0) + ' m²', n(min(PLOTS) / 5, 0) + ' m²']]

from decimal import Decimal, ROUND_HALF_UP
def hu(v, d=1):
    q = Decimal(str(round(float(v), 6))).quantize(Decimal('1') if d == 0 else Decimal('0.' + '0' * (d - 1) + '1'), ROUND_HALF_UP)
    t = '{:,}'.format(q).replace(',', '\u202f').replace('.', ',')
    return t
_p1, _p2 = _SL[0][0], _SL[0][1]
_sp = _SL[1]
PLOT_LI = ('<li><b>Kaks krunti saab ainult siis, kui läänepoolne maja liigub veel läände.</b> ÜP p 2.5.2 (5) ja ET p 5.2.1 nõuavad ridaelamu krundile vähemalt 4 000 m². '
           'Idaosa on katastripiiri ja ET joonise järgi kokku %s m², mis klapib ET numbritega (4\u202f115 + 4\u202f410 = 8\u202f525 m²). Teie märgitud kohtades ei saa ükski sirge piir anda idakrundile üle u %s m², kui majad jäävad piirist vähemalt 4 m kaugusele. '
           'Seepärast liigub maja 1 kokku %s m läände: %s m torude pärast ja %s m krundi pärast. Krundid tulevad %s ja %s m². Idakrundi piirid on katastripiir ja uus sirge piir, nii et joonise mõõtmise viga selle pinda ei mõjuta. Läänekrundi sisepiir (u %s m) on mõõdetud joonise pealt täpsusega u 0,3 m, mis teeb u 32 m² (ümardatult kuni 40 m²); selle katab läänekrundi %s m² ülejääk. '
           'ET lubab kokku kuni kolm krunti, seega peab künnapuu-äärne 4 017 m² ala (ET joonisel eraldi krunt) jääma peahoone krundi koosseisu.</li>') % (
    hu(_sp['east_total'], 0), hu(round(_p1['maxE_marks'], -1), 0), hu(_p1['move']), hu(_p1['move'] - _p1.get('extra', 0)), hu(_p1.get('extra', 0)), hu(_sp['W'].area, 0), hu(_sp['E'].area, 0),
    hu(_sp['inner_len'], 0), hu(_sp['W'].area - 4000, 0))
body = ('<style>.note.bad b{color:var(--bad)}</style><div class="note bad" style="border-left-color:var(--bad);background:var(--bad-bg)"><b>Neli asja, mis Teie märgitud asukohtadega kaasnevad.</b><ol>'
        '<li><b>Idapoolne maja jääb II väärtusklassi puu peale.</b> ET nõuab I ja II klassi puude säilitamist, kuid lubab kaaluda nooremate väärtuslike puude ümberistutamist. Uus asukoht puud ei väldi, sest idas on piirang kinnistu piirist 4 m; puu istutab ümber Vikatimees OÜ. Teine II klassi puu jääb maja põhjaserva lähedale ja vajab ehituse ajal kaitset. Vikatimehe masin Optimal 2500 võtab kuni 2,5 m läbimõõduga juurepalli, mis rusikareegli järgi (juurepall u 10 × tüve läbimõõt) tähendab kuni u 25 cm tüve ' + KT + ' (tüvede läbimõõte ei ole). ET joonisel on maja 2 all oleva II klassi puu võra u 9 m, nii et see võib masinale liiga suur olla. Vaja on Vikatimehe ülevaatust kohapeal ja MKA nõusolekut.</li>'
        '<li><b>Torud ja piirikaugus: majad on nihutatud.</b> Teie märgitud kohas ulatus läänepoolse maja idaots põhja–lõuna suunalise survetoru ja isevoolse kanalisatsiooni kaitsevööndisse (' + hu(_SL[0][0]['pipe_in0']) + ' m²); maja 1 nihke määravad torud ja krundinõue. Idapoolse maja nihke määrab 4 m kaugus kinnistu piirist: märgitud kohas oli S-maja piirist 0,3 m ja L-maja ulatus 27 m² ulatuses üle piiri; idapiiri torude vööndisse jäi see vaid 0,1–1,3 m². Nüüd on majad torude vööndi servast vähemalt 2 m ja kinnistu piirist vähemalt 4 m kaugusel. Torude asukoht on kitsenduste andmestikust, mitte mõõdistusest ' + KT + '.</li>'
        + PLOT_LI +
        '<li><b>Läänepoolne maja seisab ET parkla ja jalgtee peal</b> (P-9, P-2). Parkimine tuleb ümber paigutada P-14 ja P-6 aladele ning majade ette; kohti on vaja 10 boksile. Idakrundi juurdepääs läheb üle läänekrundi, seega on vaja teeservituuti.</li></ol></div>'
        '<section><h2>Mida vald ja MKA ridaelamult nõuavad</h2>'
        + tbl(['Nõue', 'Allikas', 'Mida see tähendab'], [
            ['Ridaelamu kuni 2 korrust; katusekorrus loetakse korruseks, kui seal saab elada', 'Kastre ÜP, tiheasustusala tingimused', 'ET lubatud „2 korrust + katusekorrus“ ei ole ridaelamule kasutatav'],
            ['Harjakõrgus kuni 9 m (viilkatus)', 'Kastre ÜP', 'ET 11 m ei kehti; madalam piir loeb'],
            ['Valitsejamaja pool kuni 2 korrust ja 8 m', 'ET p 5.3.4', 'läänepoolne maja on madalam'],
            ['Vähemalt 600 m² krunti boksi kohta, krunt vähemalt 4 000 m²', 'Kastre ÜP', '5 boksi vajab 3 000 m², krundi miinimum 4 000 m² on rangem'],
            ['Krundil üks põhihoone ja üks ühine abihoone', 'Kastre ÜP', 'kaks ridaelamut vajavad kahte krunti'],
            ['Üks hoone kuni 350 m² (ET Ver2) või kuni 400 m² (MKA Teie teksti järgi)', 'ET p 5.3.4; MKA 11.12.2026', 'variant L mahub ainult 400 m² piiri'],
            ['Vähemalt 15 m valitsejamajast; viil- või kelpkatus; naturaalsed materjalid', 'ET p 5.3.4–5.3.6', 'täidetud mõlemas variandis'],
            ['Parkimine oma krundil EVS normi järgi', 'Kastre ÜP p 5.1.3', 'kohtade arvu normist ma ei kontrollinud ' + KT]])
        + '</section>'
        + ('<section><h2>Asukoht</h2><p>Alus on ET eskiisjoonis (lk 26), millele on peale kantud katastri piirid ning Maa- ja Ruumiameti kitsenduste andmestiku torude vööndid. Joonise ja katastri sobitus on kontrollitud. Joonise pealt mõõdetud ET krundid tulevad 4\u202f095 ja 4\u202f345 m², sest ET joon jääb katastripiirist kuni 0,5 m sissepoole; kui välisserv viia katastripiirile, on idaosa ' + hu(_sp['east_total'], 0) + ' m², ET kirjutab 4\u202f115 + 4\u202f410 = 8\u202f525 m². Krundid on arvutatud sellelt aluselt. Idaosa ET sildid on joonisel heledaks tehtud, sest sealsed krundid ja näitlikud hooned on asendatud. '
           'Punane katkendjoon on Teie pintslimärk, peen punane ristkülik maja esialgne koht ja pruun maja uus koht. Hallid mõõtjooned näitavad kaugust uuest krundipiirist, kinnistu piirist ja valitsejamajast (ET joonise roosa hoone), lillad kaugust torude vööndist. Ülal on soovitatud segu (S läänes, kuna valitsejamaja pool on harja piir 8 m; L idas); all on mõlemad majad S-suuruses.</p>'
           '<figure class="zoomfig" style="margin:0;overflow-x:auto"><img src="%s" alt="Idaosa asendiplaan: ridaelamu 1 (S) läänes ja ridaelamu 2 (L) idas, torude vööndid, uus krundipiir" style="width:100%%;height:auto;border:1px solid var(--line);border-radius:6px;cursor:zoom-in"></figure>'
           '<figure class="zoomfig" style="margin:0;overflow-x:auto"><img src="%s" alt="Idaosa asendiplaan: mõlemad ridaelamud S-suuruses" style="width:100%%;height:auto;border:1px solid var(--line);border-radius:6px;cursor:zoom-in"></figure>'
           '<script>document.querySelectorAll(".zoomfig img").forEach(function(im){im.addEventListener("click",function(){var z=im.style.width==="200%%";im.style.width=z?"100%%":"200%%";im.style.maxWidth="none";im.style.cursor=z?"zoom-in":"zoom-out";});});</script>'
           % (SITE2.data_uri(os.path.join(C.HERE, 'out', 'asend-SL.png')), SITE2.data_uri(os.path.join(C.HERE, 'out', 'asend-SS.png')))
           + tbl(['', 'Maja 1 (lääs, S)', 'Maja 2 (ida, S)', 'Maja 2 (ida, L)'], [
               ['Nihe Teie märgist', hu(_SL[0][0]['move']) + ' m', hu(_SS[0][1]['move']) + ' m', hu(_SL[0][1]['move']) + ' m'],
               ['Enne: torude vööndis', hu(_SL[0][0]['pipe_in0']) + ' m²', hu(_SS[0][1]['pipe_in0']) + ' m²', hu(_SL[0][1]['pipe_in0']) + ' m²'],
               ['Pärast: kaugus torude vööndist', hu(_SL[0][0]['pipe']) + ' m', hu(_SS[0][1]['pipe']) + ' m', hu(_SL[0][1]['pipe']) + ' m'],
               ['Kaugus kinnistu piirist (vähemalt 4 m)', hu(_SL[0][0]['edge']) + ' m', hu(_SS[0][1]['edge']) + ' m', hu(_SL[0][1]['edge']) + ' m'],
               ['Kaugus uuest krundipiirist (vähemalt 4 m)', hu(_SL[1]['d1']) + ' m', hu(_SS[1]['d2']) + ' m', hu(_SL[1]['d2']) + ' m'],
               ['Kaugus valitsejamajast (ET: vähemalt 15 m)', hu(_SL[0][0]['vm']) + ' m', '–', '–'],
               ['II klassi puu maja all', 'ei', 'jah, üks', 'jah, üks'],
               ['Majade vahe', '', hu(_SS[0][0]['h'].distance(_SS[0][1]['h'])) + ' m', hu(_SL[0][0]['h'].distance(_SL[0][1]['h'])) + ' m']], (1, 2, 3))
           + '<p>Maja telg on sama mis Teie pintslijoonel ja ET joonisel. Tööruum 2 m torude vööndi servast on minu valik, normi nõue see ei ole ' + KT + '. Maja 1 asukoha määrab nüüd krundinõue, mitte toru: torude vööndini jääb ' + hu(_SL[0][0]['pipe']) + ' m. Idakrundil on üle 4\u202f000 m² ainult ' + hu(_sp['E'].area - 4000, 0) + ' m²; kui soovite 40 m² varu, liigub maja 1 veel ' + hu(_p1['extra4040'] - _p1.get('extra', 0)) + ' m läände. '
           'Ka kaks vahekaugust on täpselt piiril ja varu neil ei ole: maja 1 uuest krundipiirist ' + hu(_SL[1]['d1']) + ' m ja maja 2 kinnistu piirist ' + hu(_SS[0][1]['edge']) + '–' + hu(_SL[0][1]['edge']) + ' m. Mudelis on need katastri suhtes täpsed; lõpliku asukoha annab mõõdistus. Joonist saab suurendada sellel klõpsates.</p></section>'))
body += '<section><h2>Kaks suurusvarianti</h2><p>Mõlemas on viis boksi reas, hari piki rida, boksid vaheldumisi 0,8 m nihkes (MKA nõutud liigendus). Välisviimistlus järgib peahoone G1: kivisokkel, corten ja vana punane tellis sissepääsude ümber.</p>'
body += tbl(['', 'Variant S: väiksem', 'Variant L: avaram'], cmp)
for r in (S, L):
    body += '<h3>%s</h3><div class="sheet">%s</div><div class="sheet">%s</div><div class="sheet">%s</div>%s' % (r.name, rplan(r), relev(r, 'E'), relev(r, 'W'), urow(r))
body += ('<h3>Nõrgad kohad</h3><ul>'
         '<li><b>Variant L läänepoolse majana ei tööta hästi:</b> kaks täiskorrust 8 m sisse jätab katusele %s° kalde, mis on viilkatuse jaoks lame ja MKA silmis nõrk. L sobib idapoolseks majaks; läände sobib S.</li>'
         '<li><b>Variandi S teine korrus on katusealune:</b> põlvsein on %s m ja u 0,6 m laiune riba kummaski servas on alla 1,6 m kõrge. Magamistoad mahuvad, kuid kapid tuleb teha mõõdu järgi.</li>'
         '<li><b>„Kallim segment“ ja S ei sobi hästi kokku:</b> 92–97 m² on Tartu ümbruse tavalise ridaelamu suurus. Kallima ostja jaoks on L või S laiemate otsaboksidega.</li>'
         '<li>Korruseplaane ei ole veel; pinnad on arvutatud mahust (seinad ja trepp maha arvatud).</li></ul></section>' % (n(L.pitch['W'], 0), n(S.knee, 1)))
body += ('<section><h2>Eeskujud: mis ja kus</h2>' + tbl(['Näide', 'Koht', 'Mida näitab'], [
    [A('https://korvekaare.ee/tutvustus', 'Kõrvekaare Kodud (DOKK Architects, 2025)'), 'Kõrveküla, Tartu vald', 'viis boksi majas, kõik 4-toalised, 115,6 m², kivi ja puit, kaetud katuseterrassid: lähim võrdlus Teie turul'],
    [A('https://tahistaevakodu.ee/ridaelamud', 'Tähistaeva Kodu (planeering Arhitekt11)'), 'Saku', '115,6–130,3 m², 5–6 tuba, baashind 385 800–442 200 €: kallima segmendi suurus ja hinnatase'],
    [A('https://mesiohaka.ee/', 'Mesiohaka Niidukodud (Mari Hunt, Ahti Sepsivart)'), 'Valkse, Keila lähedal', '103,3 m² ühekorruseline, iga boks oma siseõuega: kuidas väikese pinnaga luua eramu tunnet'],
    [A('https://www.artehouse.ee/1076-2', 'Keskuse tee 7/2 ridaelamu (2022)'), 'Vahi, Tartu vald', '86–98 m², 3–4 tuba: taskukohase variandi mõõt'],
    [A('https://www.lahekinnisvara.ee/ihaste-uued-ridaelamud', 'Krookuse ja Iirise ridaelamud'), 'Ihaste, Tartu', '85,2 m², 4 tuba, 254 000 €: tavasegmendi hinnatase'],
    [A('https://llrrllrr.com/distillery', 'Põhjaka destilleerimiskoda (LLRRLLRR, 2022)'), 'Põhjaka mõis', 'uus hoone mõisa kõrval järgib vareme kontuure, kasutab kohapealt saadud kivi; vanad müürid jäävad õueruumiks'],
    [A('https://studioargus.com/projects/pilgrims-house-int', 'Vastseliina palverändurite maja (studio ARGUS, 2018)'), 'Vastseliina piiskopilinnus', 'corten punase tellise ja maakivi varemete kõrval; Muinsuskaitseameti preemia „hästi kujundatud uus hoone ajaloolises keskkonnas“ 2018']])
    + '<p>Hinnad on arendajate lehtedelt ja võivad olla muutunud. Viilkatusega ridaelamu eeskuju mõisaansamblis ma ei leidnud.</p></section>')
body += ('<section><h2>Tellisaktsent peahoonel (G1)</h2><p>ET fotol 6 on lammutatud koolimaja keldri vaheseinad punasest tellisest: see ongi „vana punane tellis“, mida saab puhastada ja uuesti kasutada. Viis kohta, kuhu see sobib:</p><ol>'
         '<li><b>Lodžade ja katuseterrasside sisepalged</b> (joonisel): corten väljas, tellis sees. Soe toon on näha just seal, kus inimene seisab.</li>'
         '<li><b>Sissepääsude portaalid</b> esiväljaku pool: u 2 m laiune tellisraam ümber ukse, nagu ridaelamute joonistel.</li>'
         '<li><b>Trepikoja sein torniosas</b> täiskõrguses, seest ja väljast sama tellis.</li>'
         '<li><b>Üks tellisrida kivisokli ja corteni vahel</b> veeninana; lahendab ka roostevee jooksmise kivile.</li>'
         '<li><b>Aiamüürid ja varjualuse tagasein.</b></li></ol>'
         '<div class="sheet">%s</div><p>Eeskuju: Vastseliina palverändurite maja, kus corten on valitud punase tellise ja maakivi kõrvale; Rotermanni Jahulao kirjelduses nimetab HGA cortenit sobivaks just paekivimüüride ja telliskaarte kõrvale. '
         'Kas keldri tellis on taaskasutuseks piisavalt terve ja külmakindel, ei ole teada ' % brick_main() + KT + '.</p></section>')
body += ('<section><h2>Valitsejamaja varjualusena</h2>'
         '<div class="note" style="border-left-color:var(--bad);background:var(--bad-bg)"><b style="color:var(--bad)">Katuse lammutamine ei ole Teie otsustada.</b> Valitsejamaja on kultuurimälestis (reg 7223). Mälestise tunnuste hulgas on registris algupärased katuse- ja vahelaekonstruktsioonid ning avatäited. '
         'ET p 5.3.1 lubab ainult restaureerimist või konserveerimist ja nõuab selleks eraldi MKA eritingimusi ja kooskõlastatud projekti. Katuse eemaldamine tähendab kaitstud osa hävitamist; MKA lubab seda tõenäoliselt ainult siis, kui ekspertiis näitab, et konstruktsiooni ei saa päästa.</div>'
         '<p>Mis Teie kasuks räägib: ET järgi hindas 2015. aasta ülevaatus katusekandmiku ja vahelaetalad avariiohtlikuks ning ehitisregistris on hoone juba „vare“. Mis vastu räägib: ET näeb hoonet kasutusel korterelamuna või muul otstarbel, ja lubab põhjaküljele 80 m² juurdeehituse alles pärast restaureerimist või konserveerimist.</p>'
         '<p><b>Pakun MKA-le esitada nii:</b> müürid konserveeritakse ja kaetakse pealt; sisse tuleb uus kerge katus oma postidel, mis vana müüri ei puuduta ja järgib endist katusekuju. All on rattad, kärud ja prügi (u 265 m², ET tabel 1). See on konserveerimine kaitsekatusega, mitte lammutamine.</p>'
         '<div class="sheet">%s</div>'
         '<p>Eeskuju: Põhjaka mõisa destilleerimiskoda (LLRRLLRR, 2022), kus uus hoone järgib vareme kontuure ja vanad müürid on jäetud õueruumiks. Millist viinakööki Te silmas pidasite, ma ei tuvastanud; ET-s on mõisaansamblis õllekoda (reg 7222), viinakööki ei nimetata. '
         'ET soovitab valitsejamaja korda teha enne uut ehitust või sellega samal ajal.</p></section>' % vmaja())
body += ('<section><h2>Mis on kontrollimata</h2><ul>'
         '<li>Asendiplaan on ET eskiisjoonisel; krundipindalade välisserv on katastripiir, läänekrundi sisepiir (u 108 m) on mõõdetud joonise pealt (täpsus u 0,3 m, u 32 m²), torude asukohad on kitsenduste andmestikust. Mõlemad vajavad geodeetilist mõõdistust ' + KT + '.</li>'
         '<li>Kastre ÜP tingimused on loetud valla seletuskirja väljavõtetest otsingutulemustes, mitte kehtestatud tervikdokumendist.</li>'
         '<li>MKA 11.12.2026 kiri (kuni kaks hoonet, kuni 400 m²) on Teie tekstist; ET Ver2 ütleb 350 m² ja kuni neli hoonet.</li>'
         '<li>Parkimisnorm, tuleohutuskujad majade ja krundipiiri vahel, valitsejamaja müüride kõrgus ja seisukord ' + KT + '.</li></ul></section>')
title = 'Kaagvere idaosa: kaks ridaelamut, valitsejamaja ja tellisaktsent'
search = 'Kaagvere mõisa idaosa kaks 5 boksiga ridaelamut omaniku märgitud asukohas: variandid S (92–97 m²) ja L (129–135 m²), Kastre ÜP ja ET nõuded, eeskujud; valitsejamaja kaitsekatusega varjualusena; tellisaktsent peahoone G1 fassaadil.'
html = ('<!DOCTYPE html>\n<html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title>\n<meta name="claude:search" content="%s">\n%s<style>%s\nh3{margin-top:14px}a{color:var(--accent)}.sheet{overflow-x:auto;margin-bottom:10px}</style></head>\n<body><main>'
        '<header><span class="eyebrow">Kaagvere mõis · Mõisaköögi tee 7 · eskiis 14.12.2026</span><h1>%s</h1>'
        '<p class="lead">Ridaelamud Teie märgitud kohtadel, kaks suurust; lisaks valitsejamaja ja vana tellis.</p></header>%s</main></body></html>'
        % (title, search, C.FONTS, C.CSS, title, body))
open(os.path.join(C.HERE, 'out', '16-ridaelamud.html'), 'w', encoding='utf-8').write(html)
for r in (S, L):
    print(r.key, 'foot %.1f eave %.2f pitch %s' % (r.foot, r.eave, {k: round(v, 1) for k, v in r.pitch.items()}), [(round(u['net']['E'], 1), round(u['net']['W'], 1)) for u in r.units], round(tot(r, 'E'), 1))
