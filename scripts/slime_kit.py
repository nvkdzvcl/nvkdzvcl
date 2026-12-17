"""Shared pieces for SLIME.EXE, an original "reborn as a slime in the world of code" fantasy theme.

Everything here is drawn from scratch and reuses the pixel font and Canvas from beast_kit:
- Catouis reborn as a lavender cat-slime with a `</>` mark; three forms by real contributions
  (Giọt Thạch -> Slime Ánh Trăng with a crescent clip -> Slime Tinh Tú with orbiting stars);
- the sleepy coder cat seen from behind (banner intro), Commit Crystals, a rotating magic circle, made-up runes;
- four allies (lantern spirit, owl sage, stone golem smith, sky whale), repo buildings (tent -> castle),
  forest tiles for the contribution map, and dark "system window" glass panels.
"""
import math

from beast_kit import _G, Canvas, _n, mix, ptext, seed_rng, stepped, text_width, wrap  # noqa: F401
from ninja_kit import graphql, svg_open  # noqa: F401

# extra glyphs for this theme
_G.update({
    '◆': ['.....', '..#..', '.###.', '#####', '.###.', '..#..', '.....'],
    '✦': ['..#..', '..#..', '.###.', '#####', '.###.', '..#..', '..#..'],
    '▸': ['....', '#...', '##..', '###.', '##..', '#...', '....'],
})

# ---------------------------------------------------------------- palette
GLASS_T, GLASS_B = '#1b1846', '#120f30'      # system window gradient
EDGE = '#63e6be'                             # teal glow edge
EDGE_D = '#0f5e55'
INK = '#eef6ff'                              # light text on glass
MUTED = '#a9a3d9'
TEAL, TEAL_L, TEAL_D = '#63e6be', '#c3fae8', '#12b886'
CYAN, CYAN_L, CYAN_D = '#66d9e8', '#c5f6fa', '#1098ad'
GOLD, GOLD_D = '#ffd43b', '#f59f00'
PINK, PINK_D = '#faa2c1', '#e64980'
LAV, LAV_L, LAV_D = '#b197fc', '#d0bfff', '#7950f2'
OUTL = '#2e1f66'
MEADOW, MEADOW_L, MEADOW_D = '#7ad3a0', '#a6e8c2', '#3fa877'
HEADER_INK = '#8f82c4'   # readable on GitHub light and dark
STAGE_NAMES = ['GIỌT THẠCH', 'SLIME ÁNH TRĂNG', 'SLIME TINH TÚ']


def sky_grad(gid, stops=(('#2a1f5c', 0), ('#5b46b0', .45), ('#c77dba', .78), ('#ffc9a8', 1))):
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for c, o in stops) + '</linearGradient>')


GLASS_DEFS = (f'<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{GLASS_T}"/><stop offset="1" stop-color="{GLASS_B}"/></linearGradient>'
              '<filter id="soft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="3" result="b"/>'
              '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
              '<filter id="blur6" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>')


def win(x, y, w, h, title=None, u=4, fill='url(#glass)', glow=True):
    """Dark glass 'system window' with a teal edge, diamond corners and an optional title tab."""
    out = ''
    if glow:
        out += f'<path d="{stepped(x - 2, y - 2, w + 4, h + 4, u + 2)}" fill="none" stroke="{EDGE}" stroke-width="4" opacity=".25"/>'
    out += f'<path d="{stepped(x, y, w, h, u)}" fill="{EDGE}"/><path d="{stepped(x + 3, y + 3, w - 6, h - 6, u)}" fill="{fill}"/>'
    out += f'<path d="{stepped(x + 8, y + 8, w - 16, h - 16, u)}" fill="none" stroke="{EDGE}" stroke-width="1.5" opacity=".35"/>'
    for cx, cy in ((x + 8, y + 8), (x + w - 8, y + 8), (x + 8, y + h - 8), (x + w - 8, y + h - 8)):
        out += f'<path d="M{_n(cx)} {_n(cy - 5)}l5 5-5 5-5-5z" fill="{EDGE}"/>'
    if title:
        tw = text_width(title, 2) + 28
        out += (f'<path d="{stepped(x + 22, y - 12, tw, 24, 3)}" fill="{EDGE}"/><path d="{stepped(x + 24, y - 10, tw - 4, 20, 3)}" fill="{GLASS_T}"/>'
                + ptext(title, x + 36, y - 7, 2, EDGE))
    return out


