"""Render the data-driven ninja assets into assets/ninja/:

- file.svg      忍者登録証  a makimono scroll that unrolls into a ninja registration card (rank from contributions)
- stats.svg     忍の能力    ability radar + chakra panel (streaks computed from the full contribution history)
- missions.svg  任務板      repos as mission notes pinned to a board with kunai, ranked S–D
- rooftops.svg  屋根を駆ける one house per week of contributions; the ninja cat leaps across the rooftops
"""
import datetime as dt
import html
import math
import os
import random
from pathlib import Path

from ninja_kit import (CHAKRA, CHAKRA_LIGHT, CREAM, GOLD, INK, INK_SOFT, INK_TEXT, JP, MONO, ORANGE, PANEL, PANEL2, PAPER,
                       PAPER_EDGE, RED, SPRITE_H, SPRITE_W, ago_jp, defs, exp_cdf, graphql, hanko, kunai, log_cdf, polar,
                       shuriken, svg_open)

USER = os.environ.get('PROFILE_USER', 'nvkdzvcl')
OUT = Path(os.environ.get('NINJA_OUT', 'assets/ninja'))
OUT.mkdir(parents=True, exist_ok=True)
NOW = dt.datetime.now(dt.timezone.utc)
SANS = 'Segoe UI,Ubuntu,Helvetica,Arial,sans-serif'
rnd = random.Random(42)
esc = html.escape

REPO = 'name description stargazerCount forkCount pushedAt isFork isPrivate primaryLanguage { name color }'
MAIN_Q = f'''query($login: String!) {{ user(login: $login) {{
  createdAt followers {{ totalCount }}
  pullRequests(first: 1) {{ totalCount }}
  openIssues: issues(states: OPEN) {{ totalCount }}
  closedIssues: issues(states: CLOSED) {{ totalCount }}
  repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) {{ totalCount }}
  repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, orderBy: {{field: PUSHED_AT, direction: DESC}}) {{ nodes {{ {REPO} }} }}
  pinnedItems(first: 6, types: REPOSITORY) {{ nodes {{ ... on Repository {{ {REPO} }} }} }}
  contributionsCollection {{
    totalCommitContributions restrictedContributionsCount totalPullRequestReviewContributions
    contributionCalendar {{ totalContributions weeks {{ contributionDays {{ date contributionCount contributionLevel }} }} }}
  }}
}} }}'''
YEAR_Q = '''query($login: String!, $from: DateTime!, $to: DateTime!) { user(login: $login) {
  contributionsCollection(from: $from, to: $to) { contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }'''

user = graphql(MAIN_Q, {'login': USER})['user']
created = dt.datetime.fromisoformat(user['createdAt'].replace('Z', '+00:00'))

# full history, one calendar year per request (the API caps a range at one year)
daymap = {}
for year in range(created.year, NOW.year + 1):
    start = max(created, dt.datetime(year, 1, 1, tzinfo=dt.timezone.utc))
    end = min(NOW, dt.datetime(year, 12, 31, 23, 59, 59, tzinfo=dt.timezone.utc))
    cal = graphql(YEAR_Q, {'login': USER, 'from': start.isoformat(), 'to': end.isoformat()})
    for week in cal['user']['contributionsCollection']['contributionCalendar']['weeks']:
        for day in week['contributionDays']:
            daymap[dt.date.fromisoformat(day['date'])] = day['contributionCount']
days = sorted(daymap)
TOTAL_ALL = sum(daymap.values())

# streaks (a day with no contributions *today* does not break the current streak yet)
last = days[-1]
d = last if daymap[last] > 0 else last - dt.timedelta(days=1)
cur = 0
while daymap.get(d, 0) > 0:
    cur += 1
    d -= dt.timedelta(days=1)
cur_start = d + dt.timedelta(days=1)
longest, l_start, l_end, run, run_start = 0, None, None, 0, None
for day in days:
    if daymap[day] > 0:
        run_start = day if run == 0 else run_start
        run += 1
        if run > longest:
            longest, l_start, l_end = run, run_start, day
    else:
        run = 0
active30 = sum(1 for day in days[-30:] if daymap[day] > 0)

cc = user['contributionsCollection']
cal_year = cc['contributionCalendar']
year_days = [x for w in cal_year['weeks'] for x in w['contributionDays']]
active_year = sum(1 for x in year_days if x['contributionCount'] > 0)
commits = cc['totalCommitContributions'] + cc['restrictedContributionsCount']
prs = user['pullRequests']['totalCount']
reviews = cc['totalPullRequestReviewContributions']
issues = user['openIssues']['totalCount'] + user['closedIssues']['totalCount']
repos = [r for r in user['repositories']['nodes'] if not r['isFork']]
stars = sum(r['stargazerCount'] for r in repos)
followers = user['followers']['totalCount']
contributed = user['repositoriesContributedTo']['totalCount']

