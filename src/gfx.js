// Small WebGL2 renderer: splatted iso ground, instanced sprites, multiplied lightmap, additive FX.
import { TW, TH } from './core.js';
const VS = `#version 300 es
layout(location=0) in vec2 q; layout(location=1) in vec4 r; layout(location=2) in vec4 uv; layout(location=3) in vec4 col; layout(location=4) in vec4 p; // p: add, skew, squash/rot, gray
uniform vec4 cam; out vec2 t; out vec4 c; out vec2 m;
void main(){ vec2 a=r.xy+q*r.zw; if(p.y!=0.){ a=vec2(a.x-a.y*p.y,a.y*p.z);} else if(p.z!=0.){ float s=sin(p.z),k=cos(p.z); a=vec2(a.x*k-a.y*s,a.x*s+a.y*k);} 
 vec2 w=(a+vec2(uv.z<0.?0.:0.))*1.; t=uv.xy+q*abs(uv.zw); c=col; m=vec2(p.x,p.w); w+=vec2(0.); gl_Position=vec4((w*cam.z+cam.xy),0.,1.); gl_Position.y*=cam.w; }`;
// sprite instances carry their own anchor: we pass anchor through a 5th attribute
const VS2 = VS.replace('uniform vec4 cam;', 'layout(location=5) in vec2 o; uniform vec4 cam;').replace('w+=vec2(0.);', 'w+=o;').replace('gl_Position=vec4((w*cam.z+cam.xy),0.,1.); gl_Position.y*=cam.w;', 'gl_Position=vec4((w.x-cam.x)*cam.z,-(w.y-cam.y)*cam.w,0.,1.);').replace('vec2 w=(a+vec2(uv.z<0.?0.:0.))*1.;', 'vec2 w=a;');
const FS = `#version 300 es
precision mediump float; in vec2 t; in vec4 c; in vec2 m; uniform sampler2D s; out vec4 f;
void main(){ vec4 x=texture(s,t); if(m.y>0.){ float g=dot(x.rgb,vec3(.4,.45,.15)); x.rgb=mix(x.rgb,vec3(g),m.y);} f=vec4(x.rgb*c.rgb*c.a,x.a*c.a*(1.-m.x)); }`;
const GVS = `#version 300 es
layout(location=0) in vec2 a; layout(location=1) in vec2 u; layout(location=2) in vec3 b; uniform vec4 cam; uniform float time; out vec3 t; out vec2 k;
void main(){ t=vec3(u+(b.x==15.?vec2(time*.02,time*.013):vec2(0.)),b.x); k=b.yz; gl_Position=vec4((a.x-cam.x)*cam.z,-(a.y-cam.y)*cam.w,0.,1.); }`;
const GFS = `#version 300 es
precision highp float; precision mediump sampler2DArray; in vec3 t; in vec2 k; uniform sampler2DArray s; uniform float time; out vec4 f;
vec3 pal(float q){ return q<.2?vec3(1.,.18,.5):q<.4?vec3(.15,.65,1.):q<.6?vec3(1.,.72,.15):q<.8?vec3(.6,.25,1.):vec3(.2,.95,.55); }
float h(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x); }
float vn(vec2 p){ vec2 i=floor(p),q=fract(p); q=q*q*(3.-2.*q); return mix(mix(h(i),h(i+vec2(1,0)),q.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),q.x),q.y); }
void main(){ vec3 x=texture(s,t).rgb; if(t.z>9.5&&t.z<10.5){ vec2 c=floor(t.xy*6.); float st=floor(time*1.93); float on=h(c+st*vec2(3.1,1.7)); x*=mix(vec3(.34,.27,.44),pal(h(c*1.3+floor(st*.5)))*2.1,step(.45,on)*(.65+.35*(1.-fract(time*1.93)))); } else if(t.z>10.5&&t.z<11.5){ float w=.5+.5*sin(t.x*5.+t.y*3.-time*1.6); x=vec3(.02,.02,.05)+x*x*mix(vec3(.1,.75,1.),vec3(1.,.15,.6),w)*1.3; } float a=1.; if(k.x<.995){ vec2 w=t.xy*6.; float n=vn(w*1.7)*.55+vn(w*4.3)*.3+vn(w*11.)*.15-.5; a=smoothstep(.36,.6,k.x+n*1.15*(1.-abs(k.x*2.-1.)*.75)); } f=vec4(x*k.y*a,a); }`;
const PVS = `#version 300 es
layout(location=0) in vec2 q; out vec2 t; void main(){ t=q; gl_Position=vec4(q*2.-1.,0.,1.); }`;
const PFS = `#version 300 es
precision mediump float; in vec2 t; uniform sampler2D s; out vec4 f; void main(){ f=vec4(texture(s,t).rgb,1.); }`;
const N = 22; // floats per instance: r4 uv4 col4 p4 o2 = 18 (padded for alignment-free maths)
const FL = 18, MAXI = 6000;
export class Gfx {
  constructor(cv) {
    this.cv = cv; const gl = this.gl = cv.getContext('webgl2', { alpha: false, antialias: false, premultipliedAlpha: false, powerPreference: 'high-performance' });
    if (!gl) throw new Error('WebGL2 is not available in this browser.');
    this.tex = {}; this.load = {}; this.setup();
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); this.lost = true; });
    cv.addEventListener('webglcontextrestored', () => { location.reload(); });
  }
  prog(v, f) { const gl = this.gl, p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } gl.linkProgram(p); return { p, cam: gl.getUniformLocation(p, 'cam'), time: gl.getUniformLocation(p, 'time') }; }
  setup() {
    const gl = this.gl; this.ps = this.prog(VS2, FS); this.pg = this.prog(GVS, GFS); this.pp = this.prog(PVS, PFS);
    this.vq = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.vq); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
    this.data = new Float32Array(MAXI * FL); this.vi = gl.createBuffer(); this.vaoS = gl.createVertexArray(); gl.bindVertexArray(this.vaoS);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.vq); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.vi); gl.bufferData(gl.ARRAY_BUFFER, this.data.byteLength, gl.DYNAMIC_DRAW);
    for (let i = 1; i < 6; i++) { gl.enableVertexAttribArray(i); gl.vertexAttribDivisor(i, 1); }
    this.vaoP = gl.createVertexArray(); gl.bindVertexArray(this.vaoP); gl.bindBuffer(gl.ARRAY_BUFFER, this.vq); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    this.vaoG = gl.createVertexArray(); this.vg = gl.createBuffer(); gl.bindVertexArray(this.vaoG); gl.bindBuffer(gl.ARRAY_BUFFER, this.vg); for (const [i, n, o] of [[0, 2, 0], [1, 2, 8], [2, 3, 16]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 28, o); }
    gl.bindVertexArray(null); this.lm = gl.createTexture(); this.lf = gl.createFramebuffer(); this.n = 0; this.runs = [];
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); this.makeFx();
  }
  upload(src, w, h, mip = false) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); return { t, w, h }; }
  /** load an atlas (webp + json) once */
  sheet(name) {
    if (this.tex[name]) return Promise.resolve(this.tex[name]); if (this.load[name]) return this.load[name];
    const img = new Image(); img.src = `assets/${name}.webp`;
    return this.load[name] = Promise.all([img.decode().then(() => img), fetch(`assets/${name}.json`).then(r => { if (!r.ok) throw new Error(name); return r.json(); })]).then(([im, j]) => { const x = this.upload(im, im.naturalWidth, im.naturalHeight); x.j = j; x.name = name; this.tex[name] = x; delete this.load[name]; return x; }).catch(e => { delete this.load[name]; throw e; });
  }
  /** like sheet(), but a dropped connection never blocks play: retry, then carry on without the art */
  async need(name) { for (let i = 0; i < 3; i++) try { return await this.sheet(name); } catch (e) { await new Promise(r => setTimeout(r, 400 * i + 100)); } console.warn('sprite unavailable', name); return null; }
  drop(name) { const x = this.tex[name]; if (x) { this.gl.deleteTexture(x.t); delete this.tex[name]; } }
  async ground(url) {
    const im = new Image(); im.src = url; await im.decode(); const gl = this.gl, t = this.gt = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 10, gl.RGBA8, 512, 512, 16);
    const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d');
    for (let i = 0; i < 16; i++) { x.drawImage(im, (i % 4) * 512, (i >> 2) * 512, 512, 512, 0, 0, 512, 512); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, 512, 512, 1, gl.RGBA, gl.UNSIGNED_BYTE, c); }
    gl.generateMipmap(gl.TEXTURE_2D_ARRAY); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); const e = gl.getExtension('EXT_texture_filter_anisotropic'); if (e) gl.texParameterf(gl.TEXTURE_2D_ARRAY, e.TEXTURE_MAX_ANISOTROPY_EXT, 4);
  }
  /** build the static ground mesh from corner layers */
  setMap(map) {
    const W = map.w, H = map.h, g = map.ground, sh = map.shade, out = [], w1 = W + 1, uv = 1 / 6;
    const quad = (x, y, l, a) => { for (const k of [0, 1, 2, 2, 1, 3]) { const cx = x + (k & 1), cy = y + (k >> 1); out.push((cx - cy) * TW, (cx + cy) * TH, cx * uv, cy * uv, l, a[k], sh[cy * w1 + cx]); } };
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { if (!map.vis[y * W + x]) continue; const c = [g[y * w1 + x], g[y * w1 + x + 1], g[(y + 1) * w1 + x], g[(y + 1) * w1 + x + 1]], s = [...new Set(c)].sort((a, b) => a - b); s.forEach((l, i) => quad(x, y, l, i ? c.map(v => v === l ? 1 : 0) : [1, 1, 1, 1])); }
    const gl = this.gl; gl.bindBuffer(gl.ARRAY_BUFFER, this.vg); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(out), gl.STATIC_DRAW); this.gn = out.length / 7;
  }
  frame(cx, cy, scale, amb, time, white) {
    const gl = this.gl, W = this.cv.width, H = this.cv.height; this.cam = [cx, cy, 2 * scale / W, 2 * scale / H]; this.scale = scale; this.amb = amb;
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); const cl = white ? .925 : 0; gl.clearColor(cl, cl, cl * 1.01, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    if (this.gn && this.gt) { gl.useProgram(this.pg.p); gl.uniform4fv(this.pg.cam, this.cam); gl.uniform1f(this.pg.time, time % 1000); gl.bindTexture(gl.TEXTURE_2D_ARRAY, this.gt); gl.bindVertexArray(this.vaoG); gl.drawArrays(gl.TRIANGLES, 0, this.gn); }
  }
  /** queue sprite: anchor (ox,oy) world px, rect rel. to anchor, uv rect px */
  push(tx, ox, oy, x, y, w, h, u, v, uw, vh, r = 1, g = 1, b = 1, a = 1, add = 0, skew = 0, rot = 0, gray = 0) {
    if (this.n >= MAXI) this.flush(); const d = this.data, i = this.n * FL; d[i] = x; d[i + 1] = y; d[i + 2] = w; d[i + 3] = h; d[i + 4] = u / tx.w; d[i + 5] = v / tx.h; d[i + 6] = uw / tx.w; d[i + 7] = vh / tx.h; d[i + 8] = r; d[i + 9] = g; d[i + 10] = b; d[i + 11] = a; d[i + 12] = add; d[i + 13] = skew; d[i + 14] = rot; d[i + 15] = gray; d[i + 16] = ox; d[i + 17] = oy;
    const l = this.runs[this.runs.length - 1]; if (l && l.t === tx.t) l.n++; else this.runs.push({ t: tx.t, s: this.n, n: 1 }); this.n++;
  }
  flush(cam = this.cam) {
    if (!this.n) return; const gl = this.gl; gl.useProgram(this.ps.p); gl.uniform4fv(this.ps.cam, cam); gl.bindVertexArray(this.vaoS); gl.bindBuffer(gl.ARRAY_BUFFER, this.vi); gl.bufferData(gl.ARRAY_BUFFER, this.data.subarray(0, this.n * FL), gl.DYNAMIC_DRAW);
    for (const r of this.runs) { const o = r.s * FL * 4, st = FL * 4; gl.vertexAttribPointer(1, 4, gl.FLOAT, false, st, o); gl.vertexAttribPointer(2, 4, gl.FLOAT, false, st, o + 16); gl.vertexAttribPointer(3, 4, gl.FLOAT, false, st, o + 32); gl.vertexAttribPointer(4, 4, gl.FLOAT, false, st, o + 48); gl.vertexAttribPointer(5, 2, gl.FLOAT, false, st, o + 64); gl.bindTexture(gl.TEXTURE_2D, r.t); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, r.n); }
    this.n = 0; this.runs.length = 0;
  }
  /** lights: [wx, wy, radiusTiles, r, g, b] in world px */
  lights(list) {
    const gl = this.gl, W = Math.max(1, this.cv.width >> 3), H = Math.max(1, this.cv.height >> 3); if (this.lw !== W || this.lh !== H) { this.lw = W; this.lh = H; gl.bindTexture(gl.TEXTURE_2D, this.lm); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, W, H, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.bindFramebuffer(gl.FRAMEBUFFER, this.lf); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.lm, 0); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.lf); gl.viewport(0, 0, W, H); gl.clearColor(this.amb[0] * .5, this.amb[1] * .5, this.amb[2] * .5, 1); gl.clear(gl.COLOR_BUFFER_BIT); const f = this.fx;
    for (const l of list) { const r = l[2] * 68; this.push(f, l[0], l[1], -r, -r * .62, r * 2, r * 1.24, 0, 0, 128, 128, l[3] * .5, l[4] * .5, l[5] * .5, 1, 1); } this.flush();
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.cv.width, this.cv.height); gl.blendFunc(gl.DST_COLOR, gl.SRC_COLOR); gl.useProgram(this.pp.p); gl.bindTexture(gl.TEXTURE_2D, this.lm); gl.bindVertexArray(this.vaoP); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  }
  /** fx cell k at world px, size s, colour, alpha, additive, rotation */
  spr(k, x, y, s, r, g, b, a = 1, add = 1, rot = 0, sx = 1, sy = 1) { const u = FX[k] || FX.dot; this.push(this.fx, x, y, -s * sx / 2, -s * sy / 2, s * sx, s * sy, u[0], u[1], u[2], u[2], r, g, b, a, add, 0, rot); }
  makeFx() {
    const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const x = c.getContext('2d'); const W = '#fff'; x.lineCap = 'round'; x.lineJoin = 'round';
    const at = (k, fn) => { const [u, v, s] = FX[k]; x.save(); x.beginPath(); x.rect(u, v, s, s); x.clip(); x.translate(u + s / 2, v + s / 2); x.scale(s / 64, s / 64); x.fillStyle = x.strokeStyle = W; fn(); x.restore(); };
    const rad = (r, st) => { const g = x.createRadialGradient(0, 0, 0, 0, 0, r); st.forEach(([o, a]) => g.addColorStop(o, `rgba(255,255,255,${a})`)); x.fillStyle = g; x.fillRect(-32, -32, 64, 64); };
    at('glow', () => rad(32, [[0, 1], [.2, .72], [.45, .34], [.7, .11], [1, 0]])); at('dot', () => rad(28, [[0, 1], [.35, .95], [.6, .3], [1, 0]]));
    at('spark', () => { rad(14, [[0, 1], [.4, .5], [1, 0]]); x.fillStyle = W; for (let i = 0; i < 4; i++) { x.rotate(Math.PI / 2); x.beginPath(); x.moveTo(-2.4, 0); x.lineTo(0, -30); x.lineTo(2.4, 0); x.fill(); } });
    at('smoke', () => { for (let i = 0; i < 12; i++) { x.save(); x.translate(Math.sin(i * 2.4) * 11, Math.cos(i * 2.4) * 11); x.globalAlpha = .28; rad(17, [[0, .8], [1, 0]]); x.restore(); } });
    at('ring', () => { x.lineWidth = 2.5; for (let i = 0; i < 5; i++) { x.globalAlpha = .14 + i * .18; x.beginPath(); x.arc(0, 0, 21 + i * 2, 0, 7); x.stroke(); } });
    at('streak', () => { const g = x.createLinearGradient(-30, 0, 30, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.8, W); g.addColorStop(1, 'rgba(255,255,255,.2)'); x.fillStyle = g; x.beginPath(); x.ellipse(0, 0, 30, 5, 0, 0, 7); x.fill(); });
    at('shard', () => { x.beginPath(); x.moveTo(28, 0); x.lineTo(4, -9); x.lineTo(-26, -3); x.lineTo(-20, 5); x.lineTo(6, 9); x.fill(); x.fillStyle = 'rgba(120,150,190,.55)'; x.beginPath(); x.moveTo(28, 0); x.lineTo(-22, 1); x.lineTo(-20, 5); x.lineTo(6, 9); x.fill(); });
    at('arrow', () => { x.fillStyle = '#7a5a3a'; x.fillRect(-26, -1.6, 44, 3.2); x.fillStyle = '#dfe4ee'; x.beginPath(); x.moveTo(30, 0); x.lineTo(16, -6); x.lineTo(19, 0); x.lineTo(16, 6); x.fill(); x.fillStyle = '#c8344a'; x.beginPath(); x.moveTo(-28, -6); x.lineTo(-16, -1); x.lineTo(-16, 1); x.lineTo(-28, 6); x.lineTo(-24, 0); x.fill(); });
    at('jav', () => { x.fillStyle = '#8a6844'; x.fillRect(-31, -1.6, 48, 3.2); x.fillStyle = '#e8ecf5'; x.beginPath(); x.moveTo(31, 0); x.lineTo(13, -6); x.lineTo(16, 0); x.lineTo(13, 6); x.fill(); });
    at('key', () => { x.fillStyle = '#f4efe0'; x.fillRect(-26, -7, 52, 14); x.fillStyle = '#b9ae95'; x.fillRect(-26, 4, 52, 3); x.fillStyle = '#17131a'; x.fillRect(-26, -7, 26, 6); });
    at('bone', () => { x.fillStyle = '#e9e2cb'; x.beginPath(); x.moveTo(31, 0); x.lineTo(8, -7); x.lineTo(-24, -4); x.lineTo(-30, 0); x.lineTo(-24, 4); x.lineTo(8, 7); x.fill(); x.fillStyle = '#a99f83'; x.beginPath(); x.moveTo(31, 0); x.lineTo(-24, 4); x.lineTo(8, 7); x.fill(); });
    at('ghost', () => { rad(30, [[0, .5], [1, 0]]); x.fillStyle = '#f2f5ff'; x.beginPath(); x.arc(6, 0, 13, 0, 7); x.fill(); x.beginPath(); x.moveTo(6, -12); x.lineTo(-30, 0); x.lineTo(6, 12); x.fill(); x.fillStyle = '#243'; x.beginPath(); x.arc(10, -5, 3.2, 0, 7); x.arc(10, 5, 3.2, 0, 7); x.fill(); });
    at('flame', () => { x.save(); x.scale(.62, 1); rad(30, [[0, 1], [.3, .8], [.6, .3], [1, 0]]); x.restore(); });
    at('note', () => { x.beginPath(); x.ellipse(-8, 16, 9, 7, -.4, 0, 7); x.fill(); x.fillRect(-1, -24, 4, 40); x.beginPath(); x.moveTo(1, -24); x.quadraticCurveTo(20, -16, 15, 2); x.quadraticCurveTo(14, -10, 1, -12); x.fill(); });
    at('axe', () => { x.fillStyle = '#6b4a2c'; x.fillRect(-26, -2.5, 46, 5); x.fillStyle = '#cfd5e2'; x.beginPath(); x.moveTo(6, -2); x.lineTo(2, -22); x.quadraticCurveTo(16, -28, 26, -18); x.lineTo(18, -2); x.fill(); x.beginPath(); x.moveTo(6, 2); x.lineTo(2, 22); x.quadraticCurveTo(16, 28, 26, 18); x.lineTo(18, 2); x.fill(); });
    at('star', () => { x.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 12 : 29, a = i * Math.PI / 5 - Math.PI / 2; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.fill(); });
    at('snow', () => { x.lineWidth = 3; for (let i = 0; i < 6; i++) { x.rotate(Math.PI / 3); x.beginPath(); x.moveTo(0, 0); x.lineTo(0, -27); x.moveTo(-7, -21); x.lineTo(0, -14); x.lineTo(7, -21); x.stroke(); } });
    at('hexs', () => { x.lineWidth = 2; x.beginPath(); x.arc(0, 0, 29, 0, 7); x.stroke(); x.beginPath(); x.arc(0, 0, 23, 0, 7); x.stroke(); x.beginPath(); for (let i = 0; i < 11; i++) { const a = i * Math.PI / 5 - Math.PI / 2, r = i % 2 ? 9 : 21; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.stroke(); for (let i = 0; i < 17; i++) { const a = i / 17 * 6.283; x.beginPath(); x.arc(Math.cos(a) * 26, Math.sin(a) * 26, 1.3, 0, 7); x.fill(); } });
    at('blood', () => { for (const [a, b, r] of [[0, 0, 13], [14, 6, 7], [-13, 8, 8], [6, -13, 6], [-10, -10, 5], [24, -4, 3], [-24, 0, 4], [4, 18, 5]]) { x.beginPath(); x.ellipse(a, b, r, r * .8, 0, 0, 7); x.fill(); } });
    at('tile', () => { x.beginPath(); x.moveTo(0, -31); x.lineTo(31, 0); x.lineTo(0, 31); x.lineTo(-31, 0); x.closePath(); const g = x.createRadialGradient(0, 0, 0, 0, 0, 31); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,.55)'); x.fillStyle = g; x.fill(); });
    at('heart', () => { x.beginPath(); x.moveTo(0, 26); x.bezierCurveTo(-40, -4, -24, -30, 0, -13); x.bezierCurveTo(24, -30, 40, -4, 0, 26); x.fill(); });
    at('flake', () => { x.beginPath(); for (let i = 0; i < 6; i++) x.lineTo(Math.cos(i * 1.047) * 24, Math.sin(i * 1.047) * 24); x.fill(); x.fillStyle = 'rgba(255,255,255,.5)'; x.beginPath(); x.arc(0, 0, 30, 0, 7); x.fill(); });
    at('sonic', () => { x.lineWidth = 4; for (let i = 0; i < 4; i++) { x.globalAlpha = 1 - i * .2; x.beginPath(); x.arc(-26 + i * -2, 0, 48 - i * 13, -.62, .62); x.stroke(); } });
    this.fx = this.upload(c, 1024, 512);
  }
}
const FX = {}; FX.glow = [0, 0, 128]; ['dot', 'spark', 'smoke', 'ring', 'streak', 'shard', 'arrow', 'jav', 'key', 'bone', 'ghost', 'flame', 'note', 'axe', 'star', 'snow', 'hexs', 'blood'].forEach((k, i) => { const j = i + 2; FX[k] = i < 6 ? [128 + (i % 3) * 128, i < 3 ? 0 : 128, 128] : [((i - 6) % 4) * 128, 256 + ((i - 6) >> 2) * 128, 128]; });
// 512 px only has 16 cells; the last ones go into 64 px cells carved from column 0 row 1
FX.star = [0, 128, 64]; FX.snow = [64, 128, 64]; FX.hexs = [0, 192, 64]; FX.blood = [64, 192, 64];

['tile', 'heart', 'flake', 'sonic'].forEach((k, i) => FX[k] = [512 + (i % 4) * 128, 0, 128]);