def gbar(x, y, w, frac, color=TEAL, h=12, back='#2a2560'):
    """Glowing segmented meter for glass panels."""
    fw = max(0, (w - 4) * min(1, frac))
    out = (f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{h}" fill="{EDGE_D}"/>'
           f'<rect x="{_n(x + 2)}" y="{_n(y + 2)}" width="{_n(w - 4)}" height="{h - 4}" fill="{back}"/>')
    if fw:
        out += (f'<rect x="{_n(x + 2)}" y="{_n(y + 2)}" width="{_n(fw)}" height="{h - 4}" fill="{color}"/>'
                f'<rect x="{_n(x + 2)}" y="{_n(y + 2)}" width="{_n(fw)}" height="{max(1, (h - 4) // 3)}" fill="#fff" opacity=".4"/>')
    seg = 10
    out += ''.join(f'<rect x="{_n(x + 2 + i * (w - 4) / seg)}" y="{_n(y + 2)}" width="1.5" height="{h - 4}" fill="{GLASS_B}" opacity=".5"/>'
                   for i in range(1, seg))
    return out


def chip(x, y, label, color, size=1.6, fg=None):
    w = text_width(label, size) + 12
    fg = fg or GLASS_B
    return (f'<path d="{stepped(x, y, w, 7 * size + 10, 2)}" fill="{color}"/>' + ptext(label, x + 6, y + 5, size, fg)), w


# ---------------------------------------------------------------- the cat-slime
SLIME_W, SLIME_H = 30, 28
SLIME_PAL = {'m': LAV, 'd': '#8f6ff0', 'l': LAV_L, 'h': '#ffffff', 'k': OUTL, 'e': OUTL, 'w': '#ffffff', 'p': PINK,
             'c': '#0ca678', 'C': '#c3fae8', 'g': GOLD, 'G': GOLD_D, 'P': '#f783ac'}
MARK = [(1, 0), (0, 1), (1, 2), (5, 0), (4, 1), (3, 2), (7, 0), (8, 1), (7, 2)]   # `</>`, 9 x 3


def slime_canvas(stage=1, ears=True, mark_color='c'):
    """Front view, 30 x 28: a dome with a wide base, cat ears, `</>` mark, blush and an ω mouth. Eyes are separate layers."""
    cv = Canvas(SLIME_W, SLIME_H)
    if ears:
        cv.tri([(4.5, 13), (6.0, 1.2), (13.5, 8)], 'm')
    cv.ellipse(15, 15.5, 10.5, 9.5, 'm')
    cv.ellipse(15, 19.5, 13.5, 6.5, 'm')
    for x in range(SLIME_W):
        for yy in (26, 27):
            cv.px.pop((x, yy), None)
    if ears:
        cv.tri([(6.6, 10.4), (7.2, 4.2), (11.2, 8.2)], 'p')
    cv.put(6, 17, 'P')
    cv.put(7, 17, 'P')
    cv.mirror()
    body = {p for p, c in cv.px.items()}
    for (x, y), c in list(cv.px.items()):   # rim shade on the lower right, darker base
        if c == 'm' and ((x + 2, y) not in body or (x, y + 2) not in body or y >= 23):
            cv.px[(x, y)] = 'd'
    cv.outline('k')
    for x, y in ((4, 15), (4, 16), (4, 17), (5, 14), (12, 7), (13, 7)):   # jelly shine (left rim + crown)
        cv.put(x, y, 'h')
    for x, y in ((21, 21), (8, 21), (25, 17)):                            # bubbles inside the jelly
        cv.put(x, y, 'l')
    for mx, my in MARK:
        cv.put(10 + mx, 9 + my, mark_color)
    for x, y in ((12, 18), (14, 18), (15, 18), (17, 18), (13, 19), (16, 19)):   # ω mouth
        cv.put(x, y, 'e')
    if stage >= 2:   # crescent hair clip by the right ear
        for x, y in ((23, 7), (24, 7), (22, 8), (23, 8), (21, 9), (22, 9), (21, 10), (22, 10), (21, 11), (22, 11),
                     (22, 12), (23, 12), (23, 13), (24, 13)):
            cv.put(x, y, 'g')
        for x, y in ((24, 8), (23, 9), (23, 10), (23, 11), (24, 12)):
            cv.put(x, y, 'G')
    return cv


