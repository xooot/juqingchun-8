#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 /poems/ 栏目：杨治国老师《节气诗词全集》34 首（每首独立页 + 索引页）"""
import os, re, html, json
import pymupdf

WEB = "/home/agentuser/jqc8/web"
OUT = f"{WEB}/poems"
DOMAIN = "https://1995.tungsrock.cloud"
SRC = "/home/agentuser/.hermes/cache/documents/native-inputs/863a69feab6edb9064adfd1a9d7b89fa7a1fa08b4a3c6dc904ad2579cc3c580f/doc_c6dd84292636_杨治国节气诗词全集.pdf"
# 若上述缓存路径不存在，尝试本地存档
if not os.path.exists(SRC):
    SRC = "/home/agentuser/jqc8/源文件/杨治国节气诗词全集.pdf"
DATE = re.compile(r"(?:即兴填于|即兴草于|戏草于|纵情讴歌于|草于|填于)[^。]*。|20\d{2}年\d{1,2}月\d{1,2}日。")

# (slug, 词牌/曲牌, 标题, datePublished, 日期显示, 分组)
META = [
    ("dongzhi", "〔正宫〕脱布衫带过小梁州", "冬至", "2026-12-22", "2026年12月22日", "jieqi"),
    ("daxue", "七律", "大雪", "2026-12-07", "2026年12月7日", "jieqi"),
    ("xiaoxue", "〔仙吕宫〕锦橙梅", "小雪", "2026-11", "小雪时节", "jieqi"),
    ("lidong", "水龙吟", "立冬", "2026-11", "立冬之日", "jieqi"),
    ("shuangjiang", "〔黄钟宫〕刮地风", "霜降", "2026-10", "霜降之日", "jieqi"),
    ("chongyang", "", "欢度重阳", "2026-10", "重阳节", "festival"),
    ("hanlu", "唐多令", "寒露", "2026-10", "寒露之日", "jieqi"),
    ("heguoshou", "", "贺国寿", "2026-10-01", "2026年10月1日", "festival"),
    ("zhongqiu", "临江仙", "中秋", "2026-09", "中秋节", "festival"),
    ("qiufen", "〔正宫〕小梁州", "秋分", "2026-09", "秋分之日", "jieqi"),
    ("bailu", "五言排律", "白露", "2026-09", "白露之日", "jieqi"),
    ("chushu", "〔仙吕宫〕一半儿", "处暑", "2026-08", "处暑之日", "jieqi"),
    ("qixi", "排律", "咏七夕", "2026-08", "七夕佳节", "festival"),
    ("liqiu", "桂枝香", "立秋", "2026-08", "立秋之日", "jieqi"),
    ("dashu", "七律", "大暑", "2026-07", "大暑之日", "jieqi"),
    ("xiaoshu", "曲玉管", "小暑", "2026-07", "小暑之日", "jieqi"),
    ("xiazhi", "醉太平", "夏至", "2026-06", "夏至之日", "jieqi"),
    ("duanwu", "", "欣为端午而歌", "2026-06", "端午佳节", "festival"),
    ("mangzhong", "〔越调〕寨儿令", "芒种", "2026-06-05", "2026年6月5日", "jieqi"),
    ("xiaoman", "", "小满杂吟", "2026-05-21", "2026年5月21日", "jieqi"),
    ("lixia", "〔南吕〕玉交枝", "立夏", "2026-05-05", "2026年5月5日", "jieqi"),
    ("guyu", "〔双调〕楚天遥", "谷雨", "2026-04-20", "2026年4月20日", "jieqi"),
    ("qingming", "七律", "清明祭母", "2026-04-05", "2026年4月5日", "jieqi"),
    ("chunfen", "〔越调〕庆元贞", "春分", "2026-03-20", "2026年3月20日", "jieqi"),
    ("jingzhe", "风入松", "惊蛰", "2026-03-05", "2026年3月5日", "jieqi"),
    ("yuanxiao", "七律", "元宵", "2026-03", "元宵佳节", "festival"),
    ("yushui", "五绝", "雨水", "2026-02-18", "2026年2月18日", "jieqi"),
    ("guonian", "行香子", "过大年", "2026-02", "农历2025年除夕", "festival"),
    ("xiaonian", "〔中吕〕醉高歌", "小年吟", "2026-02", "农历2025年腊月二十三", "festival"),
    ("lichun", "七律", "立春", "2026-02-04", "2026年2月4日", "jieqi"),
    ("laba", "〔双调〕凌波仙", "腊八", "2026-01", "农历2025年腊月初八", "festival"),
    ("dahan", "五律", "大寒", "2026-01-20", "2026年1月20日", "jieqi"),
    ("xiaohan", "〔正宫〕醉太平", "小寒", "2026-01-05", "2026年1月5日", "jieqi"),
    ("yuandan", "水调歌头", "元旦", "2026-01-01", "2026年1月1日", "festival"),
]

