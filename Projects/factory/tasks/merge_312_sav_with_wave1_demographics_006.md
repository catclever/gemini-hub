---
id: merge_312_sav_with_wave1_demographics_006
title: 合并 312 人时间教养/BPN/EF 处理后 SAV 与第一次人口学变量
status: completed
priority: medium
tags:
- data-merge
- demographics
- spss
session: conversation://bec45e38-6959-4ac7-ab3d-507ae4562663
---

## 任务背景
将用户新放入的 312 人处理后数据 `第一次时间教养基本心理需要执行功能_1(2).sav`（`312 × 81`，已修正 10 例异常 Age 并新增 6 个计算变量 `EF/CTR/UCTR/TPunish/Aut/EF2`，移除了 `ID/Sex/Grade`）与 `第一次数据人口学变量.dat`（`1,055 × 25`）精确合并，输出 `312 × 106` 完整版（`GB18030` 编码）。

## 改动清单
- 新增合并脚本：`/Users/kael/workbench/factory/merge_312_with_demo1.py`
- 新增输出数据：`/Users/kael/workbench/factory/第一次时间教养基本心理需要执行功能_312人_合并第一次人口学.csv`（`312 × 106`, `gb18030`）

## 验证结论
1. **质量验证**：运行 `/Users/kael/workbench/factory/.venv/bin/python /Users/kael/workbench/factory/merge_312_with_demo1.py` 及独立全矩阵核验：
   - `20250910处理过的数据2（已反向计分）.sav` 与 `第一次数据人口学变量.dat` `1,055/1,055` 逐行精确对齐；新 `.sav` 与原 312 人表全部 74 题项 `312/312` 逐格一致；通过 74 题向量 + 原 312 谱系实现 `312/312` 唯一匹配，与原 312 表交叉校验 `ID`/`Gender==Sex`/`Grade` `100%` 吻合；
   - 输出表严格为 `312 × 106`（`6 基础标识列 + 原 81 列 + 19 个 A1_* 家庭/SES 人口学列`，0 重名列）；
   - 原 `.sav` 全部 81 列（`25,272` 单元格，含修正后 `Age [10, 18]` 与 6 个新增计算变量 `EF/CTR/UCTR/TPunish/Aut/EF2`）逐格 `0` 差异；全表 `33,072` 单元格 `0` 空值；19 个 `A1_*` 人口学列 `0` 空值、`0` 个 `999`（仅 `Class` 含 2 个 `999`）；
   - SPSS CSV 安全校验：`gb18030` 编码完整解码正常，全表 `0` 内嵌逗号/换行，全部 `313` 行物理逗号数均为 `105`。
2. **交付追踪**：会话 `bec45e38-6959-4ac7-ab3d-507ae4562663` 已于 `/Users/kael/workbench/factory`（非 Git 仓库）完成落盘，原 `.sav` 与 `.dat` 文件保持未修改。
