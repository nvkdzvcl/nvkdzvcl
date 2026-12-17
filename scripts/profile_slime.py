"""Render the SLIME.EXE profile into assets/slime/: an original "reborn as a slime in the world of code" theme, Vietnamese text.

banner.svg    reincarnation story banner (see slime_banner.py)
typing.svg    system line that types three messages
headers/*.svg section headers
status.svg    status window: form, level, HP (streak), MP (active days), skills from real languages, resistances, titles
log.svg       system log: recent public GitHub activity written as fantasy log lines
domain.svg    six repos as buildings (tent -> cottage -> mage tower -> castle by commits; moss when stale, smoke when fresh)
allies.svg    the four AI partners as original fantasy creatures
forest.svg    last year of contributions as a magic forest; the slime hops to today
divider.svg, footer.svg
"""
import datetime as dt
import html
import math
import os
from pathlib import Path

import slime_banner
from ninja_kit import exp_cdf  # noqa: F401
from profile_data import load
from slime_kit import (ALLY_CANVAS, BUILD_KINDS, CYAN, EDGE, EDGE_D, GLASS_B, GLASS_DEFS, GLASS_T, GOLD, HEADER_INK, INK, LAV, LAV_L, MEADOW,
                       MEADOW_D, MEADOW_L, MUTED, OUTL, PINK, SLIME_PAL, STAGE_NAMES, TEAL, TEAL_D, TEAL_L, Canvas, _n, build_kind,
                       building_canvas, building_svg, chip, crystal, forest_tile, gbar, graphql, magic_circle, mix, ptext, rune_path,
                       runes, sky_grad, slime_canvas, slime_svg, star4, stepped, svg_open, text_width, win, wrap)
from beast_kit import _glyph

OUT = Path(os.environ.get('SLIME_OUT', 'assets/slime'))
(OUT / 'headers').mkdir(parents=True, exist_ok=True)
D = load()
TOTAL = D.total_all
LEVEL = max(1, min(99, math.isqrt(TOTAL)))
LVL_FRAC = 1.0 if LEVEL == 99 else (TOTAL - LEVEL ** 2) / ((LEVEL + 1) ** 2 - LEVEL ** 2)
EVOS = [0, 500, 1500]
STAGE = 1 + sum(TOTAL >= t for t in EVOS[1:])
SNAME = STAGE_NAMES[STAGE - 1]
NEXT_EVO = EVOS[STAGE] if STAGE < 3 else None
EVO_FRAC = 1.0 if not NEXT_EVO else (TOTAL - EVOS[STAGE - 1]) / (NEXT_EVO - EVOS[STAGE - 1])
PLAYED = (D.now - D.created).days
esc = html.escape

EXTRA_Q = '''query($login: String!, $from: DateTime!, $to: DateTime!) { user(login: $login) {
  repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
    nodes { name languages(first: 8, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } } }
  contributionsCollection(from: $from, to: $to) {
    commitContributionsByRepository(maxRepositories: 25) {
      repository { name isPrivate } contributions(first: 40, orderBy: {field: OCCURRED_AT, direction: DESC}) { nodes { occurredAt commitCount } } }
    pullRequestContributions(first: 20, orderBy: {direction: DESC}) { nodes { occurredAt pullRequest { merged repository { name isPrivate } } } }
    issueContributions(first: 20, orderBy: {direction: DESC}) { nodes { occurredAt issue { repository { name isPrivate } } } }
    repositoryContributions(first: 10, orderBy: {direction: DESC}) { nodes { occurredAt repository { name isPrivate } } }
  } } }'''
X = graphql(EXTRA_Q, {'login': D.login, 'from': (D.now - dt.timedelta(days=45)).isoformat(), 'to': D.now.isoformat()})['user']


def write(name, parts):
    path = OUT / name
    path.write_text(''.join(parts) + '\n', encoding='utf-8')
    print('wrote', path, f'{path.stat().st_size // 1024} KB')


def kf(pts, dur):
    if pts[0][0] > 0:
        pts = [(0, pts[0][1])] + pts
    if pts[-1][0] < dur:
        pts = pts + [(dur, pts[-1][1])]
    return ';'.join(str(v) for _, v in pts), ';'.join(f'{max(0, t) / dur:.4f}' for t, _ in pts)


def days_since(stamp):
    return (D.now - dt.datetime.fromisoformat(stamp.replace('Z', '+00:00'))).days


def ago_vi(stamp):
    days = days_since(stamp)
    return 'HÔM NAY' if days == 0 else f'{days} NGÀY TRƯỚC' if days < 30 else f'{days // 30} THÁNG TRƯỚC' if days < 365 else f'{days // 365} NĂM TRƯỚC'


def fade_in(i, step=.12, start=.2, dy=8):
    b = f'{start + i * step:.2f}s'
    return (f'<g opacity="0" transform="translate(0 {dy})"><animate attributeName="opacity" values="0;1" dur=".35s" begin="{b}" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 {dy};0 0" dur=".35s" begin="{b}" fill="freeze"/>')


DEFS = f'<defs>{GLASS_DEFS}{sky_grad("dusk", (("#241a52", 0), ("#4f3ca6", .35), ("#a86bc0", .62), ("#f2a0b8", .8), ("#ffd1a8", 1)))}</defs>'

# =========================================================================== banner
write('banner.svg', [slime_banner.render({'total': TOTAL, 'level': LEVEL, 'stage': STAGE})])

