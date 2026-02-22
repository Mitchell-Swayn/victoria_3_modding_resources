"""
Convert Victoria 3 production method icons between colour palettes.

Palettes:
  gold   – hue ~37°  (warm amber/gold)
  red    – hue ~0°   (red)
  purple – hue ~298° (purple)
  blue   – hue ~210° (steel blue)
  green  – hue ~87°  (olive green)

For each PNG in a given directory (non-recursive, skips existing palette
sub-folders and the _all_icons_grid.png composite), this script creates
sub-folders named after each palette and writes a converted copy of every
icon into every palette folder.

Conversion pipeline per icon:
  1. Hue rotation    – shifts the hue channel to the target palette centre.
  2. Value levelling – additive brightness shift so the per-icon mean V
                       lands on the target palette's reference median.
  3. Saturation match – multiplicative saturation scale so the per-icon
                        mean S lands on the target palette reference median.

Steps 2–3 make every icon in a given folder feel visually consistent with
the authentic game icons for that palette while fully preserving the
internal gradient structure (highlights stay highlights, shadows stay
shadows).

Reference palette profiles were derived by computing the per-icon median of
the mean-V and mean-S values across all authentic in-game icons for each
palette:

  palette  V_target  S_target
  gold     0.508     0.296
  red      0.533     0.405
  purple   0.514     0.303
  blue     0.669     0.345
  green    0.484     0.336
"""

import sys
import colorsys
from pathlib import Path

try:
    import numpy as np
except ImportError:
    sys.exit("numpy is required: pip3 install numpy")

from PIL import Image

# ---------------------------------------------------------------------------
# Palette definitions
# ---------------------------------------------------------------------------
PALETTES = {
    "gold":   37,
    "red":    0,
    "purple": 298,
    "blue":   210,
    "green":  87,
}

PALETTE_NAMES = list(PALETTES.keys())

# Per-palette reference brightness (V) and saturation (S).
# Derived from the median of per-icon mean statistics across authentic
# in-game icons for each palette.
PALETTE_PROFILE = {
    #          mean_V   mean_S
    "gold":   (0.508,   0.296),
    "red":    (0.533,   0.405),
    "purple": (0.514,   0.303),
    "blue":   (0.669,   0.345),
    "green":  (0.484,   0.336),
}

# Minimum saturation for a pixel to have its hue shifted.
SAT_THRESHOLD = 0.08


# ---------------------------------------------------------------------------
# Hue-based palette detection
# ---------------------------------------------------------------------------
def _circular_dist(a: float, b: float) -> float:
    d = abs(a - b) % 360
    return min(d, 360 - d)


def detect_palette(img: Image.Image) -> str:
    """Return the name of the palette whose centre hue best matches *img*."""
    data = np.asarray(img.convert("RGBA"), dtype=np.float32)
    r, g, b, a = (data[..., i] / 255.0 for i in range(4))

    mask = a > 0.5
    if not np.any(mask):
        return "gold"

    avg_r = float(np.mean(r[mask]))
    avg_g = float(np.mean(g[mask]))
    avg_b = float(np.mean(b[mask]))

    h_deg, s, _ = colorsys.rgb_to_hsv(avg_r, avg_g, avg_b)
    h_deg *= 360.0

    if s < 0.05:
        return "gold"

    return min(PALETTES, key=lambda name: _circular_dist(h_deg, PALETTES[name]))


# ---------------------------------------------------------------------------
# RGB ↔ HSV (vectorised)
# ---------------------------------------------------------------------------
def _rgb_to_hsv_np(r: np.ndarray, g: np.ndarray, b: np.ndarray):
    """Vectorised RGB→HSV. Inputs in [0,1]. Returns (H°, S, V) in [0,360)×[0,1]²."""
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    delta = maxc - minc

    v = maxc
    safe_maxc = np.where(maxc > 0, maxc, 1.0)
    s = np.where(maxc > 0, delta / safe_maxc, 0.0)

    h = np.zeros_like(r)
    nonzero = delta > 0

    m_r = nonzero & (maxc == r)
    h[m_r] = (60.0 * ((g[m_r] - b[m_r]) / delta[m_r])) % 360.0

    m_g = nonzero & (maxc == g)
    h[m_g] = 60.0 * ((b[m_g] - r[m_g]) / delta[m_g] + 2.0)

    m_b = nonzero & (maxc == b)
    h[m_b] = 60.0 * ((r[m_b] - g[m_b]) / delta[m_b] + 4.0)

    return h % 360.0, s, v


def _hsv_to_rgb_np(h: np.ndarray, s: np.ndarray, v: np.ndarray):
    """Vectorised HSV→RGB. H in [0,360), S/V in [0,1]. Returns (R, G, B) in [0,1]."""
    c = v * s
    h_prime = (h / 60.0) % 6.0
    x = c * (1.0 - np.abs(h_prime % 2.0 - 1.0))
    m = v - c

    nr = np.zeros_like(h)
    ng = np.zeros_like(h)
    nb = np.zeros_like(h)

    sectors = [
        h_prime < 1,
        (h_prime >= 1) & (h_prime < 2),
        (h_prime >= 2) & (h_prime < 3),
        (h_prime >= 3) & (h_prime < 4),
        (h_prime >= 4) & (h_prime < 5),
        h_prime >= 5,
    ]
    rgb_coeffs = [(c, x, 0), (x, c, 0), (0, c, x), (0, x, c), (x, 0, c), (c, 0, x)]

    for mask, (rc, gc, bc) in zip(sectors, rgb_coeffs):
        nr[mask] = rc[mask] if hasattr(rc, "__len__") else rc
        ng[mask] = gc[mask] if hasattr(gc, "__len__") else gc
        nb[mask] = bc[mask] if hasattr(bc, "__len__") else bc

    return (np.clip(nr + m, 0, 1),
            np.clip(ng + m, 0, 1),
            np.clip(nb + m, 0, 1))


