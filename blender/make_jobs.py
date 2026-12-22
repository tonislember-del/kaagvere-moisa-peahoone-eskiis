# -*- coding: utf-8 -*-
"""Kaagvere renderdustööd: ridaelamud B ja E (vaated S, N), peahoone V1 ja V3 (vaated N, S, T).
Kaamerad on samad mis alusvaadetel (ai/rida.html ja ai/ai.html), teisendatud Blenderi koordinaatidesse.
Puud: Poly Haven tree_small_02 (CC0), kõrgus meetrites. Pargipuude kohad peahoone vaadetes on alusvaadetest (ai.html TREES).
Ilmakaared: kohaliku +Y ilmakaar 331,5° (hoonestusala telg, [KONTROLLIMATA] peahoone puhul)."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PRE = len(sys.argv) > 1 and sys.argv[1] == 'eel'          # eelvaade: väike ja kiire
SB = '/tmp/claude-0/s/112818362011/scratchpad/blender'
PK = os.path.join(HERE, 'pakett')
HDRI = {'day': (PK + '/assets/hdri/dreifaltigkeitsberg_8k.hdr', 0.600, 42.7), 'eve': (PK + '/assets/hdri/meadow_2_8k.hdr', 0.600, 26.9)}
OUT = os.path.join(HERE, 'out_eel' if PRE else 'out'); os.makedirs(OUT, exist_ok=True)
GLB = '/home/user/kaagvere-moisa-peahoone-eskiis/ai/renderdus/'

def rel_tree(cam, tgt, ang, dist, h, rot):
    """puu kaamera suhtes: nurk vaatesuunast (+ vasakule) kraadides, kaugus meetrites"""
    a = math.atan2(tgt[1] - cam[1], tgt[0] - cam[0]) + math.radians(ang)
    return [round(cam[0] + dist * math.cos(a), 2), round(cam[1] + dist * math.sin(a), 2), h, rot]

def job(name, glb, cam, tgt, fov, light, sun_bearing, planes, trees, extra=None):
    hd, u, el = HDRI[light]
    j = {'glb': GLB + glb, 'cam': cam, 'tgt': tgt, 'fov': fov, 'sun_bearing': sun_bearing, 'north_y': 331.5,
         'hdri': hd, 'hdri_sun_u': u, 'hdri_sun_elev': el, 'hdri_strength': 0.85, 'sun_strength': 3.2 if light == 'day' else 2.6,
         'sun_color': [1.0, 0.96, 0.9] if light == 'day' else [1.0, 0.88, 0.74],
         'planes': planes, 'trees': trees, 'grass': {'R': 55, 'density': 1500},
         'res': [640, 360] if PRE else [1600, 900], 'samples': 16 if PRE else 96,
         'assets': PK + '/assets', 'out': os.path.join(OUT, name + '.png')}
    if not PRE:
        j['blend'] = os.path.join(PK, 'blend', name + '.blend')
    j.update(extra or {})
    json.dump(j, open(os.path.join(HERE, 'jobs', name + ('-eel' if PRE else '') + '.json'), 'w'), indent=1)
    return name

names = []
# ---------- ridaelamud: x piki maja (0..L), esikülg y = 0, aiakülg +y (sügavus 10, terrassid kuni 13) ----------
for v in ('B', 'E'):
    L, D = 31.2, 10.0
    rows_planes = [[-2, -11.65, L + 2, -3.15, 'gravel'], [0, -2.7, L, -0.5, 'walk']]
    cS, tS = [-9, -25, 1.7], [round(L * 0.47, 3), 4, 3.6]
    park = [[5, 24, 11, 60], [16, 31, 12.5, 200], [27, 23, 10.5, 300], [41, 28, 12, 100], [-9, 19, 10, 10]]
    parking = [[-7.4, -17.2, 7.5, 20], [L + 5, -12.5, 6.5, 140]]          # parkla puud (ET p 5.4.8: 1 puu 10 koha kohta)
    names.append(job('ridaelamu-%s-S' % v, 'ridaelamu-%s.glb' % v, cS, tS, 36, 'day', 200, rows_planes, parking + park))
    cN, tN = [L + 9, D + 26, 1.7], [L * 0.5, D - 2, 3.4]
    fg = [rel_tree(cN, tN, 27, 9.5, 12, 45), rel_tree(cN, tN, -25, 24, 10, 210)]
    back = parking + [[10, -30, 12, 80], [24, -27, 11, 250]] + [[-9, 19, 10, 10]]
    names.append(job('ridaelamu-%s-N' % v, 'ridaelamu-%s.glb' % v, cN, tN, 36, 'eve', 280, rows_planes, fg + back))

# ---------- peahoone: plaani x, y (y põhja ehk jõe poole), kõrgus z ----------
TREES = {'N': [[-14, 30, 1.25], [-6, 46, 1.4], [-22, 8, 1.2], [76, 22, 1.3], [88, 2, 1.2], [-18, -16, 1.1]],
         'S': [[-14, 30, 1.25], [-6, 46, 1.4], [70, 34, 1.3], [84, 18, 1.2], [62, 52, 1.35], [-22, 8, 1.2]],
         'T': [[-14, 30, 1.25], [-22, 8, 1.2], [-6, 46, 1.4], [70, 34, 1.3]]}
VIEWS = {'N': ([30, 74, 2.2], [27, 8, 5.0], 40), 'S': ([6, -44, 1.7], [26, 8, 5.0], 38), 'T': ([34, -20, 1.7], [18, 4, 6], 42)}
VV = {'V3': {'S': ([30, -42, 1.7], [15, 2, 5.0], 40), 'T': ([-19, -5, 1.7], [5, 9, 6], 42)}}
for v in ('V1', 'V3'):
    path = [[-30, -9, 90, -4, 'walk']] if v == 'V1' else [[-30, -21, 90, -16, 'walk']]
    for w in ('N', 'S', 'T'):
        cam, tgt, fov = VV.get(v, {}).get(w, VIEWS[w])
        tr = [[x, y, round(12 * s, 1), (k * 73) % 360] for k, (x, y, s) in enumerate(TREES[w])]
        names.append(job('peamaja-%s-%s' % (v, w), 'peamaja-%s.glb' % v, cam, tgt, fov,
                         'eve' if w == 'N' else 'day', 280 if w == 'N' else 200, path, tr))
print('\n'.join(names))
