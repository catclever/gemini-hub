---
title: Zoetrope Stage 3 规范：2D 伪连续 360° 转盘、多视角 2D 头模接力与 640p 多动作库（#024）
description: 'Stage 3 spec: 16-angle 640p 360° turntable baker, dual-mode layered_reels_index,
  3-view Straight-Alpha 2D head relay + 3D fallback, WebGL2 dual-FBO 2.5D depth parallax,
  and hardware depth foreground hand occlusion for chin_rest (#024).'
date: '2026-12-14'
---

# Zoetrope Stage 3 规范：2D 伪连续 360° 转盘、多视角 2D 头模接力与 640p 多动作库（#024）

> **状态**: Active（已在小安 `full_body` 640p 全量实装：4 套新灯筒 + 3 视角 2D 头模包 + WebGL2 2.5D 深度视差与硬件前手遮挡，21/21 自动化单测通过）。

---

## 1. 16 视角 360° 转盘烘焙契约与双模式索引（`garments/bake_layered_reels.py`, `garments/export_head_anchors.py`）
- **单灯筒 16 机位编码**：`--turntable-360`（`reel_mode: "turntable_360"`, `action_id: "turntable_360"`）锁定 `idle_breathe` 第 0 帧且关闭时间摆动，让正交相机绕 Z 轴以 `22.5°` 步进均匀公转 16 帧（`turntable_angles_deg = [0.0, 22.5, ..., 337.5]`），全部打包进单张 `4×4 2560×2560` 无损 WebP 图集（烘焙成本仅等于 1 套普通动作灯筒）。
- **相机公转与屏幕朝向约定**：
  - `cam_loc = (R * sin(yaw), -R * cos(yaw), z_center)`，`rotation_euler = (pi/2, 0, yaw)`；
  - `yaw ∈ (0°, 180°)` 时角色鼻尖朝向屏幕 **左侧**；`yaw ∈ (180°, 360°)`（即 `signedYaw < 0`）朝向屏幕 **右侧**；
  - 鼠标向右水平拖拽（`dx > 0`）执行 `yaw = wrap360(yaw - dx * 0.55)`，角色正面随之转向屏幕右侧；
  - Pass 2 相机空间法线与 Pass 3 `abs(z_cam)` 深度着色器均内置 `WORLD -> CAMERA` 变换，逐帧更新 `cam_obj` + `view_layer.update()` 即可全角精确跟踪，并在全部 16 视角上统一锁死全局 `[z_near, z_far]`。
- **背面帧头锚点容错与骨骼投影**：
  - `bake_layered_reels.py` 为每帧导出正交投影后的 `projected_head_bones`（`mixamorig:Neck / Head / HeadTop_End`），`export_head_anchors.py` 在背面帧（`face_m < 25` 或 `cos(yaw) <= -0.15`）不再抛出 `RuntimeError`，而是标注 `face_visible: false` 与 `yaw_deg`，由投影骨骼 + `HEAD_FACE` 轮廓精确回退生成 `head_center_xy / neck_join_xy / head_cut_y / head_scale`。
- **双模式索引共存**：`assets/layered_reels/layered_reels_index.json` 与 `assets/reels/reels_index.json` 并行注册 `reel_mode: "turntable_360"` 与 `reel_mode: "action"`（`idle_breathe / walk_casual / wave_hello / chin_rest`），共享同一套 `sheets_hd/` 正背双面静态画纸（`LOCAL_UV_FRONT_BOX` & `LOCAL_UV_BACK_BOX`）、服装状态、全局款式映射 `activeWardrobeVariants`、Oklab 换色、逐层涂鸦与逐层战损。

## 2. 多视角 Straight-Alpha 2D 头模契约（`contracts/build_2d_head_pack.py`, `head_2d_spec.json`）
- 100% 向后保留顶层正面字段，在 `head_2d_spec.json` 新增 `view_transition_deg: 8.0` 与 `views: { front, three_quarter, back }`（预留 `side_90` 槽位）：
  - `front`（`0°`，覆盖 `|signedYaw| <= 35°`）：正面 2D 精绘头模与动态五官；
  - `three_quarter`（基准 `+60°` 朝屏幕左，覆盖 `35° < |signedYaw| <= 125°`，`signedYaw < 0` 时 `flipX = -1.0` 镜像朝右）：4 层直通 Alpha（`assets/heads_2d/xiaoan/views/three_quarter/{hair_back,face_base,ears_2d,hair_front}.png`）+ 独立透视标定 3/4 五官地标；
  - `back`（`180°`，覆盖 `125° < |signedYaw| <= 180°`，`has_dynamic_expressions: false`）：后脑勺银白外翘短发（带 22px 后颈羽化）+ 背面白色狐耳（`views/back/{hair_back,ears_2d}.png`）。
- **保底 3D 回退开关**：`turntableHeadMode: "2d_multiview" | "3d_fallback"`，当切换至 `3d_fallback` 或角色无多视角图包（如当前公主）时，在 `|signedYaw| > 45°` 自动关闭 3D 头裁剪并无缝回退至纯 3D `hm08` 头模 + 3D 发/耳渲染。

## 3. WebGL2 2.5D 视差、邻角软过渡与前手硬件深度遮挡（`web/shaders.js`, `web/head2d.js`, `web/player.js`）
- **纹理单元铁律**：Pass 1 严格 `8` 个采样器（零新增采样器，通过 `u_turntableLightYawRad` 旋转 3D 提灯方向实现连续重光照）；`HEAD_2D_SPRITE_FRAG_SRC` 严格 `1` 个采样器；Final Composite Pass 扩充至 `4` 个采样器（`u_layerColor`, `u_layerMeta`, `u_blendLayerColor`, `u_blendLayerMeta`），仅在邻角交界 `±4°`（共 `~8°`）短区启用第二 MRT FBO（`turntableBlendFbo`）并配合 Reverse-Z 深度引导 2-step 水平 2.5D 视差微移与双缓冲 MRT 层间接触阴影。
- **Hybrid 2D 头模前手硬件深度遮挡不变量（修复 `chin_rest` 等接触动作）**：
  1. Pass 1 `u_head2dCutActive` 裁剪与内颈墨线抑制必须排除肢体皮肤 `Part_ID`（`isLimbSkin = abs(refPid - 4.0) < 0.5 || abs(refPid - 5.0) < 0.5`），严禁误裁抬起触碰下巴的 3D 手臂与指尖；
  2. `HEAD_2D_SPRITE_VERT_SRC` 通过 `u_headDepthGlZ = 1.0 - (max(headDepthRevZ, neckDepthRevZ) + 0.005)` 为正面/3/4 的 Pass 2b/3/4/5 开启硬件 `gl.DEPTH_TEST (gl.LEQUAL)` + `gl.depthMask(false)`（Pass 0 后发、Pass 2a `neck_base` 与背面视角保持 `0.0` 关闭），使所有位于面平面前方 `> ~0.5%` Reverse-Z 的 3D 手指/袖口/道具自然遮挡 2D 下巴与刘海，同时颈部/衣领永不穿帮；每次绘制后强制恢复 `gl.disable(gl.DEPTH_TEST); gl.depthMask(true);`。
