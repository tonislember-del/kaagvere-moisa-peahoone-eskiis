# -*- coding: utf-8 -*-
"""Lihtne mahugeneraator: hooned kastidest, viil- ja kelpkatustest, akendest, rõdudest ja treppidest.
Väljund: võrgud materjaliklasside kaupa (Blender v3 loeb need otse) ja jalajäljed pindade arvutuseks.
Kohalik raam: x ida (piki hoonestusala), y põhi (jõe pool), z üles, maapind z = 0."""
import math
from shapely.geometry import box as sbox, Polygon
from shapely.ops import unary_union

PITCH = 25.0          # fermide kalle (kraadi), kõigil katustel
FFL0 = 0.45           # 1. korruse põrand maapinnast
CAP = 0.10            # harjaplekk
OV = 0.45             # räästa üleulatus
TH = 0.28             # katuse paksus (räästa otsalaud)


def rise(span, pitch=PITCH):
    return span / 2.0 * math.tan(math.radians(pitch))


class Mesh:
    def __init__(s):
        s.g = {}

    def face(s, mat, pts):
        v, f = s.g.setdefault(mat, ([], []))
        i0 = len(v)
        v.extend([tuple(round(c, 4) for c in p) for p in pts])
        f.append(list(range(i0, i0 + len(pts))))

    def box(s, mat, x0, x1, y0, y1, z0, z1, top=True, bottom=False):
        F = s.face
        if top:
            F(mat, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
        if bottom:
            F(mat, [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)])
        F(mat, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)])   # S
        F(mat, [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)])   # N
        F(mat, [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)])   # W
        F(mat, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)])   # E

    def merge(s, other):
        for m, (v, f) in other.g.items():
            V, Fl = s.g.setdefault(m, ([], []))
            i0 = len(V)
            V.extend(v)
            Fl.extend([[i + i0 for i in ff] for ff in f])

    def json(s):
        return {m: {'v': v, 'f': f} for m, (v, f) in s.g.items()}


# ---------------------------------------------------------------- katused
def roof_gable(M, wall, roof, x0, x1, y0, y1, ze, axis='x', pitch=PITCH, ov=OV, ovg=0.30):
    """Viilkatus: hari piki axis. Viilukolmnurgad seinamaterjalist, katusetasandid paksusega, räästa otsalaud."""
    if axis == 'x':
        span = y1 - y0; ym = (y0 + y1) / 2; zr = ze + rise(span, pitch)
        # viilud
        M.face(wall, [(x0, y0, ze), (x0, y1, ze), (x0, ym, zr)])
        M.face(wall, [(x1, y1, ze), (x1, y0, ze), (x1, ym, zr)])
        dz = ov * math.tan(math.radians(pitch))
        a, b = x0 - ovg, x1 + ovg
        for (yo, ye) in ((y0 - ov, ym), (y1 + ov, ym)):
            z_lo = ze - dz
            p = [(a, yo, z_lo), (b, yo, z_lo), (b, ye, zr), (a, ye, zr)]
            M.face(roof, p)
            q = [(x, y, z + TH) for x, y, z in p]
            M.face(roof, q)
            M.face(roof, [p[0], p[1], q[1], q[0]])                  # räästa otsalaud
            M.face(roof, [p[0], q[0], q[3], p[3]]); M.face(roof, [p[1], p[2], q[2], q[1]])
        M.box(roof, a, b, ym - 0.12, ym + 0.12, zr + TH - 0.02, zr + TH + CAP)
        return zr + TH + CAP
    else:
        span = x1 - x0; xm = (x0 + x1) / 2; zr = ze + rise(span, pitch)
        M.face(wall, [(x1, y0, ze), (x0, y0, ze), (xm, y0, zr)])
        M.face(wall, [(x0, y1, ze), (x1, y1, ze), (xm, y1, zr)])
        dz = ov * math.tan(math.radians(pitch))
        a, b = y0 - ovg, y1 + ovg
        for (xo, xe) in ((x0 - ov, xm), (x1 + ov, xm)):
            z_lo = ze - dz
            p = [(xo, a, z_lo), (xo, b, z_lo), (xe, b, zr), (xe, a, zr)]
            M.face(roof, p)
            q = [(x, y, z + TH) for x, y, z in p]
            M.face(roof, q)
            M.face(roof, [p[0], p[1], q[1], q[0]])
            M.face(roof, [p[0], q[0], q[3], p[3]]); M.face(roof, [p[1], p[2], q[2], q[1]])
        M.box(roof, xm - 0.12, xm + 0.12, a, b, zr + TH - 0.02, zr + TH + CAP)
        return zr + TH + CAP


