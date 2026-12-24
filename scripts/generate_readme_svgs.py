#!/usr/bin/env python3
"""Generate dual-theme (Dark midnight-navy & Light warm-parchment) retro pixel-art
GitHub profile README SVG cards for meettomar07.

Pure Python standard library (zero external dependencies) so GitHub Actions
refreshes stats, contribution heatmap, IST sky/clock, and live commits fast.
"""

from __future__ import annotations

import base64
import html
import json
import math
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
USERNAME = os.environ.get("GITHUB_USERNAME", "meettomar07")
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
IST = timezone(timedelta(hours=5, minutes=30))

# ---------------------------------------------------------------------------
# Themes: Dark (midnight navy) & Light (warm cream parchment + forest green)
# ---------------------------------------------------------------------------
THEMES: dict[str, dict[str, Any]] = {
    "dark": {
        "suffix": "",
        "bg0": "#0d141f",
        "bg1": "#131e2e",
        "border": "#1f2d42",
        "divider": "#1f2d42",
        "text": "#f8fafc",
        "text_body": "#cbd5e1",
        "text_muted": "#94a3b8",
        "text_subtle": "#64748b",
        "accent": "#4ade80",
        "accent_soft": "#34d399",
        "accent_alt": "#38bdf8",
        "chip_bg": "#152236",
        "chip_border": "#243651",
        "chip_text": "#e2e8f0",
        "tile0": "#0e1f38",
        "tile1": "#091322",
        "tile_border": "#1d3557",
        "avatar_mat": "#f3ebd8",
        "avatar_inner": "#0d141f",
        "heat": ["#162235", "#0e4429", "#006d32", "#26a641", "#4ade80"],
        "wall": "#132136",
        "wall_stripe": "#101b2c",
        "baseboard": "#2a1c14",
        "baseboard_top": "#473123",
        "floor": "#2e1f15",
        "floor_line": "#1c120b",
        "frame": "#4a3325",
        "sill": "#634532",
        "sill_shadow": "#332218",
        "desk0": "#8b5e3c",
        "desk1": "#6b452a",
        "desk_shadow": "#4a2f1c",
        "desk_leg": "#4f3320",
        "desk_leg_hi": "#6b452a",
        "shelf": "#6b462b",
        "shelf_shadow": "#3e2818",
        "plate_frame": "#2b2119",
        "plate_bg": "#f3ebd8",
        "plate_inner": "#c8bc9f",
        "plate_text": "#1e293b",
        "clock_rim": "#2b2119",
        "clock_bg": "#f3ebd8",
        "clock_hand": "#1e293b",
        "watermark": "#94a3b8",
        "pennant_bg": "#1d4ed8",
        "pennant_text": "#f8fafc",
        "chair_top": "#2d3748",
        "chair_base": "#1e293b",
        "icon_palette_mod": None,
        "exp_badge_bg": "#10223a",
        "exp_badge_border": "#1d3b61",
    },
    "light": {
        "suffix": "-light",
        "bg0": "#f6efe0",
        "bg1": "#ede3cc",
        "border": "#d2c3a5",
        "divider": "#d5c7ab",
        "text": "#16241d",
        "text_body": "#304038",
        "text_muted": "#556159",
        "text_subtle": "#6e7366",
        "accent": "#0f5c31",
        "accent_soft": "#166534",
        "accent_alt": "#1d4ed8",
        "chip_bg": "#e7dcc2",
        "chip_border": "#cbb995",
        "chip_text": "#1e2d25",
        "tile0": "#e7dcc4",
        "tile1": "#dcd0b5",
        "tile_border": "#c2b08d",
        "avatar_mat": "#1b2e24",
        "avatar_inner": "#f6efe0",
        "heat": ["#e1d5ba", "#a3d3ad", "#4da365", "#1c7a3e", "#0f5c31"],
        "wall": "#e8dec8",
        "wall_stripe": "#dfd3b9",
        "baseboard": "#7a583d",
        "baseboard_top": "#9b7250",
        "floor": "#b48a60",
        "floor_line": "#8c6744",
        "frame": "#5d3f28",
        "sill": "#7a5538",
        "sill_shadow": "#4a311e",
        "desk0": "#8f5e38",
        "desk1": "#73492a",
        "desk_shadow": "#52321b",
        "desk_leg": "#593821",
        "desk_leg_hi": "#784c2e",
        "shelf": "#734a2b",
        "shelf_shadow": "#4a2e1a",
        "plate_frame": "#1a2e22",
        "plate_bg": "#143524",
        "plate_inner": "#2b6144",
        "plate_text": "#f6efe0",
        "clock_rim": "#3e2b1d",
        "clock_bg": "#faf5e8",
        "clock_hand": "#18221e",
        "watermark": "#f6efe0",
        "pennant_bg": "#0f5c31",
        "pennant_text": "#f6efe0",
        "chair_top": "#475569",
        "chair_base": "#334155",
        "icon_palette_mod": {
            "#38bdf8": "#0284c7",
            "#60a5fa": "#2563eb",
            "#e0f2fe": "#eff6ff",
            "#fde047": "#f59e0b",
            "#34d399": "#059669",
        },
        "exp_badge_bg": "#e4d8bd",
        "exp_badge_border": "#c2b08d",
    },
}

