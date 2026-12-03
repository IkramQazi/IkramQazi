"""Builds assets/header.svg: the profile banner (name plus an animated neural network).

Run: python assets/make_header.py
"""
import math
import random
from pathlib import Path

random.seed(7)
W, H = 1200, 420
INK, PAPER, MUTE, LINE, ACCENT = "#0a0a0a", "#ededea", "#7a7a75", "#ededea", "#ff5b1f"
SANS = "Inter, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"

# ---- Network on the right: points in a tilted ellipse, linked to near neighbours
CX, CY, RX, RY = 900, 236, 250, 132
pts = []
while len(pts) < 70:
    a = random.random() * math.tau
    r = math.sqrt(random.random()) * (0.45 + 0.55 * random.random())
    x, y = CX + math.cos(a) * RX * r, CY + math.sin(a) * RY * r
    if all(math.dist((x, y), p) > 26 for p in pts):
        pts.append((x, y))

edges = set()
for i, a in enumerate(pts):
    near = sorted(((math.dist(a, b), j) for j, b in enumerate(pts) if j != i))[:3]
    for d, j in near:
        if d < 95:
            edges.add((min(i, j), max(i, j)))
edges = sorted(edges)
adj = {i: [] for i in range(len(pts))}
for a, b in edges:
    adj[a].append(b)
    adj[b].append(a)


def walk(start, n):
    path, prev, cur = [start], None, start
    for _ in range(n):
        options = [k for k in adj[cur] if k != prev] or adj[cur]
        if not options:
            break
        prev, cur = cur, random.choice(options)
        path.append(cur)
    return path


out = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ikram Qazi, AI engineer and full-stack developer">',
    "<style>",
    f".label{{font-family:{MONO};font-size:13px;letter-spacing:2.4px;fill:{MUTE};text-transform:uppercase}}",
    f".name{{font-family:{SANS};font-weight:500;font-size:132px;letter-spacing:-7px;fill:{PAPER}}}",
    ".rise{opacity:0;animation:rise 1.4s cubic-bezier(.16,1,.3,1) forwards}",
    ".d1{animation-delay:.15s}.d2{animation-delay:.3s}.d3{animation-delay:.6s}",
    "@keyframes rise{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}",
    ".net{opacity:0;animation:fade 2s ease .4s forwards}",
    "@keyframes fade{to{opacity:1}}",
    ".pulse{animation:pulse 2.4s ease-in-out infinite}",
    "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}",
    "</style>",
    f'<rect width="{W}" height="{H}" rx="18" fill="{INK}"/>',
]

# Top row of small labels
out += [
    f'<text class="label rise" x="56" y="58">AI engineer &amp; full-stack developer</text>',
    f'<text class="label rise d1" x="560" y="58">Rawalpindi, PK</text>',
    f'<circle class="pulse" cx="{W - 188}" cy="53" r="4" fill="{ACCENT}"/>',
    f'<text class="label rise d1" x="{W - 56}" y="58" text-anchor="end">Open to work</text>',
    f'<line x1="56" y1="80" x2="{W - 56}" y2="80" stroke="{LINE}" stroke-opacity=".12"/>',
]

# Network
out.append('<g class="net">')
for a, b in edges:
    (x1, y1), (x2, y2) = pts[a], pts[b]
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{LINE}" stroke-opacity=".14" stroke-width="1"/>')
for i, (x, y) in enumerate(pts):
    r = 1.6 + random.random() * 1.8
    out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#bdbdb8" fill-opacity="{0.45 + random.random() * 0.4:.2f}"/>')
# Signals: orange dots travelling node to node along the links
for k in range(16):
    path = walk(random.randrange(len(pts)), 9)
    if len(path) < 3:
        continue
    d = "M" + " L".join(f"{pts[i][0]:.1f},{pts[i][1]:.1f}" for i in path)
    dur = 5 + random.random() * 6
    begin = -random.random() * dur
    out.append(
        f'<circle r="3.2" fill="{ACCENT}"><animateMotion dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite" path="{d}"/>'
        f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.92;1" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/></circle>'
    )
    out.append(
        f'<circle r="9" fill="{ACCENT}" fill-opacity=".18"><animateMotion dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite" path="{d}"/>'
        f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.92;1" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/></circle>'
    )
out.append("</g>")

# Name
out += [
    f'<text class="name rise d2" x="48" y="232">Ikram</text>',
    f'<text class="name rise d3" x="160" y="352">Qazi</text>',
    f'<line x1="56" y1="384" x2="{W - 56}" y2="384" stroke="{LINE}" stroke-opacity=".12"/>',
    "</svg>",
]

Path(__file__).with_name("header.svg").write_text("\n".join(out), encoding="utf-8")
print("wrote header.svg", len(edges), "links")
