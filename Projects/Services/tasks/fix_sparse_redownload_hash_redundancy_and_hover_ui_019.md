---
id: fix_sparse_redownload_hash_redundancy_and_hover_ui_019
title: 优化大小悬浮时间展示、未落盘/中断/多格式分色、快速重下及哈希去重校验
status: completed
priority: high
tags:
- hf-model-manager
- ui
- sparse-redownload
session: conversation://7df04cd0-5a45-463f-9d23-9f5f623bff7c
---

# 优化大小悬浮时间展示、未落盘/中断/多格式分色、快速重下及哈希去重校验

## 任务目标与背景
前端交互区分与未落盘重下优化 (main.py + static/index.html)：
1. 活跃时间仅在鼠标悬浮到 MAC 大小徽章时展示（且大小悬浮仅显示时间，不再混入诊断信息）；所有诊断与冗余详情均移至仓库名后不同颜色的图标悬浮及弹窗中展示。
2. 彻底区分异常颜色：未落盘 (model_sparse) 用紫色、中断残留 (download_interrupted) 用橙色、缺失损坏用玫瑰红、无权重空壳用琥珀黄。
3. 为未落盘模型增加快速操作按钮「删除」和「重新下载」；后端新增 action='redownload_local'，清理稀疏残片后调用系统 hf download --force-download 重新拉取（支持进度与取消）。
4. 冗余检测 (has_redundant) 仅检查哈希一致的重复分片（同哈希 .incomplete 或同 SHA-256 实体副本），不再因多版本软链接误报；多重权重格式拆分为独立字段 has_multi_format，用青色图标单独提示。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 追加调整（用户补充要求）
5. **精简有快速操作的提示信息**：在 `showIntegrityModal` 中，凡是已有快速操作按钮的状态（`model_sparse` 未落盘、`download_interrupted` 中断残留，以及同哈希冗余 `has_redundant`），**不再展示冗长的“💡 建议与指引”段落**。
6. **同哈希冗余快速清理**：新增 `cleanup_redundant_files` 与 `POST /api/cleanup_redundant`（清理同哈希 `.incomplete` 残留，或对同 SHA-256 多份实体副本仅保留被 `snapshots/` 引用的规范副本、重指向受影响软链接并删除冗余副本）；前端在 `redundant_info` 区块提供一键「清理冗余副本」按钮。

## 验证结论

### 1. 质量验证（Quality Verification）
- **单测执行（由 dev 子代理在合并前执行 1 次并复用）**：`/Users/kael/Library/Services/hf-model-manager/.venv/bin/python /Users/kael/.gemini/antigravity/brain/4dabc389-d478-4ea4-9d53-fe9ec517ecfe/test_task_019.py` → `10/10 passed in 0.093s`；前端 `node --check` 与 HTML 标签配平校验通过。
- **合并后语法编译**：`/Users/kael/Library/Services/hf-model-manager/.venv/bin/python -m py_compile /Users/kael/Library/Services/hf-model-manager/main.py` → exit `0`。
- **合并后真实缓存只读回归扫描**（`scratch/verify_live_scan.py` → exit `0`）：
  - `models--BAAI--bge-large-zh-v1.5`：`complete=True`, `has_redundant=False`, `has_multi_format=True`（`['同时存在多种权重格式 (pytorch_bin, safetensors)']`）
  - `models--Qwen--Qwen2.5-7B-Instruct`：`complete=True`, `has_redundant=False`, `has_multi_format=False`
  - `models--Qwen--SAE-Res-Qwen3-8B-Base-W64K-L0_50`：`status=download_interrupted`, `has_redundant=True`（命中同哈希 `.incomplete` 冗余提示）
  - `models--google--owlvit-base-patch32`：`status=model_sparse`, `sparse=1`

### 2. 交付追踪（Delivery Trace）
- 已由 `merger` 备份 `main.py.bak.pre_019` 与 `static/index.html.bak.pre_019`，并将 `_019` 草稿合并覆盖至 `/Users/kael/Library/Services/hf-model-manager/main.py`（SHA-256 `ff0f8a9e090691178a51bc9746468ca2ce8c0d986de15d2400b739dd88cff4cb`）和 `/Users/kael/Library/Services/hf-model-manager/static/index.html`（SHA-256 `73563a3ce8f57a2ae5e44859c9ce711ae2b9ff5598424a77f8a2e1111e1adc8e`），临时草稿已清理。
- **待用户验证**：端口 `8000` 需用户手动重启 `.venv/bin/python main.py` 使新后端接口（`/api/cleanup_redundant`、`redownload_local` 等）与最新前端生效，并在浏览器确认后完成最终验收。
