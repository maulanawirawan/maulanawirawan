"""Refresh the open-source block in README.md from the GitHub search API.

Counts pull requests merged into repositories the user does not own and
rewrites the text between <!--oss:start--> and <!--oss:end-->.
Run by .github/workflows/refresh-dashboard.yml (GH_TOKEN = GITHUB_TOKEN).
"""
import json
import os
import re
import urllib.parse
import urllib.request
from collections import Counter

USER = "maulanawirawan"
FILE = "README.md"
SHOW = 6


def search(query):
    items, page = [], 1
    while True:
        url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
            {"q": query, "per_page": 100, "page": page}
        )
        req = urllib.request.Request(
            url,
            headers={
                "Authorization": "Bearer " + os.environ["GH_TOKEN"],
                "Accept": "application/vnd.github+json",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
        items += data["items"]
        if len(data["items"]) < 100 or len(items) >= 1000:
            return items
        page += 1


def render(merged):
    repos = Counter(i["repository_url"].split("/repos/", 1)[1] for i in merged)
    lines = [
        f"**{len(merged)}** pull requests merged into **{len(repos)}** projects I don't own.",
        "",
        "| Project | Merged |",
        "| :-- | --: |",
    ]
    for repo, n in repos.most_common(SHOW):
        lines.append(f"| [{repo}](https://github.com/{repo}/pulls?q=is%3Apr+author%3A{USER}+is%3Amerged) | {n} |")
    rest = len(repos) - SHOW
    if rest > 0:
        lines.append(f"| [and {rest} more](CONTRIBUTIONS.md) | {sum(n for _, n in repos.most_common()[SHOW:])} |")
    return "\n".join(lines)


def main():
    merged = search(f"author:{USER} type:pr is:merged -user:{USER}")
    if not merged:
        raise SystemExit("search returned no merged PRs; leaving README unchanged")
    readme = open(FILE, encoding="utf-8").read()
    block = "<!--oss:start-->\n" + render(merged) + "\n<!--oss:end-->"
    new = re.sub(r"<!--oss:start-->.*?<!--oss:end-->", lambda _: block, readme, flags=re.S)
    if new != readme:
        open(FILE, "w", encoding="utf-8", newline="\n").write(new)
        print("README updated")
    else:
        print("no change")


if __name__ == "__main__":
    main()
