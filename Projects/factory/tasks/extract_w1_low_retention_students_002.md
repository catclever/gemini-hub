---
id: extract_w1_low_retention_students_002
title: 提取第1次测量后续最多出现1次的418名学生数据
status: completed
priority: medium
tags:
- data-extraction
- wave1
- retention
session: 7f5a4052-02b0-4fc1-a219-d94172495992
---

## 任务目标
从第 1 次完整测量数据（`202608/第一次数据分析-结果汇总.dat`，1055 行 × 112 列）中，沿用 `merge_waves_2_to_5.py` Stage 1 + Stage 2 的身份对齐与安全缝合逻辑，筛选出「参与第 1 次测量且后续（T2~T5）最多只出现 1 次」的 418 名学生，标注出现波次并导出 SPSS/Excel 安全的 CSV。

## 交付产物
- 提取脚本：`/Users/kael/workbench/factory/extract_w1_low_retention.py`
- 数据输出：`/Users/kael/workbench/factory/第一次测量_后续最多出现一次_418人.csv`

## 验证结论
1. **质量与完整性验证**：
   - 执行 `/Users/kael/workbench/factory/.venv/bin/python /Users/kael/workbench/factory/extract_w1_low_retention.py` 及独立断言校验，输出维度严格为 **`(418, 116)`**（保留 T1 全部 112 个原始列 + 新增 `匹配后ID`、`参与测验批次(1至5次)`、`累计参与次数`、`是否毕业退测年级` 4 列）。
   - `参与测验批次(1至5次)` 频数精确分布：`1`=320、`1_2`=51、`1_4`=21、`1_3`=16、`1_5`=10（合计 418）。
   - `是否毕业退测年级` 频数：`是`=205（全部为 `1` 批次）、`否`=213。
   - 与主表 `合并2-5次完整版数据.csv`（维度仍为 `(1014, 228)` 未被修改）交叉一致性核验通过：`累计参与次数 == 2` 的 98 名学生 **98/98** 命中主表且去除 `1_` 后批次完全一致；`累计参与次数 == 1` 的 320 名学生在主表命中数为 **0**。
2. **SPSS 安全校验**：
   - 全表 0 个嵌入逗号/换行符，物理行数严格为 `419` 行，每行逗号数严格一致为 `115`。
