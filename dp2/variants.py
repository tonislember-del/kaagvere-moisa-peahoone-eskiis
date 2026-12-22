# -*- coding: utf-8 -*-
"""Kaagvere DP: neli lahendust kehtivate ET (24139ET1 Ver2), Kastre ÜP ja MKA 11.12.2026 kirja piires.
Kõik pinnad ja kaugused arvutatakse siin koordinaatidest; kontrollid (assert) peatavad arvutuse, kui piir on ületatud.
Raam: geo.py (x ida piki hoonestusala, y põhi/jõe pool, m)."""
import json, math, pickle, warnings
warnings.filterwarnings('ignore')
from shapely.geometry import box, Point, Polygon, LineString
from shapely.ops import unary_union
from shapely import affinity as _aff
import geo
from bld import Mesh, Vol, window, balcony, slat_screen, portal, footprint, roof_gable, roof_hip, FFL0

E = pickle.load(open(geo.SP + 'dp2_east.pkl', 'rb'))
ETTREES = pickle.load(open(geo.SP + 'dp2_trees.pkl', 'rb'))

# ---------------------------------------------------------------- piirid (allikad: lähteülesanne, ET, ÜP; täpsustab nõuete väljavõte)
LIM = dict(et_one=400.0, et_total=1440.0, et_h=19.0, up_kh=14.0, up_rh=9.0, up_foot_cap=1000.0, up_foot_pct=0.20,
           up_3fl=0.50, up_stair=2, up_flat_plot=250.0, up_box_plot=600.0, up_plot_row=4000.0, et_plot=4000.0,
           et_east_one=325.0, et_east_vm=20.0, acc_h=5.0)

# ---------------------------------------------------------------- krundid
_rest = geo.PL.difference(E['W']).difference(E['E'])
_rest = max(_rest.geoms, key=lambda p: p.area) if _rest.geom_type == 'MultiPolygon' else _rest
YB = -26.0                                                   # K1/K2 piir: valitsejamaja juurdeehitusest (y -30,1) 4,1 m põhja pool (ÜP 2.1.2: 4 m)
K2 = _rest.intersection(box(-200, -300, 300, YB))
K2 = max(K2.geoms, key=lambda p: p.area) if K2.geom_type == 'MultiPolygon' else K2
K1 = _rest.difference(K2)
K1 = max(K1.geoms, key=lambda p: p.area) if K1.geom_type == 'MultiPolygon' else K1
K3, K4 = E['W'], E['E']
PLOTS = {'K1': K1, 'K2': K2, 'K3': K3, 'K4': K4}
for k, p in PLOTS.items():
    assert p.area >= LIM['et_plot'], (k, p.area)
assert abs(sum(p.area for p in PLOTS.values()) - geo.PL.area) < 30, sum(p.area for p in PLOTS.values())


# ---------------------------------------------------------------- vaatekoridorid ja kaitsealad (ET joonis lk 26, mõõdetud)
C3W = lambda y: 59.80 - 0.3155 * y
C3E = lambda y: (2491.37 + 0.07134 * (2394 - y / 0.0635) - 1486) * 0.0635
def _c3(y0, y1):
    return Polygon([(C3W(y0), y0), (C3E(y0), y0), (C3E(y1), y1), (C3W(y1), y1)])
COR = {'1': box(15.4, 17.7, 64.2, 141.0), '2': Polygon([(56.6, -22.0), (69.2, -36.1), (69.2, -55.1), (52.7, -67.9)]),
       '3': _c3(-30.4, 141.0)}
ZONE = box(-2.0, -16.0, 65.0, 18.0)                         # ET joonise peahoone hoonestusala (viirutatud), u
CELLAR_X = (10.0, 51.0)                                    # 19. saj peahoone kelder (arheoloogia aruanne, joonis 8)
VM_MAIN = (68.83, 82.6, -55.2, -36.4)                       # valitsejamaja põhimaht (ET joonise roosa hoone)
VM_EXT = (69.5, 82.8, -36.2, -30.8)                         # ET 5.3.2 võimalik juurdeehitus põhja poole (68 m², vaatekoridorist 3 väljas)

# ---------------------------------------------------------------- teed, parklad, rajad (ühised)
RING_C, RING_R, RING_W = (22.0, -50.0), 30.0, 5.0
RING_FULL = Point(*RING_C).buffer(RING_R).difference(Point(*RING_C).buffer(RING_R - RING_W))
RING = RING_FULL.intersection(geo.PL)                       # ainult kinnistu piiresse jääv kaar (ET 5.4.4 ajalooline kaarjas tee)
_strip = geo.PL.intersection(box(30, -160, 90, -88)).buffer(-0.4)
_strip = max(_strip.geoms, key=lambda g: g.area) if _strip.geom_type == 'MultiPolygon' else _strip   # ilma eraldi lapita K3-l
ACCESS = unary_union([_strip,                                 # kinnistu lõunariba (laius 4,5-6 m) teeks
                      LineString([(40.4, -89), (35.0, -82), (28.0, -77.5)]).buffer(2.25).intersection(geo.PL)])
