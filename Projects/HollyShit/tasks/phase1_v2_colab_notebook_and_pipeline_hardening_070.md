---
id: phase1_v2_colab_notebook_and_pipeline_hardening_070
title: Phase 1 v2 Colab 训练笔记本构建与断点续训/单块控流/Safetensors 导出全链路加固
status: completed
priority: high
tags:
- feature
- colab
- phase1_v2
- notebook
- checkpoint
session: conversation://6e45ffe9-30c2-4d54-88b7-3eefd7da8f9a
---

# Phase 1 v2 Colab 训练笔记本构建与断点续训/单块控流/Safetensors 导出全链路加固

## 任务目标与背景
构建 Phase 1 v2 Colab 训练笔记本 (notebooks/HollyShit_Phase1_v2.ipynb) 并加固 training/train_phase1_charencoder_cuda.py 与 training/data/alignment_dataloader.py 的云端生产链路：
1. 在 train_phase1_charencoder_cuda.py 实现独立原子 Checkpoint 体系（save_phase1_v2_checkpoint、resolve_latest_phase1_v2_checkpoint、prune_old_phase1_v2_checkpoints），替代会提前触发 sys.exit(0) 的通用 Checkpointer（不改动 training/core 子模块），每次存档同步写出 phase1_charencoder.safetensors、student.safetensors、student.pt、char_subspace_stats.pt、辅助头、optimizer.pt、dataloader.json 与 training_args.json，无缝衔接下游 Translator 与 Phase 4 左脑。
2. 补齐 train_phase1_charencoder_cuda.py 的 --no-prefetch 单块同步控流（disable_chunk_prefetch + load_npz_features_with_repair）、--auto_resume / --resume_from 完整断点续训、--keep_last_ckpts 滚动清理、余弦退火学习率调度（自动按总样本数推导 total_steps）、--p0_ckpt 父目录智能定位（优先 p0_v3_5models_best，回退最新有效 step_*），以及 Parquet 基准文本文件探测与魔搭/HF 自动拉取。
3. 在 alignment_dataloader.py 的 Phase1_ChunkedNpzDataLoader 中，当 embedding_only=False 时将分块边界安全截断在 len(text_chunks) 以内，并对缺失文本池快速报错。
4. 新建 notebooks/HollyShit_Phase1_v2.ipynb（含 Colab 挂载硬门禁、p0_v3 冻结教师校验、Parquet + 云盘 .npz 完整性体检、A100 Batch=1024 / L4 Batch=512 / T4 Batch=256 自适应分档、--save_steps 2000 --keep_last_ckpts 3 --auto_resume，以及收尾导出 charencoder_pt_v2_best 与 flush_and_unmount）。参考：kb/playbook.md、kb/phase0_v3_to_phase5_v5_implementation_and_runbook.md、kb/graveyard/colab_unmounted_drive_and_unassign_trap.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证 (Quality & Functional Verification)
- 语法编译检查：`python3 -m py_compile training/data/alignment_dataloader.py training/train_phase1_charencoder_cuda.py dev_tests/test_task_070_phase1_v2_colab_ready.py` 退出码 `0`。
- 合并后全套单测：`.venv/bin/python3 -m unittest dev_tests/test_task_067_unified_sources.py dev_tests/test_task_070_phase1_v2_colab_ready.py -v` 实测 `Ran 22 tests in 3.300s, OK`（22 项全部一次通过）：
  - `test_phase1_v2_checkpoint_save_resume_prune_and_downstream_safetensors`：验证独立原子存档（`phase1_charencoder.safetensors`、`student.safetensors`、`student.pt`、`char_subspace_stats.pt`、`optimizer.pt`、`dataloader.json`）无 `sys.exit(0)` 截断，`--keep_last_ckpts` 滚动清理正确，且导出的 `phase1_charencoder.safetensors` 可由下游 `load_mlx_safetensors_into_torch` 精确无损还原；
  - `test_resolve_p0_teacher_ckpt_dir_auto_discovery`：验证传入 `checkpoints/p0_v3` 父目录时自动优先解析 `p0_v3_5models_best` 或最高步数 `step_*` 冻结教师；
  - `test_phase1_no_prefetch_sync_iteration_and_parquet_bound_clamping`：验证 `--no-prefetch` 单块同步模式与 `pair_shuffle=True` 连续对保真采样，以及 `.npz` 分块超出 Parquet 子句总数时的逻辑上界安全裁剪；
  - `test_notebook_phase1_v2_structure_and_ast`：验证 `HollyShit_Phase1_v2.ipynb` 8 单元格结构、挂载硬门禁、A100/L4/T4 三档自适应 `Batch`（`1024/512/256`）及全代码格 AST 编译通过。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- Git Commit SHA：`4ffef3d`（`feat(phase1-v2): add colab notebook and harden resume/no-prefetch/safetensors pipeline (#070)`），包含 `notebooks/HollyShit_Phase1_v2.ipynb`、`training/data/alignment_dataloader.py`、`training/train_phase1_charencoder_cuda.py`（未修改 `training/core` 子模块）。
- 远程推送目标：`git push origin main` 已推送至 `https://github.com/catclever/HollyShit.git`（`365dbdd..4ffef3d main -> main`）。
- Google Drive 笔记本同步：已直接写入 `/Users/kael/Library/CloudStorage/GoogleDrive-saint.archangel.satan@gmail.com/我的云端硬盘/Colab Notebooks/HollyShit_Phase1_v2.ipynb`。
