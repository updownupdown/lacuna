"""Wear, repairs and clutter: what ten thousand years of use leaves lying about."""
from thole import *
R0 = random.Random

def mesh(v, f, name, mat, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); return link(me, name, mat, smooth=smooth)
def at(M, objs):
    for o in objs: o.matrix_basis = M @ o.matrix_basis
def group(M, fn):
    b = set(bpy.data.objects); fn(); at(M, set(bpy.data.objects) - b)
def TR(loc, rot=0, rx=0, ry=0): return Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X')

@cached
def paving(k=0, tide=False):
    q = N('paving'); p = q.pos(); ob = q.add('ObjectInfo').outputs['Random']
    base = [(.50, .44, .35), (.42, .385, .33), (.56, .47, .34)][k % 3]
    a = q.noise(1.4, 9, .7, p); f = q.noise(24, 6, .72, p); big = q.noise(.22, 5, .62, p)
    col = q.ramp(a, [(.28, tuple(c * .42 for c in base)), (.5, base), (.72, tuple(min(1, c * 1.35) for c in base))])
    col = q.mix(1, col, q.ramp(ob, [(0, (.62, .62, .64)), (.5, (.95, .93, .9)), (1, (1.2, 1.12, 1.0))]), 'MULTIPLY')
    pits = q.ramp(q.noise(17, 8, .74, p), [(.60, (0, 0, 0)), (.72, (1, 1, 1))]); col = q.mix(q.math('MULTIPLY', pits, .24), col, (.13, .11, .085))
    moss = q.math('MULTIPLY', q.ramp(q.noise(.8, 8, .72, p), [(.54, (0, 0, 0)), (.66, (1, 1, 1))]), q.ramp(f, [(.35, (.2,) * 3), (.6, (1,) * 3)])); col = q.mix(q.math('MULTIPLY', moss, .75), col, (.115, .125, .045))
    rust = q.ramp(q.noise(.55, 6, .7, q.add('VectorMath', operation='SCALE').outputs[0]) if False else q.noise(.6, 7, .72, p), [(.63, (0, 0, 0)), (.75, (.6,) * 3)]); col = q.mix(rust, col, (.26, .12, .05))
    wet = q.ramp(big, [(.56, (0, 0, 0)), (.63, (1, 1, 1))]); col = q.mix(q.math('MULTIPLY', wet, .55), col, (.10, .088, .07))
    r = q.math('SUBTRACT', .86, q.math('MULTIPLY', wet, .52)); h = q.math('SUBTRACT', q.math('ADD', q.math('MULTIPLY', a, .6), q.math('MULTIPLY', f, .2)), q.math('MULTIPLY', pits, .35))
    col, h = q.aged(col, h, p, base, .8)
    if tide:
        mud = q.ramp(q.noise(2.4, 8, .7, p), [(.3, (.045, .045, .028)), (.6, (.12, .11, .07)), (.8, (.22, .19, .13))]); col = q.mix(.72, col, mud); r = q.math('SUBTRACT', .62, q.math('MULTIPLY', wet, .5))
    return q.out(col, r, q.bump(h, .8, .05))
@cached
def soil(tide=False):
    q = N('soil'); p = q.pos(); a = q.noise(9, 8, .75, p)
    return q.out(q.ramp(a, [(.3, (.05, .042, .03)), (.6, (.13, .108, .075)), (.78, (.25, .21, .15))]), .5 if tide else .95, q.bump(a, 1, .08))
@cached
def leaf(c=(.12, .15, .045)):
    q = N('leaf'); r = q.add('ObjectInfo'); a = q.noise(3, 4, .6, q.pos()); return q.out(q.ramp(a, [(.3, tuple(x * .5 for x in c)), (.55, c), (.75, (c[0] * 2.4, c[1] * 1.7, c[2] * 1.4))]), .7)
@cached
def sailcloth(col=(.46, .38, .27)):
    q = N('sail'); p = q.pos(); a = q.noise(1.6, 8, .7, p); b = q.noise(80, 2, .5, p); m = q.math('ADD', q.math('MULTIPLY', a, .8), q.math('MULTIPLY', b, .2))
    return q.out(q.ramp(m, [(.3, tuple(c * .4 for c in col)), (.52, col), (.75, tuple(min(1, c * 1.4) for c in col))]), .95, q.bump(m, .4, .02))
