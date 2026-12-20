"""Physik-Simulation: 16 Bundesland-Bälle in rotierenden Ringen.
Wer zuerst rausfliegt = Platz 16, wer zuletzt drin bleibt = Platz 1."""
import math, random

FPS = 30
SUB = 6
CX, CY = 540, 870
RINGS = [175, 245, 315, 385]
GAP = 0.46          # halbe Lückenbreite (rad)
BALL_R = 23
GRAV = 0.32 / SUB**2 * 1.0

LANDER = [
    # kürzel, anzeigename, streifen (oben->unten)
    ("BW", "Baden-Württ.", ["#111111", "#f5c400"]),
    ("BY", "Bayern", "BY"),
    ("BE", "Berlin", ["#ffffff", "#e30613", "#ffffff"]),
    ("BB", "Brandenburg", ["#e30613", "#ffffff"]),
    ("HB", "Bremen", ["#e30613", "#ffffff"] * 4),
    ("HH", "Hamburg", ["#e30613"]),
    ("HE", "Hessen", ["#e30613", "#ffffff"]),
    ("MV", "Meck-Pomm", ["#1f4ea3", "#ffffff", "#f5c400", "#ffffff", "#e30613"]),
    ("NI", "Niedersachsen", ["#111111", "#dd0000", "#ffce00"]),
    ("NW", "NRW", ["#2e8b3a", "#ffffff", "#e30613"]),
    ("RP", "Rheinland-Pf.", ["#111111", "#dd0000", "#ffce00"]),
    ("SL", "Saarland", ["#111111", "#dd0000", "#ffce00"]),
    ("SN", "Sachsen", ["#ffffff", "#2e8b3a"]),
    ("ST", "Sachsen-Anh.", ["#f5c400", "#111111"]),
    ("SH", "Schleswig-H.", ["#1f4ea3", "#ffffff", "#e30613"]),
    ("TH", "Thüringen", ["#ffffff", "#e30613"]),
]


def simulate(seed=1, max_s=75, speeds=(0.9, -1.25, 1.6, -2.0), tail=0):
    rnd = random.Random(seed)
    balls = []
    for i, l in enumerate(LANDER):
        while True:
            a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0, RINGS[0] - BALL_R - 4)
            x, y = CX + d * math.cos(a), CY + d * math.sin(a)
            if all((x - b["x"])**2 + (y - b["y"])**2 > (2 * BALL_R + 2)**2 for b in balls):
                break
        sp = rnd.uniform(6, 9) / SUB; va = rnd.uniform(0, 2 * math.pi)
        balls.append(dict(i=i, x=x, y=y, vx=sp * math.cos(va), vy=sp * math.sin(va),
                          lvl=0, out=False, rank=None, t_out=None))
    phase0 = [rnd.uniform(0, 2 * math.pi) for _ in RINGS]
    w = [s * 2 * math.pi / 10 / FPS for s in speeds]   # rad pro frame
    frames, events = [], []
    rank_next = len(balls)
    hits = []
    end_f = 10**9
    for f in range(int(max_s * FPS)):
        fhits = []
        for s in range(SUB):
            t = f + s / SUB
            gaps = [(phase0[k] + w[k] * t) % (2 * math.pi) for k in range(len(RINGS))]
            for b in balls:
                b["vy"] += GRAV
                b["x"] += b["vx"]; b["y"] += b["vy"]
                if b["out"]:
                    continue
                L = b["lvl"]
                R = RINGS[L]
                dx, dy = b["x"] - CX, b["y"] - CY
                d = math.hypot(dx, dy)
                if d + BALL_R > R - 5:
                    ang = math.atan2(dy, dx) % (2 * math.pi)
                    diff = abs((ang - gaps[L] + math.pi) % (2 * math.pi) - math.pi)
                    if diff < GAP - BALL_R / R * 0.6 and not b.get("winner"):
                        b["lvl"] += 1
                        if b["lvl"] == len(RINGS) and rank_next > 1:
                            b["out"] = True; b["rank"] = rank_next; b["t_out"] = f
                            events.append((f, b["i"], rank_next)); rank_next -= 1
                    else:
                        nx, ny = dx / d, dy / d
                        vn = b["vx"] * nx + b["vy"] * ny
                        if vn > 0:
                            b["vx"] -= 2 * vn * nx; b["vy"] -= 2 * vn * ny
                            # kleiner Kick, damit nichts einschläft
                            sp = math.hypot(b["vx"], b["vy"])
                            target = max(sp * 1.0, 7.5 / SUB)
                            b["vx"] *= target / sp; b["vy"] *= target / sp
                            fhits.append((b["i"], L))
                        push = d + BALL_R - (R - 5)
                        b["x"] -= nx * push; b["y"] -= ny * push
            act = [b for b in balls if not b["out"]]
            for a_i in range(len(act)):
                a = act[a_i]
                for b in act[a_i + 1:]:
                    if a["lvl"] != b["lvl"] and abs(a["lvl"] - b["lvl"]) > 0:
                        # nur Bälle im selben Ring-Zwischenraum stoßen
                        continue
                    dx, dy = b["x"] - a["x"], b["y"] - a["y"]
                    d2 = dx * dx + dy * dy
                    if d2 < (2 * BALL_R)**2 and d2 > 1e-6:
                        d = math.sqrt(d2); nx, ny = dx / d, dy / d
                        rv = (b["vx"] - a["vx"]) * nx + (b["vy"] - a["vy"]) * ny
                        if rv < 0:
                            a["vx"] += rv * nx; a["vy"] += rv * ny
                            b["vx"] -= rv * nx; b["vy"] -= rv * ny
                        ov = (2 * BALL_R - d) / 2
                        a["x"] -= nx * ov; a["y"] -= ny * ov; b["x"] += nx * ov; b["y"] += ny * ov
        gaps = [(phase0[k] + w[k] * (f + 1)) % (2 * math.pi) for k in range(len(RINGS))]
        frames.append(dict(gaps=gaps, balls=[(b["x"], b["y"], b["out"], b["rank"], b["lvl"]) for b in balls]))
        hits.append(fhits)
        if rank_next == 1 and not any(e[2] == 1 for e in events):
            last = next(b for b in balls if not b["out"])
            last["rank"] = 1; last["winner"] = True
            events.append((f, last["i"], 1)); end_f = f + tail
        if rank_next <= 1 and f >= end_f:
            break
    return frames, events, hits


if __name__ == "__main__":
    for seed in range(1, 30):
        fr, ev, _ = simulate(seed)
        t = [e[0] / FPS for e in ev]
        print(seed, f"{len(fr)/FPS:5.1f}s escaped={len(ev)} first={t[0] if t else None:.1f}",
              "winner=" + (LANDER[ev[-1][1]][1] if len(ev) == 16 else "-"))
