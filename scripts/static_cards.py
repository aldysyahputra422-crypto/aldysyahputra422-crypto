"""About, stack, project and link cards. Facts here change rarely, so they are edited by hand."""
from pathlib import Path

from common import PX_CSS, ACCENT, GRID, MUTED, REDS, TEXT, W, esc, section_title, px, svg, write

# ---------------------------------------------------------------- about
LOG = [
    ("102b23e", "HEAD -> main", "shipped Project 11: anonymized IQC/CAR case, dashboard and demo video", "Dec 21"),
    ("a17e445", "", "merged Analytics Lab: 10 public case studies, raw data to decision", "Dec 20"),
    ("97ee4fa", "", "built Jatim Park 1 Control Tower (case study, simulated data)", "Dec 20"),
    ("76d7fe8", "", "launched portfolio site: aldisyaputra-portfolio.vercel.app", "Dec 08"),
    ("b54816f", "", "built Scope 3 supplier carbon and ESG orchestrator (MVP)", "Dec 03"),
    ("3293e0e", "", "built FMCG S&OP Integrity on Odoo 18 (175 automated tests)", "Dec 01"),
    ("67b6468", "", "init: Digital Business, Telkom University Surabaya · founder, Sobat Ambis", "Nov 23"),
]


def about() -> str:
    top, step = 62, 30
    h = top + step * (len(LOG) - 1) + 40
    b = [section_title(28, 34, "about", "git log --oneline --graph")]
    x0 = 44
    b.append(f'<line x1="{x0}" y1="{top}" x2="{x0}" y2="{top + step * (len(LOG) - 1)}" stroke="{REDS[1]}" stroke-width="2"/>')
    for i, (sha, ref, msg, date) in enumerate(LOG):
        y = top + i * step
        b.append(
            f'<g class="row" style="animation-delay:{0.15 * i:.2f}s">'
            + px(x0 - 6, y - 6, 12, ACCENT if i == 0 else REDS[3], 0.15 * i, 0)
            + f'<text x="{x0 + 20}" y="{y + 4}" font-size="13"><tspan fill="{ACCENT}">{sha}</tspan>'
            + (f'<tspan fill="{TEXT}" font-weight="700"> ({esc(ref)})</tspan>' if ref else "")
            + f'<tspan fill="{TEXT}"> {esc(msg)}</tspan></text>'
            f'<text x="{W - 28}" y="{y + 4}" font-size="11" fill="{MUTED}" text-anchor="end">{date}</text></g>'
        )
    css = (
        "<style>.row{animation:in .5s ease-out both}"
        "@keyframes in{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:none}}"
        "@media (prefers-reduced-motion:reduce){.row{animation:none}}</style>"
    )
    return svg(h, PX_CSS + css + "".join(b))


# ---------------------------------------------------------------- stack
ICONS = Path(__file__).resolve().parent.parent / "assets" / "src" / "icons"
# (icon file, label, brand colour for single-colour Simple Icons; None keeps the file's own colours)
STACK = [
    ("postgresql", "PostgreSQL", "#4169E1"), ("sqlite", "SQLite", "#0F80CC"), ("python", "Python", "#3776AB"),
    ("excel", "Excel", None), ("googlesheets", "Google Sheets", "#34A853"), ("lookerstudio", "Looker Studio", None),
    ("powerbi", "Power BI", None), ("diagramsdotnet", "draw.io", "#F08705"), ("odoo", "Odoo 18", "#A3779A"),
    ("n8n", "n8n", "#EA4B71"), ("googleappsscript", "Apps Script", "#4285F4"), ("git", "Git", "#F05032"),
]
N = 24  # each logo is redrawn as an N x N grid of contribution squares


