# Knowledge Base Index (`psy_garden`)

## Active Architecture & Technical Specifications
- [godot4_25d_zen_garden_architecture.md](godot4_25d_zen_garden_architecture.md): Godot 4.3 2.5D Zen Garden architecture, including exact root pixel calibration (`get_used_rect`), 360° isometric ground shadow rotation (`GroundShadowPlane`), dynamic mouse lantern radial shadow casting, and inter-plant canopy shadow darkening.

## Graveyard (Anti-Patterns & Deprecated Approaches)
- [graveyard/grave.md](graveyard/grave.md): Index of deprecated Three.js 3D billboard shadow mapping and manual 1D vertex shear approaches.
- [PsyGarden Operational Playbook](playbook.md): Verified operational procedures for PVE branch sync, concurrent candidate batch ingestion, manifest generation, AI botanical enrichment, and preview server launch.
- [Psy Garden V3 纯白底落地整株植物生图与切片管线规范](v3_grounded_plant_asset_generation_spec.md): 定义第 3 代 1024x1024 纯白底 (#FFFFFF) 真彩落地整株植物插画生成标准、反折枝/反同义词误绘 Prompt 约束、边缘去白边色相三层切分及茎基优先 root_anchor 校准机制。
- [Gemini Omni 1.2 Flash 360° 植物转盘视频切片管线实证规范](gemini_omni_video_turntable_pipeline.md): Gemini Omni 1.2 Flash 生成 360° 植物旋转视频并切 36 帧 WebP 图集的实证避坑指南（v1beta 强制版本、禁用中间参考图防硬切、夹角白洞传播抠图与 uv_y_range 着色器映射）
- [可复用 360° 植物视频雪碧图生产管线与镜像轮廓锁规范](video36_reusable_pipeline_and_iou_lock.md): 可复用 360° 视频雪碧图管线（2half/4quarter 双模式、mirror_silhouette_iou>=0.78 定律、木本主干周期 Huber 枢轴锁、动态 cell_anchor_y 防底裁切与多物种展览舱接入规范）
- [主庭院 36F 集成、PsyGardenBridge 协议与 Botanist Studio 360° 工坊架构](video36_main_courtyard_bridge_and_studio_workbench.md): 路线 1（主庭院 36F 混编自动集成、中文图鉴手植、植物点选详情卡、window.PsyGardenBridge 双向通信协议）与路线 3（Botanist Studio 360° 立体转盘工坊 REST API 与前端预览台）架构与接口契约。
- [V3.1 胖四视图 4quarter 与光流匀速抽帧管线规范](v31_4quarter_optical_flow_turntable_pipeline.md): V3.1 胖四视图 4quarter 转盘生产标准：侧冠宽度门禁 (>=0.68)、逐段 dx_curve 光流防反转+防叠化单段重抽、前景水平旋转光流等角弧长抽帧与局部清晰度避糊吸附。
- [V3.1 2half 镜像背图光场重打光与亚像素光流零跳变规范](v31_2half_relit_mirror_and_subpixel_flow.md): 消除 180° 水平镜像导致的主光源翻转段中硬切：采用高斯归一化卷积光场重打光 + 屏幕空间自右向左位移锁 + 零点邻域亚像素光流匀速抽帧，实现 V3.1 2half 全周零跳变。
- [V3.1 openloop 开环推进、物理色彩反混合与闭环相位对齐规范](v31_openloop_geodesic_closure_turntable_spec.md): 更新 V3.1 openloop 规范：新增闭环段 min-IoU 自动相位归位（将反向合成的前置帧移至原始 F00 之前，使双向交界严格对齐 35->0 循环边界）。
- [植物 360° 转盘统一 440px 高清规格与双轨路由规范](turntable_440px_hd_spec_and_3d_routing.md): 定义植物 360° 转盘统一 440px（2640×2640、crown_h=376、root_anchor=[220,424]）高清规格，确立 Openloop Video 36F 为细叶手绘植物主路线、Hunyuan3D-2.1 仅限紧凑球体备选，并记录 3D 实验脚本归档位置。
- [Wan2.1-I2V-14B Botanical 360° Turntable LoRA V2 Recipe](wan21_turntable_lora_v2_recipe.md): Phase 2 V2 training & inference recipe: 60 pot-free 49F plants, unentangled captions, dim=alpha=32, flow_shift=3.0, pure BF16 Stage 3, ep20 winner and border_only white-flower keying.
- [Psy Garden 通用多材质 Surface Map 与双层着色架构规范 (V2.1)](universal_surface_map_and_dual_shading_spec.md): 定义 Psy Garden 通用多材质 Surface Map（440px Albedo + 半分辨率 220px 无损 RGBA8 Surface Map：R=256 Material_ID, G=256 Color_Slot, B=锁墨护线水彩透光, A=灵魂微光）、256x2 Material LUT、Oklab 双层着色器及插件化 36F 离线材质提取管线规范。
- [Botanist Studio V2 模块化架构与 SurfaceProfile 通用化规范](botanist_studio_v2_and_surface_profile_spec.md): 定义 Botanist Studio V2 前后端模块化架构（薄入口+studio_services+studio_ui）、左侧可折叠 2D 抽屉与 36F 统一工厂、SurfaceProfile 通用材质注册表及前端 WebGL 无损解码（避开 Premultiplied Alpha 清零陷阱）规范。
- [V2 ep20 显存常驻 Colab 批量流水线与暗橄榄 QA 定标规范](video36_persistent_colab_and_qa_calibration.md): 沉淀 V2 ep20 显存常驻四阶段、PVE Watchdog 抗断连与暗橄榄抠图/旋向人工定标规范（Batch 3 实战验证）
- [Ruby + Amber 心灵花园独立实验舱与双层植物档案架构规范](ruby_amber_experiment_cabin_architecture.md): 记录《心灵花园》双层 383 种植物档案、Ruby 轻状态机 + Amber 1.0 并发结算混合架构、无发送按钮连续书写规则（24s/8s 静默与单次拒答保连击）及 InvokerHttpVoice / PsyGardenBridge 契约。
