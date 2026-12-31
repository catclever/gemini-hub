---
id: code_anchor_step1_goal_conditioned_synthesis_141
title: code_anchor Step-1：L0 元数掩码、平衡执行接地与目标驱动端到端多步代码合成（0-CU）
status: completed
priority: high
tags:
- code_anchor
- step1_synthesis
- mps_0cu
- execution_pass_at_k
session: conversation://e2cdb31a-1179-401f-b07e-f937abdcb630
---

# code_anchor Step-1：L0 元数掩码、平衡执行接地与目标驱动端到端多步代码合成（0-CU）

## 任务目标与背景
code_anchor Step-1 本地 0-CU 端到端目标驱动多步代码合成与执行闭环：(1) 1A 零参 L0 算子元数掩码闭合真实代码 ~4% 跨槽语法错（Syntax 冲向 >=99%）；(2) 1B 扩充 36+ 正反操作数平衡训练模板消除 Suite-G2 VA01/VA05 反号（Exec Pass@1 冲向 >=+25pp）；(3) 1C 目标 I/O 规格条件化通用双脑（GatedDeltaNet + #135 K=4 独立模式锚点 + L0 元数掩码分槽吸附 + 非自回归左脑 + 5-shot 匿名 L3 卡带 fn_01..fn_24），盲推合成完整多行函数并以未见测试用例沙盒实跑 Execution Pass@1 / Pass@4 评分，报告内置完整生成代码原文对照。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（单测单次执行复用 + 0-CU Step-1 实测）
- **单测与回归验证（复用 `dev` 实测）**：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests/test_code_anchor_step0.py tests/test_code_anchor_step1.py -v` -> **`17/17 PASSED`** (`11/11` Step-0 + `6/6` Step-1, `0` failures/errors, `14.763s`)，验证全 `OP_VOCAB` L0 元数掩码 100% 合法性、零模板/零 I/O 重叠、0 次推理期沙盒调用守卫、`model/` 与 `training/` 零反向依赖及 MPS 安全规约。
- **0-CU Step-1 全量实测（`seed=42`, `cpu`, `912.0s`, 报告 `code_anchor/probes/results/step1_goal_synthesis_141/step1_report.{md,json}`）**：
  - **1A（L0 算子元数掩码，真实 `stdlib+HollyShit` 665 单拍 / 528 盲推拍）— `PASS`**：Raw NonAR-LB Syntax `95.49% -> 99.85%` (`+4.36pp`)、Scope `95.34% -> 99.70%` (`+4.36pp`)、4 步盲推 **`100.00% / 100.00%`**、相邻字符串假合法 `0.45% -> 0.00%`；Guarded 达 **`100.00% / 100.00%`**（触发率仅 `1.05% / 0.38%`）。
  - **1B（40 平衡+反号 `if` 孪生模板 -> 原封不动 `VA01..VA08`，160 对 `1.000` 字面重合，0 推理沙盒调用）— `PASS`**：`Arm 2B` Strict Pair-Both-Right **`76.25%`** (vs `2A` `0.00%`)，Exec Pass@1 **`80.62%`** (vs `2A` `51.56%`, **`+29.06pp [+21.56, +35.62]`**)，**6/8 未见模板达 `100.0%`**（`VA01` 与 `VA05` 均从 `0%` 升至 `100%`；残余 `VA03=0%`、`VA04=45%`）。
  - **1C-L1（纯 L1 2–5 行目标 I/O 多步盲推合成 -> 8 组未见测试输入）**：`Arm_Full_Step1` Function Syntax/Scope **`100.00% / 100.00%`**，**Exec Pass@1 `4.69%`**、**Pass@4 `10.94% [4.69, 18.75]`**（较 `AST-Only` `0.00% / 1.56%` 提升 `+9.38pp [+3.12, +17.19]`，零参 `B0` `0.00%`），成功盲推生成 5 行条件 clamp 与 4 行分支函数全过 8/8 未见用例。
  - **1C-L3Comp（全匿名 `fn_01..fn_24` 5-shot 热挂跨步组合 -> 8 组未见测试输入）**：Syntax/Scope **`100.00% / 100.00%`**；`NoL3` `0.00%`；`ASTOnly` Pass@1/4 **`6.25% / 6.25%`**；`Full` Pass@1/4 `3.12% / 4.69%`（重权重 `3.5 * exec_mse` 轻微干扰 L3 槽位对齐，且 2 跳嵌套 `l3_plus_l3` 仍 `0.0%`）；成功盲推生成 `t0 = fn_14(y, x); t1 = t0 - y; return t1` 与 4 行 `fn_10(x, y)` 组合并通过 8/8 未见用例。
- **交付与环境流向**：全部为新增文件（`code_anchor/l0_ast/arity_mask.py`、`code_anchor/trace_sandbox/balanced_g2_and_goal_tasks.py`、`code_anchor/probes/step1_goal_synthesis_probe.py`、`tests/test_code_anchor_step1.py`），零改动既有文件，待用户审阅验收。
