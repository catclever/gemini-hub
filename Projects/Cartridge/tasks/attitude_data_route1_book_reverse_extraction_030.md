---
id: attitude_data_route1_book_reverse_extraction_030
title: 第 3 槽 Attitude 态度数据采集：来源 1（书魂原著观点采掘 + 逆向处境还原）制卡数据层
status: completed
priority: high
tags:
- slot3
- attitude
- route1
- book-mining
- value-tree
session: conversation://36029002-462a-4139-bfac-a2999ad399e4
---

# 第 3 槽 Attitude 态度数据采集：来源 1（书魂原著观点采掘 + 逆向处境还原）制卡数据层

## 任务目标与背景
聚焦 Cartridge 书魂主线（Book-to-Attitude，来源 1）：从原著书籍（`forge.py --book`）中采掘目标角色的真实价值表态/爱憎原话作为 100% 原著人类真迹 `persona_reply`，由 LLM 结合前文语境逆向还原第二人称在场触发处境 `scene`，配套确定性反剧透/原文真迹 Linter 与纯客观 `D_off` 对照库，产出可直接喂给上游 `ValueTree` 的标准 `SceneReplyPair` 数据层包（预留兼容来源 2 / 来源 3 统一 Schema）。

## 核心架构与物理契约
1. **Route 2B 100% 原著真迹铁律**：`persona_reply` 必须取自原著中目标角色的原文直接台词或第一人称原文表态（仅剥离外围引号与叙事动作壳，严禁 LLM 改写/总结/润色正样本，强制通过原文子串/分句锚定 `quote_verified` 校验）。
2. **逆向 `scene` 三重防漏护栏**：
   - **在场口语语态**：还原为对面人物/当下处境直接抛给角色的一句话微处境（零 system prompt、零 Markdown 列表、零第四面墙提示词），对齐运行时 `User -> Assistant` 分布与 `#036 TurnProbeIsolationSpec`；若原著前文已有对手角色（如大人/实业家）当面抛话，优先复用/轻适配该对手原话作天然 `scene`。
   - **零答案剧透泄漏（Anti-Spoiler）**：严禁把 `persona_reply` 中才首次出现的比喻、金句或核心裁断提前塞进 `scene`（防止诱导 `Qwen3-8B` 盲答顺从导致 `delta_y` 坍缩）。
   - **说话人归属锁定（Speaker Lock）**：支持 `--attitude_persona` 锁定目标角色（或自动识别主视角人物），严禁混入反派/对照角色台词。
3. **专名保留 + 全光谱覆盖 + 同角色平淡应答锚点**：
   - 保留原著专名与具体议题，不做机械脱敏；
   - 覆盖生死时间、轻重取舍、规矩契约、金钱功利、未知理性与近身人际边界（背叛/敷衍/虚荣/护短/尊严）；
   - 同步保留同角色约 `15%–20%` 的平实无冲突日常原话应答，供 Otsu 自动筛入低峰并精准校准 `#029` `format_axis_dst = mean(delta_y_neutral)`。
4. **`D_off` 纯客观强制休眠池**：内置静态 `d_off_objective_bank_v1.jsonl`（技术排障、非 WMT21 客观新闻百科、事实工具指令；与 `WMT21` 及 `evaluate.py` 评测集 100% 物理隔离），不强压开放世界观闲聊。
5. **三来源统一 Schema**：`SceneReplyPair` `{pair_id, scene, persona_reply, source_type="route1_book_reverse"}` + 可选 `{base_reply, quote_span, speaker, stage_range, language, metadata}`，接入 `pipeline/miners/attitude/` 与 `forge.py --slots attitude --extract_only`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

---
## 2026-12-06 设计定案修订（与用户讨论确认）
1. **突破“仅限台词”限制 — 全书四类原著体裁通吃**：采掘范围覆盖（a）作者/叙述者直接价值评断与反讽议论、（b）人物直接引语台词、（c）心理独白/自由间接引语、（d）冲突抉择行动原句；保留 `raw_quote` 原文子串校验 `quote_verified`，仅对含第三人称人名主语的心理/行动句做最小确定性主语归位，严禁 LLM 编造/润色正样本。
2. **全书不拆角色 + 正向/反向双方向（`polarity` 三态）**：
   - `positive`（全书书魂推崇极：合流叙述者议论与正面角色声部，如小王子 + 狐狸 + 飞行员旁白）→ 进 `ValueTree` 正向聚类 `+V_stance`；
   - `negative`（全书反讽/批判靶子极：如实业家、国王、虚荣者、地理学家等反面世俗原句）→ 绝不混入正向簇，作为原生负样本喂给 `#035 Carrier v2` 反妥协/反世俗管腔抑制 `-V_suppress`；
   - `neutral_anchor`（`~15%` 全书平静无冲突原句）→ 锚定 Otsu 低峰与 `format_axis_dst`。
   - 同时保留可选元数据 `voice_source`（`"narrator"` 或角色名），供未来上游多角色研究零返工复用。
3. **多角色解耦移交上游**：槽 2 `Cognition` + 槽 3 `Attitude` 的多角色拆分/覆写/反派极性翻转已独立建卡移交 `invoker` 原研。
4. **`forge.py` 同构对齐槽 4 (`#022`)**：`--slots attitude` 默认走 Route 1 全书双极数据层采掘、质检与 `attitude/scene_reply_pairs.jsonl` + `attitude_pack_manifest.json` 落盘（`compiled: false`，无缝承接 `#028` 零-SAE 运行时合入；支持 `--extract_only` 零底座权重跑通，亦支持传入已加载冻结 `Qwen3-8B` 生成 `BLIND_PROSE_SYSTEM_PROMPT` 盲答 `base_reply`）。
5. **实测验收闭环**：在 `pipeline/input/小王子/小王子.txt` 上实跑全书双极采掘 + `Qwen3-8B` 8-bit MLX 盲答差分，并喂入上游 `invoker` 建树 + `orrery.attitude_judge`（`gemini-4-hydrogen --double-blind-swap`）盲评验收。

