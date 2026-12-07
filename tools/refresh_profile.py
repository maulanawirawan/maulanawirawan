"""Keep the profile README alive without manual edits.

Runs from .github/workflows/refresh-dashboard.yml (GH_TOKEN = GITHUB_TOKEN) and
rewrites three things from the GitHub API:

  assets/pulse-{dark,light}.svg   latest upstream merge, PRs in review, and a
                                  52-week sparkline of merged PRs
  <!--oss:start--> ... <!--oss:end-->     merged PRs per upstream project
  <!--work:start--> ... <!--work:end-->   selected projects, with their live
                                          link and how recently they shipped

Nothing is written when the API returns nothing, so a bad run never blanks
the page.
"""
import datetime as dt
import hashlib
import json
import os
import re
import urllib.parse
import urllib.request
from collections import Counter
from xml.sax.saxutils import escape

USER = "maulanawirawan"
README = "README.md"
SHOW = 6
WEEKS = 52
NOW = dt.datetime.now(dt.timezone.utc)

# Selected work. The blurb is mine; the live link and activity come from the API.
WORK = [
    ("secai", "Agentic security scanner. Rust core, MCP server, and an evidence ladder that keeps unproven findings out of the report."),
    ("nightwire", "A rain-soaked city of hosts you can fly through, in one 49 KB WebGL2 file."),
    ("sootsayer", "Wildfire-haze outlook for Indonesia's community clinics, on a 3D globe. Rust/WebAssembly."),
    ("minetwin", "Digital-twin dashboard for coal mining, on simulated data."),
]

THEMES = {
    "dark": dict(fg="#e6edf3", muted="#8b949e", line="#30363d", accent="#d4b06a", area="#d4b06a"),
    "light": dict(fg="#1f2328", muted="#59636e", line="#d0d7de", accent="#9a7434", area="#9a7434"),
}
SANS = "'Inter','SF Pro Text','Segoe UI',Helvetica,Arial,sans-serif"


def get(path):
    req = urllib.request.Request(
        "https://api.github.com/" + path,
        headers={
            "Authorization": "Bearer " + os.environ["GH_TOKEN"],
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def search(query):
    items, page = [], 1
    while True:
        data = get("search/issues?" + urllib.parse.urlencode({"q": query, "per_page": 100, "page": page}))
        items += data["items"]
        if len(data["items"]) < 100 or len(items) >= 1000:
            return items, data["total_count"]
        page += 1


def parse(ts):
    return dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))


def merged_at(item):
    return parse((item.get("pull_request") or {}).get("merged_at") or item["closed_at"])


def repo_of(item):
    return item["repository_url"].split("/repos/", 1)[1]


def ago(when):
    days = (NOW - when).days
    if days < 1:
        return "today"
    if days < 7:
        return "this week"
    if days < 31:
        return "this month"
    if days < 365:
        return when.strftime("%b %Y")
    return when.strftime("%Y")


# ---------------------------------------------------------------- pulse SVG --