def eyes_canvas(kind='open'):
    cv = Canvas(SLIME_W, SLIME_H)
    if kind == 'open':
        for ex in (9, 19):
            cv.rect(ex, 14, ex + 1, 16, 'e')
            cv.put(ex, 14, 'w')
    else:   # closed, content curve
        for ex in (8, 18):
            for x, y in ((ex, 15), (ex + 1, 16), (ex + 2, 16), (ex + 3, 15)):
                cv.put(x, y, 'e')
    return cv


def slime_svg(stage, s=6, x=0, y=0, blink=True, eyes='open', mark_color='c', extra='', orbit=True):
    """Composed cat-slime. (x, y) is the top-left of the 30x28 grid; the base sits at y + 26*s."""
    out = f'<g{extra}>'
    if stage >= 3 and orbit:
        out += orbit_stars(x + 15 * s, y + 15 * s, 17 * s, 5 * s, s, back=True)
    out += slime_canvas(stage, mark_color=mark_color).svg(SLIME_PAL, s, x, y)
    if blink and eyes == 'open':
        out += (f'<g>{eyes_canvas("open").svg(SLIME_PAL, s, x, y)}'
                '<animate attributeName="opacity" values="1;0;1" keyTimes="0;.94;.97" dur="4.5s" repeatCount="indefinite" calcMode="discrete"/></g>'
                f'<g opacity="0">{eyes_canvas("closed").svg(SLIME_PAL, s, x, y)}'
                '<animate attributeName="opacity" values="0;1;0" keyTimes="0;.94;.97" dur="4.5s" repeatCount="indefinite" calcMode="discrete"/></g>')
    else:
        out += eyes_canvas(eyes).svg(SLIME_PAL, s, x, y)
    if stage >= 3 and orbit:
        out += orbit_stars(x + 15 * s, y + 15 * s, 17 * s, 5 * s, s, back=False)
    return out + '</g>'


def star4(cx, cy, r, fill=GOLD):
    """Small four-point sparkle."""
    q = r * .32
    return (f'<path d="M{_n(cx)} {_n(cy - r)}L{_n(cx + q)} {_n(cy - q)}L{_n(cx + r)} {_n(cy)}L{_n(cx + q)} {_n(cy + q)}L{_n(cx)} {_n(cy + r)}'
            f'L{_n(cx - q)} {_n(cy + q)}L{_n(cx - r)} {_n(cy)}L{_n(cx - q)} {_n(cy - q)}Z" fill="{fill}"/>')


def orbit_stars(cx, cy, rx, ry, s, back, n=3, dur=6):
    """Stars circling the slime (stage 3). Drawn twice: the back half (dim, behind) and the front half."""
    out = ''
    for i in range(n):
        ph = i / n
        pts, op = [], []
        for k in range(25):
            a = 2 * math.pi * (k / 24 + ph)
            pts.append(f'{_n(cx + rx * math.cos(a))} {_n(cy + ry * math.sin(a))}')
            front = math.sin(a) > 0
            op.append('1' if front != back else '0')
        out += (f'<g>{star4(0, 0, 2.4 * s, GOLD if not back else "#fff3bf")}'
                f'<animateTransform attributeName="transform" type="translate" values="{";".join(pts)}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="{";".join(op)}" dur="{dur}s" repeatCount="indefinite" calcMode="discrete"/></g>')
    return out


def drop_canvas():
    cv = Canvas(15, 19)
    cv.ellipse(7.5, 12.5, 6, 5.5, 'm')
    cv.tri([(2.2, 11), (7.5, 0.6), (12.8, 11)], 'm')
    body = set(cv.px)
    for (x, y), c in list(cv.px.items()):
        if (x + 2, y) not in body or (x, y + 2) not in body:
            cv.px[(x, y)] = 'd'
    cv.outline('k')
    for x, y in ((4, 11), (4, 12), (5, 10), (6, 7)):
        cv.put(x, y, 'h')
    return cv


