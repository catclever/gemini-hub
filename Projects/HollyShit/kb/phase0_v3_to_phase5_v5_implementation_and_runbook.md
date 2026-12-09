---
title: Phase 0 v3 -> Phase 5 v5 全链路重构实现与训练手册
description: Phase 0 v3 去空腔各向同性 GodEncoder、Phase 1 v2 双头掩码 CharEncoder 与 Phase 4/5
  v5 双空间右脑桥接的完整实现要点、经验铁律与重训手册。
date: '2026-11-11'
---

# Phase 0 v3 (`GodEncoder`) -> Phase 1 v2 (`TinyCharEncoder`) -> Phase 4/5 v5 落地实现与训练手册

## 1. 核心架构突破与关键踩坑修复 (Empirical Invariants)

1. **$B < D$ 小 Batch 协方差秩塌缩与跨 Batch 队列白化 (`#057`)**
   - 当 mini-batch $B = 128/256 < D = 1024$ 时，单 batch 协方差矩阵秩不超过 $B-1$；任意一个固定低维子空间只要在 1024 个坐标轴上做正交旋转，就能同时满足每坐标单位方差并骗过单 batch 对角 VICReg。
   - 落地解法：`ManifoldFIFOQueue` 维护跨 batch 已中心化的历史球面向量队列，分别对当前 batch 与队列做独立零均值化（避免联合去均值引入 $(\mu_b - \mu_q)(\mu_b - \mu_q)^\top$ 的秩 1 均值漂移尖峰），再施加强正交不变的全谱白化项 $\frac{1}{D}\|C_{\text{mix}} - I_D\|_F^2$。

2. **5-Teacher 反向重建头的线性直连可读性 (`MultiViewReconstructionHeadsCUDA`)**
   - 若重建头纯靠多层非线性 MLP 还原 5 个 Teacher，下游 Phase 1 `TinyCharEncoder` 做蒸馏时 $z_{\text{god}}$ 的线性几何可读性会滞后，且受限于 `SiLU` 半波整流激活层的单侧符号容量。
   - 落地解法：每个 Teacher 重建头采用 `self.lin(h) + self.fc2(SiLU(self.fc1(h)))` 线性直连 + 残差非线性双通路，保证 5 个 Teacher 的全部语义主轴在 $z_{\text{god}}$ 中直接线性可分。

3. **全局根除 `mask=None` `<PAD>` 污染与 `93.5%` PC1 子空间垄断 (`#058` & `#059`)**
   - `TinyCharEncoderCUDA` / `TinyCharEncoderMLX` 现已在 `encode_tokens`、`encode_char_subspace`、`encode_dual` 与 `forward` 内部自动根据 `token_ids != 0` 生成因果安全掩码并严格清零 `<PAD>` 隐状态。
   - 新增原生正交 32-D 字符锚点子空间头 `char_subspace_proj(1024 -> 32)`（由 token 级 VICReg + Stiefel 正交约束 + 字符身份锚定联合训练，PC1 方差占比从 `93.5%` 压至 `~3.6%`）。
   - `FlowMatching1DUnet.bind_encoder_subspace(encoder)` 在左脑训练初始化时直接通过 CPU FP32 QR 正交化绑定 `char_subspace_proj.weight.T` 并置位 `subspace_locked = 1`；即使走未锁 PCA 回退路径，`calibrate_manifold` 也已修复为逐维均值中心化（消除旧版标量 `batch_mean` 造成的全局偏移轴泄露）。

4. **右脑 v5 双空间解耦规划 (`MultiStreamRightBrain`, `flow_version = 5`)**
   - **语义规划层 (`1024-D` 白化 `z_god`)**：Mamba 主干与辅助语篇流在去空腔、等距无偏的 `z_god` 空间递推，通过 `sem_prior_head` + `z_god` 空间 InfoNCE 预测下一句语义意图 $\hat{s}_{t+1}$。
   - **条件桥接层 (`Z_clause` $512$-D 晶体流形)**：`sem_bridge_proj` 将语义意图注入 `prior_head` 与 `ThoughtFlowMatcher`（$K=4$ OT-CFM），将 $(h_t, \hat{s}_{t+1})$ 实例化为左脑可直接解码的字句晶体 $z_{t+1} \in Z_{\text{clause}}$（训练开启 `sem_self_cond_prob = 0.35` 调度桥接自条件化，消除训推失配）。
   - **词槽借用层 (`CausalContextLookback`)**：保持在 `Z_clause` 空间执行 Straight-Through Top-1 槽位借用，坚守铁律 #040/#041。

---

## 2. 全链路重训启动顺序 (Full Pipeline Training Order)

1. **Step 1 — Phase 0 v3 去空腔 `GodEncoder` 蒸馏**:
   ```bash
   python3 -m training.train_phase0_v3_cuda \
     --shards_dir data/shards \
     --save_dir checkpoints/phase0_v3_god
   ```
2. **Step 2 — Phase 1 v2 双头掩码 `TinyCharEncoder` 蒸馏**:
   ```bash
   python3 -m training.train_phase1_charencoder_cuda \
     --phase0_ckpt checkpoints/phase0_v3_god/best \
     --shards_dir data/shards \
     --save_dir checkpoints/phase1_v2_charencoder
   ```
3. **Step 3 — 掩码感知 `ContinuousToTextTranslator` 重训**:
   ```bash
   python3 -m training.train_translator_cuda \
     --encoder_ckpt checkpoints/phase1_v2_charencoder/best/phase1_charencoder.safetensors
   ```
4. **Step 4 — Phase 4 左脑 `FlowMatching1DUnet` (自动绑定正交 32-D 字符锚点子空间)**:
   ```bash
   python3 -m training.train_phase4_hippo_flow_cuda \
     --encoder_ckpt checkpoints/phase1_v2_charencoder/best/phase1_charencoder.safetensors
   ```
5. **Step 5 — Phase 5 v5 右脑双空间 (`z_god` 规划 + `Z_clause` CFM 桥接) Stage 1 训练**:
   ```bash
   python3 -m training.train_phase5_right_brain_stage1 \
     --planning_space z_god \
     --sem_self_cond_prob 0.35
   ```
