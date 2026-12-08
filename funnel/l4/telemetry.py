#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L4 调用留痕最小实现（kanshi 灵音漏斗）
- 只做本地文件留痕 + 渠道归因 + 复购钩子，**不伪造成交、不碰真实付费数字**。
- 纯加法：独立模块，不 import 不修改 voice-engine 任何存量文件。
- 用法：from telemetry import record_decision, retention_report
        record_decision(tool='voice_compliance_guard', channel='mcp', outcome='PASS')
        print(retention_report())
"""
import json, os
from datetime import datetime, timezone

LOG = os.path.join(os.path.dirname(__file__), 'decisions.jsonl')

def record_decision(tool, channel='unknown', decision='CALL', outcome='OK', price_cny=0, note=''):
    """记一次决策调用。decision: CALL/FREE_TRIAL/PAYwall_402/SETTLED；不写个人账户信息。"""
    rec = {'ts': datetime.now(timezone.utc).isoformat(), 'tool': tool, 'channel': channel,
           'decision': decision, 'outcome': outcome, 'price_cny': price_cny, 'note': note[:200]}
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    return rec

def retention_report():
    """聚合留痕：调用次数/渠道分布/付费墙触达/结算次数（真实数字，缺就报0）。"""
    rows = []
    if os.path.exists(LOG):
        for line in open(LOG, encoding='utf-8'):
            try: rows.append(json.loads(line))
            except Exception: pass
    from collections import Counter
    return {
        'totalDecisions': len(rows),
        'byChannel': dict(Counter(r.get('channel', 'unknown') for r in rows)),
        'byTool': dict(Counter(r.get('tool', '?') for r in rows)),
        'paywallHits': sum(1 for r in rows if r.get('decision') == 'PAYwall_402'),
        'settled': sum(1 for r in rows if r.get('decision') == 'SETTLED'),
        'realPaidUsers': 0,  # 诚实：外部真实付费用户恒报0，除非有可核验到账
        'note': '留痕≠成交；settled 计数只反映本地记录，需链上/账单他证才算真到账',
    }

if __name__ == '__main__':
    print(json.dumps(retention_report(), ensure_ascii=False, indent=2))
