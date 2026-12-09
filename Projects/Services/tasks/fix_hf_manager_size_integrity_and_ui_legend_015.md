---
id: fix_hf_manager_size_integrity_and_ui_legend_015
title: 修复 HF Model Manager 模型体积统计、空壳/稀疏/重复检测与前端警示区分
status: completed
priority: high
tags:
- hf-model-manager
- bugfix
- ui
session: conversation://7df04cd0-5a45-463f-9d23-9f5f623bff7c
---

# 修复 HF Model Manager 模型体积统计、空壳/稀疏/重复检测与前端警示区分

## 任务目标与背景
修复 HF Model Manager 大小统计、模型完整性校验与前端警示区分 (main.py + static/index.html，依赖 Task A 合并后再执行)：
1. 精确体积统计 (main.py get_dir_size / scan_local / get_local_category_size)：递归遍历按真实文件 (st_dev, st_ino) 去重，正确跟随指向 HF/hub/blobs/ 的外部共享软链接（避免 snapshots->blobs 双重计算，也不漏算外部共享权重），并按实际磁盘分配块 (st_blocks * 512 // 1024) 计算本地占用。
2. 全面模型完整性与重复/残缺检测 (main.py check_local_integrity)：递归扫描 snapshots/（支持如 gemma-4-saes 多层子目录），识别无权重空壳（仅 config/tokenizer/README，无 .safetensors/.bin/.pt/.pth/.gguf/.onnx 等权重）、稀疏未落盘文件（st_blocks * 512 < st_size * 0.9，如 owlvit-base-patch32）、零字节或疑似错误占位文件、损坏的 *.index.json（不再静默吞异常）、blobs/*.incomplete、孤儿未引用 blob、以及多 snapshot revision / 双格式重复权重信息。
3. 前端颜色与残缺区分 (static/index.html)：不完整的模型/空壳禁止显示健康绿色（改为醒目警示样式），在列表工具栏或头部增加简洁清晰的颜色图例（近期活跃/长期冷却/异常残缺）；升级模型完整性诊断弹窗以展示无权重空壳、稀疏文件（预期大小 vs 实际落盘）、重复/冗余分片说明，并提供一键清理 *.incomplete 残留按钮。
4. 不实现持久化错误日志文件、原始 stderr 采集或前端错误日志面板。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证 (单测单次执行)**:
   - 草稿验证命令: `/Users/kael/Library/Services/hf-model-manager/.venv/bin/python -m py_compile /Users/kael/Library/Services/hf-model-manager/main_task_fix_hf_manager_size_integrity_and_ui_legend_015.py && /Users/kael/Library/Services/hf-model-manager/.venv/bin/python /Users/kael/.gemini/antigravity/brain/514c2fcf-40e7-4b6d-8aea-6ab93b4e1ea7/test_task_015.py` -> Exit code `0`, `Ran 4 tests in 0.204s, OK`（4 passed, 0 failed，含 `node --check` 校验前端 JS 与 HTML 标签平衡）。
   - 合并后单次编译门禁 (`[POST_MERGE_TEST_REQUIRED]`): `/Users/kael/Library/Services/hf-model-manager/.venv/bin/python -m py_compile /Users/kael/Library/Services/hf-model-manager/main.py` -> Exit code `0`。
2. **交付与合并追踪**:
   - 已备份原文件至 `/Users/kael/Library/Services/hf-model-manager/main.py.bak.pre_015` 和 `/Users/kael/Library/Services/hf-model-manager/static/index.html.bak.pre_015`。
   - 已合并更新 `/Users/kael/Library/Services/hf-model-manager/main.py`（SHA-256 `ad9b9a6ac657755da82fd7493c9cd7ea91172230501dbfded59986d4a9d157ba`）与 `/Users/kael/Library/Services/hf-model-manager/static/index.html`（SHA-256 `a3b59b84fa8946f302c9b816fef8ded29698959be82b0eb5862e88d718a3ccc0`），`cmp -s` 逐字节校验一致，草稿已删除。
