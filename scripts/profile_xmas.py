"""Render assets/xmas.svg — a 24s looping Christmas story built from real contribution data.

Story: Catouis commits & pushes -> a comet flies to a dark tree -> the tree lights up row by row
(one light per day, brightness = contribution level) -> star ignites, fireworks, "Merry Christmas"
-> Santa flies by and drops a gift tagged with the year's contribution count -> fade out, repeat.
"""
import json
import math
import os
import random
from pathlib import Path
import urllib.request

USER = os.environ.get('PROFILE_USER', 'nvkdzvcl')
TOKEN = os.environ['GITHUB_TOKEN']
OUT = Path(os.environ.get('XMAS_OUT', 'assets/xmas.svg'))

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

# ---------------------------------------------------------------- timeline helpers
T = 24.0          # loop length in seconds
FADE = (21.4, 22.8)  # everything story-driven fades out here
W, H, GROUND = 1200, 420, 372
SANS = 'Segoe UI,Ubuntu,Helvetica,Arial,sans-serif'
MONO = 'Cascadia Code,Fira Code,Consolas,Menlo,monospace'
rnd = random.Random(1225)


def track(pts):
    """[(seconds, value), ...] -> (values, keyTimes) spanning the whole loop."""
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


def show(t_in, dur_in=.25, t_out=FADE[0], dur_out=FADE[1] - FADE[0]):
    """Opacity track: hidden -> fade in at t_in -> visible -> fade out."""
    return anim('opacity', [(t_in, 0), (t_in + dur_in, 1), (t_out, 1), (t_out + dur_out, 0)])


out = []
add = out.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">')
add('<title id="t">Merry Christmas from Catouis — a tree made of my contributions</title>')
add(f'<desc id="d">Animated story: a pixel cat in a Santa hat pushes code, a comet lights up a Christmas tree where each light is '
    f'one day of GitHub contributions, fireworks burst, and Santa drops a gift tagged {TOTAL:,} contributions.</desc>')
add('''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#07071a"/><stop offset=".6" stop-color="#1a1530"/><stop offset="1" stop-color="#2a2340"/></linearGradient>
<radialGradient id="aurora" cx=".5" cy="0" r="1"><stop stop-color="#a6e3a1" stop-opacity=".16"/><stop offset=".5" stop-color="#94e2d5" stop-opacity=".05"/><stop offset="1" stop-color="#94e2d5" stop-opacity="0"/></radialGradient>
<radialGradient id="halo"><stop stop-color="#f9e2af" stop-opacity=".35"/><stop offset="1" stop-color="#f9e2af" stop-opacity="0"/></radialGradient>
<linearGradient id="xmas" x1="0" x2="1" spreadMethod="reflect">
  <stop offset="0" stop-color="#f38ba8"/><stop offset=".33" stop-color="#f9e2af"/><stop offset=".66" stop-color="#a6e3a1"/><stop offset="1" stop-color="#89dceb"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="4s" repeatCount="indefinite"/>
</linearGradient>
<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="bigglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="frame"><rect width="1200" height="420" rx="22"/></clipPath>
</defs>''')
add('<g clip-path="url(#frame)">')
add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
add('<ellipse cx="600" cy="0" rx="700" ry="260" fill="url(#aurora)"><animate attributeName="rx" values="700;820;700" dur="9s" repeatCount="indefinite"/></ellipse>')
for _ in range(55):
    x, y, r, d = rnd.uniform(5, W - 5), rnd.uniform(8, 300), rnd.uniform(.5, 1.6), rnd.uniform(1.5, 4.5)
    add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#cdd6f4"><animate attributeName="opacity" values="1;.1;1" dur="{d:.1f}s" begin="-{rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/></circle>')
add('<circle cx="1120" cy="64" r="60" fill="url(#halo)"/><circle cx="1120" cy="64" r="26" fill="#f9e2af"/><circle cx="1131" cy="57" r="22" fill="#1a1530"/>')

# ---------------------------------------------------------------- ground
add(f'<path d="M0 {GROUND - 22} Q200 {GROUND - 48} 420 {GROUND - 26} T840 {GROUND - 24} T1200 {GROUND - 30} V{H} H0 Z" fill="#45475a" opacity=".7"/>')
add(f'<path d="M0 {GROUND} Q300 {GROUND - 18} 600 {GROUND - 4} T1200 {GROUND - 6} V{H} H0 Z" fill="#eff1f5"/>')

