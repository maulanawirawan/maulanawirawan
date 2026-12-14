"""Keep the profile README alive without manual edits.

Runs from .github/workflows/refresh-dashboard.yml (GH_TOKEN = GITHUB_TOKEN) and
rewrites from the GitHub API:

  <!--oss:start--> ... <!--oss:end-->     PRs merged in repos I don't own,
                                          last 12 months
  <!--work:start--> ... <!--work:end-->   selected projects (only if the
                                          README still has that block)

Nothing is written when the API returns nothing, so a bad run never blanks
the page.
"""
import datetime as dt
import json
import os
import re
import urllib.parse
import urllib.request

USER = "maulanawirawan"
# Accounts I own. PRs into their repos are not counted as upstream work.
OWN = ("maulanawirawan", "astherontechnologies")
NOT_OWN = " ".join(f"-user:{u}" for u in OWN)
README = "README.md"
NOW = dt.datetime.now(dt.timezone.utc)

# Selected work. The blurb is mine; the live link and activity come from the API.
WORK = [
    ("secai", "Agentic security scanner. Rust core, MCP server, and an evidence ladder that keeps unproven findings out of the report."),
    ("nightwire", "A rain-soaked city of hosts you can fly through, in one 49 KB WebGL2 file."),
    ("sootsayer", "Wildfire-haze outlook for Indonesia's community clinics, on a 3D globe. Rust/WebAssembly."),
    ("minetwin", "Digital-twin dashboard for coal mining, on simulated data."),
]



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


# ---------------------------------------------------------------- markdown --

def oss_block(merged):
    since = NOW - dt.timedelta(days=365)
    year = sum(1 for i in merged if merged_at(i) >= since)
    link = "https://github.com/search?" + urllib.parse.urlencode(
        {"q": f"author:{USER} is:pr is:merged {NOT_OWN}", "type": "pullrequests"})
    return (f"**{year}** pull requests merged in repos I don't own, last 12 months"
            f" · [see them all]({link})")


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
    merged, _ = search(f"author:{USER} type:pr is:merged is:public {NOT_OWN}")
    if not merged:
        raise SystemExit("search returned no merged PRs; leaving everything unchanged")

    readme = open(README, encoding="utf-8").read()
    readme = replace(readme, "oss", oss_block(merged))
    if "<!--work:start-->" in readme:
        readme = replace(readme, "work", work_block())
    write_if_changed(README, readme)


if __name__ == "__main__":
    main()
