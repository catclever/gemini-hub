---
id: explore_phase5_v5_pure_zgod_right_brain_099
title: Phase 5 v5 纯 z_god 右脑核心深坑剖析与四项受控动力学探索（双速节拍 / 反停滞 / 球面多峰流 / 闭环防漂移）
status: completed
priority: high
tags:
- phase5
- right-brain
- pure-zgod
- mamba-flow
- exploration
- handoff
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

## 任务背景与并行隔离边界（Handoff Context）
当前主会话正在后台运行 `#098`（Phase 4 v4.3-1.6M 纯 `z_god` 8,000 维概率单纯形左脑正式训练，Colab 会话 `holly_p4_v43_1p6m`，Drive `gdrive_catclever:hollyshit/checkpoints/p4_v43_simplex_1p6m/`，代码 `model/phase4_v43_simplex_flow_cuda.py`、`model/phase4_v43_utf8_utils.py`、`training/train_phase4_v43_simplex_1p6m_cuda.py`）。
**并行安全红线**：
1. 探索期间**严禁**停止或干扰 Colab 会话 `holly_p4_v43_1p6m`，**严禁**修改 `model/phase4_v43_*`、`training/train_phase4_v43_*` 与 `training/core/*`；
2. 所有新右脑探索代码统一新建于 `model/phase5_v5_*`、`evals/verify_phase5_v5_*`、`tests/test_phase5_v5_*`；
3. 本地已备齐冻结 Phase 1 v3 毕业权重 `checkpoints/p1_v3/charencoder_pt_v3_best`（以及 Drive `hollyshit/evals/p4_v43_revisable_vs_simplex_50k/phase4_v43_v43_simplex_flow.pt` 50k 已达 GO 的左脑权重、`hollyshit/data/corpus_planb_50k.jsonl`），可直接在本地 Mac MPS 上开展零 CU 成本的右脑动力学探针与原型对照实验！

---

## 双脑冻结接口契约（不可违背的架构边界）
1. **规划空间 100% 回归纯 `z_god`（半径 $\sqrt{1024}=32$ 超球面，`PR≈60.68`）**：
   - 彻底废弃旧版 Phase 5 预测 `Z_clause`（HiPPO Legendre 字符波空间）的历史路线；**严禁**预测任何 `h_perp` 外挂槽位。
   - 自回归**只存在于右脑层级**；左脑（`SimplexFlowBrocaV43`）在每拍 `<=12 token` 内部完全非自回归结晶落字。
2. **右脑向冻结左脑交付的完整单拍输入包**：
   - `z_macro` (`1024-D` 整句宏观罗盘 `z_god`)
   - `z_chunk` (`1024-D` 当前 `<=12 token` 微意群 `z_god`)
   - `beat_idx` (`0..15` 当前句内拍号)
   - `ctx_tokens` (前序真实上文 + 已说出口文本经冻结 P1 v3 编码的语法衔接前缀，上限 `96` tokens)
   - `A_active` (由 `KnowledgeSelector` 从**纯真实用户提问与外部知识池**筛出的原字编码池，上限 `192` tokens，供左脑 `ExactSpanPointerSimplex` 精确搬运专名/代码标识符)
3. **左脑容错漏斗基准（来自 `#097` 实测）**：
   - `SimplexFlowBrocaV43` 在 `alpha=0.85` 球面扰动下 `Val Sem R@1 = 99.5%`，`alpha=0.70` 下仍达 **`98.0%`**（`RT z_god = 0.852`）。右脑无需追求 `0.99` 逐字死记，核心目标是**不坍缩到均值空腔、不原地复读、稳准落入目标语义 `cos >= 0.75~0.85` 球冠并准确控制停拍**。

---

## 右脑必须攻克的五大深坑与四组受控探索实验

