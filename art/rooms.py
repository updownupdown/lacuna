"""Interiors. Each room is its own small set, north is +Y as outside."""
from island import *
import thole; thole.INDOORS = True
FL = (.40, .34, .26)

def shell_rect(w, d, h, openings=(), base=PALE, tide=False, ceil='beams', brick=(.95, .4), mat=None):
    """openings: (side 'n','s','e','w', offset, z, width, height)"""
    st = mat or painted(); T_ = .6; walls = {}
    for k, (sx, sy, ln) in dict(n=(0, 1, w), s=(0, -1, w), e=(1, 0, d), w=(-1, 0, d)).items():
        rot = {'n': 0, 's': math.pi, 'e': -math.pi / 2, 'w': math.pi / 2}[k]
        loc = (sx * (w / 2 + T_ / 2), sy * (d / 2 + T_ / 2), 0); o = box((ln + T_ * 2, T_, h), loc, st, (0, 0, rot), .02, 'wall'); walls[k] = o
        for (kk, off, z, ow, oh) in openings:
            if kk != k: continue
            R = Matrix.Rotation(rot, 4, 'Z'); p = Vector(loc) + R @ Vector((off, 0, 0)); c = prism([(a, z + b) for a, b in arch_pts(ow, oh)] if oh > ow * 1.01 or ow > 1.2 else [(ow / 2 * math.cos(t), z + oh / 2 + ow / 2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, False)], 2, tuple(p), None, (0, 0, rot), 0, 'cutter'); cut(o, c)
    box((w + 7, d + 7, .1), (0, 0, -.22), stone((.12, .10, .08), None))
    global FLOOR; FLOOR = paved(-w / 2, w / 2, -d / 2, d / 2, 0, .72, int(w * 10 + d), tide, rough=.62, dip=lambda x, y: -.03 * math.exp(-(x / .6) ** 2) - .02 * math.exp(-((x * x + y * y) / 3)))
    if ceil == 'beams':
        box((w + 1, d + 1, .2), (0, 0, h), wood((.24, .17, .11), 'Y')); wb = wood((.20, .13, .08), 'X')
        for j in range(int(d / 1.3) + 1): box((w, .24, .28), (0, -d / 2 + .3 + j * 1.3, h - .28), wb, bev=.02)
    elif ceil == 'dome':
        box((w + 1.2, d + 1.2, .3), (0, 0, h), plaster()).hide_render = False
    return walls

def shell_round(r, h, openings=(), base=PALE, dome=True, tide=False, oculus=0, seg=72, mat=None):
    """openings: (angle deg, z, w, h)"""
    st = mat or painted()
    o = lathe([(r, 0), (r, h)], (0, 0, 0), st, seg, name='round'); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .55; m.offset = -1
    # turn normals inwards
    o.data.flip_normals()
    for a, z, ow, oh in openings:
        t = math.radians(a); pts = arch_pts(ow, oh) if oh > ow * 1.01 else [(ow / 2 * math.cos(q), ow / 2 + ow / 2 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 28, False)]
        c = prism([(x, y + z) for x, y in pts], 2.0, ((r + .3) * math.cos(t), (r + .3) * math.sin(t), 0), None, (0, 0, t + math.pi / 2), 0, 'cutter')
        mm = o.modifiers.new('cut', 'BOOLEAN'); mm.object = c; mm.solver = 'EXACT'; c.hide_render = True
    if dome:
        a1 = math.pi / 2 - (math.asin(oculus / r) if oculus else 0)
        d = lathe([(r * math.cos(a), h + r * .78 * math.sin(a)) for a in np.linspace(0, a1, 18)], (0, 0, 0), plaster((.60, .55, .46)), seg); d.data.flip_normals()
        lathe([(r - .16, h - .12), (r - .16, h + .06), (r, h + .1)], (0, 0, 0), stone(LIME, None), seg)
        for i in range(8):
            t = 2 * math.pi * i / 8; tube([((r - .03) * math.cos(a) * math.cos(t), (r - .03) * math.cos(a) * math.sin(t), h + (r - .03) * .78 * math.sin(a)) for a in np.linspace(0, a1, 16)], .06, stone(LIME, None))
    pav = paving(1); rnd = random.Random(5); nr = max(2, int(r / .75))
    cyl(r + .7, .1, (0, 0, -.13), dark())
    for k in range(nr):
        r0, r1 = r * k / nr, r * (k + 1) / nr; n = max(1, int(6 * (k + .5) * 1.1)) if k else 1
        for i in range(n):
            if k == 0: cyl(r1 - .01, .1, (0, 0, -.1), pav); break
            a0, a1 = 2 * math.pi * (i + (k % 2) * .5) / n + .012 / r1, 2 * math.pi * (i + 1 + (k % 2) * .5) / n - .012 / r1; q = np.linspace(a0, a1, 7)
            me = bpy.data.meshes.new('s'); z = rnd.uniform(-.022, .008) - .02 * math.exp(-((r0 + r1) / 2 / 1.2) ** 2); top = [((r0 + .012) * math.cos(a), (r0 + .012) * math.sin(a), z) for a in q] + [((r1 - .012) * math.cos(a), (r1 - .012) * math.sin(a), z) for a in reversed(q)]
            N_ = len(top); me.from_pydata(top + [(x, y, -.1) for x, y, _ in top], [], [tuple(range(N_))] + [(i_, i_ + N_, (i_ + 1) % N_ + N_, (i_ + 1) % N_) for i_ in range(N_)]); me.update()
            ob = link(me, 's', paving(rnd.choice([0, 1, 1, 2]))); ob.rotation_euler = (rnd.gauss(0, .003), rnd.gauss(0, .003), 0); bevel(ob, .018, 2)
    return o


# ---- what time has done to a room. IN gives a frame on a wall: x along, z up, -y into the room
def IN(side, off=0.0, z=0.0, half=3.0, bump=0.0):
    if isinstance(side, str): r = {'n': 0, 'e': -90, 's': 180, 'w': 90}[side]; x, y = {'n': (off, half), 's': (-off, -half), 'e': (half, -off), 'w': (-half, off)}[side]; return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z')
    t = math.radians(side); return Matrix.Translation(((half - bump) * math.cos(t), (half - bump) * math.sin(t), z)) @ Matrix.Rotation(t - math.pi / 2, 4, 'Z')
def fallen(M, w, h, seed=0): ribs(M, w, h, seed, plaster((.40, .35, .27)), edge=.55)
def split(M, pts, seed=0, n=6): crack(M, pts, n, seed, .016, .016)
def drips(n, w, d, seed=0): rnd = random.Random(seed); return [(rnd.uniform(-w, w) / 2, rnd.uniform(-d, d) / 2, .0) for _ in range(n)]
def seedling(loc, s=.5, seed=3): pot((loc[0], loc[1], loc[2]), s * 1.1); bells([(loc[0] + random.Random(seed + i).uniform(-.05, .05), loc[1] + random.Random(seed * 3 + i).uniform(-.05, .05), loc[2] + .55 * s) for i in range(7)], .55 * s, seed)

def table(w, d, h, loc, rot=0, mat=None):
    m = mat or wood((.28, .19, .12), 'X'); M = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z'); n = max(2, int(d / .24))
    for i in range(n): o = box((w, d / n - .008, .06), (0, 0, 0), m, bev=.008); o.matrix_basis = M @ Matrix.Translation((0, -d / 2 + (i + .5) * d / n, h - .06))
    for sx in (-1, 1):
        for sy in (-1, 1): o = lathe([(.05, 0), (.06, .1), (.04, .16), (.055, h * .5), (.04, h - .2), (.07, h - .06)], (0, 0, 0), m, 14); o.matrix_basis = M @ Matrix.Translation((sx * (w / 2 - .1), sy * (d / 2 - .1), 0))
        o = box((.05, d - .2, .09), (0, 0, 0), m); o.matrix_basis = M @ Matrix.Translation((sx * (w / 2 - .1), 0, h - .16))

def book(loc, rot=0, w=.36, h=.26, open_=True, col=(.22, .09, .06)):
    M = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z'); pm = paper()
    if open_:
        for sg in (-1, 1):
            n = 10; v = []; 
            for i in range(n + 1): t = i / n; x = sg * t * w / 2; z = .012 + .03 * math.sin(math.pi * min(1, t * 1.15 + .08)) ; v += [(x, -h / 2, z), (x, h / 2, z)]
            me = bpy.data.meshes.new('pg'); me.from_pydata(v, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]); me.update(); o = link(me, 'pg', pm, smooth=True); o.matrix_basis = M
            ink = flat((.08, .05, .04), .9)
            rnd = random.Random(int(abs(loc[0]) * 100) + sg)
            for l in range(9):
                y = h / 2 - .035 - l * .022; x0 = sg * w / 4 - w * .19; 
                L = w * .38 * rnd.uniform(.7, 1); t = [(x0 + L * q, y + rnd.uniform(-.0015, .0015), .012 + .03 * math.sin(math.pi * min(1, abs(x0 + L * q) / (w / 2) * 1.15 + .08)) + .0008) for q in np.linspace(0, 1, 14)]
                o = tube(t, .0012, ink); o.matrix_basis = M
        o = box((w + .03, h + .03, .01), (0, 0, 0), cloth(col), bev=.003); o.matrix_basis = M
    else:
        o = box((w / 2, h, .05), (0, 0, 0), cloth(col), bev=.006); o.matrix_basis = M

def oil_lamp(loc, power=18, on=True, s=1.0):
    x, y, z = loc; b = bronze(.15, .28); lathe([(.07 * s, 0), (.075 * s, .02 * s), (.03 * s, .05 * s), (.03 * s, .07 * s), (.07 * s, .1 * s), (.075 * s, .15 * s), (.03 * s, .18 * s)], loc, b, 28)
    q = N('glass'); q.b.inputs['Transmission Weight'].default_value = 1; q.b.inputs['IOR'].default_value = 1.1; g = q.out((1, .93, .8), .05)
    lathe([(.035 * s, .18 * s), (.06 * s, .24 * s), (.05 * s, .33 * s), (.03 * s, .40 * s)], loc, g, 28).visible_shadow = False
    if on: lathe([(0, .19 * s), (.012 * s, .21 * s), (.014 * s, .23 * s), (0, .285 * s)], loc, flat((1, .55, .2), .5, 0, 26.0), 14).visible_shadow = False; lamp((x, y, z + .25 * s), power, (1, .62, .3), .03)

def window_light(loc, look, w, h, power, col=(.82, .92, 1)): 
    a = area(loc, look, w, power * .55, col, h); a.visible_camera = False; a.visible_glossy = False; return a

def goods_geo(kind, loc, tag=True, s=1.0):
    x, y, z = loc; T0 = Matrix.Translation(loc) @ Matrix.Scale(s, 4); before = set(bpy.data.objects)
    if kind == 'pebble': 
        o = lathe([(0, 0), (.055, .008), (.075, .035), (.055, .066), (0, .075)], (0, 0, 0), stone((.33, .34, .36), None, tide=False, dirt=0), 32); th = .07; tr = .086
    elif kind == 'jar': lathe([(0, 0), (.07, 0), (.075, .02), (.105, .1), (.095, .17), (.055, .21), (.05, .235), (.066, .25)], (0, 0, 0), plaster((.52, .27, .15)), 40); cyl(.052, .03, (0, 0, .24), wood()); tr = .1; th = .12
    elif kind == 'sack': 
        o = lathe([(0, 0), (.12, .01), (.155, .07), (.15, .15), (.10, .235), (.045, .27), (.05, .29), (.085, .33)], (0, 0, 0), cloth((.52, .42, .27)), 40); tube([(.05 * math.cos(a), .05 * math.sin(a), .272) for a in np.linspace(0, 6.3, 20)], .009, cloth((.25, .17, .1))); tr = .15; th = .1
    elif kind == 'crate':
        w = wood((.34, .24, .15), 'X'); 
        for i in range(4): box((.40, .30, .068), (0, 0, .012 + i * .073), w, bev=.006)
        for sx in (-1, 1): 
            for sy in (-1, 1): box((.045, .03, .31), (sx * .17, sy * .16, 0), wood((.25, .17, .1)), bev=.005)
        tr = .175; th = .13
    elif kind == 'fish':
        me = bpy.data.meshes.new('f'); v, f = [], []; n, m = 22, 14
        for i in range(n + 1):
            t = i / n; r = .062 * math.sin(math.pi * min(1, t * 1.08) ** .75) ** .8 + .006 if t < .86 else .012 + (t - .86) * .42
            fl_ = .5 if t < .86 else .12
            for j in range(m): a = 2 * math.pi * j / m; v.append((-.2 + .42 * t, r * fl_ * math.cos(a), .055 + r * math.sin(a) + .02 * math.sin(t * 3)))
        for i in range(n):
            for j in range(m): f.append((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))
        me.from_pydata(v, [], f); me.update(); q = N('fish'); p = q.sep(q.add('TexCoord').outputs['Object'])
        c = q.mix(q.math('MULTIPLY', q.math('SUBTRACT', p[2], .03), 18, clamp=True), (.62, .62, .58), (.10, .17, .20)); o = link(me, 'f', q.out(c, .25, q.bump(q.noise(90, 2, .5), .3, .004), .35), smooth=True)
        for sy in (-1, 1): lathe([(0, 0), (.009, .003), (0, .008)], (-.155, sy * .024, .072), flat((.01, .01, .01), .1), 12, (-sy * math.pi / 2, 0, 0))
        prism([(-.05, 0), (.06, 0), (.0, .05)], .006, (0, 0, .11), flat((.12, .18, .2), .4)); tr = .05; th = 0
    elif kind == 'anchor':
        i_ = iron(); tube([(0, 0, .03), (0, 0, .40)], .02, i_); tube([(-.11, 0, .33), (.11, 0, .33)], .014, i_); tube([(.036 * math.cos(a), 0, .435 + .036 * math.sin(a)) for a in np.linspace(0, 6.28, 20, False)], .010, i_, cyclic=True)
        tube([(.17 * math.cos(a), 0, .18 + .17 * math.sin(a)) for a in np.linspace(math.radians(205), math.radians(335), 16)], .02, i_)
        for sg in (-1, 1): prism([(-.03, 0), (.03, 0), (0, .075)], .03, (sg * .155, 0, .105), i_, (0, sg * .5, 0), .004)
        tr = .1; th = 0
    if tag and kind not in ('fish', 'anchor'):
        k = f'tag_{kind}'; wd = {'pebble': .115, 'crate': .23}.get(kind, .15)
        had = set(bpy.data.objects); G.carved(G.from_inscr(k, 70), wd, (0, -tr - (.026 if kind == 'crate' else .014), th - (.045 if kind != 'pebble' else .068)), (-.12, 0, 0), base=(.70, .62, .48), depth=.003, thick=.008, edge=.003, ink=(.06, .05, .05))
        for o in set(bpy.data.objects) - had: o['keep'] = 1
    for o in set(bpy.data.objects) - before: o.matrix_basis = T0 @ o.matrix_basis

