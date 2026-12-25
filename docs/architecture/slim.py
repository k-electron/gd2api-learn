"""Drop the embedded fonts that these English diagrams never use: python slim.py in.svg out.svg"""

import re
import sys

LATIN = "unicode-range: U+0000-00FF"

svg = open(sys.argv[1], encoding="utf-8").read()
svg = re.sub(r"@font-face\s*{[^}]*}\s*", lambda m: m[0] if LATIN in m[0] else "", svg)
assert LATIN in svg, "the Latin font is missing: Archify's SVG format has changed"
open(sys.argv[2], "w", encoding="utf-8").write(svg.rstrip() + "\n")