ROPE = (.36, .28, .17)
def ropem(): return cloth(ROPE)

def paved(x0, x1, y0, y1, z, row=.95, seed=4, tide=False, keep=lambda x, y: True, rough=1.0, dip=lambda x, y: 0.0):
    """uneven courses: worn, cracked, sunk, lifted, missing and badly replaced slabs"""
    rnd = R0(seed); y = y0; so = soil(tide); D = lambda x, y: dip(x, y) + .055 * rough * mnoise.noise(Vector((x * .33 + seed, y * .33, 1))) + .02 * rough * mnoise.noise(Vector((x * 1.1, y * 1.1 + seed, 5))); nx, ny = int((x1 - x0) * 3) + 2, int((y1 - y0) * 3) + 2; gx, gy = np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)
    mesh([(a, b, z - .05 + D(a, b) + .03 * mnoise.noise(Vector((a * 4, b * 4, seed)))) for b in gy for a in gx], [(q * nx + i, q * nx + i + 1, (q + 1) * nx + i + 1, (q + 1) * nx + i) for q in range(ny - 1) for i in range(nx - 1)], 'soil', so, True); tuft = []; j = 0
    while y < y1 - .1:
        h = min(row * rnd.uniform(.72, 1.25), y1 - y); x = x0 - rnd.uniform(0, 1.0); j += 1
        while x < x1:
            w = rnd.uniform(.65, 2.0); cx, cy = x + w / 2, y + h / 2; k = rnd.random(); g = .012 + .018 * rnd.random() * rough
            if x > x0 - .4 and x + w < x1 + .5 and keep(cx, cy):
                dz = rnd.uniform(-.016, .012) * rough + D(cx, cy); tl = (rnd.gauss(0, .009) * rough + (D(cx, cy + .3) - D(cx, cy - .3)) / .6, rnd.gauss(0, .009) * rough - (D(cx + .3, cy) - D(cx - .3, cy)) / .6, rnd.gauss(0, .006)); m = paving(rnd.choice([0, 0, 1, 1, 2]), tide)
                if k < .028 * rough:
                    tuft += [(cx + rnd.uniform(-w, w) * .4, cy + rnd.uniform(-h, h) * .4, z - .06 + D(cx, cy)) for _ in range(9)]
                    for _ in range(7): pebble_((cx + rnd.uniform(-w, w) * .42, cy + rnd.uniform(-h, h) * .42, z - .05 + D(cx, cy)), rnd.uniform(.03, .10), m, rnd)
                elif k < .05 * rough:
                    n = max(2, int(w / .22)); wd = wood((.25, .18, .12), 'Y', tide)
                    for i in range(n): box((w / n - .015, h - .03, .07), (x + (i + .5) * w / n, cy, z - .075 + D(cx, cy) + rnd.uniform(-.01, .012)), wd, (0, 0, rnd.uniform(-.02, .02)), .008, 'plank')
                elif k < .15 * rough:       # cracked across
                    a = rnd.uniform(.3, .7) * w; s = rnd.uniform(-.22, .22) * h; hh = h / 2 - g / 2
                    for pts, d2 in ((((-w / 2 + g / 2, -hh), (-w / 2 + a - s - .008, -hh), (-w / 2 + a + s - .008, hh), (-w / 2 + g / 2, hh)), 0), (((-w / 2 + a - s + .008, -hh), (w / 2 - g / 2, -hh), (w / 2 - g / 2, hh), (-w / 2 + a + s + .008, hh)), rnd.uniform(-.035, .0))):
                        o = mesh([(px, py, zz) for zz in (-.12, 0) for px, py in pts], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 'slab', m); o.location = (cx, cy, z + dz + d2); o.rotation_euler = (tl[0] * 1.2, tl[1] * 1.2, 0); bevel(o, .02, 2)
                else:
                    if k > .955: dz -= .045 * rough; tl = (tl[0] * 1.6, tl[1] * 1.6, tl[2])
                    o = box((w - g, h - g, .12), (cx, cy, z - .12 + dz), m, tl, rnd.uniform(.014, .034), 'slab')
                if rnd.random() < .42: tuft += [(x + rnd.uniform(0, w), y + rnd.uniform(-.01, .01), z - .03 + D(cx, y)) for _ in range(rnd.randint(1, 5))]
            x += w
        y += h
    return tuft
