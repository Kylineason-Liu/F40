# F40 / Nordschleife

[English](README.md) · **简体中文**

这是一部用 **Blender Cycles 和 Python** 制作的 30 秒法拉利 F40 北环短片。13 个镜头共用一套驾驶数据，车身运动、前轮转向、驾驶员换挡和发动机声都跟着同一条时间线变化。

[![F40 驶入 Karussell 的混凝土斜坡弯](output/Views/Track/03-Banking.png)](output/F40_Nordschleife.mp4)

[下载正片 · 229 MB](output/F40_Nordschleife.mp4) · [13 个镜头总览](output/Checks/CameraRoll.jpg) · [车漆和路面材质对照](output/Checks/Materials.jpg) · [素材与署名](SOURCES.zh-CN.md)

**1920 × 1080 · 30 fps · 900 帧 · 48 kHz 立体声**

## 从哪里开始

克隆前先安装 Git LFS。如果已经克隆，在仓库根目录运行 `git lfs pull` 即可。

```bash
git lfs install
git clone https://github.com/Kylineason-Liu/F40.git
cd F40
git lfs pull
```

| 想做什么 | 在本地打开 |
| --- | --- |
| 看正片或逐帧分析过弯 | 用浏览器打开 [output/index.html](output/index.html)。按 ← / → 逐帧查看左右前轮和方向盘的转角。 |
| 修改镜头 | 打开 [assets/F40_Nordschleife.blend](assets/F40_Nordschleife.blend)。场景已打包贴图和四条音轨，时间轴上已设置机位切换。按 F12 渲染当前帧。 |
| 研究车模 | 打开 [assets/F40_Stradale.blend](assets/F40_Stradale.blend) 查看棚拍模型，或在[实车对照页](output/Checks/index.html)切换 108 个观察角度。 |

在 GitHub 点击 HTML 链接会看到源码，交互功能需要在本地浏览器里使用。如果 Blender 提示文件无效，先检查动画工程大小是否约为 **458 MB**。只有几行文字的文件通常是 LFS 指针。

## 制作流程

短片剪辑了纽伯格林北环的四段赛道，从 Karussell 斜坡弯到通往 Bellof 的上坡。各路段分别设定起始位置和速度，播放器里的驾驶数据由动画程序生成。

| 目录 | 内容与入口 |
| --- | --- |
| [assets/](assets/) | [Skydive 原始车模](assets/Source/F40_Refined.blend)、棚拍模型、用于动画的 `Car.blend`、赛道测绘数据、植被、贴图、音频和完整动画工程。 |
| [build/](build/) | 建模、驾驶、场景组装、渲染和后期脚本。三维操作由 Blender 执行，运动数据、声音和视频编码由系统 Python 处理。 |
| [render/](render/) | 渲染日志和本地生成的中间帧。完整 PNG 序列未提交到 Git。 |
| [output/](output/) | 正片 MP4、离线播放器、[镜头静帧](output/Views/Track/)和[检查资料](output/Checks/)。可选的 ProRes 母版未提交到 Git。 |

**修改项目时，可以按下面三个阶段定位代码。**

1. **车和赛道。** [Vehicle/build.py](build/Vehicle/build.py) 重建精细车模，[prepare_car.py](build/prepare_car.py) 把零件组合成可单独运动的部件。[roads.py](build/roads.py) 读取由德国地形高程、正射航片和 OpenStreetMap 路网加工得到的赛道数据。
2. **驾驶与机位。** [drive.py](build/drive.py) 规划行车线，[motion.py](build/motion.py) 以 120 Hz 计算转向、悬架和换挡动作，写入 `assets/Run.npz`。[film.py](build/film.py) 组装场景，调用 [cuts.py](build/cuts.py) 生成 `assets/Lenses.npy` 并设置[镜头切换时间](output/Checks/Shots.csv)。
3. **声音与画面。** [soundtrack.py](build/soundtrack.py) 依据驾驶和机位数据混合 F40 实车录音、合成路噪、换挡声和 Jason Shaw 的摇滚乐 *Hi Fi Brutality*。[render_film.py](build/render_film.py) 逐帧渲染 PNG，[finish.py](build/finish.py) 负责[调色](build/negative.py)、镜头效果、颗粒和片尾淡出，再合入 `assets/Audio/Mix.wav`。

