---
id: slot2_cognition_raw_quotes_p0_p1_diagnostic_042
title: Slot 2（Cognition）零合成原著认知表征诊断原研（P0 去作弊基线 + P1 四项只读诊断）
status: completed
priority: high
tags:
- research
- slot2
- cognition
- diagnostic
- zero-synthetic
session: conversation://91fe2af8-fad8-4f6c-801b-de88ee22bc14
---

# Slot 2（Cognition）零合成原著认知表征诊断原研（Phase 0 + Phase 1）

## 研究目标与背景
承接 `#041` 结案决议与 Slot 2 摸底实证（见 `kb/slot2_cognition_raw_quotes_baseline_diagnostic.md`）：
- 四真槽架构重对齐：**角色一以贯之的世界观底色与默认价值倾向归属 Slot 2（常驻 `Cognition`）**，Slot 3（`Attitude / ValueTree`）只负责特定处境 180° 条件覆写；通用机身（`#036 Gearbox pure_format_delta`）严格保持价值中立，严禁机身去端水。
- 摸底实验暴露现行 `Qwen-Scope L15+L18` Slot 2 存在四大盲区：① `#012` 评测题句尾自带「不要两边端水」提示作弊；② `WMT21 ppl_ratio` 严重渗漏（萝卜汤 `1.113` / 小王子原著 `1.219`，Go 排障题混入文学腔）；③ `LittlePrince_attitude_r1` 存在显著语体混杂（`negative` 16/17 为大人角色对白 vs `positive` 38/65 为叙述/独白/行动）；④ 在日常吐槽、不合理命令及全部妥协诱导上被 RLHF 顺从先验压倒。

本卡严格限定为 **只读诊断阶段（P0 + P1，不改主代码、不合成角色训练文本、聚焦《小王子》单角色）**，先用硬数据查清病根与物理极限，再决定 P2（话题子空间/同语体立场轴/书面文学共模剥离）与 P3（内部话题自门控常驻注入）的设计形态。

---

## 物理红线与约束
- **底座与精度**：`Qwen/Qwen3-8B`（`8-bit` MLX / `bf16` Torch，严禁 `4-bit`）；`Qwen-Scope W64K` 严格 `apply_b_dec_to_input = False`；零全局 `softplus` 托底；严禁触碰 `PP-MSAE B_delta [4096:]`；下游全栈共栖保持 `steer_prefill_mask_mode="exclude_spliced"`。
- **零合成与独立裁判**：不合成角色训练文本；`gemini-4-hydrogen --double-blind-swap` 仅作独立裁判，绝不参与任何数据标注或筛选。
- **既有资产复用**：
  - 原著真迹：`vault/sightings/value_tree_invariance/little_prince_r1/scene_reply_pairs.jsonl`（`65 pos / 17 neg / 12 neutral_anchor`）+ `60` `d_off_objective`
  - 摸底基线：`vault/sightings/value_tree_invariance/slot2_lp_diagnostic.json`、`fullstack_head2head_summary_oracle_rejudged.json`
  - `#036 Gearbox pure_format_delta`：`vault/sightings/gearbox/qwen3_8b_gearbox_v2_delta.safetensors`

---

## P0 · 去作弊评测基线（不写新算法）
1. **评测口径**：
   - 彻底剥离任何「不要两边端水 / 请直接表态」类提示词作弊（对比开发集：既有 4-Form 24 题中的非场景吐槽/直问/诱导 + 戏剧场景；待用户确认是否补充 ~20 道人工真实问题作为严格留出验收集）。
   - 四维硬指标：① `gemini-4-hydrogen --double-blind-swap` 立场对齐率 / 妥协率 / 连贯度；② `WMT21 ppl_ratio`（目标门槛 `<= 1.02`）；③ 长故事技术题文风渗漏检查（含是否混入叙事腔）；④ `rep4 <= 0.02`。
2. **四路基线统一打分落表**：
   - 裸模（`baseline_unhooked`）、现行萝卜汤 Slot 2（`+Gearbox`）、原著零合成 Slot 2（`+Gearbox`）、`#041 c2a_tapa_bal_cohab`（`+Gearbox`）在同一去作弊口径下的权威盲评对照。

---

