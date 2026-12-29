---
id: wardrobe_xiaoan_stacking_engine_081
title: Phase 1：对齐 xiaoan 物理叠穿引擎与统一在身栈 wornItems[]
status: in_review
priority: high
tags:
- wardrobe
- architecture
- xiaoan-bridge
- webgl2
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# Phase 1：对齐 xiaoan 物理叠穿引擎与统一在身栈 wornItems[]

## 任务目标与背景
将 Zoetrope 衣物模型从“硬编码 1 槽 1 件互斥”升级为与 xiaoan-tamagotchi 同源的物理叠穿引擎与统一在身物品栈 `wornItems[]`：

### 核心需求
1. **对齐 xiaoan-tamagotchi 本体论**：
   - 共享 `body_topology.json` 三级人体覆盖网格（`grids`，支持父节点向下穿透）与 `global_excludes` 类型互斥矩阵（如短裤与裙装天然不互斥）。
   - 为所有 29 件内置单品及自定义单品自动补齐多标签 `types[]`、物理叠穿三元组（`thickness` / `capacity` / `pressure`）、`excludes` / `exposed_grids`、`effects`（`compress_sleeves` / `compress_ears`，开衫/无袖不再误压泡泡袖），严守 `#050` 内置只读与 Overlay 架构。
2. **物理容量叠穿结算 + 温和替换 + 强制叠穿**：
   - 在重合人体网格上执行 `outer.capacity >= sum(inner.thickness)` 校验与 `global_excludes`/单品 `excludes` 检查。
   - 容量足够且无互斥时自动共存叠穿（如安全裤+百褶裙、内搭+上衣+开衫+斗篷、连裤袜+过膝袜）；冲突时默认温和替换，取消 `_resolveWardrobeEffectiveStates` 每帧强杀 `bottom` 的 `one_piece` 特例锁死。
   - 支持显式 `forceStack`（强制叠穿到上一层）以及 `moveWornItemOrder(instanceId, delta)` 手动 `↑/↓` 调层序。
3. **统一 `wornItems[]` 运行时真源 & `recentRemovedItems[]`**：
   - 统一服装层与 `#061` 多槽 3D 饰品进入 `wornItems[]`，消除同一饰品从双入口戴出重影；维护 `recentRemovedItems[]`（最近脱下/最近穿搭单品队列，上限 12，去重保序）供 Phase 2 前端「身上」视图直出。
   - 保持向下兼容实时投影：`wardrobeStates`、`activeWardrobeVariants`、`accessoryAttachments`、`getXiaoanExposureState()` 与离线 2D Reel 无损兼容。
