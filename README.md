# Victoria 3 Modding Resources

Reference assets and utility scripts for Victoria 3 mod development.

## Contents

### `victoria3-icons-png/`

All base-game interface icons exported as PNGs, organized by category (matches
the DDS folder structure in the game files). Tracked via **Git LFS**.

The `production_method_icons/` folder includes an `unused/` subfolder
containing icons present in the game files but not assigned to any production
method in the base game — useful for finding artwork for new content.

#### Palette variants (generated)

The `production_method_icons/` source icons are tinted with five palettes
matching the base game's colour scheme:

| Palette  | Hue  | V target | S target | Character                         |
|----------|------|----------|----------|-----------------------------------|
| gold     | 37°  | 0.508    | 0.296    | Default warm amber — most common  |
| red      | 0°   | 0.533    | 0.405    | Military / combat                 |
| purple   | 298° | 0.514    | 0.303    | Industry / production             |
| blue     | 210° | 0.669    | 0.345    | Ownership / bureacracy (brighter) |
| green    | 87°  | 0.484    | 0.336    | Transport / infrastructure        |

Generated subfolders (`gold/`, `red/`, `blue/`, `purple/`, `green/`) are
gitignored — run `scripts/convert_palettes.py` to produce them locally.

### `scripts/`

| Script                    | Purpose                                                                   |
|---------------------------|---------------------------------------------------------------------------|
| `convert_palettes.py`     | Converts every icon in `production_method_icons/` to all five palettes.   |
| `generate_icon_grids.py`  | Generates `_all_icons_grid.png` composites in every icon directory.       |

Both scripts require Python 3 with **Pillow** and **numpy**:

```bash
pip3 install pillow numpy
python3 scripts/convert_palettes.py     # writes palette subfolders
python3 scripts/generate_icon_grids.py  # writes grid previews
```

### Reference docs

| File                          | Contents                                                          |
|-------------------------------|-------------------------------------------------------------------|
| `Victoria 3 Modding Notes.md` | Key modding patterns, file locations, and gotchas                 |
| `Theory Crafting.md`          | Economic balance notes and production method design rationale     |
| `Tourism Mechanics List.md`   | Feature list for the Victoria 3 Tourism mod                       |
| `base_game_goods_values.csv`  | Base cost of every good (used for net-value calculations)         |
| `prestige_factor_by_good.md`  | Prestige multiplier per good                                      |
| `trade_capacity_by_good.md`   | Trade capacity consumed per good                                  |

## Related

- [Victoria 3 Tourism mod](https://github.com/Mitchell-Swayn/victoria-3-tourism-mod) — the mod project these resources support.
