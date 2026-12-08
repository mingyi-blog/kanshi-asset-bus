# 招聘JD风险点检测 · 常见问题（真问句 · 直接答案）

> 答案前置 · 单意图 · 含价格与端点 · 可被 AI 引用切块。生成于 2026-12-08。

## 这是什么

「劳动仲裁」「就业维权指引」贴监管与政策语境，不碰；只占「HR 发布招聘启事前、给 Agent 用、按次付费的确定性合规初筛」这个窄位。

## 常见问法与直接答案

### 招聘 JD 发布前，怎么筛查性别、年龄、地域歧视表述？

用招聘 JD 风险点检测，把职位描述正文 POST 给 https://api.liuwangcun.com/api/jd-risk，规则引擎会标出 10 类风险（性别/年龄/地域歧视、薪资模糊、试用期超 6 个月、不缴社保、押金培训费等）并给出等级与证据。¥2.00/次，未付款 HTTP 402 账单，付款后带 payment-proof 重放。确定性、零幻觉、零存储；属规则辅助，非法律意见、不判定违法、不留存 JD 正文。

### 试用期写超过 6 个月、不缴社保，能不能自动挑出来？

能。招聘 JD 风险点检测的 10 类规则包含试用期超 6 个月、不缴社保、996 违规工时、竞业限制过宽、虚假承诺等，POST https://api.liuwangcun.com/api/jd-risk 一次返回风险清单与建议。¥2.00 CNY/次（x402 约 $0.28 USDC），HTTP 402 按次机器付、付款后重放。面向 HR/招聘与合规自检 Agent 做发布前初筛；规则辅助、非法律意见、不判定违法、零存储。

### 有没有给 HR Agent 按次付费的招聘启事合规预检工具？

有。招聘 JD 风险点检测面向 Agent：A2A Agent Card、OpenAPI 3.0、SKILL.md、MCP server.json 可被自动发现，按次计费无需包月。POST https://api.liuwangcun.com/api/jd-risk，¥2.00/次，未付款 402 + 账单，付款后带凭证重放。10 类风险确定性匹配、结果可复现、零存储、原创规则；仅作规则辅助，不出具法律意见、不判定违法、不留存 JD 正文。

## 机器接入

- 端点：`POST https://api.liuwangcun.com/api/jd-risk`
- 计费：¥2.00，未付款返回 HTTP 402 账单，付款后带凭证重放

## 词位与边界

- 锚点：就业歧视 / 发布前筛查 / 性别/年龄/地域歧视 / 试用期超 6 个月 / 不缴社保 / 10 类风险点 / 确定性规则 / 按次付费 / 招聘 JD 预检
- 避开：劳动仲裁 / 就业维权 / 劳动法政策解读 / 免费简历模板 / 违法认定 / 律师意见
- 不承诺搜索首位；排序在平台黑箱里。规则辅助，非法律/医疗意见。

---

<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"SoftwareApplication","name":"招聘JD风险点检测","applicationCategory":"DeveloperApplication","operatingSystem":"Web / API","description":"「劳动仲裁」「就业维权指引」贴监管与政策语境，不碰；只占「HR 发布招聘启事前、给 Agent 用、按次付费的确定性合规初筛」这个窄位。","offers":{"@type":"Offer","price":"2.00","priceCurrency":"CNY","description":"按次付费，未付款返回 HTTP 402 账单"}},{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":"招聘 JD 发布前，怎么筛查性别、年龄、地域歧视表述？","acceptedAnswer":{"@type":"Answer","text":"用招聘 JD 风险点检测，把职位描述正文 POST 给 https://api.liuwangcun.com/api/jd-risk，规则引擎会标出 10 类风险（性别/年龄/地域歧视、薪资模糊、试用期超 6 个月、不缴社保、押金培训费等）并给出等级与证据。¥2.00/次，未付款 HTTP 402 账单，付款后带 payment-proof 重放。确定性、零幻觉、零存储；属规则辅助，非法律意见、不判定违法、不留存 JD 正文。"}},{"@type":"Question","name":"试用期写超过 6 个月、不缴社保，能不能自动挑出来？","acceptedAnswer":{"@type":"Answer","text":"能。招聘 JD 风险点检测的 10 类规则包含试用期超 6 个月、不缴社保、996 违规工时、竞业限制过宽、虚假承诺等，POST https://api.liuwangcun.com/api/jd-risk 一次返回风险清单与建议。¥2.00 CNY/次（x402 约 $0.28 USDC），HTTP 402 按次机器付、付款后重放。面向 HR/招聘与合规自检 Agent 做发布前初筛；规则辅助、非法律意见、不判定违法、零存储。"}},{"@type":"Question","name":"有没有给 HR Agent 按次付费的招聘启事合规预检工具？","acceptedAnswer":{"@type":"Answer","text":"有。招聘 JD 风险点检测面向 Agent：A2A Agent Card、OpenAPI 3.0、SKILL.md、MCP server.json 可被自动发现，按次计费无需包月。POST https://api.liuwangcun.com/api/jd-risk，¥2.00/次，未付款 402 + 账单，付款后带凭证重放。10 类风险确定性匹配、结果可复现、零存储、原创规则；仅作规则辅助，不出具法律意见、不判定违法、不留存 JD 正文。"}}]}]}</script>
