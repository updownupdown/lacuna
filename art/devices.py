"""Framed close-ups of everything the player works by hand. Parts that change are rendered once per
position with the same camera, so the game can assemble any combination by swapping rectangles."""
from rooms import *
from bpy_extras.object_utils import world_to_camera_view
import json
RECT = {}
def frame(loc, look, lens):
    c = cam(loc, look, lens); s = bpy.context.scene; f = {'draft': (800, 400)}.get(Q, (1600, 800)); s.render.resolution_x, s.render.resolution_y = f; s.cycles.samples = int(os.environ.get('SPP', 10 if Q == 'draft' else 40)); bpy.context.view_layer.update(); return c
def px(p):
    v = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(p)); return round(v.x, 4), round(1 - v.y, 4)
def rect(name, pts, pad=0.0):
    q = [px(p) for p in pts]; RECT[name] = [round(max(0, min(x for x, _ in q) - pad), 4), round(max(0, min(y for _, y in q) - pad * 2), 4), round(min(1, max(x for x, _ in q) + pad), 4), round(min(1, max(y for _, y in q) + pad * 2), 4)]
def wipe(objs):
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
class Part:
    def __enter__(s): s.b = set(bpy.data.objects); return s
    def __exit__(s, *a): s.o = set(bpy.data.objects) - s.b
def save(dev): json.dump(RECT, open(f'{OUT}/{dev}.rects.json', 'w'), indent=0); RECT.clear()
def go(name, r=None):
    if os.environ.get('SKIP') and os.path.exists(f'{OUT}/{name}.exr'): return
    from age import age_all
    c = bpy.context.scene.camera; back = age_all(tuple(c.matrix_world.translation), 9, float(os.environ.get('FINE', .55)), True)
    if r: x0, y0, x1, y1 = r; render(name, (x0, 1 - y1, x1, 1 - y0))
    else: render(name)
    back()

def d_scale():
    world(strength=.12, sun=False); W = painted()
    box((8, .5, 5), (0, 1.5, -1.4), W); box((3.4, 1.9, .12), (0, -.05, -.12), stone(PALE, None), bev=.03)
    window_light((-2.6, -1.0, 2.3), (0, 0, .4), 1.2, 1.2, 190); area((2.4, -2.6, 1.6), (0, 0, .4), 1.4, 26, (1, .8, .6)); lamp((1.35, .5, .55), 14, (1, .6, .28), .05)
    frame((0, -3.0, .84), (0, 0, .455), 37)
    for t in (0, -1, 1):
        with Part() as p: pans = balance((0, 0, 0), t)
        bpy.context.view_layer.update()
        RECT[f'pans{t}'] = [px((c[0], c[1] - .02, c[2] + .02)) for c in pans]
        go(f'scale_{t}'); wipe(p.o)
    s = bpy.context.scene; s.render.film_transparent = True
    for o in list(bpy.data.objects):
        if o.type == 'MESH' : o.visible_camera = False
    items = ['small', 'medium', 'large', 'pebble', 'jar', 'sack', 'crate', 'fish', 'anchor']; xs = [-1.06, -.90, -.69, -.46, -.23, .06, .41, .79, 1.10]
    RECT['home'] = [px((x * .93, -.62, 0)) for x in xs]
    d0 = (Vector((0, -.62, 0)) - s.camera.location).length; d1 = (Vector(pans[0]) - s.camera.location).length; RECT['panscale'] = round(d0 / d1, 4)
    for k in items:
        with Part() as p: (weight_geo(k, (0, -.62, 0), 1.15) if k in L_W else goods_geo(k, (-.03 if k == 'fish' else 0, -.62, 0), True, .80 if k == 'fish' else .86))
        rect('it_' + k, [(x, -.62 + y, z) for x in (-.21, .21) for y in (0,) for z in (-.075, .44)]); go('item_' + k, RECT['it_' + k]); RECT['an_' + k] = px((0, -.62, 0)); wipe(p.o)
    save('scale')
L_W = ('small', 'medium', 'large')