RANKS = [(0, '下忍', 'げにん'), (500, '中忍', 'ちゅうにん'), (1500, '上忍', 'じょうにん'), (3000, '伝説', 'でんせつ')]
rank_i = max(i for i, (th, _, _) in enumerate(RANKS) if TOTAL_ALL >= th)
RANK, READING = RANKS[rank_i][1], RANKS[rank_i][2]
NEXT = RANKS[rank_i + 1] if rank_i + 1 < len(RANKS) else None
rank_progress = 1.0 if not NEXT else (TOTAL_ALL - RANKS[rank_i][0]) / (NEXT[0] - RANKS[rank_i][0])


def jdate(d):
    return f'{d.year}.{d.month:02d}.{d.day:02d}'


def write(name, parts):
    (OUT / name).write_text('\n'.join(parts) + '\n', encoding='utf-8')
    print('wrote', OUT / name)


# =========================================================================== 忍者登録証 (ninja file)
FW, FH = 1200, 400
L, R, TOPY, BOTY = 54, 1146, 34, 366
unroll = 'dur="1.8s" begin=".2s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".25 .8 .3 1"'
fields = [('名前', 'Catouis'), ('階級', f'{RANK}（{READING}）'), ('所属', 'コードの里 ・ GitHub'), ('出身', 'ベトナム ・ カインホア'),
          ('得意', 'AIと共に作る ・ バイブコーディング'), ('流儀', '描く → 作る → 試す → 磨く'), ('信条', '出して学ぶ、一歩ずつ。'),
          ('燃料', '好奇心 ・ コーヒー ・ AI'), ('気分', 'huhu（でも出荷中）')]
f = [svg_open(FW, FH, f'忍者登録証 — Catouis, {RANK}', f'A scroll unrolls into a ninja registration card for Catouis: rank {RANK}, '
              f'{TOTAL_ALL} contributions since {created.year}. Approach: describe, build, try, improve.'), defs(),
     f'<clipPath id="unroll"><rect x="{L - 20}" y="0" height="{FH}" width="0"><animate attributeName="width" values="0;{R - L + 40}" {unroll}/></rect></clipPath>',
     '<g clip-path="url(#unroll)">',
     f'<rect x="{L}" y="{TOPY}" width="{R - L}" height="{BOTY - TOPY}" fill="{PAPER}" filter="url(#paper)"/>',
     f'<rect x="{L}" y="{TOPY}" width="{R - L}" height="16" fill="#1f2433"/><rect x="{L}" y="{BOTY - 16}" width="{R - L}" height="16" fill="#1f2433"/>',
     f'<path d="M{L} {TOPY + 16} H{R} M{L} {BOTY - 16} H{R}" stroke="{GOLD}" stroke-width="1.5"/>']
# portrait
PX, PY, PW, PH = 92, 74, 210, 236
f += [f'<clipPath id="portrait"><rect x="{PX}" y="{PY}" width="{PW}" height="{PH}"/></clipPath><g clip-path="url(#portrait)">',
      f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="url(#nightsky)"/>',
      f'<circle cx="{PX + PW / 2 + 30}" cy="{PY + 80}" r="58" fill="url(#moonglow)"/><circle cx="{PX + PW / 2 + 30}" cy="{PY + 80}" r="40" fill="url(#moon)"/>',
      f'<path d="M{PX} {PY + PH - 40} L{PX + 60} {PY + PH - 64} L{PX + 130} {PY + PH - 46} L{PX + PW} {PY + PH - 70} V{PY + PH} H{PX} Z" fill="#1a1124"/>',
      f'<rect x="{PX}" y="{PY + PH - 26}" width="{PW}" height="26" fill="{INK}"/>',
      f'<g transform="translate({PX + PW / 2 - SPRITE_W + 30:.0f} {PY + PH - 26 - SPRITE_H * 2 + 6:.0f}) scale(2)"><use href="#ninja"/></g></g>',
      f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="none" stroke="{INK_TEXT}" stroke-width="3"/>',
      f'<text x="{PX + PW / 2}" y="{PY + PH + 30}" text-anchor="middle" font-family="{SANS}" font-size="22" font-weight="900" letter-spacing="3" fill="{INK_TEXT}">CATOUIS</text>',
      hanko(PX + PW - 6, PY + PH + 2, '猫', 40, 8)]
