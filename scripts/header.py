"""Generate GitHub profile README header SVG with pixel-art contribution portrait and animated name."""

from collections import deque
import colorsys
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

from common import PX_CSS, ACCENT, ASSETS, BG, CELL, GAP, GRID, MUTED, PANEL, REDS, TEXT, W, esc, svg, write

H = 300
SRC_PORTRAIT = ASSETS / 'src' / 'portrait.jpg'

FONT_5X7 = {
    'A': [
        '.XXX.',
        'X...X',
        'X...X',
        'XXXXX',
        'X...X',
        'X...X',
        'X...X',
    ],
    'D': [
        'XXXX.',
        'X...X',
        'X...X',
        'X...X',
        'X...X',
        'X...X',
        'XXXX.',
    ],
    'I': [
        'XXXXX',
        '..X..',
        '..X..',
        '..X..',
        '..X..',
        '..X..',
        'XXXXX',
    ],
    'L': [
        'X....',
        'X....',
        'X....',
        'X....',
        'X....',
        'X....',
        'XXXXX',
    ],
    'P': [
        'XXXX.',
        'X...X',
        'X...X',
        'XXXX.',
        'X....',
        'X....',
        'X....',
    ],
    'R': [
        'XXXX.',
        'X...X',
        'X...X',
        'XXXX.',
        'X.X..',
        'X..X.',
        'X...X',
    ],
    'S': [
        '.XXXX',
        'X....',
        'X....',
        '.XXX.',
        '....X',
        '....X',
        'XXXX.',
    ],
    'T': [
        'XXXXX',
        '..X..',
        '..X..',
        '..X..',
        '..X..',
        '..X..',
        '..X..',
    ],
    'U': [
        'X...X',
        'X...X',
        'X...X',
        'X...X',
        'X...X',
        'X...X',
        '.XXX.',
    ],
    'Y': [
        'X...X',
        'X...X',
        '.X.X.',
        '..X..',
        '..X..',
        '..X..',
        '..X..',
    ],
}


def is_backdrop_pixel(r: int, g: int, b: int, y_frac: float = 0.0) -> bool:
    """Detect studio blue/cyan or dark-cool backdrop pixels while preserving black shirt shoulders."""
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    deg = h * 360.0
    # Saturated cyan/blue studio gradient
    if 170.0 <= deg <= 240.0 and s > 0.28 and (b - r) > 8:
        return True
    # Dark cool upper backdrop (above shoulder line only, so dark shirt stays foreground)
    if y_frac < 0.72 and v < 0.14 and (b - r) >= 3 and g >= r:
        return True
    return False


def build_backdrop_mask(img: Image.Image) -> list[list[bool]]:
    """Flood-fill backdrop from top, left, and right edges to keep interior darks intact."""
    w, h = img.size
    px = img.load()
    is_bg = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()

    def try_seed(x: int, y: int) -> None:
        if not is_bg[y][x] and is_backdrop_pixel(*px[x, y], y / h):
            is_bg[y][x] = True
            q.append((x, y))

    for x in range(w):
        try_seed(x, 0)
    for y in range(h):
        try_seed(0, y)
        try_seed(w - 1, y)

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not is_bg[ny][nx]:
                if is_backdrop_pixel(*px[nx, ny], ny / h):
                    is_bg[ny][nx] = True
                    q.append((nx, ny))

    return is_bg


