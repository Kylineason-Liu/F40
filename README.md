# F40 / Nordschleife

[播放正片](output/F40_Nordschleife.mp4) · [按镜头和转向角浏览](output/index.html) · [10 位母版](output/F40_Nordschleife_ProRes.mov) · [打开动画工程](assets/F40_Nordschleife.blend) · [静态车模](assets/F40_Stradale.blend) · [车身与实拍对照](output/Checks/index.html) · [试剪与复拍](output/Checks/LightComparison.jpg) · [材质对照](output/Checks/Materials.html) · [车身路尘开关对照](output/Checks/RoadFilm.png) · [坐姿](output/Checks/DrivingPosition.jpg) · [侧风道](output/Checks/DoorInlets.jpg) · [换挡](output/Checks/Cockpit.jpg) · [前轮转向](output/Checks/Steering.jpg) · [转向慢放](output/Checks/SteeringMotion.mp4) · [素材和署名](SOURCES.md)

30 秒，1920 × 1080，30 fps，900 帧。Blender Cycles 制作，H.264 画面搭配 48 kHz 立体声。片中 13 个机位跨越北环的四段路。镜头在不同区段间直接切换，车速与入弯位置随区段重新起算。

[素材和模型](assets/) · [制作脚本](build/) · [原始渲染帧](render/Nordschleife/README.md) · [成片与检查资料](output/)

既有 900 帧按原片归档。如需改变场景后重渲，请为 OUT 和合成输入选择新的目录，避免跳过同名旧帧。

## 看哪里

| 片中时间 | 帧号 | 内容 |
| --- | --- | --- |
| 0.00–8.13 s | 1–244 | Caracciola-Karussell。先看左前轮相对轮拱的角度，再看入碗、倾斜混凝土板和出弯时的后悬。 |
| 8.13–18.43 s | 245–553 | Brünnchen。路边长焦、二挡升三挡、迎面跟拍和弯心横移。换挡特写在 11.57–13.30 s。 |
| 18.43–24.00 s | 554–720 | Pflanzgarten I。侧后追拍，21.00 s 切进驾驶席，随后从坡下回看。 |
| 24.00–30.00 s | 721–900 | Sprunghügel 至 Bellof 方向。树影中的车头和末段加速。 |

[13 个机位总览](output/Checks/CameraRoll.jpg)和[逐机位表](output/Checks/Shots.csv)便于定位剪辑点、焦距和速度。[赛道静帧](output/Views/Track/)按镜头顺序排列，直接取自三维渲染，经过与正片相同的基础色调处理，保留清晰的无损 RGB 画面。这里没有视频压缩、最后的颗粒及淡出。

[四组光影对照](output/Checks/LightComparison.jpg)按同一时间点并排，部分镜头重新取景。[30 秒动态对照](output/Checks/LightMotion.mp4)保留两版原来的画面更新频率，左侧试剪为 10 fps，右侧正片为 30 fps。这段对照视频没有声音。4.57 秒处可以看见树冠在清漆和风挡上的反射，12.80 秒处看右手投在金属挡板上的阴影，21.53 秒处看阳光如何穿过前方林地。车漆、座舱和赛道共用同一方向的日光与天空照明。路面将轮胎磨痕、柏油颗粒和弯内的混凝土板分开处理。

[座舱细节对照](output/Checks/CabinDetails.jpg)左列为 Atelier，右列为北环版。可对照安全带穿过座椅的位置、挡把与座垫之间的高度差、仪表台植绒与方向盘皮革的反光。球头和挡板的尺寸推算见[实车资料](SOURCES.md)。

## 这一版的表面与坐姿

[材质对照页](output/Checks/Materials.html)有十组相同机位的 1080p 图，可左右拖动或放大检查。左图是上次开场样片所用的材质，右图是正片材质。两边均保留各自的调色和镜头扩散，省去视频压缩与额外颗粒。[并排小样](output/Checks/Materials.jpg)便于快速浏览。