# fields
FX, FY = 350, 86
for i, (label, value) in enumerate(fields):
    y = FY + i * 31
    color = RED if label == '階級' else INK_TEXT
    f.append(f'<text x="{FX}" y="{y}" font-family="{JP}" font-size="17" font-weight="900" fill="{RED}">{label}</text>'
             f'<text x="{FX + 26}" y="{y}" font-family="{JP}" font-size="17" fill="{INK_SOFT}">：</text>'
             f'<text x="{FX + 60}" y="{y}" font-family="{JP}" font-size="19" font-weight="{900 if label in ("名前", "階級") else 600}" fill="{color}">{esc(value)}</text>'
             f'<path d="M{FX} {y + 10} H{FX + 450}" stroke="{PAPER_EDGE}" stroke-width="1" stroke-dasharray="2 4"/>')
# rank emblem
EX, EY = 975, 150
f += [f'<g transform="translate({EX} {EY})">'
      f'<g><circle r="86" fill="none" stroke="{RED}" stroke-width="2" stroke-dasharray="6 6" opacity=".7"/>'
      '<animateTransform attributeName="transform" type="rotate" values="0;360" dur="30s" repeatCount="indefinite"/></g>'
      f'<g filter="url(#ink)"><circle r="74" fill="none" stroke="{RED}" stroke-width="5"/><circle r="64" fill="none" stroke="{RED}" stroke-width="1.5"/></g>'
      f'<text y="20" text-anchor="middle" font-family="{JP}" font-size="58" font-weight="900" fill="{RED}" filter="url(#ink)">{RANK}</text>'
      f'<text y="48" text-anchor="middle" font-family="{JP}" font-size="13" letter-spacing="3" fill="{INK_SOFT}">{READING}</text>'
      f'<text y="-40" text-anchor="middle" font-family="{JP}" font-size="13" font-weight="900" letter-spacing="4" fill="{INK_SOFT}">階級</text></g>']
BX, BY, BW = 860, 270, 230
if NEXT:
    need = NEXT[0] - TOTAL_ALL
    f.append(f'<text x="{BX}" y="{BY - 10}" font-family="{JP}" font-size="15" font-weight="700" fill="{INK_TEXT}">{NEXT[1]}まで あと <tspan fill="{RED}" font-weight="900">{need:,}</tspan></text>')
else:
    f.append(f'<text x="{BX}" y="{BY - 10}" font-family="{JP}" font-size="15" font-weight="700" fill="{RED}">最高階級に到達</text>')
f += [f'<rect x="{BX}" y="{BY}" width="{BW}" height="12" rx="6" fill="{PAPER_EDGE}"/>',
      f'<rect x="{BX}" y="{BY}" width="0" height="12" rx="6" fill="{RED}"><animate attributeName="width" values="0;{BW * min(rank_progress, 1):.0f}" dur="1.2s" begin="1.6s" fill="freeze"/></rect>',
      f'<text x="{BX}" y="{BY + 42}" font-family="{JP}" font-size="15" fill="{INK_SOFT}">総任務数 <tspan font-family="{SANS}" font-weight="900" fill="{INK_TEXT}">{TOTAL_ALL:,}</tspan></text>',
      f'<text x="{BX}" y="{BY + 66}" font-family="{JP}" font-size="15" fill="{INK_SOFT}">入里 <tspan font-weight="900" fill="{INK_TEXT}">{created.year}年{created.month}月</tspan></text>',
      '</g>',
      # rods: left fixed, right one travels as the scroll unrolls
      f'<rect x="{L - 16}" y="{TOPY - 12}" width="18" height="{BOTY - TOPY + 24}" rx="7" fill="#3b2416"/>'
      f'<rect x="{L - 14}" y="{TOPY - 20}" width="14" height="10" rx="3" fill="{GOLD}"/><rect x="{L - 14}" y="{BOTY + 10}" width="14" height="10" rx="3" fill="{GOLD}"/>',
      f'<g><animateTransform attributeName="transform" type="translate" values="{-(R - L)} 0;0 0" {unroll}/>'
      f'<rect x="{R - 2}" y="{TOPY - 12}" width="18" height="{BOTY - TOPY + 24}" rx="7" fill="#3b2416"/>'
      f'<rect x="{R}" y="{TOPY - 20}" width="14" height="10" rx="3" fill="{GOLD}"/><rect x="{R}" y="{BOTY + 10}" width="14" height="10" rx="3" fill="{GOLD}"/></g>',
      '</svg>']
write('file.svg', f)

# =========================================================================== 忍の能力 (abilities)
SW_, SH_ = 1200, 380
axes = [('忍術', 'コミット', commits, exp_cdf(commits / 250)),
        ('連携', 'PR・レビュー', prs + reviews, exp_cdf((prs + reviews) / 50)),
        ('探知', 'イシュー', issues, exp_cdf(issues / 25)),
        ('人望', 'スター・フォロワー', stars + followers, log_cdf((stars + followers) / 12)),
        ('持久', '活動日数', active_year, exp_cdf(active_year / 90))]
