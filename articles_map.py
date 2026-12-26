#!/usr/bin/env python3
"""文章清单辅助模块：从 gen_articles.TITLES 推导每篇的扫描页区间，供篇章页/扫描页做回链"""
import gen_articles as GA


def items():
    out = []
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
