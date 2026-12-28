// The crossing of episode 6: three lanes, overhead signals, speed camera, houses on a rainy evening, a cyclist. We drive towards -z, stop line at z -2.7.
import * as W from './world.js';
import {Reflector} from 'three/addons/objects/Reflector.js';
const {T, M, ball, box, cyl, rod, glow, label, mesh} = W, V = (...a) => new T.Vector3(...a), N = {ink: false}, ROOF = 0x7c4a48, WALK = 0x868ca0, DK = 0x1b1d26;
export const plane = (p, mat, w, h, x, y, z, ry = 0) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), mat); m.position.set(x, y, z); m.rotation.y = ry; p.add(m); return m; };
function facade(w, h, col, seed) {
  const R = W.rnd(seed), nx = Math.max(2, Math.round(w / 2.3)), ny = Math.max(2, Math.round(h / 2.9)), css = '#' + col.toString(16).padStart(6, '0');
  return new T.MeshLambertMaterial({map: label(nx * 128, ny * 160, (c, a, b) => {
    c.fillStyle = css; c.fillRect(0, 0, a, b); c.fillStyle = 'rgba(40,30,60,.12)'; for (let j = 1; j < ny; j++) c.fillRect(0, j * 160 - 5, a, 8);
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const x = i * 128 + 34, y = j * 160 + 34, on = R() > .42; c.fillStyle = '#faf6ec'; c.fillRect(x - 7, y - 7, 74, 104); c.fillStyle = on ? ['#ffd98a', '#ffc870', '#ffe9b0'][Math.floor(R() * 3)] : '#46527a'; c.fillRect(x, y, 60, 90); c.fillStyle = '#faf6ec'; c.fillRect(x + 27, y, 6, 90); c.fillRect(x, y + 30, 60, 6); c.fillStyle = '#ffffff'; c.fillRect(x - 10, y + 95, 80, 9); }
  })});
}
function house(p, x, z, w, h, d, col, seed) {
  const g = new T.Group(); g.position.set(x, 0, z); p.add(g); const b = box(g, col, 0, h / 2, 0, w, h, d, .05); b.castShadow = false;
  const f = facade(w, h, col, seed), s = facade(d, h, col, seed + 7); for (const q of [-1, 1]) { plane(g, f, w - .1, h - .1, 0, h / 2, q * (d / 2 + .02), q > 0 ? 0 : Math.PI); plane(g, s, d - .1, h - .1, q * (w / 2 + .02), h / 2, 0, q * Math.PI / 2); }
  const r = mesh(g, new T.CylinderGeometry(.42, .74, 2.4, 4, 1).rotateY(Math.PI / 4), ROOF, 0, h + 1.2, 0, {s: [w * .98, 1, d * .98], ink: false}); r.castShadow = false; box(g, 0x8a5a50, w * .22, h + 2.3, 0, .7, 1.5, .7, .04); box(g, 0x5a4a50, w * .22, h + 3.1, 0, .8, .12, .8, .04, N); return g;
}
export function signal(big = 1) {      // three lamps, seen from +z
  const g = new T.Group(), u = g.userData; g.scale.setScalar(big); box(g, 0xf4f6fa, 0, 0, -.16, .62, 1.42, .04, .02); box(g, 0x3a3f4c, 0, 0, -.2, .42, 1.2, .05, .02); box(g, DK, 0, 0, 0, .46, 1.26, .24, .08);
  u.lamp = [[.4, 0xff2a20], [0, 0x4a3a14], [-.4, 0x123c26]].map(([y, c], i) => { cyl(g, 0x0c0d12, 0, y, .13, .175, .06, {...N, r: [Math.PI / 2, 0, 0]}); ball(g, i ? M(c) : M(c, {flat: 1}), 0, y, .15, .145, .145, .05, N); mesh(g, new T.CylinderGeometry(.18, .18, .2, 20, 1, true, Math.PI / 2, Math.PI), DK, 0, y, .22, {r: [Math.PI / 2, 0, 0], ink: false}); return i ? null : glow(g, 0xff3020, 0, y, .32, 2.3, .85); }); return g;
}
export function blitzer() {      // grey column with dark glass rings, looks to +z
  const g = new T.Group(), u = g.userData; cyl(g, 0x9aa2b2, 0, 1.25, 0, .24, 2.5); cyl(g, 0x7d8596, 0, .08, 0, .34, .16); cyl(g, 0x7d8596, 0, 2.93, 0, .27, .08); for (const [y, h] of [[2.62, .5], [1.86, .3]]) { cyl(g, 0x14161e, 0, y, 0, .25, h); for (const q of [-1, 1]) cyl(g, 0xc6ccd8, 0, y + q * h / 2, 0, .262, .035, N); }
  ball(g, 0x2a3040, 0, 2.7, .2, .12, .12, .09); ball(g, M(0x9fc4ff, {flat: 1}), -.035, 2.735, .285, .03, .03, .012, N); u.eye = ball(g, M(0xff3a2a, {flat: 1}), .13, 2.5, .215, .02, .02, .012, N); u.lens = ball(g, M(0xfff4ec, {flat: 1}), 0, 1.86, .2, .1, .1, .07, N); u.flash = glow(g, 0xfff0e8, 0, 1.9, .5, 9, 1); return g;
}
export function scooter() {      // e-scooter, drives towards -z; the handlebar is where the hands expect it
  const g = new T.Group(), u = g.userData, G = 0xc4cad6, C = 0x22c9a0; u.w = [-.5, .46].map(z => { const w = new T.Group(); w.position.set(0, .12, z); g.add(w); mesh(w, new T.TorusGeometry(.09, .032, 12, 30), DK, 0, 0, 0, {r: [0, Math.PI / 2, 0]}); for (let i = 0; i < 5; i++) rod(w, 0xf2f4fa, [0, 0, 0], [0, Math.cos(i * Math.PI * .4) * .075, Math.sin(i * Math.PI * .4) * .075], .011, N); cyl(w, G, 0, 0, 0, .026, .07, {r: [0, 0, Math.PI / 2]}); return w; });
  box(g, DK, 0, .15, .03, .19, .06, .72, .025); box(g, 0x343846, 0, .183, .04, .16, .008, .6, .003, N); for (const s of [-1, 1]) { box(g, C, s * .097, .15, .03, .008, .03, .66, .003, N); rod(g, G, [s * .055, .12, -.5], [s * .03, .3, -.47], .014); rod(g, DK, [s * .055, .12, .46], [s * .07, .15, .36], .016); }
  rod(g, DK, [0, .16, -.32], [0, .3, -.47], .034); rod(g, C, [0, .28, -.47], [0, .98, -.385], .027); rod(g, DK, [0, .96, -.387], [0, 1.05, -.375], .022); rod(g, DK, [-.27, 1.05, -.37], [.27, 1.05, -.37], .017); box(g, DK, 0, 1.075, -.365, .09, .03, .06, .01); mesh(g, new T.TorusGeometry(.125, .014, 8, 16, Math.PI * .6), DK, 0, .12, .46, {r: [0, Math.PI / 2, 0]});
  ball(g, M(0xfff6d8, {flat: 1}), 0, .93, -.44, .035, .035, .025); glow(g, 0xfff2cc, 0, .93, -.5, 1.1, .85); ball(g, M(0xff2a20, {flat: 1}), 0, .24, .585, .022, .018, .012); glow(g, 0xff2a20, 0, .24, .61, .45, .8); return g;
}
export function city() {
  const g = new T.Group(), u = g.userData, flat = (c, x, z, w, d, y) => { const m = new T.Mesh(new T.PlaneGeometry(w, d), M(c)); m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.receiveShadow = true; g.add(m); return m; }, AS = 0x3c4154, WH = 0xf4f7ff;
  flat(WALK, 0, -20, 260, 300, -.02); flat(AS, -3.5, 0, 17.4, 260, 0); flat(AS, 0, -14, 260, 12, .004);
  // kerbs, open at the crossing
  for (const [x, w] of [[7.1, 3.6], [-14.1, 3.6]]) for (const [z, d] of [[42, 98], [-62, 82]]) { box(g, 0x979db0, x, .05, z, w, .14, d, .03, N);  }
  flat(WH, 0, -2.7, 10.0, .45, .012); for (const x of [-1.7, 1.7]) { flat(WH, x, 14, .14, 32, .012); } flat(WH, -5.3, 14, .3, 33, .012); for (let i = 0; i < 12; i++) { flat(WH, -9, 4 + i * 6, .14, 3, .012); for (const x of [-9, -5.3, -1.7, 1.7]) flat(WH, x, -24 - i * 6, .14, 3, .012); }
  for (let i = 0; i < 18; i++) for (const z of [-4.2, -6.7]) flat(WH, -11.8 + i * .98, z, .5, .14, .014); flat(0xb8483f, -3.5, -5.45, 17.4, 2.1, .008);      // red bicycle crossing
  for (let i = 0; i < 24; i++) if (Math.abs(i * 6 - 69) > 9) flat(WH, i * 6 - 69, -14, 3, .14, .013);
  // arrow on our lane
  { const s = new T.Shape(); [[-.09, -1.4], [.09, -1.4], [.09, .5], [.34, .5], [0, 1.4], [-.34, .5], [-.09, .5]].forEach((q, i) => s[i ? 'lineTo' : 'moveTo'](...q)); const m = new T.Mesh(new T.ShapeGeometry(s), M(WH)); m.rotation.x = -Math.PI / 2; m.position.set(0, .012, 6); g.add(m); }
  // signals: mast on the right, arm over the lanes
  cyl(g, 0x7d8596, 6.0, 2.9, -3.3, .1, 5.8); rod(g, 0x7d8596, [6.0, 5.6, -3.3], [-3.6, 5.75, -3.3], .075); u.sig = [-3.4, 0, 3.4].map(x => { const s = signal(1.15); s.position.set(x, 5.05, -3.15); g.add(s); return s; }); { const s = signal(.9); s.position.set(5.98, 2.75, -3.1); g.add(s); u.sig.push(s); }
  u.cam = blitzer(); u.cam.position.set(6.0, .1, -7.3); u.cam.rotation.y = -.62; g.add(u.cam);
  { const b = u.bikeSig = new T.Group(); b.position.set(6.0, 2.35, -4.0); b.rotation.y = Math.PI / 2; g.add(b); rod(g, 0x7d8596, [6.0, 2.35, -3.3], [6.0, 2.35, -4.0], .03); box(b, DK, 0, 0, 0, .34, .72, .18, .06); const icon = col => new T.MeshBasicMaterial({map: label(128, 128, (c, w, h) => { c.fillStyle = '#0c0d12'; c.fillRect(0, 0, w, h); c.strokeStyle = c.fillStyle = col; c.lineWidth = 9; for (const x of [34, 94]) { c.beginPath(); c.arc(x, 80, 21, 0, 7); c.stroke(); } c.beginPath(); c.moveTo(34, 80); c.lineTo(52, 44); c.lineTo(84, 44); c.lineTo(62, 80); c.lineTo(34, 80); c.moveTo(62, 80); c.lineTo(48, 34); c.moveTo(94, 80); c.lineTo(80, 28); c.lineTo(94, 28); c.stroke(); })});
    const K = {r: icon('#ff3a2c'), r0: icon('#3a1512'), g: icon('#35ff7a'), g0: icon('#10301c')}; b.userData = {K, r: plane(b, K.r, .27, .27, 0, .17, .095), g: plane(b, K.g0, .27, .27, 0, -.17, .095), gr: glow(b, 0xff3020, 0, .17, .25, 1.3, .8), gg: glow(b, 0x30ff70, 0, -.17, .25, 1.7, .9)}; }
  const C = [0xe0b48c, 0xb4bccf, 0xd99a88, 0xd9c09a, 0xa9b89c, 0xc8b0c8, 0xcfa07c]; let n = 0; const H = (x, z, w, h, d) => house(g, x, z, w, h, d, C[n++ % 7], n * 13);
  for (const [x, s] of [[13.6, 1], [-20.8, -1]]) { let z = -.4; for (const [d, h] of [[9, 9], [10, 12], [9, 8.6], [11, 11.6], [10, 9]]) { H(x, z + d / 2, 9, h, d - .2); z += d; } z = -21.6; for (const [d, h] of [[10, 11.6], [9, 8.6], [11, 12], [10, 9]]) { H(x, z - d / 2, 9, h, d - .2); z -= d; } for (let i = 0; i < 3; i++) { H(x + s * (11 + i * 11), 4, 10.6, 8.6 + (i % 2) * 3, 9); H(x + s * (11 + i * 11), -26, 10.6, 11 - (i % 2) * 2.6, 9); } }
  for (const [x, z] of [[8.0, 6], [8.0, 21], [-15, 9], [8.0, -25], [-15, -26], [8, -42]]) { rod(g, 0x2a2e3a, [x, 0, z], [x, 4.6, z], .06); const q = Math.sign(x) * -1; rod(g, 0x2a2e3a, [x, 4.6, z], [x + q * 1.1, 4.8, z], .045); box(g, 0x2a2e3a, x + q * 1.2, 4.76, z, .5, .1, .22, .03); glow(g, 0xffd9a0, x + q * 1.2, 4.62, z, 2.8, .8); }
  for (const [x, z, k] of [[8.3, 13, 1.3], [-15.6, 2.5, 1.4], [8.3, -33, 1.5], [-15.4, -35, 1.5]]) { cyl(g, 0x5b3a24, x, .3 * k, z, .1 * k, .6 * k); for (let i = 0; i < 3; i++) { mesh(g, new T.ConeGeometry((.85 - i * .2) * k, k, 12), 0x2c5f48, x, (.95 + i * .55) * k, z); } }
  // string of lights over the far street
  for (const z of [-24, -36]) for (let i = 0; i <= 26; i++) { const x = -15 + i * .9, y = 6.6 - 1.4 * Math.sin(i / 26 * Math.PI); ball(g, M(0xffe6a8, {flat: 1}), x, y, z, .07, .07, .07, N); if (i % 2) glow(g, 0xffd070, x, y, z, .8, .7); }
  return g;
}
export const greenBike = (b, on) => { const u = b.userData; u.r.material = on ? u.K.r0 : u.K.r; u.g.material = on ? u.K.g : u.K.g0; u.gr.visible = !on; u.gg.visible = on; };
export const HP = [-1.75, -10.15];      // here the headphones end up, at the edge of a puddle
export function wet() {      // the road after rain: a mirror picture smeared over the asphalt, sharp in the puddles
  const m = new Reflector(new T.PlaneGeometry(150, 110), {textureWidth: 540, textureHeight: 960, multisample: 0, clipBias: .003, shader: {name: 'wet', uniforms: {color: {value: null}, tDiffuse: {value: null}, textureMatrix: {value: null}, time: {value: 0}},
    vertexShader: 'uniform mat4 textureMatrix; varying vec4 q; varying vec3 w; void main(){ q=textureMatrix*vec4(position,1.); w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform sampler2D tDiffuse; uniform float time; varying vec4 q; varying vec3 w;
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float pud(vec2 p,vec2 c,vec2 s){ vec2 d=(p-c)/s; return 1.-smoothstep(.82,1.,length(d)+.35*(n(p*2.2)-.5)); }
void main(){ vec2 p=w.xz, uv=q.xy/q.w; float a=n(p*.42)*.65+n(p*1.1+9.)*.35, u=smoothstep(.63,.67,a); u=max(u,pud(p,vec2(${HP[0] - .35},${HP[1] + .1}),vec2(.95,.6))); u=max(u,pud(p,vec2(1.5,-8.9),vec2(1.,.5))); u=max(u,pud(p,vec2(1.9,.6),vec2(.7,1.6)));
 vec3 c=vec3(0.); float r=mix(.05,.004,u), j=h(gl_FragCoord.xy)-.5; vec2 rip=(vec2(n(p*9.+time),n(p*9.+7.-time))-.5)*mix(.012,.005,u); for(int i=0;i<9;i++){ float k=(float(i)-4.+j)/4.; c+=texture2D(tDiffuse,uv+rip+vec2(k*r*.12,k*r)).rgb; } c/=9.;
 float f=1.-abs(normalize(cameraPosition-w).y); float al=mix(.16+.34*f*f,.5+.4*f,u); al*=1.-smoothstep(40.,75.,length(cameraPosition-w)); gl_FragColor=vec4(c*mix(1.15,1.,u),al);
 #include <colorspace_fragment>
}`}});
  m.material.transparent = true; m.material.depthWrite = false; m.rotation.x = -Math.PI / 2; m.position.set(-3.5, .018, -14); m.renderOrder = 1; return m;
}
