---
title: Cartridge v2.4 制卡机制全链路技术规范（Card-Forging Mechanism SSOT）
description: Cartridge v2.4 四真槽卡带制卡机制全链路技术规范（聚焦槽 1 Style、槽 2 Cognition、预留槽 3 Attitude
  与槽 4 Concepts v2 解耦炼囊；机身部分另案演进暂不展开）。
date: '2026-12-06'
---

# Cartridge v2.4 制卡机制全链路技术规范（Card-Forging Mechanism SSOT）

**定案日期**：2026-12-06  
**适用版本**：`LSA-Cartridge v2.4`（重构后 `pipeline/forge.py` + `pipeline/miners/` + `pipeline/runtime/`）  
**文档边界声明**：
1. 本文档严格聚焦**书魂/角色卡带侧的四真槽制卡机制**（`Style` / `Cognition` / `Attitude` [预留] / `Concepts v2`）。
2. **对话器机身暂不入档**：机身侧（`chassis/` 与 `pipeline/runtime/{gearbox,plasticity}.py` 等通用交互能力）仍在持续演进升级中，由机身侧另案维护，本规范不展开其内部设计或控制细节。
3. **第 3 槽 `Attitude` 明确预留**：该槽位的架构接口、数据占位契约与先导突触底座已就位，具体采集与建树机制将在看板任务 `#023`（`attitude_data_route2_worldview_question_bank_023`）继续讨论定型。

---

## 一、四真槽卡带总体正交分工

Cartridge v2.4 废除了 v2.0 静态软提示词（`logic_prompt.safetensors`）与词面补丁（`keyword_patch.safetensors`），以 `pipeline/forge.py` 为唯一制卡总控，将卡带本体正交切分为四类作品/角色专属资产槽位：

| 槽位 | 名称 | 核心职责 | 实现模块 (`pipeline/miners/`) | 母炉 / 载体约束 | 工程状态 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **槽 1** | **`Style`**（语言风格） | **怎么说话**：句法节奏、修辞质感、行文气韵（支持 `--base_card` 跨卡热混搭） | `style_miner.py` + `soul_assembler.py` | 中文 `PP-MSAE B_delta [d_content, d_sae)`（`L18` thought + `L24` style）；英文全分区 `Qwen-Scope W64K` | ✅ **全链路投产** |
| **槽 2** | **`Cognition`**（认知倾向） | **平时怎么看世界**：全天候日常思维透镜、比喻与归因直觉（跳过冲突与具体剧情） | `cognition_miner.py` + `soul_assembler.py` | `Qwen-Scope W64K L15+L18` 或严格限定在 `B_content [0, d_content)`；双向正负切片，无 `softplus_floor` | ✅ **全链路投产** |
| **槽 3** | **`Attitude`**（条件价值态度） | **遇事怎么选、爱憎什么**：替代旧静态 `Logic`，按处境触发的条件价值取向与因果态度树 | **预留接口**：`attitude/base.py`；先导底座：`bridges/{bridge_assembler,bridge_verifier}.py` | 预留 `BaseAttitudeAssembler`、`AttitudeDataSlotSpec` 与 `SceneReplyPair`；`B_content` 条件因果突触 | ⏸️ **架构预留 · 待 `#023` 讨论** |
| **槽 4** | **`Concepts v2`**（原子概念胶囊） | **知道什么**：时间线锁定的世界观底包与角色限知主观覆写胶囊（零手工触发词、零黑名单） | `capsules/{schema,linter,prompts,stage_splitter,world_miner,overlay_miner}.py` | Step 1 `world_base` + Step 2 `persona_overlay`（`concepts/capsules.jsonl`，`format: concept_capsule_pack_v2_4`） | 🌗 **离线炼囊与质检投产 · 在线 Atlas 路由待 `#011` (`compiled: false`)** |

