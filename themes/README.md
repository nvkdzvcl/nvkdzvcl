# Profile themes

Each theme is a complete profile README with its own images. The theme named in `ACTIVE` is the one shown on the profile.
The daily workflow regenerates the images for every theme, so switching always shows fresh data.

| Theme | Folder | Images | Generator | Saved as |
| --- | --- | --- | --- | --- |
| Naruto — Catouis in Konoha, Vietnamese | `themes/naruto` | `assets/naruto/` | `profile_naruto.py` and `naruto_*.py` | tag `naruto-v1` |
| Ninja — Japanese, cloaked cat before a blood moon | `themes/ninja` | `assets/ninja.svg`, `assets/ninja/` | `profile_ninja.py`, `build_ninja_banner.py`, `build_ninja_static.py` | tags `ninja-v1` (full), `ninja-v2` (trimmed) |
| BYTE BEASTS — pixel monster RPG, Vietnamese | `themes/beasts` | `assets/beasts/` | `profile_beasts.py` (+ `beast_kit.py`, `beast_banner.py`) | tag `beasts-v1` |
| SLIME.EXE — reborn as a cat-slime in the world of code, Vietnamese | `themes/slime` | `assets/slime/` | `profile_slime.py` (+ `slime_kit.py`, `slime_banner.py`) | tag `slime-v1` |
| The Grand Voyage — One Piece, Vietnamese | `themes/pirate` | `assets/pirate/` | `profile_pirate.py` (+ `pirate_kit.py`, `pirate_banner.py`, `pirate_log.py`) | tag `pirate-v1` |

## Switch theme

```sh
python scripts/use_theme.py --list     # * marks the active theme
python scripts/use_theme.py beasts     # switch, then commit README.md and themes/ACTIVE
```

Edit a theme in `themes/<name>/README.md`, not the root `README.md`; the root file is regenerated from the active theme.

## Catouis in Konoha

Run `python scripts/profile_naruto.py` with the same GitHub token as the other themes, then `python scripts/use_theme.py naruto`. To switch back, run `python scripts/use_theme.py ninja`. Commit the regenerated README and the active theme. The Naruto template and its five project links are generated together, so make content changes in `scripts/profile_naruto.py`.

The daily job updates the stats. The separate **Konoha sky** job checks the time in Vietnam at approximately 05:05, 11:05, 17:05 and 19:05. It changes only the banner, only while this theme is active. December brings snow. Tết uses the shared lunar calendar. An optional Actions variable `NARUTO_BIRTHDAY` in `MM-DD` format enables fireworks on that day. Leave it unset to skip the birthday scene.

- Each house represents a week. Windows run from Sunday at the top to Saturday at the bottom and use GitHub's own contribution levels.
- The all-time contribution milestones are 100 (Genin), 500 (Chūnin), 1,500 (Jōnin), 3,000 (ANBU), 5,000 (Sannin) and 10,000 (Hokage). The longest streak unlocks Sharingan, Mangekyō and Rinnegan at 7, 30 and 100 days.
- The board shows pinned public projects first, then recent public work. S marks a pin, A a starred repo, B at least 40 commits, C at least 5 and D the remaining projects. The badges are playful activity indicators.
- The static illustrations in `themes/naruto/art` were made with ImageGen for Catouis. SVGs include the compressed artwork directly. The six techniques and four AI partners are curated in `scripts/naruto_scrolls.py`.

Run `python -B -m unittest discover -s tests -p "test_naruto.py"` for offline checks. To reuse a local set of public data for layout work, set `NARUTO_SNAPSHOT` to a JSON path outside the repository. Clear it to fetch fresh data.

## Preview The Grand Voyage

Run `python scripts/pirate_preview.py Grand-Voyage.html` to view the bundled art and scrub the opening offline. The player is local to the preview. GitHub renders the looping SVG without controls.

`scripts/profile_pirate.py` builds both the SVGs and `themes/pirate/README.md` so project links stay aligned with the islands. Edit that script for content changes. It reads the same GitHub token as the other generators. The bounty equals all-time contributions multiplied by 1,000,000. The language chart shows the six largest languages by bytes across public non-fork repositories. The six ports list pinned projects first, then recent public repositories. The One Piece artwork comes from the supplied reference images in `themes/pirate/art`.

## Add a theme

1. `themes/<name>/README.md` with images under `assets/<name>/`.
2. A generator script in `scripts/`, plus a step for it in `.github/workflows/decorations.yml`.
3. A row in the table above and a tag `<name>-v1` once it is final.
