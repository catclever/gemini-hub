---
title: 衣着状态变化与软部件受压形变原研报告 (Garment State Transitions & Soft Compression)
date: 2026-12-11
task_id: garment_state_transitions_and_layering_014
status: approved-architecture
---

# 衣着状态变化与软部件受压形变原研报告

## 1. 研究目标与下游契约
面向 Zoetrope 多部件分层纸娃娃（衔接 `#009` 部件库、`#010` 图纸展平与 `#012` 走马灯烘焙，并直接服务下游 `xiaoan-tamagotchi V3` 陪伴分身），解决两类核心形变需求：
1. **穿脱与半褪状态变化**：`worn`（完整穿着） → `half_off`（肩带滑落/半褪/下装微褪） → `removed`（脱除露底）。
2. **软内搭受外衣压迫形变**：`compressed`（如 `top_puff_sleeve` 泡泡袖在包肩外套/披风下被压扁贴臂、上衣下摆塞入高腰裙），解决行业内“硬壳叠穿穿模”问题。

## 2. 三大技术方案横向对比

| 维度 | 方案 A：纯静态 Shape Keys | 方案 B：离线布料 Pin Group 释放 → 烘焙至 Shape Key | 方案 C：独立变体网格 + 全量重绘贴图 |
| :--- | :--- | :--- | :--- |
| **拓扑与 UV 保持** | 100% 比特一致（同画纸 0 重绘） | **100% 比特一致（同画纸 0 重绘）** | 拓扑常变化，易破坏 UV 与涂鸦锚点 |
| **布料自然垂坠感** | 需手工雕刻褶皱，较生硬 | **离线释放肩/腰 Pin Group 受重力自然垂坠并固化褶皱，极自然** | 依赖独立建模成本极高 |
| **运行时开销（WebGL2/Godot）** | 零物理开销 | **烘焙为分层独立 12-bit UV 灯筒后，运行时 0ms 查表切换** | 高内存、多套画纸难维护 |
| **皮肤防穿模衔接** | 需配套状态遮挡掩码 | **配套 `OcclusionRule` 状态收缩掩码（`worn → half_off → removed`）** | 难以统一同步 |
| **兼顾软部件受压（泡泡袖压瘪）** | 原生支持 `compressed` 形态键 | **原生统一：同一套 Shape Key 状态槽位** | 需维护组合爆炸版网格 |

## 3. 选定混合最优架构（Hybrid Architecture）

1. **离线 3D 层：状态 Shape Keys（布料解算辅助固化 + 严格 UV 不变）**
   - 每件服饰部件保持与 Stage 2 (`#009`) **完全一致的顶点拓扑与局部正背 `UVMap`**（强校验 `uv_sha256` 跨状态 100% 一致）。
   - 在 `Basis`（`worn`）之上构建标准命名形态键：
     - `state_half_off`：上衣单侧/双侧滑肩露锁骨与肩头、裙摆微褪/轻掀、披风半褪挂肘（支持以 `CLOTH` Pin Group 释放重力下垂或解剖学引导曲面平滑生成，并强制过 `body_bvh` 防穿模约束）；
     - `state_compressed`（软体积部件专用，如 `top_puff_sleeve`）：将蓬蓬袖充气半径沿上臂轴向内柔顺压平贴臂，兼顾包肩外套叠穿零穿模。
   - **动态皮肤遮挡掩码联动**：每个状态绑定精确收缩后的 `body_occlusion_mask`（如 `top_fitted`：`worn` 遮胸腹 → `half_off` 露出锁骨与滑落侧肩胸 → `removed` 全部露出）。
2. **灯筒烘焙层：分层独立 12-bit 无损 UV + Aux 灯筒**
   - 将角色按 `z_order` 拆分为独立纸娃娃层：`body_base`、`bottom`、`top`、`outerwear`、`hair_acc`。
   - `body_base` 仅需烘焙 **1 份完整素体灯筒**（含基础打底或完整皮肤）；各衣着层按离散状态（`worn`、`half_off`、`compressed`）各自烘焙 16 帧 12-bit 无损 `reel_uv.webp` + `reel_aux.webp`（真实 3D AO + 屏幕空间法线 + Part/Depth ID）。
   - **0ms 换态与涂鸦持久性**：在 WebGL2 播放器里，`removed` 直接跳过该层绘制（瞬间露出完整底层素体/内搭）；`worn ↔ half_off ↔ compressed` 仅切换该层采样的 UV 灯筒指针，**继续采样同一张 `1024×1024` 静态画纸**——用户在画纸上画的花纹会自动跟着滑落的肩带或压扁的泡泡袖移动，绝不丢失、绝不重绘！
3. **WebGL2 优先验证闭环（`localhost:18090/layered.html`）**
   - 基于单套 16 帧待机呼吸循环（`xiaoan_full` 含 `body_base + bottom_skirt_a_line + top_puff_sleeve + outerwear_cloak + hair_short_bob_flick/fox_ears/fox_tail`），实时验证：
     - 各层独立切换 `worn / half_off / compressed / removed`；
     - 严格遵守 `UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`、`NEAREST` 采样与 Seam-Aware 4-tap 滤波；
     - 右侧平铺画纸实时涂鸦同步映射到左侧正在呼吸摆动的分层小人身上，切换半褪/受压形态涂鸦严丝合缝跟随布料变形。
