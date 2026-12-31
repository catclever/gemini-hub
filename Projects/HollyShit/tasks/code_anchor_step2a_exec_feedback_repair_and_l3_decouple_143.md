---
id: code_anchor_step2a_exec_feedback_repair_and_l3_decouple_143
title: code_anchor Step-2A：Prompt-I/O 残差执行自修复闭环与 L3 损失解耦（0-CU）
status: in_review
priority: high
tags:
- code_anchor
- step2a_repair
- mps_0cu
session: conversation://e2cdb31a-1179-401f-b07e-f937abdcb630
---

# code_anchor Step-2A：Prompt-I/O 残差执行自修复闭环与 L3 损失解耦（0-CU）

## 任务目标与背景
元旦值班队列第 1 关（0-CU 离线，源自会话 e2cdb31a）：(1) 解耦/自适应降权 L3 卡带调用步上的 exec_mse 辅助损失，消除 #141 在 Bench-1C-L3Comp 上的梯度抢占（修复 4.69% vs ASTOnly 6.25% 倒挂）；(2) 构建测试期 Prompt-I/O 残差执行反馈自修复闭环（Execute-and-Repair Loop：严禁接触 8 组未见评分测试集，仅在题目自带的 4 组 Prompt I/O 上跑受限沙盒，将 4/4 全过候选早停选出，未满贯则将 (期望值, 实跑值/异常, 失败输入) 编码为残差帧喂回通用 GatedDeltaNet 右脑迭代修复 1~3 轮）；(3) 在 Bench-1C-L1 与 Bench-1C-L3Comp（含 #141 0% 的 2 跳嵌套匿名 l3_plus_l3）上实测 8 组未见测试集 Execution Pass@1 跃升并附完整修复前后代码对照。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 执行启动（Mac 本地三关值班第 1 关）
- 已派发 `Code-Anchor Step-2A Developer` 实现 L3 `exec_mse` 损失解耦与仅使用 4 组 Prompt I/O 的 `Execute-and-Repair`（`R=0..3`）残差反馈闭环，严禁触碰 8 组未见评分用例。

## 验证结论（单测单次执行复用 + 0-CU Step-2A 四臂实测）
- **单测与回归验证（复用 `dev` 实测）**：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests/test_code_anchor_step0.py tests/test_code_anchor_step1.py tests/test_code_anchor_step2a.py -v` -> **`23/23 PASSED`** (`11/11` Step-0 + `6/6` Step-1 + `6/6` Step-2A, `16.265s`, `0` errors)，验证 `synthesize_with_prompt_repair` 签名与运行期 `0` 次触碰 8 组未见评分用例、L3 `exec_mse` 子空间与梯度解耦（`<=0.05x`）、空洞分支奥卡姆惩罚及 `model/`+`training/` 零反向引用。
- **0-CU Step-2A 四臂对照实测（`seed=42`, `cpu`, `884.6s`, 报告 `code_anchor/probes/results/step2a_exec_repair_143/step2a_report.{md,json}`）**：
  - **`Bench-1C-L1`（64 道未见任务 -> 8 组未见测试输入）**：Syntax/Scope 全臂 `100.00%`；`Unseen_8of8_Exec_Pass@1` 由 `Arm_0` 盲推 `3.12%` -> `Arm_1` (`K=4` Prompt 筛选) `4.69%` -> `Arm_2` (1 轮残差修复) `14.06%` -> **`Arm_3` (3 轮残差修复) `25.00% [14.06, 35.94]`**（较 `Arm_0` 提升 **`+21.88pp [+12.50, +32.81]`**，为 `#141` Pass@1 的 **`5.33x`**、Oracle Pass@4 的 **`2.29x`**；Prompt 过拟合差仅 `+1.56pp`，`16/17` Prompt 满贯函数全过 8/8 未见测试）。
  - **`Bench-1C-L3Comp`（64 道未见匿名 `fn_01..fn_24` 5-shot 热挂组合 -> 8 组未见测试输入）**：L3 损失解耦后 `Arm_1` 即恢复 `#141` ASTOnly `6.25%` 水位（消除 `4.69%` 倒挂）；经残差自修复 `Arm_2` 升至 `9.38%`、**`Arm_3` 升至 `15.62% [7.81, 25.00]`**（较 `Arm_0` `+14.06pp`，为 `#141` `3.12%` 的 **`5.0x`**，**Prompt 过拟合差 `0.00pp`**，`10/10` 全部泛化通过 8/8 未见测试，其中 `l3_plus_l1` 达 `22.2%` 为 `#141` 的 8 倍，修复了 `#141` 失败样例 `L3VA_0001`；2 跳黑盒嵌套 `l3_plus_l3` 在 16 次预算内仍为 `0.0%`）。
- **交付与环境流向**：新增 `code_anchor/probes/{exec_repair_loop.py, step2a_repair_probe.py}` 与 `tests/test_code_anchor_step2a.py`，零改动既有文件。