# ---------------------------------------------------------------------------
# Featured Repositories (curated descriptions; stars & language fetched live)
# ---------------------------------------------------------------------------
FEATURED_REPOS = [
    {
        "name": "WorldSim",
        "filename": "repo-worldsim",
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
        "filename": "repo-finpilot",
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
        "filename": "repo-agent",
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
        "filename": "repo-hospital",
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
# 5x7 crisp bitmap pixel font (zero external webfont dependency)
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


def format_short_date(iso_date: str) -> str:
    try:
        dt = datetime.strptime(iso_date, "%Y-%m-%d")
        return dt.strftime("%b %d")
    except ValueError:
        return iso_date


def compute_streaks(days: list[dict[str, Any]]) -> tuple[int, int, dict[str, Any] | None]:
    """Return (current_streak, best_streak, peak_day) from sorted day dicts."""
    if not days:
        return 0, 0, None
    ordered = sorted(days, key=lambda d: d["date"])
    best = cur = 0
    peak: dict[str, Any] | None = None
    for d in ordered:
        cnt = int(d.get("count", 0))
        lvl = int(d.get("level", 0))
        active = cnt > 0 or lvl > 0
        if active:
            cur += 1
            if cur > best:
                best = cur
        else:
            cur = 0
        if peak is None or cnt > int(peak.get("count", 0)):
            peak = d

    # Current streak: walk backwards from latest day (allowing today to be 0)
    current = 0
    idx = len(ordered) - 1
    if idx >= 0 and ordered[idx].get("count", 0) == 0 and ordered[idx].get("level", 0) == 0:
        idx -= 1
    while idx >= 0:
        d = ordered[idx]
        if int(d.get("count", 0)) > 0 or int(d.get("level", 0)) > 0:
            current += 1
            idx -= 1
        else:
            break
    return current, best, peak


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


def _level_from_count(count: int) -> int:
    if count <= 0:
        return 0
    if count <= 2:
        return 1
    if count <= 5:
        return 2
    if count <= 10:
        return 3
    return 4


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
        days: list[dict[str, Any]] = []
        for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for d in week["contributionDays"]:
                cnt = int(d["contributionCount"])
                days.append({"date": d["date"], "count": cnt, "level": _level_from_count(cnt)})
        cur_streak, best_streak, peak_day = compute_streaks(days)
        return {
            "followers": user["followers"]["totalCount"],
            "public_repos": user["repositories"]["totalCount"],
            "pull_requests": user["pullRequests"]["totalCount"],
            "total_commits": user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
            "best_streak": best_streak,
            "current_streak": cur_streak,
            "peak_day": peak_day,
            "contribution_days": days,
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
    data: dict[str, Any] = {
        "name": "Meet Tomar",
        "login": USERNAME,
        "bio": "I like building things that probably didn't need to exist, but now that they do, let's make them useful.",
        "followers": 1,
        "public_repos": 7,
        "total_commits": 199,
        "pull_requests": 11,
        "total_stars": 2,
        "best_streak": 5,
        "current_streak": 0,
        "peak_day": None,
        "contribution_days": [],
        "repos": {},
        "recent_commits": [
            ("agent", "Exclude remaining academic entrance..."),
            ("agent", "Serialize native cloud transactions..."),
            ("agent", "Pin tested PDF and OpenCV versions..."),
            ("WorldSim", "fix(vercel): enable scenario viewer"),
            ("WorldSim", "audit: complete generalization..."),
            ("FinPilot", "feat: restore chat history on reload"),
        ],
    }

    try:
        profile = http_get_json(f"https://api.github.com/users/{USERNAME}")
        data["name"] = profile.get("name") or data["name"]
        data["bio"] = profile.get("bio") or data["bio"]
        data["followers"] = profile.get("followers", data["followers"])
        data["public_repos"] = profile.get("public_repos", data["public_repos"])
    except Exception as exc:
        print(f"[warn] Profile fetch failed: {exc}", file=sys.stderr)

    gql = fetch_graphql_stats()
    if gql:
        data.update(gql)
    else:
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

        try:
            q = urllib.parse.quote(f"author:{USERNAME} type:pr")
            prs = http_get_json(f"https://api.github.com/search/issues?q={q}")
            if "total_count" in prs:
                data["pull_requests"] = int(prs["total_count"])
        except Exception as exc:
            print(f"[warn] PR search failed: {exc}", file=sys.stderr)

        try:
            chtml = http_get_text(f"https://github.com/users/{USERNAME}/contributions")
            cm = re.search(r"([\d,]+)\s+contributions?\s+in the last year", chtml)
            if cm:
                data["total_commits"] = int(cm.group(1).replace(",", ""))
            # Parse tooltips for exact daily counts
            tip_counts: dict[str, int] = {}
            for tid, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', chtml):
                m_cnt = re.search(r"(\d+)\s+contribution", text)
                tip_counts[tid] = int(m_cnt.group(1)) if m_cnt else 0
            day_matches = re.findall(
                r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="([^"]+)"[^>]*data-level="(\d)"',
                chtml,
            )
            if day_matches:
                days = [
                    {
                        "date": dt,
                        "level": int(lvl),
                        "count": tip_counts.get(tid, 0),
                    }
                    for dt, tid, lvl in day_matches
                ]
                days.sort(key=lambda d: d["date"])
                cur_s, best_s, peak = compute_streaks(days)
                data["contribution_days"] = days
                data["current_streak"] = cur_s
                data["best_streak"] = best_s
                data["peak_day"] = peak
        except Exception as exc:
            print(f"[warn] Contributions HTML fetch failed: {exc}", file=sys.stderr)

    # Latest commits across repos for monitor
    collected: list[tuple[str, str, str]] = []
    for repo_name in ["agent", "WorldSim", "FinPilot", "hospital_triage_env", "neetcode-submissions"]:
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
        chosen: list[tuple[str, str]] = []
        seen: dict[str, int] = {}
        for _, rname, msg in collected:
            if seen.get(rname, 0) >= 3:
                continue
            chosen.append((rname, msg))
            seen[rname] = seen.get(rname, 0) + 1
            if len(chosen) >= 6:
                break
        if chosen:
            data["recent_commits"] = chosen

    return data


# ---------------------------------------------------------------------------
# IST Time-of-Day Helpers (window sky, clock hands, rotating status)
# ---------------------------------------------------------------------------
def get_ist_sky(now_ist: datetime) -> dict[str, Any]:
    h = now_ist.hour
    if 5 <= h <= 7:
        return {
            "mode": "dawn",
            "label": "dawn",
            "sky0": "#1e1b4b",
            "sky1": "#be185d",
            "sky2": "#fb923c",
            "celestial": "rising_sun",
            "stars": True,
            "star_opacity": 0.45,
            "cloud": "#fecdd3",
            "lamp_on": True,
            "lamp_opacity": 0.22,
            "status": "early compile · chai.exe",
        }
    if 8 <= h <= 16:
        return {
            "mode": "day",
            "label": "day",
            "sky0": "#0284c7",
            "sky1": "#38bdf8",
            "sky2": "#bae6fd",
            "celestial": "sun",
            "stars": False,
            "star_opacity": 0.0,
            "cloud": "#f8fafc",
            "lamp_on": False,
            "lamp_opacity": 0.0,
            "status": "building @ testkart",
        }
    if 17 <= h <= 19:
        return {
            "mode": "sunset",
            "label": "dusk",
            "sky0": "#312e81",
            "sky1": "#db2777",
            "sky2": "#f59e0b",
            "celestial": "setting_sun",
            "stars": True,
            "star_opacity": 0.55,
            "cloud": "#fed7aa",
            "lamp_on": True,
            "lamp_opacity": 0.26,
            "status": "shipping RL simulations",
        }
    return {
        "mode": "night",
        "label": "night",
        "sky0": "#050912",
        "sky1": "#0b1426",
        "sky2": "#172554",
        "celestial": "moon",
        "stars": True,
        "star_opacity": 0.95,
        "cloud": "#475569",
        "lamp_on": True,
        "lamp_opacity": 0.34,
        "status": "late night agents online",
    }


# ---------------------------------------------------------------------------
# SVG 1: Hero Pixel Desk Room Banner (Live IST sky, clock & easter eggs)
# ---------------------------------------------------------------------------
def build_hero_svg(data: dict[str, Any], theme: dict[str, Any], now_ist: datetime) -> str:
    W, H = 860, 390
    display_name = (data.get("name") or "Meet Tomar").upper()
    sky = get_ist_sky(now_ist)
    t = theme

    # Rotate fun status messages by day-of-year + hour
    statuses = [
        sky["status"],
        "training Q-learning agents",
        "building @ testkart",
        "debugging under constraints",
        "IITJ · Applied AI mode",
    ]
    status_text = f"IST {now_ist.strftime('%H:%M')} · {statuses[(now_ist.hour // 4) % len(statuses)]}"

    # Vertical wallpaper stripes
    stripes = "".join(
        f'<rect x="{x}" y="0" width="12" height="310" fill="{t["wall_stripe"]}"/>'
        for x in range(0, W, 24)
    )

    # Floor planks
    floor_lines = [
        f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{t["floor_line"]}" stroke-width="2"/>'
        for y in (310, 330, 352, 372)
    ]
    for idx, y in enumerate((310, 330, 352)):
        offset = (idx % 2) * 58
        for x in range(offset, W, 116):
            floor_lines.append(
                f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+22}" stroke="{t["floor_line"]}" stroke-width="2"/>'
            )

    # Celestial body inside window
    celestial_svg = ""
    if sky["celestial"] == "moon":
        moon_grid = [
            "..###.",
            ".##...",
            "##....",
            "##....",
            "##....",
            ".##...",
            "..###.",
        ]
        celestial_svg = render_pixel_sprite(moon_grid, {"#": "#f8fafc"}, 124, 86, 4)
    elif sky["celestial"] == "sun":
        sun_grid = [
            "..YY..",
            ".YYYY.",
            "YYYYYY",
            "YYYYYY",
            ".YYYY.",
            "..YY..",
        ]
        celestial_svg = render_pixel_sprite(sun_grid, {"Y": "#fef08a"}, 130, 88, 4)
    elif sky["celestial"] in ("rising_sun", "setting_sun"):
        sun_grid = [
            "..OO..",
            ".OYYO.",
            "OYYYYO",
            "OYYYYO",
        ]
        celestial_svg = render_pixel_sprite(sun_grid, {"O": "#fb923c", "Y": "#fde047"}, 126, 152 if sky["celestial"] == "rising_sun" else 142, 4)

    stars_svg = ""
    if sky["stars"]:
        op = sky["star_opacity"]
        stars_svg = f'''
      <rect x="74" y="92" width="4" height="4" fill="#f8fafc" opacity="{op}" class="twinkle1"/>
      <rect x="92" y="122" width="4" height="4" fill="#cbd5e1" opacity="{op}" class="twinkle2"/>
      <rect x="148" y="102" width="4" height="4" fill="#fef08a" opacity="{op}" class="twinkle3"/>
      <rect x="156" y="140" width="4" height="4" fill="#e2e8f0" opacity="{op}" class="twinkle1"/>
      <rect x="82" y="156" width="4" height="4" fill="#94a3b8" opacity="{op}" class="twinkle2"/>'''

    # Tiny potted succulent easter egg on windowsill
    sill_plant = render_pixel_sprite(
        [".G.G.", "GGGGG", ".TTT.", ".TTT."],
        {"G": "#4ade80", "T": "#b45309"},
        68,
        173,
        4,
    )

    # Tiny IITJ pennant banner easter egg (between window & nameplate)
    pennant_svg = (
        f'<polygon points="200,44 252,58 200,72" fill="{t["pennant_bg"]}"/>'
        f'<rect x="197" y="42" width="4" height="34" fill="{t["frame"]}"/>'
        f'<text x="206" y="61" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
        f'font-size="9" font-weight="700" fill="{t["pennant_text"]}">IITJ</text>'
    )

    # Potted floor plant (left)
    plant_svg = render_pixel_sprite(
        [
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
        ],
        {"G": "#22c55e", "T": "#8b4528", "D": "#a85a38"},
        104,
        246,
        6,
    )

    # Sleeping orange pixel cat (right floor)
    cat_svg = render_pixel_sprite(
        [
            "...........O..O.",
            "...........OOOO.",
            "OO..OOOOOOOOOOO.",
            ".OOLLLLLLLOOWOO.",
            ".OLLLLLLLOOOOOO.",
            "..OOOOOOOOOOOOO.",
            "...OO..OO..OO...",
        ],
        {"O": "#f59e0b", "L": "#fb923c", "W": "#7c2d12"},
        616,
        286,
        5,
    )

    # Books on top shelf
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

    # Golden pixel trophies
    cups_svg = "".join(
        f'<rect x="{cx}" y="176" width="18" height="14" fill="#fbbf24"/>'
        f'<rect x="{cx+2}" y="178" width="4" height="8" fill="#fef08a"/>'
        f'<rect x="{cx+5}" y="190" width="8" height="6" fill="#d97706"/>'
        f'<rect x="{cx+2}" y="196" width="14" height="4" fill="#b45309"/>'
        for cx in (658, 692, 726)
    )

    # Real IST wall clock hands
    cx_clk, cy_clk = 590, 48
    min_angle = math.radians(now_ist.minute * 6 - 90)
    hr_angle = math.radians(((now_ist.hour % 12) + now_ist.minute / 60.0) * 30 - 90)
    hx = cx_clk + 10 * math.cos(hr_angle)
    hy = cy_clk + 10 * math.sin(hr_angle)
    mx = cx_clk + 14.5 * math.cos(min_angle)
    my = cy_clk + 14.5 * math.sin(min_angle)

    # Monitor commit lines
    commits = data.get("recent_commits", [])[:6]
    screen_lines = []
    sy = 130
    for idx, (rname, msg) in enumerate(commits):
        prefix = f"{rname}: "
        max_msg = max(12, 39 - len(prefix))
        short_msg = truncate(msg, max_msg)
        line_color = "#7dd3fc" if idx % 2 == 0 else "#93c5fd"
        screen_lines.append(
            f'<text x="278" y="{sy}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
            f'font-size="9.5" fill="{line_color}">'
            f'<tspan fill="#34d399">{esc(prefix)}</tspan>'
            f'{esc(short_msg)}</text>'
        )
        sy += 13.5
    screen_lines.append(
        f'<text x="278" y="{sy+4}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
        f'font-size="9.5" fill="#e2e8f0">$ git log --oneline</text>'
    )
    screen_lines.append(
        f'<rect x="394" y="{sy-5}" width="6" height="10" fill="#4ade80" class="cursor"/>'
    )

    # Nameplate
    name_w = pixel_text_width(display_name, scale=3, spacing=1)
    plate_w = max(210, name_w + 34)
    plate_x = 398 - plate_w / 2
    nameplate_svg = (
        f'<rect x="{plate_x-4:.1f}" y="28" width="{plate_w+8:.1f}" height="46" rx="4" fill="{t["plate_frame"]}"/>'
        f'<rect x="{plate_x:.1f}" y="32" width="{plate_w:.1f}" height="38" rx="2" fill="{t["plate_bg"]}"/>'
        f'<rect x="{plate_x+2:.1f}" y="34" width="{plate_w-4:.1f}" height="34" fill="none" stroke="{t["plate_inner"]}" stroke-width="1"/>'
        + render_pixel_text(display_name, 398, 41, scale=3, fill=t["plate_text"], spacing=1, align="center")
    )

    # Floating Z above cat
    z_svg = render_pixel_text("Z", 698, 250, scale=2, fill=t["text_muted"], extra_attr='class="zzz"')
    z2_svg = render_pixel_text("Z", 714, 232, scale=2, fill=t["text_subtle"], extra_attr='class="zzz2"')

    lamp_cone = (
        f'<g class="lamp"><polygon points="222,162 248,162 266,246 204,246" fill="url(#lampGlow)"/></g>'
        if sky["lamp_on"]
        else ""
    )
    lamp_shade = "#facc15" if sky["lamp_on"] else "#d4c39c"
    lamp_rim = "#fef08a" if sky["lamp_on"] else "#e5dbc0"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(data['name'])} retro pixel room banner ({sky['label']} IST)">
  <defs>
    <clipPath id="cardClip"><rect width="{W}" height="{H}" rx="18"/></clipPath>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{sky['sky0']}"/>
      <stop offset="55%" stop-color="{sky['sky1']}"/>
      <stop offset="100%" stop-color="{sky['sky2']}"/>
    </linearGradient>
    <linearGradient id="lampGlow" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#facc15" stop-opacity="{sky['lamp_opacity']}"/>
      <stop offset="100%" stop-color="#facc15" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="screenGlow" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#0f172a" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="deskTop" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['desk0']}"/>
      <stop offset="100%" stop-color="{t['desk1']}"/>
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
      .cloud {{ animation: drift 16s infinite ease-in-out; }}
      @keyframes twinkle {{ 0%, 100% {{ opacity: 0.95; }} 50% {{ opacity: 0.25; }} }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes floatz {{ 0% {{ transform: translateY(4px); opacity: 0; }} 30% {{ opacity: 0.9; }} 80% {{ opacity: 0.6; }} 100% {{ transform: translateY(-10px); opacity: 0; }} }}
      @keyframes steam {{ 0% {{ transform: translateY(0px); opacity: 0.65; }} 100% {{ transform: translateY(-16px); opacity: 0; }} }}
      @keyframes warmglow {{ 0%, 100% {{ opacity: 0.92; }} 50% {{ opacity: 0.68; }} }}
      @keyframes drift {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(6px); }} }}
    </style>
  </defs>

  <g clip-path="url(#cardClip)">
    <!-- Wall -->
    <rect width="{W}" height="310" fill="{t['wall']}"/>
    {stripes}

    <!-- Baseboard -->
    <rect x="0" y="294" width="{W}" height="16" fill="{t['baseboard']}"/>
    <rect x="0" y="294" width="{W}" height="3" fill="{t['baseboard_top']}"/>

    <!-- Floor -->
    <rect x="0" y="310" width="{W}" height="{H-310}" fill="{t['floor']}"/>
    {''.join(floor_lines)}
    <rect x="0" y="310" width="{W}" height="6" fill="#000000" opacity="0.22"/>

    <!-- Window (Left) -->
    <rect x="52" y="68" width="128" height="122" rx="3" fill="{t['frame']}"/>
    <rect x="60" y="76" width="112" height="106" fill="url(#skyGrad)"/>
    <g shape-rendering="crispEdges">
      {stars_svg}
      <g class="cloud">
        <rect x="70" y="128" width="26" height="6" fill="{sky['cloud']}" opacity="0.72"/>
        <rect x="76" y="122" width="14" height="6" fill="{sky['cloud']}" opacity="0.82"/>
        <rect x="128" y="148" width="32" height="6" fill="{sky['cloud']}" opacity="0.65"/>
        <rect x="136" y="142" width="16" height="6" fill="{sky['cloud']}" opacity="0.78"/>
      </g>
    </g>
    {celestial_svg}
    <rect x="114" y="76" width="4" height="106" fill="{t['frame']}"/>
    <rect x="60" y="127" width="112" height="4" fill="{t['frame']}"/>
    <rect x="44" y="188" width="144" height="10" rx="2" fill="{t['sill']}"/>
    <rect x="44" y="196" width="144" height="3" fill="{t['sill_shadow']}"/>
    {sill_plant}

    <!-- IITJ Pennant Easter Egg -->
    {pennant_svg}

    <!-- Nameplate -->
    {nameplate_svg}

    <!-- Real IST Wall Clock -->
    <circle cx="{cx_clk}" cy="{cy_clk}" r="24" fill="{t['clock_rim']}"/>
    <circle cx="{cx_clk}" cy="{cy_clk}" r="20" fill="{t['clock_bg']}"/>
    <line x1="{cx_clk}" y1="{cy_clk}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="{t['clock_hand']}" stroke-width="2.5" stroke-linecap="square"/>
    <line x1="{cx_clk}" y1="{cy_clk}" x2="{mx:.1f}" y2="{my:.1f}" stroke="{t['clock_hand']}" stroke-width="1.8" stroke-linecap="square"/>
    <rect x="{cx_clk-2}" y="{cy_clk-2}" width="4" height="4" fill="#d97706"/>
    <rect x="{cx_clk-1}" y="30" width="2" height="3" fill="#64748b"/>
    <rect x="{cx_clk-1}" y="63" width="2" height="3" fill="#64748b"/>
    <rect x="572" y="{cy_clk-1}" width="3" height="2" fill="#64748b"/>
    <rect x="605" y="{cy_clk-1}" width="3" height="2" fill="#64748b"/>

    <!-- Shelves (Right) -->
    <rect x="600" y="134" width="176" height="9" fill="{t['shelf']}"/>
    <rect x="600" y="143" width="176" height="4" fill="{t['shelf_shadow']}"/>
    {books_svg}
    <rect x="600" y="200" width="176" height="9" fill="{t['shelf']}"/>
    <rect x="600" y="209" width="176" height="4" fill="{t['shelf_shadow']}"/>
    {cups_svg}

    <!-- Floor Plant -->
    {plant_svg}

    <!-- Monitor Glow -->
    <rect x="242" y="90" width="312" height="176" rx="16" fill="url(#screenGlow)"/>

    <!-- Desk Lamp -->
    {lamp_cone}
    <rect x="218" y="236" width="30" height="8" fill="#334155"/>
    <rect x="230" y="176" width="6" height="60" fill="#475569"/>
    <rect x="212" y="148" width="42" height="18" rx="2" fill="{lamp_shade}"/>
    <rect x="216" y="162" width="34" height="5" fill="{lamp_rim}"/>

    <!-- Monitor -->
    <rect x="262" y="102" width="272" height="140" rx="6" fill="#293548"/>
    <rect x="268" y="108" width="260" height="122" rx="3" fill="#0b111b"/>
    <rect x="268" y="108" width="260" height="12" fill="#131e30"/>
    <circle cx="277" cy="114" r="2.2" fill="#ef4444"/>
    <circle cx="285" cy="114" r="2.2" fill="#f59e0b"/>
    <circle cx="293" cy="114" r="2.2" fill="#22c55e"/>
    <text x="521" y="117" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="7.5" fill="#94a3b8">{esc(status_text)}</text>
    <rect x="382" y="242" width="32" height="18" fill="#1e293b"/>
    <rect x="358" y="256" width="80" height="7" rx="2" fill="#334155"/>

    <!-- Live Commit Log -->
    {''.join(screen_lines)}

    <!-- Coffee Mug + Steam -->
    <g shape-rendering="crispEdges">
      <rect x="542" y="220" width="22" height="24" fill="#f1f5f9" stroke="#64748b" stroke-width="0.8"/>
      <rect x="542" y="220" width="22" height="4" fill="#78350f"/>
      <rect x="564" y="224" width="6" height="14" fill="#cbd5e1" stroke="#64748b" stroke-width="0.6"/>
      <rect x="546" y="228" width="4" height="10" fill="#e2e8f0"/>
      <rect x="548" y="206" width="4" height="8" fill="#cbd5e1" class="steam1"/>
      <rect x="556" y="200" width="4" height="10" fill="#94a3b8" class="steam2"/>
    </g>

    <!-- Desk -->
    <rect x="190" y="244" width="406" height="16" rx="2" fill="url(#deskTop)"/>
    <rect x="190" y="258" width="406" height="5" fill="{t['desk_shadow']}"/>
    <rect x="206" y="263" width="18" height="76" fill="{t['desk_leg']}"/>
    <rect x="562" y="263" width="18" height="76" fill="{t['desk_leg']}"/>
    <rect x="206" y="263" width="4" height="76" fill="{t['desk_leg_hi']}"/>
    <rect x="562" y="263" width="4" height="76" fill="{t['desk_leg_hi']}"/>

    <!-- Chair -->
    <rect x="358" y="268" width="82" height="12" rx="3" fill="{t['chair_top']}"/>
    <rect x="394" y="280" width="10" height="52" fill="{t['chair_base']}"/>
    <rect x="368" y="330" width="62" height="7" rx="2" fill="{t['chair_base']}"/>

    <!-- Sleeping Cat & Zzz -->
    {cat_svg}
    {z_svg}
    {z2_svg}

    <!-- Subtle handle + sky mode -->
    <text x="{W-20}" y="{H-14}" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11" fill="{t['watermark']}" opacity="0.72">@{esc(USERNAME)} · {esc(sky['label'])}</text>
    <rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="17.5" fill="none" stroke="{t['border']}" stroke-width="1.5"/>
  </g>
