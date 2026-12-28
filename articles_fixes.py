# -*- coding: utf-8 -*-
"""按《聚青春》正文边界审核清单（2026-12-28）修正文章结构。
在 gen_articles.main() 生成 entries 后调用；只改数据，不删原文。
被移出的内容放进 entry['extras']，在文章页末尾以「同页其他文字」展示。
"""


def _p(*xs):
    return [{"t": "p", "text": x} for x in xs]


def _head(text, rest):
    out = []
    if text:
        out.append({"t": "h", "text": text})
    if rest:
        out.append({"t": "p", "text": rest})
    return out


def _split_first(p_text, head):
    """把段首的小标题从正文拆出来"""
    if p_text.startswith(head):
        return _head(head, p_text[len(head):].lstrip("　 "))
    return [{"t": "p", "text": p_text}]


def _join_short(ps):
    """OCR 逐字成段的文本：直接拼接成连续文本"""
    return "".join(x.strip() for x in ps)


def fix_a01(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:8])
    e["extras"] = [
        {"kind": "照片旁文字", "title": "校门里的旧时光", "scan": "p011", "paras": p[8:15]},
        {"kind": "小故事", "title": "救命的萝卜", "by": "皮皮（徐可为）", "scan": "p012", "paras": p[15:17]},
        {"kind": "照片说明", "title": "1998 年春节，峰华饭店", "scan": "p012", "paras": p[17:18]},
        {"kind": "留言", "title": "写给二十年后的相聚", "scan": "p012", "paras": p[18:21]},
    ]
    e["paras"] = p[:8]


def fix_a05(e):
    p = e["paras"]
    heads = {3: "格桑花", 7: "台球", 10: "冰激凌店", 16: "校园的早餐", 22: "小什字", 26: "桐树街"}
    blocks = []
    for i, t in enumerate(p[:35]):
        if i in heads:
            blocks += _split_first(t, heads[i])
        elif i == 34 and blocks and blocks[-1]["t"] == "p" and t == "的失落。":
            blocks[-1]["text"] += t          # 跨行断句合并
        else:
            blocks.append({"t": "p", "text": t})
    e["blocks"] = blocks
    new_page(e, "家乡的雪", "尚云", "p022", p[35:39])
    e["extras"] = []
    e["paras"] = [b["text"] for b in blocks if b["t"] == "p"]


def fix_a06(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:11])
    t12 = p[11]
    k = t12.find("——杜志敏")
    poem = t12[:k + len("——杜志敏")]
    rest = t12[k + len("——杜志敏"):].lstrip()
    if rest.startswith("贰"):
        rest = rest[1:]
    e["extras"] = [
        {"kind": "照片题诗", "title": "弹指一挥二十载", "by": "杜志敏", "scan": "p024", "paras": [poem.replace("——杜志敏", "")], "by_note": "——杜志敏"},
        {"kind": "章节导语", "title": "心在召唤 梦回故乡（第二章导语）", "scan": "p026", "paras": [rest] + p[12:18]},
    ]
    new_page(e, "永恒的记忆——高中毕业20周年聚会倡议书", "", "p027",
             [x.replace("——高中毕业20 周年聚会倡议书", "").replace("——高中毕业20周年聚会倡议书", "") for x in p[18:26]])
    e["paras"] = p[:11]


def fix_a15(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:38])
    e["extras"] = [
        {"kind": "留言", "title": "李世虎留言", "by": "李世虎", "scan": "p111", "paras": p[56:69]},
        {"kind": "诗酒赠言", "title": "付奕龙敬酒诗文", "by": "付奕龙", "scan": "p112", "paras": p[69:79]},
        {"kind": "章节导语", "title": "第七章《肆意青春任飞扬》导语", "scan": "p114", "join": True, "paras": p[79:170]},
        {"kind": "竖排诗", "title": "稚嫩的鹰（原书竖排）", "by": "尚云", "scan": "p115", "join": True, "paras": p[170:278]},
    ]
    new_page(e, "庆圆", "韩文生 老师", "p110", ["".join(x.strip() for x in p[38:56])])
    e["paras"] = p[:38]


FIXERS = {"a01": fix_a01, "a05": fix_a05, "a06": fix_a06, "a15": fix_a15}


NEW_PAGES = []


def new_page(e, title, author, scan, paras, subtitle=""):
    """把移出的独立作品登记为单独文章页（a35 起）"""
    NEW_PAGES.append({
        "title": title, "author": author, "start": int(scan.lstrip("p")), "end": int(scan.lstrip("p")),
        "slug": e.get("slug"), "chapname": e.get("chapname"), "subtitle": subtitle,
        "paras": [x for x in paras if x.strip()],
    })


