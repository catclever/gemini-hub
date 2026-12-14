---
id: sourcing_workspace_ui_and_dom_injection_010
title: 'Phase 1B: 实现淘货标准子页面、激活规则条、右侧二级打标与 1688 轻量 DOM 染色注入'
status: completed
priority: high
tags:
- sourcing
- ui
- dom-injection
- phase1
session: conversation://1e05ddcb-a5b8-43c1-9e44-1ade4adb6338
---

# Phase 1B: 实现淘货标准子页面、激活规则条、右侧二级打标与 1688 轻量 DOM 染色注入

## 任务目标与背景
落地 Phase 1 交互与前端注入（CurioApp + BrowserCaptureScript）：
1. 逛页工作台极简「激活规则组合条」：选当前大类（如精油/乐高）+ 自由勾选组合原子规则 + 显示当前页面标签级提示（厂标签、客观标签词、命中词/警示词、跨层约束汇总、价格异常汇总）+ 快捷给当前厂贴标签 + 入口切入「标准与规则管理」子页面。
2. 淘货工作台内嵌「标准与规则管理」子页面：默认与当前激活大类及激活规则联动筛选，支持一键切换「仅看当前激活 / 查看全部（含未激活与其他品类）」，支持增删改大类（含默认单位与偏贵倍率）、标的上下限/标签/命中词/警示词/排除词、客观标签词典与原子规则积木。
3. 右侧标签收集面板（BrowserWorkspaceView）二级打标升级：厂分组头展示并支持直接编辑一级 shop_marks 标签（不要求厂入库私藏店铺街），网页标签行展示二级页面标签级提示（客观标签词、警示/命中、价格异常摘要、手动标记）。
4. 默认轻量只读前端 DOM 视觉注入（零网络请求、只提示不隐藏）：
   - 1688 详情页：基于实时评估结果，对 SKU 按钮做 0 排版位移的 5 档价格等级描边/色点染色 + 单例悬停气泡（原价、折算算式、标准区间与厂级约束原因），配合 MutationObserver 适配展开全部与切 Tab。
   - 1688 搜索页 / 店铺列表页：MutationObserver 扫描商品卡片 offerId/shopId/标题向 Swift 查询永久标 + 7 天缓存 + 实时标题标签词，卡片右上角贴非破坏性角标并轻微降噪（不隐藏）。
依赖 Task sourcing_core_schema_evaluator_sync。参考知识库：kb/sourcing_standards_and_injection.md、kb/architecture_and_storage.md、kb/playbook.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：`dev` 子代理于本地 SwiftPM 沙盒运行 `swift build`（`Build complete! (6.94s)`，Swift 6 严格并发 0 errors / 0 warnings）与 `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" swift test --disable-sandbox ...`，实测 **57 / 57 tests passed**（7 suites，0.195s，0 failures），其中新增 `SourcingDOMInjectionTests` **5 / 5 passed**（覆盖 `JavaScriptCore` 语法检验、恶意转义安全、零网络请求、零隐藏元素、5 档价格染色/Tooltip/`MutationObserver` 及 `SourcingShopKeyMatcher` 跨键桥接）。
- **交付与环境流向**：变更位于本地 `/Users/kael/Projects/Curio` 工作区（`Sources/CurioCore/Browser/SourcingDOMInjectionScript.swift`、`Sources/CurioApp/`、`Tests/CurioCoreTests/SourcingDOMInjectionTests.swift`），待 Release 打包 `dist/Curio.app` 后交由用户实机验机。

- **Release 打包与验签**：`bash scripts/build_app.sh` 构建通过（`53.64s`），产物 `/Users/kael/Projects/Curio/dist/Curio.app` 经 `codesign --verify --verbose=2` 通过（`valid on disk`、`satisfies its Designated Requirement`），`codesign -d --entitlements -` 与 `plutil -p` 确认 Non-App-Sandbox 且 `CFBundleIdentifier = dev.local.curio`。待用户实机验机确认后提交 Git 并收尾。

- **最终交付提交**：已合入 `main` 分支，Commit SHA `465de06`（`feat(sourcing): implement cross-domain sourcing standards, 1688 SKU DOM injection, and bottom status bar`），用户确认收尾。
