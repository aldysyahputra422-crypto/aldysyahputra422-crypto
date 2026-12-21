# Pixel profile spec (shared by all agents)

Goal: rebuild the GitHub profile README of `aldysyahputra422-crypto` in a "built out of contribution squares" style: black background (#0d1117), red squares (palette in `scripts/common.py`), monospace text, one column of 880px-wide SVG cards stacked in README.md.

Positioning (must match LinkedIn, do not invent anything): **Data Analyst & BI · Operations, FMCG & Supply Chain Analytics**. Digital Business student, Telkom University Surabaya. Surabaya, Indonesia. 10 public case studies in Analytics Lab (+ Project 11 anonymized real IQC/CAR case).

Cards (each `scripts/<x>.py` writes `assets/<x>.svg`, Python 3 stdlib + Pillow only):
| Card | Script | Owner |
|---|---|---|
| header.svg: pixel portrait (from `assets/src/portrait.jpg`) as red squares + name "ALDI SYAPUTRA" in pixel letters made of squares that light up, tagline, location | `scripts/header.py` | agent A |
| stats.svg (commits/PRs/issues/stars/repos as bars of squares + languages grid), streak.svg (contribution calendar of last 365 days in red squares, total, current streak, longest streak), push.svg (`$ git push origin main` + "Writing objects: 100% (N/N), done." where N = total contributions, progress bar of squares) | `scripts/stats.py` + `.github/workflows/update.yml` (daily cron + workflow_dispatch, commits `assets/` if changed) | agent B |
| about.svg (git log --graph of milestones), stack.svg, projects.svg, README.md | `scripts/static_cards.py` | parent |

Rules: no emoji, no external fonts or images fetched at view time (GitHub proxies README images; embed everything inline). Animations only with CSS @keyframes or SMIL inside the SVG, subtle, and the final state must be readable when animations are off. Every number must come from real data (GitHub API or provided facts). Keep each SVG under ~400 KB.