EAST_LANE = unary_union([LineString([(33.0, -80.0), (50, -76.5), (152, -76.5)]).buffer(2.75, cap_style=2),   # algab juurdepääsutee ja ringi ristumiskohast
                         LineString([(150, -76.5), (160, -86.0), (192, -86.0)]).buffer(2.75, cap_style=2),
                         box(186.0, -95.3, 198.0, -83.3)])             # tupiktee lõpus 12 x 12 m ümberpööramisplats parkla kõrval (LS p 3.3)
WEST_P = box(-15.3, -13.5, -2.0, 14.0)                      # K1 parkla (ET P-23 koht): lahtine rida + sõidurada varjualuse ees; sanitaarkaitsealast väljas, piirist >= 4 m
WEST_LINK = LineString([(-6, -12), (0, -22), (4.5, -28.0)]).buffer(2.75)   # K1 parkla -> esiväljaku ring
EAST_P1 = box(112.0, -73.8, 140.0, -68.8)                   # K3 parkla risti tänavaga (5 m kohad)
EAST_P2 = box(168.0, -83.3, 197.0, -78.3)                   # K4 parkla
VM_P = box(77.5, -64.5, 87.5, -59.5)                        # K2 parkla 4 kohta valitsejamaja ees, vaatekoridorist 2 idas
VM_LINK = LineString([(82.5, -74.0), (82.5, -64.5)]).buffer(2.0)
PATHS = unary_union([
    LineString([(30.5, -20), (30.5, 3.0)]).buffer(1.25),                      # esiväljakult peaukseni (teljel)
    LineString([(-3.5, 2.0), (12.0, 2.0)]).buffer(1.0),                       # parklast majani
    LineString([(39.5, 25), (39.5, 60), (39.5, 125.0)]).buffer(1.0),           # tagaväljaku telg jõe poole (terrassid)
    LineString([(75.7, -74), (75.7, -55.5)]).buffer(1.0),                    # valitsejamaja esiuks tänavalt
    LineString([(126, -68.8), (126, -63)]).buffer(0.9), LineString([(182, -78.3), (182, -72.4)]).buffer(0.9),
])
PARK_TREES = [(-12.8, 0.25), (125.75, -71.3), (181.75, -80.8)]   # parklasaared 2,5 m, igas üks puu (ET 5.4.8)
WASTE = box(44.0, -73.4, 50.0, -68.4)                       # jäätmete kogumisplats 30 m² (LS p 3.6), K2, idaosa tänava alguses
HYDRANT = Point(100.0, -73.2)                               # hüdrant ühisveevärgil tänava ääres (LS p 3.7) [KONTROLLIMATA]
_LP = [LineString([(70, -141), (61.2, -130), (53.3, -120), (46.9, -110), (41.5, -100), (40.4, -90), (35, -82), (28, -77.5)]),
       LineString([(50, -76.5), (150, -76.5), (160, -86), (204, -86)])]
def _lights():
    """25 valgustit (kasutaja arvestus): ring 173 m, juurdepääs u 84 m, idatänav u 158 m, u 16,6 m vahega teeservas."""
    import math as _m
    pts = []
    R_ = RING_R - RING_W / 2
    k_ = 0
    for i in range(40):                                       # 10 valgustit ringi siseserval, ainult oma kinnistul
        a_ = _m.radians(-70 + i * 18)
        p_ = Point(RING_C[0] + (R_ - 3.3) * _m.cos(a_), RING_C[1] + (R_ - 3.3) * _m.sin(a_))
        if geo.PL.buffer(-0.3).contains(p_) and all(p_.distance(q) > 9 for q in pts):
            pts.append(p_); k_ += 1
        if k_ == 10:
            break
    for ln, k in ((_LP[0], 5), (_LP[1], 10)):
        for i in range(k):
            p = ln.interpolate((i + 0.5) * ln.length / k)
            if ln is _LP[0]:
                from shapely.ops import nearest_points
                q = nearest_points(ACCESS.exterior if ACCESS.geom_type == 'Polygon' else unary_union([g.exterior for g in ACCESS.geoms]), p)[0]
                d_ = max(((q.x - p.x) ** 2 + (q.y - p.y) ** 2) ** 0.5, 1e-6)
                pts.append(Point(q.x + 0.2 * (q.x - p.x) / d_, q.y + 0.2 * (q.y - p.y) / d_))   # teeservas; riba on tee jaoks täpselt piisav
            else:
                pts.append(Point(p.x, p.y - 3.6))                 # tänava lõunaserv, parklate vastas
    for q in [Point(-16.0, -11.5), Point(-16.0, 0.25), Point(-16.0, 12.0)]:  # K1 parkla tagaservas, kuni kokku 25
        if len(pts) < 25:
            pts.append(q)
    # valgusti ei seisa teel, parklas ega platsil: nihuta lähima serva taha 0,6 m
    U = unary_union([ACCESS, EAST_LANE, RING, WEST_P, WEST_LINK, EAST_P1, EAST_P2, VM_P, VM_LINK])
    from shapely.ops import nearest_points as _np
    out = []
    for p in pts:
        if U.contains(p):
            q = _np(U.boundary, p)[0]
            dx, dy = q.x - p.x, q.y - p.y
            L = max((dx * dx + dy * dy) ** 0.5, 1e-6)
            p = Point(q.x + 0.6 * dx / L, q.y + 0.6 * dy / L)
        out.append(p)
    return out
