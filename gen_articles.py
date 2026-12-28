#!/usr/bin/env python3
"""从原 PDF 抽取带标题的长篇文章，生成 /articles/ 文集"""
import os, re, html, datetime
import pymupdf

DOMAIN = "https://1995.tungsrock.cloud"
WEB = "/home/agentuser/jqc8/web"
PDF = "/home/agentuser/聚青春8.0.pdf"
TODAY = datetime.date.today().isoformat()
EDITION_DATE = "2026-12-28"   # 在线版本次发布日（写入 Article.dateModified）

# (起始扫描页, 标题, 所属篇章 slug, 篇章名)
TITLES = [  # (固定 id, 起始扫描页, 标题, 篇章 slug, 篇章名)  —— id 一经发布不再变更
    ("a34", 4, "序言", None, "序言"),
    ("a01", 9, "庆阳一中——我们的母校", "huiyi", "回忆篇"),
    ("a02", 13, "走了这么久，你变了没有", "huiyi", "回忆篇"),
    ("a03", 14, "曾经与你有的梦", "huiyi", "回忆篇"),
    ("a04", 16, "琐忆初一", "huiyi", "回忆篇"),
    ("a05", 19, "断章：故乡的记忆", "huiyi", "回忆篇"),
    ("a06", 23, "哦，高一一班", "huiyi", "回忆篇"),
    ("a07", 33, "聚青春·筹备札记", "choubei", "筹备篇"),
    ("a08", 37, "六月，写在高考二十年后……", "choubei", "筹备篇"),
    ("a09", 51, "我们一起来过", "chongfeng", "重逢篇"),
    ("a10", 55, "五湖四海皆兄弟 沧海一笑喜相逢", "chongfeng", "重逢篇"),
    ("a11", 59, "故乡·庆阳", "chongfeng", "重逢篇"),
    ("a12", 81, "致我们尚未走远的青春", "banhui", "班会篇"),
    ("a13", 98, "一起成长的岁月", "banhui", "班会篇"),
    ("a14", 107, "欢聚盛宴 难忘今宵", "huanju", "欢聚篇"),
    ("a15", 109, "写给欢聚的同学们", "huanju", "欢聚篇"),
    ("a16", 116, "有你们 有青春", "huaxu", "花絮篇"),
    ("a17", 120, "没有如果的爱情", "huaxu", "花絮篇"),
    ("a18", 128, "再见流连", "huaxu", "花絮篇"),
    ("a19", 132, "星火永不灭 足球情更深", "tiyu", "体育篇"),
    ("a20", 133, "高三那年的“萌芽杯”", "tiyu", "体育篇"),
    ("a21", 135, "足球赛甲队檄文", "tiyu", "体育篇"),
    ("a22", 136, "乙队剿匪总动员书", "tiyu", "体育篇"),
    ("a23", 137, "二十年后球场再聚首", "tiyu", "体育篇"),
    ("a24", 144, "同学三载青春作伴", "tiyu", "体育篇"),
    ("a25", 153, "记忆中的那个味儿", "meishi", "美食篇"),
    ("a26", 157, "20年，聚散依依", "xibie", "惜别篇"),
    ("a27", 158, "家乡是种信仰", "xibie", "惜别篇"),
    ("a28", 159, "随感", "xibie", "惜别篇"),
    ("a29", 161, "青春作伴", "xibie", "惜别篇"),
    ("a30", 162, "从未离开", "xibie", "惜别篇"),
    ("a31", 164, "光阴记", "xibie", "惜别篇"),
    ("a32", 170, "忆往思来辞", "xibie", "惜别篇"),
    ("a33", 192, "后记", "xibie", "惜别篇"),
]
SUBS = {"回忆篇": "梦想起航的地方", "筹备篇": "心在召唤梦回故乡", "重逢篇": "离你最近的方向",
        "返乡篇": "风雨兼程回庆阳", "班会篇": "班会重温师恩长", "欢聚篇": "师生欢聚一堂",
        "花絮篇": "肆意青春任飞扬", "体育篇": "你还在我身旁", "美食篇": "难忘饸饹面飘香",
        "惜别篇": "同窗情地久天长"}

