#!/usr/bin/env python3
"""GitHub Actions 每日监控：纯 HTTP 探测 L1/L2/L5，产出 JSON 报告。零本地依赖。"""
import json, urllib.request, urllib.error
from datetime import datetime, timezone

APP = "https://a2fd9b7d1b56413d5.app.workbuddy.host"
PAGES = "https://mingyi-blog.github.io/kanshi-asset-bus"
SC = "CHDIEULOBO"


def probe(url, timeout=20):
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=timeout) as r:
            r.read(512)
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def main():
    targets = {
        "L1_发现": {
            "catalog": PAGES + "/catalog.json",
            "agent-card": APP + "/.well-known/agent-card.json?sharecode=" + SC,
            "llms": APP + "/llms.txt?sharecode=" + SC,
        },
        "L2_信任": {
            "capabilities": PAGES + "/funnel/l2/capabilities.json",
            "trust-page": PAGES + "/funnel/l2/index.html",
        },
        "L5_内容": {"aeo": PAGES + "/aeo/stats.json"},
    }
    layers = {layer: {name: probe(url) for name, url in eps.items()}
              for layer, eps in targets.items()}
    diagnosis = []
    for layer, eps in layers.items():
        for name, code in eps.items():
            if code != 200:
                diagnosis.append(f"{layer}/{name} 非200({code})：检查Pages构建或分享码")
    diagnosis.append("L3/L4：付费墙402与留存留痕见本地完整监控 funnel-monitor.py")
    diagnosis.append("外部真实付费用户=0：唯一硬缺口，非技术可解，需流量+真实买家")
    report = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "layers": layers,
        "diagnosis": diagnosis,
        "note": "GitHub Actions 每日 09:00(北京) 探测；某通道走通后按此结构复制监控项",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report


if __name__ == "__main__":
    main()
