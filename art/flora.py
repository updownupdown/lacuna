"""The plants of Thole. Four kinds, none of them on any mainland list: see docs/STYLE.md."""
from style import *
PLANT = 9
def isplant(o): o.pass_index = PLANT; return o
@cached
def thin(a, b, glow=.6, rough=.55, spot=None):
    """thin living tissue: light comes through it"""
    q = N('thin'); isl = q.add('NewGeometry').outputs['Random Per Island']; n = q.noise(2.2, 5, .6, q.pos()); c = q.mix(q.math('ADD', q.math('MULTIPLY', isl, .65), q.math('MULTIPLY', n, .35)), a, b)
    if spot: c = q.mix(q.math('GREATER_THAN', isl, .90), c, spot)
    blot = q.ramp(q.noise(55, 4, .7, q.pos()), [(.55, (1, 1, 1)), (.70, (.42, .34, .24))]); c = q.mix(1, c, blot, 'MULTIPLY')
    t = q.add('BsdfTranslucent'); d = q.add('BsdfDiffuse'); g = q.add('BsdfGlossy'); g.inputs['Roughness'].default_value = rough; m = q.add('MixShader'); m2 = q.add('MixShader'); m.inputs[0].default_value = glow; m2.inputs[0].default_value = .05
    hs = q.add('HueSaturation'); hs.inputs['Saturation'].default_value = 1.25; hs.inputs['Value'].default_value = 1.5; q.l.new(c, hs.inputs['Color']); q.l.new(hs.outputs[0], t.inputs[0]); q.l.new(c, d.inputs[0]); q.l.new(d.outputs[0], m.inputs[1]); q.l.new(t.outputs[0], m.inputs[2]); q.l.new(m.outputs[0], m2.inputs[1]); q.l.new(g.outputs[0], m2.inputs[2]); q.l.new(m2.outputs[0], q.n.get('Material Output').inputs[0]); return q.m
COIN = lambda: thin((.24, .35, .15), (.56, .61, .33), .66, spot=(.72, .56, .28))
PAD = lambda: thin((.10, .20, .17), (.24, .33, .22), .25, .4, (.42, .15, .12))
PETAL = lambda: thin((.86, .50, .42), (.95, .78, .66), .7)
STEM = lambda: leaf((.17, .20, .09))
@cached
def bark():
    q = N('bark'); p = q.add('TexCoord').outputs['Object']; mp = q.add('Mapping'); mp.inputs['Scale'].default_value = (5, 5, 1.1); q.l.new(p, mp.inputs['Vector']); a = q.noise(1.8, 9, .72, mp.outputs[0], .8); r = q.noise(7, 5, .6, q.pos())
    return q.out(q.mix(q.ramp(r, [(.6, (0, 0, 0)), (.68, (.7,) * 3)]), q.ramp(a, [(.3, (.13, .11, .09)), (.5, (.44, .40, .33)), (.72, (.68, .63, .53))]), (.42, .38, .16)), .9, q.bump(a, 1, .05))
