"""Both islands and everything between them. Build once, keep the file, then draw any spot in any light.
scene.py build | draw high|mid spot,spot | aux spot,spot | sky"""
import sys, os
from strake import *
from strake import _e
from cliffs import carve, standing
NODES.update(MORE); NODES.update(STRAKE); BL = os.environ.get('BLEND', '/tmp/w/isles.blend'); DARKS = (((-6.05, 54.6, 2.2), 55), ((-13.2, -14.9, QZ + 2.6), 90), ((14.4, -14.2, QZ + 2.6), 70), ((24.9, -8.9, QZ + 2.8), 80), ((42.2, 17.6, 19.0), 60), ((2.0, -25.6, QZ + 3), 60))
eyes = lambda *n: [(x, y, z + EYE) for k, (x, y, z) in NODES.items() if (k in STRAKE) in n]
LOW = ('street', 'streetend', 'seabed', 'doorfoot')
def make():
    T = time.time(); say = lambda *a: print('MADE', *a, round(time.time() - T), 's', flush=True); reset(); d = float(os.environ.get('DETAIL', 1.6)); build('high', d); say('Thole'); more_places(); say('places'); strake(int(420 * d)); say('Strake')
    keep = standing(SWET); t = keep[:, 1] > -200; c = float(os.environ.get('CLIFF', .16)); carve(bpy.data.objects['land'], eyes(False) + [_e(17, 0, 25)], 2, keep[t], fine=c); carve(bpy.data.objects['land2'], eyes(True) + [NODES['jettyend']], 7, keep[~t], centre=(SX, SY), fine=c, low=-6); say('cliffs')
    bpy.ops.wm.save_as_mainfile(filepath=BL, compress=False); say('kept')
def fix():
    """small things put right after the scene was kept"""
    c = Vector((SX - 10.6, SY + 11.0, 0)); T = Matrix.Translation(c) @ Matrix.Rotation(-1.68, 4, 'Z') @ Matrix.Translation(-c); n = 0; bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        p = o.matrix_world.translation
        if o.type == 'MESH' and math.hypot(p.x - c.x, p.y - c.y) < .35 and 4 < p.z < 6.5 and o.name.split('.')[0] in ('carved', 'box'): o.matrix_world = T @ o.matrix_world; n += 1
        if o.type == 'MESH' and abs(p.x - (SX + 24.5 - 2.35)) < .05 and abs(p.y - (SY + .5 - .2)) < .05 and p.z > 36: o.location = (SX + 22.3, SY - 1.55, p.z); n += 1
    sheet = lambda x, y, z, r: (box((.30, .22, .005), (x, y, z), paper(), (0, .02, r), 0, 'sheet'), pebble_((x + .07, y + .04, z + .03), .045, laid(LIME, False), random.Random(3)))
    sheet(SX - 9.6, SY - 1.6, ground2(-9.6, -1.6) + .425, .5); sheet(SX + 3.4, SY - 3.5, 10.99, .6); sheet(SX + 22.3, SY - 1.5, 23.6 + 13.55 + .425, 1.4); print('FIXED', n, flush=True)
def load():
    bpy.ops.wm.open_mainfile(filepath=BL.replace('.blend', '_l.blend')); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SPP', 24)); late(); return s
HEAVY = ('carved', 'coins', 'land', 'land2', 'archrock')
def lite():
    """light copies of the heavy shapes, for when they stand far off"""
    bpy.ops.wm.open_mainfile(filepath=BL); fix(); done = {}; side = bpy.data.scenes.new('side')
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH' or len(o.data.polygons) < 9000 or o.name.split('.')[0] not in HEAVY: continue
        k = o.data.name
        if k not in done:
            t = bpy.data.objects.new('few', o.data); side.collection.objects.link(t); m = t.modifiers.new('few', 'DECIMATE'); m.ratio = .08 if 'land' in k else .05; vl = side.view_layers[0]; vl.update(); dg = vl.depsgraph; lo = bpy.data.meshes.new_from_object(t.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); bpy.data.objects.remove(t); lo.name = 'few_' + k; lo.use_fake_user = True; done[k] = lo.name; print('LITE', k, len(o.data.polygons), len(lo.polygons), flush=True)
        o['few'] = done[k]; o['full'] = k; o.data.use_fake_user = True
    bpy.data.scenes.remove(side); bpy.ops.wm.save_as_mainfile(filepath=BL.replace('.blend', '_l.blend'), compress=False)
def near(eye):
    """what this spot can see at all: the rest is lightened or left out"""
    e = Vector(eye); hid = few = 0; px = PANO_W / math.tau
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or (o.hide_render and 'left' not in o): continue   # the shapes that cut the doorways stay hidden
        far = (o.matrix_world.translation - e).length; r = o.dimensions.length / 2
        if 'few' in o:
            c = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8); d = (c - e).length - r; other = ('land2' in o.name) != (e.y < -200) if 'land' in o.name else d > 16; o.data = bpy.data.meshes[o['few'] if other else o['full']]; few += other; continue
        o.hide_render = h = far > 40 and 2 * r / far * px < 1.6; hid += h; o['left'] = 1
    print('NEAR', hid, 'left out', few, 'lightened', flush=True)
