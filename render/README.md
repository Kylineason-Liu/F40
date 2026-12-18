# F40 渲染记录

[北环正片的 900 帧](Nordschleife/README.md) · [最终播放器](../output/index.html)

## 旧版环视与车头特写

[旧版 Atelier 工程压缩包](../assets/F40_Atelier.zip)

当前模型的环视和车头特写都已完成。原始 PNG 存放在 [Front/](Front/)。其中 576 张来自本版主工程，另有 288 张由修订前的模型重新渲染，供同机位对照。所有序列从 0 开始编号。

| 内容 | 范围 | 分辨率 | 每像素最高采样数 |
| --- | --- | --- | ---: |
| [贴地环视 1°](Front/Orbit/Low/) | Q000–Q071 | 1,536 × 960 | 22 |
| [常规环视 11.5°](Front/Orbit/Standard/) | Q000–Q143 | 1,680 × 1,050 | 24 |
| [俯视环视 30°](Front/Orbit/High/) | Q000–Q071 | 1,536 × 960 | 22 |
| [本版车头](Front/FrontMotion/) | F000–F287 | 1,600 × 1,000 | 28 |
| [上版车头](Front/Before/) | F000–F287 | 1,600 × 1,000 | 28 |

两段车头镜头都以每秒 24 帧播放。第 0–119 帧从灯罩正上方转到斜前方，第 120–287 帧由车头正面转到近正侧。[本版轨迹](Front/FrontMotion/motion.json)和[上版轨迹](Front/Before/motion.json)相同，拍摄时没有移动灯具或改变风道形状。

[渲染记录](Front/progress.json)包含模型校验值、尺寸、帧数及短片信息。[校验清单](Front/SHA256SUMS)覆盖 864 张 PNG、两份轨迹和渲染记录。

## 上版暂停时的记录

下列 494 张已完成的 PNG 属于更改固定灯和前围之前的版本，仍保存在原来的路径。表中的「新车身」仅指当时的前盖版本。

| 内容 | 完成 | 接续位置 |
| --- | ---: | --- |
| [贴地 1°](Orbit/Low/) | 72 / 72 | 已完成 |
| [俯视 30°](Orbit/High/) | 72 / 72 | 已完成 |
| [常规 11.5°](Orbit/Standard/) | 45 / 144 | Q045 至 Q143 |
| [翻灯盖特写](Clips/Headlamps/) | 7 / 216 | L0007 至 L0215 |
| [前盖对照 · 旧车身](Clips/Foredeck/old/) | 264 / 264 | 已完成 |
| [前盖对照 · 新车身](Clips/Foredeck/new/) | 34 / 264 | 先补 F032，再接 F035 至 F263 |
| [整车短片](Clips/Orbit/) | 0 / 360 | 已保存机位数据，画面从 S0000 开始 |

[完整缺帧清单](progress.json)记录每组尚未生成的帧号。

下列旧参数中的路径以 F40 根目录为准。更早的工程备份已删除，这些参数仅供查阅。

- 常规环视使用 ORBIT=144、ELEVATION=11.5、W=1680、SPP=24、START=45、STOP=144 和 OUT=render/Orbit/Standard。
- 灯盖短片使用 N=216、W=1280、SPP=14、RESUME=1 和 OUT=render/Clips/Headlamps。
- 前盖对照只需继续 SIDE=new，使用 RESUME=1、W=928、SPP=10 和 OUT=render/Clips/Foredeck。不要指定 START，程序会补上中间缺少的 F032。合成时将 FRAMES 和 RESULT_DIR 指向同一目录。
- 整车短片使用 N=360、W=1600、SPP=24、FILM=1、RESUME=1 和 OUT=render/Clips/Orbit。

若修改了模型、光照或相机，应将新帧放在独立目录，避免与历史素材混用。
