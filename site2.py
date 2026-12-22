# -*- coding: utf-8 -*-
"""Idaosa asendiplaan täpsel alusel: ET eskiisjoonis (lk 26) + kataster + kitsendused.
Majad nihutatakse Teie märgitud kohast vähim võimalik, et
 - torude kaitsevööndi servani jääks vähemalt CLR m,
 - kinnistu piirini vähemalt 4 m, väljaspool sanitaarkaitseala ja kaitsealust parki,
 - valitsejamajani vähemalt 15 m, majade vahel vähemalt 8 m.
Krundipiir: astmeline, kaks võrdset krunti, majad piirist vähemalt 4 m."""
import json, pickle, sys, math, io, base64
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely import wkt
from shapely.geometry import shape, Polygon, Point, LineString
from shapely.ops import unary_union

SP = '/home/user/kaagvere-moisa-peahoone-eskiis/andmed/'
ETR = '/home/user/kaagvere-moisa-peahoone-eskiis/privaatne/andmed/etfit/p26hi-26.png'   # ET joonise pilt (ainult privaatses kaustas)
sys.path.insert(0, SP + 'pipes')
from ovl import w2d, d2w  # 100 dpi joonise pikslid <-> L-EST97

Image.MAX_IMAGE_PIXELS = None
PXM = 0.127
CLR = 2.0
MIN_E = 4000    # idakrundi piirid: katastripiir ja uus sirge piir -> joonise viga seda ei mõjuta
MIN_W = 4040    # läänekrundi sisepiir (u 107 m) on joonise pealt, täpsus u 0,3 m -> kuni u 37 m²
MINPLOT = MIN_E
kma = pickle.load(open(SP + 'up/kit/all.pkl', 'rb'))
ext = pickle.load(open(SP + 'up/kit/extra.pkl', 'rb'))
VV = [(wkt.loads(g), p) for _, g, p in kma.get('kmakitsendused:kma_avalik_veevarustus', [])]
TORUD = unary_union([g for g, p in VV if 'torustik' in (p.get('nahtus_id_vaartus') or '')])
SAN = unary_union([wkt.loads(g) for _, g, p in ext.get('eelis:kr_puurk_sankaitseala', [])])
PARK = unary_union([wkt.loads(g) for _, g, p in ext.get('eelis:kr_kaitseala', [])])
PL = shape(json.load(open(SP + 'up/ky.json'))['features'][0]['geometry'])
MARKS = pickle.load(open(SP + 'pipes/marks.pkl', 'rb'))
ETP = pickle.load(open(SP + 'pipes/etplots.pkl', 'rb'))
_E0 = unary_union([ETP['4115'], ETP['4410']]).buffer(0.8).buffer(-0.8)
# ET joone väliservad jäävad katastripiirist kuni 0,5 m sissepoole: välisserv katastripiirile
EAST = unary_union([_E0, PL.exterior.buffer(0.7).intersection(PL).intersection(_E0.buffer(0.7))]).intersection(PL).buffer(0.05).buffer(-0.05)
EAST_DRAWN = _E0.area
INNER_LEN = EAST.exterior.difference(PL.exterior.buffer(0.05)).length  # joonise järgi tulev sisepiir
TREES = pickle.load(open(SP + 'pipes/trees2.pkl', 'rb'))
VM = pickle.load(open(SP + 'pipes/vm_poly.pkl', 'rb'))  # ET joonise roosa hoone (261,5 m²; ET 265 m²)
O = np.array([669250.0, 6471240.0])
_u, _v = w2d(*O)
_a = d2w(_u + 1 / PXM, _v)
AX = np.array([_a[0] - O[0], _a[1] - O[1]])
PE = np.array([-AX[1], AX[0]])


def house(c, L, D):
    c = np.array(c)
    hl, hd = L / 2, D / 2
    return Polygon([tuple(c - AX * hl - PE * hd), tuple(c + AX * hl - PE * hd), tuple(c + AX * hl + PE * hd), tuple(c - AX * hl + PE * hd)])


def ok(h, other=None):
    return (h.distance(TORUD) >= CLR and PL.buffer(-4).contains(h) and h.distance(SAN) > 0 and not h.intersects(PARK)
            and h.distance(VM) >= 15 and (other is None or h.distance(other) >= 8))