def apply_fixes(entries):
    for e in entries:
        fn = FIXERS.get(e["id"])
        if fn:
            fn(e)
            e["chars"] = sum(len(x) for x in e["paras"])
    # 独立作品另立页面
    ids = {e["id"] for e in entries}
    seq = 35
    for np in NEW_PAGES:
        while f"a{seq}" in ids:
            seq += 1
        aid = f"a{seq}"
        np["id"] = aid
        np["chars"] = sum(len(x) for x in np["paras"])
        entries.append(np)
        ids.add(aid)
        seq += 1
    for e in entries:
        fn = FIXERS.get(e["id"])
        if fn and e["id"] in {n["id"] for n in NEW_PAGES}:
            fn(e)
            e["chars"] = sum(len(x) for x in e["paras"])
    return entries


def fix_a08(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:2])
    t8 = p[7]
    k = t8.find("聚会的日子一天天临近")
    msg = p[2:7] + [t8[:k] + "—— 张霞光  2015.6.3"]
    rest8 = t8[k:]
    t10 = p[9]
    k2 = t10.find("叁")
    poem = t10[:k2].replace("叁", "")
    intro = t10[k2 + 1:]
    e["extras"] = [
        {"kind": "留言", "title": "张霞光 2015.6.3", "by": "张霞光", "scan": "p038", "paras": msg},
        {"kind": "诗", "title": "青春记忆（诗/兰州同学会）", "by": "兰州同学会", "scan": "p039", "paras": [poem]},
        {"kind": "章节导语", "title": "离你最近的方向（第三章导语）", "scan": "p048", "paras": [rest8, p[8], intro] + p[10:13]},
        {"kind": "旅途文字", "title": "久居一城（重逢篇，标题以原图复核）", "scan": "p049", "paras": p[13:18]},
    ]
    e["paras"] = p[:2]


def fix_a16(e):
    p = e["paras"]
    e["author"] = ""
    e["subtitle"] = "照片题字：有你们 有青春（徐若鸿）"
    blocks = _p(*p[:3]) + [{"t": "p", "text": "—— 李红芳"}]
    t4 = p[3]
    k = t4.find("亲爱的同学们")
    blocks.append({"t": "p", "text": "照片题字：有你们 有青春 —— 徐若鸿"})
    msg2 = [t4[k:], p[4], p[5], "—— 张莉"]
    poem = (p[6].replace("——张莉", "") + "".join(p[7:15])).strip()
    e["blocks"] = blocks
    e["extras"] = [
        {"kind": "留言", "title": "张莉留言", "by": "张莉", "scan": "p118", "paras": msg2},
    ]
    new_page(e, "那年", "张莉", "p119", [poem])
    e["paras"] = [b["text"] for b in blocks]


def fix_a30(e):
    p = e["paras"]
    blocks = _p(*p[:9]) + [{"t": "p", "text": "感谢庆阳一中 20 年同学聚会！  2016 年 7 月 18 日"}]
    t10 = p[9]
    k = t10.find("茫然中")
    poem_tail = t10[k:]
    e["blocks"] = blocks
    e["extras"] = [
        {"kind": "图注", "title": "照片年份", "text": "1989 · 1995 · 2015", "scan": "p162"},
    ]
    new_page(e, "同学二十年聚", "", "p163", [poem_tail + "".join(p[10:22])])
    e["paras"] = [b["text"] for b in blocks]


def fix_a31(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:11])
    t14 = p[13]
    k = t14.find("筹备了半年多")
    poem = "".join(p[11:13]) + t14[:k].replace("——刘璟", "") + "—— 刘璟"
    rest = t14[k:]
    t18 = p[17]
    k2 = t18.find("子午岭秋色")
    poem2 = t18[:k2]
    by = ""
    if "——韩文生老师" in poem2:
        poem2, _ = poem2.split("——韩文生老师", 1)
        by = "韩文生 老师"
    e["extras"] = [
        {"kind": "独立诗文", "title": "岁月如河（刘璟）", "by": "刘璟", "scan": "p165", "paras": [poem]},
        {"kind": "编辑图文", "title": "聚会之后的记述", "scan": "p166", "paras": [rest] + p[14:17]},
        {"kind": "诗文", "title": "雪松与泰山石", "by": by, "scan": "p167", "paras": [poem2]},
        {"kind": "图注", "title": "子午岭秋色", "text": "照片题名：子午岭秋色", "scan": "p169"},
    ]
    e["paras"] = p[:11]


FIXERS.update({"a08": fix_a08, "a16": fix_a16, "a30": fix_a30, "a31": fix_a31})