def d_chest():
    world(strength=.12, sun=False); box((6, .4, 4), (0, .55, -1), painted()); box((6, 4, .1), (0, -1.6, -.1), stone(FL, (1, .7)))
    window_light((-1.7, -1.9, 1.9), (0, -.3, .4), 1.0, 1.0, 95); area((1.5, -1.6, .9), (0, -.3, .4), .8, 16, (1, .75, .5))
    frame((0, -2.5, .72), (0, -.3, .455), 42)
    for r in range(2):
        z = .385 - r * .335 - .02
        for i in range(4): x = .16 + (i - 1.5) * .14; rect(f's{r * 4 + i}', [(x - .055, -.36, z + .03), (x + .055, -.36, z + .31)])
    allr = [min(RECT[k][0] for k in RECT), min(RECT[k][1] for k in RECT), max(RECT[k][2] for k in RECT), max(RECT[k][3] for k in RECT)]
    for st in (0, -1, 1):
        with Part() as p: chest((0, 0, 0), 0, st)
        go(f'chest_{st}', None if st == 0 else allr); wipe(p.o)
    chest((0, 0, 0), 0, ((1, -1, 1, 0), (1, 1, -1, 1)), True); crank_geo((.12, .0, .72), (0, 1.5, .5)); go('chest_open'); RECT['all'] = allr; save('chest')

def engine_face(lever, plug=True):
    b = bronze(.28, .3); s2 = stone(LIME, None); box((1.5, .6, 1.7), (.1, .56, -.85), s2, bev=.04)
    A = 38; R0, R1 = .43, .56
    pl = prism([(-.28, -.74), (.82, -.74), (.82, .74), (-.28, .74)], .08, (0, .08, 0), b, bev=.02)
    n = 40; an = [math.radians(-A - 5 + (2 * A + 10) * i / n) for i in range(n + 1)]
    c = prism([(R0 * math.cos(a), R0 * math.sin(a)) for a in an] + [(R1 * math.cos(a), R1 * math.sin(a)) for a in reversed(an)], .4, (0, .0, 0), None, bev=0, name='cutter'); cut(pl, c)
    prism([(-.27, -.72), (.80, -.72), (.80, .72), (-.27, .72)], .03, (0, .19, 0), flat((.012, .01, .009), .8), bev=0)
    for a in (A, 0, -A):   # notches
        t = math.radians(a); o = prism([(R1 - .01, -.035), (R1 + .06, -.035), (R1 + .06, .035), (R1 - .01, .035)], .4, (0, 0, 0), None, bev=0, name='cutter'); o.matrix_basis = Matrix.Rotation(-t, 4, 'Y'); cut(pl, o)
        if a: 
            sl = G.Slab(2.4, 1.7, 80); sl.glyph(1.2, .85 - (.35 if a > 0 else -.35), 'water', 'up' if a > 0 else 'down', .85, .1); G.carved(sl, .23, (.60, .02, (.52 if a > 0 else -.68)), base=(.60, .42, .2), depth=.006, thick=0, edge=.004, metal=True, ink=(.03, .03, .03))
    if plug:
        t = 0; pts = []; rnd = random.Random(4)
        for i in range(26): q = 2 * math.pi * i / 26; pts.append((.535 + .115 * math.cos(q) * rnd.uniform(.86, 1.12), .075 * math.sin(q) * rnd.uniform(.8, 1.2)))
        prism(pts, .06, (0, .02, 0), lead(), bev=.012); 
    else:
        sl = G.Slab(2, 2, 70, 7); sl.hollow(1, 1, .7); G.carved(sl, .15, (.70, .03, -.075), base=(.50, .32, .15), depth=.006, thick=0, edge=.002, metal=True)
    lathe([(0, 0), (.11, 0), (.12, .03), (.10, .08), (.05, .1), (0, .1)], (0, .04, 0), bronze(.05, .2, (.7, .45, .18)), 40, (math.pi / 2, 0, 0))
    if lever is None: lathe([(0, 0), (.035, 0), (.035, .012), (0, .012)], (0, -.06, 0), flat((.01, .01, .01), .9), 20, (math.pi / 2, 0, 0)); return
    t = math.radians(A * lever); d = Vector((math.cos(t), 0, math.sin(t))); tube([(0, -.08, 0), tuple(d * .62 + Vector((0, -.08, 0)))], .024, iron()); tube([tuple(d * .5 + Vector((0, -.08, 0))), tuple(d * .5 + Vector((0, .1, 0)))], .018, iron())
    h = lathe([(0, 0), (.03, .01), (.036, .1), (.03, .19), (0, .2)], (0, 0, 0), wood((.36, .23, .13)), 24); h.matrix_basis = Matrix.Translation(d * .60 + Vector((0, -.08, 0))) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()

