"""Turns finished renders (EXR, in $OUT) into the pictures and tables the game loads."""
import sys, os, json, glob, hashlib, time
import numpy as np
from PIL import Image, ImageFilter
import post
F = os.environ.get('OUT', '/tmp/w/fin'); post.OUT = F
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public'); PD, DD = ROOT + '/img/pano/', ROOT + '/img/dev/'
os.makedirs(PD, exist_ok=True); os.makedirs(DD, exist_ok=True)
# haze is added live by the game: baked in, it followed the coarse distance map and left square steps on ropes and edges
E = 1.65; Z7 = -5 + 7 * .34 + .12
DAY = dict(exposure=.41, glow=.04, sat=1.10, curve=.32)
DUSK = dict(exposure=.95, glow=.07, sat=1.08, curve=.2)
ROOM = dict(exposure=.85, glow=.06, sat=1.06)
RG = dict(ledge=dict(ROOM, exposure=1.08), undercroft=dict(ROOM, exposure=1.4), undercroft_empty=dict(ROOM, exposure=1.4), gateroom=dict(ROOM, exposure=1.5), gateroom_open=dict(ROOM, exposure=.9), ending=dict(DUSK, exposure=.72, haze=None), foundry=dict(ROOM, exposure=1.15), foundry_taken=dict(ROOM, exposure=1.15), study=dict(ROOM, exposure=.95))
DG = dict(lever=dict(exposure=.42, vig=.2, glow=.03), lever_mid_c=dict(exposure=.95, vig=.2), tanks=dict(exposure=.95, vig=.2))
LOWG = dict(DAY, exposure=1.62, curve=.15)
G2 = dict(landing=dict(DAY, exposure=.37), landing_mid=DUSK, street=LOWG, streetend=LOWG, threshold_mid=dict(DUSK, exposure=1.8))
import re
SPOTS = {}   # where each picture was drawn from, read out of the game itself
for m in re.finditer(r"(\w+): \{ eye: P\(([-\d., ]+)\)", open(ROOT + '/src/game.js').read()): SPOTS[m[1]] = tuple(float(v) for v in m[2].split(','))
def newer(src, dst): return not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst) or os.environ.get('FORCE')
def grade_file(n, **g): post.OUT = F; rgb, a, z, ix = post.load(f'{F}/{n}.exr'); return post.grade(rgb, z, **g), a
def pano():
    meta = json.load(open(ROOT + '/src/panos.json')) if os.path.exists(ROOT + '/src/panos.json') else dict(patches={}, v={})
    done = []
    for p in sorted(glob.glob(F + '/*.exr')):
        n = os.path.basename(p)[:-4]; base = n.rsplit('_', 1)
        if base[-1] not in ('high', 'mid', 'day'): continue
        nm, t = base
        if nm not in SPOTS:
            pj = p[:-4] + '.json'; dst = PD + nm
            if os.path.exists(pj): continue
            if newer(p, dst + '.webp'): im, _ = grade_file(n, vig=0, **RG.get(nm, ROOM)); Image.fromarray(im).save(dst + '.webp', quality=90, method=6); done.append(dst)
    # places under the open sky, drawn without it
    F2 = F + '11'; post.OUT = F2
    for t, nm, g in (('high', 'sky_day', DAY), ('mid', 'sky_dusk', DUSK)):
        p = f'{F2}/sky_{t}.exr'
        if os.path.exists(p) and newer(p, f'{ROOT}/img/tex/{nm}.webp'): rgb = post.load(p)[0]; Image.fromarray(post.grade(rgb, None, vig=0, grain=0, **dict(g, haze=None, glow=.02))).save(f'{ROOT}/img/tex/{nm}.webp', lossless=True, method=6); done.append(nm)
    for p in sorted(q for q in glob.glob(F2 + '/*.exr') if 'patch_' not in q):
        nm, t = os.path.basename(p)[:-4].rsplit('_', 1)
        if nm in ('sky', 'aux') or t not in ('high', 'mid') or time.time() - os.path.getmtime(p) < 4: continue
        dst = PD + nm + ('_day' if t == 'high' else '_dusk')
        if newer(p, dst + ".webp") or os.environ.get("MAPS"): x, y, z = SPOTS[nm]; post.OUT = F2; post.go_open(f'{nm}_{t}', dst, None, (x, y, z + E), **(G2.get(f'{nm}_{t}') or G2.get(nm) or (DAY if t == 'high' else DUSK))); done.append(dst)
    post.OUT = F
    # patches: feathered over the base picture, so no seam shows
    for pj in sorted(glob.glob(F + '/*.json')):
        n = os.path.basename(pj)[:-5]
        if n.endswith('.rects'): continue
        nm = n.rsplit('_', 1)[0]; root = nm.rsplit('_', 1)[0]; bp = next((f'{F}/{root}_{t}.exr' for t in ('day', 'mid') if os.path.exists(f'{F}/{root}_{t}.exr')), None); dst = PD + nm + '.webp'
        if not bp or not os.path.exists(pj[:-5] + '.exr'): continue
        if not newer(pj[:-5] + '.exr', dst) and nm in meta['patches']: continue
        u0, v0, u1, v1 = json.load(open(pj)); g = RG.get(root, ROOM); A = Image.fromarray(grade_file(os.path.basename(bp)[:-4], vig=0, **g)[0]); W, H = A.size
        rgb, a, z, ix = post.load(pj[:-5] + '.exr')
        x0, y0, x1, y1 = (int(np.ceil(u0 * W)) + 2, int(np.ceil(v0 * H)) + 2, int(u1 * W) - 2, int(v1 * H) - 2)
        B = Image.fromarray(post.grade(rgb, z, vig=0, **g))
        if B.size != A.size: B = B.resize(A.size)
        m = Image.new('L', A.size, 0); f = max(4, W // 340); m.paste(255, (x0 + f, y0 + f, x1 - f, y1 - f)); m = m.filter(ImageFilter.GaussianBlur(f * .45)); C = Image.composite(B, A, m).crop((x0, y0, x1, y1)); C.save(dst, quality=90, method=6); meta['patches'][nm] = [x0 / W, y0 / H]; done.append(dst)
    meta['v'] = {os.path.basename(f): hashlib.md5(open(f, 'rb').read()).hexdigest()[:6] for f in sorted(glob.glob(PD + '*.webp'))}
    json.dump(meta, open(ROOT + '/src/panos.json', 'w'), separators=(',', ':')); return done
def dev():
    R = {}; done = []
    for rj in sorted(glob.glob(F + '/*.rects.json')):
        d = os.path.basename(rj)[:-11]; r = R[d] = json.load(open(rj)); files = [p for p in glob.glob(F + '/*.exr') if os.path.basename(p).split('_')[0] == d or (d == 'scale' and '/item_' in p) or (d == 'dial' and '/hand_' in p)]
        for p in files:
            n = os.path.basename(p)[:-4]; dst = DD + n + '.webp'
            if not newer(p, dst): continue
            g = dict(dict(exposure=.72, glow=.03, vig=.22, sat=1.05), **(DG.get(n) or DG.get(d) or {})); im, a = grade_file(n, **g); H, W = im.shape[:2]; done.append(dst)
            if '/item_' in p or '/hand_' in p:
                rc = r['it_' + n[5:]] if n.startswith('item_') else r[n]; al = (np.clip(a, 0, 1) * 255).astype('uint8'); o = Image.fromarray(np.dstack([im, al])).crop([round(rc[0] * W), round(rc[1] * H), round(rc[2] * W), round(rc[3] * H)]); o.save(dst, quality=86, method=6, exact=False); continue
            o = Image.fromarray(im); full = (d == 'chest' and n in ('chest_0', 'chest_open')) or d in ('scale', 'lever', 'tanks', 'dial') or n.endswith('_0') or n.endswith('_empty')
            if not full: al = r['all']; o = o.crop([round(al[0] * W), round(al[1] * H), round(al[2] * W), round(al[3] * H)]); q = np.array(o); q[:, :2] = q[:, 2:3]; q[:, -2:] = q[:, -3:-2]; q[:2] = q[2:3]; q[-2:] = q[-3:-2]; o = Image.fromarray(q)   # the drawn window can end a hair inside the cut
            o.save(dst, quality=88, method=6)
    old = json.load(open(ROOT + '/src/rects.json')) if os.path.exists(ROOT + '/src/rects.json') else {}
    old.update(R); old['v'] = hashlib.md5(b''.join(open(f, 'rb').read() for f in sorted(glob.glob(DD + '*.webp')))).hexdigest()[:8]; json.dump(old, open(ROOT + '/src/rects.json', 'w'), separators=(',', ':')); return done
if __name__ == '__main__':
    d = pano() + dev(); print('built', len(d)); print(' '.join(os.path.basename(x) for x in d)); print('total MB', round(sum(os.path.getsize(f) for f in glob.glob(ROOT + '/img/*/*')) / 1e6, 1))
