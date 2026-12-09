---
id: unified_multi_source_dataloader_gdrive_ms_hf_067
title: 统一多源数据加载器架构（默认 ModelScope + Google Drive 换道按需 + Hugging Face）
status: completed
priority: high
tags:
- dataloader
- gdrive
- modelscope
- huggingface
- colab
session: conversation://ce5e032f-64e2-4311-974a-55cddb715c0d
---

# 统一多源数据加载器架构（默认 ModelScope + Google Drive 换道按需 + Hugging Face）

## 任务目标与背景
在训练脚本和 DataLoader 中统一引入显式 --data_source 参数（默认 ms，支持 gdrive/hf/local）与 --gdrive_dir，并在 Colab 笔记本中提供简明的 --data_source 传参及一键直存云盘单元格。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证 (Quality & Functional Verification)
- 执行命令：`.venv/bin/python3 -m unittest dev_tests/test_task_067_unified_sources.py -v`
- 实测结果：`Ran 11 tests in 0.888s, OK`（全部 11 项用例 100% 通过）：
  1. `test_default_data_source_is_modelscope`: 默认零配置无入参情况下严格使用 `ms`（ModelScope `catclever/emb_npy`）。
  2. `test_gdrive_staging_and_clean_without_modifying_originals`: 验证 `--data_source gdrive` 模式下，DataLoader 将持久分块按需从云盘 staged copy 到本地 NVMe SSD（`cache_dir`），在本地全速消费完后仅清理本地临时缓存，云盘原始分块（2 个分块，10 个 `.npz` 文件）100% 保持完整未受任何改动。
  3. `test_gdrive_missing_dir_raises_filenotfound`: 当 `--data_source gdrive` 传入不存在目录时，第 0 秒明确抛出 `FileNotFoundError` 阻断。
  4. `test_huggingface_data_source`: 验证 `--data_source hf` 模式使用 `HfApi` 进行远端分块探测与按需流式拉取。
  5. `test_local_data_source`: 验证 `--data_source local` 本地文件夹直接读取模式。
  6. `test_modelscope_aliases_normalized`: 验证 `'modelscope'` 别名字符串自动平滑归一化至 `'ms'`。
  7. `test_invalid_data_source_raises_value_error`: 非法源字符串输入抛出 `ValueError`。
  8. `test_assert_colab_drive_mounted`: 校验 Google Drive 挂载硬门禁对 `gdrive_dir` 的严格防护。
  9. `test_phase0_and_phase1_parsers`: 验证 Phase 0 与 Phase 1 CLI 解析器新增的 `--data_source`（默认 `ms`）与 `--gdrive_dir` 参数。
  10. `test_dataset_config_task_067_schema`: 验证 `dataset_config.json` 包含 `default_source: "ms"`、`modelscope_repo_id`、`huggingface_repo_id`、`gdrive_dir` 统一模式。
  11. `test_notebook_task_067_structure_and_ast`: 验证 `HollyShit_Phase0_v3.ipynb` 全单元格 Python AST 语法正确、无多余 UI 交互组件、直接暴露 `DATA_SOURCE = "ms"` 与直存云盘单元格。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- **Git Commit & Push**：`9b8f9b2` (`feat(dataloader): unified multi-source data pipeline with modelscope default and gdrive nvme staging (#067)`) -> `origin/main`。
- **Google Drive 同步**：已将最新版 `HollyShit_Phase0_v3.ipynb` 同步至 `/Users/kael/Library/CloudStorage/GoogleDrive-saint.archangel.satan@gmail.com/我的云端硬盘/Colab Notebooks/`。
