---
id: tier_a_corpus_acquisition_alignment_009
title: Tier-A 语料采集、清洗与多译本对齐管线
status: completed
priority: high
tags:
- data
- corpus
- tier_a
- alignment
session: null
---

# Tier-A 语料采集、清洗与多译本对齐管线（Colab T4 → Google Drive）

## 任务目标与背景
为 Step 1（三道滤网配对）、Step 2（rel_jepa v0 监督信号）、Step 3（B_content 锁定）提供 100% 真人、可复现的 Tier-A 语料与对齐句对。
- 代码位置：`/Users/kael/workbench/magician/alchemy/common/corpus/`（纳入 Git）
- 执行拓扑：Colab **T4 GPU** 在线采集与计算 → 原生与清洗对齐产物直接落盘 Google Drive (`/content/drive/MyDrive/magician/data/tier_a/`)，随后将精简版 JSONL + `DATA_CARD.md` + `qa_audit_report.json` 回传本地 gitignored `alchemy/data/tier_a/` 供 Mac MLX Step 1 / Step 2 使用。
- 评测集决策（2026-11-21 公主拍板）：**不购买付费 NIST08**，评测集改为免费的 `WMT21 en-zh ref A/B` + `《哀希腊》4 公版译本` + `1 部留出公版文学译本`。

## 实施要点
1. **采集（仅合法公开源，零影子图书馆）**：
   - **PKU Paraphrase Bank**（约 51 万句对，Tag: `use="content"`）；
   - **中文圣经多译本**（官话和合本 1919 / 文理和合 / 委办 / 北京官话等公版译本，以及按授权注记的开源研究版，按节号对齐；文白跨版本→`use="content"`，非文白独立白话译本通过 `t2s` 编辑距离检查→`use="style"`）；
   - **公版文学多译本与探针**（译者卒年 ≤1975）：《哀希腊》4 公版译本（梁启超/马君武/苏曼殊/胡适→`use="eval"`，绝不进训练）+ 3–4 部可从公开 UTF-8 源（如 `zh.wikisource.org` / Gutenberg / 公开仓）获取的公版多译本名著（如傅雷/穆木天、林纾/董秋斯、伍光建/李青崖、朱生豪/田汉；以英文原文为枢纽经 Bertalign / BGE-M3 动态规划对齐；留出 1 部作 `use="eval"`）；
   - **WMT21 `en-zh` ref A/B**（`sacrebleu -t wmt21 -l en-zh`→`use="eval"`）。
2. **清洗与过滤**：空白符与控制符规范化，**严格保留** `——`、`……`、`；`、`：` 与句中标点；OpenCC `t2s` 简繁转换后若归一化编辑距离 `< 0.05` 判为单纯简繁转换予以丢弃；硬性拦截已知机翻集（`paws-x`、`chinese-sts-b`、`stsb`）。
3. **BGE-M3 双边过滤与对齐**：T4 `fp16` 批量算 `BAAI/bge-m3` 相似度，双边阈值 `0.68 <= sim <= 0.96`（过低错对齐、过高无文风差）。
4. **Tier-B 本地接口预留**：`alchemy/common/corpus/tier_b_intake.py` 仅读本地 `alchemy/data/private_local/`，强制三检（译者署名与版权页人工确认标志 / 标点 OCR 完整性统计 / `publication_year < 2022`）。
5. **Colab Drive 安全挂载**：使用 `colab_drivemount`（失败则 `[ESCALATE_TO_PARENT]` 提示终端命令），写入前校验 `os.path.ismount('/content/drive')`，停止前 `drive.flush_and_unmount()`（Graveyard #064）。

## 交付验收清单
- [ ] `.gitignore` 覆盖 `alchemy/data/`、`data/tier_a/`、`data/private_local/`、`**/private_local/`（`git check-ignore -v` 验证）
- [ ] `alchemy/common/corpus/` 全套模块及单元测试通过
- [ ] Colab T4 跑通完整管线并落盘 GDrive `/content/drive/MyDrive/magician/data/tier_a/`
- [ ] `DATA_CARD.md`（来源 URL、许可、译者/版本、规模、`use` 分布）与统一 JSONL（`{src_id, text_a, text_b, translator_a, translator_b, work, use, sim}`）回传本地 `alchemy/data/tier_a/`
- [ ] 对齐质量人工/程序抽检（每源 ≥100 对，若不足 100 对则全量列出并注明，报告错对齐率）写入 `qa_audit_report.json`
- [ ] Tier-B 入库脚本 + 三检单元测试通过

