"""SLIME.EXE banner (1200x420, 24s loop): Catouis is reborn as a cat-slime in the world of code.

0-4.0s    3 AM: Catouis has fallen asleep on the keyboard; the screen glitches and a white light swallows the room
3.9-5.9   white: "ĐANG CHUYỂN SINH…" with a loading bar
5.5-9.6   a lavender drop falls into a glowing dusk meadow, bounces, pops out cat ears, opens its eyes: "Ơ… MÌNH THÀNH SLIME RỒI?"
9.6-13.2  a system window types the new status (race SLIME CODE, real level, unique skill VIBE CODING)
13.0-17.1 Commit Crystals appear and get absorbed one by one (counter climbs to the real contribution total);
          magic circle, LV UP!, and the slime evolves into its real form (crescent clip / orbiting stars)
17.2-23.4 title: CATOUIS with glowing runes, tagline, form, level and crystals from real data; fade to black
"""
import math
import random

from beast_banner import anim, anim_tf, cut, show, typed
from slime_kit import (CAT_PAL, CYAN, EDGE, GLASS_DEFS, GOLD, INK, LAV, LAV_L, MEADOW, MEADOW_D, MEADOW_L, MUTED, OUTL, PINK,
                       SLIME_PAL, STAGE_NAMES, TEAL, TEAL_L, Canvas, _n, catback_canvas, crystal, drop_canvas, eyes_canvas,
                       magic_circle, orbit_stars, ptext, rune_path, runes, sky_grad, slime_canvas, star4, stepped, text_width, win)

T = 24.0
W, H = 1200, 420
SX, SY, S = 880, 372, 7            # slime base centre and pixel size
SLX, SLY = SX - 15 * S, SY - 26 * S


def on_from(t):
    """Hard switch on at t and stay on until the loop ends."""
    return anim('opacity', [(t - .001, 0), (t, 1)])


def disc(a):
    """Make an <animate>/<animateTransform> discrete."""
    return a.replace('/>', ' calcMode="discrete"/>')


def ease(a, spline='.4 0 1 1'):
    """Apply one key spline to every segment of a values/keyTimes animation."""
    n = a.split('keyTimes="')[1].split('"')[0].count(';')
    return a.replace('/>', f' calcMode="spline" keySplines="{";".join([spline] * n)}"/>')


def island(x, y, s):
    cv = Canvas(30, 16)
    cv.ellipse(15, 4, 14, 3.6, 'g')
    cv.tri([(2, 5), (28, 5), (15, 15.6)], 'r')
    cv.ellipse(15, 3, 13, 2.2, 'G')
    cv.outline('k')
    cv.recolor('r', 'R', lambda px, py: px > 16)
    for px, py in ((8, 2), (12, 1), (20, 2)):
        cv.put(px, py, 'f')
    pal = {'g': MEADOW, 'G': MEADOW_L, 'r': '#9c7bb8', 'R': '#7a5aa0', 'k': OUTL, 'f': PINK}
    fall = (f'<rect x="{_n(x + 21 * s)}" y="{_n(y + 6 * s)}" width="{_n(2 * s)}" height="{_n(30 * s)}" fill="{CYAN}" opacity=".55"/>'
            f'<rect x="{_n(x + 21.5 * s)}" y="{_n(y + 6 * s)}" width="{_n(s)}" height="{_n(30 * s)}" fill="#fff" opacity=".6">'
            '<animate attributeName="opacity" values=".2;.7;.2" dur="1.2s" repeatCount="indefinite"/></rect>')
    return fall + cv.svg(pal, s, x, y)