# =========================================================================== typing strip
LINES = ['ĐANG VIBE CODING CÙNG AI…', 'HẤP THỤ BUG, TIẾN HOÁ MỖI NGÀY.', 'SHIP ĐỂ HỌC, TỪNG BƯỚC MỘT.']
PER, TW, TH, TS = 4.2, 1200, 76, 3
dur = PER * len(LINES)
PREFIX = '[HỆ THỐNG] '
p = [svg_open(TW, TH, 'Đang vibe coding cùng AI', 'A system window types: ' + ' / '.join(LINES)), f'<defs>{GLASS_DEFS}</defs>',
     win(6, 8, TW - 14, TH - 18, glow=False, u=3)]
for i, line in enumerate(LINES):
    t0 = i * PER
    pw = text_width(PREFIX, TS)
    w_line = pw + text_width(line, TS)
    x = (TW - w_line) / 2
    y = (TH - 7 * TS) / 2 - 1
    widths, acc = [], 0
    for ch in line.upper():
        acc += (_glyph(ch)[1] + 1) * TS
        widths.append(acc)
    pts = [(t0 - .001, 0), (t0, 0)] + [(t0 + (j + 1) * .055, w_) for j, w_ in enumerate(widths)] + [(t0 + PER - .35, widths[-1]), (t0 + PER - .349, 0)]
    pts = [(max(0, t), v) for t, v in pts]
    v, k = kf(pts, dur)
    vis = kf([(max(0, t0 - .001), 0), (t0, 1), (t0 + PER - .35, 1), (t0 + PER - .349, 0)], dur)
    p.append(f'<g opacity="0">{ptext(PREFIX, x, y, TS, TEAL)}<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" '
             f'values="{vis[0]}" keyTimes="{vis[1]}" calcMode="discrete"/></g>')
    p.append(f'<clipPath id="ty{i}"><rect x="{_n(x + pw - 2)}" y="0" height="{TH}" width="0"><animate attributeName="width" dur="{dur}s" repeatCount="indefinite" '
             f'values="{v}" keyTimes="{k}" calcMode="discrete"/></rect></clipPath><g clip-path="url(#ty{i})">{ptext(line, x + pw, y, TS, INK)}</g>')
p.append(f'<g>{ptext("▼", TW - 50, TH - 34, 2, TEAL)}<animate attributeName="opacity" values="1;0" dur=".6s" repeatCount="indefinite" calcMode="discrete"/></g></svg>')
write('typing.svg', p)

# =========================================================================== section headers
SCROLL = ['.kkkkkkkk.', 'kppppppppk', '.kwwwwwwk.', '.kwllllwk.', '.kwwwwwwk.', '.kwllllwk.', '.kwwwwwwk.', '.kwlllwwk.', 'kppppppppk', '.kkkkkkkk.']
TREE = ['...kkkk...', '..kggggk..', '.kgGggggk.', 'kggggyggk.', 'kgyggggggk', '.kgggggyk.', '..kkttkk..', '....tt....', '...kttk...', '..kkkkkk..']
ICON_PAL = {'k': OUTL, 'p': '#c4623f', 'w': '#fff3e0', 'l': '#a9a3d9', 'g': '#2b8a3e', 'G': '#69db7c', 'y': GOLD, 't': '#6b4226'}
lantern_cv, lantern_pal = ALLY_CANVAS['CLAUDE']()
castle_svg, _, _ = building_svg(3, '#9775fa', 1.15, 47, 72)
ICONS = {
    'status': slime_canvas(STAGE).svg(SLIME_PAL, 1.7, 21, 22),
    'log': Canvas.from_rows(SCROLL).svg(ICON_PAL, 4.4, 24, 20),
    'domain': castle_svg,
    'allies': lantern_cv.svg(lantern_pal, 1.8, 26, 20),
    'forest': Canvas.from_rows(TREE).svg(ICON_PAL, 4.4, 24, 20),
}
HEADERS = {
    'status': ('CỬA SỔ TRẠNG THÁI', 'CHỈ SỐ THẬT TỪ GITHUB'),
    'log': ('NHẬT KÝ HỆ THỐNG', 'HOẠT ĐỘNG GẦN ĐÂY'),
    'domain': ('LÃNH ĐỊA CỦA CATOUIS', 'MỖI REPO LÀ MỘT CÔNG TRÌNH'),
    'allies': ('ĐỒNG MINH', '4 BẠN AI ĐỒNG HÀNH'),
    'forest': ('KHU RỪNG PHÉP THUẬT', 'MỖI Ô LÀ MỘT NGÀY CODE'),
}
for key, (title, sub) in HEADERS.items():
    bw = 84 + text_width(title, 4) + 30
    hp = [svg_open(1200, 84, title, f'Section header: {title} — {sub}'), f'<defs>{GLASS_DEFS}</defs>', win(8, 12, bw, 62, glow=False, u=3),
          ICONS[key], ptext(title, 82, 29, 4, INK)]
    sx = bw + 34
    hp.append(ptext(sub, sx, 32, 2, HEADER_INK))
    hp.append(''.join(f'<path d="M{x} 52l4 4-4 4-4-4z" fill="{HEADER_INK}" opacity=".6"/>' for x in range(sx + 4, 1190, 18)))
    hp.append('</svg>')
    write(f'headers/{key}.svg', hp)

# =========================================================================== status window
lang_bytes = {}
for r in X['repositories']['nodes']:
    for e in r['languages']['edges']:
        n = e['node']['name']
        lang_bytes.setdefault(n, [0, e['node']['color'] or '#8c84a6'])[0] += e['size']
