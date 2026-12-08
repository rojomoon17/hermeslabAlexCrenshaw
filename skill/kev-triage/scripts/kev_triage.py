# INF601 - Advanced Programming in Python
# Alex Crenshaw
# Hermes Lab

import json, os, re, sys

articles_dir, kev_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
kev = json.load(open(kev_path, encoding='utf-8'))
kev_ids = set(v['cveID'] for v in kev['vulnerabilities'])
d = chr(8211)
rx = re.compile('(?i)cve[-' + d + ']([0-9]{4})[-' + d + ']([0-9]{4,7})(?![0-9])')
names = sorted([f for f in os.listdir(articles_dir) if f.endswith('.txt')])

rows = []
no_id = []
flagged = 0
for name in names:
    with open(os.path.join(articles_dir, name), encoding='utf-8') as f:
        content = f.read()
        ids = []
        for match in rx.finditer(content):
            id_ = 'CVE-' + match.group(1) + '-' + match.group(2)
            if id_ not in ids:
                ids.append(id_)
        hits = [id_ for id_ in ids if id_ in kev_ids]
        rows.append(name + ': ' + (', '.join(ids) or 'none') + ' | in KEV: ' + (', '.join(hits) or 'none') + ' | ' + ('FLAGGED' if hits else 'NOT FLAGGED'))
        if not ids:
            no_id.append(name)
        if hits:
            flagged += 1

lines = ['KEV TRIAGE REPORT', 'Catalog version: ' + kev['catalogVersion'], 'Articles: ' + str(len(names)), 'Flagged: ' + str(flagged), 'Unflagged: ' + str(len(names) - flagged), ''] + rows + ['', 'CAVEAT: no CVE ID does not mean not exploited.', 'No CVE ID found in: ' + (', '.join(no_id) or 'none')]
report = chr(10).join(lines) + chr(10)
with open(out_path, 'w', encoding='utf-8', newline=chr(10)) as out:
    out.write(report)
print(report, end='')