[车身路尘开关对照](output/Checks/RoadFilm.png)使用正片第 424 帧（14.10 秒）和第 17 帧（0.53 秒）。A 列在临时场景中关闭红色车漆的尘迹和颗粒，B 列直接取自正片的原始帧。机位、照明和调色相同，两列都省去了视频压缩和后期胶片颗粒。中间一行将小进气口放大两倍。第 424 帧对应五秒换挡片段的第 4.10 秒。

- 车身按薄漆复合材料的外观处理。底色、纤维起伏、表面细纹、反光和迎风面的尘点分别控制。玻璃表面的微小痕迹会改变反射与透射。
- 柏油、混凝土、沥青修补及红白路肩采用各自的粗糙度与颗粒分布。路边碎屑、落叶、草穗沿道路边缘散布。树冠、叶片、草坪和护栏保留不同尺度的明暗变化。
- 仪表台绒面、座椅织物、方向盘皮革、手套、金属挡板与驾驶服各自使用不同的微表面。主视频保留低强度的动态颗粒，母版保留同一套材质、柔化与调色，方便继续处理。
- [驾驶员坐姿图](output/Checks/DrivingPosition.jpg)上方是换挡镜头的第 399 帧对照。下方是从工程提取的裤腿和鞋，叠加估算的关节中心。髋到膝为 426 mm，膝到踝为 357 mm。腿部以固定坐姿放在脚舱内，膝盖弯曲，脚踏板没有独立运动。方向盘和换挡动作由上肢完成。与座椅软垫的接触按轻微压入处理。
- [碰撞记录](output/Checks/Posture.json)给出每秒 120 次采样的测试范围。复核时可从本目录运行 `"$BLENDER" -b -Y assets/F40_Nordschleife.blend --python-exit-code 1 -P build/posture_check.py`。检查包含双腿主网格与轮圈、挡把、钥匙、红色标签、手套和袖子，未逐根检查缝线。

## 在 Blender 里看

用 Blender 5.3.1 或兼容版本打开 `assets/F40_Nordschleife.blend`。工程停在第 138 帧。按 Shift + 左方向键回到第 1 帧，空格播放，数字键盘 0 切回摄影机，F12 渲染当前帧。时间轴标记负责切换摄影机。工程已打包图像与四轨声音，不依赖脚本自动执行。实体视图用于编辑，完整光影请看渲染结果。高密度林地在视口里可能跳帧，实时全速回放请用 MP4。

- `F40 | Road` 控制车辆整体位置，`F40 | Suspension` 管理悬架姿态。转向节与自转轮组分离，刹车卡钳跟随转向节。方向盘、指针、手臂、换挡杆与钥匙都有独立动画。
- 前轮的偏角随轨迹曲率变化，左右轮分别计算。开场采用短曝光。在车身坐标中，左转为正。第 1、39、64 帧左前轮分别约为 −1.73°、+4.47°、+5.00°。可在 [Steering.csv](output/Checks/Steering.csv) 中查看由实际轮胎网格测得的角度，`Handwheel` 表示方向盘角度。横向换挡时挡杆通过金属挡板中央的通道，检查结果见 [Selector.json](output/Checks/Selector.json)。
- 换挡前，右手在方向盘上松开手指，抬起手腕，在挡把上重新收拢。手指姿态保存在 `Pilot | R • Glove` 的形态键中。左手一直随方向盘转动。六次换挡的手套与座舱网格抽查见 [Gloves.json](output/Checks/Gloves.json)。采样检查只能发现采样时刻与列入检查的部件之间的相交。
- 在合成区可调大气远近、日光高亮和逐机位曝光。车漆的漆底与清漆使用不同法线。玻璃、轮胎、布绒、压花皮革、刷纹金属和路面分别控制粗糙度与微观凹凸。摄影机按镜头设光圈、焦距、快门时间和对焦距离。换挡镜头的焦点从方向盘移向右手。
- 在视频序列编辑器中可分别静音发动机、赛道旁声音、胎噪和换挡、吉他四个声部。单独的 WAV 和混音在 [Audio](assets/Audio/)。`assets/Audio/Mix.wav` 是成片使用的无损主混音，调整 Blender 声轨后需要重新导出混音再压片。
- `assets/F40_Stradale.blend` 是保留小零件的车模工程，包含棚拍、开门抬后盖、日光、黄昏四个场景和可播放的环绕镜头。可单独查看[座舱](output/Views/Cabin.png)、[座椅与安全带](output/Views/Buckets.png)、[换挡机构](output/Views/Shift.png)和[方向盘](output/Views/Momo.png)。[Views](output/Views/) 另存 34 张静态车模效果图。静态版本与行驶版本共享车辆构型，灯光、漆面细节、装配层级及动画分别设置。旧版工程见 [Atelier 压缩包](assets/F40_Atelier.zip)。

