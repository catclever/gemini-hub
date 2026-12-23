---
title: '反模式：100% 硬 GS 消去 u_macro 与冻结 #098 下的右脑侧 64 码 RVQ 坍缩 (#114)'
description: 'Graveyard #114 (corrected 2026-12-23): (a) hard 100% Gram-Schmidt deflation
  of next-sentence u_macro kills repetition (traps -> 0%) but degrades fidelity (micro_wht_cos
  0.234->0.094, ManifoldNN 0.551->0.390, 2nd sentence decodes to ''e''; native Val
  adjacent-sentence cosine is raw=0.501 / wht=0.322, vs chained 2-doc wht=0.048);
  use soft deflation calibrated to native wht_cos ~0.32 (verified in #115). (b) right-brain-side
  32x2 subspace-RVQ AR collapse head before frozen literal-decompressor #098 is worse
  than continuous flow (ManifoldNN 0.36/0.34, CL_SemR1 0.125 vs 0.333), because it
  forces a 64-step joint code LM; Wiring A also had GT-train vs predicted-infer mismatch.'
date: '2026-12-23'
---

# 反模式：100% 硬 GS 消去 u_macro 与冻结 #098 下的右脑侧 64 码 RVQ 坍缩 (#114)

- **来源**: `#114` 本地 MPS 三实验（详见 active `phase5_v62_progression_collapse_114.md`，2026-12-23 按 `#115` 实测更正跨句余弦口径）。

## 反模式 A：对下一句宏观向量做 100% 硬正交消去
- 现象：`CopyPrev/Period2/CrossSentRepeat` 51.9/29.6/48.4% -> 0/0/0%，但 `micro_wht_cos` 0.234 -> 0.094，闭环 `ManifoldNN` 0.551 -> 0.390，第二句常解码成 `e`、`我，e`。
- 根因与口径更正：实测 `corpus_planb_50k.jsonl` 验证集显示，**原生多句相邻句（`n=101`）的 `raw_cos = 0.5010`、`wht_cos = 0.3223`**（此前误估白化空间为 0.5–0.7；而拼接两篇文档的伪多句 `n=143` 的 `wht_cos = 0.0483`，混合均值 0.1617）。`u_macro <- deflate(u_macro)` 强制 100% 扣至正交（叠加强 NCE 与头结构差异）导致预测偏离流形；而 `#115` 证明将硬消去改为软消去 `u - alpha*Proj_Q(u)` 可完全保住 `Lifted_Full_WhtCos = 0.238–0.243` 且消除 `e | e` 崩溃。
- **禁止**：对 `u_macro`/输出目标做 100% 硬投影扣除。**改为**软消去 `u - alpha*Proj_Q(u)`（alpha 可学习，以原生多句 `wht_cos ≈ 0.32` 为校准参考），同时保留正交残差 `u_rem, rho` 作为微流输入特征。

## 反模式 B：冻结 #098 + 右脑侧离散 RVQ 坍缩头
- 现象：Exp1 证明 `subspace_p256_rvq32x2` 码本本身可被 #098 解码（BigramF1 保留 80.5%），但闭环 Wiring A/B 的 `ManifoldNN` 0.361/0.344、`CL_SemR@1` 0.125，均差于连续流（0.551/0.333）；Wiring B 退化为 `是，学，语，` 高频码。
- 根因：#098 是精确字面指纹解压器（cavity alpha=0.85 时 BigramF1 即降至 0.524），喂它的模块必须联合预测 64 个 1024 选 1 码 ≈ 再造一个 64 步自回归语言模型；小数据下组合码离开句子流形。另：Wiring A 训练输入（GT Principal-64 + 未消去 sent_macro）与推理输入（预测粗意图 + 消去后 u_rem）分布错位。
- **禁止**：在冻结字面解压左脑前加右脑侧离散多码坍缩层作为主路线；若必须验证离散接口，坍缩头训练输入必须与右脑推理输出同分布（GTA / on-policy）。
- **方向**：把“粗意图 -> 通顺句子”的坍缩交给左脑（Route A：粗意图条件左脑）。
