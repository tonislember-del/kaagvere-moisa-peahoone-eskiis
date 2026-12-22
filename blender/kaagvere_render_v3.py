# -*- coding: utf-8 -*-
"""Kaagvere: fotoreaalne renderdus Blenderis (Cycles) 3D-mudelist (.glb).

Käivitus:  blender -b --factory-startup -P kaagvere_render.py -- --job JOB.json
JOB.json:  {"glb": ..., "out": ..., "blend": ... (valikuline), "cam": [x,y,z], "tgt": [x,y,z], "fov": kraadi (vertikaalne),
            "sun_bearing": päikese ilmakaar kraadides päripäeva põhjast, "north_y": kohaliku +Y ilmakaar,
            "hdri": rada, "hdri_sun_u": päikese u-koordinaat HDRI-s, "res": [w,h], "samples": n,
            "planes": [[x0,y0,x1,y1,"gravel"|"walk"], ...], "exposure": 0.0}
Koordinaadid on Blenderi omad (z üles). Ridaelamu: x piki maja, esikülg y = 0, aiakülg +y. Peahoone: plaani x, y.
Materjalid tehakse maailmakoordinaatidest (UV-d pole vaja): laudis, valtsplekk, vana tellis, krohv, klaas, betoon, kruus.
Värvide järgi tuvastatud materjaliklassid vt MAP; tundmatu värv jääb alles ja kirjutatakse logisse.
"""
import bpy, sys, json, math, os
from mathutils import Vector

job = json.load(open(sys.argv[sys.argv.index('--') + 1:][1], encoding='utf-8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- renderdus ----------
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = job.get('samples', 192)
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y = job.get('res', [1600, 900])
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
for look in ('AgX - Medium High Contrast', 'Medium High Contrast', 'AgX - Base Contrast'):
    try:
        sc.view_settings.look = look
        break
    except TypeError:
        pass
sc.view_settings.exposure = job.get('exposure', 0.0)

# ---------- maailm: HDRI ----------
def srgb2lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def lin2srgb(c):
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055

def hexc(h, a=1.0):
    return (srgb2lin(int(h[0:2], 16) / 255), srgb2lin(int(h[2:4], 16) / 255), srgb2lin(int(h[4:6], 16) / 255), a)

w = bpy.data.worlds.new('Taevas'); sc.world = w; w.use_nodes = True
wn, wl = w.node_tree.nodes, w.node_tree.links
for nd in list(wn):
    wn.remove(nd)
tc = wn.new('ShaderNodeTexCoord'); mp = wn.new('ShaderNodeMapping'); env = wn.new('ShaderNodeTexEnvironment')
bg = wn.new('ShaderNodeBackground'); out = wn.new('ShaderNodeOutputWorld')
env.image = bpy.data.images.load(job['hdri'])
# päike: HDRI-s on päikese suund (ilma pöördeta) phi0 (vastupäeva +X-st); soovitud suund kohalikus raamis phi_t
a = 2 * math.pi * (job['hdri_sun_u'] - 0.5)
phi0 = math.degrees(math.atan2(math.sin(a), -math.cos(a)))
phi_t = 90.0 - (job['sun_bearing'] - job.get('north_y', 0.0))
mp.inputs['Rotation'].default_value[2] = math.radians(phi0 - phi_t)
bg.inputs['Strength'].default_value = job.get('hdri_strength', 1.0)
if job.get('sun_strength', 0) > 0:                  # päikeselamp samas suunas kui HDRI päike: selgemad varjud
    el = math.radians(job.get('hdri_sun_elev', 40.0)); az = math.radians(phi_t)
    d_ = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))   # suund päikese poole
    ld = bpy.data.lights.new('Päike', 'SUN'); ld.energy = job['sun_strength']; ld.angle = math.radians(0.6)
    ld.color = job.get('sun_color', (1.0, 0.96, 0.9))
    lo = bpy.data.objects.new('Päike', ld); sc.collection.objects.link(lo)
    lo.rotation_euler = (-d_).to_track_quat('-Z', 'Y').to_euler()
wl.new(tc.outputs['Generated'], mp.inputs['Vector']); wl.new(mp.outputs['Vector'], env.inputs['Vector'])
wl.new(env.outputs['Color'], bg.inputs['Color']); wl.new(bg.outputs['Background'], out.inputs['Surface'])

