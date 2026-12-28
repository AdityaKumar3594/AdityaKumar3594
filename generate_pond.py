#!/usr/bin/env python3
"""Koi Pond for GitHub Profile README.
Rule: 1 commit this year = 1 koi. Pond resets every Jan 1.
Visual cap: 60 koi drawn (text shows real count).
Local test: FORCE_KOI=17 python generate_pond.py
"""
import os, json, random, urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_USERNAME", "").strip()
TOKEN = os.environ.get("GH_TOKEN", "").strip()
FORCE_KOI = os.environ.get("FORCE_KOI")

def commits_this_year():
    if FORCE_KOI is not None:
        return int(FORCE_KOI)
    year = datetime.now(timezone.utc).year
    query = "query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){totalCommitContributions restrictedContributionsCount}}}"
    payload = json.dumps({"query": query, "variables": {
        "login": USERNAME,
        "from": f"{year}-01-01T00:00:00Z",
        "to": f"{year}-12-31T23:59:59Z"}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=payload,
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json",
                 "User-Agent": "koi-pond"})
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    c = data["data"]["user"]["contributionsCollection"]
    return c["totalCommitContributions"] + c["restrictedContributionsCount"]

COLORS = [("#f97316","#fff7ed"),("#ef4444","#ffffff"),("#ffffff","#f97316"),
          ("#1f2937","#f97316"),("#fb923c","#7c2d12"),("#f8fafc","#dc2626")]

def koi(x, y, scale, body, patch, dur, delay, golden=False):
    fill = "#facc15" if golden else body
    pf = "#fef08a" if golden else patch
    vals = f"{x:.0f},{y:.0f};{x+28:.0f},{y-10:.0f};{x+52:.0f},{y+4:.0f};{x+28:.0f},{y+14:.0f};{x:.0f},{y:.0f}"
    return (
      f'<g><animateTransform attributeName="transform" type="translate" values="{vals}" '
      f'dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
      f'<g transform="scale({scale:.2f})">'
      f'<animateTransform attributeName="transform" type="rotate" values="-6;6;-6" '
      f'dur="{dur/4:.1f}s" repeatCount="indefinite" additive="sum"/>'
      f'<path d="M-22,0 L-38,-11 Q-32,0 -38,11 Z" fill="{fill}" opacity="0.85"/>'
      f'<ellipse cx="0" cy="0" rx="26" ry="10" fill="{fill}"/>'
      f'<ellipse cx="6" cy="-2" rx="11" ry="6" fill="{pf}" opacity="0.9"/>'
      f'<ellipse cx="-10" cy="3" rx="7" ry="4" fill="{pf}" opacity="0.75"/>'
      f'<circle cx="17" cy="-3" r="2" fill="#111827"/>'
      f'<circle cx="17" cy="3" r="2" fill="#111827"/></g></g>')

def build_svg(count):
    year = datetime.now(timezone.utc).year
    rng = random.Random(year)
    drawn = min(count, 60)
    fish = []
    for i in range(drawn):
        body, patch = COLORS[i % len(COLORS)]
        fish.append(koi(rng.uniform(60,760), rng.uniform(55,245),
                        rng.uniform(0.65,1.05), body, patch,
                        rng.uniform(9,16), -rng.uniform(0,10),
                        golden=(i+1) % 10 == 0))
    lilies = "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#166534" opacity="0.75"/>'
        f'<circle cx="{x}" cy="{y}" r="{r*0.55:.0f}" fill="#22c55e" opacity="0.55"/>'
        for x,y,r in [(90,55,26),(735,60,30),(680,255,22),(120,258,20)])
    label = f"{count} koi · {count} commits in {year}"
    if count > drawn:
        label += f" · showing {drawn}"
    return (
      '<svg xmlns="http://www.w3.org/2000/svg" width="860" height="340" viewBox="0 0 860 340">'
      '<defs><linearGradient id="water" x1="0" y1="0" x2="1" y2="1">'
      '<stop offset="0" stop-color="#083344"/><stop offset="0.55" stop-color="#155e75"/>'
      '<stop offset="1" stop-color="#164e63"/></linearGradient></defs>'
      '<rect width="860" height="340" rx="24" fill="url(#water)"/>'
      + lilies + "".join(fish) +
      f'<text x="430" y="322" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" '
      f'font-size="17" fill="#ecfeff">{label}</text></svg>')

if __name__ == "__main__":
    n = commits_this_year()
    with open("pond.svg", "w", encoding="utf-8") as f:
        f.write(build_svg(n))
    print(f"Pond updated: {n} commits this year = {n} koi")