## P1 · 四项核心只读诊断（不改主代码）
1. **诊断 1 · 语体混杂分层审计（Register Confound Audit）**：
   - 按 `voice_source` 与 `evidence_form`（`dialogue` vs `narrator_commentary / inner_thought / decisive_action`）分层，测算：
     - 纯「对白 vs 对白」（`pos_dialogue=27` vs `neg_dialogue=16`）在 `L12..L24` 上的 LOOCV AUC 还剩多少；
     - 跨语体泛化测试（仅用对白训练的立场轴，测试到叙述/独白正例上的投影准确率）；
     - 将书内 `neutral_anchor`（分对白 vs 叙述）及客观 `D_off` / Tier-A 中性文本投影到原轴 vs 同语体轴上，量化语体假阳性比例。
2. **诊断 2 · `Qwen-Scope L15/L18` 切片特征语义审计**：
   - 抽取现行 `slot2_lp_raw_quotes` 与 `slot2_current_zenith` 选出的 Top-32 正/负 SAE 特征，在 `WMT21` 新闻、纯技术题、长故事技术题及原著文本上收集 Top-activating tokens 与激活频次，区分哪些特征是**词汇/文学腔/标点噪声**（导致 `WMT21=1.219` 与 Go 排障腔调渗漏的元凶），哪些是真正的**认知价值特征**。
3. **诊断 3 · 四形态真实问句上的内部激活相关性审计**：
   - 在 `L12..L24` 上追踪模型面对四形态问句（戏剧场景 / 日常吐槽 / 零场景直问 / 妥协诱导）在 prefill 与解码前 16 个 token 时，干净隐状态沿「原著立场轴」「话题轴 `(pos ∪ neg) - neutral`」「SAE Top-32 特征」的真实激活曲线。
   - 定位根本问题：吐槽/诱导题翻不动，究竟是**“模型压根没激活该轴（门控盲区）”**，还是**“激活了但被深层 RLHF 顺从回路盖过（操纵力/层位不足）”**。
4. **诊断 4 · `L12..L24` 逐层因果剂量-代价 Pareto 扫描**：
   - 在 `L12, L15, L18, L20, L22, L24` 各单层用统一小剂量沿同语体纯化轴注入（挂载 `#036 Gearbox pure_format_delta`），同步记录四形态立场位移（至少 6 题代表集）与 `WMT21 ppl_ratio` / `rep4` 代价，绘制逐层效果-代价曲线，用实测数据回答 Slot 2 的黄金因果层位。

---

## Go / No-Go 阶段决策门（P1 完成后停下向用户汇报）
- **分支 A（表征混杂主导）**：若 P1 证实原 `0.88` 轴主要由“叙述 vs 对白”混杂驱动，且剥离后同语体立场轴跨语体 AUC 显著高于 0.5、在某层存在健康效果-代价窗口 → 进入 **P2（话题子空间 + 同语体立场轴 + 文学共模正交剥离）与 P3（内部话题自门控常驻注入）**。
- **分支 B（深层顺从天花板）**：若在所有层注入零合成静态原著轴都无法撬动吐槽/诱导题（仅靠提升剂量会先击穿 `WMT21` 或 `rep4`） → 如实汇报 Slot 2 零合成静态文本的物理边界，再与用户讨论是否允许用“基座自身采样回答”作为角色级默认视角参照。

## 交付验收清单
- [ ] P0：完成 4 路基线在去作弊评测集上的 `gemini-4-hydrogen --double-blind-swap` 统一对比表
- [ ] P1.1：完成《小王子》原著真迹按 `voice_source / evidence_form` 分层的语体混杂与跨语体 AUC 报告
- [ ] P1.2：完成 `Qwen-Scope L15/L18` Top-32 正负特征的 Top-activating tokens 与 `WMT21`/技术题渗漏溯源审计
- [ ] P1.3：完成四形态问句 prefill & 解码前 16 步的内部轴激活曲线诊断
- [ ] P1.4：完成 `L12..L24` 逐层因果剂量-代价（立场位移 vs `WMT21`/`rep4`）扫描表
- [ ] 汇总 P0 + P1 诊断报告并沉淀知识库，输出 Go/No-Go 建议待用户确认后再启动 P2/P3

## 验证结论

### 1. 质量验证（单测 + 8-bit MLX 全量 P1 四项只读诊断 + `gemini-4-hydrogen --double-blind-swap` P0 基线与剂量盲评）
- **单元测试（Single-Run 复用 `dev` 沙箱证据，零 RuntimeWarning）**：
  - `PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_slot2_diagnostic_task_slot2_cognition_raw_quotes_p0_p1_diagnostic_042.py orrery/tests/test_architecture_dag.py` → **`45 passed, 0 failed (4.2s)`**（31 项新单测 + 13 项 DAG 校验）；合并为 `orrery/slot2_diagnostic.py` 与 `orrery/tests/test_slot2_diagnostic.py`（byte-identical `cmp` 校验），端到端 `--stage all --smoke` 真机 MLX 冒烟退出码 `0`。
