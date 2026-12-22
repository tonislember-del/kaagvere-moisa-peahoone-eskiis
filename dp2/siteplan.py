# -*- coding: utf-8 -*-
"""DP põhijoonise skeem (SVG) igale lahendusele: krundid, hoonestusalad, hooned, teed, parklad, vaatekoridorid, puud, kitsendused.
Mõõtkava: 1 m = S px; leheküljel skaleerub (viewBox). Kõik kujundid tulevad variants.py koordinaatidest."""
import math
from shapely.geometry import box, Polygon, Point
from shapely.ops import unary_union
import geo
import variants as V

S = 3.2                                         # px meetri kohta
X0, X1, Y0, Y1 = -58.0, 210.0, -156.0, 144.0    # kuvatav ala (kohalik raam)
W, H = (X1 - X0) * S, (Y1 - Y0) * S
P = lambda x, y: ((x - X0) * S, (Y1 - y) * S)
f = lambda v: ('%.1f' % v)


def path(g):
    out = []
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.geom_type != 'Polygon' or p.area < 0.05:
            continue
        for ring in [p.exterior] + list(p.interiors):
            pts = [P(*c) for c in ring.coords]
            out.append('M' + ' L'.join('%s %s' % (f(a), f(b)) for a, b in pts) + ' Z')
    return ' '.join(out)


def shape(g, fill='none', stroke='none', sw=1.0, dash=None, op=1.0, extra=''):
    d = path(g)
    if not d:
        return ''
    da = ' stroke-dasharray="%s"' % dash if dash else ''
    return '<path d="%s" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="%s"%s fill-rule="evenodd" %s/>' % (d, fill, op, stroke, sw, da, extra)


def text(x, y, s, size=11, weight='normal', col='#1d1d1b', anchor='middle', halo=True):
    a, b = P(x, y)
    h = ' paint-order="stroke" stroke="#fff" stroke-width="3" stroke-linejoin="round"' if halo else ''
    return '<text x="%s" y="%s" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (f(a), f(b), size, weight, col, anchor, h, s)


def n0(v):
    return '{:,.0f}'.format(v).replace(',', '\u202f')


def rect_poly(r):
    return box(r[0], r[2], r[1], r[3])


def stalls(o, r, n, along='x'):
    """Parkimiskohtade jooned ristkülikus r=(x0,y0,x1,y1)."""
    x0, y0, x1, y1 = r
    if along == 'x':
        w = (x1 - x0) / n
        for i in range(1, n):
            a, b = P(x0 + i * w, y0); c, d = P(x0 + i * w, y1)
            o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#8a8478" stroke-width="0.8"/>' % (f(a), f(b), f(c), f(d)))
    else:
        w = (y1 - y0) / n
        for i in range(1, n):
            a, b = P(x0, y0 + i * w); c, d = P(x1, y0 + i * w)
            o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#8a8478" stroke-width="0.8"/>' % (f(a), f(b), f(c), f(d)))


