---
title: Invoker / Magician 常用命令与本地制卡操作手册
description: Updated playbook for astromancy/ and top-level orrery/ four-layer architecture
  (pytest across arcana/goblins.forage/astromancy/orrery, 6 zero-RuntimeWarning CLI
  checks, and astromancy.oculus facade).
date: '2026-11-30'
domain: architecture-ops
---

# Invoker / Magician 常用命令与本地制卡操作手册

## 1. 单元测试与开窑冒烟自检（统一根目录）

```bash
# 全量单测 (覆盖 arcana/tests + goblins/forage/tests + astromancy/tests + orrery/tests)
cd /Users/kael/workbench/magician && .venv/bin/pytest -q

# Astromancy Forge 零成本冒烟检查
cd /Users/kael/workbench/magician && \
.venv/bin/python -W error::RuntimeWarning -m astromancy.forge --dry-run-smoke

# Astromancy / Orrery 各 CLI 零警告自检
cd /Users/kael/workbench/magician && \
.venv/bin/python -W error::RuntimeWarning -m astromancy.rehearsal --help
.venv/bin/python -W error::RuntimeWarning -m astromancy.orbits.runner --help
.venv/bin/python -W error::RuntimeWarning -m orrery.conjunction --help
.venv/bin/python -W error::RuntimeWarning -m orrery.zenith --help
.venv/bin/python -W error::RuntimeWarning -m orrery.alidade --help
```

## 2. `arcana` 多后端白盒推理与 Apple Silicon MLX (8-bit) 验卡

核心白盒接口（同一套代码支持本地 Apple Silicon MLX 与 PyTorch CUDA/MPS/CPU）：
- `arcana.conduit.BackboneAdapter(backbone_key, model_repo_or_path=..., precision=..., backend="auto"|"mlx"|"torch"|"mock", device="auto"|"cuda"|"mps"|"cpu")`：
  - 支持 `qwen3` / `qwen3_5` / `gemma4` 及任意标准 Decoder-only 模型（需显式传 `model_repo_or_path` 或已加载 `model`）；
  - MLX 端强制 `8bit` / `bf16`；PyTorch 端支持 `bf16` / `fp16` / `fp32`（及 CUDA `8bit`），全端硬禁 `4bit`；
  - `tensor_to_numpy` 与 `numpy_to_reference_tensor` 支持 `torch.Tensor`（含 `torch.bfloat16`）跨设备/精度无损透传；
  - `arcana.metrics.generate_with_hooks(...)` 与 `arcana.metrics.compute_wmt21_ppl(...)` 自动适配当前后端（保留 `generate_with_mlx_hooks` / `compute_mlx_wmt21_ppl` 兼容别名）。

使用本地通用母炉（`vault/furnaces/winner_pp_msae_L{18,24}.safetensors`）与 `p75` 物理水位标定卡带目录（`vault/cards/cards_calibrated/`，均在 `.gitignore` 下）：

```bash
# 对已导出卡带执行本地 MLX 8-bit 评测
cd /Users/kael/workbench/magician && \
.venv/bin/python -W error::RuntimeWarning -m astromancy.rehearsal \
  --cards-dir vault/cards/cards_calibrated \
  --model-repo Qwen/Qwen3-8B \
  --precision 8bit \
  --alpha 5.0 \
  --max-tokens 160
```

核心 Python API（无需重新训练 `Qwen/Qwen3-8B` 或 SAE 母炉即可本地制卡/验证）：
- `astromancy.chart.export_cartridge_v2_card(...)`：挖掘目标文本相对维基负对照的 `B_delta` 特征，并用正激活 `p75` 分位数标定 `target_levels`。推荐默认参数：`clamp_mode="group_b_threshold_band"`、`max_delta_ratio=0.22`、`band_sigma=1.0`。
- `astromancy.oculus`：对 `orrery/` 提供统一目镜探针服务窄门面（`FeatureProbe`、`MLXSAEAdapter`、`load_and_calibrate_qwen_scope_shard`、`encode_token_jumprelu_batched`、`CartridgeSliceHook`、`PPMSAEConfig`、`PartitionedMatryoshkaSAE` 等）。
- `astromancy.chart.CartridgeSliceHook(...)` + `astromancy.rehearsal._make_card_modifiers(hook, alpha=...)` + `arcana.metrics.generate_with_hooks(...)`：在 MLX 或 PyTorch 底座上挂载 `L18`/`L24` 切片生成文本。
- `astromancy.rehearsal.calibrate_and_showcase_mlx(...)`：执行本地 `p75` 水位重标定、多 `alpha` 扫参及文学样例展示（默认基线：`WMT21 clean_ppl=68.22`）。
- `orrery.conjunction.run_synaptic_bridge_poc(...)`：在冻结 `Qwen/Qwen3-8B` 上执行 `#014` 跨层条件突触桥 `M_world (L12 A+B -> L18 C)` 4 条件实证。
- `orrery.alidade.run_alidade_poc(...)`：在冻结 `Qwen/Qwen3-8B` 上执行 `#018` 在线语境门控机身去壳司炉与五路对照评测。

## 3. Colab 算力与本地环境约束

- 每次 Colab 运行完毕后务必确认停止会话与检查残余 `CU`，避免后台空转扣费。
- 所有项目元数据（`docs/`、`kb/`、`tasks/`）统一存放于 `~/.gemini/Projects/invoker/`，禁止写入 `/Users/kael/workbench/magician` 源码树。
- 本地权重与语料资产统一归置于 gitignored `vault/{corpora,furnaces,cards,bridges,orbits,sightings}/`。
