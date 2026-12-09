---
id: botanist_studio_modular_workspace_app_010
title: 基于 AgentK 自由布局引擎独立构建 Botanist Studio 可视化工作台 (apps/botanist-studio)
status: in_review
priority: medium
tags:
- psy-garden
- botanist-studio
- tentacles
- workspace
- webgl
session: conversation://c468a85d-fdba-4b6b-bb4c-bc78726e5a57
---

## 背景与目标
在 `agent_k` 中新建独立应用 `apps/botanist-studio/`，基于 `@agent-k/core`（`ShoggothKernelProvider`、`AppSpecSchema / CanvasPropsSchema`、`LayoutResolver` + `inverseKinematics`）与 `@agent-k/tentacles`（`DraggableWindow`、`TentaclesOverlay`）重构 **Psy Garden Botanist Studio** 前端，解决原工作台一屏信息过载问题，支持用户手动拖拽/缩放/锚定布局、自由开关原子面板与切换场景预设。

- **开发期零侵入**：不改动 `psy_garden` 代码，通过 Vite dev proxy 直连同机 PVE `http://127.0.0.1:18087` 消费真实数据（383 株植物、36F 转盘、Surface Map、QA 门禁、2D 审核池与队列）；布局暂存本地 `localStorage` + `workspace.json` 导入/导出。
- **成熟后覆盖回 `psy_garden`**：交互打磨满意后，在 `psy_garden` 补上 `GET/POST /api/studio/workspace` 持久化接口，并将 `vite build` 静态产物覆盖至 `psy_garden/tools/studio_ui/` 由 `18087` 直接托管。
- **交接来源**：由 `psy_garden` 会话 `conversation://a36a61e0-2546-4e5d-8c00-e61076a33d48`（任务 `studio_v2_36f_and_surface_map_upgrade_073`，Commit `e3510d5`）整理交棒。

---

## 1. 数据源与 Vite Proxy 契约（零跨域直连 `psy_garden:18087`）
在 `apps/botanist-studio/vite.config.ts` 配置反向代理（`psy_garden` 与 `agent_k` 同在 PVE `Antigravity` 上运行）：
- `/api` -> `http://127.0.0.1:18087`
- `/assets` -> `http://127.0.0.1:18087`
- `/tools` -> `http://127.0.0.1:18087`

### 可直接复用的 `psy_garden` REST API 全集（源码见 `/root/Projects/psy_garden/tools/studio_services/`）
- **2D 审核与资产 (`assets_2d.py`)**:
  - `GET /api/candidates` / `GET /api/trash` / `GET /api/confirmed_candidates` / `GET /api/assets`
  - `POST /api/process`（支持 `queue_video36`, `auto_prep_video36`）、`POST /api/delete_candidate`、`POST /api/restore_trash`、`POST /api/purge_trash`、`POST /api/toggle_confirm_candidate`、`POST /api/set_assets_enabled`、`POST /api/remove_asset`、`POST /api/reslice_asset`、`POST /api/reslice_batch`
- **36F 转盘与 QA 门禁 (`video36.py`)**:
  - `GET /api/video36/list`（返回 `published_ids`, `qa_counts`, `surface_counts`, `queue_ids`, `unbuilt_2d_count`, `items[]`，每项含 `has_atlas`, `has_surface_map`, `surface_*`, `qa_status`, `qa_reasons`, `cell_w`, `asset_domain`, `in_queue`, `files` 等；支持纯 36F / 非植物资产）
  - `GET /api/video36/file/<plant_id>/<filename>`（已放行 `atlas_36.webp`, `atlas_36_surf.webp`, `surface_preview_sheet.jpg`, `f0_semantic_map.png`, `ref_000_vs_180_check.jpg`, `video_36_contact_sheet.jpg`, `raw_preview_36.jpg`, `ref_*.png`, `flow_prompts.*`）
  - `GET /api/video36/jobs` / `GET /api/video36/jobs/<job_id>`
  - `POST /api/video36/run`、`POST /api/video36/reslice`（5s 翻转方向/切抠图快修）、`POST /api/video36/qa_audit`、`POST /api/video36/publish`、`POST /api/video36/publish_batch`、`POST /api/video36/upload_mp4`
- **Surface Map 多材质切层 (`surface_map.py`)**:
  - `GET /api/video36/surface/profiles`（返回 `profiles: [botanical, prop, character]`、256×2 `material_lut`、`material_preview_rgb`、`slot_preview_rgb`、`mood_presets: {natural, moonlight, autumn, dream}`）
  - `POST /api/video36/surface/run`（单株 `plant_id` 或批量 `plant_ids[]` + `backend: gemini_flow|heuristic` + `profile` + `force_refresh`）
