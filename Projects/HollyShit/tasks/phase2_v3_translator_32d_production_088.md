---
id: phase2_v3_translator_32d_production_088
title: Phase 2 v3 纯 32-D 声带翻译器生产模块（CUDA + MLX）与训练管线转正
status: completed
priority: high
tags:
- phase2-v3
- translator32d
- cuda-mlx
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# Phase 2 v3 纯 32-D 声带翻译器生产模块（CUDA + MLX）与训练管线转正

## 任务目标与背景
将 `#074/#075` 实测 99.97% 准确率的纯 32-D 声带翻译器 `ContinuousToTextTranslator32D` 抽离并转正为 Phase 2 v3 独立生产模块（保留旧版 1024-D `phase2_translator_*` 不覆盖），支持 CUDA 与 Apple MLX 双架构推理及冻结 Phase 1 v3（兼容 v2）全量/增量训练（取代旧 1024-D backlog `#030`）。

### 架构铁律与防坑要求
- 严格规避 Graveyard `#1`（Deblur Trap）：无偏中心线性锚点 `anchor_proj (32 -> hidden)`，中心坐标零破坏性噪声；`neighbor_conv (k=3)` 中心抽头 `[:, :, 1]` 严格置零，仅在邻域支路施加可配置抖动；门控残差融合（`neighbor_gate` 零权重初始化、偏置 `-2.0`）。
- 严格规避 Graveyard `#2`（Mixed PAD CE）：解耦 `valid_head (hidden -> 64 -> 2)`，仅在有效槽位算词表 CE，PAD 槽注入 `u ~ U(0, 0.25) * sub_std` 扰动确保 `sigma=0.20` 下终止门 100% 稳定。
- 突破 32 字硬墙（支持变长 `max_seq_len=128` 标点/代码子句），内置 Colab Drive 挂载硬门禁（`#064`）、`--auto_resume`、`.safetensors` 导出（CUDA→MLX 数值严格等价验证）。

### 目标文件
- `model/phase2_translator_v3_cuda.py`
- `model/phase2_translator_v3_mlx.py`
- `training/train_phase2_v3_translator_cuda.py`
- `tests/test_phase2_v3_translator_32d.py`

### 参考知识库
- `kb/plan_b_32d_translator_and_broca_flow_verification_074.md`
- `kb/plan_b_2plus1_wave_flow_50k_verification_075.md`
- `kb/nextgen_translator_blueprint.md`
- `kb/graveyard/grave.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证（Track 1）**：
  - 全量离线单测 + Apple Silicon Metal 实机 CUDA ↔ MLX 数值等价校验：`HF_HUB_OFFLINE=1 REQUIRE_MLX_PARITY=1 PYTHONPATH=. .venv/bin/python tests/test_phase2_v3_translator_32d.py` -> **4/4 tests PASSED（exit code 0）**：
    - Test 1（Graveyard `#1` 中心置零与邻域隔离）：center tap forward diff=`0.0`、grad=`0.0`，中心无噪锚点与邻域门控隔离验证通过；
    - Test 2（Graveyard `#2` 解耦终止门与小尾巴截断）：有效位纯词表 CE + PAD 槽 `U(0, 0.25)*sub_std` 扰动 + `decode_greedy` 截断验证通过；
    - Test 3（CUDA ↔ MLX 实机 Metal 数值等价）：`L=16 / 72 / 128`（突破 32 字硬墙）下 `vocab max_diff = 1.25e-6 ~ 1.43e-6`、`valid max_diff = 1.91e-6 ~ 2.62e-6`、`decode_greedy` 100% 逐字完全一致；
    - Test 4（端到端微训 + 断点续训）：冻结 P1 v3 / v2 自动识别加载、`.jsonl`/`.txt`/`.parquet` 长短句切分、12 步微训（loss `9.8574 -> 7.2252`）、4 档噪声扫测（`sigma=0.0..0.10` Valid/PAD=`1.0000`、`0.20`=`0.9881`）、`--auto_resume`（`step 12 -> 18`, loss `6.2654`）与 Colab Drive 挂载硬门禁全部通过。
- **交付产物**：[phase2_translator_v3_cuda.py](file:///Users/kael/workbench/HollyShit/model/phase2_translator_v3_cuda.py)、[phase2_translator_v3_mlx.py](file:///Users/kael/workbench/HollyShit/model/phase2_translator_v3_mlx.py)、[train_phase2_v3_translator_cuda.py](file:///Users/kael/workbench/HollyShit/training/train_phase2_v3_translator_cuda.py)、[test_phase2_v3_translator_32d.py](file:///Users/kael/workbench/HollyShit/tests/test_phase2_v3_translator_32d.py)（旧版 `phase2_translator_*` 零改动）。

- **交付与环境流向（Track 2）**：Commit `9769b03` 已推送至 `catclever/HollyShit` `origin/main`（`f579dbe..9769b03`），`kb/playbook.md` 已同步更新。
