"""Physik-Simulation: Die Gehalts-Kugel fällt durch drehende Kosten-Hindernisse.

Alles ist deterministisch (Seed). `python3 sim.py search` probiert viele Seeds
und speichert den besten Lauf (Kugel landet in URLAUB, Rest-Geld 15–99 €,
nie unter 0, Länge passt) nach build/gehalt/run.json.
"""
import json
import math
import os
import random
import sys

W = 1080
FPS = 60
SUB = 4                      # Physik-Substeps pro Frame -> 240 Hz
DT = 1.0 / (FPS * SUB)
G = 1750.0
VMAX = 1250.0
R = 34                       # Kugelradius
START_MONEY = 2550

WALL_L, WALL_R = 52, 1028
BIN_TOP = 8700
BIN_BOT = 8970
DIV1, DIV2 = 377, 703        # Trennwände der drei Fächer
BINS = [("DISPO", WALL_L, DIV1), ("URLAUB", DIV1, DIV2), ("NUDELN", DIV2, WALL_R)]

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "..", "..", "build", "gehalt")

# Farbpalette (neon, bewusst bunt)
PAL = {
    "red": (255, 64, 96), "orange": (255, 140, 40), "yellow": (255, 214, 50),
    "green": (60, 240, 140), "teal": (40, 225, 215), "blue": (70, 150, 255),
    "purple": (170, 90, 255), "pink": (255, 80, 200), "lime": (170, 250, 60),
}


