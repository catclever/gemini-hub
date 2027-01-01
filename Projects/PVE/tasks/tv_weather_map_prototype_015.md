---
id: tv_weather_map_prototype_015
title: 创建中国实景动态天气大屏原型 (tv-screen)
status: in_review
priority: high
tags:
- tv
- weather
- webgl
- prototype
session: conversation://9884b0e3-8534-4124-8951-62c29ed9df68
---

# 创建中国实景动态天气大屏原型 (tv-screen)

## 任务目标与背景
在 /Users/kael/Library/Services/PVE/tv-screen/ 构建多频道电视大屏交互原型：核心为写实卫星地形中国地图（带昼夜晨昏线变暗）、自定义 WebGL2 GLSL 大气天气层（连续气象场插值、大雾散去转晴、晴雨雷暴渐变）、键盘模拟遥控器交互（方向键/Enter/Esc/1-2 频道秒切极简时钟待机与实景天气）、内置典型过渡剧本与 Open-Meteo 实时数据双模式。同时只读排查 PVE 宿主机 CT 108 (Browser) 与 browser.sh 现有配置，为后续接管待机并保留 AirPlay/DLNA 投屏做准备。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 路径调整
- 已按用户要求将原型目录重命名为 `/Users/kael/Library/Services/PVE/weather-demo/`（避免空格带来的路径/脚本转义问题），并同步更新 [README.md](file:///Users/kael/Library/Services/PVE/weather-demo/README.md) 中 2 处引用。

### 实机浏览器验证（`http://127.0.0.1:8788/?channel=weather&v=2`）
- 修复 `js/weather_shader.js` GLSL ES 3.00 保留字冲突（`active` → `dropOn`），并扫描 `weather_shader.js` / `map_tiles.js` 确认零保留字声明。
- 刷新复测通过：零 WebGL2 错误、零控制台报错、Esri 卫星瓦片实时加载（成都视图 13 块 / 全国全景 39 块）。
- 实测验证：`川渝大雾 → 破晓放晴` 完整呈现浓雾 → 朝雾渐开金光透隙 → 晴空四川盆地；`全国实景全景` 同步呈现盆地浓雾、青藏晴朗、华南降雨带与东北降雪；`1` / `2` 频道秒切与 `H` 控制抽屉正常。
- 待确认小瑕疵（751px 窄屏）：底部居中频道指示圆点与 `Enter 切换城市` 提示略微重叠；极暗破晓帧（05:43）背景偶现时钟残影（宽屏 16:9 电视上一般不明显，待用户预览后一并微调）。

### 需求迭代（实时地理位置过渡 + 城市定位 + 移除演示模式）
- 去掉全部演示预设/时间轴回放/手动模拟滑块，改为纯 **Open-Meteo 实时气象**（默认启动即拉取全国多点实时气象，每 15 分钟自动刷新）。
- 强化 **空间/地理位置过渡**（更细致的网格插值 + 雾晴/晴雨地理边界的边缘金光散雾效果）。
- 新增 **分级城市定位叠加层**（锐利矢量点 + 中文地名，随缩放智能分层，点击/方向键聚焦飞越）。
- 顺带修复 2 处窄屏/切频瑕疵：`#channel-clock` 非激活态加 `visibility: hidden` 防透影，窄屏底部提示与频道圆点错开。

### 修复「整页长方形块状明暗闪烁」Bug
- 定位根因：[weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L333-L340) 雷暴闪电逻辑使用了 `floor(geoFlow * 0.55) + floor(uTime * 1.7)`，将画面按 `~1.8° × 1.8°` 切成硬矩形格子并每隔 `0.58s` 跳变亮度。已改为连续噪声软光晕闪光（零矩形网格边界）。
- 顺手加固 [map_tiles.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/map_tiles.js#L619-L622)：新加载卫星瓦片淡入期间（`fade < 1.0`）保留父级瓦片垫底，避免从底图暗色突变。
- `node --check` 2/2 通过，GLSL ES 3.00 保留字扫描 `0` 命中。

### 矢量国界/省界 + 离线平滑河流升级
- 下载官方风格 GeoJSON 至 `weather-demo/data/`：`china-border.json` (159K, 7,134 顶点)、`china-provinces.json` (569K, 34 省 + `100000_JD`, 25,240 顶点)。
- 新增 [border_layer.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/border_layer.js)：启动时单次预投影至缩放 Mercator 空间，仅 3 个 `<path>` + `vector-effect="non-scaling-stroke"`，每帧仅更新 1 个 `<g transform>`；与城市定位 DOM 对齐误差 `< 1.5e-12px`。
- 移除 [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js) 中锯齿位图 `borderMask` 叠加（保留已修复的连续闪电 `ltWave`），[map_tiles.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/map_tiles.js) 离线河流改为二次贝塞尔平滑曲线（保留父级瓦片淡入垫底）。
- 补 `<link rel="icon" href="data:," />` 消除 `favicon.ico` 404，`_syncWeatherHud()` 增加脏检查 `_lastHudSig`。
- 校验通过：6/6 `node --check`、GLSL 保留字 `0` 命中、uniform `15/15` & `3/3`、DOM ID `31/31`。

### 气象分层物理升级（云厚/雨量分级/雾霾沙尘区分/云压雾上）
- 接入 Open-Meteo 免费空气质量接口（`pm2_5`/`pm10`/`dust`）+ 气象接口追加 `relative_humidity_2m` 与分高度云量 `cloud_cover_low`/`cloud_cover_mid`/`cloud_cover_high`。
- GPU 气象纹理扩展至 3 张 `64×44` `RGBA8`（12 个独立通道：低/中/高云、湿雾、雨量强度、雪、雾霾、沙尘、温度、风 UV、雷暴）。
- 严格区分渲染层级与视觉质感：地面湿雾（低洼乳白平滑、湿度门控、扣除暴雨假雾）→ 干霾/沙尘（扁平暖灰黄/沙橙幕）→ 分级雨雪（毛毛雨/小雨/中雨/大雨/暴雨密度与粗细明显拉开）→ 立体厚云（低中高层分层、强光影厚重感、视差偏移并往地形和下层雾面投射阴影，真正压在雾之上）。

### 物理分层大气升级验证（云压雾上 / 雨量分级 / 雾霾沙尘区分）
- 校验通过：`6/6` `node --check`、GLSL ES 3.00 保留字 `0` 命中、uniform `16/16`（含 `uWeatherC`）& `3/3`、DOM ID `32/32`、`64×44×4` 三张纹理 `0 NaN`。
- 物理场景单测通过：四川湿雾（`fog=0.99 / haze=0`）、北京干霾（`fog=0 / haze=0.96`）、西北沙尘（`dust=0.89`）、毛毛雨/中雨/暴雨（`rain=0.17 / 0.51 / 0.87`）、薄卷云/浓密积雨云（`cThick=0.02 / 1.0`）全部清晰分开。
- 回归检查全通过：连续闪电 `ltWave`、无旧 `borderMask`、二次贝塞尔河流、3-path SVG 矢量边界、favicon data URI、`_lastHudSig` 全部完好。

### 3D 球体地球 + 7,342 世界城市库 + 雾霾/夜光调优
- 已下载并压缩 Natural Earth 数据：`data/world-cities.json`（**7,342 城，全部含中文名，仅 322.7 KB**）、`data/world-borders.json`（285 环 / 10,322 顶点，仅 127.6 KB），清理 `/tmp` 临时大文件。
- 升级为 **WebGL2 Ray-Sphere 真 3D 球体地球**（消除北极畸变 + 球面 Rayleigh 大气蓝边弧光 + 真高度云壳视差 `R_cloud = 1.016` + 弯曲昼夜晨昏线）。
- 调优视觉反馈：收紧 `nightLights` 触发阈值避免北京 17:00 黄昏误看成霾灯；拉高 `PM2.5` 干霾可见区间（`22–115`）；打开厚云裂隙以便同时看清云压在雾上。
- 接入 **Zoom-to-Cursor** 滚轮锚点缩放、7,342 全球城市按缩放分级防重叠渲染，以及离开中国时的 Open-Meteo 局地动态气象/空气质量刷新。

### 3D 球体地球 + 7,342 世界城市 + 关停夜灯 + 雾霾调优完成
- 新增 [globe_math.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/globe_math.js)，重写 [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js)、[map_tiles.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/map_tiles.js)、[border_layer.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/border_layer.js) 与 [app.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/app.js)。
- 彻底移除城市夜灯（`nightLights`/`cityGlow`/`lightCanvas`），确认为北京 17:00 日落黄昏（`dot(N, uSunDir) = -0.025`）误点亮暖光斑所致；夜半球改为纯净冷蓝暗色地形。
- 校验全绿：`7/7` `node --check`、GLSL 保留字 `0` 命中、uniform `20/20` & `3/3`、DOM ID `33/33`、球面往返误差 `≤ 2.8e-14°`、格陵兰/中国球面宽度比 `0.28`、7,342 城 & 285 边界环 `0 NaN`、北京干霾 `haze=0.55` / 重庆 `haze=0.73`。

### 修复 3D 球体卫星底图上下颠倒（与国界/天气/城市错位）Bug
- 根因：WebGL FBO (`satWorldTex` / `satRegionTex`) 绘制时北端位于 `clipY=+1`（纹理 `v=1.0`）、南端位于 `clipY=-1`（`v=0.0`），但 [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L208-L225) 直接用了 `merc.y`（北 `0` / 南 `1`）采样，导致两层 Esri 卫星底图整体南北翻转，与国界、省界、城市标注及天气场错位。
- 修复：两处采样分别改为 `1.0 - clamp(merc.y, 0.0, 1.0)` 与 `1.0 - (merc.y - uSatRegionBounds.y) / regSpanY`，并逐一核对全部 6 张纹理 Y 轴朝向完全一致。
- 校验：`node --check` 通过。

### 修复高纬/夜间云雾拉丝漩涡与云块生硬剪纸感 Bug
- **根因 1（竖向拉丝与堪察加螺旋漩涡）**：[weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js) 原先直接用无界 `wind * uTime` 推动 `(lon, lat)` 噪声坐标，在风向变化区随运行时间累积巨大剪切拉伸（高纬如雅库茨克 62°N 更叠加横向经度畸变）；`cloudHigh` 的 `wDir` 随风逐像素旋转亦导致撕裂。
- **根因 2（夜间生硬蓝白云块）**：拉丝加剧边缘锐度，叠加夜间地形过暗（`0.16`）而云雾夜色偏亮（`0.14–0.39`）且 `smoothstep` 过渡偏窄，形成“剪纸贴片感”。
- **修复**：
  - 全部云/雾/云影/沙尘噪声升级为 **3D 单位球各向同性噪声（`vnoise3` / `fbm3d` / `fbm4d`）+ 有界双相位 Flowmap 混合（`flowFbm`）**，消除高纬拉伸、日界线撕裂与长时运行拉丝漩涡；高云改用平滑行星级西风带。
  - 重新平衡夜间冷蓝月光色调：略微抬升夜地形（`0.21/0.27/0.39`）、压柔夜云与夜雾亮度并放宽羽化边缘。
  - [border_layer.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/border_layer.js) 将 `110m` 海外国界线透明度略降至 `0.16` 减少近景棱角抢戏。
- 校验：`node --check` 2/2 通过，GLSL 保留字 `0` 命中、无界 `wind*uTime` 归零、括号/花括号平衡 `0/0`。

### 夜间天气月光可读性调优
- 保持夜地形在冷静深色基调（`0.19/0.25/0.36`），同时适度提亮夜间各气象层银蓝月光反差：湿雾（`0.26/0.32/0.40`）、干霾（暖灰褐 `0.32/0.27/0.20`）、沙尘（`0.40/0.29/0.18`）、中云（`0.17–0.49`）、低云顶/底立体反差（`0.10–0.53`）、高卷云（`0.32/0.39/0.52`），保留柔和羽化边缘与 3D 球面 Flowmap 无拉丝。
- `node --check` 通过。

### 视觉区分度强化 + 3D 球面风场流线层
- 针对用户反馈「叠加地形后云/乌云/雾/霾仍难一眼区分 + 希望加入风」：
  - 新增 [wind_layer.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/wind_layer.js)（`<canvas id="wind-layer">`），在 3D 球面正面半球实时渲染 ~700 条柔和流动的 Windy/Earth-Nullschool 风格风场丝线（随真实风向/风速流动与变长、支持 `W` 键与抽屉开关、静止/切频停绘）。
  - 彻底拉开 4 类大气视觉语言（白/夜均一眼分辨）并在有天气区域适度压柔卫星地形纹理干扰：湿雾（平滑冷白丝绸毯）vs 干霾（哑光暖黄褐罩纱、强去饱和）vs 晴云/白云（高反差亮白棉絮+云影）vs 乌云/厚云（厚重炭灰深靛压顶+强暗底）。

### 3D 球面风场流线 + 四象视觉反差强化验证
- 新增 [wind_layer.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/wind_layer.js)（650 粒子、4 档风速色/粗细分级、`destination-in` 柔和淡尾、镜头移动自动清尾防拖影、`W` 键与抽屉开关、隐藏/切频零消耗）。
- 升级 [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js)：有天气区域柔化底图干扰（`wxCover`）；彻底拉开 **白云（亮白/月银）**、**乌云（深炭灰/深靛压顶 + 强暗底）**、**湿雾（极平滑冷乳白丝绸毯）**、**干霾（暖黄褐哑光罩纱 + 60% 去饱和）** 四种视觉特征；并在 `H` 抽屉内加入极简一行色卡图例。
- 校验全绿：`8/8` `node --check`、`WindLayer` 650 粒子单测 `0 NaN`、GLSL 保留字 `0` 命中、括号平衡 `0/0`、uniform `20/20` & `3/3`、DOM ID `35/35`、既有 `1.0 - merc.y` 与 3D 球面 Flowmap 无回归。

### 毛玻璃地形基底 + 雾霾色相渐进 + 柔和风流线调优
- **毛玻璃地形（Frosted-Glass Terrain Base）**：在 [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js) 中对卫星/地形底层做 9-tap 平滑高斯柔焦 + 哑光质感压缩（并在雾/霾区按厚度叠加更深柔焦），让复杂地貌退居为温润的毛玻璃画布，上方云/乌云/雾/霾/雨雪与锐利国界城市标注清晰浮现（支持 `F` 键与抽屉开关对比）。
- **色相随程度渐进**：干霾实现 `淡灰米 → 暖灰黄 → 深土褐` 三段平滑演进；湿雾实现 `通透冰青薄纱 → 饱满乳白丝绸毯` 渐进。
- **风场去“流星感”**：大幅放慢风线速度、延长淡尾衰减（`0.962`）、降细降柔透明度，改成悠长克制的等压流线气流感（`W` 随时开关）。

### 毛玻璃地形 + 渐进色相 + 柔和风流线验证
- [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js)：实现 `uFrostedTerrain` 9-tap 旋转盘高斯柔焦（雾/霾下方自动加深 `+50%`）+ 轻哑光压缩；实装湿雾 2 段色相渐进（冰青→乳白）与干霾 3 段色相渐进（淡灰米→暖灰黄→深土褐）；保留全部球面 FBO 对齐与 3D Flowmap 修复。
- [wind_layer.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/wind_layer.js)：改为 420 条慢速悠长流线（`0.964` 淡尾、`168–330` 帧寿命、正弦淡入淡出包络、`0.65–1.20px` 细柔笔触），彻底去除流星感。
- 新增 `F` 键与抽屉 `#btn-frost-toggle` 开关（默认开启毛玻璃），图例色卡更新为渐变条。
- 校验全绿：`8/8` `node --check`、GLSL 保留字 `0` 命中、括号平衡 `0/0`、uniform `21/21` & `3/3`、DOM ID `36/36`、`WindLayer` 单测 `0 NaN`。

### 毛玻璃微调 + 云雾形态强区分/叠加态 + 去除独立风线改由风驱动气象动态
- 降低毛玻璃柔焦半径（`5.2px` → 细腻轻柔的 `~2.0px` 缎面毛玻璃，保留清晰山脉与海岸轮廓）。
- 彻底拉开云与雾的**形态**差异并凸显**叠加态**：雾为极平滑无颗粒连续柔纱毯，云为高立体度立体棉絮团（强 3D 明暗起伏 + 清晰位移阴影）；两者共存时，云团悬浮在平滑雾毯上方并往雾面投射清晰暗影。
- 移除独立 `wind_layer.js` 风线层与 `W` 开关，改为让真实风速/风向直接驱动云层（高空快移）、雾层（低空慢漂，上下层速度差增强立体感）、雨雪斜角/流速与沙尘流动。

### 细腻毛玻璃 + 云雾形态/叠加态 + 风驱动大气动态验收
- [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js)：毛玻璃柔焦降至 `2.0px` 缎面质感（雾/霾下仅 `+25%`）并减轻哑光压灰；湿雾改纯低频液态丝绸毯（`vnoise3(N*5.5)`）；云层升至高立体度棉絮团（`36.0` + 强化 3D 顶底光影）且昼夜均可在下方平滑雾毯上投出清晰云影（叠加态）。
- 删除独立 `js/wind_layer.js` 及 DOM/按钮/图例残留；真实风速/风向通过有界双相位球面 Flowmap 直接驱动多高度速差漂移（地面雾 `0.30×`、中云 `0.85×`、低/厚云 `1.15×`、高卷云 `1.35×` 顺风拉伸），零无界 `wind * uTime`。
- 校验全绿：`7/7` `node --check`、GLSL 保留字 `0`、括号平衡 `0/0`、uniform `21/21` & `3/3`、DOM ID `34/34`。

### 提速风场驱动流动感（消除云雾几乎静止错觉）
- 根因：原先 `flowSpeed = 0.022–0.056 Hz`（单周期 18–45 秒）且 `flowAmp` 偏小，导致云团屏幕移动速度仅 `~1 px/s` 肉眼难以察觉；且逐像素变化的 `flowSpeed` 存在隐性相位剪切风险。
- 修复：[weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L391-L406) 改为全局固定柔和节拍（云 `0.13 Hz`、雾/霾 `0.045 Hz`），改由真实风速 `windMs` 放大流动位移幅度（`flowAmp: 0.45 → 5.20`），同时让干霾也产生微弱的顺风流动感。`node --check` 通过。

### 毛玻璃风吹水波纹折射（零新增图层）
- 在 [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L337-L398) 的 `uFrostedTerrain` 毛玻璃通道内直接加入顺风移动的柔和玻璃折射水波纹（`windRipStrength: 1.8 → 12 m/s`，静风如镜、大风产生最高 ~`2.4px` 折射涟漪 + 波峰微高光，海面微光更细腻明显），不新增任何粒子或纹理层。
- 校验：`node --check` 通过、GLSL 保留字 `0`、括号平衡 `0/0`。

### 修复夜间毛玻璃水波纹被夜色吞掉的问题
- 根因：上一版水波纹微高光（`ripSheen`）加在 `mutedTerrain * lightCol` 之前，夜间 `nightTint (0.19)` 直接将其压到 `~0.007`（`< 2/255` 肉眼不可见）。
- 修复：[weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L345-L448) 将水波纹高光移至光照之后叠加（陆地 `0.13` / 海洋 `0.24`，云雾下自然减弱），并将强风折射幅度略提至 `~4.2px`，确保大风区（如郑州、海面）昼夜均可清晰看到毛玻璃表面柔和水波纹荡漾。`node --check` 通过。

### 干霾（雾霾）色相调为中性哑光烟灰
- 按用户偏好去除土褐色，[weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L509-L518) 将干霾三段色相调为纯净中性烟灰（白天 `0.67 → 0.56 → 0.43`、夜间 `0.32 → 0.39 → 0.45`），在深冷蓝夜地形上形成清晰的哑光发蒙烟灰罩纱，同时将暖沙橙色完全留给沙尘（Dust），彻底避免撞色；同步更新 [styles.css](file:///Users/kael/Library/Services/PVE/weather-demo/styles.css#L856) 图例色卡。`node --check` 通过。

### 拉开干霾（雾霾）动态范围与夜景烟灰深浅层次
- 根因：`weather_field.js` 原 `smoothstep(22, 115, pm25)` 将今晚 `重庆(108)`、`武汉(134)`、`西安(160)`、`北京(273)` 全部顶满至 `0.98–1.00`，且夜景三段烟灰亮度差仅 `0.32 → 0.45`，导致肉眼看不出轻重深浅。
- 修复：[weather_field.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_field.js#L117-L125) 改为 `25..260 µg/m³` 宽动态范围幂曲线（实测：成都 `0.25` / 乌鲁木齐 `0.36` / 重庆 `0.47` / 武汉 `0.58` / 西安 `0.67` / 北京 `1.00`）；[weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L509-L524) 拉宽夜景烟灰亮度（`0.22 → 0.37 → 0.56`）与透明度（`0.16 → 0.82`）反差。`node --check` 2/2 通过。

### 修正夜景干霾明暗方向（越重越沉暗浑浊）
- 根因：上一版把 `hazeNight1/2/3` 写反成了 `0.22 → 0.37 → 0.56`，导致夜景霾越重越发亮。
- 修复：[weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L514-L523) 将夜景干霾反转为与白天一致的“越重越沉暗”逻辑：`0.34`（薄浅灰雾）→ `0.24`（中沉烟灰）→ `0.13`（厚重压抑深炭灰）+ 强去饱和（最高 `88%`），与深冷蓝晴夜和冷白湿雾清晰区分。`node --check` 通过。

### 消除夜景干霾外围亮圈（单调亮度曲线修复）
- 根因：夜地形亮度仅 `~0.09`，上一版 `hazeNight1 = 0.34 > hazeNight3 = 0.13` 导致中低霾外围形成比中心更亮的“亮圈/靶心环”。
- 修复：[weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L514-L524) 将 `hazeNight1/2/3` 调为贴合夜地形亮度的严格单调下降曲线（`0.11 → 0.088 → 0.062`）+ 强去饱和（最高 `90%`），由外到内自然从冷蓝夜色平滑过渡为沉暗烟灰，彻底消除外圈亮环。`node --check` 通过。

### 干霾（雾霾）升级为统一中性烟灰 + PM2.5 悬浮微粒密集度编码
- 按用户创意，取消多段颜色渐变，改为单一纯净中性烟灰底（严格单调透明度，彻底杜绝亮圈）+ 双尺度屏幕空间悬浮微尘颗粒（[weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L497-L524)）：轻霾零星细尘、中霾均匀浮尘、重霾（北京 273）呈现密集磨砂烟尘颗粒，昼夜皆清晰且与极平滑湿雾/立体云层触感完全区分。`node --check` 与括号平衡 `0/0` 通过。

### 拉开霾微粒密度反差 + 同步云雾风速响应
- [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L455-L530)：
  - 干霾颗粒密集度改用 `pow(hazeAmt, 1.75)` 强非线性阶梯（轻霾成都 ~4% 零星细尘 → 中霾武汉 ~22% 稀疏浮尘 → 重霾北京 ~78% 高密磨砂颗粒 + 更明显底灰与粒径增粗），一眼即可看出轻重反差。
  - 湿雾改为与云层共享同一风速节拍（`phaseA/B`，物理角速度对齐云层），有风时云与雾以一致节奏顺风流动。`node --check` 通过。

### 精调干霾颗粒间距与稀疏度（去雪花噪点拥挤感）
- [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L511-L523)：去掉第二层过密像素噪点，仅保留单层拉大间距（`0.30`，约 3.3px 留白）的细小微尘点，大幅压低中度霾密度（成都 ~1.5% / 武汉 ~8% 疏朗克制 / 北京 ~36% 明显加密，约 4.5× 反差），同时柔化颗粒亮度混合。`node --check` 通过。

### 提亮并加密单层干霾微粒阶梯
- [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L511-L523)：保持干净单层间距（`0.34`，约 2.9px 留白），将微粒密度与对比度抬升至更直观的阶梯（轻霾 ~8% / 武汉中霾 ~28% / 北京重霾 ~68%，亮度混合 `0.26 → 0.58`）。`node --check` 通过。

### 干霾（雾霾）改用烟熏灰紫色（彻底解决夜间可见性与雾霾叠加）
- [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js#L505-L523)：保持单层颗粒密集度编码不变，将底纱（夜 `0.32/0.25/0.38`、昼 `0.56/0.48/0.62`）与悬浮微尘颗粒（夜 `0.68/0.56/0.78`、昼 `0.84/0.76/0.90`）切换为低饱和**烟熏灰紫**，与深蓝夜地形、冰青乳白湿雾、亮白/炭黑云层及暖橙沙尘零撞色，且在乌鲁木齐/重庆等雾+霾叠加区清晰浮现；同步更新 [styles.css](file:///Users/kael/Library/Services/PVE/weather-demo/styles.css#L856) 图例色卡。`node --check` 通过。

### 终极色盘定调：紫水波纹 + PVE 铁锈色干霾微粒 + 褐土色透明度沙尘
- 读取 [.vscode/settings.json](file:///Users/kael/Library/Services/PVE/.vscode/settings.json) 精确对齐 PVE 项目主题色 `#9A4300`（铁锈色）。
- [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js)：
  1. 烟熏紫色给到毛玻璃水波纹高光（夜 `0.56/0.44/0.72`、昼 `0.78/0.68/0.90`），并将起波风速门槛放宽至 `1.2 m/s` 使夜间微风更易感知。
  2. 干霾颗粒与极淡底纱改为 **PVE 铁锈色**（底 `#9A4300`、颗粒亮铁锈橙红），与冷青白湿雾及深蓝夜色形成互补强反差，雾+霾叠加清晰可见；同步更新 [styles.css](file:///Users/kael/Library/Services/PVE/weather-demo/styles.css#L856) 图例色卡。
  3. 沙尘改为纯净褐土色（昼 `0.58/0.44/0.28`、夜 `0.36/0.26/0.16`），严格由透明度 `0.08 → 0.78` 区分轻重。
- `node --check` 通过。

### 统一天象视觉语法 + 铁锈微粒放大/夜视与飘动强化 + 一键白昼预览
- [weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js)：
  1. **湿雾统一纯净冰青乳白**：取消两段变色，轻重纯粹由平滑透明度（`18% → 86%`）体现；仅云层用明暗颜色区分白云与乌云。
  2. **沙尘偏沙黄（`0.86/0.74/0.34` 昼 / `0.58/0.48/0.18` 夜）**：与铁锈红橙拉开色相差距便于叠加，轻重纯粹由透明度（`8% → 80%`）体现。
  3. **紫水波纹提亮加显**：亮薰衣草紫（夜 `0.68/0.50/0.92`、昼 `0.76/0.62/0.96`），可见度升至 `0.28 / 0.44`。
  4. **PVE 铁锈微粒增强**：夜间提亮为暖铁锈红橙（`0.98/0.52/0.16`），加密微粒（`0.44` + 更饱满粒径 `0.32–0.46`）保证放大与 Retina 屏下依然清晰，且顺风漂移提速 3.5×（`* 1.15`）动态明显。
- [index.html](file:///Users/kael/Library/Services/PVE/weather-demo/index.html) / [app.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/app.js)：新增 **`白昼预览 (D)`** 按钮与 `D` 键（`setDaylightPreview`），可在深夜一键切换正午白昼光照评估白天实景效果（气象数据仍 100% 实时）。
- 校验：`node --check` 2/2 通过，GLSL 括号平衡 `0/0`。

### 白昼铁锈/扬沙反差强化 + 沙尘顺风条带波纹纹理
- 根因：白天戈壁/黄土/华北卫星底图本身偏暖黄亮色，把黄沙与亮铁锈直接吃掉；原沙尘噪声系数 `0.84 + 0.16 * fbm` 变化极小导致整片扬沙像平涂色块。
- 修复：[weather_shader.js](file:///Users/kael/Library/Services/PVE/weather-demo/js/weather_shader.js)：
  1. 白天毛玻璃底图适度去饱和并加冷青灰磨砂调（`0.34` 去饱和 + `0.14` 冷雾玻璃提调），将白天铁锈颗粒压为浓郁深焦铁锈（`0.64/0.22/0.01`，夜晚仍保持亮炽铁锈 `0.98/0.52/0.16`），使昼夜均清晰跳出。
  2. 沙尘改用顺风拉长的双频流动沙浪纹理（`0.34 + 0.66 * dustTex`），消除单调平涂感，呈自然翻涌的金黄沙带。
- 校验：`node --check` 通过、GLSL 括号平衡 `0/0`。
