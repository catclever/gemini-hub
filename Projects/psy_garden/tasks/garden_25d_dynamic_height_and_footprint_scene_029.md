---
id: garden_25d_dynamic_height_and_footprint_scene_029
title: JS 2.5D 花园场景接入全量植物库、AI 动态株高采样与椭圆占地碰撞可视化
status: completed
priority: high
tags:
- garden-ui
- 2.5d
- footprint
- height-scale
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# JS 2.5D 花园场景接入全量植物库、AI 动态株高采样与椭圆占地碰撞可视化

## 任务目标与背景
升级原版 DOM/CSS 2.5D 花园场景 (src/index.html, src/styles.css)，移除 6 款植物硬编码限制，动态加载 assets/plants/manifest.json 全量植物库；按 AI 建议像素高度范围 [min_px, max_px] 等比随机采样实例高度，基于缩放后 root_width 椭圆占地执行防重叠碰撞采样与等轴测深度排序 (top+left)，并提供占地椭圆可视化开关、悬停植物学详情卡片与图鉴搜索手植面板。已核查 kb/graveyard 规避 Three.js 3D 广告牌阴影与 1D 顶点斜切反模式。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：执行 `node Tests/test_garden_logic.js` 输出 `ALL GARDEN 2.5D LOGIC TESTS PASSED (7/7)`（覆盖株高区间钳制与等比缩放、`0.55` 椭圆占地派生、根部防重叠而允许树冠悬挑、中央香炉避让、`top+left` 等轴测深度排序及 `content-visibility: auto` 契约）；实测 `curl http://127.0.0.1:18088/` 返回 `HTTP 200`，`assets/plants/manifest.json` 加载 394 种植物成功。
2. **交付与环境流向**：PVE 分支 `ai-botanist-integration` 提交 `f3c3576`，通过 `antiverse-run --name '[psy_garden] env'` 启动预览服务（`http://172.16.51.19:18088`），并完成 Mutagen 同步。
