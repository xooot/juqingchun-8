#!/usr/bin/env python3
"""生成 188 个独立静态页 /p/<n>.html + toc.html + sitemap.xml（供 Google 分页收录）"""
import os, re, datetime, html as _html

PDF_PATH = "/home/agentuser/聚青春8.0.pdf"
WEB = "/home/agentuser/jqc8/web"
DOMAIN = "https://1995.tungsrock.cloud"
SKIPPED = {185, 186, 187, 188, 189, 190}
PAGES = [n for n in range(1, 195) if n not in SKIPPED]
IDX = {p: i + 1 for i, p in enumerate(PAGES)}

TMPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="google-site-verification" content="Bz0QJ3Ek3rcH3PV9-JF6xEuYD2Dnc8zLCsv6QGwCTDk" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="alternate" type="application/rss+xml" title="聚青春 8.0" href="/feed.xml">

<title>聚青春 8.0 第{p}页｜甘肃庆阳一中初92届、高95届毕业二十周年纪念册</title>
<meta name="description" content="《聚青春》纪念册扫描页{p}（全书公开188页）。《聚青春》记录甘肃庆阳一中初中1992届、高中1995届同学于2015年毕业二十周年重聚的珍贵时光，支持手机版在线阅读。">
<link rel="canonical" href="{domain}/p/{p}.html">
<meta property="og:type" content="article">
<meta property="og:title" content="聚青春 8.0 第{p}页｜甘肃庆阳一中毕业二十周年纪念册">
<meta property="og:description" content="《聚青春》纪念册扫描页{p}，手机版在线阅读。">
<meta property="og:url" content="{domain}/p/{p}.html">
<meta property="og:image" content="{domain}/img/p{p:03d}.webp">
<style>
  body{{margin:0;background:#1a1a1a;color:#eee;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif}}
  .wrap{{max-width:860px;margin:0 auto;padding:12px}}
  h1{{font-size:16px;font-weight:600;margin:8px 4px}}
  img{{width:100%;height:auto;display:block;border-radius:6px;background:#000}}
  .nav{{display:flex;justify-content:space-between;gap:8px;margin:12px 0}}
  .nav a{{flex:1;text-align:center;padding:10px;background:#2a2a2a;color:#eee;text-decoration:none;border-radius:6px;font-size:14px}}
  .nav a.disabled{{visibility:hidden}}
  .meta{{font-size:12px;color:#888;text-align:center;margin:14px 0 24px}}
  .meta a{{color:#aaa}}
  details.txt{{margin:0 0 18px;background:#202020;border-radius:8px;padding:10px 14px;font-size:13px;line-height:1.9;color:#c9c9c9}}
  .artlink{{margin:0 0 16px;padding:10px 12px;background:#232f3e;border-radius:8px;font-size:14px}}
  .artlink a{{color:#8ab4ff;text-decoration:none}}
  details.txt summary{{cursor:pointer;color:#8ab4ff;font-size:13px}}
  details.txt .body{{margin-top:10px}}
  details.txt .body p{{margin:0 0 10px;text-indent:2em;font-size:14px;line-height:1.95;color:#d0d0d0}}
</style>
{ld_json}
</head>
<body>
<div class="wrap">
  <h1>聚青春 8.0 · 第 {p} 页</h1>
  <div class="nav">
    {prev}
    <a href="{domain}/">阅读器首页</a>
    {next}
  </div>
  <img src="{domain}/img/p{p:03d}.webp" alt="聚青春 8.0 第{p}页" width="1191" height="1588" loading="eager">
  <div class="meta">第 {idx} / 188 页 · <a href="{domain}/toc.html">全部目录</a> · <a href="{domain}/#{idx}">在阅读器中打开</a></div>
  {artlink}
  {textblock}
  <div class="nav">
    {prev}
    <a href="{domain}/">阅读器首页</a>
    {next}
  </div>
</div>
</body>
</html>
"""


def load_pdf_texts():
    """从原 PDF 文字层提取每页正文，按排版分行/分段；竖排文字转为横排"""
    try:
        import pymupdf
    except Exception:
        return {}
    d = pymupdf.open(PDF_PATH)
    out = {}
    for i, page in enumerate(d, start=1):
        out[i] = _page_paras(page)
    return out


def _clean_line(t):
    t = t.strip()
    if not t:
        return ""
    if re.fullmatch(r"\d{1,3}", t):
        return ""
    if re.fullmatch(r"(回忆|筹备|重逢|返乡|班会|欢聚|花絮|体育|美食|惜别)篇", t):
        return ""
    return t


def _page_paras(page):
    """按版面还原段落：识别多栏、首行缩进；竖排文字拼成横排"""
    hl, vcols = [], {}
    for b in page.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        H = page.rect.height
        for l in b["lines"]:
            txt = _clean_line("".join(sp["text"] for sp in l["spans"]))
            if not txt:
                continue
            ly = l["bbox"][1]
            if (ly < 45 or ly > H - 42) and len(txt) < 32:   # 页眉/页脚
                continue
            sz = max(sp["size"] for sp in l["spans"])
            if abs(l["dir"][1]) < 0.3:
                hl.append((l["bbox"][0], l["bbox"][1], txt, sz))
            else:
                vcols.setdefault(round(l["bbox"][0] / 5), []).append((l["bbox"][1], txt))
    body = [h for h in hl if h[3] <= 11.5]          # 正文行（去掉大标题/署名）
    paras = []
    if body:
        xs = sorted({round(x) for x, _, _, _ in body})
        cols, cur = [], [xs[0]]
        for v in xs[1:]:
            if v - cur[-1] <= 25:
                cur.append(v)
            else:
                cols.append(cur); cur = [v]
        cols.append(cur)
        avg = sum(len(t) for _, _, t, _ in body) / len(body)
        if len(cols) == 1 and len(body) >= 5 and avg <= 18:   # 单栏诗歌：按行保留
            paras = [t for _, _, t, _ in sorted(body, key=lambda x: (x[1], x[0]))]
        else:
            def col_of(x):
                for i, c in enumerate(cols):
                    if c[0] - 30 <= round(x) <= c[-1] + 30:
                        return i
                return len(cols) - 1

            for ci in range(len(cols)):
                lines = sorted([h for h in body if col_of(h[0]) == ci], key=lambda h: h[1])
                if not lines:
                    continue
                minx = min(h[0] for h in lines)
                buf = []
                for x, _, t, _ in lines:
                    if buf and x > minx + 8:         # 首行缩进 → 新段落
                        paras.append("".join(buf)); buf = []
                    buf.append(t)
                if buf:
                    paras.append("".join(buf))
            # 标题/署名等非正文行：按纵向位置插到最前（一般出现在篇首）
            heads = [t for _, _, t, sz in sorted(hl, key=lambda h: h[1]) if sz > 11.5]
            paras = heads[:3] + paras
    if vcols:
        vtxt = "".join("".join(t for _, t in sorted(vcols[x])) for x in sorted(vcols, reverse=True)).strip()
        if len(vtxt) >= 2:
            paras.append(vtxt)
    return paras


def text_block(paras, page_no, idx):
    if not paras:
        return ""
    norm = lambda t: re.sub(r"[\s\W_]+", "", t)
    items = []
    for t in paras:
        if norm(t) in {norm("聚青春 8.0"), norm("聚青春")}:
            continue
        items.append("<p>" + _html.escape(t) + "</p>")
    if not items:
        return ""
    return ('<details class="txt"><summary>本页文字（可展开阅读 / 供搜索引擎识别）</summary>'
            '<div class="body">' + "".join(items) + "</div></details>")


def main():
    os.makedirs(f"{WEB}/p", exist_ok=True)
    today = datetime.date.today().isoformat()
    urls = []
    texts = load_pdf_texts()

    try:
        import articles_map
        ARTS = articles_map.items()
    except Exception:
        ARTS = []
    art_by_page = {}
    for a in ARTS:
        for pg in range(a["start"], a["end"] + 1):
            art_by_page[pg] = a
    for k, p in enumerate(PAGES):
        prev_html = (f'<a href="/p/{PAGES[k-1]}.html">‹ 第{PAGES[k-1]}页</a>' if k > 0
                     else '<a class="disabled" href="#">‹ 上一页</a>')
        next_html = (f'<a href="/p/{PAGES[k+1]}.html">第{PAGES[k+1]}页 ›</a>' if k + 1 < len(PAGES)
                     else '<a class="disabled" href="#">下一页 ›</a>')
        import json as _json
        crumbs = [{"@type": "ListItem", "position": 1, "name": "首页", "item": DOMAIN + "/"},
                  {"@type": "ListItem", "position": 2, "name": "全部目录", "item": DOMAIN + "/toc.html"},
                  {"@type": "ListItem", "position": 3, "name": f"第 {p} 页", "item": f"{DOMAIN}/p/{p}.html"}]
        bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs}
        ld_json = '<script type="application/ld+json">' + _json.dumps(bc, ensure_ascii=False) + '</script>'
        a = art_by_page.get(p)
        artlink = (f'<div class="artlink">📖 本页属于《{_html.escape(a["title"])}》，'
                   f'<a href="{DOMAIN}/articles/{a["id"]}.html">阅读本文全文 →</a></div>') if a else ""
        html = TMPL.format(p=p, idx=IDX[p], domain=DOMAIN, prev=prev_html, next=next_html,
                           artlink=artlink, ld_json=ld_json,
                           textblock=text_block(texts.get(p, []), p, IDX[p]))
        with open(f"{WEB}/p/{p}.html", "w", encoding="utf-8") as f:
            f.write(html)
        urls.append((f"{DOMAIN}/p/{p}.html", today, "0.6"))

    # 目录页
    links = "\n".join(
        f'<a href="/p/{p}.html">第 {p} 页</a>' for p in PAGES
    )
    toc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="google-site-verification" content="Bz0QJ3Ek3rcH3PV9-JF6xEuYD2Dnc8zLCsv6QGwCTDk" />
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>目录 · 全部188页｜聚青春 8.0 甘肃庆阳一中毕业二十周年纪念册</title>
<meta name="description" content="《聚青春》纪念册全部188页目录，点击直达任意一页，支持手机版在线阅读。">
<link rel="canonical" href="{DOMAIN}/toc.html">
<style>body{{background:#1a1a1a;color:#eee;font-family:-apple-system,"PingFang SC",sans-serif;padding:16px}}
h1{{font-size:18px}} a{{display:inline-block;margin:4px;padding:8px 12px;background:#2a2a2a;color:#ddd;text-decoration:none;border-radius:6px;font-size:14px}}</style>
</head><body>
<h1>聚青春 8.0 · 甘肃庆阳一中初92届、高95届毕业二十周年纪念册 · 目录（188页）</h1>
<p><a href="{DOMAIN}/">← 返回阅读器</a></p>
<div class="intro">
<p>《聚青春》是甘肃省庆阳一中初中1992届、高中1995届同学为纪念毕业二十周年而共同编纂的一部纪念册。2015年金秋，阔别多年的同学回到故乡庆阳，重返母校，再聚课堂，追寻共同走过的青春岁月。全书分回忆、筹备、重逢、返乡、班会、欢聚、花絮、体育、美食、惜别十个篇章。</p>
</div>
{links}
</body></html>
"""
    with open(f"{WEB}/toc.html", "w", encoding="utf-8") as f:
        f.write(toc)
    urls.append((f"{DOMAIN}/toc.html", today, "0.8"))

    urls.append((f"{DOMAIN}/", today, "1.0"))
    entries = "\n".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{d}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>{pr}</priority>\n  </url>"
        for u, d, pr in urls
    )
    with open(f"{WEB}/sitemap.xml", "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{entries}\n</urlset>\n')
    print(f"pages={len(PAGES)} sitemap urls={len(urls)}")


if __name__ == "__main__":
    main()
