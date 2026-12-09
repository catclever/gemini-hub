---
id: merge_godot_lighting_and_connect_manifest_plants_033
title: 合并 Godot 2.5D 禅意光影分支并接入 383 种真彩植物动态株高与占地碰撞
status: completed
priority: high
tags:
- godot4
- lighting-25d
- merge
- manifest
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 合并 Godot 2.5D 禅意光影分支并接入 383 种真彩植物动态株高与占地碰撞

## 任务目标与背景
合并 godot-migration-12455927248257946642 分支（Godot 4 2.5D 禅意光影、360°太阳柔影、鼠标手电筒单向量融合甩影及树冠遮挡受影），并将全库 383 种真彩植物清单 (manifest.json)、AI 动态株高采样及根部椭圆占地防重叠碰撞同步接入光影场景与前端导航。参考规范: kb/godot4_25d_zen_garden_architecture.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 阶段进展记录 (2026-11-17 20:06)
- 已完成 `godot-migration-12455927248257946642` 分支合并（提交 `f5db4ca`），并在 PVE 部署 `/usr/local/bin/godot4` (`4.3.stable`)。
- 已完成并合并 [godot/Garden.gd](file:///Users/kael/Projects/psy_garden/godot/Garden.gd)、[godot/Plant.gd](file:///Users/kael/Projects/psy_garden/godot/Plant.gd)、[src/index.html](file:///Users/kael/Projects/psy_garden/src/index.html) 与 [src/light_demo.html](file:///Users/kael/Projects/psy_garden/src/light_demo.html)（接入 383 种真彩植物异步 HTTP 纹理池、AI 身高缩放与 2.5D 椭圆占地碰撞）。
- **待网络恢复后收尾最后一步**：当前本机网络已离开 `172.16.51.x` 局域网（`ssh Antigravity` 连接 `172.16.51.19:22` 超时），待重新连回内网/组网可达 PVE 后，仅需执行 `/usr/local/bin/godot4 --headless --path godot --export-pack 'Web' ../src/godot_web/index.pck`（耗时约 2 秒）并提交 Git 即可闭环。

## 验证结论
- **质量与功能验证**:
  - `tools/.venv/bin/python -m unittest Tests/test_godot_manifest_integration_033.py -v` → `Ran 4 tests in 1.628s OK`（验证 383 种真彩植物加载、36 株分层散落、2.5D 椭圆占地无重叠、占地光圈开关、根部像素校准及无 CJK 字符约束）
  - `node Tests/test_garden_logic.js` → `ALL GARDEN 2.5D LOGIC TESTS PASSED (7/7)`
  - `/usr/local/bin/godot4 --headless --path godot --export-pack Web ../src/godot_web/index.pck` cleanly exported (`814K`, `savepack: end`)；PVE 实测 `18087` (`/api/assets`)、`18088` (`/`, `/light_demo.html`, `/godot_web/index.pck`, `/assets/plants/manifest.json` `total_species: 383`) 全部返回 `HTTP 200`。
- **交付与环境流向**:
  - PVE 分支 `ai-botanist-integration` 提交 `301dcae`，已清理遗留已退出的 `psy_garden` dev Zellij 会话，统一服务 `[psy_garden] env` 已重启，并完成 `mutagen sync flush psy-garden` 双端同步。