### 实验 1：P1 v3 纯 `z_god` 双轨短拍（`<=12 token`）可预测性与「反原地踏步」探针（升级 `#056`）
- **核心坑点（话语停滞陷阱）**：`#056` 曾揭示句向量强于“维持同话题”、弱于“同话题内下一步推进”（同文档 `d=1 vs d>=6` AUC 仅 `0.55`）。切成 `<=12 token` 短拍后，相邻拍语义极近，朴素 MSE/Cosine 训练极易退化为 **“复制上一拍 $z_{k-1}$”** 的车轱辘话捷径。
- **探索任务**：
  - 在 `corpus_planb_50k.jsonl`（按 `split_into_micro_chunks_by_tokens(..., max_chunk_tokens=12)` 切拍）上测量：(a) `copy_prev_beat` 偷懒基线；(b) 先规划 `z_macro` 再条件预测 `z_chunk_k` vs 直接单层预测 `z_chunk_k` 的检索 R@1 与同文档推进区分度；
  - 验证 **硬负例推进对比损失（Anti-Stagnation InfoNCE）**：显式将**同文档/同句前序已说拍 $\{z_{\le k-1}\}$** 作为硬负例排斥，并测试预测“球面切向推进增量 $\Delta_{\perp} z$” vs “直接预测终点 $z_k$”。

### 实验 2：双速层级状态机（Macro 句级罗盘 + Micro 拍级节拍器 + 双停止头）
- **核心坑点（层级失步与停不下来）**：左脑依赖 `(z_macro, z_chunk, beat_idx)` 协同。右脑若无清晰两级节拍，会出现“句内拍数与 `z_macro` 容量失配”或“无限续写停不下来”。
- **探索任务**：
  - 设计并验证 **Dual-Rate Mamba / Causal Planner**：
    1. **句级步（Macro Step $s$）**：由对话历史状态生成本句宏观意图 `z_macro_s` 与回合终止概率 `turn_stop_s`；
    2. **拍级步（Micro Step $s, k$）**：在 `(h_{s,k}, z_macro_s, beat_idx=k)` 牵引下逐拍生成 `z_chunk_{s,k}` 与本句收尾概率 `beat_stop_{s,k}`（触发 `beat_stop` 后自动切入下一句 $s+1$ 的 `z_macro`）。

### 实验 3：未见上下文下的多峰分岔与抗球心空腔流匹配（直面 `#035/#036/#047` 墓地）
- **核心坑点（多峰重心坍缩 + `-14.5 dB` 高维噪声淹没）**：同一提问有数十种合法答法（点估计 $R^2 \approx 0.14$）。普通连续 CFM 在未见上下文上会退化为多句重心平均而掉进超球面内部空腔；且 1024 维各向同性噪声会淹没 `PR≈60.68` 的有效主轴（`#036`）。
- **探索任务（同预算 A/B 对照）**：
  - **必守前置**：右脑内部全程使用 **1024 维逐维白化（Per-Dimension Whitening，`#035`）**，输出反白化后投影回 $\sqrt{1024}$ 超球面；**严禁**在 $\text{Var}(z_0) \approx \text{Var}(z_1)$ 时使用暴露 $\tau z_1$ 的朴素线性桥（`#036`）。
  - 对照三套右脑生成头：
    - **Arm 1**：**超球面测地线流匹配（Riemannian / Spherical CFM on $S^{1023}$）**（沿大圆测地线插值与切空间速度场积分，数学上恒保模长不掉空腔）；
    - **Arm 2**：**主子空间降噪流 / 在轨残差速度匹配（Principal-128 Subspace Prior + On-Policy Residual Velocity，`#036`）**（仅在 P1 `z_god` 高方差主子空间注入先验分岔噪声，消除 900 维尾轴噪声淹没）；
    - **Arm 3**：叠加 `K=4` Mode Queries 多候选并行采样（`#049/#051`）+ 判别器/能量打分择优。