</svg>
'''


# ---------------------------------------------------------------------------
# SVG 2: ABOUT Card
# ---------------------------------------------------------------------------
def build_about_svg(data: dict[str, Any], theme: dict[str, Any]) -> str:
    W, H = 860, 206
    t = theme
    avatar_png = ASSETS_DIR / "avatar_pixel.png"
    avatar_svg = ""
    if avatar_png.exists():
        b64 = base64.b64encode(avatar_png.read_bytes()).decode("ascii")
        avatar_svg = (
            f'<image x="706" y="47" width="112" height="112" '
            f'href="data:image/png;base64,{b64}" '
            f'style="image-rendering:pixelated;" preserveAspectRatio="xMidYMid slice"/>'
        )

    followers = data.get("followers", 1)
    followers_label = "follower" if followers == 1 else "followers"
    repos_count = data.get("public_repos", 7)
    meta_line = f"India · IIT Jodhpur | Testkart · {followers} {followers_label} · {repos_count} repositories"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="About {esc(data['name'])}">
  <defs>
    <linearGradient id="aboutBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <clipPath id="aboutAvatarClip"><rect x="706" y="47" width="112" height="112" rx="4"/></clipPath>
  </defs>
  <rect width="{W}" height="{H}" rx="16" fill="url(#aboutBg)"/>
  <rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="15.5" fill="none" stroke="{t['border']}" stroke-width="1.5"/>

  <text x="40" y="42" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="13" font-weight="700" letter-spacing="1.4" fill="{t['accent']}">&gt; ABOUT</text>
  <text x="40" y="82" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="31" font-weight="700" fill="{t['text']}">{esc(data['name'])}</text>
  <text x="40" y="112" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="14.5" fill="{t['text_body']}">I like building things that probably didn&apos;t need to exist,</text>
  <text x="40" y="133" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="14.5" fill="{t['text_body']}">but now that they do, let&apos;s make them useful.</text>
  <text x="40" y="162" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="12" fill="{t['text_muted']}">APM @ Testkart · Applied AI, RL sims &amp; multi-agent systems.</text>
  <text x="40" y="180" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11.5" fill="{t['text_subtle']}">{esc(meta_line)}</text>

  <rect x="696" y="37" width="132" height="132" rx="10" fill="{t['avatar_mat']}"/>
  <rect x="703" y="44" width="118" height="118" rx="6" fill="{t['avatar_inner']}"/>
  <g clip-path="url(#aboutAvatarClip)">{avatar_svg}</g>
</svg>
'''


