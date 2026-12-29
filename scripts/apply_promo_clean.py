# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from promo_clean import clean_promos
REPO=Path(__file__).resolve().parent.parent
n=0
for p in list(REPO.glob('*/*/*.md')):
    txt=p.read_text(encoding='utf-8')
    head, sep, body = txt.partition('\n---\n')
    # frontmatter+H1+header block: separate first '---\n' frontmatter and rest; promo only in body after second '---'
    # txt format: '---\nfm\n---\n\n# title\n\n> meta\n\n---\n\nbody'
    parts = txt.split('---\n', 2)
    if len(parts) != 3:
        continue
    prefix = '---\n' + parts[1] + '---\n'
    rest = parts[2]
    # split rest into header (through first '\n---\n\n') and body
    marker = '---\n\n'
    idx = rest.find(marker)
    if idx < 0:
        continue
    header = rest[:idx+len(marker)]
    body = rest[idx+len(marker):]
    newbody = clean_promos(body)
    if newbody != body:
        p.write_text(prefix + header + newbody + '\n', encoding='utf-8')
        n+=1
print('cleaned files', n)
