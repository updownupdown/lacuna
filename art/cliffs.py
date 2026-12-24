"""Rock with a history: beds of hard and soft stone, joints, fallen blocks and a sea-eaten notch, cut into the steep parts of any land mesh.
carve(obj, eyes, ...) works on every island: it only needs the mesh, the places it will be seen from, and what already stands against it."""
from thole import *
from age import vn, fbm as f3, _h
from scipy.spatial import cKDTree

def _s(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def beds(z, seed=0, n=160, lo=-14.0, thin=.35, thick=1.7):
    """which bed a height lies in, how far up that bed it is, and how hard the bed is"""
    r = np.random.default_rng(seed + 5); t = r.uniform(thin, thick, n) * np.where(r.random(n) < .3, .42, 1); e = lo + np.concatenate([[0], np.cumsum(t)]); h = r.uniform(.25, 1, n); h[t < .42] *= .15
    i = np.clip(np.searchsorted(e, z) - 1, 0, n - 1); return i, (z - e[i]) / t[i], h[i], t[i], h
def recess(P, U, seed=0, sea=(3.6,), dip=(.055, .03)):
    """how far back the rock stands at each point (metres), and a tone for its colour. U runs along the cliff"""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; warp = f3(P * .07 + seed, 3) * 1.5 + f3(P * .5 + 9, 2) * .16; zb = z + dip[0] * x + dip[1] * y + warp
    i, f, h, t, H = beds(zb, seed); hu = H[np.clip(i + 1, 0, len(H) - 1)]; hd = H[np.clip(i - 1, 0, len(H) - 1)]; w = .16 / np.maximum(t, .2)
    k = h + (hu - h) * .5 * _s(1 - w, 1, f) + (hd - h) * .5 * _s(w, 0, f)                 # beds meet in a rounded step
    grp = i // 3; W = 2.6 + 3.8 * _h(grp * 7 + 1, grp * 3 + seed, grp * 0 + 5); u = U + f3(P * .35 + 31, 2) * .9 + _h(grp, grp * 5, grp * 0 + seed) * 9; c = np.floor(u / W); q = u / W - c
    cut = .5 + .34 * (_h(c.astype(np.int64), grp, grp * 0 + 3) - .5); q2 = np.where(q < cut, q / cut, (q - cut) / (1 - cut)); cc = c * 2 + (q >= cut); wd = W * np.where(q < cut, cut, 1 - cut); e = np.minimum(q2, 1 - q2) * wd  # blocks between joints
    r1 = _h(cc.astype(np.int64), grp * 13, grp * 0 + 7); r2 = _h(cc.astype(np.int64) * 3, i.astype(np.int64), grp * 0 + 11)
    d = 1.15 * (1 - k) + .55 * r1 + .28 * r2 * (r2 > .55) + 1.3 * (r1 > .93)
    crack = np.exp(-(e / .11) ** 2) * (.30 + .5 * r2); lean = (q2 - .5) * (r2 - .5) * .35
    chim = _s(.52, .74, f3(np.stack([U * .085, z * .018, U * 0 + seed], 1), 2) * .5 + .5); big = f3(np.stack([U * .045 + 3, z * .02, U * 0 + seed * 1.7], 1), 3) * 1.9
    rough = f3(P * 1.9, 3) * .13 + f3(P * 6.5, 2) * .035
    n = 0
    for s in sea: n = n + np.exp(-((z - s) / .85) ** 2) * (.95 + .5 * f3(P * .3 + 4, 2))    # the notch the sea eats at its highest mark
    R = d + crack + lean + chim * 2.2 + big + rough + n; return R, np.clip(.5 + (h - .55) * .7 + (r2 - .5) * .5, 0, 1), np.clip(crack * 1.6 + _s(.45, .1, k) * .6 + n * .15, 0, 1)
def carve(o, eyes, seed=0, keep=None, centre=(0, 22), sea=(3.6,), fine=.16, steep=.80, low=-5.2, reach=170, skip=None):
    """subdivide the steep faces by how closely they are seen, then push them back"""
    t0 = time.time(); me = o.data; E = cKDTree(np.array(eyes)); bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    C = np.array([f.calc_center_median()[:] for f in bm.faces]); Nz = np.array([f.normal.z for f in bm.faces]); D = E.query(C)[0]; ok = (Nz < steep) & (C[:, 2] > low) & (D < reach)
    if skip is not None: ok &= ~skip(C)
    bm.faces.ensure_lookup_table(); lay = bm.faces.layers.int.new('cl')
    for i in np.nonzero(ok)[0]: bm.faces[i][lay] = 1
    for _ in range(6):
        ed = [e for e in bm.edges if any(f[lay] for f in e.link_faces)]
        if not ed: break
        A = np.array([(*e.verts[0].co, *e.verts[1].co) for e in ed]); L = np.linalg.norm(A[:, :3] - A[:, 3:], axis=1); d = E.query((A[:, :3] + A[:, 3:]) / 2)[0]; pick = L > np.maximum(fine, .0052 * d) * 1.55
        if not pick.any() or len(bm.verts) > 2200000: break
        bmesh.ops.subdivide_edges(bm, edges=[ed[i] for i in np.nonzero(pick)[0]], cuts=1, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.verts.ensure_lookup_table(); mark = np.array([any(f[lay] for f in v.link_faces) and all(f[lay] or f.normal.z > .3 for f in v.link_faces) for v in bm.verts]); bm.to_mesh(me); bm.free(); n = len(me.vertices)
    P = np.empty(n * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); N_ = np.empty(n * 3); me.vertex_normals.foreach_get('vector', N_); N_ = N_.reshape(-1, 3)
    T = cKDTree(P[mark]); Q = P[mark]; idx = T.query_ball_point(Q[::1], 1.6, workers=-1) if mark.sum() < 0 else None
    # a smooth sideways direction, so that the beds stand out level
    h = N_[mark][:, :2]; h /= np.linalg.norm(h, axis=1, keepdims=True) + 1e-6; dd, nn = T.query(Q, 48, distance_upper_bound=3.0, workers=-1); nn = np.where(np.isinf(dd), np.arange(len(Q))[:, None], nn)
    for _ in range(3): h = h[nn].mean(1); h /= np.linalg.norm(h, axis=1, keepdims=True) + 1e-6
    U = np.arctan2(Q[:, 1] - centre[1], Q[:, 0] - centre[0]) * 46; R, tone, cav = recess(Q, U, seed, sea)
    wn = _s(steep + .08, steep - .22, np.clip(N_[mark][:, 2], 0, 1)); g = np.ones(len(Q))
    if keep is not None and len(keep): g = _s(.5, 4.5, cKDTree(keep).query(Q, workers=-1)[0])
    R = np.clip(R - .6, -.25, 5.5) * wn * g; P2 = P.copy(); P2[mark, :2] -= h * R[:, None]; P2[mark, 2] -= .10 * R
    me.vertices.foreach_set('co', P2.ravel()); f = np.zeros(n, np.float32)
    for nm, v in (('bedtone', tone), ('hollow', cav * np.minimum(1, wn * 1.3) * (.35 + .65 * g))): a = me.attributes.new(nm, 'FLOAT', 'POINT'); f[:] = .5 if nm == 'bedtone' else 0; f[mark] = v; a.data.foreach_set('value', f)
    a = me.attributes.new('cliff', 'FLOAT', 'POINT'); f[:] = 0; f[mark] = wn; a.data.foreach_set('value', f)
    for p in ('use_smooth',): me.polygons.foreach_set(p, np.ones(len(me.polygons), bool))
    if hasattr(me, 'set_sharp_from_angle'): me.set_sharp_from_angle(angle=math.radians(38))
    me.update(); print('CLIFFS', int(mark.sum()), 'of', n, 'points', round(time.time() - t0, 1), 's', flush=True)
def standing(skip=('land', 'bed', 'sea')):
    """where everything built stands, so that the rock is left whole behind it"""
    bpy.context.view_layer.update(); L = []
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or o.name.split('.')[0] in skip or o.hide_render: continue
        n = len(o.data.vertices)
        if not n: continue
        v = np.empty(n * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3)[::max(1, n // 600)]; M = np.array(o.matrix_world); L.append(v @ M[:3, :3].T + M[:3, 3])
    return np.concatenate(L) if L else np.zeros((0, 3))
