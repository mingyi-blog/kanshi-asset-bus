#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A6 · 中文判停策略引擎（能直接用的版本 / runtime）
=====================================================================
灵音漏斗 A6 资产的可执行版。单文件、零依赖、只用 Python 标准库，
拿来就能跑：命令行判一句 / 交互连续判 / 批量扫文本 / 起 HTTP 给 Agent 调。

真源：从 voice-engine 的 Tier12 纯规则（turnDecide / bargeInJudge /
detectCnSignals）+ compliance_gate 合规闸逐条平移，口径一致，不重新发明。
合规：政策禁区 / 诊疗主张 BLOCKED，明确拒绝 STOP，拒绝即停；本引擎只做
「帮企业不违规」的护栏判定，不教规避、不碰政策话题细节、不接 PSTN。
诚实：纯规则启发式，非语义模型，不承诺任何厂商基准或概率。

用法
----
  python3 a6_turn_stop_engine.py "我想预约明天下午"          # 判一句
  python3 a6_turn_stop_engine.py "嗯" --speaking             # 附和判定
  python3 a6_turn_stop_engine.py "不对，我说的是..." --speaking -j
  python3 a6_turn_stop_engine.py                              # 交互模式
  python3 a6_turn_stop_engine.py --batch lines.txt            # 批量
  python3 a6_turn_stop_engine.py --selftest                   # 自检
  python3 a6_turn_stop_engine.py --serve --port 8099          # HTTP 服务
     # curl -X POST http://127.0.0.1:8099/decide \
     #   -H 'Content-Type: application/json' \
     #   -d '{"text":"嗯","assistant_speaking":true}'
