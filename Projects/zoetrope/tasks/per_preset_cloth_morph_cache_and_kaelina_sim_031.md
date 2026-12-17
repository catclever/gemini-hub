---
id: per_preset_cloth_morph_cache_and_kaelina_sim_031
title: '按体型分目录物理布料形态键缓存与公主全幅度上撩仿真（兼容 #028 Morph Target）'
status: completed
priority: medium
tags:
- cloth-sim
- morph-targets
- multi-character
- kaelina
session: conversation://bdc605a8-1861-4479-8ab0-eb70c58186f6
---

## 任务目标与背景
目前离线布料仿真缓存目录 `assets/parts/cloth_morphs/` 采用单层扁平命名（`<part_id>_cloth_morphs.npz`），仅存有小安（`xiaoan_full`）体型的物理上撩/组合形态键；当切换到公主（`kaelina_curvy`）或任意其他新体型时，因顶点数/UV SHA 校验不匹配只能回退到早期保守解析公式 `state_hem_lifted`（上衣仅微露腰腹、裙摆仅单侧轻撩），无法呈现小安同款的整片高撩至腰际/胸下真实布料褶皱。

本任务将布料形态键缓存升级为**按体型分目录的通用多体型架构**，为 `kaelina_curvy` 生成全套物理布料 `.npz` 形态键；同时该按体型 `.npz` 位移包可直接在 **`#028` Live Zoetrope 实时骨骼 G-Buffer 引擎**中作为原生 GPU Morph Target 复用，零浪费。

## 核心范围
1. **按体型分目录的缓存架构升级**：
   - 升级 `garments/cloth_sim.py` 与 `garments/state_engine.py`（`load_cloth_morph_pack` / `apply_garment_state_shape_keys`）：支持按 `mannequin_preset` 解析目录 `assets/parts/cloth_morphs/<mannequin_preset>/<part_id>_cloth_morphs.npz`（兼容迁移现有 `xiaoan_full` 缓存并保留旧路径回退）。
   - `ctx` / `bake_layered_reels.py` 自动透传当前 `mannequin_preset`，确保任意新体型都能精准命中各自对应的物理布料包。
2. **公主（`kaelina_curvy`）全量物理布料形态键烘焙**：
   - 运行 `garments/cloth_sim.py --preset kaelina_curvy`，产出 `kaelina_curvy` 体型下所有支持上撩/下拉/组合态服装的 5 档物理形态键 `.npz`（`top_fitted`、`top_puff_sleeve`、`top_sailor_blouse`、`dress_camisole_mini`、`bottom_skirt_a_line`、`bottom_skirt_pleated_long`、`bottom_skirt_pencil`、`inner_top_camisole`、`inner_top_tube_top`、`outerwear_cloak`）及 `cloth_sim_report.json`（零穿模校验通过）。
3. **跨引擎复用到 `#028`（Live Zoetrope）**：
   - 明确 `.npz` 顶点位移与 glTF / WebGL2 Morph Target 的导出映射契约，使 `#028` 实时引擎可直接挂载这套按体型物理上撩形态键（既服务旧版灯筒增量重烘，也原生服务 `#028` 实时渲染）。

## 前置依赖与交接说明
- 来源交接：由 `#026`（公主 Kaelina 2D 精绘头模与衣橱齐平）收口阶段排查跨体型上撩差异时沉淀。
- 关联任务：`#026`（已修完跨体型解析兜底回退 Bug）、`#028`（实时骨骼引擎 Morph Target 直接复用）、`#030`（级联壳层防穿模治理）。

## 交付验收清单
- [ ] `assets/parts/cloth_morphs/<mannequin_preset>/<part_id>_cloth_morphs.npz` 分体型目录机制落地并通过单元测试（覆盖 `xiaoan_full` 与 `kaelina_curvy` 隔离命中及未知体型安全回退）
- [ ] `kaelina_curvy` 全套服装 `cloth_sim.py` 仿真生成完毕且 `uv_ok=True`、零穿模校验通过
- [ ] （可选 / 视 `#028` 进度）接入 `#028` 实时 Morph Target 管线或为公主转盘增量刷新高幅度物理上撩图集

