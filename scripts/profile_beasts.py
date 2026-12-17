"""Render the BYTE BEASTS profile into assets/beasts/: an original pixel monster-RPG theme with Vietnamese text.

banner.svg    battle story banner (see beast_banner.py)
typing.svg    dialog strip that types three lines
headers/*.svg section headers
trainer.svg   trainer card; 8 laptop-sticker badges unlock from real data
dex.svg       field notebook with the four AI partners
stats.svg     partner terminal + six stats
party.svg     six repos as procedurally generated beasts (level from commits, HP from freshness)
route.svg     last year of contributions as an overworld map; Catouis walks to today
divider.svg, footer.svg
"""
import datetime as dt
import html
import math
import os
from pathlib import Path

import beast_banner
from beast_kit import (BLUE, BOX, DIRT, DIRT_D, EDGE, GOLD, GRASS, GRASS_D, GRASS_DD, GRASS_L, LAV, NEON, NIGHT, ORANGE,
                       PARTNER_NAMES, PINK, RED, SKY_BOT, SKY_TOP, SOFT, TEXT, TRAINER_PAL, TRAINER_ROWS, Canvas, _n, bar,
                       beast, bell, bell_tier, BELL_W, BELL_H, capsule, cloud, grass_tuft, mix, partner, partner_size, pbox, ptext, stepped, svg_open, text_width,
                       trainer, type_chip, wrap, _glyph)
from ninja_kit import exp_cdf
from profile_data import load

OUT = Path(os.environ.get('BEASTS_OUT', 'assets/beasts'))
(OUT / 'headers').mkdir(parents=True, exist_ok=True)
D = load()
TOTAL = D.total_all
LEVEL = max(1, min(99, math.isqrt(TOTAL)))
LVL_FRAC = 1.0 if LEVEL == 99 else (TOTAL - LEVEL ** 2) / ((LEVEL + 1) ** 2 - LEVEL ** 2)
EVOS = [0, 500, 1500]
STAGE = 1 + sum(TOTAL >= t for t in EVOS[1:])
PNAME = PARTNER_NAMES[STAGE - 1]
NEXT_EVO = EVOS[STAGE] if STAGE < 3 else None
PLAYED = (D.now - D.created).days
BELL_COLOR = bell_tier(LEVEL)[2]['b']
TIER = bell_tier(LEVEL)[1]
HEADER_INK = '#8f82c4'  # readable on both GitHub light and dark backgrounds
esc = html.escape


def write(name, parts):
    path = OUT / name
    path.write_text(''.join(parts) + '\n', encoding='utf-8')
    print('wrote', path, f'{path.stat().st_size // 1024} KB')


def kf(pts, dur):
    """values/keyTimes for a timeline given as (seconds, value) pairs, padded to start at 0 and end at 1."""
    if pts[0][0] > 0:
        pts = [(0, pts[0][1])] + pts
    if pts[-1][0] < dur:
        pts = pts + [(dur, pts[-1][1])]
    return ';'.join(str(v) for _, v in pts), ';'.join(f'{max(0, t) / dur:.4f}' for t, _ in pts)


def ago_vi(stamp):
    days = (D.now - dt.datetime.fromisoformat(stamp.replace('Z', '+00:00'))).days
    return 'HÔM NAY' if days == 0 else f'{days} NGÀY TRƯỚC' if days < 30 else f'{days // 30} THÁNG TRƯỚC' if days < 365 else f'{days // 365} NĂM TRƯỚC'


SKY_DEF = (f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{SKY_TOP}"/><stop offset="1" stop-color="{SKY_BOT}"/></linearGradient>'
           '<linearGradient id="cyber" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#120f24"/><stop offset="1" stop-color="#3d2a6e"/></linearGradient>')

# =========================================================================== banner
write('banner.svg', [beast_banner.render({'total': TOTAL, 'level': LEVEL, 'stage': STAGE})])

# =========================================================================== typing strip
LINES = ['ĐANG VIBE CODING CÙNG AI…', 'BẮT BUG MỖI NGÀY, LƯU VÀO SỔ TAY.', 'SHIP ĐỂ HỌC, TỪNG BƯỚC MỘT.']
PER, TW, TH, TS = 4.2, 1200, 76, 3
dur = PER * len(LINES)
p = [svg_open(TW, TH, 'Đang vibe coding cùng AI', 'A pixel dialog box types: ' + ' / '.join(LINES)), pbox(4, 4, TW - 14, TH - 14)]
for i, line in enumerate(LINES):
    t0 = i * PER
    w_line = text_width(line, TS)
    x = (TW - w_line) / 2
    y = (TH - 7 * TS) / 2 + 1
    widths, acc = [], 0
    for ch in line.upper():
        acc += (_glyph(ch)[1] + 1) * TS
        widths.append(acc)
    pts = [(t0 - .001, 0), (t0, 0)] + [(t0 + (j + 1) * .055, w_) for j, w_ in enumerate(widths)] + [(t0 + PER - .35, widths[-1]), (t0 + PER - .349, 0)]
    pts = [(max(0, t), v) for t, v in pts]
    v, k = kf(pts, dur)
    p.append(f'<clipPath id="ty{i}"><rect x="{_n(x - 2)}" y="0" height="{TH}" width="0"><animate attributeName="width" dur="{dur}s" repeatCount="indefinite" '
             f'values="{v}" keyTimes="{k}" calcMode="discrete"/></rect></clipPath><g clip-path="url(#ty{i})">{ptext(line, x, y, TS, TEXT)}</g>')
