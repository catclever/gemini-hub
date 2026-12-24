---
id: universal_accessory_multislot_and_fit_tuning_061
title: 通用饰品体系 Phase 2：同域多饰品叠戴、选挂点导入与舞台微调器
status: backlog
priority: medium
tags:
- accessories
- sockets-3d
- multi-slot
- live-2.0
- ux
session: null
---

# 通用饰品体系 Phase 2：同域多饰品叠戴、外部 GLB 选挂点导入与舞台微调器

## 背景与前置依赖
承接 `#027`（通用饰品挂点体系 Phase 1：角色标准 3D 挂点 `sockets_3d` + 刚性/细颈/贴肤三类装配底座 + `customGlbUrl` 运行时挂载），本任务在前端衣橱交互与状态模型层面释放完整「通用饰品」体验，衔接 `#052`（Colab 3D 配饰生成）与 `#059`（右侧衣橱面板一体化重构）。

## 核心能力范围
1. **同域多件饰品同时叠戴（Multi-Accessory Attachment List）**：
   - 在 `web/wardrobe_state.js` 与 `web/live_stage_controller.js` 中扩展饰品挂载集合（不再局限于旧单槽位 1:1 覆盖），支持同一部位/多挂点同时佩戴多件饰品（如左发卡 + 右发卡 + 眼镜 + 耳环、左手道具 + 右手道具、翅膀 + 背包等），并完整写入 `#050` Lookbook 整套穿搭快照。
2. **外部 `.glb` / `#052` 3D 饰品一键选挂点导入**：
   - 在导入工作流（与 `#051`/`#052` 和 `#059` 融合）支持上传任意外部 `.glb` 后直接从 18 个标准语义挂点（头顶/鼻梁/左鬓/右鬓/左耳/右耳/颈部/锁骨/后背/腰后/左手/右手等）点选挂载并立即在 360° 舞台试穿入库。
3. **舞台内实时微调器（可选，待用户确认具体交互形态）**：
   - 针对任意已佩戴饰品提供轻量位置（上下/前后/左右）、旋转（俯仰/歪斜/朝向）与缩放滑块微调，实时在舞台看到贴合效果并按「饰品 × 角色」持久化至 `#050` `AssetStore` Overlay（`fit_by_character`）与 Lookbook，解决异形发型/跨体型/第三方模型毫米级审美贴合问题。

## 参考规范
- 前置依赖：`#027`（Phase 1）、`#050`、`#051`
- 协同任务：`#052`（Colab 3D 生成）、`#059`（右侧衣橱重构）

## 补充需求（2026-12-24 确认）
4. **新帽子入库自动头颅防穿模包覆（`hat_envelope` 可选开关）**：
   - 在外部 `.glb` / `#052` Colab 3D 配饰入库工作流中，复用 `#027` [accessory_sockets.py](file:///Users/kael/Projects/zoetrope/parts/accessory_sockets.py) 的纯 Python **3D 穹顶包覆外扩**算法作为可选开关（「自动按头颅防穿模贴合」），自动检测各角色头颅顶点（小安含 `state_ears_compressed` 受压态、公主含高马尾发髻）是否穿出帽壁并平滑外撑至零穿发，覆盖紧身针织帽、贝雷帽、头盔及 AI 生成的异形帽。
   - 配套锚点容错：对于带长飘带/垂饰的不对称新帽子，支持切换 `anchor_mode: "center"`（或帽口中心原点）并结合舞台实时微调滑块对齐；同时预留可选扩展——复用小安 `state_ears_compressed` 形态键机制，后续可按需为公主 `anime_head_3d.glb` 烘焙 `state_hair_tucked` 以支持紧包帽收平后脑高马尾发髻。
