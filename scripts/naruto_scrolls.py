"""A ninja ID, a record of streaks, six techniques, four summons and a public mission board."""
from naruto_kit import (BLACK, GOLD, INK, JP, ORANGE, PAPER, RUST, SANS, SERIF, box, chapter,
                        circle, gradient, group, motion, number, path, picture, svg, text)

RANKS = [(0, "Học viên", "学生"), (100, "Genin", "下忍"), (500, "Chūnin", "中忍"),
         (1500, "Jōnin", "上忍"), (3000, "ANBU", "暗部"), (5000, "Sannin", "三忍"),
         (10000, "Hokage", "火影")]


def rank(total):
    index = max(i for i, entry in enumerate(RANKS) if total >= entry[0])
    return RANKS[index], RANKS[index+1] if index+1 < len(RANKS) else None


def stamp(name, mark):
    red = "#b22717"
    ring = (circle(0, 0, 99, "#f9dfb8", red, 6, 'fill-opacity=".69"') +
            circle(0, 0, 92, "none", red, 2) + circle(0, 0, 104, "none", red, 2,
                                                     'stroke-dasharray="15 4 31 7 17 2"') +
            text(0, 13, mark, 82, red, JP, "middle", 900, extra=f'stroke="{red}" stroke-width="2"') +
            text(0, 54, name.upper(), 22, red, SANS, "middle", 800, 1.5) +
            path("M-52 25H52M-26 -60H26M0 -70L9 -60L0 -51L-9 -60Z", red, red, 2))
    return group(ring, "translate(986 194) rotate(-10)", 'opacity=".96"')


def scroll(d):
    (start, name, mark), upcoming = rank(d.total_all)
    target = upcoming[0] if upcoming else d.total_all
    level = (d.total_all-start) / (target-start) if upcoming else 1
    left = f"Còn {number(target-d.total_all)} để lên {upcoming[1]}" if upcoming else "Đã đạt cấp cao nhất"
    title = f"Catouis · {name} · {number(d.total_all)} đóng góp · {left}"
    body = (picture("scroll", 0, 0, 1200, 363) +
            text(350, 112, "SHINOBI FILE", 61, "#1f1210", SERIF, weight=900, space=1.4,
                 extra='font-style="italic" stroke="#1f1210" stroke-width="1.1"') +
            path("M343 128L490 123L482 125L749 123L717 126L826 126L508 129Z", INK) +
            text(345, 172, "Catouis", 41, INK, SERIF) +
            text(512, 170, "/   @" + d.login, 30, RUST, SERIF) +
            text(346, 216, "AI   •   Python   •   RAG", 29, INK, SERIF, space=1.1) +
            box(347, 239, 452, 10, "#be915f", 'rx="5"') +
            box(347, 239, round(452*level, 2), 10, "url(#ink)", 'rx="5"') +
            text(345, 286, number(d.total_all) + " đóng góp", 21, INK) +
            text(809, 286, left, 20, RUST, anchor="end") + stamp(name, mark))
    return svg(title, 363, body, gradient("ink", "#9e2216", "#ed591c", horizontal=True))


def eye_level(longest):
    return sum(longest >= n for n in (7, 30, 100))


def eye(level):
    black = "#170e18"
    color = ["#f2b147", "#f93428", "#df202d", "#ba9dfa"][level]
    iris = (circle(0, 0, 40, color, black, 5) + circle(0, 0, 43, "none", color, 1) +
            circle(0, 0, 10, black))
    if level == 1:
        iris += circle(0, 0, 24, "none", black, 1.5)
        tomoe = circle(0, -24, 6, black) + path("M-6 -24Q-6 -34 8 -35Q-2 -32 5 -27Z", black)
        iris += "".join(group(tomoe, f"rotate({a})") for a in (0, 120, 240))
    if level == 2:
        blade = path("M0 2Q-35 -3 -16 -35Q-14 -14 10 -10L0 2", black)
        iris += "".join(group(blade, f"rotate({a})") for a in (0, 120, 240))
    if level == 3:
        iris += "".join(circle(0, 0, r, "none", black, 2) for r in (15, 23, 31))
    return group(group(motion("0;360", 32, kind="rotate") + iris) + circle(-14, -18, 4, "#fff",
                 extra='opacity=".55"'), "translate(81 66)")


