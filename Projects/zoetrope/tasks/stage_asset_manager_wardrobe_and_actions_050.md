---
id: stage_asset_manager_wardrobe_and_actions_050
title: 舞台统一资产管理平台（服装衣橱 × 整套穿搭 × 动作与姿态库）
status: completed
completed_at: 2026-12-24T04:33:36.457Z
priority: high
tags:
- asset-manager
- wardrobe
- actions
- server-api
- live-2.0
session: conversation://38cb688f-3a20-4694-90f0-fc79d0dd7280
---

# 舞台统一资产管理平台（服装衣橱 × 整套穿搭 × 动作与姿态库）

> **任务定位（卡 A · 统一底座）**：为 Zoetrope Live 2.0 主舞台建立统一的**资产持久化、本地 REST 接口与舞台「资产库」工作台**，同时承接**服装/整套穿搭（Lookbook）**与**动作/姿态资产（直接作为 `#048` 单图姿态、`#049` 视频动捕与后续 `#051` 看图生衣工坊的共用底座）**，避免服装和动作各搞一套 `server.py` 写盘与前端管理逻辑。

---

## 一、核心架构铁律（不可违背）

1. **内置资产绝对只读（Immutable Built-ins + Mutable Overlay）**：
   - 严禁前端或 REST API 修改、覆盖或删除任何离线烘焙内置资产（`assets/layered_reels/*/layered_reel.json`、`assets/live_parts/live_parts_index.json`、`assets/actions/actions_index.json` 及 7 套内置动作 JSON）。
   - 所有用户新增/导入/编辑的资产统一落盘到独立可变叠加层 **`assets/custom_assets/`**，后端与前端在运行时做 **「内置资产 + 用户 Overlay」无损合并**；删除内置资产一律返回 `403 Forbidden`。
2. **零 685MB 2D 灯筒重烘**：
   - 新服装单品与新动作均以 **Live 2.0 实时引擎（默认）**为第一公民，零烘焙秒级热加载上身/播放（常规换图单品若绑定已有同版型槽位，也可自然向下兼容次级 2D 灯筒贴图替换）。
3. **安全与原子持久化**：
   - `server.py` 严守 `127.0.0.1:18090` 本地绑定，严格路径穿越校验（`resolve().is_relative_to(...)`）、文件魔数/MIME 校验与上传体积上限；所有 `registry.json` 写入必须走 `tmp + os.replace` 原子替换 + 线程锁防并发损坏。
4. **模块化边界与渲染红线**：
   - 前端新增独立模块 **`web/asset_manager_controller.js`**（外加纯函数辅助如 `web/asset_registry.js`），严禁把大量逻辑堆入薄壳 `web/player.js`；严守 Live 2.0 零 2D 预加载与 Pass 1 **`<= 8` 纹理采样器** 红线。

---

## 二、统一目录与元数据契约（`assets/custom_assets/`）

```text
assets/custom_assets/
├── wardrobe/
│   ├── registry.json                # 自定义服装单品注册表（含草稿/已发布状态）
│   └── items/<item_id>/
│       ├── meta.json                # 角色、槽位、part_id、archetype、damage_material_class、标签、来源、显隐、收藏
│       ├── sheet_albedo.webp        # 1024x1024 正背双栏可读画纸（Straight-Alpha，>=16px 外扩）
│       ├── sheet_surf.webp          # 512x512 无损 Surface Map（自动由 pipeline/surface_map.py 生成）
│       ├── lining_albedo.webp       # 可选：翻折内衬画纸
│       ├── ref_input.png            # 可选：原始参考图/缩略图
│       └── custom.glb               # 可选：异形 3D 网格预留位
├── lookbooks/
│   └── registry.json                # 命名整套穿搭快照（角色、各层 variantId + state + morphs + colorway + 表情/发型）
└── actions/
    ├── registry.json                # 自定义动作与姿态注册表
    └── items/<action_id>/
        ├── meta.json                # 显示名、分类(idle/locomotion/gesture/dance/pose/custom)、loop、fps、帧数、来源格式、has_breathing、标签、收藏
        ├── action.json              # 标准 zoetrope_mixamo_52 52 骨动画 JSON（与 assets/actions/*.json 同 schema）
        └── source_raw.<ext>         # 可选：原始导入文件留档（.bvh / .vrma / .glb / smplx.json / pose.json）
```

---

## 三、本地 REST API 契约（扩展 `server.py` + 独立服务模块 `pipeline/asset_store.py`）

将核心读写与导入逻辑封装在 `pipeline/asset_store.py`（便于单元测试），`server.py` 仅做轻量 HTTP 路由分发（新增 `do_POST`、`do_PATCH`、`do_DELETE`）：

