---
id: dual_domain_accessory_rigging_027
title: 双域饰品挂点体系：头面颈 2D 语义挂点与躯干四肢 3D 外壳贴合
status: backlog
priority: high
tags:
- accessories
- dual-domain
- 2d-head
- rigging
session: null
---

## 任务目标与背景（双域饰品挂点体系）
在 `#023` 升级为「3D 躯干 × 2D 精绘头模」混合架构后，原先挂载在写实 `hm08` 3D 小头骨上的头面部饰品（眼镜、发饰蝴蝶结、发夹、耳环、项圈等）与 2D 动漫五官/发际线存在天然坐标错位。本任务旨在建立完整的**双域饰品挂点体系（Dual-Domain Accessory Rigging）**，彻底根治全部饰品错位与穿模问题。

### 核心方案
1. **头/面/颈域饰品 → 全面迁入 2D 头模语义挂点空间（`head_2d_spec.json` 驱动）**：
   - 将眼镜（`face_acc`）、发饰蝴蝶结/发卡（`hair_ornament`）、耳环、丝带项圈（`neckwear`）、眼罩/口罩等头面颈饰品全部升级为与 2D 头模同源画风的 Straight-Alpha 2D 精绘饰品部件；
   - 在 `head_2d_spec.json` 定义标准化语义挂点锚点（`eye_bridge` 锚定眼镜、`temple_left/right` 锚定发卡/蝴蝶结、`ear_pivots` 锚定兽耳与耳环、`crown_opening` 锚定帽子三层夹心、`neck_choker_anchor` 锚定项圈），由 `web/head2d.js` 随头身比缩放、呼吸歪头、眨眼及未来 360° 视差转头 1:1 严格锁定像素位置（新增头面饰品彻底免 3D 重烘！）；
   - 同步为需与头发交互的发饰/眼镜腿/帽子支持前后夹心与软投影层。
2. **躯干/四肢/手持域饰品 → 留在 3D 骨骼外壳空间（Mixamo 52 骨 + 衣物外表面 BVH 贴合）**：
   - 腰带、胸针、腕饰/手套（`gloves_wrist`）、袜圈、狐尾（`tail`）与手持道具（`prop` 如茶杯/法杖）统一按 Mixamo 骨骼挂点 + 当前穿戴外衣最外层 BVH 径向壳层余量动态贴合，并配合 MRT 层间接触阴影消除浮空感。

### 前置依赖与参考
- 前置依赖：`#023`
- 参考规范：`kb/zoetrope_hybrid_3d_body_2d_art_head_spec.md`、`kb/zoetrope_phase22_realistic_bust_hat_sandwich_and_contact_shadow_spec.md`

### 交付验收清单
- [ ] `head_2d_spec.json` 扩展标准头/面/颈 2D 语义挂点协议并补齐小安精绘 2D 眼镜、发饰蝴蝶结与项圈资产
- [ ] `web/head2d.js` + `web/player.js` 实现 2D 域饰品随 `head_ratio`（5.5–7.5 头身）与呼吸歪头零错位锁定，并移除旧 3D 错位头面饰品渲染
- [ ] 校准 3D 域饰品（手套/腕饰、狐尾、茶杯）在真人比例与多款式外衣下的零穿模贴合，并通过实机 WebGL2 验收
