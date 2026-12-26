#!/usr/bin/env python3
"""生成 /sitemap-images.xml（Google/Bing 图片 sitemap）：188 张扫描图"""
WEB = "/home/agentuser/jqc8/web"
DOMAIN = "https://1995.tungsrock.cloud"
SKIPPED = {185, 186, 187, 188, 189, 190}

def main():
    pages = [p for p in range(1, 195) if p not in SKIPPED]
    items = "".join(
        f"""  <url>
    <loc>{DOMAIN}/p/{p}.html</loc>
    <image:image>
      <image:loc>{DOMAIN}/img/p{p:03d}.webp</image:loc>
      <image:title>《聚青春》第 {p} 页扫描</image:title>
      <image:caption>《聚青春》纪念册第 {p} 页（甘肃庆阳一中初92届、高95届毕业二十周年纪念册）</image:caption>
    </image:image>
  </url>
""" for p in pages)
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
{items}</urlset>
"""
    open(f"{WEB}/sitemap-images.xml", "w", encoding="utf-8").write(xml)
    print("image sitemap urls:", len(pages))

if __name__ == "__main__":
    main()
