import json
import os
import urllib.request
from html import escape

USER = "asra-rahimi"
QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes { stargazerCount languages(first: 10) { edges { size node { name } } } }
    }
    pullRequests { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions }
    }
  }
}
"""


def fetch():
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if "errors" in result:
        raise SystemExit(result["errors"])
    return result["data"]["user"]


def text(x, y, value, size=14, color="#F5E9D6"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-family="Segoe UI, Arial">{escape(str(value))}</text>')


def render(user):
    repos = user["repositories"]
    contrib = user["contributionsCollection"]
    stats = [
        ("Contributions (1y)", contrib["contributionCalendar"]["totalContributions"]),
        ("Commits (1y)", contrib["totalCommitContributions"]),
        ("Pull requests", user["pullRequests"]["totalCount"]),
        ("Public repos", repos["totalCount"]),
        ("Stars", sum(r["stargazerCount"] for r in repos["nodes"])),
    ]
    languages = {}
    for repo in repos["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            languages[name] = languages.get(name, 0) + edge["size"]
    total = sum(languages.values()) or 1
    top = sorted(languages.items(), key=lambda item: item[1], reverse=True)[:5]

    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="240" viewBox="0 0 800 240">',
             '<rect width="800" height="240" rx="16" fill="#1B2A49"/>',
             text(30, 38, "Activity", 18, "#D2B48C"),
             text(420, 38, "Languages", 18, "#D2B48C")]
    for i, (label, value) in enumerate(stats):
        y = 75 + i * 34
        parts += [text(30, y, label), text(300, y, value, 16, "#D2B48C")]
    for i, (name, size) in enumerate(top):
        y = 75 + i * 34
        percent = size * 100 / total
        width = max(4, percent * 2)
        parts += [
            text(420, y, name),
            f'<rect x="520" y="{y - 10}" width="{width:.0f}" height="10" rx="5" fill="#A67B5B">'
            f'<animate attributeName="width" from="0" to="{width:.0f}" dur="1.5s"/></rect>',
            text(730, y, f"{percent:.0f}%", 13),
        ]
    parts.append("</svg>")
    return "".join(parts)


if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    with open("assets/dev-metrics.svg", "w", encoding="utf-8") as file:
        file.write(render(fetch()))
