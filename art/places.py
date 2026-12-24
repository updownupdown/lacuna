"""More ground to stand on: places on Thole that ask nothing of anybody."""
from island import *
import island
from cliffs import _s

def megaliths():
    """the first builders' face round the Mouth: blocks as long as boats, no two proud by the same amount"""
    x, y, z0 = 6, 55.6, -8; rnd = random.Random(19); m1 = laid(LIME, True, 0.0); R = 8.6
    for o in [o for o in bpy.context.scene.objects if o.name.split('.')[0] == 'mouthwall']: o.location.y += .55; bpy.context.view_layer.update()
    z = 0.0; row = 0
    while z < 33.6:
        h = min(rnd.choice((1.25, 1.6, 1.95, 2.3)), 34 - z); u = -15.5 - rnd.uniform(0, 2.2)
        while u < 15.5:
            w = rnd.uniform(2.0, 4.8); a, b = max(u, -15.5), min(u + w, 15.5); u += w
            if b - a < .5: continue
            cz = z0 + z + h / 2 - .12; hole = min(math.hypot(px, pz) for px in np.linspace(a, b, 7) for pz in np.linspace(z0 + z - .12, z0 + z + h - .12, 5) if pz > -.4) if cz > -.6 else 99
            if hole < R + .1 or (cz + h / 2 > 11.3 and cz - h / 2 < 17.6 and b > -9.6 and a < 9.6): 
                if cz + h / 2 > 11.3 and hole > R + .1:
                    for c, d in ((a, min(b, -9.55)), (max(a, 9.55), b)):
                        if d - c > .4: box((d - c - .03, .9, h - .03), (x + (c + d) / 2, y + .36 + rnd.uniform(-.10, .08), z0 + z), m1, (rnd.gauss(0, .006), rnd.gauss(0, .006), rnd.gauss(0, .008)), .10, 'mega')
                elif hole < R + .1 and hole > R - 3.4:   # fill round the arch with short stones
                    n = max(2, int((b - a) / .75))
                    for k in range(n):
                        c, d = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
                        if min(math.hypot(px, pz) for px in (c, d) for pz in (z0 + z - .12, z0 + z + h - .12)) > R - .25: box((d - c - .03, .8, h - .03), (x + (c + d) / 2, y + .40 + rnd.uniform(-.06, .05), z0 + z), m1, bev=.08, name='mega')
                continue
            if rnd.random() < .035 and z > 12: continue
            box((b - a - .035, 1.0, h - .035), (x + (a + b) / 2, y + .32 + rnd.uniform(-.16, .10), z0 + z), m1, (rnd.gauss(0, .007), rnd.gauss(0, .007), rnd.gauss(0, .010)), .12, 'mega')
        z += h; row += 1
    F = Matrix.Translation((x, y - .22, 0)); crack(F, [(-11.6, 24.0), (-11.0, 20.6), (-11.9, 17.2), (-11.1, 13.6), (-11.8, 9.8)], 12, 5, .05, .0); crack(F, [(11.9, 25.0), (11.2, 21.5), (12.2, 18.4), (11.4, 14.9)], 9, 8, .05, .0)
    rnd = random.Random(4); q = [(x + rnd.uniform(-15, 15), y - rnd.uniform(.0, .5), 25.6) for _ in range(240)]; plumes(q[:120], .5, 91); rosettes(q[120:], .25, 92)
    vine(TR((x - 12.6, y - .25, 14.5)), 3.4, 11.0, 2600, 93, None, .12); vine(TR((x + 13.2, y - .25, 17.5)), 2.6, 8.0, 1700, 94, None, .12)

def davits(x, y, z, out, L=2.7, keel=-.62, s=1.0):
    """a boat slung out over the water: two iron cranes, falls, and the boat with one oar pin gone"""
    ir = iron(); sg = 1 if out > 0 else -1
    for dy in (-L / 2, L / 2):
        lathe([(.17, 0), (.17, .10), (.09, .16), (.09, .5)], (x, y + dy, z), ir, 24); tube([(x, y + dy, z), (x, y + dy, z + 1.7)] + [(x + sg * abs(out) * (1 - math.cos(a)) , y + dy, z + 1.7 + .85 * math.sin(a)) for a in np.linspace(.2, math.pi / 2, 9)], .062, ir)
        for k in (-.05, .05): tube([(x + out + k, y + dy, z + 2.5), (x + out + k * .6, y + dy * .8, z + keel + .62)], .013, ropem())
        lathe([(0, -.1), (.07, -.06), (.07, .06), (0, .1)], (x + out, y + dy, z + 2.42), wood(), 16, (0, math.pi / 2, 0)); tube([(x + sg * .07, y + dy, z + 1.5), (x + sg * .14, y + dy, z + .8)], .011, ropem())
    skiff((x + out, y, z + keel), math.pi / 2, s)