def roof_hip(M, roof, x0, x1, y0, y1, ze, pitch=PITCH, ov=OV):
    """Kelpkatus: kõik neli tahku sama kaldega; hari pikema külje suunas (ruudul püramiid)."""
    a, b, c, d = x0 - ov, x1 + ov, y0 - ov, y1 + ov
    dz = ov * math.tan(math.radians(pitch)); zl = ze - dz
    w, h = b - a, d - c
    r = min(w, h) / 2.0
    zr = zl + r * math.tan(math.radians(pitch))
    if w >= h:
        p1, p2 = (a + r, (c + d) / 2, zr), (b - r, (c + d) / 2, zr)
        faces = [[(a, c, zl), (b, c, zl), p2, p1], [(b, d, zl), (a, d, zl), p1, p2], [(a, d, zl), (a, c, zl), p1], [(b, c, zl), (b, d, zl), p2]]
    else:
        p1, p2 = ((a + b) / 2, c + r, zr), ((a + b) / 2, d - r, zr)
        faces = [[(a, c, zl), (b, c, zl), p1], [(b, d, zl), (a, d, zl), p2], [(a, d, zl), (a, c, zl), p1, p2], [(b, c, zl), (b, d, zl), p2, p1]]
    for f in faces:
        M.face(roof, f)
        M.face(roof, [(x, y, z + TH) for x, y, z in f])
    for (p, q) in (((a, c), (b, c)), ((b, c), (b, d)), ((b, d), (a, d)), ((a, d), (a, c))):
        M.face(roof, [(p[0], p[1], zl), (q[0], q[1], zl), (q[0], q[1], zl + TH), (p[0], p[1], zl + TH)])
    if abs(p1[0] - p2[0]) + abs(p1[1] - p2[1]) > 0.01:
        if w >= h:
            M.box(roof, p1[0], p2[0], p1[1] - 0.12, p1[1] + 0.12, zr + TH - 0.02, zr + TH + CAP)
        else:
            M.box(roof, p1[0] - 0.12, p1[0] + 0.12, p1[1], p2[1], zr + TH - 0.02, zr + TH + CAP)
    return zr + TH + CAP


# ---------------------------------------------------------------- avad
def window(M, face, x0, x1, y0, y1, a0, a1, z0, z1, frame='frame', glass='glass', fw=0.09):
    """Aken fassaadile: face N/S (a = x) või E/W (a = y). Klaas 3 cm seinast väljas, raam 7 cm."""
    o = 0.03
    if face in 'NS':
        y = (y1 + o) if face == 'N' else (y0 - o)
        sg = 1 if face == 'N' else -1
        M.face(glass, [(a0, y, z0), (a1, y, z0), (a1, y, z1), (a0, y, z1)] if face == 'S' else [(a1, y, z0), (a0, y, z0), (a0, y, z1), (a1, y, z1)])
        yy = sorted([y - sg * 0.02, y + sg * 0.16])
        for bx in ((a0 - fw, a0, z0 - fw, z1 + fw), (a1, a1 + fw, z0 - fw, z1 + fw), (a0, a1, z0 - fw, z0), (a0, a1, z1, z1 + fw)):
            M.box(frame, bx[0], bx[1], yy[0], yy[1], bx[2], bx[3])
    else:
        x = (x1 + o) if face == 'E' else (x0 - o)
        sg = 1 if face == 'E' else -1
        M.face(glass, [(x, a0, z0), (x, a1, z0), (x, a1, z1), (x, a0, z1)] if face == 'E' else [(x, a1, z0), (x, a0, z0), (x, a0, z1), (x, a1, z1)])
        xx = sorted([x - sg * 0.02, x + sg * 0.16])
        for bx in ((a0 - fw, a0, z0 - fw, z1 + fw), (a1, a1 + fw, z0 - fw, z1 + fw), (a0, a1, z0 - fw, z0), (a0, a1, z1, z1 + fw)):
            M.box(frame, xx[0], xx[1], bx[0], bx[1], bx[2], bx[3])


