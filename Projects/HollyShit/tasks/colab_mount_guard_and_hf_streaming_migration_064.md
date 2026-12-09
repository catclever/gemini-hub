---
id: colab_mount_guard_and_hf_streaming_migration_064
title: Colab 挂载硬门禁、Hugging Face 双源高速流式加载与魔搭云对云迁移管线
status: completed
priority: high
tags:
- phase0_v3
- colab
- huggingface
- dataloader
- checkpoint-safety
session: conversation://ce5e032f-64e2-4311-974a-55cddb715c0d
---

# Colab 挂载硬门禁、Hugging Face 双源高速流式加载与魔搭云对云迁移管线

## 任务目标与背景
根治 Colab 未挂载 `/content/drive` 静默写本地临时盘与收尾销毁丢权重漏洞，并打通 ModelScope -> Hugging Face Hub 云对云五师分块迁移及 `Phase1_ChunkedNpzDataLoader` 高速流式加载：
1. 在 `training/data/alignment_dataloader.py` (`Phase1_ChunkedNpzDataLoader`) 与 `dataset_config.json` 中原生新增 `hf_repo_id` (`huggingface_repo_id`) 流式探测与按需下载支持（优先 `hf_repo_id`，兼容 `ms_repo_id` 与本地 `local_npz_dir`，通过 `local_dir` / `realpath` 彻底清理已消费 `.npz` 缓存防止 `blobs/` 堆积）。
2. 在 `training/train_phase0_v3_cuda.py` 与 `training/train_phase1_charencoder_cuda.py` 中新增 `assert_colab_drive_mounted` 硬门禁（同时校验 `abspath` 与 `realpath` 软链接，未挂载第 0 秒抛 `RuntimeError`）、补齐 Phase 1 v2 自动 `bf16` AMP 支持，并支持可选 `--hf_ckpt_repo` 权重自动同步备份。
3. 新增 `scripts/migrate_modelscope_to_hf.py` 与 `notebooks/HollyShit_Migrate_MS_to_HF.ipynb`（免费 Colab CPU 云对云断点续传迁移，自动创建公开 Dataset 仓库 `<hf_user>/emb_npy`、`.npz` ZIP 尾部与 NPY 头零内存完整性校验、单宏块原子提交、传完即删缓存）。
4. 升级 `notebooks/HollyShit_Phase0_v3.ipynb`（并同步覆盖 Google Drive `Colab Notebooks/`）：挂载硬自检、自动探测 HF 高速源、补齐 `recon_heads.pt` / `next_clause_head.pt` / `dataloader.json` 导出至 `best`、先 `chdir('/content')` 再安全刷盘且严禁吞异常调用 `runtime.unassign()`。
参考文档：`kb/phase0_v3_to_phase5_v5_implementation_and_runbook.md`, `kb/graveyard/colab_unmounted_drive_and_unassign_trap.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证 (Quality & Functional Verification)
- 执行命令：`/Users/kael/workbench/HollyShit/.venv/bin/python3 /Users/kael/workbench/HollyShit/dev_tests/test_task_064_hf_and_mount_guard.py`
- 实测结果：`exit code 0`（6 大测试套件全数通过）：
  1. **Colab 挂载硬门禁**：直连路径、有效软链接、相对软链接与悬空父级软链接指向未挂载 `/content/drive` 时全部精准触发 `RuntimeError` 拦截，模拟挂载态及普通本地目录正常放行。
  2. **HF 高速流式与零泄漏清理**：`Phase1_ChunkedNpzDataLoader` 按 `hf_repo_id -> ms_repo_id -> local_npz_dir` 优先级探测分块；跨 Epoch 异步预取关闭与 `snapshots -> blobs` 真实文件原子移动实现 `0` 残留文件泄漏；实测兼容本地 `embs/catclever/emb_npy`（`500,000` 条五师对齐特征）。
  3. **HF 异地权重双备份与 AMP 自适应**：`mirror_checkpoint_to_hf_hub` 成功推送 `p0_v3` / `p1_v2` 检查点并在模拟 `502` 异常下容错不中断训练；`train_phase1_charencoder_cuda.py` 补齐 Ampere+ 自动 `bf16` 混合精度。
  4. **零内存 `.npz` 归档头校验 (`validate_npz_archive`)**：拦截截断归档与缺失键文件，并对本地全部 5 个真实生产 `.npz`（合计 `8.5 GB`）在 `< 0.2s` 内完成零解压校验。
  5. **魔搭 -> HF 云对云断点续传迁移**：验证已完成宏分块秒级跳过、损坏下载重试自愈、单宏块（5 文件）单次原子 `create_commit` 与本地暂存目录即时清空。
  6. **配置与双 Colab 笔记本静态审计**：`dataset_config.json`、`HollyShit_Migrate_MS_to_HF.ipynb` 与 `HollyShit_Phase0_v3.ipynb` 通过 JSON Schema 与全单元格 Python AST 编译检查。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- **Git Commit & Push**：`2b4eff7` (`feat(colab-hf): enforce colab drive mount guard and add huggingface streaming & migration (#064)`) -> `origin/main` (`bb8e8ba..2b4eff7`)。
- **Google Drive 同步**：已将 `HollyShit_Migrate_MS_to_HF.ipynb` 与 `HollyShit_Phase0_v3.ipynb` 同步覆盖至 `/Users/kael/Library/CloudStorage/GoogleDrive-saint.archangel.satan@gmail.com/我的云端硬盘/Colab Notebooks/`。
