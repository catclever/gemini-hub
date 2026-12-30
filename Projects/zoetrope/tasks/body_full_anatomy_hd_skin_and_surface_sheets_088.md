---
id: body_full_anatomy_hd_skin_and_surface_sheets_088
title: 全身 2048px 半写实手办解剖皮肤精绘与 1024px Surface Map 升级
status: completed
priority: high
tags:
- skin-sheet
- anatomy
- hd-sheets
session: conversation://1f0d46e6-cdab-48a1-b28f-78a09b3b87b8
---

## 目标
升级 `garments/hd_sheets.py` 的 3D 投影皮肤精绘管线，将 `body_base_sheet_hd.png`（`2048×2048`）与 `body_base_surface_hd.png`（升级至 `1024×1024`）全面提升至**半写实手办精雕风**，并覆盖至完整骨盆与臀腿交界区域（双角色 `xiaoan_full` 与 `kaelina_curvy`）。

## 关键架构约束与知识参考
- 参考知识库：`~/.gemini/Projects/zoetrope/kb/zoetrope_phase22_realistic_bust_hat_sandwich_and_contact_shadow_spec.md`、`~/.gemini/Projects/zoetrope/kb/zoetrope_head_only_2d_art_and_3d_neck_spec.md`、`~/.gemini/Projects/zoetrope/kb/zoetrope_multistage_half_off_and_hd_sheets_spec.md`。
- **防脏防漏色铁律**：所有解剖暗部采用暖桃红/暖蜜桃色阶（绝不发灰发黑）；眼眶零暗色渗漏（`min RGB >= 220`）；颈部中上段平滑回归洁净基底肤色，确保与 3D/2D 头部无缝接驳。
- **全身 3D 投影解剖扩展（`yn` 下界从 `0.515` 扩展至 `0.38`）**：
  - 胸部：清晰泪滴形下胸重力折影、精致乳沟与胸骨窝、饱满上胸柔光；
  - 锁骨与胸腔：明晰锁骨脊高光 + 锁骨上下窝影 + 胸骨上切迹 + 肋骨下缘柔影；
  - 腹部与肚脐：克制的腹白线与腹直肌马甲线明暗过渡 + 多层次立体肚脐（深暖上窝影 + 核心暗点 + 暖色下唇反光）；
  - 腰背与臀部：背部脊柱沟、清晰的后腰维纳斯酒窝（腰窝）、胯骨髂嵴高光、臀沟深暖柔影、下臀微笑线折影与臀峰柔和丝光。
- **Surface Map 升级**：`body_base_surface_hd.png` 从 `512×512` 升级为 `1024×1024`（`R=roughness`, `G=warm_sss`, `B=spec_sheen`），增强胸峰、锁骨脊、肚脐下唇、胯骨与臀峰的高光与 3S 层次；支持 `--only-skin-and-underwear` 独立更新不覆写手绘外衣。

## 验证计划
- 新增单元测试验证新掩码覆盖范围（含骨盆/臀部/腰窝/马甲线/立体肚脐）、`body_base_surface_hd.png` 分辨率 `1024×1024`、眼眶最小亮度 `>= 220`、颈部平滑回归及双角色生成稳定性。

## 验证结论（双轨验收 · 待用户实机确认）
1. **质量验证（单测 + 资产刷新 + 视觉预览）**：
   - 单测：`python -m unittest -v Tests.test_body_full_anatomy_hd_sheets_088 Tests.test_phase22_bust_and_hat_sandwich.TestPlanB3DExactBustSkinPainter Tests.test_unified_hd_pipeline.TestDualCharacterHDSheets Tests.test_hd_multistage.TestHDIllustratedSheetsPack` → **`10/10 PASSED`（26.63s）**。
   - 双角色生产资产更新：`garments/hd_sheets.py --character all --only-skin-and-underwear` → 成功生成 `xiaoan` 与 `kaelina` 的 `2048×2048` 全躯干至臀腿（`yn ∈ [0.38, 0.855]`）半写实手办解剖皮肤图与 `1024×1024` `body_base_surface_hd.png`（眼眶 `min RGB >= 220`、颈部平滑回归基底色、零覆盖手绘外衣）。
2. **交付轨迹**：
   - 已合并 `garments/hd_sheets.py` 及 3 份 `512/1024` 尺寸兼容测试文件，Chrome 实机正/侧/背视觉核验通过。

### 第二轮（BJD 全身精雕升级）验证补充
- 单测：`Tests.test_body_full_anatomy_hd_sheets_088` + 3 份既有 HD 皮肤单测 → **10/10 PASSED**（覆盖全部 52 项全身解剖掩码、淡蜜桃柔边艺术胸晕、人鱼线/腹股沟、肩胛骨、膝盖髌骨红晕、脚踝跟腱与 1024px Surface Map，眼眶 `min RGB >= 220`、上颈洁净回归）。
- 生产贴图已刷新（`hd_sheets.py --character all --only-skin-and-underwear`），双角色六宫格预览与 Chrome 实机 5 视角验收通过。
