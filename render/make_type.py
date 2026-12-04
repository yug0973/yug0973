"""Writes render/type.svg: words as outlines (Bahnschrift), for the 3D letters.

    python render/make_type.py

The renders extrude these paths; the font itself is never shipped.
"""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONT = Path("C:/Windows/Fonts/bahnschrift.ttf")
WORDS = {"yug": ("YUG", {"wght": 600, "wdth": 100}, 40)}


def outline(text, axes, ls):
    font = instantiateVariableFont(TTFont(FONT), axes)
    glyphs, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
    pen = SVGPathPen(glyphs)
    x = 0
    for c in text:
        g = cmap[ord(c)]
        glyphs[g].draw(TransformPen(pen, (1, 0, 0, -1, x, 0)))   # SVG y points down
        x += hmtx[g][0] + ls
    return pen.getCommands(), x - ls, font["head"].unitsPerEm


def main():
    parts = []
    for key, (text, axes, ls) in WORDS.items():
        d, w, upm = outline(text, axes, ls)
        parts.append(f'<path id="{key}" data-width="{w}" data-upm="{upm}" d="{d}"/>')
    out = Path(__file__).with_name("type.svg")
    out.write_text('<svg xmlns="http://www.w3.org/2000/svg">' + "".join(parts) + "</svg>\n", encoding="utf-8")
    print(out.name, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