LIGHTS = _lights()
assert EAST_LANE.intersection(EAST_P2).area < 2 and EAST_LANE.intersection(EAST_P1).area < 2, 'tee ja parkla kattuvad'  # u 5 cm serv on lubatud
assert len(LIGHTS) == 25 and all(geo.PL.contains(p) for p in LIGHTS)
assert not any(unary_union([ACCESS, EAST_LANE, RING, WEST_P, WEST_LINK, EAST_P1, EAST_P2]).contains(p) for p in LIGHTS), 'valgusti teel või parklas'
assert not any(box(-2.0, -14.0, 3.2, 7.0).buffer(0.5).contains(p) or box(-2.0, -8.0, 5.0, 4.0).buffer(0.5).contains(p) for p in LIGHTS), 'valgusti abihoones'
PONDS = [Point(-3, 97).buffer(1).buffer(17).intersection(box(-30, 85, 22, 112)), _aff.scale(Point(61, 128).buffer(8.0), 2.0, 1.0)]     # ET joonis lk 26: u x 45-77, y 120-136


def surfaces():
    """(liik, polügon): asfalt ainult valitsejamajast lõunas ja idas (ET 5.4.1), mujal kruus / graniitsõelmed."""
    s = []
    for g, kind in ((ACCESS, 'asphalt'), (EAST_LANE, 'asphalt'), (RING, 'gravel'), (WEST_P, 'gravel'), (WEST_LINK, 'gravel'),
                    (EAST_P1, 'gravel'), (EAST_P2, 'gravel'), (VM_P, 'gravel'), (VM_LINK, 'gravel'), (PATHS, 'walk')):
        g = g.intersection(geo.PL.buffer(0.5))
        for p in (g.geoms if hasattr(g, 'geoms') else [g]):
            if p.geom_type == 'Polygon' and p.area > 0.5:
                s.append((kind, p))
    for p in PONDS:
        s.append(('water', p))
    return s


# ---------------------------------------------------------------- valitsejamaja (kõigis lahendustes)
def valitsejamaja(M):
    x0, x1, y0, y1 = VM_MAIN
    v = Vol('VM', x0, x1, y0, y1, 1, 'vmwall', roof='gy', fh=3.4, pitch=40.0, ze=FFL0 + 3.4 + 0.5)
    v.build(M)
    for face, n in (('W', 5), ('E', 5)):
        v.windows(M, face, n, 1.1, 1.6, floors=[0], sill=0.9, margin=1.6)
    for face in 'NS':
        v.windows(M, face, 3, 1.1, 1.6, floors=[0], sill=0.9, margin=1.6)
        a = (x0 + x1) / 2
        window(M, face, x0, x1, y0, y1, a - 0.6, a + 0.6, v.ze + 0.9, v.ze + 2.2)      # katusekorruse viiluaken
    portal(M, 'S', x0, x1, y0, y1, (x0 + x1) / 2, w=1.4, h=2.6, mat='vmwall')
    e = Vol('VMext', *VM_EXT, 1, 'larch', roof='gx', fh=3.2, pitch=30.0, ze=FFL0 + 3.2 + 0.3)
    e.build(M)
    e.windows(M, 'N', 3, 2.0, 2.2, floors=[0], big=True, margin=1.4)
    return {'foot': (x1 - x0) * (y1 - y0) + e.foot, 'ridge': max(v.ridge_h(), e.ridge_h()), 'vols': [v, e]}


