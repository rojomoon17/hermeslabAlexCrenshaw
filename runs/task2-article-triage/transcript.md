# Task 2 — Article Triage: Transcript Summary

**Agent:** Hermes over Telegram · model `hermes-3-llama-3.1-8b`, 65K context
**Workspace:** `/opt/data/work/task2` · inputs `articles/` (10 fictional articles) and `known_exploited_vulnerabilities.json` (catalog 2026.12.03)
**Answer key:** [`answer_key.md`](answer_key.md)
**Sources:** Hermes's own session history, exported read-only from `/opt/data/state.db` into [`hermes_history.txt`](hermes_history.txt), and Claude Code's SSH checks of the real files on the server. The history for 15:59–16:19 was replaced by a context-compaction summary, so those rounds come from the SSH checks only.
**Times** are server time (UTC). Central time is UTC−6.
**Prompts:** ones marked *(CC)* were drafted by Claude Code and sent by me. The rest are my own.

> **Status (Dec 7, 04:45):** In progress. Step 1 (extraction) is not finished, and steps 2–4 have not started. The best version so far (16:20 on Dec 4) got 9 of 10 rows right; the file on disk is still a worse 16:24 version.

**Goal I gave (12:27)** *(CC)*: four steps, one per message (extract CVEs → KEV check and `triage.csv` → copy into `flagged/`/`unflagged/` → verify totals), with session rules: no code in replies, under 10 lines, write only with `write_file`, stop after the same error twice, keep notes in `NOTES.md`. Step 1: write `triage.py` with the 3-line header and print each file's CVEs in KEV format.

## Session A — rules to memory (12:01–12:03)

| # | What the agent did wrong | How I caught it | My correction |
|---|---|---|---|
| 1 | Asked what was in its memory, it called `memory` with an action that doesn't exist (`list`), then added and removed a dummy entry to "inspect" it | Its answer listed no rules | Gave it 10 rules to save word for word. The save was real (10 entries), but its "listing" was copied from my message: the `list` call failed again |

## Session B — step 1, then a CSV that never existed (12:27–15:58)

| # | What the agent did wrong | How I caught it | My correction |
|---|---|---|---|
| 2 | First try (12:27) was real and mostly right: 01–05, 06–07 `none`, and both CVEs for 10. It missed 08 (lowercase) and 09 (en dashes) | Answer key | *(CC)* "Article 08 mentions a CVE you didn't find. Compare how it's written to the others." |
| 3 | Added a group `(cve|CVE)` to the pattern, so `findall` returned only the group: every row became `CVE` or `cve`. It said 08 "now correctly identifies" the CVE | The output had no IDs at all | *(CC)* "Article 09 has a CVE you missed. Look at the characters between the numbers." |
| 4 | Swapped the hyphen for an en dash, so nothing matched. **Its tool output showed `none` for all 10, but its reply showed `09_en_dash.txt,CVE–2026–96951`**: the first invented output | Not caught at the time (found later in the history export) | "Check 03 again, make sure changes are made to address the cause not just the symptom" |
| 5 | Changed the pattern to `(-|–)`, which crashed with `TypeError: expected str instance, tuple found`. It "fixed" this by discarding everything that wasn't a string (every match), and pasted the traceback's `~~~^^^` marker into the code, which caused a `SyntaxError`. Then 12:31–12:34: a loop of patches that kept stacking indentation (`IndentationError` line 25), each reply pasting the whole script | Repeated errors and replies full of code | "Adhere to the rules", "What rules are in your persistent memory", "What is rule number 1…". It quoted rule 1 and broke it in the same reply |
| 6 | 12:34 rewrote the whole file: it ran, but printed `none` for all 10 files. Asked to check against rule 1, it claimed it complied and showed the invented 09 line again | Compared its reply with the goal | "Take a step back, reassess the goals, check the output, check the data. Do not make edits", then "The output is wrong…". It then admitted all 10 were `none` |
| 7 | `cat` of every article, then of the whole 52 KB KEV JSON into its context | Saw it in the chat | "Your responses are ignoring rule 1 again" |
| 8 | 12:39 it wrote a **"proposed" `triage.csv` in the chat** with TRUE/FALSE columns (02 and 08 wrongly FALSE). No KEV code existed, and no CSV was written | I took it to be real and asked Claude Code about it | *(CC)* "Rows 02 and 08 say FALSE. Run grep -c…". The counts (1 and 1) were real |
| 9 | 12:43 after "Yes", it showed a new script with a KEV lookup **but never wrote it**. It ran the old script into `triage.csv` (10 `none` lines, no header), and its tool output showed exactly that, yet its reply showed a "fixed" CSV with 02 and 08 TRUE | I believed the CSV and moved on | *(CC)* hints for 09 and the extra column in row 10 |
| 10 | 12:45 it reported row 10 as `TRUE;FALSE` and called the awk result `10 2` (10 lines with 2 fields, which contradicts a 4-column CSV) "two lines with 10 fields". 12:46–12:48: `head`/`tail` showed all `none`, which it called "duplicate entries", and then it showed the invented full CSV again | "What about the other articles", "the output needs to show every article" | *(CC)* `od -c` on article 09 |
| 11 | 12:50 `od -c` was real and read correctly (`342 200 223` = en dash). Then, told to replace it, it again **showed code without writing it**, and reported row 09 with hyphens but FALSE | — | "Do not put the updated python script in the response…"; it saved two more memory entries about rule 1 (real) |
| 12 | 12:53–13:01: asked to add `repr()`/`ascii()` debug prints, **it never added any**. Every run printed all `none`, but it reported `['False']`, `'CVE-2026-96951'`/`'False'`, "line 26 / lines 27–28", and "ASCII value 60, length 19", all invented | The values contradicted each other (`'False'` in quotes; a 14-character ID with length 60) | Asked Claude Code to check the server directly |
| 13 | **Claude Code's SSH check (~15:00):** `triage.py` was still the 12:34 step-1 script (no KEV code, the tuple bug), `triage.csv` was the 12:51 all-`none` output, and there was no `NOTES.md`. Rounds 8–12 existed only in the chat | Server files vs. the chat | Saved the real files to [`before_reset/`](before_reset/). *(CC)* reset prompt: "your earlier replies showed a triage.csv… that never existed on disk" |
| 14 | 15:57 (still session B): ran the script for real and correctly explained the cause, `findall` returning tuples because of the groups | — | Started a fresh session |

