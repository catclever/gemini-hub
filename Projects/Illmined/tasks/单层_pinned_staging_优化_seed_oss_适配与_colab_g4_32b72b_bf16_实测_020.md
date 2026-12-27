---
id: 单层_pinned_staging_优化_seed_oss_适配与_colab_g4_32b72b_bf16_实测_020
title: 单层 Pinned Staging 优化 + seed_oss 适配与 Colab G4 32B/72B BF16 实测
status: active
priority: medium
tags: []
session: conversation://1201f567-cf0d-4ef8-a256-e9904c9f1955
---

# 单层 Pinned Staging 优化 + seed_oss 适配与 Colab G4 32B/72B BF16 实测

## 任务目标与背景
为 `cuda_backend` 增加单层复用 pinned staging buffer（消除 `disk_safetensors` 同步 pageable H2D 瓶颈，T4 曾实测慢 5.9x）与 `seed_oss` 架构别名映射；推送后在 Colab G4 (RTX PRO 6000 Blackwell 96 GB) 上实测 `Qwen/Qwen3-32B` (`pinned_cpu`) 与 `Qwen/Qwen2.5-72B-Instruct` (`disk_safetensors` 免量化 145 GB BF16 硬塞单卡 96 GB)，验证双虚室显存/速度/recall 指标并沉淀知识库。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 阶段进度（2026-12-26）
- **本地代码已完成并推送 `origin main`**：Commit **`54890b8`**
  - `cuda_backend/streaming_mlp.py`：新增 `disk_safetensors` 单层复用 pinned staging buffer + `torch.cuda.Event` 同步保护，并透传 `pinned_staging_bytes` / `staging_copy_ms_total`。
  - `cuda_backend/model.py`：新增 `"seed_oss"` 架构别名映射（`attention_bias=True`, `attention_out_bias -> o_proj_bias`, `qk_norm=False`）。
  - `cuda_backend/benchmark_colab.py`：透传 `pinned_staging_gb` 与 `staging_copy_ms`。
  - `tests/test_cuda_backend.py`：**17/17**（16 passed, 1 skipped live，`0.622s`）。
- **Colab 高端卡轮询结果（`0.00 CU` 消耗）**：
  - `catclever`：`11:47:51Z -> 13:08:18Z` 共 10 轮（10× `G4` + 10× `A100`），**20/20 均为区域 `503 Service Unavailable`**（无 `403`/`429`，无残留实例，`2499.34 CU` 未动，`Active assignments: 0`）。
  - `kaelina`：此前探测 `G4` 亦为 `503 Service Unavailable`（`1021.42 CU` 未动，`Active assignments: 0`）。
- **待续**：等低峰窗口重跑 `G4` / `A100` / `H100`（或先用 `L4`/`T4` 验证单层 pinned staging buffer 的提速幅度），同时可零 CU 先行推进 `#021`（Gemma-4 31B & Qwen3.8-27B 适配）。

### 无人值守挂机轮询结果（`illmined_g4a100_r3`，`2026-12-26`）
- **轮询范围**：仅 `catclever` 上的 **`G4` → `A100`**（严格未申请 `H100`/`L4`/`T4`，未碰 `kaelina`）
- **结果**：**48 轮（96 次尝试）全部耗尽未拿到卡**（`13:52:52Z -> 19:05:55Z`，信号 `FAILED_POLL_EXHAUSTED`）
- **计费与清理**：本次任务申请 0 台 VM（**`0.00 CU`** 消耗）；`catclever` 余额 `2499.34 -> 2498.62 CU`（`-0.72 CU` 为期间不相关的 `holly_p5_v63_smoke_121` T4 任务消耗）；当前 `Active assignments: 0`、`Usage rate: 0.00/hr`，无任何残留实例。
- **PVE 日志**：`/root/colab_staging/_tasks/illmined_g4a100_r3/poll_log.txt`、`report.md`

### 无人值守挂机轮询结果（`illmined_g4a100_r4`，`2026-12-27`）
- **窗口**：`00:17:56Z -> 04:29:47Z`（`4h11m53s`，换代理后仍全为区域容量不足）
- **统计（48 轮 / 96 次尝试）**：
  - `G4`：`31 × 503` + `17 × no_capacity/unavailable`（`0` 命中）
  - `A100`：`30 × 503` + `18 × no_capacity/unavailable`（`0` 命中）
- **计费与清理**：本次任务申请 0 台 VM（**`0.00 CU`** 消耗，`0` 残留）；期间 `catclever` 余额变化（`2491.01 -> 2489.97 -> 2483.60 CU`）全部来自不相关的 `holly_p5_v63_a2_10k_121` L4 任务（未碰），`kaelina` 未碰。
- **本地日志**：`poll_log.txt` 已拉回本机；累计两轮 96 轮（192+20=212 次探测）均无 G4/A100 空位。

### 单次探测结果（`r5` on `catclever` + `r6` on `kaelina`，`2026-12-27`）
- **`catclever` (`illmined_bench_020_r5`)**：`G4`/`A100`/`L4` 均在 `2.1–2.7s` 返回 HTTP 412 `Allocation refused (precondition failed)`（因并存 `holly_p5_v63_a2_10k_121` L4 占满并发上限；未碰她，本任务 `0.00 CU`）。
- **`kaelina` (`illmined_bench_020_kaelina_r6`)**：完全空闲健康状态，`G4`/`A100`/`L4` 均在 `~197s` 返回 **`503 Service Unavailable`**（区域算力池全面满载；`1007.44 CU` 未动，`Active assignments: 0`，`0.00 CU`）。
- **代码状态**：`#019` (`137907d`)、`#020` (`54890b8`)、`#021` (`6b47c4f`) 均已推送至 `origin main`；`T4` 可能是目前唯一能秒开的卡（可考虑用 `T4` 15.3 GB 跑 `Qwen3-8B` BF16 16.4 GB + 同卡对比单层 pinned staging 提速）。

### 无人值守 `L4` 轮询结果（`illmined_l4_17_14_r7`，`2026-12-27`）
- **账号与目标**：仅 `kaelina` 上的 **`L4` (24 GB)**（`catclever` 未碰）
- **窗口与结果**：`07:58:43Z -> 11:24:50Z`（`~3h 26m`），**`48/48` 轮全部未拿到卡**（`FAILED_NO_L4`，每轮 ~195–198s，`0` 残留实例）
- **计费校验**：`kaelina` `1007.44 -> 1007.44 CU`（**`0.00 CU` 消耗**，`Active assignments: 0`，`Usage rate: 0.00/hr`）
- **累计结论**：两日来 `catclever` + `kaelina` 合计探测 `G4` / `A100` / `L4` 逾 **260 次全部区域满载**，仅 `T4`（15.3 GB）可稳定秒开；代码（`#019`/`#020`/`#021`）均已推送至 `origin main`（HEAD `6b47c4f`）。