def fix_a03(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:9])
    e["extras"] = [
        {"kind": "留言", "title": "给老同学的话", "scan": "p015", "paras": [p[9]]},
        {"kind": "留言", "title": "赵盛辉 留言", "by": "赵盛辉", "scan": "p015",
         "paras": ["于千万人中，我们相遇，青春岁月，共同求高步难，纵使那脚步稚嫩，回首也感亲切，常相思、相忆，伴心海的春潮律动、回旋……"]},
        {"kind": "留言", "title": "雷效英 留言", "by": "雷效英", "scan": "p015",
         "paras": ["无论年华沧桑、容颜成熟，让我们共同守护这一份纯真的青春记忆。"]},
        {"kind": "留言", "title": "赵鹏 留言", "by": "赵鹏", "scan": "p015",
         "paras": ["流水不因石而阻，友谊不因远而疏。"]},
        {"kind": "留言", "title": "张亚娟 留言", "by": "张亚娟", "scan": "p015",
         "paras": ["虽岁月渐远，但此情正浓。"]},
    ]
    e["paras"] = p[:9]


def fix_a04(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:15])
    t16 = p[15]
    k = t16.find("一手好牌要不起")
    e["extras"] = [
        {"kind": "照片题字", "title": "花儿少年婴儿肥", "scan": "p018", "paras": [t16[:k].strip()]},
        {"kind": "照片题字", "title": "一手好牌要不起", "scan": "p018", "paras": [t16[k:].strip()]},
    ]
    e["paras"] = p[:15]


def fix_a13(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:5])
    intro = list(p[5:])
    if intro and intro[0].startswith("陆"):
        intro[0] = intro[0][1:].strip()
    e["extras"] = [{"kind": "章节导语", "title": "师生欢聚一堂（第六章导语）", "scan": "p100", "paras": intro}]
    e["paras"] = p[:5]


def fix_a14(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:3])
    e["extras"] = [{"kind": "框内留言", "title": "米凯留言", "by": "米凯", "scan": "p108", "paras": p[3:4]}]
    e["paras"] = p[:3]


def fix_a17(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:22])
    e["extras"] = [{"kind": "照片留言与题字", "title": "聚会照片旁的文字（p122–p126）", "scan": "p122", "paras": p[22:35]}]
    e["paras"] = p[:22]


def fix_a20(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:11])
    new_page(e, "2015贺岁杯", "", "p134", p[11:14])
    e["paras"] = p[:11]


def fix_a25(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:16])
    intro = list(p[16:])
    if intro and intro[0].startswith("拾"):
        intro[0] = intro[0][1:].strip()
    # 合并被切断的省略号段
    merged = []
    for x in intro:
        if merged and x.strip() in ("…", "……"):
            merged[-1] += x
        else:
            merged.append(x)
    e["extras"] = [{"kind": "章节导语", "title": "同窗情地久天长（第十章导语）", "scan": "p156", "paras": merged}]
    e["paras"] = p[:16]


def fix_a26(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:7])
    e["extras"] = [{"kind": "留言", "title": "刘彦国留言", "by": "刘彦国", "scan": "p157", "paras": p[7:8]}]
    e["paras"] = p[:7]


FIXERS.update({"a03": fix_a03, "a04": fix_a04, "a13": fix_a13, "a14": fix_a14,
               "a17": fix_a17, "a20": fix_a20, "a25": fix_a25, "a26": fix_a26})


def fix_a12(e):
    p = e["paras"]
    e["author"] = ""
    e["subtitle"] = "九二届初三二班 · 班会篇各班图文"
    blocks = [{"t": "p", "text": p[0]}, {"t": "h", "text": "初三二班 · 图集题字"}]
    blocks += _p(*p[1:7])
    blocks.append({"t": "h", "text": "题字（朱键、蔡作鹏）"})
    t7 = p[7]
    k = t7.find("公元2015")
    t7a, t7b = t7[:k], t7[k:]
    blocks += _p(t7a)
    blocks.append({"t": "h", "text": "初九二届四班 · 聚会记述"})
    blocks += _p(t7b, p[8], p[9])
    blocks.append({"t": "h", "text": "高一一班 · 照片摘引"})
    blocks += _p(*p[10:15])
    blocks.append({"t": "h", "text": "高一二班"})
    blocks += _p(*p[15:23])
    t23 = p[23]
    k23 = t23.find("三班是个爱意浓浓的班")
    blocks += _p(t23[:k23])
    blocks.append({"t": "h", "text": "高一三班 · 贺建平"})
    t24 = p[24]
    k24 = t24.find("我们骄傲的四班")
    blocks += _p((t23[k23:] + t24[:k24]).strip())
    blocks.append({"t": "h", "text": "我们骄傲的四班 · 文 / 方宪德老师"})
    four = [t24[k24:]] + p[25:27]
    blocks += _p(*four)
    blocks.append({"t": "h", "text": "照片文字"})
    blocks += _p(*p[27:31])
    e["blocks"] = blocks
    e["paras"] = [b["text"] for b in blocks if b["t"] == "p"]
    new_page(e, "我们骄傲的四班", "方宪德 老师", "p094", four)


FIXERS["a12"] = fix_a12


