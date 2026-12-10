---
id: base_body_parametric_mannequins_008
title: Stage 1：构建多比例多体型参数化人体基模库与统一标准骨架
status: completed
priority: high
tags:
- roadmap
- stage-1
- mannequin
- rigging
session: conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30
---

# Stage 1：构建多比例多体型参数化人体基模库与统一标准骨架

## 任务目标与背景
路线图 Stage 1（人体基模库）：建立共享统一标准骨骼层级（含双手 30 指骨与头部朝向）的多比例、多体型人体基模体系。

### 核心目标与交付
1. **统一骨骼与接口规范**：定义标准骨骼命名、Rest Pose（A-Pose/T-Pose）与部件挂点约束，确保所有体型复用同一套动作库。
2. **自然比例同拓扑参数化基模（`5.5 ~ 8` 头身）**：基于 `VRoid` / `SMPL-X`（或参数化 Blendshape 滑块）构建 `3–4` 档成人标准体型预设（如娇小、匀称高挑、丰满曲线、少年/成男），共享完全一致的连续无缝人体 UV 展开（支持贴身/清凉夏装穿搭，消除肩胯关节撕裂与穿帮）及关节防塌陷修正形态键。
3. **跨比例独立基模（`3` 头身 Q 版）**：单独构建与自然比例共享骨骼命名但独立 UV 画纸比例的 Q 版素体。
4. **验收标准**：导出标准 `.blend` / `.glb` 基模资产与连续人体 UV 校验脚本，确认不同成人胖瘦体型共用同一张皮肤画纸贴图无错位。

起源对话：`conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30`；参考规范：`kb/zoetrope_uv_reel_architecture_and_mvp.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 用户确认的落地范围（2026-12-10）
- **基模几何方案**：下载轻量开源 `MPFB2`（MakeHuman CC0 基础网格 + 参数化形态滑块，约 ~45 MB），直接接入本机 `.venv` 的 `bpy 5.0.1` 离线生成，同时保留 `vrm_adapter` 热替换接口。
- **首批导出 2 档成人同拓扑基模**（严格对齐隔壁 `xiaoan-tamagotchi/shared/body_presets.json` 体型比例定义，代码与资产命名保持纯净专业）：
  1. `xiaoan_full`（柔和丰润体型：胸 +2、小腹 +1、臀 +1、大腿 +1，约 162cm / ~6.4 头身）；
  2. `kaelina_curvy`（高挑纤腰沙漏体型：锁骨窝 -1、胸 +3、侧腰/后腰/小腹 -1、臀 +1、小腿 -1，约 168cm / ~6.8 头身）。
- **挂点补充**：在 6 个基础部件挂点外额外预留 `tail_slot`（骨盆尾椎挂点，供后续 `#009` 挂载耳朵/尾巴等饰件），并保留 `body_presets.json` 配置驱动，随时可扩展更多档位与 `chibi_3h`。

## 验证结论
- 质量与功能验证：
  - 本机 Metal GPU 全量构建与对比渲染：`/Users/kael/Projects/zoetrope/.venv/bin/python /Users/kael/Projects/zoetrope/mannequins/build_mannequins.py --preset all --render-review` 通过（耗时 `17s`，退出码 `0`），`xiaoan_full`（`1.5289m`，腰臀比 `0.6926`）与 `kaelina_curvy`（`1.7475m`，腰臀比 `0.6423`）实测 `topology_identical=True`、`uv_identical=True`、`bone_count_identical=True`（`13,380` 顶点、`13,378` 面、`uv_sha256=16cc1fc069f1...`、`52` 骨含 30 指骨、`7` 挂点），已肉眼目检 `assets/mannequins/mannequins_review_sheet.jpg` 四视图与 +65° 抬臂 / -54° 屈膝 / 握指变形无塌陷。
  - 合并后自动化单测：`/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests/test_mannequins.py -v` 全部通过（`Ran 5 tests in 0.005s — OK`）。
