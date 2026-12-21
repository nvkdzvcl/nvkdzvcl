"""Map one GitHub contribution week to one narrow house in the Konoha skyline."""
from datetime import date
from math import sin

from naruto_kit import (BLACK, GOLD, ORANGE, PAPER, SERIF, box, chapter, circle, group,
                        motion, number, path, picture, pulse, svg, text)

LIGHTS = {"NONE": "#323e59", "FIRST_QUARTILE": "#d6702e", "SECOND_QUARTILE": "#ffa234",
          "THIRD_QUARTILE": "#ffd265", "FOURTH_QUARTILE": "#fff7bd"}


def cat():
    # The scarf, tail and feet are separate from the body, with two opposite stride phases.
    dark = "#101528"
    legs = ""
    for x in (-11, 11):
        for delay in (0, .2):
            limb = motion("-38;54;-38", .4, delay, "rotate") + path("M-3 0H3V9L7 12H-3Z", dark)
            legs += group(group(limb), f"translate({x} -13)")
    scarf = ('<path fill="#ff771e" d="M10 -23Q-11 -25 -40 -29L-57 -26L-46 -34Q-9 -31 10 -27Z">'
             '<animate attributeName="d" dur=".72s" repeatCount="indefinite" '
             'values="M10 -23Q-11 -25 -40 -29L-57 -26L-46 -34Q-9 -31 10 -27Z;'
             'M10 -23Q-11 -30 -40 -19L-57 -21L-46 -25Q-9 -36 10 -27Z;'
             'M10 -23Q-11 -25 -40 -29L-57 -26L-46 -34Q-9 -31 10 -27Z"/></path>')
    return (path("M-10 -15Q-36 -15 -33 -4Q-28 0 -25 -4", "none", dark, 5,
                 'stroke-linecap="round"') + legs +
            path("M-16 -10Q-21 -23 5 -25L4 -40L13 -34L23 -40L24 -29L28 -25L18 -20L14 -10Z",
                 dark, "#f8af61", 1.2) + box(5, -32, 19, 3, "#9094ba") +
            box(19, -28, 4, 2, "#ffdb57") + scarf + box(3, -25, 16, 4, ORANGE))


def run(roofs, step, aura):
    # Interpolate each jump between two roof heights with a parabolic arc.
    points = []
    for i, (a, b) in enumerate(zip(roofs, roofs[1:])):
        for frame in range(12):
            t = frame / 12
            x = 17 + (i-1+t)*step*4
            y = a + (b-a)*t - 4*(35+abs(b-a)*.25)*t*(1-t)
            points.append(f"{x:.1f} {y:.1f}")
    points.append(f"{17+(len(roofs)-2)*step*4:.1f} {roofs[-1]}")
    glow = group(pulse(".25;.8;.25", 1.6) + circle(-2, -18, 47, "url(#aura)")) if aura else ""
    return group(motion(";".join(points), 19, 11) + glow + cat())


def house(x, y, w, week, index):
    wall = ("#11192f", "#182541", "#1c2640", "#141c33")[index % 4]
    body = box(x, y, w+.5, 531-y, wall)
    body += box(x, y, 2, 531-y, "#080f24")
    body += path(f"M{x-3} {y+9}l5 -10v-5h{w-4}v5l5 10Z", "#293959", "#090f21", 2)
    body += path(f"M{x-2} {y+4}h{w+4}M{x+1} {y}h{w-2}", "none", "#50668b", 1.5)
    body += box(x-2, y+8, w+4, 4, "#090e20")
    for day in week["contributionDays"]:
        weekday = (date.fromisoformat(day["date"]).weekday()+1) % 7
        py = y+19+weekday*13
        light = LIGHTS[day["contributionLevel"]]
        body += (f'<g data-date="{day["date"]}"><title>{day["date"]} · {day["contributionCount"]}</title>' +
                 box(x+4, py, w-8, 9, light) + box(x+w//2-1, py, 1.5, 9, wall, 'opacity=".64"') +
                 box(x+4, py+9, w-8, 2, "#0c1122") + "</g>")
    return body


def village(d):
    weeks = d.weeks
    title = f"Làng Lá về đêm · {number(d.total_year)} đóng góp trong 12 tháng qua"
    scene = box(0, 0, 1200, 627, BLACK) + picture("village", 0, 0, 1200, 387)
    scene += chapter("KONOHA AFTER DARK", 28, 60, end=674)
    scene += text(29, 117, f"{number(d.total_year)} đóng góp  ·  12 tháng qua", 25, PAPER)
    for x, y in ((639, 93), (1030, 34), (355, 137), (753, 143), (119, 168), (965, 185)):
        scene += group(pulse("0;1;0", 4, x/100) +
                       path(f"M{x} {y-7}l1 6 6 1 -6 1 -1 6 -1 -6 -6 -1 6 -1Z", PAPER))
    if d.total_all >= 10000:
        # An extra feline relief is revealed on the ridge on reaching Hokage.
        scene += group(path("M0 0L15 11H34L48 1V34L25 50L2 36Z", "#63729a", "#2d3757", 3) +
                       path("M5 19H44M10 27L18 30M29 30L38 27M22 37H26", "none", "#172438", 4),
                       "translate(503 238) rotate(8)")
    step = 1166 // len(weeks)
    offset = (1200-len(weeks)*step)//2
    heights = [357 + round(18*sin(i*.53) + 12*sin(i*1.34)) for i in range(len(weeks))]
    for i, week in enumerate(weeks):
        scene += house(offset+step*i, heights[i], step, week, i)
    roofs = [height-6 for height in heights[::4]]
    scene += run([roofs[0]] + roofs + [roofs[-1], roofs[-1]], step, d.longest >= 7)
    scene += box(0, 487, 1200, 48, "url(#toBlack)")
    scene += text(30, 554, "Mỗi nhà một tuần  ·  Mỗi ô cửa một ngày", 23, PAPER)
    scene += text(880, 553, "Ít", 21, PAPER)
    for i, color in enumerate(LIGHTS.values()):
        scene += box(916+i*33, 533, 24, 22, color)
    scene += text(1097, 553, "Nhiều", 21, PAPER)
    scene += text(600, 608, "Từng dòng code, từng ánh đèn.   —   Catouis", 27, GOLD, SERIF, "middle",
                  extra='font-style="italic"')
    defs = ('<radialGradient id="aura"><stop stop-color="#ffd57d"/>'
            '<stop offset="1" stop-color="#ff8d27" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="toBlack" x2="0" y2="1"><stop stop-color="#0d1117" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#0d1117"/></linearGradient>')
    return svg(title, 627, scene, defs)
