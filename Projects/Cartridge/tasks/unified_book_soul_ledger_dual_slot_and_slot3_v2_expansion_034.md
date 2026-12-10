---
id: unified_book_soul_ledger_dual_slot_and_slot3_v2_expansion_034
title: '「读一遍书填满两个槽」统一书魂母库协议与基于 #032 345 句母库派生 Slot 3 扩量包'
status: completed
priority: high
tags:
- slot2
- slot3
- unified-ledger
- attitude-expansion
- one-pass-book
session: conversation://138e33e2-9d7b-46a2-92d8-08e1eac01e1d
---

## 任务背景与架构目标（「读一遍书，填满两个槽」）
接 `#030`（Slot 3 来源 1 全书四体裁 94 条规范）、`#032`（《小王子》全书 345 条零合成真迹母库 `quotes_expanded_v2.jsonl`，已验收结案）及上游 `invoker #044/#045` 架构共识：
此前 Slot 3 (`#030`) 与 Slot 2 (`#032`) 各自独立重读同一本原著、重复执行几乎同构的五体裁抽取与原文子串校验，既浪费 API 又导致数据资产割裂。本任务确立 Cartridge **「单次读书统一书魂母库（Canonical Book Soul Ledger）-> 双槽分流编译」** 标准范式，并**直接盘活 `#032` 已采出的 345 条《小王子》真迹母库**，零重采派生出 Slot 3（Attitude / ValueTree）扩量处境反应包，同步支撑上游 `invoker` 跑通「一本原著、双槽满血合居」标杆验收。

## 核心交付要求
1. **统一母库协议定型（`BookSoulLedger` / 兼容现有 Schema）**：
   - 明确「读一遍书 -> 一份 100% 确定性原文校验真迹母库」的统一字段契约：`raw_quote`（`verify_quote_in_book` 强校验）、`polarity`（`positive / negative / neutral_anchor`）、`evidence_form`（`dialogue / narrator_commentary / inner_thought / decisive_action / neutral_daily`）、`voice_source`、`value_axis`、`chapter_or_span`、`trigger_context`（原书前文冲突摘要）；
   - 双槽分流投影规范：
     - **Slot 2（Cognition 常驻认知透镜）**：零合成直读高概念密度真迹（`dialogue` + `narrator_commentary` + 凝练 `inner_thought`）及 `neutral_anchor`（拟合 `V_lit` 剥离文学壳），无需生成 `scene` 与 `base_reply`；
     - **Slot 3（Attitude / ValueTree 条件价值态度）**：消费全四类冲突张力真迹（特别保留 `decisive_action` 如“放下锤子与死亡焦虑抱紧小王子”等黄金抉择，核心交锋对白与 Slot 2 同源双吃），配对零剧透处境锚点 `scene` + 8-bit MLX/bf16 裸模第一人称散文盲答 `base_reply`；
     - **严守 `#030` 红线**：`negative` 原著反面角色原话硬隔离出正向聚类并直供 `-V_suppress`；硬死区严格锁定纯客观 `D_off`，严禁把 `neutral_anchor` 或温和世界观句塞入硬死区；保留原著专名不做槽 2 式机械脱敏。
2. **盘活 `#032` 现成 345 条母库，一键派生《小王子》Slot 3 扩量包（`v2`）**：
   - 源母库：`/Users/kael/workbench/Cartridge/pipeline/output/LittlePrince_slot2_branch_a_v2/quotes_expanded_v2.jsonl`（345 条：`213 pos / 85 neg / 47 neutral_anchor`，7 套件 1,083 评测句 0 泄漏）；
   - 为其中带冲突张力的 `positive`（覆盖全部四体裁，目标 ~180–213 条）与 `neutral_anchor`（47 条）基于原书上下文逆向提炼零剧透现代/通用处境锚点 `scene`，经 6 维真迹防剧透 Linter（`--strict` 0 errors）校验，并用 `Qwen/Qwen3-8B`（8-bit MLX / `8.500 bpw`，严禁 4-bit）生成第一人称散文盲答 `base_reply`；
   - 同步将 85 条原著 `negative` 成人世俗原话（较 `#030` 的 17 条扩充 **5.0×**）规范导出为 `negative_foils.jsonl`，重点覆盖 `casual_gripe`（日常吐槽）与 `gentle_compromise_nudge`（温和妥协诱导）弱项场景；
   - 输出标准 `attitude_scene_reply_pack_v2_6` 包及 `export_invoker_value_tree_inputs` 导出目录（`positive_and_neutral.jsonl` / `negative_foils.jsonl` / `d_off_objective.jsonl`），移交上游 `invoker` 进行 345×345 双槽满血合居实测。
3. **验证与文档闭环**：
   - 补齐/运行 `pytest` 校验统一母库分流、Linter 6 维门禁、0 评测集泄漏及 `forge.py` 复用入口；
   - 保留 `#032` 成果不破坏向后兼容，并同步更新关联任务 `#028` / `#033` 引用路径。

## 上下游交接备注（Handoff Context）
- 由上游 `invoker` 主对话（`conversation://91fe2af8-fad8-4f6c-801b-de88ee22bc14`）与用户共同拍板立项；上游正在同步执行 `invoker #046` 修复 Slot 2 引擎路由逆淘汰缺陷。本卡启动后请重点检查 `#030` KB 规范 `slot3_attitude_route1_dual_pole_data_layer_spec.md`。

