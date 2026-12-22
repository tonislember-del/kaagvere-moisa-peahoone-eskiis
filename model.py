# -*- coding: utf-8 -*-
"""Kaagvere peahoone eel-eskiis: geomeetriamudel. Kõik pinnad arvutatakse siit koordinaatidest.
Teljed: x = piki hoonet (lääs -> ida), y = risti (0 = esiväljaku fassaad, lõuna; kasvab põhja).
Mõõdud meetrites. Ruumide ristkülikud on antud seinte SISEPINDADE vahel."""
import math

EXT, INT, COR = 0.45, 0.25, 0.20      # välissein, kandev/korteritevaheline sein, koridorisein
SOCLE, FH, CORN, PITCH = 0.45, 3.10, 0.30, 27.0
K1_AREA = 17988.0
OLD_L, OLD_D, OLD_AREA = 87.0, 18.0, 1443.0


def area(r):
    return (r[2] - r[0]) * (r[3] - r[1])


def mir(r, a):
    return (round(2 * a - r[2], 4), r[1], round(2 * a - r[0], 4), r[3])


class Floor:
    def __init__(self, name, parts):
        self.name, self.parts = name, parts
        self.spaces, self.openings, self.doors = [], [], []
        self.U, self.Uv, self.balc, self.terr = [], [], [], []
        self.entr, self.stairs, self.lifts = [], [], []

    def apt(self, id, rects, rooms, asp, pos):
        self.spaces.append(dict(id=id, kind='apt', rects=rects, rooms=rooms, asp=asp, pos=pos,
                                area=sum(area(r) for r in rects)))

    def common(self, id, label, rects):
        self.spaces.append(dict(id=id, kind='common', label=label, rects=rects,
                                area=sum(area(r) for r in rects)))

    @property
    def gross(self):
        return sum(area(p) for p in self.parts)

    @property
    def net(self):
        return sum(s['area'] for s in self.spaces if s['kind'] == 'apt')

    @property
    def comm(self):
        return sum(s['area'] for s in self.spaces if s['kind'] == 'common')

    def apts(self):
        return [s for s in self.spaces if s['kind'] == 'apt']

    def validate(self):
        rs = [(s['id'], r) for s in self.spaces for r in s['rects']]
        for i, (ia, a) in enumerate(rs):
            assert a[2] > a[0] and a[3] > a[1], (ia, a)
            assert any(a[0] >= p[0] + INT / 2 - 1e-9 and a[2] <= p[2] - INT / 2 + 1e-9 and
                       a[1] >= p[1] + EXT - 1e-9 and a[3] <= p[3] - EXT + 1e-9 for p in self.parts), \
                ('väljaspool mahtu', ia, a)
            for ib, b in rs[i + 1:]:
                ov = min(a[2], b[2]) - max(a[0], b[0]) > 1e-9 and min(a[3], b[3]) - max(a[1], b[1]) > 1e-9
                assert not ov, ('kattuvad', ia, ib)


def dv(xc, y0, y1, t=INT):      # ava vertikaalses (põhja-lõuna suunalises) seinas
    return (xc - t / 2, y0, xc + t / 2, y1)


def dh(yc, x0, x1, t=INT):      # ava horisontaalses seinas
    return (x0, yc - t / 2, x1, yc + t / 2)


# ------------------------------------------------------------------ VARIANT A
class A:
    key, title = 'A', 'Variant A'
    WL, WD, CL, CD = 8.8, 11.5, 15.0, 13.0
    L, D = 2 * WL + CL, CD
    AX = L / 2
    wy0 = (CD - WD) / 2
    wy1 = wy0 + WD
    P_W = (0, wy0, WL, wy1)
    P_C = (WL, 0, WL + CL, CD)
    P_E = (WL + CL, wy0, L, wy1)
    parts3d = [dict(r=P_W, fl=2, hipW=True, hipE=False), dict(r=P_C, fl=3, hipW=True, hipE=True),
               dict(r=P_E, fl=2, hipW=False, hipE=True)]
    cores = 1
    c0, c1 = AX - 2.4, AX + 2.4          # tuumiku seinateljed
    ym = CD / 2                          # pikisein hoone keskel