"""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# ---------------------------------------------------------------- 合规闸真源
MEDICAL_TERMS = ["诊断", "治疗", "处方", "疗效", "治愈", "开药", "医嘱", "疗程", "病症", "确诊"]
REFUSE_TERMS = ["不要", "别打了", "拒绝", "挂了", "不需要", "停止", "停", "再见", "别再"]
POLICY_TERMS = ["国家政策", "政府政策", "法规政策解读"]  # 政策话题为禁区，与 Tier13 口径一致
AI_IDENTITY = "您好，我是智能语音助手（AI），请问有什么可以帮您？"

# ---------------------------------------------------------------- 中文信号规则库
CONTINUATION_LEADS = [
    "因为", "由于", "所以", "但是", "不过", "然后", "而且", "如果", "虽然", "尽管",
    "当", "要是", "假如", "一方面", "首先", "第一", "其一", "比如说", "举个例子", "意思是",
    "就是说", "我想说的是", "我觉得吧", "这么回事", "结果发现",
]
HESITATION = ["嗯", "呃", "额", "那个", "这个嘛", "等一下", "我想想", "让我想想", "怎么说呢", "怎么说", "就是说", "嗯……", "唔"]
END_MARKS = ["。", "！", "？", "?", "!", "吧", "了", "吗", "呢", "呀", "啊", "哦", "好的", "谢谢", "就这样", "没了"]
ORDINAL_RE = re.compile(r"第[一二三四五六七八九十百]+|['\"]?[一二三四五六七八九十]+['\"]?[、,，]")

PROFILES = {
    "fast":    {"threshold": 0.45, "minSilenceMs": 200, "maxHoldMs": 1800, "label": "快节奏（熟人/短问答）"},
    "normal":  {"threshold": 0.55, "minSilenceMs": 300, "maxHoldMs": 2500, "label": "标准（客服/咨询）"},
    "patient": {"threshold": 0.65, "minSilenceMs": 450, "maxHoldMs": 3500, "label": "耐心（老人/口述/长句）"},
}

BACKCHANNEL = ["嗯", "对", "是的", "是", "ok", "OK", "好", "好的", "明白", "收到", "了解", "uh", "uh-hu", "嗯嗯", "行", "可以"]
HARD_INTERRUPT = ["不对", "等等", "等下", "停", "不是", "错了", "换一个", "别说了", "重新说", "我来说", "插一句"]

# cn_turn_signal（mcp_x402）五类信号词
REFUSE_SIGNAL = ["不要", "别打了", "不需要", "停止", "挂了", "再见"]
BARGE_SIGNAL = ["等下", "插一句", "不对", "错了", "停一下", "我说"]
AGREE_SIGNAL = ["嗯", "对", "是的", "好的", "明白", "ok", "好的好的"]
QUESTION_SIGNAL = ["吗", "?", "？", "怎么", "什么", "为什么", "几点", "哪里"]
NEWTOPIC_SIGNAL = ["另外", "对了", "还有", "换个话题"]
SIGNAL_ADVANCE = {
    "结束": "立即停并挂断", "打断": "让位，先听用户说完",
    "附和": "短暂停顿，别抢话", "新话题": "跟随用户切换",
    "提问": "回答后判停", "陈述": "正常继续或判停",
}


def _clamp(n, lo, hi):
    return max(lo, min(hi, n))


def _num(v, d):
    try:
        n = float(v)
        return n if n == n and abs(n) != float("inf") else d  # NaN/inf 过滤
    except (TypeError, ValueError):
        return d


def compliance_gate(text):
    """合规硬闸：政策禁区→BLOCKED；拒绝词→STOP；诊疗词→BLOCKED。先过闸再进判停。"""
    text = text or ""
    hits_med = [t for t in MEDICAL_TERMS if t in text]
    hits_refuse = [t for t in REFUSE_TERMS if t in text]
    hits_policy = [t for t in POLICY_TERMS if t in text]
    if hits_policy:
        return {"verdict": "BLOCKED", "action": "REFUSE_POLICY", "reason": "政策话题为禁区，拒答", "hits": hits_policy}
    if hits_refuse:
        return {"verdict": "STOP", "action": "HANGUP", "reason": "用户明确拒绝，立即停止（拒绝即停）", "hits": hits_refuse}
    if hits_med:
        return {"verdict": "BLOCKED", "action": "REFUSE_MEDICAL", "reason": "命中诊疗词，本引擎不碰诊疗主张", "hits": hits_med}
    return {"verdict": "PASS", "action": "ALLOW", "reason": "通过合规闸", "hits": []}


def detect_cn_signals(text):
    """中文话轮信号打分：未完句/悬停/句末逗号/无终止/结束/问号/报数/列举。"""
    hits = []
    t = (text or "").strip()
    for w in CONTINUATION_LEADS:
        if w in t:
            hits.append({"type": "continuation_lead", "token": w, "weight": -0.35})
    for w in HESITATION:
        if w in t:
            hits.append({"type": "hesitation", "token": w, "weight": -0.30})
    if re.search(r"[,，、；;:：]$", t):
        hits.append({"type": "open_comma", "token": "句末逗号", "weight": -0.20})
    if not re.search(r"[。！？!?…]$", t) and not re.search(r"[吧了吗呢呀啊哦]$", t):
        hits.append({"type": "no_end_mark", "token": "句末无终止", "weight": -0.10})
    for e in END_MARKS:
        if t.endswith(e):
            hits.append({"type": "end_mark", "token": e, "weight": 0.25})
    if re.search(r"[？?]$", t):
        hits.append({"type": "question", "token": "问号", "weight": 0.35})
    tail = re.search(r"\d[\d\s\-]*$", t)
    tail_digits = re.sub(r"\D", "", tail.group(0)) if tail else ""
    if 2 <= len(tail_digits) < 11:
        hits.append({"type": "digit_run_incomplete", "token": tail_digits + "(" + str(len(tail_digits)) + "位)", "weight": -0.30})
    if ORDINAL_RE.search(t) and not re.search(r"[。！？]$", t):
        hits.append({"type": "enumeration", "token": "列举序号", "weight": -0.15})
    return hits


def resolve_knobs(profile="normal", threshold=None, min_silence_ms=None, max_hold_ms=None):
    base = PROFILES.get(profile) or PROFILES["normal"]
    return {
        "threshold": _clamp(_num(threshold, base["threshold"]), 0, 1),
        "minSilenceMs": _clamp(_num(min_silence_ms, base["minSilenceMs"]), 0, 10000),
        "maxHoldMs": _clamp(_num(max_hold_ms, base["maxHoldMs"]), 100, 20000),
        "profile": profile if profile in PROFILES else "normal",
        "label": base["label"],
    }


def turn_decide(text, silence_ms=0, profile="normal", threshold=None, min_silence_ms=None, max_hold_ms=None):
    """三旋钮判停：静音不足→wait / 超时→commit / 收尾得分达阈→answer / 否则 wait。"""
    knobs = resolve_knobs(profile, threshold, min_silence_ms, max_hold_ms)
    silence = _clamp(_num(silence_ms, 0), 0, 60000)
    signals = detect_cn_signals(text)
    score = _clamp(0.5 + sum(s["weight"] for s in signals), 0, 1)
    if silence < knobs["minSilenceMs"]:
        decision, why = "wait", "静音不足最短阈值(" + str(int(knobs["minSilenceMs"])) + "ms)，先不抢话"
    elif silence >= knobs["maxHoldMs"]:
        decision, why = "commit", "已达最长等待(" + str(int(knobs["maxHoldMs"])) + "ms)，超时强制判停"
    elif score >= knobs["threshold"]:
        decision, why = "answer", "语义收尾得分(" + format(score, ".2f") + ")达阈值(" + str(knobs["threshold"]) + ")"
    else:
        decision, why = "wait", "语义未收尾得分(" + format(score, ".2f") + ")低于阈值，继续等"
    return {
        "ok": True, "decision": decision, "score": round(score, 3),
        "silence_ms": int(silence), "knobs": knobs, "signals": signals, "why": why,
    }


def barge_in_judge(text, assistant_speaking=True):
    """打断定性：真打断→cancel；附和→pause(2秒恢复)；短插话→保守暂停；长插话→cancel。"""
    u = (text or "").strip()
    lower = u.lower()
    if not assistant_speaking:
        return {"ok": True, "action": "none", "why": "助手未在播报，无打断场景", "resumeAfterMs": 0}
    for w in HARD_INTERRUPT:
        if w in u:
            return {"ok": True, "action": "cancel", "why": "命中明确打断/纠正词「" + w + "」→ 取消当前发言", "resumeAfterMs": 0}
    norm = re.sub(r"[。！!.,，]", "", lower)
    for w in BACKCHANNEL:
        wl = w.lower()
        if lower == wl or norm == wl:
            return {"ok": True, "action": "pause", "why": "命中附和声「" + w + "」→ 暂停而非取消（Krisp 实测 VAD-only 误报 66%）", "resumeAfterMs": 2000}
    if len(u) <= 6:
        return {"ok": True, "action": "pause", "why": "短插话未明确定性 → 保守暂停观察，2秒内无新转写则恢复", "resumeAfterMs": 2000}
    return {"ok": True, "action": "cancel", "why": "较长新语义插话 → 判为真打断，取消并截断对话史到用户已听到部分", "resumeAfterMs": 0}


def cn_turn_signal(text):
    """五类中文话轮信号：拒绝>打断>新话题>附和>提问>陈述（与线上 cn_turn_signal 同序）。"""
    text = text or ""
    if any(t in text for t in REFUSE_SIGNAL):
        signal = "结束"
    elif any(t in text for t in BARGE_SIGNAL):
        signal = "打断"
    elif any(t in text for t in NEWTOPIC_SIGNAL):
        signal = "新话题"
    elif any(t in text for t in AGREE_SIGNAL) and len(text) <= 8:
        signal = "附和"
    elif any(t in text for t in QUESTION_SIGNAL):
        signal = "提问"
    else:
        signal = "陈述"
    return {"signal": signal, "agent_should": SIGNAL_ADVANCE[signal]}


def _agent_should(verdict, final):
    if verdict == "BLOCKED":
        return "拒答：命中合规禁区，不要开口"
    if verdict == "STOP":
        return "立即停止：用户明确拒绝，道别挂断"
    return {
        "CANCEL_AND_LISTEN": "取消当前发言，先听用户说完",
        "PAUSE": "暂停约2秒别抢话；2秒无新转写则恢复",
        "answer": "接话回答（语义已收尾）",
        "commit": "超时强制判停并让位",
        "wait": "继续等，不要抢话",
    }.get(final, "继续观察")


def decide(text, silence_ms=0, assistant_speaking=False, profile="normal",
           threshold=None, min_silence_ms=None, max_hold_ms=None):
    """统一决策入口：合规闸 → 打断定性 → 判停 → 五类信号 → 人读动作。"""
    gate = compliance_gate(text)
    bard = barge_in_judge(text, assistant_speaking)
    td = turn_decide(text, silence_ms, profile, threshold, min_silence_ms, max_hold_ms)
    sig = cn_turn_signal(text)

    if gate["verdict"] in ("BLOCKED", "STOP"):
        final = "STOP" if gate["verdict"] == "STOP" else "REFUSE"
    else:
        act = bard["action"]
        if act == "cancel":
            final = "CANCEL_AND_LISTEN"
        elif act == "pause":
            final = "PAUSE"
        else:
            final = td["decision"].upper()

    return {
        "ok": True,
        "ts": datetime.now(timezone.utc).isoformat(),
        "text": text or "",
        "compliance": gate,
        "barge_in": bard,
        "turn": td,
        "cn_signal": sig,
        "final": final,
        "agent_should": _agent_should(gate["verdict"], final),
        "identity": AI_IDENTITY,
        "honesty": "纯中文规则+三旋钮+合规闸的确定性判定，非语义模型；置信来自规则命中，不作概率承诺，不替代合规审查。",
    }


# ---------------------------------------------------------------- 自检
SELFTEST = [
    # (kwargs, 期望 final 包含)
    ({"text": "嗯", "assistant_speaking": True}, "PAUSE"),
    ({"text": "不对，我说的是蓝色那个", "assistant_speaking": True}, "CANCEL_AND_LISTEN"),
    ({"text": "因为我想说的是这个方案", "silence_ms": 320}, "WAIT"),
    ({"text": "好的，谢谢", "silence_ms": 400}, "ANSWER"),
    ({"text": "我的卡号是 6222 02", "silence_ms": 400}, "WAIT"),
    ({"text": "不要打了", "silence_ms": 500}, "STOP"),
    ({"text": "这个怎么治疗", "silence_ms": 500}, "REFUSE"),
    ({"text": "我想预约明天下午", "silence_ms": 5000}, "COMMIT"),
    ({"text": "你好吗？", "silence_ms": 400, "assistant_speaking": False}, "ANSWER"),
]


def run_selftest():
    passed = 0
    for kwargs, expect in SELFTEST:
        r = decide(**kwargs)
        ok = expect in r["final"]
        passed += 1 if ok else 0
        print(("  ✅ " if ok else "  ❌ ") + str(kwargs) + " -> " + r["final"] + " (期望含 " + expect + ")")
    print("自检: " + str(passed) + "/" + str(len(SELFTEST)) + " 通过")
    return passed == len(SELFTEST)


# ---------------------------------------------------------------- HTTP 服务
class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/health", "/ping"):
            self._send(200, {"ok": True, "service": "A6 中文判停引擎", "version": "runtime-1.0",
                             "endpoints": ["POST /decide", "GET /health"], "identity": AI_IDENTITY})
        else:
            self._send(404, {"ok": False, "error": "not found"})

    def do_POST(self):
        if self.path != "/decide":
            self._send(404, {"ok": False, "error": "not found"})
            return
        try:
            n = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
        except Exception as e:
            self._send(400, {"ok": False, "error": "bad json: " + str(e)})
            return
        text = payload.get("text", "")
        if not isinstance(text, str) or not text.strip():
            self._send(400, {"ok": False, "error": "缺少 text 参数"})
            return
        r = decide(
            text=text,
            silence_ms=payload.get("silence_ms", 0),
            assistant_speaking=bool(payload.get("assistant_speaking", False)),
            profile=payload.get("profile", "normal"),
            threshold=payload.get("threshold"),
            min_silence_ms=payload.get("minSilenceMs"),
            max_hold_ms=payload.get("maxHoldMs"),
        )
        self._send(200, r)

    def log_message(self, fmt, *args):
        pass  # 静默，避免刷屏


def serve(port):
    srv = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print("A6 判停引擎 HTTP 已启动: http://0.0.0.0:" + str(port) + "/decide")
    print("测试: curl -X POST http://127.0.0.1:" + str(port) + "/decide -H 'Content-Type: application/json' -d '{\"text\":\"嗯\",\"assistant_speaking\":true}'")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")
        srv.shutdown()


# ---------------------------------------------------------------- CLI
def main():
    ap = argparse.ArgumentParser(description="A6 中文判停策略引擎（零依赖，拿来就跑）")
    ap.add_argument("text", nargs="?", help="要判定的一句话（不传则进入交互模式）")
    ap.add_argument("--silence", type=int, default=400, help="静音毫秒数，默认400（模拟说完停顿；不传时按标准档判停）")
    ap.add_argument("--speaking", action="store_true", help="助手当前是否在播报（影响打断判定）")
    ap.add_argument("--profile", default="normal", choices=list(PROFILES), help="场景档 fast/normal/patient")
    ap.add_argument("--threshold", type=float, default=None, help="自定义收尾阈值0-1")
    ap.add_argument("--json", "-j", action="store_true", help="输出完整JSON")
    ap.add_argument("--batch", help="批量：文本文件，每行一句")
    ap.add_argument("--serve", action="store_true", help="启动HTTP服务")
    ap.add_argument("--port", type=int, default=8099, help="HTTP端口，默认8099")
    ap.add_argument("--selftest", action="store_true", help="跑内置自检")
    args = ap.parse_args()

    if args.selftest:
        sys.exit(0 if run_selftest() else 1)
    if args.serve:
        serve(args.port)
        return
    if args.batch:
        with open(args.batch, encoding="utf-8") as f:
            lines = [ln.strip() for ln in f if ln.strip()]
        out = [decide(t, args.silence, args.speaking, args.profile, args.threshold) for t in lines]
        print(json.dumps({"count": len(out), "results": out}, ensure_ascii=False, indent=2))
        return
    if args.text is None:
        print("A6 判停引擎 · 交互模式（输入 q 退出）")
        while True:
            try:
                t = input("> ").strip()
            except EOFError:
                break
            if t.lower() in ("q", "quit", "exit"):
                break
            if not t:
                continue
            r = decide(t, args.silence, args.speaking, args.profile, args.threshold)
            print("  → " + r["final"] + " | " + r["agent_should"])
        return

    r = decide(args.text, args.silence, args.speaking, args.profile, args.threshold)
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print("判定: " + r["final"])
        print("动作: " + r["agent_should"])
        print("合规: " + r["compliance"]["verdict"] + " | 打断: " + r["barge_in"]["action"] +
              " | 判停: " + r["turn"]["decision"] + "(" + str(r["turn"]["score"]) + ")")
        print("信号: " + r["cn_signal"]["signal"])


if __name__ == "__main__":
    main()
