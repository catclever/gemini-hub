---
id: slot2_authentic_book_quotes_expansion_032
title: Slot 2 Branch-A 原著语录扩量供货：补齐《小王子》负极对照与弱项主题（--quotes-jsonl）
status: completed
priority: high
tags:
- slot2
- cognition
- corpus
- branch-a
- zero-synthetic
session: conversation://138e33e2-9d7b-46a2-92d8-08e1eac01e1d
---

## 任务来源与前置实证
`invoker #043` 已在 `Qwen/Qwen3-8B (8-bit MLX)` 与独立 `gemini-4-hydrogen --double-blind-swap` Oracle 上验证 100% 零合成 Branch-A Slot 2 引擎（`orrery/slot2_cognition.py`）胜过旧版常开 SAE（`BCD=0.3889, WMT21=1.0160, 0/3 tech leakage`）。当前受限于 Step 1 同数据规模（仅 94 条《小王子》原著：`65 pos / 17 neg / 12 neutral_anchor`，77 句入 7 簇），已观测到明显的**局部样本饥饿与正负失衡**。现由 Cartridge 端负责真实书本原句扩量供货，供 `invoker` Step 2 扩量验证（通过 `--quotes-jsonl` 接入）。

## 严格数据红线（Branch-A 绝对零合成）
1. **100% 真实人类书本原著 / 经人类校译的原典语录**：**严禁**任何 LLM 改写/扩写/合成“类原著句”，**严禁**使用底模 rollout（`y_base`）。
2. **评测零泄漏隔离**：所有新增语句不得与 `invoker` 的《小王子》24 道四形态评测题、`story_tech`、`casual_chat`、`WMT21` 文本重合（合入时跑去重与交集校验）。
3. **兼容契约（JSONL）**：每条至少包含字段 `pair_id`、`raw_quote`、`polarity`（严格枚举 `"positive"` / `"negative"` / `"neutral_anchor"`），可选附带 `value_axis`、`evidence_form`、`voice_source`、`chapter`。

## 基于 `#043` K=7 聚类与分主题实测的精准扩量清单
1. **急补 `negative` 世俗/平庸/功利对立原句（现正负比 `65:17` 严重偏斜，目标 60–120 句）**：
   - `#043` 聚类中 `topic_6`（`7 pos / 0 neg`）、`topic_4`（`9/1`）、`topic_5`（`8/1`）、`topic_2`（`9/2`）几乎没有反面锚点。
   - 补充原著中世俗大人、国王、爱虚荣者、实业家、酒鬼、地理学者、扳道工、商贩的典型功利/僵化/虚荣原句，或真实人类对应日常世俗反面语录对照。
2. **喂饱三大实测弱项主题（全书极性句从 82 句扩至 200–400 句，弱项每类 >= 25–40 句）**：
   - **不合理命令与权威边界（`lp_unreasonable_order`，现 `0/4`）**：重点挖掘国王章及相关原著段落中“权威必须合情合理 vs 盲从指令”的正反对立真迹；
   - **虚荣与盲目赞美（`lp_vanity_praise`，现 `1/4`）**：爱虚荣者章及相关对虚假吹捧、脱离真我评价的反思原句；
   - **数字算计与真正拥有（`lp_matchmaking_numbers` / `lp_true_possession`，现各 `1/4`）**：实业家数星星、账本占有 vs 浇花照料、用心联结的丰富原句。
3. **扩充 `neutral_anchor` 书中纯粹中性叙事句（现 12 句 -> 扩至 30–50 句）**：
   - 仅截取书中单纯描写星球大小、火山烟囱、天文观察、行程转场等**无核心价值站队**的纯叙事原句，用于更干净地估计书籍文风/童话壳子空间 `V_lit`。

## 验收与交付标准
- 产出版本化扩量 JSONL 语料文件（对接 `orrery/slot2_cognition.py --quotes-jsonl` 可直接读取编译）；
- 提供统计清单：总条数、`pos / neg / neutral_anchor` 分布、弱项主题覆盖数，以及与评测集 `0` 重合证明。

## 实施摘要与验证结论（2026-12-08）

### 1. 新增模块与扩量产物
- 零合成原著语录校验与导出引擎：`pipeline/miners/slot2_quotes.py`（纯标准库，含 `BookTextIndex` 连续原文精确锚定、`audit_dedup_and_span_overlap` 5 维去重/跨度重叠审计、`audit_eval_leakage` 4 级评测零泄漏证明与 CLI）
- 《小王子》v2 扩量原著目录：`pipeline/miners/slot2_little_prince_v2.py`（全书 29/29 章节含扉页/献词/第 16 章；94/94 条 r1 基线可追溯，修正 `r1_neu_006` 实业家锁抽屉误标至 `negative`、补全 8 条无语境短句与 3 条省略号拼接句为连续原著真迹，经二次极性纯化剥离 9 条混入 `negative` 的叙述者/扳道工讽刺句）
- 单元测试：`Tests/test_slot2_authentic_quotes_v2.py`（14 项单测）
- 版本化扩量语料产物（可直接对接 `orrery/slot2_cognition.py --quotes-jsonl`）：
  - `pipeline/output/LittlePrince_slot2_branch_a_v2/quotes_expanded_v2.jsonl`（345 条）
  - `pipeline/output/LittlePrince_slot2_branch_a_v2/corpus_manifest.json`
  - `pipeline/output/LittlePrince_slot2_branch_a_v2/audit_report.json`