LANGS = sorted(lang_bytes.items(), key=lambda kv: -kv[1][0])[:5]
TITLES = [('BẠN ĐỒNG HÀNH CỦA AI', True), ('KẺ HẤP THỤ COMMIT', TOTAL >= 1000), (f'KIÊN TRÌ {D.longest} NGÀY', D.longest >= 7),
          ('NGƯỜI MỞ CỔNG PR', D.prs >= 1), ('CHÚA TỂ 10 LÃNH ĐỊA', D.repo_count >= 10), ('ĐƯỢC SAO CHIẾU MỆNH', D.stars >= 1),
          ('BẬC THẦY CỔNG PR', D.prs >= 50), ('HUYỀN THOẠI 365 NGÀY', D.longest >= 365)]
SW_, SH_ = 1200, 444
st = [svg_open(SW_, SH_, f'Cửa sổ trạng thái — Catouis, {SNAME}, LV{LEVEL}',
               f'Status window: Catouis reborn as a Slime Code, form {SNAME.title()}, level {LEVEL}, {TOTAL} contributions. '
               f'HP is the current streak ({D.streak} days), MP the active days in the last 30 ({D.active30}). Skills: '
               + ', '.join(f'{n}' for n, _ in LANGS) + '. Titles unlock from real GitHub data.'), DEFS, win(20, 16, 1160, 412)]
PX, PY, PW, PH = 46, 42, 296, 256
st.append(f'<clipPath id="pc"><rect x="{PX}" y="{PY}" width="{PW}" height="{PH}"/></clipPath><g clip-path="url(#pc)">'
          f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="url(#dusk)"/>')
for sx_, sy_ in ((70, 60), (120, 92), (210, 56), (300, 80), (250, 120), (90, 140), (320, 150)):
    st.append(f'<rect x="{sx_}" y="{sy_}" width="3" height="3" fill="#fff"><animate attributeName="opacity" values="1;.2;1" dur="{2 + sx_ % 3}s" repeatCount="indefinite"/></rect>')
st.append(f'<rect x="{PX}" y="{PY + PH - 58}" width="{PW}" height="58" fill="{MEADOW}"/><rect x="{PX}" y="{PY + PH - 58}" width="{PW}" height="4" fill="{MEADOW_L}"/>')
st.append(magic_circle(PX + PW / 2, PY + PH - 26, 120, TEAL, dur=16))
st.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="1.8s" repeatCount="indefinite"/>'
          f'{slime_svg(STAGE, 6.6, PX + PW / 2 - 15 * 6.6, PY + PH - 28 - 26 * 6.6)}</g></g>')
