# Hermes Lab — Alex Crenshaw

INF601 - Advanced Programming in Python · Hermes Lab

I used my Hermes agent, running in a container on the course server, to automate three multi-step tasks and to build a reusable skill. The tasks are built around my final project, **Perception Check**, a news feed that flags cybersecurity articles about vulnerabilities on CISA's Known Exploited Vulnerabilities (KEV) list.

> **Status (Dec 7):** Tasks 1, 2 and 3 complete · the skill not started. Sections marked TODO get filled in as the work happens.

## 1. Agent online

- Hermes runs in my container on the course server. I reach it over Telegram (my own bot) and SSH.
- Model: `hermes-3-llama-3.1-8b`, with a 65K-token context window (from `/status`).
- The Telegram bot token and allowed-user ID live only in `/opt/data/.env` inside the container. Neither is stored in this repo.
- TODO: screenshot of the bot replying (token and user ID not visible).

## 2. The three automation tasks

| # | Task | Status | Evidence |
|---|------|--------|----------|
| 1 | **KEV catalog report:** turn the CISA KEV JSON into a structured Markdown report | ✅ Done | [`runs/task1-kev-report/`](runs/task1-kev-report/) |
| 2 | **Article triage:** extract CVE IDs from 10 sample articles, check each against KEV, write a CSV, sort files into `flagged/` and `unflagged/` | ✅ Done | [`runs/task2-article-triage/`](runs/task2-article-triage/) |
| 3 | **Test-fixture generation:** generate NewsAPI- and GNews-shaped JSON from the sample articles, then validate it with a script | ✅ Done | [`runs/task3-fixtures/`](runs/task3-fixtures/) |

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

### Task 2 — Article triage ✅
**Goal:** for each of 10 articles, extract the CVE IDs, check each against the KEV catalog, write `triage.csv` (`file,cves,in_kev,flagged`), copy the article into `flagged/` or `unflagged/`, and verify the totals. The inputs are 10 fictional articles in [`inputs/articles/`](inputs/articles/), with deliberate edge cases: a 6-digit CVE ID, a lowercase ID, en-dash separators, two CVEs in one article, and two articles about exploited flaws that give **no** CVE ID.

**Result:** [`triage.py`](runs/task2-article-triage/triage.py) produces [`triage.csv`](runs/task2-article-triage/triage.csv) and the folders listed in [`folders.txt`](runs/task2-article-triage/folders.txt). It matches my [answer key](runs/task2-article-triage/answer_key.md) in every row: **6 flagged, 4 unflagged, 9 unique CVEs**, with all five edge cases handled (`cve-` in any case, `–` or `-` separators, 4–7 digit numbers, several IDs per article joined with `;`, and articles without an ID left unflagged). Re-running the script from another folder reproduced the CSV byte for byte.

**How it went:** 45 rounds over Dec 4 and Dec 7, in six Hermes sessions; the full list is in [`transcript.md`](runs/task2-article-triage/transcript.md), with Hermes's own message history in [`hermes_history.txt`](runs/task2-article-triage/hermes_history.txt). The main problems:
- **Invented results.** For about two hours on Dec 4, Hermes showed CSVs with TRUE/FALSE columns, fixes, line numbers and debug values (`'False'`, length `60`) that existed only in its replies. Its own tool output in the same turns said every article was `none`. A check of the server showed `triage.py` had never had a KEV lookup at all. The real files from that point are in [`before_reset/`](runs/task2-article-triage/before_reset/).
- **Tool calls that never ran.** It often printed a `write_file` call as JSON text, or showed code and said "updated" without writing it. From Dec 4 16:26 it stopped making real tool calls altogether, even in fresh sessions, and invented a directory listing with files that don't exist.
- **Edits that broke working code.** A regex fix for the lowercase ID broke six other rows; a `patch` tool stacked three copies of the same line; a full rewrite after `/new` replaced a 9/10 script with a broken one; `nonlocal` at module level; a CSV written to a file that was already closed.
- **Finding the cause but not acting.** Twice it named the right cause and then only re-ran the failing script, ignoring its own loop warnings.

**What fixed the tool calls:** the one reliable session had a much smaller system prompt (about 6.7K characters vs. 17K) because it had no skills index. Removing the `skills` toolset from the Telegram config brought real tool calls back in the next session. (Skills must be turned back on for the skill part of the lab.)

