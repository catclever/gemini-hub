---
id: perf_focus_and_vault_cache_256
title: P0 性能优化(一)：消除聚焦态卡顿与全盘扫描 IPC 风暴
status: completed
priority: high
tags:
- perf
- p0
- focus
- frontend
- backend
session: conversation://949d02d3-053b-45e5-b195-c01b7975274f
---

# P0 性能优化(一)：消除聚焦态卡顿与全盘扫描 IPC 风暴

## 任务目标与背景
消除进入/退出聚焦态卡顿与全盘扫描 IPC 风暴（首页与聚焦性能优化 阶段一 · P0）：
1. Go 后端缓存（storage.go, app_ambient.go）：为 LoadLocalCards() 增加受 GlobalWatcher 事件驱动失效的内存卡片缓存，消除启动时 App.svelte 与 GetInitialStagePlan() 的双次全盘扫描与重复 YAML 解析。
2. 消除日记/书摘卡 IPC 风暴（App.svelte, CosmicStage.svelte, DiaryCardBody.svelte, BookCardBody.svelte）：将 App.svelte 已持有的 allKnownCards 经 CosmicStage 透传给 DiaryCardBody 与 BookCardBody（与 line 卡保持一致，遵循 Props Down 单向流），彻底移除两组件 onMount 和 isFocused 时的主动 LoadLocalCards() 调用。
3. 终结聚焦态 29 卡实时 blur 风暴与 300vw×300vh 巨幅遮罩（CosmicStage.svelte, UICard.svelte, stageCoords.ts, OmniBar.svelte）：将 .focus-backdrop 和 .search-backdrop 移出 .scene 改为 .cards-wrapper 内 100vw×100vh 平级遮罩；进入聚焦态时取消对全部背景卡执行 animSpring blur(0->14.5px) 动画并冻结背景卡渲染；移除 .cards-wrapper 聚焦时切换全屏 -webkit-mask-image；OmniBar 退场改用纯 opacity+transform 移除 filter: blur(10px)。
4. 聚焦点击帧减负（MarkdownContent.svelte, markdownHighlight.ts, VirtualCardProxy.svelte, themeOrbit.ts）：MarkdownContent 复用全局单例 Marked 实例并增加 LRU HTML 缓存；VirtualCardProxy 仅条件渲染当前页 cards[activeIndex] 而非整叠 display:none 挂载；extractCardThemes 建立 Map 索引替代线性 fullPool.find。

参考 KB：~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md, card_lifecycle_and_gravity.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证（PVE 实测，直接复用 dev 验证证据）
- **Go 单元测试**：`GOMODCACHE=/root/go/pkg/mod go test ./...` — **PASS**（全包通过，`Finnegan` 22.868s + 各子包 ok）
- **Go 竞态检测**：`GOMODCACHE=/root/go/pkg/mod go test -race .` — **PASS**（0 data races，`TestLoadLocalCards_CacheHit_SliceIsolation_And_Invalidation` 与 `TestLoadLocalCards_ConcurrentRaceSafety` 通过，同步修复 `core/watcher/watcher.go` 初始化竞态）
- **前端单元测试**：`cd /root/Projects/Finnegan/frontend && npm test` — **PASS**（424 / 424 tests across 114 suites, 0 failures）
- **前端生产构建**：`cd /root/Projects/Finnegan/frontend && npm run build` — **PASS**（vite build transformed 145 modules, 0 errors）

### 2. 核心落地摘要
- **Go 缓存与单次解析**：`app.go` + `storage.go` 实现 `sync.RWMutex` + singleflight 内存缓存与 `yaml.Node` 单次解析，并在 `app_events.go` / `app_capture.go` / `app_chatlog.go` / `app_webcapture.go` / `app_search_cmd.go` 接入精准失效。
- **消除 IPC 风暴**：`CosmicStage.svelte` 向下透传 `allKnownCards`，彻底移除 `DiaryCardBody.svelte` 与 `BookCardBody.svelte` 的 `onMount` / `isFocused` `LoadLocalCards()` 调用。
- **消除聚焦态 29 卡模糊风暴与巨幅遮罩**：`.focus-backdrop` / `.search-backdrop` 移出 `.scene` 改为 `100vw × 100vh` 固定层；取消 `.cards-wrapper` 聚焦态 `-webkit-mask-image` 切换；聚焦时冻结背景卡不再做 `+10px blur` 动画；`OmniBar.svelte` 移除 `filter: blur(10px)` 过渡。
- **聚焦点击帧减负**：`markdownHighlight.ts` 复用单例 `Marked` + 200 条 LRU 缓存；`VirtualCardProxy.svelte` 仅条件渲染当前激活卡；`themeOrbit.ts` 改用 `Map` 索引替代线性扫描。
- **同步状态**：改动已通过 Mutagen 同步至本地工作区，待三阶段全部完成后统一打包并由用户验收。

- **macOS 打包交付**：`./scripts/build_finnegan.sh --all --install`（production `darwin/arm64` + `curio.plugin` / `agora.plugin`，`"Finnegan Self-Signed"` 签名校验通过）已安装至 `/Applications/Finnegan.app`（20M）。
