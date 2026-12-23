"""Draws the last year of commits as a calm, typed sea. One character is one day.

    GITHUB_TOKEN=... python art/commits.py yug0973     live numbers (used by the GitHub Action)
    python art/commits.py --file days.json             a saved copy
"""
import json
import math
import os
import sys
import urllib.request
from datetime import date

from type import PALETTE, canvas, font, label, rgb, save

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionLevel}}}}}}"""
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
MARK = "·+x#@"
FRAMES, MS = 60, 100


def fetch(login):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
                 "Content-Type": "application/json", "User-Agent": "typed-calendar"})
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if body.get("errors"):
        raise SystemExit(f"GitHub refused the query: {body['errors']}")
    year = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [[d["date"], LEVEL[d["contributionLevel"]]] for w in year["weeks"] for d in w["contributionDays"]]
    return {"total": year["totalContributions"], "days": days}


def weeks_of(days):
    first = date.fromisoformat(days[0][0])
    offset = (first.weekday() + 1) % 7
    weeks = {}
    for day, level in days:
        d = date.fromisoformat(day)
        n = (d - first).days + offset
        weeks.setdefault(n // 7, {})[n % 7] = (d, level)
    return [weeks[k] for k in sorted(weeks)]


def draw(data, name, theme, width, last, step, title_px, label_px, title):
    colour = PALETTE[theme]
    weeks = weeks_of(data["days"])[-last:]
    left = (width - len(weeks) * step) // 2
    top = title_px + label_px + 58
    height = top + 7 * step + 22
    big, small, mark = label(round(title_px * 1.5)), label(round(label_px * 1.4)), font(round(step * .92))
    frames = []
    for f in range(FRAMES):
        turn = 2 * math.pi * f / FRAMES
        image, pen = canvas(width, height)
        pen.text((left, 8), title.format(data["total"]), font=big, fill=rgb(colour["ink"]))
        shown, free = None, -1
        for i, week in enumerate(weeks):
            x = left + i * step
            month = min(d for d, _ in week.values()).strftime("%b")
            if month != shown:
                # a first month of only a week or two gives its place to the next one
                later = [min(d for d, _ in w.values()).strftime("%b") for w in weeks[i + 1:i + 3]]
                if x >= free and i < len(weeks) - 2 and (i or later == [month] * 2):
                    pen.text((x, title_px + 30), month, font=small, fill=rgb(colour["soft"]))
                    free = x + pen.textlength(month + "  ", font=small)
                shown = month
            for row, (_, level) in week.items():
                # one slow swell crosses the year, and busy days ride higher on it
                lift = math.sin(turn - i * .23 - row * .34) * step * (.07 + .035 * level)
                pen.text((x + step / 2, top + row * step + step / 2 + lift), MARK[level], font=mark,
                         fill=rgb(colour["levels"][level]), anchor="mm")
        frames.append(image)
    save(frames, f"{name}-{theme}", MS)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--file":
        data = json.load(open(sys.argv[2], encoding="utf-8"))
    else:
        data = fetch(sys.argv[1] if len(sys.argv) > 1 else "yug0973")
    for theme in PALETTE:
        draw(data, "calendar", theme, 1320, 53, 24, 28, 20, "{} contributions in the last year")
        draw(data, "calendar-small", theme, 720, 26, 27, 27, 26, "{} in the last year, latest 6 months shown")


if __name__ == "__main__":
    main()
