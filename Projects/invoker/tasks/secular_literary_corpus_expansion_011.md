---
id: secular_literary_corpus_expansion_011
title: Tier-A 世俗中文文学名家库与维基负例大规模采集、反聚类与对齐管线
status: completed
priority: high
tags:
- data
- corpus
- tier_a
- literary
- colab
session: conversation://f0cb5440-c89b-443e-a922-480d7509bf7f
---

# Tier-A 世俗中文文学名家库与维基负例大规模采集、反聚类与对齐管线

## 任务目标与背景
面向 Alchemy v2.1 Step 2 (rel_jepa) 与 Step 3 (PP-MSAE + 稀疏元丹炉) 扩充 100% 合法公开的 Tier-A 世俗中文文学语料与百科负例。
核心建设内容：
1. 数据模型与清洗扩展：`cleaners.py` 新增 `normalize_literary_orthography`（统一繁简并保留 `——`/`……`/`；`/`：` 等文学标点，可选映射直角引号）；`schema.py` 新增 `LiteraryPassage` 契约与严禁集/卒年校验。
2. 权威目录与版权防线：`literary_catalog.py` 收录 28+ 近现代大家（严格 `death_year <= 1975`）、12+ 公版文学译者（`<= 1975`）、30+ 古典文言与明清白话经典，内置 `POST_1975_BLOCKED_AUTHORS` 硬拦截及 15% 留出作者（萧红/丰子恺/废名/庐隐/李青崖/王科一/沈复/归有光/刘鹗）供元丹炉盲测隔离。
3. 云端大规模采集与 BGE-M3 反聚类 (`colab_literary_runner.py`)：
   - 批量扫描 HF `wikimedia/wikisource` (`20231201.zh`) Parquet、GitHub 鲁迅全集/古文观止（今译仅作 `content`）、及全本子页文学多译本对齐；
   - 修复《哀希腊》4 公版译本（梁启超/马君武/苏曼殊/胡适）`eval` 探针；
   - 从 HF `wikimedia/wikipedia` (`20231101.zh`) 采集 ~35,000 段客观百科说明文作 `negative_control`（含 15% 历史/地理/宗教/外国文学去实体混淆段落）；
   - Colab GPU 计算 `BAAI/bge-m3` `fp16` 嵌入并持久化至 Google Drive (`/content/drive/MyDrive/magician/data/tier_a_lit/`)，严格仅在 `split=="train"` 内挖掘跨作者同话题反聚类风格对（零留出作者泄漏），回传精简 `.jsonl.gz` 与 `DATA_CARD_LIT.md` / `qa_audit_lit_report.json` 至 `alchemy/data/tier_a_lit/`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 进度记录 (2026-11-24, 已暂停)

### Round 2 修复 — 已合并
- 修复: niuniu 古文观止仅取 `data/articles/**/*.json` 原文 (Route 2B: LLM 译文/赏析 0 条入库, `raw_pairs=[]`); 移除 `Ancient-China-Books/guwenguanzhi`; Lu Xun 三反引号围栏散文保留; `BushJiang/LuXun_dataset` → `sun510001/luxun_dataset`; 胡适《哀希腊》全文搜索+居中窗口; `rapidfuzz` Levenshtein 快速路径; `LiteraryPassage.validate()` 拒绝 JSON 残片。
- 质量验证: `alchemy/.venv/bin/pytest -v alchemy/common/corpus/tests/` → `45 passed in 1.44s` (post-merge 单次)。
- 交付: commit `da6d913` on `main` (4 files, +481/-227)。

### Colab L4 运行 (da6d913)
- `RUNNER_EXIT_CODE: 0`, ~22 min; 结束后 `Active assignments: 0`, `0.00/hr`, `1600.28` CU。
- 输出 (本地 `alchemy/data/tier_a_lit/`): train `94,650` (109 authors) / eval_heldout `2,241` (6 authors) / wiki neg `35,000` (deconfound 0.15) / anticluster `120,000` / parallel `0` / eval `42`; max death_year `1970`; heldout leak 0; banned leak 0; JSON-like 0。
- `embeddings_fp16.npy` 未取回 (VM 下载途中被回收); `full_literary_passages.jsonl.gz` + `doc_ids.json` 暂存 `/tmp/tier_a_lit_drive_stage/`。**尚未上传 Drive。**

### 本地审计发现的缺陷 (Round 3 待修)
- A (严重): 《哀希腊》42 个 eval 对全部误配 — 梁启超=《西厢记》曲文, 马君武=《瀛寰志略》, 苏曼殊=溧阳古诗。需强锚点 + 段落级标志校验, 不足 2 译者时输出 0 对。
- B: `github:luxun_ac_heron` 5,584 段中 947 段为 1975 后编者注释 (`〔N〕…`), 需剔除注释区与行内注号。
- C: niuniu 作者名被截首字 (征/濂/顺之/玉), 帝号需加朝代 (高祖→汉高祖 等)。
- 次要: 《醒世姻缘传》3,086 段归于蒲松龄 (作者有争议, 应为西周生)。
- 局限: translated_literary 仅 4 译者 / 2,206 段; 多译本平行对为 0 (Wikisource 快照覆盖不足)。

