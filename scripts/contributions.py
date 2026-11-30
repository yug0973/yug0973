"""Prints the last year of contributions as JSON, for render/city.html.

    GITHUB_TOKEN=... python scripts/contributions.py yug0973 > render/days.json
"""
import json
import os
import sys
import urllib.request

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""

login = sys.argv[1] if len(sys.argv) > 1 else "yug0973"
req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
    headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json", "User-Agent": "profile-city"},
)
with urllib.request.urlopen(req, timeout=30) as r:
    body = json.load(r)
json.dump(body["data"]["user"]["contributionsCollection"]["contributionCalendar"], sys.stdout)