# ---------------------------------------------------------------- the contribution tree
TX, K, P = 600, 26, 11            # centre x, rows, cell pitch
N = K * (K + 1) // 2
tree_days = days[-N:]
LIT = sum(d['contributionLevel'] != 'NONE' for d in tree_days)
BASE = GROUND - 40                # y of bottom row's bottom edge
TOP = BASE - K * P
LIGHT = {'FIRST_QUARTILE': ('#f9e2af', 2.6), 'SECOND_QUARTILE': ('#fab387', 3.2),
         'THIRD_QUARTILE': ('#f38ba8', 3.8), 'FOURTH_QUARTILE': ('#cba6f7', 4.5)}
LIGHT_ALT = ['#89dceb', '#f5c2e7', '#a6e3a1', '#f9e2af']
add(f'<rect x="{TX - 14}" y="{BASE}" width="28" height="{GROUND - BASE + 2}" rx="3" fill="#5c3b26"/>')
glow_halo = f'<ellipse cx="{TX}" cy="{BASE - K * P / 2}" rx="230" ry="190" fill="url(#halo)" opacity="0">{anim("opacity", [(4.8, 0), (9.2, .9), (FADE[0], .9), (FADE[1], 0)])}</ellipse>'
add(glow_halo)
idx = 0
dark, lit_rows = [], []
for row in range(K):                      # row 0 = bottom (oldest days)
    count = K - row
    y = BASE - (row + 1) * P
    x0 = TX - count * P / 2
    leaves, lights = [], []
    for c in range(count):
        d = tree_days[idx]
        idx += 1
        x = x0 + c * P
        dark.append(f'<rect x="{x:.1f}" y="{y}" width="{P - 2}" height="{P - 2}" rx="2" fill="#1d3527"/>')
        if d['contributionLevel'] == 'NONE':
            shade = rnd.choice(['#40a02b', '#2f8f3a', '#379b46'])
            leaves.append(f'<rect x="{x:.1f}" y="{y}" width="{P - 2}" height="{P - 2}" rx="2" fill="{shade}"/>')
        else:
            color, r = LIGHT[d['contributionLevel']]
            if d['contributionLevel'] == 'FIRST_QUARTILE' and rnd.random() < .5:
                color = rnd.choice(LIGHT_ALT)
            leaves.append(f'<rect x="{x:.1f}" y="{y}" width="{P - 2}" height="{P - 2}" rx="2" fill="#2f8f3a"/>')
            tw = rnd.uniform(.9, 2.2)
            lights.append(f'<circle cx="{x + (P - 2) / 2:.1f}" cy="{y + (P - 2) / 2:.1f}" r="{r}" fill="{color}">'
                          f'<animate attributeName="opacity" values="1;.35;1" dur="{tw:.1f}s" begin="-{rnd.uniform(0, tw):.1f}s" repeatCount="indefinite"/></circle>')
    t_on = 4.8 + row * .17
    lit_rows.append(f'<g opacity="0">{anim("opacity", [(t_on, 0), (t_on + .12, 1), (FADE[0], 1), (FADE[1], 0)])}'
                    f'{"".join(leaves)}<g filter="url(#glow)">{"".join(lights)}</g></g>')
add('<g>' + ''.join(dark) + '</g>')
add(''.join(lit_rows))


def star_points(cx, cy, r1, r2, n=5):
    return ' '.join(f'{cx + (r1 if i % 2 == 0 else r2) * math.cos(-math.pi / 2 + i * math.pi / n):.1f},'
                    f'{cy + (r1 if i % 2 == 0 else r2) * math.sin(-math.pi / 2 + i * math.pi / n):.1f}' for i in range(2 * n))


SY = TOP - 16
add(f'<polygon points="{star_points(TX, SY, 17, 7)}" fill="#313244"/>')
add(f'<g transform="translate({TX} {SY})"><g opacity="0">{show(9.15, .1)}'
    f'<g>{anim_tf("scale", [(9.15, 0), (9.45, 1.6), (9.75, 1)])}'
    f'<g filter="url(#bigglow)"><polygon points="{star_points(0, 0, 17, 7)}" fill="#f9e2af">'
    '<animateTransform attributeName="transform" type="rotate" values="-10;10;-10" dur="2.6s" repeatCount="indefinite"/></polygon></g>'
    + ''.join(f'<line x1="0" y1="-24" x2="0" y2="-34" stroke="#f9e2af" stroke-width="2" stroke-linecap="round" transform="rotate({a})"/>' for a in range(0, 360, 45)) +
    '</g></g></g>')

