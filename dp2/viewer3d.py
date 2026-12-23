# -*- coding: utf-8 -*-
"""Interaktiivse 3D-vaate andmed: DP-1...DP-4 mudel, krundid, teed, puud, vaatekoridorid ja idaosa ridaelamud.

Väljund: dp2/site3d/data/common.json (kõigile lahendustele ühine) ja dp2/site3d/data/DP-k.json (peahoone ja valitsejamaja).
Koordinaadid on kohalikus raamis (meetrid, z ülespoole), ümardatud sentimeetrini; leht teisendab need three.js-i.
Majandust siin ei ole."""
import contextlib, io, json, math, os, struct, sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import variants as V
    import scene as SC
    import geo

OUT = os.path.join(HERE, 'site3d', 'data')
GLB = os.path.join(ROOT, 'ai', 'renderdus')

# sRGB-värvid; samad toonid mis Blenderi renderdustel (blender/kaagvere_render_v3.py MATS), katus ja klaas veidi heledamad, et ekraanil eristuks
COL = {'plinth': 'a7a49e', 'larch': 'b98a55', 'roof': '474c52', 'lime': 'd9d2c4', 'vmwall': 'cdbf9f', 'glass': '33424d',
       'black': '2b2a28', 'steel': '8e9296', 'brick': '9a4a32', 'door': '6e4b2c', 'frame': '2a2d30', 'slab': '3b3c3e',
       'railglass': 'c9d6dc', 'deck': '8e6a4a', 'render': '3c4045', 'render_t': '4d5257'}
ALPHA = {'railglass': 0.35, 'glass': 0.9}


def cm(a):
    return [int(round(float(x) * 100)) for x in a]


def tri(faces):
    out = []
    for f in faces:
        for i in range(1, len(f) - 1):
            out += [f[0], f[i], f[i + 1]]
    return out


def mesh_groups(md):
    """Mesh.json() -> [{m, c, a, v (cm, x y z), i (kolmnurgad)}]"""
    g = []
    for mat, d in md.items():
        v = [c for p in d['v'] for c in cm(p)]
        g.append({'m': mat, 'c': COL.get(mat, '888888'), 'a': ALPHA.get(mat, 1.0), 'v': v, 'i': tri(d['f'])})
    return g


def ring(coords):
    return [c for p in coords for c in cm(p[:2])]


def poly(p):
    p = p.simplify(0.05)
    return {'o': ring(list(p.exterior.coords)[:-1]), 'h': [ring(list(r.coords)[:-1]) for r in p.interiors]}


def polys(g):
    return [poly(p) for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 0.01]


# ------------------------------------------------------------------ glb -> rühmad (ridaelamud B ja E)
# three.js r128 eksportija kirjutas baseColorFactor'isse sRGB väärtuse otse; värv -> materjaliklass nagu blender/kaagvere_render_v3.py
MAP = {'565b60': 'roof', '24272a': 'roof', '2f3b45': 'glass', '3c4a55': 'glass', '24282b': 'frame', '2a2c2e': 'frame',
       'a6a097': 'plinth', '6b4a2e': 'door', 'a98a64': 'deck', 'a77d4f': 'deck', 'c49c68': 'larch', 'b98a55': 'larch',
       '3b3f43': 'render', '4a4f54': 'render_t', '2a2a2a': 'slab', 'a9bfc9': 'railglass'}
WALLS = {'larch', 'black', 'brick', 'render', 'render_t', 'door'}


def classify_hex(hx):
    if hx in MAP:
        return MAP[hx]
    best = min(MAP, key=lambda k: sum((int(k[i:i + 2], 16) - int(hx[i:i + 2], 16)) ** 2 for i in (0, 2, 4)))
    d = sum((int(best[i:i + 2], 16) - int(hx[i:i + 2], 16)) ** 2 for i in (0, 2, 4)) ** 0.5
    return MAP[best] if d < 18 else None


def classify_tex(rgb):
    r, g, b = rgb
    if max(r, g, b) < 0.25:
        return 'black'
    hue = 60.0 * (g - b) / max(1e-6, max(r, g, b) - min(r, g, b))     # punane < 17° < oranž
    return 'brick' if hue < 17 else 'larch'


