---
title: z 空间来源与语义流失审计 (#055)：编码器有语义，z 管线把它丢了
description: 'Audit #055: Phase-1 TinyCharEncoder student (distilled to pooled z_god
  = GodEncoder(SensoryFuser(5 teacher sentence embs))) does carry semantics in masked
  mean-pooled per-token features (zh paraphrase top1@40 0.925, adjacent AUC 0.848,
  ridge->bge retrieval 0.956), but the Phase-4 z pipeline discards it: (1) encode_tokens
  runs unmasked (PAD attended; per-token cos masked/unmasked 0.74, paraphrase 0.925->0.775),
  consistent across translator/left/right brain; (2) variance-based top-32 PCA subspace_proj
  is dominated by PC1 (87.5% token variance = special-token/punctuation/function-word
  identity axis: EOS/BOS/的/和/、/。), leaving 6.5% for all else, and loses clause/context
  info (ridge->bge 0.259; 992-D complement keeps 0.898); subspace_proj overlaps true
  top-32 only 0.6 (batch-dependent); (3) Legendre bands 1-31 (97% of z dims) carry
  no semantics (adjacent AUC 0.56) and drown band 0 after whitening -> z AUC 0.69,
  ridge->bge 0.229, worse than bag-of-chars. Upstream, Phase 0 trained fuser+god+WeakDecoder
  jointly with only char CE (mask=None) + n-gram BoW, so z_god is surface-heavy (whitened
  Spearman with bge 0.16 < bag-of-chars 0.32). Pooled space is monolingual and order-insensitive
  (contextual bag-of-words). Conclusion: z is correctly a character space for the
  left brain; the right brain should plan in the pooled semantic space s.'
date: '2026-11-09'
---

# z 空间来源与语义流失审计 (#055)

> 只做分析、未改代码。脚本与日志：`brain/699d9d28-.../scratch/`（主测量）、`brain/3e92884b-.../scratch/`（PC1 与静态核对）。数据：语料前数千行切出的 10~28 字标点子句；编码器 `basencoder_step_115000/student.pt`；左脑 `left_brain_s32_fullrank_step_7000` 的 `subspace_proj`。

## 1. 编码器是怎么训出来的（已逐条核对）
- **Phase 0**（`training/train_phase0_v2.py`）：SensoryFuser 融合 5 个 teacher 句向量 → GodEncoder 得到 `z_god`。唯一损失是 `ce_weight*CE - bow_reward`（L98-117，`training/losses/loss.py` L69-84），即字符重建 CE + soft n-gram 词袋奖励；**没有对比损失，也没有保持 teacher 几何的损失**。WeakDecoder 与 fuser/god **联合训练**（L85-88, L119, L147-157）。CE 调用时 `mask=None`（L110），PAD 也计入损失。
- **Phase 1**（`training/train_phase1_charencoder_cuda.py`）：学生模型的蒸馏目标是**句子级**的：逐字特征带掩码平均池化 → `out_proj`（`model/phase1_charencoder_cuda.py` L109-128，掩码 L68-73/L113）→ MSE 对齐 `z_god = god_encoder(fuser(teacher_embs))`（L966-977）。另有经冻结 WeakDecoder 的 CE 项，从第 10k 步开始线性升到第 20k 步满权重（L808-810, L879-887, L981-1002）。**没有逐字监督**。
- **下游全部不带掩码**：Phase 4 `encode_tokens`（`train_phase4_hippo_flow_cuda.py` L202-206）是 `layer(h, None)` → `final_ln`，丢掉了池化和 `out_proj`；右脑（经 `train_phase5_mamba_flow_cuda.py` L364-369 导入）和 translator（`train_translator_cuda.py` L148-151）用的是同样的代码。这三者彼此一致，但都和 Phase 1 带掩码的训练方式不一致。

