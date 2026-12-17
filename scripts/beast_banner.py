"""BYTE BEASTS banner (1200x420, 24s loop), an original pixel monster-RPG scene.

0-4.6s   overworld: Catouis and the partner fox walk through the tall grass behind the house; the grass rustles, "!"
4.6-5.6  flash + pixel blinds transition into the code world
5.6-14.3 side-view battle: BUG #42 blocks the way -> command terminal (COMMIT / REFACTOR / ASK AI / RUN TEST)
         -> RUN TEST volley drains the bug's HP -> Catouis throws a floppy Save Disk, the bug is saved -> +EXP
14.3-23  title: CATOUIS logo drops in over the overworld, tagline, level and EXP from real contribution data
"""
import random

from beast_kit import (BLUE, BOX, DIRT, DIRT_D, EDGE, GOLD, GRASS, GRASS_D, GRASS_DD, GRASS_L, NEON, NIGHT, ORANGE, PARTNER_NAMES,
                       RED, SKY_BOT, SKY_TOP, TEXT, _n, bar, bug, cloud, disk, grass_tuft, partner, partner_size, pbox, ptext,
                       stepped, text_width, trainer)

T = 24.0
W, H = 1200, 420


def track(pts):
    if pts[0][0] > 0:
        pts = [(0, pts[0][1])] + pts
    if pts[-1][0] < T:
        pts = pts + [(T, pts[-1][1])]
    return ';'.join(str(v) for _, v in pts), ';'.join(f'{t / T:.4f}' for t, _ in pts)


def anim(attr, pts, extra=''):
    v, k = track(pts)
    return f'<animate attributeName="{attr}" dur="{T}s" repeatCount="indefinite" values="{v}" keyTimes="{k}"{extra}/>'


def anim_tf(kind, pts, additive=False):
    v, k = track(pts)
    add = ' additive="sum"' if additive else ''
    return f'<animateTransform attributeName="transform" type="{kind}" dur="{T}s" repeatCount="indefinite" values="{v}" keyTimes="{k}"{add}/>'


def show(t_in, t_out, d_in=.25, d_out=.25):
    return anim('opacity', [(t_in, 0), (t_in + d_in, 1), (t_out, 1), (t_out + d_out, 0)])


def cut(t_in, t_out):
    """Hard on/off (no fade)."""
    return anim('opacity', [(t_in - .001, 0), (t_in, 1), (t_out, 1), (t_out + .001, 0)])


def typed(text, x, y, size, t_in, t_out, cid, fill=TEXT, cps=26):
    """Typewriter reveal: a clip rect grows one character at a time."""
    widths, acc = [0], 0
    from beast_kit import _glyph
    for ch in text.upper():
        acc += (_glyph(ch)[1] + 1) * size
        widths.append(acc)
    pts = [(t_in - .001, 0)]
    for i, w_ in enumerate(widths[1:], 1):
        pts.append((min(t_in + i / cps, t_out - .05), w_))
    pts += [(t_out, widths[-1]), (t_out + .001, 0)]
    v, k = track(pts)
    clip = (f'<clipPath id="{cid}"><rect x="{_n(x - 2)}" y="{_n(y - 6 * size)}" height="{_n(16 * size)}" width="0">'
            f'<animate attributeName="width" dur="{T}s" repeatCount="indefinite" values="{v}" keyTimes="{k}" calcMode="discrete"/></rect></clipPath>')
    return clip + f'<g clip-path="url(#{cid})">{ptext(text, x, y, size, fill)}</g>'


