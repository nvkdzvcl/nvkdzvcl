"""Shared pieces for the BYTE BEASTS profile, an original pixel monster-collecting RPG theme.

Everything here is drawn from scratch:
- a 5x7 pixel font (upper case) with Vietnamese diacritics composed from NFD marks;
- a tiny raster Canvas used to build pixel creatures out of ellipses and triangles, with auto outline and shading;
- the trainer cat Catouis, the partner line Promptail -> Commitail -> Deployfox (a terminal fox whose tail tip
  is a blinking `>_` cursor), the BUG enemy, the floppy "Save Disk", and procedural beasts seeded by repo names.
"""
import hashlib
import random
import unicodedata

from ninja_kit import graphql, svg_open  # noqa: F401  (re-exported for the profile scripts)

# ---------------------------------------------------------------- palette
SKY_TOP, SKY_BOT = '#6ec3ff', '#d9f1ff'
GRASS, GRASS_D, GRASS_DD, GRASS_L = '#62c462', '#3f9a46', '#2a6e35', '#9be29b'
DIRT, DIRT_D = '#e9cf94', '#c9a463'
BOX, EDGE, BOX_IN = '#fbfaf2', '#2b2540', '#b9b2d0'
TEXT, SOFT = '#2b2540', '#6b6385'
RED, GOLD, BLUE, LAV, ORANGE, NEON, PINK = '#e8504a', '#f7c948', '#4dabf7', '#cba6f7', '#ff7a18', '#51cf66', '#f783ac'
NIGHT = '#1b1830'


