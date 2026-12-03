# depbots results

Population: 3,000 of the most-starred non-archived GitHub repositories (results/raw/repos.json); scanned 2026-12-03. Config files read from the default branch; the 200 most recent pull requests of each repository read with the GraphQL API.

## Who has a dependency bot configured

| | Repositories | % |
|---|---:|---:|
| Dependabot config (.github/dependabot.yml) | 881 | 29.4% |
| Renovate config | 200 | 6.7% |
| both | 37 | 1.2% |
| neither | 1,956 | 65.2% |
| bot PRs among the last 200 PRs (either bot) | 1,354 | 45.1% |

450 repositories have no dependabot.yml but recent Dependabot PRs - security updates, which GitHub opens without a config file.

Dependabot ecosystems configured: github-actions (762), npm (330), pip (136), docker (128), gomod (126), cargo (92), uv (66), maven (24), gradle (18), bun (15), bundler (15), gitsubmodule (14)

Schedules: weekly (566), monthly (203), daily (199), cron (11), quarterly (4), yearly (3), semiannually (1)

| Dependabot config feature | Repositories | % of Dependabot repos |
|---|---:|---:|
| groups updates | 476 | 54.0% |
| uses cooldown (waits before proposing new releases) | 277 | 31.4% |
| ignores some dependencies | 239 | 27.1% |
| sets open-pull-requests-limit: 0 (version updates off) | 63 | 7.2% |

| Renovate config feature | Repositories | % of Renovate repos |
|---|---:|---:|
| automerges some updates | 33 | 16.5% |
| waits for a minimum release age | 42 | 21.0% |
| pins digests (actions/containers) | 23 | 11.5% |
| runs on a schedule | 49 | 24.5% |
| lock file maintenance | 21 | 10.5% |

Most used Renovate presets: `config:recommended` (69), `config:base` (28), `helpers:pinGitHubActionDigests` (13), `schedule:weekly` (11), `:disableDependencyDashboard` (10), `:dependencyDashboard` (8), `helpers:pinGitHubActionDigestsToSemver` (8), `group:allNonMajor` (8)

## What happens to bot pull requests

41,078 bot PRs among 518,153 recent PRs (7.9% of all PR traffic).

| Bot | PRs | merged | closed unmerged | still open | median hours to merge | open > 30 days |
|---|---:|---:|---:|---:|---:|---:|
| dependabot | 34,755 | 44.9% | 41.7% | 13.4% | 11.5 | 2,859 |
| renovate | 6,323 | 78.0% | 13.0% | 9.0% | 5.4 | 280 |
| (human PRs, same repositories) | 463,271 | 51.1% | 24.3% | 24.6% | 10.0 | - |

Bot PRs with GitHub auto-merge enabled: 2,463 (6.0%).

## Per repository (repositories with at least 5 recent bot PRs)

1020 repositories. Median merge rate of bot PRs: 46%. Merge almost all (>=90%): 160; merge almost none (<=10%): 251.

Highest-starred repositories that leave most bot PRs unmerged:

| Rank | Repository | Bot PRs (recent) | merged | still open |
|---:|---|---:|---:|---:|
| 44 | Significant-Gravitas/AutoGPT | 12 | 0% | 12 |
| 45 | jackfrued/Python-100-Days | 10 | 0% | 3 |
| 63 | langflow-ai/langflow | 9 | 0% | 9 |
| 97 | JuliusBrussee/caveman | 22 | 14% | 5 |
| 101 | browser-use/browser-use | 14 | 0% | 2 |
| 124 | google-gemini/gemini-cli | 23 | 0% | 2 |
| 149 | hacksider/Deep-Live-Cam | 13 | 15% | 5 |
| 170 | PaddlePaddle/PaddleOCR | 17 | 0% | 14 |
| 178 | cheaper-inference/OmniRoute | 5 | 0% | 3 |
| 191 | ChatGPTNextWeb/NextChat | 10 | 0% | 4 |
| 210 | realworld-apps/realworld | 162 | 3% | 0 |
| 214 | animate-css/animate.css | 109 | 0% | 7 |
| 246 | usestrix/strix | 15 | 0% | 10 |
| 253 | tensorflow/models | 47 | 4% | 29 |
| 254 | openai/openai-cookbook | 74 | 4% | 63 |
| 272 | typicode/json-server | 8 | 12% | 0 |
| 273 | Eugeny/tabby | 78 | 0% | 51 |
| 286 | strapi/strapi | 17 | 0% | 14 |
| 290 | nektos/act | 42 | 14% | 5 |
| 316 | prometheus/prometheus | 8 | 12% | 6 |

## Limits

- Only the 200 most recent PRs per repository: very active repositories cover a shorter time window.
- Configs are read at the default branch today; organisation-level Renovate configs and GitHub-side Dependabot security-update settings are invisible except through the PRs they produce.
- "Closed unmerged" includes PRs a bot closed itself because a newer version superseded them (common for Dependabot), not only PRs a maintainer rejected.
- Human authors are not recorded; only bot logins are kept in the published data.
- Bots are identified by login (dependabot, renovate, renovate-bot, mend-renovate); self-hosted Renovate under another account name is missed.