def render(d):
    rnd = random.Random(2028)
    total, level, stage = d['total'], d['level'], d['stage']
    sname = STAGE_NAMES[stage - 1]
    o = []
    add = o.append
    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">')
    add('<title id="t">CATOUIS — SLIME.EXE: chuyển sinh vào thế giới code</title>')
    add('<desc id="d">Animated pixel banner: at 3 AM Catouis falls asleep on the keyboard, the screen glitches and a white light appears. '
        'Catouis is reborn as a lavender cat-slime with a code mark in a glowing meadow; a system window shows the new status '
        f'(Slime Code, level {level}, unique skill Vibe Coding); the slime absorbs {total} Commit Crystals, levels up and evolves into {sname.title()}.</desc>')
    add(f'''<defs>{GLASS_DEFS}{sky_grad("dusk", (("#241a52", 0), ("#4f3ca6", .3), ("#a86bc0", .52), ("#f2a0b8", .64), ("#ffd1a8", .74)))}
<linearGradient id="logo" gradientUnits="userSpaceOnUse" x1="60" y1="0" x2="530" y2="0"><stop stop-color="{LAV_L}"/><stop offset=".55" stop-color="{PINK}"/><stop offset="1" stop-color="{GOLD}"/></linearGradient>
<linearGradient id="shine" x1="0" x2="1"><stop offset=".35" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset=".65" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="pillar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<radialGradient id="aura"><stop stop-color="{TEAL_L}" stop-opacity=".9"/><stop offset=".55" stop-color="{LAV}" stop-opacity=".35"/><stop offset="1" stop-color="{LAV}" stop-opacity="0"/></radialGradient>
<radialGradient id="moonglow"><stop offset=".45" stop-color="#fff3e0" stop-opacity=".5"/><stop offset="1" stop-color="#fff3e0" stop-opacity="0"/></radialGradient>
<radialGradient id="screenglow"><stop stop-color="#66d9e8" stop-opacity=".35"/><stop offset="1" stop-color="#66d9e8" stop-opacity="0"/></radialGradient>
<clipPath id="frame"><path d="{stepped(0, 0, W, H, 8)}"/></clipPath>
<clipPath id="screen"><rect x="442" y="102" width="316" height="160"/></clipPath>
<clipPath id="logoclip">{ptext("CATOUIS", 60, 84, 12, "#000")}</clipPath>
</defs>''')
    add('<g clip-path="url(#frame)">')

    # ============================================================ meadow (base layer)
    add(f'<rect width="{W}" height="{H}" fill="url(#dusk)"/>')
    for _ in range(46):
        sx_, sy_ = rnd.randint(0, W), rnd.randint(6, 200)
        sz = rnd.choice((2, 2, 3, 4))
        add(f'<rect x="{sx_}" y="{sy_}" width="{sz}" height="{sz}" fill="#fff"><animate attributeName="opacity" values="1;.2;1" '
            f'dur="{rnd.uniform(1.6, 3.6):.2f}s" begin="{rnd.uniform(0, 2):.2f}s" repeatCount="indefinite"/></rect>')
    moon = Canvas(20, 20)
    moon.ellipse(10, 10, 9, 9, 'm')
    for cx_, cy_, r_ in ((7, 7, 2), (13, 12, 2.6), (6, 14, 1.4)):
        moon.ellipse(cx_, cy_, r_, r_, 'c')
    add(f'<circle cx="1090" cy="72" r="80" fill="url(#moonglow)"/>' + moon.svg({'m': '#fff3e0', 'c': '#ffe3c2'}, 4, 1050, 32))
    add('<g>' + island(610, 56, 4) + anim_tf('translate', [(0, '0 0'), (6, '0 -8'), (12, '0 0'), (18, '0 -8'), (24, '0 0')]) + '</g>')
    add('<g>' + island(1110, 178, 2) + anim_tf('translate', [(0, '0 -4'), (8, '0 4'), (16, '0 -4'), (24, '0 -4')]) + '</g>')
    far = 'M0 262' + ''.join(f'H{x}V{y}' for x, y in ((70, 246), (150, 232), (230, 244), (320, 226), (420, 240), (500, 222), (590, 238), (680, 220),
                                                        (760, 236), (850, 224), (950, 240), (1040, 228), (1130, 244), (1200, 236))) + 'V310H0Z'
    near = 'M0 292' + ''.join(f'H{x}V{y}' for x, y in ((110, 280), (210, 288), (300, 272), (420, 286), (520, 276), (640, 290), (760, 278),
                                                         (880, 288), (990, 274), (1100, 286), (1200, 280))) + 'V320H0Z'
    add(f'<path d="{far}" fill="#5a47a8" opacity=".75"/><path d="{near}" fill="#4b3a8f"/>')
    add(f'<rect y="300" width="{W}" height="{H - 300}" fill="{MEADOW}"/><rect y="300" width="{W}" height="5" fill="{MEADOW_L}"/>')
    for _ in range(60):
        add(f'<rect x="{rnd.randint(0, W)}" y="{rnd.randint(312, 412)}" width="6" height="3" fill="{MEADOW_D}" opacity=".5"/>')
    for _ in range(26):   # glowing flowers
        fx, fy = rnd.randint(10, W - 10), rnd.randint(316, 408)
        if abs(fx - SX) < 120 and fy < 392:
            continue
        c = rnd.choice((PINK, GOLD, CYAN, '#ffffff', LAV_L))
        add(f'<rect x="{fx + 2}" y="{fy + 4}" width="2" height="6" fill="{MEADOW_D}"/><rect x="{fx}" y="{fy}" width="6" height="5" fill="{c}"/>'
            f'<rect x="{fx + 2}" y="{fy + 1}" width="2" height="2" fill="#fff" opacity=".8"/>')
    for gx, gy, gs in ((470, 392, 2), (180, 384, 2), (1150, 336, 3), (620, 384, 2), (420, 318, 2)):
        add(crystal(gs, gx, gy, ' opacity=".9"'))
    for i in range(14):   # fireflies
        fx, fy = rnd.randint(20, W - 20), rnd.randint(150, 400)
        dx, dy = rnd.randint(-40, 40), rnd.randint(-30, 10)
        add(f'<g><rect x="{fx}" y="{fy}" width="4" height="4" fill="{rnd.choice((GOLD, TEAL_L, "#fff"))}" filter="url(#soft)"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;{dx} {dy};0 0" dur="{rnd.uniform(4, 8):.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;0" dur="{rnd.uniform(2, 4):.1f}s" repeatCount="indefinite"/></g>')

    # ============================================================ the slime and everything around it
    add(f'<g opacity="0">{magic_circle(SX, SY + 2, 170, TEAL, dur=16)}{anim("opacity", [(13.3, 0), (13.8, 1)])}</g>')
    add(f'<ellipse cx="{SX}" cy="{SY - 80}" rx="190" ry="170" fill="url(#aura)" opacity="0">{anim("opacity", [(13.6, 0), (15.6, .9), (16.4, .55)])}</ellipse>')
    add(f'<ellipse cx="{SX}" cy="{SY + 2}" rx="96" ry="10" fill="{OUTL}" opacity="0">{anim("opacity", [(6.39, 0), (6.4, .3)])}</ellipse>')

    absorb = [13.85 + i * .3 for i in range(6)]
    scale_pts = [(6.39, '1 1'), (6.4, '1.35 0.62'), (6.55, '0.86 1.18'), (6.7, '1.05 0.95'), (6.8, '0.94 1.08'), (6.95, '1 1'),
                 (7.2, '1.22 0.8'), (7.32, '0.95 1.06'), (7.42, '1 1'), (7.74, '1.1 0.9'), (7.86, '1 1'),
                 (8.1, '1.18 0.86'), (8.22, '0.92 1.1'), (8.34, '1 1')]
    for t in absorb:
        scale_pts += [(t + .27, '1 1'), (t + .33, '1.1 0.92'), (t + .45, '1 1')]
    scale_pts += [(15.7, '1 1'), (15.78, '1.16 0.86'), (15.95, '0.9 1.12'), (16.1, '1 1')]
    hop_pts = [(6.7, '0 0'), (6.95, '0 -46'), (7.2, '0 0'), (7.42, '0 0'), (7.58, '0 -18'), (7.74, '0 0'),
               (15.78, '0 0'), (15.95, '0 -34'), (16.12, '0 0')]
    white = slime_canvas(stage)
    white.px = {p: 'W' for p in white.px}
    eyes_closed_vis = [(6.39, 0), (6.4, 1), (8.55, 1), (8.551, 0), (10.8, 0), (10.801, 1), (10.95, 1), (10.951, 0),
                       (14.6, 0), (14.601, 1), (14.75, 1), (14.751, 0), (19.6, 0), (19.601, 1), (19.75, 1), (19.751, 0)]
    eyes_open_vis = [(8.55, 0), (8.551, 1)] + [(t, 1 - v) for t, v in eyes_closed_vis[4:]]
    body = (f'<g>{slime_canvas(1, ears=False).svg(SLIME_PAL, S, SLX, SLY)}{cut(6.4, 8.1)}</g>'
            f'<g>{slime_canvas(1).svg(SLIME_PAL, S, SLX, SLY)}{cut(8.1, 16.0) if stage > 1 else on_from(8.1)}</g>')
    if stage > 1:
        body += f'<g>{slime_canvas(stage).svg(SLIME_PAL, S, SLX, SLY)}{on_from(16.0)}</g>'
    body += (f'<g opacity="0">{eyes_canvas("closed").svg(SLIME_PAL, S, SLX, SLY)}{disc(anim("opacity", eyes_closed_vis))}</g>'
             f'<g opacity="0">{eyes_canvas("open").svg(SLIME_PAL, S, SLX, SLY)}{disc(anim("opacity", eyes_open_vis))}</g>'
             f'<g opacity="0">{white.svg({"W": "#ffffff"}, S, SLX, SLY)}{anim("opacity", [(15.74, 0), (15.75, 1), (15.9, 1), (16.15, 0)])}</g>')
    add(f'<g transform="translate({SX} {SY})"><g>{anim_tf("translate", hop_pts)}<g>{anim_tf("scale", scale_pts)}'
        f'<g><animateTransform attributeName="transform" type="scale" values="1 1;1.03 .97;1 1" dur="2.2s" repeatCount="indefinite"/>'
        f'<g transform="translate({-SX} {-SY})">{body}</g></g></g></g></g>')
    if stage >= 3:
        add(f'<g opacity="0">{orbit_stars(SX, SY - 11 * S, 17 * S, 5 * S, S, back=False)}{anim("opacity", [(16.0, 0), (16.3, 1)])}</g>')

    # splash when the drop lands
    for i in range(7):
        a = math.pi * (1.1 + .8 * i / 6)
        ex, ey = SX + math.cos(a) * 120, SY - 40 + math.sin(a) * 80
        add(f'<rect x="-5" y="-5" width="10" height="10" fill="{LAV_L if i % 2 else LAV}" opacity="0">'
            f'{anim_tf("translate", [(6.4, f"{SX} {SY - 10}"), (6.85, f"{ex:.0f} {ey:.0f}"), (7.1, f"{ex:.0f} {ey + 30:.0f}")])}'
            f'{anim("opacity", [(6.39, 0), (6.4, 1), (6.9, 1), (7.1, 0)])}</rect>')
    # the falling drop
    dcv = drop_canvas()
    add(f'<g opacity="0">{dcv.svg(SLIME_PAL, S, SX - 7.5 * S, SY - 18 * S)}'
        f'<rect x="{SX - 3}" y="{SY - 18 * S - 120}" width="6" height="110" fill="#fff" opacity=".35"/>'
        f'{ease(anim_tf("translate", [(5.5, "0 -420"), (6.4, "0 0")]))}{cut(5.5, 6.4)}</g>')
    # ear pop sparkles
    for ex_, ey_ in ((SLX + 6 * S, SLY), (SLX + 23 * S, SLY)):
        add(f'<g opacity="0">{star4(ex_, ey_, 14, "#fff")}{anim("opacity", [(8.1, 0), (8.15, 1), (8.5, 0)])}</g>')
    # speech bubble
    msg = 'Ơ… MÌNH THÀNH SLIME RỒI?'
    bw = text_width(msg, 2.2) + 40
    add(f'<g opacity="0"><path d="{stepped(SX - bw / 2, 122, bw, 46, 4)}" fill="#fff" stroke="{OUTL}" stroke-width="4"/>'
        f'<path d="M{SX - 10} 166h20l-10 14z" fill="#fff" stroke="{OUTL}" stroke-width="4" stroke-linejoin="round"/>'
        f'<rect x="{SX - 12}" y="162" width="24" height="5" fill="#fff"/>'
        + ptext(msg, SX, 138, 2.2, OUTL, anchor='middle') + show(8.6, 9.6, .15, .2) + '</g>')

    # ============================================================ system window
    WX, WY, WW, WH = 50, 62, 590, 232
    lines = [('ĐÃ CHUYỂN SINH THÀNH CÔNG!', TEAL, 9.9), (f'CATOUIS → SLIME CODE · LV{level}', INK, 10.65),
             ('KỸ NĂNG ĐỘC NHẤT: VIBE CODING', GOLD, 11.45), ('NHIỆM VỤ: HẤP THỤ TINH THỂ COMMIT!', PINK, 12.25)]
    sw = [win(WX, WY, WW, WH, title='◆ HỆ THỐNG')]
    for i, (text, col, t0) in enumerate(lines):
        sw.append(typed(text, WX + 34, WY + 40 + i * 46, 2.4, t0, 13.3, f'sys{i}', fill=col, cps=40))
    add(f'<g transform="translate({WX + WW / 2} {WY + WH / 2})"><g>{anim_tf("scale", [(9.6, "1 0.04"), (9.82, "1 1"), (13.3, "1 1"), (13.45, "1 0.04")])}'
        f'<g transform="translate({-WX - WW / 2} {-WY - WH / 2})">{"".join(sw)}</g></g>{cut(9.6, 13.45)}</g>')

    # ============================================================ commit crystals + counter
    spots = [(630, 214), (700, 116), (812, 92), (956, 96), (1076, 140), (1112, 252)]
    for i, ((px, py), t) in enumerate(zip(spots, absorb)):
        tx, ty = SX, SY - 90
        add(f'<g opacity="0">{anim_tf("translate", [(13.3, f"{px} {py}"), (t, f"{px} {py}"), (t + .28, f"{tx} {ty}")])}'
            f'<g>{anim_tf("scale", [(13.3 + i * .05, "0"), (13.45 + i * .05, "1.25"), (13.55 + i * .05, "1"), (t, "1"), (t + .28, "0.3")])}'
            f'<g><animateTransform attributeName="transform" type="translate" values="0 -5;0 5;0 -5" dur="{1.4 + i * .1:.1f}s" repeatCount="indefinite"/>'
            f'<ellipse rx="22" ry="26" fill="{CYAN}" opacity=".25" filter="url(#soft)"/>{crystal(4, -18, -28)}</g></g>'
            f'{anim("opacity", [(13.3 + i * .05, 0), (13.35 + i * .05, 1), (t + .24, 1), (t + .28, 0)])}</g>')
        add(f'<g opacity="0">{star4(tx, ty, 26, "#fff")}{anim("opacity", [(t + .27, 0), (t + .3, 1), (t + .5, 0)])}</g>')
    add(f'<g opacity="0">{win(60, 120, 400, 112)}'
        + ptext('TINH THỂ COMMIT', 92, 144, 2.2, MUTED))
    steps = [0] + [round(total * (i + 1) / 6) for i in range(6)]
    for i, v in enumerate(steps):
        t_on = 13.45 if i == 0 else absorb[i - 1] + .3
        t_off = absorb[i] + .3 if i < 6 else 17.0
        add(f'<g opacity="0">{ptext(f"+{v}", 92, 172, 5, GOLD, shadow=OUTL)}{disc(anim("opacity", [(t_on - .001, 0), (t_on, 1), (t_off, 1), (t_off + .001, 0)]))}</g>')
    add(show(13.45, 16.8, .2, .3) + '</g>')

    # ============================================================ LV UP + evolution
    add(f'<rect x="{SX - 90}" y="0" width="180" height="{SY}" fill="url(#pillar)" opacity="0">{anim("opacity", [(15.6, 0), (15.8, .95), (16.6, 0)])}</rect>')
    for i in range(8):
        a = 2 * math.pi * i / 8
        ex, ey = SX + math.cos(a) * 170, SY - 100 + math.sin(a) * 120
        add(f'<g opacity="0">{star4(0, 0, 12, GOLD if i % 2 else "#fff")}{anim_tf("translate", [(15.8, f"{SX} {SY - 100}"), (16.5, f"{ex:.0f} {ey:.0f}")])}'
            f'{anim("opacity", [(15.79, 0), (15.8, 1), (16.3, 1), (16.6, 0)])}</g>')
    add(f'<g transform="translate({SX} 112)"><g>{anim_tf("scale", [(15.8, "0"), (15.95, "1.3"), (16.05, "1")])}'
        f'{ptext("LV UP!", 0, -21, 6, GOLD, anchor="middle", shadow=OUTL)}</g>{show(15.8, 16.9, .05, .25)}</g>')
    evo = f'TIẾN HOÁ → {sname}' if stage > 1 else f'LV{level} · {sname}'
    ew = text_width(evo, 2.2) + 36
    add(f'<g opacity="0">{win(SX - ew / 2, 152, ew, 40, glow=False, u=3)}{ptext(evo, SX, 165, 2.2, TEAL_L, anchor="middle")}{show(16.15, 17.0, .15, .2)}</g>')

    # ============================================================ title
    tl = [ptext('✦ CHUYỂN SINH VÀO THẾ GIỚI CODE ✦', 62, 50, 2.5, TEAL_L, shadow=OUTL)]
    tl.append(f'<g>{ptext("CATOUIS", 60, 84, 12, "url(#logo)", shadow=OUTL)}{anim_tf("translate", [(17.25, "0 -40"), (17.6, "0 6"), (17.75, "0 0")])}</g>')
    tl.append(f'<g clip-path="url(#logoclip)"><rect x="0" y="80" width="200" height="90" fill="url(#shine)">'
              f'{anim("x", [(17.9, -220), (18.7, 560), (21.0, -220), (21.8, 560)])}</rect></g>')
    rs = runes(21, 'title-runes')
    for i, px in enumerate(rs):
        tl.append(f'<path d="{rune_path(px, 62 + i * 22, 180, 4)}" fill="{TEAL}" opacity=".3">'
                  f'<animate attributeName="opacity" values=".3;1;.3" dur="2.4s" begin="{i * .11:.2f}s" repeatCount="indefinite"/></path>')
    tl.append(win(52, 222, 528, 82, glow=False, u=3))
    tl.append(ptext('SLIME CODE · VIBE CODING CÙNG AI', 316, 240, 2.4, INK, anchor='middle'))
    tl.append(ptext(f'{sname} · LV{level} · {total} TINH THỂ COMMIT', 316, 272, 1.8, TEAL, anchor='middle'))
    tl.append(f'<g>{ptext("▸ HÀNH TRÌNH TIẾP TỤC…", 62, 340, 2, "#ffffff", shadow=OUTL)}'
              '<animate attributeName="opacity" values="1;0" dur=".9s" repeatCount="indefinite" calcMode="discrete"/></g>')
    add(f'<g opacity="0">{"".join(tl)}{show(17.25, 23.3, .3, .2)}</g>')

    # ============================================================ intro room (covers everything until the light)
    room = [f'<rect width="{W}" height="{H}" fill="#1c1740"/>']
    room += [f'<rect x="{x}" y="0" width="22" height="300" fill="#211b4a"/>' for x in range(0, W, 44)]
    room.append(f'<rect x="70" y="56" width="190" height="170" fill="#3b3170"/><rect x="80" y="66" width="170" height="150" fill="#0e0b26"/>')
    for _ in range(14):
        room.append(f'<rect x="{rnd.randint(84, 244)}" y="{rnd.randint(70, 206)}" width="3" height="3" fill="#fff" opacity=".8"/>')
    room.append(moon.svg({'m': '#fff3e0', 'c': '#ffe3c2'}, 2.2, 190, 84))
    room.append('<rect x="162" y="66" width="6" height="150" fill="#3b3170"/><rect x="80" y="138" width="170" height="6" fill="#3b3170"/>')
    room.append(f'<path d="M62 50h40v190h-24z" fill="#6a55b5"/><path d="M268 50h-40v190h24z" fill="#6a55b5"/><rect x="56" y="44" width="218" height="8" fill="#2a2257"/>')
    room.append(f'<circle cx="600" cy="190" r="300" fill="url(#screenglow)"/>')
    room.append(f'<rect y="300" width="{W}" height="18" fill="#9c6b3f"/><rect y="300" width="{W}" height="4" fill="#b9854f"/><rect y="318" width="{W}" height="102" fill="#5c3d22"/>')
    # monitor
    room.append(f'<rect x="585" y="286" width="30" height="16" fill="#2a2550"/><rect x="552" y="296" width="96" height="8" fill="#2a2550"/>'
                f'<path d="{stepped(430, 90, 340, 200, 8)}" fill="#2a2550"/><path d="{stepped(436, 96, 328, 188, 6)}" fill="#141233"/>')
    code = ['<g clip-path="url(#screen)"><rect x="442" y="102" width="316" height="160" fill="#0f1630"/><g>']
    for li in range(26):
        x0 = 454 + rnd.choice((0, 0, 16, 32, 48))
        y0 = 112 + li * 12
        for _ in range(rnd.randint(1, 3)):
            wseg = rnd.randint(16, 70)
            if x0 + wseg > 744:
                break
            code.append(f'<rect x="{x0}" y="{y0}" width="{wseg}" height="5" fill="{rnd.choice((LAV, TEAL, PINK, GOLD, "#74c0fc", "#868e96"))}"/>')
            x0 += wseg + 8
    code.append('<animateTransform attributeName="transform" type="translate" values="0 0;0 -156" dur="7s" repeatCount="indefinite"/></g>')
    code.append(f'<g opacity="0"><rect x="442" y="102" width="316" height="160" fill="#c92a2a"/>'
                + ptext('LỖI HỆ THỐNG', 600, 150, 3.5, '#fff', anchor='middle') + ptext('!!!!!!!!!!!!', 600, 196, 3, '#ffc9c9', anchor='middle')
                + disc(anim('opacity', [(2.5, 0), (2.55, 1), (2.65, 0), (2.75, 1), (2.85, 0), (2.9, 1), (3.0, 0), (3.05, 1), (3.4, 1)])) + '</g>')
    code.append(f'<g opacity="0"><rect x="442" y="102" width="316" height="160" fill="#fff"/>{anim("opacity", [(3.05, 0), (3.3, 1)])}</g></g>')
    room += code
    # clock, books, mug
    room.append(f'<path d="{stepped(296, 262, 98, 40, 4)}" fill="#2b2540"/><rect x="304" y="270" width="82" height="24" fill="#120f24"/>'
                + ptext('03', 314, 275, 2, '#ff6b6b') + ptext('00', 352, 275, 2, '#ff6b6b')
                + f'<g>{ptext(":", 342, 275, 2, "#ff6b6b")}<animate attributeName="opacity" values="1;0" dur="1s" repeatCount="indefinite" calcMode="discrete"/></g>')
    for i, (bc, bw_) in enumerate((('#e8590c', 70), ('#4dabf7', 62), ('#b197fc', 74))):
        room.append(f'<rect x="{180 + (i % 2) * 6}" y="{288 - i * 12}" width="{bw_}" height="12" fill="{bc}"/><rect x="{180 + (i % 2) * 6}" y="{288 - i * 12}" width="{bw_}" height="3" fill="#fff" opacity=".3"/>')
    room.append(f'<rect x="808" y="262" width="34" height="40" fill="#f1f3f5"/><rect x="842" y="270" width="10" height="20" fill="none" stroke="#f1f3f5" stroke-width="5"/>'
                f'<rect x="808" y="262" width="34" height="6" fill="#6b3f2a"/>')
    for i in range(3):
        room.append(f'<rect x="{814 + i * 9}" y="240" width="4" height="12" fill="#fff" opacity="0">'
                    f'<animate attributeName="opacity" values="0;.6;0" dur="2s" begin="{i * .6:.1f}s" repeatCount="indefinite"/>'
                    f'<animateTransform attributeName="transform" type="translate" values="0 6;0 -14" dur="2s" begin="{i * .6:.1f}s" repeatCount="indefinite"/></rect>')
    # the sleepy cat, seen from behind, head resting on the keyboard
    room.append(f'<rect x="498" y="296" width="204" height="12" fill="#343a40"/><rect x="504" y="298" width="192" height="6" fill="#495057"/>')
    room.append(f'<g transform="rotate(-7 600 420)">{catback_canvas().svg(CAT_PAL, 6, 516, 270)}</g>')
    for i in range(3):
        room.append(f'<g opacity="0">{ptext("Z", 0, 0, 3 + i * .6, LAV_L)}'
                    f'<animateTransform attributeName="transform" type="translate" values="668 262;706 196" dur="2.1s" begin="{i * .7:.1f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0;1;0" dur="2.1s" begin="{i * .7:.1f}s" repeatCount="indefinite"/></g>')
    jitter = disc(anim_tf('translate', [(2.6, '0 0'), (2.65, '-8 0'), (2.72, '6 2'), (2.8, '-4 -2'), (2.9, '9 0'), (2.98, '-6 1'), (3.06, '3 0'), (3.12, '0 0')]))
    add(f'<g><g>{"".join(room)}{jitter}</g>{cut(0, 4.0)}</g>')
    # glitch bars over the whole banner
    for i in range(9):
        gy, gh = rnd.randint(20, 400), rnd.choice((6, 10, 16, 24))
        col = rnd.choice(('#ff6bcb', '#66d9e8', '#ffffff', '#b197fc'))
        t0 = 2.55 + rnd.uniform(0, .6)
        add(f'<rect x="{rnd.randint(-200, 600)}" y="{gy}" width="{rnd.randint(200, 900)}" height="{gh}" fill="{col}" opacity="0">'
            + disc(anim('opacity', [(t0, 0), (t0 + .001, .75), (t0 + .08, 0), (t0 + .16, .6), (t0 + .2, 0)])) + '</rect>')
    # the light swallows the room, then the loading screen
    add(f'<circle cx="600" cy="182" r="0" fill="#fff">{ease(anim("r", [(3.1, 0), (3.92, 900)]), ".5 0 1 1")}{cut(3.1, 4.05)}</circle>')
    load = [f'<rect width="{W}" height="{H}" fill="#fff"/>', ptext('ĐANG CHUYỂN SINH…', 600, 160, 4, OUTL, anchor='middle')]
    load.append(f'<rect x="400" y="214" width="400" height="22" fill="{OUTL}"/><rect x="404" y="218" width="392" height="14" fill="#e5dbff"/>')
    load.append(f'<rect x="404" y="218" width="0" height="14" fill="{LAV}">'
                + disc(anim('width', [(3.95, 0), (4.15, 60), (4.35, 130), (4.5, 150), (4.7, 250), (4.85, 330), (5.0, 392)])) + '</rect>')
    load.append(ptext('ĐANG NẠP LINH HỒN VÀO CƠ THỂ MỚI…', 600, 258, 2, MUTED, anchor='middle'))
    add(f'<g opacity="0">{"".join(load)}{anim("opacity", [(3.88, 0), (3.9, 1), (5.25, 1), (5.9, 0)])}</g>')

    # fade from / to black around the loop point
    add(f'<rect width="{W}" height="{H}" fill="#000">{anim("opacity", [(0, 1), (.45, 0), (23.4, 0), (24, 1)])}</rect>')
    add('</g></svg>')
    return ''.join(o)