def jetty_end():
    Z = 4.58; davits(2.35, -47.7, Z, 1.95); rnd = random.Random(6); st = laid(LIME, True)
    # the mark for boats coming in: three strands, a cap, and the stub of a lamp
    for i in range(3): t = 2.094 * i + .4; strand((-1.75 + .42 * math.cos(t), -48.6 + .42 * math.sin(t), Z), (-1.75 + .22 * math.cos(t), -48.6 + .22 * math.sin(t), Z + 2.6), .11, 1.1, st)
    slab(cam_pts(1.1, 10, soft=.3), .16, st, Matrix.Translation((-1.75, -48.6, Z + 2.6)), .03); lathe([(.05, 0), (.28, .16), (.32, .30), (.28, .28), (0, .10)], (-1.75, -48.6, Z + 2.78), bronze(.7, .4), 28)
    coil((.9, -49.4, Z), .32, 6, 8); lobsterpot((-2.1, -46.9, Z), .5); lobsterpot((-1.6, -46.5, Z), 1.1); crate((-2.1, -45.6, Z), rot=.15); basket((-1.3, -45.9, Z), .24, .3, (.36, .3, .22), 3); net((1.4, -44.6, Z), 1.4, 1.0, .35, .3, 12)
    for i in range(4): tube([(-2.95, -49.4 + i * .3, 3.6), (-2.95, -49.4 + i * .3, -3)], .02, iron()) if i in (0, 2) else None
    for i in range(22): tube([(-2.98, -49.4, 4.2 - i * .33), (-2.98, -48.8, 4.2 - i * .33)], .018, iron())
    bells([(rnd.uniform(-2.5, 2.4), rnd.uniform(-50, -46), Z - .03) for _ in range(9)], .4, 7)

def arch_life():
    Z = QZ + .06; W = lambda x, y, z=Z, r=0: TR((x, y, z), r)
    # niches either side, worn seats, and what people left on their way out
    st = laid(PALE, True)
    for sx in (-1, 1): box((.42, 1.15, .42), (sx * 1.18, -27.4, Z - .04), st, (0, 0, .02 * sx), .06)
    pot((1.15, -27.75, Z + .38), .55); seedling_((-1.15, -27.2, Z + .38)); scratches(W(-1.285, -28.18, Z + .9, math.pi / 2), 61, ('man', 'boat', 'tally'), off=.02, s=.8); scratches(W(1.285, -26.62, Z + .8, -math.pi / 2), 63, ('boat', 'man', 'man'), off=.02, s=.8)
def seedling_(loc, s=.7): pot(loc, s); rnd = random.Random(5); bells([(loc[0] + rnd.uniform(-.05, .05), loc[1] + rnd.uniform(-.05, .05), loc[2] + .36 * s) for _ in range(8)], .45 * s, 3)

def bell_top():
    X, Y, zt = 17.5 + .012 * 9.7, -15.5 + .006 * 9.7, QZ + 9.8
    for a in (.1, 1.2): tube([(X + .75 * math.cos(a) * 2, Y + 2.0 * math.sin(a), zt + .02), (X + .7 * math.cos(a), Y + .8 * math.sin(a), zt + .05)], .02, ropem())
    coil((X + 1.35, Y + .75, zt), .22, 5, 3); pot((X - 1.55, Y - .2, zt), .7); box((.55, .2, .42), (X + .2, Y - 1.72, zt), wood(), (0, 0, .1), .02)
    nest = [(X + 1.0 + .24 * math.cos(q) , Y - 1.35 + .24 * math.sin(q), zt + 3.02) for q in np.linspace(0, 6.28, 40)]; tufts(nest, .16, 8, leaf((.30, .23, .11)), 6)
    rosettes([(X + 2.05 * math.cos(q), Y + 2.05 * math.sin(q), zt + .02) for q in np.linspace(0, 6.28, 26)], .08, 14); plumes([(X + 2.1 * math.cos(q), Y + 2.1 * math.sin(q), zt) for q in (.5, .6, 2.9, 3.0, 4.6, 4.7, 4.8)], .22, 15)

