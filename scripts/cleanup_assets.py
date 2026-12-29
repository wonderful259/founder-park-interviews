# -*- coding: utf-8 -*-
import re
from pathlib import Path
REPO = Path(__file__).resolve().parent.parent
refs = set()
for md in list(REPO.glob('*/*.md')) + list(REPO.glob('*/*/*.md')):
    txt = md.read_text(encoding='utf-8')
    for u in re.findall(r'!\[[^\]]*\]\(([^)]+)\)', txt):
        if u.startswith('../../assets/'):
            refs.add((REPO / u[6:]).resolve())
removed = 0
for p in (REPO / 'assets').rglob('*'):
    if p.is_file() and p.resolve() not in refs:
        p.unlink(); removed += 1
# remove empty dirs
for d in sorted([d for d in (REPO / 'assets').rglob('*') if d.is_dir()], key=lambda x: -len(x.parts)):
    try: d.rmdir()
    except OSError: pass
print('refs', len(refs), 'removed', removed)
