# Lacuna • Opus

The camera enters at water level, runs along a skiff and finds an astronomical fountain. In the overhead view a star unfolds beneath the rippling water. Looking up, a second star encircles the opening in the vault.

![Light behind the bronze water gate](../docs/opus-61.jpg)

## Ten new sets

The geometry audit counts the triangles submitted to Embree once. It excludes the implicit reservoir, shader detail, particles, animation steps and ray samples. The Cinema edition contributes 3,576,926 faces. The ten new sets add 12,260,394, bringing the total to **15,837,320**. That is 4.428 times the previous mesh count. Perceived detail depends on the shot, focus and lighting.

| Source | In the film | Triangles |
| --- | --- | ---: |
| [Portico](portico.py) | Radiating fanlight, dolphin panels, stone steps and bronze offerings | 1,198,432 |
| [Water garden](lilies.py) | Flowering arrowheads, lotus beds and curled leaves | 1,826,794 |
| [Survey gear](skiff_relics.py) | Woven rug, charts, sighting circle, carved bow | 854,700 |
| [Piers](lapidary.py) | Damaged stone moldings, gilded collars and garlands | 2,307,674 |
| [Gallery](loggia.py) | Ten bridge bays, balustrades, crimson standards and lamps | 983,496 |
| [Chandeliers](lamps.py) | Suspended bronze oil lamps on interlocking chains | 574,384 |
| [Fountain](tazza.py) | Carved dolphin volutes, a scalloped shell and mosaic steps | 813,820 |
| [Armillary](celestial.py) | Gear trains, enameled calendar, scales, claw settings and wheels | 1,010,472 |
| [Basin](piscina.py) | Glass tiles, limestone rosette, twisted border and scattered coins | 271,910 |
| [Ceiling](vaultmosaic.py) | Tessellated halos, ribs and painted coffers around the openings | 2,418,712 |

The clock has two gear trains. Every pinion has a pivot, axis and angular speed within the moving carrier. The film evaluates positions at both shutter endpoints. The Blender rig uses the same pivots and signed speeds. The wheels follow prescribed motion. Their movement does not simulate mass, friction or hydraulic power.

![Close view of the gear train and celestial dial](../docs/opus-526.jpg)

The [renderer](shading.h) refracts the camera ray at the bowl surface and intersects the floor, coins or wall below it. A five-wave model approximates how moving water concentrates sunlight. Occlusion, reflected geometry, lens position, shutter time and indirect illumination are sampled during rendering. The warm light comes from 54 new local sources in addition to the lights inherited from the preceding edition. The stills on this page use eight samples per pixel.

## Rebuild on a fresh checkout

Follow the [toolchain instructions](../README.md#build). All commands here start at the project root. The music and field recordings are listed in [the credits](../audio/CREDITS.md). The source distribution includes the stereo mix and generator code. Every mesh comes from the source in this repository.

```sh
make -j2 scene
make -f opus/build.mk -j2 opus
python3 tools/verify.py geometry
python3 opus/check.py
```

For a quick study, run `WIDTH=1536 SAMPLES=8 TAG=proof opus/proof 377 526`. Without frame numbers, the command renders one view for each of the eight shots. The studies are under `out/opus/`. All renderer frame numbers start at zero. Blender starts at one.


### Close studies

After the scene build, run `tools/inlay` for four 864 × 504 stills of the gear train, rug, fountain supports and vault. Each pixel is traced directly through the film lens at 24 samples per pixel on a 6144 × 2688 camera grid. The tool computes only the four windows. The first three studies use the moving film camera and its lens settings. For the mosaic, the camera is locked to the start of the exposure, with a smaller aperture and a 28 percent increase in exposure to reveal the colored stone. Run `tools/inlay rosette` to recreate that view alone. They omit particle overlays, grain and lens diffusion so the underlying surfaces can be inspected.

Run `python3 opus/compare.py` after the studies to include the four lossless images under the shot comparison. The viewer works offline. Use the edition controls to compare the same detail, click **2×** or **4×** to enlarge the displayed image, and drag to pan. Magnifying a study in the viewer does not add samples.

### Edit the scene

Run `opus/build-edit`. This builds the Cinema base scene if absent, imports the additional sets, packs the project and reopens it for a rig check. The output is `out/Lacuna-Opus.blend`. The Cycles materials and lighting give an editable interpretation of the custom renderer. The exact film comes from the renderer in this repository.

* Press **Numpad 0** to leave camera view. Use **Shift + Left Arrow** to rewind and **Space** to play. The file opens at frame 378.
* Hide collections 09–13 individually to reduce the live viewport load. The moving pinions are in 10 and the skiff fittings in 13.
* Look down through the rosette at frame 675 and up through the tiled roof at 745. The baked fountain contains 960 editable poses. Sound is packed in the sequencer.

### Render the film

```sh
python3 -u opus/master.py --proofs
opus/review
python3 -u opus/master.py
python3 tools/verify.py movie out/Lacuna-Opus-4K.mp4
```

The first command establishes a manifest, renders one native frame per shot, checks the images and makes a ZIP of the eight PNGs. When Cinema proofs are available, `python3 opus/compare.py` pairs the same frames in a standalone HTML viewer. The optional review is 1536 × 672 with eight samples per pixel, encoded in eight resumable shots. It uses all 960 camera positions and the stereo mix.

The final command sequence reuses the native proofs in a 3840 × 1680, 24 fps, 40-second master. The minimum exposure is 24 samples per pixel, rising to 32 on the clock orbit. If the sampling work has consumed less than 420 CPU seconds at this point, the integrator adds pairs of new samples until it reaches that budget. Across 960 frames this requires at least 112 CPU hours, equivalent to at least 28 hours on four rendering threads. Elapsed time varies with the shot and machine load.

Run `python3 opus/master.py --status` for current progress. The production files are under `out/opus/master/`. Each exposure has a checksum and a timing record. Leave source and geometry fixed for the duration of the job. Run `python3 -m opus.audit --deep` to validate all recorded native image checksums. The report distinguishes CPU time, per-cut frame times and the approximate union of concurrent frame jobs. This last number includes preparation and PNG writes. It excludes previews, retries and final encoding.

The shared workspace sequences the original master and this edition. `opus/first-look` makes the eight native proofs and the review cut. `opus/next-cut` releases the remaining Opus frames once the original film and first look have finished. The Cinema edition remains available as eight native proofs, source and an editable project.
