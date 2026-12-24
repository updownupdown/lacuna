"""Strake: a stack of rock two hours' row south of Thole, where the first builders set a gauge to the sea and the leavers spent one winter."""
from places import *
from cliffs import _s
SX, SY = 40, -330
def _box(U, V, u0, u1, v0, v1, k=2.5): return _s(u0 - k, u0, U) * _s(u1 + k, u1, U) * _s(v0 - k, v0, V) * _s(v1 + k, v1, V)
def _disc(U, V, u, v, r, k=3): return _s(r + k, r, np.hypot(U - u, V - v))
def land2(U, V):
    n = fbm(U + 500, V, 20, 5, 13); rd = fbm(U, V + 300, 11, 5, 19, True); fi = fbm(U, V, 4, 4, 15)
    e = np.hypot(U / 37, V / 25) + (n - .5) * .55; body = _s(1.03, .90, e); top = 9.5 + 15 * _s(-8, 24, U) + (rd - .5) * 5 + (n - .5) * 4 - 3.0 * _s(6, -20, V) * _s(20, 0, U)
    h = -14 + (top + 14) * body; w = _s(1.5, 1.0, np.hypot((U + 30) / 22, (V + 12) / 17) + (n - .5) * .4); h = np.maximum(h, -14 + 18.9 * w + (fi - .5) * .5)      # the shingle to the south west
    def put(m, z): nonlocal h; h = h * (1 - m) + z * m
    put(_box(U, V, -20, -8, 14, 40, 1.6) * _s(16, 20, V), -9.0); put(_box(U, V, -19, -9, 9, 18.6, 1.8), 4.75 + (fi - .5) * .1); put(_disc(U, V, -13, 0, 7.5, 2.5), 8.3 + (fi - .5) * .35); put(_box(U, V, -15.7, -11.1, 1.0, 9.8, .5), 4.55 + 3.75 * _s(9.9, 4.2, V)); put(_disc(U, V, 1.5, -5.5, 4.6, 2.0), 10.6 + (fi - .5) * .2)
    put(_disc(U, V, 24, 0, 9.0, 3.0), 23.6 + (fi - .5) * .3); put(_disc(U, V, -30, -9, 6.0, 4), 4.9 + (fi - .5) * .3)
    return h
_g2 = None
def ground2(u, v):
    global _g2
    if _g2 is None: _g2 = land2(*np.meshgrid(np.linspace(-60, 60, 601), np.linspace(-50, 50, 501)))
    return float(_g2[min(500, max(0, round((v + 50) * 5))), min(600, max(0, round((u + 60) * 5)))])
W2 = lambda u, v, z=None, r=0.0: TR((SX + u, SY + v, ground2(u, v) if z is None else z), r)
def L(u, v, z=None): return (SX + u, SY + v, ground2(u, v) if z is None else z)

def island2(k=420):
    o = heightfield(land2, -60, 60, -50, 50, k, int(k / 1.2), rock(), 'land2'); o.location = (SX, SY, 0); bpy.context.view_layer.update()
    me = o.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) + np.array([SX, SY, 0]); me.vertices.foreach_set('co', v.ravel()); o.location = (0, 0, 0); me.update(); u, w = v[:, 0] - SX, v[:, 1] - SY; f = np.maximum(_s(13, 9, np.hypot(u + 31, (w + 10) * 1.1)) * _s(8.2, 6.0, v[:, 2]), _s(6.2, 5.2, v[:, 2]) * _s(-7, -9, u)); at_ = me.attributes.new('bare', 'FLOAT', 'POINT'); at_.data.foreach_set('value', f.astype(np.float32)); return o