- 交付与环境流向：已合并正式代码 `mannequins/{__init__.py,rig_spec.py,body_presets.json,vrm_adapter.py,build_mannequins.py}`、`Tests/test_mannequins.py`，产物落盘于 `assets/mannequins/{xiaoan_full,kaelina_curvy,rig_spec.json,mannequins_index.json,shared_skin_test_sheet.png,mannequins_review_sheet.jpg}`，规范已沉淀至 `kb/zoetrope_stage1_mannequin_and_rig_spec.md`。待用户验收。

## 第二轮精调定标与验证结论（2026-12-10）
- 质量与功能验证：
  - 按用户要求加入纯躯干 `underbust_circumference_m`（下胸围）与 `bust_underbust_diff_cm`（上下围差）独立测量，并完成 `xiaoan_full` 与 `kaelina_curvy` 体型滑块精调后执行 `/Users/kael/Projects/zoetrope/.venv/bin/python /Users/kael/Projects/zoetrope/mannequins/build_mannequins.py --preset all --render-review`（退出码 `0`，`METAL_GPU` 18s）：
    - `xiaoan_full`：`H=1.6016m`、`Bust=86.0cm`、`UB=69.9cm`（`Diff=+16.0cm` C-cup）、`Waist=65.3cm`、`Hip=95.1cm`（`w=36.2cm, d=20.6cm`）、`Calf=11.01cm`
    - `kaelina_curvy`：`H=1.7202m`、`Bust=91.5cm`、`UB=68.8cm`（`Diff=+22.6cm`）、`Waist=60.1cm`、`Hip=92.6cm`（`w=33.2cm, d=21.8cm` 收窄横宽强化挺翘）、`Calf=9.62cm`
    - `topology_identical=True`、`uv_identical=True`（`13,380` 顶点、`13,378` 面、`uv_sha256=16cc1fc069f1...`）。
  - 合并后单测：`/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests/test_mannequins.py -v` 全部通过（`Ran 5 tests in 0.006s — OK`）。
- 交付与环境流向：已合并更新 `mannequins/body_presets.json`、`mannequins/build_mannequins.py`、`Tests/test_mannequins.py`，刷新 `assets/mannequins/` 全部 `.blend`/`.glb`/审查图与 `kb/zoetrope_stage1_mannequin_and_rig_spec.md`。待用户最终确认。

## 第三轮精调定标与验证结论（2026-12-10）
- 质量与功能验证：
  - 按用户要求调整 `xiaoan_full`（整体略丰润、`Hip` 增至 `99.1cm` 更圆润）与 `kaelina_curvy`（整体略清瘦、`macro.muscle=0.65` + `pelvis-tone=0.74` + `stomach-tone=0.68` 肌肉紧实）后执行 `/Users/kael/Projects/zoetrope/.venv/bin/python /Users/kael/Projects/zoetrope/mannequins/build_mannequins.py --preset all --render-review`（退出码 `0`，`METAL_GPU` 19s）：
    - `xiaoan_full`：`H=1.6044m`、`Bust=87.1cm`、`UB=71.1cm`（`+15.97cm` C-cup）、`Waist=68.2cm`、`Hip=99.1cm`（`w=36.9cm, d=22.4cm`）、`Thigh=60.0cm`、`Calf=11.29cm`
    - `kaelina_curvy`：`H=1.7226m`、`Bust=90.6cm`、`UB=67.9cm`（`+22.76cm`）、`Waist=59.7cm`、`Hip=91.2cm`（`w=32.4cm, d=21.7cm`）、`Thigh=52.6cm`、`Calf=9.38cm`
    - `topology_identical=True`、`uv_identical=True`（`13,380` 顶点、`13,378` 面、`uv_sha256=16cc1fc069f1...`）。
  - 合并后单测：`/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests/test_mannequins.py -v` 全部通过（`Ran 5 tests in 0.007s — OK`）。
- 交付与环境流向：已合并更新 `mannequins/body_presets.json`、`mannequins/build_mannequins.py`（支持 `--presets-file`）、`Tests/test_mannequins.py`，刷新 `assets/mannequins/` 全部资产与 `kb/zoetrope_stage1_mannequin_and_rig_spec.md`。待用户验收。