# ---------------------------------------------------------------- sleepy coder cat, seen from behind (banner intro)
CAT_PAL = {'m': LAV, 'd': '#9b82f0', 'k': OUTL, 'J': '#4dabf7', 'j': '#1c7ed6', 'h': '#343a40', 'H': '#868e96', 'n': '#63e6be'}


def catback_canvas():
    cv = Canvas(28, 26)
    cv.ellipse(14, 22, 11, 6.5, 'J')                 # hoodie shoulders
    cv.ellipse(14, 16.5, 7.5, 3, 'j')                # hood bunched at the neck
    cv.tri([(6.8, 9), (7.4, 1.2), (12, 5)], 'd')     # ears (back side)
    cv.ellipse(14, 10, 7.8, 6.6, 'm')                # head
    cv.mirror()
    for x in range(6, 22):                           # headphone band
        yy = 3.4 + ((x - 13.5) / 7.6) ** 2 * 3.6
        cv.put(x, yy, 'h')
    cv.ellipse(6.2, 10.5, 1.9, 2.6, 'h')             # ear cups
    cv.ellipse(21.8, 10.5, 1.9, 2.6, 'h')
    cv.put(6, 10, 'n')
    cv.put(21, 10, 'n')
    for x, y in ((23, 23), (24, 22), (25, 21), (25, 20), (26, 19)):   # tail peeking out
        cv.put(x, y, 'm')
    cv.outline('k')
    for x in range(8, 21, 4):                        # hoodie seam
        cv.put(x, 24, 'j')
    return cv


# ---------------------------------------------------------------- Commit Crystal, magic circle, runes
CRY_PAL = {'c': CYAN, 'C': CYAN_L, 'D': CYAN_D, 'k': '#0b3d4a', 'w': '#ffffff'}


def crystal_canvas():
    cv = Canvas(9, 14)
    cv.tri([(0.5, 4.5), (4.5, 0.2), (8.5, 4.5)], 'c')
    cv.rect(1, 4, 7, 9, 'c')
    cv.tri([(0.5, 9), (4.5, 13.8), (8.5, 9)], 'c')
    cv.recolor('c', 'D', lambda x, y: x >= 5)
    cv.recolor('c', 'C', lambda x, y: x <= 2 and 3 <= y <= 9)
    cv.outline('k')
    cv.put(2, 4, 'w')
    cv.put(2, 5, 'w')
    return cv


def crystal(s=3, x=0, y=0, extra=''):
    return crystal_canvas().svg(CRY_PAL, s, x, y, extra)


def runes(n, seed='slime-runes'):
    """n made-up rune glyphs (3 x 5, left-right symmetric) as pixel lists."""
    r = seed_rng(seed)
    out = []
    while len(out) < n:
        cells = [(x, y) for y in range(5) for x in range(2) if r.random() < .55] + [(1, y) for y in range(5) if r.random() < .5]
        px = set()
        for x, y in cells:
            px.add((x, y))
            px.add((2 - x, y))
        if 5 <= len(px) <= 11:
            out.append(sorted(px))
    return out


def rune_path(px, x, y, s):
    return ''.join(f'M{_n(x + gx * s)} {_n(y + gy * s)}h{_n(s)}v{_n(s)}h{_n(-s)}z' for gx, gy in px)


