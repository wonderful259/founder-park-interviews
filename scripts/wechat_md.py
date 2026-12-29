# -*- coding: utf-8 -*-
"""WeChat 公众号文章 HTML → Markdown 转换器"""
import re
from bs4 import BeautifulSoup, NavigableString, Tag

BLOCK_TAGS = {'p','section','div','h1','h2','h3','h4','h5','h6','blockquote','li','ul','ol',
              'figure','figcaption','table','thead','tbody','tr','td','th','hr','article','header','footer'}

def _img_md(tag):
    cls = ' '.join(tag.get('class') or [])
    if 'emoji' in cls or 'iconfont' in cls:
        return ''
    url = tag.get('data-src') or tag.get('src') or ''
    url = (url or '').strip()
    if not url or url.startswith('data:') or url.startswith('javascript'):
        return ''
    if url.startswith('//'):
        url = 'https:' + url
    if not url.startswith('http'):
        return ''
    alt = (tag.get('alt') or '').strip()
    return f'![{alt}]({url})'

def _inline(node):
    out = []
    for ch in node.children:
        if isinstance(ch, NavigableString):
            out.append(str(ch))
        elif isinstance(ch, Tag):
            name = ch.name
            if name == 'br':
                out.append('\n')
            elif name == 'img':
                out.append(_img_md(ch))
            elif name in ('strong', 'b'):
                inner = _inline(ch).strip()
                if inner:
                    out.append('**' + re.sub(r'\*\*', '', inner) + '**')
            elif name in ('em', 'i'):
                inner = _inline(ch).strip()
                if inner:
                    out.append('*' + inner + '*')
            elif name == 'a':
                text = _inline(ch).strip()
                href = (ch.get('href') or '').strip()
                if text and href.startswith('http'):
                    out.append(f'[{text}]({href})')
                else:
                    out.append(text)
            elif name in ('code', 'pre'):
                inner = ch.get_text()
                if inner.strip():
                    out.append('`' + inner.strip() + '`')
            else:
                out.append(_inline(ch))
    return ''.join(out)

def _norm_text(s):
    s = s.replace('\u00a0', ' ').replace('\u200b', '').replace('\ufeff', '')
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r' *\n *', '\n', s)
    return s.strip()

def _render_block(node):
    if isinstance(node, NavigableString):
        s = _norm_text(str(node))
        return s
    if not isinstance(node, Tag):
        return ''
    name = node.name
    if name == 'img':
        return _img_md(node)
    if name == 'br':
        return '\n'
    has_block = any(isinstance(c, Tag) and (c.name in BLOCK_TAGS or c.name == 'img') for c in node.children)
    if has_block:
        pieces = []
        for c in node.children:
            if isinstance(c, Tag) and (c.name in BLOCK_TAGS or c.name in ('img', 'br')):
                t = _render_block(c)
                if t.strip():
                    pieces.append(t.strip())
            else:
                t = _inline(c).strip() if isinstance(c, Tag) else _norm_text(str(c))
                if t:
                    pieces.append(t)
        return '\n\n'.join(pieces)
    text = _norm_text(_inline(node))
    if not text:
        return ''
    if name in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
        level = int(name[1])
        text = re.sub(r'\*\*', '', text).strip()
        return '#' * min(max(level, 2), 4) + ' ' + text
    if name == 'li':
        return '- ' + text
    if name == 'blockquote':
        return '> ' + text.replace('\n', '\n> ')
    return text

def html_to_markdown(html):
    soup = BeautifulSoup(html, 'lxml')
    node = soup.find(id='js_content')
    if node is None:
        return '', None
    md = _render_block(node)
    md = re.sub(r'\n{3,}', '\n\n', md).strip()
    return md, node

def clean_article_md(md):
    """去掉文末「更多阅读」推荐列表、作者名片/二维码等模板尾注，并修整加粗格式。"""
    # 1) 更多阅读（可能紧跟链接、可能被加粗）
    idx = md.rfind('更多阅读')
    if idx > len(md) * 0.5:
        cut = md.rfind('\n', 0, idx)
        md = md[:cut if cut > 0 else idx].rstrip()
    # 2) 作者名片图与公众号二维码图（模板图，全文任意位置）
    tpl_pat = re.compile(r'\n*!\[[^\]]*\]\(https://mmbiz\.qpic\.cn/(?:mmbiz_png/UrL1kkHON7Kcz8Or5brWBwzqAYIl[^)]*|sz_mmbiz_jpg/qpAK9iaV2O3u2[^)]*)\)\s*')
    md = tpl_pat.sub('\n\n', md)
    # 3) 转载尾注
    md = re.sub(r'\n*\*{0,2}转载原创文章请添加微信[：:][^\n]*\*{0,2}\s*$', '', md).strip()
    # 4) 合并同一行内的相邻加粗片段，去掉只包住标点/空格的加粗（不跨行，避免把相邻段落并成一个加粗块）
    md = '\n'.join(line.replace('****', '') for line in md.split('\n'))
    md = re.sub(r'\*\*([。，、；：！？… \t]+)\*\*', r'\1', md)
    md = re.sub(r'\n{3,}', '\n\n', md).strip()
    return md
