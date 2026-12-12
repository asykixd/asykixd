"""Render the static profile cards in assets/ (hero, project cards) for both themes.

Usage: [GITHUB_TOKEN=...] python3 .github/scripts/cards.py [login]
Versions come from each project's latest non-prerelease GitHub release, so the cards follow new releases.
The activity card is rendered separately by stats.py. Both share the look defined in tui.py.
"""
import json
import os
import sys
import urllib.error
import urllib.request

from tui import CH, THEMES, kv, window

LOGIN = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GITHUB_REPOSITORY_OWNER", "asykixd")
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets")
REPOS = {"evelin": "Evelin", "uroboros": "uroboros"}

# 5x7 pixel glyphs for the hero logo
GLYPHS = {
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "y": [".....", ".....", "#...#", "#...#", ".####", "....#", ".###."],
    "k": ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
}


def parse_release(data):
    """(tag, YYYY-MM-DD) from a GitHub `releases/latest` payload."""
    return data["tag_name"], data["published_at"][:10]


def newest(releases):
    """Name and release of the most recently published project; tags tie-break so the pick is stable."""
    return max(releases.items(), key=lambda kv: (kv[1][1], kv[1][0]))


def fetch_releases():
    headers = {"Accept": "application/vnd.github+json"}
    # Public repos work without a token, but CI's token avoids the 60 req/h anonymous limit.
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"bearer {os.environ['GITHUB_TOKEN']}"
    out = {}
    for name, repo in REPOS.items():
        req = urllib.request.Request(f"https://api.github.com/repos/{LOGIN}/{repo}/releases/latest", headers=headers)
        try:
            with urllib.request.urlopen(req) as r:
                out[name] = parse_release(json.load(r))
        except urllib.error.HTTPError as e:
            sys.exit(f"{LOGIN}/{repo}: latest release unavailable ({e.code} {e.reason})")
    return out


def prompt(t, x, y, cmd, delay=0.0, cursor=False):
    cur = (f'<rect x="{x + (len(cmd) + 2) * CH:.1f}" y="{y - 11}" width="{CH:.1f}" height="14" fill="{t["accent"]}" '
           f'class="blink"/>') if cursor else ""
    return (f'<g class="on" style="animation-delay:{delay:.2f}s"><text x="{x}" y="{y}" class="acc">$</text>'
            f'<text x="{x + 2 * CH:.1f}" y="{y}" class="fg">{cmd}</text>{cur}</g>')


# ---------------------------------------------------------------- hero

def hero(t, rel):
    px, gap = 7, 1
    logo = []
    for li, ch in enumerate("asykixd"):
        for r, row in enumerate(GLYPHS[ch]):
            for c, on in enumerate(row):
                if on == "#":
                    x = 40 + li * 6 * (px + gap) + c * (px + gap)
                    y = 78 + r * (px + gap)
                    logo.append(f'<rect x="{x}" y="{y}" width="{px}" height="{px}" fill="{t["accent"]}"/>')
    swatches = "".join(f'<rect x="{40 + i * 22}" y="{168}" width="20" height="10" fill="{c}"/>'
                       for i, c in enumerate((t["fg"], t["muted"], t["dim"], t["accent"], t["warn"], "#79c0ff",
                                              "#d2a8ff", "#ff7b72")))
    name, (tag, _) = newest(rel)
    rows = [
        ("role", "software engineer"),
        ("focus", "systems · dev tooling · desktop"),
        ("langs", "rust  python  typescript  swift  c"),
        ("tools", "electron  react  docker  linux  adb"),
        ("projects", "evelin · uroboros · spectrum"),
        ("platforms", "macos · windows · linux"),
    ]
    body = [
        "  " + prompt(t, 30, 50, "neofetch"),
        f'  <g class="on" style="animation-delay:.25s"><g transform="translate(82 46) scale(.6)">{"".join(logo)}</g><g transform="translate(76 -13)">{swatches}</g></g>',
        f'  <line x1="420" y1="34" x2="420" y2="190" stroke="{t["border"]}" stroke-dasharray="2 3"/>',
        f'  <g class="on" style="animation-delay:.3s"><text x="444" y="56" class="acc">asykixd<tspan fill="{t["dim"]}">'
        f'@</tspan>github</text><text x="444" y="72" class="dim">{"─" * 18}</text></g>',
        "  " + kv(444, 96, rows, kw=80, delay=.35),
        "  " + prompt(t, 30, 218, "", delay=.9, cursor=True),
    ]
    return window(t, 840, 240, "asykixd — software engineer: systems programming, developer tooling, desktop "
                  f"applications. Rust, Python, TypeScript, C. Latest release: {REPOS[name]} {tag}",
                  "asykixd@github: ~", "zsh", "\n".join(body))


