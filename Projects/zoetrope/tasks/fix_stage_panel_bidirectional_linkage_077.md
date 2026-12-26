---
id: fix_stage_panel_bidirectional_linkage_077
title: 修复右侧 4 主 Tab 与左侧舞台交互的 11 项双向联动断层
status: in_review
priority: high
tags:
- bugfix
- linkage
- ux
- bidirectional-sync
session: conversation://38cb688f-3a20-4694-90f0-fc79d0dd7280
---

# 修复右侧 4 主 Tab 与左侧舞台交互的 11 项双向联动断层

## 任务目标与背景
集中修复 #076 轻量化二分屏上线后暴露的全部 11 项右侧 4 主 Tab ↔ 左侧舞台双向联动断层：
1. [P0] #vs-tear-type 切换重置 stageDamageQuickKind="auto"，同步战损形态高亮与划线工具；
2. [P0] #stage-cloth-focus-bar fast path 补全 .cloth-focus-state-label、前/后撩标签与方向按钮、平/左/右方向按钮、以及后加载滑块的完整重绘同步；
3. [P0] 战损 pointerdown 修复 async await 竞态（pointerup 早于 await 结束导致 _damageStrokeDrag 悬挂与预览线残留）；
4. [P0] setRenderMode("reel") 强制退出 livePoseMode，清除残留提示与状态；
5. [P1] 🖌️ 涂鸦首屏补回可见「当前绘制图层」徽章并在跨层切换清空撤销栈时温和提示；
6. [P1] 衣物模式下拖/点舞台衣服自动切回穿脱子页并高亮右侧聚焦单件操控卡（而非折叠隐藏的旧 7 卡面板），收起侧栏时点击展开；
7. [P1] 从平移态切到 🎬 动作 Tab 自动清零 stagePanMode；
8. [P1] 战损撤销栈补齐湿身滑条（按单次手势快照）、预设、显隐开关、清空 L1/L2/伤痕、删单条 chip；
9. [P1] 战损/涂鸦切换子形态时实时同步 #stage-mode-hint 文案与状态，补齐 .stage-frame.live-orbiting #stage-canvas { cursor: grabbing }；
10. [P1] 凹造型模式下点左侧骨点按需展开侧栏；setLivePoseMode(true) 显式同步右侧动作 Tab；
11. [P2] 左侧悬停衣服时同步高亮右侧对应衣物胶囊（.is-stage-hovered）；静态提示文案对齐；Esc 仅在 wardrobe Tab 清空选中衣物；清理 vsPlaceTarget/stageDamageMoreBtn 死引用并补 vsMarkType change 监听。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - JS 语法检查：`5/5` 改动模块 `node --check` 全部通过；
   - 合并后 5 套全量回归单测（`Tests.test_bidirectional_linkage_077`、`test_lightweight_panel_076`、`test_workbench_overhaul_059`、`test_focus_stage_and_stroke_073`、`test_interactive_pose_ui_058`）：**Ran 30 tests in 6.827s — OK (30/30 passed)**；
   - 全部 15 项联动断层修复到位 + 桌面端二分屏恢复为清爽扁平的 **1:1 对称比例**（`minmax(0, 1fr) minmax(0, 1fr)`）；
   - 工程红线全部绿灯：`player.js` 精确 46 exports、`window.ZoetropeStage` 精确 34 冻结方法、`window.ZoetropeAccessories` 精确 11 冻结方法、100% `<label for>`、零重复 ID、零正 `tabindex`、启动零预载、Pass 1 `<= 8 samplers`、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`。
2. **交付与环境流向**：本地 `/Users/kael/Projects/zoetrope` 已合并落地 `web/{index.html,styles.css,player.js,ui_bindings.js,wardrobe_controller.js,damage_controller.js,live_stage_controller.js}` 与 `Tests/{test_bidirectional_linkage_077,test_lightweight_panel_076}.py`（原文件备份于 `/tmp/zoetrope_bak_077/`）；本地 `stage` 预览服务已通过 `env-manager` 重启（`http://127.0.0.1:18090/`）。
