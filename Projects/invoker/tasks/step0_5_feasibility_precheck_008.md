---
id: step0_5_feasibility_precheck_008
title: 'Step 0.5: 三基座现成 SAE 与 MLX 可行性预检'
status: completed
priority: high
tags:
- track1
- sae_forge
- mlx
- precheck
session: null
---

## 任务目标与背景
Step 1 的前置门（约半天）。未通过不开工 Step 1。

## 实施要点
1. **权重存在性**：核实 `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50`、`Qwen/SAE-Res-Qwen3.5-9B-Base-W64K-L0_50`、`decoderesearch/gemma-4-saes` 是否存在、覆盖哪些层、格式（.sae.pt / .safetensors）、激活类型（TopK / JumpReLU）、训练语料中文占比（如有）。
2. **MLX 支持**：mlx-lm 对 Qwen3-8B / Qwen3.5-9B（Gated DeltaNet）/ Gemma 4（PLE、layer_scalar）的加载支持；类级 `__call__` Hook 能否拿到 full_attention Block 输出。
3. **迁移损耗**：在实际部署权重（MLX 8-bit / bf16，记录是 Base 还是 Instruct）上，用少量中文文本实测 Base 训练 SAE 的 FVU，并与 bf16 Base 对照。
4. **内存预算**：64GB Mac 上各基座 8-bit/bf16 + 单层 SAE 的峰值内存。

## 交付验收清单
- [ ] 三基座可行性矩阵（权重存在 / 层覆盖 / MLX 加载 / Hook 可达 / FVU / 峰值内存）
- [ ] 不可行项的替代方案（如某基座无现成 SAE 则退出对比或替换）
- [ ] 结论写回 Task 003 并判定是否开工

## 设计文档
- `docs/alchemy_v2_design_review.md` P1-1；`kb/alchemy_dual_track_architecture.md`（v2.1 §2/§4）

## 验证结论
- **质量验证**：
  - `dev` A 单测验收：`/Users/kael/workbench/magician/alchemy/.venv/bin/pytest -v alchemy/sae_forge/tests/test_precheck_probe.py` -> `16 passed in 1.23s`（覆盖 `Qwen-Scope` `apply_b_dec_to_input=False` 自动判定、`--apply-b-dec` CLI 透传与 JumpReLU `cfg.json` 保留）。
  - `--phase hf` 与 `--phase mlx_synth` 探针：全部 3 个合成 MLX 主干（`qwen3` / `qwen3_5` / `gemma4`）`shape_ok=true`、`logits_invariant_ok=true`、`hook_cleanup_ok=true`，且 `qwen3_5` 命中 `linear_attention_guard_ok=true`。
  - 真实权重与 10 篇中文文学激活实测（Attention Sink 过滤，禁止 4-bit）：
    - `Qwen/Qwen3-8B` L20：`bf16` FVU=`0.4107` / Cos=`0.8730` / L0=`50.0`（峰值 `15.36 GB`）；内存 `8-bit (g64, 8.500 bpw)` FVU=`0.4110` / Cos=`0.8730` / L0=`50.0`（推理峰值 `8.29 GB` / Active `8.11 GB`）。
    - `Qwen/Qwen3.5-9B` L19（Colab L4 `bf16`）：`Base` FVU=`0.3795` / Cos=`0.8689` / L0=`50.0`；`Instruct` FVU=`0.4066` / Cos=`0.8623` / L0=`50.0`（L4 峰值 `17.60 GB`）。
    - `google/gemma-4-E4B-it` L35：本机 MLX `bf16`（推理峰值 `14.02 GB`）vs 内存 `8-bit`（`7.68 GB`）激活 Cos=`0.998924`；但 `decoderesearch/gemma-4-saes` L35（Base 英文 Pile 训练，`apply_b_dec=True`, `threshold=1.795073`）在 `-it` 中文残差下崩溃（Pooled FVU=`109.77`, L0=`6849.2`；关闭减偏置诊断 FVU=`3.15`, Cos=`0.9066`, L0=`237.6`）。
- **交付轨迹**：
  - 核心探测与适配器基线：`alchemy/sae_forge/__init__.py`、`alchemy/sae_forge/precheck_probe.py`、`alchemy/sae_forge/tests/test_precheck_probe.py`（已合并至主工作区，待用户验收确认后 commit）。
  - 预检报告：`~/.gemini/Projects/invoker/docs/step0_5_feasibility_report.md` 及对应用户 Artifact，结论已同步写入 Task #003；本机临时目录 `/tmp/sae_precheck_hf` 已彻底清理（磁盘剩余 `35 Gi`）。

- Git 归档提交：Commit `ed82708`（13 files，源码已纳入 `main`，`alchemy/data/` 由 `.gitignore` 严格隔离）。