def late():
    """more small things put right, without building it all again"""
    n = 0
    for o in bpy.context.scene.objects:
        t = o.matrix_basis.translation
        if o.type in ('MESH', 'CURVE') and abs(abs(t.x) - 1.33) < .02 and abs(t.y + 27.4) < .02 and 5.9 < t.z < 6.3: g = 1 if t.x > 0 else -1; o.matrix_basis = Matrix.Translation((-.045 * g, .78 * g, 0)) @ o.matrix_basis; n += 1   # scratches back on to the stone of the quay gate
    # a footing under the Warden's house, where the headland falls away from it
    rnd = random.Random(8); m = laid(LIME, False); top = 16.98
    for k in range(3):
        for i in range(23): q = (i + .5 * (k % 2)) / 23 * math.tau; r = 4.12 + .10 * k; box((1.10 + rnd.uniform(0, .10), .95, .86), (47 + r * math.cos(q), 20 + r * math.sin(q), top - .84 * (k + 1) + rnd.gauss(0, .015)), m, (rnd.gauss(0, .02), rnd.gauss(0, .02), q + math.pi / 2), .07, 'st')
    M = Matrix.Translation((52, 22.2, 0)) @ Matrix.Rotation(.35, 4, 'Z')
    for k in range(5):
        for (ax, ay), (bx, by), t in (((-3.2, -2.4), (3.2, -2.4), 0), ((3.2, -2.4), (3.2, 2.4), math.pi / 2), ((3.2, 2.4), (-3.2, 2.4), 0), ((-3.2, 2.4), (-3.2, -2.4), math.pi / 2)):
            L = math.hypot(bx - ax, by - ay); c = max(3, round(L / 1.25)); u = -.15 if k % 2 else 0
            for i in range(c): f = (i + .5) / c; v = M @ Vector((ax + (bx - ax) * f, ay + (by - ay) * f, 0)); box((L / c - .03 + rnd.uniform(-.05, .02), .8 + .05 * k, .80), (v.x, v.y, 16.86 - .78 * (k + 1)), m, (rnd.gauss(0, .02), rnd.gauss(0, .02), .35 + t), .07, 'st')
    print('LATE', n, flush=True)
def readable(n, eye):
    """no leaf hangs in front of a carving that can be read from here"""
    import re, bmesh, numpy as np
    g = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/src/game.js')).read(); i = g.index('  ' + n + ': { eye'); g = g[i:g.index("yaw:", i) + 4000]; g = g[:g.index('] },') + 3]
    e = np.array(eye); gone = 0
    for m in re.finditer(r"kind: 'rub', key: '(\w+)', at: \[([^\]]+)\], r: ([\d.]+)", g):
        c = np.array([float(v) for v in m[2].split(',')]) - e; d = np.linalg.norm(c); c /= d; cs = math.cos(math.atan(float(m[3]) * 1.0 / d))
        for o in bpy.context.scene.objects:
            if o.type != 'MESH' or o.name.split('.')[0] not in ('vine', 'vdead', 'dry', 'tuft', 'plume'): continue
            me = o.data; k = len(me.polygons); p = np.empty(k * 3, 'f4'); me.polygons.foreach_get('center', p); M = np.array(o.matrix_world); p = p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3] - e; l = np.linalg.norm(p, axis=1); bad = np.nonzero((p @ c > cs * l) & (l < d + .5))[0]
            if len(bad):
                bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[int(q)] for q in bad], context='FACES'); bm.to_mesh(me); bm.free(); gone += len(bad)
    print('READABLE', n, gone, 'leaves cut', flush=True)
if __name__ == '__main__':
    m = sys.argv[1]; names = sys.argv[-1].split(',')
    if m == 'build': make(); lite(); sys.exit()
    if m == 'lite': lite(); sys.exit()
    s = load() if m != 'sky' else reset()
    if m == 'sky':
        for t in ('high', 'mid'): world(**SKY[t]); pano((0, 0, 8)); render('sky_' + t)
        sys.exit()
    else:
        world(**SKY[sys.argv[2]]); s.render.film_transparent = True
        if sys.argv[2] == 'mid': [lantern(l, pw) for l, pw in DARKS]
    from age import age_all
    vl = s.view_layers[0]; C = s.cycles; img = s.render.image_settings
    def aux(n):
        """height, distance and leaves at half size, straight after the picture and from the very same shapes"""
        if AUX.get('m') is None:
            from aux import aux_mat
            AUX['m'] = aux_mat(); w = bpy.data.worlds.new('k'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; AUX['w'] = w
        keep = (s.world, C.use_denoising, C.use_adaptive_sampling, C.pixel_filter_type, C.filter_width, C.max_bounces, C.samples, s.render.film_transparent, s.render.resolution_x, s.render.resolution_y)
        vl.material_override = AUX['m']; s.world = AUX['w']; C.use_denoising = C.use_adaptive_sampling = False; C.pixel_filter_type = 'BOX'; C.filter_width = .01; C.max_bounces = 0; C.samples = 1; s.render.film_transparent = False
        s.render.resolution_x //= 2; s.render.resolution_y //= 2; img.color_depth = '32'; render('aux_' + n); img.color_depth = '16'; vl.material_override = None
        s.world, C.use_denoising, C.use_adaptive_sampling, C.pixel_filter_type, C.filter_width, C.max_bounces, C.samples, s.render.film_transparent, s.render.resolution_x, s.render.resolution_y = keep
    AUX = {}; s.render.use_persistent_data = False
    for n in names:
        fn = f'{n}_{sys.argv[2]}'; want = not (os.environ.get('SKIP') and os.path.exists(f'{OUT}/{fn}.exr')); wa = not os.path.exists(f'{OUT}/aux_{n}.exr')
        if not (want or wa): continue
        x, y, z = NODES[n]; pano((x, y, z + EYE)); near((x, y, z + EYE)); readable(n, (x, y, z + EYE)); back = age_all((x, y, z + EYE), 26, float(os.environ.get('FINE', 1.0)))
        if wa: aux(n)
        if want: render(fn)
        sys.stdout.flush()
        if n == names[-1]: os._exit(0)   # putting it all back takes longer than starting again
        back()