def weight_geo(k, loc, s=1.0):
    r = {'small': .042, 'medium': .0606, 'large': .0874}[k] * s
    lathe([(0, 0), (r, 0), (r * 1.04, r * .1), (r, r * 1.3), (r * .8, r * 1.55), (r * .3, r * 1.65), (r * .22, r * 1.85), (r * .36, r * 2.1), (r * .3, r * 2.3), (0, r * 2.4)], loc, bronze(.05, .2, (.62, .40, .16)), 48)

BAL = dict(arm=.62, hz=1.02, drop=.60)
def balance(loc, tilt=0, s=1.0):
    """tilt -1 left heavy, 1 right heavy. returns pan centres"""
    x, y, z = loc; b = bronze(.12, .25, (.55, .36, .15)); a = -tilt * math.radians(9)
    lathe([(.24, 0), (.25, .03), (.16, .06), (.05, .1), (.035, .2), (.03, .6), (.045, .66), (.03, .7), (.03, BAL['hz'] - .05), (.06, BAL['hz'])], loc, b, 40)
    P = Vector((x, y - .02, z + BAL['hz'])); L = BAL['arm']
    ends = [P + Vector((sg * L * math.cos(a), 0, sg * L * math.sin(a))) for sg in (-1, 1)]
    # shaped beam
    pts = [(-L, .012), (-L * .4, .035), (0, .06), (L * .4, .035), (L, .012), (L, -.012), (L * .4, -.02), (0, -.035), (-L * .4, -.02), (-L, -.012)]
    o = prism(pts, .03, tuple(P), b, (0, -a, 0), .004); tube([tuple(P), tuple(P + Vector((.30 * math.sin(a), 0, -.30 * math.cos(a))))], .006, b)
    prism([(.16 * math.cos(t), .02 + .16 * math.sin(t)) for t in np.linspace(math.radians(-120), math.radians(-60), 12)] + [(.02, -.11), (-.02, -.11)], .008, (x, y + .02, z + BAL['hz'] - .17), b, bev=.002)
    lathe([(0, 0), (.03, .01), (.035, .035), (.02, .06), (0, .07)], (P.x, P.y, P.z + .05), b, 20); pans = []
    for e in ends:
        c = e - Vector((0, 0, BAL['drop'])); pans.append(tuple(c))
        lathe([(0, 0), (.14, .008), (.225, .03), (.235, .042), (.225, .044), (.14, .02), (0, .012)], tuple(c), b, 48)
        for q in range(3): t = 2 * math.pi * q / 3 + math.pi / 2; tube([tuple(e), (c.x + .225 * math.cos(t), c.y + .225 * math.sin(t), c.z + .042)], .004, iron())
    return pans

def slider_plate(n, loc, rot=0, state=0, pitch=.14, icons=None, rows=1, vert=True):
    """bronze plate with n sliders crossing a waterline. state -1,0,1 for all"""
    M = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z'); b = bronze(.2, .32); W = n * pitch + .1
    def put(o): o.matrix_basis = M @ o.matrix_basis; return o
    put(box((W, .03, .34), (0, 0, 0), b, bev=.01)); put(box((W - .06, .012, .008), (0, -.018, .166), iron(), bev=0))
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch; put(box((.034, .012, .25), (x, -.012, .045), flat((.015, .013, .012), .7), bev=.004))
        put(lathe([(0, 0), (.032, 0), (.036, .012), (.03, .03), (0, .036)], (x, -.018, .17 + (state[i] if isinstance(state, (list, tuple)) else state) * .088), bronze(.02, .16, (.75, .48, .18)), 28, (math.pi / 2, 0, 0)))

def chest(loc, rot=0, state=0, open_=False):
    M = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z'); before = set(bpy.data.objects); w = wood((.25, .16, .10), 'X'); i_ = iron()
    for k in range(4): box((1.3, .62, .155), (0, 0, .05 + k * .16), w, bev=.01)
    if not open_:
        for k in range(7): t = math.pi * (k + .5) / 7; box((1.3, .16, .05), (0, .30 * math.cos(t), .69 + .20 * math.sin(t)), w, (t - math.pi / 2, 0, 0), .006)
    for x in (-.6, .6): box((.06, .66, .66), (x, 0, .03), i_, bev=.008)
    G.carved(G.Slab(1.6, 1.6, 90), .001, (0, 5, -5)) if False else None
    for r, pic in enumerate(('fish', 'anchor')):
        sl = G.Slab(2.2, 2.0, 80); 
        D = json_pics()[pic]
        for st in D:
            if st[0] == 'line': sl.line((1.1 + st[1] * .8, 1 + st[2] * .8), (1.1 + st[3] * .8, 1 + st[4] * .8), .07)
            else: sl.arc((1.1 + st[1] * .8, 1 + st[2] * .8), st[3] * .8, st[4], st[5], .07)
        z = .385 - r * .335
        G.carved(sl, .27, (-.42, -.335, z + .02), base=(.55, .36, .16), depth=.004, thick=.01, edge=.004, metal=True, ink=(.05, .04, .03)); slider_plate(4, (.16, -.335, z - .02), 0, state[r] if isinstance(state, (list, tuple)) else state)
    if open_:
        for k in range(7): t = math.pi * (k + .5) / 7; box((1.3, .16, .05), (0, .25 + .08 * math.sin(t), 1.0 + .30 * math.cos(t)), w, (t, 0, 0), .006)
    for o in set(bpy.data.objects) - before: o.matrix_basis = M @ o.matrix_basis
_pics = None
def json_pics():
    global _pics
    if _pics is None: import json; _pics = json.load(open(os.path.join(HERE, '../public/src/inscriptions.json')))['pics']
    return _pics

def crank_geo(loc, rot=(0, 0, 0)):
    M = Matrix.Translation(loc) @ Euler3(rot); b = bronze(.1, .25)
    for o in (tube([(0, 0, 0), (0, 0, .5)], .022, b), tube([(0, 0, .5), (.22, 0, .5)], .018, b), lathe([(0, 0), (.03, .01), (.026, .07), (.032, .14), (0, .15)], (.22, 0, .5), wood(), 18), box((.06, .06, .08), (0, 0, -.04), b)): o.matrix_basis = M @ o.matrix_basis

# ---------------------------------------------------------------- rooms
def counting(state='shut', tilt=0):
    world(sun_el=30, sun_az=140, strength=.22, sun=False)
    shell_rect(6.4, 7, 4.2, [('e', 2.0, 1.6, 1.0, 1.0), ('w', -1.9, 1.5, 1.1, 1.1), ('s', 0, 0, 1.6, 2.9), ('n', -2.0, 1.7, 1.0, 1.0), ('n', 2.0, 1.7, 1.0, 1.0)])
    door(1.58, 2.88, (0, -3.72, 0), (0, 0, math.pi)); voussoirs(1.6, 2.9, .3, (0, -3.55, 0), stone(LIME, None), (0, 0, math.pi), .3, 11)
    # weighing table, scale and shelf of goods
    box((2.5, 1.0, .82), (0, 1.75, 0), stone(LIME, (.8, .41), tide=False), bev=.03); box((2.7, 1.15, .1), (0, 1.75, .82), stone(PALE, None, tide=False), bev=.03)
    balance((0, 1.8, .92), tilt)
    for i, k in enumerate(('small', 'medium', 'large')): weight_geo(k, (-1.12 + i * .17, 1.38, .92))
    sw = wood((.25, .17, .11), 'X')
    for z in (1.15, 1.75): box((3.2, .42, .05), (0, 3.25, z), sw)
    for x in (-1.5, 0, 1.5): box((.05, .4, .9), (x, 3.27, 1.0), sw)
    for k, x, z in (('pebble', -1.25, 1.2), ('jar', -.75, 1.2), ('sack', .45, 1.2), ('crate', 1.05, 1.2), ('fish', -.8, 1.8), ('anchor', .8, 1.8)): goods_geo(k, (x, 3.2, z))
    rnd = random.Random(1)
    for i in range(7): lathe([(.05, 0), (.09, .06), (.08, .16), (.05, .2)], (rnd.uniform(-1.4, 1.4), 3.32, 1.8), plaster((.45, .3, .2)), 24)
    tablet('ledger', 3.1, (-3.17, .3, 1.15), math.pi / 2, 74, thick=.12)
    chest((2.72, -.3, 0), -math.pi / 2, ((1, -1, 1, 0), (1, 1, -1, 1)) if state == 'open' else 0, state == 'open')
    if state == 'open': crank_geo((2.8, -.2, .72), (0, 1.4, 1.2))
    # hanging rope, hooks: three weights hooks plus a large empty one
    box((.06, .1, .06), (0, 0, 0), iron()).hide_render = True
    oil_lamp((1.12, 1.45, .92), 16); oil_lamp((-1.4, 3.2, 1.8), 8)
    for l, k, p in (((3.1, 2.0, 2.1), (0, 1, .8), 110), ((-3.1, -1.9, 2.1), (0, 0, .6), 90), ((-2, 3.4, 2.2), (-1, 0, .5), 45), ((2, 3.4, 2.2), (1, 0, .5), 45)): window_light(l, k, .9, .9, p)
    s = sunlamp(33, 100, 5, (1, .86, .66)); return (0, -.75, EYE)

