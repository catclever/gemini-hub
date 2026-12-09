---
title: Phase 1 v3 (step_50745) 全息双头纯字符编码器毕业基线与实测结论 (#086)
description: 'Phase 1 v3 (charencoder_pt_v3_step_50745) 3-Epoch graduation baseline:
  92.35M pure-char encoder aligned to frozen P0 v4 step_48000 (zCos=0.7798 peak/0.7684
  final, Spearman=0.9225 peak, L1/L2 Gate=89.2%/85.4%, L2 PosMAE=0.1105, NextTop1=49.2%,
  32-D CharTop1=100% PR=31.93 PC1=0.0339), reaching 93.8%-93.9% of teacher role-swap
  max|Δpos| (0.4702/0.3827) and 10/10 zero-overlap retrieval (Gap=+0.4244).'
date: '2026-12-07'
---

# Phase 1 v3 (`step_50745`) 全息双头纯字符编码器毕业基线与实测结论 (#086)

> 关联任务：`phase1_v3_holographic_dual_head_charencoder_distill_086`（#086）  
> 关联代码：`model/phase1_charencoder_v3_cuda.py`、`training/losses/phase1_char_encoder_v3_loss.py`、`training/train_phase1_v3_charencoder_cuda.py`、`notebooks/HollyShit_Phase1_v3.ipynb`、`tests/test_phase1_v3_holographic_charencoder.py`

## 1. 毕业检查点与资源路径
- **毕业检查点**：`charencoder_pt_v3_step_50745`（Colab L4 完整 **3 Epoch / 50,745 步**，`d_model=1024, n_layers=6, n_heads=8, z_dim=1024, num_slots=32 x slot_code_dim=64, d_sub=32`，92.35M 参数，对齐冻结教师 `p0_v4_muvera_sonar_step_48000`）。
- **本地工作区推理权重**（已 `.gitignore`）：`checkpoints/p1_v3/charencoder_pt_v3_step_50745/`（含 `phase1_v3_charencoder.safetensors` 352 MB、`char_anchor_head.pt`、`char_subspace_stats.pt`、`training_args.json`、`dataloader.json`）。
- **Google Drive 云端存档**（`catclever` / `gdrive_catclever`）：
  - 推理定稿：`gdrive_catclever:hollyshit/checkpoints/p1_v3/charencoder_pt_v3_best`（8 文件，`1,479,090,732` 字节 = `1.38 GiB`，已从 `step_50745` 服务端直拷校验）。
  - 完整可续训档：`gdrive_catclever:hollyshit/checkpoints/p1_v3/charencoder_pt_v3_step_50745`（9 文件含 `optimizer.pt`，`2.07 GiB`）。
- **推理硬约束**：调用 `CharTokenizer.encode(text, add_special_tokens=True)` 必须保留 `<BOS>` / `<EOS>`（与训练 DataLoader 对齐；缺少特殊 token 会导致 32-D 字符还原与全息位置漂移）。Mac 纯 CPU 推理延迟实测 `20.66 ms/句`（Batch-32 约 `4.37 ms/句`）。

## 2. 训练四代演进与本机实测基线（对照 Phase 0 v4 老师上限）

| 指标 | `Step 4k` | `Step 16k` | `Step 32k` | **`Step 50,745` (3 Epoch 定稿)** | Phase 0 v4 老师上限 (`step_48000`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`z_god_cos`** | 0.5770 | 0.7205 | 0.7546 | **0.7684** (峰值 **0.7798** @ 50k) | 1.0000 |
| **`relational_spearman`** | 0.8016 | 0.9033 | 0.9104 | **0.9067** (峰值 **0.9225** @ 50.4k) | 0.9630 |
| **冻结 Unfolder L1 (`Gate / Cos / PosMAE`)** | `80.9% / 0.520 / 0.133` | `85.8% / 0.590 / 0.105` | `87.4% / 0.635 / 0.096` | **`89.2% / 0.653 / 0.091`** (Cos 峰 `0.665`) | `99.98% / 0.977 / 0.014` |
| **冻结 Unfolder L2 (`Gate / Cos / PosMAE`)** | `77.0% / 0.459 / 0.154` | `83.0% / 0.528 / 0.125` | `83.8% / 0.565 / 0.121` | **`85.2% / 0.583 / 0.113`** (PosMAE 峰 `0.1105`) | `100.0% / 0.906 / 0.010` |
| **冻结 `NextClauseHead` Top-1 Acc** | 19.8% | 42.2% | 45.7% | **`49.2%`** | 57.0% |
| **32-D 字符子空间 (`Top1 / PR / PC1`)** | `99.99% / 31.8 / 0.036` | `99.99% / 31.9 / 0.035` | `100.0% / 31.8 / 0.036` | **`100.0% / 31.93 / 0.0339`** | — |
| **角色互换 `max\|Δpos\|` (小猫追灰老鼠)** | 0.0491 | 0.2432 | 0.4111 | **`0.4702`** (**93.9%** 老师功力) | 0.501 |
| **角色互换 `max\|Δpos\|` (医生救病人)** | 0.0780 | 0.3181 | 0.3655 | **`0.3827`** (**93.8%** 老师功力) | 0.408 |
| **角色互换 `max\|Δpos\|` (哥哥借旧书)** | 0.0350 | 0.0587 | 0.0780 | **`0.1285`** (**75.6%** 老师功力) | 0.170 |
| **零重叠同义检索 Top-1 / 正负 Gap** | `10/10` / `+0.206` | `10/10` / `+0.366` | `10/10` / `+0.413` | **`10/10` / `+0.4244`** (负均值 `0.309`) | — |
| **同字异义解耦「行」(32D / 1024D / `z_god`)** | `0.709 / 0.392 / 0.499` | `0.787 / 0.409 / 0.233` | `0.783 / 0.085 / 0.226` | **`0.811 / 0.108 / 0.194`** | — |

## 3. 关键工程经验与下游（Phase 4 / Phase 5）衔接要点
1. **`--w_unfold_pos 4.0` 位置梯度增强不可缺**：初版 `0.5 * SmoothL1` 仅占总 Loss `<2.4%`，导致前 1,400 步全息槽位位置梯度饥饿（`SwapΔPos ~0.004`）；显式叠加 `w_unfold_pos = 4.0` 后，不违反 `#076/#080`（零规则造假负例）即可把自然句角色互换 `max|Δpos|` 推至老师上限的 **93.8%–93.9%**。
2. **禁止传短 `--max_steps` 截断余弦调度**：首轮传 `--max_steps 16000` 使 Cosine LR 在 0.95 Epoch 提前归零并锁死 `slot_fuse_scale=0.66`；放开完整 `--epochs 3`（无 `--max_steps`）后，各项全息与下句指标均大幅突破。
3. **下游 Phase 4 左脑 / Phase 5 右脑衔接铁律**：
   - `z_god` 在同话题倒序句间保持较高全局余弦（`0.95–0.98`）符合 `#076` 连续球面约束；
   - 下游左脑解码与右脑规划严禁仅依赖 `cos(z_a, z_b)`，应直接通过冻结 `HierarchicalGodUnfolderV4CUDA.unfold_active(z_god)` 将单根 `z_god` 展开为按 `pos ∈ [0,1]` 排序的 32 槽位序列作为条件输入，并配合本编码器输出的 32-D 各向同性字符身份流形 `h_sub`（`PR=31.93`, `CharTop1=100%`）完成端到端双脑重建与规划。
