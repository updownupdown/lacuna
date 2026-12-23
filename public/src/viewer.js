// Look-around view: a rendered panorama with live water poured into it.
// Each panorama has a companion map: R = height of the surface seen (z + 8) / 16, G = 1 / distance.
const LAT = 65 * Math.PI / 180;
const VS = `#version 300 es
in vec2 p; out vec2 q; void main(){ q=p; gl_Position=vec4(p,0.,1.); }`;
const FS = `#version 300 es
precision highp float;
in vec2 q; out vec4 o;
uniform mat3 cam; uniform vec2 tf; uniform float time, mixAB, sharp;
uniform sampler2D pa, da, pb, db;
uniform vec3 ea, eb; uniform vec4 wa, wb;      // eye; water: level, wind, light, on
uniform vec3 sunA, sunB; uniform vec2 px;
const float PI=3.14159265, LAT=${LAT.toFixed(6)};
vec2 uvOf(vec3 d){ return vec2(.5+atan(d.x,d.y)/(2.*PI), clamp(.5-asin(clamp(d.z,-1.,1.))/(2.*LAT),.001,.999)); }
vec3 lin(vec3 c){ return pow(max(c,0.),vec3(2.2)); }
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
vec3 noised(vec2 x){ vec2 i=floor(x),f=fract(x),u=f*f*f*(f*(f*6.-15.)+10.),du=30.*f*f*(f*(f-2.)+1.);
  float a=hash(i),b=hash(i+vec2(1,0)),c=hash(i+vec2(0,1)),d=hash(i+vec2(1,1));
  return vec3(a+(b-a)*u.x+(c-a)*u.y+(a-b-c+d)*u.x*u.y, du*(vec2(b-a,c-a)+(a-b-c+d)*u.yx)); }
vec2 waves(vec2 p, float dist){ vec2 g=vec2(0.); float a=1.,s=.32; mat2 m=mat2(.8,.6,-.6,.8); vec2 w=p;
  for(int i=0;i<5;i++){ float fade=clamp(1.6-dist*s*.045,0.,1.); vec3 n=noised(w*s+time*vec2(.32,.21)*(1.+float(i)*.35)); g+=a*n.yz*fade*s; w=m*w; s*=1.95; a*=.56; } return g; }
vec3 pick(sampler2D t, vec3 d){ return lin(textureLod(t,uvOf(d),0.).rgb); }
float inv(sampler2D t, vec3 d){ vec2 s=vec2(textureSize(t,0)); return texelFetch(t,ivec2(min(uvOf(d)*s,s-1.)),0).g; }
vec3 crisp(sampler2D t, vec2 uv){ vec3 c=texture(t,uv).rgb; vec3 b=(texture(t,uv+vec2(px.x,0)).rgb+texture(t,uv-vec2(px.x,0)).rgb+texture(t,uv+vec2(0,px.y)).rgb+texture(t,uv-vec2(0,px.y)).rgb)*.25; return clamp(c+(c-b)*sharp,0.,1.); }
vec3 scene(sampler2D pano, sampler2D aux, vec3 E, vec4 W, vec3 sun, vec3 d){
  vec2 uv=uvOf(d); vec3 dry=lin(crisp(pano,uv));
  if(W.w<.5||d.z>-.0005) return dry;
  float sz=textureLod(aux,uv,0.).r*16.-8.; float L=W.x;
  float t=(L-E.z)/d.z; vec3 P=E+d*t;
  vec2 g=waves(P.xy,t)*W.y;
  float lap=sin(time*.9+P.x*.35+P.y*.22)*.035*W.y;
  float under=smoothstep(-.03,.05,(L+lap)-sz);
  if(under<=0.) return dry;
  vec3 n=normalize(vec3(-g*.15,1.));
  float depth=max(0.,L-sz)/max(.06,-d.z);
  vec2 ruv=uv+g*vec2(.0035,.006)*min(1.,depth*.5); vec3 below=lin(textureLod(pano,ruv,0.).rgb);
  vec3 deep=mix(vec3(.010,.075,.085),vec3(.020,.050,.075),1.-W.z)*mix(.35,1.,W.z);
  vec3 T=exp(-depth*vec3(.62,.27,.24)); vec3 body=below*T*vec3(.80,.92,.92)+deep*(1.-T);
  vec3 r=reflect(d,n); r.z=abs(r.z)+.002; r=normalize(r);
  float s=.35, last=0.; bool hit=false; vec3 H;
  for(int i=0;i<15;i++){ H=P+r*s-E; float dd=length(H); float k=inv(aux,H/dd); if(dd*k>1.02&&k>.004){ hit=true; break; } last=s; s*=1.5; }
  if(hit){ float a=last,b=s; for(int i=0;i<5;i++){ float m=.5*(a+b); H=P+r*m-E; float dd=length(H); if(dd*inv(aux,H/dd)>1.02) b=m; else a=m; } H=P+r*b-E; }
  vec3 refl=pick(pano, hit?normalize(H):r);
  float F=.02+.98*pow(1.-clamp(dot(-d,n),0.,1.),5.);
  vec3 c=mix(body,refl,clamp(F*1.05,0.,1.));
  c+=W.y*W.z*vec3(1.,.93,.8)*pow(max(0.,dot(r,sun)),420.)*3.;
  float foam=smoothstep(.16,.0,abs(L+lap-sz))*smoothstep(.45,.75,noised(P.xy*2.3+time*.15).x)*W.y; c=mix(c,vec3(.55,.60,.58)*W.z,foam*.45);
  float far=1.-exp(-t/330.); vec3 hz=pick(pano,normalize(vec3(d.xy,.012))); c=mix(c,hz,far*.9);
  return mix(dry,c,under);
}
void main(){
  vec3 d=normalize(cam*vec3(q.x*tf.x,q.y*tf.y,1.));
  vec3 c=vec3(0.);
  if(mixAB<.999) c+=scene(pa,da,ea,wa,sunA,d)*(1.-mixAB);
  if(mixAB>.001) c+=scene(pb,db,eb,wb,sunB,d)*mixAB;
  float v=dot(q,q); c*=1.-.16*v;
  c=pow(c,vec3(1./2.2)); c+=(hash(q*917.+fract(time))-.5)*.008;
  o=vec4(c,1.);
}`;

