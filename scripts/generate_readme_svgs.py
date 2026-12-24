#!/usr/bin/env python3
"""Generate retro pixel-art GitHub profile README SVG cards for meettomar07.

Pure Python standard library (zero external dependencies) so GitHub Actions
can refresh stats and live commits automatically in seconds.
"""

from __future__ import annotations

import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
USERNAME = os.environ.get("GITHUB_USERNAME", "meettomar07")
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

# ---------------------------------------------------------------------------
# Featured Repositories (curated descriptions; stars & language fetched live)
# ---------------------------------------------------------------------------
FEATURED_REPOS = [
    {
        "name": "WorldSim",
        "filename": "repo-worldsim.svg",
        "title": "WorldSim",
        "description": [
            "Deterministic multi-agent ecosystem sim",
            "with Q-learning, BFS planning & viewer.",
        ],
        "fallback_lang": "Python",
        "icon": "worldsim",
    },
    {
        "name": "FinPilot",
        "filename": "repo-finpilot.svg",
        "title": "FinPilot",
        "description": [
            "AI-powered financial decision platform",
            "with Gemini insights & forecasts.",
        ],
        "fallback_lang": "TypeScript",
        "icon": "finpilot",
    },
    {
        "name": "agent",
        "filename": "repo-agent.svg",
        "title": "agent",
        "description": [
            "Monitors Indian exam portals, extracts",
            "facts & drafts articles for review.",
        ],
        "fallback_lang": "Python",
        "icon": "agent",
    },
    {
        "name": "hospital_triage_env",
        "filename": "repo-hospital.svg",
        "title": "hospital_triage_env",
        "description": [
            "RL environment for hospital triage,",
            "doctor allocation & emergencies.",
        ],
        "fallback_lang": "Python",
        "icon": "hospital",
    },
]

# ---------------------------------------------------------------------------
# 5x7 crisp bitmap pixel font (uppercase, digits, punctuation)
# Guarantees authentic pixel lettering even on GitHub's camo SVG proxy
# where external webfonts are blocked.
# ---------------------------------------------------------------------------
PIXEL_FONT: dict[str, list[str]] = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", ".#.#.", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "#.#.#", "#.#.#", "##..#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["#...#", "#...#", "#...#", "#####", "....#", "....#", "....#"],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}


def pixel_text_width(text: str, scale: int, spacing: int = 1) -> int:
    width = 0
    chars = list(text.upper())
    for i, ch in enumerate(chars):
        glyph = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
        width += len(glyph[0]) * scale
        if i < len(chars) - 1:
            width += spacing * scale
    return width


def render_pixel_text(
    text: str,
    x: float,
    y: float,
    scale: int,
    fill: str,
    spacing: int = 1,
    align: str = "left",
    extra_attr: str = "",
) -> str:
    total_w = pixel_text_width(text, scale, spacing)
    if align == "center":
        start_x = x - total_w / 2
    elif align == "right":
        start_x = x - total_w
    else:
        start_x = x

    rects: list[str] = []
    cur_x = start_x
    for ch in text.upper():
        glyph = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
        gw = len(glyph[0])
        for ry, row in enumerate(glyph):
            rx = 0
            while rx < gw:
                if row[rx] == "#":
                    run = 1
                    while rx + run < gw and row[rx + run] == "#":
                        run += 1
                    rects.append(
                        f'<rect x="{cur_x + rx * scale:.1f}" y="{y + ry * scale:.1f}" '
                        f'width="{run * scale}" height="{scale}"/>'
                    )
                    rx += run
                else:
                    rx += 1
        cur_x += (gw + spacing) * scale
    attr = f" {extra_attr}" if extra_attr else ""
    return f'<g fill="{fill}" shape-rendering="crispEdges"{attr}>{"".join(rects)}</g>'


def render_pixel_sprite(
    rows: list[str],
    palette: dict[str, str],
    x: float,
    y: float,
    scale: int,
) -> str:
    """Render a pixel grid merging horizontal runs of identical colors."""
    rects: list[str] = []
    for ry, row in enumerate(rows):
        rx = 0
        n = len(row)
        while rx < n:
            ch = row[rx]
            color = palette.get(ch)
            if color:
                run = 1
                while rx + run < n and row[rx + run] == ch:
                    run += 1
                rects.append(
                    f'<rect x="{x + rx * scale:.1f}" y="{y + ry * scale:.1f}" '
                    f'width="{run * scale}" height="{scale}" fill="{color}"/>'
                )
                rx += run
            else:
                rx += 1
    return f'<g shape-rendering="crispEdges">{"".join(rects)}</g>'


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def truncate(text: str, max_len: int) -> str:
    text = " ".join(text.split())
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rstrip() + "…"


