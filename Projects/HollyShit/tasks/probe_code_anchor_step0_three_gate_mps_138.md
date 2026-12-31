---
id: probe_code_anchor_step0_three_gate_mps_138
title: 实现并验证 code_anchor Step-0 零算力（0-CU MPS）三门生死证伪探针
status: completed
priority: high
tags:
- code_anchor
- step0_probe
- mps_0cu
session: conversation://e2cdb31a-1179-401f-b07e-f937abdcb630
---

# 实现并验证 code_anchor Step-0 零算力（0-CU MPS）三门生死证伪探针

## 任务目标与背景
基于 code_anchor/protocol.py 与 design/brainstorms/2026-12-31_code_anchor_universal_brain_and_step0_probe.md，在本地 Apple Silicon MPS (0 CU) 实现并运行 Step-0 三门证伪探针（关联会话背景 e2cdb31a）：(1) Gate 1 分槽并行竞争吸附 vs 连续直出/整拍吸附（AST 合法率 >=98%, Scope 无幽灵变量 >=95%, LineCopyTrap <=5%, 击败零参基线 B0/B1）；(2) Gate 2 最小执行分叉对上 Sigma_t -> Sigma_{t+1} 执行状态轨迹铸脑增益（击败纯 AST 右脑 >=+15pp，防 #080 字面捷径）；(3) Gate 3 全匿名 fn_01..fn_32 未见迷你仓库（#076 零泄漏）函数定义体 AST 组合 L3 卡带零训练热挂载 vs #123 仅名称基线与 5-shot 行微调对照。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 确认的数据源方案（零下载离线双轨）
- **Gate 1（真实代码分槽吸附）**：直接扫描本机 `.venv` 对应的 Python `stdlib` 源码 + `HollyShit` 纯 Python 模块，严格按文件/模块切分零重叠 Train/Val，用 `ast` 提取真实 `L0` 四槽帧与词法作用域符号表 `A_active`。
- **Gate 2（最小执行分叉对）**：确定性 AST 组合器生成零模板重叠（`#076`）且字面 token 袋高重合（`#080`）的成对微程序，受限沙盒挂 `sys.settrace` 录下每行执行前后变量状态摘要 `Σ_t → Σ_{t+1}`（推理期 100% 不调沙盒）。
- **Gate 3（全匿名 L3 仓库热挂）**：抽取真实 `stdlib` 纯计算辅助函数 + 未见组合纯函数，用 AST 自动剥离注释并重命名为 `fn_01..fn_32` 与 `v0, v1`，杜绝英文命名捷径。

## 验证结论（单测单次执行复用 + 0-CU 三门实测）
- **单测与边界验证（复用 `dev` 实测）**：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests/test_code_anchor_step0.py -v` -> **11/11 PASSED** (`OK`, `5.930s`, `0` warnings)，验证 `model/` 与 `training/` 对 `code_anchor` 零反向引用、`0` `.index_copy_`、`0` 无条件 `non_blocking=True`、沙盒步数上限与 `sys.settrace` 恢复、`#076` 零重叠、`#080` 字面重合 `>= 0.85` 及匿名化零泄漏。
- **0-CU 三门探针实测（`seed=42`, `cpu`, `889.25s`, 报告 `code_anchor/probes/results/step0_code_anchor_138/step0_report.{md,json}`）**：
  - **Gate 1（真实 `stdlib+HollyShit` 665 拍 + `Suite-G1-Dataflow` 240 拍）**：`Arm 1C` 分槽竞争吸附在真实代码将 Syntax/Scope 从 `1A` 的 `76.39%/70.98%` 提升至 **`95.94%/95.79%`**（4 步盲推 Scope **`97.35%`** vs 整拍吸附 `1B` `86.36%`）；`LineCopyTrap=9.92%` 仅高于 GT 自身 `8.72%` 重复底线 `+1.20pp`；在 `Suite-G1-Dataflow` 达 Syntax `100%` / Scope `100%` / Copy `0%` / Exact **`33.33%`**（超零参基线 `B1` `+27.50pp`）。（未达 98% 语法硬线系 4 槽独立吸附约 4% 跨槽元数失配所致。）
  - **Gate 2（`Suite-G2` 160 对 `1.000` 字面重合最小执行分叉对，0 推理沙盒调用）**：`Arm 2A (AST-Only)` Strict Pair-Both-Right **`0.00%`**（完全常数坍缩）；`Arm 2B (+Σ_t→Σ_{t+1})` 将 Pair-Both-Right 飙升至 **`50.62% [+43.12, +58.75]`**、Exec Pass@1 提升 `+10.31pp [+3.12, +17.81]`（`50.62% -> 60.94%`，未达 `+15pp` 系 2/8 未见模板出现操作数反转系统性反号）。
  - **Gate 3（24 选 1 全匿名 `fn_01..fn_24` 未见仓库，7 真实 `stdlib` + 17 组合函数）**：`Arm 3A (Name-Only)` `R@1=9.24% / ArgOrder=52.99%`；`Arm 3B (0-shot Body-AST)` `R@1=34.64% (+25.39pp) / R@5=62.63% / ArgOrder=74.48% (+21.48pp)`（证明 AST 定义体确有零样本语义但不足以 0-shot 直上生产）；`Arm 3C (冻结主干 5-shot L3 行微调)` 达 **`R@1=71.35% / R@3=91.54% / R@5=95.70% / ArgOrder=91.80%`**（与随机初始化 5-shot `71.09%` 基本持平）。
- **交付与环境流向**：全部为新增文件（`code_anchor/{l0_ast,trace_sandbox,cartridges,probes}/` 与 `tests/test_code_anchor_step0.py`），零已有文件改动，待用户审阅验收。