st.append(f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="none" stroke="{EDGE}" stroke-width="3"/>')
st.append(ptext(SNAME, PX + PW / 2, PY + PH + 18, 2.4, GOLD, anchor='middle'))
st.append(ptext(f'LV{LEVEL}', PX, PY + PH + 50, 3, INK) + ptext('EXP', PX + 92, PY + PH + 54, 1.6, MUTED)
          + gbar(PX + 130, PY + PH + 50, PW - 130, LVL_FRAC, color=LAV, h=16))
evo_txt = f'TIẾN HOÁ TIẾP: {STAGE_NAMES[STAGE]} · {TOTAL}/{NEXT_EVO}' if NEXT_EVO else 'ĐÃ ĐẠT DẠNG CUỐI · MAX'
st.append(ptext(evo_txt, PX, PY + PH + 84, 1.5, MUTED) + gbar(PX, PY + PH + 102, PW, EVO_FRAC, color=TEAL, h=12))
# middle column
FX, FY = 376, 46
rows = [('TÊN', 'CATOUIS', PINK), ('CHỦNG TỘC', 'SLIME CODE', INK), ('DẠNG', SNAME, INK), ('ĐỘC NHẤT', 'VIBE CODING', GOLD)]
for i, (label, value, col) in enumerate(rows):
    y = FY + i * 32
    st.append(ptext(label, FX, y + 2, 1.8, TEAL) + ptext(value, FX + 150, y, 2.2, col)
              + ''.join(f'<rect x="{x}" y="{y + 22}" width="3" height="2" fill="#3b3570"/>' for x in range(FX, 764, 7)))
hp_frac = D.streak / max(D.longest, 1)
st.append(ptext('HP · CHUỖI', FX, FY + 4 * 32 + 6, 1.8, '#ff8787') + gbar(FX + 150, FY + 4 * 32 + 2, 236, hp_frac, color='#ff6b6b', h=16)
          + ptext(f'{D.streak}/{D.longest} NGÀY', 762, FY + 4 * 32 + 26, 1.4, MUTED, anchor='end'))
st.append(ptext('MP · NĂNG LƯỢNG', FX, FY + 5 * 32 + 14, 1.8, '#74c0fc') + gbar(FX + 150, FY + 5 * 32 + 10, 236, D.active30 / 30, color='#4dabf7', h=16)
          + ptext(f'{D.active30}/30 NGÀY', 762, FY + 5 * 32 + 34, 1.4, MUTED, anchor='end'))
st.append(ptext('KHÁNG TÍNH', FX, 286, 2, TEAL_L))
RES = [(f'KHÁNG BUG LV.{min(10, 1 + D.closed_issues // 2)}', '#ffc9c9'), ('KHÁNG THỨC KHUYA MAX', LAV_L),
       (f'KHÁNG MERGE CONFLICT LV.{min(10, 1 + D.merged // 3)}', TEAL_L), (f'KHÁNG BỎ CUỘC LV.{min(10, 1 + D.longest // 7)}', '#ffec99')]
cx_, cy_ = FX, 310
for label, col in RES:
    c, w_ = chip(cx_, cy_, label, col, 1.5)
    if cx_ + w_ > 768:
        cx_, cy_ = FX, cy_ + 34
        c, w_ = chip(cx_, cy_, label, col, 1.5)
    st.append(c)
    cx_ += w_ + 10
# right column
RX = 800
st.append(ptext('KỸ NĂNG THƯỜNG', RX, 46, 2, TEAL_L))
top_bytes = LANGS[0][1][0] if LANGS else 1
for i, (name, (size, color)) in enumerate(LANGS):
    y = 76 + i * 34
    lv = max(1, min(99, round(math.sqrt(size / 1600))))
    st.append(f'<rect x="{RX}" y="{y + 1}" width="12" height="12" fill="{color}" stroke="{OUTL}" stroke-width="2"/>'
              + ptext(name.upper()[:14], RX + 22, y, 1.8, INK) + ptext(f'LV.{lv}', 1154, y, 1.8, GOLD, anchor='end')
              + gbar(RX + 22, y + 18, 332, size / top_bytes, color=mix(color, '#ffffff', .25), h=8))
st.append(ptext('DANH HIỆU', RX, 248, 2, TEAL_L))
cx_, cy_ = RX, 270
for label, ok in TITLES:
    txt = label if ok else '???'
    c, w_ = chip(cx_, cy_, txt, GOLD if ok else '#3b3570', 1.3, fg=GLASS_B if ok else MUTED)
    if cx_ + w_ > 1158:
        cx_, cy_ = RX, cy_ + 26
        if cy_ > 350:
            break
        c, w_ = chip(cx_, cy_, txt, GOLD if ok else '#3b3570', 1.3, fg=GLASS_B if ok else MUTED)
    st.append(c)
    cx_ += w_ + 8
SUM = [f'TINH THỂ {TOTAL}', f'COMMIT {D.commits}', f'PR {D.prs}', f'REPO {D.repo_count}', f'★ {D.stars}', f'NGÀY Ở THẾ GIỚI NÀY {PLAYED}']
st.append(f'<rect x="{FX}" y="382" width="{1156 - FX}" height="2" fill="{EDGE}" opacity=".3"/>')
cx_ = FX
for label in SUM:
    c, w_ = chip(cx_, 392, label, '#2a2560', 1.4, fg=TEAL_L)
    st.append(c)
    cx_ += w_ + 10
st.append('</svg>')
write('status.svg', st)

# =========================================================================== system log
events = []
cc = X['contributionsCollection']
for item in cc['commitContributionsByRepository']:
    if item['repository']['isPrivate']:
        continue
    for n in item['contributions']['nodes']:
        events.append((n['occurredAt'], 'commit', item['repository']['name'], n['commitCount']))
for n in cc['pullRequestContributions']['nodes']:
    pr = n['pullRequest']
    if not pr['repository']['isPrivate']:
        events.append((n['occurredAt'], 'pr_merged' if pr['merged'] else 'pr', pr['repository']['name'], 5))
for n in cc['issueContributions']['nodes']:
    if not n['issue']['repository']['isPrivate']:
        events.append((n['occurredAt'], 'issue', n['issue']['repository']['name'], 3))
for n in cc['repositoryContributions']['nodes']:
    if not n['repository']['isPrivate']:
        events.append((n['occurredAt'], 'repo', n['repository']['name'], 10))
events.sort(key=lambda e: e[0], reverse=True)


def log_text(kind, repo, n):
    repo = repo.upper()
    return {'commit': f'ĐÃ HẤP THỤ {n} TINH THỂ COMMIT TỪ {repo}.',
            'pr': f'ĐÃ MỞ CỔNG DỊCH CHUYỂN (PR) Ở {repo}.',
            'pr_merged': f'CỔNG DỊCH CHUYỂN Ở {repo} ĐÃ KÍCH HOẠT! (PR MERGED)',
            'issue': f'PHÁT HIỆN QUÁI VẬT MỚI (ISSUE) Ở {repo}.',
            'repo': f'LÃNH ĐỊA MỚI ĐƯỢC KHAI PHÁ: {repo}!'}[kind]


TAG_COL = {'commit': TEAL, 'pr': '#74c0fc', 'pr_merged': '#74c0fc', 'issue': '#ff8787', 'repo': GOLD}
TAG_TXT = {'commit': 'HẤP THỤ', 'pr': 'CỔNG', 'pr_merged': 'CỔNG', 'issue': 'QUÁI VẬT', 'repo': 'LÃNH ĐỊA'}
log_rows = []
if D.streak > 0:
    log_rows.append((D.now.isoformat(), 'streak', f'CHUỖI HIỆN TẠI {D.streak} NGÀY! KHÁNG THỨC KHUYA TĂNG.', GOLD, 'CHUỖI', 0))
else:
    log_rows.append((D.now.isoformat(), 'streak', 'HÔM NAY CHƯA CÓ TINH THỂ… SLIME ĐANG NGỦ TRƯA.', MUTED, 'NGỦ', 0))
for when, kind, repo, n in events[:7]:
    log_rows.append((when, kind, log_text(kind, repo if len(repo) <= 22 else repo[:21] + '…', n), INK, TAG_TXT[kind], n))
LH = 40
LOG_H = 70 + len(log_rows) * LH + 34
lg = [svg_open(1200, LOG_H, 'Nhật ký hệ thống — hoạt động GitHub gần đây',
               'System log of recent public GitHub activity: ' + esc('; '.join(r[2] for r in log_rows)) + '.'), DEFS,
      win(20, 14, 1160, LOG_H - 28, title='◆ NHẬT KÝ · 45 NGÀY QUA')]
for i, (when, kind, text, col, tag, n) in enumerate(log_rows):
    y = 48 + i * LH
    day = dt.datetime.fromisoformat(when.replace('Z', '+00:00'))
    g = [fade_in(i, .28, .3, 0)]
    if i % 2 == 0:
        g.append(f'<rect x="38" y="{y - 8}" width="1124" height="{LH - 4}" fill="#ffffff" opacity=".03"/>')
    g.append(ptext(f'{day.day:02d}/{day.month:02d}', 52, y + 4, 1.8, MUTED))
    c, w_ = chip(130, y - 1, tag, TAG_COL.get(kind, GOLD) if kind != 'streak' else (GOLD if D.streak else '#3b3570'), 1.4,
                 fg=GLASS_B if (kind != 'streak' or D.streak) else MUTED)
    g.append(c)
    g.append(ptext(text, 262, y + 3, 1.9, col if kind != 'streak' else (GOLD if D.streak else MUTED)))
    if n:
        g.append(ptext(f'+{n} EXP', 1146, y + 3, 1.9, GOLD, anchor='end'))
    g.append('</g>')
    lg.append(''.join(g))
lg.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".2s" begin="{.3 + len(log_rows) * .28:.2f}s" fill="freeze"/>'
          f'{ptext("[HỆ THỐNG] ĐANG CHỜ TINH THỂ TIẾP THEO", 52, LOG_H - 44, 1.6, TEAL_D)}'
          f'<rect x="{52 + text_width("[HỆ THỐNG] ĐANG CHỜ TINH THỂ TIẾP THEO", 1.6) + 8}" y="{LOG_H - 46}" width="10" height="14" fill="{TEAL}">'
          '<animate attributeName="opacity" values="1;0" dur=".8s" repeatCount="indefinite" calcMode="discrete"/></rect></g>')
