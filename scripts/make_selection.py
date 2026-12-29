# -*- coding: utf-8 -*-
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_library import tag_for, clean_filename
import selection_config as C

ARCH = Path('/tmp/fp-archive')
CUTOFF = '2023-03-14'
D = json.load(open(ARCH / 'fp-all-publish-parsed.json'))
ARTS = D['articles']

def find(year, sub):
    hits = [a for a in ARTS if a['date'][:4] == year and sub in a['title'] and not a.get('is_deleted')]
    if len(hits) != 1:
        raise SystemExit(f'[{year}] match {len(hits)} for {sub!r}: ' + ' | '.join(h['title'] for h in hits[:5]))
    return hits[0]

def names_join(names):
    return '_'.join(clean_filename(n) for n in names)

out = []
seen_urls = {}
for year, sel in [('2022', C.SEL_2022), ('2023', C.SEL_2023), ('2024', C.SEL_2024), ('2025', C.SEL_2025)]:
    for e in sel:
        a = find(year, e['title'])
        if a['date'] < CUTOFF:
            continue
        t = e['type']
        team = clean_filename(e.get('team') or '')
        if t == 'interview':
            names = e.get('interviewees') or e.get('entrepreneurs') or []
            base = team or (e.get('slug') or a['title'][:12])
            fn = f"对话_{base}_{names_join(names)}_{a['date']}.md"
            path = f"interviews/{year}/{fn}"
        elif t == 'talk':
            names = e.get('interviewees') or []
            if team:
                fn = f"演讲_{team}_{names_join(names)}_{a['date']}.md"
            else:
                fn = f"演讲_{names_join(names)}_{a['date']}.md"
            path = f"talks/{year}/{fn}"
        elif t == 'roundtable':
            path = f"roundtables/{year}/圆桌_{clean_filename(e['slug'])}_{a['date']}.md"
        elif t == 'panel':
            path = f"panels/{year}/对谈_{clean_filename(e['slug'])}_{a['date']}.md"
        elif t == 'livestream':
            path = f"livestreams/{year}/活动_{clean_filename(e['slug'])}_{a['date']}.md"
        else:
            raise SystemExit('bad type ' + t)
        if path in seen_urls:
            raise SystemExit('dup path ' + path)
        if a['url'] in seen_urls:
            raise SystemExit('dup url ' + a['url'] + ' ' + seen_urls[a['url']] + ' / ' + e['title'])
        seen_urls[a['url']] = e['title']
        if not e.get('tags'):
            e['tags'] = tag_for(a['title'], a.get('digest', ''), e.get('team', ''))
        rec = dict(e)
        rec['url'] = a['url']
        rec['key'] = a['key']
        rec['date'] = a['date']
        rec['path'] = path
        out.append(rec)

json.dump(out, open(Path(__file__).resolve().parent / 'selection_history.json', 'w'), ensure_ascii=False, indent=1)
print('selected history', len(out))
from collections import Counter
print(Counter(x['type'] for x in out))
