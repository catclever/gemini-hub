---
id: in_stage_image_to_garment_studio_051
title: 舞台内 AI 看图生衣工坊（参考图解析 × UV 正背画纸生成 × 草稿试穿入库）
status: completed
priority: high
tags:
- image-to-garment
- ai-generation
- wardrobe
- pipeline
- live-2.0
session: conversation://8a6ac7ad-5f71-4034-be92-f200ea10fe79
---

# 舞台内 AI 看图生衣工坊（参考图解析 × UV 正背画纸生成 × 草稿试穿入库）

> **任务定位（卡 B · 后续由本对话承接执行）**：依托 **`#050`（舞台统一资产管理平台）** 提供的可变衣橱注册表、草稿/转正 REST 接口与 Live 2.0 Overlay 热加载底座，在 Zoetrope 舞台内落地完整的 **「上传服装参考图 → AI 解析版型与材质 → 生成规范正背赛璐璐画纸 → 舞台 360° 实时草稿试穿 → 一键保存入库」** 闭环。

---

## 一、核心设计原则

1. **双轨生成，主路径优先**：
   - **轨 1（主力默认，覆盖 ~90% 日常服装，秒级上身）**：复用 Zoetrope 现有 18 层槽位、29 个标准 3D 部件网格与 9 大物理版型（`#021`/`#029`），AI 仅需解析版型/材质并按目标部件 UV 模板生成 **1 张 `1024×1024` 正背双栏可读画纸**，自动伴生 `512×512` `Surface Map`。生成的衣物**零成本直接继承** 52 骨 DQS 蒙皮（`#045`）、60Hz XPBD 悬垂布料（`#037`）、`#030` 层间防穿模壳层与全套 0–100% 撩起/半褪/褪至脚踝连续穿脱滑块（`#034`/`#043`）。
   - **轨 2（可选进阶钩子，针对夸张异形立体廓形）**：在工坊内预留「导入异形 3D `.glb`」入口，复用 `#010` 的 `pipeline/exotic_track.py` + `pipeline/uv_rebaker.py`（glTF 缝焊接 + 正背双栏 Cycles 重烘焙，macOS Blender 5.0 强制 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1`），作为 `custom_mesh` 单品提交至 `#050` 资产库。
2. **草稿先试穿，满意再入库（Draft → Live Preview → Commit）**：
   - 每次生成结果先以 `is_draft: true` 形态热挂载到 Live 2.0 舞台角色身上，支持 360° 旋转、切换动作、拉动穿脱滑块检验效果；用户可一键「换绑定版型 / 微调提示词重绘 / 修正材质分类」，确认满意后才点击「保存到衣橱」正式转正，杜绝垃圾试错文件塞爆衣橱。
3. **凭据隔离与服务端异步不阻塞**：
   - API Key（默认读取服务端环境变量 `GEMINI_API_KEY`）严格留在后端进程中，**严禁暴露给前端 JS 或写入任何前端/仓库文件**；采用可插拔 Provider 抽象（默认 Gemini API，可平滑扩展其他生图或 Colab 后端）。
   - 生成耗时操作走服务端后台线程任务队列，前端轮询状态并展示分阶段进度条，确保舞台 WebGL2 保持 60 FPS 不卡顿。

---

## 二、后端生成管线设计（`pipeline/garment_gen.py` + `server.py` 异步任务路由）

### 1. 异步任务 API（`/api/garment-gen/jobs`）
- `POST /api/garment-gen/jobs`：接收参考图（支持真人穿搭、二次元立绘、平铺商品图）、目标角色（`xiaoan` / `kaelina` / `both`）、可选手动指定槽位/版型与补充风格词 → 校验图片并返回 `{ job_id, status: "queued" }`。
- `GET /api/garment-gen/jobs/<job_id>`：返回当前阶段（`analyzing` → `generating_sheet` → `building_surface_map` → `draft_ready` / `failed`）、识别出的元数据（`slot`、`part_id`、`archetype`、`damage_material_class`、`suggested_name`、`cutout_notes`）及草稿资产 `draft_item_id`。
- `POST /api/garment-gen/jobs/<job_id>/cancel`：取消进行中的任务并清理临时草稿。