def glb_groups(path, x0, y0):
    b = open(path, 'rb').read()
    ln = struct.unpack('<I', b[12:16])[0]
    js = json.loads(b[20:20 + ln])
    bin_ = b[20 + ln + 8:]
    bvs, accs = js['bufferViews'], js['accessors']
    NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    DT = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}

    def acc(i):
        a = accs[i]; bv = bvs[a['bufferView']]
        n = NC[a['type']]; dt = np.dtype(DT[a['componentType']])
        off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = bv.get('byteStride', 0) or dt.itemsize * n
        raw = np.frombuffer(bin_, dtype=np.uint8, count=stride * (a['count'] - 1) + dt.itemsize * n, offset=off)
        out = np.empty((a['count'], n), dtype=dt)
        for k in range(a['count']):
            out[k] = np.frombuffer(raw[k * stride:k * stride + dt.itemsize * n].tobytes(), dtype=dt)
        return out

    def img_mean(ti):
        im = js['images'][js['textures'][ti]['source']]
        bv = bvs[im['bufferView']]
        data = bin_[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
        return np.asarray(Image.open(io.BytesIO(data)).convert('RGB')).reshape(-1, 3).mean(axis=0) / 255

    def mat_col(mi):
        """-> (klass, värv, läbipaistmatus)"""
        if mi is None:
            return None, '888888', 1.0
        m = js['materials'][mi]; pbr = m.get('pbrMetallicRoughness', {})
        f = pbr.get('baseColorFactor', [1, 1, 1, 1])
        if 'baseColorTexture' in pbr:
            k = classify_tex(img_mean(pbr['baseColorTexture']['index']))
        else:
            hx = '%02x%02x%02x' % tuple(int(round(c * 255)) for c in f[:3])
            k = classify_hex(hx)
            if k is None:
                return None, hx, f[3]
        return k, COL[k], ALPHA.get(k, f[3])

    def nmat(n):
        if 'matrix' in n:
            return np.array(n['matrix'], dtype=float).reshape(4, 4).T
        T = np.eye(4); T[:3, 3] = n.get('translation', [0, 0, 0])
        x, y, z, w = n.get('rotation', [0, 0, 0, 1])
        R = np.eye(4); R[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                                    [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                                    [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
        S = np.diag(list(n.get('scale', [1, 1, 1])) + [1])
        return T @ R @ S

    groups = {}
    stack = [(i, np.eye(4)) for i in js['scenes'][js.get('scene', 0)]['nodes']]
    while stack:
        ni, P = stack.pop()
        n = js['nodes'][ni]; W = P @ nmat(n)
        if 'mesh' in n:
            for pr in js['meshes'][n['mesh']]['primitives']:
                pos = acc(pr['attributes']['POSITION']).astype(float)
                pos = (W @ np.c_[pos, np.ones(len(pos))].T).T[:, :3]
                idx = acc(pr['indices']).ravel().tolist() if 'indices' in pr else list(range(len(pos)))
                kls, col, al = mat_col(pr.get('material'))
                if kls in WALLS:   # seinamaterjaliga kaldtahud on katuse tasapinnas (ristviilu prisma): kustutatakse nagu Blenderis
                    keep = []
                    for t in range(0, len(idx), 3):
                        a_, b_, c_ = pos[idx[t]], pos[idx[t + 1]], pos[idx[t + 2]]
                        nrm = np.cross(b_ - a_, c_ - a_); ln_ = np.linalg.norm(nrm)
                        if ln_ > 0 and 0.3 < abs(nrm[1] / ln_) < 0.95:      # glTF-is on y üles
                            continue
                        keep += idx[t:t + 3]
                    idx = keep
                g = groups.setdefault((kls or col, round(al, 2)), {'m': kls or 'glb', 'c': col, 'a': round(al, 2), 'v': [], 'i': []})
                base = len(g['v']) // 3
                # glTF (Y üles) -> kohalik raam: x = x0 + gx, y = y0 - gz, z = gy (nagu Blenderi import, blender/make_jobs)
                for gx, gy, gz in pos:
                    g['v'] += cm((x0 + gx, y0 - gz, gy))
                g['i'] += [base + k for k in idx]
        for c in n.get('children', []):
            stack.append((c, W))
    return list(groups.values())


def bounds(groups, zmin=None):
    v = np.array([c for g in groups for c in g['v']], dtype=float).reshape(-1, 3) / 100
    if zmin is not None:                       # maapinnal olevad aiaterrassid (kõrgus <= 0,12 m) jäävad jalajäljest välja
        v = v[v[:, 2] > zmin]
    return v.min(axis=0), v.max(axis=0)


# ------------------------------------------------------------------ kirjutamine
def write(name, obj):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
    return os.path.getsize(p)


LABEL_AT = {'K1': (-20.0, 60.0)}     # K1 sildi koht pargis, eemal vaatekoridoride siltidest (punkt on K1 sees, kontroll allpool)


def main():
    v1 = V.VARS['DP-1']
    east = []
    for h, typ in ((V.E['h1'], v1['east'][0]), (V.E['h2'], v1['east'][1])):
        x0, y0, x1, y1 = h.bounds
        g = glb_groups(os.path.join(GLB, 'ridaelamu-%s.glb' % typ), x0, y0)
        lo, hi = bounds(g, zmin=0.2)
        # kontroll: ridaelamu jalajälg ja hari klapivad mudeliga (V.E, V.EAST_RIDGE)
        assert abs(lo[0] - x0) < 0.6 and abs(hi[0] - x1) < 0.6 and abs(lo[1] - y0) < 0.6 and abs(hi[1] - y1) < 0.6, (typ, lo, hi, h.bounds)
        assert abs(hi[2] - V.EAST_RIDGE[typ]) < 0.05 and bounds(g)[0][2] > -0.05, (typ, lo[2], hi[2])
        east.append({'typ': typ, 'units': V.EAST_UNITS[typ], 'ridge': V.EAST_RIDGE[typ], 'g': g})
    COR = V.COR
    from shapely.geometry import Point
    assert V.K1.contains(Point(LABEL_AT['K1'])) and COR['1'].contains(Point(22, 60)) and COR['3'].contains(Point(60, 100))
    common = {
        'north_y_bearing': 331.5,
        'site': polys(geo.PL),
        'plots': [{'k': k, 'a': round(p.area), 'p': polys(p), 'c': cm(LABEL_AT.get(k) or p.representative_point().coords[0])} for k, p in V.PLOTS.items()],
        'ground': [{'k': kind, 'o': ring(pts), 'h': []} for kind, pts in SC.ground()],
        'zone': polys(V.ZONE),
        'cor': [{'k': k, 'p': polys(COR[k].intersection(geo.PL.buffer(40)))} for k in ('1', '2', '3')],
        'lights': [cm(p.coords[0]) for p in V.LIGHTS],
        'east': east,
        'labels': [
            {'t': 'Esiväljak', 'p': cm(V.RING_C)},
            {'t': 'Valitsejamaja', 'p': cm(((V.VM_MAIN[0] + V.VM_MAIN[1]) / 2, V.VM_MAIN[2] - 3))},
            {'t': 'Emajõe poole', 'p': cm((30.5, 132.0))},
            {'t': 'Vaatekoridor 1', 'p': cm((22.0, 60.0))},
            {'t': 'Vaatekoridor 2', 'p': cm((61.0, -45.0))},
            {'t': 'Vaatekoridor 3', 'p': cm((60.0, 100.0))},
            {'t': 'ET hoonestusala', 'p': cm((V.ZONE.bounds[0] + 4, V.ZONE.bounds[1] + 2))},
            {'t': 'Ridaelamu %s' % east[0]['typ'], 'p': cm(V.E['h1'].centroid.coords[0])},
            {'t': 'Ridaelamu %s' % east[1]['typ'], 'p': cm(V.E['h2'].centroid.coords[0])},
        ],
        'views': {k: {'cam': w['cam'], 'tgt': w['tgt'], 'fov': w['fov']} for k, w in SC.VIEWS.items()},
    }
    sizes = {'common.json': write('common.json', common)}
    index = []
    for k, v in V.VARS.items():
        H = v['H']
        groups = mesh_groups(v['mesh'].json())
        main_v = [(p[2], p[0], p[1]) for mat, d in v['mesh'].json().items() if mat != 'vmwall' for p in d['v'] if p[0] < 66]
        rz, rx, ry = max(main_v)
        hl = V.LIM['up_kh'] if H['kind'] == 'korterelamu' else V.LIM['up_rh']
        assert abs(rz - H['ridge']) < 0.01, (k, rz, H['ridge'])
        info = {'key': k, 'title': V.TITLE[k], 'kind': H['kind'], 'foot': round(v['foot'], 1), 'acc_foot': round(v['acc_fp'], 1),
                'ridge': round(H['ridge'], 2), 'limit': hl, 'three_pct': round(v['chk']['three_pct'] * 100, 1),
                'n_units': H['n_units'], 'n_units_max': H['n_units_max'], 'units': v['units'],
                'east_units': V.EAST_UNITS[v['east'][0]] + V.EAST_UNITS[v['east'][1]], 'vm_units': V.VM_UNITS[k],
                'ridge_at': cm((rx, ry, rz))}
        data = {'info': info, 'g': groups,
                'trees': [[t[0]] + cm(t[1:3]) + [round(float(t[3]), 2), round(float(t[4]), 2)] for t in v['trees']]}
        sizes[k + '.json'] = write(k + '.json', data)
        index.append(info)
    sizes['index.json'] = write('index.json', index)
    print('ok', {n: '%.0f kB' % (s / 1024) for n, s in sizes.items()})


if __name__ == '__main__':
    main()