def magic_circle(cx, cy, r, color=TEAL, dur=14, squash=.32, opacity=1.0):
    """Flat rotating circle of runes seen in perspective."""
    rs = runes(16, 'circle')
    ring = ''
    for i, px in enumerate(rs):
        a = 2 * math.pi * i / len(rs)
        gx, gy = r * .82 * math.cos(a), r * .82 * math.sin(a)
        ring += (f'<path transform="rotate({_n(math.degrees(a) + 90)} {_n(gx)} {_n(gy)})" '
                 f'd="{rune_path(px, gx - 3 * r / 120, gy - 5 * r / 120, 2 * r / 120)}" fill="{color}"/>')
    tri = ' '.join(f'{_n(r * .62 * math.cos(a))},{_n(r * .62 * math.sin(a))}' for a in (math.pi * (k * 2 / 3 - .5) for k in range(3)))
    tri2 = ' '.join(f'{_n(r * .62 * math.cos(a))},{_n(r * .62 * math.sin(a))}' for a in (math.pi * (k * 2 / 3 + .5) for k in range(3)))
    return (f'<g transform="translate({_n(cx)} {_n(cy)}) scale(1 {squash})" opacity="{opacity}">'
            f'<g filter="url(#soft)"><animateTransform attributeName="transform" type="rotate" values="0;360" dur="{dur}s" repeatCount="indefinite"/>'
            f'<circle r="{_n(r)}" fill="none" stroke="{color}" stroke-width="{_n(r / 30)}"/>'
            f'<circle r="{_n(r * .93)}" fill="none" stroke="{color}" stroke-width="{_n(r / 70)}" stroke-dasharray="{_n(r / 12)} {_n(r / 20)}"/>'
            f'<circle r="{_n(r * .7)}" fill="none" stroke="{color}" stroke-width="{_n(r / 45)}"/>'
            f'<polygon points="{tri}" fill="none" stroke="{color}" stroke-width="{_n(r / 60)}"/>'
            f'<polygon points="{tri2}" fill="none" stroke="{color}" stroke-width="{_n(r / 60)}"/>'
            f'<circle r="{_n(r * .2)}" fill="none" stroke="{color}" stroke-width="{_n(r / 50)}"/>{ring}</g></g>')


# ---------------------------------------------------------------- allies (four AI partners as original fantasy creatures)
def lantern_canvas():
    """Lantern spirit: a paper lantern with a little flame heart and a sleepy-happy face."""
    cv = Canvas(24, 26)
    cv.rect(11, 0, 12, 2, 'w')                        # hanging cord
    cv.ellipse(12, 13.5, 8.6, 8.4, 'o')               # paper body
    cv.rect(7, 4, 16, 5, 'w')                         # top cap
    cv.rect(7, 22, 16, 23, 'w')                       # bottom cap
    for x in (5, 8):                                  # ribs
        for y in range(6, 22):
            if cv.px.get((x, y)) == 'o':
                cv.put(x, y, 'O')
    cv.ellipse(12, 16.5, 3.6, 3.8, 'y')               # flame halo
    cv.rect(11, 24, 12, 25, 'r')                      # tassel
    cv.mirror()
    cv.tri([(9.2, 18.5), (12, 11.6), (14.8, 18.5)], 'Y')   # flame
    cv.ellipse(12, 17.4, 2.2, 2.0, 'Y')
    cv.rect(11, 17, 12, 18, 'W')
    cv.outline('k')
    for ex in (8, 15):                                # eyes
        cv.rect(ex, 10, ex, 11, 'k')
    cv.put(7, 13, 'p')
    cv.put(16, 13, 'p')
    cv.put(11, 13, 'k')
    cv.put(12, 13, 'k')
    for x, y in ((6, 8), (6, 9), (7, 7)):
        cv.put(x, y, 'L')
    return cv, {'o': '#ef8a5f', 'O': '#cf6a42', 'y': '#ffc078', 'Y': '#ffe066', 'W': '#ffffff', 'w': '#6b3f2a', 'r': '#e03131',
                'k': '#3a1c12', 'p': '#ff6b6b', 'L': '#ffe3d3'}


