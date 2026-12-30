"""Merged upstream pull requests and this year's commits, read through `gh`.

The last good answer is kept in data/profile.json. If GitHub cannot be reached
the cards are drawn from that, so a bad night never publishes zeros.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "profile.json"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
LOGIN = "kimlj"
MIN_STARS = 1000          # "upstream" means a project a reader has heard of
SKIP_PREFIX = "Private working context"  # notes repos committed to by a sync job

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]

QUERY = """{
  user(login: "%s") {
    contributionsCollection {
      commitContributionsByRepository(maxRepositories: 100) {
        repository { nameWithOwner description }
        contributions { totalCount }
      }
      contributionCalendar { weeks { contributionDays { weekday contributionCount contributionLevel } } }
    }
    pullRequests(states: MERGED, first: 100, orderBy: {field: CREATED_AT, direction: DESC}) {
      nodes { number title url mergedAt repository { nameWithOwner stargazerCount owner { login } } }
    }
  }
}""" % LOGIN


def parse(raw: dict) -> dict:
    user = raw["data"]["user"]
    commits = sum(
        r["contributions"]["totalCount"]
        for r in user["contributionsCollection"]["commitContributionsByRepository"]
        if not (r["repository"]["description"] or "").startswith(SKIP_PREFIX)
        and r["repository"]["nameWithOwner"] != f"{LOGIN}/{LOGIN}")
    merged = [
        {"repo": p["repository"]["nameWithOwner"], "stars": p["repository"]["stargazerCount"],
         "number": p["number"], "title": p["title"], "url": p["url"], "merged": p["mergedAt"][:10]}
        for p in user["pullRequests"]["nodes"]
        if p["repository"]["owner"]["login"] != LOGIN
        and p["repository"]["stargazerCount"] >= MIN_STARS]
    # One list per week, Sunday first: [[weekday, level 0-4, count], ...]
    weeks = [[[d["weekday"], LEVELS.index(d["contributionLevel"]), d["contributionCount"]]
              for d in w["contributionDays"]]
             for w in user["contributionsCollection"]["contributionCalendar"]["weeks"]]
    return {"commits": commits, "merged": merged, "weeks": weeks}


def dump(data: dict) -> str:
    """Indented, but with each week of the calendar on one line."""
    rest = json.dumps({k: v for k, v in data.items() if k != "weeks"}, indent=2, ensure_ascii=False)
    weeks = ",\n    ".join(json.dumps(w) for w in data["weeks"])
    return f'{rest[:-2]},\n  "weeks": [\n    {weeks}\n  ]\n}}\n'


def load(log=print) -> dict:
    old = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else None
    try:
        run = subprocess.run(["gh", "api", "graphql", "-f", f"query={QUERY}"], capture_output=True,
                             text=True, encoding="utf-8", creationflags=NO_WINDOW, timeout=60)
        if run.returncode != 0:
            raise RuntimeError(run.stderr.strip()[:300])
        new = parse(json.loads(run.stdout))
        # A merge is permanent, so fewer than last time means a partial answer.
        if not new["commits"] or len(new["merged"]) < len((old or {"merged": []})["merged"]):
            raise RuntimeError(f"incomplete answer: {new['commits']} commits, "
                               f"{len(new['merged'])} merged")
    except Exception as e:
        if old is None:
            raise
        log(f"GitHub data kept from the last run: {e}")
        return old
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(dump(new), encoding="utf-8",
                     newline="\n")
    return new


if __name__ == "__main__":
    json.dump(load(), sys.stdout, indent=2)
