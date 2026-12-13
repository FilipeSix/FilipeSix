import collections
import json
import os
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape


COMMON_STYLE = """
  <style>
    .sans {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, Helvetica, Arial, sans-serif;
    }
    .mono {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    }
  </style>
"""


def build_bento_top(stats: dict) -> str:
    commits = stats["commits"]
    total_repos = stats["total_repos"]
    public_repos = stats["public_repos"]
    stars = stats["stars"]
    weeks = stats["recent_weeks"][-14:]
    max_w = max(weeks) if weeks and max(weeks) > 0 else 1

    # Build 14 real activity bars inside right card (x: 680..972, y_bottom: 204, max_h: 76)
    bars_svg = []
    bar_w = 13
    gap = 8
    start_x = 682
    base_y = 204
    max_h = 74
    for i, count in enumerate(weeks):
        x = start_x + i * (bar_w + gap)
        if count <= 0:
            h = 5
            fill = "#1f1f24"
        else:
            ratio = count / max_w
            h = max(10, int(round(ratio * max_h)))
            if ratio >= 0.75:
                fill = "#fafafa"
            elif ratio >= 0.40:
                fill = "#a1a1aa"
            else:
                fill = "#52525b"
        y = base_y - h
        bars_svg.append(f'  <rect x="{x}" y="{y}" width="{bar_w}" height="{h}" rx="3.5" fill="{fill}" />')

    # Stack pills inside left card
    pills = [
        ("Python", 74),
        ("Machine Learning", 136),
        ("Rust", 58),
        ("Tauri", 62),
        ("TypeScript", 96),
    ]
    pills_svg = []
    px = 32
    for label, pw in pills:
        pills_svg.append(
            f'  <rect x="{px}" y="220" width="{pw}" height="28" rx="8" fill="#18181b" stroke="#27272a" stroke-width="1" />'
        )
        pills_svg.append(
            f'  <text x="{px + pw / 2:.1f}" y="238.5" text-anchor="middle" class="mono" font-size="11.5" fill="#d4d4d8">{escape(label)}</text>'
        )
        px += pw + 8

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 280" width="1000" height="280" role="img" aria-label="Filipe Matias profile overview">
  <defs>
    <linearGradient id="card-bg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#121215" />
      <stop offset="100%" stop-color="#09090b" />
    </linearGradient>
    <linearGradient id="top-sheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0" />
      <stop offset="35%" stop-color="#ffffff" stop-opacity="0.14" />
      <stop offset="70%" stop-color="#ffffff" stop-opacity="0.06" />
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0" />
    </linearGradient>
    <pattern id="subtle-grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#ffffff" stroke-opacity="0.035" stroke-width="1" />
    </pattern>
    <radialGradient id="grid-fade" cx="85%" cy="18%" r="55%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="1" />
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0" />
    </radialGradient>
    <mask id="hero-grid-mask">
      <rect x="0" y="0" width="636" height="280" fill="url(#grid-fade)" />
    </mask>
    <clipPath id="hero-clip">
      <rect x="0" y="0" width="636" height="280" rx="18" />
    </clipPath>
    <clipPath id="stats-clip">
      <rect x="652" y="0" width="348" height="280" rx="18" />
    </clipPath>
  </defs>
  {COMMON_STYLE}

  <!-- CARD 1: HERO IDENTITY -->
  <g clip-path="url(#hero-clip)">
    <rect x="0" y="0" width="636" height="280" fill="url(#card-bg)" />
    <rect x="0" y="0" width="636" height="280" fill="url(#subtle-grid)" mask="url(#hero-grid-mask)" />
    <rect x="18" y="0.5" width="600" height="1" fill="url(#top-sheen)" />
  </g>
  <rect x="0.5" y="0.5" width="635" height="279" rx="18" fill="none" stroke="#232329" stroke-width="1" />

  <!-- Live status pill -->
  <rect x="32" y="28" width="218" height="26" rx="13" fill="#18181b" stroke="#27272a" stroke-width="1" />
  <circle cx="47" cy="41" r="3.5" fill="#22c55e" />
  <text x="58" y="45" class="mono" font-size="11" letter-spacing="0.06em" fill="#a1a1aa">BRAZIL · BUILDING &amp; LEARNING</text>

  <!-- Name & handle -->
  <text x="32" y="106" class="sans" font-size="40" font-weight="700" letter-spacing="-0.03em" fill="#fafafa">Filipe Matias</text>
  <text x="278" y="106" class="mono" font-size="16" fill="#52525b">@FilipeSix</text>

  <!-- Concise natural bio -->
  <text x="32" y="146" class="sans" font-size="15.5" fill="#a1a1aa">Studying Python and Machine Learning from the ground up,</text>
  <text x="32" y="170" class="sans" font-size="15.5" fill="#a1a1aa">building desktop tools on the path to AI Engineering.</text>

  <!-- Divider above stack -->
  <line x1="32" y1="202" x2="604" y2="202" stroke="#1f1f24" stroke-width="1" />

  <!-- Stack pills -->
{chr(10).join(pills_svg)}

  <!-- CARD 2: LIVE GITHUB ACTIVITY -->
  <g clip-path="url(#stats-clip)">
    <rect x="652" y="0" width="348" height="280" fill="url(#card-bg)" />
    <rect x="670" y="0.5" width="312" height="1" fill="url(#top-sheen)" />
  </g>
  <rect x="652.5" y="0.5" width="347" height="279" rx="18" fill="none" stroke="#232329" stroke-width="1" />

  <text x="682" y="42" class="mono" font-size="11" letter-spacing="0.09em" fill="#71717a">ACTIVITY · LAST 14 WEEKS</text>

  <!-- Big tabular metric -->
  <text x="682" y="96" class="sans" font-size="44" font-weight="700" letter-spacing="-0.03em" fill="#fafafa">{commits}</text>
  <text x="770" y="95" class="sans" font-size="14.5" fill="#71717a">commits (1y)</text>

  <!-- Real 14-week bar chart -->
{chr(10).join(bars_svg)}

  <!-- Bottom micro stats -->
  <line x1="682" y1="224" x2="970" y2="224" stroke="#1f1f24" stroke-width="1" />
  <text x="682" y="252" class="mono" font-size="12" fill="#e4e4e7">{total_repos} <tspan fill="#71717a">repos</tspan></text>
  <text x="782" y="252" class="mono" font-size="12" fill="#e4e4e7">{public_repos} <tspan fill="#71717a">public</tspan></text>
  <text x="896" y="252" class="mono" font-size="12" fill="#e4e4e7">{stars} <tspan fill="#71717a">stars</tspan></text>