def pebble_(loc, r, mat, rnd):
    me = bpy.data.meshes.new('pb'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r); k = rnd.random() * 50
    for v in bm.verts: v.co *= 1 + .5 * mnoise.noise(v.co / r * 1.1 + Vector((k, 0, 0)))
    bm.to_mesh(me); bm.free(); o = link(me, 'pb', mat, loc, (rnd.random() * 6, rnd.random() * 6, 0), True); o.scale = (1, rnd.uniform(.6, 1), rnd.uniform(.45, .8)); return o
def rubble(loc, r, n, mat, seed=1, big=.16):
    rnd = R0(seed)
    for i in range(n): a = rnd.random() * 6.3; d = r * rnd.random() ** .7; s = big * rnd.uniform(.2, 1) * (1.15 - d / r * .6); pebble_((loc[0] + d * math.cos(a), loc[1] + d * math.sin(a), loc[2] + s * .3 + max(0, .22 * (1 - d / r * 1.5)) * rnd.random()), s, mat, rnd)
def tufts(pts, size=.12, seed=0, mat=None, n=7):
    if not pts: return
    rnd = R0(seed); v, f = [], []
    for p in pts:
        s = size * rnd.uniform(.5, 1.5)
        for _ in range(n):
            a = rnd.gauss(.7, 1.25); l = s * rnd.uniform(.45, 1.45); w = (.0028 + size * .013) * rnd.uniform(.6, 1.3); b = Vector(p) + Vector((rnd.uniform(-.03, .03), rnd.uniform(-.03, .03), 0)); d = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-d.y, d.x, 0)) * w; k = rnd.uniform(.25, 1.1); dr = 1 if rnd.random() > .18 else .45; i = len(v)
            for u in (0, .3, .58, .82): c = b + d * l * k * u ** 2.1 + Vector((0, 0, l * dr * (u - .34 * k * u ** 3))); x = t * (1 - u ** 2 * .8); v += [tuple(c - x), tuple(c + x)]
            v.append(tuple(b + d * l * k * 1.06 + Vector((0, 0, l * dr * (1 - .42 * k))))); f += [(i, i + 1, i + 3, i + 2), (i + 2, i + 3, i + 5, i + 4), (i + 4, i + 5, i + 7, i + 6), (i + 6, i + 7, i + 8)]
    return mesh(v, f, 'tuft', mat or leaf((.20, .19, .07)))
def ivy(M, w, h, n=900, seed=0, mat=None, sz=.055, hang=True):
    """creeper on a wall: local x along, z up, y towards the viewer negative"""
    rnd = R0(seed); v, f = [], []; stems = [(rnd.uniform(-w / 2, w / 2), rnd.uniform(.25, 1) ** .8 * h) for _ in range(max(3, int(w * 3)))]
    for i in range(n):
        x0, L = rnd.choice(stems); t = rnd.random(); z = (h - t * L) if hang else t * L; x = x0 + .22 * math.sin(t * 6 + x0 * 7) + rnd.gauss(0, .10 + .06 * t); s = sz * rnd.uniform(.5, 1.4); a = rnd.uniform(-.8, .8); y = -rnd.uniform(.02, .11)
        k = len(v); c, q = math.cos(a) * s, math.sin(a) * s; lean = rnd.uniform(-.6, .6) * s
        for px, pz, py in ((0, -s * 1.15, .3), (c, q * .5, lean / s), (0, s * .8, -.3), (-c, -q * .5 + s * .1, -lean / s)): v.append(tuple(M @ Vector((x + px, y + py * s * .8, z + pz))))
        f.append((k, k + 1, k + 2, k + 3))
    return mesh(v, f, 'ivy', mat or leaf())
