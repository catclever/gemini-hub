---
id: live_zoetrope_cel_parity_drape_and_head_shell_032
title: Live Zoetrope 2.0：实时穿脱动态褶皱与骨骼重锚定、细分 2x 超采样及 2D 头 3D 椭球深度壳联动
status: completed
completed_at: 2026-12-22T09:27:18.459Z
priority: high
tags:
- live-zoetrope-v2
- cloth-drape-ao
- bone-reanchoring
- 2x-ssaa
- head-ellipsoid-shell
session: conversation://bdc605a8-1861-4479-8ab0-eb70c58186f6
---

# Live Zoetrope 2.0：实时穿脱动态褶皱与骨骼重锚定、细分 2x 超采样及 2D 头 3D 椭球深度壳联动

## 任务目标与背景
零额外服装资产负担，一次性对齐 Live 实时模式与离线 2D 灯筒的穿脱质感、手绘线条与 2D 精绘头空间联动（不触碰 #030 正在修改的 state_engine.py / bake_layered_reels.py）：
1. 实时撩起与半褪质感追平离线 2D：在 COLOR_0 四通道零开销编码 (ao_worn, ao_lifted, ao_halfoff, y_rest_norm) + Pass 0 面片挤压动态褶皱 AO；变形后宿主骨骼高度重锚定（撩裙归腰腹 Hips/Spine 不随大腿乱踢、滑肩挂肘归肢体）+ GPU 9 椭球实时防穿模外推；补齐 Live 模式 state_sheet_override 内衬自动加载与无内衬图背面柔和降饱和棉质内衬兜底；打通全版型档位（knee_ankle/slouch_one/both/drop_peek 等）与抽屉 01 双向联动。
2. 衣服基础插画质感追平离线 2D：export_live_assets.py 支持 SUBSURF L1 曲面细分（保留全量 Morph Targets 与 52 骨权重）+ FaceNormalTransfer (0.82) 球面柔化法线 + 曲率凹槽增强 AO；Pass 0 引入 Seam-Safe 2x SSAA 超采样解算亚像素边缘覆盖率 u_reelUv.a 消除彩色锁墨锯齿；收拢隐藏顶栏旧版独立 /preview3d 入口。
3. 100% 2D 精绘头 3D 椭球深度壳联动：将 5 视角 2D 精绘头各层绑定至跟随 3D Head 骨骼旋转的同心 3D 椭球深度壳，按视角内残差角 deltaYaw 与复合俯仰角 Pitch (±28°) 实时驱动球面透视压缩与分层视差，彻底消除转角僵硬跳切与俯仰纸片脱节。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（Live Zoetrope 2.0 · 穿脱动态褶皱与重锚定 + 细分 2x 超采样 + 2D 头 3D 椭球深度壳联动）

1. **后端插画化 `.glb` 导出升级与双角色全量重导（`garments/export_live_assets.py`）**：
   - 单测验证：`.venv/bin/python Tests/test_live_assets_exporter.py -v` → **16/16 PASSED (0.042s)**（覆盖形态键无损 `SUBSURF L1`、曲率凹槽 AO、0.82 球面柔化法线、`COLOR_0` 四通道 `(ao_worn, ao_lifted, ao_halfoff, y_rest_norm)` 编码与 Schema v1.1）。
   - 实机 Blender 导出：`.venv/bin/python garments/export_live_assets.py --preset all --garment-subsurf 1`（全量 111s + 上装顺序修正增量 43s），小安（素体 + 26 件）与公主（素体 + 25 件）共 53 个 `.glb` 全部完成 `SUBSURF L1` 细分且 **11/11 物理布料服装 100% 命中 `cloth=True`**，上撩堆叠褶皱 AO 对比鲜明（如 `top_fitted` `R:0.961 -> G:0.550[hem_lift_5]`、`bottom_skirt_a_line` `R:0.983 -> G:0.647[hem_lift_5]`、`bottom_skirt_pleated_long` `R:0.988 -> G:0.616[hem_lift_5]`）。
2. **前端实时穿脱、`2× SSAA` 与 2D 头 3D 椭球深度壳联合回归（`web/live_gbuffer.js`, `web/head2d.js`, `web/shaders.js`, `web/player.js`）**：
   - 专项与全量前端回归：`.venv/bin/python -m unittest Tests.test_live_zoetrope_032 Tests.test_live_zoetrope_028 Tests.test_turntable_and_multi_action_web Tests.test_hybrid_2d_head_web Tests.test_kaelina_dual_hair_web_026 Tests.test_unified_workbench_023 -v` → **47/47 PASSED (3.427s, 0 failures)**，覆盖 `2× SSAA` 亚像素覆盖率与跨 `[0.12->0.88]` 接缝零撕裂、宿主骨骼腰腹重锚定与 `+3.5mm` 8 椭球外推、全版型档位映射、3D 椭球深度壳分层视差序与下颌铰链 `< 1e-4` 零漂移焊接。
3. **浏览器 WebGL2 实机端到端验收（`http://127.0.0.1:18090/`）**：
   - 硬刷新实测：**0 Console Errors、0 网络 404**，旧版顶栏 `3D 工坊` 链接已隐藏；
   - `微俯拍`（`Yaw 25° · Pitch +28°`）及 `Pitch -28°..+32°` 自由拖拽下，小安与公主的 2D 精绘头均呈现自然球面透视压缩与刘海/五官/后发视差且与 3D 脖颈严丝合缝；
   - `walk_casual` 走路状态下开启 `bottom hem_lift=85%` / `top hem_lift=80%` / `half_off=75%`，堆叠衣褶呈现清晰多层次阴影，且撩至腰际的百褶裙稳固锚定在腰部、不再随迈腿前后乱踢。
4. **并发隔离与交付追踪**：
   - 全程未触碰 `#030` 正在修改的 `state_engine.py` / `bake_layered_reels.py`，已清理全部临时 `.bak` 与 `_task_032` 草稿，并将 V2.0 规范更新至 `kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md`。

- **补充精修（修复俯拍 3D 颈部深度缓冲误啃 2D 下巴缺口）**：收紧 `web/player.js` Live 模式 `fgHeadDepthGlZ` 仅在真实手部/指尖骨骼进入面部前上方包围盒（`revZ > fgAnchorRevZ + 0.015`）时启用，并在 `web/live_gbuffer.js` 按正俯仰角上移 `headCutY` 与加宽 `headCutXHalf`，彻底消除高俯仰角下 3D 上颈/下巴深度缓冲穿透 2D 下颌造成的缺口。