def svg(key):
    v = V.VARS[key]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="100%%" role="img" aria-label="%s põhijoonise skeem" font-family="system-ui, -apple-system, Segoe UI, sans-serif">' % (f(W), f(H + 162), key)]
    o.append('<rect width="%s" height="%s" fill="#fbfaf6"/>' % (f(W), f(H + 162)))
    # taust: park, tiigid, kitsendused
    o.append(shape(geo.PARK.intersection(box(X0, Y0, X1, Y1)), fill='#e6efd9', op=0.7))
    for p in V.PONDS:
        o.append(shape(p, fill='#bcd3d6', stroke='#7fa3a8', sw=0.8))
    o.append(shape(geo.SAN.intersection(box(X0, Y0, X1, Y1)), fill='#59b3bd', op=0.10, stroke='#2f8f99', sw=1.2, dash='6 4'))
    o.append(shape(geo.TORUD.intersection(box(X0, Y0, X1, Y1)), fill='#8e3fd1', op=0.16, stroke='#8e3fd1', sw=0.6))
    # pinnad
    col = {'asphalt': ('#8d8d8a', '#6d6d6a'), 'gravel': ('#e4ddcf', '#b8ae9a'), 'walk': ('#efe4c8', '#cbb991'), 'water': ('#bcd3d6', '#7fa3a8')}
    for kind, p in V.surfaces():
        if kind == 'water':
            continue
        fc, sc = col[kind]
        o.append(shape(p, fill=fc, stroke=sc, sw=0.6))
    wp = V.WEST_P.bounds
    ISL = '<rect x="%s" y="%s" width="%s" height="%s" fill="#b9cf9a" stroke="#8a8478" stroke-width="0.8"/>'
    def isl(x0, y0, x1, y1):
        a, b = P(x0, y1); c, d = P(x1, y0)
        o.append(ISL % (f(a), f(b), f(c - a), f(d - b)))
    stalls(o, (wp[0], wp[1], wp[0] + 5.0, -1.0), 5, along='y'); isl(wp[0], -1.0, wp[0] + 5.0, 1.5); stalls(o, (wp[0], 1.5, wp[0] + 5.0, wp[3]), 5, along='y')
    e1, e2 = V.EAST_P1.bounds, V.EAST_P2.bounds
    stalls(o, (112.0, e1[1], 124.5, e1[3]), 5); isl(124.5, e1[1], 127.0, e1[3]); stalls(o, (127.0, e1[1], 139.5, e1[3]), 5)
    stalls(o, (168.0, e2[1], 180.5, e2[3]), 5); isl(180.5, e2[1], 183.0, e2[3]); stalls(o, (183.0, e2[1], 195.5, e2[3]), 5)
    stalls(o, V.VM_P.bounds, 4)
    o.append(shape(V.WASTE, fill='#6b6b6b', stroke='#1d1d1b', sw=0.8))
    o.append(text(47, -66.5, 'jäätmed 30 m²', 8, 'normal', '#3d3d3a'))
    for p in V.LIGHTS:
        a_, b_ = P(p.x, p.y)
        o.append('<circle cx="%s" cy="%s" r="2.6" fill="#f2c230" stroke="#6b5200" stroke-width="0.7"/>' % (f(a_), f(b_)))
    a_, b_ = P(V.HYDRANT.x, V.HYDRANT.y)
    o.append('<circle cx="%s" cy="%s" r="3.4" fill="#d7261e" stroke="#fff" stroke-width="1"/>' % (f(a_), f(b_)))
    o.append(text(V.HYDRANT.x, V.HYDRANT.y - 4.5, 'hüdrant', 8, 'normal', '#a01c15'))
    # vaatekoridorid
    for k, g in V.COR.items():
        o.append(shape(g.intersection(box(X0, Y0, X1, Y1)), fill='#d63c9a', op=0.05, stroke='#d63c9a', sw=1.3, dash='8 5'))
    # krundid
    PCOL = {'K1': '#3d6b2f', 'K2': '#7a4b1f', 'K3': '#245c8a', 'K4': '#5b3b8a'}
    for k, p in V.PLOTS.items():
        o.append(shape(p, stroke=PCOL[k], sw=2.4))
    o.append(shape(geo.PL, stroke='#1d1d1b', sw=1.2, dash='3 3'))
    # hoonestusalad (DP ehitusõigus): peahoone ala ET joonise järgi, muud: hoone + 2 m
    zones = {'K1': V.ZONE, 'K2': box(V.VM_MAIN[0], V.VM_MAIN[2], V.VM_MAIN[1], V.VM_EXT[3]).buffer(1.5, join_style=2),
             'K3': V.E['h1'].buffer(2.5, join_style=2), 'K4': V.E['h2'].buffer(2.5, join_style=2)}
    for k, z in zones.items():
        o.append(shape(z, fill='none', stroke='#c0392b', sw=1.4, dash='10 3 2 3'))
    acc = rect_poly(v['acc_rect'])
    o.append(shape(acc.buffer(1.0, join_style=2), stroke='#c0392b', sw=1.0, dash='4 3'))
    # ajaloolise peahoone kelder (arheoloogia aruanne, joonis 8)
    import pickle
    yl = pickle.load(open(geo.SP + 'arh/yellow_px.pkl', 'rb'))['px']
    cel = Polygon([((u - 1486) * 0.0635, (2394 - w) * 0.0635) for u, w in yl])
    o.append(shape(cel, stroke='#d18a00', sw=1.6, dash='5 3'))
    # ET puud: II klass idaosas (andmestik trees2, raadius = võra)
    for x_, y_, r_ in geo.TREES_RAW:
        lx, ly = geo.w2l(x_, y_)
        a_, b_ = P(lx, ly)
        o.append('<circle cx="%s" cy="%s" r="%s" fill="#6c79d6" fill-opacity="0.35" stroke="#2c3aa0" stroke-width="1"/>' % (f(a_), f(b_), f(max(r_, 1.5) * S)))
    # puud
    for k, x, y, r, h in v['trees']:
        if k == 'park':
            continue
        c = {'I': ('#e0533a', 0.55), 'II': ('#6c79d6', 0.5), 'III': ('#7fc06a', 0.45), 'parkla': ('#5f9a46', 0.6)}[k]
        a, b = P(x, y)
        o.append('<circle cx="%s" cy="%s" r="%s" fill="%s" fill-opacity="%s" stroke="#4d7a3a" stroke-width="0.5"/>' % (f(a), f(b), f(r * S), c[0], c[1]))
    # hooned
    for r in v['H']['rects']:
        o.append(shape(rect_poly(r), fill='#1f3f75', stroke='#0b1d3d', sw=1.0, op=0.92))
    for part in v['H']['parts']:
        x0, x1, y0, y1 = part.rect
        if part.roof in ('gx', 'gy', 'hip'):
            if part.roof == 'gx' or (part.roof == 'hip' and x1 - x0 >= y1 - y0):
                yy = (y0 + y1) / 2; r_ = min(x1 - x0, y1 - y0) / 2 if part.roof == 'hip' else 0
                a, b = P(x0 + r_, yy); c, d = P(x1 - r_, yy)
            else:
                xx = (x0 + x1) / 2; r_ = min(x1 - x0, y1 - y0) / 2 if part.roof == 'hip' else 0
                a, b = P(xx, y0 + r_); c, d = P(xx, y1 - r_)
            o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#fff" stroke-width="1.1" stroke-dasharray="4 2"/>' % (f(a), f(b), f(c), f(d)))
    o.append(shape(acc, fill='#4a5160', stroke='#1d1d1b', sw=0.8))
    vm = box(V.VM_MAIN[0], V.VM_MAIN[2], V.VM_MAIN[1], V.VM_MAIN[3]); ve = box(V.VM_EXT[0], V.VM_EXT[2], V.VM_EXT[1], V.VM_EXT[3])
    o.append(shape(vm, fill='#e05a9b', stroke='#7a1d4d', sw=1.0)); o.append(shape(ve, fill='#f3b2cf', stroke='#7a1d4d', sw=0.8, dash='3 2'))
    for h in (V.E['h1'], V.E['h2']):
        o.append(shape(h, fill='#a0622d', stroke='#4a2a0d', sw=1.0))
    # sildid
    c1 = V.PLOTS['K1'].representative_point()
    lab = {'K1': (10.0, 62.0), 'K2': (40.0, -110.0), 'K3': (88.0, -92.0), 'K4': (184.0, -100.0)}
    for k, p in V.PLOTS.items():
        x, y = lab[k]
        o.append(text(x, y, '%s  %s m²' % (k, n0(p.area)), 13, 'bold', PCOL[k]))
    o.append(text(30.5, 24.5, '%s, %s m²' % (v['title'], f(v['foot']).replace('.', ',')), 12, 'bold', '#0b1d3d'))
    o.append(text(v['acc_rect'][0] - 1.5, v['acc_rect'][3] + 3, 'abihoone %s m²' % n0(v['acc_fp']), 10, 'normal', '#1d1d1b', 'end'))
    o.append(text(76.0, -27.5, 'valitsejamaja + %s m²' % n0((V.VM_EXT[1] - V.VM_EXT[0]) * (V.VM_EXT[3] - V.VM_EXT[2])), 10, 'bold', '#7a1d4d'))
    for h, t in ((V.E['h1'], v['east'][0]), (V.E['h2'], v['east'][1])):
        c = h.centroid
        o.append(text(c.x, c.y + 7.5, 'ridaelamu %s, %d boksi, 312 m²' % (t, V.EAST_UNITS[t]), 10, 'bold', '#4a2a0d'))
    o.append(text(5, -46, 'künnapuu', 10, 'bold', '#8a2a14'))
    for k, (x, y) in {'1': (40, 100), '2': (58, -40), '3': (66, 60)}.items():
        o.append(text(x, y, 'vaatekoridor %s' % k, 10, 'bold', '#a52a74'))
    o.append(text(-30, -40, 'puurkaevu sanitaarkaitseala', 9, 'normal', '#1f6f77'))
    o.append(text(-8.6, -17.5, ('parkla 10 + varjualune %d' % v['shelter']['spaces']) if v['shelter'] else 'parkla 10 + garaaž', 9, 'normal', '#5b5345'))
    o.append(text(126, -66.0, 'parkla 10', 9, 'normal', '#5b5345')); o.append(text(182, -75.5, 'parkla 10', 9, 'normal', '#5b5345'))
    o.append(text(76, -128, 'juurdepääs, riba u 4 m, tee u 3,2 m (asfalt)', 9, 'normal', '#3d3d3a', 'start'))
    # põhjasuund: kohaliku +Y ilmakaar 331,5° -> põhi on +Y-st 28,5° päripäeva
    ax, ay = W - 50, 60
    th = math.radians(28.5)
    tip = (ax + 26 * math.sin(th), ay - 26 * math.cos(th)); tail = (ax - 26 * math.sin(th), ay + 26 * math.cos(th))
    o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#1d1d1b" stroke-width="2" marker-end="url(#ar)"/>' % (f(tail[0]), f(tail[1]), f(tip[0]), f(tip[1])))
    o.append('<defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#1d1d1b"/></marker></defs>')
    o.append('<text x="%s" y="%s" font-size="14" font-weight="bold" text-anchor="middle">N</text>' % (f(tip[0] + 10 * math.sin(th)), f(tip[1] - 8)))
    # mõõtkavajoon 50 m
    bx, by = 30, H - 24
    o.append('<rect x="%s" y="%s" width="%s" height="6" fill="#1d1d1b"/><rect x="%s" y="%s" width="%s" height="6" fill="#fff" stroke="#1d1d1b"/>' % (bx, by, f(25 * S), f(bx + 25 * S), by, f(25 * S)))
    o.append('<text x="%s" y="%s" font-size="11">0</text><text x="%s" y="%s" font-size="11">25</text><text x="%s" y="%s" font-size="11">50 m</text>' % (bx - 3, by - 4, f(bx + 25 * S - 6), by - 4, f(bx + 50 * S - 10), by - 4))
    # legend
    ly = H + 14
    leg = [('#1f3f75', 'peahoone kohale kavandatud hoone'), ('#a0622d', 'ridaelamu (kasutaja märgitud kohad)'), ('#e05a9b', 'valitsejamaja (restaureeritakse)'),
           ('#4a5160', 'abihoone'), ('#8d8d8a', 'asfalt'), ('#e4ddcf', 'kruus, parkla'), ('#efe4c8', 'graniitsõelmetega rada'),
           ('#7fc06a', 'ET puud: III klass'), ('#e0533a', 'I klass (künnapuu)'), ('#8e3fd1', 'vee- ja kanalisatsioonitorude kaitsevöönd'), ('#59b3bd', 'puurkaevu sanitaarkaitseala'),
           ('#f2c230', 'valgusti (25)'), ('#6b6b6b', 'jäätmete kogumisplats'), ('#d7261e', 'hüdrant'), ('#6c79d6', 'II klassi puu (andmestik)'), ('#d18a00', '19. saj peahoone kelder')]
    for i, (c, t) in enumerate(leg):
        x = 30 + (i % 3) * (W - 60) / 3; y = ly + (i // 3) * 22
        o.append('<rect x="%s" y="%s" width="16" height="11" fill="%s" stroke="#555" stroke-width="0.5"/><text x="%s" y="%s" font-size="12">%s</text>' % (f(x), f(y), c, f(x + 22), f(y + 10), t))
    y = ly + 5 * 22 + 22
    o.append('<line x1="30" y1="%s" x2="54" y2="%s" stroke="#c0392b" stroke-width="1.6" stroke-dasharray="10 3 2 3"/><text x="60" y="%s" font-size="12">hoonestusala</text>' % (f(y), f(y), f(y + 4)))
    o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#d63c9a" stroke-width="1.6" stroke-dasharray="8 5"/><text x="%s" y="%s" font-size="12">vaatekoridor (ET joonis)</text>' % (f(30 + (W - 60) / 3), f(y), f(54 + (W - 60) / 3), f(y), f(60 + (W - 60) / 3), f(y + 4)))
    o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#3d6b2f" stroke-width="2.4"/><text x="%s" y="%s" font-size="12">uus krundipiir</text>' % (f(30 + 2 * (W - 60) / 3), f(y), f(54 + 2 * (W - 60) / 3), f(y), f(60 + 2 * (W - 60) / 3), f(y + 4)))
    o.append('</svg>')
    return '\n'.join(x for x in o if x)


if __name__ == '__main__':
    import os
    os.makedirs('/home/user/kaagvere-moisa-peahoone-eskiis/dp2/svg', exist_ok=True)
    for k in V.VARS:
        open('/home/user/kaagvere-moisa-peahoone-eskiis/dp2/svg/%s.svg' % k, 'w', encoding='utf-8').write(svg(k))
    print('ok')
