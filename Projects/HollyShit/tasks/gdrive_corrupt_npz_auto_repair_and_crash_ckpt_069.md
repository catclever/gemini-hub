---
id: gdrive_corrupt_npz_auto_repair_and_crash_ckpt_069
title: Google Drive 损坏 .npz 分块自动远端自愈、启动前完整性体检与异常紧急存盘守卫
status: completed
priority: high
tags:
- bugfix
- dataloader
- gdrive
- self-healing
- checkpoint
session: conversation://6e45ffe9-30c2-4d54-88b7-3eefd7da8f9a
---

# Google Drive 损坏 .npz 分块自动远端自愈、启动前完整性体检与异常紧急存盘守卫

## 任务目标与背景
修复 Google Drive 模式下 .npz 分块截断损坏导致的 BadZipFile ('File is not a zip file') 崩溃与中途异常丢步问题：
1. 在 training/data/alignment_dataloader.py 新增零内存头部/ZIP中央目录校验器 validate_npz_archive / is_valid_npz_archive，以及在线远端自愈函数 repair_gdrive_chunk_from_remote（当 gdrive 分块缺失或校验/解压损坏时，自动从 ModelScope catclever/emb_npy 或备用 Hugging Face drunkencat/emb_npy 重新拉取该单块，校验通过后通过 .repair_tmp + os.replace 原子回写修复 Google Drive 坏文件并暂存至本地 NVMe）。
2. 将校验与在线自愈统一接入 Phase1_ChunkedNpzDataLoader._prefetch_worker、train_phase0_v3_cuda.py（_resolve_npz_path 与 load_npz_features_with_repair）及 train_phase1_charencoder_cuda.py（_resolve_npz_path），同时支持对单教师缺失分块的自动补齐队列。
3. 在 train_phase0_v3_cuda.py 与 train_phase1_charencoder_cuda.py 增加非预期 Exception 异常兜底紧急存盘守卫（global_step > 0 时保存 emergency checkpoint 后再抛出异常），防止意外错误丢失已训练步数。
4. 更新 notebooks/HollyShit_Phase0_v3.ipynb：Cell 4 启动前对云盘全量分块执行毫秒级 validate_npz_archive 体检并自动修复截断坏包；Cell 5 下载跳过判据升级为 is_valid_npz_archive；Cell 6 将 --save_steps 从 5000 加密为 2000（保留 --keep_last_ckpts 3）。参考：kb/playbook.md 与 kb/graveyard/colab_unmounted_drive_and_unassign_trap.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证 (Quality & Functional Verification)
- 语法与模块编译检查：`python3 -m py_compile training/data/alignment_dataloader.py training/train_phase0_v3_cuda.py training/train_phase1_charencoder_cuda.py dev_tests/test_task_067_unified_sources.py` 退出码 `0`。
- 合并后全套单测：`.venv/bin/python3 -m unittest dev_tests/test_task_067_unified_sources.py -v` 实测 `Ran 18 tests in 2.378s, OK`（18 项全部通过）：
  - `test_validate_npz_archive_catches_truncated_and_corrupt_files`：验证零内存 `< 5 MB` 校验器准确拦截截断无尾部目录包、缺 `features.npy` 成员包及 0 字节文件；
  - `test_gdrive_corrupt_chunk_online_self_healing_sync_no_prefetch`：精准复现 Step 2260 `gte_qwen` 截断包场景，验证 `--no-prefetch` 路由自动从远端拉取并通过 `.repair_*.tmp + os.replace` 原地原子修复云盘文件、无残留临时文件、其余健康文件 `size/mtime` 100% 未改动；
  - `test_gdrive_corrupt_chunk_hf_fallback_when_ms_fails`：验证 ModelScope 不可用时无缝回退 Hugging Face `drunkencat/emb_npy` 自愈；
  - `test_gdrive_single_teacher_missing_chunk_union_auto_heal`：验证单教师缺失分块自动进入并集自愈队列补齐。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- Git Commit SHA：`365dbdd`（`fix(dataloader): auto-heal corrupt gdrive npz chunks and add crash checkpoint guard (#069)`），包含 4 个受控文件（`notebooks/HollyShit_Phase0_v3.ipynb`、`training/data/alignment_dataloader.py`、`training/train_phase0_v3_cuda.py`、`training/train_phase1_charencoder_cuda.py`）。
- 远程推送目标：`git push origin main` 已推送至 `https://github.com/catclever/HollyShit.git`（`6d7e2cb..365dbdd main -> main`）。
- Google Drive 笔记本同步：已覆盖同步至 `/Users/kael/Library/CloudStorage/GoogleDrive-saint.archangel.satan@gmail.com/我的云端硬盘/Colab Notebooks/HollyShit_Phase0_v3.ipynb`。
