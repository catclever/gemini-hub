---
id: phase4_5_zgod_planning_and_zclause_bridge_integration_059
title: Phase 4/5 双脑衔接：右脑 z_god 语义星云规划与 Z_clause 流匹配结晶桥联调
status: completed
priority: medium
tags:
- phase4
- phase5
- bicameral
session: conversation://ce5e032f-64e2-4311-974a-55cddb715c0d
---

# Phase 4/5 双脑衔接：右脑 z_god 语义星云规划与 Z_clause 流匹配结晶桥联调

## 任务目标与背景
衔接新版双头 `TinyCharEncoderCUDA` 至下游 `ContinuousToTextTranslatorCUDA`、Phase 4 左脑 (`LeftBrainCrystallizer`) 与 Phase 5 右脑 (`MultiStreamRightBrain`)：
1. 全链路消除 `mask=None` 裸调漏洞，统一走强制掩码 `encoder.encode_tokens` / `encoder.encode_dual`；
2. 左脑通过 `bind_encoder_subspace(encoder)` 直接锁定 Phase 1 v2 原生正交等方差 32-D 字符锚点子空间 `QR(encoder.char_subspace_proj.weight.T)`，废除旧版无中心化标量均值 PCA 导致的 `PC1` 垄断；
3. 右脑升级为 v5 双空间规划与桥接架构：Mamba 主流/伴随流在 1024-D 实心球面语义空间 $z_{\text{god}}$（支持 `--semantic_source {z_god, s_pool}`）上演进宏观语义轨迹并预测下一句语义星云包络 $(\mu_{\text{sem}}, \sigma_{\text{sem}})$ 与对比检索（InfoNCE），再结合因果回看槽检索以 $(\text{Mamba } h_t, \hat{s}_{t+1})$ 条件驱动 $K=4$ OT-CFM `ThoughtFlowMatcher` 吹向 $Z_{\text{clause}}$ 交由左脑结晶落字。

## 实施要点
- `training/train_translator_cuda.py`: 替换手动无掩码循环为 `encoder.encode_tokens(w_tgt, valid_mask.float())`；兼容加载 v2/legacy 编码器权重。
- `model/flow_unet_cuda.py` & `training/train_phase4_hippo_flow_cuda.py`:
  - 新增 `FlowMatching1DUnet.bind_encoder_subspace(encoder)`，提取 `encoder.char_subspace_proj.weight.T` 经带正对角符号约定的 QR 正交化写入 `subspace_proj` 并置 `_subspace_locked=True`；`calibrate_manifold` 在锁定态下仅校准 `manifold_mean/std`，非锁定回退分支改为逐维去均值（`dim=0`）而非标量均值；
  - `train_phase4_hippo_flow_cuda.py` 中 `encode_tokens` 委托至 `encoder.encode_tokens(token_ids)` 并调用 `unet.bind_encoder_subspace(encoder)`。
- `model/bicameral_right_brain.py`, `training/train_phase5_mamba_flow_cuda.py`, `training/train_phase5_right_brain_stage1.py`:
  - `encode_tokens` 委托至 `encoder.encode_tokens(token_ids)`；新增 `encode_clause_bank_dual(...) -> (z_clause_bank, s_sem_bank)`，单次前向通过 `encoder.encode_dual` 同时产出 $Z_{\text{clause}}$ 与 $z_{\text{god}}$（或 `s_pool`）；
  - `MultiStreamRightBrain` 新增 1024-D 逐维白化 `s_mean` / `s_std` / `s_calib_steps`（严格 `.float()` 防止 BF16 `lerp_` 报错）、语义星云头 `sem_prior_head`（预测下一句白化 $z_{\text{god}}$ 的 $(\mu_{\text{sem}}, \sigma_{\text{sem}})$）与条件融合投影 `sem_bridge_proj`；
  - 当传入 `s_main_seq`（或 `s_discourse_seq`）时：Mamba 在白化 $z_{\text{god}}$ 上演进得到 $h_t$，`sem_prior_head` + `infonce_proj` 监督下一句真值 $s_{t+1}$，并以计划语义向量 $s_{\text{cond}}$（训练期支持真值/预测混合调度以避免曝光偏差，推理期采样自 $(\mu_{\text{sem}}, \sigma_{\text{sem}})$）注入 `PriorHead` 与 `ThoughtFlowMatcher` 的条件特征 $h_{\text{flow}} = h_t + \text{sem\_bridge\_proj}(s_{\text{cond}})$，驱动 $K=4$ OT-CFM 生成 $Z_{\text{clause}}$；`z_lookback_seq` 继续保持在 $Z_{\text{clause}}$ 空间执行 Straight-Through Top-1 词汇槽回看；
  - 闭环自回归推理（`evaluate_stage1` / `step`）在解码重编码时通过 `encode_dual` 同步回填下一句的 $s_{\text{next}}$（进 Mamba）与 $z_{\text{next}}$（进回看池），无解码器纯潜空间步进时支持从 `sem_prior_head` 自洽推进；當未传 `s_main_seq` 时 100% 向后兼容旧版单空间调用与旧版权重升级钩子。
