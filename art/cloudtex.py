"""Packs a drawn cloud layer for the game: cloudtex.py in.png out.webp
Clear air gets the colour of the nearest cloud. Without that the picture format flattens it in blocks, and the blocks show at every soft edge."""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
a = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype('f4'); rgb, al = a[..., :3], a[..., 3:] / 255
# the drawing's own colour is thin and noisy where there is next to no cloud, so it is trusted only as far as there is cloud
y, w = rgb * al, al.copy(); out, k = y.copy(), w.copy()
for r in (2, 6, 18, 50, 140):
    b = np.stack([gaussian_filter(y[..., c], r, mode=('nearest', 'wrap')) for c in range(3)], -1); m = gaussian_filter(w[..., 0], r, mode=('nearest', 'wrap'))[..., None]
    f = np.clip(1 - k * 4, 0, 1); out += b / np.maximum(m, 1e-5) * f * np.minimum(1, m * 60); k += f * np.minimum(1, m * 60)
rgb = out / np.maximum(k, 1e-5)
im = Image.fromarray(np.concatenate([rgb, al * 255], -1).clip(0, 255).round().astype('u1'))
im.save(sys.argv[2], quality=95, alpha_quality=100, method=6, exact=True, use_sharp_yuv=True)
d = np.asarray(Image.open(sys.argv[2])).astype('f4')[..., 0]; j = np.abs(np.diff(d, axis=1)); c = np.arange(j.shape[1]) % 8
print('jump at block edges', round(float(j[:, c == 7].mean()), 2), 'inside', round(float(j[:, c != 7].mean()), 2))
