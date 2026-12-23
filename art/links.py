"""Draws the two contact links. Each big word is typed out of the address it opens.   python art/links.py"""
import math

import numpy as np
from PIL import Image, ImageDraw

from type import PALETTE, canvas, font, mix, save

CELL_W, CELL_H, COLS, ROWS = 8, 13, 104, 15
FRAMES, MS = 60, 100
WORDS = (("email", "Email", "yugbrahmbhatt000@gmail.com "),
         ("linkedin", "LinkedIn", "linkedin.com/in/yug-brahmbhatt-b866bb285 "))


def coverage(word):
    """How much of each character cell the big word covers. Both words share one letter height."""
    scale = 4
    w, h = COLS * CELL_W * scale, ROWS * CELL_H * scale
    size = 10
    while font(size + 4).getlength(WORDS[1][1]) < w * .97:
        size += 4
    image = Image.new("L", (w, h), 0)
    ImageDraw.Draw(image).text((0, h / 2), word, font=font(size), fill=255, anchor="lm", stroke_width=size // 60, stroke_fill=255)
    return np.array(image.resize((COLS, ROWS), Image.BOX), float) / 255


for name, word, address in WORDS:
    cover = coverage(word)
    for theme, colour in PALETTE.items():
        glyph = font(13)
        frames = []
        for f in range(FRAMES):
            image, pen = canvas(COLS * CELL_W, ROWS * CELL_H)
            n = 0
            for r in range(ROWS):
                for c in range(COLS):
                    if cover[r, c] < .42:
                        continue
                    mark = address[n % len(address)]
                    n += 1
                    if mark == " ":
                        mark = "*"
                    # a slow band of light crosses the word
                    away = abs(((c + r * 1.6) / (COLS + 24) - f / FRAMES + .5) % 1 - .5)
                    light = math.exp(-(away * 7) ** 2)
                    pen.text((c * CELL_W + 4, r * CELL_H + 6.5), mark, font=glyph, anchor="mm",
                             fill=mix(colour["levels"][2], colour["gold"], light))
            frames.append(image)
        save(frames, f"{name}-{theme}", MS)