# ---------------------------------------------------------------------------
# SVG 3: STATS Bar
# ---------------------------------------------------------------------------
def build_stats_svg(data: dict[str, Any], theme: dict[str, Any]) -> str:
    W, H = 860, 108
    t = theme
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
        parts.append(render_pixel_text(val, cx, 26, scale=4, fill=t["text"], spacing=1, align="center"))
        parts.append(
            f'<text x="{cx:.1f}" y="80" text-anchor="middle" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
            f'font-size="12" font-weight="600" letter-spacing="1.6" fill="{t["text_muted"]}">{esc(label)}</text>'
        )
        if idx > 0:
            dx = col_w * idx
            parts.append(f'<line x1="{dx:.1f}" y1="24" x2="{dx:.1f}" y2="{H-24}" stroke="{t["divider"]}" stroke-width="1"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub retro stats">
  <defs>
    <linearGradient id="statsBg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="50%" stop-color="{t['bg1']}"/>
      <stop offset="100%" stop-color="{t['bg0']}"/>
    </linearGradient>
  </defs>
  <rect width="{W}" height="{H}" rx="14" fill="url(#statsBg)"/>
  <rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="13.5" fill="none" stroke="{t['border']}" stroke-width="1.5"/>
  {''.join(parts)}
</svg>
'''


# ---------------------------------------------------------------------------
# SVG 4: Retro 52-Week Contribution Heatmap Card
# ---------------------------------------------------------------------------
def build_contributions_svg(data: dict[str, Any], theme: dict[str, Any]) -> str:
    W, H = 860, 212
    t = theme
    heat = t["heat"]
    days = data.get("contribution_days") or []

    # Organize into Sunday-start weeks (last 53 columns max)
    weeks: list[list[dict[str, Any] | None]] = []
    if days:
        ordered = sorted(days, key=lambda d: d["date"])
        # Pad start of first week if not Sunday (weekday % 7 != 6? Python Monday=0, Sunday=6)
        first_dt = datetime.strptime(ordered[0]["date"], "%Y-%m-%d")
        lead_pad = (first_dt.weekday() + 1) % 7
        padded: list[dict[str, Any] | None] = [None] * lead_pad + list(ordered)
        for i in range(0, len(padded), 7):
            col = padded[i : i + 7]
            if len(col) < 7:
                col = col + [None] * (7 - len(col))
            weeks.append(col)
        if len(weeks) > 53:
            weeks = weeks[-53:]
    else:
        weeks = [[None] * 7 for _ in range(52)]

    cell = 11
    gap = 3.5
    step = cell + gap
    grid_w = len(weeks) * step - gap
    ox = (W - grid_w) / 2 + 12
    oy = 66

    # Month labels + day cells
    cells_svg = []
    month_svg = []
    last_month = ""
    for wi, week in enumerate(weeks):
        wx = ox + wi * step
        # Find first valid date in week for month header
        for d in week:
            if d:
                try:
                    dt = datetime.strptime(d["date"], "%Y-%m-%d")
                    mname = dt.strftime("%b")
                    if mname != last_month and dt.day <= 7:
                        month_svg.append(
                            f'<text x="{wx:.1f}" y="{oy - 8}" '
                            f'font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
                            f'font-size="9.5" fill="{t["text_subtle"]}">{mname}</text>'
                        )
                        last_month = mname
                except ValueError:
                    pass
                break
        for di, d in enumerate(week):
            if d is None:
                continue
            lvl = max(0, min(4, int(d.get("level", 0))))
            wy = oy + di * step
            cells_svg.append(
                f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{cell}" height="{cell}" rx="2" fill="{heat[lvl]}"/>'
            )

    # Day labels (Mon, Wed, Fri)
    day_labels = "".join(
        f'<text x="{ox - 9:.1f}" y="{oy + row * step + 9:.1f}" text-anchor="end" '
        f'font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
        f'font-size="9" fill="{t["text_subtle"]}">{lbl}</text>'
        for row, lbl in ((1, "M"), (3, "W"), (5, "F"))
    )

    # Legend (top right)
    leg_x = W - 150
    legend = [
        f'<text x="{leg_x - 8}" y="38" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="10" fill="{t["text_subtle"]}">Less</text>'
    ]
    for i, col in enumerate(heat):
        legend.append(f'<rect x="{leg_x + i * 14}" y="29" width="10" height="10" rx="2" fill="{col}"/>')
    legend.append(
        f'<text x="{leg_x + 5 * 14 + 4}" y="38" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="10" fill="{t["text_subtle"]}">More</text>'
    )

    total = int(data.get("total_commits", 0))
    cur_s = int(data.get("current_streak", 0))
    best_s = int(data.get("best_streak", 0))
    peak = data.get("peak_day")
    peak_str = f"{peak['count']} ({format_short_date(peak['date'])})" if peak and peak.get("count", 0) > 0 else "—"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub contribution heatmap">
  <defs>
    <linearGradient id="heatBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
  </defs>
  <rect width="{W}" height="{H}" rx="16" fill="url(#heatBg)"/>
  <rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="15.5" fill="none" stroke="{t['border']}" stroke-width="1.5"/>

  <text x="38" y="38" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="12.5" font-weight="700" letter-spacing="1.4" fill="{t['accent']}">&gt; CONTRIBUTIONS</text>
  {''.join(legend)}

  {''.join(month_svg)}
  {day_labels}
  <g shape-rendering="crispEdges">{''.join(cells_svg)}</g>

  <line x1="38" y1="176" x2="{W-38}" y2="176" stroke="{t['divider']}" stroke-width="1"/>
  <text x="38" y="196" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11.5" fill="{t['text_muted']}">
    <tspan fill="{t['text']}" font-weight="700">{total}</tspan> contributions last year  ·  Current streak <tspan fill="{t['accent']}" font-weight="700">{cur_s}D</tspan>  ·  Best <tspan fill="{t['text']}" font-weight="700">{best_s}D</tspan>
  </text>
  <text x="{W-38}" y="196" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11.5" fill="{t['text_muted']}">
    Peak day: <tspan fill="{t['accent']}" font-weight="700">{esc(peak_str)}</tspan>
  </text>
</svg>
'''


# ---------------------------------------------------------------------------
# SVG 5–8: Featured Repo Pixel Cards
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


def build_repo_card_svg(repo_cfg: dict[str, Any], live_info: dict[str, Any], theme: dict[str, Any]) -> str:
    W, H = 420, 152
    t = theme
    title = repo_cfg["title"]
    desc_lines = repo_cfg["description"]
    stars = int(live_info.get("stars", 0))
    lang = live_info.get("language") or repo_cfg["fallback_lang"]

    badge_code, badge_bg, badge_fg = LANG_BADGES.get(lang, (lang[:2].upper(), "#334155", "#f8fafc"))

    icon_rows, base_pal = REPO_ICONS[repo_cfg["icon"]]
    mod = t["icon_palette_mod"]
    icon_pal = {k: (mod.get(v, v) if mod else v) for k, v in base_pal.items()}
    sx = 22 + (96 - len(icon_rows[0]) * 6) / 2
    sy = 28 + (96 - len(icon_rows) * 6) / 2
    icon_svg = render_pixel_sprite(icon_rows, icon_pal, sx, sy, 6)

    star_svg = render_pixel_sprite(["..#..", "..#..", "#####", ".###.", "#...#"], {"#": t["accent"]}, 138, 113, 2)

    lang_text_x = W - 24
    chip_w = 24
    char_widths = {"Python": 40, "TypeScript": 59, "JavaScript": 59, "HTML": 34}
    chip_x = lang_text_x - char_widths.get(lang, len(lang) * 6.2) - chip_w - 7

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)} repository card">
  <defs>
    <linearGradient id="repoBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <linearGradient id="tileBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['tile0']}"/>
      <stop offset="100%" stop-color="{t['tile1']}"/>
    </linearGradient>
  </defs>
  <rect width="{W}" height="{H}" rx="14" fill="url(#repoBg)"/>
  <rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="13.5" fill="none" stroke="{t['border']}" stroke-width="1.5"/>

  <rect x="22" y="28" width="96" height="96" rx="10" fill="url(#tileBg)" stroke="{t['tile_border']}" stroke-width="1"/>
  {icon_svg}

  <text x="138" y="48" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="16" font-weight="700" fill="{t['text']}">{esc(title)}</text>
  <text x="138" y="72" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="12.5" fill="{t['text_muted']}">{esc(desc_lines[0])}</text>
  <text x="138" y="89" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="12.5" fill="{t['text_muted']}">{esc(desc_lines[1])}</text>

  {star_svg}
  <text x="154" y="122" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="12.5" font-weight="700" fill="{t['accent']}">{esc(format_count(stars))}</text>

  <rect x="{chip_x:.1f}" y="110" width="{chip_w}" height="15" rx="3" fill="{badge_bg}"/>
  <text x="{chip_x + chip_w/2:.1f}" y="121" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5" font-weight="700" fill="{badge_fg}">{esc(badge_code)}</text>
  <text x="{lang_text_x}" y="122" text-anchor="end" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="12" font-weight="500" fill="{t['text_body']}">{esc(lang)}</text>