def owl_canvas():
    """Owl sage: round green owl with gold spectacles holding a book."""
    cv = Canvas(24, 25)
    cv.tri([(3.6, 9), (4.4, 1.0), (9.5, 6)], 'd')     # ear tufts
    cv.ellipse(12, 13.5, 8.6, 9.2, 'g')               # body
    cv.ellipse(4.4, 15.5, 2.4, 5.2, 'd')              # wings
    cv.ellipse(12, 18, 5, 4.4, 'L')                   # belly
    cv.ellipse(8.4, 10.4, 3.2, 3.0, 'L')              # face discs
    cv.put(9, 22, 'b')
    cv.put(10, 22, 'b')
    cv.mirror()
    cv.outline('k')
    for ex in (7, 15):                                # eyes + spectacles
        cv.rect(ex, 9, ex + 1, 11, 'k')
        cv.put(ex, 9, 'w')
    for x in range(5, 19):
        if x in (5, 10, 13, 18):
            for y in (8, 9, 10, 11, 12):
                cv.put(x, y, 'y')
        elif x in (6, 7, 8, 9, 14, 15, 16, 17):
            cv.put(x, 7, 'y')
            cv.put(x, 13, 'y')
    cv.put(11, 9, 'y')
    cv.put(12, 9, 'y')
    cv.rect(11, 13, 12, 14, 'b')                      # beak
    cv.rect(6, 18, 17, 21, 'w')                       # open book
    cv.rect(6, 22, 17, 22, 'B')
    for x in (6, 17):
        cv.rect(x, 18, x, 22, 'B')
    for x in (7, 8, 15, 16):
        cv.put(x, 17, 'w')
    cv.rect(11, 18, 12, 21, 'B')
    for y in (19, 21):
        cv.rect(8, y, 10, y, 'l')
        cv.rect(13, y, 15, y, 'l')
    cv.put(4, 4, 'L')
    return cv, {'g': '#20b486', 'd': '#0b7a5a', 'L': '#d3f9e8', 'k': '#0b2f26', 'w': '#ffffff', 'y': GOLD, 'b': '#ff922b', 'B': '#c92a2a', 'l': '#adb5bd'}


def golem_canvas():
    """Stone golem smith: boulder shoulders, a small head with glowing eyes, a chest rune and a forge hammer."""
    cv = Canvas(30, 27)
    cv.ellipse(6, 11, 5, 4.2, 'S')                    # shoulders
    cv.ellipse(20, 11, 5, 4.2, 'S')
    cv.rect(6, 9, 20, 20, 'S')                        # torso
    cv.ellipse(3.5, 17.5, 2.6, 4, 'S')                # fists
    cv.ellipse(22.5, 17.5, 2.6, 4, 'S')
    cv.rect(7, 21, 11, 25, 'S')                       # legs
    cv.rect(15, 21, 19, 25, 'S')
    cv.rect(9, 2, 17, 8, 'S')                         # head
    r = seed_rng('golem')
    for (x, y) in list(cv.px):
        if r.random() < .12 and 3 < y < 24:
            cv.px[(x, y)] = 'D'
    cv.rect(24, 4, 24, 19, 'w')                       # hammer handle
    cv.rect(21, 1, 28, 5, 'H')                        # hammer head
    cv.outline('k')
    cv.rect(21, 1, 28, 1, 'I')
    for x in range(9, 18):                            # brow shadow
        cv.put(x, 4, 'D')
    cv.rect(10, 5, 11, 6, 'c')                        # eyes
    cv.rect(15, 5, 16, 6, 'c')
    for x, y in ((12, 12), (13, 12), (11, 13), (14, 13), (11, 14), (14, 14), (12, 15), (13, 15)):   # chest rune
        cv.put(x, y, 'c')
    for x, y in ((9, 2), (10, 2), (11, 2), (16, 2), (2, 8), (3, 7), (4, 7), (21, 7), (22, 7)):  # moss
        cv.put(x, y, 'M')
    return cv, {'S': '#9aa3ae', 'D': '#76808b', 'k': '#262a30', 'w': '#8d5524', 'H': '#495057', 'I': '#adb5bd', 'c': CYAN, 'M': '#69db7c'}


def whale_canvas():
    """Sky whale: side view, swimming left, with star freckles."""
    cv = Canvas(34, 20)
    cv.ellipse(15, 10, 12.5, 6.6, 'b')                # body
    cv.ellipse(9, 8.6, 6.5, 6.4, 'b')                 # big head
    cv.tri([(25, 8), (32.5, 2.5), (30, 10.5)], 'b')   # tail flukes
    cv.tri([(25, 10), (32.5, 16.5), (30, 9.5)], 'b')
    cv.tri([(13, 13.5), (19, 13.5), (12, 19)], 'B')   # fin
    cv.ellipse(12, 13.6, 9.5, 2.8, 'L')               # belly
    for x in range(5, 21, 2):                         # belly grooves
        cv.put(x, 14, 'l')
    cv.outline('k')
    cv.rect(6, 8, 7, 9, 'k')                          # eye
    cv.put(6, 8, 'w')
    for x, y in ((3, 11), (4, 12), (5, 12)):          # smile
        cv.put(x, y, 'k')
    for x, y in ((14, 5), (19, 7), (22, 5), (11, 4)):  # star freckles
        cv.put(x, y, 'y')
    cv.put(5, 10, 'p')
    return cv, {'b': '#5c9cf5', 'B': '#3b6fd1', 'L': '#d0ebff', 'l': '#a5d8ff', 'k': '#14264d', 'w': '#ffffff', 'y': '#fff3bf', 'p': '#ffa8c5'}