def render(d):
    rnd = random.Random(2027)
    total, level, stage = d['total'], d['level'], d['stage']
    pname = PARTNER_NAMES[stage - 1]
    o = []
    add = o.append
    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">')
    add('<title id="t">CATOUIS — BYTE BEASTS trainer</title>')
    add(f'<desc id="d">Animated pixel banner: Catouis, a lavender cat trainer, walks through tall grass with the partner {pname.title()}; '
        f'a bug jumps out, the partner uses RUN TEST, Catouis saves the bug on a floppy disk and gains {total} EXP. Level {level}.</desc>')
    add(f'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{SKY_TOP}"/><stop offset="1" stop-color="{SKY_BOT}"/></linearGradient>
<linearGradient id="cyber" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#120f24"/><stop offset=".6" stop-color="#2a1f52"/><stop offset="1" stop-color="#3d2a6e"/></linearGradient>
<linearGradient id="shine" x1="0" x2="1"><stop offset=".35" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset=".65" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="frame"><path d="{stepped(0, 0, W, H, 8)}"/></clipPath>
<clipPath id="logoclip">{ptext("CATOUIS", 60, 104, 12, "#000")}</clipPath>
</defs>''')
    add('<g clip-path="url(#frame)">')

    # ================================================================ overworld (base layer, always present)
    add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    for cx, cy, s, dur in ((80, 40, 5, 70), (420, 70, 4, 90), (760, 30, 5, 80), (1040, 80, 4, 100)):
        add(f'<g>{cloud(cx, cy, s)}<animateTransform attributeName="transform" type="translate" values="0 0;-1300 0" dur="{dur}s" repeatCount="indefinite"/></g>'
            f'<g>{cloud(cx + 1300, cy, s)}<animateTransform attributeName="transform" type="translate" values="0 0;-1300 0" dur="{dur}s" repeatCount="indefinite"/></g>')
    # far hills (stepped)
    hills = 'M0 232' + ''.join(f'H{x}V{y}' for x, y in ((90, 214), (180, 200), (260, 190), (340, 204), (430, 186), (520, 176), (600, 192),
                                                            (700, 180), (790, 168), (880, 184), (980, 172), (1080, 190), (1200, 182))) + 'V260H0Z'
    add(f'<path d="{hills}" fill="#8fd18f"/>')
    # tree line
    for i in range(26):
        tx, ty = i * 48 - 10 + rnd.randint(-6, 6), 222 + rnd.randint(-6, 6)
        add(f'<rect x="{tx + 18}" y="{ty + 22}" width="10" height="16" fill="#7a4e2d"/>'
            f'<path d="{stepped(tx, ty - 8, 46, 34, 8)}" fill="{GRASS_DD}"/><path d="{stepped(tx + 6, ty - 4, 30, 20, 6)}" fill="{GRASS_D}"/>')
    # field + path
    add(f'<rect y="246" width="{W}" height="{H - 246}" fill="{GRASS}"/>')
    for i in range(70):  # little grass speckles
        add(f'<rect x="{rnd.randint(0, W)}" y="{rnd.randint(252, 410)}" width="6" height="3" fill="{GRASS_L}" opacity=".7"/>')
    add(f'<rect y="318" width="{W}" height="36" fill="{DIRT}"/><rect y="318" width="{W}" height="4" fill="{DIRT_D}"/>'
        f'<rect y="350" width="{W}" height="4" fill="{DIRT_D}"/>')
    for i in range(30):
        add(f'<rect x="{rnd.randint(0, W)}" y="{rnd.randint(326, 344)}" width="4" height="4" fill="{DIRT_D}" opacity=".6"/>')
    # tall grass patches (static) — avoid the title area on the left top
    for gx, gy in [(40, 268), (140, 280), (260, 262), (360, 286), (560, 266), (820, 262), (900, 284), (1000, 266), (1120, 280),
                   (60, 372), (200, 384), (330, 366), (480, 380), (620, 368), (760, 384), (880, 370), (1010, 382), (1140, 368)]:
        add(grass_tuft(gx, gy, 4))
    # the rustling patch where the bug hides
    add('<g transform="translate(646 286)">'
        + ''.join(grass_tuft(dx, dy, 4, '#2f8a3b', '#1f5e2a') for dx, dy in ((0, 0), (26, -6), (52, 2), (14, 14), (40, 12)))
        + anim_tf('translate', [(3.55, '0 0'), (3.65, '-4 0'), (3.75, '4 0'), (3.85, '-4 0'), (3.95, '4 0'), (4.05, '-3 0'), (4.15, '3 0'),
                                (4.25, '-3 0'), (4.35, '3 0'), (4.45, '0 0')], additive=True) + '</g>')
    # location sign (slides in at the start)
    add('<g>' + pbox(20, 18, 330, 52) + ptext('BỤI CỎ SAU NHÀ', 40, 36, 3, TEXT)
        + anim_tf('translate', [(0, '0 -90'), (.4, '0 0'), (3.6, '0 0'), (4.0, '0 -90')]) + '</g>')

    # walkers (0-4.6s)
    pw, ph = partner_size(stage, 4)
    walk = anim_tf('translate', [(0, '-360 0'), (3.3, '0 0')])
    bob = '<animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur=".36s" repeatCount="indefinite"/>'
    add(f'<g>{cut(0, 4.6)}<g>{walk}'
        f'<g><g>{bob}{partner(stage, 4, 330, 348 - ph)}</g></g>'
        f'<g><g>{bob}{trainer(5, 470, 350 - 90)}</g></g>'
        '</g>'
        # "!" bubble
        f'<g opacity="0">{anim("opacity", [(3.7, 0), (3.72, 1), (4.6, 1), (4.62, 0)])}'
        f'{pbox(488, 196, 44, 52, inner=None)}{ptext("!", 508, 210, 4, RED)}</g></g>')

    # ================================================================ battle overlay (5.25 - 14.3)
    b = [f'<g opacity="0">{cut(5.25, 14.3)}', f'<rect width="{W}" height="{H}" fill="url(#cyber)"/>']
    for i in range(60):  # stars / bits
        b.append(f'<rect x="{rnd.randint(0, W)}" y="{rnd.randint(0, 230)}" width="3" height="3" fill="#b197fc" opacity="{rnd.choice([.3, .5, .8])}"/>')
    for i in range(10):  # floating 0/1 bits
        bx, by = rnd.randint(40, 1160), rnd.randint(40, 220)
        b.append(f'<g opacity=".35">{ptext(rnd.choice("01"), bx, by, 3, "#9775fa")}'
                 f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -30;0 0" dur="{rnd.uniform(3, 6):.1f}s" repeatCount="indefinite"/></g>')
    # neon grid floor
    hz = 258
    b.append(f'<rect y="{hz}" width="{W}" height="{H - hz}" fill="#1a1433"/>')
    for k in range(1, 9):
        y = hz + 2.2 * k * k
        b.append(f'<path d="M0 {y:.0f}H{W}" stroke="#7950f2" stroke-width="2" opacity=".55"/>')
    for k in range(-14, 15):
        b.append(f'<path d="M{600 + k * 40} {hz}L{600 + k * 150} {H}" stroke="#7950f2" stroke-width="2" opacity=".45"/>')
    b.append(f'<path d="M0 {hz}H{W}" stroke="#d0bfff" stroke-width="3"/>')
    # combatants
    ppw, pph = partner_size(stage, 5)
    px0, py0 = 250, 332 - pph
    b.append(f'<g>{trainer(5, 120, 332 - 90)}</g>')
    dash = anim_tf('translate', [(9.25, '0 0'), (9.45, '90 0'), (9.7, '90 0'), (9.95, '0 0')])
    b.append(f'<g>{dash}{partner(stage, 5, px0, py0)}</g>')
    bx0, by0 = 870, 332 - 23 * 6
    bug_g = (f'<g>{bug(6, bx0, by0)}'
             # glitch jitter while alive
             f'<animateTransform attributeName="transform" type="translate" values="0 0;2 0;0 0;-2 1;0 0" dur=".5s" repeatCount="indefinite"/></g>')
    hit = anim('opacity', [(9.6, 1), (9.65, .2), (9.75, 1), (9.85, .2), (9.95, 1), (10.05, .2), (10.15, 1), (11.62, 1), (11.64, 0)])
    shrink = anim_tf('scale', [(11.6, 1), (12.0, .05)])
    cx_b, cy_b = bx0 + 78, by0 + 69
    b.append(f'<g>{hit}<g transform="translate({cx_b} {cy_b})"><g>{shrink}<g transform="translate({-cx_b} {-cy_b})">{bug_g}</g></g></g></g>')
    # white flash on the bug when the disk hits
    b.append(f'<g opacity="0">{anim("opacity", [(11.58, 0), (11.6, 1), (12.0, 1), (12.05, 0)])}'
             f'<g transform="translate({cx_b} {cy_b})"><g>{shrink}<rect x="-78" y="-69" width="156" height="138" rx="40" fill="#fff"/></g></g></g>')
    # RUN TEST volley: six check marks fly to the bug
    for i in range(6):
        t0 = 9.3 + i * .09
        y_off = (i % 3 - 1) * 24
        b.append(f'<g opacity="0">{anim("opacity", [(t0, 0), (t0 + .01, 1), (t0 + .36, 1), (t0 + .37, 0)])}'
                 f'<g>{anim_tf("translate", [(t0, f"{px0 + ppw - 20} {py0 + 50 + y_off}"), (t0 + .36, f"{cx_b - 30} {cy_b - 10 + y_off // 2}")])}'
                 f'{ptext("✓", 0, 0, 5, NEON, shadow="#0b3d1a")}</g></g>')
    # damage pop
    b.append(f'<g opacity="0">{anim("opacity", [(9.8, 0), (9.85, 1), (10.6, 1), (10.7, 0)])}'
             f'<g>{anim_tf("translate", [(9.8, "0 0"), (10.6, "0 -30")])}{ptext("-100%", cx_b, by0 - 26, 4, GOLD, anchor="middle", shadow=EDGE)}</g></g>')
    # name plates
    b.append(pbox(px0 - 10, 132, 300, 62) + ptext(pname, px0 + 8, 146, 3, TEXT) + ptext(f'LV{level}', px0 + 278, 150, 2, TEXT, anchor='end')
             + bar(px0 + 8, 172, 264, 1.0, label='HP', size=2, h=12))
    b.append(f'<g>{anim("opacity", [(12.5, 1), (12.8, 0), (14.3, 0)])}')
    b.append(pbox(820, 108, 300, 62) + ptext('BUG #42', 838, 122, 3, TEXT) + ptext('LV42', 1098, 126, 2, TEXT, anchor='end')
             + ptext('HP', 838, 150, 2, TEXT))
    # bug HP drains (bar drawn manually so its width can animate)
    hx, hy, hw = 838 + 26, 148, 238
    b.append(f'<rect x="{hx}" y="{hy}" width="{hw}" height="12" fill="{EDGE}"/><rect x="{hx + 2}" y="{hy + 2}" width="{hw - 4}" height="8" fill="#e9e5f5"/>'
             f'<rect x="{hx + 2}" y="{hy + 2}" height="8" width="{hw - 4}" fill="{NEON}">'
             + anim('width', [(9.6, hw - 4), (10.4, 0)]) + anim('fill', [(9.6, NEON), (9.9, GOLD), (10.15, RED)], ' calcMode="discrete"') + '</rect>' + '</g>')
    # Save Disk throw + saving
    b.append(f'<g opacity="0">{anim("opacity", [(10.95, 0), (10.96, 1), (13.2, 1), (13.4, 0)])}'
             f'<g>{anim_tf("translate", [(10.95, "190 236"), (11.15, "420 150"), (11.35, "660 120"), (11.6, f"{cx_b - 28} {cy_b - 24}"), (12.0, f"{cx_b - 28} {cy_b - 24}"), (12.2, f"{cx_b - 28} {332 - 56}")])}'
             f'<g transform="translate(28 26)"><g>{anim_tf("rotate", [(10.95, 0), (11.6, 1080)])}<g transform="translate(-28 -26)">{disk(4, 0, 0)}</g></g></g></g></g>')
    # saving progress above the disk
    sx, sy = cx_b - 110, 214
    b.append(f'<g opacity="0">{anim("opacity", [(12.2, 0), (12.25, 1), (13.4, 1), (13.5, 0)])}'
             + pbox(sx, sy, 220, 46, inner=None) + ptext('ĐANG LƯU', sx + 14, sy + 12, 2, TEXT)
             + f'<rect x="{sx + 120}" y="{sy + 12}" width="86" height="14" fill="{EDGE}"/><rect x="{sx + 122}" y="{sy + 14}" height="10" width="0" fill="{BLUE}">'
             + anim('width', [(12.25, 0), (12.9, 82)]) + '</rect>'
             + f'<g opacity="0">{anim("opacity", [(12.9, 0), (12.92, 1)])}{ptext("100%", sx + 163, sy + 30, 1.5, TEXT, anchor="middle")}</g></g>')
    # sparkles when saved
    for i in range(8):
        ang = i * 45
        b.append(f'<g opacity="0">{anim("opacity", [(12.95, 0), (13.0, 1), (13.5, 0)])}'
                 f'<g transform="translate({cx_b} {332 - 30}) rotate({ang})"><rect x="0" y="-3" width="10" height="6" fill="{GOLD}">'
                 + anim('x', [(12.95, 10), (13.5, 70)]) + '</rect></g></g>')
    # EXP gain
    b.append(f'<g opacity="0">{anim("opacity", [(13.05, 0), (13.1, 1), (14.0, 1), (14.2, 0)])}'
             f'<g>{anim_tf("translate", [(13.05, "0 0"), (14.0, "0 -40")])}{ptext(f"+{total} EXP", 680, 214, 5, GOLD, anchor="middle", shadow=EDGE)}</g></g>')
    # dialog box + messages
    b.append(pbox(20, 340, 1160, 70))
    msgs = [(5.6, 7.0, 'BUG #42 NHẢY RA CHẶN ĐƯỜNG!'),
            (7.0, 9.15, f'{pname} SẼ LÀM GÌ?'),
            (9.15, 10.85, f'{pname} DÙNG RUN TEST! 12/12 TEST PASS ✓'),
            (10.85, 12.6, 'CATOUIS NÉM ĐĨA LƯU…'),
            (12.6, 14.3, f'ĐÃ LƯU! BUG #42 VÀO SỔ TAY. +{total} EXP')]
    for i, (t0, t1, msg) in enumerate(msgs):
        b.append(typed(msg, 44, 366, 3, t0, t1, f'm{i}'))
    b.append(f'<g opacity="0">{anim("opacity", [(5.6, 0), (5.62, 1), (14.3, 1)])}'
             f'<g>{ptext("▼", 1150, 386, 2, TEXT)}<animate attributeName="opacity" values="1;0" dur=".6s" repeatCount="indefinite" calcMode="discrete"/></g></g>')
    # command terminal
    menu = [f'<g opacity="0">{cut(7.05, 9.15)}', pbox(708, 340, 472, 70, fill=NIGHT, edge='#0b0a14', inner='#2b8a3e'),
            ''.join(ptext(c, x, y, 2, NEON) for c, x, y in (('COMMIT', 760, 354), ('REFACTOR', 980, 354), ('ASK AI', 760, 382), ('RUN TEST', 980, 382)))]
    cur = anim_tf('translate', [(7.05, '0 0'), (7.45, '0 0'), (7.46, '220 0'), (7.85, '220 0'), (7.86, '0 28'), (8.25, '0 28'), (8.26, '220 28')])
    menu.append(f'<g>{cur}<g>{ptext("▶", 736, 354, 2, "#ffffff")}<animate attributeName="opacity" values="1;.2" dur=".3s" repeatCount="indefinite" calcMode="discrete"/></g></g>')
    menu.append(f'<g opacity="0">{anim("opacity", [(8.7, 0), (8.72, 1), (8.8, 0), (8.88, 1), (8.96, 0)])}<rect x="968" y="376" width="136" height="26" fill="{NEON}" opacity=".35"/></g>')
    menu.append('</g>')
    b += menu
    b.append('</g>')
    add(''.join(b))

    # ================================================================ transition: flash + pixel blinds (in at 4.6, out at 5.6)
    add(f'<rect width="{W}" height="{H}" fill="#fff" opacity="0">{anim("opacity", [(4.6, 0), (4.65, 1), (4.75, 0), (4.85, 1), (4.95, 0)])}</rect>')
    add(f'<rect width="{W}" height="{H}" fill="#fff" opacity="0">{anim("opacity", [(14.2, 0), (14.3, 1), (14.6, 0)])}</rect>')
    n = 12
    for i in range(n):
        y = i * H / n
        left = i % 2 == 0
        pts_w = [(4.95, 0), (5.25, W), (5.35, W), (5.65, 0)]
        xs = [(4.95, 0 if left else W), (5.25, 0), (5.35, 0), (5.65, W if left else 0)]
        add(f'<rect y="{y:.1f}" height="{H / n + 1:.1f}" fill="#0b0a14" width="0" x="0">{anim("width", pts_w)}{anim("x", xs)}</rect>')

    # ================================================================ title (14.3 - 23)
    tt = [f'<g opacity="0">{anim("opacity", [(14.3, 0), (14.32, 1), (22.6, 1), (23.2, 0)])}']
    # characters on the path
    tt.append(f'<g>{trainer(6, 770, 350 - 108)}</g>')
    tpw, tph = partner_size(stage, 5)
    hop = '<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -14;0 0" keyTimes="0;.6;.8;1" dur="1.4s" repeatCount="indefinite"/>'
    tt.append(f'<g>{hop}{partner(stage, 5, 880, 352 - tph)}</g>')
    tt.append(f'<g>{anim_tf("translate", [(14.5, "0 -50"), (14.9, "0 0")])}<g opacity="0">{anim("opacity", [(14.5, 0), (14.7, 1)])}'
              + ptext('★ HUẤN LUYỆN VIÊN CODE ★', 60 + 234, 62, 3, '#ffffff', anchor='middle', shadow=EDGE) + '</g></g>')
    logo = ''.join(ptext('CATOUIS', 60 + dx, 104 + dy, 12, EDGE) for dx, dy in ((-6, 0), (6, 0), (0, -6), (0, 6), (6, 6), (12, 12)))
    logo += ptext('CATOUIS', 60, 104, 12, GOLD)
    logo += f'<rect x="60" y="104" width="468" height="24" fill="#fff3bf" clip-path="url(#logoclip)"/>'
    logo += (f'<rect x="-300" y="80" width="260" height="140" fill="url(#shine)" clip-path="url(#logoclip)" transform="skewX(-20)">'
             + anim('x', [(15.3, -300), (16.1, 700), (19.3, 700), (19.31, -300), (20.1, 700)]) + '</rect>')
    tt.append(f'<g>{anim_tf("translate", [(14.3, "0 -260"), (14.75, "0 12"), (14.9, "0 -6"), (15.05, "0 0")])}{logo}</g>')
    tag = 'CODE CÙNG AI · BẮT BUG MỖI NGÀY'
    tw = text_width(tag, 3)
    tt.append(f'<g opacity="0">{anim("opacity", [(15.2, 0), (15.4, 1)])}' + pbox(60, 218, tw + 52, 54) + ptext(tag, 86, 236, 3, TEXT) + '</g>')
    info = f'LV{level} · {total} EXP · BẠN ĐỒNG HÀNH: {pname}'
    tt.append(f'<g opacity="0">{anim("opacity", [(15.6, 0), (15.8, 1)])}' + ptext(info, 64, 296, 2, '#ffffff', shadow=EDGE) + '</g>')
    tt.append(f'<g opacity="0">{anim("opacity", [(16.2, 0), (16.25, 1)])}<g>'
              + ptext('▶ GIT PUSH ĐỂ TIẾP TỤC', 64, 380, 2, EDGE)
              + '<animate attributeName="opacity" values="1;0" dur=".8s" repeatCount="indefinite" calcMode="discrete"/></g></g>')
    # sparkles around the logo
    for i in range(7):
        sx, sy = rnd.randint(60, 560), rnd.randint(90, 210)
        t0 = 15.4 + i * .55
        tt.append(f'<g opacity="0" transform="translate({sx} {sy})">{anim("opacity", [(t0, 0), (t0 + .15, 1), (t0 + .5, 0), (t0 + 3.6, 0), (t0 + 3.75, 1), (t0 + 4.1, 0)])}'
                  '<rect x="-2" y="-9" width="4" height="18" fill="#fff"/><rect x="-9" y="-2" width="18" height="4" fill="#fff"/></g>')
    tt.append('</g>')
    add(''.join(tt))

    add('</g>')
    add(f'<path d="{stepped(2, 2, W - 4, H - 4, 8)}" fill="none" stroke="{EDGE}" stroke-width="4"/>')
    add('</svg>')
    return '\n'.join(o)
