"""results/raw/scan.jsonl.gz -> results/RESULTS.md"""
from __future__ import annotations

import gzip
import json
import os
import statistics
from collections import Counter
from datetime import datetime, timezone


def pct(a, b):
    return f"{100.0 * a / b:.1f}%" if b else "-"


def load(p):
    out = []
    with gzip.open(p, "rt") as f:
        try:
            for l in f:
                out.append(json.loads(l))
        except (EOFError, json.JSONDecodeError):
            pass
    return out


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def run(args) -> None:
    meta = json.load(open(os.path.join(args.raw, "meta.json")))
    recs = [r for r in load(os.path.join(args.raw, "scan.jsonl.gz")) if not r.get("error")]
    now = datetime.fromisoformat(meta["scanned"])
    n = len(recs)
    dep = [r for r in recs if r.get("dependabot")]
    ren = [r for r in recs if r.get("renovate")]
    both = [r for r in recs if r.get("dependabot") and r.get("renovate")]
    none_ = [r for r in recs if not r.get("dependabot") and not r.get("renovate")]
    botpr_repos = [r for r in recs if any(p["bot"] for p in r.get("prs", []))]
    L = []
    w = L.append
    w("# depbots results\n")
    w(f"Population: {n:,} of the most-starred non-archived GitHub repositories ({meta['repos_source']}); scanned "
      f"{meta['scanned'][:10]}. Config files read from the default branch; the 200 most recent pull requests of each "
      "repository read with the GraphQL API.\n")
    w("## Who has a dependency bot configured\n")
    w("| | Repositories | % |")
    w("|---|---:|---:|")
    for label, sel in [("Dependabot config (.github/dependabot.yml)", dep), ("Renovate config", ren), ("both", both),
                       ("neither", none_), ("bot PRs among the last 200 PRs (either bot)", botpr_repos)]:
        w(f"| {label} | {len(sel):,} | {pct(len(sel), n)} |")
    nocfg_but_prs = [r for r in none_ if any(p["bot"] == "dependabot" for p in r.get("prs", []))]
    w(f"\n{len(nocfg_but_prs)} repositories have no dependabot.yml but recent Dependabot PRs - security updates, which "
      "GitHub opens without a config file.\n")
    eco = Counter(e for r in dep for e in (r["dependabot"].get("ecosystems") or []))
    w("Dependabot ecosystems configured: " + ", ".join(f"{a} ({b})" for a, b in eco.most_common(12)) + "\n")
    iv = Counter(i for r in dep for i in (r["dependabot"].get("intervals") or []))
    w("Schedules: " + ", ".join(f"{a} ({b})" for a, b in iv.most_common()) + "\n")
    w("| Dependabot config feature | Repositories | % of Dependabot repos |")
    w("|---|---:|---:|")
    for k, label in [("grouped", "groups updates"), ("cooldown", "uses cooldown (waits before proposing new releases)"),
                     ("has_ignore", "ignores some dependencies"), ("limit_zero", "sets open-pull-requests-limit: 0 (version updates off)")]:
        v = sum(1 for r in dep if r["dependabot"].get(k))
        w(f"| {label} | {v} | {pct(v, len(dep))} |")
    w("")
    w("| Renovate config feature | Repositories | % of Renovate repos |")
    w("|---|---:|---:|")
    for k, label in [("automerge", "automerges some updates"), ("min_release_age", "waits for a minimum release age"),
                     ("pin_digests", "pins digests (actions/containers)"), ("schedule", "runs on a schedule"),
                     ("lock_maintenance", "lock file maintenance")]:
        v = sum(1 for r in ren if r["renovate"].get(k))
        w(f"| {label} | {v} | {pct(v, len(ren))} |")
    ext = Counter(e for r in ren for e in (r["renovate"].get("extends") or []))
    w("\nMost used Renovate presets: " + ", ".join(f"`{a}` ({b})" for a, b in ext.most_common(8)) + "\n")

    w("## What happens to bot pull requests\n")
    bots = [(r, p) for r in recs for p in r.get("prs", []) if p["bot"]]
    allprs = [p for r in recs for p in r.get("prs", [])]
    w(f"{len(bots):,} bot PRs among {len(allprs):,} recent PRs ({pct(len(bots), len(allprs))} of all PR traffic).\n")
    w("| Bot | PRs | merged | closed unmerged | still open | median hours to merge | open > 30 days |")
    w("|---|---:|---:|---:|---:|---:|---:|")
    for b in ("dependabot", "renovate"):
        ps = [p for _, p in bots if p["bot"] == b]
        if not ps:
            continue
        merged = [p for p in ps if p["merged"]]
        closed = [p for p in ps if p["state"] == "CLOSED"]
        opened = [p for p in ps if p["state"] == "OPEN"]
        hrs = [(ts(p["merged"]) - ts(p["created"])).total_seconds() / 3600 for p in merged]
        stale = [p for p in opened if (now - ts(p["created"])).days > 30]
        w(f"| {b} | {len(ps):,} | {pct(len(merged), len(ps))} | {pct(len(closed), len(ps))} | {pct(len(opened), len(ps))} | "
          f"{statistics.median(hrs):.1f} | {len(stale):,} |")
    hum = [p for p in allprs if not p["is_bot"]]
    hm = [p for p in hum if p["merged"]]
    hh = [(ts(p["merged"]) - ts(p["created"])).total_seconds() / 3600 for p in hm]
    w(f"| (human PRs, same repositories) | {len(hum):,} | {pct(len(hm), len(hum))} | "
      f"{pct(sum(1 for p in hum if p['state'] == 'CLOSED'), len(hum))} | {pct(sum(1 for p in hum if p['state'] == 'OPEN'), len(hum))} | "
      f"{statistics.median(hh):.1f} | - |")
    auto = [p for _, p in bots if p["automerge"]]
    w(f"\nBot PRs with GitHub auto-merge enabled: {len(auto):,} ({pct(len(auto), len(bots))}).\n")

    per = []
    for r in recs:
        ps = [p for p in r.get("prs", []) if p["bot"]]
        if len(ps) >= 5:
            m = sum(1 for p in ps if p["merged"])
            per.append((r, len(ps), m / len(ps), sum(1 for p in ps if p["state"] == "OPEN")))
    w("## Per repository (repositories with at least 5 recent bot PRs)\n")
    if per:
        rates = [x[2] for x in per]
        w(f"{len(per)} repositories. Median merge rate of bot PRs: {statistics.median(rates) * 100:.0f}%. "
          f"Merge almost all (>=90%): {sum(1 for x in rates if x >= 0.9)}; merge almost none (<=10%): "
          f"{sum(1 for x in rates if x <= 0.1)}.\n")
        w("Highest-starred repositories that leave most bot PRs unmerged:\n")
        w("| Rank | Repository | Bot PRs (recent) | merged | still open |")
        w("|---:|---|---:|---:|---:|")
        for r, cnt, rate, op in sorted([x for x in per if x[2] <= 0.2], key=lambda x: x[0]["rank"])[:20]:
            w(f"| {r['rank']} | {r['repo']} | {cnt} | {rate * 100:.0f}% | {op} |")
    w("\n## Limits\n")
    w("- Only the 200 most recent PRs per repository: very active repositories cover a shorter time window.")
    w("- Configs are read at the default branch today; organisation-level Renovate configs and GitHub-side "
      "Dependabot security-update settings are invisible except through the PRs they produce.")
    w("- \"Closed unmerged\" includes PRs a bot closed itself because a newer version superseded them (common for Dependabot), "
      "not only PRs a maintainer rejected.")
    w("- Human authors are not recorded; only bot logins are kept in the published data.")
    w("- Bots are identified by login (dependabot, renovate, renovate-bot, mend-renovate); self-hosted Renovate under "
      "another account name is missed.")
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    open(args.out, "w").write("\n".join(L) + "\n")
    print(f"wrote {args.out}")
