#!/usr/bin/env python3
"""按页面内容哈希维护 sitemap lastmod：内容没变的地址保留原日期，只有真的改了才更新为今天。
在 gen_pages.py / gen_chapters.py / gen_articles.py 之后运行。"""
import os, re, json, hashlib, datetime

WEB = "/home/agentuser/jqc8/web"
STATE = "/home/agentuser/jqc8/private/sitemap_state.json"
DOMAIN = "https://1995.tungsrock.cloud"
today = datetime.date.today().isoformat()

def local_path(url):
    if not url.startswith(DOMAIN):
        return None
    p = url[len(DOMAIN):] or "/"
    if p.endswith("/"):
        p += "index.html"
    return os.path.join(WEB, p.lstrip("/"))

state = {}
if os.path.exists(STATE):
    try:
        state = json.load(open(STATE, encoding="utf-8"))
    except Exception:
        state = {}

path = os.path.join(WEB, "sitemap.xml")
xml = open(path, encoding="utf-8").read()

entries = re.findall(r"  <url>\n    <loc>(.*?)</loc>\n    <lastmod>(.*?)</lastmod>(.*?)  </url>", xml, re.S)
out, changed, kept = [], 0, 0
for loc, lastmod, rest in entries:
    fp = local_path(loc)
    h = None
    if fp and os.path.exists(fp):
        h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
    prev = state.get(loc) or {}
    if h and prev.get("hash") == h:
        lm = prev.get("lastmod") or lastmod
        kept += 1
    elif h:
        lm = today
        state[loc] = {"hash": h, "lastmod": lm}
        changed += 1
    else:
        lm = lastmod
    out.append(f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{lm}</lastmod>{rest}  </url>")

head = xml[:xml.index("  <url>")]
tail = xml[xml.rindex("  </url>") + len("  </url>"):]
new = head + "\n".join(out) + tail
open(path, "w", encoding="utf-8").write(new)
os.makedirs(os.path.dirname(STATE), exist_ok=True)
json.dump(state, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"sitemap lastmod: {len(out)} urls, changed={changed}, kept={kept}")