CX, CY, RR = 290, 196, 118
s = [svg_open(SW_, SH_, '忍の能力 — abilities and chakra',
              f'Ability radar: commits {commits}, PRs and reviews {prs + reviews}, issues {issues}, stars and followers {stars + followers}, '
              f'active days {active_year}. Current streak {cur} days, longest {longest} days, {TOTAL_ALL} contributions in total.'),
     defs('<linearGradient id="chakrabar" x1="0" x2="1" spreadMethod="repeat"><stop stop-color="#1c7ed6"/><stop offset=".5" stop-color="#74c0fc"/>'
          '<stop offset="1" stop-color="#1c7ed6"/><animateTransform attributeName="gradientTransform" type="translate" values="0 0;1 0" dur="1.6s" repeatCount="indefinite"/></linearGradient>'
          '<linearGradient id="flame" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#1c7ed6"/><stop offset=".6" stop-color="#74c0fc"/><stop offset="1" stop-color="#e7f5ff"/></linearGradient>'),
     f'<rect x="4" y="4" width="{SW_ - 8}" height="{SH_ - 8}" rx="18" fill="{PANEL}" stroke="{ORANGE}" stroke-opacity=".45" stroke-width="2"/>',
     f'<rect x="20" y="20" width="540" height="{SH_ - 40}" rx="14" fill="{PANEL2}"/>',
     f'<rect x="580" y="20" width="600" height="{SH_ - 40}" rx="14" fill="{PANEL2}"/>']
for k in (.25, .5, .75, 1):
    pts = ' '.join(f'{x:.1f},{y:.1f}' for x, y in (polar(CX, CY, RR * k, i, 5) for i in range(5)))
    s.append(f'<polygon points="{pts}" fill="none" stroke="#3d2b4a" stroke-width="{1.6 if k == 1 else 1}"/>')
for i, (name, sub, val, score) in enumerate(axes):
    x, y = polar(CX, CY, RR, i, 5)
    s.append(f'<line x1="{CX}" y1="{CY}" x2="{x:.1f}" y2="{y:.1f}" stroke="#3d2b4a"/>')
    lx, ly = polar(CX, CY, RR + 44, i, 5)
    anchor = 'middle' if abs(lx - CX) < 20 else ('start' if lx > CX else 'end')
    s.append(f'<text x="{lx:.0f}" y="{ly - 4:.0f}" text-anchor="{anchor}" font-family="{JP}" font-size="20" font-weight="900" fill="{CREAM}">{name}</text>'
             f'<text x="{lx:.0f}" y="{ly + 16:.0f}" text-anchor="{anchor}" font-family="{JP}" font-size="12" fill="#b8a48f">{sub} '
             f'<tspan font-family="{SANS}" font-weight="900" fill="{ORANGE}">{val:,}</tspan></text>')
shape = ' '.join(f'{x - CX:.1f},{y - CY:.1f}' for x, y in (polar(CX, CY, RR * max(sc, .06), i, 5) for i, (_, _, _, sc) in enumerate(axes)))
dots = ''.join(f'<circle cx="{x - CX:.1f}" cy="{y - CY:.1f}" r="4" fill="{CHAKRA_LIGHT}"/>'
               for x, y in (polar(CX, CY, RR * max(sc, .06), i, 5) for i, (_, _, _, sc) in enumerate(axes)))
s.append(f'<g transform="translate({CX} {CY})"><g transform="scale(0)">'
         '<animateTransform attributeName="transform" type="scale" values="0;1.08;1" keyTimes="0;.75;1" dur="1.2s" begin=".3s" fill="freeze"/>'
         f'<polygon points="{shape}" fill="{CHAKRA}" fill-opacity=".35" stroke="{CHAKRA_LIGHT}" stroke-width="2.5" filter="url(#glow)">'
         '<animate attributeName="fill-opacity" values=".25;.45;.25" dur="2.6s" repeatCount="indefinite"/></polygon>'
         f'{dots}</g></g>')
s.append(shuriken(CX, CY, .45, 3, '#868e96'))
s.append(f'<text x="44" y="52" font-family="{JP}" font-size="16" font-weight="900" letter-spacing="4" fill="{ORANGE}">能力図</text>')