# ---------------------------------------------------------------- Catouis at the laptop + terminal
CAT = ['.....rw.', '....rrr.', '...rrrr.', '..rrrrr.', 'mwwwwwwm', 'mmmmmmmm', 'mEmmmmEm', 'mmmmmmmm', 'mmmppmmm', '.mmmmmm.', 'mmmmmmmm', 'mm.mm.mm']
PAL = {'m': '#cba6f7', 'r': '#e64553', 'w': '#ffffff', 'p': '#f38ba8', 'E': '#11111b'}
s, CX = 6, 196
CY = GROUND - 6 - len(CAT) * s
cells, eyes = [], []
for r, row in enumerate(CAT):
    for c, ch in enumerate(row):
        if ch != '.':
            (eyes if ch == 'E' else cells).append(f'<rect x="{CX + c * s}" y="{CY + r * s}" width="{s}" height="{s}" fill="{PAL[ch]}"/>')
hop = [(17.2, '0 0'), (17.45, '0 -26'), (17.7, '0 0'), (17.9, '0 -16'), (18.1, '0 0')]
add(f'<g shape-rendering="crispEdges"><g>{anim_tf("translate", hop)}{"".join(cells)}'
    f'<g>{"".join(eyes)}<animate attributeName="opacity" values="1;1;0;1" keyTimes="0;.9;.95;1" dur="3.5s" repeatCount="indefinite"/></g>'
    f'<path d="M{CX - 3} {CY + 66} h-6 v-16 h-6 v-6" fill="none" stroke="#cba6f7" stroke-width="6">'
    f'<animateTransform attributeName="transform" type="rotate" values="0 {CX - 3} {CY + 66};14 {CX - 3} {CY + 66};0 {CX - 3} {CY + 66}" dur="1.2s" repeatCount="indefinite"/></path></g></g>')
# laptop
LX = 252
add(f'<g><rect x="{LX}" y="{GROUND - 52}" width="62" height="40" rx="4" fill="#45475a"/>'
    f'<rect x="{LX + 4}" y="{GROUND - 48}" width="54" height="32" rx="2" fill="#11111b"/>'
    f'<rect x="{LX + 4}" y="{GROUND - 48}" width="54" height="32" rx="2" fill="#a6e3a1" opacity=".15"><animate attributeName="opacity" values=".1;.3;.1" dur="1.3s" repeatCount="indefinite"/></rect>'
    + ''.join(f'<rect x="{LX + 9}" y="{GROUND - 43 + i * 7}" width="{w}" height="3" rx="1.5" fill="{c}"/>' for i, (w, c) in enumerate([(30, '#cba6f7'), (40, '#89b4fa'), (22, '#a6e3a1'), (34, '#f38ba8')])) +
    f'<path d="M{LX - 8} {GROUND - 12} H{LX + 70} L{LX + 64} {GROUND - 6} H{LX - 2} Z" fill="#585b70"/></g>')

# terminal bubble
BX, BY, BW, BH = 36, 62, 410, 150
add(f'<g filter="url(#glow)" opacity=".95"><rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="12" fill="#11111b" stroke="#cba6f7" stroke-opacity=".6"/></g>')
add(f'<path d="M{BX + 200} {BY + BH} l18 22 l8 -22" fill="#11111b" stroke="#cba6f7" stroke-opacity=".6"/><rect x="{BX + 199}" y="{BY + BH - 2}" width="28" height="4" fill="#11111b"/>')
add(f'<circle cx="{BX + 18}" cy="{BY + 16}" r="5" fill="#f38ba8"/><circle cx="{BX + 34}" cy="{BY + 16}" r="5" fill="#f9e2af"/><circle cx="{BX + 50}" cy="{BY + 16}" r="5" fill="#a6e3a1"/>'
    f'<text x="{BX + BW / 2}" y="{BY + 21}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="#6c7086">catouis@north-pole: ~/xmas</text>')