## 渲染与重建

以下命令在本文件所在目录运行。建议编辑时用一份项目副本，避免覆盖已有成片、工程、音轨和检查结果。Mac 测试环境为 Blender 5.3.1、Metal、Python 3.13、NumPy、SciPy 和带有 libx264 的 FFmpeg / FFprobe。Blender 自带 Python 用于三维场景。单独安装的 Python 用于运动参数、声音与成片编码。需要 10 位母版时，FFmpeg 还要具备 prores_ks 编码器。

设定 Blender 路径，先试一张第 138 帧。默认用 Metal，无 Metal 的主机可将 `DEVICE=CPU` 放在同一条渲染命令开头。

```bash
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
OUT="$PWD/render/Proof" FRAMES="138" W=1280 SPP=24 "$BLENDER" -b -Y assets/F40_Nordschleife.blend --python-exit-code 1 -P build/render_film.py
```

用 2368 × 1332 的 16 位 RGB 中间帧渲染整片，再缩到 1080p。建议为中间帧预留 20 GB。场景文件中默认分辨率为 1080p，命令中的 W 只改变本次渲染。

```bash
OUT="$PWD/render/Nordschleife/Frames" W=2368 SPP=96 SENSITIVITY=.019 MINSAMPLE=22 DEPTH=16 caffeinate -i "$BLENDER" -b -Y -t 6 assets/F40_Nordschleife.blend --python-exit-code 1 -P build/render_film.py
python3 build/finish.py "$PWD/render/Nordschleife/Frames" "$PWD/output/F40_Nordschleife.mp4"
```

以下可选命令分别导出 ProRes 422 HQ 母版、13 张无损静帧和含驾驶数据的离线播放页。母版保留 10 位视频及 24 位 PCM 音频，使用相同的光学衰减和调色，省去 MP4 的附加颗粒。

```bash
python3 build/finish.py "$PWD/render/Nordschleife/Frames" "$PWD/output/F40_Nordschleife_ProRes.mov"
python3 build/stills.py "$PWD/render/Nordschleife/Frames"
python3 build/player.py
```

成片导出后可用 `python3 build/review.py` 解码两份影片，检查画面时序和音频。结果见 [播放检查](output/Checks/Playback.json) 和 [逐帧亮度](output/Checks/FrameLevels.csv)。

中间帧按 `NS_0001.png` 至 `NS_0900.png` 编号。已完成的帧自动跳过。创建 `render/Nordschleife/Frames/STOP_AFTER_FRAME` 可在一帧写完后停止，移走标记再运行即可继续。同一目录只用于同一版画面和相同分辨率。指定 `FRAMES="1 39 64"` 选择帧，或用 `START=245 END=553` 选择区间。加 `REPLACE=1` 会重画所选帧。编码时会核对 900 帧、尺寸、片长、声画规格和素材署名。

下列步骤只在需要重新生成场景时运行。已有的两份 Blender 工程可直接编辑或渲染。

```bash
SAVE="$PWD/assets/Rebuilt.blend" "$BLENDER" -b -Y assets/Source/F40_Refined.blend --python-exit-code 1 -P build/Vehicle/build.py
"$BLENDER" -b -Y assets/Rebuilt.blend --python-exit-code 1 -P build/prepare_car.py
python3 build/drive.py
python3 build/motion.py
SETS="steel forest features pilot" SOUND=0 OUTFILE="$PWD/assets/Silent.blend" "$BLENDER" -b -Y assets/Car.blend --python-exit-code 1 -P build/film.py
python3 build/soundtrack.py
SETS="steel forest features pilot" AT=138 PACK=1 MAXSPP=96 SENSITIVITY=.019 MINSAMPLE=22 OUTFILE="$PWD/assets/Rebuilt_Film.blend" "$BLENDER" -b -Y assets/Car.blend --python-exit-code 1 -P build/film.py
```

