# Alchemy v2.1 Step 0.5 三基座现成 SAE 与 MLX 可行性预检报告

> **预检日期**：2026-11-22  
> **关联任务**：[#008 Step 0.5 预检](/Users/kael/.gemini/Projects/invoker/tasks/step0_5_feasibility_precheck_008.md) / [#003 Step 1 三基座横向体检](/Users/kael/.gemini/Projects/invoker/tasks/sae_forge_three_backbone_probe_003.md)  
> **执行原则**：先测权重存在性与层覆盖，再测 MLX 架构/Hook 可达性，再测真实中文文学片段（10 篇近现代与文言名篇）FVU / 余弦相似度 / L0 与硬件峰值显存/内存（禁止 4-bit）。

---

## 一、总览与 Step 1 开工结论（Go / Conditional / Exit Matrix）

| 基座 | 现成 SAE 仓库 | 可 Hook `full_attention` 层覆盖 | MLX（`mlx-lm 0.32.2`） | 真实中文残差重构（Pooled FVU / Cos / L0） | 内存 / 显存占用 | Step 1 判定 |
|---|---|---|---|---|---|---|
| **Qwen3-8B** | `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50` | **36 / 36 层全覆盖** (`L0..L35`) | 已实测真实权重（`bf16` & 内存 `8-bit`）与类级 Hook | L20 Instruct `bf16`: **FVU 0.4107**, Cos **0.8730**, L0 50.0<br>L20 Instruct `8-bit` (affine g64): **FVU 0.4110**, Cos **0.8730**, L0 50.0 | Mac `8-bit` 推理峰值 **8.29 GB**（`bf16` 15.36 GB） | **GO（完全就绪）** |
| **Qwen3.5-9B** | `Qwen/SAE-Res-Qwen3.5-9B-Base-W64K-L0_50` | **8 / 8 `full_attention` 层全覆盖** (`[3, 7, 11, 15, 19, 23, 27, 31]`；其余 24 层为 `linear_attention` 严禁 Hook) | 已实测合成 Gated DeltaNet + full_attention MLX 模型与线性层护栏（真权重待 Step 1 按需下入 Mac / GDrive） | L19 Base `bf16` (Colab L4): **FVU 0.3795**, Cos **0.8689**, L0 50.0<br>L19 Instruct `bf16` (Colab L4): **FVU 0.4066**, Cos **0.8623**, L0 50.0 | Colab L4 `bf16` 峰值 **17.60 GB**（8-bit 预量化 MLX 权重存在） | **GO（就绪，限 8 个 `full_attention` 层）** |
| **Gemma 4 (E4B-it)** | `decoderesearch/gemma-4-saes` | E4B 共 42 层仅 7 个 `full_attention` 层 `[5, 11, 17, 23, 29, 35, 41]`；SAE 仅极稀疏覆盖（E4B `sample_files` 含 L21/L35，**仅 L35 为 `full_attention`**；E2B `{6,17,28}` 全为 `sliding_attention`，**0 层可用**） | 已实测真实 `google/gemma-4-E4B-it`（`bf16` & 内存 `8-bit`）与 L35 Hook（`bf16` vs `8-bit` Cos **0.9989**） | L35 Instruct `bf16` (默认 `apply_b_dec=True`): **FVU 109.77**, Cos 0.5139, L0 **6849.2**<br>(`apply_b_dec=False` 诊断): **FVU 3.1465**, Cos 0.9066, L0 237.6 | Mac `8-bit` 推理峰值 **7.68 GB**（`bf16` 14.02 GB） | **NO-GO 退出现成 SAE 层扫描对比**（无深度曲线且 IT L35 重构失效） |

> **Step 1 总结论**：**放行开工 Step 1（[#003](file:///Users/kael/.gemini/Projects/invoker/tasks/sae_forge_three_backbone_probe_003.md)）**，主赛场由 **`Qwen3-8B`（36 层） vs `Qwen3.5-9B`（8 个 `full_attention` 层）** 开展预注册平等量化对比；**Gemma 4 因现成 SAE（`decoderesearch/gemma-4-saes`）仅覆盖极少数层且在 E4B-it 上严重失配，退出 Step 1 现成 SAE 横向对比**（仅保留适配器工程兼容验证或留作 Step 3 自训备选）。

---

## 二、HF 元数据与 SAE 覆盖核查（`--phase hf`）

离线元数据与仓库文件清点结果来自 `/Users/kael/.gemini/antigravity/brain/f0cb5440-c89b-443e-a922-480d7509bf7f/scratch/precheck_hf.json`：

1. **`Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50`**
   - 公开非 gated，`.sae.pt` 分层单文件（41 文件），覆盖 **全部 0–35 层**。
   - 架构参数：`TopK (k=50)`、`d_model=4096`、`d_sae=65536`、`hook_name="resid_post"`、`base_model: Qwen/Qwen3-8B-Base`、语料标签 `en`、单层分片约 2.0 GiB。
2. **`Qwen/SAE-Res-Qwen3.5-9B-Base-W64K-L0_50`**
   - 公开非 gated，`.sae.pt` 分层单文件（37 文件），覆盖 0–31 层。
   - 基座 `Qwen/Qwen3.5-9B` 与 `Qwen/Qwen3.5-9B-Base` 均使用 `Qwen3_5ForConditionalGeneration`，共 **32 个文本层**，`full_attention_interval=4`：**24 个 `linear_attention`（Gated DeltaNet）+ 8 个 `full_attention`（索引 `3, 7, 11, 15, 19, 23, 27, 31`）**。依 `IRON_RULES`，仅允许在 8 个 `full_attention` 层 Hook。
   - MLX 社区 `8-bit`（`group_size=64, affine`）与 `bf16` 仓库均已验证存在：
     - `mlx-community/Qwen3.5-9B-8bit`（源自 `Qwen/Qwen3.5-9B-Base`）
     - `mlx-community/Qwen3.5-9B-MLX-8bit`（源自 `Qwen/Qwen3.5-9B` Instruct）
     - `mlx-community/Qwen3.5-9B-bf16`
3. **`decoderesearch/gemma-4-saes`**
   - 公开非 gated，`sae_weights.safetensors` + `sparsity.safetensors` + `cfg.json` + `runner_cfg.json`（总计 30 文件），标签 `saelens`、`arxiv:2503.17547`。
   - 训练配置（实测 E4B L35 `cfg.json`）：`model_name="google/gemma-4-E4B"`、`hook_name="model.language_model.layers.35"`、`dataset_path="chanind/pile-uncopyrighted-gemma-4-1024-abbrv-2B"`（英文 Pile）、`architecture="jumprelu"`（由 Matryoshka BatchTopK `k=100` 校准为标量阈值 `1.795073`）、`apply_b_dec_to_input=true`。
   - 层覆盖严重受限：
     - **E2B**：35 层仅 7 层为 `full_attention`，而仓库在 `sample_files` 列出 `{6, 17, 28}` 全为 `sliding_attention`（0 层 `full_attention`）。
     - **E4B**：42 层（`d_model=2560`、`has_ple=true`、`hidden_size_per_layer_input=256`、`num_kv_shared_layers=18`），仅 7 层 `full_attention` `[5, 11, 17, 23, 29, 35, 41]`；E4B 含 L21（`sliding_attention`）与 **L35（唯一 `full_attention` 层）**，仓库总计 30 文件（除顶层 2 文件、31B 仅 L30 共 4 文件、E2B 3×4=12 文件外，E4B 仅 3×4=12 文件，无法绘制深度曲线）。
     - **31B**：`d_model=5376, d_sae=131072`，仅 L30 一层。

---

## 三、MLX 架构与 Hook 验证（`--phase mlx_synth` 与本机实模实测）

1. **合成模型验证（`precheck_mlx_synth.json`）**：
   - `mlx_lm==0.32.2` / `mlx==0.32.4` Metal GPU 就绪，三基座模块（`qwen3`、`qwen3_5`、`gemma4` / `gemma4_text`）全部可用。
   - 合成探测通过全部三基座 `shape_ok=true`、`logits_invariant_ok=true`、`hook_cleanup_ok=true`，且 `qwen3_5` 命中 `linear_attention_guard_ok=true`（对 `linear_attention` 层调用 `register_block_hook` 立即抛出保护异常）。
2. **本机实模零下载验证（64GB Apple Silicon）**：
   - `Qwen/Qwen3-8B`（`bf16` & `mlx_lm.utils.quantize_model` 内存 `affine 8-bit g64`, `8.500 bpw`）：L20 Hook 与 SAE 重构顺利跑通，内存 `8-bit` 推理峰值 **8.2892 GB**（活跃 `8.1067 GB`），较 `bf16`（15.3635 GB）降低近半且 FVU 仅漂移 `+0.00026`。
   - `google/gemma-4-E4B-it`（`bf16` & 内存 `affine 8-bit g64`, `8.501 bpw`）：42 层完整识别，7 个 `full_attention` 层 `[5, 11, 17, 23, 29, 35, 41]` 与 L35 PLE/KV-sharing 结构下 Hook 正常捕获 `[T, 2560]`；595 个有效中文 Token 上 **`bf16` 与 `8-bit` L35 激活余弦相似度达 `0.998924`（相对 L2 误差 `0.0472`）**，说明 **MLX 8-bit 量化本身几乎无损**。

---

## 四、关键工程陷阱：`Qwen-Scope` 的 `apply_b_dec_to_input=False` 约定

在首次以默认 `apply_b_dec_to_input=True` 实测 `Qwen/Qwen3-8B`（L20）时，中文 FVU 高达 **0.9656**（Cos `0.6675`）、英文 Diagnostic 亦达 **1.1498**（Cos `0.6201`）。排查 `Qwen-Scope` 官方 `app.py` L449 及 `b_dec` 范数（`||b_dec|| = 79.58` vs 残差均值 `||h|| ≈ 135.5`）确认：
- **官方 `Qwen-Scope` TopK `.sae.pt` 检查点在编码时直接执行 `pre = residual @ W_enc.T + b_enc`，不从输入中减去 `b_dec`（即 `apply_b_dec_to_input=False`）。**
- 若传入裸 `.sae.pt` 文件且缺少同级 `config.json`，曾会退化为 ReLU（L0 飙升至 731.3，FVU 0.8050）。
- `alchemy/sae_forge/precheck_probe.py` 已修复自动推断规则（对 `.sae.pt`、`model_type=="topk_sae"` 或无显式字段的 `topk` 权重默认 `apply_b_dec_to_input=False`）并提供 `--apply-b-dec {auto,true,false}` 覆写开关；实测后 **Qwen3-8B L20 中文 Pooled FVU 从 `0.9656` 降至 `0.4107`（Cos `0.8730`，L0 精确为 `50.0`）**。
- *顺记小坑*：`precheck_probe.py` L750 目录正则 `_match_sae_file_from_list` 对带连字符的目录名（如 `gemma-4-e4b/btk-mat-layer-35-k-100/` 中的 `layer-35`）未收录 `-` 前缀，直接传入 `sae_weights.safetensors` 文件路径即可配合同级 `cfg.json` 自动加载（Step 1 可顺手补上 `(?:layer-|...)` 支持）。

---

## 五、三基座真实中文文学实测结果（10 篇中文名篇）

评测集为 `precheck_probe.AUTHENTIC_LITERARY_PASSAGES`（鲁迅《故乡》《秋夜》《记念刘和珍君》《呐喊·自序》、朱自清《背影》《荷塘月色》、苏轼《前赤壁赋》、张岱《湖心亭看雪》、欧阳修《醉翁亭记》、沈复《浮生六记》），统一过滤每段首尾控制符与 `>5×` 中位数离群 Attention Sink。

| 测试配置 | 环境 | 有效 Token 数 | 编码约定 (`apply_b_dec`) | Pooled FVU (↓) | Explained Var (↑) | Pooled Cosine Sim (↑) | Macro FVU | L0 | 峰值显存 / 内存 (GB) |
|---|---|---|---|---|---|---|---|---|---|
| **Qwen3-8B (Instruct)** `bf16` L20 | 本机 MLX | 568 | `False` | **0.4107** | **0.5893** | **0.8730** | 0.4759 | 50.0 | Infer **15.36** / Active 15.26 |
| **Qwen3-8B (Instruct)** 内存 `8-bit` L20 | 本机 MLX | 568 | `False` | **0.4110** | **0.5890** | **0.8730** | 0.4762 | 50.0 | Infer **8.29** / Active 8.11 *(量化峰值 16.35)* |
| **Qwen3.5-9B-Base** `bf16` L19 | Colab L4 | 523 | `False` | **0.3795** | **0.6205** | **0.8689** | 0.4550 | 50.0 | Infer **17.60** / Active 17.56 |
| **Qwen3.5-9B (Instruct)** `bf16` L19 | Colab L4 | 523 | `False` | **0.4066** | **0.5934** | **0.8623** | 0.4772 | 50.0 | Infer **17.60** / Active 17.56 |
| **Gemma-4-E4B-it** `bf16` L35 | 本机激活 + Colab SAE | 595 | `True` *(cfg 默认)* | 109.7730 | -108.7730 | 0.5139 | 121.4226 | 6849.2 | MLX `bf16` Infer **14.02** |
| **Gemma-4-E4B-it** 内存 `8-bit` L35 | 本机激活 + Colab SAE | 595 | `True` *(cfg 默认)* | 111.5389 | -110.5389 | 0.5121 | 123.1280 | 6893.4 | MLX `8-bit` Infer **7.68** / Active 7.39 |
| **Gemma-4-E4B-it** `bf16` L35 *(诊断)* | 本机激活 + Colab SAE | 595 | `False` *(关掉减偏置)* | 3.1465 | -2.1465 | 0.9066 | — | 237.6 | — |
| **Gemma-4-E4B-it** `8-bit` L35 *(诊断)* | 本机激活 + Colab SAE | 595 | `False` *(关掉减偏置)* | 3.1702 | -2.1702 | 0.9065 | — | 237.1 | — |

### 关键观察与根因分析

1. **Qwen3.5-9B 与 Qwen3-8B 在 Instruct 中文文学跨领域迁移下表现稳健且接近**：
   - `Qwen3.5-9B` L19 从 Base（0.3795）迁移到 Instruct（0.4066）仅损失 **`+0.0271` FVU**（Cos `-0.0066`），Instruct 模型仍保持接近 **60%** 的方差解释率，与 `Qwen3-8B` Instruct L20（0.4107）处于同一可用水平（单篇中文从苏轼《前赤壁赋》到鲁迅《呐喊·自序》FVU 稳定在 0.42–0.55）。
   - `Qwen3-8B` 证明了 MLX `8-bit (affine, g64)` 与 `bf16` 在 SAE 重构上的数值几乎完全一致（FVU 仅差 `+0.00026`，Cos 同为 `0.8730`），证明 **64GB Mac 本地用 8-bit 推理提取残差完全可行**。
2. **Gemma-4-E4B-it L35 现成 SAE 失效的几何与模型双重根因**：
   - **Base vs Instruct 均值偏移 + 高直流偏置几何**：对 `gemma4_e4b_l35_acts.npz` 中 595 个有效 Token 的实测显示，`E[||x||^2] = 24599.03`，而去均值方差仅为 `E[||x - E[x]||^2] = 1583.14`（相差 **15.54 倍**，因为常数方向 `||E[x]|| = 151.71` 占残差总能量的 93.6%）。
   - 该 SAE（在 Base `google/gemma-4-E4B` 英文 Pile 上训练）的 `b_dec` 范数仅 `33.72` 且与 `-it` 中文 L35 激活几乎正交（余弦仅 `0.0801`），但 `threshold` 全部统一为标量 `1.795073`。以官方 `apply_b_dec_to_input=True` 相减反而放大偏差并同时激活约 **6,849 个特征**（`||x_hat||` 膨大到 `472.2` vs 原残差 `156.7`），FVU 恶化到 **109.77**。即便诊断性关闭 `apply_b_dec_to_input`，重建方向虽恢复至 Cos `0.9066`（L0 `237.6`、`||x_hat|| = 166.7`），在仅 `1583.14` 的去均值方差基准上仍为 `FVU = 3.15`（解释方差为负）。
   - 叠加仓库本身在 E4B 上缺少完整 `full_attention` 层覆盖（仅 L35 一层），**Gemma 4 现成 SAE 不具备参与 Step 1 多层风格扫描的条件**。

---

## 六、对 Step 1（[#003](file:///Users/kael/.gemini/Projects/invoker/tasks/sae_forge_three_backbone_probe_003.md)）的直接建议与替代预案

1. **Step 1 对比范围调整**：
   - 将原“三基座层扫描”收敛为 **`Qwen3-8B`（36 个 `full_attention` 层）与 `Qwen3.5-9B`（8 个 `full_attention` 层 `[3, 7, 11, 15, 19, 23, 27, 31]`）的预注册平等对比**；
   - 两基座在 Instruct 权重与 Base 权重下均可优先采用 `mlx-community` 预量化 `8-bit`（或内存 `affine 8-bit g64`）运行，64GB Mac 本地占用稳定在 8–10 GB，可从容并行挂载与评测；
   - 同时需在 `protocol.yaml` 预注册：两基座训练期均只公开了英文标签（`en`），Step 1 重点通过三道滤网检验“中文文体/风格特征真实产出量与语义纯度”，决定是否足以跳过路线 2B（直接用现成 SAE），抑或按 `kb/alchemy_dual_track_architecture.md` 进入 Step 3 自训汉语文学 SAE。
2. **Gemma 4 退出与备选预案**：
   - 不建议为 `decoderesearch/gemma-4-saes` 浪费 Step 1 工期；已将其保留在 `precheck_probe.py` 作为 `gemma4` MLX 架构与 PLE Hook 兼容性参考实现；若未来确需评估 Gemma 4，应在 Step 3 使用纯文本主干在自采 Tier-A/Tier-B 汉语语料上重训 `full_attention` 层 SAE，而不再依赖 Base 英文堆转制 JumpReLU 检查点。
