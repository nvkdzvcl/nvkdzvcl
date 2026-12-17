"""Shared pieces for the ninja-themed profile assets: palette, fonts, filters, the ninja-cat sprite, helpers."""
import json
import math
import os
import urllib.request

JP = "'Yu Mincho','YuMincho','Hiragino Mincho ProN','Noto Serif JP','Noto Serif CJK JP','MS PMincho',serif"
JP_SANS = "'Yu Gothic','YuGothic','Hiragino Sans','Noto Sans JP','Noto Sans CJK JP','Meiryo',sans-serif"
MONO = 'Cascadia Code,Fira Code,Consolas,Menlo,monospace'

INK, PANEL, PANEL2 = '#0b0a10', '#140c1c', '#1d1226'
ORANGE, EMBER, GOLD, RED = '#ff7a18', '#c2410c', '#ffd43b', '#d9302c'
PAPER, PAPER_EDGE, INK_TEXT, INK_SOFT = '#f3e3c3', '#d9c08f', '#2b1d14', '#6b4f3a'
CHAKRA, CHAKRA_LIGHT, CREAM = '#4dabf7', '#a5d8ff', '#ffe8cc'


def defs(*extra):
    """Common gradients and filters; ids are stable so every asset can reuse them."""
    return ('<defs>'
            '<linearGradient id="fire" x1="0" x2="1" spreadMethod="reflect"><stop offset="0" stop-color="#ffe066"/>'
            '<stop offset=".45" stop-color="#ff922b"/><stop offset="1" stop-color="#f03e3e"/>'
            '<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="5s" repeatCount="indefinite"/></linearGradient>'
            '<linearGradient id="nightsky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#07070d"/><stop offset=".6" stop-color="#140c1c"/><stop offset="1" stop-color="#2b1020"/></linearGradient>'
            '<radialGradient id="moon" cx=".42" cy=".38"><stop stop-color="#ffe3b3"/><stop offset=".55" stop-color="#ff9f43"/><stop offset="1" stop-color="#e8590c"/></radialGradient>'
            '<radialGradient id="moonglow"><stop offset=".5" stop-color="#ff6b1a" stop-opacity=".3"/><stop offset="1" stop-color="#ff6b1a" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="brushline" x1="0" x2="1"><stop stop-color="#d9302c"/><stop offset=".7" stop-color="#d9302c" stop-opacity=".6"/><stop offset="1" stop-color="#d9302c" stop-opacity="0"/></linearGradient>'
            '<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            '<filter id="bigglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            '<filter id="ink" x="-5%" y="-20%" width="110%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".045" numOctaves="2" seed="7" result="n"/>'
            '<feDisplacementMap in="SourceGraphic" in2="n" scale="5" xChannelSelector="R" yChannelSelector="G"/></filter>'
            '<filter id="brush" x="-5%" y="-40%" width="110%" height="180%"><feTurbulence type="fractalNoise" baseFrequency=".02 .2" numOctaves="3" seed="3" result="n"/>'
            '<feDisplacementMap in="SourceGraphic" in2="n" scale="14" xChannelSelector="R" yChannelSelector="G"/></filter>'
            '<filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="2" result="n"/>'
            '<feColorMatrix in="n" type="matrix" values="0 0 0 0 .42  0 0 0 0 .31  0 0 0 0 .2  0 0 0 .09 0" result="g"/>'
            '<feComposite in="g" in2="SourceGraphic" operator="in" result="t"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="t"/></feMerge></filter>'
            + ninja_sprite() + ''.join(extra) + '</defs>')


# ---------------------------------------------------------------- the ninja cat (8 x 12 pixels, 7px each -> 56 x 84)
# Cloaked look: high indigo collar hides the lower face, narrowed amber eyes, crescent-moon pattern, orange lining.
NINJA = ['m......m',
         'mmmmmmmm',
         'kkkkkkkk',   # headband (metal plate drawn on top)
         'mmmmmmmm',
         'mAmmmmAm',   # amber eyes
         'CCCCCCCC',   # high collar
         'CcCCCCcC',
         'CCCLLCCC',   # cloak, open at the front to show the orange lining
         'CCCLLCCC',
         'CCCLLCCC',
         'CCCLLCCC',
         'CCCLLCCC']
