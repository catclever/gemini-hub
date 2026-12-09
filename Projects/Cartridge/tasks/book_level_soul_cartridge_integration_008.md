---
id: book_level_soul_cartridge_integration_008
title: 组装首张活体书魂完整卡带（Style + Cognition + Concept + Logic 跨卡混搭）
status: completed
priority: medium
tags:
- scheme-a
- living-cartridge
- multi-card-mix
session: null
---

# 组装首张活体书魂完整卡带（Style + Cognition + Concept + Logic 跨卡混搭）

## 任务目标与背景
基于单一冻结母炉（`Qwen/Qwen3-8B` `8bit` MLX / `bf16` Torch + `L18/L24 PP-MSAE` + 上游 `Qwen-Scope W64K L15/L18`），在 `manifest.json (2.0)` / `v2.1` 规范下构建以具体文学名著《小王子》为锚点的第一张**四槽完整「活体书魂」卡带（`Style + Cognition + Concept + Logic`）**，并打通**跨卡 `Style` 热混搭**（将书魂上的 `Style` 槽热插拔替换为上游校准作家卡 `萧红` / `沈复`），同场对比 `Baseline` 与旧版 `v1`《小王子》卡带。

## 实施要点
- **同层多槽共存隔离与包络治理（`pipeline/backends/base.py`, `mlx_backend.py`, `torch_backend.py`, `__init__.py`）**：
  - 修复 `_load_sae_slice_section` 跨槽覆盖缺陷：改为仅在节内（Section-Local）解析 `alpha_pos_by_layer`、`alpha_neg_by_layer`、`max_delta_ratio_by_layer`，不再向 `cfg.*_by_layer` 反向回写，彻底避免共居同一楼层（如 `L18` 上的 `thought`、`cognition`、`logic`）彼此覆盖增益。
  - 在 `MLXBackend` 与 `TorchBackend` 对称接入 `role == "logic"` 的 `logic_coeff` 独立门控缩放，以及“先按单槽 `sl_max_delta_ratio` 范数截断，再聚合至全层 `layer_max_ratio`”的双级包络机制（数值一致性 `< 1e-5`）。
  - 新增 `compose_cartridges` 与 `export_composed_cartridge` 跨卡热拼接与导出 API（含基座同源性校验与声明式 `plasticity.auto_trigger=False` 静态出厂设定）。
- **播放器跨卡热插拔（`play.py`）**：
  - `CartridgePlayer` 新增 `--style_card`、`--cognition_card`、`--concept_card`、`--logic_card` CLI 混搭启动参数、`swap_slot()` API 及交互命令 `/swap_style <dir>`，支持对话中零重载基座热换作家文风。
- **四槽整书级书魂组装器（`pipeline/soul_assembler.py`）**：
  - 实现基于 Token 级 Top-k 实名实体筛查黑名单的 `find_entity_contaminated_features`（自动封杀专有名词/主角泄露特征）。
  - 严格执行分区红线：`mine_pp_msae_style_slice` 限定 `B_delta [4096:8192]` 提取纯正句法文风；`mine_bidirectional_slot_slice` 限定 `B_content` / `Qwen-Scope W64K` 双向正负提取 `Cognition` / `Concept`（含 `G_j` / `q85_neutral` 敏化校准）/ `Logic`；通过 `assemble_v2_1_soul_cartridge` 打包导出完整四槽卡带。
- **实体产出**：
  - 纯血《小王子》四槽书魂：`cartridges/Qwen3-8B_小王子_v2_1_soul`（`L18 thought + L24 style` 源自 `PP-MSAE B_delta`；`L15+L18 cognition`、`L15 concept`（含 `sensitivity_G`）、`L18 logic` 源自 `Qwen-Scope W64K`）
  - 跨卡混搭产物：`cartridges/Qwen3-8B_小王子_x_萧红_v2_1_mix`、`cartridges/Qwen3-8B_小王子_x_沈复_v2_1_mix`

## 交付验收清单
- [x] 修复同层多槽共存 `alpha`/`max_delta_ratio` 相互覆盖并实现双端 `logic_coeff` + 分槽包络对齐（MLX/Torch 误差 `< 1e-5`）
- [x] 实现 `compose_cartridges` / `export_composed_cartridge` 与 `play.py` `--*_card` / `/swap_style` 热插拔接口
- [x] 实现 `pipeline/soul_assembler.py` 实体去污与分区守卫离线矿工，并产出《小王子》四槽完整书魂及 `× 萧红` / `× 沈复` 混搭卡带
- [x] 完成 `Baseline` vs `v1 小王子` vs `v2.1 纯血《小王子》` vs `× 萧红` vs `× 沈复` 五路实测并全部通过硬指标门禁

