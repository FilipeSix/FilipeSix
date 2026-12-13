import json
import os
import re
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ASCII_LINES = [
    "                                        ",
    "                       .L               ",
    "                       L8.              ",
    "                       ,8G:             ",
    "                        .iC.            ",
    "                         ii             ",
    "              :1fLti,   ,G              ",
    "            1LGGGLCL1    1              ",
    "          .LGCCCCtLC;    f.             ",
    "        G8GGCCCCCCCGf   GC    ,:,       ",
    "        G0tfLCCCGGGGf  L8      ;.       ",
    "      1LGf::::;ii111.   i;;L            ",
    "       :ifLffft1ii;       Lf            ",
    "         :Li,,;i11,     :8L             ",
    " .........1CL:   :1C:   0@i             ",
    "           ,f0888@@0.  itti             ",
    "              tLCLCG:  .,.              ",
    "               :f1;,                    ",
    "             .;ftfCf.                   ",
    "             :if ;1;,                   ",
    "           11ii1iLii:                   ",
    "          .GG0ff0GC0:                   ",
    "           fft:itffL,                   ",
    "                                        ",
]

LINE_WIDTH = 55


def dot_row(key: str, value: str, y: int, key_id: str | None = None) -> str:
    # Format: ". {key} {dots} {value}" with fixed total character width
    used = 2 + len(key) + 1 + 1 + len(value)
    dots_count = max(2, LINE_WIDTH - used)
    dots = "." * dots_count
    id_attr = f' id="{key_id}"' if key_id else ""
    return (
        f'<tspan x="405" y="{y}" class="cc">. </tspan>'
        f'<tspan class="key">{escape(key)}</tspan>'
        f'<tspan class="cc"> {dots} </tspan>'
        f'<tspan class="value"{id_attr}>{escape(value)}</tspan>'
    )


def section_header(title: str, y: int) -> str:
    prefix = f"— {title} "
    bar = "—" * max(3, LINE_WIDTH - len(prefix))
    return f'<tspan x="405" y="{y}" class="section">{escape(prefix + bar)}</tspan>'


