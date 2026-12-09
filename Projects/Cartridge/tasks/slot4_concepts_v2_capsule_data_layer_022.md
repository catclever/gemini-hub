---
id: slot4_concepts_v2_capsule_data_layer_022
title: 第 4 槽 Concepts v2 原子胶囊数据层规范与自动化炼囊流水线（Book-to-Capsules）
status: completed
priority: high
tags:
- scheme-a
- v2.4
- concepts
- data-layer
- card-forge
session: conversation://207f5f84-6b1f-46dd-b72e-d4b92fcd164b
---

# 第 4 槽 `Concepts v2` 原子胶囊数据层规范与自动化炼囊流水线（Book-to-Capsules）

## 任务目标与背景
承接上游 `invoker #027` 与 **`invoker #031`（`Concepts v2` / `concept_atlas_v2_4`）** 实证定型（见 [`invoker/kb/slot4_concepts_v2_4_empirical_findings.md`](file:///Users/kael/.gemini/Projects/invoker/kb/slot4_concepts_v2_4_empirical_findings.md)）：
- 运行期路由、三阶段动态吸收、1-hop 跟随与 Turn-Local 容量上限已在 `orrery/concepts_v2.py` 闭环；
- 但真机实测同时证明，第 4 槽能否稳定压过强先验 IP（如《哈利·波特》）的顽固错误预训练记忆、不串味、不剧透且支持「全书底包 + 角色私卡 + 社区共创」自由混拼，很大程度上取决于**胶囊数据层本身的结构设计、粒度拆解与叙事写法规范**。
- 本任务卡在 `Cartridge` 侧定型 **`Concepts v2` 原子胶囊数据层规范** 与 **自动化分卷炼囊工坊（`Book -> AtomicCapsuleSpec` Pack）**，供下游引擎接入卡消费编译 `concept_atlas_v2.safetensors`。

---

## 一、原子胶囊数据层 Schema（对齐 `AtomicCapsuleSpec`）
每颗胶囊仅由自然语义内容构成（内容即触发词）：
- `capsule_id: str`：唯一语义标识（如 `hp_lupin_escort_detail`）
- `title: str`：完整规范标题（如 `莱姆斯·卢平护送行动`、`沧澜密匣`；避免 1–2 字泛称或共享短名碎片，以免 1-hop 与粒度判定冲突）
- `text: str`：可变长完整自然陈述叙事（以把一件事说清楚为准；单颗建议控制在 **~60–110 tokens**，以适配 `Qwen/Qwen3-8B` Turn-Local **`K <= 3` 颗 / `<= 240 tokens`** 物理容量甜点）
- `source_pack: Literal["world_base", "character_private", "community_addon"]`：
  - `world_base`：全书公共底包；
  - `character_private`：角色私有记忆/主观认知卡（同事件优先级最高）；
  - `community_addon`：社区共创补充包（去重吸收阈值 `0.50`，不吞并公共/私卡设定）。
- `granularity: Literal["auto", "overview", "detail"]`：支持宏观事件总览（如 `七个波特行动总览`）与微观细节/器物卡（如 `疯眼汉·穆迪陨落`、`沧澜密匣`）合法共存。
- `min_stage: int`, `max_stage: Optional[int]`：分卷/阶段生效区间（按读到的卷数推进，不靠元禁令遮掩）。
- `perspective: str` (`"objective"` 或 `"subjective:<persona_id>"`) + `perspective_topic_key: Optional[str]`：同阶段下角色主观卡自动覆写同主题客观百科，阻断“上帝视角剧透”。
- `afterglow_impulse: Dict[str, float]`：可选情绪弦脉冲（如 `{"sorrow": 0.9}`、`{"vigilance": 0.8}`）。

### 三项零容忍数据红线（Static & Linter Guard）
1. **零黑名单**：`exclude_aliases` 强制为空 `()`（同名异义 100% 交由潜空间域门控消除）；
2. **零手工触发体系**：严禁手写触发词表、严禁人工分拆 `Type-EF/Type-EE`、严禁撰写 9 句 FAQ 问例模板；
3. **零第四面墙 & 零反向补丁**：严禁 `FORBIDDEN_FOURTH_WALL_SPOILER_PHRASES`（`"勿剧透"`/`"第N阶段"` 等），严禁站在结局视角编写 `"双耳完好"`/`"尚未开店"`/`"还没断指"` 等反向补丁。

---

## 二、实证凝练的四大“高质量写实制卡黄金准则”
1. **准则 A · 诚实当下态（Honest Present-Only State）**：
   - 分卷提取胶囊时仅允许读取截至当前 `stage` 的正文窗口，平实描述当期真实状态，绝不引入未来章节术语或逆向否定补丁。
2. **准则 B · 正面关系动词-宾语锁死 + 顺势消解先验冲突（`#031` 真机核心规律）**：
   - 当底座对已知 IP 存在错误预训练记忆（如 `Qwen3-8B` 误记“七个波特里卢平护送的是哈利·波特”）时，胶囊若仅侧面带过“与乔治同乘飞天扫帚殿后”，在多胶囊并行注意力下会被基座缝合成“卢平护送哈利、与乔治同乘”；
   - **数据规范强制要求**：关键人物/事件胶囊必须**正面写死主谓宾关系**，并顺势解释**表象误会从何而来**（例：`“莱姆斯·卢平在七个波特行动中负责护送饮下复方汤剂扮作哈利的乔治·韦斯莱”`），在因果上合龙“哈利外貌”与“乔治实体”，以稳定击穿错误预训练先验。
3. **准则 C · 1-hop 规范专名锚定 + 无列表符纯散文体**：
   - 主胶囊正文中提及需要顺藤摸瓜的器物/机构（如 `冥想盆`、`沧澜密匣`、`雾灯司`）时，拼写须与目标胶囊 `title` 精确一致；
   - 正文严禁使用 Markdown 项目符号/编号列表（`-`、`1.`、`*`），以免破坏 `Gearbox P_prose` 散文腔。
4. **准则 D · 多粒度成对抽提 + 主客观配对**：
   - 宏观战役/剧情线产 1 颗 `overview` 胶囊（点明主线与关键人物/子事件名），关键人物遭遇或核心器物单独产 `detail` 胶囊；
   - 存在“表面误解 vs 幕后真相”的桥段（如斯内普双面卧底、沈墨密令转舵），成对产出 `objective` 与 `subjective:<persona_id>` 并对齐 `perspective_topic_key`。

---

## 三、实施要点
1. **开放胶囊包落盘格式（`pipeline/concept_capsule_schema.py`）**：
   - 定义标准 JSONL + Pack Manifest 格式，支持 `world_base`、`character_private`、`community_addon` 多包无损合并、校验与反序列化（与 `invoker/orrery/concepts_v2.py::AtomicCapsuleSpec` 1:1 字段对齐）。
2. **自动化分卷炼囊工坊（`pipeline/concept_capsule_miner.py`）**：
   - 替代旧 `#018 / #011` 基于 `<=30字电报体` 与 `Type-EF/EE` 的概念拆解思路；
   - 实现 `book.txt` 按卷切窗 LLM 抽提 Prompt（严格遵循 Route 2B 仅结构/提示词辅助抽提原文事实，分卷隔离防剧透）：自动产出 `overview`、`detail`、器物 `detail` 与 `subjective` 视角胶囊；
   - 若存在高先验 IP 已知设定，增加“关键关系显式动词-宾语改写与表象冲突消解”精修 Pass。
3. **数据层质检门禁（Capsule Data Linter）**：
   - 自动扫描拦截：`exclude_aliases` 非空、第四面墙禁用词、反向补丁模式（`"完好/尚未/还没..."` 启发式警告）、Markdown 列表符、单颗 token 超长提醒（建议 `<= 110 tokens`，单颗硬警告 `> 180 tokens`）、1-hop 悬空专名与 `perspective_topic_key` 配对完整性校验。
4. **对接 `forge.py` 与下游接入卡**：
   - 在 `pipeline/forge.py` 中支持输出标准胶囊数据包（`concepts/capsules.jsonl` + `capsule_pack_manifest.json`），供下游 `Concepts v2` 运行时接入卡编译 `concept_atlas_v2.safetensors`。

---

## 交付验收清单
- [ ] 定义与 `invoker` `AtomicCapsuleSpec` 1:1 对齐的开放胶囊包 Schema、加载器与校验器；
- [ ] 实现支持分卷隔离防剧透、多粒度共存、主客观配对及“关系动词-宾语显式锁死”的 `Book-to-Capsules` 自动化抽提管线；
- [ ] 实现 Capsule Data Linter（零黑名单、零第四面墙、无反向补丁、零列表符、token 预算与 1-hop 闭环检查）；
- [ ] 在《哈利·波特》片段及原创测试文本上完成自动化抽囊与单元测试验证。

---

## 执行跟踪与定案技术方案
- **Session**: `conversation://207f5f84-6b1f-46dd-b72e-d4b92fcd164b`
- **定案设计**：
  1. `pipeline/concept_capsule_schema.py`：1:1 对齐上游 `invoker/orrery/concepts_v2.py::AtomicCapsuleSpec`，定义 `ConceptCapsulePack`（`capsules.jsonl` + `capsule_pack_manifest.json`，`concept_capsule_pack_v2_4`）、多包无损合并 `merge_capsule_packs`（`character_private > world_base > community_addon`）与 `CapsuleDataLinter`（零黑名单、零手工触发/FAQ 字段、零第四面墙及阶段禁令、零 Markdown 列表符、反向补丁启发式拦截、Token 预算 `<=110` 提醒 / `>180` 硬警告、1-hop 规范 `title` 闭环及跨阶段泄漏校验、`perspective_topic_key` 配对完整性）。
  2. `pipeline/concept_capsule_miner.py`：五段式因果分卷 `Book -> Capsules` 自动化炼囊工坊（Stage 0 分卷切窗隔离防剧透 → Stage 1 跨块事实抽取 + 规范专名账本归并 + 散文合成/多粒度 `overview`+`detail`/主客观成对抽提 → Stage 2 跨卷状态迁移 `max_stage` 封顶而不写反向补丁 → Stage 3 `known_ip` 正面主谓宾锁死与表象伪装冲突消解精修 Pass → Stage 4 Linter 自动清洗与定向修复闭环）。
  3. `pipeline/forge.py` / `pipeline/soul_assembler.py` / `pipeline/backends/base.py`：`forge.py` `--slots ...,concepts` 自动炼囊与 `_work/capsules/` 缓存接入，输出标准 `concepts/capsules.jsonl` + `concepts/capsule_pack_manifest.json`，`load_cartridge_bundle` 兼容识别未编译数据层包 `type="concept_capsule_pack"`（向后 100% 保留 `--concepts_pack` `faceted_concept_pack_v1`）。
  4. `Tests/test_concept_capsule_v2_4.py`：Schema、多包合并、Linter 全红线、HP（七个波特/卢平/乔治/穆迪/斯内普/冥想盆）与原创雾港多阶段炼囊单测 + `forge.py` 集成验证。

---

## 合并与沙盒验证记录（待真机/人工验收）
- **质量与功能验证（复用 `dev` 沙盒单测实测证据）**：
  - `uv run --no-sync python -m unittest Tests/test_concept_capsule_v2_4.py -v` → **`Ran 13 tests in 1.871s — OK`**（13 passed, 0 failed, 0 errors, 0 skipped），覆盖 `AtomicCapsuleSpec` 1:1 字段与三项零容忍红线、`ConceptCapsulePack` JSONL/Manifest 落盘与篡改拒载、三来源包无损合并、`CapsuleDataLinter` 全规则检查（列表符/第四面墙/反向补丁/Token 梯次/1-hop 闭环/阶段跃迁泄漏/`perspective_topic_key` 配对）、HP（Stage 4/7 隔离、SVO 显式锁死、双面真相主客观配对、冥想盆 1-hop）与原创雾港（分卷自动切分、`max_stage` 演进、Markdown 清洗与定向修复）自动炼囊，以及 `forge.py` `--slots concepts`（含无 8B 基座 `--skip_gate` 直出、全四槽联合锻造、向后兼容 `--concepts_pack`）。
  - `uv run --no-sync python -m unittest Tests/test_forge_v2_3.py Tests/test_faceted_concept_capsule_v2_3.py -v` → **`Ran 22 tests in 2.357s — OK (skipped=1)`**（21 passed；1 项 MLX Metal GPU + PyTorch 联调测试因无头沙盒硬件门控跳过；带 `_task_022` 草案别名注入复跑同样 `22 tests — OK (skipped=1)`）。
- **交付与产物轨迹**：
  - 新增文件：`pipeline/concept_capsule_schema.py`、`pipeline/concept_capsule_miner.py`、`Tests/test_concept_capsule_v2_4.py`
  - 更新文件：`pipeline/backends/base.py`、`pipeline/backends/__init__.py`、`pipeline/soul_assembler.py`、`pipeline/forge.py`
  - 临时草案与备份：`*_task_022.py` 与 `*.bak.py` 已全部清理并经 SHA-256 校验；`merger` 已静默回收，`dev`（`b6ff2f78-48f3-4dfe-88ef-9322505e748c`）挂起保留待验收。

### 复测与 5 项实测问题修复记录（2026-12-05）
- **5 项修复落地**：
  1. 空返回硬报错守卫（`parsed_llm_chunks` / `empty_llm_chunks` / `unparseable_llm_chunks` 统计，0 胶囊抛 `RuntimeError`）；
  2. 扁平 `第X章` / `Chapter N` 自动去重并按字数均衡归阶段（`split_book_into_stages(..., auto_chapter_stages=True)`）；
  3. 同阶段多块 `overview` 单一聚拢与近似 `detail` 合并（`_are_near_duplicate_details` + `STAGE_SYNTHESIS`）；
  4. 自然精炼专名标题 Prompt 规范 + Linter 软提醒 `TITLE_OVERLONG_CLAUSE_ADVISORY`；
  5. `perspective_gap`（`objective` + `subjective:<persona>`）与 `afterglow_impulse` 强化示例与合并保留。
- **单测验证（复用 `dev` 沙盒结果）**：
  - `uv run --no-sync python -m unittest Tests/test_concept_capsule_v2_4.py -v` → **`Ran 17 tests in 1.828s — OK`**（`17 passed, 0 failed, 0 errors, 0 skipped`）。
- **《小王子》零手工配置真机复测**（`pipeline/output/LittlePrince_v24_capsules_v2/`）：
  - 自动按 27 章均衡切分 4 阶段（`第一章–第七章` / `第八章–第十三章` / `第十四章–第二十一章` / `第二十二章–第二十七章`）；
  - 产出胶囊质量显著跃升：标题精炼自然（`小王子的玫瑰`、`狐狸的秘密`、`沙漠水井`、`石墙黄蛇之约` 等）、3 组完整 `perspective_gap` 主客观配对（`world_base: 8` + `character_private: 3`）、全胶囊均含 `afterglow_impulse`、Linter `0 errors / 0 warnings / 0 advisories`、`repair_fixed_count=1`；
  - 新埋点同时定位出 `pipeline/config.yaml` (`max_tokens: 8192`) 在思考型 `gemini-4-hydrogen` 下对 4500 字块偶发思考耗尽截断（`empty_llm_chunks: 5, unparseable_llm_chunks: 2`）及 `LLMClient` 遇 `502` 无重试问题，待确认是否一并调大 `max_tokens` 与补齐重试。

### `max_tokens=16384` + Gemini 重试与非思考分片解析补强后《小王子》全量零配置复测（2026-12-05）
- **改动文件**：`pipeline/config.yaml`（`max_tokens: 8192 -> 16384`）、`pipeline/libs/llm_client.py`（`_chat_gemini` 新增 429/5xx/传输异常指数退避重试 `max_retries=3` + 过滤 `thought` 分片安全拼接文本）。
- **《小王子》零手工配置全量复测**（`pipeline/output/LittlePrince_v24_capsules_v2/`）：
  - 命令：`uv run --no-sync python pipeline/forge.py --book pipeline/input/小王子/小王子.txt --name LittlePrince_v24_Auto --output_dir pipeline/output/LittlePrince_v24_capsules_v2 --slots concepts --known_ip --concept_personas 小王子,飞行员 --skip_gate`
  - **9/9 分块 100% 解析成功**（`parsed_llm_chunks=9, empty=0, unparseable=0, failed=0`），自动按 27 章均衡切分 4 阶段；
  - 产出 **`67` 颗**胶囊（`world_base: 43` + `character_private: 24`，`overview: 4` 每阶段精确 1 颗 + `detail: 63`），`synthesized_groups=6`、`repair_fixed_count=7`、`state_transitions=1`（`s1_engine_breakdown` 自动封顶 `max_stage=3`）；
  - 体检零错误零警告：`errors=0, hard_warnings=0, warnings=0, advisories=4 (111..138 tok), dangling_references=0`，均长 **`76.63 tokens`**（`52..138`）。

### 架构升级定案（2026-12-06）：全书底包与角色流变覆写包二段式解耦
- **核心共识**：推理过程默认支持**不限定角色、基于全书底包（`world_base`, `active_persona=None`）独立运行**；角色私卡（`character_private`）严格收窄为「真·信息不对称防开天眼覆写补丁」，且与全书底包解耦为二段式炼制：
  1. **Step 1 · 纯净完整全书底包（`world_base`）**：不抽空人物心理描写，跨阶段同名演化自动封顶旧卡 `max_stage = s - 1`（并新增 Linter 检查 `DUPLICATE_ACTIVE_TITLE_OVERLAP`）。
  2. **Step 2 · 独立角色流变覆写包（`mine_persona_overlay`）**：以已炼好的 `world_base` 为基准按需独立炼制，仅针对该角色在当前阶段绝不可能知道的幕后真相/认知盲区生成极薄 `character_private` 覆写卡，支持随剧情揭示设定 `max_stage` 自然退役，并强制继承客观卡核心检索锚点词（新增 Linter 检查 `SUBJECTIVE_ANCHOR_MISSING_WARNING`）。
  3. **热拼与 CLI**：支持独立 `--world_base_pack` + `--persona_overlay` 炼制轻量角色包，经 `merge_capsule_packs` 无损拼合；`forge.py --slots concepts` 默认出纯净全书底包，传入 `--concept_personas` 时自动二段式叠加。

### 二段式解耦升级落地与《小王子》真机两阶段复测验证（2026-12-06）
- **质量与功能验证（双轨实测证据）**：
  1. **单元测试（复用 `dev` `bd78b1d6-6da8-4c46-bef9-0bcbd14ee644` 沙盒单次全量结果）**：
     - `Tests.test_concept_capsule_v2_4`（`23/23 ok`，含新增 6 项 `TestDecoupledWorldBaseAndPersonaOverlayV24`：`DUPLICATE_ACTIVE_TITLE_OVERLAP`、`SUBJECTIVE_ANCHOR_MISSING_WARNING`、跨阶段同名自动收口 `max_stage = s - 1`、默认纯净 `world_base` `character_private == 0`、独立 `mine_persona_overlay` + 认知退役 + 锚点继承 + 无损多包 `merge_capsule_packs` 严格体检、CLI `--world_base_pack`/`--persona_overlay` 与 `forge_cartridge` `_work/capsules/world_base/` + `overlays/<persona>/` 缓存）+ `Tests.test_forge_v2_3`（`13/13 ok`）→ **36 total / 36 passed / 0 skipped / 0 failed / 0 errors（2.915s）**。
     - `py_compile` 全部通过，CLI `concept_capsule_miner.py --help` 参数就绪，零 `_task_022` 残留引用。
  2. **《小王子》真机两阶段解耦实测（`gemini-4-hydrogen`）**：
     - **Step 1 纯全书底包（零 `--concept_personas`、零手动阶段配置）**：
       - 命令：`uv run --no-sync python pipeline/forge.py --book pipeline/input/小王子/小王子.txt --name LittlePrince_v24_WorldBase --output_dir pipeline/output/LittlePrince_v24_world_base --slots concepts --known_ip --skip_gate`
       - 结果：`9/9` 分块 100% 解析成功，产出 **`30` 颗纯 `world_base` 胶囊**（`character_private: 0`，`overview: 4` + `detail: 26`，均长 **`82.97 tokens`** `[77..90]`，45 条精确 1-hop 边），Linter **0 errors / 0 hard_warnings / 0 warnings / 0 advisories**；自动完成 4 处跨阶段状态演进收口（`独一无二的花` `[1..1] -> [2..2] -> [3..None]`、`撒哈拉迫降` `[1..3]`、`沙漠里的蛇` `[3..3]`），全程零同名重叠。
     - **Step 2 独立角色流变覆写包（不重读/重炼原书，直连 `--world_base_pack` + `--strict`）**：
       - `飞行员`（`pipeline/output/LittlePrince_v24_overlay_pilot/`）：1 次 LLM 调用即过 `--strict`，精准产出 **1 张**认知盲区卡（`[3..3]` `非洲沙漠中的孤旅与未知的沙漠里的蛇`，第 4 阶段石墙目击毒蛇后自然退役）。
       - `小王子`（`pipeline/output/LittlePrince_v24_overlay_prince/`）：通过 `--strict`，精准产出 **7 张**高纯度信息不对称卡（`土耳其天文学家/B612编号`、`巨蟒吞象图往事`、`[2..2]` 离别玫瑰时的误解与委屈随第 3 阶段顿悟自动退役、`高山回音误判`、`不知漏画羊嘴套皮带`、`不知荒漠将成最美最凄凉之地`）。
     - **三包无损热拼校验（`pipeline/output/LittlePrince_v24_merged_all/`）**：`world_base (30) + 飞行员 (1) + 小王子 (7) = 38` 颗胶囊，`strict=True` 体检 **0 errors / 0 hard_warnings / 0 warnings**，`world_base` 原文 100% 未被篡改（`world_base texts 100% untouched: True`）。
- **交付与产物轨迹**：
  - 正式合并更新文件：`pipeline/concept_capsule_schema.py`、`pipeline/concept_capsule_miner.py`、`pipeline/forge.py`、`Tests/test_concept_capsule_v2_4.py`（字节级 `cmp -s` 校验一致，已清零所有 `*_task_022.py` 与 `*.bak.py`）。
  - 挂起待验收子代理：`dev`（`bd78b1d6-6da8-4c46-bef9-0bcbd14ee644`）；异常 `merger`（`559cda7b`）与先前异常 `dev`（`b6ff2f78`）已静默回收。

### 「粉红大象」反向剧透修复与分批并发 Overlay 升级验证（2026-12-06）
- **修复内容**：
  1. `pipeline/concept_capsule_schema.py`：新增 `SUBJECTIVE_PINK_ELEPHANT_PATTERNS`（中/英高精准规则）与 Linter 校验 `SUBJECTIVE_PINK_ELEPHANT_SPOILER_WARNING`（严格限定 `subjective:*` 胶囊，阻断 `--strict` 与触发自动修复，不误伤 `objective` 底包与正常情感描写）；
  2. `pipeline/concept_capsule_miner.py`：在 `_OVERLAY_SYS/USER`（中/英）、`_INLINE_GAP_ADDENDUM` 与 `_REPAIR_USER` 新增第 4 条铁律（严禁“不知道/没察觉/毫无所知/不知X + 隐藏真相”式负向泄密，强制纯正向受限信念，人称保持中立待定）；并将 `mine_persona_overlay_async` 升级为按阶段分批并发抽提（默认 `overlay_batch_size=12` + 轻量 `[CROSS_STAGE_TIMELINE_INDEX]` 保持跨阶段退场感知 + 空返回/MAX_TOKENS 自动对半拆批重试 + 同目标重叠去重）；
  3. `Tests/test_concept_capsule_v2_4.py`：新增 `test_7`（中英文粉红大象校验与客观卡豁免）、`test_8`（Overlay 定向修复闭环）、`test_9`（多分批并发、轻量时间线目录、空返回对半拆批恢复与跨批去重）。
- **质量与功能验证（双轨实测证据）**：
  1. **单元测试（复用 `dev` `bd78b1d6-6da8-4c46-bef9-0bcbd14ee644` 沙盒单次全量结果）**：
     - `Tests.test_concept_capsule_v2_4`（`26/26 ok`）+ `Tests.test_forge_v2_3`（`13/13 ok`）→ **39 total / 39 passed / 0 skipped / 0 failed / 0 errors（2.326s）**；零 `_task_022` 引用与临时文件残留。
  2. **真机回扫与复测（`gemini-4-hydrogen`，零重炼原书）**：
     - 新 Linter 回扫旧版 8 张角色私卡，**7/7 零误报**精准命中全部否定式泄密卡；
     - 重跑 `飞行员`（`pipeline/output/LittlePrince_v24_overlay_pilot_v2/`，`1` 张）与 `小王子`（`pipeline/output/LittlePrince_v24_overlay_prince_v2/`，`overlay_batches=3, split_retries=0, failed_batches=0, repair_fixed_count=2`，`11` 张）全部一次性通过 `--strict`（彻底消除 `MAX_TOKENS` 溢出与全部粉红大象泄密句式）；
     - 三包无损热拼（`pipeline/output/LittlePrince_v24_merged_all_v2/`：`world_base 30 + 飞行员 1 + 小王子 11 = 42` 张）通过 `strict=True` 体检：**0 errors / 0 hard_warnings / 0 warnings**，`world_base` 原文 100% 零改动。
- **交付轨迹**：更新并校验合并 `pipeline/concept_capsule_schema.py`、`pipeline/concept_capsule_miner.py`、`Tests/test_concept_capsule_v2_4.py`；`dev`（`bd78b1d6-6da8-4c46-bef9-0bcbd14ee644`）保持挂起待最终验收与人称定案。

---

## 最终验收结论（2026-12-06）
- **用户验收结果**：已正式确认结项；人称规范问题转交 `invoker` 侧结合运行时角色卡/视角机制开展原研，待定案后回流 `#011`。
- **双轨验证汇总**：
  1. **单元测试**：`Tests/test_concept_capsule_v2_4.py`（`26/26 ok`）+ `Tests/test_forge_v2_3.py`（`13/13 ok`）→ **`39/39 passed`**（0 failed, 0 skipped, 2.326s），完整覆盖 1:1 Schema、三项零容忍红线、两阶段解耦 `world_base` + 独立 `mine_persona_overlay`、跨阶段同名自动收口 `max_stage = s - 1`、`DUPLICATE_ACTIVE_TITLE_OVERLAP`、`SUBJECTIVE_ANCHOR_MISSING_WARNING`、`SUBJECTIVE_PINK_ELEPHANT_SPOILER_WARNING`、多批并发与对半拆批恢复、无损三包热拼与 `forge.py` 缓存接线。
  2. **真机全链路实测（《小王子》+ `gemini-4-hydrogen` + `Qwen/Qwen3-8B` 8-bit MLX）**：
     - Step 1 纯全书底包 `LittlePrince_v24_world_base/concepts`：`9/9` 分块 100% 解析，产出 **30 张**纯 `world_base` 胶囊（均长 `82.97 tokens` `[77..90]`，45 条精确 1-hop 边），0 errors / 0 warnings / 0 advisories；
     - Step 2 独立角色流变 Overlay（`飞行员` 1 张 + `小王子` 分 3 批并发 11 张）：彻底消除粉红大象负向泄密与 `MAX_TOKENS` 溢出，三包热拼 **42 张**（`LittlePrince_v24_merged_all_v2`）通过 `strict=True` **0 errors / 0 warnings** 且 `world_base` 原文 100% 零改动；
     - 下游 `Qwen3-8B` 9 组对照推理暴露的 3 项运行时优化点（严格 `K<=3 / <=240 tok` 总预算截断、`character_private` 全局权重收敛 + 规范标题精准命中加权、同 `perspective_topic_key` 协同拉入）已全部记入 `#011`。
- **清理状态**：已静默回收全部子代理，工作区零 `*_task_022*` / `*.bak*` 残留文件。
