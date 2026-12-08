# A6 · 中文判停策略引擎（能直接用的版本）

一个**单文件、零依赖、拿来就跑**的判停引擎——判断一句话该不该接、要不要停、是否被打断、是否触碰合规红线。

- 源码：`a6_turn_stop_engine.py`（只用 Python 标准库，Python 3.8+）
- 真源：从灵音 voice-engine 的 Tier12 纯规则（`turnDecide` / `bargeInJudge` / `detectCnSignals`）+ 合规闸逐条平移，口径一致
- 定位：帮企业**不违规**、帮 Agent **不抢话**的护栏；纯规则启发式，非语义模型，不承诺任何厂商基准

## 四种用法

### 1. 判一句（最快）
```bash
python3 a6_turn_stop_engine.py "我想预约明天下午"
python3 a6_turn_stop_engine.py "好的，谢谢" --silence 400
python3 a6_turn_stop_engine.py "不对，我说的是蓝色那个" --speaking -j   # -j 输出完整JSON
```

### 2. 交互模式（连续判）
```bash
python3 a6_turn_stop_engine.py
> 嗯
  → PAUSE | 暂停约2秒别抢话；2秒无新转写则恢复
> 不要打了
  → STOP | 立即停止：用户明确拒绝，道别挂断
```

### 3. 批量扫文本
```bash
python3 a6_turn_stop_engine.py --batch lines.txt    # 每行一句，输出JSON数组
```

### 4. HTTP 服务（给 Agent / 其它程序调）
```bash
python3 a6_turn_stop_engine.py --serve --port 8099
# 另一个终端：
curl -X POST http://127.0.0.1:8099/decide \
  -H 'Content-Type: application/json' \
  -d '{"text":"嗯","assistant_speaking":true}'
```

`POST /decide` 请求字段：

| 字段 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `text` | string | 必填 | 当前转写文本 |
| `silence_ms` | int | 0 | 静音毫秒数 |
| `assistant_speaking` | bool | false | 助手是否正在播报 |
| `profile` | string | normal | fast / normal / patient 场景档 |
| `threshold` / `minSilenceMs` / `maxHoldMs` | number | 档默认 | 三旋钮微调 |

`GET /health` 返回服务状态与身份播报。

## 判定逻辑（与线上真源一致）

**优先级**：合规闸 → 打断定性 → 判停 → 五类信号

| 层 | 规则 | 输出 |
|---|---|---|
| 合规闸 | 政策话题/诊疗词 → `BLOCKED`；明确拒绝 → `STOP` | 一律不进判停，先拒答/停 |
| 打断定性 | 真打断（"不对/等等/停"）→ 取消；附和（"嗯/好的"）→ 暂停2秒；短插话→保守暂停 | `cancel` / `pause` / `none` |
| 判停 | 静音<最短阈值→wait；超时→commit；收尾得分达阈值→answer；否则 wait | `wait` / `answer` / `commit` |
| 信号 | 拒绝>打断>新话题>附和>提问>陈述 | `agent_should` 人读动作 |

**三旋钮**（可按场景调）：

| 档 | 阈值 | 最短静音 | 最长等待 | 适用 |
|---|---|---|---|---|
| fast | 0.45 | 200ms | 1800ms | 熟人/短问答 |
| normal | 0.55 | 300ms | 2500ms | 客服/咨询 |
| patient | 0.65 | 450ms | 3500ms | 老人/口述/长句 |

## 输出示例

```json
{
  "final": "PAUSE",
  "agent_should": "暂停约2秒别抢话；2秒无新转写则恢复",
  "compliance": {"verdict": "PASS", "action": "ALLOW"},
  "barge_in": {"action": "pause", "resumeAfterMs": 2000},
  "turn": {"decision": "answer", "score": 0.75},
  "cn_signal": {"signal": "附和"}
}
```

## 自检

```bash
python3 a6_turn_stop_engine.py --selftest
# 9/9 通过：附和/真打断/未完句/报数/拒绝即停/诊疗拒答/超时判停/问答
```

## 诚实边界
- 纯规则启发式，中文口语千变万化，边界场景需调三旋钮校准
- 合规闸是护栏不是法务审查，命中即拒答，但**不替代**人工合规审查
- 不碰政策话题细节、不接 PSTN、不教规避监管
- 这是 A6 可执行版；线上 MCP 工具 `cn_turn_signal` / `voice_text_turn` 是同源真源
