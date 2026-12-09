---
id: upgrade_5_legacy_220px_to_v2_ep20_440px_072
title: 升级 5 株老 220px 植物至 V2 ep20 440px 草稿并修正折返与旋转方向
status: completed
priority: high
tags:
- video36
- wan21-lora
- upgrade-440px
- colab
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

# 升级 5 株老 220px 植物至 V2 ep20 440px 草稿并修正折返与旋转方向

## 任务目标与背景
使用 V2 ep20 (kaelina Colab A100 纯 BF16) 重新生成并升级 5 株早期 220px 植物 (plant_0000 孔雀竹芋, plant_0003 虞美人, plant_0005 羅漢松, plant_0013 王族海棠, plant_0054 鐵筷子屬) 至 440px 高清未发布草稿，根治 0003/0005/0000 的 180° 折返问题，并本地统一 plant_0128 水杉旋转方向为顺时针。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（代码单测 + 推理校验 + 视觉/物理复检）
- **单测回归**：`uv run --offline --with numpy --with pillow --with scipy --with imageio --with imageio-ffmpeg python -m unittest Tests/test_phase3_v2_batch_infer.py Tests/test_phase2_v2_lab.py -v` -> **Ran 10 tests in 0.181s, OK**（覆盖 `SPECIES_PROFILES["legacy5"]`、`build_v2_prompt`、`_detect_basal_core_root` 与 `--sampling linear`）。
- **Colab V2 `ep20` 纯 `bf16` 推理与完整性校验（`kaelina` L4，`psy-v3b`）**：
  - 5 株全部完成 49F 512×512 纯 `bf16` 推理（`blocks_to_swap=24`, `peak_vram=15.5–16.09 GB`）并在 PVE 与 Mac 端双重通过 SHA256 校验：
    - `plant_0000` 孔雀竹芋：`sha=3620329ce665`, `1,538,869 B`
    - `plant_0003` 虞美人：`sha=c3b62b4b3410`, `1,554,685 B`
    - `plant_0005` 羅漢松：`sha=d34c237596ad`, `1,664,560 B`
    - `plant_0013` 王族海棠：`sha=40f60ab9b84b`, `1,705,941 B`
    - `plant_0054` 鐵筷子屬：`sha=a4db98ada03d`, `1,673,584 B`
  - **算力与清理**：`colab sessions` 确认 `No active sessions found on server`，`colab usage` 确认 `Usage rate: 0.00/hr`, `Active assignments: 0`，余额 `2356.22 CU`（全程 5 株仅耗约 `4.55 CU`）。
- **440px 草稿切图与逐株视觉验收**：
  - 旧版 5 株 `220px` 素材已完整备份至 `tools/turntable_model_lab/legacy_220px_backup/`。
  - `plant_0128` 水杉已本地 `--reverse-first-half --sampling linear --key-mode pockets --draft` 翻转为顺时针（`reverse_spin: true`, `net_dx: -85.85`, `reversal_windows: 0`, `rx_amp_px: 1.98`）。
  - 5 株老图全部升级为 `440×440` `published: false` 草稿，经原始帧、暗橄榄底 36 帧联系表与逐帧转向比对确认：**全部 5 株均为真实单向顺时针 360° 立体旋转、零 180° 回弹反转、根部红点锚点全程锁定**；针对 `plant_0054`（鐵筷子屬）暗底复检发现 `pockets` 抠穿奶白花瓣的问题，已切换为 `--key-mode strict_pockets` 重切并复检确认花瓣完全实体不穿孔（`webp_bytes` 从 2.81 MB 降至 1.96 MB）。

### 2. 交付与同步追踪
- **PVE Mutagen 同步与服务健康**：`ssh Antigravity` 校验 `/root/Projects/psy_garden/src/assets/turntable_lab/` 下 6 株目标（`0000/0003/0005/0013/0054/0128`）`metadata.json` 与 `atlas_36.webp` 时间戳、分辨率（`440x440`）、`published: false`、`key_mode` 及 `reverse_spin` 字段均与 Mac 一致；`video36_index.json` 仅保留已发布物种（`plant_0134`、`plant_0177`）；PVE Botanist Studio（`http://172.16.51.19:18087`，`HTTP 200`）与 Web Preview（`http://172.16.51.19:18088`，`HTTP 200`）在线可预览。