## 2. 语义在管线上一步步流失
| 表示 | 语义相近/字面不重叠 AUC | 线性还原 bge 检索 top1 | 中文同义改写 top1@40 | 相邻句 AUC |
|---|---|---|---|---|
| teacher | 0.89~0.96 | 0.83~0.93 | — | 0.77~0.85 |
| 融合器输出 | 0.944 | 0.981 | — | 0.815 |
| z_god | 0.858 | 0.977 | — | 0.749 |
| 学生投影头（对齐 z_god，cos 0.949） | 0.840 | 0.956 | 0.825 | 0.808 |
| **逐字特征带掩码平均池化** | **0.898** | **0.956** | **0.925** | **0.848** |
| 逐字特征不带掩码平均池化 | 0.868 | 0.937 | 0.775 | 0.798 |
| top-32 PCA 方向池化（≈ z 第 0 频带） | 0.829 | 0.259 | 0.400 | 0.764 |
| 992 维补空间池化 | 0.898 | 0.898 | 0.900 | 0.826 |
| **z（全部）** | **0.691** | **0.229** | **0.125** | **0.591** |
| z 第 1~31 频带 | 0.669 | 0.230 | 0.125 | 0.559 |
| 纯字袋 | 0.832 | 0.609 | 0.475 | 0.769 |

- 中英互译检索：几乎所有表示都接近随机（随机水平 0.025），只有 992 维补空间达到 0.25。**这个语义空间基本是单语的。**
- 语序：带掩码池化下，同一句话打乱字序后与原句的余弦为 0.73，高于真实同义改写的 0.49。**对语序不敏感，相当于「带上下文的词袋」。**
- z_god 与 bge 的白化 Spearman 相关只有 0.16，低于纯字袋的 0.32。说明 Phase 0 只用重建损失，让 z_god 明显偏向字形。

## 3. z 管线在哪三步丢掉了语义
1. **不带掩码**：有/无掩码时逐字特征余弦均值 0.74，最低 -0.96；同义改写检索从 0.925 降到 0.775。
2. **按方差挑 top-32 PCA**：
   - 逐字特征里 **PC1 占 87.5% 方差**（PC2 1.7%），参与比 1.3。它集中在 962/724/975/429 等少数大激活维度上。
   - PC1 代表的是**特殊 token / 标点 / 虚词的身份轴**：仅 token 身份就能解释 R²=0.80；EOS -12.4、BOS -7.7、标点 +3.6，正端是「的、和、、、。、，、之」。98.6% 的方差出现在句内，不在句与句之间。去掉 BOS/EOS 后它仍占 73.5%。
   - `subspace_proj` 里有一列与 PC1 的 cos² ≈ 1。在这 32 维里，PC1 占 93.5% 的方差，**其余 31 列只分到 6.5%**。这就是右脑物理空间第 0 通道（「句长包络」，std 6.38 vs 其余约 0.10）60 倍各向异性的来源。
   - top-32 占 85% 方差，但「属于哪个子句」的 R² 只有 0.088；992 维补空间只占 15% 方差，这项 R² 却是 0.346，最近邻判断字身份的准确率也更高（0.80 vs 0.43）。
   - ckpt 里的 `subspace_proj` 与在 12 万 token 上重算的 top-32 重合度只有 0.6，取决于训练第 0 步的那一个 batch。
3. **勒让德位置波**：第 1~31 频带占 z 的 97% 维度，基本不含语义（相邻句 AUC 0.56）。白化后它们淹没了第 0 频带。

## 4. 结论与架构含义
- z 是字空间，**对左脑来说这是对的**：书写器的输入本来就应该精确到字和位置。
- 右脑不应该在 z 空间里做规划。**编码器里已经有现成的语义空间 s**：逐字特征带掩码平均池化，或 992 维补空间池化。可以按 DiffAE 的分工：Mamba 在 s 空间里规划「说什么」，FM 把 s 吹回 z、决定「怎么排列和措辞」，左脑把 z 写成字。s 不含语序，正好把排列交给 FM。
- 暂时不要改左脑的 z 管线（不带掩码、batch 依赖的 PCA）：translator 和左脑都是按现管线训练的，改动意味着全部重训。等语义方案定下来再统一处理。
- 局限：样本量小（数千子句，40 对同义改写和 40 对互译由 agent 手写）；同义改写和语序测试只覆盖中文；测量基于 step 7000 左脑的 P。
