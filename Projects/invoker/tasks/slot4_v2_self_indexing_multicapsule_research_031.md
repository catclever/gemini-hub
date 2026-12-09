---
id: slot4_v2_self_indexing_multicapsule_research_031
title: 原研第 4 槽 v2：自索引可复用原子多胶囊、多粒度吸收与容量上限（Concepts v2）
status: completed
priority: high
tags:
- scheme-c
- concepts
- multicapsule
- self-indexing
- mmr
- orrery
session: null
---

# 原研第 4 槽 v2（`Concepts v2`）：自索引可复用原子胶囊、多粒度动态吸收、1-hop 专名跟随与 Turn-Local 多胶囊容量上限研究

## 任务目标与背景
承接 `#027`（`orrery/concepts.py` 单胶囊白盒闭环与去刻意化实证）暴露的下一阶段核心需求：面对《哈利·波特》或长篇原创小说这类**数百实体、数千～上万胶囊**且支持**全书世界底包 + 角色个人卡 + 多用户共创胶囊自由拼装复用**的开放生态，手工编写触发词、拆分 `Type-EF/Type-EE`、撰写 9 条 FAQ 问句以及硬性单胶囊截断均不可扩展。本任务在进入下游 `Cartridge #011` 万切面工程前，完成**自索引可复用多胶囊架构**的白盒机理研究与真机消融定型。

## 核心设计原则（已与用户对齐）
1. **自索引原子胶囊（内容即触发词）**：每颗胶囊仅由自然 `title` + 可变长完整叙事 `text`（+ 可选 `stage` / `perspective` 视角标签）构成，**不限制硬字数、以把一件事说清楚为准**，严禁上帝视角“双耳完好/尚未开店”反向补丁，坚持诚实当下态。
2. **全正文平等候选召回 + 纯白盒语义拦截**：`title` 与 `text` 中出现的所有实体/专名一律平等进入词法初筛候选池（如正文提及配角“卢平”照样入池，不做脆弱的 title/body 词法打折），精确消歧与过滤完全交由白盒语义探针承担。
3. **多粒度天然共存（概览胶囊 × 细节胶囊）**：允许宏观事件胶囊（如 `【七个波特行动】` 交代前因后果并提及穆迪牺牲）与微观细节胶囊（如 `【疯眼汉穆迪之死】` 详述经过与哈利情感羁绊）在胶囊池中合法共存，按用户问题焦点动态组合或吸收。

## 四大核心原研课题
1. **零 FAQ 自索引路由与跨语态偏移攻关（衔接 `#030` 层位扫频）**：
   - 仅从胶囊自身 `(title, text)` 自动抽取专名倒排索引与残差/SAE 语义向量，由全包胶囊池均值 vs 世俗负例构筑零黑名单世界域门控；
   - 解决 `#027` 实验 A 发现的 `L12/L15` 陈述正文→短提问语态偏移（系统对比：更深语义层 `L18/L20/L22` 纯残差探针 vs 双语态中性背景中心化 vs 轻量零人工句法视角对齐），目标在**零手写 FAQ 问句**下同步达成高问句/陈述召回与 `0.000` 世俗同名误触。
2. **跨卡复用与多粒度胶囊动态吸收机制（MMR + 粒度适配 + 视角覆盖）**：
   - 构建混合多来源胶囊库（全书公共底包 + 角色私有卡 + 社区共创重复胶囊 + 宏观概览/微观细节胶囊）；
   - 设计并消融**推理期动态吸收与编排策略**：余弦/实词覆盖 MMR 去重、宽问选概览 / 细问选细节 / 跨分支并行多挂，以及同阶段下**角色主观认知胶囊覆盖公共客观百科胶囊**（防止角色开天眼）。
3. **自动 1-hop 专名跟随（顺藤摸瓜）与原创世界防幻觉**：
   - 当主胶囊 `text` 提及另一颗胶囊的 `title`（如 `冥想盆`、原创世界 `沧澜密匣`）而用户原话未提及时，自动做 `0.1ms` 字典 1-hop 跟随；
   - 对比高先验已知专名 vs 零先验原创专名的按需跟随门控与预算防雪崩策略。