lines = [
    (0.5, 1.9, [('#a6e3a1', '$ '), ('#cdd6f4', 'git commit -m '), ('#f9e2af', '"deck the halls"')]),
    (2.2, 3.1, [('#a6e3a1', '$ '), ('#cdd6f4', 'git push origin main')]),
    (3.4, 3.4, [('#89dceb', '→ '), ('#bac2de', f'uploading {N} days of history to the sky…')]),
    (9.3, 9.3, [('#f9e2af', '★ '), ('#f9e2af', 'tree deployed. merry christmas!')]),
]
for i, (t0, t1, parts) in enumerate(lines):
    y = BY + 50 + i * 26
    length = sum(len(t) for _, t in parts) * 8.6 + 4
    spans = ''.join(f'<tspan fill="{c}">{t}</tspan>' for c, t in parts)
    add(f'<clipPath id="tl{i}"><rect x="{BX + 16}" y="{y - 16}" height="22" width="0">'
        f'{anim("width", [(t0, 0), (max(t1, t0 + .05), length), (FADE[1], length), (FADE[1] + .01, 0)])}</rect></clipPath>')
    add(f'<text x="{BX + 18}" y="{y}" font-family="{MONO}" font-size="14.5" xml:space="preserve" clip-path="url(#tl{i})">{spans}</text>')
add(f'<rect x="{BX + 18}" y="{BY + 34}" width="8" height="18" fill="#f5c2e7">'
    f'<animate attributeName="opacity" values="1;0;1" dur="1s" calcMode="discrete" repeatCount="indefinite"/>'
    f'{anim_tf("translate", [(0, "0 0"), (0.5, "0 0"), (1.9, "282 0"), (2.05, "0 26"), (2.2, "0 26"), (3.1, "180 26"), (3.4, "0 78"), (9.3, "0 104"), (9.35, "276 104"), (FADE[1], "276 104"), (FADE[1] + .01, "0 0")])}</rect>')

# ---------------------------------------------------------------- comet: laptop -> tree trunk
add('<g opacity="0">' + anim('opacity', [(3.35, 0), (3.45, 1), (4.75, 1), (4.85, 0)]) +
    '<g filter="url(#bigglow)"><circle r="7" fill="#ffffff"/><circle r="12" fill="#f9e2af" opacity=".45"/>'
    + ''.join(f'<circle cx="{-8 - i * 7}" r="{5 - i * .7:.1f}" fill="#f5c2e7" opacity="{.8 - i * .12:.2f}"/>' for i in range(6)) + '</g>'
    f'<animateMotion dur="{T}s" repeatCount="indefinite" rotate="auto" calcMode="linear" keyPoints="0;0;1;1" '
    f'keyTimes="0;{3.4 / T:.4f};{4.8 / T:.4f};1" path="M{LX + 30} {GROUND - 52} C 330 120, 520 110, {TX} {BASE + 4}"/></g>')
# impact flash at the trunk
add(f'<circle cx="{TX}" cy="{BASE}" r="10" fill="#f9e2af" opacity="0" filter="url(#bigglow)">'
    f'{anim("opacity", [(4.75, 0), (4.85, 1), (5.4, 0)])}{anim("r", [(4.75, 10), (5.4, 60)])}</circle>')

# ---------------------------------------------------------------- fireworks
def firework(x, y, color, t0):
    rays = ''.join(f'<g transform="rotate({a})"><line x1="0" y1="8" x2="0" y2="34" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
                   f'<circle cy="40" r="3" fill="{color}"/></g>' for a in range(0, 360, 30))
    rocket = (f'<circle cx="{x}" r="3" fill="{color}" opacity="0" filter="url(#glow)">{anim("opacity", [(t0 - .6, 0), (t0 - .55, 1), (t0, 1), (t0 + .02, 0)])}'
              f'{anim("cy", [(t0 - .6, GROUND - 20), (t0, y)])}</circle>')
    burst = (f'<g transform="translate({x} {y})"><g opacity="0">{anim("opacity", [(t0, 0), (t0 + .05, 1), (t0 + .8, 1), (t0 + 1.6, 0)])}'
             f'<g>{anim_tf("scale", [(t0, .1), (t0 + .7, 1), (t0 + 1.6, 1.15)])}<g filter="url(#glow)">{rays}</g></g></g></g>')
    return rocket + burst


for x, y, c, t0 in [(470, 120, '#f38ba8', 9.7), (760, 95, '#89dceb', 10.1), (1010, 70, '#f9e2af', 10.5),
                    (380, 60, '#a6e3a1', 11.0), (870, 210, '#cba6f7', 11.4), (1130, 190, '#fab387', 11.9)]:
    add(firework(x, y, c, t0))

