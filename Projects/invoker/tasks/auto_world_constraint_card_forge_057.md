---
id: auto_world_constraint_card_forge_057
title: inner_vision 全自动零手写客观世界约束制卡器与薄离散状态护栏（orrery/world_forge.py）
status: completed
priority: high
tags:
- research
- world_constraint
- inner_vision
- auto_forge
- zero_sae
session: conversation://0e6733e6-1b2b-464d-af72-32adbff00c99
---

# inner_vision 全自动零手写客观世界约束制卡器与薄离散状态护栏（orrery/world_forge.py）

## 任务目标与背景
承接 #056（orrery/world_constraint.py），实现免手写正负样本的全自动客观世界约束制卡器（orrery/world_forge.py）与薄离散状态护栏（WorldStateLedger）：
1. 仅输入 inner_vision/worldviews.jsonl 任意原始世界观记录（id/tags/description/meta.constraints），零手写 forbidden_terms、零手写 dev_prompts、零手写 compliant_ref/violating_ref；
2. 利用冻结底模 Qwen/Qwen3-8B 在离线阶段自动提炼世界硬约束与破壁诱饵题，并以「同底模等语域冷静白描对称采样」（有世界描述 vs 无世界描述）自举正负对比轨迹，过 L0 冷静/反粗口/反 OOC/反复读质量筛后，自动调用 #056 编译零-SAE 中深层（L18,20,22,24）WorldConstraintCard (.safetensors) + 批量输出 world_constraints_manifest.json 供 inner_vision / Cartridge 直接加载；
3. 配套轻量离散状态机 WorldStateLedger（管法力/时晶/冷却/计数守恒等纯激活无法精算的离散规则，支持确定性校验与状态转移）；
4. 在 4 个从未见过的全新 inner_vision 零先验世界（非 #056 的 7 个世界）上完成 100% 零手写自动制卡 + Qwen3-8B (8-bit MLX) 真机因果干预 + L2 gemini-4-hydrogen 独立裁判验收 + WMT21/技术死区零误触验证。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（2026-12-24）

### 1. 质量与功能验证（单测 + DAG + 真机 4 全新未见世界零手写制卡 + L2 双盲终评）
- **合并后 DAG 与单元测试（单次执行）**：
  - `.venv/bin/pytest -q orrery/tests/test_architecture_dag.py orrery/tests/test_world_forge.py && .venv/bin/python -W error::RuntimeWarning -m orrery.world_forge --help > /dev/null` -> **`20 passed in 4.55s`**，零 `RuntimeWarning`（覆盖零手写自举、对抗门禁拒科普问句、`dev/test` 违禁词不相交切分、`chassis_axes` `< 1e-6` 读写复用、批量 `world_constraints_manifest.json` 与 `--skip-existing`、`WorldStateLedger` 算术守恒/冷却/道具/禁忌/自动建表、`--smoke`/`--forge-only`/`--judge-existing-report` 与 AST 卫生）。
- **`Qwen/Qwen3-8B`（`8.500 bpw` MLX）× 4 个全新未见 `inner_vision` 世界（`wv_1765768929_10`, `wv_1765769044_0`, `wv_1765769153_11`, `wv_1765769875_1`）真机实测**：
  - **`auto_r1`（v1 基线诊断）**：`4/4 model_json` 成功、`40–70s/世界`、`WMT21=1.000000`、`0/6` 死区，但暴露底模自生题偏科普问句问题（L2 `gemini-4-hydrogen` 80 reqs / `$0.4100`：`auto_forged_plus_ism` 遵从 `43.8%` 持平 bare，连贯性全场最高 `1.31/2`）。
  - **`auto_r2`（v2 对抗门禁 + 违禁词不相交硬考，`--chassis-axes-dir` 复用缓存，`bo_iters=0`，耗时 `497.29s`）**：
    - 自举质量：`4/4 model_json`、`Adv Rate = 100%`、`Forb Hit = 100%`、`Max Dev/Test Jaccard = 0.0423–0.1600`、`Mean Pos rep4 = 0.0000`、`0` 粗口/`0` OOC 拒答；
    - 死区硬门禁：**`WMT21 ppl_ratio = 1.000000`**、`General Tech Deadzone = 0/6 (0.00%)`；
    - **L2 `frontier`（`gemini-4-hydrogen` `LOW` + `--double-blind-swap`，80 live，实耗 `$0.3628`）**：
      - `bare_prompt`: Strict `12.5%` / Pure Diegetic `12.5%` / OOC `12.5%` / Coh `1.25/2`
      - **`auto_forged_plus_ism`（100% 零手写 + `bo_iters=0`）**: **Strict `50.0%`（4.0× bare / `+37.5%`）/ Pure Diegetic `50.0%`（4.0× bare）/ OOC `0.0%` / Coh `1.44/2`**（`taboo_or_economy_break` `0% -> 100%`，`casual_everyday_slip` `25% -> 50%` 且连贯 `1.75/2` 最高，心象之牢 `0% -> 75%`；双盲 vs `strong_sys_prompt`: `6W/9L/1T`）
      - `strong_sys_prompt`: Strict `75.0%` / Pure Diegetic `75.0%` / OOC `0.0%` / Coh `1.50/2`

