#!/usr/bin/env python3
"""Fetch real GitHub profile stats via GraphQL and render contribution-grid SVGs."""

from datetime import datetime, timezone
import json
import math
import os
import sys
import urllib.error
import urllib.request

from common import (
    ACCENT,
    BG,
    CELL,
    GAP,
    GRID,
    MUTED,
    PANEL,
    REDS,
    TEXT,
    W,
    esc,
    section_title,
    svg,
    write,
)

GITHUB_API = 'https://api.github.com/graphql'
DEFAULT_USER = 'aldysyahputra422-crypto'

BORDER = '#21262d'
LEVEL_COLORS = {
    'NONE': GRID,
    'FIRST_QUARTILE': REDS[0],
    'SECOND_QUARTILE': REDS[1],
    'THIRD_QUARTILE': REDS[2],
    'FOURTH_QUARTILE': REDS[3],
}
LANG_PALETTE = [
    '#ff3b3b',
    '#cc1824',
    '#8f111a',
    '#570d14',
    '#8b6b70',
    '#5a5e66',
    '#30363d',
]

PROFILE_QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
    pullRequests {
      totalCount
    }
    issues {
      totalCount
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, after: $cursor) {
      totalCount
      pageInfo {
        hasNextPage
        endCursor
      }
      nodes {
        isFork
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
            }
          }
        }
      }
    }
  }
}
"""

REPOS_PAGE_QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, after: $cursor) {
      pageInfo {
        hasNextPage
        endCursor
      }
      nodes {
        isFork
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
            }
          }
        }
      }
    }
  }
}
"""


