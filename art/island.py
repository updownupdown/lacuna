"""The whole island of Thole, as one place, seen from many cameras."""
from thole import *
import thole
import glyph as G
from flora import *
LIME = (.60, .53, .42); PALE = (.68, .61, .49)
QZ = 5.2  # quay level

def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def land(X, Y):
    r = np.hypot(X, (Y - 22) * 1.0); ang = np.arctan2(Y - 22, X)
    n = fbm(X, Y, 34, 6, 3); rd = fbm(X, Y, 15, 5, 9, True); fine = fbm(X, Y, 5, 4, 5)
    inner = 38 + 7 * np.sin(ang * 3 + .6) + (n - .5) * 16
    outer = 92 + 10 * np.sin(ang * 2) + (n - .5) * 30
    north = smooth(-.2, .9, np.sin(ang))           # high to the north, low by the quay
    top = 7 + 21 * north + (rd - .5) * 9 * (0.4 + north) + (n - .5) * 9
    ring = smooth(inner, inner + 5.5, r) * (1 - smooth(outer, outer + 16, r))
    floor = -5.4 + (n - .5) * 2.6 + (fine - .5) * .5
    h = floor + (top - floor) * ring
    h = h + (rd - .5) * 5 * ring * (1 - ring) * 4
    # terraces stepped into the inner cliff
    h = np.where(ring > .02, h + (fine - .5) * 1.4, h)
    # the Mouth: a flat face to the north
    m = smooth(11, 7.5, np.abs(X - 6)) * smooth(50, 56, Y) * smooth(80, 74, Y); h = h * (1 - m) + (-6) * m
    m = smooth(13.5, 8.5, np.abs(X - 6)) * smooth(38, 46, Y) * smooth(56.5, 55.5, Y); h = h * (1 - m) + np.minimum(h, -5.6) * m
    # quay terrace, landing and the sea lane to the south
    q = smooth(34, 30, np.abs(X)) * smooth(-32, -27, Y) * smooth(-2, -7, Y); h = h * (1 - q) + 4.6 * q
    s = smooth(20, 9, np.abs(X)) * smooth(-25, -31, Y); h = h * (1 - s) + np.minimum(h, -5.5) * s
    # drowned street shelf to the west
    w = smooth(-12, -16, X) * smooth(-36, -32, X) * smooth(-6, -1, Y) * smooth(33, 27, Y)
    h = h * (1 - w) + (-3.7 + (fine - .5) * .25) * w
    # headland east for the Warden's house
    e = smooth(16, 7, np.hypot(X - 47, Y - 20)); h = h * (1 - e) + (16.25 + (fine - .5) * .3) * e
    return h

def roof(w, d, h, loc, mat, rot=(0, 0, 0), over=.35, thick=.16):
    """gable, ridge along local x"""
    R = Matrix.Translation(loc) @ Euler3(rot)
    for sg in (-1, 1):
        a = math.atan2(h, d / 2); L = math.hypot(h, d / 2) + over
        o = box((w + over * 2, L, thick), (0, 0, 0), mat, bev=.03, name='roof')
        o.matrix_basis = R @ Matrix.Translation((0, sg * (d / 4 + over * .35 * math.cos(a)), h / 2 - over * .35 * math.sin(a))) @ Matrix.Rotation(-sg * a, 4, 'X')
def Euler3(rot): return Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')

@cached
def slate(tide=False):
    q = N('slate'); uv = q.add('UVMap').outputs[0]; p = q.pos()
    b = q.add('TexBrick'); b.inputs['Brick Width'].default_value = .34; b.inputs['Row Height'].default_value = .2; b.inputs['Mortar Size'].default_value = .012; b.inputs['Scale'].default_value = 1
    b.inputs['Color1'].default_value = (.5, .5, .5, 1); b.inputs['Color2'].default_value = (1.2, 1.15, 1.1, 1); b.inputs['Mortar'].default_value = (.1, .1, .1, 1); q.l.new(uv, b.inputs['Vector'])
    a = q.noise(2, 8, .7, p)
    col = q.mix(1, q.ramp(a, [(.3, (.13, .10, .085)), (.55, (.24, .165, .12)), (.75, (.33, .25, .16))]), b.outputs[0], 'MULTIPLY')
    r = .8
    if tide:
        m, z, _ = tide_mask(q); col = q.mix(q.math('MULTIPLY', m, .9), col, q.ramp(q.noise(6, 8, .7, p), [(.3, (.03, .04, .018)), (.7, (.11, .11, .05))])); r = q.math('SUBTRACT', .8, q.math('MULTIPLY', m, .4))
    return q.out(col, r, q.bump(q.math('SUBTRACT', a, b.outputs[1]), .7, .05))

def door(w, h, loc, rot, mat=None, ajar=0, studs=True, thick=.12):
    mat = mat or wood((.23, .17, .12)); M = Matrix.Translation(loc) @ Euler3(rot)
    n = max(3, int(w / .24)); r = w / 2
    for i in range(n):
        x0, x1 = -r + w * i / n, -r + w * (i + 1) / n
        z0, z1 = (h - r + math.sqrt(max(0, r * r - x * x)) for x in (x0, x1))
        o = prism([(x0 + .006, 0), (x1 - .006, 0), (x1 - .006, z1), (x0 + .006, z0)], thick, (0, 0, 0), mat, bev=.012, name='plank')
        H = Matrix.Translation((-r, 0, 0)) @ Matrix.Rotation(ajar, 4, 'Z') @ Matrix.Translation((r, 0, 0)); o.matrix_basis = M @ H
    if studs:
        for zz in (h * .2, h * .62):
            o = box((w * .94, .03, .1), (0, 0, 0), iron(), bev=.008); o.matrix_basis = M @ H @ Matrix.Translation((0, -thick / 2 - .012, zz))

