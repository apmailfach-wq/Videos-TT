// node abstand.mjs: do cars touch each other, the rail or the camera in any frame? Reads build/abfahrt/data.json, draws nothing (THREE_DIR as for shoot.mjs)
import fs from 'fs'; import path from 'path'; import {createRequire} from 'module'; import {fileURLToPath} from 'url';
const H = path.dirname(fileURLToPath(import.meta.url)), src = fs.readFileSync(path.join(H, 'shoot.mjs'), 'utf8');
const body = src.slice(src.indexOf('const b = await'), src.indexOf('const list =')); const {chromium} = createRequire(import.meta.url)('playwright');
const THREE = process.env.THREE_DIR, data = JSON.parse(fs.readFileSync(path.join(H, '../../build/abfahrt/data.json')));
const {b, p} = await new (Object.getPrototypeOf(async () => {}).constructor)('chromium', 'data', 'path', 'fs', 'H', 'THREE', body + '; return {b, p};')(chromium, data, path, fs, H, THREE);
const all = await p.evaluate(n => Array.from({length: n}, (_, i) => [i / 30, BOXES(i / 30)]), Math.floor(data.total * 30)); await b.close();
const pts = ([, x, z, r, hw, a, e]) => [[-hw, a], [hw, a], [hw, e], [-hw, e]].map(([u, v]) => [x + u * Math.cos(r) + v * Math.sin(r), z - u * Math.sin(r) + v * Math.cos(r)]);
function gap(A, B) { let g = -1e9; for (const P of [A, B]) for (let i = 0; i < 4; i++) { const [p, q] = [P[i], P[(i + 1) % 4]], l = Math.hypot(q[0] - p[0], q[1] - p[1]); if (!l) continue; const n = [(q[1] - p[1]) / l, (p[0] - q[0]) / l], pr = Q => Q.map(c => c[0] * n[0] + c[1] * n[1]), a = pr(A), b = pr(B); g = Math.max(g, Math.min(...b) - Math.max(...a), Math.min(...a) - Math.max(...b)); } return g; }
const hit = {}, near = {};
for (const [t, L] of all) { const P = L.filter(b => b[4]).map(b => [b[0], pts(b)]); for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const g = gap(P[i][1], P[j][1]), k = P[i][0] + ' / ' + P[j][0]; if (g < 0) (hit[k] ??= []).push([+t.toFixed(2), +g.toFixed(2)]); if (P[i][0] === 'us' && !(g > near[k]?.[0])) near[k] = [+g.toFixed(2), +t.toFixed(2)]; } }
for (const [k, v] of Object.entries(hit)) console.log('BERUEHRUNG', k, v.length, 'Bilder', v[0], '...', v.at(-1));
console.log(Object.keys(hit).length, 'Beruehrungen'); for (const k of ['sick', 'tri', 'lorry', 'rail', 'gore']) console.log('kleinster Abstand us /', k, near['us / ' + k]);
