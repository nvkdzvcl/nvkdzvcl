"""Render assets/tet.svg — a 24s looping Tết story built from real contribution data.

Story: Catouis tags & pushes the new year -> 3, 2, 1 countdown -> giao thừa fireworks and a popping
firecracker string -> a hoa mai tree blooms, one blossom per day with contributions (oldest near the
trunk, newest at the tips) -> "Chúc Mừng Năm Mới" -> a lì xì envelope tagged with the year's
contribution count falls -> fade out, repeat.
"""
import json
import math
import os
import random
from pathlib import Path
import urllib.request

from lunar import upcoming_tet

USER = os.environ.get('PROFILE_USER', 'nvkdzvcl')
TOKEN = os.environ['GITHUB_TOKEN']
OUT = Path(os.environ.get('TET_OUT', 'assets/tet.svg'))
YEAR, TET_DAY, CANCHI = upcoming_tet()

QUERY = '''query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  totalContributions weeks { contributionDays { date contributionCount contributionLevel } } } } } }'''
req = urllib.request.Request('https://api.github.com/graphql',
                             data=json.dumps({'query': QUERY, 'variables': {'login': USER}}).encode(),
                             headers={'Authorization': 'Bearer ' + TOKEN, 'User-Agent': 'Catouis-profile',
                                      'Content-Type': 'application/json'})
with urllib.request.urlopen(req, timeout=45) as response:
    payload = json.load(response)
if payload.get('errors'):
    raise SystemExit(f"GraphQL error: {payload['errors']}")
cal = payload['data']['user']['contributionsCollection']['contributionCalendar']
days = [d for w in cal['weeks'] for d in w['contributionDays']]
TOTAL = cal['totalContributions']
lit_days = [d for d in days if d['contributionLevel'] != 'NONE']
LIT = len(lit_days)

# ---------------------------------------------------------------- timeline helpers
T = 24.0
FADE = (21.4, 22.8)
W, H, FLOOR = 1200, 420, 382
SANS = 'Segoe UI,Ubuntu,Helvetica,Arial,sans-serif'
MONO = 'Cascadia Code,Fira Code,Consolas,Menlo,monospace'
rnd = random.Random(2027)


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


def show(t_in, dur_in=.25):
    return anim('opacity', [(t_in, 0), (t_in + dur_in, 1), (FADE[0], 1), (FADE[1], 0)])


out = []
add = out.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">')
add(f'<title id="t">Chúc Mừng Năm Mới — Xuân {CANCHI} {YEAR}</title>')
add(f'<desc id="d">Animated Tết story: a pixel cat counts down to the new year, fireworks and firecrackers burst, and a hoa mai tree '
    f'blooms with one blossom for each day of GitHub contributions. A lì xì envelope falls, tagged {TOTAL:,} contributions.</desc>')
add('''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#14040b"/><stop offset=".55" stop-color="#35091a"/><stop offset="1" stop-color="#5a1226"/></linearGradient>
<radialGradient id="warm" cx=".55" cy=".6" r=".7"><stop stop-color="#fab387" stop-opacity=".18"/><stop offset="1" stop-color="#fab387" stop-opacity="0"/></radialGradient>
<radialGradient id="halo"><stop stop-color="#ffd43b" stop-opacity=".4"/><stop offset="1" stop-color="#ffd43b" stop-opacity="0"/></radialGradient>
<linearGradient id="gold" x1="0" x2="1" spreadMethod="reflect">
  <stop offset="0" stop-color="#ffe066"/><stop offset=".35" stop-color="#fab005"/><stop offset=".65" stop-color="#ff6b6b"/><stop offset="1" stop-color="#ffe066"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="4s" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="lantern" x1="0" x2="1"><stop stop-color="#a50e2d"/><stop offset=".45" stop-color="#ff3b4e"/><stop offset="1" stop-color="#a50e2d"/></linearGradient>
<linearGradient id="pot" x1="0" x2="1"><stop stop-color="#cfd8f0"/><stop offset=".5" stop-color="#ffffff"/><stop offset="1" stop-color="#b8c4e6"/></linearGradient>
<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="bigglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<g id="mai">''' + ''.join(f'<ellipse cy="-4.2" rx="2.9" ry="4.4" fill="#ffd43b" transform="rotate({a})"/>' for a in range(0, 360, 72)) +
    '''<circle r="2.4" fill="#f08c00"/>''' + ''.join(f'<circle cx="{2.6 * math.cos(math.radians(a)):.1f}" cy="{2.6 * math.sin(math.radians(a)):.1f}" r=".7" fill="#e8590c"/>' for a in range(0, 360, 60)) + '''</g>
<clipPath id="frame"><rect width="1200" height="420" rx="22"/></clipPath>
</defs>''')
add('<g clip-path="url(#frame)">')
add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/><rect width="{W}" height="{H}" fill="url(#warm)"/>')
for _ in range(45):
    x, y, r, d = rnd.uniform(5, W - 5), rnd.uniform(8, 260), rnd.uniform(.5, 1.5), rnd.uniform(1.5, 4.5)
    add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#ffe8cc"><animate attributeName="opacity" values="1;.1;1" dur="{d:.1f}s" begin="-{rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/></circle>')

