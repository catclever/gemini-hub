---
id: fix_hf_manager_transfer_safety_and_cleanup_014
title: 修复 HF Model Manager 取消传输误删源目录及 rsync 残留清理问题
status: completed
priority: high
tags:
- hf-model-manager
- bugfix
- rsync
session: conversation://7df04cd0-5a45-463f-9d23-9f5f623bff7c
---

# 修复 HF Model Manager 取消传输误删源目录及 rsync 残留清理问题

## 任务目标与背景
修复 HF Model Manager 传输与清理缺陷 (main.py)：
1. 修复 cancel_action 与 run_rsync_with_progress / execute_transfer 的高危误删 Bug：手动取消传输时必须中断执行流（抛出 CancelledError 或专用中断控制），严禁跳过非零退出码进而执行 shutil.rmtree(mac_folder)，且不得将状态覆写为 completed。
2. 修复 rsync 参数与兼容性：检测并使用支持 --info=progress2 的 rsync（优先 /opt/homebrew/bin/rsync 或 /usr/local/bin/rsync），否则回退到 --progress 并兼容解析两类进度输出；加上 --copy-unsafe-links（处理 HF/hub/blobs 外部共享软链接）、--delete（仅针对同步目录内清理残留，确保源路径无多余斜杠/远端目标为 <pve_base>/<folder_name>）、--exclude=*.incomplete、--exclude=.DS_Store、--exclude=.locks/；在所有 ssh 调用补全 BatchMode=yes 与 ConnectTimeout，且 delete_remote / transfer 前严格校验 pve_base 非空，防止拼接 rm -rf '/' 风险。
3. 清理/排除 .incomplete 残留：传输时排除 *.incomplete，并新增安全的清理动作（如 clean_incomplete，只清理当前模型 blobs/*.incomplete 与 .DS_Store）。
4. 仅修改 main.py（通过 _task_xxx 草稿文件），严禁触碰全局日志持久化或前端错误日志面板。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证 (单测单次执行)**:
   - 命令: `cd /Users/kael/.gemini/antigravity/brain/08984b32-697b-49a8-ac59-0ea2c4932250 && /Users/kael/Library/Services/hf-model-manager/.venv/bin/python -m py_compile /Users/kael/Library/Services/hf-model-manager/main_task_fix_hf_manager_transfer_safety_and_cleanup_014.py && /Users/kael/Library/Services/hf-model-manager/.venv/bin/python -m unittest -v test_task_014.py`
   - 实测结果: Exit code `0`，`Ran 15 tests in 0.209s, OK`（15 passed, 0 failed；mock 隔离测试覆盖并发/竞态取消保留源目录、`rsync` 非零退出保留源目录、GNU/openrsync 进度解析、`--copy-unsafe-links`/`--delete`/`--exclude=*.incomplete`、SSH 参数与空路径拦截、`POST /api/cleanup_incomplete`）。
2. **交付与合并追踪**:
   - 已备份原文件至 `/Users/kael/Library/Services/hf-model-manager/main.py.bak.pre_014`（SHA-256 `401180c20e9f1069ba5908a6ae950e0becd33fb50b4710a63c6eef92ec4d8285`），并合并更新 `/Users/kael/Library/Services/hf-model-manager/main.py`（1,882 lines, SHA-256 `874242897d0e561d153f33e146802da5736cb8867e7bb082d02dc3a9a85bce4d`，`cmp -s` 逐字节校验一致，草稿已删除）。
