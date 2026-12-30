#!/usr/bin/env python3
"""生成十个篇章介绍页 /chapters/<slug>.html、关于页 /about.html、/llms.txt，并更新 sitemap.xml"""
import datetime, json, os, re, html

DOMAIN = "https://1995.tungsrock.cloud"
WEB = "/home/agentuser/jqc8/web"
SKIPPED = {185, 186, 187, 188, 189, 190}
PUBLIC = [i for i in range(1, 195) if i not in SKIPPED]
TODAY = datetime.date.today().isoformat()
LAUNCH = "2026-10-14"   # 站点上线日，固定值避免每天刷新页面内容

# slug, 名称, 副标题, 起始图号, 结束图号(含), 简介
CHAPTERS = [
    ("huiyi", "回忆篇", "梦想起航的地方", 10, 27,
     "回到庆阳一中的教室、老教学楼与操场，回到一九八九年秋天初见、一九九五年夏天告别的岁月。老师们传道授业，同学们在十四五门功课里打下人生的底子，也在球场与课桌间结下一生的情谊。这里是所有人梦想起航的地方。"),
    ("choubei", "筹备篇", "心在召唤 梦回故乡", 28, 49,
     "从图文征集、第一次筹备会、活动日程公布，到场地协调、酒店预订、服装定制、纪念册编辑，一条从2015年春天延伸到2016年夏天的时间线，记录了这场毕业二十年聚会的全部准备。心在召唤，梦回故乡。"),
    ("chongfeng", "重逢篇", "离你最近的方向", 50, 63,
     "二十年时光荏苒，同学们像蒲公英一样散落在祖国天南地北，甚至异国他乡。2015年金秋，大家从四面八方汇聚而来，从异域他乡御风而来，在「聚青春」的大旗下重新相见——离你最近的方向，是回家的方向。"),
    ("fanxiang", "返乡篇", "风雨兼程回庆阳", 64, 73,
     "回到故乡庆阳，回到董志塬，看东、南、北湖碧波，走旧时的街巷与母校校门。风雨兼程，只为再看一眼这片哺育过我们的土地，再走一次当年上学必走的那段路。"),
    ("banhui", "班会篇", "班会重温师恩长", 74, 101,
     "同学们按照当年的班级重新坐回教室，点名、开会、听老师再讲一堂课。精心设计的海报上，是报名同学的全国分布图，两行字像重低音一样引起共鸣：二十年桑梓情依在，一辈子携手恩师情。"),
    ("huanju", "欢聚篇", "师生欢聚一堂", 102, 115,
     "庆阳一中成立七十五周年之际，高九五届、初九二届二百余名学子回访母校，与当年的老师和同学亲切交谈，向辛勤执教的恩师致谢。春风化雨润无声，桃李不言自成蹊。"),
    ("huaxu", "花絮篇", "肆意青春任飞扬", 116, 131,
     "聚会现场的照片与絮语：合影、笑声、旧歌、玩笑，还有同学们写下的寄语。二十年后，大家终于可以像当年一样，肆意青春，任心飞扬。"),
    ("tiyu", "体育篇", "你还在我身旁", 132, 147,
     "星火少年足球队的故事与球场上的旧照。球队成立于九十年代初，由热爱足球的少年们组成，队名取自「星星之火可以燎原」。从当年的黄土操场到今日的重逢赛场，体育把大家又一次聚在一起。"),
    ("meishi", "美食篇", "难忘饸饹面飘香", 148, 157,
     "庆阳的羊肉饸饹面、学校食堂的味道、家乡的小吃与农家饭菜。一碗热面勾起的，是二十年里最具体的乡愁，也是每次回到庆阳必须再吃一次的理由。"),
    ("xibie", "惜别篇", "同窗情地久天长", 158, 188,
     "聚会终有散场，各自踏上归程。写下的临别赠言与感悟里，「家乡是种信仰」这句话格外动人。愿多年以后再翻开这本书，我们依然能够认出当年的自己，同窗情谊地久天长。"),
]

HEAD = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="google-site-verification" content="Bz0QJ3Ek3rcH3PV9-JF6xEuYD2Dnc8zLCsv6QGwCTDk" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="alternate" type="application/rss+xml" title="聚青春 8.0" href="/feed.xml">

