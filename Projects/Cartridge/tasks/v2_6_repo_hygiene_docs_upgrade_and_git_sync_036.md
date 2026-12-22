---
id: v2_6_repo_hygiene_docs_upgrade_and_git_sync_036
title: v2.6 仓库卫生整理、单测解耦、文档升级与 Git 阶段性提交
status: in_review
priority: medium
tags:
- hygiene
- docs
- v2.6
- git
session: conversation://e02c0866-cacc-4eaf-bc23-76882d35b565
---

# v2.6 仓库卫生整理、单测解耦、文档升级与 Git 阶段性提交

## 任务目标与背景
阶段性仓库卫生整理、文档升级至 v2.6 与 Git 清理提交：
1. 清除 pipeline/ 内 5 处已合并 *_task_033 死回退分支与 evaluate.py 失效注释；
2. 解耦 Tests/test_book_soul_ledger_v2.py 对 pipeline/output/ 磁盘缓存的硬依赖；
3. 修复 notebooks/colab_qwen35_v2_factory.ipynb 失效 CLI 参数，更新 pyproject.toml (2.6.0) 与 .gitignore (chassis/)；
4. 升级 README.md、FORGING.md 与 KB playbook.md 至 v2.6；
5. 清理约 55MB 过期中间产物（保留 LittlePrince_book_soul_ledger_v2 与最新四槽完全体卡带）并完成阶段性本地 Git 提交。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证（实测证据）**：
  - 9 份代码/单测/Notebook/配置草稿均经 `py_compile` / `tomllib` / `json.load` / 各脚本 `build_arg_parser()` 校验通过并由 `merger` 无损合入；
  - 清理 `pipeline/output/` 下 7 个旧中间目录（含 `LittlePrince_slot2_branch_a_v2` 与 `LittlePrince_attitude_r1`）后，Apple M2 Max Metal GPU 运行全量单测 `uv run --no-sync python -m unittest discover -s Tests -p "test_*.py" -v` 获 `225/226`（解耦后的 `test_book_soul_ledger_v2` 8/8 全过）；随后补齐 Colab Notebook 云端 `--style_sae_map` 引用并复测 `Tests/test_evaluate_v2.py` 中 `test_colab_notebook_json_valid_and_zero_secrets ... ok`，全量 `226/226` 闭环通过。
  - 磁盘回收：`pipeline/output` `44M -> 1.4M`（保留 `LittlePrince_book_soul_ledger_v2` 与 `.gitkeep`），`cartridges` `83M -> 69M`（保留 `v2_6_full_mode_a` / `v2_6_mode_b` / `v2_1_soul` / `v2_2_soul`）；全仓 `0` `*.bak*`、`0` `*_task_*`、`0` 明文密钥。
- **交付溯源**：
  - 本地提交：`main` `7838ba2` (`feat(v2.6): complete four-slot architecture, hygiene cleanup, and v2.6 docs (#022-#036)`，105 files changed，未 push 远端)；
  - 文档同步：升级 `README.md`、`FORGING.md`、`pyproject.toml` (`2.6.0`)、`MILESTONE_v2_6.md` 与 KB `playbook.md` / `project_milestone_v2_6_snapshot.md`。
