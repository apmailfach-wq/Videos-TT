"""film.js = head (film.tpl, from episode 13 herz) + shots.js + tail; run after every change of shots.js"""
h = open('../herz/film.js').read().split('\n')
i = next(i for i, l in enumerate(h) if l.startswith('function light()'))
t = '\n'.join(h[i:])
a = t.index("  t = Math.max(t, COLD);"); t = t[:a] + t[t.index('\n', a) + 1:]
t = t.replace("[...all, us, ramp, rc, heart, bike, hall, kli, fam, ...rows[0], ...rows[1], ...other]", "[...all, ...sets]").replace("return cross.length ? {cross} : {};", "const m = {}; if (us.visible && road.group.visible) m.z = +us.position.z.toFixed(1); return cross.length ? {cross, ...m} : m;")
t += '''// for abstand.mjs: where every car stands at the time t, without drawing
window.BOXES = t => { reset(); W.clock.t = t; (SHOTS.find(q => t < q[1]) || SHOTS.at(-1))[2](t); if (!road.group.visible) return [];
  const b = (n, g, hw, a, b) => g.visible ? [[n, g.position.x, g.position.z, g.rotation.y, hw, a, b]] : [];
  return [...b('us', us, .91, -2.16, 2.16), ...b('sick', sick, .91, -2.16, 2.16), ...b('tri', tri, .5, -.15, .15), ...b('lorry', lor, 1.27, -7.98, 7), ...flow.flatMap((g, i) => b('car' + i, g, .91, -2.16, 2.16)), ['rail', 17.95, 0, 0, .05, us.position.z < -45 ? -400 : 0, us.position.z < -45 ? -45 : 0], ['gore', 16.9, -24, 0, .5, -2, 3], ['cam', cam.position.x, cam.position.z, 0, cam.position.y < 1.6 ? .05 : 0, -.05, .05]]; };
'''
p = next(l for l in h if l.startswith('const point ='))
open('film.js', 'w').write(open('film.tpl').read().replace('//@@SHOTS@@', p + '\n' + open('shots.js').read() + t))
