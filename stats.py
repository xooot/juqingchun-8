#!/usr/bin/env python3
"""聚青春8.0 访问统计 — 从 nginx access log 筛出本站(yz1995.duckdns.org / /img/pNNN.webp / /stats)请求, 生成 stats.json
用法: stats.py [--full]   --full 合并所有轮转日志(全量历史); 默认只读当前日志(当天)"""
import json, re, subprocess
from collections import defaultdict
from datetime import datetime

LOG = "/var/log/nginx/access.log"
PAT = re.compile(r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+)[^"]*" (?P<status>\d+) (?P<size>\S+) "(?P<ref>[^"]*)" "(?P<ua>[^"]*)"')

SITE_PATH = re.compile(r'^(/|/stats\.html?|/stats\.json)$')
IMG_PATH = re.compile(r'^/img/p(\d+)\.webp$')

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
    try:
        pass
    except Exception as e:
        print(json.dumps({"error": str(e)})); raise SystemExit
    rows = []
    for line in out_lines:
        m = PAT.match(line)
        if not m: continue
        d = m.groupdict()
        path = d['path']
        # 本站特征: referer 是本域名, 或路径是本站图片
        is_ours = ('1995.tungsrock.cloud' in d['ref'] or 'yz1995.duckdns.org' in d['ref']) or IMG_PATH.match(path) or (d['ip'] == '127.0.0.1' and SITE_PATH.match(path))
        if not is_ours: continue
        if not (SITE_PATH.match(path) or IMG_PATH.match(path)): continue
        d['time'] = datetime.strptime(d['time'], "%d/%b/%Y:%H:%M:%S %z")
        rows.append(d)
    return rows

def main():
    import sys
    rows = read_log(full=('--full' in sys.argv))
    days = defaultdict(lambda: {"pv": 0, "ips": set(), "pages": set()})
    ips_all = defaultdict(lambda: {"first": None, "last": None, "pv": 0, "max_page": 0, "ua": ""})
    status_count = defaultdict(int)
    for d in rows:
        t = d['time']
        day = t.strftime("%Y-%m-%d")
        x = days[day]
        x['pv'] += 1
        x['ips'].add(d['ip'])
        status_count[d['status']] += 1
        pm = IMG_PATH.match(d['path'])
        if pm: x['pages'].add(int(pm.group(1)))
        u = ips_all[d['ip']]
        if u['first'] is None or t < u['first']: u['first'] = t
        if u['last'] is None or t > u['last']: u['last'] = t
        u['pv'] += 1
        u['ua'] = d['ua']
        if pm: u['max_page'] = max(u['max_page'], int(pm.group(1)))

    out_days = []
    for day, x in sorted(days.items()):
        out_days.append({
            "date": day, "pv": x['pv'], "visitors": len(x['ips']),
            "pages_read": len(x['pages']),
            "deepest_page": max(x['pages']) if x['pages'] else 0,
        })
    out_ips = []
    for ip, u in sorted(ips_all.items(), key=lambda x: -x[1]['pv']):
        ua = u['ua']
        if "Mobile" in ua or "iPhone" in ua or "Android" in ua: dev = "📱手机"
        elif "Windows" in ua or "Macintosh" in ua: dev = "💻电脑"
        else: dev = "🤖爬虫/其他"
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
        "scope": "full" if '--full' in sys.argv else "today",
    }

    # ---- 累计账本: 日志被轮转删除后总量不丢 ----
    LEDGER = "/home/agentuser/jqc8/private/stats_ledger.json"   # 含访客IP，放在站点目录之外
    try:
        ledger = json.load(open(LEDGER))
    except Exception:
        ledger = {"days": {}, "since": None}
    for day, x in days.items():
        entry = ledger["days"].setdefault(day, {"pv": 0, "visitors": {}})
        # 同一天的重复扫描取较大值(避免重复累加); 当天部分数据随日志增长而更新
        entry["pv"] = max(entry["pv"], x['pv'])
        for ip in x['ips']:
            v = entry["visitors"].setdefault(ip, {"pv": 0, "first": None, "last": None, "max_page": 0})
            v["pv"] = max(v["pv"], ips_all[ip]['pv'])
            f = ips_all[ip]['first'].strftime("%Y-%m-%d %H:%M") if ips_all[ip]['first'] else None
            l = ips_all[ip]['last'].strftime("%Y-%m-%d %H:%M") if ips_all[ip]['last'] else None
            if f and (v["first"] is None or f < v["first"]): v["first"] = f
            if l and (v["last"] is None or l > v["last"]): v["last"] = l
            v["max_page"] = max(v["max_page"], ips_all[ip]['max_page'])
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
        "note": "legacy 日期为日志删除前记录, 访客数为当日独立IP数(跨日不去重, 总数略偏高)",
    }
    # 完整版（含访客IP）只存私有目录
    with open("/home/agentuser/jqc8/private/stats_full.json", "w") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    # 公开版：去掉 IP 明细，只留汇总数字
    public = {k: v for k, v in result.items() if k != "visitors"}
    dev = defaultdict(int)
    for u in out_ips:
        dev[u["device"]] += u["pv"]
    public["devices"] = dict(dev)
    # 建站以来逐日汇总（来自账本，日志轮转后仍保留）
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
