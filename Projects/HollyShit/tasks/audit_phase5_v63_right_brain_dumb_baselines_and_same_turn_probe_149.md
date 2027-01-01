---
id: audit_phase5_v63_right_brain_dumb_baselines_and_same_turn_probe_149
title: Phase 5 v6.3 右脑笨基线审计与同轮难负例隐状态探针（纯 CPU 0-CU）
status: completed
priority: high
tags:
- phase5_right_brain
- baseline_audit
- anti_cheat
- cpu_0cu
session: conversation://e2cdb31a-1179-401f-b07e-f937abdcb630
---

# Phase 5 v6.3 右脑笨基线审计与同轮难负例隐状态探针（纯 CPU 0-CU）

## 任务目标与背景
对冻结的 Phase 5 v6.3 右脑（及 #135/#136 Arm 1 流形吸附读出）执行与 #147 对等的 0-CU 纯 CPU 笨基线审计与同轮难负例隐状态探针（零 MPS 抢占、不碰 #146/#148 左脑文件）：(1) Module A 在 #135 现成缓存（Val micro 2,674 / macro 1,011 + 16 条 Val Prompt）上对比 v6.3/Arm1 与零学习基线 B0（均值）、B1（按问题/前拍相似度从 Train 库检索下一句）、B2（直接复读问题/上一拍）、B3（同轮上限），评测 wht_cos、正交创新余弦、实体/数字召回、SemR@1 与复读陷阱；(2) Module B 在去除话题线索的同轮对话难负例（含 #080 相似度审计）上，对比线性/MLP h_t 探针 vs 仅用 u_prev+u_ctx 探针 vs Arm1 预测读出，精准定性瓶颈在右脑训练目标、读出层还是跨度指针。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（单测单次执行复用 + 0-CU 纯 CPU 右脑审计实测）
- **单测与防撞边界验证（复用 `dev` 实测）**：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests/test_right_brain_dumb_baseline_audit_149.py -v` -> **`6/6 PASSED`** (`1.180s`, `0` errors)，验证 `orth_cos` 严格零值、Train/Val 零轮次重叠、`#080` 难子集 `Ctrl_PrevOnly == 0.0%`、中英实体/数字提取、纯 CPU 零 MPS 调度及零改动既有文件。
- **纯 CPU 全量审计实测（`140.7s`, `0 CU`, `device=cpu`, 报告 `experiments/phase5_v6_reasoning/results/right_brain_baseline_audit_149/audit_report.{md,json}`）**：
  - **判决**：**`VERDICT_READOUT_BOTTLENECK`**（叠加显式 Prompt 跨度指针缺口）。
  - **Module A（零学习笨基线对照）**：无泄露 Val Macro (`1,011` 句) 上 `Arm1_Snap1NN` 虽显著高于 `B1c_DirectPrompt_1NN`（`wht 0.360 vs 0.307`, `orth 0.244 vs 0.115`），但连续质心仅微赢零学习 `B1a_Top8Centroid` (`0.431 vs 0.402`)，且文本级 `AnsEntRec`/`AnsNumRec` (`21.3%/44.0%`) 落后于直接复读问题 `B2a_CopyPrompt` (`30.1%/55.5%`)；闭环 `#136 C2a` 的 `AnsEntRec` 从 TF `15.4%` 暴跌至 `4.1%`（退化到笨基线 `B1a 4.1%` 并命中同一部错电影《黑豹》）。
  - **Module B（去话题 + 去步序位置混淆的同轮难负例 `h_t` 探针）**：在 100% 无 `u_macro` 泄露的两个切面上，仅用冻结 `v6.3 h_t` 的线性/MLP 探针在 Macro 达 **`78.1%`（Hard80 `82.0%`）**、在 Same-Sentence Micro 达 **`76.1%`（Hard80 `74.9%`）**，显著超越最严非 `h_t` 对照 `Ctrl_PrevCtx_Plus_StepPos`（**`+13.9pp*` / `+22.1pp*`**）；而作用在同一 `h_t` 上的 `#135 Arm1_Pred_Top1` 骤降至 **`47.2%`（Hard80 `44.6%`）** 与 **`54.3%`（Hard80 `45.5%`）**——**连续流 + 弱 Top-1 打分器单步凭空丢掉 `-29.3pp` 至 `-37.5pp` 真实信息**（同时 `Arm1_Pred_OracleBo4` 达 `87.6% / 86.1%`）。
- **交付与环境流向**：新增 `experiments/phase5_v6_reasoning/right_brain_dumb_baseline_audit_probe.py`、`tests/test_right_brain_dumb_baseline_audit_149.py` 与报告目录，零触碰 `#146/#148` 与 `model/`/`training/`，未提交 Git，待用户审阅验收。

- **已推送远端**：Commit `44d5667` (`4 files changed`) -> `origin/main`（`467c5d5..44d5667`），未触碰 `#148` 与 `.pt` 权重文件。
