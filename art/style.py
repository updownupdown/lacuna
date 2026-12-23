"""The building habits of Thole: see docs/STYLE.md."""
from grit import *
LIME = (.60, .53, .42); PALE = (.68, .61, .49)

def cam_pts(s, n=8, cz=0, rot=0.0, soft=0.0):
    """the cam: a triangle of constant width s, one corner up. Starts at the lower right, runs anticlockwise"""
    V = [(s / 3 ** .5 * math.cos(math.radians(a) + rot), s / 3 ** .5 * math.sin(math.radians(a) + rot)) for a in (90, 210, 330)]; o = []
    for i in range(3):
        cx, cy = V[i]; a0 = math.radians((90 + 120 * i) + 150) + rot
        for k in range(n): a = a0 + math.radians(60) * k / n; x, y = cx + s * math.cos(a), cy + s * math.sin(a); r = math.hypot(x, y); m = 1 - soft + soft * s * .5 / r; o.append((x * m, y * m + cz))
    return o
def cam_r(t, s, rot=0.0, soft=0.0):
    """distance from the middle of a cam to its edge in direction t"""
    R = s / 3 ** .5; best = 1e9
    for i in range(3):
        a = math.radians(90 + 120 * i) + rot; cx, cy = R * math.cos(a), R * math.sin(a); b = math.cos(t) * cx + math.sin(t) * cy; best = min(best, b + math.sqrt(max(0, b * b - R * R + s * s)))
    return best * (1 - soft) + s * .5 * soft
@cached
def oldpaint(col, wear=.5, tide=False):
    q = N('oldpaint'); p = q.add('TexCoord').outputs['Object']; w = q.pos(); isl = q.add('NewGeometry').outputs['Random Per Island']
    mp = q.add('Mapping'); mp.inputs['Scale'].default_value = (9, 9, .8); q.l.new(p, mp.inputs['Vector']); g = q.noise(1.6, 9, .7, mp.outputs[0], .5)
    wd = q.ramp(g, [(.3, (.08, .065, .05)), (.52, (.27, .235, .19)), (.74, (.44, .41, .36))]); a = q.noise(3.4, 9, .75, w); m = q.ramp(q.math('ADD', q.math('MULTIPLY', a, .65), q.math('MULTIPLY', g, .35)), [(wear - .05, (1, 1, 1)), (wear + .05, (0, 0, 0))])
    c = q.mix(q.noise(1.2, 6, .6, w), tuple(x * .6 for x in col), tuple(min(1, x * 1.25) for x in col)); c = q.mix(m, wd, c); c = q.mix(1, c, q.ramp(isl, [(0, (.62,) * 3), (1, (1.2,) * 3)]), 'MULTIPLY'); c = q.mix(q.math('MULTIPLY', q.attr('wear'), .8, clamp=True), c, (.47, .43, .36)); c = q.mix(q.math('MULTIPLY', q.attr('pit'), .8, clamp=True), c, (.05, .04, .03)); r = .78
    if tide: k, z, _ = tide_mask(q); c = q.mix(q.math('MULTIPLY', k, .82), c, (.055, .06, .032)); r = q.math('SUBTRACT', .78, q.math('MULTIPLY', k, .35))
    return q.out(c, r, q.bump(q.math('ADD', g, q.math('MULTIPLY', m, .25)), .7, .015))
SEA_, SUN_ = (.045, .13, .16), (.50, .33, .13)
@cached
def laid(base=PALE, tide=True, odd=.055):
    """laid stone: every block its own piece"""
    q = N('laid'); p = q.pos(); isl = q.add('NewGeometry').outputs['Random Per Island']; of = q.add('VectorMath', operation='ADD'); q.l.new(p, of.inputs[0]); sc = q.add('CombineXYZ'); q.l.new(q.math('MULTIPLY', isl, 37), sc.inputs[0]); q.l.new(q.math('MULTIPLY', isl, 91), sc.inputs[2]); q.l.new(sc.outputs[0], of.inputs[1]); pp = of.outputs[0]
    med = q.noise(2.4, 9, .7, pp); fine = q.noise(24, 6, .72, p); pits = q.ramp(q.noise(19, 7, .72, pp), [(.60, (0, 0, 0)), (.72, (1, 1, 1))])
    col = q.ramp(med, [(.27, tuple(c * .42 for c in base)), (.5, base), (.74, tuple(min(1, c * 1.3) for c in base))])
    col = q.mix(1, col, q.ramp(isl, [(0, (.55, .54, .53)), (.3, (.84, .82, .79)), (.6, (1.02, .98, .92)), (1 - odd - .001, (1.16, 1.06, .92)), (1 - odd, (.80, .60, .47)), (1, (.92, .74, .60))]), 'MULTIPLY'); col = q.mix(q.math('MULTIPLY', pits, .20), col, (.13, .11, .085))
    dr = q.add('Mapping'); dr.inputs['Scale'].default_value = (1.7, 1.7, .11); q.l.new(p, dr.inputs['Vector']); col = q.mix(q.ramp(q.noise(1, 7, .68, dr.outputs[0]), [(.50, (0, 0, 0)), (.70, (.75,) * 3)]), col, (.105, .09, .07)); li = q.noise(5, 9, .74, p); col = q.mix(q.ramp(li, [(.61, (0, 0, 0)), (.66, (.6,) * 3)]), col, (.46, .37, .13)); col = q.mix(q.ramp(q.noise(7.5, 9, .74, pp), [(.63, (0, 0, 0)), (.67, (.7,) * 3)]), col, (.55, .54, .48))
    h = q.math('SUBTRACT', q.math('ADD', q.math('MULTIPLY', med, .6), q.math('MULTIPLY', fine, .22)), q.math('MULTIPLY', pits, .3)); r = .9; col, h = q.aged(col, h, pp, base)
    if tide:
        m, z, _ = tide_mask(q); salt = q.math('MULTIPLY', q.math('SUBTRACT', 1, q.math('MULTIPLY', q.math('ABSOLUTE', q.math('SUBTRACT', z, 4.75)), 2.0), clamp=True), q.ramp(q.noise(7, 7, .72, p), [(.40, (0, 0, 0)), (.62, (1, 1, 1))])); col = q.mix(q.math('MULTIPLY', salt, 0 if INDOORS else .7), col, (.74, .71, .64))
        shell = q.math('MULTIPLY', q.math('SUBTRACT', 1, q.math('MULTIPLY', q.math('ABSOLUTE', q.math('SUBTRACT', z, 3.5)), 1.1), clamp=True), q.ramp(q.noise(30, 3, .6, p), [(.52, (0, 0, 0)), (.58, (1, 1, 1))])); weed = q.ramp(q.noise(7, 8, .7, p), [(.3, (.026, .032, .016)), (.55, (.072, .078, .034)), (.75, (.16, .14, .08))]); weed = q.mix(q.math('MULTIPLY', shell, .85), weed, (.56, .53, .47)); col = q.mix(q.math('MULTIPLY', m, .93), col, weed); r = q.math('SUBTRACT', .9, q.math('MULTIPLY', m, .42)); h = q.math('ADD', h, q.math('MULTIPLY', q.math('MULTIPLY', q.noise(18, 6, .7, p), m), .6))
    return q.out(col, r, q.bump(h, .95, .07))

