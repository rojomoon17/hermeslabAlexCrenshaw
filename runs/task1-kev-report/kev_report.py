# INF601 - Advanced Programming in Python
# Alex Crenshaw
# Hermes Lab

from datetime import datetime, timedelta
import json
def generate_report():
    with open('/opt/data/work/task1/known_exploited_vulnerabilities.json', 'r') as file:
        data = json.load(file)
    catalog_version = data['catalogVersion']
    release_date_str = data['dateReleased'].split('T')[0]
    release_date = datetime.strptime(release_date_str, '%Y-%m-%d')
    total_entries = len(data['vulnerabilities'])
    vendor_counts = {}
    for entry in data['vulnerabilities']:
        vendor = entry.get('vendorProject', 'unknown')
        vendor_counts[vendor] = vendor_counts.get(vendor, 0) + 1
    top_vendors = sorted(vendor_counts.items(), key=lambda x: (-x[1], x[0]))[:10]
    thirty_days_ago = release_date - timedelta(days=30)
    entries_added_recently = [
        entry for entry in data['vulnerabilities']
        if datetime.strptime(entry['dateAdded'], '%Y-%m-%d') >= thirty_days_ago
    ]
    count_entries = len(entries_added_recently)
    known_count = sum([entry['knownRansomwareCampaignUse'] == 'Known' for entry in data['vulnerabilities']])
    unknown_count = total_entries - known_count
    with open('kev_report.md', 'w') as report_file:
        report_file.write('# KEV Report\n\n')
        report_file.write(f'Catalog Version: `{catalog_version}`\n')
        report_file.write(f'Release Date: `{release_date_str}`\n\n')
        report_file.write(f'Total Entries: `{total_entries}`\n\n')
        report_file.write('Top 10 Vendors:\n\n')
        for vendor, count in top_vendors:
            report_file.write(f'- {vendor}: {count}\n')
        report_file.write(f'\nCount of entries added in the last 30 days: `{count_entries}`\n\n')
        report_file.write(f'\nRansomware Known/Unknown Counts:\n\n')
        report_file.write(f'- Known: `{known_count}`\n')
        report_file.write(f'- Unknown: `{unknown_count}`\n')
if __name__ == '__main__':
    generate_report()