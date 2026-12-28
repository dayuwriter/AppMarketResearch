#!/usr/bin/env python3
import json, os, re
from collections import Counter, OrderedDict

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, 'data', 'raw')
BASE = '/Users/a1-6/Desktop/应用市场调查/2026-12-15/data.json'

def load(name):
    with open(os.path.join(RAW, name), encoding='utf-8') as f:
        return json.load(f)

def norm(name):
    n = name.strip()
    for base in ('Free Fire', 'LinkedIn', '优酷视频', '咪咕视频', '淘宝'):
        if n.startswith(base):
            return base
    # split on common title separators, but keep base names intact
    n = re.split(r' - |：|:', n)[0]
    return n.strip()

def apple_free(country):
    feed = load(f'{country}_free.json')['feed']
    meta = {x['trackId']: x for x in load(f'lookup_{country}.json')}
    rows = []
    for i, x in enumerate(feed['results'], 1):
        m = meta.get(int(x['id']), {})
        rows.append({
            'rank': i, 'name': x['name'], 'base': norm(x['name']),
            'developer': x['artistName'], 'genre': m.get('primaryGenreName', ''),
            'release_date': m.get('releaseDate', '')[:10],
            'rating_count': m.get('userRatingCount', 0),
            'avg_rating': round(m.get('averageUserRating', 0.0), 2),
            'url': x.get('url', ''),
        })
    return {'updated': feed.get('updated'), 'rows': rows}

def apple_grossing(country):
    feed = load(f'{country}_topgrossingapplications.json')['feed']
    rows = []
    for i, x in enumerate(feed['entry'], 1):
        rows.append({
            'rank': i, 'name': x['im:name']['label'], 'base': norm(x['im:name']['label']),
            'developer': x['im:artist']['label'],
            'genre': x.get('category', {}).get('attributes', {}).get('label', ''),
            'url': x.get('link', {}).get('attributes', {}).get('href', '') if isinstance(x.get('link', {}), dict) else '',
        })
    return {'updated': feed.get('updated', {}), 'rows': rows}

def xiaomi():
    rows = load('mi_top100.json')
    return [{'rank': i, 'name': n, 'genre': c, 'package': p} for i, (p, n, c, cid) in enumerate(rows, 1)]

data = OrderedDict()
data['meta'] = {'cutoff': '2026-12-18', 'baseline': '2026-12-15', 'timezone': 'Asia/Shanghai'}
data['ios'] = {c: {'free': apple_free(c), 'grossing': apple_grossing(c)} for c in ('us', 'cn')}
data['xiaomi'] = xiaomi()

with open(BASE, encoding='utf-8') as f:
    base = json.load(f)

# Baseline names normalized
base_norm = {}
for c in ('us', 'cn'):
    base_norm[c] = {}
    for kind in ('free', 'grossing'):
        base_norm[c][kind] = [norm(r['name']) for r in base['ios'][c][kind]['rows']]

# Derived summary
summary = {}
for c in ('us', 'cn'):
    rows = data['ios'][c]['free']['rows']
    summary[c] = {
        'year_counts': dict(sorted(Counter(r['release_date'][:4] for r in rows).items())),
        'new_2026': [r for r in rows if r['release_date'].startswith('2026')],
        'new_2025_2026': [r for r in rows if r['release_date'][:4] in ('2025', '2026')],
        'genres': Counter(r['genre'] for r in rows).most_common(10),
    }
data['summary'] = summary

# Changes
changes = {'us': {}, 'cn': {}, 'xiaomi': {}}
for c in ('us', 'cn'):
    for kind in ('free', 'grossing'):
        old = base['ios'][c][kind]['rows']
        new = data['ios'][c][kind]['rows']
        old_bases = {norm(r['name']): r for r in old}
        new_bases = {norm(r['name']): r for r in new}
        entrants = [r for r in new if r['base'] not in old_bases]
        exits = [r for r in old if norm(r['name']) not in new_bases]
        old_top10 = {norm(r['name']) for r in old[:10]}
        new_top10 = {norm(r['name']) for r in new[:10]}
        top10_entrants = [r for r in new[:10] if r['base'] not in old_top10]
        top10_exits = [r for r in old[:10] if norm(r['name']) not in new_top10]
        changes[c][kind] = {
            'entrants': entrants,
            'exits': exits,
            'top10_entrants': top10_entrants,
            'top10_exits': top10_exits,
        }
# Xiaomi changes
old_mi = {r['package']: r for r in base['xiaomi']}
new_mi = {r['package']: r for r in data['xiaomi']}
changes['xiaomi'] = {
    'entrants': [r for r in data['xiaomi'] if r['package'] not in old_mi],
    'exits': [r for r in base['xiaomi'] if r['package'] not in new_mi],
}
data['changes'] = changes

with open(os.path.join(ROOT, 'data.json'), 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('base meta', base['meta'])
for c in ('us', 'cn'):
    s = data['summary'][c]
    print(c, '2026', len(s['new_2026']), '2025-26', len(s['new_2025_2026']))
    for kind in ('free', 'grossing'):
        ch = changes[c][kind]
        print(' ', kind, 'entrants', len(ch['entrants']), 'exits', len(ch['exits']),
              'top10+', [r['base'] for r in ch['top10_entrants']],
              'top10-', [norm(r['name']) for r in ch['top10_exits']])
print('xiaomi entrants', changes['xiaomi']['entrants'])
print('xiaomi exits', changes['xiaomi']['exits'])