def span_cut(x0, x1, cuts):
    s = [(x0, x1)]
    for a, b in cuts: s = [t for (p, q) in s for t in ((p, min(q, a)), (max(p, b), q)) if t[1] - t[0] > .06]
    return s
def arch_half(z, w, h):
    """half width of a round-headed opening at height z above its foot"""
    if z < 0 or z > h: return 0
    r = w / 2; s = h - r; return r if z <= s else math.sqrt(max(0, r * r - (z - s) ** 2))
def masonry(face, ext, H, openings=(), seed=0, bh=.44, bw=(.55, 1.35), mat=None, depth=.24, miss=.012, rough=1.0, z0=0.0):
    """real blocks over a surface. face(x, z) -> (point, outward normal); ext(z) -> (x0, x1); openings: (x, z, w, h)"""
    rnd = random.Random(seed); v, f = [], []; z = z0; j = 0
    while z < H - .05:
        h = min(bh * rnd.uniform(.72, 1.28), H - z); h = H - z if H - z - h < .14 else h; zm = z + h / 2; cuts = []
        for ox, oz, ow, oh in openings:
            k = max(arch_half(zz - oz, ow, oh) for zz in (z + .02, zm, z + h - .02))
            if k > 0: cuts.append((ox - k, ox + k))
        for a, b in span_cut(*ext(zm), cuts):
            x = a; first = True
            while x < b - .01:
                w = rnd.uniform(*bw) * (rnd.uniform(.4, .8) if first and j % 2 else 1); first = False; w = b - x if b - x - w < .24 else w; g = rnd.uniform(.005, .016) * rough; pr = rnd.gauss(0, .012) * rough + (.035 if rnd.random() < .05 else 0); q = rnd.random()
                if q > miss:
                    i = len(v); sk = [rnd.gauss(0, .011) * rough for _ in range(8)]; cor = [(x + g + sk[0], z + g + sk[1]), (x + w - g + sk[2], z + g + sk[3]), (x + w - g + sk[4], z + h - g + sk[5]), (x + g + sk[6], z + h - g + sk[7])]; chip = rnd.randrange(4) if rnd.random() < .22 else -1
                    for dd in (1, 0):
                        for ci, (cx, cz) in enumerate(cor):
                            p, n = face(cx, cz); e = -depth if dd else pr + rnd.gauss(0, .006) * rough - (rnd.uniform(.04, .13) if ci == chip else 0); v.append(tuple(p + n * e))
                    f += [(i + 3, i + 2, i + 1, i), (i + 4, i + 5, i + 6, i + 7), (i, i + 1, i + 5, i + 4), (i + 1, i + 2, i + 6, i + 5), (i + 2, i + 3, i + 7, i + 6), (i + 3, i, i + 4, i + 7)]
                x += w
        z += h; j += 1
    me = bpy.data.meshes.new('masonry'); me.from_pydata(v, [], f); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = link(me, 'masonry', mat or laid()); b = bevel(o, .028, 2, 25); b.modifiers[-1].affect = 'EDGES'; return o
def flat_face(M, lean=0.0, belly=.04, seed=0):
    """a tired plane: M maps local x along, z up, -y outward"""
    R3 = M.to_3x3(); n0 = R3 @ Vector((0, -1, 0))
    def face(x, z): k = belly * (mnoise.noise(Vector((x * .22 + seed, z * .3, seed * 1.7)))) * 2.2 - lean * z; return M @ Vector((x, -k, z + .05 * mnoise.noise(Vector((x * .16, seed, 3))))), n0
    return face
