"""Who runs Dependabot or Renovate, and what happens to the pull requests they open?

Population: the most-starred non-archived GitHub repositories (same search as dockerfrom; pass --repos to reuse a
list). For each repository: read the known config paths from raw.githubusercontent.com (no API quota), parse
dependabot.yml / renovate.json, then one GraphQL query fetches the 200 most recent pull requests (author, created,
merged, closed, state, auto-merge) so bot PRs can be followed to their outcome.
"""
from __future__ import annotations

import gzip
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from urllib.parse import quote

import yaml

UA = "depbots-census/0.1 (+https://github.com/officialasishkumar/depbots)"
DEPENDABOT_PATHS = [".github/dependabot.yml", ".github/dependabot.yaml"]
RENOVATE_PATHS = ["renovate.json", "renovate.json5", ".github/renovate.json", ".github/renovate.json5", ".renovaterc",
                  ".renovaterc.json", ".renovaterc.json5", ".gitlab/renovate.json"]
BOT_LOGINS = {
    "dependabot": "dependabot", "dependabot-preview": "dependabot",
    "renovate": "renovate", "renovate-bot": "renovate", "mend-renovate": "renovate", "self-hosted-renovate": "renovate",
}

PR_QUERY = """
query($owner:String!, $name:String!, $after:String) {
  rateLimit { remaining resetAt }
  repository(owner:$owner, name:$name) {
    pullRequests(first:100, after:$after, orderBy:{field:CREATED_AT, direction:DESC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { author { login __typename } createdAt mergedAt closedAt state autoMergeRequest { enabledAt }
              title }
    }
  }
}
"""


def gh_token() -> str:
    return os.environ.get("GH_TOKEN") or subprocess.run(
        ["gh", "auth", "token", "--user", "officialasishkumar"], capture_output=True, text=True).stdout.strip()


def raw(repo: str, branch: str, path: str) -> str | None:
    url = f"https://raw.githubusercontent.com/{repo}/{quote(branch, safe='')}/{path}"
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30) as r:
                return r.read(512 * 1024).decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 ** i)
        except Exception:  # noqa: BLE001
            time.sleep(2 ** i)
    return None


