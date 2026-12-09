# Graveyard Index (Negative Knowledge & Anti-Patterns)

- [2026-10-23_threejs_25d_billboard_lighting_postmortem.md](2026-10-23_threejs_25d_billboard_lighting_postmortem.md): Do not use Three.js 3D shadow maps, SDF pillow normal maps, uncalibrated PNG quad pivots, or 1D vertex shears for 2D botanical sprites; they cause paper-card shadow distortion, root gaps, broken 360° rotation, and lack native 2D point-light/inter-plant occlusion.
- [single360 首尾同帧中途反转与 L1 帧差叶噪陷阱](single360_zero_distance_reversal_and_l1_shimmer_trap.md): 记录 single360 首尾同帧导致的隐空间中途反转/相撞崩坏，以及像素 L1 帧差被静止叶噪欺骗导致侧面快转的反模式。
- [Post-Mortem: 单图 3D 网格模型在手绘细叶乔木上的系统性失效（TRELLIS v1 / Hunyuan3D-2.1 / Step1X-3D / TRELLIS.2）](2026_12_01_single_image_3d_mesh_foliage_postmortem.md): 实证 TRELLIS v1 / Hunyuan3D-2.1 / Step1X-3D / TRELLIS.2 在手绘细叶乔木（银杏）上的系统性拓扑与贴图失效（泥块化、碎屑噪点、L4 贴图 OOM、十字插片树），禁止用于细叶手绘植物。
- [musubi-tuner Wan2.1 BF16+LoRA 合并 CPU OOM 陷阱及 FP8 偏色根因](musubi_wan21_bf16_lora_cpu_oom_and_fp8_cast.md): musubi-tuner==0.3.6 在 blocks_to_swap>0 下加载 bf16 DiT 合并 fp32 LoRA 时因漏传 dit_weight_dtype 引发 84GB CPU OOM (rc=-9)，以及未开 --fp8_scaled 的 --fp8 推理导致严重荧光绿偏色的隔离诊断与修复方案。