ALLY_CANVAS = {'CLAUDE': lantern_canvas, 'CHATGPT': owl_canvas, 'CODEX': golem_canvas, 'ANTIGRAVITY': whale_canvas}


# ---------------------------------------------------------------- repo buildings (domain)
BUILD_KINDS = [(0, 'LỀU TRẠI'), (15, 'NHÀ GỖ'), (50, 'THÁP PHÁP SƯ'), (150, 'LÂU ĐÀI')]


def build_kind(commits):
    return sum(commits >= t for t, _ in BUILD_KINDS[1:])


def building_canvas(kind):
    """kind 0 tent, 1 cottage, 2 mage tower, 3 castle. Roof colour 'R'/'r' comes from the repo language."""
    if kind == 0:
        cv = Canvas(20, 18)
        cv.tri([(0.5, 17), (10, 3.5), (19.5, 17)], 'R')
        for x in range(2, 19, 4):
            for (px, py) in list(cv.px):
                if px == x and cv.px[(px, py)] == 'R':
                    cv.px[(px, py)] = 'r'
        cv.tri([(7.5, 17), (10, 10), (12.5, 17)], 'd')
        cv.rect(10, 0, 10, 4, 'w')
        cv.rect(11, 0, 13, 1, 'F')
        cv.outline('k')
        return cv
    if kind == 1:
        cv = Canvas(26, 24)
        cv.rect(17, 3, 19, 9, 'S')                    # chimney
        cv.rect(4, 12, 21, 23, 'W')                   # walls
        cv.tri([(0.5, 13), (13, 2), (25.5, 13)], 'R')
        cv.rect(11, 17, 14, 23, 'd')                  # door
        cv.rect(6, 15, 8, 17, 'y')
        cv.rect(17, 15, 19, 17, 'y')
        for (x, y) in list(cv.px):
            if cv.px[(x, y)] == 'R' and (x + y) % 4 == 0:
                cv.px[(x, y)] = 'r'
        cv.outline('k')
        cv.put(13, 20, 'y')
        return cv
    if kind == 2:
        cv = Canvas(20, 38)
        cv.rect(4, 13, 15, 37, 'W')
        cv.tri([(0.5, 15), (10, 0.5), (19.5, 15)], 'R')
        cv.rect(1, 13, 18, 15, 'r')
        for y in range(18, 37, 3):                    # stone courses
            for x in range(4 + (y % 2) * 2, 16, 4):
                cv.put(x, y, 'w')
        cv.rect(9, 18, 10, 21, 'y')
        cv.rect(9, 25, 10, 28, 'y')
        cv.rect(8, 32, 11, 37, 'd')
        cv.outline('k')
        cv.put(10, 0, 'F')
        cv.put(11, 0, 'F')
        return cv
    cv = Canvas(44, 38)
    cv.rect(11, 12, 32, 37, 'W')                      # keep
    for x in range(11, 33, 3):                        # crenellations
        cv.rect(x, 9, x + 1, 11, 'W')
    for tx in (1, 34):                                # side towers
        cv.rect(tx, 14, tx + 8, 37, 'W')
        cv.tri([(tx - 1.5, 15), (tx + 4.5, 3), (tx + 10.5, 15)], 'R')
        cv.rect(tx + 3, 19, tx + 5, 22, 'y')
        cv.rect(tx + 3, 27, tx + 5, 30, 'y')
    cv.rect(19, 2, 24, 8, 'W')                        # central spire
    cv.tri([(17, 3), (21.5, -4), (26, 3)], 'R')
    cv.rect(18, 26, 25, 37, 'd')                      # gate
    cv.ellipse(21.5, 26.5, 3.6, 3, 'd')
    cv.rect(14, 16, 16, 19, 'y')
    cv.rect(27, 16, 29, 19, 'y')
    cv.rect(20, 4, 23, 6, 'y')
    for y in range(14, 37, 4):
        for x in range(12 + (y % 2) * 2, 32, 5):
            if cv.px.get((x, y)) == 'W':
                cv.put(x, y, 'w')
    cv.outline('k')
    for x in range(19, 25):
        cv.put(x, 30, 'k')
        cv.put(x, 33, 'k')
    return cv


