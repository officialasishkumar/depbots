# Talk: who actually merges the bot's pull requests?

## Title

**Who Merges the Bot's Pull Requests? Dependabot and Renovate in 3,000 Popular Repos**

## Abstract (~900 characters)

Turning on Dependabot takes one file. Keeping up with what it opens is another matter. I read the dependency-bot
configuration of the 3,000 most-starred GitHub repositories and followed 518,000 recent pull requests to see what
happens to the 41,000 that bots opened. Only 35% of the repositories configure a bot, yet 45% receive bot PRs.
Dependabot's pull requests are merged 45% of the time and Renovate's 78%; thousands sit open for over a month,
and a quarter of active repositories merge almost none - including some of the most popular AI projects. The talk
shows what separates the teams that keep up (grouping, cooldowns, schedules, auto-merge for safe updates, digest
pinning) from those drowning in noise, how this connects to supply-chain attacks that ride on fast upgrades, and a
configuration you can copy for .NET, npm and GitHub Actions. The tool and data are open source.

## Key numbers

- 3,000 repos: Dependabot config 29.4%, Renovate 6.7%, neither 65.2%; bot PRs seen in 45.1%.
- 41,078 bot PRs of 518,153 (7.9%). Dependabot merged 44.9% / closed 41.7% / open 13.4%; Renovate merged 78.0%.
- Median hours to merge: Dependabot 11.5, Renovate 5.4, humans 10.0; 2,859 Dependabot PRs open > 30 days.
- 1,020 repos with >= 5 bot PRs: 160 merge >= 90%, 251 merge <= 10%; auto-merge on 6% of bot PRs.