lg.append('</svg>')
write('log.svg', lg)

# =========================================================================== domain (repos as buildings)
seen, team = set(), []
for r in D.pinned + D.repos:
    if r['name'] in seen or r['name'].lower() == D.login.lower() or r.get('isPrivate'):
        continue
    seen.add(r['name'])
    team.append(r)
team = team[:6]
order = sorted(team, key=lambda r: -max(1, r.get('commits', 1)))
slots = [2, 3, 1, 4, 0, 5][:len(order)]
placed = sorted(zip(slots, order))
DW, DH = 1200, 452
GY = 262
dm = [svg_open(DW, DH, 'Lãnh địa của Catouis — ' + esc(', '.join(r['name'] for r in team)),
               'Six repositories as buildings in a fantasy village: a tent, cottage, mage tower or castle by commit count; moss grows on '
               'repos that have not been updated for a while and smoke rises from ones updated this week.'), DEFS, win(20, 12, 1160, 428)]
dm.append(f'<clipPath id="dc"><rect x="34" y="26" width="1132" height="400"/></clipPath><g clip-path="url(#dc)">'
          f'<rect x="34" y="26" width="1132" height="400" fill="url(#dusk)"/>')
for i in range(30):
    dm.append(f'<rect x="{40 + (i * 157) % 1120}" y="{34 + (i * 53) % 120}" width="3" height="3" fill="#fff" opacity=".8">'
              f'<animate attributeName="opacity" values=".9;.2;.9" dur="{2 + i % 3}s" repeatCount="indefinite"/></rect>')
hills = 'M34 210' + ''.join(f'H{x}V{y}' for x, y in ((120, 196), (230, 204), (330, 188), (450, 200), (560, 186), (690, 198), (800, 184),
                                                     (920, 196), (1040, 188), (1166, 198))) + 'V280H34Z'
dm.append(f'<path d="{hills}" fill="#4b3a8f"/>')
dm.append(f'<rect x="34" y="{GY - 8}" width="1132" height="180" fill="{MEADOW}"/><rect x="34" y="{GY - 8}" width="1132" height="4" fill="{MEADOW_L}"/>')
dm.append(f'<rect x="34" y="{GY + 6}" width="1132" height="12" fill="#e9d8b4"/><rect x="34" y="{GY + 6}" width="1132" height="3" fill="#cdb88f"/>')
SLOT_W = 1132 / 6
for slot, r in placed:
    cx = 34 + SLOT_W * (slot + .5)
    commits = max(1, r.get('commits', 1))
    kind = build_kind(commits)
    lang = r['primaryLanguage'] or {'name': 'CODE', 'color': '#8c84a6'}
    color = lang['color'] or '#8c84a6'
    roof = mix(color, '#ffffff', .15) if sum(int(color.lstrip('#')[j:j + 2], 16) for j in (0, 2, 4)) > 200 else mix(color, '#ffffff', .4)
    idle = days_since(r['pushedAt'])
    moss = 0 if idle < 60 else min(.22, idle / 900)
    svg_b, bw_, bh_ = building_svg(kind, roof, 4, cx, GY + 6, moss=moss, seed=r['name'])
    g = [fade_in(slot, .15, .2, 10), f'<ellipse cx="{_n(cx)}" cy="{GY + 6}" rx="{_n(bw_ / 2 + 10)}" ry="8" fill="{OUTL}" opacity=".25"/>', svg_b]
    if idle <= 7:   # chimney smoke / glowing sparks for fresh repos
        top = GY + 6 - bh_
        for k_ in range(3):
            g.append(f'<rect x="{_n(cx + (bw_ * .2 if kind == 1 else 0) - 5)}" y="{_n(top + 8)}" width="10" height="10" fill="#fff" opacity="0">'
                     f'<animate attributeName="opacity" values="0;.7;0" dur="2.4s" begin="{k_ * .8:.1f}s" repeatCount="indefinite"/>'
                     f'<animateTransform attributeName="transform" type="translate" values="0 0;{6 + k_ * 3} -40" dur="2.4s" begin="{k_ * .8:.1f}s" repeatCount="indefinite"/></rect>')
    if r is order[0]:
        c, w_ = chip(cx - 44, GY + 6 - bh_ - 34, 'THỦ PHỦ', GOLD, 1.5)
        g.append(c)
    # name plate
    px0, py0, pw0 = cx - 84, GY + 28, 168
    g.append(win(px0, py0, pw0, 124, glow=False, u=3))
    nm = r['name'].upper()
    lines_ = wrap(nm.replace('_', '_ ').replace('-', '- '), 14) if len(nm) > 14 else [nm]
    lines_ = [ln.replace('_ ', '_').replace('- ', '-').replace(' ', '') if len(nm) > 14 else ln for ln in lines_][:2]
    for j, ln in enumerate(lines_):
        g.append(ptext(ln if len(ln) <= 14 else ln[:13] + '…', cx, py0 + 14 + j * 18, 1.8, INK, anchor='middle'))
    yb = py0 + 14 + len(lines_) * 18 + 2
    g.append(ptext(BUILD_KINDS[kind][1], cx, yb, 1.4, TEAL, anchor='middle'))
    c, w_ = chip(0, 0, lang['name'][:12], color, 1.3, fg='#ffffff' if sum(int(color.lstrip('#')[j:j + 2], 16) for j in (0, 2, 4)) < 520 else GLASS_B)
    g.append(f'<g transform="translate({_n(cx - w_ / 2)} {yb + 16})">{c}</g>')
    g.append(ptext(f'{commits} COMMIT', cx, yb + 46, 1.4, INK, anchor='middle') + ptext(ago_vi(r['pushedAt']), cx, yb + 64, 1.3, MUTED, anchor='middle'))
    g.append('</g>')
    dm.append(''.join(g))
