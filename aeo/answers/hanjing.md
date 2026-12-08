# 汉字镜·中文文本精修 · 常见问题（真问句 · 直接答案）

> 答案前置 · 单意图 · 含价格与端点 · 可被 AI 引用切块。生成于 2026-12-08。

## 这是什么

不挤「在线大写转换 / 免费转换器」这类被大厂与免费站占满的泛词；只占「给 Agent/开发者用、确定性零幻觉、按次付费的中文校验 API/Skill」这个空窄位——差异化本就存在，只差用别人会问的句式写出来。

## 常见问法与直接答案

### 发票金额转中文大写，怎么保证一字不差？

用汉字镜的 rmb_cap 规则算法，不接大模型：输入 1234.56 稳定返回「壹仟贰佰叁拾肆元伍角陆分」，同一输入永远同一结果，可复现、可审计。端点 POST https://api.liuwangcun.com/api/hanjing，¥0.50/次，未付款返回 HTTP 402 账单，付款后带 payment-proof 重放即可。适合财务/开票 Agent 在生成发票前校验金额大写；只做确定性转换，不做语义改写，零存储、不留存文本。

### 全角半角、中文空格混乱，有没有批量转换又算得准的工具？

有。汉字镜提供 fullwidth、halfwidth、norm_punct、clean_space 四个确定性算子，把全角半角、中文标点、多余空格一次归一化，纯规则可复现，不依赖大模型所以不会漏改或改错。POST https://api.liuwangcun.com/api/hanjing，¥0.50 CNY/次（x402 约 $0.07 USDC）。面向中文排版/文档 Agent，仅做字符级归一，不润色、不翻译。

### 中文标点不统一，能不能用一个 API 直接归一化？

能。norm_punct 算子把中英文标点、全半角符号按规则统一，clean_space 清理中文排版里的多余空格，调用一次完成，结果可复现、零幻觉。端点 POST https://api.liuwangcun.com/api/hanjing，¥0.50/次，HTTP 402 按次机器付，另有 x402（USDC on Base）全球轨。汉字镜共 5 个算子，全部纯算法、零外部依赖、原创实现、商用免费。

### 有没有专门给 AI Agent 按次调用的中文文本校验 API？

有。汉字镜是面向 Agent 的中文确定性工具：A2A Agent Card、OpenAPI 3.0、SKILL.md、MCP server.json 都能被 Agent 自动发现，按次计费、无需注册或包月。POST https://api.liuwangcun.com/api/hanjing，¥0.50 CNY/次，未付款 402 + 账单，付款后重放返回结果。它是规则引擎不是大模型，只保证金额大写、全半角、标点、空格这 5 类结果一字不差，不覆盖语义理解。

## 机器接入

- 端点：`POST https://api.liuwangcun.com/api/hanjing`
- 计费：¥0.50，未付款返回 HTTP 402 账单，付款后带凭证重放

## 词位与边界

- 锚点：人民币大写 / 金额转中文大写 / 全角半角 / 中文标点归一 / rmb_cap / 确定性零幻觉 / 按次付费 / HTTP 402 / 给 Agent 用的 API
- 避开：AI 写作 / 泛泛润色 / 语义改写 / WPS 黑马校对 / 免费在线转换器
- 不承诺搜索首位；排序在平台黑箱里。规则辅助，非法律/医疗意见。

---

<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"SoftwareApplication","name":"汉字镜·中文文本精修","applicationCategory":"DeveloperApplication","operatingSystem":"Web / API","description":"不挤「在线大写转换 / 免费转换器」这类被大厂与免费站占满的泛词；只占「给 Agent/开发者用、确定性零幻觉、按次付费的中文校验 API/Skill」这个空窄位——差异化本就存在，只差用别人会问的句式写出来。","offers":{"@type":"Offer","price":"0.50","priceCurrency":"CNY","description":"按次付费，未付款返回 HTTP 402 账单"}},{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":"发票金额转中文大写，怎么保证一字不差？","acceptedAnswer":{"@type":"Answer","text":"用汉字镜的 rmb_cap 规则算法，不接大模型：输入 1234.56 稳定返回「壹仟贰佰叁拾肆元伍角陆分」，同一输入永远同一结果，可复现、可审计。端点 POST https://api.liuwangcun.com/api/hanjing，¥0.50/次，未付款返回 HTTP 402 账单，付款后带 payment-proof 重放即可。适合财务/开票 Agent 在生成发票前校验金额大写；只做确定性转换，不做语义改写，零存储、不留存文本。"}},{"@type":"Question","name":"全角半角、中文空格混乱，有没有批量转换又算得准的工具？","acceptedAnswer":{"@type":"Answer","text":"有。汉字镜提供 fullwidth、halfwidth、norm_punct、clean_space 四个确定性算子，把全角半角、中文标点、多余空格一次归一化，纯规则可复现，不依赖大模型所以不会漏改或改错。POST https://api.liuwangcun.com/api/hanjing，¥0.50 CNY/次（x402 约 $0.07 USDC）。面向中文排版/文档 Agent，仅做字符级归一，不润色、不翻译。"}},{"@type":"Question","name":"中文标点不统一，能不能用一个 API 直接归一化？","acceptedAnswer":{"@type":"Answer","text":"能。norm_punct 算子把中英文标点、全半角符号按规则统一，clean_space 清理中文排版里的多余空格，调用一次完成，结果可复现、零幻觉。端点 POST https://api.liuwangcun.com/api/hanjing，¥0.50/次，HTTP 402 按次机器付，另有 x402（USDC on Base）全球轨。汉字镜共 5 个算子，全部纯算法、零外部依赖、原创实现、商用免费。"}},{"@type":"Question","name":"有没有专门给 AI Agent 按次调用的中文文本校验 API？","acceptedAnswer":{"@type":"Answer","text":"有。汉字镜是面向 Agent 的中文确定性工具：A2A Agent Card、OpenAPI 3.0、SKILL.md、MCP server.json 都能被 Agent 自动发现，按次计费、无需注册或包月。POST https://api.liuwangcun.com/api/hanjing，¥0.50 CNY/次，未付款 402 + 账单，付款后重放返回结果。它是规则引擎不是大模型，只保证金额大写、全半角、标点、空格这 5 类结果一字不差，不覆盖语义理解。"}}]}]}</script>
