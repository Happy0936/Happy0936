"""Recolor the language pie of the 3D contribution graph to the portfolio palette."""
import re, sys

PALETTE = ["#00e5ff", "#7c5cff", "#ff4ecd", "#4fa8ff", "#b39dff", "#2bd4c4"]
OTHER = "#3a3d5c"

path = sys.argv[1]
svg = open(path).read()
seen = []
for c in re.findall(r'fill="(#[0-9a-fA-F]{6})"', svg):
    if c.lower() not in seen:
        seen.append(c.lower())
mapping, i = {}, 0
for c in seen:
    if c in PALETTE or c == OTHER:
        continue
    if c == "#444444":
        mapping[c] = OTHER
    else:
        mapping[c] = PALETTE[i % len(PALETTE)]
        i += 1
for old, new in mapping.items():
    svg = re.sub(re.escape(old), new, svg, flags=re.I)
open(path, "w").write(svg)
print(mapping)
