#!/usr/bin/env python3
"""
Synthwave Profile SVG Generator for @omarhaqqi24.
- Hero & 3 Clickable Contact Cards: translucent monochrome glassmorphic cards with subtle white glowing border
  and official LinkedIn, Email, and Instagram vector icons.
- Content Sections: cardless layout with uniform 72x1.5px Synthwave neon top bars,
  disciplined 1-primary-color-per-section palette, and subtle 1px bottom dividers.
- Tech Stack: 3-division connected architecture diagram (Security -> Backend -> Infra).
- Contributions Graph: 53-week GitHub contribution heatmap rendered in Synthwave gradient
  (Magenta -> Violet -> Cyan) scaled by daily commit intensity (levels 0-4).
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
    "calendar": [],  # Populated dynamically or via deterministic fallback
}

FONT_SANS = "'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# Uniform section top neon bar dimensions
BAR_WIDTH = 72
BAR_HEIGHT = 1.5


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


def build_fallback_calendar(active_days_target: int = 73) -> list[tuple[str, int]]:
    """Deterministic realistic 53-week contribution calendar fallback when offline."""
    today = datetime.now(timezone.utc).date()
    # Align start to Sunday 52 weeks ago
    days_since_sun = (today.weekday() + 1) % 7
    end_sunday = today - timedelta(days=days_since_sun)
    start_date = end_sunday - timedelta(weeks=52)
    total_days = (today - start_date).days + 1

    cal = []
    # Deterministic pseudo-random pattern with realistic bursts (eBPF, CTF, SIPANTAU sprints)
    for i in range(total_days):
        d = start_date + timedelta(days=i)
        h = (i * 2654435761 + d.month * 97 + d.day * 31) & 0xFFFFFFFF
        bucket = h % 100
        # Higher density in recent months (Jul-Dec)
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
        print(f"[warn] GitHub API fetch fallback used: {exc}")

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

        # Extract daily (date, level) pairs
        pairs = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="([0-4])"', html)
        if not pairs:
            pairs = re.findall(r'data-level="([0-4])"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html)
            pairs = [(d, lv) for lv, d in pairs]
        if pairs:
            pairs.sort(key=lambda x: x[0])
            stats["calendar"] = [(d, int(lv)) for d, lv in pairs]
            stats["active_days"] = sum(1 for _, lv in stats["calendar"] if lv > 0)
    except Exception as exc:
        print(f"[warn] Contributions fetch fallback used: {exc}")

    if not stats.get("calendar"):
        stats["calendar"] = build_fallback_calendar(stats["active_days"])

    return stats


def lerp_hex(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> str:
    t = max(0.0, min(1.0, t))
    r = int(round(c1[0] + (c2[0] - c1[0]) * t))
    g = int(round(c1[1] + (c2[1] - c1[1]) * t))
    b = int(round(c1[2] + (c2[2] - c1[2]) * t))
    return f"#{r:02X}{g:02X}{b:02X}"


def synthwave_color_at(t: float) -> str:
    """Interpolate across Synthwave Magenta (#FF007F) -> Electric Violet (#C77DFF) -> Cyber Cyan (#00F5FF)."""
    magenta = (255, 0, 127)
    violet = (199, 125, 255)
    cyan = (0, 245, 255)
    if t <= 0.5:
        return lerp_hex(magenta, violet, t * 2.0)
    return lerp_hex(violet, cyan, (t - 0.5) * 2.0)


def section_defs(prefix: str) -> str:
    return f"""  <defs>
    <linearGradient id="{prefix}-neon-line" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FF007F"/>
      <stop offset="55%" stop-color="#C77DFF"/>
      <stop offset="100%" stop-color="#00F5FF"/>
    </linearGradient>
  </defs>
  <style>
    .interactive-section {{ transition: opacity 0.2s ease; }}
    .interactive-section:hover .neon-bar {{ filter: brightness(1.3); }}
  </style>"""


def top_neon_bar(prefix: str, x: float = 4, y: float = 6) -> str:
    return f'  <rect class="neon-bar" x="{x:.1f}" y="{y:.1f}" width="{BAR_WIDTH}" height="{BAR_HEIGHT}" rx="0.75" fill="url(#{prefix}-neon-line)"/>'


def bottom_subtle_divider(w: int, h: int) -> str:
    return f'  <!-- Subtle Bottom Section Divider -->\n  <line x1="0" y1="{h - 1}" x2="{w}" y2="{h - 1}" stroke="#FFFFFF" stroke-opacity="0.10" stroke-width="1"/>'


def glass_card_defs(prefix: str, pad: int, cw: int, ch: int, rx: int) -> str:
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

    <filter id="{prefix}-white-glow" x="-6%" y="-18%" width="112%" height="136%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>"""


def build_hero_banner() -> str:
    """Full-width rounded glassmorphic hero card with thin monochrome gradient & glowing white border."""
    w, h, pad, rx = 850, 180, 6, 16
    cw, ch = w - pad * 2, h - pad * 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Muhammad Omar Haqqi - Cybersecurity and Network Engineering">
{glass_card_defs("hero", pad, cw, ch, rx)}

  <g clip-path="url(#hero-clip)">
    <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" fill="url(#hero-glass-fill)"/>
    <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" fill="url(#hero-mono-sheen)"/>
    <line x1="{pad + rx + 6}" y1="{pad + 1}" x2="{w - pad - rx - 6}" y2="{pad + 1}" stroke="url(#hero-top-spec)" stroke-width="1"/>

    <!-- Top Meta Row -->
    <text x="34" y="42" font-family="{FONT_MONO}" font-size="11.8">
      <tspan fill="#FF2E97" font-weight="600">@omarhaqqi24</tspan>
      <tspan fill="#64748B">  /  </tspan>
      <tspan fill="#00F5FF" font-weight="600">@Lab-ICN</tspan>
    </text>
    <text x="{w - 34}" y="42" text-anchor="end" fill="#94A3B8" font-family="{FONT_MONO}" font-size="11.8">Malang, East Java, ID</text>

    <!-- Main Heading -->
    <text x="34" y="94" fill="#F8FAFC" font-family="{FONT_SANS}" font-size="36" font-weight="800" letter-spacing="-0.8">Muhammad Omar <tspan fill="#FF2E97">Haqqi</tspan></text>

    <!-- Subtitle -->
    <text x="34" y="124" font-family="{FONT_SANS}" font-size="15" font-weight="400" fill="#CBD5E1">
      Computer Science Learner focused on <tspan fill="#00F5FF" font-weight="600">Cybersecurity</tspan>, eBPF Kernel Security &amp; <tspan fill="#00F5FF" font-weight="600">Network Engineering</tspan>
    </text>

    <!-- Focus Keywords -->
    <text x="34" y="152" fill="#94A3B8" font-family="{FONT_MONO}" font-size="11.5">
      eBPF WAF Pre-filtering  ·  Linux Access Control  ·  CVE Research  ·  5G Core Testbeds
    </text>
  </g>

  <!-- Subtle Glowing White Border -->
  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="{rx}" ry="{rx}" fill="none" stroke="#FFFFFF" stroke-opacity="0.28" stroke-width="2" filter="url(#hero-white-glow)"/>
  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="{rx}" ry="{rx}" fill="none" stroke="#FFFFFF" stroke-opacity="0.58" stroke-width="1"/>
</svg>
"""


# Official crisp 18x18 vector paths for social icons
SOCIAL_ICONS = {
    "linkedin": """
      <g transform="translate(20, 17) scale(0.85)" fill="#00F5FF">
        <path d="M19 3a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h14m-.5 15.5v-5.3a3.26 3.26 0 0 0-3.26-3.26c-.85 0-1.84.52-2.28 1.3v-1.11h-2.79v8.37h2.79v-4.93c0-.77.62-1.4 1.39-1.4a1.4 1.4 0 0 1 1.4 1.4v4.93h2.75M6.88 8.56a1.68 1.68 0 0 0 1.68-1.68c0-.93-.75-1.69-1.68-1.69a1.69 1.69 0 0 0-1.69 1.69c0 .93.76 1.68 1.69 1.68m1.39 9.94v-8.37H5.5v8.37h2.77z"/>
      </g>""",
    "email": """
      <g transform="translate(20, 17) scale(0.85)" fill="none" stroke="#C77DFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="2" y="4" width="20" height="16" rx="2"/>
        <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>
      </g>""",
    "instagram": """
      <g transform="translate(20, 17) scale(0.85)" fill="none" stroke="#FF2E97" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="2" y="2" width="20" height="20" rx="5" ry="5"/>
        <path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/>
        <line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/>
      </g>""",
}


def build_contact_card(key: str, label: str, handle: str, accent: str) -> str:
    """Clickable glassmorphic contact card matching the hero card's monochrome glass + glowing white border."""
    w, h, pad, rx = 276, 54, 5, 11
    cw, ch = w - pad * 2, h - pad * 2
    prefix = f"contact-{key}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}: {escape(handle)}">
{glass_card_defs(prefix, pad, cw, ch, rx)}

  <g clip-path="url(#{prefix}-clip)">
    <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" fill="url(#{prefix}-glass-fill)"/>
    <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" fill="url(#{prefix}-mono-sheen)"/>
    <line x1="{pad + rx + 4}" y1="{pad + 1}" x2="{w - pad - rx - 4}" y2="{pad + 1}" stroke="url(#{prefix}-top-spec)" stroke-width="1"/>
    {SOCIAL_ICONS[key]}
    <text x="48" y="24" fill="{accent}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="0.8">{escape(label.upper())}</text>
    <text x="48" y="39" fill="#E2E8F0" font-family="{FONT_MONO}" font-size="11.2" font-weight="500">{escape(handle)}</text>
    <text x="{w - 18}" y="31" text-anchor="end" fill="#64748B" font-family="{FONT_MONO}" font-size="11">↗</text>
  </g>

  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="{rx}" ry="{rx}" fill="none" stroke="#FFFFFF" stroke-opacity="0.24" stroke-width="1.8" filter="url(#{prefix}-white-glow)"/>
  <rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="{rx}" ry="{rx}" fill="none" stroke="#FFFFFF" stroke-opacity="0.50" stroke-width="1"/>
</svg>
"""


def build_about_card() -> str:
    w, h = 850, 185
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="About Muhammad Omar Haqqi">
{section_defs("about")}
  <g class="interactive-section">
    <!-- Left Section: FOCUS & RESEARCH -->
{top_neon_bar("about", x=4, y=6)}
    <text x="4" y="34" fill="#FF2E97" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.1">// FOCUS &amp; RESEARCH</text>

    <g font-family="{FONT_SANS}" font-size="13.5" fill="#CBD5E1">
      <text x="4" y="66">
        <tspan fill="#FF2E97" font-weight="600">▸ eBPF &amp; Kernel Security</tspan> — HTTPS WAF pre-filters &amp; HTTP parsers
      </text>
      <text x="4" y="96">
        <tspan fill="#FF2E97" font-weight="600">▸ Offensive &amp; Defensive Sec</tspan> — CVE PoC research, AppArmor &amp; CTF labs
      </text>
      <text x="4" y="126">
        <tspan fill="#FF2E97" font-weight="600">▸ Network Engineering</tspan> — Open5GS 5G Core testbeds at <tspan fill="#00F5FF" font-weight="600">@Lab-ICN</tspan>
      </text>
      <text x="4" y="156">
        <tspan fill="#FF2E97" font-weight="600">▸ Systems &amp; Backend</tspan> — Go, C, Python, TypeScript &amp; Docker
      </text>
    </g>

    <!-- Subtle Vertical Hairline -->
    <line x1="518" y1="22" x2="518" y2="{h - 20}" stroke="#FFFFFF" stroke-opacity="0.08" stroke-width="1"/>

    <!-- Right Section: $ cat profile.json -->
{top_neon_bar("about", x=542, y=6)}
    <text x="542" y="34" fill="#00F5FF" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.1">$ cat profile.json</text>

    <g font-family="{FONT_MONO}" font-size="12.2">
      <text x="542" y="64" fill="#64748B">{{</text>
      <text x="558" y="86"><tspan fill="#00F5FF">"role"</tspan><tspan fill="#64748B">: </tspan><tspan fill="#E2E8F0">"CS Learner &amp; SecEng"</tspan><tspan fill="#64748B">,</tspan></text>
      <text x="558" y="108"><tspan fill="#00F5FF">"lab"</tspan><tspan fill="#64748B">: </tspan><tspan fill="#E2E8F0">"@Lab-ICN"</tspan><tspan fill="#64748B">,</tspan></text>
      <text x="558" y="130"><tspan fill="#00F5FF">"base"</tspan><tspan fill="#64748B">: </tspan><tspan fill="#E2E8F0">"Malang, East Java"</tspan><tspan fill="#64748B">,</tspan></text>
      <text x="558" y="152"><tspan fill="#00F5FF">"core"</tspan><tspan fill="#64748B">: </tspan><tspan fill="#FF2E97" font-weight="600">["C", "Go", "Python"]</tspan></text>
      <text x="542" y="172" fill="#64748B">}}</text>
    </g>
  </g>

{bottom_subtle_divider(w, h)}
</svg>
"""


def build_tech_stack() -> str:
    w, h = 850, 260
    divisions = [
        {
            "x": 4,
            "code": "01",
            "title": "SECURITY & KERNEL",
            "accent": "#FF2E97",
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
            "accent": "#C77DFF",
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
            "accent": "#00F5FF",
            "branches": [
                ("5G & Cloud", ["Open5GS", "K3s"], True),
                ("Containers", ["Docker", "Nginx"], False),
                ("Operations", ["Shell", "Git"], False),
            ],
        },
    ]

    col_w = 250
    diag_svg = []
    for cx1, cx2 in [(254, 300), (550, 596)]:
        diag_svg.append(f"""  <line x1="{cx1}" y1="74" x2="{cx2 - 6}" y2="74" stroke="#FFFFFF" stroke-opacity="0.22" stroke-width="1.2" stroke-dasharray="3 3"/>
  <polygon points="{cx2 - 6},70.5 {cx2},74 {cx2 - 6},77.5" fill="#FFFFFF" fill-opacity="0.45"/>""")

    for div in divisions:
        dx = div["x"]
        accent = div["accent"]
        diag_svg.append(f"""  <g transform="translate({dx}, 56)">
    <rect x="0" y="0" width="{col_w}" height="36" rx="6" fill="#FFFFFF" fill-opacity="0.03" stroke="{accent}" stroke-opacity="0.6" stroke-width="1"/>
    <circle cx="16" cy="18" r="3" fill="{accent}"/>
    <text x="28" y="22" fill="{accent}" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" letter-spacing="0.8">{div['code']} // {escape(div['title'])}</text>
  </g>""")
        spine_x = dx + 18
        diag_svg.append(
            f'  <line x1="{spine_x}" y1="92" x2="{spine_x}" y2="220" stroke="{accent}" stroke-opacity="0.35" stroke-width="1.2"/>'
        )
        by = 122
        for group_label, items, is_primary in div["branches"]:
            diag_svg.append(f"""  <line x1="{spine_x}" y1="{by}" x2="{spine_x + 18}" y2="{by}" stroke="{accent}" stroke-opacity="0.4" stroke-width="1.2"/>
  <circle cx="{spine_x + 18}" cy="{by}" r="2.2" fill="{accent}"/>""")
            items_text = "  ·  ".join(items)
            item_color = "#F8FAFC" if is_primary else "#CBD5E1"
            item_weight = "700" if is_primary else "500"
            diag_svg.append(f"""  <text x="{spine_x + 28}" y="{by - 4}" fill="#64748B" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="0.7">{escape(group_label.upper())}</text>
  <text x="{spine_x + 28}" y="{by + 12}" fill="{item_color}" font-family="{FONT_MONO}" font-size="12.5" font-weight="{item_weight}">{escape(items_text)}</text>""")
            by += 49

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tech Stack and Security Arsenal Diagram">
{section_defs("stack")}
{top_neon_bar("stack", x=4, y=6)}

  <text x="4" y="34" fill="#00F5FF" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.1">// TECH STACK &amp; SECURITY ARSENAL</text>
  <text x="{w - 4}" y="34" text-anchor="end" fill="#64748B" font-family="{FONT_MONO}" font-size="10.5">SYSTEMS ARCHITECTURE MAP</text>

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
    primary: str,
    highlight: str,
) -> str:
    w, h = 415, 130
    prefix = f"proj{idx}"
    tag_parts = []
    x_c = 4.0
    for t_idx, t_label in enumerate(tags):
        if t_idx > 0:
            tag_parts.append(
                f'  <text x="{x_c:.1f}" y="108" fill="#475569" font-family="{FONT_MONO}" font-size="11.5">·</text>'
            )
            x_c += 14.0
        t_color = highlight if t_idx == 0 else "#94A3B8"
        t_weight = "600" if t_idx == 0 else "500"
        tag_parts.append(
            f'  <text x="{x_c:.1f}" y="108" fill="{t_color}" font-family="{FONT_MONO}" font-size="11.5" font-weight="{t_weight}">#{escape(t_label)}</text>'
        )
        x_c += (len(t_label) + 1) * 7.3 + 8.0

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Project {escape(name)}">
{section_defs(prefix)}
{top_neon_bar(prefix, x=4, y=6)}

  <text x="4" y="34" fill="{primary}" font-family="{FONT_MONO}" font-size="15.5" font-weight="700">{escape(name)}</text>
  <text x="{w - 4}" y="33" text-anchor="end" fill="{primary}" fill-opacity="0.8" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="0.8">{escape(badge)}</text>

  <text x="4" y="60" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="13">{escape(desc_line1)}</text>
  <text x="4" y="80" fill="#94A3B8" font-family="{FONT_SANS}" font-size="13">{escape(desc_line2)}</text>

{chr(10).join(tag_parts)}
  <text x="{w - 4}" y="108" text-anchor="end" fill="#94A3B8" font-family="{FONT_MONO}" font-size="11">VIEW ↗</text>

{bottom_subtle_divider(w, h)}
</svg>
"""


def build_stats_card(stats: dict) -> str:
    w, h = 850, 200
    metrics = [
        ("CONTRIBUTIONS", str(stats["contributions"]), "Last 12 months", True),
        ("ACTIVE DAYS", str(stats["active_days"]), "Commit days", False),
        ("PUBLIC REPOS", str(stats["public_repos"]), "Open-source", False),
        ("FOLLOWERS", str(stats["followers"]), "GitHub network", False),
    ]

    metrics_svg = []
    positions = [(4, 62), (206, 62), (4, 134), (206, 134)]
    for (label, val, sub, is_highlight), (tx, ty) in zip(metrics, positions):
        val_color = "#00F5FF" if is_highlight else "#F8FAFC"
        metrics_svg.append(f"""  <g transform="translate({tx}, {ty})">
    <text x="0" y="0" fill="#FF2E97" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="0.8">{escape(label)}</text>
    <text x="0" y="30" fill="{val_color}" font-family="{FONT_SANS}" font-size="26" font-weight="800">{escape(val)}</text>
    <text x="0" y="47" fill="#94A3B8" font-family="{FONT_SANS}" font-size="11">{escape(sub)}</text>
  </g>""")

    langs = stats.get("languages") or FALLBACK_STATS["languages"]
    bars_svg = []
    bar_x = 432
    bar_max_w = 414
    y_pos = 62
    for idx, (lang, pct) in enumerate(langs[:5]):
        bar_color = "#FF2E97" if idx == 0 else "#00F5FF"
        name_color = "#FF2E97" if idx == 0 else "#E2E8F0"
        fill_w = max(8.0, (min(pct, 100.0) / 100.0) * bar_max_w)
        bars_svg.append(f"""  <g>
    <text x="{bar_x}" y="{y_pos}" fill="{name_color}" font-family="{FONT_MONO}" font-size="12" font-weight="600">{escape(lang)}</text>
    <text x="{bar_x + bar_max_w}" y="{y_pos}" text-anchor="end" fill="#94A3B8" font-family="{FONT_MONO}" font-size="11.5">{pct:.1f}%</text>
    <rect x="{bar_x}" y="{y_pos + 7}" width="{bar_max_w}" height="4.5" rx="2.25" fill="#FFFFFF" fill-opacity="0.10"/>
    <rect x="{bar_x}" y="{y_pos + 7}" width="{fill_w:.1f}" height="4.5" rx="2.25" fill="{bar_color}"/>
  </g>""")
        y_pos += 27

    updated_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Analytics for omarhaqqi24">
{section_defs("stats")}

  <!-- Left Section: LIVE GITHUB ANALYTICS -->
{top_neon_bar("stats", x=4, y=6)}
  <text x="4" y="34" fill="#FF2E97" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.1">// LIVE GITHUB ANALYTICS</text>

  <line x1="406" y1="22" x2="406" y2="{h - 20}" stroke="#FFFFFF" stroke-opacity="0.08" stroke-width="1"/>

  <!-- Right Section: TOP CODING LANGUAGES -->
{top_neon_bar("stats", x=432, y=6)}
  <text x="432" y="34" fill="#00F5FF" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.1">// TOP CODING LANGUAGES</text>
  <text x="{w - 4}" y="34" text-anchor="end" fill="#64748B" font-family="{FONT_MONO}" font-size="10.5">SYNC {escape(updated_str)}</text>

{chr(10).join(metrics_svg)}
{chr(10).join(bars_svg)}

{bottom_subtle_divider(w, h)}
</svg>
"""


def build_contributions_graph(stats: dict) -> str:
    """
    GitHub-style 53-week 'Contributions in the Last Year' heatmap.
    Uses a Synthwave palette gradient (Magenta -> Violet -> Cyan across the year)
    with cell brightness/opacity increasing with daily commit intensity (levels 0-4).
    """
    w, h = 850, 190
    cal = stats.get("calendar") or build_fallback_calendar()
    total_contribs = stats.get("contributions", 142)

    # Group calendar entries into week columns starting on Sunday
    # Parse dates cleanly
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

    # Determine total week columns (cap at 53)
    max_col = max(1, min(52, (parsed[-1][0] - first_sun).days // 7))

    level_opacity = {1: 0.28, 2: 0.54, 3: 0.78, 4: 1.0}
    cells_svg = []
    month_labels_svg = []
    seen_months = set()
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    for dt, lv in parsed:
        col = (dt - first_sun).days // 7
        if col < 0 or col > 52:
            continue
        row = (dt.weekday() + 1) % 7  # Sun=0 .. Sat=6
        cx = grid_x + col * step
        cy = grid_y + row * step

        # Month label at first Sunday/day of a new month
        m_key = (dt.year, dt.month)
        if m_key not in seen_months and dt.day <= 7:
            seen_months.add(m_key)
            month_labels_svg.append(
                f'  <text x="{cx:.1f}" y="{grid_y - 9}" fill="#64748B" font-family="{FONT_MONO}" font-size="9.5">{month_names[dt.month - 1]}</text>'
            )

        if lv == 0:
            cells_svg.append(
                f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2.4" fill="#FFFFFF" fill-opacity="0.05" stroke="#FFFFFF" stroke-opacity="0.05" stroke-width="0.6"/>'
            )
        else:
            t = col / max(1, max_col)
            col_hex = synthwave_color_at(t)
            op = level_opacity.get(lv, 0.5)
            extra = ' filter="url(#contrib-peak-glow)"' if lv == 4 else ""
            cells_svg.append(
                f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2.4" fill="{col_hex}" fill-opacity="{op:.2f}"{extra}/>'
            )

    # Weekday labels (Mon, Wed, Fri)
    day_labels = [(1, "Mon"), (3, "Wed"), (5, "Fri")]
    day_labels_svg = [
        f'  <text x="4" y="{grid_y + r * step + 9.2:.1f}" fill="#64748B" font-family="{FONT_MONO}" font-size="9.5">{name}</text>'
        for r, name in day_labels
    ]

    # Legend (Less -> More in Synthwave gradient intensity)
    legend_x = w - 150
    legend_y = 24
    legend_cells = [
        (0, "#FFFFFF", 0.06),
        (1, "#FF007F", 0.30),
        (2, "#C77DFF", 0.56),
        (3, "#7B9EFF", 0.80),
        (4, "#00F5FF", 1.00),
    ]
    legend_svg = [
        f'  <text x="{legend_x - 8}" y="{legend_y + 9.5}" text-anchor="end" fill="#64748B" font-family="{FONT_MONO}" font-size="9.5">Less</text>'
    ]
    for i, (_, l_hex, l_op) in enumerate(legend_cells):
        lx = legend_x + i * 15
        legend_svg.append(
            f'  <rect x="{lx}" y="{legend_y}" width="11" height="11" rx="2.2" fill="{l_hex}" fill-opacity="{l_op:.2f}"/>'
        )
    legend_svg.append(
        f'  <text x="{legend_x + 5 * 15 + 4}" y="{legend_y + 9.5}" fill="#64748B" font-family="{FONT_MONO}" font-size="9.5">More</text>'
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{total_contribs} contributions in the last year">
  <defs>
    <linearGradient id="contrib-neon-line" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FF007F"/>
      <stop offset="55%" stop-color="#C77DFF"/>
      <stop offset="100%" stop-color="#00F5FF"/>
    </linearGradient>
    <filter id="contrib-peak-glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="1.4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

{top_neon_bar("contrib", x=4, y=6)}
  <text x="4" y="34" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.0">
    <tspan fill="#00F5FF">{total_contribs}</tspan>
    <tspan fill="#E2E8F0"> CONTRIBUTIONS IN THE LAST YEAR</tspan>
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
{top_neon_bar("footer", x=bar_x, y=6)}
  <text x="{w / 2:.0f}" y="31" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" fill="#94A3B8">
    Muhammad Omar Haqqi  ·  <tspan fill="#FF2E97">@omarhaqqi24</tspan>  ·  <tspan fill="#00F5FF">@Lab-ICN</tspan>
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
        "#FF2E97",
        "#00F5FF",
    ),
    (
        2,
        "ebpf-http-parser",
        "KERNEL",
        "High-speed HTTP request & header parser",
        "implemented directly in eBPF and Go userspace.",
        ["C", "Go", "Networking"],
        "#00F5FF",
        "#FF2E97",
    ),
    (
        3,
        "access-control-chall",
        "CTF / SEC",
        "Linux AppArmor access control CTF platform",
        "designed for security lab practical exams.",
        ["AppArmor", "Python", "Docker"],
        "#C77DFF",
        "#00F5FF",
    ),
    (
        4,
        "ojs-cve-payloads",
        "CVE RESEARCH",
        "Curated proof-of-concept payloads and scripts",
        "for Open Journal Systems (OJS) CVE analysis.",
        ["Python", "PHP", "Go"],
        "#FF2E97",
        "#00F5FF",
    ),
    (
        5,
        "sipantau",
        "FULL-STACK",
        "Food commodity monitoring platform for Sukabumi",
        "tracking prices, harvests, and supply balance.",
        ["TypeScript", "Laravel", "Docker"],
        "#00F5FF",
        "#FF2E97",
    ),
    (
        6,
        "Open5GS-Testbed",
        "5G CORE",
        "5G Core Network testbed with UERANSIM gNB/UE",
        "supporting Linux native, Compose, and K3s.",
        ["Open5GS", "Docker", "K3s"],
        "#C77DFF",
        "#FF2E97",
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
    write_svg("contact-linkedin.svg", build_contact_card("linkedin", "LinkedIn", "muhammadomarhaqqi", "#00F5FF"))
    write_svg("contact-email.svg", build_contact_card("email", "Email", "muhammadomarhaqqi@gmail.com", "#C77DFF"))
    write_svg("contact-instagram.svg", build_contact_card("instagram", "Instagram", "@m.omar.haqqi", "#FF2E97"))
    write_svg("about-card.svg", build_about_card())
    write_svg("tech-stack.svg", build_tech_stack())

    for proj in PROJECTS:
        write_svg(f"project-{proj[0]}.svg", build_project_card(*proj))

    write_svg("stats-card.svg", build_stats_card(stats))
    write_svg("contributions-graph.svg", build_contributions_graph(stats))
    write_svg("footer-wave.svg", build_footer_bar())


if __name__ == "__main__":
    main()
