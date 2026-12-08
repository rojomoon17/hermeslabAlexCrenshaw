---
name: kev-triage
description: Extract CVE IDs from text files and flag those in a local CISA KEV snapshot, producing a fixed-format report.
---
# KEV Triage
Use this skill to extract CVE IDs from text files and flag those in a local CISA KEV snapshot, producing a fixed-format report.
## Steps
1. Locate the KEV file: use the path the user gives; otherwise run `find /opt/data/work -name known_exploited_vulnerabilities.json` and use the first result. Read `catalogVersion` and the `cveID` of every entry in `vulnerabilities`.
2. For each `.txt` file in the folder the user gives, sorted by name, find CVE IDs with this Python regex (any case, hyphen or en dash, 0-9{4} to 0-9{7}): (?i)cve[-–]([0-9]{4})[-–]([0-9]{4,7})(?![0-9])
3. Normalize each match to `CVE-YYYY-NNNN` (uppercase `CVE`, plain hyphens), keep the order of first appearance, and drop duplicates.
4. An article is `FLAGGED` if at least one of its CVE IDs is a `cveID` in the KEV file; otherwise it is `NOT FLAGGED`.
5. Write the report to `kev_triage_report.txt` in the work folder the user gives, then show it.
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