def build_A(fl, central_only=False):
    a = A
    full = fl in (1, 2) and not central_only
    F = Floor('%d. korrus' % fl, [a.P_W, a.P_C, a.P_E] if full else [a.P_C])
    core = (a.c0 + INT / 2, EXT, a.c1 - INT / 2, a.CD - EXT)
    lab = 'fuajee · trepp · lift' if fl == 1 else 'trepihall · lift'
    F.common('T', lab, [core])
    F.stairs.append((core[0] + 0.05, 7.7, core[0] + 2.55, 12.5))
    F.lifts.append((core[0] + 0.1, 2.0, core[0] + 1.7, 3.9))
    ax = a.AX
    if full:
        sw = [(EXT, a.wy0 + EXT, a.WL - INT / 2, a.ym - INT / 2),
              (a.WL + INT / 2, EXT, a.c0 - INT / 2, a.ym - INT / 2)]
        nw = [(EXT, a.ym + INT / 2, a.WL - INT / 2, a.wy1 - EXT),
              (a.WL + INT / 2, a.ym + INT / 2, a.c0 - INT / 2, a.CD - EXT)]
        F.apt('A-%d01' % fl, sw, 3, 'L + E', 'edelanurk')
        F.apt('A-%d02' % fl, nw, 3, 'P + L', 'loodenurk')
        F.apt('A-%d03' % fl, [mir(r, ax) for r in nw], 3, 'P + I', 'kirdenurk')
        F.apt('A-%d04' % fl, [mir(r, ax) for r in sw], 3, 'L + I', 'kagunurk')
        for i, (y0, y1) in enumerate([(2.6, 4.8), (8.2, 10.4)]):
            ids = ('A-%d01' % fl, 'A-%d04' % fl) if i == 0 else ('A-%d02' % fl, 'A-%d03' % fl)
            F.openings += [(dv(a.WL, y0, y1), ids[0]), (mir(dv(a.WL, y0, y1), ax), ids[1])]
        for y0, y1 in [(4.6, 5.5), (6.75, 7.65)]:
            F.doors += [dv(a.c0, y0, y1), dv(a.c1, y0, y1)]
        u = dh(a.ym, 3.9, 4.9)
        F.U += [(u, 'A-%d01' % fl, 'A-%d02' % fl), (mir(u, ax), 'A-%d04' % fl, 'A-%d03' % fl)]
        for r, i in [((9.3, 1.0, 10.3, 3.4), '01'), ((9.3, 9.6, 10.3, 12.0), '02')]:
            j = {'01': '04', '02': '03'}[i]
            F.Uv += [(r, '1–2', 'A-1' + i, 'A-2' + i), (mir(r, ax), '1–2', 'A-1' + j, 'A-2' + j)]
        if fl == 2:
            r = (12.2, 9.6, 13.2, 12.0)
            F.Uv += [(r, '2–3', 'A-202', 'A-301'), (mir(r, ax), '2–3', 'A-203', 'A-302')]
            for y0, y1 in [(2.4, 5.4), (7.6, 10.6)]:
                F.balc += [(-1.5, y0, 0, y1), mir((-1.5, y0, 0, y1), ax)]
            F.balc.append((ax - 1.6, -1.5, ax + 1.6, 0))
        else:
            for y0, y1 in [(2.0, 5.6), (7.4, 11.0)]:
                F.terr += [(-3.0, y0, 0, y1), mir((-3.0, y0, 0, y1), ax)]
            F.entr += [(ax, 0, 'S', 'PEASISSEPÄÄS'), (ax + 1.25, a.CD, 'N', 'pääs tagaväljakule')]
            F.doors += [(ax - 0.7, 0, ax + 0.7, EXT), (ax + 0.75, a.CD - EXT, ax + 1.75, a.CD)]
    else:
        n = fl
        w = [(a.WL + EXT, EXT, a.c0 - INT / 2, a.CD - EXT)]
        F.apt('A-%d01' % n, w, 2, 'L + P + L', 'keskosa lääs, läbi maja')
        F.apt('A-%d02' % n, [mir(w[0], ax)], 2, 'L + P + I', 'keskosa ida, läbi maja')
        F.doors += [dv(a.c0, 5.6, 6.5), dv(a.c1, 5.6, 6.5)]
        if fl == 3:
            r = (12.2, 9.6, 13.2, 12.0)
            F.Uv += [(r, '2–3', 'A-202', 'A-301'), (mir(r, ax), '2–3', 'A-203', 'A-302')]
        b = (9.6, a.CD, 13.3, a.CD + 1.5)
        F.balc += [b, mir(b, ax), (ax - 1.6, -1.5, ax + 1.6, 0)]
    F.validate()
    return F