### 1. 服装资产接口（`/api/assets/wardrobe`）
- `GET /api/assets/wardrobe?character=all&slot=all&include_hidden=false`：返回内置 + 自定义聚合列表（带 `readonly: true|false`、`source`、`damage_material_class`、`archetype`、`preview_url`）。
- `POST /api/assets/wardrobe`：上传/创建自定义服装单品（支持 `multipart/form-data` 或 JSON+Base64，含草稿模式 `is_draft: true` 供后续 `#051` 看图生衣先试穿再转正）；若未提供 `sheet_surf`，自动调用 `pipeline/surface_map.py` 生成 `512×512` 无损 `sheet_surf.webp`（普通衣物 `glow_max=0`）。
- `PATCH /api/assets/wardrobe/<item_id>`：修改名称、标签、`archetype`/`part_id`、`damage_material_class`（对接 `#025`）、`hidden`、`favorite` 或将草稿 `commit` 转正。
- `DELETE /api/assets/wardrobe/<item_id>`：删除自定义单品（内置资产返回 403）。

### 2. 整套穿搭快照接口（`/api/assets/lookbooks`）
- `GET /api/assets/lookbooks?character=all`：列出已保存的命名穿搭预设（Lookbook）。
- `POST /api/assets/lookbooks`：保存当前舞台角色穿搭（各层激活款式 + 状态/滑块值 + 配色方案 + 头部/表情偏好，可选附带舞台截图缩略图）。
- `PATCH /api/assets/lookbooks/<id>` / `DELETE /api/assets/lookbooks/<id>`：改名、编辑标签、删除。

### 3. 动作与姿态资产接口（`/api/assets/actions`，全面兼容 `#046` / `#048` / `#049`）
- `GET /api/assets/actions?category=all`：返回内置 7 套动作（`readonly: true`）+ 用户自定义动作与姿态聚合列表。
- `POST /api/assets/actions/import`：统一导入清洗入口，支持以下 4 类来源并自动标准化为 `zoetrope_mixamo_52` 52 骨 `action.json`：
  1. **Zoetrope 标准动作 JSON**（校验 schema 后直接入库）；
  2. **Live 2.0 舞台凹造型 Pose JSON**（前端「将当前凹造型保存为动作/姿态」一键直传）：自动支持选项 **「叠加 48 帧 24 FPS 柔和呼吸循环」** 或 **「纯静态定格」**；
  3. **外部骨骼动捕文件（`.bvh` / `.vrma` / `.glb`）**：调用 `#046` 修复后的 `actions/importers.py`（A-Pose 静息系共轭重定向）+ `actions/anti_penetration_ik.py`（前臂扭转分摊 + 防穿模 IK + 双接地锁脚）；
  4. **单图/视频视觉提取 JSON（`SMPL-X` / `GVHMR` / `MediaPipe 3D`，直接承接 `#048` 与 `#049`）**：同走 `actions/importers.py` 清洗、可选呼吸合成或首尾 SLERP 循环，立即热入库。
- `PATCH /api/assets/actions/<action_id>`：重命名、改分类、开关 `loop` / `favorite` / `hidden`、改标签。
- `DELETE /api/assets/actions/<action_id>`：删除自定义动作（内置 7 套返回 403）。

---

## 四、舞台前端整合与交互（`web/asset_manager_controller.js` + `web/index.html`）

1. **独立「📦 资产库」工作台弹层 / 侧滑抽屉**（不挤爆现有右侧 4 抽屉，同时在顶栏、Drawer 01 衣橱头、Live 动作条提供一键直达入口），内含清晰三标签页：
   - **Tab 1 · 服装衣橱**：角色/槽位/来源/材质筛选 + 缩略图卡片网格 + 一键穿戴 + 手动上传正背画纸导入 + 改名/标签/换版型/改材质类（`woven_fabric` / `knit_sheer` / `leather_rigid`）/删自定义项 + 为 `#051` 预留「✨ 看图生衣」入口占位插槽。
   - **Tab 2 · 整套穿搭（Lookbooks）**：一键「保存当前造型」 + 缩略图套用 + 导出/导入 JSON + 删除。
   - **Tab 3 · 动作与姿态**：分类筛选（全部/待机/行走/手势/舞蹈/姿态/自定义）+ 一键「保存当前凹造型为姿态」（支持勾选微呼吸循环）+ 拖拽/上传 `.bvh` / `.vrma` / `.glb` / `SMPL-X` / `Pose JSON` 导入 + 点击即时播放预览 + 收藏（置顶显示到 Live 快捷动作栏）+ 改名/删除/导出 JSON。
2. **Live 2.0 实时 Overlay 热加载**：
   - `web/wardrobe_controller.js`：加载衣橱元数据时合并 `/api/assets/wardrobe` 自定义款式到对应 `layer.variants[]`（复用目标 `part_id` 的现有 3D GLB、52 骨权重、XPBD 物理与连续穿脱 Morph 滑块），新增/删除/切换后舞台零刷新热更新。
   - `web/live_stage_controller.js` + `web/live_gbuffer.js`：从 `/api/assets/actions` 合并加载内置 + 自定义动作（收藏项自动同步到 `#live-action-pills` 或扩展下拉选择器），导入或保存姿态后立即在当前角色上零烘焙可播，且小安/公主双角色通用。

---

## 五、前置依赖、并发边界与参考规范