def headland_path():
    # a resting place half way up: a bench, a niche with a jar, a hand rail of rope
    z = 9.0; st = laid(LIME, False); x, y = 37.0, -3.6; g = ground(x, y)
    box((2.2, .5, .46), (x - .1, y, g - .02), st, (0, 0, .95), .06); box((2.3, .16, .8), (x + .24, y - .26, g + .1), st, (0, 0, .95), .05); pot((36.0, -4.7, ground(36.0, -4.7)), .8); bells([(35.6 + .2 * i, -4.6 + .1 * (i % 3), ground(35.6 + .2 * i, -4.6) - .02) for i in range(7)], .5, 4)
    post_rail([(33.0, -3.3, 8.2 - .4), (35.0, -.8, 9.3 - .3), (38.0, 3.2, 11.4 - .3), (40.8, 7.2, 13.6 - .4)])
    rnd = random.Random(31); q = []
    for _ in range(620):
        u, v = 35.4 + rnd.gauss(0, 3.4), -2.0 + rnd.gauss(0, 3.4); w = ground(u, v)
        if w > 6 and abs((v + 2.04) - 1.4 * (u - 35.4)) > 2.3: q.append((u, v, w - .03))
    plumes(q[:150], .4, 71); tufts(q[150:400], .28, 72, leaf((.17, .165, .06)), 6); rosettes(q[400:], .12, 73)

def overlook():
    """behind the house, over the whole basin: three empty chairs and a harp for the wind"""
    x, y = 43.4, 26.6; z = ground(x, y); st = laid(LIME, False)
    for i, (dx, dy, r) in enumerate(((-1.7, .9, 1.9), (-1.9, -.3, 1.6), (-1.5, -1.5, 1.3))):
        g = ground(x + dx, y + dy); M = TR((x + dx, y + dy, g - .03), r); ob = [box((.62, .56, .44), (0, 0, 0), st, bev=.06), box((.62, .14, .95), (0, .24, 0), st, (-.08, 0, 0), .05)]; at(M, ob)
    b = bronze(.55, .35); hx, hy = x + .3, y + 2.7; hz = ground(hx, hy)
    for i in range(3): t = 2.094 * i; strand((hx + .5 * math.cos(t), hy + .5 * math.sin(t), hz - .2), (hx + .12 * math.cos(t), hy + .12 * math.sin(t), hz + 2.7), .06, .9, oldpaint(SEA_, .5))
    tube([(hx + 1.05 * math.cos(a), hy, hz + 3.4 + 1.05 * math.sin(a)) for a in np.linspace(0, 6.283, 40, False)], .05, b, cyclic=True)
    for k in range(-4, 5): L = math.sqrt(1.0 - (k * .2) ** 2); tube([(hx + k * .2, hy, hz + 3.4 - L), (hx + k * .2, hy, hz + 3.4 + L)], .006, b, res=3)
    rnd = random.Random(33); q = []
    for _ in range(700):
        a, d = rnd.random() * 6.283, 1.3 + 7 * rnd.random(); u, v = x + d * math.cos(a), y + d * math.sin(a); w = ground(u, v)
        if w > 9 and math.hypot(u - 47, v - 20) > 4.8 and math.hypot(u - 52, v - 22.2) > 4: q.append((u, v, w - .03))
    plumes(q[:170], .36, 81); tufts(q[170:480], .24, 82, leaf((.18, .17, .065)), 6); rosettes(q[480:600], .12, 83); bells(q[600:], .5, 84)

def sea_floor():
    """what the water covers: the wreck with its oar pins still in it, chains, stepping stones to the great door"""
    rnd = random.Random(41); g = ground; mt = stone(LIME, None, tide=True); wd = wood((.2, .15, .1), tide=True)
    skiff((-13.9, 11.4, g(-13.9, 11.4) + .12), 2.2, 1.0, .62, oars=False); [tube([(-13.4 + .1 * i, 9.6 + .5 * i, g(-13, 10) + .1), (-11.9 + .3 * i, 9.9 + .7 * i, g(-12, 10) + .2)], .035, wd) for i in range(2)]
    for i in range(13): t = i / 12; x, y = -11.0 + 14.5 * t + .5 * math.sin(i), 15.5 + 24 * t; slab([(.55 * rnd.uniform(.8, 1.2) * math.cos(a), .48 * rnd.uniform(.8, 1.2) * math.sin(a)) for a in np.linspace(0, 6.283, 9, False)], .28, laid(LIME, True), TR((x, y, g(x, y) - .06), rnd.random() * 3), .06)
    P = [Vector((-3.5 + i * .30, 21.5 + 2.2 * math.sin(i * .23), g(-3.5 + i * .3, 21.5) + .06)) for i in range(34)]
    for i, p in enumerate(P):   # a chain nobody could lift
        o = tube([(.23 * math.cos(a), .13 * math.sin(a), 0) for a in np.linspace(0, 6.283, 14, False)], .045, bronze(.85, .5) if False else iron(), res=6, cyclic=True); o.matrix_basis = Matrix.Translation(p) @ Matrix.Rotation(.5 * math.cos(i * .23), 4, 'Z') @ Matrix.Rotation(1.3 * (i % 2), 4, 'X')
    q = []; k = []
    for _ in range(1500):
        x, y = rnd.uniform(-19, 26), rnd.uniform(-3, 52)
        if math.hypot(x + 11.5, y - 14.0) < 1.3 or math.hypot(x - 5, y - 41) < 1.3: continue
        (q if rnd.random() < .7 else k).append((x, y, g(x, y) - .02))
    wm = leaf((.055, .065, .018)); tufts(q, .24, 43, wm, 6); rosettes(k[:260], .16, 44, leaf((.10, .05, .03)))
    for x, y, r, n in ((-15.6, 14.8, 1.2, 40), (-7.4, 12.4, 1.5, 46), (10.5, 43.0, 1.8, 60), (-1.5, 46.5, 1.6, 50)): rubble((x, y, g(x, y)), r, n, mt, int(x * 3 + 90), .3)
    for x, y, r in ((-10.2, 11.9, .4), (8.2, 38.6, 1.4)): lobsterpot((x, y, g(x, y)), r, True)
    pot((-12.6, 15.9, g(-12.6, 15.9)), 1.2, (.28, .2, .13), True, (1.2, 0, .4)); lathe([(.0, 0), (.42, .05), (.5, .5), (.44, .55), (.1, .62), (0, .62)], (-9.4, 16.2, g(-9.4, 16.2) - .1), bronze(.95, .6), 40, (.5, .2, 0))
    anchor = [(2.0, 0, 0), (-.2, 0, 0)]; M = TR((2.4, 42.9, g(2.4, 42.9) + .12), .7); ob = [tube(anchor, .07, iron()), tube([(.0 + .9 * math.cos(a) - .75, .9 * math.sin(a), .02) for a in np.linspace(-1.2, 1.2, 12)], .06, iron()), tube([(1.6, -.6, .3), (1.6, .6, -.05)], .05, wd)]; at(M, ob)

