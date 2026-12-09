---
id: zoetrope_mvp_uv_reel_prototype_002
title: 搭建 Zoetrope Phase 1 UV 灯筒烘焙器与实时涂鸦走马灯 MVP 预览台
status: completed
completed_at: 2026-12-09T04:40:04.922Z
priority: high
tags:
- mvp
- graphics
- uv-reel
- webgl
- blender
session: conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30
---

# 搭建 Zoetrope Phase 1 UV 灯筒烘焙器与实时涂鸦走马灯 MVP 预览台

## 任务目标与背景
在确认 zoetrope Git 拓扑与初始素体比例（3 头身 Q 版 vs 6.5 头身）后，启动 Phase 1 最小可交互验证（MVP），纯本机零云端 GPU 费用验证「灯筒 UV 场 × 可抽换画纸 × 实时涂鸦 × 水彩光影」：
1. 补齐项目初始化元数据（IRON_RULES.md、git_status.md）。
2. 编写 Blender 离线烘焙脚本：构建 1 套标准带布料模拟的素体，渲染 16 帧无缝循环小动作灯筒（待机歪头 + 轻摆手 + 微风摆裙），输出 12-bit 无损 reel_uv.webp 与真实 3D AO/法线/部位 ID 的 reel_aux.webp。
3. 搭建纯 2D WebGL2 走马灯交互预览台：支持 Seam-Aware 4-tap UV 解码（禁用 Premultiplied Alpha）、2 套静态纸娃娃画纸 0ms 秒切、右侧实时涂鸦画板即时驱动左侧小人、一拍二（12 FPS）/ 丝滑节拍切换与鼠标提灯光照 + Surface Map Oklab 换色。
参考架构文档：kb/zoetrope_uv_reel_architecture_and_mvp.md（由对话 conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30 起草）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 用户已确认规格（2026-12-08）
- **首测素体比例**：`preset_stylized_6h`（6.5 头身少女/少年素体，修长体态，贴近常规换装纸娃娃）。
- **待确认**：项目环境拓扑与 Git 策略（`Local` / `PVE-Native` / `Pure-Remote`）。

## 环境初始化已完成（2026-12-09）
- `PVE-Native` 拓扑、Mutagen 双向同步（`zoetrope` -> `Antigravity:/root/Projects/zoetrope`）、PVE `main` 分支初始化、`IRON_RULES.md`（预留端口 `18090`）与 `git_status.md` 已全部就绪；本任务直接从 Blender 离线 UV 灯筒烘焙脚本与 WebGL2 走马灯交互预览台开发启动（需在 PVE 侧按需安装无头 Blender / `bpy`）。

## 拓扑已迁回 Mac 本地（2026-12-09）
- 用户决定取消 PVE 同步（PVE 仅 4 GiB 内存且无 GPU），已终止 `zoetrope` Mutagen 会话并删除 `/root/Projects/zoetrope`。
- 本任务直接在 Mac 本地 `/Users/kael/Projects/zoetrope`（`Local` 拓扑，Blender / WebGL2 本机全量可执行，本地预览端口 `18090`）推进。