def sea_arch():
    """a fin of rock with the sea through it"""
    a, b = Vector((-55, -14, 0)), Vector((-41, -33, 0)); d = (b - a); nu, nv = 260, 130; V, F = [], []; dn = d.normalized(); s = Vector((dn.y, -dn.x, 0))
    for i in range(nu + 1):
        t = i / nu; q = math.pi * t; c = a + d * (.5 - .5 * math.cos(q)) + Vector((0, 0, -12 + 25.5 * math.sin(q) ** .42)); out = Vector((-math.cos(q) * dn.x, -math.cos(q) * dn.y, .15 + math.sin(q))).normalized(); foot = 1 - min(1, math.sin(q) / .55); rw = 2.3 + 2.6 * foot ** 1.5 + .7 * math.sin(q) ** 8
        for j in range(nv):
            f = 2 * math.pi * j / nv; r = out * math.cos(f) + s * math.sin(f); p = c + out * (rw * 1.1 * math.cos(f)) + s * (rw * .85 * math.sin(f)); bed = .30 * math.sin(p.z * 2.3 + mnoise.noise(p * .2) * 3) + .22 * (1 if mnoise.noise(Vector((3, 1, p.z * .9))) > .1 else -1); p = p + r * (1.3 * mnoise.noise(p * .22) + .6 * mnoise.noise(p * .7) + .18 * mnoise.noise(p * 2.4)) + Vector((r.x, r.y, 0)) * bed; V.append((p.x + SX, p.y + SY, p.z))
    for i in range(nu): F += [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + (j + 1) % nv, i * nv + (j + 1) % nv) for j in range(nv)]
    o = mesh(V, F, 'archrock', rock(), True); n = len(V); at_ = o.data.attributes.new('cliff', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.full(n, .8, np.float32)); at_ = o.data.attributes.new('bedtone', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.array([.5 + .5 * mnoise.noise(Vector((2, 7, v[2] * .8 + .3 * mnoise.noise(Vector(v) * .2)))) for v in V], np.float32)); return o

def path2(pts, w=1.5, seed=0):
    st = laid(LIME, False); rnd = random.Random(seed)
    for p0, p1 in zip(pts, pts[1:]):
        p0, p1 = Vector(p0), Vector(p1); n = max(1, int((p1 - p0).length / .52)); r = math.atan2(p1.y - p0.y, p1.x - p0.x) - math.pi / 2
        for i in range(n): p = p0.lerp(p1, i / n); box((w * rnd.uniform(.82, 1.1), .62, 1.2), (SX + p.x + rnd.gauss(0, .06), SY + p.y, p.z - 1.14 + rnd.gauss(0, .025)), st, (rnd.gauss(0, .02), rnd.gauss(0, .025), r + rnd.gauss(0, .04)), .07, 'st')
def landing2():
    st = laid(LIME, True); Z = 4.86; F = W2(-14, 19.0, 0); masonry(flat_face(W2(-14, 19.0, 0, math.pi), 0, .06, 71), lambda z: (-5.6, 5.6), 4.6, (), 72, .6, (.8, 2.0), st, .3, .02, z0=-1.0); paved(SX - 19.5, SX - 8.5, SY + 10.5, SY + 19.0, Z - .06, 1.05, 75, True, rough=1.35)
    rnd = random.Random(8); x = -19.4
    while x < -8.6: w = rnd.uniform(.8, 1.7); box((w - .03, .6, .40), (SX + x + w / 2, SY + 18.75, Z - .32 + rnd.uniform(-.05, .03)), st, (rnd.gauss(0, .014), rnd.gauss(0, .014), rnd.gauss(0, .02)), .07); x += w
    # the way up: old steps, far too large for people; small ones laid on them later
    for i in range(6): box((4.5, 1.5, 1.6), (SX - 13.4, SY + 9.6 - i * 1.10, Z - 1.6 + (i + 1) * .58), stone(PALE, None, tide=False), (0, 0, rnd.gauss(0, .01)), .10, 'mega')
    [box((1.35 * rnd.uniform(.9, 1.1), .50, .30), (SX - 13.0 + rnd.gauss(0, .05), SY + 10.35 - i * 1.10 - k * .0, Z - .02 + i * .58), laid(LIME, False), (rnd.gauss(0, .02), rnd.gauss(0, .02), rnd.gauss(0, .05)), .06, 'st') for i in range(6) for k in (0,)]
    for sx in (-18.6, -9.4):   # two leaning posts of poured stone, split-round heads
        lathe([(.55, -.4), (.50, .3), (.40, 2.8), (.48, 2.95), (.48, 3.15), (0, 3.2)], L(sx, 17.6, Z), stone(PALE, None), 40); split_round(.62, W2(sx, 17.6, Z + 3.72), bronze(.8, .5), .10)
    skiff(L(-11.2, 14.4, Z + .16), 1.9, 1, .10); coil(L(-15.8, 17.4, Z), .3, 6, 9); lobsterpot(L(-17.6, 13.0, Z), .4); barrel(L(-18.2, 12.2, Z)); net(L(-16.7, 11.8, Z), 1.6, 1.1, .4, .5, 15)
    for i, x in enumerate((-16.6, -11.4)): lathe([(.17, 0), (.15, .1), (.13, .45), (.21, .56), (.22, .66), (.14, .72), (0, .73)], L(x, 18.1, Z), iron(), 24)
    tablet('strakemark', 1.9, L(-10.6, 11.0, Z - .05), -.75, 62, thick=.4)
    bells([L(rnd.uniform(-19, -9), rnd.uniform(11, 18), Z - .05) for _ in range(16)], .42, 17); rosettes([L(rnd.uniform(-19.3, -8.7), rnd.uniform(10.6, 18.4), Z - .03) for _ in range(120)], .09, 18)