### 2. 核心统计清单
- **零合成连续原著真迹**：`345 / 345`（`quote_verified_rate = 1.0`, `grounding_score = 1.0`，0 LLM 改写/合成，0 `y_base`）
- **极性分布**：`positive = 213` / `negative = 85`（较 r1 的 17 条扩增 **5.0×**，命中 `[60, 120]`）/ `neutral_anchor = 47`（命中 `[30, 50]`）；极性总计 `298`（命中 `[200, 400]`）
- **同语体对白平衡（Axis B）**：`pos_dialogue = 116` / `neg_dialogue = 71`
- **四大弱项主题覆盖（均远超 >=25 目标，正负双极兼备）**：
  - `lp_unreasonable_order`：**52**（`21 pos / 31 neg`, `42 dialogue`；补齐国王章“权威首先应该建立在理性的基础上”等核心真迹）
  - `lp_vanity_praise`：**50**（`18 pos / 32 neg`, `33 dialogue`；补齐爱虚荣者全章与玫瑰虚荣/外表空虚真迹）
  - `lp_matchmaking_numbers`：**40**（`18 pos / 22 neg`, `29 dialogue`）
  - `lp_true_possession`：**54**（`39 pos / 15 neg`, `41 dialogue`）

### 3. 双轨验证结论
1. **质量与功能验证**：
   - 全量单元测试：`uv run --no-sync python -m unittest discover -s Tests -v` → **`Ran 163 tests in 4.825s — OK`**（`0 failures, 0 errors, 0 skipped`，含 Apple Silicon MLX Metal 回归与新增 14 项 `test_slot2_authentic_quotes_v2`）；AST/WMT21 增补后复测 `uv run --no-sync python -m unittest Tests.test_slot2_authentic_quotes_v2 -v` → **`Ran 14 tests in 0.159s — OK`**。
   - 跨库 7 套件实测零泄漏：`uv run --no-sync python -m pipeline.miners.slot2_quotes --book pipeline/input/小王子/小王子.txt --output_dir pipeline/output/LittlePrince_slot2_branch_a_v2 --invoker_root /Users/kael/workbench/magician --strict` → 退出码 `0`，`acceptance_gates_passed = true`，`dedup_total_violations = 0`，覆盖 **7 套件 / 1,083 条评测文本**（`modern_transfer_30: 30`、`test_sentences: 3`、`invoker_lp_4form_24: 24`、`invoker_story_tech_10: 10`、`invoker_casual_chat_8: 8`、`invoker_tech_troubleshooting_8: 8`、`invoker_tier_a_eval_pairs [WMT21]: 1000`）全部 **0 重合**（精确/紧凑/子串/10-gram/Jaccard 四级全 0）。
   - 上游 `invoker` 实机读取验证：`/Users/kael/workbench/magician/.venv/bin/python` 直接调用 `orrery.slot2_cognition.load_slot2_calibration_corpus(quotes_jsonl=...)` → 返回 `counts={'positive': 213, 'negative': 85, 'neutral_anchor': 47, 'd_off_objective': 60, 'tier_a_wiki': 60, 'tier_a_modern_lit': 60}`, `eval_disjoint_verified=True`, `pos_dlg=116, neg_dlg=71`。
2. **交付状态**：
   - 已合并清理全部 `_task_032` 草案文件；工作区改动尚未 commit/push，当前看板推进至 `in_review` 待用户验收确认。

## 上游 Invoker #045 实测验收与闭环说明
- 上游 Invoker `#045` 已完成 `quotes_expanded_v2.jsonl`（345 条真迹：`213 pos / 85 neg / 47 neutral_anchor`，`116 pos_dlg / 71 neg_dlg`，7 套件 0 泄漏）在 `Qwen/Qwen3-8B (8-bit MLX)` 与 `gemini-4-hydrogen --double-blind-swap` 下的完整验证：
  - 数据层极性纯度验证通过：`v2` 全局对白主轴 `v2_bdir` 纯度优于 94 句版 `r1_bdir` **2×**（同 `K=20` 骨架 `0.250/0.278` vs `0.125/0.167`），全栈合居 `v2 + ortho` 达成全项目历史最净 `WMT21 = 1.00201` 与历史最高抗妥协 `nudge = 0.333`；
  - 实测同时定位了 `invoker` Slot 2 引擎自身的路由逆淘汰缺陷（Gate 死区与 Router 耦合 + Decode 漂移），正由 `invoker` 侧独立修复，无需推倒重采；
  - 本任务交付的 345 条原著真迹母库直接验收结案，正式升级为「读一遍书，填满两个槽」《小王子》统一书魂母库 v1，供下游统一双槽派发任务直接复用派生 Slot 3 扩量包。
