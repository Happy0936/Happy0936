"""Build assets/stats.svg (repos, stars, followers, top languages) from the GitHub REST API.

Runs in the profile workflow with GITHUB_TOKEN; only public data is used.
"""
import json, os, sys, urllib.request
from collections import Counter

USER = os.environ.get("USERNAME", "Happy0936")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/stats.svg"


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


user = get(f"https://api.github.com/users/{USER}")
repos, page = [], 1
while True:
    batch = get(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}")
    repos += batch
    if len(batch) < 100:
        break
    page += 1
own = [r for r in repos if not r["fork"] and not r["private"] and r["name"].lower() != USER.lower()]
stars = sum(r["stargazers_count"] for r in own)
forks = sum(r["forks_count"] for r in own)
langs = Counter()
for r in own:
    for k, v in get(r["languages_url"]).items():
        langs[k] += v
total = sum(langs.values()) or 1
top = langs.most_common(6)

COLORS = ["#00e5ff", "#7c5cff", "#ff4ecd", "#ffb547", "#2bff88", "#5cc8ff"]
INK, MUTE, BG = "#eef0ff", "#a3a8c8", "#05060f"
FONT = "'Segoe UI', Ubuntu, 'Helvetica Neue', Helvetica, Arial, sans-serif"
W, H = 1200, 250

tiles = [("Public repos", len(own)), ("Stars earned", stars), ("Languages used", len(langs)), ("Followers", user["followers"])]
body = ""
for i, (label, val) in enumerate(tiles):
    x, y = 30 + (i % 2) * 250, 30 + (i // 2) * 100
    body += (f'<g transform="translate({x},{y})"><rect width="230" height="88" rx="16" fill="#fff" fill-opacity=".04" stroke="url(#edge)"/>'
             f'<text x="20" y="48" font-size="34" font-weight="800" fill="url(#grad)">{val}</text>'
             f'<text x="20" y="72" font-size="14" fill="{MUTE}">{label}</text></g>')

bx, bw = 570, 600
body += f'<text x="{bx}" y="56" font-size="18" font-weight="700" fill="{INK}">Most used languages</text>'
x = bx
top_sum = sum(v for _, v in top) or 1
body += '<g clip-path="url(#bar)">'
for i, (name, v) in enumerate(top):
    w = bw * v / top_sum
    body += f'<rect x="{x:.1f}" y="76" width="{max(w, 2):.1f}" height="14" fill="{COLORS[i]}"/>'
    x += w
body += '</g>'
for i, (name, v) in enumerate(top):
    lx, ly = bx + (i % 3) * 200, 130 + (i // 3) * 40
    body += (f'<circle cx="{lx + 7}" cy="{ly - 5}" r="6" fill="{COLORS[i]}"/>'
             f'<text x="{lx + 22}" y="{ly}" font-size="15" fill="{INK}">{name}</text>'
             f'<text x="{lx + 22}" y="{ly + 18}" font-size="13" fill="{MUTE}">{100 * v / total:.1f}%</text>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">
<defs>
<linearGradient id="grad" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#00e5ff"/><stop offset=".45" stop-color="#7c5cff"/><stop offset="1" stop-color="#ff4ecd"/></linearGradient>
<linearGradient id="cardbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c5cff" stop-opacity=".16"/><stop offset=".6" stop-color="#0b0d1d" stop-opacity="0"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset=".45" stop-color="#fff" stop-opacity=".04"/><stop offset="1" stop-color="#7c5cff" stop-opacity=".35"/></linearGradient>
<clipPath id="bar"><rect x="570" y="76" width="600" height="14" rx="7"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="22" fill="{BG}"/><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="22" fill="url(#cardbg)" stroke="url(#edge)"/>
{body}
</svg>
'''
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
open(OUT, "w").write(svg)
print(f"wrote {OUT}: {len(own)} repos, {stars} stars, top={top}")