def building_svg(kind, roof, s, x, y, moss=0.0, seed='x'):
    """(x, y) = bottom-centre of the building."""
    cv = building_canvas(kind)
    if moss > 0:
        r = seed_rng(seed + 'moss')
        for (px, py), c in list(cv.px.items()):
            if c in ('W', 'w', 'S') and r.random() < moss * (0.25 + py / cv.h):
                cv.px[(px, py)] = 'M'
    pal = {'R': roof, 'r': mix(roof, '#000000', .25), 'W': '#efe3cf', 'w': '#cdbfa6', 'S': '#9aa3ae', 'd': '#7a4e2d',
           'y': '#ffe066', 'k': OUTL, 'F': PINK_D, 'M': '#5fbf6f'}
    return cv.svg(pal, s, x - cv.w * s / 2, y - cv.h * s), cv.w * s, cv.h * s


# ---------------------------------------------------------------- forest tiles (contribution map)
FOREST_FLOOR = ['#1d3940', '#20433f', '#1f4a3f', '#1e4f43', '#1b5544']


def forest_tile(x, y, lvl, k, t=19):
    out = f'<rect x="{x}" y="{y}" width="{t - 1}" height="{t - 1}" fill="{FOREST_FLOOR[lvl]}"/>'
    if lvl == 0:
        out += f'<rect x="{x + 8}" y="{y + 9}" width="2" height="2" fill="#2c5a55"/>'
    elif lvl == 1:   # sprout
        out += (f'<rect x="{x + 8}" y="{y + 8}" width="2" height="7" fill="{TEAL_D}"/><rect x="{x + 5}" y="{y + 7}" width="3" height="2" fill="{TEAL}"/>'
                f'<rect x="{x + 10}" y="{y + 5}" width="3" height="2" fill="{TEAL}"/>')
    elif lvl == 2:   # glowing mushroom
        cap = PINK if k % 2 else '#da77f2'
        out += (f'<rect x="{x + 8}" y="{y + 9}" width="3" height="6" fill="#fff0f6"/><rect x="{x + 4}" y="{y + 5}" width="11" height="4" fill="{cap}"/>'
                f'<rect x="{x + 6}" y="{y + 3}" width="7" height="2" fill="{cap}"/><rect x="{x + 6}" y="{y + 6}" width="2" height="2" fill="#fff"/>')
    elif lvl == 3:   # crystal
        out += (f'<path d="M{x + 9} {y + 2}l5 5v6l-5 4-5-4v-6z" fill="{CYAN}"/><path d="M{x + 9} {y + 2}l5 5v6l-5 4z" fill="{CYAN_D}"/>'
                f'<rect x="{x + 6}" y="{y + 7}" width="2" height="4" fill="{CYAN_L}"/>')
    else:            # old tree with glowing fruit
        out += (f'<rect x="{x + 7}" y="{y + 11}" width="4" height="6" fill="#6b4226"/><rect x="{x + 2}" y="{y + 2}" width="14" height="10" fill="#2b8a3e"/>'
                f'<rect x="{x + 4}" y="{y}" width="10" height="3" fill="#2b8a3e"/><rect x="{x + 4}" y="{y + 3}" width="6" height="3" fill="#51cf66"/>'
                f'<rect x="{x + 12}" y="{y + 6}" width="2" height="2" fill="{GOLD}"/><rect x="{x + 5}" y="{y + 8}" width="2" height="2" fill="{GOLD}"/>')
    return out