CHAP = [(1, 27), (28, 49), (50, 63), (64, 73), (74, 101),
        (102, 115), (116, 131), (132, 147), (148, 157), (158, 194)]
MIN_CHARS = 280



def _norm(s):
    return re.sub(r"[\s\W_]+", "", s)


def strip_title_lead(ln, title):
    """去掉正文第一行开头重复的标题文字（装饰性标题字号较小会被当正文）"""
    nt = _norm(title)
    if not nt:
        return ln
    cnt = 0
    for i, ch in enumerate(ln):
        if _norm(ch):
            cnt += 1
        if cnt == len(nt):
            rest = ln[i + 1:]
            # 装饰性标题偶尔会多留一个字（如「琐忆初一一」）
            if len(rest) > 15 and rest[:1] == title[-1]:
                rest = rest[1:]
            return rest
    return ln


def strip_suffix_dup(ln, title):
    """正文开头重复了标题的尾段（双行标题或每页眉题）时去掉"""
    n, nt = _norm(ln), _norm(title)
    for k in range(min(len(nt), 8), 3, -1):
        if n.startswith(nt[-k:]):
            cnt = 0
            for i, ch in enumerate(ln):
                if _norm(ch):
                    cnt += 1
                if cnt == k:
                    return ln[i + 1:]
    return ln


def drop_title_pieces(lines, title, chapname=""):
    nt = _norm(title)
    sub = SUBS.get(chapname, "")
    out, dropping = [], True
    for ln in lines:
        n = _norm(ln)
        if dropping and sub and n and (n == _norm(sub)):
            continue
        if dropping and sub and n.startswith(_norm(sub)):
            ln = ln[len(sub):]
            n = _norm(ln)
        if dropping and nt and n and nt.startswith(n) and n != nt[:1]:
            continue
        if dropping and n.startswith(nt):
            ln = strip_title_lead(ln, title)
            dropping = False
            if ln.strip():
                out.append(ln.strip())
            continue
        dropping = False
        out.append(ln)
    return out


def take_author(lines):
    """把「文/ xxx」从行里拆出来"""
    author, cleaned = "", []
    for ln in lines:
        if "文/" in ln:
            before, _, after = ln.partition("文/")
            after = after.strip()
            if after and len(after) <= 24:
                author = after
                if before.strip():
                    cleaned.append(before.strip())
                continue
        cleaned.append(ln)
    return author, cleaned


def chap_range(p):
    for a, b in CHAP:
        if a <= p <= b:
            return a, b
    return p, 188


def page_lines(pg):
    """返回 [(字号, 文字)]，剔除页码与篇眉"""
    out = []
    for b in pg.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            txt = "".join(sp["text"] for sp in l["spans"]).strip()
            if not txt:
                continue
            sz = max(sp["size"] for sp in l["spans"])
            if re.fullmatch(r"\d{1,3}", txt):
                continue
            if re.fullmatch(r"(回忆|筹备|重逢|返乡|班会|欢聚|花絮|体育|美食|惜别)篇", txt):
                continue
            out.append((sz, txt))
    return out


def merge_paras(lines, poem=False):
    """中文断行合并：上一行以句末标点结尾则另起一段"""
    if poem:
        return [ln.strip() for ln in lines if ln.strip()]
    paras, cur = [], ""
    for ln in lines:
        cur += ln
        if re.search(r"[。！？…；”』」）\)]$", ln):
            paras.append(cur.strip())
            cur = ""
    if cur.strip():
        paras.append(cur.strip())
    # 纯署名的图注（「——李世虎」）不算正文
    paras = [p for p in paras if not re.fullmatch(r"——\s*[\u4e00-\u9fa5A-Za-z·]{1,10}\s*", p)]
    return [p for p in paras if p]