# ------------------------------------------------------------------ VARIANT B
class B:
    key, title = 'B', 'Variant B'
    WL, WD, CL, CD = 19.75, 11.3, 26.0, 14.7
    L, D = 2 * WL + CL, CD
    AX = L / 2
    wy0 = (CD - WD) / 2
    wy1 = wy0 + WD
    P_W = (0, wy0, WL, wy1)
    P_C = (WL, 0, WL + CL, CD)
    P_E = (WL + CL, wy0, L, wy1)
    parts3d = [dict(r=P_W, fl=2, hipW=True, hipE=False), dict(r=P_C, fl=3, hipW=True, hipE=True),
               dict(r=P_E, fl=2, hipW=False, hipE=True)]
    cores = 2
    k0, k1 = WL, WL + 4.0                # läänepoolse tuumiku seinateljed
    xe = 8.5                             # otsakorteri ja sisemiste korterite vaheline sein
    ym = CD / 2
    cy0, cy1 = ym - 0.8, ym + 0.8        # tiiva koridori seinateljed
    bay = 4.6                            # tuumiku lõunapoolse sopi sein (2.–3. korrus)


def build_B(fl, central_only=False):
    b = B
    ax = b.AX
    full = fl in (1, 2) and not central_only
    F = Floor('%d. korrus' % fl, [b.P_W, b.P_C, b.P_E] if full else [b.P_C])
    upper = fl > 1
    kx0 = b.k0 + (INT / 2 if full else EXT)
    kx1 = b.k1 - INT / 2
    if upper:
        coreW = (kx0, b.bay + INT / 2, kx1, b.CD - EXT)
        bayW = (kx0, EXT, kx1, b.bay - INT / 2)
    else:
        coreW = (kx0, EXT, kx1, b.CD - EXT)
        bayW = None
    lab = 'trepikoda · lift' + (' · läbikäik' if fl == 1 else '')
    F.common('T1', lab, [coreW])
    F.common('T2', lab, [mir(coreW, ax)])
    st = (b.k0 + 0.2, 8.8, b.k0 + 2.8, 14.1)
    lf = (b.k0 + 0.2, 4.85, b.k0 + 1.8, 6.45)
    if not full:
        st = (st[0] + 0.3, st[1], st[2] + 0.3, st[3])
        lf = (lf[0] + 0.3, lf[1], lf[2] + 0.3, lf[3])
    F.stairs += [st, mir(st, ax)]
    F.lifts += [lf, mir(lf, ax)]
    cs = (b.k1 + INT / 2, EXT, ax - INT / 2, b.ym - INT / 2)
    cn = (b.k1 + INT / 2, b.ym + INT / 2, ax - INT / 2, b.CD - EXT)
    n = fl
    if full:
        end = (EXT, b.wy0 + EXT, b.xe - INT / 2, b.wy1 - EXT)
        ins = (b.xe + INT / 2, b.wy0 + EXT, b.k0 - INT / 2, b.cy0 - COR / 2)
        inn = (b.xe + INT / 2, b.cy1 + COR / 2, b.k0 - INT / 2, b.wy1 - EXT)
        cor = (b.xe + INT / 2, b.cy0 + COR / 2, b.k0 - INT / 2, b.cy1 - COR / 2)
        F.common('K1', 'koridor', [cor])
        F.common('K2', 'koridor', [mir(cor, ax)])
        ids = ['B-%d%02d' % (n, i) for i in range(1, 11)]
        srooms = 3 if upper else 2
        sw = [cs, bayW] if upper else [cs]
        F.apt(ids[0], [end], 3, 'L + P + L', 'läänetiiva ots, läbi maja')
        F.apt(ids[1], [ins], 2, 'L', 'läänetiib, esiväljaku pool')
        F.apt(ids[2], [inn], 2, 'P', 'läänetiib, pargi pool')
        F.apt(ids[3], sw, srooms, 'L', 'keskosa, esiväljaku pool')
        F.apt(ids[4], [cn], 2, 'P', 'keskosa, pargi pool')
        F.apt(ids[5], [mir(cn, ax)], 2, 'P', 'keskosa, pargi pool')
        F.apt(ids[6], [mir(r, ax) for r in sw], srooms, 'L', 'keskosa, esiväljaku pool')
        F.apt(ids[7], [mir(inn, ax)], 2, 'P', 'idatiib, pargi pool')
        F.apt(ids[8], [mir(ins, ax)], 2, 'L', 'idatiib, esiväljaku pool')
        F.apt(ids[9], [mir(end, ax)], 3, 'L + P + I', 'idatiiva ots, läbi maja')
        o = dv(b.k0, b.cy0 + COR / 2, b.cy1 - COR / 2)
        F.openings += [(o, 'K1'), (mir(o, ax), 'K2')]
        d1 = dv(b.xe, 6.9, 7.8)
        d2 = dh(b.cy0, 17.6, 18.5, COR)
        d3 = dh(b.cy1, 17.6, 18.5, COR)
        F.doors += [d1, mir(d1, ax), d2, mir(d2, ax), d3, mir(d3, ax)]
        u1, u2 = dv(b.xe, 3.6, 4.6), dv(b.xe, 10.1, 11.1)
        F.U += [(u1, ids[0], ids[1]), (u2, ids[0], ids[2]),
                (mir(u1, ax), ids[9], ids[8]), (mir(u2, ax), ids[9], ids[7])]
        cidS, cidN, cidN2, cidS2 = ids[3], ids[4], ids[5], ids[6]
        vend = (1.0, 9.5, 2.0, 11.9)
        if fl == 1:
            F.Uv += [(vend, '1–2', 'B-101', 'B-201'), (mir(vend, ax), '1–2', 'B-110', 'B-210')]
        else:
            F.Uv += [(vend, '1–2', 'B-101', 'B-201'), (mir(vend, ax), '1–2', 'B-110', 'B-210')]
    else:
        ids = ['B-%d%02d' % (n, i) for i in range(1, 5)]
        sw = [cs, bayW]
        F.apt(ids[0], sw, 3, 'L', 'keskosa, esiväljaku pool')
        F.apt(ids[1], [cn], 2, 'P', 'keskosa, pargi pool')
        F.apt(ids[2], [mir(cn, ax)], 2, 'P', 'keskosa, pargi pool')
        F.apt(ids[3], [mir(r, ax) for r in sw], 3, 'L', 'keskosa, esiväljaku pool')
        cidS, cidN, cidN2, cidS2 = ids
    # keskosa korterite uksed, ühendused
    d1, d2 = dv(b.k1, 5.6, 6.5), dv(b.k1, 7.7, 8.6)
    F.doors += [d1, mir(d1, ax), d2, mir(d2, ax)]
    if upper:
        o = dv(b.k1, 1.4, 3.4)
        F.openings += [(o, cidS), (mir(o, ax), cidS2)]
    u = dh(b.ym, 27.0, 28.0)
    F.U += [(u, cidS, cidN), (mir(u, ax), cidS2, cidN2),
            (dv(ax, 4.9, 5.9), cidS, cidS2), (dv(ax, 8.8, 9.8), cidN, cidN2)]
    vs, vn = (30.9, 0.9, 31.9, 3.3), (30.9, 11.3, 31.9, 13.7)
    if fl in (1, 2) and full:
        for r, i, j in [(vs, '04', '07'), (vn, '05', '06')]:
            F.Uv += [(r, '1–2', 'B-1' + i, 'B-2' + i), (mir(r, ax), '1–2', 'B-1' + j, 'B-2' + j)]
    if fl in (2, 3):
        vs2, vn2 = (25.0, 0.9, 26.0, 3.3), (25.0, 11.3, 26.0, 13.7)
        for r, i, j, i3, j3 in [(vs2, '04', '07', '01', '04'), (vn2, '05', '06', '02', '03')]:
            F.Uv += [(r, '2–3', 'B-2' + i, 'B-3' + i3), (mir(r, ax), '2–3', 'B-2' + j, 'B-3' + j3)]
    # rõdud, terrassid, sissepääsud
    if fl == 1:
        e = (b.k0 + b.k1) / 2
        F.entr += [(e, 0, 'S', 'SISSEPÄÄS 1'), (2 * ax - e, 0, 'S', 'SISSEPÄÄS 2'),
                   (b.k1 - 0.75, b.CD, 'N', 'pääs tagaväljakule'),
                   (2 * ax - b.k1 + 0.75, b.CD, 'N', 'pääs tagaväljakule')]
        ds, dn = (e - 0.7, 0, e + 0.7, EXT), (b.k1 - 1.1, b.CD - EXT, b.k1 - 0.3, b.CD)
        F.doors += [ds, mir(ds, ax), dn, mir(dn, ax)]
        t1, t2, t3 = (-3.0, 4.6, 0, 10.1), (11.0, b.wy1, 17.0, b.wy1 + 3.0), (25.5, b.CD, 31.0, b.CD + 3.0)
        F.terr += [t1, mir(t1, ax), t2, mir(t2, ax), t3, mir(t3, ax)]
    else:
        if full:
            b1, b2 = (-1.5, 5.35, 0, 9.35), (12.0, b.wy1, 16.0, b.wy1 + 1.5)
            F.balc += [b1, mir(b1, ax), b2, mir(b2, ax)]
        b3 = (26.0, b.CD, 30.5, b.CD + 1.5)
        F.balc += [b3, mir(b3, ax), (ax - 3.0, -1.5, ax + 3.0, 0)]
    F.validate()
    return F


