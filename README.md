# depbots

Who runs Dependabot or Renovate, and what happens to the pull requests they open?

`depbots` takes the 3,000 most-starred non-archived GitHub repositories, reads their Dependabot and Renovate
configuration from the default branch, and follows the 200 most recent pull requests of each repository
(GraphQL) to see what happens to the ones the bots open.

Results (3 Dec 2026): [results/RESULTS.md](results/RESULTS.md).

## Headline numbers

- **29.4% have a dependabot.yml and 6.7% a Renovate config; 65% have neither** - yet 45% received bot PRs
  recently, and 450 repositories get Dependabot PRs (security updates) with no config at all.
- Dependabot mostly watches **GitHub Actions** (762 repositories) before npm (330) and pip (136); 54% group updates,
  31% use a cooldown, 7% switch version updates off.
- **Bot PRs are 7.9% of all PR traffic** (41,078 of 518,153).
- **Dependabot PRs are merged 44.9% of the time; Renovate PRs 78.0%** (humans in the same repositories: 51.1%).
  13.4% of Dependabot PRs are still open, **2,859 for more than 30 days**. Merged bot PRs land fast: median 11.5 h
  (Dependabot), 5.4 h (Renovate).
- Repositories split: of 1,020 with at least five recent bot PRs, 160 merge almost all and **251 merge almost none**
  (including AutoGPT, langflow, gemini-cli, PaddleOCR, tensorflow/models, openai-cookbook, strapi).
- Only 6% of bot PRs use GitHub auto-merge.

## Use

```bash
pip install -e .                          # PyYAML
GH_TOKEN=... depbots scan --repos repos.json   # repos.json from dockerfrom, or any list in that format
depbots analyze
```

## Limits

- 200 most recent PRs per repository; busy repositories cover a shorter window.
- "Closed unmerged" includes PRs a bot closed itself when a newer version superseded them.
- Org-level Renovate configs and Dependabot security-update settings are invisible except through their PRs.
- Only bot logins are stored; human authors are not recorded.

## License

MIT
