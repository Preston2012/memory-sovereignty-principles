# AGENTS.md

For GPT working through the ChatGPT Codex connector. This is the memory sovereignty spec and benchmark; read README.md next.

## GPT access (S296)

Read gpt-silo/context/GPT_GUIDE.md first: the fleet, the rules everywhere, and how experiments and upgrades run. In this repository you may change only what the scope below allows, on a gpt/ or codex/ branch, through one pull request. Claude's merge check reads this block from main and refuses a pull request that touches anything else.

```gpt-scope
allow: benchmark/** principles/** tests/** docs/** README.md
deny: .github/** AGENTS.md
```