def place(dims):
    out = []
    for k, m in enumerate(MARKS):
        L, D = dims[k]
        c0 = np.array([m.centroid.x, m.centroid.y])
        h0 = house(c0, L, D)
        best = None
        for s in np.arange(-14, 14.01, 0.25):
            for t in np.arange(-8, 8.01, 0.25):
                c = c0 + AX * s + PE * t
                h = house(c, L, D)
                if ok(h, out[0]['h'] if out else None):
                    d = math.hypot(s, t)
                    if best is None or d < best[0] - 1e-9:
                        best = (d, s, t, h, c)
        d, s, t, h, c = best
        out.append({'h': h, 'h0': h0, 'c0': c0, 'c': c, 'move': d, 'along': s, 'across': t, 'mark': m, 'L': L, 'D': D,
                    'pipe0': h0.distance(TORUD), 'pipe_in0': h0.intersection(TORUD).area,
                    'pipe': h.distance(TORUD), 'edge': h.distance(PL.exterior), 'vm': h.distance(VM),
                    'trees': [(x, y, r) for x, y, r in TREES if h.distance(Point(x, y)) < r]})
    return out


def st(p):
    q = np.array(p) - O
    return float(np.dot(q, AX)), float(np.dot(q, PE))


def wp(s, t):
    return tuple(O + AX * s + PE * t)


def split(h1, h2, minplot=None, maxe=False, minw=None):
    """Sirge krundipiir (nurk ±40° risti maja teljest): mõlemad krundid >= 4000 m², majad piirist >= 4 m.
    Valitakse kõige võrdsemate pindadega lahendus."""
    c1 = np.array([h1.centroid.x, h1.centroid.y])
    best = None
    for ang in np.arange(-40, 40.1, 1):
        th = math.radians(ang)
        dv = PE * math.cos(th) + AX * math.sin(th)
        nv = np.array([dv[1], -dv[0]])
        if np.dot(nv, AX) < 0:
            nv = -nv
        for s in np.arange(0, 70, 0.25):
            c = c1 + AX * s
            cut = Polygon([tuple(c - dv * 300), tuple(c + dv * 300), tuple(c + dv * 300 + nv * 400), tuple(c - dv * 300 + nv * 400)])
            ln = LineString([tuple(c - dv * 300), tuple(c + dv * 300)])
            if h1.intersects(cut) or h1.distance(ln) < 4:
                continue
            if not h2.within(cut) or h2.distance(ln) < 4:
                break
            E_ = EAST.intersection(cut)
            W_ = EAST.difference(cut)
            if E_.geom_type != 'Polygon' or W_.geom_type != 'Polygon':
                continue
            if maxe:
                if best is None or E_.area > best[0]:
                    best = (E_.area, W_, E_, ln, ang)
                continue
            if E_.area >= (minplot or MIN_E) and W_.area >= (minw or MIN_W):
                sc = abs(E_.area - W_.area)
                if best is None or sc < best[0]:
                    best = (sc, W_, E_, ln.intersection(EAST.buffer(0.3)), ang)
    if not best:
        return None
    if maxe:
        return best[0]
    sc, W_, E_, line, ang = best
    return {'line': line, 'W': W_, 'E': E_, 'd1': h1.distance(line), 'd2': h2.distance(line), 'angle': ang, 'east_total': EAST.area}


# ---------------------------------------------------------------- joonistus
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
BASE = None
CROP = (2060, 2560, 5040, 4240)  # 200 dpi pikslites (100 dpi: 1100,1280 – 2520,2120)


def P2(x, y):
    u, v = w2d(x, y)
    return (2 * u - CROP[0], 2 * v - CROP[1])


def fnum(v, d=1):
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(str(round(float(v), 6))).quantize(Decimal('1') if d == 0 else Decimal('0.' + '0' * (d - 1) + '1'), ROUND_HALF_UP)
    return str(q).replace('.', ',')


def fint(v):
    return '{:,}'.format(int(round(v))).replace(',', ' ')