# ---------------------------------------------------------------- peahoone kohale: neli hoonet
def h_torn(M):
    """DP-1 Torn ja tiib: üks korterelamu. Torn 3 k + kelpkatus, tiib 2 k + viilkatus piki telge, ühine trepikoda."""
    T = Vol('torn', 12.0, 24.6, 4.0, 15.4, 3, 'larch', roof='hip', fh=3.0)
    W = Vol('tiib', 24.6, 46.6, 4.0, 13.6, 2, 'lime', roof='gx', fh=3.0)
    S = Vol('trepikoda', 22.6, 27.4, 0.0, 4.0, 3, 'glassbox', roof='gy', fh=3.0, plinth=False)   # nurgas: torniga 2,0 m, tiivaga 2,8 m ühist seina
    for v in (T, W):
        v.build(M)
    # trepikoda: klaasist maht liistekraaniga (paistab välistrepina, kuid on suletud ühine trepikoda: korterelamu mõiste)
    M.box('glass', S.x0, S.x1, S.y0, S.y1, 0, S.ze)
    roof_gable(M, 'black', 'roof', S.x0, S.x1, S.y0, S.y1, S.ze, 'y', 25.0, ov=0.3)               # viilkatus, hari risti peaharjaga (ET 5.3.3)
    slat_screen(M, 'S', S.x0, S.x1, S.y0, S.y1, 0.2, S.ze, mat='black')
    slat_screen(M, 'E', S.x0, S.x1, S.y0, S.y1, 0.2, S.ze, mat='black')
    for k in range(4):                                                     # trepimarsid ekraani taga (vari ja rütm)
        z = FFL0 + k * 1.5
        M.box('steel', S.x0 + 0.3, S.x1 - 0.3, S.y0 + 0.4 + (k % 2) * 1.8, S.y0 + 1.8 + (k % 2) * 1.8, z, z + 0.12)
    ent = portal(M, 'S', S.x0, S.x1, S.y0 - 0.06, S.y1, (S.x0 + S.x1) / 2, w=1.4, h=2.5)
    # torn: suured klaasid jõe poole, rõdud 2. ja 3. korrusel
    for k in range(3):
        zf = FFL0 + k * 3.0
        for a0, a1 in ((13.0, 17.6), (18.6, 23.6)):
            window(M, 'N', T.x0, T.x1, T.y0, T.y1, a0, a1, zf + 0.05, zf + 2.45)
    b = [balcony(M, 'N', 13.2, 23.4, T.y1, 1.6, FFL0 + k * 3.0) for k in (1, 2)]
    T.windows(M, 'W', 2, 1.6, 2.0); T.windows(M, 'S', 2, 1.6, 2.0, margin=1.0)
    T.windows(M, 'E', 1, 1.2, 1.7, floors=[2], margin=4.0)
    # tiib: aiakorterid jõe poole (terrass maapinnal), tänavapool väiksemad aknad
    W.windows(M, 'N', 4, 2.6, 2.3, big=True, margin=1.0)
    W.windows(M, 'S', 5, 1.4, 1.9, margin=3.8)
    W.windows(M, 'E', 2, 1.3, 1.6)
    for x0 in (25.6, 36.6):
        M.box('deck', x0, x0 + 9.0, W.y1, W.y1 + 3.0, 0.0, 0.40)          # terrass maapinnal: ehitisealusesse pinda ei loeta
    parts = [T, W, S]
    rects = [T.rect, W.rect, S.rect] + b[:1] + [ent]
    three = [T.rect, S.rect] + b[:1]
    return dict(key='DP-1', parts=parts, rects=rects, three=three, stairs=1, kind='korterelamu',
                units=[('torn', 1, 3, 'üks korter korrusel, jagatav kaheks'), ('tiib', 2, 2, 'kaks korterit korrusel')],
                n_units=7, n_units_max=10, ridge=max(v.ridge_h() for v in (T, W)), entry=(25.0, 0.5))


