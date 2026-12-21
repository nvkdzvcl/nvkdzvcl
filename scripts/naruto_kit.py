"""SVG primitives for the Catouis Konoha profile. Each file works as a standalone <img>."""
from base64 import b64encode
from functools import lru_cache
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / "themes" / "naruto"
OUT = ROOT / "assets" / "naruto"
BLACK = "#0d1117"
INK = "#2a1917"
RUST = "#a32d18"
GOLD = "#ffb35d"
PAPER = "#ffebcb"
ORANGE = "#ff762e"
SANS = "'Segoe UI','DejaVu Sans',Arial,sans-serif"
SERIF = "Georgia,'Times New Roman',serif"
JP = "'Yu Mincho','Yu Gothic','Hiragino Mincho ProN','Noto Serif CJK JP','Noto Sans CJK JP','MS Mincho',serif"


def text(x, y, value, size, color=PAPER, font=SANS, anchor="start", weight=700, space=0, extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'font-family="{font}" text-anchor="{anchor}" letter-spacing="{space}" {extra}>'
            f'{escape(str(value))}</text>')


def group(body, transform="", extra=""):
    return f'<g transform="{transform}" {extra}>{body}</g>'


def path(d, fill="none", stroke="none", width=1, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def circle(x, y, r, fill, stroke="none", width=1, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def box(x, y, w, h, color, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" {extra}/>'


@lru_cache(None)
def art(name):
    return b64encode((THEME / "art" / (name + ".webp")).read_bytes()).decode("ascii")


def picture(name, x, y, w, h):
    return (f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" '
            f'href="data:image/webp;base64,{art(name)}"/>')


def motion(values, duration, delay=0, kind="translate"):
    return (f'<animateTransform attributeName="transform" type="{kind}" values="{values}" '
            f'dur="{duration}s" begin="-{delay}s" repeatCount="indefinite"/>')


def pulse(values, duration, delay=0):
    return (f'<animate attributeName="opacity" values="{values}" dur="{duration}s" '
            f'begin="-{delay}s" repeatCount="indefinite"/>')


def gradient(name, *colors, horizontal=False):
    stops = "".join(f'<stop offset="{i/(len(colors)-1):.2f}" stop-color="{v}"/>' for i, v in enumerate(colors))
    return f'<linearGradient id="{name}" x2="{int(horizontal)}" y2="{int(not horizontal)}">{stops}</linearGradient>'


def svg(title, height, body, defs="", width=1200):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img"><title>{escape(title)}</title>'
            f'<defs>{defs}</defs>{body}</svg>')


def insignia(x, y, scale=1, color=ORANGE):
    # A spiral curling into a cat's ear and a long leaf tip.
    blade = path("M-29 19L-15 -7C-6 -25 20 -17 18 1C16 17 -6 19 -6 4C-6 -5 6 -6 7 2"
                 "M-29 19L-3 19M13 -11L26 -24", "none", color, 5,
                 'stroke-linejoin="round" stroke-linecap="round"')
    return group(blade, f"translate({x} {y}) scale({scale})")


def chapter(title, x, y, label="", end=1174):
    return (insignia(x + 27, y - 14, .84) +
            text(x + 75, y, title, 37, PAPER, SERIF, space=3) +
            text(end, y - 2, label, 22, GOLD, SANS, "end", space=1) +
            group(path("M0 0l155 -3 -27 2 380 -1 -36 2 500 1 -200 1 -380 -1 -84 2Z", ORANGE),
                  f"translate({x} {y+14}) scale({(end-x)/972:.3f} 1)"))


def number(value):
    return f"{value:,}".replace(",", ".")
