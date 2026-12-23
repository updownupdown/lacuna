"""Runs the game's own water shader on the processor and saves what the phone would show.
usage: shot.py out.png place(img name) ex,ey,ez yaw pitch tide wind light sunx,suny,sunz [w h]"""
import re, sys, os, math, subprocess, tempfile
import numpy as np, moderngl
from PIL import Image
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/')
src = open(P + 'src/viewer.js').read(); grab = lambda n: re.search(r'const ' + n + r' = `(.*?)`;', src, re.S).group(1).replace('${LAT.toFixed(6)}', '%.6f' % math.radians(65))
def check():
    for n, e in (('VS', 'vert'), ('FS', 'frag')):
        with tempfile.NamedTemporaryFile('w', suffix='.' + e, delete=False) as f: f.write(grab(n))
        r = subprocess.run(['glslangValidator', f.name], capture_output=True, text=True); assert r.returncode == 0, r.stdout
def shot(out, img, eye, yaw, pitch, tide, wind=1.0, light=1.0, sun=(-.72, -.51, .47), size=(1200, 540), t=3.0, vfov=60, img2=None, mix=0.0, hour=0.0, wet=(-9., 0.), dusk=None):
    c = moderngl.create_standalone_context(backend='egl'); d = lambda s: s.replace('#version 300 es', '#version 330').replace('precision highp float;', '')
    pr = c.program(vertex_shader=d(grab('VS')), fragment_shader=d(grab('FS'))); vb = c.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes()); va = c.vertex_array(pr, [(vb, '2f', 'p')])
    def tx(p, i):
        im = Image.open(p).convert('RGB'); x = c.texture(im.size, 3, im.tobytes()); x.repeat_y = False; x.filter = (moderngl.LINEAR, moderngl.LINEAR); x.use(i); return im.size
    has = os.path.exists(P + f'img/pano/{img}.d.webp'); W, H = tx(P + f'img/pano/{img}.webp', 0); tx(P + (f'img/pano/{img}.d.webp' if has else f'img/pano/{img}.webp'), 1)
    j = img2 or img; tx(P + f'img/pano/{j}.webp', 2); tx(P + (f'img/pano/{j}.d.webp' if has else f'img/pano/{j}.webp'), 3)
    dk = light < .7 if dusk is None else dusk
    for i, n in ((4, 'clouds_dusk' if dk else 'clouds_day'), (5, 'clouds_dusk' if dk else 'clouds_day'), (6, 'waves')):
        im = Image.open(P + f'img/tex/{n}.webp').convert('RGBA'); x = c.texture(im.size, 4, im.tobytes()); x.repeat_y = i == 6; x.filter = (moderngl.LINEAR, moderngl.LINEAR); x.use(i)
        if i == 6: x.build_mipmaps(); x.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
    f = (math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)); r = (math.cos(yaw), -math.sin(yaw), 0); u = (-math.sin(yaw) * math.sin(pitch), -math.cos(yaw) * math.sin(pitch), math.cos(pitch)); ty = math.tan(math.radians(vfov) / 2)
    S = dict(cam=(*r, *u, *f), tf=(ty * size[0] / size[1], ty), time=t, mixAB=mix, sharp=float(os.environ.get('SHARP','.17')), pa=0, da=1, pb=2, db=3, ca=4, cb=5, wv=6, ta=(hour, wet[0], wet[1], 0.), tb=(hour, wet[0], wet[1], 0.), expo=1.04 - .2 * max(0, sum(a * b for a, b in zip((math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)), sun))) ** 6, ea=eye, eb=eye, wa=(tide, wind, light, float(has)), wb=(tide, wind, light, float(has)), sunA=sun, sunB=sun, px=(1 / W, 1 / H))
    for k, v in S.items():
        if k in pr: pr[k].value = v
    fb = c.simple_framebuffer(size); fb.use(); va.render(); Image.frombytes('RGB', size, fb.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM).save(out)
if __name__ == '__main__':
    check(); a = sys.argv; n = lambda s: tuple(float(x) for x in s.split(',')); shot(a[1], a[2], n(a[3]), float(a[4]), float(a[5]), float(a[6]), float(a[7]), float(a[8]), n(a[9]))