def camp():
    """three boats turned over to live under, one winter"""
    z = 8.32; rnd = random.Random(13)
    for i, (u, v, r, s) in enumerate(((-18.0, 1.6, .55, 1.0), (-15.2, -5.0, 1.9, .92), (-8.6, -4.4, 2.75, .86))):
        g = ground2(u, v); M = W2(u, v, g + .72, r); hull(4.6 * s, 2.3 * s, 1.55 * s, M, 40 + i, .2, .8); [box((.34, .30, .80), (0, 0, 0), laid(LIME, False), bev=.05).__setattr__('matrix_basis', M @ Matrix.Translation((a * 1.9 * s, b * 1.0 * s, -.86))) for a in (-1, 0, 1) for b in (-1, 1)]
        for k in range(7): o = box((.42, .16, .30 + .08 * (k % 3)), (0, 0, 0), laid(LIME, False), bev=.05); o.matrix_basis = M @ Matrix.Translation((-1.5 * s + k * .47 * s, -1.02 * s, -.86))
        o = mesh([(-.6, 0, .55), (.6, 0, .50), (.5, -.35, -.62), (-.7, -.25, -.66)], [(0, 1, 2, 3)], 'flap', sailcloth([(.42, .13, .08), (.44, .36, .22), (.2, .27, .27)][i])); o.matrix_basis = M @ Matrix.Translation((.3, -1.18 * s, 0))
    # the hearth, benches of driftwood, a line of washing nobody took in
    for i in range(13): a = i * .483; pebble_(L(-13 + .75 * math.cos(a), -.6 + .75 * math.sin(a), z + .03), .19, laid(LIME, False), rnd)
    slab([(.62 * math.cos(t), .62 * math.sin(t)) for t in np.linspace(0, 6.283, 20, False)], .05, flat((.05, .045, .04), .98), W2(-13, -.6, z), .0)
    for i in range(6): a = i * 1.05; tube([L(-13 + .5 * math.cos(a), -.6 + .5 * math.sin(a), z + .08), L(-13 + .05 * math.cos(a), -.6 + .05 * math.sin(a), z + .22)], .045, flat((.035, .03, .028), .95))
    for a in (.4, 2.4, 4.3): c, s_ = math.cos(a), math.sin(a); o = tube([L(-13 + 1.9 * c - .8 * s_, -.6 + 1.9 * s_ + .8 * c, z + .22), L(-13 + 1.9 * c + .8 * s_, -.6 + 1.9 * s_ - .8 * c, z + .22)], .17, wood((.3, .24, .17)), res=8)
    for i in range(3): t = 2.094 * i; tube([L(-13 + .8 * math.cos(t), -.6 + .8 * math.sin(t), z), L(-13, -.6, z + 1.7)], .028, wood())
    lathe([(0, 0), (.17, .02), (.23, .14), (.20, .26), (.21, .28)], L(-13, -.6, z + .72), iron(), 28); tube([L(-13, -.6, z + 1.65), L(-13, -.6, z + 1.0)], .008, iron())
    line(L(-18.5, 5.2, z + 2.0), L(-11.0, 5.6, z + 2.1), 'cloth', 8, 25); [tube([L(u, v, z - .2), L(u, v, z + 2.15)], .045, wood()) for u, v in ((-18.5, 5.2), (-11.0, 5.6))]
    for i, (u, v) in enumerate(((-10.4, -1.0), (-10.0, -.6), (-17.2, -1.2), (-12.0, -5.6))): pot(L(u, v), .9 + .1 * (i % 3), ((.44, .25, .15), (.52, .42, .28))[i % 2])
    crate(L(-9.6, -1.6), rot=.4); basket(L(-14.7, .9, z), .23, .3, 'fish', 4)
    # what they cut on the big stone while they waited
    box((2.9, .9, 1.75), L(-7.8, 1.7, z - .15), stone(PALE, None, tide=False), (0, 0, -1.15), .16, 'mega'); tablet('campstone', 2.2, tuple(Vector(L(-7.8, 1.7, z + .25)) + Vector((-.46 * math.cos(.42), -.46 * math.sin(.42) + .0, 0))), -1.15, 62, thick=.05, tide=False)
    q = [L(-13 + rnd.gauss(0, 5), rnd.gauss(0, 4.5)) for _ in range(420)]; q = [p for p in q if math.hypot(p[0] - SX + 13, p[1] - SY + .6) > 2.4]; tufts(q[:200], .2, 91, leaf((.17, .165, .06)), 6); rosettes(q[200:300], .12, 92); plumes(q[300:], .34, 93)
