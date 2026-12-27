#!/usr/bin/env python3
"""聚青春8.0 访问统计 — 从 nginx access log 筛出真人访客行为, 生成 stats.json
用法: stats.py [--full]   --full 合并所有轮转日志(全量历史); 默认只读当前日志(当天)

统计口径 (2026-12-27 起):
  1. 路径: 内容页(首页 / 诗词 / 文集 / 篇章 / 扫描页 / 关于 / 目录) + 站内图片; 404 与扫描路径不计
  2. 过滤: 按 UA 剔除爬虫/扫描器/命令行工具
  3. 访客: 当日满足「加载过站内图片 或 打开过 2 个以上内容页」的独立 IP (单纯抓 HTML 的机器不算)
  4. PV: 上述合格访客当日的请求数
"""
import json, re, subprocess
from collections import defaultdict
from datetime import datetime

LOG = "/var/log/nginx/access.log"
PAT = re.compile(r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+)[^"]*" (?P<status>\d+) (?P<size>\S+) "(?P<ref>[^"]*)" "(?P<ua>[^"]*)"')

PAGE_PATH = re.compile(r'^(/$|/stats\.html?|/stats\.json|/poems/.*|/articles/.*|/about\.html|/toc\.html|/chapters/.*|/p/\d+\.html)$')
IMG_PATH = re.compile(r'^/img/p(\d+)\.webp$')
ANY_IMG = re.compile(r'^/img/')
BOT_RE = re.compile(r'bot|crawler|spider|slurp|censys|python|curl|wget|go-http|java/|libwww|scrapy|facebookexternalhit|ahrefs|semrush|yandex|axios|node-fetch|okhttp|headless|preview|zgrab|masscan|expanse|scanner|httpx|httpclient|postman|monitoring|uptime|downdetector|site24x7|datadog|applebot|googleother|bytespider|petalbot|feed|rss|validator', re.I)


def read_log(full=False):
    files = [LOG]
    if full:
        files = sorted(subprocess.run("ls /var/log/nginx/access.log*", shell=True, capture_output=True, text=True).stdout.split())
    import gzip, io
    out_lines = []
    for f in files:
        try:
            if f.endswith('.gz'):
                out_lines.extend(gzip.open(f, 'rt', errors='replace').read().splitlines())
            else:
                out_lines.extend(open(f, errors='replace').read().splitlines())
        except PermissionError:
            if f.endswith('.gz'):
                raw = subprocess.run(["sudo", "cat", f], capture_output=True).stdout
                out_lines.extend(gzip.open(io.BytesIO(raw), 'rt', errors='replace').read().splitlines())
            else:
                out_lines.extend(subprocess.run(["sudo", "cat", f], capture_output=True, text=True).stdout.splitlines())
    rows = []
    for line in out_lines:
        m = PAT.match(line)
        if not m:
            continue
        d = m.groupdict()
        path = d['path'].split('?')[0]
        if not (PAGE_PATH.match(path) or ANY_IMG.match(path)):
            continue
        ua = d['ua'] or ''
        if len(ua) < 12 or BOT_RE.search(ua):
            continue
        try:
            d['time'] = datetime.strptime(d['time'], "%d/%b/%Y:%H:%M:%S %z")
        except ValueError:
            continue
        d['path'] = path
        rows.append(d)
    return rows


def main():
    import sys
    full = '--full' in sys.argv
    rows = read_log(full=full)

    # day -> ip -> 行为汇总
    per = defaultdict(lambda: defaultdict(lambda: {"pv": 0, "imgs": 0, "pages": set(), "first": None, "last": None, "max_page": 0, "ua": ""}))
    status_count = defaultdict(int)
    for d in rows:
        day = d['time'].strftime("%Y-%m-%d")
        r = per[day][d['ip']]
        r['pv'] += 1
        status_count[d['status']] += 1
        if ANY_IMG.match(d['path']):
            r['imgs'] += 1
        else:
            r['pages'].add(d['path'])
        if r['first'] is None or d['time'] < r['first']:
            r['first'] = d['time']
        if r['last'] is None or d['time'] > r['last']:
            r['last'] = d['time']
        r['ua'] = d['ua']
        pm = IMG_PATH.match(d['path'])
        if pm:
            r['max_page'] = max(r['max_page'], int(pm.group(1)))

    def qualified(r):
        # 打开过 2 个以上内容页, 或加载过站内图片
        return r['imgs'] > 0 or len(r['pages']) >= 2

    out_days = []
    ips_all = {}
    for day, ips in sorted(per.items()):
        q = {ip: r for ip, r in ips.items() if qualified(r)}
        pages = set()
        for r in q.values():
            for p in r['pages']:
                m = re.match(r'/p/(\d+)\.html', p)
                if m:
                    pages.add(int(m.group(1)))
            if r['max_page']:
                pages.add(r['max_page'])
        out_days.append({
            "date": day,
            "pv": sum(r['pv'] for r in q.values()),
            "visitors": len(q),
            "pages_read": len(pages),
            "deepest_page": max(pages) if pages else 0,
        })
        for ip, r in q.items():
            u = ips_all.setdefault(ip, {"first": None, "last": None, "pv": 0, "max_page": 0, "ua": r['ua']})
            if u['first'] is None or r['first'] < u['first']:
                u['first'] = r['first']
            if u['last'] is None or r['last'] > u['last']:
                u['last'] = r['last']
            u['pv'] += r['pv']
            u['max_page'] = max(u['max_page'], r['max_page'])

    out_ips = []
    for ip, u in sorted(ips_all.items(), key=lambda x: -x[1]['pv']):
        ua = u['ua']
        if "Mobile" in ua or "iPhone" in ua or "Android" in ua:
            dev = "📱手机"
        elif "Windows" in ua or "Macintosh" in ua:
            dev = "💻电脑"
        else:
            dev = "🤖爬虫/其他"
        out_ips.append({
            "ip": ip, "pv": u['pv'], "device": dev,
            "first": u['first'].strftime("%m-%d %H:%M") if u['first'] else "",
            "last": u['last'].strftime("%m-%d %H:%M") if u['last'] else "",
            "deepest_page": u['max_page'],
        })

    result = {
        "total_pv": sum(v['pv'] for v in out_days),
        "total_visitors": len(out_ips),
        "by_day": out_days,
        "visitors": out_ips,
        "status": dict(status_count),
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "scope": "full" if full else "today",
    }

    # ---- 累计账本: 日志被轮转删除后总量不丢 ----
    LEDGER = "/home/agentuser/jqc8/private/stats_ledger.json"   # 含访客IP，放在站点目录之外
    try:
        ledger = json.load(open(LEDGER))
    except Exception:
        ledger = {"days": {}, "since": None}
    day_index = {dd['date']: dd for dd in out_days}
    for day, ips in per.items():
        x = day_index[day]
        entry = ledger["days"].setdefault(day, {"pv": 0, "visitors": {}})
        # 口径变化首次遇到旧数据时留档
        if entry.get("visitors") and "legacy_pv" not in entry:
            entry["legacy_pv"] = entry.get("pv", 0)
            entry["legacy_visitors"] = len(entry["visitors"])
        entry["pv"] = x['pv']
        q = {ip: r for ip, r in ips.items() if qualified(r)}
        entry["visitors"] = {
            ip: {
                "pv": r['pv'],
                "first": r['first'].strftime("%Y-%m-%d %H:%M") if r['first'] else None,
                "last": r['last'].strftime("%Y-%m-%d %H:%M") if r['last'] else None,
                "max_page": r['max_page'],
            } for ip, r in q.items()
        }
    if ledger.get("since") is None and ledger["days"]:
        ledger["since"] = min(ledger["days"])
    ledger["updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LEDGER, "w") as f:
        json.dump(ledger, f, ensure_ascii=False)
    result["cumulative"] = {
        "since": ledger.get("since"),
        "total_pv": sum(d["pv"] for d in ledger["days"].values()),
        "total_visitors": len({ip for d in ledger["days"].values() for ip in d["visitors"]})
                          + sum(d.get("legacy_visitor_count", 0) for d in ledger["days"].values()),
        "days_tracked": len(ledger["days"]),
        "note": "2026-12-27 起口径: 内容页(首页/诗词/文集/篇章/扫描页/关于/目录)全部计入, 按 UA 过滤爬虫, 访客需加载过图片或打开 2+ 内容页",
    }
    with open("/home/agentuser/jqc8/private/stats_full.json", "w") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    # 公开版：去掉 IP 明细，只留汇总数字
    public = {k: v for k, v in result.items() if k != "visitors"}
    dev = defaultdict(int)
    for u in out_ips:
        dev[u["device"]] += u["pv"]
    public["devices"] = dict(dev)
    hist = []
    for day, e in sorted(ledger["days"].items()):
        vis = e.get("visitors") or {}
        n = len(vis) if isinstance(vis, dict) and vis else e.get("legacy_visitor_count", 0)
        hist.append({"date": day, "pv": e.get("pv", 0), "visitors": n})
    public["history"] = hist
    with open("/home/agentuser/jqc8/web/stats.json", "w") as f:
        json.dump(public, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in public.items() if k not in ("by_day",)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
