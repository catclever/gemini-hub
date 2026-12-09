---
id: phase3_studio_12plants_v2_ep20_068
title: 'Phase 3: V2 ep20 12 株现成植物 + 金琥入库 Botanist Studio 36F 工坊'
status: completed
priority: high
tags:
- video36
- wan21-lora
- botanist-studio
- colab
session: 9d26d51e-f955-47d5-9543-cf820d764bd5
---

# Phase 3: V2 ep20 12 株现成植物 + 金琥入库 Botanist Studio 36F 工坊

## 任务目标与背景
将已生成的 V2 ep20 金琥 (plant_0050) 替换原 3D 草案入库为 36F 未发布草稿，并使用 V2 ep20 纯 BF16 在 kaelina Colab 上为 12 株已备好 ref_000_sq.png 的跨品系植物生成 49F 360° 旋转视频，切片为 440px 未发布草稿加载至 Botanist Studio 36F 工坊。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证 (Quality Verification)
- **单元测试**：`uv run --offline --with numpy --with pillow --with scipy --with imageio --with imageio-ffmpeg python -m unittest Tests/test_phase3_v2_batch_infer.py Tests/test_phase2_v2_lab.py -v` -> `Ran 8 tests in 0.035s (OK)`。
- **Colab 纯 BF16 `ep20` 生成（`kaelina` A100-Std）**：12 株预备植物（`plant_0014, 0018, 0019, 0038, 0065, 0099, 0114, 0125, 0126, 0128, 0130, 0184`）全部流式生成完毕并做 SHA256 校验落盘（单株耗时 `359.55s–416.07s`，峰值显存 `27.84–28.43 GB`），`colab stop -s psy-v3` 校验无残留会话（`Usage rate: 0.00/hr`，余额 `2360.77 CU`）。
- **440px 切片与视觉复核**：
  - `plant_0050`（金琥）V2 `ep20` 替换原 3D 草案为 `36F 未发布`（`ch=374.93, rx=7.39, webp=2041708, published=False`）。
  - 在 [plant_video36_pipeline.py](file:///Users/kael/Projects/psy_garden/tools/plant_video36_pipeline.py) 新增 `--sampling linear` 支持，12 株统一以 `--sampling linear --key-mode pockets --draft` 重切消除 `strict_pockets` 封闭白块与 `9–10` 帧跳帧，`plant_0184`（熊童子）改用 `woody_shaft` 锁枢轴使 `rx_amp_px` 由 `78.42px` 收敛至 `2.31px`（`crown_h=299.8`），逐株渲染灰底检验图与接触图目视通过。

### 2. 交付追踪 (Delivery Trace)
- 全部 13 个草稿图集与视频预览已通过 Mutagen 同步至 PVE `/root/Projects/psy_garden/src/assets/turntable_lab/`，主花园索引 `video36_index.json` 保持原有 5 株未受影响。
- 已停止 Mac 本地预览进程，并在 PVE 重启 `[psy_garden] env` 服务：`http://172.16.51.19:18087`（Botanist Studio 36F 工坊）与 `http://172.16.51.19:18088`（Web 预览），`curl -s http://127.0.0.1:18087/` 验证 HTTP 200 HTML 正常响应。