### 全局不可违背物理铁律（来源于 `IRON_RULES.md` 与 `graveyard/`）
1. **精度红线**：`Qwen/Qwen3-8B` 制卡与评测仅允许 `8bit` MLX 或 `bf16`/`fp16`/`8bit` PyTorch；`validate_v2_1_precision` 对 `4bit` / `int4` / `nf4` / `fp4` 均直接抛出 `ValueError`。
2. **`apply_b_dec_to_input` 按炉分流**：严禁盲目扣减 `b_dec`。`PretrainedSAE` 解析伴生 `_config.json` / `config.json` / `.safetensors` 元数据，仅在 `apply_b_dec_to_input == True` 时于 `slice_subdictionary` 折叠 `-W_enc_slice @ b_dec`；`PP-MSAE` 与 `Qwen-Scope W64K` 均保持 `False`（直接计算 `pre = x @ W_enc.T + b_enc`）。
3. **分区物理隔离（`d_content_guard`）**：分区母炉（`0 < d_content < d_sae`）上，`Style/Thought` 严格限定在 `B_delta [d_content, d_sae)`；`Cognition/Concept/Logic` 严格限定在 `B_content [0, d_content)`，越界切片抛出 `ValueError`。
4. **严禁全局 `softplus_floor`**：`forge.py` 固定产出 `clamp_mode = "group_b_threshold_band"`，绝不写入 `softplus_floor` 托底偏置；`forge.py` 对旧槽位固定写入 `concept_slices=None`（`manifest["concept"] = {"mode": "disabled"}`）与 `logic_slices=None`。

---

## 二、统一制卡总控流水线（`pipeline/forge.py`）

`forge_cartridge(...)`（CLI：`uv run python pipeline/forge.py` 或 `cartridge-forge`）执行六阶段确定性编排：

1. **前置校验与基础配置解析**：
   - 调用 `validate_v2_1_precision` 校验 `--precision` 与 `--model`；
   - 解析 `--slots`（合法集合 `ALLOWED_FORGE_SLOTS = ("style", "cognition", "attitude", "concepts")`，默认 `"style,cognition"`）；若含 `"attitude"` 但未注入注册好的 `BaseAttitudeAssembler` 实例，立即抛出 `NotImplementedError` 提示先待 `#023`/`invoker #025` 合入；
   - 通过 `pipeline.libs.text_utils.resolve_book_path` 定位原著文件（支持绝对/相对路径或 `pipeline/input/<book>`），确定中间缓存目录 `work_dir`（默认 `<output_dir>/_work`）；若提供 `--base_card`，通过 `load_cartridge_bundle` 读取旧卡以便继承未重炼槽位。
2. **Phase 1 · LLM 文本挖掘与 `_work/` 断点缓存**：
   - 仅在所需缓存缺失时才惰性读取 `pipeline/config.yaml` 与 `CARTRIDGE_LLM_API_KEY` 初始化 `LLMClient`；
   - 依次执行或复用 `_work/` 缓存：槽 1 `style_data.json`、槽 2 `cognition_pairs.json`（并将 `--entity_terms`、槽 1 与槽 2 抽取到的专名取并集 `merged_entities`，二次执行 `filter_cognition_pairs` 清洗专名泄漏）、槽 3 `attitude_recipes`（有插件时）、槽 4 `capsules/`；
   - 若指定 **`--extract_only`**，立即写出 `<work_dir>/extraction_summary.json` 并返回，**零底座权重/SAE 加载**，适合先在无 GPU 机器跑通全部 LLM 数据挖掘与质检。
3. **Phase 2 · 语种嗅探与母炉 SAE 映射解析**：
   - `detect_book_language` 统计前 16,000 字符中 CJK 与英文字母比例，自动判定 `"zh"` 或 `"en"`（也可由 `--language` 显式锁定）；
   - 读取 `pipeline/config.yaml` 中 `forge.default_style_layer_roles` 与 `forge.default_sae_maps`（`style_zh` / `style_en` / `cognition`），或被 `--style_sae_map` / `--cognition_sae_map` 覆盖，加载各层 `PretrainedSAE`。
4. **Phase 3 · 冻结底座加载（按需触发）**：
   - 仅当 `style` / `cognition` / `attitude` 在 `requested_slots` 内或未设置 `--skip_gate` 时实例化 `create_backend` 并加载冻结模型；纯 `--slots concepts --skip_gate` 全程不加载大模型与 SAE；
   - 模型加载后若存在 `capsule_pack_obj`，用真实 BPE `active_tokenizer` 再次运行 `lint_capsule_pack` 精确校核 token 预算。