def balcony(M, face, a0, a1, at, depth, z, rail='railglass', slab='slab'):
    """Rõdu seinast at (N: y = at, väljapoole +y). Plaat 0,18 m, klaaspiire 1,0 m. Tagastab projektsiooni ristküliku."""
    if face == 'N':
        x0, x1, y0, y1 = a0, a1, at, at + depth
    elif face == 'S':
        x0, x1, y0, y1 = a0, a1, at - depth, at
    elif face == 'E':
        x0, x1, y0, y1 = at, at + depth, a0, a1
    else:
        x0, x1, y0, y1 = at - depth, at, a0, a1
    M.box(slab, x0, x1, y0, y1, z - 0.18, z, bottom=True)
    t = 0.02
    if face in 'NS':
        yo = y1 if face == 'N' else y0
        M.box(rail, x0, x1, yo - t, yo + t, z, z + 1.0)
        M.box(rail, x0 - t, x0 + t, y0, y1, z, z + 1.0); M.box(rail, x1 - t, x1 + t, y0, y1, z, z + 1.0)
    else:
        xo = x1 if face == 'E' else x0
        M.box(rail, xo - t, xo + t, y0, y1, z, z + 1.0)
        M.box(rail, x0, x1, y0 - t, y0 + t, z, z + 1.0); M.box(rail, x0, x1, y1 - t, y1 + t, z, z + 1.0)
    return (x0, x1, y0, y1)


def slat_screen(M, face, x0, x1, y0, y1, z0, z1, mat='larch', w=0.06, gap=0.16):
    """Vertikaalsed liistud fassaadi ees (trepikoja ekraan)."""
    if face in 'NS':
        y = y1 if face == 'N' else y0 - 0.06
        a = x0
        while a + w <= x1 + 1e-6:
            M.box(mat, a, a + w, y, y + 0.06, z0, z1); a += w + gap
    else:
        x = x1 if face == 'E' else x0 - 0.06
        a = y0
        while a + w <= y1 + 1e-6:
            M.box(mat, x, x + 0.06, a, a + w, z0, z1); a += w + gap


def portal(M, face, x0, x1, y0, y1, a, w=1.2, h=2.4, mat='brick', door='door'):
    """Tellisportaal ukse ümber: raam 0,5 m, väljaulatus 0,3 m."""
    t, o = 0.5, 0.30
    if face == 'S':
        y = y0
        M.box(mat, a - w / 2 - t, a + w / 2 + t, y - o, y, 0, h + t)
        M.face(door, [(a - w / 2, y - o - 0.01, FFL0), (a + w / 2, y - o - 0.01, FFL0), (a + w / 2, y - o - 0.01, h), (a - w / 2, y - o - 0.01, h)])
        return (a - w / 2 - t, a + w / 2 + t, y - o, y)
    if face == 'N':
        y = y1
        M.box(mat, a - w / 2 - t, a + w / 2 + t, y, y + o, 0, h + t)
        M.face(door, [(a + w / 2, y + o + 0.01, FFL0), (a - w / 2, y + o + 0.01, FFL0), (a - w / 2, y + o + 0.01, h), (a + w / 2, y + o + 0.01, h)])
        return (a - w / 2 - t, a + w / 2 + t, y, y + o)
    if face == 'W':
        x = x0
        M.box(mat, x - o, x, a - w / 2 - t, a + w / 2 + t, 0, h + t)
        M.face(door, [(x - o - 0.01, a + w / 2, FFL0), (x - o - 0.01, a - w / 2, FFL0), (x - o - 0.01, a - w / 2, h), (x - o - 0.01, a + w / 2, h)])
        return (x - o, x, a - w / 2 - t, a + w / 2 + t)
    x = x1
    M.box(mat, x, x + o, a - w / 2 - t, a + w / 2 + t, 0, h + t)
    M.face(door, [(x + o + 0.01, a - w / 2, FFL0), (x + o + 0.01, a + w / 2, FFL0), (x + o + 0.01, a + w / 2, h), (x + o + 0.01, a - w / 2, h)])
    return (x, x + o, a - w / 2 - t, a + w / 2 + t)


