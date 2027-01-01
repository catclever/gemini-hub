---
id: universal_pulldown_backside_clipping_and_backband_sync_110
title: 根治全服装下拉背面穿模（袜子小腿肚/下装中段弦）与上装后背带同步下坠
status: in_review
priority: high
tags:
- garment-physics
- pulldown
- back-clipping
- socks
- audit
session: conversation://18973ccd-194f-4fdf-9efd-976721424aca
---

# 根治全服装下拉背面穿模（袜子小腿肚/下装中段弦）与上装后背带同步下坠

## 任务目标与背景
全面排查双角色（xiaoan_full & kaelina_curvy）下拉后背面穿模与“只在前侧堆积、背面僵在高位”的通用缺陷，已定位 4 大根因家族并拟定 4 支柱统一修复方案（用户指令：暂不实施，仅留档 backlog）：

### 四大根因（真实 GLB vs body_base.glb 有符号距离实测）
1. **过膝袜背面小腿肚大片穿模 + 袜口锯齿（CRITICAL）**：
   - `garments/state_engine.py:5519` `_deform_socks_tube_slide` 仅沿固定单腿中点直线下移，未追踪膝盖→小腿肚向后偏移 `-32 mm` 的矢状轴线，也无相邻态中段弦防穿模（`slouch_both -> ankle_bunched @ 0.5` 背面穿模 `-14.29 mm` 小安 / `-29.93 mm` 公主，袜口 `-13.17 / -20.01 mm`）；
   - `55%–100%` 下滑到小腿的袜子顶点仍绑定 `UpLeg` 权重，而 `web/live_gbuffer.js:2226` `#064` `thighToShinT` 门槛 `-dyNorm > 0.18`（`slouch_both` 仅 `0.115`），导致小腿屈曲直接顶穿袜背；
   - `web/live_cloth_xpbd.js:1217` `#066` `left_shin/right_shin` GPU 胶囊取 `p25` 端半径，低估小腿肚后膨 **`-16.4 mm`（小安）/ `-13.9 mm`（公主）**，即使满 `+8.5 mm` 净空仍穿模。
2. **#109 上装坍塌背面僵在高位（HIGH）**：
   - `_deform_front_fold_collapse` / `_deform_top_halter_half_off` / `_deform_underwear_halter_bralette_half_off` 下坠量全乘 `w_front`，导致前襟降 `-86~-176 mm` 而正后背 `0.0~-3.4 mm` 纹丝不动；`underwear_bralette` 从 `state_half_off` (`0.721`) 进入 `state_front_collapse` 时后背带甚至反向弹回 `0.737`！
3. **全下装/手套中段弦背面穿模（HIGH）**：
   - `bottom_shorts`/`trousers`/`skirt_*`/`underwear_brief` 过渡中段（`t=0.5`）切穿臀部（`-12.6~-55.3 mm`）、大腿后侧（`-46.7~-59.2 mm`）、小腿肚（`-13.4~-40.6 mm`）；`gloves_fingerless` 中段穿前臂 `-19.71 mm`（`state_engine.py:5929` 对 `from_cloth` 跳过了相邻态弦校验）。
4. **导出 35 mm 检索盲区与旧基模错配（MEDIUM）**：
   - `garments/export_live_assets.py:1895` `_clamp_local_coords_outside_body_bvh` `max_search_dist = 0.035` 静默放过 `> 35 mm` 深穿透（漏出 `-35.2~-58.9 mm`）；旧 Dec 23 `underwear_brief.glb` 在 `#087` 新臀模上 `Basis` 穿 `-5.07 mm`。

### 四支柱统一修复方案
1. 升级 `#066` `shin` 胶囊贴合小腿肚后膨 + 下调 `live_gbuffer.js` legwear `thighToShinT` 门槛至 `0.04..0.11`；
2. 升级 `_deform_socks_tube_slide` 按高度采样人体腿轴 `(cx(z), cy(z), r(z))` + 对 `socks`/`gloves` 补齐相邻态中段弦防穿模；
3. 为 `underwear_bralette` / `underwear_halter_bralette` / `top_halter` 增加 360° 柔和后背带跟随下坠（杜绝反向弹高与僵直悬空）；
4. 放宽 `export_live_assets.py` `max_search_dist` 至 `0.12`、对所有下拉链相邻态补齐中段弦校验、基于 `#087` 素体重导受影响 GLB 并增加背面 `w∈{0,0.5,1}` 零穿模单测。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 实施摘要与验证结论（#110）

