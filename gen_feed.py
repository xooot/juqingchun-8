#!/usr/bin/env python3
"""生成 /feed.xml（RSS 2.0）：文集 34 篇 + 最近更新页"""
import re, html, datetime
import articles_map

WEB = "/home/agentuser/jqc8/web"
DOMAIN = "https://1995.tungsrock.cloud"
BUILD = "2026-12-26T00:00:00+08:00"


def main():
    items = []
    for a in articles_map.items():
        p = f'{WEB}/articles/{a["id"]}.html'
        h = open(p, encoding="utf-8").read()
        m = re.search(r"<h1>(.*?)</h1>", h, re.S)
        title = html.unescape(m.group(1).strip()) if m else a["title"]
        d = re.search(r'<meta name="description" content="(.*?)">', h, re.S)
        desc = html.unescape(d.group(1)) if d else a["title"]
        url = f'{DOMAIN}/articles/{a["id"]}.html'
        items.append(
            f"    <item>\n"
            f"      <title>{html.escape(title)}</title>\n"
            f"      <link>{url}</link>\n"
            f"      <guid isPermaLink=\"true\">{url}</guid>\n"
            f"      <description>{html.escape(desc)}</description>\n"
            f"      <pubDate>{datetime.datetime(2026,12,26,8,0,tzinfo=datetime.timezone(datetime.timedelta(hours=8))).strftime('%a, %d %b %Y %H:%M:%S %z')}</pubDate>\n"
            f"    </item>"
        )
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>聚青春 8.0 · 《聚青春》在线纪念册</title>
    <link>{DOMAIN}/</link>
    <atom:link href="{DOMAIN}/feed.xml" rel="self" type="application/rss+xml"/>
    <description>甘肃庆阳一中初中1992届、高中1995届毕业二十周年纪念册《聚青春》——188页原书扫描与34篇文集全文。</description>
    <language>zh-CN</language>
    <lastBuildDate>{datetime.datetime(2026,12,26,8,0,tzinfo=datetime.timezone(datetime.timedelta(hours=8))).strftime('%a, %d %b %Y %H:%M:%S %z')}</lastBuildDate>
{chr(10).join(items)}
  </channel>
</rss>
"""
    open(f"{WEB}/feed.xml", "w", encoding="utf-8").write(xml)
    print("feed items:", len(items))


if __name__ == "__main__":
    main()