### 2. 轨 1 三步流水线（`pipeline/garment_gen.py`）
1. **Step 1 · 多模态视觉解析（VLM）**：
   - 解析参考图服装结构，输出严格 JSON：
     - 目标槽位（`top` / `bottom` / `outerwear` / `inner_top` / `underwear_top` / `underwear_bottom` / `legwear` / `footwear` 等，支持连衣裙自动映射到 `one_piece` 隐去下装规则）；
     - 最佳匹配 3D 模板 `part_id` 与物理版型 `archetype`；
     - 自动推断 **`damage_material_class`**（`woven_fabric` / `knit_sheer` / `leather_rigid`），直接对齐 `#025` 分材质划痕路由矩阵；
     - 建议中文命名、配色标签、领口/袖长/裙摆透明裁切说明及背面补全描述。
2. **Step 2 · UV 模板引导正背画纸重绘（Image Gen + 后处理）**：
   - 加载目标 `part_id` 的规范正背 UV 掩码轮廓图（左半正面 `[0.04..0.46]` / 右半背面 `[0.54..0.96]`，中缝 `>= 20px`），结合参考图与统一清透赛璐璐画风指令生成 `1024×1024` 双面平铺画纸；
   - 执行自动后处理管线：按需 Alpha 裁切（适配短袖/露肩/短裙等细节轮廓）、**`>= 16px` 离散/暖色边缘外扩**防 UV 接缝溢白、确保 **`Straight-Alpha`（兼容 `UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`）**，输出 `sheet_albedo.webp`。
3. **Step 3 · 表面材质图自动生成与草稿注册**：
   - 调用现成 `pipeline/surface_map.py` 自动产出 `512×512` 无损 `RGBA8` `sheet_surf.webp`（写入对应 `R=Material_ID`、`G=Color_Slot`、`B=Ink_Protect` 赛璐璐暗墨护线，普通衣物严格保持 `A=Soul_Glow=0`）；
   - 调用 `#050` 的 `pipeline/asset_store.py` 写入草稿单品（`is_draft: true`，附带 `ref_input.png` 方便对照）。

---

## 三、舞台前端「看图生衣」工坊 UI（接入 `#050` 资产库）

- 在 `#050` 的「📦 资产库 → 服装衣橱」标签页激活 **「✨ 看图生衣」** 面板（独立模块 `web/garment_gen_controller.js`）：
  1. **上传区**：支持点击选择、拖拽或 `Ctrl/Cmd+V` 直接粘贴参考图；提供「自动识别 / 手动指定槽位与版型」开关及风格补充提示词。
  2. **进度与解析回显**：展示 VLM 识别出的服装类型、绑定 3D 版型与材质标签（如 `水手服上衣 · pullover_top · 机织布料`），允许用户在生成前或重绘时手动覆盖。
  3. **Live 2.0 草稿实时试穿条**：草稿就绪后自动穿到当前舞台角色身上（可 360° 自由旋转、切动作、拉动 Drawer 01 穿脱滑块验证防穿模效果）；底部提供 **「💾 保存到衣橱（转正）」**、**「🔄 微调重绘」**、**「丢弃草稿」** 三个清晰动作。
  4. **可选异形 3D 导入折叠区**：支持上传本地/Colab 生成的 `.glb` 并触发 `exotic_track.py` / `uv_rebaker.py` 重烘入库。

---

## 四、前置依赖、协同关系与参考规范

- **强前置依赖**：`stage_asset_manager_wardrobe_and_actions_050`（卡 A 必须先落地，提供 `pipeline/asset_store.py`、草稿/转正 REST 接口与 Live 2.0 Overlay 热加载钩子）
- **可选协同**：`material_aware_layered_scratch_matrix_025`（本任务自动输出的 `damage_material_class` 无需等 `#025` 即可写入元数据，待 `#025` 落地后生成的黑丝/皮衣/布衣自动获得对应战损表现）
- **开发验证要点**：单测覆盖 Mock Provider 下的全链路（上传校验 → 异步任务状态机 → UV 外扩与 Straight-Alpha / `surf` 校验 → 草稿热加载 → 转正/丢弃清理），以及真实 Gemini API 端到端实测生成 1~2 件参考图服装并在 Live 2.0 舞台完成穿脱滑块与 360° 验视。
- **参考规范**：
  - `kb/zoetrope_stage3_design_to_3d_and_uv_rebaker_spec.md`
  - `kb/zoetrope_garment_affordance_and_taxonomy_spec.md`
  - `kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md`
  - `kb/zoetrope_stage_consolidation_and_modular_architecture.md`
  - `kb/graveyard/blender5_macos_metal_binary_archive_uaf_race.md`