def dark(): return flat((.035, .03, .024), .95)
def wall(M, L, H, openings=(), thick=1.0, seed=0, lean=0.0, mat=None, both=True, **k):
    """a free wall of blocks with a dark core"""
    core = box((L - .1, thick - .22, H - .06), (0, 0, 0), dark(), bev=0, name='core'); core.matrix_basis = M @ core.matrix_basis
    for ox, oz, ow, oh in openings: c = prism([(ox + a, oz + b - .02) for a, b in arch_pts(ow + .1, oh + .05)], thick * 3, (0, 0, 0), None, bev=0, name='cutter'); c.matrix_basis = M @ c.matrix_basis; cut(core, c)
    F = M @ Matrix.Translation((0, -thick / 2, 0)); masonry(flat_face(F, lean, seed=seed), lambda z: (-L / 2, L / 2), H, openings, seed, mat=mat, **k)
    if both: B = M @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((0, -thick / 2, 0)); masonry(flat_face(B, -lean, seed=seed + 5), lambda z: (-L / 2, L / 2), H, [(-a, b, c_, d) for a, b, c_, d in openings], seed + 9, mat=mat, **k)
def crack(M, pts, n=5, seed=0, w=.022, off=.045, staple_=True, fresh=0):
    """a crack across a face, and the bronze stitches that hold it. M: local x along, z up, -y outward"""
    rnd = random.Random(seed); P = []
    for (a, b), (c, d) in zip(pts, pts[1:]):
        for i in range(6): t = i / 6; P.append((a + (c - a) * t + rnd.uniform(-.03, .03), b + (d - b) * t + rnd.uniform(-.03, .03)))
    P.append(pts[-1]); v, f = [], []; m = len(P)
    for i, (x, z) in enumerate(P): t = min(i, m - 1 - i) / (m / 2); k = w * (.25 + 1.1 * t) * rnd.uniform(.6, 1.4); v += [(x - k, -off, z), (x + k, -off, z)]
    o = mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(m - 1)], 'crack', flat((.012, .010, .008), 1)); o.matrix_basis = M
    if staple_:
        for i in range(n):
            k = min(m - 2, int((i + .5) * m / n)); x, z = P[k]; dx, dz = P[k + 1][0] - x, P[k + 1][1] - z; a = math.atan2(dz, dx) + math.pi / 2 + rnd.uniform(-.25, .25); L = rnd.uniform(.10, .17); b = bronze(rnd.choice([.3, .6, .85]), .32)
            if rnd.random() < .1: continue
            for q in (tube([(x - L * math.cos(a), -off - .012, z - L * math.sin(a)), (x + L * math.cos(a), -off - .012, z + L * math.sin(a))], .0135, b), *[lathe([(0, 0), (.032, 0), (.028, .022), (0, .03)], (x + s * L * math.cos(a), -off + .006, z + s * L * math.sin(a)), b, 12, (math.pi / 2, 0, 0)) for s in (-1, 1)]): q.matrix_basis = M @ q.matrix_basis
def scratches(M, seed=0, kind=('tally', 'boat', 'man'), off=.05, s=1.0):
    """what people scratched where the Warden would not look"""
    rnd = random.Random(seed); m = flat((.80, .75, .64), .95); x = 0
    def st(pts): o = tube([(px * s + rnd.gauss(0, .003), -off, pz * s + rnd.gauss(0, .003)) for px, pz in pts], .0045, m, res=3); o.matrix_basis = M
    for k in kind:
        if k == 'tally':
            for r in range(rnd.randint(2, 3)):
                for i in range(rnd.randint(9, 15)): st([(x + i * .033, r * .10), (x + i * .033 + rnd.uniform(-.008, .008), r * .10 + .07)])
            x += .60
        if k == 'boat': st([(x, .08), (x + .06, .02), (x + .26, .02), (x + .32, .09), (x, .08)]); st([(x + .16, .08), (x + .165, .30)]); st([(x + .165, .30), (x + .27, .13), (x + .165, .12)]); x += .44
        if k == 'man':
            for i in range(rnd.randint(1, 3)): st([(x + .05 + .022 * math.cos(a), .26 + .022 * math.sin(a)) for a in np.linspace(0, 6.4, 10)]); st([(x + .05, .24), (x + .05, .12), (x + .01, 0)]); st([(x + .05, .12), (x + .09, 0)]); st([(x - .01, .15), (x + .05, .20), (x + .12, .22 + .03 * i)]); x += .17
            x += .1
        if k == 'face':  # a scowling Warden
            st([(x + .13 + .11 * math.cos(a), .15 + .13 * math.sin(a)) for a in np.linspace(0, 6.3, 18)]); st([(x + .06, .21), (x + .11, .18)]); st([(x + .20, .21), (x + .15, .18)]); st([(x + .08, .08), (x + .13, .11), (x + .19, .08)]); st([(x - .02, .01), (x + .29, .31)]); st([(x - .01, .30), (x + .28, .0)]); x += .4

def strand(p0, p1, r=.16, turn=.8, mat=None, caps=True, n=16):
    """three thin things twisted together"""
    a, b = Vector(p0), Vector(p1); d = b - a; q = d.to_track_quat('Z', 'Y').to_matrix(); m = mat or laid(LIME, True)
    for k in range(3):
        pts = []
        for i in range(n + 1): t = i / n; an = 2 * math.pi * k / 3 + turn * 2 * math.pi / 3 * t * 2; e = r * (.56 + .22 * (2 * t - 1) ** 2); pts.append(tuple(a + d * t + q @ Vector((e * math.cos(an), e * math.sin(an), 0))))
        tube(pts, r * .52, m, res=14)
    if caps:
        for p, s in ((a, 1), (b, -1)): slab(cam_pts(r * 4.4, 8, soft=.3), .16, m, Matrix.Translation(p + Vector((0, 0, 0 if s > 0 else -.16))) @ Matrix.Rotation(turn, 4, 'Z'), .03)
