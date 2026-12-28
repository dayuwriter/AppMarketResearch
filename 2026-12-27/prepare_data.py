#!/usr/bin/env python3
import json, os
from collections import Counter, OrderedDict

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, 'data', 'raw')
BASE = '/Users/a1-6/Desktop/应用市场调查/2026-12-18/data.json'

DEVICE_APPS = [
    'Netflix Game Controller', 'Aura Frames', 'tonies', 'Frameo', 'Skylight App', 'Oura',
    'Bambu Handy', 'Amazon Alexa', 'VIZIO Remote (Official)', 'Bose', 'Tin Can - Companion App',
    'Garmin Connect™', 'PlayStation App', 'Hatch Sleep', 'Roku Remote (Official)', 'Govee Home',
    'Yoto: Music, Stories, Sleep', 'Link to Windows', 'Sony | Sound Connect',
    'LEGO® Builder: 3D Instructions', 'Fahlo Animal Tracker', 'Ring - Always Home', 'SmartThings',
    'Amazon Kids Parent Dashboard', 'Connect IQ™ Store', 'JBL Headphones',
    'Nintendo Switch Parental Cont…',
]

def load(name):
    with open(os.path.join(RAW, name), encoding='utf-8') as f:
        return json.load(f)

def norm(name):
    n = name.strip()
    exact = {
        '个人所得税': '个税', '个人税费': '个税',
        'Free Fire x NARUTO SHIPPUDEN': 'Free Fire', 'Free Fire: Winterlands': 'Free Fire',
        'LinkedIn: Community & Network': 'LinkedIn', 'LinkedIn: Job Search & Career': 'LinkedIn',
    }
    if n in exact:
        return exact[n]
    for base in ('淘宝', '支付宝', '腾讯视频', '优酷视频', '咪咕视频', '最佳球会'):
        if n == base or n.startswith(base + '-') or n.startswith(base + ' - ') or n.startswith(base + '：'):
            return base
    if n.startswith('LinkedIn:'):
        return 'LinkedIn'
    return n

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
data['meta'] = {'cutoff': '2026-12-27', 'baseline': '2026-12-18', 'timezone': 'Asia/Shanghai',
                'scheduled_occurrence': '2026-12-26T22:27:00+08:00'}
data['ios'] = {c: {'free': apple_free(c), 'grossing': apple_grossing(c)} for c in ('us', 'cn')}
data['xiaomi'] = xiaomi()
data['us_device_companions'] = [r for r in data['ios']['us']['free']['rows'] if r['name'] in DEVICE_APPS]

with open(BASE, encoding='utf-8') as f:
    base = json.load(f)

summary = {}
for c in ('us', 'cn'):
    rows = data['ios'][c]['free']['rows']
    old_rows = base['ios'][c]['free']['rows']
    old_2026 = {r['name']: r for r in old_rows if r['release_date'].startswith('2026')}
    new_2026 = {r['name']: r for r in rows if r['release_date'].startswith('2026')}
    summary[c] = {
        'year_counts': dict(sorted(Counter(r['release_date'][:4] for r in rows).items())),
        'new_2026': [r for r in rows if r['release_date'].startswith('2026')],
        'new_2025_2026': [r for r in rows if r['release_date'][:4] in ('2025', '2026')],
        'new_2026_exits': [r for r in old_rows if r['name'] in old_2026 and r['name'] not in new_2026],
        'new_2026_entrants': [r for r in rows if r['name'] in new_2026 and r['name'] not in old_2026],
        'genres': Counter(r['genre'] for r in rows).most_common(10),
    }
data['summary'] = summary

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
        changes[c][kind] = {
            'entrants': entrants,
            'exits': exits,
            'top10_entrants': [r for r in new[:10] if r['base'] not in old_top10],
            'top10_exits': [r for r in old[:10] if norm(r['name']) not in new_top10],
        }
old_mi = {r['package']: r for r in base['xiaomi']}
new_mi = {r['package']: r for r in data['xiaomi']}
changes['xiaomi'] = {
    'entrants': [r for r in data['xiaomi'] if r['package'] not in old_mi],
    'exits': [r for r in base['xiaomi'] if r['package'] not in new_mi],
}
data['changes'] = changes

with open(os.path.join(ROOT, 'data.json'), 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('base', base['meta'])
print('device companions', len(data['us_device_companions']))
for c in ('us', 'cn'):
    s = summary[c]
    print(c, '2026', len(s['new_2026']), '2025-26', len(s['new_2025_2026']),
          '2026 exits', len(s['new_2026_exits']), '2026 entrants', len(s['new_2026_entrants']))
    for kind in ('free', 'grossing'):
        ch = changes[c][kind]
        print(' ', kind, 'entrants', len(ch['entrants']), 'exits', len(ch['exits']),
              'top10+', [r['base'] for r in ch['top10_entrants']],
              'top10-', [norm(r['name']) for r in ch['top10_exits']])
print('xiaomi', changes['xiaomi'])
