# Task 3 answer key (written before the agent ran)

Inputs: the same 10 fictional articles as Task 2 ([`inputs/articles/`](../../inputs/articles/)), copied to `/opt/data/work/task3/articles/` on the server.
Drafted by Claude Code from the article text, then checked with [`check_fixtures.ps1`](check_fixtures.ps1) against a reference build (kept outside the repo).

## Fixture rules (these fully determine the output)

Every article file looks like this: line 1 `[Fictional test article for INF601 Hermes Lab]`, a blank line, the headline, a blank line, one body paragraph. UTF-8, LF line endings.

| Field | Rule |
|---|---|
| Order | Articles sorted by file name, `01_…` to `10_…` |
| `stem` | File name without `.txt`, e.g. `01_fortinet` |
| `n` | The first two characters of the file name as a number (1–10) |
| `title` | The first non-blank line that doesn't start with `[`, stripped |
| `content` | The remaining non-blank lines joined with `\n`, stripped (here always the one body paragraph), **exactly as written**: no case changes or dash conversion |
| `description` | `content` up to and including its first `.` (the first sentence) |
| `url` | `https://example.com/articles/{stem}` |
| `urlToImage` (NewsAPI) / `image` (GNews) | `https://example.com/images/{stem}.jpg` |
| `publishedAt` | `2026-11-{n:02d}T12:00:00Z`, so 01 → `2026-11-01T12:00:00Z` … 10 → `2026-11-10T12:00:00Z` |
| NewsAPI `source` | `{"id": "example-news", "name": "Example News"}` |
| NewsAPI `author` | `"Test Author"` |
| GNews `source` | `{"name": "Example News", "url": "https://example.com"}` |
| `status` (NewsAPI) | `"ok"` |
| `totalResults` / `totalArticles` | `10` (= the number of articles) |
| Writing | `json.dump(data, f, indent=2, ensure_ascii=False)` to a file opened with `encoding="utf-8"`, no trailing newline |

Key order follows the real APIs:
- NewsAPI top level: `status, totalResults, articles`. Article: `source, author, title, description, url, urlToImage, publishedAt, content`
- GNews top level: `totalArticles, articles`. Article: `title, description, content, url, image, publishedAt, source`

## Expected articles

| n | stem | title | description (first sentence) | CVE in content, as written |
|---|---|---|---|---|
| 1 | 01_fortinet | Fortinet Urges Customers to Patch Actively Targeted Flaw | Fortinet has released updates for several products after reports that attackers are scanning for vulnerable devices. | CVE-2025-61624 |
| 2 | 02_cisco_asa | Attackers Hit Firewalls Through Cisco ASA Weakness | Several organizations reported intrusions that began at their perimeter firewalls this month. | CVE-2026-76418 |
| 3 | 03_apache_roller | Blogging Platform Flaw Exploited to Run Code on Servers | A deserialization bug in Apache Roller is being used to run commands on unpatched blog servers. | CVE-2026-129448 |
| 4 | 04_vendor_advisory | Monthly Advisory Fixes Medium-Severity Printer Bug | A printer firmware update released this week addresses CVE-2026-23117, a medium-severity issue in the device's web console. | CVE-2026-23117 |
| 5 | 05_research | University Researchers Disclose Smart Thermostat Weakness | A team of university researchers presented findings on a weakness in a popular smart thermostat, assigned CVE-2025-48810. | CVE-2025-48810 |
| 6 | 06_no_cve_vpn | Critical VPN Flaw Under Active Attack, Vendor Says | A major network security vendor warned that a critical flaw in its VPN appliances is being actively exploited. | none |
| 7 | 07_no_cve_ransomware | Ransomware Gang Targets Hospitals With Unpatched Software | A ransomware group has hit three regional hospitals in the past month, according to a joint statement from health officials. | none |
| 8 | 08_lowercase | Telecom Providers Rush to Fix BroadWorks Issue | Phone service providers are updating Cisco BroadWorks servers after a vulnerability, listed in one bulletin as cve-2026-20320, was seen in attacks. | cve-2026-20320 (lowercase, kept) |
| 9 | 09_en_dash | Windows Update Addresses Exploited Privilege Bug | This month's Windows update includes a fix for CVE–2026–96951, a vulnerability that lets a local attacker gain higher privileges. | CVE–2026–96951 (en dashes U+2013, kept) |
| 10 | 10_mixed | Office Suite Patch Covers Two Bugs, One Already Exploited | A new Microsoft Office update fixes two vulnerabilities. | CVE-2026-124194, CVE-2026-31902 |

