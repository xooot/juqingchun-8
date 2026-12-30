#!/usr/bin/env python3
"""生成 /reunion/ 毕业三十周年返校留影页"""
import json, os

WEB = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://1995.tungsrock.cloud"

PHOTOS = [
    ("img/reunion-board.jpg", "校园里的「校友风采」展板", 1400, 1866,
     "庆阳一中校园内展示的「校友风采」展板：高 66 届毕业五十年、高 86 届毕业三十年、高 95 届毕业二十年的聚会瞬间，以及「相逢是一首歌」的大合影。"),
    ("img/reunion-lawn.jpg", "草坪合影", 1800, 1350,
     "返校同学在母校校园草坪上合影。"),
    ("img/reunion-stands.jpg", "看台上的重逢", 1800, 1012,
     "同学们在母校体育场看台台阶上合影。"),
    ("img/reunion-steps.jpg", "楼前台阶上的合影", 1800, 1350,
     "同学们在校园楼前的台阶上合影。"),
    ("img/reunion-lawn2.jpg", "草坪上的合影", 1800, 1012,
     "草坪上，以刻着「百年树人」的纪念石为背景的合影。"),
    ("img/reunion-stone.jpg", "草坪上的纪念石「百年树人」", 1500, 2000,
     "纪念石正面刻着「百年树人」。"),
    ("img/reunion-cedar.jpg", "校园里的雪松", 1400, 1866,
     "校园绿化带里的雪松。"),
]

TITLE = "毕业三十周年返校留影｜初92届 高95届｜聚青春 8.0"
DESC = "甘肃省庆阳第一中学初92届、高95届同学毕业三十周年返校活动留影：校园「校友风采」展板、草坪合影与体育场看台合影。"

ld = {
    "@context": "https://schema.org",
    "@type": "ImageGallery",
    "name": "毕业三十周年返校留影",
    "description": DESC,
    "url": DOMAIN + "/reunion/",
    "inLanguage": "zh-CN",
    "isPartOf": {"@type": "WebSite", "name": "聚青春 8.0", "url": DOMAIN + "/"},
    "about": {"@type": "Event", "name": "庆阳一中初92届 高95届同学毕业三十周年返校活动",
              "startDate": "2025", "location": {"@type": "Place", "name": "甘肃省庆阳第一中学"}},
    "image": [f"{DOMAIN}/{p[0]}" for p in PHOTOS],
    "associatedMedia": {"@type": "VideoObject", "name": "返校活动留影视频",
        "contentUrl": DOMAIN + "/img/reunion-clip.mp4", "thumbnailUrl": DOMAIN + "/img/reunion-clip-poster.jpg",
        "uploadDate": "2026-12-30", "duration": "PT9S"},
}
crumbs = {
    "@context": "https://schema.org", "@type": "BreadcrumbList",
    "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "首页", "item": DOMAIN + "/"},
        {"@type": "ListItem", "position": 2, "name": "返校留影", "item": DOMAIN + "/reunion/"},
    ],
}

figs = "\n".join(
    f'''  <figure>
    <a href="/{src}" target="_blank" rel="noopener"><img src="/{src}" alt="{alt}" width="{w}" height="{h}" loading="lazy"></a>
    <figcaption><b>{alt}</b>{cap}</figcaption>
  </figure>''' for src, alt, w, h, cap in PHOTOS
)

html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="alternate" type="application/rss+xml" title="聚青春 8.0" href="/feed.xml">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<link rel="canonical" href="{DOMAIN}/reunion/">
<meta property="og:type" content="website">
<meta property="og:title" content="毕业三十周年返校留影｜初92届 高95届">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="{DOMAIN}/reunion/">
<meta property="og:image" content="{DOMAIN}/img/reunion-lawn.jpg">
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin:0; background:#1a1a1a; color:#ddd; font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif; line-height:1.85; }}
  .wrap {{ max-width:820px; margin:0 auto; padding:26px 18px 48px; }}
  .eyebrow {{ font-size:12px; letter-spacing:.18em; color:#8a8a8a; }}
  .eyebrow a {{ color:#8a8a8a; text-decoration:none; }}
  h1 {{ font-size:25px; color:#fff; margin:10px 0 6px; font-weight:600; letter-spacing:.04em; }}
  .sub {{ font-size:13px; color:#999; margin:0 0 6px; }}
  .rule {{ height:1px; background:linear-gradient(90deg,#6b5a34,transparent); margin:16px 0 18px; }}
  .intro {{ font-size:14px; color:#b5b5b5; margin:0 0 26px; }}
  figure {{ margin:0 0 30px; }}
  figure a {{ display:block; overflow:hidden; border-radius:10px; background:#111; }}
  figure img, figure video {{ display:block; width:100%; height:auto; }}
  figcaption {{ font-size:13px; color:#9a9a9a; margin-top:9px; padding-left:2px; }}
  figcaption b {{ color:#c8b07a; font-weight:500; margin-right:8px; }}
  .note {{ font-size:12px; color:#777; margin-top:8px; }}
  .foot {{ margin-top:34px; font-size:12px; color:#777; line-height:2; border-top:1px solid #2c2c2c; padding-top:16px; }}
  .foot a {{ color:#999; }}
</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>
</head>
<body>
<div class="wrap">
  <div class="eyebrow"><a href="/">聚青春 8.0</a> · 母校留影</div>
  <h1>毕业三十周年返校留影</h1>
  <div class="sub">甘肃省庆阳第一中学 · 初 92 届 / 高 95 届同学毕业三十周年返校活动</div>
  <div class="rule"></div>
  <div class="intro">毕业三十年，同学们回到母校庆阳一中。校园里的「校友风采」展板，记着高 66 届毕业五十年、高 86 届毕业三十年、高 95 届毕业二十年的聚会瞬间；草坪上、看台上，又添了这一届人自己的合影。</div>
{figs}
  <figure>
    <video controls playsinline preload="metadata" poster="/img/reunion-clip-poster.jpg" width="1280" height="720">
      <source src="/img/reunion-clip.mp4" type="video/mp4">
      您的浏览器不支持视频播放。
    </video>
    <figcaption><b>校园留影（视频）</b>同学们在母校操场上的合影片段，约 10 秒。</figcaption>
  </figure>
  <div class="note">照片和视频由同学提供，仅作母校与同学留念之用。</div>
  <div class="foot"><a href="/">返回《聚青春》阅读器</a> · <a href="/articles/">文集</a> · <a href="/poems/">四时行笔</a> · <a href="/toc.html">全部目录</a> · <a href="/about.html">关于本书</a></div>
</div>
</body>
</html>
'''
with open(os.path.join(WEB, "reunion", "index.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("reunion page written", len(html))
