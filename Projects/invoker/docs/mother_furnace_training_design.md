# Route 2B 母炉（`PP-MSAE` × `SparseMetaFurnace`）算法原理与训练设计规范

> [!NOTE]
> 本文档聚焦 **母炉训练阶段** 的核心数学原理、架构设计、损失函数、流形约束与数据/精度红线；关于现有产物路径、Python/CLI 接入、零重训新增单书/作者 SOP 与书级认知层讨论，请配合阅读 [style_layer_guide_and_book_onboarding.md](file:///Users/kael/.gemini/Projects/invoker/docs/style_layer_guide_and_book_onboarding.md)（展示副本：[style_layer_guide_and_book_onboarding.md](file:///Users/kael/.gemini/antigravity/brain/f0cb5440-c89b-443e-a922-480d7509bf7f/style_layer_guide_and_book_onboarding.md)）。

---

## 1. 设计定位与第一性原理（Superposition 解耦与双层炉架构）

### 1.1 为什么 Dense RepE / 朴素微调不够用？
在基座模型 `Qwen/Qwen3-8B` 内部，第 18 层与第 24 层每个 token 的残差流隐状态均为稠密向量 $x \in \mathbb{R}^{4096}$。受限于模型表示容量与**多义叠加（Superposition）**效应，大量相互独立的语义、句法、修辞与题材信号被非正交地挤压在同一套 `4096` 维坐标系中。

- **传统稠密引导（Dense RepE）** 直接以作者文本与对照文本的均值差 $v = \bar{x}_{\text{pos}} - \bar{x}_{\text{ctrl}}$ 注入残差流：这会把目标作家的**修辞笔法**与作品中高频出现的人名、地名、物象（**具体内容实体**）绑定在一起推入推理流，造成严重的“话题污染”。
- **母炉的设计目标**，是在冻结 `Qwen/Qwen3-8B` 参数的前提下，通过**结构化过完备稀疏字典学习（Structured Sparse Dictionary Learning）**建立一套全汉语文学共享的解耦坐标系，让任意新作者/新书只需在公共坐标系上“切片制卡”，无需重训大模型或重炼母炉。

```mermaid
flowchart TD
    Corpus["Route 2B 100% 人类真实语料 + 维基负对照"] --> Stream["DualLayerActivationExtractor (_LayerEarlyExit @ L24)"]
    Stream --> Sink["Attention Sink 过滤 (pos >= 2, norm <= 5x median)"]
    Sink --> Buf["零落盘 ActivationShuffleBuffer"]
    Buf --> PPMSAE["主母炉 PP-MSAE: B_content (0..4095) | B_delta (4096..8191)"]
    Pairs["content_pairs / same_author_pairs / anticluster_pairs"] --> Lpart["L_part 解耦约束 + Matryoshka 套娃重构 + AuxK"]
    Lpart --> PPMSAE
    PPMSAE --> Theta["solidify_jumprelu_thresholds (BatchTopK -> JumpReLU theta)"]
    Theta --> Meta["副炉 SparseMetaFurnace (Set Encoder, No PosEnc, mask-7-keep-3 + InfoNCE)"]
    Theta --> Mine["mine_b_delta_features_for_author + p75 水位标定"]
    Mine --> Slice["Cartridge v2 切片 + group_b_threshold_band 软钳位"]
```

### 1.2 双层炉（Mother Furnace）工程分工
系统将“母炉”显式拆分为两个职责正交的层级：

1. **主母炉 `PartitionedMatryoshkaSAE`（`PP-MSAE`，[pp_msae.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/pp_msae.py)）**：
   - **参数规模**：`W_enc [d_sae, d_model]`、`W_dec [d_model, d_sae]`、`b_enc [d_sae]`、`b_dec [d_model]`，分别挂载在 `L18`（中高层语义/句法意图 `thought`）与 `L24`（中晚层文风修辞 `style`）。
   - **职责**：完成“稠密混合向量 $\to$ 内容区 $\mathcal{B}_{\text{content}}$ + 风格残差区 $\mathcal{B}_{\Delta}$”的物理分离与正交分解。平时说的“零重训复用母炉”，复用主体就是 `winner_pp_msae_L{18,24}.safetensors`。
2. **副炉 `SparseMetaFurnace`（稀疏元丹炉，[meta_furnace.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/meta_furnace.py)）**：
   - **职责**：建立在冻结后的 `PP-MSAE` 纯风格子空间 $\mathcal{B}_{\Delta}$ 之上，专门研究当一位新作者仅提供极少量文本（如 `3-shot` 段落）时，能否通过置换不变集合编码器预测其完整文风的激活分布原型 $\hat{c}_u$。

---

## 2. 在线激活流与数据防污染契约

由 [activation_streamer.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/activation_streamer.py) 统一落实三条核心工程铁律：

### 2.1 Route 2B 100% 人类真实语料与严格隔离
- 严格禁用任何 LLM 合成的“拟人化随笔/风格正例”，所有训练信号来自真实人类多作者文本。
- `Route2BStreamDataset` 在流式读取阶段强制执行四重隔离守卫：
  1. **版权窗口阻断**：拒绝 `POST_1975_BLOCKED_AUTHORS`；
  2. **作者级留出隔离**：拒绝 `EVAL_HELDOUT_AUTHORS`（`['丰子恺', '刘鹗', '庐隐', '归有光', '沈复', '萧红']`）进入母炉与元炉训练；
  3. **圣经域留出隔离**：隔离 `DEFAULT_HELDOUT_BIBLE_BOOKS`（`JHN`、`ROM`、`REV`、`MRK`）；
  4. **维基负对照 80/20 切分**：通过 `is_wiki_heldout` 隔离测试分片。
- 默认关闭重复归一化（`normalize=False`）并开启作者混洗（`shuffle=True`），确保母炉从 Step 1 起每个 batch 都能看到多作者分布。

### 2.2 单趟双层早退捕获（零磁盘缓存）
- `DualLayerActivationExtractor` 同时在 `Qwen/Qwen3-8B` 的第 `18` 层与第 `24` 层挂接前向钩子。
- 一旦捕获到 `max(target_layers)`（即 `L24`）的残差输出，立即抛出内部信号 `_LayerEarlyExit`，**跳过第 25–35 层 Transformer Block 与 `lm_head` 计算**。
- 捕获到的 token 激活直接进入定容内存混洗缓冲 `ActivationShuffleBuffer` 喂给 SAE 训练，**全程零落盘激活缓存**。在 Step 3 Colab `NVIDIA L4 (22.03 GiB)` 实训中，单 pass 稳定流式扫过 `4,005,032` 个有效 tokens（共 2 passes）。

### 2.3 Attention Sink 过滤与跨端精度红线
- **Sink 与离群值掩码**：构造残差流时强制屏蔽序列前 `2` 个控制位置（`pos < 2`，即 `<bos>` / `<|im_start|>` 所在 attention sink 位），并过滤模长超过同层中位数 `5×` 的离群激活；同时完整保留句中标点（如逗号、破折号）与论述虚词。
- **跨平台精度契约**：Colab 提取激活与训练母炉强制使用 **`BF16`**；Mac 本地 Apple Silicon MLX 验证与制卡统一采用 **`8-bit`（`8.500 bpw`）** 或 **`bf16`**，代码侧显式拦截任何 `4-bit`（`int4`/`fp4`/`nf4` 等）量化底座。

---

## 3. 主母炉 `PP-MSAE` 四级消融阶梯与数学设计

本节参数与公式均对应 [pp_msae.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/pp_msae.py) 实现。

### 3.1 `Qwen-Scope` 编码契约（`apply_b_dec_to_input = False`）
Step 0.5 已证实 `Qwen-Scope` 系列预训练字典在编码端**不减去 `b_dec`**（若错误减去会导致 `Qwen3-8B` `L20` 中文 `FVU` 从 `0.4107` 恶化到 `0.9656`）。因此 `PP-MSAE` 严格采用：

$$\text{pre}(x) = x W_{\text{enc}}^\top + b_{\text{enc}}, \qquad f = \operatorname{Encode}(\text{pre}(x)), \qquad \hat{x} = f W_{\text{dec}}^\top + b_{\text{dec}}$$

### 3.2 四级消融阶梯（`ABLATION_LEVELS`）
为了逐项验证每项结构约束的净收益，系统实现了四级严格递增的消融阶梯（实训总宽度 `d_sae = 8192`，`d_content = 4096`，`d_delta = 4096`，`d_coarse = min(2048, d_delta // 2) = 2048`）：

1. **`level_1_batch_topk`**：全局 `BatchTopK`（`k_total = 32`）+ `AuxK` 死特征复活。
2. **`level_2_partitioned`**：将潜在空间按索引硬性切分为两个正交功能区，并引入配对解耦损失 $\mathcal{L}_{\text{part}}$：
   - **内容区 $\mathcal{B}_{\text{content}}$**（`[0 : d_content]`，每 token `k_content = 16`）：吸收客观事实、通用句法与世界常识；
   - **风格残差区 $\mathcal{B}_{\Delta}$**（`[d_content : d_sae]`，每 token `k_delta = 24`）：专门吸收剥离内容后的文体、语气与修辞偏置。
3. **`level_3_matryoshka`**：在 `level_2` 基础上，于 $\mathcal{B}_{\Delta}$ 内部设置嵌套粗粒度前缀 `[0 : d_coarse]`（`k_coarse = 8`），要求“仅用前一半风格维度的 Top-8 粗特征 + 内容区”也能单独承担重构任务，强制将宏观、稳定的文体主轴压缩到字典前排。
4. **`level_4_qwen_scope_warmstart`（Step 3 双层优胜方案）**：
   - 直接用官方 `Qwen-Scope` 分片在预热语料上平均激活最高的前 `d_content` 列与 `b_dec` **热启动** $\mathcal{B}_{\text{content}}$ 与偏置项；
   - 将 $\mathcal{B}_{\Delta}$ 在单位球面上**重新正交风格随机初始化**，令 $W_{\text{enc}}[\mathcal{B}_{\Delta}] = W_{\text{dec}}[:,\mathcal{B}_{\Delta}]^\top / \sqrt{d_{\text{model}}}$、$b_{\text{enc}}[\mathcal{B}_{\Delta}] = 0$，保证风格区从零起学出干净残差方向。

### 3.3 联合优化目标与配对对比损失
在训练阶段，每步联合优化三部分损失：

$$\mathcal{L}_{\text{total}} = \mathcal{L}_{\text{recon}} + \mathcal{L}_{\text{auxk}} + \mathcal{L}_{\text{part}}$$

- **套娃重构损失 $\mathcal{L}_{\text{recon}}$**（`level_3` 与 `level_4`）：

$$\mathcal{L}_{\text{recon}} = 0.5 \cdot \operatorname{MSE}(\hat{x}_{\text{coarse}}, x) + 0.5 \cdot \operatorname{MSE}(\hat{x}_{\text{full}}, x)$$

- **死特征复活损失 $\mathcal{L}_{\text{auxk}}$**：当存在特征连续 `dead_steps_threshold = 1000` 步未激活时，对分离梯度的重构残差 $r = x - \operatorname{sg}(\hat{x})$ 在死特征子集上选取 `auxk_k = 64` 路进行拟合，系数为 `auxk_coef = 1 / 32`。
- **配对解耦损失 $\mathcal{L}_{\text{part}}$**（四项默认系数均 `= 0.25`）：
  1. **同内容不同写法对（`content_pairs`）**：拉近内容区、彻底正交化风格区——
     $$\mathcal{L}_{\text{content\_pull}} = \mathbb{E}\big[1 - \cos(f_c^a, f_c^b)\big], \qquad \mathcal{L}_{\text{delta\_decorr}} = \mathbb{E}\big[\cos(f_{\Delta}^a, f_{\Delta}^b)^2\big]$$
  2. **同作者跨话题对（`same_author_pairs`）**：同一作者写不同题材时拉近其风格残差——
     $$\mathcal{L}_{\text{style\_pull}} = \mathbb{E}\big[1 - \cos(f_{\Delta}^a, f_{\Delta}^b)\big]$$
  3. **反聚类硬负对（`anticluster_pairs`）**：不同作者写极相似主题时，只要在风格区的相似度超过边距 `anticluster_margin = 0.05` 就推开——
     $$\mathcal{L}_{\text{anticluster\_push}} = \mathbb{E}\big[\operatorname{ReLU}\big(\cos(f_{\Delta}^a, f_{\Delta}^b) - 0.05\big)\big]$$

### 3.4 单位球面流形约束与 `JumpReLU` 门限固化
- **切空间梯度投影**：解码器字典列向量始终保持单位范数 $\|W_{\text{dec}}[:, j]\|_2 = 1$。每次反向传播后、优化器更新前，调用 `remove_parallel_decoder_grads()` 剔除梯度中沿列方向的分量：

$$g_j \leftarrow g_j - (g_j^\top w_j) w_j$$

  并在 `optimizer.step()` 后调用 `normalize_decoder_columns()` 将权重重新投影回单位 $L_2$ 球面，消除尺度和放大作弊。
- **`BatchTopK` $\to$ `JumpReLU` 门限固化**：训练态使用跨 batch 全局 `BatchTopK` 保证激活配额稳定；训练结束后，调用 `solidify_jumprelu_thresholds(quantile=0.05)` 按历史正激活的 `0.05` 分位为每一维固化独立物理门槛 $\theta_j$。推理端逐 token 单步解码时无需凑 batch 排序，只需执行逐元素 `JumpReLU`：

$$f = \operatorname{ReLU}(\text{pre}) \odot \mathbb{I}[\text{pre} > \theta]$$

### 3.5 Step 3 Colab `L4` 实训胜出指标
在 `NVIDIA L4 (22.03 GiB)`（显存安全上限逼使每层 `d_sae=8192`，两 pass 并训、`11,761.55s`、`8.23 CU`）下，`level_4_qwen_scope_warmstart` 在双层全部获胜：
- **`L18`**：`FVU = 0.4425`，`Cos = 0.8594`，`spliced ΔCE = 0.2874`，`dead = 0.3199`，`B_delta yield = 89 @ 90.82% purity`
- **`L24`**：`FVU = 0.3517`，`Cos = 0.8916`，**`spliced ΔCE = 0.4644`**（相比 Step 1 现成 `Qwen-Scope` 的 `1.4040` 大幅降低 66.9%，通过 `<= 0.60` 门限），`dead = 0.2256`，`B_delta yield = 98 @ 89.91% purity`

---

## 4. 副炉：`SparseMetaFurnace` 设计与 Token 级池化铁律

本节对应 [meta_furnace.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/meta_furnace.py) 与 Option A 修复记录（[step3_route2b_furnace_findings.md](file:///Users/kael/.gemini/Projects/invoker/kb/step3_route2b_furnace_findings.md)）。

### 4.1 置换不变 Set Encoder 与“遮 7 留 3”训练
- **输入维度**：仅接收冻结 `PP-MSAE` 输出的纯风格子空间系数 $f_{\Delta} \in \mathbb{R}^{K \times d_{\Delta}}$（`4096` 维），与主干模型反传与交叉熵彻底解耦。
- **网络结构**：`Linear(d_delta, 256) + LayerNorm` $\to$ 2 层 **无任何位置编码（strictly NO positional encoding）** 的 `TransformerEncoder`（`nhead=4`、`dim_feedforward=512`、`GELU`、`norm_first=True`） $\to$ `Tanh` 注意力池化 $\to$ `Softplus` 非负水位头输出 $\hat{c}_u \in \mathbb{R}_{\ge 0}^{d_{\Delta}}$；同时预留可选的秩-4 语境条件门控：

$$\hat{c}_u^{\text{ctx}} = \hat{c}_u \odot \big(1 + \tanh((x_{\text{ctx}} V_{\text{gate}}) U_{\text{gate}}^\top)\big)$$

- **损失函数**：采用 `mask-7-keep-3`（`keep_k=3`, `target_m=7`）完形填空重建 + 跨作者对比学习：

$$\mathcal{L}_{\text{meta}} = 1.0 \cdot \operatorname{MSE}(\hat{c}_u, c_{\text{true}}) + 0.5 \cdot \big(1 - \cos(\hat{c}_u, c_{\text{true}})\big) + 0.25 \cdot \mathcal{L}_{\text{InfoNCE}}(\tau = 0.1)$$

### 4.2 实测结果与定位
在 `40` epochs、`79` train / `14` unseen val / `5` held-out 作者上的验证显示：`Top-1` 作者原型检索准确率在双层从 `7.14%` 提升 3 倍至 `21.43%`，`Top-5` 从 `35.71%` 提升至 `50.00%`；`L18` 原型余弦 `0.3858` 优于 `train_author_mean`（`0.1912`）与 `raw_3shot_mean`（`0.3829`），但 `L24` 原型余弦（`0.1125`）及 MSE 尚未全面击败全量均值。因此工程实践上，`SparseMetaFurnace` 仅在非退化前提下作 `[0.75, 1.35]` 区间调幅辅助，高保真制卡主力仍依靠目标文本自身的特征挖掘与 `p75` 标定。

### 4.3 Option A 核心物理铁律：先过 `JumpReLU`，再池化
> [!IMPORTANT]
> **严禁把段落平均隐状态 $\bar{h} = \frac{1}{T}\sum_t h_t$ 直接送入 `JumpReLU` SAE！**
> Token 级别的特定修辞峰会被长文本均值严重稀释，使投影幅度跌破 `JumpReLU` 物理阈值（`theta ≈ 2.8 @ L18`, `theta ≈ 6.8 @ L24`），在旧版本中曾将 `31/32` 的稀疏特征压成 `0`。正确流程必须**先对每一个非 Sink token 独立过一遍 `JumpReLU` 编码出 $f_t$，再在稀疏空间做聚合**。

---

## 5. 下游制卡：特征挖掘、`p75` 水位标定与合法软钳位

对应 [cartridge_exporter.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/cartridge_exporter.py) 导出与运行时注入逻辑：

### 5.1 风格区差异特征挖掘（`mine_b_delta_features_for_author`）
- 仅在 `B_delta` 后半区检索**正极性**候选特征（$\mu_{\text{pos}} - \mu_{\text{ctrl}} > 0$），按综合得分排序：

$$\text{Score}_j = \frac{\mu_{\text{pos}, j} - \mu_{\text{ctrl}, j}}{\sigma_{\text{ctrl}, j} + 10^{-6}} \cdot \ln\big(1 + \text{selectivity}_j\big), \qquad \text{selectivity}_j = \frac{\text{pos\_rate}_j}{\max(\text{ctrl\_rate}_j, 10^{-6})}$$

- 优先走严格过滤（`pos_rate >= 0.25` 且满足 `ctrl_rate < 0.15` 或 `selectivity >= 2.0`），并经 `deterministic_semantic_purity_prefilter` 与 `purity_judge` 踢掉仍可能泄漏人名/专有名词的特征，每层默认切出 `32` 路，切片仅 `~1.02 MiB`/层。

### 5.2 `p75` 正激活水位标定与 `group_b_threshold_band` 软钳位公式
- **物理水位标定**：`target_levels` 取目标样本中**严格正激活 token（$f > 0$）的第 `75` 百分位数（`p75`）**；自适应带宽 `band_width = max(band_sigma * std(pre), 0.05)`（默认 `band_sigma = 1.0`）。校准后三张代表卡带的 `target_levels` 均值（`L18 / L24`）分别为：`萧红` `5.046 / 13.258`、`沈复` `4.752 / 19.171`、`刘鹗` `4.605 / 18.373`。
- **运行时合法软钳位（`group_b_threshold_band`）**：在推理逐 token 前向流中，对所选 `32` 路特征按当前预激活 $\text{pre}$ 所处区间分三段调节：

$$\Delta f = \begin{cases} \alpha \cdot \text{target\_levels}, & \text{pre} > \theta \quad (\text{已激活区}) \\[6pt] \alpha \cdot \text{target\_levels} \cdot \left(0.25 + 0.75 \cdot \dfrac{\text{pre} - (\theta - \text{bw})}{\text{bw}}\right), & \theta - \text{bw} \le \text{pre} \le \theta \quad (\text{亚阈值软边界带}) \\[6pt] 0, & \text{pre} < \theta - \text{bw} \quad (\text{深静默区零干涉}) \end{cases}$$

- **残差范数硬安全阀**：将 $\Delta x_{\text{raw}} = \Delta f \, W_{\text{dec\_slice}}^\top$ 投回隐空间后，强制裁切单步扰动上限 $\|\Delta x\|_2 \le \gamma \|x\|_2$（推荐 `max_delta_ratio` $\gamma \in [0.15, 0.22]$）。实测本地 `Qwen3-8B` MLX `8-bit` 在该安全阀下 `WMT21 ppl_ratio = 1.0007 ~ 1.0079`、`rep4 <= 0.0021`。

---

## 6. 设计墓碑对照：为什么否决了早期朴素方案？

根据知识库审查（`rejected_designs_v2_review.md`），以下三种看似省事的设计在工程中已被永久封杀（Graveyard Anti-Patterns）：

1. **禁止全局 `softplus(c - f)` 托底（`DEPRECATED_CLAMP_MODES`）**：
   - 若对未激活（$\text{pre} \ll \theta$）的特征施加全局 `softplus` 正向推力，会导致 `100%` 的 token 在全部 `32` 个方向上同时叠加固定正向偏置——稀疏 SAE 在物理上会瞬间退化为一个**常数级稠密平移向量**，重新触发话题污染与困惑度爆炸。
2. **禁止无监督自由竞争槽位（不划分 `B_content` / `B_delta` + 无配对对比约束）**：
   - 无明确分区与正交/反聚类监督约束时，多个风格或概念槽位会自发坍缩成“题材/话题聚类器”（谁都去记“春天、雨夜、故乡”），完全丧失跨话题风格迁移能力。
3. **禁止“自编自裁判”（同套表示兼任配对挖掘机与评估裁判）**：
   - 如让 `rel_jepa` 同时负责挖掘 `PP-MSAE` 训练配对样本、又兼任最终生成评测的唯一打分器，必然构成循环论证；因此母炉离线特征筛选、独立 `StylometricJudge` 与 `WMT21 PPL` 必须各自解耦独立验证。