p.append(f'<g>{ptext("▼", TW - 44, TH - 30, 2, TEXT)}<animate attributeName="opacity" values="1;0" dur=".6s" repeatCount="indefinite" calcMode="discrete"/></g></svg>')
write('typing.svg', p)

# =========================================================================== section headers
BOOK = ['kkkkkkkkkk', 'krrrrrrrwk', 'krrrrrrrwk', 'krryyyrrwk', 'krryyyrrwk', 'krrrrrrrwk', 'krrrrrrrwk', 'krrrrrrrwk', 'krrrrrrrwk', 'kkkkkkkkkk']
MAP = ['kkkkkkkkkk', 'kggggbbbgk', 'kgggbbbggk', 'kggggggggk', 'kgrgggrggk', 'kggrgrgggk', 'kgggrggggk', 'kbbgrgrggk', 'kbbbggggrk', 'kkkkkkkkkk']
HEART = ['.kk..kk.', 'krrkkrrk', 'krwrrrrk', 'krrrrrrk', '.krrrrk.', '..krrk..', '...kk...']
ICON_PAL = {'k': EDGE, 'r': RED, 'y': GOLD, 'w': '#ffffff', 'g': GRASS, 'b': BLUE}
ICONS = {
    'trainer': Canvas.from_rows(TRAINER_ROWS[:11]).svg(TRAINER_PAL, 2.6, 20, 22),
    'dex': Canvas.from_rows(BOOK).svg(ICON_PAL, 4, 22, 22),
    'stats': Canvas.from_rows(HEART).svg(ICON_PAL, 5, 22, 24),
    'party': capsule(2.2, 18, 28),
    'route': Canvas.from_rows(MAP).svg(ICON_PAL, 4, 22, 22),
}
HEADERS = {
    'trainer': ('THẺ HUẤN LUYỆN VIÊN', 'NGƯỜI CẦM MÁY LÀ AI?'),
    'dex': ('SỔ TAY THÚ TRIỆU HỒI', '4 BẠN AI ĐỒNG HÀNH'),
    'stats': ('CHỈ SỐ NHÂN VẬT', 'SỐ LIỆU THẬT TỪ GITHUB'),
    'party': ('ĐỘI HÌNH REPO', 'MỖI REPO LÀ MỘT CON THÚ'),
    'route': ('BẢN ĐỒ HÀNH TRÌNH', 'MỖI Ô LÀ MỘT NGÀY CODE'),
}
for key, (title, sub) in HEADERS.items():
    bw = 84 + text_width(title, 4) + 30
    hp = [svg_open(1200, 84, title, f'Section header: {title} — {sub}'), pbox(6, 10, bw, 62), ICONS[key], ptext(title, 80, 27, 4, TEXT)]
    sx = bw + 34
    hp.append(ptext(sub, sx, 30, 2, HEADER_INK))
    hp.append(''.join(f'<rect x="{x}" y="52" width="8" height="4" fill="{HEADER_INK}" opacity=".6"/>' for x in range(sx, 1190, 16)))
    hp.append('</svg>')
    write(f'headers/{key}.svg', hp)

# =========================================================================== trainer card
CW, CH = 1200, 430
t = [svg_open(CW, CH, f'Thẻ huấn luyện viên — Catouis, LV{LEVEL}',
              f'Trainer card: Catouis, level {LEVEL}, {TOTAL} contributions, partner {PNAME.title()}. Badges unlock from real GitHub data.'),
     f'<defs>{SKY_DEF}</defs>', pbox(20, 14, 1160, 400, fill='#f4f1ff'),
     f'<path d="{stepped(36, 30, 1128, 50, 4)}" fill="#6f56d9"/>',
     ptext('THẺ HUẤN LUYỆN VIÊN · BYTE BEASTS', 58, 48, 3, '#ffffff'),
     ptext(f'ID NO.{D.user_id}', 1142, 50, 2.5, '#ffe066', anchor='end')]
