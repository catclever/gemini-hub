---
id: zoetrope_architecture_and_bc_docs_001
title: 确定 Zoetrope 方向 A 核心架构并撰写方向 B/C 独立构想文档
status: completed
priority: medium
tags:
- architecture
- graphics
- docs
session: conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30
---

# 确定 Zoetrope 方向 A 核心架构并撰写方向 B/C 独立构想文档

## 变更概述
完成 Zoetrope 项目选型收束与三路线架构沉淀：
1. 确立方向 A（动作 UV 场灯筒 Reel × 静态画纸 Sheet + Surface Map）为 zoetrope 核心架构，并录入知识库 kb/zoetrope_uv_reel_architecture_and_mvp.md（含 12-bit 无损 UV 编码、Seam-Aware 滤波、非预乘解码与 Phase 1 涂鸦 MVP 规范）。
2. 按用户要求在工作区根目录独立产出两份后续迁移用前沿图形学构想文档：
   - direction_b_animatable_watercolor_gaussians.md（方向 B：可驱动水彩高斯笔触人偶 2DGS + 材质笔触 + 模块化换装）
   - direction_c_realtime_neural_redraw.md（方向 C：3D G-Buffer 灰模木偶 × 流式神经实时重绘 + 煮线美学 + UV 锚定噪声）

## 验证结论
- 质量与功能验证：已通过 knowledge-manager `kb_audit` 无墓地冲突校验，两份根目录构想文档与 `kb/zoetrope_uv_reel_architecture_and_mvp.md` 均已落盘校验非空、格式完整。
- 交付与环境流向：产物位于 `/Users/kael/Projects/zoetrope/direction_b_animatable_watercolor_gaussians.md`、`/Users/kael/Projects/zoetrope/direction_c_realtime_neural_redraw.md` 及 `~/.gemini/Projects/zoetrope/kb/zoetrope_uv_reel_architecture_and_mvp.md`。

## 验证结论
- [x] 核心逻辑已实现并通过验证
