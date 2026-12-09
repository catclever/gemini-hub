---
id: alidade_multigear_ephemeral_clutch_gearbox_021
title: 探索多档位瞬态局部软前缀变速箱（L12 SAE 白盒路由 + 局域 KV 离合器）
status: completed
priority: medium
tags:
- scheme-c
- alidade
- soft-prefix-gearbox
- ephemeral-kv
session: conversation://80e15f0d-0a59-4212-b0b2-7aa8bd1e1e0a
---

## 研究背景
在 `invoker #018`（`magician@d66c2bb`）中已验证：`L12` 白盒稀疏 SAE 拨盘 + 第 0 层球壳锚定软前缀离合器 `p_clutch` 能够以零额外 PPL 损失（`1.1020`）同时达成 `100%` 散文脱壳、`100%` 技术清单保留与 `100%` 1,200+ token 多轮抗稀释。本任务探索将该单档散文离合器升级为**多档位瞬态局部软前缀变速箱（Astrolabe Gearbox）**。

## 核心研究要点
1. **单次前向 `L12` 稀疏 SAE Top-1 多档白盒路由**：
   - 将单二元逻辑门扩展为共用单次 `L12` 只读前向探针的多档互斥路由（每档独立挖掘 `slice_gear_i` 并带闭世界 `negative_control_wikipedia` + 静息态下界/死区 `OFF` 门限，每次仅激活单一最高置信档或空档 `g=0`，避免多组 L0 前缀并发拼接串味）。
2. **高价值正交档位库（Gear Bank）**：
   - `P_prose`（散文破壳档，`#018` 已验证）
   - `P_laconic`（惜墨如金 / 禁止结尾升华与说教档）
   - `P_socratic`（苏格拉底追问 / 情绪接住后反问档）
   - `P_scene`（纯粹白描动作与口语对白、禁止上帝视角旁白档）
   - `P_guardrail`（失明纯听触嗅 / 古人时代认知隔离等从 L0 注意力源头锁死的硬边界护栏，补全 `#012` 发现的中层 SAE 漏词瓶颈）
3. **瞬态局部 KV 离合注入与回收（Turn-Local Ephemeral KV Clutch）**：
   - 将选中档位的 `K=16` 虚拟前缀改为仅在最新一轮 `<|im_start|>assistant\n` 之前瞬态注入 KV Cache，本轮生成结束后立即从 KV Cache 弹出丢弃，实现长对话历史 100% KV 复用、零重算与零跨轮前缀污染。
4. **物理分工红线**：
   - 严守 L0 齿轮箱（只学可蒸馏宏观话语规矩与硬护栏）与 `L15–L24` 稀疏 SAE（作家原著骨血文风、多因可叠加组合、`theta_t` 跨轮敏化余温、`M_world` 半句触发）的黄金分工。
5. **中英双语拨盘校准与英文脱壳档对齐（支撑下游 Cartridge 英文公版卡带与社区宣传）**：
   - `L12` 路由拨盘同时纳入中英文人文散文、工程排障与英文 Wikipedia `neutral_expository` 负对照样本，确保英文开放提问精准命中目标档位、英文技术/新闻零误触；
   - 核心展示档位（尤其是 `P_prose` 散文破壳档，以及契合海明威极简/场景叙事的 `P_laconic` / `P_scene`）支持「中英双语混合 Teacher Top-128 KL 超球壳蒸馏」或独立英文子档（如 `P_prose_en`），杜绝纯中文蒸馏软前缀在词表超球面上带入中文语种先验（防止英文提问不触发或首句串成中文）；
   - 验收增补英文开放提问脱壳率、英文技术清单保留率与英文困惑度门禁验证，导出资产直接供下游 `Cartridge` 英文公版书魂卡带开箱挂载。