def quantize_portrait(path: Path, grid_size: int = 42) -> list[list[int]]:
    """Crop face+hair+shoulders, remove blue backdrop, map luminance to 0..5 levels."""
    im = Image.open(path).convert('RGB')
    w, h = im.size
    # Crop centered around hair + face + shoulders (square)
    crop_box = (
        int(w * 0.06),
        int(h * 0.04),
        int(w * 0.94),
        int(h * 0.92),
    )
    cropped = im.crop(crop_box)

    # Mask backdrop at 2x grid resolution for clean edges
    mask_res = grid_size * 2
    mask_img = cropped.resize((mask_res, mask_res), Image.Resampling.BILINEAR)
    bg_hi = build_backdrop_mask(mask_img)

    # Sharpen before downsampling so eyes, brows, nose, and lips stay crisp
    enhanced = ImageEnhance.Contrast(cropped).enhance(1.22)
    enhanced = enhanced.filter(ImageFilter.UnsharpMask(radius=2.0, percent=135, threshold=2))
    small = enhanced.resize((grid_size, grid_size), Image.Resampling.LANCZOS)
    spx = small.load()

    lum_grid = [[0.0] * grid_size for _ in range(grid_size)]
    fg_mask = [[False] * grid_size for _ in range(grid_size)]
    fg_lums: list[float] = []

    for gy in range(grid_size):
        y_frac = gy / grid_size
        for gx in range(grid_size):
            bg_votes = (
                int(bg_hi[gy * 2][gx * 2])
                + int(bg_hi[gy * 2][gx * 2 + 1])
                + int(bg_hi[gy * 2 + 1][gx * 2])
                + int(bg_hi[gy * 2 + 1][gx * 2 + 1])
            )
            r, g, b = spx[gx, gy]
            if bg_votes >= 3 or (bg_votes >= 2 and is_backdrop_pixel(r, g, b, y_frac)):
                fg_mask[gy][gx] = False
                continue

            fg_mask[gy][gx] = True
            lum = 0.34 * r + 0.56 * g + 0.10 * b
            lum_grid[gy][gx] = lum
            fg_lums.append(lum)

    fg_lums.sort()
    p99 = fg_lums[int(len(fg_lums) * 0.99)] if fg_lums else 230.0
    p99 = max(p99, 140.0)

    # Map foreground luminance to 5 red levels (1..5), keeping background at 0.
    # Balanced gamma preserves dark eyes/brows/hair while keeping highlights on cheeks/forehead/nose.
    levels = [[0] * grid_size for _ in range(grid_size)]
    # Equalise: each red level gets an equal share of foreground squares, so facial features stay legible.
    qs = [fg_lums[int(len(fg_lums) * q)] for q in (0.2, 0.4, 0.6, 0.8)] if fg_lums else [50, 100, 150, 200]
    for gy in range(grid_size):
        for gx in range(grid_size):
            if not fg_mask[gy][gx]:
                levels[gy][gx] = 0
                continue
            levels[gy][gx] = 1 + sum(lum_grid[gy][gx] >= t for t in qs)

    return levels