def draw(pl, sp, title, outpath):
    from shapely.ops import nearest_points
    global BASE
    if BASE is None:
        BASE = Image.open(ETR).convert('RGB').crop(CROP)
    arr = np.asarray(BASE).copy()
    m_ = Image.new('L', BASE.size, 0)
    ImageDraw.Draw(m_).polygon([P2(x, y) for x, y in EAST.buffer(1.5).exterior.coords], fill=255)
    m3_ = Image.new('L', BASE.size, 0)
    _fz = EAST.buffer(12).difference(VM.buffer(0.5))
    for _g in ([_fz] if _fz.geom_type == 'Polygon' else list(_fz.geoms)):
        ImageDraw.Draw(m3_).polygon([P2(x, y) for x, y in _g.exterior.coords], fill=255)
    blue = (arr[..., 2] > 150) & (arr[..., 0] < 115) & (arr[..., 1] < 115) & (np.asarray(m3_) > 0)
    arr[blue] = (arr[blue] * 0.015 + 255 * 0.985).astype(np.uint8)
    from scipy import ndimage as _nd
    tan = (arr[..., 0] > 145) & (arr[..., 0] < 205) & (arr[..., 1] > 100) & (arr[..., 1] < 150) & (arr[..., 2] > 30) & (arr[..., 2] < 95)
    tan = _nd.binary_opening(tan, iterations=4) & (np.asarray(m_) > 0)
    arr[tan] = (arr[tan] * 0.35 + 255 * 0.65).astype(np.uint8)
    edge = (arr[..., 2] > 150) & (arr[..., 0] < 115) & (arr[..., 1] < 115)
    edge[:, 260:] = False   # pildi servast lõigatud ET sildid (nt 4 017 m² krunt) heledaks
    arr[edge] = (arr[edge] * 0.04 + 255 * 0.96).astype(np.uint8)
    m2_ = Image.new('L', BASE.size, 0)
    ImageDraw.Draw(m2_).polygon([P2(x, y) for x, y in EAST.buffer(-0.8).exterior.coords], fill=255)
    red = (arr[..., 0] > 170) & (arr[..., 1] < 90) & (arr[..., 2] < 90) & (np.asarray(m2_) > 0)
    arr[red] = (arr[red] * 0.1 + 255 * 0.9).astype(np.uint8)
    base = Image.blend(Image.fromarray(arr), Image.new('RGB', BASE.size, (255, 255, 255)), 0.45).convert('RGBA')
    ov = Image.new('RGBA', base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f2 = ImageFont.truetype(FB, 38)
    f3 = ImageFont.truetype(FB, 33)
    f4 = ImageFont.truetype(F, 30)
    from shapely.geometry import box as sbox
    PLACED = []          # paigutatud siltide kastid (pikslites)
    OBST = []            # jooned ja hooned, mida silt ei tohi katta (pikslites)

    def pxgeom(g, w=0):
        from shapely import affinity
        from shapely.ops import transform
        return transform(lambda x, y, z=None: P2(x, y), g).buffer(w)

    def polys(g):
        return [g] if g.geom_type == 'Polygon' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'Polygon']

    def fillp(g, fill=None, outline=None, width=3):
        for q in polys(g):
            if q.is_empty:
                continue
            pts = [P2(x, y) for x, y in q.exterior.coords]
            if fill:
                d.polygon(pts, fill=fill)
            if outline:
                d.line(pts + [pts[0]], fill=outline, width=width)

    def label(xy, txt, font, fg=(20, 20, 20, 255), bg=(255, 255, 255, 235), anchor='mm'):
        bb = d.textbbox(xy, txt, font=font, anchor=anchor)
        d.rectangle([bb[0] - 6, bb[1] - 4, bb[2] + 6, bb[3] + 4], fill=bg)
        d.text(xy, txt, font=font, fill=fg, anchor=anchor)
        PLACED.append(sbox(bb[0] - 6, bb[1] - 4, bb[2] + 6, bb[3] + 4))

    def free_label(cands, txt, font, fg):
        # esimene kandidaat, mille kast ei kata jooni, maju ega teisi silte
        best = None
        for xy in cands:
            bb = d.textbbox(xy, txt, font=font, anchor='mm')
            bx = sbox(bb[0] - 8, bb[1] - 6, bb[2] + 8, bb[3] + 6)
            hit = sum(bx.intersection(o).area for o in OBST) + sum(bx.intersection(p).area for p in PLACED) * 10
            if hit == 0:
                label(xy, txt, font, fg=fg)
                return
            if best is None or hit < best[0]:
                best = (hit, xy)
        label(best[1], txt, font, fg=fg)

    def around(A_, B_, w, first=1):
        dx, dy = B_[0] - A_[0], B_[1] - A_[1]
        L_ = math.hypot(dx, dy) or 1
        ux, uy = dx / L_, dy / L_
        nx_, ny_ = -uy, ux
        mx, my = (A_[0] + B_[0]) / 2, (A_[1] + B_[1]) / 2
        out = []
        for off in (34, 52, 74, 100):
            for t in (0, -0.5, 0.5, -1, 1):
                for sgn in (first, -first):
                    out.append((mx + nx_ * off * sgn + ux * t * w, my + ny_ * off * sgn + uy * t * w))
        for e in (70, 100, 140):  # joone pikenduses
            out += [(B_[0] + ux * e, B_[1] + uy * e), (A_[0] - ux * e, A_[1] - uy * e)]
        return out

    def dashed(pts, fill, width, seg=28):
        # katkendjoon mööda kogu murdjoont (ka lühikeste lõikudega trepikujul)
        on, left = True, seg
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            L_ = math.hypot(x1 - x0, y1 - y0)
            pos = 0.0
            while pos < L_ - 1e-9:
                step = min(left, L_ - pos)
                if on:
                    a0, a1 = pos / L_, (pos + step) / L_
                    d.line([(x0 + (x1 - x0) * a0, y0 + (y1 - y0) * a0), (x0 + (x1 - x0) * a1, y0 + (y1 - y0) * a1)], fill=fill, width=width)
                pos += step
                left -= step
                if left <= 1e-9:
                    on, left = not on, seg

    DIMS = []

    def dim(p, q_, txt, col):
        A_, B_ = P2(p.x, p.y), P2(q_.x, q_.y)
        d.line([A_, B_], fill=col, width=4)
        for P_ in (A_, B_):
            d.ellipse([P_[0] - 6, P_[1] - 6, P_[0] + 6, P_[1] + 6], fill=col)
        DIMS.append((A_, B_, txt, col, -1))

    view = Polygon([d2w((CROP[0]) / 2, (CROP[1]) / 2), d2w(CROP[2] / 2, CROP[1] / 2), d2w(CROP[2] / 2, CROP[3] / 2), d2w(CROP[0] / 2, CROP[3] / 2)])
    # krundid
    if sp:
        fillp(sp['W'], fill=(46, 125, 80, 52), outline=(30, 120, 70, 255), width=4)
        fillp(sp['E'], fill=(40, 90, 170, 46), outline=(40, 90, 170, 255), width=4)
    fillp(TORUD.intersection(view), fill=(120, 40, 200, 95), outline=(110, 30, 190, 255), width=3)
    fillp(SAN.intersection(view), fill=(0, 160, 170, 60), outline=(0, 130, 140, 255), width=3)
    fillp(PL, outline=(0, 0, 0, 255), width=6)
    if sp:
        ln = sp['line']
        for g in (ln.geoms if hasattr(ln, 'geoms') else [ln]):
            dashed([P2(x, y) for x, y in g.coords], (20, 110, 60, 255), 7, seg=28)
    SHIFTS = []
    for k, q in enumerate(pl, 1):
        # Teie märk
        fillp(q['h'], fill=(120, 62, 30, 205), outline=(40, 20, 10, 255), width=4)
        for g_ in ([q['mark']] if q['mark'].geom_type == 'Polygon' else list(q['mark'].geoms)):
            dashed([P2(x, y) for x, y in g_.exterior.coords], (220, 0, 0, 255), 5, seg=22)
        fillp(q['h0'], outline=(220, 0, 0, 220), width=2)
        # puu, mis jääb maja alla (rõngas maja peal, et oleks näha)
        for x, y, r in q['trees']:
            u, v = P2(x, y)
            R = r / PXM * 2
            d.ellipse([u - R - 8, v - R - 8, u + R + 8, v + R + 8], outline=(240, 130, 0, 255), width=7)
        cc = np.array(q['h'].centroid.coords[0])
        if q['trees']:  # silt maja sellesse otsa, kus puud ei ole
            tx, ty, _r = q['trees'][0]
            sgn = -1 if np.dot(np.array([tx, ty]) - cc, AX) > 0 else 1
            wpx = d.textbbox((0, 0), 'RIDAELAMU %d' % k, font=f2)[2] + 16
            cc = cc + AX * sgn * (q['L'] / 2 - (wpx / 2 + 14) * PXM / 2)
        cu, cv = P2(*cc)
        for txt_, dy_, ft_ in (('RIDAELAMU %d' % k, -18, f2), ('%s × %s m' % (fnum(q['L']), fnum(q['D'])), 20, f4)):
            bb = d.textbbox((cu, cv + dy_), txt_, font=ft_, anchor='mm')
            d.rectangle([bb[0] - 8, bb[1] - 5, bb[2] + 8, bb[3] + 5], fill=(120, 62, 30, 255))
        d.text((cu, cv - 18), 'RIDAELAMU %d' % k, font=f2, fill=(255, 255, 255, 255), anchor='mm')
        d.text((cu, cv + 20), '%s × %s m' % (fnum(q['L']), fnum(q['D'])), font=f4, fill=(255, 255, 255, 255), anchor='mm')
        # nihke nool maja kohal, telje suunas
        off = PE * (q['D'] / 2 + 3.0)
        a = P2(*(q['c0'] + off))
        b = P2(*(q['c'] + off))
        if q['move'] > 0.3:
            d.line([a, b], fill=(200, 0, 0, 255), width=5)
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            for s_ in (-0.45, 0.45):
                d.line([b, (b[0] - 24 * math.cos(ang + s_), b[1] - 24 * math.sin(ang + s_))], fill=(200, 0, 0, 255), width=5)
            SHIFTS.append(([P2(*((q['c0'] + q['c']) / 2 + PE * (q['D'] / 2 + e_) + AX * t_)) for e_ in (6.5, 8.5, 4.8) for t_ in (0, -3, 3, -6, 6)],
                           'nihe %s m' % fnum(q['move'])))
        # vahekaugus torude vööndini
        p1, p2 = nearest_points(q['h'], TORUD)
        A, B = P2(p1.x, p1.y), P2(p2.x, p2.y)
        d.line([A, B], fill=(110, 30, 190, 255), width=4)
        for P_ in (A, B):
            d.ellipse([P_[0] - 6, P_[1] - 6, P_[0] + 6, P_[1] + 6], fill=(110, 30, 190, 255))
        DIMS.append((A, B, fnum(q['pipe']) + ' m', (90, 20, 160, 255), 1))
    GR = (50, 50, 50, 255)
    if sp:
        a_, b_ = nearest_points(pl[0]['h'], sp['line'])
        dim(a_, b_, fnum(a_.distance(b_)) + ' m', GR)
    a_, b_ = nearest_points(pl[1]['h'], PL.exterior)
    dim(a_, b_, fnum(a_.distance(b_)) + ' m', GR)
    a_, b_ = nearest_points(pl[0]['h'], VM)
    dim(a_, b_, fnum(a_.distance(b_)) + ' m', GR)
    # takistused: majad, krundijoon, kinnistu piir, torude vööndi serv, mõõtjooned, märgid
    for q in pl:
        OBST.append(pxgeom(q['h'], 2))
    if sp:
        OBST.append(pxgeom(sp['line'], 6))
    OBST.append(pxgeom(PL.exterior, 5))
    OBST.append(pxgeom(TORUD.intersection(view).boundary, 4))
    OBST.append(pxgeom(VM, 2))
    from shapely.geometry import LineString as _LS
    for A_, B_, _t, _c, _f in DIMS:
        OBST.append(_LS([A_, B_]).buffer(8))
    for q in pl:
        OBST.append(pxgeom(q['mark'].exterior if q['mark'].geom_type == 'Polygon' else q['mark'].boundary, 4))
        OBST.append(pxgeom(q['h0'].exterior, 4))
    if sp:
        OBST.append(pxgeom(sp['W'].exterior, 4))
        OBST.append(pxgeom(sp['E'].exterior, 4))
    for cands, txt in SHIFTS:
        free_label(cands, txt, f3, (170, 0, 0, 255))
    for A_, B_, txt, col, f_ in DIMS:
        w_ = d.textbbox((0, 0), txt, font=f3)[2] + 16
        free_label(around(A_, B_, w_, first=f_), txt, f3, col)
    if sp:
        hs = unary_union([q['h'] for q in pl]).buffer(9).union(TORUD.buffer(5))
        from shapely.ops import polylabel
        def inner(p):
            p = p.difference(hs)
            p = max(p.geoms, key=lambda g: g.area) if hasattr(p, 'geoms') else p
            return P2(*polylabel(p, tolerance=0.5).coords[0])
        cw = inner(sp['W'])
        ce = inner(sp['E'])
        def ring(c):
            return [c] + [(c[0] + dx, c[1] + dy) for r_ in (40, 80, 130) for dx, dy in ((r_, 0), (-r_, 0), (0, r_), (0, -r_), (r_, r_), (-r_, -r_), (r_, -r_), (-r_, r_))]
        free_label(ring(cw), 'läänekrunt %s m²' % fint(sp['W'].area), f2, (20, 100, 55, 255))
        free_label(ring(ce), 'idakrunt %s m²' % fint(sp['E'].area), f2, (30, 70, 150, 255))
    # valitsejamaja kaugus
    u, v = P2(*VM.centroid.coords[0])
    free_label([(u, v - 120), (u, v - 160), (u - 60, v - 120), (u, v - 200)], 'valitsejamaja', f3, (170, 20, 90, 255))
    # mõõtkava ja põhjasuund
    sx, sy = 60, base.size[1] - 70
    L20 = 20 / PXM * 2
    d.rectangle([sx - 14, sy - 52, sx + L20 + 60, sy + 30], fill=(255, 255, 255, 235))
    d.line([(sx, sy), (sx + L20, sy)], fill=(0, 0, 0, 255), width=6)
    for t in (0, 0.5, 1):
        d.line([(sx + L20 * t, sy - 12), (sx + L20 * t, sy + 12)], fill=(0, 0, 0, 255), width=4)
    d.text((sx, sy - 22), '0', font=f4, fill=(0, 0, 0, 255), anchor='mb')
    d.text((sx + L20 / 2, sy - 22), '10', font=f4, fill=(0, 0, 0, 255), anchor='mb')
    d.text((sx + L20, sy - 22), '20 m', font=f4, fill=(0, 0, 0, 255), anchor='mb')
    nx, ny = base.size[0] - 90, 120
    u0, v0 = w2d(669250, 6471240)
    u1, v1 = w2d(669250, 6471250)
    ang = math.atan2(v1 - v0, u1 - u0)
    d.ellipse([nx - 62, ny - 62, nx + 62, ny + 62], fill=(255, 255, 255, 235), outline=(0, 0, 0, 255), width=3)
    tip = (nx + 48 * math.cos(ang), ny + 48 * math.sin(ang))
    tail = (nx - 40 * math.cos(ang), ny - 40 * math.sin(ang))
    d.line([tail, tip], fill=(0, 0, 0, 255), width=5)
    for s in (-0.5, 0.5):
        d.line([tip, (tip[0] - 22 * math.cos(ang + s), tip[1] - 22 * math.sin(ang + s))], fill=(0, 0, 0, 255), width=5)
    d.text((nx - 70 * math.cos(ang) * 0 + 0, ny + 0), '', font=f3)
    d.text((tip[0] + 22 * math.cos(ang), tip[1] + 22 * math.sin(ang)), 'N', font=f2, fill=(0, 0, 0, 255), anchor='mm')
    img = Image.alpha_composite(base, ov).convert('RGB')
    # pealkiri ja legend
    LG = [((120, 62, 30), 'ridaelamu uues kohas'), ((200, 0, 0), 'Teie märk (katkendjoon), algne koht, nihe'),
          ((110, 30, 190), 'torude vöönd ja kaugus sellest'), ((50, 50, 50), 'kaugus krundipiirist, kinnistust, valitsejamajast'),
          (((205, 225, 210), (30, 120, 70)), 'läänekrunt'), (((205, 214, 232), (40, 90, 170)), 'idakrunt'),
          ((20, 110, 60), 'uus krundipiir (katkendjoon)'), ((0, 0, 0), 'kinnistu piir (kataster)'),
          ((230, 120, 0), 'II klassi puu maja all'), ((128, 128, 224), 'ET joonise II klassi puu'),
          ((215, 175, 130), 'taust: ET joonis lk 26; idaosa ET sildid, krundijooned ja näitlikud hooned heledad')]
    if not SAN.intersection(view).is_empty:
        LG.insert(4, ((0, 130, 140), 'puurkaevu sanitaarkaitseala'))
    W, H = img.size
    top = 70
    rows = (len(LG) + 1) // 2
    leg_h = 26 + 46 * rows
    out = Image.new('RGB', (W, H + top + leg_h), (255, 255, 255))
    out.paste(img, (0, top))
    dd = ImageDraw.Draw(out)
    dd.text((24, 18), title, font=ImageFont.truetype(FB, 34), fill=(20, 20, 20))
    for i, (c, t) in enumerate(LG):
        X = 24 + (i % 2) * (W // 2)
        Y = H + top + 18 + 46 * (i // 2)
        if isinstance(c[0], tuple):
            dd.rectangle([X, Y + 6, X + 44, Y + 30], fill=c[0], outline=c[1], width=4)
        else:
            dd.rectangle([X, Y + 6, X + 44, Y + 30], fill=c)
        dd.text((X + 58, Y + 2), t, font=ImageFont.truetype(F, 28), fill=(20, 20, 20))
    out = out.resize((2300, int(out.size[1] * 2300 / out.size[0])), Image.LANCZOS)
    out.save(outpath)
    return outpath


def data_uri(path):
    im = Image.open(path).convert('RGB')
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=80)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


def run(dims, title, outpath):
    pl = place(dims)
    sp = split(pl[0]['h'], pl[1]['h'])
    extra = 0.0
    while sp is None and extra < 15:   # maja 1 läände, kuni sirge piir annab kaks >= 4000 m² krunti
        extra += 0.25
        q = pl[0]
        c = q['c'] - AX * extra
        h = house(c, q['L'], q['D'])
        if not ok(h, None) or h.distance(pl[1]['h']) < 8:
            continue
        sp = split(h, pl[1]['h'])
        if sp:
            q.update({'h': h, 'c': c, 'move': math.hypot(q['along'] - extra, q['across']), 'along': q['along'] - extra,
                      'pipe': h.distance(TORUD), 'edge': h.distance(PL.exterior), 'vm': h.distance(VM),
                      'trees': [(x, y, r) for x, y, r in TREES if h.distance(Point(x, y)) < r], 'extra': extra})
    # kui palju nihet oleks vaja, et idakrundil oleks 40 m² varu
    ex0 = 0.0
    while ex0 < 15:
        h = house(pl[0]['c0'] + AX * (pl[0]['along'] + pl[0].get('extra', 0) - ex0) + PE * pl[0]['across'], pl[0]['L'], pl[0]['D'])
        if ok(h, None) and h.distance(pl[1]['h']) >= 8 and split(h, pl[1]['h'], minplot=4040):
            break
        ex0 += 0.25
    pl[0]['extra4040'] = ex0
    # Teie märgitud kohtades: suurim idakrunt sirge piiriga
    pl[0]['maxE_marks'] = split(pl[0]['h0'], pl[1]['h0'], maxe=True)
    if sp:
        sp['east_drawn'] = EAST_DRAWN
        sp['inner_len'] = INNER_LEN
    draw(pl, sp, title, outpath)
    return pl, sp


if __name__ == '__main__':
    for key, dims, ttl in (('SS', [(31.2, 10.0), (31.2, 10.0)], 'Variant S: mõlemad majad 31,2 × 10,0 m'),
                           ('SL', [(31.2, 10.0), (37.5, 10.6)], 'Soovitus: S läänes (31,2 × 10,0 m), L idas (37,5 × 10,6 m)')):
        pl, sp = run(dims, ttl, '/home/user/kaagvere-moisa-peahoone-eskiis/out/asend-%s.png' % key)
        for k, q in enumerate(pl, 1):
            print(key, k, 'extra', q.get('extra', 0), 'extra4040', q.get('extra4040'), 'maxE_marks', q.get('maxE_marks'), 'nihe', round(q['move'], 2), 'piki', q['along'], 'risti', q['across'], '| enne: vööndis m2', round(q['pipe_in0'], 1),
                  '| pärast: torude vööndini', round(q['pipe'], 2), 'kinnistu piirini', round(q['edge'], 2), 'valitsejamajani', round(q['vm'], 1),
                  '| II kl puu all', len(q['trees']))
        print(key, 'majade vahe', round(pl[0]['h'].distance(pl[1]['h']), 1))
        if sp:
            print(key, 'krundid', round(sp['W'].area), round(sp['E'].area), 'idaosa kokku', round(sp['east_total']), '| majad piirist', round(sp['d1'], 1), round(sp['d2'], 1),
                  '| piiri nurk', sp['angle'], '| maja 1 lisanihe krundi pärast', pl[0].get('extra', 0))