def discs(C, D, R, mat, name='leaf', k=6, cup=.18, split=0.0, seed=0, tip=None, lay=1.0):
    """many small leaves at C, facing D, radius R (numpy). Each is folded along its rib, curled, uneven, and hangs by its stalk"""
    rng = np.random.default_rng(seed); n = len(C); blade = split == 0 and cup > 0 and k >= 5; k = max(k, 9) if blade else k; D = D / np.linalg.norm(D, axis=1, keepdims=True); tp = .55 if tip is None else tip
    if blade: G = np.array([[.12, .05, -lay]]) + rng.normal(0, .55, (n, 3)); U = G - D * np.sum(G * D, 1, keepdims=True); bad = np.linalg.norm(U, axis=1) < .05; U[bad] = np.cross(D[bad], [[.3, .9, .2]])
    else: H = np.where(np.abs(D[:, 2:3]) < .9, np.array([[0, 0, 1.]]), np.array([[1., 0, 0]])); U = np.cross(D, H)
    U /= np.linalg.norm(U, axis=1, keepdims=True); V = np.cross(D, U); a0 = np.zeros(n) if blade else rng.random(n) * 6.283; v = [C + D * (R * cup)[:, None] * -1]; fold = rng.uniform(.10, .60, n); curl = rng.uniform(-.15, .75, n); wd = rng.uniform(.62, .95, n)
    for i in range(k):
        a = a0 + 6.283 * i / k; c, q = np.cos(a), np.sin(a); rr = R * (1 - split * (np.abs(np.sin(a - a0)) < .3)) * rng.uniform(.84, 1.12, n)
        if blade: rr = rr * (1 + tp * np.clip(c, 0, 1) ** 5 - .30 * np.clip(-c, 0, 1) ** 9); v.append(C + (c * rr)[:, None] * U + (q * rr * wd)[:, None] * V + D * (R * (fold * np.abs(q) - curl * np.clip(c, 0, 1) ** 2 - .1))[:, None])
        else: v.append(C + (c * rr)[:, None] * U + (q * rr)[:, None] * V + D * (R * rng.uniform(-.12, .16, n))[:, None])
    P = np.stack(v, 1).reshape(-1, 3); m = k + 1; b = (np.arange(n) * m)[:, None]; F = np.concatenate([np.concatenate([b, b + 1 + i, b + 1 + (i + 1) % k], 1) for i in range(k)]).astype(np.int32)
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); me.update(calc_edges=True); return isplant(link(me, name, mat, smooth=True))

