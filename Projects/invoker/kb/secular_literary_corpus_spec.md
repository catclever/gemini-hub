---
title: 世俗中文文学与维基百科负对照语料（Tier-A Lit）规范与实测盘点
description: Tier-A 世俗中文文学(91,821训/2,241留出/110作者)+维基负对照(35,000)+反聚类对(120,000)+BGE-M3
  fp16向量(129,062x1024)实测盘点、Drive ID 与 Route 2B 工程避坑。
date: '2026-11-25'
domain: substrate-sae-corpus
---

# 世俗中文文学与维基百科负对照语料（Tier-A Lit）规范与实测盘点

- **生成时间（UTC）**：`2026-11-24T15:47:55.417236+00:00`（代码提交 `346720d`）
- **本地导出目录**：`/Users/kael/workbench/magician/alchemy/data/tier_a_lit/`（除 `DATA_CARD_LIT.md` 外均被 `.gitignore` 忽略）
- **Google Drive 持久化（默认账号 `saint.archangel.satan@gmail.com`）**：
  - 全量目录 `/magician/data/tier_a_lit/`（Folder ID: `1kp7EUPYvfOa-JWvyNgvrxUjGeSs3JGRv`）：
    - `full_literary_passages.jsonl.gz`（`32.1 MB`, ID `1_tGe61pOeARuWENMky75lLdqusTN0Ues`）
    - `embeddings_fp16.npy`（`252.1 MB`, shape `(129062, 1024)`, `float16`, `0` NaN, ID `1b3PLri0spMQgSbSHYYNQmJKV_9qUFc9R`）
    - `doc_ids.json`（`4.0 MB`, `129,062` IDs, ID `1eRpV31ue3X64IPr8ugl6CeAbs85WuDAX`）
    - `negative_control_wikipedia.jsonl.gz`（`9.1 MB`, ID `1G8sCNYhCVfpN-BJ1yKTYFDHuwrnt4220`）
    - `tier_a_lit_run.log`（`3.1 KB`, ID `1GpCfMEidmcBmqBuvL8FW2W9Yr_KE-a8h`）
  - 导出子目录 `/magician/data/tier_a_lit/export/`（Folder ID: `1yhMtPTMUEvG2ny_3rsHQv5-89VJ2Tg03`）：
    - `literary_passages_train.jsonl.gz`（`31.4 MB`, `91,821` 条, ID `19h5GLVlnGWwMuxuSrqxqxuxReZS6YS0f`）
    - `literary_passages_eval_heldout.jsonl.gz`（`648.0 KB`, `2,241` 条, ID `1dqCv8ca04tZmMeH92B-CKrVKND_kU0Ui`）
    - `negative_control_wikipedia.jsonl.gz`（`9.1 MB`, `35,000` 条, ID `1Z_QHS8aZbO0zIVun2rIIjoKFVNkNjxFu`）
    - `secular_style_anticluster_pairs.jsonl.gz`（`96.0 MB`, `120,000` 对, ID `1hb2CrwsS9snRUisB0R_SA6tSu24I7sED`）
    - `literary_parallel_pairs.jsonl.gz`（`55 B`, `0` 对, ID `1BA24XD2fO0SN8n8xTxEp292o_ggTsy81`）
    - `eval_ai_xila_and_literary.jsonl.gz`（`57 B`, `0` 对, ID `1WIyVURfAPHNYQzFZlgK3Xd6W3rSJYBQA`）
    - `DATA_CARD_LIT.md`（`1.5 KB`, ID `1H8XvwVaVNDd8DRLY-o088_ZXy2uAFvVE`）
    - `qa_audit_lit_report.json`（`4.5 KB`, ID `13oOCpUVd1jBafZkLnKrk6eOEn1vlgZPW`）

## 1. 数据构成与实测指标

- **训练集（`91,821` 段，`110` 位作者）**：
  - 按语体（Register）：`classical_baihua: 43,925`、`classical_wenyan: 32,697`、`modern_literary: 12,993`、`translated_literary: 2,206`
  - 按时代（Era）：`ming_qing: 54,190`、`classical_ancient: 22,432`、`modern_republic: 15,199`
