# F40 / Nordschleife

**English** · [简体中文](README.zh-CN.md)

A 30-second Ferrari F40 film built in **Blender Cycles and Python**. A single driving timeline moves the car, turns the front wheels, cues the driver's shifts and shapes the engine sound across 13 camera shots.

[![F40 on the concrete banking of the Karussell](output/Views/Track/03-Banking.png)](output/F40_Nordschleife.mp4)

[Download the film · 229 MB](output/F40_Nordschleife.mp4) · [See all 13 shots](output/Checks/CameraRoll.jpg) · [Compare paint and road surfaces](output/Checks/Materials.jpg) · [Credits](SOURCES.md)

**1920 × 1080 · 30 fps · 900 frames · 48 kHz stereo**

## Start here

Install Git LFS before cloning. From an existing checkout, just run `git lfs pull`.

```bash
git lfs install
git clone https://github.com/Kylineason-Liu/F40.git
cd F40
git lfs pull
```

| Goal | Open locally |
| --- | --- |
| Watch the cut or step through a turn | Open [output/index.html](output/index.html) in a browser. Use ← / → to step one frame and compare the front wheel angles with the steering wheel. |
| Edit a shot | Open [assets/F40_Nordschleife.blend](assets/F40_Nordschleife.blend). The scene has packed textures, four audio tracks and camera cuts. Press F12 for a frame. |
| Inspect the car | Open [assets/F40_Stradale.blend](assets/F40_Stradale.blend) for the studio model or [the comparison viewer](output/Checks/index.html) for 108 angles and real-car references. |

The HTML links show source on GitHub. Open the files from your checkout to use the controls. If Blender reports an invalid file, check that the film project is about **458 MB**. A small text file is an LFS pointer.

## How the film works

The edit joins four stretches of the Nürburgring Nordschleife, from the Karussell to the approach to Bellof. Each stretch starts with its own speed and position. The driving data is generated for this animation.

| Directory | Contents and entry points |
| --- | --- |
| [assets/](assets/) | The original [Skydive model](assets/Source/F40_Refined.blend), studio car, animation-ready `Car.blend`, track survey, vegetation, textures, audio and packed film. |
| [build/](build/) | Python for vehicle geometry, driving, scene assembly, rendering and finishing. Blender runs the 3D scripts. System Python handles motion data, sound and encoding. |
| [render/](render/) | Render logs and local frame sequences. Git excludes the full PNG sequence. |
| [output/](output/) | Finished MP4, offline player, [stills](output/Views/Track/) and [checks](output/Checks/). The optional ProRes master is excluded from Git. |

**To change the film, start at the stage that owns the change.**

1. **Car and track.** [Vehicle/build.py](build/Vehicle/build.py) rebuilds the detailed car. [prepare_car.py](build/prepare_car.py) groups its parts for animation. [roads.py](build/roads.py) reads geometry derived from German elevation data, orthophotos and OpenStreetMap.
2. **Driving and cameras.** [drive.py](build/drive.py) plans the line. [motion.py](build/motion.py) samples steering, suspension and gear changes at 120 Hz into `assets/Run.npz`. [film.py](build/film.py) assembles the scene and runs [cuts.py](build/cuts.py) to write `assets/Lenses.npy` and set the [shot boundaries](output/Checks/Shots.csv).
3. **Sound and picture.** [soundtrack.py](build/soundtrack.py) uses both data files to mix F40 recordings, synthesized road and gearbox sounds, and Jason Shaw’s *Hi Fi Brutality*. [render_film.py](build/render_film.py) renders PNGs. [finish.py](build/finish.py) applies the [colour transform](build/negative.py), lens effects, grain and fade, then adds `assets/Audio/Mix.wav`.

## Render the packed scene

Run the following Bash commands from the repository root in one terminal. Tested with Blender 5.3.1 on macOS. The preview needs only Blender. For MP4 export, install Python 3 with NumPy and put FFmpeg with libx264, AAC and FFprobe on your PATH.

**Try one frame.** This CPU preview writes `render/Nordschleife/preview/NS_0138.png`. Change `BLENDER` if installed elsewhere.

```bash
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
DEVICE=CPU OUT="$PWD/render/Nordschleife/preview" FRAMES=138 W=640 SPP=4 \
  "$BLENDER" -b -Y assets/F40_Nordschleife.blend --python-exit-code 1 -P build/render_film.py
```

**Render the full cut to `output/rebuilt.mp4`.** Allow about 20 GB for intermediate files. On this M4 Pro the render took roughly ten hours. The command uses Apple Metal by default. On a machine without Metal, run `export DEVICE=CPU` first.

```bash
export OUT="$PWD/render/Nordschleife/take-01"
W=2368 SPP=96 DEPTH=16 SENSITIVITY=.019 MINSAMPLE=22 \
  "$BLENDER" -b -Y -t 6 assets/F40_Nordschleife.blend --python-exit-code 1 -P build/render_film.py \
  && python3 build/finish.py "$OUT" output/rebuilt.mp4
```

The renderer skips completed frames. Reuse `OUT` to resume, or change it after editing the scene. For a partial render, add `START=348 END=399` before `W=2368` to isolate the gear change and omit the final `&& python3 …` line and its preceding backslash. Encoding requires all 900 frames. If you edit the sound in Blender, export a new `assets/Audio/Mix.wav` before encoding.

<details>
<summary>Rebuild from source or export a ProRes master</summary>

Use a separate working copy. These commands overwrite generated assets, camera data and audio. Install SciPy alongside NumPy. The first scene pass supplies camera positions for the mix. The second packs the resulting tracks into `assets/Rebuilt_Film.blend`.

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

To render your new scene, use `assets/Rebuilt_Film.blend` in the render command and choose a fresh `OUT`. To export a 10-bit ProRes 422 HQ master from a complete sequence, use an FFmpeg build with `prores_ks`.

```bash
python3 build/finish.py "$OUT" output/rebuilt.mov
```

</details>

## Sources and reuse

Read [SOURCES.md](SOURCES.md) for terrain, Poly Haven assets, photography, audio and attribution. The F40 recording’s original licence still needs independent verification before public release. Reference photos in `output/Checks/Study/` are for comparison only. Check permission before redistributing them.
