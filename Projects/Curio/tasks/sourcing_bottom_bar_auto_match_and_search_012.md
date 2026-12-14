---
id: sourcing_bottom_bar_auto_match_and_search_012
title: 工作台条移至底部、移除激活逻辑改为全库自动匹配、标准页改为搜索优先+可选分组
status: completed
priority: high
tags:
- sourcing
- ux
- auto-match
- search
session: conversation://1e05ddcb-a5b8-43c1-9e44-1ade4adb6338
---

# 工作台条移至底部、移除激活逻辑改为全库自动匹配、标准页改为搜索优先+可选分组

## 任务目标与背景
按用户实测反馈极简化淘货工作台与标准页交互：
1. 工作台状态条移至底部（BrowserWorkspaceView）：将原顶部规则条移到网页视图底部，去掉大类切换器和手动激活规则胶囊，仅展示当前页面的实时命中结果（+厂标/厂标签、客观标签词、命中词/警示词、跨层约束、5档价格统计点）与「淘货标准」入口。
2. 取消“手动激活大类”前置逻辑，改为全库按页面内容自动匹配（SourcingEvaluator + CurioAppState+Sourcing）：新增 evaluateOfferAcrossDomains / evaluateListCardAcrossDomains，跨全库所有分组自动匹配标的、标签词与已启用规则（<1~3ms 纯内存计算）；每个命中的标的自动继承其所属分组的默认计价单位与偏贵倍率，多标签页逛不同品类（精油/乐高等）同时自动生效互不串扰。
3. 「淘货标准」子页面改为「搜索优先 + 可选分组查看」（SourcingStandardsView）：移除「仅看当前激活 / 全部」激活切换，改为顶部全局搜索框（跨名称/别名/标签/命中词/警示词/排除词/标签词/规则名实时过滤）+ 可选分组胶囊（默认「全部」不分组平铺展示，点选具体分组如「精油」「乐高」仅用于便捷归类查看）。
参考知识库：kb/sourcing_standards_and_injection.md、kb/playbook.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：`dev` 子代理于本地 SwiftPM 沙盒运行 `swift build`（`Build complete! (8.29s)`，Swift 6 严格并发 0 errors / 0 warnings）与 `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" swift test --disable-sandbox ...`，实测 **65 / 65 tests passed**（7 suites，0.207s，0 failures），新增多品类自动匹配回归（精油 + 乐高 + 无关内存条互不串扰）与 300 标的 × 20 SKU 性能测试（远低于 50ms）。
- **交付与环境流向**：变更位于 `/Users/kael/Projects/Curio`，正在打包 Release `dist/Curio.app` 并重启应用供用户验机。

- **Release 打包与重启**：`bash scripts/build_app.sh` 构建通过（`58.38s`，Non-Sandbox ad-hoc 验签通过），已优雅退出旧进程并重启新版 `/Users/kael/Projects/Curio/dist/Curio.app`。

- **最终交付提交**：已合入 `main` 分支，Commit SHA `465de06`（`feat(sourcing): implement cross-domain sourcing standards, 1688 SKU DOM injection, and bottom status bar`），用户确认收尾。
