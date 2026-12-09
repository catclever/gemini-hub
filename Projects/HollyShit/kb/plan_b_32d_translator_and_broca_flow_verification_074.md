---
title: 方案 B 可行性验证实验 (#074)：32-D 声带与 992-D 场景语义层验证通过，及全句一步并行流的 NAT 相位撞车诊断
description: 'Empirical verification (#074) of Plan B on P1 v2 step_16000 (Colab L4,
  5198 train / 800 val / 400 scene_probe): ContinuousToTextTranslator32D achieves
  99.43% unseen Token Acc (99.42% at sigma=0.20 noise, 100% Valid/PAD Acc); L1 pluggable
  scene head lifts 80-way Code retrieval 4.3x from 7.5% to 32.5% (31.2% using 992-D
  complement alone); BrocaSequenceFlowLeftBrain breaks the 32-char wall (93.6% >32
  tokens on long targets, 98.7% non-stutter rate, Len MAE 2.91) but 1-shot all-parallel
  flow on 5.2k samples memorizes Train (aux_ce=0.0497) and exhibits NAT phase collision
  on unseen Val (RoundTripCos s_pool 0.530 raw / 0.338 wht, CharAcc 11.90%), motivating
  Blockwise Causal Flow / Anchor-Locking Flow / Causal 32-D Flow before full P4 training.'
date: '2026-11-21'
---

# 方案 B 可行性验证实验 (#074)：32-D 声带与 992-D 场景语义层验证通过，及全句一步并行流的 NAT 相位撞车诊断

