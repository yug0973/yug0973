"""Sets the README's words in the same typeface as the pictures, as crisp SVG outlines.

    pip install fonttools && python art/words.py
"""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
THEMES = {"dark": {"ink": "#f0f6fc", "soft": "#a9b6cc", "gold": "#ffd27a", "line": "#7486b0"},
          "light": {"ink": "#1f2328", "soft": "#4a5568", "gold": "#a85f0c", "line": "#7d8dad"}}
FONTS = {w: TTFont(HERE / f) for w, f in (("bold", "font.ttf"), ("medium", "font-medium.ttf"))}
WIDTH = {"": 680, "-small": 320}

HEADINGS = {"projects": "Projects", "skills": "Skills", "commits": "Commits", "hello": "Say hello"}
PROJECTS = {
    "analytics": ("Analytics Engine", "Events stream through Kafka into PostgreSQL and Redis. A React dashboard shows live metrics and alerts."),
    "sentinel": ("Sentinel", "Watches websites and APIs, tells you when one goes down, and publishes a status page."),
    "autosp": ("AUTOSP", "A team security platform. I built its dashboard, GitHub sign-in and landing page."),
    "smartdemand": ("SmartDemand", "Forecasts demand from a sales CSV and splits it into a production plan."),
    "expenses": ("Expense Tracker", "A Flutter app that works out how much you can really spend today."),
}


def line(text, x, y, size, weight):
    """One line of text as an SVG outline, so it looks the same on every computer."""
    font = FONTS[weight]
    glyphs, names, scale = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for letter in text:
        glyph = glyphs[names[ord(letter)]]
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += glyph.width * scale
    return pen.getCommands(), x


def wrap(text, limit):
    rows = [""]
    for word in text.split():
        if len(rows[-1]) + len(word) + 1 > limit and rows[-1]:
            rows.append("")
        rows[-1] = f"{rows[-1]} {word}".strip()
    return rows


def write(name, width, height, draw):
    for theme, colour in THEMES.items():
        body = "".join(draw(colour))
        (ASSETS / f"{name}-{theme}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{body}</svg>\n')


def heading(text, width):
    """A gold title with a trail of dots to a star, like the links between the skills."""
    def draw(colour):
        path, end = line(text, 0, 30, 24, "bold")
        yield f'<path fill="{colour["gold"]}" d="{path}"/>'
        x, stop = end + 18, width - 26
        count = int((stop - x) / 11)
        for i in range(count):
            yield f'<circle cx="{x + i * 11:.0f}" cy="23" r="1.5" fill="{colour["line"]}" opacity="{.95 - .65 * i / count:.2f}"/>'
        star, _ = line("*", width - 17, 30.5, 26, "bold")
        yield f'<path fill="{colour["gold"]}" d="{star}"/>'
    return draw


def underline(x0, x1, y, colour):
    return "".join(f'<circle cx="{x:.1f}" cy="{y}" r="1.1" fill="{colour}"/>' for x in
                   [x0 + 2 + i * 5.5 for i in range(int((x1 - x0 - 2) / 5.5) + 1)])


def project(title, text, top, limit, big=21, size=14, step=23):
    rows = wrap(text, limit)

    def draw(colour):
        path, end = line(title, 0, top + 20, big, "bold")
        yield f'<path fill="{colour["ink"]}" d="{path}"/>' + underline(0, end, top + 30, colour["gold"])
        for i, row in enumerate(rows):
            yield f'<path fill="{colour["soft"]}" d="{line(row, 0, top + 60 + i * step, size, "medium")[0]}"/>'
    return top + 60 + (len(rows) - 1) * step + 12, draw


for key, text in HEADINGS.items():
    for suffix, width in WIDTH.items():
        write(f"title-{key}{suffix}", width, 44, heading(text, width))
for key, (title, text) in PROJECTS.items():
    beside = key != "analytics"
    for suffix, width, top, limit in (("", 270 if beside else 640, 48 if beside else 8, 32 if beside else 74),
                                      ("-small", 320, 8, 37)):
        height, draw = project(title, text, top, limit)
        write(f"about-{key}{suffix}", width, height, draw)
    if beside:  # a slim column for medium windows
        height, draw = project(title, text, 10, 20, 17.5, 13.5, 21)
        write(f"about-{key}-mid", 166, height, draw)


def live(colour):
    path, end = line("See it live", 0, 16, 14, "bold")
    yield f'<path fill="{colour["gold"]}" d="{path}"/>' + underline(0, end, 24, colour["gold"])


write("live", 110, 34, live)
