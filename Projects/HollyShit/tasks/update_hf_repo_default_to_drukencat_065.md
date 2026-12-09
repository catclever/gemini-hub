---
id: update_hf_repo_default_to_drukencat_065
title: 更新 Hugging Face 默认数据仓库为 drukencat/emb_npy
status: completed
priority: medium
tags:
- huggingface
- config
- colab
session: conversation://ce5e032f-64e2-4311-974a-55cddb715c0d
---

# 更新 Hugging Face 默认数据仓库为 drukencat/emb_npy

## 变更概述
将 dataset_config.json、训练脚本与 Colab 笔记本中默认的 Hugging Face 数据仓库路径从 catclever/emb_npy 更新为用户的真实账号 drukencat/emb_npy，并同步 Google Drive。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论

### 1. 质量与功能验证 (Quality & Functional Verification)
- 语法与格式检查：`python3 -m py_compile training/train_phase0_v3_cuda.py training/train_phase1_charencoder_cuda.py scripts/migrate_modelscope_to_hf.py && python3 -m json.tool dataset_config.json > /dev/null && python3 -m json.tool notebooks/HollyShit_Phase0_v3.ipynb > /dev/null` -> `exit code 0`。
- 确认全部默认 Hugging Face 仓库定位由 `catclever/emb_npy` 更新为 `drukencat/emb_npy`，ModelScope 保持 `catclever/emb_npy` 不变。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- Git 提交：`d3a3855` (`fix(config): update default Hugging Face repo id to drukencat/emb_npy`) -> `origin/main`。
- Google Drive 同步：已将最新版 `HollyShit_Phase0_v3.ipynb` 同步至 `/Users/kael/Library/CloudStorage/GoogleDrive-saint.archangel.satan@gmail.com/我的云端硬盘/Colab Notebooks/`。