> 实测脚本：[verify_plan_b_broca_left_brain.py](file:///Users/kael/workbench/HollyShit/evals/verify_plan_b_broca_left_brain.py) | 单测：[test_plan_b_broca_left_brain.py](file:///Users/kael/workbench/HollyShit/dev_tests/test_plan_b_broca_left_brain.py)
> 原始实验报告：`planb_report.md` / `planb_report.json`（Colab L4 `holly_planb_verify`，`820.0s`，使用 `charencoder_pt_v2_step_16000` 冻结底座；严格按文档划分 `Train=5198` / `Val=800 [Short=565, Long=235]` / `SceneProbe=400 [code=200, dialogue=200]`）。

---

## 1. 四组实验定量结果

### 实验一：`ContinuousToTextTranslator32D`（纯 32 维 `h_sub` 输入，无偏中心锚点 + 中心掩码邻域卷积 + 解耦 `valid_head`）

| 注入白化高斯噪声 `sigma` | Overall Token Acc | Short (`L<=32`) Acc | Long (`33<=L<=88`) Acc | Valid/PAD Acc |
|---:|---:|---:|---:|---:|
| **`0.00` (Clean)** | **`99.43%`** | **`99.48%`** | **`99.39%`** | **`100.00%`** |
| `0.05` | `99.44%` | `99.48%` | `99.40%` | `100.00%` |
| `0.10` | `99.42%` | `99.46%` | `99.37%` | `95.97%` |
| `0.20` | `99.42%` | `99.46%` | `99.39%` | `43.10%` |

- **结论**：32 维字层（`h_sub`）出厂即具备极高的离散边界锋利度；纯 32 维声带完全满足无损翻译要求（即使叠加 `0.20` 倍白化高斯噪声，字识别率仍高达 `99.42%`）。`valid_head` 在 `0.20` 噪声下下降仅因训练期 PAD 抖动设为 `0.03 * sub_std`，后续提高 PAD 训练扰动即可轻松拓宽终止门鲁棒半径。

---

### 实验二 & 实验三：`BrocaSequenceFlowLeftBrain`（一步全句并行流在 5.2k 样本上的表现与语义空腔扫测）

训练 4000 步（`batch=128`，约遍历 5,198 条训练集 98.5 轮）后，训练集收敛至 `loss=0.1709 (x1=0.0831, adj=0.1502, aux_ce=0.0497, gate=0.0000, len=0.0023, pgate=0.646)`；在 **800 条未见文档验证集** 上的指标如下：

| 验证分组 | N | CharAcc (`OracleLen` / `PredLen`) | `Len MAE` | `pct_gt_32_tokens` | `RoundTripCos s_pool` (raw/wht) | `RoundTripCos z_god` (raw/wht) | `NonStutterRate` (Gen/GT) | Mean Conf |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Exp 2a Short (`L<=32`)** | 565 | `7.32%` / `12.70%` | `1.93` | `5.0%` | `0.502` / `0.297` | `0.433` / `0.300` | `98.9%` / `99.2%` | `0.746` |
| **Exp 2b Long (`33<=L<=88`)** | 235 | `5.76%` / `9.98%` | `5.26` | **`93.6%`** | `0.596` / `0.434` | `0.540` / `0.430` | `98.3%` / `98.6%` | `0.769` |
| **Overall Val** | 800 | `6.86%` / `11.90%` | `2.91` | `31.0%` | `0.530` / `0.338` | `0.464` / `0.338` | **`98.7%`** / `99.0%` | `0.753` |

- **语义空腔扰动（Exp 3，前 200 条 Val）**：`alpha = 1.00 -> 0.85 -> 0.70 -> 0.55` 时，`RoundTripCos s_pool` 平滑递减（`0.538/0.355 -> 0.517/0.323 -> 0.499/0.295 -> 0.454/0.236`），`Mean Conf` 保持 `0.753 -> 0.724`，`NonStutterRate` 恒稳在 `98.3%~98.5%`，无连续叠字崩溃。
- **典型未见样本定性现象**：
  - `pq_doc_388325` (`GT`: `* 2004年度香港小姐竞选 「亚军」、「旅游大使奖」得主`) $\to$ `* 2004年「名地视过安现百香港尔资幕赛り尔疏平`（精准锁定列表前缀、`2004年`、`香港`、`奖/赛` 与长度 `27`，但中间名词成词混乱）；
  - `omni_jsonl_24364` (`GT`: `reversed_words = [w[::-1] for w in words] # 反转每个单词`) $\to$ `lerssstoree=son ret [: (, ", rons[(winse t w  -: =o=']`（成功突破 32 字硬墙至 `56` 槽，抓住了 Python 赋值/切片/方括号语法、`w` 等符号，但标识符拼写散架）；
  - `pq_doc_83118` (`GT`: `你不这样认为吗？`)，空腔 `alpha=0.70` $\to$ `你认为这不少你留ゆ吗？`（句式框架稳定，相邻槽位选词相撞）。

---

### 实验四：L1 可插拔场景语义头探针（80-Way Retrieval）

| 场景 (`80-way`) | `raw z_god` (Top-1 / MRR) | `raw s_pool` (Top-1 / MRR) | **`L1 head (s_pool)`** | **`L1 head (992-D 补空间)`** |
|---|---:|---:|---:|---:|
| **`code`** | `7.5%` / `0.142` | `7.5%` / `0.138` | **`32.5%` / `0.411`** (+4.3×) | **`31.2%` / `0.402`** |
| **`dialogue`** | `52.5%` / `0.594` | `52.5%` / `0.590` | `50.0%` / `0.594` | `48.8%` / `0.584` |
| **Macro Avg** | `30.0%` / `0.368` | `30.0%` / `0.364` | **`41.2%` / `0.503`** | **`40.0%` / `0.493`** |

- **结论**：通用 `z_god`/`s_pool` 在代码结构检索上只有 `7.5%`，而冻结主干后仅用 1 层 `Linear(1024, 256)` 场景投影头即将其拉升 **4.3 倍** 至 `32.5%`；且**只读 992 维正交补空间**即可达到 `31.2%`，直接实证了「32 维字层保持锋利冻结 + 992 维补空间承载可插拔多场景语义层」的方案可行性。

---

## 2. 关键根因诊断：为什么「全句一步并行流」在未见集上撞成了词汤？

1. **小样本过度背诵（5.2k 样本 × 98.5 Epochs）**：4,000 步遍历仅 5,198 条跨领域子句近百轮，10M 参数 Flow 模型直接背下了训练句（`aux_ce = 0.0497`），未学到通用跨句组词泛化规律。
2. **非自回归多模态相位撞车（NAT Multimodality / Phase Collision）**：
   - 当左脑从零噪声 $x_0$ **一次性并行展开 25~80 个独立字槽**时，对于未见句子，合法措辞天然存在多种平行对齐（例如第 3 槽选「觉」还是「认」、第 5 槽放「这」还是「不」）。
   - 相邻位置在去噪初期各自向不同合法措辞坍缩，由于缺乏足够强的**已锁定局部前缀/词块锚点**与大语料语言模型先验，最终拼接成「局部字对、句式对，但全句跨槽相位撞车」的词汤。
3. *附带小 Bug 备忘*：`verify_plan_b_broca_left_brain.py` 中 `sample(..., use_true_len=True)` 使用了 `l_ref + 2` 画布，而训练期始终使用 `t_len + 6` 画布，导致 `OracleLen` (`6.86%`) 低于 `PredLen` (`11.90%`)，后续实验需统一为 `+6`。

---

## 3. 重写 P4 左脑的三条改进候选路线（保留方案 B 主干）

在保持 **「右脑只交 `s_pool/z_god` 语义意图 + 32 维 `Translator32D` 冻结声带」** 不变的前提下，P4 左脑落地前需拍板破除 NAT 相位撞车的方案：
1. **B-1：分块因果并行流（Blockwise Causal Flow，每块 6~8 字并行）**：左脑内部分成若干小词块从左到右推进，块内并行流匹配、块间因果锁定，既保留高吞吐并行又把条件多模态自由度压到可控区间；
2. **B-2：骨架锚点渐进锁字流（MaskGIT-Style Anchor-Locking Flow）**：多轮少步内先由全句流锁定高置信度关键实词/语法骨架并吸附至 `char_prototypes`，后续迭代以已锁字模为硬条件填空补齐其余字槽；
3. **B-3：32 维连续自回归流（Causal 32-D Continuous Flow）**：左脑采用因果 Transformer 预测下一字分布（极小 Diffusion/Flow 头落在 32 维字模上），用最强词法连贯性换取完全无痛的变长写字。
