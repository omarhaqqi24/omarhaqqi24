#!/usr/bin/env python3
"""
Synthwave Magenta + Cyber Cyan Glassmorphic SVG Generator for @omarhaqqi24
Generates all self-hosted dark-mode glassmorphic SVG assets for the GitHub Profile README.
Zero third-party dependencies (Python 3 standard library only).
"""

import json
import os
import re
import urllib.request
from datetime import datetime, timezone
from xml.sax.saxutils import escape

USERNAME = "omarhaqqi24"
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(REPO_ROOT, "assets")

# Synthwave Magenta + Cyber Cyan Design Tokens
COLORS = {
    "bg_dark": "#070812",
    "bg_mid": "#0D1117",
    "magenta": "#FF007F",
    "magenta_soft": "#FF2E97",
    "cyan": "#00F5FF",
    "violet": "#9D4EDD",
    "text_primary": "#F8FAFC",
    "text_secondary": "#CBD5E1",
    "text_muted": "#94A3B8",
}

EXCLUDED_LANGUAGES = {"TeX", "Roff", "Batchfile", "Hack"}

LANG_COLORS = {
    "C": "#00F5FF",
    "Go": "#00D4FF",
    "TypeScript": "#FF007F",
    "PHP": "#B366FF",
    "Python": "#FF4DA6",
    "Blade": "#FF2E97",
    "Shell": "#38BDF8",
    "HTML": "#F472B6",
    "CSS": "#A855F7",
    "JavaScript": "#FBBF24",
    "Dockerfile": "#22D3EE",
}

# Verified fallback stats if API is unreachable or rate-limited
FALLBACK_STATS = {
    "public_repos": 13,
    "followers": 7,
    "contributions": 142,
    "active_days": 73,
    "languages": [
        ("C", 77.6),
        ("TypeScript", 9.0),
        ("PHP", 4.0),
        ("Go", 3.9),
        ("Blade", 2.4),
        ("Python", 2.0),
    ],
}