def build_svg(theme: str, stats: dict) -> str:
    if theme == "dark":
        bg = "#0d1117"
        header_bg = "#161b22"
        border = "#30363d"
        title_fg = "#8b949e"
        ascii_fg = "#c9d1d9"
        user_fg = "#e6edf3"
        key_fg = "#d29922"
        val_fg = "#e6edf3"
        cc_fg = "#484f58"
        section_fg = "#8b949e"
        swatches = ["#161b22", "#30363d", "#484f58", "#6e7681", "#8b949e", "#b1bac4", "#d29922", "#e6edf3"]
    else:
        bg = "#ffffff"
        header_bg = "#f6f8fa"
        border = "#d0d7de"
        title_fg = "#57606a"
        ascii_fg = "#24292f"
        user_fg = "#1f2328"
        key_fg = "#9a6700"
        val_fg = "#1f2328"
        cc_fg = "#8c959f"
        section_fg = "#57606a"
        swatches = ["#f6f8fa", "#d0d7de", "#afb8c1", "#8c959f", "#6e7781", "#57606a", "#9a6700", "#1f2328"]

    ascii_tspans = "\n".join(
        f'    <tspan x="24" y="{74 + i * 17}">{escape(line)}</tspan>'
        for i, line in enumerate(ASCII_LINES)
    )

    repos_val = f'{stats["public_repos"]} public ({stats["total_repos"]} total)'
    commits_val = str(stats["commits"])
    stars_val = str(stats["stars"])
    followers_val = str(stats["followers"])

    header_bar = "—" * (LINE_WIDTH - len("filipe@github "))
    info_rows = [
        f'<tspan x="405" y="76" class="user">filipe@github</tspan><tspan class="cc"> {header_bar}</tspan>',
        dot_row("Location", "Brazil", 104),
        dot_row("Studying", "Python, Machine Learning", 126),
        dot_row("Goal", "AI Engineering", 148),
        dot_row("Building", "crivo, discord-tunnel", 170),
        dot_row("Languages", "Python, Rust, TypeScript", 192),
        dot_row("Stack", "Tauri, React, SQLite, Linux, Git", 214),
        section_header("Projects", 252),
        dot_row("crivo", "local-first study organizer", 278),
        dot_row("discord-tunnel", "Windows split-tunneling tool", 300),
        section_header("GitHub Stats", 338),
        dot_row("Repos", repos_val, 364, "stat_repos"),
        dot_row("Commits (1y)", commits_val, 386, "stat_commits"),
        dot_row("Stars", stars_val, 408, "stat_stars"),
        dot_row("Followers", followers_val, 430, "stat_followers"),
    ]

    swatch_rects = "\n".join(
        f'  <rect x="{405 + i * 32}" y="454" width="24" height="14" rx="3" fill="{color}" />'
        for i, color in enumerate(swatches)
    )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 496" width="980" height="496" role="img" aria-label="FilipeSix terminal profile">
  <style>
    .mono {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
    }}
    .win-title {{ font-size: 12.5px; fill: {title_fg}; }}
    .ascii {{ font-size: 13.5px; fill: {ascii_fg}; white-space: pre; }}
    .info {{ font-size: 14.5px; white-space: pre; }}
    .user {{ fill: {user_fg}; font-weight: 700; }}
    .key {{ fill: {key_fg}; font-weight: 600; }}
    .value {{ fill: {val_fg}; }}
    .cc {{ fill: {cc_fg}; }}
    .section {{ fill: {section_fg}; font-weight: 600; }}
  </style>

  <!-- Outer Window -->
  <rect x="0.5" y="0.5" width="979" height="495" rx="12" fill="{bg}" stroke="{border}" stroke-width="1" />

  <!-- Terminal Header Bar -->
  <path d="M12.5,0.5 H967.5 A12,12 0 0 1 979.5,12.5 V36 H0.5 V12.5 A12,12 0 0 1 12.5,0.5 Z" fill="{header_bg}" />
  <line x1="0.5" y1="36" x2="979.5" y2="36" stroke="{border}" stroke-width="1" />

  <!-- Subtle monochrome window controls -->
  <circle cx="22" cy="18.5" r="5" fill="{border}" />
  <circle cx="40" cy="18.5" r="5" fill="{border}" />
  <circle cx="58" cy="18.5" r="5" fill="{border}" />
  <text x="490" y="23" text-anchor="middle" class="mono win-title">filipe@github — zsh</text>

  <!-- Vertical subtle divider -->
  <line x1="382" y1="54" x2="382" y2="474" stroke="{border}" stroke-width="1" opacity="0.5" />

  <!-- Noir Detective Octocat ASCII Art -->
  <text class="mono ascii">
{ascii_tspans}
  </text>

  <!-- Neofetch Info Block -->
  <text class="mono info">
    {"".join(chr(10) + "    " + row for row in info_rows).strip()}
  </text>

  <!-- Terminal Color Swatches -->
{swatch_rects}
</svg>
"""


def fetch_github_stats(token: str, username: str) -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(first: 100, ownerAffiliations: OWNER) {
          totalCount
          nodes {
            stargazerCount
            isPrivate
          }
        }
        followers {
          totalCount
        }
        contributionsCollection {
          totalCommitContributions
          restrictedContributionsCount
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
    followers = data["followers"]["totalCount"]
    cc = data["contributionsCollection"]
    commits = cc["totalCommitContributions"] + cc["restrictedContributionsCount"]
    return {
        "public_repos": public_repos,
        "total_repos": total_repos,
        "commits": commits,
        "stars": stars,
        "followers": followers,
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
            "commits": 222,
            "stars": 1,
            "followers": 2,
        }

    (assets / "profile-dark.svg").write_text(build_svg("dark", stats), encoding="utf-8")
    (assets / "profile-light.svg").write_text(build_svg("light", stats), encoding="utf-8")
    print(f"Updated profile SVGs with stats: {stats}")


if __name__ == "__main__":
    main()
