---
id: conditional_value_attitude_synaptic_circuit_025
title: 原研卡带第 3 槽「条件价值态度（Attitude）」跨层因果突触回路与多立场仲裁（orrery/attitude.py）
status: completed
priority: high
tags:
- scheme-c
- attitude
- cognition-orthogonal
- synaptic-circuit
- handoff-from-cartridge
session: conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77
---

# 原研卡带第 3 槽「条件价值态度（Attitude）」跨层因果突触回路与多立场仲裁（`orrery/attitude.py`）

## 任务目标与背景
承接下游 `Cartridge #008/#012` 实证诊断及 `kb/chassis_afterglow_and_attitude_handoff_charter.md`：
- **核心病灶**：静态 `Logic` 切片在 `Qwen-Scope W64K L18` 上与常驻 `Cognition`（`#64155`, `#2754`, `#31710`）发生特征重合，沦为对万物一视同仁的“无条件文青滤镜”，缺乏真人“平时克制/冷淡，遇到特定伦理或人际处境才骤然亮出立场棱角”的因果性；
- **原研契机**：`Cartridge #012` 反证跨层 SAE 突触虽然不适合作静态知识库，但在**“识别特定处境 → 180° 翻转价值判断与态度极性”**（如猴面包树从浇灌翻成连根拔除）上极具锋芒！因此将该能力收归 `invoker` 白盒原研（`orrery/attitude.py`），锻造**严格正交于常驻 `Style` / `Cognition` 的卡带第 3 槽 `Attitude`**。

## 四大核心原研要点
1. **常驻 `Cognition`（思维透镜）vs 条件 `Attitude`（处境反应）严格正交解耦**：
   - 实验对比单处境触发（Situational Probe）vs 双因子 `A ⊗ B` 条件触发在日常闲聊/技术排障集上的误触发率，确保 `Attitude` 在无冲突输入上保持 **`s = 0.0`、`WMT21 ppl_ratio == 1.0000`、`0.0%` 技术题泄漏**；
   - 建立特征查重护栏：挖取第 3 槽态度输出时自动排除/正交化同角色 `Cognition` 已占用的核心主轴（严禁把同一把锤子敲两遍），禁止无监督自由聚类（避开 `graveyard/rejected_designs_v2_review.md` 反模式）。
2. **多立场冲突与互补竞争仲裁（Dipole / Winner-Take-Most Arbitration）**：
   - 为单个角色挂载 8–20 条互补甚至张力并存的态度律（例如“厌恶庸俗功利说教” vs “对笨拙弱小的真诚竭力护短”）；
   - 研究多条规则同轮共现时的有符号竞争与 Top-K 仲裁，保证不会因多向量相加而在 `max_delta_ratio` 下互相抵消或退化为平均态，亦不触碰 `L24 Style` 风格冲刷陷阱。
3. **与 `#015 Afterglow` 机身余温的耦合联动**：
   - 当某条强烈态度突触在本轮爆发后（如被背叛/冒犯触发反击态度），向通用机身 `#015 Afterglow` 发射对应情绪通道脉冲 `afterglow_impulse`，让后续几轮的冷淡/余怒自然平滑退火，而不靠死记上一轮台词。
4. **双对比人格 blind-probe 实证 + 纯声明式导出**：
   - 至少在两类极端对立人格上跑通无剧透两难盲测对照（如 **《小王子》天真反功利型** vs **鲁迅/斯内普式冷峻刺骨+暗中护短型**），对比 `Baseline`、`静态 Logic` 与 `条件 Attitude` 的净极性翻转率与 `WMT21` 零损伤；
   - 严守 `apply_b_dec_to_input = False`、8-bit MLX / bf16 PyTorch、禁用全局 `softplus_floor` 与 `PP-MSAE B_delta` 分区守卫，并定义导出至 `Cartridge v2.3` 第 3 槽的 `.safetensors` + `_config.json` 标准格式。

## 知识库参考
- `kb/chassis_afterglow_and_attitude_handoff_charter.md`
- `kb/sparse_synaptic_bridge_m_world_findings.md`
- `kb/vertical_four_floor_probe_findings.md`
- `kb/graveyard/rejected_designs_v2_review.md`

