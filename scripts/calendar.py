"""Draws assets/sheet-calendar.svg: the last year of contributions as a plate
in the specimen sheet, with a reading beam that passes over it.

Standard library only, so the daily GitHub Action needs no setup. The type
and the chrome star come pre-drawn from scripts/sheet-parts.json, which
scripts/build.py writes.

    GITHUB_TOKEN=... python scripts/calendar.py [--user yug0973] [--data days.json]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = json.loads((ROOT / "scripts" / "sheet-parts.json").read_text(encoding="utf-8"))
WHITE, SOFT, DIM = "#f2f3f5", "#a3a8b0", "#6d727a"
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
FILL = ["#0b0c0d", "#3a3d42", "#737983", "#bcc1c8", "#ffffff"]
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""


def fetch(user: str) -> dict:
    token = os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-calendar"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def text(s, size, x, y, fill=DIM, anchor="start", ls=1.6):
    k = size / PARTS["upm"]
    step = PARTS["advance"] * k + ls
    w = step * len(s) - ls
    x -= {"middle": w / 2, "end": w}.get(anchor, 0)
    glyphs = "".join(
        f'<path transform="translate({i * step / k:.0f} 0)" d="{PARTS["glyphs"].get(c, "")}"/>'
        for i, c in enumerate(s.upper()) if PARTS["glyphs"].get(c)
    )
    return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})">{glyphs}</g>'


def reg(x, y, s=7):
    return (f'<path d="M{x - s} {y}H{x + s}M{x} {y - s}V{y + s}" stroke="#fff" stroke-width=".7" opacity=".5"/>'
            f'<circle cx="{x}" cy="{y}" r="{s * .45:.1f}" fill="none" stroke="#fff" stroke-width=".7" opacity=".5"/>')


def streaks(days):
    counts = [d["contributionCount"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current, i = 0, len(counts) - 1
    if i >= 0 and counts[i] == 0:  # today is not over yet
        i -= 1
    while i >= 0 and counts[i]:
        current, i = current + 1, i - 1
    return current, longest


def draw(cal: dict) -> str:
    W, H = 1200, 340
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    total = cal["totalContributions"]
    current, longest = streaks(days)
    peak = max(days, key=lambda d: d["contributionCount"])

    x0, y0, step, size = 150, 130, 18, 14
    T, travel = 8.0, .62  # the beam crosses in the first 62% of each 8 s cycle
    span = len(weeks) * step

    b = [reg(32, 32), reg(W - 32, 32), reg(32, H - 32), reg(W - 32, H - 32)]
    b.append(text("FIG. 04 — CONTRIBUTIONS", 11.5, 64, 64))
    b.append(text(f"{total} IN THE LAST YEAR", 11.5, 1136, 64, SOFT, "end"))
    b.append(f'<rect x="64" y="82" width="1072" height=".8" fill="#fff" opacity=".2"/>')
    for i in range(25):
        b.append(f'<rect x="{64 + 1072 * i / 24 - .4:.1f}" y="79" width=".8" height="6.8" fill="#fff" opacity=".3"/>')

    for r, name in ((1, "MON"), (3, "WED"), (5, "FRI")):
        b.append(text(name, 10, 64, y0 + r * step + 11, DIM, ls=1.2))
    last_month, last_col = None, -9
    for c, w in enumerate(weeks):
        first = dt.date.fromisoformat(w["contributionDays"][0]["date"])
        if first.month != last_month:
            if c - last_col >= 3 and c < len(weeks) - 1:
                b.append(text(first.strftime("%b"), 10, x0 + c * step, y0 - 12, DIM, ls=1.2))
                last_col = c
            last_month = first.month

    cells, flashes = [], []
    for c, w in enumerate(weeks):
        col = []
        x = x0 + c * step
        delay = (x - x0 + size / 2) / span * travel * T
        for d in w["contributionDays"]:
            r = dt.date.fromisoformat(d["date"]).isoweekday() % 7
            y = y0 + r * step
            lv = LEVEL.get(d["contributionLevel"], 0)
            stroke = ' stroke="#1f2124" stroke-width=".8"' if lv == 0 else ""
            col.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="1.5" fill="{FILL[lv]}"{stroke}/>')
            cls = "ping" if lv else "pingdim"
            flashes.append(f'<rect class="{cls}" style="animation-delay:{delay:.2f}s" x="{x - 1}" y="{y - 1}" width="{size + 2}" height="{size + 2}" rx="2" fill="#fff"/>')
        cells.append(f'<g class="fade" style="animation-delay:{c * .018:.2f}s;animation-duration:.9s">{"".join(col)}</g>')
    b += cells + flashes
    b.append(f'<g class="beam"><rect x="{x0 - 60}" y="{y0 - 6}" width="60" height="{7 * step + 8}" fill="url(#cbeam)"/>'
             f'<rect x="{x0 - 1}" y="{y0 - 10}" width="1" height="{7 * step + 16}" fill="#fff" opacity=".9"/></g>')

    # the best day carries the star
    pc = next(i for i, w in enumerate(weeks) if peak in w["contributionDays"])
    px = x0 + pc * step + size / 2
    py = y0 + (dt.date.fromisoformat(peak["date"]).isoweekday() % 7) * step + size / 2
    sd, sb = PARTS["star"]
    b.append(f'<g transform="translate({px:.1f} {py:.1f})"><g class="spin" style="animation-duration:30s">{sb}</g></g>')

    yb = 300
    b.append(f'<rect x="64" y="{yb - 26}" width="1072" height=".8" fill="#fff" opacity=".12"/>')
    peak_day = dt.date.fromisoformat(peak["date"]).strftime("%b %d").upper()
    def n_days(n):
        return f"{n} DAY" if n == 1 else f"{n} DAYS"

    stats = [("CURRENT STREAK", n_days(current)), ("LONGEST STREAK", n_days(longest)),
             ("PEAK", f"{peak['contributionCount']} ON {peak_day}")]
    x = 64
    for label, value in stats:
        b.append(text(label, 10, x, yb, DIM, ls=1.4) + text(value, 12, x, yb + 20, WHITE, ls=1.4))
        x += 230
    lx = 1136 - 40 - 5 * 18
    b.append(text("LESS", 10, lx - 8, yb + 14, DIM, "end", 1.2) + text("MORE", 10, 1136, yb + 14, DIM, "end", 1.2))
    for i, col in enumerate(FILL):
        stroke = ' stroke="#1f2124" stroke-width=".8"' if i == 0 else ""
        b.append(f'<rect x="{lx + i * 18}" y="{yb + 3}" width="14" height="14" rx="1.5" fill="{col}"{stroke}/>')

    rnd, sky = random.Random(4), []
    for _ in range(40):
        sx, sy = rnd.uniform(0, W), rnd.uniform(0, H)
        if 50 < sx < 1150 and 40 < sy < 330:
            continue
        sky.append(f'<circle class="tw" style="animation-duration:{rnd.uniform(2.5, 6):.1f}s;animation-delay:{-rnd.uniform(0, 6):.1f}s" '
                   f'cx="{sx:.1f}" cy="{sy:.1f}" r="{rnd.choice([.4, .5, .7])}" fill="#fff"/>')

    css = (PARTS["motion"].replace("@media", f"""