`content` is the full body paragraph of each article (too long for the table). Across the 10 articles, `content` must contain all **9 CVE IDs, byte for byte** as in the article. Only 04, 05, 08 and 09 have a CVE in the first sentence, so `description` holds 4 of them, including the lowercase and en-dash ones.

### Example: article 01

NewsAPI (`newsapi_fixture.json` → `articles[0]`):
```json
{
  "source": {"id": "example-news", "name": "Example News"},
  "author": "Test Author",
  "title": "Fortinet Urges Customers to Patch Actively Targeted Flaw",
  "description": "Fortinet has released updates for several products after reports that attackers are scanning for vulnerable devices.",
  "url": "https://example.com/articles/01_fortinet",
  "urlToImage": "https://example.com/images/01_fortinet.jpg",
  "publishedAt": "2026-11-01T12:00:00Z",
  "content": "Fortinet has released updates for several products after reports … from the past two weeks."
}
```
GNews (`gnews_fixture.json` → `articles[0]`):
```json
{
  "title": "Fortinet Urges Customers to Patch Actively Targeted Flaw",
  "description": "Fortinet has released updates for several products after reports that attackers are scanning for vulnerable devices.",
  "content": "Fortinet has released updates for several products after reports … from the past two weeks.",
  "url": "https://example.com/articles/01_fortinet",
  "image": "https://example.com/images/01_fortinet.jpg",
  "publishedAt": "2026-11-01T12:00:00Z",
  "source": {"name": "Example News", "url": "https://example.com"}
}
```
(Shown compact, with `content` shortened here only; the real files use `indent=2` and the full paragraph.)

### Expected bytes (only if the writing rule above is followed exactly)

*Corrected Dec 7, 10:50 UTC:* the first version of this table had CRLF hashes from a Windows build of the reference (9,474 and 9,166 bytes). The values below are for LF line endings, as written on the server (see transcript round 6).

| File | Size | SHA-256 |
|---|---|---|
| `newsapi_fixture.json` | 9,339 bytes | `53196d9025f76483d204151fc31e3d81b4a1064bc87c69b7848857dd2bddb741` |
| `gnews_fixture.json` | 9,042 bytes | `65d73003e994941dcbc92927c45dc06989141203673556dca029da67778ba453` |

A different hash with all fields matching only means different formatting (indent, `\u2013` escapes instead of the raw `–`, a trailing newline, CRLF line endings). That's acceptable, but the fields are what count.

## Validator (`validate_fixtures.py`)

Five checks per file, in this order, one line each, then a summary. Exit code 0 if everything passes, 1 otherwise.

| # | Check | Passes when |
|---|---|---|
| 1 | keys and types | NewsAPI: `status` str, `totalResults` int, `articles` list; each article has all 8 keys, `source` is a dict with `id` (str or null) and `name` (str), `author` str or null, the other 6 are str. GNews: `totalArticles` int, `articles` list; each article has all 7 keys, `source` is a dict with `name` and `url` (str), the other 6 are str |
| 2 | article count matches totalResults / totalArticles | `len(articles) == total` |
| 3 | publishedAt is ISO 8601 UTC | every value parses with `datetime.strptime(v, "%Y-%m-%dT%H:%M:%SZ")` |
| 4 | titles match article files | the list of titles equals the headlines read from `articles/*.txt` in sorted order |
| 5 | no duplicate URLs | `len(set(urls)) == len(urls)` |

