# -*- coding: utf-8 -*-
"""Kaagvere DP: kõik kaardikihid ühes kohalikus raamis (m).
Raam = round13 peahoone raam: x piki hoonestusala (ida pool +), y risti (jõe pool +), 0,0 hoonestusala edelanurk.
Ahel: L-EST97 -> ET joonise 200 dpi px (pipes/ovl.w2d) -> 400 dpi px (p26hi) -> x = (px-1486)*0.0635, y = (2394-py)*0.0635."""
import json, pickle, sys
from shapely import wkt
from shapely.geometry import shape, Polygon, MultiPolygon, Point, LineString
from shapely.ops import unary_union, transform
SP = '/home/user/kaagvere-moisa-peahoone-eskiis/andmed/'
ETR = '/home/user/kaagvere-moisa-peahoone-eskiis/privaatne/andmed/etfit/p26hi-26.png'   # ET joonise pilt (kolmanda osapoole dokument, ainult privaatses kaustas)
sys.path.insert(0, SP + 'pipes')
from ovl import w2d, d2w

def w2l(x, y, z=None):
    u, v = w2d(x, y)
    return ((2 * u - 1486) * 0.0635, (2394 - 2 * v) * 0.0635)
def l2w(x, y):
    return d2w((1486 + x / 0.0635) / 2, (2394 - y / 0.0635) / 2)
def L(g):
    return transform(lambda x, y, z=None: w2l(x, y), g)

kma = pickle.load(open(SP + 'up/kit/all.pkl', 'rb'))
ext = pickle.load(open(SP + 'up/kit/extra.pkl', 'rb'))
PLw = shape(json.load(open(SP + 'up/ky.json'))['features'][0]['geometry'])
PL = L(PLw)
VV = [(wkt.loads(g), p) for _, g, p in kma.get('kmakitsendused:kma_avalik_veevarustus', [])]
TORUD = L(unary_union([g for g, p in VV if 'torustik' in (p.get('nahtus_id_vaartus') or '')]))
SAN = L(unary_union([wkt.loads(g) for _, g, p in ext.get('eelis:kr_puurk_sankaitseala', [])]))
PARK = L(unary_union([wkt.loads(g) for _, g, p in ext.get('eelis:kr_kaitseala', [])]))
ETP = {k: L(v) for k, v in pickle.load(open(SP + 'pipes/etplots.pkl', 'rb')).items()}
VMw = pickle.load(open(SP + 'pipes/vm_poly.pkl', 'rb'))
VM = L(VMw)
TREES_RAW = pickle.load(open(SP + 'pipes/trees2.pkl', 'rb'))

if __name__ == '__main__':
    print('plot area world', round(PLw.area, 1), 'local', round(PL.area, 1))
    print('VM local bounds', [round(c, 2) for c in VM.bounds], 'area', round(VM.area, 1))
    print('ETP keys', list(ETP), {k: round(v.area) for k, v in ETP.items()})
    print('TREES type', type(TREES_RAW), (list(TREES_RAW)[:3] if hasattr(TREES_RAW, '__iter__') else TREES_RAW))
    print('PL bounds', [round(c, 1) for c in PL.bounds])
    print('kma layers', list(kma)[:40]); print('ext layers', list(ext))
