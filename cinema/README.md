# Lacuna • Cinema edition

The eight shots use the original camera paths and sound edit. The second version follows the same journey through a more weathered cistern. It has its own film renderer, geometry extensions, and frame store. The editable Blender file and 1280 × 560 screening copy in `film/` depict the first cut.

## What to look for

* **Gate** — The light panel behind the bronze leaves is removed in memory. An [open courtyard](court.py) with limestone stairs, Tuscan arcades, olive branches and a cypress comes into view through the scrollwork as the camera moves.
* **Skiff** — [Fairing the rails and the prow](skiff.py) gives the carved silhouette a continuous curve. The lantern has a pierced crown. A twisted rope rests on the afterdeck. The [timber shader](timber.h) follows the planks and moves with the skiff. The focus pulls toward the prow during the pass.
* **Fountain** — Each jet has a turbulent core and two filaments, plus fifteen individually animated drops. The jet narrows as it accelerates. The [motion model](flow.h) evaluates the clock, streams and basin at the ends of the shutter interval. The renderer samples positions and water normals across that interval.
* **Clock** — The [metal finish](foundry.h) combines reflected geometry, directional roughness variation, pits, tarnish and wear. Each hit retrieves its rest coordinates so the marks follow each rotating ring. Daylight enters through eight openings. The [scattering calculation](atmosphere.h) tests whether the actual geometry blocks the sun.
* **Pool** — Long gravity waves displace the waterline. Shorter capillary waves, wakes and impact rings disturb the reflections. Fresnel weighting splits light between the reflection and the [submerged scene](reservoir.h).
* **Vault** — Two large fig boughs and a smaller branch extend above the central opening. Each [folded leaf](canopy.py) can intercept sunlight. The [mineral finish](mineral.h) adds worn patches, salt crust, fissures and a damp waterline. [Edge normals](fillet.h) round small highlights on existing masonry without shifting the silhouette.

This is a custom ray tracer. Surface erosion and most small bevels are represented in the shading normals. The water uses analytic motion and approximate scattering. The droplets, shafts and illumination combine geometry and sampled lighting with art-directed approximations. The per-pixel [variance filter](integration.h) uses the sampled radiance, depth and normals to control noise. It uses no learned model, downloaded image or prebuilt mesh.

## Rebuild

Use the [original build prerequisites](../README.md#build) from the project root. `make scene` prepares the common meshes on a fresh checkout. The extra generators write to `out/cinema/`.

```sh
make -j2 scene
make -f cinema/build.mk -j2 cinema
python3 tools/verify.py geometry
python3 cinema/check.py
```

The film renderer sees **3,576,926 triangles**. The first version has 3,209,294. The new skiff replaces 128,196 triangles with 326,442. The background panel loses 12 triangles. The courtyard and canopy add 112,086 and 57,312.

For a short test, render a single frame. Frame numbers are zero-based. The first number after the dimensions specifies the sample count. The end frame is exclusive.

```sh
out/cinema/lacuna 1280 560 12 377 378 1 2 | \
  ffmpeg -y -v error -f rawvideo -s 1280x560 -pix_fmt rgb24 -i - \
  -frames:v 1 out/cinema/test.png
python3 tools/verify.py still out/cinema/test.png
```

## Editable Blender scene

After building the common and cinema geometry, run the following command with Blender 4.3.2 and the same compiler and Embree headers used by the film renderer.

```sh
tools/build-cinema-blend
```

Open `out/Lacuna-Cinema.blend`. The project opens on the fountain reveal. Press **Shift + Left Arrow** to return to the opening shot and **Space** to play. The timeline runs from 1 to 960, so Blender frame 378 shows the film's frame 377. Use **Numpad 0** to leave the camera view.

Collection 07 holds the courtyard and canopy. Collection 08 holds the jets, droplets and basin. Select the fountain water to edit its absolute shape keys. The reservoir plane has a Geometry Nodes modifier for the five long waves. The eight cameras include the revised focus pull toward the skiff and the shortened focus distance for the armillary. The lantern is parented to the animated boat.

The [flow exporter](../tools/export_flow.cpp) evaluates the same water geometry as the film at the opening of each exposure. It checks welded vertices for separation and rejects collapsed triangles. The [scene builder](../tools/cinema_scene.py) packs those poses and the soundtrack into a single file. Keep `out/editing/flow.bin` for the [verification script](../tools/check_cinema.py) during the rebuild. The Blender file itself can move independently.

Cycles uses [editable node materials](../tools/cinema_surfaces.py). Its surface detail, mist, short waves, spray and color response differ from the custom film renderer. Water deformation blur is disabled on the jet object so recycled droplets cannot streak across the frame. The first Blender project in `film/` is unchanged.

## Delivery

```sh
python3 cinema/master.py --status
python3 -u cinema/master.py --proofs
python3 -u cinema/master.py
python3 tools/verify.py movie out/Lacuna-Cinema-4K.mp4
python3 tools/compare.py
```

The first eight frames sampled are one full-quality exposure per setup. They become part of the final 960 frames. Production integrates at least 24 rays per pixel, or 32 during the clock orbit, then adds batches until at least 420 CPU seconds of sampling have been spent on that frame. Scene loading, writing, grading, encoding and suspension are excluded. The minimum across all frames is 112 CPU hours, equivalent to at least 28 hours of four-thread sampling on the reference computer. This is a minimum budget. The status command reads actual completed frame records. Wall times from simultaneous work on the two versions overlap.

The queue writes lossless PNGs, timing records, SHA-256 checksums, and a frozen executable under `out/cinema/master/`. Re-running resumes the same edition. It checks the input files, geometry and binary against the manifest. Use an independent checkout and cache to change a scene during production. On a machine already producing the first version, `tools/next-cut` links the release of that queue's lock to production of the remaining new frames. No timer is involved. Both queues can recover independently if interrupted.

The final encode is a 40-second, 3840 × 1680, 24 fps H.264 file with a stereo AAC mix. The offline viewer `out/Lacuna-comparison.html` compares the same frame and framing between the two editions. It labels temporary shots during production and uses native 4K sources for both sides once available. The comparison pages use reduced JPEGs.

'Memories Of Stone' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au

The excerpt is mixed with five CC0 recordings. See the [complete recording and licence details](../audio/CREDITS.md).