def _n(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return s if s not in ('', '-0') else '0'


# ---------------------------------------------------------------- pixel font
_G = {
    'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'B': ['####.', '#...#', '#...#', '####.', '#...#', '#...#', '####.'],
    'C': ['.###.', '#...#', '#....', '#....', '#....', '#...#', '.###.'],
    'D': ['####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.'],
    'Đ': ['####.', '.#..#', '.#..#', '###.#', '.#..#', '.#..#', '####.'],
    'E': ['#####', '#....', '#....', '####.', '#....', '#....', '#####'],
    'F': ['#####', '#....', '#....', '####.', '#....', '#....', '#....'],
    'G': ['.###.', '#...#', '#....', '#.###', '#...#', '#...#', '.####'],
    'H': ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'I': ['###', '.#.', '.#.', '.#.', '.#.', '.#.', '###'],
    'J': ['..###', '...#.', '...#.', '...#.', '#..#.', '#..#.', '.##..'],
    'K': ['#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'],
    'L': ['#....', '#....', '#....', '#....', '#....', '#....', '#####'],
    'M': ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'],
    'N': ['#...#', '#...#', '##..#', '#.#.#', '#..##', '#...#', '#...#'],
    'O': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'P': ['####.', '#...#', '#...#', '####.', '#....', '#....', '#....'],
    'Q': ['.###.', '#...#', '#...#', '#...#', '#.#.#', '#..#.', '.##.#'],
    'R': ['####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'],
    'S': ['.####', '#....', '#....', '.###.', '....#', '....#', '####.'],
    'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
    'U': ['#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'V': ['#...#', '#...#', '#...#', '#...#', '#...#', '.#.#.', '..#..'],
    'W': ['#...#', '#...#', '#...#', '#.#.#', '#.#.#', '#.#.#', '.#.#.'],
    'X': ['#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#'],
    'Y': ['#...#', '#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..'],
    'Z': ['#####', '....#', '...#.', '..#..', '.#...', '#....', '#####'],
    '0': ['.###.', '#...#', '#..##', '#.#.#', '##..#', '#...#', '.###.'],
    '1': ['.#.', '##.', '.#.', '.#.', '.#.', '.#.', '###'],
    '2': ['.###.', '#...#', '....#', '...#.', '..#..', '.#...', '#####'],
    '3': ['####.', '....#', '....#', '.###.', '....#', '....#', '####.'],
    '4': ['...#.', '..##.', '.#.#.', '#..#.', '#####', '...#.', '...#.'],
    '5': ['#####', '#....', '####.', '....#', '....#', '#...#', '.###.'],
    '6': ['.###.', '#....', '#....', '####.', '#...#', '#...#', '.###.'],
    '7': ['#####', '....#', '...#.', '..#..', '.#...', '.#...', '.#...'],
    '8': ['.###.', '#...#', '#...#', '.###.', '#...#', '#...#', '.###.'],
    '9': ['.###.', '#...#', '#...#', '.####', '....#', '....#', '.###.'],
    ' ': ['..', '..', '..', '..', '..', '..', '..'],
    '.': ['.', '.', '.', '.', '.', '.', '#'],
    ',': ['..', '..', '..', '..', '..', '.#', '#.'],
    '!': ['#', '#', '#', '#', '#', '.', '#'],
    '?': ['.###.', '#...#', '....#', '...#.', '..#..', '.....', '..#..'],
    ':': ['.', '.', '#', '.', '.', '#', '.'],
    ';': ['..', '..', '.#', '..', '..', '.#', '#.'],
    "'": ['#', '#', '.', '.', '.', '.', '.'],
    '"': ['#.#', '#.#', '...', '...', '...', '...', '...'],
    '-': ['....', '....', '....', '####', '....', '....', '....'],
    '+': ['.....', '..#..', '..#..', '#####', '..#..', '..#..', '.....'],
    '=': ['....', '....', '####', '....', '####', '....', '....'],
    '/': ['....#', '....#', '...#.', '..#..', '.#...', '#....', '#....'],
    '\\': ['#....', '#....', '.#...', '..#..', '...#.', '....#', '....#'],
    '|': ['#', '#', '#', '#', '#', '#', '#'],
    '<': ['...#', '..#.', '.#..', '#...', '.#..', '..#.', '...#'],
    '>': ['#...', '.#..', '..#.', '...#', '..#.', '.#..', '#...'],
    '_': ['.....', '.....', '.....', '.....', '.....', '.....', '#####'],
    '%': ['##..#', '##..#', '...#.', '..#..', '.#...', '#..##', '#..##'],
    '#': ['.#.#.', '.#.#.', '#####', '.#.#.', '#####', '.#.#.', '.#.#.'],
    '(': ['.#', '#.', '#.', '#.', '#.', '#.', '.#'],
    ')': ['#.', '.#', '.#', '.#', '.#', '.#', '#.'],
    '[': ['##', '#.', '#.', '#.', '#.', '#.', '##'],
    ']': ['##', '.#', '.#', '.#', '.#', '.#', '##'],
    '{': ['.##', '.#.', '.#.', '#..', '.#.', '.#.', '.##'],
    '}': ['##.', '.#.', '.#.', '..#', '.#.', '.#.', '##.'],
    '*': ['.....', '#.#.#', '.###.', '#####', '.###.', '#.#.#', '.....'],
    '&': ['.##..', '#..#.', '#.#..', '.#...', '#.#.#', '#..#.', '.##.#'],
    '@': ['.###.', '#...#', '#.###', '#.#.#', '#.###', '#....', '.###.'],
    '$': ['..#..', '.####', '#.#..', '.###.', '..#.#', '####.', '..#..'],
    '~': ['.....', '.....', '.#...', '#.#.#', '...#.', '.....', '.....'],
    '×': ['.....', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '.....'],
    '·': ['.', '.', '.', '#', '.', '.', '.'],
    '…': ['.....', '.....', '.....', '.....', '.....', '.....', '#.#.#'],
    '→': ['.....', '..#..', '...#.', '#####', '...#.', '..#..', '.....'],
    '←': ['.....', '..#..', '.#...', '#####', '.#...', '..#..', '.....'],
    '★': ['..#..', '..#..', '#####', '.###.', '.###.', '##.##', '#...#'],
    '♥': ['.....', '.#.#.', '#####', '#####', '.###.', '..#..', '.....'],
    '▶': ['#...', '##..', '###.', '####', '###.', '##..', '#...'],
    '▼': ['.....', '.....', '#####', '.###.', '..#..', '.....', '.....'],
    '✓': ['.....', '....#', '...##', '#.##.', '###..', '.#...', '.....'],
    '♪': ['..##.', '..#.#', '..#..', '..#..', '.##..', '###..', '.#...'],
    '█': ['####', '####', '####', '####', '####', '####', '####'],
    '░': ['#.#.', '.#.#', '#.#.', '.#.#', '#.#.', '.#.#', '#.#.'],
}
_MARK = {
    'circ': [(2, -2), (1, -1), (3, -1)],
    'breve': [(0, -2), (4, -2), (1, -1), (2, -1), (3, -1)],
    'grave': [(1, -2), (2, -1)],
    'acute': [(3, -2), (2, -1)],
    'tilde': [(1, -2), (2, -2), (4, -2), (0, -1), (3, -1)],
    'hook': [(1, -3), (2, -3), (3, -2), (2, -1)],
}
_TONE = {'̀': 'grave', '́': 'acute', '̃': 'tilde', '̉': 'hook'}
_MOD = {'̂': 'circ', '̆': 'breve'}
_cache = {}


def _glyph(ch):
    """(pixels, advance width) for one upper-case character; Vietnamese marks are stacked above (or dot below)."""
    if ch in _cache:
        return _cache[ch]
    if ch in _G:
        base, marks = ch, ''
    else:
        nfd = unicodedata.normalize('NFD', ch)
        base, marks = nfd[0], nfd[1:]
    rows = _G.get(base, _G['?'])
    w = len(rows[0])
    px = [(x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c == '#']
    off = (w - 5) // 2
    mods = [_MOD[m] for m in marks if m in _MOD]
    dy = -2 if mods else 0
    for m in mods:
        px += [(x + off, y) for x, y in _MARK[m]]
    for m in marks:
        if m in _TONE:
            px += [(x + off, y + dy) for x, y in _MARK[_TONE[m]]]
        elif m == '̛':  # horn (Ơ, Ư)
            px += [(w, -1), (w, 0)]
        elif m == '̣':  # dot below
            px += [(w // 2, 8)]
    if '̛' in marks:
        w += 1
    _cache[ch] = (px, w)
    return px, w


def text_width(s, size, spacing=1):
    s = s.upper()
    return (sum(_glyph(c)[1] + spacing for c in s) - spacing) * size if s else 0


def ptext(s, x, y, size, fill, anchor='start', shadow=None, extra='', spacing=1):
    """Pixel text as a single path. (x, y) is the top-left of the cap height; marks rise up to 5 units above."""
    s = s.upper()
    total = text_width(s, size, spacing)
    if anchor == 'middle':
        x -= total / 2
    elif anchor == 'end':
        x -= total
    rows, cx = {}, 0
    for ch in s:
        px, w = _glyph(ch)
        for gx, gy in px:
            rows.setdefault(gy, set()).add(cx + gx)
        cx += w + spacing
    d = []
    for gy in sorted(rows):
        xs = sorted(rows[gy])
        start = prev = xs[0]
        for v in xs[1:] + [None]:
            if v is not None and v == prev + 1:
                prev = v
                continue
            d.append(f'M{_n(x + start * size)} {_n(y + gy * size)}h{_n((prev - start + 1) * size)}v{_n(size)}h{_n(-(prev - start + 1) * size)}z')
            if v is not None:
                start = prev = v
    path = ''.join(d)
    out = ''
    if shadow:
        out += f'<path transform="translate({_n(size)} {_n(size)})" d="{path}" fill="{shadow}"/>'
    return out + f'<path d="{path}" fill="{fill}"{extra}/>'


def wrap(s, limit):
    words, lines, cur = s.split(), [], ''
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > limit:
            lines.append(cur)
            cur = w
        else:
            cur = f'{cur} {w}' if cur else w
    return lines + ([cur] if cur else [])


# ---------------------------------------------------------------- raster canvas for pixel sprites
class Canvas:
    def __init__(self, w, h):
        self.w, self.h, self.px = w, h, {}

    def put(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[(x, y)] = c

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(self.h):
            for x in range(self.w):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                    self.px[(x, y)] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.put(x, y, c)

    def tri(self, pts, c):
        (ax, ay), (bx, by), (qx, qy) = pts

        def side(px, py, x1, y1, x2, y2):
            return (px - x2) * (y1 - y2) - (x1 - x2) * (py - y2)
        for y in range(self.h):
            for x in range(self.w):
                p = (x + .5, y + .5)
                d1, d2, d3 = side(*p, ax, ay, bx, by), side(*p, bx, by, qx, qy), side(*p, qx, qy, ax, ay)
                if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                    self.px[(x, y)] = c

    def recolor(self, src, dst, where=lambda x, y: True):
        for (x, y), c in list(self.px.items()):
            if c == src and where(x, y):
                self.px[(x, y)] = dst

    def mirror(self):
        """Copy the left half onto the right half (symmetric front-facing sprites)."""
        half = self.w // 2
        for y in range(self.h):
            for x in range(half):
                c = self.px.get((x, y))
                if c is None:
                    self.px.pop((self.w - 1 - x, y), None)
                else:
                    self.px[(self.w - 1 - x, y)] = c

    def outline(self, c='k'):
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if (x, y) not in self.px and any((x + dx, y + dy) in self.px for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    add.append((x, y))
        for p in add:
            self.px[p] = c

    @classmethod
    def from_rows(cls, rows):
        cv = cls(len(rows[0]), len(rows))
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c != '.':
                    cv.px[(x, y)] = c
        return cv

    def svg(self, pal, s=1, x=0, y=0, extra=''):
        by_color = {}
        for (px, py), c in self.px.items():
            by_color.setdefault(c, {}).setdefault(py, []).append(px)
        parts = [f'<g transform="translate({_n(x)} {_n(y)}) scale({_n(s)})" shape-rendering="crispEdges"{extra}>']
        for c, rows in by_color.items():
            d = []
            for py in sorted(rows):
                xs = sorted(rows[py])
                start = prev = xs[0]
                for v in xs[1:] + [None]:
                    if v is not None and v == prev + 1:
                        prev = v
                        continue
                    d.append(f'M{start} {py}h{prev - start + 1}v1h-{prev - start + 1}z')
                    if v is not None:
                        start = prev = v
            parts.append(f'<path d="{"".join(d)}" fill="{pal.get(c, c)}"/>')
        return ''.join(parts) + '</g>'


# ---------------------------------------------------------------- characters
TRAINER_ROWS = [
    '...k........k...',
    '..kmk.kkkk.kmk..',
    '..kmkkcccckkmk..',
    '.kmmkccwwcckmmk.',
    '.kmmkcccccckmmk.',
    '.kmBBBBBBBBBBmk.',
    '.kmmmmmmmmmmmmk.',
    '.kmmewmmmmewmmk.',
    '.kmmeemmmmeemmk.',
    '.kmpmmmnnmmmpmk.',
    '..kmmmmmmmmmmk..',
    '...kJbJYYJbJk...',
    '..kJJbJwwJbJJk..',
    '..kmJbJJJJbJmk.m',
    '...kJJJJJJJJk.mm',
    '...kPPPkkPPPk.m.',
    '...kPPk..kPPk...',
    '..kRRRk..kRRRk..',
]
TRAINER_PAL = {'k': '#2b2540', 'm': LAV, 'c': ORANGE, 'B': '#d9480f', 'w': '#ffffff', 'e': '#2b2540', 'p': PINK,
               'n': '#f06595', 'J': BLUE, 'b': '#8d5524', 'P': '#343a40', 'R': '#e03131', 'Y': '#ced4da'}
TRAINER_W, TRAINER_H = 16, 18


def trainer(s=5, x=0, y=0, extra='', bell_color=None):
    pal = dict(TRAINER_PAL, Y=bell_color) if bell_color else TRAINER_PAL
    return Canvas.from_rows(TRAINER_ROWS).svg(pal, s, x, y, extra)


PARTNER_NAMES = ['PROMPTAIL', 'COMMITAIL', 'DEPLOYFOX']
PARTNER_PAL = {'f': '#3a4766', 'F': '#28314a', 'l': '#5d6f99', 'g': NEON, 'y': '#b2f2bb', 'w': '#ffffff', 'k': '#11131c', 'o': ORANGE}


def partner_canvas(stage):
    """The terminal fox, side view facing right. Stage 1..3 grows and gains a commit-graph stripe, collar, mane, tails."""
    k = (1.0, 1.25, 1.5)[stage - 1]
    cv = Canvas(int(27 * k) + 3, int(19 * k) + 3)

    def E(cx, cy, rx, ry, c):
        cv.ellipse(1 + cx * k, 1 + cy * k, rx * k, ry * k, c)

    def T(pts, c):
        cv.tri([(1 + px * k, 1 + py * k) for px, py in pts], c)

    tails = [[(5.5, 11.0), (3.8, 9.6), (2.6, 7.6), (2.4, 5.4), (3.2, 3.4)]]
    if stage == 3:
        tails += [[(5.5, 11.5), (3.2, 11.2), (1.6, 9.8), (1.0, 7.8)], [(5.6, 10.5), (4.8, 8.2), (5.0, 6.0), (6.0, 4.4)]]
    for tail in tails:
        for i, (tx, ty) in enumerate(tail):
            E(tx, ty, 1.9 - i * .1, 1.9 - i * .1, 'f')
        E(*tail[-1], 1.3, 1.3, 'g')
    E(11, 11.5, 6, 3.8, 'f')                     # body
    E(15.5, 10.4, 2.6, 3.1, 'f')                 # chest
    for lx in (6.6, 9.2, 13.4, 15.8):            # legs
        cv.rect(1 + lx * k, 1 + 13 * k, 1 + lx * k + max(1, round(1.3 * k)) - 1, 1 + 17.2 * k, 'f')
    E(19, 6.5, 3.8, 3.4, 'f')                    # head
    E(22.6, 7.7, 2.3, 1.5, 'f')                  # snout
    T([(16.2, 4.6), (17.0, -0.4), (19.2, 3.4)], 'f')   # ears
    T([(19.4, 3.8), (21.6, 0.0), (21.9, 4.8)], 'f')
    if stage == 3:                               # mane spikes
        T([(13.0, 7.6), (14.0, 3.0), (16.0, 6.6)], 'f')
        T([(10.5, 8.4), (11.2, 4.6), (13.2, 7.8)], 'f')
    E(12.2, 13.4, 4.6, 1.3, 'l')                 # belly
    E(17.6, 2.6, .55, .95, 'g')                  # inner ears
    E(20.9, 2.9, .55, .95, 'g')
    if stage >= 2:                               # commit-graph stripe along the back
        y = 1 + 8.6 * k
        for gx in range(int(1 + 7 * k), int(1 + 14.5 * k)):
            cv.put(gx, y, 'g')
        for gx in (7.4, 10.6, 13.8):
            cv.put(1 + gx * k, y, 'y')
            cv.put(1 + gx * k, y - 1, 'y')
        E(16.9, 8.9, .9, 2.4, 'g')               # neon collar
    ex, ey = 1 + 20.1 * k, 1 + 5.6 * k           # eye
    cv.put(ex, ey, 'y')
    cv.put(ex + 1, ey, 'k')
    if stage >= 2:
        cv.put(ex, ey + 1, 'y')
    cv.put(1 + 24.7 * k, 1 + 7.0 * k, 'k')       # nose
    cv.outline('k')
    cv.recolor('f', 'F', lambda x, y: y > 1 + 13.2 * k)
    return cv, k


def partner(stage, s=5, x=0, y=0, cursor=True, extra=''):
    cv, k = partner_canvas(stage)
    g = cv.svg(PARTNER_PAL, s, x, y, extra)
    if cursor:  # a blinking `>_` floats by the tail tip
        tx, ty = x + (1 + 3.2 * k) * s, y + (1 + 3.4 * k) * s
        g += (f'<g opacity="1">{ptext(">_", tx - 6 * s * .45, ty - 11 * s * .45, s * .45, NEON)}'
              '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/></g>')
    return g


def partner_size(stage, s=5):
    cv, _ = partner_canvas(stage)
    return cv.w * s, cv.h * s


BUG_PAL = {'r': '#e03131', 'R': '#a51d1d', 'h': '#3b2a5a', 'd': '#3b2a5a', 'y': '#ffd43b', 'p': '#ffa8a8', 'w': '#ffffff', 'k': '#1a1325'}


def bug_canvas():
    cv = Canvas(26, 23)
    for leg in ([(5, 12), (4, 11), (3, 11), (2, 10)], [(5, 15), (4, 15), (3, 15), (2, 16)], [(6, 18), (5, 19), (4, 20), (3, 21)]):
        for p in leg:
            cv.put(*p, 'd')
    for p in [(10, 4), (9, 3), (8, 2), (7, 1)]:
        cv.put(*p, 'd')
    cv.put(6, 1, 'y')
    cv.ellipse(13, 14, 8, 7.6, 'r')
    cv.ellipse(13, 6.6, 4.8, 3.3, 'h')
    for yy in range(9, 22):
        cv.put(12, yy, 'k')
    cv.ellipse(8.6, 12.2, 1.5, 1.5, 'p')
    cv.ellipse(9.4, 17.4, 1.7, 1.4, 'p')
    cv.put(10, 7, 'y')
    cv.put(11, 7, 'y')
    cv.put(11, 6, 'k')
    cv.put(10, 6, 'k')
    cv.put(9, 5, 'k')
    cv.put(7, 10, 'w')
    cv.mirror()
    cv.outline('k')
    cv.recolor('r', 'R', lambda x, y: y > 18)
    return cv


def bug(s=5, x=0, y=0, extra=''):
    return bug_canvas().svg(BUG_PAL, s, x, y, extra)


# Cat Bell: Catouis's own capture item, a collar bell with a lavender bow and a keyhole slit; its metal follows the level.
BELL_TIERS = [(0, 'ĐỒNG', {'b': '#d08c4b', 'h': '#f6d3a5', 'd': '#9c5a26'}),
              (25, 'BẠC', {'b': '#c9ced6', 'h': '#ffffff', 'd': '#8a93a0'}),
              (60, 'VÀNG', {'b': '#fcc419', 'h': '#fff3bf', 'd': '#e67700'})]
BELL_W, BELL_H = 18, 19


def bell_tier(level):
    return [t for t in BELL_TIERS if level >= t[0]][-1]


def bell_canvas():
    cv = Canvas(BELL_W, BELL_H)
    cv.ellipse(9, 11.4, 6.6, 6.2, 'b')                   # body
    cv.rect(8, 3, 9, 4, 'b')                             # neck
    cv.ellipse(9, 2.6, 1.9, 1.9, 'b')                    # loop
    cv.put(8, 2, 'k')
    cv.put(9, 2, 'k')
    cv.tri([(2.4, 0.4), (8.4, 2.6), (2.4, 5.2)], 'r')    # bow
    cv.tri([(15.6, 0.4), (9.6, 2.6), (15.6, 5.2)], 'r')
    cv.put(8, 2, 'R')
    cv.put(9, 2, 'R')
    cv.ellipse(6.6, 9.0, 1.7, 1.4, 'h')                  # shine
    cv.rect(8, 12, 9, 13, 'k')                           # keyhole slit
    cv.rect(8, 14, 9, 16, 'k')
    cv.put(7, 12, 'k')
    cv.put(10, 12, 'k')
    cv.outline('k')
    cv.recolor('b', 'd', lambda x, y: y > 14 and (x < 6 or x > 11 or y > 16))
    return cv


def bell(level, s=4, x=0, y=0, extra=''):
    pal = dict(bell_tier(level)[2], r=LAV, R='#9775fa', k='#1a1325')
    return bell_canvas().svg(pal, s, x, y, extra)


# Commit Capsule: a horizontal pill, lavender and neon halves, with a little screen in the middle.
CAP_W, CAP_H = 22, 12
CAP_PAL = {'L': '#b197fc', 'l': '#e5dbff', 'N': NEON, 'n': '#b2f2bb', 's': NIGHT, 'g': '#69db7c', 'k': '#1a1325'}


def capsule_halves():
    """Left (lavender) and right (neon) halves as separate canvases sharing one coordinate frame."""
    full = Canvas(CAP_W, CAP_H)
    full.ellipse(6, 6, 5, 5, 'L')
    full.ellipse(16, 6, 5, 5, 'N')
    full.rect(6, 1, 10, 10, 'L')
    full.rect(11, 1, 15, 10, 'N')
    full.rect(4, 2, 9, 2, 'l')
    full.rect(12, 2, 17, 2, 'n')
    full.rect(8, 4, 13, 7, 's')                          # screen
    full.put(9, 5, 'g')
    full.put(10, 6, 'g')
    full.put(11, 5, 'g')
    full.put(12, 4, 'g')
    full.outline('k')
    for yy in range(1, 11):                              # seam
        full.put(10, yy, 'k') if full.px.get((10, yy)) not in ('s', 'g') else None
    left, right = Canvas(CAP_W, CAP_H), Canvas(CAP_W, CAP_H)
    left.px = {p: c for p, c in full.px.items() if p[0] <= 10}
    right.px = {p: c for p, c in full.px.items() if p[0] > 10}
    return left, right


def capsule(s=3, x=0, y=0, extra=''):
    left, right = capsule_halves()
    return f'<g{extra}>' + left.svg(CAP_PAL, s, x, y) + right.svg(CAP_PAL, s, x, y) + '</g>'


# ---------------------------------------------------------------- procedural beasts (one per repo)
def _hex(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    (r1, g1, b1), (r2, g2, b2) = _hex(a), _hex(b)
    return '#%02x%02x%02x' % (round(r1 + (r2 - r1) * t), round(g1 + (g2 - g1) * t), round(b1 + (b2 - b1) * t))


ACCENTS = ['#ffd43b', '#ff922b', '#f06595', '#51cf66', '#4dabf7', '#cc5de8', '#22b8cf']
SYL1 = ['BYT', 'PIX', 'KOD', 'LOO', 'ZIP', 'NUL', 'GIT', 'HEX', 'BIN', 'DEB', 'RAM', 'CAC', 'LIN', 'JSO', 'VEC']
SYL2 = ['ON', 'EX', 'IX', 'ORA', 'UMP', 'LET', 'OTH', 'ARA', 'EON', 'OBO', 'IPS', 'URA']


def seed_rng(seed):
    return random.Random(int(hashlib.md5(seed.encode()).hexdigest()[:8], 16))


def beast_canvas(seed, main):
    r = seed_rng(seed)
    dark, light = mix(main, '#000000', .38), mix(main, '#ffffff', .5)
    accent = r.choice([a for a in ACCENTS if a.lower() != main.lower()])
    cv = Canvas(22, 22)
    cx = 11.0
    body = r.choice(['round', 'tall', 'wide', 'pear'])
    bcy, brx, bry = {'round': (13.5, 7, 6.5), 'tall': (12.5, 5.5, 7.8), 'wide': (14.5, 8.6, 5.2), 'pear': (15, 7.2, 4.8)}[body]
    arms = r.choice(['nubs', 'wings', 'none'])
    if arms == 'wings':
        cv.tri([(cx - 5, bcy - 2), (cx - 10.6, bcy - 6), (cx - 9.6, bcy + 2)], 'L')
    elif arms == 'nubs':
        cv.ellipse(cx - brx - .2, bcy + 1, 1.6, 2.4, 'M')
    cv.ellipse(cx - 4, 20.3, 2.2, 1.3, 'D')          # feet
    cv.ellipse(cx, bcy, brx, bry, 'M')
    top = bcy - bry
    if body == 'pear' or (body == 'wide' and r.random() < .5):
        cv.ellipse(cx, bcy - bry - 2.5, 5.2, 4.2, 'M')
        top = bcy - bry - 6.7
    ears = r.choice(['cat', 'horn', 'antenna', 'sprout', 'spikes', 'none'])
    if ears == 'cat':
        cv.tri([(cx - 5.4, top + 2.6), (cx - 4.6, top - 2.8), (cx - 1.8, top + 1.4)], 'M')
        cv.put(cx - 4.4, top, 'A')
    elif ears == 'horn':
        cv.rect(cx - 4.5, top - 2.5, cx - 4.5, top + 1, 'A')
        cv.put(cx - 5.5, top - 3, 'A')
    elif ears == 'antenna':
        cv.rect(cx - 2.5, top - 3, cx - 2.5, top, 'D')
        cv.ellipse(cx - 2.5, top - 3.8, 1.2, 1.2, 'A')
    elif ears == 'sprout':
        cv.ellipse(cx - 1.6, top - 1.5, 1.9, 1.1, 'A')
        cv.rect(cx - .5, top - 2, cx - .5, top, 'D')
    elif ears == 'spikes':
        for sx in (cx - 5.5, cx - 2.2):
            cv.tri([(sx, top + 1.6), (sx + 1.6, top - 2.4), (sx + 3.2, top + 1.6)], 'A')
    belly = r.random() < .7
    if belly:
        cv.ellipse(cx, bcy + bry * .3, brx * .55, bry * .5, 'L')
    for _ in range(r.randint(0, 3)):                 # spots on the left half (mirrored later)
        sx, sy = r.uniform(cx - brx + 1.5, cx - 1.5), r.uniform(bcy - bry + 2, bcy + bry - 2)
        if cv.px.get((int(sx), int(sy))) == 'M':
            cv.put(sx, sy, 'D')
    face_y = int(top + (3.2 if top < bcy - bry - 1 else 2.6) + (bry * .35 if body in ('tall', 'round') and top == bcy - bry else 0))
    eyes = r.choice(['two', 'two', 'one', 'sleepy'])
    if eyes == 'two':
        cv.rect(cx - 4, face_y, cx - 3, face_y + 1, 'W')
        cv.put(cx - 3, face_y + 1, 'k')
    elif eyes == 'one':
        cv.rect(cx - 2, face_y - 1, cx - 1, face_y + 1, 'W')
        cv.put(cx - 1, face_y, 'k')
        cv.put(cx - 1, face_y + 1, 'k')
    else:
        cv.rect(cx - 4, face_y + 1, cx - 3, face_y + 1, 'k')
    mouth = r.choice(['smile', 'fang', 'o'])
    my = face_y + 3
    cv.put(cx - 1, my, 'k')
    if mouth == 'smile':
        cv.put(cx - 2, my - 1, 'k')
    elif mouth == 'fang':
        cv.put(cx - 2, my, 'k')
        cv.put(cx - 2, my + 1, 'W')
    if r.random() < .5:
        cv.put(cx - 5, face_y + 2, 'C')
    cv.mirror()
    cv.outline('k')
    cv.recolor('M', 'D', lambda x, y: y > bcy + bry * .55)
    pal = {'M': main, 'D': dark, 'L': light, 'A': accent, 'W': '#ffffff', 'k': '#1a1325', 'C': PINK}
    name = seed_rng(seed + '#name')
    species = name.choice(SYL1) + name.choice(SYL2)
    return cv, pal, species


def beast(seed, main, s=5, x=0, y=0, extra=''):
    cv, pal, species = beast_canvas(seed, main)
    return cv.svg(pal, s, x, y, extra), species


# ---------------------------------------------------------------- UI pieces
def stepped(x, y, w, h, u):
    """Rectangle with stepped (pixel) corners."""
    return (f'M{_n(x + u)} {_n(y)}H{_n(x + w - u)}V{_n(y + u)}H{_n(x + w)}V{_n(y + h - u)}H{_n(x + w - u)}V{_n(y + h)}'
            f'H{_n(x + u)}V{_n(y + h - u)}H{_n(x)}V{_n(y + u)}H{_n(x + u)}Z')


def pbox(x, y, w, h, fill=BOX, edge=EDGE, u=4, inner=BOX_IN, shadow=True):
    out = ''
    if shadow:
        out += f'<path d="{stepped(x + u, y + u, w, h, u)}" fill="#000" opacity=".18"/>'
    out += f'<path d="{stepped(x, y, w, h, u)}" fill="{edge}"/><path d="{stepped(x + u, y + u, w - 2 * u, h - 2 * u, u)}" fill="{fill}"/>'
    if inner:
        out += f'<path d="{stepped(x + 2 * u, y + 2 * u, w - 4 * u, h - 4 * u, u)}" fill="none" stroke="{inner}" stroke-width="2"/>'
    return out


def bar_color(frac):
    return NEON if frac > .5 else GOLD if frac > .2 else RED


def bar(x, y, w, frac, color=None, h=10, label=None, size=2, label_fill=TEXT, back='#e9e5f5'):
    """Segmented pixel meter with an optional pixel label on its left."""
    out = ''
    if label:
        out += ptext(label, x, y + (h - 7 * size) / 2, size, label_fill)
        lw = text_width(label, size) + 2 * size + 4
        x, w = x + lw, w - lw
    color = color or bar_color(frac)
    out += f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{h}" fill="{EDGE}"/>'
    out += f'<rect x="{_n(x + 2)}" y="{_n(y + 2)}" width="{_n(w - 4)}" height="{h - 4}" fill="{back}"/>'
    fw = max(0, (w - 4) * min(1, frac))
    if fw:
        out += f'<rect x="{_n(x + 2)}" y="{_n(y + 2)}" width="{_n(fw)}" height="{h - 4}" fill="{color}"/>'
        out += f'<rect x="{_n(x + 2)}" y="{_n(y + 2)}" width="{_n(fw)}" height="{max(1, (h - 4) // 3)}" fill="#fff" opacity=".35"/>'
    return out


def type_chip(x, y, label, color, size=2):
    w = text_width(label, size) + 12
    fg = TEXT if sum(_hex(color)) > 520 else '#ffffff'
    return (f'<path d="{stepped(x, y, w, 7 * size + 10, 2)}" fill="{color}" stroke="{EDGE}" stroke-width="2"/>'
            + ptext(label, x + 6, y + 5, size, fg)), w


def cloud(x, y, s=4, fill='#ffffff'):
    rows = ['...####....', '..######...', '.#########.', '###########', '.#########.']
    cv = Canvas.from_rows([r.replace('#', 'c') for r in rows])
    return cv.svg({'c': fill}, s, x, y)


def grass_tuft(x, y, s=3, c1=GRASS_D, c2=GRASS_DD):
    rows = ['.a...a.', '.a.a.a.', 'aa.a.aa', 'abaaaba']
    return Canvas.from_rows(rows).svg({'a': c1, 'b': c2}, s, x, y)
