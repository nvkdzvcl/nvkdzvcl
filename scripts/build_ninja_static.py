"""Generate the static ninja-theme SVGs: section headers, divider, footer and the summoning-scroll arsenal.

Usage: python scripts/build_ninja_static.py .
"""
import sys
from pathlib import Path

from ninja_kit import (CHAKRA, CREAM, EMBER, GOLD, INK, INK_SOFT, INK_TEXT, JP, MONO, ORANGE, PAPER, PAPER_EDGE, RED,
                       SPRITE_H, SPRITE_W, defs, hanko, kunai, shuriken, svg_open)

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = ROOT / 'assets' / 'ninja'
(OUT / 'headers').mkdir(parents=True, exist_ok=True)
SANS = 'Segoe UI,Ubuntu,Helvetica,Arial,sans-serif'


def write(name, parts):
    (OUT / name).write_text('\n'.join(parts) + '\n', encoding='utf-8')
    print('wrote', OUT / name)


# ---------------------------------------------------------------- section headers
HEADERS = [('file', '忍者登録証', '我が名と道', '忍'),
           ('arsenal', '召喚の巻', 'AIの相棒と武器', '巻'),
           ('stats', '忍の能力', 'チャクラと戦績', '力'),
           ('missions', '任務板', '遂行中の任務', '任'),
           ('rooftops', '屋根を駆ける', '毎日の積み重ね', '走')]
for key, title, sub, seal in HEADERS:
    tw = len(title) * 40
    write(f'headers/{key}.svg', [
        svg_open(1200, 96, title, f'Section header: {title} — {sub}'), defs(),
        shuriken(34, 46, 1.05, 3.0, '#ced4da'),
        f'<text x="72" y="60" font-family="{JP}" font-size="40" font-weight="900" letter-spacing="2" fill="url(#fire)" '
        f'stroke="{INK}" stroke-width="4" paint-order="stroke" filter="url(#ink)">{title}</text>',
        f'<text x="{92 + tw}" y="58" font-family="{JP}" font-size="17" font-weight="700" letter-spacing="3" fill="#b8a48f">— {sub} —</text>',
        f'<path d="M70 76 C300 70 700 82 1130 74 L1130 79 C700 88 300 78 70 82 Z" fill="url(#brushline)" filter="url(#brush)"/>',
        hanko(1160, 44, seal, 46, -5),
        '</svg>'])

# ---------------------------------------------------------------- divider: kunai pointing at a spinning shuriken
write('divider.svg', [
    svg_open(1200, 40, '', 'divider'), defs(),
    '<linearGradient id="dl" x1="0" x2="1"><stop stop-color="#ff7a18" stop-opacity="0"/><stop offset=".5" stop-color="#ff7a18"/><stop offset="1" stop-color="#ff7a18" stop-opacity="0"/></linearGradient>',
    '<rect x="60" y="19" width="1080" height="1.5" fill="url(#dl)"/>',
    kunai(520, 20, 90, .5), kunai(680, 20, -90, .5),
    shuriken(600, 20, .62, 2.2, '#ced4da'),
    '<circle cy="20" r="2" fill="#ffd43b"><animate attributeName="cx" values="60;1140" dur="7s" repeatCount="indefinite"/>'
    '<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.9;1" dur="7s" repeatCount="indefinite"/></circle>',
    '</svg>'])

# ---------------------------------------------------------------- footer
foot = [svg_open(1200, 210, '作り続ける。それが我が道。', 'Footer: rooftops under the moon and a ninja cat running across them.'), defs(),
        '<clipPath id="fc"><rect width="1200" height="210" rx="22"/></clipPath><g clip-path="url(#fc)">',
        '<rect width="1200" height="210" fill="url(#nightsky)"/>',
        '<circle cx="1040" cy="70" r="80" fill="url(#moonglow)"/><circle cx="1040" cy="70" r="38" fill="url(#moon)"/>',
        '<path d="M0 160 L120 120 L240 150 L380 108 L520 150 L660 118 L800 152 L940 112 L1080 150 L1200 128 V210 H0 Z" fill="#1a1124"/>']