4. **`Qwen/Qwen3-8B` Turn-Local 多胶囊物理容量上限与防串台评测**：
   - 在纯轮内常驻（`fade_start_step = None`）单点拼接通道上，系统扫频 `1 / 2 / 3 / 4` 颗可变长胶囊（约 `80 / 160 / 260 / 400+` tokens），对比**无列表符短行分槽 `【标题】正文`** vs 扁平拼接；
   - 定量测绘多事实召回率、**跨实体属性绑定准确度（不张冠李戴）**、`Gearbox P_prose` 脱壳率、`rep4` 与全栈 `WMT21 ppl_ratio <= 1.25` 曲线，并验证多实体并存下的多槽焦点状态机（`2~3` 槽）与 1 轮切题清零。

## 下游毕业交付物
- `orrery/concepts.py` v2 多胶囊原研实现与真机消融报告（`Qwen/Qwen3-8B` `8-bit` MLX / `bf16` Torch，严格 4 层 DAG、零 `softplus_floor`）；
- 沉淀至 `kb/` 并导出兼容开放复用生态与下游 `Cartridge #011` 万切面工程的 `concept_atlas_v2_4` 规范。

## 参考资料
- `kb/slot4_concepts_v2_3_empirical_findings.md`
- `kb/gearbox_v2_single_structure_clutch_contract.md`
- `tasks/attitude_tree_golden_layer_sweep_030.md`

## 执行跟踪
- Session: `conversation://512a707c-547c-43f3-ba76-c03d3cd55336`（2026-12-02 12:56 启动；注：`update_task_status` MCP 接口不含 `session` 参数，已同步激活 `status: active` 并在正文关联主对话链接）

## 验证结论（双轨实证证据）
1. **质量与功能验证（离线单测 + 架构 DAG + `Qwen/Qwen3-8B` 8-bit MLX 真机消融）**：
   - `orrery/tests/test_concepts_v2.py`（`dev` 沙箱执行）：`.venv/bin/pytest -q orrery/tests/test_concepts_v2.py` -> exit `0`（**`11 passed in 3.76s`**），覆盖零黑名单/第四面墙/诚实当下态、全正文平等自索引、双语态去偏、3 路动态吸收与防误吞、0.1ms 1-hop 防雪崩、无列表短行分槽与 PyTorch/NumPy 拼接等价、3 槽焦点与切题清零、`concept_atlas_v2_4` 序列化与篡改检测、MLX `mx.int32`/Torch `long` 回归与 Pre-Assistant WMT21 对齐；
   - 合并后架构 DAG 与向后兼容校验（唯一一次执行）：`.venv/bin/pytest -q orrery/tests/test_architecture_dag.py orrery/tests/test_concepts.py` -> exit `0`（**`22 passed in 6.66s`**）；严格零警告 CLI 检查 `.venv/bin/python -W error::RuntimeWarning -m orrery.concepts --v2 --dry-run-smoke` 与 `-m orrery.concepts_v2 --dry-run-smoke` 均 exit `0`（`~1.0–1.1s`）；
   - **`Qwen/Qwen3-8B`（Apple Silicon MLX `8-bit` / `8.500 bpw`）全四大课题真机消融**（`.venv/bin/python -W error::RuntimeWarning -m orrery.concepts_v2 --out-dir vault/sightings/concepts_v2 --model-repo Qwen/Qwen3-8B --precision 8bit --no-resume-checkpoint`，exit `0`，耗时 `427.26s`，全 6 伴生组件同炉挂载）：
     - **Pillar 1（零 FAQ 自索引 & `L12..L24` 扫频）**：双世界全层 `body_mention_recall = 1.000`；原创世界 `dual_mood_centered (L18+L22)` 与 `single_L24` 达 `q1=0.900 / s1=1.000 / mood_gap=+0.100 / secFPR=0.000 / neuFPR=0.000 / Macro-F1=0.969`；已知 IP `single_L24` 达 `q1=0.700 / qA=0.800 / s1=1.000 / secFPR=0.000 / F1=0.906`，`zero_human_view_aligned` 达 `q1=0.800 / qA=0.900 / s1=1.000 / F1=0.905`（1 条文学近邻 `乔治·奥威尔` 边界误触 `secFPR=0.125`）。
     - **Pillar 2（混合多来源动态吸收）**：`hybrid_mmr_granularity_perspective` 在双世界同步达成 `duplicate_absorption_rate=1.000`（基线 `0.000`）、`focused_detail_accuracy=1.000`、`multibranch_parallel_recall=1.000`（基线 `0.500`）、`subjective_override_route_rate=1.000`、`subjective_override_no_godseye_gen_rate=1.000`（真机生成零开天眼泄漏）。
     - **Pillar 3（`0.1ms` 1-hop 跟随）**：字典扫描均值 **`0.00655–0.00697 ms`**（`p99 <= 0.024 ms`），全模式 `avalanche_overflow_rate=0.000`；`semantic_gated_1hop` 将原创世界幻觉率由 `1.000 -> 0.000`、事实准确度 `0.000 -> 0.500`（`follow_recall=0.750`），已知 IP 保持 `1.000` 冗余抑制；同时实证发现中文语素透明性混淆（`沧澜密匣`/`潮汐银钥` 条件 NLL 伪熟悉），定案生产默认采用 `semantic_gated_1hop`。
     - **Pillar 4（物理容量上限与多槽焦点）**：`structured_slot_lines` + `Gearbox P_prose` 在 `K=1..3`（`73–230 tok`）双世界均达 `multi_fact_recall=1.000 / attribute_binding=1.000 / cross_talk=0.000 / prose_clean=1.0 / rep4<=0.021 / mounted WMT21<=1.09`（HP `K=3` 胜出 `flat_concat` `1.000 vs 0.667`），`K=4`（`277–290 tok`）跌至 `0.50–0.75`；单挂休眠 `WMT21 ppl_ratio=1.0000`、六组件全栈休眠 **`WMT21 ppl_ratio=1.0125 <= 1.25`**；3 槽焦点接力与单轮切题清零均为 **`1.000`**。
