---
title: Zoetrope 统一舞台整合与模块化架构规范 (Stage Consolidation)
description: 'Stage consolidation architecture (#039-#041): Live 2.0 + 3d_anime default
  promotion, zero-2D-preload decoupling, player.js 10-module ESM split + math3d.js,
  /preview3d & #033/#035 retirement, and mutually exclusive single-surface UI.'
date: '2026-12-18'
---

# Zoetrope 统一舞台整合与模块化架构规范 (Stage Consolidation)

- **生效日期**：2026-12-18
- **关联任务**：`#039`、`#040`、`#041`

---

## 1. 唯一主舞台与模式定位
- **唯一 WebGL2 入口**：`/`（`web/index.html`），已彻底下线早期独立舞台 `/preview3d`（删除 `web/preview3d.{html,js,css}`、`web/shaders3d.js`、`Tests/test_preview3d.py` 及 `server.py` 路由）。
- **默认引擎与头部模式**：
  - `renderMode` 默认 `"live"`（Live 2.0 实时 52 骨 WebGL2 引擎 + 60Hz XPBD 悬垂布料）；`turntableHeadMode` / `LiveCamera.headMode` 默认 `"3d_anime"`（双角色 Hunyuan3D-2mv 完整 3D 精模头 `#036/#038` + `texSubImage2D` 动态表情，俯仰限位 `[-45°, +65°]`）。
  - 头部模式收口为双选：**`3D 精模头`**（默认，无实验标签）与 **`2D 精绘头`**（`2d_multiview`）；全面移除 UI 中 `3d_fallback` 按钮以及 `#033` `anime_hair_3d`、`#035` `2d_overlay` 历史死分支与孤儿资产。
  - **2D 离线灯筒（`reel`）**退居顶栏次级模式切换按钮保留（磁盘 685 MB 2D 灯筒资产未删），仅在用户切入时按需懒水合。

## 2. Live 2.0 零 2D 预加载解耦规范
- `init()` 在 `renderMode === "live"` 下严禁阻塞加载 Phase 1 老画纸（`cotton_meadow` / `silk_cinnabar`）与 2D 640p `uv/aux/depth.webp`；`_renderFrame()` 已解除对 `defaultSheet` 的硬门禁。
- `_ensureReelLoaded(reelId, { metadataOnly: true })` 在 Live 模式下仅加载 `layered_reel.json` 纯衣橱元数据 + `sheets_hd` 高清画纸包（`_ensureWardrobePackLoaded`），跳过 `_ensureActiveWardrobeStatesLoaded` 与 `_ensureHead2DPackLoaded`。
- Live 下切角色仅加载 `metadataOnly` 元数据，切机位（`full_body`/`bust_closeup`）仅调 `liveCamera.applyPreset()` 不切换 2D 灯筒，切款式跳过 2D 状态图下载。
- 切入 `"reel"` 模式时执行 `_hydrateReel2DStates(activeReel)` 懒加载当前灯筒 2D 帧与经典画纸；切入 `"2d_multiview"` 时懒加载 `head2dPack`。

## 3. 前端 ESM 模块化架构（替代原 11,976 行 `web/player.js` 巨石）
| 模块路径 | 职责边界 |
| :--- | :--- |
| `web/math3d.js` | 唯一公共 3D 数学库（24 个 scalar/vec3/quat/mat4/骨骼对齐函数；`live_gbuffer.js`/`live_cloth_xpbd.js`/`gltf_loader.js`/`head2d.js` 统一导入并保留兼容 re-export） |
| `web/wardrobe_state.js` | 纯衣橱状态规则、渐进半褪、Affordance/露肤拓扑、Live Morph 能力与 Oklab 配色 |
| `web/damage_stamps.js` | 纯战损/伤痕预设、16 级愈合、印章 Canvas 渲染与 16-bit Reverse-Z 深度命中算法 |
| `web/gl_utils.js` | 清单规范化、精确位图拉取、WebGL2 纹理/MRT FBO/Shader Pipeline 辅助 |
| `web/wardrobe_controller.js` | 衣橱联动、按需贴图加载、涂鸦画笔作用域与 Drawer 01 唯一动态版型滑块卡片 |
| `web/damage_controller.js` | 战损/伤痕图集、指哪打哪命中、Drawer 03 与舞台快捷划痕条双向同步 |
| `web/head_expression_controller.js` | 双角色/双机位切换、头部双模式切换与 2D/3D 动态表情/眨眼/追鼠同步 |
| `web/reel_engine.js` | 次级 2D 离线灯筒加载、`_hydrateReel2DStates` 懒水合与离线 MRT FBO 渲染 |
| `web/live_stage_controller.js` | Live 2.0 编排、`3d_full` 动态面片 `texSubImage2D`、Plan B/XPBD 开关同步与 Live 渲染 |
| `web/ui_bindings.js` | 全量 DOM 事件绑定与按模式互斥同步 |
| `web/player.js` | 薄主控壳 `ZoetropePlayerApp`、`window.ZoetropeStage` 全部 34 个公开 API 与全部 46 个兼容 named re-exports |

## 4. 唯一控制面 UI 契约（`web/index.html` + `web/styles.css`）
- **模式互斥**：Live 模式下隐藏离线 `#action-pills`、`.reel-select-wrap` 与 `.transport-bar`（眨眼 `#transport-blink-btn` 与特写 `#quick-zoom-btn` 迁入通用 `#stage-tool-bar`）；Reel 模式下隐藏 `#live-control-panel`。
- **新增能力入口**：`#live-xpbd-toggle-btn`（直连 `setLiveXpbdClothEnabled`）与 `#hairstyle-3d-anime-hint`（提示卡琳娜在 3D 精模头下需切 2D 精绘头切换双发型）。
- **去重收口**：统一以 Drawer 01 动态版型卡片内联连续滑块为唯一衣橱穿脱入口，移除 `#live-morph-row`、`.wardrobe-stage-sliders` 与隐藏的 `#vs-legacy-manual-controls`。