# the slime strolls along the road
sl = slime_svg(STAGE, 2, -30, GY - 44, orbit=False)
dm.append(f'<g><animateTransform attributeName="transform" type="translate" values="60 0;1120 0;60 0" dur="28s" repeatCount="indefinite"/>'
          f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -8;0 0" dur=".5s" repeatCount="indefinite"/>{sl}</g></g>')
dm.append('</g></svg>')
write('domain.svg', dm)

# =========================================================================== allies
ALLIES = [('CLAUDE', 'TINH LINH ĐÈN LỒNG', '#ef8a5f', 'SOI SÁNG MỌI DÒNG CODE', 'BẠN ĐỒNG HÀNH SỐ 1. THẮP SÁNG CẢ NHỮNG ĐÊM DEBUG.', 5),
          ('CHATGPT', 'CÚ HIỀN TRIẾT', '#20b486', 'TRẢ LỜI MỌI CÂU HỎI', 'BIẾT CHÚT ÍT VỀ MỌI THỨ, LUÔN CÓ Ý TƯỞNG ĐỂ BẮT ĐẦU.', 5),
          ('CODEX', 'NGƯỜI ĐÁ THỢ RÈN', '#9aa3ae', 'RÈN HÀM SIÊU TỐC', 'ĐẬP PHÍM NHƯ ĐẬP SẮT, RA CODE CHẮC TAY.', 4.5),
          ('ANTIGRAVITY', 'CÁ VOI BẦU TRỜI', '#5c9cf5', 'NHẤC DỰ ÁN LÊN MÂY', 'BƠI GIỮA TẦNG MÂY, CHỞ CẢ DỰ ÁN ĐI XA.', 4.5)]
al = [svg_open(1200, 380, 'Đồng minh — Claude, ChatGPT, Codex, Antigravity',
               'Four AI partners as original fantasy creatures: Claude, a lantern spirit; ChatGPT, an owl sage; Codex, a stone golem smith; '
               'Antigravity, a sky whale.'), DEFS]
for i, (name, kind, color, skill, note, sc) in enumerate(ALLIES):
    x, y, cw, ch_ = 22 + i * 292, 16, 274, 348
    g = [fade_in(i, .18, .2, 10), win(x, y, cw, ch_, glow=False)]
    g.append(f'<ellipse cx="{x + cw / 2}" cy="{y + 92}" rx="96" ry="70" fill="{color}" opacity=".22" filter="url(#blur6)"/>')
    g.append(magic_circle(x + cw / 2, y + 150, 74, mix(color, '#ffffff', .3), dur=20 + i * 3, opacity=.8))
    cv, pal = ALLY_CANVAS[name]()
    sw_, sh_ = cv.w * sc, cv.h * sc
    g.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="{2 + i * .3:.1f}s" repeatCount="indefinite"/>'
             f'{cv.svg(pal, sc, x + cw / 2 - sw_ / 2, y + 146 - sh_)}</g>')
    for k_ in range(3):
        g.append(f'<g opacity="0">{star4(x + 40 + k_ * 92, y + 40 + (k_ % 2) * 50, 6, mix(color, "#ffffff", .5))}'
                 f'<animate attributeName="opacity" values="0;1;0" dur="2.2s" begin="{k_ * .7 + i * .2:.1f}s" repeatCount="indefinite"/></g>')
    g.append(ptext(name, x + cw / 2, y + 178, 3 if len(name) <= 9 else 2.5, INK, anchor='middle'))
    c, w_ = chip(0, 0, kind, color, 1.4, fg=GLASS_B)
    g.append(f'<g transform="translate({_n(x + cw / 2 - w_ / 2)} {y + 206})">{c}</g>')
    g.append(ptext('KỸ NĂNG:', x + 24, y + 244, 1.5, PINK) + ptext(skill, x + 24, y + 262, 1.5, INK))
    for j, line in enumerate(wrap(note, 28)[:3]):
        g.append(ptext(line, x + 24, y + 288 + j * 18, 1.4, MUTED))
    c, w_ = chip(0, 0, 'KHẾ ƯỚC ✓', GOLD, 1.3)
    g.append(f'<g transform="translate({_n(x + cw - 22 - w_)} {y + 236}) rotate(-6)">{c}</g>')
    g.append('</g>')
    al.append(''.join(g))
