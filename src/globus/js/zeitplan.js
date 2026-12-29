// Rechnet aus der Folge (und der Sprecherlänge) alle Zeitpunkte. Wird von main.js und render.mjs/audio.py benutzt.
export const TACK1 = 1.3, STURZ = 0.7, LANDUNG = 1.7;   // Sturz/Landung in Sekunden nach dem "Tack!"
export const SPRUNG = 1.5;                               // Szene Ende -> nächstes "Tack!"
export function zeitplan(folge) {
  const roh = folge.stationen || [{ land: folge.land, fokus: folge.fokus, vergroesserung: folge.vergroesserung, mitte: folge.mitte }];
  const sp = folge.sprecher, S = sp?.saetze || [], clips = [];
  if (sp?.anfang != null) clips.push({ von: S[sp.anfang][0], bis: S[sp.anfang][1], bei: 0.12 });
  let tack = TACK1;
  const stationen = roh.map((s, i) => {
    const start = tack + LANDUNG; let dauer = s.mitte.dauer, marken = [];
    if (s.saetze) {
      const [a, b] = s.saetze, bei = Math.max(tack + 0.75, i ? 0 : (clips[0] ? clips[0].bei + clips[0].bis + 0.05 : 0));
      clips.push({ von: S[a][0], bis: S[b][1], bei });
      for (let k = a; k <= b; k++) marken.push(bei + S[k][0] - S[a][0] - start);
      dauer = bei + S[b][1] - S[a][0] - start + 0.45;
    }
    const texte = s.mitte.texte.map((t, k, alle) => t.satz == null ? t : ({
      zeilen: t.zeilen, y: t.y, von: t.satz === 0 ? (i ? -LANDUNG + 0.1 : 0.3) : marken[t.satz] + (t.nach || 0),
      bis: alle[k + 1] ? marken[alle[k + 1].satz] + (alle[k + 1].nach || 0) - 0.03 : dauer - 0.2 }));
    const r = { ...s, i, tack, start, dauer, ende: start + dauer, marken, texte };
    tack = r.ende + SPRUNG; return r;
  });
  const e0 = stationen.at(-1).ende; let schubs = 3.2, ja = 1.45, nein = 1.7, frage = 1.1;
  if (sp?.ende) {
    const [a, b] = sp.ende, bei = 1.05; clips.push({ von: S[a][0], bis: S[b][1], bei: e0 + bei });
    const m = (k) => bei + S[k][0] - S[a][0]; frage = bei; ja = m(sp.ja) + 0.25; nein = m(sp.nein) + 0.25; schubs = Math.max(3.2, bei + S[b][1] - S[a][0] + 0.25);
  }
  return { stationen, e0, schubs, ja, nein, frage, D: Math.round((e0 + schubs + 1.8) * 30) / 30, clips };
}
