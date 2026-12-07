# INF601 - Advanced Programming in Python
# Alex Crenshaw
# Hermes Lab
#
# Task 3 answer-key checker (written by Claude Code; see README "AI Usage").
# Rebuilds the expected fixture values from inputs/articles using the rules in
# answer_key.md and compares them with fixture files copied from the server.
#
#   .\runs\task3-fixtures\check_fixtures.ps1                     # print the expected table only
#   .\runs\task3-fixtures\check_fixtures.ps1 -NewsApi <file> -GNews <file>
param([string]$NewsApi, [string]$GNews)

$utf8 = New-Object System.Text.UTF8Encoding($false)
$dash = [string][char]0x2013
$cveRx = '(?i)cve[-' + $dash + ']\d{4}[-' + $dash + ']\d{4,}'
$artDir = Join-Path $PSScriptRoot '..\..\inputs\articles'
$expectedHash = @{
    newsapi = '53196D9025F76483D204151FC31E3D81B4A1064BC87C69B7848857DD2BDDB741'
    gnews   = '65D73003E994941DCBC92927C45DC06989141203673556DCA029DA67778BA453'
}

# ---- expected values, built from the article files ----
$expected = foreach ($f in Get-ChildItem (Join-Path $artDir '*.txt') | Sort-Object Name) {
    $lines = [IO.File]::ReadAllLines($f.FullName, $utf8) | ForEach-Object { $_.Trim() } |
        Where-Object { $_ -ne '' -and -not $_.StartsWith('[') }
    $title = $lines[0]
    $content = ($lines | Select-Object -Skip 1) -join "`n"
    $stem = $f.BaseName
    $n = [int]$stem.Substring(0, 2)
    [pscustomobject]@{
        stem        = $stem
        title       = $title
        description = $content.Substring(0, $content.IndexOf('.') + 1)
        content     = $content
        url         = "https://example.com/articles/$stem"
        image       = "https://example.com/images/$stem.jpg"
        publishedAt = ('2026-11-{0:D2}T12:00:00Z' -f $n)
        cves        = @([regex]::Matches($content, $cveRx) | ForEach-Object { $_.Value })
    }
}

Write-Host "Expected articles (order = sorted file names):"
$expected | Select-Object stem, publishedAt, @{n='cves (as written)'; e={ if ($_.cves.Count) { $_.cves -join ', ' } else { 'none' } }}, title |
    Format-Table -AutoSize | Out-String -Width 200 | Write-Host

function Compare-Field($errs, $where, $name, $want, $got) {
    if (-not [string]::Equals([string]$want, [string]$got, [StringComparison]::Ordinal) -or ($null -eq $want) -ne ($null -eq $got)) {
        $errs.Add(("{0}.{1}: expected [{2}] got [{3}]" -f $where, $name, $want, $got)) | Out-Null
    }
}

function Test-Fixture($path, $kind) {
    Write-Host "=== $kind : $path"
    if (-not (Test-Path $path)) { Write-Host "  missing file"; return }
    $raw = [IO.File]::ReadAllText((Resolve-Path $path), $utf8)
    try { $j = $raw | ConvertFrom-Json } catch { Write-Host "  NOT VALID JSON: $_"; return }
    $errs = New-Object System.Collections.ArrayList

    if ($kind -eq 'newsapi') {
        $topWant = @('status', 'totalResults', 'articles')
        Compare-Field $errs 'top' 'status' 'ok' $j.status
        Compare-Field $errs 'top' 'totalResults' 10 $j.totalResults
        $artKeys = @('source', 'author', 'title', 'description', 'url', 'urlToImage', 'publishedAt', 'content')
    } else {
        $topWant = @('totalArticles', 'articles')
        Compare-Field $errs 'top' 'totalArticles' 10 $j.totalArticles
        $artKeys = @('title', 'description', 'content', 'url', 'image', 'publishedAt', 'source')
    }
    $topGot = @($j.PSObject.Properties.Name)
    if (($topGot -join ',') -ne ($topWant -join ',')) { $errs.Add("top-level keys: expected [$($topWant -join ', ')] got [$($topGot -join ', ')]") | Out-Null }

    $arts = @($j.articles)
    if ($arts.Count -ne $expected.Count) { $errs.Add("articles: expected $($expected.Count) got $($arts.Count)") | Out-Null }
    $cveOk = 0; $cveAll = 0
    for ($i = 0; $i -lt [Math]::Min($arts.Count, $expected.Count); $i++) {
        $a = $arts[$i]; $e = $expected[$i]; $w = "articles[$i] ($($e.stem))"
        $got = @($a.PSObject.Properties.Name)
        if (($got -join ',') -ne ($artKeys -join ',')) { $errs.Add("${w} keys: expected [$($artKeys -join ', ')] got [$($got -join ', ')]") | Out-Null }
        foreach ($k in 'title', 'description', 'content', 'url', 'publishedAt') { Compare-Field $errs $w $k $e.$k $a.$k }
        if ($kind -eq 'newsapi') {
            Compare-Field $errs $w 'urlToImage' $e.image $a.urlToImage
            Compare-Field $errs $w 'author' 'Test Author' $a.author
            Compare-Field $errs $w 'source.id' 'example-news' $a.source.id
            Compare-Field $errs $w 'source.name' 'Example News' $a.source.name
        } else {
            Compare-Field $errs $w 'image' $e.image $a.image
            Compare-Field $errs $w 'source.name' 'Example News' $a.source.name
            Compare-Field $errs $w 'source.url' 'https://example.com' $a.source.url
        }
        foreach ($c in $e.cves) { $cveAll++; if (([string]$a.content).Contains($c)) { $cveOk++ } else { $errs.Add("${w}: CVE '$c' not found verbatim in content") | Out-Null } }
    }

    if ($errs.Count -eq 0) { Write-Host "  fields: all match the answer key" -ForegroundColor Green }
    else { Write-Host "  fields: $($errs.Count) difference(s)" -ForegroundColor Red; $errs | ForEach-Object { Write-Host "   - $_" } }
    Write-Host "  CVE IDs intact in content: $cveOk/$cveAll"
    Write-Host ("  raw en dash in file (ensure_ascii=False): {0}" -f $raw.Contains($dash))
    $h = (Get-FileHash $path -Algorithm SHA256).Hash
    if ($h -eq $expectedHash[$kind]) { Write-Host "  SHA-256: identical to the reference bytes" -ForegroundColor Green }
    else { Write-Host "  SHA-256: differs from the reference (fine if fields match; means formatting differs, e.g. indent or trailing newline)" }
}

if ($NewsApi) { Test-Fixture $NewsApi 'newsapi' }
if ($GNews) { Test-Fixture $GNews 'gnews' }