## 验证结论（按体型分目录物理布料缓存与公主 11/11 零穿模仿真 + #028 跨引擎复用）

1. **按体型分目录缓存架构与严格隔离（`garments/state_engine.py`, `garments/cloth_sim.py`, `garments/bake_layered_reels.py`）**：
   - 单测验证：`.venv/bin/python -m py_compile garments/state_engine.py garments/cloth_sim.py garments/bake_layered_reels.py tests/test_cloth_morphs.py && .venv/bin/python tests/test_cloth_morphs.py -v` → **15/15 PASSED (0.381s, 0 failed, 0 skipped)**，覆盖 `infer_mannequin_preset`、`resolve_cloth_morph_path`、严格跨体型隔离与未知体型安全回退、旧扁平路径兼容、`extract_body_cloth_landmarks`、凸胸线性弦守卫 `_enforce_linear_chord_clearance` 与 `describe_cloth_morph_to_gltf_contract` 与 `#028` 导出器/WebGL2 引擎契约对齐。
   - 现有 `xiaoan_full` 11 份 `.npz` 与 `cloth_sim_report.json` 已迁移至 `assets/parts/cloth_morphs/xiaoan_full/`（并保留扁平旧路径以兼容 `#029` 回归测试，且跨体型读取受 `mannequin_preset` 严格拦截零串用）。
2. **公主 `kaelina_curvy` 全套 11 件物理布料离线仿真实测**：
   - 执行 `.venv/bin/python garments/cloth_sim.py --preset kaelina_curvy`（全量 182.51s + `outerwear_cardigan`/`bottom_skirt_pleated_long` 局部精修复测 36.08s + 17.46s），产出 `assets/parts/cloth_morphs/kaelina_curvy/` 下全部 11 份 `.npz`（`top_puff_sleeve`, `top_fitted`, `top_sailor_blouse`, `dress_camisole_mini`, `inner_top_camisole`, `inner_top_tube_top`, `bottom_skirt_a_line`, `bottom_skirt_pleated_long`, `bottom_skirt_pencil`, `outerwear_cardigan`, `outerwear_cloak`）与 `cloth_sim_report.json`：**`all_uv_ok=True | all_zero_clip=True | posed_idle_zero_clip=True (5/5 裙装与连衣裙)`**。
3. **跨引擎原生复用至 `#028` Live Zoetrope**：
   - 执行 `.venv/bin/python garments/export_live_assets.py --preset kaelina_curvy`（18.63s），公主全部 11 件物理服装 `.glb` 已自动注入原生 GPU Morph Targets（`top_fitted`: `morphs=12, cloth=True`；`top_puff_sleeve`/`top_sailor_blouse`: `morphs=13, cloth=True`；`dress_camisole_mini`: `morphs=11, cloth=True`；三款裙装: `morphs=10, cloth=True`；`inner_top_*`: `morphs=9, cloth=True`；`outerwear_cardigan`: `morphs=6, cloth=True`；`outerwear_cloak`: `morphs=2, cloth=True`），在 Live 模式下直接支持公主全幅度 0%→100% 物理上撩与下拉形变。
4. **交付追踪**：
   - 所有代码草稿已合并至主干工作区 `/Users/kael/Projects/zoetrope` 并清理 `.bak` 临时文件；规范沉淀至 `kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md`。

## 状态收口说明（记录为放弃 / 由 Live 2.0 统一实时穿脱与视觉方案替代）
- 说明：看板状态枚举仅含 `backlog / active / in_review / completed` 四态（无独立 `abandoned` 态），故按规范收口至 `completed` 并在正文显式标记 **`[已放弃 / Superseded]`**。
- 转向原因：虽然分体型 `.npz` 缓存与公主物理上撩数据已生成完毕，但纯静态 Morph 位移无法单独解决实时模式下的堆叠褶皱动态光影、变形后宿主骨骼重锚定及与 2D 头的空间联动问题；后续统一由 `#032`（Live Zoetrope 2.0 零资产负担实时穿脱褶皱、骨骼重锚定、细分超采样与 2D 头 3D 椭球深度壳方案）承接。