PX, PY, PW, PH = 52, 100, 250, 236
t.append(f'<clipPath id="pc"><rect x="{PX}" y="{PY}" width="{PW}" height="{PH}"/></clipPath><g clip-path="url(#pc)">'
         f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="url(#sky)"/>{cloud(PX + 20, PY + 24, 3)}{cloud(PX + 150, PY + 50, 3)}'
         f'<rect x="{PX}" y="{PY + PH - 64}" width="{PW}" height="64" fill="{GRASS}"/><rect x="{PX}" y="{PY + PH - 34}" width="{PW}" height="20" fill="{DIRT}"/>'
         f'{trainer(8, PX + 20, PY + PH - 26 - 144, bell_color=BELL_COLOR)}')
ppw, pph = partner_size(STAGE, 3)
t.append(partner(STAGE, 3, PX + PW - ppw - 4, PY + PH - 22 - pph) + '</g>')
t.append(f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="none" stroke="{EDGE}" stroke-width="4"/>')
t.append(pbox(PX + PW - 92, PY + 8, 84, 92, inner=None, u=3) + bell(LEVEL, 3, PX + PW - 77, PY + 14)
         + ptext(f'CHUÔNG {TIER}', PX + PW - 50, PY + 80, 1.4, TEXT, anchor='middle'))
t.append(ptext(f'LV{LEVEL}', PX, PY + PH + 22, 3, TEXT) + bar(PX + 96, PY + PH + 20, PW - 96, LVL_FRAC, color=BLUE, label='EXP', size=2, h=16))
fields = [('TÊN', 'CATOUIS'), ('QUÊ', 'KHÁNH HOÀ · VIỆT NAM'), ('NGHỀ', 'VIBE CODER · BẠN CỦA AI'), ('LỐI CHƠI', 'MÔ TẢ → BUILD → THỬ → SỬA'),
          ('NHIÊN LIỆU', 'TÒ MÒ · CÀ PHÊ · AI'), ('TÂM TRẠNG', 'HUHU (NHƯNG VẪN SHIP)'),
          ('THỜI GIAN CHƠI', f'{PLAYED} NGÀY · TỪ {D.created.month}/{D.created.year}'), ('ĐÓNG GÓP', f'{TOTAL} · ★ {D.stars}')]
FX, FY = 334, 104
for i, (label, value) in enumerate(fields):
    y = FY + i * 31
    t.append(ptext(label, FX, y + 2, 2, '#6f56d9') + ptext(value, FX + 176, y, 2.2, RED if label == 'TÊN' else TEXT)
             + ''.join(f'<rect x="{x}" y="{y + 21}" width="4" height="2" fill="{"#cfc8e8"}"/>' for x in range(FX, 830, 8)))
BADGES = [('PR', 'ĐẦU TIÊN', 'PR', '#4dabf7', D.prs >= 1), ('100', 'ĐÓNG GÓP', '100', '#51cf66', TOTAL >= 100),
          ('1000', 'ĐÓNG GÓP', '1K', '#fab005', TOTAL >= 1000), ('CHUỖI', '7 NGÀY', '7', '#ff922b', D.longest >= 7),
          ('CHUỖI', '30 NGÀY', '30', '#f03e3e', D.longest >= 30), ('10', 'REPO', '10', '#845ef7', D.repo_count >= 10),
          ('NGÔI SAO', 'ĐẦU TIÊN', '★', '#fcc419', D.stars >= 1), ('50', 'PR', '50', '#20c997', D.prs >= 50)]
earned = sum(b[4] for b in BADGES)
BX, BY = 860, 100
t.append(pbox(BX - 14, BY - 6, 316, 300, fill='#2b2540', edge=EDGE, inner='#4a4166'))  # laptop lid
t.append(ptext(f'HUY HIỆU {earned}/8', BX + 144, BY + 12, 2.5, '#ffffff', anchor='middle'))
for i, (l1, l2, emb, color, ok) in enumerate(BADGES):
    bx, by = BX + 8 + (i % 4) * 72, BY + 48 + (i // 4) * 118
    fill = color if ok else '#5a5272'
    t.append(f'<g opacity="0" transform="translate(0 6)"><animate attributeName="opacity" values="0;1" dur=".3s" begin="{.3 + i * .12:.2f}s" fill="freeze"/>'
             f'<animateTransform attributeName="transform" type="translate" values="0 6;0 0" dur=".3s" begin="{.3 + i * .12:.2f}s" fill="freeze"/>'
             f'<path d="{stepped(bx, by, 56, 56, 10)}" fill="{EDGE}"/><path d="{stepped(bx + 4, by + 4, 48, 48, 8)}" fill="{fill}"/>'
             + (f'<path d="{stepped(bx + 8, by + 8, 16, 6, 2)}" fill="#fff" opacity=".45"/>' if ok else '')
             + ptext(emb if ok else '?', bx + 28, by + 18, 3 if len(emb) < 3 or not ok else 2.4, '#ffffff' if ok else '#8c84a6', anchor='middle', shadow=EDGE if ok else None)
             + ptext(l1, bx + 28, by + 70, 1.5, '#ffffff' if ok else '#8c84a6', anchor='middle')
             + ptext(l2, bx + 28, by + 86, 1.5, '#ffffff' if ok else '#8c84a6', anchor='middle') + '</g>')
evo_label = f'TIẾN HOÁ Ở {NEXT_EVO} ĐÓNG GÓP' if NEXT_EVO else 'ĐÃ TIẾN HOÁ HOÀN TOÀN'
evo_frac = 1.0 if not NEXT_EVO else (TOTAL - EVOS[STAGE - 1]) / (NEXT_EVO - EVOS[STAGE - 1])
t.append(ptext(f'{PNAME} · {evo_label}', FX, 352, 1.6, SOFT) + ptext(f'{TOTAL}/{NEXT_EVO}' if NEXT_EVO else 'MAX', 826, 352, 1.6, SOFT, anchor='end')
         + bar(FX, 370, 492, evo_frac, color=NEON, h=14))
t.append('</svg>')
write('trainer.svg', t)

# =========================================================================== field notebook (AI partners)
DEX = [('CLAUDE', '#d97757', 'CỘNG SỰ', 'VIẾT CODE CẢ NGÀY', 'BẠN ĐỒNG HÀNH SỐ 1. KIÊN NHẪN, ÍT KHI BỎ CUỘC.'),
       ('CHATGPT', '#10a37f', 'TRI THỨC', 'GIẢI THÍCH MỌI THỨ', 'HỎI GÌ CŨNG CÓ Ý TƯỞNG ĐỂ BẮT ĐẦU.'),
       ('CODEX', '#7d8590', 'THỢ CODE', 'VIẾT HÀM SIÊU TỐC', 'GÕ PHÍM NHANH HƠN MÈO CHẠY.'),
       ('ANTIGRAVITY', '#4285f4', 'BAY LƯỢN', 'NHẤC CẢ DỰ ÁN LÊN', 'LÀM CODE NHẸ NHƯ KHÔNG.')]
dx = [svg_open(1200, 372, 'Sổ tay thú triệu hồi — Claude, ChatGPT, Codex, Antigravity',
               'Field notebook: four AI partners as original pixel creatures. Claude: partner, writes code all day. ChatGPT: knowledge. '
               'Codex: fast functions. Antigravity: lifts whole projects.')]
for i, (name, color, kind, move, note) in enumerate(DEX):
    x, y, pw_, ph_ = 22 + i * 292, 16, 274, 340
    g = [f'<g opacity="0" transform="translate(0 10)"><animate attributeName="opacity" values="0;1" dur=".35s" begin="{.2 + i * .18:.2f}s" fill="freeze"/>'
         f'<animateTransform attributeName="transform" type="translate" values="0 10;0 0" dur=".35s" begin="{.2 + i * .18:.2f}s" fill="freeze"/>',
         pbox(x, y, pw_, ph_, fill='#fffdf5', inner=None)]
    g += [f'<rect x="{x + 10}" y="{yy}" width="{pw_ - 20}" height="2" fill="#d6e6ff"/>' for yy in range(y + 150, y + ph_ - 12, 24)]
    g.append(f'<rect x="{x + 34}" y="{y + 6}" width="2" height="{ph_ - 12}" fill="#ffc9c9"/>')
    g += [f'<rect x="{hx}" y="{y - 6}" width="8" height="16" fill="{EDGE}"/>' for hx in range(x + 24, x + pw_ - 16, 26)]  # spiral
    sprite, species = beast(name, color, 4, x + 42, y + 34)
    g.append(f'<ellipse cx="{x + 86}" cy="{y + 124}" rx="44" ry="8" fill="{GRASS}" opacity=".55"/>{sprite}')
    g.append(ptext(f'NO.{i + 1:03d}', x + 144, y + 30, 2, SOFT))
    g.append(ptext(f'LOÀI {species}', x + 144, y + 54, 1.6, SOFT))
    chip, _ = type_chip(x + 144, y + 76, kind, color, 1.6)
    g.append(chip)
    g.append(ptext(name, x + 44, y + 158, 3 if len(name) <= 9 else 2.4, TEXT))
    g.append(ptext('CHIÊU:', x + 44, y + 196, 1.6, RED) + ptext(move, x + 44, y + 214, 1.6, TEXT))
    for j, line in enumerate(wrap(note, 24)[:3]):
        g.append(ptext(line, x + 44, y + 244 + j * 24, 1.6, SOFT))
    g.append(f'<g transform="rotate(-8 {x + 210} {y + 304})">{capsule(1.6, x + 136, y + 294)}'
             f'{ptext("ĐÃ LƯU ✓", x + 176, y + 298, 1.6, "#2f9e44")}</g>')
    g.append('</g>')
    dx.append(''.join(g))
dx.append('</svg>')
write('dex.svg', dx)

# =========================================================================== stats
year_active = sum(1 for x in D.year_days if x['contributionCount'] > 0)
STATS = [('SỨC MẠNH', f'{D.commits} COMMIT', exp_cdf(D.commits / 250)),
         ('PHỐI HỢP', f'{D.prs + D.reviews} PR', exp_cdf((D.prs + D.reviews) / 50)),
         ('TRINH SÁT', f'{D.issues} ISSUE', exp_cdf(D.issues / 25)),
         ('UY TÍN', f'{D.stars + D.followers} ★+FOLLOW', exp_cdf((D.stars + D.followers) / 30)),
         ('BỀN BỈ', f'{year_active}/365 NGÀY', year_active / 365),
         ('TỐC ĐỘ', f'KỶ LỤC {D.longest} NGÀY', exp_cdf(D.longest / 14))]
st = [svg_open(1200, 372, f'Chỉ số nhân vật — LV{LEVEL}',
               'Stats from real GitHub data: ' + ', '.join(f'{a} {b}' for a, b, _ in STATS) + f'. Current streak {D.streak} days.'),
      f'<defs>{SKY_DEF}</defs>']
# partner terminal
st.append(pbox(20, 14, 400, 340, fill=NIGHT, edge='#0b0a14', inner='#2b8a3e'))
st.append(f'<rect x="32" y="26" width="376" height="200" fill="url(#cyber)"/>')
for k in range(1, 6):
    st.append(f'<path d="M32 {180 + k * k * 1.8:.0f}H408" stroke="#7950f2" stroke-width="2" opacity=".5"/>')
for k in range(-6, 7):
    st.append(f'<path d="M{220 + k * 20} 180L{220 + k * 60} 226" stroke="#7950f2" stroke-width="2" opacity=".4"/>')
st.append('<path d="M32 180H408" stroke="#d0bfff" stroke-width="2"/>')
spw, sph = partner_size(STAGE, 6 if STAGE < 3 else 5)
st.append('<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="1.6s" repeatCount="indefinite"/>'
          + partner(STAGE, 6 if STAGE < 3 else 5, 220 - spw / 2, 196 - sph) + '</g>')
st.append(ptext(PNAME, 44, 242, 3, NEON) + ptext(f'LV{LEVEL}', 396, 246, 2.5, '#ffffff', anchor='end'))
st.append(ptext(f'GIAI ĐOẠN {STAGE}/3 · ' + ' → '.join(PARTNER_NAMES), 44, 274, 1.5, '#b2f2bb'))
st.append(ptext('TIẾN HOÁ', 44, 300, 2, '#ffffff') + bar(150, 298, 254, evo_frac, color=NEON, h=14, back='#2b2540'))
st.append(ptext(f'{TOTAL}/{NEXT_EVO}' if NEXT_EVO else 'MAX', 404, 326, 1.6, '#b2f2bb', anchor='end'))
# stat sheet
st.append(pbox(440, 14, 740, 340))
for i, (label, value, frac) in enumerate(STATS):
    y = 44 + i * 44
    color = NEON if frac > .66 else GOLD if frac > .33 else ORANGE
    st.append(ptext(label, 470, y, 2.5, TEXT) + ptext(value, 836, y + 3, 1.8, SOFT, anchor='end'))
    bx0, bw0 = 852, 300
    st.append(f'<rect x="{bx0}" y="{y - 2}" width="{bw0}" height="22" fill="{EDGE}"/><rect x="{bx0 + 3}" y="{y + 1}" width="{bw0 - 6}" height="16" fill="#e9e5f5"/>')
    fw = (bw0 - 6) * max(.03, min(1, frac))
    st.append(f'<rect x="{bx0 + 3}" y="{y + 1}" height="16" width="0" fill="{color}"><animate attributeName="width" values="0;{fw:.0f}" dur="1s" begin="{.3 + i * .12:.2f}s" fill="freeze"/></rect>'
              f'<rect x="{bx0 + 3}" y="{y + 1}" height="5" width="0" fill="#fff" opacity=".4"><animate attributeName="width" values="0;{fw:.0f}" dur="1s" begin="{.3 + i * .12:.2f}s" fill="freeze"/></rect>')
    st.append(''.join(f'<rect x="{bx0 + 3 + s * (bw0 - 6) / 10:.0f}" y="{y + 1}" width="2" height="16" fill="{EDGE}" opacity=".25"/>' for s in range(1, 10)))
chips = [f'CHUỖI HIỆN TẠI: {D.streak} NGÀY', f'30 NGÀY QUA: {D.active30}/30', f'TỔNG: {TOTAL} ĐÓNG GÓP']
cx0 = 470
for c in chips:
    chip, w_ = type_chip(cx0, 310, c, '#f3f0ff', 1.6)
    st.append(chip)
    cx0 += w_ + 14
st.append('</svg>')
write('stats.svg', st)

# =========================================================================== party (repos as beasts)
seen, team = set(), []
for r in D.pinned + D.repos:
    if r['name'] in seen or r['name'].lower() == D.login.lower() or r.get('isPrivate'):
        continue
    seen.add(r['name'])
    team.append(r)
team = team[:6]
SW, SH, GAP = 376, 222, 12
pt = [svg_open(1200, 2 * SH + 3 * GAP + 6, 'Đội hình repo — ' + ', '.join(r['name'] for r in team),
               'Six repositories shown as original pixel creatures. Level from commit count, HP from how recently it was updated.')]
used_species = set()
for i in range(6):
    x, y = 18 + (i % 3) * (SW + GAP), 14 + (i // 3) * (SH + GAP)
    g = [f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".3s" begin="{.2 + i * .12:.2f}s" fill="freeze"/>', pbox(x, y, SW, SH)]
    if i >= len(team):
        g.append(capsule(4, x + SW / 2 - 44, y + 70, extra=' opacity=".45"') + ptext('Ô TRỐNG', x + SW / 2, y + 140, 2.5, SOFT, anchor='middle') + '</g>')
        pt.append(''.join(g))
        continue
    r = team[i]
    lang = r['primaryLanguage'] or {'name': 'CODE', 'color': '#8c84a6'}
    color = lang['color'] or '#8c84a6'
    if sum(int(color.lstrip('#')[j:j + 2], 16) for j in (0, 2, 4)) < 240:
        color = mix(color, '#ffffff', .3)
    seed = r['name']
    sprite, species = beast(seed, color, 5, x + 24, y + 30)
    while species in used_species:  # keep species names unique within the team
        seed += '+'
        sprite, species = beast(seed, color, 5, x + 24, y + 30)
    used_species.add(species)
    g.append(f'<ellipse cx="{x + 79}" cy="{y + 136}" rx="60" ry="12" fill="{GRASS_D}"/><ellipse cx="{x + 79}" cy="{y + 133}" rx="58" ry="10" fill="{GRASS}"/>')
    g.append('<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0" '
             f'dur="{1.2 + i * .13:.2f}s" repeatCount="indefinite"/>{sprite}</g>')
    name = r['name'].upper()
    name = name if len(name) <= 13 else name[:12] + '…'
    g.append(ptext(name, x + 150, y + 26, 2.5, TEXT))
    g.append(ptext(f'LOÀI {species}', x + 150, y + 52, 1.5, SOFT))
    chip, _ = type_chip(x + 150, y + 68, lang['name'], color, 1.5)
    g.append(chip)
    commits = max(1, r.get('commits', 1))
    lv = max(1, min(99, round(math.sqrt(commits) * 5)))
    nxt = ((lv + 1) / 5) ** 2
    exp_frac = min(1, max(0, (commits - (lv / 5) ** 2) / max(1e-6, nxt - (lv / 5) ** 2)))
    days_idle = (D.now - dt.datetime.fromisoformat(r['pushedAt'].replace('Z', '+00:00'))).days
    hp = max(.06, 1 - days_idle / 180)
    g.append(ptext(f'LV{lv}', x + 150, y + 104, 2.5, TEXT) + ptext(f'★{r["stargazerCount"]}', x + SW - 18, y + 106, 2, '#e8a400', anchor='end'))
    g.append(bar(x + 150, y + 128, SW - 168, hp, label='HP', size=1.5, h=11))
    g.append(bar(x + 150, y + 146, SW - 168, exp_frac, color=BLUE, label='EXP', size=1.5, h=11))
    g.append(ptext(f'{commits} COMMIT · {ago_vi(r["pushedAt"])}', x + 150, y + 166, 1.4, SOFT))
    desc = (r['description'] or f'MỘT DỰ ÁN {lang["name"]}. CHI TIẾT TRONG README.').upper()
    for j, line in enumerate(wrap(desc, 38)[:2]):
        if j == 1 and len(wrap(desc, 38)) > 2:
            line = line[:35] + '…'
        g.append(ptext(line, x + 18, y + 186 + j * 18, 1.5, TEXT))
    if i == 0:
        chip, w_ = type_chip(x + SW - 104, y - 6, 'DẪN ĐẦU', GOLD, 1.5)
        g.append(chip)
    g.append('</g>')
    pt.append(''.join(g))
pt.append('</svg>')
write('party.svg', pt)

# =========================================================================== route map (last year, one tile per day)
TILE = 19
weeks = D.weeks
GW = len(weeks) * TILE
GX, GY = (1200 - GW) // 2, 58
RH = 312
rt = [svg_open(1200, RH, f'Bản đồ hành trình — {D.total_year} đóng góp trong năm qua',
               'Last year of contributions as an overworld map: more contributions grow taller grass, flowers and trees. Catouis walks to today.'),
      pbox(20, 10, 1160, RH - 26, fill='#dff3d2')]
LEVELS = {'NONE': 0, 'FIRST_QUARTILE': 1, 'SECOND_QUARTILE': 2, 'THIRD_QUARTILE': 3, 'FOURTH_QUARTILE': 4}
TILE_FILL = ['#cdebb9', '#a6dd8f', GRASS, GRASS_D, GRASS_DD]


def tile(x, y, lvl, k):
    out = f'<rect x="{x}" y="{y}" width="{TILE - 1}" height="{TILE - 1}" fill="{TILE_FILL[lvl]}"/>'
    if lvl == 0:
        out += f'<rect x="{x + 8}" y="{y + 8}" width="2" height="2" fill="#b3dc9c"/>'
    elif lvl == 1:
        out += f'<rect x="{x + 5}" y="{y + 9}" width="2" height="5" fill="{GRASS_D}"/><rect x="{x + 10}" y="{y + 7}" width="2" height="7" fill="{GRASS_D}"/>'
    elif lvl == 2:
        out += ''.join(f'<rect x="{x + gx}" y="{y + 5}" width="2" height="9" fill="{GRASS_DD}"/>' for gx in (3, 8, 13))
    elif lvl == 3:
        fl = PINK if k % 2 else GOLD
        out += f'<rect x="{x + 4}" y="{y + 4}" width="4" height="4" fill="{fl}"/><rect x="{x + 11}" y="{y + 10}" width="4" height="4" fill="#ffffff"/>'
    else:
        out += (f'<rect x="{x + 2}" y="{y + 1}" width="14" height="11" fill="#1f5e2a"/><rect x="{x + 4}" y="{y + 3}" width="5" height="3" fill="{GRASS}"/>'
                f'<rect x="{x + 7}" y="{y + 12}" width="4" height="5" fill="#7a4e2d"/>')
    return out


month_names = {}
best_i, best_sum = 0, -1
today_col = len(weeks) - 1
for wi, week in enumerate(weeks):
    wsum = sum(dd['contributionCount'] for dd in week['contributionDays'])
    if wsum > best_sum:
        best_i, best_sum = wi, wsum
    for dd in week['contributionDays']:
        day = dt.date.fromisoformat(dd['date'])
        wd = (day.weekday() + 1) % 7  # Sunday first, like the GitHub calendar
        rt.append(tile(GX + wi * TILE, GY + wd * TILE, LEVELS.get(dd['contributionLevel'], 0), wi + wd))
        if day.day == 1 or (wi == 0 and wd == 0):
            month_names.setdefault(wi, f'T{day.month}')
prev = -9
for wi, label in sorted(month_names.items()):
    if wi - prev < 3:
        continue
    prev = wi
    rt.append(ptext(label, GX + wi * TILE + 2, 34, 1.6, SOFT))
# road under the map, the trainer walks to today
RY = GY + 7 * TILE + 10
rt.append(f'<rect x="{GX}" y="{RY}" width="{GW}" height="22" fill="{DIRT}"/><rect x="{GX}" y="{RY}" width="{GW}" height="3" fill="{DIRT_D}"/>'
          f'<rect x="{GX}" y="{RY + 19}" width="{GW}" height="3" fill="{DIRT_D}"/>')
bx = GX + best_i * TILE + TILE // 2
rt.append(f'<rect x="{bx - 1}" y="{RY - 28}" width="3" height="40" fill="#7a4e2d"/><path d="M{bx + 2} {RY - 28}h20l-6 6 6 6h-20z" fill="{RED}"/>'
          + ptext(f'ĐỈNH: {best_sum}', bx, RY + 30, 1.5, RED, anchor='middle'))
tx_end = GX + today_col * TILE + TILE // 2
walk_dur = 6.0
rt.append(f'<g><animateTransform attributeName="transform" type="translate" values="{GX - 30} 0;{tx_end - 16} 0" dur="{walk_dur}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".3 .1 .4 1"/>'
          f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0" dur=".3s" repeatCount="3" begin="0s"/>'
          f'{trainer(2, 0, RY - 22)}</g></g>')
rt.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".3s" begin="{walk_dur}s" fill="freeze"/>'
          + pbox(tx_end - 150, RY - 3, 118, 28, inner=None, u=3) + ptext('BẠN Ở ĐÂY ▶', tx_end - 91, RY + 7, 1.5, TEXT, anchor='middle') + '</g>')
# legend + totals
LY = RH - 58
rt.append(ptext('ÍT', GX, LY + 4, 1.6, SOFT))
for lv in range(5):
    rt.append(tile(GX + 30 + lv * (TILE + 4), LY, lv, lv))
rt.append(ptext('NHIỀU', GX + 30 + 5 * (TILE + 4) + 4, LY + 4, 1.6, SOFT))
rt.append(ptext(f'{D.total_year} ĐÓNG GÓP TRONG NĂM QUA · {year_active} NGÀY CÓ CODE', GX + GW, LY + 4, 1.8, TEXT, anchor='end'))
rt.append('</svg>')
write('route.svg', rt)

# =========================================================================== divider
dv = [svg_open(1200, 44, '', 'Divider: a strip of pixel grass with a cat bell')]
dv.append(f'<rect x="0" y="28" width="1200" height="4" fill="{GRASS_D}" opacity=".7"/>')
for gx in range(10, 1190, 64):
    if abs(gx - 590) > 60:
        dv.append(grass_tuft(gx, 14, 2, GRASS, GRASS_D))
for fx in range(42, 1190, 128):
    if abs(fx - 600) > 70:
        dv.append(f'<rect x="{fx}" y="18" width="4" height="4" fill="{PINK if fx % 3 else GOLD}"/>')
dv.append(bell(LEVEL, 2, 600 - BELL_W, 4) + '</svg>')
write('divider.svg', dv)

# =========================================================================== footer (save screen)
FW_, FH_ = 1200, 236
fo = [svg_open(FW_, FH_, 'Đã lưu tiến trình — hẹn gặp lại!', f'Save screen: progress saved. LV{LEVEL}, {TOTAL} EXP, played {PLAYED} days. Thanks for visiting.'),
      f'<defs>{SKY_DEF}</defs>', pbox(20, 12, 1160, 206, fill='url(#sky)')]
fo.append(f'<rect x="28" y="150" width="1144" height="60" fill="{GRASS}"/><rect x="28" y="170" width="1144" height="20" fill="{DIRT}"/>')
fo.append(cloud(640, 40, 4) + cloud(980, 70, 3))
fo.append(pbox(60, 40, 560, 140))
fo.append(f'<g>{ptext("ĐANG LƯU TIẾN TRÌNH…", 90, 64, 3, TEXT)}<animate attributeName="opacity" values="1;0" dur=".01s" begin="2.8s" fill="freeze"/></g>')
fo.append(f'<g opacity="0">{ptext("ĐÃ LƯU! HẸN GẶP LẠI ♥", 90, 64, 3, "#2f9e44")}<animate attributeName="opacity" values="0;1" dur=".01s" begin="2.8s" fill="freeze"/></g>')
fo.append(f'<rect x="90" y="100" width="500" height="20" fill="{EDGE}"/><rect x="93" y="103" width="494" height="14" fill="#e9e5f5"/>'
          f'<rect x="93" y="103" width="0" height="14" fill="{BLUE}"><animate attributeName="width" values="0;180;300;494" keyTimes="0;.3;.6;1" dur="2.6s" begin=".2s" fill="freeze"/></rect>')
fo.append(ptext(f'LV{LEVEL} · {TOTAL} EXP · ĐÃ CHƠI {PLAYED} NGÀY', 90, 140, 2, SOFT))
fo.append(ptext('ĐỪNG TẮT MÁY KHI ĐANG LƯU', 90, 162, 1.5, '#9a93b5'))
fo.append(f'<g>{trainer(5, 820, 190 - 90, bell_color=BELL_COLOR)}</g>')
fpw, fph = partner_size(STAGE, 4)
fo.append('<g><animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -12;0 0" keyTimes="0;.6;.8;1" dur="1.2s" repeatCount="indefinite"/>'
          + partner(STAGE, 4, 920, 192 - fph) + '</g>')
fo.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".2s" begin="3s" fill="freeze"/>{pbox(780, 40, 150, 44, inner=None)}'
          f'{ptext("BYE BYE!", 855, 56, 2, TEXT, anchor="middle")}</g>')
fo.append('</svg>')
write('footer.svg', fo)

print(f'LV{LEVEL} stage {STAGE} ({PNAME}), total {TOTAL}, badges {earned}/8, team {[r["name"] for r in team]}')