def record(d, compact=False):
    level = eye_level(d.longest)
    name = ("Mắt mèo", "Sharingan", "Mangekyō", "Rinnegan")[level]
    w, h = (650, 245) if compact else (1200, 127)
    body = box(0, 0, w, h, BLACK) + eye(level) + text(140, 59, name, 30, PAPER, SERIF)
    body += text(140, 93, f"Kỷ lục {d.longest} ngày", 22, GOLD)
    for i, (value, label) in enumerate([(f"{d.streak} ngày", "Chuỗi hiện tại"), (f"{d.active30} / 30", "Ngày hoạt động"),
                                         (number(d.total_year), "Đóng góp năm qua")]):
        x = ([353, 45, 353] if compact else [400, 655, 918])[i]
        y = 115 if compact and i > 0 else 0
        body += (path(f"M{x} {26+y}v78", "none", "#68412d", 1.5) +
                 text(x+35, 61+y, value, 34, PAPER, SERIF) + text(x+35, 93+y, label, 21, GOLD))
    return svg(f"{name} · kỷ lục {d.longest} ngày", h, body, width=w)


ELEMENTS = [
    ("Hỏa độn", "JS · TypeScript", "#ff7043",
     "M-14 21Q-37 11 -18 -14Q-19 -4 -11 -2Q-2 -11 -9 -30Q8 -23 11 -5Q19 -10 16 -17Q37 6 13 21"
     "Q23 11 1 -5Q4 6 -3 10Q-10 4 -8 1Q-19 11 -14 21"),
    ("Thủy độn", "Python · FastAPI", "#58c7fb",
     "M0 -29Q-20 -3 -20 5A20 20 0 0 0 20 5Q20 -3 0 -29M-13 2Q-8 15 6 16Q-10 22 -13 2"),
    ("Lôi độn", "AI · LLM · RAG", "#ffcf57",
     "M5 -27L-21 5L-4 5L-12 29L24 -9L6 -8L17 -27Z"),
    ("Phong độn", "React · UI", "#7ce0bd",
     "M-26 -10H4C19 -10 14 -27 3 -19C9 -35 33 -16 15 -7L-26 -5Z"
     "M-29 0H13C27 0 22 -15 19 -16C35 -10 29 5 16 5H-29Z"
     "M-22 11H4C24 11 14 31 1 23Q15 22 3 16H-22Z"),
    ("Thổ độn", "SQL · Docker", "#db976b",
     "M-31 20L-5 -24L5 -6L14 -16L31 20ZM-5 -13L-20 12L-4 1L4 9Z"),
    ("Đồng thuật", "Machine Learning", "#c6a2ff",
     "M-30 0Q0 -35 30 0Q0 35 -30 0M-13 0A13 13 0 1 0 13 0A13 13 0 1 0 -13 0"
     "M-6 0A6 6 0 1 0 6 0A6 6 0 1 0 -6 0"),
]