def format_count(n: int) -> str:
    if n >= 1000:
        v = n / 1000.0
        return f"{v:.1f}K".replace(".0K", "K")
    return str(n)


# ---------------------------------------------------------------------------
# GitHub Data Fetching
# ---------------------------------------------------------------------------
def http_get_text(url: str, headers: dict[str, str] | None = None) -> str:
    req_headers = {"User-Agent": "meettomar07-retro-readme-generator"}
    if TOKEN:
        req_headers["Authorization"] = f"Bearer {TOKEN}"
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def http_get_json(url: str) -> Any:
    return json.loads(http_get_text(url, {"Accept": "application/vnd.github+json"}))


def fetch_graphql_stats() -> dict[str, Any] | None:
    if not TOKEN:
        return None
    query = """
    query($login: String!) {
      user(login: $login) {
        followers { totalCount }
        repositories(privacy: PUBLIC, ownerAffiliations: OWNER, first: 100) {
          totalCount
          nodes {
            name
            stargazerCount
            primaryLanguage { name }
            url
            isFork
          }
        }
        pullRequests(first: 1) { totalCount }
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "meettomar07-retro-readme-generator",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        user = data.get("data", {}).get("user")
        if not user:
            return None
        days = []
        for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]:
            days.extend(week["contributionDays"])
        days.sort(key=lambda d: d["date"])
        best_streak = 0
        cur_streak = 0
        for d in days:
            if d["contributionCount"] > 0:
                cur_streak += 1
                if cur_streak > best_streak:
                    best_streak = cur_streak
            else:
                cur_streak = 0
        return {
            "followers": user["followers"]["totalCount"],
            "public_repos": user["repositories"]["totalCount"],
            "pull_requests": user["pullRequests"]["totalCount"],
            "total_commits": user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
            "best_streak": best_streak,
            "repos": {
                n["name"]: {
                    "stars": n["stargazerCount"],
                    "language": (n.get("primaryLanguage") or {}).get("name") or "",
                    "url": n["url"],
                }
                for n in user["repositories"]["nodes"]
            },
            "total_stars": sum(n["stargazerCount"] for n in user["repositories"]["nodes"]),
        }
    except Exception as exc:
        print(f"[warn] GraphQL fetch failed, falling back to REST: {exc}", file=sys.stderr)
        return None


def fetch_github_data() -> dict[str, Any]:
    fallback = {
        "name": "Meet Tomar",
        "login": USERNAME,
        "bio": "I like building things that probably didn't need to exist, but now that they do, let's make them useful.",
        "followers": 1,
        "public_repos": 7,
        "total_commits": 199,
        "pull_requests": 11,
        "total_stars": 2,
        "best_streak": 5,
        "repos": {},
        "recent_commits": [
            ("agent", "Exclude remaining academic entrance..."),
            ("agent", "Serialize native cloud transactions..."),
            ("agent", "Pin tested PDF and OpenCV versions..."),
            ("agent", "Install cloud storage & OCR packages"),
            ("WorldSim", "fix(vercel): enable scenario viewer"),
            ("FinPilot", "feat: restore chat history on reload"),
        ],
    }

    data = dict(fallback)

    # 1. Profile info
    try:
        profile = http_get_json(f"https://api.github.com/users/{USERNAME}")
        data["name"] = profile.get("name") or data["name"]
        data["bio"] = profile.get("bio") or data["bio"]
        data["followers"] = profile.get("followers", data["followers"])
        data["public_repos"] = profile.get("public_repos", data["public_repos"])
    except Exception as exc:
        print(f"[warn] Profile fetch failed: {exc}", file=sys.stderr)

    # 2. GraphQL if token present (exact stats in Actions)
    gql = fetch_graphql_stats()
    if gql:
        data.update(gql)
    else:
        # Public REST repos
        try:
            repos_raw = http_get_json(
                f"https://api.github.com/users/{USERNAME}/repos?sort=updated&per_page=100"
            )
            repo_map = {}
            total_stars = 0
            for r in repos_raw:
                stars = int(r.get("stargazers_count", 0))
                total_stars += stars
                repo_map[r["name"]] = {
                    "stars": stars,
                    "language": r.get("language") or "",
                    "url": r.get("html_url") or f"https://github.com/{USERNAME}/{r['name']}",
                }
            data["repos"] = repo_map
            data["total_stars"] = total_stars
        except Exception as exc:
            print(f"[warn] Repos fetch failed: {exc}", file=sys.stderr)

        # Public PR count
        try:
            q = urllib.parse.quote(f"author:{USERNAME} type:pr")
            prs = http_get_json(f"https://api.github.com/search/issues?q={q}")
            if "total_count" in prs:
                data["pull_requests"] = int(prs["total_count"])
        except Exception as exc:
            print(f"[warn] PR search failed: {exc}", file=sys.stderr)

        # Public contributions HTML for yearly commits & best streak
        try:
            chtml = http_get_text(f"https://github.com/users/{USERNAME}/contributions")
            cm = re.search(r"([\d,]+)\s+contributions?\s+in the last year", chtml)
            if cm:
                data["total_commits"] = int(cm.group(1).replace(",", ""))
            matches = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', chtml)
            if matches:
                matches.sort(key=lambda pair: pair[0])
                best = cur = 0
                for _, lvl in matches:
                    if int(lvl) > 0:
                        cur += 1
                        if cur > best:
                            best = cur
                    else:
                        cur = 0
                data["best_streak"] = best
        except Exception as exc:
            print(f"[warn] Contributions HTML fetch failed: {exc}", file=sys.stderr)

    # 3. Latest commits across featured repos + profile repo for the monitor
    collected: list[tuple[str, str, str]] = []
    scan_repos = ["agent", "WorldSim", "FinPilot", "hospital_triage_env", "neetcode-submissions"]
    for repo_name in scan_repos:
        try:
            commits = http_get_json(
                f"https://api.github.com/repos/{USERNAME}/{repo_name}/commits?per_page=4"
            )
            if isinstance(commits, list):
                for c in commits:
                    msg = (c.get("commit", {}).get("message") or "").splitlines()[0].strip()
                    if msg.startswith("Merge pull request"):
                        continue
                    dt = c.get("commit", {}).get("author", {}).get("date") or ""
                    if msg:
                        collected.append((dt, repo_name, msg))
        except Exception:
            continue

    if collected:
        collected.sort(key=lambda item: item[0], reverse=True)
        # Keep diverse repos visible while staying chronological
        chosen: list[tuple[str, str]] = []
        seen_per_repo: dict[str, int] = {}
        for _, rname, msg in collected:
            if seen_per_repo.get(rname, 0) >= 3:
                continue
            chosen.append((rname, msg))
            seen_per_repo[rname] = seen_per_repo.get(rname, 0) + 1
            if len(chosen) >= 6:
                break
        if chosen:
            data["recent_commits"] = chosen

    return data


# ---------------------------------------------------------------------------
# SVG 1: Hero Pixel Desk Room Banner
# ---------------------------------------------------------------------------
def build_hero_svg(data: dict[str, Any]) -> str:
    W, H = 860, 390
    display_name = (data.get("name") or "Meet Tomar").upper()

    # Vertical wallpaper stripes
    stripes = []
    for x in range(0, W, 24):
        stripes.append(f'<rect x="{x}" y="0" width="12" height="310" fill="#101b2c"/>')

    # Floor planks
    floor_lines = []
    for y in (310, 330, 352, 372):
        floor_lines.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#1c120b" stroke-width="2"/>')
    for idx, y in enumerate((310, 330, 352)):
        offset = (idx % 2) * 58
        for x in range(offset, W, 116):
            floor_lines.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+22}" stroke="#1c120b" stroke-width="2"/>')

    # Pixel crescent moon
    moon_grid = [
        "..###.",
        ".##...",
        "##....",
        "##....",
        "##....",
        ".##...",
        "..###.",
    ]
    moon_svg = render_pixel_sprite(moon_grid, {"#": "#f8fafc"}, 124, 86, 4)

    # Pixel potted plant (left)
    plant_grid = [
        "....GG..",
        "..GGGG..",
        ".GG.G...",
        "...GG.GG",
        "..GGGGGG",
        "....GG..",
        "....GG..",
        ".TTTTTT.",
        ".TDDDDT.",
        "..TTTT..",
        "..TTTT..",
    ]
    plant_svg = render_pixel_sprite(
        plant_grid,
        {"G": "#22c55e", "T": "#8b4528", "D": "#a85a38"},
        104,
        246,
        6,
    )

    # Sleeping orange pixel cat (right floor)
    cat_grid = [
        "...........O..O.",
        "...........OOOO.",
        "OO..OOOOOOOOOOO.",
        ".OOLLLLLLLOOWOO.",
        ".OLLLLLLLOOOOOO.",
        "..OOOOOOOOOOOOO.",
        "...OO..OO..OO...",
    ]
    cat_svg = render_pixel_sprite(
        cat_grid,
        {"O": "#f59e0b", "L": "#fb923c", "W": "#7c2d12"},
        616,
        286,
        5,
    )

    # Colorful books on top shelf
    books = [
        (612, 86, 14, 48, "#22d3ee"),
        (628, 92, 12, 42, "#38bdf8"),
        (642, 82, 15, 52, "#facc15"),
        (659, 96, 12, 38, "#22c55e"),
        (673, 88, 16, 46, "#3b82f6"),
        (691, 94, 14, 40, "#ef4444"),
        (707, 84, 13, 50, "#f59e0b"),
        (722, 92, 14, 42, "#a855f7"),
    ]
    books_svg = "".join(
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{bc}"/>'
        f'<rect x="{bx+2}" y="{by+6}" width="{bw-4}" height="3" fill="#ffffff" opacity="0.28"/>'
        f'<rect x="{bx}" y="{by+bh-6}" width="{bw}" height="2" fill="#000000" opacity="0.22"/>'
        for bx, by, bw, bh, bc in books
    )

    # Three golden pixel trophies / cups on lower shelf
    cups_svg = ""
    for cx in (658, 692, 726):
        cups_svg += (
            f'<rect x="{cx}" y="176" width="18" height="14" fill="#fbbf24"/>'
            f'<rect x="{cx+2}" y="178" width="4" height="8" fill="#fef08a"/>'
            f'<rect x="{cx+5}" y="190" width="8" height="6" fill="#d97706"/>'
            f'<rect x="{cx+2}" y="196" width="14" height="4" fill="#b45309"/>'
        )

    # Monitor commit lines
    commits = data.get("recent_commits", [])[:6]
    screen_lines = []
    sy = 128
    for idx, (rname, msg) in enumerate(commits):
        prefix = f"{rname}: "
        # keep total line <= 39 chars to sit cleanly inside monitor
        max_msg = max(12, 39 - len(prefix))
        short_msg = truncate(msg, max_msg)
        line_color = "#7dd3fc" if idx % 2 == 0 else "#93c5fd"
        screen_lines.append(
            f'<text x="278" y="{sy}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
            f'font-size="9.5" fill="{line_color}">'
            f'<tspan fill="#34d399">{esc(prefix)}</tspan>'
            f'{esc(short_msg)}</text>'
        )
        sy += 14

    screen_lines.append(
        f'<text x="278" y="{sy+4}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
        f'font-size="9.5" fill="#e2e8f0">$ git log --oneline</text>'
    )
    screen_lines.append(
        f'<rect x="394" y="{sy-5}" width="6" height="10" fill="#4ade80" class="cursor"/>'
    )

    # Framed nameplate above monitor
    name_w = pixel_text_width(display_name, scale=3, spacing=1)
    plate_w = max(210, name_w + 34)
    plate_x = 398 - plate_w / 2
    nameplate_svg = (
        f'<rect x="{plate_x-4:.1f}" y="28" width="{plate_w+8:.1f}" height="46" rx="4" fill="#2b2119"/>'
        f'<rect x="{plate_x:.1f}" y="32" width="{plate_w:.1f}" height="38" rx="2" fill="#f3ebd8"/>'
        f'<rect x="{plate_x+2:.1f}" y="34" width="{plate_w-4:.1f}" height="34" fill="none" stroke="#c8bc9f" stroke-width="1"/>'
        + render_pixel_text(display_name, 398, 41, scale=3, fill="#1e293b", spacing=1, align="center")
    )

    # Floating Z above cat
    z_svg = render_pixel_text("Z", 698, 250, scale=2, fill="#94a3b8", extra_attr='class="zzz"')
    z2_svg = render_pixel_text("Z", 714, 232, scale=2, fill="#64748b", extra_attr='class="zzz2"')

    # Small corner branding (clean personal handle)
    handle_text = f"@{USERNAME}"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(data['name'])} retro pixel room banner">
  <defs>
    <clipPath id="cardClip">
      <rect width="{W}" height="{H}" rx="18"/>
    </clipPath>
    <linearGradient id="lampGlow" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#facc15" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#facc15" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="screenGlow" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#0f172a" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="deskTop" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#8b5e3c"/>
      <stop offset="100%" stop-color="#6b452a"/>
    </linearGradient>
    <style>
      .twinkle1 {{ animation: twinkle 3.2s infinite ease-in-out; }}
      .twinkle2 {{ animation: twinkle 4.5s infinite ease-in-out 1.1s; }}
      .twinkle3 {{ animation: twinkle 2.8s infinite ease-in-out 0.6s; }}
      .cursor {{ animation: blink 1.1s steps(1, end) infinite; }}
      .zzz {{ animation: floatz 3.4s infinite ease-in-out; }}
      .zzz2 {{ animation: floatz 3.4s infinite ease-in-out 1.2s; }}
      .steam1 {{ animation: steam 2.8s infinite ease-out; }}
      .steam2 {{ animation: steam 2.8s infinite ease-out 0.9s; }}
      .lamp {{ animation: warmglow 4s infinite ease-in-out; }}
      @keyframes twinkle {{
        0%, 100% {{ opacity: 0.95; }}
        50% {{ opacity: 0.25; }}
      }}
      @keyframes blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      @keyframes floatz {{
        0% {{ transform: translateY(4px); opacity: 0; }}
        30% {{ opacity: 0.9; }}
        80% {{ opacity: 0.6; }}
        100% {{ transform: translateY(-10px); opacity: 0; }}
      }}
      @keyframes steam {{
        0% {{ transform: translateY(0px); opacity: 0.65; }}
        100% {{ transform: translateY(-16px); opacity: 0; }}
      }}
      @keyframes warmglow {{
        0%, 100% {{ opacity: 0.9; }}
        50% {{ opacity: 0.68; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#cardClip)">
    <!-- Wall -->
    <rect width="{W}" height="310" fill="#132136"/>
    {''.join(stripes)}

    <!-- Baseboard -->
    <rect x="0" y="294" width="{W}" height="16" fill="#2a1c14"/>
    <rect x="0" y="294" width="{W}" height="3" fill="#473123"/>

    <!-- Floor -->
    <rect x="0" y="310" width="{W}" height="{H-310}" fill="#2e1f15"/>
    {''.join(floor_lines)}
    <!-- Floor shadow strip -->
    <rect x="0" y="310" width="{W}" height="6" fill="#000000" opacity="0.25"/>

    <!-- Window (Left) -->
    <rect x="52" y="68" width="128" height="122" rx="3" fill="#4a3325"/>
    <rect x="60" y="76" width="112" height="106" fill="#080d17"/>
    <!-- Window Sky Stars -->
    <g shape-rendering="crispEdges">
      <rect x="74" y="92" width="4" height="4" fill="#f8fafc" class="twinkle1"/>
      <rect x="92" y="122" width="4" height="4" fill="#cbd5e1" class="twinkle2"/>
      <rect x="148" y="102" width="4" height="4" fill="#fef08a" class="twinkle3"/>
      <rect x="156" y="140" width="4" height="4" fill="#e2e8f0" class="twinkle1"/>
      <rect x="82" y="156" width="4" height="4" fill="#94a3b8" class="twinkle2"/>
      <!-- Pixel clouds -->
      <rect x="70" y="128" width="26" height="6" fill="#334155" opacity="0.7"/>
      <rect x="76" y="122" width="14" height="6" fill="#475569" opacity="0.7"/>
      <rect x="128" y="148" width="32" height="6" fill="#334155" opacity="0.65"/>
      <rect x="136" y="142" width="16" height="6" fill="#475569" opacity="0.65"/>
    </g>
    {moon_svg}
    <!-- Window cross mullions -->
    <rect x="114" y="76" width="4" height="106" fill="#4a3325"/>
    <rect x="60" y="127" width="112" height="4" fill="#4a3325"/>
    <!-- Window sill -->
    <rect x="44" y="188" width="144" height="10" rx="2" fill="#634532"/>
    <rect x="44" y="196" width="144" height="3" fill="#332218"/>

    <!-- Nameplate -->
    {nameplate_svg}

    <!-- Wall Clock (Right) -->
    <circle cx="590" cy="48" r="24" fill="#2b2119"/>
    <circle cx="590" cy="48" r="20" fill="#f3ebd8"/>
    <rect x="589" y="34" width="2" height="15" fill="#1e293b"/>
    <rect x="590" y="47" width="10" height="2" fill="#1e293b"/>
    <rect x="588" y="46" width="4" height="4" fill="#d97706"/>
    <!-- Clock tick dots -->
    <rect x="589" y="30" width="2" height="3" fill="#64748b"/>
    <rect x="589" y="63" width="2" height="3" fill="#64748b"/>
    <rect x="572" y="47" width="3" height="2" fill="#64748b"/>
    <rect x="605" y="47" width="3" height="2" fill="#64748b"/>

    <!-- Shelves (Right) -->
    <rect x="600" y="134" width="176" height="9" fill="#6b462b"/>
    <rect x="600" y="143" width="176" height="4" fill="#3e2818"/>
    {books_svg}

    <rect x="600" y="200" width="176" height="9" fill="#6b462b"/>
    <rect x="600" y="209" width="176" height="4" fill="#3e2818"/>
    {cups_svg}

    <!-- Potted Plant -->
    {plant_svg}

    <!-- Monitor Glow Halo -->
    <rect x="242" y="90" width="312" height="176" rx="16" fill="url(#screenGlow)"/>

    <!-- Desk Lamp (Left of Monitor) -->
    <g class="lamp">
      <polygon points="222,162 248,162 266,246 204,246" fill="url(#lampGlow)"/>
    </g>
    <rect x="218" y="236" width="30" height="8" fill="#334155"/>
    <rect x="230" y="176" width="6" height="60" fill="#475569"/>
    <rect x="212" y="148" width="42" height="18" rx="2" fill="#facc15"/>
    <rect x="216" y="162" width="34" height="5" fill="#fef08a"/>

    <!-- Monitor -->
    <rect x="262" y="102" width="272" height="140" rx="6" fill="#293548"/>
    <rect x="268" y="108" width="260" height="122" rx="3" fill="#0b111b"/>
    <!-- subtle screen top bar -->
    <rect x="268" y="108" width="260" height="10" fill="#131e30"/>
    <circle cx="277" cy="113" r="2.2" fill="#ef4444"/>
    <circle cx="285" cy="113" r="2.2" fill="#f59e0b"/>
    <circle cx="293" cy="113" r="2.2" fill="#22c55e"/>
    <!-- Monitor stand -->
    <rect x="382" y="242" width="32" height="18" fill="#1e293b"/>
    <rect x="358" y="256" width="80" height="7" rx="2" fill="#334155"/>

    <!-- Live Commit Log Text Inside Monitor -->
    {''.join(screen_lines)}

    <!-- Coffee Mug + Steam -->
    <g shape-rendering="crispEdges">
      <rect x="542" y="220" width="22" height="24" fill="#f1f5f9"/>
      <rect x="542" y="220" width="22" height="4" fill="#78350f"/>
      <rect x="564" y="224" width="6" height="14" fill="#cbd5e1"/>
      <rect x="546" y="228" width="4" height="10" fill="#e2e8f0"/>
      <rect x="548" y="206" width="4" height="8" fill="#cbd5e1" class="steam1"/>
      <rect x="556" y="200" width="4" height="10" fill="#94a3b8" class="steam2"/>
    </g>

    <!-- Desk -->
    <rect x="190" y="244" width="406" height="16" rx="2" fill="url(#deskTop)"/>
    <rect x="190" y="258" width="406" height="5" fill="#4a2f1c"/>
    <!-- Desk Legs -->
    <rect x="206" y="263" width="18" height="76" fill="#4f3320"/>
    <rect x="562" y="263" width="18" height="76" fill="#4f3320"/>
    <rect x="206" y="263" width="4" height="76" fill="#6b452a"/>
    <rect x="562" y="263" width="4" height="76" fill="#6b452a"/>

    <!-- Chair Silhouette tucked under desk -->
    <rect x="358" y="268" width="82" height="12" rx="3" fill="#2d3748"/>
    <rect x="394" y="280" width="10" height="52" fill="#1e293b"/>
    <rect x="368" y="330" width="62" height="7" rx="2" fill="#1e293b"/>

    <!-- Sleeping Cat & Zzz -->
    {cat_svg}
    {z_svg}
    {z2_svg}

    <!-- Subtle handle watermark -->
    <text x="{W-20}" y="{H-14}" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11" fill="#94a3b8" opacity="0.6">{esc(handle_text)}</text>

    <!-- Subtle outer card hairline -->
    <rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="17.5" fill="none" stroke="#24344d" stroke-width="1.5"/>
  </g>
</svg>
'''


# ---------------------------------------------------------------------------
# SVG 2: ABOUT Card (with embedded pixel-art portrait of Meet Tomar)
# ---------------------------------------------------------------------------
def build_about_svg(data: dict[str, Any]) -> str:
    W, H = 860, 206
    avatar_path = ASSETS_DIR / "avatar_pixels.json"
    avatar_svg = ""
    if avatar_path.exists():
        av = json.loads(avatar_path.read_text(encoding="utf-8"))
        size = int(av["size"])
        grid = av["grid"]
        scale = 4  # 28 * 4 = 112px inside 120px frame
        ox = 706
        oy = 47
        rects: list[str] = []
        for ry, row in enumerate(grid):
            rx = 0
            while rx < size:
                col = row[rx]
                run = 1
                while rx + run < size and row[rx + run] == col:
                    run += 1
                rects.append(
                    f'<rect x="{ox + rx*scale}" y="{oy + ry*scale}" '
                    f'width="{run*scale}" height="{scale}" fill="{col}"/>'
                )
                rx += run
        avatar_svg = f'<g shape-rendering="crispEdges">{"".join(rects)}</g>'

    followers = data.get("followers", 1)
    followers_label = "follower" if followers == 1 else "followers"
    repos_count = data.get("public_repos", 7)
    meta_line = f"India · IIT Jodhpur | Testkart · {followers} {followers_label} · {repos_count} repositories"

    bio_line1 = "I like building things that probably didn't need to exist,"
    bio_line2 = "but now that they do, let's make them useful."
    bio_line3 = "APM @ Testkart · Applied AI, RL sims & multi-agent systems."

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="About {esc(data['name'])}">
  <defs>
    <linearGradient id="aboutBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0d141f"/>
      <stop offset="100%" stop-color="#131e2e"/>
    </linearGradient>
    <clipPath id="aboutAvatarClip">
      <rect x="706" y="47" width="112" height="112" rx="4"/>
    </clipPath>
  </defs>

  <rect width="{W}" height="{H}" rx="16" fill="url(#aboutBg)"/>
  <rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="15.5" fill="none" stroke="#1f2d42" stroke-width="1.5"/>

  <!-- Prompt Header -->
  <text x="40" y="42" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="13" font-weight="700" letter-spacing="1.4" fill="#4ade80">&gt; ABOUT</text>

  <!-- Name -->
  <text x="40" y="82" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="31" font-weight="700" fill="#f8fafc">{esc(data['name'])}</text>

  <!-- Bio -->
  <text x="40" y="112" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="14.5" fill="#cbd5e1">{esc(bio_line1)}</text>
  <text x="40" y="133" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="14.5" fill="#cbd5e1">{esc(bio_line2)}</text>

  <!-- Metadata -->
  <text x="40" y="162" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="12" fill="#94a3b8">{esc(bio_line3)}</text>
  <text x="40" y="180" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11.5" fill="#64748b">{esc(meta_line)}</text>

  <!-- Pixel Avatar Frame -->
  <rect x="696" y="37" width="132" height="132" rx="10" fill="#f3ebd8"/>
  <rect x="703" y="44" width="118" height="118" rx="6" fill="#0d141f"/>
  <g clip-path="url(#aboutAvatarClip)">
    {avatar_svg}
  </g>
</svg>
'''


# ---------------------------------------------------------------------------
# SVG 3: Retro STATS Bar
# ---------------------------------------------------------------------------
def build_stats_svg(data: dict[str, Any]) -> str:
    W, H = 860, 108
    stats = [
        (format_count(int(data.get("total_commits", 199))), "COMMITS"),
        (format_count(int(data.get("pull_requests", 11))), "PULL REQS"),
        (format_count(int(data.get("total_stars", 2))), "STARS"),
        (f"{int(data.get('best_streak', 5))}D", "BEST STREAK"),
    ]

    col_w = W / len(stats)
    parts = []
    for idx, (val, label) in enumerate(stats):
        cx = col_w * idx + col_w / 2
        parts.append(
            render_pixel_text(val, cx, 26, scale=4, fill="#f8fafc", spacing=1, align="center")
        )
        parts.append(
            f'<text x="{cx:.1f}" y="80" text-anchor="middle" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
            f'font-size="12" font-weight="600" letter-spacing="1.6" fill="#94a3b8">{esc(label)}</text>'
        )
        if idx > 0:
            dx = col_w * idx
            parts.append(
                f'<line x1="{dx:.1f}" y1="24" x2="{dx:.1f}" y2="{H-24}" stroke="#1f2d42" stroke-width="1"/>'
            )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub retro stats">
  <defs>
    <linearGradient id="statsBg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0d141f"/>
      <stop offset="50%" stop-color="#111a28"/>
      <stop offset="100%" stop-color="#0d141f"/>
    </linearGradient>
  </defs>
  <rect width="{W}" height="{H}" rx="14" fill="url(#statsBg)"/>
  <rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="13.5" fill="none" stroke="#1f2d42" stroke-width="1.5"/>
  {''.join(parts)}
</svg>
'''


# ---------------------------------------------------------------------------
# SVG 4–7: Featured Repo Pixel Cards
# ---------------------------------------------------------------------------
REPO_ICONS: dict[str, tuple[list[str], dict[str, str]]] = {
    "worldsim": (
        [
            "...BBBBB...",
            "..BCCCCCB..",
            ".BCWCCWCBB.",
            ".BCBCCBCBB.",
            "BBBGGGGGBBB",
            "B.BCCCCCB.B",
            "..BCCGCCB..",
            "..B.B.B.B..",
            ".B..B.B..B.",
        ],
        {"B": "#1d4ed8", "C": "#38bdf8", "W": "#e0f2fe", "G": "#34d399"},
    ),
    "finpilot": (
        [
            "........CCC",
            ".......CCCC",
            "......CC.CC",
            ".....CC..C.",
            "....CC.....",
            ".B.CC..BBB.",
            ".BBBC..BCB.",
            ".BBBC..BCB.",
            "BBBBBBBBBBB",
        ],
        {"B": "#2563eb", "C": "#60a5fa"},
    ),
    "agent": (
        [
            "...B...B...",
            "....B.B....",
            "..BBBBBBB..",
            ".BCCCCCCCB.",
            ".BCWWCWWCB.",
            ".BCCCCCCCB.",
            "..BBCCCBB..",
            "...B.C.B...",
            "..BB...BB..",
        ],
        {"B": "#1d4ed8", "C": "#3b82f6", "W": "#fde047"},
    ),
    "hospital": (
        [
            "..BBBBBBB..",
            ".BBCCCCCBB.",
            ".BCCBWBCCB.",
            ".BCCBWBCCB.",
            ".BBWWWWWBB.",
            ".BCCBWBCCB.",
            ".BCCBWBCCB.",
            ".BBCCCCCBB.",
            "..BBBBBBB..",
        ],
        {"B": "#1d4ed8", "C": "#38bdf8", "W": "#f8fafc"},
    ),
}

LANG_BADGES = {
    "Python": ("PY", "#3776ab", "#ffd43b"),
    "TypeScript": ("TS", "#3178c6", "#ffffff"),
    "JavaScript": ("JS", "#f7df1e", "#0f172a"),
    "HTML": ("HT", "#e34f26", "#ffffff"),
}


def build_repo_card_svg(repo_cfg: dict[str, Any], live_info: dict[str, Any]) -> str:
    W, H = 420, 152
    title = repo_cfg["title"]
    desc_lines = repo_cfg["description"]
    stars = int(live_info.get("stars", 0))
    lang = live_info.get("language") or repo_cfg["fallback_lang"]

    badge_code, badge_bg, badge_fg = LANG_BADGES.get(
        lang, (lang[:2].upper(), "#334155", "#f8fafc")
    )

    icon_rows, icon_pal = REPO_ICONS[repo_cfg["icon"]]
    sprite_w = len(icon_rows[0]) * 6
    sprite_h = len(icon_rows) * 6
    sx = 22 + (96 - sprite_w) / 2
    sy = 28 + (96 - sprite_h) / 2
    icon_svg = render_pixel_sprite(icon_rows, icon_pal, sx, sy, 6)

    # Pixel star next to count
    star_rows = [
        "..#..",
        "..#..",
        "#####",
        ".###.",
        "#...#",
    ]
    star_svg = render_pixel_sprite(star_rows, {"#": "#4ade80"}, 138, 113, 2)

    # Right-aligned language badge sizing (tuned for proportional sans-serif)
    lang_text_x = W - 24
    chip_w = 24
    char_widths = {"Python": 40, "TypeScript": 59, "JavaScript": 59, "HTML": 34}
    approx_lang_w = char_widths.get(lang, len(lang) * 6.2)
    chip_x = lang_text_x - approx_lang_w - chip_w - 7

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)} repository card">
  <defs>
    <linearGradient id="repoBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0d141f"/>
      <stop offset="100%" stop-color="#131e2e"/>
    </linearGradient>
    <linearGradient id="tileBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0e1f38"/>
      <stop offset="100%" stop-color="#091322"/>
    </linearGradient>
  </defs>

  <rect width="{W}" height="{H}" rx="14" fill="url(#repoBg)"/>
  <rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="13.5" fill="none" stroke="#1f2d42" stroke-width="1.5"/>

  <!-- Left Pixel Icon Tile -->
  <rect x="22" y="28" width="96" height="96" rx="10" fill="url(#tileBg)" stroke="#1d3557" stroke-width="1"/>
  {icon_svg}

  <!-- Title -->
  <text x="138" y="48" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="16" font-weight="700" fill="#f8fafc">{esc(title)}</text>

  <!-- Description -->
  <text x="138" y="72" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="12.5" fill="#94a3b8">{esc(desc_lines[0])}</text>
  <text x="138" y="89" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="12.5" fill="#94a3b8">{esc(desc_lines[1])}</text>

  <!-- Bottom Row: Stars -->
  {star_svg}
  <text x="154" y="122" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="12.5" font-weight="700" fill="#4ade80">{esc(format_count(stars))}</text>

  <!-- Bottom Row: Language Badge -->
  <rect x="{chip_x:.1f}" y="110" width="{chip_w}" height="15" rx="3" fill="{badge_bg}"/>
  <text x="{chip_x + chip_w/2:.1f}" y="121" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5" font-weight="700" fill="{badge_fg}">{esc(badge_code)}</text>
  <text x="{lang_text_x}" y="122" text-anchor="end" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="12" font-weight="500" fill="#cbd5e1">{esc(lang)}</text>
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    data = fetch_github_data()

    (ASSETS_DIR / "hero.svg").write_text(build_hero_svg(data), encoding="utf-8")
    (ASSETS_DIR / "about.svg").write_text(build_about_svg(data), encoding="utf-8")
    (ASSETS_DIR / "stats.svg").write_text(build_stats_svg(data), encoding="utf-8")

    repos_map = data.get("repos", {})
    for cfg in FEATURED_REPOS:
        live = repos_map.get(cfg["name"], {})
        svg = build_repo_card_svg(cfg, live)
        (ASSETS_DIR / cfg["filename"]).write_text(svg, encoding="utf-8")

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    print(
        f"Generated SVGs for @{USERNAME} at {ts} | "
        f"commits={data['total_commits']} prs={data['pull_requests']} "
        f"stars={data['total_stars']} streak={data['best_streak']}D"
    )


if __name__ == "__main__":
    main()