# chakra side
s.append(f'<text x="606" y="52" font-family="{JP}" font-size="16" font-weight="900" letter-spacing="4" fill="{ORANGE}">チャクラ</text>')
flame = ['M0 0 C-16 -8 -14 -26 -4 -38 C-4 -28 4 -26 2 -46 C14 -34 18 -14 12 -4 C8 2 4 2 0 0 Z',
         'M0 0 C-14 -10 -16 -28 -6 -40 C-2 -30 6 -30 4 -48 C16 -32 16 -12 12 -4 C8 2 4 2 0 0 Z']
blocks = [('連続日数', f'{cur}', '日', f'{jdate(cur_start)} 〜' if cur else 'また始めよう', True),
          ('最長記録', f'{longest}', '日', f'{jdate(l_start)} 〜 {jdate(l_end)}' if longest else '—', False),
          ('総任務数', f'{TOTAL_ALL:,}', '', f'{jdate(created.date())} 〜 現在', False)]
for i, (label, num, unit, foot, hot) in enumerate(blocks):
    x = 606 + i * 192
    s.append(f'<rect x="{x}" y="72" width="176" height="150" rx="12" fill="{PANEL}" stroke="{"#1c7ed6" if hot else "#3d2b4a"}"/>')
    if hot:
        s.append(f'<g transform="translate({x + 150} {110})" filter="url(#glow)"><path fill="url(#flame)" d="{flame[0]}">'
                 f'<animate attributeName="d" values="{";".join(flame + flame[:1])}" dur=".7s" repeatCount="indefinite"/></path></g>')
    s.append(f'<text x="{x + 16}" y="102" font-family="{JP}" font-size="15" font-weight="900" fill="#b8a48f">{label}</text>'
             f'<text x="{x + 16}" y="164" font-family="{SANS}" font-size="50" font-weight="900" fill="{CHAKRA_LIGHT if hot else CREAM}">{num}'
             f'<tspan font-family="{JP}" font-size="20" fill="#b8a48f"> {unit}</tspan></text>'
             f'<text x="{x + 16}" y="200" font-family="{SANS}" font-size="12.5" fill="#8d7b6a">{foot}</text>')
BX, BY, BW = 606, 262, 556
s += [f'<text x="{BX}" y="{BY - 12}" font-family="{JP}" font-size="15" font-weight="900" fill="{CREAM}">チャクラ残量 <tspan font-size="12" fill="#b8a48f">（直近30日の活動）</tspan></text>',
      f'<text x="{BX + BW}" y="{BY - 12}" text-anchor="end" font-family="{SANS}" font-size="15" font-weight="900" fill="{CHAKRA_LIGHT}">{active30} / 30</text>',
      f'<rect x="{BX}" y="{BY}" width="{BW}" height="18" rx="9" fill="#0b0a10" stroke="#2c3e50"/>',
      f'<rect x="{BX}" y="{BY}" width="0" height="18" rx="9" fill="url(#chakrabar)" filter="url(#glow)">'
      f'<animate attributeName="width" values="0;{max(BW * active30 / 30, 10):.0f}" dur="1.4s" begin=".5s" fill="freeze"/></rect>']
chips = [('コミット', commits), ('PR', prs), ('イシュー', issues), ('スター', stars), ('協力リポ', contributed)]
x = BX
for label, val in chips:
    w = len(label) * 15 + len(f'{val:,}') * 9 + 30
    s.append(f'<rect x="{x}" y="306" width="{w}" height="30" rx="15" fill="{PANEL}" stroke="#3d2b4a"/>'
             f'<text x="{x + 12}" y="326" font-family="{JP}" font-size="13" font-weight="700" fill="#b8a48f">{label} '
             f'<tspan font-family="{SANS}" font-weight="900" fill="{ORANGE}">{val:,}</tspan></text>')
    x += w + 8
s.append('</svg>')
write('stats.svg', s)

# =========================================================================== 任務板 (mission board)
pinned = {r['name'] for r in user['pinnedItems']['nodes'] if r}
skip = {USER.lower(), f'{USER.lower()}.github.io'}
picked, seen = [], set()
for r in [r for r in user['pinnedItems']['nodes'] if r] + repos:
    if r['isFork'] or r['isPrivate'] or r['name'].lower() in skip or r['name'] in seen:
        continue
    seen.add(r['name'])
    picked.append(r)
    if len(picked) == 4:
        break


def mission_rank(r):
    days_since = (NOW - dt.datetime.fromisoformat(r['pushedAt'].replace('Z', '+00:00'))).days
    score = r['stargazerCount'] * 4 + r['forkCount'] * 3 + (3 if r['name'] in pinned else 0)
    score += 8 if days_since <= 14 else 5 if days_since <= 60 else 2 if days_since <= 180 else 0
    return next(g for g, th in (('S', 14), ('A', 9), ('B', 5), ('C', 2), ('D', -1)) if score >= th), days_since