al.append('</svg>')
write('allies.svg', al)

# =========================================================================== magic forest (last year)
TILE = 19
weeks = D.weeks
GW = len(weeks) * TILE
FX0, FY0 = (1200 - GW) // 2, 60
FH = 318
year_active = sum(1 for x in D.year_days if x['contributionCount'] > 0)
fo = [svg_open(1200, FH, f'Khu rừng phép thuật — {D.total_year} đóng góp trong năm qua',
               'Last year of contributions as a magic forest: more contributions grow sprouts, glowing mushrooms, crystals and old trees. '
               'The cat-slime hops to today.'), DEFS, win(20, 10, 1160, FH - 26)]
LEVELS = {'NONE': 0, 'FIRST_QUARTILE': 1, 'SECOND_QUARTILE': 2, 'THIRD_QUARTILE': 3, 'FOURTH_QUARTILE': 4}
month_names, best_i, best_sum = {}, 0, -1
for wi, week in enumerate(weeks):
    wsum = sum(dd['contributionCount'] for dd in week['contributionDays'])
    if wsum > best_sum:
        best_i, best_sum = wi, wsum
    for dd in week['contributionDays']:
        day = dt.date.fromisoformat(dd['date'])
        wd = (day.weekday() + 1) % 7
        fo.append(forest_tile(FX0 + wi * TILE, FY0 + wd * TILE, LEVELS.get(dd['contributionLevel'], 0), wi + wd))
        if day.day == 1 or (wi == 0 and wd == 0):
            month_names.setdefault(wi, f'T{day.month}')
prev = -9
for wi, label in sorted(month_names.items()):
    if wi - prev < 3:
        continue
    prev = wi
    fo.append(ptext(label, FX0 + wi * TILE + 2, 36, 1.6, MUTED))
for i in range(10):   # fireflies over the forest
    fx, fy = FX0 + (i * 211) % GW, FY0 + (i * 37) % (7 * TILE)
    fo.append(f'<rect x="{fx}" y="{fy}" width="4" height="4" fill="{GOLD if i % 2 else TEAL_L}" filter="url(#soft)">'
              f'<animate attributeName="opacity" values="0;1;0" dur="{2.5 + i % 3}s" begin="{i * .3:.1f}s" repeatCount="indefinite"/>'
              f'<animateTransform attributeName="transform" type="translate" values="0 0;{(i % 5) * 6 - 12} -14;0 0" dur="{5 + i % 4}s" repeatCount="indefinite"/></rect>')
RY = FY0 + 7 * TILE + 12
fo.append(f'<rect x="{FX0}" y="{RY}" width="{GW}" height="20" fill="#2a2560"/><rect x="{FX0}" y="{RY}" width="{GW}" height="3" fill="{TEAL_D}" opacity=".6"/>'
          f'<rect x="{FX0}" y="{RY + 17}" width="{GW}" height="3" fill="{TEAL_D}" opacity=".6"/>')
for xx in range(FX0 + 10, FX0 + GW, 38):
    fo.append(f'<rect x="{xx}" y="{RY + 9}" width="10" height="3" fill="{TEAL}" opacity=".35"/>')
bx = FX0 + best_i * TILE + TILE // 2
fo.append(f'<rect x="{bx - TILE // 2 - 2}" y="{FY0 - 3}" width="{TILE + 3}" height="{7 * TILE + 5}" fill="none" stroke="{PINK}" stroke-width="2">'
          '<animate attributeName="opacity" values="1;.35;1" dur="1.6s" repeatCount="indefinite"/></rect>'
          + ptext(f'TUẦN ĐỈNH: {best_sum}', min(bx, FX0 + GW - 150), RY + 30, 1.5, PINK, anchor='middle'))
tx_end = FX0 + (len(weeks) - 1) * TILE + TILE // 2
walk = 6.0
hops = ';'.join(['0 0', '0 -7'] * 12 + ['0 0'])
fo.append(f'<g><animateTransform attributeName="transform" type="translate" values="{FX0 - 30} 0;{tx_end - 30} 0" dur="{walk}s" fill="freeze" '
          f'calcMode="spline" keyTimes="0;1" keySplines=".3 .1 .4 1"/><g><animateTransform attributeName="transform" type="translate" values="{hops}" dur="{walk}s" fill="freeze"/>'
          f'{slime_svg(STAGE, 2, 0, RY - 34, orbit=False)}</g></g>')
fo.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".3s" begin="{walk}s" fill="freeze"/>'
          + win(tx_end - 176, RY - 4, 128, 28, glow=False, u=3) + ptext('BẠN Ở ĐÂY ▶', tx_end - 112, RY + 6, 1.5, INK, anchor='middle') + '</g>')
LY = FH - 62
fo.append(ptext('ÍT', FX0, LY + 4, 1.6, MUTED))
for lv in range(5):
    fo.append(forest_tile(FX0 + 30 + lv * (TILE + 4), LY, lv, lv))
fo.append(ptext('NHIỀU', FX0 + 30 + 5 * (TILE + 4) + 4, LY + 4, 1.6, MUTED))
fo.append(ptext(f'{D.total_year} ĐÓNG GÓP TRONG NĂM QUA · {year_active} NGÀY CÓ CODE', FX0 + GW, LY + 4, 1.8, INK, anchor='end'))
fo.append('</svg>')
write('forest.svg', fo)