# ---------------------------------------------------------------- projects

def project(t, num, name, version, url, cmd, rows, right, aria, extra_css=""):
    body = [
        "  " + prompt(t, 30, 50, cmd),
        "  " + kv(30, 78, rows, kw=84, delay=.2),
        f'  <line x1="492" y1="17" x2="492" y2="{258 - 34.5}" stroke="{t["border"]}"/>',
        right,
    ]
    return window(t, 840, 258, aria, f"{num} · {name}", f"{version} · stable", "\n".join(body), extra_css,
                  status=(name, f"release {version}", url))


def text(x, y, value, cls="fg", end=False):
    anchor = ' text-anchor="end"' if end else ""
    return f'<text x="{x}" y="{y}" class="{cls}"{anchor}>{value}</text>'


def header(title, status):
    return [text(516, 50, title, "mu"), text(804, 50, status, "acc", end=True)]


def command(y, value):
    return text(516, y, "&gt;", "acc") + text(534, y, value)


def evelin(t, rel):
    t = dict(t, accent=t["evelin"])
    out = header("device farm", "6/8 online")
    for i in range(8):
        x, y = 516 + 156 * (i // 4), 78 + 19 * (i % 4)
        online = i not in (2, 5)
        out.append(text(x, y, f"dev{i + 1:02}", "fg" if online else "dim"))
        out.append(text(x + 61, y, "online" if online else "offline", "acc" if online else "dim"))
    out.extend([command(173, "tap 540,1210"), text(534, 192, "sent to 6 devices", "mu"),
                text(804, 192, "4 ms", "acc", end=True)])
    return project(
        t, "01", "evelin", rel["evelin"][0], "github.com/asykixd/Evelin", "evelin --help",
        [("name", "android device farm control panel"),
         ("about", "mirror and drive dozens of usb phones"),
         ("", "from one window. no root required."),
         ("features", "live screens · input broadcast · proxies"),
         ("", "text-aware scenarios · batch adb"),
         ("platform", "macos · windows"),
         ("stack", "electron react typescript scrcpy")],
        "  " + "".join(out),
        f"Evelin {rel['evelin'][0]} — desktop control panel for Android device farms. Electron, React, TypeScript, ADB, "
        "scrcpy.")


def uroboros(t, rel):
    t = dict(t, accent=t["uroboros"])
    version = rel["uroboros"][0].lstrip("v")
    out = header("saved messages", "online")
    out.extend([command(78, ".dlm notes"), text(534, 97, "scan passed · no permissions", "mu"),
                text(534, 116, "notes 1.0 installed · 4 commands", "acc"), command(173, ".update"),
                text(534, 192, f"uroboros {version} is up to date", "mu")])
    return project(
        t, "02", "uroboros", rel["uroboros"][0], "github.com/asykixd/uroboros", "uroboros --help",
        [("name", "modular telegram userbot"),
         ("about", "one-command modules, inline forms,"),
         ("", "code scan before install, rollback"),
         ("runtime", "python 3.10+ · telethon"),
         ("install", "pypi · docker · termux"),
         ("compat", "hikka and ftg modules"),
         ("license", "agpl-3.0")],
        "  " + "".join(out),
        f"Uroboros {rel['uroboros'][0]} — modular Telegram userbot on Python and Telethon. PyPI, Docker. AGPL-3.0.")


CARDS = {"hero": hero, "evelin": evelin, "uroboros": uroboros}

if __name__ == "__main__":
    releases = fetch_releases()
    for name, fn in CARDS.items():
        for theme, t in THEMES.items():
            with open(os.path.join(OUT, f"{name}-{theme}.svg"), "w", encoding="utf-8") as f:
                f.write(fn(t, releases))
