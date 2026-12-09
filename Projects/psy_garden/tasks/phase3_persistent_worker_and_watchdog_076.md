---
id: phase3_persistent_worker_and_watchdog_076
title: V2 ep20 显存常驻连跑模式与 PVE 断连秒杀自检驱动升级
status: completed
priority: high
tags:
- video36
- colab
- performance
- driver
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

## 任务目标
消除 Batch 2 复盘中定位的三大时间与成本损耗，重构云端推理入口与 PVE 守护驱动：
1. 在 `tools/turntable_model_lab/phase3_v2_batch_infer.py` 新增 `--persistent-models` 进程内驻留模式：先一次性用 T5（`--fp8_t5` 当 `vram_gb < 35`）编码全部待跑文本提示词与去重负向词到 CPU 后立即卸载释放 T5；再一次性用 CLIP 编码全部输入图到 CPU 后卸载释放 CLIP（严守 L4 53GB Host RAM 上限，避免三模型同时驻留 OOM）；随后仅加载一次 WanVAE（驻留 CPU）与 pure BF16 DiT + V2 `ep20` LoRA（含 `patch_musubi_bf16_lora_memory()` 与 `select_bf16_infer_blocks_to_swap()`），按株串行调用 `wan_generate_video.generate()` + `decode_latent()`（复用 `prompt_args._vae = vae` 并在 OOM 时临时将 DiT 退至 CPU），每株落地后立即执行 Gate 2 质检与 `seed=1024` 显存内零重载重试，原子更新 `metrics_phase3.json` 并刷新输出单行 `DONE_PLANT_JSON {...}` 哨兵信号。
2. 抽离并工程化可复用的 `tools/turntable_model_lab/pve_colab_batch_driver.py`（支持 `--batch-name`、`--ids-file`、`--persistent-models`、`--auto-slice`）：
   - 抢卡前 Pre-flight 强校验：校验证书束、脚本及 `/root/colab_staging/phase3_chunks/lora_part_*` 总字节数（`718443976`）与聚合 SHA256，校验不过拒绝调 `colab` assign（支持 `--auto-repair-lora-path` 自愈重切）；
   - 流式 stdout/stderr Watchdog：实时逐行监控 `colab exec`，检测 `RuntimeError: Connection was lost.`、`Websocket connection closed` 等致命断连模式后 5s 内强杀卡死子进程，或无输出超时（默认 360s）强杀，杜绝 40 分钟死等；
   - 断连后自动回收云端已产出的未下载 MP4，区分热重连或清理重开新机；
   - 后台线程监听 `DONE_PLANT_JSON`（带 `token_lock` 刷新令牌防 1h 过期 + `metrics_lock` 合并元数据）并发拉取并校验 SHA256，支持在 PVE 端用 `uv run --with numpy --with pillow --with scipy --with imageio --with imageio-ffmpeg` 直接调用 `tools/plant_video36_pipeline.py --mode single360 --stages atlas --sampling linear --auto-key-mode --draft` 完成自动切图；
3. 在 `Tests/test_phase3_v2_batch_infer.py` 新增完整单测覆盖上述两模块。

## 参考知识库
- `~/.gemini/Projects/psy_garden/kb/wan21_turntable_lora_v2_recipe.md`
- `~/.gemini/Projects/psy_garden/kb/graveyard/musubi_wan21_bf16_lora_cpu_oom_and_fp8_cast.md`
- `~/.gemini/Projects/psy_garden/kb/turntable_440px_hd_spec_and_3d_routing.md`

## 验证结论（单测阶段，待 Batch 3 云端实跑全链路收官验收）
- **质量验证**：`dev` 沙盒执行 `uv run --offline --with numpy --with pillow --with scipy --with imageio --with imageio-ffmpeg python3 -m unittest -v Tests/test_phase3_v2_batch_infer_task_persistent.py`（终稿后最后一次运行），**13 tests passed in 6.522s（13 passed, 0 failed）**；合并前含 QA Gate 与 Studio 回归共 **43 tests passed in 9.925s**。
- **合入记录**：由 `merger` 按 SHA256 精确合入 [phase3_v2_batch_infer.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase3_v2_batch_infer.py) (`80447` B)、[pve_colab_batch_driver.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/pve_colab_batch_driver.py) (`51227` B) 与 [test_phase3_v2_batch_infer.py](file:///Users/kael/Projects/psy_garden/Tests/test_phase3_v2_batch_infer.py) (`37116` B)，并清理临时草案。

- **热修验证**：已修复 `patch_musubi_bf16_lora_memory()` 中多余 `)` 匹配 bug 与 `colab-cli 0.8.0` 远程抛错仍返回 `rc=0` 的静默漏网问题；`dev` 重跑终稿沙盒单测 `Tests/test_phase3_v2_batch_infer_task_hotfix.py`：**Ran 15 tests in 6.612s — OK (15 passed, 0 failed)**，由 `merger` 精确按 SHA256 合入并清理草案。

- **全链路实跑与二次韧性加固验收**：
  - 夜间 Batch 3（30 株，`kaelina` L4 `--persistent-models --auto-slice`）全程零 28GB DiT/VAE 重复重载与零主机 OOM（单株推理 `620.0s–625.6s` / `10.4 min`，峰值显存 `18.95 GB`，`plant_0026`/`plant_0027` 在常驻显存内零重载触发 Gate 2 `seed=42 -> 1024` 重试并双双翻盘为 `PASS`；总算力时间由 Batch 2 的 `26,308.7s` 降至 `19,950.1s`）。
  - 针对 05:30 Colab API 代理波动期暴露的 `setup` 单次 `Connection was lost.` 误杀健康实例与僵尸本地状态问题，顺手加固 `pve_colab_batch_driver.py`（`colab_exec_py(..., use_watchdog=True)` 支持 `retries`，`stop_session_cleanly`/`provision_gpu_with_wait` 对齐 `list_assignments()` 清理失效会话，预热延至 `10s`，默认 `--max-vm-tries 6`），续补单测 `python3 -m unittest -v Tests/test_phase3_v2_batch_infer.py`：**Ran 17 tests in 6.886s — OK (17 passed, 0 failed)**；断点续传以单卡连续跑通剩余 17 株至 `COLAB_BATCH_DRIVER_COMPLETE batch=batch3_30 verified=30/30`。
- **停机与交付核验**：`kaelina` 返回 `No active sessions found on server`（`Usage rate: 0.00/hr`, `Active assignments: 0`, 余额 `2297.75 CU`）；PVE Botanist Studio（`:18087`）实时扫描 `HD_440=104`, `LEGACY_220=0`；受保护文件未改动。
