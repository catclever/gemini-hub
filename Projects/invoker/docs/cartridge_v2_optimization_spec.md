# `LSA-Cartridge v2` 架构升级方案书（供 `Cartridge` 侧 Agent 落地执行）

- **目标仓库**：`/Users/kael/workbench/Cartridge`（Apple MLX 原生架构，`uv` 环境管理）
- **分工边界说明**：**本方案严格采用开源现成预训练 SAE（Off-the-shelf Pretrained SAE）** 完成 `Cartridge` 项目的端到端改造，**不包含从头训练 SAE 的任务**（自训定制 SAE 在另一独立研究项目中推进，未来仅通过标准权重接口与本项目对接）。

---

## 一、现状诊断：为什么 `Cartridge v1` 需要这次升级？

当前 `Cartridge v1`（见 [README.md](file:///Users/kael/workbench/Cartridge/README.md#L7-L35)、[play.py](file:///Users/kael/workbench/Cartridge/play.py#L84-L135)、[assembler.py](file:///Users/kael/workbench/Cartridge/pipeline/assembler.py#L69-L115)、[logic_trainer.py](file:///Users/kael/workbench/Cartridge/pipeline/logic_trainer.py#L39-L100)）已经搭好了极佳的 **“冻结底座 + 三层热插拔潜空间卡带（Style / Concept / Logic）”** 骨架与 MLX 类级 Monkey Patching 机制，但在核心算法上存在两个物理瓶颈：

1. **瓶颈 A · `Style` 层的稠密均值向量导致“话题串味”与“复读坍缩”**
   - 现状：[assembler.py](file:///Users/kael/workbench/Cartridge/pipeline/assembler.py#L85-L88) 在原始稠密残差流算单一均值差 `style_vector = mean_pos - mean_neg`，[play.py](file:///Users/kael/workbench/Cartridge/play.py#L107-L108) 在所有 Token 上无差别硬加 `out + s_coeff * s_vec`。
   - 缺陷：① 原始稠密空间存在**多义叠加（Superposition）**，当输入是残缺小样本且题材集中（例如几段样本碰巧都在谈“秋夜”或“古籍”）时，稠密均值差无法物理剥离残余的实体话题偏置；② 全位置恒定硬加破坏了句内虚词、标点与实词的自然激活起伏，稍调大 `style_coeff` 就会触发复读死循环（见 [play.py](file:///Users/kael/workbench/Cartridge/play.py#L235) 注释 `# Prevent repetition collapse`）。
2. **瓶颈 B · `Logic` 层的 One-Hot 交叉熵导致“背字面措辞”与“脱离词向量流形”**
   - 现状：[logic_trainer.py](file:///Users/kael/workbench/Cartridge/pipeline/logic_trainer.py#L58-L96) 冻结 36 层主干，用硬标签 `nn.losses.cross_entropy` 强迫输入层 20 个 Soft Tokens 拟合 49 条固定格式的 `Conclusion + Reason`。
   - 缺陷：One-Hot 损失惩罚一切合法的同义表达，迫使 20 个软词元把容量浪费在死记硬背训练样本句式上，且梯度穿过深层冻结网络后易使软词元模长暴涨、异化为脱离自然语言流形的对抗脉冲，泛化到日常新问题时失灵。

---

## 二、`LSA-Cartridge v2` 整体升级蓝图

```mermaid
flowchart TD
    subgraph Offline["离线制卡管线 (pipeline/)"]
        M1["style_miner.py\n提取原句 + 生成同话题干瘪白话负例"] --> SAE["现成预训练 SAE 编码解剖\n计算稀疏激活差分 Δf = mean(f_pos) - mean(f_neg)"]
        SAE --> Sieve["特征分拣与子字典切片 (assembler.py)\n剔除具象实体/话题轴, 仅导出 Top-M 协同修辞特征切片\n产出 style_sae_slice.safetensors (~500KB)"]

        M3["logic_miner.py\n抽取世界观法则 + Self-Study 合成日常跨场景问答"] --> TLogit["阶段 1: 冻结 Teacher 挂完整世界观跑前向\n离线缓存 Top-128 软目标 Logits"]
        TLogit --> KD["阶段 2: logic_trainer.py\n单模型 @mx.compile 最小化 KL 散度 + 模长流形正则\n产出 logic_prompt.safetensors (20 Soft Tokens)"]
    end

    subgraph Runtime["MLX 极速热插拔推理 (play.py / evaluate.py)"]
        Sieve ==> HookS["深层 MLX Class Hook: 保留重构误差 e 的 Soft Clamping\nx' = x + sum(Delta_f_i * w_dec_i)"]
        KD ==> HookL["输入层 Embed Hook: 注入 KL 蒸馏后的自然流形 Soft Tokens"]
    end
```

---

## 三、分模块详细改造规范

### 模块 1：`Style` 层升级 —— 现成预训练 SAE 解剖 + 子字典切片 + Soft Clamping

#### 1.1 基座与现成预训练 SAE 选型对齐（主力底座待 Alchemy Step 1 实测决定）
> [!NOTE]
> **2026-11-21 修订**：原文“已拍板 `Qwen3.5-9B-8bit` 为主力底座”为历史遗留口径，**已作废**。主力底座改由 `alchemy/sae_forge` Step 1 三基座横向体检（`Qwen3-8B` / `Qwen3.5-9B` / `Gemma 4`）按预注册量化协议**平等对比**后决定；Cartridge 侧须通过与 alchemy 共用的 `BackboneAdapter` 接口挂载，切换底座无需重写 Hook。下文以 `Qwen3.5-9B` 为**示例**说明挂载细节。

无需引入重型 PyTorch `sae-lens` 运行时，直接编写轻量加载器 `pipeline/libs/sae_loader.py` 从 HuggingFace 拉取 `.safetensors` / `.sae.pt` 权重转为 `mlx.core.array`：
- **示例组合（`Qwen3.5-9B`，最终以 Step 1 冠军为准）**：
  - **MLX 推理底座**：`mlx-community/Qwen3.5-9B-8bit`（32 层，`d_model = 4096`；**严禁使用 4-bit 量化版**以免深层残差流方向漂移，8-bit 与 bf16 残差流余弦相似度 > `0.998`）。
  - **官方现成 SAE**：**`Qwen-Scope`** 套件中的 `Qwen/SAE-Res-Qwen3.5-9B-Base-W64K-L0_50`（或 `L0_100`，`d_sae = 65536`，按层提供 `layer{n}.sae.pt`）。
  - **混合注意力选层铁律**：`Qwen3.5-9B` 采用 `3:1` 混合注意力架构（每 4 层为 `3× Gated DeltaNet 线性层 + 1× Full Attention 全注意力层`）。**只允许挂载在 60%–75% 深度处的全注意力锚点层 Block 输出端**：**`Layer 19`（62.5% 深度，主导思想归因）** 或 **`Layer 23`（75.0% 深度，主导修辞句法）**，避开携带 `ArraysCache` 递归状态的线性层。
- **轻量备选组合（仅用于极低内存快速冒烟测试）**：`google/gemma-2-2b-it` + 官方 **Gemma Scope**。

#### 1.2 离线特征解剖与“去话题偏置”分拣（升级 [assembler.py](file:///Users/kael/workbench/Cartridge/pipeline/assembler.py)）
1. **同话题对比稀疏激活**：直接复用 [style_miner.py](file:///Users/kael/workbench/Cartridge/pipeline/style_miner.py#L51-L70) 已有的 `(positive 原句, negative 同事实干瘪白话句)` 成对样本，提取目标层残差流隐状态（注意：从“仅取句末单 Token”升级为**整句非特殊 Token 序列激活**，以便同时捕捉句中虚词反讽与句末标点留白），送入预训练 SAE 编码器得到稀疏特征激活 $\mathbf{f} \in \mathbb{R}^{d_{\text{sae}}}$。
2. **三道滤网剥离具象实体偏置**：
   - **滤网 ① · 同话题差分对冲**：计算每个特征维度 $i$ 在正负样本上的条件均值差与激活频率差：
     $$\Delta \mu_i = \bar{f}_{i, \text{pos}} - \bar{f}_{i, \text{neg}}, \qquad \Delta p_i = P(f_{i, \text{pos}} > 0) - P(f_{i, \text{neg}} > 0)$$
     因为正负句包含相同的具象名词（如“秋夜”、“玫瑰”、“古籍”），纯实体特征的 $\Delta \mu_i \approx 0$ 会被第一轮直接对冲筛除。
   - **滤网 ② · 跨样本一致性过滤**：剔除只在单一残片句子中偶发脉冲的特征（要求在至少 $\ge 25\%$ 的正样本中激活），确保提取的是贯穿全局的风格基底而非单句偶然词汇。
   - **滤网 ③ · LLM / Neuronpedia 语义终审（剔除漏网话题词）**：对初筛 Top-100 候选特征，收集其在样本（或背景语料）中激活最高的 Top-5 片段，调用 `pipeline/libs/llm_client.py` 批量分类为 `COGNITION_RHETORIC_SYNTAX`（如冷峻反讽、克制悲悯、短句留白、通感比喻）vs `CONCRETE_ENTITY_TOPIC`（具体景物、人名、时代器物），**硬性剔除一切实体与话题特征**，最终保留 **$M$ 个（建议 $16 \sim 48$ 个）协同风格特征簇 $\mathcal{F}_{\text{style}}$**，并记录各自在正样本激活时的目标参考水位 $c_i$（如正样本非零激活的 $75\%$ 分位数）。

> [!TIP]
> **极致工程优化 —— 子字典切片打包（Sub-Dictionary Slicing）**：
> 选定这 $M \approx 32$ 个特征下标 $\mathcal{F}_{\text{style}}$ 后，**千万不要把完整的几百 MB 预训练 SAE 塞进卡带**！
> 在 `assembler.py` 末尾直接对 SAE 权重矩阵做行列切片：
> - 编码子矩阵 `W_enc_slice = W_enc[F_style, :]`（形状 `[M, d_model]`）及偏置 `b_enc_slice`、门限 `theta_slice`（若源 SAE 为 TopK 型，离线在通用语料上统计每个入选特征进入全局 Top-K 时的经验激活阈值固化为 `theta_slice`，推理期即可等价退化为逐元素 JumpReLU）；
> - 解码子矩阵 `W_dec_slice = W_dec[:, F_style]`（形状 `[d_model, M]`，确保每列已做 $L_2$ 单位化）；
> - 目标水位向量 `target_levels = c[F_style]`（形状 `[M]`）。
> 全部打包为 `style_sae_slice.safetensors`，体积仅 **`~500 KB`**，推理期只做一次 `[B, L, d_model] @ [d_model, M]` 微型矩阵乘，零显存负担、零延迟！

#### 1.3 推理期保留残差误差的 Soft Clamping Hook（升级 [play.py](file:///Users/kael/workbench/Cartridge/play.py#L105-L114)）

> [!WARNING]
> **2026-11-21 修订**：下方 `α·softplus(c − f)` 公式在稀疏特征未激活的约 95% token 上 `f = 0`，`Δf ≈ αc` 为常数，**会退化为 v1 的全局常数风格向量**，已列入反模式（`kb/graveyard/rejected_designs_v2_review.md`）。落地时改用以下方案之一或组合，具体由 Alchemy Step 1 四组对照实测决定：
> - **A · 仅放大已激活特征**：`f' = f·(1+α)`，仅当 `f > 0`；
> - **B · 门限邻域托底**：仅当 `θ − δ < z ≤ θ` 时推向 `c`；
> - **C · 位置先验掩码**：`m_clamp` 仅在标点 / 虚词 / 转折词位置开启。
> 下文“软托底不封顶”“跳过控制 Token”“保留重构误差 e”“增量限幅”等工程保护细节仍然有效。
沿用 `Cartridge` 现有的 **MLX 类级 `__call__` Monkey Patching** 规范（切勿改用实例级绑定以免触发 MLX 树遍历异常），将原本粗暴的 `out + s_coeff * s_vec` 替换为**保留重构误差项 $\mathbf{e}$ 的软下界托底钳制**：

$$\mathbf{z} = \mathbf{x}\mathbf{W}_{\text{enc,slice}}^\top + \mathbf{b}_{\text{enc,slice}}, \qquad \mathbf{f} = \mathbf{z} \odot \mathbb{I}(\mathbf{z} > \boldsymbol{\theta}_{\text{slice}})$$
$$\Delta \mathbf{f} = \alpha \cdot \operatorname{softplus}(\mathbf{c} - \mathbf{f}) \odot \mathbf{m}_{\text{clamp}}, \qquad \mathbf{x}' = \mathbf{x} + \Delta \mathbf{f}\,\mathbf{W}_{\text{dec,slice}}^\top$$

**三个防崩保护细节**：
1. **软托底不封顶 + 增量上限夹断**：用 `mx.logaddexp(0.0, beta * (c - f)) / beta` 平滑托底——当原模型在某处已自然激发出足够强的修辞（$f_i \ge c_i$）时几乎不干预，只在风格衰减时轻推；同时对单步总修正模长做安全限幅 $\|\Delta \mathbf{x}\|_2 \le \gamma \|\mathbf{x}\|_2$（如 $\gamma = 0.25$），彻底根绝复读坍缩。
2. **跳过特殊控制 Token**：对 `<bos>`、`<|im_start|>`、`<|im_end|>`、`<start_of_turn>` 等模板控制位设置掩码 `m_clamp = 0`（特别是 Prefill 阶段只建议在最后若干上下文 Token 或仅在自回归解码步开启钳制，防止破坏指令遵循）。
3. **100% 保留重构误差 $\mathbf{e}$**：上述公式直接在原隐状态 `x` 上累加 `Delta_f @ W_dec_slice.T`，完全绕过了完整 SAE 重构损失，基座原有的世界知识与推理智商毫发无损。

---

### 模块 2：`Logic` 层升级 —— 从 One-Hot 交叉熵改为“同底座离线 Top-K KL 蒸馏”

#### 2.1 数据增广：从固定模板扩展为多样化日常追问（升级 [logic_miner.py](file:///Users/kael/workbench/Cartridge/pipeline/logic_miner.py)）
在抽取出 `logic_store.json` 的核心世界观法则后，让 LLM 自动生成 $100 \sim 300$ 个**脱离原著角色名与字面场景的日常开放式困境提问** $\{q_k\}$（例如针对“驯养即责任”法则，生成关于友情、工作选择、养宠物、时间投入等现代日常提问），消除训练句式过拟合。

#### 2.2 两阶段单机显存友好的 Teacher-Student KL 蒸馏（重构 [logic_trainer.py](file:///Users/kael/workbench/Cartridge/pipeline/logic_trainer.py)）
为了避免在 Mac 上同时加载两份 8B 模型撑爆内存，采用**“先离线缓存 Teacher Top-K 分布，再单模型训练 Soft Tokens”**的两阶段流水线：

1. **阶段 A · Teacher 软分布采集（免梯度前向）**：
   - 将世界观核心法则摘要拼入 System Prompt 作为 Teacher 上下文 $C_{\text{worldview}}$，让冻结底座对每个问题 $q_k$ 自然生成一段符合该世界观但不提原著专有名词的回答 $y_k$；
   - 记录回答区间每个 Token 位置的 **Top-128 Logits 数值及其 Token ID**（形状 `[seq_len, 128]`，`float16` + `int32`，200 条样本缓存仅约 `15 MB`）。
2. **阶段 B · Student 软提示 KL 训练（`@mx.compile` 加速）**：
   - **流形内初始化**：不再使用纯随机高斯白噪声，改从世界观摘要的核心词真实 `embed_tokens` 中采样/分段池化初始化 `soft_prompt`（形状 `[num_soft_tokens, dim]`），使其天然位于模型的合法词嵌入球面上。
   - **KL 散度 + 模长流形约束损失**：Student 输入仅包含 `[20个SoftTokens] + q_k + y_k`（无 $C_{\text{worldview}}$），在回答区间对应的 Top-128 候选集上最小化带温度系数 $T=2.0$ 的前向 KL 散度，并附加温和的词向量模长锚定正则：
     $$\mathcal{L} = T^2 \cdot D_{\text{KL}}\Big(\operatorname{softmax}\big(\mathbf{z}_T^{(128)} / T\big) \;\Big\|\; \operatorname{softmax}\big(\mathbf{z}_S^{(128)} / T\big)\Big) + \lambda_{\text{norm}} \frac{1}{N}\sum_{t=1}^{N}\big(\|\mathbf{p}_t\|_2 - r_0\big)^2$$
     （其中 $r_0$ 为底座词表 `embed_tokens.weight` 的平均行向量 $L_2$ 模长，$\lambda_{\text{norm}} \approx 10^{-2}$ 防止软向量模长爆炸成对抗脉冲。）

---

### 模块 3：配置卫生、向后兼容与三维量化评测（升级 [evaluate.py](file:///Users/kael/workbench/Cartridge/pipeline/evaluate.py)）

1. **凭证脱敏（优先处理）**：将当前 [config.yaml](file:///Users/kael/workbench/Cartridge/pipeline/config.yaml#L3) 中硬编码的 `api_key` 改为从环境变量 `CARTRIDGE_LLM_API_KEY`（或 `.gitignore` 保护的 `.env`）读取。
2. **`manifest.json` 升级至 v2 并兼容 v1（支持单层或 `Layer 19 + Layer 23` 双锚点切片）**：
   ```json
   {
     "version": "2.0",
     "name": "秋夜残卷_去偏版",
     "base_model": "mlx-community/Qwen3.5-9B-8bit",
     "framework": "mlx",
     "style": {
       "type": "sae_soft_clamp",
       "layers": [19, 23],
       "files": {
         "19": "thought_L19_sae_slice.safetensors",
         "23": "style_L23_sae_slice.safetensors"
       },
       "num_features_per_layer": 32,
       "clamp_mode": "softplus_floor",
       "max_delta_ratio": 0.25
     },
     "concept": { "layers": [7], "file": "keyword_patch.safetensors", "mode": "lexical_match_only" },
     "logic": { "file": "logic_prompt.safetensors", "num_soft_tokens": 20, "trained_via": "kl_distillation" }
   }
   ```
   *（注：将 `Concept` 默认从无差别全局注入 `global_concept1_vector` 改为仅命中特定象征词时局部触发，或默认系数调为 `0.0`，避免污染跨领域无关对话。）*
3. **`evaluate.py` 新增三项硬指标（对比 Base vs Cartridge v1 RepE vs Cartridge v2 SAE+KL）**：
   - **话题泄漏率（Topic Leakage Rate，越低越好）**：针对从含明显意象（如“秋夜/古籍”或“玫瑰/沙漠/星球”）样本提取的卡带，在 30 道完全无关的现代场景测试题（如代码职场、做菜、地铁通勤）上统计原样本高频实体词出现率，目标趋近 **`0%`**。
   - **复读坍缩率（4-gram Repetition Rate）**：移除人工截断保护后连续生成 256 Token，统计重复 4-gram 占比，验证高系数下不再发生复读死循环。
   - **LLM 盲评风格与哲理胜率**：调用裁判模型在隐藏模型标签的前提下对修辞神韵与逻辑自然度做 Pairwise 盲评。

---

## 四、建议那边 Agent 的落地执行顺序

1. **Step 1（环境与安全）**：清理 `pipeline/config.yaml` 明文密钥，确认测试基座与配套现成 SAE 权重（建议先用轻量模型如 `gemma-2-2b-it` + Gemma Scope 或本地已有 Qwen 配套 SAE 跑通全链路）。
2. **Step 2（实现 SAE 桥接与 Style v2）**：新建 `pipeline/libs/sae_loader.py`，改造 `pipeline/assembler.py` 支持 `--style_mode sae` 导出 `style_sae_slice.safetensors` 与可读的特征审计清单 `style_features_report.json`（方便人工一眼检视留下的 32 个特征分别是什么含义）。
3. **Step 3（升级播放器 Soft Clamping）**：更新 `play.py` 的 `LayerType.__call__` Hook，支持 `/style` 动态调节软钳制系数 $\alpha$，并与旧版 `v1` 卡带同台运行 `compare.py` 直观对比。
4. **Step 4（重构 Logic KL 蒸馏）**：升级 `pipeline/logic_trainer.py` 为两阶段 Top-128 KL 散度蒸馏 + 词表流形模长约束。
5. **Step 5（跑通三维基准测试）**：更新 `pipeline/evaluate.py`，输出 `v1 (RepE + CE)` vs `v2 (SAE Slice + KL)` 对照评测表。
