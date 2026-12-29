---
id: fix_bugu_search_repulsion_and_keyword_sync_237
title: 修复触发 bugu 时搜索排斥挤走新卡及关键词同步断链导致候选列表不可见
status: completed
priority: high
tags:
- bugfix
- omnibar
- bugu
- search
- keywords
session: conversation://236a5cd6-53dc-4ca7-922f-db50aa9ca654
---

# 修复触发 bugu 时搜索排斥挤走新卡及关键词同步断链导致候选列表不可见

## 任务目标与背景
修复新写卡片后触发 /bugu 时的两个联动交互 Bug：
1. 搜索排斥与命令态互斥：
   - 进入命令选择态 (`/`)、进入命令参数态 (`selectCommand`，含裸词 `bugu` + Space)、以及 `Cmd+Enter` 提交新卡时，无条件清除挂起的 `searchDebounceTimer` 并回滚未固化的 `searchSession`（将舞台无缝还原到 `stashedCards`，新卡回到前景）。
   - 输入精确裸命令触发词（如 `bugu`、`bsky`、`agora`）时抑制自由搜索触发（避免尚未按空格前舞台被排斥闪屏），同时保留未触发命令前的临时自由搜索预览（不固化）。
   - 修复 `stageDecay.ts` 中 `ensureCardStagedInViewport` Case 1 未检查 `isFadingOut` / 深景 `z` 的缺陷，确保选中卡片必拉回前景。
2. 新卡关键词异步同步断链与候选列表“提词中…”提示：
   - 保持 `RequireKeywords: true` 严格门禁（无关键词前不可选中触发 `/bugu`）。
   - 全链路修复关键词实时同步：前端监听后端 `keywords:extracted` 事件并同步合并至 `cards`、`memoryPool`、`localVaultPool` 及 `searchSession.stashedCards`；同步修复 `applyCardUpdate` 漏更 `stashedCards`；消除 watcher `EventFileCreated` vs `EventFileModified` 竞态导致漏发 `card:updated` 的死锁；`commandParamMode` 打开期间随 `cards`/`localVaultPool` 变化自动重新分区刷新候选列表。
   - 在 `CardCandidateDropdown`（及 `paramCandidateEngine`）中，对满足类型条件但尚无关键词的新卡（如刚创建正在异步提词的 thought/chat_log/book 卡）以置灰不可选态展示并附带“提词中…”提示徽标，提词完成后实时点亮可选。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（PVE 合并后全量实测）
- **前端全量单测**：`cd /root/Projects/Finnegan/frontend && npm test` → **399/399 passed**（110 suites，0 fail）。
- **前端类型巡检与定向复测**：`npm run check` 排查出 `paramCandidateEngine.ts:159` 存在 `getCardTime(b.card)` 笔误（Tier 3 排序失效），已直接修正为 `getCardTime(b) - getCardTime(a)` 并复跑 `node --test src/lib/paramCandidateEngine.test.ts` → **12/12 passed**；本次修改文件无新增 `svelte-check` 错误。
- **前端生产构建**：`npm run build`（Vite）→ **PASS**（136 modules transformed，0 errors）。
- **Go 后端单测**：
  - `go test -race ./core/watcher` → **PASS**（1.015s）；`go test -v ./core/watcher` → `TestWatcherKeywordsWriteBeforeInitialHashEmitsModified` 等 3/3 **PASS**。
  - `go test .` → **PASS**（32.872s，覆盖 `app_events_test.go` 等根包用例；注：`go test -race ./...` 仅报出既有历史测试 `note_card_test.go`/`unify_keywords_test.go` 的 `GlobalWatcher.Initialize` 竞态及 `plugins/agora` 宿主机 `GEMINI_API_KEY` 干扰，与本次改动无关）。

### 2. 交付轨迹
- 已完成 16 份文件合入（15 份原始文件已备份至 `/tmp/finnegan_task_237_bak/`，新增 `frontend/src/lib/cardCapture.test.ts`），草稿已清零，Mutagen 已 flush 同步至 PVE `/root/Projects/Finnegan`。
- 待用户实测验收后执行 macOS 打包安装及 PVE Git Commit。

### 3. 验收与安装交付
- **macOS 打包签名与安装**：已在 Mac 执行 `./scripts/build_finnegan.sh --all --install` 成功构建 `Finnegan.app`（`darwin/arm64` production，20M）及 `curio.plugin` / `agora.plugin`，使用 `Finnegan Self-Signed` 完成签名并通过 `codesign` 校验，已安装至 `/Applications/Finnegan.app`。
- **用户验收**：已确认通过并结项（`2026-12-29`）。
- **Git 说明**：PVE `/root/Projects/Finnegan` 工作区当前包含多个其他任务的未提交改动，为避免混入无关修改，本次未执行批量 `git commit`。