上述步骤依次构建静态车模、合并可动车辆、规划路线、生成 120 Hz 动作、计算摄影机位置、按转速与机位混音，最后生成带四音轨的动画工程。只改光泽或照明时，可以跳过前面的步骤，直接从现有的 `assets/Car.blend` 和动作数据执行最后一行。场景重建从项目附带的地形、路网和植物库开始，无需重新下载原始地理瓦片。三张程序生成的材质数据图已随工程附上，需要重建时可运行 `python3 build/weather_maps.py`。可选的 `make_plants.py` 用于重新加工外部植物原料，本项目已提供处理过的 `Woodland.blend`。

## 工程组成与验证范围

| 文件 | 用途 |
| --- | --- |
| `build/Vehicle/` | 车身曲面、灯腔与风道、内饰、轮组、发动机、维修场景及检查工具。 |
| `assets/Survey/` | 航片衍生纹理、地形、赛道中心线、路肩和林地分布。以 ETRS89 / UTM 32N 与当地高程为基准，使用本地米制原点。 |
| `build/roads.py`、`ribbon.py`、`steel.py`、`forest.py`、`features.py` | 组装赛道、混凝土板、护栏、地表、植被、观众与路边细节。 |
| `build/posture.py`、`posture_check.py` | 驾驶员腿部、鞋、关节中心、与驾驶控制件和座舱的间隙。 |
| `build/wear.py`、`weather_maps.py`、`trackside.py` | 材质数据、车身尘点、座舱纤维、柏油磨损与路肩几何。 |
| `build/drive.py`、`motion.py`、`mechanics.py`、`pilot.py`、`gauntlet.py`、`cuts.py` | 路线、悬架、驾驶员、轮组、换挡与摄影机。 |
| `build/light.py`、`optics.py`、`lacquer.py`、`cabin.py`、`pavement.py`、`ecology.py` | 天光、材质、车内织物及金属、路面、树冠和光学效果。 |
| `build/soundtrack.py`、`post.py`、`negative.py`、`finish.py` | 声音、时间轴、成片调色和编码检查。 |
| `build/player.py`、`screening.html.in`、`stills.py` | 生成全离线播放器、按帧读取的驾驶数据和 13 张镜头静帧。 |
| [车身](output/Checks/Dimensions.json) · [车头](output/Checks/Front.json) · [翻灯](output/Checks/Doors.json) · [前盖](output/Checks/Hood.json) | 车型尺寸、开口与玻璃、翻灯装配及曲面抽查。 |
| [轮廓](output/Checks/Contours.csv) · [环视](output/Checks/Orbit.csv) · [正面开口](output/Checks/FrontFeatures.csv) | 相机配准后的轮廓、三档仰角共 108 个环视机位及前部开口比较。 |
| [场景检查](output/Checks/Preflight.json) · [车底间隙](output/Checks/Clearance.csv) · [轮胎](output/Checks/Contact.json) · [视线](output/Checks/Sightlines.csv) | 工程资源、车辆与路面关系及车外机位中心视线。每帧轮胎明细在 [Tyres.csv](output/Checks/Tyres.csv)。 |

静态实车对照先用相同几何、相同摄影视角的中性灯光图固定车身配准边界，避免棚拍高光改变轮廓定位。实车轮廓按 1000 单位宽归一化，包含不同年份的参考车，数值是二维投影差，不能直接换算为毫米。以 4358 × 1970 × 1124 mm 和轴距 2450 mm 校准模型，车宽不计后视镜。遮挡结构、悬架响应、风景与具体时刻的光照有估计成分。轮胎以空载半径轻微压入路面近似受载接地。车辆运动是以地形和速度约束驱动的动画，未使用实车采集的遥测。
