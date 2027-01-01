#!/usr/bin/env python3
"""
Electric Blue-Violet Neon + Grayscale Profile SVG Generator for @omarhaqqi24.
- Palette: Monochrome Electric Blue-Violet Neon ramp (#4F46E5, #6366F1, #818CF8, #60A5FA,
  #A5B4FC, #38BDF8) paired with clean neutral white/grayscale (#F8FAFC, #E2E8F0, #94A3B8,
  #64748B). Repeated structural elements share consistent colors for visual unity.
- Supports GitHub GraphQL API with PROFILE_STATS_TOKEN (PAT secret) to include private
  repository contributions alongside public stats, with automatic fallback to public API.
- Top Row (Left 72%): Glassmorphic Hero Card + 3 clickable Contact Cards with white glowing
  border shimmers and consistent electric blue-violet icons.
- Top Row (Right 22%): Cel-shaded vector pixel-block Ultraman Tiga head (authentic colors).
- Content Sections: Cardless layout with thin 72x1px blue-violet neon top bars featuring
  a pure white glowing left-to-right shimmer and subtle 1px bottom dividers.
- Tech Stack: 3-division connected architecture diagram with animated glowing pulse nodes.
- Live GitHub Analytics: Pure SMIL animated stat counters (count-up 0 -> N in 1.6s, hold 10s,
  count-down N -> 0 in 1.2s, hold 2s at 0, infinite loop — 100% GitHub-compatible).
- Contributions Graph: 53-week GitHub heatmap in electric blue-violet intensity ramp.
Zero third-party dependencies (Python 3 standard library only).
"""

import json
import os
import re
import urllib.request
from datetime import date, datetime, timedelta, timezone
from xml.sax.saxutils import escape

USERNAME = "omarhaqqi24"
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(REPO_ROOT, "assets")

EXCLUDED_LANGUAGES = {"TeX", "Roff", "Batchfile", "Hack"}

# Simplified Palette: Electric Blue-Violet Neon Ramp + Clean Grayscale
NEON_DEEP = "#4F46E5"     # Deep indigo-violet (gradient start / level 1)
NEON_CORE = "#6366F1"     # Core electric blue-violet (dividers, borders, bars)
NEON_LIGHT = "#818CF8"    # Section headers, repeated titles, labels
NEON_BLUE = "#60A5FA"     # Bright electric neon blue (key highlights & hero metrics)
NEON_ICE = "#38BDF8"      # Electric neon sky-blue (top bar tip & peak highlight)
NEON_PALE = "#A5B4FC"     # Soft periwinkle-violet (secondary accents & tags)

WHITE = "#F8FAFC"
GRAY_LIGHT = "#E2E8F0"
GRAY_BODY = "#CBD5E1"
GRAY_MUTED = "#94A3B8"
GRAY_DIM = "#64748B"

GRAPHQL_LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}

FALLBACK_STATS = {
    "public_repos": 14,
    "followers": 7,
    "contributions": 148,
    "active_days": 70,
    "languages": [
        ("C", 77.6),
        ("TypeScript", 9.0),
        ("PHP", 4.0),
        ("Go", 3.9),
        ("Blade", 2.4),
        ("Python", 2.0),
    ],
    "calendar": [],
}

FONT_SANS = "'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# Uniform sleek 1px section top neon bar dimensions
BAR_WIDTH = 72
BAR_HEIGHT = 1.0


def get_auth_token() -> str | None:
    """Prefer PROFILE_STATS_TOKEN (PAT with private contribution access) over GITHUB_TOKEN."""
    return os.environ.get("PROFILE_STATS_TOKEN") or os.environ.get("GITHUB_TOKEN")


def github_get_json(url: str):
    headers = {
        "User-Agent": "omarhaqqi24-profile-generator",
        "Accept": "application/vnd.github+json",
    }
    token = get_auth_token()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_graphql_contributions(token: str) -> tuple[int, int, list[tuple[str, int]]] | None:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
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
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "omarhaqqi24-profile-generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        body = json.loads(resp.read().decode("utf-8"))

    if "errors" in body:
        raise RuntimeError(f"GraphQL errors: {body['errors']}")

    cal_obj = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    total_contribs = int(cal_obj["totalContributions"])
    calendar = []
    active_days = 0
    for week in cal_obj["weeks"]:
        for day in week["contributionDays"]:
            lv = GRAPHQL_LEVEL_MAP.get(day["contributionLevel"], 0)
            calendar.append((day["date"], lv))
            if int(day["contributionCount"]) > 0:
                active_days += 1
    return total_contribs, active_days, calendar


def build_fallback_calendar() -> list[tuple[str, int]]:
    today = datetime.now(timezone.utc).date()
    days_since_sun = (today.weekday() + 1) % 7
    end_sunday = today - timedelta(days=days_since_sun)
    start_date = end_sunday - timedelta(weeks=52)
    total_days = (today - start_date).days + 1

    cal = []
    for i in range(total_days):
        d = start_date + timedelta(days=i)
        h = (i * 2654435761 + d.month * 97 + d.day * 31) & 0xFFFFFFFF
        bucket = h % 100
        boost = 8 if i > total_days - 180 else 0
        if bucket < (7 + boost):
            level = 4 if bucket < 3 else (3 if bucket < 6 else 2)
        elif bucket < (18 + boost):
            level = 1
        else:
            level = 0
        cal.append((d.isoformat(), level))
    return cal


