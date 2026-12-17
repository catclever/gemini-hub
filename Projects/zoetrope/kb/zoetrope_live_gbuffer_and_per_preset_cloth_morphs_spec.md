---
title: 'Zoetrope Live 2.0 实时骨骼 G-Buffer、零资产负担穿脱褶皱与 2D 头 3D 椭球深度壳规范（#028 + #032）'
description: 'Live Zoetrope 2.0 (#028 + #032) spec: SUBSURF L1 + 0.82 painterly normals
  + 4-ch COLOR_0 dynamic fold AO, Seam-Safe 2x SSAA G-Buffer, Host-Bone Re-Anchoring
  + 8-Ellipsoid GPU pushout, inner-lining auto-load/backface fallback, and 2D Art
  Head 3D-Ellipsoid Depth-Shell Warping.'
date: '2026-12-17'
---

# Zoetrope Live 2.0 实时骨骼 G-Buffer、零资产负担穿脱褶皱与 2D 头 3D 椭球深度壳规范（#028 + #032）

- **生效日期**：2026-12-17
- **核心模块**：`garments/export_live_assets.py`、`web/live_gbuffer.js`、`web/head2d.js`、`web/shaders.js`、`web/gltf_loader.js`、`web/player.js`、`web/index.html`、`web/styles.css`、`assets/live_parts/`

---

## 1. 架构定位与零额外服装资产负担铁律
- **唯一上游资产 → 双渲染出口**：`🎞️ 离线灯筒` 与 `⚡ 实时骨骼 Live` 在同一主工作台 `/` 共用唯一一套 `2048×2048` 手绘画纸（`assets/sheets_hd/`）、唯一一套 5 视角无颈 2D 精绘头模（`assets/heads_2d/`）及唯一一套 Pass 1–5 清透水彩赛璐璐着色器（已隐藏早期独立的 `/preview3d` 素模调试入口）。
- **零新增美术负担**：新增任何服装单品依然只需 **1 张平铺正背画纸 + 绑定既有 `archetype`**；曲面细分、动漫柔化法线、四通道动态堆叠褶皱 AO、变形后宿主骨骼重锚定、8 椭球防穿模与无内衬图背面柔和棉质底色 **100% 由导出器与实时着色器自动生成**。

---

## 2. 插画化 `.glb` 导出与 `COLOR_0` 四通道动态褶皱编码（`garments/export_live_assets.py`, Schema v1.1）
1. **形态键无损 `SUBSURF Level 1`（`bake_subsurf_preserving_shape_keys`）**：
   - 先在未细分网格挂载全量 `state_engine` Shape Keys（完美命中 `cloth_morphs/` 物理布料缓存），再在静息态通过 `depsgraph` 逐个评估 `SUBSURF L1` 下的 `Basis` 与所有非 Basis 形态键，自动插值保留 52 骨权重（`limit_total(4)` + 归一化）与 `UVMap`，并补偿 Catmull-Clark 凸收缩防止紧身层透肤。
   - **顺序铁律**：`body_base` 的面部椭球自定义法线写回必须在所有服装 `build_part_for_mannequin` 切片构建完成**之后**执行，避免污染 `ctx.body_obj` 颈肩法线导致上装顶点数偏移。
2. **`FaceNormalTransfer (0.82)` 动漫柔化法线（`compute_painterly_smooth_normals`）**：
   - 贴身层按距离混合 `0.82` 最近人体光滑表面法线 + `0.18` 几何细节法线；宽松裙摆/衣袖/头发采用 4 遍拉普拉斯平滑代理法线，彻底消除低模多边形塑料折角。