# ---------------------------------------------------------------- greeting
add(f'<g transform="translate(960 158)"><g opacity="0">{show(10.0, .5)}<g>{anim_tf("scale", [(10.0, .4), (10.5, 1.08), (10.8, 1)])}'
    f'<text text-anchor="middle" font-family="{SANS}" font-size="50" font-weight="900" fill="url(#xmas)" filter="url(#bigglow)">Merry Christmas!</text>'
    f'<text y="38" text-anchor="middle" font-family="{SANS}" font-size="17" font-weight="600" fill="#cdd6f4">every light on this tree is a day I shipped code</text>'
    f'<text y="62" text-anchor="middle" font-family="{SANS}" font-size="15" fill="#a6adc8">— <tspan fill="#f5c2e7" font-weight="800">Catouis</tspan> · {LIT} lit days out of {N} ✦</text>'
    '</g></g></g>')

# ---------------------------------------------------------------- Santa's sleigh drops a gift
def reindeer(x, red_nose, phase):
    legs = ''.join(f'<line x1="{lx}" y1="6" x2="{lx}" y2="22" stroke="#7a4f2e" stroke-width="3.5" stroke-linecap="round">'
                   f'<animateTransform attributeName="transform" type="rotate" values="-28 {lx} 6;28 {lx} 6;-28 {lx} 6" dur=".55s" begin="{phase + dl:.2f}s" repeatCount="indefinite"/></line>'
                   for lx, dl in ((-14, 0), (-8, .14), (10, .28), (16, .42)))
    nose = ('<circle cx="42" cy="-19" r="4" fill="#f38ba8" filter="url(#glow)"><animate attributeName="opacity" values="1;.4;1" dur=".8s" repeatCount="indefinite"/></circle>'
            if red_nose else '<circle cx="42" cy="-19" r="2.5" fill="#3a2a20"/>')
    return (f'<g transform="translate({x} 0)">{legs}<ellipse rx="23" ry="11" fill="#a0683f"/><ellipse cx="2" cy="4" rx="15" ry="5" fill="#d9b38c" opacity=".55"/>'
            '<ellipse cx="-23" cy="-5" rx="5" ry="4" fill="#f5e0c8"/><path d="M14 -6 L24 -22 L32 -16 L22 2 Z" fill="#a0683f"/>'
            '<ellipse cx="33" cy="-20" rx="10" ry="6.5" fill="#a0683f"/>'
            '<path d="M28 -25 l-5 -12 M25.5 -31 l-7 -3 M32 -25 l3 -13 M33.5 -32 l7 -3" stroke="#e6c9a8" stroke-width="2.5" stroke-linecap="round" fill="none"/>'
            f'<circle cx="35" cy="-22" r="1.6" fill="#11111b"/>{nose}<path d="M-10 -9 Q0 -4 14 -6" stroke="#f38ba8" stroke-width="3" fill="none"/></g>')


sleigh = (''.join(f'<circle cx="{-20 - i * 18}" cy="{-4 + (i % 2) * 8}" r="{2.6 - i * .35:.1f}" fill="#f9e2af" filter="url(#glow)">'
                  f'<animate attributeName="opacity" values="1;0;1" dur=".7s" begin="{i * .12:.2f}s" repeatCount="indefinite"/></circle>' for i in range(6)) +
          '<path d="M2 -26 Q-6 -52 12 -58 Q30 -52 22 -26 Z" fill="#8b5e3c"/>'
          '<circle cx="44" cy="-34" r="15" fill="#e64553"/><rect x="31" y="-31" width="27" height="5" fill="#11111b"/><rect x="41" y="-32" width="7" height="7" fill="#f9e2af"/>'
          '<circle cx="47" cy="-55" r="9" fill="#f5d0b5"/><path d="M38 -52 Q47 -36 56 -52 Q52 -45 47 -46 Q42 -45 38 -52 Z" fill="#fff"/>'
          '<circle cx="50" cy="-57" r="1.4" fill="#11111b"/><path d="M38 -59 Q44 -78 30 -80 Q48 -84 56 -60 Z" fill="#e64553"/>'
          '<rect x="37" y="-62" width="20" height="5" rx="2.5" fill="#fff"/><circle cx="30" cy="-80" r="4" fill="#fff"/>'
          '<g><line x1="54" y1="-38" x2="66" y2="-54" stroke="#e64553" stroke-width="6" stroke-linecap="round"/><circle cx="67" cy="-56" r="4.5" fill="#40a02b"/>'
          '<animateTransform attributeName="transform" type="rotate" values="0 54 -38;-25 54 -38;0 54 -38" dur=".7s" repeatCount="indefinite"/></g>'
          '<path d="M-6 -30 Q-12 -30 -10 -20 L-2 0 H62 Q78 0 80 -16 L82 -28 H72 L70 -18 Q68 -12 60 -12 H6 L4 -30 Z" fill="#d20f39" stroke="#f9e2af" stroke-width="2.5" stroke-linejoin="round"/>'
          '<path d="M6 0 v10 M56 0 v10" stroke="#f9e2af" stroke-width="2.5"/><path d="M-14 12 H72 Q90 12 90 -2" fill="none" stroke="#f9e2af" stroke-width="3.5" stroke-linecap="round"/>'
          '<path d="M80 -20 Q120 -6 150 -8 M150 -8 Q190 -4 216 -8" fill="none" stroke="#f9e2af" stroke-width="1.8"/>'
          + reindeer(150, False, 0) + reindeer(222, True, .3))
