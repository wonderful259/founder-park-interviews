# -*- coding: utf-8 -*-
import json, re
from pathlib import Path
from collections import Counter, defaultdict
REPO = Path(__file__).resolve().parent.parent
m = json.load(open(REPO / 'manifest.json'))
arts = m['articles']
# enrich manifest
m['repository'] = 'https://github.com/wonderful259/founder-park-interviews'
m['mcp'] = {
    'gitmcp': 'https://gitmcp.io/wonderful259/founder-park-interviews',
    'github_official': 'https://api.githubcopilot.com/mcp/',
}
m['license'] = {'content': 'CC BY-NC 4.0', 'scripts': 'MIT', 'license_file': 'LICENSE', 'code_license_file': 'LICENSE-CODE'}
by_year_type = defaultdict(Counter)
for a in arts:
    by_year_type[a['date'][:4]][a['type']] += 1
m['counts'] = {
    'total': len(arts),
    'by_type': dict(Counter(a['type'] for a in arts)),
    'by_year': {y: {'total': sum(v.values()), **dict(v)} for y, v in sorted(by_year_type.items())},
}
m['generated_at'] = '2026-12-29'
m['last_updated'] = '2026-12-29'
m['schema_version'] = '1.0'
json.dump(m, open(REPO / 'manifest.json', 'w'), ensure_ascii=False, indent=1)

TYPE_LABEL = {'interview':'专访','roundtable':'圆桌/群访','panel':'对谈','livestream':'直播/活动沉淀','talk':'演讲/口述'}
TYPE_DIR = {'interview':'interviews','roundtable':'roundtables','panel':'panels','livestream':'livestreams','talk':'talks'}

def people(a):
    if a['type'] in ('interview','talk'):
        names = a.get('interviewees') or a.get('entrepreneurs') or []
        return '、'.join(names) or '—'
    return '、'.join(x.split('（')[0] for x in (a.get('participants') or [])) or '—'

def row_short(a):
    return f"- [{a['title']}]({a['path']}) — {a['date']} ｜ {TYPE_LABEL.get(a['type'], a['type'])} ｜ {a.get('team') or '—'} ｜ {people(a)}"

lines = []
lines.append('# Founder Park 访谈公开库')
lines.append('')
lines.append('> 面向 AI Agent 的精简索引。本文件只做定位；需要完整元数据时读 `manifest.json`，需要正文时按相对路径读取 Markdown。文章首行 H1 为原文标题，YAML 中的 `original_url` 为原文链接。')
lines.append('')
lines.append('## 使用方式')
lines.append('- 检索顺序：先读本文件，再读 `manifest.json` 筛选，最后读取目标文章路径。')
lines.append('- 路径为仓库内相对路径；图片路径已改写为仓库内相对路径。')
lines.append('- 内容许可：CC BY-NC 4.0；引用请保留原文标题、原文链接与 Founder Park 署名。')
lines.append('- MCP：GitMCP `https://gitmcp.io/wonderful259/founder-park-interviews`；GitHub 官方 MCP `https://api.githubcopilot.com/mcp/`。')
lines.append('')
lines.append(f'共 {len(arts)} 篇。')
lines.append('')
by_year = defaultdict(list)
for a in arts: by_year[a['date'][:4]].append(a)
for y in sorted(by_year):
    lines.append(f'## {y}（{len(by_year[y])} 篇）')
    lines.append('')
    for a in sorted(by_year[y], key=lambda x: (x['date'], x['title'])):
        lines.append(row_short(a))
    lines.append('')
(REPO / 'llms.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')

full = []
full.append('# Founder Park 访谈公开库 · 完整索引')
full.append('')
full.append(f'共 {len(arts)} 篇。每篇给出标题、日期、类型、团队、人物、场合、标签、摘要、仓库路径与原文链接。')
full.append('')
for y in sorted(by_year):
    full.append(f'## {y}')
    full.append('')
    for a in sorted(by_year[y], key=lambda x: (x['date'], x['title'])):
        full.append(f"### {a['title']}")
        full.append(f"- 日期：{a['date']}；类型：{TYPE_LABEL.get(a['type'], a['type'])}；团队：{a.get('team') or '—'}；人物：{people(a)}")
        if a.get('occasion'): full.append(f"- 场合：{a['occasion']}")
        if a.get('tags'): full.append(f"- 标签：{'、'.join(a['tags'])}")
        if a.get('summary'): full.append(f"- 摘要：{a['summary']}")
        full.append(f"- 仓库路径：`{a['path']}`")
        full.append(f"- 原文：{a['original_url']}")
        full.append('')