@keyframes beam{{0%{{transform:translateX(0);opacity:1}}{travel * 100:.0f}%{{transform:translateX({span + 60}px);opacity:1}}{travel * 100 + 1:.0f}%,100%{{transform:translateX({span + 60}px);opacity:0}}}}
.beam{{animation:beam {T}s linear infinite}}
@keyframes ping{{0%{{opacity:0}}2%{{opacity:.85}}14%,100%{{opacity:0}}}}
@keyframes pingdim{{0%{{opacity:0}}2%{{opacity:.14}}10%,100%{{opacity:0}}}}
.ping{{opacity:0;animation:ping {T}s linear infinite}}
.pingdim{{opacity:0;animation:pingdim {T}s linear infinite}}
@media""", 1))
    defs = (sd + '<linearGradient id="cbeam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity=".22"/></linearGradient>')
    desc = (f"{total} contributions in the last year. Current streak {current} days, longest {longest} days, "
            f"best day {peak['contributionCount']} on {peak['date']}.")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">'
            f'<title id="t">Contributions</title><desc id="d">{desc}</desc>\n<style>{css}</style>\n<defs>{defs}</defs>\n'
            f'<rect width="{W}" height="{H}" fill="#000"/>\n{"".join(sky)}\n' + "\n".join(b) + "\n</svg>\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="yug0973")
    ap.add_argument("--data", help="a saved contributionCalendar JSON, instead of asking GitHub")
    a = ap.parse_args()
    cal = json.loads(Path(a.data).read_text()) if a.data else fetch(a.user)
    out = ROOT / "assets" / "sheet-calendar.svg"
    out.write_text(draw(cal), encoding="utf-8")
    print(f"{out.name}: {cal['totalContributions']} contributions, {out.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