def h_moisahoone(M):
    """DP-2 Mõisahoone: sümmeetriline korterelamu, keskosa 3 k + kelpkatus, tiivad 2 k + viilkatus piki telge."""
    C = Vol('keskosa', 23.3, 37.7, 3.0, 15.0, 3, 'lime', roof='hip', fh=3.0)
    Wl = Vol('lääne tiib', 12.0, 23.3, 4.2, 13.8, 2, 'lime', roof='gx', fh=3.0)
    We = Vol('ida tiib', 37.7, 49.0, 4.2, 13.8, 2, 'lime', roof='gx', fh=3.0)
    for v in (Wl, We, C):
        v.build(M)
    C.windows(M, 'S', 4, 1.3, 2.0, margin=1.6, skip={(0, 1), (0, 2), (1, 1), (1, 2), (2, 1), (2, 2)})
    ent = portal(M, 'S', C.x0, C.x1, C.y0, C.y1, 30.5, w=1.6, h=2.7)
    window(M, 'S', C.x0, C.x1, C.y0, C.y1, 29.3, 31.7, FFL0 + 3.0 + 0.3, FFL0 + 3.0 * 3 - 0.5)   # trepikoja kõrge aken teljel 2.-3. korrusel
    for k in range(3):
        zf = FFL0 + k * 3.0
        for a0, a1 in ((24.3, 26.3), (34.7, 36.7)):
            window(M, 'N', C.x0, C.x1, C.y0, C.y1, a0, a1, zf + 0.9, zf + 2.4)
        window(M, 'N', C.x0, C.x1, C.y0, C.y1, 27.3, 33.7, zf + 0.05, zf + 2.45)
    b = [balcony(M, 'N', 26.75, 34.25, C.y1, 1.2, FFL0 + k * 3.0) for k in (1, 2)]
    for v in (Wl, We):
        v.windows(M, 'S', 3, 1.3, 1.9, margin=1.2)
        v.windows(M, 'N', 3, 2.2, 2.3, big=True, margin=0.9)
        v.windows(M, 'W' if v is Wl else 'E', 2, 1.3, 1.9)
        M.box('deck', v.x0 + 0.8, v.x1 - 0.8, v.y1, v.y1 + 3.0, 0, 0.40)
    C.windows(M, 'E', 1, 1.2, 1.8, floors=[2], margin=4.5); C.windows(M, 'W', 1, 1.2, 1.8, floors=[2], margin=4.5)
    parts = [C, Wl, We]
    rects = [C.rect, Wl.rect, We.rect] + b[:1] + [ent]
    three = [C.rect] + b[:1]
    return dict(key='DP-2', parts=parts, rects=rects, three=three, stairs=1, kind='korterelamu',
                units=[('keskosa', 3, 2, 'kaks korterit korrusel'), ('tiivad', 2, 2, 'üks korter korrusel kummaski tiivas')],
                n_units=10, n_units_max=10, ridge=max(v.ridge_h() for v in parts), entry=(30.5, 2.7))


def h_villa(M):
    """DP-3 Mõisavilla: üksikelamu, 2 k + kelpkatus, kaks 1 k paviljoni, kivisokkel. Sümmeetriline peahoone teljel."""
    V = Vol('villa', 20.0, 41.0, 5.0, 16.5, 2, 'lime', roof='hip', fh=2.9, pitch=20.0)
    Pw = Vol('lääne paviljon', 13.0, 20.0, 6.5, 14.5, 1, 'larch', roof='hip', fh=3.2, pitch=20.0)
    Pe = Vol('ida paviljon', 41.0, 48.0, 6.5, 14.5, 1, 'larch', roof='hip', fh=3.2, pitch=20.0)
    for v in (V, Pw, Pe):
        v.build(M)
    V.windows(M, 'S', 5, 1.3, 1.9, margin=1.4, skip={(0, 2)})
    ent = portal(M, 'S', V.x0, V.x1, V.y0, V.y1, 30.5, w=1.8, h=2.8, mat='plinth')
    V.windows(M, 'N', 5, 2.0, 2.3, big=True, margin=1.2, floors=[0]); V.windows(M, 'N', 5, 1.4, 1.9, floors=[1], margin=1.2)
    for v in (Pw, Pe):
        v.windows(M, 'N', 2, 2.2, 2.4, big=True, margin=0.8); v.windows(M, 'S', 1, 1.6, 1.7, margin=2.0)
    M.box('deck', 20.0, 41.0, V.y1, V.y1 + 5.0, 0, 0.45)                    # jõepoolne terrass maapinnal
    acc = Vol('abihoone', -2.0, 5.0, -8.0, 4.0, 1, 'black', roof='gy', fh=2.7, pitch=25.0, plinth=False, ze=2.9)
    acc.build(M); acc.windows(M, 'E', 2, 1.0, 1.0, margin=2.0)
    parts = [V, Pw, Pe]
    rects = [V.rect, Pw.rect, Pe.rect, ent]
    return dict(key='DP-3', parts=parts, rects=rects, three=[], stairs=0, kind='üksikelamu', acc=[acc],
                units=[('villa', 2, 1, 'üks eluase')], n_units=1, n_units_max=1, ridge=max(v.ridge_h() for v in parts), entry=(30.5, 4.7))


