"""Thole: shared Blender toolkit (materials, builders, glyphs, render)."""
import bpy, bmesh, math, os, random, sys, time
import numpy as np
from mathutils import Vector, Matrix, noise as mnoise

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', '/tmp/w/exr')
CACHE = '/tmp/w/cache'
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
Q = os.environ.get('Q', 'draft')
SEA = {'high': 4.0, 'mid': 0.0, 'low': -4.0}

# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'
    c.use_adaptive_sampling = True
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4
    c.transparent_max_bounces = 6; c.caustics_reflective = False; c.caustics_refractive = False
    c.sample_clamp_indirect = 6
    if Q == 'draft': size, c.samples, c.adaptive_threshold = (800, 400), 10, 0.1
    else: size, c.samples, c.adaptive_threshold = (1600, 800), int(os.environ.get('SPP', 40)), 0.03
    c.use_light_tree = True
    s.render.resolution_x, s.render.resolution_y = size
    s.render.use_persistent_data = True
    vl = s.view_layers[0]; vl.use_pass_z = True; vl.use_pass_object_index = True; vl.use_pass_position = True
    im = s.render.image_settings
    try: im.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'ZIP'
    _mats.clear()
    return s

def world(sun_el=24, sun_az=215, strength=0.22, clouds=0.45, sun=True, aerosol=1.6, tint=(1, 1, 1), cloud_col=(1, .96, .9), seed=0.0):
    s = bpy.context.scene; w = bpy.data.worlds.new('sky'); s.world = w
    if w.node_tree is None: w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = n['Background']; sky = n.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(sun_el); sky.sun_rotation = math.radians(sun_az); sky.sun_disc = sun
    sky.sun_size = math.radians(1.4); sky.sun_intensity = .55; sky.aerosol_density = aerosol; sky.ozone_density = 1.4
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sep.inputs[0])
    mx = n.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = .03; l.new(sep.outputs[2], mx.inputs[0])
    ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = .12; l.new(mx.outputs[0], ad.inputs[0])
    dv = []
    for k in (0, 1):
        d = n.new('ShaderNodeMath'); d.operation = 'DIVIDE'; l.new(sep.outputs[k], d.inputs[0]); l.new(ad.outputs[0], d.inputs[1]); dv.append(d)
    cb = n.new('ShaderNodeCombineXYZ'); l.new(dv[0].outputs[0], cb.inputs[0]); l.new(dv[1].outputs[0], cb.inputs[1]); cb.inputs[2].default_value = seed
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .55; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .58; nz.inputs['Distortion'].default_value = .35
    l.new(cb.outputs[0], nz.inputs['Vector'])
    rp = n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = 1 - clouds - .06; rp.color_ramp.elements[1].position = min(1, 1 - clouds + .2)
    l.new(nz.outputs[0], rp.inputs[0])
    fade = n.new('ShaderNodeMapRange'); fade.inputs[1].default_value = .0; fade.inputs[2].default_value = .16; l.new(sep.outputs[2], fade.inputs[0])
    ml = n.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; l.new(rp.outputs[0], ml.inputs[0]); l.new(fade.outputs[0], ml.inputs[1])
    m2 = n.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = .9; l.new(ml.outputs[0], m2.inputs[0])
    lum = n.new('ShaderNodeMix'); lum.data_type = 'RGBA'; lum.blend_type = 'MIX'
    # clouds take the sky colour lifted toward warm white
    up = n.new('ShaderNodeMix'); up.data_type = 'RGBA'; up.blend_type = 'ADD'; up.inputs[0].default_value = 1
    l.new(sky.outputs[0], up.inputs[6]); up.inputs[7].default_value = (*[c * 9.0 * (0.12 + max(sun_el, 1) / 40) for c in cloud_col], 1)
    l.new(m2.outputs[0], lum.inputs[0]); l.new(sky.outputs[0], lum.inputs[6]); l.new(up.outputs[2], lum.inputs[7])
    tn = n.new('ShaderNodeMix'); tn.data_type = 'RGBA'; tn.blend_type = 'MULTIPLY'; tn.inputs[0].default_value = 1; tn.inputs[7].default_value = (*tint, 1)
    l.new(lum.outputs[2], tn.inputs[6]); l.new(tn.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = strength

def cam(loc, look, lens=24, name='cam', shift_y=0):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_width = 36; d.clip_end = 3000; d.clip_start = .02; d.shift_y = shift_y
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o; return o

PANO_W = {'draft': 1024, 'mid': 2048, 'final': 4096}[Q] if Q in ('draft', 'mid', 'final') else int(Q)
LAT = 65
def pano(loc, name='pano'):
    """full turn, 65 degrees up and down. Image centre looks along +Y (north)."""
    d = bpy.data.cameras.new(name); d.type = 'PANO'; d.panorama_type = 'EQUIRECTANGULAR'; d.clip_start = .02; d.clip_end = 3000
    d.latitude_min, d.latitude_max = math.radians(-LAT), math.radians(LAT); d.longitude_min, d.longitude_max = -math.pi, math.pi
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0)
    s = bpy.context.scene; s.camera = o; s.render.resolution_x = PANO_W; s.render.resolution_y = round(PANO_W * LAT * 2 / 360)
    s.cycles.samples = int(os.environ.get('SPP', 8 if Q == 'draft' else 24)); return o

def render(name, region=None):
    s = bpy.context.scene; s.render.filepath = os.path.join(OUT, name + '.exr')
    r = s.render
    if region: r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = region
    else: r.use_border = False
    t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', name, round(time.time() - t, 1), flush=True)