4. **Live 2.0 3D 渲染与防穿模红线**：
   - 渲染器按 `(effectiveLayerOrder)` 统一绘制 `wornItems[]`；同原始壳层强制叠穿时在 Pass 0 使用限幅标量 uniform `u_stackNormalOffsetM`（`<= 1.8mm/extra-layer`，防止凹腔反穿）+ 微量 Reverse-Z 深度偏置 `u_stackDepthBias`。
   - 严守 Pass 0 `<= 16` 属性、Pass 1 `<= 8` 采样器、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`、零 GLB 重导、零启动预加载；XPBD 悬垂布料按 `instanceId` 索引并在卸载时严格回收（防 XPBD 泄漏）。
   - 新公开接口以独立冻结命名空间 `window.ZoetropeWardrobe` 暴露，保持 `web/player.js` 46 exports、`window.ZoetropeStage` 34 方法、`window.ZoetropeAccessories` 11 方法契约不变。

### 参考知识库文档
- `~/.gemini/Projects/zoetrope/kb/zoetrope_full_18layer_wardrobe_and_soft_compression_spec.md`
- `~/.gemini/Projects/zoetrope/kb/zoetrope_garment_affordance_and_taxonomy_spec.md`
- `~/.gemini/Projects/zoetrope/kb/zoetrope_universal_accessory_multislot_and_fit_tuning_061_spec.md`
- `~/.gemini/Projects/zoetrope/kb/zoetrope_stage_asset_manager_050_spec.md`
- `~/.gemini/Projects/zoetrope/kb/graveyard/garment_heuristic_patch_stacking_and_blind_test_pitfalls.md`
- `~/.gemini/Projects/zoetrope/kb/graveyard/zoetrope_stage4_animation_and_shader_pitfalls.md`
- 外部同源参考：`/Users/kael/Projects/xiaoan/xiaoan-tamagotchi/shared/body_topology.json`, `legacy_skills/skills/wardrobe_knowledge/references/wardrobe_rules.json`, `mcp_server/physics_engine.py`

### 验证计划
- 新增 Node ESM + Python 单元测试覆盖：三级网格向下穿透、容量叠加结算、短裤+裙共存、连衣裙+安全裤共存、强制叠穿、手动 `↑/↓` 调层、`recentRemovedItems[]` 队列、`wornItems[]` 与 `#061` 饰品去重、旧状态投影兼容、XPBD 实例回收。
- 回归跑既有关键测试（`test_accessory_multislot_*`、`test_stage_asset_manager_*`、`test_workbench_*`、`test_immersive_*`）零破坏。
- 启动本地预览服务并在真实 Chrome WebGL2 舞台核验多组叠穿场景无穿模/无报错/FPS 正常。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **新增引擎单测 + 合并后全量回归**：
  - `uv run python -m unittest Tests/test_wardrobe_stacking_engine_081.py -v`：**4/4 OK** (`0.900s`)，完整验证 10 根三级 `XIAOAN_BODY_TOPOLOGY` 向下穿透、`XIAOAN_GLOBAL_EXCLUDES` 与容量结算（短裤+裙、连衣裙+安全裤自动共存，开衫不压袖/斗篷压袖，`forceStack` 与 `↑/↓` 调层序，`recentRemovedItems[]` MRU 队列，`#061` 饰品去重，Pass 0 限幅 `u_stackNormalOffsetM <= 5.4mm` + `u_stackDepthBias`，XPBD `instanceId` 严格回收）。
  - 合并后联跑 11 个核心套件（含 `#081` / `#082` / `#041` / `#050` / `#051` / `#052` / `#059` / `#061` / `#073` / `#076` / `#077`）：**60/60 OK** (`11.267s`)。
  - 冻结契约守恒：`web/player.js` 46 named exports、`window.ZoetropeStage` 34 冻结方法、`window.ZoetropeAccessories` 11 冻结方法、新增 `window.ZoetropeWardrobe` 8 冻结方法；Pass 0 15/16 属性、Pass 1 `<= 8` 采样器、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`。

### 2. 交付追踪（Delivery Trace）
- 新增文件：`web/wardrobe_stack_engine.js`、`Tests/test_wardrobe_stacking_engine_081.py`。
- 合并落盘：`parts/part_spec.py`、`pipeline/asset_store.py`、`server.py`、`web/asset_registry.js`、`web/wardrobe_controller.js`、`web/accessory_controller.js`、`web/live_gbuffer.js`、`web/live_stage_controller.js`、`web/player.js`（原件备份于 `/tmp/zoetrope_bak_081/`，草稿已清）。
- 状态：`in_review`（待公主实机舞台体验确认后结项）。

### 3. 返工修复验证（默认首屏裸体竞态修复 `_task_081_fix`）
- **根因**：启动时 `_bindUIEvents()` / `_syncControlStates()` 早于 `_ensureReelLoaded()` 触发 `_ensureWornItemsInitialized()`，在 `reel.layers` 为空时向 `this.wornItems` 写入槽位占位名（`"top"` / `"bottom"` 等）并锁死 `_wornInitialized = true`，导致 `_resolveLiveMeshForLayer` 查 `live_parts_index.json` 全返回 `null`，首屏仅渲染 `body_base`。
- **修复**：
  - `web/wardrobe_controller.js`：引入 `_wornHydratedFromReelId` / `_wornHydratedCharacter` 与 `_isPreReelPlaceholder` 标记，新增 `_reconcileWornItemsWithReel(loaded)` 在 Reel 加载及 `xiaoan <-> kaelina` 切换时无损升级/对齐真实 `part_id`；
  - `web/reel_engine.js`：`_applyActiveReel(loaded)` 中先调用 `_reconcileWornItemsWithReel(loaded)` 再预载 Live 部件与渲染 UI；
  - `web/live_stage_controller.js`：`_resolveLiveMeshForLayer` 纵深防占位符覆盖真实 `part_id`，`_resolveLiveWardrobeDrawPlan` 自动兜底对齐并预载叠穿部件。
- **验证**：`uv run python -m unittest Tests/test_wardrobe_stacking_engine_081.py Tests/test_unified_closet_two_view_082.py Tests/test_wardrobe_expansion.py Tests/test_stage_consolidation.py Tests/test_accessory_multislot_web_061.py Tests/test_bidirectional_linkage_077.py -v` -> **35/35 OK** (`6.189s`)，新增 `test_05_default_startup_and_character_switch_never_naked` 100% 对照 `assets/live_parts/live_parts_index.json` 覆盖双角色首屏与互切。

### 4. 返工修复验证 #2（叠穿独立纹理绑定、跨角色贴图复用与跨层深度排序 `_task_081_stackfix`）
- **修复内容**：
  - `web/wardrobe_controller.js` + `web/live_stage_controller.js`：为每件 `wornItem` 补全 `albedoUrl`/`surfUrl`/`sheetsByPack`/`sourceCharacter`/`isCustom` 传播与懒加载 GPU 画纸缓存（严守 `UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`），同槽多件叠穿与跨角色单品（如在小安身上叠穿公主的罗纹抹胸打底）均绑定各自真实画纸，不再回落默认奶白款；
  - `web/wardrobe_stack_engine.js` + `web/live_stage_controller.js`：改用 Kahn 拓扑序尊重 `forceStacked` / `manualOrder`，跨壳层强叠与 `↑/↓` 调层获得限幅法线外推（`<= 5.4mm`）+ Reverse-Z 深度偏置 + 后置 `drawSlotIdx` 优先显示。
- **回归验证**：`uv run python -m unittest Tests/test_wardrobe_stacking_engine_081.py Tests/test_unified_closet_two_view_082.py Tests/test_asset_manager_web_050.py Tests/test_stage_consolidation.py Tests/test_accessory_multislot_web_061.py Tests/test_wardrobe_expansion.py -v` -> **37/37 OK** (`6.072s`)，新增 `test_06_stacked_same_slot_textures_cross_char_matching_depth_order_and_css`。
