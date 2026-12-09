---
title: Phase 4 v4.1 50k Cavity 复验、3000步断点实测与真因定位 (#095)
description: 'Phase 4 v4.1 (#095) 50k cavity verification on L4 (2.96 CU): EntityRecall
  improved 45.1%->48.8% (+3.7 pp), Cavity85 Sem R@1 jumped 92.5%->96.5% (+4.0 pp),
  3000-step resume validated (516.9 MB). Pinpointed why LenMAE stayed 1.00 (length
  head trained on 30% directionally-noised cavity vectors instead of clean vectors)
  and why NonStut stayed 97.6% (adj_coll ~0.002 * 0.50 = 0.001 too weak vs ce=0.25).'
date: '2026-12-08'
---

# Phase 4 v4.1 (#095) 50k Cavity 复验与 3,000 步滚动断点验证结论

## 1. 运行与资源核验
- **Git Commit**: `a5ae501`
- **硬件与耗时**: Colab L4 (`gpu-l4-s-asso1c0-cs5apms6889a`)，Round 1 一次跑通无断连，`train_seconds = 3502.5s` (58.4m)，总停机时间 `2026-12-08T15:23:01Z` (`23:23:01` +08:00)，`Active assignments: 0`, `Usage rate: 0.00/hr`。
- **CU 消耗**: `1226.52 -> 1223.56` = **`2.96 CU`**。
- **工程防丢验证**: `resume_v4_k4_anchor_cavity.pt` (`516.9 MB`) 于第 3k/6k/9k 步自动生成并实时同步至 Drive (`hollyshit/evals/p4_v41_anchor_50k/`)，PVE 5 分钟轻量保活就位。

## 2. v4.1 (`v4_k4_anchor_cavity`) 实测对比 (`#094 cavity` -> `#095 cavity`)
- `CharAcc (Pred / Ora)`: `48.9% / 66.4%` -> **`49.7% / 66.2%`** (`Long`: `31.6% -> 32.4%`, `Short`: `56.3% -> 57.2%`)
- `EntityRecall (micro / macro)`: `45.1% / 46.7%` -> **`48.8% / 51.5%`** (`+3.7 pp`, `mean p_copy: 0.119 -> 0.146`)
- `RT z_god (raw/wht)`: `0.865 / 0.802` (PASS `>= 0.85`)
- `Val-1000 Sem R@1`: `94.7%` -> **`94.9%`** (`R@5=98.2%`, `MRR=0.964`)
- `Cavity85` (`alpha=0.85`): `BigramF1 = 0.498 -> 0.502`, `CharAcc = 32.3% -> 32.8%`, `RT = 0.809 -> 0.821`, **`Sem R@1 @ alpha=0.85 = 92.5% -> 96.5%`** (`+4.0 pp`)
- `NonStut`: `97.6%` (`loss_stutter` 数值均值仅 `0.0020`, `0.50 * 0.0020 = 0.0010` 量级过弱)
- `LenMAE`: `1.053 -> 1.002` (`loss_len = 0.1653`, 仍远高于 `#094 clean` 的 `0.0093` / `LenMAE=0.636`)

## 3. 两条决定性新洞察（解释为什么两项指标改善幅度有限）
1. **为什么 `AnchorV4ChunkLengthPredictor` 加了 `F.normalize` 后 `LenMAE` 仍在 `1.00`、`loss_len=0.165`？**
   - `apply_v4_cavity_augmentation` 本身已经严格保模长（球面正交混合 `alpha * z + sqrt(1 - alpha^2) * z_ortho`，`alpha=0.85` 时注入高达 `0.527` 的正交方向噪声）。
   - 因此 `cavity` 臂下长度损失居高不下的根因不是向量模长变化，而是 **30% 样本带正交噪声喂给了长度预测头**，迫使长度头向数据集均值折中（把 12–24 字压模糊，错 1 字即导致 Pred `49.7%` vs Ora `66.2%` 达 `-16.5 pp` 差距！）。
   - **彻底解法**：在计算 `loss_len` 时，将**未加噪声的原始干净向量 (`z_chunk_clean`, `sem_slots_clean`)** 传给 `AnchorV4ChunkLengthPredictor`（或在 1.6M 训练中保持 `cavity_aug_prob=0.15` 仅作用在 Flow 条件侧、长度头始终看 clean 向量）。
2. **为什么 `NonStut` 仍停留在 `97.6%`？**
   - 8,000+ 词表的 `sum(p_i * p_{i+1})` 内积均值为 `~0.0020`，乘以 `weight=0.50` 只有 `0.0010`，比 `loss_trans_ce=0.25` 弱 **250 倍**，几乎无法驱动梯度消除重字。需将权重放大到 `15.0~20.0`（贡献 `0.03~0.04`）或用 `-log(1 - adj_coll)`。
3. **50k 数据的物理天花板**：`Val Sem R@1` 已达 `95%`、`Oracle CharAcc` 已达 `66.2%`，长难未见中文句（33–48字）及 Role-Swap 错字已确定主因是 5 万条语料对 3,500+ 汉字搭配的统计稀疏性，应直接转向 1.6M Omni 正式训练解决词汇与句法泛化。