(REPO / 'llms-full.txt').write_text('\n'.join(full) + '\n', encoding='utf-8')

# README
c = m['counts']; bt = c['by_type']; by = c['by_year']
def table_year():
    types = ['interview','roundtable','panel','livestream','talk']
    head = '| 年份 | ' + ' | '.join(TYPE_LABEL[t] for t in types) + ' | 合计 |'
    sep = '|---|' + '---|' * (len(types)+1)
    rows = [head, sep]
    for y, v in sorted(by.items()):
        rows.append('| ' + y + ' | ' + ' | '.join(str(v.get(t,0)) for t in types) + f" | {v['total']} |")
    rows.append('| **合计** | ' + ' | '.join(f"**{bt.get(t,0)}**" for t in types) + f" | **{c['total']}** |")
    return '\n'.join(rows)

readme = f"""# Founder Park 访谈公开库

Founder Park（极客公园旗下内容品牌）微信公众号自 2023 年 3 月 14 日以来的创业者访谈、对谈、圆桌、闭门会与活动文字沉淀、演讲整理的公开存档。仓库优先为 AI Agent 设计：先用索引定位，再读取单篇 Markdown。

- 仓库：<https://github.com/wonderful259/founder-park-interviews>
- 数据快照：2026-12-29
- 收录：**{c['total']} 篇**（{bt.get('interview',0)} 篇专访、{bt.get('roundtable',0)} 篇圆桌/群访、{bt.get('panel',0)} 篇对谈、{bt.get('talk',0)} 篇演讲/口述、{bt.get('livestream',0)} 篇直播/活动沉淀）
- 原文出处：Founder Park 微信公众号；每篇 frontmatter 的 `original_url` 为准
- 内容许可：CC BY-NC 4.0；脚本许可：MIT

## 数据概览

{table_year()}

时间范围：2023-03-14 至 2026-12-29（账号最早文章为 2022-03-22；按负责人意见，2023-03-14 之前的文章本轮不收录）。数据来自微信公众平台后台「发表记录—全部」逐条抓取，共 1,535 条发表批次、2,148 篇文章；本库收录其中的 **{c['total']} 篇**访谈类内容。完整收录/排除清单见 [`data/inclusion-log.csv`](data/inclusion-log.csv)。

## 收录范围与口径

**收录**

- Founder Park 微信公众号（极客公园团队）自采、自制的访谈、对谈、圆桌、群访；
- 由 Founder Park / 极客公园主办或联合主办的直播、闭门会、Meetup、大会对谈的文字整理与演讲整理；
- 对象以创业者、创始人、联合创始人、CEO 为主；也收录对投资人、产品负责人、科学家的 FP 自采访谈，以及 2023 年 Founder 100 系列中的科技创业者访谈（用标签区分 AI 与非 AI 内容）；
- 2026 年：内部《FP_2026年创业者采访清单》的「2026创业者采访」明细表实际有 51 篇 1:1 创业者专访（概览页仍写 47 篇，存在口径不同步），51 篇全部保留；公开库另补入 1 篇同口径创始人专访（Reverie AI，未进内部主表）、2 篇非创始人 FP 自采专访、5 篇圆桌/群访、1 篇研究者群访、3 篇演讲、8 篇闭门会/直播沉淀。

**不收录**

- 外部媒体采访转载、外部播客/视频访谈的编译稿；
- 纯资讯、融资快讯、产品发布、行业分析、评测、教程、榜单、书单；
- 活动预告、招募、招聘、报名海报；
- 非 Founder Park 自产的读书笔记、外部演讲翻译；
- 阅读、分享、点赞等后台运营数据（留在内部 Excel，不进公开仓库）；
- 内部未发布逐字稿、采访提纲、过程稿。

**边界说明**

- 部分文章在微信后台被标为「转载」，实际是极客公园团队原创并发布在旗下其他账号后，由 Founder Park 转载收录。本库按「极客公园/Founder Park 团队自产」口径保留，例如 2024 年的部分 IF 大会对谈记录。
- 微信公众平台的部分文章已不可访问（预览、活动招募、平台限制或删除）。本快照共抓到 2,058 篇正文；另有 12 篇后台标记为已删除、78 篇暂时无法访问。不可访问者多为活动预告或招募，也含少量可能属于活动沉淀的条目（例如 2026 年 12 月 23 日的年度复盘），均记在 `data/inclusion-log.csv`，未强行收录。
- 本轮起始日期由负责人于 2026-12-29 确定为 **2023-03-14**。早于此日期的 63 篇已收录条目（2022 年 52 篇、2023 年 1–3 月 11 篇）已从公开库移除；`data/inclusion-log.csv` 中仍保留这些文章的全量记录，处理结果记为排除。
- 2026 年内部清单存在数字不同步：概览页写 47 篇，但「2026创业者采访」明细表实际为 51 行（含 Photon 等 4 篇）；公开库以明细表 51 篇为准，47 篇全部包含在 51 篇之中。
- 2026-12-29 14:30 定时发表的 1 篇文章在快照时已可抓取，因此 2026 年文章数为 375，比内部交接待办时的 374 篇多 1 篇。

## 仓库结构

```text
.
├── README.md
├── llms.txt                 # Agent 精简索引（标题/日期/类型/团队/人物/路径）
├── llms-full.txt            # 带摘要、标签、原文链接的完整索引
├── manifest.json            # 唯一权威元数据索引
├── NOTICE.md                # 出处、权利与整理说明
├── LICENSE                  # 内容许可 CC BY-NC 4.0 全文
├── LICENSE-CODE             # 脚本许可 MIT 全文
├── interviews/YYYY/         # 专访（对话_团队_受访者_日期.md）
├── roundtables/YYYY/        # 圆桌/群访
├── panels/YYYY/             # 对谈
├── talks/YYYY/              # 演讲/口述
├── livestreams/YYYY/        # 闭门会/直播/活动文字沉淀
├── assets/YYYY/<source_id>/ # 文章配图
├── data/
│   ├── inclusion-log.csv    # 2,148 篇文章的收录/排除清单
│   └── repo-stats.json
├── docs/validation-report.md
└── scripts/                 # 生成、校验脚本（MIT）
```

## 给 Agent 的读取方式

1. 读 [`llms.txt`](llms.txt)，按年份、标题、团队、人物定位候选；
2. 需要筛选（类型、标签、日期、采访者、场合）时读 [`manifest.json`](manifest.json)；
3. 按 `path` 读取 Markdown，正文首行 H1 即原文标题；`original_url` 是公众号原文；
4. 图片已存放在仓库内，Markdown 中为相对路径，无需访问微信图床。

### MCP 接入

**GitMCP（公开仓库，零部署，推荐直接试用）**

- MCP 地址：`https://gitmcp.io/wonderful259/founder-park-interviews`
- 在支持远程 MCP 的客户端（Claude、Cursor、Codex 等）中添加该地址；
- GitMCP 会读取仓库的 `llms.txt`、`llms-full.txt`、`README.md`，并提供文档检索/读取工具；工具名以客户端实际加载结果为准；
- GitMCP 是第三方托管服务，只对公开仓库可用。若不可用，请回退到官方 GitHub MCP 或本地克隆。

**GitHub 官方 MCP（支持 OAuth / PAT，适合以后扩展私有仓库）**

- 地址：`https://api.githubcopilot.com/mcp/`
- 可调用 `get_file_contents`、`search_code` 等工具读取本仓库；
- 先读 `llms.txt` 或 `manifest.json` 定位，再读取具体文章。

**本地克隆**

```bash
git clone https://github.com/wonderful259/founder-park-interviews.git
cd founder-park-interviews
```

### 查询示例

- 「用 `founder-park-interviews` 这个库，找出 2026 年具身智能方向的创业者访谈，列标题、团队和原文链接，并读其中一篇的团队介绍。」
- 「在 Founder Park 访谈公开库里，哪些 2025 年的访谈聊到了 AI 编程？给出日期、受访者和仓库路径。」
- 「找 2023 年 Founder 100 里关于合成生物的访谈，并读出那篇的正文开头。」
- 「2026 年 AGI Playground 的圆桌和演讲有哪几篇？按日期排列。」

## manifest.json 字段

| 字段 | 说明 |
|---|---|
| `title` | 原文标题 |
| `date` | 发表日期（YYYY-MM-DD） |
| `type` | `interview` 专访 / `roundtable` 圆桌或群访 / `panel` 对谈 / `talk` 演讲或口述 / `livestream` 闭门会、直播、活动文字沉淀 |
| `team` | 主要团队或品牌（非访谈类可为空） |
| `company` | 团队对应的公司名；无法确认时留空或与 team 相同 |
| `entrepreneurs` | 受访者中的创业者/创始人/CEO；非创业者访谈为空 |
| `interviewees` | 受访者名单（与 `roles` 对应；非访谈类为空） |
| `roles` | 受访者或演讲者的身份 |
| `participants` | 圆桌、对谈、活动的参与者（含主持人） |
| `interviewers` | 采访 / 对谈 / 主持 |
| `editors` | 编辑 / 整理 |
| `occasion` | 场合：常规专访、AGI Playground 2026、闭门会等 |
| `tags` | 主题标签（规则+人工补充） |
| `summary` | 公众号摘要或文章摘要 |
| `source` | 固定为 `Founder Park` |
| `original_url` | 公众号原文链接 |
| `original_published_at` | 首发日期 |
| `source_id` | 微信后台 `appmsgid_itemidx`，用于去重与追溯 |
| `needs_review` | 元数据是否仍需人工复核（多数为 false；少量为 true） |
| `path` | 仓库内 Markdown 路径 |
| `images` | 正文配图数量（manifest 中） |
| `chars` | 正文 Markdown 字符数（manifest 中） |

## 文件命名与正文规范

- 专访：`interviews/YYYY/对话_{{团队}}_{{受访者}}_{{YYYY-MM-DD}}.md`；联合受访者用 `_` 连接；保留用户偏好的中文命名，不改为英文 slug。
- 圆桌：`roundtables/YYYY/圆桌_{{主题}}_{{日期}}.md`；对谈：`panels/YYYY/对谈_{{主题}}_{{日期}}.md`；演讲：`talks/YYYY/演讲_{{团队/姓名}}_{{日期}}.md`；直播/活动：`livestreams/YYYY/活动_{{主题}}_{{日期}}.md`。
- 每篇含 YAML frontmatter、H1 原标题、元数据引用块（发表日期、团队、人物、采访/整理、原文链接）和正文。
- 正文保留原始小标题、加粗对话、列表、链接、表格与配图；删除公众号模板尾注、二维码、社群广告位，不删正文内「关注 Founder Park」引导语。
- 图片下载到 `assets/YYYY/<source_id>/`，正文使用相对路径。

## 版权与许可

文章与图片的著作权归 Founder Park、极客公园、受访者及各自权利人所有。文本与配图以 **CC BY-NC 4.0** 提供，仅限非商业性的学习、研究、引用与内部检索；商业使用、二次分发需另行取得权利人许可。`scripts/` 下的代码以 **MIT** 许可提供。详见 [NOTICE.md](NOTICE.md)、[LICENSE](LICENSE)、[LICENSE-CODE](LICENSE-CODE)。

## 数据校验与维护

- `docs/validation-report.md`：字段、路径、图片、重复项与模板残留的校验结果；
- `data/inclusion-log.csv`：全部 2,148 篇文章的收录/排除清单与原因；
- 更新流程：重新登录微信公众平台后台 → 抓取「全部」类型发表记录 → 读取 `scripts/` 流程 → 人工复核新增候选 → 更新 `manifest.json`、`llms.txt`、`llms-full.txt` 与本文件；
- 本库只保存公开内容，不保存后台指标、Cookie、token 或内部过程文件。

## 联系与勘误

发现署名、日期、原文链接或收录范围错误，请在 GitHub Issue 提出；权利人要求删除特定内容时，我们会核实后处理。
"""
(REPO / 'README.md').write_text(readme, encoding='utf-8')
json.dump({'generated_at': '2026-12-29', 'counts': c}, open(REPO / 'data' / 'repo-stats.json', 'w'), ensure_ascii=False, indent=1)
print('docs written', c['total'], c['by_type'])