def render_portrait(levels: list[list[int]], ox: int, oy: int, cell: int = 5, gap: int = 1) -> str:
    """Render portrait grid as 6 merged <path> elements (1 empty + 5 red levels)."""
    step = cell + gap
    palette = [GRID] + REDS
    paths: list[list[str]] = [[] for _ in range(len(palette))]

    lit: dict[tuple[int, int], list[str]] = {}
    for gy, row in enumerate(levels):
        y = oy + gy * step
        for gx, lvl in enumerate(row):
            x = ox + gx * step
            if lvl == 0:
                paths[0].append(f'M{x} {y}h{cell}v{cell}h-{cell}z')
            else:
                lit.setdefault(((gx + gy) // 3, lvl), []).append(f'M{x} {y}h{cell}v{cell}h-{cell}z')

    out: list[str] = []
    # Subtle portrait frame panel
    grid_px = len(levels) * step - gap
    pad = 8
    out.append(
        f'<rect x="{ox - pad}" y="{oy - pad}" width="{grid_px + pad * 2}" '
        f'height="{grid_px + pad * 2}" rx="8" fill="{PANEL}" stroke="#21262d" stroke-width="1"/>'
    )
    out.append(f'<path fill="{palette[0]}" d="{"".join(paths[0])}"/>')
    for (band, lvl), cmds in sorted(lit.items()):
        out.append(
            f'<path class="px" fill="{palette[lvl]}" style="animation-delay:{0.05 + band * 0.035:.2f}s" '
            f'd="{"".join(cmds)}"/>'
        )
    return '\n'.join(out)


def text_to_grid(text: str) -> list[list[int]]:
    """Convert uppercase text to 7-row pixel matrix using 5x7 glyphs with 1-col spacing."""
    rows = [[] for _ in range(7)]
    for idx, ch in enumerate(text):
        glyph = FONT_5X7[ch]
        if idx > 0:
            for r in range(7):
                rows[r].append(0)
        for r in range(7):
            rows[r].extend(1 if c == 'X' else 0 for c in glyph[r])
    return rows


def render_pixel_word(
    word: str,
    ox: int,
    oy: int,
    cell: int,
    gap: int,
    delay_start: float,
    col_step: float,
    glow_base: float,
    total_cols: int | None = None,
) -> str:
    """Render a 5x7 pixel word over a merged empty grid with per-column animated red cells."""
    grid = text_to_grid(word)
    cols = max(len(grid[0]), total_cols or 0)
    step = cell + gap
    bg_cmds: list[str] = []
    lit_rects: list[str] = []

    # Subtle deterministic variation across upper red shades like a GitHub contribution graph
    shades = (REDS[3], REDS[4], REDS[3], REDS[4], REDS[2])

    for r, row in enumerate(grid):
        y = oy + r * step
        for c in range(cols):
            x = ox + c * step
            val = row[c] if c < len(row) else 0
            if val == 0:
                bg_cmds.append(f'M{x} {y}h{cell}v{cell}h-{cell}z')
            else:
                if r in (0, 3):
                    fill = REDS[4]
                else:
                    fill = shades[(c * 3 + r * 5) % len(shades)]
                lit_delay = delay_start + c * col_step
                lit_rects.append(
                    f'<rect class="px" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" '
                    f'fill="{fill}" style="animation-delay:{lit_delay + r * 0.02:.2f}s"/>'
                )

    parts = [f'<path fill="{GRID}" d="{"".join(bg_cmds)}"/>']
    parts.extend(lit_rects)
    return '\n'.join(parts)


def build_header() -> str:
    levels = quantize_portrait(SRC_PORTRAIT, grid_size=63)
    portrait_cell, portrait_gap = 3, 1
    portrait_px = 63 * (portrait_cell + portrait_gap) - portrait_gap  # 251 px
    portrait_ox = 28
    portrait_oy = (H - portrait_px) // 2  # 24 px

    right_x = 316

    # ALDI: 23 active cols padded to 40 cols (40 * 13 - 3 = 517 px) to align with SYAPUTRA
    aldi_svg = render_pixel_word(
        'ALDI',
        ox=right_x,
        oy=30,
        cell=CELL,
        gap=GAP,
        delay_start=0.08,
        col_step=0.055,
        glow_base=2.20,
        total_cols=40,
    )

    # SYAPUTRA: 47 cols * 11 - 2 = 515 px, height = 7 * 11 - 2 = 75 px
    syaputra_svg = render_pixel_word(
        'SYAPUTRA',
        ox=right_x,
        oy=134,
        cell=9,
        gap=2,
        delay_start=0.18,
        col_step=0.036,
        glow_base=2.40,
    )

    portrait_svg = render_portrait(
        levels,
        ox=portrait_ox,
        oy=portrait_oy,
        cell=portrait_cell,
        gap=portrait_gap,
    )

    line1 = esc('Data Analyst & BI · Operations, FMCG & Supply Chain Analytics')
    line2 = esc('Surabaya, Indonesia · Digital Business, Telkom University Surabaya')

    style = PX_CSS

    divider_y = 224
    tag1_y = 248
    tag2_y = 270

    body = f"""{style}
<g id="portrait">
{portrait_svg}
</g>
<g id="name-aldi">
{aldi_svg}
</g>
<g id="name-syaputra">
{syaputra_svg}
</g>
<line x1="{right_x}" y1="{divider_y}" x2="{right_x + 517}" y2="{divider_y}" stroke="#21262d" stroke-width="1"/>
<g id="tagline">
  <text x="{right_x}" y="{tag1_y}" fill="{TEXT}" font-size="12.5" font-weight="500">{line1}</text>
  <rect x="{right_x}" y="{tag2_y - 8}" width="7" height="7" rx="1.5" fill="{ACCENT}"/>
  <text x="{right_x + 13}" y="{tag2_y}" fill="{MUTED}" font-size="11.5">{line2}</text>
</g>"""

    return svg(H, body, w=W)


def main() -> None:
    content = build_header()
    out_path = write('header.svg', content)
    size_kb = out_path.stat().st_size / 1024.0
    print(f'Wrote {out_path} ({size_kb:.1f} KB)')


if __name__ == '__main__':
    main()