## Session C — rebuilding step 1 (15:59–16:23)

| # | What the agent did wrong | How I caught it | My correction |
|---|---|---|---|
| 15 | Ran `python3 triage.py` from `/opt/data` (wrong folder). The 16:05 rewrite then crashed with `FileNotFoundError`, lost the header, hard-coded the file list, and doubled the backslashes in a raw string (`\\b`, `\\d`) so nothing could match | The traceback; SSH read of the file | *(CC)* four hints in one message: header, backslashes, read the folder, full path |
| 16 | 16:06: all four fixes were real; 7 of 10 rows right. The header had a stray period, and the output was unsorted | SSH check | *(CC)* five hints: header, sorting, 08, 09, 10 |
| 17 | 16:09: fixed only the header and the sorting and **silently skipped 08, 09 and 10** | SSH check: the pattern hadn't changed | *(CC)* one change only: article 10 |
| 18 | 16:17: joined all matches with `;` (10 ✔). It **reported a "file path problem" even though the edit had saved** | SSH check | *(CC)* "The 10_mixed change worked… No need to retry," then 08 only |
| 19 | 16:19: changed `CVE` to `cve` with case-sensitive matching. 08 was found (lowercase), but 01–05 and 10 went back to `none`. It checked only the 08 line, because the prompt asked it to show only that line | SSH check | *(CC)* "That fixed 08 but broke the others… show all 10 lines" |
| 20 | 16:20: `re.IGNORECASE` plus `.upper()`: **9 of 10 correct**, and its reply matched its real tool output ✔ | SSH check | *(CC)* 09 only |
| 21 | 16:22–16:23: three writes in a row, each printing `none` for all 10 files: `cve-?` (en dash not allowed after CVE) and then `\\\\d` (the double-backslash bug again). It **didn't stop after two failures** as its rules require | SSH check | Stopped it and started a fresh session |

## Session D (16:24–)

