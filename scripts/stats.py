"""Builds dist/stats.svg: contributions, streaks and a weekly activity line,
styled like assets/header.svg. Run daily by .github/workflows/profile.yml.

Needs GITHUB_TOKEN in the environment. Run locally: GITHUB_TOKEN=... python scripts/stats.py
"""
import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "IkramQazi")
TOKEN = os.environ["GITHUB_TOKEN"]
W, H = 1200, 320
INK, PAPER, MUTE, DIM, ACCENT = "#0a0a0a", "#ededea", "#7a7a75", "#3a3a37", "#ff5b1f"
SANS = "Inter, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"


def gql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        body = json.load(r)
    if "errors" in body:
        raise SystemExit(body["errors"])
    return body["data"]


CAL = """query($u:String!,$from:DateTime!,$to:DateTime!){user(login:$u){
  contributionsCollection(from:$from,to:$to){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""

user = gql("query($u:String!){user(login:$u){createdAt repositories(ownerAffiliations:OWNER){totalCount}}}", u=USER)["user"]
today = dt.datetime.now(dt.timezone.utc).date()
start = dt.date.fromisoformat(user["createdAt"][:10])

# Every day since the account opened, one year per request.
days = {}
year_total = 0
cursor = start
while cursor <= today:
    end = min(cursor + dt.timedelta(days=364), today)
    cal = gql(CAL, u=USER, **{"from": f"{cursor}T00:00:00Z", "to": f"{end}T23:59:59Z"})
    cal = cal["user"]["contributionsCollection"]["contributionCalendar"]
    for w in cal["weeks"]:
        for d in w["contributionDays"]:
            days[d["date"]] = d["contributionCount"]
    cursor = end + dt.timedelta(days=1)

ordered = sorted(days.items())
all_time = sum(c for _, c in ordered)
last_year = [(d, c) for d, c in ordered if dt.date.fromisoformat(d) > today - dt.timedelta(days=365)]
year_total = sum(c for _, c in last_year)
active_days = sum(1 for _, c in last_year if c)

# Streaks
longest = run = 0
for _, c in ordered:
    run = run + 1 if c else 0
    longest = max(longest, run)
current = 0
for i, (d, c) in enumerate(reversed(ordered)):
    if c:
        current += 1
    elif i == 0:
        continue  # today may not have a contribution yet
    else:
        break

# Weekly totals for the line (last 52 weeks)
weeks = []
for i in range(0, len(last_year), 7):
    weeks.append(sum(c for _, c in last_year[i : i + 7]))
weeks = weeks[-52:]

# ---- Draw ------------------------------------------------------------------
stats = [
    (f"{year_total:,}", "Contributions", "Last 12 months"),
    (str(current), "Current streak", "Days"),
    (str(longest), "Longest streak", "Days"),
    (str(active_days), "Active days", "Last 12 months"),
    (f"{all_time:,}", "All time", "Contributions"),
]
out = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{year_total} contributions in the last year, current streak {current} days, longest streak {longest} days">',
    "<style>",
    f".label{{font-family:{MONO};font-size:12px;letter-spacing:2.2px;fill:{MUTE};text-transform:uppercase}}",
    f".num{{font-family:{SANS};font-weight:500;font-size:54px;letter-spacing:-2.5px;fill:{PAPER}}}",
    ".rise{opacity:0;animation:rise 1.2s cubic-bezier(.16,1,.3,1) forwards}",
    "@keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}",
    ".draw{stroke-dasharray:3000;stroke-dashoffset:3000;animation:draw 3s cubic-bezier(.65,0,.35,1) .4s forwards}",
    "@keyframes draw{to{stroke-dashoffset:0}}",
    ".area{opacity:0;animation:fade 2s ease 1.6s forwards}@keyframes fade{to{opacity:1}}",
    "</style>",
    f'<rect width="{W}" height="{H}" rx="18" fill="{INK}"/>',
    f'<text class="label" x="56" y="52">Activity</text>',
    f'<text class="label" x="{W - 56}" y="52" text-anchor="end">Updated {today:%b} {today.day}, {today.year}</text>',
    f'<line x1="56" y1="72" x2="{W - 56}" y2="72" stroke="{PAPER}" stroke-opacity=".12"/>',
]
col = (W - 112) / len(stats)
for i, (n, label, sub) in enumerate(stats):
    x = 56 + col * i
    color = f' style="fill:{ACCENT}"' if i == 1 and current else ""
    out.append(f'<g class="rise" style="animation-delay:{0.08 * i:.2f}s">')
    out.append(f'<text class="num" x="{x:.0f}" y="140"{color}>{n}</text>')
    out.append(f'<text class="label" x="{x:.0f}" y="170">{label}</text>')
    out.append(f'<text class="label" x="{x:.0f}" y="188" style="fill:#4a4a46">{sub}</text>')
    out.append("</g>")

# Weekly line along the bottom
if weeks:
    top, bottom, left, right = 214, 282, 56, W - 56
    peak = max(weeks) or 1
    step = (right - left) / max(1, len(weeks) - 1)
    pts = [(left + i * step, bottom - (v / peak) * (bottom - top)) for i, v in enumerate(weeks)]
    line = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = line + f" L{right:.1f},{bottom} L{left:.1f},{bottom} Z"
    out += [
        '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{ACCENT}" stop-opacity=".28"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient></defs>',
        f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="{DIM}"/>',
        f'<path class="area" d="{area}" fill="url(#g)"/>',
        f'<path class="draw" d="{line}" fill="none" stroke="{ACCENT}" stroke-width="1.6" stroke-linejoin="round"/>',
        f'<text class="label" x="{left}" y="304">52 weeks</text>',
        f'<text class="label" x="{right}" y="304" text-anchor="end">Peak {peak} a week</text>',
    ]
out.append("</svg>")

dest = Path("dist")
dest.mkdir(exist_ok=True)
(dest / "stats.svg").write_text("\n".join(out), encoding="utf-8")
print(f"stats.svg: {year_total} last year, {all_time} all time, streak {current}/{longest}, {active_days} active days")
