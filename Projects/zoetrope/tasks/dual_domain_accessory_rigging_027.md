---
id: dual_domain_accessory_rigging_027
title: 双域饰品挂点体系：头面颈 2D 语义挂点与躯干四肢 3D 外壳贴合
status: completed
priority: high
tags:
- accessories
- dual-domain
- 2d-head
- rigging
session: conversation://9d735e0d-c8f1-486a-846e-5e8b10b7171d
---

# 通用饰品挂点体系 Phase 1：标准 3D 挂点底座、内置饰品校准与自定义 GLB 运行时挂载（`#027` 重定位版）

## 架构重定位说明
经对 `#047`、`#050`、`#051`、`#052` 与 `#053–#057` 现网架构实测评估，原 `#027`「逐件手写 Blender 程序几何 + 强捆绑 2D 多视角手绘饰品贴片 + 旧 k-NN 权重传递」已不适用于后续**通用饰品体系**。本任务正式重定位为 **通用饰品挂点体系 Phase 1（底座 + 现有饰品校准止血 + 打通自定义 3D GLB 最后一公里）**；同域多件叠戴、选挂点导入交互与（可选）舞台实时微调拆分至 Phase 2 独立任务。

## 核心交付目标
1. **角色侧标准 3D 语义挂点清单（`sockets_3d`）**：
   - 新增纯 Python 模块 `parts/accessory_sockets.py`（零 `bpy` 依赖），直接基于角色真实渲染资产 `anime_head_3d.glb` 与收细后 `body_base.glb` 自动提取 18 个跨角色标准 3D 语义挂点（头面域 `head_crown` / `head_nose_bridge` / `head_temple_l/r` / `head_ear_l/r` / `head_back_hair`；颈躯腰背域 `neck_mid`（含收细椭圆半轴 `rx, rz`）/ `clavicle_center` / `upper_back` / `waist_back` / `waist_front` / `waist_side_l/r`；四肢手持域 `hand_r_grip` / `hand_l_grip` / `wrist_l/r` / `ankle_l/r`）。
   - 写入 `assets/live_parts/live_parts_index.json` 中 `xiaoan_full` 与 `kaelina_curvy` 预设的 `sockets_3d`（完整保护现有 `anime_head_3d` 元数据不被覆盖）。
2. **修复刚性饰品着色 Bug & 项圈细颈同步（`web/live_gbuffer.js`）**：
   - 显式区分刚性饰品与服装网格，修复 `headwear`/`face_acc`/`hair_ornament`/`neckwear`/`prop` 因 `partIdCode == 6` 误吃上衣 `reanchorStrength`、`layerClearanceBias` 与 14 胶囊/椭球躯干推挤的 Bug。
   - 让 `neckwear` 在 `3d_anime` 模式下与 `body_base` 同步执行 `u_bodyNeckSlim` 径向收细，同时兼容 `2d_multiview` 3D 连续脖颈（一套 3D 项圈双模式通用零悬浮/零穿模）。
   - 保持 Pass 1 严格 `<= 8 samplers`、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`、DAG 无环依赖。
3. **内置饰品迁移至真实地标校准与 `#054` 权重对齐**：
   - 基于双角色 `anime_head_3d.glb` 真实表面地标与 `sockets_3d` 重校准 `headwear_witch_hat`、`face_acc_glasses`、`hair_ornament_ribbon`（单骨绑定 `mixamorig:Head`，跟随 `anime_head_scale`，彻底消除 5.5–7.8 cm 错位与穿发），同步校准 `neckwear_ribbon_choker`、`tail_fox_fluffy`、`prop_teacup` 及 `gloves_fingerless`（四肢贴身饰品对齐 `#054` 稳健权重迁移求解器与 DQS，禁用旧 k-NN）。
   - 为每个饰品在 `live_parts_index.json` 写入标准 `accessory_rig` 元数据（`mode` / `socket_id` / `follows_head_scale` / `follows_neck_slim` / `spring_hint`）。
