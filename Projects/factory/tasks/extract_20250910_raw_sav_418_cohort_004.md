---
id: extract_20250910_raw_sav_418_cohort_004
title: 从 20250910 原始 SAV 独立筛选 418 人数据（不合并）
status: completed
priority: medium
tags:
- data-extraction
- spss
- 418-cohort
session: conversation://bec45e38-6959-4ac7-ab3d-507ae4562663
---

## 任务背景
从新放入的原始 SPSS 数据 `20250910处理过的数据2（已反向计分）.sav`（`1,055 × 334`, `gb18030`）中独立筛选出此前确定的 418 人子集（`第一次测量_后续最多出现一次_418人.csv`），严格不与其他数据合并，完整保留原始 334 列。

## 改动清单
- 新增独立提取脚本：`/Users/kael/workbench/factory/extract_20250910_418.py`
- 新增输出数据集：`/Users/kael/workbench/factory/20250910处理过的数据2（已反向计分）_418人.csv`（`418 × 334`, `utf-8-sig`）

## 验证结论
1. **质量验证**：运行 `/Users/kael/workbench/factory/.venv/bin/python /Users/kael/workbench/factory/extract_20250910_418.py` 及独立全矩阵核验脚本：
   - 原始 `.sav` 与 `202608/第一次数据分析-结果汇总.dat` 在 `Name`/`School`/`ID`/`Sex`/`Grade`/`Class` 六键上 `1,055/1,055` 逐行完全一致；
   - 输出表维度严格为 `418 × 334`，列名与列序与原始 `.sav` `100%` 一致（未合并或追加任何外部列）；
   - 行序与 `第一次测量_后续最多出现一次_418人.csv` 及 `0819过滤数据-执行功能+处理时间贫困+基本心理需要_418人.csv` `418/418` 逐行精确对齐；
   - 全矩阵 `418 × 334 = 139,612` 个单元格与原始 `.sav` 逐格核验 `0` 差异；年级分布 `{4: 35, 5: 15, 6: 24, 7: 111, 8: 161, 9: 72}`；关键总分列 `EF_Average` `415/418`（均 `2.0979`）、`TPS_Average` `358/418`（均 `3.8241`）、`BP_Mean` `285/418`（均 `3.0947`）；
   - SPSS CSV 安全校验：全表 `0` 个内嵌逗号或换行，全部 `419` 行物理逗号数均为 `333`。
2. **交付追踪**：会话 `bec45e38-6959-4ac7-ab3d-507ae4562663` 已于 `/Users/kael/workbench/factory`（非 Git 仓库）完成落盘，历史文件均保持原样未修改。