def basement(V):
    """Keldri skeem: tsoonid seinte sisepindade vahel (tinglik, sõltub keldrimüüride uuringust)."""
    z = []
    if V is A:
        a = A
        z.append(('Panipaigad 10 tk', (EXT, a.wy0 + EXT, a.WL - INT / 2, a.wy1 - EXT)))
        z.append(('Tehnoruum', (a.WL + INT / 2, EXT, a.c0 - INT / 2, a.CD - EXT)))
        z.append(('Trepp · lift', (a.c0 + INT / 2, EXT, a.c1 - INT / 2, a.CD - EXT)))
        z.append(('Jalgrattad ~20 kohta', mir((a.WL + INT / 2, EXT, a.c0 - INT / 2, a.CD - EXT), a.AX)))
        z.append(('Reserv: hobiruum, saun, lisapanipaigad', mir((EXT, a.wy0 + EXT, a.WL - INT / 2, a.wy1 - EXT), a.AX)))
    else:
        b = B
        w = (EXT, b.wy0 + EXT, b.k0 - INT / 2, b.wy1 - EXT)
        k = (b.k0 + INT / 2, EXT, b.k1 - INT / 2, b.CD - EXT)
        z.append(('Panipaigad 24 tk', w))
        z.append(('Trepp · lift', k))
        z.append(('Tehnoruumid · säilinud mõisaaegsed keldrimüürid (eksponeerida)',
                  (b.k1 + INT / 2, EXT, 2 * b.AX - b.k1 - INT / 2, b.CD - EXT)))
        z.append(('Trepp · lift', mir(k, b.AX)))
        z.append(('Jalgrattad ~50 kohta · reserv', mir(w, b.AX)))
    return z


