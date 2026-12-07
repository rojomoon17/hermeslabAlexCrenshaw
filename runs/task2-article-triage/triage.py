# INF601 - Advanced Programming in Python
# Alex Crenshaw
# Hermes Lab
import re
import os
import glob
import json
import csv
import shutil

# Load known exploited vulnerabilities
with open('/opt/data/work/task2/known_exploited_vulnerabilities.json', 'r') as f:
    data = json.load(f)
kev_ids = set(entry['cveID'].upper().replace('\u2013', '-') for entry in data['vulnerabilities'])

# Create folders for flagged and unflagged articles
os.makedirs('/opt/data/work/task2/flagged', exist_ok=True)
os.makedirs('/opt/data/work/task2/unflagged', exist_ok=True)

# Write results to triage.csv
with open('/opt/data/work/task2/triage.csv', 'w', newline='') as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(['file', 'cves', 'in_kev', 'flagged'])

    flagged_count = 0
    unflagged_count = 0
    unique_cves = set()

    def triage_article(file_path):
        global flagged_count, unflagged_count, unique_cves
        with open(os.path.join('/opt/data/work/task2/articles', file_path), 'r') as file:
            content = file.read()
            cve_pattern = r'\bcve[-\u2013]\d{4}[-\u2013]\d{4,7}\b'
            matches = [match.replace('\u2013', '-') for match in re.findall(cve_pattern, content, flags=re.IGNORECASE)]
            if matches:
                formatted_matches = ';'.join(matches).upper()
                in_kev = ';'.join(['yes' if m.upper() in kev_ids else 'no' for m in matches])
                flagged = 'yes' if 'yes' in in_kev else 'no'
                writer.writerow([file_path, formatted_matches, in_kev, flagged])
                print(f'{file_path},{formatted_matches},{in_kev},{flagged}')
                if flagged == 'yes':
                    flagged_count += 1
                else:
                    unflagged_count += 1
                for cve in matches:
                    unique_cves.add(cve.upper())
            else:
                flagged = 'no'
                writer.writerow([file_path, 'none', 'none', flagged])
                print(f'{file_path},none,none,no')
                unflagged_count += 1
                for cve in matches:
                    unique_cves.add(cve.upper())

            if flagged == 'yes':
                shutil.copy2(os.path.join('/opt/data/work/task2/articles', file_path), '/opt/data/work/task2/flagged/')
            else:
                shutil.copy2(os.path.join('/opt/data/work/task2/articles', file_path), '/opt/data/work/task2/unflagged/')

    files = sorted(glob.glob('/opt/data/work/task2/articles/*.txt'))
    for file_path in files:
        file_name = os.path.basename(file_path)
        triage_article(file_name)

    print(f'Flagged: {flagged_count}')
    print(f'Unflagged: {unflagged_count}')
    print(f'Unique CVEs: {len(unique_cves)}')