def jutsu(compact=False):
    w, h = (642, 506) if compact else (1200, 290)
    body = box(0, 0, w, h, BLACK) + chapter("JUTSU", 29, 50, "Nhẫn thuật", w-27)
    for i, (name, tech, color, glyph) in enumerate(ELEMENTS):
        medal = (circle(0, 0, 49, color, extra='opacity=".10"') +
                 circle(0, 0, 49, "none", color, 2, 'stroke-dasharray="212 7 41 5 31 12"') +
                 circle(0, 0, 43, "none", color, 1, 'stroke-dasharray="2 6"') +
                 path(glyph, color, extra='fill-rule="evenodd"') +
                 text(0, 93, name, 27, color, SERIF, "middle") +
                 text(0, 124, tech, 18, PAPER, SANS, "middle", 500))
        x, y = (111+210*(i%3), 148+213*(i//3)) if compact else (110+196*i, 141)
        body += group(medal, f"translate({x} {y})")
    return svg("Nhẫn thuật · Công nghệ của Catouis", h, body, width=w)


def summons():
    body = box(0, 0, 1200, 403, BLACK) + chapter("KUCHIYOSE", 29, 50, "Thú triệu hồi")
    defs = ""
    for i, (art, name, color) in enumerate([("fox", "Claude", "#ff904c"), ("snake", "ChatGPT", "#66e2c6"),
                                             ("raven", "Codex", "#78bdff"), ("owl", "Antigravity", "#c7a8ff")]):
        frame = "M0 12L20 0H270V241L249 260H0Z"
        defs += f'<clipPath id="p{i}">{path(frame, "#fff")}</clipPath>'
        portrait = (group(picture(art, 0, 0, 270, 270), extra=f'clip-path="url(#p{i})"') +
                    path(frame, "none", color, 2) +
                    text(135, 302, name, 31, PAPER, SERIF, "middle", 700, 1) +
                    path("M58 317L173 315L206 318L137 319Z", color))
        body += group(portrait, f"translate({30+i*290} 79)")
    return svg("Thú triệu hồi · Claude, ChatGPT, Codex, Antigravity", 403, body, defs)


def grade(project):
    if project["pinned"]:
        return "S"
    if project["stars"]:
        return "A"
    if project["commits"] >= 40:
        return "B"
    return "C" if project["commits"] >= 5 else "D"


def note(repo, width):
    letter = grade(repo)
    color = {"S": "#b52017", "A": "#9a410f", "B": "#2a5268", "C": "#56518b", "D": "#574435"}[letter]
    name = repo["name"]
    if len(name) > 25:
        name = name[:23] + "…"
    paper = (path(f"M1 3L66 0L71 3L144 1L{width-7} 3L{width} 41L{width-4} 56L{width-1} 125"
                  f"L{width-72} 121L{width-146} 126L92 124L84 119L77 123L2 124L5 71L0 62Z", "url(#paper)") +
             path(f"M19 13H{width-17}V111H18Z", "none", "#b18b5b", 1.5) +
             circle(width/2, 11, 9, "#6f301b", "#33191a", 2) + circle(width/2-2, 8, 2.7, GOLD))
    seal = circle(0, 0, 37, "none", color, 4) + circle(0, 0, 31, "none", color, 1.6)
    seal += text(0, 17, letter, 51, color, SERIF, "middle", 900)
    paper += group(seal, "translate(78 62) rotate(-9)")
    fit = f'textLength="{width-172}" lengthAdjust="spacingAndGlyphs"' if len(name)*23 > width-172 else ""
    paper += text(139, 57, name, 34, INK, SANS, extra=fit)
    detail = f"{repo['language']}   ·   {number(repo['commits'])} commits   ·   ★ {repo['stars']}"
    fit = f'textLength="{width-172}" lengthAdjust="spacingAndGlyphs"' if len(detail)*12 > width-172 else ""
    paper += text(140, 92, detail, 22, "#693616", extra=fit)
    return paper


PARCHMENT = gradient("paper", "#efd09a", "#ffedc7", "#edc48a")


def board(repo):
    body = picture("board", 0, 0, 1200, 398)
    body += text(600, 161, "MISSION BOARD", 44, PAPER, SERIF, "middle", 800, 4)
    body += group(note(repo, 796), "translate(202 184) rotate(-1 398 62)")
    body += text(600, 353, "Bảng nhiệm vụ   /   Chọn một dự án để xem mã nguồn", 23, PAPER, SANS, "middle", 600)
    return svg("Bảng nhiệm vụ · " + repo["name"], 398, body, PARCHMENT)


def assignment(repo):
    body = box(0, 0, 580, 148, BLACK) + group(note(repo, 560), "translate(10 10)")
    return svg(repo["name"], 148, body, PARCHMENT, 580)