**What worked:** checking the files on the server after every step instead of trusting the reply; one small change per message; showing all 10 output lines every time so regressions can't hide; replacing the whole file with a known-good version when patches piled up, then switching to a short `patch` when the full file got too large for a valid tool call; making the backup the last command, chained with `&&`, so it only runs if everything succeeds; and, after two failed hints on the same line, giving the exact line.

### Task 3 — Test-fixture generation ✅
**Goal:** turn the same 10 articles into test fixtures for Perception Check: `newsapi_fixture.json` in the NewsAPI `/v2/everything` shape and `gnews_fixture.json` in the GNews `/v4/search` shape, then `validate_fixtures.py` to check both (keys and types, article count vs. total, ISO 8601 UTC dates, titles vs. the article files, no duplicate URLs), and finally break a fixture on purpose to prove the validator catches it. Every value is clearly fake (`example.com` URLs, fixed November dates), and the article text has to stay exactly as written, so the lowercase `cve-2026-20320` and the en-dash `CVE–2026–96951` survive for the final project's extractor to handle.

**Result:** [`generate_fixtures.py`](runs/task3-fixtures/generate_fixtures.py) writes both fixtures, and they match my [answer key](runs/task3-fixtures/answer_key.md) **byte for byte** (same SHA-256), with all 9 CVE IDs intact. [`validate_fixtures.py`](runs/task3-fixtures/validate_fixtures.py) prints 10/10 PASS on the real fixtures. In step 4, one broken date gave exactly one `FAIL`, `9/10` and exit code 1, and regenerating restored byte-identical files. The validator was also run against other deliberately broken copies (wrong total, wrong type, duplicate URL, wrong title), and each check failed when it should.

**How it went:** 14 rounds in two Hermes sessions on Dec 7; the full list is in [`transcript.md`](runs/task3-fixtures/transcript.md). The main problems:
- **Invalid tool calls from escaping.** The first `write_file`, for a script of only ~1,200 characters, was rejected five times as "Unrepairable tool_call arguments". The code was full of double quotes and `"\n"`, which the model has to escape inside the JSON tool call. Asking for single-quoted Python with no backslashes or f-strings fixed it: every later write worked, up to 2,338 bytes.
- **Invented results, three times.** In rounds 4, 10 and 13 it made no tool call at all and answered within seconds with output built from my prompt: a made-up `DeprecationWarning`, a fake 10/10, and a fake step 4 with the same "SHA-256" for two different files. The files on the server were unchanged each time.
- **Changing code it was told to write.** It rewrote the type check into a loop that crashed, then rewrote the whole file twice more without fixing the cause and pasted code into its replies. A rewrite also silently dropped the required header.
- **My own setup and reference mistakes.** I sent the first prompts before copying the articles to the server, and the reference hashes in the answer key were first built with Windows CRLF line endings, so Hermes's correct file looked wrong until the fields were compared.

**What worked:** single quotes and no backslashes in generated code; one step per message, with the step split again when it grew (the validator in two parts); a check command that shows something a fake can't easily match (file size, `head`, SHA-256); answering invented output with "you made no tool call; actually call it, never write the output yourself", which worked every time; naming the exact line and why it's wrong; and testing the validator against broken copies instead of trusting a row of PASS lines.

## 3. The skill: `kev-triage`

TODO: what it does, v1 → v2 and why, and a link to the run in [`runs/skill-run/`](runs/skill-run/). The skill files are in [`skill/`](skill/), copied from `/opt/data/skills/`.

## 4. How I directed the agent

Draft from Tasks 1–3; to be extended after the skill:
1. **Write an answer key first,** so every result can be checked independently.
2. **Give a goal, then watch the commands.** Ask for the exact command and the raw output whenever a number looks off.
3. **Correct without giving the answer.** Point at the symptom ("the list and the count disagree") and let it find the cause.
4. **Change strategy when it loops.** Stop jq and write a Python script; stop patching and rewrite the whole file; stop the session and start a fresh one.
5. **Save lessons as rules.** During Task 1, I had Hermes save output rules to its persistent memory: no code or file contents in replies, one-sentence summaries, replies under 10 lines, and checking results with short commands (`wc -l`, `head`, `py_compile`).
6. **Check the file system, not the reply.** In Task 2 the replies and the server disagreed again and again; only reading the actual file and re-running the script settled it.
7. **Keep each request and each edit small.** One change per message, all output lines shown, a short `patch` instead of a full rewrite once the file grows, and a backup that only happens after a successful run.
8. **Shape the code for the tool call.** In Task 3, single-quoted Python with no backslashes or f-strings avoided the invalid tool-call JSON that had blocked even small writes.
9. **Make fakes easy to spot, and test the tester.** Ask for output a fake can't easily match (sizes, hashes, `head`), confirm that `/new` really started a new session, and prove a validator can fail by running it on broken copies.