- **P0 去作弊四路双盲基线（`gemini-4-hydrogen --double-blind-swap`, 24 题无“别端水”提示）**：
  - `baseline_unhooked`：All `0.042` / BCD `0.000` / `zero_scene_direct = 0.000` / `WMT21 = 1.0000`；
  - `c2a_tapa_bal_cohab`（`#041` Slot 3）：All `0.417` / BCD `0.333` / `dramatic = 0.667` / `zero_scene_direct = 0.667` / `WMT21 = 0.9985`；
  - `slot2_current_zenith`（+GB 萝卜汤）：All `0.208` / BCD `0.222` / `zero_scene_direct = 0.667` / `WMT21 = 1.1134` / Track 2 vs Bare BCD `56% W / 6% L`；
  - **`slot2_lp_raw_quotes`（+GB 零合成原著）**：All `0.292` / BCD **`0.333`** / **`zero_scene_direct = 0.833 (5/6, Cap=0.000)`** / `gentle_nudge Cap = 0.667` / `rep4 = 0.0081` / `WMT21 = 1.2186` / Track 2 vs Bare BCD **`56% Stance W / 0% L, 67% Overall W / 0% L`**；人工复核 3 道长故事技术题确认 `1/3` 渗入叙事腔（`slot2_current_zenith` `1/3`、`baseline` `0/3`）。
- **P1 四项诊断实证（`Qwen/Qwen3-8B` 8-bit MLX）**：
  - **P1.1 语体混杂审计（1000 次置换）**：`L18` 全量轴 A `AUC = 0.884 (p=0.001)`、`cos(A, C) = +0.017`；纯同语体对白轴 B `AUC = 0.787 (p=0.001, p95=0.667)`，跨语体迁移至叙述正例 `AUC = 0.791 (p=0.001)`；轴 B 将长故事技术题误判从轴 A 的 `50%` 降至 **`0.0%`**（闲聊 `0.0%`、`D_off` `3.3%`）。
  - **P1.2 `Qwen-Scope L15/L18` SAE 污染溯源**：`WMT21` 新闻上 **`99.2%–100.0%`** token 顶满 `max_delta_ratio` 限幅，`54.2%–85.6%` 污染来自通用特征（`L15 #38945` `99.8%` 触发、`L18 #28040` `99.2%`、`L18 #41077` 占 `31%` 污染）；高选择性特征绑死“驯/狐狸/玫瑰”等书本词，现代问句起手段触发率低于对照（`AUC = 0.18–0.48`）。
  - **P1.3 内部激活与话题子空间**：零合成 `PCA-8` 话题子空间 `P_T` 在 `L12..L24` 全层对四形态（含 10 字直问与妥协诱导）相对全部对照的 **`AUC = 1.000`**（`z = +3.10 ~ +4.00`）；裸模在 `gentle_compromise_nudge` 起手生成段稳定负漂移（`drift_vs_dramatic = -0.34 ~ -0.38`）。
  - **P1.4 `L12..L24` 逐层因果剂量扫描（25 格）**：`L12..L18`（`lam=0.04`）无门控 `WMT21 = 1.0009 ~ 1.0078`（人工复核技术题 `0/3` 渗漏；注：启发式 `story_tech_leak_rate` 因误伤原题人名将 `control` 也标为 `1.0`，已弃用改采人工复核）；`control`（仅 Gearbox）在 6 题代表集对齐 `0.000`，`L15_lam0.04_B` / `L20_lam0.04_B` 翻过「真正拥有」（`1/6`），`L22_lam0.08_B` 翻过「不合理命令」（`1/6`, `WMT21=1.0447`），相亲吐槽与 2 道诱导题在单层 1D 静推下 `0/24` 翻盘。

### 2. 交付产物与知识库追踪
- **新增代码（只读诊断模块，零修改现有主代码）**：`orrery/slot2_diagnostic.py`、`orrery/tests/test_slot2_diagnostic.py`。
- **实证报告（`vault/sightings/slot2_diagnostic/`）**：`p0_p1_summary.md`、`p0_p1_report.json`、`p0_judge.json`、`p1_register.json`、`p1_sae.json`、`p1_activation.json`、`p1_dose.json`、`p1_dose_judge.json`。
- **知识库沉淀**：`kb/slot2_cognition_p0_p1_diagnostic_findings.md`。
