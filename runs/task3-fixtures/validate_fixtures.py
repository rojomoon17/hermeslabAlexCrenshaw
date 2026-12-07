# INF601 - Advanced Programming in Python
# Alex Crenshaw
# Hermes Lab

import json, os, sys
from datetime import datetime

NEWS_TOP = {'status': str, 'totalResults': int, 'articles': list}
NEWS_ART = {'source': dict, 'author': (str, type(None)), 'title': str, 'description': str, 'url': str, 'urlToImage': str, 'publishedAt': str, 'content': str}
NEWS_SRC = {'id': (str, type(None)), 'name': str}
GN_TOP = {'totalArticles': int, 'articles': list}
GN_ART = {'title': str, 'description': str, 'content': str, 'url': str, 'image': str, 'publishedAt': str, 'source': dict}
GN_SRC = {'name': str, 'url': str}

FILES = [('newsapi_fixture.json', 'totalResults', NEWS_TOP, NEWS_ART, NEWS_SRC), ('gnews_fixture.json', 'totalArticles', GN_TOP, GN_ART, GN_SRC)]
results = []
ART = '/opt/data/work/task3/articles'
HEADLINES = []
for name in sorted(os.listdir(ART)):
    if not name.endswith('.txt'):
        continue
    with open(os.path.join(ART, name), encoding='utf-8') as f:
        lines = [line.strip() for line in f.readlines() if line.strip() and not line.startswith('[')]
        if lines:
            HEADLINES.append(lines[0])

def is_utc(value):
    try:
        datetime.strptime(value, '%Y-%m-%dT%H:%M:%SZ')
        return True
    except (TypeError, ValueError):
        return False

def check(fname, label, ok):
    results.append(ok)
    print('PASS' if ok else 'FAIL', fname + ':', label)

def has_types(obj, spec):
    return all(isinstance(obj.get(k), t) or (t is type(None) and obj.get(k) is None) for k, t in spec.items())

for fname, total_key, top, art, src in FILES:
    with open(fname, encoding='utf-8') as f:
        d = json.load(f)
        arts = d.get('articles', [])
        check(fname, 'keys and types', has_types(d, top) and all(has_types(a, art) and has_types(a['source'], src) for a in arts))
        check(fname, 'article count matches ' + total_key, d.get(total_key) == len(arts))
        check(fname, 'publishedAt is ISO 8601 UTC', all(is_utc(a.get('publishedAt')) for a in arts))
        check(fname, 'titles match article files', [a.get('title') for a in arts] == HEADLINES)
        urls = [a.get('url') for a in arts]
        check(fname, 'no duplicate URLs', len(urls) == len(set(urls)))

print('SUMMARY:', str(sum(results)) + '/' + str(len(results)), 'checks passed')
sys.exit(0 if all(results) else 1)