</svg>
'''


# ---------------------------------------------------------------------------
# SVG 9: Retro > STACK Card
# ---------------------------------------------------------------------------
def build_stack_svg(theme: dict[str, Any]) -> str:
    W, H = 860, 166
    t = theme
    cols = [
        ("LANGUAGES", ["Python", "TypeScript", "SQL", "HTML / CSS"], "#38bdf8"),
        ("AI & SIMULATION", ["Q-Learning", "RL / OpenEnv", "Multi-Agent", "Gemini AI"], "#4ade80"),
        ("BACKEND & TOOLS", ["FastAPI", "REST APIs", "Vercel", "Git & Actions"], "#f59e0b"),
    ]
    col_w = (W - 76) / 3
    parts = []
    for ci, (heading, items, dot_col) in enumerate(cols):
        cx = 38 + ci * col_w
        parts.append(f'<rect x="{cx:.1f}" y="58" width="6" height="6" fill="{dot_col}" shape-rendering="crispEdges"/>')
        parts.append(
            f'<text x="{cx + 12:.1f}" y="65" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
            f'font-size="10.5" font-weight="700" letter-spacing="1.2" fill="{t["text_muted"]}">{esc(heading)}</text>'
        )
        # Render 2x2 retro pill chips
        for ii, label in enumerate(items):
            r, c = divmod(ii, 2)
            pw = 114
            px = cx + c * (pw + 10)
            py = 80 + r * 34
            parts.append(
                f'<rect x="{px:.1f}" y="{py}" width="{pw}" height="26" rx="6" '
                f'fill="{t["chip_bg"]}" stroke="{t["chip_border"]}" stroke-width="1"/>'
            )
            parts.append(
                f'<text x="{px + pw/2:.1f}" y="{py + 17}" text-anchor="middle" '
                f'font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
                f'font-size="11" font-weight="600" fill="{t["chip_text"]}">{esc(label)}</text>'
            )
        if ci > 0:
            dx = cx - 14
            parts.append(f'<line x1="{dx:.1f}" y1="54" x2="{dx:.1f}" y2="{H-24}" stroke="{t["divider"]}" stroke-width="1"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tech stack card">
  <defs>
    <linearGradient id="stackBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
  </defs>
  <rect width="{W}" height="{H}" rx="16" fill="url(#stackBg)"/>
  <rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="15.5" fill="none" stroke="{t['border']}" stroke-width="1.5"/>

  <text x="38" y="38" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="12.5" font-weight="700" letter-spacing="1.4" fill="{t['accent']}">&gt; STACK</text>
  <text x="{W-38}" y="38" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11" fill="{t['text_subtle']}">~/toolkit</text>
  {''.join(parts)}
</svg>
'''


