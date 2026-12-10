---
id: colab_gdrive_cache_and_notebook_004
title: 升级 colab_launch.py 支持 GDrive 模型缓存并沉淀 Colab 启动笔记本
status: completed
priority: high
tags:
- cloud-bridge
- colab
- gdrive-cache
session: conversation://48f699ca-11b2-4407-8d17-fcec5c63192f
---

# 升级 colab_launch.py 支持 GDrive 模型缓存并沉淀 Colab 启动笔记本

## 任务目标与背景
升级 `xiaoan_v2/cloud_bridge/colab_launch.py` 并沉淀可复用的 Google Colab Notebook（`xiaoan_v2/cloud_bridge/orion_colab_launcher.ipynb`）：
1. `colab_launch.py` 升级：
   - 支持可选环境变量/Secret `GDRIVE_CACHE_DIR`（如 `/content/drive/MyDrive/xiaoan_models`）：若缓存目录存在对应文件且大小达标，直接顺序拷贝至 `COLAB_RELAY_WORKDIR`（避免 FUSE 随机 mmap 卡顿），否则回退 `aria2c` 下载并按开关 `GDRIVE_CACHE_WRITEBACK=1` 回写缓存；
   - 将 `wait_for_koboldcpp_ready` 默认 `timeout_sec` 从 `420.0` 提升至 `600.0`（覆盖 T4 CPU 视觉暖机耗时）；
   - 保持 `MMPROJ_FILENAME=none` 跳过视觉投影器的纯文本极速启动。
2. `orion_colab_launcher.ipynb` 笔记本沉淀：
   - Cell 1（说明）：Colab Secrets 清单与纯出站 WSS 安全约定；
   - Cell 2（默认注释掉）：首次把 `koboldcpp-linux-x64`、`TheDrummer_Orion-26B-A4B-v1.1-IQ4_XS.gguf` 与 `mmproj` 拉入 Google Drive 的独立下载单元；
   - Cell 3（默认启用）：挂载 Google Drive、默认从 `/content/drive/MyDrive/xiaoan_models` 读取并启动（支持 `ENABLE_VISION` 开关默认 `False` 极速纯文本，需要时改 `True` 开视觉）。
3. 单元测试覆盖 `GDRIVE_CACHE_DIR` 命中/回写与 `600s` 超时默认。

参考 KB：`kb/orion_cloud_bridge_spec.md`、`kb/playbook.md`、`kb/graveyard/colab_koboldcpp_pitfalls.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - 离线合成单测（`dev` 沙盒）：`mcp_server/.venv/bin/python -m unittest -v xiaoan_v2/cloud_bridge/tests/test_colab_launch_cache.py` -> `8 passed, 0 failed`（0.030s）。
  - 合并后全量门禁：`uv run --directory /Users/kael/Projects/xiaoan/xiaoan-tamagotchi/xiaoan_v2/cloud_bridge pytest -q` -> **`16 passed, 0 failed`（0.63s）**（完整覆盖 `test_cloud_bridge.py` + `test_colab_launch_cache.py`，包含 GDrive 缓存命中/回写/损坏重下、600s 超时默认、Notebook 结构与全注释下载格校验）。
- **交付与环境流向**：已由 `merger` 保留备份 `colab_launch.bak.py` 并落盘 `colab_launch.py`、`orion_colab_launcher.ipynb` 与 `tests/test_colab_launch_cache.py`（零 `_task_004` 残留）。
