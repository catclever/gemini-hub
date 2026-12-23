---
id: verify_phase5_v62_turn_gs_progression_and_subspace_rvq_collapse_114
title: Phase 5 v6.2 句内+跨句正交子空间消减推进与主子空间分组码本坍缩层 MPS 受控验证实验
status: completed
priority: high
tags:
- phase5
- v6.2
- progression
- gram-schmidt
- subspace-rvq
- mps-ablation
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 5 v6.2 句内+跨句正交子空间消减推进与主子空间分组码本坍缩层 MPS 受控验证实验

## 任务目标与背景
在本地 Mac MPS 开展零 CU 三步受控机制验证实验（不动冻结 P1 v3、#098 左脑与正式训练脚本）：
1. 横向（句内 + 跨句回合级增量施密特正交消减 Turn-Wide Gram-Schmidt Spoken-Subspace Deflation）：维护跨句持久已说正交基 Q_turn，同时消减句级 u_ctx/u_macro 与拍级剩余意图 u_rem_(s,k) + 单调能量比 rho，解除 u_prev 0.65 贴身锚与跨样本 loss_nbr，施加终点 #076 安全反停滞 InfoNCE + 30% 在轨自回灌；对比基线 vs 仅句内消减 vs 句内+跨句全回合消减（评估 CopyPrevTrap、Period2OscTrap、CrossSentRepeatTrap、ProgAUC、Runaway%）。
2. 纵向（Principal-256 主子空间分组码本 Subspace-RVQ + 16 步耦合 GRU 坍缩层）：对比朴素 8 层全维 RVQ vs G=16 正交主子空间分组 RVQ + 尾轴线性补全的重建余弦与冻结 #098 左脑解码保真度（门槛 >=95%）。
3. 横纵合龙闭环 A/B：同预算对比现行连续测地线流头 vs 接线 A（64-D 粗意图解耦坍缩桥）vs 接线 B（离线冻结码本 + 右脑直驱 16 步交叉熵坍缩头），并在未见验证集与 12 条基准 Prompt 上实测闭环明文产出。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

1. **质量与功能验证**
   - 单测（复用 dev 实测，合并后不重跑）：`.venv/bin/python -m unittest tests/test_phase5_v62_progression_and_collapse_task_114.py -v` -> `5/5 PASS (OK in 104.310s)`；merger 合并后 `py_compile` 4 个文件 exit 0，`grep _task_114` 无残留。
   - 全量 MPS 基准：`python -m experiments.phase5_v6_reasoning.v62_prog_collapse.runner --device mps --exp2_steps 300 --exp3_steps 300 --batch_size 32` exit 0，耗时 47m23s。
   - Exp1：`subspace_p256_rvq32x2` wht_cos 0.9323 / BigramF1 0.6132（保留 80.5%）/ RT_cos 0.9238（保留 95.9%）；`naive_full1024_rvq8` 仅 38.1%，已证伪。
   - Exp2：GS 消去让 CopyPrev/Period2/CrossSentRepeat 从 51.9/29.6/48.4% 降到 0/0/0%，ProgAUC 0.482→0.558；代价是硬消去下 micro_wht_cos 0.234→0.094。
   - Exp3：闭环 ManifoldNN static 0.551 > turn_gs 0.390 > WiringA 0.361 > WiringB 0.344；CL_SemR@1 0.333/0.208/0.125/0.125。右脑侧 RVQ 坍缩被证伪，硬 GS 会把句子推离流形。
   - KB：active `phase5_v62_progression_collapse_114.md` + grave `grave_hard_gs_deflation_and_rightside_rvq_collapse_114.md`。
2. **交付与环境流向**
   - 代码已落地（本地未提交）：`experiments/phase5_v6_reasoning/v62_prog_collapse/{__init__,modules,runner}.py`、`tests/test_phase5_v62_progression_and_collapse.py`；报告在 `experiments/phase5_v6_reasoning/results/v62_prog_collapse_114/`。基线为 `main@295a4e2`，尚未 commit/push。
   - 后续：Route A（粗意图条件左脑 + 软 GS 右脑），等用户批准后另开任务卡。