5. **Phase 4 · 离线隐状态采集与子字典切片**：
   - 分别运行 `mine_style_slices_from_pairs` 与 `mine_cognition_slices_from_pairs`（未包含某槽且有 `--base_card` 时从 `base_cfg` 继承对应切片或 `bridges`/`attitude_meta`）；有 `attitude` 插件时调用 `compile_attitude_slot`。
6. **Phase 5 & Phase 6 · 落盘打包与出厂门禁**：
   - 调用 `assemble_v2_1_soul_cartridge(..., manifest_version="2.3", concept_slices=None, logic_slices=None)` 委托 `pipeline/runtime/bundle_io.py:write_cartridge_bundle_files` 写出 `manifest.json`、各层 `.safetensors` 切片、`concepts/`、`bridges/` 并执行一次往返回读校验，最后写出 `assembly_report.json`；
   - 除非传入 `--skip_gate`，使用 `pipeline.runtime.player.CartridgePlayer` 在 `DEFAULT_MODERN_TRANSFER_PROMPTS[:4]`（`max_tokens=64, temp=0.0`）上验证三项出厂门禁并回写 `assembly_report.json["factory_gate"]`：
     - **专名跨界泄漏率**：`response_leakage_rate <= 0.0`；
     - **4-gram 复读崩溃率**：`repetition_rate <= max_rep4`（默认 `0.02`）；
     - **困惑度门禁（提供 `--ppl_texts_file` 时）**：`ppl_ratio <= max_ppl_ratio`（默认 `1.25`）。

---

## 三、各真槽制卡机制详述

### 3.1 Stage 0：公共预处理（`pipeline/libs/text_utils.py`）
- **语言无关重叠切块 `chunk_book_text`**：默认 `chunk_chars=4500`、`chunk_overlap=250`（最小 `128`，重叠上限 `chunk_chars // 2`）；在后半窗口内优先对齐 `\n\n`、`\n`、`。`、`.`、`！`、`!`、`？`、`?` 边界切分，避免截断完整句子。
- **语种判定 `detect_book_language`**：采样前 `16,000` 字符，若 `cjk_count >= alpha_count` 或 `cjk_count / (cjk_count + alpha_count) >= 0.15` 判为 `"zh"`，否则 `"en"`。
- **专名边界匹配 `match_entity_aliases`**：含 ASCII 字母词条采用大小写不敏感词边界正则 `(?<![A-Za-z0-9_])alias(?![A-Za-z0-9_])`，防止 `"George"` 误伤 `"Georgia"`；中文/非拉丁词条精确子串匹配。

### 3.2 槽 1 · `Style`（语言风格：`style_miner.py` + `soul_assembler.py`）

1. **两步法平行对照文本挖掘（`mine_style_pairs_from_book`）**：
   - **Step A 原文金句与专名采掘**：按块（`temperature=0.2, json_mode=True`）抽取 3~6 句最体现作者修辞质感与句法节奏的**原著原句**（长度下限：中文 `>= 8` 字，英文 `>= 16` 字符），同步收集段落内专有名词 `entity_terms`；去重后截取上限 `max_pairs=100`。
   - **Step B 同义去风格化重写**：逐句生成语义完全一致、字数相当但极度平实口语化的常规白话负样本（`{"positive", "negative", "reason"}`），剔除空串或与原句相同的样本，缓存至 `<work_dir>/style_data.json`。
2. **实体污染特征黑名单（`find_entity_contaminated_features`）**：
   - 在目标层提取全部 `pos + neg` 非特殊词隐状态，跳过句首 `skip_prefix=2` 个 Attention Sink token；
   - 仅扫描在专名 token 上激活过的特征（加速预筛），统计该特征激活最强的 `top_k_tokens=12` 个 token 中命中 `merged_entities` 子串的比例；若 `hit_ratio > 0.30`，将该特征拉入黑名单禁止入选。
