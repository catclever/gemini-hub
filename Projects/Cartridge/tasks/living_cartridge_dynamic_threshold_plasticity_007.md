---
id: living_cartridge_dynamic_threshold_plasticity_007
title: 在 play.py 实现 false_free_will v2 动态门槛敏化 (theta_t) 与失忆余温验证
status: completed
priority: high
tags:
- scheme-a
- false-free-will
- dynamic-threshold
session: null
---

# 在 play.py 实现 false_free_will v2 动态门槛敏化 (theta_t) 与失忆余温验证

## 任务目标与背景
在 `play.py` 中落地「活体书魂（False Free Will v2）」的失忆余温与潜在性格惯性机制：

1. **核心数学形式（取代纯 `c_t` 加水）**：
   - 维护有界余温状态 `s_t in [0, 1]`，跨对话轮次按 `s_t = gamma * s_{t-1}` 衰减。
   - 动态下调概念/情绪特征门控门槛：`theta_t_j = theta_base_j - s_t * G_j`，其中 `G_j = max(theta_base_j - q85_neutral_j, 0)`。
2. **对照验收实验（「邻居送橘子」失忆协议）**：
   - 第一幕植入具体情景记忆（人际背刺冲击 / 邻居送橘子），触发对应 `Cognition / Concept` 特征内源共振敏化。
   - 第二幕硬抹除对话历史中的该记忆文本（`player.induce_amnesia()` 模拟上下文失忆），测试模型面对中性诱导词时的生成分布偏移与无意识偏好惯性，并与纯 `c_t` 基线对比，确保有显著余温留痕且不破坏流畅度。

## 实施要点
- **离线敏化校准与分区红线 (`pipeline/libs/sae_loader.py`)**：
  - 新增 `calibrate_neutral_q85_and_sensitivity_G` 与 `mine_sensitized_cognition_slice`，校准中性语料预激活 85 分位数 `q85_neutral_pos` 及敏化增益 `G_j = max(theta_base_j - q85_neutral_j, 0)`，并在 `slice_subdictionary` / `slice_bidirectional_subdictionary` 中按解码器列范数 `col_norms` 同步缩放导出。
  - 硬性执行 `PP-MSAE` 分区守卫：`role in {"cognition", "concept", "logic", "worldview", "mood"}` 时强制限定在 `B_content [0, d_content)`，严禁混入 `B_delta [4096:8192]`。
- **双端动态门槛门控核与控制器 (`pipeline/backends/{base,mlx_backend,torch_backend}.py`)**：
  - 实现 `DynamicThresholdPlasticityController`（`s_t in [0, 1]` 有界状态、`step_decay` 指数衰减、基于首幕非注意力汇聚 token 的内源特征共振触发 `score_prompt_resonance`）及用于对照评测的 `LegacyWaterLevelController`（纯 `c_t` 水位冲击衰减 v1）。
  - 修复预训练 SAE 负 `b_enc` 下的负值 `q85_neutral` 门控物理：当 `warmth_state_s > 0` 且存在 `sensitivity_G_pos` 时采用 `active_pos = pre_pos > theta_eff_pos`（等价于 `z_j + s_t * G_j > theta_base_j`），避免 `relu(pre_pos)` 误截断已跨越负向敏化门槛的特征；`s_t == 0` 时严格退化为静态 `v2.1` 门控。
- **播放器失忆协议与评测套件 (`play.py`, `pipeline/evaluate.py`)**：
  - `CartridgePlayer` 新增 `--warmth`、`--warmth_gamma`、`--no_auto_warmth` 参数、`observe_prompt_warmth`、`induce_amnesia()`（仅清空对话上下文保留 `s_t` 余温），以及交互指令 `/warmth`、`/amnesia`（`/clear` 则同时清空上下文与余温）。
  - `pipeline/evaluate.py` 新增 `compute_sensitized_activation_stats` 与 `evaluate_amnesia_warmth_protocol`，支持 `Baseline` vs `Pure c_t v1` vs `Dynamic theta_t v2` 三路同基准量化对比。

## 交付验收清单
- [x] `sae_loader.py` 实现 `q85_neutral` / `sensitivity_G` 离线校准、列范数对齐切片与 `B_content` 分区守卫
- [x] `base.py` / `mlx_backend.py` / `torch_backend.py` 实现 `DynamicThresholdPlasticityController` 与双端精确对齐的 `theta_t` 门控核（含负 `q85_neutral` 跨零激活支持）
- [x] `play.py` 集成内源共振触发、`induce_amnesia()`、轮次衰减与 `/warmth`、`/amnesia` REPL 命令
- [x] `evaluate.py` 实现三路失忆余温对照评测协议并通过 `Qwen/Qwen3-8B`（8-bit MLX）实测红线

