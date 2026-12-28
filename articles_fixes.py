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
    e["extras"] = [
        {"kind": "独立文章", "title": "家乡的雪", "by": "尚云", "scan": "p022", "paras": p[35:39]},
    ]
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
        {"kind": "独立文章", "title": "永恒的记忆——高中毕业20周年聚会倡议书", "scan": "p027",
         "paras": [x.replace("——高中毕业20 周年聚会倡议书", "").replace("——高中毕业20周年聚会倡议书", "") for x in p[18:26]]},
    ]
    e["paras"] = p[:11]


def fix_a15(e):
    p = e["paras"]
    e["blocks"] = _p(*p[:38])
    e["extras"] = [
        {"kind": "独立诗作", "title": "庆圆", "by": "韩文生 老师", "scan": "p110", "join": True, "paras": p[38:56]},
        {"kind": "留言", "title": "李世虎留言", "by": "李世虎", "scan": "p111", "paras": p[56:69]},
        {"kind": "诗酒赠言", "title": "付奕龙敬酒诗文", "by": "付奕龙", "scan": "p112", "paras": p[69:79]},
        {"kind": "章节导语", "title": "第七章《肆意青春任飞扬》导语", "scan": "p114", "join": True, "paras": p[79:170]},
        {"kind": "竖排诗", "title": "稚嫩的鹰（原书竖排）", "by": "尚云", "scan": "p115", "join": True, "paras": p[170:278]},
    ]
    e["paras"] = p[:38]


FIXERS = {"a01": fix_a01, "a05": fix_a05, "a06": fix_a06, "a15": fix_a15}


def apply_fixes(entries):
    for e in entries:
        fn = FIXERS.get(e["id"])
        if fn:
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
        {"kind": "独立诗作", "title": "那年", "by": "张莉", "scan": "p119", "paras": [poem]},
    ]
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
        {"kind": "独立诗作", "title": "同学二十年聚", "scan": "p163", "paras": [poem_tail] + p[10:22]},
    ]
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
