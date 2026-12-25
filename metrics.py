
import json
import os
import urllib.request
from html import escape

USERNAME = "asra-rahimi"
OUTPUT_DIR = "assets"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "dev-metrics.svg")

NAVY = "#172D46"
BLUE = "#315875"
COFFEE = "#795640"
CARAMEL = "#C49A72"
CREAM = "#F1E8DA"

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(
      first: 100
      ownerAffiliations: OWNER
      privacy: PUBLIC
      isFork: false
    ) {
      totalCount
      nodes {
        stargazerCount
        forkCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
            }
          }
        }
      }
    }
  }
}
"""


def fetch_data():
    token = os.environ.get("GITHUB_TOKEN")

    if not token:
        raise RuntimeError("GITHUB_TOKEN environment variable is missing.")

    payload = {
        "query": QUERY,
        "variables": {"login": USERNAME}
    }

    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": USERNAME
        },
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))

    if "errors" in result:
        raise RuntimeError(str(result["errors"]))

    user = result["data"]["user"]

    if user is None:
        raise RuntimeError("GitHub user was not found.")

    return user["repositories"]


def render_svg(repositories):
    repos = repositories["nodes"]

    total_repos = repositories["totalCount"]
    total_stars = sum(repo["stargazerCount"] for repo in repos)
    total_forks = sum(repo["forkCount"] for repo in repos)

    languages = {}

    for repo in repos:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            languages[name] = languages.get(name, 0) + edge["size"]

    sorted_languages = sorted(
        languages.items(),
        key=lambda item: item[1],
        reverse=True
    )[:6]

    total_size = sum(size for _, size in sorted_languages)

    language_rows = ""

    for index, (name, size) in enumerate(sorted_languages):
        percentage = (size / total_size * 100) if total_size else 0
        y = 130 + index * 29
        bar_width = percentage * 2.5

        language_rows += f"""
        <text x="35" y="{y}" fill="{CREAM}" font-size="13">
          {escape(name)}
        </text>
        <rect x="160" y="{y - 12}" width="250" height="9"
          rx="4" fill="#263D55"/>
        <rect x="160" y="{y - 12}" width="{bar_width:.1f}" height="9"
          rx="4" fill="{COFFEE}"/>
        <text x="430" y="{y}" fill="{CARAMEL}"
          font-size="12" text-anchor="end">
          {percentage:.1f}%
        </text>
        """

    if not language_rows:
        language_rows = f"""
        <text x="35" y="140" fill="{CREAM}" font-size="13">
          No language data available
        </text>
        """

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
      width="800" height="270" viewBox="0 0 800 270">

      <rect width="800" height="270" rx="18" fill="{NAVY}"/>
      <rect x="1" y="1" width="798" height="268" rx="18"
        fill="none" stroke="{BLUE}" stroke-width="2"/>

      <text x="35" y="42" fill="{CREAM}"
        font-size="22" font-weight="bold">
        DEVELOPMENT METRICS
      </text>

      <text x="35" y="68" fill="{CARAMEL}" font-size="12">
        GitHub public repositories overview
      </text>

      <line x1="35" y1="85" x2="765" y2="85"
        stroke="{BLUE}" stroke-width="1"/>

      <text x="35" y="110" fill="{CREAM}" font-size="12">
        MOST USED LANGUAGES
      </text>

      {language_rows}

      <line x1="490" y1="105" x2="490" y2="240"
        stroke="{BLUE}" stroke-width="1"/>

      <text x="530" y="125" fill="{CARAMEL}" font-size="12">
        PUBLIC REPOSITORIES
      </text>
      <text x="530" y="155" fill="{CREAM}"
        font-size="25" font-weight="bold">
        {total_repos}
      </text>

      <text x="530" y="185" fill="{CARAMEL}" font-size="12">
        TOTAL STARS
      </text>
      <text x="530" y="213" fill="{CREAM}"
        font-size="22" font-weight="bold">
        {total_stars}
      </text>

      <text x="680" y="185" fill="{CARAMEL}" font-size="12">
        FORKS
      </text>
      <text x="680" y="213" fill="{CREAM}"
        font-size="22" font-weight="bold">
        {total_forks}
      </text>

      <text x="765" y="250" fill="{CARAMEL}"
        font-size="9" text-anchor="end">
        github.com/{USERNAME}
      </text>
    </svg>
    """


def main():
    repositories = fetch_data()
    svg = render_svg(repositories)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        file.write(svg)

    print(f"Development metrics generated: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
