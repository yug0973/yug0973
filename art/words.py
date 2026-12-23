"""Sets the README's words in Jersey 10, a pixel typeface, as crisp SVG outlines.

    Sizes are multiples of 10 so every pixel of the letters stays square.

    pip install fonttools && python art/words.py
"""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
THEMES = {"dark": {"ink": "#f0f6fc", "soft": "#b7c4dc", "gold": "#ffd27a", "line": "#7486b0"},
          "light": {"ink": "#1f2328", "soft": "#4a5568", "gold": "#a85f0c", "line": "#7d8dad"}}
FONT = TTFont(HERE / "pixel.ttf")
GLYPHS, NAMES = FONT.getGlyphSet(), FONT.getBestCmap()
WIDTH = {"": 680, "-small": 320}

HEADINGS = {"projects": "Projects", "skills": "Skills", "commits": "Commits", "hello": "Say hello"}
PROJECTS = {
    "analytics": ("Analytics Engine", "Events stream through Kafka into PostgreSQL and Redis. A React dashboard shows live metrics and alerts."),
    "sentinel": ("Sentinel", "Watches websites and APIs, tells you when one goes down, and publishes a status page."),
    "autosp": ("AUTOSP", "A team security platform. I built its dashboard, GitHub sign-in and landing page."),
    "smartdemand": ("SmartDemand", "Forecasts demand from a sales CSV and splits it into a production plan."),
    "expenses": ("Expense Tracker", "A Flutter app that works out how much you can really spend today."),
}


def line(text, x, y, size):
    """One line of text as an SVG outline, so it looks the same on every computer."""
    scale = size / FONT["head"].unitsPerEm
    pen = SVGPathPen(GLYPHS, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for letter in text:
        glyph = GLYPHS[NAMES[ord(letter)]]
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += glyph.width * scale
    return pen.getCommands(), x


def wrap(text, width, size):
    rows = [""]
    for word in text.split():
        longer = f"{rows[-1]} {word}".strip()
        if rows[-1] and line(longer, 0, 0, size)[1] > width:
            rows.append(word)
        else:
            rows[-1] = longer
    return rows


def write(name, width, height, draw):
    for theme, colour in THEMES.items():
        body = "".join(draw(colour))
        (ASSETS / f"{name}-{theme}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{body}</svg>\n')


def squares(x0, x1, y, size, gap, colour, fade=False):
    count = int((x1 - x0) / gap)
    return "".join(f'<rect x="{x0 + i * gap:.0f}" y="{y}" width="{size}" height="{size}" fill="{colour}"'
                   + (f' opacity="{1 - .75 * i / count:.2f}"' if fade else "") + "/>" for i in range(count))


def heading(text, width):
    """A gold title with a trail of pixels running to a pixel star."""
    def draw(colour):
        path, end = line(text, 0, 33, 40)
        yield f'<path fill="{colour["gold"]}" d="{path}"/>' + squares(end + 18, width - 34, 22, 4, 12, colour["line"], True)
        star = ["...#...", "...#...", "..###..", "#######", "..###..", "...#...", "...#..."]
        yield "".join(f'<rect x="{width - 27 + a * 3}" y="{13 + b * 3}" width="3" height="3" fill="{colour["gold"]}"/>'
                      for b, row in enumerate(star) for a, dot in enumerate(row) if dot == "#")
    return draw


def project(title, text, top, width, big=30):
    rows = wrap(text, width, 20)

    def draw(colour):
        path, end = line(title, 0, top + 24, big)
        yield f'<path fill="{colour["ink"]}" d="{path}"/>' + squares(0, end, top + 32, 3, 6, colour["gold"])
        for i, row in enumerate(rows):
            yield f'<path fill="{colour["soft"]}" d="{line(row, 0, top + 62 + i * 24, 20)[0]}"/>'
    return top + 62 + (len(rows) - 1) * 24 + 12, draw


for key, text in HEADINGS.items():
    for suffix, width in WIDTH.items():
        write(f"title-{key}{suffix}", width, 46, heading(text, width))
for key, (title, text) in PROJECTS.items():
    beside = key != "analytics"
    for suffix, width, top in (("", 270 if beside else 640, 44 if beside else 8), ("-small", 320, 8)):
        height, draw = project(title, text, top, width)
        write(f"about-{key}{suffix}", width, height, draw)
    if beside:  # a slim column for medium windows
        height, draw = project(title, text, 10, 166)
        write(f"about-{key}-mid", 166, height, draw)


def live(colour):
    path, end = line("See it live", 0, 17, 20)
    yield f'<path fill="{colour["gold"]}" d="{path}"/>' + squares(0, end, 24, 3, 6, colour["gold"])


write("live", 110, 34, live)


def contact(word, address):
    def draw(colour):
        path, end = line(word, 0, 36, 50)
        yield f'<path fill="{colour["gold"]}" d="{path}"/>'
        path, end = line(address, 0, 68, 20)
        yield f'<path fill="{colour["ink"]}" d="{path}"/>' + squares(0, end, 76, 3, 6, colour["gold"])
    return draw


write("email", 270, 90, contact("Email", "yugbrahmbhatt000@gmail.com"))
write("linkedin", 270, 90, contact("LinkedIn", "yug-brahmbhatt"))