### 实验 4：双脑闭环多拍滚动稳定性与 `KnowledgeSelector` 零自毒化验证（严守 `#039/#040`）
- **核心坑点（闭环误差滚雪球与自激复读）**：Teacher Forcing 训出的右脑在连跑 6–12 拍时极易跑飞。
- **探索任务**：
  - 接入真实 `SimplexFlowBrocaV43`（先用 50k GO 权重，待 `#098` 完赛后无缝换 1.6M `safetensors`）跑 8 拍自由闭环问答/代码续写：
  - 对照闭环状态回灌方式：**直接回灌右脑预测向量 $\hat{z}_k$** vs **左脑落字后经冻结 P1 v3 重编码回灌 $\tilde{z}_k = \text{P1}(\text{Left}(\hat{z}_k))$**（配合训练期 Scheduled Cavity Rollout 抗漂移）；
  - 严守两条墓地铁律：**① `#039` 候选池 `A_active` 严禁追加模型自生成历史拍**（仅限真实提问与外部知识片段）；**② `#040` `KnowledgeSelector` 严禁在候选槽使用绝对位置 `pos_emb`**。

---

## 预期交付物
1. `kb/` 探索报告：给出实验 1–4 的定量对比表（同文档推进 AUC、复读率、未见上下文生成 `z_chunk` 模长/流形贴合度、接入左脑后的 8 拍闭环可读例句）；
2. 选出唯一胜出的 **Phase 5 v5 纯 `z_god` 右脑正式架构** 与单元测试，待 `#098` 1.6M 左脑封板后直接无缝联调上全量训练。

---

## 选定架构与四组受控实验结论摘要 (`Phase5V5RightBrain`)

- **唯一胜出架构**: `DualRateMambaPlannerV5` (`Phase5V5RightBrain`, `model/phase5_v5_pure_zgod_right_brain_cuda.py`)
  - **流形与白化底座**: `PureZGodWhitenerV5`（`d_z=1024`, 物理半径 `32.0`, 多域微拍 `PR=87.35`, CPU `float64` `Principal-128` 主子空间 `EVR=79.8%`；`#036` Item 4 反白化前先恢复白化单位 RMS，`#039` 投影回物理半径 `32.0` 超球面）。
  - **实验 1（反停滞推进）**: 朴素单层余弦存在 `38.3%` 偷懒复读陷阱（同文含前序拍 `R@1 = 34.6%`）；引入 `AntiStagnationInfoNCELossV5`（同文前序已说拍硬负例 + `#076` 安全相对裕度）+ `spherical_tangent_advance`（球面切向推进 $\Delta_\perp z$）将含前序干扰同文 `R@1` 提升 **`+11.8 pp` (`34.6% -> 46.4%`)**，同文档推进 `AUC` 从 `#056` 的 `0.55` / 基线的 `0.632` 跃升至 **`0.740–0.749`**。
  - **实验 2（双速状态机 + 8 维语义油量表）**: `DualRateMambaPlannerV5` + `Macro-Coverage Semantic Fuel Gauge` 将单速扁平模型的无限续写失控率从 **`22.2%` 压至 `0.1%`**，`beat_stop_f1` 提升 `+12.1 pp` (`0.632 -> 0.753`)，`turn_stop_f1` 达 **`0.851`**（`turn_sent_mae` `1.61 -> 0.34`），宏微观语义一致性从 `0.244` 跃升至 `0.630`，并在真实 50k `SimplexFlowBrocaV43` 上提升双轨同步 `BigramF1` (`0.648 -> 0.654`) 与 `OrderRet` (`0.747 -> 0.755`)。
  - **实验 3（未见上下文球面多峰流 A/B）**: `ModeQuerySubspaceGeodesicHeadV5`（Arm 3：$S^{1023}$ 在轨黎曼测地线积分 + `Principal-128` 子空间先验锥 + $K=4$ 正交模态查询 + EMA WTA + `ProgressionEnergyScorerV5`）数学恒保投影前 **`pre_proj_wht_rms = 1.0000`**（对比欧氏 Arm 2 空腔收缩 `0.5732` 与线性桥 Arm 0 `0.0%` 漏斗命中），取得最高流形贴合度 **`Manifold-NN Cos = 0.778`**、`best_of_4_raw_cos = 0.604`，将左脑 `>=0.75` 容错漏斗命中率近乎翻倍（**`19.9%`** vs Arm 1 `11.4%`），并彻底打破 $S^{1023}$ 各向同性噪声模态坍缩（`K=4` 分支间余弦 **`0.780`** vs Arm 1 `0.993`，模态熵 `1.369/1.386`）。
  - **实验 4（真实 50k 左脑 8 拍闭环与 `#039/#040` 验证）**:
    - `KnowledgeSelectorV5` 零 `pos_emb` 随机打乱审计 (`32x3` 次)：`max_abs_diff = 1.19e-07`，打包 ID 完全一致率 **`100.0%`** (`#040`)；`FrozenKnowledgePool` 不可变设计杜绝 `#039` 自生成历史污染（负对照混入自生成拍导致 `DistinctBigram%` 退化 `-2.0 pp`、`EntityRecall` 下降 `5.5% -> 4.8%`）。
    - `Scheduled Cavity Rollout (p=0.30)` + `P1(Left(z_hat))` 重编码回灌消除了纯 TF 模型在第 6–7 拍的长程往返一致性暴跌（`b6/b7 RT z_god = 0.777 / 0.767` vs 纯 TF `0.725 / 0.727`），实现 `100.0%` UTF-8 合法率、`99.5%` `NonStut`、`0.0%` `Runaway@8`，并在中文问答/对话上跑通自动 `<S>` 跨句切换与 `<STOP>` 自然收尾。
    - 内置双格式 `load_frozen_simplex_broca_v43`，待 `#098` 1.6M `.safetensors` 封板后可直接零改代码无缝接入全量训练。

