"""Build the Vietnamese Grand Voyage theme. All artwork is bundled, including for offline preview."""
from collections import Counter
import json
import os
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import quote
import xml.etree.ElementTree as ET

from ninja_kit import graphql
from profile_data import load

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = """query($login:String!, $cursor:String) {
  user(login:$login) { repositories(first:50, after:$cursor, privacy:PUBLIC,
    ownerAffiliations:OWNER, isFork:false) {
    pageInfo { hasNextPage endCursor }
    nodes { languages(first:100, orderBy:{field:SIZE,direction:DESC}) {
      edges { size node { name } }
    } }
  } }
}"""


def fetch():
    profile = load()
    sizes = Counter()
    cursor = None
    while True:
        repos = graphql(LANGUAGES, {"login": profile.login, "cursor": cursor})["user"]["repositories"]
        for repo in repos["nodes"]:
            for entry in repo["languages"]["edges"]:
                sizes[entry["node"]["name"]] += entry["size"]
        if not repos["pageInfo"]["hasNextPage"]:
            break
        cursor = repos["pageInfo"]["endCursor"]
    projects = {}
    for repo in profile.pinned + profile.repos:
        name = repo["name"]
        if name.lower() == profile.login.lower() or repo["isPrivate"] or repo["isFork"]:
            continue
        projects.setdefault(name, dict(name=name, commits=repo["commits"],
            language=(repo["primaryLanguage"] or {}).get("name", "README"),
            stars=repo["stargazerCount"]))
        if len(projects) == 6:
            break
    fields = ("login", "total_all", "total_year", "streak", "longest", "active30",
              "prs", "merged", "repo_count", "followers", "stars", "weeks")
    return dict(**{f: getattr(profile, f) for f in fields}, since=profile.created.year,
                languages=[(lang, n / sum(sizes.values())) for lang, n in sizes.most_common(6)],
                projects=list(projects.values()))


def main():
    from pirate_banner import banner
    from pirate_log import journal, haki, allies, fruits, chart, project, ocean, ending
    cache = os.getenv("PIRATE_SNAPSHOT")
    if cache and Path(cache).is_file():
        data = json.loads(Path(cache).read_text(encoding="utf-8"))
    else:
        data = fetch()
        if cache:
            Path(cache).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    d = SimpleNamespace(**data)
    out = ROOT / "assets/pirate"
    out.mkdir(exist_ok=True)
    url = "https://github.com/" + d.login
    sections = [
        ("banner", banner(), "CATOUIS • THE GRAND VOYAGE — Sunny ra khơi, vượt bão, gặp Kaido, Zoro, Sanji, Shanks và Luffy Gear 5.", ""),
        ("captain", journal(d), "Nhật ký thuyền trưởng Catouis — Khánh Hòa, Việt Nam. Một triệu Berry cho mỗi đóng góp GitHub.", url),
        ("haki", haki(d), "Ba sắc Haki — ngày hoạt động, kỷ lục chuỗi ngày và pull request đã hợp nhất.", ""),
        ("crew", allies(), "Đồng đội AI — Claude, ChatGPT, Codex và Antigravity.", ""),
        ("fruits", fruits(d), "Trái ác quỷ — những ngôn ngữ dùng nhiều nhất theo dung lượng mã nguồn ở các kho công khai.", ""),
        ("chart", chart(d), "Hải đồ dự án — các chặng trên Grand Line. Mở danh sách kho mã.", url + "?tab=repositories"),
    ]
    for i, repo in enumerate(d.projects):
        sections.append((f"port-{i + 1}", project(i, repo), repo["name"] + " trên GitHub", url + "/" + quote(repo["name"])))
    sections += [
        ("ocean", ocean(d), "Biển đóng góp — mỗi ô là một ngày trong 12 tháng qua.", url + "#year-list-container"),
        ("footer", ending(), "Hẹn gặp lại trên Grand Line! Băng Mũ Rơm cùng Catouis.", ""),
    ]
    markup = []
    for name, svg, label, link in sections:
        ET.fromstring(svg)
        path = out / (name + ".svg")
        path.write_text(svg + "\n", encoding="utf-8", newline="\n")
        print(name, len(svg) // 1024, "KiB")
        port = name.startswith("port-")
        width = "32%" if port else "100%"
        img = f'<img src="assets/pirate/{name}.svg" alt="{label}" width="{width}" />'
        if link:
            img = f'<a href="{link}">{img}</a>'
        if not port or name in ("port-1", "port-4"):
            markup.append('<p align="center">')
        markup.append("  " + img)
        if not port or name in ("port-3", "port-" + str(len(d.projects))):
            markup.extend(["</p>", ""])
    for old in out.glob("port-*.svg"):
        if old.stem not in {row[0] for row in sections}:
            old.unlink()
    (ROOT / "themes/pirate/README.md").write_text("\n".join(markup), encoding="utf-8", newline="\n")
    print(d.total_all, "contributions", len(d.projects), "ports")


if __name__ == "__main__":
    main()
