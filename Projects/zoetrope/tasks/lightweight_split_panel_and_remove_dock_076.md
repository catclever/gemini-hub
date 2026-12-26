---
id: lightweight_split_panel_and_remove_dock_076
title: 终极轻量化二分屏：撤除舞台下方 Dock，右侧 380px 扁平单件聚焦大减肥
status: in_review
priority: high
tags:
- ui-overhaul
- lightweight-panel
- split-screen
- clean-stage
session: conversation://38cb688f-3a20-4694-90f0-fc79d0dd7280
---

# 终极轻量化二分屏：撤除舞台下方 Dock，右侧 380px 扁平单件聚焦大减肥

## 任务目标与背景
终极轻量化二分屏整理：
1. 左侧舞台彻底清空下方 Dock 与微操控条，只留顶部单行表情条 + 纯净 640×640 主舞台画布 + 画布右下角 3 枚极轻半透明悬浮小图标（✋ 平移 / 🔍 特写 / ↺ 复位）+ 凹造型按需悬浮（📸 存姿态 / ↺ 复位）。
2. 右侧面板瘦身至清爽 ~380–400px 扁平呼吸风（去掉多层嵌套厚边框与重阴影，改用极细分割线与留白），4 个顶层主 Tab（👗 衣物 / 🎬 动作 / ⚔️ 战损 / 🖌️ 涂鸦）作为唯一模式切换与属性面板：
   - 👗 衣物 Tab：用「顶部在穿衣物小胶囊 + 单件选中大操控区（56px 3D图 + 宽敞滑条 + 对称件左/右/双脱）」取代默认展开 7 张大卡的无底洞；创作按钮（AI 生衣/传画纸/传饰品）移入「3D 衣柜 / 饰品」子页顶部；
   - ⚔️ 战损 Tab：首屏只留 4 形态大钮 + 直划提示 + 一键湿身 + 4 预设 + 撤销/清空，其余 L2/L1 双卡/愈合/明细列表/JSON 收进底部折叠区；
   - 🖌️ 涂鸦 Tab：首屏只留色板/粗细/笔触/撤销清空与精简光影开关，1024×1024 UV 画板与 Oklab 四槽收进底部折叠区；
   - 追加衣物与导入动作保持 5 个独立右侧浮层面板。
3. 严守 46 exports / 34 ZoetropeStage / 11 ZoetropeAccessories / 100% <label for> / 零重复 ID / 零正 tabindex / 零启动预载 / Pass 1 <= 8 samplers。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - JS 语法检查：`4/4` 改动 JS 模块 `node --check` 全部通过；
   - 合并后 6 套全量回归单测（`Tests.test_lightweight_panel_076`、`test_workbench_overhaul_059`、`test_focus_stage_and_stroke_073`、`test_stage_ui_slim_060`、`test_asset_manager_web_050`、`test_stage_consolidation`）：**37/37 passed**（顺手将 `test_stage_consolidation.py` 对旧 `✋ 平移` 纯文本的断言对齐为圆形纯图标 `id="stage-pan-toggle-btn"` + `aria-label="抓手平移"`）；
   - 全部工程红线保持绿灯：`player.js` 精确 46 exports、`window.ZoetropeStage` 精确 34 冻结方法、`window.ZoetropeAccessories` 精确 11 冻结方法、100% `<label for>`、零重复 ID、零正 `tabindex`、启动零预载、Pass 1 `<= 8 samplers`、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`。
2. **交付与环境流向**：本地 `/Users/kael/Projects/zoetrope` 已合并落地 `web/{index.html,styles.css,player.js,ui_bindings.js,wardrobe_controller.js,damage_controller.js}` 与 4 套更新/新增测试（原文件备份于 `/tmp/zoetrope_bak_076/`）；本地 `stage` 预览服务已通过 `env-manager` 重启（`http://127.0.0.1:18090/`）。