- **作者留出验证集（`2,241` 段，`6` 位作者）**：`['丰子恺', '刘鹗', '庐隐', '归有光', '沈复', '萧红']`（`classical_wenyan: 526`, `modern_literary: 1,209`, `classical_baihua: 506`）；训练集零泄漏（`heldout_author_leak_count = 0`）。
- **维基百科负对照（`35,000` 段）**：来源 `wikimedia/wikipedia:20231101.zh`，其中含 `5,250` 段实体去混杂百科（占比 `0.15`），扫描时自动跳过 `68` 篇提及留出作者的词条。
- **反聚类语体对（`120,000` 对，`use="style"`）**：`100,000` 对文学内跨作者跨作品高语义相似对（覆盖 `110` 作者，`BAAI/bge-m3` 余弦相似 `min=0.600098`, `median=0.666016`, `mean=0.668447`, `max=0.879395`）+ `20,000` 对文学-维基语体对照对。
- **文学标点保留率（全量 `94,062` 段）**：破折号 `——` `0.929961`、省略号 `……` `0.980910`、分号 `；` `0.982725`。

## 2. 合规与纯净性门禁（Route 2B）

- 严格执行现代作者与译者 `death_year <= 1975`（实测最大 `1975`）及 `POST_1975_BLOCKED_AUTHORS` 拦截。
- 严禁机器翻译与 LLM 合成正例/译文（`banned_dataset_leak_count = 0`，严格排除 `paws-x` / `chinese-sts-b` / `stsb` / `pawsx`）。
- `《醒世姻缘传》`（`3,086` 段）归入 `西周生`（`classical_baihua`），`蒲松龄` 名下仅保留《聊斋志异》（`1,445` 段，`classical_wenyan`）。
- 已知局限：`20231201.zh` 维基文库快照中多译本翻译文学覆盖有限（4 位公版译者共 `2,206` 段，多译本平行对为 `0`；《哀希腊》仅检出梁启超 2 章真迹，因未凑齐 `>=2` 位通过校验的公版译者，评测对按硬规则输出 `0`）。

## 3. 关键工程坑位与防护规则

1. **`niuniu-869/guwenguanzhi` 禁止入库 LLM 译文与外围文件**：该仓库 `CLAUDE.md` 明确披露其译文与赏析由 LLM 管线离线生成（违反 Route 2B），`parse_guwenguanzhi_github_repo` 仅读取 `data/articles/**/*.json` 的 `author.name` 与 `paragraphs[*].original`，强制返回 `raw_pairs = []`；`LiteraryPassage.validate()` 亦拒绝包含 `{"`、`"pinyin":`、`"words":` 的 JSON 序列化残留。
2. **`_DYNASTY_PREFIX_RE` 必须要求显式分隔符或括号**：若允许无分隔符单字朝代前缀（`唐`/`宋`/`魏`/`梁`/`吴`），会误截断 `魏征→征`、`宋濂→濂`、`唐顺之→顺之`、`宋玉→玉`、`梁启超→启超`、`吴承恩→承恩` 等真实姓名；已在 `literary_catalog.py` 要求括号或显式分隔符，并在 `resolve_guwen_guanzhi_author` 优先查 `GUWEN_GUANZHI_AUTHOR_MAP`（规范化 `汉高祖` 等帝号）。
3. **`Ac-heron/luxun` 围栏散文与编者注释过滤**：全集 309 篇散文包裹在 Markdown 三反引号代码块中，`_strip_markdown_prose` 对 `>=20` CJK 字符的围栏块保留正文；同时排除 `评论/`、`新闻/`、`年谱`/`传略`/`辞海` 非鲁迅文本，并从 `〔1〕本篇最初发表于` / 注释标题 / 行首 `〔N〕` 处截断 1975 后编者注释（注：全量 `2,759` 段 `luxun_ac_heron` 中仍残余极少量 `0.17%` 含 `①`/`⑶`/`㈠` 标记或 `1` 处行内 `〔１７〕`，其中 `①` 含鲁迅译文原注）。
4. **`《哀希腊》` 误配防护**：`extract_ai_xila_from_wikisource_row` 与 `_ai_xila_api_fallback` 严禁无锚点 `12..18` 段落回退（曾导致《西厢记》、溧阳古诗、《瀛寰志略》误入），统一经 `validate_ai_xila_stanzas` 校验（希腊词根 + 至少 2 组 Byron 典故母题 + 戏剧/地理词排除）。
5. **OpenCC / Levenshtein / Drive 大数据坑位**：冷路径批处理禁用逐行 OpenCC（优先无转换正反繁简正则预筛）；`rapidfuzz` C++ `score_cutoff` 加速去重；Colab 大数据不依赖 `colab_drivemount`（经常卡死），直接写入 Colab 本地盘后分片/压缩下载至 Mac 暂存，再通过 `gdrive` 插件 CLI 上传 Drive。
