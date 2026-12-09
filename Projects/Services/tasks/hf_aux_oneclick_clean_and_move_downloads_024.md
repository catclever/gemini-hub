---
id: hf_aux_oneclick_clean_and_move_downloads_024
title: Move downloads to HF aux caches, remove empty dirs on clean, and add one-click
  safe cleanup
status: completed
priority: medium
tags:
- feature
- backend
- frontend
session: conversation://7df04cd0-5a45-463f-9d23-9f5f623bff7c
---

## 背景与需求
1. 将 `HF/datasets/downloads/` 从 `HF/datasets/ Arrow 数据缓存` 列表移入 `HF 辅助缓存` 模块管理与统计，使 Arrow 列表仅保留真正的数据集缓存（不混入 `downloads`），同时确保 `storage_stats` 体积不重算、不漏算。
2. 清理辅助缓存（`xet_logs`、`offload_cache`、`datasets_downloads`、`modules_all`）时连同目标缓存目录结构一起删除（`shutil.rmtree`），不再保留空文件夹壳。
3. 在 `HF 辅助缓存` 卡片右上角新增 **「一键清理」** 按钮及后端 `target="safe_all"`，按顺序清理 `xet_logs`、`modules_pycache`、`offload_cache`、`datasets_downloads`、`datasets_locks`，严格 **保留 `modules/` 自定义脚本源码**（`transformers_modules` / `datasets_modules`）。

## 验收标准
- `Arrow 数据缓存` 列表不含 `downloads`，`HF 辅助缓存` 展示 `datasets/downloads/` 条目；
- `clean_hf_aux_cache` 清理目录型目标后 `os.path.exists(target_dir)` 为 `False`；
- `safe_all` 一键清理后上述 5 项均已清除，且 `modules/transformers_modules` 与 `modules/datasets_modules` 源码完好保留；
- 单测全部通过且前端 JS/HTML 校验无误。

## 验证结论

### 1. 质量验证（Quality Verification）
- **单测执行（由 dev 子代理在合并前执行 1 次并复用）**：`/Users/kael/Library/Services/hf-model-manager/.venv/bin/python -m py_compile` + `/Users/kael/.gemini/antigravity/brain/4dabc389-d478-4ea4-9d53-fe9ec517ecfe/test_task_024.py` → **`6/6 passed in 0.083s`**（覆盖 `downloads` 迁移至辅助缓存、`clean_hf_aux_cache` 移除目录本身、`safe_all` 一键清理保留 `modules/` 自定义脚本源码、路径穿越/软链接拦截、`node --check` 与 HTML 标签配平检查）。
- **合并后编译检查**：`/Users/kael/Library/Services/hf-model-manager/.venv/bin/python -m py_compile /Users/kael/Library/Services/hf-model-manager/main.py` → exit `0`。
- **合并后真实缓存只读回归扫描**（`scratch/verify_live_scan.py` → exit `0`）：
  - `counts.hf_cache`：`21`（仅统计 Arrow 数据集缓存，已排除 `downloads`）；
  - `arrow_datasets`：`21 mac= 3.02 GB pve= 0 KB`；
  - `aux_caches` 新增 `datasets_downloads: 227.36 MB (缓存文件: 131 个)`，`mac.aux_caches_str = 233.71 MB`（无重复/漏计）。

### 2. 交付追踪（Delivery Trace）
- 已由 `merger` 备份 `main.py.bak.pre_024` 与 `static/index.html.bak.pre_024`，并合并覆盖至 `/Users/kael/Library/Services/hf-model-manager/main.py`（SHA-256 `fc680f1b66ad28f8be97a4c99ec0cfd48b4f928422ff93023f32142ab95b30cd`）和 `/Users/kael/Library/Services/hf-model-manager/static/index.html`（SHA-256 `7be52317dc8ea4c99781418baffb6047c32b977ae1bb63ff86235d0db8d0dbd4`），临时草稿已删除。
- **待用户验证**：重启 `.venv/bin/python main.py` 并刷新浏览器页面后验证「一键清理」与 Arrow/辅助缓存视图。