# ---------------------------------------------------------------------------
# Palette conversion
# ---------------------------------------------------------------------------
def convert_palette(img: Image.Image,
                    source_palette: str,
                    target_palette: str) -> Image.Image:
    """
    Convert *img* from *source_palette* to *target_palette*.

    Three-step pipeline applied only to opaque pixels (alpha > 0.5):

    Step 1 – Hue rotation
        Shifts the hue of every chromatic pixel (S > SAT_THRESHOLD) by
        (target_centre_hue − source_centre_hue).

    Step 2 – Value levelling  (additive shift on V)
        Computes the per-icon mean brightness of opaque pixels, then adds
        a constant offset so that mean matches the target palette's
        reference V.  An additive shift preserves the absolute gradient
        spread (the difference between bright highlights and dark shadows
        stays exactly the same).

    Step 3 – Saturation matching  (multiplicative scale on S)
        Scales every pixel's saturation by (target_S / icon_mean_S).
        Multiplicative scaling keeps achromatic pixels at S = 0 and
        preserves the relative saturation ratios across the image.

    All channels are clipped to [0, 1] after each step.
    """
    data = np.asarray(img.convert("RGBA"), dtype=np.float32)
    r = data[..., 0] / 255.0
    g = data[..., 1] / 255.0
    b = data[..., 2] / 255.0
    alpha = data[..., 3]

    opaque = alpha > 127.0          # boolean mask of visible pixels

    h, s, v = _rgb_to_hsv_np(r, g, b)

    # ---- Step 1: hue rotation -----------------------------------------------
    if source_palette != target_palette:
        hue_shift = (PALETTES[target_palette] - PALETTES[source_palette]) % 360.0
        chromatic = opaque & (s > SAT_THRESHOLD)
        h[chromatic] = (h[chromatic] + hue_shift) % 360.0

    # ---- Step 2: value levelling (additive) ----------------------------------
    tgt_v, tgt_s = PALETTE_PROFILE[target_palette]

    if np.any(opaque):
        cur_mean_v = float(np.mean(v[opaque]))
        if cur_mean_v > 0:
            v_shift = tgt_v - cur_mean_v
            v = np.clip(v + v_shift * opaque, 0.0, 1.0)

    # ---- Step 3: saturation matching (multiplicative) -----------------------
    if np.any(opaque):
        cur_mean_s = float(np.mean(s[opaque]))
        if cur_mean_s > 1e-4:
            s_scale = tgt_s / cur_mean_s
            # Only scale chromatic pixels to avoid introducing colour into
            # pixels that are intentionally achromatic.
            chromatic = opaque & (s > SAT_THRESHOLD)
            s[chromatic] = np.clip(s[chromatic] * s_scale, 0.0, 1.0)

    # ---- Reconstruct --------------------------------------------------------
    nr, ng, nb = _hsv_to_rgb_np(h, s, v)

    out = np.empty_like(data)
    out[..., 0] = np.clip(nr * 255.0, 0, 255)
    out[..., 1] = np.clip(ng * 255.0, 0, 255)
    out[..., 2] = np.clip(nb * 255.0, 0, 255)
    out[..., 3] = alpha

    return Image.fromarray(out.astype(np.uint8))


# ---------------------------------------------------------------------------
# Directory processing
# ---------------------------------------------------------------------------
def process_directory(directory: Path) -> None:
    """
    For every PNG icon in *directory* (top-level only), create one sub-folder
    per palette and write a palette-converted copy of every icon into it.
    """
    png_files = [
        p for p in directory.glob("*.png")
        if not p.name.startswith("_")
    ]

    if not png_files:
        print(f"  No PNG files found in {directory}")
        return

    palette_dirs = {}
    for name in PALETTE_NAMES:
        d = directory / name
        d.mkdir(exist_ok=True)
        palette_dirs[name] = d

    print(f"Processing {len(png_files)} icons in {directory.name}/")

    for i, png_path in enumerate(sorted(png_files), 1):
        img = Image.open(png_path)
        source = detect_palette(img)

        for target_name, target_dir in palette_dirs.items():
            converted = convert_palette(img, source, target_name)
            converted.save(target_dir / png_path.name, "PNG")

        if i % 50 == 0 or i == len(png_files):
            print(f"  {i}/{len(png_files)} done")

    print(f"  → palette variants written to {list(palette_dirs.keys())}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    repo_root = Path(__file__).parent.parent
    icons_dir = repo_root / "victoria3-icons-png" / "production_method_icons"

    if not icons_dir.is_dir():
        sys.exit(f"Icons directory not found: {icons_dir}")


    process_directory(icons_dir)

    unused_dir = icons_dir / "unused"
    if unused_dir.is_dir():
        process_directory(unused_dir)

    print("\nDone.")
