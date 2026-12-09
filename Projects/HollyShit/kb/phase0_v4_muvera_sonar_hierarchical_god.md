---
title: Phase 0 v4 架构规格：MUVERA 零参分桶 + SONAR 第六师 + 双向全息折叠/解包 z_god
description: 'Phase 0 v4 standalone spec & Colab workflow updated with #084 (notebooks/HollyShit_Phase0_v4.ipynb,
  shared resolve_or_fetch_parquet_path in training/infra/colab_drive_guard.py, length-sorted
  --sonar_batch_size micro-batching, and weights_only=False resume compat).'
date: '2026-11-24'
---

# Phase 0 v4 架构规格：MUVERA 零参分桶 + SONAR 第六师 + 双向全息折叠/解包 `z_god`

> 实现任务：`phase0_v4_muvera_sonar_hierarchical_god_082`（#082）与 `phase0_v4_colab_notebook_and_sonar_microbatch_084`（#084），目录路径已按 `#083` 统一重整为阶段前缀命名。

## 1. 设计原则（零字符解码器 · 不切维度）
1. **延续零离散 CE 基因**：全程不引入任何字符解码器或离散 Token CE 损失，免疫 `#055` 频谱坍缩与初代 `WeakDecoder` 马尔可夫劫持；所有结构与展开约束均在 `float32` 连续空间、稀疏激活门与归一化位置上完成。
2. **引入第 6 位教师 (`SONAR`)**：在原有 5 位检索老师 (`bge` 1024, `qwen` 3584, `xiaobu` 1792, `youtu` 2048, `conan_v1` 1792) 基础上引入冻结 `cointegrated/SONAR_200_text_encoder` (`zho_Hans`, 1024-D)，同时提供整句向量与逐字/子词连续特征序列 `seq_embs (B, L, 1024)`，并在关系矩阵共识计算时为 SONAR 赋予 `sonar_rel_boost=1.5` 权重放大。
   - **在线微批按长度排序编码 (`--sonar_batch_size`, 默认 `128`, `#084`)**：`encode_sonar_and_muvera_microbatched` 将在线 `batch_texts` / contiguous triplets 按句长排序后拆分为 `sonar_batch_size` 微批调用 `sonar_teacher.encode_texts` -> 脱离 `inference_mode` `.clone()` -> `FixedMuveraSimHashPartitionerCUDA` 分桶并即时释放 `(B_sub, L_sub, 1024)` 显存峰值，最后经逆置换还原原批次顺序（数值误差 `< 1e-6`）。
3. **纯零参 MUVERA 固定超平面分桶 (`FixedMuveraSimHashPartitionerCUDA`)**：
   - 使用 CPU `float64` QR 分解初始化并冻结注册 `hyperplanes (5, 1024)` 与 JL 投影 `sketch_proj (64, 1024)`（`seed=42`），构成 `16` 个一级粗桶 × `2` 个二级子桶（共 `32` 个叶槽位），零可学路由参数、彻底免除路由坍缩。
   - 采用 `F.one_hot` + `torch.einsum` 聚合（规避 Apple MPS `scatter_add_` 隐患），输出 `MuveraBucketTargets`（`alpha_l1`, `c_l1`, `pos_l1`, `beta_l2`, `u_l2`, `pos_l2`）。
   - 提供 `pack_to_2d` / `unpack_from_2d`，将叶子计数、位置与和向量无损压平为 **2D `(B, 2112)`** 张量，完全兼容 `alignment_dataloader.validate_npz_archive` 对 `.npz` 必须为 2D 数组的校验。
4. **全息非切片折叠 (`HierarchicalGodEncoderV4CUDA`)**：
   - 全局 6 师主干通路 (`glob_norm + glob_lin + glob_mlp`) + `encode_buckets`（合并叶向量 `u_l2`、父桶向量 `c_l1`、多频正弦/MLP 位置编码与 NaN 安全带掩码跨槽注意力）经行正交紧框架全息字典 `holo_dict (32, 64, 1024)` 叠加后映射回单一 `1024-D` 实心超球面（半径 $\sqrt{1024}$），不切分坐标轴维度。