# 二十四节气顺序（立春 → 大寒）
JIEQI_ORDER = ["lichun", "yushui", "jingzhe", "chunfen", "qingming", "guyu", "lixia", "xiaoman", "mangzhong",
               "xiazhi", "xiaoshu", "dashu", "liqiu", "chushu", "bailu", "qiufen", "hanlu", "shuangjiang",
               "lidong", "xiaoxue", "daxue", "dongzhi", "xiaohan", "dahan"]
FEST_ORDER = ["yuandan", "laba", "xiaonian", "guonian", "yuanxiao", "duanwu", "qixi", "zhongqiu", "chongyang", "heguoshou"]

AUTHOR = "杨治国"
COLLECTION = "四时行笔——杨治国老师节气诗存"
COLLECTION_DESC = f"《{COLLECTION}》——甘肃庆阳第一中学退休教师杨治国 2026 年所作二十四节气与节令诗词 34 首"


def parse():
    d = pymupdf.open(SRC)
    t = "\n".join(p.get_text() for p in d)
    t = re.sub(r"\n", "", t)
    t = re.sub(r"第 \d 页 / 共 3 页", "", t)
    stops = [(m.start(), m.end(), m.group(0)) for m in DATE.finditer(t)]
    out = []
    for m in re.finditer(AUTHOR, t):
        pos = m.start()
        prev_end = 0
        for s, e, txt in stops:
            if e <= pos:
                prev_end = e
            else:
                break
        nxt = next((x for x in stops if x[0] >= pos), None)
        body = t[pos + len(AUTHOR):nxt[0]].strip()
        out.append({"body": body, "date_raw": nxt[2]})
    return out


def format_body(body):
    note = ""
    if "注释：" in body:
        body, note = body.split("注释：", 1)
        note = note.strip().rstrip("。") + "。"
    for mk in ("[带]", "[幺]", "（么）"):
        body = body.replace(mk, "\n" + mk + "\n")
    parts = [x for x in re.split(r"\s+", body.strip()) if x]
    # 长句按句读再断行（原 PDF 折行处已丢失，曲词按句读排列更宜读）
    lines = []
    for tok in parts:
        if len(tok) <= 26:
            lines.append(tok)
        else:
            lines.extend([x for x in re.split(r"(?<=[。；！？])", tok) if x])
    return lines, note


