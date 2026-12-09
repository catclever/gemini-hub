---
title: 全链路源头重塑蓝图：Phase 0 v3 实心球面 GodEncoder 与 Phase 1 v2 双头字编码器
description: 'Full-pipeline rebuild blueprint on main branch (with archive-bicameral-zclause-v1
  preserved at e24ac73): Phase 0 v3 trains SensoryFuser + GodEncoder without WeakDecoder
  char-CE using Dirichlet 5-teacher cloud fusion, 5-way reverse reconstruction heads,
  relational similarity matrix distillation, VICReg covariance whitening + hyperspherical
  uniformity, and contiguous-clause momentum continuity; Phase 1 v2 upgrades TinyCharEncoderCUDA
  with mandatory attention_mask, a clause semantic head (with word-order hard negative
  contrastive + asymmetric next-clause InfoNCE), and a native orthogonal 32-D char_subspace_proj
  head with masked token-level VICReg isotropic regularization to eradicate the 87.5%
  PC1 monopoly; Phase 4/5 restores Right-Brain planning in z_god and CFM bridging
  to Z_clause.'
date: '2026-11-10'
---

# 全链路源头重塑蓝图：Phase 0 v3 实心球面 GodEncoder 与 Phase 1 v2 双头字编码器

## 1. 背景与动机
基于 `#044`、`#046`、`#055`、`#056` 四项诊断：
1. 旧版 `train_phase0_v2.py` 拆除了早期设计的 Mamba 动量规训（`momentum_continuity_loss`）与五师动态权重轮换（`fusion_alpha`），仅用无掩码 `WeakDecoder` 字符交叉熵 + N-Gram 词袋奖励训练 `GodEncoder`，导致 $z_{\text{god}}$ 有效维度坍缩至 `46.7`（共线薄饼流形），白化后与 BGE 秩相关仅 `0.161`。
2. 旧版 `train_phase1_charencoder_cuda.py` 仅监督句级池化向量并在 10k 步后引入 `WeakDecoder` CE，未对逐字隐状态施加去均值正交约束；下游又漏传 `attention_mask` 并使用无中心化 PCA 硬切前 32 维，导致 `PC1`（EOS/BOS/标点/虚词轴）独占 87.5% 逐字方差（32-D 子空间内占 93.5%）。
3. Phase 4/5 将右脑规划空间从句级语义空间 $z_{\text{god}}$ 漂移至字符波形空间 $Z_{\text{clause}}$（下一句 64 选 1 检索仅 `20.7%`，远低于池化语义空间的 `65.9%`）。

本蓝图将早期设计的 5 套抗空腔机制与本次新增补齐的 4 块拼图合体，在 `main` 分支（旧版归档于 `archive-bicameral-zclause-v1` @ `e24ac73`）从 Phase 0 开始重塑全链路。

---

## 2. Phase 0 v3：无字符解码器的五师实心球面 `GodEncoder`
- **模型组件**：`SensoryFuserCUDA` + `GodEncoderCUDA` + 训练期专属 5 路逆向重构头 `MultiViewReconstructionHeads`（$D_m: \mathbb{R}^{1024} \to \mathbb{R}^{d_m}$）。
- **核心机制与损失函数**：
  1. **五师连续单纯形云团融合（Dirichlet Stochastic Cloud Fusion）**：
     `SensoryFuserCUDA` 训练时支持采样两组独立狄利克雷权重 $w^{(A)}, w^{(B)} \sim \text{Dir}(\alpha)$（含随机模态掩码 Modality Dropout），使同一句话张成具有体积的连续概率云而非孤点；输出经 $\sqrt{d}$ 超球面投影或可控球面流形约束。
  2. **五师逆向自编码重构损失（$\mathcal{L}_{\text{recon}}$）**：
     $$\mathcal{L}_{\text{recon}} = \sum_{m=1}^{5} \left(1 - \cos(D_m(z_{\text{god}}), e_m)\right)$$
     确保 $z_{\text{god}}$ 是全部 5 个 Teacher 的充分统计量，不丢失任何单路子空间。
  3. **Batch 内关系相似度矩阵蒸馏（$\mathcal{L}_{\text{rel}}$）**：
     对每个 Teacher 在 Batch 内去均值并计算余弦相似度矩阵 $S^{(m)}_{ij}$，合成加权共识矩阵 $\bar{S}_{ij}$，通过行向 KL 散度（Soft InfoNCE）+ Frobenius MSE 约束 $S^{\text{god}}_{ij}$ 拟合 $\bar{S}_{ij}$。
  4. **跨视图云团一致性损失（$\mathcal{L}_{\text{cloud}}$）**：
     拉近同一句子在不同五师权重视图下的 $z_{\text{god}}^{(A)}$ 与 $z_{\text{god}}^{(B)}$，并在高相似度近邻间施加流形插值一致性（Manifold Mixup），填平孤岛间空腔。
  5. **VICReg 协方差满秩白化 + 超球面均匀排斥势（$\mathcal{L}_{\text{iso}} + \mathcal{L}_{\text{unif}}$）**：
     约束每维标准差 $\ge 1$、非对角协方差 $\text{Cov}(z_{\text{god}}) \approx I_{1024}$，并施加径向均匀势 $\log \mathbb{E}_{i \neq j}[\exp(-2\|\hat{z}_i - \hat{z}_j\|_2^2)]$，将有效维度（Participation Ratio）从 `46.7` 撑满。
  6. **相邻子句时序动量平滑（$\mathcal{L}_{\text{momentum}}$）**：
     对同一文档内的连续子句序列施加轨迹余弦平滑与相邻吸引，消除“马赛克碎渣”跳变。