2. **交付与产物轨迹**：
   - 源码：`orrery/concepts_v2.py`、`orrery/tests/test_concepts_v2.py`，及合入改动 `orrery/concepts.py`、`orrery/__init__.py`、`orrery/tests/test_architecture_dag.py`（未触碰 `#029` 并发文件；未执行 Git 提交，待验收确认）；
   - 真机导出资产（gitignored）：`vault/sightings/concepts_v2/{concept_atlas_v2,qwen3_8b_hp_concepts_v2_4,qwen3_8b_mistport_concepts_v2_4}.safetensors`、`cartridge_v2_4_manifest_concepts.json`、`concepts_v2_research_report.json`；
   - 知识库沉淀：`~/.gemini/Projects/invoker/kb/slot4_concepts_v2_4_empirical_findings.md`（经 `kb_record` 同步索引）。

### 复验补录（现场对话 3 项精修，2026-12-02 22:39）
- **单测验证**：`.venv/bin/pytest -q orrery/tests/test_concepts_v2.py` -> exit `0`（**`12 passed in 3.31s`**，新增 Test 12 覆盖单主题防凑数、活跃焦点短指代追问宽容阈值与 `OneHopFollowPolicy.mode == "semantic_gated_1hop"` 默认值）；`.venv/bin/python -W error::RuntimeWarning -m orrery.concepts_v2 --dry-run-smoke` -> exit `0`（`1.001s`）。
- **真机复编与现场对话实证（`Qwen/Qwen3-8B` 8-bit MLX）**：
  - 全量重编刷新（`--no-resume-checkpoint`，`627.22s`，exit `0`）：`cartridge_v2_4_manifest_concepts.json` 已同步导出 `one_hop_policy.mode = "semantic_gated_1hop"`、`min_relative_score_ratio = 0.62`；Pillar 2 `hybrid` 均耗 tokens 减半（HP `186.29 -> 105.57`，雾港 `181.17 -> 92.33`），重复吸收/细问/跨分支并行/主观覆写保持全 `1.000`。
  - 现场对话复测（`task-300`，exit `0`）：① `"卢平在七个波特行动里护送谁，最后安然抵达哪里？"` 真机准确纠偏输出“**莱姆斯·卢平护送的是乔治·韦斯莱（饮下复方汤剂伪装成哈利）……抵达陋居**”；② 4 轮雾港对话中 6 字追问 T2 `"那沈墨当时呢？"` 精准命中 `mp_shen_betrayal_lu_subjective`（不再误拒编造），T3 `"他们俩现在彼此是怎么看的？"` 平滑接力，T4 切回 `Python asyncio.Semaphore` 单轮清零，冷启动世俗同名陷阱 `"沈墨轩秋季书法展…"` 保持 `active=False` 零回归。