3. **零内存开销四通道 `COLOR_0`（`ao_worn_lifted_halfoff_yrest_v2`）**：
   - `R = ao_worn`：穿好态 BVH 半球遮蔽 × 局部平均曲率凹槽因子（`min_cavity=0.62`）；
   - `G = ao_lifted`：峰值上撩态（`state_hem_lift_5` / `state_hem_lifted`）在真实变形网格与自身 BVH（`max_dist=0.10`）下解算的堆叠风琴褶深遮蔽（如百褶裙/修身上衣自动从 `0.96~0.98` 压深至 `0.55~0.70`）；
   - `B = ao_halfoff`：峰值半褪/敞开态（`state_half_off / mid_thigh / strapless_drop / front_open / slouch_both`）真实堆叠遮蔽；
   - `A = y_rest_norm`：静息解剖归一化高度 `clamp(z_bl / height_m, 0, 1)`（素体固定 `1.0`）。

---

## 3. Pass 0 Seam-Safe `2× SSAA`、实时穿脱重锚定与内衬联动（`web/live_gbuffer.js`, `web/player.js`）
1. **Seam-Safe `2× SSAA` 超采样抗锯齿 G-Buffer**：
   - Pass 0a 渲染至 `2W × 2H`（上限 `1600×1600`）3-MRT FBO，Pass 0b `LIVE_GBUFFER_RESOLVE_FRAG_SRC` 取 4 子像素中最近 `revZ` 前景像素为锚点，**仅对同 `Part_ID` 且 `max(|du|,|dv|) < 0.018` 的子像素做均值**，并将亚像素覆盖率 `fgCount / 4.0` 写入 `u_reelUv.a` 与 `u_reelDepth.a`，在严格保持 Pass 1 `<= 8 samplers` 与 0 UV 接缝撕裂的前提下恢复温润水彩锁墨边缘。
2. **变形态宿主骨骼高度重锚定 + 8 椭球实时防穿模**：
   - 当下装/上装顶点被 Morph 撩高进入腰腹/胸腔区（`dyNorm > 0.035`），在顶点着色器按抬升幅度平滑将蒙皮矩阵从大腿/原骨骼重锚定至 `0.55*Hips + 0.45*Spine`（最高 `0.92`）或 `Spine2`（最高 `0.75`），根治“撩到腰上的裙摆在走路/坐姿时仍随大腿前后乱踢”；
   - 蒙皮后对变形服装顶点执行 8 个骨骼随动人体椭球（骨盆/腰腹/左右胸/左右大腿/左右上臂）实时外推（`+3.5mm` 安全余量）。
3. **动态褶皱 AO + 翻折内衬双轨保障 + 抽屉 01 双向同步**：
   - 片元侧按当前 Morph 权重插值 `(aoWorn, aoLifted, aoHalfOff)` 并叠加 `dFdx(v_viewPos)` vs `dFdx(v_uv)` 雅可比挤压暗部；
   - Live 模式直接按需懒加载 `state_sheet_override` 高清内衬画纸（无需下载 640p 离线灯筒），对未配置专属内衬图的单品在反面（`nView.z < 0.0`）自动柔化 AO 与法线模拟干净棉质内衬；
   - 补齐 `knee_ankle / slouch_one / slouch_both / ankle_bunched / wrist_slouch / drop_peek / drop_half / right_shoulder` 及组合态映射，并与抽屉 01 版型状态轴双向同步。

---

## 4. 100% 2D 精绘头「3D 椭球深度壳包裹」（`web/head2d.js`, `web/shaders.js`）
- 保持 `HEAD_2D_SPRITE_FRAG_SRC` 严格 `1` 个采样器不变，在 `HEAD_2D_SPRITE_VERT_SRC` 引入 `evalHeadEllipsoidShellZ` 同心 3D 椭球深度壳（`hair_front > headwear_2d > face_head > 0 > ears_2d > hair_back`）；
- 计算当前视角相对基准角（`0° / ±54° / ±92° / ±132° / ±180°`）的连续残差角 `deltaYawDeg` 与复合俯仰角 `pitchDeg`（2D 多视角模式下舒适限幅 `[-28°, +32°]`），以 `chin_hinge_anchor` 为零漂移铰链（`hingeWeight = smoothstep(0.0, 0.16, chinDist)`，颈部接缝漂移 `< 1e-4`）做真实 3D 球面旋转、弱透视压缩与五官内部 2.5D 视差联动。