def hatch(open_):
    # a cam-shaped lid in the floor, flush, with no ring to lift it by
    c = (1.25, .55); st = laid(LIME, True); b = bronze(.4, .3); o = cam_pts(1.02, 8, soft=.2); i = cam_pts(.86, 8, soft=.2); n = len(o); q = mesh([(x + c[0], y + c[1], z) for P, z in ((o, .012), (i, .012), (i, -.5 if open_ else -.05), (o, -.1)) for x, y in P], [(k * n + j, k * n + (j + 1) % n, ((k + 1) % 4) * n + (j + 1) % n, ((k + 1) % 4) * n + j) for k in range(4) for j in range(n)], 'rim', b)
    if not open_: slab(i, .05, bronze(.75, .4), Matrix.Translation((c[0], c[1], -.045)), .008); [tube([(c[0], c[1], .008), (c[0] + .36 * math.cos(a), c[1] + .36 * math.sin(a), .008)], .010, bronze(.2, .25)) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
    else:
        slab(i, .05, bronze(.75, .4), Matrix.Translation((c[0] + .52, c[1] + .1, .02)) @ Matrix.Rotation(-1.25, 4, 'Y'), .008); slab(i, .02, flat((.010, .008, .006), 1), Matrix.Translation((c[0], c[1], .016)), 0); lamp((c[0], c[1], .10), 9, (1, .55, .22), .12)
        for k in range(4): box((.5 - .05 * k, .1, .03), (c[0], c[1] - .22 + .12 * k, .018), st, bev=.006)
def belfry_room(hand=0):
    world(sun_el=30, sun_az=140, strength=.25, sun=False)
    fallen(IN(168, 0, .25, 2.5), 1.3, 1.2, 4); fallen(IN(332, 0, 2.0, 2.5), 1.1, .9, 6); split(IN(40, 0, 0, 2.5, .02), [(.0, 4.6), (.3, 3.4), (-.1, 2.6)], 9, 5); rubble((-2.0, .4, 0), .5, 16, plaster((.52, .46, .36)), 3, .10); split(IN(200, 0, 0, 2.5, .02), [(.1, 3.9), (.35, 2.6), (.0, 1.5), (.25, .3)], 3, 8); scratches(IN(238, 0, .55, 2.5, -.03), 5, ('tally', 'tally'), .0); vine(IN(20, 0, .6, 2.5), 1.3, 1.6, 420, 5, hang=True); coil((1.5, -1.2, 0), .26, 5, 2); barrel((-1.55, 1.1, 0), .24, .62); rosettes([(1.9 * math.cos(q), 1.9 * math.sin(q), 0) for q in (.3, .42, 2.6, 2.7, 3.6)], .06, 3)
    hatch(hand == 'open')
    shell_round(2.5, 6.0, [(20, 1.6, .7, .7), (150, 1.7, .7, .7), (270, 0, 1.25, 2.3), (60, 4.2, .7, .7), (200, 4.4, .7, .7)], dome=False)
    door(1.23, 2.28, (0, -2.75, 0), (0, 0, math.pi)); voussoirs(1.25, 2.3, .3, (0, -2.52, 0), stone(LIME, None), (0, 0, math.pi), .26, 9)
    for x in (-1.2, 0, 1.2): box((.24, 5.4, .3), (x, 0, 5.4), wood((.2, .14, .09), 'Y'))
    bell((-.75, .4, 4.05), .62); bell((.75, .4, 4.55), .40); tube([(-2.4, .4, 5.35), (2.4, .4, 5.35)], .09, wood((.2, .14, .09), 'X'))
    for x, z in ((-.75, 3.95), (.75, 4.5)): tube([(x, .45, z), (x * .72, 1.55, 2.6), (x * .6, 1.95, 2.45)], .012, cloth((.45, .36, .22)))
    # hour drum: dial, gear, pinned cylinder
    b = bronze(.2, .28); box((1.9, .5, .95), (0, 2.1, 0), stone(LIME, (.8, .4), tide=False), bev=.03); wd = wood((.24, .16, .1))
    for x in (-.85, .85): box((.12, .3, 1.7), (x, 2.08, .95), wd)
    box((1.9, .3, .12), (0, 2.08, 2.6), wood((.24, .16, .1), 'X')); o = cyl(.23, 1.3, (0, 0, 0), b); o.matrix_basis = Matrix.Translation((-.65, 2.1, 2.3)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    rnd = random.Random(2)
    for i in range(60): 
        a = rnd.uniform(0, 6.28); x = rnd.choice([-.36, .36]) + rnd.uniform(-.02, .02); tube([(x, 2.1 + .22 * math.cos(a), 2.3 + .22 * math.sin(a)), (x, 2.1 + .27 * math.cos(a), 2.3 + .27 * math.sin(a))], .008, iron())
    dial(.62, (0, 1.78, 1.52), (0, 0, 0), 1); [tube([(1.15 + .011 * math.cos(q + zz * 22), 1.73 + .011 * math.sin(q + zz * 22), zz) for zz in np.linspace(3.9, 1.32, 60)], .010, cloth((.36, .20, .12)), res=4) for q in (0, 2.094, 4.189)]; lathe([(0, -.13), (.020, -.12), (.034, -.05), (.026, .02), (.036, .09), (.016, .13), (0, .13)], (1.15, 1.73, 1.20), wood((.24, .15, .09)), 20); lathe([(.02, -.03), (.026, 0), (.02, .03)], (1.15, 1.73, 1.36), bronze(.1, .2), 16); [tube([(1.15, 1.73, 1.07), (1.15 + .05 * math.cos(q), 1.73 + .05 * math.sin(q), .93), (1.15 + .035 * math.cos(q), 1.73 + .035 * math.sin(q), .84)], .004, cloth((.36, .20, .12)), res=3) for q in np.linspace(0, 5.5, 9)]
    for i in range(9): tube([(-1.75, -.9 + .0, .3 + i * .33), (-1.35, -1.35, .3 + i * .33)], .02, wd)
    for p in ((-1.75, -.9), (-1.35, -1.35)): tube([(p[0], p[1], 0), (p[0] * 1.02, p[1] * 1.02, 5.4)], .028, wd)
    oil_lamp((-.7, 1.95, .95), 14)
    for a, z, p in ((20, 1.95, 60), (150, 2.05, 60), (60, 4.5, 70), (200, 4.7, 70)): t = math.radians(a); window_light((2.4 * math.cos(t), 2.4 * math.sin(t), z), (0, .3, z - 1.1), .65, .65, p)
    area((0, 0, 5.3), (0, .3, 0), 2.2, 70, (.8, .9, 1)).visible_camera = False; sunlamp(30, 70, 5, (1, .86, .66)); return (0, -.55, EYE)


U = .34            # metres per mark in the boat stair
def cave_mat(): return rock(tide=False, base=(.34, .30, .25))

def boatstair(lvl='0', at='balcony', door_='shut', vb=None, vc=None):
    """a rock shaft holding a boat; two bronze tanks beside it. The shaft floor is z = -5."""
    vb, vc = (int(lvl[1:]) if lvl[0] == q else None for q in 'bc') if lvl[0] in 'bc' else (vb, vc); k = 0 if lvl[0] in 'bc' else int(lvl); world(sun_el=40, sun_az=200, strength=.16, sun=False); st = stone(PALE, (1.1, .45)); cop = stone(LIME, None)
    # shaft 5 x 6, floor -5, mouth at z 0; walls carry on up
    F = -5.0; wet = stone((.34, .33, .27), (1.1, .45), rough=.45)
    for (sx, sy, ln, rot) in ((0, 1, 9, 0), (-1, 0, 7.4, math.pi / 2), (1, 0, 7.4, -math.pi / 2)):
        w = box((ln, .8, 4.96), (sx * 2.9, 1.2 + (3.4 if sy else 3.0 * 0), F), wet, (0, 0, rot), .03) if sx else box((ln, .8, 4.96), (0, 5.0, F), wet, bev=.03)
        if sx: w.location = (sx * 2.9, 1.6, F)
        if sy:
            c = prism(arch_pts(1.5, 2.3), 3, (0, 5.0, F + 7 * U + .12), None, bev=0); cut(w, c)
    for (sx, ln, rot, loc) in ((0, 9, 0, (0, 5.0, 0)), (-1, 9.2, math.pi / 2, (-4.6, .6, 0)), (1, 9.2, -math.pi / 2, (4.6, .6, 0)), (0, 10, 0, (0, -3.6, 0))):
        o = box((ln, .8, 6.0), loc, st, (0, 0, rot), .03)
        if loc[1] == -3.6: c = prism(arch_pts(1.7, 2.8), 3, loc, None, bev=0); cut(o, c); voussoirs(1.7, 2.8, .3, (0, -3.15, 0), cop, (0, 0, math.pi), .3, 11); door(1.68, 2.78, (0, -3.5, 0), (0, 0, math.pi))
    box((10, 10, .4), (0, .7, 6), plaster((.4, .36, .3))).hide_render = False
    box((6.6, 7.4, .5), (0, 1.6, F - .5), wet); box((6.4, .8, 4.45), (0, -1.75, F), wet, bev=.03)
    pav = stone(FL, (1.0, .7)); box((9.2, 1.9, .5), (0, -2.25, -.5), pav, bev=.03); box((2.0, 6.0, .5), (-3.5, 1.72, -.5), pav, bev=.03); box((2.0, 6.0, .5), (3.5, 1.72, -.5), pav, bev=.03)
    rail([(-2.45, -1.36, 0), (2.45, -1.36, 0)], .95); 
    # skylight
    vine(Matrix.Translation((-4.18, 1.2, 2.2)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 3.2, 3.6, 1200, 3); vine(Matrix.Translation((4.18, .2, 2.6)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), 2.4, 3.2, 900, 4); crack(Matrix.Translation((0, 4.58, 0)), [(1.1, 5.4), (.7, 4.0), (1.2, 2.6), (.8, 1.0)], 8, 3, off=.02); ribs(Matrix.Translation((-2.6, 4.56, 2.4)), 1.7, 1.5, 5); scratches(Matrix.Translation((4.18, -1.6, .5)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), 6, ('boat', 'tally'), .02); rosettes([(random.Random(i).uniform(-4, 4), random.Random(i + 50).uniform(-3, -1.5), 0) for i in range(26)], .07, 5); coil((-3.9, -1.9, 0), .3, 5, 3); lean((3.4, -3.15, 0), 4, 2.2, math.pi, 5); barrel((-4.0, -.9, 0), .27, .75)
    for x in (-1.5, 1.5): window_light((x, 1.5, 5.9), (x * .5, 1.6, -4), 1.3, 1.3, 260); 
    window_light((0, -1.0, 5.6), (0, 3, 1), 3, 1, 90)
    # ledge and its mark
    z7 = F + 7 * U; box((2.2, 1.2, .18), (0, 4.35, z7 - .06), cop, bev=.03); tablet('ledgemark', 1.35, (-1.75, 4.56, z7 - .1), 0, 60); tablet('bottommark', .7, (-1.75, 4.56, F + .05), 0, 60)
    voussoirs(1.5, 2.3, .3, (0, 4.5, z7 + .12), cop, (0, 0, 0), .24, 9)
    for m in range(14): box((.34 if m % 3 else .5, .05, .035), (1.6, 4.58, F + m * U), bronze(.1, .25, (.7, .5, .2)), bev=.004)
    tablet('capA', .8, (2.15, 4.56, F + 13 * U - .4), 0, 60)
    skiff((0, 2.4, F + k * U + .06), .06 + .02 * (k % 3), .86)
    if k and not os.environ.get('DRY'):
        me = bpy.data.meshes.new('w'); me.from_pydata([(-2.5, -1.3, 0), (2.5, -1.3, 0), (2.5, 4.6, 0), (-2.5, 4.6, 0)], [], [(0, 1, 2, 3)]); me.update(); link(me, 'w', water('high', .08), (0, 0, F + k * U + .14)).pass_index = 7
    # bronze tanks with float gauges
    for name, cap, x, v in (('capB', 8, -3.55, min(k, 8) if at == 'device' else 8 if vb is None else vb), ('capC', 5, 3.55, min(k, 5) if at == 'device' else 5 if vc is None else vc)):
        H = cap * U + .3; b = bronze(.55, .34); lathe([(.72, 0), (.74, .06), (.66, .1), (.66, H - .1), (.74, H - .05), (.74, H), (.60, H), (.60, .2), (0, .2)], (x, 3.4, 0), b, 48)
        for zz in (H * .33, H * .66): lathe([(.66, -.03), (.70, -.03), (.70, .03), (.66, .03)], (x, 3.4, zz), bronze(.1, .25), 48)
        sl = x / abs(x); gx = x - sl * .1
        box((.16, .06, H - .15), (gx, 2.70, .1), flat((.012, .016, .018), .2), bev=.01)
        if v: box((.10, .02, v * U), (gx, 2.665, .12), flat((.05, .38, .42), .15, 0, .5), bev=0)
        for m in range(cap + 1): box((.10 if m % 3 else .16, .03, .016), (gx - sl * -.16, 2.67, .12 + m * U), bronze(.05, .2, (.75, .52, .2)), bev=0)
        tablet(name, .62, (x + sl * .28, 2.68, H * .5), 0, 60, base=(.55, .37, .17), metal=True)
        tube([(x, 3.4, .1), (x, 2.55, .12), (x * .8, 1.6, .12), (sl * 2.75, .9, .12), (sl * 2.4, .9, -.3), (sl * 2.4, .9, -1.2)], .085, bronze(.7, .4))
    tube([(-3.55, 4.1, .4), (-3.55, 4.42, 1.2), (-3.55, 4.42, 3.9), (3.55, 4.42, 3.9), (3.55, 4.42, 1.2), (3.55, 4.1, .4)], .085, bronze(.7, .4))
    # a pipe far too big for the job, straight out through the rock to the sea, and the sign that says so
    bz = bronze(.75, .42); tube([(-3.62, 3.2, .62), (-3.62, 2.35, .62), (-4.5, 2.2, .62)], .19, bz, res=10)
    for p_, r_ in (((-4.17, 2.26, .62), .33), ((-3.62, 2.72, .62), .27)): lathe([(.19, -.05), (r_, -.05), (r_, .05), (.19, .05)], p_, bronze(.6, .35), 28, (0, math.pi / 2, .15) if r_ > .3 else (math.pi / 2, 0, 0))
    for q in range(8): a_ = q * math.pi / 4; lathe([(0, 0), (.028, 0), (.028, .03), (0, .035)], (-4.11, 2.26 + .27 * math.cos(a_), .62 + .27 * math.sin(a_)), iron(), 6, (0, math.pi / 2, 0))
    tablet('seamark', .95, (-4.12, 1.55, 1.55), math.pi / 2, 70, thick=.1)
    oil_lamp((-2.75, -1.6, .0), 30, s=1.6); alcove(door_)
    return (0, -2.2, EYE + .05) if at != 'ledge' else (0, 3.9, z7 + .12 + EYE - .1)

def drum(n, loc, rot=0, state=0, r=.17, pitch=.17, crank=True, sign=False):
    """a pinned cylinder: n beats, pin on the upper track, the lower track, or none"""
    M = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z'); before = set(bpy.data.objects); W = n * pitch + .16; b = bronze(.12, .24, (.56, .36, .15)); wd = wood((.22, .14, .09), 'X')
    box((W + .3, .5, .1), (0, 0, 0), wd, bev=.012)
    for sx in (-1, 1): box((.09, .4, .66), (sx * (W / 2 + .07), 0, .08), wd, bev=.012)
    o = cyl(r, W, (0, 0, 0), b, seg=64); o.matrix_basis = Matrix.Translation((-W / 2, 0, .42)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    for i in range(n + 1): x = (i - n / 2) * pitch; tube([(x, (r + .001) * math.cos(a), .42 + (r + .001) * math.sin(a)) for a in np.linspace(math.radians(150), math.radians(270), 14)], .0035, iron())
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        for tr in (1, -1):
            a = math.radians(180 - tr * 24); c = Vector((x, r * math.cos(a), .42 + r * math.sin(a))); d = Vector((0, math.cos(a), math.sin(a)))
            hole = lathe([(0, .007), (.017, .007), (.021, .009), (.021, -.01)], (0, 0, 0), flat((.012, .01, .008), .8), 20); hole['keep'] = 1; hole.matrix_basis = Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            if (state[i] if isinstance(state, (list, tuple)) else state) == tr: p = lathe([(0, 0), (.015, 0), (.015, .05), (.027, .056), (.027, .07), (0, .078)], (0, 0, 0), bronze(0, .12, (.85, .56, .2)), 22); p.matrix_basis = hole.matrix_basis.copy()
    for tr, big in ((1, .072), (-1, .115)): z = .42 + tr * .19 + (.05 if tr > 0 else -.13); bell((-W / 2 - .28, -.05, .48 if tr > 0 else .1), big)
    for sx in (-1, 1): prism([(-.05, 0), (.05, 0), (.05, .1), (-.05, .1)], .04, (sx * (W / 2 + .07), -.2, .7), b, bev=.004)
    box((W + .3, .12, .07), (0, .1, .74), wd, bev=.01)
    if sign: sl = G.from_inscr('open', 90); G.carved(sl, .30, (-W / 2 + .05, .02, .80), base=(.58, .40, .19), depth=.008, thick=.03, edge=.004, metal=True)
    if crank: tube([(W / 2 + .11, 0, .42), (W / 2 + .26, 0, .42), (W / 2 + .26, -.16, .36)], .016, iron()); tube([(W / 2 + .26, -.16, .36), (W / 2 + .38, -.16, .36)], .021, wood())
    for o in set(bpy.data.objects) - before: o.matrix_basis = M @ o.matrix_basis

def alcove(state='shut'):
    """behind the arch at the seventh mark: the founder's door and its little drum"""
    st = stone(LIME, None); z = -5 + 7 * U + .12; pl = stone(PALE, (.9, .4))
    box((3.4, .4, 3.2), (0, 8.0, z - .2), pl)
    for sx in (-1, 1): box((.4, 3.0, 3.2), (sx * 1.65, 6.7, z - .2), pl)
    box((3.6, 3.0, .3), (0, 6.7, z + 2.9), stone(PALE, None)); box((3.6, 3.0, .2), (0, 6.8, z - .2), stone(FL, (.9, .6))); box((1.48, 1.7, .2), (0, 4.7, z - .19), st, bev=.01)
    voussoirs(1.3, 2.3, .3, (0, 7.75, z), st, (0, 0, 0), .24, 9); door(1.28, 2.28, (0, 7.78, z), (0, 0, 0), bronze(.6, .35), 0 if state == 'shut' else 1.25)
    if state != 'shut': box((1.2, .05, 2.2), (0, 7.95, z), flat((1, .35, .08), .9, 0, .5))
    tablet('foundrydoor', 1.5, (0, 7.72, z + 2.42), 0, 70)
    box((.55, 1.45, .8), (1.15, 6.6, z), st, bev=.03); drum(5, (1.13, 6.6, z + .8), -math.pi / 2, 0, pitch=.17)
    oil_lamp((-1.2, 7.3, z), 26, s=1.5); lamp((0, 5.9, z + 2.4), 14, (1, .75, .5), .1); return z

def ledge(state='shut'):
    os.environ['DRY'] = '1'; boatstair('7', 'ledge', state); return (0, 5.75, -5 + 7 * U + .12 + EYE - .1)

def foundry(state='tool'):
    world(sun_el=40, strength=.05, sun=False); cm = cave_mat(); 
    # rock chamber
    me = bpy.data.meshes.new('cave'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=8, radius=1)
    for v in bm.verts:
        d0 = v.co.copy(); zz = d0.z * 4.4 + .5 * mnoise.noise(d0 * 1.5); bed = math.floor(zz * 1.9); fr = zz * 1.9 - bed; hb = mnoise.noise(Vector((bed * 3.7, 1, 5))); wz = mnoise.noise(Vector((d0.x * 3 + bed * 9, d0.y * 3, bed * 2.1))); n = mnoise.noise(d0 * 2.1) * .13 + .055 * hb + .07 * (1 if wz > .12 else -1 if wz < -.2 else 0) * .6 - .05 * math.exp(-(min(fr, 1 - fr) / .10) ** 2) + mnoise.noise(d0 * 6) * .045 + mnoise.noise(d0 * 17) * .014; v.co *= 1 + n; v.co = Vector((v.co.x * 5.2, v.co.y * 5.0, max(-.05, v.co.z * 4.4 + 1.0)))
    bm.to_mesh(me); bm.free(); link(me, 'cave', cm, smooth=True)
    pav = stone(FL, (1.0, .7), .02); box((9, 8, .1), (0, 0, -.08), pav)
    # furnace
    # the floor he opened and thought he had closed: a curve of bronze, set with pins
    o = cyl(4.0, 1.9, (0, 0, 0), bronze(.35, .3), seg=160); o.matrix_basis = Matrix.Translation((-2.9, -2.35, -3.93)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    for j in range(-2, 3):
        for i in range(8): (random.Random(i * 7 + j).random() < .55) and lathe([(0, 0), (.016, 0), (.014, .045), (0, .05)], (-2.7 + i * .2, -2.35 + 4.0 * math.sin(j * .055), -3.93 + 4.0 * math.cos(j * .055)), bronze(.05, .2, (.7, .46, .18)), 12)
    crate((3.9, -2.4, 0), (.7, .5, .45), .5); crate((3.85, -2.45, .45), (.5, .45, .35), .9, True); barrel((2.9, -3.1, 0)); coil((2.0, -3.3, 0), .3, 5, 4); lean((1.6, -3.95, 0), 4, 2.0, math.pi, 8); pot((-4.0, .3, 0), 1.1); pot((-3.9, .9, 0), .8, (.35, .28, .2)); [bell((1.2 + i * .42, 3.75, .02), .16 + .02 * i, bronze(.1 + .3 * i, .3)) for i in range(3)]
    rubble((-3.2, -1.65, 0), .9, 22, paving(1), 4, .17); rubble((-1.4, -3.0, 0), .7, 18, paving(1), 5, .15)
    br = stone((.42, .24, .16), (.3, .1), .012); lathe([(1.25, 0), (1.25, 1.6), (.8, 2.5), (.5, 4.8)], (-2.9, 2.6, 0), br, 40)
    fx, fy = -2.05, 1.75; R = (0, 0, math.pi / 4); voussoirs(.8, .9, .4, (fx, fy, .5), stone((.3, .2, .15), None), R, .2, 9); o = prism(arch_pts(.8, .9), .3, (fx + .02, fy - .02, .5), flat((1, .30, .05), .9, 0, 5.5), R, 0)
    lamp((fx + .5, fy - .5, .95), 130, (1, .42, .13), .2)
    # great bell mould: raised letters, cast not cut
    b = bronze(.25, .3); bell((2.5, 2.7, .55), 1.05, b)
    for a in range(3): t = 2.1 * a; box((.3, .3, .55), (2.5 + .9 * math.cos(t), 2.7 + .9 * math.sin(t), 0), wood())
    # the founder's trial casting: a slab with raised word, all three forms filed smooth
    sl = G.Slab(8, 2.6, 80); sl.glyph(1.4, 1.0, 'water', 'up', .9); sl.glyph(6.6, 1.6, 'water', 'down', .9); 
    G.carved(sl, 2.0, (.1, 4.05, 1.35), (-.06, 0, 0), base=(.50, .31, .14), depth=.02, thick=.1, edge=.02, metal=True, raised=True, ink=(.75, .5, .2))
    box((2.2, .5, 1.3), (.1, 4.35, 0), stone((.35, .3, .25), (.6, .3)))
    table(2.2, .8, .86, (3.35, -.2, 0), math.pi / 2); book((3.3, .15, .86), -math.pi / 2 + .15); oil_lamp((3.5, -.95, .86), 22, s=1.1)
    if state == 'tool': drift((3.12, -.55, .885), .5)
    for i, (x, y) in enumerate(((-3.6, -.8), (-3.3, -1.6), (-3.75, -1.7))): lathe([(.3, 0), (.34, .5), (.3, .56), (.24, .5), (.2, .1)], (x, y, 0), stone((.3, .24, .2), None), 24)
    for i in range(6): prism([(-.16, 0), (.16, 0), (.11, .1), (-.11, .1)], .5, (-1.0 + .37 * (i % 3), 3.75, .1 * (i // 3)), bronze(.05, .3, (.6, .3, .14)) if i % 2 else lead(), (0, 0, .1 * i), .012)
    for i in range(5): tube([(3.95 - .02 * i, 1.0 + i * .22, 2.0), (3.9, 1.0 + i * .22, 1.2 + .1 * (i % 3))], .018, iron())
    voussoirs(1.3, 2.3, .4, (0, -4.15, 0), stone(LIME, None), (0, 0, math.pi), .24, 9); door(1.28, 2.28, (0, -4.2, 0), (0, 0, math.pi), bronze(.6, .35))
    # soot, ash, slag, tools: nine generations of founders and nobody ever swept
    ash = flat((.22, .20, .18), .98); slag = flat((.045, .035, .032), .35); rnd = random.Random(77); iron_ = iron()
    for (x, y, r, m, h_) in ((-1.35, 1.55, .85, ash, .16), (-.7, 2.6, .5, slag, .12), (.9, 2.9, .45, ash, .08)):
        o = heightfield(lambda X, Y, r=r, h_=h_: h_ * np.clip(1 - np.hypot(X, Y) / r, 0, 1) ** .8 + (fbm(X + 9, Y, .16, 4, 3) - .5) * .06 * np.clip(1.15 - np.hypot(X, Y) / r, 0, 1) - .012, -r * 1.2, r * 1.2, -r * 1.2, r * 1.2, 60, 60, m, 'heap'); o.location = (x, y, 0)
    rubble((-1.2, 1.7, 0), .8, 46, slag, 81, .09); rubble((-.6, 2.6, 0), .6, 40, slag, 82, .11); rubble((1.6, .9, 0), 1.5, 34, slag, 83, .05)
    for i, (y, L_, k) in enumerate(((.7, .9, 'tongs'), (1.0, 1.1, 'ladle'), (1.35, .8, 'ham'), (1.7, 1.2, 'rod'), (2.0, .95, 'ladle'), (-1.2, 1.0, 'tongs'), (-1.55, 1.2, 'rod'))):
        x = 4.05 - .06 * abs(y - 1); z = 2.25; tube([(x + .25, y, z), (x - .06, y, z), (x - .08, y, z + .05)], .014, iron_, res=6); tube([(x - .05, y, z), (x - .05, y + .02, z - L_)], .013, iron_, res=6)
        if k == 'tongs': tube([(x - .05, y, z - .1), (x - .04, y + .09, z - L_ * .7), (x - .04, y + .03, z - L_)], .012, iron_, res=6)
        if k == 'ladle': lathe([(0, -.07), (.08, -.06), (.115, .02), (.105, .02), (.07, -.045), (0, -.055)], (x - .08, y + .02, z - L_), bronze(.1, .4, (.4, .22, .1)), 24)
        if k == 'ham': box((.09, .20, .09), (x - .05, y + .02, z - L_ - .05), iron_, bev=.012)
    # a crane beam over the pit, chain and hook, and the bellows
    tube([(-.6, 3.9, 3.15), (3.8, 1.2, 3.25)], .12, wood((.20, .13, .08), 'X'), res=8); P_ = Vector((2.5, 2.0, 3.12))
    for i in range(17): o = tube([(.05 * math.cos(a), .028 * math.sin(a), 0) for a in np.linspace(0, 6.283, 10, False)], .010, iron_, res=5, cyclic=True); o.matrix_basis = Matrix.Translation(P_ - Vector((0, 0, .078 * i))) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Rotation(math.pi / 2 * (i % 2), 4, 'X')
    tube([(2.5, 2.0, 1.86), (2.5, 2.0, 1.74), (2.56, 2.0, 1.66), (2.50, 2.0, 1.60), (2.43, 2.0, 1.66)], .016, iron_, res=6)
    w_ = wood((.23, .15, .09)); 
    for k_, z_ in ((0, .42), (.16, .78)): o = slab([(0, -.07), (.2, -.10), (.62, -.36), (.95, -.30), (1.05, 0), (.95, .30), (.62, .36), (.2, .10), (0, .07)], .04, w_, Matrix.Translation((-3.35, .55, z_)) @ Matrix.Rotation(-.55, 4, 'Z') @ Matrix.Rotation(-k_, 4, 'Y'), .01)
    for i in range(5): o = tube([(.18 + .2 * abs(math.sin(t)) + (.62 if abs(math.cos(t)) < .7 else .2) * 0 + .45 * (1 + math.cos(t)), (.12 + .20 * (1 + math.cos(t)) * .5 + .05) * math.sin(t) * 1.25, 0) for t in np.linspace(0, 6.283, 26, False)], .035, cloth((.16, .09, .05)), res=6, cyclic=True); o.matrix_basis = Matrix.Translation((-3.35, .55, .47 + i * .068)) @ Matrix.Rotation(-.55, 4, 'Z') @ Matrix.Rotation(-.032 * i, 4, 'Y')
    for i in range(7): t = rnd.uniform(0, 6.28); r_ = rnd.uniform(.2, 1.0); lathe([(.10, 0), (.13, .16), (.12, .19), (.09, .17), (.07, .03), (0, .03)], (1.25 + .5 * math.cos(t) * r_, 1.55 + .4 * math.sin(t) * r_, 0), stone((.26, .20, .16), None), 18, (rnd.choice([0, 0, 1.4]), 0, t))
    scratches(TR((-4.0, -.9, .9), math.pi / 2), 85, ('tally', 'face'), off=.0); lamp((1.2, -2.6, 2.1), 16, (1, .55, .25), .06); oil_lamp((1.0, 3.95, 1.30), 14)
    area((0, 0, 3.6), (0, 0, 0), 2, 130, (.62, .74, 1)).visible_camera = False
    return (.25, -.35, EYE)

def drift(loc, rot=0, s=1.0):
    M = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(s, 4)
    for o in (lathe([(0, 0), (.012, 0), (.02, .06), (.022, .2), (.028, .22), (.026, .27), (0, .275)], (0, 0, 0), iron(), 16, (0, math.pi / 2, 0)), tube([(.0, -.13, 0), (.34, -.1, 0)], .016, wood((.4, .28, .17), 'X')), box((.075, .14, .075), (.34, -.1, -.0375), iron(), bev=.008)): o.matrix_basis = M @ o.matrix_basis

def school(state='shut'):
    world(sun_el=22, sun_az=120, strength=.2, sun=False); W = painted((.05, .10, .10), (.50, .44, .32), 1.0)
    shell_rect(7.4, 6.4, 3.8, [('s', 0, 0, 1.7, 2.9), ('w', -1.3, 1.4, 1.0, 1.0), ('e', 1.3, 1.4, 1.0, 1.0), ('w', 1.4, 1.4, 1.0, 1.0), ('n', 2.2, 0, 1.4, 2.4)], mat=W)
    tablet('primer', 2.5, (-1.2, 3.16, .85), 0, 84);
    fallen(IN('w', .1, .1, 3.7), 1.5, 1.2, 3); split(IN('n', .75, 0, 3.2), [(.0, 3.6), (.25, 2.7), (.05, 1.7), (.35, .2)], 2, 8); split(IN('e', 0, 0, 3.7), [(1.9, 3.6), (1.6, 2.4), (2.0, 1.4)], 5, 5); scratches(IN('s', -2.5, .5, 3.2), 11, ('boat', 'man', 'face'), .012, 1.15); scratches(IN('w', -2.4, .45, 3.7), 12, ('man', 'boat'), .012, 1.1); vine(IN('w', 1.4, .5, 3.7), 1.6, 1.9, 460, 9, leaf((.07, .085, .03))); lobsterpot((2.9, -2.6, 0), .7, True); basket((-3.2, 2.5, 0), .22, .28, (.3, .27, .2), 5); pot((-3.1, -2.6, 0), 1.0, (.33, .24, .16), True); rubble((3.2, -.4, 0), .5, 16, laid(LIME, True), 5, .10); rosettes(FLOOR[:40], .055, 5, thin((.10, .14, .07), (.20, .22, .10), .2, .3))
    box((2.7, .14, .1), (-1.2, 3.1, .74), wood((.2, .14, .09), 'X'))
    w = wood((.24, .17, .11), 'X', grey=.7)
    for i, (x, y, r) in enumerate(((-1.9, 1.0, .03), (-1.9, -.4, -.05), (.0, .95, .02), (-.1, -1.9, .5))):
        table(1.5, .42, .62, (x, y, 0), r, w); table(1.4, .26, .36, (x, y - .5, 0), r, w)
    rnd = random.Random(4); wm = N('weed2'); wm = wm.out((.07, .08, .025), .4)
    for i in range(46):
        x, y = rnd.uniform(-3.5, 3.5), rnd.uniform(-3, 3); a = rnd.random() * 6.3; l = rnd.uniform(.2, .6); tube([(x + math.cos(a) * l * s + .03 * math.sin(s * 7), y + math.sin(a) * l * s, .015) for s in np.linspace(0, 1, 6)], .014, wm)
    for i in range(5): sl_ = box((.26, .19, .012), (-1.9 + .4 * (i % 2) - .2, 1.0 - 1.4 * (i // 2 % 2), .625), flat((.03, .035, .04), .5), (0, 0, rnd.uniform(-.4, .4)), .003)
    st = stone(LIME, None); voussoirs(1.4, 2.4, .3, (2.2, 3.1, 0), st, (0, 0, 0), .26, 9); door(1.38, 2.38, (2.2, 3.35, 0), (0, 0, 0), wood((.24, .16, .1)), 0 if state == 'shut' else 1.3)
    if state != 'shut': box((1.3, .05, 2.3), (2.2, 3.9, 0), flat((.9, .62, .35), .9, 0, .22))
    tablet('reading', 1.7, (2.2, 3.05, 2.72), 0, 84)
    for i in range(3): o = lathe([(.17, 0), (.17, .05), (.14, .07), (.13, .03), (0, .03)], (0, 0, 0), bronze(.25, .28), 32); o.matrix_basis = Matrix.Translation((3.52, 1.5 + .42 * (1 - i), 1.45)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    box((.24, 1.5, .62), (3.68, 1.5, 1.14), st, bev=.03)
    for l, k, p in (((-3.6, 1.35, 1.9), (0, .6, .4), 120), ((-3.6, -1.35, 1.9), (0, -.6, .4), 120), ((3.6, -1.3, 1.9), (0, -.5, .4), 120), ((0, -3.1, 1.6), (0, 2, 1), 100)): window_light(l, k, .9, .9, p)
    box((60, 60, .1), (0, 0, -.3), rock(tide=False, base=(.30, .26, .2)))
    for a in range(12): t = 2 * math.pi * a / 12; box((14, 3, 11 + 3 * math.sin(a * 2.1)), (24 * math.cos(t), 24 * math.sin(t), -1), rock(tide=False, base=(.42, .38, .30)), (0, 0, t + math.pi / 2), .3)
    sunlamp(24, 262, 6, (1, .84, .62)); return (.55, -.55, EYE)

def reading():
    world(sun_el=35, strength=.2, sun=False); shell_round(2.9, 3.4, [(90 + 62, 1.5, .8, .8), (270, 0, 1.3, 2.4)], mat=painted((.10, .045, .035), (.56, .46, .30), 1.0), oculus=.6)
    door(1.28, 2.38, (0, -3.2, 0), (0, 0, math.pi)); voussoirs(1.3, 2.4, .3, (0, -2.95, 0), stone(LIME, None), (0, 0, math.pi), .26, 9)
    tablet('almanac', 2.05, (0, 2.72, .55), 0, 78, thick=.14);
    fallen(IN(120, 0, .3, 2.9), 1.0, 1.3, 7); split(IN(62, 0, 0, 2.9, .015), [(.0, 3.3), (-.3, 2.2), (.1, 1.2), (-.1, .4)], 3, 7); scratches(IN(300, 0, .5, 2.9, .01), 21, ('tally', 'boat'), .0); seedling((-.9, 1.75, 0), 1.0, 5); seedling((-1.25, 1.55, 0), .7, 8); vine(IN(152, 0, .8, 2.9), 1.1, 1.6, 380, 12); rosettes([(.4 * math.cos(q) * k, .4 * math.sin(q) * k, 0) for k in (1, 1.9) for q in (0, 1.1, 2.3, 3.5, 4.6)], .055, 7)
    # the Office of the Day, copied out large, pinned to a board on the shelves
    M_ = IN(-18, 0, 1.0, 2.42); o = box((.66, .03, .78), (0, 0, 0), oldpaint(SEA_, .5), bev=.008); o.matrix_basis = M_; o = box((.54, .008, .66), (0, -.022, .06), paper(), bev=0); o.matrix_basis = M_ @ o.matrix_basis
    for i in range(9): o = tube([(-.20, -.028, .62 - i * .06), (.20 - .1 * ((i * 7) % 3), -.028, .62 - i * .06 + .004)], .0035, flat((.09, .06, .05), .9), res=2); o.matrix_basis = M_ @ o.matrix_basis
    box((2.4, .5, .5), (0, 2.75, 0), stone(LIME, None), bev=.04)
    w = wood((.22, .14, .085), 'X')
    for a in (20, -22, 170, 202):
        t = math.radians(a); M = Matrix.Rotation(t - math.pi / 2, 4, 'Z') @ Matrix.Translation((0, 2.55, 0)); rnd = random.Random(a)
        for z in (.4, .95, 1.5, 2.05): o = box((1.5, .36, .04), (0, 0, z), w, bev=.005); o.matrix_basis = M @ o.matrix_basis
        for x in (-.75, .75): o = box((.05, .38, 2.4), (x, 0, 0), wood((.22, .14, .085))); o.matrix_basis = M @ o.matrix_basis
        for z in (.44, .99, 1.54):
            x = -.66
            while x < .62:
                tw = rnd.uniform(.035, .09); th = rnd.uniform(.26, .42)
                if rnd.random() < .8: o = box((tw, .24, th), (x + tw / 2, -.03, z), sailcloth(rnd.choice([(.44, .36, .25), (.33, .28, .22), (.42, .27, .15), (.24, .20, .15)])) if rnd.random() < .7 else cloth(rnd.choice([(.2, .07, .05), (.06, .11, .13), (.22, .16, .07)])), (0, rnd.uniform(-.04, .04), 0), .006); o.matrix_basis = M @ o.matrix_basis
                x += tw + .012
    table(1.3, .75, .78, (1.15, .85, 0), -.5); book((1.1, .85, .78), -.45); oil_lamp((1.6, .75, .78), 20)
    lathe([(.0, .40), (.2, .42), (.22, .46), (0, .47)], (.7, .15, 0), wood(), 24)
    for i in range(3): tube([(.7 + .15 * math.cos(2.1 * i), .15 + .15 * math.sin(2.1 * i), 0), (.7 + .1 * math.cos(2.1 * i), .15 + .1 * math.sin(2.1 * i), .42)], .02, wood())
    window_light((-2.5, 1.33, 1.95), (0, 0, .6), .7, .7, 80); a = area((0, 0, 5.0), (0, 0, 0), .9, 120, (.85, .93, 1)); a.visible_camera = False; return (0, -.55, EYE)

def study():
    world(sun_el=22, sun_az=200, strength=.24, sun=False, clouds=.5); shell_round(3.7, 3.5, [(155, .95, 1.5, 1.9), (100, 1.5, .85, .85), (210, 1.5, .85, .85), (315, 0, 1.3, 2.5)], mat=painted((.045, .085, .10), (.55, .43, .27), 1.1))
    door(1.28, 2.48, (3.95 * math.cos(math.radians(315)), 3.95 * math.sin(math.radians(315)), 0), (0, 0, math.radians(315 + 90))); voussoirs(1.3, 2.5, .3, (3.72 * math.cos(math.radians(315)), 3.72 * math.sin(math.radians(315)), 0), stone(LIME, None), (0, 0, math.radians(45)), .26, 9)
    # what the window shows: sea and the far cliff
    me = bpy.data.meshes.new('sea'); s = 900; me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); me.update(); link(me, 'sea', water('high', 1), (0, 0, -14))
    # desk at the window, a chair, the journal
    a = math.radians(155); c, s_ = math.cos(a), math.sin(a); table(1.7, .8, .8, (2.45 * c, 2.45 * s_, 0), a + math.pi / 2); book((2.3 * c, 2.3 * s_, .8), a - math.pi / 2); oil_lamp((2.5 * c + .65 * s_, 2.5 * s_ - .65 * c, .8), 18)
    cw = wood((.2, .13, .08)); M = Matrix.Translation((1.45 * c, 1.45 * s_, 0)) @ Matrix.Rotation(a + math.pi / 2 + .5, 4, 'Z'); before = set(bpy.data.objects)
    box((.5, .46, .05), (0, 0, .44), cw); box((.5, .05, .75), (0, .22, .46), cw); [box((.05, .05, .44), (x, y, 0), cw) for x in (-.21, .21) for y in (-.2, .2)]; box((.44, .4, .06), (0, 0, .49), cloth((.09, .14, .16)), bev=.03)
    for o in set(bpy.data.objects) - before: o.matrix_basis = M @ o.matrix_basis
    # hearth
    split(IN(268, 0, 0, 3.7, .02), [(.4, 3.4), (.1, 2.4), (.5, 1.3)], 3, 6); fallen(IN(246, 0, .15, 3.7), 1.2, 1.1, 5); vine(IN(100, .0, 1.2, 3.7), 1.2, 1.5, 300, 13); seedling((3.1 * math.cos(math.radians(78)), 3.1 * math.sin(math.radians(78)), 0), .9, 4)
    # the copied chart, framed in driftwood
    M_ = IN(126, 0, 1.05, 3.62); o = box((1.25, .03, .95), (0, 0, 0), oldpaint((.33, .29, .23), .4), bev=.012); o.matrix_basis = M_; o = box((1.12, .008, .82), (0, -.022, .065), paper(), bev=0); o.matrix_basis = M_ @ o.matrix_basis; ik = flat((.13, .08, .05), .9); rr = random.Random(5)
    for k, (R_, w_) in enumerate(((.27, .005), (.215, .003), (.15, .003), (.08, .0025))): o = tube([(R_ * (1 + .22 * math.sin(2 * q + 1) + .10 * math.sin(5 * q + k)) * math.cos(q) * 1.15, -.029, .50 + R_ * (1 + .16 * math.sin(3 * q)) * math.sin(q) * .95) for q in np.linspace(0, 6.283, 44, False)], w_, ik, cyclic=True, res=2); o.matrix_basis = M_ @ o.matrix_basis
    for pts in ([(-.52, .24), (-.3, .19), (-.05, .15), (.2, .17), (.52, .11)], [(-.5, .70), (-.38, .55), (-.40, .36), (-.46, .24)]): o = tube([(x, -.029, z) for x, z in pts], .0045, ik, res=2); o.matrix_basis = M_ @ o.matrix_basis
    for i in range(9): x, z = rr.uniform(-.5, .5), rr.choice([rr.uniform(.12, .22), rr.uniform(.72, .82)]); o = lathe([(0, 0), (.012, 0), (0, .004)], (x, -.028, z), ik, 8, (math.pi / 2, 0, 0)); o.matrix_basis = M_ @ o.matrix_basis; o = tube([(x + .025, -.029, z), (x + .09, -.029, z + .002)], .002, ik, res=1); o.matrix_basis = M_ @ o.matrix_basis
    t = math.radians(35); h = (3.45 * math.cos(t), 3.45 * math.sin(t)); R = (0, 0, t - math.pi / 2); st = stone(LIME, None); voussoirs(1.0, 1.1, .5, (*h, 0), st, R, .24, 9); prism(arch_pts(1.0, 1.1), .1, (h[0] * 1.04, h[1] * 1.04, 0), flat((.01, .008, .006), 1), R, 0); box((1.7, .6, .1), (*h, 1.42), st, R)
    # the fire has burned down: charred logs over a bed of embers
    ru = random.Random(12); cx, sx = math.cos(t), math.sin(t); at = lambda u, v, z: (h[0] * 1.0 - u * sx - v * cx, h[1] * 1.0 + u * cx - v * sx, z)
    for i in range(150):
        u, v = ru.gauss(0, .17), ru.uniform(-.02, .20); q = math.hypot(u / .30, (v - .09) / .13); hot = max(0, 1 - q) * ru.uniform(.3, 1.4); pebble_(at(u, v, .05 + ru.uniform(0, .05) * (1.3 - min(1, q))), ru.uniform(.014, .034), flat((1, .16 + .22 * min(1, hot), .02 + .05 * hot), .8, 0, round(5 * hot, 1)) if hot > .12 else flat((.035, .03, .028) if ru.random() < .6 else (.24, .22, .20), .95), ru)
    for a, b, r_ in (((-.36, .05, .10), (.28, .13, .15), .050), ((.36, .03, .10), (-.16, .16, .20), .044), ((-.10, .17, .10), (.14, .01, .23), .036)): tube([at(*a), at(*[(p + q) / 2 + ru.uniform(-.015, .015) for p, q in zip(a, b)]), at(*b)], r_, flat((.030, .024, .021), .95), res=10)
    lamp((h[0] * .92, h[1] * .92, .45), 55, (1, .45, .16), .15)
    # tide model: nested rings, moon and water
    b = bronze(.08, .22); p = Vector((-.2, 1.2, 0)); lathe([(.3, 0), (.3, .05), (.05, .1), (.04, .8), (.12, .9), (0, .92)], tuple(p), b, 32); cc = p + Vector((0, 0, 1.4))
    for r, ax in ((.48, 0), (.42, 1), (.36, 2)):
        pts = [((r * math.cos(q), 0, r * math.sin(q)), (r * math.cos(q), r * math.sin(q) * .95, r * math.sin(q) * .3), (0, r * math.cos(q), r * math.sin(q)))[ax] for q in np.linspace(0, 2 * math.pi, 48, False)]; tube([tuple(cc + Vector(q)) for q in pts], .011, b, cyclic=True)
    lathe([(.15 * math.cos(q), .15 * math.sin(q)) for q in np.linspace(-math.pi / 2, math.pi / 2, 16)], tuple(cc), flat((.05, .16, .19), .15), 32); lathe([(.05 * math.cos(q), .05 * math.sin(q)) for q in np.linspace(-math.pi / 2, math.pi / 2, 12)], tuple(cc + Vector((.42, 0, .23))), flat((.8, .78, .7), .5), 24)
    B_ = Matrix.Translation((2.55, -.95, 0)) @ Matrix.Rotation(-1.92, 4, 'Z'); had = set(bpy.data.objects); box((1.75, .5, .06), (0, 0, .70), wood((.24, .16, .10), 'X')); [box((.08, .42, .70), (x, 0, 0), wood((.24, .16, .10))) for x in (-.75, .75)]; new = set(bpy.data.objects) - had
    for o in new: o.matrix_basis = B_ @ o.matrix_basis
    had = set(bpy.data.objects); drum(8, (2.55, -.95, .76), -1.92, [1, -1, -1, 1, 1, 0, -1, 0], crank=False, sign=True)
    for o in set(bpy.data.objects) - had: o['keep'] = 1
    window_light((1.2, -1.6, 3.0), (2.5, -.95, 1.1), .5, .5, 16)
    # wall where the word was written and scraped out, over and over
    t = math.radians(62); sl = G.Slab(9, 9, 60, 5); rnd = random.Random(6)
    for i in range(4):
        for j in range(4): sl.hollow(1.3 + i * 2.1 + rnd.uniform(-.25, .25), 1.3 + j * 2.1 + rnd.uniform(-.25, .25), rnd.uniform(.45, .8))
    G.carved(sl, 1.9, (3.5 * math.cos(t), 3.5 * math.sin(t), 1.35), (0, 0, t - math.pi / 2), base=(.52, .42, .28), depth=.02, thick=.05, edge=.02)
    box((.9, 2.0, .45), (2.9 * math.cos(math.radians(268)), 2.9 * math.sin(math.radians(268)), 0), cw, (0, 0, .1)); box((.86, 1.9, .16), (2.9 * math.cos(math.radians(268)), 2.9 * math.sin(math.radians(268)), .45), cloth((.12, .17, .18)), (0, 0, .1), .06)
    window_light((3.3 * c, 3.3 * s_, 2.0), (0, 0, .8), 1.3, 1.7, 170); window_light((3.4 * math.cos(math.radians(210)), 3.4 * math.sin(math.radians(210)), 1.95), (0, 0, .5), .8, .8, 60); window_light((-.6, 3.35, 1.95), (0, 0, .5), .8, .8, 50)
    area((0, 0, 5.8), (0, 0, 0), 1.6, 26, (.9, .93, 1)).visible_camera = False; return (0, -.25, EYE)

def gateroom(state='shut'):
    """inside the Mouth: a half-round tunnel, the barrel, and the outer gate"""
    world(sun_el=2.0, sun_az=2, strength=.5, clouds=.45, aerosol=2.2, seed=5.0, cloud_col=(1.2, .72, .55)); R = 6.0; st = stone(PALE, (1.5, .62)); n = 40; L = 17
    v = [(R * math.cos(math.pi * i / n), y, R * math.sin(math.pi * i / n)) for y in (-6, L) for i in range(n + 1)]; me = bpy.data.meshes.new('tun'); me.from_pydata(v, [], [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)]); me.update()
    uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li in p.loop_indices: vi = me.loops[li].vertex_index; uv.data[li].uv = (me.vertices[vi].co.y, (vi % (n + 1)) / n * math.pi * R)
    o = link(me, 'tun', st); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .8; m.offset = -1
    for y in (-5.6, 1.5, 8.5, 14.9): 
        for i in range(19):
            a0, a1 = math.pi * i / 19 + .004, math.pi * (i + 1) / 19 - .004; r0 = R - .28; prism([(r0 * math.cos(a0), r0 * math.sin(a0)), ((R + .1) * math.cos(a0), (R + .1) * math.sin(a0)), ((R + .1) * math.cos(a1), (R + .1) * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))], .8, (0, y, 0), stone(LIME, None), bev=.03)
    # walkways either side of still water
    pv = stone(FL, (1.1, .8), .02)
    for sx in (-1, 1): box((3.1, L + 1, 1.2), (sx * 4.45, L / 2 - .4, -1.1), pv, bev=.05)
    box((12, 5.0, 1.2), (0, -3.4, -1.1), pv, bev=.05)
    me = bpy.data.meshes.new('w'); me.from_pydata([(-3, -1, 0), (3, -1, 0), (3, L, 0), (-3, L, 0)], [], [(0, 1, 2, 3)]); me.update(); link(me, 'w', water('high', .012), (0, 0, -.22))
    if state != 'shut':
        me = bpy.data.meshes.new('w2'); s = 900; me.from_pydata([(-s, L, 0), (s, L, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); me.update(); link(me, 'w2', water('high', .012), (0, 0, -.22))
        rocks(5, (12, 40, 30, 70), rock(), 5, 3, 9, -1)
    # outer gate
    b = bronze(.75, .42); g2 = bronze(.3, .3); op = 0 if state == 'shut' else 1.32
    for sg in (-1, 1):
        r = R - .3; pts = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 24)] + [(0, 0)]; H = Matrix.Translation((sg * r, L - .6, 0)) @ Matrix.Rotation(-sg * op, 4, 'Z') @ Matrix.Translation((-sg * r, 0, 0))
        o = prism([(sg * x, z) for x, z in pts] + [], .35, (0, 0, 0), b, bev=0); o.matrix_basis = H
        for k in (2.0, 3.9, 5.5): t = tube([(sg * k * math.cos(a), -.22, k * math.sin(a) + .04) for a in np.linspace(0, math.pi / 2, 20)], .075, g2); t.matrix_basis = H
        for a in (22, 45, 68): t = tube([(0, -.22, 0), (sg * 5.5 * math.cos(math.radians(a)), -.22, 5.5 * math.sin(math.radians(a)))], .06, g2); t.matrix_basis = H
    # the barrel that sings the gate
    box((2.3, .8, .82), (0, -1.75, .1), stone(LIME, (.8, .4)), bev=.04); drum(8, (0, -1.75, .92), 0, 0, sign=True)
    for x, r in ((-3.6, .85), (3.6, .52)):
        bell((x, -1.6, 2.6 if r > .6 else 3.0), r); tube([(x, -1.6, 2.6 + r * 1.9 if r > .6 else 3.0 + r * 1.9), (x, -1.6, 5.0)], .05, iron()); tube([(x, -1.65, 2.5), (x * .5, -1.75, 1.6), (x * .32, -1.75, 1.5)], .012, cloth((.45, .36, .22)))
    # back wall with the inner doors standing open
    for y, sx, sd in ((3.2, -1, 3), (10.0, 1, 4)): crack(Matrix.Translation((sx * 5.62, y, 0)) @ Matrix.Rotation(-sx * math.pi / 2, 4, 'Z') @ Matrix.Rotation(.20, 4, 'X'), [(-.3, 2.6), (.2, 1.8), (-.1, 1.0), (.3, .2)], 7, sd, off=.12)
    ribs(Matrix.Translation((-5.55, 10.2, .2)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 2.0, 1.5, 6); rubble((-5.0, 10.2, .1), .7, 18, laid(LIME, True), 3, .16); [coil((x, -4.6, .1), .3, 5, int(x * 3)) for x in (-2.4, 2.6)]
    box((13, .6, 7), (0, -6.2, -.5), stone(PALE, (1.5, .62))); prism([(4 * math.cos(a), 4 * math.sin(a)) for a in np.linspace(0, math.pi, 30)], .3, (0, -5.95, .1), b, bev=.0)
    for r_ in (1.3, 2.5, 3.6): tube([(r_ * math.cos(q), -5.76, .1 + r_ * math.sin(q)) for q in np.linspace(0, math.pi, 30)], .07, g2)
    for q in (22, 45, 68, 90, 112, 135, 158): tube([(0, -5.76, .12), (3.95 * math.cos(math.radians(q)), -5.76, .1 + 3.95 * math.sin(math.radians(q)))], .055 if q != 90 else .10, g2)
    crack(Matrix.Translation((2.0, -5.78, 0)), [(.4, 2.9), (.1, 2.0), (.5, 1.1)], 6, 9, off=.03)
    for x, y in ((-5.2, -3), (5.2, -3), (-5.2, 6), (5.2, 6), (-5.2, 12.5), (5.2, 12.5)): oil_lamp((x, y, .1), 110 if y < 0 else 80, s=2.4)
    if state != 'shut': area((0, L + 1, 2.5), (0, 0, 1), 8, 230, (1, .56, .30), 4).visible_camera = False
    return (0, -3.3, EYE + .1)

def ending():
    """on the outer sill at dusk: a calm sea, an empty chair, a small light going away"""
    world(sun_el=1.2, sun_az=8, strength=.5, clouds=.47, aerosol=2.4, seed=5.0, cloud_col=(1.25, .70, .5)); thole.INDOORS = False; R = 6.0; st = stone(PALE, (1.6, .7))
    heightfield(lambda X, Y: np.where(Y < -3.5, 0, -6) + smooth(-3.0, -9, Y) * (15 + 9 * fbm(X, Y, 18, 6, 4, True)) + smooth(-1, -6, Y) * 6 * fbm(X, Y, 7, 5, 8), -90, 90, -60, 3, 420, 200, rock(), 'cl')
    w = box((17, 3, 13), (0, -4.6, -3), stone(LIME, (2.2, .9)), bev=.08); c = prism([(R * math.cos(a), R * math.sin(a)) for a in np.linspace(0, math.pi, 40)], 9, (0, -4.6, .12), None, bev=0); cut(w, c)
    for i in range(21):
        a0, a1 = math.pi * i / 21 + .004, math.pi * (i + 1) / 21 - .004; prism([(R * math.cos(a0), R * math.sin(a0)), ((R + 1) * math.cos(a0), (R + 1) * math.sin(a0)), ((R + 1) * math.cos(a1), (R + 1) * math.sin(a1)), (R * math.cos(a1), R * math.sin(a1))], .8, (0, -3.0, .12), stone(PALE, None), bev=.04)
    prism([(R * .99 * math.cos(a), R * .99 * math.sin(a)) for a in np.linspace(0, math.pi, 40)], .2, (0, -9, .1), flat((.05, .03, .02), 1), bev=0)
    for sx in (-1, 1): box((3.1, 9, 1.2), (sx * 4.45, -4.0, -1.1), st, bev=.05)
    box((3.4, 5.2, 1.0), (4.6, 3.12, -.9), stone(PALE, (1.1, .8), tide=False), bev=.05)
    sea(-.12, 'mid', wind=.03)
    rn = random.Random(3); q = [(rn.uniform(3.0, 6.2), rn.uniform(.8, 5.5), .10) for _ in range(120)]; q = [p for p in q if math.hypot(p[0] - 4.7, p[1] - 1.0) > .55 and math.hypot(p[0] - 4.4, p[1] - 3.2) > .5]; bells(q[:46], .42, 5, True); rosettes(q[46:84], .09, 6); plumes(q[84:], .26, 7)
    vine(Matrix.Translation((7.4, -3.12, 3.8)), 1.8, 4.2, 800, 5); crack(Matrix.Translation((-7.3, -3.1, 0)), [(.2, 8), (-.2, 6), (.3, 4), (0, 1.5)], 9, 4, off=.04)
    cw = wood((.2, .13, .08)); M = Matrix.Translation((4.4, 3.2, .1)) @ Matrix.Rotation(.35 + math.pi, 4, 'Z'); before = set(bpy.data.objects)
    box((.5, .46, .05), (0, 0, .44), cw); box((.5, .05, .75), (0, .22, .46), cw); [box((.05, .05, .44), (x, y, 0), cw) for x in (-.21, .21) for y in (-.2, .2)]; box((.44, .4, .06), (0, 0, .49), cloth((.09, .14, .16)), bev=.03)
    for o in set(bpy.data.objects) - before: o.matrix_basis = M @ o.matrix_basis
    oil_lamp((3.7, 3.4, .1), 26, s=1.4); oil_lamp((5.6, -1.2, .1), 40, s=2.0)
    for x, y, s in ((-9, 62, 1.0), (4, 105, 1.0), (9, 118, 1.0), (17, 140, 1.0), (22, 170, 1.0)): skiff((x, y, -.22), 1.35, s, mast=True, oars=False); lathe([(0, 0), (.13, .05), (.13, .2), (0, .3)], (x - .3, y - 1.4, .9), flat((1, .55, .2), .5, 0, 60), 12); lamp((x - .3, y - 1.8, 1.0), 60, (1, .55, .2), .1)
    heightfield(lambda X, Y: -6 + 17 * np.exp(-(((X + 46) / 6) ** 2 + ((Y - 95) / 9) ** 2) ** 2) * (.6 + .7 * fbm(X, Y, 9, 5, 3)) + 11 * np.exp(-(((X + 33) / 4) ** 2 + ((Y - 88) / 5) ** 2) ** 2) * (.6 + .7 * fbm(X, Y, 7, 5, 4)) + 14 * np.exp(-(((X - 52) / 8) ** 2 + ((Y - 105) / 8) ** 2) ** 2) * (.6 + .7 * fbm(X, Y, 8, 5, 6)), -70, 75, 60, 130, 300, 200, rock(), 'stacks')
    return (4.7, 1.0, .1 + EYE)

def undercroft(state='last'):
    """what the island stands on"""
    world(sun_el=5, strength=0, sun=False); b = bronze(.35, .3); b2 = bronze(.6, .36); dk = bronze(.8, .45); st = laid(PALE, False); pin = bronze(.05, .18, (.72, .47, .18)); rnd = random.Random(9)
    def drum_(x, z, r, rows, y0=-9.0, y1=30.0, pins=True):
        o = cyl(r, y1 - y0, (0, 0, 0), b if abs(x) < 6 else dk, seg=120); o.matrix_basis = Matrix.Translation((x, y0, z)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')
        for k in range(int((y1 - y0) / 3.0)): o = lathe([(r - .02, -.09), (r + .07, -.09), (r + .07, .09), (r - .02, .09)], (0, 0, 0), b2, 120); o.matrix_basis = Matrix.Translation((x, y0 + 3.0 * k + .4, z)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')
        if not pins: return
        v, f = [], []; sg = -1 if x > 0 else 1
        for i in range(int(16 / .22)):
            y = -6.5 + i * .22
            if min(abs(y - (y0 + 3.0 * k + .4)) for k in range(12)) < .13: continue
            for j in range(rows):
                a = (math.pi / 2 - sg * math.radians(6 + j * 3.6)) ; q = rnd.random()
                if q > .52: continue
                c = Vector((x + r * math.cos(a), y, z + r * math.sin(a))); d = Vector((math.cos(a), 0, math.sin(a))); u = Vector((0, 1, 0)); w = d.cross(u); m = len(v); n = 8
                for h, rr in ((0, .024), (.055, .021), (.062, .012)): v += [tuple(c + d * h + (u * math.cos(t) + w * math.sin(t)) * rr) for t in np.linspace(0, 6.283, n, False)]
                f += [(m + e * n + i_, m + e * n + (i_ + 1) % n, m + (e + 1) * n + (i_ + 1) % n, m + (e + 1) * n + i_) for e in range(2) for i_ in range(n)] + [tuple(range(m + 2 * n, m + 3 * n))]
        mesh(v, f, 'pins', pin, True)
    for x, z, r in ((-5.3, .5, 2.9), (5.3, .5, 2.9)): drum_(x, z, r, 26)
    for x, z, r in ((-11.6, 1.0, 2.9), (11.6, 1.0, 2.9), (-18, 1.6, 2.9), (18, 1.6, 2.9), (-8.4, 5.8, 2.4), (8.4, 5.8, 2.4)): drum_(x, z, r, 0, pins=False)
    # the walk: bronze lattice between the drums, worn bright down the middle
    for sx in (-1, 1): tube([(sx * 1.75, -7, 0), (sx * 1.75, 5.2, 0)], .07, b2); rail([(sx * 1.75, -6.4, 0), (sx * 1.75, -1.8, 0)]) if sx < 0 else None
    for k in range(-50, 40): 
        y = k * .16; bw = bronze(.05, .22, (.55, .36, .16))
        for d in (1, -1): p0, p1 = Vector((-1.75, y, -.01)), Vector((1.75, y + d * 3.5 * .577, -.01)); (p1.y < 5.3 and p1.y > -7.2 and p0.y < 5.3) and tube([tuple(p0), tuple(p1)], .014, bw, res=2)
    for x in np.arange(-1.6, 1.65, .16): tube([(x, -7, .004), (x, 5.2, .004)], .012, bronze(.05, .22, (.55, .36, .16)), res=2)
    # great ribs, triangular lacing overhead
    for y in (-5.4, -1.2, 3.0, 7.2, 11.4, 15.6):
        P = [(8.6 * math.cos(t), y, -1 + 7.6 * math.sin(t)) for t in np.linspace(.02, math.pi - .02, 40)]; tube(P, .20, b2, res=14)
        for i in range(2, 38, 3): lathe([(.24, -.05), (.29, -.05), (.29, .05), (.24, .05)], P[i], b, 18)
        if y < 15: 
            for i in range(4, 36, 4): a = P[i]; c = P[min(39, i + 2)]; e = P[max(0, i - 2)]; [tube([a, (q[0], y + 4.2, q[2])], .05, dk, res=6) for q in (c, e)]
    # the great wall: poured stone, one piece, the count cut across it
    o = slab([(x, z) for x, z in [(-3.1, 0), (3.1, 0), (3.1, 3.6), (2.2, 4.5), (0, 4.9), (-2.2, 4.5), (-3.1, 3.6)]], .5, stone((.55, .49, .40), None, tide=False), Matrix.Translation((0, 6.0, -.2)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), .05); tablet('count' if state != 'empty' else 'count0', 5.3, (0, 5.40, 1.35), 0, 60, base=(.44, .39, .31), thick=.10, depth=.05); box((5.6, .5, .5), (0, 5.3, -.2), st, bev=.04)
    crack(Matrix.Translation((0, 5.48, 0)), [(-2.4, 4.0), (-2.1, 3.3), (-2.5, 2.9)], 4, 3, off=.02)
    for i in range(11):   # lines of old writing, too worn to read
        z = 4.05 - i * .10
        if 2.95 < z: tube([(-1.7 + .3 * (i % 3), 5.492, z), (1.7 - .25 * (i % 4), 5.492, z)], .010, flat((.20, .17, .13), .95), res=2)
    # small hands in the bronze
    for i in range(12):
        a = math.radians(158 - 5.5 * (i % 4) + rnd.uniform(-2, 2)); y = 1.6 + .30 * (i % 6) + rnd.uniform(-.05, .05); r = 2.93; c = Vector((5.3 + r * math.cos(a), y, .5 + r * math.sin(a))); d = Vector((math.cos(a), 0, math.sin(a))); u = Vector((0, 1, 0)); w = -d.cross(u); dm = flat((.028, .02, .014), .9); F = Matrix((u, w, d)).transposed().to_4x4(); F.translation = c + d * .004; s_ = .85; tw = rnd.uniform(-.5, .5)
        ob = [slab([(.030 * math.cos(t) * s_, .034 * math.sin(t) * s_) for t in np.linspace(0, 6.283, 14, False)], .003, dm, None, 0)] + [tube([(.027 * math.sin(q) * s_, .030 * math.cos(q) * s_, .001), (L * math.sin(q) * s_, L * math.cos(q) * s_, .001)], .0075 * s_, dm, res=3) for q, L in ((-1.25, .058), (-.42, .080), (-.13, .088), (.15, .082), (.44, .068))]
        for o in ob: o.matrix_basis = F @ Matrix.Rotation(tw, 4, 'Z') @ o.matrix_basis
    # a desk somebody carried down here, papers, a dead lamp, and the way back up
    table(1.1, .6, .8, (2.35, -.6, 0) if False else (1.28, -.6, 0), math.pi / 2); book((1.30, -.6, .8), -math.pi / 2 + .1, .34, .25); oil_lamp((1.36, -1.0, .8), 26, s=1.1); oil_lamp((-1.3, 4.7, 0), 60, s=1.6); oil_lamp((1.4, 4.75, 0), 60, s=1.6); seedling((-1.45, 3.7, 0), .8, 6)
    ladder((0, -6.6, 0), (0, -7.4, 5.5), .5, b2); box((3.2, .4, 6), (0, -7.8, -.2), laid(LIME, False)); lamp((0, -6.6, 4.8), 40, (.8, .9, 1), .2)
    for y in (0, 7, 14, 21): 
        for x in (-8.4, 8.4): a = area((x, y, -2.2), (x * .8, y, 3), 3, 60, (.35, .75, .72)); a.visible_camera = False
    for x in (-5.3, 5.3): a = area((x * .55, 12, 5.6), (x, 12, 0), 2.5, 45, (.45, .75, .8), 16); a.visible_camera = False
    a = area((0, 0, 5.8), (0, .5, 0), 1.6, 26, (1, .72, .42), 6); a.visible_camera = False
    return (0, -3.4, EYE)

def rule_geo(loc, width, now=27, lo=11, hi=27, thick=.05):
    """the bronze rule: thirty marks, green but for the length the pointer has rubbed bright, and the pointer on its chain"""
    x, y, z = loc; k = width / 10; Z = lambda v: z + (1.5 + v) * k; tablet_bronze = tablet('rule', width, loc, 0, 40, base=(.30, .40, .33), depth=width * .012, thick=thick, metal=True); br = bronze(.0, .16, (.80, .52, .20)); gx = x - width / 2 + .62 * k
    box((.80 * k, .012, 33 * k), (gx, y - .008, z), bronze(.95, .6), bev=0); box((.76 * k, .014, (hi - lo) * k), (gx, y - .012, Z(lo)), br, bev=0)
    o = prism([(-.75 * k, .55 * k), (.45 * k, .30 * k), (1.35 * k, 0), (.45 * k, -.30 * k), (-.75 * k, -.55 * k)], .03 * width / .3, (gx, y - .02 * width / .3, Z(now)), bronze(.10, .25, (.62, .38, .15)), bev=.004); tube([(gx - .3 * k, y - .05, Z(now) + .5 * k), (gx - .3 * k, y - .05, z + 33 * k + .5)], .10 * k, iron(), res=6); return Z
def gaugeroom(state='shut'):
    world(sun_el=32, strength=.16, sun=False); st = stone(PALE, None, tide=False); shell_round(3.4, 5.0, [(270, 0, 1.5, 2.9), (205, 3.1, .8, .8), (335, 3.1, .8, .8)], mat=st, dome=False); cyl(4.0, .3, (0, 0, 5.0), st)
    voussoirs(1.5, 2.9, .5, (0, -3.45, 0), laid(LIME, False), (0, 0, math.pi), .30, 11); leaf_door(1.48, 2.88, (0, -3.62, 0), (0, 0, math.pi), line_=1.3)
    # the well: old stone, a lip worn by ropes, and a great way down
    lathe([(1.22, .0), (1.22, .62), (1.28, .72), (1.50, .74), (1.58, .66), (1.55, .1), (1.66, 0)], (0, .55, 0), st, 72); cyl(1.23, .02, (0, .55, .10), flat((.004, .006, .007), .5)); 
    for i in range(14): t = i * .449 + .2; lathe([(.05, 0), (.045, .012)], (1.39 * math.cos(t), .55 + 1.39 * math.sin(t), .738), bronze(.5, .3), 12) if i % 2 else None
    for dx in (-.16, .16): tube([(dx, .55, .1), (dx, .55, 4.6)], .022, iron(), res=6)
    b = bronze(.55, .35); lathe([(.42, -.05), (.46, -.09), (.46, .09), (.42, .05)], (0, .55, 4.62), b, 40, (0, math.pi / 2, 0)); lathe([(0, -.05), (.10, -.05), (.10, .05), (0, .05)], (0, .55, 4.62), b, 24, (0, math.pi / 2, 0)); [tube([(0, .55, 4.62), (0, .55 + .43 * math.cos(q), 4.62 + .43 * math.sin(q))], .02, b) for q in np.linspace(0, 6.283, 7)[:-1]]; tube([(-.7, .55, 4.62), (.7, .55, 4.62)], .05, iron())
    tube([(-.02, 1.0, 4.70), (-.10, 2.96, 4.72)], .018, iron()); lathe([(.12, -.03), (.15, -.05), (.15, .05), (.12, .03)], (-.13, 3.0, 4.6), b, 24, (0, math.pi / 2, 0))
    rule_geo((.12, 3.02, .72), 1.05); box((1.3, .34, .72), (.12, 3.12, 0), st, bev=.05)
    tablet('gaugetable', 1.95, (-2.36, 1.66, .72), math.radians(54.8), 60, thick=.14, tide=False); o = box((2.2, .5, .66), (0, 0, 0), st, bev=.05); o.matrix_basis = IN(145, 0, 0, 2.92)
    # the plate where the day's mark is set
    o = box((.86, .34, .92), (0, 0, 0), st, bev=.05); M_ = IN(62, 0, 0, 2.95); o.matrix_basis = M_; bpy.context.view_layer.update(); m = M_ @ Matrix.Translation((0, -.20, 1.0)); slider_plate(4, tuple(m.translation), math.radians(62 - 90), (0, 0, 0, 0)); o = box((.72, .12, .44), (0, 0, 0), st, bev=.03); o.matrix_basis = M_ @ Matrix.Translation((0, -.05, .92))
    # a ladder behind bars; the bars are on the inside
    A = 18; M_ = IN(A, 0, 0, 2.5); ladder(tuple((M_ @ Matrix.Translation((0, -.30, 0))).translation), tuple((M_ @ Matrix.Translation((0, .15, 5.0))).translation), .5, b); o = cyl(.52, .04, (0, 0, 0), flat((.62, .74, .86), .9, 0, 1.6)); o.matrix_basis = M_ @ Matrix.Translation((0, .10, 4.985))
    with_ = []; a0 = 0 if state != 'open' else math.radians(-104); H_ = M_ @ Matrix.Translation((-.62, -.62, 0)) @ Matrix.Rotation(a0, 4, 'Z')
    for k in range(9): with_.append(tube([(.02 + k * .15, 0, .06), (.02 + k * .15, 0, 2.5)], .020, b))
    for z in (.10, 1.25, 2.46): with_.append(tube([(0, 0, z), (1.24, 0, z)], .030, b))
    for fam in (1, -1): with_ += [tube([(.02 + .15 * k, .0, 1.25), (.02 + .15 * (k + fam * 4), 0, 2.46)], .011, b) for k in range(9) if 0 <= k + fam * 4 <= 8]
    for o in with_: o.matrix_basis = H_ @ o.matrix_basis
    for x in (-.70, .72): o = box((.12, .12, 5.0), (0, 0, 0), st, bev=.02); o.matrix_basis = M_ @ Matrix.Translation((x, -.62, 0))
    # what the last keeper left
    table(1.0, .62, .78, (-1.95, -1.35, 0), .7); book((-1.95, -1.35, .78), .75); oil_lamp((-2.25, -1.05, .78), 26); seedling((-2.4, -.45, 0), .9, 4); coil((1.9, -1.9, 0), .3, 6, 3); pot((2.2, -1.3, 0), 1.0); barrel((1.55, -2.45, 0)); vine(IN(28, 0, 3.0, 3.36), .8, 1.7, 420, 55); rosettes([(1.72 * math.cos(q), .55 + 1.72 * math.sin(q), 0) for q in np.linspace(0, 6, 17)], .06, 6)
    fallen(IN(112, 0, 3.0, 3.38), 1.0, 1.2, 9); scratches(IN(232, 0, .6, 3.38, .02), 71, ('tally', 'tally', 'boat'), .0); crack(IN(80, .3, 0, 3.38), [(0, 4.8), (.2, 3.9), (-.1, 3.1), (.2, 2.0)], 7, 12, .016, .016)
    for a in (205, 335): t = math.radians(a); window_light((3.1 * math.cos(t), 3.1 * math.sin(t), 3.5), (0, .4, .6), .7, .7, 95)
    a = area((0, .2, 4.8), (0, .5, 0), 1.8, 46, (.80, .90, 1)); a.visible_camera = False; return (.05, -2.05, EYE)

ROOMS = dict(gaugeroom=(gaugeroom, ['shut', 'open']), undercroft=(undercroft, ['last', 'empty']), counting=(counting, ['shut', 'open']), belfry=(belfry_room, ['shut', 'open']), boatstair=(boatstair, ['0', '7']), ledge=(ledge, ['shut', 'open']), foundry=(foundry, ['tool', 'taken']),
             school=(school, ['shut', 'open']), reading=(reading, ['']), study=(study, ['']), gateroom=(gateroom, ['shut', 'open']), ending=(ending, ['']))
def region_of(pts, eye, pad=1.2):
    us, vs = [], []
    for p in pts:
        x, y, z = (p[i] - eye[i] for i in range(3)); us.append(.5 + math.atan2(x, y) / 2 / math.pi); vs.append(.5 - math.degrees(math.atan2(z, math.hypot(x, y))) / 2 / LAT)
    return max(0, min(us) - pad / 360), max(0, min(vs) - pad / 130), min(1, max(us) + pad / 360), min(1, max(vs) + pad / 130)
def corners(x0, x1, y0, y1, z0, z1): return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
_gm = IN(18, 0, 0, 2.5); _gp = [tuple(_gm @ Vector(q)) for q in corners(-2.0, .95, -1.9, -.4, 0, 2.62)]
PATCH = {'gaugeroom:open': _gp, 'undercroft:empty': corners(-2.8, 2.8, 5.35, 5.5, 1.25, 2.9), 'belfry:open': corners(.6, 2.3, -.1, 1.25, -.02, .95), 'counting:open': corners(2.0, 3.2, -1.2, .6, 0, 1.9), 'school:open': corners(1.3, 3.1, 2.9, 3.4, 0, 2.75), 'ledge:open': corners(-1.1, 1.1, 7.0, 7.8, 0.0, 0.0) and corners(-.95, .95, 7.0, 7.8, -2.6, -.05), 'foundry:taken': corners(2.95, 3.6, -.9, -.2, .8, 1.05)}
for k in range(9): PATCH[f'boatstair:b{k}'] = corners(-3.8, -3.1, 2.55, 2.75, .02, 3.2)
for k in range(6): PATCH[f'boatstair:c{k}'] = corners(3.1, 3.8, 2.55, 2.75, .02, 2.2)
for k in range(14): PATCH[f'boatstair:{k}'] = corners(-2.45, 2.45, .2, 4.55, -5, -.35)
if __name__ == '__main__':
    tide, names = sys.argv[1], sys.argv[2].split(',')
    for n in names:
        nm, _, st = n.partition(':'); fn = f"{nm}{'_' + st if st else ''}_{tide}"
        if os.environ.get('SKIP') and os.path.exists(f'{OUT}/{fn}.exr'): continue
        thole.INDOORS = True; os.environ.pop('DRY', None); reset(); f, sts = ROOMS[nm]; eye = f(*([st] if st else [])); pano(eye); reg = None
        if n in PATCH and not os.environ.get('WHOLE'):
            import json; u0, v0, u1, v1 = region_of(PATCH[n], eye); W, H = PANO_W, round(PANO_W * LAT * 2 / 360); reg = (u0, 1 - v1, u1, 1 - v0); json.dump([u0, v0, u1, v1], open(f'{OUT}/{fn}.json', 'w'))
        from age import age_all; age_all(eye, 14, .75, True); render(fn, reg)