4. **打通 `#050`/`#051`/`#052` 自定义 3D `.glb` 饰品运行时挂载**：
   - 扩展 `pipeline/asset_store.py` 与 `web/asset_registry.js` 支持可选 `socket_id` 与 `accessory_fit`（`offset_m`, `rotation_deg`, `scale`, `anchor_mode`, `fit_by_character`，100% 向后兼容）。
   - 在 `web/live_gbuffer.js` 与 `web/live_stage_controller.js` 真正接通 `customGlbUrl` 实时加载：任意静态无蒙皮外部 `.glb` 或已绑骨 `.glb` 均可按 `socket_id` 自动归一化尺寸/锚点并刚性挂载至宿主骨骼，走现有 Live 2.0 G-Buffer 赛璐璐与锁墨着色（零额外采样器），保留 `2d_multiview` 轻量兼容与 `gl.depthMask(true)` 不变量。
5. **自动化单测 + 无头 Chrome WebGL2 双角色实机视觉验收**：
   - 严守 `web/player.js` 46 named exports、`window.ZoetropeStage` 34 冻结方法、Live 2.0 零 2D 预加载、100% `<label for>` 与零正 `tabindex`。
   - 运行无头 Chrome 渲染双角色全套校准饰品（正面/侧颜/大俯仰/动作态 + 外部无蒙皮自定义 `.glb` 挂点挂载实测图）并逐张目视审查。

## 关联规范与防坑红线
- `kb/zoetrope_stage_asset_manager_050_spec.md`
- `kb/zoetrope_in_stage_image_to_garment_studio_051_spec.md`
- `kb/zoetrope_garment_deformation_overhaul_spec.md`
- `kb/zoetrope_stage_consolidation_and_modular_architecture.md`
- `kb/zoetrope_hunyuan3d_fullhead_dynamic_expr_036.md`
- `kb/zoetrope_head_only_2d_art_and_3d_neck_spec.md`
- `kb/graveyard/blender5_macos_metal_binary_archive_uaf_race.md`（Blender 导出必设 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1`，增量导出必传 `--parts` 保护 `anime_head_3d`）
- `kb/graveyard/garment_heuristic_patch_stacking_and_blind_test_pitfalls.md`（严禁旧 k-NN，必须通过 Chrome 视觉验收）

## 交付验收清单
- [ ] `parts/accessory_sockets.py` 实现 18 个标准 3D 挂点自动提取，并写入双角色 `live_parts_index.json` 的 `sockets_3d`
- [ ] `web/live_gbuffer.js` 修复刚性饰品误吃上衣重锚定/椭球推挤 Bug，并打通 `neckwear` 与 `u_bodyNeckSlim` 双模式同步
- [ ] 双角色内置饰品（眼镜/巫师帽/发卡/项圈/手套/狐尾/茶杯）完成真实 `anime_head_3d`/细颈/手掌校准与 `accessory_rig` 标注
- [ ] 打通 `#050`/`#052` `customGlbUrl` 任意外部 3D `.glb` 饰品按 `socket_id` 运行时自动挂载与渲染（含 `2d_multiview` 平滑兼容）
- [ ] 全量后端/前端单测通过 + 无头 Chrome 双角色实机视觉验收拼图通过审查

---

## 验证结论（Phase 1 · 双轨实证验收）

### 1. 质量验证（自动化单测 + 无头 Chrome 实机视觉验收）
- **Track A 后端挂点与校准测试**：
  - `.venv/bin/python -m unittest Tests.test_accessory_sockets_027 -v` → **10/10 PASS** (`2.587s`，覆盖 20 项挂点提取、公主高马尾排除、双模式项圈 0 穿模、GLB 二进制属性无损回写、`< 0.5 mm` 二次幂等性及 `AssetStore` 挂点/微调校验)
  - `.venv/bin/python -m unittest Tests/test_live_assets_exporter.py -v` → **16/16 PASS**
  - `.venv/bin/python -m parts.accessory_sockets --live-parts-root assets/live_parts --apply` → 已成功写入双角色 `sockets_3d` / `accessory_rig` 并校准 `headwear_witch_hat` / `face_acc_glasses` / `hair_ornament_ribbon` / `neckwear_ribbon_choker`（`xiaoan_full` 项圈 3D/2D 侧隙 `2.39 mm / 3.32 mm` `0` 穿模；`kaelina_curvy` 头冠排除高马尾回落至 `Y=1.74361`，项圈 3D/2D 侧隙 `2.61 mm / 2.91 mm` `0` 穿模）
- **Track B 前端运行期与跨模块回归测试**：
  - `.venv/bin/python -m unittest Tests.test_accessory_runtime_027 -v` → **7/7 PASS** (`0.929s`，验证 `GET /api/assets/sockets`、独立 `.glb` 上传、刚性饰品绕过推挤、细颈同步、无蒙皮 `.glb` 矩阵挂载、Pass 1 `<= 8 samplers`、DAG 无环、`player.js` 46 exports / 34 API)
  - `.venv/bin/python -m unittest Tests.test_asset_manager_web_050 Tests.test_stage_consolidation -v` → **12/12 PASS** (`2.537s`，零回归)
