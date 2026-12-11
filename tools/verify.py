#!/usr/bin/env python3
"""Check Lacuna geometry, decoded frame blocks, film or stills. See --help."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess as sp
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
FPS, FRAMES = 24, 960
# Matches world.geo.pack and renderer/world.h.
FACE = np.dtype([("p", "<f4", (3, 3)), ("n", "<f4", (3, 3)),
                 ("kind", "u1"), ("color", "u1", 3)])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def geometry():
    sys.path.insert(0, str(ROOT))
    from world.geo import kinds
    names = re.search(r"^PARTS\s*[:?]?=\s*(.+)", (ROOT / "Makefile").read_text(), re.M)
    require(names, "missing Makefile PARTS list")
    total = 0
    for part in names[1].split():
        path = OUT / f"{part}.tri"
        require((ROOT / "world" / f"{part}.py").is_file(), f"{part}: missing generator")
        size = path.stat().st_size
        require(size > 0 and size % FACE.itemsize == 0, f"{part}: empty or truncated")
        faces = np.memmap(path, dtype=FACE, mode="r")
        degenerate = 0
        for start in range(0, len(faces), 100_000):
            batch = faces[start:start+100_000]
            pos, normals = batch["p"], batch["n"]
            require(np.isfinite(pos).all(), f"{part}: invalid position")
            require(np.allclose((normals**2).sum(axis=2), 1, atol=.001), f"{part}: invalid normal")
            require(batch["kind"].max() < len(kinds), f"{part}: unknown surface")
            cross = np.cross(pos[:, 1]-pos[:, 0], pos[:, 2]-pos[:, 0])
            degenerate += np.count_nonzero(~cross.any(axis=1))
        require(not degenerate, f"{part}: {degenerate} zero-area triangles")
        if part == "fountain":
            drives = np.loadtxt(path.with_suffix(".drive"), ndmin=2)
            require(drives.shape == (3, 6) and np.isfinite(drives).all(), "invalid drive records")
            for lo, hi, x, y, z, speed in drives:
                require(lo.is_integer() and hi.is_integer() and
                        0 <= drives[0, 0] <= lo < hi <= drives[0, 1] <= len(faces),
                        "invalid drive range")
                require(np.isclose(x*x+y*y+z*z, 1) and speed != 0, "invalid orbital motion")
        lights = path.with_suffix(".lights").read_text().splitlines()
        for line in lights:
            v = np.array(line.split(), dtype=float)
            require(len(v) == 8 and np.isfinite(v).all() and min(v[-2:]) > 0,
                    f"{part}: invalid light {line}")
        print(f"{part:12} {len(faces):>10,} faces  {len(lights):>3} lights")
        total += len(faces)
    print(f"{total:,} triangles")


def probe(path):
    return json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_format",
                                      "-show_streams", "-of", "json", path]))


def soundtrack(path, info):
    sources = re.findall(r"-i (clips/\S+\.mp3)", (ROOT / "audio/mix.sh").read_text())
    require(sources, "missing input recordings in audio/mix.sh")
    for source in sources:
        require((ROOT / "audio" / source).stat().st_size, f"empty recording {source}")
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    require(audio is not None, "missing soundtrack")
    require(abs(float(audio["duration"]) - 40) <= .025, "wrong soundtrack duration")
    require(audio["channels"] == 2, "expected stereo")
    comment = info["format"].get("tags", {}).get("comment", "")
    credit = (ROOT / "audio/credit.txt").read_text().strip()
    require("Scott Buckley" in credit and " ".join(credit.split()) in " ".join(comment.split()),
            "missing music attribution in container comment")
    pcm = sp.check_output(["ffmpeg", "-v", "error", "-xerror", "-i", path, "-map", "0:a:0",
                           "-ar", "12000", "-f", "f32le", "-"])
    channels = np.frombuffer(pcm, "<f4").reshape(-1, 2)
    require(abs(len(channels)/12000 - 40) <= .05, "truncated audio")
    require((np.abs(channels).max(axis=0) > .001).all(), "silent audio channel")
    print(f'{audio["codec_name"]} stereo, {audio["sample_rate"]} Hz, credit present')


def frames(path, first, count, still=False):
    # A small area-filtered luminance image catches gross failures without
    # mistaking film grain and fine highlights for motion or clipping.
    cmd = ["ffmpeg", "-v", "error", "-xerror", "-i", path, "-map", "0:v:0",
           "-vf", "scale=160:70:flags=area:out_range=full", "-fps_mode", "passthrough",
           "-pix_fmt", "gray", "-f", "rawvideo", "-"]
    raw = sp.check_output(cmd)
    require(len(raw) == count*160*70, f"{path}: decoded {len(raw)/(160*70):g} of {count} frames")
    images = np.frombuffer(raw, "u1").reshape(count, -1)
    frozen = 0
    for i, image in enumerate(images):
        number = first + i
        if not still and (number < 20 or number >= 924):
            continue  # The planned fade at each end.
        require(image.std() > 5 and image.mean() > 10, f"{path}: dark or flat frame {number}")
        require(np.mean(image >= 250) < .40 and np.mean(image <= 4) < .80,
                f"{path}: severe clipping at frame {number}")
        if i:
            delta = np.abs(image.astype(np.int16)-images[i-1]).mean()
            frozen = frozen + 1 if delta < .18 else 0
            require(frozen < 5, f"{path}: frozen frames {number-frozen}–{number}")
    print(f"{path}: {count} frame(s) checked")


def video(path, first, count, final):
    require(0 <= first < first + count <= FRAMES, "block is outside the film")
    info = probe(path)
    stream = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    require(stream is not None, "missing video stream")
    require(Fraction(stream["avg_frame_rate"]) == FPS, "wrong frame rate")
    if final:
        for record in (stream, info["format"]):
            require(abs(float(record["duration"]) - 40) <= .001, "wrong film duration")
        soundtrack(path, info)
    print(f'{stream["width"]}x{stream["height"]} at {FPS} fps')
    frames(path, first, count)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="action", required=True)
    modes.add_parser("geometry", help="check the generated meshes and lights")
    modes.add_parser("still", help="inspect non-faded images").add_argument("files", nargs="+", type=Path)
    modes.add_parser("movie", help="check a finished MP4 including sound").add_argument("file", type=Path)
    block = modes.add_parser("block", help="inspect a film segment before audio muxing")
    block.add_argument("file", type=Path)
    block.add_argument("first", type=int, help="first frame, numbered from zero")
    block.add_argument("count", type=int)
    args = parser.parse_args()
    if args.action == "geometry":
        geometry()
    elif args.action == "still":
        for path in args.files:
            frames(path, 0, 1, still=True)
    elif args.action == "movie":
        video(args.file, 0, FRAMES, True)
    else:
        video(args.file, args.first, args.count, False)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, sp.CalledProcessError) as error:
        sys.exit(f"Verification failed: {error}")