NINJA_PAL = {'m': '#cba6f7', 'k': '#1f2433', 'A': '#cba6f7', 'C': '#232a52', 'c': '#323b70', 'L': '#ff7a18'}
SPRITE_W, SPRITE_H = 56, 84
# outer arc goes the long way round the left; the inner arc bulges left too, leaving a thick crescent opening right
CRESCENT = 'M2 -3.9 A4.4 4.4 0 1 0 2 3.9 A4.1 4.1 0 0 1 2 -3.9 Z'


def _morph(frames, dur):
    return f'<animate attributeName="d" values="{";".join(frames + frames[:1])}" dur="{dur}s" repeatCount="indefinite"/>'


def ninja_sprite(sprite_id='ninja'):
    s = 7
    cells, eyes = [], []
    for r, row in enumerate(NINJA):
        for c, ch in enumerate(row):
            if ch == '.':
                continue
            cells.append(f'<rect x="{c * s}" y="{r * s}" width="{s}" height="{s}" fill="{NINJA_PAL[ch]}"/>')
            if ch == 'A':  # narrowed amber eye with a cat-slit pupil
                eyes.append(f'<rect x="{c * s}" y="{r * s + 2.5}" width="{s}" height="3.5" fill="#ffb300"/>'
                            f'<rect x="{c * s + 2.75}" y="{r * s + 2}" width="1.5" height="4.5" fill="#11111b"/>')
    brows = ''.join(f'<path d="M{c * s} {3 * s + 3 + (0 if c < 4 else 3)} L{c * s + s} {3 * s + 3 + (3 if c < 4 else 0)} V{3 * s + 7} H{c * s} Z" fill="#4c3575"/>'
                    for c in (1, 6))
    collar = '<rect x="0" y="35" width="56" height="2" fill="#4a5599"/>'
    moons = ''.join(f'<path transform="translate({x} {y})" d="{CRESCENT}" fill="#ffd43b"/>'
                    for x, y in ((9, 58), (47, 52), (11, 77), (46, 72), (29, 44)))
    # the cape billows behind the cat (replaces the old scarf)
    cape = ['M4 38 C-14 42 -30 52 -44 66 C-38 72 -36 80 -40 86 L6 86 Z',
            'M4 38 C-16 46 -34 50 -52 60 C-44 68 -44 78 -50 84 L6 86 Z',
            'M4 38 C-12 40 -28 56 -40 70 C-34 76 -30 82 -34 87 L6 86 Z']
    cape_moons = ''.join(f'<path transform="translate({x} {y})" d="{CRESCENT}" fill="#ffd43b" opacity=".75"/>' for x, y in ((-16, 66), (-30, 78)))
    tail1 = ['M1 15 C-10 10 -20 16 -32 12 L-30 18 C-20 21 -10 18 1 21 Z',
             'M1 15 C-10 18 -22 10 -34 16 L-31 22 C-20 17 -10 22 1 21 Z']
    tail2 = ['M1 17 C-8 18 -16 24 -26 22 L-24 28 C-14 28 -8 23 1 21 Z',
             'M1 17 C-8 14 -18 18 -28 16 L-25 22 C-16 24 -8 21 1 21 Z']
    return (f'<g id="{sprite_id}">'
            f'<g><path fill="#1a1f40" stroke="#ff7a18" stroke-width="1.6" stroke-linejoin="round" d="{cape[0]}">{_morph(cape, 1.3)}</path>{cape_moons}</g>'
            f'<path fill="#1f2433" d="{tail1[0]}">{_morph(tail1, .8)}</path>'
            f'<path fill="#1f2433" d="{tail2[0]}">{_morph(tail2, .9)}</path>'
            f'<g shape-rendering="crispEdges">{"".join(cells)}{collar}</g>{brows}{moons}'
            f'<g filter="url(#glow)">{"".join(eyes)}<animate attributeName="opacity" values="1;1;0;1" keyTimes="0;.92;.96;1" dur="3.2s" repeatCount="indefinite"/></g>'
            '<rect x="15" y="14.5" width="26" height="6" rx="1" fill="#ced4da" stroke="#868e96" stroke-width=".6"/>'
            f'<text x="28" y="19.8" text-anchor="middle" font-family="{MONO}" font-size="6.5" font-weight="900" fill="#1f2433">&lt;/&gt;</text>'
            '</g>')


