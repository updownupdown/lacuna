"""Compiles and links every shader of the game with an OpenGL ES 3 driver (what phones speak), and runs the small distance passes in half floats."""
import ctypes as C, re, os, sys
E = C.CDLL('libEGL.so.1'); G = C.CDLL('libGLESv2.so.2'); vp = C.c_void_p
for f in ('eglGetDisplay', 'eglCreateContext', 'eglGetPlatformDisplay', 'eglGetProcAddress'): getattr(E, f).restype = vp
E.eglGetPlatformDisplay.argtypes = [C.c_int, vp, vp]; d = vp(E.eglGetPlatformDisplay(0x31DD, None, None)); assert E.eglInitialize(d, None, None); E.eglBindAPI(0x30A0)
cfg, n = vp(), C.c_int(); E.eglChooseConfig(d, (C.c_int * 3)(0x3040, 0x40, 0x3038), C.byref(cfg), 1, C.byref(n)); E.eglCreateContext.argtypes = [vp, vp, vp, vp]
x = vp(E.eglCreateContext(d, cfg, None, (C.c_int * 3)(0x3098, 3, 0x3038))); E.eglMakeCurrent.argtypes = [vp] * 4; assert E.eglMakeCurrent(d, None, None, x)
G.glGetString.restype = C.c_char_p; print(G.glGetString(0x1F02).decode())
js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/src/viewer.js')).read(); src = lambda n: re.search(r'const ' + n + r' = `(.*?)`;', js, re.S)[1].replace('${LAT.toFixed(6)}', '1.134464')
def sh(kind, name):
    s = G.glCreateShader(kind); b = src(name).encode(); G.glShaderSource(s, 1, C.byref(C.c_char_p(b)), None); G.glCompileShader(s); ok = C.c_int(); G.glGetShaderiv(s, 0x8B81, C.byref(ok)); log = C.create_string_buffer(4000); G.glGetShaderInfoLog(s, 4000, None, log)
    assert ok.value, name + ': ' + log.value.decode(); return s
def prog(v, f):
    p = G.glCreateProgram(); G.glAttachShader(p, sh(0x8B31, v)); G.glAttachShader(p, sh(0x8B30, f)); G.glBindAttribLocation(p, 0, b'p'); G.glLinkProgram(p); ok = C.c_int(); G.glGetProgramiv(p, 0x8B82, C.byref(ok)); log = C.create_string_buffer(4000); G.glGetProgramInfoLog(p, 4000, None, log)
    assert ok.value, f + ': ' + log.value.decode(); print(v, f, 'links'); return p
prog('VS', 'FS'); prog('PV', 'PF'); bp = prog('VS', 'BF')
import numpy as np
from PIL import Image
a = np.ascontiguousarray(np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/img/pano/terrace_day.d.webp')).convert('RGBA'))); h, w = a.shape[:2]
def tex(iw, ih, fmt, ty, data, filt):
    t = C.c_uint(); G.glGenTextures(1, C.byref(t)); G.glBindTexture(0x0DE1, t); G.glTexImage2D(0x0DE1, 0, fmt, iw, ih, 0, 0x1908, ty, data)
    for k, v in ((0x2801, filt), (0x2800, filt), (0x2803, 0x812F)): G.glTexParameteri(0x0DE1, k, v)
    return t
buf = C.c_uint(); G.glGenBuffers(1, C.byref(buf)); G.glBindBuffer(0x8892, buf); q = np.array([-1, -1, 3, -1, -1, 3], 'f4'); G.glBufferData(0x8892, C.c_long(q.nbytes), q.ctypes.data_as(vp), 0x88E4); G.glEnableVertexAttribArray(0); G.glVertexAttribPointer(0, 2, 0x1406, 0, 0, None)
fr = tex(w, h, 0x1908, 0x1401, a.ctypes.data_as(vp), 0x2601); fb = C.c_uint(); G.glGenFramebuffers(1, C.byref(fb)); G.glBindFramebuffer(0x8D40, fb); G.glUseProgram(bp); G.glViewport(0, 0, w // 8, h // 8)
for k in range(3):
    t = tex(w // 8, h // 8, 0x881A, 0x140B, None, 0x2601); G.glFramebufferTexture2D(0x8D40, 0x8CE0, 0x0DE1, t, 0); assert G.glCheckFramebufferStatus(0x8D40) == 0x8CD5, 'half float target'
    G.glBindTexture(0x0DE1, fr); G.glUniform1i(G.glGetUniformLocation(bp, b'step_'), k); G.glDrawArrays(4, 0, 3); fr = t
o = np.zeros((h // 8, w // 8, 4), 'f4'); G.glReadPixels(0, 0, w // 8, h // 8, 0x1908, 0x1406, o.ctypes.data_as(vp)); assert G.glGetError() == 0
print('distance map', o.shape, 'covered', round(float(o[..., 1].mean()), 2), 'range', o[..., 0].min(), o[..., 0].max()); assert .3 < o[..., 1].mean() < 1
