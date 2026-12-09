---
id: godot_universal_surface_shader_071
title: 实现 Godot 通用多材质双层着色器（Oklab 槽位染色 + Material LUT 动态光感）与庭院调试台
status: in_review
priority: high
tags:
- godot
- shader
- surface-map
- material-lut
session: conversation://5fbe959c-d7c4-4cb0-b95e-fbaaa1536fd0
---

# 实现 Godot 通用多材质双层着色器（Oklab 槽位染色 + Material LUT 动态光感）与庭院调试台

## 任务目标与背景
基于 kb/universal_surface_map_and_dual_shading_spec.md 升级 Godot 4.3 渲染管线（godot/plant_foliage.gdshader、godot/Plant.gd、godot/Garden.gd）：新增 256x2 全局 Material LUT 与 surface_tex (filter_nearest) 4-tap 查表亚像素混合；实现双层着色（Layer 1: Oklab 保明度分槽位染色与锁墨护线；Layer 2: 结合 MouseLantern/太阳光实现分材质水彩逆光透亮、木质哑光、蜡质/金属高光闪烁与长按金句 Soul Glow 呼吸微光）；100% 向下兼容无 surface_tex 的旧 383 种静态与旧 36F 植物；升级 HUD 语义化槽位调色与情绪测试台 + PsyGardenBridge 控制接口；严守 GDScript Pure ASCII 并在 PVE 重新导出 src/godot_web/index.pck。参考规范：kb/universal_surface_map_and_dual_shading_spec.md、kb/godot4_25d_zen_garden_architecture.md、kb/video36_main_courtyard_bridge_and_studio_workbench.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**:
  - Godot 4.3 Headless Web 导出：`GODOT_SILENCE_ROOT_WARNING=1 /usr/local/bin/godot4 --headless --path /root/Projects/psy_garden/godot --export-pack "Web" /root/Projects/psy_garden/src/godot_web/index.pck` → **exit 0，102 steps，0 shader/script errors**，产物 `src/godot_web/index.pck`（`905,200 bytes`）。
  - 自动化测试：`pytest -v Tests/test_godot_universal_surface_shader_071.py Tests/test_godot_video36_main_garden_047.py` → **`3 passed`**（`test_pure_ascii_and_shader_contracts`、`test_godot_headless_surface_shader_and_bridge VERIFY_OK`、`test_godot_main_courtyard_36f_and_bridge VERIFY_OK`）；`test_static_contracts_and_protected_files` 仅因工作区在任务前已存在的 `manifest.json` 未提交变更而提示，本任务未修改任何受保护文件。
- **交付与环境流向**:
  - 已落盘 `godot/plant_foliage.gdshader`、`godot/Plant.gd`、`godot/Garden.gd`（Pure ASCII，`LAB_ASSET_VER="071"`）、`src/light_demo.html`（`v=071` + `PsyGardenBridge.setMaterialPalette`）与 `src/godot_web/index.pck`，待公主在庭院实机验收。

### 缓存版本升级与 WebGL2 实机复验（`v=072`）
- 为解决浏览器 `iframe` 对 `?v=071` 旧版 `atlas_36_surf.webp` 的子资源缓存残留，将 `LAB_ASSET_VER` 与 `src/light_demo.html` 缓存版本号递增至 `072`（同步更新 `Tests/test_godot_universal_surface_shader_071.py` 与 `Tests/test_godot_video36_main_garden_047.py`）。
- 在 PVE 重新导出 `src/godot_web/index.pck` 并执行回归测试：`tools/.venv/bin/python -m pytest -v Tests/test_godot_universal_surface_shader_071.py` → **`2 passed in 1.03s`**（已扩展验证兼容旧 36F 植物与新 Surface Map 植物）。
- 重启 PVE 预览服务后通过浏览器实机加载 `http://172.16.51.19:18088/light_demo.html?lab=video_gallery` 验证：全部 4 株新材质植物（`Ginkgo` / `Bears Paw` / `Scarlet Larkspur` / `Wisteria`）`atlas_36_surf.webp?v=072` 均 `HTTP 200`，开启 `Full Dye` 后叶冠槽（Slot 1）与主花槽（Slot 2）均可在保持木质枝干原色不变的前提下独立精准换色。
