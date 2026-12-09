---
title: Phase 4 v2 左脑抗空腔重训与 Phase 5 v4 右脑 K=4 显式多候选双脑联调架构 (#050–#051)
description: 'Phase 4 v2 (#050) and Phase 5 v4 (#051) Bicameral Architecture Refactor:
  (1) Left Brain removes the x_1_hat = h_wave + ... skip cheat, adds CavitySpectralSlotRefiner
  and orthogonally-isolated SubspaceSlotGeneratorHead (zero 992-D leakage), and trains
  with a 3-mode cavity curriculum + frozen Translator token CE loss; (2) Right Brain
  liberates PriorHead mu, sets prior_noise_scale=1.0, upgrades to K=4 Mode Queries
  + OT-Coupled CFM + In-Flow 32-Slot Codebook/Conv1d Phase-Locking + Mamba InfoNCE
  + 1-Step Left-Brain Joint Bridge, and adds sample_candidates() with same-position
  bimodal peak forking and Round-Trip ranking.'
date: '2026-11-09'
---

# Phase 4 v2 左脑抗空腔重训与 Phase 5 v4 右脑 K=4 显式多候选双脑联调架构 (#050–#051)

## 一、 核心架构演进背景
基于 `#047`、`#048`、`#049` 三轮受控验证实验的实证发现：
1. **左脑病灶（Phase 4 v1 的 `h_wave` 硬跳连偷懒直通）**：
   旧版 `FlowMatching1DUnet` (`model/flow_unet_cuda.py`) 因 `x = h_wave + 0.2 * x_t` 与 `x_1_hat = h_wave + self.final_proj(x_normed)` 在 100% 精确 $K=32$ `z_sent` 上训练，导致 `final_proj` 94.80% 的权重能量偏科在 992 维正交补空间，在决定字形的 32 维 `subspace_proj` 主子空间仅有 `0.0032%` 的垂直修正能量，且第 1..5 层 `attractor_gate` 与 `struct_gate` 长期休眠，遇到空腔输入即原样吐出字汤。
2. **右脑病灶（Phase 5 v3 的盲走均值坍缩与单向量同位置叠影）**：
   旧版 `ThoughtFlowMatcher` (`model/bicameral_right_brain.py`) 因 3 步盲走回归、`prior_noise_scale = 0.2`、`other_loss` 的 `pull_to_mu` 惩罚以及对先验均值 $\mu$ 强加满模长/跳变约束（`mu_polar_loss` / `mu_slot_loss`），导致多峰续写坍缩为模糊均值或同位置不同表述（如 `可以帮助` vs `有助于`）叠影撞车。

---

## 二、 Phase 4 v2 左脑重构细节 (#050)

### 1. [`model/flow_unet_cuda.py`](file:///Users/kael/workbench/HollyShit/model/flow_unet_cuda.py)
- **`CavitySpectralSlotRefiner`（内置空腔去偏与频带/槽位精炼器）**：
  - **均值场空腔去偏（Mean-Field Cavity Debiasing）**：当多句混合空腔导致中心化波动标准差萎缩（`fluct_std < 0.96 * target_fluct_std`）或均值投影偏高时，自动剥离过剩公共均值并恢复标准波动幅度，同时对已在单位球壳上的精确子句保持恒等不变。
  - **高频频带补全与 32-D 槽位去模糊**：通过 `spectral_mode_mlp` 从低频 $k=0\dots 5$ 预测缺失的高频频带 $k=6\dots 31$，并在 32 维 `subspace_proj` 子空间内执行 `slot_deblur_conv`。
- **移除 `x_1_hat = h_wave + ...` 硬跳连 & 992 维零空间正交隔离（`SubspaceSlotGeneratorHead`）**：
  - 将内部轨迹恢复为 `x = x_t + torch.sigmoid(self.wave_in_gate) * h_wave_ref + 0.1 * pos_x`（`x_t` 权重恢复为 `1.0`）；
  - 唤醒全部 6 层 `Gated1DResBlock` 的 `struct_gate`（`0.15`）与 `attractor_gate`（`0.25`）；
  - **992-D Nullspace Isolation Rule**：32 维字形子空间终点 `x_1_hat_32` 严格仅从 32 维特征 `[h_wave_32, x_normed @ P, x_t @ P]` 与时间嵌入 `t_emb` 生成（配合门控跳连 `sigmoid(alpha_skip_32) * h_wave_32 + delta_32`），而 `self.final_proj(x_normed)` 严格投影至 992 维正交补空间 `raw_full - (raw_full @ P) @ P.T`，彻底杜绝 992 维噪声记忆过拟合。
- **流内字典流形吸引与旧版权重无缝升级**：
  - 提供 `bind_translator_codebook(translator)` 与 `apply_char_manifold_snap`；
  - 重写 `_load_from_state_dict` 与 `upgrade_legacy_state_dict`，支持 `strict=True` 无缝加载旧版 Phase-4 `unet.pt` 并自动唤醒休眠门控。

### 2. [`model/loss_hippo_cfm.py`](file:///Users/kael/workbench/HollyShit/model/loss_hippo_cfm.py) & [`training/train_phase4_hippo_flow_cuda.py`](file:///Users/kael/workbench/HollyShit/training/train_phase4_hippo_flow_cuda.py)
- **三模态抗空腔训练课程（`cavity_prob = 0.70`）**：
  - `30%` 精确模式（$K=32$ 满秩无损）；
  - `35%` 高频衰减粗化模式（保留 $k=0\dots 5$，随机衰减并加噪 $k=6\dots 31$）；
  - `35%` 多句空腔插值模式（$\alpha z_{\text{sent}} + (1-\alpha)\bar{z}_{\text{distractor}}$, $\alpha \in [0.25, 0.70]$）。
- **联合监督损失**：在 `loss_vel + loss_cos` 基础上加入按维度缩放的 32-D 子空间损失 `loss_slot32`（含相邻槽位跳变差分）与冻结 `Translator` 字符级交叉熵 `loss_ce`。

---

## 三、 Phase 5 v4 右脑与双脑联调桥重构细节 (#051)

### 1. [`model/bicameral_right_brain.py`](file:///Users/kael/workbench/HollyShit/model/bicameral_right_brain.py) (`flow_version = 4`)
- **解放先验中心 $\mu$ 与探索锥**：
  - `self.prior_noise_scale = 1.0`；
  - 从 `MultiStreamRightBrain.compute_loss` 中移除对 $\mu$ 强加的 `mu_polar_loss` 与 `mu_slot_loss`，仅保留异方差高斯 NLL 与方向余弦对齐。
- **$K=4$ 正交模态查询 + OT-Coupled CFM + 流内 32 槽位晶格锁相**：
  - 新增正交初始化的 `self.mode_queries` (`(K, D)`)、`self.mode_cond_proj`、`self.branch_conf_head`；
  - 新增 `bind_left_brain_manifold(encoder, unet, translator)`，提取冻结的 32-D 字符原型至非持久化缓冲区 `_char_slot_codebook`，并在 `predict_x1`（`_refine_endpoint_slots`）中执行 32 槽位 `slot_phase_conv` 局部卷积锁相与码本软注意力投影；
  - `compute_branch_loss` 改为在真值条件流桥 $z_\tau^{(k)} = (1-\tau)z_0^{(k)} + \tau z_1$ 与 $\tau=0$ 先验起点上联合训练；彻底废除 `pull_to_mu`，对非胜出分支施加**跨分支排斥力（`repel_loss`）+ 球壳与槽位合法性约束 + 批内 Top-$K$ 语义近邻吸引**。
- **显式多候选生成（`sample_candidates`）与同位置双峰分流**：
  - 实现 `ThoughtFlowMatcher.sample_candidates` 与 `MultiStreamRightBrain.sample_candidate_clauses`（返回 `(z_cands: (B, K, D), cand_scores: (B, K))`）；
  - 当检测到槽位存在双峰竞争表述（`top2 / top1 > 0.72`）时，自动将竞争峰值分流至不同候选分支并通过 `slot_phase_conv` 锁相；
  - 保留 `sample()` 返回 Top-1 `(B, D)` 以完全向下兼容。
- **Mamba 下一句 `InfoNCE` 对比损失 + 1 步左脑终点双脑联调桥**：
  - 新增 `infonce_proj` 与 `infonce_logit_scale` 计算 `infonce_loss`（权重 `0.15`）；
  - 新增 `bridge_loss`（权重 `0.20`）：将右脑胜出终点 `z_win_phys` 送入左脑执行 1 步 `unet.predict_x1` + 冻结 `translator` 字符交叉熵与 32-D 子空间对齐，梯度直通右脑。

### 2. [`training/train_phase5_right_brain_stage1.py`](file:///Users/kael/workbench/HollyShit/training/train_phase5_right_brain_stage1.py)
- 启动时调用 `right_brain.bind_left_brain_manifold(encoder, unet, translator)` 并向 `compute_loss` 传入 `w_target`、`left_brain_unet`、`translator`；
- 在 `evaluate_stage1` 的 Diversity / Multi-Candidate 评估中调用 `sample_candidates`，对 $K=4$ 条候选子句计算 `CharConf` 与左脑往返自洽度 `RoundTripCos`，按综合流畅度排序后显式打印全部 4 条候选结果。
