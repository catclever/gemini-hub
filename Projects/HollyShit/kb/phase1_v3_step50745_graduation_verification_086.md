---
title: 'Phase 1 v3 (step_50745) 毕业验收基线与本地 2,048 句实测结论 (#086 / #087)'
description: 'Phase 1 v3 (charencoder_pt_v3_best, step_50745) 正式毕业验收基线：Gate 1 (4/4)
  与 Gate 2 (5/5) 9/9 项硬门禁全部 OVERALL: PASS，CharTop1=100.0%、32-D PR=31.88/PC1=3.57%、z_god
  PR=60.68、6师RelSpearman=0.9136、长句角色互换均值max|Δpos|=0.3091（前两组达老师上限93.8%）、NextClause
  Fwd>Rev=63.07%/AdjAUC=0.9544，正式封存移交 Phase 2 v3 与 Phase 4 门禁 3。'
date: '2026-12-07'
---

# Phase 1 v3 (`charencoder_pt_v3_best`, `step_50745`) 毕业验收基线与本地 2,048 句实测结论 (#086 / #087)

> 关联任务：`phase1_v3_holographic_dual_head_charencoder_distill_086`（#086，已验收关单）、`verify_phase1_v3_graduation_showcase_087`（#087）  
> 关联代码：`model/phase1_charencoder_v3_cuda.py`、`evals/verify_phase1_v3_showcase.py`、`notebooks/HollyShit_Phase1_v3.ipynb`

## 1. 定稿检查点与资源位置
- **毕业检查点**：`charencoder_pt_v3_best`（3 完整 Epoch，`current_epoch=3, global_step=50,745`，Colab L4 + PVE 自动守护于 `2026-12-07 07:09+08:00` 验盘停机，`92.35M` 参数，`d_model=1024, layers=6x8h, z_dim=1024, d_sub=32, slots=32x64, slot_fuse_scale=0.484`）。
- **Google Drive 云盘位置**（8/8 非优化器文件完整，`1.38 GiB`）：`gdrive_catclever:hollyshit/checkpoints/p1_v3/charencoder_pt_v3_best/`（另有含 `optimizer.pt` 的 `charencoder_pt_v3_step_50745/`）。
- **本地权重路径**（5 项核心推理文件）：`checkpoints/p1_v3/charencoder_pt_v3_best/`。
- **冻结上游教师**：`checkpoints/p0_v4/p0_v4_muvera_sonar_step_48000/`。

## 2. 四代同池（2,048 句 + 6 师 + 离线 SONAR）本地 Apple MPS 演化表

| 门禁 / 指标 | `Step 16k` | `Step 32k` | `Step 36k` | **`Step 50,745 (Best)`** | 毕业门限 / 老师上限 | 判定 |
|---|---:|---:|---:|---:|---:|---|
| **Gate 1 · 32-D `Char Top-1`** (60,038 tok) | `99.97%` | `100.00%` | `100.00%` | **`100.00%`** | `>= 99.5%` | **PASS** |
| **Gate 1 · `PR / PC1 / Stiefel`** | `31.88 / 3.52% / 0.005` | `31.83 / 3.62% / 0.017` | `31.87 / 3.55% / 0.010` | **`31.88 / 3.57% / 0.0064`** | `>=30 / <=5%` | **PASS** |
| **Gate 1 · `<PAD> diff` / 5 句还原** | `0.0 / 100%` | `0.0 / 100%` | `0.0 / 100%` | **`0.0 / 100%`** | `<= 1e-5` | **PASS** |
| **Gate 2 · 6 师+P0v4 `RelSpearman`** | `0.8955` | `0.9092` | `0.9106` | **`0.9136`** | `>= 0.90` | **PASS** |
| **Gate 2 · `z_god` 有效维度 `PR`** | `50.18` | `55.57` | `56.94` | **`60.68`** (`off-diag 0.2418`) | `>= 40.0` | **PASS** |
| **Gate 2 · 零重叠同义 Top-1 / Gap** | `100% / +0.412` | `100% / +0.464` | `100% / +0.452` | **`100% / +0.4647`** | `>= 90%` | **PASS** |
| **Gate 2 · 长句角色互换 `max|Δpos|` 均值** | `0.1920` | `0.2849` | `0.2951` | **`0.3091`** (`Peak=0.470`) | `>= 0.30` *(师 `0.360`)* | **PASS** |
| **Gate 2 · 冻结 `NextClauseHead` 因果 / AdjAUC** | `61.0% / 0.948` | `62.2% / 0.952` | `61.8% / 0.952` | **`63.07% / 0.9544`** | `>= 58%` | **PASS** |
| **2k 池下句检索 `Top-1 / MRR`** | `13.97% / 0.246` | `15.88% / 0.272` | `16.81% / 0.281` | **`17.49% / 0.2923`** | — | 持续新高 |
| **2k 池 `zCos(stu,tea)` / `L1,L2 Gate` / `L2 PosMAE`** | `— / 72.7%,71.2% / 0.160` | `0.699 / 73.0%,71.4% / 0.157` | `0.701 / 73.9%,71.6% / 0.157` | **`0.7108 / 74.1%,72.1% / 0.1559`** | 训练批 `0.768 / 89.2%,85.2% / 0.113` | 实证边界基线 |

## 3. 核心能力与下游衔接说明
1. **9/9 硬门禁全部 PASS（OVERALL: PASS）**：
   - 长句主宾互换：《小猫追灰老鼠》`max|Δpos| = 0.470`（达老师上限 `0.501` 的 **93.8%**）、《年轻医生救病人》`max|Δpos| = 0.383`（达老师上限 `0.408` 的 **93.8%**）、PAWS 施受事反转 `0.441`、PAWS 因果倒置 `0.301`。
   - 同字异义解耦：`32-D = 0.8769` vs `1024-D = 0.3874`（Gap `+0.4895`），确保 32-D 声带轨道与 992-D 语义补空间严格正交分工。
2. **客观标尺界定**：纯字符 92M 学生在未见 2,048 池上对齐 6 师 + SONAR 随机 SimHash 桶边界的水位为 `zCos=0.7108`、`L1/L2 Gate = 74.12% / 72.05%`、`L2 PosMAE = 0.1559`（训练批内为 `0.7684 / 89.16% / 85.23% / 0.1129`），以此基线正式移交下游 **Phase 2 v3 (`#088` 声带封存)** 与 **Gate 3 (`#089` Phase 4 全息左脑 50k 破局消融)** 验证实际消费能力。

## 4. 复验命令
```bash
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python evals/verify_phase1_v3_showcase.py \
  --ckpt_dir checkpoints/p1_v3/charencoder_pt_v3_best \
  --teacher_ckpt checkpoints/p0_v4/p0_v4_muvera_sonar_step_48000 \
  --parquet_path data/Basic_ZH/chunked_mixed_omni_prefix20k.parquet \
  --pool_size 2048 --local_files_only
```
