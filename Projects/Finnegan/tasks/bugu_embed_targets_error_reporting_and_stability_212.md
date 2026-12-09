---
id: bugu_embed_targets_error_reporting_and_stability_212
title: 修复 Bugu 打包靶标缺失、Enter 冒泡双发、静默错误与 Ambient 竞态
status: completed
priority: high
tags:
- bugu
- reliability
- frontend
- backend
session: conversation://6dd5cbca-2ed3-46bf-a3a8-1ec9f498f58f
---

# 修复 Bugu 打包靶标缺失、Enter 冒泡双发、静默错误与 Ambient 竞态

## 任务目标与背景
修复 Bugu 模块运行时靶标加载、前端回车冒泡双发、静默错误上报、LLM 容错与 Ambient 预酿竞态（范围 A：1 + 3 + 4 + 5三小点 + 6；保持 2 RequireKeywords 逻辑不动）：

1. **内嵌靶标矩阵与多语言词典 (Item 1)**:
   - 在 `modules/bugu` 中使用 `//go:embed radar_targets.yml tags_i18n.json` 提供零 CWD 依赖兜底；保留磁盘路径优先（含 `.app/Contents/Resources/` 与 `<home>/.finnegan/`），并将自动补全的 `tags_i18n.json` 写回可写的 `<home>/.finnegan/` 目录。
2. **修复 OmniBar Enter 冒泡跳步/双发 (Item 3)**:
   - `frontend/src/components/OmniBar.svelte` 中 `commandSelectMode` 与 `commandParamMode` 的 Enter/Tab 分支补充 `e.stopPropagation()`，且 `App.svelte` 的 `handleWindowKeydown` 检查 `!e.defaultPrevented`，防止选卡直发与同卡双并发。
3. **打通后端错误事件与早退完成保障 (Item 4)**:
   - `modules/bugu/module.go` 与 `radar.go` 支持 `cardId`/`card.id` 参数解析、早退分支补发完成事件，并通过 `HostAPI.EmitEvent("babel:session_error", ...)` 上报路由/SearxNG/配置错误；`App.svelte` 监听并通过 `omniBarRef.showToast` 展示且收尾雷达状态。
4. **LLM 客户端与 Key 兜底加固 (Item 5 三小点)**:
   - `BuguModule.Init` 仅在空 Provider 或 `gemini` 时才读取 `GEMINI_API_KEY` 环境变量；`core/llm/client.go` 的 `callGemini` 补默认 90s 超时；`CleanJSONText` / `ParseSearchPlanJSON` 增强从多余文本中提取 JSON 对象的容错。
5. **事件去重与 Ambient 取消透传 (Item 6)**:
   - `App.svelte` 与 `babelSession.ts` 去重 `babel:*` / `bugu:*` 双订阅；`ExecuteRadarCtx(ctx, ...)` 响应 `ctx` 取消（取消时不发完成/卡片事件）；`core/ambient/manager.go` 中 `TryCaptureBrewComplete("")` 拒绝空 `cardID` 误拦截。

参考 KB：`kb/bugu_module.md`, `kb/module_command_protocol.md`, `kb/ambient_rhythm_and_prebrew.md`, `kb/architecture_modules.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证
- **Go 耦合与后端单测（PVE `dev` 实测）**：
  - `go list -f '{{.ImportPath}}: {{.Deps}}' ./core/... | grep -i "Finnegan/modules"`：零核心到模块反向耦合。
  - `go test -count=1 ./core/llm/... ./core/ambient/... ./modules/bugu/... .`：全部通过（`Finnegan/core/llm` 0.021s、`Finnegan/core/ambient` 0.011s、`Finnegan/modules/bugu` 0.302s、`Finnegan/modules/bugu/api` 0.124s、`Finnegan/modules/bugu/config` 0.004s、`Finnegan/modules/bugu/fetcher` 0.004s、`Finnegan/modules/bugu/llm` 0.013s、`Finnegan` 50.169s；注：`TestGenerateCompletion_LiveDeepSeek` 在未设置 `LIVE_DEEPSEEK_TEST=1` 时按既有基线跳过）。
- **前端单测、类型检查与生产构建（PVE 终态实测）**：
  - `cd /root/Projects/Finnegan/frontend && npm test`：`328/328` passed across `91` suites（`0` failed，`1777ms`）。
  - `cd /root/Projects/Finnegan/frontend && npm run check`：本次修改的 `App.svelte`、`OmniBar.svelte`、`babelSession.ts`、`babelSession.test.ts` 均 `0 errors`、`0 new warnings`（仓库基线仍保留 40 处既有 `.ts` 后缀导入及无关组件报错）。
  - `cd /root/Projects/Finnegan/frontend && npm run build`：`vite build` 成功（116 modules transformed，产出 `dist/`）。
- **人工审查补充修复**：主代理审查代码时补充修复了 `frontend/src/App.svelte` 中重复发起 `/bugu` 或 `/bsky` 会话时未调用 `babelController.reset()` 导致沿用上次 `isBackendFinished`/`stagedCount`/`seenCardIds` 及同步抛出未清理信标的问题，并重新通过前端单测与构建验证。

### 2. 交付与环境流向
- 改动已通过 Mutagen（`mutagen sync flush Finnegan`）双向同步至 Mac 工作区 `/Users/kael/Projects/Finnegan` 与 PVE `/root/Projects/Finnegan`（当前保留在 PVE 工作区未提交，待用户验收及确认是否重新打包 macOS `Finnegan.app`）。

- **用户验收结果**：已通过新增错误提示定位并确认 `deepseek_workbuddy` (`172.16.51.7:48787`) 端口连接拒绝问题，用户确认通过并指示结项（工作区改动已同步至 Mac `/Users/kael/Projects/Finnegan` 与 PVE `/root/Projects/Finnegan`，随现有未提交开发树保留）。