<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{DOMAIN}{path}">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{DOMAIN}{path}">
<meta property="og:image" content="{DOMAIN}/img/p001.webp">
<meta name="twitter:card" content="summary_large_image">
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin:0; background:#1a1a1a; color:#ddd; font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif; line-height:1.9; }}
  .wrap {{ max-width:680px; margin:0 auto; padding:20px 16px 40px; }}
  .eyebrow {{ font-size:12px; letter-spacing:.2em; color:#8a8a8a; text-transform:uppercase; }}
  h1 {{ font-size:22px; color:#fff; margin:6px 0 2px; }}
  .sub {{ color:#a9a9a9; font-size:14px; margin:0 0 18px; }}
  .cover {{ width:100%; height:auto; border-radius:10px; display:block; margin:0 0 18px; background:#000; }}
  p {{ margin:0 0 14px; text-indent:2em; font-size:15px; }}
  h2 {{ font-size:16px; color:#eee; margin:26px 0 10px; }}
  .pages {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(78px,1fr)); gap:8px; }}
  .pages a {{ display:block; text-align:center; padding:8px 0; background:#2a2a2a; color:#ddd; text-decoration:none; border-radius:6px; font-size:13px; }}
  ul.artlist {{ list-style:none; margin:0 0 8px; padding:0; }}
  ul.artlist li {{ padding:9px 0; border-top:1px solid #2c2c2c; font-size:14px; }}
  ul.artlist a {{ color:#8ab4ff; text-decoration:none; }}
  ul.artlist .rng {{ color:#888; font-size:12px; margin-left:8px; }}
  .book {{ display:inline-block; margin:6px 0 4px; padding:10px 16px; background:#333; color:#fff; text-decoration:none; border-radius:8px; font-size:14px; }}
  nav.ch {{ display:flex; justify-content:space-between; gap:8px; margin:26px 0 0; font-size:13px; }}
  nav.ch a {{ color:#ddd; text-decoration:none; background:#2a2a2a; padding:8px 12px; border-radius:6px; }}
  nav.ch a.disabled {{ visibility:hidden; }}
  table.facts {{ width:100%; border-collapse:collapse; font-size:14px; margin:8px 0 4px; }}
  table.facts th {{ text-align:left; color:#9a9a9a; font-weight:500; padding:8px 12px 8px 0; white-space:nowrap; vertical-align:top; font-size:13px; border-top:1px solid #2c2c2c; }}
  table.facts td {{ padding:8px 0; border-top:1px solid #2c2c2c; color:#ddd; }}
  table.facts a {{ color:#8ab4ff; }}
  .foot {{ margin-top:22px; font-size:12px; color:#777; }}
  .foot a {{ color:#999; }}
</style>
</head>
<body>
<div class="wrap">
"""


def chapter_page(i, ch):
    slug, name, sub, start, end, intro = ch
    all_pages = [p for p in PUBLIC if start <= p <= end]
    first_img = PUBLIC.index(all_pages[0]) + 1
    prev_ch = CHAPTERS[i - 1] if i > 0 else None
    next_ch = CHAPTERS[i + 1] if i + 1 < len(CHAPTERS) else None
    prev_html = (f'<a href="/chapters/{prev_ch[0]}.html">← {prev_ch[1]}</a>' if prev_ch
                 else '<a class="disabled" href="#">←</a>')
    next_html = (f'<a href="/chapters/{next_ch[0]}.html">{next_ch[1]} →</a>' if next_ch
                 else '<a class="disabled" href="#">→</a>')

    # 本篇文章（从文集清单反查）
    try:
        import articles_map
        mine = [a for a in articles_map.items() if a["slug"] == slug]
    except Exception:
        mine = []
    if mine:
        arts_html = ('<h2>本篇文章（全文）</h2>\n<ul class="artlist">\n'
                     + "\n".join(f'<li><a href="/articles/{a["id"]}.html">{a["title"]}</a>'
                                   f'<span class="rng">原书第 {a["start"]-4}–{a["end"]-4} 页</span></li>'
                                   for a in mine)
                     + "\n</ul>")
    else:
        arts_html = ""
    # 原书页码 = 图号 - 4
    links = "\n".join(
        f'<a href="/p/{p}.html">第 {p - 4} 页</a>' for p in all_pages
    )
    title = f"{name}——{sub}｜聚青春 8.0 甘肃庆阳一中毕业二十周年纪念册"
    desc = f"《聚青春》{name}——{sub}。{intro[:70]}..."
    body = HEAD.format(title=title, desc=desc, path=f"/chapters/{slug}.html", DOMAIN=DOMAIN)
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "首页", "item": DOMAIN + "/"},
        {"@type": "ListItem", "position": 2, "name": "关于本书", "item": DOMAIN + "/about.html"},
        {"@type": "ListItem", "position": 3, "name": f"{name}——{sub}", "item": f"{DOMAIN}/chapters/{slug}.html"},
    ]}
    body = body.replace("</head>", '<script type="application/ld+json">' + json.dumps(bc, ensure_ascii=False) + "</script>\n</head>")
    body += f"""
  <div class="eyebrow">聚青春 8.0 · 篇章</div>
  <h1>{name}——{sub}</h1>
  <p class="sub">原书第 {start - 4}–{end - 4} 页 · 本篇共 {len(all_pages)} 页</p>
  <img class="cover" src="{DOMAIN}/img/p{start:03d}.webp" alt="聚青春 {name} 篇章页" width="1191" height="1588" loading="eager">
  <p>{intro}</p>
  <a class="book" href="/#{first_img}">▶ 在阅读器中打开本篇</a>
  {arts_html}
  <h2>本篇页面</h2>
  <div class="pages">
{links}
  </div>
  <nav class="ch">
    {prev_html}
    <a href="/about.html">关于本书</a>
    {next_html}
  </nav>
  <div class="foot">《聚青春》——甘肃省庆阳一中初中1992届、高中1995届毕业二十周年纪念册 · <a href="/">返回阅读器</a> · <a href="/toc.html">全部目录</a></div>
</div>
</body>
</html>
"""
    with open(f"{WEB}/chapters/{slug}.html", "w", encoding="utf-8") as f:
        f.write(body)


def about_page():
    n_art = len([f for f in os.listdir(f"{WEB}/articles") if f.startswith("a") and f.endswith(".html")])
    n_poem = len([f for f in os.listdir(f"{WEB}/poems") if f.endswith(".html") and f != "index.html"])
    ch_links = "\n".join(
        f'<li><a href="/chapters/{c[0]}.html"><b>{c[1]}</b>——{c[2]}</a>'
        f'<span class="rng">第 {c[3] - 4}–{c[4] - 4} 页</span></li>'
        for c in CHAPTERS
    )
    title = "关于《聚青春》｜甘肃庆阳一中初92届、高95届毕业二十周年纪念册"
    desc = "《聚青春》是甘肃省庆阳一中初中1992届、高中1995届同学为纪念毕业二十周年共同编纂的纪念册，2016年9月印制，全书十篇章194页（公开188页）。"
    body = HEAD.format(title=title, desc=desc, path="/about.html", DOMAIN=DOMAIN)
    ld = {
        "@context": "https://schema.org",
        "@type": "Book",
        "name": "聚青春",
        "alternateName": "寻觅之旅，匆匆那年",
        "description": desc,
        "inLanguage": "zh-CN",
        "datePublished": "2016-09",
        "numberOfPages": 194,
        "author": {"@type": "Organization", "name": "甘肃省庆阳一中初92届、高95届同学"},
        "publisher": {"@type": "Organization", "name": "《聚青春》编辑部"},
        "url": f"{DOMAIN}/",
        "image": f"{DOMAIN}/img/p001.webp",
    }
    body = body.replace("</head>", f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n</head>')
    body += f"""
  <div class="eyebrow">关于本书</div>
  <h1>聚青春 · 寻觅之旅，匆匆那年</h1>
  <p class="sub">甘肃省庆阳一中初中1992届、高中1995届毕业二十周年纪念册</p>
  <img class="cover" src="{DOMAIN}/img/p001.webp" alt="《聚青春》纪念册封面" width="1191" height="1588" loading="eager">
  <p>《聚青春》是甘肃省庆阳一中初中1992届、高中1995届同学为纪念毕业二十周年而共同编纂的一部纪念册。</p>
  <p>2015年金秋，阔别多年的同学从天南海北回到故乡庆阳，重返母校，再聚课堂，重温师生情谊，追寻那些共同走过的青春岁月。</p>
  <p>全书分为回忆、筹备、重逢、返乡、班会、欢聚、花絮、体育、美食、惜别十个篇章，以文字、老照片和聚会影像，记录了昔日校园的点滴、二十年后的相聚，以及对恩师、母校和故乡的深深眷恋。</p>
  <p>这是一份献给青春的纪念，也是一份留给岁月的礼物。愿多年以后，再次翻开这本书，我们依然能够认出当年的自己，记得那些曾经并肩走过的人。</p>
  <a class="book" href="/">▶ 开始阅读</a> · <a class="book" href="/toc.html">全部目录</a>
  <h2>纪念册基本信息</h2>
  <table class="facts">
    <tr><th>书名</th><td>《聚青春》——寻觅之旅，匆匆那年</td></tr>
    <tr><th>学校</th><td>甘肃省庆阳第一中学（庆阳一中）</td></tr>
    <tr><th>届别</th><td>初中 1992 届 · 高中 1995 届</td></tr>
    <tr><th>二十周年聚会</th><td>2015 年 10 月，同学自各地回到故乡甘肃庆阳，重返母校聚会</td></tr>
    <tr><th>成书</th><td>2016 年编纂（杨治国老师 2016 年 6 月 17 日作序），2016 年 9 月印制</td></tr>
    <tr><th>篇章</th><td>十个篇章（回忆、筹备、重逢、返乡、班会、欢聚、花絮、体育、美食、惜别），原书 194 页，在线公开 188 页</td></tr>
    <tr><th>编纂</th><td>由热心同学自发组织编辑部编纂，初 92 届、高 95 届同学共同撰稿、提供照片</td></tr>
    <tr><th>在线版</th><td><a href="{DOMAIN}/">1995.tungsrock.cloud</a> —— 纪念册在线版，188 页原书扫描 + {n_art} 篇文集全文，支持手机阅读</td></tr>
  </table>
  <h2>十个篇章</h2>
  <ul class="chlist">
{ch_links}
  </ul>
  <h2>延伸阅读</h2>
  <ul class="chlist">
    <li><a href="/articles/">《聚青春》文集（{n_art} 篇全文）</a></li>
    <li><a href="/poems/">四时行笔——杨治国老师节气诗存（{n_poem} 首）</a> —— 《聚青春》序言作者杨治国老师 2026 年所作二十四节气与节令诗词</li>
    <li><a href="/reunion/">毕业三十周年返校留影</a> —— 初 92 届、高 95 届同学毕业三十周年返校活动的照片</li>
  </ul>
  <div class="foot">上线时间：{LAUNCH} · <a href="/llms.txt">llms.txt</a> · <a href="/sitemap.xml">sitemap</a><br>
  读者有问题或发现错漏，请联系维护者：<a href="mailto:wadebai@dotmail.com">wadebai@dotmail.com</a></div>
</div>
</body>
</html>
"""
    with open(f"{WEB}/about.html", "w", encoding="utf-8") as f:
        f.write(body)


def llms_txt():
    lines = [
        "# 聚青春 8.0（甘肃庆阳一中初92届、高95届毕业二十周年纪念册）",
        "",
        "> 《聚青春》是甘肃省庆阳一中初中1992届、高中1995届同学为纪念毕业二十周年共同编纂的纪念册，",
        "> 2015年金秋回故乡庆阳重聚，全书分十个篇章，2016年9月印制，原书194页，网站公开188页",
        "> （附录通讯录等6页含个人联系方式，不公开）。网站提供手机版在线阅读，每页一张扫描图。",
        "",
        f"站点首页：{DOMAIN}/",
        f"关于本书：{DOMAIN}/about.html",
        "联系维护者：wadebai@dotmail.com",
        f"全部目录：{DOMAIN}/toc.html",
        f"章节索引：{DOMAIN}/chapters/huiyi.html 等 10 篇",
        f"单页格式：{DOMAIN}/p/{{page}}.html （page 为扫描页码，1–194，缺 185–190）",
        "",
        "## 十个篇章",
        "",
    ]
    for slug, name, sub, start, end, intro in CHAPTERS:
        lines.append(f"- {name}——{sub}：{DOMAIN}/chapters/{slug}.html （原书第 {start-4}–{end-4} 页）")
        lines.append(f"  简介：{intro}")
    arts = []
    adir = f"{WEB}/articles"
    if os.path.isdir(adir):
        for fn in sorted(os.listdir(adir)):
            if not re.fullmatch(r"a\d+\.html", fn):
                continue
            t = open(f"{adir}/{fn}", encoding="utf-8").read()
            m = re.search(r"<h1>(.*?)</h1>", t)
            arts.append((fn, m.group(1) if m else fn))
    n_art = len(arts)
    # 节气诗词
    pdir = f"{WEB}/poems"
    poems = []
    if os.path.isdir(pdir):
        for fn in sorted(os.listdir(pdir)):
            if not fn.endswith(".html") or fn == "index.html":
                continue
            t = open(f"{pdir}/{fn}", encoding="utf-8").read()
            mt, mc = re.search(r"<h1>(.*?)</h1>", t), re.search(r'<div class="tune">(.*?)</div>', t)
            if mt:
                poems.append((fn, (html.unescape(mc.group(1)) + " · " if mc else "") + html.unescape(mt.group(1))))
    n_poem = len(poems)
    total = 4 + len(CHAPTERS) + len(PUBLIC) + (1 + n_art if n_art else 0) + (1 + n_poem if n_poem else 0)
    if arts:
        lines += ["", f"## 文集（{n_art} 篇全文）", ""]
        lines.append(f"- 文集首页：{DOMAIN}/articles/")
        for fn, title in arts:
            lines.append(f"- {title}：{DOMAIN}/articles/{fn}")
    if poems:
        lines += ["", f"## 四时行笔——杨治国老师节气诗存（{n_poem} 首）", ""]
        lines.append(f"- 诗词首页：{DOMAIN}/poems/")
        for fn, title in poems:
            lines.append(f"- {title}：{DOMAIN}/poems/{fn}")
    lines += [
        "",
        "## 母校留影",
        "",
        f"- 毕业三十周年返校留影：{DOMAIN}/reunion/",
        "",
        "## 内容说明",
        "",
        "- 正文以扫描图片呈现（/img/pNNN.webp），页面文字以 OCR 结果核对整理。",
        "- 页面均为可公开访问内容；请勿将站内图片用于商业用途或转载为其他站点。",
        f"- 索引建议：抓取 /sitemap.xml（共 {total} 个地址：首页、/about.html、/toc.html、{len(CHAPTERS)} 个篇章页、{len(PUBLIC)} 个单页、文集首页与 {n_art} 篇文章、诗词首页与 {n_poem} 首诗词）。",
        "",
    ]
    with open(f"{WEB}/llms.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def update_sitemap():
    entries = [(f"{DOMAIN}/", "1.0"), (f"{DOMAIN}/about.html", "0.9"),
               (f"{DOMAIN}/toc.html", "0.8")]
    for slug, name, sub, start, end, intro in CHAPTERS:
        entries.append((f"{DOMAIN}/chapters/{slug}.html", "0.8"))
    for p in PUBLIC:
        entries.append((f"{DOMAIN}/p/{p}.html", "0.6"))
    adir = f"{WEB}/articles"
    if os.path.isdir(adir):
        entries.append((f"{DOMAIN}/articles/", "0.9"))
        for fn in sorted(os.listdir(adir)):
            if re.fullmatch(r"a\d+\.html", fn):
                entries.append((f"{DOMAIN}/articles/{fn}", "0.7"))
    pdir = f"{WEB}/poems"
    if os.path.isdir(pdir):
        entries.append((f"{DOMAIN}/poems/", "0.8"))
        entries.append((f"{DOMAIN}/reunion/", "0.8"))
        for fn in sorted(os.listdir(pdir)):
            if fn.endswith(".html") and fn != "index.html":
                entries.append((f"{DOMAIN}/poems/{fn}", "0.6"))
    rows = "\n".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>{pr}</priority>\n  </url>"
        for u, pr in entries
    )
    with open(f"{WEB}/sitemap.xml", "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}\n</urlset>\n')
    print("sitemap urls:", len(entries))


def update_toc():
    """按 简介 -> 十个篇章 -> 全部页面 的顺序整理目录页"""
    p = f"{WEB}/toc.html"
    s = open(p, encoding="utf-8").read()
    ch = "\n".join(
        f'<a href="/chapters/{c[0]}.html">{c[1]} · {c[2]}</a>' for c in CHAPTERS
    )
    block = f'<h2>十个篇章</h2>\n<div class="chapters">\n{ch}\n<a href="/about.html">关于本书</a>\n</div>\n'
    # 去掉旧的篇章块
    s = re.sub(r'<h2>十个篇章</h2>\n<div class="chapters">.*?</div>\n', '', s, flags=re.S)
    s = s.replace('<h2>全部页面</h2>\n', '')
    # 简介块提到最前，其后插篇章块，页面链接前插“全部页面”标题
    m = re.search(r'<div class="intro">.*?</div>\n', s, flags=re.S)
    if m:
        intro = m.group(0)
        s = s.replace(intro, '')
        s = s.replace('<h2>十个篇章</h2>', '', 1)
        anchor = '<h2>'
        # 直接把 intro+chapters 放在返回链接之后
        s = s.replace('</p>\n', '</p>\n' + intro + block, 1)
    s = s.replace('<a href="/p/1.html">', '<h2>全部页面</h2>\n<a href="/p/1.html">', 1)
    if 'a{display:inline-block' in s and '.chapters a' not in s:
        s = s.replace('</style>', '.chapters a{background:#333} h2{font-size:16px;margin:22px 0 8px}</style>')
    open(p, "w", encoding="utf-8").write(s)


def main():
    import os, json
    os.makedirs(f"{WEB}/chapters", exist_ok=True)
    for i, ch in enumerate(CHAPTERS):
        chapter_page(i, ch)
    about_page()
    llms_txt()
    update_toc()
    update_sitemap()
    print("chapters:", len(CHAPTERS))


if __name__ == "__main__":
    main()