def render_blocks(e):
    blocks = e.get("blocks")
    if not blocks:
        return "\n".join(f"<p>{html.escape(p)}</p>" for p in e["paras"])
    out = []
    for b in blocks:
        tx = html.escape(b.get("text", ""))
        if b.get("t") == "h":
            out.append(f'<h2 class="subh">{tx}</h2>')
        elif b.get("t") == "quote":
            out.append(f'<p class="poemq">{tx}</p>')
        else:
            out.append(f"<p>{tx}</p>")
    return "\n".join(out)


def render_extras(e):
    ex = e.get("extras") or []
    if not ex:
        return ""
    parts = ['<section class="extras"><h2 class="exh">同页其他文字</h2>']
    for x in ex:
        ps = [" ".join(p.split()) for p in x.get("paras", [])]
        if x.get("join") or (len(ps) > 8 and sum(len(s) for s in ps) / max(1, len(ps)) < 8):
            ps = ["".join(s.strip() for s in ps)]
        body = "".join(f"<p>{html.escape(s)}</p>" for s in ps if s.strip())
        by = f'<div class="by">{html.escape(x["by"])}</div>' if x.get("by") else ""
        note = f'<div class="by">{html.escape(x["by_note"])}</div>' if x.get("by_note") else ""
        note = note or (f'<div class="by">{html.escape(x["note"])}</div>' if x.get("note") else "")
        link = f'<div class="src"><a href="{x["link"]}">{html.escape(x.get("link_text", "查看 →"))}</a></div>' if x.get("link") else ""
        scan = f'<div class="src">原书扫描页 <a href="/p/{int(x["scan"].lstrip("p"))}.html">查看 →</a></div>' if x.get("scan") else ""
        parts.append(f'<div class="extra"><div class="kind">{html.escape(x["kind"])}</div>'
                     f'<div class="etitle">{html.escape(x["title"])}</div>{by}{body}{note}{link}{scan}</div>')
    parts.append("</section>")
    return "\n".join(parts)


