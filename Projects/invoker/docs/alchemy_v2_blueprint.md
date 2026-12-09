# `Alchemy v2`（`Athanor-Furnace`）定稿工程蓝图：双轨松前置 × 三基座实测 × 100% 真实人类语料

> [!IMPORTANT]
> **v2.1 修订（2026-11-21）—— 以下条目覆盖本文原文，冲突时以本框为准：**
> 1. **路线图**：`Step 0.5` 可行性预检（Task #008）→ `Step 1` 三基座**平等**量化对比（预注册协议，Task #003）→ **Go/No-Go** → `Step 3`（Lite 或全量 `PP-MSAE` 消融阶梯，Task #005）。`Step 2 rel_jepa` 改为**并行研究线，移出关键路径**（Task #004）。
> 2. **rel_jepa**：固定四子空间 + EM 自举 → **`SubspaceBank`（Content + Style + Residual 起步，有监督；新监督到位再 +ΔK 生长；单句门控 `g_k(x)`）**。禁止同时担任配对挖掘机与评测裁判。
> 3. **Step 3 数据主路径**：作者/译者 ID + 语义反聚类 + Tier-A 多译本对齐（Task #009）；激活在线流式生成，不落盘缓存。
> 4. **语料分级**：Tier-A 公开可复现为主力；Tier-B 仅限公主本地提供的私藏文件，严格 gitignore 隔离。
> 5. **Soft Clamp**：禁用对未激活特征的全局 `softplus(c−f)` 托底（见 Cartridge 规范 §1.3 修订）。
> 6. **基座**：L19/L23 语义不预设，Step 1 扫描全部 `full_attention` 层；主力基座由 Step 1 数据决定。
>
> 依据：[alchemy_v2_design_review.md](file:///Users/kael/.gemini/Projects/invoker/docs/alchemy_v2_design_review.md) · [multi_translation_corpus_survey.md](file:///Users/kael/.gemini/Projects/invoker/docs/multi_translation_corpus_survey.md) · `kb/alchemy_dual_track_architecture.md`（v2.1）

- **统一根工作区**：`/Users/kael/workbench/magician`（统一根目录 `git init`，保留 `alchemy/` 历史脚本、`goblins/`、`golemry/` 不动）
- **硬件拓扑**：本地 **64GB 统一内存 Mac（Apple MLX，可直跑 8B/9B/12B `8-bit` 及 `bf16` + 本地小模型 PoC）** + **Colab Pro（L4 24G / A100，重度激活提取与全量炼炉）**
- **数据底线（路线 2B 铁律）**：**彻底禁止使用 LLM 正向合成“哲学随笔/虚拟人设正例”**（严防 AI 腔同质化污染审美与思维流形）；所有正例训练语料 **100% 来自真实人类多作者文本**。

---

## 一、双轨松前置总体架构（不强求硬融，渐进接力 + 优雅降级）

```mermaid
flowchart TD
    subgraph Step1["Step 1 · 三基座现成 SAE 横向体检 (1 天 · 64GB Mac MLX · 零前置)"]
        B1["Qwen3-8B (36L 纯血 Dense)\nQwen-Scope L20/L26"]
        B2["Qwen3.5-9B (32L 3:1 混合)\nQwen-Scope L19/L23 全注意力锚点"]
        B3["Gemma 4 (5:1 滑窗+PLE)\ndecoderesearch/gemma-4-saes"]
        B1 & B2 & B3 --> Adapter["统一 BackboneAdapter + 真实中文名家残稿盲测\n产出三基座中文单义性/软钳制手感评分表 -> 选出冠军底座"]
    end

    subgraph Step2["Step 2 · 任务二: alchemy/rel_jepa (前置上游引擎 · 64GB Mac 本地 PoC)"]
        J1["Stage 1 小样本锚定 (少量真实平行评注 + 手挑跨界同构对)\n硬立 4 正交子空间: Fact / Causal / Stance / Style"] --> J2["Stage 2 EM 吃 100% 真实野生中文文本\nL_rel 条件对比 + SIGReg 防坍缩 + HSIC 跨空间正交"]
        J2 --> Router["产出关系路由器 R(z_i, z_j)\n功能 ① 免 LLM 野生黄金配对挖掘机\n功能 ② 零偏见解耦评测客观裁判"]
    end

    subgraph Step3["Step 3 · 任务一正式版: alchemy/sae_forge (Colab 炼大炉 -> Mac MLX 产卡)"]
        Adapter --> Winner["锚定 Step 1 胜出冠军基座"]
        Router -. "松前置供弹 (若局部未收敛则优雅降级为 作者ID + 语义反聚类)" .-> Data2B["路线 2B 纯真实人类跨话题配对库"]
        Winner & Data2B --> PPMSAE["Stage A: 分区套娃 BatchTopK SAE (PP-MSAE)\n前 16K B_content 锁死同事实均值 | 后 16K B_delta 吃纯思想/修辞残差 Δ"]
        PPMSAE --> Furnace["Stage B: 稀疏元丹炉 (Sparse Meta-Furnace)\n纯稀疏空间遮 7 留 3 完形填空 (零交叉熵, 免 9B 反传)"]
        Furnace ==> Slice["本地 Mac MLX (<50ms) 导出 Cartridge v2 标准切片:\nthought_sae_slice.safetensors + style_sae_slice.safetensors"]
    end
```

---

## 二、三基座物理契约与避坑矩阵（`BackboneAdapter` 统一抽象）

| 候选底座 | 架构形态 | 推荐挂载层（思想 / 修辞） | 现成对标 SAE | 专属避坑铁律 |
| :--- | :--- | :--- | :--- | :--- |
| **`Qwen3-8B`** | 36 层纯标准 Dense GQA（`d=4096`） | `Layer 20`（~56%） / `Layer 26`（~72%） | `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50` | **零架构暗礁**；Colab 零额外 C++/Triton 算子编译；与 `Cartridge v1` 同底座。 |
| **`Qwen3.5-9B`** | 32 层 `3:1` 混合（3× Gated DeltaNet + 1× Full Attention，`d=4096`） | **`Layer 19`**（62.5%） / **`Layer 23`**（75.0%） | `Qwen/SAE-Res-Qwen3.5-9B-Base-W64K-L0_50` | **严禁挂载线性递归层**，只挂 `full_attention` 锚点层 Block 输出；Colab 需装 `causal-conv1d` + `fla`。 |
| **`Gemma 4`** (`E4B` / `12B`) | `5:1` 混合（5× `sliding_attention` + 1× `full_attention`） | 中后部 `full_attention` 层 | `decoderesearch/gemma-4-saes`（Matryoshka） | 注意每层 `layer_scalar` 门控与 `E4B` 的 `PLE` 逐层嵌入稀释效应。 |

> [!IMPORTANT]
> **跨端精度与 Sink 清洗统一铁律**
> 1. **Colab ↔ Mac MLX 防量化漂移**：Colab 用 `bf16` 提取激活与训练；64GB Mac 本地 MLX 统一跑 **`8-bit` 或 `bf16`**（严禁使用 `4-bit` 量化版做 SAE 软钳制）。
> 2. **Attention Sink 过滤**：采集残差流时硬性屏蔽序列前 2 位控制符（`<bos>` / `<|im_start|>`）及模长超过同层中位数 `5×` 的离群点；完整保留句中标点（`，`、`——`）与转折虚词（继承 `alchemy/token_analysis` 实测规律）。

---

## 三、双轨详细设计

### 轨道二（前置上游引擎）：`alchemy/rel_jepa/` —— 正交四子空间关系型 JEPA

1. **四维显式正交潜空间**：编码器输出 $z = E(x) \in \mathbb{R}^D$ 切分为 4 个等宽正交通道：
   - $z^{(1)}$ **事实状态（Fact）**：具体时间、人物、场景、客观事件；
   - $z^{(2)}$ **因果拓扑（Causal Topology）**：跨领域动力学同构结构（如“早高峰并线拥堵 ≈ 网络协议锁竞争”）；
   - $z^{(3)}$ **利益立场（Stance）**：价值归因、情绪偏向、讽刺/悲悯视角；
   - $z^{(4)}$ **修辞语体（Style）**：句法节奏、虚词冷暖、长短句留白（“镜头参数”）。
2. **条件预测器与联合损失**：
   - 轻量关系路由器 $R(z_i, z_j) \to y_{ij} \in [0, 1]^4$；对非对称推进/反转引入受关系向量 $r_k$ 调制的预测器 $P(z_i^{(k)}, r_k)$；
   - **子空间条件对比损失**（仅在共享维度拉近、非共享维度推开）：
     $$\mathcal{L}_{\text{rel}} = \sum_{k=1}^{4} \Big[ y_{ij}^{(k)} \big\| P(z_i^{(k)}, r_k) - z_j^{(k)} \big\|_2^2 + (1 - y_{ij}^{(k)}) \max\big(0, \gamma - \| z_i^{(k)} - z_j^{(k)} \|_2\big)^2 \Big]$$
   - **防坍缩与跨空间物理隔离**：每个子空间内部施加 **SIGReg（各向同性高斯正则）** 防止表征坍缩；跨子空间施加协方差范数 / **HSIC 正交惩罚** $\mathcal{L}_{\text{orth}} = \sum_{k \neq m} \|\operatorname{Cov}(z^{(k)}, z^{(m)})\|_F^2$。
3. **两阶段训练与防坍缩守门**：
   - **Stage 1（小样本锚定）**：用极少量人工精选/真实人类平行样本（同历史典故或新闻事件的不同真实名家评注 + 少量手挑跨界同构对，拒绝 AI 批量造假）钉住 4 个子空间坐标轴；
   - **Stage 2（野生数据 EM 自举）**：输入海量 100% 真实野生中文文本，E 步由路由器推断局部共鸣维度，M 步仅更新共鸣子空间梯度；附带**路由熵监控与温度退火**，防止路由器坍缩为全 1 或全 0。

---

### 轨道一（生成与卡带线）：`alchemy/sae_forge/` —— 路线 2B 分区套娃 SAE × 稀疏元丹炉

1. **100% 真实人类多作者数据源（路线 2B）**：
   - **灵魂核心池（300–500 位真实作者纵向档案）**：公版中国现当代名家散文/杂文/书信/日记 + 经典思想家优质中文译本 + 真实深度专栏/长评/播客逐字稿 + 公主私藏书单。
   - **语言基底池（防 32K 字典过拟合）**：开源真实多作者中文文学与长文本语料库。
   - **零 LLM 改写内容/灵魂分离**：
     - 首选接入 **轨道二 `rel_jepa` 路由器** 挖掘的“同事实异语体”与“异事实同语体/同立场”真实配对；
     - 降级兜底方案：按真实作者 ID + 语义向量（如 `BGE-M3`）反聚类构造“同话题不同作者均值基底 vs 同作者跨话题共有激活残差”。
2. **Stage A · 分区套娃自编码器（`PP-MSAE`）**：
   - 字典总宽 `32,768`（`8×`，权重约 `1.0 GB`）= 前 `16,384` 维 **内容区 $\mathcal{B}_{\text{content}}$**（由官方 `Qwen-Scope` 高活跃方向热启动）+ 后 `16,384` 维 **灵魂区 $\mathcal{B}_{\Delta}$**（两级套娃 BatchTopK：`2,048` 粗原型头 $k_c=8$ + `16,384` 细修辞全集 $k_f=24$ + AuxK 复活死特征），训练末尾固化推理期逐元素 JumpReLU 门限 $\boldsymbol{\theta}$。
3. **Stage B · 稀疏元丹炉（`Sparse Meta-Furnace`）**：
   - 完全在冻结 `PP-MSAE` 抽出的纯净 $\mathcal{B}_{\Delta}$ 稀疏向量表上训练（免 9B 主干反传、彻底告别交叉熵，体积 ~`25 MB`，Colab `15 分钟` 收敛）：
   - 置换不变 Set Encoder 对真实作者的跨话题真实段落做 **“遮 7 留 3”** 完形填空 + 跨话题硬样本 InfoNCE，输出静态补全水位 $\hat{\mathbf{c}}_u$ 与可选的秩-4 语境条件触发门控，无缝导出 `Cartridge v2` 标准 `.safetensors` 切片。

---

## 四、目录规划与分步看板任务映射

```text
/Users/kael/workbench/magician/
├── .gitignore                        # 严格忽略 .safetensors / .pt / 激活缓存 / 语料分片 / .env
├── alchemy/
│   ├── (保留全部历史 2024-2025 脚本不动)
│   ├── common/                       # 公共配置、双 Provider LLM 工具 (仅按需辅助清洗/评测)
│   ├── sae_forge/                    # [轨道一] 三基座 BackboneAdapter / PP-MSAE / Sparse Meta-Furnace / MLX 产卡
│   └── rel_jepa/                     # [轨道二] 正交四子空间编码器 / 关系路由器 / SIGReg+HSIC / EM 自举 PoC
├── goblins/
└── golemry/
```

**执行里程碑（已同步拆入 `invoker` 看板）**：
- **Step 0**：统一根仓库 Git 初始化、`.gitignore`、`IRON_RULES.md` 与 `kb/` 知识沉淀；
- **Step 1（Task #003）**：`sae_forge` 三基座（`Qwen3-8B` / `Qwen3.5-9B` / `Gemma 4`）现成 SAE 横向体检脚本与中文名家样本实测报告；
- **Step 2（Task #004）**：`rel_jepa` 64GB Mac 本地正交四子空间 + EM 自举 PoC；
- **Step 3（Task #005）**：合龙上 Colab 炼制冠军基座的路线 2B `PP-MSAE` + 稀疏元丹炉，并接轨 [cartridge_v2_optimization_spec.md](file:///Users/kael/.gemini/antigravity/brain/d99b2b3e-b480-403e-91ae-f1848e297f3b/cartridge_v2_optimization_spec.md) 盲评验收。