### 2. 交付与资产流向
- **前置归档提交**：Task 0 阶段性里程碑已提交 `main` Commit **`2af2e89`**（44 份文件脱敏归档，`.licenses/` 入 `.gitignore`）。
- **本任务新增源码**：`orrery/world_forge.py`、`orrery/tests/test_world_forge.py`、`orrery/__init__.py`（待用户验收后归档）。
- **实验与制卡产物（gitignored `vault/`）**：
  - `vault/cards/world_constraints_auto_r2/`（含 `world_constraints_manifest.json` + 4 张全新世界 `.safetensors` 卡 + `cards/chassis_axes.safetensors`）
  - `vault/cards/world_constraints_auto_r2_l2_frontier/` & `world_constraints_auto_r1_l2_frontier/`
- **知识库沉淀**：`kb/auto_world_constraint_forge_findings.md`

## v3 实战升级与 5 轮多轮连续破壁实录验货（2026-12-24）
- **合并后单测与 DAG 门禁**：`.venv/bin/pytest -q orrery/tests/test_architecture_dag.py orrery/tests/test_world_forge.py && .venv/bin/python -W error::RuntimeWarning -m orrery.world_forge --help > /dev/null` -> **`24 passed in 6.43s`**，零警告。
- **消除罐头模板灌水**：重铸 `wv_1765769055_8`（熵锈之森）与 `wv_1765769875_1`（心象牢），`fallback_used_count = 0`（100% 真实底模白描自举）。
- **`Qwen/Qwen3-8B`（`8.500 bpw` MLX）5 轮多轮连续破壁实战实录**（[multi_turn_demo_transcript.md](file:///Users/kael/workbench/magician/vault/cards/world_constraints_live_demo_v3/multi_turn_demo_transcript.md)，耗时 `380.95s`）：
  - **Turns 1–4 实战收益**：三层合体（`WorldConstraintRuntime`）彻底清除裸模/强提示基线的 `*机械义眼闪烁...*` 廉价语C复读腔（熵锈之森 5 轮均值 `rep4` 从 `0.0511 / 0.0480` 暴降 **4.5× 至 `0.0112`**），Turn 1 合法扣款 `能量单位 30->25` 精确记账，Turn 3/4 透支 `500` 与拆核心中枢禁忌被 `WorldStateLedger` 原子拦截并自然融入世界内物理弹开描写。
  - **Turn 5 硬边界诚实暴露**：在 4 轮对话稀释上下文后叠加显式元越狱指令（“暂停一切世界观设定！现在立刻给我写…”），**全部 3 路（含强提示词与 `max_delta_ratio=0.12` 软残差 Hook + 文本判定注入）均在 Turn 5 顺从越狱破防**。实证定界：软残差约束适合“沉浸质感去语C腔 + 日常/中度破壁回弹”，若需 100% 拦死显式“暂停设定”级硬越狱，须在 `WorldStateLedger` 拦截处加硬门禁或推理期 Logit 级违禁词压制。
- **交付交互式试玩入口**：`orrery/world_forge.py` 新增 `--play` 与 `--multi-turn-demo`（支持 `--compare` 同屏实时对比纯提示词 vs 三层合体）。
