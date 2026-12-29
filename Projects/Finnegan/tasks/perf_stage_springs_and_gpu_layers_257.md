---
id: perf_stage_springs_and_gpu_layers_257
title: P0 性能优化(二)：拆解首页 60fps 弹簧级联与 WebKit GPU 过载
status: in_review
priority: high
tags:
- perf
- p0
- gpu
- webkit
- frontend
session: conversation://949d02d3-053b-45e5-b195-c01b7975274f
---

# P0 性能优化(二)：拆解首页 60fps 弹簧级联与 WebKit GPU 过载

## 任务目标与背景
拆解首页 60fps 弹簧级联与 WebKit GPU 合成层过载（首页与聚焦性能优化 阶段二 · P0）：
1. 切断 globalTilt -> N 张卡片的链式 60fps 级联（App.svelte, CosmicStage.svelte, UICard.svelte, stageCoords.ts）：对 mousemove 做 rAF 合帧节流并在聚焦/休眠态短路；从 UICard 的 animSpring 中移除 globalTilt 驱动的 rotX/rotY（父级 .scene 已承担全局 3D 倾角）；将 textGray/textOpacity (--card-text-color/--card-text-secondary) 移出逐帧 animSpring，仅在 Z 深度实际变化或离散档位切换时更新，消除 WebKit 整树样式重算风暴。
2. 真正的离屏休眠（UICard.svelte 及卡片体）：!isVisible 离屏卡片不再仅靠 visibility: hidden，同时硬停止 animSpring、暂停内部轮播 setInterval 与 CardAuraGlow 旋转动画。
3. 治理 WebKit GPU 合成层过载（UICard.svelte, CosmicStage.svelte, DiaryCardBody.svelte）：
   - 散落态小卡移除逐卡 backdrop-filter: blur(22px)，改用高质感半透明磨砂渐变底色 + 内描边（聚焦态卡片与 OmniBar 保留完整 backdrop-filter）；
   - 移除 .cards-wrapper 全屏 -webkit-mask-image 径向遮罩（依赖单卡 edgeFade 边缘淡出）；
   - 优化 DiaryCardBody 6 条实时 SVG 滤镜（尤其是 CPU 光栅化的 feTurbulence + feDisplacementMap + feGaussianBlur），散落态/聚焦态改用预烘焙纹理或轻量 CSS 渐变阴影保留羊皮卷有机做旧与卷角质感，并压缩 596KB diary-parchment.jpg 至 ~40-60KB WebP。

依赖：阶段一 perf_focus_and_vault_cache 完成后执行。
参考 KB：~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md, card_lifecycle_and_gravity.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证（PVE 实测，直接复用 dev 验证证据）
- **Go 单元测试**：`GOMODCACHE=/root/go/pkg/mod go test ./...` — **PASS**（exit 0，全包 ok）
- **前端单元测试**：`cd /root/Projects/Finnegan/frontend && npm test` — **PASS**（434 / 434 tests across 120 suites, 0 failed）
- **前端生产构建**：`cd /root/Projects/Finnegan/frontend && npm run build` — **PASS**（vite v3.2.11 transformed 148 modules, `dist/assets/diary-parchment.7cfc9115.webp 25.45 KiB`, 0 errors）
- **静态红线核验**：`DiaryCardBody.svelte` 中 `<filter>` / `feTurbulence` / `feDisplacementMap` / `feGaussianBlur` / `mix-blend-mode` 为 **0 命中**；`UICard.svelte` 散落态 `.card` / `.card.temporary` / `.card.line-slip` 上 `backdrop-filter` 为 **0 命中**（仅聚焦态与 OmniBar 保留）。

### 2. 核心落地摘要
- **拆解 60fps 弹簧级联**：`App.svelte` 对 `mousemove` 做 rAF 合帧节流并在聚焦/休眠/失焦态短路；`CosmicStage.svelte` 停止向 `UICard` 扇出 `globalTilt`；`UICard.svelte` 与 `stageCoords.ts` 将 `rotX`/`rotY`/`textGray`/`textOpacity` 移出每帧 `animSpring`，改用离散纯函数 `computeCardTextColors` 驱动文字色变量，消除 WebKit 整树样式重算。
- **真离屏休眠**：`!isVisible` 时硬停 `animSpring`、卸载 `CardAuraGlow` 旋转层，并在 `!isVisible || (hasAnyFocused && !isFocused)` 时暂停 `ThoughtCardBody` / `NoteCardBody` / `BookCardBody` 轮播定时器。
- **WebKit GPU 过载治理**：散落态小卡移除逐卡 `backdrop-filter`，改用柔和磨砂渐变底色 + 内高光描边；`DiaryCardBody.svelte` 移除 6 条实时 SVG 滤镜并改用 GPU 友好的 CSS 径向渐变 + 无滤镜矢量路径保留羊皮卷质感；`diary-parchment.jpg`（596 KiB）压缩为 `diary-parchment.webp`（25.45 KiB，体积缩减 95.7%）。
- **同步状态**：改动已通过 Mutagen 同步至本地工作区，待阶段三完成后统一打包验收。

- **macOS 打包交付**：`./scripts/build_finnegan.sh --all --install`（production `darwin/arm64` + `curio.plugin` / `agora.plugin`，`"Finnegan Self-Signed"` 签名校验通过）已安装至 `/Applications/Finnegan.app`（20M）。