</svg>
"""


def build_project_card(index: str, title: str, line1: str, line2: str, tags: list[str]) -> str:
    tag_text = "  ·  ".join(tags)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 322 196" width="322" height="196" role="img" aria-label="{escape(title)} project card">
  <defs>
    <linearGradient id="pbg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#121215" />
      <stop offset="100%" stop-color="#09090b" />
    </linearGradient>
    <linearGradient id="psheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0" />
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.12" />
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0" />
    </linearGradient>
  </defs>
  {COMMON_STYLE}

  <rect x="0.5" y="0.5" width="321" height="195" rx="18" fill="url(#pbg)" stroke="#232329" stroke-width="1" />
  <rect x="20" y="0.5" width="282" height="1" fill="url(#psheen)" />

  <!-- Top row -->
  <text x="24" y="36" class="mono" font-size="10.5" letter-spacing="0.1em" fill="#71717a">PROJECT / {escape(index)}</text>
  <rect x="270" y="18" width="28" height="28" rx="8" fill="#18181b" stroke="#27272a" stroke-width="1" />
  <path d="M280 36 L288 28 M282 28 H288 V34" fill="none" stroke="#d4d4d8" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />

  <!-- Title & description -->
  <text x="24" y="80" class="sans" font-size="22" font-weight="700" letter-spacing="-0.02em" fill="#fafafa">{escape(title)}</text>
  <text x="24" y="108" class="sans" font-size="13.5" fill="#a1a1aa">{escape(line1)}</text>
  <text x="24" y="128" class="sans" font-size="13.5" fill="#a1a1aa">{escape(line2)}</text>

  <!-- Footer stack -->
  <line x1="24" y1="154" x2="298" y2="154" stroke="#1f1f24" stroke-width="1" />
  <text x="24" y="177" class="mono" font-size="11.5" fill="#71717a">{escape(tag_text)}</text>
</svg>
"""


