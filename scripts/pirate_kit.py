"""Small SVG typesetting, nautical ornaments and local art references."""
import base64
from functools import lru_cache
from html import escape
from pathlib import Path
import re

ART = Path(__file__).resolve().parents[1] / "themes/pirate/art"
NAVY = "#091c32"
INK = "#33231b"
RUST = "#952f20"
GOLD = "#ffce64"
PAPER = "#fff2ca"
WHITE = "#fffdf3"
SERIF = "'Times New Roman', Georgia, serif"
SANS = "Arial, 'DejaVu Sans', sans-serif"
MONO = "Consolas, 'Courier New', monospace"


def text(s, x, y, size, color=WHITE, font=SANS, weight=700, anchor="middle", tracking=0, extra="", fit=None):
    if fit:
        extra += f' textLength="{fit}" lengthAdjust="spacingAndGlyphs"'
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}" '
            f'font-family="{font}" letter-spacing="{tracking}" {extra}>{escape(str(s))}</text>')


def rect(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'


def path(d, fill="none", stroke="none", weight=1, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{weight}" {extra}/>'


def circle(x, y, r, fill="none", stroke="none", weight=1, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{weight}" {extra}/>'


def grad(name, colors, horizontal=False):
    stops = "".join(f'<stop offset="{i/(len(colors)-1):.3f}" stop-color="{color}"/>' for i, color in enumerate(colors))
    return f'<linearGradient id="{name}" x2="{int(horizontal)}" y2="{int(not horizontal)}">{stops}</linearGradient>'


def group(body, transform="", extra=""):
    return f'<g transform="{transform}" {extra}>{body}</g>'


def clip(name, shape, body):
    return f'<clipPath id="{name}">{shape}</clipPath><g clip-path="url(#{name})">{body}</g>'


def loop(attr, values, seconds, delay=0):
    return (f'<animate attributeName="{attr}" values="{values}" dur="{seconds}s" '
            f'begin="{-delay}s" repeatCount="indefinite"/>')


def move(values, seconds, delay=0, kind="translate"):
    return (f'<animateTransform attributeName="transform" type="{kind}" values="{values}" '
            f'dur="{seconds}s" begin="{-delay}s" repeatCount="indefinite"/>')


def art(name, x, y, w, h, extra=""):
    return (f'<use href="#art-{name}" transform="translate({x} {y}) scale({w} {h})" {extra}/>')


@lru_cache(None)
def asset(name):
    data = base64.b64encode((ART / (name + ".webp")).read_bytes()).decode("ascii")
    return f'<image id="art-{name}" href="data:image/webp;base64,{data}" width="1" height="1" preserveAspectRatio="none"/>'


def star(x, y, r, fill=GOLD):
    return path(f'M{x} {y-r}l{r*.24} {r*.76} {r*.76} {r*.24} -{r*.76} {r*.24} -{r*.24} {r*.76} '
                f'-{r*.24} -{r*.76} -{r*.76} -{r*.24} {r*.76} -{r*.24}Z', fill)


def compass(x, y, scale, color, opacity=1):
    parts = [circle(0, 0, r, "none", color, width) for r, width in [(90, 1), (84, 4), (66, 1), (41, 1)]]
    for i in range(72):
        parts.append(path(f'M0 -88V{-73 if i%3==0 else -79}', stroke=color, weight=1.6, extra=f'transform="rotate({5*i})"'))
    for i in range(8):
        parts.append(group(path('M0 -104L16 -16L0 0L-16 -16Z', "none", color, 1.7) +
                           path('M0 -104V0L-16 -16Z', color), f'rotate({45*i}) scale({.65 if i%2 else 1})'))
    return group("".join(parts) + circle(0,0,8,color), f'translate({x} {y}) scale({scale})', f'opacity="{opacity}"')


def birds(x, y, scale=1):
    return group(''.join(group(move("0 0;0 -5;0 0", 3, i*.75) +
                             path("M-22 -5Q-7 -6 0 1Q9 -8 21 -5Q7 -4 0 5Q-5 -1 -22 -5", WHITE,
                                  "#235275", .8), f"translate({dx} {dy}) scale({s})")
                         for i,(dx,dy,s) in enumerate([(0,0,1), (41,-24,.63), (-51,16,.52)])), f"translate({x} {y}) scale({scale})")


def insignia(x, y, scale=1):
    # Skull and hat based on the supplied crew flag.
    bones = "".join(group(path("M-56 -8 A9 9 0 1 0 -69 0 A9 9 0 1 0 -56 8H56 A9 9 0 1 0 69 0 A9 9 0 1 0 56 -8Z",
                               WHITE, "#140f0a", 4), f"rotate({a})") for a in (-40,40))
    skull = (rect(-26,9,52,42,WHITE,18,'stroke="#140f0a" stroke-width="4"') +
             path("M-26 29Q0 41 26 29M-14 18V43M0 20V47M14 18V43",stroke="#140f0a",weight=2.7) +
             circle(0,-6,39,WHITE,"#140f0a",4) + circle(-16,-4,11,"#140f0a") +
             circle(16,-4,11,"#140f0a") + circle(0,12,5,"#140f0a"))
    hat = (path("M-41 -19C-40 -72 39 -72 41 -19Z","#ffc332","#140f0a",4) +
           path("M-39 -33Q0 -38 39 -33L41 -20H-41Z","#d72d20","#140f0a",3) +
           path("M-54 -16C-62 -28 64 -28 54 -16Z","#ffcf42","#140f0a",3))
    return group(bones+skull+hat, f'translate({x} {y}) scale({scale})')


def border(w, h, color=GOLD):
    parts = [rect(13,13,w-26,h-26,"none",6,f'stroke="{color}" stroke-opacity=".66" stroke-width="1.6"')]
    for x, sx in ((13,1), (w-13,-1)):
        for y, sy in ((13,1), (h-13,-1)):
            parts.append(group(path("M0 58V24Q23 22 24 0H70M4 51V29Q26 28 29 4H49",stroke=color,weight=2) +
                               star(7,7,7,color), f'translate({x} {y}) scale({sx} {sy})'))
    return "".join(parts)


def chapter(n, title, label, dark=True):
    color, accent = (PAPER, GOLD) if dark else (INK, RUST)
    return (text(f"{n:02}   /   {label}", 600, 46, 18, accent, MONO, tracking=4) +
            text(title, 600, 99, 49, color, SERIF) +
            path("M84 82H285M915 82H1116",stroke=accent,weight=2) +
            star(297,82,10,accent) + star(903,82,10,accent))


DEFS = (grad("night", ["#0f354a","#091f36","#07172c"]) +
        grad("paper", ["#e7c588","#ffeec3","#eed3a1"]) +
        grad("gold", ["#fffbe5","#ffe895","#ffb52c","#ffe49e"]) + """
<pattern id="dots" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.35" fill="#000"/></pattern>
<pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse">
<path d="M48 0H0V48" fill="none" stroke="#65979b" stroke-width="1.5"/></pattern>
<linearGradient id="fade"><stop stop-color="#031327"/><stop offset="1" stop-color="#031327" stop-opacity="0"/></linearGradient>
<linearGradient id="shade" x2="0" y2="1"><stop stop-color="#041426" stop-opacity="0"/><stop offset="1" stop-color="#041426"/></linearGradient>
<radialGradient id="halo"><stop stop-color="#fffbe7"/><stop offset="1" stop-color="#e7ffff" stop-opacity="0"/></radialGradient>
<filter id="shadow" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="2" dy="5" stdDeviation="4" flood-color="#100d16" flood-opacity=".45"/></filter>
<filter id="light" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="4" result="fog"/><feMerge><feMergeNode in="fog"/><feMergeNode in="SourceGraphic"/></feMerge></filter>""")


def svg(title, height, body, defs="", width=1200, frame=GOLD):
    imgs = "".join(asset(a) for a in sorted(set(re.findall('href="#art-([a-z]+)"',body+defs))))
    inner = body + (border(width,height,frame) if frame else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">'
            f'<title>{escape(title)}</title><defs>{DEFS}{defs}{imgs}</defs>'
            + clip("viewport", rect(0,0,width,height,WHITE,16), inner) + "</svg>")
