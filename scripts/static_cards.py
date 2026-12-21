"""About, stack, project and link cards. Facts here change rarely, so they are edited by hand."""
from common import ACCENT, GRID, MUTED, REDS, TEXT, W, esc, section_title, svg, write

FONT5x7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
}


def glyphs(text: str, x: float, y: float, px: float, fill: str) -> str:
    rects = []
    for ci, ch in enumerate(text):
        for r, row in enumerate(FONT5x7[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    rects.append(f"M{x + (ci * 6 + c) * px:.1f} {y + r * px:.1f}h{px - 0.6:.1f}v{px - 0.6:.1f}h-{px - 0.6:.1f}z")
    return f'<path d="{"".join(rects)}" fill="{fill}"/>'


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
            f'<rect x="{x0 - 6}" y="{y - 6}" width="12" height="12" fill="{ACCENT if i == 0 else REDS[3]}"/>'
            f'<text x="{x0 + 20}" y="{y + 4}" font-size="13"><tspan fill="{ACCENT}">{sha}</tspan>'
            + (f'<tspan fill="{TEXT}" font-weight="700"> ({esc(ref)})</tspan>' if ref else "")
            + f'<tspan fill="{TEXT}"> {esc(msg)}</tspan></text>'
            f'<text x="{W - 28}" y="{y + 4}" font-size="11" fill="{MUTED}" text-anchor="end">{date}</text></g>'
        )
    css = (
        "<style>.row{animation:in .5s ease-out both}"
        "@keyframes in{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:none}}"
        "@media (prefers-reduced-motion:reduce){.row{animation:none}}</style>"
    )
    return svg(h, css + "".join(b))


# ---------------------------------------------------------------- stack
STACK = [
    ("SQL", "SQL"), ("PG", "PostgreSQL"), ("PY", "Python"), ("XL", "Excel"), ("GS", "Google Sheets"), ("LS", "Looker Studio"),
    ("BI", "Power BI"), ("DIO", "draw.io"), ("ODO", "Odoo 18"), ("N8N", "n8n"), ("GAS", "Apps Script"), ("GIT", "Git"),
]


def stack() -> str:
    cols, tw, th = 6, 132, 96
    x0, y0 = 28, 56
    b = [section_title(28, 34, "stack", "ls ~/stack | wc -l  # 12")]
    for i, (code, name) in enumerate(STACK):
        cx, cy = x0 + (i % cols) * (tw + 6), y0 + (i // cols) * (th + 10)
        px = 4.2 if len(code) == 3 else 5
        gw = (len(code) * 6 - 1) * px
        b.append(
            f'<g class="t" style="animation-delay:{0.06 * i:.2f}s">'
            f'<rect x="{cx}" y="{cy}" width="{tw}" height="{th}" rx="6" fill="{GRID}"/>'
            + glyphs(code, cx + (tw - gw) / 2, cy + 18, px, REDS[3 if i % 2 else 4])
            + f'<text x="{cx + tw / 2}" y="{cy + th - 12}" font-size="11" fill="{MUTED}" text-anchor="middle">{esc(name)}</text></g>'
        )
    css = (
        "<style>.t{animation:pop .45s ease-out both}"
        "@keyframes pop{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}"
        "@media (prefers-reduced-motion:reduce){.t{animation:none}}</style>"
    )
    return svg(y0 + 2 * (th + 10) + 14, css + "".join(b))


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
    w, h = 432, 150
    b = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="none" stroke="{GRID}" stroke-width="2"/>',
        f'<rect x="20" y="22" width="10" height="10" fill="none" stroke="{ACCENT}" stroke-width="2"/>',
        f'<text x="40" y="32" font-size="14" font-weight="700" fill="{ACCENT}">{esc(name)}</text>',
    ]
    for i, line in enumerate(wrap(desc, 56)[:4]):
        b.append(f'<text x="20" y="{58 + i * 17}" font-size="11.5" fill="{TEXT}" opacity=".86">{esc(line)}</text>')
    x = 20
    for t in tags:
        b.append(f'<rect x="{x}" y="{h - 26}" width="8" height="8" fill="{REDS[3]}"/>'
                 f'<text x="{x + 13}" y="{h - 18}" font-size="11" fill="{MUTED}">{esc(t)}</text>')
        x += 13 + len(t) * 7 + 18
    return svg(h, "".join(b), w)


def projects_title() -> str:
    return svg(48, section_title(28, 30, "projects", "gh repo list --pinned"))


# ---------------------------------------------------------------- links
LINKS = [("portfolio", "aldisyaputra-portfolio"), ("linkedin", "in/aldisyaputra"),
         ("analytics-lab", "10 case studies + P11"), ("email", "aldysyahputra422@gmail")]


def link(name: str, sub: str) -> str:
    w, h = 211, 58
    return svg(h, (
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="9" fill="none" stroke="{GRID}" stroke-width="2"/>'
        f'<rect x="16" y="18" width="9" height="9" fill="{ACCENT}"/>'
        f'<text x="32" y="27" font-size="13" font-weight="700" fill="{TEXT}">{esc(name)}</text>'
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