x = -10
roofs = []
while x < 1210:
    w = 70 + (x * 37 % 40)
    ridge = 162 + (x * 13 % 22)
    roofs.append((x + w / 2, ridge))
    foot.append(f'<rect x="{x + 6}" y="{ridge + 20}" width="{w - 12}" height="60" fill="{INK}"/>'
                f'<path d="M{x - 10} {ridge + 18} Q{x + w * .15:.0f} {ridge + 24} {x + w * .22:.0f} {ridge} H{x + w * .78:.0f} Q{x + w * .85:.0f} {ridge + 24} {x + w + 10} {ridge + 18} L{x + w + 4} {ridge + 26} H{x - 4} Z" fill="{INK}"/>')
    x += w + 8
path = f'M{roofs[0][0]:.0f} {roofs[0][1]:.0f}' + ''.join(
    f' Q{(a[0] + b[0]) / 2:.0f} {min(a[1], b[1]) - 34:.0f} {b[0]:.0f} {b[1]:.0f}' for a, b in zip(roofs, roofs[1:]))
foot += [f'<g><g transform="translate({-SPRITE_W * .3:.1f} {-SPRITE_H * .6:.1f}) scale(.6)"><use href="#ninja"/></g>'
         f'<animateMotion dur="16s" repeatCount="indefinite" path="{path}"/></g>',
         f'<text x="600" y="84" text-anchor="middle" font-family="{JP}" font-size="34" font-weight="900" letter-spacing="6" fill="url(#fire)" '
         f'stroke="{INK}" stroke-width="4" paint-order="stroke" filter="url(#ink)">作り続ける。それが我が道。</text>',
         f'<text x="600" y="116" text-anchor="middle" font-family="{JP}" font-size="16" letter-spacing="4" fill="#b8a48f">— Catouis ・ コードの里より —</text>',
         shuriken(296, 72, .55, 2.6, '#ced4da'), shuriken(904, 72, .55, 2.6, '#ced4da'),
         '</g><rect x="1" y="1" width="1198" height="208" rx="22" fill="none" stroke="#ff7a18" stroke-opacity=".4" stroke-width="2"/></svg>']
write('footer.svg', foot)

# ---------------------------------------------------------------- arsenal: four hanging summoning scrolls (unroll once on load)
GLYPH = {
    'claude': '<g stroke="#fff" stroke-width="4" stroke-linecap="round">' + ''.join(
        f'<line x1="0" y1="-5" x2="0" y2="-15" transform="rotate({a})"/>' for a in range(0, 360, 45)) + '</g>',
    'chatgpt': '<path d="M-14-11h28a4 4 0 0 1 4 4v14a4 4 0 0 1-4 4H-4l-8 7v-7h-2a4 4 0 0 1-4-4V-7a4 4 0 0 1 4-4z" fill="#fff"/>',
    'codex': '<path d="M-6-11L-16 0L-6 11M6-11L16 0L6 11" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
    'antigravity': '<path d="M0-16C8-8 8 4 5 10H-5C-8 4-8-8 0-16z" fill="#fff"/><circle cy="-3" r="3" fill="#1e1e2e"/>'
                   '<path d="M-5 10l-5 6M5 10l5 6M0 12v6" stroke="#fff" stroke-width="3" stroke-linecap="round"/>',
}
TOOLS = [('claude', 'Claude', '最強の相棒', '壱', '#d97757'), ('chatgpt', 'ChatGPT', '知恵の泉', '弐', '#10a37f'),
         ('codex', 'Codex', '書の術', '参', '#8839ef'), ('antigravity', 'Antigravity', '浮遊の術', '肆', '#1e66f5')]
SW, TOP, BOTTOM = 250, 26, 226
arsenal = [svg_open(1200, 290, '召喚の巻 — Claude, ChatGPT, Codex, Antigravity',
                    'Four hanging summoning scrolls unroll to reveal the AI tools: Claude first, then ChatGPT, Codex and Antigravity.'), defs()]
