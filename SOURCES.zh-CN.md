# F40 / Nordschleife · 素材、改编与署名

[English](SOURCES.md) · **简体中文**

这是一段独立制作的三维动画。车辆和赛道名称用于识别画面主体。画面、驾驶表演和剪辑由本工程制作，没有使用赛事转播、游戏画面或实拍视频作背景。品牌、赛事和摄影原作的权利归各自权利人。

## 声音

- **Ferrari F40 – engine and exhaust sound** · Car Trends。[Wikimedia Commons 音源](https://commons.wikimedia.org/wiki/File:Ferrari_F40_-_engine_and_exhaust_sound_%28YouTube_yfF5gtwxBzY%29.opus)取自[原始视频](https://www.youtube.com/watch?v=yfF5gtwxBzY)。Commons 页面标注 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)，并提示外部授权尚待独立复核。用于公开发行前请复核原始授权，并随片保留署名。本工程采用页面提供的 Ogg 转码，从中取样、剪辑、变调，按转速、机位相对速度、距离和遮蔽情况混音。
- **Hi Fi Brutality** · Jason Shaw，[Audionautix](https://audionautix.com/free-music/hard-rock) · [源文件](https://audionautix.com/Music/HiFiBrutality.mp3) · [授权说明](https://audionautix.com/creative-commons-music) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。节选、剪辑、均衡并随镜头调节电平。
- 风噪、车内传动、换挡、接缝冲击和胎噪由本工程合成。音画对应由动画运动数据驱动。没有使用在这四个弯道同步录制的现场声。原始录音及乐曲在 `assets/Audio/Sources/`，成片容器的 comment 字段也写入了署名和许可。

## 地图、航片和地表

**© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de** · [开放数据](https://lvermgeo.rlp.de/geodaten-geoshop/open-data) · [Datenlizenz Deutschland – Namensnennung 2.0](https://www.govdata.de/dl-de/by-2-0)。

采用莱茵兰-普法尔茨州 2025 年的 [DGM1 数字地形](https://geoshop.rlp.de/opendata-dgm1.html)、[DOM1 地表模型](https://geoshop.rlp.de/opendata-dom1.html)及 2023 年 [DOP20 正射航片](https://geoshop.rlp.de/opendata-dop20.html)。原始瓦片记录、校验值、数据年份和本地原点见 [Survey.json](assets/Survey/Survey.json)。由这些资料拼接、裁切、注册和重采样，得到地形网格、坡度、树冠和地表分区、路面及路旁标记。近处路肩、混凝土板、护栏及路网由几何重建补足。具体天气、树木形态、观众、车辆及标记磨损是艺术复原。

**© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)** · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。赛道路网取自 Overpass 局部提取，按正射影像配准、平滑并转换到本地米制坐标。提供[原始提取](assets/Survey/Map-original.json)和[配准线路](assets/Survey/Alignment.csv)。提取与衍生的 OSM 路网数据按 ODbL 提供，其他素材的许可分别列在本页。

## 灯光、地面和植物

以下源素材来自 [Poly Haven](https://polyhaven.com/license)，按 [CC0](https://creativecommons.org/publicdomain/zero/1.0/) 提供。天空来自独立的日光环境贴图，按画面重新定向并分离太阳直射。材质通道经裁切、混合、缩放与着色。植物经过网格简化、材质重建后按地形散布。

| 用途 | 资源 | 创作者 |
| --- | --- | --- |
| 赛道天光 | [Kloofendal 48d Partly Cloudy (Pure Sky)](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) | Greg Zaal, Jarod Guest |
| 柏油、接缝、金属与混凝土 | [Asphalt Track](https://polyhaven.com/a/asphalt_track) | Dimitrios Savva |
| 柏油、接缝、金属与混凝土 | [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden, Sergej Majboroda |
| 柏油、接缝、金属与混凝土 | [Asphalt 02](https://polyhaven.com/a/asphalt_02) | Rob Tuytel |
| 柏油、接缝、金属与混凝土 | [Asphalt 05](https://polyhaven.com/a/asphalt_05) | Amal Kumar |
| 柏油、接缝、金属与混凝土 | [Asphalt 07](https://polyhaven.com/a/asphalt_07) | Charlotte Baglioni |
| 柏油、接缝、金属与混凝土 | [Brushed Concrete 04](https://polyhaven.com/a/brushed_concrete_04) | Amal Kumar |
| 柏油、接缝、金属与混凝土 | [Metal Plate](https://polyhaven.com/a/metal_plate) | Rob Tuytel |
| 路边地表 | [Gravel](https://polyhaven.com/a/gravel) | Dimitrios Savva |
| 路边地表 | [Forest Leaves 04](https://polyhaven.com/a/forest_leaves_04) | Rob Tuytel |
| 路边地表 | [Grass Ground](https://polyhaven.com/a/grass_ground) | Charlotte Baglioni |
| 路边地表 | [Grass Concrete Pavement](https://polyhaven.com/a/grass_concrete_pavement) | Charlotte Baglioni |
| 座舱与驾驶服 | [Brown Leather](https://polyhaven.com/a/brown_leather) | Rob Tuytel |
| 座舱与驾驶服 | [Scuba Suede](https://polyhaven.com/a/scuba_suede) | colormass, Rico Cilliers |
| 座舱与驾驶服 | [Velour Velvet](https://polyhaven.com/a/velour_velvet) | colormass, Rico Cilliers |
| 座舱与驾驶服 | [Denim Fabric 03](https://polyhaven.com/a/denim_fabric_03) | colormass, Rico Cilliers |
| 座舱与驾驶服 | [Denim Fabric 05](https://polyhaven.com/a/denim_fabric_05) | colormass, Rico Cilliers |
| 林地 | [Tree Small 02](https://polyhaven.com/a/tree_small_02) | Rico Cilliers |
| 林地 | [Shrub 01](https://polyhaven.com/a/shrub_01) | Rico Cilliers |
| 林地 | [Shrub 02](https://polyhaven.com/a/shrub_02) | Rico Cilliers |
| 林地 | [Shrub 04](https://polyhaven.com/a/shrub_04) | Rico Cilliers |
| 林地 | [Grass Medium 02](https://polyhaven.com/a/grass_medium_02) | Rico Cilliers |
| 林地 | [Fir Sapling Medium](https://polyhaven.com/a/fir_sapling_medium) | Rob Tuytel, Rico Cilliers |
| 林地 | [Fern 02](https://polyhaven.com/a/fern_02) | Rob Tuytel, Rico Cilliers |
| 静态车模环境 | [Urban Street 01](https://polyhaven.com/a/urban_street_01) | Andreas Mischok |
| 静态车模环境 | [Tree Lined Driveway](https://polyhaven.com/a/tree_lined_driveway) | Dimitrios Savva, Jarod Guest |
| 静态车模环境 | [Suburban Parking Area](https://polyhaven.com/a/suburban_parking_area) | Jacopo Voltolina |

## 座舱尺寸与参考图

座椅织带、手刹、三只辅助仪表、方向盘与金属换挡板的形状以 [RM Sotheby’s 1990 F40 图集](https://rmsothebys.com/auctions/dd24/lots/r0036-1990-ferrari-f40/) 为主要视觉参考。[1991 零件目录第 31 图](https://www.iw1axr.eu/Manuali_off/Catalogo%20Ricambi%20Ferrari%20F40%201991.pdf#page=94)将换挡球头列为 103301。[Superformance 零件页](https://www.superformance.co.uk/308/fittings.html)列出了可代替这一零件号的 47 mm 球头和原式黑色球头。原式零件的出厂直径未确认。模型取约 47 mm 作为近照透视配准的比例参考，在照片中取换挡板四角、三条槽的前后端和两颗固定螺钉的中心，估算板面长约 103 mm、宽约 77 mm。以上仅是重建尺寸，未对原车测量。

## 表面重建

[1990 Ferrari F40 的原车细节](https://girardo.com/car/1990-ferrari-f40-17/)和 [DK Engineering 刊载的 F40 专文](https://www.dkeng.co.uk/press/1338926480-9c910818f74f7c8aeec37022b96b1213.pdf#page=7)介绍了部分车辆薄漆下仍能辨认出复合材料织纹的特征。织纹尺度、尘点、擦痕和老化程度按画面估计。三张材质数据图 `assets/Stock/Lacquer.png`、`Aggregate.png` 和 `Lint.png` 由工程自行生成，存储多通道数值，用于法线、表面粗糙度和局部色调变化。其余摄影材质见上表。

## 实物与实景参考

- 初始车辆来自用户的 Skydive 文件。生产模型另建车身曲面、玻璃、车灯、座舱、轮组和机械分件。主要实车轮廓参考 [RM Sotheby’s 1990 F40](https://rmsothebys.com/auctions/dd24/lots/r0036-1990-ferrari-f40/) 和 [Revival Sports Cars 1988 F40 俯拍](https://revivalsportscars.com/gallery/ferrari-f40/ferrari-f40-1988-classic-top-view-red/)。`output/Checks/Study/` 包含供个人比对的低分辨率实拍样本，照片不列入影片，也不在 CC0 范围内。对外分享请排除这些样本或先取得许可。
- 日光下的钣件反射与内饰质感参考 [Road & Track / DW Burnett](https://www.roadandtrack.com/photos/g45022792/ferrari-f40-photos/) 和 [Hagerty / Andrew Trahan](https://www.hagerty.co.uk/articles/car-profiles/the-fever-dream-of-a-ferrari-f40/)。转速与车速换算参考 [Car and Driver 道路测试表](https://s3.amazonaws.com/amv-prod-cad-assets/files/ferrari-f40-archived-test-review-car-and-driverferrari-f40-full-story.pdf#page=7)。各车年份、规格及拍摄透视有差异。
- 赛道细节参考 [PistonClick / Andrew 和 David Harbey](https://www.pistonclick.com/newpageecc91d16)、[Porsche 对 Caracciola-Karussell 的介绍](https://newsroom.porsche.com/en/2020/motorsports/porsche-nuerburgring-nordschleife-caracciola-karussell-22455.html)、[Pflanzgarten 弯道实景](https://nring.info/nurburgring-nordschleife-corners/pflanzgarten/)与[北环线路介绍](https://www.nordschleife-erfahren.de/streckenuebersicht/streckenverlauf/)。
