---
id: phase4_v3_holographic_left_brain_50k_verify_089
title: Phase 4 v3 全息解包条件化左脑 50k 对照验证脚本（门禁 3 破局快测）
status: completed
priority: high
tags:
- phase4-v3
- left-brain
- holographic-cond
- eval
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# Phase 4 v3 全息解包条件化左脑 50k 对照验证脚本（门禁 3 破局快测）

## 任务目标与背景
构建门禁 3 终极下游功能验收脚本：在 `corpus_planb_50k` 同源基准上，用冻结 Phase 1 v3 (`HolographicCharEncoderV3CUDA`) + 冻结 Phase 0 v4 零跳连解包器 (`HierarchicalGodUnfolderV4CUDA`) 驱动 32-D 序列流左脑 (`HolographicBrocaWaveFlowLeftBrain`)，正面消融验证「有序全息词块槽条件化」能否彻底打破 `#075` 词袋乱序瓶颈（`Unseen CharAcc 26.8%` / 长句 `8.7%`）。

### 核心设计与防坑要求
- 严格遵守 `#049`：零跳连（只吃单一 `z_god_pred` 经 `HierarchicalGodUnfolderV4CUDA` 解包）、纯 32-D 白化 `h_sub` 操作（零 992-D 零空间泄漏）。
- 新增 `HolographicSlotConditioner`：将 L2 32 叶槽（融合父级 L1 向量 `c_hat_l1`、叶向量 `u_hat_l2`、L1/L2 门控概率、多频正弦 `pos_hat_l2`）按预测句内相对位置 `pos_hat_l2` 升序排列后注入左脑 Cross-Attention 记忆库，并与画布槽位正弦 `rel_pos` 形成天然空间位置对齐。
- 支持 `--cond_mode holo_unfold | flat_zgod | oracle_h_tokens` 三路科学消融，以及 `z_god` 空腔扰动扫测（`alpha = 1.0/0.85/0.70/0.55` 经 Unfolder 端到端传导）与主宾互换落字对照审计。
- 严格遵守 `#075/#077` 指标铁律：以顺序敏感指标（`CharAcc (PredLen/OracleLen)`、`BigramF1`、长短句拆解、`Train[:200]` vs `Val`、`OrderRetention` + `UnigramBagF1` 对照）为核心判据，并修复 `#074` `OracleLen` `+2/+6` 画布长度不一致小 bug。
- 复用 `model/phase2_translator_v3_cuda.py` 的 `ContinuousToTextTranslator32DCUDA`（支持独立加载已训声带或现场微训）。

### 目标文件
- `evals/verify_phase4_v3_holographic_50k.py`
- `tests/test_verify_phase4_v3_holographic_50k.py`

### 参考知识库
- `kb/plan_b_2plus1_wave_flow_50k_verification_075.md`
- `kb/phase0_v4_muvera_sonar_hierarchical_god.md`
- `kb/049.md`
- `kb/encoder_compositional_meaning_probe_077.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证（Track 1）**：
  - 离线单测：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_verify_phase4_v3_holographic_50k.py` -> **5/5 tests PASSED in 4.821s（exit code 0）**：
    - Test 1：`HolographicSlotConditioner` 严格 `#049` 零跳连签名、按 `pos_hat_l2` 升序重排活跃槽、全低门控 SDPA 安全兜底、冻结 Unfolder 梯度穿透通过；
    - Test 2：`HolographicBrocaWaveFlowLeftBrain` 在 `L=16` 与 `L=64`（突破 32 字硬墙）下覆盖 `holo_unfold / flat_zgod / oracle_h_tokens` 三路消融与全 PAD `ctx_mask` NaN 防护，两轮 `float64` 正交投影将 Oracle 32-D 子空间泄漏压至 `~5.9e-7 (< 1e-5)`；
    - Test 3：`parallel_1shot / b1_blockwise / wave_2plus1` 三路采样与统一 `+6` 画布修复（解决 `#074` 偏差）验证通过；
    - Test 4：顺序敏感指标（`CharAcc / BigramF1 / UnigramBagF1 / OrderRetention`）验证打乱词序文本高字袋低 BigramF1（严守 `#075/#077`）；
    - Test 5：端到端 `steps=2` 冒烟（含 `ContinuousToTextTranslator32DCUDA` 联调、主宾互换落字审计 `eval_role_swap_reconstruction`、空腔扫测 `eval_cavity_sweep` 与 JSON/Markdown 报告输出）通过。
- **交付产物**：[verify_phase4_v3_holographic_50k.py](file:///Users/kael/workbench/HollyShit/evals/verify_phase4_v3_holographic_50k.py)、[test_verify_phase4_v3_holographic_50k.py](file:///Users/kael/workbench/HollyShit/tests/test_verify_phase4_v3_holographic_50k.py)。

- **交付与环境流向（Track 2）**：Commit `9769b03` 已推送至 `catclever/HollyShit` `origin/main`（`f579dbe..9769b03`），`kb/playbook.md` 已同步更新。
