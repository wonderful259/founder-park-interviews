# -*- coding: utf-8 -*-
import json, csv, re, sys
from pathlib import Path
import openpyxl
REPO = Path(__file__).resolve().parent.parent
ARCH = Path('/tmp/fp-archive')
CUTOFF = '2023-03-14'
D = json.load(open(ARCH / 'fp-all-publish-parsed.json'))
arts = D['articles']
man = json.load(open(REPO / 'manifest.json'))
by_id = {a['source_id']: a for a in man['articles']}
# author map
authors = {}
for f in (ARCH / 'pages').glob('*.json'):
    p = json.load(open(f)); authors[p['key']] = p.get('author_var', '')
# 2026 excluded reasons
reasons26 = {}
import os
wb = openpyxl.load_workbook(os.environ.get('FP_2026_XLSX', '/Users/wanhu/Library/CloudStorage/OneDrive-个人/obsidian/06-其他/04-公园主站发稿件/FP_2026年创业者采访清单_20261229_dsh.xlsx'), read_only=True, data_only=True)
ws = wb['未计入相关稿件']
for row in ws.iter_rows(min_row=2, values_only=True):
    if row and row[3]:
        reasons26[str(row[3]).strip()] = str(row[4] or '').strip()

def heuristic(a):
    t = a['title']; c = a.get('copyright_status')
    if a.get('is_deleted'): return '已删除或无正文'
    if re.search(r'预告|招募|招聘|报名|等你来|欢迎来|一起来|速来|线下闭门|闭门小局|活动指南|活动日历|日程|议程|嘉宾官宣|嘉宾阵容|活动一览|活动公告|早鸟票|开放报名|来聊聊|沙龙报名', t):
        return '活动预告/招募/招聘'
    if re.search(r'融资|万美元|亿美元|亿元|估值|发布|上线|开源|官宣|领投|跟投|完成.*轮|轮融资|收购|并购|裁员|涨|跌|股价|上市|营收|ARR|突破.*用户|用户超|用户破|首发|正式推出|获投|A轮|B轮|C轮|种子轮|天使轮', t):
        return '资讯/公司动态'
    if re.search(r'盘点|复盘|解读|分析|评测|实测|教程|指南|攻略|万字|一文|报告|洞察|观察|周报|月报|榜单|TOP|年度|趋势|预测|科普|综述|梳理|全记录|深度|拆解|为什么|如何|怎么|启示|思考|方法论|书单|推荐这|值得看|收藏|必读|总结', t):
        return '分析/评测/教程/榜单/书单'
    if c in (201, 101, 12):
        return '转载/外部媒体或外部播客编译'
    if c in (100, 14, 0):
        return '未标记原创：外部转载/编译或非访谈类'
    return '非访谈类内容（资讯/分析/活动/其他）'

rows = []
for a in sorted(arts, key=lambda x: (x['date'], x['title'])):
    inc = by_id.get(a['key'])
    author = authors.get(a['key'], '')
    if a['date'] < CUTOFF:
        status = '排除'; typ = ''; path = ''
        reason = '2023-03-14 之前（按负责人 2026-12-29 意见本轮不收录）'
    elif inc:
        status = '收录'; typ = inc['type']; reason = ''; path = inc['path']
    else:
        status = '排除'; typ = ''; path = ''
        if str(a['url']).strip() in reasons26 and a['date'].startswith('2026'):
            reason = '2026 清单未计入：' + reasons26[str(a['url']).strip()]
        else:
            reason = heuristic(a)
    rows.append([a['date'], a['title'], a['url'], a.get('copyright_status'), author, status, typ, reason, path, a.get('appmsgid'), a.get('itemidx')])

out = REPO / 'data' / 'inclusion-log.csv'
out.parent.mkdir(exist_ok=True)
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['日期','标题','原始链接','版权状态','作者署名','处理结果','类型','未收录原因','仓库路径','appmsgid','itemidx'])
    w.writerows(rows)
from collections import Counter
print('total', len(rows), 'included', sum(1 for r in rows if r[5]=='收录'), 'excluded', sum(1 for r in rows if r[5]=='排除'))
print('included by year', dict(sorted(Counter(r[0][:4] for r in rows if r[5]=='收录').items())))
print('by type', Counter(r[6] for r in rows if r[5]=='收录'))
print('excluded top reasons', Counter(r[7] for r in rows if r[5]=='排除').most_common(12))
