---
id: phase_5_v6_评测门禁修复gate2a_重设_改写门_基线行_多种子置信区间与左脑容忍度探针_107
title: Phase 5 v6 评测门禁修复（Gate2A 重设 / 改写门 / 基线行 / 多种子置信区间）与左脑容忍度探针
status: in_review
priority: medium
tags: []
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 5 v6 评测门禁修复（Gate2A 重设 / 改写门 / 基线行 / 多种子置信区间）与左脑容忍度探针

## 任务目标与背景
按 #105 复盘（`kb/phase5_v6_gate_validity_zero_param_baselines_105.md`）执行两项不改模型的工作：

**第 0 步：修复评测（只改 `evals/verify_phase5_v6_reasoning_ablation.py` 与对应测试）**
1. 重设 Gate 2A：答案不含路径实体，干扰项与目标只差终端状态；B0 copy-best-fact 应降至随机水平。
2. 新增“改写答案”门禁（答案不是 prompt 原句）。
3. 每张记分板加 B0/B1/B2 零参数基线行；支持多种子（默认 3）并报 bootstrap 95% 置信区间；闭环样本默认 >=32；定胜规则不再依赖闭环小样本，置信区间重叠时判平局。

**方案 A：左脑容忍度探针（scratch 脚本，不入库）**
- Gate 1 未见验证集答案逐拍输入 `#098`；候选池三档（只含正确子句 / 整个 prompt / 空）× 扰动（alpha = 1.0/0.85/0.8/0.7/0.6，随机切向 vs 朝模板均值方向），统计实体命中、数值命中、整句精确与干扰泄漏。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（双轨实证）
- **合并后规范单元测试（单次执行）**：`.venv/bin/python -m unittest -v tests/test_phase5_v6_reasoning_deltanet.py` → `Ran 9 tests in 6.915s — OK` (`9/9 PASS`)，涵盖新 Gate 2A 无路径实体契约、Gate 5 改写门契约、B0/B1/B2 零参数基线、多种子 bootstrap 95% CI 与重叠判 `tie` 规则。
- **真实 P1 v3 编码器零参数基线验收（`n_val=240`, `data_seed=42`, `48` 条/家族）**：
  - `gate2a_multi_hop`：B0 降至 **`58.3%` (wht) / `60.4%` (raw)**（旧版 `98.3%`，达标 `<=65%`），B1 `66.7% / 70.8%`，B2 `43.8% / 39.6%`。
  - `gate5_paraphrase`：B0 `cos_wht = 0.651` / `cos_raw = 0.789`（对比 Gate 1 B0 `0.944 / 0.967`）。
- **方案 A 左脑容忍度探针（MPS, `n=60`, `27` 组配置，`13m58s`）**：
  - `correct_only` + `alpha=1.00 (clean)`：`entity=33.3%` (`ent_chr=92.1%`), `value=93.3%`, `exact=15.0%`, `leak=0.0%`。
  - `correct_only` + `alpha=0.85 (tmpl)`：`entity=5.0%`, `value=3.3%`, `exact=0.0%`；`alpha<=0.80 (tmpl)` 数值命中归 `0.0%`（而随机切向 `iso` 在 `0.85` 仍有 `56.7%`、`0.70` 有 `48.3%`）。
  - 结论：仅靠缩窄 `A_active` 救不了向模板均值坍缩的右脑 `z`，必须通过潜空间指针拷贝把可拷贝拍的 `z` 拉近 `alpha≈1.00`。
- **知识库沉淀**：`kb/phase5_v6_eval_fix_and_left_brain_tolerance_probe_107.md`。

### 2. 交付跟踪
- 本地已更新文件（未 git commit，待用户确认）：
  - `evals/verify_phase5_v6_reasoning_ablation.py`
  - `tests/test_phase5_v6_reasoning_deltanet.py`
- `model/*`、`training/core/*` 保持零改动。
