# Profile themes

Each theme is a complete profile README with its own images. The theme named in `ACTIVE` is the one shown on the profile.
The daily workflow regenerates the images for every theme, so switching always shows fresh data.

| Theme | Folder | Images | Generator | Saved as |
| --- | --- | --- | --- | --- |
| Ninja — Japanese, cloaked cat before a blood moon | `themes/ninja` | `assets/ninja.svg`, `assets/ninja/` | `profile_ninja.py`, `build_ninja_banner.py`, `build_ninja_static.py` | tags `ninja-v1` (full), `ninja-v2` (trimmed) |
| BYTE BEASTS — pixel monster RPG, Vietnamese | `themes/beasts` | `assets/beasts/` | `profile_beasts.py` (+ `beast_kit.py`, `beast_banner.py`) | tag `beasts-v1` |
| SLIME.EXE — reborn as a cat-slime in the world of code, Vietnamese | `themes/slime` | `assets/slime/` | `profile_slime.py` (+ `slime_kit.py`, `slime_banner.py`) | tag `slime-v1` |

## Switch theme

```sh
python scripts/use_theme.py --list     # * marks the active theme
python scripts/use_theme.py beasts     # switch, then commit README.md and themes/ACTIVE
```

Edit a theme in `themes/<name>/README.md`, not the root `README.md`; the root file is regenerated from the active theme.

## Add a theme

1. `themes/<name>/README.md` with images under `assets/<name>/`.
2. A generator script in `scripts/`, plus a step for it in `.github/workflows/decorations.yml`.
3. A row in the table above and a tag `<name>-v1` once it is final.
