"""EXR -> graded webp (+ water mask). usage: post.py name [haze start end r g b exposure]"""
import sys, os, json
import numpy as np, OpenEXR
from PIL import Image, ImageFilter
OUT = os.environ.get('OUT', '/tmp/w/exr')
def load(p):
    f = OpenEXR.File(p, separate_channels=True); ch = f.channels()
    g = lambda *ks: next(np.array(ch[k].pixels, dtype='f4') for k in ch if any(k.endswith(x) for x in ks))
    names = list(ch)
    comb = [next(k for k in names if 'Combined' in k and k.endswith('.' + c)) for c in 'RGB']
    rgb = np.stack([np.array(ch[k].pixels, 'f4') for k in comb], -1)
    ak = [k for k in names if 'Combined' in k and k.endswith('.A')]; a = np.array(ch[ak[0]].pixels, 'f4') if ak else None
    dk = [k for k in names if 'Depth' in k or k.endswith('.Z')]; z = np.array(ch[dk[0]].pixels, 'f4') if dk else None
    ik = [k for k in names if 'Index' in k or 'IndexOB' in k]; ix = np.array(ch[ik[0]].pixels, 'f4') if ik else None
    global POS; pk = {c: next((k for k in names if 'Position' in k and k.endswith('.' + c)), None) for c in 'XYZ'}
    POS = np.stack([np.array(ch[pk[c]].pixels, 'f4') for c in 'XYZ'], -1) if pk['X'] else None
    return rgb, a, z, ix
def blur(x, r):
    from numpy.fft import rfft2, irfft2
    H, W = x.shape[:2]; fy = np.fft.fftfreq(H)[:, None]; fx = np.fft.rfftfreq(W)[None]
    k = np.exp(-2 * (np.pi * r) ** 2 * (fx ** 2 + fy ** 2)); return np.stack([irfft2(rfft2(x[..., c]) * k, (H, W)) for c in range(x.shape[2])], -1)
def tone(x):
    # filmic curve per channel with a little desaturation in highlights
    l = (x * [.2126, .7152, .0722]).sum(-1, keepdims=True); k = np.clip((l - .8) / 6, 0, .6); x = x * (1 - k) + l * k
    a, b, c, d, e = 2.51, .03, 2.43, .59, .14; y = np.clip(x * (a * x + b) / (x * (c * x + d) + e), 0, 1)
    return np.where(y <= .0031308, 12.92 * y, 1.055 * np.clip(y, 1e-6, 1) ** (1 / 2.4) - .055)
def grade(rgb, z=None, exposure=1.0, haze=None, glow=.05, vig=.28, warm=(1.03, 1.0, .95), shadow=(.012, .018, .028), grain=.006, sat=1.0, curve=0.0):
    x = np.nan_to_num(rgb).clip(0, 60) * exposure
    if haze is not None and z is not None:
        s, e, col, mx = haze; f = 1 - np.exp(-np.clip(z - s, 0, None) / e); f = np.where(z > 2500, 0, f * mx)[..., None]
        x = x * (1 - f) + np.array(col) * f
    if glow: x = x * (1 - glow) + blur(np.minimum(x, 12), x.shape[1] / 90) * glow * .6 + blur(np.minimum(x, 12), x.shape[1] / 26) * glow * .4
    x = x * warm + np.array(shadow)
    l = (x * [.2126, .7152, .0722]).sum(-1, keepdims=True); x = np.clip(l + (x - l) * sat, 0, None)
    H, W = x.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; r = ((xx / W - .5) ** 2 * 1.5 + (yy / H - .5) ** 2) * 2; x = x * (1 - vig * np.clip(r, 0, 1) ** 1.2)[..., None]
    y = tone(x); y = y + (y * y * (3 - 2 * y) - y) * curve; y += np.random.default_rng(3).normal(0, grain, (H, W, 1)); return (y.clip(0, 1) * 255 + .5).astype('uint8')
def go(name, dst, q=80, crop=None, mask=True, **g):
    rgb, a, z, ix = load(os.path.join(OUT, name + '.exr'))
    im = Image.fromarray(grade(rgb, z, **g))
    if crop: W, H = im.size; im = im.crop([int(round(c * s)) for c, s in zip(crop, (W, H, W, H))])
    os.makedirs(os.path.dirname(dst), exist_ok=True); im.save(dst, quality=q, method=6)
    if mask and ix is not None and (np.abs(ix - 7) < .1).mean() > .01:
        m = (np.abs(ix - 7) < .1).astype('f4'); far = np.clip(1 - np.clip(z, 0, 400) / 160, .08, 1)
        Image.fromarray((m * far * 255).astype('uint8')).resize((400, 200), Image.BILINEAR).save(dst.replace('.webp', '.m.webp'), quality=70)
    return im
AUX = os.environ.get('AUX', '/tmp/w/auxn')
def load_aux(nm):
    ch = OpenEXR.File(f'{AUX}/aux_{nm}.exr', separate_channels=True).channels(); g = lambda c: np.array(ch['ViewLayer.Combined.' + c].pixels, 'f4'); d = g('G'); return np.where(d > 0, g('R') - 100, 99), np.where(d > 0, d, 1e4), np.asarray(Image.fromarray((np.clip(g('B'), 0, 1) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.6)))
def go_pano(name, dst, nm, q=82, aux=True, **g):
    """picture plus companion map: R = height, G = 1 / distance"""
    rgb, a, z, ix = load(os.path.join(OUT, name + '.exr')); h, d, pl = load_aux(nm)
    dn = np.where(d > 1200, 0, d); k = dn.copy()
    for a in (-1, 1): k = np.minimum(k, np.minimum(np.roll(dn, a, 0), np.roll(dn, a, 1)))   # no haze where a ridge meets the sky
    dd = np.asarray(Image.fromarray(k.astype('f4')).resize((rgb.shape[1], rgb.shape[0]), Image.BILINEAR)); Image.fromarray(grade(rgb, dd, vig=0, **g)).save(dst + '.webp', quality=q, method=6)
    if aux: Image.fromarray(np.stack([np.clip((h + 8) / 16, 0, 1) * 255, 255 / np.maximum(d, 1), pl], -1).clip(0, 255).round().astype('uint8')).save(dst + '.d.webp', lossless=True, method=6)
if __name__ == '__main__':
    n = sys.argv[1]; kw = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    go(n, sys.argv[3] if len(sys.argv) > 3 else f'/tmp/w/prev/{n}.webp', **kw)
