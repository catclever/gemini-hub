---
id: vertical_four_floor_feasibility_probe_012
title: 'Step 4-Pre: 四层垂直母炉（Model A 物理层 + 3楼认知与动态余温 + 4楼文风）本地 MLX 生死预检'
status: completed
priority: high
tags: []
session: conversation://49d5c377-43e2-4214-886e-f1197b6cd11f
---

# Step 4-Pre: 四层垂直母炉（Model A 物理层 + 3楼认知与动态余温 + 4楼文风）本地 MLX 生死预检

## 任务目标与背景
在本地 Mac MLX (Qwen/Qwen3-8B 8-bit) 零重训实测四层垂直母炉架构三大暗礁：1) L12/L15 Qwen-Scope 64K 与 L18 PP-MSAE (B_content vs B_delta) 对认知立场与世界物理差分的捕获方差比；2) 单向 vs 双向受控软钳位在 10 道留出两难题上的结论翻转力及 8 道无提示场景题上的地球视觉常识抑制率；3) L12+L15+L18+L24(萧红) 四层串联下的 WMT21 PPL、复读率与文风保持度；4) 清空 KV Cache 后的 false_free_will 动态水位 c_t 指数衰减余温实测。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - 合入后全量单测：`/Users/kael/workbench/magician/alchemy/.venv/bin/pytest -q` -> `109 passed in 14.83s`（含新建 `test_vertical_cognition_probe.py` 7/7 通过及 `--dry-run-smoke` 零 `RuntimeWarning` 退出码 `0`）。
  - 本地 Apple Silicon MLX `8-bit`（`Qwen/Qwen3-8B`, `8.500 bpw`）真实四实验预检：`/Users/kael/workbench/magician/alchemy/.venv/bin/python -m alchemy.sae_forge.vertical_cognition_probe --model-repo Qwen/Qwen3-8B --precision 8bit --alpha-pos 4.0 --alpha-neg 1.0 --xiaohong-alpha 5.0 --max-delta-ratio 0.22 --output-json /Users/kael/workbench/magician/alchemy/data/step3_results/vertical_cognition_probe_report.json` -> 退出码 `0`。
  - 关键实测指标：`Qwen-Scope L12/15/18` 捕获 `80.2%–85.9%` 认知/物理差分方差（`cos=0.92–0.93`）vs `PP-MSAE B_delta` `20.3%–23.9%`；`qwen_scope_L15_L18_bidir` 10 题均值净极性 `-0.3 → +0.3`（`rep4=0.0046`）；`floor2_model_a_only` 听触觉 `1.125 → 1.875`（`ppl_ratio=1.1587`）；`four_floor_stack` `ppl_ratio=1.2090`, `rep4=0.0078`, 萧红归属概率 `0.8032 → 0.8766`（L24 覆写 1 处视觉词“灰蓝色”）；Exp 4 `||c_t - c_base||_2` 平滑衰减 `81.46 → 29.33 → 6.33 → 0.0` 并精准定位需改为调控 `theta_t` 门槛。
- **交付与产物追踪**：
  - 代码与单测：[vertical_cognition_probe.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/vertical_cognition_probe.py)、[test_vertical_cognition_probe.py](file:///Users/kael/workbench/magician/alchemy/sae_forge/tests/test_vertical_cognition_probe.py)
  - 实测报告与数据：[vertical_four_floor_probe_report.md](file:///Users/kael/.gemini/Projects/invoker/docs/vertical_four_floor_probe_report.md)、[vertical_cognition_probe_report.json](file:///Users/kael/workbench/magician/alchemy/data/step3_results/vertical_cognition_probe_report.json)