def round_window(r, loc, rot, glow=None, bar=True, frame=None):
    M = Matrix.Translation(loc) @ Euler3(rot)
    o = lathe([(r * 1.32, -.18), (r * 1.32, .10), (r * 1.18, .16), (r, .10), (r, -.18)], (0, 0, 0), frame or stone(PALE, None), 40); o.matrix_basis = M @ Matrix.Rotation(math.pi / 2, 4, 'X')
    g = cyl(r * 1.02, .02, (0, 0, 0), flat((1, .62, .28), .4, 0, glow) if glow else flat((.015, .02, .025), .12)); g.matrix_basis = M @ Matrix.Translation((0, .1, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    if bar:
        b = box((r * 2.05, .07, .07), (0, 0, 0), iron(), bev=.01); b.matrix_basis = M @ Matrix.Translation((0, -.02, -.035))
        b = box((.05, .06, r * 2.05), (0, 0, 0), iron(), bev=.01); b.matrix_basis = M @ Matrix.Translation((0, 0, -r))

def house(w, d, h, loc, rot=0, tide=True, rh=None, win=2, doorx=0, base=PALE, doors=True, dshut=True, chimney=True):
    """small gabled house, door on local -y"""
    R = (0, 0, rot); M = Matrix.Translation(loc) @ Euler3(R); st = stone(base, (.8, .34), tide=tide)
    rh = rh or d * .42
    b = box((w, d, h), loc, st, R, .05, 'house')
    if doors: 
        c = prism([(px + doorx, pz - .01) for px, pz in arch_pts(1.15, 2.2)], 1.2, tuple(M @ Vector((0, -d / 2, 0))), None, R, 0, 'cutter'); cut(b, c)
        voussoirs(1.15, 2.2, .18, tuple(M @ Vector((doorx, -d / 2 - .03, 0))), stone(LIME, None, tide=tide), R, .24, 9)
        door(1.13, 2.18, tuple(M @ Vector((doorx, -d / 2 + .3, 0))), R, wood((.2, .15, .1), tide=tide), 0 if dshut else 1.2)
        box((1.5, .5, .16), tuple(M @ Vector((doorx, -d / 2 - .25, -.02))), stone(LIME, None, tide=tide), R)
    for g in (-1, 1):
        prism([(-d / 2, 0), (d / 2, 0), (0, rh)], .35, tuple(M @ Vector((g * (w / 2 - .18), 0, h - .01))), st, (0, 0, rot + math.pi / 2), .03)
    roof(w, d, rh, (loc[0], loc[1], loc[2] + h), slate(tide), R)
    xs = [x for x in np.linspace(-w / 2 + .9, w / 2 - .9, win + 1) if not doors or abs(x - doorx) > 1.1]
    for x in xs: round_window(.33, tuple(M @ Vector((x, -d / 2 - .02, h * .62))), R, frame=stone(LIME, None, tide=tide))
    if chimney: box((.55, .55, rh + .9), tuple(M @ Vector((w / 2 - .5, d * .12, h))), st, R)

def columned_dome(loc, r, h, mat_stone, cap, n=8, open_=True):
    cyl(r * 1.12, .35, loc, mat_stone)
    for i in range(n):
        a = 2 * math.pi * i / n + .2; p = (loc[0] + r * .88 * math.cos(a), loc[1] + r * .88 * math.sin(a), loc[2] + .35)
        lathe([(.24, 0), (.24, .1), (.16, .18), (.145, h * .5), (.15, h - .3), (.24, h - .16), (.24, h)], p, mat_stone, 20)
    z = loc[2] + .35 + h
    lathe([(r * .74, 0), (r * 1.08, 0), (r * 1.12, .12), (r * 1.12, .3), (r * 1.02, .36), (r * .74, .36), (r * .74, 0)], (loc[0], loc[1], z), mat_stone, 48)
    pr = [(r * 1.0 * math.cos(a), .36 + r * .82 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 14)]
    lathe(pr, (loc[0], loc[1], z), cap, 48); tube([(loc[0], loc[1], z + r * .8 + .3), (loc[0], loc[1], z + r * .8 + 1.3)], .035, bronze()); return z

def bell(loc, r, mat=None):
    p = [(r, 0), (r * 1.02, r * .06), (r * .9, r * .22), (r * .74, r * .55), (r * .66, r * 1.0), (r * .6, r * 1.3), (r * .42, r * 1.48), (0, r * 1.54)]
    lathe([(r * .9, .03 * r), *p], loc, mat or bronze(.35, .3), 48); tube([(loc[0], loc[1], loc[2] + r * 1.5), (loc[0], loc[1], loc[2] + r * 1.95)], r * .08, iron())
    tube([(loc[0], loc[1], loc[2] + r * 1.2), (loc[0], loc[1], loc[2] - r * .06)], r * .045, iron()); s = lathe([(0, 0), (r * .1, r * .04), (r * .13, r * .12), (r * .1, r * .2), (0, r * .24)], (loc[0], loc[1], loc[2] - r * .12), iron(), 20)

def belfry(loc):
    x, y, z = loc; st = stone(PALE, (.95, .42)); s2 = stone(LIME, None)
    lathe([(2.9, 0), (2.9, .5), (2.62, .7), (2.35, 9.6), (2.35, 9.7)], loc, st, 64)
    for zz, r in ((5.0, 2.52), (9.5, 2.55)): lathe([(r - .2, 0), (r + .1, 0), (r + .16, .1), (r + .1, .24), (r - .2, .28)], (x, y, z + zz), s2, 64)
    columned_dome((x, y, z + 9.75), 2.35, 3.1, s2, bronze(.95, .5), 8)
    bell((x - .75, y, z + 11.1), .72); bell((x + .95, y, z + 11.6), .46)
    tube([(x - 2, y, z + 13.0), (x + 2, y, z + 13.0)], .09, wood())
    # door faces west (toward the square)
    a = math.radians(200); d = (math.cos(a), math.sin(a)); R = (0, 0, a + math.pi / 2)
    voussoirs(1.25, 2.4, .5, (x + 2.72 * d[0], y + 2.72 * d[1], z), s2, R, .28, 9); door(1.23, 2.38, (x + 2.72 * d[0], y + 2.72 * d[1], z), R)
    for k, zz in enumerate((3.6, 7.2)): round_window(.36, (x + 2.62 * d[0], y + 2.62 * d[1], z + zz), R)

def sky_ring(loc, s=1.0, rot=0):
    """the sun's path carved as a great ring standing across a waterline slab"""
    x, y, z = loc; b = bronze(.5, .35); st = stone(LIME, None)
    lathe([(1.9, 0), (1.9, .18), (1.7, .2), (1.7, .4), (1.45, .42), (0, .42)], loc, st, 48)
    n = 72; R = 1.35 * s; c = Vector((x, y, z + .42 + R * .98))
    tube([(c.x + R * math.cos(2 * math.pi * i / n) * math.cos(rot), c.y + R * math.cos(2 * math.pi * i / n) * math.sin(rot), c.z + R * math.sin(2 * math.pi * i / n)) for i in range(n)], .07, b, cyclic=True)
    box((R * 2.5, .28, .09), (c.x, c.y, c.z - .045), st, (0, 0, rot), .02)
    for a in (0, 90, 180, 270):
        p = (c.x + R * math.cos(math.radians(a)) * math.cos(rot), c.y + R * math.cos(math.radians(a)) * math.sin(rot), c.z + R * math.sin(math.radians(a)) - .17); lathe([(0, 0), (.12, .03), (.17, .17), (.12, .31), (0, .34)], p, bronze(.1, .2, (.75, .5, .18)), 24)

def rail(pts, h=.95, mat=None, step=1.6):
    mat = mat or iron()
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); n = max(1, int((b - a).length / step))
        for i in range(n + 1):
            p = a.lerp(b, i / n); tube([tuple(p), (p.x, p.y, p.z + h)], .028, mat)
        for hh in (h, h * .52):
            # chains sag between posts
            for i in range(n):
                p, q = a.lerp(b, i / n), a.lerp(b, (i + 1) / n); tube([(p.x + (q.x - p.x) * t, p.y + (q.y - p.y) * t, p.z + (q.z - p.z) * t + hh - .16 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 7)], .014, mat)

def skiff(loc, rot=0, s=1.0, roll=0, mast=False, oars=True):
    """clinker boat"""
    M = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(roll, 4, 'X') @ Matrix.Scale(s, 4); w = wood((.27, .19, .12), 'X')
    L, W, H = 4.4, .82, .62; nx, nr = 22, 9; v, f = [], []
    for i in range(nx + 1):
        t = i / nx * 2 - 1; k = max(0, 1 - abs(t) ** 2.4) ** .62; sheer = .26 * t * t
        for j in range(nr + 1):
            a = j / nr * 2 - 1; v.append((t * L / 2 * (1 + .04 * abs(a)), W * k * math.copysign(abs(a) ** .55, a), H * (abs(a) ** 1.7) + sheer * abs(a) - .0 + (1 - k) * .10))
    for i in range(nx):
        for j in range(nr): a = i * (nr + 1) + j; f.append((a, a + 1, a + nr + 2, a + nr + 1))
    me = bpy.data.meshes.new('hull'); me.from_pydata(v, [], f); me.update(); o = link(me, 'hull', w, smooth=True); o.matrix_basis = M
    m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .045
    for x in (-1.1, .15, 1.25): b = box((.26, 1.38, .04), (0, 0, 0), w, bev=.01); b.matrix_basis = M @ Matrix.Translation((x, 0, .38))
    for g in (-1, 1):
        pts = [M @ Vector((t * L / 2 * 1.04, g * W * max(0, 1 - abs(t) ** 2.4) ** .62, H + .26 * t * t + (1 - max(0, 1 - abs(t) ** 2.4) ** .62) * .10)) for t in np.linspace(-.98, .98, 25)]; tube([tuple(p) for p in pts], .035 * s, wood((.2, .14, .09), 'X'))
        if oars: tube([tuple(M @ Vector((-1.5, g * .3, .47))), tuple(M @ Vector((1.35, g * .22, .47)))], .025 * s, wood((.4, .3, .2), 'X'))
    if mast: tube([tuple(M @ Vector((.5, 0, .1))), tuple(M @ Vector((.5, 0, 3.4)))], .05 * s, w)

def mouth(open_=0.0):
    """the sea gate: a half circle that the still water completes"""
    x, y = 6, 55.6; st = stone(PALE, None); R = 7.0
    w = box((31, 3, 34), (x, y + 1.6, -8), stone(LIME, (2.2, .9)), bev=.05, name='mouthwall')
    c = prism([(px, pz) for px, pz in [(R * math.cos(a), R * math.sin(a)) for a in np.linspace(0, math.pi, 40)]], 12, (x, y, .12), None, bev=0, name='cutter'); cut(w, c)
    n = 21
    for i in range(n):
        a0, a1 = math.pi * i / n + .004, math.pi * (i + 1) / n - .004; t = 1.25 * (1.18 if i == n // 2 else 1)
        prism([(R * math.cos(a0), R * math.sin(a0)), ((R + t) * math.cos(a0), (R + t) * math.sin(a0)), ((R + t) * math.cos(a1), (R + t) * math.sin(a1)), (R * math.cos(a1), R * math.sin(a1))], .9, (x, y - .1, .12), st, bev=.05)
    sl = G.Slab(13, 4, 60, 9); sl.glyph(2.2, 2, 'water', 'up', 1.35, .12); sl.glyph(10.8, 2, 'water', 'down', 1.35, .12); sl.hollow(6.5, 2, 1.05)
    G.carved(sl, 18, (x, y - .02, 12.2), base=(.60, .53, .42), depth=.16, thick=0, edge=.3, ink=(.10, .12, .12))
    box((26, 1.2, 1.1), (x, y, 18.6), st, bev=.12); box((28, 1.6, .5), (x, y, 19.7), st, bev=.1)
    for sx in (-1, 1): box((2.0, 1.6, 27), (x + sx * 13.4, y + .1, -8), stone(PALE, (1.6, .7)), bev=.12)
    b = bronze(.8, .42); g2 = bronze(.35, .3)
    for sg in (-1, 1):
        pts = [(R * math.cos(a), R * math.sin(a)) for a in np.linspace(0, math.pi / 2, 24)] + [(0, 0)]
        o = prism([(sg * px, pz) for px, pz in pts], .4, (0, 0, 0), b, bev=0, name='leaf')
        H = Matrix.Translation((x + sg * R, y + .7, .12)) @ Matrix.Rotation(-sg * open_, 4, 'Z') @ Matrix.Translation((-sg * R, 0, 0)); o.matrix_basis = H
        for k in (2.3, 4.6, 6.7):
            t = tube([(sg * k * math.cos(a), -.24, k * math.sin(a) + .05) for a in np.linspace(0, math.pi / 2, 20)], .09, g2); t.matrix_basis = H
        for a in (22, 45, 68): t = tube([(0, -.24, 0), (sg * 6.7 * math.cos(math.radians(a)), -.24, 6.7 * math.sin(math.radians(a)))], .07, g2); t.matrix_basis = H
    box((17, 2.2, .7), (x, y - 1.0, -.56), stone(PALE, (1.6, .7)), bev=.06)   # threshold, a hand above slack water
    return x, y

def terrain(res=1.0):
    k = int(420 * res)
    me = bpy.data.meshes.new('bed'); s = 2600; me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); me.update(); link(me, 'bed', rock(), (0, 0, -7.9))
    heightfield(land, -125, 125, -110, 150, k, k, rock(), 'land')

def rocks(n, area_, mat, seed=1, smin=.2, smax=1.2, zf=None):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.uniform(area_[0], area_[1]), rnd.uniform(area_[2], area_[3]); z = float(land(np.array([[x]]), np.array([[y]]))[0, 0]) if zf is None else zf
        s = rnd.uniform(smin, smax) * rnd.uniform(.5, 1); me = bpy.data.meshes.new('r'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts: v.co *= 1 + .45 * (mnoise.noise(v.co * 1.4 + Vector((i, 0, 0)))) + .15 * mnoise.noise(v.co * 4 + Vector((0, i, 0)))
        bm.to_mesh(me); bm.free(); o = link(me, 'r', mat, (x, y, z), (rnd.random() * 6, rnd.random() * 6, rnd.random() * 6), True); o.scale = (s, s * rnd.uniform(.6, 1.2), s * rnd.uniform(.5, .9))

PATHS = [((-3.2, -19.2), (0, -27)), ((-3.2, -19.2), (-13.5, -17.5)), ((-3.2, -19.2), (14.9, -16.4)), ((-3.2, -19.2), (.4, -8.5)), ((-3.2, -19.2), (-18.5, -9.8)), ((-3.2, -19.2), (20.5, -9.4)), ((.2, -7.6), (-21.4, -7.9)), ((21.5, -8.6), (25.4, -11)), ((21.5, -8.6), (29, -7.4)), ((0, -26.5), (0, -50))]
def worn(x, y):
    """floors dip where people walked"""
    d = 9.0
    for (ax, ay), (bx, by) in PATHS: L2 = (bx - ax) ** 2 + (by - ay) ** 2; t = min(1, max(0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L2)); d = min(d, math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
    return -.085 * math.exp(-(d / .75) ** 2)
SEAMS = []
def quay():
    st = stone(LIME, (1.3, .52)); cop = laid(PALE, True); Z = QZ + .06
    box((58, 20.4, 11.6), (0, -16.5, QZ - 12), st, bev=.05, name='terrace')
    rnd = random.Random(8); x = -29
    while x < 29:   # edge stones over the basin, some slipped, some gone
        w = rnd.uniform(.9, 2.2)
        if rnd.random() > .05: box((w - .03, .85, .42), (x + w / 2, -6.3 + rnd.uniform(-.04, .05), QZ - .16 + rnd.uniform(-.05, .02)), cop, (rnd.gauss(0, .014), rnd.gauss(0, .012), rnd.gauss(0, .012)), .06)
        x += w
    SEAMS.extend(paved(-28.6, 28.6, -26.6, -6.7, Z, seed=4, dip=worn, keep=lambda x, y: not (abs(x + 17) < 3.4 and abs(y + 17.5) < 3.9) and math.hypot(x - 17.5, y + 15.5) > 2.5 and not (x > 25.6 and abs(y + 11) < 4.4) and math.hypot(x + 8.4, y + 21.7) > 1.7 and math.hypot(x - 8.8, y + 21.2) > 1.6))
    W = lambda x, y, z=QZ, r=0.0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Rotation(-.012, 4, 'X')
    wall(W(0, -27.4), 20, 5.2, [(0, 0, 2.65, 4.05)], 1.4, 3, bh=.5, bw=(.6, 1.7), miss=.008); voussoirs(2.6, 4.0, 1.75, (0, -27.4, QZ), laid(LIME, True), t=.5, n=13)
    for sx in (-1, 1): wall(W(sx * 17.2, -27.4), 14.6, 2.7, (), 1.1, 11 + sx, bh=.46, bw=(.6, 1.5), miss=.014)
    for x0, x1, z, d in ((-10.3, 10.3, QZ + 5.16, 1.75), (-24.4, -10.2, QZ + 2.64, 1.3), (10.2, 24.4, QZ + 2.64, 1.3)):
        x = x0
        while x < x1:
            w = min(rnd.uniform(.8, 1.9), x1 - x + .05)
            if rnd.random() > .09: box((w - .02, d * rnd.uniform(.94, 1.04), .30 * rnd.uniform(.8, 1.1)), (x + w / 2, -27.4 + rnd.gauss(0, .03), z + rnd.uniform(-.05, .02)), cop, (rnd.gauss(0, .012), rnd.gauss(0, .014), rnd.gauss(0, .014)), .06)
            x += w
    # the face the sea works at
    box((57.6, 1.25, 11.98), (0, -27.25, QZ - 12), dark(), bev=0)
    F = Matrix.Translation((0, -27.95, 0)); masonry(flat_face(F, 0, .07, 21), lambda z: (-29, 29), 5.1, [(5.4, 2.4, 1.6, 1.6)], 22, .62, (.8, 2.2), laid(LIME, True), .35, .03, z0=-1.5)
def landing():
    cop = laid(LIME, True); rnd = random.Random(3)
    for i in range(5): 
        x = -1.75
        while x < 1.7: w = min(rnd.uniform(.6, 1.4), 1.75 - x); box((w - .015, .52, .3), (x + w / 2, -30.2 + i * .42 + .1 + rnd.uniform(-.02, .02), 4.42 + (i + 1) * .16 - .3 - .035 * math.exp(-((x + w / 2) / .6) ** 2) + rnd.uniform(-.012, .008)), cop, (rnd.gauss(0, .01), rnd.gauss(0, .014), rnd.gauss(0, .01)), .05); x += w
    box((5.2, 20, 8.6), (0, -40.2, 4.42 - 9), stone(LIME, (1.3, .52)), bev=.06, name='jetty')
    SEAMS.extend(paved(-2.85, 2.85, -50.4, -30.4, 4.52, 1.15, 12, rough=1.25, dip=worn))
    for sx in (-1, 1):
        rnd = random.Random(5 + sx); y = -31
        while y > -50:
            L = rnd.uniform(.9, 1.9)
            if rnd.random() > .06: box((.50, L - .03, .42), (sx * 2.72 + rnd.gauss(0, .03), y - L / 2, 4.20 + rnd.uniform(-.06, .03)), cop, (rnd.gauss(0, .016), rnd.gauss(0, .03), rnd.gauss(0, .02)), .07)
            y -= L
        F = Matrix.Translation((sx * 2.68, -40.7, 0)) @ Matrix.Rotation(sx * math.pi / 2, 4, 'Z'); masonry(flat_face(F, 0, .06, 31 + sx), lambda z: (-9.9, 9.9), 4.3, (), 33 + sx, .6, (.8, 2.0), cop, .3, .03, z0=1.0)
    for i in range(5):
        for sx in (-1, 1): M = Matrix.Translation((sx * 2.45, -33 - i * 3.6, 4.5)) @ Matrix.Rotation(rnd.gauss(0, .05), 4, 'X'); ob = [lathe([(.17, 0), (.15, .1), (.13, .45), (.21, .56), (.22, .66), (.14, .72), (0, .73)], (0, 0, 0), iron(), 24)]; at(M, ob); split_round(.20, M @ Matrix.Translation((0, 0, .60)), bronze(.3, .3), .02)

def countinghouse():
    x, y, z = -17, -17.5, QZ; st = stone(PALE, (1.05, .42)); cop = stone(LIME, None)
    b = box((7, 8, 5.4), (x, y, z), st, bev=.06); R = (0, 0, math.pi / 2)
    c = prism([(p[0], p[1] - .01) for p in arch_pts(1.6, 3.0)], 2, (x + 3.5, y, z), None, R, 0); cut(b, c)
    voussoirs(1.6, 3.0, .35, (x + 3.55, y, z), cop, R, .34, 11); door(1.58, 2.98, (x + 3.2, y, z), R, ajar=0)
    for dy in (-2.6, 2.6): round_window(.55, (x + 3.52, y + dy, z + 2.7), R)
    lathe([(3.0, 0), (3.0, .5), (2.8, .6)] + [(2.8 * math.cos(a), .6 + 2.4 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 14)], (x, y, z + 5.4), bronze(.95, .5), 64)
    box((7.5, 8.5, .35), (x, y, z + 5.3), cop, bev=.08); tube([(x, y, z + 8.2), (x, y, z + 9.6)], .05, bronze())
    # hanging balance sign
    tube([(x + 3.6, y - 1.6, z + 3.7), (x + 4.7, y - 1.6, z + 3.7)], .035, iron()); tube([(x + 4.5, y - 2.0, z + 3.35), (x + 4.5, y - 1.2, z + 3.35)], .03, bronze()); tube([(x + 4.5, y - 1.6, z + 3.7), (x + 4.5, y - 1.6, z + 3.3)], .015, iron())
    for g in (-1, 1): lathe([(0, 0), (.13, .03), (.17, .08)], (x + 4.5, y - 1.6 + g * .4, z + 2.95), bronze()); tube([(x + 4.5, y - 1.6 + g * .4, z + 3.35), (x + 4.5, y - 1.6 + g * .4, z + 2.97)], .008, iron())

def engine(loc, lever=1):
    """the tide engine's pedestal: a slotted bronze quadrant and one long lever"""
    x, y, z = loc; s2 = stone(LIME, None); b = bronze(.3, .3); cyl(.62, .25, loc, s2); box((.62, .8, .95), (x, y, z + .2), s2, bev=.04)
    q = prism([(.62 * math.cos(t), .62 * math.sin(t)) for t in np.linspace(math.radians(-62), math.radians(62), 24)] + [(.0, -.12), (.0, .12)], .12, (x - .02, y - .0, z + 1.35), b, bev=.01); 
    q.matrix_basis = Matrix.Translation((x + .2, y, z + 1.45)) @ Matrix.Rotation(math.pi, 4, 'Z')
    a = math.pi - math.radians(48 * lever); tube([(x + .2, y - .1, z + 1.45), (x + .2 + 1.05 * math.cos(a), y - .1, z + 1.45 + 1.05 * math.sin(a))], .028, iron()); lathe([(0, 0), (.05, .02), (.06, .08), (.05, .14), (0, .16)], (x + .2 + 1.05 * math.cos(a), y - .1, z + 1.40 + 1.05 * math.sin(a)), wood(), 20)

def sluice(lever='up'):
    """domed engine house on the terrace edge, wheel and chains over the water"""
    x, y, z = 3.5, -8.4, QZ; s2 = stone(LIME, None); b = bronze(.55, .35)
    columned_dome((x, y, z), 2.3, 2.9, s2, bronze(.95, .5), 8)
    W = (x, y + 2.9, z + .6)
    for k in (-.18, .18):
        tube([(x + k, W[1] + 1.7 * math.cos(a), W[2] + 1.7 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, False)], .07, b, cyclic=True)
    for i in range(8):
        a = math.pi * i / 4; tube([(x, W[1], W[2]), (x, W[1] + 1.7 * math.cos(a), W[2] + 1.7 * math.sin(a))], .05, b)
    tube([(x - 1, W[1], W[2]), (x + 1, W[1], W[2])], .12, iron())
    for k in (-.18, .18): tube([(x + k, W[1] + 1.7, W[2]), (x + k, W[1] + 1.75, -8)], .035, iron())
    engine((x, y, z + .35))

def boat_house_door():
    # low arched door in the east wall, leads down to the boat stair
    st = stone(PALE, (1.05, .42)); cop = stone(LIME, None); x, y = 25.5, -11
    b = box((6, 9, 4.4), (x + 3, y, QZ), st, bev=.06); R = (0, 0, -math.pi / 2); c = prism([(p[0], p[1] - .01) for p in arch_pts(2.0, 3.0)], 2, (x, y, QZ), None, R, 0); cut(b, c)
    voussoirs(2.0, 3.0, .35, (x - .05, y, QZ), cop, R, .36, 11); door(1.98, 2.98, (x + .35, y, QZ), R, ajar=0)
    box((6.4, 9.4, .3), (x + 3, y, QZ + 4.3), cop, bev=.07)

def town(school=True):
    """the lower town on its shelf, west of the quay"""
    z = -3.7
    house(5.2, 4.4, 3.2, (-31.5, 3.5, z), math.pi / 2 + .05, dshut=True)
    house(4.6, 4.2, 3.0, (-31.8, 10.2, z), math.pi / 2 - .04, dshut=False)
    house(5.0, 4.6, 3.5, (-18.2, 11.2, z), -math.pi / 2 + .06, dshut=True)
    house(4.4, 4.0, 2.9, (-17.6, 18.0, z), -math.pi / 2 - .03, dshut=True)
    # school: taller, its bell cote stands clear at flood
    x, y = -25, 26.5; st = stone(PALE, (1.0, .42)); cop = stone(LIME, None)
    b = box((8.4, 6, 5.0), (x, y, z), st, bev=.06); c = prism([(p[0], p[1] - .01) for p in arch_pts(1.7, 2.9)], 2, (x, y - 3, z), None, bev=0); cut(b, c)
    voussoirs(1.7, 2.9, .3, (x, y - 3.05, z), cop, t=.34, n=11); door(1.68, 2.88, (x, y - 2.75, z), (0, 0, 0), wood((.2, .15, .1), tide=True), ajar=1.0)
    for dx in (-2.7, 2.7): round_window(.6, (x + dx, y - 3.02, z + 2.6), (0, 0, 0), frame=cop)
    for g in (-1, 1): prism([(-3, 0), (3, 0), (0, 3.3)], .4, (x + g * 4.0, y, z + 5), st, (0, 0, math.pi / 2), .03)
    roof(8.4, 6, 3.3, (x, y, z + 5.0), slate(True)); 
    box((1.5, 1.5, 5.6), (x, y - 1.6, z + 5), st, bev=.04); 
    for sx in (-1, 1): box((.3, 1.4, 1.5), (x + sx * .6, y - 1.6, z + 10.6), cop)
    prism([(-1, 0), (1, 0), (0, .95)], 1.7, (x, y - 1.6, z + 12.1), slate(False), bev=.03); bell((x, y - 1.6, z + 10.95), .34)
    pav = stone((.50, .45, .37), (1.1, .8), .02)
    box((9, 32, .3), (-25, 10, z - .30), pav, bev=.03)

def lower_stairs():
    cop = stone(LIME, None); st = stone(LIME, (1.3, .52))
    # from the quay's west end down to the street
    steps(3.4, 26, -.0 + .3385, .42, (-22, 4.6, -3.6), laid(LIME, True), (0, 0, math.pi), wear=.06)
    box((.6, 12, 9.5), (-19.9, -.8, -5), st, bev=.05)

def warden_house():
    x, y, z = 47, 20, 17.0; st = stone(PALE, (1.05, .42)); cop = stone(LIME, None); R = (0, 0, -math.pi / 2 + .35)
    lathe([(4.2, 0), (4.2, .5), (4.0, .6), (3.9, 5.2), (4.3, 5.3), (4.3, 5.7), (3.9, 5.8)], (x, y, z - .3), st, 64); lathe([(4.0 * math.cos(a), 3.2 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 16)], (x, y, z + 5.4), bronze(.95, .5), 64)
    box((7, 5, 3.4), (x + 4.5, y + 2, z - .2), st, (0, 0, .35), .06); roof(7, 5, 2, (x + 4.5, y + 2, z + 3.2), slate(False), (0, 0, .35))
    for a in (130, 165, 195, 300): aa = math.radians(a); round_window(.6, (x + 4.0 * math.cos(aa), y + 4.0 * math.sin(aa), z + 3.1), (0, 0, aa + math.pi / 2), glow=2.2 if a in (195,) else None)
    tube([(x, y, z + 8.4), (x, y, z + 10.4)], .05, bronze())
    # path wall down toward the quay
    pts = [(28, -8, 5.2), (34, -4, 8), (39, 3, 11.5), (43, 10, 15), (44, 14.5, 16.8)]
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); L = (b - a).length; n = int(L / .55); rot = math.atan2(b.y - a.y, b.x - a.x) - math.pi / 2
        for i in range(n): p = a.lerp(b, i / n); box((2.2, .75, 1.6), (p.x, p.y, p.z - 1.5), cop, (0, 0, rot), .04, 'st')

def tablet(key, width, loc, rot=0, ppu=60, base=(.50, .43, .335), tide=False, thick=.12, depth=None, tilt=0, back=False, **k):
    sl = G.from_inscr(key, ppu); d = depth or width / sl.w * .09
    return G.carved(sl, width, loc, (tilt, 0, rot), base=base, depth=d, thick=thick, edge=width * .012, tide=tide, **k)

def dial(r, loc, rot, hands=2):
    """27 hour dial, top mark hacked away"""
    had = set(bpy.data.objects)
    M = Matrix.Translation(loc) @ Euler3(rot); b = bronze(.35, .3)
    def put(o): o.matrix_basis = M @ o.matrix_basis; return o
    o = lathe([(0, 0), (r, 0), (r, .05), (r * .94, .09), (r * .74, .07), (0, .07)], (0, 0, 0), b, 72); o.matrix_basis = M @ Matrix.Rotation(math.pi / 2, 4, 'X')
    for i in range(-13, 14):
        a = 2 * math.pi * i / 27; mk = put(box((.035 * r, .03, .16 * r), (0, 0, 0), flat((.86, .80, .66), .8), bev=0)) if i else None
        if mk: mk.matrix_basis = M @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation((0, -.1, r * .76))
    for i in range(hands):
        a = (2.2, -1.1)[i]; h = box((.07 * r, .03, (.72, .55)[i] * r), (0, 0, 0), flat((.05, .042, .036), .6), bev=.005); h.matrix_basis = M @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation((0, -.13 - i * .03, -.08 * r))
    for o in set(bpy.data.objects) - had: o['keep'] = 1   # its marks are there to be counted

def signs():
    st = stone(LIME, None)
    # creed stele on the jetty
    tablet('creed', 1.75, (-1.75, -35.2, 4.75), -.12, 70, thick=.32); box((2.1, .7, .3), (-1.75, -35.0, 4.5), st, (0, 0, -.12), .05)
    # tide staff standing in the basin, marks at true level
    tablet('staff', 3.75, (-8.5, 7.2, -6.25), .0, 46, tide=True, thick=1.5, depth=.11); box((4.5, 2.6, .6), (-8.5, 8.0, 6.2), st, bev=.1); prism([(-2, 0), (2, 0), (0, 1.3)], 2.2, (-8.5, 8.0, 6.8), st, bev=.05)
    # the sun's path
    tablet('skyring', 1.35, (1.15, -20.35, QZ + .42), -.75, 70, tilt=-.5)
    tablet('boatdoor', 2.0, (25.26, -8.55, QZ + 1.45), -math.pi / 2, 70, thick=.3)
    # the street
    box((.5, 3.95, 3.5), (-20.0, 6.75, -3.7), stone(LIME, (1.1, .42)), bev=.05); box((.8, 4.2, .3), (-20.0, 6.75, -.2), st, bev=.05)
    tablet('mural', 3.7, (-20.28, 6.75, -2.55), -math.pi / 2, 60, tide=True)
    for k, x, y, r in (('shut', -29.25, 3.5, math.pi / 2), ('open', -29.66, 10.2, math.pi / 2), ('shut', -20.56, 11.2, -math.pi / 2), ('shut', -19.66, 18.0, -math.pi / 2)):
        tablet(k, 1.05, (x, y, -3.7 + 2.42), r, 60, tide=True, thick=.06)
    weed = N('weed'); wm = weed.out(weed.ramp(weed.noise(4, 5, .6), [(.3, (.05, .06, .015)), (.7, (.17, .15, .04))]), .45)
    rnd = random.Random(8)
    for i in range(70):
        x, y = rnd.uniform(-29, -20.6), rnd.uniform(-3, 23); 
        if abs(x + 24.6) < 1.3 and abs(y - 7) < 2: continue
        for k in range(5): a = rnd.random() * 6.3; l = rnd.uniform(.25, .7); tube([(x + math.cos(a) * l * s + math.sin(s * 5) * .05, y + math.sin(a) * l * s, -3.67 + .05 * math.sin(s * 3.1)) for s in np.linspace(0, 1, 6)], .022, wm)
    skiff((-28.2, 16.0, -3.55), .9, roll=.5, oars=False)
    for x, y in ((-23.3, 10.4), (-26.4, 13.2)): lathe([(.3, 0), (.36, .3), (.33, .62), (.3, .64)], (x, y, -3.6), wood((.2, .14, .09), tide=True), 20, (1.45, 0, x))
    lathe([(.17, 0), (.17, .2), (.09, .3), (.075, 2.5), (.16, 2.6)], (-22.3, 9.4, -3.65), iron(), 24); lathe([(.0, 0), (.2, .05), (.26, .3), (.2, .5), (.0, .62)], (-22.3, 9.4, -1.05), flat((.03, .05, .05), .1), 20)
    # the Warden's door
    x, y, z = 47, 20, 16.7; a = math.radians(230); d = Vector((math.cos(a), math.sin(a), 0)); R = a + math.pi / 2; t = Vector((-math.sin(a), math.cos(a), 0)); c = Vector((x, y, z))
    pv = stone((.60, .54, .44), (1.1, .8), .02)
    for j in range(7):
        for m in (-1, 0, 1): q = c + d * (4.9 + j * .72) + t * m * 1.0; box((.96, .69, .5), (q.x, q.y, z - .33 + .02 * ((j * 7 + m) % 3)), pv, (0, 0, R), .04)
    p = c + d * 4.0; voussoirs(1.3, 2.5, .7, tuple(p), st, (0, 0, R), .3, 9); door(1.28, 2.48, tuple(p + d * .06), (0, 0, R)); box((2, 1.3, .3), tuple(p + d * .7 + Vector((0, 0, -.1))), st, (0, 0, R), .04)
    CLEAR.append((p + d * .3 + Vector((0, 0, 3.2)), 1.0)); tablet('wardendoor', 1.7, tuple(p + d * .3 + Vector((0, 0, 2.95))), R, 60)
    a2 = a + .5; d2 = Vector((math.cos(a2), math.sin(a2), 0)); dial(.62, tuple(c + d2 * 4.25 + Vector((0, 0, 1.75))), (0, 0, a2 + math.pi / 2))
    # the creed beside the Mouth with three empty sockets
    box((5.4, 3.2, .7), (-5.15, 53.9, -.56), stone(PALE, (1.6, .7)), bev=.06)
    box((3.0, .7, 3.4), (-4.4, 55.7, .1), st, bev=.06); tablet('mouthcreed', 2.5, (-4.4, 55.3, 1.75), 0, 64)
    for i in range(3): 
        o = lathe([(.36, -.02), (.36, .06), (.3, .08), (.27, .03), (.0, .02)], (0, 0, 0), bronze(.3, .3), 32); o.matrix_basis = Matrix.Translation((-4.4 + (i - 1) * .81, 55.33, 1.22)) @ Matrix.Rotation(math.pi / 2, 4, 'X')

_grid = None
def ground(x, y):
    global _grid
    if _grid is None: _grid = land(*np.meshgrid(np.linspace(-125, 125, 1001), np.linspace(-110, 150, 1041)))
    i, j = min(1000, max(0, round((x + 125) * 4))), min(1040, max(0, round((y + 110) * 4))); return float(_grid[j, i])
def hill(x, y, w, d, h, rot, kind='gable', seed=0):
    """old houses climbing the inner cliff, each on its own footing"""
    for _ in range(14):
        if ground(x, y) > 7: break
        x += 1.2 * (1 if x > 0 else -1)
    else: return
    z = ground(x, y); b = [(.60, .52, .41), (.52, .44, .34), (.64, .54, .40), (.47, .40, .32)][seed % 4]; st = laid(b, False); R = (0, 0, rot); M = Matrix.Translation((x, y, z)) @ Euler3(R)
    box((w + .3, d + .3, 6), (x, y, z - 5.2), stone(LIME, (1.3, .52)), R, .05)
    if kind == 'tower':
        r = w / 2; cam_tower((x, y, z), w * 1.12, h, rot, seed, .35, .05, laid(b, False), (), (0, 0), .4); limpet(r * 1.15, r * 1.05, (x, y, z + h), seed, 5, .06)
        for k in range(3): aa = rot + k * 2.1; cam_window(.26, (x + (r * .98 - .05 * h * (.4 + .18 * k)) * math.cos(aa), y + (r * .98 - .05 * h * (.4 + .18 * k)) * math.sin(aa), z + h * (.4 + .18 * k)), (0, 0, aa + math.pi / 2))
    else:
        house(w, d, h, (x, y, z), rot, False, None, 2, base=b, chimney=seed % 3 != 1)
        if kind == 'ruin': rubble((M @ Vector((0, -d / 2 - 1, 0)))[:], 1.4, 24, st, seed, .3)
        if kind == 'loft': box((w * .5, d * .8, h * .8), tuple(M @ Vector((-w * .2, 0, h))), plaster((.55, .42, .29)), R, .04); roof(w * .5, d * .8, 1.0, tuple(M @ Vector((-w * .2, 0, h * 1.8))), slate(), R)
        o = box((w * .5, .9, .07), (0, 0, 0), wood((.26, .19, .12), 'X')); o.matrix_basis = M @ Matrix.Translation((w * .15, -d / 2 - .4, h * .55))
        for sx in (-.1, .4): tube([tuple(M @ Vector((w * sx, -d / 2 - .8, h * .55 - 1.6))), tuple(M @ Vector((w * sx, -d / 2 - .8, h * .55 + .9)))], .035, wood())
def quay_life():
    Z = QZ + .06; cop = stone(PALE, None); W = lambda x, y, z=Z, r=0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z')
    # south wall, inner face at y = -26.7: stalls under old sails, repairs, and one place where the stone has come away
    canopy([(-15.0, -26.6, Z + 2.5), (-10.6, -26.6, Z + 2.55), (-10.7, -23.9, Z + 2.05), (-14.9, -23.7, Z + 1.95)], .22, (.47, .38, .26), 4, 1, (2, 3))
    def stall():
        table_(3.4, .8, .8, (-7.2, -25.1, Z)); [basket((-8.3 + i * .72, -25.1 + .06 * (i % 2), Z + .8), .25, .24, f, i) for i, f in enumerate(('fish', (.35, .30, .24), 'fish', (.30, .16, .09)))]
        for i, (x, y, s) in enumerate(((-9.6, -25.6, 1.1), (-9.2, -25.1, .8), (-9.9, -24.8, .9), (-4.6, -26.1, 1.25), (-4.2, -25.7, .85))): pot((x, y, Z), s, (.44, .25, .15) if i % 2 else (.52, .42, .28))
        crate((-5.2, -24.3, Z), rot=.3); crate((-5.25, -24.35, Z + .4), (.5, .4, .32), .7, True); barrel((-10.6, -25.9, Z)); barrel((-11.3, -25.5, Z), .27, .78); line((-9.6, -24.1, Z + 2.0), (-4.7, -24.2, Z + 2.1), 'fish', 13, 2)
    group(Matrix.Translation((-5.3, 0, 0)), stall)
    canopy([(4.4, -26.6, Z + 3.1), (9.2, -26.6, Z + 2.8), (9.4, -24.2, Z + 2.1), (4.6, -24.0, Z + 2.3)], .2, (.40, .20, .13), 3, 4, (2, 3)); skiff((7.0, -25.3, Z + .55), .06, .8, math.pi * .97, oars=False)
    for x in (5.9, 8.1): box((.5, .9, .5), (x, -25.3, Z), wood((.27, .2, .13)))
    for i in range(6): tube([(4.3 + .13 * i, -26.6, Z + 2.4), (4.15 + .16 * i, -25.9 + .05 * i, Z)], .024, wood((.35, .26, .16)))
    ribs(W(12.2, -26.88, Z + .15, math.pi), 2.6, 1.9, 3); rubble((12.2, -26.2, Z), 1.3, 46, cop, 7, .24); props_wall(W(14.6, -26.86, Z, math.pi)); lean((-12.4, -26.75, Z), 6, 2.9, math.pi, 3)
    patch(W(2.9, -26.70, Z + 1.0, math.pi), 1.4, 1.1, 2); patch(W(-3.4, -26.70, Z + 2.2), 1.7, .8, 3); patch(W(-13.4, -26.85, Z + .3), 2.2, 1.2, 4)
    ivy(W(10.4, -26.74, Z + 0, math.pi), 3.4, 4.6, 1900, 5); ivy(W(-2.6, -26.74, Z + 1.0, math.pi), 1.6, 4.2, 700, 6); ivy(W(-16.5, -26.86, Z - .2, math.pi), 4.0, 2.9, 1500, 8)
    # by the basin rail: nets drying, a derrick, pots, an old pipe that comes up through the paving and goes nowhere
    derrick((-10.6, -8.0, Z), 1.35, 5.4, 3.7); hung_net((-9.0, -7.35, Z + 1.75), (-4.6, -7.3, Z + 1.7), 1.35, 1); [tube([(x, -7.33, Z), (x, -7.33, Z + 1.85)], .045, wood()) for x in (-9.0, -6.8, -4.6)]
    for i, (x, y, r) in enumerate(((-12.7, -8.4, .3), (-13.4, -8.1, .1), (-13.0, -8.3, 1.5), (-13.9, -8.8, -.4))): lobsterpot((x, y, Z + (.36 if i == 2 else 0)), r)
    net((-8.2, -9.6, Z), 1.9, 1.3, .5, .4, 2); coil((-5.6, -9.0, Z), .3, 5, 1); coil((-5.0, -20.9, Z), .33, 5, 2); basket((-5.55, -20.2, Z), .23, .3, (.36, .3, .22), 5); lobsterpot((-5.6, -21.5, Z), .9)
    crate((9.8, -7.8, Z), (.8, .55, .5), .1); crate((10.6, -7.9, Z), (.6, .5, .4), -.2); crate((9.9, -7.8, Z + .5), (.5, .45, .35), .4); barrel((11.4, -7.8, Z)); barrel((12.1, -8.1, Z), .28, .8); barrel((13.2, -8.6, Z + .28), .28, .85, (math.pi / 2, 0, .5)); net((14.6, -8.1, Z), 1.7, 1.1, .45, -.2, 9)
    pipe([(11.0, -12.6, Z - .6), (11.0, -12.6, Z + 1.05), (11.0, -10.9, Z + 1.35), (11.0, -9.6, Z + 1.35), (11.0, -9.6, Z - .3)], .21); rubble((11.0, -12.4, Z - .03), .6, 16, cop, 12, .12); lathe([(.24, -.02), (.42, -.02), (.42, .05), (.24, .05)], (11.0, -9.6, Z), bronze(.4, .3), 32); line((11.0, -11.6, Z + 2.3), (17.2, -9.2, Z + 2.4), 'cloth', 7, 5); [tube([(x, y, Z), (x, y, Z + 2.4)], .04, wood()) for x, y in ((11.0, -11.6), (17.2, -9.2))]
    # a round bronze grating worn silver by feet
    gb = bronze(.12, .24, (.52, .34, .15)); g = (-5.3, -16.4, Z); lathe([(.62, -.05), (.82, -.05), (.82, .012), (.62, .012)], g, gb, 48); cyl(.62, .02, (g[0], g[1], Z - .30), flat((.008, .008, .008), .9))
    for k in range(-4, 5): L = math.sqrt(max(0, .62 ** 2 - (k * .13) ** 2)); tube([(g[0] + k * .13, g[1] - L, Z - .012), (g[0] + k * .13, g[1] + L, Z - .012)], .022, gb)
    for fam in (1, -1):
        for k in range(-4, 5):
            c, q = math.cos(math.radians(30)) * fam, .5; L = math.sqrt(max(0, .62 ** 2 - (k * .13) ** 2)); ox, oy = -q * k * .13, c * k * .13; tube([(g[0] + ox - c * L, g[1] + oy - q * L, Z - .02), (g[0] + ox + c * L, g[1] + oy + q * L, Z - .02)], .022, gb)
    # counting house and belfry: patched, stained, propped
    patch(W(-13.48, -20.4, Z + .4, math.pi / 2), 1.3, 1.6, 5); ivy(W(-13.45, -21.0, Z + .2, math.pi / 2), 1.6, 4.9, 1300, 9); barrel((-13.0, -20.6, Z)); pot((-12.9, -19.9, Z), 1.15); pot((-12.7, -14.6, Z), 1.0, (.5, .4, .27)); lean((-13.45, -14.2, Z), 4, 2.5, -math.pi / 2, 6); crate((-12.8, -15.2, Z), rot=1.4)
    a = math.radians(228); ivy(W(17.5 + 2.62 * math.cos(a), -15.5 + 2.62 * math.sin(a), Z + .3, a + math.pi / 2), 2.0, 6.5, 1700, 11); a = math.radians(170); ladder((17.5 + 3.5 * math.cos(a), -15.5 + 3.5 * math.sin(a), Z), (17.5 + 2.55 * math.cos(a), -15.5 + 2.55 * math.sin(a), Z + 5.4)); rubble((15.4, -18.3, Z), .8, 18, cop, 4, .16); coil((14.0, -18.0, Z), .3, 4, 5)
    # a workshop and a store fill the bare east side
    house(5.4, 4.2, 3.0, (23.6, -23.6, Z), math.pi, False, base=(.55, .47, .36)); canopy([(20.8, -21.4, Z + 2.7), (26.2, -21.4, Z + 2.6), (26.0, -19.4, Z + 2.0), (21.0, -19.3, Z + 2.1)], .16, (.30, .27, .2), 4, 8, (2, 3)); skiff((22.6, -19.9, Z), .15, .9, .35, oars=False); barrel((25.6, -20.2, Z)); lean((19.9, -24.2, Z), 5, 2.4, math.pi / 2, 7)
    house(4.6, 5.2, 3.6, (-25.0, -22.8, Z), math.pi / 2, False, base=(.50, .43, .34)); box((2.6, 2.6, 3.0), (-25.8, -23.6, Z + 3.6), plaster((.52, .40, .27)), bev=.05); roof(2.6, 2.6, 1.1, (-25.8, -23.6, Z + 6.6), slate()); ivy(W(-22.35, -21.6, Z, math.pi / 2), 2.0, 3.6, 900, 14)
    # leaving the basin wall: a skirt of plank jetty and mooring posts
    for i, x in enumerate((-15.5, -12.0, 12.5, 16.0, 19.5, 23.0)): tube([(x, -5.5, -7), (x + .12 * (-1) ** i, -5.5, 5.6 + .3 * (i % 3))], .16, wood((.2, .15, .1), tide=True)); tube([(x - .19, -5.5 + .19 * math.sin(a), 4.9 + .02 * math.cos(a)) if False else (x + .2 * math.cos(a), -5.5 + .2 * math.sin(a), 5.0) for a in np.linspace(0, 6.28, 16, False)], .03, ropem(), cyclic=True)
    # behind the counting house, at the head of the drowned stair
    ivy(W(-18.6, -13.45, Z, math.pi), 3.6, 5.0, 2300, 31); lean((-15.4, -13.42, Z), 5, 2.7, 0 + math.pi, 9); barrel((-16.6, -12.9, Z)); barrel((-17.2, -12.7, Z), .27, .75); pot((-20.0, -13.0, Z), 1.2); crate((-19.4, -12.9, Z), rot=.2); patch(W(-20.6, -17.0, Z + .5, -math.pi / 2), 2.4, 1.4, 12); ribs(W(-16.4, -13.44, Z + 2.9, math.pi), 1.5, 1.1, 33)
    canopy([(-28.4, -12.0, Z + 2.6), (-24.2, -12.2, Z + 2.8), (-24.3, -9.4, Z + 2.2), (-28.2, -9.2, Z + 2.0)], .22, (.42, .35, .24), 5, 21, (0, 1, 2, 3)); table_(2.6, .8, .75, (-26.2, -10.9, Z), .1); [basket((-27.0 + i * .7, -10.9, Z + .75), .24, .24, f, 40 + i) for i, f in enumerate(('fish', (.33, .29, .22), (.30, .16, .09)))]
    net((-24.0, -6.95, Z), 1.7, .9, .4, .1, 44); coil((-23.2, -9.6, Z), .3, 5, 45); lobsterpot((-26.6, -8.0, Z), .3); lobsterpot((-27.3, -8.3, Z), 1.2); hung_net((-28.6, -8.6, Z + 1.7), (-28.6, -13.6, Z + 1.75), 1.3, 46); [tube([(-28.6, y, Z), (-28.6, y, Z + 1.85)], .045, wood()) for y in (-8.6, -13.6)]
def table_(w, d, h, loc, rot=0):
    m = wood((.28, .20, .13), 'X'); o = [box((w, d / 4 - .01, .05), (0, -d / 2 + (i + .5) * d / 4, h - .05), m, bev=.008) for i in range(4)] + [box((.09, .09, h - .05), (sx * (w / 2 - .15), sy * (d / 2 - .1), 0), m) for sx in (-1, 1) for sy in (-1, 1)]; at(TR(loc, rot), o)
def jetty_life():
    Z = 4.52; cop = stone(PALE, None); coil((1.75, -39.6, Z), .31, 5, 3); coil((-2.1, -44.4, Z), .28, 4, 8); net((1.7, -44.7, Z), 1.6, 1.3, .5, .3, 4); [lobsterpot(p, r) for p, r in (((2.0, -46.3, Z), .2), ((1.4, -46.9, Z), 1.3), ((1.9, -46.5, Z + .36), .7))]; crate((-2.0, -45.8, Z), rot=.2); barrel((-1.95, -46.8, Z)); basket((-1.5, -40.4, Z), .22, .28, 'fish', 3); pot((-2.2, -41.2, Z), .8)
    derrick((2.0, -33.4, Z), 2.6, 4.4, 3.0); lean((-3.6, -28.2, Z + .0), 4, 2.5, math.pi, 2)
    for sx, y in ((-1, -34.2), (1, -38.2), (-1, -43.0), (1, -48.0)):
        x = sx * 3.05; tube([(x, y, -6), (x, y, 6.2)], .15, wood((.22, .16, .11), tide=True)); tube([(x + .19 * math.cos(a), y + .19 * math.sin(a), 5.0) for a in np.linspace(0, 6.28, 14, False)], .035, ropem(), cyclic=True)
    st = stone(PALE, None); W = lambda x, y, z, r=0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z')
    ivy(W(5.6, -28.12, 5.0), 3.2, 5.4, 2300, 3); ivy(W(-8.4, -28.12, 5.0), 2.4, 5.2, 1200, 4); patch(W(-4.4, -28.10, 6.6), 1.9, 1.1, 1); patch(W(3.6, -28.10, 8.0), 1.5, .8, 6); patch(W(8.6, -28.10, 5.6), 2.4, .9, 8); ribs(W(-6.4, -28.14, 5.5), 2.0, 1.5, 6)
    # where the sea has bitten the terrace foot: the frame shows, green and square
    ribs(W(10.5, -28.04, 1.2), 3.6, 2.4, 11, stone(LIME, None, tide=True)); ribs(W(-13.2, -28.04, 2.0), 2.8, 1.8, 12, stone(LIME, None, tide=True)); lathe([(.55, -.1), (.8, -.1), (.8, .16), (.55, .16)], (5.4, -28.05, 3.2), bronze(.8, .4), 40, (math.pi / 2, 0, 0)); o = cyl(.56, .04, (5.4, -27.99, 3.2), flat((.01, .012, .012), .6), (math.pi / 2, 0, 0))
    skiff((-4.3, -39.0, 3.85), 1.62, .95); skiff((4.6, -45.0, 3.85), 1.5, 1.0, mast=True)
def headland_life():
    x0, y0 = 41.6, 13.6; rnd = random.Random(4); pts = []; g = leaf((.17, .165, .06)); st = stone(LIME, (.9, .4), tide=False)
    for i in range(2600):
        a = rnd.random() * 6.283; d = 1.2 + 15 * rnd.random() ** 1.7; x, y = x0 + d * math.cos(a), y0 + d * math.sin(a)
        if math.hypot(x - 47, y - 20) < 4.6: continue
        z = ground(x, y)
        if z > 8: pts.append((x, y, z - .05))
    tufts(pts[:1300], .26, 2, g, 6); tufts(pts[1300:], .17, 3, leaf((.26, .20, .08)), 6)
    for i in range(26):
        a = rnd.random() * 6.283; d = rnd.uniform(3, 13); x, y = x0 + d * math.cos(a), y0 + d * math.sin(a); z = ground(x, y)
        if z > 8 and math.hypot(x - 47, y - 20) > 5: pebble_((x, y, z), rnd.uniform(.12, .55), st, rnd)
    c = Vector((47, 20, 16.7)); a = math.radians(230); W = lambda ang, r, z, t=0: Matrix.Translation((47 + r * math.cos(math.radians(ang)), 20 + r * math.sin(math.radians(ang)), z)) @ Matrix.Rotation(math.radians(ang) + math.pi / 2 + t, 4, 'Z')
    ivy(W(212, 3.98, 16.9), 1.5, 5.0, 1300, 5); ivy(W(296, 3.98, 16.9), 1.3, 4.0, 900, 6); ribs(W(281, 4.0, 17.6), 1.5, 1.2, 8); patch(W(203, 4.0, 18.3), 1.1, .8, 3); barrel(tuple(W(217, 4.6, 16.75).translation)); pot(tuple(W(244, 4.7, 16.75).translation), 1.1); pot(tuple(W(247.5, 4.75, 16.75).translation), .8, (.5, .42, .3))
    # a run of old wall, and the lamp that used to be lit for boats
    for i in range(7): x, y = 38.4 - .15 * i, 15.2 + i * .82; box((.55, .80, .9 - .09 * (i % 3) - .08 * i), (x, y, ground(x, y) - .15), st, (0, 0, .18), .06)
    x, y = 39.0, 10.6; z = ground(x, y); lathe([(.4, -.5), (.4, .2), (.16, .4), (.13, 2.0), (.3, 2.2), (.32, 2.3), (0, 2.3)], (x, y, z), stone(PALE, None), 28); lathe([(.05, 2.3), (.30, 2.5), (.34, 2.62), (.30, 2.6), (0, 2.42)], (x, y, z), bronze(.6, .35), 28)
def street_life():
    z = -3.56; paved(-29.4, -20.5, -5.9, 23.2, z, .9, 31, True, lambda x, y: y > 4.7 or x > -24 or True, 1.5)
    z = -3.58; W = lambda x, y, zz=z, r=0: Matrix.Translation((x, y, zz)) @ Matrix.Rotation(r, 4, 'Z'); wd = wood((.2, .15, .1), tide=True); mt = stone(LIME, None, tide=True); wm = leaf((.055, .065, .018))
    tufts([(random.Random(i).uniform(-29.2, -20.4), random.Random(i + 999).uniform(-4, 23.3), z) for i in range(420)], .13, 3, wm, 5)
    rubble((-28.4, 7.0, z), 1.3, 40, mt, 3, .26); rubble((-21.2, 14.6, z), 1.0, 30, mt, 5, .22); rubble((-28.6, 20.5, z), 1.8, 60, mt, 6, .34)
    # fallen rafters, a door off its hinges, a bedstead of nets
    for i in range(6): tube([(-29.0 + .34 * i, 18.8, z + .1 + .12 * i), (-26.4 + .2 * i, 21.6 + .1 * i, z + .3 + .5 * (i % 3))], .07, wd)
    o = box((1.05, .09, 2.1), (0, 0, 0), wd); o.matrix_basis = W(-21.6, 13.2, z + .05, .8) @ Matrix.Rotation(1.42, 4, 'X')
    net((-27.8, 11.9, z), 1.8, 1.2, .4, .6, 5, leaf((.12, .11, .05))); lobsterpot((-21.3, 3.1, z), .5, True); lobsterpot((-28.6, 5.6, z), 1.2, True); barrel((-20.9, 16.0, z), .3, .85, tide=True); barrel((-21.7, 16.4, z + .26), .28, .8, (math.pi / 2, 0, .7), True); pot((-22.0, 4.9, z), 1.1, (.24, .19, .12)); pot((-27.4, 1.2, z + .1), 1.1, (.28, .2, .13), True, (1.3, 0, .6))
    # weed hanging from every sill and eave
    for x, y, r, w in ((-29.24, 3.5, math.pi / 2, 5.0), (-29.66, 10.2, math.pi / 2, 4.4), (-20.54, 11.2, -math.pi / 2, 4.8), (-19.64, 18.0, -math.pi / 2, 4.2)): ivy(W(x, y, z + 1.6, r), w, 1.55, 1000, int(abs(x * 7 + y)), wm, .05)
    ivy(W(-20.27, 6.75, z + 2.95, -math.pi / 2), 4.0, .7, 500, 77, wm, .05); ivy(W(-25, 23.4, z + 3.4), 8.2, 1.6, 1300, 71, wm, .05)
    # washed out ground: the street stands on something
    ribs(W(-29.60, 7.0, z + .2, math.pi / 2), 1.7, 1.5, 21, mt); pipe([(-19.9, 1.0, z + .25), (-20.6, 1.4, z + .25), (-20.6, 4.2, z + .25)], .2, 1.6)
    lathe([(.0, 0), (.16, 0), (.14, .8), (.1, 1.2), (.34, 1.5), (.36, 1.62), (.30, 1.66), (.26, 1.56), (0, 1.45)], (-23.0, 17.4, z), mt, 28)
def hill_town():
    for i, (x, y, w, d, h, r, k) in enumerate(((-37.5, -4.5, 5, 4.2, 3.4, 1.35, 'loft'), (-41.5, 2.5, 4.6, 4, 3.0, 1.5, 'gable'), (-42.5, 9.5, 5.2, 4.4, 3.6, 1.6, 'loft'), (-44, 17, 3.8, 3.8, 7.5, 1.8, 'tower'), (-41, 25.5, 5, 4.2, 3.2, 1.9, 'gable'), (-49, 6, 4.4, 4, 3, 1.5, 'gable'), (-50, 13.5, 4.8, 4, 3.8, 1.6, 'loft'), (-34, 34, 4.8, 4.2, 3.2, 2.4, 'ruin'), (-48, -3, 3.6, 3.6, 6.2, 1.2, 'tower'),
        (38, 33, 5, 4.2, 3.4, -1.9, 'loft'), (43, 40, 4.6, 4, 3.0, -2.1, 'gable'), (35, 43, 3.6, 3.6, 6.6, -2.2, 'tower'), (45.5, 6, 4.4, 3.8, 3.0, -1.3, 'gable'), (39.5, -8, 4.6, 4, 3.2, -1.2, 'loft'), (47, -3, 4.2, 3.8, 3.0, -1.2, 'gable'))): hill(x, y, w, d, h, r, k, i)
    # wind vanes and pennant masts: nobody has taken them in
    for i, (x, y, H) in enumerate(((-39.5, -1, 9), (-46, 21, 8), (40.5, 36.5, 9), (42, 2, 7), (-22, 41, 7))):
        z = ground(x, y); tube([(x, y, z - 1), (x + .25, y, z + H)], .07, wood()); o = mesh([(0, 0, 0), (1.9, .1, -.25), (3.1, -.15, -.55), (1.8, .05, -.72), (0, 0, -.9)], [(0, 1, 2, 3, 4)], 'pen', sailcloth([(.42, .13, .08), (.13, .22, .25), (.44, .36, .22)][i % 3])); o.location = (x + .25, y, z + H - .1); o.rotation_euler = (0, .12, .5 + .1 * i)
    # the great pipes that come out of the cliff, all of one size, evenly spaced
    for x in (-13.5, 24.5):
        for k in range(3): z = 3.2 + k * 3.4; y = 57.2; o = lathe([(1.0, 0), (1.35, 0), (1.35, .5), (1.0, .5)], (0, 0, 0), bronze(.85, .45), 40); o.matrix_basis = Matrix.Translation((x, y - 3.4, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); o = cyl(1.02, .1, (0, 0, 0), flat((.01, .012, .012), .8)); o.matrix_basis = Matrix.Translation((x, y - 3.3, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
def plate(M, w, h, seed=0):
    """a bronze sheet riveted over whatever has gone wrong behind it"""
    rnd = random.Random(seed); b = bronze(rnd.uniform(.4, .8), .35); o = slab([(-w / 2 + rnd.uniform(0, .05), 0), (w / 2 - rnd.uniform(0, .05), rnd.uniform(0, .05)), (w / 2, h - rnd.uniform(0, .08)), (-w / 2, h)], .02, b, None, .006, 'plate'); o.matrix_basis = M @ Matrix.Translation((0, -.05, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    for i in range(int((w + h) * 2 / .22)):
        t = i / int((w + h) * 2 / .22) * 2 * (w + h); x, z = (t - w / 2, .05) if t < w else (w / 2 - .05, t - w) if t < w + h else (w / 2 - (t - w - h), h - .06) if t < 2 * w + h else (-w / 2 + .05, h - (t - 2 * w - h))
        r = lathe([(.022, 0), (.02, .012), (0, .018)], (0, 0, 0), bronze(.2, .3), 10); r.matrix_basis = M @ Matrix.Translation((min(w / 2 - .04, max(-w / 2 + .04, x)), -.07, min(h - .05, max(.05, z)))) @ Matrix.Rotation(math.pi / 2, 4, 'X')
def songwater(M):
    """the song kept in water: eight little gates, each raised, level or dropped, and jammed there"""
    S_ = [0, 0, 1, 0, -1, 0, -1, 0]; st = laid(PALE, True); cop = laid(LIME, True); rnd = random.Random(31); had = set(bpy.data.objects); x0 = -.92; pt = .36
    box((4.1, .5, .42), (0, .1, 0), cop, bev=.05); box((3.9, .3, 1.36), (0, .22, .36), st, bev=.05); box((4.05, .46, .16), (0, .14, 1.70), cop, (0, .012, 0), .04)
    for i in range(9): box((.085, .20, 1.30), (x0 + i * pt, -.02, .42), cop, (0, rnd.uniform(-.008, .008), 0), .015)
    keep = []
    for i, v in enumerate(S_): z = .42 + .54 + v * .36; keep.append(box((pt - .09, .05, .22), (x0 + (i + .5) * pt, -.04, z), bronze(.72, .4), (0, rnd.uniform(-.015, .015), 0), .008)); keep.append(tube([(x0 + (i + .5) * pt, -.05, z + .2), (x0 + (i + .5) * pt, -.05, 1.70)], .012, iron(), res=3))
    keep.append(box((8 * pt + .1, .02, .022), (x0 + 4 * pt, -.125, .42 + .65), bronze(.1, .25, (.7, .5, .2)), bev=0))
    for o in keep: o['keep'] = 1
    for o in set(bpy.data.objects) - had: o.matrix_basis = M @ o.matrix_basis
    p = M @ Vector((-1.52, -.02, .62)); tablet('open', .84, tuple(p), M.to_euler().z, 70, tide=True, thick=.12)
def history():
    """what later hands did to the walls: found by looking from where the player stands"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); s = bpy.context.scene; out = []
    def wallM(n, yaw, pitch):
        x, y, z = NODES[n]; h = s.ray_cast(dg, Vector((x, y, z + EYE)), Vector((math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch))))
        if not h[0] or abs(h[2].z) > .75: return None
        a = math.atan2(h[2].y, h[2].x); return Matrix.Translation(h[1]) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z')
    for n, yaw, p, what, k in HISTORY: out.append((wallM(n, yaw, p), what, k))
    for M, what, k in out:
        if M is None: continue
        if what == 'scratch': scratches(M, **k)
        elif what == 'crack': crack(M, k['pts'], k.get('n', 5), k.get('seed', 0), off=k.get('off', .05))
        elif what == 'plate': plate(M, k['w'], k['h'], k.get('seed', 0))
        elif what == 'patch': patch(M @ Matrix.Translation((0, -.02, 0)), k['w'], k['h'], k.get('seed', 0))
def life():
    CLEAR.append((Vector((-6.4, -26.6, QZ + 1.7)), 1.75)); garden(); quay_life(); jetty_life(); street_life(); headland_life(); hill_town()
    tablet('songstone', 2.9, (-6.4, -26.60, QZ + 1.25), math.pi, 60, thick=.22); rubble((-8.1, -26.0, QZ), .6, 14, laid(PALE, False), 5, .2)
    songwater(Matrix.Translation((-26.3, 1.7, -3.62)) @ Matrix.Rotation(math.pi - .16, 4, 'Z') @ Matrix.Scale(1.2, 4)); history()

# ---------------------------------------------------------------- Thole's own way of building (docs/STYLE.md)
_ivy, _roof, _house = ivy, roof, house
def ivy(M, w, h, n=900, seed=0, mat=None, sz=.055, hang=True): return _ivy(M, w, h, n, seed, mat, sz, hang) if mat else vine(M, w, h, int(n * 1.35), seed, None, .05, hang)
def house(w, d, h, loc, rot=0, tide=True, rh=None, win=2, doorx=0, base=PALE, doors=True, dshut=True, chimney=True): return hut(w, d, h, loc, rot, tide, rh, win, doorx, base, doors, dshut, chimney)
def roof(w, d, h, loc, mat, rot=(0, 0, 0), over=.35, thick=.16): return hull(w, d, h * 1.1, Matrix.Translation(loc) @ Euler3(rot), int(abs(loc[0] * 11 + loc[1] * 5)) % 991, over, tide='slate' in mat.name and loc[2] < 3)
def door(w, h, loc, rot, mat=None, ajar=0, studs=True, thick=.10): return leaf_door(w, h, loc, rot, mat, ajar, studs, thick, tide=(not thole.INDOORS) and loc[2] < 2)
def round_window(r, loc, rot, glow=None, bar=True, frame=None): return cam_window(r, loc, rot, glow, bar, laid(LIME, not thole.INDOORS))
rail = post_rail; pot = pot3
def block(w, d, h, loc, openings={}, seed=0, tide=True, base=PALE, bt=.03, bh=.44, bw=(.55, 1.3)):
    """a plain building body of laid blocks. openings: side index (0 -y, 1 +x, 2 +y, 3 -x) -> [(x, z, w, h)]"""
    core = box((w - .42 - h * bt * 2, d - .42 - h * bt * 2, h - .04), loc, dark(), bev=0); M = Matrix.Translation(loc)
    for k, (L, D) in enumerate(((w, d), (d, w), (w, d), (d, w))):
        F = M @ Matrix.Rotation(k * math.pi / 2, 4, 'Z') @ Matrix.Translation((0, -D / 2, 0)); masonry(flat_face(F, bt, .05, seed + k), lambda z, L=L: (-L / 2 + z * bt, L / 2 - z * bt), h, openings.get(k, ()), seed + k, bh, bw, laid(base, tide), .24, .012)
        for ox, oz, ow, oh in openings.get(k, ()): c = prism([(ox + a, oz + b - .01) for a, b in arch_pts(ow, oh)], 1.4, (0, 0, 0), None, bev=0, name='cutter'); c.matrix_basis = F @ c.matrix_basis; cut(core, c)
def eaves(w, d, loc, seed=0, over=.25, t=.3):
    rnd = random.Random(seed); cop = laid(LIME, True)
    for k, (L, D) in enumerate(((w, d), (d, w), (w, d), (d, w))):
        M = Matrix.Translation(loc) @ Matrix.Rotation(k * math.pi / 2, 4, 'Z'); x = -L / 2 - over
        while x < L / 2 + over - .05: q = min(rnd.uniform(.6, 1.5), L / 2 + over - x); o = box((q - .015, .62, t * rnd.uniform(.88, 1.08)), (0, 0, 0), cop, bev=.045); o.matrix_basis = M @ Matrix.Translation((x + q / 2, -D / 2 - over + .30, rnd.uniform(-.03, .02))) @ Matrix.Rotation(rnd.gauss(0, .012), 4, 'Y'); x += q
def countinghouse():
    x, y, z = -17, -17.5, QZ; R = (0, 0, math.pi / 2); cop = laid(LIME, True); block(7, 8, 5.4, (x, y, z), {1: [(0, 0, 1.62, 3.02), (-2.6, 2.2, 1.1, 1.1), (2.6, 2.2, 1.1, 1.1)]}, 4)
    voussoirs(1.6, 3.0, .42, (x + 3.44, y, z), cop, R, .34, 11); leaf_door(1.58, 2.98, (x + 3.2, y, z), R, line_=1.3)
    for dy in (-2.6, 2.6): cam_window(.55, (x + 3.44, y + dy, z + 2.72), R)
    eaves(6.8, 7.8, (x, y, z + 5.3), 5); limpet(3.35, 2.5, (x, y, z + 5.55), 2, rot=2.6)
    F = Matrix.Translation((x + 3.5, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'); crack(F, [(1.0, 5.1), (1.35, 3.9), (1.1, 3.2), (1.75, 1.4), (1.6, .2)], 9, 3, off=-.10); crack(F, [(-1.0, 5.2), (-1.25, 4.2), (-.9, 3.4)], 4, 5, off=-.10); scratches(F @ Matrix.Translation((-3.3, 0, .5)), 4, ('tally', 'face', 'boat'), off=.05)
    tube([(x + 3.4, y - 1.6, z + 3.7), (x + 4.7, y - 1.6, z + 3.7)], .035, iron()); tube([(x + 4.5, y - 2.0, z + 3.28), (x + 4.5, y - 1.2, z + 3.42)], .03, bronze()); tube([(x + 4.5, y - 1.6, z + 3.7), (x + 4.5, y - 1.6, z + 3.3)], .015, iron())
    for g in (-1, 1): lathe([(0, 0), (.13, .03), (.17, .08)], (x + 4.5, y - 1.6 + g * .4, z + 2.95 + .07 * g), bronze()); tube([(x + 4.5, y - 1.6 + g * .4, z + 3.35 + .07 * g), (x + 4.5, y - 1.6 + g * .4, z + 2.97 + .07 * g)], .008, iron())
def belfry(loc):
    x, y, z = loc; a = math.radians(200); H = 9.7; edge, face, core = cam_tower(loc, 5.5, H, a, 6, .3, .045, None, [(0, 0, 1.25, 2.4)], (.012, .006), .42); st = laid(LIME, True); d = (math.cos(a), math.sin(a)); R = (0, 0, a + math.pi / 2)
    voussoirs(1.25, 2.4, .5, (x + 2.62 * d[0], y + 2.62 * d[1], z), st, R, .28, 9); leaf_door(1.23, 2.38, (x + 2.50 * d[0], y + 2.50 * d[1], z), R)
    for zz in (3.7, 7.3): p, n = face(0, zz); cam_window(.36, tuple(p + n * .02), R)
    for zz, e in ((5.0, .10), (9.55, .20)):
        T = np.linspace(0, 2 * math.pi, 28)
        for t0, t1 in zip(T, T[1:]): t0 += .006; r0, r1 = edge(t0, zz), edge(t1, zz); slab([((r0 - .2) * math.cos(t0), (r0 - .2) * math.sin(t0)), ((r0 + e) * math.cos(t0), (r0 + e) * math.sin(t0)), ((r1 + e) * math.cos(t1), (r1 + e) * math.sin(t1)), ((r1 - .2) * math.cos(t1), (r1 - .2) * math.sin(t1))], .26, st, Matrix.Translation((x + .012 * zz, y + .006 * zz, z + zz + .02 * math.sin(t0 * 5))), .03)
    zt = z + H + .1; X, Y = x + .012 * H, y + .006 * H
    for i in range(3): t = a + math.pi + i * 2.094; strand((X + 2.15 * math.cos(t), Y + 2.15 * math.sin(t), zt), (X + 1.95 * math.cos(t), Y + 1.95 * math.sin(t), zt + 3.2), .21, 1.0, st)
    for i in range(3): t = a + i * 2.094; strand((X + 1.75 * math.cos(t), Y + 1.75 * math.sin(t), zt), (X + 1.65 * math.cos(t), Y + 1.65 * math.sin(t), zt + 3.2), .10, 1.0, oldpaint(SEA_, .5))
    slab(cam_pts(5.0, 12, soft=.35, rot=a + math.pi - math.pi / 2), .3, st, Matrix.Translation((X, Y, zt + 3.2)), .05); limpet(2.55, 2.1, (X, Y, zt + 3.45), 9, rot=1.0)
    bell((X - .75, Y, zt + 1.25), .72); bell((X + .85, Y, zt + 1.75), .46); tube([(X - 2, Y, zt + 3.15), (X + 2, Y, zt + 3.15)], .11, wood()); 
    F = Matrix.Translation(face(-1.4, 0)[0]) @ Matrix.Rotation(a + math.pi / 2 - .15, 4, 'Z'); crack(F @ Matrix.Rotation(-.045, 4, 'X'), [(0, 9.0), (.3, 7.6), (-.1, 6.2), (.4, 4.4), (.2, 3.0)], 10, 8, off=-.06)
def columned_dome(loc, r, h, mat_stone, cap, n=8, open_=True): return pavilion(loc, r, h, 3, 1.05)
def boat_house_door():
    x, y = 25.5, -11; R = (0, 0, -math.pi / 2); cop = laid(LIME, True); block(6, 9, 4.0, (x + 3, y, QZ), {3: [(0, 0, 2.02, 3.02)]}, 14); voussoirs(2.0, 3.0, .42, (x + .06, y, QZ), cop, R, .36, 11); leaf_door(1.98, 2.98, (x + .35, y, QZ), R, line_=1.3)
    hull(9.2, 5.8, 2.5, Matrix.Translation((x + 3, y, QZ + 3.95)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 5, .6)
    F = Matrix.Translation((x, y, QZ)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'); crack(F, [(2.1, 3.7), (2.4, 2.7), (2.0, 1.7), (2.6, .3)], 8, 21, off=-.05); scratches(F @ Matrix.Translation((-3.2, 0, .45)), 9, ('man', 'boat', 'boat'), off=.04)
def town(school=True):
    z = -3.7
    house(5.2, 4.4, 3.2, (-31.5, 3.5, z), math.pi / 2 + .05, dshut=True); house(4.6, 4.2, 3.0, (-31.8, 10.2, z), math.pi / 2 - .04, dshut=False); house(5.0, 4.6, 3.5, (-18.2, 11.2, z), -math.pi / 2 + .06, dshut=True); house(4.4, 4.0, 2.9, (-17.6, 18.0, z), -math.pi / 2 - .03, dshut=True)
    x, y = -25, 26.5; cop = laid(LIME, True); block(8.4, 6, 5.0, (x, y, z), {0: [(0, 0, 1.72, 2.92), (-2.7, 2.03, 1.2, 1.18), (2.7, 2.03, 1.2, 1.18)]}, 24)
    voussoirs(1.7, 2.9, .4, (x, y - 2.96, z), cop, t=.34, n=11); leaf_door(1.68, 2.88, (x, y - 2.75, z), (0, 0, 0), None, 1.0, tide=True, line_=1.3)
    for dx in (-2.7, 2.7): cam_window(.6, (x + dx, y - 2.95, z + 2.6), (0, 0, 0))
    hull(8.6, 6, 3.4, Matrix.Translation((x, y, z + 4.95)), 7, .6, tide=True)
    edge, face, core = cam_tower((x, y - 1.2, z + 5), 2.3, 5.4, -math.pi / 2, 5, .3, .02, laid(PALE, True), (), (0, 0), .36)
    for i in range(3): t = -math.pi / 2 + math.pi + i * 2.094; strand((x + .86 * math.cos(t), y - 1.2 + .86 * math.sin(t), z + 10.4), (x + .8 * math.cos(t), y - 1.2 + .8 * math.sin(t), z + 12.1), .10, 1, cop)
    limpet(1.25, 1.0, (x, y - 1.2, z + 12.2), 4); bell((x, y - 1.2, z + 11.0), .34); box((9, 32, .3), (-25, 10, z - .34), stone((.50, .45, .37), (1.1, .8), .02), bev=.03)
def warden_house():
    x, y, z = 47, 20, 17.0; a = math.radians(230); cop = laid(LIME, False); cam_tower((x, y, z - .3), 7.85, 5.7, a, 17, 1.0, .02, laid(PALE, False), [(0, 0, 1.3, 2.5)], (0, 0), .44); slab([(4.15 * math.cos(t), 4.15 * math.sin(t)) for t in np.linspace(0, 6.283, 54, False)], .3, cop, Matrix.Translation((x, y, z + 5.35)), .05); limpet(4.25, 3.3, (x, y, z + 5.6), 21, rot=.4, off=.22)
    M = hut(6.4, 4.8, 3.0, (x + 5.0, y + 2.2, z - .2), .35, False, None, 2, doors=False, seed=77)
    for q in (130, 165, 195, 300): aa = math.radians(q); cam_window(.6, (x + 3.86 * math.cos(aa), y + 3.86 * math.sin(aa), z + 3.1), (0, 0, aa + math.pi / 2), glow=2.2 if q == 195 else None)
    pts = [(28, -8, 5.2), (34, -4, 8), (39, 3, 11.5), (43, 10, 15), (44, 14.5, 16.8)]; rnd = random.Random(2)
    for p0, p1 in zip(pts, pts[1:]):
        p0, p1 = Vector(p0), Vector(p1); L = (p1 - p0).length; n = int(L / .55); rot = math.atan2(p1.y - p0.y, p1.x - p0.x) - math.pi / 2
        for i in range(n): p = p0.lerp(p1, i / n); box((2.2 * rnd.uniform(.86, 1.08), .75, 1.6), (p.x + rnd.gauss(0, .05), p.y, p.z - 1.5 + rnd.gauss(0, .02)), cop, (rnd.gauss(0, .015), rnd.gauss(0, .02), rot + rnd.gauss(0, .03)), .07, 'st')
def garden():
    """what is tended, and what has come back by itself"""
    Z = QZ + .06; W = lambda x, y, z=Z, r=0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z'); rnd = random.Random(12)
    tree((-8.4, -21.7, Z + .1), 1.12, .4, 3, 3.2, 3.3, 17000, clear=(-3.2, -19.2, 4.4)); court((-8.4, -21.7, Z), 1.45, 140, 330, 1.15, 3); scatter_petals(-7.6, -20.6, Z, 4.2, 420, 4); bells([(-8.4 + rnd.uniform(-1.1, 1.1), -21.7 + rnd.uniform(-1.1, 1.1), Z + .1) for _ in range(40)], .5, 6); pot((-6.7, -22.6, Z), 1.15); pot((-6.35, -22.2, Z), .8, (.5, .42, .28)); scratches(Matrix.Translation((-8.4 - 1.86 * math.sin(math.radians(25)) , -21.7 + 1.86 * math.cos(math.radians(25)), Z)) if False else W(-99, 0), 1, ())
    # the empty court: a stump in its crutches, a jar still standing by it
    court((8.8, -21.2, Z), 1.35, 170, 350, .95, 8); tree((8.8, -21.2, Z + .1), .62, 1.2, 8, 2.2, 2.0, 10, True, True); pot((10.5, -20.3, Z), 1.0); bells([(8.8 + rnd.uniform(-1, 1), -21.2 + rnd.uniform(-1, 1), Z + .1) for _ in range(26)], .42, 9)
    s = SEAMS; rnd.shuffle(s); k = len(s); plumes(s[:k // 3], .20, 3); rosettes(s[k // 3: k * 4 // 5], .075, 4); bells([p for p in s[k * 4 // 5:] if rnd.random() < .4], .34, 5)
    for (x, y, r, n) in ((-13.0, -21.6, .7, 40), (-12.7, -13.7, .8, 46), (12.6, -26.3, 1.2, 60), (3.0, -26.4, .8, 36), (-3.2, -26.4, .6, 26), (15.0, -13.0, .7, 40), (-20.6, -13.2, .9, 50), (19.6, -12.8, .8, 40), (25.0, -8.4, .7, 40), (-11.6, -26.4, .9, 40), (2.1, -5.95, .5, 20), (7.6, -6.6, .8, 30)):
        q = [(x + rnd.gauss(0, r * .5), y + rnd.gauss(0, r * .28), Z - .02) for _ in range(n)]; plumes(q[:n // 3], .32, int(x * 9) % 97); rosettes(q[n // 3: n * 3 // 4], .10, int(y * 7) % 89); bells(q[n * 3 // 4:], .5, int(x * 3) % 83)
    # roofs and wall heads
    for x0, x1, y, z in ((-10, 10, -27.4, QZ + 5.46), (-24, -10.5, -27.4, QZ + 2.94), (10.5, 24, -27.4, QZ + 2.94)): q = [(rnd.uniform(x0, x1), y + rnd.uniform(-.7, .7), z - .03) for _ in range(int((x1 - x0) * 7))]; n = len(q); plumes(q[:n // 2], .30, 21); rosettes(q[n // 2: n * 4 // 5], .10, 22); bells(q[n * 4 // 5:], .42, 23)
    for x, y, z in ((-14.2, -14.2, QZ + 5.6), (-13.9, -20.8, QZ + 5.6)): plumes([(x + rnd.gauss(0, .25), y + rnd.gauss(0, .6), z) for _ in range(22)], .34, int(x * 5) % 71)
    # the jetty
    q = [(sx * rnd.uniform(2.2, 2.8), rnd.uniform(-50, -31), 4.56) for sx in (-1, 1) for _ in range(90)]; rosettes(q[:130], .085, 31); plumes(q[130:], .24, 32); bells([(sx * rnd.uniform(1.6, 5), -28.5 + rnd.uniform(-.2, .2), 5.1) for sx in (-1, 1) for _ in range(16)], .5, 33)
    # the headland: his own tree, propped and still watered
    x, y = 38.2, 20.2; z = ground(x, y); tree((x, y, z + .05), 1.05, 2.0, 3, 3.2, 3.3, 17000); court((x, y, z - .15), 1.6, 110, 300, 1.15, 12); a = 0; q = []
    for i in range(300):
        t = rnd.random() * 6.283; d = rnd.uniform(1.6, 9); u, v = 41.6 + d * math.cos(t), 13.6 + d * math.sin(t); w = ground(u, v)
        if w > 9 and math.hypot(u - 47, v - 20) > 4.7: q.append((u, v, w - .03))
    plumes(q[:110], .36, 41); rosettes(q[110:190], .12, 42); bells(q[190:], .5, 43)
    # the drowned street had one too
    tree((-22.0, 14.4, -3.6), .95, .3, 11, 2.9, 2.6, 10, True, True); 
    for x, y in ((-43.5, 6.5), (-46.5, 24), (42.5, 37.5)): 
        z = ground(x, y)
        if z > 6: tree((x, y, z), 1.25, x, 3, 3.2, 3.3, 17000, False)
    # growth on the slopes, thickest where rain gathers
    q = []; w = []
    for _ in range(5200):
        x, y = rnd.uniform(-70, 72), rnd.uniform(-62, 62); z = ground(x, y)
        if z < 5.4 or (abs(x) < 29.5 and -27.5 < y < -5.5): continue
        sl = math.hypot(ground(x + .5, y) - ground(x - .5, y), ground(x, y + .5) - ground(x, y - .5)); (q if sl < .9 else w).append((x, y, z - .05)) if mnoise.noise(Vector((x * .09, y * .09, 4))) > -.12 or sl > .9 else None
    plumes(q[:900], .8, 61); tufts(q[900:2000], .55, 62, leaf((.19, .20, .075)), 6); rosettes(q[2000:2500], .34, 63); rosettes(w[:700], .30, 64); tufts(w[700:1500], .5, 65, leaf((.13, .17, .06)), 7)
    # a row of huge bronze ribs stands out of the western shore like the frame of something buried; nobody mentions them
    for i in range(7):
        y = -34 - i * 4.0; x = -24; r = 9.5; b = bronze(.5, .5); p = [(x + 1.2 * math.sin(i) * .2 + r * math.cos(t), y + .0, 1.5 + r * .92 * math.sin(t)) for t in np.linspace(math.radians(8 + 5 * (i % 3)), math.radians((172, 150, 120, 172, 96, 140, 70)[i]), 26)]; tube(p, .34, b, res=12)
        for k in range(2, len(p) - 2, 4): lathe([(.40, -.14), (.47, -.14), (.47, .14), (.40, .14)], p[k], bronze(.6, .4), 20, (math.pi / 2, 0, 0) if False else (0, 0, 0))
    for zz in (4.0, 8.0): tube([(-24 + math.sqrt(max(0, 9.5 ** 2 - ((zz - 1.5) / .92) ** 2)), y, zz) for y in (-34, -38, -42, -46, -50, -54)], .16, bronze(.5, .5), res=8)
    for (x, y, w_, d, h, r, k) in ((29, -38, 4.6, 3.9, 3.0, -1.4, 'gable'), (33.5, -46, 4.4, 3.8, 3.0, -1.7, 'loft'), (31, -55, 3.4, 3.4, 5.4, -1.6, 'tower')): hill(x, y, w_, d, h, r, k, int(x))
    for (x, y) in ((27, -47), (-32, -30)): tree((x, y, ground(x, y)), 1.2, x, 3, 3.2, 3.3, 17000, False)
    for i in range(14): x, y = rnd.uniform(-52, -34), rnd.uniform(-6, 34); z = ground(x, y); (z > 7) and plumes([(x + rnd.gauss(0, .8), y + rnd.gauss(0, .8), z) for _ in range(12)], .7, i)

def lantern(l, pw):
    """a caged flame on an iron arm out of the nearest wall, or on a crook set in the ground"""
    x, y, z = l; lamp(l, pw, (1, .58, .26), .09); i_ = iron(); b = bronze(.6, .4)
    lathe([(0, .02), (.032, .05), (.036, .10), (.015, .17), (0, .21)], (x, y, z - .12), flat((1, .52, .16), .5, 0, 14.0), 14).visible_shadow = False
    lathe([(0, -.16), (.085, -.15), (.095, -.12), (.05, -.10)], l, b, 20).visible_shadow = False; lathe([(.125, .12), (.11, .15), (.05, .21), (.02, .25), (0, .25)], l, b, 20).visible_shadow = False
    for q in range(6): a = q * math.pi / 3; tube([(x + r_ * math.cos(a), y + r_ * math.sin(a), z + h_) for r_, h_ in ((.088, -.13), (.115, -.02), (.105, .13))], .006, i_).visible_shadow = False
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; T = Vector((x, y, z + .42)); best = None
    for q in range(24):
        a = q * math.pi / 12; h = sc.ray_cast(dg, T, Vector((math.cos(a), math.sin(a), 0)), distance=1.6)
        if h[0] and (best is None or (h[1] - T).length < best[0]): best = ((h[1] - T).length, h[1])
    tube([(x, y, z + .24), (x, y, z + .42)], .009, i_)
    if best:
        w = best[1]; d = (w - T).normalized(); e = w + d * .12; tube([tuple(T - d * .05 + Vector((0, 0, .05))), tuple(T), tuple(T + (w - T) * .5 + Vector((0, 0, .05))), tuple(e + Vector((0, 0, .02)))], .017, i_, res=6); tube([tuple(T + (w - T) * .55 + Vector((0, 0, .03))), tuple(w + Vector((0, 0, -.28)) + d * .08)], .013, i_); print('LANTERN wall', round(best[0], 2))
    else:
        h = sc.ray_cast(dg, Vector((x + .32, y, z)), Vector((0, 0, -1)), distance=8); g = h[1].z - .1 if h[0] else z - 3
        tube([(x + .32, y, g), (x + .32, y, z + .3), (x + .25, y, z + .5), (x + .1, y, z + .55), (x, y, z + .42)], .022, i_, res=6); print('LANTERN crook', round(g, 2))

def build(tide='high', detail=1.0, lever='up', mouth_open=0.0):
    terrain(detail); quay(); landing(); countinghouse(); belfry((17.5, -15.5, QZ)); sky_ring((2.5, -18.5, QZ), 1.0, .15); sluice(lever); boat_house_door(); town(); lower_stairs(); warden_house(); mouth(mouth_open); signs(); life()
    rail([(-19.6, -6.3, QZ + .2), (-3.2, -6.3, QZ + .2)]); rail([(8.6, -6.3, QZ + .2), (28, -6.3, QZ + .2)])
    skiff((8.8, -5.0, -.12), .12)
    for dx in (-1.3, 1.3): tube([(8.8 + dx, -6.1, 1.6), (8.8 + dx, -4.0, 1.6)], .05, iron()); tube([(8.8 + dx, -6.1, .2), (8.8 + dx, -4.0, 1.6)], .035, iron()); tube([(8.8 + dx * .9, -4.9, 1.6), (8.8 + dx * .9, -4.9, .45)], .02, iron())
    skiff((1.35, -36.5, 4.60), 1.5, .9)
    if os.environ.get('WET'): sea(SEA[tide], tide, wind={'high': 1.0, 'mid': 0.012, 'low': .35}[tide])
    if tide == 'mid':
        for l, pw in (((-6.05, 54.6, 2.2), 55), ((-13.2, -14.9, QZ + 2.6), 90), ((14.4, -14.2, QZ + 2.6), 70), ((24.9, -8.9, QZ + 2.8), 80), ((42.2, 17.6, 19.0), 60), ((2.0, -25.6, QZ + 3), 60)):
            lantern(l, pw)
    rocks(40, (-30, 30, 0, 45), rock(), 3)

HISTORY = [
    ('square', 2.2, .02, 'scratch', dict(seed=41, kind=('face', 'tally'), s=2.4, off=.06)), ('square', 2.35, -.02, 'plate', dict(w=1.1, h=.8, seed=2)), ('square', -1.25, .0, 'scratch', dict(seed=43, kind=('tally', 'tally'), s=1.3, off=.06)), ('square', 1.95, .02, 'crack', dict(pts=[(.2, 2.6), (-.2, 1.7), (.3, .8), (0, -.6)], n=6, seed=9)),
    ('square', -1.75, -.02, 'patch', dict(w=1.0, h=.7, seed=4)), ('stairs', 2.6, .0, 'scratch', dict(seed=45, kind=('boat', 'tally', 'boat'), s=1.7, off=.06)), ('stairs', 2.35, .06, 'plate', dict(w=.8, h=.9, seed=5)), ('stairs', 2.75, .08, 'crack', dict(pts=[(.0, 1.2), (.25, .4), (-.1, -.5)], n=5, seed=12)),
    ('east', -2.3, .03, 'scratch', dict(seed=47, kind=('tally', 'man', 'man'), s=1.5, off=.06)), ('east', -2.05, .12, 'plate', dict(w=.7, h=1.0, seed=7)), ('wardendoor', .98, -.06, 'scratch', dict(seed=49, kind=('face', 'tally'), s=.9, off=.07)), ('threshold', -1.15, .02, 'scratch', dict(seed=51, kind=('man', 'boat', 'man'), s=1.0, off=.03)), ('threshold', -1.3, .14, 'scratch', dict(seed=52, kind=('tally', 'boat'), s=.9, off=.03)),
    ('landing', -.12, .05, 'scratch', dict(seed=53, kind=('boat', 'man'), s=2.0, off=.06)), ('landing', .33, .05, 'plate', dict(w=1.5, h=1.2, seed=8)), ('landing', -.55, .03, 'crack', dict(pts=[(.3, 1.8), (-.2, .9), (.4, .1), (.1, -1.0)], n=7, seed=14)), ('terrace', -1.35, .02, 'scratch', dict(seed=55, kind=('man', 'tally'), s=1.6, off=.06)),
]
SKY = {'high': dict(sun_el=27, sun_az=235, clouds=.02, strength=.20), 'low': dict(sun_el=18, sun_az=238, clouds=.02, strength=.20, aerosol=2.4, seed=2.0), 'mid': dict(sun_el=2.2, sun_az=292, clouds=.02, strength=.42, aerosol=2.2, seed=5.0, cloud_col=(1.2, .72, .55))}
EYE = 1.65
NODES = {
    'landing': (0, -42, 4.52), 'square': (-3.2, -19.2, QZ + .06), 'terrace': (.2, -7.6, QZ + .06), 'stairs': (-21.4, -7.9, QZ + .06),
    'street': (-24.6, 7.0, -3.6), 'east': (21.5, -8.6, QZ + .06), 'wardendoor': (41.6, 13.6, 16.9), 'threshold': (-2.6, 53.2, .14),
}
if __name__ == '__main__':
    tide = sys.argv[1]; names = sys.argv[2].split(',')
    if all(os.path.exists(f'{OUT}/{n}_{tide}.exr') for n in names) and os.environ.get('SKIP'): sys.exit()
    reset(); world(**SKY[tide]); build(tide, float(os.environ.get('DETAIL', 1.6)))
    from age import age_all
    for n in names: x, y, z = NODES[n]; pano((x, y, z + EYE)); back = age_all((x, y, z + EYE), 26, float(os.environ.get('FINE', 1.0))); render(f'{n}_{tide}'); back()