def fix_a07(e):
    p = e["paras"]
    e["author"] = "张亦弛"
    def cut(t, h):
        return t[len(h):].lstrip("　 ") if t.startswith(h) else t
    blocks = [{"t": "h", "text": "二十年，一切都刚刚好"}, {"t": "p", "text": p[0]},
              {"t": "p", "text": p[1]},
              {"t": "h", "text": "聚青春＋"}, {"t": "p", "text": cut(p[2], "二十年，一切都刚刚好")},
              {"t": "p", "text": p[3]},
              {"t": "h", "text": "金刚葫芦娃"}, {"t": "p", "text": cut(p[4], "聚青春+").lstrip("＋+ ")},
              {"t": "p", "text": p[5]},
              {"t": "h", "text": "有一种儿时的记忆叫洋芋布拉"}, {"t": "p", "text": cut(p[6], "金刚葫芦娃")},
              {"t": "p", "text": p[7]},
              {"t": "h", "text": "追忆匆匆那年，TODAY TOGETHER"}, {"t": "p", "text": cut(p[8], "有一种儿时的记忆叫洋芋布拉")},
              {"t": "p", "text": p[9]},
              {"t": "h", "text": "西峰，西峰"}, {"t": "p", "text": cut(p[10], "追忆匆匆那年，TODAY TOGETHER")},
              {"t": "p", "text": p[11]}]
    e["blocks"] = blocks
    e["paras"] = [b["text"] for b in blocks if b["t"] == "p"]


FIXERS["a07"] = fix_a07


def fix_a11(e):
    p = e["paras"]
    def cut(t, h):
        return t[len(h):].lstrip("　 ") if t.startswith(h) else t
    t10 = cut(cut(p[9], "高天厚土"), "古老文明")
    k = t10.find("——尚宪年")
    msg = t10[:k].strip() if k >= 0 else t10
    youyun = p[10]
    k2 = youyun.find("又云")
    blocks = [{"t": "h", "text": "高天厚土"}, {"t": "p", "text": p[0]}, {"t": "p", "text": p[1]},
              {"t": "h", "text": "古老文明"}]
    blocks += _p(*p[2:9])
    blocks += _p(youyun[k2:] if k2 >= 0 else youyun)
    blocks += _p(*p[11:14])
    blocks.append({"t": "h", "text": "传统文化"})
    blocks += _p(cut(p[14], "传统文化"), p[15])
    blocks.append({"t": "h", "text": "红色遗存"})
    blocks += _p(cut(p[16], "红色遗存"), p[17])
    e["blocks"] = blocks
    e["paras"] = [b["text"] for b in blocks if b["t"] == "p"]
    t21 = p[20]
    k21 = t21.find("肆")
    chai = p[18:20] + ["—— 柴亚锋"]
    intro = [t21[k21 + 1:]] + p[21:22]
    e["extras"] = [
        {"kind": "框内留言", "title": "世界那么大，我就想回西峰去看看！", "by": "尚宪年", "scan": "p059", "paras": [msg]},
        {"kind": "留言", "title": "柴亚锋 留言", "by": "柴亚锋", "scan": "p060", "paras": chai},
        {"kind": "章节导语", "title": "风雨兼程回庆阳（第四章导语）", "scan": "p062", "paras": intro},
    ]
    new_page(e, "2015年9月30日 于北京西客站回家路上", "刘彦国", "p063", p[22:28])


FIXERS["a11"] = fix_a11


def fix_a10(e):
    p = e["paras"]
    e["subtitle"] = "重逢篇 · 图文专题"
    t2 = p[2]
    k = t2.find("人生何处不相逢")
    blocks = [{"t": "h", "text": "爸爸妈妈去哪儿之杭州行"},
              {"t": "p", "text": p[0].replace("爸爸妈妈去哪儿之杭州行", "", 1)}, {"t": "p", "text": p[1]}]
    e["blocks"] = blocks
    e["paras"] = [b["text"] for b in blocks if b["t"] == "p"]
    e["extras"] = [
        {"kind": "照片题诗", "title": "西峰，羊年", "by": "张亦弛", "scan": "p057", "paras": [t2[:k].strip()]},
        {"kind": "图文随笔", "title": "人生何处不相逢", "scan": "p058", "paras": [t2[k:], p[3], p[4]]},
    ]


def fix_a18(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:29])
    e["slug"] = "huaxu"
    e["chapname"] = "花絮篇"
    intro = "".join(x.strip() for x in p[31:204])
    e["extras"] = [{"kind": "章节导语", "title": "你还在我身旁（第八章导语）", "by": "贺涛", "scan": "p130",
                    "paras": [intro]}]
    e["paras"] = p[:29]


