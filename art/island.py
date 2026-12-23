"""The whole island of Thole, as one place, seen from many cameras."""
from thole import *
import glyph as G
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

def quay():
    pav = stone((.60, .54, .44), (1.4, .9), .014, rough=.8); st = stone(LIME, (1.3, .52)); cop = stone(PALE, None)
    box((58, 21, 12), (0, -16.5, QZ - 12), st, bev=.05, name='terrace'); 
    for i in range(30): box((1.96, .8, .3), (-29 + i * 2, -6.25, QZ - .06), cop, bev=.05)
    # paving as separate slabs near the cameras
    rnd = random.Random(4)
    for ix in range(-13, 14):
        for iy in range(17):
            sx, sy = 2.0, 1.15; ox = (iy % 2) * 1.0
            box((sx - .03, sy - .03, .12), (ix * sx + ox, -26 + iy * sy, QZ - .06 + rnd.uniform(-.014, .014)), pav, (rnd.uniform(-.005, .005), rnd.uniform(-.005, .005), 0), .025, 'slab')
    # south wall and arch to the landing
    wall_arch(20, 5.2, 1.4, [(0, 0, 2.6, 4.0)], (0, -27.4, QZ), st, bev=.05); voussoirs(2.6, 4.0, 1.7, (0, -27.4, QZ), cop, t=.5, n=13)
    for sx in (-1, 1):
        box((14, 1.1, 2.6), (sx * 17, -27.4, QZ), st, bev=.05); box((14.2, 1.3, .22), (sx * 17, -27.4, QZ + 2.6), cop, bev=.05)
    box((20.4, 1.8, .35), (0, -27.4, QZ + 5.2), cop, bev=.06)

def landing():
    st = stone(LIME, (1.3, .52)); cop = stone(PALE, None)
    steps(3.4, 5, .16, .42, (0, -30.2, 4.42), cop)
    box((5.4, 20, 9), (0, -40.2, 4.42 - 9), st, bev=.06, name='jetty')
    rnd = random.Random(2)
    for i in range(14): box((5.7, 1.36, .22), (0, -31 - i * 1.4, 4.3), cop, (rnd.uniform(-.006, .006), rnd.uniform(-.006, .006), 0), .05)
    for i in range(5):
        for sx in (-1, 1): cyl(.17, .75, (sx * 2.45, -33 - i * 3.6, 4.5), iron())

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
    box((9, 32, .3), (-25, 10, z - .18), pav, bev=.03)

def lower_stairs():
    cop = stone(LIME, None); st = stone(LIME, (1.3, .52))
    # from the quay's west end down to the street
    steps(3.4, 26, -.0 + .3385, .42, (-22, 4.6, -3.6), cop, (0, 0, math.pi))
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

def tablet(key, width, loc, rot=0, ppu=60, base=(.62, .55, .44), tide=False, thick=.12, depth=None, tilt=0, back=False, **k):
    sl = G.from_inscr(key, ppu); d = depth or width / sl.w * .09
    return G.carved(sl, width, loc, (tilt, 0, rot), base=base, depth=d, thick=thick, edge=width * .012, tide=tide, **k)

def dial(r, loc, rot, hands=2):
    """27 hour dial, top mark hacked away"""
    M = Matrix.Translation(loc) @ Euler3(rot); b = bronze(.35, .3)
    def put(o): o.matrix_basis = M @ o.matrix_basis; return o
    o = lathe([(0, 0), (r, 0), (r, .05), (r * .94, .09), (r * .74, .07), (0, .07)], (0, 0, 0), b, 72); o.matrix_basis = M @ Matrix.Rotation(math.pi / 2, 4, 'X')
    for i in range(-13, 14):
        a = 2 * math.pi * i / 27; mk = put(box((.035 * r, .03, .16 * r), (0, 0, 0), lead() if i == 0 else iron(), bev=0)) if i else None
        if mk: mk.matrix_basis = M @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation((0, -.1, r * .76))
    for i in range(hands):
        a = (2.2, -1.1)[i]; h = box((.07 * r, .03, (.72, .55)[i] * r), (0, 0, 0), iron(), bev=.005); h.matrix_basis = M @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation((0, -.13 - i * .03, -.08 * r))