def page_html(p, prev, nxt):
    tune, title = p["tune"], p["title"]
    full = (tune + "·" if tune else "") + title
    lines, note = format_body(p["body"])
    body_html = "\n".join(
        (f'<p class="seg">{html.escape(l)}</p>' if re.fullmatch(r"其一|其二|其三|一|二|三|\[带\]|\[幺\]|（么）|\(么\)", l) else f'<p class="ln">{html.escape(l)}</p>')
        for l in lines)
    if note:
        body_html += f'\n<p class="note">注释：{html.escape(note)}</p>'
    plain = "".join(lines)
    desc = f'{full}——{AUTHOR}作于{p["date_disp"]}。{plain[:60]}……《{COLLECTION}》共 34 首，按二十四节气与节令编次。'
    ld = {
        "@context": "https://schema.org",
        "@type": "CreativeWork",
        "name": full,
        "headline": title,
        "author": {"@type": "Person", "name": AUTHOR},
        "datePublished": p["date"],
        "inLanguage": "zh-CN",
        "genre": tune or "诗词",
        "isPartOf": {"@type": "CreativeWorkSeries", "name": COLLECTION, "url": DOMAIN + "/poems/"},
        "url": f'{DOMAIN}/poems/{p["slug"]}.html',
        "mainEntityOfPage": f'{DOMAIN}/poems/{p["slug"]}.html',
        "description": desc,
        "text": f'{full}。{AUTHOR}。{plain}',
        "keywords": "杨治国,节气诗词,庆阳一中," + title,
    }
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "首页", "item": DOMAIN + "/"},
        {"@type": "ListItem", "position": 2, "name": "节气诗词", "item": DOMAIN + "/poems/"},
        {"@type": "ListItem", "position": 3, "name": full, "item": f'{DOMAIN}/poems/{p["slug"]}.html'},
    ]}
    ld_json = ('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n'
               + '<script type="application/ld+json">' + json.dumps(bc, ensure_ascii=False) + '</script>')
    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="google-site-verification" content="Bz0QJ3Ek3rcH3PV9-JF6xEuYD2Dnc8zLCsv6QGwCTDk" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="alternate" type="application/rss+xml" title="聚青春 8.0" href="/feed.xml">