def coil(loc, r=.28, turns=4, seed=0):
    rnd = R0(seed)
    for k in range(turns): rr = r * rnd.uniform(.86, 1.06); tube([(loc[0] + rr * math.cos(a) + .02 * math.sin(3 * a + k), loc[1] + rr * math.sin(a), loc[2] + .022 + k * .036 + .01 * math.sin(2 * a + k)) for a in np.linspace(0, 6.283, 26, False)], .02, ropem(), cyclic=True)
    a = rnd.random() * 6; tube([(loc[0] + r * math.cos(a) + t * math.cos(a + .8 * t) * .9, loc[1] + r * math.sin(a) + t * math.sin(a + .8 * t) * .9, loc[2] + .022) for t in np.linspace(0, 1, 9)], .02, ropem())
def net(loc, w=1.4, d=1.0, h=.42, rot=0, seed=0, mat=None):
    X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, 30), np.linspace(-d / 2, d / 2, 22)); e = np.clip(1 - np.maximum(np.abs(X) / (w / 2), np.abs(Y) / (d / 2)) ** 2.2, 0, 1); Z = e * h * (.45 + .9 * fbm(X, Y, .5, 4, seed)) + .012; X = X + .10 * (fbm(X, Y, .3, 3, seed + 1) - .5); Y = Y + .10 * (fbm(X, Y, .3, 3, seed + 2) - .5)
    v = [tuple(p) for p in np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)]; f = [(j * 30 + i, j * 30 + i + 1, (j + 1) * 30 + i + 1, (j + 1) * 30 + i) for j in range(21) for i in range(29)]
    M = TR(loc, rot); a = mesh([(x * .96, y * .96, z - .03) for x, y, z in v], f, 'nb', cloth((.12, .11, .075)), True); o = mesh(v, f, 'net', mat or cloth((.33, .27, .16))); m = o.modifiers.new('w', 'WIREFRAME'); m.thickness = .013; at(M, [a, o])
    for i in range(6): q = R0(seed * 7 + i); o = lathe([(0, 0), (.045, .02), (.05, .06), (.035, .1), (0, .11)], (q.uniform(-w, w) * .4, q.uniform(-d, d) * .4, h * .55), wood((.45, .30, .16)), 14); at(M, [o])
def hung_net(p0, p1, drop=1.2, seed=0):
    a, b = Vector(p0), Vector(p1); n, m = 34, 14; v = []
    for j in range(m):
        for i in range(n): t = i / (n - 1); u = j / (m - 1); s = .28 * math.sin(math.pi * t) * (1 + .3 * math.sin(9 * t + seed)); q = a.lerp(b, t); sw = .10 * math.sin(t * 13 + seed) * u; d = (b - a).normalized(); v.append((q.x - d.y * sw + d.x * .05 * math.sin(u * 5 + t * 9), q.y + d.x * sw, q.z - s * .4 - drop * u * (.75 + .25 * math.sin(t * 7 + seed))))
    o = mesh(v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)], 'hn', cloth((.30, .25, .15))); w = o.modifiers.new('w', 'WIREFRAME'); w.thickness = .010
    tube([(a.lerp(b, t).x, a.lerp(b, t).y, a.lerp(b, t).z - .11 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 12)], .016, ropem())
def barrel(loc, r=.3, h=.85, rot=(0, 0, 0), tide=False, open_=False):
    M = Matrix.Translation(loc) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X'); p = [(r * .82 + r * .2 * math.sin(math.pi * t), t * h) for t in np.linspace(0, 1, 9)]; o = [lathe([(0, .03), *p, (r * .76, h), (r * .74, h - .05), (0, h - (.05 if not open_ else h * .6))], (0, 0, 0), wood((.25, .17, .11), tide=tide), 26)]
    for t in (.10, .30, .72, .91): q = r * .82 + r * .2 * math.sin(math.pi * t) + .006; o.append(lathe([(q - .01, t * h - .02), (q, t * h - .02), (q, t * h + .02), (q - .01, t * h + .02)], (0, 0, 0), iron(), 26))
    at(M, o)