def build_level(seed):
    rng = random.Random(seed)
    J = lambda a: rng.uniform(-a, a)
    sgn = lambda: rng.choice((-1, 1))
    obs = []

    def bar(label, cost, color, cx, cy, half, omega, once=True, arms=1, thick=22, phase=None, emoji=None):
        obs.append(dict(kind="bar", label=label, cost=cost, color=color, cx=cx, cy=cy, half=half,
                        omega=omega, phase=rng.uniform(0, math.pi) if phase is None else phase,
                        arms=arms, thick=thick, once=once, emoji=emoji))

    def bump(label, cost, color, cx, cy, r, once=True, emoji=None):
        obs.append(dict(kind="bump", label=label, cost=cost, color=color, cx=cx, cy=cy, r=r,
                        once=once, emoji=emoji, spin=rng.uniform(0.6, 1.4) * sgn()))

    def slider(label, cost, color, cx, cy, half, amp, omega, once=True):
        obs.append(dict(kind="slider", label=label, cost=cost, color=color, cx=cx, cy=cy, half=half,
                        amp=amp, omega=omega, phase=rng.uniform(0, 6.28), thick=22, once=once))

    def coin(label, cost, cx, cy):
        obs.append(dict(kind="coin", label=label, cost=cost, color=PAL["green"], cx=cx, cy=cy, r=78, once=True))

    y = 520
    bar("MIETE", 1050, PAL["red"], 540 + J(40), y, 250, 1.1 * sgn(), thick=26, emoji="🏠")
    y += 600
    s = sgn()
    bar("NEBENKOSTEN", 210, PAL["orange"], 320 + J(30), y + J(40), 160, 2.0 * s)
    bar("NEBENKOSTEN", 210, PAL["orange"], 760 + J(30), y + J(40), 160, -2.0 * s)
    y += 560
    bump("STROM", 95, PAL["yellow"], 260 + J(25), y + J(30), 62, emoji="⚡")
    bump("HANDY", 45, PAL["teal"], 540 + J(25), y + 70 + J(30), 62, emoji="📱")
    bump("GEZ", 18, PAL["purple"], 820 + J(25), y + J(30), 62, emoji="📺")
    y += 600
    bar("ABOS", 13, PAL["pink"], 540 + J(60), y, 200, 2.4 * sgn(), once=False, arms=3, thick=18)
    y += 620
    bar("VERSICHERUNG", 160, PAL["blue"], 540 + J(80), y, 220, 1.5 * sgn())
    bump("LIEFERDIENST", 24, PAL["orange"], 175, y + 230 + J(40), 52, once=False, emoji="🛵")
    bump("LIEFERDIENST", 24, PAL["orange"], 905, y + 230 + J(40), 52, once=False, emoji="🛵")
    y += 560
    coin("STEUER ZURÜCK", -80, 540 + J(260), y)
    y += 470
    bar("TANKEN", 85, PAL["lime"], 540 + J(50), y, 190, 2.0 * sgn(), arms=2, thick=18, emoji="⛽")
    y += 560
    # Plinko-Feld: Kaffee to go (kleine, wiederholte Kosten)
    for row in range(3):
        n = 5 if row % 2 == 0 else 4
        for i in range(n):
            x = 540 + (i - (n - 1) / 2) * 165 + J(10)
            bump("KAFFEE", 4, PAL["teal"] if (i + row) % 2 else PAL["pink"], x, y + row * 170, 26,
                 once=False, emoji="☕")
    y += 3 * 170 + 260
    bar("WASCHMASCHINE KAPUTT", 320, PAL["yellow"], 540 + J(60), y, 230, 1.3 * sgn(), thick=24, emoji="🧺")
    y += 560
    bump("ZAHNARZT", 180, (235, 240, 255), 330 + J(60), y + J(40), 78, emoji="🦷")
    bump("GEBURTSTAG", 50, PAL["pink"], 760 + J(60), y + 120 + J(40), 66, emoji="🎂")
    y += 560
    slider("KREDIT", 199, PAL["red"], 540, y, 170, 250, 1.6 * sgn())
    y += 540
    s = sgn()
    bar("KNÖLLCHEN", 35, PAL["orange"], 330 + J(30), y, 140, 3.0 * s)
    bar("KNÖLLCHEN", 35, PAL["orange"], 750 + J(30), y + 60, 140, -3.0 * s)
    y += 560
    bar("GYM (NIE DA)", 30, PAL["purple"], 540 + J(70), y, 180, 1.8 * sgn(), arms=4, thick=16)
    y += 620
    bar("INFLATION", 20, PAL["red"], 540 + J(40), y, 260, 0.9 * sgn(), once=False, thick=20, emoji="📈")
    for o in obs:
        o["cy"] = float(o["cy"])

    # statische Wände: Seitenwände + Zickzack-Abweiser
    walls = [((WALL_L, -900), (WALL_L, BIN_BOT)), ((WALL_R, -900), (WALL_R, BIN_BOT)),
             ((WALL_L, BIN_BOT), (WALL_R, BIN_BOT)),
             ((DIV1, BIN_TOP), (DIV1, BIN_BOT)), ((DIV2, BIN_TOP), (DIV2, BIN_BOT))]
    yy, left = 760, True
    def near_wall_obstacle(y0, left_side):
        for o in obs:
            ext = o.get("half", o.get("r", 0)) + (o.get("amp") or 0)
            reach = (o["cx"] - ext) if left_side else (W - o["cx"] - ext)
            if abs(o["cy"] - y0) < 260 and reach < 330:
                return True
        return False

    while yy < BIN_TOP - 500:
        if near_wall_obstacle(yy + 60, left):
            pass
        elif left:
            walls.append(((WALL_L, yy), (WALL_L + 165, yy + 120)))
        else:
            walls.append(((WALL_R, yy), (WALL_R - 165, yy + 120)))
        left = not left
        yy += 330
    return dict(seed=seed, obstacles=obs, walls=walls)


def bar_segments(o, t):
    """Liste von (a, b, center) Segmenten eines Balken-Objekts zur Zeit t."""
    if o["kind"] == "slider":
        cx = o["cx"] + o["amp"] * math.sin(o["omega"] * t + o["phase"])
        a = ((cx - o["half"], o["cy"]), (cx + o["half"], o["cy"]))
        return [a], (cx, o["cy"])
    th = o["phase"] + o["omega"] * t
    segs = []
    for k in range(o["arms"]):
        ang = th + k * math.pi / o["arms"]
        dx, dy = math.cos(ang) * o["half"], math.sin(ang) * o["half"]
        segs.append(((o["cx"] - dx, o["cy"] - dy), (o["cx"] + dx, o["cy"] + dy)))
    return segs, (o["cx"], o["cy"])