# ---------------------------------------------------------------------------
# SVG 10: Retro > EXPERIENCE Card
# ---------------------------------------------------------------------------
def build_experience_svg(theme: dict[str, Any]) -> str:
    W, H = 860, 170
    t = theme

    briefcase_icon = render_pixel_sprite(
        [
            "..####..",
            ".#....#.",
            "########",
            "##.YY.##",
            "########",
            "########",
        ],
        {"#": t["accent_alt"], "Y": "#f59e0b"},
        54,
        78,
        3,
    )
    cap_icon = render_pixel_sprite(
        [
            "...##...",
            ".######.",
            "########",
            ".######.",
            "..####.Y",
            "..####.Y",
        ],
        {"#": t["accent"], "Y": "#f59e0b"},
        466,
        78,
        3,
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Experience and education card">
  <defs>
    <linearGradient id="expBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
  </defs>
  <rect width="{W}" height="{H}" rx="16" fill="url(#expBg)"/>
  <rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="15.5" fill="none" stroke="{t['border']}" stroke-width="1.5"/>

  <text x="38" y="38" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="12.5" font-weight="700" letter-spacing="1.4" fill="{t['accent']}">&gt; EXPERIENCE</text>
  <text x="{W-38}" y="38" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11" fill="{t['text_subtle']}">~/timeline</text>

  <!-- Left: Testkart -->
  <rect x="38" y="62" width="56" height="56" rx="10" fill="{t['exp_badge_bg']}" stroke="{t['exp_badge_border']}" stroke-width="1"/>
  {briefcase_icon}
  <text x="110" y="76" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="15.5" font-weight="700" fill="{t['text']}">Testkart</text>
  <rect x="318" y="63" width="70" height="19" rx="4" fill="{t['chip_bg']}" stroke="{t['chip_border']}" stroke-width="1"/>
  <text x="353" y="76" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5" font-weight="700" fill="{t['accent']}">CURRENT</text>
  <text x="110" y="96" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="12.5" font-weight="600" fill="{t['text_body']}">Associate Product Manager</text>
  <text x="110" y="116" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="11.5" fill="{t['text_muted']}">Product workflows, AI features &amp; exam agents.</text>

  <line x1="422" y1="58" x2="422" y2="{H-24}" stroke="{t['divider']}" stroke-width="1"/>

  <!-- Right: IIT Jodhpur -->
  <rect x="450" y="62" width="56" height="56" rx="10" fill="{t['exp_badge_bg']}" stroke="{t['exp_badge_border']}" stroke-width="1"/>
  {cap_icon}
  <text x="522" y="76" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="15.5" font-weight="700" fill="{t['text']}">IIT Jodhpur</text>
  <rect x="742" y="63" width="80" height="19" rx="4" fill="{t['chip_bg']}" stroke="{t['chip_border']}" stroke-width="1"/>
  <text x="782" y="76" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5" font-weight="700" fill="{t['accent_alt']}">2ND YEAR</text>
  <text x="522" y="96" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="12.5" font-weight="600" fill="{t['text_body']}">B.S. Applied AI &amp; Data Science</text>
  <text x="522" y="116" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="11.5" fill="{t['text_muted']}">RL, multi-agent systems &amp; simulation modeling.</text>

  <line x1="38" y1="138" x2="{W-38}" y2="138" stroke="{t['divider']}" stroke-width="1"/>
  <text x="{W/2:.1f}" y="156" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="10.5" fill="{t['text_subtle']}">Open to collaborating on AI/ML, RL research, simulations &amp; technically challenging builds</text>
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    data = fetch_github_data()
    now_ist = datetime.now(IST)
    repos_map = data.get("repos", {})

    for theme_name, theme in THEMES.items():
        suf = theme["suffix"]
        (ASSETS_DIR / f"hero{suf}.svg").write_text(build_hero_svg(data, theme, now_ist), encoding="utf-8")
        (ASSETS_DIR / f"about{suf}.svg").write_text(build_about_svg(data, theme), encoding="utf-8")
        (ASSETS_DIR / f"stats{suf}.svg").write_text(build_stats_svg(data, theme), encoding="utf-8")
        (ASSETS_DIR / f"contributions{suf}.svg").write_text(build_contributions_svg(data, theme), encoding="utf-8")
        (ASSETS_DIR / f"stack{suf}.svg").write_text(build_stack_svg(theme), encoding="utf-8")
        (ASSETS_DIR / f"experience{suf}.svg").write_text(build_experience_svg(theme), encoding="utf-8")
        for cfg in FEATURED_REPOS:
            live = repos_map.get(cfg["name"], {})
            (ASSETS_DIR / f"{cfg['filename']}{suf}.svg").write_text(
                build_repo_card_svg(cfg, live, theme), encoding="utf-8"
            )

    print(
        f"Generated Dark + Light SVGs for @{USERNAME} | IST={now_ist.strftime('%Y-%m-%d %H:%M')} "
        f"| sky={get_ist_sky(now_ist)['label']} | commits={data['total_commits']} "
        f"prs={data['pull_requests']} stars={data['total_stars']} "
        f"cur={data['current_streak']}D best={data['best_streak']}D"
    )


if __name__ == "__main__":
    main()
