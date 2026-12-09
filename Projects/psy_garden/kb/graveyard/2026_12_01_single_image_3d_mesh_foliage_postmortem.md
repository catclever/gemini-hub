---
title: 'Post-Mortem: 单图 3D 网格模型在手绘细叶乔木上的系统性失效（TRELLIS v1 / Hunyuan3D-2.1 / Step1X-3D
  / TRELLIS.2）'
description: 实证 TRELLIS v1 / Hunyuan3D-2.1 / Step1X-3D / TRELLIS.2 在手绘细叶乔木（银杏）上的系统性拓扑与贴图失效（泥块化、碎屑噪点、L4
  贴图 OOM、十字插片树），禁止用于细叶手绘植物。
date: '2026-12-01'
---

# Post-Mortem: 单图 3D 网格模型在手绘细叶乔木上的系统性失效

- **日期**: 2026-12-01
- **实验设备**: Google Colab NVIDIA L4 (23,034 MiB, `sm_89`) + Hugging Face 官方 `TRELLIS.2` 1024 Space
- **对比样图**:
  - `plant_0050`（金琥 / Golden Barrel Cactus — 实心球冠紧凑多肉，对照组）
  - `plant_0134`（银杏 / Ginkgo Tree — 手绘黑线描边、细枝碎叶、高镂空树冠乔木，核心压测）

## 实测对比结果（4 家单图 3D 引擎全军覆没于细叶手绘树）

1. **`TRELLIS v1` (`microsoft/TRELLIS-image-large`, Colab L4)**
   - `plant_0134`: `167,210 tris`, `11.16 MB`, `27.0s` 推理 + `281.0s` 导出, 峰值 `11.88 GB`（默认导出旋转 180°，需 `--yaw-offset 180` 对齐）。
   - **失效模式**: 低分辨体素网格将银杏叶片间的空气镂空全部糊死，树冠变成暗绿/褐泥状实体团块（西兰花化），完全丢失金黄扇叶与黑线稿轮廓；在 `0050` 金琥上也存在暗洞穿孔与底部焦糊噪点。

2. **`Hunyuan3D-2.1` (`tencent/Hunyuan3D-2.1`, Colab L4, `bpy==4.0.0`)**
   - `plant_0134`: `40,000 tris`, `9.66 MB`, 形 `112.3s` (`7.63 GB`) + 绘 `209.9s` (`13.70 GB`)。
   - **失效模式**: 在实心 `0050` 金琥上表现极佳（棱刺锐利、无黑洞），但在 `0134` 银杏上，4 万面水密 SDF 强行挖洞导致树冠撕碎成发白掉色的漂浮纸屑浮点，512px 多视角扩散贴图洗掉了手绘黑描边与层次感。

3. **`Step1X-3D` (`stepfun-ai/Step1X-3D`, Colab L4)**
   - **失效模式**: `Step1X-3D-Geometry-1300m` 几何阶段可在 L4 跑通（`~10.1 GB`），但 `Step1X-3D-Texture` 多视角 SDXL VAE 编码瞬时需求 `21.03 + 3.94 GiB > 22.03 GiB` 触发 CUDA OOM（需 `A100 40GB/80GB`）；且同样属于水密网格 + 多视角贴图范式，无法解决碎叶拓扑瓶颈。

4. **`TRELLIS.2-4B` (`microsoft/TRELLIS.2`, 1024 O-Voxel, 300k tris, HF Space)**
   - **失效模式**: 虽然在紧凑实心 `0050` 金琥上表现顶级，但在扁平手绘 `0134` 银杏上直接退化为 **PS2 时代十字交叉平面插片树（Cross-Billboard Planes）**，侧面观看直接露出正交纸片骨架；此外其开源权重强依赖 Meta 门禁模型 `facebook/dinov3-vitl16-pretrain-lvd1689m`，存在地区访问限制。

## 刚性避坑禁令
- **严禁**再将通用「单图转 3D Mesh / GLB」管线用于细枝、碎叶、镂空冠层或手绘黑描边植物（乔木/蕨类/草本）。
- 细叶与手绘线稿物种统一采用 **`Openloop Video 36F`（440px 高清图集）** 或探索**自训练原生 360° 旋转生成模型**。