def h_rida(M):
    """DP-4 Mõisa ridaelamu: 4 boksi 2 k; keskmised kaks risti harjaga (viilud lõuna ja põhja poole), äärmised piki telge."""
    xs = [11.3, 20.9, 30.5, 40.1, 49.7]
    parts = []
    for i in range(4):
        roof = 'gy' if i in (1, 2) else 'gx'
        wall = 'larch' if i in (1, 2) else 'lime'
        v = Vol('boks %d' % (i + 1), xs[i], xs[i + 1], 5.0, 15.0, 2, wall, roof=roof, fh=2.9, pitch=23.0)
        v.build(M); parts.append(v)
    ents = []
    for i, v in enumerate(parts):
        a = (v.x0 + v.x1) / 2
        ents.append(portal(M, 'S', v.x0, v.x1, v.y0, v.y1, v.x0 + 1.9 if i < 2 else v.x1 - 1.9, w=1.2, h=2.4))
        for k in range(2):
            zf = FFL0 + k * 2.9
            window(M, 'S', v.x0, v.x1, v.y0, v.y1, a - 0.6 + (1.6 if i < 2 else -1.6), a + 0.6 + (1.6 if i < 2 else -1.6), zf + 0.9, zf + 2.3)
            window(M, 'N', v.x0, v.x1, v.y0, v.y1, v.x0 + 0.9, v.x1 - 0.9, zf + 0.05, zf + 2.35)
        if i in (1, 2):
            window(M, 'S', v.x0, v.x1, v.y0, v.y1, a - 0.7, a + 0.7, v.ze + 0.6, v.ze + 1.7)
        M.box('deck', v.x0 + 0.5, v.x1 - 0.5, v.y1, v.y1 + 3.5, 0, 0.40)
    parts[0].windows(M, 'W', 2, 1.3, 1.6); parts[3].windows(M, 'E', 2, 1.3, 1.6)
    rects = [v.rect for v in parts] + ents
    return dict(key='DP-4', parts=parts, rects=rects, three=[], stairs=0, kind='ridaelamu',
                units=[('boksid', 2, 4, 'neli 2-korruselist boksi oma uksega')], n_units=4, n_units_max=4,
                ridge=max(v.ridge_h() for v in parts), entry=(30.5, 4.7))


def shelter(M, x0=-2.0, x1=3.2, y0=-14.0, y1=7.0):
    """K1 ühine abihoone ET hoonestusala lääneotsas: autode varjualune + panipaigad ja rattad. Viilkatus, kõrgus alla 5 m.
    Lahtine külg lääne poole (parkla sõidurada), tagasein ida poole (peahoone)."""
    v = Vol('varjualune', x0, x1, y0, y1, 1, 'black', roof='gy', fh=2.6, pitch=15.0, plinth=False)
    M.box('black', x0, x1, y1 - 4.0, y1, 0, v.ze)                         # suletud osa: panipaigad ja rattad (4 m)
    bays = int((y1 - 4.0 - y0) / 2.55)
    for k in range(bays + 1):
        yy = y0 + k * (y1 - 4.0 - y0) / bays
        M.box('larch', x0 + 0.05, x0 + 0.25, yy, yy + 0.2, 0, v.ze)       # postid
    M.box('black', x1 - 0.2, x1, y0, y1 - 4.0, 0, v.ze)
    roof_gable(M, 'black', 'roof', x0, x1, y0, y1, v.ze, 'y', 15.0, ov=0.4)
    return {'rect': (x0, x1, y0, y1), 'ridge': v.ridge_h(), 'foot': (x1 - x0) * (y1 - y0), 'spaces': bays}


MAIN = {'DP-1': h_torn, 'DP-2': h_moisahoone, 'DP-3': h_villa, 'DP-4': h_rida}
EASTV = {'DP-1': ('B', 'E'), 'DP-2': ('B', 'E'), 'DP-3': ('B', 'E'), 'DP-4': ('B', 'E')}
EAST_UNITS = {'B': 5, 'E': 4}
EAST_RIDGE = {'B': 7.85, 'E': 8.55}                         # round14 mudelist
VM_UNITS = {'DP-1': 1, 'DP-2': 1, 'DP-3': 1, 'DP-4': 1}
TITLE = {'DP-1': 'Torn ja tiib', 'DP-2': 'Mõisahoone', 'DP-3': 'Mõisavilla', 'DP-4': 'Mõisa ridaelamu'}


