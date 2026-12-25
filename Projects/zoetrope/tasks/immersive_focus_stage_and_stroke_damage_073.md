---
id: immersive_focus_stage_and_stroke_damage_073
title: 单屏沉浸聚焦舞台、C+A 直划战损与单件衣物微操控条（含左右单边脱袜/鞋/手套）
status: in_review
priority: high
tags:
- ui-overhaul
- focus-mode
- stroke-damage
- single-item-drape
- symmetric-wear
session: conversation://38cb688f-3a20-4694-90f0-fc79d0dd7280
---

# 单屏沉浸聚焦舞台、C+A 直划战损与单件衣物微操控条（含左右单边脱袜/鞋/手套）

## 任务目标与背景
将 Zoetrope 主舞台升级为「默认纯净单屏沉浸聚焦 + 上下文极薄悬浮微条 + 右侧按需展开资源抽屉」：
1. 默认单屏沉浸聚焦态：主舞台居中大视野（保留顶部单行表情条与底部纯图标 Dock），右侧属性面板平时默认收起（不常驻占掉半屏），仅在需要挑选/添加衣物、饰品、管理动作库或点开「⋯」进阶时从右侧按需展开。
2. ⚔️ 战损（C+A 沉浸直划）：直接在衣服/皮肤上按住拖拽划线——划线方向自动决定裂口角度、长度自动决定裂口大小、已有破口上再划自动穿透内衣/皮肤；Dock 上方极薄胶囊仅放形态微选（划痕/泼水/伤痕）、一键湿身、预设、撤销/清空与「⋯」进阶弹开原完整面板（含愈合等级/伤痕列表/JSON）。
3. 👗 衣物互动（单件选中聚焦微条 + 左右单边操作 + 右侧按需开衣柜）：点击/拖动舞台上的某件衣服后，Dock 上方极薄微条只展示当前选中这 1 件（3D 迷你图 + 专属连续撩起/褪下与方向滑块 + 脱下；未选中时显示在穿衣物快速选点）；对 legwear_overknee_socks / footwear_mary_janes / gloves_fingerless 暴露「左 / 右 / 双边」独立脱下（及袜子单边滑落）；右侧配「🛍️ 加衣/换装」「💎 饰品」「⚙️ 物理」入口按需滑出右侧抽屉。
4. 🖌️ 涂鸦：同步支持单屏居中 + 极薄画笔胶囊 + 「⋯」展开原完整光影与 1024×1024 UV 画板；🎬 动作：按需展开动作/凹造型侧栏，保持画布角悬浮「📸存姿态/↺复位」。
5. 严格保留全部既有 DOM ID、46 player.js exports、34 冻结 ZoetropeStage API、11 冻结 ZoetropeAccessories API、100% <label for> 配对、零启动预载与 Pass 1 <= 8 samplers 红线。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - JS 语法检查：`7/7` 个 `#073` 改动模块 `node --check` 全部通过；
   - 沙盒叠加测试：`Tests/test_focus_stage_and_stroke_073.py`（`6/6` passed）+ `Tests/test_workbench_overhaul_059.py`（`10/10` passed，未改一行原测试），合计 **16/16 passed**（2.956s）；
   - 合并后回归测试：`.venv/bin/python -m unittest Tests.test_stage_consolidation Tests.test_unified_stage_and_stamps Tests.test_workbench_phase22 -v` -> **23/23 passed**（2.686s）；
   - 全部硬红线通过：`player.js` 精确 46 exports、`window.ZoetropeStage` 精确 34 冻结方法、`window.ZoetropeAccessories` 精确 11 冻结方法、100% `<label for>`、零重复 ID、零正 `tabindex`、启动零预载、Pass 1 `<= 8 samplers`、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`。
2. **交付与环境流向**：本地 `/Users/kael/Projects/zoetrope` 已合并落地 `web/{index.html,styles.css,damage_stamps.js,damage_controller.js,live_gbuffer.js,live_stage_controller.js,wardrobe_controller.js,ui_bindings.js,player.js}` 与新建 `Tests/test_focus_stage_and_stroke_073.py`（原文件备份于 `/tmp/zoetrope_bak_073/`）；本地 `stage` 预览服务已通过 `env-manager` 重启（`http://127.0.0.1:18090/`）；架构文档已沉淀至 KB `zoetrope_immersive_focus_stage_and_stroke_073_spec.md`。
