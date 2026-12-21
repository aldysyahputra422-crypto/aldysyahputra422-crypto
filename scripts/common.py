"""Shared palette and SVG helpers for the pixel profile cards."""
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
W = 880  # every card is 880px wide so they stack into one column in the README
BG = "#0d1117"
PANEL = "#0f1218"
GRID = "#161b22"  # empty contribution square
REDS = ["#3a0d10", "#6e1018", "#a8141f", "#e01e2b", "#ff3b3b"]  # level 1..4 + highlight
TEXT = "#e6edf3"
MUTED = "#7d8590"
ACCENT = "#ff3b3b"
FONT = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,monospace"
CELL, GAP = 10, 3  # GitHub-like square size and gap


def esc(s: str) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(h: int, body: str, w: int = W) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'font-family="{FONT}">\n<rect width="{w}" height="{h}" rx="12" fill="{BG}"/>\n{body}\n</svg>\n'
    )


def section_title(x: int, y: int, name: str, cmd: str) -> str:
    """Red square + bold name + muted shell command, like `■ about  git log --graph`."""
    return (
        f'<rect x="{x}" y="{y-9}" width="9" height="9" fill="{ACCENT}"/>'
        f'<text x="{x+16}" y="{y}" fill="{TEXT}" font-size="14" font-weight="700">{esc(name)}</text>'
        f'<text x="{x+16+len(name)*9+10}" y="{y}" fill="{MUTED}" font-size="12">{esc(cmd)}</text>'
    )


def write(name: str, content: str) -> Path:
    ASSETS.mkdir(exist_ok=True)
    p = ASSETS / name
    p.write_text(content, encoding="utf-8")
    return p


# Every square fades in once, then stays lit. Delays are set per square (or per group of squares).
PX_CSS = (
    "<style>.px{animation:px-in .34s cubic-bezier(.22,1,.36,1) both}"
    "@keyframes px-in{0%{opacity:0}60%{opacity:1;filter:brightness(1.7)}100%{opacity:1}}"
    "@media (prefers-reduced-motion:reduce){.px{animation:none}}</style>"
)


def px(x: float, y: float, size: float, fill: str, delay: float, rx: float = 2) -> str:
    """One contribution-style square that lights up after `delay` seconds."""
    return (f'<rect class="px" x="{x:g}" y="{y:g}" width="{size:g}" height="{size:g}" rx="{rx:g}" '
            f'fill="{fill}" style="animation-delay:{delay:.2f}s"/>')