def trees_for(main_fp, extra_block=()):
    """Render- ja plaanipuud: ET joonise puud, v.a hoonete, teede ja tagaväljaku telje alt; künnapuu eraldi."""
    block = unary_union([main_fp.buffer(3.0), E['h1'].buffer(3.0), E['h2'].buffer(3.0), box(*[VM_MAIN[0], VM_MAIN[2], VM_EXT[1], VM_EXT[3]]).buffer(2.5),
                         ACCESS, EAST_LANE, RING, WEST_P, EAST_P1, EAST_P2, VM_P, VM_LINK] + list(PONDS) + list(extra_block))
    out = []
    for k, x, y, r in ETTREES:
        if block.contains(Point(x, y)) or COR['1'].contains(Point(x, y)) and y < 40:
            continue
        h = max(9.0, min(22.0, r * 4.2))
        out.append((k, x, y, r, h))
    out.append(('I', 5.0, -46.0, 11.0, 24.0))               # Kaagvere künnapuu (KLO4000681), ET joonise punane ring
    for x_, y_ in PARK_TREES:
        out.append(('parkla', x_, y_, 2.5, 10.0))
    # pargi servapuud (ainult renderduses): K1 piiri ääres ja tiikide ümber, tagaväljaku telg ja vaatekoridorid lagedaks
    import random
    rnd = random.Random(11)
    edge = K1.exterior
    n = int(edge.length / 9)
    for i in range(n):
        p = edge.interpolate(i * edge.length / n)
        for _ in range(2):
            q = Point(p.x + rnd.uniform(-7, 7), p.y + rnd.uniform(-7, 7))
            if K1.buffer(-1.5).contains(q) and not block.buffer(2).contains(q) and q.y > 22 and not COR['1'].buffer(4).contains(q) \
                    and not COR['3'].contains(q) and all(q.distance(Point(t[1], t[2])) > 6 for t in out):
                out.append(('park', round(q.x, 2), round(q.y, 2), 4.0, round(rnd.uniform(13, 21), 1)))
    return out


