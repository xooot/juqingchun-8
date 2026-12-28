#!/usr/bin/env python3
"""文章清单辅助模块：从 gen_articles.TITLES 推导每篇的扫描页区间，供篇章页/扫描页做回链"""
import gen_articles as GA


# 审核后另立的独立作品（a35 起），只做篇章页/回链展示，不覆盖原页归属
EXTRA = [
    ("a35", 22, "家乡的雪", "huiyi", "回忆篇"),
    ("a36", 27, "永恒的记忆——高中毕业20周年聚会倡议书", "huiyi", "回忆篇"),
    ("a37", 63, "2015年9月30日 于北京西客站回家路上", "chongfeng", "重逢篇"),
    ("a38", 94, "我们骄傲的四班", "banhui", "班会篇"),
    ("a39", 110, "庆圆", "huanju", "欢聚篇"),
    ("a40", 119, "那年", "huaxu", "花絮篇"),
    ("a41", 134, "2015贺岁杯", "tiyu", "体育篇"),
    ("a42", 161, "聚会杂记", "meishi", "惜别篇"),
    ("a43", 163, "同学二十年聚", "meishi", "惜别篇"),
]


def items():
    out = []
    for aid, start, title, slug, chapname in EXTRA:
        out.append(dict(id=aid, start=start, end=start, title=title, slug=slug, chapname=chapname))
    T = GA.TITLES
    for i, (aid, start, title, slug, chapname) in enumerate(T):
        nxt = T[i + 1][1] if i + 1 < len(T) else 189
        a, b = GA.chap_range(start)
        end = max(start, min(nxt - 1, b))
        if title == "忆往思来辞":
            end = min(end, 170)
        if title == "后记":
            end = 192
        if title == "序言":
            end = 4
        out.append(dict(id=aid, start=start, end=end, title=title, slug=slug, chapname=chapname))
    return out
