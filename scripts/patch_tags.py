# -*- coding: utf-8 -*-
import json, yaml
from pathlib import Path
REPO=Path(__file__).resolve().parent.parent
TAGS={
 '对话齐俊元：大厂都在做的 Personal AI':['Personal AI','AI 助手'],
 '字节出来的 00 后团队，做了一款主动式 AI 桌面助手':['AI 硬件','AI 助手','桌面 Agent'],
 '张鹏对谈王蓓、段江':['AI 创业','Prosumer','投资'],
 '中国 AI 投资人：练习时长两年半':['投资','AI 创业'],
 '对谈闵可锐、方汉和吴翼':['大模型','AI 应用','DeepSeek'],
 '张鹏对谈汪华、袁进辉、胡修涵':['AI 创业','投资','大模型'],
 '对话汪华、袁进辉：C.AI并购事件':['AI 陪伴','并购','AI 创业'],
 '创业者聊 Sora':['AI 视频','Sora','创业'],
 'AI-Native的产品要怎么做':['产品设计','AI 应用'],
 '创业者深度解读苹果Vision Pro':['XR','Vision Pro','空间计算'],
 '19 位创业者的闭门交流':['AIGC','闭门会','创业'],
 '和四位国内创业者聊一聊，AIGC 创业的机会在哪里':['AIGC','创业','大模型'],
}
m=json.load(open(REPO/'manifest.json'))
for a in m['articles']:
    if not a.get('tags'):
        for k,v in TAGS.items():
            if k in a['title']:
                a['tags']=v; break
json.dump(m,open(REPO/'manifest.json','w'),ensure_ascii=False,indent=1)
for a in m['articles']:
    p=REPO/a['path']; txt=p.read_text(encoding='utf-8')
    parts=txt.split('---\n',2)
    fm=yaml.safe_load(parts[1]); body=parts[2]
    fm['tags']=a['tags']
    fm['path']=a['path']
    new='---\n'+yaml.safe_dump(fm,allow_unicode=True,sort_keys=False,default_flow_style=False,width=1000).strip()+'\n---\n'+body
    p.write_text(new,encoding='utf-8')
print('patched')