3. **分区路由与对比打分切片（`mine_pp_msae_style_slice` / `mine_bidirectional_slot_slice`）**：
   - 默认层分工（`pipeline/config.yaml`）：中文为 `PP-MSAE` `L18`（`thought`）+ `L24`（`style`），锁定 `B_delta [d_content, d_sae)`；英文全分区 `Qwen-Scope W64K`（`d_content == 0`）调用单向 `num_pos=20, num_neg=0, include_sensitivity_G=False`；
   - 激活门控遵循母炉阈值 `theta_full`（JumpReLU 取原生 `threshold`，TopK 取活跃非零激活的 `q=0.05` 经验分位）；
   - 对比选择度与综合得分：
     $$\text{selectivity} = \frac{p_{\text{pos}} + 10^{-4}}{p_{\text{neg}} + 10^{-4}}, \quad \text{score} = \frac{\mu_{\text{pos}} - \mu_{\text{neg}}}{\sigma_{\text{neg}} + 10^{-6}} \cdot \ln(1 + \text{selectivity})$$
   - 三级选拔每层 `num_features=20` 个特征：`strict`（`diff > 0`、`pos_rate >= 0.03`、`neg_rate <= 0.25`）→ `backfill`（`diff > 0`）→ `fallback`（按 `mean(pre_pos) - mean(pre_neg)` 补足）；
   - `target_levels` 取正样本活跃值的 75% 分位数（`q75`），`band_width_slice` 按 `band_sigma=1.0` 校准；`slice_subdictionary` 在 `float64` 下将 `W_dec` 列单位化并把列范数 `col_norms` 吸收到 `W_enc`、`b_enc`、`theta`、`target_levels` 与 `band_width`，导出 `thought_L18_sae_slice.safetensors` 与 `style_L24_sae_slice.safetensors`（默认 `style_alpha=2.2`, `style_max_ratio=0.20`）。

### 3.3 槽 2 · `Cognition`（日常认知透镜：`cognition_miner.py` + `soul_assembler.py`）

1. **原著直采对冲法（`extract_cognition_pairs_from_book`）**：
   - 单轮按块调用 LLM（`temperature=0.25, json_mode=True`），每块抽取 `3~5` 组平静日常场景下的观察方式/习惯性隐喻/日常归因对比对（`pairs_per_chunk=(3, 5)`），**严格避开冲突道德抉择（留给槽 3）与纯世界观设定事实（留给槽 4）**：
     - `pos`：保留原著独特思维直觉但将专名替换为通用日常名词的表达；
     - `neg`：同一日常话题下字数相当（`0.6~1.6x`）的世俗实用主义/直白理性对照。
   - **确定性清洗过滤（`filter_cognition_pairs`）**：剔除空串、`pos == neg`、长度比超出 `[0.45, 2.2]`、或经 `match_entity_aliases` 检测含任何 `entity_terms` 专名的样本，去重后上限 `max_pairs=100`，缓存为 `<work_dir>/cognition_pairs.json`。
2. **`B_content` 双向对比切片（`mine_cognition_slices_from_pairs`）**：
   - 默认在 `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50` `L15 + L18` 提取激活（若遇分区 SAE 则硬锁定 `B_content [0, d_content)`）；
   - 执行 `find_entity_contaminated_features` 黑名单过滤后，调用 `mine_bidirectional_slot_slice` 同时选出：
     - 正向增强特征 `num_pos=16`（`pos > neg`）；
     - 负向抑制特征 `num_neg=12`（`neg > pos`，且与 `pos` 集及黑名单严格互斥）。
   - 保持 `include_sensitivity_G=False`（全天候静态基线透镜，无跨轮敏化向量），导出 `cognition_L15_sae_slice.safetensors` 与 `cognition_L18_sae_slice.safetensors`（默认 `cognition_alpha_pos=2.8`, `cognition_alpha_neg=1.3`, `cognition_max_ratio=0.18`）。

### 3.4 槽 3 · `Attitude`（条件价值态度 —— **预留接口，待 `#023` 继续讨论**）