def fix_a23(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:12])
    t = p[12]
    k1 = t.find("你我情谊犹如日出")
    k2 = t.find("无兄弟不篮球")
    k3 = t.find("阔别二十载")
    e["extras"] = [
        {"kind": "照片文字", "title": "比赛虽然已经结束", "scan": "p139", "paras": [t[:k1].strip()]},
        {"kind": "照片文字", "title": "你我情谊犹如日出", "scan": "p140", "paras": [t[k1:k2].strip()]},
        {"kind": "篮球照片留言", "title": "无兄弟不篮球", "by": "闫博昌", "scan": "p142", "paras": [t[k2:k3].strip()]},
        {"kind": "篮球照片留言", "title": "阔别二十载", "by": "尚小龙", "scan": "p143", "paras": [t[k3:].strip()]},
    ]
    e["paras"] = p[:12]


def fix_a24(e):
    p = e["paras"]
    e["slug"] = "tiyu"
    e["chapname"] = "体育篇"
    e["subtitle"] = "原书 p144 体育图集题字：同学三载青春作伴　老友团聚温暖深情"
    e["author"] = "雷茜"
    t = p[0].replace("——雷茜", "", 1)
    if t.startswith("玖"):
        t = t[1:]
    k = t.find("聚会的午餐是饸饹面")
    intro = t[:k].strip()
    food = t[k:]
    if intro.endswith("笑了"):
        intro = intro[:-2] + "笑了。"
    e["blocks"] = [{"t": "p", "text": "同学三载青春作伴，老友团聚温暖深情。"}]
    e["paras"] = ["同学三载青春作伴，老友团聚温暖深情。"]
    e["extras"] = [
        {"kind": "章节导语", "title": "难忘饸饹面飘香（美食篇导语）", "scan": "p146", "paras": [intro]},
        {"kind": "美食图文", "title": "饸饹面", "scan": "p147", "paras": [food] + p[1:4]},
        {"kind": "美食图文", "title": "洋芋包子的故事", "scan": "p147", "paras": p[4:6]},
    ]


def fix_a29(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:8])
    text = "".join(x.strip() for x in p[8:51])
    # 按句号聚合成段（原书段落无法从 OCR 逐行还原）
    import re as _re
    sents = _re.findall(r"[^。！？]*[。！？]|[^。！？]+$", text)
    paras, cur = [], ""
    for s in sents:
        cur += s
        if cur.count("。") >= 3:
            paras.append(cur)
            cur = ""
    if cur:
        paras.append(cur)
    e["paras"] = p[:8]
    e["subtitle"] = "——廿载同窗聚首小吟"
    e["author"] = "诗 / 上官勇刚"
    new_page(e, "聚会杂记", "南军锋", "p161", paras, subtitle="2016 年 7 月 14 日于南京")


FIXERS.update({"a10": fix_a10, "a18": fix_a18, "a23": fix_a23, "a24": fix_a24, "a29": fix_a29})


def fix_a09(e):
    p = e["paras"]
    blocks = [{"t": "p", "text": p[0]}, {"t": "p", "text": p[1] + p[2]}]
    blocks += _p(*p[3:])
    e["blocks"] = blocks
    e["paras"] = [b["text"] for b in blocks]


def fix_a19(e):
    p = e["paras"]
    blocks = _p(*p[:6]) + [{"t": "quote", "text": p[6]}] + _p(*p[7:])
    e["blocks"] = blocks
    e["paras"] = [b["text"] for b in blocks]


def fix_a21(e):
    p = e["paras"]
    t = p[18]
    h = "高三甲队名单"
    blocks = _p(*p[:18]) + [{"t": "h", "text": h},
                            {"t": "p", "text": (t[len(h):].lstrip("：: ") if t.startswith(h) else t)}] + _p(*p[19:])
    e["blocks"] = blocks
    e["paras"] = [b["text"] for b in blocks if b["t"] != "h"]


def fix_a22(e):
    p = e["paras"]
    h = "高三乙队名单"
    blocks = _p(*p[:3]) + [{"t": "h", "text": h},
                           {"t": "p", "text": (p[3][len(h):].lstrip("：: ") if p[3].startswith(h) else p[3])}]
    e["blocks"] = blocks
    e["paras"] = [b["text"] for b in blocks if b["t"] != "h"]


def fix_a28(e):
    p = e["paras"]
    blocks = _p(*p[:13]) + [{"t": "p", "text": p[13] + p[14]}] + _p(*p[15:])
    e["blocks"] = blocks
    e["paras"] = [b["text"] for b in blocks]


def fix_a32(e):
    p = e["paras"]
    e["author"] = "任万军"
    e["subtitle"] = "——为庆阳一中九五届学生毕业二十年聚会作"
    if p and not p[0].startswith("序"):
        p[0] = "序：" + p[0]


def fix_a34(e):
    e["author"] = "杨治国 老师"


FIXERS.update({"a09": fix_a09, "a19": fix_a19, "a21": fix_a21, "a22": fix_a22,
               "a28": fix_a28, "a32": fix_a32, "a34": fix_a34})


