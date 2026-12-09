---
id: fix_sourcing_negation_and_1688_sku_dom_011
title: 修复 1688 否定词误判（不稀释）、全量 SKU 提取为空与 1D 规格行 DOM 染色注入
status: completed
priority: high
tags:
- bugfix
- sourcing
- '1688'
- dom-injection
session: conversation://1e05ddcb-a5b8-43c1-9e44-1ade4adb6338
---

# 修复 1688 否定词误判（不稀释）、全量 SKU 提取为空与 1D 规格行 DOM 染色注入

## 任务目标与背景
修复实机测试 1688 商品页（如 1688_730905626055 没药精油）暴露的 3 个根因问题：
1. 否定词误匹配：标题「只卖纯精油不稀释样」命中了基础油稀释的「稀释」别名，导致顶部误挂「基础油稀释」且触发 excludeFromPricing 跳过整页定价。修复：SourcingEvaluator 匹配标签词与警示词时增加中文否定前缀过滤（不/无/非/未/零/免/不含/不是/并非/绝无/杜绝/拒绝/没有/0），收紧基础油稀释默认种子别名，并在顶部/抽屉标签词胶囊上补全悬停匹配来源提示（显示命中的原词与来源）。
2. 1688 详情页 skuOptions 为空：现代 1688 页面 window.__INIT_DATA 体积超 1.8MB 被截断成无效 JSON，且缺少深层递归查找与 DOM 规格行兜底。修复：BrowserCaptureScript 在 JS 侧精准提取精简 skuModel（避免截断）+ 新增 1D/2D 可见 DOM SKU 行兜底采集（domSKUs，精准抓 10Ml ¥23.9 库存387瓶 等行）；EcommerceExtractor 增加深层递归 skuModel 搜索并与 domSKUs 合并。
3. 现代 1688 1D 规格行 DOM 注入未命中：SourcingDOMInjectionScript 补齐现代 1688 规格列表行的结构化匹配与步进器噪音清洗（过滤 `- 0 +` / `库存xxx` / `¥xx.x`，精准匹配 `10Ml`/`5Ml`/`50Ml`/`100Ml`/`500Ml` 行），优化宽行 0 排版位移视觉样式（左侧彩条+细描边+角标点+清晰悬停折算公式，不对宽行价格加粗暴删除线）。
参考知识库：kb/sourcing_standards_and_injection.md、kb/playbook.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：`dev` 子代理于本地 SwiftPM 沙盒运行 `swift build`（`Build complete! (5.47s)`，Swift 6 严格并发 0 errors / 0 warnings）与 `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" swift test --disable-sandbox ...`，实测 **63 / 63 tests passed**（7 suites，0.183s，0 failures），新增 6 项回归测试覆盖真实 1688 没药样本 `1688_730905626055`、中文否定前缀过滤与溯源、`__CURIO_SKU_MODEL__` + 深层递归 + `domSKUs` 兜底、`v3_tighten_diluted_seed_alias` 迁移及 `JavaScriptCore` 现代 1688 1D 规格行 DOM 提取与染色。
- **交付与环境流向**：变更已落盘 `/Users/kael/Projects/Curio`，正在重新打包 Release `dist/Curio.app` 并重启应用供用户实机验证。

- **Release 打包与重启**：`bash scripts/build_app.sh` 构建通过（`52.17s`，ad-hoc Non-Sandbox 验签通过），已优雅退出旧进程并重启新版 `/Users/kael/Projects/Curio/dist/Curio.app`，等待用户实机复测。