### 核心改动清单
- **支柱 1（运行时小腿肚 GPU 胶囊 + legwear 重锚定）**：
  - `web/live_cloth_xpbd.js`：`fitTaperedCapsuleFromRigMesh` 针对 `rec.kind === "shin"` 拟合贴合小腿肚后膨的 GPU Pass 0 锥形胶囊（小腿肚后膨赤字 `xiaoan_full 16.56 mm -> 0.06 mm`、`kaelina_curvy 14.04 mm -> 0.73 mm`），保留 CPU XPBD 外包络及 `#066` 站姿 `0.000 mm` 防发胖不变量；
  - `web/live_gbuffer.js` & `web/math3d.js`：比特级同步下调 legwear (`yBaseNorm < 0.46`) `thighToShinT` 门槛至 `smoothstep(0.04, 0.11, -dyNorm)`，`slouch_both` 小腿屈曲重锚定权重 `0.0000 -> 0.9039..1.0000`（GLSL/JS 误差 `< 1e-4 m`）。
- **支柱 2（过膝袜腿轴追踪 + 全服装相邻态中段弦防穿模）**：
  - `garments/state_engine.py`：升级 `_deform_socks_tube_slide` 采样人体腿部截面中轴 `(cx(z), cy(z), r(z, θ))` 追踪小腿肚后偏并平滑袜口；新增 `get_pulldown_chord_pairs`、`from_cloth` 解除豁免及多前驱活性集联立中段弦求解器 `_enforce_multi_pred_chord_clearance`（含脚部静止点 `0.000 mm` 守恒与 26 方向局部逃逸兜底）。
- **支柱 3（#109 上装 360° 柔和后背带单调跟随下坠）**：
  - `garments/state_engine.py`：为 `top_halter`、`underwear_halter_bralette`、`underwear_bralette` 补齐两段 360° 后背带跟随下坠（`xiaoan/kaelina`：挂脖上衣 `-17.0 -> -30.8 mm` / `-20.7 -> -37.0 mm`；挂脖文胸 `-11.3 -> -22.0 mm` / `-12.9 -> -25.0 mm`；细带文胸 `-10.8 -> -27.9 mm` / `-13.3 -> -31.7 mm`，彻底杜绝二段反向弹高）。
- **支柱 4（120 mm 双 BVH 导出守卫 + 38 件 GLB 全量重导 + 自动化单测）**：
  - `garments/export_live_assets.py`：放宽 `_clamp_local_coords_outside_body_bvh` 默认 `max_search_dist` 至 `0.12`，接入 `#087` 精雕 `body_base.glb` 双 BVH 校验（`[ctx.body_bvh, sculpted_body_bvh]`）与后细分多前驱中段弦守卫，并按需重导双角色受影响 GLB（`xiaoan_full` 18 件 + `kaelina_curvy` 19 件）。
  - `Tests/test_universal_pulldown_backside_110.py`：新增 7 项综合验证套件（含 25x 加速实模 38-GLB 零穿模、后背带单调同步、脚部静止守恒与孤立尖刺门禁）。

### 验证结论（双轨实测证据）
1. **质量与功能验证**：
   - `ZOETROPE_VERIFY_110_EXPORTED_GLBS=1 uv run python -m unittest Tests/test_universal_pulldown_backside_110.py -v` -> **Ran 7 tests in 21.818s — OK**（双角色 38/38 真实 GLB 全部下拉链相邻态 `w∈{0, 0.5, 1}` 对 `#087` `body_base.glb` 0 穿模、0 孤立尖刺、脚部 `0.000 mm` 静止、3 款上装后背带单调同步）；
   - 回归单测（`dev` 沙盒复验复用）：`Tests/test_exp_garment_gravity_phase3_064.py` **7/7 OK**、`Tests/test_archetype_pulldown_physics_109.py` **6/6 OK**、`Tests/test_garment_fit_and_tapered_capsule_066.py` 站姿防发胖与锥形胶囊全部通过（仅保留 `#089` 预存 Pass 0 `u_normalMap` 2nd sampler 夹具差异）；
   - Chrome WebGL2 双角色背面拼图视觉复核（`sheet_110_socks_lower_back.png` & `sheet_110_backband_sync.png`，22 格）：`console_errors = 0`、`failed_requests = 0`，小腿肚/坐姿屈膝/短裤手套底裤中段/上装后背带全线零穿模且无脚尖尖刺。
2. **交付与环境流向**：
   - 本地仓库 `/Users/kael/Projects/zoetrope`（`main` 分支，未配置远程 GitHub）已合入全部代码、单测及重导的双角色 GLB 与 `assets/live_parts/live_parts_index.json`，并已清除临时 `.bak*` 备份；看板状态推进至 `in_review` 等待用户最终验收。
