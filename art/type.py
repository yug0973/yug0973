"""Shared drawing kit for the typed pictures: calendar, skills and links."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
FONT = str(HERE / "font.ttf")

PALETTE = {
    "dark": {"ink": "f0f6fc", "soft": "9aa7bd", "faint": "46557a", "line": "7486b0",
             "levels": ["46557a", "7f9fd0", "a9cdf3", "f0f7ff", "ffd27a"], "gold": "ffd27a"},
    "light": {"ink": "1f2328", "soft": "59636e", "faint": "b3bdd0", "line": "7d8dad",
              "levels": ["b3bdd0", "6f8fbd", "2f5688", "0a1f42", "b86e10"], "gold": "a85f0c"},
}


def rgb(code):
    return tuple(int(code[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def font(size):
    return ImageFont.truetype(FONT, size)


def label(size):
    """The pixel typeface used for every word a person reads."""
    return ImageFont.truetype(str(HERE / "pixel.ttf"), size)


def tidy(image):
    """Fewer transparency steps: the same look at a much smaller file size."""
    px = np.array(image)
    px[..., 3] = np.round(px[..., 3] / 255 * 7) * 255 / 7
    px[px[..., 3] == 0] = 0
    return Image.fromarray(px)


def save(frames, name, ms, still=0):
    ASSETS.mkdir(exist_ok=True)
    frames = [tidy(f) for f in frames]
    path = ASSETS / f"{name}.webp"
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=ms, loop=0,
                   lossless=True, quality=60, method=4, minimize_size=True)
    frames[still].save(ASSETS / f"{name}.png", optimize=True)
    print(f"{path.name}: {path.stat().st_size / 1e6:.2f} MB, {len(frames)} frames")


def canvas(w, h):
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return image, ImageDraw.Draw(image)
