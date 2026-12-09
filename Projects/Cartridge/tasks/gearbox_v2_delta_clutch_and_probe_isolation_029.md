---
id: gearbox_v2_delta_clutch_and_probe_isolation_029
title: 接入新版纯格式差值软前缀机身 (Gearbox P_prose_delta + TurnProbeIsolationSpec)
status: completed
priority: high
tags:
- gearbox
- chassis
- delta
- v2.6
session: conversation://e02c0866-cacc-4eaf-bc23-76882d35b565
---

# 接入新版纯格式差值软前缀机身 (Gearbox P_prose_delta + TurnProbeIsolationSpec)

## 任务目标与背景
从 #028 拆出新版软前缀机身接入子卡：(1) 引入 invoker #036 定型的 qwen3_8b_gearbox_v2_delta.safetensors 与 _config.json 至 chassis/ 并更新 pipeline/config.yaml 默认挂载；(2) 修复 load_gearbox_v2_safetensors 吞掉显式 fade_start_step: null 覆盖为 64 的 Bug，支持 clutch_objective (pure_format_delta) 元数据往返；(3) 实现对齐 invoker #036 的 TurnProbeIsolationSpec 与 compute_latest_user_probe_isolation 并打通双后端及 CartridgePlayer 遥测；(4) 当 fade_start_step is None 时在 MLXBackend 与 TorchBackend 完全跳过 36 层 self_attn 退火 Hook。参考 invoker KB: soft_token_attitude_coexistence_findings.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：合并落盘并启用 Metal GPU 后执行全量回归单测 `uv run --no-sync python -m unittest discover -s Tests -v`：**Ran 139 tests in 3.717s — OK (`0` errors, `0` failures, `0` skipped)**。
  - 新增并实测通过：`test_real_delta_chassis_asset_null_fade_and_clutch_objective_roundtrip`（实包加载 `chassis/qwen3_8b_gearbox_v2_delta.safetensors`，`fade_start_step is None`、`clutch_objective == "pure_format_delta"`、4 语种轨 `d_model=4096, k_soft=16`）、`test_turn_probe_isolation_spec_and_co_splice_guardrails`、`test_torch_zero_attn_hook_fastpath_and_forbid_pre_user_guard` 及 MLX 零 `self_attn` Hook 等价性检验。
- **交付与资产落盘**：
  - `chassis/qwen3_8b_gearbox_v2_delta.safetensors` 与 `qwen3_8b_gearbox_v2_delta_config.json` 已就位，`pipeline/config.yaml` 默认 `qwen3-8b` 机身指向已切换至新版 delta 离合器。
  - `#028` 已收敛更新为专职承接 Slot 3 零-SAE `Attitude (ValueTree v2)` 与 `v2.6` 清单接入。