- **36F 待生产队列 (`video36_queue.py`)**:
  - `GET /api/video36/queue`、`POST /api/video36/queue`（`action: add|remove`）、`POST /api/video36/queue/prep_batch`

---

## 2. 建议拆解的 7 个原子 Widget 与场景预设（解决信息过载）
通过 `ShoggothKernelProvider` 事件总线（如 `asset:select`, `surface:paletteChange`, `job:started`, `preview:bgChange`）解耦通信，配合底/顶极简 Dock 控制显隐与「🔒 锁定使用 / ✋ 手动布局」切换：
1. `AssetBrowser`：极简资产列表（缩略图 + 名称 + 状态小圆点，点击仅触发 `asset:select`）
2. `TurntableStage`：440px Retina 36F 转盘主舞台（复用 `/root/Projects/psy_garden/tools/studio_ui/surface_webgl.js` 封装为 React 组件；支持暗橄榄底 `#6D674E`、`Albedo / Oklab / R / G / B / A` 通道切换与枢轴叠加）
3. `SurfacePalette`：Oklab 4 预设 + 槽位取色器 + Soul Glow + 单株 Surface Map 切层触发（可 `anchor` 锚定在 `TurntableStage` 侧边随动）
4. `QaRepair`：QA 告警原因 + 5s 本地快修（翻转方向/切换抠图）+ 单株发布开关
5. `Review2D`：2D 原图审核/回收站 + 入库并推送 36F 队列
6. `BatchQueue`：待 36F 生产队列 + 批量 Prep / 批量切层 / 批量发布（收拢所有低频批量动作）
7. `JobConsole`：实时任务日志窗（平时收成状态点，需要时展开）

内置场景工作区预设（`workspace.json` 遵循 `AppSpecSchema / CanvasPropsSchema`）：
- `2D 审图`（`Review2D` + `BatchQueue`）
- `36F 质检`（`AssetBrowser` + `TurntableStage` + `QaRepair`）
- `材质调色`（`AssetBrowser` + `TurntableStage` + `SurfacePalette`）
- `自定义布局`（自由拖拽/缩放/锚定并持久化）

---

## 3. 关键技术避坑铁律
1. **WebGL 无损解码 `atlas_36_surf.webp`（严禁 Canvas 2D `getImageData`）**：`A` 通道存储 `Soul_Glow`，树干/非发光叶片处 `A == 0`，必须保留 `surface_webgl.js` 中的 `fetch -> blob -> createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })` + `gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false)` + `gl.NEAREST` 4-tap LUT 查表机制。
2. **遵守 `agent_k` 自身架构与墓地规范**：
   - 使用 `LayoutResolver` + `inverseKinematics` 写回 `{ cx, cy, anchor }` 时同步更新 `c.canvas`（见 `kb/knowledge_relative_center_anchor_physics.md`）。
   - 统一 React / `@types/react` 版本防 TS2786 冲突；构建/校验使用 `tsc --noEmit` 严禁在 `src/` 产出散落 `.js` 文件污染 Vite/Rollup。
   - PVE 启动 Vite dev server 必须绑定 `--host 0.0.0.0`。

## 实施进度日志
- **技术审计完成**: 已核验 `agent_k` (`AppSpecSchema`, `LayoutResolver`, `inverseKinematics`, `TentaclesOverlay`, `DraggableWindow`, `ShoggothKernelProvider`) 与 `psy_garden` (`http://127.0.0.1:18087` 在线，`surface_webgl.js` 与 `studio_services/*.py` 契约)，并通过 `kb_audit` 双库审查。
- **阶段 1 派发**: 启动 PVE Mode C (`pve_watchdog.sh`) 构建 `apps/botanist-studio/` 脚手架、Vite 代理、类型化 API 客户端、无损 440px Retina WebGL 渲染器与自由布局底座。

- **阶段 1 完成 (`botanist_studio_stage1`)**: 已创建 `apps/botanist-studio/` 脚手架、React 18 + Tailwind v3 隔离依赖、`tsconfig.json` (`noEmit: true`)、`vite.config.ts` (`/api`, `/assets`, `/tools` -> `127.0.0.1:18087`)、完整类型化 `studioApi.ts`、`SurfaceWebGLRenderer.ts`（无损解码 + 440px Retina + `dispose()`）、`AppSpec` + `LayoutResolver` + `TentaclesOverlay` 双模式画布、Dock 与基于 `DraggableWindow` 的 `JobConsoleWindow`，已同步至 Mac 且通过编译。
- **阶段 2 派发 (`botanist_studio_stage2`)**: 开始全面实现 7 个原子 Widget 业务交互、缩略图路径适配与 PVE 实机联调验收。

