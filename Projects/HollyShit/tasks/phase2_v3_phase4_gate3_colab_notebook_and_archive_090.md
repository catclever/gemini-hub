---
id: phase2_v3_phase4_gate3_colab_notebook_and_archive_090
title: 归档老版 Phase 4 笔记本、新建 Phase 2 v3 + Phase 4 门禁 3 整合笔记本并同步 50k 语料
status: completed
priority: high
tags:
- colab-notebook
- phase2-v3
- phase4-v3
- archive
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# 归档老版 Phase 4 笔记本、新建 Phase 2 v3 + Phase 4 门禁 3 整合笔记本并同步 50k 语料

## 任务目标与背景
整理归档云盘老版 `Hollyshit_phase4_mix.ipynb` 至 `Colab Notebooks/Archive/HollyShit/2026-11-09_HollyShit_Phase2_Phase4_v1_HiPPO_Mix_Legacy.ipynb`（首格补充详细归档说明）；新建二合一 Colab 笔记本 `notebooks/HollyShit_Phase2_v3_and_Phase4_Gate3.ipynb`（含 `#064` 挂载硬门禁、A100/L4/T4 分档、Step 3 Phase 2 v3 声带封存 + Step 4 门禁 3 全息左脑 50k 消融 + 安全刷盘退机）及离线 AST/结构单测 `tests/test_phase2_phase4_v3_notebook.py`；同步新笔记本与 `corpus_planb_50k.jsonl` (16 MB) 至 Google Drive 并推送至 `main`。

### 目标文件
- 仓库新增：`notebooks/HollyShit_Phase2_v3_and_Phase4_Gate3.ipynb`、`tests/test_phase2_phase4_v3_notebook.py`
- 云盘归档：`Colab Notebooks/Archive/HollyShit/2026-11-09_HollyShit_Phase2_Phase4_v1_HiPPO_Mix_Legacy.ipynb`
- 云盘同步：`Colab Notebooks/HollyShit_Phase2_v3_and_Phase4_Gate3.ipynb`、`hollyshit/data/corpus_planb_50k.jsonl`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证（Track 1）**：
  - 离线单测：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_phase2_phase4_v3_notebook.py` -> **6/6 tests PASSED（exit code 0）**：
    - `nbformat=4` 合法 JSON 与 9 格结构校验通过；
    - 8 个代码格全部为纯 Python `ast.parse` 合法代码（零 `%`/`!` Colab magic）；
    - 13 个 Phase 2 CLI 参数与 11 个 Phase 4 CLI 参数与实时 `argparse` 定义 100% 对齐；
    - Phase 2 OOM 安全上限（`P2_MAX_SAMPLES=250000`, `P2_MAX_STEPS=6000`）与 Graveyard `#064` 挂载守卫、`drive.flush_and_unmount()` 未吞异常、受保护 `runtime.unassign()`、零 `rm -rf` 全部通过。
- **交付与环境流向（Track 2）**：
  - 云盘归档完成：`Colab Notebooks/Hollyshit_phase4_mix.ipynb` -> `Colab Notebooks/Archive/HollyShit/2026-11-09_HollyShit_Phase2_Phase4_v1_HiPPO_Mix_Legacy.ipynb`（首格新增归档原因 Markdown 备注，`9 -> 10 cells`，`629,342 bytes`，原根目录旧文件已清理）。
  - 云盘 50k 语料同步完成：`hollyshit/data/corpus_planb_50k.jsonl`（`16,292,300 bytes`，SHA-256 `601016bf6e9da39f...` 逐字节校验一致）。
  - 新笔记本双端同步：`notebooks/HollyShit_Phase2_v3_and_Phase4_Gate3.ipynb`（`44,346 bytes`）已 `cmp -s` 逐字节同步至 Google Drive `Colab Notebooks/HollyShit_Phase2_v3_and_Phase4_Gate3.ipynb`，并随单测提交推送至 `origin/main`（Commit `ed2eb58`）。