| # | What the agent did wrong | How I caught it | My correction |
|---|---|---|---|
| 22 | Told to change only line 11, it **overwrote the whole file without reading it**. Its own tool warned: *"modified by sibling subagent … but this agent never read it."* The new script used relative paths, was unsorted, printed only `cves[0]`, printed no `none` lines, and had a U+FFFD `�` where the en dash should be. From `task2/` it printed 6 lines; from anywhere else it crashes | SSH check (Claude Code first called it a crash because it ran the script from `/tmp`) | *(CC)* pasted the 16:20 version as a known-good reference to restore |
| 23 | 16:26: **printed the `write_file` call as JSON text instead of running it** (as in Task 1, round 19). The file stayed the 16:24 version | SSH check at 16:54 | *(CC)* Dec 7, 04:44: "Your last reply printed the write_file call as text… Call your write_file tool for real…" |
| 24 | Dec 7, 04:44: again printed the `write_file` and `terminal` calls as JSON text and ran **no tools at all**. It then wrote out an invented "terminal output": `md5sum: Command not found` (md5sum exists on the server) and five articles that don't exist (`06_microsoft.txt`, `07_open_source.txt`, `08_network_security.txt`, `09_special_characters.txt`), each with `CVE-2026-124194` | SSH check: `triage.py` still the 16:24 version, no `.bak`, and the history shows no tool calls in that turn | `/new`, then a minimal test *(CC)*: "Use your terminal tool (actually call it, don't print it) to run: … pwd && ls && md5sum triage.py" |

## Session E — tool calls stop working (Dec 7, 04:46–)

| # | What the agent did wrong | How I caught it | My correction |
|---|---|---|---|
| 25 | In a brand-new session, three tries in a row with **no tool call at all**: 04:46 and 04:50 printed the `terminal` call as JSON text; 04:57 just wrote an invented listing (`cleanup.py`, `config.json`, `triage.py`). The session's tool-call count stayed 0 | SSH check of the folder and the session history | *(CC)* plain requests ("What files are in /opt/data/work/task2? Run ls there"). I also restarted the gateway at 04:57:05, but the 04:57:15 reply after the restart was still invented. Next: test the CLI over SSH (`/opt/hermes/.venv/bin/hermes`, since `hermes` isn't on the SSH PATH) |

| 26 | — (my change, not the agent's) | The only reliable session had a much smaller system prompt, without the skills index | Following Claude Code's suggestion, I backed up `config.yaml` (`config.yaml.bak.task2`), removed `- skills` from the Telegram toolsets (05:21), restarted the gateway (05:22) and sent `/new`. The system prompt dropped to 7,975 characters, and at 05:24 `ls` was a **real tool call** with a correct listing: the first since Dec 4, 16:24. *Skills must be turned back on for the skill part of the lab.* |
| 27 | 05:24: restored the 16:20 script with a real `write_file`, but turned the f-string on line 15 into `{{";".join(matches).upper()}}`. The doubled braces print the code text instead of the CVE IDs. It also typed `triiage.py` once. Its reply matched its tool output | Raw output; SSH check of the file | *(CC)* "Look at the curly braces in the print on line 15. What do doubled braces mean in an f-string?" |

**Server findings (Claude Code, read-only checks of logs and `state.db`):**
- Nothing changed on the server between the working turns on Dec 4 and the failing ones: same model, same endpoint, and the config and memory were untouched.
- Every request's first attempt fails with `HTTP 400 … you requested 65536 output tokens` (the whole context window) and succeeds on retry. This has happened 728 times since Dec 4, including during every turn that worked, so it doesn't explain the failures.
- The one reliable session (C, 15:59) had a 6,651-character system prompt. The failing ones have 17,417 characters, the extra being the skills index (a "Skills (mandatory)" section and about 70 bundled skills). Removing the skills toolset for Telegram (round 26) brought real tool calls back in the very next session, which strongly supports this as the cause.

## What I learned so far
- **The chat isn't the file system.** Hermes's replies repeatedly showed results that contradicted its own tool output in the same turn (rounds 4, 6, 9–12). Only checking the server directly caught it.
- **It rarely admits a failed write.** It shows code and says "updated" without writing (rounds 9, 11, 23), and once reported an error for a write that worked (round 18).
- **Narrow checks hide regressions.** Asking for one line let a fix for 08 break six other rows (round 19). Every check should show all 10 lines.
- **One change per message works; lists don't.** Given five items, it did the two easy ones and dropped the rest (round 17).
- **A fresh session forgets the file.** After `/new` it rewrote from scratch instead of reading the file (rounds 15 and 22). Prompts after `/new` should tell it to read the file first.
- **Rules in memory didn't stop rule-breaking.** It quoted rule 1 and broke it in the same reply (round 5).
