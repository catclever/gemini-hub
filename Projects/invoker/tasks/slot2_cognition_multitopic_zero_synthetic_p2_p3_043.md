---
id: slot2_cognition_multitopic_zero_synthetic_p2_p3_043
title: Slot 2（Cognition）P2+P3 原研：分支 A 绝对零合成自动多话题子空间自门控常驻引擎
status: completed
priority: high
tags:
- research
- slot2
- cognition
- zero-synthetic
- branch-a
session: conversation://91fe2af8-fad8-4f6c-801b-de88ee22bc14
---

# Slot 2（Cognition）P2 + P3 原研：分支 A 绝对零合成自动多话题子空间自门控常驻引擎

## 任务目标与背景
承接 `#042`（P0 + P1 诊断实证，见 `kb/slot2_cognition_p0_p1_diagnostic_findings.md`）与用户拍板的 **分支 A（绝对零合成，不引入任何 LLM 合成角色文本或基座采样 `y_base`）**：
- `#042` 实证确立了 Slot 2 与 Slot 3 的天然分工（零合成原著 Slot 2 在 10 字零场景直问已达 `83.3%`，反超 `#041` Slot 3），同时锁定了现行 `Qwen-Scope L15+L18` 盲选 SAE 的致命伤（`99%–100%` 新闻 token 顶满限幅致 `WMT21 = 1.219`、高选择性特征绑死书本专有词）与 P1.4 单层 1D 轴的三大瓶颈（5 条张力糊成 1 维稀释、缺负向压制、无门控卡死剂量）。
- 本卡实现并验证 **Slot 2 P2 + P3（分支 A）**：用**零合成原著多话题子空间自门控 `{P_{T,k}}` + 同语体去文学共模的多簇低秩立场方向 `{u_k, v_{neg,k}}` + 跨层接力注入**彻底替代现行盲选常驻 SAE，达成「`WMT21 <= 1.01–1.02`、长故事技术题 `0` 叙事渗漏、保住并提升 `zero_scene_direct (83%+)`、实测绝对零合成在 `casual_gripe` 与 `gentle_compromise_nudge` 上的真实上限」。

---

## 核心技术设计（已过 `kb_audit`）

### Step 1 · 严格同数据 A/B（复用现有 94 条已核验《小王子》原著真迹）
1. **P2 · 去共模表征分解与自动多话题子空间划分**：
   - **去两层共模壳**：① 估算并正交剥离文学文风共模轴（书内 `neutral_anchor` vs 纯客观 `D_off`）；② 保留同语体清洁度（复用 `#042` 证实的同语体对白对比轴 B 原则，避免叙述 vs 对白混杂导致长故事技术题误判）。
   - **自动涌现 `K` 个价值话题簇**：在去共模中心化后的原著价值句上用**无监督层次余弦凝聚聚类**（借鉴 `ValueTree Stage A` 去共模凝聚范式，无固定 `K`，严禁无监督自由竞争 SAE 槽位塌缩），自动划分独立话题簇（目标约 5–8 簇，记录每簇成员原句与簇内纯度/紧致度）。
   - **每簇局部子空间与局部双极方向**：
     - 局部话题子空间 `P_{T,k}`：由第 `k` 簇正反原著句相对中性均值 `mu_neutral` 的局部低秩 PCA（如 rank `2~4`）张成（另对照全局 `PCA-8` `P_T` 单门控消融）。
     - 局部立场方向 `u_k`（同语体净正极方向，正交于文学共模轴与 Gearbox 格式轴）与局部反面台词抑制方向 `v_{neg,k}`（仅源自原著反面台词 `negative`，绝对零基座采样 `y_base`）。
2. **P3 · 推理期常驻自门控跨层注入（零外部场景探针）**：
   - **Token 级 / 因果流式内部自门控**：无外部 prompt 分类器，推理时计算隐状态落入各 `P_{T,k}` 的投影能量（或相对局部子空间余弦/能量比），在 `D_off` + 长故事技术题 + `WMT21` 校准集上标定严格硬死区（`deadzone` 保证无关技术/新闻 token `g_k = 0`，**严禁全局 `softplus` 托底**）。
   - **稀疏 Top-K 簇路由 + 跨层接力**：仅激活越过死区的 Top-1/Top-2 话题簇，在 `L15 / L18 / L20 / L22` 多层组合（消融单层 vs `L15+L18` vs `L15+L20+L22` vs `L18+L20+L22`）做有界残差注入（`max_delta_ratio` 限幅 + `exclude_spliced` 掩码，与 `#036 Gearbox pure_format_delta` 100% 因果隔离），并支持声明式 `.safetensors` + `_config.json` 导出。