def slab(pts, h, mat, M=None, bev=.03, name='slab'):
    """outline (x, y) raised by h"""
    n = len(pts); o = mesh([(x, y, 0) for x, y in pts] + [(x, y, h) for x, y in pts], [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], name, mat); box_uv(o); bevel(o, bev)
    if M: o.matrix_basis = M
    return o
def split_round(r, M, mat=None, t=.02):
    """ring with a level bar: M local x along, z up"""
    b = mat or bronze(.5, .32); o = [tube([(r * math.cos(a), 0, r * math.sin(a)) for a in np.linspace(0, 6.2832, 28, False)], t, b, cyclic=True), tube([(-r * 1.45, 0, 0), (r * 1.45, 0, 0)], t, b)]
    for q in o: q.matrix_basis = M @ q.matrix_basis
def limpet(r, h, loc, seed=0, rings=6, miss=.035, off=.2, rot=0.0, plan=None):
    """a bronze cap of 27 ribs, plated and replated"""
    x0, y0, z0 = loc; rnd = random.Random(seed); n = 27; pl = plan or (lambda t: 1.0); ap = Vector((math.cos(rot) * r * off, math.sin(rot) * r * off, 0)); ms = [bronze(.95, .5), bronze(.8, .42), bronze(.95, .55), bronze(.55, .36), lead()]
    def P(a, t, e=0): k = (1 - t) ** .62 * (1 - .06 * t) + .02; q = r * k * pl(a) * (1 + .012 * math.sin(3 * a + seed)) + e; return Vector((x0, y0, z0)) + ap * t + Vector((q * math.cos(a), q * math.sin(a), h * t + e * .5 - .05 * math.sin(2 * a + seed) * (1 - t)))
    v = [tuple(P(a, t, -.10)) for t in np.linspace(0, 1, 9) for a in np.linspace(0, 2 * math.pi, 54, False)]; mesh(v, [(j * 54 + i, j * 54 + (i + 1) % 54, (j + 1) * 54 + (i + 1) % 54, (j + 1) * 54 + i) for j in range(8) for i in range(54)], 'under', dark(), True)
    T = [0, .13, .28, .44, .61, .79, 1.0] if rings == 6 else list(np.linspace(0, 1, rings + 1)); fs = {}
    for j in range(rings):
        for i in range(n):
            if rnd.random() < miss * (1.6 if j < 3 else .6): continue
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; g = .006; e = rnd.uniform(0, .016) + (.012 if j % 2 else 0); lift = rnd.uniform(.03, .09) if rnd.random() < .04 else 0; mi = 4 if rnd.random() < .05 else rnd.choice([0, 0, 0, 1, 1, 2, 2, 3]); v, f = fs.setdefault(mi, ([], [])); k = len(v); t0, t1 = max(0, T[j] - .012), T[j + 1] - .002
            for tt, ee in ((t0, e + lift), (t1, e - .004)):
                for q in range(4): a = a0 + (a1 - a0) * q / 3; v.append(tuple(P(a, tt, ee + .022 * math.sin(math.pi * q / 3))))
            f += [(k + q, k + q + 1, k + q + 5, k + q + 4) for q in range(3)]
    for mi, (v, f) in fs.items(): o = mesh(v, f, 'plates', ms[mi], True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .018; s.offset = 0
    for i in range(n): a = 2 * math.pi * i / n; tube([tuple(P(a, t, .012)) for t in np.linspace(-.02, .97, 10)], .024 + .012 * (i % 9 == 0), bronze(.7, .4), res=5)
    tube([tuple(P(a, 0, .03 + .02 * math.cos(27 * a))) for a in np.linspace(0, 2 * math.pi, 162, False)], .05, bronze(.8, .42), cyclic=True); T0 = P(0, 1.0); c = Vector((x0, y0, z0 + h)) + ap; lathe([(.16, -.12), (.2, .0), (.10, .10), (.05, .4), (.04, .8)], tuple(c), bronze(.6, .35), 24); split_round(.26, Matrix.Translation(c + Vector((0, 0, 1.05))) @ Matrix.Rotation(rot + .6, 4, 'Z'), t=.028)

def hull(w, d, h, M, seed=0, over=.42, sag=1.0, patched=True, tide=False, prow=True, mats=None):
    """a roof that was a boat: keel up, ribs showing under the eaves. w along the ridge (local x)"""
    rnd = random.Random(seed); L = w / 2 + over; ms = mats or [oldpaint(SEA_, .44, tide), oldpaint(SEA_, .56, tide), oldpaint((.33, .29, .23), .4, tide), oldpaint((.33, .29, .23), .4, tide), oldpaint(SUN_, .43, tide), oldpaint((.30, .10, .06), .42, tide)]; sd = rnd.random() * 90
    def S(u, v, e=0):
        """u along -1..1, v across -1..1 (0 at the keel)"""
        b = (d / 2 + over) * (1 - .30 * abs(u) ** 2.6); hh = h * (1 + .16 * u * u) - sag * .16 * h * (1 - u * u) * (.5 + mnoise.noise(Vector((sd, 1, 0)))); a = abs(v); z = hh * (1 - a ** 1.75) - .20 * a ** 4; y = math.copysign(a ** .94, v) * b; dp = .07 * sag * mnoise.noise(Vector((u * 2.2 + sd, v * 2, seed))); return Vector((u * L * (1 + .05 * (1 - a)), y, z + dp + e))
    mk = lambda v, f, nme, m, sm=False: setattr(mesh(v, f, nme, m, sm), 'matrix_basis', M)
    k = 14; g = [(i / k * 2 - 1, j / 8 * 2 - 1) for j in range(9) for i in range(k + 1)]; mk([tuple(S(u * .98, v * .97, -.09)) for u, v in g], [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(8) for i in range(k)], 'lining', dark(), True)
    n = max(6, int(math.hypot(d / 2, h) / .21)); B = {}
    for sg in (-1, 1):
        for s in range(n):
            v0, v1 = (s / n), (s + 1.16) / n; u = -1.0
            while u < .995:
                du = rnd.uniform(.35, .9) * 2 / max(1.6, w / 1.8); u1 = min(1, u + du); u1 = 1 if 1 - u1 < .12 else u1
                if rnd.random() > (.05 if s > 1 else .0) * sag:
                    m = rnd.choice(ms) if rnd.random() > .05 else lead(); vv, ff = B.setdefault(m.name, (m, [], []))[1:]; c = len(vv); q = 5; lift = rnd.uniform(.0, .02); dr = rnd.gauss(0, .006)
                    for i in range(q + 1):
                        uu = u + .006 + (u1 - u - .012) * i / q
                        for vv_, e in ((v0, .018), (min(1.06, v1 + dr), .036 + lift)): vv.append(tuple(S(uu, sg * vv_, e)))
                    ff += [(c + 2 * i, c + 2 * i + 2, c + 2 * i + 3, c + 2 * i + 1) for i in range(q)]
                u = u1
    for m, vv, ff in B.values(): o = mesh(vv, ff, 'strakes', m); o.matrix_basis = M; t = o.modifiers.new('s', 'SOLIDIFY'); t.thickness = .026; t.offset = 0
    kw = oldpaint((.33, .29, .23), .35, tide); e = .55 if prow else .15; K = [S(u, 0, .07) for u in np.linspace(-1, 1, 15)]; K = [K[0] + Vector((-e * t, 0, .5 * e * t * t + .05)) for t in (1, .66, .33)] + K + [K[-1] + Vector((e * t, 0, .5 * e * t * t + .05)) for t in (.33, .66, 1)]
    o = tube([tuple(p) for p in K], .075, kw); o.matrix_basis = M
    if prow:
        for p in (K[0], K[-1]): o = lathe([(0, -.10), (.09, -.08), (.11, .02), (.06, .12), (0, .14)], tuple(p), bronze(.7, .4), 16); o.matrix_basis = M @ o.matrix_basis
    for i in range(int(w / .8) + 1):
        u = -.9 + 1.8 * i / max(1, int(w / .8))
        for sg in (-1, 1): o = tube([tuple(S(u, sg * a, -.12)) for a in np.linspace(.62, 1.04, 6)], .032, kw); o.matrix_basis = M
    if patched:
        for i in range(rnd.randint(2, 4)):
            u, v, du, dv = rnd.uniform(-.8, .5), rnd.uniform(.12, .6) * rnd.choice([-1, 1]), rnd.uniform(.2, .42), rnd.uniform(.18, .34); q = 6; m = rnd.choice([lead(), lead(), sailcloth(), sailcloth((.32, .13, .09)), bronze(.8, .45)]); mk([tuple(S(u + du * a / q, v + math.copysign(dv, v) * b / q, .062 + .01 * math.sin(a * 2 + b))) for b in range(q + 1) for a in range(q + 1)], [(b * (q + 1) + a, b * (q + 1) + a + 1, (b + 1) * (q + 1) + a + 1, (b + 1) * (q + 1) + a) for b in range(q) for a in range(q)], 'patch', m, True)
        for u in (rnd.uniform(-.7, -.2), rnd.uniform(.2, .7)): o = tube([tuple(S(u + .03 * math.sin(a * 6), a, .075)) for a in np.linspace(-1.05, 1.05, 17)], .016, ropem()); o.matrix_basis = M
        for sg in (-1, 1):
            for u in (-.45, .5): p = S(u, sg * 1.06, -.25); o = lathe([(0, -.16), (.10, -.13), (.13, 0), (.09, .13), (0, .15)], tuple(p), laid(LIME, tide), 12); o.matrix_basis = M @ o.matrix_basis
    return S

def leaf_door(w, h, loc, rot, mat=None, ajar=0, studs=True, thick=.10, line_=1.15, tide=None):
    """two leaves, parted at the waterline: sea paint below, sun paint above"""
    tide = tide if tide is not None else (mat is not None and 'wood' in mat.name and False); M = Matrix.Translation(loc) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X'); H = Matrix.Translation((-w / 2, 0, 0)) @ Matrix.Rotation(ajar, 4, 'Z') @ Matrix.Translation((w / 2, 0, 0)); rnd = random.Random(int(loc[0] * 31 + loc[1] * 17) & 9999); r = w / 2; n = max(4, int(w / .19)); metal = mat is not None and 'bronze' in mat.name
    lo, hi = (mat, mat) if metal else (oldpaint(SEA_, .55, tide), oldpaint(SUN_, .50, tide)); tot = lambda x: h - r + math.sqrt(max(0, r * r - min(x * x, r * r))); xs = [-r]
    while xs[-1] < r - .1: xs.append(min(r, xs[-1] + rnd.uniform(.12, .25)))
    xs[-1] = r; ob = []
    for x0, x1 in zip(xs, xs[1:]):
        z0, z1 = tot(x0), tot(x1); y = rnd.gauss(0, .008)
        ob.append(prism([(x0 + .006, .01 + rnd.uniform(0, .04)), (x1 - .006, .01 + rnd.uniform(0, .04)), (x1 - .006, line_ - .03), (x0 + .006, line_ - .03)], thick, (0, y, 0), lo, bev=.010, name='plank'))
        if min(z0, z1) > line_ + .06: ob.append(prism([(x0 + .006, line_ + .03), (x1 - .006, line_ + .03), (x1 - .006, z1), (x0 + .006, z0)], thick, (0, y * .5, 0), hi, bev=.010, name='plank'))
    b = bronze(.35, .3); ob.append(box((w * .99, thick + .07, .085), (0, 0, line_ - .042), b, bev=.012))
    if studs:
        for z in (.34, .80, line_ + .42): 
            hw = min(r * .95, math.sqrt(max(.01, r * r - max(0, z - (h - r)) ** 2)) * .93); ob.append(box((hw * 2, .025, .07), (0, -thick / 2 - .014, z), bronze(.75, .4), bev=.008)); ob += [lathe([(0, 0), (.022, 0), (.018, .018), (0, .024)], (-hw + hw * 2 * (i + .5) / 6, -thick / 2 - .026, z + .035), b, 10, (math.pi / 2, 0, 0)) for i in range(6)]
        for sg in (-1, 1): q = tube([(.10 * math.cos(a), 0, .10 * math.sin(a)) for a in np.linspace(0, 6.283, 22, False)], .014, bronze(.05, .2, (.6, .4, .17)), cyclic=True); q.matrix_basis = Matrix.Translation((r * .55, -thick / 2 - .05, line_ + sg * .20 - .05)); ob.append(q)
    for o in ob: o.matrix_basis = M @ H @ o.matrix_basis
def cam_window(r, loc, rot, glow=None, bar=True, frame=None, shut=None):
    """a window in the shape of the cam, parted by a bar; the lower part is shuttered"""
    M = Matrix.Translation(loc) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X'); s = r * 2.05; A, B = cam_pts(s, 9), cam_pts(s * 1.36, 9, soft=.12); n = len(A); rnd = random.Random(int(loc[0] * 53 + loc[1] * 29 + loc[2] * 7) & 9999); fm = frame or laid(LIME, True); ob = []
    v = [(x, y, z) for y, P in ((.10, A), (-.14, A), (-.17, B), (.14, B)) for x, z in P]; ob.append(mesh(v, [(k * n + i, k * n + (i + 1) % n, ((k + 1) % 4) * n + (i + 1) % n, ((k + 1) % 4) * n + i) for k in range(4) for i in range(n)], 'frame', fm)); bevel(ob[-1], .02)
    ob.append(prism(A, .02, (0, .09, 0), flat((1, .62, .28), .4, 0, glow) if glow else flat((.018, .024, .028), .10), bev=0)); zb = -s * .05; b = bronze(.6, .36)
    if bar:
        hw = max(x for x, z in A if abs(z - zb) < s * .13); ob.append(box((hw * 2, .07, .055), (0, .02, zb - .027), b, bev=.01)); low = [p for p in A if p[1] < zb]; x0 = min(p[0] for p in low); x1 = max(p[0] for p in low); k = max(3, int((x1 - x0) / .11)); pm = oldpaint(SEA_, .5)
        zlow = lambda x: min((z for (xa, z) in low if abs(xa - x) < s * .16), default=zb)
        for i in range(k):
            if rnd.random() < .12: continue
            xa, xb = x0 + (x1 - x0) * i / k + .004, x0 + (x1 - x0) * (i + 1) / k - .004; ob.append(prism([(xa, zlow(xa)), (xb, zlow(xb)), (xb, zb - .03), (xa, zb - .03)], .035, (0, .035, 0), pm, bev=.005))
        for sg in (-1, 1): ob.append(tube([(sg * s * .13, .03, zb), (sg * s * .13, .03, s * .44)], .014, b))
    for o in ob: o.matrix_basis = M @ o.matrix_basis
def post_rail(pts, h=.95, mat=None, step=1.9):
    """three-strand posts, curved outward, with worn rope between"""
    rnd = random.Random(int(pts[0][0] * 10) & 999); b = bronze(.6, .36)
    for a, c in zip(pts, pts[1:]):
        a, c = Vector(a), Vector(c); n = max(1, int((c - a).length / step)); d = (c - a).normalized(); o = Vector((-d.y, d.x, 0)); top = []
        for i in range(n + 1):
            p = a.lerp(c, i / n); ln = rnd.gauss(0, .05); tp = p + o * (.10 + ln) + d * rnd.gauss(0, .04) + Vector((0, 0, h)); top.append(tp)
            if rnd.random() < .08: tube([tuple(p), tuple(p.lerp(tp, .55))], .035, b); top[-1] = None; continue
            for k in range(3): tube([tuple(p + (tp - p) * t - o * .10 * math.sin(math.pi * t) + Vector((math.cos(k * 2.094 + t * 2.4), math.sin(k * 2.094 + t * 2.4), 0)) * .030) for t in np.linspace(0, 1, 8)], .021, b, res=6)
            split_round(.062, Matrix.Translation(tp + Vector((0, 0, .06))) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z'), b, .013)
        for hh in (0, .42):
            tt = [t for t in top if t is not None]
            for p, q in zip(tt, tt[1:]): s = rnd.uniform(.10, .26); tube([tuple(p.lerp(q, t) + Vector((0, 0, -hh - s * 4 * t * (1 - t)))) for t in np.linspace(0, 1, 9)], .017, ropem(), res=5)
def pot3(loc, s=1.0, col=(.46, .25, .15), broken=False, rot=(0, 0, 0)):
    """three feet, three ears, a cam for a mouth"""
    p = [(.05, .10), (.12, .11), (.20, .20), (.225, .32), (.19, .42), (.11, .50), (.095, .56), (.125, .61)]; p = p[:5] if broken else p; p = p + [(r * .86, z - .006) for r, z in reversed(p[1:])]; m = plaster(col); M = Matrix.Translation(loc) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Scale(s, 4); ob = [lathe([(0, .10)] + p, (0, 0, 0), m, 30)]
    for k in range(3):
        a = 2.094 * k + s; c, q = math.cos(a), math.sin(a); ob.append(tube([(.11 * c, .11 * q, .14), (.155 * c, .155 * q, .06), (.15 * c, .15 * q, 0)], .022, m))
        if not broken: ob.append(tube([(.11 * c, .11 * q, .52), (.19 * c, .19 * q, .53), (.235 * c, .235 * q, .46), (.205 * c, .205 * q, .39)], .015, m))
    o = tube([(.222 * math.cos(a), .222 * math.sin(a), .325) for a in np.linspace(0, 6.283, 30, False)], .007, flat((.05, .09, .10), .8), cyclic=True); ob.append(o)
    for o in ob: o.matrix_basis = M @ o.matrix_basis
def hut(w, d, h, loc, rot=0, tide=True, rh=None, win=2, doorx=0, base=PALE, doors=True, dshut=True, chimney=True, seed=None):
    """a house: battered walls of laid stone, timber ribs outside, a boat for a roof"""
    seed = seed if seed is not None else int(abs(loc[0] * 13 + loc[1] * 7)) % 997; rnd = random.Random(seed); M = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(rnd.gauss(0, .012), 4, 'X') @ Matrix.Rotation(rnd.gauss(0, .012), 4, 'Y'); mt = laid(base, tide); bt = .075; rh = (rh or d * .42) * 1.12
    core = box((w - .5 - h * bt, d - .5 - h * bt, h), (0, 0, 0), dark(), bev=0); core.matrix_basis = M
    for k, (L, D) in enumerate(((w, d), (d, w), (w, d), (d, w))):
        F = M @ Matrix.Rotation(k * math.pi / 2, 4, 'Z') @ Matrix.Translation((0, -D / 2, 0)); op = []
        if k == 0:
            if doors: op.append((doorx, 0, 1.25, 2.26))
            op += [(x, h * .62 - .36, .70, .74) for x in np.linspace(-w / 2 + .9, w / 2 - .9, win + 1) if not doors or abs(x - doorx) > 1.1]
        masonry(flat_face(F, bt, .05, seed + k), lambda z, L=L: (-L / 2 + z * bt, L / 2 - z * bt), h, op, seed + k, .38, (.42, 1.0), mt, .22, .02)
    F = M @ Matrix.Translation((0, -d / 2, 0))
    if doors:
        p = F @ Vector((doorx, .10, 0)); voussoirs(1.22, 2.24, .30, tuple(F @ Vector((doorx, .06, 0))), laid(LIME, tide), (0, 0, rot), .24, 9); leaf_door(1.18, 2.2, tuple(F @ Vector((doorx, .24, 0))), (0, 0, rot), None, 0 if dshut else 1.2, tide=tide); slab([(-.8, -.45), (.8, -.45), (.7, .2), (-.7, .2)], .15, laid(LIME, tide), F @ Matrix.Translation((doorx, -.05, -.06)), .05)
    for x in [x for x in np.linspace(-w / 2 + .9, w / 2 - .9, win + 1) if not doors or abs(x - doorx) > 1.1]: cam_window(.36, tuple(F @ Vector((x, h * .62 * bt - .02, h * .62))), (0, 0, rot), frame=laid(LIME, tide))
    # ribs from the ground to the eaves
    kw = oldpaint((.33, .29, .23), .35, tide); top = Vector((0, 0, h))
    for sg in (-1, 1):
        for x in (np.linspace(-w / 2 + .15, w / 2 - .15, max(3, int(w / 1.7) + 1))):
            if doors and sg < 0 and abs(x - doorx) < 1.0: continue
            tube([tuple(M @ Vector((x, sg * (d / 2 + .42 * (1 - t) ** 2 + .05 - bt * h * t * .9), h * t * 1.02))) for t in np.linspace(0, 1, 8)], .062, kw)
    S = hull(w, d - bt * h * 2 + .2, rh, M @ Matrix.Translation(top), seed, .45, tide=tide)
    for sg in (-1, 1):  # gable ends boarded with what there was
        for i in range(int(d / .24)):
            y0 = -d / 2 + .15 + i * .24; y1 = y0 + .23; e = d / 2 + .1
            z0, z1 = (max(.0, rh * 1.05 * (1 - (abs(y) / e) ** 1.75) - .16) for y in (y0, y1))
            if max(z0, z1) > .1: o = prism([(y0, -.05), (y1, -.05), (y1, z1), (y0, z0)], .05, (0, 0, 0), rnd.choice([oldpaint(SUN_, .5, tide), oldpaint(SUN_, .45, tide), oldpaint((.33, .29, .23), .4, tide), oldpaint(SEA_, .46, tide)]), bev=.006); o.matrix_basis = M @ Matrix.Translation((sg * (w / 2 - bt * h - .12), 0, h)) @ Matrix.Rotation(math.pi / 2, 4, 'Z')
        if d > 3.4: split_round(.20, M @ Matrix.Translation((sg * (w / 2 - bt * h - .07), 0, h + rh * .45)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), t=.022)
    if chimney: 
        c = M @ Matrix.Translation((w / 2 - .7, d * .14, h * .8)); o = lathe([(.34, 0), (.27, rh + .7), (.36, rh + .8), (.34, rh + 1.0), (.22, rh + 1.0)], (0, 0, 0), plaster((.42, .34, .26)), 20); o.matrix_basis = c; 
        for k in range(3): o = tube([(.22 * math.cos(2.09 * k), .22 * math.sin(2.09 * k), rh + 1.0), (.10 * math.cos(2.09 * k), .10 * math.sin(2.09 * k), rh + 1.42)], .02, iron()); o.matrix_basis = c
        o = lathe([(0, 1.0), (.33, .86), (.34, .9), (0, 1.06)], (0, 0, rh + .5), bronze(.7, .4), 20); o.matrix_basis = c @ o.matrix_basis
    if rnd.random() < .7: a = rnd.uniform(-w * .3, w * .3); crack(F, [(a, h * .92), (a + rnd.uniform(-.4, .4), h * .5), (a + rnd.uniform(-.5, .5), h * .12)], 6, seed, off=-.02 + .0)
    return M
def pavilion(loc, r, h, seed=0, rot=0.0, n=6):
    """open cap on twisted columns"""
    x, y, z = loc; st = laid(LIME, True); slab(cam_pts(r * 2.55, 14, soft=.45), .35, st, Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, 'Z'), .06)
    for i in range(n): a = 2 * math.pi * (i + .5) / n + rot * 0; p = (x + r * .92 * math.cos(a), y + r * .92 * math.sin(a), z + .35); strand(p, (x + r * .86 * math.cos(a + .06), y + r * .86 * math.sin(a + .06), z + .35 + h), .155, .8 + .1 * (i % 2), st)
    zt = z + .35 + h; pts = cam_pts(r * 2.3, 12, soft=.6); v = [(px * k, py * k, zz) for k, zz in ((.78, 0), (1.0, 0), (1.05, .12), (1.03, .34), (.78, .34)) for px, py in pts]; m = len(pts); o = mesh(v, [(j * m + i, j * m + (i + 1) % m, ((j + 1) % 5) * m + (i + 1) % m, ((j + 1) % 5) * m + i) for j in range(5) for i in range(m)], 'ring', st); o.location = (x, y, zt); bevel(o, .03); limpet(r * 1.12, r * .92, (x, y, zt + .32), seed, rot=2.2); return zt
def cam_tower(loc, s, H, door_a, seed=0, soft=.3, batter=.045, mat=None, openings=(), lean=(0, 0), bh=.42):
    """tower on a cam plan. One flat side faces door_a. returns surface function"""
    x, y, z = loc; rot = door_a - math.pi / 2 + math.pi  # a side lies opposite a corner
    def edge(t, zz): return cam_r(t, s, rot, soft) - batter * zz + .28 * max(0, 1 - zz / .7) ** 2
    A = np.linspace(0, 2 * math.pi, 721); R = [cam_r(t, s, rot, soft) for t in A]; seg = np.hypot(np.diff(R * np.cos(A)), np.diff(R * np.sin(A))); arc_ = np.concatenate([[0], np.cumsum(seg)]); tot = arc_[-1]; a0 = door_a - math.pi
    def ang(q): return a0 + float(np.interp((q + tot / 2) % tot, SA, SB))
    B = np.array([cam_r(a0 + t, s, rot, soft) for t in A]); sg = np.hypot(np.diff(B * np.cos(A)), np.diff(B * np.sin(A))); SA = np.concatenate([[0], np.cumsum(sg)]); SB = A; SA = SA / SA[-1] * tot
    def face(q, zz): t = ang(q); r = edge(t, zz) + .05 * mnoise.noise(Vector((3 * math.cos(t), 3 * math.sin(t), zz * .3 + seed))); t2 = t + .01; r2 = edge(t2, zz); p = Vector((x + r * math.cos(t) + lean[0] * zz, y + r * math.sin(t) + lean[1] * zz, z + zz)); d = Vector((r2 * math.cos(t2) - edge(t, zz) * math.cos(t), r2 * math.sin(t2) - edge(t, zz) * math.sin(t), 0)).normalized(); return p, Vector((d.y, -d.x, 0))
    masonry(face, lambda zz: (-tot / 2, tot / 2), H, openings, seed, bh, (.5, 1.15), mat or laid(PALE, True), .24, .012)
    n = 48; v = [(x + lean[0] * zz + (edge(t, zz) - .2) * math.cos(t), y + lean[1] * zz + (edge(t, zz) - .2) * math.sin(t), z + zz) for zz in (0, .4, H * .5, H) for t in np.linspace(0, 2 * math.pi, n, False)]; core = mesh(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n))], 'core', dark()); core['edge'] = 1; return edge, face, core