- **当前定位**：替代已退役的 v2.0 静态 `Logic` KL 软提示，专职承担“遇特定情境/价值张力时如何选择、爱憎什么”的条件因果判断与性格张力。
- **代码预留接口（`pipeline/miners/attitude/base.py`）**：
  - **`BaseAttitudeAssembler`**：抽象插件基类，定义 `extract_recipes(book_text, llm_client, **kwargs)` 与 `compile_attitude_slot(recipes, backend, model, tokenizer, sae_by_layer, **kwargs)`，已接入 `forge.py`（未注册插件时 `--slots attitude` 显式报错拦截）；
  - **`SceneReplyPair` & `AttitudeDataSlotSpec`**：预留的 `{scene_id, scene_text, character_reply, contrast_reply, value_axis, stance_polarity, question_bank_id, stage_range}` 数据契约与槽位描述结构；
  - **`manifest["attitude"]` 与 `bridges` 先导底座**：`bundle_io.py` 与 `soul_assembler.py` 已支持透传 `attitude_meta` 及加载条件突触插件（`pipeline/miners/bridges/` 中实现的双因子 `A ⊗ B -> C` ISTA 求解器与 4 重门禁验证器保留作条件突触技术先导）。
- **待 `#023` 讨论定型事项**：来源 2 世界观母题库设计、盲答反感修正流程（保证 100% 人类真迹正样本）、Value/Cognition 双流向规则，以及与上游 `invoker ValueTree` 的正式编译对接。

### 3.5 槽 4 · `Concepts v2`（原子概念胶囊与两阶段解耦炼囊：`pipeline/miners/capsules/`）

1. **开放原子胶囊契约（`schema.py`）**：
   - `AtomicCapsuleSpec` 与上游 `invoker/orrery/concepts_v2.py` **1:1 字段对齐**（11 个核心字段：`capsule_id`, `title`, `text`, `source_pack`, `granularity`, `min_stage`, `max_stage`, `perspective`, `perspective_topic_key`, `afterglow_impulse`, `exclude_aliases=()`）；
   - **构造期四项硬红线**：
     1. 严禁任何手工触发字段（`FORBIDDEN_MANUAL_TRIGGER_FIELDS`：禁止 `anchor_aliases` / `faq` / `train_11` / `facet_type` 等）；
     2. 严禁排除词黑名单（`exclude_aliases` 必须为空元组）；
     3. 严禁第四面墙剧透词（如 `勿剧透` / `spoiler`）及阶段元禁令（如 `当前仅至第4阶段`）；
     4. `source_pack` 严格限定为 `world_base`（全书客观底包）、`character_private`（角色主观覆写）、`community_addon`（二创/社区扩展包）。
   - **三包无损热拼（`merge_capsule_packs`）**：支持独立底包、覆写包与二创包无损合并，冲突优先级 `character_private(3) > world_base(2) > community_addon(1)`；`community_addon` 碰撞时自动按 `{id}__community_addon` 命名空间保留而不覆盖；便携式 `persona_overlay` 的 `metadata["target_topic_links"]` 会非破坏性地回填到合并副本的客观卡 `perspective_topic_key` 上，保持原 `world_base` 文本零污染。

2. **两阶段解耦炼囊流水线（`stage_splitter.py` + `world_miner.py` + `overlay_miner.py`）**：
   - **Step 1 · 全书客观底包 `world_base`（`mine_capsules_from_book`）**：
     - **Stage 0 时间线切分（`split_book_into_stages`）**：优先使用显式阶段文件；否则识别卷/部/阶段标记（`=== STAGE N ===`、`第X卷/部`、`Volume/Book/Stage N`）；若只有扁平章节（`第X章`/`Chapter N` 且 `>= 6` 章），自动均衡聚合为 `target_auto_stages=4` 个叙事时期；
     - **Stage 1 严格分期隔离抽取与同义归并**：每期仅喂入当期文本块与过往 `<= s-1` 标题目录（`prior_ledger`），保留角色内心情绪与弧光于纯散文 `world_base` 胶囊中，过滤仅单块出现的龙套噪声（`ephemeral`），基于 bigram/word Jaccard（`>= 0.50`）或 4 字以上 LCS 合并近义碎片，并为多碎片组合成单阶段 `overview`；
     - **Stage 2 跨期演进自动闭环**：当同规范化标题或 `supersedes_topic` 新状态出现时，自动将前序开放态胶囊封顶为 `max_stage = s - 1`；
     - **Stage 3 Known-IP 显式 SVO 因果锁**：开启 `--known_ip` 或检测到易容/假名线索（如 `复方汤剂`/`Polyjuice`）时强制改写为 `[主体] + [关系动词] + [真实客体] + [表象伪装原因]`，防止大模型因预训练先验把假象当真相；
     - **Stage 4 清洗、8 维质检与 LLM 定向修复**：自动脱敏并执行 `CapsuleDataLinter`，对可修复告警发起一次定向修复回写。
   - **Step 2 · 解耦角色限知主观覆写 `persona_overlay`（`mine_persona_overlay`）**：
     - 直接消费已落盘 `world_base` 包（**无需重读或重炼原著**），按 `overlay_batch_size=12` 分批并附带极简单行 `[CROSS_STAGE_TIMELINE_INDEX]`（遇截断/JSON 解析失败自动二分拆批重试）；
     - 严格遵守四条规则：**硬信息不对称门禁**（仅当公开读 `world_base` 会剧透幕后秘密或认知盲区时才建覆写卡）、**真相揭晓自动退场**（设 `max_stage` 并严格夹紧在目标客观卡区间内）、**强制继承客观卡锚点词**（确保同入检索池）、**纯正向受限信念**（仅陈述该角色彼时信以为真的表象，严禁出现“不知道/没察觉”式粉红大象泄密）。

