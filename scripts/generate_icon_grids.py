"""
generate_icon_grids.py
Generates _all_icons_grid.png in every folder (and subfolder) under a root
directory that contains PNG files. Each grid tile shows the icon with its
filename as a white label on a dark background.

Usage:
    python generate_icon_grids.py [root_dir]

    root_dir defaults to the victoria3-icons-png directory relative to this
    script's location.
"""

import sys
from pathlib import Path
from math import ceil, sqrt

from PIL import Image, ImageDraw, ImageFont

# ── Config ────────────────────────────────────────────────────────────────────
ICON_SIZE  = 128   # px – icon thumbnail fits inside this square
LABEL_H    = 36    # px – height of the text strip below each icon
PADDING    = 6     # px – gap between tiles
FONT_SIZE  = 16
OUT_NAME   = "_all_icons_grid.png"
BG_COLOR   = (15, 15, 15, 255)

# ── Font ──────────────────────────────────────────────────────────────────────
def load_font(size: int) -> ImageFont.FreeTypeFont:
    for path in (
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSMono.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()

FONT = load_font(FONT_SIZE)

# ── Grid builder ──────────────────────────────────────────────────────────────
def build_grid(pngs: list[Path], out_path: Path) -> None:
    n     = len(pngs)
    cols  = max(1, ceil(sqrt(n)))
    rows  = ceil(n / cols)
    cell_w = ICON_SIZE + PADDING * 2
    cell_h = ICON_SIZE + LABEL_H  + PADDING * 2

    canvas = Image.new("RGBA", (cols * cell_w, rows * cell_h), BG_COLOR)
    draw   = ImageDraw.Draw(canvas)

    for idx, p in enumerate(pngs):
        col = idx % cols
        row = idx // cols
        x   = col * cell_w + PADDING
        y   = row * cell_h + PADDING

        # Icon
        try:
            img = Image.open(p).convert("RGBA")
            img.thumbnail((ICON_SIZE, ICON_SIZE), Image.LANCZOS)
            ox = x + (ICON_SIZE - img.width)  // 2
            oy = y + (ICON_SIZE - img.height) // 2
            canvas.paste(img, (ox, oy), img)
        except Exception:
            pass

        # Label – truncate with … if too wide
        name = p.stem
        text_x = x + ICON_SIZE // 2
        text_y = y + ICON_SIZE + 2
        bbox = draw.textbbox((0, 0), name, font=FONT)
        max_w = ICON_SIZE + PADDING
        while len(name) > 3 and (bbox[2] - bbox[0]) > max_w:
            name  = name[:-1]
            bbox  = draw.textbbox((0, 0), name + "…", font=FONT)
        if name != p.stem:
            name += "…"
        draw.text((text_x, text_y), name, fill="white", font=FONT, anchor="mt")

    canvas.save(out_path, "PNG")


# ── Runner ────────────────────────────────────────────────────────────────────
def main(root: Path) -> None:
    # Collect every directory (including root itself) that has PNG files
    dirs_to_process = sorted(
        [d for d in root.rglob("*") if d.is_dir()] + [root]
    )

    ok = 0
    errors: list[tuple[str, str]] = []

    for folder in dirs_to_process:
        pngs = sorted(
            p for p in folder.iterdir()
            if p.is_file() and p.suffix.lower() == ".png" and p.name != OUT_NAME
        )
        if not pngs:
            continue
        out = folder / OUT_NAME
        try:
            build_grid(pngs, out)
            ok += 1
            print(f"  ✓  {out.relative_to(root)}")
        except Exception as exc:
            errors.append((str(folder), str(exc)))
            print(f"  ✗  {folder}: {exc}")

    print(f"\nDone — {ok} grids generated, {len(errors)} errors.")
    if errors:
        log = root / "_grid_errors.log"
        with log.open("w") as f:
            for folder, msg in errors:
                f.write(f"{folder}\n{msg}\n\n")
        print(f"Error log: {log}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        root = Path(sys.argv[1])
    else:
        # Default: victoria3-icons-png at the repo root
        root = Path(__file__).parent.parent / "victoria3-icons-png"

    if not root.is_dir():
        print(f"Directory not found: {root}")
        sys.exit(1)

    print(f"Generating grids under: {root}\n")
    main(root)
