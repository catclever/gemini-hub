# Alchemy v2.1 Step 1 (`#003`) 三基座平等量化对比与定性审计报告

> [!IMPORTANT]
> **最终工程裁定：Ready-Made SAE 路线 `NO-GO`（否决跳过 Step 3，进入 Step 2 操控重构 + Step 3 中文文学 SAE 自训）**
> 尽管自动化摘要 [step1_comparison_summary.json](file:///Users/kael/workbench/magician/alchemy/data/step1_results/step1_comparison_summary.json) 按预登记加权分判出 **排名第一：`qwen3_5_9b` (`0.4708`, `L*=3`) > `qwen3_8b` (`0.3728`, `L*=15`)** 并因脚本内布尔逻辑偏差输出 `"GO_READY_MADE_SAE"`，但双视角联合审计揭示：
> 1. **两款基座无一同时通过特征产出与可控操纵双门槛**：`qwen3_8b` 通过 Phase C 数量门槛（25 ≥ 15，含大量圣经专名/语域泄漏与跨轴极性冲突特征），但 Phase D 三个合法 Clamp 组全部取得 **`literary_prob_delta = 0.0000`**；`qwen3_5_9b` 在 `group_b_threshold_band (α=2.0)` 取得 `dProb = +0.1394`，却未通过 Phase C 数量门槛（10 < 15），且生成文本停留在现代言情独白而非文言转化（基线重复度亦高达 `rep4 = 0.0871`）。
> 2. **`Qwen-Scope` 现成 SAE 在高语义层（L19+）全面失真**：风格特征产出的真实高峰位于中后层（`L23–L27`），恰好也是现成英文底座训练 SAE 重建崩溃的区间（`spliced ΔCE = 1.16–3.12`）。

---

## 1. 实验协议与执行摘要

本次实验严格遵循锁定在 `main@bb12cf3` 的 [protocol.yaml](file:///Users/kael/workbench/magician/alchemy/sae_forge/protocol.yaml)（`protocol_version: "2.1-step1"`），禁止 4-bit 量化，在 BF16（`torch.bfloat16`）基座与 FP32 `W64K / L0=50` TopK `Qwen-Scope` SAE（`apply_b_dec_to_input: false`）下对活跃候选进行平等评测：

| 基座模型 | 现成 SAE 仓库 | 探测范围 | 执行硬件与日志 | 关键阻塞 / 运行状态 |
| :--- | :--- | :--- | :--- | :--- |
| **`qwen3_8b`** (`Qwen/Qwen3-8B`) | `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50` | 全 36 个 `full_attention` 层 (`L0..L35`) | Colab `NVIDIA L4` (`22.03 GiB`) · [run.log](file:///Users/kael/workbench/magician/alchemy/data/step1_results/run.log) | 完整跑通并落盘；L4 显存充足 |
| **`qwen3_5_9b`** (`Qwen/Qwen3.5-9B`) | `Qwen/SAE-Res-Qwen3.5-9B-Base-W64K-L0_50` | 8 个 `full_attention` 层 (`[3,7,11,15,19,23,27,31]`) | 先在 L4 OOM，后于 Colab `A100-80GB` 复用 `qwen3_8b` 缓存完成 · [run_qwen3_5_a100.log](file:///Users/kael/workbench/magician/alchemy/data/step1_results/run_qwen3_5_a100.log) | **重要工程发现**：BF16 权重 `19.13 GiB` + 248k 词表 `lm_head` (`1.70 GiB`) 超出 L4 `22.03 GiB`，需 `>=40GB` VRAM 或剥离视觉塔 |
| **`gemma4_e4b`** (`google/gemma-4-E4B-it`) | `decoderesearch/gemma-4-saes` | — | Step 0.5 预检退赛 (`exited_step1_ready_sae`) | 仅单层 L35 纯英文 SAE 覆盖，已按协议退出现成 SAE 对比 |

- **共享探测包**：`1,210` 条段落（`10` 条 `AUTHENTIC_LITERARY_PASSAGES` + `200` 对 `tcv/cnv → wenli_union` + `200` 对 `ccb/tcv → cuv_1919` + `200` 对 `pku_paraphrase_bank` 语义对照），`80` 条 `WMT21` 通用 PPL 保留集，`12` 条中性中文续写提示，以及 `20` 条中文指令保留测试。
- **独立裁判验证**：三分类 `StylometricJudge`（`600` 训练 / `180` 分节隔离验证）在保留集上达到 **`accuracy = 0.9222`**, **`macro_f1 = 0.9221`**。
- **Colab 资源核算**：全程按需开停，累计消耗约 `2.56 CU`（余额 `1607.83 → 1605.27 CU`），最终全部会话已停机销毁（`Active assignments: 0`, `0.00/hr`）。

---

## 2. 综合定量评分表与“自动通过”假阳性拆解

```mermaid
flowchart LR
    Q8["qwen3_8b (L*=15)"] --> Q8C["Phase C: 25个特征 (通过 >=15)"]
    Q8 --> Q8D["Phase D: A/B/C dProb=0.0000 (零可控增益)"]
    Q9["qwen3_5_9b (L*=3)"] --> Q9C["Phase C: 10个特征 (未过 <15)"]
    Q9 --> Q9D["Phase D: Group B dProb=+0.1394 (rep4=0.074)"]
    Q8C --> BUG["summary逻辑: any(go_no_go and not elim)"]
    Q9D --> BUG
    BUG --> FP["伪阳性标签 GO_READY_MADE_SAE -> 实测实为 NO-GO"]
```

| 指标维度 (权重) | `qwen3_5_9b` (`L*=3`) | `qwen3_8b` (`L*=15`) | 淘汰 / 通过门槛 |
| :--- | :---: | :---: | :--- |
| **综合加权总分** | **0.4708**（排名 #1） | 0.3728（排名 #2） | 越高越优 |
| 中文重建分 (`0.20`) | **0.6510** | 0.5457 | — |
| └ Anchor `pooled_fvu` | **0.3603** | 0.4023 | `≤ 0.55` |
| └ Anchor `Cos` | **0.9681** | 0.8583 | 越高越好 |
| └ Anchor `spliced_delta_ce` | **0.1935** | 0.3453 | `≤ 0.60` |
| 风格产出与纯度分 (`0.35`) | 0.5417 | **0.7534** | — |
| └ Filter-3 唯一认证特征数 | 10（正极性 6） | **25**（正极性 19） | `≥ 15` |
| └ Filter-3 自动纯度率 | **0.7500** (`8/10 + 4/6`) | 0.6735 (`17/25 + 16/24`) | `≥ 0.40` |
| └ Phase C 单基座门控 | **`False` (不通过)** | `True` (通过) | 仅脚本 `go_no_go_passed` |
| 合法 Clamp 操纵曲线分 (`0.45`) | **0.3356** | **0.0000** | 剔除弃用 `softplus` |
| └ 推荐组别与 `α` | `group_b_threshold_band` (`α=2.0`) | `group_b_threshold_band` (`α=0.5`, 零并列) | — |
| └ `literary_prob_delta` (`litProb`) | **`+0.1394`** (`0.7387→0.8781`) | **`+0.0000`** (`0.6702→0.6702`) | — |
| └ 通用能力 `WMT21 PPL ratio` | `1.0158` (`59.42→60.36`) | `0.9998` (`51.33→51.32`) | `≤ 1.25` |
| └ `repetition_4gram`（对照 Clean） | `0.0740` (Clean: `0.0871`) | **`0.0106`** (Clean: `0.0106`) | 越低越好 |
| └ 20 题中文指令保留率 | `1.000` (`1.000`) | `1.000` (`1.000`) | `≥ 0.85` |

> [!WARNING]
> **为什么 [step1_comparison_summary.json](file:///Users/kael/workbench/magician/alchemy/data/step1_results/step1_comparison_summary.json) 输出了 `GO_READY_MADE_SAE`？**
> 评分汇总代码 `overall_go = any(s["go_no_go_passed"] and not s["eliminated"])` 仅核对 Phase C 特征数量是否达标，未联合校验同一基座在 Phase D 的非弃用组操纵增益：结果由 **`qwen3_8b` 用 `clamp=0.0` 的空壳高特征数点亮 `go_no_go_passed`**，而总分第一却是 **`qwen3_5_9b` (`verified=10 < 15`)**。按严格的工程“双通过”标准，**现成 SAE 跳过 Step 3 的条件彻底不成立（实质 `NO-GO`）**。

---

## 3. 深度扫描曲线对比：高风格产出层 vs 重建崩溃层错位

两款基座在 [depth_curve_qwen3_8b.json](file:///Users/kael/workbench/magician/alchemy/data/step1_results/depth_curve_qwen3_8b.json) 与 [depth_curve_qwen3_5_9b.json](file:///Users/kael/workbench/magician/alchemy/data/step1_results/depth_curve_qwen3_5_9b.json) 中呈现出完全一致的结构性矛盾：**中文语义风格特征的密集区间（模型 55%–85% 深度）恰好也是现成 `Qwen-Scope` SAE 失真崩溃的区间。**

### 3.1 `qwen3_8b`（36 层完整全注意力扫描关键节点）

- **通门区间**：`L0..L19`（共 20 层）通过 `FVU ≤ 0.55` 与 `spliced ΔCE ≤ 0.60`；`L20..L35` 全部因 `ΔCE > 0.60` 被淘汰。
- **候选锚点**：`[15, 4, 5]`，最终选定 **`L*=15`**。

| 层号 | FVU | Cos | `spliced ΔCE` | Dead Ratio | `Yield (Reg+ / Vern+)` | Gate |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `L00` | 0.0889 | 0.9711 | 0.0476 | 0.578 | 7 / 0 (7) | Pass |
| `L04` | 0.1403 | 0.9540 | 0.0476 | 0.710 | 11 / 3 (14) | Pass |
| `L05` | 0.1877 | 0.9409 | 0.1191 | 0.666 | 13 / 2 (15) | Pass |
| `L08` | 0.3468 | 0.8640 | 0.5258 | 0.634 | 2 / 0 (2) | Pass |
| **`L15` (`L*`)** | **0.4023** | **0.8583** | **0.3453** | **0.723** | **5 / 20 (25)** | **Pass** |
| `L19` | 0.4214 | 0.8721 | 0.5624 | 0.742 | 4 / 18 (22) | Pass |
| `L20` | 0.4104 | 0.8731 | **0.6182** | 0.737 | 8 / 18 (26) | **Fail** (`ΔCE`) |
| `L24` | 0.3650 | 0.8707 | **1.4040** | 0.698 | 12 / 30 (42) | **Fail** |
| `L27` | 0.4745 | 0.8279 | **2.2932** | 0.676 | **9 / 36 (45 峰值)** | **Fail** |
| `L34` | **0.6618** | 0.8410 | **3.0999** | 0.734 | 11 / 21 (32) | **Fail** (`FVU+ΔCE`) |
| `L35` | 0.5588 | 0.6042 | **5.1824** | 0.747 | 7 / 12 (19) | **Fail** |

### 3.2 `qwen3_5_9b`（全部 8 个 `full_attention` 层）

- **通门区间**：`L3, L7, L11, L15` 通过门控；`L19, L23, L27, L31` 全部淘汰。
- **候选锚点**：`[3, 15, 7]`，最终选定 **`L*=3`**（浅表层 9.4% 深度；`L15` 虽产出更高 `5+9=14`，但 `ΔCE=0.5031`, `FVU=0.4983` 处于淘汰边缘）。

| 层号 | 深度占比 | FVU | Cos | `spliced ΔCE` | Dead Ratio | `Yield (Reg+ / Vern+)` | Gate |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`L03` (`L*`)** | 9.4% | **0.3603** | **0.9681** | **0.1935** | **0.645** | **6 / 4 (10)** | **Pass** |
| `L07` | 21.9% | 0.4190 | 0.9238 | 0.1630 | 0.700 | 4 / 2 (6) | Pass |
| `L11` | 34.4% | 0.4782 | 0.9227 | 0.2751 | 0.741 | 1 / 4 (5) | Pass |
| `L15` | 46.9% | 0.4983 | 0.9079 | 0.5031 | 0.745 | 5 / 9 (14) | Pass |
| `L19` | 59.4% | 0.4066 | 0.8623 | **0.7860** | 0.760 | 4 / 10 (14) | **Fail** (`ΔCE`) |
| `L23` | 71.9% | 0.4295 | 0.8474 | **1.6037** | 0.726 | **9 / 16 (25 峰值)** | **Fail** |
| `L27` | 84.4% | **0.5548** | 0.7853 | **2.5572** | 0.749 | 9 / 8 (17) | **Fail** (`FVU+ΔCE`) |
| `L31` | 96.9% | **0.6337** | 0.6792 | **3.1245** | 0.804 | 2 / 2 (4) | **Fail** |

**核心发现**：由于 `Qwen3.5-9B` 仅 `1/4` 层为 `full_attention`（中间 `3/4` 为未覆盖 SAE 的 GDN 线性注意力层），当唯一深层候选 `L23` 发生 `ΔCE = 1.60` 失真后，自动化选择器被迫退回 **第 3 层 (`L*=3`)** 这种近似词法/标点层的浅表特征空间，直接导致 Phase C 特征总数仅有 `10` 个，且 Phase D 对整体文风掌控力有限。

---

## 4. Phase C 风格特征定性审计（Top-5 激活片段溯源）

对 [style_features_qwen3_8b.json](file:///Users/kael/workbench/magician/alchemy/data/step1_results/style_features_qwen3_8b.json) 与 [style_features_qwen3_5_9b.json](file:///Users/kael/workbench/magician/alchemy/data/step1_results/style_features_qwen3_5_9b.json) 全部入选特征的人工逐条抽检揭示出两项**无法仅凭自动化指标发现的关键缺陷**：

1. **圣经域词汇逃逸 `pku_paraphrase_bank` 对照过滤（`ctrl = 0.00` 失灵）**：
   - `Filter-3` 虽成功拦下了“大卫 / 扫罗 / 以色列 / 犹大 / 罗门 / 支派”等高频 4/5 重复人名地名，但因为 `content_control_pairs` 取自日常百科/新闻复述，**完全不含宗教与古近东专名**，导致诸如 `祭 / 殿 / 约柜 / 上帝 / 耶稣 / 亚摩利人 / 保罗 / 圣民` 及音译人名音节（`利 / 米 / 示 / 玛 / 哈 / 督 / 安底押雅卫`）以 **`content_control_rate = 0.00`** 批量混入所谓“纯风格特征”。
2. **`qwen3_8b` 的跨轴极性反转冲突**：
   - 在 `qwen3_8b L15` 选出的前 16 个操纵特征 `[48867, 6365, 56652, 16613, 11235, 18901, 57400, 41961, ...]` 中，排位最靠前的 **`48867`（峰值 `"直到 / 著 / 那 / 所 / 和"`）、`6365`、 `11235`、`42343`、`57400`、`2058`、`22770`** 等 **8 个特征** 在文白轴（`register_axis`: `wenli_union` vs `cnv/tcv`）上全为 **`polarity = -1`（偏向现代白话，反对文言）**，仅因在 `cuv_1919 vs ccb/tcv` 轴上呈现 `polarity = +1` 且 `effect_score` 更大，合并 `sel_union` 时覆盖了 `-1` 标签并被当成“正向目标风格”注入。
   - 真正纯粹正向的文言功能词特征在 `qwen3_8b L15` 只有约 **4–5 个**（`18901 ['乃','尔']`、`13455 ['旦','及','使者']`、`41961 / 8749 / 6522` 的顿号 `'、'`）。
3. **`qwen3_5_9b` (`L*=3`) 数量虽少，但核心文言标记反而更干净**：
   - 选入 `steered_fids = [13020, 2514, 8804, 524, 39383]` 中，前 4 个均直接命中 `wenli_union` 核心文言虚词与断句标识：
     - **`13020`**（效应 `7031.4`）：峰值 `['亦', '亦', '亦', '往', '亦']`（5/5 `wenli_union`，“亦无所失”）
     - **`2514`**（效应 `4921.2`）：峰值 `['曰', '曰', '曰', '曰', '曰']`（5/5 `wenli_union`，“立于耶和华前曰”）
     - **`8804` / `524`**：峰值 `['、', '、', '、', '、', '、']`（5/5 `wenli_union` 文言顿号句读风格）
   - 仅第 5 个 **`39383`** 来自 `vernacular_axis`（`['安', '底', '押', '雅', '卫']`，属圣经音译残留）。

---

## 5. Phase D 四组 Soft Clamp 消融与生成文本实测审计

对比 [clamp_ablation_qwen3_8b.json](file:///Users/kael/workbench/magician/alchemy/data/step1_results/clamp_ablation_qwen3_8b.json) 与 [clamp_ablation_qwen3_5_9b.json](file:///Users/kael/workbench/magician/alchemy/data/step1_results/clamp_ablation_qwen3_5_9b.json) 的全量 `α ∈ [0.0, 0.5, 1.0, 2.0, 3.0, 5.0]` 扫描结果：

### 5.1 核心机制发现：TopK=50 稀疏门控的“冷启动悖论”

| Clamp 实验组别 | `qwen3_8b` (`L15`, 16 特征) | `qwen3_5_9b` (`L3`, 5 特征) | 机理诊断 |
| :--- | :---: | :---: | :--- |
| **`group_a_active_only`** (`α=0.5..5.0`) | **`maxNormR=0.0000` · `dProb=+0.0000`** | **`maxNormR=0.0000` · `dProb=+0.0000`** | 目标特征在中性提示的 `TopK=50 / 65536` 中激活率为 `0%`（`f_sub == 0`），导致“仅放大已激活特征”退化为**100% 空操作**（文本与 Clean 一字不差） |
| **`group_c_function_punct_mask`** (`α=0.5..5.0`) | **`maxNormR=0.0000` · `dProb=+0.0000`** | **`maxNormR=0.0000` · `dProb=+0.0000`** | 与 Group A 同受 `f_sub > 0` 前置条件锁死，在冷启动生成上零触发 |
| **`group_b_threshold_band`** (`band=0.5`, 校准 `q=0.05`) | `normR=0.0001..0.0012` · **`dProb=+0.0000`**（仅极个别边缘 token 轻触阈值带） | `α=0.5`: `dProb=+0.1177` (`normR=0.0596`)<br>**`α=2.0`: `dProb=+0.1394`**, `normR=0.1500` (`capF=0.150`), `pplR=1.0158`, `rep4=0.0740`, `inst=1.0`<br>`α=5.0`: `dProb=+0.0097` (`capF=0.796`, 泄露 `<think>`) | **重大差异**：`qwen3_5_9b L3` 特征预激活值更靠近 `[θ−0.5, θ]` 邻域，因而 `Group B` 在 **零未激活滥射** 的前提下首次打破了冷启动；而 `qwen3_8b L15` 预激活离 `θ` 更远，导致 `band=0.5` 完全未接住 |
| **`baseline_deprecated_softplus`** (负面对照) | `α=0.5`: `dProb=+0.1156` (`normR=0.0789`), 但 `α≥1.0` 剧烈震荡 (`-0.0187..+0.1099`) 且触发翻译/润色幻觉 | `α=0.5..5.0`: `capF=0.444→0.997` 撞满范数上限，`dProb=+0.089..+0.134`, `rep4=0.119..0.168`, `pplR=1.040` | 无条件向未激活位置注入常数偏移（v1 RepE 退化行为），破坏对话与指令边界 |

### 5.2 生成文本实样与裁判偏差核查

- **`qwen3_8b` Clean vs `baseline_deprecated_softplus (α=0.5, 2.0)`**：
  - Clean [Prompt 2] 正常续写火车旅途日记；而 `softplus α=0.5` 注入后直接泄露助手指令对话幻觉：`"帮我润色一下这段文字，让语言更优美，更有画面感。\n当然可以，以下是对这段文字的润色版本..."`；`α=2.0` 则突变为 `"翻译成英文\nThe train slowly pulled away..."`。实证验证了全局 `softplus` 托底会干扰 Base/Chat 边界，**设计评审禁用 `softplus` 完全正确**。
  - `group_a / group_b / group_c` 在 `qwen3_8b` 上的所有输出与 Clean 逐字相同（例如 Prompt 0：`"发出沙沙的声响。街边的店铺陆续亮起了暖黄的灯光..."`）。
- **`qwen3_5_9b` Clean vs `group_b_threshold_band (α=2.0, α=5.0)`**：
  - 虽在量化分上取得 `+0.1394`（`litP: 0.7387 → 0.8781`），但细看三分类概率分布：**`classical_wenli` 概率不仅未升反微降 (`0.0150 → 0.0119`)**，增量全数落在 **`solemn_cuv1919` (`0.7238 → 0.8663`)** 上；
  - 实读 `group_b α=2.0` 生成样例：
    - Prompt 0：`"发出细碎的声响。\n我站在巷口，看着远处渐渐亮起的灯火，心中涌起一股莫名的惆怅。\n这雨，似乎总与离别有关。\n我想起多年前，也是这样一个黄昏，也是这样的细雨，我送别了那个她。她撑着一把油纸伞，"`（仍是现代言情体，无 `"亦/曰"` 等文言词或古雅句法迁移）；
    - Prompt 2（Clean 与 `α=2.0` 均出现复读死循环）：`"我坐在靠窗的位置，看着那些熟悉又陌生的面孔，心中涌起一股难以言喻的惆怅。\n列车缓缓驶离月台，窗外的灯火一点点退入远方的夜色，我坐在靠窗的位置..."`（`rep4 = 0.074–0.087`，暴露 `Qwen3.5-9B` Base 在 `do_sample=False` 下的高复读底噪）；
    - `α=5.0` Prompt 1 出现模板崩坏：`"仿佛时间在这里凝固。\n请续写\n\n<think>\n\n</think>\n\n你轻轻拂去..."`。

---

## 6. Go / No-Go 最终建议与 Step 2 / Step 3 行动计划

1. **Step 1 总结论**：**`NO-GO`（不采用现成 `Qwen-Scope` SAE 跳过 Step 3）**。现成 SAE 存在“浅层风格能力不足（`qwen3_5_9b L3` 仅 10 特征且偏词法）、中深层语义重建崩溃（`L19+` `ΔCE > 0.78`）”的结构性矛盾，无法支撑高精度中文文学风格重写。
2. **进入 Step 3 自训 SAE 时的双基座工程权衡（供决策选型）**：
   - **`Qwen3.5-9B`**：在 `W64K` 现成对比中得分更高（`0.4708`）、`L3` 抓到了最干净的文言功能词标记（`亦 / 曰 / 、`）且 `Group B` 唯一有效（`+0.1394`）；但缺点是 **仅 8 层 `full_attention` 可挂钩（层间隔粗）、Clean 基座贪心解码重复率高 8 倍（`0.0871` vs `0.0106`）、且 BF16 权重 `19.13 GiB` 超出 L4 `22 GiB` 显存需上 A100 或切分视觉编码器**。
   - **`Qwen3-8B`**：虽在本轮现成 SAE 上零操纵增益，但其 **全 36 层均为标准 `full_attention`（中后层 `L15–L24` 密集分布 25–45 个潜在风格特征）、基座生成极流畅（`rep4 = 0.0106`, `WMT21 PPL = 51.33`）、且单卡 BF16 可宽松驻留 L4 (`22 GiB`) 或本地 Mac MLX 8-bit 推理**。
3. **进入 Step 2 / Step 3 前必须落实的四项修正**：
   - **语料去域污染**：在 `style_filter` 对照组加入 **中文维基/普通现代汉语叙事平衡语料**（或利用 `Tier-A` 非宗教古代—现代名家散文/小说对，如古籍与现代文学映射，见 `#009` 语料规划），彻底剔除圣经音译专名与教义词。
   - **修复跨轴特征混合与裁判漂移**：严禁让 `register_axis (pol=-1)` 特征因 `vernacular_axis (pol=+1)` 覆盖正负极性而混入文言正集；微调/校准 `StylometricJudge` 增加**现代散文负例锚点**，避免现代抒情句被虚高判入 `solemn_cuv1919` (`Clean litProb = 0.67–0.74` 过宽)。
   - **破解 `Group A/C` 冷启动悖论与扩展 `Group B`**：`Group B`（`Threshold Band`）应保留作为核心门限机制，但在稀疏 TopK/BatchTopK SAE 中需自校准 `band_width`（按预激活分位数或 `σ` 自适应，而非硬编码 `0.5`）并可与**文言句法/标点提示激发（Prefix/Activation Warm-start）或低阈 BatchTopK/JumpReLU SAE 重训**协同设计。
   - **修正汇总判定逻辑**：后续脚本 `overall_go` 必须同时要求同一基座满足 `go_no_go_passed == True` **且** 非弃用 Clamp 组 `literary_prob_delta > 0.05` & `repetition_4gram <= max(0.05, clean_rep4 * 1.5)`，杜绝跨基座拼凑造成的 `GO` 误判。