## 设计文档
- `docs/multi_translation_corpus_survey.md`；`kb/alchemy_dual_track_architecture.md`（v2.1 §6）

## 验证结论
- **质量验证**：
  - `dev` B 单测验收：`/Users/kael/workbench/magician/alchemy/.venv/bin/pytest -v alchemy/common/corpus/tests/test_corpus.py` -> `29 passed in 0.14s`（未重复执行）。
  - Colab T4（`magician_tier_a_009`）全量管线执行通过（`RUNNER_EXIT_CODE: 0`）：共保留 **871,436 对**（`content: 466,376`、`style: 403,995`、`eval: 1,065`；BGE-M3 双边过滤 `[0.68, 0.96]`；严禁机翻集已排除）：
    - `bible`（11 译本）：保留 **482,749** 对（原始 517,641；100 条抽检 `flag_counts: {}`，0% 标错）；
    - `pku_paraphrase_bank`：保留 **387,622** 对（原始 489,292；100 条抽检 `{'extreme_length_ratio': 2}`，2% 标异常长度比）；
    - `wmt21_en_zh`（`eval`）：保留 **1,002** 对（`trivial_conversion_rate=0.0`；100 条抽检 `{'low_sim': 4, 'digit_mismatch': 8, 'high_sim': 4, 'extreme_length_ratio': 1}`）；
    - `literary:three_musketeers`（`eval`）：保留 **63** 对（伍光建 vs 李青崖），但 QA 报告全部 63 对触发 `low_sim`、53 对触发 `extreme_length_ratio`（1907 年文言意译粒度差异大，评测建议以 `WMT21` 为主基线）；
    - *诚实说明已知缺口*：`byron_isles_of_greece`（《哀希腊》）因 Wikisource 仅抓到 `{'马君武': 16}` 返回 `0` 对（`unavailable`）；`literary:eugenie_grandet`（50 对）全数 `< 0.68` 被过滤。
  - `.gitignore` 防护实测：`git check-ignore -v alchemy/data/tier_a/DATA_CARD.md alchemy/data/private_local/book.epub` -> exit `0`（命中 `.gitignore:30:alchemy/data/`）。
- **交付轨迹**：
  - 源码基线已合并至 `alchemy/common/corpus/{__init__.py,schema.py,cleaners.py,tier_b_intake.py,colab_tier_a_runner.py}` 及 `tests/test_corpus.py`（待用户验收后统一 commit）。
  - 全量产物已落盘 Google Drive（`/content/drive/MyDrive/magician/data/tier_a/`），6 份精简导出文件已字节一致下载至本机 gitignored 目录 `alchemy/data/tier_a/`（总计约 126 MB；`gzip` 校验行数分别为 `871,436` / `466,376` / `403,995` / `1,065`；Mac 磁盘剩余 `34 Gi`）。
  - 顺带模型预缓存情况：`mlx-community/Qwen3.5-9B-MLX-8bit`（Instruct）已确认写入 Google Drive `/MyDrive/magician/models/Qwen3.5-9B-MLX-8bit`（13 个文件、`10,453,446,077` 字节 / `9.736 GiB`）；`mlx-community/Qwen3.5-9B-8bit`（Base）在 Mac 休眠（`10:54–13:08`）前下载至 77%，随后 Colab 服务端回收了 `magician_tier_a_009`（当前活跃算力 `0`、`0.00/hr`、余额 `1608.15` CU），需用户在 Drive 网页确认 Base 是否已写完整或另起轻量 Colab 补齐校验。

- Git 归档提交：Commit `ed82708`（13 files，源码已纳入 `main`，`alchemy/data/` 由 `.gitignore` 严格隔离）。
