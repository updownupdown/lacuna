"""Turns finished renders (EXR, in $OUT) into the pictures and tables the game loads."""
import sys, os, json, glob, hashlib
import numpy as np
from PIL import Image, ImageFilter
import post
F = os.environ.get('OUT', '/tmp/w/fin'); post.OUT = F
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public'); PD, DD = ROOT + '/img/pano/', ROOT + '/img/dev/'
os.makedirs(PD, exist_ok=True); os.makedirs(DD, exist_ok=True)
E = 1.65; Z7 = -5 + 7 * .34 + .12
EYES = dict(landing=(0, -42, 4.52 + E), square=(-3.2, -19.2, 5.26 + E), terrace=(.2, -7.6, 5.26 + E), stairs=(-21.4, -7.9, 5.26 + E), street=(-24.6, 7, -3.6 + E), east=(21.5, -8.6, 5.26 + E), wardendoor=(41.6, 13.6, 16.9 + E), threshold=(-2.6, 53.2, .14 + E))
DAY = dict(exposure=.41, haze=(35, 420, (.95, 1.18, 1.38), .5), glow=.04, sat=1.10, curve=.32)
DUSK = dict(exposure=.95, haze=(20, 260, (.6, .42, .36), .5), glow=.07, sat=1.08, curve=.2)
G = dict(landing=dict(DAY, exposure=.37), landing_mid=DUSK, street=dict(DAY, exposure=1.42, haze=(18, 260, (.62, .74, .78), .4), curve=.15), threshold_mid=dict(DUSK, exposure=1.8))
ROOM = dict(exposure=.85, glow=.06, sat=1.06)
RG = dict(ledge=dict(ROOM, exposure=1.08), undercroft=dict(ROOM, exposure=1.4), undercroft_empty=dict(ROOM, exposure=1.4), gateroom=dict(ROOM, exposure=1.5), gateroom_open=dict(ROOM, exposure=.9), ending=dict(DUSK, exposure=.72, haze=None), foundry=dict(ROOM, exposure=1.15), foundry_taken=dict(ROOM, exposure=1.15), study=dict(ROOM, exposure=.95))
DG = dict(lever=dict(exposure=.42, vig=.2, glow=.03), lever_mid_c=dict(exposure=.95, vig=.2), tanks=dict(exposure=.95, vig=.2))
def newer(src, dst): return not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst) or os.environ.get('FORCE')
def grade_file(n, **g): post.OUT = F; rgb, a, z, ix = post.load(f'{F}/{n}.exr'); return post.grade(rgb, z, **g), a
def pano():
    meta = json.load(open(ROOT + '/src/panos.json')) if os.path.exists(ROOT + '/src/panos.json') else dict(patches={}, v={})
    done = []
    for p in sorted(glob.glob(F + '/*.exr') + [max((q for q in (F + '6/' + n, F + '4/' + n) if os.path.exists(q)), key=lambda q: '6/' in q) for n in sorted({os.path.basename(q) for q in glob.glob(F + '4/*.exr') + glob.glob(F + '6/*.exr')})]):
        n = os.path.basename(p)[:-4]; base = n.rsplit('_', 1)
        if base[-1] not in ('high', 'mid', 'day'): continue
        nm, t = base
        if nm in EYES:
            if os.path.dirname(p) == F: continue   # the first, plainer island
            post.OUT = os.path.dirname(p)
            dst = PD + nm + ('_day' if t == 'high' else '_dusk')
            if newer(p, dst + '.webp'): post.go_pano(n, dst, nm, q=89, **(G.get(n) or G.get(nm) or (DAY if t == 'high' else DUSK))); done.append(dst)
        else:
            pj = p[:-4] + '.json'; dst = PD + nm
            if os.path.exists(pj): continue
            if newer(p, dst + '.webp'): im, _ = grade_file(n, vig=0, **RG.get(nm, ROOM)); Image.fromarray(im).save(dst + '.webp', quality=90, method=6); done.append(dst)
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
            if not full: al = r['all']; o = o.crop([round(al[0] * W), round(al[1] * H), round(al[2] * W), round(al[3] * H)])
            o.save(dst, quality=88, method=6)
    old = json.load(open(ROOT + '/src/rects.json')) if os.path.exists(ROOT + '/src/rects.json') else {}
    old.update(R); old['v'] = hashlib.md5(b''.join(open(f, 'rb').read() for f in sorted(glob.glob(DD + '*.webp')))).hexdigest()[:8]; json.dump(old, open(ROOT + '/src/rects.json', 'w'), separators=(',', ':')); return done
if __name__ == '__main__':
    d = pano() + dev(); print('built', len(d)); print(' '.join(os.path.basename(x) for x in d)); print('total MB', round(sum(os.path.getsize(f) for f in glob.glob(ROOT + '/img/*/*')) / 1e6, 1))
