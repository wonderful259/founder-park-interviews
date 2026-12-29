# -*- coding: utf-8 -*-
"""构建 Founder Park 访谈公开库：2026 种子数据 + 历史分类结果 → Markdown / 资源 / 索引."""
import os, sys, re, json, gzip, html as htmlmod, time, hashlib, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import requests, yaml
from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
ARCHIVE = Path(os.environ.get('FP_ARCHIVE', '/tmp/fp-archive'))
sys.path.insert(0, str(HERE))
from wechat_md import html_to_markdown, clean_article_md
from promo_clean import clean_promos

TODAY = '2026-12-29'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'
SHORT_TEAM = {
    'Agencize AI': 'Agencize AI', 'Humanify（人格智能）': 'Humanify', 'Robopoet（珞博智能）': '珞博智能',
    'Toco AI': 'Toco AI', 'ThetaWave AI': 'ThetaWave AI', 'FansAI（Roto）': 'Roto',
    '自然选择 / Elys': '自然选择Elys', 'PallasAI': 'PallasAI', 'Seede AI': 'Seede AI', 'Befreed': 'Befreed',
    '持续低熵（Low Entropy AI）/ AirJelly': 'AirJelly', '睿魔智能（OBSBOT 寻影）': '寻影OBSBOT', 'Ribbi': 'Ribbi',
    'CREAO': 'CREAO', 'Canva（可画）': 'Canva', 'Jovida': 'Jovida', 'Dreamova': 'Dreamova', 'Lucius': 'Lucius',
    '无限工坊（InfiMaker）': 'InfiMaker', '奇点灵智': '奇点灵智', 'GlobalGPT': 'GlobalGPT', 'Sowii': 'Sowii',
    'Coddie（珂迪科技）': 'Coddie', 'Nile': 'Nile', 'Flova': 'Flova', '若创科技（Strutt）': '若创科技',
    '词元无限': '词元无限', 'Genspark': 'Genspark', 'Evolvent AI': 'Evolvent AI', '涌跃智能（Loopit）': 'Loopit',
    'Nirva': 'Nirva', 'xLean 颗粒进化': 'xLean', 'UNICUS': 'UNICUS',
    '出海一叮（Global OneClick，GOC）': '出海一叮', 'Karpo': 'Karpo', 'Today AI': 'Today AI',
    'K2 Lab（攀峰智能）': 'K2 Lab', '汝原科技（Zuvi）': '汝原科技', 'Persom': 'Persom', 'iLands': 'iLands',
    'Vivix': 'Vivix', 'Manus': 'Manus', 'EigenFlux': 'EigenFlux', 'Ulupia': 'Ulupia', '行元智能': '行元智能',
}

TAG_RULES = [
    ('具身智能', ['具身', '机器人', '人形', '本体', '机器狗', '机械臂']),
    ('AI 硬件', ['硬件', '可穿戴', '耳机', '眼镜', '玩具', '挂件', '戒指', '手环', '相机', '打印机', 'CNC', '外骨骼']),
    ('AI 视频', ['视频', '视频模型', '影视', '动画', '剪辑', '短剧', '直播']),
    ('AI 编程', ['编程', '代码', 'Coding', 'Developer', 'Vibe Coding', '开发工具', 'IDE']),
    ('Agent', ['Agent', '智能体', '数字员工']),
    ('AI 搜索', ['搜索', '浏览器', 'Perplexity']),
    ('AI 陪伴', ['陪伴', '情感', '社交', '宠物', '陪伴机器人']),
    ('AI 音乐', ['音乐', '配音', '语音', 'TTS', 'Voice', '播客']),
    ('AI 教育', ['教育', '学习', '教学', '知识']),
    ('AI 医疗', ['医疗', '健康', '药物', '制药', '生物']),
    ('AI 设计', ['设计', '3D', '图像', '生图', '绘画', '空间', '建模']),
    ('企业服务', ['ToB', 'SaaS', '企业', '办公', '工作流', '文档', 'ERP', 'CRM']),
    ('出海', ['出海', '海外', '全球', '跨境', '东南亚', '北美', '欧洲']),
    ('开源', ['开源', 'Open Source', 'GitHub']),
    ('基础设施', ['芯片', '算力', '云', '数据库', '推理', '基础设施', '模型层', '数据标注']),
    ('大模型', ['大模型', '模型', 'LLM', 'Foundation']),
    ('智能出行', ['自动驾驶', '汽车', '出行', '机器人出租车']),
    ('电商', ['电商', '支付', '金融', '零售', '品牌']),
    ('内容创作', ['内容', '创作', '创作者', '自媒体', '写作', '漫画']),
]

