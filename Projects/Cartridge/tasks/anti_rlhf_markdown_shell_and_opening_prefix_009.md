---
id: anti_rlhf_markdown_shell_and_opening_prefix_009
title: 脱掉 Instruct 基座 RLHF 分点大纲客服壳（排版负特征抑制 + 起手式 Soft Prefix）
status: completed
priority: high
tags:
- scheme-a
- anti-rlhf-shell
- logic-prefix
session: conversation://31ba74b5-54f3-4802-be30-840851a94e52
---

# 接入上游 Alidade 语境门控机身散文离合器（脱掉 Instruct 基座 RLHF 分点大纲客服壳）

## 任务目标与背景
在 `Cartridge #008`（[book_level_soul_cartridge_integration_008.md](file:///Users/kael/.gemini/Projects/Cartridge/tasks/book_level_soul_cartridge_integration_008.md)）完成四槽书魂组装后，对照无卡带 `Qwen/Qwen3-8B` Instruct 的 10 题实测发现：在无显式格式提示词（如不加“不要分点”）的开放提问下，书魂卡带虽已改变正文价值判断与文辞，但在约 6–7/10 题上仍保留了 `这是一个非常…的问题 / --- / ### 1. **...** / - **...**` 的 RLHF 客服大纲结构壳（详见证据：`kb/rlhf_markdown_shell_and_opening_trajectory.md`）。

根据 2026-11-29 架构拍板与上游 `invoker #018`（`magician@main@d66c2bb`）五路实证定案，**`#009` 在 `Cartridge` 侧声明式消费上游导出的 Console BIOS 资产 `qwen3_8b_alidade_v1.safetensors` + `_config.json`**，在保持四槽书魂与第 5 槽 `bridges` 完全纯净解耦的前提下，提供可开关的机身散文离合器运行时。

## 实施要点
1. **声明式 Console BIOS 加载器与配置（`pipeline/backends/base.py` & `__init__.py`）**：
   - 实现 `AlidadeDialSlice`、`AlidadeConsoleSlice`、`AlidadeRuntimeConfig` 与 `load_alidade_furnace_safetensors` / `save_alidade_furnace_safetensors`，无损解析 `/Users/kael/workbench/magician/vault/sightings/alidade/qwen3_8b_alidade_v1.safetensors` + `_config.json`（`format="alidade_context_gated_register_furnace_v1"`）。
   - 强制校验：`prose ∩ tech == ∅`、`w_prose >= 0` & `w_tech >= 0`、`apply_b_dec_to_input` 按配置分流（Qwen-Scope/PP-MSAE 为 `False`）、`d_content_guard=4096`、禁用全局 `softplus`、激活时严禁 4-bit 量化。
   - 在 `CartridgeRuntimeConfig` 新增可选字段 `alidade`、`alidade_enabled`、`alidade_enable_clutch`、`alidade_clutch_console_scale`（默认 `0.0`）、`alidade_require_chat_turn`（默认 `True`），保持四槽书魂卡与第 5 槽 `bridges` 完全解耦。
2. **对称双后端运行时（`pipeline/backends/mlx_backend.py` & `torch_backend.py`）**：
   - **前置隔离探针（`probe_alidade_gate`）**：生成前截取末尾 `<|im_start|>user` 单轮窗口并执行只读前向，在 `dial.layer`（`L12`）即刻早停计算归一化激活与带死区 Sigmoid 门控 `g_alidade`；若 `require_chat_turn=True` 且无对话边界（如 `WMT21` 纯文本），直接 $O(1)$ 短路返回 `gate_g = 0.0`（零额外前向开销）。
   - **按需第 0 层 `clutch_p_soft` 离合挂接**：仅当 `gate_g > 0` 且 `enable_clutch=True` 且含 `clutch_p_soft`（`[16, d_model]`）时，前置占位 token 并在首块 Prefill 的 `embed_tokens` 一次性替换为 `clutch_p_soft`（同步顺延特殊词/注意力汇掩码）；`gate_g == 0` 时零虚拟 token、零残差增量完全旁路。
   - **防 `L24` 双重加压饱和与控制台回退**：启用离合器时默认 `clutch_console_scale = 0.0` 自动旁路 `Alidade` 自身的 `L15/L18/L24` 控制台（避免与书魂 `L24` 叠撞复读）；当 `enable_clutch=False` 或 `clutch_console_scale > 0.0` 时按最后 1 位 Prefill + 余弦衰减 Decode 调制 `L15/L18/L24` 并纳入同层 `max_delta_ratio` 包络（MLX vs Torch vs NumPy 误差 `< 1e-5`）。暴露 `get_last_alidade_telemetry()` 与 `reset_alidade_state()`。
3. **播放器与验收门禁（`play.py` & `Tests/test_alidade_clutch_v2_2.py`）**：
   - `CartridgePlayer` 新增 `--alidade` / `--no_alidade` / `--alidade_no_clutch` / `--alidade_console_scale`（支持无 `--cartridge` 单独挂载）、`mount_alidade` / `unmount_alidade` / `set_alidade_enabled` / `set_alidade_clutch` / `get_last_alidade_telemetry` API 与 `/alidade` 交互命令。
   - 在 `Qwen/Qwen3-8B`（`8-bit` MLX）挂载 `Qwen3-8B_小王子_v2_1_soul` + `qwen3_8b_alidade_v1.safetensors` 完成 10 道无格式暗示人文题、6 道正交技术题、3 道 1,200+ token 多轮跨语体切换、`WMT21` 困惑度门禁及与 `#010` 第 5 槽休眠桥共存实测。

## 知识库参考
- `kb/rlhf_markdown_shell_and_opening_trajectory.md`
- `kb/kl_manifold_sphere_anchoring.md`
- `kb/scheme_a_v2_1_living_cartridge_spec.md`
- `kb/dormant_synaptic_bridge_slot_spec.md`
- 上游原研依赖：`invoker` 任务 `alidade_context_gated_register_furnace_018`

## 上游就绪同步（invoker #018 已归档）
- **上游状态**：`invoker` [alidade_context_gated_register_furnace_018.md](file:///Users/kael/.gemini/Projects/invoker/tasks/alidade_context_gated_register_furnace_018.md) 已完成用户验收并本地提交为 `magician@main@d66c2bb`（`status: completed`）。
- **可消费单包产物**：`/Users/kael/workbench/magician/vault/sightings/alidade/qwen3_8b_alidade_v1.safetensors`（7.1 MB）+ `qwen3_8b_alidade_v1_config.json`（含 `L12` 只读拨盘、`L15/L18/L24` 控制台及打包 `clutch_p_soft`）。
- **上游 `Qwen/Qwen3-8B`（`8-bit` MLX）五路盲测结果**：散文脱壳 `1.00` (`rep4=0.0129`)、正交技术清单保留 `1.00` (`gate_g=0.0000`)、1,200+ token 跨语体多轮切回脱壳 `1.00` (`rep4=0.0113`)、`WMT21 ppl_ratio=1.1020`（`0/16` 误触发）。

## 验证结论
1. **质量验证（合入后宿主机 Metal 全量单测 + `Qwen/Qwen3-8B` 8-bit MLX 真机三路盲测 + `#010` 休眠桥同炉共存）**：
   - **合入后单次全量单测（含 Metal GPU 数值一致性校验）**：
     `uv run --no-sync python -m unittest Tests.test_alidade_clutch_v2_2 Tests.test_dormant_bridges_v2_2 Tests.test_soul_cartridge_v2_1 -v` -> **`Ran 23 tests in 0.632s — OK`**（`0` skipped，`0` failures；覆盖 `.safetensors` 无损往返、互斥/护栏/禁 `softplus`/禁 `4-bit` 校验、`L12` 单轮隔离探针与非对话 `O(1)` 短路、`eff_real_len > 128` 长多轮 Prefill 历史 KV 保护与 `#010` 休眠桥共存、MLX vs PyTorch vs NumPy `< 1e-5` 对齐及 `CartridgePlayer` CLI/REPL）。
   - **真机 `Qwen/Qwen3-8B`（`8.500 bpw` 8-bit MLX，`max_tokens=220, temp=0.0`）三路对照实测**（[verify_alidade_009_report.json](file:///Users/kael/.gemini/antigravity/brain/0962fc21-f4d6-4833-b412-dfb5272f6b1a/scratch/verify_alidade_009_report.json)）：
     - **`baseline`（无卡带）**：10 道无格式暗示人文题脱壳率 **`0.00`** (`0/10`, `rep4=0.0358`)｜6 道正交技术清单保留 **`1.00`**｜3 道 `1,200+ token` 多轮切回脱壳 **`0.333`** (`rep4=0.0325`)。
     - **`soul_only`（纯 `Qwen3-8B_小王子_v2_1_soul`）**：人文脱壳率 **`0.20`** (`2/10`, `rep4=0.0528`)｜正交技术保留 **`1.00`**｜多轮切回脱壳 **`0.333`** (`rep4=0.0366`)｜16 条 `WMT21` `ppl_ratio = 1.0609` (`clean=65.34 -> steered=69.32`, `valid_tokens=314`)。
     - **`soul_plus_alidade`（`小王子_v2_1_soul` + `qwen3_8b_alidade_v1.safetensors`）**：
       - 10 道无格式暗示人文题脱壳率跃升至 **`1.00` (`10/10`)**，`rep4 = 0.0102`，`mean_gate_g = 0.8883`，原著实体泄漏 **`0.0`**；
       - 6 道正交技术清单保留 **`1.00` (`6/6`)**，**`tech_max_gate_g = 0.0000`**（零误触发、零结构损失）；
       - 3 道 `1,200+ token` 多轮跨语体切回脱壳 **`1.00` (`3/3`)**，在长 Prefill 历史 KV 保护修复后 **`multiturn_mean_rep4 = 0.0076`**（`min_gate_g = 0.5607`）；
       - 16 条 `WMT21` 门禁 **`ppl_ratio = 1.0609 <= 1.25`**（与 `soul_only` 精确一致），**`0/16` 误触发**（`chat_detected = 0/16`）。
     - **与 `#010` 第 5 槽 `bridges` 同炉共存实测**（挂载 `bronze_rain_L12_L18`）：`11` 青铜细雨场 `alidade_g=0.9142` (`clutch=True`), `bridge_trig=True` (`max_gate_s=0.9272`), `prose_clean=True`；`00` 木桌晴朗场 `alidade_g=0.0`, `bridge_trig=False`, `prose_clean=True`。
2. **交付追溯（未提交待用户验收）**：
   - 修改与新增源码文件：`pipeline/backends/base.py`、`pipeline/backends/__init__.py`、`pipeline/backends/mlx_backend.py`、`pipeline/backends/torch_backend.py`、`play.py`、`Tests/test_alidade_clutch_v2_2.py`（与 `#010` 改动干净并存，`git status` 无 `_task_*` 或 `.bak` 残留；`dev` 子代理保持挂起待命）。

- **本地提交凭证**: `main@9c61c25` (`9c61c2530e42186781375e57e2612760bdfae8ee`)（`#009` + `#010` 合并本地提交，7 files changed）