# =========================================================================== divider
dv = [svg_open(1200, 48, '', 'Divider: a row of glowing crystals and mushrooms with the cat-slime'), f'<defs>{GLASS_DEFS}</defs>']
dv.append(f'<rect x="0" y="34" width="1200" height="3" fill="{TEAL}" opacity=".35"/>')
for i, gx in enumerate(range(24, 1190, 72)):
    if abs(gx - 600) < 70:
        continue
    if i % 3 == 0:
        dv.append(crystal(1.6, gx, 14))
    elif i % 3 == 1:
        dv.append(f'<rect x="{gx + 4}" y="27" width="4" height="8" fill="#fff0f6"/><rect x="{gx}" y="21" width="12" height="7" fill="{PINK}"/>'
                  f'<rect x="{gx + 2}" y="22" width="3" height="2" fill="#fff"/>')
    else:
        dv.append(f'<path d="M{gx + 6} 22l3 6-3 6-3-6z" fill="{TEAL}" opacity=".8"><animate attributeName="opacity" values=".3;1;.3" dur="2s" begin="{i * .2:.1f}s" repeatCount="indefinite"/></path>')
dv.append(slime_svg(STAGE, 1.3, 600 - 15 * 1.3, 37 - 26 * 1.3, blink=False, orbit=False) + '</svg>')
write('divider.svg', dv)

# =========================================================================== footer
FW_, FH_ = 1200, 240
ft = [svg_open(FW_, FH_, 'Đã lưu ký ức — hẹn gặp lại!', f'Save screen: memories saved. {SNAME.title()}, LV{LEVEL}, {TOTAL} crystals, {PLAYED} days in this world.'),
      DEFS, win(20, 12, 1160, 212)]
ft.append(f'<clipPath id="fc"><rect x="660" y="26" width="506" height="184"/></clipPath><g clip-path="url(#fc)">'
          f'<rect x="660" y="26" width="506" height="184" fill="url(#dusk)"/><rect x="660" y="168" width="506" height="42" fill="{MEADOW}"/>'
          f'<rect x="660" y="168" width="506" height="4" fill="{MEADOW_L}"/>')
for sx_, sy_ in ((690, 50), (760, 80), (1100, 46), (1010, 90), (1140, 120), (720, 130)):
    ft.append(f'<rect x="{sx_}" y="{sy_}" width="3" height="3" fill="#fff"><animate attributeName="opacity" values="1;.2;1" dur="{2 + sx_ % 3}s" repeatCount="indefinite"/></rect>')
ft.append(magic_circle(912, 184, 90, TEAL, dur=18, opacity=.8))
SS = 4.4
bx0, by0 = 912 - 15 * SS, 186 - 26 * SS
arm = Canvas(7, 10)
arm.ellipse(3.5, 4.5, 2.6, 4.4, 'm')
arm.ellipse(3.5, 2.6, 1.6, 1.4, 'l')
arm.outline('k')
ft.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="1.6s" repeatCount="indefinite"/>{slime_svg(STAGE, SS, bx0, by0)}'
          f'<g transform="translate({_n(bx0 + 26 * SS)} {_n(by0 + 18 * SS)})"><g>'
          '<animateTransform attributeName="transform" type="rotate" values="35;-10;35" dur=".7s" repeatCount="indefinite"/>'
          f'{arm.svg(SLIME_PAL, SS, -3.5 * SS, -9.5 * SS)}</g></g></g>')
ft.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".2s" begin="3s" fill="freeze"/>{win(990, 50, 150, 40, glow=False, u=3)}'
          f'{ptext("HẸN GẶP LẠI!", 1065, 63, 1.6, INK, anchor="middle")}</g></g>')
ft.append(f'<rect x="660" y="26" width="506" height="184" fill="none" stroke="{EDGE}" stroke-width="3"/>')
ft.append(f'<g>{ptext("ĐANG LƯU KÝ ỨC…", 56, 50, 3, INK)}<animate attributeName="opacity" values="1;0" dur=".01s" begin="2.8s" fill="freeze"/></g>')
ft.append(f'<g opacity="0">{ptext("ĐÃ LƯU KÝ ỨC! HẸN GẶP LẠI ♥", 56, 50, 3, TEAL)}<animate attributeName="opacity" values="0;1" dur=".01s" begin="2.8s" fill="freeze"/></g>')
ft.append(f'<rect x="56" y="92" width="570" height="22" fill="{EDGE_D}"/><rect x="59" y="95" width="564" height="16" fill="#2a2560"/>'
          f'<rect x="59" y="95" width="0" height="16" fill="{LAV}"><animate attributeName="width" values="0;200;330;564" keyTimes="0;.3;.6;1" dur="2.6s" begin=".2s" fill="freeze"/></rect>')
ft.append(ptext(f'{SNAME} · LV{LEVEL} · {TOTAL} TINH THỂ', 56, 134, 2, MUTED))
ft.append(ptext(f'ĐÃ SỐNG {PLAYED} NGÀY Ở THẾ GIỚI NÀY', 56, 162, 2, MUTED))
ft.append(ptext('ĐỪNG ĐÓNG TAB KHI ĐANG LƯU', 56, 192, 1.5, '#6c66a6'))
ft.append('</svg>')
write('footer.svg', ft)

print(f'LV{LEVEL} {SNAME} (stage {STAGE}), total {TOTAL}, langs {[n for n, _ in LANGS]}, log {len(log_rows)} lines, domain {[r["name"] for r in team]}')
