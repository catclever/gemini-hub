---
id: stage_topbar_mru_actions_and_slim_controls_060
title: 舞台主控瘦身与动作系统整合（上方 MRU 动作条 + 下拉动作库 + 悬浮存姿态 + 独立工坊面板）
status: completed
completed_at: 2026-12-24T09:16:18.063Z
priority: high
tags:
- ui-overhaul
- stage-layout
- mru-actions
- floating-panels
session: conversation://38cb688f-3a20-4694-90f0-fc79d0dd7280
---

# 舞台主控瘦身与动作系统整合（上方 MRU 动作条 + 下拉动作库 + 悬浮存姿态 + 独立工坊面板）

## 任务目标与背景
Zoetrope 舞台主控与统一动作系统整理（不改动 Drawer 01 内部，留给 #059）：
1. 顶栏去噪：移除超长副标题保持单行；主位聚焦小安/公主 + 全身/半身，⚡ Live / 🎞️ 离线灯筒视觉降权至右侧状态胶囊旁。
2. 动作条移至舞台上方 + MRU 最近使用优先 + 统一「更多动作 ▾」下拉动作库：默认显示最近使用前 5 个动作胶囊（localStorage 持久化）+ 暂停 + 更多 ▾；下拉浮层聚合全量动作浏览/筛选/搜索/收藏/删除，顶部提供「✨ AI 图生姿态（#048）」与「📥 导入外部动作」两个独立右侧工作面板入口（不遮挡左侧 640×640 舞台），不再重复放存姿态按钮。
3. 凹造型上下文悬浮按钮：仅进入凹造型模式或存在自定义姿态偏移时，在舞台画布角落浮出「📸 存为姿态」+「↺ 复位」胶囊，点击弹出轻量命名+微呼吸保存框。
4. 舞台下方大瘦身：🖐️ 拖拽凹造型归位进唯一 5 模式画布工具栏（观览/平移/凹造型/画笔/划痕 + 右侧眨眼/特写）；视角/头模压成单行紧凑条；倍速/FPS/IK/XPBD/Pose 导入导出/长提示文收纳进默认折叠 <details>「⚙️ 物理与录制」，解除桌面端 Sticky 溢屏裁切。
5. 严格保持 Drawer 01 内部不变、player.js 精确 46 exports、window.ZoetropeStage 精确 34 冻结方法、100% <label for> 配对、零正 tabindex 与零 2D 预加载红线。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - JS 语法检查：`web/{asset_registry,live_stage_controller,asset_manager_controller,pose_extract_controller,player}.js` 全部通过（5/5 OK）；
   - 合并后 9 套全量回归单测（`Tests.test_stage_ui_slim_060`、`test_stage_consolidation`、`test_asset_manager_web_050`、`test_image_to_pose_web_048`、`test_garment_gen_web_051`、`test_live_zoetrope_028`、`test_live_zoetrope_032`、`test_anime_head_3d_web_033`、`test_live_dual_lift_ui_034`）：**59/60 passed**（`#060`、`#041`、`#050`、`#048`、`#051`、`#028`、`#032`、`#033` 全部 100% 通过；唯一 1 项失败为 `#034` `test_09` 既有上臂胶囊半径 `0.026 != 0.041` 历史断言，与本次零改动物理文件的 UI 整理无关）。
   - 验证关键不变量：`#drawer-wardrobe` 与改动前字节一致、`player.js` 精确 46 named exports、`window.ZoetropeStage` 精确 34 冻结方法、100% `<label for>` 配对、零正 `tabindex`、Live 启动零 2D/GLB/AI 工坊预加载、Pass 1 `<= 8 samplers`。
2. **交付与环境流向**：本地 `/Users/kael/Projects/zoetrope` 已合并落地 `web/{asset_registry,live_stage_controller,asset_manager_controller,pose_extract_controller,player}.js`、`web/index.html`、`web/styles.css` 与 `Tests/{test_stage_ui_slim_060,test_image_to_pose_web_048,test_live_zoetrope_028}.py`（原文件备份于 `/tmp/zoetrope_bak_060/`）；本地 `stage` 预览服务已通过 `env-manager` 重启（`http://127.0.0.1:18090/`）。