3. **`CapsuleDataLinter` 八维质量门禁（`linter.py`）**：
   - `MARKDOWN_LIST_FORBIDDEN`（禁止 Markdown 列表/标题语法，保护散文语流）
   - 标题质量审计（过短碎片 / 通用泛词 / 短标题歧义 / 过长从句）
   - `HINDSIGHT_REVERSE_PATCH_WARNING`（禁止“双耳完好/尚未开店/将来会”等结局反推补丁）
   - `SUBJECTIVE_PINK_ELEPHANT_SPOILER_WARNING`（禁止主观卡负向否定泄密）
   - Token 预算分级（推荐 `20~110 tokens`，超 `> 180 tokens` 报硬警告；支持 BPE tokenizer 实测与中英混合校准估算）
   - 1-hop 关联闭环与跨阶段剧透检查（模拟上游 `AutoTermIndex` 检索，检测悬空变体引用与低阶段拉高阶段）
   - `perspective_topic_key` 配对一致性、阶段交集及客观锚点继承检查
   - `DUPLICATE_ACTIVE_TITLE_OVERLAP`（禁止同来源同视角规范化同名卡在重叠阶段并存）

4. **当前边界说明**：
   - `forge.py` 将最终包导出至 `<output_dir>/concepts/{capsules.jsonl, capsule_pack_manifest.json}`，并在 `manifest.json` 中标记 `"compiled": false`；在线 `AutoTermIndex` 图谱编译与微胶囊联合注入口待下游看板任务 `#011` 接入。

---

## 四、输出产物与目录结构规范

### 4.1 重构后卡带产物目录（`<output_dir>/`）
```text
<output_dir>/
├── manifest.json                         # version: "2.3"，含 style / cognition / concept(disabled) / concepts(v2_4) / attitude?
├── assembly_report.json                  # 各槽挖掘统计、黑名单特征数、factory_gate 门禁指标
├── thought_L18_sae_slice.safetensors     # 槽 1 L18 thought 子字典（PP-MSAE B_delta）
├── style_L24_sae_slice.safetensors       # 槽 1 L24 style 子字典（PP-MSAE B_delta）
├── cognition_L15_sae_slice.safetensors   # 槽 2 L15 双向子字典（W64K / B_content）
├── cognition_L18_sae_slice.safetensors   # 槽 2 L18 双向子字典（W64K / B_content）
├── concepts/                             # 槽 4 原子胶囊包（可选）
│   ├── capsules.jsonl
│   └── capsule_pack_manifest.json        # format: "concept_capsule_pack_v2_4"
└── _work/                                # 制卡中间缓存（可复用断点续跑或跨角色复用 world_base）
    ├── style_data.json
    ├── cognition_pairs.json
    ├── cognition_mining_report.json
    ├── extraction_summary.json           # --extract_only 时生成
    └── capsules/
        ├── world_base/                   # 纯全书客观底包缓存
        └── overlays/<persona_slug>/      # 各角色主观覆写独立缓存
```
