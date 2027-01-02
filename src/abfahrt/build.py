"""film.js = head (film.tpl, from episode 13 herz) + shots.js + tail; run after every change of shots.js"""
h = open('../herz/film.js').read().split('\n')
i = next(i for i, l in enumerate(h) if l.startswith('function light()'))
t = '\n'.join(h[i:])
a = t.index("  t = Math.max(t, COLD);"); t = t[:a] + t[t.index('\n', a) + 1:]
t = t.replace("[...all, us, ramp, rc, heart, bike, hall, kli, fam, ...rows[0], ...rows[1], ...other]", "[...all, ...sets]").replace("return cross.length ? {cross} : {};", "const m = {}; if (us.visible && road.group.visible) m.z = +us.position.z.toFixed(1); return cross.length ? {cross, ...m} : m;")
p = next(l for l in h if l.startswith('const point ='))
open('film.js', 'w').write(open('film.tpl').read().replace('//@@SHOTS@@', p + '\n' + open('shots.js').read() + t))
