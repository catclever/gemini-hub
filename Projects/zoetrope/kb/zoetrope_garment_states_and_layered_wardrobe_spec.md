---
title: Zoetrope 衣着状态变化、软部件受压与全量分层换装体系规范 (V1.0)
description: 归档 Zoetrope (#014) 衣着状态变化（worn/half_off/compressed/removed）、16-bit Reverse-Z
  深度合成（及 Blender 5.0 负 Z 避坑）与面向下一步的全量 16 层独立分级换装槽位与径向壳层余量规范。
date: '2026-12-11'
---

# Zoetrope 衣着状态变化、软部件受压与全量分层换装体系规范 (V1.0)

- **生效日期**：2026-12-11
- **适用模块**：`garments/{__init__.py,state_engine.py,bake_layered_reels.py}`、`web/{layered.html,layered_player.js}`、`Tests/test_garment_states.py`
- **关联任务**：`garment_state_transitions_and_layering_014`（机制验证已闭环），下游演进衔接全量 16 层槽位扩展、多档位半褪画纸及 `#012` 多动作纸娃娃。

---

## 1. 衣着状态变化与软部件受压核心机制 (`garments/state_engine.py`)

- **统一 Shape Key 状态契约（100% 拓扑与 UV 不变）**：
  - `worn`（`Basis`）：标准完整穿着形态；
  - `half_off`（`state_half_off`）：上衣滑肩露锁骨、裙装不对称半褪/掀角、披风褪至肘部；
  - `compressed`（`state_compressed`）：软体积内搭（如 `top_puff_sleeve` 泡泡袖）在外套/包肩外衣压迫下向内收缩贴臂（实测最大内收 `65.22mm`，最小余量 `+8.05mm`），解决“硬壳叠穿穿模”；
  - `removed`：图层隐藏，0 毫秒露出完整底层素体或内层服饰。
- **硬性不变量**：同一部件跨 `Basis / state_half_off / state_compressed` 必须保证 **`uv_sha256` 100% 比特一致**且 `0` 穿模，从而让同一张 `1024×1024` 静画纸与实时涂鸦零重绘跨态跟随；后续多档位半褪（松领 / 单肩 / 半褪至腰）允许按状态挂载可选 `state_sheet_override`（或翻折内衬 UV 区）承载精绘褶皱与内衬花色。

## 2. 分层独立 12-bit UV/Aux + 16-bit Reverse-Z 深度合成 (`garments/bake_layered_reels.py` & `web/layered_player.js`)

- **每层独立无损三图集**：`<layer>_<state>_{uv,aux,depth}.webp`（`1280×1280` 4×4 16 帧无损 WebP），WebGL2 端严格遵守 `UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`、`NEAREST` 采样与 Seam-Aware 4-tap 解码。
- **16-bit Reverse-Z 真实深度缓冲解决多层叠穿与部分重叠**：
  - 逐像素比较 `depth` 决定前后遮挡，天然支持「裙摆盖住大腿袜、飘起/半褪时自动逐像素露出绝对领域与蕾丝边」「披风后绕泡泡袖」「多层内搭叠穿」，无需为底层皮肤/袜子挖洞破坏完整性。
- **Blender 5.0 相机深度避坑铁律**：`ShaderNodeVectorTransform(WORLD -> CAMERA)` 输出的 Z 值为负（靠近镜头为更大负数，如 `-3.67` 比 `-4.52` 更近），归一化前必须取 `abs(z_cam)` 映射到正距离 `[z_near, z_far]` 再编码为 Reverse-Z（`1.0 = nearest`，`0.0 = farthest`）。

## 3. 目标演进：全量 16 层独立分级换装槽位与径向壳层余量表

面向后续全量换装、内衣独立分离与多饰品共存（发饰/帽子/兽耳同时佩戴），标准逻辑换装层级规划如下（贴身衣物直绑 52 骨 + `hm08` 同拓扑表面，局部饰件锚定骨骼挂点）：

| 层级 ID | `z_order` | 推荐径向贴肤余量 | 覆盖品类与说明 |
| :--- | :---: | :---: | :--- |
| `body_base` | `0` | `+0.0 mm` | 纯素体皮肤（兼容 `#013` 伤痕/红晕/湿水层，不再把内衣画死在素体上） |
| `underwear_top` | `5` | `+2.0 mm` | 文胸 / 抹胸（独立穿脱与半褪） |
| `underwear_bottom` | `6` | `+2.0 mm` | 内裤 / 安全裤 |
| `legwear` | `8` | `+1.5 mm` | 丝袜 / 过膝袜 / 袜环（与裙装靠深度缓冲自然部分重叠） |
| `inner_top` | `12` | `+5.5 mm` | 贴身吊带 / 打底背心 |
| `footwear` | `15` | `+4.0 mm` | 鞋履（直绑双足骨骼） |
| `bottom` | `18` | `+8.0 mm` | 短裤 / 长裤 / A 字裙 / 百褶长裙 |
| `top` | `22` | `+12.0 mm` | 衬衫 / 泡泡袖 / 毛衣（支持 `compressed` / `tuck_in`） |
| `gloves_wrist` | `25` | `+2.5 mm` | 手套 / 袖套 / 腕饰 |
| `outerwear` | `30` | `+20.0 mm` | 开衫 / 夹克 / 披风（可联动触发内层 `compressed`） |
| `neckwear` | `34` | `+6.0 mm` | 颈环 / 领结 / 丝带 / 围巾 |
| `hair` | `40` | `hair_slot` | 独立发型层（与兽耳、发饰彻底拆分） |
| `tail` | `45` | `tail_slot` | 独立尾饰层（狐尾等） |
| `ear_acc` | `48` | `headwear_slot` | 独立兽耳 / 耳饰层（可与帽子共存） |
| `hair_ornament` | `51` | `headwear_slot` | 发卡 / 蝴蝶结 / 发带 / 头纱 |
| `headwear` | `54` | `headwear_slot` | 帽子 / 王冠（如巫师帽，与兽耳、发卡独立共存） |
| `face_acc` / `prop` | `58` / `60` | `Head` / `prop_slot` | 眼镜/面饰与手持道具 |

## 4. 复现命令
```bash
/Users/kael/Projects/zoetrope/.venv/bin/python garments/bake_layered_reels.py
/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests/test_garment_states.py -v
# 本机 WebGL2 分层验证台：http://127.0.0.1:18090/layered.html
```
