"""Builds the profile's drawn images (assets/sheet-*.svg): the arsenal and the footer.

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

def stars(seed, w, h, n, keep_out=()):
    rnd, out = random.Random(seed), []
    for _ in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        if any(a < x < c and b < y < d for a, b, c, d in keep_out):
            continue
        r = rnd.choice([.4, .5, .5, .6, .7, .9])
        o = rnd.uniform(.2, .85)
        if rnd.random() < .45:
            out.append(f'<circle class="tw" style="animation-duration:{rnd.uniform(2.5, 6):.1f}s;animation-delay:{-rnd.uniform(0, 6):.1f}s" '
                       f'cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff"/>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" opacity="{o:.2f}"/>')
    return "".join(out)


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


def grid(uid, x0, x1, top, bottom, vx, rows=7, cols=26):
    """A floor in perspective, fading out at the horizon and at its sides."""
    lines = []
    for i in range(1, rows + 1):
        y = top + (bottom - top) * (i / rows) ** 2
        lines.append(f'<path d="M{x0} {y:.1f}H{x1}"/>')
    for j in range(cols + 1):
        x = x0 - 600 + (x1 - x0 + 1200) * j / cols
        lines.append(f'<path d="M{vx} {top}L{x:.1f} {bottom + (bottom - top) * .0}"/>')
    mid = (x0 + x1) / 2
    defs = (f'<linearGradient id="{uid}gv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="#fff"/></linearGradient>'
            f'<radialGradient id="{uid}gh" cx="{(vx - x0) / (x1 - x0):.2f}" cy=".5" r=".55"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
            f'<mask id="{uid}gm"><rect x="{x0}" y="{top}" width="{x1 - x0}" height="{bottom - top}" fill="url(#{uid}gv)"/></mask>'
            f'<mask id="{uid}gm2"><rect x="{x0}" y="{top}" width="{x1 - x0}" height="{bottom - top}" fill="url(#{uid}gh)"/></mask>'
            f'<clipPath id="{uid}gc"><rect x="{x0}" y="{top}" width="{x1 - x0}" height="{bottom - top}"/></clipPath>')
    defs += (f'<linearGradient id="{uid}scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
             f'<stop offset=".8" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
             f'<style>@keyframes {uid}roll{{from{{transform:translateY(-14px)}}to{{transform:translateY({bottom - top + 4}px)}}}}'
             f'.{uid}roll{{animation:{uid}roll 4.5s cubic-bezier(.55,0,1,.45) infinite}}</style>')
    body = (f'<g mask="url(#{uid}gm2)"><g mask="url(#{uid}gm)" clip-path="url(#{uid}gc)" stroke="#fff" stroke-width=".7" opacity=".32" fill="none">'
            f'{"".join(lines)}</g><g clip-path="url(#{uid}gc)"><g class="{uid}roll"><rect x="{x0}" y="{top}" width="{x1 - x0}" height="12" '
            f'fill="url(#{uid}scan)" opacity=".35"/></g></g></g>')
    return defs, body


# ------------------------------------------------------------------ images

ARSENAL = [
    ("INTERFACE", ["HTML", "CSS", "JAVASCRIPT", "TYPESCRIPT", "REACT", "NEXT.JS", "TAILWIND", "FIGMA"]),
    ("SYSTEM", ["NODE.JS", "EXPRESS", "PYTHON", "FASTAPI", "MONGODB", "POSTGRES", "REDIS", "GRAPHQL"]),
    ("TOOLING", ["GIT", "GITHUB", "DOCKER", "AWS", "LINUX", "VS CODE", "POSTMAN", "VERCEL"]),
]


def arsenal():
    W, H = 1200, 330
    defs, b = "", [reg(32, 32) + reg(W - 32, 32) + reg(32, H - 32) + reg(W - 32, H - 32)]
    b.append(mono("FIG. 02 — ARSENAL", 64, 64) + mono("24 INSTRUMENTS", 1136, 64, DIM, "end"))
    b.append(rule(64, 1136, 82, ticks=24, o=.2))
    y = 140
    for n, (name, items) in enumerate(ARSENAL, 1):
        d, s = star(f"a{n}", 76, y - 8, 12, rot=0 if n % 2 else 45, waist=.2, pinch=.2)
        defs += d
        row = [anim("spin", s, 0, 24, (76, y - 8)) + mono(f"0{n}", 100, y - 22, DIM, size=10, ls=1.4),
               t(BOLD, name, 18, 100, y, WHITE, ls=4.5)]
        x = 290
        for i, item in enumerate(items):  # each instrument comes on in turn
            row.append(anim("rise", t(THIN, item, 16.5, x, y, "#d4d7dc", ls=2), .25 + n * .18 + i * .06))
            x += THIN.width(item, 16.5, 2)
            if i < len(items) - 1:
                row.append(f'<rect x="{x + 11:.1f}" y="{y - 7}" width="4" height=".8" fill="#fff" opacity=".4"/>')
                x += 26
        b.append(anim("fade", "".join(row[:2]), n * .18) + "".join(row[2:]))
        b.append(f'<path class="drawl" style="animation-delay:{n * .18:.2f}s" '
                 f'd="M64 {y + 30.4}H1136" stroke="#fff" stroke-opacity=".12" stroke-width=".8"/>')
        y += 70
    # a reading line passes down the table
    defs += ('<linearGradient id="ascan" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
             '<stop offset=".5" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
             '<style>@keyframes aread{0%{transform:translateX(-300px)}55%,100%{transform:translateX(1200px)}}'
             '.aread{animation:aread 7s cubic-bezier(.5,0,.5,1) infinite 2s}</style>')
    b.append('<g class="aread"><rect x="0" y="96" width="260" height="210" fill="url(#ascan)"/></g>')
    return svg(W, H, "Arsenal",
               "Interface: HTML, CSS, JavaScript, TypeScript, React, Next.js, Tailwind, Figma. System: Node.js, Express, Python, FastAPI, "
               "MongoDB, Postgres, Redis, GraphQL. Tooling: Git, GitHub, Docker, AWS, Linux, VS Code, Postman, Vercel.",
               "\n".join(b), defs)


def footer():
    W, H = 1200, 200
    d, s = star("fs", 600, 70, 30, rot=0, waist=.2, pinch=.2)
    gdefs, gbody = grid("f", 0, 1200, 112, 200, 600, rows=5, cols=40)
    b = [stars(2026, W, 110, 90, keep_out=[(420, 30, 780, 140)]), gbody,
         '<ellipse cx="600" cy="114" rx="110" ry="8" fill="url(#fpool)"/>', s]
    b.append(mono("END OF FILE", 64, 74, DIM) + mono("YUG / 0973", 1136, 74, DIM, "end"))
    b.append(rule(64, 520, 70, o=.15) + rule(680, 1136, 70, o=.15))
    d += '<radialGradient id="fpool"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
    return svg(W, H, "End of file", "A small chrome star above a wireframe floor. End of file, Yug, 0973.", "\n".join(b), d + gdefs)


def light(text):
    """The same sheet for GitHub's light theme: black turns to paper (#e8), white to ink (#17)."""
    head, rest = text.split("<rect width=", 1)
    return head + '<g style="filter:invert(.91) hue-rotate(180deg)"><rect width=' + rest.replace("</svg>", "</g></svg>")


def main():
    # the hero, the project cards and the contribution city are 3D renders: see render/
    files = {"sheet-arsenal.svg": arsenal(), "sheet-footer.svg": footer()}
    files.update({k.replace(".svg", "-light.svg"): light(v) for k, v in list(files.items())})
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8")
        print(f"{name:24} {len(text) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