def heights(V, mode='3'):
    out = []
    for p in V.parts3d:
        fl = p['fl'] if mode == '3' else min(p['fl'], 2)
        if mode == '21':
            fl = 2 if p['fl'] == 3 else 1
        r = p['r']
        eave = SOCLE + fl * FH + CORN
        ridge = eave + (r[3] - r[1]) / 2 * math.tan(math.radians(PITCH))
        out.append(dict(fl=fl, eave=eave, ridge=ridge))
    return out


def summary(V):
    build = build_A if V is A else build_B
    f1, f2, f3 = build(1), build(2), build(3)
    f2c = build(2, central_only=True)
    foot = f1.gross
    c3 = area(V.P_C)
    vers = {}
    for key, fls, name in [('3', [f1, f2, f3], '3 korrust keskel, 2 tiibades'),
                           ('2', [f1, f2], '2 korrust kogu hoones'),
                           ('21', [f1, f2c], '2 korrust keskel, 1 tiibades (18. saj siluett)')]:
        ap = [s for f in fls for s in f.apts()]
        vers[key] = dict(name=name, floors=fls, bta=sum(f.gross for f in fls), net=sum(f.net for f in fls),
                         comm=sum(f.comm for f in fls), n=len(ap), apts=ap)
    return dict(V=V, f=[f1, f2, f3], foot=foot, c3=c3, share3=c3 / foot, vers=vers)


if __name__ == '__main__':
    for V in (A, B):
        s = summary(V)
        print(V.key, 'ehitisealune %.2f' % s['foot'], '3k osa %.1f%%' % (100 * s['share3']), 'L=%.2f D=%.2f' % (V.L, V.D))
        for f in s['f']:
            w = f.gross - f.net - f.comm
            print('  ', f.name, 'BTA %.2f neto %.2f ühis %.2f seinad %.2f (%.1f%%)' % (f.gross, f.net, f.comm, w, 100 * w / f.gross),
                  [(x['id'], round(x['area'], 2)) for x in f.apts()])
        for k, v in s['vers'].items():
            print('  ver', k, v['n'], 'korterit, BTA %.2f neto %.2f kesk %.1f' % (v['bta'], v['net'], v['net'] / v['n']))
        print('  kõrgused', [(round(h['eave'], 2), round(h['ridge'], 2)) for h in heights(V)])
