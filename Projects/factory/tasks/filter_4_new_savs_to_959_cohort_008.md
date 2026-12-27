---
id: filter_4_new_savs_to_959_cohort_008
title: 将四份新单波次反向计分 SAV 精准筛选至 959 人纵向被试集
status: completed
priority: medium
tags:
- data-filtering
- longitudinal
- spss
session: conversation://bec45e38-6959-4ac7-ab3d-507ae4562663
---

## 任务背景
将用户新放入的四份已反向计分 SPSS `.sav` 单波次数据（第 2–5 次）按 `合并2-5次完整版数据_排除55人_959人.csv` 的 959 名被试集合精准筛选，复用 `merge_waves_2_to_5.py` 的完整身份纠偏谱系（假 ID 置空、缺失 ID 追回、学号笔误安全缝合、真重名保护及人工修正规则），避免单波次错名/错号导致漏留或误留。

## 改动清单
- 新增筛选脚本：`/Users/kael/workbench/factory/filter_4_new_savs_to_959.py`
- 新增四份 `GB18030` 编码输出（原 `.sav` 全部保留未改，保留原始列并在表尾追加 `匹配后ID`、`主表姓名`、`参与测验批次(2至5次)` 三列便于核对与跨波合并）：
  - `/Users/kael/workbench/factory/第二次数据分析-已反向(非线性转换)_959人版_772人.csv`（`772 × 248`）
  - `/Users/kael/workbench/factory/第三次数据分析-反向计分_959人版_768人.csv`（`768 × 226`）
  - `/Users/kael/workbench/factory/第四次数据分析-已反向_959人版_682人.csv`（`682 × 254`）
  - `/Users/kael/workbench/factory/第五次数据分析-已反向_959人版_462人.csv`（`462 × 219`）

## 验证结论
1. **质量验证**：运行 `/Users/kael/workbench/factory/.venv/bin/python /Users/kael/workbench/factory/filter_4_new_savs_to_959.py` 及独立逐格回溯核验：
   - `w2/w3/w4` 原始 `.sav` 与对应 `.dat` 在 `ID/Name/School/Gender/Grade/Class` 六键上 `100%` 逐行精确对齐；`w5` 原始 `.sav`（690 行）中有效 `dat5`（463 行，经 `Q7_Row5` 注意力题筛选）为 `463/463` 有序子序列；
   - 四份输出与 `959` 主表各波次 `匹配后ID` 集合 `100%` 精确相等：`w2=772`（纠偏 ID `61`）、`w3=768`（纠偏 ID `17`）、`w4=682`（纠偏 ID `31`）、`w5=462`（纠偏 ID `42`）；
   - 四份输出全部原始列共计 `631,378` 个单元格与原始 `.sav` 逐格核验 **`0` 差异**（途中独立校验器捕获并修复了 `filtered["ID"]` 重置索引后未对齐的 bug，复验 0 差异）；
   - SPSS CSV 安全校验：全部为 `gb18030` 编码，`0` 内嵌逗号/换行，物理行数与逗号数完全一致（`w2`: 773×247、`w3`: 769×225、`w4`: 683×253、`w5`: 463×218）。
   - 另已检出 `第五次数据分析-已反向.sav` 较 `dat5` 多出的 `227` 行（其中 `187` 行未过 `Q7_Row5` 注意力检验、`40` 行通过），内含 `143` 行 `959` 表精确 ID（`139` 未进 `dat5` + `4` 重复提交），待向用户说明确认是否需要额外保留版。
2. **交付追踪**：会话 `bec45e38-6959-4ac7-ab3d-507ae4562663` 已于 `/Users/kael/workbench/factory`（非 Git 仓库）完成落盘。