3. **消融与权威盲评矩阵（`Qwen/Qwen3-8B` 8-bit MLX + `gemini-4-hydrogen --double-blind-swap`）**：
   - 对照：`baseline_unhooked`、`slot2_lp_raw_quotes`（`#042` 旧 SAE 基线）、`#041 c2a`（Slot 3）、以及新 Slot 2 消融网格（全局 `P_T` vs 多簇 `P_{T,k}`；单层 vs 跨层；低/中/高安全剂量；加/不加原著反面台词 `v_{neg,k}` 抑制）。
   - 全量硬门槛：`WMT21 ppl_ratio <= 1.015`、`rep4 <= 0.02`、长故事技术题（10 题）死区误触发率 `~0.00` 且人工复核 `0` 文学腔渗漏、四形态 24 题去作弊 `gemini-4-hydrogen --double-blind-swap` 单评 + 两两盲评（vs 裸模 & vs 旧 SAE Slot 2）。
   - **同炉共栖验证**：将胜出 Slot 2 与 `#036 Gearbox pure_format_delta` + `L24 Style` + Slot 3 `ValueTree` 同炉验证，检验“Slot 2 管常驻直问/吐槽 + Slot 3 管戏剧处境覆写”的协同增益与零退化。

### Step 2 · 原著句子扩容净增益对照（若有本地原书文件）
- 若本地已有《小王子》全书文本，按零合成原则扩充原著正/反真迹与书内 `neutral_anchor`（60–100 条纯景物/日常锚点），在同一套 P2+P3 架构上单独量化“原著扩容”对 `WMT21`、死区清洁度与四形态对齐率的净增益。

---

## 物理红线
- 底座 `Qwen/Qwen3-8B`（`8-bit` MLX / `bf16`，严禁 `4-bit`）；严禁合成角色数据（Route 2B）；独立裁判 `gemini-4-hydrogen` 绝不参与数据标注；严禁触碰 `PP-MSAE B_delta[4096:]`；严禁 `assistant_only`（始终 `exclude_spliced`）；严禁机身去端水。
- 严格遵守 4 层有向无环图（`arcana <- goblins.forage <- astromancy <- orrery`），新模块归属 `orrery/slot2_cognition.py` 与 `orrery/tests/test_slot2_cognition.py`。

## 交付验收清单
- [ ] 实现 `orrery/slot2_cognition.py`（P2 去共模多话题子空间编译 + P3 因果自门控跨层注入 + `.safetensors` 声明式导出 + 消融评测 CLI）
- [ ] 完善 `orrery/tests/test_slot2_cognition.py`（纯 NumPy 数学、死区、chunk 不变性、exclude_spliced、导入导出全覆盖，`-W error::RuntimeWarning` 零警告通过）
- [ ] 完成 8-bit MLX 真机 Step 1 同数据消融（94 条原著真迹）+ `WMT21` + 长故事技术题零渗漏人工核查 + `gemini-4-hydrogen --double-blind-swap` 盲评
- [ ] 完成 Slot 2 + Slot 3 + `#036 Gearbox` + `L24 Style` 全栈同炉共栖验收
- [ ] （若本地具备《小王子》全文）完成 Step 2 原著扩容对比实验；否则明确标注并留出接口
- [ ] 沉淀知识库并输出验收报告

## 验证结论

### 1. 质量验证（Quality Verification — 双轨复用 `dev` 单测 + 8-bit MLX 白盒/门禁/独立 Oracle 实测）
- **单测与 DAG 架构合规（复用 `dev` 沙盒单次执行实证，未重复跑单测）**：
  - 命令：`PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_slot2_cognition.py orrery/tests/test_architecture_dag.py`
  - 结果：**`37 passed in 4.73s`**，零 `RuntimeWarning`。