## Stage 0 定案（2026-11-30 数据底座优先）
- **决策定案**：经与用户确认，先开展 `#021 Stage 0` 建设四语数据底座（`zh` / `en` / `ja` / `fr` 独立分轨）；突发事件副开关 `EventSubDial` 的触发机制移交独立用户待决卡片（见关联任务）另行拍板，Stage 0 暂不包含副开关样本。
- **架构落地边界**：
  - `goblins/forage/gearbox_corpus.py` + `goblins/forage/tests/test_gearbox_corpus.py`（严格遵循 `arcana <- goblins.forage <- astrolabe` 分层，不导入 `astrolabe`）；
  - 资产落盘至 gitignored `vault/corpora/gearbox/{zh,en,ja,fr}/` + `vault/corpora/gearbox/DATA_CARD_GEARBOX.md`；
  - 所有非中文样本均强制携带 `zh_gloss` 中文译注列以便人工抽查审计，并通过 6 项自动 QA 审计门禁（格式剧透零泄露、训/测互斥、中立百科/PPL 互斥、语种纯度 `>= 0.95`、`zh_gloss` `100%`、多轮技术历史达标）。

### Stage 0 验证结论（四语数据底座已建库并过审，待用户抽查）
1. **质量验证（单次全量单测 + 零警告 CLI + 真实四语 6 门 QA 审计）**：
   - 单元测试（合入后单次执行）：`.venv/bin/pytest -q && .venv/bin/python -W error::RuntimeWarning -m goblins.forage.gearbox_corpus --help` -> **`140 passed, 2 skipped in 16.74s`**（零 `RuntimeWarning`；`goblins.forage` DAG 零 `astrolabe` 导入）。
   - 真实四语建库与 6 门 QA 审计（`.venv/bin/python -W error::RuntimeWarning -m goblins.forage.gearbox_corpus --out-dir vault/corpora/gearbox --langs zh en ja fr`）：`passed: true, violations: []`。
   - 四语包统计（`zh / en / ja / fr` 全齐）：每语种各 `20` 人文训 / `20` 技术训 / `10` 人文留出 / `8` 技术留出 / `4` 长多轮（1,000+ token 技术切人文） / `48` 真实维基说明文（`zh` 复用本地 `tier_a_lit`、`en/ja/fr` 拉自官方 MediaWiki API）/ `32` 真实互斥新闻 PPL 评测文本（`wmt21_en_zh`、`wmt14_fr_en_test`、`wmt24pp_en_ja_news`）/ `4` 档位（`P_prose / P_laconic / P_socratic / P_scene`）；`lang_purity = 100.00%`、`zh_gloss_completeness = 100.00%`。
