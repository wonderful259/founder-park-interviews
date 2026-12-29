# -*- coding: utf-8 -*-
import json,re
from pathlib import Path
REPO=Path(__file__).resolve().parent.parent
m=json.load(open(REPO/'manifest.json'))
for a in m['articles']:
    t=(REPO/a['path']).read_text(encoding='utf-8')
    parts=t.split('---\n',2)
    body=parts[2] if len(parts)==3 else t
    a['images']=len(re.findall(r'!\[[^\]]*\]\([^)]+\)', body))
    a['chars']=len(body)
json.dump(m,open(REPO/'manifest.json','w'),ensure_ascii=False,indent=1)
print('refreshed',len(m['articles']),'images',sum(a['images'] for a in m['articles']))
