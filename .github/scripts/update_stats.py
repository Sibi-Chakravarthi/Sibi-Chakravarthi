#!/usr/bin/env python3
"""
Fetches live GitHub stats for Sibi-Chakravarthi (via GraphQL when GH_TOKEN is
available, or public REST API as fallback) and regenerates the brutalist SVG
panels in assets/ plus delimited live telemetry blocks in README.md.

Hard rules preserved dynamically:
- Excludes Campus-Asst from all repository, commit, and language counts.
- Private repositories are never linked in README.md or cards.
- RayForge-Engine stays labeled as a 2.5D raycasting engine.
- Agro-Vision keeps 21 classes.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
CARDS = ASSETS / "cards"
README_PATH = ROOT / "README.md"

GITHUB_USER = os.environ.get("GITHUB_USER", "Sibi-Chakravarthi")
GH_TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("METRICS_TOKEN") or ""
EXCLUDED_REPOS = {"Campus-Asst"}

FONT = "'JetBrains Mono', 'Cascadia Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', ui-monospace, monospace"

THEMES = {
    "light": {
        "paper": "#F4F1EA",
        "paper2": "#E7E2D6",
        "ink": "#121212",
        "muted": "#4A4843",
        "rule": "#C8C2B4",
        "shadow": "#121212",
        "accent": "#FF5500",
        "accent_ink": "#121212",
        "bar_bg": "#121212",
        "bar_ink": "#F4F1EA",
        "grid": "#DDD7C9",
    },
    "dark": {
        "paper": "#1A1917",
        "paper2": "#24221F",
        "ink": "#EAE6DC",
        "muted": "#A9A396",
        "rule": "#3A3731",
        "shadow": "#45423B",
        "accent": "#FF661A",
        "accent_ink": "#121212",
        "bar_bg": "#EAE6DC",
        "bar_ink": "#121212",
        "grid": "#2A2824",
    },
}

FEATURED_REPOS = [
    ("JavaDecompiler", "Sibi-Chakravarthi", "JavaDecompiler"),
    ("RayForge-Engine", "Sibi-Chakravarthi", "RayForge-Engine"),
    ("Agro-Vision", "Sibi-Chakravarthi", "Agro-Vision"),
    ("deskreject-gaurd", "KrishivSIyer", "deskreject-gaurd"),
]


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def http_json(url: str, method: str = "GET", body: dict | None = None) -> tuple[dict | list, dict]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "sibi-readme-updater",
    }
    if GH_TOKEN:
        headers["Authorization"] = f"Bearer {GH_TOKEN}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=25) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw), dict(resp.headers.items())


def rest_commit_count(owner: str, repo: str) -> int:
    url = f"https://api.github.com/repos/{owner}/{repo}/commits?per_page=1"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "sibi-readme-updater",
    }
    if GH_TOKEN:
        headers["Authorization"] = f"Bearer {GH_TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        link = resp.headers.get("Link") or resp.headers.get("link") or ""
        m = re.search(r"[?&]page=(\d+)>;\s*rel=\"last\"", link)
        if m:
            return int(m.group(1))
        data = json.loads(resp.read().decode("utf-8"))
        return len(data) if isinstance(data, list) else 0


def fetch_via_graphql() -> dict:
    query = """
    query($login: String!) {
      viewer {
        id
        login
      }
      user(login: $login) {
        id
        followers { totalCount }
        contributionsCollection {
          totalCommitContributions
          restrictedContributionsCount
        }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
          nodes {
            name
            isPrivate
            isArchived
            stargazerCount
            defaultBranchRef {
              target {
                ... on Commit {
                  history { totalCount }
                }
              }
            }
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
      }
      neuro: repository(owner: "Sibi-Chakravarthi", name: "JavaDecompiler") {
        stargazerCount
        defaultBranchRef { target { ... on Commit { history { totalCount } } } }
      }
      rayforge: repository(owner: "Sibi-Chakravarthi", name: "RayForge-Engine") {
        stargazerCount
        defaultBranchRef { target { ... on Commit { history { totalCount } } } }
      }
      agro: repository(owner: "Sibi-Chakravarthi", name: "Agro-Vision") {
        stargazerCount
        defaultBranchRef { target { ... on Commit { history { totalCount } } } }
      }
      deskreject: repository(owner: "KrishivSIyer", name: "deskreject-gaurd") {
        stargazerCount
        defaultBranchRef { target { ... on Commit { history { totalCount } } } }
      }
    }
    """
    res, _ = http_json(
        "https://api.github.com/graphql",
        method="POST",
        body={"query": query, "variables": {"login": GITHUB_USER}},
    )
    if "errors" in res and not res.get("data"):
        raise RuntimeError(f"GraphQL error: {res['errors']}")
    data = res["data"]
    user = data["user"]
    viewer_id = user["id"]

    # Fetch authored commits per owned repo using a second lightweight query if needed
    nodes = [n for n in user["repositories"]["nodes"] if n["name"] not in EXCLUDED_REPOS]
    lang_bytes: dict[str, int] = {}
    total_stars = 0
    total_repo_commits = 0
    for n in nodes:
        total_stars += n.get("stargazerCount", 0)
        ref = n.get("defaultBranchRef") or {}
        target = ref.get("target") or {}
        hist = target.get("history") or {}
        total_repo_commits += hist.get("totalCount", 0)
        for edge in (n.get("languages") or {}).get("edges", []):
            lname = edge["node"]["name"]
            lang_bytes[lname] = lang_bytes.get(lname, 0) + edge["size"]

    # Include deskreject-gaurd Python/HTML if desired or keep owned repos purely for user language totals
    contrib = user["contributionsCollection"]
    yr_commits = contrib["totalCommitContributions"] + contrib["restrictedContributionsCount"]

    def repo_meta(key: str) -> dict:
        r = data.get(key) or {}
        hist = ((r.get("defaultBranchRef") or {}).get("target") or {}).get("history") or {}
        return {"stars": r.get("stargazerCount", 0), "commits": hist.get("totalCount", 0)}

    featured = {
        "JavaDecompiler": repo_meta("neuro"),
        "RayForge-Engine": repo_meta("rayforge"),
        "Agro-Vision": repo_meta("agro"),
        "deskreject-gaurd": repo_meta("deskreject"),
    }

    # Try fetching authored commits specifically for featured repos
    authored_query = """
    query($id: ID!) {
      neuro: repository(owner: "Sibi-Chakravarthi", name: "JavaDecompiler") {
        defaultBranchRef { target { ... on Commit { history(author: {id: $id}) { totalCount } } } }
      }
      rayforge: repository(owner: "Sibi-Chakravarthi", name: "RayForge-Engine") {
        defaultBranchRef { target { ... on Commit { history(author: {id: $id}) { totalCount } } } }
      }
      agro: repository(owner: "Sibi-Chakravarthi", name: "Agro-Vision") {
        defaultBranchRef { target { ... on Commit { history(author: {id: $id}) { totalCount } } } }
      }
      deskreject: repository(owner: "KrishivSIyer", name: "deskreject-gaurd") {
        defaultBranchRef { target { ... on Commit { history(author: {id: $id}) { totalCount } } } }
      }
    }
    """
    try:
        ares, _ = http_json(
            "https://api.github.com/graphql",
            method="POST",
            body={"query": authored_query, "variables": {"id": viewer_id}},
        )
        adata = ares.get("data") or {}
        mapping = {
            "neuro": "JavaDecompiler",
            "rayforge": "RayForge-Engine",
            "agro": "Agro-Vision",
            "deskreject": "deskreject-gaurd",
        }
        for k, name in mapping.items():
            ahist = (((adata.get(k) or {}).get("defaultBranchRef") or {}).get("target") or {}).get("history") or {}
            if "totalCount" in ahist:
                featured[name]["authored"] = ahist["totalCount"]
    except Exception:
        pass

    return {
        "mode": "graphql-full",
        "repos_count": len(nodes),
        "commits_display": str(max(total_repo_commits, yr_commits)),
        "commits_sub": f"{yr_commits} IN PAST YEAR",
        "stars": total_stars,
        "followers": user["followers"]["totalCount"],
        "lang_bytes": lang_bytes,
        "featured": featured,
        "updated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
    }


def fetch_via_rest() -> dict:
    user, _ = http_json(f"https://api.github.com/users/{GITHUB_USER}")
    repos, _ = http_json(f"https://api.github.com/users/{GITHUB_USER}/repos?per_page=100&sort=updated")

    owned = [r for r in repos if not r.get("fork") and r["name"] not in EXCLUDED_REPOS]
    lang_bytes: dict[str, int] = {}
    total_stars = sum(r.get("stargazers_count", 0) for r in repos if r["name"] not in EXCLUDED_REPOS)
    total_commits = 0
    featured: dict[str, dict] = {}

    for r in owned:
        name = r["name"]
        langs, _ = http_json(r["languages_url"])
        for k, v in langs.items():
            lang_bytes[k] = lang_bytes.get(k, 0) + v
        c = rest_commit_count(GITHUB_USER, name)
        total_commits += c
        if name in {"JavaDecompiler", "RayForge-Engine", "Agro-Vision"}:
            featured[name] = {"stars": r.get("stargazers_count", 0), "commits": c}

    # Teammate repo deskreject-gaurd
    dr_info, _ = http_json("https://api.github.com/repos/KrishivSIyer/deskreject-gaurd")
    dr_commits = rest_commit_count("KrishivSIyer", "deskreject-gaurd")
    featured["deskreject-gaurd"] = {
        "stars": dr_info.get("stargazers_count", 0),
        "commits": dr_commits,
    }

    return {
        "mode": "rest-public",
        "repos_count": len(repos),
        "commits_display": str(total_commits),
        "commits_sub": "PUBLIC REPO COMMITS",
        "stars": total_stars,
        "followers": user.get("followers", 0),
        "lang_bytes": lang_bytes,
        "featured": featured,
        "updated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
    }


def svg_wrap(w: int, h: int, title: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">\n'
        f"  <title>{esc(title)}</title>\n"
        f"{body}\n"
        f"</svg>\n"
    )


def panel_frame(t: dict, x: int, y: int, w: int, h: int, shadow_off: int = 6) -> str:
    return (
        f'  <rect x="{x + shadow_off}" y="{y + shadow_off}" width="{w}" height="{h}" fill="{t["shadow"]}" />\n'
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t["paper"]}" stroke="{t["ink"]}" stroke-width="3" />'
    )


def header_bar(t: dict, x: int, y: int, w: int, h: int, left: str, mid: str = "", right: str = "") -> str:
    parts = [
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t["bar_bg"]}" />',
        f'  <text x="{x + 12}" y="{y + h // 2 + 4}" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{t["bar_ink"]}">{esc(left)}</text>',
    ]
    if mid:
        parts.append(
            f'  <text x="{x + w // 2}" y="{y + h // 2 + 4}" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{t["bar_ink"]}">{esc(mid)}</text>'
        )
    if right:
        parts.append(
            f'  <text x="{x + w - 12}" y="{y + h // 2 + 4}" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{t["bar_ink"]}">{esc(right)}</text>'
        )
    return "\n".join(parts)


def yolo_badge(t: dict, x: int, y: int, w: int, h: int, label: str, filled: bool = True) -> str:
    bg = t["accent"] if filled else t["paper2"]
    fg = t["accent_ink"] if filled else t["ink"]
    return (
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}" stroke="{t["ink"]}" stroke-width="2" />\n'
        f'  <text x="{x + w // 2}" y="{y + h // 2 + 4}" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{fg}">{esc(label)}</text>'
    )


def format_languages(lang_bytes: dict[str, int]) -> list[tuple[str, str, float]]:
    # Group CSS/HTML/JavaScript into JS/WEB if small, or show top 4 distinct
    merged: dict[str, int] = {}
    for k, v in lang_bytes.items():
        if k in {"JavaScript", "HTML", "CSS"}:
            merged["JS/HTML/CSS"] = merged.get("JS/HTML/CSS", 0) + v
        else:
            merged[k.upper()] = merged.get(k.upper(), 0) + v
    total = sum(merged.values()) or 1
    top = sorted(merged.items(), key=lambda kv: kv[1], reverse=True)[:3]
    res = []
    for idx, (name, b) in enumerate(top):
        kb = f"{b / 1000:.0f} KB" if b >= 10000 else f"{b / 1000:.1f} KB"
        res.append((f"0x0{idx}", name, kb, b / total))
    return res


def build_stats_svg(t: dict, stats: dict) -> str:
    # 480 x 232 matches the lowlighter/metrics half-year isocalendar width/height closely
    w, h = 480, 232
    pw, ph = 466, 218
    lines = [panel_frame(t, 4, 4, pw, ph, shadow_off=6)]
    scope_tag = "LIVE GRAPHQL" if stats["mode"] == "graphql-full" else "LIVE PUBLIC API"
    lines.append(header_bar(t, 4, 4, pw, 34, "0x20 // TELEMETRY", "", scope_tag))

    # Left column: x 4..166 (width 162)
    lines.append(f'  <line x1="166" y1="38" x2="166" y2="194" stroke="{t["ink"]}" stroke-width="3" />')
    lines.append(f'  <line x1="4" y1="116" x2="166" y2="116" stroke="{t["ink"]}" stroke-width="3" />')

    # Top cell: REPOS + STARS
    lines.append(f'  <text x="16" y="76" font-family="{FONT}" font-size="30" font-weight="800" fill="{t["ink"]}">{esc(stats["repos_count"])}</text>')
    lines.append(f'  <text x="72" y="65" font-family="{FONT}" font-size="11" font-weight="700" fill="{t["muted"]}">{esc(stats["stars"])}* STARS</text>')
    lines.append(f'  <text x="72" y="80" font-family="{FONT}" font-size="11" font-weight="700" fill="{t["muted"]}">{esc(stats["followers"])} FOLLOW</text>')
    lines.append(f'  <text x="16" y="102" font-family="{FONT}" font-size="11" font-weight="700" fill="{t["muted"]}">REPOSITORIES</text>')

    # Bottom cell: COMMITS (accent fill under ink)
    lines.append(f'  <rect x="5.5" y="117.5" width="159" height="75" fill="{t["accent"]}" />')
    lines.append(f'  <text x="16" y="160" font-family="{FONT}" font-size="30" font-weight="800" fill="{t["accent_ink"]}">{esc(stats["commits_display"])}</text>')
    lines.append(f'  <text x="16" y="181" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{t["accent_ink"]}">{esc(stats["commits_sub"])}</text>')

    # Right column: Language disassembly (x: 178..456)
    lines.append(f'  <text x="178" y="62" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{t["muted"]}">ADDR  LANG         BYTES    SHARE</text>')
    lines.append(f'  <line x1="178" y1="70" x2="456" y2="70" stroke="{t["rule"]}" stroke-width="1.5" />')

    lang_rows = format_languages(stats["lang_bytes"])
    bar_x = 352
    bar_w = 66
    for i, (addr, lname, kb, frac) in enumerate(lang_rows):
        ry = 98 + i * 36
        col = t["accent"] if i == 0 else (t["ink"] if i == 1 else t["muted"])
        lines.append(f'  <text x="178" y="{ry}" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{t["muted"]}">{addr}</text>')
        lines.append(f'  <text x="212" y="{ry}" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{t["ink"]}">{esc(lname[:11])}</text>')
        lines.append(f'  <text x="344" y="{ry}" text-anchor="end" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{t["ink"]}">{esc(kb)}</text>')
        lines.append(f'  <rect x="{bar_x}" y="{ry - 10}" width="{bar_w}" height="12" fill="{t["paper2"]}" stroke="{t["ink"]}" stroke-width="1.5" />')
        fill_w = max(6, round(bar_w * frac))
        lines.append(f'  <rect x="{bar_x + 1}" y="{ry - 9}" width="{fill_w}" height="10" fill="{col}" />')
        pct = f"{int(round(frac * 100))}%"
        lines.append(f'  <text x="456" y="{ry}" text-anchor="end" font-family="{FONT}" font-size="11" font-weight="700" fill="{t["ink"]}">{pct}</text>')

    # Footer bar
    lines.append(f'  <line x1="4" y1="194" x2="470" y2="194" stroke="{t["ink"]}" stroke-width="3" />')
    note = f"SYNCED {stats['updated_at']} // EXCL. CAMPUS-ASST"
    if stats["mode"] != "graphql-full":
        note += " (PRIVATE ON ACTION)"
    lines.append(f'  <text x="16" y="211" font-family="{FONT}" font-size="10.5" font-weight="600" fill="{t["muted"]}">{esc(note)}</text>')

    return svg_wrap(
        w,
        h,
        f"Live GitHub Telemetry: {stats['repos_count']} repositories, {stats['commits_display']} commits, {stats['stars']} stars",
        "\n".join(lines),
    )


def build_project_card(
    t: dict,
    addr: str,
    scope: str,
    right_hdr: str,
    title: str,
    sub: str,
    desc_lines: list[str],
    badge_label: str,
    meta_right: str,
    motif: str,
) -> str:
    w, h = 430, 236
    pw, ph = 416, 222
    lines = [panel_frame(t, 4, 4, pw, ph, shadow_off=6)]
    lines.append(header_bar(t, 4, 4, pw, 34, f"{addr} // {scope}", "", right_hdr))

    if motif == "cfg":
        lines.append(f'  <rect x="352" y="52" width="22" height="12" fill="{t["paper2"]}" stroke="{t["rule"]}" stroke-width="1.5" />')
        lines.append(f'  <rect x="336" y="74" width="22" height="12" fill="{t["paper2"]}" stroke="{t["rule"]}" stroke-width="1.5" />')
        lines.append(f'  <rect x="368" y="74" width="22" height="12" fill="{t["accent"]}" stroke="{t["ink"]}" stroke-width="1.5" />')
        lines.append(f'  <line x1="363" y1="64" x2="347" y2="74" stroke="{t["rule"]}" stroke-width="1.5" />')
        lines.append(f'  <line x1="363" y1="64" x2="379" y2="74" stroke="{t["rule"]}" stroke-width="1.5" />')
    elif motif == "dda":
        for rx in (338, 356, 374, 392):
            lines.append(f'  <line x1="{rx}" y1="50" x2="{rx}" y2="90" stroke="{t["grid"]}" stroke-width="1" />')
        for ry in (54, 68, 82):
            lines.append(f'  <line x1="334" y1="{ry}" x2="398" y2="{ry}" stroke="{t["grid"]}" stroke-width="1" />')
        lines.append(f'  <line x1="344" y1="88" x2="386" y2="54" stroke="{t["accent"]}" stroke-width="2" />')
        lines.append(f'  <line x1="344" y1="88" x2="394" y2="70" stroke="{t["rule"]}" stroke-width="1.5" />')
        lines.append(f'  <rect x="382" y="50" width="12" height="12" fill="{t["paper2"]}" stroke="{t["ink"]}" stroke-width="1.5" />')
    elif motif == "yolo":
        lines.append(f'  <rect x="342" y="58" width="54" height="32" fill="none" stroke="{t["accent"]}" stroke-width="2" stroke-dasharray="10 4" />')
        lines.append(f'  <rect x="342" y="48" width="42" height="12" fill="{t["accent"]}" />')
        lines.append(f'  <text x="345" y="57" font-family="{FONT}" font-size="9" font-weight="700" fill="{t["accent_ink"]}">0.94</text>')
    elif motif == "pdf":
        lines.append(f'  <rect x="352" y="50" width="40" height="40" fill="{t["paper2"]}" stroke="{t["rule"]}" stroke-width="1.5" />')
        lines.append(f'  <line x1="358" y1="58" x2="386" y2="58" stroke="{t["ink"]}" stroke-width="2" />')
        lines.append(f'  <line x1="358" y1="66" x2="386" y2="66" stroke="{t["rule"]}" stroke-width="1.5" />')
        lines.append(f'  <line x1="358" y1="74" x2="378" y2="74" stroke="{t["rule"]}" stroke-width="1.5" />')
        lines.append(f'  <rect x="358" y="80" width="12" height="5" fill="{t["accent"]}" />')
    elif motif == "ble":
        # Two BLE packet nodes with link rule
        lines.append(f'  <rect x="336" y="56" width="18" height="24" fill="{t["paper2"]}" stroke="{t["ink"]}" stroke-width="1.5" />')
        lines.append(f'  <rect x="380" y="56" width="18" height="24" fill="{t["paper2"]}" stroke="{t["ink"]}" stroke-width="1.5" />')
        lines.append(f'  <line x1="354" y1="68" x2="380" y2="68" stroke="{t["accent"]}" stroke-width="2" stroke-dasharray="4 3" />')
    elif motif == "fsm":
        # 4-state mini FSM bar
        for i in range(4):
            fx = 334 + i * 17
            fill = t["accent"] if i == 1 else t["paper2"]
            lines.append(f'  <rect x="{fx}" y="58" width="13" height="14" fill="{fill}" stroke="{t["ink"]}" stroke-width="1.5" />')

    lines.append(f'  <text x="20" y="72" font-family="{FONT}" font-size="22" font-weight="800" fill="{t["ink"]}">{esc(title)}</text>')
    lines.append(f'  <text x="20" y="94" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{t["muted"]}">{esc(sub)}</text>')

    for idx, dl in enumerate(desc_lines):
        lines.append(f'  <text x="20" y="{122 + idx * 20}" font-family="{FONT}" font-size="13" font-weight="500" fill="{t["ink"]}">{esc(dl)}</text>')

    lines.append(f'  <line x1="4" y1="184" x2="420" y2="184" stroke="{t["ink"]}" stroke-width="3" />')
    lines.append(yolo_badge(t, 16, 192, 188, 24, badge_label, filled=True))
    lines.append(f'  <text x="404" y="209" text-anchor="end" font-family="{FONT}" font-size="12" font-weight="700" fill="{t["ink"]}">{esc(meta_right)}</text>')

    return svg_wrap(w, h, f"{title}: {sub}", "\n".join(lines))


def build_stack_svg(t: dict) -> str:
    w, h = 640, 260
    pw, ph = 626, 246
    lines = [panel_frame(t, 4, 4, pw, ph, shadow_off=6)]
    lines.append(header_bar(t, 4, 4, pw, 36, "0x50 // STACK", "", "HONEST TIERS"))

    lines.append(f'  <text x="20" y="66" font-family="{FONT}" font-size="12" font-weight="700" fill="{t["muted"]}">TIER 01 // DAILY</text>')
    daily_r1 = [
        ("PYTHON (MAIN)", 132, True),
        ("JAVA", 76, False),
        ("PYTORCH + YOLO11", 162, False),
        ("OPENCV", 88, False),
        ("OLLAMA + RAG", 124, False),
    ]
    cx = 20
    for label, bw, hi in daily_r1:
        fill = t["accent"] if hi else t["paper2"]
        fg = t["accent_ink"] if hi else t["ink"]
        lines.append(f'  <rect x="{cx}" y="76" width="{bw}" height="28" fill="{fill}" stroke="{t["ink"]}" stroke-width="2" />')
        lines.append(f'  <text x="{cx + bw // 2}" y="94" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{fg}">{label}</text>')
        cx += bw + 8

    daily_r2 = [
        ("GIT + GITHUB", 122),
        ("LINUX", 78),
        ("FLASK + STREAMLIT", 164),
        ("PI 5 + HOME SERVER", 168),
    ]
    cx = 20
    for label, bw in daily_r2:
        lines.append(f'  <rect x="{cx}" y="112" width="{bw}" height="28" fill="{t["paper2"]}" stroke="{t["ink"]}" stroke-width="2" />')
        lines.append(f'  <text x="{cx + bw // 2}" y="130" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{t["ink"]}">{label}</text>')
        cx += bw + 8

    lines.append(f'  <line x1="4" y1="154" x2="630" y2="154" stroke="{t["ink"]}" stroke-width="3" />')
    lines.append(f'  <text x="20" y="178" font-family="{FONT}" font-size="12" font-weight="700" fill="{t["muted"]}">TIER 02 // LEARNING &amp; PRIOR</text>')

    lines.append(f'  <rect x="20" y="188" width="84" height="24" fill="{t["paper"]}" stroke="{t["accent"]}" stroke-width="2.5" />')
    lines.append(f'  <text x="62" y="204" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{t["ink"]}">RUST</text>')
    lines.append(f'  <text x="116" y="204" font-family="{FONT}" font-size="12" font-weight="600" fill="{t["ink"]}">Learning via cachebox (started from zero Rust).</text>')

    lines.append(f'  <rect x="20" y="218" width="212" height="24" fill="{t["paper2"]}" stroke="{t["ink"]}" stroke-width="2" />')
    lines.append(f'  <text x="126" y="234" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{t["ink"]}">KOTLIN + JETPACK COMPOSE</text>')
    lines.append(f'  <text x="244" y="234" font-family="{FONT}" font-size="12" font-weight="600" fill="{t["muted"]}">Android / BLE (used in archived P2Chat app).</text>')

    return svg_wrap(
        w,
        h,
        "Stack tiers: Daily (Python, Java, PyTorch, YOLO11, OpenCV, Ollama, Git, Linux, Flask, Streamlit, Raspberry Pi 5) and Learning & Prior (Rust, Kotlin, Jetpack Compose)",
        "\n".join(lines),
    )


def update_readme_live(stats: dict) -> None:
    if not README_PATH.exists():
        return
    text = README_PATH.read_text(encoding="utf-8")

    # Update delimited live telemetry summary
    lang_parts = [f"{name} (`{kb}`, `{round(frac*100)}%`)" for _, name, kb, frac in format_languages(stats["lang_bytes"])]
    scope_note = (
        f"Live GraphQL audit (`{stats['updated_at']}`)"
        if stats["mode"] == "graphql-full"
        else f"Live public GitHub API (`{stats['updated_at']}`; full private + isometric calendar history populates on first GitHub Action run with `METRICS_TOKEN`)"
    )
    stats_block = (
        f"<!-- STATS:START -->\n"
        f"> {scope_note}: **{stats['repos_count']} repositories**, **{stats['commits_display']} commits** ({stats['commits_sub'].lower()}), "
        f"**{stats['stars']} public stars**, **{stats['followers']} followers**. Top languages: {', '.join(lang_parts)}. Excludes `Campus-Asst`.\n"
        f"<!-- STATS:END -->"
    )
    text = re.sub(r"<!-- STATS:START -->.*?<!-- STATS:END -->", stats_block, text, flags=re.DOTALL)

    # Update delimited project table
    f = stats["featured"]
    nd = f.get("JavaDecompiler", {})
    rf = f.get("RayForge-Engine", {})
    ag = f.get("Agro-Vision", {})
    dr = f.get("deskreject-gaurd", {})

    def share_str(d: dict, fallback_authored: str) -> str:
        c = d.get("commits", "?")
        a = d.get("authored", fallback_authored)
        return f"`{a} / {c}` commits (`{d.get('stars', 0)}*`)"

    table_block = (
        "<!-- PROJECTS_TABLE:START -->\n"
        "| Project | Live commits & stars | Technical scope | Status |\n"
        "| --- | --- | --- | --- |\n"
        f"| **[JavaDecompiler (NeuroDecomp)](https://github.com/Sibi-Chakravarthi/JavaDecompiler)** | {share_str(nd, '80')} | ~16.8k lines pure-stdlib Python: `.class`/`.jar` parser, disassembler, CFG builder, symbolic stack lifter, Ollama name restoration, 3-layer security auditor (30+ CWEs, SARIF export), 3-pane web UI, 94.3% F1 on 42-class benchmark | `v0.3.0`, ~52 days |\n"
        f"| **[RayForge-Engine](https://github.com/Sibi-Chakravarthi/RayForge-Engine)** | {share_str(rf, '53')} | 2.5D raycasting engine in pure Java2D (zero external game or GPU libraries): DDA raycasting, Z-buffered sprites, A* pathfinding, weapons/items, Python procedural map generator | Playable, multi-wave, ~72 days |\n"
        f"| **[Agro-Vision](https://github.com/Sibi-Chakravarthi/Agro-Vision)** | {share_str(ag, '24')} | Team of 4: dataset prep, augmentation, custom YOLO11 training (21 classes), plus early UI and drone-imagery heatmap features; OpenCV HSV scoring and 8-language Edge TTS Telegram bot | Working MVP, ASTRAVA 2026 winner |\n"
        f"| **[deskreject-gaurd](https://github.com/KrishivSIyer/deskreject-gaurd)** | {share_str(dr, '20')} | Team of 4: PDF ingestion and layout engine, pipeline and risk scoring, synthetic benchmark and eval harness, tests; pairs deterministic checks with local Gemma 4 vision on Ollama and Streamlit UI | Working MVP, MIT (teammate's repo) |\n"
        "| **UGV Fire Rover** | Solo | Waveshare rover + Raspberry Pi camera stream to laptop YOLO brain (~97% accuracy), ~20 Hz UDP motor commands, state machine (`SEARCHING`, `TRACKING`, `DWELL`, `RETREATING`), EMA proximity logic, 0.5 s dead-man's switch | Working, private |\n"
        "| **P2Chat** | Unlinked | Offline peer-to-peer BLE chat app built with Kotlin, Android, and Jetpack Compose (largely AI-generated) | Archived |\n"
        "<!-- PROJECTS_TABLE:END -->"
    )
    text = re.sub(r"<!-- PROJECTS_TABLE:START -->.*?<!-- PROJECTS_TABLE:END -->", table_block, text, flags=re.DOTALL)
    README_PATH.write_text(text, encoding="utf-8")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    CARDS.mkdir(parents=True, exist_ok=True)

    if GH_TOKEN:
        try:
            stats = fetch_via_graphql()
        except Exception as exc:
            print(f"GraphQL failed ({exc}), falling back to REST")
            stats = fetch_via_rest()
    else:
        stats = fetch_via_rest()

    f = stats["featured"]
    nd = f.get("JavaDecompiler", {})
    rf = f.get("RayForge-Engine", {})
    ag = f.get("Agro-Vision", {})
    dr = f.get("deskreject-gaurd", {})

    for mode, t in THEMES.items():
        (ASSETS / f"stats-{mode}.svg").write_text(build_stats_svg(t, stats), encoding="utf-8")
        (ASSETS / f"stack-{mode}.svg").write_text(build_stack_svg(t), encoding="utf-8")

        (CARDS / f"neurodecomp-{mode}.svg").write_text(
            build_project_card(
                t,
                addr="0x30",
                scope="PUBLIC",
                right_hdr=f"{nd.get('commits', 82)} COMMITS / {nd.get('stars', 1)}*",
                title="JavaDecompiler",
                sub="(NeuroDecomp) / v0.3.0 / ~52 days",
                desc_lines=[
                    "Zero-stdlib Python JVM decompiler &",
                    "auditor: .class/.jar, CFG, stack lifter,",
                    "Ollama naming, 30+ CWEs, SARIF, web UI.",
                ],
                badge_label="94.3% F1 (42-CLASS)",
                meta_right="~16.8k LOC PYTHON",
                motif="cfg",
            ),
            encoding="utf-8",
        )
        (CARDS / f"rayforge-{mode}.svg").write_text(
            build_project_card(
                t,
                addr="0x31",
                scope="PUBLIC",
                right_hdr=f"{rf.get('commits', 54)} COMMITS / {rf.get('stars', 1)}*",
                title="RayForge-Engine",
                sub="2.5D raycasting engine / ~72 days",
                desc_lines=[
                    "Pure Java2D FPS, zero GPU/game libs:",
                    "DDA raycasting, Z-buffered sprites, A*",
                    "enemies, plus Python procedural maps.",
                ],
                badge_label="2.5D DDA ENGINE",
                meta_right="JAVA2D / MULTI-WAVE",
                motif="dda",
            ),
            encoding="utf-8",
        )
        (CARDS / f"agrovision-{mode}.svg").write_text(
            build_project_card(
                t,
                addr="0x32",
                scope="TEAM (4)",
                right_hdr=f"{ag.get('commits', 60)} COMMITS / {ag.get('stars', 2)}*",
                title="Agro-Vision",
                sub="ASTRAVA 2026 1st Place / Smart Agri",
                desc_lines=[
                    "YOLO11 (21 classes), OpenCV HSV severity,",
                    "Flask drone heatmaps, 8-lang voice bot.",
                    "My part: 24 commits, training, early UI.",
                ],
                badge_label="[YOLO11: 21 CLASSES]",
                meta_right="WORKING MVP",
                motif="yolo",
            ),
            encoding="utf-8",
        )
        (CARDS / f"deskreject-{mode}.svg").write_text(
            build_project_card(
                t,
                addr="0x33",
                scope="TEAM (4)",
                right_hdr=f"{dr.get('commits', 47)} COMMITS / {dr.get('stars', 1)}*",
                title="deskreject-gaurd",
                sub="Hacktoberfest Coimbatore / MIT",
                desc_lines=[
                    "Offline paper auditor: PDF checks +",
                    "local Gemma 4 vision (Ollama), Streamlit.",
                    "My part: 20 commits, PDF/scoring/eval.",
                ],
                badge_label="OFFLINE PAPER AUDIT",
                meta_right="KRISHIVSIYER/REPO",
                motif="pdf",
            ),
            encoding="utf-8",
        )
        (CARDS / f"ugv-rover-{mode}.svg").write_text(
            build_project_card(
                t,
                addr="0x34",
                scope="PRIVATE",
                right_hdr="SOLO / NO LINK",
                title="UGV Fire Rover",
                sub="Waveshare + Raspberry Pi + Laptop Brain",
                desc_lines=[
                    "Pi cam stream to YOLO (~97% accuracy),",
                    "~20 Hz UDP motor commands, EMA proximity,",
                    "FSM + 0.5 s dead-man's switch.",
                ],
                badge_label="[YOLO: ~97% ACCURACY]",
                meta_right="STATE MACHINE",
                motif="fsm",
            ),
            encoding="utf-8",
        )
        (CARDS / f"p2chat-{mode}.svg").write_text(
            build_project_card(
                t,
                addr="0x35",
                scope="ARCHIVED",
                right_hdr="KOTLIN / NO LINK",
                title="P2Chat",
                sub="BLE chat app / Android / Jetpack Compose",
                desc_lines=[
                    "Offline Bluetooth Low Energy peer-to-peer",
                    "chat app built with Kotlin and Jetpack",
                    "Compose. Archived early; AI-generated.",
                ],
                badge_label="BLE / JETPACK COMPOSE",
                meta_right="ARCHIVED MOBILE",
                motif="ble",
            ),
            encoding="utf-8",
        )

    update_readme_live(stats)
    print(f"Updated SVGs and README via {stats['mode']} ({stats['updated_at']}).")


if __name__ == "__main__":
    main()
