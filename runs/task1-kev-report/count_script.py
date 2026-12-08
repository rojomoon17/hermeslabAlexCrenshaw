# INF601 - Advanced Programming in Python
# Alex Crenshaw
# Hermes Lab

import os

with open('/opt/data/work/task1/kev_report.md', 'r') as file:
    lines = file.readlines()
    count = 0
    in_entries_section = False
    for line in lines:
        if 'Entries Added in the Last 30 Days:' in line:
            in_entries_section = True
            continue
        if in_entries_section and line.startswith('- '):
            count += 1
    print(count)