# ---------------------------------------------------------------- small drawing helpers
SHURIKEN = 'M0 -22 L5 -5 L22 0 L5 5 L0 22 L-5 5 L-22 0 L-5 -5 Z'


def shuriken(x, y, scale=1.0, spin=2.4, fill='#adb5bd'):
    return (f'<g transform="translate({x} {y}) scale({scale})"><g><path d="{SHURIKEN}" fill="{fill}" stroke="#495057" stroke-width="1.5"/>'
            f'<circle r="4.5" fill="{INK}"/><animateTransform attributeName="transform" type="rotate" values="0;360" dur="{spin}s" repeatCount="indefinite"/></g></g>')


def kunai(x, y, angle=0, scale=1.0, wrap='#d9302c'):
    """Kunai with its tip at (0,0) pointing up before rotation."""
    return (f'<g transform="translate({x} {y}) rotate({angle}) scale({scale})">'
            '<path d="M0 0 L7 26 L0 32 L-7 26 Z" fill="#ced4da" stroke="#495057" stroke-width="1"/><path d="M0 2 L0 30" stroke="#868e96" stroke-width="1"/>'
            f'<rect x="-3" y="32" width="6" height="22" fill="{wrap}"/>'
            + ''.join(f'<path d="M-3 {35 + i * 5} L3 {38 + i * 5}" stroke="#7a1d1b" stroke-width="1.2"/>' for i in range(4)) +
            '<circle cy="60" r="5" fill="none" stroke="#868e96" stroke-width="2.4"/></g>')


def hanko(x, y, text, size=48, angle=-6, color=RED):
    fs = size * .62 if len(text) == 1 else size * .36
    rough = ' filter="url(#ink)"' if size >= 40 else ''  # the ink wobble eats small glyphs
    return (f'<g transform="translate({x} {y}) rotate({angle})"><g{rough}>'
            f'<rect x="{-size / 2}" y="{-size / 2}" width="{size}" height="{size}" rx="{size * .13:.1f}" fill="{color}"/>'
            f'<rect x="{-size * .4}" y="{-size * .4}" width="{size * .8}" height="{size * .8}" rx="{size * .08:.1f}" fill="none" stroke="#fff5f5" stroke-width="{size * .03:.1f}" opacity=".85"/>'
            f'<text y="{fs * .36:.1f}" text-anchor="middle" font-family="{JP}" font-size="{fs:.1f}" font-weight="900" fill="#fff5f5">{text}</text></g></g>')


def ago_jp(stamp, now):
    import datetime as dt
    days = (now - dt.datetime.fromisoformat(stamp.replace('Z', '+00:00'))).days
    if days < 1:
        return '今日'
    if days < 30:
        return f'{days}日前'
    if days < 365:
        return f'{days // 30}ヶ月前'
    return f'{days // 365}年前'


def svg_open(w, h, title, desc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{title}</title><desc id="d">{desc}</desc>')


# ---------------------------------------------------------------- GitHub GraphQL
def graphql(query, variables):
    req = urllib.request.Request('https://api.github.com/graphql',
                                 data=json.dumps({'query': query, 'variables': variables}).encode(),
                                 headers={'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'],
                                          'User-Agent': 'Catouis-profile', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=45) as response:
        payload = json.load(response)
    if payload.get('errors'):
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    return payload['data']


def exp_cdf(x):
    return 1 - 2 ** -x


def log_cdf(x):
    return x / (1 + x)


def polar(cx, cy, r, i, n):
    a = -math.pi / 2 + 2 * math.pi * i / n
    return cx + r * math.cos(a), cy + r * math.sin(a)