function pixels(im, w, patches) { const h = Math.round(w * im.height / im.width), c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingEnabled = patches.length > 0 || im.width > 2100; x.drawImage(im, 0, 0, w, h); for (const [p, s] of patches) x.drawImage(p, s.x * w, s.y * h, p.width * w / im.width, p.height * w / im.width); return x.getImageData(0, 0, w, h); }
export class Viewer {
  constructor(canvas) {
    this.c = canvas; const gl = this.gl = canvas.getContext('webgl2', { antialias: false, powerPreference: 'high-performance', alpha: false });
    if (!gl) { this.soft = canvas.getContext('2d'); if (!this.soft) throw new Error('This browser cannot draw the island.'); }
    this.yaw = 0; this.pitch = 0; this.vy = 0; this.vp = 0; this.zoom = 1; this.tide = 4; this.tideGoal = 4; this.wind = 1; this.windGoal = 1;
    this.cache = new Map(); this.fade = null; this.a = null; this.b = null; this.time = 0; this.scale = 1; this.onframe = null; this.url = u => u;
    if (gl) this.setup(); canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.dead = true; });
    canvas.addEventListener('webglcontextrestored', () => { this.dead = false; this.cache.clear(); if (gl) this.setup(); this.onrestore?.(); });
    this.input(); this.last = performance.now(); requestAnimationFrame(t => this.loop(t));
  }
  setup() {
    const gl = this.gl, sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(x)); return x; };
    const p = this.p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p); gl.useProgram(p);
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const l = gl.getAttribLocation(p, 'p'); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
    this.u = new Proxy({}, { get: (o, k) => o[k] ??= gl.getUniformLocation(p, k) });
    ['pa', 'da', 'pb', 'db'].forEach((k, i) => gl.uniform1i(this.u[k], i));
  }
  tex(img, linear = true) {
    const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, linear ? gl.LINEAR : gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, linear ? gl.LINEAR : gl.NEAREST); return t;
  }
  static async img(url) { const r = await fetch(url); if (!r.ok) throw new Error('missing ' + url); return createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); }
  // spec: {key, src, eye:[x,y,z], water:bool, light:0..1, sun:[x,y,z], patches:[{src,x,y}]}  patch x,y are fractions of the picture
  async load(spec) {
    if (this.cache.has(spec.key)) return this.cache.get(spec.key);
    const job = (async () => {
      const [im, d, ...ps] = await Promise.all([Viewer.img(this.url(spec.src + '.webp')), spec.water ? Viewer.img(this.url(spec.src + '.d.webp')) : null, ...(spec.patches || []).map(p => Viewer.img(this.url(p.src)))]);
      if (this.soft) { const out = { ...spec, w: im.width, h: im.height, t: pixels(im, 1536, ps.map((p, i) => [p, spec.patches[i]])), d: d ? pixels(d, 1536, []) : null }; return out; }
      const gl = this.gl, t = this.tex(im), out = { ...spec, w: im.width, h: im.height, t, d: d ? this.tex(d) : null };
      gl.bindTexture(gl.TEXTURE_2D, t); ps.forEach((p, i) => gl.texSubImage2D(gl.TEXTURE_2D, 0, Math.round(spec.patches[i].x * im.width), Math.round(spec.patches[i].y * im.height), gl.RGBA, gl.UNSIGNED_BYTE, p));
      im.close(); d?.close(); ps.forEach(p => p.close()); return out;
    })();
    this.cache.set(spec.key, job); job.catch(() => this.cache.delete(spec.key));
    // keep a handful of places in memory
    const drop = [...this.cache.keys()].slice(0, Math.max(0, this.cache.size - 6)).filter(k => k !== spec.key && k !== this.a?.key && k !== this.b?.key);
    for (const k of drop) { const j = this.cache.get(k); this.cache.delete(k); j.then(o => { if (this.soft || o === this.a || o === this.b) return; this.gl.deleteTexture(o.t); if (o.d) this.gl.deleteTexture(o.d); }).catch(() => {}); }
    return job;
  }
  async show(spec, { ms = 900, yaw, pitch, push = 0 } = {}) {
    const n = await this.load(spec);
    if (!this.a) { this.a = n; if (yaw != null) this.yaw = yaw; if (pitch != null) this.pitch = pitch; return; }
    if (this.fade) { this.a = this.b; this.fade.done(); this.fade = null; }
    this.b = n; await new Promise(done => { this.fade = { t0: performance.now(), ms, done, yaw, pitch, push, z0: this.zoom }; });
  }
  dir(yaw, pitch) { return [Math.sin(yaw) * Math.cos(pitch), Math.cos(yaw) * Math.cos(pitch), Math.sin(pitch)]; }
  tan() { const w = this.c.clientWidth || 1, h = this.c.clientHeight || 1, asp = w / h; let v = (asp > 1.2 ? 60 : asp > .8 ? 68 : 78) * Math.PI / 180; let ty = Math.tan(v / 2) / this.zoom; return [ty * asp, ty]; }
  basis() { const y = this.yaw, p = this.pitch, f = this.dir(y, p), r = [Math.cos(y), -Math.sin(y), 0], u = [-Math.sin(y) * Math.sin(p), -Math.cos(y) * Math.sin(p), Math.cos(p)]; return { f, r, u }; }
  // world point -> screen css px (null if behind)
  project(pt, eye = this.a?.eye) {
    const v = pt.map((x, i) => x - eye[i]), { f, r, u } = this.basis(), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], z = dot(v, f); if (z <= .02) return null;
    const [tx, ty] = this.tan(); return { x: (dot(v, r) / z / tx + 1) / 2 * this.c.clientWidth, y: (1 - dot(v, u) / z / ty) / 2 * this.c.clientHeight, z, k: this.c.clientHeight / 2 / ty / z };
  }
  input() {
    const c = this.c, pts = new Map(); let moved = 0, start = 0, pinch = 0, down = null;
    c.addEventListener('pointerdown', e => { c.setPointerCapture?.(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 1) { moved = 0; start = performance.now(); down = [e.clientX, e.clientY]; } this.vy = this.vp = 0; this.held = true; });
    c.addEventListener('pointermove', e => {
      const o = pts.get(e.pointerId); if (!o) return; const dx = e.clientX - o[0], dy = e.clientY - o[1]; pts.set(e.pointerId, [e.clientX, e.clientY]);
      if (pts.size === 2) { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) this.zoom = Math.min(2.6, Math.max(.85, this.zoom * d / pinch)); pinch = d; moved = 99; return; }
      moved += Math.hypot(dx, dy); if (this.locked) return; const [, ty] = this.tan(), k = 2 * ty / c.clientHeight * 1.15;
      this.yaw -= dx * k; this.pitch += dy * k; this.vy = this.vy * .5 - dx * k * 30; this.vp = this.vp * .5 + dy * k * 30;
    });
    const up = e => { if (!pts.delete(e.pointerId)) return; pinch = 0; if (!pts.size) { this.held = false; if (e.type === 'pointerup' && moved < 12 && performance.now() - start < 600 && down) this.ontap?.(e.clientX, e.clientY); } };
    c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
    c.addEventListener('wheel', e => { e.preventDefault(); this.zoom = Math.min(2.6, Math.max(.85, this.zoom * Math.exp(-e.deltaY * .001))); }, { passive: false });
  }
  endFade() { const f = this.fade; this.zoom = f.push ? 1 : f.z0; this.a = this.b; this.b = null; this.fade = null; if (f.yaw != null) { this.yaw = f.yaw; this.vy = 0; } if (f.pitch != null) this.pitch = f.pitch; f.done(); }
  // A plain version for browsers without WebGL 2: small, slow, and without waves, but playable.
  drawSoft(e) {
    const S = e > .5 && this.b ? this.b : this.a, W = 420, H = Math.max(80, Math.round(W * this.c.clientHeight / Math.max(1, this.c.clientWidth))), sig = [S.key, this.yaw.toFixed(3), this.pitch.toFixed(3), this.zoom.toFixed(3), this.tide.toFixed(2), H].join(); if (sig === this.sig) return; this.sig = sig;
    if (this.c.width !== W || this.c.height !== H) { this.c.width = W; this.c.height = H; }
    const o = this.out?.width === W && this.out.height === H ? this.out : this.out = this.soft.createImageData(W, H), { f, r, u } = this.basis(), [tx, ty] = this.tan(), T = S.t, w = T.width, h = T.height, D = S.water && S.d ? S.d.data : null, L = this.tide, E = S.eye;
    const at = (x, y, z) => { const a = .5 + Math.atan2(x, y) / 6.2831853, b = .5 - Math.asin(z) / 2 / LAT; return (Math.min(h - 1, Math.max(0, b * h | 0)) * w + Math.min(w - 1, a * w | 0)) * 4; };
    for (let j = 0, k = 0; j < H; j++) for (let i = 0; i < W; i++, k += 4) {
      const a = ((i + .5) / W * 2 - 1) * tx, b = (1 - (j + .5) / H * 2) * ty; let x = r[0] * a + u[0] * b + f[0], y = r[1] * a + u[1] * b + f[1], z = u[2] * b + f[2]; const n = Math.hypot(x, y, z); x /= n; y /= n; z /= n;
      const p = at(x, y, z); let R = T.data[p], G = T.data[p + 1], B = T.data[p + 2];
      if (D && z < 0) { const sz = D[p] / 255 * 16 - 8; if (sz < L) { const q = Math.exp(-(L - sz) / Math.max(.06, -z) * .3), F = .03 + .97 * (1 + z) ** 5, m = at(x, y, -z + .01), lt = S.light ?? 1; R = (R * q * .8 + 14 * lt * (1 - q)) * (1 - F) + T.data[m] * F; G = (G * q + 66 * lt * (1 - q)) * (1 - F) + T.data[m + 1] * F; B = (B * q + 72 * lt * (1 - q)) * (1 - F) + T.data[m + 2] * F; } }
      o.data[k] = R; o.data[k + 1] = G; o.data[k + 2] = B; o.data[k + 3] = 255;
    }
    this.soft.putImageData(o, 0, 0); void E;
  }
  loop(now) {
    requestAnimationFrame(t => this.loop(t)); if (this.dead || !this.a || this.paused || document.hidden) { this.last = now; return; }
    const raw = (now - this.last) / 1000, dt = Math.min(.05, raw); this.last = now; this.time += dt;
    // settle on a drawing size the phone can hold
    this.avg = (this.avg ?? .016) * .95 + raw * .05; if (raw < .5) { if (this.avg > .026 && this.scale > .55) { this.scale *= .9; this.avg = .018; } }
    if (!this.held) { const k = Math.exp(-dt * 5); this.yaw += this.vy * dt; this.pitch += this.vp * dt; this.vy *= k; this.vp *= k; }
    this.pitch = Math.max(-.72, Math.min(.72, this.pitch));
    const slew = (a, b, s) => Math.abs(b - a) < s ? b : a + Math.sign(b - a) * s;
    this.tide = slew(this.tide, this.tideGoal, dt * (this.tideSpeed ?? .9)); this.wind += (this.windGoal - this.wind) * Math.min(1, dt * .8);
    if (this.soft) { const e = this.fade ? Math.min(1, (now - this.fade.t0) / this.fade.ms) : 0; if (e >= 1) this.endFade(); this.drawSoft(e); this.onframe?.(dt); return; }
    const gl = this.gl, c = this.c, dpr = Math.min(devicePixelRatio || 1, 2) * this.scale, W = Math.max(2, Math.round(c.clientWidth * dpr)), H = Math.max(2, Math.round(c.clientHeight * dpr));
    if (c.width !== W || c.height !== H) { c.width = W; c.height = H; } gl.viewport(0, 0, W, H);
    let mix = 0, zoom = this.zoom;
    if (this.fade) {
      const f = this.fade, k = Math.min(1, (now - f.t0) / f.ms), e = k * k * (3 - 2 * k); mix = e; if (f.push) this.zoom = f.z0 * (1 + f.push * Math.sin(Math.min(1, k * 1.0) * Math.PI) * .5);
      if (k >= 1) { mix = 0; this.endFade(); }
    }
    const { f, r, u } = this.basis(), [tx, ty] = this.tan(), A = this.a, B = this.b || A, U = this.u; void zoom;
    gl.uniformMatrix3fv(U.cam, false, [...r, ...u, ...f]); gl.uniform2f(U.tf, tx, ty); gl.uniform1f(U.time, this.time % 1000); gl.uniform1f(U.mixAB, mix); gl.uniform1f(U.sharp, .55); gl.uniform2f(U.px, 1 / A.w, 1 / A.h);
    const bind = (i, t) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); };
    bind(0, A.t); bind(1, A.d || A.t); bind(2, B.t); bind(3, B.d || B.t);
    for (const [S, e, w, s] of [[A, U.ea, U.wa, U.sunA], [B, U.eb, U.wb, U.sunB]]) { gl.uniform3f(e, ...S.eye); gl.uniform4f(w, this.tide, this.wind, S.light ?? 1, S.water && S.d ? 1 : 0); gl.uniform3f(s, ...(S.sun || [0, 0, 1])); }
    gl.drawArrays(gl.TRIANGLES, 0, 3); this.onframe?.(dt);
  }
}