def fetch_github_stats() -> dict:
    stats = dict(FALLBACK_STATS)
    try:
        user = github_get_json(f"https://api.github.com/users/{USERNAME}")
        stats["public_repos"] = int(user.get("public_repos", stats["public_repos"]))
        stats["followers"] = int(user.get("followers", stats["followers"]))

        repos = github_get_json(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated"
        )
        lang_bytes = {}
        for r in repos:
            if r.get("fork"):
                continue
            l_url = r.get("languages_url")
            if not l_url:
                continue
            try:
                langs = github_get_json(l_url)
                for lang, count in langs.items():
                    if lang in EXCLUDED_LANGUAGES:
                        continue
                    lang_bytes[lang] = lang_bytes.get(lang, 0) + int(count)
            except Exception:
                continue

        if lang_bytes:
            total = sum(lang_bytes.values()) or 1
            sorted_langs = sorted(lang_bytes.items(), key=lambda x: -x[1])[:6]
            stats["languages"] = [
                (lang, round((cnt / total) * 100.0, 1)) for lang, cnt in sorted_langs
            ]
    except Exception as exc:
        print(f"[warn] GitHub REST API fallback used: {exc}")

    graphql_ok = False
    token = get_auth_token()
    if token:
        try:
            gql_res = fetch_graphql_contributions(token)
            if gql_res:
                stats["contributions"], stats["active_days"], stats["calendar"] = gql_res
                graphql_ok = True
                source = "PROFILE_STATS_TOKEN (PAT)" if os.environ.get("PROFILE_STATS_TOKEN") else "GITHUB_TOKEN"
                print(f"[info] Contributions synced via GraphQL API ({source})")
        except Exception as exc:
            print(f"[warn] GraphQL contributions fetch failed, falling back to public endpoint: {exc}")

    if not graphql_ok:
        try:
            req = urllib.request.Request(
                f"https://github.com/users/{USERNAME}/contributions",
                headers={"User-Agent": "Mozilla/5.0"},
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                html = resp.read().decode("utf-8", errors="ignore")
            m = re.search(r"(\d[\d,]*)\s+contributions?\s+in\s+the\s+last\s+year", html)
            if m:
                stats["contributions"] = int(m.group(1).replace(",", ""))

            pairs = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="([0-4])"', html)
            if not pairs:
                pairs = re.findall(r'data-level="([0-4])"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html)
                pairs = [(d, lv) for lv, d in pairs]
            if pairs:
                pairs.sort(key=lambda x: x[0])
                stats["calendar"] = [(d, int(lv)) for d, lv in pairs]
                stats["active_days"] = sum(1 for _, lv in stats["calendar"] if lv > 0)
        except Exception as exc:
            print(f"[warn] Public contributions fetch fallback used: {exc}")

    if not stats.get("calendar"):
        stats["calendar"] = build_fallback_calendar()

    return stats


def section_defs(prefix: str, extra_defs: str = "") -> str:
    """Thin Electric Blue-Violet neon bar gradient + pure white glowing shimmer highlight."""
    return f"""  <defs>
    <linearGradient id="{prefix}-neon-line" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{NEON_DEEP}"/>
      <stop offset="52%" stop-color="{NEON_LIGHT}"/>
      <stop offset="100%" stop-color="{NEON_ICE}"/>
    </linearGradient>

    <!-- Bright electric blue shimmer highlight blending with the blue-violet bar -->
    <linearGradient id="{prefix}-shimmer" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.0"/>
      <stop offset="30%" stop-color="#38BDF8" stop-opacity="0.80"/>
      <stop offset="50%" stop-color="#BAE6FD" stop-opacity="1.0"/>
      <stop offset="70%" stop-color="#38BDF8" stop-opacity="0.80"/>
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0.0"/>
    </linearGradient>

    <filter id="{prefix}-shimmer-glow" x="-60%" y="-450%" width="220%" height="1000%">
      <feGaussianBlur stdDeviation="2.4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
{extra_defs}  </defs>"""


def top_neon_bar(prefix: str, bar_id: str, x: float = 4, y: float = 6, delay: str = "0s") -> str:
    """Thin 72x1px Electric Blue-Violet neon bar with pure white glowing left-to-right sweep."""
    clip_id = f"{prefix}-bar-clip-{bar_id}"
    return f"""  <clipPath id="{clip_id}">
    <rect x="{x - 2:.1f}" y="{max(0.0, y - 6):.1f}" width="{BAR_WIDTH + 4}" height="{BAR_HEIGHT + 12:.1f}"/>
  </clipPath>
  <rect x="{x:.1f}" y="{y:.1f}" width="{BAR_WIDTH}" height="{BAR_HEIGHT}" rx="0.5" fill="url(#{prefix}-neon-line)"/>
  <g clip-path="url(#{clip_id})">
    <rect x="{x - 26:.1f}" y="{y - 0.25:.2f}" width="24" height="{BAR_HEIGHT + 0.5:.2f}" rx="0.75" fill="url(#{prefix}-shimmer)" filter="url(#{prefix}-shimmer-glow)">
      <animate attributeName="x" from="{x - 26:.1f}" to="{x + BAR_WIDTH + 4:.1f}" dur="2.6s" begin="{delay}" repeatCount="indefinite"/>
    </rect>
  </g>"""


def bottom_subtle_divider(w: int, h: int) -> str:
    return f'  <!-- Subtle Bottom Section Divider -->\n  <line x1="0" y1="{h - 1}" x2="{w}" y2="{h - 1}" stroke="#FFFFFF" stroke-opacity="0.10" stroke-width="1"/>'


def glass_card_defs(prefix: str, pad: int, cw: int, ch: int, rx: int, shimmer_dur: str = "4.2s", shimmer_delay: str = "0s") -> str:
    band = max(100, int(cw * 0.28))
    start_x1 = -band
    end_x1 = cw + pad * 2 + 40
    return f"""  <defs>
    <clipPath id="{prefix}-clip">
      <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="{rx}" ry="{rx}"/>
    </clipPath>

    <linearGradient id="{prefix}-glass-fill" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.085"/>
      <stop offset="48%" stop-color="#FFFFFF" stop-opacity="0.025"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.05"/>
    </linearGradient>

    <radialGradient id="{prefix}-mono-sheen" cx="18%" cy="0%" r="70%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.09"/>
      <stop offset="60%" stop-color="#FFFFFF" stop-opacity="0.015"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.0"/>
    </radialGradient>

    <linearGradient id="{prefix}-top-spec" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.0"/>
      <stop offset="25%" stop-color="#FFFFFF" stop-opacity="0.32"/>
      <stop offset="75%" stop-color="#FFFFFF" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.0"/>
    </linearGradient>

    <linearGradient id="{prefix}-border-shimmer" gradientUnits="userSpaceOnUse" x1="{start_x1}" y1="0" x2="{start_x1 + band}" y2="{ch}">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.0"/>
      <stop offset="42%" stop-color="#FFFFFF" stop-opacity="0.65"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="1.0"/>
      <stop offset="58%" stop-color="#FFFFFF" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.0"/>
      <animate attributeName="x1" from="{start_x1}" to="{end_x1}" dur="{shimmer_dur}" begin="{shimmer_delay}" repeatCount="indefinite"/>
      <animate attributeName="x2" from="{start_x1 + band}" to="{end_x1 + band}" dur="{shimmer_dur}" begin="{shimmer_delay}" repeatCount="indefinite"/>
    </linearGradient>

    <filter id="{prefix}-white-glow" x="-6%" y="-18%" width="112%" height="136%">
      <feGaussianBlur stdDeviation="2.6" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>"""


def build_hero_banner() -> str:
    """Left-column glassmorphic hero card using monochrome grayscale + electric blue-violet highlights."""
    w, h, pad, rx = 636, 178, 6, 16
    cw, ch = w - pad * 2, h - pad * 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Muhammad Omar Haqqi - Cybersecurity and Network Engineering">
{glass_card_defs("hero", pad, cw, ch, rx, shimmer_dur="4.2s", shimmer_delay="0s")}

  <g clip-path="url(#hero-clip)">
    <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" fill="url(#hero-glass-fill)"/>
    <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" fill="url(#hero-mono-sheen)"/>
    <line x1="{pad + rx + 6}" y1="{pad + 1}" x2="{w - pad - rx - 6}" y2="{pad + 1}" stroke="url(#hero-top-spec)" stroke-width="1"/>

    <text x="30" y="38" font-family="{FONT_MONO}" font-size="11.2">
      <tspan fill="{NEON_BLUE}" font-weight="600">@omarhaqqi24</tspan>
      <tspan fill="{GRAY_DIM}">  /  </tspan>
      <tspan fill="{NEON_PALE}" font-weight="600">@Lab-ICN</tspan>
    </text>
    <text x="{w - 30}" y="38" text-anchor="end" fill="{GRAY_MUTED}" font-family="{FONT_MONO}" font-size="11">Malang, East Java, ID</text>

    <text x="30" y="84" fill="{WHITE}" font-family="{FONT_SANS}" font-size="33" font-weight="800" letter-spacing="-0.6">Muhammad <tspan fill="{NEON_LIGHT}">Omar</tspan> Haqqi</text>

    <text x="30" y="111" font-family="{FONT_SANS}" font-size="14" font-weight="400" fill="{GRAY_BODY}">
      Computer Science Learner focused on <tspan fill="{NEON_BLUE}" font-weight="600">Cybersecurity</tspan>,
    </text>
    <text x="30" y="131" font-family="{FONT_SANS}" font-size="14" font-weight="400" fill="{GRAY_BODY}">
      eBPF Kernel Security &amp; <tspan fill="{NEON_BLUE}" font-weight="600">Network Engineering</tspan>
    </text>

    <text x="30" y="156" fill="{GRAY_MUTED}" font-family="{FONT_MONO}" font-size="10.6">
      eBPF WAF Pre-filtering  ·  Linux Access Control  ·  CVE Research  ·  5G Core
    </text>
  </g>

  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="{rx}" ry="{rx}" fill="none" stroke="#FFFFFF" stroke-opacity="0.22" stroke-width="1.8" filter="url(#hero-white-glow)"/>
  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="{rx}" ry="{rx}" fill="none" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="1"/>
  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="{rx}" ry="{rx}" fill="none" stroke="url(#hero-border-shimmer)" stroke-width="2" filter="url(#hero-white-glow)"/>
</svg>
"""


# Consistent electric blue-violet icons across all 3 contact cards
SOCIAL_ICONS = {
    "linkedin": f"""
      <g transform="translate(13, 18) scale(0.75)" fill="{NEON_BLUE}">
        <path d="M19 3a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h14m-.5 15.5v-5.3a3.26 3.26 0 0 0-3.26-3.26c-.85 0-1.84.52-2.28 1.3v-1.11h-2.79v8.37h2.79v-4.93c0-.77.62-1.4 1.39-1.4a1.4 1.4 0 0 1 1.4 1.4v4.93h2.75M6.88 8.56a1.68 1.68 0 0 0 1.68-1.68c0-.93-.75-1.69-1.68-1.69a1.69 1.69 0 0 0-1.69 1.69c0 .93.76 1.68 1.69 1.68m1.39 9.94v-8.37H5.5v8.37h2.77z"/>
      </g>""",
    "email": f"""
      <g transform="translate(13, 18) scale(0.75)" fill="none" stroke="{NEON_BLUE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="2" y="4" width="20" height="16" rx="2"/>
        <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>
      </g>""",
    "instagram": f"""
      <g transform="translate(13, 18) scale(0.75)" fill="none" stroke="{NEON_BLUE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="2" y="2" width="20" height="20" rx="5" ry="5"/>
        <path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/>
        <line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/>
      </g>""",
}


def build_contact_card(key: str, label: str, handle: str, w: int, shimmer_delay: str = "0s") -> str:
    """Consistent glassmorphic contact card with uniform electric blue-violet label & white handle."""
    h, pad, rx = 54, 4, 10
    cw, ch = w - pad * 2, h - pad * 2
    prefix = f"contact-{key}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}: {escape(handle)}">
{glass_card_defs(prefix, pad, cw, ch, rx, shimmer_dur="3.6s", shimmer_delay=shimmer_delay)}

  <g clip-path="url(#{prefix}-clip)">
    <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" fill="url(#{prefix}-glass-fill)"/>
    <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" fill="url(#{prefix}-mono-sheen)"/>
    <line x1="{pad + rx + 4}" y1="{pad + 1}" x2="{w - pad - rx - 4}" y2="{pad + 1}" stroke="url(#{prefix}-top-spec)" stroke-width="1"/>
    {SOCIAL_ICONS[key]}
    <text x="37" y="23" fill="{NEON_LIGHT}" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" letter-spacing="0.7">{escape(label.upper())}</text>
    <text x="37" y="37.5" fill="{GRAY_LIGHT}" font-family="{FONT_MONO}" font-size="9.2" font-weight="500">{escape(handle)}</text>
    <text x="{w - 13}" y="30" text-anchor="end" fill="{GRAY_DIM}" font-family="{FONT_MONO}" font-size="9.5">↗</text>
  </g>

  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="{rx}" ry="{rx}" fill="none" stroke="#FFFFFF" stroke-opacity="0.20" stroke-width="1.6" filter="url(#{prefix}-white-glow)"/>
  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="{rx}" ry="{rx}" fill="none" stroke="#FFFFFF" stroke-opacity="0.42" stroke-width="1"/>
  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="{rx}" ry="{rx}" fill="none" stroke="url(#{prefix}-border-shimmer)" stroke-width="1.8" filter="url(#{prefix}-white-glow)"/>
</svg>
"""


# Clean 10-color cel-shaded vector/cartoon pixel-block palette & symmetrical 37x35 grid
# inspired by refs/ultraman-ref.png (Ultraman Tiga head, crest to chin — authentic colors kept)
ULTRAMAN_PALETTE = {
    "H": "#F8FAFC",
    "S": "#D6DCE8",
    "D": "#8E9AB2",
    "K": "#2F3747",
    "C": "#00F5FF",
    "c": "#00B8D9",
    "G": "#FFD60A",
    "g": "#E09F00",
    "E": "#FFF580",
    "e": "#E6CB3E",
}

ULTRAMAN_HALF_ROWS = [
    "...................",
    "..................H",
    ".................SH",
    "................SSH",
    "...............DSSH",
    "...............DSSH",
    "..............DDSSH",
    "............DSDDSSH",
    "...........SSSDDSSH",
    ".........SSSSSDDSSH",
    "........GSSSSSDDSSH",
    "......GGgSSSSSDDSSH",
    ".....DGGgSSSSSSDSSH",
    ".....DGGgSSSSSSDSHH",
    ".....DGGgSSSSSSSDDC",
    "....SDGGgSSSSSSSDcC",
    "....SDGGgSSSSSSDcCC",
    "SSSSDSSGgSSSSSSSDcC",
    "HHSSDSSSGSSSSSSSSDC",
    ".DDSSSSSSSSSSSSSSSH",
    ".GGSSSDDEEEEEDSSSSH",
    ".GGgSSDEEEEEEEDSSSH",
    ".DGGgSDEEEEEeeDSSSH",
    "..GGgSSDDeeeeDDSSSH",
    "..DGGgSSSDDDSSSSSSH",
    "...GGgSSSSSSSSSSSSH",
    "....GGgSSSSSSSSSSSH",
    ".....GGSSSSSSSSSSSH",
    "......GSSSSSSSSSSDS",
    ".......SSSSSDKKKKKK",
    "........SSSSSDSSSSS",
    ".........SSSSDDSSSH",
    "..........SSSDDDSSH",
    "............SSDDSSH",
    "..............DDDDD",
]

ULTRAMAN_GRID = [row + row[:-1][::-1] for row in ULTRAMAN_HALF_ROWS]


def build_ultraman_ascii() -> str:
    w, h = 196, 240
    block_char = "\u2588"
    crystal_keys = {"C", "c"}

    def render_runs(row_chars: list[tuple[str, str]]) -> str:
        out = []
        cur_col = None
        buf = []
        for ch, col in row_chars:
            if col != cur_col:
                if buf:
                    txt = "".join(buf)
                    if cur_col:
                        out.append(f'<tspan fill="{cur_col}">{txt}</tspan>')
                    else:
                        out.append(txt)
                cur_col = col
                buf = [ch]
            else:
                buf.append(ch)
        if buf:
            txt = "".join(buf)
            if cur_col:
                out.append(f'<tspan fill="{cur_col}">{txt}</tspan>')
            else:
                out.append(txt)
        return "".join(out)

    base_lines = []
    crystal_lines = []
    y_start = 8.0
    line_step = 6.65
    cx = w / 2.0

    for r_idx, row in enumerate(ULTRAMAN_GRID):
        y = y_start + r_idx * line_step
        base_chars = []
        crys_chars = []
        has_crystal = False

        for key in row:
            if key == ".":
                base_chars.append((" ", ""))
                crys_chars.append((" ", ""))
            else:
                col = ULTRAMAN_PALETTE[key]
                base_chars.append((block_char, col))
                if key in crystal_keys:
                    has_crystal = True
                    crys_chars.append((block_char, col))
                else:
                    crys_chars.append((" ", ""))

        base_lines.append(
            f'    <text x="{cx:.1f}" y="{y:.2f}" text-anchor="middle" xml:space="preserve">{render_runs(base_chars)}</text>'
        )
        if has_crystal:
            crystal_lines.append(
                f'    <text x="{cx:.1f}" y="{y:.2f}" text-anchor="middle" xml:space="preserve">{render_runs(crys_chars)}</text>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Ultraman Head Pixel Block ASCII Art">
  <defs>
    <filter id="ultraman-crystal-glow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="2.0" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', monospace" font-size="7.1">
{chr(10).join(base_lines)}
  </g>

  <g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', monospace" font-size="7.1" filter="url(#ultraman-crystal-glow)">
    <animate attributeName="opacity" values="0.72;1;0.72" dur="3.0s" repeatCount="indefinite"/>
{chr(10).join(crystal_lines)}
  </g>
</svg>
"""


def build_about_card() -> str:
    """Consistent electric blue-violet headers + white/grayscale body text + selective neon highlights."""
    w, h = 850, 185
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="About Muhammad Omar Haqqi">
{section_defs("about")}

  <!-- Left Section: FOCUS & RESEARCH -->
{top_neon_bar("about", "left", x=4, y=6, delay="0s")}
  <text x="4" y="34" fill="{NEON_LIGHT}" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.1">// FOCUS &amp; RESEARCH</text>

  <g font-family="{FONT_SANS}" font-size="13.5" fill="{GRAY_MUTED}">
    <text x="4" y="66">
      <tspan fill="{NEON_BLUE}" font-weight="600">▸</tspan> <tspan fill="{WHITE}" font-weight="600">eBPF &amp; Kernel Security</tspan> — HTTPS WAF pre-filters &amp; HTTP parsers
    </text>
    <text x="4" y="96">
      <tspan fill="{NEON_BLUE}" font-weight="600">▸</tspan> <tspan fill="{WHITE}" font-weight="600">Offensive &amp; Defensive Sec</tspan> — CVE PoC research, AppArmor &amp; CTF labs
    </text>
    <text x="4" y="126">
      <tspan fill="{NEON_BLUE}" font-weight="600">▸</tspan> <tspan fill="{WHITE}" font-weight="600">Network Engineering</tspan> — Open5GS 5G Core testbeds at <tspan fill="{NEON_BLUE}" font-weight="600">@Lab-ICN</tspan>
    </text>
    <text x="4" y="156">
      <tspan fill="{NEON_BLUE}" font-weight="600">▸</tspan> <tspan fill="{WHITE}" font-weight="600">Systems &amp; Backend</tspan> — Go, C, Python, TypeScript &amp; Docker
    </text>
  </g>

  <line x1="518" y1="22" x2="518" y2="{h - 20}" stroke="#FFFFFF" stroke-opacity="0.08" stroke-width="1"/>

  <!-- Right Section: $ cat profile.json -->
{top_neon_bar("about", "right", x=542, y=6, delay="0.9s")}
  <text x="542" y="34" fill="{NEON_LIGHT}" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.1">$ cat profile.json</text>

  <g font-family="{FONT_MONO}" font-size="12.2">
    <text x="542" y="64" fill="{GRAY_DIM}">{{</text>
    <text x="558" y="86"><tspan fill="{NEON_PALE}">"role"</tspan><tspan fill="{GRAY_DIM}">: </tspan><tspan fill="{GRAY_LIGHT}">"CS Learner &amp; SecEng"</tspan><tspan fill="{GRAY_DIM}">,</tspan></text>
    <text x="558" y="108"><tspan fill="{NEON_PALE}">"lab"</tspan><tspan fill="{GRAY_DIM}">: </tspan><tspan fill="{GRAY_LIGHT}">"@Lab-ICN"</tspan><tspan fill="{GRAY_DIM}">,</tspan></text>
    <text x="558" y="130"><tspan fill="{NEON_PALE}">"base"</tspan><tspan fill="{GRAY_DIM}">: </tspan><tspan fill="{GRAY_LIGHT}">"Malang, East Java"</tspan><tspan fill="{GRAY_DIM}">,</tspan></text>
    <text x="558" y="152"><tspan fill="{NEON_PALE}">"core"</tspan><tspan fill="{GRAY_DIM}">: </tspan><tspan fill="{GRAY_LIGHT}">["C", "Go", "Python"]</tspan></text>
    <text x="542" y="172" fill="{GRAY_DIM}">}}</text>
  </g>

{bottom_subtle_divider(w, h)}
</svg>
"""


def build_tech_stack() -> str:
    """
    3-division connected architecture diagram using consistent electric blue-violet neon accents
    across all repeated structural nodes/spines/orbs and crisp white/grayscale labels.
    """
    w, h = 850, 260
    extra_defs = """
    <filter id="stack-orb-glow" x="-120%" y="-120%" width="340%" height="340%">
      <feGaussianBlur stdDeviation="2.4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
"""
    divisions = [
        {
            "x": 4,
            "code": "01",
            "title": "SECURITY & KERNEL",
            "base_delay": 0.0,
            "branches": [
                ("Core Systems", ["C", "Go", "eBPF"], True),
                ("Hardening", ["AppArmor", "Linux"], False),
                ("Audit Tools", ["Burp Suite", "Wireshark"], False),
            ],
        },
        {
            "x": 300,
            "code": "02",
            "title": "BACKEND & WEB",
            "base_delay": 0.8,
            "branches": [
                ("Languages", ["Python", "TypeScript"], True),
                ("Server Side", ["PHP", "Laravel"], False),
                ("APIs", ["Flask", "REST API"], False),
            ],
        },
        {
            "x": 596,
            "code": "03",
            "title": "INFRA & NETWORK",
            "base_delay": 1.6,
            "branches": [
                ("5G & Cloud", ["Open5GS", "K3s"], True),
                ("Containers", ["Docker", "Nginx"], False),
                ("Operations", ["Shell", "Git"], False),
            ],
        },
    ]

    col_w = 250
    diag_svg = []

    for idx_c, (cx1, cx2) in enumerate([(254, 300), (550, 596)]):
        delay_c = f"{idx_c * 1.1:.1f}s"
        diag_svg.append(f"""  <line x1="{cx1}" y1="74" x2="{cx2 - 6}" y2="74" stroke="#FFFFFF" stroke-opacity="0.22" stroke-width="1.2" stroke-dasharray="3 3"/>
  <polygon points="{cx2 - 6},70.5 {cx2},74 {cx2 - 6},77.5" fill="#FFFFFF" fill-opacity="0.45"/>
  <circle r="2.2" fill="{NEON_ICE}" filter="url(#stack-orb-glow)">
    <animateMotion dur="2.2s" begin="{delay_c}" repeatCount="indefinite" path="M {cx1},74 L {cx2 - 4},74"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.15;0.85;1" dur="2.2s" begin="{delay_c}" repeatCount="indefinite"/>
  </circle>""")

    for div in divisions:
        dx = div["x"]
        # Consistent electric blue-violet styling for all 3 repeated division headers & spines
        diag_svg.append(f"""  <!-- Division {div['code']}: {div['title']} -->
  <g transform="translate({dx}, 56)">
    <rect x="0" y="0" width="{col_w}" height="36" rx="6" fill="#FFFFFF" fill-opacity="0.03" stroke="{NEON_CORE}" stroke-opacity="0.65" stroke-width="1"/>
    <circle cx="16" cy="18" r="3" fill="{NEON_BLUE}"/>
    <text x="28" y="22" fill="{WHITE}" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" letter-spacing="0.8"><tspan fill="{NEON_LIGHT}">{div['code']} //</tspan> {escape(div['title'])}</text>
  </g>""")

        spine_x = dx + 18
        diag_svg.append(
            f'  <line x1="{spine_x}" y1="92" x2="{spine_x}" y2="220" stroke="{NEON_LIGHT}" stroke-opacity="0.35" stroke-width="1.2"/>'
        )

        by = 122
        for b_idx, (group_label, items, is_primary) in enumerate(div["branches"]):
            tip_x = spine_x + 18
            diag_svg.append(f"""  <line x1="{spine_x}" y1="{by}" x2="{tip_x}" y2="{by}" stroke="{NEON_LIGHT}" stroke-opacity="0.4" stroke-width="1.2"/>
  <circle cx="{tip_x}" cy="{by}" r="2.2" fill="{NEON_BLUE}"/>""")

            dur = 2.0 + b_idx * 0.55
            begin = div["base_delay"] + b_idx * 0.75
            path_d = f"M {spine_x},92 L {spine_x},{by} L {tip_x},{by}"
            diag_svg.append(f"""  <circle r="2.6" fill="{NEON_BLUE}" filter="url(#stack-orb-glow)">
    <animateMotion dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path_d}"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.12;0.86;1" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>
  </circle>""")

            items_text = "  ·  ".join(items)
            diag_svg.append(f"""  <text x="{spine_x + 28}" y="{by - 4}" fill="{GRAY_DIM}" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="0.7">{escape(group_label.upper())}</text>
  <text x="{spine_x + 28}" y="{by + 12}" fill="{GRAY_LIGHT}" font-family="{FONT_MONO}" font-size="12.5" font-weight="600">{escape(items_text)}</text>""")
            by += 49

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tech Stack and Security Arsenal Diagram">
{section_defs("stack", extra_defs)}
{top_neon_bar("stack", "main", x=4, y=6, delay="0.4s")}

  <text x="4" y="34" fill="{NEON_LIGHT}" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.1">// TECH STACK &amp; SECURITY ARSENAL</text>
  <text x="{w - 4}" y="34" text-anchor="end" fill="{GRAY_DIM}" font-family="{FONT_MONO}" font-size="10.5">SYSTEMS ARCHITECTURE MAP</text>

{chr(10).join(diag_svg)}

{bottom_subtle_divider(w, h)}
</svg>
"""


def build_project_card(
    idx: int,
    name: str,
    badge: str,
    desc_line1: str,
    desc_line2: str,
    tags: list[str],
) -> str:
    """Consistent color hierarchy across all 6 featured project items."""
    w, h = 415, 130
    prefix = f"proj{idx}"
    tag_parts = []
    x_c = 4.0
    for t_idx, t_label in enumerate(tags):
        if t_idx > 0:
            tag_parts.append(
                f'  <text x="{x_c:.1f}" y="108" fill="{GRAY_DIM}" font-family="{FONT_MONO}" font-size="11.5">·</text>'
            )
            x_c += 14.0
        tag_parts.append(
            f'  <text x="{x_c:.1f}" y="108" fill="{GRAY_MUTED}" font-family="{FONT_MONO}" font-size="11.5" font-weight="500">#{escape(t_label)}</text>'
        )
        x_c += (len(t_label) + 1) * 7.3 + 8.0

    delay = f"{(idx - 1) * 0.35:.2f}s"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Project {escape(name)}">
{section_defs(prefix)}
{top_neon_bar(prefix, "main", x=4, y=6, delay=delay)}

  <text x="4" y="34" fill="{WHITE}" font-family="{FONT_MONO}" font-size="15.5" font-weight="700">{escape(name)}</text>
  <text x="{w - 4}" y="33" text-anchor="end" fill="{NEON_PALE}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="0.8">{escape(badge)}</text>

  <text x="4" y="60" fill="{GRAY_LIGHT}" font-family="{FONT_SANS}" font-size="13">{escape(desc_line1)}</text>
  <text x="4" y="80" fill="{GRAY_MUTED}" font-family="{FONT_SANS}" font-size="13">{escape(desc_line2)}</text>

{chr(10).join(tag_parts)}
  <text x="{w - 4}" y="108" text-anchor="end" fill="{GRAY_MUTED}" font-family="{FONT_MONO}" font-size="11">VIEW ↗</text>

{bottom_subtle_divider(w, h)}
</svg>
"""


def build_counter_timeline(target: int) -> tuple[float, list[tuple[float, int]]]:
    """
    Build a smooth pure-SMIL counter timeline:
      - Phase 1: Count up 0 -> target in 1.6s
      - Phase 2: Hold at target for 10.0s (t = 1.6s .. 11.6s)
      - Phase 3: Count down target -> 0 in 1.2s (t = 11.6s .. 12.8s)
      - Phase 4: Hold at 0 for 1.0s (t = 12.8s .. 13.8s)
    Total loop duration = 13.8s.
    Returns (total_dur, [(start_time, value), ...]) with strictly increasing start_time.
    """
    up_dur = 1.6
    hold_top = 10.0
    down_dur = 1.2
    hold_zero = 1.0
    total_dur = up_dur + hold_top + down_dur + hold_zero  # 13.8s

    if target <= 0:
        return total_dur, [(0.0, 0)]

    # Choose up to 16 crisp ascending steps (exact 1-by-1 when target <= 16)
    max_steps = 16
    if target <= max_steps:
        up_vals = list(range(0, target + 1))
    else:
        up_vals = [0]
        for i in range(1, max_steps):
            # Slight ease-out curve for crisp digital counter feel
            frac = i / max_steps
            eased = 1.0 - (1.0 - frac) ** 1.45
            v = int(round(target * eased))
            if v > up_vals[-1] and v < target:
                up_vals.append(v)
        up_vals.append(target)

    events: list[tuple[float, int]] = []
    # Phase 1: Count up (0 -> target, ending at up_dur when target becomes active)
    up_intervals = len(up_vals) - 1
    dt_up = up_dur / up_intervals
    for i, val in enumerate(up_vals[:-1]):
        events.append((round(i * dt_up, 4), val))

    # Phase 2: Hold at target for 10.0s (from up_dur to up_dur + hold_top)
    events.append((round(up_dur, 4), target))

    # Phase 3: Count down (target -> 0 over 1.2s)
    down_vals = list(reversed(up_vals))[1:]  # exclude target (already shown during hold)
    dt_down = down_dur / len(down_vals)
    t_down_start = up_dur + hold_top
    for i, val in enumerate(down_vals[:-1]):
        events.append((round(t_down_start + i * dt_down, 4), val))

    # Phase 4: Hold at 0 for 2.0s (from up_dur + hold_top + down_dur to total_dur)
    events.append((round(up_dur + hold_top + down_dur, 4), 0))
    return total_dur, events


def render_animated_counter(target: int, fill: str) -> str:
    """Render overlapping <text> elements driven by discrete SMIL opacity animations."""
    total_dur, events = build_counter_timeline(target)
    unique_vals = sorted(set(v for _, v in events))

    lines = []
    for val in unique_vals:
        key_times = []
        opacities = []
        prev_op = None
        for t, ev_val in events:
            op = "1" if ev_val == val else "0"
            if op != prev_op:
                kt = t / total_dur
                key_times.append(f"{kt:.5f}".rstrip("0").rstrip(".") or "0")
                opacities.append(op)
                prev_op = op

        # Ensure keyTimes always starts at "0"
        if not key_times or key_times[0] != "0":
            key_times.insert(0, "0")
            opacities.insert(0, "0")

        kt_str = ";".join(key_times)
        op_str = ";".join(opacities)
        init_op = opacities[0]
        lines.append(
            f'    <text x="0" y="30" fill="{fill}" font-family="{FONT_SANS}" font-size="26" font-weight="800" opacity="{init_op}">{val}'
            f'<animate attributeName="opacity" calcMode="discrete" values="{op_str}" keyTimes="{kt_str}" dur="{total_dur:.1f}s" repeatCount="indefinite"/></text>'
        )
    return "\n".join(lines)


def build_stats_card(stats: dict) -> str:
    w, h = 850, 200
    metrics = [
        ("CONTRIBUTIONS", int(stats["contributions"]), "Last 12 months"),
        ("ACTIVE DAYS", int(stats["active_days"]), "Commit days"),
        ("PUBLIC REPOS", int(stats["public_repos"]), "Open-source"),
        ("FOLLOWERS", int(stats["followers"]), "GitHub network"),
    ]

    metrics_svg = []
    positions = [(4, 62), (206, 62), (4, 134), (206, 134)]
    for (label, val, sub), (tx, ty) in zip(metrics, positions):
        counter_svg = render_animated_counter(val, WHITE)
        metrics_svg.append(f"""  <g transform="translate({tx}, {ty})">
    <text x="0" y="0" fill="{NEON_PALE}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="0.8">{escape(label)}</text>
{counter_svg}
    <text x="0" y="47" fill="{GRAY_MUTED}" font-family="{FONT_SANS}" font-size="11">{escape(sub)}</text>
  </g>""")

    langs = stats.get("languages") or FALLBACK_STATS["languages"]
    # Ranked intensity ramp of electric blue-violet (reflects language ranking #1 -> #5)
    bar_ramp = [NEON_BLUE, NEON_LIGHT, NEON_CORE, NEON_PALE, "#64748B"]
    bars_svg = []
    bar_x = 432
    bar_max_w = 414
    y_pos = 62
    for idx, (lang, pct) in enumerate(langs[:5]):
        bar_color = bar_ramp[min(idx, len(bar_ramp) - 1)]
        name_color = WHITE if idx == 0 else GRAY_LIGHT
        fill_w = max(8.0, (min(pct, 100.0) / 100.0) * bar_max_w)
        bars_svg.append(f"""  <g>
    <text x="{bar_x}" y="{y_pos}" fill="{name_color}" font-family="{FONT_MONO}" font-size="12" font-weight="600">{escape(lang)}</text>
    <text x="{bar_x + bar_max_w}" y="{y_pos}" text-anchor="end" fill="{GRAY_MUTED}" font-family="{FONT_MONO}" font-size="11.5">{pct:.1f}%</text>
    <rect x="{bar_x}" y="{y_pos + 7}" width="{bar_max_w}" height="4.5" rx="2.25" fill="#FFFFFF" fill-opacity="0.10"/>
    <rect x="{bar_x}" y="{y_pos + 7}" width="{fill_w:.1f}" height="4.5" rx="2.25" fill="{bar_color}"/>
  </g>""")
        y_pos += 27

    updated_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Analytics for omarhaqqi24">
{section_defs("stats")}

  <!-- Left Section: LIVE GITHUB ANALYTICS -->
{top_neon_bar("stats", "left", x=4, y=6, delay="0.2s")}
  <text x="4" y="34" fill="{NEON_LIGHT}" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.1">// LIVE GITHUB ANALYTICS</text>

  <line x1="406" y1="22" x2="406" y2="{h - 20}" stroke="#FFFFFF" stroke-opacity="0.08" stroke-width="1"/>

  <!-- Right Section: TOP CODING LANGUAGES -->
{top_neon_bar("stats", "right", x=432, y=6, delay="1.1s")}
  <text x="432" y="34" fill="{NEON_LIGHT}" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.1">// TOP CODING LANGUAGES</text>
  <text x="{w - 4}" y="34" text-anchor="end" fill="{GRAY_DIM}" font-family="{FONT_MONO}" font-size="10.5">SYNC {escape(updated_str)}</text>

{chr(10).join(metrics_svg)}
{chr(10).join(bars_svg)}

{bottom_subtle_divider(w, h)}
</svg>
"""


def build_contributions_graph(stats: dict) -> str:
    """53-week GitHub contribution heatmap in monochrome electric blue-violet intensity ramp."""
    w, h = 850, 190
    cal = stats.get("calendar") or build_fallback_calendar()
    total_contribs = stats.get("contributions", 148)

    parsed = []
    for d_str, lv in cal:
        try:
            dt = date.fromisoformat(d_str)
            parsed.append((dt, int(lv)))
        except ValueError:
            continue

    if not parsed:
        parsed = [(date.fromisoformat(d), lv) for d, lv in build_fallback_calendar()]

    first_dt = parsed[0][0]
    first_sun = first_dt - timedelta(days=(first_dt.weekday() + 1) % 7)

    grid_x = 34
    grid_y = 66
    cell = 11.6
    gap = 3.6
    step = cell + gap

    # Electric blue-violet monochrome intensity levels (brighter = more commits)
    level_styles = {
        1: ("#4F46E5", 0.42),
        2: ("#6366F1", 0.70),
        3: ("#60A5FA", 0.88),
        4: ("#93C5FD", 1.00),
    }

    cells_svg = []
    month_labels_svg = []
    seen_months = set()
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    for dt, lv in parsed:
        col = (dt - first_sun).days // 7
        if col < 0 or col > 52:
            continue
        row = (dt.weekday() + 1) % 7
        cx = grid_x + col * step
        cy = grid_y + row * step

        m_key = (dt.year, dt.month)
        if m_key not in seen_months and dt.day <= 7:
            seen_months.add(m_key)
            month_labels_svg.append(
                f'  <text x="{cx:.1f}" y="{grid_y - 9}" fill="{GRAY_DIM}" font-family="{FONT_MONO}" font-size="9.5">{month_names[dt.month - 1]}</text>'
            )

        if lv == 0:
            cells_svg.append(
                f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2.4" fill="#FFFFFF" fill-opacity="0.05" stroke="#FFFFFF" stroke-opacity="0.05" stroke-width="0.6"/>'
            )
        else:
            col_hex, op = level_styles.get(lv, (NEON_CORE, 0.7))
            extra = ' filter="url(#contrib-peak-glow)"' if lv == 4 else ""
            cells_svg.append(
                f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2.4" fill="{col_hex}" fill-opacity="{op:.2f}"{extra}/>'
            )

    day_labels = [(1, "Mon"), (3, "Wed"), (5, "Fri")]
    day_labels_svg = [
        f'  <text x="4" y="{grid_y + r * step + 9.2:.1f}" fill="{GRAY_DIM}" font-family="{FONT_MONO}" font-size="9.5">{name}</text>'
        for r, name in day_labels
    ]

    legend_x = w - 150
    legend_y = 24
    legend_cells = [
        ("#FFFFFF", 0.06),
        ("#4F46E5", 0.42),
        ("#6366F1", 0.70),
        ("#60A5FA", 0.88),
        ("#93C5FD", 1.00),
    ]
    legend_svg = [
        f'  <text x="{legend_x - 8}" y="{legend_y + 9.5}" text-anchor="end" fill="{GRAY_DIM}" font-family="{FONT_MONO}" font-size="9.5">Less</text>'
    ]
    for i, (l_hex, l_op) in enumerate(legend_cells):
        lx = legend_x + i * 15
        legend_svg.append(
            f'  <rect x="{lx}" y="{legend_y}" width="11" height="11" rx="2.2" fill="{l_hex}" fill-opacity="{l_op:.2f}"/>'
        )
    legend_svg.append(
        f'  <text x="{legend_x + 5 * 15 + 4}" y="{legend_y + 9.5}" fill="{GRAY_DIM}" font-family="{FONT_MONO}" font-size="9.5">More</text>'
    )

    extra_defs = """
    <filter id="contrib-peak-glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="1.4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{total_contribs} contributions in the last year">
{section_defs("contrib", extra_defs)}

{top_neon_bar("contrib", "main", x=4, y=6, delay="0.6s")}
  <text x="4" y="34" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.0">
    <tspan fill="{NEON_BLUE}">{total_contribs}</tspan>
    <tspan fill="{GRAY_LIGHT}"> CONTRIBUTIONS IN THE LAST YEAR</tspan>
  </text>

{chr(10).join(legend_svg)}
{chr(10).join(month_labels_svg)}
{chr(10).join(day_labels_svg)}
{chr(10).join(cells_svg)}

{bottom_subtle_divider(w, h)}
</svg>
"""


def build_footer_bar() -> str:
    w, h = 850, 44
    bar_x = (w - BAR_WIDTH) / 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Profile Footer">
{section_defs("footer")}
{top_neon_bar("footer", "main", x=bar_x, y=6, delay="1.2s")}
  <text x="{w / 2:.0f}" y="31" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" fill="{GRAY_MUTED}">
    Muhammad Omar Haqqi  ·  <tspan fill="{NEON_BLUE}">@omarhaqqi24</tspan>  ·  <tspan fill="{NEON_PALE}">@Lab-ICN</tspan>
  </text>
</svg>
"""


PROJECTS = [
    (
        1,
        "ebpf-https-uprobe",
        "eBPF / WAF",
        "HTTPS WAF pre-filter using SSL_read uretprobe",
        "with token-based XSS & OJS vulnerability rules.",
        ["eBPF", "Go", "C"],
    ),
    (
        2,
        "ebpf-http-parser",
        "KERNEL",
        "High-speed HTTP request & header parser",
        "implemented directly in eBPF and Go userspace.",
        ["C", "Go", "Networking"],
    ),
    (
        3,
        "access-control-chall",
        "CTF / SEC",
        "Linux AppArmor access control CTF platform",
        "designed for security lab practical exams.",
        ["AppArmor", "Python", "Docker"],
    ),
    (
        4,
        "ojs-cve-payloads",
        "CVE RESEARCH",
        "Curated proof-of-concept payloads and scripts",
        "for Open Journal Systems (OJS) CVE analysis.",
        ["Python", "PHP", "Go"],
    ),
    (
        5,
        "sipantau",
        "FULL-STACK",
        "Food commodity monitoring platform for Sukabumi",
        "tracking prices, harvests, and supply balance.",
        ["TypeScript", "Laravel", "Docker"],
    ),
    (
        6,
        "Open5GS-Testbed",
        "5G CORE",
        "5G Core Network testbed with UERANSIM gNB/UE",
        "supporting Linux native, Compose, and K3s.",
        ["Open5GS", "Docker", "K3s"],
    ),
]


def write_svg(filename: str, content: str) -> None:
    path = os.path.join(ASSETS_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"[ok] wrote {path}")


def main() -> None:
    os.makedirs(ASSETS_DIR, exist_ok=True)
    stats = fetch_github_stats()
    print(
        f"[info] stats resolved: repos={stats['public_repos']} followers={stats['followers']} "
        f"contribs={stats['contributions']} active_days={stats['active_days']} "
        f"calendar_days={len(stats['calendar'])}"
    )

    write_svg("hero-banner.svg", build_hero_banner())
    write_svg("ultraman-head.svg", build_ultraman_ascii())
    write_svg("contact-linkedin.svg", build_contact_card("linkedin", "LinkedIn", "muhammadomarhaqqi", 202, "0.0s"))
    write_svg("contact-email.svg", build_contact_card("email", "Email", "muhammadomarhaqqi@gmail.com", 247, "0.9s"))
    write_svg("contact-instagram.svg", build_contact_card("instagram", "Instagram", "@m.omar.haqqi", 207, "1.8s"))
    write_svg("about-card.svg", build_about_card())
    write_svg("tech-stack.svg", build_tech_stack())

    for proj in PROJECTS:
        write_svg(f"project-{proj[0]}.svg", build_project_card(*proj))

    write_svg("stats-card.svg", build_stats_card(stats))
    write_svg("contributions-graph.svg", build_contributions_graph(stats))
    write_svg("footer-wave.svg", build_footer_bar())


if __name__ == "__main__":
    main()
