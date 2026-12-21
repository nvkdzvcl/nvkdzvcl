"""Offline tests for the Konoha profile, using no credentials."""
import datetime as dt
import re
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from naruto_banner import SKIES, banner, season, sky
from naruto_scrolls import RANKS, eye_level, grade, rank, scroll
from naruto_village import village
from profile_naruto import projects


class KonohaTests(unittest.TestCase):
    def test_clock(self):
        self.assertEqual([sky(h) for h in (0, 4, 5, 10, 11, 16, 17, 18, 19, 23)],
                         ["night", "night", "dawn", "dawn", "day", "day", "sunset", "sunset", "night", "night"])

    def test_seasons_and_banner_variants(self):
        self.assertEqual(season(dt.date(2026, 12, 21)), "snow")
        self.assertEqual(season(dt.date(2027, 2, 6)), "tet")
        self.assertEqual(season(dt.date(2027, 2, 6), "02-06"), "birthday")
        self.assertEqual(season(dt.date(2027, 6, 28)), "leaves")
        for phase in SKIES:
            for weather in ("leaves", "snow", "tet", "birthday"):
                ET.fromstring(banner(phase, weather))

    def test_promotions(self):
        for i, level in enumerate(RANKS):
            self.assertEqual(rank(level[0])[0], level)
            if i:
                self.assertEqual(rank(level[0]-1)[0], RANKS[i-1])
            ET.fromstring(scroll(SimpleNamespace(total_all=level[0], login="cat")))
        self.assertIsNone(rank(11000)[1])
        self.assertEqual([eye_level(n) for n in (6, 7, 29, 30, 99, 100)], [0, 1, 1, 2, 2, 3])

    def test_projects(self):
        def repo(name, **changes):
            return dict(dict(name=name, isPrivate=False, isFork=False, primaryLanguage=None,
                             stargazerCount=0, commits=1), **changes)

        pin = repo("pinned")
        private = repo("private", isPrivate=True)
        d = SimpleNamespace(login="CAT", pinned=[private, pin], repos=[
            repo("cat"), private, repo("fork", isFork=True), repo("star", stargazerCount=2),
            pin, repo("B", commits=40), repo("C", commits=5), repo("D"), repo("sixth")])
        chosen = projects(d)
        self.assertEqual([p["name"] for p in chosen], ["pinned", "star", "B", "C", "D"])
        self.assertEqual([grade(p) for p in chosen], list("SABCD"))

    def test_calendar_partial_weeks(self):
        def week(day):
            return {"contributionDays": [{"date": day, "contributionCount": 1,
                                          "contributionLevel": "FIRST_QUARTILE"}]}

        weeks = [week(str(dt.date(2026, 1, 2) + dt.timedelta(weeks=i))) for i in range(53)]
        weeks[-1] = week("2027-01-02")
        scene = ET.fromstring(village(SimpleNamespace(weeks=weeks, longest=1, total_all=53, total_year=53)))
        self.assertEqual([g.get("data-date") for g in scene.findall(".//*[@data-date]")],
                         [w["contributionDays"][0]["date"] for w in weeks])

    def test_published_assets(self):
        template = (ROOT / "themes/naruto/README.md").read_text(encoding="utf-8")
        refs = re.findall(r'(?:src|srcset)="([^"]+)"', template)
        self.assertIn("assets/naruto/banner.svg", refs)
        for src in refs:
            tree = ET.parse(ROOT / src)
            for item in tree.findall(".//{*}image"):
                self.assertTrue(item.get("href", "").startswith("data:image/webp;base64,"))
        if (ROOT / "themes/ACTIVE").read_text().strip() == "naruto":
            self.assertEqual((ROOT / "README.md").read_text(encoding="utf-8").split("\n", 1)[1], template)


if __name__ == "__main__":
    unittest.main()
