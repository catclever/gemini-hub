---
title: Zoetrope 通用饰品挂点与运行期装配规范 (#027 Phase 1)
description: '#027 Phase 1 Rev 2 Universal 3D Accessory Socket & Runtime Mounting
  Spec: 21 auto-extracted sockets_3d (deep head_hat_band + dome-seated head_crown
  + mid-neck slice), baked state_ears_compressed 3D fox-ear morph under brimmed hats,
  rigid accessory pushout bypass, 1:1 u_accessoryNeckSlim choker sync, and standalone
  customGlbUrl mounting.'
date: '2026-12-24'
---

# Zoetrope 通用饰品挂点与运行期装配规范（#027 Phase 1）

- **生效日期**：2026-12-24（Rev 2：21 挂点双模式帽位 + 3D 兽耳受压形态键）
- **关联任务**：`dual_domain_accessory_rigging_027`（Phase 1 底座）、`universal_accessory_multislot_and_fit_tuning_061`（Phase 2 多件叠戴与微调）
- **核心模块**：`parts/accessory_sockets.py`、`garments/export_live_assets.py`、`pipeline/asset_store.py`、`server.py`、`web/asset_registry.js`、`web/live_gbuffer.js`、`web/live_stage_controller.js`、`web/wardrobe_controller.js`、`Tests/test_accessory_sockets_027.py`、`Tests/test_accessory_runtime_027.py`、`Tests/visual_qa_accessories_027.py`

---

## 1. 架构解耦原则（「角色暴露挂点」×「饰品局部坐标交付」）
1. **彻底淘汰旧 `hm08` 逐件硬编码坐标**：角色侧统一基于真实渲染资产 `anime_head_3d.glb` 与 `body_base.glb` 自动提取 **21 个标准 3D 语义挂点（`sockets_3d`）** 写入 `assets/live_parts/live_parts_index.json`。
2. **21 项标准挂点域与双模式头饰落位（`ACCESSORY_SOCKETS_SCHEMA_VERSION = "1.0"`）**：
   - **头面域（`mixamorig:Head`，`follows_head_scale = true`）**：
     - **`head_hat_band`（深戴帽圈位，`compresses_ears = true`）**：按真实额颞颅骨穹顶套帽纬圈提取（小安 `Y=1.58988` 下沉 `3.4 cm`，公主 `Y=1.70361` 下沉 `4.0 cm`），专供巫师帽/贝雷帽/礼帽/头盔等深戴套头帽贴额落位并自动触发兽耳受压，校准阶段强制执行全 3D 帽筒包覆检验（`poked_head_verts == 0`）。
     - **`head_crown`（穹顶皇冠/小帽位，`compresses_ears = false`）**：**严禁放在头顶最高切点**（会造成空心环四周悬空），统一落位于真实穹顶承托环（`r ≈ 4.6–5.2 cm`，小安 `Y=1.60388`、公主 `Y=1.72361`，下沉约 `2.0 cm` 并排除高马尾发髻），让空心皇冠/发冠紧嵌发面且小安耳间可自然保持竖耳。
     - 其余头面挂点：`head_nose_bridge`（借 `#036` 右半区正交人脸 UV 反投精准眼鼻）、`head_temple_l/r`、`head_ear_l/r`、`head_back_hair`。
   - **颈胸背腰域（`follows_head_scale = false`）**：`neck_mid`（`mixamorig:Neck`，`follows_neck_slim = true`，水平三角面切片实测原始与细颈椭圆半轴 `rx, rz`）、`clavicle_center`、`upper_back`（`Spine2`）、`waist_back`、`waist_front`、`waist_side_l`、`waist_side_r`（`Hips`）。
   - **四肢与手持域（`follows_head_scale = false`）**：`hand_r_grip`、`hand_l_grip`、`wrist_l`、`wrist_r`、`ankle_l`、`ankle_r`。
3. **3D 兽耳受压形态键（`state_ears_compressed`）通用机制**：
   - `parts/accessory_sockets.py:bake_anime_head_ear_compression_morph` 为任意 `includes_ears == true` 的 `anime_head_3d.glb`（如 `xiaoan_full`）纯 Python 离线烘焙幂等、基础网格位一致的 glTF 2.0 Morph Target `state_ears_compressed`：仅对双耳区域施加平滑向外出折下压（`face_moved_count == 0`、`central_scalp_moved_count == 0`），使耳尖压折至 `head_hat_band` 帽檐下方 `>= 5 mm` 并自然露于帽檐两侧（对齐 2D 精绘受压形态）。
   - 运行期由 `web/live_gbuffer.js:resolveAnimeHeadEarCompression` 按优先级 `accessoryFit?.compresses_ears → headwearRig?.compresses_ears → socket?.compresses_ears` 驱动 `evaluateAnimeHeadMorphWeights({ earsCompressed })`（最高优先级槽位 0，零额外采样器，随 `anime_head_scale` 同步缩放）：戴全檐帽（`head_hat_band`）自动压耳 `1.0`，摘帽或戴耳间皇冠（`head_crown`）自动恢复竖耳 `0.0`。
4. **CLI 一键刷新与导出自动挂钩**：
   - 独立执行：`.venv/bin/python -m parts.accessory_sockets --live-parts-root assets/live_parts --apply`（纯 Python、零 `bpy` 依赖、2 次幂等漂移 `< 0.5 mm`，严格保护 `anime_head_3d` 字段不被覆盖）。
   - `garments/export_live_assets.py` 已在 `export_preset_live_assets` 末尾挂钩 `attach_accessory_sockets_to_preset_entry`。

---

## 2. WebGL2 三类饰品装配与着色红线（`web/live_gbuffer.js`）
1. **Pass 0 顶点管线执行顺序（零额外采样器，Pass 1 严格 `<= 8 samplers`）**：
   - `Morphs → u_accessoryMountMat (当 u_accessoryMountActive > 0.5) → 细颈径向收缩 (u_isBodyBase || u_accessoryNeckSlim) → u_headScaleMode (anime_head_scale) → 52 骨 DQS 蒙皮`。
2. **刚性饰品防误推挤（`resolveAccessoryRenderFlags`）**：
   - `headwear`、`face_acc`、`hair_ornament`、`ear_acc`、`prop`、`tail`、`neckwear` 或带 `accessory_rig.bypass_garment_pushout` / `isCustomSocketMount` 的饰品，在绘制时强制 `u_reanchorStrength = 0.0`、`u_layerClearanceBias = 0.0`、`u_bodyEllipsoidCount = 0` 并禁用 XPBD；`gloves_fingerless` 保持 `#054` `robust_transfer_weights_with_inpainting` 贴肤蒙皮与 `#030` 壳层间隙。
3. **项圈双头模细颈同步（`u_accessoryNeckSlim`）**：
   - `neckwear` 在 `3d_anime` 模式（`u_bodyHeadCutY > 0.05`）下执行与 `body_base` 1:1 同源的 `u_bodyNeckSlim` 径向收细曲线（`1.0 - smoothstep(0.056, 0.078, rNeck)`），在 `2d_multiview` 下自动归零回退 `1.0x` 贴合 3D 连续脖颈——一套 3D 项圈双模式 `0` 穿模。

---

## 3. 自定义 3D `.glb` 通用挂载契约（衔接 `#050` / `#051` / `#052` / `#061`）
- **后端 API（`pipeline/asset_store.py` + `server.py`）**：
  - `GET /api/assets/sockets` 暴露只读标准 21 挂点目录与默认槽位映射；
  - `POST/PATCH /api/assets/wardrobe` 向后兼容支持可选 `socket_id` 与 `accessory_fit`（`offset_m ∈ [-0.5, 0.5]`、`rotation_deg ∈ [-180, 180]`、`scale ∈ [0.1, 5.0]`、`anchor_mode`、`auto_extent_m ∈ [0.01, 2.0]`、`fit_by_character`）；
  - 允许仅上传独立 `.glb`（缺省 `albedo` 时自动生成占位贴图并标记 `source="glb_upload"` 优先渲染 GLB 内嵌贴图）。
- **前端运行期热载（`web/asset_registry.js` + `web/live_gbuffer.js` + `web/live_stage_controller.js` + `web/wardrobe_controller.js`）**：
  - `LiveGBufferRenderer.ensureCustomPartLoaded` 自动识别无蒙皮静态 `.glb`，烘焙节点静息变换、合成绑定至 `socket.parent_bone` 的单骨 `JOINTS_0`/`WEIGHTS_0`、上传内嵌 BaseColor 纹理（`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`，销毁时 `gl.deleteTexture`）并经 `computeSocketMountMatrix` 实时挂载；
  - **防 404 铁律**：`wardrobe_controller.js:setLayerVariant` 与 `live_stage_controller.js` 对携带 `customGlbUrl` 的变体严禁调用 `ensurePartLoaded(preset, partId)`，统一经 `_resolveLiveMeshForLayer` 的 `loadingPromise` 走 `ensureCustomPartLoaded`。
- **兼容性红线**：严格保持 `web/player.js` 46 named exports、`window.ZoetropeStage` 34 冻结方法、DAG 无环依赖、Live 2.0 零 2D 预加载及 `gl.depthMask(true)` 配平。
