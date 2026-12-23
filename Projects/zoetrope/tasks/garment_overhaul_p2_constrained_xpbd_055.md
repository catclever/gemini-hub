---
id: garment_overhaul_p2_constrained_xpbd_055
title: 服装重构 P2：真实网格受限 XPBD、泡泡袖微摆与裙摆手感分化
status: active
priority: high
tags:
- garment-overhaul
- p2-xpbd
- constrained-cloth
- live-2.0
session: conversation://d608d672-5dc2-4885-9ae0-86d29877361b
---

# 服装重构 P2：真实网格受限 XPBD、泡泡袖微摆与裙摆手感分化

## 任务目标与背景
服装变形重构 P2（受限 XPBD 真实网格布料引擎）：
1. 在 `web/` 实现真实减面网格（1.5k–3k 粒子 + 重心嵌入还原高模）受限 XPBD 求解器（CPU / Web Worker），引入 5 项核心约束：逐顶点绘制 `maxDist = baseMaxDist * (1 - liftFactor)`（复用重锚定信号）、蒙皮身体表面背挡、腰头 LRA 长程系绳、距离+弯曲+强阻尼/速度上限/静止休眠（1.5s 后 RMS 速度 < 2 mm/s）、手与前臂动态障碍物（坐姿手真实压出凹陷）。
2. 实现分档与手感差异化：A+ 档泡泡袖/荷叶边紧约束微摆（1.5–2.5 cm + 高回弹刚度）；B 档 A 字裙挺括 vs 百褶长裙垂坠 vs 连衣裙下摆 vs 披风飘逸；保持 `#032/#034/#037/#043` 撩起/半褪/脚踝堆叠及方案 B 分区 100% 兼容且原样通过既有单测。
3. 执行 P0 画面回归矩阵（含撩起/半褪/褪至脚踝组合）与布料质量硬指标验收（p99 拉伸 < 1.10、RMS 速度 < 2 mm/s、背挡穿透 = 0、帧耗时 <= 4 ms）。
前置依赖：`garment_overhaul_p1_robust_weights_and_puff`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
