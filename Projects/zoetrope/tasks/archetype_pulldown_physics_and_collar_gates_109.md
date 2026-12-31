---
id: archetype_pulldown_physics_and_collar_gates_109
title: 按领口与版型升级全上装下拉坍塌、差异化肩带手感与三大联动修复
status: in_review
priority: medium
tags: []
session: conversation://430e3bb8-9b80-45c5-829a-e7ff2a0045e4
---

# 按领口与版型升级全上装下拉坍塌、差异化肩带手感与三大联动修复

## 任务目标与背景
按领口/闭合结构区分全 11 款上身/连衣裙/外套/内衣下拉状态、舞台拖拽手感（仅舞台拖拽触发松手失重自滑/回弹，右栏滑条保持精确调校）与差异化 1D XPBD 肩带/挂脖物理：挂脖二段前翻大坍塌、文胸罩杯失张下坠、水手服窄领锁止回弹、泡泡袖宽领全拉下保留 #070、修复开衫自动合拢 / 无袖误锁手肘 / #086 内层阻尼未接线 3 个 Bug。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（待公主实机验收）
### 质量与功能验证
- 增量导出双角色 6 个 `.glb`（`{xiaoan_full,kaelina_curvy}/{top_halter,underwear_halter_bralette,underwear_bralette}.glb`）：新增 `state_front_collapse` 与 `COLOR_0.b` 折痕 AO（`top_halter` `morphs=16`, `underwear_halter_bralette`/`underwear_bralette` `morphs=4`），`uv_sha256` 比特一致。
- 实模单测：`uv run python -m unittest Tests/test_halterneck_garment_1d_xpbd_106.py Tests/test_strapped_garment_1d_xpbd_slip_physics_080.py Tests/test_archetype_pulldown_physics_109.py -v` → **19/19 OK (12.580s)**；`Tests/test_stacking_morph_decouple_and_depth_086.py` → **6/6 OK**（合计 **25/25 通过**）。
- Chrome WebGL2 双角色两轮拼图审查：`qa_109_renders_r2/{sheet_109_halter_collapse.png,sheet_109_archetypes.png}`，`console_errors = 0`、`failed_requests = 0`；挂脖丝带 `0/23` 穿插裙装、`slip=0.2` 贴肤间隙 `+0.25 mm` (`minCos=0.854`)、`underwear_bralette` 松弛下垂 `148–166 mm`、开衫全程大敞滑肘、水手服窄领锁止、泡泡袖宽领全拉下均目视确认通过。
- 备注：`Tests/test_upper_arm_restraint_and_bodice_slide_070.py:test_01:255` 为 `#081` 预存夹具失配（`fakeReel` 未置 `app._wornInitialized = false`），与 `#109` 无关，未改动原有断言。

### 交付与环境流向
- 已合入 9 份正式文件（保留 `.bak.109` 备份待实机验收后清理）：`garments/{state_engine.py,export_live_assets.py}`、`web/{live_cloth_xpbd.js,live_cloth_restraint.js,live_gbuffer.js,wardrobe_state.js,garment_thumb_renderer.js,live_stage_controller.js,ui_bindings.js}`；新增 `Tests/test_archetype_pulldown_physics_109.py`；归档 `kb/zoetrope_archetype_pulldown_physics_109_spec.md`。
- 预览台地址：`http://127.0.0.1:18090/`（无新增前端 UI，冻结接口/采样器/属性上限均未突破）。

### 实机返工补修（背面方口缺角根治）
- 根因：`parts/build_parts.py:_build_live_body_shell` 按低模 `hm08` 面质心布尔删面（`poly_filter`），在脊柱正中整块删掉跨边界四边形导致 `underwear_halter_bralette` 背后上缘 `-17.5/-21.3 mm`、下缘 `+19.1/+10.7 mm` 台阶缺角，`underwear_bralette` 下缘同源缺口。
- 修复：新增 `_build_contoured_bralette_band_loft`（`n_ang=64, n_rings=18` 光滑极坐标环带放样，保留现有 HD 画纸 UV 与 `mat_index=1` 丝带区及 `+4.4 mm` 叠穿间隙），同步升级双款文胸并重导双角色 4 个 `.glb`（`V=5264 / 5072`）；`web/live_cloth_xpbd.js` 同步将光滑版挂脖文胸 `innerChestFloorM` 回调至 `0.0050`。
- 复检：`Tests/test_halterneck_garment_1d_xpbd_106.py` + `#080` + `#109` → **`19/19 OK (13.771s)`**；Chrome WebGL2 复检图 `qa_109_back_fix/sheet_109_bralette_back_fix.png`（`console_errors = 0, failed_requests = 0`）确认背面上下缘零缺口光滑平齐、叠穿 `top_halter` 零穿模。