def fix_a02(e):
    p = e["paras"]
    if len(p) > 1 and p[-1].strip() == p[-2].strip():
        p = p[:-1]
    if p and p[-1].strip() and p[-1] in p[:-1]:
        p = p[:-1]
    e["paras"] = p


FIXERS["a02"] = fix_a02


# ===== 第二轮审核（2026-12-28）：署名与归属 =====

def fix_a01(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:8])
    story = [p[15].replace("救命的萝卜", "", 1).strip(), p[16]]
    e["extras"] = [
        {"kind": "照片旁文字", "title": "校门里的旧时光", "scan": "p011", "paras": p[8:15]},
        {"kind": "小故事", "title": "救命的萝卜", "note": "原书未署名", "scan": "p012", "paras": story},
        {"kind": "照片说明", "title": "1998 年春节，峰华饭店", "scan": "p012", "paras": p[17:18]},
        {"kind": "留言", "title": "写给二十年后的相聚", "by": "张沈峰", "scan": "p012", "paras": p[18:21]},
    ]
    e["paras"] = p[:8]


def fix_a03(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:9])
    e["extras"] = [
        {"kind": "寄语", "title": "雷效英 寄语", "by": "雷效英", "scan": "p015",
         "paras": ["于千万人中，我们相遇，青春岁月，共同求高步难，纵使那脚步稚嫩，回首也感亲切，常相思、相忆，伴心海的春潮律动、回旋……"]},
        {"kind": "寄语", "title": "赵鹏 寄语", "by": "赵鹏", "scan": "p015",
         "paras": ["无论年华沧桑、容颜成熟，让我们共同守护这一份纯真的青春记忆。"]},
        {"kind": "寄语", "title": "张亚娟 寄语", "by": "张亚娟", "scan": "p015",
         "paras": ["流水不因石而阻，友谊不因远而疏。", "虽岁月渐远，但此情正浓。"]},
        {"kind": "寄语", "title": "赵盛辉 寄语", "by": "赵盛辉", "scan": "p015",
         "paras": ["有那么一个班，有那么一群人，有那么一场考试，然后大家都散了，好想念你们，老同学，想念那些年和我一起疯过的小伙伴。"]},
    ]
    e["paras"] = p[:9]


def fix_a06(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:11])
    t12 = p[11]
    k = t12.find("——杜志敏")
    poem = t12[:k]
    rest = t12[k + len("——杜志敏"):].lstrip()
    if rest.startswith("贰"):
        rest = rest[1:]
    e["extras"] = [
        {"kind": "照片题诗", "title": "弹指一挥二十载", "by": "杜志敏", "scan": "p024", "paras": [poem]},
        {"kind": "章节导语", "title": "心在召唤 梦回故乡（第二章导语）", "scan": "p026", "paras": [rest] + p[12:18]},
    ]
    e["paras"] = p[:11]
    new_page(e, "永恒的记忆——高中毕业20周年聚会倡议书", "", "p027",
             [x.replace("——高中毕业20 周年聚会倡议书", "").replace("——高中毕业20周年聚会倡议书", "") for x in p[18:26]])


def fix_a08(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:2])
    t8 = p[7]
    k = t8.find("聚会的日子一天天临近")
    msg = p[2:7] + ["2015.6.3"]
    rest8 = t8[k:]
    t10 = p[9]
    k2 = t10.find("叁")
    poem = t10[:k2]
    intro = t10[k2 + 1:]
    e["extras"] = [
        {"kind": "留言", "title": "张霞光 2015.6.3", "by": "张霞光", "scan": "p038", "paras": msg},
        {"kind": "筹备图文", "title": "聚会的日子一天天临近", "note": "原书未署名", "scan": "p038", "paras": [rest8, p[8]]},
        {"kind": "诗", "title": "青春记忆（诗/兰州同学会）", "by": "兰州同学会", "scan": "p039", "paras": [poem]},
        {"kind": "章节导语", "title": "离你最近的方向（第三章导语）", "scan": "p048", "paras": [intro] + p[10:13]},
        {"kind": "旅途文字", "title": "久居一城（重逢篇，标题以原图复核）", "note": "原书未署名", "scan": "p049", "paras": p[13:18]},
    ]
    e["paras"] = p[:2]


def fix_a09(e):
    e["author"] = "刘璟"