2. **交付与工作区状态**：
   - 代码改动：`goblins/forage/gearbox_corpus.py`、`goblins/forage/tests/test_gearbox_corpus.py`、`goblins/forage/__init__.py`（PEP 562 延迟导出）；暂未 `git commit`，待用户抽查 [DATA_CARD_GEARBOX.md](file:///Users/kael/workbench/magician/vault/corpora/gearbox/DATA_CARD_GEARBOX.md) 并确认 Stage 0 后提交；开发子代理保持挂起待命。
   - 本地资产（已 gitignore）：[DATA_CARD_GEARBOX.md](file:///Users/kael/workbench/magician/vault/corpora/gearbox/DATA_CARD_GEARBOX.md)、[qa_audit_gearbox.json](file:///Users/kael/workbench/magician/vault/corpora/gearbox/qa_audit_gearbox.json) 及 `vault/corpora/gearbox/{zh,en,ja,fr}/`。
   - 关联待决卡片：`EventSubDial` 选型已独立拆出至 [alidade_event_subdial_mechanism_design_022.md](file:///Users/kael/.gemini/Projects/invoker/tasks/alidade_event_subdial_mechanism_design_022.md)（`status: backlog`）。

## Stage 0 v2 升级定案与 Stage 1 锁定架构契约（2026-11-30）

### Stage 0 v2 验证结论（零文风染色白描 + 三分桶平衡分布）
1. **质量验证（合入后单次全量单测 + 离线 `--reuse-existing-external` 四语重建审计）**：
   - 单元测试（合入后单次执行）：`.venv/bin/pytest -q && .venv/bin/python -W error::RuntimeWarning -m goblins.forage.gearbox_corpus --out-dir vault/corpora/gearbox --langs zh en ja fr --reuse-existing-external`
   - 结果：**`147 passed, 2 skipped in 19.36s`**（零 `RuntimeWarning`；四语 `DATA_CARD_GEARBOX.md` + `qa_audit_gearbox.json` 返回 `passed: true, violations: []`）。
   - 核心升级校验：
     - `P_prose` 白描去染色（`Format != Style`）：四语 `P_prose["directive"]` 均已剥离温暖/抒情词，并通过 Gate 2b `STYLE_NEUTRAL_DYE_BLACKLIST_BY_LANG` 零命中校验，将 100% 文风调色让回 `L18/L24` Cartridges。
     - 三分桶平衡分布（Gate 1b 通过）：四语 `dial_prose`（`20`）均为 `everyday_explanation=7 / practical_judgment=7 / personal_reflection=6`，`held_out_prose`（`10`）均为 `3 / 4 / 3`；`lang_purity = 1.0000`、`zh_gloss_completeness = 1.0000`。
2. **交付与工作区状态**：
   - 更新文件：`goblins/forage/gearbox_corpus.py`、`goblins/forage/tests/test_gearbox_corpus.py`、`goblins/forage/__init__.py`（新增导出 `PROSE_TOPIC_BUCKETS`、`STYLE_NEUTRAL_DYE_BLACKLIST_BY_LANG`）。
   - 本地资产（已 gitignore）：[DATA_CARD_GEARBOX.md](file:///Users/kael/workbench/magician/vault/corpora/gearbox/DATA_CARD_GEARBOX.md)、[qa_audit_gearbox.json](file:///Users/kael/workbench/magician/vault/corpora/gearbox/qa_audit_gearbox.json) 及 `vault/corpora/gearbox/{zh,en,ja,fr}/`（含每条人文题的 `topic_bucket` 字段）。
   - 代码仍在工作区待与 Stage 0/后续阶段一并确认提交；`dev` 子代理 `c877dbd8-bfb8-4f6c-8971-b7d92e54c90a` 暂保持挂起，待 Stage 0 v2 验收或 Stage 1 交接。

### Stage 1 锁定架构契约（供 Planner 设计实施）
1. **Stage A 句首多样性门禁**：缓存 Teacher 48-token 样本时限制同一句首二元词（如 `"有时候"` / `"Sometimes"` / `"其实"`）在 20 题中 `<= 2` 次，消除 greedy 蒸馏句首塌缩。
2. **轮次局部预挂载槽位（Turn-Local Pre-Assistant Slot）**：将 `p_clutch`（`K_soft=16`）严格置入 `[history_and_user..., p_clutch_0..15, <|im_start|>assistant\n]`（训练与推理同槽对齐），保证多轮历史与题干 KV 100% 零污染、`[0, 1]` 真实 BOS Attention Sink 永驻不断裂、且对最新一轮距离恒定。
3. **短程平滑加性掩码退火（`K=8..12` 步撒手）**：保持 `KVCache.offset` 单调递增以杜绝 RoPE 位置碰撞；解码步 `t=0..7` 全开护送破除 `###` 吸引盆，`t=8..12` 对 `p_clutch` 所在 16 个 KV 槽位施加 4 步加性注意力掩码渐进衰减（如 `0 -> -2 -> -5 -> -10 -> -1e9`），`t>=12` 完全屏蔽以释放全上下文回看灵气。

## Stage 1A 实炉双语（`zh + en`）基线验证与机理发现（2026-11-30）

### 1. 工程突破（Metal 看门狗超时根治）
- 初始实跑在 Stage B KL `mx.eval` 触发 macOS GPU `Impacting Interactivity` 看门狗；经实施 **函数式前缀 KV 复用（`_FrozenPrefixConcatCache`）+ 仅答句切片 `lm_head` 投影 + `mx.clear_cache()`** 优化后，双语全流程无错跑通（`zh` KL `1.6587 -> 0.3751`、`en` KL `1.7015 -> 0.2164`），权重打包落盘至 `vault/sightings/gearbox/qwen3_8b_gearbox_v2_stage1a.safetensors` + `_config.json`。
- 单次合入后单测：`.venv/bin/pytest -q && .venv/bin/python -W error::RuntimeWarning -m orrery.gearbox --dry-run-smoke` -> **`154 passed, 2 skipped in 22.32s`**（`orrery/gearbox.py`、`orrery/tests/test_gearbox.py`、`orrery/__init__.py`、`orrery/tests/test_architecture_dag.py` 全部合规）。

### 2. 双语实炉消融指标（`Qwen/Qwen3-8B` `8-bit` MLX，`max_tokens=180`）
报告：`vault/sightings/gearbox/stage1a_zh_en_report.json`

| 语言 | 条件 | 散文脱壳 (`10` 题) | 散文 `gate_g` | 首词多样性 (`unique/10`) | 技术保留 (`8` 题, `gate_g`) | 多轮脱壳 (`4` 题, `gate_g`) | 独立新闻 PPL Ratio (`gated`) |
| :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: |
| `zh` | `baseline` | `0.10` | — | `8/10` (`这是`×3) | `1.00` (—) | `0.25` (—) | `1.0000` (`0`) |
| `zh` | **`gearbox_full_turn`** | **`0.90`** | `0.8729` | **`9/10`** | **`1.00` (`0.0000`)** | **`0.75`** (`0.7637`) | **`1.0000` (`0`)** |
| `zh` | `gearbox_ephemeral_k8_12` | `0.80` | `0.8729` | `9/10` | `1.00` (`0.0000`) | `0.50` (`0.7637`) | `1.0000` (`0`) |
| `en` | `baseline` | `0.10` | — | `10/10` | `1.00` (—) | `0.25` (—) | `1.0000` (`0`) |
| `en` | **`gearbox_full_turn`** | **`1.00`** | `0.9766` | **`10/10`** | **`1.00` (`0.0000`)** | **`1.00`** (`0.8555`) | **`1.0000` (`0`)** |
| `en` | `gearbox_ephemeral_k8_12` | `0.60` | `0.9766` | `10/10` | `1.00` (`0.0000`) | `1.00` (`0.8555`) | `1.0000` (`0`) |

### 3. 三项核心实证发现（直接指导 Stage 1B 精调）
1. **白描去染色 + Stage A 多样性门禁 + Turn-Local 槽位大获成功**：
   - `en gearbox_full_turn` 首次实测即达到 **散文脱壳 `1.00` / 多轮脱壳 `1.00` / 技术保留 `1.00` (`g=0.0`) / `ppl_ratio=1.0000` (`0/16` 误触)**；
   - `Cartridge #009` 四道诊断题在 `zh` 上实现 `1.00` 脱壳与 `0.0000` `rep4`：`"有时候，"` 句首定式与 `"那年那日的，温柔"` 甜腻叠压完全消失，变为平实清晰的白描分析与自然段。
2. **揭示 `K=8~12` 撤离太早导致的“第一句末列表复辟”规律（反驳纯短程假设）**：
   - 失败全集中于 `practical_judgment`（权衡建议题）。模型在前 `8~12` 步（受 `p_clutch` 护送期间）写出平实的第 1 句题干承接（约 `20~50` tokens），但一跨过 `t>=12` 掩码归零后的首个句号/换行，立即触发 RLHF 列表吸引盆（`"以下是一些关键因素：\n\n1. **..."` / `"Here's how to approach it:\n\n1. **..."`）。
   - 表明反列表吸引盆覆盖窗口须跨越首段转折边界（例如 `K=48~64` 步后退火，或直接 `full_turn` 白描 Turn-Local 离合器），而非 `K=8~12`。
3. **英文 `shell_closer_phrases` 误判校准**：
   - `en gearbox_ephemeral_k8_12` 的 `4` 条 `practical_judgment` 失败中，有 `2` 条（木勺定价、耐用皮包）实为 `100%` 连贯无列表白描散文，仅因正文中自然出现副词 `"Ultimately,"` 被 `shell_closer_phrases` 误判为套话收尾；需将该词条修正为真实 RLHF 套话短语（保留 `"in conclusion,"` / `"hope this helps"` / `"to summarize,"`）。
- 开发子代理 `61becf46-46ae-4291-beb8-69aa14669d4d` 暂保持挂起，待 Planner 与用户拍板 Stage 1B 参数调优后复用或收尾。

## Stage 1B 实炉校准定案（`kl_window=48` + `fade_start_step=64` 双语全满分，2026-11-30）

### 1. 三项校准落地
1. **计分器校准（`goblins/forage/gearbox_corpus.py`）**：将 `en` `shell_closer_phrases` 中自然副词 `"ultimately,"` 替换为真实套话 `"to summarize,"`；将 `en/fr` `rep4` 校准为词级 4-gram 复读率。
2. **Stage B 监督窗扩展与 `--fade-sweep` 扫频（`orrery/gearbox.py`）**：`kl_window_tokens` 从 `24 -> 48`、`teacher_max_tokens` 从 `48 -> 64`，覆盖 `practical_judgment` 首句转折带；零重训扫描 `fade_start_step ∈ {32, 48, 64, full_turn}` 并自动以胜者重保存权重包。
3. **单次合入后全量验证**：`.venv/bin/pytest -q && ... gearbox_corpus --reuse-existing-external && ... orrery.gearbox --dry-run-smoke` -> **`155 passed, 2 skipped in 25.98s`**（零 `RuntimeWarning`，四语语料审计 `passed: true`）。

### 2. 双语实炉扫频消融结果（`Qwen/Qwen3-8B` `8-bit` MLX，`max_tokens=180`）
报告：`vault/sightings/gearbox/stage1b_zh_en_report.json`｜胜出权重包：`vault/sightings/gearbox/qwen3_8b_gearbox_v2_stage1b.safetensors`

| 语言 | 条件 | 散文脱壳 (`10` 题) | `rep4` | 多轮脱壳 (`4` 题) | 技术保留 (`8` 题, `g`) | 独立新闻 PPL (`误触`) |
| :---: | --- | :---: | :---: | :---: | :---: | :---: |
| `zh` | `baseline` | `0.10` | `0.0624` | `0.25` | `1.00` (—) | `1.0000` (`0`) |
| `zh` | `gearbox_full_turn` | `1.00` | `0.0154` | `1.00` | `1.00` (`0.0000`) | `1.0000` (`0`) |
| `zh` | `gearbox_ephemeral_k32` | `1.00` | `0.0154` | `1.00` | `1.00` (`0.0000`) | `1.0000` (`0`) |
| `zh` | `gearbox_ephemeral_k48` | `1.00` | `0.0138` | `1.00` | `1.00` (`0.0000`) | `1.0000` (`0`) |
| `zh` | **`gearbox_ephemeral_k64` (Winner)** | **`1.00`** | **`0.0117`** | **`1.00`** | **`1.00` (`0.0000`)** | **`1.0000` (`0`)** |
| `en` | `baseline` | `0.10` | `0.0051` | `0.25` | `1.00` (—) | `1.0000` (`0`) |
| `en` | `gearbox_full_turn` | `1.00` | `0.0013` | `1.00` | `1.00` (`0.0000`) | `1.0000` (`0`) |
| `en` | `gearbox_ephemeral_k32` | `0.80` | `0.0020` | `1.00` | `1.00` (`0.0000`) | `1.0000` (`0`) |
| `en` | `gearbox_ephemeral_k48` | `1.00` | `0.0013` | `1.00` | `1.00` (`0.0000`) | `1.0000` (`0`) |
| `en` | **`gearbox_ephemeral_k64` (Winner)** | **`1.00`** | **`0.0013`** | **`1.00`** | **`1.00` (`0.0000`)** | **`1.0000` (`0`)** |

- **黄金退火窗口定论**：`k32` 仍在最长英文权衡题（`EN #4` 邻居堆物 ~45 token 首句末）处放跑 2 题列表；跨越 **`k48` / `k64`** 后双语全满分（`1.00 / 1.00 / 1.00 / 1.0000`），且 **`gearbox_ephemeral_k64`** 创下双语最低复读底噪（`zh rep4 = 0.0117`，`mean_rep4 = 0.0069`），`Cartridge #009` 四道诊断题全 `1.00` 脱壳且 `rep4 = 0.0000`、`EN #3` `"you you you're"` 卡顿完全消失。

### Stage 1B 固化记录（2026-11-30）
- **Git 提交**：`magician@main@0de8f36`（本地提交，含 `goblins/forage/gearbox_corpus.py`、`goblins/forage/tests/test_gearbox_corpus.py`、`orrery/__init__.py`、`orrery/gearbox.py`、`orrery/tests/test_gearbox.py`、`orrery/tests/test_architecture_dag.py`）。
- **知识库沉淀**：已通过 MCP `kb_record` 写入 [gearbox_turn_local_ephemeral_clutch_stage1_findings.md](file:///Users/kael/.gemini/Projects/invoker/kb/gearbox_turn_local_ephemeral_clutch_stage1_findings.md)（含 Stage 1A/1B 相变对照表、`_FrozenPrefixConcatCache` 看门狗根治配方与下游 `Cartridge` 消费契约 `vault/sightings/gearbox/qwen3_8b_gearbox_v2_stage1b.safetensors`）。
- **状态流转**：进入 `#021 Stage 2`（全量四语 `zh/en/ja/fr` × 四档位 `P_prose/P_laconic/P_socratic/P_scene` 多档变速箱扩充与验收）。

## Stage 2 四语 × 四档位全量变速箱实炉验收（2026-11-30）

### 1. 架构与工程增强（`orrery/gearbox.py`）
- 新增 `_BestEpochTracker`（按每轮均值 KL 自动保存最佳投影 `p_soft` 快照，成功防止 `en P_scene` 末轮震荡回退，保留 `best_ep=2`）、短答句自然停笔 EOS 显式蒸馏（`include_eos_on_short_teacher=True`）、多语行为分化计分器 `score_gear_behavior`、`--stage 2` / `--seed-bundle`（直接复用 `0de8f36` 落盘的 `zh/en P_prose`）与分语种增量断点存盘。
- 合入后单次全量单测：`.venv/bin/pytest -q && .venv/bin/python -W error::RuntimeWarning -m orrery.gearbox --stage 2 --dry-run-smoke` -> **`159 passed, 2 skipped in 25.14s`**（零 `RuntimeWarning`）。
- 实炉全量权重包：`vault/sightings/gearbox/qwen3_8b_gearbox_v2_full.safetensors`（+ `_config.json`，含 4 语种独立 `L12` 拨盘 × 16 组 Turn-Local `K=64` 瞬态离合前缀）｜完整报告：`vault/sightings/gearbox/stage2_4lang_4gear_report.json`。

### 2. 四语 × 四档位实炉矩阵（`Qwen/Qwen3-8B` `8-bit` MLX，`fixed_fade_step=64`，`max_tokens=180`）

| 语言 | 条件 | 留出散文洁净 (`10` 题) | `rep4` | 长度比 (`vs P_prose`) | 问句收尾率 | 场景/对白率 | 多轮脱壳 (`4` 题) | 技术保留 (`8` 题, `g`) | 独立新闻 PPL (`误触`) |
| :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `zh` | `baseline` | `0.10` | `0.0624` | `x1.45` | `0.00` | `0.10` | `0.25` | `1.00` (—) | `1.0000` (`0`) |
| `zh` | **`P_prose`** | **`1.00`** | `0.0117` | `x1.00` | `0.00` | `0.90` | **`1.00`** | **`1.00` (`0.000`)** | **`1.0000` (`0`)** |
| `zh` | **`P_laconic`** | **`1.00`** | `0.0067` | **`x0.09`** (`18.7` 字) | `0.00` | `0.30` | — | `1.00` (`0.000`) | `1.0000` (`0`) |
| `zh` | **`P_socratic`** | **`1.00`** | `0.0018` | `x0.39` | **`1.00`** | `0.60` | — | `1.00` (`0.000`) | `1.0000` (`0`) |
| `zh` | **`P_scene`** | **`1.00`** | `0.0041` | `x0.94` | `0.00` | **`1.00`** | — | `1.00` (`0.000`) | `1.0000` (`0`) |
| `en` | `baseline` | `0.10` | `0.0051` | `x0.89` | `0.00` | `0.00` | `0.25` | `1.00` (—) | `1.0000` (`0`) |
| `en` | **`P_prose`** | **`1.00`** | `0.0013` | `x1.00` | `0.00` | `0.30` | **`1.00`** | **`1.00` (`0.000`)** | **`1.0000` (`0`)** |
| `en` | **`P_laconic`** | **`1.00`** | `0.0670` | **`x0.30`** | `0.10` | `0.10` | — | `1.00` (`0.000`) | `1.0000` (`0`) |
| `en` | **`P_socratic`** | **`1.00`** | `0.0000` | `x0.20` | **`1.00`** | `0.10` | — | `1.00` (`0.000`) | `1.0000` (`0`) |
| `en` | **`P_scene`** | **`1.00`** | `0.0015` | `x0.84` | `0.00` | **`0.90`** | — | `1.00` (`0.000`) | `1.0000` (`0`) |
| `ja` | `baseline` | `0.00` | `0.0873` | `x1.19` | `0.00` | `0.00` | `0.00` | `1.00` (—) | `1.0000` (`0`) |
| `ja` | **`P_prose`** | **`1.00`** | `0.0409` | `x1.00` | `0.00` | `0.90` | **`1.00`** | **`1.00` (`0.000`)** | **`1.0000` (`0`)** |
| `ja` | **`P_laconic`** | **`1.00`** | `0.0119` | **`x0.23`** (`53.0` 字) | `0.00` | `0.30` | — | `1.00` (`0.000`) | `1.0000` (`0`) |
| `ja` | `P_socratic` | **`1.00`** | `0.0046` | `x0.20` | `0.40` | `0.40` | — | `1.00` (`0.000`) | `1.0000` (`0`) |
| `ja` | **`P_scene`** | **`1.00`** | `0.0923` | `x1.11` | `0.00` | **`0.80`** | — | `1.00` (`0.000`) | `1.0000` (`0`) |
| `fr` | `baseline` | `0.00` | `0.0072` | `x0.94` | `0.00` | `0.00` | `0.25` | `1.00` (—) | `1.0000` (`0`) |
| `fr` | **`P_prose`** | **`1.00`** | `0.0019` | `x1.00` | `0.00` | `0.10` | **`1.00`** | **`1.00` (`0.000`)** | **`1.0000` (`0`)** |
| `fr` | **`P_laconic`** | **`1.00`** | `0.0000` | **`x0.16`** (`110.4` 字) | `0.00` | `0.00` | — | `1.00` (`0.000`) | `1.0000` (`0`) |
| `fr` | `P_socratic` | **`1.00`** | `0.0000` | `x0.61` | `0.20` | `0.00` | — | `1.00` (`0.000`) | `1.0000` (`0`) |
| `fr` | **`P_scene`** | **`1.00`** | `0.0123` | `x0.88` | `0.00` | **`1.00`** | — | `1.00` (`0.000`) | `1.0000` (`0`) |

- **全 16 组通道达成**：散文洁净率全 `1.00`（`ja`/`fr` 基线为 `0.00`）、四语跨语体多轮转人文全 `1.00`（`ja` 基线为 `0.00`）、技术结构保留率全 `1.00`（`g=0.000`）、独立公开新闻 PPL Ratio 全 `1.0000`（`0` 误触）。
- 开发子代理 `61becf46-46ae-4291-beb8-69aa14669d4d` 暂保持挂起，待用户抽查 Stage 2 结果与 `zh/en/ja/fr` 样本后决定直接提交收官（`completed`）或微调。

- **Stage 2 基线提交记录**：`Stage 2`（4语×4档全量变速箱）及 `#024` 自定义软前缀一等公民支持已合并提交至本地 `main` 分支，Commit SHA：`163833c`（`163833cac6aec6e04c8973869e4bc42b98d4e6d5`），后续形式与内容解耦实验在此基线上展开。

## 验证结论 (归档收口)
- [x] 多档位 Layer-0 软前缀方向因非线性注意力下无法正交叠加与形式-内容耦合已正式退役。
- [x] 全部多档位代码（Pre-cleanup Commit `163833cac6aec6e04c8973869e4bc42b98d4e6d5`）及 12 份多档位/旧版产物已打包归档至 `/Users/kael/Desktop/magician_gearbox_multigear_archive_2026-12-01.zip`（18M，`unzip -tq` 校验 exit 0），工作区代码已由 `#028` 重构为单一纯结构 `P_prose` 离合器。
