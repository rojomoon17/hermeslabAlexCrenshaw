# Builds the expected kev-triage report from inputs\skill-articles and the KEV snapshot,
# prints it, and (optionally) compares it line by line with a report copied from the server.
# Written by Claude Code (answer key for the skill run). ASCII-only on purpose: Windows
# PowerShell 5.1 reads BOM-less .ps1 files as ANSI, so the en dash is built with [char]0x2013.
#
# Usage (from any folder):
#   powershell -ExecutionPolicy Bypass -File C:\Users\Alex\hermeslabAlexCrenshaw\runs\skill-run\check_report.ps1
#   powershell -ExecutionPolicy Bypass -File C:\Users\Alex\hermeslabAlexCrenshaw\runs\skill-run\check_report.ps1 -Report <path to kev_triage_report.txt>
param([string]$Report)

$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$kevJson = Get-Content (Join-Path $repo 'inputs\known_exploited_vulnerabilities.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$kev = @{}
foreach ($v in $kevJson.vulnerabilities) { $kev[$v.cveID] = $true }

$d = [char]0x2013
$rx = "(?i)cve[-$d]([0-9]{4})[-$d]([0-9]{4,7})(?![0-9])"

$rows = @(); $flagged = 0; $noId = @()
$files = Get-ChildItem (Join-Path $repo 'inputs\skill-articles\*.txt') | Sort-Object Name
foreach ($f in $files) {
    $text = [IO.File]::ReadAllText($f.FullName, [Text.Encoding]::UTF8)
    $ids = New-Object System.Collections.Generic.List[string]
    foreach ($m in [regex]::Matches($text, $rx)) {
        $id = 'CVE-' + $m.Groups[1].Value + '-' + $m.Groups[2].Value
        if (-not $ids.Contains($id)) { $ids.Add($id) }
    }
    $hits = @($ids | Where-Object { $kev.ContainsKey($_) })
    if ($ids.Count -eq 0) { $noId += $f.Name }
    $cves = if ($ids.Count) { $ids -join ', ' } else { 'none' }
    $inKev = if ($hits.Count) { $hits -join ', ' } else { 'none' }
    if ($hits.Count) { $status = 'FLAGGED'; $flagged++ } else { $status = 'NOT FLAGGED' }
    $rows += ('{0}: {1} | in KEV: {2} | {3}' -f $f.Name, $cves, $inKev, $status)
}

$expected = @(
    'KEV TRIAGE REPORT'
    ('Catalog version: ' + $kevJson.catalogVersion)
    ('Articles: ' + $files.Count)
    ('Flagged: ' + $flagged)
    ('Unflagged: ' + ($files.Count - $flagged))
    ''
) + $rows + @(
    ''
    'CAVEAT: no CVE ID does not mean not exploited.'
    ('No CVE ID found in: ' + $(if ($noId.Count) { $noId -join ', ' } else { 'none' }))
)

'--- expected report'
$expected
$bytes = [Text.Encoding]::UTF8.GetBytes(($expected -join "`n") + "`n")
$sha = [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($bytes)).Replace('-', '').ToLower()
'--- expected file (LF, one trailing newline): {0} bytes, sha256 {1}' -f $bytes.Length, $sha

if ($Report) {
    $actual = [IO.File]::ReadAllText((Resolve-Path $Report), [Text.Encoding]::UTF8) -replace "`r", ''
    $actual = $actual.TrimEnd("`n").Split("`n")
    '--- compare with ' + $Report
    $bad = 0
    $n = [Math]::Max($expected.Count, $actual.Count)
    for ($i = 0; $i -lt $n; $i++) {
        $e = if ($i -lt $expected.Count) { $expected[$i] } else { '<missing>' }
        $a = if ($i -lt $actual.Count) { $actual[$i] } else { '<missing>' }
        if ($e -ceq $a) { 'OK    {0,2}: {1}' -f ($i + 1), $a }
        else { $bad++; 'DIFF  {0,2}: expected: {1}' -f ($i + 1), $e; '            actual:   {0}' -f $a }
    }
    if ($bad) { "RESULT: $bad line(s) differ"; exit 1 } else { 'RESULT: all lines match'; exit 0 }
}