def build(key):
    M = Mesh()
    H = MAIN[key](M)
    vm = valitsejamaja(M)
    sh = None
    if H['kind'] in ('korterelamu', 'ridaelamu'):
        sh = shelter(M)
        acc_rect = sh['rect']; acc_ridge = sh['ridge']
    else:
        a = H['acc'][0]; acc_rect = a.rect; acc_ridge = a.ridge_h()
    fp = footprint(H['rects'])
    foot = fp.area
    three = footprint(H['three']).area if H['three'] else 0.0
    acc_fp = (acc_rect[1] - acc_rect[0]) * (acc_rect[3] - acc_rect[2])
    ev = EASTV[key]
    units = H['n_units_max'] + EAST_UNITS[ev[0]] + EAST_UNITS[ev[1]] + VM_UNITS[key]
    # ---------------- kontrollid (piirid LIM; allikad kontrolltabelis)
    chk = {}
    chk['foot_main'] = foot
    chk['main_in_zone'] = ZONE.contains(fp)
    chk['main_on_cellar'] = fp.bounds[0] <= CELLAR_X[1] and fp.bounds[2] >= CELLAR_X[0]
    chk['c1_clear'] = fp.intersection(COR['1']).area
    chk['c3_gap'] = fp.distance(COR['3'])
    chk['c2_clear'] = unary_union([fp, box(*[VM_P.bounds[i] for i in (0, 1, 2, 3)])]).intersection(COR['2']).area
    chk['acc_c3'] = box(acc_rect[0], acc_rect[2], acc_rect[1], acc_rect[3]).distance(COR['3'])
    chk['acc_san'] = box(acc_rect[0], acc_rect[2], acc_rect[1], acc_rect[3]).intersects(geo.SAN)
    chk['three_pct'] = three / foot if foot else 0
    chk['ridge'] = H['ridge']
    chk['acc_ridge'] = acc_ridge
    chk['k1_foot'] = foot + acc_fp
    chk['k1_pct'] = chk['k1_foot'] / K1.area
    chk['k1_per_unit'] = K1.area / H['n_units_max']
    chk['k3_per_box'] = K3.area / EAST_UNITS[ev[0]]
    chk['k4_per_box'] = K4.area / EAST_UNITS[ev[1]]
    chk['east_vm'] = min(E['h1'].distance(geo.VM), E['h2'].distance(geo.VM))
    chk['main_vm'] = fp.distance(geo.VM)
    chk['san_main'] = fp.intersects(geo.SAN)
    chk['units'] = units
    hl = LIM['up_kh'] if H['kind'] == 'korterelamu' else LIM['up_rh']
    assert foot <= LIM['et_one'] + 1e-6, (key, foot)
    assert chk['main_in_zone'] and chk['main_on_cellar'], key
    assert chk['c1_clear'] < 0.01 and chk['c3_gap'] > 0.5 and chk['c2_clear'] < 0.01, (key, chk['c1_clear'], chk['c3_gap'], chk['c2_clear'])
    assert chk['acc_c3'] > 0.5 and not chk['acc_san'], key
    assert ZONE.contains(box(acc_rect[0], acc_rect[2], acc_rect[1], acc_rect[3])), (key, 'abihoone väljaspool ET hoonestusala')
    assert box(acc_rect[0], acc_rect[2], acc_rect[1], acc_rect[3]).distance(fp) >= 8.0, (key, 'abihoone peahoonest < 8 m')
    assert box(*[VM_EXT[i] for i in (0, 2, 1, 3)]).intersection(COR['3']).area < 0.01, 'juurdeehitus koridoris 3'
    assert chk['three_pct'] <= LIM['up_3fl'] + 1e-9, (key, chk['three_pct'])
    assert H['ridge'] <= hl - 0.1 and H['ridge'] <= LIM['et_h'], (key, H['ridge'], hl)
    assert acc_ridge <= LIM['acc_h'], (key, acc_ridge)
    assert chk['k1_foot'] <= LIM['up_foot_cap'] and chk['k1_pct'] <= LIM['up_foot_pct'], key
    if H['kind'] == 'korterelamu':
        assert chk['k1_per_unit'] >= LIM['up_flat_plot'] and H['stairs'] <= LIM['up_stair'], key
    if H['kind'] == 'ridaelamu':
        assert K1.area / H['n_units_max'] >= LIM['up_box_plot'], key
    assert chk['k3_per_box'] >= LIM['up_box_plot'] and chk['k4_per_box'] >= LIM['up_box_plot'], key
    assert chk['east_vm'] >= LIM['et_east_vm'], chk['east_vm']
    assert not chk['san_main'], key
    # ÜP 2.1.2: hoone krundipiirist vähemalt 4 m (8 m tuleohutuskuja)
    accp = box(acc_rect[0], acc_rect[2], acc_rect[1], acc_rect[3])
    vmp = unary_union([box(VM_MAIN[0], VM_MAIN[2], VM_MAIN[1], VM_MAIN[3]), box(VM_EXT[0], VM_EXT[2], VM_EXT[1], VM_EXT[3])])
    chk['edge'] = {'peahoone': K1.exterior.distance(fp), 'abihoone': K1.exterior.distance(accp), 'valitsejamaja': K2.exterior.distance(vmp),
                   'ridaelamu K3': K3.exterior.distance(E['h1']), 'ridaelamu K4': K4.exterior.distance(E['h2'])}
    for nm, dd in chk['edge'].items():
        assert dd >= 4.0, (key, nm, dd)
    assert K1.contains(fp) and K1.contains(accp) and K2.contains(vmp) and K3.contains(E['h1']) and K4.contains(E['h2']), key
    # ÜP 2.1.4: hoonestatud krundist >= 30 % haljastatud (kõvakatted ja hooned maha)
    hard = unary_union([g for kind, g in surfaces() if kind != 'water'])
    built = {'K1': unary_union([fp, accp]), 'K2': vmp, 'K3': E['h1'], 'K4': E['h2']}
    chk['green'] = {k: 1 - (P_.intersection(hard).area + built[k].area) / P_.area for k, P_ in PLOTS.items()}
    for k, g_ in chk['green'].items():
        assert g_ >= 0.30, (key, k, g_)
    assert VM_P.difference(K2).area < 0.5 and ACCESS.difference(geo.PL).area < 5.0, (VM_P.difference(K2).area, ACCESS.difference(geo.PL).area)
    tr = trees_for(fp, [box(acc_rect[0], acc_rect[2], acc_rect[1], acc_rect[3])])
    return dict(key=key, title=TITLE[key], H=H, vm=vm, shelter=sh, acc_rect=acc_rect, acc_ridge=acc_ridge, acc_fp=acc_fp,
                fp=fp, foot=foot, three=three, east=ev, units=units, chk=chk, mesh=M, trees=tr)


VARS = {k: build(k) for k in MAIN}

if __name__ == '__main__':
    print('krundid', {k: round(p.area, 1) for k, p in PLOTS.items()}, 'kokku', round(sum(p.area for p in PLOTS.values()), 1), 'kinnistu', round(geo.PL.area, 1))
    for k, v in VARS.items():
        c = v['chk']
        print(k, v['title'], 'jalajälg %.1f' % v['foot'], '3k %.1f%%' % (100 * c['three_pct']), 'hari %.2f' % c['ridge'], 'abihoone %.1f m² hari %.2f' % (v['acc_fp'], v['acc_ridge']),
              'K1 %.1f m² %.2f%%' % (c['k1_foot'], 100 * c['k1_pct']), 'c3 vahe %.1f' % c['c3_gap'], 'ühikud', c['units'], 'puid', len(v['trees']))
    print('VM', round(VARS['DP-1']['vm']['foot'], 1), 'hari', round(VARS['DP-1']['vm']['ridge'], 2))