# ---------------------------------------------------------------- materials
_mats = {}
class N:
    """tiny node helper"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name)
        if s.m.node_tree is None: s.m.use_nodes = True
        s.n, s.l = s.m.node_tree.nodes, s.m.node_tree.links
        s.b = s.n.get('Principled BSDF')
    def add(s, t, **k):
        x = s.n.new('ShaderNode' + t)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def noise(s, scale, detail=6, rough=.6, vec=None, dist=0):
        x = s.add('TexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail
        x.inputs['Roughness'].default_value = rough; x.inputs['Distortion'].default_value = dist
        if vec: s.l.new(vec, x.inputs['Vector'])
        return x.outputs[0]
    def attr(s, n):
        x = s.add('Attribute'); x.attribute_name = n; return x.outputs['Fac']
    def combed(s, scale, vec):
        """honeycomb pits that salt eats: 1 in a hole, 0 on the walls between"""
        x = s.add('TexVoronoi'); x.inputs['Scale'].default_value = scale; x.inputs['Randomness'].default_value = 1; w = s.add('VectorMath', operation='ADD'); s.l.new(vec, w.inputs[0]); n = s.add('TexNoise'); n.inputs['Scale'].default_value = scale * .55; n.inputs['Detail'].default_value = 3; s.l.new(vec, n.inputs['Vector']); k = s.add('VectorMath', operation='SCALE'); k.inputs[3].default_value = 1.1 / scale; s.l.new(n.outputs[1], k.inputs[0]); s.l.new(k.outputs[0], w.inputs[1]); s.l.new(w.outputs[0], x.inputs['Vector']); return s.ramp(x.outputs['Distance'], [(.22, (1, 1, 1)), (.48, (0, 0, 0))])
    def aged(s, col, h, p, base, k=1.0, tide=True):
        """what the sea does to any stone: pale worn corners, dirt in every hollow, honeycomb, black crust, salt bloom, rust from above. Returns colour, height"""
        we, pi = s.attr('wear'), s.attr('pit'); m1 = s.ramp(s.noise(.85, 7, .7, p), [(.38, (0, 0, 0)), (.53, (1, 1, 1))]); hc = s.math('MAXIMUM', s.combed(15, p), s.math('MULTIPLY', s.combed(33, p), .8)); hm = s.math('MULTIPLY', hc, s.ramp(s.noise(1.7, 6, .7, p), [(.40, (0, 0, 0)), (.55, (1, 1, 1))]))
        col = s.mix(s.math('MULTIPLY', hm, .62 * k), col, tuple(c * .24 for c in base)); f = s.noise(60, 4, .7, p); col = s.mix(1, col, s.ramp(f, [(.25, (.72,) * 3), (.5, (1, 1, 1)), (.75, (1.22, 1.2, 1.15))]), 'MULTIPLY')
        cr = s.math('MULTIPLY', m1, s.ramp(s.noise(4.2, 9, .76, p), [(.40, (0, 0, 0)), (.55, (1, 1, 1))])); col = s.mix(s.math('MULTIPLY', cr, .72 * k), col, (.085, .078, .066))
        bl = s.math('MULTIPLY', s.ramp(s.noise(.62, 6, .7, p, .6), [(.47, (0, 0, 0)), (.60, (1, 1, 1))]), s.ramp(s.noise(11, 8, .75, p), [(.42, (0, 0, 0)), (.60, (.8,) * 3)])); col = s.mix(s.math('MULTIPLY', bl, .75 * k), col, (.72, .69, .61))
        mp = s.add('Mapping'); mp.inputs['Scale'].default_value = (2.6, 2.6, .13); s.l.new(p, mp.inputs['Vector']); ru = s.math('MULTIPLY', s.ramp(s.noise(1, 5, .62, mp.outputs[0]), [(.57, (0, 0, 0)), (.68, (.85,) * 3)]), s.ramp(s.noise(.5, 3, .5, p), [(.46, (0, 0, 0)), (.55, (1, 1, 1))])); col = s.mix(s.math('MULTIPLY', ru, k), col, (.27, .125, .05))
        gr = s.math('MULTIPLY', s.ramp(s.noise(1.15, 6, .7, p, .4), [(.52, (0, 0, 0)), (.62, (1, 1, 1))]), s.ramp(s.noise(17, 7, .74, p), [(.40, (0, 0, 0)), (.55, (.9,) * 3)])); col = s.mix(s.math('MULTIPLY', gr, .6 * k), col, (.135, .145, .06)); oc = s.math('MULTIPLY', s.ramp(s.noise(2.3, 5, .65, p), [(.56, (0, 0, 0)), (.62, (1, 1, 1))]), s.ramp(s.noise(13, 6, .7, p), [(.48, (0, 0, 0)), (.54, (1, 1, 1))])); col = s.mix(s.math('MULTIPLY', oc, .72 * k), col, (.55, .33, .075))
        ed = s.math('MULTIPLY', we, s.ramp(s.noise(9, 6, .7, p), [(.32, (.15,) * 3), (.6, (1, 1, 1))]), clamp=True); col = s.mix(s.math('MULTIPLY', ed, .50), col, tuple(min(1, c * 1.28) for c in base)); dk = s.math('MAXIMUM', s.math('MULTIPLY', we, -1.0), s.math('MULTIPLY', pi, .85), clamp=True); col = s.mix(s.math('MULTIPLY', dk, .72), col, tuple(c * .20 for c in base))
        return col, s.math('SUBTRACT', s.math('ADD', h, s.math('MULTIPLY', f, .10)), s.math('MULTIPLY', hm, .55))
    def pos(s):
        return s.add('NewGeometry').outputs['Position']
    def ramp(s, f, stops):
        x = s.add('ValToRGB'); e = x.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for i, (p, c) in enumerate(stops):
            e[i].position = p; e[i].color = (*c, 1) if len(c) == 3 else c
        s.l.new(f, x.inputs[0]); return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.add('Mix', data_type='RGBA', blend_type=mode)
        for i, v in ((0, f), (6, a), (7, b)):
            if hasattr(v, 'links') or hasattr(v, 'is_linked'): s.l.new(v, x.inputs[i])
            elif i == 0: x.inputs[0].default_value = v
            else: x.inputs[i].default_value = (*v, 1)
        return x.outputs[2]
    def math(s, op, a, b=None, c=None, clamp=False):
        x = s.add('Math', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if hasattr(v, 'is_linked'): s.l.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]
    def bump(s, h, strength=.5, dist=.05, nrm=None):
        x = s.add('Bump'); x.inputs['Strength'].default_value = strength; x.inputs['Distance'].default_value = dist
        s.l.new(h, x.inputs['Height'])
        if nrm: s.l.new(nrm, x.inputs['Normal'])
        return x.outputs[0]
    def sep(s, v):
        x = s.add('SeparateXYZ'); s.l.new(v, x.inputs[0]); return x.outputs
    def out(s, col=None, rough=None, nrm=None, metal=None):
        for k, v in (('Base Color', col), ('Roughness', rough), ('Normal', nrm), ('Metallic', metal)):
            if v is None: continue
            if hasattr(v, 'is_linked'): s.l.new(v, s.b.inputs[k])
            elif k == 'Base Color': s.b.inputs[k].default_value = (*v, 1)
            else: s.b.inputs[k].default_value = v
        return s.m

def cached(f):
    def g(*a, **k):
        key = (f.__name__, str(a), str(sorted(k.items())))
        if key not in _mats: _mats[key] = f(*a, **k)
        return _mats[key]
    return g

INDOORS = False
def tide_mask(q, top=4.0):
    """1 below the high water line, 0 above, with a ragged edge"""
    p = q.pos(); z = q.sep(p)[2]
    if INDOORS: top = -50
    w = q.noise(.9, 5, .6, p)
    zz = q.math('ADD', z, q.math('MULTIPLY', q.math('SUBTRACT', w, .5), 1.6))
    return q.math('MULTIPLY', q.math('SUBTRACT', top + .25, zz), 2.2, clamp=True), z, p

@cached
def stone(base=(.56, .49, .39), brick=(1.1, .46), joint=.012, tide=True, rough=.86, dirt=.6, bumpy=.7, warm=1.0):
    q = N('stone')
    p = q.pos()
    uv = q.add('UVMap').outputs[0]
    big = q.noise(.35, 5, .6, p); med = q.noise(2.6, 8, .68, p); fine = q.noise(26, 6, .7, p)
    dark = tuple(c * .52 for c in base); light = tuple(min(1, c * 1.32) for c in base)
    col = q.ramp(med, [(.28, dark), (.5, base), (.74, light)])
    col = q.mix(q.math('MULTIPLY', big, .75), col, tuple(c * k for c, k in zip(base, (.70, .72, .74))), 'MULTIPLY') if dirt else col
    h = q.math('ADD', q.math('MULTIPLY', med, .55), q.math('MULTIPLY', fine, .22))
    if brick:
        wob = q.add('VectorMath', operation='ADD'); q.l.new(uv, wob.inputs[0])
        nw = q.add('TexNoise'); nw.inputs['Scale'].default_value = 2.2; q.l.new(uv, nw.inputs['Vector'])
        sc = q.add('VectorMath', operation='SCALE'); sc.inputs[3].default_value = .05; q.l.new(nw.outputs[1], sc.inputs[0]); q.l.new(sc.outputs[0], wob.inputs[1])
        b = q.add('TexBrick'); b.inputs['Scale'].default_value = 1; b.inputs['Brick Width'].default_value = brick[0]; b.inputs['Row Height'].default_value = brick[1]
        b.inputs['Mortar Size'].default_value = joint; b.inputs['Mortar Smooth'].default_value = .5; b.offset = .5; b.squash = 1.25; b.squash_frequency = 3
        b.inputs['Color1'].default_value = (.60, .59, .58, 1); b.inputs['Color2'].default_value = (1.16, 1.08, .97, 1); b.inputs['Mortar'].default_value = (.35, .33, .3, 1)
        q.l.new(wob.outputs[0], b.inputs['Vector'])
        col = q.mix(.85, col, b.outputs[0], 'MULTIPLY')
        h = q.math('SUBTRACT', h, q.math('MULTIPLY', b.outputs[1], .75))
    # drips and lichen
    drip = q.add('Mapping'); drip.inputs['Scale'].default_value = (2.2, 2.2, .16); q.l.new(p, drip.inputs['Vector'])
    dn = q.noise(1, 6, .65, drip.outputs[0])
    col = q.mix(q.ramp(dn, [(.5, (0, 0, 0)), (.72, (dirt,) * 3)]), col, (.13, .12, .10))
    li = q.noise(5.5, 9, .72, p)
    col = q.mix(q.ramp(li, [(.62, (0, 0, 0)), (.68, (.55,) * 3)]), col, (.52, .42, .14))
    r = rough; col, h = q.aged(col, h, p, base, 1.0 if dirt else .5)
    if tide:
        m, z, _ = tide_mask(q)
        salt = q.math('MULTIPLY', q.math('SUBTRACT', 1, q.math('MULTIPLY', q.math('ABSOLUTE', q.math('SUBTRACT', z, 4.62)), 2.3), clamp=True), q.ramp(q.noise(8, 7, .72, p), [(.40, (0, 0, 0)), (.62, (1, 1, 1))])); col = q.mix(q.math('MULTIPLY', salt, 0 if INDOORS else .62), col, (.70, .67, .60))
        weed = q.ramp(q.noise(7, 8, .7, p), [(.3, (.028, .034, .018)), (.55, (.075, .082, .036)), (.75, (.17, .15, .085))])
        barn = q.ramp(q.noise(34, 3, .6, p), [(.56, (0, 0, 0)), (.62, (1, 1, 1))])
        weed = q.mix(q.math('MULTIPLY', barn, .5), weed, (.50, .48, .42))
        lower = q.math('MULTIPLY', q.math('SUBTRACT', 1.5, z), .25, clamp=True)
        weed = q.mix(q.math('MULTIPLY', lower, .55), weed, (.16, .135, .10))
        col = q.mix(q.math('MULTIPLY', m, .93), col, weed)
        r = q.math('SUBTRACT', rough, q.math('MULTIPLY', m, .42))
        h = q.math('ADD', h, q.math('MULTIPLY', q.math('MULTIPLY', q.noise(18, 6, .7, p), m), .6))
    return q.out(col, r, q.bump(h, bumpy, .07))

@cached
def rock(tide=True, base=(.47, .395, .30)):
    q = N('rock'); p = q.pos()
    st = q.add('Mapping'); st.inputs['Scale'].default_value = (.16, .16, 1.5); st.inputs['Rotation'].default_value = (.05, .04, 0); q.l.new(p, st.inputs['Vector'])
    s1 = q.noise(1, 8, .66, st.outputs[0], .5); f = q.noise(3.2, 10, .72, p); ff = q.noise(22, 5, .7, p)
    d = tuple(c * .42 for c in base); lt = tuple(min(1, c * 1.4) for c in base)
    col = q.ramp(q.math('ADD', q.math('MULTIPLY', s1, .65), q.math('MULTIPLY', f, .35)), [(.34, d), (.5, base), (.66, lt)])
    nz = q.sep(q.add('NewGeometry').outputs['Normal'])[2]
    grass = q.ramp(q.math('ADD', q.math('MULTIPLY', q.noise(1.3, 8, .7, p), .62), q.math('MULTIPLY', q.noise(26, 5, .75, p), .38)), [(.3, (.10, .105, .040)), (.6, (.205, .185, .075)), (.8, (.32, .26, .13))])
    gm = q.math('MULTIPLY', q.math('SUBTRACT', q.math('ADD', nz, q.math('MULTIPLY', q.math('SUBTRACT', f, .5), .9)), .63), 6, clamp=True)
    gm = q.math('MULTIPLY', gm, q.math('SUBTRACT', 1, q.attr('bare'), clamp=True))
    wide = q.noise(.045, 6, .62, p); col = q.mix(1, col, q.ramp(wide, [(.34, (.55, .50, .45)), (.52, (.95, .92, .88)), (.68, (1.12, 1.0, .82))]), 'MULTIPLY')
    dr = q.add('Mapping'); dr.inputs['Scale'].default_value = (.9, .9, .055); q.l.new(p, dr.inputs['Vector']); col = q.mix(q.ramp(q.noise(1, 7, .68, dr.outputs[0]), [(.50, (0, 0, 0)), (.70, (.72,) * 3)]), col, (.115, .095, .07))
    h = q.math('ADD', q.math('MULTIPLY', s1, .8), q.math('ADD', q.math('MULTIPLY', f, .5), q.math('MULTIPLY', ff, .12)))
    # split along its beds and joints, eaten back in bands, stained where water has run for longer than anyone has watched
    def edge(scale, stretch, w):
        m = q.add('Mapping'); m.inputs['Scale'].default_value = (scale, scale, scale * stretch); wv = q.add('VectorMath', operation='ADD'); nn = q.add('TexNoise'); nn.inputs['Scale'].default_value = .9; nn.inputs['Detail'].default_value = 6; q.l.new(p, nn.inputs['Vector']); sc = q.add('VectorMath', operation='SCALE'); sc.inputs[3].default_value = 1.6; q.l.new(nn.outputs[1], sc.inputs[0]); q.l.new(p, wv.inputs[0]); q.l.new(sc.outputs[0], wv.inputs[1]); q.l.new(wv.outputs[0], m.inputs['Vector'])
        v = q.add('TexVoronoi', feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value = 1; q.l.new(m.outputs[0], v.inputs['Vector']); return q.ramp(v.outputs['Distance'], [(0, (1, 1, 1)), (w, (0, 0, 0))])
    cl, bt, ho = q.attr('cliff'), q.attr('bedtone'), q.attr('hollow'); lay_ = q.mix(1, col, q.ramp(bt, [(0, (.50, .47, .45)), (.35, (.84, .80, .74)), (.6, (1.06, 1.0, .90)), (.85, (1.30, 1.18, .98)), (1, (1.12, .84, .56))]), 'MULTIPLY'); col = q.mix(cl, col, lay_)
    c1 = edge(.34, 2.4, .045); c2 = edge(1.3, 2.0, .06); cm = q.ramp(q.noise(.5, 5, .65, p), [(.40, (.12,) * 3), (.58, (1, 1, 1))]); cr = q.math('MAXIMUM', q.math('MULTIPLY', c1, .9), q.math('MULTIPLY', q.math('MULTIPLY', c2, cm), .7))
    bd = q.add('Mapping'); bd.inputs['Scale'].default_value = (.10, .10, 2.3); bd.inputs['Rotation'].default_value = (.05, .04, 0); q.l.new(p, bd.inputs['Vector']); band = q.noise(1, 7, .7, bd.outputs[0], .3); lip = q.ramp(band, [(.40, (1, 1, 1)), (.47, (0, 0, 0))]); hc = q.math('MULTIPLY', q.combed(2.6, p), q.ramp(q.noise(.33, 5, .65, p), [(.46, (0, 0, 0)), (.58, (1, 1, 1))]))
    cr = q.math('MULTIPLY', cr, q.math('SUBTRACT', 1, q.math('MULTIPLY', cl, .86))); lip = q.math('MULTIPLY', lip, q.math('SUBTRACT', 1, q.math('MULTIPLY', cl, .6)))
    col = q.mix(q.math('MULTIPLY', lip, .55), col, tuple(c * .30 for c in base)); col = q.mix(q.math('MULTIPLY', hc, .6), col, tuple(c * .22 for c in base)); col = q.mix(q.math('MULTIPLY', cr, .85), col, tuple(c * .13 for c in base))
    st2 = q.math('MULTIPLY', q.ramp(q.noise(.28, 6, .7, p), [(.44, (0, 0, 0)), (.60, (1, 1, 1))]), q.ramp(q.noise(2.2, 9, .76, p), [(.40, (0, 0, 0)), (.58, (.9,) * 3)])); col = q.mix(q.math('MULTIPLY', st2, .55), col, (.10, .088, .07)); oc = q.math('MULTIPLY', q.ramp(q.noise(.6, 5, .65, p), [(.55, (0, 0, 0)), (.63, (1, 1, 1))]), q.ramp(q.noise(5, 7, .72, p), [(.46, (0, 0, 0)), (.56, (1, 1, 1))])); col = q.mix(q.math('MULTIPLY', oc, .5), col, (.44, .27, .08))
    h = q.math('SUBTRACT', h, q.math('ADD', q.math('MULTIPLY', cr, .75), q.math('ADD', q.math('MULTIPLY', lip, .55), q.math('MULTIPLY', hc, .5))))
    col = q.mix(q.math('MULTIPLY', ho, .72), col, tuple(c * .16 for c in base))
    r = .92
    if tide:
        m, z, _ = tide_mask(q)
        gm = q.math('MULTIPLY', gm, q.math('SUBTRACT', 1, m))
        col = q.mix(gm, col, grass)
        weed = q.ramp(q.noise(3, 9, .7, p), [(.3, (.03, .034, .018)), (.55, (.085, .085, .042)), (.78, (.20, .17, .11))])
        sand = q.ramp(q.noise(.7, 6, .6, p), [(.35, (.13, .11, .085)), (.7, (.27, .225, .165))])
        flat = q.math('MULTIPLY', q.math('SUBTRACT', nz, .86), 9, clamp=True)
        weed = q.mix(flat, weed, sand)
        col = q.mix(q.math('MULTIPLY', m, .94), col, weed)
        r = q.math('SUBTRACT', .92, q.math('MULTIPLY', m, .5))
    else: col = q.mix(gm, col, grass)
    h = q.math('ADD', q.math('MULTIPLY', h, q.math('SUBTRACT', 1, q.math('MULTIPLY', gm, .80))), q.math('MULTIPLY', gm, q.math('ADD', q.math('MULTIPLY', q.noise(9, 7, .75, p), .16), q.math('MULTIPLY', q.noise(38, 4, .7, p), .07))))
    return q.out(col, r, q.bump(h, .9, .35))

@cached
def wood(base=(.30, .22, .15), axis='Z', tide=False, grey=.5, scale=1.0):
    q = N('wood'); p = q.add('TexCoord').outputs['Object']
    mp = q.add('Mapping'); k = [9 * scale] * 3; k['XYZ'.index(axis)] = .55 * scale; mp.inputs['Scale'].default_value = k; q.l.new(p, mp.inputs['Vector'])
    g = q.noise(1.6, 9, .7, mp.outputs[0], .6); f = q.noise(1.2, 5, .6, q.pos())
    col = q.ramp(g, [(.3, tuple(c * .35 for c in base)), (.5, base), (.72, tuple(c * 1.55 for c in base))])
    col = q.mix(q.math('MULTIPLY', f, min(1, grey + .25)), col, (.40, .385, .35)); k2 = [26 * scale] * 3; k2['XYZ'.index(axis)] = .8 * scale; m2 = q.add('Mapping'); m2.inputs['Scale'].default_value = k2; q.l.new(p, m2.inputs['Vector']); sp = q.ramp(q.noise(1, 4, .6, m2.outputs[0], .3), [(.33, (1, 1, 1)), (.39, (0, 0, 0))]); col = q.mix(q.math('MULTIPLY', sp, .85), col, (.028, .022, .016)); st = q.noise(1.9, 8, .74, q.pos()); col = q.mix(q.ramp(st, [(.42, (0, 0, 0)), (.60, (.72,) * 3)]), col, (.10, .085, .065)); col = q.mix(q.math('MULTIPLY', q.attr('wear'), .55, clamp=True), col, (.56, .50, .41)); col = q.mix(q.math('MULTIPLY', q.attr('pit'), .8, clamp=True), col, (.04, .032, .024)); g = q.math('SUBTRACT', g, q.math('MULTIPLY', sp, .5))
    r = .75
    if tide:
        m, z, _ = tide_mask(q); col = q.mix(q.math('MULTIPLY', m, .85), col, (.05, .052, .03)); r = q.math('SUBTRACT', .75, q.math('MULTIPLY', m, .35))
    return q.out(col, r, q.bump(g, .6, .02))

@cached
def bronze(verd=.45, polish=.35, base=(.50, .30, .13)):
    q = N('bronze'); p = q.add('TexCoord').outputs['Object']; pp = q.pos()
    a = q.noise(2.4, 8, .7, pp); b = q.noise(14, 6, .7, pp)
    m = q.ramp(q.math('ADD', q.math('MULTIPLY', a, .7), q.math('MULTIPLY', b, .3)), [(.62 - verd * .4, (0, 0, 0)), (.74 - verd * .3, (1, 1, 1))])
    col = q.mix(m, q.mix(b, base, tuple(c * .45 for c in base)), q.mix(q.ramp(q.noise(.9, 7, .7, pp), [(.42, (0, 0, 0)), (.62, (.75,) * 3)]), q.mix(b, (.085, .185, .155), (.25, .385, .305)), (.115, .095, .06)))
    q.l.new(q.math('SUBTRACT', 1, q.math('MULTIPLY', m, .85)), q.b.inputs['Metallic'])
    mp = q.add('Mapping'); mp.inputs['Scale'].default_value = (14, 14, .9); q.l.new(pp, mp.inputs['Vector']); col = q.mix(q.math('MULTIPLY', q.ramp(q.noise(1, 5, .65, mp.outputs[0]), [(.52, (0, 0, 0)), (.66, (.8,) * 3)]), m), col, (.36, .50, .42)); sp = q.ramp(q.noise(42, 5, .7, pp), [(.60, (0, 0, 0)), (.68, (1, 1, 1))]); col = q.mix(q.math('MULTIPLY', sp, .7), col, (.05, .06, .045)); col = q.mix(q.math('MULTIPLY', q.attr('wear'), .75, clamp=True), col, (.60, .38, .17))
    return q.out(col, q.math('ADD', polish, q.math('MULTIPLY', m, .45)), q.bump(q.math('SUBTRACT', q.math('ADD', b, a), q.math('MULTIPLY', sp, .6)), .45, .012))

@cached
def iron():
    q = N('iron'); p = q.pos(); a = q.noise(6, 8, .7, p); b = q.noise(34, 6, .75, p)
    return q.out(q.ramp(q.math('ADD', q.math('MULTIPLY', a, .6), q.math('MULTIPLY', b, .4)), [(.32, (.035, .03, .03)), (.45, (.115, .07, .045)), (.56, (.25, .115, .05)), (.70, (.40, .20, .085))]), .85, q.bump(q.math('ADD', a, b), .9, .02), .15)

@cached
def lead():
    q = N('lead'); a = q.noise(18, 6, .6, q.pos())
    return q.out(q.ramp(a, [(.3, (.20, .21, .23)), (.7, (.38, .39, .42))]), .42, q.bump(a, .5, .01), .8)

@cached
def plaster(base=(.66, .58, .45), tide=False):
    q = N('plaster'); p = q.pos()
    a = q.noise(1.1, 8, .65, p); b = q.noise(12, 7, .7, p)
    col = q.ramp(a, [(.3, tuple(c * .62 for c in base)), (.55, base), (.8, tuple(min(1, c * 1.15) for c in base))])
    crack = q.add('TexVoronoi', feature='DISTANCE_TO_EDGE'); crack.inputs['Scale'].default_value = .9
    wob = q.add('VectorMath', operation='ADD'); q.l.new(p, wob.inputs[0]); nn = q.add('TexNoise'); nn.inputs['Scale'].default_value = 3; q.l.new(p, nn.inputs['Vector']); q.l.new(nn.outputs[1], wob.inputs[1]); q.l.new(wob.outputs[0], crack.inputs['Vector'])
    ck = q.ramp(crack.outputs[0], [(.0, (.25,) * 3), (.012, (1, 1, 1))])
    col = q.mix(.7, col, ck, 'MULTIPLY')
    r = .9
    h = q.math('ADD', q.math('MULTIPLY', a, .5), q.math('MULTIPLY', b, .2))
    if tide:
        m, z, _ = tide_mask(q); col = q.mix(q.math('MULTIPLY', m, .8), col, q.ramp(q.noise(5, 8, .7, p), [(.3, (.07, .075, .04)), (.7, (.24, .22, .15))])); r = q.math('SUBTRACT', .9, q.math('MULTIPLY', m, .4))
    return q.out(col, r, q.bump(h, .5, .04))

@cached
def painted(low=(.055, .115, .135), high=(.62, .50, .33), line=1.15):
    """Thole rooms: sea colour below the waterline, sun colour above, a bronze-dark line between"""
    q = N('painted'); p = q.pos(); z = q.sep(p)[2]
    a = q.noise(1.3, 8, .68, p); b = q.noise(9, 8, .72, p); wear = q.ramp(q.math('ADD', q.math('MULTIPLY', a, .5), q.math('MULTIPLY', b, .5)), [(.53, (0, 0, 0)), (.60, (1, 1, 1))])
    hi = q.ramp(a, [(.3, tuple(c * .55 for c in high)), (.55, high), (.8, tuple(min(1, c * 1.2) for c in high))]); lo = q.ramp(a, [(.3, tuple(c * .5 for c in low)), (.7, tuple(c * 1.5 for c in low))])
    f = q.math('GREATER_THAN', z, line); col = q.mix(f, lo, hi); under = q.ramp(b, [(.3, (.34, .29, .22)), (.7, (.58, .52, .42))])
    col = q.mix(q.math('MULTIPLY', wear, .75), col, under)
    band = q.math('LESS_THAN', q.math('ABSOLUTE', q.math('SUBTRACT', z, line)), .022); col = q.mix(band, col, (.16, .09, .035))
    drip = q.add('Mapping'); drip.inputs['Scale'].default_value = (3, 3, .3); q.l.new(p, drip.inputs['Vector']); col = q.mix(q.ramp(q.noise(1, 6, .65, drip.outputs[0]), [(.52, (0, 0, 0)), (.74, (.55,) * 3)]), col, (.09, .075, .055))
    # centuries: hairlines, plaster fallen off the rubble behind it, damp climbing from the floor, soot under the roof, grime at the height of a hand
    M = lambda *k: q.math(*k); wob = q.add('VectorMath', operation='ADD'); nn = q.add('TexNoise'); nn.inputs['Scale'].default_value = 2.2; nn.inputs['Detail'].default_value = 5; q.l.new(p, nn.inputs['Vector']); sc = q.add('VectorMath', operation='SCALE'); sc.inputs[3].default_value = .5; q.l.new(nn.outputs[1], sc.inputs[0]); q.l.new(p, wob.inputs[0]); q.l.new(sc.outputs[0], wob.inputs[1])
    def cells(scale, w, src): v = q.add('TexVoronoi', feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value = scale; q.l.new(src, v.inputs['Vector']); return q.ramp(v.outputs['Distance'], [(0, (1, 1, 1)), (w, (0, 0, 0))])
    hair = M('MULTIPLY', cells(1.15, .010, wob.outputs[0]), q.ramp(q.noise(.8, 4, .6, p), [(.44, (0, 0, 0)), (.54, (1, 1, 1))])); fine = M('MULTIPLY', cells(4.2, .012, wob.outputs[0]), q.ramp(q.noise(1.1, 4, .6, p), [(.52, (0, 0, 0)), (.62, (1, 1, 1))]))
    ls = M('ADD', M('MULTIPLY', q.noise(.62, 5, .6, p), .72), M('MULTIPLY', q.noise(5.5, 7, .7, p), .28)); loss = q.ramp(ls, [(.565, (0, 0, 0)), (.578, (1, 1, 1))]); lip = M('MULTIPLY', q.ramp(ls, [(.535, (0, 0, 0)), (.568, (1, 1, 1))]), M('SUBTRACT', 1, loss)); thin = q.ramp(ls, [(.515, (0, 0, 0)), (.535, (1, 1, 1))])
    st = q.add('Mapping'); st.inputs['Scale'].default_value = (2.3, 2.3, 4.2); w2 = q.add('VectorMath', operation='ADD'); s2 = q.add('VectorMath', operation='SCALE'); s2.inputs[3].default_value = .16; q.l.new(nn.outputs[1], s2.inputs[0]); q.l.new(p, w2.inputs[0]); q.l.new(s2.outputs[0], w2.inputs[1]); q.l.new(w2.outputs[0], st.inputs['Vector']); jt = cells(1, .085, st.outputs[0]); vc = q.add('TexVoronoi'); q.l.new(st.outputs[0], vc.inputs['Vector']); vc.inputs['Scale'].default_value = 1
    rub = q.mix(1, q.ramp(b, [(.3, (.21, .175, .13)), (.7, (.47, .40, .30))]), q.ramp(q.sep(vc.outputs['Color'])[0], [(0, (.55, .53, .5)), (1, (1.1, 1.02, .92))]), 'MULTIPLY'); rub = q.mix(M('MULTIPLY', jt, .85), rub, (.055, .046, .036))
    col = q.mix(M('MULTIPLY', thin, .30), col, under); col = q.mix(M('MULTIPLY', M('MAXIMUM', hair, M('MULTIPLY', fine, .6)), .85), col, (.06, .05, .04)); col = q.mix(M('MULTIPLY', lip, .55), col, (.70, .64, .53)); col = q.mix(loss, col, rub)
    dz = M('ADD', z, M('MULTIPLY', M('SUBTRACT', q.noise(1.6, 7, .7, p), .5), 1.1)); damp = q.ramp(dz, [(.10, (.85,) * 3), (.55, (0, 0, 0))]); col = q.mix(damp, col, q.ramp(b, [(.35, (.035, .040, .022)), (.7, (.13, .125, .075))])); soot = M('MULTIPLY', M('MULTIPLY', M('SUBTRACT', dz, 2.5), .55, None, True), .62); col = q.mix(soot, col, (.05, .042, .035)); hand = M('MULTIPLY', M('SUBTRACT', 1, M('MULTIPLY', M('ABSOLUTE', M('SUBTRACT', z, line + .12)), 3.2), None, True), q.ramp(q.noise(1.9, 6, .66, p), [(.42, (0, 0, 0)), (.62, (.55,) * 3)])); col = q.mix(hand, col, (.13, .095, .06))
    hh = M('SUBTRACT', M('ADD', M('MULTIPLY', a, .4), M('MULTIPLY', b, .12)), M('ADD', M('MULTIPLY', wear, .25), M('ADD', M('MULTIPLY', loss, 1.5), M('ADD', M('MULTIPLY', M('MULTIPLY', jt, loss), .9), M('MULTIPLY', M('MAXIMUM', hair, fine), .5))))); hh = M('ADD', hh, M('MULTIPLY', lip, .18))
    return q.out(col, q.math('SUBTRACT', .88, q.math('MULTIPLY', band, .4)), q.bump(hh, .8, .035))

@cached
def cloth(col=(.45, .10, .07)):
    q = N('cloth'); a = q.noise(60, 3, .5, q.pos()); return q.out(q.mix(a, col, tuple(c * .5 for c in col)), .95, q.bump(a, .3, .005))

@cached
def flat(col, rough=.6, metal=0.0, emit=0.0):
    q = N('flat')
    if emit: q.b.inputs['Emission Color'].default_value = (*col, 1); q.b.inputs['Emission Strength'].default_value = emit
    return q.out(col, rough, None, metal)

@cached
def paper():
    q = N('paper'); a = q.noise(3, 8, .7, q.pos()); return q.out(q.ramp(a, [(.3, (.50, .40, .25)), (.7, (.74, .64, .46))]), .95, q.bump(a, .2, .003))

@cached
def water(state='high', wind=1.0):
    q = N('water'); p = q.pos()
    mp = q.add('Mapping'); mp.inputs['Scale'].default_value = (1, .55, 1); mp.inputs['Rotation'].default_value = (0, 0, .5); q.l.new(p, mp.inputs['Vector'])
    a = q.noise(.55, 4, .55, mp.outputs[0], .3); b = q.noise(2.6, 5, .6, mp.outputs[0], .2)
    h = q.math('ADD', q.math('MULTIPLY', a, .7), q.math('MULTIPLY', b, .22))
    deep = q.ramp(q.noise(.06, 3, .5, p), [(.35, (.004, .022, .026)), (.7, (.010, .050, .052))])
    if state == 'low': deep = q.ramp(q.noise(.12, 3, .5, p), [(.35, (.012, .022, .018)), (.7, (.035, .045, .032))])
    q.b.inputs['IOR'].default_value = 1.33
    return q.out(deep, .03 if wind > .05 else .008, q.bump(h, .9, .16 * wind) if wind > .01 else None)

# ---------------------------------------------------------------- mesh helpers
def link(me, name, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    if mat: me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o

def box_uv(o):
    """world-scale box projection so masonry runs true on every wall"""
    me = o.data; uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); mw = o.matrix_basis
    nm = mw.to_3x3()
    for p in me.polygons:
        n = nm @ p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            c = mw @ me.vertices[me.loops[li].vertex_index].co
            if a == 2: uv.data[li].uv = (c.x, c.y)
            else:
                t = Vector((-n.y, n.x, 0)); t = t.normalized() if t.length > 1e-4 else Vector((1, 0, 0))
                uv.data[li].uv = (c.x * t.x + c.y * t.y, c.z)
    return o

def bevel(o, w=.03, seg=2, angle=40):
    m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle); m.harden_normals = False
    return o

def box(size, loc, mat, rot=(0, 0, 0), bev=.03, name='box'):
    """loc is the centre of the base"""
    x, y, z = size[0] / 2, size[1] / 2, size[2]
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    o = link(me, name, mat, loc, rot); box_uv(o)
    if bev: bevel(o, bev)
    return o

def prism(pts, depth, loc, mat, rot=(0, 0, 0), bev=.02, name='prism'):
    """2D outline (x,z) extruded along y, centred"""
    n = len(pts); v = [(x, -depth / 2, z) for x, z in pts] + [(x, depth / 2, z) for x, z in pts]
    f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = link(me, name, mat, loc, rot); box_uv(o)
    if bev: bevel(o, bev)
    return o

def lathe(profile, loc, mat, seg=48, rot=(0, 0, 0), name='lathe', smooth=True, arc=2 * math.pi):
    """profile: (r,z) bottom to top"""
    full = abs(arc - 2 * math.pi) < 1e-6; ns = seg if full else seg + 1
    v = [(r * math.cos(arc * i / seg), r * math.sin(arc * i / seg), z) for r, z in profile for i in range(ns)]
    f = []
    for j in range(len(profile) - 1):
        for i in range(seg):
            a, b = i, (i + 1) % ns
            f.append((j * ns + a, j * ns + b, (j + 1) * ns + b, (j + 1) * ns + a))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    o = link(me, name, mat, loc, rot, smooth)
    box_uv(o)
    if smooth:
        m = o.modifiers.new('e', 'EDGE_SPLIT'); m.split_angle = math.radians(38)
    return o

def cyl(r, h, loc, mat, rot=(0, 0, 0), seg=32, name='cyl', r2=None):
    r2 = r if r2 is None else r2; e = min(.02, r * .12)
    return lathe([(0, 0), (r - e, 0), (r, e), (r2, h - e), (r2 - e, h), (0, h)], loc, mat, seg, rot, name)

def tube(points, r, mat, name='tube', res=8, cyclic=False):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; c.use_fill_caps = True
    sp = c.splines.new('POLY'); sp.points.add(len(points) - 1); sp.use_cyclic_u = cyclic
    for q, p in zip(sp.points, points): q.co = (*p, 1)
    o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o); c.materials.append(mat); return o

def arch_pts(w, h, seg=14, pointed=0):
    """outline of an arched opening, base centre at 0,0; h is total height"""
    r = w / 2; s = h - r * (1 + pointed)
    p = [(-r, 0), (r, 0), (r, s)]
    for i in range(1, seg):
        a = math.pi * i / seg; p.append((r * math.cos(a), s + r * (1 + pointed) * math.sin(a)))
    return p + [(-r, s)]

def cut(o, cutter, op='DIFFERENCE'):
    m = o.modifiers.new('cut', 'BOOLEAN'); m.object = cutter; m.operation = op; m.solver = 'EXACT'
    # keep booleans before the bevel
    while o.modifiers[0] != m: bpy.context.view_layer.objects.active = o; o.modifiers.move(len(o.modifiers) - 1, 0) if o.modifiers.find('cut') != 0 else None; break
    cutter.hide_render = True; cutter.display_type = 'WIRE'; return o

def wall_arch(w, h, d, openings, loc, mat, rot=(0, 0, 0), bev=.03, name='wall'):
    """wall in local XZ with arched openings [(x, z, w, h)]"""
    o = box((w, d, h), loc, mat, rot, bev, name)
    for x, z, ow, oh in openings:
        c = prism([(px + x, pz + z) for px, pz in arch_pts(ow, oh)], d * 3, loc, None, rot, 0, 'cutter')
        cut(o, c)
    return o

def voussoirs(w, h, d, loc, mat, rot=(0, 0, 0), t=.32, n=11, name='vous'):
    """ring of arch stones around an opening, none of them quite like its neighbour"""
    r = w / 2 - .014; s = h - w / 2; M = Matrix.Translation(loc) @ Matrix.Rotation(rot[2], 4, 'Z'); rnd = random.Random(int(abs(loc[0]) * 97 + abs(loc[1]) * 31 + w * 10)); R = M.to_3x3()
    def put(pts, k): e = rnd.gauss(0, .016); prism([(x + rnd.gauss(0, .006), z + rnd.gauss(0, .006)) for x, z in pts], d * rnd.uniform(.95, 1.08), tuple(Vector(M.translation) + R @ Vector((0, e, 0))), mat, (rot[0], rot[1] + rnd.gauss(0, .004), rot[2]), .028, name)
    for i in range(n):
        a0, a1 = math.pi * i / n + .008, math.pi * (i + 1) / n - .008; k = t * (1.3 if i == n // 2 else rnd.uniform(.86, 1.14))
        put([(r * math.cos(a0), s + r * math.sin(a0)), ((r + k) * math.cos(a0), s + (r + k) * math.sin(a0)), ((r + k) * math.cos(a1), s + (r + k) * math.sin(a1)), (r * math.cos(a1), s + r * math.sin(a1))], k)
    nb = max(1, int(s / .55))
    for i in range(nb):
        for sx in (-1, 1): hh = s / nb; ww = t * (1.15 if i % 2 else .85) * rnd.uniform(.9, 1.1); a, b = sorted((sx * r, sx * (r + ww))); put([(a, i * hh), (b, i * hh), (b, (i + 1) * hh - .012), (a, (i + 1) * hh - .012)], ww)

def steps(w, n, rise, run, loc, mat, rot=(0, 0, 0), wear=.02):
    """flight going up along local +y"""
    R = Matrix.Rotation(rot[2], 4, 'Z'); rnd = random.Random(int(loc[0] * 13 + loc[1] * 7))
    for i in range(n):
        p = Vector(loc) + R @ Vector((rnd.uniform(-.02, .02), (i + .5) * run, i * rise - .4))
        box((w, run + .06, rise + .4), tuple(p), mat, (rnd.uniform(-wear, wear) * .5, rnd.uniform(-wear, wear) * .3, rot[2]), .035, 'step')

def heightfield(f, x0, x1, y0, y1, nx, ny, mat, name='land'):
    xs, ys = np.linspace(x0, x1, nx), np.linspace(y0, y1, ny); X, Y = np.meshgrid(xs, ys); Z = f(X, Y)
    v = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    i = np.arange((nx - 1) * (ny - 1)).reshape(ny - 1, nx - 1); r = i // (nx - 1); a = i + r
    fc = np.stack([a.ravel(), (a + 1).ravel(), (a + nx + 1).ravel(), (a + nx).ravel()], 1)
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
    me.loops.add(fc.size); me.loops.foreach_set('vertex_index', fc.ravel().astype(np.int32)); me.polygons.add(len(fc)); me.polygons.foreach_set('loop_start', np.arange(0, fc.size, 4, dtype=np.int32))
    me.update(calc_edges=True); me.validate(); return link(me, name, mat, smooth=True)

def fbm(X, Y, scale, octaves=5, seed=0, ridged=False):
    rng = np.random.default_rng(seed); out = np.zeros_like(X, float); amp = 1; tot = 0
    for o in range(octaves):
        g = rng.random((256, 256)); fx, fy = X / scale * 2 ** o + 71.3, Y / scale * 2 ** o + 33.7
        ix, iy = np.floor(fx).astype(int), np.floor(fy).astype(int); tx, ty = fx - ix, fy - iy; tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        G = lambda a, b: g[a % 256, b % 256]
        n = (G(ix, iy) * (1 - tx) + G(ix + 1, iy) * tx) * (1 - ty) + (G(ix, iy + 1) * (1 - tx) + G(ix + 1, iy + 1) * tx) * ty
        out += amp * (1 - abs(2 * n - 1) if ridged else n); tot += amp; amp *= .5
    return out / tot

def sea(level, state, size=900, wind=1.0, loc=(0, 0)):
    me = bpy.data.meshes.new('sea'); s = size
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); me.update()
    o = link(me, 'sea', water(state, wind), (loc[0], loc[1], level)); o.pass_index = 7; return o

def lamp(loc, power=60, col=(1, .72, .42), r=.08):
    d = bpy.data.lights.new('l', 'POINT'); d.energy = power; d.color = col; d.shadow_soft_size = r
    o = bpy.data.objects.new('l', d); bpy.context.collection.objects.link(o); o.location = loc; return o

def area(loc, look, size, power, col=(1, 1, 1), size_y=None):
    d = bpy.data.lights.new('a', 'AREA'); d.energy = power; d.color = col; d.size = size
    if size_y: d.shape = 'RECTANGLE'; d.size_y = size_y
    o = bpy.data.objects.new('a', d); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def sunlamp(el, az, power=3, col=(1, .9, .75), angle=1.2):
    d = bpy.data.lights.new('s', 'SUN'); d.energy = power; d.color = col; d.angle = math.radians(angle)
    o = bpy.data.objects.new('s', d); bpy.context.collection.objects.link(o)
    v = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); return o