def build_track_card() -> str:
    items = [
        ("Python & Data Foundations", True),
        ("Machine Learning Core", True),
        ("Deep Learning & PyTorch", False),
        ("AI Systems Engineering", False),
    ]
    rows = []
    for i, (label, active) in enumerate(items):
        y = 74 + i * 30
        if active:
            rows.append(f'  <circle cx="32" cy="{y - 4}" r="4" fill="#fafafa" />')
            rows.append(f'  <text x="48" y="{y}" class="sans" font-size="13.5" font-weight="500" fill="#e4e4e7">{escape(label)}</text>')
        else:
            rows.append(f'  <circle cx="32" cy="{y - 4}" r="4" fill="none" stroke="#52525b" stroke-width="1.5" />')
            rows.append(f'  <text x="48" y="{y}" class="sans" font-size="13.5" fill="#71717a">{escape(label)}</text>')

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 322 196" width="322" height="196" role="img" aria-label="AI Engineering learning roadmap">
  <defs>
    <linearGradient id="tbg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#121215" />
      <stop offset="100%" stop-color="#09090b" />
    </linearGradient>
    <linearGradient id="tsheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0" />
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.12" />
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0" />
    </linearGradient>
  </defs>
  {COMMON_STYLE}

  <rect x="0.5" y="0.5" width="321" height="195" rx="18" fill="url(#tbg)" stroke="#232329" stroke-width="1" />
  <rect x="20" y="0.5" width="282" height="1" fill="url(#tsheen)" />

  <text x="24" y="36" class="mono" font-size="10.5" letter-spacing="0.1em" fill="#71717a">CURRENT TRACK</text>
  <rect x="256" y="20" width="42" height="22" rx="6" fill="#18181b" stroke="#27272a" stroke-width="1" />
  <text x="277" y="34.5" text-anchor="middle" class="mono" font-size="10.5" fill="#a1a1aa">2026</text>

  <!-- Vertical timeline rail -->
  <line x1="32" y1="74" x2="32" y2="156" stroke="#27272a" stroke-width="1.5" />

{chr(10).join(rows)}
</svg>
"""


def build_bento_bottom(langs: list[tuple[str, float]]) -> str:
    shades = ["#fafafa", "#a1a1aa", "#71717a", "#52525b", "#3f3f46"]
    top = langs[:5] if langs else [("TypeScript", 59.1), ("Rust", 24.5), ("CSS", 9.6), ("Python", 6.8)]
    total_pct = sum(p for _, p in top) or 100.0
    norm = [(name, (pct / total_pct) * 100.0) for name, pct in top]

    bar_x = 28.0
    bar_w = 944.0
    gap = 3.0
    usable_w = bar_w - gap * max(0, len(norm) - 1)

    bar_rects = []
    cx = bar_x
    for i, (_, pct) in enumerate(norm):
        w = max(8.0, usable_w * (pct / 100.0))
        if i == len(norm) - 1:
            w = max(8.0, (bar_x + bar_w) - cx)
        fill = shades[i % len(shades)]
        bar_rects.append(f'  <rect x="{cx:.1f}" y="48" width="{w:.1f}" height="10" rx="4" fill="{fill}" />')
        cx += w + gap

    legend_svg = []
    lx = 28.0
    for i, (name, pct) in enumerate(norm):
        fill = shades[i % len(shades)]
        pct_str = f"{pct:.1f}%"
        legend_svg.append(f'  <rect x="{lx:.1f}" y="76" width="8" height="8" rx="2" fill="{fill}" />')
        legend_svg.append(
            f'  <text x="{lx + 14:.1f}" y="84" class="mono" font-size="12" fill="#e4e4e7">'
            f'{escape(name)} <tspan fill="#71717a">{pct_str}</tspan></text>'
        )
        lx += 14 + (len(name) + len(pct_str) + 1) * 7.4 + 26

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 108" width="1000" height="108" role="img" aria-label="Language distribution">
  <defs>
    <linearGradient id="bbg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#121215" />
      <stop offset="100%" stop-color="#09090b" />
    </linearGradient>
    <linearGradient id="bsheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0" />
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.12" />
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0" />
    </linearGradient>
  </defs>
  {COMMON_STYLE}

  <rect x="0.5" y="0.5" width="999" height="107" rx="18" fill="url(#bbg)" stroke="#232329" stroke-width="1" />
  <rect x="24" y="0.5" width="952" height="1" fill="url(#bsheen)" />

  <text x="28" y="32" class="mono" font-size="10.5" letter-spacing="0.1em" fill="#71717a">LANGUAGE DISTRIBUTION</text>
  <text x="972" y="32" text-anchor="end" class="mono" font-size="10.5" letter-spacing="0.08em" fill="#52525b">GITHUB REPOS · LIVE</text>

{chr(10).join(bar_rects)}

{chr(10).join(legend_svg)}
</svg>
"""