def basket(loc, r=.24, h=.3, fill=None, seed=0):
    o = [lathe([(0, .02), (r * .75, .02), (r, h), (r * 1.04, h), (r * .8, .05), (0, .05)], (0, 0, 0), wood((.34, .25, .14), scale=2), 22)]
    for k in range(7): z = h * (k + .5) / 7; q = r * .77 + r * .24 * (z / h); o.append(tube([((q + .008 * (-1) ** i) * math.cos(6.283 * i / 26), (q + .008 * (-1) ** i) * math.sin(6.283 * i / 26), z) for i in range(26)], .012, wood((.36, .26, .15), scale=2), cyclic=True))
    at(Matrix.Translation(loc), o); rnd = R0(seed)
    if fill == 'fish':
        q = flat((.36, .40, .40), .28, .5)
        for i in range(12): a = rnd.random() * 6.3; d = r * .6 * rnd.random(); lathe([(0, 0), (.026, .06), (.032, .13), (.016, .24), (.03, .29), (0, .30)], (loc[0] + d * math.cos(a), loc[1] + d * math.sin(a), loc[2] + h - .06 + .04 * rnd.random()), q, 10, (1.35 + rnd.uniform(-.2, .3), 0, rnd.random() * 6.3))
    elif fill: 
        for i in range(16): a = rnd.random() * 6.3; d = r * .72 * rnd.random(); pebble_((loc[0] + d * math.cos(a), loc[1] + d * math.sin(a), loc[2] + h - .05 + .05 * rnd.random()), .05, stone(fill, None, tide=False), rnd)
def pot(loc, s=1.0, col=(.46, .25, .15), broken=False, rot=(0, 0, 0)):
    p = [(0, 0), (.10, 0), (.12, .02), (.21, .18), (.22, .30), (.16, .42), (.09, .48), (.085, .54), (.12, .58)]; p = p[:6] if broken else p; p = p + [(r * .86, z - .005) for r, z in reversed(p[2:])]
    lathe([(r * s, z * s) for r, z in p], loc, plaster(col), 30, rot)
def crate(loc, s=(.6, .45, .4), rot=0, open_=False):
    w = wood((.30, .22, .14), 'X'); o = []; n = 3
    for i in range(n):
        z = s[2] * i / n + .01
        for sy in (-1, 1): o.append(box((s[0], .025, s[2] / n - .012), (0, sy * s[1] / 2, z), w, bev=.005))
        for sx in (-1, 1): o.append(box((.025, s[1], s[2] / n - .012), (sx * s[0] / 2, 0, z), w, bev=.005))
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(box((.05, .05, s[2]), (sx * (s[0] / 2 - .03), sy * (s[1] / 2 - .03), 0), w, bev=.005))
    o.append(box((s[0] - .03, s[1] - .03, .02), (0, 0, .03 if open_ else s[2] - .02), w, bev=0)); at(TR(loc, rot), o)
def lobsterpot(loc, rot=0, tide=False):
    o = []; w = wood((.32, .24, .15), 'X', tide)
    for x in (-.32, 0, .32): o.append(tube([(x, .22 * math.cos(a), .05 + .30 * math.sin(a)) for a in np.linspace(0, math.pi, 12)], .014, w))
    for a in np.linspace(0, math.pi, 9): o.append(tube([(-.36, .22 * math.cos(a), .05 + .30 * math.sin(a)), (.36, .22 * math.cos(a), .05 + .30 * math.sin(a))], .010, w))
    for y in (-.2, -.07, .07, .2): o.append(box((.76, .035, .025), (0, y, .015), w, bev=.004))
    at(TR(loc, rot), o)
def ladder(p0, p1, w=.42, mat=None):
    a, b = Vector(p0), Vector(p1); d = (b - a); s = Vector((-d.y, d.x, 0)); s = (s.normalized() if s.length > .01 else Vector((1, 0, 0))) * w / 2; m = mat or wood((.30, .22, .14))
    for g in (-1, 1): tube([tuple(a + s * g), tuple(b + s * g)], .028, m)
    n = int(d.length / .3)
    for i in range(1, n): p = a + d * i / n; tube([tuple(p - s * 1.05), tuple(p + s * 1.05)], .018, m)
