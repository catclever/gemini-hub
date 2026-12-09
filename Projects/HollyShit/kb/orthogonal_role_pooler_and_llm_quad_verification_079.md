---
title: '#079 / #080 正交角色探针池化器与本地零下载双模型四元组验证实验'
description: 'Empirical verification (#079/#080) on local MPS (HF_HUB_OFFLINE=1, zero
  repo edits): OrthogonalRolePooler (992-D h_perp) + human LCQMC/BQ/AFQMC (4800) +
  Qwen2.5-7B-Instruct/Gemma-3-4B-IT verified quads (564) + bge-large-zh teacher across
  4 arms (frozen vs unfreeze top-2 P1 layers vs MeanPoolMLP control). Positive results:
  unfreezing top-2 layers with 10*MSE h_sub anchor preserves 32-D char subspace at
  0.99962 mean cosine (min 0.99043, 6850 tokens), anti-#076 calibration ordering passes
  (same_topic > unrelated), and held-out LCQMC/AFQMC AUC rises (+1.9pt / +4.5pt over
  s_pool). Negative result: ALL 4 arms still fail #077 compositional meaning (T1a
  <=2/14, T2 <=4/14, T4 <=1/14; role_drift +0.0004), and MeanPoolMLP (9/55) slightly
  edges RolePooler (8/55). Root cause: corpus_planb_50k seeds mostly lack two swappable
  animate entities so LLM negatives became negation-insertions rather than pure entity
  swaps, and double-negation p1 was only 20/564 triples (''不得不承认'' template), allowing
  both poolers to solve training rank loss (0.001-0.005) via bag-of-chars + negation
  detection.'
date: '2026-11-22'
---

# 正交角色探针池化器与本地零下载双模型四元组验证实验 (#079 / #080)

> 脚本与报告：`brain/c4922229-f5b6-4e5a-b901-ece4521cd349/scratch/struct_pooler_verify_079/`（`verify_079.py` / `report_079.md` / `report_079.json`）。严格离线零下载（`HF_HUB_OFFLINE=1`），零改动仓库文件，MPS `1200` 步 × `batch_size=96`。

## 1. 实验设置与数据管道
- **防同源防泄漏过滤**：锁死 `testset_077.json` 的 `338` 条精确文本与 `93` 个谓词子串黑名单；`leaked_exact_sentences=0`、`leaked_blocklist_in_llm_train=0`、`val_train_overlap=0`（剔除 `1,215` 条语料种子、`7` 条改写、`2` 条人工句）。
- **真人共锚点数据（Stage A）**：从本地缓存 `LCQMC`（`2,574`）/ `BQ`（`1,959`）/ `AFQMC`（`267`）抽取 `4,800` 条真人共锚点三元组；留出隔离验证集 `LCQMC val=1,500`、`AFQMC val=1,500`。
- **自然语料双模型四元组（Stage B）**：从 `corpus_planb_50k` 抽 `240` 条种子（`160` 事件 + `80` 判断）→ `Qwen/Qwen2.5-7B-Instruct` 改写 `239` 条 → 跨族盲审 **`google/gemma-3-4b-it`**（`0.60/0.40` 阈值，正例均值 `p_same=0.614` vs 负例 `0.020`）留下 `564` 条验证三元组（`188` 个独立锚点；`unigram_cos` 正例 `0.701` vs 负例 `0.666`）。
- **老师向量（Stage C）**：本地 `BAAI/bge-large-zh-v1.5` CLS 归一化向量。
- **架构与 4 组消融**：在 `p1_step16000_compact.pt` 的 992 维正交补空间 `h_perp` 上构建 `OrthogonalRolePooler`（2 层位置感知自注意力 + `1` 个话题探针 `z_topic [256-D]` + `6` 个角色交叉注意力槽 `z_struct [256-D]`），对比冻结 P1 仅真人（Arm 1）、冻结 P1 全数据（Arm 2）、放开 P1 顶层 2 层 `layers[4..5]+final_ln` + `10.0 * MSE(h_sub)` 锚定（Arm 3），以及同等放开顶层 2 层的 `MeanPoolMLP` 对照（Arm 4）。损失采用相对排序边界（不强推负余弦），维持 `calib_same_topic > calib_unrelated`。

## 2. 定量结果总表（MPS 实测）

