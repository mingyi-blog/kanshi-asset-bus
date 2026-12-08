# 发票风险点检测 · 常见问题（真问句 · 直接答案）

> 答案前置 · 单意图 · 含价格与端点 · 可被 AI 引用切块。生成于 2026-12-08。

## 这是什么

「发票真伪查验」「涉税政策解读」属官方/监管语境，不碰；只占「报销/开票前、给财税 Agent 用、按次付费的确定性发票风险预检」这个窄位。

## 常见问法与直接答案

### 发票抬头、税号错配，报销前怎么自动查出来？

用发票风险点检测，把发票/报销/付款条款正文 POST 给 https://api.liuwangcun.com/api/invoice-risk，规则引擎会标出 8 类风险点（抬头税号缺失、发票类型错配、税率异常、备注要求缺失等）并给出等级与证据。¥2.00/次，未付款返回 HTTP 402 账单，付款后带 payment-proof 重放。纯确定性、结果可复现、零存储不留存发票信息；属规则辅助，非税务或法律意见，不判定违法。

### 重复报销、个人账户收款这类问题，能不能提前扫一遍？

能。发票风险点检测的 8 类规则里包含重复报销信号、个人或第三方账户收款、代开虚开倾向、不开发票等，POST https://api.liuwangcun.com/api/invoice-risk 一次即可拿到风险清单与建议。¥2.00 CNY/次（x402 约 $0.28 USDC），HTTP 402 按次机器付、付款后重放。面向财税/报销审核/采购对账 Agent 做事前初筛；规则辅助、非税务意见、不判定违法、零存储。

### 有没有给财税 Agent 按次调用的发票风险检测 API？

有。发票风险点检测面向 Agent：A2A Agent Card、OpenAPI 3.0、SKILL.md、MCP server.json 可被自动发现，按次计费无需包月。POST https://api.liuwangcun.com/api/invoice-risk，¥2.00/次，未付款 402 + 账单，付款后带凭证重放返回结果。8 类风险点确定性匹配、零幻觉、零存储、原创规则；仅作规则辅助，不出具税务/法律意见，不判定违法，不留存发票信息。

## 机器接入

- 端点：`POST https://api.liuwangcun.com/api/invoice-risk`
- 计费：¥2.00，未付款返回 HTTP 402 账单，付款后带凭证重放

## 词位与边界

- 锚点：抬头税号错配 / 重复报销 / 个人账户收款 / 税率异常 / 8 类风险点 / 报销预检 / 确定性规则 / 按次付费 / 发票风险检测 API
- 避开：虚开发票举报 / 发票真伪查验 / 涉税政策解读 / 免费验票平台 / 违法认定 / 税务稽查
- 不承诺搜索首位；排序在平台黑箱里。规则辅助，非法律/医疗意见。

---

<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"SoftwareApplication","name":"发票风险点检测","applicationCategory":"DeveloperApplication","operatingSystem":"Web / API","description":"「发票真伪查验」「涉税政策解读」属官方/监管语境，不碰；只占「报销/开票前、给财税 Agent 用、按次付费的确定性发票风险预检」这个窄位。","offers":{"@type":"Offer","price":"2.00","priceCurrency":"CNY","description":"按次付费，未付款返回 HTTP 402 账单"}},{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":"发票抬头、税号错配，报销前怎么自动查出来？","acceptedAnswer":{"@type":"Answer","text":"用发票风险点检测，把发票/报销/付款条款正文 POST 给 https://api.liuwangcun.com/api/invoice-risk，规则引擎会标出 8 类风险点（抬头税号缺失、发票类型错配、税率异常、备注要求缺失等）并给出等级与证据。¥2.00/次，未付款返回 HTTP 402 账单，付款后带 payment-proof 重放。纯确定性、结果可复现、零存储不留存发票信息；属规则辅助，非税务或法律意见，不判定违法。"}},{"@type":"Question","name":"重复报销、个人账户收款这类问题，能不能提前扫一遍？","acceptedAnswer":{"@type":"Answer","text":"能。发票风险点检测的 8 类规则里包含重复报销信号、个人或第三方账户收款、代开虚开倾向、不开发票等，POST https://api.liuwangcun.com/api/invoice-risk 一次即可拿到风险清单与建议。¥2.00 CNY/次（x402 约 $0.28 USDC），HTTP 402 按次机器付、付款后重放。面向财税/报销审核/采购对账 Agent 做事前初筛；规则辅助、非税务意见、不判定违法、零存储。"}},{"@type":"Question","name":"有没有给财税 Agent 按次调用的发票风险检测 API？","acceptedAnswer":{"@type":"Answer","text":"有。发票风险点检测面向 Agent：A2A Agent Card、OpenAPI 3.0、SKILL.md、MCP server.json 可被自动发现，按次计费无需包月。POST https://api.liuwangcun.com/api/invoice-risk，¥2.00/次，未付款 402 + 账单，付款后带凭证重放返回结果。8 类风险点确定性匹配、零幻觉、零存储、原创规则；仅作规则辅助，不出具税务/法律意见，不判定违法，不留存发票信息。"}}]}]}</script>