def west_shore():
    """a green place above the ribs, where the island kept its dead: boats set on end"""
    rnd = random.Random(51); x0, y0 = -33.4, -17.2
    for i, (dx, dy, s, r) in enumerate(((2.4, -2.6, 1.0, .3), (-2.8, -2.2, .85, -.2), (-3.6, 1.2, .95, .8), (.4, -4.8, 1.05, .1), (3.4, -5.4, .8, -.5), (-5.4, -4.0, .9, .5), (-1.9, 4.2, .75, 1.2))):
        x, y = x0 + dx, y0 + dy; z = ground(x, y); M = TR((x, y, z - .25), r + 1.2) @ Matrix.Rotation(-.08, 4, 'X')
        P = [(.55 * s * math.sin(math.pi * t) ** .75 * sg, 2.1 * s * t) for sg, T in ((1, np.linspace(0, 1, 9)), (-1, np.linspace(1, 0, 9)[1:-1])) for t in T]   # half a hull, stood on its stern
        o = slab(P, .09, oldpaint((SEA_ if i % 2 else (.36, .20, .10)), .6), None, .015); o.matrix_basis = M @ Matrix.Rotation(math.pi / 2, 4, 'X'); at(M, [tube([(0, -.07, .1), (0, -.10, 1.0 * s), (0, -.05, 2.05 * s)], .035, wood())]); rubble((x, y, z), .55, 12, laid(LIME, False), 60 + i, .16)
        bells([(x + rnd.gauss(0, .4), y + rnd.gauss(0, .4), ground(x, y) - .02) for _ in range(6)], .42, 70 + i)
    q = []
    for _ in range(900):
        a, d = rnd.random() * 6.283, 1.2 + 10 * rnd.random(); x, y = x0 + d * math.cos(a), y0 + d * math.sin(a); z = ground(x, y)
        if x < -29.6 and z > 5: q.append((x, y, z - .03))
    plumes(q[:230], .38, 76); tufts(q[230:600], .26, 77, leaf((.17, .17, .06)), 6); rosettes(q[600:760], .13, 78)
    st = laid(LIME, True); [box((1.5, .5, .5), (-29.4 - i * .46, -11.6 - i * .05, QZ - .32 + i * .30), st, (0, 0, math.pi / 2 + rnd.gauss(0, .05)), .07) for i in range(9)]

g_ = lambda x, y: ground(x, y) + .04
MORE = {'jettyend': (.35, -48.4, 4.58), 'arch': (0, -27.3, QZ + .06), 'crane': (-13.2, -11.2, QZ + .06), 'belltop': (17.55, -13.95, QZ + 9.84), 'path': (35.4, -2.04, 9.08), 'overlook': (43.4, 26.6, g_(43.4, 26.6)), 'streetend': (-24.4, 18.6, -3.56), 'seabed': (-11.5, 14.0, g_(-11.5, 14.0)), 'doorfoot': (5.0, 41.0, g_(5.0, 41.0)), 'westshore': (-33.4, -17.2, g_(-33.4, -17.2))}
def more_places(): megaliths(); jetty_end(); arch_life(); bell_top(); headland_path(); overlook(); sea_floor(); west_shore()
