---
id: stage_hybrid_canvas_webgl_renderer_261
title: 架构升级(路线B)：百卡同屏与无限画布 Canvas/WebGL + DOM 混合渲染舞台
status: backlog
priority: medium
tags:
- architecture
- perf
- canvas
- webgl
- stage
session: null
---

# 架构升级(路线B)：百卡同屏与无限画布 Canvas/WebGL + DOM 混合渲染舞台

## 任务目标与背景
面向未来 100~500 张同屏卡片 / 无限画布、复杂物理连线与粒子特效的舞台架构升级（路线 B · 混合渲染）：

### 背景与目标
当前 Finnegan 采用全 DOM 渲染 3D 空间舞台，经过 P0~P2 优化后可流畅承载 30~50 张卡片，但当未来演进至百级同屏卡片、无限星图画布、高频物理力导向连线与粒子特效时，DOM 节点与 WKWebView 合成层将触及物理上限。本任务规划采用 Figma / Miro / Obsidian Canvas 式的「Canvas/WebGL + DOM 混合渲染」架构：
- **GPU 舞台层（WebGL2 / Canvas2D，如 PixiJS）**：接管无限画布的平移/缩放/惯性物理、100~500 张散落态卡片的纹理化缩略渲染与阴影、高频贝塞尔光线网络（CosmicRayNetwork）与粒子特效，实现稳定 60~120fps。
- **DOM 交互层（保留现有 Svelte 体系）**：严格保留给当前聚焦态大卡（420×420 及富文本/Markdown/图库）、OmniBar 输入、以及外部插件（ExternalCardHost / ui.js），实现聚焦瞬间无缝衔接。

### 关键架构约束
- 零侵入 Go 后端与 Vault Markdown SSOT；
- 100% 兼容 Host Freeze v1.0 外部 `.plugin`（`ui.js`）生态；
- 严格遵循四层解耦架构（物理/布局引擎继续留在 `src/lib/` 纯 TS 层，与渲染器解耦）。

### 建议前置与调研项
1. 评估 PixiJS v8 vs 自研轻量 Canvas2D/WebGL2 渲染器在 macOS WKWebView 下的纹理内存、高清文字清晰度（HiDPI / SDF 或离屏 Canvas 卡片纹理缓存）与打包体积；
2. 设计散落态「卡片位图/纹理按需烘焙 + 视口剔除」机制，以及点击散落卡 → DOM 聚焦态平滑过渡方案；
3. 规划分阶段迁移路径（先迁光线与粒子层 → 再迁散落卡集群层）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
