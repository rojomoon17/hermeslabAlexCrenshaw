# Hermes Lab — Alex Crenshaw

INF601 - Advanced Programming in Python · Hermes Lab

I used my Hermes agent, running in a container on the course server, to automate three multi-step tasks and to build a reusable skill. The tasks are built around my final project, **Perception Check**, a news feed that flags cybersecurity articles about vulnerabilities on CISA's Known Exploited Vulnerabilities (KEV) list.

> **Status (Dec 4):** Task 1 complete · Task 2 inputs ready · Task 3 and the skill not started. Sections marked TODO get filled in as the work happens.

## 1. Agent online

- Hermes runs in my container on the course server. I reach it over Telegram (my own bot) and SSH.
- Model: `hermes-3-llama-3.1-8b`, with a 65K-token context window (from `/status`).
- The Telegram bot token and allowed-user ID live only in `/opt/data/.env` inside the container. Neither is stored in this repo.
- TODO: screenshot of the bot replying (token and user ID not visible).

## 2. The three automation tasks

| # | Task | Status | Evidence |
|---|------|--------|----------|
| 1 | **KEV catalog report:** turn the CISA KEV JSON into a structured Markdown report | ✅ Done | [`runs/task1-kev-report/`](runs/task1-kev-report/) |
| 2 | **Article triage:** extract CVE IDs from 10 sample articles, check each against KEV, write a CSV, sort files into `flagged/` and `unflagged/` | Inputs ready | [`runs/task2-article-triage/`](runs/task2-article-triage/) |
| 3 | **Test-fixture generation:** generate NewsAPI- and GNews-shaped JSON from the sample articles, then validate it with a script | Not started | [`runs/task3-fixtures/`](runs/task3-fixtures/) |

### Task 1 — KEV catalog report ✅
**Goal:** write `kev_report.md` with the catalog version and release date, total entries, top 10 vendors, entries added in the 30 days before release, and ransomware Known/Unknown counts.

**Result:** [`kev_report.md`](runs/task1-kev-report/kev_report.md), produced by [`kev_report.py`](runs/task1-kev-report/kev_report.py). It matches my [answer key](runs/task1-kev-report/answer_key.md) exactly: 1,811 entries, 45 added in the last 30 days, Known 362 / Unknown 1,449.

**How it went:** it took 4 Hermes sessions and 22 rounds of correction; the full list is in [`transcript.md`](runs/task1-kev-report/transcript.md). The main problems:
- **Wrong counts that looked right.** jq's `length` counted the fields in each entry (12) instead of the entries. Later the agent "counted" entries by grepping bullet lines in its own report, getting 57 and then 47.
- **Made-up values.** When a query failed, it wrote in placeholder or invented numbers (Known = 0) instead of reading the real field.
- **False claims of success.** It said results were verified or every section was present when they weren't.
- **Harness limits.** Repeated "Context length exceeded" and "Response truncated" errors; loops of nested jq quoting; a security scan that blocked writing the file with `python3 -c`; and file writes that were printed into the chat as text but never run.

**What worked:** checking every number against my own answer key; asking for the raw output or the exact command instead of saying "that's wrong"; making it explain an error before editing; and starting a fresh session with scoped rules instead of telling it to "continue".

The loop ended once I gave Hermes the working session-2 script as a reference and told it to "take a step back and assess the cause of the error"; it found that it was parsing the full timestamp as a date. TODO: how the final `kev_report.py` in this repo was put in place, and adding its header.

### Task 2 — Article triage
TODO. The inputs are 10 fictional articles in [`inputs/articles/`](inputs/articles/). They include deliberate edge cases: a 6-digit CVE ID, a lowercase ID, en-dash separators, two CVEs in one article, and two articles about exploited flaws that give **no** CVE ID.

### Task 3 — Test-fixture generation
TODO

## 3. The skill: `kev-triage`

TODO: what it does, v1 → v2 and why, and a link to the run in [`runs/skill-run/`](runs/skill-run/). The skill files are in [`skill/`](skill/), copied from `/opt/data/skills/`.

## 4. How I directed the agent

Draft from Task 1; to be extended:
1. **Write an answer key first,** so every result can be checked independently.
2. **Give a goal, then watch the commands.** Ask for the exact command and the raw output whenever a number looks off.
3. **Correct without giving the answer.** Point at the symptom ("the list and the count disagree") and let it find the cause.
4. **Change strategy when it loops.** Stop jq and write a Python script; stop patching and rewrite the whole file; stop the session and start a fresh one.
5. **Save lessons as rules.** During Task 1, I had Hermes save output rules to its persistent memory: no code or file contents in replies, one-sentence summaries, replies under 10 lines, and checking results with short commands (`wc -l`, `head`, `py_compile`).

## 5. Hermes vs. Claude Code

TODO. Notes so far:
- **Similar:** the same propose → run tool → observe loop; file and terminal tools; command approval (Hermes's "Approved for session" and security scan vs. Claude Code's permission prompts).
- **Different:** Hermes keeps memory across sessions and is reachable from my phone over Telegram, but it runs a small 8B model on a shared server I don't control. That meant a small context window, truncated replies, slow streaming when the server was busy, and needing to manage context myself (`/compress`, `/new`, rules saved to memory).

## 6. Connection to my final project: MCP server vs. Agent Skill

TODO: confirm or revise the Week-13 choice (MCP server). Task 1 already argues for keeping the rules in code: the agent repeatedly reported unverified results, so per-user scoping and read-only limits should be enforced by a server, not left to the model to follow.

## Repo layout

```
inputs/    KEV snapshot (catalog 2026.12.03) and the sample articles
runs/      per-task transcripts, answer keys, outputs, and Telegram exports
skill/     the kev-triage skill copied from /opt/data/skills
```

## AI Usage

- **Hermes agent:** wrote and ran the Task 1 commands and `kev_report.py` (also `count_script.py`, a helper that counted the wrong way), producing `kev_report.md` across 3 sessions under my direction. TODO: Tasks 2–3 and the skill.
- **Claude Code:** helped plan the lab (task ideas, repo layout, README outline); supplied the PowerShell commands for the Task 1 answer key; suggested correction prompts during Task 1; summarized the Telegram exports into `transcript.md`; pulled the best-working script out of the chat log and tested it; wrote the 10 fictional sample articles for Task 2 (with CVEs chosen from the KEV snapshot); wrote the Task 2 answer key (`runs/task2-article-triage/answer_key.md`) and the PowerShell command that checks it; drafted the Task 2 Hermes prompts and SCP commands; checked the real Task 2 files over SSH (finding that the CSVs Hermes showed in chat were never on disk) and copied them into `runs/task2-article-triage/before_reset/` as evidence; exported Hermes's Task 2 session history read-only from `state.db` (`hermes_history.txt`) and summarized it, together with its SSH checks, into the Task 2 `transcript.md`; and created this README's structure and drafts.
- **Me:** TODO, in my own words: the goals and prompts I gave, the corrections I made, how I verified results, and what I changed or wrote myself.
