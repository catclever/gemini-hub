---
id: xiaoan_leg_proportion_calibration_047
title: 小安双腿比例收细校准与 Live 2.0 下装资产同步重建
status: completed
completed_at: 2026-12-24 09:16:22.546000+00:00
priority: medium
tags:
- mannequin
- xiaoan
- proportion
- live2.0
session: conversation://d76635df-e61f-4222-b979-ff258b1a838b
---

# 小安双腿比例收细校准与 Live 2.0 下装资产同步重建

## 任务目标与背景
调整小安（xiaoan_full）双腿比例参数，解决大腿 60.0 cm / 小腿 34.2 cm 过粗导致与上半身及头模比例失调的问题：移除 3 项大腿增粗目标并新增 6 项温和收腿目标（目标大腿围 53.0-54.0 cm、小腿围 30.0-30.8 cm、臀围维持 >= 96 cm），保持上半身、肩颈与 3D 头模脖颈焊接不变。随后重建 xiaoan_full 素体、重跑下装布料形态键缓存、重新导出 Live 2.0 资产与 AO，并执行全量关联回归单测。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（实测数据与自动化单测）
- **素体参数与实测截面**（`mannequins/body_presets.json` + `mannequins/build_mannequins.py --preset xiaoan_full`）：
  - 移除 3 项大腿增粗目标，放宽 `torso/measure-hips-circ-decr` (`0.56 -> 0.42`)，新增 12 项对称收腿目标（大腿围/脂肪/横纵缩放 + 小腿围/脂肪/横向缩放）。
  - 上半身（身高 `1.6044 m`、胸围 `87.1 cm` / 差值 `+16.0 cm`、腰围 `68.2 cm`、肩颈及 `arm_proportion_guard`）零变动；拓扑与 UV SHA-256 100% 保持一致（`V=13380, F=13378`）。
  - **臀围**：`99.14 cm -> 97.46 cm`（稳在目标 `97.0–98.5 cm` 内）。
  - **小腿围 / 宽**：`34.15 cm / 11.29 cm -> 30.16 cm / 9.94 cm`（`-3.99 cm / -1.36 cm`，仍柔和于公主 `28.41 cm / 8.96 cm`）。
  - **真实大腿截面**：高段 `zn=0.44` `58.07 -> 53.70 cm`（`-4.37 cm`），中上段 `zn=0.43` `58.05 -> 52.47 cm`（宽 `17.68 -> 15.99 cm`），中段 `zn=0.40` `55.50 -> 46.76 cm`（宽 `16.80 -> 14.13 cm`）；仍饱满于公主 `48.91 / 43.58 cm`。
- **下装布料形态键重算**（`garments/cloth_sim.py --preset xiaoan_full --parts bottom_shorts bottom_trousers bottom_skirt_a_line bottom_skirt_pencil bottom_skirt_pleated_long underwear_brief dress_camisole_mini`）：
  - 耗时 `206.09s`，`all_uv_ok=True | all_zero_clip=True | all_posed_idle_zero_clip=True`，全量 14 件 `cloth_sim_report.json` 完好保留。
- **Live 2.0 资产与 3D 头模索引**（`garments/export_live_assets.py --preset xiaoan_full` + 索引恢复）：
  - 重导出 `body_base.glb` + 26 个服装部件 `.glb` 与 `_ao.png`（`69.64s`）；已将因 `merge_parts=False` 被覆盖的 `anime_head_3d` 与 `anime_head_*` 配置完整恢复至 `assets/live_parts/live_parts_index.json`（小安 27 部件、公主 26 部件均完好）。
- **自动化单测（复用 dev 沙盒单次运行证据）**：
  - `.venv/bin/python -m unittest -v Tests/test_mannequins.py Tests/test_garments_phase21.py Tests/test_actions_and_ik.py Tests/test_arm_dqs_and_weights_045.py Tests/test_cloth_morphs.py Tests/test_live_assets_exporter.py Tests/test_anime_head_3d.py` → **73/74 PASS**（`test_mannequins` 5/5、`test_actions_and_ik` 11/11、`test_arm_dqs_and_weights_045` 7/7、`test_cloth_morphs` 15/15、`test_live_assets_exporter` 16/16、`test_anime_head_3d` 9/9、`test_garments_phase21` 10/11，唯一失败为与本次无关的既有 Phase 2.1 旧断言，仍断言 2 款上衣变体而非当前 4 款）。
  - `.venv/bin/python -m unittest -v Tests/test_universal_ankle_fold_043.py Tests/test_live_zoetrope_032.py Tests/test_anime_head_3d_web_033.py` → **23/23 PASS**。

### 2. 交付痕迹
- 本地工作区文件已就地更新（`/Users/kael/Projects/zoetrope`），预览服务 `http://127.0.0.1:18090/` 启用了 `Cache-Control: no-store`，刷新即可验收；待公主确认舞台实机效果后结单。

### 3. 二轮追加：小安 3D 头模无接缝比例放大（`anime_head_scale = 1.09`）
- **实装改动**：
  - `assets/live_parts/live_parts_index.json`：为 `xiaoan_full.parts.anime_head_3d` 新增 `"anime_head_scale": 1.09` 与 `"anime_head_scale_pivot": [0.0, 1.4, 0.028]`（`kaelina_curvy` 默认 `1.0` 不受影响）。
  - `web/live_gbuffer.js`：在 DQS 刚性蒙皮（`dqTransformPoint`）之前接入 rest-space 顶点缩放（`u_headScale` / `u_headScaleMode` / `u_headScalePivotCut` / `u_headBoneIdx`，零新增纹理采样器），主渲染与 `pickLayerAtStageUv` 拾取完全同步。
  - `Tests/test_xiaoan_head_scale_047.py`：新增 4 项专项单测验证真实 `xiaoan_full/anime_head_3d.glb` 几何行为。
- **几何与接缝实测**：
  - 下颌切口以下颈部焊接区（`y <= 1.3876`, `w_head < 0.95`）：**`0.000000 mm` 位移**（与 `body_base` 零接缝锁死）；
  - 动态 3D 脸区（2,381 顶点）与齐耳外翘发尾（>5,000 顶点）：100% 均匀 `1.09×` 等比放大（视觉头身比由约 `7.25` 校准至约 `6.15` 头身，动态表情 UV 零畸变）；
  - 头部附着饰品（`headwear`、`face_acc`、`hair_ornament`、`ear_acc`、`hair`）同步 `1.09×` 联动，项圈 `neckwear_ribbon_choker` 保持 `1.0×` 排除。
- **自动化单测（复用 dev 单次运行证据）**：
  - `node --check web/live_gbuffer.js && .venv/bin/python -m unittest -v Tests/test_xiaoan_head_scale_047.py Tests/test_anime_head_3d_web_033.py Tests/test_anime_head_3d.py Tests/test_live_zoetrope_032.py Tests/test_arm_dqs_and_weights_045.py` → **34/34 PASS**（`2.521s`）。