def sparkline(merged):
    start = NOW - dt.timedelta(weeks=WEEKS)
    bins = [0] * WEEKS
    for item in merged:
        t = merged_at(item)
        if t >= start:
            bins[min(WEEKS - 1, int((t - start).days // 7))] += 1
    return bins


def pulse_svg(theme, latest, total, in_review, bins):
    c = THEMES[theme]
    title = latest["title"].strip()
    title = re.sub(r"^(Add|Added)\s+", "", title)
    if len(title) > 62:
        title = title[:61].rstrip() + "…"
    when = merged_at(latest)
    meta = f"{repo_of(latest)} #{latest['number']}  ·  {when.day} {when.strftime('%b %Y')}"

    # sparkline geometry
    x0, x1, y0, y1 = 760.0, 1200.0, 104.0, 52.0
    peak = max(bins) or 1
    step = (x1 - x0) / (len(bins) - 1)
    pts = [(x0 + i * step, y0 - (v / peak) * (y0 - y1)) for i, v in enumerate(bins)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"M{x0:.1f},{y0:.1f} L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f" L{x1:.1f},{y0:.1f} Z"
    lx, ly = pts[-1]
    year = sum(bins)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="150" viewBox="0 0 1200 150" role="img" aria-labelledby="t d">
  <title id="t">Open-source pulse</title>
  <desc id="d">Latest merge: {escape(latest['title'])} in {escape(repo_of(latest))}. {total} pull requests merged upstream, {in_review} in review, {year} in the last 12 months.</desc>
  <style>
    .e{{font:500 12px {SANS};letter-spacing:3.5px;fill:{c['muted']}}}
    .t{{font:400 22px {SANS};fill:{c['fg']}}}
    .m{{font:400 14px {SANS};fill:{c['muted']}}}
    .n{{font:500 14px {SANS};fill:{c['fg']}}}
  </style>
  <text class="e" x="0" y="22">LATEST MERGE</text>
  <text class="t" x="0" y="64">{escape(title)}</text>
  <text class="m" x="0" y="94" xml:space="preserve">{escape(meta)}</text>
  <text class="e" x="1200" y="22" text-anchor="end">LAST 12 MONTHS</text>
  <path d="{area}" fill="{c['area']}" fill-opacity="0.08"/>
  <polyline points="{line}" fill="none" stroke="{c['accent']}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>
  <circle cx="{lx:.1f}" cy="{ly:.1f}" r="3.5" fill="{c['accent']}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/>
  </circle>
  <text x="1200" y="132" text-anchor="end" xml:space="preserve"><tspan class="n">{total}</tspan><tspan class="m"> merged   </tspan><tspan class="n">{in_review}</tspan><tspan class="m"> in review</tspan></text>
  <rect x="0" y="148" width="1200" height="1" fill="{c['line']}"/>
</svg>
"""


# ---------------------------------------------------------------- markdown --

def oss_block(merged, svg_hash):
    repos = Counter(repo_of(i) for i in merged)
    lines = [
        "<picture>",
        f'  <source media="(prefers-color-scheme: dark)" srcset="assets/pulse-dark.svg?v={svg_hash}"/>',
        f'  <img src="assets/pulse-light.svg?v={svg_hash}" width="100%" alt="Latest upstream merge, PRs in review, and merges over the last 12 months"/>',
        "</picture>",
        "",
        "| Project | Merged |",
        "| :-- | --: |",
    ]
    for repo, n in repos.most_common(SHOW):
        lines.append(f"| [{repo}](https://github.com/{repo}/pulls?q=is%3Apr+author%3A{USER}+is%3Amerged) | {n} |")
    rest = len(repos) - SHOW
    if rest > 0:
        lines.append(f"| [{rest} more projects](CONTRIBUTIONS.md) | {sum(n for _, n in repos.most_common()[SHOW:])} |")
    return "\n".join(lines)


def work_block():
    out = []
    for name, blurb in WORK:
        r = get(f"repos/{USER}/{name}")
        extras = [f"shipped {ago(parse(r['pushed_at']))}"]
        if r.get("homepage") and "github.com" not in r["homepage"]:
            extras.append(f"[live]({r['homepage']})")
        meta = " · ".join(extras)
        out.append(f"**[{name}]({r['html_url']})** &nbsp;<sub>{meta}</sub><br/>\n{blurb}")
    return "\n\n".join(out)


def replace(text, tag, body):
    return re.sub(
        rf"<!--{tag}:start-->.*?<!--{tag}:end-->",
        lambda _: f"<!--{tag}:start-->\n{body}\n<!--{tag}:end-->",
        text,
        flags=re.S,
    )


def write_if_changed(path, content):
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if old != content:
        open(path, "w", encoding="utf-8", newline="\n").write(content)
        print("updated", path)


def main():
    merged, _ = search(f"author:{USER} type:pr is:merged is:public -user:{USER}")
    _, in_review = search(f"author:{USER} type:pr is:open is:public -user:{USER}")
    if not merged:
        raise SystemExit("search returned no merged PRs; leaving everything unchanged")

    latest = max(merged, key=merged_at)
    bins = sparkline(merged)
    svgs = {t: pulse_svg(t, latest, len(merged), in_review, bins) for t in THEMES}
    for t, s in svgs.items():
        write_if_changed(f"assets/pulse-{t}.svg", s)
    svg_hash = hashlib.sha1("".join(svgs.values()).encode()).hexdigest()[:8]

    readme = open(README, encoding="utf-8").read()
    readme = replace(readme, "oss", oss_block(merged, svg_hash))
    readme = replace(readme, "work", work_block())
    write_if_changed(README, readme)


if __name__ == "__main__":
    main()
