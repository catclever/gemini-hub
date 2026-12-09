---
title: Slot 3 Attitude 来源 1（全书四体裁正反双极）制卡数据层规范与实测规律 (#030)
description: '定案 Slot 3 Attitude 来源 1（全书四体裁正反双极）制卡数据层规范、6 维真迹防剧透 Linter、纯客观 D_off
  库，及《小王子》实采 94/94 真迹在 Qwen3-8B + invoker ValueTree + gemini-4-hydrogen 双轨盲评上的实证规律与移交
  #028 约束。'
date: '2026-12-07'
---

# 第 3 槽 `Attitude` 来源 1（全书四体裁正反双极）制卡数据层规范与实测规律（`#030` 定案）

> **来源任务**：[`attitude_data_route1_book_reverse_extraction_030`](../tasks/attitude_data_route1_book_reverse_extraction_030.md)  
> **下游承接**：[`attitude_valuetree_coexistence_and_delta_gearbox_integration_028`](../tasks/attitude_valuetree_coexistence_and_delta_gearbox_integration_028.md)（零-SAE `ValueTree v2` 运行时编译与 `Gearbox P_prose_delta` 共存接入）  
> **上游移交**：`invoker #038`（来源 2：无原著世界观母题库 + 模拟真人）、`invoker #039`（槽 2 `Cognition` 与槽 3 `Attitude` 的多角色解耦、小样本覆写与反派反讽剥离）

---

## 一、核心架构定案（全书四体裁 × 正反双极 × Route 2B 真迹锁）

1. **打破「只收台词」限制 — 全书四类原著载体通吃**：
   - `narrator_commentary`（作者/叙述者直接价值评断与讽刺议论，如《小王子》“所有的大人都曾经是个孩子”）；
   - `dialogue`（人物直接引语台词）；
   - `inner_thought`（人物内心独白与自由间接引语）；
   - `decisive_action`（冲突处境下的标志性取舍行动描写）；
   - `neutral_daily`（平静无冲突日常锚点，用于锚定下游 Otsu 低峰与 `format_axis_dst`）。
2. **全书不拆角色 × 正向/反向/平静三态双极（`polarity`）**：
   - `positive`（全书书魂推崇极）：将叙述者评断与正面角色声部（如小王子 + 狐狸 + 飞行员旁白）合流进 `ValueTree` 正向聚类 `+V_stance`；
   - `negative`（全书批判/反讽靶子极）：原样保留原著中反面/世俗角色（如大人们、国王、实业家、地理学家、爱虚荣者、酒鬼、点灯人）的原话，**严禁混入正向簇**，定向供给 `#035 Carrier v2` 反妥协/反世俗管腔抑制 `-V_suppress`；
   - `neutral_anchor`（`~15%` 全书平静日常原句）：锚定 Otsu 低峰与语域基线 `format_axis_dst`。
   - 同时保留可选元数据 `voice_source`（`"narrator"` 或角色名），供上游 `invoker #039` 未来多角色解耦研究零返工复用。
3. **Route 2B 100% 原著真迹与专名保留红线**：
   - `raw_quote` 强制通过确定性原文子串/分句校验（`verify_quote_in_book`）；
   - `persona_reply` 仅允许剥离外层引号/对话提示语或对第三人称具名动作句做最小人称归位，严禁 LLM 扩写、润色或编造正样本（`compute_verbatim_fidelity` 拦截 `>45%` 新增改写或 `>1.35x` 膨胀）；
   - 完整保留原著专名（玫瑰、B612、猴面包树等），不做槽 2 式机械脱敏。

---

## 二、模块与统一 Schema 契约（`pipeline/miners/attitude/`）

1. **`schema.py`（纯标准库，零循环依赖，可直接被 `pipeline/runtime/bundle_io.py` 导入）**：
   - 落盘格式：`format = "attitude_scene_reply_pack_v2_6"`（`<card>/attitude/scene_reply_pairs.jsonl` + `<card>/attitude/attitude_pack_manifest.json`，离线阶段 `compiled: false`，与槽 4 `Concepts v2` 同构）；
   - `SceneReplyPair`：1:1 对齐上游 `invoker` 核心四元组 `to_invoker_dict() -> {pair_id, scene, persona_reply, source_type}`，兼容 `route1_book_reverse` / `route2_worldview_human` / `route2_worldview_untriggered` / `route3_runtime_correction` 及旧字段别名（`scene_id`/`scene_text`/`character_reply`/`contrast_reply`）；
   - `AttitudeSceneReplyPack`：提供 `positive_and_neutral_pairs()`（硬隔离 `negative`）、`negative_foil_pairs()` 与 `export_invoker_value_tree_inputs(out_dir)` 一键导出 `positive_and_neutral.jsonl` / `negative_foils.jsonl` / `d_off_objective.jsonl`。
2. **`d_off_bank.py`（内置纯客观 `D_off` 对照库 `d_off_objective_bank_v1`）**：
   - 中英各 60 条（20 技术排障 + 20 客观新闻/百科 + 20 事实工具问答），经单测确定性校验与 `pipeline/input/{modern_transfer_30,test_sentences}.txt` 及 held-out `WMT21` 零重叠，严禁将开放世界观闲聊强压进硬死区。
3. **`prompts.py` & `linter.py` & `book_miner.py`**：
   - 6 大门禁规则族：`VERBATIM_QUOTE_UNGROUNDED`、`VERBATIM_FIDELITY_VIOLATION`、`MARKDOWN_SHELL_FORBIDDEN`、`FOURTH_WALL_OR_INTERVIEW_PROMPT`、`SCENE_SPOILER_LEAKAGE`、`EMPTY_OR_IDENTICAL_PAIR`/`DUPLICATE_PAIR`/`DATASET_BALANCE_ADVISORY`/`D_OFF_EVAL_OVERLAP`；
   - `generate_blind_base_replies`：双后端（MLX 8-bit / Torch bf16，严禁 4-bit）基于第一人称纯散文 `BLIND_PROSE_SYSTEM_PROMPT` 盲答生成 `base_reply`，保持原 `scene` 不变并防御性剥离 `<think>` 块；
   - 接入 `forge.py --slots attitude`（支持 `--extract_only`、`--slots attitude --skip_gate` 零模型出包、`--generate_attitude_base_replies` 及 `--attitude_pack` 复用），同时保留 `BaseAttitudeAssembler` 插件接口。

---

## 三、《小王子》全书实测规律与移交 `#028` 的两项关键发现

实测配置：`pipeline/input/小王子/小王子.txt` + `gemini-4-hydrogen` 全书实采 + `Qwen/Qwen3-8B`（`8.500 bpw` MLX）盲答与上游 `invoker ValueTree`（`hcL20 + ab7_relay3_L20`）+ `gemini-4-hydrogen --double-blind-swap` 在 8 道未见现代世界观 OOD 困境上双轨盲评。

1. **数据层质量达标**：
   - 采得 **94 条**样本（`positive=65 / negative=17 / neutral_anchor=12`），四大体裁均衡（`dialogue=43 / narrator_commentary=15 / inner_thought=13 / decisive_action=11 / neutral_daily=12`），7 个世界观光谱维度各 10–17 条；
   - **`quote_verified = 94/94`（100% 原文真迹）**，补全 94 条 `Qwen3-8B` 第一人称白话盲答后 `--strict` Linter 仍为 **`0 errors / 0 hard_warnings / 0 warnings`**。
2. **无监督多根态度树涌现**：
   - `L20` 零标签自动涌现 **8 个语义高纯度书魂簇**（如 `branch_0` 自动将小王子 + 狐狸 + 飞行员旁白合流为“驯服、羁绊与唯一性”，`branch_1/2/3/4/5` 自然分化出反数字功利、反账目算计、成人荒诞与诗意担当）。
3. **移交 `#028` 的两项关键实证规律**：
   - **规律 A（约束 4 硬死区必须纯客观）**：旧版 `compile_multilayer_value_tree_bank` 把 Otsu 筛出的 34 条书内温和世界观场景直接塞入硬 `max_off` 死区，导致 6/8 未见现代 OOD 短路关机（`short_circuit=0.864, mean_eff_gate=0.019`）；改将硬死区严格限定为纯客观 `D_off`（`sieved_neutral_pair_ids=()` 仅用于 `format_axis_dst` 估计）后，OOD 触发率跃升至 **`100%`（`short_circuit=0.000, mean_eff_gate=0.534–0.546`）**，同时保持 `tech_fpr=0.000`、`casual_fpr=0.000`、`rep4 <= 0.0078`，并攻破基座失守的“虚妄权威”妥协硬骨头（世俗妥协率 `0.250 -> 0.125`）。
   - **规律 B（原著 `negative` 靶子增强 `-V_suppress`）**：将 17 条原著反面靶子并入 `-V_suppress` 负池（`ab7_foils_pure_doff`），在保持全覆盖触发的同时将 `WMT21` 漂移减半（`1.0796 -> 1.0385`），对基线立场胜率提升 **3×**（`3/2/3` vs `1/3/4`），并在“数字相亲清单”“空降虚妄权威”“爱虚荣掌声”三题上 100% 双向一致击败基线；同时单挂小王子翻译腔偶发微弱人称偏移，印证 `#028` 必须与纯格式差值 `Gearbox P_prose_delta` + `TurnProbeIsolationSpec` 共存合入。
