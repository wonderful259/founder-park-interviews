# -*- coding: utf-8 -*-
import json, re, sys, os
from pathlib import Path
import yaml
REPO = Path(__file__).resolve().parent.parent
m = json.load(open(REPO / 'manifest.json'))
arts = m['articles']
errors = []; warnings = []; privacy = []
IMG = re.compile(r'!\[[^\]]*\]\(([^)]+)\)')
REQ = ['title','date','type','team','company','entrepreneurs','roles','interviewers','editors','occasion','source','original_url','original_published_at','tags','summary','status','last_checked','source_id','needs_review','path']
for a in arts:
    p = REPO / a['path']
    if not p.exists():
        errors.append(f"missing file {a['path']}"); continue
    txt = p.read_text(encoding='utf-8')
    if not txt.startswith('---\n'):
        errors.append(f"no frontmatter {a['path']}"); continue
    fm_txt = txt.split('---\n', 2)[1]
    try:
        fm = yaml.safe_load(fm_txt)
    except Exception as e:
        errors.append(f"bad yaml {a['path']}: {e}"); continue
    for k in REQ:
        if k not in fm: errors.append(f"{a['path']} missing field {k}")
    h1 = re.search(r'^# (.+)$', txt, re.M)
    if not h1 or h1.group(1).strip() != fm.get('title','').strip():
        errors.append(f"{a['path']} H1 mismatch")
    if fm.get('date') and str(fm.get('date')) not in a['path']:
        errors.append(f"{a['path']} date not in filename")
    if fm.get('type') in ('interview','talk'):
        if not (fm.get('interviewees') or fm.get('entrepreneurs')):
            errors.append(f"{a['path']} no interviewees")
    if fm.get('type') in ('roundtable','panel','livestream'):
        if not fm.get('participants'):
            errors.append(f"{a['path']} no participants")
    # images
    for u in IMG.findall(txt):
        if u.startswith('http'):
            errors.append(f"{a['path']} remote image remains: {u[:80]}")
        else:
            target = (p.parent / u).resolve()
            if not target.exists():
                errors.append(f"{a['path']} broken image {u}")
    for pat in ['转载原创文章请添加微信', '最精准的AI产品曝光渠道', '最精准的 AI 产品曝光渠道', '飞书扫码加群']:
        if pat in txt:
            warnings.append(f"{a['path']} template leftover: {pat}")
    for m2 in re.finditer(r'(?<!\d)1[3-9]\d{9}(?!\d)', txt):
        privacy.append((a['path'], m2.group(0)))
    for m2 in re.finditer(r'微信号[：:]\s*[A-Za-z0-9_-]{4,}', txt):
        privacy.append((a['path'], m2.group(0)))
print('articles', len(arts), 'errors', len(errors), 'warnings', len(warnings), 'privacy', len(privacy))
for e in errors[:20]: print('ERR', e)
for w in warnings[:10]: print('WARN', w)
for x in privacy[:10]: print('PRIV', x)
json.dump({'articles': len(arts), 'errors': errors, 'warnings': warnings, 'privacy': privacy}, open(REPO / 'docs' / 'validation.json','w'), ensure_ascii=False, indent=1)