# floor
add(f'<rect x="0" y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="#2a0611"/><rect x="0" y="{FLOOR}" width="{W}" height="3" fill="#fab005" opacity=".7"/>')
add(''.join(f'<path d="M{x} {FLOOR + 14} l8 -6 l8 6 l-8 6 Z" fill="#fab005" opacity=".18"/>' for x in range(10, W, 40)))

# ---------------------------------------------------------------- hoa mai tree in a ceramic pot
MX, POT_TOP = 650, 330
segments = []  # (x1, y1, cx, cy, x2, y2, width, depth, dist_from_root)


def grow(x, y, ang, length, width, depth, dist):
    a = math.radians(ang)
    x2, y2 = x + length * math.cos(a), y - length * math.sin(a)
    bend = rnd.uniform(-.25, .25) * length
    cx, cy = (x + x2) / 2 + bend * math.sin(a), (y + y2) / 2 + bend * math.cos(a)
    segments.append((x, y, cx, cy, x2, y2, width, depth, dist))
    if depth == 5:
        return
    kids = 3 if depth in (1, 2) and rnd.random() < .45 else 2
    spread = [-1, 1] if kids == 2 else [-1, 0, 1]
    for k in spread:
        na = ang + k * rnd.uniform(22, 38) + rnd.uniform(-8, 8)
        na = min(max(na, 18), 162)
        grow(x2, y2, na, length * rnd.uniform(.68, .8), max(width * .62, 1.6), depth + 1, dist + length)


grow(MX, POT_TOP, 90 + rnd.uniform(-4, 4), 88, 15, 0, 0)
segs_svg = []
for x1, y1, cx, cy, x2, y2, w, d, _ in segments:
    segs_svg.append(f'<path d="M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {x2:.1f} {y2:.1f}" stroke="{"#4a2a1a" if d < 2 else "#5c3824"}" '
                    f'stroke-width="{w:.1f}" stroke-linecap="round" fill="none"/>')
add(f'<ellipse cx="{MX}" cy="190" rx="250" ry="170" fill="url(#halo)" opacity="0">{anim("opacity", [(6.4, 0), (10.5, .55), (FADE[0], .55), (FADE[1], 0)])}</ellipse>')
add('<g>' + ''.join(segs_svg) + '</g>')

# candidate blossom spots along twigs, ordered trunk -> tips
spots = []
for x1, y1, cx, cy, x2, y2, w, d, dist in segments:
    if d < 2:
        continue
    seg_len = math.dist((x1, y1), (x2, y2))
    for t in (.25, .5, .75, 1.0):
        px = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx + t ** 2 * x2
        py = (1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy + t ** 2 * y2
        spots.append((dist + t * seg_len + rnd.uniform(-6, 6), px + rnd.uniform(-5, 5), py + rnd.uniform(-5, 5)))
spots.sort()
n = max(LIT, 1)
chosen = [spots[round(i * (len(spots) - 1) / max(n - 1, 1))] for i in range(min(n, len(spots)))]
chosen_ids = {id(s) for s in chosen}
SCALE = {'FIRST_QUARTILE': 1.0, 'SECOND_QUARTILE': 1.18, 'THIRD_QUARTILE': 1.36, 'FOURTH_QUARTILE': 1.55}
B0, B1 = 6.5, 10.4
flowers = []
for i, (spot, day) in enumerate(zip(chosen, lit_days)):
    _, x, y = spot
    t = B0 + (B1 - B0) * i / max(len(chosen) - 1, 1)
    sc = SCALE[day['contributionLevel']]
    flowers.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({rnd.randint(0, 72)})"><g>'
                   f'{anim_tf("scale", [(t, 0), (t + .22, sc * 1.25), (t + .4, sc)])}<use href="#mai"/></g></g>')