def graphql(token: str, query: str, variables: dict) -> dict:
    body = json.dumps({"query": query, "variables": variables}).encode()
    delay = 2.0
    for i in range(6):
        req = urllib.request.Request("https://api.github.com/graphql", data=body, method="POST",
                                     headers={"Authorization": f"Bearer {token}", "User-Agent": UA,
                                              "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.load(r)
            rl = (d.get("data") or {}).get("rateLimit") or {}
            if rl.get("remaining", 1000) < 50 and rl.get("resetAt"):
                wait = (datetime.fromisoformat(rl["resetAt"].replace("Z", "+00:00")) - datetime.now(timezone.utc)).total_seconds()
                time.sleep(max(0, min(wait + 5, 3700)))
            return d
        except urllib.error.HTTPError as e:
            if e.code in (403, 429, 502, 503):
                time.sleep(delay)
                delay *= 2
                continue
            return {"errors": [{"message": f"HTTP {e.code}"}]}
        except Exception as e:  # noqa: BLE001
            if i == 5:
                return {"errors": [{"message": str(e)[:100]}]}
            time.sleep(delay)
            delay *= 2
    return {"errors": [{"message": "retries exhausted"}]}


def strip_json5(text: str) -> str:
    text = re.sub(r"(?m)^\s*//.*$", "", text)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r",\s*([}\]])", r"\1", text)
    return text


def parse_dependabot(text: str) -> dict:
    try:
        d = yaml.safe_load(text) or {}
    except yaml.YAMLError:
        return {"parse_error": True}
    ups = d.get("updates") or []
    eco = [u.get("package-ecosystem") for u in ups if isinstance(u, dict)]
    intervals = [((u.get("schedule") or {}).get("interval")) for u in ups if isinstance(u, dict)]
    return {
        "n_updates": len(ups),
        "ecosystems": sorted({e for e in eco if e}),
        "intervals": sorted({i for i in intervals if i}),
        "grouped": any(isinstance(u, dict) and u.get("groups") for u in ups),
        "limit_zero": any(isinstance(u, dict) and u.get("open-pull-requests-limit") == 0 for u in ups),
        "has_ignore": any(isinstance(u, dict) and u.get("ignore") for u in ups),
        "cooldown": any(isinstance(u, dict) and u.get("cooldown") for u in ups),
    }


def parse_renovate(text: str) -> dict:
    try:
        d = json.loads(strip_json5(text))
    except Exception:  # noqa: BLE001
        return {"parse_error": True}
    if not isinstance(d, dict):
        return {"parse_error": True}
    ext = d.get("extends") or []
    rules = d.get("packageRules") or []
    automerge = bool(d.get("automerge")) or any(isinstance(r, dict) and r.get("automerge") for r in rules)
    return {
        "extends": [e for e in ext if isinstance(e, str)][:10],
        "automerge": automerge,
        "schedule": bool(d.get("schedule")) or any("schedule:" in e for e in ext if isinstance(e, str)),
        "lock_maintenance": bool((d.get("lockFileMaintenance") or {}).get("enabled")) if isinstance(d.get("lockFileMaintenance"), dict) else False,
        "dependency_dashboard": d.get("dependencyDashboard", True) is not False,
        "min_release_age": bool(d.get("minimumReleaseAge")) or any(isinstance(r, dict) and r.get("minimumReleaseAge") for r in rules),
        "pin_digests": bool(d.get("pinDigests")) or any("pinDigests" in e or "helpers:pinGitHubActionDigests" in e for e in ext if isinstance(e, str)),
    }


def bot_of(author: dict | None) -> str | None:
    if not author:
        return None
    login = author.get("login", "").lower().removesuffix("[bot]")
    return BOT_LOGINS.get(login)


def scan_repo(r: dict, token: str, pages: int = 2) -> dict:
    rec = dict(r)
    repo, branch = r["repo"], r["branch"]
    dep = next(((p, t) for p in DEPENDABOT_PATHS if (t := raw(repo, branch, p)) is not None), None)
    ren = next(((p, t) for p in RENOVATE_PATHS if (t := raw(repo, branch, p)) is not None), None)
    if ren is None:
        pkg = raw(repo, branch, "package.json")
        if pkg:
            try:
                pj = json.loads(pkg)
                if isinstance(pj, dict) and "renovate" in pj:
                    ren = ("package.json#renovate", json.dumps(pj["renovate"]))
            except Exception:  # noqa: BLE001
                pass
    rec["dependabot"] = dict(parse_dependabot(dep[1]), path=dep[0]) if dep else None
    rec["renovate"] = dict(parse_renovate(ren[1]), path=ren[0]) if ren else None
    owner, name = repo.split("/", 1)
    prs, after, total = [], None, None
    for _ in range(pages):
        d = graphql(token, PR_QUERY, {"owner": owner, "name": name, "after": after})
        conn = (((d.get("data") or {}).get("repository") or {}).get("pullRequests")) if d.get("data") else None
        if not conn:
            rec["pr_error"] = (d.get("errors") or [{}])[0].get("message", "no data")[:120]
            break
        total = conn["totalCount"]
        for n in conn["nodes"]:
            prs.append({"bot": bot_of(n.get("author")), "is_bot": (n.get("author") or {}).get("__typename") == "Bot",
                        "login": (n.get("author") or {}).get("login") if (n.get("author") or {}).get("__typename") == "Bot" else None,
                        "created": n["createdAt"], "merged": n["mergedAt"],
                        "closed": n["closedAt"], "state": n["state"], "automerge": bool(n.get("autoMergeRequest")),
                        "security": bool(re.search(r"\[security\]|security", n.get("title") or "", re.I))})
        if not conn["pageInfo"]["hasNextPage"]:
            break
        after = conn["pageInfo"]["endCursor"]
    rec["pr_total"] = total
    rec["prs"] = prs
    return rec


def run_scan(args) -> None:
    token = gh_token()
    repos = json.load(open(args.repos))["repos"]
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump({"repos_source": args.repos, "scanned": datetime.now(timezone.utc).isoformat(timespec="seconds")},
              open(os.path.join(os.path.dirname(args.out), "meta.json"), "w"), indent=1)
    out = gzip.open(args.out, "wt")
    ex = ThreadPoolExecutor(args.workers)
    futs = {ex.submit(scan_repo, r, token): r for r in repos}
    n = 0
    try:
        for fut in as_completed(futs, timeout=args.deadline):
            r = futs[fut]
            try:
                rec = fut.result()
            except Exception as e:  # noqa: BLE001
                rec = dict(r, error=f"{type(e).__name__}: {e}"[:200])
            out.write(json.dumps(rec) + "\n")
            n += 1
            if n % 250 == 0:
                print(f"{n}/{len(repos)}", flush=True)
    except TimeoutError:
        out.close()
        print(f"scan stopped at deadline after {n}", flush=True)
        os._exit(0)
    out.close()
    ex.shutdown(wait=False)
    print("scan finished", flush=True)
