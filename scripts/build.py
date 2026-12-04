"""Builds the profile's drawn images (assets/sheet-*.svg): the arsenal (skills) sheet, dark and light.

One sculpted chrome star on black, annotated like a lab plate. The type is
plain white; chrome is kept for the object. Nothing moves. Every word is
drawn as an outline, so it looks the same whatever fonts a visitor has.

    python scripts/build.py
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONTS = Path("C:/Windows/Fonts")
OUT = Path(__file__).resolve().parent.parent / "assets"

WHITE, SOFT, DIM, FAINT = "#f2f3f5", "#a3a8b0", "#6d727a", "#3a3d42"
LIME = "#c8ff2e"  # one live signal, used once


class Face:
    def __init__(self, path: Path, axes: dict | None = None):
        font = TTFont(path)
        if axes:
            font = instantiateVariableFont(font, axes)
        self.glyphs = font.getGlyphSet()
        self.cmap = font.getBestCmap()
        self.upm = font["head"].unitsPerEm
        self.hmtx = font["hmtx"]

    def _g(self, c):
        return self.cmap.get(ord(c), self.cmap[32])

    def width(self, s, size, ls=0.0):
        k = size / self.upm
        return sum(self.hmtx[self._g(c)][0] for c in s) * k + ls * max(len(s) - 1, 0)

    def path(self, s, size, x, y, anchor="start", ls=0.0):
        k = size / self.upm
        w = self.width(s, size, ls)
        x -= {"middle": w / 2, "end": w}.get(anchor, 0)
        pen = SVGPathPen(self.glyphs, lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in s:
            g = self._g(c)
            self.glyphs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += self.hmtx[g][0] * k + ls
        return pen.getCommands()


THIN = Face(FONTS / "bahnschrift.ttf", {"wght": 300, "wdth": 100})
BOLD = Face(FONTS / "bahnschrift.ttf", {"wght": 600, "wdth": 100})
COND = Face(FONTS / "bahnschrift.ttf", {"wght": 600, "wdth": 75})
MONO = Face(FONTS / "CascadiaMono.ttf")


def t(face, s, size, x, y, fill, anchor="start", ls=0.0, extra=""):
    return f'<path d="{face.path(s, size, x, y, anchor, ls)}" fill="{fill}" {extra}/>'


def mono(s, x, y, fill=DIM, anchor="start", size=11.5, ls=1.6):
    return t(MONO, s, size, x, y, fill, anchor, ls)


MOTION = """
@keyframes tw{0%,100%{opacity:.12}50%{opacity:1}}
.tw{animation:tw 4s ease-in-out infinite both}
@keyframes rise{from{opacity:0;transform:translateY(14px)}}
.rise{animation:rise 1.3s cubic-bezier(.2,.7,.2,1) both}
@keyframes fade{from{opacity:0}}
.fade{animation:fade 1.6s ease both}
@keyframes draw{from{stroke-dashoffset:400}}
.draw{stroke-dasharray:400;animation:draw 1.6s cubic-bezier(.6,0,.2,1) both}
@keyframes drawl{from{stroke-dashoffset:1100}}
.drawl{stroke-dasharray:1100;animation:drawl 2.2s cubic-bezier(.6,0,.2,1) both}
@keyframes spin{to{transform:rotate(360deg)}}
.spin{animation:spin 90s linear infinite}
.spin-r{animation:spin 120s linear infinite reverse}
@keyframes pulse{0%,100%{opacity:.5;transform:scale(.8)}50%{opacity:1;transform:scale(1.2)}}
.pulse{animation:pulse 3.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes comet{0%{stroke-dashoffset:70;opacity:1}62%{stroke-dashoffset:-640;opacity:1}63%,100%{stroke-dashoffset:-640;opacity:0}}
.comet{stroke-dasharray:70 2000;animation:comet 6.5s cubic-bezier(.45,0,.55,1) infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def svg(w, h, title, desc, body, defs="", css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
        f'aria-labelledby="t d"><title id="t">{title}</title><desc id="d">{desc}</desc>\n'
        f'<style>{MOTION}{css}</style>\n'
        f'<defs>{defs}</defs>\n<rect width="{w}" height="{h}" fill="#000"/>\n{body}\n</svg>\n'
    )


def anim(cls, inner, delay=0.0, dur=None, origin=None):
    """Wrap in a group that moves; the group carries no transform of its own."""
    st = [f"animation-delay:{delay:.2f}s"]
    if dur:
        st.append(f"animation-duration:{dur}s")
    if origin:
        st.append(f"transform-origin:{origin[0]:.1f}px {origin[1]:.1f}px")
    return f'<g class="{cls}" style="{";".join(st)}">{inner}</g>'


# ------------------------------------------------------------------ the object

FACETS = {  # chrome reads as hard jumps between light and dark, not smooth shading
    "hi": [(0, "#ffffff"), (.38, "#e3e6ea"), (.62, "#7b818a"), (.8, "#d6dade"), (1, "#ffffff")],
    "mid": [(0, "#c9cdd3"), (.35, "#8d939b"), (.58, "#17191c"), (.78, "#4b5058"), (1, "#c3c8cf")],
    "lo": [(0, "#4a4e55"), (.4, "#0b0c0e"), (.7, "#26292e"), (.9, "#6f757e"), (1, "#a9aeb6")],
    "deep": [(0, "#1d1f23"), (.5, "#030304"), (.85, "#17191c"), (1, "#5c6169")],
}


def star(uid, cx, cy, R, rot=0.0, waist=.13, pinch=.30, sheen=True, delay=0.0):
    """A four-pointed chrome star with concave sides, cut into eight facets."""
    light = (-.62, -.78)
    defs, body, ridges, shape = [], [], [], []
    w = R * waist
    for i in range(4):
        a = math.radians(rot + i * 90 - 90)
        tip = (cx + R * math.cos(a), cy + R * math.sin(a))
        for side in (-1, 1):
            b = a + side * math.pi / 4
            wp = (cx + w * math.cos(b), cy + w * math.sin(b))
            mx, my = (tip[0] + wp[0]) / 2, (tip[1] + wp[1]) / 2
            ctrl = (mx + (cx - mx) * pinch, my + (cy - my) * pinch)
            n = a + side * math.pi / 2.6  # which way this facet faces
            lit = math.cos(n) * light[0] + math.sin(n) * light[1]
            tone = "hi" if lit > .45 else "mid" if lit > -.05 else "lo" if lit > -.6 else "deep"
            gid = f"{uid}f{i}{side}"
            stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in FACETS[tone])
            defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{cx:.1f}" y1="{cy:.1f}" '
                        f'x2="{tip[0]:.1f}" y2="{tip[1]:.1f}">{stops}</linearGradient>')
            facet = f"M{cx:.1f} {cy:.1f}L{tip[0]:.1f} {tip[1]:.1f}Q{ctrl[0]:.1f} {ctrl[1]:.1f} {wp[0]:.1f} {wp[1]:.1f}Z"
            shape.append(facet)
            body.append(f'<path d="{facet}" fill="url(#{gid})"/>')
        ridges.append(f'<path d="M{cx:.1f} {cy:.1f}L{tip[0]:.1f} {tip[1]:.1f}" stroke="url(#{uid}ridge{i})" stroke-width="{max(R / 160, .6):.2f}"/>')
        defs.append(f'<linearGradient id="{uid}ridge{i}" gradientUnits="userSpaceOnUse" x1="{cx:.1f}" y1="{cy:.1f}" x2="{tip[0]:.1f}" y2="{tip[1]:.1f}">'
                    f'<stop offset="0" stop-color="#fff"/><stop offset=".7" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    defs.append(f'<radialGradient id="{uid}hot"><stop offset="0" stop-color="#fff"/><stop offset=".3" stop-color="#fff" stop-opacity=".45"/>'
                f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
    s = R * .2
    hx, hy = cx - R * .05, cy - R * .06
    glint = (f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{s:.1f}" fill="url(#{uid}hot)" opacity=".75"/>'
             f'<path d="M{hx - s * 1.5:.1f} {hy:.1f}H{hx + s * 1.5:.1f}M{hx:.1f} {hy - s * 1.5:.1f}V{hy + s * 1.5:.1f}" stroke="#fff" stroke-width=".6" opacity=".8"/>')
    glint = anim("pulse", glint, delay + .4)
    light_pass = ""
    if sheen:
        defs.append(f'<clipPath id="{uid}clip"><path d="{"".join(shape)}"/></clipPath>'
                    f'<linearGradient id="{uid}sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                    f'<stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                    f'<style>@keyframes {uid}sweep{{0%{{transform:translateX({-2.2 * R:.0f}px)}}38%,100%{{transform:translateX({2.2 * R:.0f}px)}}}}'
                    f'.{uid}sw{{animation:{uid}sweep 5.5s cubic-bezier(.5,0,.3,1) infinite;animation-delay:{delay + 1:.2f}s}}</style>')
        band = f"M{cx - R * .22:.1f} {cy - R * 1.1:.1f}h{R * .34:.1f}L{cx + R * .02:.1f} {cy + R * 1.1:.1f}h{-R * .34:.1f}Z"
        light_pass = f'<g clip-path="url(#{uid}clip)"><g class="{uid}sw"><path d="{band}" fill="url(#{uid}sh)" opacity=".75"/></g></g>'
    return "".join(defs), "".join(body) + "".join(ridges) + light_pass + glint


# ------------------------------------------------------------------ the sheet

def rule(x0, x1, y, ticks=0, o=.28):
    out = [f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height=".8" fill="#fff" opacity="{o}"/>']
    for i in range(ticks + 1):
        x = x0 + (x1 - x0) * i / max(ticks, 1)
        out.append(f'<rect x="{x - .4:.1f}" y="{y - 3}" width=".8" height="6.8" fill="#fff" opacity="{o + .1}"/>')
    return "".join(out)


def reg(x, y, s=7):
    """A printer's registration cross."""
    return (f'<path d="M{x - s} {y}H{x + s}M{x} {y - s}V{y + s}" stroke="#fff" stroke-width=".7" opacity=".5"/>'
            f'<circle cx="{x}" cy="{y}" r="{s * .45:.1f}" fill="none" stroke="#fff" stroke-width=".7" opacity=".5"/>')


def barcode(seed, x, y, w, h):
    rnd, out, cx = random.Random(seed), [], x
    while cx < x + w:
        bw = rnd.choice([.8, .8, 1.2, 1.6, 2.4])
        if rnd.random() > .35:
            out.append(f'<rect x="{cx:.1f}" y="{y}" width="{bw}" height="{h}" fill="#fff" opacity=".7"/>')
        cx += bw + rnd.choice([.8, 1.2, 1.6])
    return "".join(out)


# Only what the repos show: each item is imported, configured or run somewhere in
# ai-mentor, analytics-engine, SmartDemand, Expense-Tracker-App, immersive-realty-3d or autosp-proving-ground.
ARSENAL = [
    ("INTERFACE", ["HTML", "CSS", "JAVASCRIPT", "TYPESCRIPT", "REACT", "NEXT.JS", "TAILWIND"]),
    ("3D + MOBILE", ["THREE.JS", "REACT THREE FIBER", "FLUTTER", "DART"]),
    ("SYSTEM", ["NODE.JS", "EXPRESS", "PYTHON", "FASTAPI", "PRISMA", "SOCKET.IO", "KAFKA"]),
    ("DATA + AI", ["POSTGRESQL", "REDIS", "SQLITE", "PANDAS", "NUMPY", "LLM APIS"]),
    ("TOOLING", ["GIT", "GITHUB ACTIONS", "DOCKER", "PLAYWRIGHT", "VITE", "VITEST"]),
]


def arsenal():
    ROW, TOP = 64, 132
    W, H = 1200, TOP + ROW * len(ARSENAL) - 6
    count = sum(len(items) for _, items in ARSENAL)
    defs, b = "", [reg(28, 28) + reg(W - 28, 28) + reg(28, H - 28) + reg(W - 28, H - 28)]
    b.append(mono("SKILLS", 56, 62, SOFT, size=16, ls=2) + mono(f"{count} TOOLS, ALL USED IN MY REPOS", 1144, 62, SOFT, "end", size=16, ls=2))
    b.append(rule(56, 1144, 80, ticks=count, o=.25))
    y = TOP
    for n, (name, items) in enumerate(ARSENAL, 1):
        d, s = star(f"a{n}", 68, y - 8, 12, rot=0 if n % 2 else 45, waist=.2, pinch=.2)
        defs += d
        row = [anim("spin", s, 0, 24, (68, y - 8)), t(BOLD, name, 20, 94, y, WHITE, ls=4)]
        x = 330
        for i, item in enumerate(items):  # each tool comes on in turn
            row.append(anim("rise", t(THIN, item, 19, x, y, "#e6e8eb", ls=1.6), .25 + n * .18 + i * .06))
            x += THIN.width(item, 19, 1.6)
            if i < len(items) - 1:
                row.append(f'<rect x="{x + 10:.1f}" y="{y - 7}" width="5" height="1" fill="#fff" opacity=".55"/>')
                x += 25
        assert x <= 1144, f"{name} runs to {x:.0f}px"
        b.append(anim("fade", "".join(row[:2]), n * .18) + "".join(row[2:]))
        b.append(f'<path class="drawl" style="animation-delay:{n * .18:.2f}s" '
                 f'd="M56 {y + 26.4}H1144" stroke="#fff" stroke-opacity=".16" stroke-width=".8"/>')
        y += ROW
    # a reading line passes down the table
    defs += ('<linearGradient id="ascan" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
             '<stop offset=".5" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
             '<style>@keyframes aread{0%{transform:translateX(-300px)}55%,100%{transform:translateX(1200px)}}'
             '.aread{animation:aread 7s cubic-bezier(.5,0,.5,1) infinite 2s}</style>')
    b.append(f'<g class="aread"><rect x="0" y="96" width="260" height="{H - 110}" fill="url(#ascan)"/></g>')
    return svg(W, H, "Skills", describe(), "\n".join(b), defs)


def describe():
    """The sheet as words, for screen readers and the README's alt text."""
    return " ".join(f"{name.title()}: {', '.join(items)}." for name, items in ARSENAL)


def light(text):
    """The same sheet for GitHub's light theme: black turns to paper (#e8), white to ink (#17)."""
    head, rest = text.split("<rect width=", 1)
    return head + '<g style="filter:invert(.91) hue-rotate(180deg)"><rect width=' + rest.replace("</svg>", "</g></svg>")


def main():
    # the hero, the project cards and the contribution city are 3D renders: see render/
    files = {"sheet-arsenal.svg": arsenal()}
    files.update({k.replace(".svg", "-light.svg"): light(v) for k, v in list(files.items())})
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8")
        print(f"{name:24} {len(text) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