def wrap(text, limit):
    lines, cur_line, width = [], '', 0
    for token in (text.split(' ') if text.isascii() else list(text)):
        tw = sum(2 if ord(ch) > 0x2E80 else 1 for ch in token) + (1 if text.isascii() else 0)
        if width + tw > limit and cur_line:
            lines.append(cur_line.rstrip())
            cur_line, width = '', 0
        cur_line += token + (' ' if text.isascii() else '')
        width += tw
    lines.append(cur_line.rstrip())
    if len(lines) > 3:
        lines = lines[:3]
        lines[2] = lines[2][:-1] + '…'
    return lines


MW, MH = 1200, 420
m = [svg_open(MW, MH, '任務板 — ' + ', '.join(r['name'] for r in picked),
              'Mission board: repositories pinned to a wooden board with kunai, each with a mission rank and status stamp.'),
     defs('<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#4a2c19"/><stop offset="1" stop-color="#2a180e"/></linearGradient>'),
     f'<rect x="4" y="4" width="{MW - 8}" height="{MH - 8}" rx="18" fill="url(#wood)" stroke="#1a0f08" stroke-width="3"/>']
for y in range(54, MH - 10, 52):
    m.append(f'<path d="M8 {y} H{MW - 8}" stroke="#1f120a" stroke-width="2.5" opacity=".7"/><path d="M8 {y + 2} H{MW - 8}" stroke="#6b4428" stroke-width="1" opacity=".35"/>')
for x0 in (16, MW - 16):
    for y0 in (20, MH - 20):
        m.append(f'<circle cx="{x0}" cy="{y0}" r="4" fill="#868e96"/>')
NW, NH = 262, 318
tilts = [-2.2, 1.6, -1.2, 2.0]
for i, r in enumerate(picked):
    x, y = 34 + i * 288, 66
    cx = x + NW / 2
    grade, days_since = mission_rank(r)
    lang = r['primaryLanguage'] or {'name': 'Code', 'color': '#868e96'}
    desc = r['description'] or f'{lang["name"]}で挑む任務。詳細は巻物（README）にて。'
    active = days_since <= 30
    begin = .2 + i * .25
    body = [f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" fill="{PAPER}" filter="url(#paper)"/>',
            f'<path d="M{x} {y + NH} l14 -10 l14 10 l14 -8 l14 8 l14 -10 l14 10 l14 -8 l14 8 l14 -10 l14 10 l14 -8 l14 8 l14 -10 l14 10 l14 -8 l14 8 l14 -10 l10 10 Z" fill="{PAPER}"/>',
            f'<text x="{x + 20}" y="{y + 42}" font-family="{JP}" font-size="15" font-weight="900" letter-spacing="4" fill="{RED}">任務</text>',
            f'<g transform="translate({x + NW - 44} {y + 46})" filter="url(#ink)"><circle r="28" fill="none" stroke="{RED}" stroke-width="3.5"/>'
            f'<text y="12" text-anchor="middle" font-family="{SANS}" font-size="34" font-weight="900" fill="{RED}">{grade}</text></g>',
            f'<text x="{x + NW - 44}" y="{y + 90}" text-anchor="middle" font-family="{JP}" font-size="11" fill="{INK_SOFT}">ランク</text>']
    if r['name'] in pinned:
        body.append(f'<rect x="{x + 70}" y="{y + 27}" width="40" height="20" rx="3" fill="{GOLD}"/>'
                    f'<text x="{x + 90}" y="{y + 42}" text-anchor="middle" font-family="{JP}" font-size="12" font-weight="900" fill="{INK_TEXT}">指名</text>')
    name = r['name'] if len(r['name']) <= 18 else r['name'][:17] + '…'
    body.append(f'<text x="{x + 20}" y="{y + 108}" font-family="{SANS}" font-size="22" font-weight="900" fill="{INK_TEXT}">{esc(name)}</text>')
    for k, line in enumerate(wrap(desc, 28)):
        body.append(f'<text x="{x + 20}" y="{y + 140 + k * 22}" font-family="{JP}" font-size="14.5" fill="{INK_SOFT}">{esc(line)}</text>')
    body += [f'<path d="M{x + 20} {y + 214} H{x + NW - 20}" stroke="{PAPER_EDGE}" stroke-dasharray="3 4"/>',
             f'<circle cx="{x + 28}" cy="{y + 238}" r="6" fill="{lang["color"] or "#868e96"}"/>'
             f'<text x="{x + 40}" y="{y + 243}" font-family="{SANS}" font-size="14" font-weight="700" fill="{INK_TEXT}">{esc(lang["name"])}</text>'
             f'<text x="{x + 150}" y="{y + 243}" font-family="{SANS}" font-size="14" font-weight="700" fill="#b8860b">★ {r["stargazerCount"]}</text>',
             f'<text x="{x + 20}" y="{y + 270}" font-family="{JP}" font-size="13" fill="{INK_SOFT}">最終更新：{ago_jp(r["pushedAt"], NOW)}</text>',
             f'<g transform="translate({x + NW - 66} {y + 276}) rotate(-12)" filter="url(#ink)" opacity=".9">'
             f'<rect x="-46" y="-19" width="92" height="38" rx="4" fill="none" stroke="{"#1971c2" if active else RED}" stroke-width="3"/>'
             f'<text y="9" text-anchor="middle" font-family="{JP}" font-size="22" font-weight="900" fill="{"#1971c2" if active else RED}">{"遂行中" if active else "完了"}</text></g>']
    m.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".3s" begin="{begin + .35:.2f}s" fill="freeze"/>'
             f'<g transform="rotate({tilts[i]} {cx} {y})"><g>'
             f'<animateTransform attributeName="transform" type="translate" values="0 -24;0 0" dur=".35s" begin="{begin + .35:.2f}s" fill="freeze"/>'
             f'{"".join(body)}<animateTransform attributeName="transform" type="rotate" additive="sum" values="-.6 {cx} {y};.6 {cx} {y};-.6 {cx} {y}" dur="{3.5 + i * .5:.1f}s" begin="{begin + 1:.2f}s" repeatCount="indefinite"/></g></g></g>')
    # kunai thunks into the top of the note
    m.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".05s" begin="{begin:.2f}s" fill="freeze"/>'
             f'<g><animateTransform attributeName="transform" type="translate" values="-140 -160;0 0" dur=".35s" begin="{begin:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".5 0 1 1"/>'
             f'{kunai(cx, y + 20, 200, .9)}</g></g>')