def lean(loc, n=5, L=2.6, rot=0, seed=0, tide=False):
    """old boards propped against a wall that stands on local +y"""
    rnd = R0(seed); o = []
    for i in range(n): l = L * rnd.uniform(.6, 1.05); t = rnd.uniform(.14, .26); b = box((rnd.uniform(.12, .24), .035, l), (0, 0, 0), wood((.29, .22, .15), tide=tide), bev=.006); b.matrix_basis = Matrix.Translation((-n * .13 + i * .26, -l * math.sin(t), 0)) @ Matrix.Rotation(rnd.uniform(-.08, .08), 4, 'Y') @ Matrix.Rotation(-t, 4, 'X'); o.append(b)
    at(TR(loc, rot), o)
def canopy(c, sag=.25, col=(.46, .38, .27), patches=3, seed=0, poles=()):
    """old sail stretched over four corners (in order), with patches"""
    A, B, C, D = map(Vector, c); n = 18; rnd = R0(seed)
    def P(u, v): p = A.lerp(B, u).lerp(D.lerp(C, u), v); return p + Vector((0, 0, -sag * 4 * u * (1 - u) * (.55 + .45 * 4 * v * (1 - v)) - .03 * math.sin(u * 17 + v * 5)))
    def sheet(u0, u1, v0, v1, m, up=0, k=n):
        v = [tuple(P(u0 + (u1 - u0) * i / k, v0 + (v1 - v0) * j / k) + Vector((0, 0, up))) for j in range(k + 1) for i in range(k + 1)]; return mesh(v, [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(k) for i in range(k)], 'sail', m, True)
    sheet(0, 1, 0, 1, sailcloth(col))
    for i in range(patches): u, v = rnd.uniform(.05, .7), rnd.uniform(.05, .7); m = sailcloth(rnd.choice([(.30, .12, .08), (.10, .17, .19), (.40, .33, .2), (.24, .22, .18)])); a = (u, u + rnd.uniform(.12, .26), v, v + rnd.uniform(.12, .28)); sheet(*a, m, .008, 6); sheet(*a, m, -.008, 6)
    for p in poles: q = Vector(c[p]); tube([(q.x, q.y, q.z - 3.2), (q.x + .03, q.y, q.z + .12)], .045, wood())
def derrick(loc, rot=0, H=5.2, reach=3.6):
    w = wood((.24, .17, .11)); i_ = iron()
    def f():
        box((.8, .8, .28), (0, 0, 0), stone((.45, .4, .32), None)); box((.24, .24, H), (0, 0, .2), w, bev=.03)
        a = Vector((0, 0, .9)); b = Vector((reach, 0, H * .92)); tube([tuple(a), tuple(b)], .085, w); tube([(0, 0, H + .15), tuple(b)], .018, ropem()); tube([(0, 0, H + .1), (-1.5, 0, .05)], .018, ropem())
        lathe([(0, -.03), (.13, -.03), (.13, .03), (0, .03)], tuple(b), w, 18, (math.pi / 2, 0, 0)); tube([tuple(b), (reach, 0, 1.7)], .012, ropem()); tube([(reach, 0, 1.7), (reach, 0, 1.55), (reach + .08, 0, 1.48), (reach, 0, 1.40), (reach - .07, 0, 1.46)], .014, i_)
        o = cyl(.13, .7, (0, 0, 0), w); o.matrix_basis = Matrix.Translation((-.35, .32, 1.05)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); tube([(-.35, -.42, 1.05), (-.35, -.42, 1.4), (-.35, -.6, 1.4)], .018, i_); tube([(-.35, -.05, 1.18), (0, 0, H * .95), tuple(b)], .012, ropem())
        for z in (.7, 1.5, H - .4): box((.28, .28, .07), (0, 0, z), i_, bev=.008)
    group(TR(loc, rot), f)
