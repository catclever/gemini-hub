---
id: kaelina_ribbon_hair_polish_and_promote_079
title: Kaelina 3D 分层发带精修与默认转正（大片发簇 + 贴合曲线）
status: completed
priority: high
tags:
- kaelina
- hair
- ribbon
- polish
session: conversation://d2ae1ce0-8de5-42cf-8a93-5759200ab8e0
---

# Kaelina 3D 分层发带精修与默认转正（大片发簇 + 贴合曲线）

## 任务目标与背景
基于公主确认的路线 A 分层发带方案（#078），执行正式精修与默认转正（仍保留原版 Hunyuan 一键对比切换）：
1. **告别细丝扫帚感**：将 32/24 束细条改为饱满大片二次元发簇（10 点平滑梭形截面）——及腰长发 11 束宽幅主簇 + 6 束外层飞丝；高马尾 7 束丰满主簇 + 6 束轻盈飞丝 + 深紫发圈束带；双侧 4 束贴颌长鬓角 + 2 束轻盈碎发。
2. **修复侧面颈后空隙与贴图条纹**：优化及腰长发 S 型贴合曲线（包覆原发髻后轻收至后颈再垂落腰线）；去除贴图高频竖条纹，改为大片柔和灰紫渐变与柔润高光带。
3. **默认转正**：将 `ribbon` 设为 Kaelina `3D 精模头` 默认 3D 头发，同时保留一键切回 `原版 Hunyuan` 的非破坏对比按钮。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：
  - `garments/build_kaelina_ribbon_hair_3d.py` 产出：
    - `kaelina_ponytail_ribbon_3d.glb`（4,301 顶点 / 8,386 面 / 327 KB，`dot_p50=0.985`，`frac<0=0.0094`，深紫发圈 + 7 束主羽簇 + 6 束飞丝 + 6 束长鬓角）
    - `kaelina_waist_long_ribbon_3d.glb`（5,333 顶点 / 10,402 面 / 401 KB，`dot_p50=0.986`，`frac<0=0.0019`，11 束宽幅 S 曲主簇 + 6 束外层飞丝 + 6 束长鬓角）
  - `node --check web/live_stage_controller.js web/wardrobe_controller.js` + `.venv/bin/python -m unittest Tests/test_anime_head_3d.py Tests/test_anime_head_3d_web_033.py -q` → **15/15 OK (0.660s)**。
  - Chrome 实测（`http://127.0.0.1:18090/?cb=clump1`）：默认加载路线 A 大片发簇版，**`114–120 FPS`**、0 控制台/网络报错；`女王高马尾`（正/侧/背）发圈贴合且羽簇柔顺丰满，`及腰长发`（侧/背/背 3/4）泥浆感与细条纹扫帚感彻底消除、无丸子头穿插；`对比：原版 Hunyuan` 非破坏对比按钮保留正常。
- **交付状态**：本地工作区完成，未执行 `git commit/push`。