def main():
    doc = pymupdf.open(PDF)
    entries = []
    for i, (aid, start, title, slug, chapname) in enumerate(TITLES):
        nxt = TITLES[i + 1][1] if i + 1 < len(TITLES) else 189
        a, b = chap_range(start)
        end = min(nxt - 1, b)
        end = max(end, start)
        if title == "忆往思来辞":
            end = min(end, 170)
        if title == "后记":
            end = 192
        if title == "序言":
            end = 4
        raw = []
        for pno in range(start, end + 1):
            if pno in (185, 186, 187, 188, 189, 190):
                continue
            raw += page_lines(doc[pno - 1])
        # 名册/寄语式人名串、图注前缀
        def is_junk(t):
            if re.match(r"^(上图|下图|左图|右图|图[:：])", t):
                return True
            if re.fullmatch(r"[\u4e00-\u9fa5]{2,4}([ 　]+[\u4e00-\u9fa5]{2,4}){3,}", t):
                return True
            return False
        raw = [(sz, t) for sz, t in raw if not is_junk(t)]
        # 字号阈值：正文一般是 9–10pt；7pt 多为图片说明，8pt 多为同学寄语/图注/署名
        big_cnt = sum(1 for sz, _ in raw if 9.5 <= sz <= 12.5)
        min_sz = 8.8 if big_cnt >= 5 else 8.3
        # 大标题（>=15pt）已由 TITLES 提供，剩余行里再挑副标题 / 作者 / 正文
        body_l, subtitle, author = [], "", ""
        if title == "序言":
            author = "杨治国 老师"
        started_body = False
        for sz, txt in raw:
            if sz >= 15:
                continue
            if not started_body:
                if not subtitle and txt.startswith(("——", "—")):
                    cand = txt.lstrip("—–-　 ").strip()
                    if len(cand) <= 4:      # 图片署名「——李世虎」之类，不当副标题
                        body_l.append(txt)
                        started_body = True
                        continue
                    if len(cand) > 30 and "：" in cand:
                        head, rest = cand.split("：", 1)
                        subtitle = head.strip()
                        if subtitle.endswith("作") and rest.startswith("序"):
                            subtitle += "序"
                            rest = rest[1:].lstrip("：: ")
                        body_l.append(rest.strip())
                        started_body = True
                    else:
                        subtitle = cand
                    continue
                if not author and re.match(r"^(文|诗|词)\s*/", txt):
                    m = re.match(r"^(文|诗|词)\s*/\s*(.*)$", txt)
                    author = (m.group(1) + " / " + m.group(2).strip()) if m else ""
                    continue
            if sz < min_sz:          # 图片说明 / 同学寄语 / 图注，不进正文
                continue
            body_l.append(txt)
            started_body = True
        if subtitle.endswith("作") and body_l and body_l[0].startswith("序"):
            subtitle += "序"
            body_l[0] = body_l[0][1:].lstrip("：: ")
        body_l = [ln for ln in body_l
                  if ln.strip() != (author or "").strip()
                  and not re.fullmatch(r"(公元)?\s*\d{4}\s*年.*日\s*", ln)]
        lines = drop_title_pieces(body_l, title, chapname)
        if not author or not subtitle:
            author2, lines = take_author(lines)
            author = author or author2
        if lines:
            lines[0] = strip_suffix_dup(lines[0], title)
        paras = merge_paras(lines, poem=author.startswith("诗") or "诗" in title)
        if paras and len(paras[0]) > 15 and paras[0][0] == title[-1]:
            paras[0] = paras[0][1:]
        chars = sum(len(p) for p in paras)
        if chars < MIN_CHARS:
            continue
        if not author and paras and paras[0].startswith("文/"):
            author = paras[0][2:].strip()
            paras = paras[1:]
        entries.append(dict(id=aid, start=start, end=end, title=title, slug=slug,
                            chapname=chapname, paras=paras, author=author,
                            subtitle=subtitle, chars=sum(len(p) for p in paras)))

    try:
        from articles_fixes import apply_fixes
        apply_fixes(entries)
    except Exception as ex:
        print("articles_fixes skipped:", ex)
    os.makedirs(f"{WEB}/articles", exist_ok=True)
    keep = {e["id"] for e in entries}
    for old in os.listdir(f"{WEB}/articles"):
        if re.fullmatch(r"a\d+\.html", old) and old[:-5] not in keep:
            os.remove(f"{WEB}/articles/{old}")
    cards = []
    for n, e in enumerate(entries, 1):
        aid = e["id"]
        prev = entries[n - 2]["id"] if n > 1 else None
        nxt = entries[n]["id"] if n < len(entries) else None
        body = render_blocks(e) + ("\n" + render_extras(e) if e.get("extras") else "")
        cover = f"{DOMAIN}/img/p{e['start']:03d}.webp"
        second = f"{DOMAIN}/img/p{e['start']+1:03d}.webp" if e["end"] > e["start"] else None
        prange = (f"{e['start']-4}" if e["start"] == e["end"]
                  else f"{e['start']-4}–{e['end']-4}")
        if e["start"] <= 4:
            prange = "卷首"
        desc = html.escape(("《聚青春》" + e["chapname"] + "：" + e["title"] + "。" +
                            e["paras"][0][:80] + "……"))
        import json as _json
        ld = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": e["title"] if e["chapname"] == e["title"] else e["title"] + "｜《聚青春》" + e["chapname"],
            "description": "《聚青春》" + e["chapname"] + "：" + e["title"] + "。" + e["paras"][0][:80] + "……",
            "image": [cover],
            "author": ({"@type": "Person", "name": re.sub(r"^(文|诗|词)\s*/\s*", "", e["author"].strip())} if e["author"]
                       else {"@type": "Organization", "name": "《聚青春》编辑部"}),
            "publisher": {"@type": "Organization", "name": "《聚青春》编辑部"},
            "isPartOf": {"@type": "Book", "name": "聚青春",
                         "alternateName": "寻觅之旅，匆匆那年",
                         "datePublished": "2016-09",
                         "url": DOMAIN + "/"},
            "inLanguage": "zh-CN",
            "url": f"{DOMAIN}/articles/{aid}.html",
            "mainEntityOfPage": f"{DOMAIN}/articles/{aid}.html",
            "datePublished": "2016-09",
            "dateModified": EDITION_DATE,
            "articleSection": e["chapname"],
            "wordCount": e["chars"],
        }
        bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "文集", "item": DOMAIN + "/articles/"},
        ] + ([{"@type": "ListItem", "position": 3, "name": e["chapname"], "item": f'{DOMAIN}/chapters/{e["slug"]}.html'},
              {"@type": "ListItem", "position": 4, "name": e["title"], "item": f"{DOMAIN}/articles/{aid}.html"}]
             if e["slug"] else
             [{"@type": "ListItem", "position": 3, "name": e["title"], "item": f"{DOMAIN}/articles/{aid}.html"}])}
        ld_json = ('<script type="application/ld+json">' + _json.dumps(ld, ensure_ascii=False) + '</script>\n'
                   + '<script type="application/ld+json">' + _json.dumps(bc, ensure_ascii=False) + '</script>')
        page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="google-site-verification" content="Bz0QJ3Ek3rcH3PV9-JF6xEuYD2Dnc8zLCsv6QGwCTDk" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="alternate" type="application/rss+xml" title="聚青春 8.0" href="/feed.xml">

