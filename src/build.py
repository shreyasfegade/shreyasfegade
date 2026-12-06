"""Build every SVG in assets/ (dark + light).

    python src/build.py            # uses src/data.json
    GITHUB_TOKEN=... python src/build.py --fetch   # refresh stats from the GitHub API first
"""
import datetime as dt
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kit import THEMES  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
LOGIN = "shreyasfegade"

QUERY = """query($login:String!){user(login:$login){createdAt followers{totalCount}
repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount
nodes{name stargazerCount primaryLanguage{name color} languages(first:10){edges{size node{name color}}}}}
contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
restrictedContributionsCount contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    token = os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    data["fetched"] = dt.date.today().isoformat()
    with open(os.path.join(HERE, "data.json"), "w") as fh:
        json.dump(data, fh)


def stats():
    raw = json.load(open(os.path.join(HERE, "data.json")))
    u = raw["data"]["user"]
    c = u["contributionsCollection"]
    days = [d for w in c["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    # streaks
    longest = cur = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        longest = max(longest, run)
    for d in reversed(days):
        if d["contributionCount"]:
            cur += 1
        elif cur or d is not days[-1]:
            break
    busiest = max(days, key=lambda d: d["contributionCount"])
    langs = {}
    for n in u["repositories"]["nodes"]:
        for e in n["languages"]["edges"]:
            k = e["node"]["name"]
            langs[k] = langs.get(k, 0) + e["size"]
    tot = sum(langs.values()) or 1
    langs = sorted(((k, v / tot) for k, v in langs.items()), key=lambda x: -x[1])
    return dict(
        contrib=c["contributionCalendar"]["totalContributions"],
        commits=c["totalCommitContributions"], prs=c["totalPullRequestContributions"],
        issues=c["totalIssueContributions"], private=c["restrictedContributionsCount"],
        repos=u["repositories"]["totalCount"],
        stars=sum(n["stargazerCount"] for n in u["repositories"]["nodes"]),
        weeks=c["contributionCalendar"]["weeks"], days=days,
        longest=longest, current=cur, busiest=busiest, langs=langs,
        active=sum(1 for d in days if d["contributionCount"]),
        fetched=raw.get("fetched", dt.date.today().isoformat()),
    )


def write(name, T, content):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, f"{name}-{T['name']}.svg")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(content)
    return p, len(content.encode())


def main():
    if "--fetch" in sys.argv:
        fetch()
    S = stats()
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    import sections
    jobs = sections.jobs(S)
    total = 0
    for name, fn in jobs:
        if only and not any(name.startswith(o) for o in only):
            continue
        for T in THEMES:
            p, n = write(name, T, fn(T))
            total += n
            print(f"{name}-{T['name']}.svg  {n/1024:.0f} KB")
    print(f"total {total/1024:.0f} KB")


if __name__ == "__main__":
    main()