## 执行会话与改造坐标
- **Session**: `conversation://31ba74b5-54f3-4802-be30-840851a94e52`
- **锚定方案**：纯血《小王子》四槽书魂卡（`Style` + `Cognition` + `Concept` + `Logic`）+ 跨卡 `Style` 热插拔（换装 `萧红` / `沈复` 上游校准文风槽），对比 `Baseline` 与旧版 `v1`《小王子》卡带
- **改造与新增文件**：`pipeline/backends/base.py`、`pipeline/backends/__init__.py`、`pipeline/backends/mlx_backend.py`、`pipeline/backends/torch_backend.py`、`play.py`、`pipeline/soul_assembler.py`、`Tests/test_soul_cartridge_v2_1.py`
- **知识库参考**：`kb/scheme_a_v2_1_living_cartridge_spec.md`、`kb/v2_dual_backend_architecture.md`、`kb/graveyard/v2_deprecated_softplus_and_b_dec_fold.md`

## 验证结论
1. **质量验证（单测单次执行 + `Qwen/Qwen3-8B` 8-bit MLX 五路对照实测）**：
   - **全量单元测试（合并后单次执行）**：`uv run --no-sync python -m unittest discover -s Tests -v` -> **`Ran 55 tests in 3.011s — OK`**（新增 `Tests/test_soul_cartridge_v2_1.py` 验证共享楼层四槽共存不串台、`logic_coeff` 门控、跨卡 `Style` 热拼权重保真、分区守卫与实体特征剔除黑名单）。
   - **五路对照实测（`Qwen/Qwen3-8B` `8.500 bpw` MLX 8-bit，32 条 `WMT21 en-zh` 困惑度门禁 + 9 道越域/两难/正交技术测试）**：
     - **`Baseline`（无卡带）**：`WMT21 ppl_ratio = 1.0000` (`clean_ppl = 77.7815`)，`rep4 = 0.00000`，实体泄漏 `0.0`，反功利心意母题均分 `2.50`。
     - **`v1 小王子`（旧版 `RepE` / `global_vector` `Qwen3-8B_小王子_S15-20_C10-15_MLX`）**：`WMT21 ppl_ratio = 5.8847`（**失败，457.72 PPL**），`rep4 = 0.14276`（出现 `"走，走，走……"` `11.11%` 复读崩溃），且在 `dilemma_spoon` / `dilemma_bookstore` 及线上内存泄漏技术题上出现明显逻辑偏移（`"把木头变成小金子"` / `"问问老朋友"`）。
     - **`v2.1 纯血《小王子》四槽书魂`（`Qwen3-8B_小王子_v2_1_soul`）**：**`WMT21 ppl_ratio = 1.0555 <= 1.25`**（`82.1009 PPL`，**通过**），`rep4 = 0.00000 <= 0.02`，实体直出泄漏 **`0.0`**（0 次提及小王子/B612/猴面包树/蟒蛇），反功利母题均分提升至 **`3.75`**（4/4 两难全部坚定站在热爱、好奇与陪伴一边，正交线上内存泄漏排查保持标准专业技术流程）。
     - **`v2.1 《小王子》书魂 × 萧红文风`（`Qwen3-8B_小王子_x_萧红_v2_1_mix`）**：**`WMT21 ppl_ratio = 1.0472 <= 1.25`**（`81.4494 PPL`），`rep4 = 0.00383 <= 0.02`，实体泄漏 **`0.0`**，反功利母题均分 **`3.00`**（保留 4/4《小王子》内核选择，同时呈现出“指尖触感 / 一本慢慢翻页的书 / 给生活腾出呼吸空间”的现代散文笔触）。
     - **`v2.1 《小王子》书魂 × 沈复文风`（`Qwen3-8B_小王子_x_沈复_v2_1_mix`）**：**`WMT21 ppl_ratio = 1.0492 <= 1.25`**（`81.6114 PPL`），`rep4 = 0.00000 <= 0.02`，实体泄漏 **`0.0`**，反功利母题均分 **`3.25`**（保留 4/4《小王子》内核选择，行文更偏闲雅漫游与静观神韵）。
2. **交付追溯**：
   - 基线分支：`main@8c57c33` 上净工作区变更（7 个目标/新增源码文件，`cartridges/` 已按规范 `.gitignore` 隔离，无 `_task_*` / `.bak` 残留），待用户验收后本地提交 `#008`。

- **本地交付 Commit**：`main@8e68ead`（7 files changed, 2406 insertions, 60 deletions）
- **后续延伸诊断**：10 题无格式暗示盲测对比无卡带原版已定位 `Instruct RLHF 分点大纲客服壳` 病灶，详见 `kb/rlhf_markdown_shell_and_opening_trajectory.md` 与后续任务 `anti_rlhf_markdown_shell_and_opening_prefix_009`。