def court2():
    """Ossel's tree. It took"""
    u, v = 1.5, -5.5; p = L(u, v, 10.62); tree((p[0], p[1], p[2] + .1), .66, 1.0, 21, 2.6, 2.7, 9000, True, clear=(p[0] - 2.0, p[1] + 2.2, 1.6)); court(p, 1.25, 170, 350, 1.0, 31); rnd = random.Random(3)
    for i in range(5): pot(L(u - 1.9 + .42 * i, v + 1.75 + .16 * (i % 2), 10.62), .72 + .07 * (i % 3), (.44, .25, .15) if i % 2 else (.52, .42, .28))
    scatter_petals(p[0], p[1] + .8, 10.63, 2.6, 160, 5); bells([(p[0] + rnd.gauss(0, 1.8), p[1] + rnd.gauss(0, 1.8), 10.6) for _ in range(34)], .46, 24); box((.9, .42, .40), L(u + 1.9, v + 2.0, 10.58), laid(LIME, False), (0, 0, .5), .05)
    q = [L(u + rnd.gauss(0, 3), v + rnd.gauss(0, 3)) for _ in range(260)]; tufts(q[:150], .2, 95, leaf((.16, .17, .06)), 6); rosettes(q[150:], .12, 96)
def shingle():
    """the south west beach: an old bronze buoy, driftwood, and the ribs of something the size of a hill"""
    rnd = random.Random(23); st = laid(LIME, True)
    for i in range(2600): a, d = rnd.random() * 6.283, 11 * rnd.random() ** (.95 if i % 3 else .6); u, v = -31 + d * math.cos(a), -10 + d * .8 * math.sin(a); z = ground2(u, v); z > 2.5 and pebble_(L(u, v, z + .02), rnd.uniform(.04, .15) * (2.4 if rnd.random() < .05 else 1), st, rnd)
    b = bronze(.8, .45); M = W2(-34.2, -6.4, ground2(-34.2, -6.4) + .75, .4) @ Matrix.Rotation(.6, 4, 'X'); ob = [lathe([(0, -1.3), (.5, -1.15), (1.05, -.5), (1.2, 0), (1.05, .5), (.5, 1.15), (.22, 1.3), (.22, 1.5), (0, 1.5)], (0, 0, 0), b, 56), lathe([(1.2, -.07), (1.32, -.07), (1.32, .07), (1.2, .07)], (0, 0, 0), bronze(.55, .4), 56)] + [tube([(1.07 * math.cos(t), 1.07 * math.sin(t), -.45), (1.21 * math.cos(t), 1.21 * math.sin(t), 0), (1.07 * math.cos(t), 1.07 * math.sin(t), .45)], .045, b) for t in np.linspace(0, 6.283, 9, False)]; at(M, ob)
    for i in range(16): p = Vector(L(-33.6 + i * .33, -7.2 - .5 * math.sin(i * .35))); p.z = ground2(p.x - SX, p.y - SY) + .06; o = tube([(.2 * math.cos(a), .115 * math.sin(a), 0) for a in np.linspace(0, 6.283, 14, False)], .038, iron(), res=6, cyclic=True); o.matrix_basis = Matrix.Translation(p) @ Matrix.Rotation(-.3, 4, 'Z') @ Matrix.Rotation(1.3 * (i % 2), 4, 'X')
    for i, (u, v, r, n) in enumerate(((-27.0, -13.5, .3, 3.2), (-26.4, -5.4, 1.7, 2.6), (-35.0, -13.0, .9, 3.6))): z = ground2(u, v); c, s_ = math.cos(r), math.sin(r); tube([L(u, v, z + .12), L(u + n * .5 * c, v + n * .5 * s_, z + .24), L(u + n * c, v + n * s_, z + .10)], .13, wood((.34, .29, .22)), res=8)
    for i in range(4):   # the same bronze ribs as on Thole's west shore
        y = -20 - i * 4.4; p = [(SX - 27 + 8.2 * math.cos(t), SY + y, .5 + 8.4 * math.sin(t)) for t in np.linspace(math.radians(10), math.radians((150, 172, 118, 88)[i]), 24)]; tube(p, .32, bronze(.5, .5), res=12)
