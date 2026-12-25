---
title: 反模式：无条件单权重精/粗混合与单 z_god 下 36 槽纯字母并行 NAT 相位撞车 (#120)
description: 'Graveyard #120: (a) Mixing exact k=1024 and coarse k=64/128/GTA vectors
  in one unconditioned SimplexFlowBroca + LengthPredictor (without fidelity scalar
  rho_cond, warm-started from blurred v4.4) locks LenMAE at ~1.24-1.44 and k1024_zh
  CharAcc at 46.6% because both regimes share unit whitened RMS on the sphere; warm-start
  from #098 with explicit zero-init rho_cond instead. (b) Stretching pure ASCII letter-level
  parallel Simplex Flow to 28-36 slots under single z_god suffers severe NAT letter-slot
  phase collision (''apple banana orange.''->''appane ban tenaorange.'', EnValid%
  stuck at 61.6% despite RT_cos=0.9604 and LenMAE=1.01); use P1.5 P1-derived mountable
  word/morpheme simplex vertices (<=16 slots) instead.'
date: '2026-12-25'
---

# 反模式：无条件单权重精/粗混合与 36 槽纯字母并行 NAT 相位撞车 (`#120`)

1. **无条件单权重精/粗混合 (`z_chunk_wht` 不带保真度条件 $\rho_{\text{cond}}$)**：
   - 在白化球面（`RMS ≈ 1.0`, `#116`）上，精确 `k=1024` 向量（`cos=1.0`）与粗秩/GTA 向量（`cos≈0.63`）在输入几何上不可分辨。若不向流网络和长度头显式传入保真度标量条件 $\rho_{\text{cond}} \in [0, 1]$（且从已模糊的 `v4.4` 起步），即使将 `clean k=1024` 提至 `35%` 并加 `2.5x` 长度权重，`LenMAE` 仍会在 `k=1024/128/64` 三档粘死在贝叶斯折中均值 `~1.24–1.44`，`CharAcc` 卡在 `46.6%`（无法恢复 `#098` 的 `73.2% / 0.49`）。
   - **正确做法**：直接从锐利的 `#098` 热启动，并注入零初始化保真度微条件 $\rho_{\text{cond}}$ 将精确档（`1.0`）与粗改写档（`~0.65`）在单权重内解耦。
2. **单 `z_god` 驱动 28–36 槽纯 ASCII 字母并行单纯形流**：
   - 中文 1 槽 = 1 汉字词素（`<=12` 槽 = 1 分句，无槽内拼写问题）；而英文在纯 `8,000` 字符词表下拉长到 `28–36` 个并行字母槽时，即使长度（`LenMAE=1.01`）和 `P1` 往返余弦（`RT_cos=0.9604, SemR@1=100%`）学满，相邻单词的字母仍会发生严重 NAT 相位混血（`apple banana orange.` -> `appane ban tenaorange.`），`EnValid%` 横盘在 `61.6%`（`JabBeats% > 71%`），且因 4 条 `K=4` 轨迹均含撞车词 + `P1` 字符 n-gram 字袋盲区（`#077`）使后验词典重排失效。
   - **正确做法**：不要在单 `z_god` 下把纯字母并行槽扩到 `36`；应通过 `P1.5` 派生按需挂载整词/词素卡带（将英文槽位还原为 `<=12–16` 个并行整词/词素顶点）。