def d_lever():
    for nm, lv, pg, dusk in (('none', None, True, 0), ('up', 1, True, 0), ('down', -1, True, 0), ('stuck', .42, True, 0), ('up_c', 1, False, 0), ('down_c', -1, False, 0), ('mid_c', 0, False, 1), ('stuck_low', -.42, True, 0)):
        if os.environ.get('SKIP') and os.path.exists(f'{OUT}/lever_{nm}.exr'): continue
        reset(); thole.INDOORS = True; world(**SKY['mid' if dusk else 'high']); engine_face(lv, pg)
        low = nm.startswith('down') or nm == 'stuck_low'; f_ = lambda X, Y: (-16 + 33 * smooth(54, 62, Y) if low else -9 + 26 * smooth(55, 62, Y)) + 10 * fbm(X, Y, 20, 6, 3, True)
        def bare(o): at = o.data.attributes.new('bare', 'FLOAT', 'POINT'); at.data.foreach_set('value', [1.] * len(o.data.vertices)); return o
        if low:   # the harbour lies drained behind it: mud, a few pools, and the cliff still dark to the height the sea had
            bare(heightfield(lambda X, Y: -11.9 + 1.5 * fbm(X, Y, 14, 5, 8) + .35 * fbm(X, Y, 2.6, 4, 9), -90, 90, 5, 64, 300, 160, rock(tide=False, base=(.20, .15, .105)), 'mud'))
            bare(heightfield(lambda X, Y: np.minimum(f_(X, Y + .7), -3.1 + .5 * fbm(X, Y, 7, 4, 5)), -90, 90, 44, 64, 260, 60, rock(tide=False, base=(.17, .17, .095)), 'wet'))
            for q in range(26): r_ = random.Random(q); boulder = lathe([(0, -.4), (.7, -.2), (.8, .2), (.45, .6), (0, .7)], (0, 0, 0), rock(tide=False, base=(.19, .19, .12)), 9); boulder.matrix_basis = Matrix.Translation((r_.uniform(-26, 26), r_.uniform(16, 50), -11.7)) @ Matrix.Rotation(q, 4, 'Z') @ Matrix.Diagonal((r_.uniform(.5, 2.6), r_.uniform(.5, 1.6), r_.uniform(.4, 1.5), 1))
        me = bpy.data.meshes.new('sea'); s = 900; me.from_pydata([(-s, 6, 0), (s, 6, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); me.update(); link(me, 'sea', water('high', .02 if dusk else .15 if low else 1), (0, 0, -12.05 if low else -3))
        heightfield(f_, -90, 90, 40, 90, 260, 90, rock(tide=False), 'cl')
        for x in (-1.45, 1.75): lathe([(.24, -1), (.16, -.8), (.15, 2)], (x, .9, 0), stone(LIME, None), 32)
        frame((.30, -2.9, .10), (.30, 0, .0), 38)
        for k, a in (('up', 38), ('mid', 0), ('down', -38)): t = math.radians(a); x, z = .62 * math.cos(t), .62 * math.sin(t); rect(k, [(x - .2, 0, z - .16), (x + .2, 0, z + .16)])
        go('lever_' + nm)
    save('lever')

def d_glyphs():
    world(strength=.10, sun=False); thole.INDOORS = True; box((7, .4, 4), (0, .35, -2), stone(PALE, (1.3, .5)), bev=.03)
    window_light((-2.0, -1.7, 1.6), (0, 0, 0), .9, .9, 105); area((1.6, -1.7, -.2), (0, 0, 0), .8, 16, (1, .72, .45))
    box((2.5, .2, 1.05), (0, .06, -.525), stone(LIME, None), bev=.03)
    X = (-.76, 0, .76)
    for x in X: 
        o = lathe([(.33, -.05), (.33, .02), (.315, .045), (.285, .045), (.275, .0), (.0, -.02)], (x, -.03, 0), bronze(.22, .26), 64, (math.pi / 2, 0, 0))
    frame((0, -3.0, .0), (0, 0, -.0), 43)
    for i, x in enumerate(X): rect(f's{i}', [(x - .285, -.06, -.285), (x + .285, -.06, .285)])
    allr = [RECT['s0'][0], RECT['s0'][1], RECT['s2'][2], RECT['s2'][3]]; go('glyph_empty')
    for r in G.R:
        for ps in ('up', 'mid', 'down'):
            sl = G.Slab(2.5, 2.5, 130); sl.glyph(1.25, 1.25, r, ps, .92, .10, True, 1.12); m, h = sl.arrays(); yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]] / m.shape[0] - .5
            with Part() as p:
                for x in X:
                    o = G.carved(sl, .56, (x, -.052, -.28), base=(.56, .52, .44), depth=.02, thick=0, edge=.001, ink=(.012, .02, .026))
                    # round the tile
                    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x ** 2 + (v.co.z - .28) ** 2 > .268 ** 2], context='VERTS'); bm.to_mesh(me); bm.free()
                    lathe([(.258, .0), (.266, .012), (.272, .02), (.272, .06)], (x, -.062, 0), stone((.56, .52, .44), None), 64, (-math.pi / 2, 0, 0))
            go(f'glyph_{r}_{ps}', allr); wipe(p.o)
    RECT['all'] = allr; save('glyph')