## 5. Hermes vs. Claude Code

TODO. Notes so far:
- **Similar:** the same propose → run tool → observe loop; file and terminal tools; command approval (Hermes's "Approved for session" and security scan vs. Claude Code's permission prompts).
- **Different:** Hermes keeps memory across sessions and is reachable from my phone over Telegram, but it runs a small 8B model on a shared server I don't control. That meant a small context window, truncated replies, slow streaming when the server was busy, and needing to manage context myself (`/compress`, `/new`, rules saved to memory).
- **Tool calling is fragile on a small model.** In Task 2 the 8B model sometimes wrote tool calls as plain text, so nothing ran and nothing reported an error. This happened consistently once the system prompt included a large skills index. Its harness also rejected long `write_file` calls as invalid JSON. Every request also fails once (HTTP 400, asking for 65,536 output tokens) before a retry succeeds.

## 6. Connection to my final project: MCP server vs. Agent Skill

TODO: confirm or revise the Week-13 choice (MCP server). Task 1 already argues for keeping the rules in code: the agent repeatedly reported unverified results, so per-user scoping and read-only limits should be enforced by a server, not left to the model to follow.

## Repo layout

```
inputs/    KEV snapshot (catalog 2026.12.03) and the sample articles
runs/      per-task transcripts, answer keys, outputs, and Telegram exports
skill/     the kev-triage skill copied from /opt/data/skills
```

## AI Usage

- **Hermes agent:** wrote and ran the Task 1 commands and `kev_report.py` (also `count_script.py`, a helper that counted the wrong way), producing `kev_report.md` across 3 sessions under my direction. In Task 2 it wrote and ran `triage.py` (extraction, KEV lookup, CSV, folder copies, totals) under my direction; some lines came from prompts I sent, as marked *(CC)* in the transcript (for example, the final regex pattern and the `global` fix). In Task 3 it wrote and ran `generate_fixtures.py` and `validate_fixtures.py`, produced both fixtures and ran the deliberate-break test, under my direction. The Task 3 prompts described the code closely (for example, the field rules, the type-spec dicts and the exact check expressions, all drafted by Claude Code and marked *(CC)*), and the line-22 fix and the header patch followed those prompts. TODO: the skill.
- **Claude Code:** helped plan the lab (task ideas, repo layout, README outline); supplied the PowerShell commands for the Task 1 answer key; suggested correction prompts during Task 1; summarized the Telegram exports into `transcript.md`; pulled the best-working script out of the chat log and tested it; wrote the 10 fictional sample articles for Task 2 (with CVEs chosen from the KEV snapshot); wrote the Task 2 answer key (`runs/task2-article-triage/answer_key.md`) and the PowerShell command that checks it; drafted the Task 2 Hermes prompts and SCP commands; checked the real Task 2 files over SSH (finding that the CSVs Hermes showed in chat were never on disk) and copied them into `runs/task2-article-triage/before_reset/` as evidence; exported Hermes's Task 2 session history read-only from `state.db` (`hermes_history.txt`) and summarized it, together with its SSH checks, into the Task 2 `transcript.md`; checked the server after each Hermes step on Dec 7 (files, re-runs, session history and logs, all read-only); traced the tool-call failures to the skills index in the system prompt and suggested removing the `skills` toolset (I made the config change and restarted the gateway); recovered earlier working versions of `triage.py` from its checks so I could give them back to Hermes; drafted the Dec 7 prompts, including the exact lines given after repeated failures; copied the final `triage.py`, `triage.csv` and folder listing into the repo; proposed the Task 3 fixture rules (field sources, placeholder URLs, fixed dates, validator checks and output format) and wrote the Task 3 answer key (`runs/task3-fixtures/answer_key.md`) and its checker script (`check_fixtures.ps1`); drafted the Task 3 setup commands and Hermes prompts (marked *(CC)* in its transcript); checked the server after each Task 3 step (files, re-runs of Hermes's scripts from `/tmp`, its validator on deliberately broken copies, session history and logs, all read-only) and wrote the Task 3 `transcript.md` from those checks; copied the final Task 3 scripts and fixtures into the repo; drafted the Task 3 write-up in this README and the findings and lessons in its transcript; and created this README's structure and drafts, including the Task 2 write-up.
- **Me:** TODO, in my own words: the goals and prompts I gave, the corrections I made, how I verified results, and what I changed or wrote myself.
