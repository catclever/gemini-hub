---
id: align_v2_1_mother_furnace_protocol_006
title: 同步 Invoker v2.1 协议三项修复并接入 Qwen3-8B 双层母炉
status: completed
priority: high
tags:
- scheme-a
- v2.1
- protocol-alignment
session: null
---

# 同步 Invoker v2.1 协议三项修复并接入 Qwen3-8B 双层母炉

## 任务目标与背景
同步 Invoker `#005` / `#012` 实证协议至 Cartridge Runtime，并接入 Qwen3-8B 双层母炉与参考校准卡带：

1. **协议对齐（三项改造）**：
   - 按 `_config.json` 的 `apply_b_dec_to_input` 字段分流编码前是否减去 `b_dec`（`False` 时不减，参考 `invoker` `vertical_cognition_probe.py` 与 `cartridge_exporter.py`；避免 L20 FVU 从 `0.4107` 飙至 `0.9656`）。
   - 移除认知/逻辑注射路径的全局 `softplus_floor` 托底，保留稀疏零点边界。
   - 支持双极/多楼层包络权重，防止 `L24` 文风注入直接覆盖 `L12+L15` 上游认知特征抑制。
2. **上游资产接入**：
   - 验证加载 `/Users/kael/workbench/magician/alchemy/data/step3_results/winner_pp_msae_L18.safetensors`（256 MiB, `d_sae=8192`）与 `winner_pp_msae_L24.safetensors`（256 MiB）。
   - 验证读取 `/Users/kael/workbench/magician/alchemy/data/step3_results/cards_calibrated/{萧红,沈复,刘鹗}/` 卡带并保持 `WMT21 ppl_ratio <= 1.25`、`rep4 <= 0.02`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 执行会话与改造坐标
- **Session**: `conversation://31ba74b5-54f3-4802-be30-840851a94e52`
- **目标文件**：`pipeline/libs/sae_loader.py`、`pipeline/backends/{base,mlx_backend,torch_backend}.py`、`play.py`、`pipeline/evaluate.py`、`Tests/test_v2_1_mother_furnace.py`
- **知识库参考**：`kb/scheme_a_v2_1_living_cartridge_spec.md`、`kb/graveyard/v2_deprecated_softplus_and_b_dec_fold.md`

## 验证结论 (Dual-Track Substantive Verification)
- **质量与功能验证 (Quality & Functional Verification)**:
  - 全量单元测试：`uv run --no-sync python -m unittest discover -s Tests -v` → **`Ran 42 tests in 3.891s — OK`**（42/42 全部通过，0 failed, 0 skipped），覆盖 `b_dec` 按 `_config.json` 分流（`apply_b_dec_to_input: false`）、`PP-MSAE B_delta` 认知防误切守卫、禁用 `softplus_floor`、`4bit` 阻断、`group_b_threshold_band` / `group_a_active_only` 零泄漏边界、双向正负激活抑制与多楼层独立包络（MLX/Torch 数值一致 `< 1e-5`）、`skip_prefix_positions=2` 保护与 `compute_perplexity_gate`，且全部 35 项 `v2.0` 旧版测试保持向后兼容通过。
  - 上游 `Qwen/Qwen3-8B` 实测（Apple Silicon MLX `8.500 bpw` affine `g64` 8-bit 实时量化）：
    - 双层母炉加载：`winner_pp_msae_L18.safetensors` & `L24.safetensors` 自动解析伴随 `_config.json`（`d_model=4096, d_sae=8192, d_content=4096, d_coarse=2048, sae_type=jumprelu, apply_b_dec_to_input=false, theta_solidified=true`）。
    - 三张校准卡带 `WMT21 (32句 / 722 valid_tokens)` PPL 门禁与 4 题散文 `rep4` 实测：
      - `萧红 (alpha=5.0, L18+L24)`: `clean_ppl=77.7815`, `steered_ppl=78.1693`, **`ppl_ratio=1.005`**, **`rep4_char=0.0`**, `rep4_token=0.0`
      - `沈复 (alpha=5.0, L18+L24)`: `clean_ppl=77.7815`, `steered_ppl=78.3446`, **`ppl_ratio=1.0072`**, **`rep4_char=0.00152`**, `rep4_token=0.0`
      - `刘鹗 (alpha=3.5, L18+L24)`: `clean_ppl=77.7815`, `steered_ppl=77.8769`, **`ppl_ratio=1.0012`**, **`rep4_char=0.00158`**, `rep4_token=0.0`
- **交付与环境流向 (Delivery Trace)**:
  - `v2.0` 基线先行固化至 `main@834093622c71b399129df009e0d6a1dbfa63e764` (`8340936`)；`#006` 已由 `merger` 合入 `pipeline/libs/sae_loader.py`、`pipeline/backends/{base,mlx_backend,torch_backend}.py`、`play.py`、`pipeline/evaluate.py`、`Tests/test_v2_1_mother_furnace.py`，零遗留 `_task_006` 或 `.bak` 草稿文件（待用户验收确认后再行本地提交）。

- **#006 基线 Commit**：`main@6df4e23dd801c5de71aaa1340d6fa5d16275b6a2` (`6df4e23`, 7 files changed, zero `.env` / `.bak` / `_task_*`)。