def ribs(M, w=2.4, h=1.7, seed=0, mat=None, frame=True, deep=.32, edge=1.0):
    """a place where the stone has fallen away and shows what the wall is made of: a woven bronze frame, perfectly regular"""
    b = bronze(.55, .3, (.42, .25, .11)); rnd = R0(seed); n = 26; a0 = rnd.random() * 6
    out = [(w / 2 * (1 + .22 * math.sin(3 * t + a0) + .10 * math.sin(7 * t)) * math.cos(t), h / 2 + h / 2 * (1 + .18 * math.sin(4 * t + a0)) * math.sin(t)) for t in np.linspace(0, 6.283, n, False)]
    def f():
        prism(out, .02, (0, .0, 0), flat((.02, .017, .013), .95), bev=0)
        cx, cz = 0, h / 2; ins = lambda x, z: (x / (w / 2)) ** 2 + ((z - cz) / (h / 2)) ** 2 < .92
        s = .26
        for fam in ((1, 0), (.5, .866), (-.5, .866)):
            nx, nz = -fam[1], fam[0]
            for k in range(-9, 10):
                pts = [(nx * k * s + fam[0] * t, cz + nz * k * s + fam[1] * t) for t in np.linspace(-2.6, 2.6, 80)]; run = [p for p in pts if ins(*p)]
                if len(run) > 3: tube([(run[0][0], -.045, run[0][1]), (run[-1][0], -.045, run[-1][1])], .021, b)
        m = mat or stone((.5, .45, .36), None)
        for i in range(n * 2): x, z = out[(i // 2) % n]; pebble_((x * rnd.uniform(.93, 1.12), -.05 - .03 * rnd.random(), h / 2 + (z - h / 2) * rnd.uniform(.93, 1.12)), rnd.uniform(.05, .13) * edge, m, rnd)
    group(M, f)
def pipe(points, r=.2, flange=2.2, mat=None):
    m = mat or bronze(.8, .42); tube(points, r, m, res=16)
    for a, b in zip(points, points[1:]):
        a, b = Vector(a), Vector(b); L = (b - a).length; k = max(1, int(L / flange)); q = (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for i in range(k): p = a.lerp(b, (i + .5) / k); o = lathe([(r * .9, -.06), (r * 1.32, -.06), (r * 1.32, .06), (r * .9, .06)], (0, 0, 0), m, 32); o.matrix_basis = Matrix.Translation(p) @ q
def patch(M, w, h, seed=0, brick=(.42, .17), base=(.44, .33, .24)):
    """a repair in the wrong stone"""
    o = box((w, .24, h), (0, 0, 0), stone(base, brick, .014, tide=False)); o.matrix_basis = M
def props_wall(M, seed=0):
    """timber shoring against a tired wall"""
    w = wood((.26, .19, .12))
    def f():
        for x in (-.9, .9): tube([(x, -1.7, 0), (x, -.06, 2.7)], .085, w); box((.3, .3, .08), (x, -1.72, 0), w)
        box((2.4, .12, .24), (0, -.08, 2.6), w, bev=.02)
    group(M, f)
def line(p0, p1, kind='fish', n=9, seed=0):
    a, b = Vector(p0), Vector(p1); rnd = R0(seed); P = lambda t: a.lerp(b, t) + Vector((0, 0, -.22 * 4 * t * (1 - t))); tube([tuple(P(t)) for t in np.linspace(0, 1, 14)], .009, ropem()); rot = math.atan2(b.y - a.y, b.x - a.x)
    for i in range(n):
        p = P((i + .7) / (n + .6))
        if kind == 'fish': lathe([(0, -.36), (.03, -.31), (.012, -.27), (.045, -.14), (.03, -.03), (0, 0)], tuple(p), flat((.42, .36, .27), .5, .2), 8).scale = (1, .35, 1)
        else:
            w, h = rnd.uniform(.35, .75), rnd.uniform(.5, 1.1); k = 7; v = [(-w / 2 + w * u / k, .05 * math.sin(u * 1.9 + i) * (v_ / k), -h * v_ / k) for v_ in range(k + 1) for u in range(k + 1)]; o = mesh(v, [(j * (k + 1) + q, j * (k + 1) + q + 1, (j + 1) * (k + 1) + q + 1, (j + 1) * (k + 1) + q) for j in range(k) for q in range(k)], 'cl', sailcloth(rnd.choice([(.44, .37, .27), (.32, .12, .08), (.11, .19, .22), (.36, .29, .15)])), True); o.matrix_basis = TR(tuple(p), rot)
def fallen_plaster(M, w=1.6, h=1.2, seed=0): ribs(M, w, h, seed, plaster((.5, .44, .34)))