CLEAR = []   # (centre, radius): writing that no leaf may grow across
def seen(p): return all((Vector(p) - Vector(c)).length > r for c, r in CLEAR)
_tree = {}
def tree(loc, s=1.0, rot=0, seed=0, H=3.0, spread=3.1, n=15000, props=True, bare=False, court=True, clear=None):
    """a keeping tree: three stems grown into one, level shelves of coin leaves"""
    M = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(s, 4); key = (seed, H, spread, n, bare)
    if key in _tree:
        for o in _tree[key]: c = o.copy(); bpy.context.collection.objects.link(c); c.matrix_basis = M @ o['rel_m'] if False else M @ Matrix([o['rel'][i * 4:i * 4 + 4] for i in range(4)])
        return
    rnd = random.Random(seed); ob = []; bk = bark(); tips = []; P = lambda t, k: Vector(((.20 + .20 * (1 - t) ** 3 + .10 * t) * math.cos(2.094 * k + 2.6 * t) + .5 * t * t * spread * .22, (.20 + .20 * (1 - t) ** 3 + .10 * t) * math.sin(2.094 * k + 2.6 * t), H * t))
    def limb(pts, r0, r1):
        c = bpy.data.curves.new('limb', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 3; c.use_fill_caps = True; sp = c.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for i, (q, p) in enumerate(zip(sp.points, pts)): t = i / max(1, len(pts) - 1); q.co = (*p, 1); q.radius = (r0 + (r1 - r0) * t) * rnd.uniform(.9, 1.12)
        o = bpy.data.objects.new('limb', c); bpy.context.collection.objects.link(o); c.materials.append(bk); ob.append(o)
    def grow(p, d, r, L, lv):
        pts = [p]; q = p.copy(); k = 6
        for i in range(k): d = (d + Vector((rnd.gauss(0, .20), rnd.gauss(0, .20), rnd.gauss(0, .10) + (.10 if lv < 2 else -.02))) + Vector((.045, .02, 0))).normalized(); q = q + d * L / k; pts.append(q.copy())
        limb(pts, r, r * .55)
        if lv >= 3 or r < .012: tips.append((q, d)); return
        for j in range(3 if lv else rnd.choice([2, 3])): a = rnd.uniform(-.9, .9); e = Matrix.Rotation(a, 3, 'Z') @ d; e.z = e.z * .35 + rnd.uniform(-.05, .30); grow(pts[rnd.choice([3, 4, 5, 6])], e.normalized(), r * .58, L * .70, lv + 1)
    for k in range(3): limb([P(t, k) for t in np.linspace(-.03, 1, 14)], .17, .085)
    for k in range(3):
        for j in range(2): a = 2.094 * k + 2.6 + j * 1.0 + rnd.uniform(-.2, .2); grow(P(1 - .16 * j, k), Vector((math.cos(a), math.sin(a), .42)).normalized(), .078, spread * .52, 1)
    if not bare:
        rng = np.random.default_rng(seed); T = np.array([tuple(t[0]) for t in tips]); lvl = np.round(T[:, 2] / .42) * .42 + .10; T[:, 2] = T[:, 2] * .35 + lvl * .65; idx = rng.integers(0, len(T), n); off = rng.normal(0, 1, (n, 3)) * np.array([.34, .34, .075]); C = T[idx] + off; C[:, 2] -= .10 * (off[:, 0] ** 2 + off[:, 1] ** 2) / .2 * .5; D = rng.normal(0, .62, (n, 3)) + np.array([0, 0, .75]); ob.append(discs(C, D, rng.uniform(.030, .060, n), COIN(), 'coins', 6, .15, 0, seed)); m = n // 14; idx = rng.integers(0, len(T), m); C = T[idx] + rng.normal(0, 1, (m, 3)) * np.array([.38, .38, .09]); ob.append(discs(C, rng.normal(0, .7, (m, 3)) + np.array([0, 0, .4]), rng.uniform(.025, .05, m), thin((.30, .17, .06), (.62, .45, .17), .55), 'dry', 8, .3, 0, seed + 5))
        m = n // 40; idx = rng.integers(0, len(T), m); C = T[idx] + rng.normal(0, 1, (m, 3)) * np.array([.36, .36, .06]) + np.array([0, 0, .06]); ob.append(discs(C, rng.normal(0, .5, (m, 3)) + np.array([0, 0, .6]), rng.uniform(.04, .065, m), PETAL(), 'blossom', 6, .45, 0, seed + 1))
        for i in range(26): t = Vector(T[rng.integers(0, len(T))]); L = rnd.uniform(.25, .9); ob.append(tube([tuple(t), tuple(t + Vector((.02, .01, -L)))], .003, ropem(), res=2)); q = slab(cam_pts(.075, 4), .004, bronze(rnd.choice([.1, .5, .85]), .3), Matrix.Translation(t + Vector((.02, .01, -L - .04))) @ Matrix.Rotation(rnd.random() * 3, 4, 'Z') @ Matrix.Rotation(1.57, 4, 'X'), 0, 'tag'); ob.append(q)
    for o in ob: o['rel'] = [x for row in o.matrix_basis for x in row]; o.matrix_basis = M @ o.matrix_basis
    _tree[key] = ob
    if props:
        w = wood((.26, .19, .12)); T2 = sorted(tips, key=lambda t: -math.hypot(t[0].x, t[0].y))[:42:7]
        for t, d in T2:
            p = M @ (t + Vector((0, 0, -.05))); g = Vector((p.x + rnd.uniform(-.3, .3), p.y + rnd.uniform(-.3, .3), loc[2]))
            if clear and math.hypot(g.x - clear[0], g.y - clear[1]) < clear[2]: continue
            tube([tuple(g), tuple(p)], .042 * s, w); lathe([(.05, -.05), (.075, -.05), (.075, .05), (.05, .05)], tuple(p + Vector((0, 0, -.06))), bronze(.5, .3), 14); lathe([(.09, 0), (.09, .04), (0, .05)], tuple(g), bronze(.7, .4), 14)
        for i in range(5): z = .5 + .42 * i; a = rnd.uniform(0, 6.28); r = .37; q = tube([(r * math.cos(a + u), r * math.sin(a + u), z + .1 * u) for u in np.linspace(0, 2.4, 9)], .016, bronze(.55, .3)); q.matrix_basis = M @ q.matrix_basis
def court(loc, r=1.75, a0=150, a1=330, h=1.25, seed=0, z=None, gap=None):
    """a wall against the salt wind: curved, higher at the back, with a sill to sit on; the bed inside"""
    x, y, z = loc; A0, A1 = math.radians(a0), math.radians(a1); L = (A1 - A0) * r; ma = laid(PALE, False)
    def F(rr, sg):
        def face(q, zz): t = (A0 + A1) / 2 + sg * q / rr; k = rr - sg * .0 + .03 * mnoise.noise(Vector((q, zz, seed))) + (-.07 * zz if sg > 0 else .02 * zz); return Vector((x + k * math.cos(t), y + k * math.sin(t), z + zz)), Vector((math.cos(t) * sg, math.sin(t) * sg, 0))
        return face
    for j, hh in enumerate((h, h)): rr = r + (.36 if j == 0 else 0); LL = (A1 - A0) * rr; masonry(F(rr, 1 if j == 0 else -1), lambda zz: (-LL / 2, LL / 2), hh, (), seed + j, .32, (.35, .8), ma, .18, .03)
    n = 15
    for i in range(n):
        t0, t1 = A0 + (A1 - A0) * i / n + .008, A0 + (A1 - A0) * (i + 1) / n - .008; q0, q1 = r - .08, r + .42; slab([(q0 * math.cos(t0), q0 * math.sin(t0)), (q1 * math.cos(t0), q1 * math.sin(t0)), (q1 * math.cos(t1), q1 * math.sin(t1)), (q0 * math.cos(t1), q0 * math.sin(t1))], .14, laid(LIME, False), Matrix.Translation((x, y, z + h - .02 + random.Random(i + seed).uniform(-.03, .02))), .035)
    m = 18
    for i in range(m):
        t0, t1 = 2 * math.pi * i / m + .01, 2 * math.pi * (i + 1) / m - .01; tm = (t0 + t1) / 2; ins = (math.degrees(tm) - a0) % 360 < (a1 - a0)
        if ins: continue
        slab([(q * math.cos(t), q * math.sin(t)) for q, t in ((r - .22, t0), (r + .06, t0), (r + .06, t1), (r - .22, t1))], .24 + .03 * (i % 3), laid(LIME, False), Matrix.Translation((x, y, z)), .04)
    slab([((r - .1) * math.cos(t), (r - .1) * math.sin(t)) for t in np.linspace(0, 6.283, 30, False)], .13, soil(), Matrix.Translation((x, y, z)), 0)
def rosettes(pts, s=.09, seed=0, mat=None):
    """tidefold: salt mats of fat cam-shaped leaves"""
    rnd = random.Random(seed); C, D, R = [], [], []
    for p in pts:
        k = s * rnd.uniform(.5, 1.5)
        for ring, (n, tl, rr) in enumerate(((7, 1.15, .95), (6, .75, .62), (4, .35, .30))):
            a0 = rnd.random() * 6
            for i in range(n): a = a0 + 6.283 * i / n; C.append((p[0] + k * rr * math.cos(a), p[1] + k * rr * math.sin(a), p[2] + k * (.16 + .22 * ring))); D.append((math.cos(a) * -tl, math.sin(a) * -tl, 1)); R.append(k * (.40 - .07 * ring))
    if C: return discs(np.array(C), np.array(D, float), np.array(R), mat or PAD(), 'mat', 3 if False else 5, -.25, 0, seed)
def bells(pts, h=.5, seed=0, open_=False):
    """slackbloom: a bare stem that leans, a hanging bell of three thin petals"""
    rnd = random.Random(seed); st = STEM(); v, f = [], []; pm = PETAL()
    for p in pts:
        H = h * rnd.uniform(.6, 1.35); a = rnd.random() * 6.283; b = .30 * H; P = [Vector((p[0] + b * math.cos(a) * t * t, p[1] + b * math.sin(a) * t * t, p[2] + H * (t - .22 * t ** 4 * 1.0))) for t in np.linspace(0, 1, 7)]; isplant(tube([tuple(q) for q in P], .0055, st, res=2))
        for k in range(1 + (rnd.random() < .4)):
            c = P[-1 - k * 2]; s = .055 * min(1.1, max(.45, h / .5)) * rnd.uniform(.8, 1.3)
            for j in range(3):
                t = 2.094 * j + a; i = len(v); fl = 1.5 if open_ else .72; d = Vector((math.cos(t), math.sin(t), 0)); e = Vector((-d.y, d.x, 0))
                for u, w in ((0, .12), (.35, .62), (.7, .58), (1, .08)): q = c + d * s * fl * math.sin(u * (2.2 if open_ else 1.9)) * .9 + Vector((0, 0, -s * 2.0 * u if not open_ else -s * (1.0 * u - .9 * u * u))); v += [tuple(q - e * s * w), tuple(q + e * s * w)]
                f += [(i + 2 * m, i + 2 * m + 1, i + 2 * m + 3, i + 2 * m + 2) for m in range(3)]
        for j in range(3): t = a + 2.094 * j; q = Vector(p); l = H * .45; i = len(v)
    o = isplant(mesh(v, f, 'bells', pm, True)); C = []; 
    for p in pts:
        for j in range(4): t = rnd.random() * 6.3; C.append((p[0] + .05 * math.cos(t), p[1] + .05 * math.sin(t), p[2] + rnd.uniform(.02, .16)))
    if C: C = np.array(C); discs(C, np.random.default_rng(seed).normal(0, .5, (len(C), 3)) + np.array([0, 0, .7]), np.full(len(C), .035), COIN(), 'bl', 5, .2)
def vine(M, w, h, n=900, seed=0, mat=None, sz=.05, hang=True, flowers=.02):
    """ropevine: old ropes of stem that fork, wander and hang clear of the wall; leaves thin out towards the tips, and some have died"""
    rnd = random.Random(seed); R3 = M.to_3x3(); st = bark(); gs = STEM(); C, D, S, F, X = [], [], [], [], []; todo = []; paths = []; dz = -1 if hang else 1
    for i in range(max(2, int(w * 1.7) + 1)): todo.append((rnd.gauss(0, w * .33), h + (.12 if hang else 0) if hang else 0.0, rnd.gauss(0, .25), h * min(1.05, .22 + rnd.expovariate(2.0)), .017 * rnd.uniform(.7, 1.5), rnd.random() < .3))
    while todo and len(paths) < 90:
        x, z, dr, L, r, free = todo.pop(0); P = []; l = 0; y = -.02 - .10 * free; ph = rnd.random() * 9
        while l < L:
            P.append((x, y - .035 * abs(math.sin(l * 6 + ph)) - (.22 * (l / h) if free else 0), z, l / max(L, .01))); dr = dr * .86 + rnd.gauss(0, .17); st_ = .085; x += dr * st_; z += dz * st_ * math.sqrt(max(.1, 1 - min(.9, dr * dr))); l += st_
            if z < .03 or z > h + .2: break
            if L > .35 and rnd.random() < .085: todo.append((x, z, dr + rnd.choice([-1, 1]) * rnd.uniform(.5, 1.0), (L - l) * rnd.uniform(.25, .8), r * .62, free or rnd.random() < .2))
        if len(P) > 2: paths.append((P, r))
    tot = sum(len(P) for P, _ in paths) or 1; per = n * 1.25 / tot; W = lambda p: M @ Vector(p)
    for P, r in paths:
        k = next((i for i, p in enumerate(P) if not seen(W(p[:3]))), len(P)); P = P[:k]
        if len(P) < 2: continue
        q = [tuple(W(p[:3])) for p in P]; o = tube(q, r * .8, st if r > .009 else gs, res=2)
        for sp, p in zip(o.data.splines[0].points, P): sp.radius = max(.25, 1 - .8 * p[3])
        isplant(o); clump = rnd.random() * 9
        for i, p in enumerate(P):
            dens = per * (1.5 - 1.1 * p[3]) * max(0, .75 + 1.1 * math.sin(i * .55 + clump)); m = int(dens) + (rnd.random() < dens % 1)
            for j in range(m):
                sd = rnd.choice([-1, 1]); g = rnd.uniform(.015, .13); c = W((p[0] + sd * g, p[1] - rnd.uniform(.0, .10), p[2] + rnd.gauss(-.02, .035))); d = tuple(R3 @ Vector((rnd.gauss(sd * .35, .45), -1, rnd.uniform(-.15, 1.0)))); k = sz * rnd.uniform(.5, 1.35) * (1.1 - .55 * p[3]); u = rnd.random()
                if u < flowers: F.append((tuple(c), d, k))
                elif u < flowers + .07: X.append((tuple(c), d, k * .8))
                else: C.append((tuple(c), d, k))
    C, X, F = ([l for l in L if seen(l[0])] for L in (C, X, F)); A = lambda L, i: np.array([l[i] for l in L], float)
    if C: discs(A(C, 0), A(C, 1), A(C, 2), mat or thin((.075, .13, .05), (.34, .39, .14), .5), 'vine', 9, .2, 0, seed)
    if X: discs(A(X, 0), A(X, 1), A(X, 2), thin((.24, .13, .05), (.50, .33, .14), .4), 'vdead', 9, .4, 0, seed + 7, .9)
    if F: discs(A(F, 0), A(F, 1), A(F, 2) * .9, PETAL(), 'vf', 6, .5, 0.01, seed + 3)
def plumes(pts, s=.34, seed=0, mat=None):
    """salt grass with a pale head"""
    tufts(pts, s, seed, mat or thin((.24, .25, .10), (.47, .42, .20), .4), 9); rnd = random.Random(seed); C = []; st = STEM(); v = []
    for p in pts[::2]:
        a = rnd.random() * 6.3; H = s * rnd.uniform(1.5, 2.4); q = [(p[0] + .25 * H * math.cos(a) * t * t, p[1] + .25 * H * math.sin(a) * t * t, p[2] + H * t) for t in (0, .5, 1)]; isplant(tube(q, .003, st, res=1))
        for k in range(12): t = .72 + .34 * k / 12; C.append((p[0] + .25 * H * math.cos(a) * t * t + rnd.gauss(0, .008), p[1] + .25 * H * math.sin(a) * t * t + rnd.gauss(0, .008), p[2] + H * t))
    if C: C = np.array(C); discs(C, np.random.default_rng(seed).normal(0, 1, (len(C), 3)), np.full(len(C), .016), thin((.72, .64, .46), (.86, .80, .66), .5), 'plume', 4, .3)
def scatter_petals(cx, cy, z, r, n, seed=0, zf=None):
    rng = np.random.default_rng(seed); a = rng.random(n) * 6.283; d = r * rng.random(n) ** .6; C = np.stack([cx + d * np.cos(a), cy + d * np.sin(a), np.full(n, z + .012)], 1); m = n // 3; discs(C[m:], rng.normal(0, .25, (n - m, 3)) + np.array([0, 0, 1.]), rng.uniform(.025, .05, n - m), COIN(), 'fl', 6, .1); discs(C[:m], rng.normal(0, .25, (m, 3)) + np.array([0, 0, 1.]), rng.uniform(.025, .05, m), PETAL(), 'fp', 5, .3)