def github_get_json(url: str):
    headers = {
        "User-Agent": "omarhaqqi24-profile-generator",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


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
        print(f"[warn] GitHub API fetch fallback used: {exc}")

    # Fetch contributions & active days from GitHub contributions endpoint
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
        levels = re.findall(r'data-level="([1-4])"', html)
        if levels:
            stats["active_days"] = len(levels)
    except Exception as exc:
        print(f"[warn] Contributions fetch fallback used: {exc}")

    return stats


def common_defs(prefix: str) -> str:
    return f"""
  <defs>
    <linearGradient id="{prefix}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070812"/>
      <stop offset="50%" stop-color="#0B0E1D"/>
      <stop offset="100%" stop-color="#0D1117"/>
    </linearGradient>

    <linearGradient id="{prefix}-glass-fill" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.095"/>
      <stop offset="45%" stop-color="#1E2442" stop-opacity="0.52"/>
      <stop offset="100%" stop-color="#0C1020" stop-opacity="0.72"/>
    </linearGradient>

    <linearGradient id="{prefix}-glass-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FF007F" stop-opacity="0.65"/>
      <stop offset="50%" stop-color="#9D4EDD" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#00F5FF" stop-opacity="0.65"/>
    </linearGradient>

    <linearGradient id="{prefix}-neon-text" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FF2E97"/>
      <stop offset="55%" stop-color="#C77DFF"/>
      <stop offset="100%" stop-color="#00F5FF"/>
    </linearGradient>

    <linearGradient id="{prefix}-bar-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FF007F"/>
      <stop offset="55%" stop-color="#9D4EDD"/>
      <stop offset="100%" stop-color="#00F5FF"/>
    </linearGradient>

    <linearGradient id="{prefix}-top-sheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.0"/>
      <stop offset="25%" stop-color="#FFFFFF" stop-opacity="0.28"/>
      <stop offset="75%" stop-color="#00F5FF" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.0"/>
    </linearGradient>

    <radialGradient id="{prefix}-orb-magenta" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FF007F" stop-opacity="0.58"/>
      <stop offset="55%" stop-color="#9D4EDD" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#FF007F" stop-opacity="0.0"/>
    </radialGradient>

    <radialGradient id="{prefix}-orb-cyan" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#00F5FF" stop-opacity="0.52"/>
      <stop offset="55%" stop-color="#38BDF8" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#00F5FF" stop-opacity="0.0"/>
    </radialGradient>

    <radialGradient id="{prefix}-orb-violet" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#9D4EDD" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#9D4EDD" stop-opacity="0.0"/>
    </radialGradient>

    <pattern id="{prefix}-grid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="#FFFFFF" stroke-opacity="0.035" stroke-width="1"/>
    </pattern>

    <filter id="{prefix}-glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>
"""


FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def render_pill(x: float, y: float, text: str, accent: str = "#00F5FF") -> tuple[str, float]:
    width = max(56, len(text) * 7.4 + 24)
    svg = f"""
    <g transform="translate({x:.1f}, {y:.1f})">
      <rect width="{width:.1f}" height="26" rx="13" fill="#0F172A" fill-opacity="0.68" stroke="{accent}" stroke-opacity="0.55" stroke-width="1"/>
      <circle cx="12" cy="13" r="3" fill="{accent}"/>
      <text x="21" y="17" fill="#E2E8F0" font-family="{FONT_MONO}" font-size="11.5" font-weight="500">{escape(text)}</text>
    </g>"""
    return svg, width


def build_hero_banner() -> str:
    w, h = 850, 250
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Muhammad Omar Haqqi - Cybersecurity and Network Engineering">
{common_defs("hero")}
  <style>
    @keyframes pulse {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.45; transform: scale(0.85); }}
    }}
    @keyframes floatSlow {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      50% {{ transform: translate(14px, -10px); }}
    }}
    @keyframes floatReverse {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      50% {{ transform: translate(-14px, 10px); }}
    }}
    .dot-pulse {{ animation: pulse 2.2s ease-in-out infinite; transform-origin: 645px 68px; }}
    .orb-1 {{ animation: floatSlow 9s ease-in-out infinite; }}
    .orb-2 {{ animation: floatReverse 11s ease-in-out infinite; }}
  </style>

  <!-- Deep Dark Canvas -->
  <rect width="{w}" height="{h}" rx="18" fill="url(#hero-bg)"/>
  <rect width="{w}" height="{h}" rx="18" fill="url(#hero-grid)"/>

  <!-- Ambient Synthwave Neon Orbs -->
  <circle class="orb-1" cx="140" cy="60" r="150" fill="url(#hero-orb-magenta)"/>
  <circle class="orb-2" cx="720" cy="195" r="165" fill="url(#hero-orb-cyan)"/>
  <circle cx="440" cy="125" r="130" fill="url(#hero-orb-violet)"/>

  <!-- Outer subtle frame -->
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" stroke="url(#hero-glass-border)" stroke-opacity="0.45" stroke-width="1"/>

  <!-- Main Glassmorphic Card -->
  <rect x="28" y="26" width="{w-56}" height="{h-52}" rx="16" fill="url(#hero-glass-fill)" stroke="url(#hero-glass-border)" stroke-width="1.2"/>
  <line x1="60" y1="27" x2="{w-60}" y2="27" stroke="url(#hero-top-sheen)" stroke-width="1.2"/>

  <!-- Top Left Terminal Dots -->
  <circle cx="54" cy="52" r="5" fill="#FF007F" fill-opacity="0.85"/>
  <circle cx="72" cy="52" r="5" fill="#9D4EDD" fill-opacity="0.85"/>
  <circle cx="90" cy="52" r="5" fill="#00F5FF" fill-opacity="0.85"/>
  <text x="112" y="56" fill="#94A3B8" font-family="{FONT_MONO}" font-size="11.5">omarhaqqi24@Lab-ICN:~$</text>

  <!-- Live Status Glass Pill -->
  <rect x="630" y="54" width="166" height="28" rx="14" fill="#0B1120" fill-opacity="0.7" stroke="#00F5FF" stroke-opacity="0.55" stroke-width="1"/>
  <circle class="dot-pulse" cx="645" cy="68" r="4.5" fill="#00F5FF" filter="url(#hero-glow)"/>
  <text x="658" y="72" fill="#E2E8F0" font-family="{FONT_MONO}" font-size="11">OPEN TO COLLAB</text>

  <!-- Main Heading -->
  <text x="54" y="118" fill="url(#hero-neon-text)" font-family="{FONT_SANS}" font-size="38" font-weight="800" letter-spacing="-0.5">Muhammad Omar Haqqi</text>

  <!-- Subtitle -->
  <text x="54" y="150" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="16" font-weight="500">
    Cybersecurity Researcher  •  eBPF Kernel Security  •  Network Engineering
  </text>

  <!-- Neon Accent Divider -->
  <rect x="54" y="168" width="210" height="2.5" rx="1.25" fill="url(#hero-bar-grad)"/>

  <!-- Bottom Meta Row -->
  <text x="54" y="198" fill="#94A3B8" font-family="{FONT_MONO}" font-size="12.5">
    <tspan fill="#FF2E97">@omarhaqqi24</tspan>  |  <tspan fill="#00F5FF">@Lab-ICN</tspan>  |  Malang, East Java, ID
  </text>
</svg>
"""


def build_about_card() -> str:
    w, h = 850, 215
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="About Muhammad Omar Haqqi">
{common_defs("about")}
  <rect width="{w}" height="{h}" rx="18" fill="url(#about-bg)"/>
  <rect width="{w}" height="{h}" rx="18" fill="url(#about-grid)"/>

  <!-- Ambient Orbs -->
  <circle cx="90" cy="180" r="130" fill="url(#about-orb-magenta)"/>
  <circle cx="770" cy="40" r="140" fill="url(#about-orb-cyan)"/>

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" stroke="url(#about-glass-border)" stroke-opacity="0.4" stroke-width="1"/>

  <!-- Left Glass Panel: Focus & Research -->
  <rect x="22" y="20" width="470" height="{h-40}" rx="14" fill="url(#about-glass-fill)" stroke="url(#about-glass-border)" stroke-width="1.1"/>
  <line x1="42" y1="21" x2="472" y2="21" stroke="url(#about-top-sheen)" stroke-width="1"/>

  <text x="42" y="50" fill="#FF2E97" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.2">// FOCUS &amp; RESEARCH</text>

  <g font-family="{FONT_SANS}" font-size="13.5" fill="#E2E8F0">
    <circle cx="48" cy="78" r="3.5" fill="#00F5FF"/>
    <text x="62" y="82"><tspan font-weight="700" fill="#F8FAFC">eBPF &amp; Kernel Security</tspan> — HTTPS WAF pre-filters &amp; HTTP parsers</text>

    <circle cx="48" cy="108" r="3.5" fill="#FF007F"/>
    <text x="62" y="112"><tspan font-weight="700" fill="#F8FAFC">Offensive &amp; Defensive Sec</tspan> — CVE research, AppArmor &amp; CTF labs</text>

    <circle cx="48" cy="138" r="3.5" fill="#9D4EDD"/>
    <text x="62" y="142"><tspan font-weight="700" fill="#F8FAFC">Network Engineering</tspan> — 5G Core testbeds (Open5GS) at @Lab-ICN</text>

    <circle cx="48" cy="168" r="3.5" fill="#00F5FF"/>
    <text x="62" y="172"><tspan font-weight="700" fill="#F8FAFC">Systems &amp; Backend</tspan> — Go, C, Python, TypeScript &amp; Docker</text>
  </g>

  <!-- Right Glass Panel: Terminal Profile -->
  <rect x="510" y="20" width="318" height="{h-40}" rx="14" fill="url(#about-glass-fill)" stroke="url(#about-glass-border)" stroke-width="1.1"/>
  <line x1="530" y1="21" x2="808" y2="21" stroke="url(#about-top-sheen)" stroke-width="1"/>

  <text x="530" y="50" fill="#00F5FF" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.2">$ cat profile.json</text>

  <g font-family="{FONT_MONO}" font-size="12">
    <text x="530" y="78" fill="#94A3B8">{{</text>
    <text x="544" y="99"><tspan fill="#FF2E97">"role"</tspan><tspan fill="#94A3B8">: </tspan><tspan fill="#E2E8F0">"CS Learner &amp; SecEng"</tspan><tspan fill="#94A3B8">,</tspan></text>
    <text x="544" y="120"><tspan fill="#FF2E97">"lab"</tspan><tspan fill="#94A3B8">: </tspan><tspan fill="#00F5FF">"@Lab-ICN"</tspan><tspan fill="#94A3B8">,</tspan></text>
    <text x="544" y="141"><tspan fill="#FF2E97">"base"</tspan><tspan fill="#94A3B8">: </tspan><tspan fill="#E2E8F0">"Malang, Indonesia"</tspan><tspan fill="#94A3B8">,</tspan></text>
    <text x="544" y="162"><tspan fill="#FF2E97">"stack"</tspan><tspan fill="#94A3B8">: </tspan><tspan fill="#C77DFF">["C", "Go", "Python"]</tspan></text>
    <text x="530" y="182" fill="#94A3B8">}}</text>
  </g>
</svg>
"""


def build_tech_stack() -> str:
    w, h = 850, 225
    categories = [
        (
            "SYSTEMS & SECURITY",
            "#FF007F",
            ["C", "Go", "eBPF", "AppArmor", "Linux", "Burp Suite", "Wireshark"],
        ),
        (
            "BACKEND & WEB",
            "#9D4EDD",
            ["Python", "TypeScript", "PHP", "Laravel", "Flask", "REST API"],
        ),
        (
            "INFRA & NETWORKING",
            "#00F5FF",
            ["Docker", "K3s", "Open5GS", "Nginx", "Shell", "Git"],
        ),
    ]

    rows_svg = []
    y_cursor = 64
    for title, accent, items in categories:
        rows_svg.append(
            f'<text x="44" y="{y_cursor}" fill="{accent}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.1">{escape(title)}</text>'
        )
        x_cursor = 230.0
        for item in items:
            pill_svg, pill_w = render_pill(x_cursor, y_cursor - 17, item, accent)
            rows_svg.append(pill_svg)
            x_cursor += pill_w + 10
        y_cursor += 54

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tech Stack and Security Arsenal">
{common_defs("stack")}
  <rect width="{w}" height="{h}" rx="18" fill="url(#stack-bg)"/>
  <rect width="{w}" height="{h}" rx="18" fill="url(#stack-grid)"/>

  <circle cx="760" cy="180" r="150" fill="url(#stack-orb-magenta)"/>
  <circle cx="110" cy="40" r="140" fill="url(#stack-orb-cyan)"/>

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" stroke="url(#stack-glass-border)" stroke-opacity="0.4" stroke-width="1"/>

  <!-- Glass Container -->
  <rect x="22" y="20" width="{w-44}" height="{h-40}" rx="14" fill="url(#stack-glass-fill)" stroke="url(#stack-glass-border)" stroke-width="1.1"/>
  <line x1="48" y1="21" x2="{w-48}" y2="21" stroke="url(#stack-top-sheen)" stroke-width="1"/>

  <text x="44" y="42" fill="#94A3B8" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.5">TECH STACK &amp; SECURITY ARSENAL</text>
  <line x1="44" y1="49" x2="806" y2="49" stroke="#FFFFFF" stroke-opacity="0.08" stroke-width="1"/>

  {''.join(rows_svg)}
</svg>
"""


def build_project_card(
    idx: int,
    name: str,
    badge: str,
    desc_line1: str,
    desc_line2: str,
    tags: list[str],
    accent: str,
) -> str:
    w, h = 415, 170
    prefix = f"proj{idx}"
    orb_ref = f"url(#{prefix}-orb-magenta)" if accent == "#FF007F" else (
        f"url(#{prefix}-orb-cyan)" if accent == "#00F5FF" else f"url(#{prefix}-orb-violet)"
    )

    pills = []
    x_c = 24.0
    for t in tags:
        p_svg, p_w = render_pill(x_c, 124, t, accent)
        pills.append(p_svg)
        x_c += p_w + 8

    badge_w = max(72, len(badge) * 6.8 + 18)
    badge_x = w - 24 - badge_w

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Project {escape(name)}">
{common_defs(prefix)}
  <rect width="{w}" height="{h}" rx="16" fill="url(#{prefix}-bg)"/>
  <rect width="{w}" height="{h}" rx="16" fill="url(#{prefix}-grid)"/>

  <!-- Corner Ambient Glow -->
  <circle cx="{w - 50 if idx % 2 else 60}" cy="{35 if idx % 2 else h - 30}" r="110" fill="{orb_ref}"/>

  <!-- Glass Card -->
  <rect x="8" y="8" width="{w-16}" height="{h-16}" rx="13" fill="url(#{prefix}-glass-fill)" stroke="url(#{prefix}-glass-border)" stroke-width="1.15"/>
  <line x1="26" y1="9" x2="{w-26}" y2="9" stroke="url(#{prefix}-top-sheen)" stroke-width="1"/>

  <!-- Left Neon Accent Strip -->
  <rect x="8" y="24" width="3.5" height="44" rx="1.75" fill="{accent}"/>

  <!-- Repo Title -->
  <text x="24" y="42" fill="#F8FAFC" font-family="{FONT_MONO}" font-size="15.5" font-weight="700">{escape(name)}</text>

  <!-- Category Badge -->
  <rect x="{badge_x:.1f}" y="24" width="{badge_w:.1f}" height="22" rx="11" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.6" stroke-width="1"/>
  <text x="{badge_x + badge_w / 2:.1f}" y="38.5" text-anchor="middle" fill="{accent}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700">{escape(badge)}</text>

  <!-- Description -->
  <text x="24" y="75" fill="#CBD5E1" font-family="{FONT_SANS}" font-size="12.8">{escape(desc_line1)}</text>
  <text x="24" y="95" fill="#94A3B8" font-family="{FONT_SANS}" font-size="12.8">{escape(desc_line2)}</text>

  <!-- Tags -->
  {''.join(pills)}

  <!-- Subtle Action Indicator -->
  <text x="{w - 24}" y="142" text-anchor="end" fill="#94A3B8" font-family="{FONT_MONO}" font-size="10.5">REPO ↗</text>
</svg>
"""


def build_stats_card(stats: dict) -> str:
    w, h = 850, 235
    metrics = [
        ("CONTRIBUTIONS", str(stats["contributions"]), "Last 12 months", "#FF007F"),
        ("ACTIVE DAYS", str(stats["active_days"]), "Commit streak days", "#00F5FF"),
        ("PUBLIC REPOS", str(stats["public_repos"]), "Open-source projects", "#9D4EDD"),
        ("FOLLOWERS", str(stats["followers"]), "GitHub community", "#FF2E97"),
    ]

    tiles_svg = []
    positions = [(38, 62), (218, 62), (38, 140), (218, 140)]
    for (label, val, sub, color), (tx, ty) in zip(metrics, positions):
        tiles_svg.append(f"""
    <g transform="translate({tx}, {ty})">
      <rect width="166" height="68" rx="11" fill="#0B1120" fill-opacity="0.65" stroke="{color}" stroke-opacity="0.45" stroke-width="1"/>
      <text x="14" y="19" fill="{color}" font-family="{FONT_MONO}" font-size="9.8" font-weight="700" letter-spacing="0.8">{escape(label)}</text>
      <text x="14" y="45" fill="#F8FAFC" font-family="{FONT_SANS}" font-size="22" font-weight="800">{escape(val)}</text>
      <text x="14" y="60" fill="#94A3B8" font-family="{FONT_SANS}" font-size="10">{escape(sub)}</text>
    </g>""")

    langs = stats.get("languages") or FALLBACK_STATS["languages"]
    bars_svg = []
    bar_x = 432
    bar_max_w = 370
    y_pos = 72
    for lang, pct in langs[:5]:
        color = LANG_COLORS.get(lang, "#00F5FF")
        fill_w = max(8.0, (min(pct, 100.0) / 100.0) * bar_max_w)
        bars_svg.append(f"""
    <g>
      <text x="{bar_x}" y="{y_pos}" fill="#E2E8F0" font-family="{FONT_MONO}" font-size="12" font-weight="600">{escape(lang)}</text>
      <text x="{bar_x + bar_max_w}" y="{y_pos}" text-anchor="end" fill="#94A3B8" font-family="{FONT_MONO}" font-size="11.5">{pct:.1f}%</text>
      <rect x="{bar_x}" y="{y_pos + 7}" width="{bar_max_w}" height="8" rx="4" fill="#1E293B" fill-opacity="0.8"/>
      <rect x="{bar_x}" y="{y_pos + 7}" width="{fill_w:.1f}" height="8" rx="4" fill="{color}"/>
    </g>""")
        y_pos += 29

    updated_str = datetime.now(timezone.utc).strftime("%Y-%m-%d UTC")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Analytics for omarhaqqi24">
{common_defs("stats")}
  <rect width="{w}" height="{h}" rx="18" fill="url(#stats-bg)"/>
  <rect width="{w}" height="{h}" rx="18" fill="url(#stats-grid)"/>

  <circle cx="150" cy="40" r="145" fill="url(#stats-orb-magenta)"/>
  <circle cx="710" cy="195" r="155" fill="url(#stats-orb-cyan)"/>

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" stroke="url(#stats-glass-border)" stroke-opacity="0.4" stroke-width="1"/>

  <!-- Main Glass Panel -->
  <rect x="20" y="18" width="{w-40}" height="{h-36}" rx="14" fill="url(#stats-glass-fill)" stroke="url(#stats-glass-border)" stroke-width="1.1"/>
  <line x1="48" y1="19" x2="{w-48}" y2="19" stroke="url(#stats-top-sheen)" stroke-width="1"/>

  <!-- Left Header -->
  <text x="38" y="45" fill="#FF2E97" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.2">// LIVE GITHUB ANALYTICS</text>

  <!-- Vertical Divider -->
  <line x1="406" y1="36" x2="406" y2="{h-36}" stroke="#FFFFFF" stroke-opacity="0.1" stroke-width="1"/>

  <!-- Right Header -->
  <text x="432" y="45" fill="#00F5FF" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.2">// TOP CODING LANGUAGES</text>
  <text x="802" y="45" text-anchor="end" fill="#64748B" font-family="{FONT_MONO}" font-size="10">AUTO-SYNC {escape(updated_str)}</text>

  {''.join(tiles_svg)}
  {''.join(bars_svg)}
</svg>
"""


def build_footer_wave() -> str:
    w, h = 850, 76
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Synthwave Footer">
{common_defs("footer")}
  <rect width="{w}" height="{h}" rx="14" fill="url(#footer-bg)"/>
  <path d="M0 44 Q 140 16, 280 42 T 560 38 T 850 32 L 850 76 L 0 76 Z" fill="url(#footer-bar-grad)" fill-opacity="0.14"/>
  <path d="M0 44 Q 140 16, 280 42 T 560 38 T 850 32" fill="none" stroke="url(#footer-bar-grad)" stroke-width="2" filter="url(#footer-glow)"/>
  <path d="M0 54 Q 180 30, 360 52 T 700 48 T 850 44" fill="none" stroke="#00F5FF" stroke-opacity="0.35" stroke-width="1.2"/>
  <text x="{w/2:.0f}" y="66" text-anchor="middle" fill="#94A3B8" font-family="{FONT_MONO}" font-size="11">
    Built with Synthwave Glassmorphism  •  @omarhaqqi24  •  @Lab-ICN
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
        ["Go", "C", "eBPF"],
        "#FF007F",
    ),
    (
        2,
        "ebpf-http-parser",
        "KERNEL",
        "High-speed HTTP request & header parser",
        "implemented directly in eBPF and Go userspace.",
        ["C", "Go", "Networking"],
        "#00F5FF",
    ),
    (
        3,
        "access-control-chall",
        "CTF / SEC",
        "Linux AppArmor access control CTF platform",
        "designed for security lab practical exams.",
        ["Python", "Docker", "AppArmor"],
        "#9D4EDD",
    ),
    (
        4,
        "ojs-cve-payloads",
        "CVE RESEARCH",
        "Curated proof-of-concept payloads and scripts",
        "for Open Journal Systems (OJS) CVE analysis.",
        ["Python", "PHP", "Go"],
        "#FF007F",
    ),
    (
        5,
        "sipantau",
        "FULL-STACK",
        "Food commodity monitoring platform for Sukabumi",
        "tracking prices, harvests, and supply balance.",
        ["TypeScript", "Laravel", "Docker"],
        "#00F5FF",
    ),
    (
        6,
        "Open5GS-Testbed",
        "5G CORE",
        "5G Core Network testbed with UERANSIM gNB/UE",
        "supporting Linux native, Compose, and K3s.",
        ["Shell", "Docker", "K3s"],
        "#9D4EDD",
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
    print(f"[info] stats resolved: {stats}")

    write_svg("hero-banner.svg", build_hero_banner())
    write_svg("about-card.svg", build_about_card())
    write_svg("tech-stack.svg", build_tech_stack())

    for proj in PROJECTS:
        write_svg(f"project-{proj[0]}.svg", build_project_card(*proj))

    write_svg("stats-card.svg", build_stats_card(stats))
    write_svg("footer-wave.svg", build_footer_wave())


if __name__ == "__main__":
    main()