buds = ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.9" fill="#8fbc5a"/>' for s in spots[::2] if id(s) not in chosen_ids for _, x, y in [s])
add(f'<g>{buds}</g>')
add(f'<g>{anim("opacity", [(FADE[0], 1), (FADE[1], 0)])}{"".join(flowers)}</g>')

# little lì xì envelopes hanging on branch tips
tips = sorted((s for s in segments if s[7] == 4), key=lambda s: s[4])
for k, s in enumerate(tips[1::max(len(tips) // 6, 1)][:6]):
    x, y = s[4], s[5]
    add(f'<g><line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y + 10:.1f}" stroke="#fab005" stroke-width="1"/>'
        f'<rect x="{x - 5:.1f}" y="{y + 10:.1f}" width="10" height="14" rx="1.5" fill="#e03131"/><rect x="{x - 5:.1f}" y="{y + 14:.1f}" width="10" height="2" fill="#fab005"/>'
        f'<animateTransform attributeName="transform" type="rotate" values="-8 {x:.1f} {y:.1f};8 {x:.1f} {y:.1f};-8 {x:.1f} {y:.1f}" dur="{2.2 + k * .3:.1f}s" repeatCount="indefinite"/></g>')

# ceramic pot (blue & white)
add(f'<path d="M{MX - 68} {POT_TOP} H{MX + 68} L{MX + 54} {FLOOR - 4} H{MX - 54} Z" fill="url(#pot)"/>'
    f'<rect x="{MX - 74}" y="{POT_TOP - 6}" width="148" height="11" rx="4" fill="#e7ecfa"/>'
    f'<path d="M{MX - 64} {POT_TOP + 14} H{MX + 64}" stroke="#3b5bdb" stroke-width="3"/>'
    f'<path d="M{MX - 56} {FLOOR - 14} H{MX + 56}" stroke="#3b5bdb" stroke-width="3"/>'
    + ''.join(f'<path d="M{MX + dx} {POT_TOP + 32} q8 -10 16 0 q-8 10 -16 0 M{MX + dx + 8} {POT_TOP + 22} v20" stroke="#3b5bdb" stroke-width="2" fill="none"/>' for dx in (-44, -8, 28)) +
    f'<rect x="{MX - 60}" y="{FLOOR - 4}" width="120" height="6" rx="2" fill="#7a2e1a"/>')

# ---------------------------------------------------------------- lanterns
def lantern(x, top, length, dur, phase):
    return (f'<g><line x1="{x}" y1="0" x2="{x}" y2="{top + length}" stroke="#fab005" stroke-width="1.5"/>'
            f'<g filter="url(#glow)"><rect x="{x - 12}" y="{top + length}" width="24" height="6" rx="2" fill="#fab005"/>'
            f'<ellipse cx="{x}" cy="{top + length + 32}" rx="30" ry="28" fill="url(#lantern)"/>'
            + ''.join(f'<path d="M{x + dx} {top + length + 6} Q{x + dx * 1.9} {top + length + 32} {x + dx} {top + length + 58}" stroke="#7a0a1f" stroke-width="1.2" fill="none"/>' for dx in (-14, 0, 14)) +
            f'<rect x="{x - 12}" y="{top + length + 56}" width="24" height="6" rx="2" fill="#fab005"/></g>'
            f'<text x="{x}" y="{top + length + 39}" text-anchor="middle" font-family="{SANS}" font-size="17" font-weight="800" fill="#ffe066">Phúc</text>'
            + ''.join(f'<line x1="{x + dx}" y1="{top + length + 62}" x2="{x + dx}" y2="{top + length + 84}" stroke="#fab005" stroke-width="1.6"/>' for dx in (-6, -2, 2, 6)) +
            f'<animateTransform attributeName="transform" type="rotate" values="-5 {x} 0;5 {x} 0;-5 {x} 0" dur="{dur}s" begin="{phase}s" repeatCount="indefinite"/></g>')


add(lantern(865, 0, 6, 3.2, 0))
add(lantern(1160, 0, 22, 2.8, -1))

# ---------------------------------------------------------------- firecracker string (dây pháo)
FX = 478
add(f'<path d="M{FX} 0 V250" stroke="#7a4f2e" stroke-width="2"/>')
add(f'<g filter="url(#glow)"><path d="M{FX - 12} 6 h24 l-4 22 h-16 Z" fill="#e03131"/><text x="{FX}" y="22" text-anchor="middle" font-family="{SANS}" font-size="10" font-weight="800" fill="#ffe066">Lộc</text></g>')
for i in range(15):
    y = 36 + i * 14
    side = -1 if i % 2 == 0 else 1
    t_pop = 8.3 - i * .13            # pops from the bottom up
    x = FX + side * 6
    add(f'<g>{anim("opacity", [(t_pop, 1), (t_pop + .04, 0), (FADE[1], 0), (FADE[1] + .02, 1)])}'
        f'<rect x="{x - 4}" y="{y}" width="8" height="18" rx="2" fill="#e03131" transform="rotate({side * 25} {x} {y + 9})"/>'
        f'<rect x="{x - 4}" y="{y + 7}" width="8" height="3" fill="#fab005" transform="rotate({side * 25} {x} {y + 9})"/></g>')
    add(f'<g transform="translate({x} {y + 9})"><g opacity="0">{anim("opacity", [(t_pop, 0), (t_pop + .03, 1), (t_pop + .3, 0)])}'
        f'<g>{anim_tf("scale", [(t_pop, .3), (t_pop + .3, 1.4)])}<polygon points="0,-14 3,-4 14,0 3,4 0,14 -3,4 -14,0 -3,-4" fill="#ffe066" filter="url(#glow)"/></g></g></g>')
# red paper confetti from the popping crackers
for i in range(26):
    t0 = rnd.uniform(6.5, 8.6)
    x0, y0 = FX + rnd.uniform(-10, 10), rnd.uniform(40, 240)
    dx, rot = rnd.uniform(-90, 90), rnd.randint(180, 720)
    add(f'<g opacity="0">{anim("opacity", [(t0, 0), (t0 + .05, 1), (t0 + 2.2, 1), (t0 + 3, 0)])}<g>'
        f'{anim_tf("translate", [(t0, f"{x0:.0f} {y0:.0f}"), (t0 + 3, f"{x0 + dx:.0f} {FLOOR - 4}")])}'
        f'<rect x="-3" y="-1.5" width="6" height="3" fill="{rnd.choice(["#e03131", "#ff6b6b", "#fab005"])}">'
        f'<animateTransform attributeName="transform" type="rotate" values="0;{rot}" dur="1.4s" repeatCount="indefinite"/></rect></g></g>')

# ---------------------------------------------------------------- Catouis in a red áo dài + laptop + terminal
CAT = ['m......m', 'mkkkkkkm', 'myyyyyym', 'mmmmmmmm', 'mEmmmmEm', 'mpmmmmpm', '.mmmmmm.', '.rrrrrr.', 'rrryrrrr', 'rrrrrrrr', 'rrryrrrr', 'mm.mm.mm']
PAL = {'m': '#cba6f7', 'k': '#1e3a8a', 'y': '#fab005', 'r': '#e03131', 'p': '#f5a3b5', 'E': '#11111b'}
s, CX = 6, 196
CY = FLOOR - 4 - len(CAT) * s
cells, eyes = [], []
for r, row in enumerate(CAT):
    for c, ch in enumerate(row):
        if ch != '.':
            (eyes if ch == 'E' else cells).append(f'<rect x="{CX + c * s}" y="{CY + r * s}" width="{s}" height="{s}" fill="{PAL[ch]}"/>')
GIFT_LAND = 14.3
hop = [(6.1, '0 0'), (6.3, '0 -14'), (6.5, '0 0'),  # startled by the giao thừa bang
       (GIFT_LAND + .2, '0 0'), (GIFT_LAND + .45, '0 -26'), (GIFT_LAND + .7, '0 0'), (GIFT_LAND + .9, '0 -16'), (GIFT_LAND + 1.1, '0 0')]
add(f'<g shape-rendering="crispEdges"><g>{anim_tf("translate", hop)}{"".join(cells)}'
    f'<g>{"".join(eyes)}<animate attributeName="opacity" values="1;1;0;1" keyTimes="0;.9;.95;1" dur="3.5s" repeatCount="indefinite"/></g></g></g>')
LX = 252
add(f'<g><rect x="{LX}" y="{FLOOR - 50}" width="62" height="40" rx="4" fill="#45475a"/>'
    f'<rect x="{LX + 4}" y="{FLOOR - 46}" width="54" height="32" rx="2" fill="#11111b"/>'
    f'<rect x="{LX + 4}" y="{FLOOR - 46}" width="54" height="32" rx="2" fill="#ffd43b" opacity=".15"><animate attributeName="opacity" values=".1;.3;.1" dur="1.3s" repeatCount="indefinite"/></rect>'
    + ''.join(f'<rect x="{LX + 9}" y="{FLOOR - 41 + i * 7}" width="{w}" height="3" rx="1.5" fill="{c}"/>' for i, (w, c) in enumerate([(30, '#ffd43b'), (40, '#ff6b6b'), (22, '#a6e3a1'), (34, '#fab387')])) +
    f'<path d="M{LX - 8} {FLOOR - 10} H{LX + 70} L{LX + 64} {FLOOR - 4} H{LX - 2} Z" fill="#585b70"/></g>')

BX, BY, BW, BH = 30, 58, 420, 150
add(f'<g filter="url(#glow)" opacity=".95"><rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="12" fill="#14040b" stroke="#fab005" stroke-opacity=".6"/></g>')
add(f'<path d="M{BX + 200} {BY + BH} l18 22 l8 -22" fill="#14040b" stroke="#fab005" stroke-opacity=".6"/><rect x="{BX + 199}" y="{BY + BH - 2}" width="28" height="4" fill="#14040b"/>')
add(f'<circle cx="{BX + 18}" cy="{BY + 16}" r="5" fill="#f38ba8"/><circle cx="{BX + 34}" cy="{BY + 16}" r="5" fill="#f9e2af"/><circle cx="{BX + 50}" cy="{BY + 16}" r="5" fill="#a6e3a1"/>'
    f'<text x="{BX + BW / 2}" y="{BY + 21}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="#a6adc8">catouis@giao-thua: ~/{YEAR}</text>')
CH = 8.6
lines = [
    (0.5, 1.9, [('#a6e3a1', '$ '), ('#fde2e4', f'git tag -a v{YEAR} -m '), ('#ffe066', f'"Xuân {CANCHI}"')]),
    (2.2, 3.0, [('#a6e3a1', '$ '), ('#fde2e4', 'git push origin --tags')]),
    (3.3, 3.3, [('#89dceb', '→ '), ('#fde2e4', 'đếm ngược tới giao thừa…')]),
    (10.4, 10.4, [('#ffd43b', '✿ '), ('#ffd43b', 'năm mới deployed. an khang thịnh vượng!')]),
]
for i, (t0, t1, parts) in enumerate(lines):
    y = BY + 50 + i * 26
    length = sum(len(t) for _, t in parts) * CH + 4
    spans = ''.join(f'<tspan fill="{c}">{t}</tspan>' for c, t in parts)
    add(f'<clipPath id="tl{i}"><rect x="{BX + 16}" y="{y - 16}" height="22" width="0">'
        f'{anim("width", [(t0, 0), (max(t1, t0 + .05), length), (FADE[1], length), (FADE[1] + .01, 0)])}</rect></clipPath>')
    add(f'<text x="{BX + 18}" y="{y}" font-family="{MONO}" font-size="14.5" xml:space="preserve" clip-path="url(#tl{i})">{spans}</text>')
ends = [sum(len(t) for _, t in parts) * CH for _, _, parts in lines]
cursor = [(0, '0 0'), (0.5, '0 0'), (1.9, f'{ends[0]:.0f} 0'), (2.05, '0 26'), (2.2, '0 26'), (3.0, f'{ends[1]:.0f} 26'),
          (3.3, '0 78'), (10.4, '0 104'), (10.45, f'{ends[3]:.0f} 104'), (FADE[1], f'{ends[3]:.0f} 104'), (FADE[1] + .01, '0 0')]
add(f'<rect x="{BX + 18}" y="{BY + 34}" width="8" height="18" fill="#ffd43b">'
    f'<animate attributeName="opacity" values="1;0;1" dur="1s" calcMode="discrete" repeatCount="indefinite"/>{anim_tf("translate", cursor)}</rect>')

# ---------------------------------------------------------------- 3 · 2 · 1 countdown
for k, (num, t0) in enumerate([('3', 3.6), ('2', 4.45), ('1', 5.3)]):
    add(f'<g transform="translate({MX} 215)"><g opacity="0">{anim("opacity", [(t0, 0), (t0 + .1, 1), (t0 + .6, 1), (t0 + .8, 0)])}'
        f'<g>{anim_tf("scale", [(t0, 1.8), (t0 + .25, 1), (t0 + .8, .85)])}'
        f'<text y="40" text-anchor="middle" font-family="{SANS}" font-size="130" font-weight="900" fill="url(#gold)" filter="url(#bigglow)">{num}</text></g></g></g>')
# giao thừa flash
add(f'<rect width="{W}" height="{H}" fill="#ffe8a3" opacity="0">{anim("opacity", [(6.15, 0), (6.22, .55), (6.9, 0)])}</rect>')

# ---------------------------------------------------------------- fireworks
def firework(x, y, color, t0, size=1.0):
    rays = ''.join(f'<g transform="rotate({a})"><line x1="0" y1="8" x2="0" y2="{34 * size:.0f}" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
                   f'<circle cy="{40 * size:.0f}" r="3" fill="{color}"/></g>' for a in range(0, 360, 24))
    rocket = (f'<circle cx="{x}" r="3" fill="{color}" opacity="0" filter="url(#glow)">{anim("opacity", [(t0 - .6, 0), (t0 - .55, 1), (t0, 1), (t0 + .02, 0)])}'
              f'{anim("cy", [(t0 - .6, FLOOR - 10), (t0, y)])}</circle>')
    burst = (f'<g transform="translate({x} {y})"><g opacity="0">{anim("opacity", [(t0, 0), (t0 + .05, 1), (t0 + .8, 1), (t0 + 1.7, 0)])}'
             f'<g>{anim_tf("scale", [(t0, .1), (t0 + .7, 1), (t0 + 1.7, 1.15)])}<g filter="url(#glow)">{rays}</g></g></g></g>')
    return rocket + burst


for x, y, c, t0, sz in [(650, 110, '#ffd43b', 6.2, 1.5), (540, 70, '#ff6b6b', 6.7, 1), (790, 80, '#fab387', 7.1, 1.1),
                        (1000, 90, '#ffe066', 7.6, 1.2), (1120, 200, '#f783ac', 8.1, 1), (880, 210, '#ffd43b', 8.6, .9),
                        (1010, 60, '#ff8787', 9.2, 1)]:
    add(firework(x, y, c, t0, sz))

# ---------------------------------------------------------------- greeting
add(f'<g transform="translate(992 178)"><g opacity="0">{show(10.2, .5)}<g>{anim_tf("scale", [(10.2, .4), (10.7, 1.08), (11.0, 1)])}'
    f'<text text-anchor="middle" font-family="{SANS}" font-size="38" font-weight="900" fill="url(#gold)" filter="url(#bigglow)">Chúc Mừng Năm Mới</text>'
    f'<text y="36" text-anchor="middle" font-family="{SANS}" font-size="21" font-weight="700" letter-spacing="3" fill="#ffd43b">XUÂN {CANCHI.upper()} · {YEAR}</text>'
    f'<text y="64" text-anchor="middle" font-family="{SANS}" font-size="16" font-weight="600" fill="#fde2e4">mỗi bông mai là một ngày mình ship code</text>'
    f'<text y="86" text-anchor="middle" font-family="{SANS}" font-size="14" fill="#e6b8c2">— <tspan fill="#ffd43b" font-weight="800">Catouis</tspan> · {LIT} bông mai nở trong một năm ✿</text>'
    '</g></g></g>')

# ---------------------------------------------------------------- lì xì falls with the year's tally
GX = 858
env_h = 40
land_y = FLOOR - 6 - env_h
fall = [(12.4, f'{GX} -60'), (13.0, f'{GX - 18} 90'), (13.6, f'{GX + 16} 220'), (GIFT_LAND, f'{GX} {land_y}'),
        (GIFT_LAND + .15, f'{GX} {land_y - 8}'), (GIFT_LAND + .3, f'{GX} {land_y}')]
add(f'<g opacity="0">{anim("opacity", [(12.4, 0), (12.5, 1), (FADE[0], 1), (FADE[1], 0)])}<g>{anim_tf("translate", fall)}'
    f'<g>{anim_tf("rotate", [(12.4, "-15 14 20"), (13.0, "15 14 20"), (13.6, "-12 14 20"), (GIFT_LAND, "0 14 20")])}'
    f'<g filter="url(#glow)"><rect width="28" height="{env_h}" rx="3" fill="#e03131"/><path d="M0 3 L14 15 L28 3" fill="none" stroke="#fab005" stroke-width="1.6"/>'
    f'<circle cx="14" cy="16" r="4" fill="#fab005"/><text x="14" y="33" text-anchor="middle" font-family="{SANS}" font-size="9" font-weight="800" fill="#ffe066">Lộc</text></g>'
    '</g></g></g>')
TAG_T = GIFT_LAND + .5
add(f'<g opacity="0">{show(TAG_T, .3)}<g filter="url(#glow)">'
    f'<path d="M{GX + 28} {land_y + 18} Q{GX + 44} {land_y - 4} {GX + 62} {land_y - 12}" fill="none" stroke="#ffd43b" stroke-width="1.5" stroke-dasharray="3 3"/>'
    f'<rect x="{GX + 62}" y="{land_y - 38}" width="200" height="48" rx="8" fill="#ffd43b"/>'
    f'<circle cx="{GX + 72}" cy="{land_y - 14}" r="3.5" fill="#35091a"/>'
    f'<text x="{GX + 167}" y="{land_y - 16}" text-anchor="middle" font-family="{SANS}" font-size="19" font-weight="900" fill="#35091a">{TOTAL:,} contributions</text>'
    f'<text x="{GX + 167}" y="{land_y + 2}" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="700" fill="#7a2e1a">lì xì cho một năm chăm chỉ</text>'
    '</g></g>')

# ---------------------------------------------------------------- drifting mai petals (ambient)
for _ in range(26):
    x = rnd.uniform(0, W)
    dur = rnd.uniform(9, 16)
    drift = rnd.uniform(-90, 60)
    add(f'<g><animateTransform attributeName="transform" type="translate" values="{x:.0f} -10;{x + drift / 2:.0f} 200;{x + drift:.0f} 430" '
        f'dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/>'
        f'<ellipse rx="2.6" ry="4" fill="#ffd43b" opacity=".8"><animateTransform attributeName="transform" type="rotate" values="0;360" dur="{rnd.uniform(2, 4):.1f}s" repeatCount="indefinite"/></ellipse></g>')

add('</g>')
add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="none" stroke="#fab005" stroke-opacity=".5" stroke-width="2"/>')
add('</svg>')
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text('\n'.join(out) + '\n', encoding='utf-8')
print(f'wrote {OUT}: Xuân {CANCHI} {YEAR}, {len(chosen)} blossoms / {len(spots)} spots, total {TOTAL}, {OUT.stat().st_size // 1024} KB')
