---
id: code_anchor_step3_nl_spec_plus_io_universal_brain_bridge_145
title: code_anchor Step-3：自然语言意图帧 + Prompt I/O 双模态合流驱动通用双脑代码合成（0-CU）
status: completed
priority: high
tags:
- code_anchor
- step3_dual_modality
- universal_brain
- mps_0cu
session: conversation://e2cdb31a-1179-401f-b07e-f937abdcb630
---

# code_anchor Step-3：自然语言意图帧 + Prompt I/O 双模态合流驱动通用双脑代码合成（0-CU）

## 任务目标与背景
元旦值班队列第 3 关（0-CU 离线，源自会话 e2cdb31a，依赖 Step-2B）：在保持 model/ 100% 模态无关通用内核不变的前提下，将简短中英自然语言意图四槽帧与 2~4 组 Prompt I/O 示例共同编码进 UniversalAnchorSpec (4x256-D) 作为联合 Goal，消解纯数字 I/O 多解歧义（如 #141 L1_0077），配合 Prompt-I/O 残差自修复闭环与挂载的匿名 L3 仓库卡带生成多行 Python 函数；严格对照 IO-Only vs NL-Only vs NL+IO+Repair 三臂在 8 组未见测试输入上的 Execution Pass@1 跃升，输出假期三关总评报告与完整生成代码展示。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 执行启动（Mac 本地三关值班第 3 关 · 压轴合流）
- `#144` Step-2B 已完成（`29/29` 单测通过，真实语料无损四槽覆盖 `1.45x`，`RepoCartridgeScanner` `0.128s` 挂载 24 个匿名多类型函数达 `93.75% R@1 / 100% R@3 / 100% ArgOrder`，多类型合成+自修复未见 8 例 `Pass@1` 达 `37.50%`，`for` 循环 `50.0%`）。现自动接力启动压轴第 3 关 `#145` Step-3：中英双语自然语言四槽意图帧 + Prompt I/O 双模态联合驱动通用双脑代码合成。

## 验证结论（单测单次执行复用 + 0-CU Step-3 七臂实测）
- **五套全量单测与回归验证（复用 `dev` 实测）**：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests/test_code_anchor_step0.py tests/test_code_anchor_step1.py tests/test_code_anchor_step2a.py tests/test_code_anchor_step2b.py tests/test_code_anchor_step3.py -v` -> **`34/34 PASSED`** (`42.235s`, `0` errors)，验证 `UniversalAnchorSpec (4x256-D)` 跨模态单位球面契约、跨语言 `ZH <-> EN` 对齐、零 AST/I-O 重叠、0 次触碰 8 组未见评分用例及 `model/`+`training/` 零反向引用。
- **0-CU Step-3 双模态七臂实测（`seed=42`, `cpu`, `654.13s`, 报告 `code_anchor/probes/results/step3_dual_modality_145/step3_report.{md,json}`）**：
  - **跨语言四槽命题不变性（64 道未见改写任务）**：`ZH <-> EN` 四槽余弦 `0.7611`（打乱基线 `0.4883`），64 选 1 跨语言检索 **`ZH->EN R@1=59.38% (R@5=82.81%)` / `EN->ZH R@1=60.94%`**（随机的 38 倍），端到端合成一致性 `84.38%`（`ZH 31.25%` vs `EN 25.00%`，95% CI 跨零）。
  - **七臂未见 8 例沙盒 `Execution Pass@1`**：`B0_LexicalNearestTrain` `4.69%` | `Arm_A_IO_Only_Blind` `1.56%` | `Arm_B_IO_Only_RepairR3` `12.50%` | `Arm_C_NL_Only_Blind (ZH/EN)` `17.19% / 9.38%` | **`Arm_D_NL_Plus_IO_RepairR3 (ZH/EN)` `31.25% [20.31%, 42.19%]` / `25.00% [15.62%, 35.94%]`**（较 `IO-Only Repair` 提升 **`+18.75pp [+7.81pp, +31.25pp]` [`2.5x`]** / `+12.50pp` [`2.0x`]，较词袋检索 `B0` `+26.56pp`；Syntax/Scope 全满 `100.00%`）。
  - **分族突破**：在欠定小样本分支 `ambig_numeric_branch` 上将 `IO-Only Repair` 的 **`0.0%`**（56.2% Prompt 全部过拟合崩盘）直接拉升至 **`31.2% (ZH) / 25.0% (EN)`**；在 `#144` 卡壳的多步字符串编辑 `multi_edit_string` 上由 `6.2%` 拉升至 **`43.8% (ZH)`**（成功解出 `x.strip().lower().replace(' ', '_')`）；在 `list_loop_and_dict` 上达 **`50.0% (ZH) / 43.8% (EN)`**；无符号名提示的 `anon_l3_composition` `Arm_D_EN` 升至 `12.5%`（vs `IO-Repair 6.2%`）。
- **交付与环境流向**：新增 `code_anchor/probes/{nl_io_universal_bridge.py, step3_dual_modality_probe.py}` 与 `tests/test_code_anchor_step3.py`，零改动既有文件。
