"""Bakes the cloud pictures. The volume-cloud shader is James's own, read from his Moto repository (path in $MOTO), and is run here on the processor.
usage: clouds.py name seed cover tall high sunx,suny,sunz [width]   (sun: east, north, up)"""
import os, re, sys, math, random, numpy as np, moderngl
from PIL import Image
M = os.environ.get('MOTO', '/home/claude/updownupdown/moto'); s = open(M + '/src/gfx/clouds.js').read(); g = lambda n: re.search(r'const ' + n + r' = /\* glsl \*/ `(.*?)`;', s, re.S).group(1)
def fix(x): return '#version 330\n#define gl_FragColor outc\nout vec4 outc;\n' + re.sub(r'precision highp (float|int);', '', x)
name, seed, cover, tall, high = sys.argv[1], *map(float, sys.argv[2:6]); sx, sy, sz = map(float, sys.argv[6].split(',')); W = int(sys.argv[7]) if len(sys.argv) > 7 else 2048; H = round(W * .1875)
c = moderngl.create_standalone_context(backend='egl'); vb = c.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes()); vs = '#version 330\nin vec2 position; void main(){ gl_Position=vec4(position,0.,1.); }'
def run(fs, size, U, tex):
    p = c.program(vertex_shader=vs, fragment_shader=fix(fs)); va = c.vertex_array(p, [(vb, '2f', 'position')]); t = c.texture(size, 4); fb = c.framebuffer([t]); fb.use()
    for i, (k, x) in enumerate(tex.items()):
        if k in p: x.use(i); p[k].value = i
    for k, v in U.items():
        if k in p: p[k].value = v
    st = 32
    for x in range(0, size[0], st): fb.scissor = (x, 0, st, size[1]); va.render(); c.finish()
    return t
vol = run(g('NOISE'), (1024, 1024), {}, {}); vol.repeat_x = vol.repeat_y = False
n = Image.open(M + '/assets/noise.webp').convert('RGBA'); noi = c.texture(n.size, 4, n.tobytes()); noi.repeat_x = noi.repeat_y = True
r = random.Random(int(seed * 1000)); az = math.atan2(sy, sx); at = lambda a, d, w, h: (math.cos(a) * d, math.sin(a) * d, w, h); sd = r.choice([-1, 1])
tow = [at(az + sd * r.uniform(.62, .92), r.uniform(27, 35), r.uniform(5.5, 7.5), r.uniform(6, 8.5)), at(az + math.pi + r.uniform(-.65, .65), r.uniform(25, 33), r.uniform(7, 9), r.uniform(7.5, 10)), at(az - sd * r.uniform(1.5, 2.1), r.uniform(34, 43), r.uniform(5, 7.5), r.uniform(5.5, 8))]
if os.environ.get("TOW"): tow = [tuple(map(float, q.split(","))) for q in os.environ["TOW"].split(";")]   # east,south,width,height in km
else: tow = [(500., 500., 1., 1.)] * 3
t = run(g('SKY'), (W, H), dict(uSize=(W, H), uS=(sx, sz, sy), uLook=(cover, tall, high, 1.0), uTow=tow, uSeed=seed, uSteps=84.0), dict(uVol=vol, uNoi=noi))
a = np.frombuffer(t.read(), 'u1').reshape(H, W, 4)[::-1]
# colour channels of clear air are filled in so that filtering never drags in black
Image.fromarray(np.ascontiguousarray(a)).save(f'/tmp/w/prev/cl_{name}.png'); print(name, a.reshape(-1, 4).mean(0))