## 从现成工程渲染

在仓库根目录用同一个 Bash 终端执行下列命令。测试环境是 macOS 和 Blender 5.3.1。试渲一帧只需 Blender。导出 MP4 还需要 Python 3、NumPy，以及能在终端调用的 FFmpeg（含 libx264 和 AAC）与 FFprobe。

**先试一帧。** 这条命令用 CPU 生成 `render/Nordschleife/preview/NS_0138.png`。如果 Blender 装在其他位置，修改 `BLENDER` 即可。

```bash
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
DEVICE=CPU OUT="$PWD/render/Nordschleife/preview" FRAMES=138 W=640 SPP=4 \
  "$BLENDER" -b -Y assets/F40_Nordschleife.blend --python-exit-code 1 -P build/render_film.py
```

**渲染整片到 `output/rebuilt.mp4`。** 为中间帧预留约 20 GB 空间。本片在 M4 Pro 上渲染约 10 小时。脚本默认使用 Apple Metal，没有 Metal 的电脑可先运行 `export DEVICE=CPU`。

```bash
export OUT="$PWD/render/Nordschleife/take-01"
W=2368 SPP=96 DEPTH=16 SENSITIVITY=.019 MINSAMPLE=22 \
  "$BLENDER" -b -Y -t 6 assets/F40_Nordschleife.blend --python-exit-code 1 -P build/render_film.py \
  && python3 build/finish.py "$OUT" output/rebuilt.mp4
```

渲染器会跳过已完成的帧。断点续渲时沿用 `OUT`，修改场景后换一个新目录。只检查换挡镜头时，可在 `W=2368` 前加 `START=348 END=399`，并省略最后的 `&& python3 …` 行和上一行末尾的反斜杠。合成整片需要全部 900 帧。若修改了 Blender 内的音轨，编码前还需重新导出 `assets/Audio/Mix.wav`。

<details>
<summary>从源模型重建场景，或导出 ProRes 母版</summary>

建议在独立副本中运行，下面的步骤会覆盖已生成的素材、机位数据和音轨。除 NumPy 外还需要 SciPy。第一次组装场景用于生成混音所需的机位数据，第二次将新音轨打包到 `assets/Rebuilt_Film.blend`。

```bash
SAVE="$PWD/assets/Rebuilt.blend" \
  "$BLENDER" -b -Y assets/Source/F40_Refined.blend --python-exit-code 1 -P build/Vehicle/build.py
"$BLENDER" -b -Y assets/Rebuilt.blend --python-exit-code 1 -P build/prepare_car.py
python3 build/drive.py
python3 build/motion.py
SOUND=0 OUTFILE="$PWD/assets/Silent.blend" \
  "$BLENDER" -b -Y assets/Car.blend --python-exit-code 1 -P build/film.py
python3 build/soundtrack.py
AT=138 PACK=1 MAXSPP=96 SENSITIVITY=.019 MINSAMPLE=22 OUTFILE="$PWD/assets/Rebuilt_Film.blend" \
  "$BLENDER" -b -Y assets/Car.blend --python-exit-code 1 -P build/film.py
```

渲染新场景时，将上面渲染命令里的工程换为 `assets/Rebuilt_Film.blend`，并指定新的 `OUT`。如果已有完整帧序列，可以用支持 `prores_ks` 的 FFmpeg 导出 10 位 ProRes 422 HQ 母版。

```bash
python3 build/finish.py "$OUT" output/rebuilt.mov
```

</details>

## 素材与使用

地形、Poly Haven 素材、摄影和音频的来源及署名要求见 [SOURCES.md](SOURCES.zh-CN.md)。公开发行前仍需独立核实 F40 录音的原始授权。`output/Checks/Study/` 中的实车照片仅供比对，再分发前请确认许可。
