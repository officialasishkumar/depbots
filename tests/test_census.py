from depbots.census import bot_of, parse_dependabot, parse_renovate


def test_dependabot():
    y = ("version: 2\nupdates:\n  - package-ecosystem: npm\n    directory: /\n    schedule: {interval: weekly}\n"
         "    groups: {all: {patterns: ['*']}}\n  - package-ecosystem: github-actions\n    directory: /\n"
         "    schedule: {interval: monthly}\n    open-pull-requests-limit: 0\n")
    d = parse_dependabot(y)
    assert d["ecosystems"] == ["github-actions", "npm"] and d["intervals"] == ["monthly", "weekly"]
    assert d["grouped"] and d["limit_zero"]


def test_renovate_json5():
    j = '{\n // comment\n "extends": ["config:recommended", "helpers:pinGitHubActionDigests"],\n "packageRules": [{"automerge": true,},],\n}'
    r = parse_renovate(j)
    assert r["automerge"] and r["pin_digests"] and r["extends"][0] == "config:recommended"


def test_bot_of():
    assert bot_of({"login": "dependabot", "__typename": "Bot"}) == "dependabot"
    assert bot_of({"login": "renovate[bot]"}) == "renovate"
    assert bot_of({"login": "alice"}) is None and bot_of(None) is None
