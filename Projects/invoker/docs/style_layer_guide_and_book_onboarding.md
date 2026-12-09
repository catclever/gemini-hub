# Style Layer 训练原理、产物使用指南与单书拓展 / 认知层演进探讨

> [!NOTE]
> 本文档总结了 Task `#005`（Route 2B SAE 母炉训练 + Option A `p75` 物理水位校准与 Apple Silicon MLX `8-bit` 验证）的完整工程闭环，并结合 **“如何零重训新增一位作者 / 一本书”** 与 **“从作者级 Style 走向书级 Cognition (`Logic` 层)”** 给出结构化架构参考。
> 如需深入阅读**母炉本身（`PP-MSAE` × `SparseMetaFurnace`）的数学公式、损失函数、流形几何与防污染红线**，请见姊妹文档：[mother_furnace_training_design.md](file:///Users/kael/.gemini/Projects/invoker/docs/mother_furnace_training_design.md)（展示副本：[mother_furnace_training_design.md](file:///Users/kael/.gemini/antigravity/brain/f0cb5440-c89b-443e-a922-480d7509bf7f/mother_furnace_training_design.md)）。

---

## 1. Style Layer 是怎么训练出来的？

我们做的不是直接对大模型做 LoRA 微调，而是**先锻造通用的文学稀疏自编码器“母炉”（SAE Mother Furnace），再从母炉里为每位目标作者/书目“切片制卡”（Cartridge Slicing）**。这样母炉只需训练一次，后续新增作者或单本书无需重新训练 `Qwen3-8B` 或重炼母炉。

```mermaid
flowchart LR
    A["文学训练语料 + 维基负对照 + 反聚类配对"] --> B["Colab L4 (BF16) 流式抽取 Qwen/Qwen3-8B L18 & L24 激活"]
    B --> C["训练通用 SAE 母炉 (pp_msae, d_sae=8192, level_4_qwen_scope_warmstart)"]
    C --> D["SparseMetaFurnace 3-shot 原型迁移预热"]
    D --> E["差异特征挖掘 mine_b_delta_features_for_author (作者/书 vs 维基负对照)"]
    E --> F["Option A p75 正激活水位标定 + export_cartridge_v2_card"]
    F --> G["Cartridge v2 风格卡带 (L18 thought + L24 style + manifest.json)"]
    G --> H["Apple Silicon MLX 8-bit 本地推理注入 (CartridgeSliceHook)"]
```

### 1.1 训练底座与数据规模
- **基座模型**：`Qwen/Qwen3-8B`
  - **母炉锻造环境**：Colab `NVIDIA L4 (22.03 GiB)`，`BF16` 精度（Step 3 全量运行 `task-2399` 耗时 `11,761.55s`，消耗 `8.23 CU`，加上初始上传超时共计 `9.00 CU`）。
  - **本地制卡与推理验证环境**：Apple Silicon MLX `8-bit`（`8.500 bpw`）。
- **挂钩层位**：`L18`（中高层语义/句法意图倾向 `thought_L18`）与 `L24`（中晚层文风与修辞倾向 `style_L24`）。
- **语料规模**（[secular_literary_corpus_spec.md](file:///Users/kael/.gemini/Projects/invoker/docs/secular_literary_corpus_spec.md)）：
  - `literary_passages_train.jsonl.gz`：`91,821` 段文本，覆盖 `110` 位作者
  - `negative_control_wikipedia.jsonl.gz`：`35,000` 段维基负对照文本（用于剔除通用百科语义、保留纯粹文体差异）
  - `secular_style_anticluster_pairs.jsonl.gz`：`120,000` 对反聚类样本
  - `literary_passages_eval_heldout.jsonl.gz`：`2,241` 段保留测试文本（`6` 位 held-out 作者：`丰子恺`、`刘鹗`、`庐隐`、`归有光`、`沈复`、`萧红`）

### 1.2 母炉训练（Route 2B）
- 每个目标层（`L18` / `L24`）使用 `d_sae = 8192` 的稀疏自编码器，流式扫描 `4,005,032` tokens / pass × 2 passes。
- 多方案竞速中，`level_4_qwen_scope_warmstart` 在双层同时胜出：
  - **`L18`**：`FVU = 0.4425`，`Cos = 0.8594`，`spliced ΔCE = 0.2874`，`dead = 0.3199`，`B_delta yield = 89 @ 90.82% purity`
  - **`L24`**：`FVU = 0.3517`，`Cos = 0.8916`，`spliced ΔCE = 0.4644`（相较 Step 1 的 `1.4040` 大幅改善），`dead = 0.2256`，`B_delta yield = 98 @ 89.91% purity`
- 同时训练了跨作者元炉 `SparseMetaFurnace`（`40` epochs，`79` train / `14` unseen val / `5` heldout）：
  - Top-1 检索命中率从 `7.14%` 提升至 `21.43%`（3 倍），Top-5 从 `35.71%` 提升至 `50.00%`；`L18` 原型余弦 `0.3858` 优于 `train_author_mean`（`0.1912`）与 `raw_3shot_mean`（`0.3829`），但 `L24` 原型余弦（`0.1125`）及 MSE 尚未全面击败基线，因此目前**高精度卡带仍建议直接对目标文本抽激活并切片，而非纯靠 3-shot 零样本猜测**。

### 1.3 Option A `p75` 物理水位修复（从 `0.05` 假水位到真实激活）
- 初版导出在本地 MLX `8-bit` 下出现过所有特征目标水位被压到 `0.05` 兜底值、注入几乎无效的问题。
- 在 `main@04def96` 修复后（[cartridge_exporter.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/cartridge_exporter.py)、[colab_step3_runner.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/colab_step3_runner.py)、[mlx_card_eval.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/mlx_card_eval.py)）：
  - `SparseMetaFurnace` 潜在编码切换为 token 级 `JumpReLU` 池化；
  - `target_levels` 严格基于**非零正激活 token 的 `p75` 分位数**标定（并保护不被 `0.05` 覆盖）。
- 标定后水位均值（`L18 / L24`）：`萧红` `5.046 / 13.258`、`沈复` `4.752 / 19.171`、`刘鹗` `4.605 / 18.373`。
- 本地 MLX `8-bit` 6 条文学测试提示（`showcase_max_tokens=240`，`WMT21 clean_ppl=68.22`，`band_sigma=1.0`，`max_delta_ratio=0.22`）定性/定量均跑通：
  - **萧红**（`group_b_threshold_band`，`α=5.0`）：命中率 `66.7% -> 100.0%`，风格置信度 `0.4734 -> 0.5264`，`rep4=0.0017`，`ppl_ratio=1.0079`
  - **刘鹗**（`group_b_threshold_band`，`α=3.5`）：命中率 `16.7% -> 50.0%`，风格置信度 `0.2446 -> 0.4057`，`rep4=0.0018`，`ppl_ratio=1.0007`
  - **沈复**（`group_b_threshold_band`，`α=5.0`）：风格置信度 `0.0684 -> 0.0977`，`rep4=0.0021`，`ppl_ratio=1.0030`

---

## 2. 现有核心产物清单

所有训练与评测产物均位于本地 gitignored 目录 `/Users/kael/workbench/magician/alchemy/data/step3_results/`：

| 文件 / 目录 | 大小 / 结构 | 用途说明 |
| :--- | :--- | :--- |
| [winner_pp_msae_L18.safetensors](file:///Users/kael/workbench/magician/alchemy/data/step3_results/winner_pp_msae_L18.safetensors) & `_config.json` | `256 MiB` (`268,518,448 B`) | **第 18 层 SAE 通用母炉权重与配置**（新作者/新书制卡必填底座） |
| [winner_pp_msae_L24.safetensors](file:///Users/kael/workbench/magician/alchemy/data/step3_results/winner_pp_msae_L24.safetensors) & `_config.json` | `256 MiB` (`268,518,448 B`) | **第 24 层 SAE 通用母炉权重与配置**（新作者/新书制卡必填底座） |
| [meta_furnace_L18.safetensors](file:///Users/kael/workbench/magician/alchemy/data/step3_results/meta_furnace_L18.safetensors) & `_L24` | `13 MiB` / 层 | 跨作者 3-shot 原型预热网络 `SparseMetaFurnace` |
| [cards_calibrated/](file:///Users/kael/workbench/magician/alchemy/data/step3_results/cards_calibrated) | 含 `萧红` / `沈复` / `刘鹗` | **`p75` 物理水位重标定后的正式可用卡带**（推荐日常使用） |
| [cards/](file:///Users/kael/workbench/magician/alchemy/data/step3_results/cards) | 含首批导出卡带 | Step 3 原始 Colab 导出卡带（含历史基线对照） |
| `hygiene_scan.json` | `hygiene_passed: true` (`23` files, `0` violations) | 数据卫生与泄露审计报告 |
| `mlx_card_eval_calibrated.json` & `literary_showcase_mlx.json` | JSON 评测记录 | MLX `8-bit` 水位标定扫参结果与 6 题生成对照样张 |
| `meta_furnace_report.json` / `eval_3way_report.json` / `blind_eval_sheet.md` | JSON / Markdown | Step 3 元炉指标、3-way 对比与盲测表格 |

每张标准风格卡带目录（例如 `cards_calibrated/萧红/`）内部由 **4 个文件**组成，总计仅 **~2 MiB**：
- `manifest.json`：记录作者名、基座模型（`Qwen/Qwen3-8B`）、合法 Soft Clamp 模式（`group_b_threshold_band`）、各层切片路径、目标水位与超参。
- `thought_L18_sae_slice.safetensors`（`~1.02 MiB`）：从 `L18` 母炉切出的稀疏方向子矩阵与 `p75` `target_levels`。
- `style_L24_sae_slice.safetensors`（`~1.02 MiB`）：从 `L24` 母炉切出的稀疏方向子矩阵与 `p75` `target_levels`。
- `style_features_report.json`：入选的特征索引、相对维基负对照的纯度 / 差异统计与水位摘要。

---

## 3. 如何使用 Style 卡带

### 3.1 Python 5 行最小接入（MLX `8-bit`）

核心接口位于 [backbone_adapter.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/backbone_adapter.py)、[cartridge_exporter.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/cartridge_exporter.py) 与 [mlx_card_eval.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/mlx_card_eval.py)：

```python
from alchemy.sae_forge.backbone_adapter import BackboneAdapter
from alchemy.sae_forge.cartridge_exporter import CartridgeSliceHook
from alchemy.sae_forge.mlx_card_eval import generate_with_mlx_hooks, _make_card_modifiers

adapter = BackboneAdapter("qwen3_8b", model_repo_or_path="Qwen/Qwen3-8B", precision="8bit")
hook = CartridgeSliceHook(
    "alchemy/data/step3_results/cards_calibrated/萧红",
    use_mlx=True,
    alpha=5.0,
    max_delta_ratio=0.22,
    clamp_mode="group_b_threshold_band",
)
hooks_by_layer = _make_card_modifiers(hook, alpha=5.0)
output = generate_with_mlx_hooks(adapter, "请用散文笔法描写北国初冬雪夜的小城。", hooks_by_layer=hooks_by_layer, max_tokens=240)
```

> [!TIP]
> `_make_card_modifiers(hook, alpha=...)` 会自动处理预填充（`seq_len > 2` 时跳过前缀 attention sink token）与 KV-cache 单步解码（`seq_len == 1` 时持续注入）的掩码差异。

### 3.2 CLI 验证与文学样张生成

在 `/Users/kael/workbench/magician/alchemy` 下使用 `.venv/bin/python` 直接运行：

```bash
cd /Users/kael/workbench/magician/alchemy && \
.venv/bin/python -m alchemy.sae_forge.mlx_card_eval \
  --cards-dir data/step3_results/cards_calibrated \
  --model-repo Qwen/Qwen3-8B \
  --precision 8bit \
  --alpha 5.0 \
  --max-tokens 160
```

若需要从 `L18/L24` 母炉重新标定水位、导出卡带并跑多档 `alpha` 扫描与文学展示，可调用 `calibrate_and_showcase_mlx(...)` 或模块内置的 `--calibrate-and-showcase` 流程。

### 3.3 关键推理参数怎么调？

| 参数 | 典型安全区间 | 作用与调参原则 |
| :--- | :--- | :--- |
| `clamp_mode` | `group_b_threshold_band`（推荐） | 只在某特征自身低于作者标准水位下界时温和补齐到 `[target - band_sigma*std, target + band_sigma*std]`，避免无脑线性叠乘把语言模型“推爆”。 |
| `alpha` | `3.5 ~ 5.0` | 风格注入增益系数。句法冷峻/白描型（如`刘鹗`）用 `3.5` 更稳健；抒情意象浓烈型（如`萧红`、`沈复`）可用 `5.0`。过高会推高重复率。 |
| `max_delta_ratio` | `0.15 ~ 0.22` | 隐状态单步修改幅度的硬安全阀（相对残差范数比例上限）。`0.22` 在本地实测中 `ppl_ratio ≈ 1.0007 ~ 1.0079`，`rep4 ≤ 0.0021`，基本不伤流畅度。 |
| `band_sigma` | `1.0` | 水位带宽度，控制保留多大的原作者采样随机度。 |

---

## 4. 如何零重训新增一位作者（或一本书）？

对于 **Style 层** 而言，把“作者”换成“单本书（甚至某本书的特定几章）”在技术管线上是**完全等价的**：母炉（`winner_pp_msae_L18.safetensors` & `L24`）已经是通用的 `8192` 维语义/修辞字典，你只需要给目标书准备文本、抽激活、算差异并切片，**全程可以在本地 Mac 用 MLX `8-bit` 在几分钟到十几分钟内完成，无需上 Colab、无需重训 LLM 或母炉**。

### 4.1 标准化制卡 5 步 SOP（面向新作者或单本书）

1. **语料清洗与防污染切分（最重要的一步）**
   - 把目标书籍切分为段落（如每段 `200~600` 字），剔除版权页、目录、译者序、现代编者按与脚注。
   - **严格划分两组文本**：
     - **制卡集（Train/Calibration passages）**：用于抽激活、挖特征、标定 `p75` 水位；
     - **留出验证集（Held-out evaluation passages）**：至少留出 20% 章节/段落，**绝不参与选特征或算水位**，仅用于校验注入后是否真正提升目标书的风格判别/PPL 保持。
2. **加载 `Qwen/Qwen3-8B`（`8bit`）与母炉 `winner_pp_msae_L{18,24}`**
   - 直接复用 `alchemy/data/step3_results/winner_pp_msae_L18.safetensors` 和 `L24`。
3. **分别抽取目标书激活与维基负对照激活**
   - 用同一底座提取目标书（建议数十至数百段代表性文本）在 `L18` 与 `L24` 的 token 隐状态激活 `book_acts[18/24]`；
   - 提取等量或覆盖面广的负对照激活 `ctrl_acts[18/24]`（可用已有 `negative_control_wikipedia.jsonl.gz` 的采样切片）。
   - *单书进阶技巧*：如果你希望切出“**同一位作者在《A 书》和《B 书》中的不同写法**”，可以把负对照换成该作者其他作品或同题材通俗小说，这样挖出的就是**这本书独有的文体差异**。
4. **调用 `export_cartridge_v2_card(...)` 挖掘特征 + `p75` 标定导出**
   - 函数内部自动完成 `mine_b_delta_features_for_author`（筛选高纯度、正差异特征）、`p75` 正激活水位标定、切片打包与 `manifest.json` 生成。
5. **本地验卡与安全基线检查**
   - 检查生成卡带的 `style_features_report.json`（确认特征纯度与 `target_levels` 非 `0.05` 兜底值）；
   - 运行 `verify_cards_on_mlx(...)` 验证 `ppl_ratio` 接近 `1.0`、无高 `rep4` 复读，并在非分布内 prompt 上盲看生成风格。

### 4.2 可直接适配的制卡脚本骨架

> [!IMPORTANT]
> 下方展示了调用现有 `export_cartridge_v2_card` 的标准装配结构。提取 `book_acts` / `ctrl_acts` 的内部前向收集可复用 [mlx_card_eval.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/mlx_card_eval.py) 中的 `calibrate_and_showcase_mlx` 激活采集 helper（或在 `run_single_book_export.py` 中直接按层 hook 收集 token 隐状态）。

```python
from pathlib import Path
from alchemy.sae_forge.cartridge_exporter import export_cartridge_v2_card

# 1. 加载 L18 / L24 通用母炉 (winner_pp_msae_L18 / L24) 到 sae_by_layer = {18: sae18, 24: sae24}
# 2. 用 BackboneAdapter("qwen3_8b", "Qwen/Qwen3-8B", precision="8bit")
#    收集目标书文本激活 book_acts = {18: Tensor[N, D], 24: Tensor[N, D]}
#    与负对照激活 ctrl_acts = {18: Tensor[M, D], 24: Tensor[M, D]}

card_dir = export_cartridge_v2_card(
    Path("alchemy/data/step3_results/cards_books/红楼梦_前八十回"),
    card_name="hongloumeng_80",
    author="曹雪芹_红楼梦",
    sae_by_layer=sae_by_layer,
    author_activations_by_layer=book_acts,
    control_activations_by_layer=ctrl_acts,
    calibration_activations_by_layer=book_acts,
    author_texts=book_passages,  # 原始制卡文本段落 list[str]
    base_model="Qwen/Qwen3-8B",
    clamp_mode="group_b_threshold_band",
    num_features_per_layer=32,
    max_delta_ratio=0.22,
    band_sigma=1.0,
)
print("Exported book card to:", card_dir)
```

---

## 5. 从“作者级风格”走向“书级认知（Logic + Concept）”

你刚刚的直觉非常准确——**“一本书，风格可能还好，但认知层确实要具体到书这个粒度”**。这两者在语言模型内部的物理机制和知识结构上是完全不同的两个物种：

### 5.1 为什么 Style 可以“作者级/软钳位”，而 Cognition 必须“书级”？

| 维度 | **Style 层（我们刚完成）** | **Cognition 层（下一阶段：`Concept` + `Logic`）** |
| :--- | :--- | :--- |
| **承载单位** | 修辞习惯、句长节奏、意象偏好、语气口癖 | **世界观公理、因果法则、主角行动原则、书中设定与禁忌** |
| **同一作者不同书** | 往往高度相似（比如同一人写的两本书文风接近） | **可能完全互斥**（同作者的《书 A》是无魔写实， 《书 B》是硬核修仙或特定年代社会结构） |
| **注入失败的后果** | 只是“味道不够浓”，句子依然通顺合法 | 如果把《书 A》的逻辑用到《书 B》，会立刻产生**设定幻觉、OOC（人设崩塌）与因果胡言乱语** |
| **在 Cartridge v2 中的槽位** | `Style` 槽位（`L18` / `L24` SAE 切片 `group_b_threshold_band`） | `Concept`（关键名词/概念锚定）+ **`Logic`（推理范式 / 立场 / 因果结构）** |

### 5.2 现有架构设计文档中已经预留的技术路线

根据既有架构文档（[cartridge_v2_optimization_spec.md](file:///Users/kael/.gemini/Projects/invoker/docs/cartridge_v2_optimization_spec.md) 与 [alchemy_v2_blueprint.md](file:///Users/kael/.gemini/Projects/invoker/docs/alchemy_v2_blueprint.md)），我们的下一阶段天然有两条需要对齐、融合的路线：

1. **Module 2 `Logic` 槽位（KL 蒸馏 + 软提示词 / 范数正则化）**
   - 直接面向一本书提炼该书的核心认知先验（例如书中世界观规则、人物决策原则、推理范式），通过 **Top-128 KL 散度蒸馏** 与 **embedding norm 正则化** 压缩成该书专属的 `Logic` 推理注入槽位，与 `manifest.json` 中的 `Style`、`Concept` 组成 **3 槽协同卡带**。
2. **`rel_jepa` `SubspaceBank`（关系子空间：因果 `Causal` / 立场 `Stance` / 对称）**
   - 从模型隐状态里显式建模并解耦“句子背后的结构关系（是谁因谁果、角色对立立场）”，让认知层不只是记住“几条世界观设定文本”，而是真正控制模型的**推演方向与因果判断偏好**。

### 5.3 需要我们接下来一起拍板的 3 个设计问题

在正式立项 Cognition / Book-Level Logic 阶段之前，我们可以先对齐以下 3 个关键决策：

1. **首张“书级认知试验卡”选哪本书、验证什么任务？**
   - 建议选一本**设定强、因果逻辑清晰、且基座模型容易靠“通用常识”答偏**的书（例如特定历史社会规则作品、强设定架空小说或思想论著），用“**设定冲突 QA / 角色困境推演 / 续写一致性**”来定量衡量认知层到底有没有接管推理。
2. **Book-Level `Logic` 层的核心载体选哪条主路（或如何混搭）？**
   - **路线 A（纯 Cartridge v2 方案）**：为单本书生成“世界观/因果公理集” -> 做 Top-128 KL 蒸馏 Soft-Tokens 作为 `Logic` 槽位，直接塞进现有的 3-slot `manifest.json`，推理侧几乎零重构。
   - **路线 B（`rel_jepa` 子空间路线）**：把 `rel_jepa` `SubspaceBank`（`Causal` / `Stance` 等子空间）接入单书认知微调，让隐状态直接携带这本书的逻辑骨架。
   - **路线 C（先 A 后 B / 双轨协同）**：先用 KL 蒸馏跑通单书 `Logic` 卡带的定性效果与评测基准，再用 `rel_jepa` 做高阶关系约束与抗漂移增强。
3. **`Style` 与 `Logic` 是否需要支持“跨书混搭（Mix & Match）”？**
   - 例如：用 **“萧红的文风卡带（Style）” + “某部具体作品的世界观/推演逻辑（Logic）”** 组合生成。如果支持混搭，`manifest.json` 必须从一开始就把 `Style` 与 `Logic` 做成可独立挂载的模块，并在推理端检验两者注入层位互不打架。
