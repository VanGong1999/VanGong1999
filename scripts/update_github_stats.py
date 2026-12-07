"""Refresh the README card from GitHub's public user and repository APIs."""

import json
import os
from pathlib import Path
import sys
from urllib.parse import quote
from urllib.request import Request, urlopen


OUTPUT = Path(__file__).resolve().parents[1] / "assets/github-stats.svg"


def fetch_json(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-profile-stats",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token := os.environ.get("GH_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"

    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response), response.headers.get("Link", "")


def collect_stats(owner):
    profile_url = f"https://api.github.com/users/{quote(owner, safe='')}"
    profile, _ = fetch_json(profile_url)
    stars = forks = repositories = 0
    page = 1

    while True:
        url = f"{profile_url}/repos?type=owner&per_page=100&page={page}"
        repos, links = fetch_json(url)
        for repo in repos:
            stars += repo["stargazers_count"]
            forks += repo["forks_count"]
        repositories += len(repos)

        if 'rel="next"' not in links:
            return profile["followers"], stars, forks, repositories
        page += 1


def render_stats(followers, stars, forks, repositories):
    metrics = (
        (30, "FOLLOWERS", followers, "#67e8f9", "M7 10a3 3 0 1 0 0-6 3 3 0 0 0 0 6zm-5 5a5 5 0 0 1 10 0m3-5a2.5 2.5 0 0 0 0-5m0 7a3 3 0 0 1 3 3"),
        (260, "TOTAL STARS", stars, "#fcd34d", "m10 2 2.4 4.9 5.4.8-3.9 3.8.9 5.4-4.8-2.6-4.8 2.6.9-5.4L2.2 7.7l5.4-.8z"),
        (490, "TOTAL FORKS", forks, "#c4b5fd", "M5 7v1a3 3 0 0 0 3 3h7a3 3 0 0 0 3-3V7m-7 4v3M7 5a2 2 0 1 1-4 0 2 2 0 0 1 4 0zm13 0a2 2 0 1 1-4 0 2 2 0 0 1 4 0zm-7 11a2 2 0 1 1-4 0 2 2 0 0 1 4 0z"),
        (720, "PUBLIC REPOS", repositories, "#86efac", "M4 3h12v14H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zm-2 11h14M6 6h6"),
    )
    cards = []
    for x, label, value, accent, icon in metrics:
        cards.append(f"""  <g transform="translate({x} 18)">
    <rect width="210" height="140" rx="16" fill="#101b34" stroke="#293b60"/>
    <path class="signal" d="M17 0h40" stroke="{accent}" stroke-width="2" stroke-linecap="round"/>
    <path d="{icon}" transform="translate(18 18)" fill="none" stroke="{accent}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="20" y="89" fill="#f1f5ff" font-size="43" font-weight="700">{value:,}</text>
    <text x="20" y="118" fill="{accent}" font-size="16" font-weight="700" letter-spacing="1.15">{label}</text>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="960" height="176" viewBox="0 0 960 176" role="img" aria-labelledby="title description">
  <title id="title">GitHub community statistics</title>
  <desc id="description">Followers: {followers:,}. Total stars: {stars:,}. Total forks: {forks:,}. Public repositories: {repositories:,}.</desc>
  <style>
    .signal {{ animation: pulse 3.6s ease-in-out infinite alternate; }}
    g:nth-last-of-type(2n) .signal {{ animation-delay: -1.8s; }}
    @keyframes pulse {{ from {{ opacity: .42; }} to {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ .signal {{ animation: none; }} }}
  </style>
  <rect x=".5" y=".5" width="959" height="175" rx="23" fill="#080f23" stroke="#243456"/>
  <g font-family="system-ui, Segoe UI, sans-serif">
{chr(10).join(cards)}
  </g>
</svg>
"""


def main():
    totals = collect_stats(sys.argv[1])
    OUTPUT.write_text(render_stats(*totals), encoding="utf-8")
    print(f"Followers: {totals[0]}, stars: {totals[1]}, forks: {totals[2]}, public repositories: {totals[3]}")


if __name__ == "__main__":
    main()
