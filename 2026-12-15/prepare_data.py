#!/usr/bin/env python3
import json, os
from collections import Counter, OrderedDict

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, 'data', 'raw')

def load(name):
    with open(os.path.join(RAW, name), encoding='utf-8') as f:
        return json.load(f)

def apple_free(country):
    feed = load(f'{country}_free.json')['feed']
    meta = {x['trackId']: x for x in load(f'lookup_{country}.json')}
    rows = []
    for i, x in enumerate(feed['results'], 1):
        m = meta.get(int(x['id']), {})
        rows.append({
            'rank': i,
            'name': x['name'],
            'developer': x['artistName'],
            'genre': m.get('primaryGenreName', ''),
            'release_date': m.get('releaseDate', '')[:10],
            'rating_count': m.get('userRatingCount', 0),
            'avg_rating': round(m.get('averageUserRating', 0.0), 2),
            'price': m.get('price', None),
            'url': x.get('url', ''),
        })
    return {'updated': feed.get('updated'), 'rows': rows}

def apple_grossing(country):
    feed = load(f'{country}_topgrossingapplications.json')['feed']
    rows = []
    for i, x in enumerate(feed['entry'], 1):
        rows.append({
            'rank': i,
            'name': x['im:name']['label'],
            'developer': x['im:artist']['label'],
            'genre': x.get('category', {}).get('attributes', {}).get('label', ''),
            'url': (x.get('link', {}).get('attributes', {}).get('href', '') if isinstance(x.get('link', {}), dict) else (x.get('link', [{}])[0].get('attributes', {}).get('href', '') if isinstance(x.get('link', []), list) and x.get('link', []) else '')),
        })
    return {'updated': feed.get('updated', {}), 'rows': rows}

def xiaomi():
    rows = load('mi_top100.json')
    return [{'rank': i, 'name': n, 'genre': c, 'package': p} for i, (p, n, c, cid) in enumerate(rows, 1)]

data = OrderedDict()
data['meta'] = {
    'cutoff': '2026-12-15',
    'timezone': 'Asia/Shanghai',
    'app_store_source': 'Apple Marketing Tools RSS / iTunes RSS / iTunes Lookup API',
    'xiaomi_source': 'https://app.mi.com/topList',
}
data['ios'] = OrderedDict()
for c in ('us', 'cn'):
    data['ios'][c] = {
        'free': apple_free(c),
        'grossing': apple_grossing(c),
    }

data['xiaomi'] = xiaomi()

data['summary'] = {}
for c in ('us', 'cn'):
    rows = data['ios'][c]['free']['rows']
    genres = Counter(r['genre'] for r in rows)
    years = Counter(r['release_date'][:4] for r in rows)
    new26 = [r for r in rows if r['release_date'].startswith('2026')]
    new2526 = [r for r in rows if r['release_date'][:4] in ('2025', '2026')]
    data['summary'][c] = {
        'genre_top10': genres.most_common(10),
        'year_counts': dict(sorted(years.items())),
        'new_2026': new26,
        'new_2025_2026': new2526,
    }

mi = data['xiaomi']
data['summary']['xiaomi'] = {
    'genre_top10': Counter(r['genre'] for r in mi).most_common(10),
    'ai_labelled': [r for r in mi if 'AI' in r['name']],
}

with open(os.path.join(ROOT, 'data.json'), 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('meta', data['meta'])
for c in ('us', 'cn'):
    s = data['summary'][c]
    print(c, 'free rows', len(data['ios'][c]['free']['rows']),
          'grossing rows', len(data['ios'][c]['grossing']['rows']),
          'genres', s['genre_top10'], 'years', s['year_counts'],
          'new26', len(s['new_2026']), 'new2526', len(s['new_2025_2026']))
print('xiaomi', len(mi), data['summary']['xiaomi']['genre_top10'][:6], 'AI', [r['name'] for r in data['summary']['xiaomi']['ai_labelled']])