def fix_a12(e):
    p = e["paras"]
    e["author"] = ""
    e["subtitle"] = "九二届初三二班 · 班会篇各班图文（原页汇编）"
    t7 = p[7]
    k_cai = t7.find("情谊如山")
    k_2015 = t7.find("公元2015")
    zhujian = t7[:k_cai].replace("——朱键", "")
    caizp = t7[k_cai:k_2015].replace("——蔡作鹏", "")
    t24 = p[24]
    k_he = t24.find("我们不但")
    k_heby = t24.find("——贺建平")
    sanban = t24[:k_he]
    hejianping = t24[k_he:k_heby]
    e["blocks"] = [{"t": "p", "text": p[0]}]
    e["paras"] = [p[0]]
    e["extras"] = [
        {"kind": "配图诗", "title": "初三二班 · 配图诗", "note": "原书未署名", "scan": "p082", "paras": p[1:7]},
        {"kind": "题字", "title": "二十年的约定与期待", "by": "朱键", "scan": "p083", "paras": [zhujian]},
        {"kind": "诗", "title": "情谊如山，光阴若水", "by": "蔡作鹏", "scan": "p084", "paras": [caizp]},
        {"kind": "文章", "title": "初九二届四班 · 聚会记述", "by": "刘国宁", "scan": "p086", "paras": [t7[k_2015:], p[8], p[9]]},
        {"kind": "摘引", "title": "哦，一班（摘自朱洪涛《哦，高一一班》）", "scan": "p088",
         "paras": p[10:15], "link": "/articles/a06.html", "link_text": "阅读《哦，高一一班》全文 →"},
        {"kind": "配图文章", "title": "因为常常分别，才深深懂得重逢的意义", "note": "原书未署名", "scan": "p089", "paras": p[15:23] + [p[23][:p[23].find("三班是个爱意浓浓的班")]]},
        {"kind": "配图文字", "title": "三班是个爱意浓浓的班", "note": "原书未署名", "scan": "p092", "paras": [p[23][p[23].find("三班是个爱意浓浓的班"):] + sanban]},
        {"kind": "题字", "title": "我们不但有回望的过去，还有正在前行的远方", "by": "贺建平", "scan": "p093", "paras": [hejianping]},
        {"kind": "链接", "title": "我们骄傲的四班 · 文 / 方宪德老师", "scan": "p094",
         "paras": [], "link": "/articles/a38.html", "link_text": "阅读《我们骄傲的四班》全文 →"},
        {"kind": "配图文字", "title": "重逢了你，也重逢了我", "by": "余筱", "scan": "p096", "paras": p[27:31]},
    ]
    k_we = t24.find("我们骄傲的四班")
    new_page(e, "我们骄傲的四班", "方宪德 老师", "p094", [t24[k_we:]] + p[25:27])


def fix_a16(e):
    p = e["paras"]
    e["author"] = ""
    e["subtitle"] = "照片题字与留言汇编"
    e["blocks"] = [{"t": "h", "text": "照片题字"}, {"t": "p", "text": "有你们 有青春 —— 徐若鸿"}]
    t4 = p[3]
    k = t4.find("亲爱的同学们")
    e["extras"] = [
        {"kind": "留言", "title": "李红芳寄语", "by": "李红芳", "scan": "p116", "paras": p[0:3]},
        {"kind": "留言", "title": "张莉留言", "by": "张莉", "scan": "p118", "paras": [t4[k:], p[4], p[5], "2015.10.7 于兰州"]},
    ]
    e["paras"] = ["有你们 有青春 —— 徐若鸿"]
    poem = (p[6].replace("——张莉", "") + "".join(p[7:15])).strip()
    new_page(e, "那年", "张莉", "p119", [poem])


def fix_a17(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:22])
    e["extras"] = [
        {"kind": "寄语", "title": "焦小菁 寄语", "by": "焦小菁", "scan": "p122", "paras": ["有你们就有更美好的回忆，有你们就有永不逝去的青春。"]},
        {"kind": "寄语", "title": "张亚亚 寄语", "by": "张亚亚", "scan": "p122", "paras": ["梦中人，梦中情，许久不见，老同学，你们还好吗？"]},
        {"kind": "寄语", "title": "闫旭东 寄语", "by": "闫旭东", "scan": "p122", "paras": ["找芳芳，想静静，国庆咋木慢……"]},
        {"kind": "寄语", "title": "庞宏波 寄语", "by": "庞宏波", "scan": "p122", "paras": ["今天的你我能否重复昨天的故事，老地方见！"]},
        {"kind": "寄语", "title": "李玉华 寄语", "by": "李玉华", "scan": "p123", "paras": ["年与时驰，意与日去。惟有不变同窗之谊，廿载相聚，共勉互励。"]},
        {"kind": "寄语", "title": "李江宏 寄语", "by": "李江宏", "scan": "p124", "paras": e["paras"][22:25] if False else [
            "有一种相聚叫分享，分享自己二十年间耕耘的艰辛与快乐，几多感慨让眼泪纵横莹动。",
            "有一种回忆叫纯真，从风华正茂到不惑之年，树荫听雨，曲径赏绿，怎奈激情阅旧颜。",
            "有一种分别叫自信，万语千言临别互珍重，新起点，愿我们走的更稳健，更豪迈！",
            "岁月悠悠，往事如昔，历久弥新，永不褪色。"]},
        {"kind": "寄语", "title": "陈海榕 寄语", "by": "陈海榕", "scan": "p125", "paras": [
            "岁月如歌，校园生活是最纯真的回忆。", "二十年飞逝而过，你们若安好，便是晴天！", "2015 国庆，欢迎同学们回家！"]},
        {"kind": "寄语", "title": "刘国宁 寄语", "by": "刘国宁", "scan": "p125", "paras": ["伟大母校，伟大老师，缠缠深情，永远同学。数风流人物，尽在聚青春！"]},
        {"kind": "寄语", "title": "马好 寄语", "by": "马好", "scan": "p126", "paras": ["同学是一种符号，是藏于心底的那抹纯真，是真挚友情的汇集，是人生旅途的一道风景。追忆似水年华，同学情永存于心。"]},
        {"kind": "寄语", "title": "包相宗 寄语", "by": "包相宗", "scan": "p126", "paras": ["廿载岁月如梭，怀揣梦想，拼搏努力，奉献社会，友情牢记心间。企盼国庆相聚，共话奋斗历程。"]},
        {"kind": "图集说明", "title": "本节故事说明", "scan": "p122", "paras": ["本节故事，纯属虚构，如有雷同，纯属巧合。"]},
    ]
    e["paras"] = p[:22]


