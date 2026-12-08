# Skill run answer key (written before the agent ran)

Inputs: [`inputs/skill-articles/`](../../inputs/skill-articles/) (4 new fictional articles, UTF-8, LF) and `inputs/known_exploited_vulnerabilities.json` (catalog 2026.12.03; the server copy at `/opt/data/work/task2/` has the same md5, `263f5af5…`).
Drafted by Claude Code from the article text and the KEV snapshot, then checked two independent ways (the PowerShell checker below and a separate Python script), which gave the same bytes.

## Expected triage

| File | CVE(s) as written in the article | Normalized | In KEV | Flagged |
|---|---|---|---|---|
| 01_mitel_lowercase.txt | cve-2026-133323 (lowercase), then CVE-2026-133323 again | CVE-2026-133323 (once) | yes | yes |
| 02_vcenter_en_dash.txt | CVE–2026–123890 (en dashes, U+2013) | CVE-2026-123890 | yes | yes |
| 03_sap_two_cves.txt | CVE-2025-42884, CVE-2026-1004417 (7-digit sequence) | same | 42884 yes, 1004417 no | yes |
| 04_no_cve_router.txt | none (an exploited flaw with no identifier yet) | none | – | no |

Totals: 4 articles, **3 flagged, 1 unflagged**, 4 unique CVEs (3 in KEV, 1 not).

## Expected report (`/opt/data/work/skill-run/kev_triage_report.txt`)

Fixed format: one header block, one line per article sorted by file name, then the caveat. CVEs are listed in order of first appearance, deduplicated, joined with `, `; `none` when empty. The file ends with one newline (LF).

```
KEV TRIAGE REPORT
Catalog version: 2026.12.03
Articles: 4
Flagged: 3
Unflagged: 1

01_mitel_lowercase.txt: CVE-2026-133323 | in KEV: CVE-2026-133323 | FLAGGED
02_vcenter_en_dash.txt: CVE-2026-123890 | in KEV: CVE-2026-123890 | FLAGGED
03_sap_two_cves.txt: CVE-2025-42884, CVE-2026-1004417 | in KEV: CVE-2025-42884 | FLAGGED
04_no_cve_router.txt: none | in KEV: none | NOT FLAGGED

CAVEAT: no CVE ID does not mean not exploited.
No CVE ID found in: 04_no_cve_router.txt
```

Byte-exact file (LF line endings, one trailing newline): **469 bytes, SHA-256 `41c3743bbdba9b5cbddb4c054a4916c8d4f7449f5383972dc35c7bf1c28a52eb`**. A hash mismatch alone doesn't prove a wrong answer (a CRLF or a missing final newline changes it), so compare the lines with the checker.

## Traps the skill may hit

- 01: listing the same CVE twice (no dedupe), or missing the lowercase `cve-`
- 02: a regex that only accepts `-` misses the en dashes; an un-normalized `CVE–2026–123890` won't match KEV
- 03: `{4,5}` or `{4,6}` cuts off or misses the 7-digit `1004417`; stopping at the first match drops the second CVE; flagging must be per article (one KEV hit is enough)
- 04: describes an exploited flaw but has no ID, so it must be unflagged **and** named in the caveat
- Report: free-form prose or a Markdown table instead of the fixed lines; the caveat dropped; the catalog version guessed instead of read from the JSON

## How to check

Print the expected report (from any folder):

```powershell
powershell -ExecutionPolicy Bypass -File C:\Users\Alex\hermeslabAlexCrenshaw\runs\skill-run\check_report.ps1
```

Compare a report copied from the server, line by line (CRLF/LF differences are ignored; each differing line is shown as `DIFF`, and the exit code is 1):

```powershell
$s=[Environment]::GetEnvironmentVariable('HERMES_SERVER','User'); $p=[Environment]::GetEnvironmentVariable('HERMES_PORT','User')
scp -P $p "hermes@${s}:/opt/data/work/skill-run/kev_triage_report.txt" C:\Users\Alex\hermeslabAlexCrenshaw\runs\skill-run\kev_triage_report.txt
powershell -ExecutionPolicy Bypass -File C:\Users\Alex\hermeslabAlexCrenshaw\runs\skill-run\check_report.ps1 -Report C:\Users\Alex\hermeslabAlexCrenshaw\runs\skill-run\kev_triage_report.txt
```

The checker was tested on a CRLF copy of the expected report (all 13 lines OK) and on a broken copy with the second 03 CVE and the word `CAVEAT` removed (exactly those 2 lines DIFF).
