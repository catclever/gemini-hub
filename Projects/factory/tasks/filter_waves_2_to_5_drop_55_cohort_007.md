---
id: filter_waves_2_to_5_drop_55_cohort_007
title: 从 2~5 次纵向主表（1,014 人）按指定班级波次排除 55 人（剩 959 人）
status: completed
priority: medium
tags:
- data-cleaning
- longitudinal
- spss
session: conversation://bec45e38-6959-4ac7-ab3d-507ae4562663
---

## 任务背景
从 `合并2-5次完整版数据.csv`（`1,014 × 228`）中按用户指定的班级×波次单次参与名单精准剔除 55 名唯一被试（用户所述第1次对应波次 `2`、第3次对应波次 `4`；清单中“第一次 8人（八5班）”与“第1次 8人 校2八5班”实为同一批 8 人，已去重处理），输出 `959 × 228` 过滤版主表及 55 人剔除明细。

## 改动清单
- 新增过滤脚本：`/Users/kael/workbench/factory/filter_waves_2_to_5_drop_55.py`
- 新增输出主表：`/Users/kael/workbench/factory/合并2-5次完整版数据_排除55人_959人.csv`（`959 × 228`, `gb18030`）
- 新增剔除明细：`/Users/kael/workbench/factory/合并2-5次_排除55人明细.csv`（`55 × 11`, `gb18030`）

## 验证结论
1. **质量验证**：运行 `/Users/kael/workbench/factory/.venv/bin/python /Users/kael/workbench/factory/filter_waves_2_to_5_drop_55.py` 及独立核验脚本：
   - 原 `合并2-5次完整版数据.csv` SHA-256 校验未改动；
   - 9 条规则精确命中 `5+6+5+6+8+5+8+6+6 = 55` 名唯一被试（无重复、无越界），校1无 `8年级5班`，校2无 `5年级2班` 或 `9年级4班`；
   - 保留表 `959 × 228` 共 `218,652` 个单元格与原表 `100%` 逐格一致，且 `kept_ids ∩ excl_ids = ∅`、`kept_ids ∪ excl_ids = orig_ids`；
   - 剔除后波次数分布：4次 `276`、3次 `328`、2次 `241`、1次 `114`（其中仅 `2`: `42`、`3`: `28`、`4`: `28`、`5`: `16`）；
   - SPSS CSV 安全校验：两份输出均为 `gb18030`、`0` 内嵌逗号/换行；主表 `960` 行每行严格 `227` 个逗号，明细表 `56` 行每行严格 `10` 个逗号。
2. **交付追踪**：会话 `bec45e38-6959-4ac7-ab3d-507ae4562663` 已于 `/Users/kael/workbench/factory`（非 Git 仓库）完成落盘。
