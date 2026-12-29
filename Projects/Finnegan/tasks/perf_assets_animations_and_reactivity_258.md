---
id: perf_assets_animations_and_reactivity_258
title: P1/P2 性能优化(三)：图片缩略图管线、动画合帧化与响应式收口
status: in_review
priority: high
tags:
- perf
- p1
- p2
- assets
- animations
session: conversation://949d02d3-053b-45e5-b195-c01b7975274f
---

# P1/P2 性能优化(三)：图片缩略图管线、动画合帧化与响应式收口

## 任务目标与背景
图片缩略图与缓存管线、非合成层动画替换及响应式收口（首页与聚焦性能优化 阶段三 · P1/P2）：
1. 后端图片缩略图与强缓存（main.go createAssetHandler）：支持按需缩略图参数（如 ?w=400 供散落卡、?w=48 供相册辉光与拍立得贴纸）及本地/内存缓存，并补充 Cache-Control: public, max-age=31536000, immutable 响应头。
2. 前端图片懒加载与零模糊相册辉光（ThoughtCardBody.svelte, ChatLogCardBody.svelte, DiaryCardBody.svelte, CardImageGallery.svelte, BabelCardBody.svelte 等）：全部 <img> 增加 loading="lazy" decoding="async"；ThoughtCardBody 散落态仅挂载当前可见图，相册辉光改用 ?w=48 极小缩略图拉伸铺底消除 2×M 全分辨率图与实时 filter: blur(32px)。
3. 非合成层动画与按需解析（BabelCardBody.svelte, UICard.svelte, CosmicStage.svelte, CardAuraGlow.svelte, ChatLogCardBody.svelte）：BabelCardBody 双语闪烁改用纯 opacity 替代 filter: blur(8px)；UICard VIP 呼吸与 CosmicStage 滚动提示点改用 opacity/transform 替代 box-shadow 动画（提示点不可见时停止动画）；进入聚焦态时暂停 CardAuraGlow 旋转与卡片轮播定时器；ChatLogCardBody 散落态仅解析前 3 轮对白（每轮前 2 行），聚焦时再解析完整剧本。
4. P2 响应式收口（App.svelte 及各组件）：handleWindowFocus 对 focus 与 visibilitychange 去重且仅在 evaluateCardsOnWindowFocus 产生实际变更时赋值 cards；handleWheel 中的 replenishStage 节流；全局多处 transition: all 替换为显式 transform/opacity 过渡。

依赖：阶段二 perf_stage_springs_and_gpu_layers 完成后执行。
参考 KB：~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证（PVE 实测，直接复用 dev 验证证据）
- **Go 单元测试**：`GOMODCACHE=/root/go/pkg/mod go test -count=1 ./...` — **PASS**（26 个测试包全通过，5 个无测试文件，0 失败；新增 `core/imgutil/thumbnail_test.go` 与 `asset_handler_test.go`）
- **前端单元测试**：`cd /root/Projects/Finnegan/frontend && npm test` — **PASS**（441 / 441 tests across 122 suites, 0 failed；新增 `frontend/src/lib/assetUrl.test.ts` 与 `gravityFallback.test.ts` 用例）
- **前端生产构建**：`cd /root/Projects/Finnegan/frontend && npm run build` — **PASS**（vite build 149 modules transformed, 0 errors）
- **静态红线核验**：`ThoughtCardBody.svelte` 中 `blur(32px)` 为 **0 命中**；`BabelCardBody.svelte` 中 `blur(8px)` 为 **0 命中**；`frontend/src/` 全量 `transition:.*all` 为 **0 命中**。

### 2. 核心落地摘要
- **后端按需缩略图与强缓存**：新增 `core/imgutil/thumbnail.go`（纯 Go 区域平均缩放、EXIF 方向矫正、动图 WebP 跳过、singleflight 防击穿、`<home>/.finnegan/thumb_cache/` 原子落盘缓存），`main.go` `createAssetHandler` 支持 `?w=16..1600` 并返回 `Cache-Control: public, max-age=31536000, immutable`。
- **前端懒加载与零模糊相册辉光**：新增 `src/lib/assetUrl.ts`；全卡片 `<img>` 补齐 `loading="lazy" decoding="async"`；`ThoughtCardBody.svelte` 散落态仅挂载当前可见图（`?w=400`）并用 `?w=48` 小图铺底替代 `2×M` 原图与实时 `filter: blur(32px)`；`ChatLogCardBody` / `DiaryCardBody` / `SolarTermScattered` 接入缩略图。
- **非合成层动画治理与延迟解析**：`BabelCardBody` 闪烁改纯 `opacity`；`UICard` VIP 呼吸与 `CosmicStage` 滚动三点改 `opacity`/`transform`（不可见/背景/离屏时暂停）；`ChatLogCardBody` 散落态仅解析前 3 轮对白（每轮 2 行）。
- **P2 响应式收口**：`handleWindowFocus` 150ms 去重防抖且仅在 `res.changed` 为真时赋值 `cards`；`handleWheel` 120ms 节流 `replenishStage`；全前端清除所有 `transition: all`。
- **同步状态**：改动已通过 Mutagen 同步至本地工作区，待统一打包安装后由用户验收。

- **macOS 打包交付**：`./scripts/build_finnegan.sh --all --install`（production `darwin/arm64` + `curio.plugin` / `agora.plugin`，`"Finnegan Self-Signed"` 签名校验通过）已安装至 `/Applications/Finnegan.app`（20M）。