- **无头 Chrome WebGL2 双角色 8 宫格实机视觉验收**：
  - `.venv/bin/python Tests/visual_qa_accessories_027.py --out-dir /Users/kael/.gemini/antigravity/brain/9d735e0d-c8f1-486a-846e-5e8b10b7171d/scratch` → **`status: "pass"`**（`46.96s`，`console_errors: []`，`failed_requests: []`，`panel_count: 8`，`custom_glb_ok: true`）
  - 主代理已对高分 8 宫格拼图逐张目视复核：小安与公主双角色特写/全身/侧视大俯仰（`-25°`）下眼镜、巫师帽、发卡、中颈细颈项圈、手套、狐尾、茶杯全部贴合自然；`2d_multiview` 切换平滑且 3D 项圈贴颈无穿模；实时上传的独立无蒙皮金色皇冠 `.glb`（内嵌贴图）在双角色 `head_crown` 挂点上均一次精准落位并保留赛璐璐锁墨渲染。

### 2. 交付清单与知识沉淀
- 新增模块与测试：`parts/accessory_sockets.py`、`Tests/test_accessory_sockets_027.py`、`Tests/test_accessory_runtime_027.py`、`Tests/visual_qa_accessories_027.py`
- 更新模块：`garments/export_live_assets.py`、`pipeline/asset_store.py`、`server.py`、`web/asset_registry.js`、`web/live_gbuffer.js`、`web/live_stage_controller.js`、`web/wardrobe_controller.js`
- 更新资产：`assets/live_parts/live_parts_index.json` 及双角色校准后的头/颈饰 GLB
- 知识库规范已沉淀：`kb/zoetrope_universal_accessory_sockets_027_spec.md`
- 后续 Phase 2 已建入看板：`universal_accessory_multislot_and_fit_tuning_061`（`backlog`）

### 3. 用户视觉复核返工修正（Rev 2 · 深戴帽位 + 3D 狐耳受压形态键）
- **修复「帽子与皇冠浮在头顶」**：新增第 21 个标准挂点 `head_hat_band`（深戴额颞帽圈位，`xiaoan_full Y=1.58988` / `kaelina_curvy Y=1.70361`，全 3D 帽筒包覆检验 `poked_head_verts == 0`），并将 `head_crown` 下沉 ~2 cm 至穹顶真实承托环（`xiaoan_full Y=1.60388` / `kaelina_curvy Y=1.72361`），彻底消除巫师帽与自定义金色皇冠底缘浮空。
- **修复「3D 模式下小安戴帽对耳朵的处理」**：纯 Python 为 `xiaoan_full/anime_head_3d.glb` 离线烘焙幂等 glTF Morph Target `state_ears_compressed`（`face_moved_count=0`，`ear_max_y: 1.66159 -> 1.58391`，低于帽檐 6 mm），并接入 `web/live_gbuffer.js:resolveAnimeHeadEarCompression` + `evaluateAnimeHeadMorphWeights`——戴全檐帽（`head_hat_band`）自动平滑外折下压至帽檐下方（对齐 2D 精绘形态），摘帽或戴耳间皇冠（`head_crown`）自动恢复竖耳。
- **复核实测**：
  - `.venv/bin/python -m unittest Tests.test_accessory_sockets_027 -v` → **10/10 PASS** (`3.062s`)
  - `.venv/bin/python -m unittest Tests.test_accessory_runtime_027 -v` → **8/8 PASS** (`1.007s`，含 1:1 细颈零穿模校验与真实 `anime_head_3d.glb` 形态键解析)
  - `.venv/bin/python Tests/visual_qa_accessories_027.py --out-dir /Users/kael/.gemini/antigravity/brain/9d735e0d-c8f1-486a-846e-5e8b10b7171d/scratch` → **`status: "pass"`**（`39.58s`，`sockets_count: 21`，`ear_compression_ok: true`，`panel1_ears_compressed: 1.0`，`panel7_ears_compressed: 0.0`，`console_errors: []`，`failed_requests: []`），8 宫格高分图已逐张目视确认零浮空、零穿耳、零穿头。