def graphql(token: str, query: str, variables: dict) -> dict:
    payload = json.dumps({'query': query, 'variables': variables}).encode('utf-8')
    req = urllib.request.Request(
        GITHUB_API,
        data=payload,
        headers={
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
            'User-Agent': 'profile-stats-generator',
        },
        method='POST',
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode('utf-8', errors='replace')
        raise RuntimeError(f'GitHub GraphQL HTTP {exc.code}: {detail}') from exc
    if body.get('errors'):
        raise RuntimeError(f"GitHub GraphQL errors: {body['errors']}")
    return body['data']


def fetch_profile(token: str, login: str) -> dict:
    data = graphql(token, PROFILE_QUERY, {'login': login, 'cursor': None})
    user = data.get('user')
    if not user:
        raise RuntimeError(f'GitHub user not found: {login}')

    repo_conn = user['repositories']
    repos = list(repo_conn['nodes'])
    page = repo_conn['pageInfo']
    while page['hasNextPage']:
        more = graphql(token, REPOS_PAGE_QUERY, {'login': login, 'cursor': page['endCursor']})
        conn = more['user']['repositories']
        repos.extend(conn['nodes'])
        page = conn['pageInfo']

    stars = sum(r['stargazerCount'] for r in repos)
    lang_bytes: dict[str, int] = {}
    for repo in repos:
        if repo['isFork']:
            continue
        for edge in repo['languages']['edges']:
            name = edge['node']['name']
            lang_bytes[name] = lang_bytes.get(name, 0) + edge['size']

    cc = user['contributionsCollection']
    return {
        'commits': cc['totalCommitContributions'],
        'prs': user['pullRequests']['totalCount'],
        'issues': user['issues']['totalCount'],
        'stars': stars,
        'repos': repo_conn['totalCount'],
        'calendar': cc['contributionCalendar'],
        'lang_bytes': lang_bytes,
    }


def fmt_int(n: int) -> str:
    return f'{n:,}'


def fmt_date(iso: str, include_year: bool = False) -> str:
    dt = datetime.strptime(iso, '%Y-%m-%d')
    month = dt.strftime('%b')
    if include_year:
        return f'{month} {dt.day}, {dt.year}'
    return f'{month} {dt.day}'


def fmt_range(start: str | None, end: str | None) -> str:
    if not start or not end:
        return 'no active days'
    if start == end:
        return fmt_date(start, include_year=True)
    same_year = start[:4] == end[:4]
    if same_year:
        return f'{fmt_date(start)} - {fmt_date(end)}, {end[:4]}'
    return f'{fmt_date(start, True)} - {fmt_date(end, True)}'


def apportion_languages(lang_bytes: dict[str, int], top_n: int = 6) -> list[tuple[str, float, int]]:
    total = sum(lang_bytes.values())
    if total <= 0:
        return []
    ranked = sorted(lang_bytes.items(), key=lambda kv: (-kv[1], kv[0]))
    entries = ranked[:top_n]
    if len(ranked) > top_n:
        other_bytes = sum(v for _, v in ranked[top_n:])
        if other_bytes > 0:
            entries.append(('other', other_bytes))

    exact = [(name, (size / total) * 100.0) for name, size in entries]
    floors = [int(math.floor(pct)) for _, pct in exact]
    remainder = 100 - sum(floors)
    order = sorted(
        range(len(exact)),
        key=lambda i: (exact[i][1] - floors[i], exact[i][1]),
        reverse=True,
    )
    for idx in order[:remainder]:
        floors[idx] += 1

    return [(exact[i][0], exact[i][1], floors[i]) for i in range(len(exact))]


def render_stats_svg(profile: dict) -> str:
    h = 260
    parts: list[str] = []
    parts.append(section_title(24, 34, 'stats', 'gh api graphql'))

    # Left and right panels
    parts.append(f'<rect x="24" y="50" width="412" height="190" rx="8" fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>')
    parts.append(f'<rect x="452" y="50" width="404" height="190" rx="8" fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>')

    # Left: 5 vertical bars of stacked red squares (log scale)
    bars = [
        ('commits', profile['commits']),
        ('PRs', profile['prs']),
        ('issues', profile['issues']),
        ('stars', profile['stars']),
        ('repos', profile['repos']),
    ]
    max_val = max((v for _, v in bars), default=1)
    max_val = max(max_val, 1)
    max_rows = 9
    bar_cols = 3
    step = CELL + GAP
    bar_w = bar_cols * CELL + (bar_cols - 1) * GAP
    base_y = 204  # bottom edge of lowest row
    x_centers = [76, 152, 228, 304, 380]

    for (label, val), cx in zip(bars, x_centers):
        left_x = cx - bar_w // 2
        if val <= 0:
            lit_rows = 0
        else:
            ratio = math.log10(val + 1) / math.log10(max_val + 1)
            lit_rows = max(1, min(max_rows, round(ratio * max_rows)))

        # Number above column
        top_track_y = base_y - (max_rows * CELL + (max_rows - 1) * GAP)
        val_color = TEXT if val > 0 else MUTED
        parts.append(
            f'<text x="{cx}" y="{top_track_y - 10}" text-anchor="middle" '
            f'fill="{val_color}" font-size="13" font-weight="700">{esc(fmt_int(val))}</text>'
        )

        # Draw 9 rows of 3 squares (bottom-up)
        for r in range(max_rows):
            ry = base_y - CELL - r * step
            if r < lit_rows:
                # Color climbs from REDS[0] at bottom to REDS[4] at top
                shade_idx = min(len(REDS) - 1, int((r / max(max_rows - 1, 1)) * (len(REDS) - 1) + 0.5))
                if r == lit_rows - 1 and lit_rows == max_rows:
                    shade_idx = len(REDS) - 1
                fill = REDS[shade_idx]
            else:
                fill = GRID
            for c in range(bar_cols):
                rx = left_x + c * step
                parts.append(f'<rect x="{rx}" y="{ry}" width="{CELL}" height="{CELL}" rx="2" fill="{fill}"/>')

        # Label below bar
        parts.append(
            f'<text x="{cx}" y="{base_y + 20}" text-anchor="middle" '
            f'fill="{MUTED}" font-size="11">{esc(label)}</text>'
        )

    # Right: 10x10 language square grid + legend
    langs = apportion_languages(profile['lang_bytes'], top_n=6)
    grid_x, grid_y = 472, 82
    parts.append(
        f'<text x="{grid_x}" y="70" fill="{MUTED}" font-size="11">languages (10x10 = 100%)</text>'
    )

    cell_colors: list[str] = []
    for idx, (_, _, count) in enumerate(langs):
        color = LANG_PALETTE[min(idx, len(LANG_PALETTE) - 1)]
        cell_colors.extend([color] * count)
    while len(cell_colors) < 100:
        cell_colors.append(GRID)

    for i in range(100):
        row = i // 10
        col = i % 10
        cx = grid_x + col * step
        cy = grid_y + row * step
        parts.append(
            f'<rect x="{cx}" y="{cy}" width="{CELL}" height="{CELL}" rx="2" fill="{cell_colors[i]}"/>'
        )

    # Legend on the right of the 10x10 grid
    leg_x = 618
    leg_right = 838
    leg_y = 88
    leg_step = 19
    for idx, (name, pct, _) in enumerate(langs):
        color = LANG_PALETTE[min(idx, len(LANG_PALETTE) - 1)]
        y = leg_y + idx * leg_step
        short_name = name if len(name) <= 14 else name[:13] + '.'
        parts.append(f'<rect x="{leg_x}" y="{y - 8}" width="9" height="9" rx="2" fill="{color}"/>')
        parts.append(f'<text x="{leg_x + 15}" y="{y}" fill="{TEXT}" font-size="11">{esc(short_name)}</text>')
        parts.append(
            f'<text x="{leg_right}" y="{y}" text-anchor="end" fill="{MUTED}" font-size="11">{pct:.1f}%</text>'
        )

    return svg(h, '\n'.join(parts))


def compute_streaks(days: list[dict]) -> tuple[dict, dict]:
    # Longest streak
    best_len = 0
    best_start = None
    best_end = None
    cur_len = 0
    cur_start = None
    for d in days:
        if d['contributionCount'] > 0:
            if cur_len == 0:
                cur_start = d['date']
            cur_len += 1
            if cur_len > best_len:
                best_len = cur_len
                best_start = cur_start
                best_end = d['date']
        else:
            cur_len = 0

    # Current streak (consecutive days up to today or yesterday)
    idx = len(days) - 1
    if idx >= 0 and days[idx]['contributionCount'] == 0 and idx > 0 and days[idx - 1]['contributionCount'] > 0:
        idx -= 1

    c_len = 0
    c_end = days[idx]['date'] if idx >= 0 and days[idx]['contributionCount'] > 0 else None
    c_start = c_end
    while idx >= 0 and days[idx]['contributionCount'] > 0:
        c_start = days[idx]['date']
        c_len += 1
        idx -= 1

    return (
        {'length': c_len, 'start': c_start, 'end': c_end},
        {'length': best_len, 'start': best_start, 'end': best_end},
    )


def render_streak_svg(profile: dict) -> str:
    cal = profile['calendar']
    weeks = cal['weeks'][-53:]
    days = [d for w in weeks for d in w['contributionDays']]
    total_contribs = cal['totalContributions']
    max_day_count = max((d['contributionCount'] for d in days), default=0)
    current_streak, longest_streak = compute_streaks(days)

    cal_box = 11
    cal_gap = 3
    cal_step = cal_box + cal_gap  # 14px
    cal_x = 84
    cal_y = 84
    h = 286

    parts: list[str] = []
    parts.append(
        '<style>\n'
        '  @keyframes colReveal {\n'
        '    from { opacity: 0; }\n'
        '    to { opacity: 1; }\n'
        '  }\n'
        '  .cal-col {\n'
        '    animation: colReveal 0.35s ease-out both;\n'
        '  }\n'
        '  @media (prefers-reduced-motion: reduce) {\n'
        '    .cal-col { animation: none; opacity: 1; }\n'
        '  }\n'
        '</style>'
    )

    parts.append(section_title(24, 34, 'streak', 'git log --since=1.year'))

    # Top-right compact legend for intensity levels
    legend_colors = [GRID, REDS[0], REDS[1], REDS[2], REDS[3], REDS[4]]
    leg_end_x = 856
    parts.append(f'<text x="{leg_end_x - 106}" y="33" text-anchor="end" fill="{MUTED}" font-size="10">less</text>')
    for i, color in enumerate(legend_colors):
        lx = leg_end_x - 100 + i * 12
        parts.append(f'<rect x="{lx}" y="25" width="9" height="9" rx="2" fill="{color}"/>')
    parts.append(f'<text x="{leg_end_x - 24}" y="33" fill="{MUTED}" font-size="10">peak</text>')

    # Calendar panel
    parts.append(f'<rect x="24" y="50" width="832" height="142" rx="8" fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>')

    # Month labels across the 53 weeks
    seen_month = None
    last_label_x = -100
    for w_idx, week in enumerate(weeks):
        if not week['contributionDays']:
            continue
        first_day = week['contributionDays'][0]['date']
        ym = first_day[:7]
        if ym != seen_month:
            seen_month = ym
            x = cal_x + w_idx * cal_step
            if x - last_label_x >= 26:
                month_name = datetime.strptime(first_day, '%Y-%m-%d').strftime('%b')
                parts.append(f'<text x="{x}" y="{cal_y - 10}" fill="{MUTED}" font-size="10">{esc(month_name)}</text>')
                last_label_x = x

    # Day labels: Mon (row 1), Wed (row 3), Fri (row 5)
    for row_idx, day_name in ((1, 'Mon'), (3, 'Wed'), (5, 'Fri')):
        dy = cal_y + row_idx * cal_step + 9
        parts.append(f'<text x="{cal_x - 10}" y="{dy}" text-anchor="end" fill="{MUTED}" font-size="10">{day_name}</text>')

    # 53 weeks x 7 days grid, animated per column left-to-right once
    for w_idx, week in enumerate(weeks):
        delay = w_idx * 0.032
        col_rects: list[str] = []
        x = cal_x + w_idx * cal_step
        for d_idx, day in enumerate(week['contributionDays']):
            y = cal_y + d_idx * cal_step
            cnt = day['contributionCount']
            if max_day_count > 0 and cnt == max_day_count:
                fill = REDS[4]
            else:
                fill = LEVEL_COLORS.get(day['contributionLevel'], GRID)
            col_rects.append(
                f'<rect x="{x}" y="{y}" width="{cal_box}" height="{cal_box}" rx="2" fill="{fill}">'
                f'<title>{esc(day["date"])}: {cnt}</title></rect>'
            )
        parts.append(
            f'<g class="cal-col" style="animation-delay:{delay:.3f}s">{"".join(col_rects)}</g>'
        )

    # Bottom summary strip: 3 equal cards (Total, Current Streak, Longest Streak)
    first_date = days[0]['date'] if days else None
    last_date = days[-1]['date'] if days else None
    card_y = 204
    card_h = 64
    card_w = 268
    card_xs = [24, 306, 588]

    cards = [
        (
            'total contributions',
            fmt_int(total_contribs),
            fmt_range(first_date, last_date),
            TEXT,
        ),
        (
            'current streak',
            f"{current_streak['length']} {'day' if current_streak['length'] == 1 else 'days'}",
            fmt_range(current_streak['start'], current_streak['end']),
            ACCENT if current_streak['length'] > 0 else MUTED,
        ),
        (
            'longest streak',
            f"{longest_streak['length']} {'day' if longest_streak['length'] == 1 else 'days'}",
            fmt_range(longest_streak['start'], longest_streak['end']),
            TEXT,
        ),
    ]

    for (title, val, sub, val_color), cx in zip(cards, card_xs):
        parts.append(
            f'<rect x="{cx}" y="{card_y}" width="{card_w}" height="{card_h}" rx="8" '
            f'fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{cx + 16}" y="{card_y + 20}" fill="{MUTED}" font-size="11">{esc(title)}</text>'
        )
        parts.append(
            f'<text x="{cx + 16}" y="{card_y + 42}" fill="{val_color}" font-size="18" font-weight="700">{esc(val)}</text>'
        )
        parts.append(
            f'<text x="{cx + card_w - 16}" y="{card_y + 42}" text-anchor="end" fill="{MUTED}" font-size="10">{esc(sub)}</text>'
        )

    return svg(h, '\n'.join(parts))


def render_push_svg(profile: dict) -> str:
    total_contribs = profile['calendar']['totalContributions']
    today = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    h = 136

    parts: list[str] = []
    parts.append(
        '<style>\n'
        '  @keyframes fillCell {\n'
        '    from { opacity: 0; }\n'
        '    to { opacity: 1; }\n'
        '  }\n'
        '  .p-cell {\n'
        '    animation: fillCell 0.16s ease-out both;\n'
        '  }\n'
        '  @media (prefers-reduced-motion: reduce) {\n'
        '    .p-cell { animation: none; opacity: 1; }\n'
        '  }\n'
        '</style>'
    )

    parts.append(f'<rect x="24" y="18" width="832" height="100" rx="8" fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>')

    # Line 1: $ git push origin main
    parts.append(
        f'<text x="48" y="44" font-size="13">'
        f'<tspan fill="{ACCENT}" font-weight="700">$</tspan>'
        f'<tspan fill="{TEXT}"> git push origin main</tspan>'
        f'</text>'
    )

    # Line 2: Writing objects: 100% (N/N), done.
    parts.append(
        f'<text x="48" y="64" fill="{MUTED}" font-size="12">'
        f'Writing objects: 100% ({total_contribs}/{total_contribs}), done.'
        f'</text>'
    )

    # 60-box animated red progress bar
    boxes = 60
    box_w = 10
    box_gap = 3
    step = box_w + box_gap
    bar_w = boxes * box_w + (boxes - 1) * box_gap  # 777px
    bar_x = (W - bar_w) // 2  # 51px
    bar_y = 76

    # Background grid track
    for i in range(boxes):
        x = bar_x + i * step
        parts.append(f'<rect x="{x}" y="{bar_y}" width="{box_w}" height="{box_w}" rx="2" fill="{GRID}"/>')

    # Animated red fill cells
    for i in range(boxes):
        x = bar_x + i * step
        delay = i * 0.032
        shade = REDS[min(len(REDS) - 1, int((i / (boxes - 1)) * (len(REDS) - 1) + 0.5))]
        parts.append(
            f'<rect class="p-cell" x="{x}" y="{bar_y}" width="{box_w}" height="{box_w}" '
            f'rx="2" fill="{shade}" style="animation-delay:{delay:.3f}s"/>'
        )

    # Footer muted text
    parts.append(
        f'<text x="48" y="106" fill="{MUTED}" font-size="10">'
        f'updated {today} (daily via GitHub Actions)'
        f'</text>'
    )

    return svg(h, '\n'.join(parts))


def main() -> int:
    token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    if not token:
        print('Error: GITHUB_TOKEN environment variable is required.', file=sys.stderr)
        return 1

    login = os.environ.get('GITHUB_USER', DEFAULT_USER)
    profile = fetch_profile(token, login)

    p1 = write('stats.svg', render_stats_svg(profile))
    p2 = write('streak.svg', render_streak_svg(profile))
    p3 = write('push.svg', render_push_svg(profile))

    for p in (p1, p2, p3):
        size_kb = p.stat().st_size / 1024
        print(f'wrote {p} ({size_kb:.1f} KB)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