- **前置依赖**：`#040`（舞台模块化）、`#046`（动作导入器 A-Pose 共轭 + 双接地锁脚，刚刚合入）
- **派发与并发说明**：
  - 本任务为可独立派发给其他对话 Agent 的完整底座任务；与 `#025`、`#027` 核心文件高度解耦（本任务只改 `server.py`、新增 `pipeline/asset_store.py` & `web/asset_manager_controller.js`、轻量接入 `wardrobe_controller.js` / `live_stage_controller.js` / `index.html` / `styles.css`，不触碰 `assets/live_parts/` GLB 重导）。
  - 落地后将直接解锁 **`#051`（舞台看图生衣工坊）**，并让 **`#048`（单图提取姿态）** 与 **`#049`（视频动捕）** 直接复用 `/api/assets/actions/import` 与舞台动作管理 UI，无需重复开发。
- **参考规范**：
  - `kb/zoetrope_stage_consolidation_and_modular_architecture.md`
  - `kb/zoetrope_stage3_design_to_3d_and_uv_rebaker_spec.md`
  - `kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md`
  - `kb/zoetrope_stage4_actions_watercolor_and_three_layer_spec.md`

## 交付验收清单
- [ ] 实现 `pipeline/asset_store.py` 与 `server.py` 本地 REST API（`/api/assets/wardrobe`、`/api/assets/lookbooks`、`/api/assets/actions` 及 `/import`），通过原子写盘、路径穿越拦截、内置只读 403 保护与 `surface_map.py` / `actions/importers.py` 集成单测
- [ ] 实现 `web/asset_manager_controller.js` 与舞台「📦 资产库」三标签页工作台（服装衣橱 / 整套穿搭 / 动作与姿态），实现手动传图换装、保存/恢复 Lookbook、保存当前凹造型为微呼吸动作、导入 `.bvh`/`.vrma`/SMPL-X/Pose JSON 并即时热加载
- [ ] 验证 Live 2.0 双角色（小安/公主）切换与热加载零 2D 预加载、Pass 1 `<= 8` 采样器不变、内置只读资产零污染，并通过后端 + 前端全量回归单测与浏览器实机验收

## 验证结论
1. **质量与功能验证**：
   - **后端与 HTTP REST 测试**：`.venv/bin/python -m unittest Tests/test_asset_manager_backend_050.py Tests/test_web_player.py -v` -> **Ran 15 tests in 3.869s — OK (15/15 passed)**（覆盖路径穿越/魔数/25 MiB 体积拦截、原子写盘、内置 403 只读保护、服装自动 `surface_map` 生成 `512×512` `glow_max=0` 与草稿转正、Lookbook CRUD、4 类动作来源导入与 `xiaoan_full` 防穿模 IK、multipart 与实时 HTTP CRUD）。
   - **前端与整合回归测试**：`.venv/bin/python -m unittest Tests/test_stage_consolidation.py Tests/test_asset_manager_web_050.py -v` -> **Ran 12 tests in 1.697s — OK (12/12 passed)**（验证 8 个新建/修改 JS 语法、纯函数 Overlay 合并与单款式晋升、8 步 Lookbook 恢复顺序、HTML 100% `<label for>` 配对与 `#051` 预留插槽、`player.js` 精确 46 exports / 34 `ZoetropeStage` 方法、Live 零 2D 预加载与 Pass 1 `<= 8 samplers`；并顺手恢复了被跨会话覆盖的 `#044` `LiveCamera` `4.0×` 缩放/平移行程）。
   - **实机服务联调验证（`http://127.0.0.1:18090` 已通过 `env-manager` 重启 `stage` 服务）**：直接对运行中服务完成全链路实测——`GET /api/assets/wardrobe` (200, 50 内置项)、`GET /api/assets/actions` (200, 7 内置项)、`DELETE` 内置动作返回 `403`、Lookbook POST/DELETE、Live Pose→48 帧呼吸循环 POST/GET(`Cache-Control: no-cache, no-store, must-revalidate`)/PATCH(`favorite=true`)/DELETE、Wardrobe 草稿 POST→自动 `512×512` `sheet_surf.webp`(`glow_max=0`)→PATCH(`commit=true`)→DELETE 全链路通过并清理干净。*(注：内置 `webview_browser` 工具当前会话存在宿主侧截图/HUD 未注入问题，页面可正常加载 `435` 交互节点，建议用户在浏览器直接体验 UI 交互验收。)*
2. **交付与环境流向**：本地 `/Users/kael/Projects/zoetrope` 已合并落地 `pipeline/asset_store.py`、`server.py`、`web/asset_registry.js`、`web/asset_manager_controller.js` 及接入更新的 `web/{live_gbuffer,wardrobe_controller,reel_engine,live_stage_controller,ui_bindings,player}.js`、`web/index.html`、`web/styles.css` 与 `Tests/test_asset_manager_{backend,web}_050.py`（原文件备份于 `/tmp/zoetrope_bak_050_{a,b}/`）；架构文档已沉淀至 KB `zoetrope_stage_asset_manager_050_spec.md`。