<title>{html.escape(e['title'])}｜聚青春 8.0{(' · ' + e['chapname']) if e['chapname'] != e['title'] else ''}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{DOMAIN}/articles/{aid}.html">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(e['title'])}｜聚青春 8.0">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{DOMAIN}/articles/{aid}.html">
<meta property="og:image" content="{cover}">
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin:0; background:#1a1a1a; color:#ddd; font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif; line-height:1.95; }}
  .wrap {{ max-width:680px; margin:0 auto; padding:20px 16px 48px; }}
  .eyebrow {{ font-size:12px; letter-spacing:.18em; color:#8a8a8a; }}
  h1 {{ font-size:21px; color:#fff; margin:8px 0 6px; line-height:1.5; }}
  .meta {{ font-size:13px; color:#999; margin:0 0 10px; }}
  .author {{ font-size:14px; color:#b9b9b9; margin:0 0 22px; }}
  .subtitle {{ font-size:14px; color:#c8c8c8; margin:0 0 6px; }}
  h1 {{ margin-bottom:10px; }}
  .cover {{ width:100%; height:auto; border-radius:10px; display:block; margin:0 0 18px; background:#000; }}
  p {{ margin:0 0 15px; text-indent:2em; font-size:15.5px; }}
  .cap {{ font-size:12px; color:#888; text-indent:0; text-align:center; margin:-8px 0 20px; }}
  nav.art {{ display:flex; justify-content:space-between; gap:8px; margin:28px 0 0; font-size:13px; }}
  nav.art a {{ color:#ddd; text-decoration:none; background:#2a2a2a; padding:8px 12px; border-radius:6px; }}
  nav.art a.disabled {{ visibility:hidden; }}
  .poemq {{ font-style:normal; color:#d8cfae; padding:10px 14px; border-left:2px solid #6b5a34; background:#1f1d18; text-indent:0; }}
  .subh {{ font-size:17px; color:#e8e0cc; margin:26px 0 10px; font-weight:600; }}
  .extras {{ margin-top:36px; border-top:1px solid #333; padding-top:8px; }}
  .exh {{ font-size:16px; color:#c9b78a; margin:8px 0 6px; font-weight:500; }}
  .extra {{ background:#202020; border-radius:10px; padding:14px 16px; margin:14px 0; }}
  .extra .kind {{ font-size:11px; color:#8a8a8a; letter-spacing:.1em; }}
  .extra .etitle {{ font-size:15.5px; color:#eee; margin:4px 0 8px; font-weight:600; }}
  .extra p {{ font-size:14.5px; color:#ccc; text-indent:2em; margin:0 0 8px; }}
  .extra .by {{ font-size:12.5px; color:#999; text-align:right; }}
  .extra .src {{ font-size:11.5px; color:#777; margin-top:6px; }}
  .foot {{ margin-top:22px; font-size:12px; color:#777; }}
  .foot a {{ color:#999; }}
</style>
{ld_json}
</head>
<body>
<div class="wrap">
  <div class="eyebrow">聚青春 8.0 · 文集 · {e['chapname']}</div>
  <h1>{html.escape(e['title'])}</h1>
  <div class="meta">{('卷首' if prange == '卷首' else '原书第 ' + prange + ' 页')} · {('<a style="color:#8ab4ff" href="/chapters/' + e['slug'] + '.html">' + e['chapname'] + '</a>') if e['slug'] else '<span style="color:#888">' + e['chapname'] + '</span>'} · <a style="color:#8ab4ff" href="/p/{e['start']}.html">查看原书扫描页 →</a></div>
  {('<div class="subtitle">' + html.escape(e['subtitle']) + '</div>') if e['subtitle'] else ''}
  {('<div class="author">' + html.escape(e['author']) + '</div>') if e['author'] else ''}
  <img class="cover" src="{cover}" alt="《聚青春》{html.escape(e['title'])}" loading="lazy">
  {('<p class="cap">原书配图（第 ' + str(e['start']-4) + ' 页）</p>') if True else ''}
{body}
  {('<img class="cover" src="' + second + '" alt="《聚青春》配图" loading="lazy"><p class="cap">原书配图（第 ' + str(e['start']-3) + ' 页）</p>') if second else ''}
  <nav class="art">
    {('<a href="/articles/' + prev + '.html">← 上一篇</a>') if prev else '<a class="disabled" href="#">←</a>'}
    <a href="/articles/">全部文章</a>
    {('<a href="/articles/' + nxt + '.html">下一篇 →</a>') if nxt else '<a class="disabled" href="#">→</a>'}
  </nav>
  <div class="foot"><a href="/">返回阅读器</a> · <a href="/toc.html">全部目录</a> · <a href="/about.html">关于本书</a> · {('卷首' if prange == '卷首' else '原书第 ' + prange + ' 页')} · <a href="/p/{e['start']}.html">查看原书扫描页</a></div>
</div>
</body>
</html>
"""
        with open(f"{WEB}/articles/{aid}.html", "w", encoding="utf-8") as f:
            f.write(page)
        cards.append(
            f'<li><a href="/articles/{aid}.html"><b>{html.escape(e["title"])}</b>'
            f'<span class="m">{e["chapname"]} · 约 {e["chars"]} 字 · ' +
            (f'卷首' if e["start"] <= 4 else
             f'原书第 {e["start"]-4}{("–" + str(e["end"]-4)) if e["end"] > e["start"] else ""} 页') +
            '</span></a></li>'
        )

    # 文集首页
    idx = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="google-site-verification" content="Bz0QJ3Ek3rcH3PV9-JF6xEuYD2Dnc8zLCsv6QGwCTDk" />
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>《聚青春》文集 · 全部文章（{len(entries)}篇）｜甘肃庆阳一中毕业二十周年纪念册</title>
<meta name="description" content="《聚青春》纪念册收录的文章合集，共{len(entries)}篇，涵盖校园回忆、筹备纪事、重逢与返乡、师恩同窗、体育与美食等，可在线全文阅读。">
<link rel="canonical" href="{DOMAIN}/articles/">
<style>
 body{{margin:0;background:#1a1a1a;color:#ddd;font-family:-apple-system,"PingFang SC",sans-serif;line-height:1.8}}
 .wrap{{max-width:680px;margin:0 auto;padding:22px 16px 48px}}
 h1{{font-size:21px;color:#fff;margin:0 0 6px}} .sub{{color:#999;font-size:13px;margin-bottom:18px}}
 ul{{list-style:none;padding:0;margin:0}} li{{margin:0 0 10px}}
 li a{{display:block;padding:12px 14px;background:#242424;border-radius:8px;color:#ddd;text-decoration:none}}
 li b{{display:block;font-size:15px}} li .m{{font-size:12px;color:#888}}
 .top a{{color:#8ab4ff;font-size:13px;text-decoration:none}}
</style></head><body><div class="wrap">
<div class="top"><a href="/">← 返回阅读器</a> · <a href="/chapters/huiyi.html">按篇章看</a> · <a href="/toc.html">全部目录</a></div>
<h1>《聚青春》文集</h1>
<p class="sub">共 {len(entries)} 篇 · 从原书扫描件中提取的完整文章，带原书配图</p>
<ul>
{chr(10).join(cards)}
</ul>
<div class="top" style="margin-top:22px"><a href="/">← 返回阅读器</a> · <a href="/about.html">关于本书</a></div>
</div></body></html>
"""
    with open(f"{WEB}/articles/index.html", "w", encoding="utf-8") as f:
        f.write(idx)

    # 更新 sitemap：把文集加入
    sm = f"{WEB}/sitemap.xml"
    s = open(sm, encoding="utf-8").read()
    s = re.sub(r"\s*<url>\s*<loc>[^<]*/articles/[^<]*</loc>.*?</url>", "", s, flags=re.S)
    add = [f"  <url>\n    <loc>{DOMAIN}/articles/</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.9</priority>\n  </url>"]
    for e in entries:
        add.append(f"  <url>\n    <loc>{DOMAIN}/articles/{e['id']}.html</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>")
    s = s.replace("</urlset>", "\n".join(add) + "\n</urlset>")
    open(sm, "w", encoding="utf-8").write(s)

    # 在 toc.html / about.html 里加文集入口
    for fn, marker in (("toc.html", '<h2>十个篇章</h2>'), ("about.html", '<h2>十个篇章</h2>')):
        fp = f"{WEB}/{fn}"
        if not os.path.exists(fp):
            continue
        t = open(fp, encoding="utf-8").read()
        link = f'<p style="margin:14px 0"><a href="/articles/" style="color:#8ab4ff">📖 阅读《聚青春》文集（{len(entries)} 篇全文）</a></p>\n'
        if '/articles/' not in t and marker in t:
            t = t.replace(marker, link + marker, 1)
            open(fp, "w", encoding="utf-8").write(t)

    # 确保目录页有篇章/文集入口（避免 gen_pages 覆盖后丢失）
    try:
        import gen_chapters
        gen_chapters.update_toc()
        tp = f"{WEB}/toc.html"
        t = open(tp, encoding="utf-8").read()
        t = re.sub(r'<p style="margin:14px 0"><a href="/articles/".*?</p>\n', '', t, flags=re.S)
        if True:
            t = t.replace('<h2>十个篇章</h2>',
                          f'<p style="margin:14px 0"><a href="/articles/" style="color:#8ab4ff">' +
                          f'阅读《聚青春》文集（{len(entries)} 篇全文）</a></p>\n<h2>十个篇章</h2>', 1)
            open(tp, "w", encoding="utf-8").write(t)
    except Exception as ex:
        print("toc patch skipped:", ex)

    print("articles:", len(entries), "chars:", sum(e["chars"] for e in entries))


if __name__ == "__main__":
    main()