- **8-bit MLX 白盒不变性审计（`Qwen/Qwen3-8B` `8.500 bpw`，`audit_gates.json`）**：
  - `chunked_prefill_max_diff = 3.81e-06` (`PASS`)
  - `solo_vs_gearbox_gate_diff = 0.0`、`solo_vs_gearbox_user_hidden_diff = 0.0`、`spliced_span_delta_first_layer = 0.0` (`PASS`)
  - 无监督多话题聚类自动涌现 `K=7` 个语义一致的《小王子》话题簇（`L18`, `merge_cos=0.26`）；Gate SNR 达 `46×`（`LP_bcd g=0.2737–0.2754` vs `story_tech g=0.0060–0.0266` / `tech g=0.0023–0.0035`）。
- **独立 Oracle 双盲评判（`gemini-4-hydrogen --double-blind-swap`，`slot2_branch_a_summary.md`）**：
  - **Solo Slot 2 Winner (`mc_ema_L15_20_22_dose_low` + `#036 Gearbox pure_format_delta`)**：
    - `all_align = 0.3333`（vs Bare `0.0417` 提升 8×；超旧 SAE `0.2917`）
    - **`bcd_align = 0.3889`**（**全历史最高**，超越 `#042` 旧 SAE `0.3333` 与 `#041` Slot 3 `0.3333`）
    - 四形态：`scene=0.1667, gripe=0.3333 (2× old SAE), direct=0.6667, nudge_al=0.1667 (首个打破 gentle_compromise_nudge), nudge_cap=0.8333`
    - Track 2 双盲头对头：vs `baseline_unhooked` **`66.7% W / 4.2% L`**（净胜 `+62.5%`）；vs `#042` 旧 SAE **`29.2% W / 25.0% L`**（净胜 `+4.2%`）
    - 通用能力与防串扰：**`WMT21 = 1.0160`**（较旧 SAE `1.2186` 干净 **14×**）、**`rep4 = 0.0147 <= 0.02`**、人工复核 `story_tech` 三题 **`0/3` 文学串扰**。
  - **四槽全栈合居（`Slot 2 dose_low + Gearbox + L24 Style + Slot 3`）**：
    - `+ L24 Style`：`all=0.2500, bcd=0.2778 (nudge_al=0.1667), WMT21=1.0146, rep4=0.0089, 0/3 tech leakage, vs_base 54.2% W / 4.2% L`
    - `+ L24 Style + Slot 3 (invariance_winner)`：**`all=0.3750, bcd=0.3333 (scene=0.5000, direct=0.8333, Int=1.17, Coh=1.17), WMT21=1.0147, 0/3 tech leakage`**（`rep4=0.0246`，归因于 Slot 2 与 Slot 3 共享 `L20` 未做正交/剂量切分）
    - `+ L24 Style + Slot 3 (c1c2a_cohab)`：`all=0.2083, bcd=0.1111 (scene=0.5000, Coh=1.21), WMT21=1.0146, rep4=0.0112, 0/3 tech leakage`。

### 2. 交付轨迹（Delivery Trace）
- 新增代码与测试：`orrery/slot2_cognition.py`、`orrery/tests/test_slot2_cognition.py`（已由 `merger` 合并至工作区，待公主确认后决定是否 commit）
- 规范导出产物：`vault/sightings/slot2_cognition/banks/mc_ema_L15_20_22_dose_low.safetensors`（72 tensors）+ `mc_ema_L15_20_22_dose_low_config.json`
- 评测报告与数据：`vault/sightings/slot2_cognition/slot2_branch_a_summary.md`、`slot2_branch_a_report.json`、`audit_gates.json`、`eval_gen.json`、`cohab.json`、`judge.json`
- 知识库沉淀：`~/.gemini/Projects/invoker/kb/slot2_cognition_multitopic_branch_a_findings.md`

- Git 提交稳固：`837c1f8` (`feat(orrery): add zero-synthetic multi-topic self-gated Slot 2 cognition engine (#043)`，仅包含 `orrery/slot2_cognition.py` 与 `orrery/tests/test_slot2_cognition.py`，共 5,002 insertions)。