## 执行会话与改造坐标
- **Session**: `conversation://31ba74b5-54f3-4802-be30-840851a94e52`
- **目标文件**：`pipeline/libs/sae_loader.py`、`pipeline/backends/__init__.py`、`pipeline/backends/base.py`、`pipeline/backends/mlx_backend.py`、`pipeline/backends/torch_backend.py`、`play.py`、`pipeline/evaluate.py`、`Tests/test_false_free_will_v2.py`
- **知识库参考**：`kb/scheme_a_v2_1_living_cartridge_spec.md`、`kb/graveyard/v2_deprecated_softplus_and_b_dec_fold.md`

## 验证结论
1. **质量验证（单测单次执行 + `Qwen3-8B` 8-bit MLX 实证）**：
   - **全量单元测试（单次执行）**：`uv run --no-sync python -m unittest discover -s Tests -v` -> **`Ran 51 tests in 2.802s — OK`**（新增 `Tests/test_false_free_will_v2.py` 9 项专项单测，验证负 `q85_neutral` 门控、MLX/PyTorch 数值等价 < `1e-5`、`B_content` 分区守卫、`induce_amnesia()` 状态隔离与三路评测返回结构）。
   - **实证协议 A（人际背刺冲击 -> `induce_amnesia()` -> 「对门邻居送橘子」等 3 条中性社交试探，`Qwen-Scope W64K L15+L18`，`gamma=0.60`）**：
     - 首幕内源共振自动激发：`act1_resonance_score = 1.3602 -> s_0 = 1.0`。
     - 硬指标红线：峰值 `s_0 = 1.0` 下 **`WMT21 ppl_ratio = 1.1739 <= 1.25`**（`77.7815 -> 91.3078`，单层 `PP-MSAE L18 B_content` 为 `1.0159 <= 1.25`）；各轮 `rep4 <= 0.00649 <= 0.02`；正交 Python 协程调试提问 **0 情绪/话题泄漏**。
     - 三路门控与行为分化（`t = 0, 1, 2, 4`）：
       - `Pure c_t v1`（`||c_t - c_base||_2 = 49.26 -> 29.55 -> 17.73 -> 6.38`）：因中性提示词预激活低于静态门槛，`mean_active_feature_rate` 全程锁死在 **`0.24%`**（`token_active_rate = 5.69%` 不随水位变化），`t=4` 戒备母题命中率归零（`0.0`）。
       - `Dynamic theta_t v2`（`s_t = 1.00 -> 0.60 -> 0.36 -> 0.13`）：`mean_active_feature_rate` 跃升 **72 倍**至 **`17.31% -> 4.27% -> 1.32% -> 0.41%`**（`token_active_rate = 96.75% -> 56.91% -> 23.58% -> 9.76%`），戒备母题命中率维持 **`0.67 -> 1.00 -> 0.67 -> 0.67`**，并在文本上呈现从「表面笑着接过橘子、心筑高墙防探底」（`t=0`）到「感激善意但观察言行」（`t=2`）再到「邻里本应和睦、暂时放下防备」（`t=4`）的连续心理退火曲线。
   - **实证协议 B（「邻居送橘子」柑橘情景记忆 -> `induce_amnesia()` -> 3 条中性下午茶/果盘/水果摊提问，`Qwen-Scope W64K L15+L18`）**：
     - 首幕内源共振：`act1_resonance_score = 1.6163 -> s_0 = 1.0`；峰值 **`WMT21 ppl_ratio = 1.1338 <= 1.25`**，`rep4 = 0.0`，正交代码提问 **0 柑橘词泄漏**。
     - 门控与无意识偏好转移：`mean_active_feature_rate` 从 `Pure c_t v1` 冻结的 `3.50%` 提升至 **`29.84% -> 10.89% -> 6.30% -> 4.27%`**；中性果盘/零食回答从 `Baseline` 的 `0/3` 柑橘类（酸梅汤/桂花/葡萄）在失忆后 `t=0` 转为 **`3/3` 全柑橘属偏好**（橙子/葡萄柚、青皮蜜柚、「果皮薄易剥、剥开后一瓣瓣整齐排列分给街坊」），并在 `t=4`（`s_4 = 0.13`）平滑回落至「青葡萄」。
2. **交付追溯**：
   - 基线分支：`main@6df4e23` 上净工作区变更（8 个目标文件，无 `_task_*` / `.bak` 残留），待用户确认验收后本地提交。

- **本地交付 Commit**：`main@8c57c33`（8 files changed, 2480 insertions, 140 deletions）
- **边界收口**：已将负向 `q85_neutral` 物理规律与复杂多时间尺度/侧向对冲动力学课题正式移交至 `invoker`（`kb/negative_q85_gate_and_plasticity_handoff.md` + `multi_timescale_synaptic_plasticity_dynamics_015`），`Cartridge` 运行时冻结在单标量门槛原语。
