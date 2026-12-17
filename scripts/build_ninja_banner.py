"""Generate assets/ninja.svg — animated shinobi hero banner (24s loop, Japanese text).

Story: a masked ninja cat stands on a rooftop before a blood moon -> weaves hand seals 子 丑 寅 辰
-> 「分身の術」 (git branch): four clones appear on the rooftops, linked by glowing branch lines
-> 「合体の術」 (git merge): clones rush back and merge -> a shuriken slashes the screen and the
name CATOUIS is revealed in ink with a red hanko seal -> fade out, repeat.

Usage: python scripts/build_ninja_banner.py .
"""
import math
import random
import sys
from pathlib import Path

from ninja_kit import ninja_sprite

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
T = 24.0
FADE = (21.4, 22.8)
W, H = 1200, 420
JP = "'Yu Mincho','YuMincho','Hiragino Mincho ProN','Noto Serif JP','Noto Serif CJK JP','MS PMincho',serif"
MONO = 'Cascadia Code,Fira Code,Consolas,Menlo,monospace'
rnd = random.Random(1010)


# ---------------------------------------------------------------- timeline helpers
def track(pts):
    if pts[0][0] > 0:
        pts = [(0, pts[0][1])] + pts
    if pts[-1][0] < T:
        pts = pts + [(T, pts[-1][1])]
    return ';'.join(str(v) for _, v in pts), ';'.join(f'{t / T:.4f}' for t, _ in pts)


def anim(attr, pts):
    v, k = track(pts)
    return f'<animate attributeName="{attr}" dur="{T}s" repeatCount="indefinite" values="{v}" keyTimes="{k}"/>'


def anim_tf(kind, pts):
    v, k = track(pts)
    return (f'<animateTransform attributeName="transform" type="{kind}" dur="{T}s" repeatCount="indefinite" '
            f'values="{v}" keyTimes="{k}"/>')


def window(t_in, t_out, d_in=.3, d_out=.3):
    return anim('opacity', [(t_in, 0), (t_in + d_in, 1), (t_out, 1), (t_out + d_out, 0)])


out = []
add = out.append

# ---------------------------------------------------------------- the ninja cat sprite (shared, reused for clones)
NINJA_DEF = ninja_sprite()

# ---------------------------------------------------------------- header + defs
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">')
add('<title id="t">CATOUIS — コードの里の忍</title>')
add('<desc id="d">Animated banner: a masked ninja cat on a rooftop before a blood moon weaves hand seals, splits into four clones '
    'linked like git branches, merges them back, and a shuriken slash reveals the name Catouis with a red seal.</desc>')
