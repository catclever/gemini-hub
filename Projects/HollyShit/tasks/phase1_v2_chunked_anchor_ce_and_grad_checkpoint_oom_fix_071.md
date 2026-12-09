---
id: phase1_v2_chunked_anchor_ce_and_grad_checkpoint_oom_fix_071
title: Phase 1 v2 词表锚点头分块重计算与编码器层梯度检查点无损降显存优化
status: completed
priority: high
tags:
- performance
- vram
- phase1_v2
- colab
- oom
session: conversation://6e45ffe9-30c2-4d54-88b7-3eefd7da8f9a
---

# Phase 1 v2 词表锚点头分块重计算与编码器层梯度检查点无损降显存优化

## 任务目标与背景
解决 Phase 1 v2 在 Colab L4 (22.5GB) 上开 Batch=512 时的显存峰值溢出：(1) CharSubspaceAnchorHeadCUDA 改为 4096 字符分块梯度检查点计算 32000 词表交叉熵（消除 ~20GB FP32 logits 驻留，梯度零损失）；(2) TinyCharEncoderCUDA 增加可选逐层梯度检查点 (--grad_checkpoint 默认开启)；(3) 默认注入 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True 消除动态长度碎片。参考：kb/playbook.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (本地已闭环，待远端网络恢复推送)

### 1. 质量与功能验证 (Quality & Functional Verification)
- 语法编译检查：`python3 -m py_compile model/phase1_charencoder_cuda.py training/losses/char_encoder_v2_loss.py training/train_phase1_charencoder_cuda.py` 退出码 `0`。
- 合并后全套单测：`.venv/bin/python3 -m unittest dev_tests/test_task_070_phase1_v2_colab_ready.py -v` 实测 `Ran 5 tests in 1.112s, OK`（`test_chunked_anchor_ce_and_grad_checkpoint_exact_equivalence` 验证 4096-token 分块词表锚点交叉熵与逐层梯度检查点前向误差 `< 1e-6`、全部参数梯度误差 `< 1e-5`、`state_dict` 键名 100% 不变）。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- Git Commit SHA：`87a942b`（`perf(phase1-v2): chunked vocab-anchor CE and layer grad checkpointing for Batch=512 on L4 (#071)`），已干净提交于本地 `main` 分支。
- Google Drive 笔记本同步：已覆盖同步至 `/Users/kael/Library/CloudStorage/GoogleDrive-saint.archangel.satan@gmail.com/我的云端硬盘/Colab Notebooks/HollyShit_Phase1_v2.ipynb`。
- 远程推送状态：提权执行 `git push origin main` 遭遇宿主机至 `github.com:443` 连接重置（`LibreSSL SSL_connect: SSL_ERROR_SYSCALL` / TUN Fake-IP `20.6.7.17` 节点断开），暂置 `in_review` 待代理节点恢复后推送或通过云盘直传。

- 补充交付确认：用户已在本地终端完成 `git push origin main`，将 `87a942b` 推送至 GitHub `origin/main`，任务正式闭环。