def d_drum(n):
    world(strength=.10, sun=False); box((7, .4, 4), (0, .9, -1.2), stone((.46, .40, .32), (1.2, .5))); box((4, 1.6, .12), (0, 0, -.12), stone(LIME, None), bev=.03)
    window_light((-1.6, -1.8, 1.9), (0, 0, .4), .9, .9, 80); area((1.4, -1.7, .6), (0, 0, .4), .7, 20, (1, .66, .36)); lamp((-1.25 if n == 8 else -.95, .3, .5), 9, (1, .6, .28), .05)
    pitch = .17; frame((0, -2.6, .84 if n == 8 else .80), (0, 0, .46 if n == 8 else .40), 40 if n == 8 else 52)
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch; rect(f's{i}', [(x - .083, -.17, .26), (x + .083, -.17, .62)])
    W = n * pitch + .16; rect('crank', [(W / 2 + .1, 0, .1), (W / 2 + .5, 0, .62)]); allr = [RECT['s0'][0], RECT['s0'][1], RECT[f's{n - 1}'][2], RECT['s0'][3]]
    for st in (0, 1, -1):
        with Part() as p: drum(n, (0, 0, 0), 0, st, pitch=pitch, sign=n == 8)
        go(f'drum{n}_{st}', None if st == 0 else allr); wipe(p.o)
    RECT['all'] = allr; save(f'drum{n}')

def d_dial():
    world(strength=.10, sun=False); box((7, .4, 5), (0, .5, -2.5), painted(line=-9)); 
    window_light((-1.8, -2.2, 1.9), (0, 0, 0), 1.0, 1.0, 120); area((1.6, -1.9, -.4), (0, 0, 0), .8, 16, (1, .72, .45))
    b = bronze(.18, .3); r = .86; b2 = bronze(0, .16, (.80, .54, .22))
    lathe([(0, .0), (r, .0), (r * 1.03, -.05), (r * 1.0, -.08), (r * .97, -.05), (r * .72, -.045), (r * .70, -.02), (0, -.02)], (0, .1, 0), b, 96, (-math.pi / 2, 0, 0))
    M0 = Matrix.Translation((0, .04, 0))
    for h in range(-13, 14):
        a = 2 * math.pi * h / 27; R = M0 @ Matrix.Rotation(a, 4, 'Y')
        if h: o = box((.016 if h % 3 else .026, .02, .06 if h % 3 else .085), (0, 0, 0), iron(), bev=.003); o.matrix_basis = R @ Matrix.Translation((0, 0, r * .875))
        if h and h % 3 == 0:
            ds = G.digits(h, 3); k = .030; pit = .072
            t = tube([(-1.65 * pit, 0, 0), (1.65 * pit, 0, 0)], .0042, b2); t.matrix_basis = R @ Matrix.Translation((0, -.005, r * .785))
            for i, d in enumerate(ds):
                cx = (i - 1) * pit
                if d: t = tube([(cx + k * math.cos(q), 0, d * k * math.sin(q)) for q in np.linspace(0, math.pi, 14)], .0055, b2)
                else: t = lathe([(0, 0), (k * .75, 0), (k * .8, .004), (k * .8, -.004)], (cx, .002, 0), lead(), 18, (math.pi / 2, 0, 0))
                t.matrix_basis = R @ Matrix.Translation((0, -.005, r * .785)) @ t.matrix_basis
    # the top hour, hacked off
    sl = G.Slab(2.6, 2.2, 80, 11); sl.hollow(1.3, 1.1, .9); G.carved(sl, .27, (0, .045, r * .72), base=(.52, .33, .16), depth=.012, thick=0, edge=.002, metal=True)
    lathe([(0, 0), (.05, 0), (.05, .02), (0, .025)], (0, .06, 0), b2, 32, (math.pi / 2, 0, 0))
    frame((0, -3.2, 0), (0, 0, 0), 30); RECT['c'] = px((0, -.02, 0)); RECT['r'] = round(px((r, 0, 0))[0] - .5, 4); go('dial_base')
    s = bpy.context.scene; s.render.film_transparent = True
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE'): o.visible_camera = False
    for nm, ln, pos, y in (('hand_up', .60, 'up', -.02), ('hand_down', .47, 'down', .0), ('hand_one', .60, None, -.02)):
        with Part() as p:
            pm = iron() if nm != 'hand_down' else bronze(.6, .35)
            prism([(-.022, -.14), (.022, -.14), (.016, ln - .06), (.045, ln - .06), (0, ln), (-.045, ln - .06), (-.016, ln - .06)], .014, (0, y, 0), pm, bev=.004); lathe([(0, 0), (.045, 0), (.04, .02), (0, .025)], (0, y, 0), pm, 32, (math.pi / 2, 0, 0))
            if pos: sg = 1 if pos == 'up' else -1; zz = ln * .45; tube([(-.07, y - .012, zz), (.07, y - .012, zz)], .006, b2); tube([(.045 * math.cos(q), y - .012, zz + sg * .045 * math.sin(q)) for q in np.linspace(0, math.pi, 16)], .008, b2)
        rect(nm, [(-.1, y, -.18), (.1, y, .64)]); go(nm, RECT[nm]); wipe(p.o)
    save('dial')