## 验证结论

### 1. 质量验证（Dual-Track Quality Track）
- **合并后全量单测（单次运行）**：`uv run --no-sync python -m unittest discover -s Tests -v` -> **`Ran 171 tests in 4.385s — OK`**（`0` failed, `0` errors, `0` skipped；含新增 `Tests/test_book_soul_ledger_v2.py` 8 项单测及实时 8-bit MLX 测试）。
- **零重挖《小王子》双槽实跑派生（Stage A + Stage B）**：
  - 输入：`pipeline/output/LittlePrince_slot2_branch_a_v2/quotes_expanded_v2.jsonl`（`345` 句真迹）+ `pipeline/output/LittlePrince_attitude_r1`。
  - 产物规模与完整性：`345` 条全满载（`positive: 213 / negative: 85 / neutral_anchor: 47`；`dialogue: 187 / narrator_commentary: 60 / neutral_daily: 47 / inner_thought: 32 / decisive_action: 19`；四阶段 `1:82 / 2:102 / 3:81 / 4:80`），`345/345` 具备 `quote_verified=true`、`scene`、`persona_reply` 与 `base_reply`。
  - LLM 增量与盲答统计：精准复用干净 `r1` 条目 `86` 条（跳过不洁 `r1_expanded` 8 条），`gemini-4-hydrogen` 并行反推 `259/259` 一次性成功（`0` fallback / `0` retry / `0` 剧透）；`Qwen/Qwen3-8B`（`8.500 bits per weight` MLX `affine g64`）生成 `259` 条增量盲答 + 保留 `86` 条 `r1` 基座回答（`0` empty_outputs / `0` think_stripped）。
  - 严苛质检与防泄漏门禁：`AttitudeDataLinter(strict=True)` 通过（`0 errors / 0 hard_warnings / 0 warnings`）；`raw_quote`、`persona_reply`、`scene`、`base_reply` 4 字段对 `7` 套评测集（含 live `invoker` `WMT21`、`modern_transfer_30`、`test_sentences`）均 `0` 重合（`four_field_eval_audit.passed=true, total_overlaps=0`）。
- **集成与下游实载校验**：
  - `pipeline/output/LittlePrince_book_soul_ledger_v2/slot2/quotes_expanded_v2.jsonl` 与 `#032` 逐条 `345/345` (`pair_id` + `raw_quote`) 严格一致，并经 `/Users/kael/workbench/magician` `orrery.slot2_cognition.load_slot2_calibration_corpus` 实载验证通过（`213 pos / 85 neg / 47 neu / 60 d_off / 60 tier_a_wiki / 60 tier_a_modern_lit / eval_disjoint_verified=True`）。
  - `uv run --no-sync python -m pipeline.forge --book pipeline/input/小王子/小王子.txt --name lp_ledger_att_smoke --output_dir /tmp/test_forge_att_034 --book_ledger pipeline/output/LittlePrince_book_soul_ledger_v2 --slots attitude --extract_only --strict_attitude_lint` 端到端通过，正确生成 `_work/slot2_projected_quotes.jsonl` 与 `_work/attitude/`。
  - 实测记录下游 `invoker` (`orrery/value_tree_invariance.py`) 接管 `v2` 时需适配两处既有逻辑：`load_little_prince_r1_dataset` 的 `r1_neu_` 前缀判定（见 `kb/unified_book_soul_ledger_dual_slot_spec.md`）与 `_try_load_reusable_base_replies` 对 `{pair_id: base_reply}` 字典格式的解析兼容。

### 2. 交付链路与收尾状态（Delivery Track）
- **正式合入文件**：`pipeline/miners/book_soul_ledger.py`、`pipeline/miners/attitude/ledger_deriver.py`、`pipeline/miners/attitude/schema.py`、`pipeline/forge.py`、`pipeline/miners/__init__.py`、`pipeline/miners/attitude/__init__.py`、`Tests/test_book_soul_ledger_v2.py`；已彻底清理 `_task_034` 草稿、关联 `.pyc` 及 `.bak.py` 备份文件。
- **交付数据资产**：`pipeline/output/LittlePrince_book_soul_ledger_v2/` 与 `pipeline/output/LittlePrince_attitude_v2/`（含 `invoker_inputs/{positive_and_neutral.jsonl, negative_foils.jsonl, d_off_objective.jsonl, blind_base_replies.json}`）。
- **知识库沉淀**：`kb/unified_book_soul_ledger_dual_slot_spec.md`。
- **当前状态**：推进至 `in_review` 等待用户最终验收；已按生命周期规则保持 `dev` 子代理闲置留存至验收闭环。

### 3. 验收闭环
- 下游 `invoker`（`conversation://91fe2af8-fad8-4f6c-801b-de88ee22bc14`）已基于本任务产出的 345 句《小王子》双槽扩量包完成 `#049` / `#050` 全量双盲实测并结项（`#050` Commit `a68941e`）。
- 用户确认验收通过，任务正式推进至 `completed`，闲置 `dev` 子代理已静默回收。