## 验证结论
1. **质量与功能验证**：
   - `npx tsc --noEmit`（于 `/root/Projects/agent_k/apps/botanist-studio`）：退出码 `0`（`TSC_OK`），`find src -name '*.js'` 输出为空。
   - `npm run build -w @agent-k/botanist-studio`（`tsc --noEmit && vite build`）：退出码 `0`，3591 模块转换完成，产物 `dist/index.html` (`0.73 kB`)、`dist/assets/index-CzPpe2Dk.css` (`27.84 kB`)、`dist/assets/index-BpOFCRFz.js` (`919.95 kB`)，耗时 `4.16s`。
   - PVE 临时 Vite 服务（`127.0.0.1:5178`）直连 `http://127.0.0.1:18087` 实测：`GET /`、`GET /api/video36/list`、`GET /api/video36/surface/profiles`、`GET /api/video36/file/plant_0099/atlas_36_surf.webp`、`GET /assets/plants/plant_0000/01/layer_green.png` 均返回 `HTTP 200`；临时进程已清理释放端口。
2. **交付与环境流向**：
   - 新增独立应用 `/root/Projects/agent_k/apps/botanist-studio/`（已通过 Mutagen 双向同步至 Mac `/Users/kael/workbench/agent_k/apps/botanist-studio/`），`psy_garden` 源码零修改；暂未自动提交 Git、未启动常驻预览服务，等待公主验收确认。

- **需求扩展（父子作用域嵌套布局）**: 公主确认在复杂面板（`TurntableStage`, `SurfacePalette`, `QaRepair`, `BatchQueue`）中引入「父框内自由坐标」嵌套能力——父组件在主画布自由排布，子组件被物理限制在父组件内框边界内自由拖拽/缩放，绝不溢出父框。
- **阶段 3A 派发 (`botanist_studio_nested_core`)**: 扩展 `@agent-k/core` (`children` 递归 Schema + 边界夹钳工具与单测) 与 `@agent-k/tentacles` (`TentaclesOverlay` 支持 `bounds / snappable / rotatable / data-subcanvas-view`)，并在 `apps/botanist-studio` 实现通用 `SubCanvasContainer` 与父子钻取编辑引擎。

- **阶段 3A 完成 (`botanist_studio_nested_core`)**: 已升级 `@agent-k/core`（`ComponentInstance.children` 递归 Schema 与 `clampBoxToBounds` / `clampChildCanvasToBounds` 边界夹钳及单测）、升级 `@agent-k/tentacles`（`TentaclesOverlay` 支持 `bounds` / `snappable` / `rotatable` / `[data-subcanvas-view="true"]` 及起点几何初始化），并完成 `SubCanvasContainer` 与 `WorkspaceCanvas` 父子钻取排版引擎。
- **阶段 3B 派发 (`botanist_studio_nested_widgets`)**: 将 `TurntableStage`、`SurfacePalette`、`QaRepair`、`BatchQueue` 4 个复杂面板拆分为父内预制子组件，接入独立上下文与 `v2` 存储迁移，并在 `5178` 验证父子嵌套自由布局与边界夹钳。

- **阶段 3A & 3B 验收结论（父子嵌套受限自由坐标）**：
  1. **质量与功能验证**：
     - `@agent-k/core`：`npm test -- --run` -> `4 test files passed, 36 passed`（含 `tests/LayoutResolver.test.ts` 24 个用例）；`npm run build` (`tsc && vite build`) 通过。
     - `@agent-k/tentacles`：`npx tsc --noEmit` 与 `npm run build` 通过（`dist/tentacles.js 885.98 kB`）。
     - `@agent-k/botanist-studio`：`npx tsc --noEmit` 与 `npm run build` 通过（3592 模块转换，`dist/assets/index-NlrfyGJF.js 949.33 kB`）；`core/src`、`libs/tentacles/src`、`apps/botanist-studio/src` 下零 `.js` 产出。
     - PVE `0.0.0.0:5178` 预览服务已清理 `.vite` 缓存重启，实测 `http://172.16.51.19:5178/`、`/src/components/SubCanvasContainer.tsx`、`/api/video36/list` 均返回 `HTTP 200`。
  2. **交付与环境流向**：
     - 更新 `core/src/schema/app_spec.ts`、`core/src/framework/LayoutResolver.ts`、`libs/tentacles/src/TentaclesOverlay.tsx` 及 `apps/botanist-studio/` 4 个复杂面板父子组件化，`psy_garden` 源码零修改，等待公主在线体验验收。
