# AGENTS.md

For GPT working through the ChatGPT Codex connector. This is the memory sovereignty spec and benchmark; read README.md next.

## GPT access (S296)

Read gpt-silo/OPERATING_BRIEF.md, then gpt-silo/context/GPT_GUIDE.md. This is a product or system repository, read-only for research (brief section 4). Write here only for an implementation task Preston explicitly authorized: on a gpt/ or codex/ branch, through one pull request, inside the scope below, with a line in its body that reads "Authorization: who, where and when, and the finding or family it transfers". Claude reviews and merges here, and the merge check reads this block from main and refuses a pull request outside the scope or without that line.

```gpt-scope
allow: benchmark/** principles/** tests/** docs/** README.md
deny: .github/** AGENTS.md
require: authorization
```
