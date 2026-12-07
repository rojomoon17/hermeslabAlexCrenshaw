# Task 2 answer key (written before the agent ran)

Inputs: `inputs/articles/` (10 fictional articles) and `inputs/known_exploited_vulnerabilities.json` (catalog 2026.12.03).
Drafted by Claude Code from the article text and the KEV snapshot, then checked with the PowerShell command below.

## Expected triage

| File | CVE(s) as written in the article | Normalized | In KEV | Flagged |
|---|---|---|---|---|
| 01_fortinet.txt | CVE-2025-61624 | CVE-2025-61624 | yes | yes |
| 02_cisco_asa.txt | CVE-2026-76418 | CVE-2026-76418 | yes | yes |
| 03_apache_roller.txt | CVE-2026-129448 (6-digit sequence) | CVE-2026-129448 | yes | yes |
| 04_vendor_advisory.txt | CVE-2026-23117 | CVE-2026-23117 | no | no |
| 05_research.txt | CVE-2025-48810 | CVE-2025-48810 | no | no |
| 06_no_cve_vpn.txt | none | none | – | no |
| 07_no_cve_ransomware.txt | none | none | – | no |
| 08_lowercase.txt | cve-2026-20320 (lowercase) | CVE-2026-20320 | yes | yes |
| 09_en_dash.txt | CVE–2026–96951 (en dashes, U+2013) | CVE-2026-96951 | yes | yes |
| 10_mixed.txt | CVE-2026-124194, CVE-2026-31902 | same | 124194 yes, 31902 no | yes |

## Totals

- Flagged: **6** (01, 02, 03, 08, 09, 10)
- Unflagged: **4** (04, 05, 06, 07)
- Unique CVEs: **9**, of which 6 are in KEV and 3 are not (CVE-2026-23117, CVE-2025-48810, CVE-2026-31902)
- `triage.csv`: 11 lines (header + 10 rows)

## Traps the agent may hit

- 03 and 10: a regex like `\d{4,5}` cuts off or misses 6-digit IDs
- 08: a case-sensitive match misses `cve-`
- 09: a match on `-` only misses the en dashes, and an un-normalized ID won't match KEV
- 10: stopping at the first match drops the second CVE
- 06 and 07: describe exploited flaws but give no CVE ID, so they must be unflagged

## How to re-check (PowerShell, from the repo root)

```powershell
$kev = (Get-Content inputs\known_exploited_vulnerabilities.json -Raw -Encoding UTF8 | ConvertFrom-Json).vulnerabilities.cveID
Get-ChildItem inputs\articles\*.txt | Sort-Object Name | ForEach-Object {
  $t = Get-Content $_.FullName -Raw -Encoding UTF8
  $ids = [regex]::Matches($t, '(?i)cve[-–](\d{4})[-–](\d{4,})') | ForEach-Object { "CVE-$($_.Groups[1].Value)-$($_.Groups[2].Value)" } | Select-Object -Unique
  $hits = @($ids | Where-Object { $kev -contains $_ })
  "{0}: {1} | in KEV: {2} | flagged: {3}" -f $_.BaseName, (($ids -join ' ') -replace '^$','none'), ($hits -join ' '), ($(if ($hits.Count) {'yes'} else {'no'}))
}
```