def tower2():
    """the gauge house: poured by the first builders in one piece, patched by everyone since"""
    u, v = 24.5, .5; z = 23.6; p = L(u, v, z); a = math.pi; H = 13.0; st = stone(PALE, None, tide=False); R0, R1 = 4.3, 3.5
    c = lathe([(R0 + .9, -3), (R0 + .9, .2), (R0 + .25, .7)] + [(R0 + (R1 - R0) * t, .7 + (H - .7) * t) for t in np.linspace(0, 1, 20)] + [(R1 + .55, H + .1), (R1 + .62, H + .5), (R1 - .3, H + .55), (0, H + .55)], p, st, 96, name='poured'); 
    cu = prism([(q[0], q[1] - .01) for q in arch_pts(1.5, 2.9)], 2.6, (p[0] - R0 + .6, p[1], z + .5), None, (0, 0, -math.pi / 2), 0); cut(c, cu)
    voussoirs(1.5, 2.9, .5, (p[0] - R0 - .02, p[1], z + .48), laid(LIME, False), (0, 0, -math.pi / 2), .32, 11); leaf_door(1.48, 2.88, (p[0] - R0 + .34, p[1], z + .48), (0, 0, -math.pi / 2), line_=1.3)
    for i in range(3): box((2.0 - .2 * i, .62, .5), (p[0] - R0 - 1.35 + .5 * i, p[1], z - .30 + .27 * i), laid(LIME, False), (0, 0, math.pi / 2), .06)
    F = lambda t, zz, o=.0: Matrix.Translation((p[0] + (R0 + (R1 - R0) * (zz - .7) / (H - .7) + o) * math.cos(t), p[1] + (R0 + (R1 - R0) * (zz - .7) / (H - .7) + o) * math.sin(t), z + zz)) @ Matrix.Rotation(t + math.pi / 2, 4, 'Z') @ Matrix.Rotation(-.06, 4, 'X')
    ribs(F(a + .95, 3.6, .02), 2.4, 2.6, 41); ribs(F(a - 1.05, 7.4, .02), 1.8, 1.7, 43); patch(F(a - .62, 1.2, .02), 1.3, 1.0, 44); crack(F(a + .45, .8, .03), [(0, 9.5), (.25, 7.4), (-.15, 5.4), (.3, 3.2), (.05, 1.0)], 14, 45, .035, .0); vine(F(a + 1.5, .2, .06), 2.6, 8.0, 1900, 46)
    # marks up the outside: the height the sea has reached, one for every nine Wardens
    for i, hh in enumerate((1.0, 3.6, 5.6, 7.0, 8.0, 8.7, 9.1, 9.3, 9.25)): M = F(a + .30, hh, .02); o = box((.62 if i % 3 else .95, .05, .06), (0, 0, 0), bronze(.75, .4), bev=.01); o.matrix_basis = M
    tablet('gaugedoor', 1.7, (p[0] - R0 - .16, p[1], z + 3.95), -math.pi / 2, 62, thick=.12, tide=False)
    zt = z + H + .55
    for i in range(3): t = a + math.pi + i * 2.094; strand((p[0] + 2.75 * math.cos(t), p[1] + 2.75 * math.sin(t), zt), (p[0] + 2.5 * math.cos(t), p[1] + 2.5 * math.sin(t), zt + 3.5), .22, 1.0, laid(LIME, False))
    limpet(3.35, 2.6, (p[0], p[1], zt + 3.6), 33, rot=.6, off=.2); slab(cam_pts(6.2, 14, soft=.4, rot=0), .28, laid(LIME, False), Matrix.Translation((p[0], p[1], zt + 3.4)), .05)
    # the lamp that was: a ring of bronze leaves round a hearth
    lathe([(.0, 0), (.75, 0), (.8, .5), (.95, .85), (.9, .95), (.7, .8), (0, .7)], (p[0] + .9, p[1], zt), bronze(.5, .35), 40)
    for i in range(27): t = i * 2 * math.pi / 27; o = prism([(-.09, 0), (.09, 0), (.12, .5), (0, .8), (-.12, .5)], .02, (0, 0, 0), bronze(.35, .25), bev=0); o.matrix_basis = Matrix.Translation((p[0] + .9 + 1.0 * math.cos(t), p[1] + 1.0 * math.sin(t), zt + .8)) @ Matrix.Rotation(t + math.pi / 2, 4, 'Z') @ Matrix.Rotation(-.35, 4, 'X')
    pot((p[0] - 1.9, p[1] + 1.2, zt), .8); coil((p[0] - 1.4, p[1] - 1.8, zt), .26, 5, 31); box((1.1, .4, .42), (p[0] - 2.35, p[1] - .2, zt), laid(LIME, False), (0, 0, 1.55), .05)
    rnd = random.Random(37); q = []
    for _ in range(620):
        d, t = 5.2 + 7 * rnd.random(), rnd.random() * 6.283; x, y = u + d * math.cos(t), v + d * math.sin(t); g = ground2(x, y); g > 18 and not (x < u - 4 and abs(y - v) < 1.2) and q.append(L(x, y, g - .03))
    tufts(q[:270], .24, 97, leaf((.18, .17, .065)), 6); plumes(q[270:400], .36, 98); rosettes(q[400:500], .12, 99); bells(q[500:], .48, 90)
