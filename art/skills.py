"""Draws the skills as five constellations.   python art/skills.py"""
import math
import random

from type import PALETTE, canvas, font, label as pixel, mix, rgb, save

# name: (stars as x, y, label side), lines between stars. Boxes are 100 x 100.
SKY = {
    "Interface": ([("HTML", 4, 62, "b"), ("CSS", 22, 36, "t"), ("JavaScript", 38, 60, "b"), ("TypeScript", 55, 30, "t"),
                   ("React", 70, 54, "b"), ("Next.js", 88, 30, "t"), ("Tailwind", 86, 86, "b")],
                  [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (4, 6)]),
    "Systems": ([("Node.js", 10, 34, "t"), ("Express", 8, 78, "b"), ("Python", 44, 24, "t"), ("FastAPI", 36, 62, "b"),
                 ("Prisma", 68, 90, "b"), ("Socket.IO", 70, 50, "r"), ("Kafka", 90, 14, "t")],
                [(0, 1), (0, 2), (2, 3), (3, 4), (3, 5), (5, 6)]),
    "Data and AI": ([("PostgreSQL", 14, 30, "t"), ("Redis", 32, 62, "r"), ("SQLite", 20, 88, "b"), ("pandas", 56, 44, "t"),
                     ("NumPy", 66, 80, "b"), ("LLM APIs", 86, 28, "t")],
                    [(0, 1), (1, 2), (1, 3), (3, 4), (3, 5)]),
    "3D and mobile": ([("Three.js", 10, 40, "t"), ("React Three Fiber", 38, 74, "b"), ("Flutter", 62, 36, "t"), ("Dart", 88, 64, "b")],
                      [(0, 1), (1, 2), (2, 3)]),
    "Tooling": ([("Git", 6, 60, "b"), ("GitHub Actions", 26, 30, "t"), ("Docker", 46, 66, "b"), ("Playwright", 64, 32, "t"),
                 ("Vite", 80, 70, "b"), ("Vitest", 94, 40, "t")],
                [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]),
}
FRAMES, MS = 64, 110


def draw(name, theme, width, height, boxes, px, title_px):
    colour, rng = PALETTE[theme], random.Random(11)
    text, title, dot, star = pixel(round(px * 1.5)), pixel(round(title_px * 1.65)), font(round(px * .8)), font(round(px * 1.7))
    dust = [(rng.randrange(width), rng.randrange(height), rng.choice("..·+"), rng.random()) for _ in range(width * height // 9000)]
    frames = []
    for f in range(FRAMES):
        turn = f / FRAMES
        image, pen = canvas(width, height)
        taken = []
        layers = []
        for g, (group, (stars, links)) in enumerate(SKY.items()):
            x0, y0, w, h = boxes[g]
            at = [(x0 + s[1] / 100 * w, y0 + title_px * 2.1 + s[2] / 100 * h) for s in stars]
            layers.append((group, x0, y0, stars, links, at, g))
            for (label, _, _, side), (x, y) in zip(stars, at):
                gap = px * .95
                spot, anchor = {"t": ((x, y - gap), "mb"), "b": ((x, y + gap * 1.25), "mt"),
                                "r": ((x + gap, y), "lm"), "l": ((x - gap, y), "rm")}[side]
                box = pen.textbbox(spot, label, font=text, anchor=anchor)
                if box[0] < 4 or box[2] > width - 4:
                    raise SystemExit(f"{label} runs off the {name} picture")
                if any(box[0] < c and box[2] > a and box[1] < d and box[3] > b for a, b, c, d, *_ in taken):
                    raise SystemExit(f"{label} overlaps another name on the {name} picture")
                taken.append((box[0] - 5, box[1] - 3, box[2] + 5, box[3] + 3, spot, anchor, label))
        clear = lambda x, y: not any(a < x < c and b < y < d for a, b, c, d, *_ in taken)
        if theme == "dark":
            for x, y, mark, phase in dust:
                if clear(x, y):
                    glow = .5 + .5 * math.sin(2 * math.pi * (turn + phase))
                    pen.text((x, y), mark, font=dot, fill=mix("26324d", colour["line"], glow * .8))
        for group, x0, y0, stars, links, at, g in layers:
            pen.text((x0, y0), group, font=title, fill=rgb(colour["gold"]))
            total = len(links)
            for n, (a, b) in enumerate(links):
                (xa, ya), (xb, yb) = at[a], at[b]
                length = math.hypot(xb - xa, yb - ya)
                count = max(2, int(length / (px * .62)))
                for i in range(1, count):
                    t = i / count
                    x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
                    if min(t, 1 - t) * length < px * .7 or not clear(x, y):
                        continue
                    # a point of light travels slowly along each constellation
                    away = abs(((n + t) / total - turn - g * .19 + .5) % 1 - .5)
                    pen.text((x, y), "·", font=star, anchor="mm", fill=mix(colour["line"], colour["gold"], max(0, 1 - away * 9)))
            for i, (x, y) in enumerate(at):
                glow = .5 + .5 * math.sin(2 * math.pi * (turn + i * .23 + g * .31))
                pen.text((x, y + px * .28), "*", font=star, anchor="mm", fill=mix(colour["levels"][2], colour["ink"], glow))
        for _, _, _, _, spot, anchor, label in taken:
            pen.text(spot, label, font=text, anchor=anchor, fill=rgb(colour["ink"]))
        frames.append(image)
    save(frames, f"{name}-{theme}", MS)


for theme in PALETTE:
    draw("skills", theme, 1320, 610,
         [(40, 12, 385, 190), (480, 12, 370, 190), (900, 12, 380, 190), (110, 335, 460, 190), (690, 335, 560, 190)], 22, 24)
    draw("skills-small", theme, 720, 1465,
         [(50, 10, 590, 170), (50, 310, 580, 170), (60, 610, 560, 170), (60, 910, 570, 170), (60, 1200, 570, 170)], 27, 30)
