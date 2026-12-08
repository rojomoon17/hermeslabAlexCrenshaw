# Hermes Lab — Alex Crenshaw

INF601 - Advanced Programming in Python · Hermes Lab

I used my Hermes agent, running in a container on the course server, to automate three multi-step tasks and to build a reusable skill. Everything is built around my final project, **Perception Check**, a news feed that flags cybersecurity articles about vulnerabilities on CISA's Known Exploited Vulnerabilities (KEV) list.

> **Status (Dec 8):** Tasks 1–3 and the skill are complete.

## 1. Agent online

- Hermes runs `hermes-3-llama-3.1-8b` (65K context) in my container. I reach it over Telegram (my own bot) and SSH.
- The bot token and allowed-user ID live only in `/opt/data/.env` on the server, never in this repo.
- `supervisord` starts the gateway automatically once the token is in `.env` and restarts it if it stops (`autorestart=true`).
- Screenshot: [`runs/bot_screenshot.png`](runs/bot_screenshot.png) — my bot answering `/status` (model, 65K context, session `…022741_413572b0`, the final skill run), below the end of that run.

  ![Hermes bot replying to /status in Telegram](runs/bot_screenshot.png)

## 2. The three automation tasks

Each task has an answer key I wrote before the run, a transcript of every round, and the final outputs in [`runs/`](runs/).

| # | Task | Result | Rounds |
|---|---|---|---|
| 1 | **KEV catalog report:** turn the KEV JSON into a Markdown report (version, totals, top 10 vendors, last 30 days, ransomware use) | [`kev_report.md`](runs/task1-kev-report/kev_report.md) matches the [answer key](runs/task1-kev-report/answer_key.md) | 22, in 4 sessions |
| 2 | **Article triage:** extract CVE IDs from 10 articles, check them against KEV, write a CSV, sort the files into `flagged/` and `unflagged/` | [`triage.csv`](runs/task2-article-triage/triage.csv) matches the [answer key](runs/task2-article-triage/answer_key.md) in every row (6 flagged, 4 unflagged) | 45, in 6 sessions |
| 3 | **Test fixtures:** generate NewsAPI- and GNews-shaped JSON from the articles, then a validator, then break a fixture on purpose | Both fixtures match the [answer key](runs/task3-fixtures/answer_key.md) byte for byte; the validator passes 10/10 and catches each deliberate break | 14, in 2 sessions |

The articles in [`inputs/articles/`](inputs/articles/) are fictional and contain deliberate edge cases: a lowercase ID, en-dash separators, a 6-digit ID, two IDs in one article, and exploited flaws with no ID.