# ---------- materjalid ----------
def tree_of(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(b.outputs['BSDF'], o.inputs['Surface'])
    return m, nt, b

def math_n(nt, op, a, b=None, val=None):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    L = nt.links
    (L.new(a, n.inputs[0]) if not isinstance(a, (int, float)) else n.inputs[0].__setattr__('default_value', a))
    if b is not None:
        (L.new(b, n.inputs[1]) if not isinstance(b, (int, float)) else n.inputs[1].__setattr__('default_value', b))
    return n.outputs[0]

def coords(nt, horizontal=False):
    """u: koordinaat risti laudade või plekisaumadega (püstpindadel x või y, normaali järgi), z: kõrgus."""
    g = nt.nodes.new('ShaderNodeNewGeometry')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); sn = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(g.outputs['Position'], sp.inputs[0]); nt.links.new(g.outputs['Normal'], sn.inputs[0])
    if horizontal:
        return sp.outputs['X'], sp.outputs['Y']
    ax, ay = math_n(nt, 'ABSOLUTE', sn.outputs['X']), math_n(nt, 'ABSOLUTE', sn.outputs['Y'])
    num = math_n(nt, 'ADD', math_n(nt, 'MULTIPLY', sp.outputs['X'], ay), math_n(nt, 'MULTIPLY', sp.outputs['Y'], ax))
    den = math_n(nt, 'ADD', math_n(nt, 'ADD', ax, ay), 1e-4)
    return math_n(nt, 'DIVIDE', num, den), sp.outputs['Z']

def stripes(nt, u, width, gap):
    """laua number ja vuuk (0 vuugis, 1 laual)"""
    q = math_n(nt, 'DIVIDE', u, width)
    idx = math_n(nt, 'FLOOR', q)
    fr = math_n(nt, 'FRACT', q)
    lo = math_n(nt, 'GREATER_THAN', fr, gap / width)
    return idx, lo