## 验证结论

1. **质量与功能验证 (Quality & Functional Verification)**:
   - **离线单元测试（单次执行复用 `dev` 沙盒实测）**: `HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests/test_phase5_v5_pure_zgod_right_brain.py -v` -> **`5/5 PASSED in 0.513s` (`0 errors`)**（覆盖 `MPSafeLayerNorm`、`PureZGodWhitenerV5` `#036/#039` 几何还原、黎曼测地线 `exp/log` 往返与反停滞 InfoNCE、4 组生成头范数/子空间正交性/梯度、`KnowledgeSelectorV5` `#040` 置换不变性与 `#039` 防自毒化、以及 `.pt`/`.safetensors` 双格式左脑加载）。
   - **真实四组受控动力学与 8 拍双脑闭环验证**: `HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python evals/verify_phase5_v5_pure_zgod_right_brain.py --p1_ckpt checkpoints/p1_v3/charencoder_pt_v3_best --p4_ckpt checkpoints/p4_v43_50k/phase4_v43_v43_simplex_flow.pt` -> 全程零 NaN 完赛（`4585.3s`, `2,400` 训练链 / `10,400` 拍 + `400` 未见验证链 / `1,712` 拍 + `32` 条 8 拍真实左脑闭环样本）。
   - **规范路径语法编译与并行隔离核验**: `.venv/bin/python -m py_compile model/phase5_v5_pure_zgod_right_brain_cuda.py evals/verify_phase5_v5_pure_zgod_right_brain.py tests/test_phase5_v5_pure_zgod_right_brain.py` -> `exit 0`；`git status --short` 确认零触碰 `model/phase4_v43_*`、`training/train_phase4_v43_*`、`training/core/*` 及后台 Colab `#098`。
2. **交付与知识沉淀流向 (Delivery & Knowledge Trace)**:
   - 新增工作区模块（待验收确认后可随时提交入库）：`model/phase5_v5_pure_zgod_right_brain_cuda.py`、`evals/verify_phase5_v5_pure_zgod_right_brain.py`、`tests/test_phase5_v5_pure_zgod_right_brain.py`。
   - 知识库报告已归档并同步索引：`~/.gemini/Projects/HollyShit/kb/phase5_v5_pure_zgod_right_brain_exploration_099.md`。

- **Git 交付凭证**: Commit `5a7194e` (`feat(phase5): add pure-z_god v5 right-brain exploration & DualRateMambaPlannerV5 architecture (#099)`), 已推送至 `origin/main` (`https://github.com/catclever/HollyShit.git`, `a701350..5a7194e`, 仅包含 3 个新增 `phase5_v5_*` 文件，零触碰 `phase4_v43_*` 与 `training/core/*`)。
