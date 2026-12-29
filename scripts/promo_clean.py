# -*- coding: utf-8 -*-
import re

CUT_TO_END = [
    'Founder 100 栏目一直在招募',
    '一直在招募优秀的科技创业者做客我们的直播间',
    '一直在招募优秀的科技创业者来做客我们的直播间',
    '一直在招募优秀的科技创业者',
    '关于 「Rebuild」', '关于「Rebuild」',
    '如果你关注大模型领域，欢迎扫码加入',
    '如果你有投身大模型创业的想法',
    '**关于交流群：**', '关于交流群：',
    '正在招募中，请扫码报名',
    'Workshop 分享者正在招募中',
    '变量资本管理合伙人吴江和极客公园研究员王式，是 Tech Insight Corner',
    '来给 Founder Park 加个星标吧',
    '加入「AI 产品市集」飞书群！',
    '如果你想参与下一期 Meetup',
    '目前，昂首 EV1 已在中国市场开启首批先锋试驾报名',
    '想参加下一期 Meetup',
    '我们会继续举办',
    '如果你也想参与',
    '欢迎希望参与下一期 Meetup',
]
DROP_PARA = [
    '长按识别图中二维码即可申请参与「Rebuild」直播',
    '扫码了解 Global Ready',
    '欢迎扫码，加入「AI 产品市集」飞书群',
    '本次活动名额有限，需先扫码报名才可入会',
    '扫描二维码，填写闭门讨论报名表',
    '扫描下方二维码报名，加入 Hackathon',
    '长按识别二维码填写入群申请表',
    '如果你是 AI 创业者，已经有产品 demo，欢迎扫码填写下方表单',
    '如果你正在做面向全球市场的 AI 产品，欢迎报名',
    '文章内容为本次 Workshop 的部分精华版分享，完整视频内容可扫码购买',
    '向大家推荐 Asu Capital Partners',
    '（GLOBAL READY 第二季招募已经开始',
    '我们也邀请更多关注大模型行业的朋友们',
    '本周四（明天）晚 8 点，来「AGI Doer Talk」',
    '本周六下午，报名参见文末长图',
    '欢迎扫码报名',
    '扫描二维码报名',
    '欢迎扫码加入我们',
    '如果你关注大模型领域，欢迎扫码加入我们的大模型交流群',
    '如果你关注大模型领域,欢迎扫码加入',
    '欢迎感兴趣、想讨论的朋友扫描海报二维码',
    '欢迎扫码，加入「AI 产品市集」',
    '欢迎扫码加入「AI 产品市集」',
    '我们希望把更多愿意思考和有创业意向的人聚集在一起',
]
IMG_ONLY = re.compile(r'^!\[[^\]]*\]\([^)]*\)$')

def is_promo(par):
    p = par.strip()
    if any(k in p for k in CUT_TO_END):
        return 'cut'
    if any(k in p for k in DROP_PARA):
        return 'drop'
    return None

def clean_promos(md):
    paras = md.split('\n\n')
    out = []
    i = 0
    while i < len(paras):
        p = paras[i]
        kind = is_promo(p)
        if kind == 'cut':
            break
        if kind == 'drop':
            # 丢弃该段，以及紧跟的图片段/空白段
            i += 1
            while i < len(paras) and (not paras[i].strip() or IMG_ONLY.match(paras[i].strip())):
                i += 1
            continue
        out.append(p)
        i += 1
    md = '\n\n'.join(out)
    md = re.sub(r'\n{3,}', '\n\n', md).strip()
    return md