def d_tanks():
    for k in range(14):
        if k and os.environ.get('SKIP') and os.path.exists(f'{OUT}/tanks_{k}.exr'): continue
        reset(); thole.INDOORS = True; os.environ.pop('DRY', None); boatstair(str(k), 'device')
        for o in list(bpy.data.objects):
            if o.type == 'CURVE' and any(p.co.y < -1.3 and p.co.y > -1.5 for sp in o.data.splines for p in sp.points): bpy.data.objects.remove(o)   # no rail in the way
        frame((0, -2.9, 2.75), (0, 4.0, -.55), 23)
        F = -5.0
        rect('A', [(-2.5, 4.5, F), (2.5, 4.5, F), (-2.5, 4.5, .0), (2.5, 4.5, .0), (-2.5, .4, F), (2.5, .4, F)]); H = lambda c: c * U + .4
        for nm, x, c in (('B', -3.55, 8), ('C', 3.55, 5)): rect(nm, [(x - .8, 2.7, -.05), (x + .8, 2.7, -.05), (x - .8, 2.7, H(c)), (x + .8, 2.7, H(c))])
        go(f'tanks_{k}')
    save('tanks')

def d_gauge():
    world(strength=.12, sun=False); st = stone(PALE, None, tide=False); box((7, .5, 5), (0, .42, -2), st, bev=.0); window_light((-2.4, -2.2, 1.7), (0, 0, .4), 1.2, 1.2, 150); area((2.2, -2.2, .2), (0, 0, .2), 1.0, 26, (1, .78, .55))
    frame((.05, -3.3, .01), (.05, 0, .01), 36); rule_geo((.92, .06, -.86), .53, thick=.06); K = 2.05; g_ = Matrix.Scale(K, 4)
    for i in range(4): x = -.52 + (i - 1.5) * .14 * K; rect(f's{i}', [(x - .055 * K, -.06, -.25 + .03 * K), (x + .055 * K, -.06, -.25 + .31 * K)])
    allr = [min(RECT[k][0] for k in RECT), min(RECT[k][1] for k in RECT), max(RECT[k][2] for k in RECT), max(RECT[k][3] for k in RECT)]
    box((1.6, .2, 1.05), (-.52, .08, -.42), st, bev=.05); crack(TR((-.52, -.01, -.42)), [(-.72, 1.0), (-.5, .8), (-.62, .5)], 3, 5, .012, .0)
    for q in (0, -1, 1):
        with Part() as p: slider_plate(4, (0, 0, 0), 0, q)
        bpy.context.view_layer.update()
        for o in p.o: o.matrix_basis = Matrix.Translation((-.52, -.04, -.25)) @ g_ @ o.matrix_basis
        go(f'gauge_{q}', None if q == 0 else allr); wipe(p.o)
    RECT['all'] = allr; save('gauge')

DEV = dict(gauge=d_gauge, scale=d_scale, chest=d_chest, lever=d_lever, glyph=d_glyphs, drum5=lambda: d_drum(5), drum8=lambda: d_drum(8), dial=d_dial, tanks=d_tanks)
if __name__ == '__main__':
    for n in sys.argv[1].split(','): reset(); thole.INDOORS = True; DEV[n]()
