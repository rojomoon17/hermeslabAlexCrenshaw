# INF601 - Advanced Programming in Python
# Alex Crenshaw
# Hermes Lab

import json, os

ART = '/opt/data/work/task3/articles'
articles = []

for name in sorted(os.listdir(ART)):
    if not name.endswith('.txt'):
        continue
    with open(os.path.join(ART, name), encoding='utf-8') as f:
        lines = [line.strip() for line in f.readlines() if line.strip() and not line.startswith('[')]
        if lines:
            title = lines[0]
            content = chr(10).join(lines[1:])
            description = content[:content.index('.') + 1]
            stem = name[:-4]
            n = int(name[:2])
            published = '2026-11-' + str(n).zfill(2) + 'T12:00:00Z'
            articles.append({'source': {'id': 'example-news', 'name': 'Example News'}, 'author': 'Test Author', 'title': title, 'description': description, 'url': 'https://example.com/articles/' + stem, 'urlToImage': 'https://example.com/images/' + stem + '.jpg', 'publishedAt': published, 'content': content})
            print(stem, published, title)

if articles:
    data = {'status': 'ok', 'totalResults': len(articles), 'articles': articles}
    with open('newsapi_fixture.json', 'w', encoding='utf-8') as out:
        json.dump(data, out, indent=2, ensure_ascii=False)
    print('wrote newsapi_fixture.json with', len(articles), 'articles')
    gnews = [{'title': a['title'], 'description': a['description'], 'content': a['content'], 'url': a['url'], 'image': a['urlToImage'], 'publishedAt': a['publishedAt'], 'source': {'name': 'Example News', 'url': 'https://example.com'}} for a in articles]
    with open('gnews_fixture.json', 'w', encoding='utf-8') as out:
        json.dump({'totalArticles': len(gnews), 'articles': gnews}, out, indent=2, ensure_ascii=False)
    print('wrote gnews_fixture.json with', len(gnews), 'articles')