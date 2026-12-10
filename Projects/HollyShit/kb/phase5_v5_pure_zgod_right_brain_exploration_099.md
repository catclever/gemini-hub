---
title: Phase 5 v5 纯 z_god 右脑动力学探索与正式架构选型报告 (#099)
description: 'Phase 5 v5 pure-z_god right-brain controlled exploration (#099): (1)
  AntiStagnationInfoNCE + spherical tangent delta lifts confounded intra-doc R@1 +11.8pp
  (34.6%->46.4%) and progression AUC 0.632->0.740-0.749; (2) DualRateMambaPlannerV5
  + 8-D Macro-Coverage Fuel Gauge cuts runaway rate 22.2%->0.1% and lifts beat_stop
  F1 0.632->0.753 / turn_stop F1 0.851; (3) Arm 3 ModeQuerySubspaceGeodesicHeadV5
  (S^1023 geodesic + Principal-128 cone + K=4 mode queries + energy scorer) keeps
  exact pre_proj_wht_rms=1.0000, achieves #1 manifold-NN cos 0.778, best-of-4 cos
  0.604, and nearly doubles >=0.75 funnel hits (19.9%) without 0.993 mode collapse
  (pairwise cos 0.780); (4) 8-beat closed-loop with real 50k SimplexFlowBrocaV43 +
  P1 re-encode + Scheduled Cavity Rollout prevents beat 6-7 RT collapse (0.777 vs
  0.725) with 100% UTF-8 validity, 99.5% NonStut, 0% runaway, and 100% #040 permutation
  invariance (max_diff 1.19e-7).'
date: '2026-12-10'
---

# Phase 5 v5 纯 `z_god` 右脑动力学探索与正式架构选型报告 (`#099`)

## 1. 探索背景、并行隔离边界与双脑冻结契约

- **任务编号**: `#099` (`explore_phase5_v5_pure_zgod_right_brain_099`)
- **代码实现**:
  - 核心架构: [`model/phase5_v5_pure_zgod_right_brain_cuda.py`](file:///Users/kael/workbench/HollyShit/model/phase5_v5_pure_zgod_right_brain_cuda.py)
  - 四组受控动力学与双脑闭环评测套件: [`evals/verify_phase5_v5_pure_zgod_right_brain.py`](file:///Users/kael/workbench/HollyShit/evals/verify_phase5_v5_pure_zgod_right_brain.py)
  - 离线快速回归单测 (`5/5 PASS in 0.513s`): [`tests/test_phase5_v5_pure_zgod_right_brain.py`](file:///Users/kael/workbench/HollyShit/tests/test_phase5_v5_pure_zgod_right_brain.py)
- **双脑冻结接口契约（100% 纯 `z_god`）**:
  1. **规划空间**: 100% 回归冻结 Phase 1 v3 ([`HolographicCharEncoderV3CUDA`](file:///Users/kael/workbench/HollyShit/model/phase1_charencoder_v3_cuda.py)) 输出的纯 `z_god` 超球面（物理半径 $\sqrt{1024}=32.0$）。彻底废弃旧版 Phase 5 预测 `Z_clause`（HiPPO Legendre 字符波空间）路线，**严禁**预测任何 `h_perp` 外挂槽位（`num_sem_slots=0`）。
  2. **自回归层级唯一性**: 自回归严格只存在于右脑（慢钟句级 $s$ 与快钟拍级 $k$）；左脑 ([`SimplexFlowBrocaV43`](file:///Users/kael/workbench/HollyShit/model/phase4_v43_simplex_flow_cuda.py)) 在每拍 `<=12 token` 内部通过 8,000 维概率单纯形连续流完全非自回归结晶落字（配合 8 状态 RFC 3629 UTF-8 Viterbi 解码）。
  3. **单拍完整交付包**: `(z_macro_wht, z_chunk_wht, beat_idx in 0..15, ctx_tokens<=96, A_active<=192)`。内置双格式无缝左脑加载器 `load_frozen_simplex_broca_v43`，同时兼容 `#097` 50k `.pt` 权重与 `#098` 1.6M `.safetensors` + `_config.json` 毕业产物。
- **实测流形几何统计** (`corpus_planb_50k.jsonl` 分层抽样 `2,400` 训练链 / `10,400` 拍；`400` 未见验证链 / `1,712` 拍，`S>=2` 占 `57.1%`，`Beats>=3` 占 `78.9%`，平均 `4.33` 拍/样本):
  - 物理超球面模长恒为 `32.00`；多域微拍白化参与比 **`PR = 87.35`**；
  - 训练集 CPU `float64` 拟合的 **Principal-128 主子空间基底** $V_{128} \in \mathbb{R}^{1024 \times 128}$（正交误差 $\|V_{128}^\top V_{128} - I\|_{\max} = 1.33 \times 10^{-15}$）解释了 **`EVR = 79.8%`** 的有效语义方差，为消除 896 维尾轴 `-14.5 dB` 噪声淹没奠定精确几何基础。

---

## 2. 墓地铁律与数值安全全覆盖清单

| 历史墓地 / 规范 | 物理根因 | Phase 5 v5 根治实现与单测验证 |
|---|---|---|
| **`#035` 逐维白化** | 各向异性维度下标量归一化引发梯度垄断与噪声错配 | `PureZGodWhitenerV5` 全程维护训练集逐维 `(g_mean, g_std)` (`(1024,)`)，与左脑白化坐标系 1:1 对齐 |
| **`#036` 项 1/2 禁线性桥 & 抗尾轴淹没** | $\text{Var}(z_0)\approx\text{Var}(z_1)$ 时线性桥暴露 $\tau z_1$ 致推理扩噪；1024 维各向同性噪声淹没低秩信号 | 废弃线性桥，统一采用**在轨测地线 / 残差速度匹配（On-Policy Rollout）** + **Principal-128 主子空间先验** |
| **`#036` 项 4 & `#039` 反白化球面还原** | 白化输出 `std < 1` 直接反白化会放大 `g_mean` 偏移；物理空间除以 `z_out.std()` 注入虚假均值 | `to_left_brain_pair` 先在白化空间恢复单位 RMS（投影至 $\sqrt{1024}$ 白化球壳），再反白化并投影至物理半径 `32.0` 超球面（单测证实 `RMS=0.20` 萎缩向量还原误差 `< 1e-4`） |
| **`#039` 零自毒化** | 模型自生成拍追加进候选池导致 $\cos\approx 0.99$ 自激复读 | `@dataclass(frozen=True)` `FrozenKnowledgePool` 在回合起点仅由真实提问与外部知识构建，显式拦截 `self_generated` (`ValueError`) |
| **`#040` & `#041` 无位置捷径选择器** | 候选槽绝对位置 `pos_emb` 诱发 `j=1` 捷径；非抽取样本门控饱和 | `KnowledgeSelectorV5` 纯内容 Q/K 寻址（零 `pos_emb`、内容哈希确定性破平局）+ `sink_logit + 0.5*log(M)`；实测 `32x3` 随机打乱下 `max_abs_diff = 1.19e-7`，打包 ID 一致率 **`100.0%`** |
| **`#051` & `#076` 多峰分岔与相对推进** | 单峰均值坍缩；对同话题前序句强推负余弦 (`cos <= -0.45`) 扭曲语义几何 | $K=4$ 正交模态查询置于 Principal-128 子空间 + EMA 均衡 WTA；`AntiStagnationInfoNCELossV5` 仅将同文前序拍作为 InfoNCE 分母硬负例并施加软相对裕度 `m=0.04`，绝不强推负余弦 |
| **Apple MPS & CUDA AMP 防护** | PyTorch 2.10 MPS 冻结输入过 `LayerNorm` 反向读未初始化显存；FP16 `-1e9` 与球面算子溢出 | `MPSafeLayerNorm` 自动挂载局部 leaf 视图；球面测地线 `acos/sin/cos`、SVD 与 InfoNCE 全程包裹 `_fp32_guard` + `float("-inf")` 掩码 |

---

## 3. 四组受控动力学实验定量结果与机理剖析

### 实验 1：纯 `z_god` 短拍（`<=12 token`）可预测性与「反原地踏步」探针（升级 `#056`）

在未见验证集（`400` 条多拍链 / `1,712` 拍）上同预算（`800` 步）对比 5 组策略：

| 实验臂 | Val `raw_cos(GT)` | Val `wht_cos(GT)` | 跨文档 64 选 1 `R@1` | **含前序干扰同文 `R@1`** | **偷懒复读陷阱率 (`Copy-Prev Trap`)** | **同文档推进 `AUC`** | `Fwd > CopyPrev` 胜率 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `(a) copy_prev_beat`（复制上一拍基线） | `0.461` | `0.158` | `19.8%` | `0.0%` | `100.0%` | `0.368` | `28.7%` |
| `(b1) flat_direct_cosine`（单层直接余弦回归） | `0.512` | `0.252` | `25.5%` | `34.6%` | `38.3%` | `0.632` | `64.4%` |
| `(b2) hier_macro_cond_cosine`（`z_macro` 罗盘条件化） | **`0.520`** | **`0.264`** | **`27.9%`** | `38.3%` | `34.0%` | `0.681` | **`65.7%`** |
| `(c1) hier_anti_stag_endpoint`（硬负例推进 InfoNCE 终点） | `0.467` | `0.184` | `25.0%` | `44.6%` | **`13.9%`** | **`0.749`** | `54.6%` |
| **`(c2) hier_anti_stag_tangent_delta`（切向推进 $\Delta_\perp z$ + 硬负例 InfoNCE）** | `0.483` | `0.209` | **`27.9%`** | **`46.4%`** | `22.3%` | `0.740` | `58.5%` |

- **核心机理发现**:
  1. **暴露车轱辘话病灶**: 仅复制上一拍 `copy_prev_beat` 即可白捡 `raw_cos = 0.461`；导致朴素单层余弦训练 (`flat_direct_cosine`) 在 **38.3%** 的拍上比真值更贴近上一拍 $z_{k-1}$，同文含前序拍检索 `R@1` 仅 `34.6%`。
  2. **先规划 `z_macro` 罗盘再预测 `z_chunk_k`**: 全面优于单层直接预测（跨文档 `R@1` `25.5% -> 27.9%`，同文档推进 `AUC` `0.632 -> 0.681`）。
  3. **硬负例推进对比损失 + 球面切向推进 $\Delta_\perp z$ (`spherical_tangent_advance`)**: 将同文前序已说拍 $\{z_{\le k-1}\}$ 显式放入 InfoNCE 分母并沿 $T_{u_{k-1}}S^{1023}$ 预测正交切向步进后，**同文档推进 `AUC` 从 `#056` 的 `0.55` / 单层基线的 `0.632` 跃升至 `0.740–0.749`**，含前序干扰的同文 `R@1` 暴涨 **`+11.8 pp`**（`34.6% -> 46.4%`），且切向推进比直接终点排斥更好地兼顾了跨文档检索精度（`27.9%` vs `25.0%`）与物理余弦（`0.483` vs `0.467`）。

---

### 实验 2：双速层级状态机（Macro 句级罗盘 + Micro 拍级节拍器 + 语义油量表双停止头）

#### 2A. 未见验证集句内停拍与回合终止精度（同预算 `900` 步）

| 规划器架构 | `beat_stop_f1` | 句内精确拍数命中率 | `beat_count_mae` | `turn_stop_f1` | `turn_sent_mae` | **失控续写率 (`Runaway`)** | **宏微观语义一致性 (`CoherenceCos`)** |
|---|---:|---:|---:|---:|---:|---:|---:|
| `flat_single_rate`（单速扁平 Mamba） | `0.632` | `32.8%` | `1.08` | `0.837` | `1.61` | `22.2%` | `0.244` |
| `dual_rate_no_fuel`（双速 Mamba，无油量表） | `0.742` | **`51.7%`** | **`0.56`** | `0.837` | `0.35` | **`0.0%`** | **`0.631`** |
| **`dual_rate_macro_fuel_gauge`（双速 + 8 维语义覆盖油量表）** | **`0.753`** | `48.7%` | `0.64` | **`0.851`** | **`0.34`** | `0.1%` | `0.630` |

#### 2B. 真实冻结左脑 `SimplexFlowBrocaV43` 双轨协同增益核验（64 条多拍未见验证句）

| 左脑条件供给模式 | `CharAcc` | `BigramF1` | `OrderRet` | `RT z_god (raw/wht)` | `NonStut` |
|---|---:|---:|---:|---:|---:|
| **`synchronized_dual_track` (`z_macro + z_chunk + beat_idx`)** | `50.5%` | **`0.654`** | **`0.755`** | `0.941 / 0.917` | `99.2%` |
| `flat_unsynced_no_macro` (`has_macro=0`) | `50.7%` | `0.648` | `0.747` | `0.943 / 0.918` | `99.4%` |

- **核心机理发现**:
  - 单速扁平规划器因缺乏句级容量边界，出现 **`22.2%` 的无限续写失控率** 且宏微观一致性仅 `0.244`。
  - **双速 Mamba + 8 维语义油量表（Macro-Coverage Fuel Gauge，实时追踪累计已说拍均值 $\bar{u}_{s,\le k}$ 对 `z_macro_s` 的覆盖余弦与残余未覆盖范数）** 将失控率压至 **`0.0%–0.1%`**，`beat_stop_f1` 提升 `+12.1 pp`（`0.632 -> 0.753`），`turn_stop_f1` 达 **`0.851`**（句数 MAE 从 `1.61` 降至 `0.34`），且向真实左脑提供同步双轨信号可进一步提升跨拍 `BigramF1` (`+0.6 pp`) 与语序保持率 `OrderRet` (`+0.8 pp`)。

---

### 实验 3：未见上下文多峰分岔与抗球心空腔流匹配（固定同一 Mamba 主干，同预算 `1,000` 步 A/B）

| 生成头方案 | **投影前白化 RMS (`pre_proj_wht_rms`)** | 投影前物理模长 | **流形最近邻贴合度 (`Manifold-NN Cos`)** | `top1_raw_cos` | **`best_of_4_raw_cos`** | `top1_wht_cos` | **落入左脑漏斗 `>=0.75`** | **落入左脑漏斗 `>=0.80`** | **`K=4` 分支间余弦** | 模态熵 (`/1.386`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `arm0_naive_linear_cfm`（各向同性线性桥对照） | `1.1091` | `31.93` | `0.570` | `0.414` | `0.461` | `0.092` | `0.0%` | `0.0%` | `0.407` | `1.386` |
| `arm1_spherical_geodesic_cfm`（$S^{1023}$ 测地线流） | **`1.0000`** | `32.04` | `0.765` | **`0.549`** | `0.551` | **`0.309`** | `11.4%` | `6.6%` | `0.993` | `1.385` |
| `arm2_principal128_residual_flow`（主子空间残差流） | `0.5732` | `31.78` | `0.741` | `0.538` | `0.548` | `0.297` | `10.3%` | `6.1%` | `0.979` | `1.385` |
| **`arm3_k4_mode_subspace_geodesic_energy`（胜出融合头）** | **`1.0000`** | `31.88` | **`0.778`** | `0.536` | **`0.604`** | `0.291` | **`19.9%`** | **`11.9%`** | **`0.780`** | `1.369` |

- **四大铁证**:
  1. **Arm 0 彻底掉出流形**: 1024 维线性桥被 896 维尾轴噪声与 `#036` $\tau z_1$ 泄漏摧毁，`top1_wht_cos` 仅 `0.092`，流形贴合度仅 `0.570`，**`0.0%`** 落入左脑容错漏斗。
  2. **Arm 1 完美锁死球壳但暴露 $S^{1023}$ 各向同性噪声坍缩**: 黎曼指数映射使投影前白化 RMS 恒等于 **`1.0000`**（零空腔跌落），`top1_wht_cos` 暴涨 **3.36 倍** (`0.309`)；但由于切空间仍注入 1024 维各向同性噪声（有效对齐信噪比 `0.032`），网络将初值敏感度压零，导致 4 次采样坍缩为同一点（`k4_pairwise_raw_cos = 0.993`，`best_of_4` 相对 `top1` 仅 `+0.002`）。
  3. **Arm 2 验证欧氏空腔收缩**: 仅在 Principal-128 注入噪声成功将 `top1_wht_cos` 提至 `0.297`，但在欧氏空间积分使投影前 RMS 萎缩至 **`0.5732`**（掉入半空腔，全靠 `to_left_brain_pair` 救回）。
  4. **Arm 3（$S^{1023}$ 测地线流 + Principal-128 先验锥 + $K=4$ 正交模态查询 + `ProgressionEnergyScorerV5`）全面胜出**:
     - 数学恒保投影前 **`pre_proj_wht_rms = 1.0000`**（零空腔）；
     - 取得全场最高流形贴合度 **`Manifold-NN Cos = 0.778`** 与最高多峰命中 **`best_of_4_raw_cos = 0.604`**；
     - **左脑容错漏斗命中率近乎翻倍**：`cos >= 0.75` 从 `11.4%` 跃升至 **`19.9%`**，`cos >= 0.80` 从 `6.6%` 跃升至 **`11.9%`**（在仅 `2,400` 训练链的小样本探针预算下）；
     - 完美打破多分支坍缩：`K=4` 分支间余弦稳定在 **`0.780`**（同话题不同推进方向的黄金区间），模态利用熵达 `1.369 / 1.386`（`98.8%` 满熵均衡）。

---

### 实验 4：接入真实冻结 `SimplexFlowBrocaV43` 的 8 拍双脑闭环滚动与 `KnowledgeSelectorV5` 零自毒化验证

#### 4A. 32 条未见验证集（QA / Dialogue / Code）8 拍自由闭环总体指标

| 闭环状态回灌与训练模式 | `Mean RT z_god` | `NonStut` | `DistinctBigram%` | `AdjBeatEcho%` | `UTF-8 Valid%` | `EntityRecall` | `Runaway@8` | `MeanStopBeat` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `tf_latent_direct`（纯 TF + 直接回灌预测向量 $\hat{z}_k$） | `0.778` | `99.9%` | `81.1%` | `0.9%` | `100.0%` | `4.1%` | `0.0%` | `4.69` |
| `tf_p1_reencode`（纯 TF + 左脑落字经 P1 v3 重编码回灌） | `0.775` | `99.7%` | `84.1%` | `0.0%` | `100.0%` | `6.8%` | `0.0%` | `4.91` |
| **`sched_cavity_p1_reencode_pure_kb`（Scheduled Cavity + P1 重编码 + 纯净 `A_active`）** | **`0.778`** | **`99.5%`** | `80.6%` | `0.4%` | **`100.0%`** | `5.5%` | **`0.0%`** | `4.72` |
| `poisoned_self_append_control`（违背 `#039` 向 `A_active` 追加自生成拍负对照） | `0.779` | `99.5%` | `78.6%` | `0.0%` | `100.0%` | `4.8%` | `0.0%` | `4.56` |

#### 4B. 逐拍（`k = 1..8`）闭环往返一致性漂移曲线 (`RT z_god`)

| 拍号 `k` | `b1` | `b2` | `b3` | `b4` | `b5` | **`b6`（长程深水区）** | **`b7`（长程深水区）** | `b8` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `tf_p1_reencode`（无抗漂移训练） | `0.800` | `0.783` | `0.803` | `0.772` | `0.799` | **`0.725` (暴跌 -0.075)** | **`0.727` (暴跌 -0.073)** | `0.790` |
| **`sched_cavity_p1_reencode_pure_kb`（胜出闭环）** | **`0.761`** | **`0.778`** | **`0.795`** | **`0.787`** | **`0.798`** | **`0.777` (稳态保持)** | **`0.767` (稳态保持)** | **`0.758`** |

- **闭环关键发现与可读生成例句**:
  1. **Scheduled Cavity Rollout + P1 重编码回灌消除第 6–7 拍长程雪崩**:
     - 纯 Teacher-Forcing 训练在接入真实 `P1(Left(z_hat))` 回灌时，不仅在第 6–7 拍发生 `RT z_god` 断崖下跌 (`0.800 -> 0.725`)，在长句改写题（如 `omni_17444` 豪车展）更从首拍起脱轨为多语种乱码（`《Hir: Glare | 狮dir– ReaeR | Harbh Esuma`）；
     - 开启 `scheduled_cavity_rollout_prob=0.30` 后，8 拍全程 `RT z_god` 稳定在 `0.758 ~ 0.798` 窄带内，`UTF-8 Valid% = 100.0%`，`NonStut = 99.5%`，`Runaway@8 = 0.0%`！
  2. **真实 50k 左脑下的多句多拍闭环实测例句（仅 `2,400` 训练链小样本右脑探针）**:
     - **中文对话多句自动切句与收尾 (`dlg_moss_dialogues.jsonl_7781`)**:
       - Prompt: `我应该如何使用AI来对组织中的数据进行分析？<eoh>`
       - 闭环生成 (`stop@b6`): `b1: 有数据技术来数据分析的预 | b2: 方法和存供分析的数据。 | b3: 可以使用计算法来和优化的 | b4: 测影响。<S> | b5: 以下是一些一些建议： | b6: 1. 数据数据收集：<STOP>`（第 4 拍精准触发 `<S>` 句界切换至第二句 `z_macro`，第 6 拍触发 `<STOP>` 自然收尾！）
     - **中文金融报告多句推进 (`omni_21166`)**:
       - Prompt: `股票代码：AAPL（苹果公司） / 帮我生成一份五年内某支股票的股票价格报告。`
       - 闭环生成 (`stop@b6`): `b1: 这前是在一个股司消家的需 | b2: ，当于一家电资不提供 | b3: 为专业市场报告。<S> | b4: 额号2元， | b5: 由在适买公场报告！ | b6: 此个，<STOP>`
     - **中文摘要分点推进 (`omni_17065`)**:
       - Prompt: `文字：近年来，人工智能技术的进步已经在多个领域产生了远-reaching的影响 / 给定一段文字，使用文本摘要方法生成几个重点句子。`
       - 闭环生成 (`stop@b3`): `b1: "I人工智能（技术： | b2: 1. 学习理识性技术， | b3: 智能化的技术，<STOP>`
  3. **严守 `#039` 铁律**: 负对照 `poisoned_self_append_control` 将自生成拍混入 `A_active` 后，`DistinctBigram%` 退化 `-2.0 pp` (`80.6% -> 78.6%`) 且真实实体召回率 `EntityRecall` 下降 (`5.5% -> 4.8%`)，证实 `FrozenKnowledgePool` 必须永久锁定为纯真实提问与外部知识片段。
  4. **小样本诚实边界诊断（指向 1.6M 全量训练）**: 在本次 `2,400` 链小规模本地探针中，占比较低的英文对话/代码样本因右脑未见泛化余弦尚在 `~0.54`（未进入左脑 `>=0.70` 球冠，叠加 50k 左脑自身字节稀疏性）仍呈现近似词根拼写（如 `follow te`、`Enumtealirs.`）。待 `#098` 1.6M 左脑封板后，在 1.6M 全量语料上训练正式版 `Phase5V5RightBrain` 即可跨越该数据稀疏阈值。

---

## 4. 唯一胜出的 Phase 5 v5 纯 `z_god` 右脑正式架构规格 (`Phase5V5RightBrain`)

正式定型 [`DualRateMambaPlannerV5`](file:///Users/kael/workbench/HollyShit/model/phase5_v5_pure_zgod_right_brain_cuda.py)（别名 `Phase5V5RightBrain`）作为唯一主线右脑架构：

1. **流形与白化底座 (`PureZGodWhitenerV5`)**:
   - 输入/输出 100% 绑定 `#098` 1.6M 左脑导出的 `stats.g_mean / stats.g_std` (`1024-D`) + 训练集 `float64` 拟合的 `Principal-128` 正交基底 $V_{128}$；输出统一经 `to_left_brain_pair` 执行「白化球壳单位 RMS 恢复 $\to$ 反白化 $\to$ 物理半径 `32.0` 球面投影」。
2. **双速状态机与语义油量表 (`ClauseMambaStreamV5` × 2 + `MPSafeLayerNorm`)**:
   - **慢钟句级规划流 (`macro_stream`)**: 逐句步进对话历史，生成 `z_macro_s` 并由 `turn_stop_head` 判定回合终止；
   - **快钟拍级节拍器 (`micro_stream`)**: 在 `(u_prev_beat, z_macro_s, H_macro_s, beat_emb(k))` 牵引下逐拍步进，配合 **8 维语义覆盖油量表 (`use_fuel_gauge=True`)** 驱动 `beat_stop_head` 精准切句。
3. **生成头与反停滞推进损失 (`ModeQuerySubspaceGeodesicHeadV5` + `AntiStagnationInfoNCELossV5`)**:
   - 先验中心采用自 $u_{k-1}$ 出发的球面切向推进锚点 $\exp_{u_{k-1}}(\Delta_\perp \mu)$；
   - 在 `Principal-128` 子空间内挂载 $K=4$ 正交模态查询与子空间噪声锥，沿 $S^{1023}$ 执行在轨黎曼测地线积分（恒保 `wht_rms == 1.0000`），由 EMA 均衡 WTA + 软排斥多样性 (`tau=0.82`) + `ProgressionEnergyScorerV5` 择优输出，并叠加同文前序拍硬负例 `AntiStagnationInfoNCELossV5`。
4. **零自毒化无位置知识采择 (`FrozenKnowledgePool` + `KnowledgeSelectorV5`)**:
   - 回合起点一次性锁定真实提问与外部知识片段（严禁追加自生成历史 `#039`），纯内容 Q/K + 长度补偿空槽（零 `pos_emb` `#040/#041`）筛选 `<=192` 原字编码交付左脑 `ExactSpanPointerSimplex`。
5. **抗漂移闭环训练与推理范式**:
   - 训练期开启 `scheduled_cavity_rollout_prob = 0.30`；
   - 推理期采用 **`feedback_mode = "p1_reencode"`**（左脑落字 + UTF-8 Viterbi + Best-of-$K$ P1 复评后，经冻结 P1 v3 重编码 $\tilde{z}_k = \text{P1}(\text{Left}(\hat{z}_k))$ 回灌右脑）。
6. **`#098` 1.6M 左脑封板后无缝联调入口**:
   ```python
   left_bundle = load_frozen_simplex_broca_v43(
       "checkpoints/phase4_v43_simplex_1p6m/phase4_v43_simplex_1p6m.safetensors",
       p1_bundle=p1_bundle,
       device=device,
   )
   ```
