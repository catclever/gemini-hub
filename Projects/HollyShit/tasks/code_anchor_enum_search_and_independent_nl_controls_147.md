---
id: code_anchor_enum_search_and_independent_nl_controls_147
title: code_anchor 防作弊对照审计：同预算枚举搜索、关键词规则基线与独立盲写测试集（0-CU）
status: completed
priority: high
tags:
- code_anchor
- baseline_controls
- anti_cheat
- mps_0cu
session: conversation://e2cdb31a-1179-401f-b07e-f937abdcb630
---

# code_anchor 防作弊对照审计：同预算枚举搜索、关键词规则基线与独立盲写测试集（0-CU）

## 任务目标与背景
补齐 code_anchor (#138-#145) 缺失的两项关键零参数防作弊对照（0-CU）：(1) 同预算暴力枚举搜索基线 B_EnumSearch（相同 4 槽 DSL、相同 12-16 次 Prompt I/O 执行预算，并绘制 Pass@1 vs eval_budget 曲线 [4,8,12,16,32,64,128]，分离“神经网络引导”与“纯靠验证器+搜索”）；(2) 手写零参数关键词规则基线 B_KeywordRule（封顶/cap->min 等）+ 独立子代理盲写（不接触训练模板）的 20 道全新中英双语测试题，排查 #076 同源出题与 #080 词袋捷径。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（单测单次执行复用 + 0-CU 三重防作弊对照实测）
- **单测与边界验证（复用 `dev` 实测）**：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests/test_code_anchor_controls_147.py -v` -> **`5/5 PASSED`** (`0.164s`, `0` errors)，验证 `B_EnumSearch` 零触碰评分集且严格守预算、`B_KeywordRule` 零参数确定性、`IND_01..IND_20` 沙盒净跑（含 `None == None` 修复）及 `model/`+`training/` 零反向引用。
- **全量对照实测（`seed=42`, `cpu`, `752.69s`, `#145` 复现误差 `+0.00pp`, 报告 `code_anchor/probes/results/controls_audit_147/controls_audit_report.{md,json}`）**：
  - **`Bench-Step3-64` (`L1Only-48`)**：`B_EnumSearch@16` **`46.88% (54.17%)`**（`B*=8` 即反超 `Arm_D`）| `B_KeywordRule_PromptFilter_ZH` **`68.75% (91.67%)`** | `Arm_D_ZH/EN` `31.25%/25.00% (41.67%/29.17%)`（`Arm_D_ZH - KW_PF_ZH = -37.50pp [-50.00, -25.00]`）。
  - **`Independent-Blind-20`（20 道盲写独立题，零重训直测）**：`B_EnumSearch@16` **`30.00%`**（`B*=4` 即反超）| `B_KeywordRule_Blind_ZH` **`25.00%`** | `Arm_D_ZH/EN` **`5.00% (1/20)`**（唯一命中 `IND_15` 为仅有的 2 道 AST 模板重合题之一，**18 道严格 AST 未见盲测题全军覆没 `0/18 = 0.00%`**）。
  - 同时检出 `10/20` 自然盲测题超出平铺单操作 4 槽语法（`multi_edit_string` `0/7` 可表达）与 `#144` `_rich_values_equal(None, None) -> False` 缺陷。
- **结论与环境流向**：已入库 `graveyard/grave_code_anchor_step3_enum_and_blind_controls_147.md`；新增 `code_anchor/probes/controls_audit_probe.py`、`code_anchor/probes/independent_step3_tasks.json`、`tests/test_code_anchor_controls_147.py`（未提交 Git，待用户拍板下一步路线）。

- **已推送远端**：Commit `467c5d5` (`5 files changed`, 已拦截排除 `heldout_multitype_l3_cartridge.pt`) -> `origin/main`（`5bbc755..467c5d5`）；另保留其他会话未提交的 `pure_mask_t2_causal_diagnosis_probe` 文件不动。