<title>{html.escape(full)}｜四时行笔——杨治国老师节气诗存｜聚青春 8.0</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{DOMAIN}/poems/{p['slug']}.html">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(full)}｜四时行笔——杨治国老师节气诗存">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{DOMAIN}/poems/{p['slug']}.html">
<meta property="og:image" content="{DOMAIN}/img/poems-banner.jpg?v=3">
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin:0; background:#1a1a1a; color:#ddd; font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif; line-height:1.95; }}
  .wrap {{ max-width:640px; margin:0 auto; padding:24px 18px 48px; }}
  .eyebrow {{ font-size:12px; letter-spacing:.18em; color:#8a8a8a; }}
  .eyebrow a {{ color:#8a8a8a; text-decoration:none; }}
  h1 {{ font-size:24px; color:#fff; margin:10px 0 4px; font-weight:600; letter-spacing:.04em; }}
  .tune {{ font-size:13px; color:#9a8b6a; margin:0 0 8px; letter-spacing:.06em; }}
  .by {{ font-size:13.5px; color:#999; margin:0 0 26px; }}
  .poem {{ font-family:"Songti SC","Noto Serif CJK SC","STSong",serif; font-size:17px; line-height:2.15; color:#e6e1d5; margin:0 0 10px; letter-spacing:.03em; }}
  .poem p {{ margin:0 0 2px; }}
  .poem .seg {{ margin-top:16px; color:#b79a5e; font-size:15px; font-family:-apple-system,"PingFang SC",sans-serif; }}
  .note {{ font-size:12.5px; color:#888; margin:14px 0 0; }}
  nav.art {{ display:flex; justify-content:space-between; gap:8px; margin:30px 0 0; font-size:13px; }}
  nav.art a {{ color:#ddd; text-decoration:none; background:#2a2a2a; padding:8px 12px; border-radius:6px; }}
  nav.art a.disabled {{ visibility:hidden; }}
  .foot {{ margin-top:22px; font-size:12px; color:#777; line-height:2; }}
  .foot a {{ color:#999; }}
</style>
{ld_json}
</head>
<body>
<div class="wrap">
  <div class="eyebrow"><a href="/">聚青春 8.0</a> · <a href="/poems/">杨治国节气诗词</a></div>
  <h1>{html.escape(title)}</h1>
  {f'<div class="tune">{html.escape(tune)}</div>' if tune else ''}
  <div class="by">{AUTHOR} · {html.escape(p["date_disp"])} · 四时行笔</div>
  <div class="poem">
{body_html}
  </div>
  <nav class="art">
    {f'<a href="/poems/{prev["slug"]}.html">← {html.escape(prev["title"])}</a>' if prev else '<a class="disabled" href="#">←</a>'}
    <a href="/poems/">全部 {len(META)} 首</a>
    {f'<a href="/poems/{nxt["slug"]}.html">{html.escape(nxt["title"])} →</a>' if nxt else '<a class="disabled" href="#">→</a>'}
  </nav>
  <div class="foot">
    <a href="/poems/">诗词全集</a> · <a href="/">返回阅读器</a> · <a href="/about.html">关于《聚青春》</a> · <a href="/toc.html">全部目录</a>
  </div>
</div>
</body>
</html>
"""
    os.makedirs(OUT, exist_ok=True)
    open(f'{OUT}/{p["slug"]}.html', "w", encoding="utf-8").write(page)


def index_html(poems):
    by_slug = {p["slug"]: p for p in poems}
    def card(slug):
        p = by_slug[slug]
        tune = f'<span class="tune">{html.escape(p["tune"])}</span>' if p["tune"] else ""
        return (f'<li><a href="/poems/{slug}.html"><b>{html.escape(p["title"])}</b>{tune}'
                f'<span class="d">{html.escape(p["date_disp"])}</span></a></li>')
    jieqi = "\n".join(card(s) for s in JIEQI_ORDER)
    fest = "\n".join(card(s) for s in FEST_ORDER)
    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": COLLECTION,
        "description": COLLECTION_DESC,
        "url": DOMAIN + "/poems/",
        "image": [DOMAIN + "/img/poems-banner.jpg", DOMAIN + "/img/poems-cover.jpg"],
        "inLanguage": "zh-CN",
        "author": {"@type": "Person", "name": AUTHOR},
        "isPartOf": {"@type": "WebSite", "name": "聚青春 8.0", "url": DOMAIN + "/"},
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(poems), "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": p["title"], "url": f'{DOMAIN}/poems/{p["slug"]}.html'}
            for i, p in enumerate(poems)]},
    }
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "首页", "item": DOMAIN + "/"},
        {"@type": "ListItem", "position": 2, "name": "节气诗词", "item": DOMAIN + "/poems/"},
    ]}
    ld_json = ('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n'
               + '<script type="application/ld+json">' + json.dumps(bc, ensure_ascii=False) + '</script>')
    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="google-site-verification" content="Bz0QJ3Ek3rcH3PV9-JF6xEuYD2Dnc8zLCsv6QGwCTDk" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="alternate" type="application/rss+xml" title="聚青春 8.0" href="/feed.xml">
<title>四时行笔——杨治国老师节气诗存（34首）｜甘肃庆阳一中｜聚青春 8.0</title>
<meta name="description" content="{COLLECTION_DESC}。按二十四节气与节令编次，每首可单独打开阅读。">
<link rel="canonical" href="{DOMAIN}/poems/">
<meta property="og:type" content="website">
<meta property="og:title" content="{COLLECTION}｜杨治国">
<meta property="og:description" content="{COLLECTION_DESC}">
<meta property="og:url" content="{DOMAIN}/poems/">
<meta property="og:image" content="{DOMAIN}/img/poems-banner.jpg?v=3">
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin:0; background:#1a1a1a; color:#ddd; font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif; line-height:1.8; }}
  .wrap {{ max-width:680px; margin:0 auto; padding:24px 18px 48px; }}
  .eyebrow {{ font-size:12px; letter-spacing:.18em; color:#8a8a8a; }}
  .eyebrow a {{ color:#8a8a8a; text-decoration:none; }}
  h1 {{ font-size:23px; color:#fff; margin:10px 0 6px; font-weight:600; }}
  .sub {{ font-size:13px; color:#999; margin:0 0 6px; }}
  .banner {{ width:100%; height:auto; border-radius:10px; display:block; margin:14px 0 4px; }}
  .cover {{ width:100%; max-width:420px; height:auto; border-radius:10px; display:block; margin:20px 0 8px; }}
  .sr-only {{ position:absolute; width:1px; height:1px; overflow:hidden; clip:rect(0 0 0 0); white-space:nowrap; }}
  .intro {{ font-size:13.5px; color:#b5b5b5; margin:14px 0 22px; line-height:1.95; }}
  .intro a {{ color:#8ab4ff; }}
  h2 {{ font-size:15px; color:#b79a5e; margin:26px 0 10px; font-weight:500; letter-spacing:.08em; }}
  ul {{ list-style:none; padding:0; margin:0; }}
  li {{ margin:0 0 8px; }}
  li a {{ display:block; padding:10px 14px; background:#242424; border-radius:8px; color:#ddd; text-decoration:none; }}
  li b {{ font-size:15.5px; font-weight:500; margin-right:8px; }}
  li .tune {{ font-size:12px; color:#9a8b6a; margin-right:8px; }}
  li .d {{ font-size:12px; color:#888; float:right; }}
  .foot {{ margin-top:30px; font-size:12px; color:#777; line-height:2; }}
  .foot a {{ color:#999; }}
</style>
{ld_json}
</head>
<body>
<div class="wrap">
  <div class="eyebrow"><a href="/">聚青春 8.0</a> · 节气诗词</div>
  <h1>四时行笔</h1>
  <div class="sub">杨治国老师节气诗存 · 甘肃庆阳第一中学退休教师 · 共 {len(poems)} 首（2026 年）</div>
  <img class="cover" src="/img/poems-cover.jpg" alt="《四时行笔——杨治国老师节气诗存》封面：春柳桃花、窑洞梯田、耕牛金稻、红叶雪梅的四季长卷" width="1024" height="1536">
  <div class="intro">杨治国老师是《聚青春》纪念册<a href="/articles/a34.html">序言</a>的作者。本集收录他 2026 年按二十四节气与节令所作的诗词，计二十四节气 24 首、节令杂咏 10 首：或写农时物候、田园丰景，或记祭母深情、家国祝愿，格律谨严而语意清亮。谨以此集，向师长致敬。</div>

  <h2>二十四节气</h2>
  <ul>
{jieqi}
  </ul>

  <h2>节令杂咏</h2>
  <ul>
{fest}
  </ul>

  <div class="foot">
    <a href="/">返回阅读器</a> · <a href="/about.html">关于《聚青春》</a> · <a href="/toc.html">全部目录</a> · <a href="/articles/">文集</a>
  </div>
</div>
</body>
</html>
"""
    open(f"{OUT}/index.html", "w", encoding="utf-8").write(page)


def main():
    raw = parse()
    assert len(raw) == len(META), f"parsed {len(raw)} poems, expected {len(META)}"
    poems = []
    for meta, r in zip(META, raw):
        slug, tune, title, date, disp, group = meta
        body = r["body"]
        poems.append(dict(slug=slug, tune=tune, title=title, date=date, date_disp=disp, group=group,
                          body=body, chars=len(re.sub(r"\s", "", body))))
    # 按正文顺序（新 → 旧）串起上下首
    for i, p in enumerate(poems):
        prev = poems[i - 1] if i > 0 else None
        nxt = poems[i + 1] if i + 1 < len(poems) else None
        page_html(p, prev, nxt)
    index_html(poems)
    print(f"poems: {len(poems)} pages + index")


if __name__ == "__main__":
    main()
