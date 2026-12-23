"""Draws Thole inscriptions as height maps and turns them into carved stone."""
import json, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/src/glyphs.json')))['roots']

def digits(n, ln=0):
    d = []
    while n:
        r = n % 3
        if r == 2: r = -1
        d.append(r); n = (n - r) // 3
    return d + [0] * (ln - len(d))

class Slab:
    """canvas in 'units' (1 unit = glyph half height). carve mask + hollow mask"""
    def __init__(s, w, h, ppu=80, seed=1):
        s.w, s.h, s.k = w, h, ppu; s.S = 2
        s.im = Image.new('L', (int(w * ppu * 2), int(h * ppu * 2)), 0); s.d = ImageDraw.Draw(s.im)
        s.hol = Image.new('L', s.im.size, 0); s.hd = ImageDraw.Draw(s.hol); s.rnd = random.Random(seed)
    def P(s, x, y): return (x * s.k * 2, (s.h - y) * s.k * 2)
    def line(s, a, b, t=.11):
        r = t * s.k * 1.7; pa, pb = s.P(*a), s.P(*b); s.d.line([pa, pb], fill=255, width=int(2 * r))
        for p in (pa, pb): s.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=255)
    def arc(s, c, r, a0, a1, t=.11):
        n = max(10, int(abs(a1 - a0) / 6)); pts = [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        for p, q in zip(pts, pts[1:]): s.line(p, q, t)
    def glyph(s, x, y, root, pos, k=1, t=.11, line=True, lw=1.0):
        if line: s.line((x - lw * k, y), (x + lw * k, y), t * .8)
        for sg in ((1,) if pos == 'up' else (-1,) if pos == 'down' else (1, -1)):
            for st in R[root]:
                if st[0] == 'line': s.line((x + st[1] * k, y + sg * st[2] * k), (x + st[3] * k, y + sg * st[4] * k), t)
                else: s.arc((x + st[1] * k, y + sg * st[2] * k), st[3] * k, sg * st[4], sg * st[5], t)
    def hollow(s, x, y, r=.62):
        n = 34; pts = []
        for i in range(n):
            a = 2 * math.pi * i / n; q = r * (1 + s.rnd.uniform(-.06, .07)); pts.append(s.P(x + q * math.cos(a), y + q * math.sin(a)))
        s.hd.polygon(pts, fill=255)
    def number(s, x, y, ds, k=.5, pitch=None, t=.085, hollow=True, pad=.7):
        """smallest place first, left to right, all on one waterline"""
        p = pitch or 1.5 * k; n = len(ds); x0 = x - (n - 1) * p / 2
        s.line((x0 - pad * p, y), (x0 + (n - 1 + pad) * p, y), t * .8)
        for i, d in enumerate(ds):
            cx = x0 + i * p
            if d: s.arc((cx, y), .6 * k, 0, 180 * d, t)
            elif hollow: s.hollow(cx, y, .5 * k)
    def arrays(s):
        sz = (int(s.w * s.k), int(s.h * s.k)); b = s.k * .05
        m = np.asarray(s.im.filter(ImageFilter.GaussianBlur(b)).resize(sz, Image.LANCZOS), float) / 255
        h = np.asarray(s.hol.filter(ImageFilter.GaussianBlur(b * 1.3)).resize(sz, Image.LANCZOS), float) / 255
        return m * (1 - h), h

def carved(slab, width, loc, rot=(0, 0, 0), base=(.60, .53, .42), depth=.02, thick=.12, ink=(.05, .10, .13), name='carved', edge=.02, mat=None, raised=False, hollow_depth=2.2, rough=1.0, tide=False, metal=False):
    """a stone (or bronze) tablet standing in local XZ, front facing -Y, centred on loc's base; true displaced carving"""
    import bpy, thole as T
    m, h = slab.arrays(); H, W = m.shape; hgt = width * slab.h / slab.w
    rng = np.random.default_rng(5)
    chis = np.asarray(Image.fromarray((rng.random((max(2, H // 7), max(2, W // 5))) * 255).astype('uint8')).resize((W, H), Image.BICUBIC), float) / 255
    sm = np.asarray(Image.fromarray((rng.random((max(2, H // 40), max(2, W // 40))) * 255).astype('uint8')).resize((W, H), Image.BICUBIC), float) / 255
    d = m * (1 if not raised else -1) + h * (hollow_depth + chis * 1.1) + sm * .22 * rough
    X, Z = np.meshgrid(np.linspace(-width / 2, width / 2, W), np.linspace(hgt, 0, H))
    Y = d * depth
    ex = np.minimum(np.minimum(X + width / 2, width / 2 - X), np.minimum(Z, hgt - Z)); Y = Y + np.clip(1 - ex / max(edge, 1e-6), 0, 1) ** 2 * edge
    v = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    i = (np.arange(H - 1)[:, None] * W + np.arange(W - 1)[None]).ravel(); fc = np.stack([i, i + W, i + W + 1, i + 1], 1)
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
    me.loops.add(fc.size); me.loops.foreach_set('vertex_index', fc.ravel().astype(np.int32)); me.polygons.add(len(fc)); me.polygons.foreach_set('loop_start', np.arange(0, fc.size, 4, dtype=np.int32))
    me.update(calc_edges=True); me.validate()
    at = me.color_attributes.new('carve', 'FLOAT_COLOR', 'POINT'); c = np.zeros((len(v), 4), 'f4'); c[:, 0] = m.ravel(); c[:, 1] = h.ravel(); c[:, 3] = 1; at.data.foreach_set('color', c.ravel())
    o = T.link(me, name, mat or tablet_mat(base, ink, tide, metal), loc, rot, True)
    if thick:
        bk = T.box((width - .002, thick, hgt), (0, 0, 0), T.stone(base, None, tide=tide) if not metal else T.bronze(), (0, 0, 0), .01)
        from mathutils import Matrix, Vector, Euler
        M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4(); bk.location = M @ Vector((0, thick / 2 + max(edge * .9, depth * (1.4 if not h.any() else 3.6)), 0)); bk.rotation_euler = rot
    return o

def tablet_mat(base, ink, tide=False, metal=False):
    import thole as T
    key = ('tablet', base, ink, tide, metal)
    if key in T._mats: return T._mats[key]
    q = T.N('tablet'); p = q.pos(); a = q.noise(3, 8, .68, p); f = q.noise(40, 5, .7, p)
    dark, light = tuple(c * .6 for c in base), tuple(min(1, c * 1.2) for c in base)
    col = q.ramp(a, [(.3, dark), (.52, base), (.75, light)])
    if metal:
        ver = q.ramp(q.noise(5, 8, .7, p), [(.48, (0, 0, 0)), (.62, (1, 1, 1))]); col = q.mix(ver, col, (.17, .36, .30))
    if not metal: col, _ = q.aged(col, a, p, base, .55)
    at = q.add('VertexColor'); at.layer_name = 'carve'; s = q.add('SeparateColor'); q.l.new(at.outputs[0], s.inputs[0])
    wear = q.math('MULTIPLY', s.outputs[0], q.ramp(f, [(.25, (.72,) * 3), (.6, (1, 1, 1))]))
    col = q.mix(q.math('MULTIPLY', wear, .88), col, ink)
    col = q.mix(q.math('MULTIPLY', s.outputs[1], .8), col, tuple(min(1, c * 1.45) for c in base) if not metal else (.55, .36, .18))
    r = .85
    if tide:
        m, z, _ = T.tide_mask(q); col = q.mix(q.math('MULTIPLY', m, .55), col, (.07, .075, .04)); r = q.math('SUBTRACT', .85, q.math('MULTIPLY', m, .4))
    if metal: q.l.new(q.math('SUBTRACT', 1, q.math('MULTIPLY', ver, .8)), q.b.inputs['Metallic']); r = .42
    T._mats[key] = q.out(col, r, q.bump(q.math('ADD', a, q.math('MULTIPLY', f, .35)), .35, .012)); return T._mats[key]

def from_inscr(key, ppu=60, seed=3, extra=None):
    """build a Slab from public/src/inscriptions.json"""
    D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/src/inscriptions.json'))); I = D['items'][key]
    s = Slab(I['w'], I['h'], ppu, seed)
    for it in I['items']:
        t = it[0]
        if t == 'g': s.glyph(it[3], it[4], it[1], it[2], it[5], .10)
        elif t == 'h': s.hollow(it[1], it[2], it[3])
        elif t == 'n': s.number(it[2], it[3], it[1], it[4])
        elif t == 'l': s.line((it[1], it[2]), (it[3], it[4]), .07)
        elif t == 'c': s.arc((it[1], it[2]), it[3], 0, 360, .08)
        elif t == 'a': s.arc((it[1], it[2]), it[3], it[4], it[5], .08)
        elif t == 'b':
            for i in range(9): s.hollow(it[1] + (i / 8 - .5) * it[3], it[2] + ((i * 7) % 3 - 1) * .12, it[4] * .55)
        elif t == 'p':
            for st in D['pics'][it[1]]:
                x, y, k = it[2:5]
                if st[0] == 'line': s.line((x + st[1] * k, y + st[2] * k), (x + st[3] * k, y + st[4] * k), .07)
                else: s.arc((x + st[1] * k, y + st[2] * k), st[3] * k, st[4], st[5], .07)
    return s