## 交付验收清单
- [ ] 实现可插拔 Provider 架构与默认 Gemini API 后端（`pipeline/garment_gen.py`：VLM 解析 + UV 引导正背画纸重绘 + `>=16px` 外扩后处理 + `surface_map.py` 联动 + `damage_material_class` 自动打标）
- [ ] 在 `server.py` 实现非阻塞 `/api/garment-gen/jobs` 异步任务队列、草稿托管与取消清理（API Key 仅服务端读取，零前端泄露）
- [ ] 实现 `web/garment_gen_controller.js` 并接入 `#050` 资产库 UI，跑通「上传/粘贴参考图 → 进度反馈 → Live 2.0 舞台 360° 草稿试穿与滑块检验 → 换版型/重绘 → 一键转正入库」全闭环
- [ ] 补齐 Mock 全链路单元测试与至少 1 套真实参考图端到端生成上身实测验收（含 Pass 1 `<= 8` 采样器与零 2D 重烘核验）

## 验证结论
1. **质量与功能验证**：
   - **合并后唯一一次全量回归（含 `#051` + `#050` + `#041` + `server` 本地 HTTP 环回）**：`.venv/bin/python -m unittest Tests/test_garment_gen_backend_051.py Tests/test_garment_gen_web_051.py Tests/test_asset_manager_backend_050.py Tests/test_asset_manager_web_050.py Tests/test_stage_consolidation.py Tests/test_web_player.py -v` -> **Ran 36 tests in 16.586s — OK (36/36 passed, 0 errors, 0 failures)**。
     - 覆盖：真实 `top_sailor_blouse.glb` / `bottom_skirt_a_line.glb` 纯 Python `TEXCOORD_0` UV 模板栅格化、Straight-Alpha + `>=16px` 接缝扩张与 `<16` 透明裁切阈值、`GeminiGarmentProvider` `v1beta/interactions` 请求结构与零 API Key 泄露、`GarmentGenJobManager` 全生命周期（入队/解析/生图/Surface Map `glow_max=0`/草稿转正/取消清理/缺失 Key 报错/异形 GLB `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1`）、`node --check` 语法、100% `<label for>` A11y 配对、`#asset-studio-gen-slot` 保留、`player.js` 精确 46 exports / 34 `ZoetropeStage` 方法与 Live 2.0 零 2D 预加载回归。
   - **实机运行服务联调（清理占用 `18090` 的旧进程 PID 91999 并通过 `env-manager` 重新拉起 `stage` 服务 `http://127.0.0.1:18090`）**：
     - `GET /api/garment-gen/status` -> `200`（`api_key_configured: False`, `vlm_model: gemini-helium`, `image_model: gemini-nano-banana-3`, `providers: ['auto', 'gemini', 'local_preview']`）；
     - `POST /api/garment-gen/jobs` (`local_preview`) -> `202` → 轮询至 `draft_ready` → 实测拉取 `sheet_albedo.webp` (`34,402 B`) 与 `sheet_surf.webp` (`12,590 B`, `Cache-Control: no-cache, no-store, must-revalidate`) 均 `200` → `DELETE /api/assets/wardrobe/<draft_id>` `200` 清理干净。
     - *说明*：当前本机环境变量尚未配置 `GEMINI_API_KEY`，待用户在服务端环境或仓库根目录 `.env.local` 配置 `GEMINI_API_KEY` 后即可直接启用真实 Gemini AI（`gemini-helium` + `gemini-nano-banana-3`）端到端生衣。