def fetch_github_stats(token: str, username: str) -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
          totalCount
          nodes {
            stargazerCount
            isPrivate
            languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node {
                  name
                }
              }
            }
          }
        }
        followers {
          totalCount
        }
        contributionsCollection {
          totalCommitContributions
          restrictedContributionsCount
          contributionCalendar {
            weeks {
              contributionDays {
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "FilipeSix-profile-updater",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))["data"]["user"]

    nodes = data["repositories"]["nodes"]
    public_repos = sum(1 for n in nodes if not n["isPrivate"])
    total_repos = data["repositories"]["totalCount"]
    stars = sum(n["stargazerCount"] for n in nodes)
    cc = data["contributionsCollection"]
    commits = cc["totalCommitContributions"] + cc["restrictedContributionsCount"]
    weeks = [
        sum(day["contributionCount"] for day in w["contributionDays"])
        for w in cc["contributionCalendar"]["weeks"]
    ]
    lang_bytes: collections.Counter = collections.Counter()
    for repo in nodes:
        for edge in repo.get("languages", {}).get("edges", []):
            lang_bytes[edge["node"]["name"]] += edge["size"]
    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = [(name, round(size * 100.0 / total_bytes, 1)) for name, size in lang_bytes.most_common(5)]

    return {
        "public_repos": public_repos,
        "total_repos": total_repos,
        "commits": commits,
        "stars": stars,
        "recent_weeks": weeks[-14:],
        "top_langs": top_langs,
    }


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    assets = root / "assets"
    assets.mkdir(exist_ok=True)

    token = os.environ.get("GITHUB_TOKEN")
    username = os.environ.get("GITHUB_REPOSITORY_OWNER", "FilipeSix")

    if token:
        stats = fetch_github_stats(token, username)
    else:
        stats = {
            "public_repos": 10,
            "total_repos": 18,
            "commits": 223,
            "stars": 1,
            "recent_weeks": [0, 4, 0, 5, 2, 0, 0, 32, 0, 23, 30, 41, 87, 3],
            "top_langs": [
                ("TypeScript", 59.1),
                ("Rust", 24.5),
                ("CSS", 9.6),
                ("PLpgSQL", 3.2),
                ("Python", 1.9),
            ],
        }

    (assets / "bento-top.svg").write_text(build_bento_top(stats), encoding="utf-8")
    (assets / "card-crivo.svg").write_text(
        build_project_card(
            "01",
            "crivo",
            "Local-first desktop app to discover,",
            "filter, and organize study material.",
            ["Tauri", "Rust", "React", "SQLite"],
        ),
        encoding="utf-8",
    )
    (assets / "card-discord.svg").write_text(
        build_project_card(
            "02",
            "discord-tunnel",
            "Free split-tunneling utility for",
            "Discord on Windows via sing-box.",
            ["Rust", "Tauri v2", "sing-box"],
        ),
        encoding="utf-8",
    )
    (assets / "card-track.svg").write_text(build_track_card(), encoding="utf-8")
    (assets / "bento-bottom.svg").write_text(build_bento_bottom(stats["top_langs"]), encoding="utf-8")
    print(f"Generated Bento Grid SVGs with stats: {stats}")


if __name__ == "__main__":
    main()
