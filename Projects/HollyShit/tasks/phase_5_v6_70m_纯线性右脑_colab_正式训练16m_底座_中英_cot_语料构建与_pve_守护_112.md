---
id: phase_5_v6_70m_纯线性右脑_colab_正式训练16m_底座_中英_cot_语料构建与_pve_守护_112
title: Phase 5 v6 70M 纯线性右脑 Colab 正式训练（1.6M 底座 + 中英 CoT 语料构建与 PVE 守护）
status: active
priority: medium
tags: []
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 5 v6 70M 纯线性右脑 Colab 正式训练（1.6M 底座 + 中英 CoT 语料构建与 PVE 守护）

## 任务目标与背景
在 Google Colab（A100 优先，L4 兜底）+ PVE 断线自愈守护下正式执行 Phase 5 v6 70M 纯线性 `gated_deltanet_ptrgen`（`pure_scalar_gate=True`）1.6M 底座 + 中英 CoT 生产训练（commit `295a4e2`）：
1. 云端运行 `scripts/build_phase5_v6_reasoning_corpus.py --max_samples 300000 --zh_ratio 0.60` 构建 `reasoning_cot_v6.jsonl` 并上传至 `gdrive_catclever:hollyshit/data/reasoning_cot_v6.jsonl`；
2. 启动 PVE 守护会话 `holly_p5_v6_reasoning_1p6m`，运行 `training/train_phase5_v6_reasoning_cuda.py`（`d_model=512, 4/4/4, ~68.57M, eff_bs=64, max_steps=100000, cot_mix_ratio=0.28, base_zh_oversample=1.5, --bf16 --save_every 500 --eval_every 10000 --auto_resume`）；
3. 产物持续同步至 `gdrive_catclever:hollyshit/checkpoints/p5_v6_reasoning_1p6m/`（`rclone --drive-chunk-size 128M`），验证进入稳态训练（`step >= 20`, 吞吐/显存/loss/pi 正常）后持续后台运行。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 2026-12-16 16:56 进度与 PVE 守护状态同步
- **PVE 守护已就绪并开启自主抢机巡检**：
  - 主控宿主机：`Antigravity` (`/root/colab_staging/_tasks/holly_p5_v6_reasoning_1p6m/`)
  - 守护进程：`supervisor_p5_v6.py`（PID `1293084`，带 `os.killpg` 进程组清理与 `160s` 完整重试窗口，Mac 休眠免疫）
  - 驱动脚本：`vm_driver.py`（自动拉取 `HollyShit @ 295a4e2`、构建并上传 `reasoning_cot_v6.jsonl` 至 `gdrive_catclever:hollyshit/data/`、每 `25s` 同步检查点至 `gdrive_catclever:hollyshit/checkpoints/p5_v6_reasoning_1p6m/`）
  - Colab 账号：`catclever`（余额 `983.10 CU`，`Active assignments: 0`）
- **当前链路与阻塞点实测**：
  - 更换 PVE 出口节点后，`colab.research.google.com`、`colab.pa.googleapis.com`、`oauth2.googleapis.com`（`4/4`）、`rclone` 与 `CPU` 实例建机（`probe_cpu_chk` 秒级 `Session READY`）均已恢复 100% 正常；
  - 截至 Cycle #6（16:55 BJT / 08:55 UTC），Google Colab 后端对 `A100` 与 `L4` 的 `POST /tun/m/assign` 在等待 ~30.5s 后持续返回 `503 Service Unavailable`。
- **当前策略**：按用户确认方案，保持 PID `1293084` 在 PVE 后台零 CU 消耗持续轮询 `A100 -> L4`，一旦 Google Colab 释放 GPU 节点即刻自动建机、构建 CoT 语料并启动 100k 步训练。

### 2026-12-16 18:11 实机首跑排雷与守护更新
- 17:38 BJT（09:38 UTC）曾短暂抢到 `L4`（`gpu-l4-s-ut-asso1b0-332axigxwlwvv`），实机拉起暴露两处工程细节并已现场修补验证：
  1. `supervisor_p5_v6.py`（现更新为 PID `1296762`）：改用 `exec_py` 直接原子写入 `rclone.conf` 与 `vm_driver.py`（避开 `colab upload` 子目录路径歧义），强制校验 `LAUNCHED_PID`，`poll_vm` 捕获超时异常，并检测 `/proc/{pid}/stat` 剔除 `<defunct>` 僵尸进程；
  2. `vm_driver.py`：移除损坏的 `gemma_prosthesis` submodule，仅初始化 `training/core`（`git submodule update --init --recursive training/core`）。
- 该 `L4` 于 18:05 因先前空闲超时回收，新版守护（PID `1296762`）已完成 Cycle #1（零孤儿进程），当前正继续零 CU 消耗挂机自动轮询 `A100 -> L4`。
