---
id: reorganize_codebase_phase_structure_and_tests_083
title: 本地代码仓结构重整：阶段化平铺命名、legacy 统一归档、training/infra 去重与 tests 入库保护
status: completed
priority: high
tags:
- refactor
- structure
- infra
- tests
session: conversation://c4922229-f5b6-4e5a-b901-ece4521cd349
---

# 本地代码仓结构重整：阶段化平铺命名、legacy 统一归档、training/infra 去重与 tests 入库保护

## 任务目标与背景
Local codebase structural reorganization for HollyShit without breaking Colab notebook entrypoints or submodules (`training/core`, `gemma_prosthesis`):
1. Rename active `model/` flat with `phase{0..5}_*` prefixes (`phase0_adapter_{cuda,mlx}`, `phase0_god_encoder_{cuda,mlx,v4_cuda}`, `phase1_charencoder_{cuda,mlx}`, `phase2_translator_{cuda,mlx}`, `phase4_flow_unet_{cuda,mlx}`, `phase4_hippo_oracle`, `phase5_bicameral_right_brain`; zero shims).
2. Consolidate active losses into `training/losses/` (`phase0_god_manifold_loss`, `phase0_god_manifold_v4_loss`, `phase1_char_encoder_v2_loss`, `phase4_loss_hippo_cfm`) and rename `train_translator_cuda.py` -> `train_phase2_translator_cuda.py`.
3. Extract shared #064 Drive mount guard, HF mirror, and #068/#069 `.npz` chunk router into `training/infra/`, re-exporting from `train_phase0_v3_cuda.py` and `train_phase1_charencoder_cuda.py` for full backward compatibility.
4. `git rm -r dev` (50 one-off scripts), delete obsolete duplicate `cloud_scripts/`, migrate root `designs/`, `docs/`, `plan_ablation.md` to `$META_DIR/{design,docs}`, untrack `embs_cache/`, and consolidate all retired code + scattered `archive/` dirs into top-level `legacy/`.
5. Rescue 10 active regression tests into Git-tracked `tests/`, organize configs in `configs/` (keeping root `dataset_config.json`), update all internal imports, verify zero stale imports, bytecode compile, and run all active test suites offline (`HF_HUB_OFFLINE=1`).

Referenced kb docs:
- `/Users/kael/.gemini/Projects/HollyShit/kb/playbook.md`
- `/Users/kael/.gemini/Projects/HollyShit/kb/phase0_v3_to_phase5_v5_implementation_and_runbook.md`
- `/Users/kael/.gemini/Projects/HollyShit/kb/phase0_v4_muvera_sonar_hierarchical_god.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (#083 重整后实测)
- **结构迁移与代码清洁度**：
  - 将现役 `model/` 重命名为平铺阶段前缀（`phase0_*`, `phase1_*`, `phase2_*`, `phase4_*`, `phase5_*`，无垫片），`training/losses/` 统一收口（4 个现役 phase 前缀 loss），`train_translator_cuda.py` -> `train_phase2_translator_cuda.py`；
  - 抽取 `training/infra/{colab_drive_guard,npz_chunk_router}.py` 并在 `train_phase0_v3_cuda.py`、`train_phase0_v4_cuda.py`、`train_phase1_charencoder_cuda.py` 模块顶层完全兼容重导出 14 个符号；
  - 删除 `dev/` (50 个补丁脚本) 与重复的 `cloud_scripts/`；将 `designs/`, `docs/`, `plan_ablation.md` 归仓 `$META_DIR/{design/deprecated,docs}`，清理 `embs_cache/` 并加入 `.gitignore`；统一 `legacy/`（72 个退役文件）；抢救 10 个核心回归单测迁入受 Git 追踪的 `tests/`，配置归位至 `configs/`（根目录保留 `dataset_config.json`）。
  - 子模块零改动：`git -C training/core status --short` 与 `git -C gemma_prosthesis status --short` 均为空。
- **质量与静态检查**：
  - `.venv/bin/python -m py_compile` 编译 77 个现役 `.py` 文件 -> `0` 错误；
  - 全仓 AST + 正则旧导入扫描（含 `notebooks/*.ipynb`）-> `0` 残留旧导入；
  - 所有 14 个 `training/infra` 重导出符号及 26 个现役非 MLX 模块/训练脚本导入验证通过。
- **回归测试实测（`HF_HUB_OFFLINE=1`）**：
  - 直接全绿（`exit 0`，8/11）：
    - `tests/test_phase0_v3_god_manifold.py` (5/5 通过, 240-step Loss `1.3997`, ReconCos `0.907`)
    - `tests/test_phase0_v4_hierarchical_god.py` (4/4 通过, 40-step final_loss `1.7714`, `max_diff=0.00e+00`)
    - `tests/test_phase1_v2_dual_head_charencoder.py` (Main Tab 真机 Metal 运行通过: `3/3`, `PR=31.77/32`, `z_god_cos=0.9982`, PyTorch/MLX diff `0.0e+00`)
    - `tests/test_phase4_5_dual_space_bridge.py` (`4/4` 通过, `sem_cos=0.9982`, `thought_cos=0.9944`)
    - `tests/test_plan_b_broca_left_brain.py` (`4 tests OK`, `2.703s`)
    - `tests/test_plan_b_wave_flow.py` (`4 tests OK`, `20.117s`)
    - `tests/test_task_067_unified_sources.py` (`18 tests OK`, `2.261s`)
    - `tests/test_task_070_phase1_v2_colab_ready.py` (`6 tests OK`, `0.711s`)
  - 既有历史遗留失败（非本次重整引入，内部与重整/迁移相关的兼容项均验证通过）：
    - `model/phase5_bicameral_right_brain.py` (L4769 FP32 Legendre round-trip 误差 `1.526e-05` 略超紧阈值 `1e-5`)
    - `tests/test_phase0_v3_embedding_only_and_autoresume.py` (#067 Notebook cell 数变更为 8 及默认 source=`ms` 导致旧测试断言过时；其 `test_multi_emb_dataloader_embedding_only` 与 `test_checkpoint_autoresume_prune_and_manifold_stats` 直接调用通过)
    - `tests/test_task_064_hf_and_mount_guard.py` (#067 默认 source=`ms` 导致旧流式测试触发 ModelScope；其 Mount Guard / HF 镜像 / zero-RAM npz 校验 / migrate 4 组函数直接调用全部通过)
- **磁盘审计结果（只读，未删除任何本地大缓存）**：
  - `checkpoints/` 合计 `31G`（含早期 `phase2_1_decoder` 12G、`phase3_1_latefusion` 7.8G、`phase3_2_crossattn` 3.8G、`run` 3.7G、`phase3_1_2_crossattn` 1.5G、`phase2_2_conv` 1.1G、`p0_v2_step_202913` + `.zip` 557M），`wandb/` `44M`，`dev_tests/` `40M`（含 `mamba-mlx-test` 21M、`mlx-examples` 19M）。

### Delivery Trace
- **Commit SHA**: `8eea137` (`feat(phase0-v4): add MUVERA+SONAR v4 pipeline, Colab notebook, and phase-prefixed repo layout (#082, #083, #084)`)
- **Push Target**: `origin/main` (`28b3c81..8eea137`)
- **Working Tree**: clean (submodules untouched)