---

## 3. Phase 1 v2：全程强制掩码与双头分流的 `TinyCharEncoderCUDA`
- **全程强制 `attention_mask`**：
  在 `TinyCharEncoderCUDA`（及 MLX 镜像）的所有方法（`forward`, `encode_tokens`, `encode_clause`, `encode_dual`）中强制要求或自动由 `pad_token_id` 构造 `attention_mask`，严禁无掩码调用。
- **原生双头输出结构**：
  1. **句级语义规划头（`z_god` / `s_clause` $\in \mathbb{R}^{B \times 1024}$）**：
     带掩码均值池化 + `out_proj`，对齐冻结的 Phase 0 v3 `GodEncoder` 靶标与五师关系矩阵 $\mathcal{L}_{\text{rel}}$。
  2. **原生正交 32-D 字符锚点子空间头（`char_subspace_proj`: $\mathbb{R}^{1024} \to \mathbb{R}^{32}$）**：
     直接作用于 `final_ln(h)`，输出逐字 32-D 轨迹 $H_{32} \in \mathbb{R}^{B \times L \times 32}$，并可经 `HiPPOOracle` 积分得到 $Z_{\text{clause}} \in \mathbb{R}^{B \times 32 \times 32}$。
- **Phase 1 v2 训练目标（彻底移除 `WeakDecoder` 字符 CE）**：
  1. **句级靶标与关系蒸馏（$\mathcal{L}_{\text{distill}} + \mathcal{L}_{\text{rel}}$）**：MSE + Cosine + Batch 内关系相似度对齐。
  2. **破除词袋化：句内语序打乱硬负样本对比（$\mathcal{L}_{\text{order}}$）+ 非对称下一句预测头（$\mathcal{L}_{\text{next}}$）**：
     对输入子句构造词块互换/局部洗牌负样本 $\tilde{x}$，强迫原句与打乱句拉开余弦距离並由判别头区分；对相邻子句通过非对称线性头 $W_{\text{fwd}} z_t \cdot z_{t+1}$ 施加方向性对比学习。
  3. **根除 `PC1` 垄断：逐字有效位置去均值 VICReg 等方差正则 + Stiefel 正交约束 + 字符身份锚定（$\mathcal{L}_{\text{char\_iso}} + \mathcal{L}_{\text{char\_id}}$）**：
     仅在 `attention_mask == 1` 的有效字符位置上，对 $H_{32}$ 施加跨样本/跨位置去均值方差均衡与非对角协方差归零，配合 Stiefel 正交惩罚 $\|W_{\text{sub}} W_{\text{sub}}^\top - I_{32}\|_F^2$ 与轻量单字身份分类头，使 32 个字符子空间通道出厂即等方差、满秩且彻底脱离标点/EOS 单轴垄断。

---

## 4. Phase 4 / Phase 5 下游双脑衔接
- **Translator & 左脑（Phase 4）**：直接读取 `TinyCharEncoderCUDA.encode_dual()` 产出的带掩码正交 $H_{32}$ 与 $Z_{\text{clause}}$，无需事后无中心化 PCA 拟合 `subspace_proj`。
- **右脑（Phase 5）**：回归 `mindstorm.md` 三段式设计——Mamba 在 1024-D 实心球面 $z_{\text{god}}$ 上演进宏观轨迹并输出概率网 $(\mu_{\text{net}}, \sigma_{\text{net}})$，Flow Matching 以语义规划向量为条件吹向 $Z_{\text{clause}}$，交由左脑结晶成文。