def pixel_logo(name: str, mono: bool, x: float, y: float, size: float, t0: float) -> str:
    """Rasterise the original logo to N x N red squares that light up as a diagonal wave."""
    import io

    import cairosvg
    from PIL import Image

    src = (ICONS / f"{name}.svg").read_text(encoding="utf-8")
    if mono:
        src = src.replace("<svg ", '<svg fill="#ffffff" ', 1)
    png = cairosvg.svg2png(bytestring=src.encode(), output_width=N * 12)
    art = Image.open(io.BytesIO(png)).convert("RGBA")
    art = art.crop(art.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox())
    k = N * 12 / max(art.size)
    art = art.resize((max(1, round(art.width * k)), max(1, round(art.height * k))), Image.LANCZOS)
    sq = Image.new("RGBA", (N * 12, N * 12))
    sq.paste(art, ((N * 12 - art.width) // 2, (N * 12 - art.height) // 2))
    im = sq.resize((N, N), Image.BOX)

    cells = []
    for j in range(N):
        for i in range(N):
            r, g, b_, a = im.getpixel((i, j))
            if a < 60:
                continue
            lum = 0.3 * r + 0.59 * g + 0.11 * b_
            grey = max(r, g, b_) - min(r, g, b_) < 90  # unsaturated pixel, i.e. a white mark
            cells.append((i, j, a, lum, grey))
    if not mono and cells:  # multi-colour logos: brightness order becomes red shade order
        ls = sorted(c[3] for c in cells)
        qs = [ls[int(len(ls) * q)] for q in (0.3, 0.6, 0.85)]
        has_mark = sum(g and lum > 150 for *_, lum, g in cells) >= 12
    groups: dict[tuple[int, str], list[str]] = {}
    c = size / N
    for i, j, a, lum, grey in cells:
        if mono:
            if a < 128:
                continue
            shade = REDS[4] if (i * 7 + j * 3) % 6 else REDS[3]
        else:
            if a < 128:
                shade = REDS[0]
            elif grey and lum > 150:  # white marks inside a logo (the Excel X) become the brightest red
                shade = ACCENT
            else:
                shade = REDS[min(2, sum(lum >= q for q in qs))] if has_mark else REDS[min(3, sum(lum >= q for q in qs) + 1)]
        groups.setdefault(((i + j) // 2, shade), []).append(
            f"M{x + i * c:.2f} {y + j * c:.2f}h{c - 0.6:.2f}v{c - 0.6:.2f}h-{c - 0.6:.2f}z")
    return "".join(
        f'<path class="px" fill="{f}" style="animation-delay:{t0 + band * 0.04:.2f}s" d="{"".join(d)}"/>'
        for (band, f), d in sorted(groups.items()))


def stack() -> str:
    cols, tw, th = 6, 132, 104
    x0, y0 = 28, 56
    b = [section_title(28, 34, "stack", "ls ~/stack | wc -l  # 12")]
    for i, (icon, name, colour) in enumerate(STACK):
        cx, cy = x0 + (i % cols) * (tw + 6), y0 + (i // cols) * (th + 10)
        size = 60
        b.append(
            f'<g><rect x="{cx}" y="{cy}" width="{tw}" height="{th}" rx="6" fill="#11161d" stroke="{GRID}"/>'
            + pixel_logo(icon, colour is not None, cx + (tw - size) / 2, cy + 12, size, 0.1 + 0.07 * i)
            + f'<text x="{cx + tw / 2}" y="{cy + th - 12}" font-size="11" fill="{MUTED}" text-anchor="middle">{esc(name)}</text></g>'
        )
    return svg(y0 + 2 * (th + 10) + 14, PX_CSS + "".join(b))


# ---------------------------------------------------------------- projects
PROJECTS = [
    ("aldi-analytics-lab", "11 business cases from raw data to decision: SQL, Sheets, draw.io ERD, Looker Studio, one-page summary, demo video. Simulated cases are labelled.", ["Python", "PostgreSQL", "Looker Studio"]),
    ("fmcg-sop-integrity", "Odoo 18 addon: margin and forecast guard, credit and shelf-life holds, exception register with segregation of duties. 175 automated tests.", ["Python", "Odoo 18"]),
    ("jatim-park-control-tower", "Case study, not an official JTP1 system: 54 indicators on one screen, with a source shown for every number. Simulated data.", ["TypeScript", "React", "Vite"]),
    ("control-tower", "East Java cold-storage control tower: FEFO expiry, warehouse temperature, rupiah stock-at-risk across 4 fictional warehouses.", ["Next.js", "PostgreSQL", "Python"]),
    ("scope3-orchestrator", "Supplier carbon and ESG orchestrator: supplier portal, n8n workflows, GHG Protocol carbon engine, executive dashboard.", ["TypeScript", "n8n"]),
    ("sobat-ambis-business-data-analytics", "Sobat Ambis learning materials: Business Data Analytics, from business problems to data-driven decisions.", ["Python", "Teaching"]),
]


def wrap(text: str, n: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur]


def project(name: str, desc: str, tags: list[str]) -> str:
    w, h = 410, 150
    b = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="none" stroke="{GRID}" stroke-width="2"/>',
        px(20, 22, 10, ACCENT, 0.2, 1),
        f'<text x="40" y="32" font-size="14" font-weight="700" fill="{ACCENT}">{esc(name)}</text>',
    ]
    for i, line in enumerate(wrap(desc, 53)[:4]):
        b.append(f'<text x="20" y="{58 + i * 17}" font-size="11.5" fill="{TEXT}" opacity=".86">{esc(line)}</text>')
    x = 20
    for t in tags:
        b.append(px(x, h - 26, 8, REDS[3], 0.3 + 0.08 * len(b), 1) + f'<text x="{x + 13}" y="{h - 18}" font-size="11" fill="{MUTED}">{esc(t)}</text>')
        x += 13 + len(t) * 7 + 18
    return svg(h, PX_CSS + "".join(b), w)


def projects_title() -> str:
    return svg(48, section_title(28, 30, "projects", "gh repo list --pinned"))


# ---------------------------------------------------------------- links
LINKS = [("portfolio", "aldisyaputra-portfolio"), ("linkedin", "in/aldisyaputra"),
         ("analytics-lab", "11 public case studies"), ("email", "aldysyahputra422@gmail")]


def link(name: str, sub: str) -> str:
    w, h = 203, 58
    return svg(h, PX_CSS + (
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="9" fill="none" stroke="{GRID}" stroke-width="2"/>'
        + px(16, 18, 9, ACCENT, 0.2, 1)
        + f'<text x="32" y="27" font-size="13" font-weight="700" fill="{TEXT}">{esc(name)}</text>'
        f'<text x="16" y="45" font-size="10.5" fill="{MUTED}">{esc(sub)}</text>'), w)


if __name__ == "__main__":
    write("about.svg", about())
    write("stack.svg", stack())
    write("projects.svg", projects_title())
    for n, d, t in PROJECTS:
        write(f"p-{n}.svg", project(n, d, t))
    for n, s in LINKS:
        write(f"link-{n}.svg", link(n, s))
    print("ok")
