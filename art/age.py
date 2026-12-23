"""Time. Every stone, plank and fitting near the viewer is worn: corners rounded, faces pitted and combed by salt, edges broken."""
from thole import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
# how much each stuff gives way: (rounding, wander, pits, grooves), in metres where it is a depth
SOFT = dict(laid=(1.0, .020, .020, .012), stone=(.8, .016, .014, .010), paving=(1.0, .012, .013, .003), wood=(.45, .007, .004, 0), oldpaint=(.35, .006, .002, 0), bronze=(.2, .003, .0015, 0), iron=(.5, .005, .004, 0), plaster=(.5, .010, .006, 0), pot=(.2, .004, .002, 0))
def _h(i, j, k): n = (i * 374761393 + j * 668265263 + k * 1440662683) & 0x7fffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.0
def vn(P):
    """smooth value noise, -1..1"""
    i = np.floor(P).astype(np.int64); f = P - i; u = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2]) * _h(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c)
    return r * 2 - 1
def fbm(P, o=3): return sum(vn(P * 2.03 ** k + 17.3 * k) * .5 ** k for k in range(o)) / 1.6
def kind(o):
    m = o.data.materials[0] if len(o.data.materials) else None; return (m.name.split('.')[0] if m else '')
SKIPN = ('core', 'soil', 'cutter', 'glyph', 'carved', 'slabtext', 'ground', 'terrain')
def age(o, eye, dg, fine=1.0, rmax=24, inside=False):
    s = SOFT[kind(o)]; ev = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=False, depsgraph=dg); M = o.matrix_world.copy(); me.transform(M); E3 = Vector(eye)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004)
    for _ in range(6):
        sel = []
        for e in bm.edges:
            a, b = e.verts[0].co, e.verts[1].co; L = (a - b).length
            if L < .07 * fine: continue
            m = (a + b) * .5; D = max(.2, (m - E3).length - L * .5)
            if D > rmax or L < (.030 + .0125 * D) * fine * 1.9: continue
            if not any(f.normal.dot(E3 - f.calc_center_median()) > -.15 for f in e.link_faces): continue
            sel.append(e)
        if not sel or len(bm.verts) > 900000: break
        bmesh.ops.subdivide_edges(bm, edges=sel, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free(); n = len(me.vertices)
    P = np.empty(n * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); a, b = E[:, 0], E[:, 1]
    lab = connected_components(coo_matrix((np.ones(len(E)), (a, b)), (n, n)), False)[1]; cnt = np.bincount(lab); r1 = _h(lab.astype(np.int64) * 7 + len(o.name), lab.astype(np.int64) * 3, np.int64(n % 97) + 0 * lab); r2 = _h(lab.astype(np.int64) * 5 + 3, lab.astype(np.int64) * 11, np.int64(n % 89) + 0 * lab)
    d = np.linalg.norm(P - np.array(eye), axis=1); near = np.clip((rmax + 2 - d) / 6, 0, 1); deg = np.bincount(a, minlength=n) + np.bincount(b, minlength=n) + 1e-9; Ln = np.linalg.norm(P[a] - P[b], axis=1); hl = (np.bincount(a, Ln, n) + np.bincount(b, Ln, n)) / deg
    tz = np.clip((4.6 - P[:, 2]) * .8, 0, 1) * (0 if inside else 1); lam = np.clip(.055 / np.maximum(hl, .01), .06, .62) * s[0] * (.45 + .9 * r1 + .5 * tz) * near; lam = np.minimum(lam, .7)[:, None]; P0 = P.copy()
    for _ in range(4): S = np.stack([np.bincount(a, P[b, k], n) + np.bincount(b, P[a, k], n) for k in range(3)], 1) / deg[:, None]; P = P + (S - P) * lam
    me.vertices.foreach_set('co', P.ravel()); me.update(); Nn = np.empty(n * 3); me.vertex_normals.foreach_get('vector', Nn); Nn = Nn.reshape(-1, 3); conv = np.einsum('ij,ij->i', P0 - P, Nn)
    off = r2[:, None] * np.array([31., 17., 53.]); Q = P + off; w = fbm(Q * 2.6, 3) + .5 * fbm(P * 7.5, 2); pit = np.clip(fbm(Q * 9.5, 2) - .16, 0, .5) * 2 * np.clip(fbm(P * .9 + 7, 2) * 2.2 + .55 + .6 * (r1 - .5) + .5 * tz, 0, 1.3); gro = np.clip(vn(Q * np.array([1.6, 1.6, 15.])) , 0, 1) * np.clip(r2 * 2 - .7, 0, 1)
    chip = np.clip(conv / .02, 0, 1) * np.clip(fbm(P * 5.2 + 3, 2) - .10, 0, 1) * .055 * s[0]
    dis = (w * s[1] * (.7 + .8 * r2) - pit * s[2] - gro * s[3] - chip) * near * np.clip(1.4 - hl * 1.2, .3, 1); P = P + Nn * dis[:, None]; me.vertices.foreach_set('co', P.ravel())
    at_ = me.attributes.new('wear', 'FLOAT', 'POINT'); at_.data.foreach_set('value', (np.clip(conv / .018, -1, 1) * near).astype(np.float32)); at2 = me.attributes.new('pit', 'FLOAT', 'POINT'); at2.data.foreach_set('value', (np.clip(pit + gro * .5 + chip * 9, 0, 1) * near).astype(np.float32))
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update(); return me, n
def age_all(eye, rmax=24, fine=1.0, inside=False):
    """wears everything within reach of the eye. Returns a function that puts it all back, for the next spot"""
    t = time.time(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); undo = []; tot = 0; E = Vector(eye); todo = []
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH' or o.hide_render or o.pass_index == 9 or kind(o) not in SOFT or any(o.name.startswith(k) for k in SKIPN) or o.get('keep'): continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo = [min(p[i] for p in bb) for i in range(3)]; hi = [max(p[i] for p in bb) for i in range(3)]
        if math.sqrt(sum(max(lo[i] - E[i], 0, E[i] - hi[i]) ** 2 for i in range(3))) > rmax or max(hi[i] - lo[i] for i in range(3)) < .05: continue
        todo.append(o)
    for o in todo: me, n = age(o, eye, dg, fine, rmax, inside); undo.append((o, me)); tot += n
    c = []
    for o, me in undo: x = bpy.data.objects.new(o.name + '_aged', me); bpy.context.collection.objects.link(x); x.pass_index = o.pass_index; x.visible_camera = o.visible_camera; x.visible_shadow = o.visible_shadow; o.hide_render = True; c.append(x)
    print('AGED', len(todo), 'things', tot, 'points', round(time.time() - t, 1), 's', flush=True)
    def back():
        for o, _ in undo: o.hide_render = False
        for x in c: me = x.data; bpy.data.objects.remove(x); bpy.data.meshes.remove(me)
    return back