def signs():
    st = stone(LIME, None)
    # creed stele on the jetty
    tablet('creed', 1.75, (-1.75, -35.2, 4.75), -.12, 70, thick=.32); box((2.1, .7, .3), (-1.75, -35.0, 4.5), st, (0, 0, -.12), .05)
    # tide staff standing in the basin, marks at true level
    tablet('staff', 3.75, (-8.5, 7.2, -6.25), .0, 46, tide=True, thick=1.5, depth=.11); box((4.5, 2.6, .6), (-8.5, 8.0, 6.2), st, bev=.1); prism([(-2, 0), (2, 0), (0, 1.3)], 2.2, (-8.5, 8.0, 6.8), st, bev=.05)
    # the sun's path
    tablet('skyring', 1.35, (1.15, -20.35, QZ + .42), -.75, 70, tilt=-.5)
    tablet('boatdoor', 2.3, (25.42, -11, QZ + 3.35), -math.pi / 2, 60)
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
    tablet('wardendoor', 1.7, tuple(p + d * .3 + Vector((0, 0, 2.95))), R, 60)
    a2 = a + .5; d2 = Vector((math.cos(a2), math.sin(a2), 0)); dial(.62, tuple(c + d2 * 4.25 + Vector((0, 0, 1.75))), (0, 0, a2 + math.pi / 2))
    # the creed beside the Mouth with three empty sockets
    box((5.4, 3.2, .7), (-5.15, 53.9, -.56), stone(PALE, (1.6, .7)), bev=.06)
    box((3.0, .7, 3.4), (-4.4, 55.7, .1), st, bev=.06); tablet('mouthcreed', 2.5, (-4.4, 55.3, 1.75), 0, 64)
    for i in range(3): 
        o = lathe([(.36, -.02), (.36, .06), (.3, .08), (.27, .03), (.0, .02)], (0, 0, 0), bronze(.3, .3), 32); o.matrix_basis = Matrix.Translation((-4.4 + (i - 1) * .81, 55.33, 1.22)) @ Matrix.Rotation(math.pi / 2, 4, 'X')

def build(tide='high', detail=1.0, lever='up', mouth_open=0.0):
    terrain(detail); quay(); landing(); countinghouse(); belfry((17.5, -15.5, QZ)); sky_ring((2.5, -18.5, QZ), 1.0, .15); sluice(lever); boat_house_door(); town(); lower_stairs(); warden_house(); mouth(mouth_open); signs()
    rail([(-19.6, -6.3, QZ + .2), (-3.2, -6.3, QZ + .2)]); rail([(8.6, -6.3, QZ + .2), (28, -6.3, QZ + .2)])
    skiff((8.8, -5.0, -.12), .12)
    for dx in (-1.3, 1.3): tube([(8.8 + dx, -6.1, 1.6), (8.8 + dx, -4.0, 1.6)], .05, iron()); tube([(8.8 + dx, -6.1, .2), (8.8 + dx, -4.0, 1.6)], .035, iron()); tube([(8.8 + dx * .9, -4.9, 1.6), (8.8 + dx * .9, -4.9, .45)], .02, iron())
    skiff((1.35, -36.5, 4.60), 1.5, .9)
    if os.environ.get('WET'): sea(SEA[tide], tide, wind={'high': 1.0, 'mid': 0.012, 'low': .35}[tide])
    if tide == 'mid':
        for l, pw in (((-6.05, 54.6, 2.2), 55), ((-13.2, -14.9, QZ + 2.6), 90), ((14.4, -14.2, QZ + 2.6), 70), ((24.9, -8.9, QZ + 2.8), 80), ((42.2, 17.6, 19.0), 60), ((2.0, -25.6, QZ + 3), 60)):
            lamp(l, pw, (1, .58, .26), .09); lathe([(0, 0), (.09, .02), (.11, .14), (.07, .24), (0, .27)], (l[0], l[1], l[2] - .14), flat((1, .6, .25), .5, 0, 9.0), 16); tube([(l[0], l[1], l[2] + .13), (l[0], l[1], l[2] + .42)], .012, iron())
    rocks(40, (-30, 30, 0, 45), rock(), 3)

SKY = {'high': dict(sun_el=27, sun_az=235, clouds=.47, strength=.20), 'low': dict(sun_el=18, sun_az=238, clouds=.5, strength=.20, aerosol=2.4, seed=2.0), 'mid': dict(sun_el=2.2, sun_az=292, clouds=.44, strength=.42, aerosol=2.2, seed=5.0, cloud_col=(1.2, .72, .55))}
EYE = 1.65
NODES = {
    'landing': (0, -42, 4.52), 'square': (-3.2, -19.2, QZ + .06), 'terrace': (.2, -7.6, QZ + .06), 'stairs': (-21.4, -7.9, QZ + .06),
    'street': (-24.6, 7.0, -3.6), 'east': (21.5, -8.6, QZ + .06), 'wardendoor': (41.6, 13.6, 16.9), 'threshold': (-2.6, 53.2, .14),
}
if __name__ == '__main__':
    tide = sys.argv[1]; names = sys.argv[2].split(',')
    if all(os.path.exists(f'{OUT}/{n}_{tide}.exr') for n in names) and os.environ.get('SKIP'): sys.exit()
    reset(); world(**SKY[tide]); build(tide, float(os.environ.get('DETAIL', 1.6)))
    for n in names: x, y, z = NODES[n]; pano((x, y, z + EYE)); render(f'{n}_{tide}')
