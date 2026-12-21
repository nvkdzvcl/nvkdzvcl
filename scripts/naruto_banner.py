"""Four hand-illustrated skies. The lightweight clock job only needs this module."""
import datetime as dt
import os
import random
from math import cos, sin, tau

from lunar import in_tet_season
from naruto_kit import (GOLD, OUT, THEME, box, circle, group, motion, path, picture,
                        pulse, svg)

VIETNAM = dt.timezone(dt.timedelta(hours=7))
SKIES = {"dawn": "Bình minh", "day": "Ban trưa", "sunset": "Hoàng hôn", "night": "Trăng lên"}


def sky(hour):
    if 5 <= hour < 11:
        return "dawn"
    if 11 <= hour < 17:
        return "day"
    if 17 <= hour < 19:
        return "sunset"
    return "night"


def season(date, birthday=""):
    if birthday and date.strftime("%m-%d") == birthday:
        return "birthday"
    if in_tet_season(date):
        return "tet"
    if date.month == 12:
        return "snow"
    return "leaves"


def wind(rng):
    leaves = []
    for i in range(12):
        scale = rng.choice([.48, .6, .84, 1])
        color = rng.choice(["#a6330f", "#f9952d", "#638334", "#a2ac42"])
        leaf = (path("M-14 4Q-8 -9 11 -5Q8 8 -14 4Z", color, "#502618", 1) +
                path("M-16 6L7 -3", "none", "#ffdc7e", .9))
        spin = group(motion("0;170;335;540;720", 7+i%3, i, "rotate") + leaf)
        y = rng.randint(-50, 295)
        slide = motion(f"-40 {y};315 {y+110};600 {y+76};860 {y+153};1250 {y+140}",
                       13+i%6, i*2.9)
        leaves.append(group(slide + group(spin, f"scale({scale})")))
    # High, thin wisps in the gap over the valley.
    for i in range(3):
        x, y = i*93+115, 257+i*16
        cloud = path("M0 0Q51 -7 72 -4Q96 -16 150 -5L224 0L122 -1L23 3Z", "#fff3ce")
        leaves.append(group(motion("-60 0;55 -4;-60 0", 23+i, 4*i) +
                            group(cloud, f"translate({x} {y})"), extra='opacity=".15"'))
    return "".join(leaves)


def snow(rng):
    body = []
    for i in range(76):
        x = rng.randint(-60, 1200)
        body.append(group(motion(f"{x} -8;{x+59} 177;{x+31} 344;{x+95} 615", 9+i%10, i*3.63) +
                          circle(0, 0, 1+i%4*.77, "#fff"), extra=f'opacity="{.45+i%5*.11:.2f}"'))
    return "".join(body)


def tet():
    line = path("M0 0Q65 98 135 0", "none", "#551916", 3)
    for x, y in [(25, 30), (68, 49), (110, 30)]:
        lantern = (box(-10, 0, 20, 50, "#722119") + circle(0, 25, 21, "#c82216", GOLD, 2) +
                   path("M-3 5Q-18 25 -3 45M3 5Q18 25 3 45M0 5V45M0 50V67", "none", GOLD, 2))
        line += group(group(motion("-6;5;-6", 4, x*.12, "rotate") + lantern), f"translate({x} {y})")
    flower = "".join(group(circle(0, -7, 6, "#ffcc3d"), f"rotate({a})") for a in range(0, 360, 72))
    branch = path("M0 580Q45 535 52 440M41 499L101 471", "none", "#402024", 6)
    for x, y in ((51,447), (69,484), (101,474), (49,472), (32,515), (19,542)):
        branch += group(flower + circle(0, 0, 4, "#e26019"), f"translate({x} {y})")
    return line + branch + group(branch, "translate(1200 0) scale(-1 1)")


def fireworks():
    bursts = []
    for x, y, hue, delay in ((528, 218, "#ffdf82", 0), (101, 274, "#fff7bc", 2), (1020, 62, "#ff9688", 4)):
        sparks = "".join(path(f"M{80*cos(a):.1f} {80*sin(a):.1f}L{99*cos(a):.1f} {99*sin(a):.1f}",
                              "none", hue, 3) for a in (i*tau/23 for i in range(23)))
        bursts.append(group(group(motion(".01;1;1.1;1.2", 5, delay, "scale") +
                                  pulse("0;1;0;0", 5, delay) + sparks), f"translate({x} {y})"))
    return "".join(bursts)


def banner(phase, weather):
    rng = random.Random(301)
    title = f"Catouis · {SKIES[phase]} ở làng Lá"
    scene = picture(phase, 0, 0, 1200, 596)
    if phase == "night":
        for _ in range(24):
            x, y = rng.randint(20, 1180), rng.randint(4, 130)
            scene += group(pulse(".15;1;.15", 3+rng.randrange(3), x/10) + circle(x, y, 1.36, "#fff"))
    scene += wind(rng)
    if weather == "snow":
        scene += snow(rng)
    elif weather == "tet":
        scene += tet()
    elif weather == "birthday":
        scene += fireworks()
    return svg(title, 596, scene)


def write_banner(now=None):
    now = now or dt.datetime.now(VIETNAM)
    phase = sky(now.hour)
    weather = season(now.date(), os.getenv("NARUTO_BIRTHDAY", ""))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "banner.svg").write_text(banner(phase, weather) + "\n", encoding="utf-8", newline="\n")
    print(f"Catouis / {phase} / {weather}")


if __name__ == "__main__":
    if (THEME.parent / "ACTIVE").read_text(encoding="utf-8").strip() == "naruto":
        write_banner()
