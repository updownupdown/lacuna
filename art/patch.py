"""patch.py picture : lays a freshly drawn window (patch_<picture>.exr) into the finished picture, with a soft edge"""
import sys, os, numpy as np, OpenEXR
O = os.environ['OUT']; n = sys.argv[1]
a = OpenEXR.File(f'{O}/{n}.exr', separate_channels=True); b = OpenEXR.File(f'{O}/patch_{n}.exr', separate_channels=True); ca, cb = a.channels(), b.channels(); print(list(ca)[:4])
al = next(k for k in cb if k.endswith('A')); pb = cb[al].pixels > 0; H, W = pb.shape; ys, xs = np.nonzero(pb.any(1))[0], np.nonzero(pb.any(0))[0]; y0, y1, x0, x1 = ys[0], ys[-1], xs[0], xs[-1]; f = 14
yy, xx = np.mgrid[0:H, 0:W]; w = np.clip(np.minimum(np.minimum(yy - y0, y1 - yy), np.minimum(xx - x0, x1 - xx)) / f, 0, 1).astype('f4')
for k in ca: assert ca[k].pixels.shape == (H, W), (ca[k].pixels.shape, (H, W)); ca[k].pixels[:] = (ca[k].pixels * (1 - w) + cb[k].pixels * w).astype(ca[k].pixels.dtype)
a.write(f'{O}/{n}.new.exr'); os.replace(f'{O}/{n}.new.exr', f'{O}/{n}.exr'); print('PATCHED', n, (x0, x1, y0, y1))