def fix_a18(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:29])
    e["slug"] = "huaxu"
    e["chapname"] = "花絮篇"
    intro = "".join(x.strip() for x in p[31:204])
    if intro.startswith("布的水"):
        intro = "瀑" + intro
    e["extras"] = [{"kind": "章节导语", "title": "你还在我身旁（第八章导语）", "by": "贺涛", "scan": "p130",
                    "paras": [intro]}]
    e["paras"] = p[:29]


def fix_a24(e):
    p = e["paras"]
    e["slug"] = "tiyu"
    e["chapname"] = "体育篇"
    e["subtitle"] = "原书 p144 体育图集题字：同学三载青春作伴　老友团聚温暖深情（雷茜）"
    e["author"] = ""
    t = p[0].replace("——雷茜", "", 1)
    if t.startswith("玖"):
        t = t[1:]
    k = t.find("聚会的午餐是饸饹面")
    intro = t[:k].strip()
    food = t[k:]
    if intro.endswith("笑了"):
        intro = intro[:-2] + "笑了。"
    e["blocks"] = [{"t": "p", "text": "同学三载青春作伴，老友团聚温暖深情。 —— 雷茜"}]
    e["paras"] = ["同学三载青春作伴，老友团聚温暖深情。 —— 雷茜"]
    e["extras"] = [
        {"kind": "章节导语", "title": "难忘饸饹面飘香（美食篇导语）", "note": "原书未署名", "scan": "p146", "paras": [intro]},
        {"kind": "美食图文", "title": "饸饹面", "scan": "p147", "paras": [food] + p[1:4]},
        {"kind": "美食图文", "title": "洋芋包子的故事", "scan": "p147", "paras": p[4:6]},
    ]


def fix_a26(e):
    e["slug"] = "xibie"
    e["chapname"] = "惜别篇"


def fix_a31(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:11])
    t14 = p[13]
    k = t14.find("筹备了半年多")
    poem = "".join(p[11:13]) + t14[:k].replace("——刘璟", "")
    rest = t14[k:]
    t18 = p[17]
    k2 = t18.find("子午岭秋色")
    poem2 = t18[:k2].replace("——韩文生老师", "")
    e["extras"] = [
        {"kind": "诗文", "title": "岁月如河（刘璟）", "by": "刘璟", "scan": "p165", "paras": [poem]},
        {"kind": "编辑图文", "title": "聚会之后的记述", "scan": "p166", "paras": [rest] + p[14:17]},
        {"kind": "诗文", "title": "雪松与泰山石", "note": "原书未署名，待编辑确认", "scan": "p167", "paras": [poem2]},
        {"kind": "图注", "title": "子午岭秋色", "scan": "p169", "paras": ["照片题名：子午岭秋色"]},
    ]
    e["paras"] = p[:11]


def fix_a39(e):
    e["subtitle"] = "2015 年 10 月 2 日"
    e["paras"] = [x.replace("创新建烈3。", "创新建烈。").replace("创新建烈 3。", "创新建烈。") for x in e["paras"]]


def fix_a43(e):
    e["author"] = "张弘"


FIXERS.update({"a01": fix_a01, "a03": fix_a03, "a06": fix_a06, "a08": fix_a08, "a09": fix_a09,
               "a12": fix_a12, "a16": fix_a16, "a17": fix_a17, "a18": fix_a18, "a24": fix_a24,
               "a26": fix_a26, "a31": fix_a31, "a39": fix_a39, "a43": fix_a43})