m.append('</svg>')
write('missions.svg', m)

# =========================================================================== 屋根を駆ける (rooftop run)
weeks = [w['contributionDays'] for w in cal_year['weeks']]
totals = [sum(d['contributionCount'] for d in w) for w in weeks]
maxc = max(max(totals), 1)
RW, RH, BASE = 1200, 290, 236
X0, STEP = 40, 1120 / len(weeks)
rt = [svg_open(RW, RH, '屋根を駆ける — one house per week of contributions',
               f'{len(weeks)} houses, one per week; taller houses mean more contributions (best week: {maxc}). A ninja cat leaps across the rooftops.'),
      defs(), f'<clipPath id="rc"><rect width="{RW}" height="{RH}" rx="18"/></clipPath><g clip-path="url(#rc)">',
      f'<rect width="{RW}" height="{RH}" fill="url(#nightsky)"/>']
for _ in range(40):
    x, y, d = rnd.uniform(5, RW - 5), rnd.uniform(6, 150), rnd.uniform(1.5, 4.5)
    rt.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.5, 1.4):.1f}" fill="#ffe8cc"><animate attributeName="opacity" values="1;.1;1" dur="{d:.1f}s" begin="-{rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/></circle>')
rt += ['<circle cx="1110" cy="60" r="80" fill="url(#moonglow)"/><circle cx="1110" cy="60" r="34" fill="url(#moon)"/>',
       f'<path d="M0 {BASE - 40} L110 {BASE - 90} L220 {BASE - 52} L360 {BASE - 100} L500 {BASE - 56} L640 {BASE - 94} L780 {BASE - 50} L920 {BASE - 98} L1060 {BASE - 58} L1200 {BASE - 88} V{RH} H0 Z" fill="#1a1124"/>']
