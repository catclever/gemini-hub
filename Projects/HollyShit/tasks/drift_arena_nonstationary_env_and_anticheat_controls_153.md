---
id: drift_arena_nonstationary_env_and_anticheat_controls_153
title: 'drift_arena Phase A：高维非平稳隐蔽规则漂移环境构建与 #147 防作弊硬基线裁判台（0-CU）'
status: backlog
priority: high
tags:
- drift-arena
- cognitive-decoupling
- anti-cheat-147
- standalone-ready
- zero-cu
session: null
---

### 背景与孵化隔离规范（摆法 A — 严格单向隔离、随时可拆仓）
在 `HollyShit/` 顶层建立平行独立子目录 `drift_arena/`（认知解耦小架构 vs 暴力堆料大模型 非平稳隐蔽规则漂移对战台 Phase A）。
- **架构边界铁律**：与 `code_anchor/` 同级隔离——`model/`、`training/`、`evals/` **严禁反向 `import drift_arena`**；`drift_arena/` 环境与评测台自身保持纯 Python/PyTorch 零母仓强耦合，便于后续一键剥离为独立开源仓库。
- **必读墓地防自嗨红线**：严格执行 `kb/graveyard/grave_code_anchor_step3_enum_and_blind_controls_147.md`（参考 `code_anchor/probes/controls_audit_probe.py`）与 `kb/phase5_v6_gate_validity_zero_param_baselines_105.md`——任何新任务台在宣称认知架构优势前，必须先内置同预算搜索基线、零参数统计基线与严格盲测集。

### 核心交付要求
1. **高维非平稳隐蔽规则漂移交互环境 (`drift_arena/env/`)**：
   - 构建动态升级版威斯康星卡片分类 / 隐蔽因果状态机任务（多维连续+离散组合特征、70% 高强度偶发伪相关噪声线索、每隔随机周期 $T_{\text{drift}}$ 无通知发生底层因果规则翻转或组合跳变）；
   - 确保有效假设空间足够大（杜绝浅层几十条规则表被一次性暴力穷举打穿），同时每步提供确定性客观环境反馈 $\Sigma_{t+1}^{\text{obs}}$ 与精确理论最优遗憾上界（Oracle Regret Bound）。
2. **三大 `#147` 防作弊硬基线裁判 (`drift_arena/baselines/`)**：
   - **`B_EnumSearch`**：同计算/采样预算下的受限假设空间暴力枚举过滤基线；
   - **`B_SlidingWindowStats`**：零训练参数的指数衰减滑动窗口相关性 / 贝叶斯在线更新基线；
   - **`LLM_Monolithic_Runner`**：面向自回归大模型（标准模式 vs 长 `<think>` 推理模式，完整累积交互历史 Context）的标准评测适配器，专门量化规则暗改后的**上下文惯性滞后步数（Context-Inertia Adaptation Lag）**、伪线索过拟合率与单步 Token/延迟成本。
3. **严格双层盲测集划分**：
   - 区分开发校准规则族 (`Dev_Rule_Families`) 与 100% 结构不相交的独立盲测规则族 (`Blind_Heldout_Rule_Families`)，锁定随机种子与 Bootstrap 95% 置信区间统计器。

### 验收标准（0-CU 本地验证）
- `pytest tests/test_drift_arena_env.py` 全绿：验证环境确定性可复现、规则暗改时刻零信息泄漏、Oracle 上界与 `B_EnumSearch` / `B_SlidingWindowStats` 记分板闭环运行正常，且 `model/` / `training/` 零反向依赖。