def closest(p, a, b):
    ax, ay = a; bx, by = b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy or 1e-9
    u = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
    return ax + u * dx, ay + u * dy


def collide(px, py, vx, vy, qx, qy, rad, ux, uy, e, fr=0.04, kick=0.0):
    """Kugel gegen Punkt q (mit Oberflächen-Geschwindigkeit u). Gibt neue Werte + Aufprall zurück."""
    dx, dy = px - qx, py - qy
    d = math.hypot(dx, dy)
    if d >= R + rad or d < 1e-6:
        return None
    nx, ny = dx / d, dy / d
    px, py = qx + nx * (R + rad), qy + ny * (R + rad)
    rx, ry = vx - ux, vy - uy
    vn = rx * nx + ry * ny
    imp = 0.0
    if vn < 0:
        imp = -vn
        rx -= (1 + e) * vn * nx
        ry -= (1 + e) * vn * ny
        tx, ty = rx - (rx * nx + ry * ny) * nx, ry - (rx * nx + ry * ny) * ny
        rx -= fr * tx; ry -= fr * ty
        rx += kick * nx; ry += kick * ny
    return px, py, rx + ux, ry + uy, imp, nx, ny


def simulate(level, max_t=34.0, wobble=0.0):
    obs, walls = level["obstacles"], level["walls"]
    rng = random.Random(level["seed"] * 7 + 1)
    px, py = 540.0 + rng.uniform(-30, 30), 140.0
    vx, vy = rng.uniform(-60, 60), 0.0
    money = START_MONEY
    used = [False] * len(obs)
    last_hit = [-9.0] * len(obs)
    frames, events = [], []
    t, f = 0.0, 0
    min_money = money
    bin_name, settle, landed_f = None, 0.0, None
    stuck_y, stuck_t = py, 0.0
    max_stall = 0.0
    while t < max_t:
        for _ in range(SUB):
            vy += G * DT
            sp = math.hypot(vx, vy)
            if sp > VMAX:
                vx, vy = vx / sp * VMAX, vy / sp * VMAX
            px += vx * DT; py += vy * DT
            # Wände
            for a, b in walls:
                qx, qy = closest((px, py), a, b)
                e = 0.32 if py > BIN_TOP - 60 else 0.55
                r = collide(px, py, vx, vy, qx, qy, 8, 0, 0, e)
                if r:
                    px, py, vx, vy, imp, _, _ = r
                    if imp > 260 and py < BIN_TOP:
                        events.append(dict(f=f, type="wall", imp=imp, x=px, y=py))
            for i, o in enumerate(obs):
                if abs(o["cy"] - py) > 380:
                    continue
                hit = None
                if o["kind"] in ("bar", "slider"):
                    segs, (cx, cy) = bar_segments(o, t)
                    for a, b in segs:
                        qx, qy = closest((px, py), a, b)
                        if o["kind"] == "bar":
                            ux, uy = -o["omega"] * (qy - cy), o["omega"] * (qx - cx)
                        else:
                            ux, uy = o["amp"] * o["omega"] * math.cos(o["omega"] * t + o["phase"]), 0.0
                        r = collide(px, py, vx, vy, qx, qy, o["thick"] / 2, ux, uy, 0.62)
                        if r:
                            px, py, vx, vy, imp, nx, ny = r
                            hit = (imp, qx, qy)
                elif o["kind"] == "bump":
                    r = collide(px, py, vx, vy, o["cx"], o["cy"], o["r"], 0, 0, 0.85, kick=120)
                    if r:
                        px, py, vx, vy, imp, nx, ny = r
                        hit = (imp, o["cx"] + nx * o["r"], o["cy"] + ny * o["r"])
                elif o["kind"] == "coin":
                    if not used[i] and math.hypot(px - o["cx"], py - o["cy"]) < R + o["r"]:
                        hit = (999, o["cx"], o["cy"])
                if hit and hit[0] > 90 and t - last_hit[i] > 0.35:
                    last_hit[i] = t
                    charge = 0
                    if not (o["once"] and used[i]):
                        charge = o["cost"]
                        used[i] = True
                    money -= charge
                    min_money = min(min_money, money)
                    events.append(dict(f=f, type="hit", obj=i, cost=charge, imp=hit[0],
                                       x=hit[1], y=hit[2], money=money))
            t += DT
        frames.append((round(px, 2), round(py, 2), round(vx, 1), round(vy, 1), money))
        f += 1
        # Landung im Fach?
        if py > BIN_TOP + R and bin_name is None:
            for name, x0, x1 in BINS:
                if x0 < px < x1:
                    bin_name, landed_f = name, f
                    events.append(dict(f=f, type="land", bin=name, x=px, y=py))
        if bin_name:
            settle += 1.0 / FPS
            if settle > 1.4:
                break
        # festgeklemmt?
        if py > stuck_y + 40:
            stuck_y, stuck_t = py, 0.0
        else:
            stuck_t += 1.0 / FPS
            if not bin_name:
                max_stall = max(max_stall, stuck_t)
            if stuck_t > 4.0:
                return dict(ok=False, reason="stuck", at=(round(px), round(py)), t=round(t, 1))
    return dict(ok=bin_name is not None, bin=bin_name, money=money, min_money=min_money,
                frames=frames, events=events, landed_f=landed_f, seed=level["seed"], max_stall=max_stall,
                hits=sum(1 for e in events if e["type"] == "hit" and e["cost"]))


