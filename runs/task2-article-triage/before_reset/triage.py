# INF601 - Advanced Programming in Python
# Alex Crenshaw
# Hermes Lab

import os
import re

def extract_cves_from_articles():
    cve_pattern = re.compile(r'(cve|CVE)-\d{4}(-|–)\d{4,7}', re.IGNORECASE)
    article_directory = '/opt/data/work/task2/articles'
    
    for filename in sorted(os.listdir(article_directory)):
        if filename.endswith('.txt'):
            filepath = os.path.join(article_directory, filename)
            with open(filepath, 'r') as file:
                content = file.read()
                cves = cve_pattern.findall(content)
                
                # Ensure cves are strings
                cves = [cve for cve in cves if isinstance(cve, str)]
                
                if cves:
                    print(f'{filename},{",".join(cves)}')
                else:
                    print(f'{filename},none')
    
extract_cves_from_articles()