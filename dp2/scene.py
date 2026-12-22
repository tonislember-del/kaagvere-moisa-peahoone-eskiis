# -*- coding: utf-8 -*-
"""Blenderi stseenid ja renderdustööd DP lahendustele (kaagvere_render_v3.py)."""
import json, os, sys, math
from shapely.geometry import box, LineString, Polygon
from shapely.ops import split
import variants as V

HERE = os.path.dirname(os.path.abspath(__file__))
BL = '/home/user/kaagvere-moisa-peahoone-eskiis/blender'
PK = BL + '/pakett'
SB = '/tmp/claude-0/s/112818362011/scratchpad/blender'
GLB = '/home/user/kaagvere-moisa-peahoone-eskiis/ai/renderdus/'
OUTD = HERE + '/render'
JOBD = HERE + '/jobs'
os.makedirs(OUTD, exist_ok=True); os.makedirs(JOBD, exist_ok=True)
HDRI = {'day': (PK + '/assets/hdri/dreifaltigkeitsberg_8k.hdr', 0.600, 42.7), 'eve': (PK + '/assets/hdri/meadow_2_8k.hdr', 0.600, 26.9)}


def simple_parts(p):
    """Auguga polügoon -> augud lõikav joon läbi keskpunkti (n-nurk ei saa auku)."""
    if not p.interiors:
        return [p]
    out = [p]
    for hole in p.interiors:
        c = Polygon(hole).centroid
        new = []
        for q in out:
            ln = LineString([(c.x - 2000, c.y), (c.x + 2000, c.y)])
            r = split(q, ln)
            new.extend([g for g in r.geoms])
        out = new
    res = []
    for q in out:
        res.extend(simple_parts(q) if q.interiors else [q])
    return res


def ground():
    g = []
    for kind, p in V.surfaces():
        for q in simple_parts(p):
            q = q.simplify(0.05)
            pts = list(q.exterior.coords)[:-1]
            if q.exterior.is_ccw is False:
                pts = pts[::-1]
            g.append([kind, [[round(x, 3), round(y, 3)] for x, y in pts]])
    return g


def scene(key):
    v = V.VARS[key]
    mp = os.path.join(JOBD, key + '-meshes.json')
    json.dump(v['mesh'].json(), open(mp, 'w'))
    glbs = []
    for h, typ in ((V.E['h1'], v['east'][0]), (V.E['h2'], v['east'][1])):
        x0, y0, x1, y1 = h.bounds
        glbs.append({'path': GLB + 'ridaelamu-%s.glb' % typ, 'loc': [round(x0, 3), round(y0, 3), 0], 'rotz': 0})
    trees = [[round(x, 2), round(y, 2), round(hh, 1), int((i * 73) % 360)] for i, (k, x, y, r, hh) in enumerate(v['trees'])]
    nog = [list(v['fp'].bounds), [v['acc_rect'][0], v['acc_rect'][2], v['acc_rect'][1], v['acc_rect'][3]]]
    nog += [list(V.E['h1'].buffer(3).bounds), list(V.E['h2'].buffer(3).bounds), [V.VM_MAIN[0], V.VM_MAIN[2], V.VM_EXT[1], V.VM_EXT[3]]]
    return mp, glbs, trees, nog


VIEWS = {
    'A': dict(cam=[128, -222, 150], tgt=[92, -24, 0], fov=38, light='day', sun=210, grass={'off': True}),
    'S': dict(cam=[30.5, -44, 1.7], tgt=[30.5, 9, 5.5], fov=44, light='day', sun=200, grass={'R': 45, 'density': 1200}),
    'N': dict(cam=[36, 64, 1.7], tgt=[29, 9, 5.5], fov=42, light='eve', sun=285, grass={'R': 45, 'density': 1200}),
}


def job(key, view, pre=False):
    mp, glbs, trees, nog = scene(key)
    w = VIEWS[view]
    hd, u, el = HDRI[w['light']]
    name = '%s-%s' % (key, view)
    j = {'meshes': mp, 'glbs': glbs, 'ground': ground(), 'trees': trees, 'noGrass': nog,
         'cam': w['cam'], 'tgt': w['tgt'], 'fov': w['fov'], 'sun_bearing': w['sun'], 'north_y': 331.5,
         'hdri': hd, 'hdri_sun_u': u, 'hdri_sun_elev': el, 'hdri_strength': 0.85,
         'sun_strength': 3.2 if w['light'] == 'day' else 2.6, 'sun_color': [1.0, 0.96, 0.9] if w['light'] == 'day' else [1.0, 0.88, 0.74],
         'grass': w['grass'], 'backdrop': {'n': 26, 'r0': 150 if view == 'A' else 90, 'r1': 300 if view == 'A' else 180, 'seed': 7},
         'res': [640, 360] if pre else [1600, 900], 'samples': 16 if pre else 96, 'assets': PK + '/assets',
         'out': os.path.join(OUTD, name + ('-eel' if pre else '') + '.png')}
    p = os.path.join(JOBD, name + ('-eel' if pre else '') + '.json')
    json.dump(j, open(p, 'w'))
    return p


if __name__ == '__main__':
    pre = 'eel' in sys.argv
    keys = [a for a in sys.argv[1:] if a.startswith('DP-')] or list(V.VARS)
    views = [a for a in sys.argv[1:] if a in VIEWS] or list(VIEWS)
    for k in keys:
        for w in views:
            print(job(k, w, pre))