5. **严禁跳连双向解包 (`HierarchicalGodUnfolderV4CUDA`)**：
   - 遵循 `#049` 铁律：**只接收唯一的 `z_god`** 开展解包，经 `unmix_steps=2` 步 ISTA 残差去混叠 + 跨桶交互还原 Level 1 (`16` 桶) 与 Level 2 (`16x2` 叶子) 的门控概率、方向向量与相对句内位置；推理接口 `unfold_active(z_god, threshold=0.5)` 按预测位置自动排好序。

## 2. 文件清单（`#083` + `#084` 更新后）
- `model/phase0_god_encoder_v4_cuda.py`：核心模型模块（复用 `model/phase0_god_encoder_cuda.py` 原语）。
- `training/losses/phase0_god_manifold_v4_loss.py`：连续损失函数与健康评估（复用 `training/losses/phase0_god_manifold_loss.py` `ManifoldFIFOQueue` 等原语，外加动态 `pos_weight` BCE、严格掩码 `cosine + 0.25*unit_mse`、位置 `SmoothL1(beta=0.05)` 与 `compute_muvera_folded_ip_loss`）。
- `training/infra/colab_drive_guard.py`：共享 Google Drive 挂载硬门禁、`mirror_checkpoint_to_hf_hub` 与共享版 `resolve_or_fetch_parquet_path`（供 Phase 1 v2 与 Phase 0 v4 在线模式共用）。
- `training/train_phase0_v4_cuda.py`：支持 `--sonar_mode online|offline` 与 `--sonar_batch_size`（默认 `128`）的独立训练脚本；内置 `_torch_load_compat(weights_only=False)` 断点恢复、`build_phase0_v4_dataloader` 在线 Parquet 自动解析拉取、`#064` 挂载守卫与 `#068/#069` `.npz` 自愈，默认产物落在 `checkpoints/p0_v4`。
- `notebooks/HollyShit_Phase0_v4.ipynb`：独立 8 格 Colab L4/A100/T4 训练笔记本（支持 `online` 默认 / `offline` 7 路双模、`gdrive` 默认 + 空盘 `ms` 自动回退与 5 师自愈、Cell 5 可选基础 5 师下载与 `extract_embeddings_sonar_cuda.py` 离线抽取、A100/L4/T4 自适应超参、13 项非优化器产物同步 `p0_v4_muvera_sonar_best` + HF `p0_v4/` 备份 + 安全 `flush_and_unmount`）。
- `tools/extract_embeddings_sonar_cuda.py`：独立分块离线抽取脚本，同时写出 `sonar/sonar_embeddings_chunk_*.npz (N,1024)` 与 `sonar_muvera/sonar_muvera_chunk_*.npz (N,2112)`。
- `configs/dataset_phase0_v4.json`：7 路离线模式配置文件（6 位教师 + `sonar_muvera` packed route）。
- `tests/test_phase0_v4_hierarchical_god.py`：全离线 (`HF_HUB_OFFLINE=1`) 验证测试套件（5 组测试，含 Colab Notebook v4 结构/AST 与 SONAR 微批等价性校验）。

## 3. Colab 训练启动命令
- **推荐入口（Google Colab Notebook）**：打开 [`notebooks/HollyShit_Phase0_v4.ipynb`](notebooks/HollyShit_Phase0_v4.ipynb)（注意：需先在本地完成 commit 并 `git push` 至 `catclever/HollyShit`，Colab Cell 3 才能拉取到 Phase 0 v4 与 `#083/#084` 最新代码）。
- **方式 A（默认，直接复用现有 5 师分块 + 在线冻结 SONAR 微批实时计算第 6 师与桶靶标）**：
  ```bash
  python3 -m training.train_phase0_v4_cuda --sonar_mode online --sonar_batch_size 128 --config_file dataset_config.json --out_dir /content/drive/MyDrive/hollyshit/checkpoints/p0_v4
  ```
- **方式 B（先离线抽出 SONAR 与 `sonar_muvera` pack `.npz` 后纯向量训练）**：
  ```bash
  python3 tools/extract_embeddings_sonar_cuda.py --parquet_path data/Basic_ZH/chunked_mixed_omni.parquet --out_dir /content/drive/MyDrive/hollyshit/embs --extract_muvera --resume
  python3 -m training.train_phase0_v4_cuda --sonar_mode offline --config_file configs/dataset_phase0_v4.json --out_dir /content/drive/MyDrive/hollyshit/checkpoints/p0_v4
  ```