add(f'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#07070d"/><stop offset=".55" stop-color="#140c1c"/><stop offset="1" stop-color="#2b1020"/></linearGradient>
<radialGradient id="moon" cx=".42" cy=".38"><stop stop-color="#ffe3b3"/><stop offset=".55" stop-color="#ff9f43"/><stop offset="1" stop-color="#e8590c"/></radialGradient>
<radialGradient id="moonglow"><stop offset=".5" stop-color="#ff6b1a" stop-opacity=".35"/><stop offset="1" stop-color="#ff6b1a" stop-opacity="0"/></radialGradient>
<radialGradient id="chakra"><stop stop-color="#74c0fc" stop-opacity=".9"/><stop offset="1" stop-color="#4dabf7" stop-opacity="0"/></radialGradient>
<linearGradient id="fire" x1="0" x2="1" spreadMethod="reflect">
  <stop offset="0" stop-color="#ffe066"/><stop offset=".45" stop-color="#ff922b"/><stop offset="1" stop-color="#f03e3e"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="5s" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="fog" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#2b1020" stop-opacity="0"/><stop offset="1" stop-color="#2b1020" stop-opacity=".9"/></linearGradient>
<linearGradient id="rule" x1="0" x2="1"><stop stop-color="#ff7a18"/><stop offset="1" stop-color="#ff7a18" stop-opacity="0"/></linearGradient>
<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="bigglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="blur"><feGaussianBlur stdDeviation="10"/></filter>
<filter id="ink" x="-5%" y="-20%" width="110%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".045" numOctaves="2" seed="7" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="5" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="brush" x="-5%" y="-30%" width="110%" height="160%"><feTurbulence type="fractalNoise" baseFrequency=".02 .2" numOctaves="3" seed="3" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="16" xChannelSelector="R" yChannelSelector="G"/></filter>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="22"/></clipPath>
{NINJA_DEF}
</defs>''')
add('<g clip-path="url(#frame)">')
# screen shake when the shuriken slash lands
add('<g>' + anim_tf('translate', [(11.98, '0 0'), (12.02, '7 -4'), (12.06, '-6 3'), (12.1, '4 3'), (12.14, '-3 -2'), (12.2, '0 0')]))

# ---------------------------------------------------------------- sky, moon, clouds
add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
for _ in range(55):
    x, y, r, d = rnd.uniform(5, W - 5), rnd.uniform(6, 260), rnd.uniform(.5, 1.5), rnd.uniform(1.5, 4.5)
    add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#ffe8cc"><animate attributeName="opacity" values="1;.1;1" dur="{d:.1f}s" begin="-{rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/></circle>')
MX, MY, MR = 880, 178, 125
add(f'<circle cx="{MX}" cy="{MY}" r="{MR * 1.9:.0f}" fill="url(#moonglow)"><animate attributeName="r" values="{MR * 1.85:.0f};{MR * 2.05:.0f};{MR * 1.85:.0f}" dur="5s" repeatCount="indefinite"/></circle>')
add(f'<circle cx="{MX}" cy="{MY}" r="{MR}" fill="url(#moon)"/>')
for dx, dy, r in [(-40, -30, 18), (30, 20, 26), (-10, 55, 12), (55, -50, 10), (-70, 30, 9)]:
    add(f'<circle cx="{MX + dx}" cy="{MY + dy}" r="{r}" fill="#c2410c" opacity=".18"/>')
for i, (y, w, dur, begin) in enumerate([(120, 260, 38, 0), (200, 340, 46, -20), (150, 200, 31, -12)]):
    add(f'<g opacity=".8"><path d="M0 0 C40 -14 90 -10 120 -2 C160 -16 {w - 40} -10 {w} 0 C{w - 60} 8 60 10 0 0 Z" fill="#120a16"/>'
        f'<animateTransform attributeName="transform" type="translate" values="{W + 40} {y};{-w - 40} {y}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></g>')

# vertical title, top right
add(''.join(f'<text x="1160" y="{66 + i * 27}" text-anchor="middle" font-family="{JP}" font-size="21" font-weight="700" fill="#ffb47a" opacity=".75">{ch}</text>'
            for i, ch in enumerate('コードの里')))
add('<rect x="1150" y="200" width="20" height="2" fill="#ff7a18" opacity=".6"/>')

# ---------------------------------------------------------------- mountains, pagoda, rooftops
add('<path d="M0 300 L90 250 L170 285 L260 228 L360 280 L450 246 L540 290 L640 262 L720 300 L820 270 L940 300 L1040 255 L1120 290 L1200 268 V420 H0 Z" fill="#1a1124"/>')


def pagoda(cx, base, color):
    parts = []
    y = base
    for i, w in enumerate([86, 72, 60, 48, 38]):
        h = 34 - i * 2
        parts.append(f'<rect x="{cx - w * .32:.1f}" y="{y - h + 8:.1f}" width="{w * .64:.1f}" height="{h - 8}" fill="{color}"/>')
        parts.append(f'<path d="M{cx - w / 2 - 10:.1f} {y - h + 10:.1f} Q{cx - w * .3:.1f} {y - h + 12:.1f} {cx - w * .2:.1f} {y - h:.1f} H{cx + w * .2:.1f} '
                     f'Q{cx + w * .3:.1f} {y - h + 12:.1f} {cx + w / 2 + 10:.1f} {y - h + 10:.1f} L{cx + w / 2:.1f} {y - h + 14:.1f} H{cx - w / 2:.1f} Z" fill="{color}"/>')
        y -= h
    parts.append(f'<rect x="{cx - 1.5}" y="{y - 30}" width="3" height="32" fill="{color}"/>')
    return ''.join(parts)


add(pagoda(560, 330, '#20142c'))


def house(cx, ridge, w, color, lights=True):
    eave = ridge + 24
    left, right = cx - w / 2, cx + w / 2
    g = [f'<rect x="{left + 6:.1f}" y="{eave + 4:.1f}" width="{w - 12:.1f}" height="{H - eave:.1f}" fill="{color}"/>',
         f'<path d="M{left - 16:.1f} {eave - 4:.1f} Q{left + w * .15:.1f} {eave + 2:.1f} {cx - w * .28:.1f} {ridge:.1f} H{cx + w * .28:.1f} '
         f'Q{right - w * .15:.1f} {eave + 2:.1f} {right + 16:.1f} {eave - 4:.1f} L{right + 8:.1f} {eave + 6:.1f} H{left - 8:.1f} Z" fill="{color}"/>',
         f'<path d="M{cx - w * .28:.1f} {ridge:.1f} l-3 -6 M{cx + w * .28:.1f} {ridge:.1f} l3 -6" stroke="{color}" stroke-width="4" stroke-linecap="round"/>']
    if lights:
        n = max(1, int(w // 55))
        for k in range(n):
            if rnd.random() < .75:
                wx = left + 16 + k * (w - 32) / n
                wy = eave + 22 + rnd.uniform(0, 18)
                d = rnd.uniform(2.5, 5)
                g.append(f'<g><rect x="{wx:.1f}" y="{wy:.1f}" width="20" height="16" fill="#ffa94d" opacity=".85"/>'
                         f'<path d="M{wx + 10:.1f} {wy:.1f} v16 M{wx:.1f} {wy + 8:.1f} h20" stroke="{color}" stroke-width="1.5"/>'
                         f'<animate attributeName="opacity" values="1;.75;1;.9;1" dur="{d:.1f}s" repeatCount="indefinite"/></g>')
    return ''.join(g)


for cx in range(30, W, 95):
    add(house(cx + rnd.uniform(-15, 15), rnd.uniform(312, 345), rnd.uniform(70, 100), '#1c1226', lights=False))
add(f'<rect y="300" width="{W}" height="120" fill="url(#fog)"/>')

MAIN = (880, 318)
CLONES = [(640, 342, 'feat/ninja-ui'), (752, 298, 'ai/claude'), (1022, 326, 'fix/bug-42'), (1128, 352, 'docs/scroll')]
FRONT = [(70, 372, 130), (205, 384, 120), (330, 368, 140), (470, 380, 120), (640, 342, 120), (752, 298, 90),
         (1022, 326, 120), (1128, 352, 110), (880, 318, 150)]
for cx, ridge, w in FRONT:
    add(house(cx, ridge, w, '#0b0a10'))

for _ in range(10):
    x0, y0, d = rnd.uniform(40, 1160), rnd.uniform(250, 360), rnd.uniform(5, 9)
    add(f'<circle r="2" fill="#ffe066" filter="url(#glow)"><animate attributeName="opacity" values="0;1;.3;1;0" dur="{d:.1f}s" begin="-{rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/>'
        f'<animateMotion dur="{d:.1f}s" begin="-{rnd.uniform(0, d):.1f}s" repeatCount="indefinite" '
        f'path="M{x0:.0f} {y0:.0f} q{rnd.uniform(-40, 40):.0f} -30 {rnd.uniform(-60, 60):.0f} -10 t{rnd.uniform(-60, 60):.0f} 10"/></circle>')

# ---------------------------------------------------------------- 分身の術: branch lines, clones, tags
def qlen(p0, p1, p2, n=40):
    pts = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]) for t in (i / n for i in range(n + 1))]
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def fireflies(x, y, t, size=1.0):
    """A burst of glowing fireflies: the ninja dissolves into (or gathers from) them."""
    bugs = []
    for j in range(14):
        a = 2 * math.pi * j / 14 + rnd.uniform(-.2, .2)
        r = rnd.uniform(26, 58) * size
        dx, dy = r * math.cos(a), r * math.sin(a) - rnd.uniform(8, 22)
        d = rnd.uniform(.75, 1.1)
        bugs.append(f'<circle r="{rnd.uniform(1.8, 3):.1f}" fill="{rnd.choice(["#ffe066", "#fff3bf", "#d8f5a2"])}" opacity="0">'
                    f'{anim("opacity", [(t, 0), (t + .06, 1), (t + d * .6, .9), (t + d, 0)])}'
                    f'{anim("cx", [(t, 0), (t + d, round(dx, 1))])}{anim("cy", [(t, 0), (t + d, round(dy, 1))])}</circle>')
    return f'<g transform="translate({x} {y})" filter="url(#glow)">{"".join(bugs)}</g>'


HERO = 1.35  # main ninja is drawn larger than its clones
src = (MAIN[0], MAIN[1] - 64)
for i, (cx, ridge, name) in enumerate(CLONES):
    dst = (cx, ridge - 40)
    ctrl = ((src[0] + dst[0]) / 2, min(src[1], dst[1]) - 70)
    L = qlen(src, ctrl, dst)
    t0 = 6.3 + i * .12
    add(f'<path d="M{src[0]} {src[1]} Q{ctrl[0]:.0f} {ctrl[1]:.0f} {dst[0]} {dst[1]}" fill="none" stroke="#4dabf7" stroke-width="2.5" '
        f'stroke-linecap="round" stroke-dasharray="{L:.0f}" stroke-dashoffset="{L:.0f}" filter="url(#glow)" opacity="0">'
        f'{anim("stroke-dashoffset", [(t0, round(L)), (t0 + .7, 0), (10.2, 0), (10.7, round(L))])}{window(t0, 10.6, .1, .2)}</path>')
k = .85
for i, (cx, ridge, name) in enumerate(CLONES):
    t_in = 6.05 + i * .12
    add(fireflies(cx, ridge - 36, t_in - .05, .9))
    dx, dy = MAIN[0] - cx, MAIN[1] - ridge
    add(f'<g opacity="0">{anim("opacity", [(t_in, 0), (t_in + .1, 1), (10.6, 1), (10.8, 0)])}'
        f'<g>{anim_tf("translate", [(10.2, "0 0"), (10.8, f"{dx} {dy}")])}'
        f'<g transform="translate({cx - 28 * k:.1f} {ridge - 84 * k:.1f}) scale({k})">'
        f'<g>{anim_tf("translate", [(t_in + .1, "0 0"), (t_in + .3, "0 -10"), (t_in + .5, "0 0")])}<use href="#ninja"/></g></g></g></g>')
    tw = len(name) * 8.2 + 16
    ty = ridge - 84 * k - 30
    add(f'<g opacity="0">{window(t_in + .3, 10.0, .3, .2)}<g filter="url(#glow)">'
        f'<rect x="{cx - tw / 2:.0f}" y="{ty:.0f}" width="{tw:.0f}" height="20" rx="10" fill="#0b0a10" stroke="#4dabf7"/>'
        f'<text x="{cx}" y="{ty + 14:.0f}" text-anchor="middle" font-family="{MONO}" font-size="12.5" font-weight="700" fill="#a5d8ff">{name}</text></g></g>')
# merge puff at the main cat
add(fireflies(MAIN[0], MAIN[1] - 56, 10.8, 1.5))
add(fireflies(MAIN[0], MAIN[1] - 56, 5.95, 1.2))  # the hero sheds fireflies as the clones split off

# ---------------------------------------------------------------- main ninja + chakra aura
add(f'<ellipse cx="{MAIN[0]}" cy="{MAIN[1] - 56}" rx="76" ry="94" fill="url(#chakra)" filter="url(#blur)" opacity="0">'
    + anim('opacity', [(2.0, 0), (2.4, .45), (2.9, .25), (3.3, .6), (3.8, .3), (4.3, .7), (4.8, .4), (5.6, .55), (6.0, 1), (6.6, 0),
                       (10.7, 0), (10.9, 1), (11.6, 0)]) + '</ellipse>')
add(f'<g transform="translate({MAIN[0] - 28 * HERO:.1f} {MAIN[1] - 84 * HERO:.1f}) scale({HERO})"><g>'
    + anim_tf('translate', [(6.0, '0 0'), (6.1, '0 -6'), (6.25, '0 0'), (10.85, '0 0'), (10.95, '0 -8'), (11.1, '0 0')])
    + '<use href="#ninja"/></g></g>')

# ---------------------------------------------------------------- 印: hand seals
for i, (kanji, t) in enumerate([('子', 2.2), ('丑', 2.9), ('寅', 3.6), ('辰', 4.3)]):
    x, y = 110 + i * 105, 128
    add(f'<g transform="translate({x} {y})">'
        f'<circle r="40" fill="none" stroke="#74c0fc" stroke-width="3" opacity="0">{anim("opacity", [(t, 0), (t + .02, 1), (t + .5, 0)])}'
        f'{anim("r", [(t, 40), (t + .5, 74)])}</circle>'
        f'<g opacity="0">{anim("opacity", [(t, 0), (t + .12, 1), (5.0, 1), (5.4, 0)])}'
        f'<g>{anim_tf("scale", [(t, .2), (t + .18, 1.25), (t + .32, 1)])}'
        f'<circle r="40" fill="#120a14" stroke="#ff7a18" stroke-width="2.5" filter="url(#glow)"/>'
        f'<circle r="33" fill="none" stroke="#ff7a18" stroke-opacity=".4" stroke-dasharray="3 5"/>'
        f'<text y="15" text-anchor="middle" font-family="{JP}" font-size="44" font-weight="900" fill="#ffe8cc" filter="url(#glow)">{kanji}</text>'
        '</g></g></g>')
add(f'<g opacity="0">{window(2.2, 5.0, .3, .4)}<text x="58" y="206" font-family="{JP}" font-size="18" font-weight="700" letter-spacing="8" fill="#ffb47a">印を結ぶ…</text></g>')


# ---------------------------------------------------------------- 術 names
def jutsu(name, cmd, t_in, t_out):
    cw = len(cmd) * 10.2 + 26
    return (f'<g opacity="0">{window(t_in, t_out, .3, .35)}<g>{anim_tf("translate", [(t_in, "-40 0"), (t_in + .35, "0 0")])}'
            f'<text x="62" y="205" font-family="{JP}" font-size="78" font-weight="900" fill="url(#fire)" stroke="#0b0a10" stroke-width="5" '
            f'paint-order="stroke" filter="url(#ink)">{name}</text>'
            f'<rect x="66" y="228" width="{cw:.0f}" height="32" rx="7" fill="#ff7a18" fill-opacity=".14" stroke="#ff7a18"/>'
            f'<text x="80" y="250" font-family="{MONO}" font-size="17" font-weight="700" fill="#ffd8a8">{cmd}</text></g></g>')


add(jutsu('分身の術', '$ git branch ×4', 5.2, 9.8))
add(jutsu('合体の術', '$ git merge --all', 10.0, 11.45))

# ---------------------------------------------------------------- shuriken + slash
star = 'M0 -22 L5 -5 L22 0 L5 5 L0 22 L-5 5 L-22 0 L-5 -5 Z'
ghosts = ''.join(f'<g transform="translate({-off} 0)" opacity="{op}"><path d="{star}" fill="#ced4da"/></g>' for off, op in ((34, .25), (66, .12)))
add(f'<g opacity="0">{anim("opacity", [(11.55, 0), (11.6, 1), (12.15, 1), (12.2, 0)])}'
    f'<g>{anim_tf("translate", [(11.55, "-80 260"), (12.15, "1300 120")])}{ghosts}'
    f'<g><path d="{star}" fill="#adb5bd" stroke="#495057" stroke-width="1.5"/><circle r="4.5" fill="#212529"/>'
    '<animateTransform attributeName="transform" type="rotate" values="0;360" dur=".22s" repeatCount="indefinite"/></g></g></g>')
add(f'<g transform="translate(320 214) rotate(-14)"><g opacity="0">{anim("opacity", [(11.95, 0), (11.97, 1), (12.3, 1), (12.7, 0)])}'
    f'<g>{anim_tf("scale", [(11.95, "0 1"), (12.08, "1 1")])}<ellipse rx="330" ry="3" fill="#ffffff" filter="url(#glow)"/></g></g></g>')

# ---------------------------------------------------------------- name reveal: CATOUIS + hanko + tagline
add(f'<clipPath id="reveal"><rect x="40" y="90" height="160" width="0">{anim("width", [(12.1, 0), (12.4, 560), (FADE[1], 560), (FADE[1] + .01, 0)])}</rect></clipPath>')
add(f'<g opacity="0">{window(12.1, FADE[0], .05, FADE[1] - FADE[0])}<g clip-path="url(#reveal)">'
    '<path d="M48 176 C180 150 380 196 548 160 L556 206 C390 232 190 196 44 214 Z" fill="#a51111" opacity=".9" filter="url(#brush)"/>'
    f'<text x="60" y="206" font-family="{JP}" font-size="100" font-weight="900" letter-spacing="2" fill="url(#fire)" stroke="#0b0a10" '
    'stroke-width="7" paint-order="stroke" filter="url(#ink)">CATOUIS</text></g></g>')
add(f'<g transform="translate(548 118) rotate(-7)"><g opacity="0">{window(12.9, FADE[0], .05, FADE[1] - FADE[0])}'
    f'<g>{anim_tf("scale", [(12.9, 2.4), (13.05, .9), (13.18, 1)])}'
    '<rect x="-27" y="-27" width="54" height="54" rx="7" fill="#d9302c" filter="url(#ink)"/>'
    '<rect x="-22" y="-22" width="44" height="44" rx="4" fill="none" stroke="#fff5f5" stroke-width="1.6" opacity=".85"/>'
    f'<text y="12" text-anchor="middle" font-family="{JP}" font-size="32" font-weight="900" fill="#fff5f5">猫</text></g></g></g>')
add(f'<g opacity="0">{window(13.3, FADE[0], .6, FADE[1] - FADE[0])}'
    f'<text x="66" y="262" font-family="{JP}" font-size="30" font-weight="700" letter-spacing="7" fill="#ffe8cc">コードの里の忍</text>'
    '<rect x="66" y="276" width="330" height="2" fill="url(#rule)"/>'
    f'<text x="66" y="306" font-family="{JP}" font-size="19" letter-spacing="3" fill="#d0bfb0">AIと共に、作り続ける。</text></g>')

# ---------------------------------------------------------------- maple leaves on the wind (foreground)
for _ in range(18):
    y0 = rnd.uniform(20, 380)
    dur = rnd.uniform(6, 11)
    c = rnd.choice(['#ff6b1a', '#e8590c', '#ffa94d', '#c92a2a'])
    add(f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="{W + 30} {y0:.0f};{W / 2:.0f} {y0 + rnd.uniform(-60, 40):.0f};-40 {y0 + rnd.uniform(-40, 80):.0f}" '
        f'dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/>'
        f'<g><path d="M0 -7 C5 -3 5 3 0 7 C-5 3 -5 -3 0 -7 Z M0 7 v4" fill="{c}" stroke="{c}" stroke-width=".8"/>'
        f'<animateTransform attributeName="transform" type="rotate" values="0;360" dur="{rnd.uniform(1.5, 3.5):.1f}s" repeatCount="indefinite"/></g></g>')

add('</g>')  # shake
add('</g>')  # clip
add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="none" stroke="#ff7a18" stroke-opacity=".45" stroke-width="2"/>')
add('</svg>')

dest = ROOT / 'assets' / 'ninja.svg'
dest.write_text('\n'.join(out) + '\n', encoding='utf-8')
print(f'wrote {dest} ({dest.stat().st_size // 1024} KB)')