2. **交付与环境流向**：
   - 新增模块：[pipeline/garment_gen.py](file:///Users/kael/Projects/zoetrope/pipeline/garment_gen.py)、[web/garment_gen_controller.js](file:///Users/kael/Projects/zoetrope/web/garment_gen_controller.js)、[Tests/test_garment_gen_backend_051.py](file:///Users/kael/Projects/zoetrope/Tests/test_garment_gen_backend_051.py)、[Tests/test_garment_gen_web_051.py](file:///Users/kael/Projects/zoetrope/Tests/test_garment_gen_web_051.py)；
   - 合并更新：`server.py`、`web/index.html`、`web/styles.css`、`web/player.js`、`web/ui_bindings.js`（原文件备份于 `/tmp/zoetrope_bak_051/`，临时 `_task_051` 草稿已清理）；
   - 架构规范已沉淀至 `kb/zoetrope_in_stage_image_to_garment_studio_051_spec.md`，当前任务置为 `in_review` 待用户在浏览器舞台实机验收。

### `#053–#057` 新物理兼容复核与顺手收口（2026-12-24）
- **兼容复核**：在 `#053–#057`（稳健权重迁移 + A/A+/B 三档受限 XPBD + 通用肢体顶起布料）全部合入后，复跑 `Tests/test_garment_gen_web_051.py` + `Tests/test_asset_manager_web_050.py` + `Tests/test_stage_consolidation.py`（**16/16 OK, 2.368s**）及 `test_garment_gen_backend_051` `test_01–04`（**4/4 OK, 4.170s**），确认 `#051` 生成的自定义单品零改动自动命中目标 `partId` 的三档物理与 `#057` 顶起机制。
- **顺手收口**：
  1. `pipeline/garment_gen.py`：`build_part_uv_template` 的 `_UV_TEMPLATE_CACHE` 键纳入 `glb_mtime_ns`，后续重导 GLB 无需重启 `server.py` 即可自动刷新 UV 掩码；
  2. `web/index.html`：修正 `#garment-gen-exotic-details` 标题错字（`重烘培` → `重烘焙`）；
  3. 验证：`.venv/bin/python -m unittest Tests.test_garment_gen_backend_051.TestGarmentGenBackend051.test_01_uv_template_rasterizer_real_glbs_and_fallback Tests/test_garment_gen_web_051.py -v` -> **Ran 5 tests in 0.772s — OK**；已通过 `env-manager` 重启 `stage` 服务。

- **安全补充（2026-12-29）**：`.gitignore` 新增 `.env`、`.env.local`、`.env.*.local`，防止服务端 `GEMINI_API_KEY` 误提交；完成 `alist:/115/Drawer/dresses/` 样图拉取及 `local_preview` 双草稿（`custom_underwear_top_b1bcc427` / `custom_inner_top_d3d80ec6`）链路实测。

- **配置入口补充（2026-12-29）**：创建服务端密钥模板 `/Users/kael/Projects/zoetrope/.env.local`（空 `GEMINI_API_KEY=`，已在 `.gitignore` 忽略），并通过 `env-manager` MCP 注册置顶配置项 `zoetrope/env-local`。

### 真实 Gemini API 端到端 4 连测与 Live 2.0 实机试穿验收（2026-12-29）
- **配置确认**：`GET /api/garment-gen/status` → `200`（`api_key_configured: True`, `vlm: gemini-helium`, `img: gemini-nano-banana-3`, `default_provider: gemini`）；
- **4 张真实参考图（来自 `alist:/115/Drawer/dresses/`）全自动 `auto_detect=True` 4/4 成功**：
  1. `01` `custom_underwear_top_7d711193` **紫蕾丝黄边挂脖文胸**（`underwear_top` / `underwear_bralette` / `knit_sheer` / `cutout_alpha=True`）— **42.1s**；
  2. `02` `custom_inner_top_902003fc` **天蓝色扭结抹胸上衣**（`inner_top` / `inner_top_tube_top` / `woven_fabric`）— **56.2s**；
  3. `03` `custom_legwear_1a8859cb` **烟墨晕染网纱小腿袜**（`legwear` / `legwear_overknee_socks` / `knit_sheer`）— **52.2s**；
  4. `04` `custom_top_e8763d10` **浅粉交叉挂脖一字肩短衣**（`top` / `top_fitted` / `woven_fabric`）— **72.2s**。
- **Chrome WebGL2 真实 UI 试穿验证**：复用 `Tests/visual_regression_harness.py:SimpleCDPClient` 通过资产库真实「一键穿戴」按钮全部上身成功（Front `0°` / 3/4 `38°` / Back `180°` 拼图已目视审查）；4 件均暂保留 `is_draft: true` 待用户决定转正或丢弃。
- **目视发现的可选微调点**：(1) `01`/`02` 背面 `x=0` 中缝因生图边缘描边留有极细暗线，后续可在生图 prompt 中明确 `no dark outline along side/center seam borders`；(2) 交叉挂脖 / 一字肩落袖受限于复用直肩带/吊带模板网格（符合 `#051` 轨 1 预期，夸张新廓形走 `#052` Colab 3D 轨）。

- **提示词防背面中缝细线优化（2026-12-29）**：更新 `pipeline/garment_gen.py:_build_sheet_prompt`，显式禁止在 UV 外轮廓与侧/中包裹接缝处绘制深色描边线（`NO dark outline or border stroke along the outer UV island silhouette edges or side/center wrap seams`），单测 `test_03_gemini_provider_interactions_payload_and_zero_key_leak` 通过（`1/1 OK`）。