- `dev_tests/test_phase4_5_dual_space_bridge.py`: 覆盖掩码一致性、`bind_encoder_subspace` 正交锁定、双空间右脑前向/反向梯度流、BFloat16/FP32 校准兼容性、旧版 checkpoint 升级钩子及合成序列收敛与闭环 Rollout 测试。

## 交付验收清单
- [ ] `train_translator_cuda.py` 切换为强制掩码 `encoder.encode_tokens`
- [ ] `FlowMatching1DUnet.bind_encoder_subspace` 与 `train_phase4_hippo_flow_cuda.py` 原生正交 32-D 子空间锁定实现
- [ ] `encode_clause_bank_dual` 与 `MultiStreamRightBrain` v5 ($z_{\text{god}}$ 规划 + $Z_{\text{clause}}$ CFM 桥接) 实现并接入 `train_phase5_right_brain_stage1.py`
- [ ] `dev_tests/test_phase4_5_dual_space_bridge.py` 端到端测试全部通过

## 验证结论 (双轨验收)
1. **质量验证 (Quality Verification)**:
   - 命令: `.venv/bin/python3 dev_tests/test_phase4_5_dual_space_bridge.py` (Exit Code: `0`) & 全链路 16 模块规范导入验收 (`ALL_CANONICAL_IMPORTS_OK`)
   - 实测证据:
     - `[Test 1]` `encode_tokens` `<PAD>` 掩码零泄露 (`pad_diff = 0.0e+00`)，单次 Transformer 前向 `encode_clause_bank_dual` 与独立调用逐元素完全等价 (`z_diff = 0.00e+00`, `s_diff = 0.00e+00`) 且空句行严格归零。
     - `[Test 2]` `FlowMatching1DUnet.bind_encoder_subspace(encoder)` 正交绑定精度 `eye_err = 8.34e-07`、`subspace_locked = 1` 在 `calibrate_manifold` 中严格免疫覆盖，未锁回退路径修复为逐维中心化 (`pc1_bias_leak = 0.0000`)。
     - `[Test 3]` `MultiStreamRightBrain` v5 双空间规划 (`z_god` 1024-D 规划 + 条件 `Z_clause` $K=4$ OT-CFM 桥接 + `Z_clause` 词槽借用 `CausalContextLookback`) 全 5 子系统梯度连通、BF16 `calibrate_s`/`calibrate_z` 安全、v4->v5 `strict=True` 无损升级（未污染非持久缓存）。
     - `[Test 4]` 40 步双空间序列收敛实测 (`sem_cos = 0.9982 > 0.85`, `thought_cos = 0.9944 > 0.80`)，以及 `MultiStreamRightBrain -> LeftBrainCrystallizer -> ContinuousToTextTranslatorCUDA -> encode_dual` 端到端闭环推理零异常。
2. **交付追溯 (Delivery Trace)**:
   - 已原子合并至主干 `main`：
     - `training/train_translator_cuda.py`
     - `model/flow_unet_cuda.py`, `training/train_phase4_hippo_flow_cuda.py`
     - `model/bicameral_right_brain.py`, `training/train_phase5_mamba_flow_cuda.py`, `training/train_phase5_right_brain_stage1.py`
     - `dev_tests/test_phase4_5_dual_space_bridge.py`

- 远端发布追溯: Commit `9b126a646701e5fadbf2a07a0b33dce33d2d6b18` (`9b126a6`) 已推送至 `origin/main` (`e24ac73..9b126a6`)，工作树干净，`training/core` 子模块零侵入。