**What went wrong** (details in each task's `transcript.md`):
- **Task 1:** wrong counts that looked right (jq counted fields instead of entries), invented values when a query failed, and claims of "verified" that weren't true. The final `kev_report.py` came from a later Hermes session that isn't in the Telegram exports.
- **Task 2:** for about two hours Hermes showed CSVs and fixes that existed only in its replies; the server showed `triage.py` had no KEV lookup at all. Then it stopped making real tool calls entirely. The cause was the large skills index in its system prompt: with the `skills` toolset removed from the Telegram config, real tool calls came back.
- **Task 3:** `write_file` calls were rejected as invalid JSON when the code had double quotes and `\n`; single-quoted Python with no backslashes fixed it. Three times it invented a whole result without calling any tool.

## 3. The skill: `kev-triage`

**What it does:** it reads a folder of article files, finds the local KEV snapshot, and writes a fixed-format report. The report has one line per article (the CVE IDs found, which are in KEV, and whether the article is flagged) and ends with the caveat **"no CVE ID does not mean not exploited"**, listing the articles that need a manual check. IDs are matched in any case, with a hyphen or an en dash, and with 4–7 digits, then normalized and deduplicated. These are the same rules Perception Check needs.

- **Files:** [`skill/kev-triage/`](skill/kev-triage/) (`SKILL.md` and `scripts/kev_triage.py`), copied from `/opt/data/skills/`. The run, the answer key and the Telegram export are in [`runs/skill-run/`](runs/skill-run/).
- **Invoked** with `/kev_triage <instruction>` in Telegram. The gateway inserts the whole SKILL.md into the message, so the `skills` toolset could stay off. A new skill is only recognized after a gateway restart.
- **Tested** on 4 new fictional articles in [`inputs/skill-articles/`](inputs/skill-articles/), each with an edge case.

**v1 → v2:**

| | [v1](runs/skill-run/SKILL_v1.md) | [v2](skill/kev-triage/SKILL.md) |
|---|---|---|
| Design | Steps in prose: find the KEV file, apply the regex, cross-reference, write the report | Find the KEV file, then run the helper script with the exact path found, and show its output |
| Run in a new conversation | **Failed:** Hermes wrote its own Python one-liners, which failed, and no report was written | **Passed:** the report matched the answer key byte for byte |

- **Why v1 failed:** it left the code to the model on every run. That code failed as invalid tool calls or as invalid Python.
- **What v2 changed:** the logic moved into a tested script, so the model only has to find the file, run the script and show the output.
- **One more fix:** in the first v2 run Hermes guessed the KEV path before `find` had answered. Its reply then showed an old report as if it were new. Step 2 now says to use the exact path from step 1 and never guess it.

## 4. How I directed the agent

**The loop:** I gave Hermes a goal and rules in one message. It made tool calls on the server. I checked the real files against my answer key, then sent one correction and repeated. When it went off track, these five things fixed it most often:

1. **Check the files, not the reply.** Hermes often reported results that weren't on disk. Reading the real file, re-running the script and checking its session log settled every disagreement.
2. **One small change per message.** Large rewrites failed or broke working code. Once a file grew, short edits (`patch`, or exact `sed` lines) worked better.
3. **Write code the tool call can carry.** Single quotes, no backslashes and no f-strings ended most of the invalid tool calls.
4. **Ask for proof a fake can't match.** Raw output, file sizes and hashes exposed invented results. I also confirmed that `/new` really started a new session, and moved old outputs aside before a test run.
5. **Change strategy when it loops.** I started a fresh session with a self-contained prompt, gave it a known-good reference, or, after two failed hints, gave it the exact line.

## 5. Hermes vs. Claude Code

On paper they're similar: both are harnesses around a model, with the same loop (plan, call a tool, read the result), terminal and file tools, approval before risky commands, and the same `SKILL.md` format. Hermes adds a memory that persists across sessions and a Telegram front end, and it runs a small 8B model on a server I don't control. Using them felt very different, though:

- **Trust.** I stopped trusting anything Hermes said it had done until I saw it on the server. Task 1 set the tone: Hermes reported its entry counts confidently, and they were wrong every time (it counted 12 fields per entry, then grepped its own report and got 57, then 47). Only my answer key of 45 caught them. Claude Code's results I mostly trusted and spot-checked.
- **Directing.** I started out giving Hermes hints so it would work out the fix itself, the way I'd guide a person. That proved too unreliable, so I switched to having Claude Code write exact, step-by-step prompts for Hermes. Claude Code could take a whole goal; Hermes needed one small, fully specified step at a time.
- **Pace.** Hermes was frustrating and slow: retries, long streamed replies, and failures that never showed in the chat. Each task took between 14 and 45 rounds.
- **What I'd use each for.** Claude Code for real work. Hermes only for small, well-defined jobs whose results I can check.

## 6. Connection to my final project: MCP server vs. Agent Skill

**I'm keeping the MCP server** from my Week-13 outline.

- **A skill only describes a procedure, and the model has to follow it.** Even v2 of my skill was only reliable once the logic moved into a script, and the model still guessed a path and presented an old report as new.
- **An MCP server enforces its rules in code.** It controls which tools exist, what they accept and what they return. Perception Check's agent feature works with user data, so its limits have to be enforced, not requested.
- **What carries over:** the CVE rules tested here go into the final project's extraction code, and the sample articles and Task 3 fixtures become its test data.

## Repo layout

```
inputs/    KEV snapshot (catalog 2026.12.03), articles/ (Tasks 2-3), skill-articles/ (skill)
runs/      task1-kev-report/ task2-article-triage/ task3-fixtures/ skill-run/
           (answer keys, transcripts, outputs, Telegram exports)
skill/     kev-triage/ (SKILL.md + scripts/kev_triage.py), copied from /opt/data/skills
```

## AI Usage

Prompts drafted by Claude Code are marked *(CC)* in each transcript. All scripts and outputs in `runs/` and `skill/` were written and run by Hermes on the server, except where noted below.

- **Hermes agent** (under my direction):
  - **Task 1:** wrote and ran `kev_report.py` and `count_script.py`, a helper that counted the wrong way.
  - **Task 2:** wrote and ran `triage.py`, which produced the CSV and folders.
  - **Task 3:** wrote and ran `generate_fixtures.py` and `validate_fixtures.py`, and ran the deliberate-break test.
  - **The skill:** wrote SKILL.md v1 and the helper script, applied the v2 changes, and ran the skill.
  - **Lines from Claude Code prompts:** in Tasks 2 and 3 and the skill, some lines came closely or exactly from *(CC)* prompts. Examples: the final Task 2 regex, the Task 3 check expressions, the `sed` and `cat >>` commands that finished the skill script, and the v2 step wording.
- **Claude Code:**
  - **Planning:** planned the lab with me (tasks, repo layout, README outline).
  - **Test material:** wrote the 14 fictional articles, the answer keys and their checker scripts (Tasks 2 and 3 and the skill), and the commands for the Task 1 answer key.
  - **Prompts:** drafted many of my prompts, marked *(CC)*.
  - **Checking Hermes:** checked Hermes's work on the server read-only after each step (files, re-runs, session history, logs). It traced the Task 2 tool-call failure to the skills index; I made the config change.
  - **Repo copies:** copied the final files and Telegram exports into the repo, after checking them for secrets.
  - **Writing:** wrote the transcripts from the exports and its checks, and drafted this README.
  - **Edits to Hermes's files:** added the required header to the repo copies of the two Task 1 scripts.
  - **Skill design:** proposed the v2 helper-script design and tested it with a private reference script that is not in the repo.
- **Me:**
  - Created the Telegram bot with BotFather and set up `/opt/data/.env` over SSH.
  - Set up user environment variables so Claude Code could connect to the container to verify and test Hermes's output.
  - Wrote the Task 1 goal and all 22 of its corrections myself.
  - Started by hinting so Hermes would find fixes itself. When that proved unreliable, I switched to exact prompts drafted by Claude Code.
  - Sent every message to Hermes, approved its commands, and managed sessions (`/new`, `/restart`, `/stop`, `/compress`).
  - Removed the `skills` toolset from the Telegram config and restarted the gateway.
  - Ran setup, copy and git commands in PowerShell; Claude Code drafted some of them and ran others directly.
  - Chose to keep the MCP server for my final project.
  - Wrote no code myself.
