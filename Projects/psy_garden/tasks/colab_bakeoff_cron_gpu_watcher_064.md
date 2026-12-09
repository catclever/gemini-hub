---
id: colab_bakeoff_cron_gpu_watcher_064
title: 每30分钟自动探测 Colab A100/L4 并执行三模型 3D 盲测打擂
status: completed
priority: medium
tags:
- colab
- bakeoff
- cron
- 3d
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

在 **Google Colab NVIDIA L4 (24GB, `sm_89`)** 上完成三模型 3D 图生 GLB 盲测打擂（`TRELLIS v1` vs `Hunyuan3D-2.1` vs `Step1X-3D`，盲测样图：`plant_0050` 金琥、`plant_0134` 银杏），并完成本地 `440px` Studio HBAO 36 帧转盘渲染与四向对比长图人工视觉验收。

### 关键发现与环境解决
- 解决 Colab 宿主机 `CUDA 13.0` 与三家 PyTorch `2.5.1+cu124` 扩展编译不匹配问题：通过 `micromamba` 独立部署 `/content/cuda124` (`nvcc 12.4.131`) 并动态注入 `TORCH_CUDA_ARCH_LIST=8.9`，三家 CUDA 扩展均编译成功。
- **`Hunyuan3D-2.1` 官方 `bpy==4.0` 适配**：从 Blender PyPI 源（`https://download.blender.org/pypi/`）成功安装 `bpy==4.0.0`，配合形/绘两阶段显存隔离（先批量跑完 shape 再释放显存跑 6 视角 512px paint），在 L4 24GB 上稳定跑通（峰值 `13.70 GB`）。
- **`Step1X-3D` 显存边界实证**：第一阶段几何生成（`Step1X-3D-Geometry-1300m`）在 L4 上跑通（`10.06 GB` / `10.19 GB`），第二阶段 SDXL 贴图编码（`Step1X-3D-Texture`）因瞬时需 `21.03 + 3.94 GB > 22.03 GiB` 触发 OOM，实证其贴图阶段必须使用 `A100 40GB/80GB`。

## 验证结论
### 1. 质量与实测指标（Colab L4 + 本地 440px Studio HBAO 渲染）
- **`TRELLIS v1` (`microsoft/TRELLIS-image-large`)**：
  - `plant_0050`：setup `234.46s` / load `64.86s` / infer `29.08s` / export `324.91s` / 峰值显存 `11.43 GB` / GLB `10,171,552 B` / `138,347 tris` / WebP `1,623,766 B`（`--yaw-offset 180` 正向对齐）。视觉表现：球体存在暗洞与底部焦糊噪点。
  - `plant_0134`：infer `27.02s` / export `280.96s` / 峰值显存 `11.88 GB` / GLB `11,160,448 B` / `167,210 tris` / WebP `1,552,446 B`（`--yaw-offset 180` 正向对齐）。视觉表现：树冠粘连成暗绿泥块、丢失银杏金黄碎叶通透感。
- **`Hunyuan3D-2.1` (`tencent/Hunyuan3D-2.1`, 6-view 512px PBR)**：
  - `plant_0050`：setup `77.99s` / shape `112.50s` (`7.63 GB`) + paint `226.31s` (`13.37 GB`) / GLB `9,713,752 B` / `40,000 tris` / WebP `2,160,496 B`（`--yaw-offset 0` 正向对齐）。视觉表现：棱沟与金刺清晰锐利、无黑洞焦糊，接近 `TRELLIS.2` 参考水准。
  - `plant_0134`：shape `112.31s` (`7.63 GB`) + paint `209.92s` (`13.70 GB`) / GLB `9,659,384 B` / `40,000 tris` / WebP `2,815,196 B`（`--yaw-offset 0` 正向对齐）。视觉表现：四向保持金黄银杏叶色与通透树冠轮廓，仅外缘有少量碎叶浮点。
- **`Step1X-3D` (`stepfun-ai/Step1X-3D`)**：
  - setup `442.99s`，几何阶段成功（`0050`: `190.24s` / `10.06 GB`；`0134`: `173.16s` / `10.19 GB`），贴图阶段在 L4 `22.03 GiB` 显存上限 OOM（详见 [metrics_step1x3d.json](file:///Users/kael/Projects/psy_garden/tools/candidates/glb_lab/bakeoff_out/metrics_step1x3d.json)）。
- **四向对比长图视觉验收通过**：
  - [bakeoff_plant_0050_showdown.jpg](file:///Users/kael/.gemini/antigravity/brain/17a5742c-a0d8-4257-87f1-28db90899b2f/bakeoff_plant_0050_showdown.jpg)（`1906×1956`）
  - [bakeoff_plant_0134_showdown.jpg](file:///Users/kael/.gemini/antigravity/brain/17a5742c-a0d8-4257-87f1-28db90899b2f/bakeoff_plant_0134_showdown.jpg)（`1906×1956`）

### 2. 交付与算力停机追踪
- GLB 与指标产物：[bakeoff_out](file:///Users/kael/Projects/psy_garden/tools/candidates/glb_lab/bakeoff_out/)
- 本地 440px Studio HBAO 转盘图集：[bakeoff_renders](file:///Users/kael/Projects/psy_garden/tools/candidates/glb_lab/bakeoff_renders/)（`src/assets/turntable_lab/plant_0050_video36` 与 `plant_0134_video36` 零修改）
- Colab 停机核验：`colab stop -s psy-bakeoff` 已输出 `[colab] Session terminated.`，`check_colab_ccu.py` 实测 `ACTIVE_COUNT: 0`、`consumption_rate_hourly: 0.0`、`paid_compute_units_balance: 1492.20 CU`（本轮实际消耗 `4.11 CU` ≈ `\$0.41`）。
