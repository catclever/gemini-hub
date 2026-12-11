---
title: Zoetrope Stage 4 动作库、水彩深度合成与三层战损渲染规范 (V1.1)
description: '更新 Stage 4 规范至 V1.1：纳入 #012 640x640 正式部件烘焙与 #016 6 层独立分件、连续皮肤 Part_ID
  归组与 NPR 三支柱、局部 UV 印章撕裂与 stamps_index.json PNG 扩展注册表及 Blender join UV 同名铁律。'
date: '2026-12-11'
---

# Zoetrope Stage 4 动作库、水彩深度合成与三层战损渲染规范 (V1.1)

- **生效日期**：2026-12-11
- **适用模块**：`actions/`、`baker/{uv_encoding.py,bake_action_reels.py,bake_three_layer_reel.py}`、`contracts/`、`assets/stamps/`、`web/{gltf_loader.js,shaders3d.js,preview3d.js,shaders.js,player.js}`

---

## 1. 标准 52 骨动作片段与防穿模 IK 规范（#011）
- **坐标系与姿态叠加**：`assets/actions/*.json` 严格采用 glTF Y-up（`+Y` 上、`+Z` 前、`+X` 角色左），骨骼旋转 `rotations_xyzw` 为局部增量四元数，运行时按 `q_final = q_rest * q_delta` 叠加；`hips_delta_m` 按 `target_hip_height_m / reference_hip_height_m` 缩放，跨体型（`xiaoan_full` 1.60m / `kaelina_curvy` 1.72m）零浮空。
- **7 椭球顶点切片碰撞代理 + 8 指尖采样**：
  - 碰撞体包含 `pelvis_hips`、`waist_abdomen`、`underbust_ribcage`、`bust_chest`、`neck_throat`、`face_jaw_chin`、`head_cranium`，均按真实 `.glb` 顶点切片标定；
  - 手臂防穿模必须采样前臂/腕部及 8 处真实 FK 指尖骨骼（`Index1/3`、`Middle1/2/3`、`Ring3`、`Pinky3`、`Thumb3`），接触类动作（如 `chin_rest`）统一采用 **`5 mm`（`0.005 m`）** 贴肤安全余量，且 Python（`actions/anti_penetration_ik.py`）与浏览器端（`web/preview3d.js`）常量必须 100% 同步。

## 2. 640×640 多动作灯筒、NPR 干净锁墨与 #016 独立分层规范（#012）
- **单格分辨率与向后兼容**：正式多动作与纸娃娃灯筒采用 **`640×640` 单格（`2560×2560` 4×4 无损图集）**，尺寸由各 `reel.json` 的 `cell_width` / `atlas_width` 动态驱动 WebGL2；`baker/uv_encoding.py` 默认常量保留 `440`/`1760` 以兼容早期单测。
- **16-bit Reverse-Z 深度编码**：`reel_depth.webp`（`depth16_rgba8_reverse_z`）必须先取 `abs(z_cam)` 映射到正距离 `[z_near, z_far]`，再按 `1.0 - norm` 编码（`1.0` 最近，`0.0` 最远）；WebGL2 `gl.LEQUAL` 端执行 `gl_FragDepth = 1.0 - unpackDepth16(...) + u_layerDepthBias`。
- **NPR 三支柱与防锯齿锁墨铁律**：
  1. **废除原始法线/AO Sobel 内部折痕**：`computeInkLockContour` 仅由「外轮廓 Coverage + 部件组跳变 + 视角余弦补偿的 16-bit 深度跳变（`depthEdge`）」三路干净信号驱动；
  2. **连续皮肤 `Part_ID` 归组**：`1(HEAD_FACE)`、`3(TORSO_SKIN)`、`4(ARMS_SKIN)`、`5(LEGS_SKIN)` 属于同一连续皮肤网格，在 `partEdge` 检测时必须归入同一分组（4 邻域采样），严禁在皮肤内部多边形交界处画出锯齿黑线；
  3. **动漫脸部立体着色与高光防过曝**：烘焙时对 `HEAD_FACE` 挂载 `Data Transfer` 鹅蛋代理法线传递（`mix_factor=0.82`）+ 柔和皮肤 AO 底限；Shader 端对 `SKIN`（`matId == 16`）限制 `sunlitHiTint <= 1.02`，防止浅瓷白肤色过曝冲白赛璐璐五官。
- **`#016` 兼容独立分层**：`xiaoan_paperdoll_walk` 将 `body_base (z=0)`、`bottom (z=18)`、`top (z=22)`、`hair (z=40)`、`tail (z=45)`、`ear_acc (z=48)` 拆为 6 个独立图层；单 Pass 纹理单元严格 `<= 8`（`TEXTURE0..TEXTURE7`）。

## 3. 局部 UV 印章战损、湿水半透与可扩展印章库规范（#013）
- **废弃全局随机噪声溶蚀**：严禁使用全局 `fbmTear` 碎裂整件衣服；统一采用局部 UV 印章蒙版（复用 `TEXTURE7`：`R=tear_hole, G=wet_zone, B=fray_rim`，禁用 Mipmap 模糊 `mipmap: false` 以保底 `0.5%` 细划口清晰穿透）。
- **多网格 `join()` 前 UV 层同名铁律**：在 Blender 中调用 `bpy.ops.object.join()` 合并衣身与裙摆前，必须确保所有子网格激活的 UV 层名称完全一致（如 `"UVMap"`），否则被合并子网格的 UV 会塌缩为 `(0.0, 1.0)` 单点。
- **数据驱动 PNG 印章注册表**：`assets/stamps/stamps_index.json` 统一管理皮肤伤痕（`marks[]`）与服装破口（`tears[]`）；新增类型只需放入 `assets/stamps/{marks,tears}/*.png` 并注册一行 JSON，`contracts/visual_state.py` 与 `web/player.js` 自动同步生效，且 UI 按目标图层条件显隐对应下拉框。