def boards(name, c1, c2, width=0.145, gap=0.006, rough=0.75, grain=0.25, horizontal=False):
    m, nt, b = tree_of(name); L = nt.links
    u, v = coords(nt, horizontal)
    idx, board = stripes(nt, u, width, gap)
    wn_ = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn_.noise_dimensions = '1D'; L.new(idx, wn_.inputs['W'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = hexc(c1); ramp.color_ramp.elements[1].color = hexc(c2)
    L.new(wn_.outputs['Value'], ramp.inputs['Fac'])
    cv = nt.nodes.new('ShaderNodeCombineXYZ')
    L.new(math_n(nt, 'MULTIPLY', u, 55.0), cv.inputs['X']); L.new(math_n(nt, 'MULTIPLY', v, 1.6), cv.inputs['Y']); L.new(math_n(nt, 'MULTIPLY', idx, 3.1), cv.inputs['Z'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 6
    L.new(cv.outputs[0], nz.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = grain
    L.new(ramp.outputs['Color'], mix.inputs[6]); L.new(nz.outputs['Color'], mix.inputs[7])
    dark = nt.nodes.new('ShaderNodeMix'); dark.data_type = 'RGBA'
    dark.inputs[6].default_value = (0.01, 0.009, 0.008, 1); L.new(mix.outputs[2], dark.inputs[7]); L.new(board, dark.inputs['Factor'])
    L.new(dark.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.5; bump.inputs['Distance'].default_value = 0.004
    L.new(board, bump.inputs['Height']); L.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

def seam_metal(name, col, spacing=0.52):
    m, nt, b = tree_of(name); L = nt.links
    u, v = coords(nt)
    idx, flat = stripes(nt, math_n(nt, 'ADD', u, spacing / 2), spacing, 0.022)
    b.inputs['Base Color'].default_value = hexc(col)
    b.inputs['Metallic'].default_value = 0.0; b.inputs['Roughness'].default_value = 0.72; b.inputs['Specular IOR Level'].default_value = 0.22   # värvitud (polüester) plekk: dielektrik
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.8; bump.inputs['Distance'].default_value = 0.02
    bump.invert = True
    L.new(flat, bump.inputs['Height']); L.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

def brick(name):
    m, nt, b = tree_of(name); L = nt.links
    u, v = coords(nt)
    cv = nt.nodes.new('ShaderNodeCombineXYZ'); L.new(u, cv.inputs['X']); L.new(v, cv.inputs['Y'])
    bt = nt.nodes.new('ShaderNodeTexBrick')
    bt.inputs['Scale'].default_value = 1.0; bt.inputs['Mortar Size'].default_value = 0.011; bt.inputs['Mortar Smooth'].default_value = 0.2
    bt.inputs['Brick Width'].default_value = 0.25; bt.inputs['Row Height'].default_value = 0.075; bt.inputs['Bias'].default_value = 0.0
    bt.inputs['Color1'].default_value = hexc('8a3a2a'); bt.inputs['Color2'].default_value = hexc('a65b44'); bt.inputs['Mortar'].default_value = hexc('c8beb0')
    L.new(cv.outputs[0], bt.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0; L.new(cv.outputs[0], nz.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 0.35
    L.new(bt.outputs['Color'], mix.inputs[6]); L.new(nz.outputs['Color'], mix.inputs[7]); L.new(mix.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; bump.inputs['Distance'].default_value = 0.006
    L.new(bt.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

def plain(name, col, rough=0.8, metal=0.0, noise=0.0, scale=40.0, transmission=0.0, ior=1.5, alpha=1.0):
    m, nt, b = tree_of(name); L = nt.links
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['IOR'].default_value = ior
    if transmission:
        b.inputs['Transmission Weight'].default_value = transmission
    if noise:
        g = nt.nodes.new('ShaderNodeNewGeometry'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale
        nz.inputs['Detail'].default_value = 8; L.new(g.outputs['Position'], nz.inputs['Vector'])
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = noise; bump.inputs['Distance'].default_value = 0.003
        L.new(nz.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], b.inputs['Normal'])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 0.18
        mix.inputs[6].default_value = hexc(col); L.new(nz.outputs['Color'], mix.inputs[7]); L.new(mix.outputs[2], b.inputs['Base Color'])
    return m

ASSETS = job.get('assets', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets'))

def gravel(name, tint='ffffff', size=2.0, light=0.0, tex='gravel_floor_02'):
    """Kruus: Poly Haven tekstuur (CC0; parkla floor_pebbles_01, kõnnitee gravel_floor_02) maailmakoordinaatides, külg size meetrit."""
    m, nt, b = tree_of(name); L = nt.links
    d = os.path.join(ASSETS, tex)
    g = nt.nodes.new('ShaderNodeNewGeometry')
    mp_ = nt.nodes.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value = (1 / size, 1 / size, 1)
    L.new(g.outputs['Position'], mp_.inputs['Vector'])
    def img(fn, color=True):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(d, fn), check_existing=True)
        if not color:
            t.image.colorspace_settings.name = 'Non-Color'
        L.new(mp_.outputs['Vector'], t.inputs['Vector']); return t
    dif, rou, nor, ao = img(tex + '_diff_2k.jpg'), img(tex + '_rough_2k.jpg', False), img(tex + '_nor_gl_2k.jpg', False), img(tex + '_ao_2k.jpg', False)
    tm = nt.nodes.new('ShaderNodeMix'); tm.data_type = 'RGBA'; tm.blend_type = 'MULTIPLY'; tm.inputs['Factor'].default_value = 1.0
    L.new(dif.outputs['Color'], tm.inputs[6]); tm.inputs[7].default_value = hexc(tint)
    am = nt.nodes.new('ShaderNodeMix'); am.data_type = 'RGBA'; am.blend_type = 'MULTIPLY'; am.inputs['Factor'].default_value = 0.6
    L.new(tm.outputs[2], am.inputs[6]); L.new(ao.outputs['Color'], am.inputs[7])
    lm = nt.nodes.new('ShaderNodeMix'); lm.data_type = 'RGBA'; lm.blend_type = 'SCREEN'; lm.inputs['Factor'].default_value = light
    L.new(am.outputs[2], lm.inputs[6]); lm.inputs[7].default_value = (1, 1, 1, 1)
    mac = nt.nodes.new('ShaderNodeTexNoise'); mac.inputs['Scale'].default_value = 0.35; mac.inputs['Detail'].default_value = 5
    L.new(g.outputs['Position'], mac.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeValToRGB'); mr.color_ramp.elements[0].color = (0.62, 0.6, 0.57, 1); mr.color_ramp.elements[1].color = (1, 1, 1, 1)
    mr.color_ramp.elements[0].position = 0.42; mr.color_ramp.elements[1].position = 0.6
    L.new(mac.outputs['Fac'], mr.inputs['Fac'])
    vm = nt.nodes.new('ShaderNodeMix'); vm.data_type = 'RGBA'; vm.blend_type = 'MULTIPLY'; vm.inputs['Factor'].default_value = 1.0
    L.new(lm.outputs[2], vm.inputs[6]); L.new(mr.outputs['Color'], vm.inputs[7])
    L.new(vm.outputs[2], b.inputs['Base Color'])
    rmr = nt.nodes.new('ShaderNodeMapRange'); rmr.inputs['To Min'].default_value = 0.86; rmr.inputs['To Max'].default_value = 1.0
    L.new(rou.outputs['Color'], rmr.inputs['Value']); L.new(rmr.outputs['Result'], b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value = 0.3
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 2.0
    L.new(nor.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m

MATS = {
    'larch': boards('Lehiselaudis', '9e6f42', 'c2955f'),
    'black': boards('Must peitsitud laudis', '1c1c1b', '2e2c29', width=0.12, rough=0.62, grain=0.15),
    'door': boards('Lehis tume (panipaiga uks)', '6e4b2c', '8c6440', width=0.12),
    'deck': boards('Terrassilaud', '6f5038', '8e6a4a', width=0.12, gap=0.007, horizontal=True),
    'roof': seam_metal('Valtsplekk grafiit', '3a3e42'),
    'brick': brick('Vana punane tellis'),
    'glass': plain('Klaas', '0a0f13', rough=0.0, ior=1.52),
    'frame': plain('Aknaraam grafiit', '2a2d30', rough=0.45, metal=0.2),
    'plinth': plain('Betoonsokkel', 'a7a49e', rough=0.9, noise=0.15, scale=60),
    'render': plain('Mineraalkrohv grafiit', '3c4045', rough=0.9, noise=0.08, scale=220),
    'render_t': plain('Mineraalkrohv torn', '4d5257', rough=0.9, noise=0.08, scale=220),
    'slab': plain('Rõdu plaat', '3b3c3e', rough=0.7),
    'steel': plain('Teras hall', '8e9296', rough=0.35, metal=0.8),
    'railglass': plain('Klaaspiire', 'c9d6dc', rough=0.03, transmission=1.0, ior=1.5),
}
# kolme.js mudeli värvid (sRGB hex) -> materjaliklass; tekstuuriga materjalid tuvastatakse pildi keskmise värvi järgi
MAP = {'565b60': 'roof', '24272a': 'roof', '2f3b45': 'glass', '3c4a55': 'glass', '24282b': 'frame', '2a2c2e': 'frame',
       'a6a097': 'plinth', '6b4a2e': 'door', 'a98a64': 'deck', 'a77d4f': 'deck', 'c49c68': 'larch', 'b98a55': 'larch',
       '3b3f43': 'render', '4a4f54': 'render_t', '2a2a2a': 'slab', 'a9bfc9': 'railglass'}

def classify(mat):
    if not mat or not mat.use_nodes:
        return None
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is None:
        return None
    bc = bsdf.inputs['Base Color']
    if bc.is_linked:                                   # tekstuur: keskmine värv
        node = bc.links[0].from_node
        while node and node.type != 'TEX_IMAGE' and node.inputs and any(i.is_linked for i in node.inputs):
            node = next(i.links[0].from_node for i in node.inputs if i.is_linked)
        img = getattr(node, 'image', None)
        if img is None:
            return None
        px = list(img.pixels[:]); n = len(px) // 4
        r, g, b = (sum(px[i::4]) / n for i in range(3))
        if max(r, g, b) < 0.25:
            return 'black'
        hue = 60.0 * (g - b) / max(1e-6, max(r, g, b) - min(r, g, b))   # punane < 17° < oranž
        return 'brick' if hue < 17 else 'larch'
    c = bc.default_value
    hx = '%02x%02x%02x' % tuple(int(round(c[i] * 255)) for i in range(3))   # three.js r128 eksportija kirjutab sRGB väärtuse otse
    if hx in MAP:
        return MAP[hx]
    best = min(MAP, key=lambda k: sum((int(k[i:i + 2], 16) - int(hx[i:i + 2], 16)) ** 2 for i in (0, 2, 4)))
    d = sum((int(best[i:i + 2], 16) - int(hx[i:i + 2], 16)) ** 2 for i in (0, 2, 4)) ** 0.5
    if d < 18:
        return MAP[best]
    print('TUNDMATU VÄRV', mat.name, hx)
    return None

# ---------- mudel ----------
def import_glb(path, loc=(0, 0, 0), rotz=0.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    emp = bpy.data.objects.new('GLB ' + os.path.basename(path), None); sc.collection.objects.link(emp)
    for o in new:
        if o.parent is None:
            o.parent = emp
    emp.location = loc; emp.rotation_euler = (0, 0, math.radians(rotz))
if job.get('glb'):
    bpy.ops.import_scene.gltf(filepath=job['glb'])
for g_ in job.get('glbs', []):
    import_glb(g_['path'], tuple(g_.get('loc', (0, 0, 0))), g_.get('rotz', 0.0))
stats = {}
for ob in [o for o in sc.objects if o.type == 'MESH']:
    for slot in ob.material_slots:
        k = classify(slot.material)
        stats[k] = stats.get(k, 0) + 1
        if k:
            slot.material = MATS[k]
MATS['glass'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 1.0   # kaetud klaaspakett: peegeldab rohkem kui puhas klaas
print('MATERJALID', json.dumps(stats))
# seina materjalidega kaldpinnad (nt ristpööningu prisma küljed) langevad katuse tasapinda ja annaksid katusele seinatekstuuri:
# sein ei ole kunagi kaldu, seega need tahud kustutatakse
import bmesh
WALLS = {'larch', 'black', 'brick', 'render', 'render_t', 'door'}
cut = 0
for ob in [o for o in sc.objects if o.type == 'MESH']:
    wall_idx = {i for i, sl in enumerate(ob.material_slots) if sl.material and sl.material.name in {MATS[k].name for k in WALLS}}
    if not wall_idx:
        continue
    bm = bmesh.new(); bm.from_mesh(ob.data); R3 = ob.matrix_world.to_3x3()
    kill = [f for f in bm.faces if f.material_index in wall_idx and 0.3 < abs((R3 @ f.normal).normalized().z) < 0.95]
    if kill:
        cut += len(kill); bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(ob.data)
    bm.free()
print('KALDSEINU EEMALDATUD', cut)

MATS['lime'] = plain('Lubikrohv hele', 'd9d2c4', rough=0.92, noise=0.07, scale=160)
MATS['vmwall'] = plain('Lubikrohv valitsejamaja', 'cdbf9f', rough=0.93, noise=0.09, scale=140)
MATS['asphalt'] = plain('Asfalt', '3b3b3a', rough=0.82, noise=0.25, scale=6)
MATS['water'] = plain('Tiigivesi', '1d2b2c', rough=0.04, ior=1.33)
MATS['glassbox'] = MATS['glass']
if job.get('meshes'):
    D = json.load(open(job['meshes'], encoding='utf-8'))
    for mat, g_ in D.items():
        me = bpy.data.meshes.new('M ' + mat); me.from_pydata([tuple(v) for v in g_['v']], [], g_['f']); me.validate(); me.update()
        ob = bpy.data.objects.new('Hoone ' + mat, me); sc.collection.objects.link(ob)
        ob.data.materials.append(MATS.get(mat, MATS['render']))

# ---------- maapind: niidetud muru kuni horisondini (HDRI-st jääb nähtavaks taevas ja kauge puudesein) ----------
def lawn(name):
    m, nt, b = tree_of(name); L = nt.links
    g = nt.nodes.new('ShaderNodeNewGeometry')
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.08; n1.inputs['Detail'].default_value = 4
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 2.5; n2.inputs['Detail'].default_value = 8
    n3 = nt.nodes.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 420.0; n3.inputs['Detail'].default_value = 2
    for n_ in (n1, n2, n3):
        L.new(g.outputs['Position'], n_.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = hexc('33491a'); ramp.color_ramp.elements[1].color = hexc('556e28')
    add = math_n(nt, 'ADD', math_n(nt, 'MULTIPLY', n1.outputs['Fac'], 0.55), math_n(nt, 'MULTIPLY', n2.outputs['Fac'], 0.45))
    L.new(add, ramp.inputs['Fac'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 0.35
    L.new(ramp.outputs['Color'], mix.inputs[6]); L.new(n3.outputs['Color'], mix.inputs[7]); L.new(mix.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 1.0; b.inputs['Specular IOR Level'].default_value = 0.04   # muru ei peegelda: muidu kauge muru helendab
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; bump.inputs['Distance'].default_value = 0.01
    L.new(n3.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, 0))
ground = bpy.context.active_object; ground.name = 'Muru'
ground.data.materials.append(lawn('Muru'))
for kind, pts in job.get('ground', []):
    me = bpy.data.meshes.new('G ' + kind); me.from_pydata([(x, y, 0.008 if kind != 'water' else 0.004) for x, y in pts], [], [list(range(len(pts)))]); me.update()
    ob = bpy.data.objects.new(('Kruus ' if kind in ('gravel', 'asphalt', 'water') else 'Kõnnitee ') + kind, me); sc.collection.objects.link(ob)
    if kind == 'gravel':
        ob.data.materials.append(gravel('Kruus (purustatud kivi)', 'd8d2c8', 3.0, tex='floor_pebbles_01'))
    elif kind == 'walk':
        ob.data.materials.append(gravel('Kõnnitee graniitsõelmed', 'b4ab9c', 1.6, light=0.05))
    else:
        ob.data.materials.append(MATS[kind])
for x0, y0, x1, y1, kind in job.get('planes', []):
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, 0.006))
    p = bpy.context.active_object; p.scale = (x1 - x0, y1 - y0, 1); p.name = 'Kruus' if kind == 'gravel' else 'Kõnnitee'
    p.data.materials.append(gravel('Kruus (purustatud kivi)', 'd8d2c8', 3.0, tex='floor_pebbles_01') if kind == 'gravel' else gravel('Kõnnitee graniitsõelmed', 'b4ab9c', 1.6, light=0.05))

# ---------- muru 3D-kõrred kaamera ees (geomeetriasõlmed), puud (Poly Haven tree_small_02, CC0) ----------
import bmesh, random
model_boxes = []                                    # maad puudutavate mudeliosade põhiplaanid, et muru neist läbi ei kasvaks
for ob in [o for o in sc.objects if o.type == 'MESH' and o.name not in ('Muru',)]:
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    if min(v.z for v in bb) < 0.35 and ob.name not in ('Kruus', 'Kõnnitee') and not ob.name.startswith(('Kruus', 'Kõnnitee', 'Hoone')):
        model_boxes.append((min(v.x for v in bb) - 0.05, min(v.y for v in bb) - 0.05, max(v.x for v in bb) + 0.05, max(v.y for v in bb) + 0.05))
for x0, y0, x1, y1, kind in job.get('planes', []):
    model_boxes.append((x0, y0, x1, y1))
for r_ in job.get('noGrass', []):
    model_boxes.append(tuple(r_))

def grass(job):
    G = job.get('grass', {})
    if G.get('off'):
        return
    R, cell, dens = G.get('R', 55.0), 0.5, G.get('density', 1500.0)
    cx, cy = job['cam'][0], job['cam'][1]
    fx, fy = job['tgt'][0] - cx, job['tgt'][1] - cy; fl = math.hypot(fx, fy); fx, fy = fx / fl, fy / fl
    asp = job.get('res', [1600, 900])[0] / job.get('res', [1600, 900])[1]
    half = math.atan(math.tan(math.radians(job['fov'] / 2)) * asp) + math.radians(8)
    bm = bmesh.new(); lay = bm.verts.layers.float.new('dens')
    vmap = {}
    def V(i, j):
        k = (i, j)
        if k not in vmap:
            x, y = cx + i * cell, cy + j * cell; v = bm.verts.new((x, y, 0.0))
            d = math.hypot(x - cx, y - cy); v[lay] = max(0.0, min(1.0, (R - d) / (0.45 * R))); vmap[k] = v
        return vmap[k]
    n = int(R / cell) + 1
    for i in range(-n, n):
        for j in range(-n, n):
            x, y = cx + (i + 0.5) * cell, cy + (j + 0.5) * cell
            dx, dy = x - cx, y - cy; d = math.hypot(dx, dy)
            if d > R or d < 0.8 or abs(math.atan2(fx * dy - fy * dx, fx * dx + fy * dy)) > half:
                continue
            if any(a <= x <= c and b_ <= y <= e for a, b_, c, e in model_boxes):
                continue
            bm.faces.new((V(i, j), V(i + 1, j), V(i + 1, j + 1), V(i, j + 1)))
    me = bpy.data.meshes.new('Murulapp'); bm.to_mesh(me); bm.free()
    patch = bpy.data.objects.new('Muru kõrred', me); sc.collection.objects.link(patch)
    # üks kõrs: kitsas, tipu poole ahenev ja kõverduv riba, kõrgus 1 (mõõtkava tuleb instantsilt)
    bm = bmesh.new(); vs = []
    for k, (h, w, off) in enumerate([(0, 1.0, 0), (0.35, 0.85, 0.04), (0.7, 0.55, 0.13), (1.0, 0.0, 0.28)]):
        vs.append((bm.verts.new((-w / 2, off, h)), bm.verts.new((w / 2, off, h))) if w else (bm.verts.new((0, off, h)),))
    for a, b_ in zip(vs[:-1], vs[1:]):
        bm.faces.new(a + tuple(reversed(b_)) if len(b_) == 2 else a + b_)
    bme = bpy.data.meshes.new('Kõrs'); bm.to_mesh(bme); bm.free()
    blade = bpy.data.objects.new('Kõrs', bme); sc.collection.objects.link(blade)
    from mathutils import Matrix
    bme.transform(Matrix.Diagonal((0.0045, 1.0, 1.0, 1.0)))          # kõrre laius 4,5 mm mõõtkavas 1 (kõrgus 1)
    blade.location = (0, 0, -50)   # objekt maa all; instantsid võtavad kuju objekti enda ruumis (peitmine katkestaks instantsid)
    # kõrre materjal: roheline, juhuslik toon instantsi kaupa, kerge läbikumav
    m, nt, b = tree_of('Muru kõrs'); L = nt.links
    oi = nt.nodes.new('ShaderNodeObjectInfo'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = hexc('3d5a1e'); ramp.color_ramp.elements[1].color = hexc('7f9a3e')
    e = ramp.color_ramp.elements.new(0.85); e.color = hexc('9a9a52')
    L.new(oi.outputs['Random'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.55; b.inputs['Specular IOR Level'].default_value = 0.35
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); L.new(ramp.outputs['Color'], tr.inputs['Color'])
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.3
    o_ = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL')
    L.new(b.outputs['BSDF'], mx.inputs[1]); L.new(tr.outputs['BSDF'], mx.inputs[2]); L.new(mx.outputs['Shader'], o_.inputs['Surface'])
    bme.materials.append(m)
    # geomeetriasõlmed
    ng = bpy.data.node_groups.new('Muru kõrred', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    dist = N.new('GeometryNodeDistributePointsOnFaces'); dist.distribute_method = 'RANDOM'
    na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'dens'
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = dens
    L.new(na.outputs['Attribute'], mul.inputs[0]); L.new(mul.outputs[0], dist.inputs['Density'])
    L.new(gi.outputs[0], dist.inputs['Mesh'])
    inst = N.new('GeometryNodeInstanceOnPoints'); L.new(dist.outputs['Points'], inst.inputs['Points'])
    obi = N.new('GeometryNodeObjectInfo'); obi.inputs['Object'].default_value = blade; obi.transform_space = 'ORIGINAL'
    L.new(obi.outputs['Geometry'], inst.inputs['Instance'])
    rr = N.new('FunctionNodeRandomValue'); rr.data_type = 'FLOAT_VECTOR'
    rr.inputs['Min'].default_value = (-0.30, -0.30, 0.0); rr.inputs['Max'].default_value = (0.30, 0.30, 6.283)
    L.new(rr.outputs['Value'], inst.inputs['Rotation'])
    rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'
    rs.inputs['Min'].default_value = G.get('hmin', 0.045); rs.inputs['Max'].default_value = G.get('hmax', 0.095)
    cs = N.new('ShaderNodeCombineXYZ')
    w_ = N.new('FunctionNodeRandomValue'); w_.data_type = 'FLOAT'; w_.inputs['Min'].default_value = 0.7; w_.inputs['Max'].default_value = 1.5
    L.new(w_.outputs['Value'], cs.inputs['X']); cs.inputs['Y'].default_value = 1.0
    hm = N.new('ShaderNodeMath'); hm.operation = 'MULTIPLY'; L.new(rs.outputs['Value'], hm.inputs[0]); hm.inputs[1].default_value = 1.0
    L.new(hm.outputs[0], cs.inputs['Z'])
    # laius ka kõrgusega võrdeline: x = w * h / 0.07
    xm = N.new('ShaderNodeMath'); xm.operation = 'MULTIPLY'; L.new(w_.outputs['Value'], xm.inputs[0]); L.new(rs.outputs['Value'], xm.inputs[1])
    xm2 = N.new('ShaderNodeMath'); xm2.operation = 'DIVIDE'; L.new(xm.outputs[0], xm2.inputs[0]); xm2.inputs[1].default_value = 0.07
    L.new(xm2.outputs[0], cs.inputs['X'])
    ym = N.new('ShaderNodeMath'); ym.operation = 'MULTIPLY'; L.new(rs.outputs['Value'], ym.inputs[0]); ym.inputs[1].default_value = 1.0
    L.new(ym.outputs[0], cs.inputs['Y'])
    L.new(cs.outputs[0], inst.inputs['Scale'])
    L.new(inst.outputs['Instances'], go.inputs[0])
    md = patch.modifiers.new('Muru', 'NODES'); md.node_group = ng
    print('MURU lahtreid', len(me.polygons))

grass(job)

def trees(job):
    T = job.get('trees', [])
    if not T and not job.get('backdrop'):
        return
    lib = os.path.join(ASSETS, 'tree_small_02', 'tree_small_02_1k.blend')
    with bpy.data.libraries.load(lib, link=bool(job.get('link_tree'))) as (src, dst):   # link_tree: puu jääb välisesse faili (väike .blend)
        dst.objects = ['tree_small_02_LOD1']
    base = dst.objects[0]
    for im in bpy.data.images:                       # tekstuuride rajad absoluutseks (allikas: assets/tree_small_02/textures)
        if im.library is None and im.filepath.startswith('//textures'):
            im.filepath = os.path.join(ASSETS, 'tree_small_02', im.filepath[2:])
    for k, (x, y, sz, rot) in enumerate(T):
        if job.get('link_tree'):                        # lingitud objekti ei saa liigutada: iga puu on uus objekt lingitud võrguga
            o = bpy.data.objects.new('Puu %d' % (k + 1), base.data); sc.collection.objects.link(o)
        else:
            o = base if k == 0 else bpy.data.objects.new('Puu %d' % (k + 1), base.data)
            if k == 0:
                sc.collection.objects.link(o); o.name = 'Puu 1'
            else:
                sc.collection.objects.link(o)
        o.location = (x, y, 0); o.scale = (sz / 4.56,) * 3; o.rotation_euler = (0, 0, math.radians(rot))
    bd = job.get('backdrop')
    n_bd = 0
    if bd:                                              # kauge puuderida vaatesektoris: peidab muru ja HDRI horisondi vahelise riba
        rnd = random.Random(bd.get('seed', 1))
        cx, cy = job['cam'][0], job['cam'][1]
        a0 = math.atan2(job['tgt'][1] - cy, job['tgt'][0] - cx)
        asp = job.get('res', [1600, 900])[0] / job.get('res', [1600, 900])[1]
        half = math.atan(math.tan(math.radians(job['fov'] / 2)) * asp) + math.radians(6)
        for i in range(bd.get('n', 40)):
            a = a0 + rnd.uniform(-half, half); r = rnd.uniform(bd.get('r0', 95), bd.get('r1', 170))
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            if any(a_ - 4 <= x <= c_ + 4 and b_ - 4 <= y <= e_ + 4 for a_, b_, c_, e_ in model_boxes):
                continue
            for c in range(rnd.choice((2, 3, 3, 4))):    # puuderühm: 2–4 puud koos, laiem võra kui ühel puul
                h = rnd.uniform(bd.get('hmin', 11), bd.get('hmax', 18)); w = h / 4.56 * rnd.uniform(1.35, 1.8)
                o = bpy.data.objects.new('Taustapuu %d.%d' % (i, c), base.data); sc.collection.objects.link(o)
                o.location = (x + rnd.uniform(-5, 5), y + rnd.uniform(-5, 5), 0); o.scale = (w, w * rnd.uniform(0.85, 1.15), h / 4.56)
                o.rotation_euler = (0, 0, rnd.uniform(0, 6.283)); n_bd += 1
    print('PUID', len(T), 'TAUSTAPUID', n_bd)

trees(job)

# ---------- kaamera ----------
cd = bpy.data.cameras.new('Kaamera'); cam = bpy.data.objects.new('Kaamera', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(job['fov']); cd.clip_end = 3000
loc, tgt = Vector(job['cam']), Vector(job['tgt'])
cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()

if job.get('blend'):
    bpy.ops.wm.save_as_mainfile(filepath=job['blend'], relative_remap=True, compress=True)   # rajad suhteliseks (../assets/...)
if job.get('border'):
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = job['border']
sc.render.filepath = job['out']
if job.get('no_render'):
    print('VALMIS (ainult .blend)', job.get('blend')); sys.exit(0)
bpy.ops.render.render(write_still=True)
print('VALMIS', job['out'])