def slopes():
    rnd = random.Random(61); q = []
    for _ in range(5200):
        u, v = rnd.uniform(-36, 36), rnd.uniform(-25, 25); z = ground2(u, v)
        if z < 5.6 or math.hypot(u + 13, v) < 8 or math.hypot(u - 24, v) < 10 or math.hypot(u - 1.5, v + 5.5) < 4: continue
        if mnoise.noise(Vector((u * .1, v * .1, 9))) > -.2: q.append(L(u, v, z - .05))
    n = len(q); plumes(q[:n // 4], .6, 81); tufts(q[n // 4:n * 3 // 4], .38, 82, leaf((.18, .185, .07)), 6); rosettes(q[n * 3 // 4:], .26, 83)
    path2([(-6.4, .6, ground2(-6.4, .6) + .05), (-2, -1.4, 9.9), (3.6, -.6, 11.4), (9.0, 2.6, ground2(9.0, 2.6) + .1), (14.0, 1.6, ground2(14, 1.6) + .2), (18.4, .5, 23.62)], 1.4, 5); path2([(-17.0, -3.4, 8.3), (-21.4, -6.2, 6.6), (-25.4, -8.2, 5.0)], 1.3, 7)
    post_rail([L(8.0, 3.8), L(11.5, 4.2), L(15.5, 3.0)])
def strake(k=420): island2(k); sea_arch(); landing2(); camp(); court2(); shingle(); tower2(); slopes()
_e = lambda u, v, z: (SX + u, SY + v, z)
STRAKE = {'sland': _e(-14.4, 15.4, 4.88), 'scamp': _e(-12.4, 2.6, 8.36), 'scourt': _e(-.6, -3.2, 10.66), 'spath': _e(8.6, 2.2, ground2(8.6, 2.2) + .2), 'shead': _e(17.4, .2, 23.66), 'sbeach': _e(-29.4, -9.4, ground2(-29.4, -9.4) + .06), 'scrown': _e(22.4, .5, 23.6 + 13.55)}
SWET = ('land', 'bed', 'sea', 'r', 'land2', 'archrock')