### 暂停状态
- Round 3 dev 子代理遇 429 配额用尽, 未产出草稿; 用户指示释放 Colab 资源后暂停。
- 恢复步骤: 重新派发 Round 3 修复 → merge → 单测 → L4 重跑 (含 embeddings) → Drive `/magician/data/tier_a_lit/` 上传 → KB 记录 → `in_review`。

## 验证结论

1. **质量验证（代码 + 实测数据审计 + Colab 关停）**：
   - 本地单测（post-merge 单次执行）：`/Users/kael/workbench/magician/alchemy/.venv/bin/pytest -v alchemy/common/corpus/tests/` → **`48 passed in 1.01s`**（0 failed, 0 skipped）。
   - Colab T4（`--batch-size 128`）端到端运行：`RUNNER_EXIT_CODE: 0`（[tier_a_lit_run.log](file:///Users/kael/workbench/magician/alchemy/data/tier_a_lit/tier_a_lit_run.log)）；12/12 输出文件经 SHA-256 逐一校验通过；`embeddings_fp16.npy` 实测 `shape=(129062, 1024)`、`dtype=float16`、`NaN=0`。
   - 独立本地 Python 审计（[DATA_CARD_LIT.md](file:///Users/kael/workbench/magician/alchemy/data/tier_a_lit/DATA_CARD_LIT.md) / [qa_audit_lit_report.json](file:///Users/kael/workbench/magician/alchemy/data/tier_a_lit/qa_audit_lit_report.json)）：
     - 训练集 `91,821` 段（`110` 作者：`classical_baihua=43,925`, `classical_wenyan=32,697`, `modern_literary=12,993`, `translated_literary=2,206`）、留出集 `2,241` 段（`6` 作者：`丰子恺/刘鹗/庐隐/归有光/沈复/萧红`）、维基负对照 `35,000` 段（去混杂 `5,250`, 占比 `0.15`）、反聚类对 `120,000` 对（`100,000` 文学内 + `20,000` 文学-维基对照）、平行对 `0` 对（Wikisource 快照覆盖不足）、`eval_ai_xila` `0` 对（误配清零，仅梁启超 2 章真迹未达 `>=2` 译者阈值）。
     - `max_death_year=1975`、`heldout_author_leak_count=0`、`banned_dataset_leak_count=0`、`json_like=0`、`bad_names=[]`（`魏征/宋濂/唐顺之/宋玉/刘邦/范晔` 恢复完整）、`醒世姻缘传` 归属 `西周生 (classical_baihua)`、`luxun_ac_heron` 剔除 `评论/新闻/年谱/辞海` 与 `〔N〕` 尾注及 `本篇最初发表于`（注：极少数 `0.17%` 段落含 `①`/`⑶`/`㈠` 及 1 处 `〔１７〕`）。
   - Colab 资源关停确认：`colab_stop(session="magician_tier_a_lit")` → `No active sessions found on server`，`Active assignments: 0`，`Usage rate: 0.00/hr`，剩余 **`1598.66` CU**。

2. **交付追踪（Git + 本地 + Google Drive + KB）**：
   - Git `main` 提交序列：`3dfbb88` → `3ebf63d` → `da6d913` → `346720d`。
   - 本地持久化目录：`/Users/kael/workbench/magician/alchemy/data/tier_a_lit/`（9 个导出与质检文件）；`/tmp/tier_a_lit_drive_stage/` 与 `/tmp/magician_corpus_src.tar.gz` 已清理。
   - Google Drive（`saint.archangel.satan@gmail.com:/magician/data/tier_a_lit/`, Folder ID `1kp7EUPYvfOa-JWvyNgvrxUjGeSs3JGRv`）及 `export` 子目录（`1yhMtPTMUEvG2ny_3rsHQv5-89VJ2Tg03`）已通过 `gdrive readonly ls` 逐项核验：
     - `doc_ids.json` (`4.0 MB`), `embeddings_fp16.npy` (`252.1 MB`), `full_literary_passages.jsonl.gz` (`32.1 MB`), `negative_control_wikipedia.jsonl.gz` (`9.1 MB`), `tier_a_lit_run.log` (`3.1 KB`)；
     - `export/`: `literary_passages_train.jsonl.gz` (`31.4 MB`), `literary_passages_eval_heldout.jsonl.gz` (`648.0 KB`), `negative_control_wikipedia.jsonl.gz` (`9.1 MB`), `secular_style_anticluster_pairs.jsonl.gz` (`96.0 MB`), `literary_parallel_pairs.jsonl.gz` (`55 B`), `eval_ai_xila_and_literary.jsonl.gz` (`57 B`), `DATA_CARD_LIT.md` (`1.5 KB`), `qa_audit_lit_report.json` (`4.5 KB`)。
   - 知识库卡片已记录：`kb/secular_literary_corpus_spec.md`。
