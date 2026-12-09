---
title: V2 ep20 显存常驻 Colab 批量流水线与暗橄榄 QA 定标规范
description: 沉淀 V2 ep20 显存常驻四阶段、PVE Watchdog 抗断连与暗橄榄抠图/旋向人工定标规范（Batch 3 实战验证）
date: '2026-12-08'
---

# V2 ep20 显存常驻 Colab 批量流水线与暗橄榄 QA 定标规范

## 1. 常驻模型与看门狗驱动架构 (`#076`)
- **入口脚本**：`tools/turntable_model_lab/phase3_v2_batch_infer.py --persistent-models` + `tools/turntable_model_lab/pve_colab_batch_driver.py`
- **四阶段串行常驻内存律（严守 L4 53 GB Host RAM 上限）**：
  1. **Stage 1（T5）**：按 `vram_gb < 35` 启用 `fp8_t5`，一次性编码全部提示词与去重负向词至 CPU 后立即卸载释放；
  2. **Stage 2（CLIP）**：一次性编码全部输入图至 CPU 后立即卸载释放；
  3. **Stage 3（VAE + BF16 DiT）**：仅加载一次 WanVAE（驻留 CPU）与 pure BF16 DiT + V2 `ep20` LoRA（L4 下 `blocks_to_swap=24`）；
  4. **Stage 4（逐株推理 + 零重载 Gate 2）**：复用 `prompt_args._vae`；显存不足解码时临时卸载 DiT 至 CPU；落地后立即运行 Gate 2，并在同一常驻模型中对未过株用 `seed=1024` 零重载重试一次；原子写入 `metrics_phase3.json` 并刷出单行 `DONE_PLANT_JSON {...}`。
- **PVE 驱动加固要点**：
  - 抢卡前核验 LoRA 分片 `28` 块总字节 `718443976` 与聚合 SHA256 `dbdbc8ee74940fdb523345128708bad4396a8b0a4c935d6e3283515e43888d4d`（异常时通过 `--auto-repair-lora-path` 自愈）；
  - Watchdog 捕获 `Connection was lost.` / `client.connection_ready.is_set()` 5 秒强杀卡死进程；检查 `required_marker="REMOTE_CMD_EXIT rc=0"` 对抗 `colab-cli 0.8.0` 远程抛错却返回 `rc=0` 的静默缺陷；
  - `colab_exec_py(..., use_watchdog=True)` 在幂等初始化（`retries=3`）与 `--setup-only`（`retries=2`）阶段自动重试，推理阶段保持 `retries=1` 以立即触发成品收割与暖重连/重开；`stop_session_cleanly` 与 `provision_gpu_with_wait` 通过 `state.client.list_assignments()` 校验清理失效本地会话；新 VM 代理预热 `10s`、`--max-vm-tries` 默认 `6`。
- **实测效能**：Batch 3（30 株 L4）总推理时间由 Batch 2 的 `26,308.7s`（均 `877.0s/株`）降至 `19,950.1s`（单种子均 `~624s / 10.4 min`，峰值显存 `18.95 GB`，含 `plant_0026`/`0027` 两次零重载重试），实耗 `kaelina` **16.60 CU**。

## 2. 暗橄榄（`#6D674E`）复检与抠图/旋向禁令
- **`strict_pockets` 绿叶/深枝边界规则**：白花植物（如 `plant_0349` 大花四照花、`plant_0369` 车窝草）的枝干夹缝纯白空洞往往半侧贴花瓣、半侧贴绿叶/深枝，导致纯看 `ring_luma < 178.0 and ring_petal_ratio < 0.35` 时整块纯白背景洞被拒删。`tools/build_video_turntable_atlas.py` 已增补 `(ring_petal_ratio < 0.58 and (ring_green_ratio >= 0.08 or ring_dark_ratio >= 0.14))` 条件：清净绿色/深木质包围孔洞，同时 `ring_petal_ratio >= 0.60, green=0` 的真白花高光（`plant_0177`、`0349` 苞片、`0369` 伞花）仍完好保留。
- **严禁凭 `likely_ccw_spin` / 正 `dx` 盲翻**：光流法在高低前后株型不对称时会受后排高冠右移影响给出假阳性正 `dx`（Batch 3 实证 `plant_0010` 射干：`dx=+92.53/+40.27` 触发 `likely_ccw_spin`，但 `f0..f10` 局部放大显示前排橙花与下部叶扇明确自右向左扫过主干，本身即为真 CW）。凡 `likely_ccw_spin` / `ambiguous` 必须先渲染 `f0, f2, f4, f6, f8, f10` 局部放大条带对照真 CW 样本肉眼追踪前排特征确认后，方可加 `--reverse-first-half`。