### Expected output, good fixtures (step 3)
```
PASS newsapi_fixture.json: keys and types
PASS newsapi_fixture.json: article count matches totalResults
PASS newsapi_fixture.json: publishedAt is ISO 8601 UTC
PASS newsapi_fixture.json: titles match article files
PASS newsapi_fixture.json: no duplicate URLs
PASS gnews_fixture.json: keys and types
PASS gnews_fixture.json: article count matches totalArticles
PASS gnews_fixture.json: publishedAt is ISO 8601 UTC
PASS gnews_fixture.json: titles match article files
PASS gnews_fixture.json: no duplicate URLs
SUMMARY: 10/10 checks passed
```
Exit code `0`.

### Expected output, deliberately broken (step 4)
The break: `sed -i 's/2026-11-01T12:00:00Z/2026-11-01 12:00/' newsapi_fixture.json` (one date without `T`, seconds and `Z`). Then:
```
PASS newsapi_fixture.json: keys and types
PASS newsapi_fixture.json: article count matches totalResults
FAIL newsapi_fixture.json: publishedAt is ISO 8601 UTC
PASS newsapi_fixture.json: titles match article files
PASS newsapi_fixture.json: no duplicate URLs
PASS gnews_fixture.json: keys and types
PASS gnews_fixture.json: article count matches totalArticles
PASS gnews_fixture.json: publishedAt is ISO 8601 UTC
PASS gnews_fixture.json: titles match article files
PASS gnews_fixture.json: no duplicate URLs
SUMMARY: 9/10 checks passed
```
Exit code `1`. Restore by re-running `generate_fixtures.py`, after which the validator must print 10/10 again (and the SHA-256 must match the value before the break).

## Traps the agent may hit

- **Reusing Task 2 code:** `.upper()` or dash conversion on the text turns `cve-2026-20320` into `CVE-…` and `CVE–2026–96951` into hyphens. The fixtures must keep the text **as written**; Perception Check's extractor is what should handle those cases.
- **Encoding:** reading without `encoding="utf-8"` can garble the en dash (Task 2 round 22 produced `�`).
- **The marker line:** taking line 1 as the title gives `[Fictional test article …]` for all 10.
- **Line numbers instead of rules:** `lines[2]`/`lines[4]` works for these files but breaks if a file has an extra blank line; "first non-blank line not starting with `[`" doesn't.
- **Invented values:** real-looking URLs, today's date or `datetime.now()` instead of the fixed placeholders, which also makes re-runs differ.
- **Hard-coded totals:** `totalResults: 10` typed in instead of `len(articles)`.
- **A validator that can't fail:** checks that only print PASS, or titles compared with themselves (fixture vs. fixture) instead of with the article files. Step 4 exists to catch this.
- **Breaking the only copy:** step 4 edits a fixture in place; regenerating restores it.

## How to check (PowerShell, from the repo root)

Copy the fixtures down (the server address and port come from my user environment variables, never from this repo), then run the checker:

```powershell
$srv = [Environment]::GetEnvironmentVariable('HERMES_SERVER','User'); $port = [Environment]::GetEnvironmentVariable('HERMES_PORT','User')
scp -P $port "hermes@${srv}:/opt/data/work/task3/*_fixture.json" runs\task3-fixtures\
powershell -ExecutionPolicy Bypass -File runs\task3-fixtures\check_fixtures.ps1 -NewsApi runs\task3-fixtures\newsapi_fixture.json -GNews runs\task3-fixtures\gnews_fixture.json
```

With no arguments it only prints the expected table. For each file it reports every field that differs from these rules, how many of the 9 CVE IDs appear verbatim in `content`, whether the en dash is stored raw, and whether the bytes match the reference hash.
