---
title: Zoetrope 联动工作台、3D 实物缩略图衣柜与舞台衣物直接交互规范 (#059)
description: '#059 Unified Workbench spec: stage-top expression bar, below-stage pure-icon
  Dock <-> sticky 4-tab right inspector bidirectional linkage, first-level full-layer
  drape (incl. underwear), lazy WebGL2 3D garment thumbnail renderer, direct on-stage
  cloth drag, and 5 independent right-edge workshop drawers.'
date: '2026-12-25'
---

# Zoetrope 联动工作台、3D 实物缩略图衣柜与舞台衣物直接交互规范 (#059)

- **生效日期**：2026-12-25
- **核心模块**：`web/garment_thumb_renderer.js`、`web/index.html`、`web/styles.css`、`web/wardrobe_controller.js`、`web/asset_manager_controller.js`、`web/live_stage_controller.js`、`web/garment_gen_controller.js`、`web/accessory_controller.js`、`web/pose_extract_controller.js`、`web/damage_controller.js`、`web/ui_bindings.js`、`web/player.js`

---

## 1. 工作台全局布局与双向联动契约
1. **极简单行顶栏（`.site-header`）**：仅留品牌名 + 角色/机位切换 + 右侧低调 `⚡ Live / 🎞️ 离线` 与状态胶囊，彻底移除顶栏冗余「📦 衣橱资产」入口与旧 `#asset-library-overlay` 3-Tab 大抽屉。
2. **舞台正上方表情条（`#stage-top-expression-bar` / `#drawer-expressions`）**：单行直出 5 表情预设 + 自动眨眼 + 追鼠 + `3D精模头 / 2D精绘头` + 折叠 `⚙️`（头身比滑条、Hybrid 2D 开关、动态表情开关）。
3. **舞台正下方纯图标操作 Dock（`#stage-tool-bar`）**：无视觉文字（全部配置 `title` + `aria-label` + `.visually-hidden`），三段排布：
   - 导航：`👀` 观览旋转、`✋` 抓手平移（切换导航时保持右侧当前 Tab 不跳走）；
   - 4 大联动操作：`👗` 衣物互动、`🎬` 动作与凹造型、`⚔️` 战损划痕、`🖌️` 画笔涂抹；
   - 快捷动作：`🔍` 面部特写、`😉` 立即眨眼、`↺` 复位视角；
   - 条件子行（`#stage-brush-mini-bar` / `#stage-damage-mini-bar`）平时 `hidden` 零占位；`#stage-mode-hint` 实时反映当前交互与鼠标提示。
4. **右侧属性面板固定 4 主 Tab（`#inspector-tabs-bar`）↔ 下方 Dock 双向联动**：
   - `👗 衣物`（`#drawer-wardrobe`）→ 舞台切 `wardrobe` 模式；
   - `🎬 动作`（`#inspector-tab-actions`）→ 退出画笔/划痕/衣物，**默认保持可旋转观览不强制锁死拖拽骨骼**（由用户点下方 `🎬` 图标或 `#actions-pose-mode-toggle-btn` 显式进入凹造型，并展示 `#058` `#live-pose-inspector`）；
   - `⚔️ 战损`（`#drawer-damage`）→ 自动切入 `damage` 划痕模式；
   - `🖌️ 涂鸦`（`#drawer-doodle-cel`）→ 自动切入 `brush` 画笔模式。

---

## 2. 「👗 衣物」一级脱衣/撩起与二级 3D 实物衣柜
- **一级默认视图（`✋ 撩起与脱衣`）**：
  - 将 `outerwear`、`top`、`inner_top`、`bottom`、`underwear_top`、`underwear_bottom`、`legwear` 全部纳入一级直出区：当前在穿层展示完整穿脱滑块卡（带 `40×40` 3D 实物迷你缩略图 `.wardrobe-card-mini-thumb`），已脱下层收为底部紧凑穿回药丸栏 `#wardrobe-removed-tray`；
  - 砍掉前端 Lookbooks UI、视觉隐藏早期 Procedural 贴图包与 4 个旧受压快捷钮；
  - 底部统一折叠区 `#wardrobe-physics-advanced-details`（「⚙️ 布料物理与高级」）承接 XPBD 悬垂布料、防穿模 IK、重力/张力/弹性控制、皮肤暖色 3S、露肤遥测与 13–18 层全量表。
- **二级视图（`🛍️ 换装衣柜` & `💎 3D 饰品`）**：
  - **WebGL2 离屏 3D 实物缩略图渲染器（`web/garment_thumb_renderer.js`）**：严格懒初始化 `224×224` 独立离屏 WebGL2 上下文（零启动预载、与主舞台 GL 解耦），按包围盒自动正交框选（Yaw `-18°`, Pitch `+10°`, padding `1.18`），以透明底 2-tone 日系赛璐璐 + `COLOR_0.r` 折痕 AO + Fresnel 边缘 + 18% 内里压暗渲染真实 3D 立体小样（复用已加载 GLB 模型、`maxConcurrency = 2` + `IntersectionObserver`），同步赋能 `#wardrobe-style-variants-panel` 1:1 款式卡片、`#asset-wardrobe-grid` 全量内置/自定义/AI 新生衣卡片（带 `?v=` 缓存刷新）与一级滑块卡迷你图；
  - **`💎 3D 饰品`**：承接 `#061` 21 挂点叠戴与 7 轴微调器（切入时才懒加载 `/api/assets/sockets`）。
- **5 个独立右侧贴边浮层工坊（不遮挡左侧 640×640 舞台，彼此互斥且 `Esc` 关闭）**：
  - `#garment-gen-drawer`（`#051` AI 生衣，点开懒加载状态）、`#wardrobe-upload-drawer`（传画纸）、`#accessory-import-drawer`（`#061` 传 3D 饰品 `.glb`）、`#pose-extract-drawer`（`#048` AI 提姿态）、`#action-import-drawer`（导入外部动作）。

---

## 3. 舞台 `👗` 衣物直接交互（Direct On-Stage Cloth Drag）
- 在 `renderMode === "live"` 且 `stageToolMode === "wardrobe"` 下启用：
  - **悬停（40ms 节流）**：通过 `_pickTopmostWardrobeHitAtStagePoint` 过滤 `body_base`/`hair`/`head` 识别目标衣物，挂 `.stage-cloth-hover`（`cursor: ns-resize`）并在 `#stage-mode-hint` 提示图层名与手势；
  - **垂直拖拽（`>= 6px`）**：由纯状态机 `computeStageClothDragStep` 驱动——上拖先归零 `half_off` 再撩起（背面视角 `|yaw| > 105°` 自动切 `back_hem_lift`），下拖先归零撩起再褪下（按落点偏置自动选左/中/右斜褪方向），实时同步右侧滑块；
  - **短按单击（`< 6px`）**：平滑滚动定位到右侧对应衣物卡并触发 900ms 琥珀高亮脉冲（`.wardrobe-card-flash`）；
  - **空白处 / 素体 / 右键拖拽**：无缝回退至 3D 视角旋转或平移，永不卡死观览。

## 4. 工程红线核验不变量
- `web/player.js` 精确 `46` named exports、`window.ZoetropeStage` 精确 `34` 冻结方法、`window.ZoetropeAccessories` 精确 `11` 冻结方法、100% `<label for>`、零重复 ID、零正 `tabindex`、启动零 2D/GLB/缩略图/AI 工坊/饰品挂点预加载、Pass 1 `<= 8 samplers`、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`。