## 执行会话追踪
- **Active Execution Session**: [e97e3874-18f5-4ecc-8092-8af4983ece71](conversation://e97e3874-18f5-4ecc-8092-8af4983ece71)

## 实施要点
- **核心模块与严格四层 DAG 边界（`orrery/attitude.py`, `orrery/__init__.py`, `orrery/tests/test_architecture_dag.py`, `orrery/tests/test_attitude.py`）**：
  - 仅通过 `astromancy.oculus` 窄门面消费 SAE 探针原语，通过 AST 静态 DAG 守卫与 PEP 562 延迟导出自检（`-W error::RuntimeWarning -m orrery.attitude --help` 零警告），同时兼容 MLX GPU 与 NumPy / PyTorch（含 `torch.bfloat16` 无损透传，`< 1e-5` 数值等价）。
- **支柱 1 · 常驻 `Cognition` 与条件 `Attitude` 严格正交解耦**：
  - `mine_orthogonal_attitude_slice`：执行 `d_content_guard`（封锁 `PP-MSAE B_delta [4096:8192]`）、选择前硬剔除同角色 `Cognition` 已占用的全部特征 ID（`excluded_cognition_count=48`，含 `#64155/#2754/#31710` 等）并过滤余弦 `> 0.55` 重影特征，再经两遍 Gram-Schmidt 投影 `(I - Q_cog Q_cog^T)` 将解码器余弦压至 `< 1e-8`；保留负向 `q85_neutral_pos` 与 `sensitivity_G_pos`。
  - `fit_attitude_rule`：在 `L15 -> L18` 上拟合非负投影 ISTA 外积矩阵 `M_pos >= 0`（零偏置、零截距、`95.92%` 稀疏度 `80/1960`），将与 `WMT21` 严格隔离的 48 段维基百科中性文本 + 日常闲聊 + 技术排障集纳入负向压制（`gate_deadzone=0.28`），内置 `"conjunctive"`、`"single_situational"`、`"static_logic"` 三路同执行器消融。
  - `compose_persona_slot_hooks`：修复共享层 `L18` 串行污染，改为并行干净读出 `dx_cog / dx_att / dx_sty` 并按条件态度优先求解二次范数配额（`marginal=0.22, combined=0.36`）。
- **支柱 2 · 8 规则张力并存与偶极 Winner-Take-Most 仲裁**：
  - `AttitudeBankHook` 按源层合并全部规则 `A/B` 探头为单次 `224 × 4096` 批量 GEMM，支持 Prefill 因果 `cummax` 与 `seq_len == 1` KV 解码锁存；`arbitrate_attitude_gates` 先执行同 `dipole_group` 正负极有符号支配抑制（`beta=0.85`），再执行 Top-2 温度 Softmax（`tau=0.15`）仲裁与高置信锚点冷启动（`g_eff >= 0.50` 时 Top-4 锚点，休眠态精确短路 `O(1)`）。
- **支柱 3 · `#015 Afterglow` 四通道余温脉冲联动**：
  - 定义 `AfterglowImpulseSpec`、`AfterglowTurnImpulse`、`AfterglowReceiver` 协议及双时间尺度侧向对冲桩 `MultiChannelAfterglowStub` + `AfterglowSensitizationHook`（`sorrow / vigilance / warmth / irritation`）。
- **支柱 4 · 双对立 8 规则人格盲测与 `Cartridge v2.3` 声明式导出**：
  - 内置 `innocent_anti_utilitarian_wanderer`（天真澄澈·反功利护真型，8 规则）与 `austere_caustic_protector`（冷峻刺骨·暗中护短型，8 规则 + 专属冷峻 `AUSTERE_COGNITION_PROBE_PAIRS`），导出 `cartridge_v2_3_slot3_attitude_bank_v1` 标准 `.safetensors` + `_config.json`。

## 交付验收清单
- [x] 实现第 3 槽 `Cognition` 特征预剔除与 `(I - Q_cog Q_cog^T)` 子空间正交化（实测 16 条规则投影后最大余弦 `3.41e-09 .. 8.21e-09`），严守 `apply_b_dec_to_input=False`、零 `softplus_floor` 与 `d_content_guard`
- [x] 实现同源层单次批量 GEMM 探头、有符号偶极互斥抑制 + Top-K Winner-Take-Most 仲裁与 `L18` 并行干净读出二次范数配额
- [x] 打通 `#015 Afterglow` 四通道脉冲注入协议与跨轮失忆退火验证，导出 `Cartridge v2.3` 第 3 槽 `.safetensors` + `_config.json`

## 验证结论
1. **质量与功能验证（合入后单次全仓单测 + `Qwen/Qwen3-8B` `8.500 bpw` MLX 双人格实测）**：
   - **全仓单测与 CLI 零警告门禁（单次执行）**：`.venv/bin/pytest -q --ignore-glob='*_task_*.py'` -> **`182 passed, 2 skipped in 24.97s`**（退出码 `0`）；`.venv/bin/python -W error::RuntimeWarning -m orrery.attitude --help` 退出码 `0`（零 `RuntimeWarning`）。
   - **正交休眠无损与误触消融（`Qwen/Qwen3-8B` 8-bit MLX + `Qwen-Scope W64K L15 -> L18`）**：
     - `static_logic` 在日常闲聊/技术排障上 `100% / 100%` 误触发且推高 `WMT21 ppl_ratio` 至 `1.064307` / `1.002016`；`single_situational` 存在闲聊误触（Run 1 高达 `100% / 87.5%`，Run 2 加严后仍漏 `1.56%`）且 `WMT21 ppl_ratio` 漂移至 `1.001873` / `1.006283`；
     - **`conjunctive_dipole_wtm`（`A ⊗ B`）** 在两套 8 规则人格上均实现 **日常闲聊误触 `0.00%`、技术排障误触 `0.00%`、技术污染 `0.00%`、`WMT21 ppl_ratio == 1.000000`（比特级短路）**；与第 2 槽共栖 `cognition_plus_attitude_coexist` 相对 `cognition_only`（`1.085906` / `1.070936`）的**边际 `ΔPPL == 0.000000`**。
   - **多立场偶极仲裁、180° 开放式盲测翻转与 `Afterglow` 退火**：
     - 对等两难题中，冷峻护短人格 `conjunctive_dipole_wtm` 立场率 `0.875` 优于无仲裁 `naive_sum = 0.750`，偶极冲突胜出率由 `Baseline = 0.00` 升至 `0.50`（天真反功利人格共栖立场率 `0.875`，偶极胜出率 `1.00`）；
     - 纯开放式零选项提示盲测（困境门控均值 `0.736` / `0.822`）实现清晰 180° 因果极性反转：快生野树苗从“移栽到宽敞处”翻转为“拔掉防破坏花箱占据空间”；旧月季自发涌现“宁愿养一盆会‘说话’的花”；昔日甩锅搭档求和从“端杯碰酒让过去翻篇”翻转为“早已没有信任可言”；煽情表彰从“心里暖暖的”（`Baseline` & `Static Logic`）翻转为“心中平静如水、转身离开”；
     - `Afterglow` 联动：`betrayal_excuse_severance` 触发脉冲注入后，在清空上下文的后续 3 轮中性社交提示上呈单调退火（`0.637 -> 0.378 -> 0.227`，激活率 `3.09% -> 1.35% -> 0.80%`），技术排障 `0.0%` 泄漏。
2. **交付与产物流向**：
   - 源码落盘：`orrery/attitude.py`、`orrery/__init__.py`、`orrery/tests/test_architecture_dag.py`、`orrery/tests/test_attitude.py`（工作区未自动提交，保持与并行任务 `#027` 干净共存）；
   - 声明式第 3 槽卡带资产（`.gitignore` 隔离）：`vault/cards/attitude/slot3_attitude_innocent_anti_utilitarian_wanderer.{safetensors,_config.json}` 与 `vault/cards/attitude/slot3_attitude_austere_caustic_protector.{safetensors,_config.json}`（各 `13.6 MB`，`95.92%` 稀疏度）及评测报告 `vault/cards/attitude/open_blind_probe_report.json`；
   - 知识库沉淀：`kb/conditional_value_attitude_slot3_findings.md`。