| Arm / Space / Mode | sum4 | sum5 | T1a 被动 | T1b 把字 | T2 双重否定 | T3 改写 | T4 互换+改写 | T2_pure | 同话题>无关? | LCQMC AUC | AFQMC AUC |
|---|---|---|---|---|---|---|---|---|---|---|---|
| teacher_bge / cls / raw | 17/55 | 17/68 | 0/14 | 3/13 | **14/14*** | 0/13 | 0/14 | **6/6** | YES (+0.779>+0.285) | 0.8758 | 0.7685 |
| arm0_frozen_p1 / s_pool / raw | 6/55 | 6/68 | 1/14 | 4/13 | 1/14 | 0/13 | 0/14 | 0/6 | YES (+0.829>+0.273) | 0.7653 | 0.6139 |
| arm0_frozen_p1 / perp_slope / ctr | 23/55 | 36/68 | 11/14* | 4/13 | 1/14 | 13/13* | 7/14 | 0/6 | YES (+0.663>+0.025) | 0.6431 | 0.5923 |
| arm1_frozen_human_bge / z_struct / raw | 3/55 | 3/68 | 2/14 | 0/13 | 0/14 | 0/13 | 1/14 | 0/6 | YES (+0.447>-0.002) | 0.7614 | 0.6209 |
| arm1_frozen_human_bge / z_topic / raw | 1/55 | 1/68 | 1/14 | 0/13 | 0/14 | 0/13 | 0/14 | 0/6 | YES (+0.821>+0.223) | **0.7844** | 0.6446 |
| arm2_frozen_full / z_struct / raw | 6/55 | 6/68 | 1/14 | 2/13 | 2/14 | 0/13 | 1/14 | 0/6 | YES (+0.433>+0.004) | 0.7353 | 0.6129 |
| arm3_unfreeze_top2_full / z_struct / raw | 8/55 | 9/68 | 0/14 | 3/13 | 4/14 | 1/13 | 1/14 | 1/6 | YES (+0.489>+0.025) | 0.7459 | 0.6135 |
| arm3_unfreeze_top2_full / z_topic / raw | 2/55 | 2/68 | 0/14 | 0/13 | 2/14 | 0/13 | 0/14 | 1/6 | YES (+0.833>+0.251) | 0.7777 | 0.6504 |
| arm4_unfreeze_top2_mean_ctrl / z_struct / raw | 9/55 | 9/68 | 1/14 | 4/13 | 3/14 | 0/13 | 1/14 | 2/6 | YES (+0.663>+0.115) | 0.7743 | 0.6351 |
| arm4_unfreeze_top2_mean_ctrl / z_topic / raw | 9/55 | 9/68 | 1/14 | 5/13 | 2/14 | 0/13 | 1/14 | 1/6 | YES (+0.803>+0.268) | **0.7846** | **0.6587** |

- **32-D 字空间保真（500 条未见句，`6,850` 有效 token）**：
  - `arm3_unfreeze_top2_full`：`h_sub` 余弦均值 **`0.99962`**、最小值 `0.99043`、`||W h_perp|| max = 5.82e-6`。
  - `arm4_unfreeze_top2_mean_ctrl`：`h_sub` 余弦均值 **`0.99982`**、最小值 `0.99642`、`||W h_perp|| max = 6.31e-6`。
- **2×2 角色漂移（`h_perp`）**：`arm0 role_eff=+0.0010 (0.62)` → `arm3 +0.0004 (0.62)`，无角色解耦涌现。

## 3. 核心结论与根因拆解
1. **已验证可行的部分**：
   - **32-D 字面保护完全成立**：放开 P1 顶层 2 层训练语义目标时，在 992 维补空间操作并加 `10.0 * MSE(h_sub)` 锚定，`h_sub` 余弦几乎无损（`0.9996+`），不会弄坏 Plan B Translator 声带。
   - **反 `#076` 几何护栏有效**：全部 4 组均保持 `同话题异命题 > 无关话题` 的正常顺序，未发生强推负余弦导致的流形反转；检索复述 AUC 相比原 P1 `s_pool` 稳定提升（LCQMC `+1.9pt`、AFQMC `+3.1~+4.5pt`）。
   - **跨族盲审流水线跑通**：离线模式下 `Qwen2.5-7B-Instruct` + `Gemma-3-4B-IT` 盲审（正例 `0.614` vs 负例 `0.020`）端到端可用。
2. **未能攻克的部分（全部 4 组均未通过 `#077` 组合语义测试：`T1a ≤ 2/14`, `T2 ≤ 4/14`, `T4 ≤ 1/14`）及根因**：
   - **主要根因在自然语料分布与数据构成，而非池化器写坏**：
     - 50% 训练批来自 `LCQMC/BQ/AFQMC`，几乎不含「同字对调主宾」或「被动/双重否定」极小对；
     - 更关键的是：`corpus_planb_50k` 抽出的自然语料大多为单一主体的百科/指令句（如`使用机器学习算法`、`只要他的工作完成了即可`），**不具备两个可对调的对称实体**，导致 `Qwen2.5-7B-Instruct` 遵循兜底指令把绝大部分 `n1/n2` 生成成了**插删否定词（没有/未/别）**，而非「甲打败乙 ↔ 乙打败甲」的纯角色对调；同时 `judgment` 双重否定仅 `20/564` 条且几乎全用`不得不承认...`模板，缺乏`不是不 / 并非不`。
     - 结果：训练集 `rank` 损失虽压到 `0.001~0.005`，模型只学会了「识别否定词 + 主题复述」，所以 `MeanPoolMLP`（Arm 4 `9/55`, AUC `0.7846/0.6587`）甚至略胜复杂 `RolePooler`（Arm 3 `8/55`），而在纯交换主宾的 `T1a` 上依然判定交换句更像原句（Arm 3 `sim_differ=0.933 > sim_match=0.848`）。
3. **对下一步 P1 迭代的启示**：
   - 仅仅「换掉算术平均 + 挂自然语料改写」**不足以**自动涌现角色绑定；除非训练对中显式构造并高比例覆盖**双可对调实体事件句的主宾互换极小对**（例如专门筛选双实体及物动作句生成`A动作B ↔ B被A动作`正例与`B动作A`纯对调负例，以及多样化`不是不/并非不`否定对），否则无论 `RolePooler` 还是 `MeanPoolMLP` 都会偷懒退化为词袋+否定词检测器。
   - 另外，`bge-large-zh` 自身在 `T3`（换词改写 vs 同字互换）也仅得 `0/13`（`margin -0.104`），不能把 `z_struct` 和高权重的 `bge` 词面相似度捆在同一条反向路径上。