S0, S1 = 12.4, 18.6
X0, X1, Y0, Y1 = -330, 1500, 112, 64
add(f'<g><g transform="scale(.85)"><g>{sleigh}<animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="1.1s" repeatCount="indefinite"/></g></g>'
    f'<animateMotion dur="{T}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;0;1;1" keyTimes="0;{S0 / T:.4f};{S1 / T:.4f};1" '
    f'path="M{X0} {Y0} L{X1} {Y1}"/></g>')
GX = 800                                    # where the gift lands
t_drop = S0 + (S1 - S0) * (GX - 10 - X0) / (X1 - X0)
y_drop = Y0 + (Y1 - Y0) * (GX - 10 - X0) / (X1 - X0) - 30
GW, GH = 34, 30
g_land = GROUND - 8 - GH
gift = (f'<rect x="{-GW / 2}" y="0" width="{GW}" height="{GH}" rx="3" fill="#f38ba8"/><rect x="-3" y="0" width="6" height="{GH}" fill="#f9e2af"/>'
        f'<rect x="{-GW / 2}" y="{GH / 2 - 3}" width="{GW}" height="6" fill="#f9e2af"/>'
        '<path d="M0 0 q-11 -13 -15 -2 q4 6 15 2 q11 -13 15 -2 q-4 6 -15 2" fill="none" stroke="#f9e2af" stroke-width="2.5"/>')
add(f'<g opacity="0">{anim("opacity", [(t_drop, 0), (t_drop + .05, 1), (FADE[0], 1), (FADE[1], 0)])}<g>'
    + anim_tf('translate', [(t_drop, f'{GX} {y_drop:.0f}'), (t_drop + .9, f'{GX} {g_land}'), (t_drop + 1.05, f'{GX} {g_land - 10}'),
                            (t_drop + 1.2, f'{GX} {g_land}')]) + gift + '</g></g>')
tag_t = t_drop + 1.3
add(f'<g opacity="0">{show(tag_t, .3)}<g filter="url(#glow)">'
    f'<path d="M{GX + 17} {g_land + 6} Q{GX + 40} {g_land - 14} {GX + 58} {g_land - 20}" fill="none" stroke="#f9e2af" stroke-width="1.5" stroke-dasharray="3 3"/>'
    f'<rect x="{GX + 58}" y="{g_land - 44}" width="190" height="46" rx="8" fill="#f9e2af"/>'
    f'<circle cx="{GX + 68}" cy="{g_land - 21}" r="3.5" fill="#1a1530"/>'
    f'<text x="{GX + 160}" y="{g_land - 24}" text-anchor="middle" font-family="{SANS}" font-size="19" font-weight="900" fill="#1a1530">{TOTAL:,} contributions</text>'
    f'<text x="{GX + 160}" y="{g_land - 7}" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="600" fill="#5c3b26">in the last year · wrapped with love</text>'
    '</g></g>')

# ---------------------------------------------------------------- snow (on top of everything)
for _ in range(80):
    x, r = rnd.uniform(0, W), rnd.uniform(1.1, 3.2)
    dur = rnd.uniform(7, 14) * (2.4 / (r + 1))
    drift = rnd.uniform(-40, 40)
    add(f'<circle cx="{x:.0f}" cy="-10" r="{r:.1f}" fill="#fff" opacity="{rnd.uniform(.5, .9):.2f}">'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;{drift / 2:.0f} 220;{drift:.0f} 440" '
        f'dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/></circle>')

add('</g>')
add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="none" stroke="#45475a" stroke-width="2"/>')
add('</svg>')
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text('\n'.join(out) + '\n', encoding='utf-8')
print(f'wrote {OUT}: {N} days on the tree, {LIT} lights, total {TOTAL} contributions, {OUT.stat().st_size // 1024} KB')