def tag_for(*texts):
    text = ' '.join(t for t in texts if t)
    tags = []
    for tag, kws in TAG_RULES:
        if any(k.lower() in text.lower() for k in kws):
            tags.append(tag)
    # 避免过度标注：最多 4 个，Agent/大模型放在最后
    tags = [t for t in tags if t not in ('Agent', '大模型')] + [t for t in tags if t in ('Agent', '大模型')]
    return tags[:4]

def split_people(s):
    if not s:
        return []
    out, buf, depth = [], '', 0
    for ch in s:
        if ch in '（(':
            depth += 1
        elif ch in '）)':
            depth = max(0, depth - 1)
        if depth == 0 and ch in '、，；;,':
            if buf.strip():
                out.append(buf.strip())
            buf = ''
        else:
            buf += ch
    if buf.strip():
        out.append(buf.strip())
    cleaned = []
    for p in out:
        p = re.sub(r'^(整理|编辑|采访|对谈|撰文|作者|主持|策划|监制)[：:]\s*', '', p).strip()
        if p and p not in ('—', '-', '未署名'):
            cleaned.append(p)
    return cleaned

def clean_filename(s):
    s = re.sub(r'[\\/:*?"<>|\n\r\t]', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def md_escape_title(t):
    return t.replace('\r', ' ').replace('\n', ' ').strip()

def load_bodies_and_meta():
    data = json.load(open(ARCHIVE / 'fp-all-publish-parsed.json'))
    return {a['url']: a for a in data['articles']}, data

def norm_ws(s):
    return re.sub(r'[ \t\u00a0\u200b]+', ' ', s or '').strip()

def get_body_html(art):
    key = art['key']
    body = ARCHIVE / 'bodies' / f'{key}.html.gz'
    if not body.exists():
        return None
    return gzip.open(body, 'rt', encoding='utf-8').read()

def convert_and_clean(html):
    md, node = html_to_markdown(html)
    md = clean_article_md(md)
    # 去掉文末推荐/往期区块
    for kw in ['更多阅读', '推荐阅读', '往期回顾', '往期推荐', '相关阅读', '延伸阅读', '精彩回顾', '猜你喜欢']:
        idx = md.rfind(kw)
        if idx > len(md) * 0.55:
            cut = md.rfind('\n', 0, idx)
            md = md[:cut if cut > 0 else idx].rstrip()
    # 二维码/名片模板图
    md = re.sub(r'!\[[^\]]*\]\(https?://[^)]*(?:qrcode|qr_code|mmbiz_sz_qrcode|wxcode)[^)]*\)\s*', '\n', md)
    # 末尾转载加微信声明
    md = re.sub(r'\n*\*{0,2}(?:转载|投稿|合作)[^\n]{0,30}(?:微信|联系)[^\n]*\*{0,2}\s*$', '', md).strip()
    # 公众号模板广告位（AI 产品市集 / 开发者社群 / 团队招募），连同其二维码图片一起去掉
    promo_patterns = [
        r'\n*超 [\d,]+ 人的「AI 产品市集」社群[^\n]*\n.*?最精准的 ?AI ?产品曝光渠道[^\n]*',
        r'\n*超 [\d,]+ 人的「AI 产品市集」社群[^\n]*\n.*?!\[[^\]]*\]\([^)]*\)',
        r'\n*Founder Park 正在搭建「AI 产品市集」社群[^\n]*\n.*?(?:最精准的 ?AI ?产品曝光渠道[^\n]*|!\[[^\]]*\]\([^)]*\))',
        r'\n*「AI 产品市集」社群，邀请从业者、开发人员和创业者，扫码加群：[^\n]*\n.*?(?:最精准的 ?AI ?产品曝光渠道[^\n]*|!\[[^\]]*\]\([^)]*\))',
        r'\n*Founder Park 正在持续寻找值得被看见的 AI 团队与项目。[^\n]*\n.*?如果你正在做 AI 相关的事，欢迎和我们聊聊。[^\n]*(?:\n+!\[[^\]]*\]\([^)]*\))?',
        r'\n*Founder Park 正在搭建开发者社群[^\n]*\n.*?主动做宣传。[^\n]*(?:\n+!\[[^\]]*\]\([^)]*\))?',
        r'\n*进群[后之]，你有机会得到：[\s\S]*?最精准的 ?AI ?产品曝光渠道[^\n]*',
        r'\n*欢迎希望参与下一期 Meetup 活动的[^\n]*飞书扫码加群：[^\n]*\n+(?:\n)*!\[[^\]]*\]\([^)]*\)',
        r'\n*[^\n]{0,60}(?:飞书)?扫码加群[^\n]{0,20}\n+(?:\n)*!\[[^\]]*\]\([^)]*\)',
    ]
    for pat in promo_patterns:
        md = re.sub(pat, '\n\n', md, flags=re.S)
    md = clean_promos(md)
    md = re.sub(r'\n{3,}', '\n\n', md).strip()
    return md

IMG_RE = re.compile(r'!\[([^\]]*)\]\((https?://[^)\s]+)\)')

def download_images(md, art, year, assets_root, session=None):
    """下载正文图片，返回 (new_md, count, failures)."""
    key = art['key']
    seen = {}
    failures = []
    urls = []
    for m in IMG_RE.finditer(md):
        u = m.group(2)
        if u not in seen and u not in urls:
            urls.append(u)
    def dl(idx_url):
        idx, url = idx_url
        try:
            headers = {'User-Agent': UA, 'Referer': 'https://mp.weixin.qq.com/'}
            r = requests.get(url, headers=headers, timeout=40)
            r.raise_for_status()
            ctype = r.headers.get('content-type', '').split(';')[0].strip().lower()
            ext = {'image/jpeg': 'jpg', 'image/jpg': 'jpg', 'image/png': 'png', 'image/gif': 'gif', 'image/webp': 'webp'}.get(ctype)
            if not ext:
                q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
                fmt = (q.get('wx_fmt') or [''])[0].lower()
                ext = {'jpeg': 'jpg'}.get(fmt, fmt or 'jpg')
                if ext not in ('jpg', 'png', 'gif', 'webp'):
                    ext = 'jpg'
            d = assets_root / year / key
            d.mkdir(parents=True, exist_ok=True)
            fn = d / f'{idx + 1:02d}.{ext}'
            if not fn.exists() or fn.stat().st_size != len(r.content):
                fn.write_bytes(r.content)
            return idx, url, fn, None
        except Exception as e:
            return idx, url, None, repr(e)
    results = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        for idx, url, fn, err in ex.map(dl, enumerate(urls)):
            if err:
                failures.append((url, err))
            else:
                rel = fn.relative_to(REPO).as_posix()
                # 从 content/YYYY/file.md 到 assets 目录
                results[url] = '../../' + rel
    def repl(m):
        alt, url = m.group(1), m.group(2)
        if url in results:
            return f'![{alt}]({results[url]})'
        return m.group(0)
    return IMG_RE.sub(repl, md), len(results), failures

def compose_frontmatter(fm):
    return '---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, default_flow_style=False, width=1000).strip() + '\n---\n'

def blockquote_header(fm, participants=None):
    if fm['type'] in ('interview', 'talk'):
        names = fm.get('interviewees') or fm.get('entrepreneurs', [])
        roles = fm.get('roles', []) or [''] * len(names)
        people = '、'.join(f"{n}（{r}）" if r else n for n, r in zip(names, roles))
        label = ('创业者' if fm.get('entrepreneurs') else '受访者') if fm['type'] == 'interview' else '演讲者'
        meta = f"> 发表日期：{fm['date']} ｜ 团队：{fm.get('team') or '—'} ｜ {label}：{people} ｜ 采访/对谈：{'、'.join(fm.get('interviewers') or []) or '—'} ｜ 编辑/整理：{'、'.join(fm.get('editors') or []) or '—'}  "
    else:
        meta = f"> 发表日期：{fm['date']} ｜ 类型：{TYPE_LABELS.get(fm['type'], fm['type'])} ｜ 参与者：{'、'.join(participants or [])} ｜ 场合：{fm.get('occasion') or '—'} ｜ 采访/主持：{'、'.join(fm.get('interviewers') or []) or '—'} ｜ 编辑/整理：{'、'.join(fm.get('editors') or []) or '—'}  "
    return meta + f"\n> 原文链接：[打开原文]({fm['original_url']})\n\n---\n\n"

TYPE_LABELS = {'interview': '专访', 'roundtable': '圆桌/群访', 'panel': '对谈', 'talk': '演讲/口述', 'livestream': '直播/活动文字沉淀'}

def entry_to_fm(e, art):
    fm = {
        'title': md_escape_title(art['title']),
        'date': art['date'],
        'type': e['type'],
        'team': e.get('team') or '',
        'company': e.get('company') or '',
        'entrepreneurs': e.get('entrepreneurs') or [],
        'roles': e.get('roles') or [],
    }
    if e.get('participants'):
        fm['participants'] = e['participants']
    fm['interviewees'] = e.get('interviewees') or e.get('entrepreneurs') or []
    fm.update({
        'interviewers': e.get('interviewers') or [],
        'editors': e.get('editors') or [],
        'occasion': e.get('occasion') or '',
        'source': 'Founder Park',
        'original_url': art['url'],
        'original_published_at': art['date'],
        'tags': e.get('tags') or [],
        'summary': e.get('summary') or norm_ws(art.get('digest')) or '',
        'status': 'published',
        'last_checked': TODAY,
        'source_id': art['key'],
        'needs_review': bool(e.get('needs_review', False)),
        'path': e.get('path', ''),
    })
    return fm

def build_2026(curated, arts_by_url):
    entries = []
    for s in curated:
        hits = [a for a in arts_by_url.values() if s['match'] in a['title'] and a['date'].startswith('2026')]
        assert len(hits) == 1, (s['match'], len(hits))
        a = hits[0]
        team = SHORT_TEAM.get(s['comp'], s['comp'])
        names = '_'.join(clean_filename(n) for n in s['ent'])
        fn = f"对话_{clean_filename(team)}_{names}_{a['date']}.md"
        roles = [r.strip() for r in s['role'].split(' / ')] if len(s['ent']) > 1 and ' / ' in s['role'] else [s['role']] * len(s['ent'])
        e = {
            'type': 'interview', 'team': s['comp'], 'company': s['comp'],
            'entrepreneurs': s['ent'], 'roles': roles,
            'interviewers': split_people(s['by']), 'editors': split_people(s['ed']),
            'occasion': s['occ'], 'tags': tag_for(a['title'], s['team'], a.get('digest', '')),
            'summary': norm_ws(a.get('digest')),
            'path': f"interviews/2026/{fn}",
            'needs_review': False,
        }
        entries.append((e, a))
    for r in json.load(open(HERE / 'roundtables_2026.json')):
        hits = [a for a in arts_by_url.values() if a['url'] == r['url']]
        assert len(hits) == 1, r['url']
        a = hits[0]
        fn = f"圆桌_{clean_filename(r['slug'])}_{a['date']}.md" if r['type'] == 'roundtable' else f"对谈_{clean_filename(r['slug'])}_{a['date']}.md"
        e = dict(r)
        e['path'] = f"{'roundtables' if r['type'] == 'roundtable' else 'panels'}/2026/{fn}"
        e['summary'] = norm_ws(a.get('digest'))
        entries.append((e, a))
    for e in json.load(open(HERE / 'extra_2026.json')):
        hits = [a for a in arts_by_url.values() if a['url'] == e['url']]
        assert len(hits) == 1, e['url']
        a = hits[0]
        if not e.get('tags'):
            e['tags'] = tag_for(a['title'], e.get('team'), a.get('digest', ''))
        e['summary'] = norm_ws(a.get('digest'))
        entries.append((e, a))
    return entries

def load_selection(arts_by_url):
    path = HERE / 'selection_history.json'
    if not path.exists():
        return []
    out = []
    for e in json.load(open(path)):
        a = arts_by_url.get(e['url'])
        if not a:
            print('MISSING selection url', e['url']); continue
        out.append((e, a))
    return out

def main():
    arts_by_url, data = load_bodies_and_meta()
    sys.path.insert(0, str(HERE))
    from interviews_curated_2026 import INTERVIEWS
    entries = build_2026(INTERVIEWS, arts_by_url) + load_selection(arts_by_url)
    print('entries', len(entries))
    manifest_articles = []
    failures_all = []
    for i, (e, a) in enumerate(entries, 1):
        html = get_body_html(a)
        if html is None:
            print('NO BODY', a['key'], a['title'][:40]); continue
        md = convert_and_clean(html)
        md, nimg, fails = download_images(md, a, a['date'][:4], REPO / 'assets')
        failures_all += [(a['key'], u, err) for u, err in fails]
        fm = entry_to_fm(e, a)
        body = compose_frontmatter(fm) + f"\n# {fm['title']}\n\n" + blockquote_header(fm, e.get('participants')) + md + '\n'
        out = REPO / e['path']
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(body, encoding='utf-8')
        m = dict(fm)
        m['path'] = e['path']
        m['participants'] = e.get('participants') or []
        m['images'] = nimg
        m['chars'] = len(md)
        m['source_appmsgid'] = a.get('appmsgid')
        m['source_itemidx'] = a.get('itemidx')
        manifest_articles.append(m)
        if i % 20 == 0:
            print(i, 'done')
    # 去重/排序
    manifest_articles.sort(key=lambda x: (x['date'], x['title']), reverse=True)
    counts = {}
    for m in manifest_articles:
        counts[m['type']] = counts.get(m['type'], 0) + 1
    manifest = {
        'schema_version': '1.0',
        'generated_at': TODAY,
        'source': {
            'account': 'Founder Park',
            'platform': '微信公众号',
            'range': '2023-03-14 至 2026-12-29',
            'cutoff': '2023-03-14（按负责人 2026-12-29 指示，此日期之前的文章本轮不收录）',
            'snapshot': '2026-12-29 微信公众平台「发表记录」全部类型（含群发与仅发表）',
        },
        'license': {'content': 'CC BY-NC 4.0', 'scripts': 'MIT'},
        'counts': {'total': len(manifest_articles), 'by_type': counts},
        'articles': manifest_articles,
    }
    dump = json.dumps(manifest, ensure_ascii=False, indent=1)
    (REPO / 'manifest.json').write_text(dump, encoding='utf-8')
    json.dump(failures_all, open(HERE / 'image_failures.json', 'w'), ensure_ascii=False, indent=1)
    print('TOTAL', len(manifest_articles), counts, 'image failures', len(failures_all))

if __name__ == '__main__':
    main()