for i, (key, name, caption, num, color) in enumerate(TOOLS):
    x = 40 + i * 286
    cx = x + SW / 2
    begin = .25 + i * .3
    unroll = f'dur="1.1s" begin="{begin}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .3 1"'
    arsenal.append(f'<clipPath id="u{i}"><rect x="{x - 20}" y="{TOP}" width="{SW + 40}" height="0">'
                   f'<animate attributeName="height" values="0;{BOTTOM - TOP}" {unroll}/></rect></clipPath>')
    arsenal.append(f'<g><animateTransform attributeName="transform" type="rotate" values="-1.2 {cx} 6;1.2 {cx} 6;-1.2 {cx} 6" dur="{4 + i * .4:.1f}s" repeatCount="indefinite"/>'
                   f'<path d="M{cx - 40} {TOP - 2} L{cx} 6 L{cx + 40} {TOP - 2}" fill="none" stroke="#b08968" stroke-width="2"/><circle cx="{cx}" cy="6" r="4" fill="{GOLD}"/>'
                   f'<g clip-path="url(#u{i})">'
                   f'<rect x="{x}" y="{TOP}" width="{SW}" height="{BOTTOM - TOP}" fill="{color}"/>'
                   f'<rect x="{x + 12}" y="{TOP + 12}" width="{SW - 24}" height="{BOTTOM - TOP - 24}" fill="{PAPER}" filter="url(#paper)"/>'
                   f'<rect x="{x + 12}" y="{TOP + 12}" width="{SW - 24}" height="{BOTTOM - TOP - 24}" fill="none" stroke="{PAPER_EDGE}" stroke-width="2"/>'
                   f'<circle cx="{cx}" cy="{TOP + 62}" r="30" fill="{color}"/><circle cx="{cx}" cy="{TOP + 62}" r="34" fill="none" stroke="{color}" stroke-opacity=".35" stroke-width="2"/>'
                   f'<g transform="translate({cx} {TOP + 62})">{GLYPH[key]}</g>'
                   f'<text x="{cx}" y="{TOP + 126}" text-anchor="middle" font-family="{SANS}" font-size="27" font-weight="900" fill="{INK_TEXT}">{name}</text>'
                   f'<text x="{cx}" y="{TOP + 156}" text-anchor="middle" font-family="{JP}" font-size="19" font-weight="700" letter-spacing="3" fill="{INK_SOFT}">「{caption}」</text>'
                   f'{hanko(x + SW - 34, TOP + 34, num, 30, 6)}'
                   + (f'<text x="{x + 26}" y="{TOP + 36}" font-family="{JP}" font-size="12" font-weight="900" fill="{RED}">筆頭</text>' if i == 0 else '') +
                   '</g>'
                   f'<rect x="{x - 10}" y="{TOP - 6}" width="{SW + 20}" height="12" rx="4" fill="#3b2416"/>'
                   f'<rect x="{x - 16}" y="{TOP - 5}" width="8" height="10" rx="3" fill="{GOLD}"/><rect x="{x + SW + 8}" y="{TOP - 5}" width="8" height="10" rx="3" fill="{GOLD}"/>'
                   f'<g><animateTransform attributeName="transform" type="translate" values="0 {-(BOTTOM - TOP)};0 0" {unroll}/>'
                   f'<rect x="{x - 10}" y="{BOTTOM - 6}" width="{SW + 20}" height="14" rx="5" fill="#3b2416"/>'
                   f'<rect x="{x - 16}" y="{BOTTOM - 4}" width="8" height="10" rx="3" fill="{GOLD}"/><rect x="{x + SW + 8}" y="{BOTTOM - 4}" width="8" height="10" rx="3" fill="{GOLD}"/></g>'
                   '</g>')
arsenal += [f'<text x="600" y="276" text-anchor="middle" font-family="{JP}" font-size="18" font-weight="700" letter-spacing="8" fill="{GOLD}">— 得意な武器 —</text>',
            '</svg>']
write('arsenal.svg', arsenal)
