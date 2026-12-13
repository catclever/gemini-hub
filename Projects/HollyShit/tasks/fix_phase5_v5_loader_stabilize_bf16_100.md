---
id: fix_phase5_v5_loader_stabilize_bf16_100
title: '修复 Phase 5 v5 左脑通用加载器补传 stabilize_bf16 参数以兼容 #098 100k safetensors'
status: completed
priority: high
tags:
- phase5
- v5
- bugfix
- safetensors
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# 修复 Phase 5 v5 左脑通用加载器补传 stabilize_bf16 参数以兼容 #098 100k safetensors

## 变更概述
修复 `model/phase5_v5_pure_zgod_right_brain_cuda.py` 中 `load_frozen_simplex_broca_v43` 实例化 `SimplexFlowBrocaV43` 时漏传 `stabilize_bf16` 的问题，确保 `strict=True` 无缝加载 `#098` 100k BF16 稳定版 `.safetensors` 权重：
1. 优先读取 `cfg.get("stabilize_bf16", inferred_stabilize_bf16)`，若缺少 sidecar `_config.json` 时自动通过 `cond_norm.weight` / `kv_norm.weight` / `.sa_q_norm.` 推断 `stabilize_bf16` 并从 `blocks.0.sa_q_norm.weight` 精确推断 `n_heads`；同时将 `stabilize_bf16` 回填至返回 `config` 并传入 `SimplexFlowBrocaV43(..., stabilize_bf16=stabilize_bf16)`。
2. 在 `tests/test_phase5_v5_pure_zgod_right_brain.py` 中补充带 `_config.json` 与裸 `.safetensors` 两种 `stabilize_bf16=True` 严格加载与闭环推演回归断言。

## 验证结论
1. **质量与功能验证**: `HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests/test_phase5_v5_pure_zgod_right_brain.py -v` -> **`5/5 PASSED in 0.557s` (`0 errors`)**（覆盖 `#097` `.pt`、`#098` `stabilize_bf16=False/True` `.safetensors` 及无 config 裸文件自动推断）。
2. **工作区变更**: 修改 `model/phase5_v5_pure_zgod_right_brain_cuda.py` 与 `tests/test_phase5_v5_pure_zgod_right_brain.py`（待用户确认是否提交推送至 `origin/main`）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

- **Git 交付凭证**: Commit `8f16974` (`feat(phase5): add v5 1.6M 100k right-brain production trainer & BF16/loader hardening (#100, #101)`), 已推送至 `origin/main` (`6a125b8..8f16974`)。