# ---------------------------------------------------------------- maht
class Vol:
    """Ristkülikuline maht: korrused, seinamaterjal, katus ('gx' viil piki x, 'gy' viil piki y, 'hip', 'flat')."""
    def __init__(s, name, x0, x1, y0, y1, floors, wall, roof='gx', fh=3.0, roofmat='roof', pitch=PITCH, plinth=True, ze=None):
        s.name, s.x0, s.x1, s.y0, s.y1, s.floors, s.wall, s.roof, s.fh, s.roofmat, s.pitch, s.plinth = \
            name, x0, x1, y0, y1, floors, wall, roof, fh, roofmat, pitch, plinth
        s.ze = ze if ze is not None else FFL0 + floors * fh + 0.10

    @property
    def rect(s):
        return (s.x0, s.x1, s.y0, s.y1)

    @property
    def foot(s):
        return (s.x1 - s.x0) * (s.y1 - s.y0)

    def ridge_h(s):
        if s.roof == 'gx':
            return s.ze + rise(s.y1 - s.y0, s.pitch) + TH + CAP
        if s.roof == 'gy':
            return s.ze + rise(s.x1 - s.x0, s.pitch) + TH + CAP
        if s.roof == 'hip':
            w, h = s.x1 - s.x0 + 2 * OV, s.y1 - s.y0 + 2 * OV
            return s.ze - OV * math.tan(math.radians(s.pitch)) + min(w, h) / 2 * math.tan(math.radians(s.pitch)) + TH + CAP
        return s.ze + 0.3

    def build(s, M):
        if s.plinth:
            M.box('plinth', s.x0 - 0.02, s.x1 + 0.02, s.y0 - 0.02, s.y1 + 0.02, 0, FFL0, top=False)
            M.box(s.wall, s.x0, s.x1, s.y0, s.y1, FFL0, s.ze, top=(s.roof == 'flat'))
        else:
            M.box(s.wall, s.x0, s.x1, s.y0, s.y1, 0, s.ze, top=(s.roof == 'flat'))
        if s.roof == 'gx':
            return roof_gable(M, s.wall, s.roofmat, s.x0, s.x1, s.y0, s.y1, s.ze, 'x', s.pitch)
        if s.roof == 'gy':
            return roof_gable(M, s.wall, s.roofmat, s.x0, s.x1, s.y0, s.y1, s.ze, 'y', s.pitch)
        if s.roof == 'hip':
            return roof_hip(M, s.roofmat, s.x0, s.x1, s.y0, s.y1, s.ze, s.pitch)
        M.box('slab', s.x0 - 0.1, s.x1 + 0.1, s.y0 - 0.1, s.y1 + 0.1, s.ze, s.ze + 0.3)
        return s.ze + 0.3

    def windows(s, M, face, n, w, h, floors=None, sill=0.9, margin=1.2, skip=(), big=False):
        """n akent ühtlaselt fassaadil igal korrusel (floors = korruste indeksid 0..)."""
        a0, a1 = (s.x0, s.x1) if face in 'NS' else (s.y0, s.y1)
        L = a1 - a0 - 2 * margin
        for k in (floors if floors is not None else range(s.floors)):
            zf = FFL0 + k * s.fh
            z0 = zf + (0.05 if big else sill); z1 = min(z0 + h, zf + s.fh - 0.35)
            for i in range(n):
                if (k, i) in skip:
                    continue
                c = a0 + margin + (i + 0.5) * L / n
                window(M, face, s.x0, s.x1, s.y0, s.y1, c - w / 2, c + w / 2, z0, z1)


def footprint(rects):
    return unary_union([sbox(r[0], r[2], r[1], r[3]) for r in rects])
