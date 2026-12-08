---
name: kev-triage
description: Extract CVE IDs from text files and flag those in a local CISA KEV snapshot, producing a fixed-format report.
---
# KEV Triage
Use this skill to extract CVE IDs from text files and flag those in a local CISA KEV snapshot, producing a fixed-format report.
## Steps
1. Locate the KEV file: use the path the user gives; otherwise run find /opt/data/work -name known_exploited_vulnerabilities.json and use the first line of its output. Never print the KEV entries into the chat.
2. Run the helper script with the terminal tool instead of writing any code yourself: python3 /opt/data/skills/kev-triage/scripts/kev_triage.py <articles folder> <the exact KEV path that step 1 printed; run step 1 first and never guess it> <work folder>/kev_triage_report.txt
3. What the script does: it finds CVE IDs with the regex (?i)cve[-–]([0-9]{4})[-–]([0-9]{4,7})(?![0-9]) (any case, hyphen or en dash, 4 to 7 digits), normalizes them to CVE-YYYY-NNNN without duplicates, flags an article if at least one ID is a cveID in the KEV file, and writes the report in the format below.
4. Show the report exactly as the script printed it. If the script fails, show the error and stop; never write the report yourself.
## Report format
```markdown
KEV TRIAGE REPORT
Catalog version: <catalogVersion>
Articles: <n>
Flagged: <n>
Unflagged: <n>

<file>: <CVE IDs joined with comma and space, or none> | in KEV: <IDs found in KEV, or none> | FLAGGED or NOT FLAGGED

CAVEAT: no CVE ID does not mean not exploited.
No CVE ID found in: <files with no CVE ID, or none>
```

## Caveat
An article with no CVE ID can still describe an exploited flaw, so it stays unflagged but must be listed on the No CVE ID found in line and reviewed by hand.