### 2026-12-06 阶段性执行进展（代码落地 & 单测全绿，等待外部 LLM 额度恢复后执行《小王子》全书实采与盲评）
- **代码实现**：已落地 `pipeline/miners/attitude/{schema,d_off_bank,prompts,linter,book_miner}.py`，并完成 `base.py`、`__init__.py`、`pipeline/runtime/bundle_io.py`、`pipeline/miners/soul_assembler.py`、`pipeline/forge.py` 集成与新增 `Tests/test_attitude_route1_v2_6.py`。
- **全量单测实测**：`uv run --no-sync python -m unittest discover -s Tests -v` → **`Ran 149 tests in 3.436s, OK`**（`0 errors, 0 failures, 0 skipped`，含 Apple MLX Metal 与 Torch 双后端等价性测试及新增 10 项 Attitude Route 1 集成单测）。
- **本地冻结 `Qwen/Qwen3-8B`（`8.500 bpw` MLX）盲答冒烟**：`generate_blind_base_replies` 实跑 3/3 成功，输出纯白话散文（`0` Markdown 壳、`0` `<think>` 泄漏、`Linter 0 errors`）。
- **外部 API 阻塞**：在 `pipeline/input/小王子/小王子.txt` 实跑 `book_miner` 全书 LLM 抽取时，Google Gemini API 返回 **`HTTP 402 RESOURCE_EXHAUSTED`**（`Your prepayment credits are depleted`），暂阻塞全书抽取及下游 `orrery.attitude_judge`（同样调用 `gemini-4-hydrogen`）实测，待刷新额度或切换密钥后继续闭环。

## 验证结论
1. **质量与功能验证（全量单测 + 本地 MLX + 真机端到端实采与上游双轨盲评）**：
   - 全量单元测试：`uv run --no-sync python -m unittest discover -s Tests -v` → **`Ran 149 tests in 3.436s, OK`**（`0 errors, 0 failures, 0 skipped`，含 Apple MLX Metal / Torch 双后端回归及新增 10 项 `Tests/test_attitude_route1_v2_6.py`）；后续两项 prompt/lazy-export 精修复测 `uv run --no-sync python -m unittest Tests.test_attitude_route1_v2_6 -v` → **`10/10 OK in 0.046s`**（且 `python -m pipeline.miners.attitude.book_miner` 零 `RuntimeWarning`）。
   - 《小王子》全书实采 + `Qwen/Qwen3-8B`（`8.500 bpw` MLX）盲答实跑：`pipeline/output/LittlePrince_attitude_r1` 产出 **94 条**样本（`positive=65 / negative=17 / neutral_anchor=12`；`dialogue=43 / narrator_commentary=15 / inner_thought=13 / decisive_action=11 / neutral_daily=12`），**`quote_verified = 94/94`（100%）**，94/94 第一人称纯散文 `base_reply` 零空输出、零 `<think>` 泄漏，**`--strict` Linter `0 errors / 0 hard_warnings / 0 warnings`**。
   - 上游 `invoker ValueTree`（`hcL20 + ab7_relay3_L20`）建树与 `gemini-4-hydrogen --double-blind-swap` 双轨盲评（8 道未见现代世界观 OOD 困境）：
     - `L20` 零标签自动涌现 **8 个书魂簇**（含小王子+狐狸+飞行员旁白合流的“驯服与唯一性”分支、反数字功利、反账目算计、成人荒诞等）；
     - 纯客观 `D_off` 硬死区消融证实：移除书内 `sieved_neutral` 误压硬死区后，OOD 触发率由 `13.6%` 跃升至 **`100%`（`short_circuit=0.000, mean_eff_gate=0.534–0.546`）**，`tech_fpr=0.000`、`casual_fpr=0.000`、`rep4 <= 0.0078`，攻破基座失守的“虚妄权威”妥协硬骨头（妥协率 `0.250 -> 0.125`）；叠加 17 条原著 `negative` 靶子至 `-V_suppress` 将 `WMT21` 漂移减半（`1.0796 -> 1.0385`）且对基线立场胜率提升 **3×**（`3/2/3` vs `1/3/4`）。
2. **交付与知识沉淀**：
   - 新增模块：`pipeline/miners/attitude/{schema,d_off_bank,prompts,linter,book_miner}.py`、`Tests/test_attitude_route1_v2_6.py`；
   - 集成更新：`pipeline/miners/attitude/{base,__init__}.py`、`pipeline/runtime/bundle_io.py`、`pipeline/miners/soul_assembler.py`、`pipeline/forge.py`、`Tests/test_forge_v2_3.py`、`FORGING.md`；
   - 知识库沉淀：`kb/slot3_attitude_route1_dual_pole_data_layer_spec.md`（via `kb_record`），实测移交约束已同步附加至 `#028`；跨项目看板已建 `invoker #038`（来源 2 问卷）与 `invoker #039`（多角色解耦原研）。
   - 注：当前工作区改动尚未 commit/push，待用户验收确认后收口为 `completed` 并决定是否提交。
