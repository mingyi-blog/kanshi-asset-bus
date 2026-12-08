#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""灵音漏斗 L1-L5 每日管道健康监控 + 诊断（kanshi-funnel-monitor）
- 只读真源 + 真实 HTTP 探测，不伪造数字；缺就报缺、断就报断。
- 用途：每天跑一次，看"问题出在哪"；某通道真走通后按同结构复制监控。
- 零密钥（sharecode 是公开分享码，从本地配置读）、零付费。
"""
import json, os, urllib.request, urllib.error
from datetime import datetime, timezone

HUB = '/workspace/瞰势-跨会话状态中枢'
APP = 'https://a2fd9b7d1b56413d5.app.workbuddy.host'
PAGES = 'https://mingyi-blog.github.io/kanshi-asset-bus'
SC = 'CHDIEULOBO'

def probe(url, method='GET', timeout=12, full=False):
    """full=True 读完整响应（JSON 解析需要），否则只读前2KB做健康探测。"""
    try:
        req = urllib.request.Request(url, method=method)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read() if full else r.read(2048)
    except urllib.error.HTTPError as e:
        return e.code, b''
    except Exception as e:
        return 0, str(e).encode()

def check():
    report = {'ts': datetime.now(timezone.utc).isoformat(), 'layers': {}, 'diagnosis': []}
    # L1 发现层：总线 Pages + 灵音发现端点
    l1 = {}
    for name, url in [
        ('asset-bus-catalog', PAGES + '/catalog.json'),
        ('lingyin-agent-card', APP + '/.well-known/agent-card.json?sharecode=' + SC),
        ('lingyin-llms', APP + '/llms.txt?sharecode=' + SC),
    ]:
        l1[name] = probe(url)[0]
    report['layers']['L1_发现'] = l1
    if any(v != 200 for v in l1.values()):
        report['diagnosis'].append('L1: 有发现端点非200，检查Pages构建/分享码')
    # L2 信任层：capabilities.json + 信任页
    l2 = {
        'capabilities': probe(PAGES + '/funnel/l2/capabilities.json')[0],
        'trust-page': probe(PAGES + '/funnel/l2/index.html')[0],
    }
    report['layers']['L2_信任'] = l2
    if any(v != 200 for v in l2.values()):
        report['diagnosis'].append('L2: 能力清单未上线，跑 build-funnel-landing + publish')
    # L3 转化层：付费墙 402（GET 探 POST 会得到405，属预期；检查402头需POST无凭证）
    code, _ = probe(APP + '/voice/decide?sharecode=' + SC, method='GET')
    report['layers']['L3_转化'] = {'decide_endpoint': code, 'note': 'GET=405预期(端点存在); 付费墙402需POST无凭证验证'}
    # L4 留存层：本地留痕聚合
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location('telemetry', HUB + '/funnel-dist/l4/telemetry.py')
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        report['layers']['L4_留存'] = m.retention_report()
    except Exception as e:
        report['layers']['L4_留存'] = {'error': str(e)[:100]}
    if report['layers']['L4_留存'].get('realPaidUsers', 0) == 0:
        report['diagnosis'].append('L4: 外部真实付费用户=0（唯一硬缺口，非技术可解，需流量+真实买家）')
    # L5 内容层：AEO 答案页
    report['layers']['L5_内容'] = {'aeo-index': probe(PAGES + '/aeo/stats.json')[0]}
    # 口径一致：asset-index vs catalog
    try:
        local = json.load(open(HUB + '/asset-index.json', encoding='utf-8'))['totalAssets']
        code, raw = probe(PAGES + '/catalog.json', full=True)
        remote = json.loads(raw.decode('utf-8', 'replace')).get('stats', {}).get('total') if code == 200 else None
        report['layers']['口径'] = {'local': local, 'remote': remote, 'aligned': local == remote}
        if local != remote:
            report['diagnosis'].append(f'口径漂移: 本地{local} vs 线上{remote}')
    except Exception as e:
        report['diagnosis'].append('口径检查失败: ' + str(e)[:80])
    return report

if __name__ == '__main__':
    print(json.dumps(check(), ensure_ascii=False, indent=2))
