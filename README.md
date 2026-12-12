# Lacuna

An empty skiff drifts beneath a Roman vault. Beyond it, six lions pour water from a clock that measures the movement of the heavens.

[**Watch Opus with sound · 77.3 MB**](https://github.com/Leonxlnx/lacuna-cistern/blob/main/film/Lacuna-Opus-GitHub.mp4?raw=true) · [Original film](#original-edition) · [Explore the scene](opus/README.md)

[![Lacuna · Opus. The full 40-second review plays in a silent loop.](film/Lacuna-Opus.webp)](https://github.com/Leonxlnx/lacuna-cistern/blob/main/film/Lacuna-Opus-GitHub.mp4?raw=true)

This silent loop shows all eight shots of **Opus**. Open the MP4 for the 1536 × 672 review at 24 fps with stereo sound. If GitHub downloads the file, open it in your video player.

Music from [“Memories Of Stone” by Scott Buckley](https://www.scottbuckley.com.au/library/memories-of-stone/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Full audio credits](audio/CREDITS.md)

## Opus edition

![The Opus fountain, lamps and loggias](docs/opus-377.jpg)

The [latest scene](opus/README.md) contains 15,837,320 modeled triangles. Its ten new sets include a clock with fourteen independently driven wheels, a submerged mosaic, a water garden, a pair of arcaded galleries and a decorated skiff. All eight cameras follow the same paths across the three editions. The Opus project, review film and 4K master are built in `out/`. The still above is a 1536 × 672 camera study.

## Original edition

[**Watch with sound · 9.6 MB**](https://github.com/Leonxlnx/lacuna-cistern/blob/main/film/Lacuna-GitHub.mp4?raw=true)  ·  [Original quality · 41 MB](https://github.com/Leonxlnx/lacuna-cistern/blob/main/film/Lacuna.mp4?raw=true)  ·  [Blender project](film/Lacuna.blend)

<details>
<summary>Watch the original 40-second silent loop</summary>

[![Lacuna, the complete 40-second original film in a silent loop](film/Lacuna.webp)](https://github.com/Leonxlnx/lacuna-cistern/blob/main/film/Lacuna-GitHub.mp4?raw=true)

</details>

The [screening copy](film/Lacuna.mp4) plays without Blender. Open [the editable scene](film/Lacuna.blend) in Blender 4.3 or later to explore. Press **Shift + Left Arrow** to return to the water gate and **Space** to play. Use **Numpad 0** to exit the camera and **Shift + `** to fly. The packed scene also contains the soundtrack. The source-only archive omits the screening files and packed scene.

## Cinema edition

The [Cinema scene](cinema/README.md) revisits all eight shots with a sunlit courtyard beyond the gate, a reworked skiff, aged metal and stone, animated fountain streams, refracted water and shadows cast through branches above the roof. Its 3,576,926 triangles and new materials render independently of the first cut. Eight 4K frames from Cinema provide a comparison with Opus, one from each shot. [Build the editable cinema scene](cinema/README.md#editable-blender-scene) to explore the new geometry and all 960 fountain poses in Blender.

## The draw

[50 settings](choice/worlds.txt) and a [single-draw script](choice/draw.py) were committed before selection. Python's `secrets.randbelow(50)` picked [entry 18](choice/result.json), “A vast underground reservoir with Roman arches and islands of light.” The result records the SHA-256 digest of the candidate list. Running `python3 choice/draw.py` again checks that digest and prints the recorded result.

## The set

The 56 × 88 metre reservoir is fictional. Its seven aisles and eleven bays stand on a grid of 96 columns. Eight oculi pierce the groin vaults. Light falls through them at a slope of 0.245 metres east and 0.155 metres north per metre of height. Z is up and the reservoir surface is zero.

| Generator | Detail | Triangles |
| --- | --- | ---: |
| [Colonnade](world/pillars.py) | Acanthus crowns, corner volutes, flutes and wet ferns | 1,127,944 |
| [Vaults](world/vaults.py) | 172 arches, radial courses, keystones and mosaic medallions | 1,079,792 |
| [Quays](world/shores.py) | Masonry, votive alcoves, staircases and the sun gate | 404,875 |
| [Fountain](world/fountain.py) | Lion masks, a graduated meridian, planets and counterweights | 303,406 |
| [Skiff](world/skiff.py) | Timber hull, oars, braided rope, compass and caged lantern | 128,196 |
| [Water garden](world/garden.py) | Curved lily pads, blossoms, dew and floating oil lamps | 165,081 |
| **Total** | **Source geometry before the water plane and particles** | **3,209,294** |

All meshes were written for this scene. The materials use coordinate-based noise, local colour and lighting. The film uses no downloaded 3D assets, stock imagery, or generated image plates.

![Bronze sun gate and its reflection](docs/gate.jpg)

## Camera and sound

| Time | Shot |
| --- | --- |
| 00–04 | Approach the gate at water level |
| 04–08 | Track between the columns toward the first pool of light |
| 08–12 | Drift past the skiff as timbers creak |
| 12–20 | Approach the six water jets and central sculpture |
| 20–26 | Orbit the clock as the inner cage and two planets turn |
| 26–30 | Rise above the bowl and its moving shadows |
| 30–33 | Look up through the crown of the vault |
| 33–40 | Retreat through the colonnade as the last notes decay |

'Memories Of Stone' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au

An excerpt of the recording is mixed with five CC0 field recordings. See [credits, modifications and licences](audio/CREDITS.md). Retain [the credit](audio/credit.txt) with the video and in any upload description. Running `audio/mix.sh` reconstructs the stereo master offline.

![Skiff passing through a shaft of daylight](docs/boat.jpg)

## Build

The reference machine used Debian 13 on x86-64, GCC 14 with OpenMP, Embree 4.3.3, FFmpeg 7.1 with libx264, Python 3.12 with NumPy and Pillow, and Blender 4.3.2. The renderer runs on the CPU. The model scripts use the Python standard library. On Debian the development packages include `build-essential`, `libembree-dev`, `python3-numpy`, `python3-pil` and `ffmpeg`. If the runtime is present without its headers on the reference distribution, `tools/headers` can extract the matching header package locally.

Run from the root of the checkout.

```sh
make -j2
python3 tools/verify.py geometry
tools/proof 377 1280 8 2
tools/render 1280 1 0 Lacuna
python3 tools/verify.py movie out/Lacuna.mp4
blender -b -t 2 -P tools/blender_scene.py
```

The [custom renderer](renderer/main.cpp) generates the film directly from the geometry in `out/`. The Blender importer reads the same triangle streams and clock drives and recreates the eight shots. Its Cycles lights, shaders, fog and water have a distinct appearance. Screen-space particles and optical effects are specific to the film renderer.

`tools/proof` accepts a zero-based frame number, width, samples per pixel and quality level. It writes one PNG under `out/`. `tools/contact` creates a sequence of reference images without fades. `tools/render` accepts width, samples, quality and output name. It checkpoints and verifies each of eight clips before combining them with the soundtrack. The width must be a multiple of 32.

* Level 0 uses temporal reprojection for fast motion previews, depth-aware blur, and deterministic shadow rays.
* Level 1 adds sampled occlusion, soft shadows and glossy reflections.
* Level 2 integrates the lens and moving camera directly, samples skylight visibility and traces diffuse interreflection.

The source triangle files, camera path and motion groups are deterministic. Different CPUs, compilers and sample counts can change individual pixels.

## 3840 × 1680 master

```sh
python3 tools/master.py --status
python3 -u tools/master.py
```

This is a long render. The queue first samples one frame from each shot for review. It then completes the intervening frames, generates `out/Lacuna-4K.mp4` and checks playback. Each exposure starts with twelve samples per pixel. The integrator adds pairs of new samples until the frame has consumed 360 CPU seconds in ray sampling. Across 960 frames this is at least 96 CPU hours, or at least 24 hours on the four rendering threads of the reference machine. Sampling time excludes sleeping and machine suspension. Encoding and quality checks are additional work. This is a render budget, separate from time spent on design and implementation.

Allow around 20 GB for frame storage. The queue saves lossless frames, SHA-256 checksums, timing and sample counts under `out/master/`. Re-running it checks the queue lock and resumes missing frames. Keep the same source revision while rendering. To render a changed scene, move the previous master cache and finished MP4 to a separate directory first.

## Inspect a release

In a checkout containing the film and editable scene, run these checks to reopen the project, check the eight camera cuts and packed audio, and decode the screening copy. The last command builds a proof sheet in `out/Shots.png` and measures the encoded soundtrack.

```sh
blender -b film/Lacuna.blend --python-exit-code 1 -t 2 -P tools/check_blend.py
python3 tools/verify.py movie film/Lacuna.mp4
tools/review film/Lacuna.mp4
```

Files in `film/` are delivery copies. All rebuilds write to `out/`, leaving those copies untouched.
