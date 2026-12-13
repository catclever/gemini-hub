# The Graveyard (Negative Knowledge Index)

- [Zoetrope Stage 4 (#011–#013) 动作重定向、水彩着色与三层合成防坑公墓](zoetrope_stage4_animation_and_shader_pitfalls.md): 完整记录 #011–#013 六大实测防坑铁律（A-pose 欧拉角盲猜、头部碰撞体与指尖采样、法线 Sobel 烟熏脸与连续皮肤 Part_ID 锯齿缝、全局溶蚀碎衣与 mipmap 吞细划口、Blender join UV 层异名导致裙摆塌缩单点、Reverse-Z 负 Z 极性与路径 404）。
- [Blender 5.0 macOS Cycles Metal path_cache_get 启动竞态崩溃防坑](blender5_macos_metal_binary_archive_uaf_race.md): Blender 5.0 macOS >=15.4 Cycles Metal startup crash (NSInvalidArgumentException in MetalKernelPipeline::compile) caused by lockless std::string UAF race in ccl::path_cache_get() when XDG_CACHE_HOME >= 23 bytes; fix by setting CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1 before first render.