ridges = []
best_i = max(range(len(totals)), key=lambda i: totals[i])
for i, c in enumerate(totals):
    x = X0 + i * STEP
    w = STEP - 3
    h = 12 + 128 * math.sqrt(c / maxc)
    ridge = BASE - h
    ridges.append((x + w / 2, ridge))
    glow = ' filter="url(#glow)"' if c and c >= maxc * .5 else ''
    rt.append(f'<rect x="{x + 1.5:.1f}" y="{ridge + 7:.1f}" width="{w - 3:.1f}" height="{BASE - ridge - 7:.1f}" fill="{INK}"/>'
              f'<path d="M{x - 3:.1f} {ridge + 8:.1f} Q{x + w * .18:.1f} {ridge + 10:.1f} {x + w * .3:.1f} {ridge:.1f} H{x + w * .7:.1f} '
              f'Q{x + w * .82:.1f} {ridge + 10:.1f} {x + w + 3:.1f} {ridge + 8:.1f} L{x + w + 1:.1f} {ridge + 11:.1f} H{x - 1:.1f} Z" fill="{INK}" '
              f'stroke="{ORANGE if c else "#2b1d2f"}" stroke-width=".8" stroke-opacity="{.25 + .75 * c / maxc:.2f}"/>')
    lit = min(int(math.ceil(c / maxc * 9)), int((BASE - ridge - 16) // 11))
    for k in range(lit):
        wy = BASE - 12 - k * 11
        rt.append(f'<rect x="{x + w / 2 - 2.5:.1f}" y="{wy:.1f}" width="5" height="6" fill="#ffa94d"{glow}>'
                  + (f'<animate attributeName="opacity" values="1;.5;1" dur="{rnd.uniform(2, 5):.1f}s" repeatCount="indefinite"/>' if rnd.random() < .25 else '') + '</rect>')
rt.append(f'<rect y="{BASE}" width="{RW}" height="{RH - BASE}" fill="{INK}"/><rect y="{BASE}" width="{RW}" height="1.5" fill="{ORANGE}" opacity=".4"/>')
seen_month = set()
for i, w in enumerate(weeks):
    first = dt.date.fromisoformat(w[0]['date'])
    if first.day <= 7 and (first.year, first.month) not in seen_month and i > 0:
        seen_month.add((first.year, first.month))
        rt.append(f'<text x="{X0 + i * STEP:.0f}" y="{BASE + 22}" font-family="{JP}" font-size="13" fill="#8d7b6a">{first.month}月</text>')
bx, by = ridges[best_i]
rt.append(f'<g filter="url(#glow)"><path d="M{bx:.1f} {by - 4:.1f} V{by - 34:.1f}" stroke="#ced4da" stroke-width="1.5"/>'
          f'<path d="M{bx:.1f} {by - 34:.1f} h40 l-6 8 l6 8 h-40 Z" fill="{RED}"/>'
          f'<text x="{bx + 4:.1f}" y="{by - 21:.1f}" font-family="{JP}" font-size="11" font-weight="900" fill="#fff5f5">最多{maxc}</text></g>')
tx, ty = ridges[-1]
rt.append(f'<g transform="translate({tx:.1f} {ty - 4:.1f})"><line y1="0" y2="-12" stroke="#b08968"/>'
          f'<g filter="url(#glow)"><ellipse cy="-20" rx="7" ry="9" fill="{RED}"/><rect x="-4" y="-30" width="8" height="3" fill="{GOLD}"/><rect x="-4" y="-13" width="8" height="3" fill="{GOLD}"/>'
          '<animateTransform attributeName="transform" type="rotate" values="-6;6;-6" dur="2.4s" repeatCount="indefinite"/></g>'
          f'<text x="-12" y="-36" text-anchor="end" font-family="{JP}" font-size="12" font-weight="900" fill="{GOLD}">今週</text></g>')
rt.append(f'<text x="{RW - 24}" y="{RH - 16}" text-anchor="end" font-family="{JP}" font-size="13" fill="#8d7b6a">一軒＝一週間 ・ 高さ＝貢献数</text>')
rt.append(f'<text x="24" y="{RH - 16}" font-family="{JP}" font-size="13" fill="#8d7b6a">直近一年 ・ {cal_year["totalContributions"]:,} 貢献</text>')
path = f'M{ridges[0][0]:.1f} {ridges[0][1]:.1f}' + ''.join(
    f' Q{(a[0] + b[0]) / 2:.1f} {min(a[1], b[1]) - 16 - abs(a[1] - b[1]) * .3:.1f} {b[0]:.1f} {b[1]:.1f}' for a, b in zip(ridges, ridges[1:]))
k = .42
rt.append(f'<g><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.02;.97;1" dur="26s" repeatCount="indefinite"/>'
          f'<animateMotion dur="26s" repeatCount="indefinite" path="{path}"/>'
          + ''.join(f'<line x1="{-22 - j * 6}" y1="{-10 - j * 7}" x2="{-34 - j * 6}" y2="{-10 - j * 7}" stroke="{CREAM}" stroke-width="1.4" stroke-linecap="round" opacity="{.6 - j * .15:.2f}"/>' for j in range(3)) +
          f'<g transform="translate({-SPRITE_W * k / 2:.1f} {-SPRITE_H * k:.1f}) scale({k})"><use href="#ninja"/></g></g>')
rt += ['</g>', f'<rect x="1" y="1" width="{RW - 2}" height="{RH - 2}" rx="18" fill="none" stroke="{ORANGE}" stroke-opacity=".4" stroke-width="2"/>', '</svg>']
write('rooftops.svg', rt)

print(f'rank {RANK} ({TOTAL_ALL} all-time), streak {cur} (longest {longest}), active30 {active30}, missions {[r["name"] for r in picked]}')