def score(res):
    if not res.get("ok") or res["bin"] != "URLAUB":
        return None
    if not (15 <= res["money"] <= 99) or res["min_money"] < res["money"]:
        return None
    dur = res["landed_f"] / FPS
    if res["max_stall"] > 1.3:
        return None
    if not (20 <= dur <= 27):
        return None
    ev = res["events"]
    bonus = any(e["type"] == "hit" and e["cost"] < 0 for e in ev)
    first = next((e["f"] for e in ev if e["type"] == "hit" and e["cost"]), 999)
    # Wunsch: Bonus erwischt, viele Treffer, erster Treffer schnell (Hook!), Zielwert nahe 50 €
    return (2 if bonus else 0) + res["hits"] * 0.08 - abs(res["money"] - 50) / 60 - first / 60 * 0.8


def _run(seed):
    res = simulate(build_level(seed))
    s = score(res)
    return seed, s, res.get("bin"), res.get("money"), (res.get("landed_f") or 0) / FPS


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "search":
        from multiprocessing import Pool
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 400
        with Pool() as pool:
            out = pool.map(_run, range(n))
        good = sorted([o for o in out if o[1] is not None], key=lambda o: -o[1])
        from collections import Counter
        print("bins:", Counter(o[2] for o in out))
        print("money/dur sample:", [(o[3], round(o[4], 1)) for o in out[:15]])
        print("good:", good[:10])
        if good:
            seed = good[0][0]
            res = simulate(build_level(seed))
            os.makedirs(BUILD, exist_ok=True)
            with open(os.path.join(BUILD, "run.json"), "w") as fh:
                json.dump(dict(level=build_level(seed), run=res), fh)
            print("saved seed", seed, res["money"], res["landed_f"] / FPS, "hits", res["hits"])
    elif len(sys.argv) > 2 and sys.argv[1] == "save":
        seed = int(sys.argv[2])
        res = simulate(build_level(seed))
        os.makedirs(BUILD, exist_ok=True)
        with open(os.path.join(BUILD, "run.json"), "w") as fh:
            json.dump(dict(level=build_level(seed), run=res), fh)
        print("saved seed", seed, res["bin"], res["money"], res["landed_f"] / FPS, "hits", res["hits"])
    else:
        seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
        res = simulate(build_level(seed))
        print({k: v for k, v in res.items() if k not in ("frames", "events")})
