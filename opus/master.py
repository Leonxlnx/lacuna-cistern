#!/usr/bin/env python3
"""Sample the Opus edition with its own immutable engine and frame cache."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
# The queue utilities are imported into this process only. The first
# edition's files, binary, render log and lock remain completely independent.
from tools import master as queue
from opus.build import PARTS

CACHE = Path("out/opus/master")
queue.CACHE = CACHE
queue.LOG = CACHE / "render.log"
queue.FINAL = Path("out/Lacuna-Opus-4K.mp4")
queue.BUDGET = 420
PROOFS = (377, 228, 526, 61, 744, 674, 128, 861)


def digest(paths):
    result = hashlib.sha256()
    for path in sorted(paths):
        result.update(str(path).encode() + b"\0")
        with path.open("rb") as file:
            result.update(hashlib.file_digest(file, "sha256").digest())
    return result.hexdigest()


def sources():
    base = Path("cinema")
    opus = Path("opus")
    return [*opus.glob("*.h"), *opus.glob("*.cpp"), opus / "build.mk", opus / "build.py",
            opus / "master.py", opus / "check.py", *(opus / (p + ".py") for p in PARTS),
            *base.glob("*.h"), *base.glob("*.cpp"), *base.glob("*.py"),
            *base.glob("*.mk"), *Path("world").glob("*.py"), Path("renderer/math.h"),
            Path("tools/master.py"), Path("audio/mix.wav"), Path("audio/credit.txt")]


def inputs():
    files = [Path("out/fountain.drive"), Path("out/opus/celestial.gears")]
    for name in PARTS:
        files.extend(Path(f"out/opus/{name}.{ext}") for ext in ("tri", "lights"))
    for name in ("pillars", "vaults", "shores", "garden", "fountain",
                 "cinema/canopy", "cinema/court", "cinema/skiff"):
        files.extend(Path(f"out/{name}.{ext}") for ext in ("tri", "lights"))
    return files


def prepare():
    record = CACHE / "manifest.json"
    engine = CACHE / "engine"
    code = digest(sources())
    if record.is_file():
        prior = json.loads(record.read_text())
        if (code != prior["sources"] or digest(inputs()) != prior["geometry"]
                or digest([engine]) != prior["engine"]):
            raise RuntimeError("Opus edition changed. Preserve this cache before rendering a new version.")
        return
    if any(CACHE.glob("frame-*.json")):
        raise RuntimeError("Missing manifest for existing frame cache.")
    sp.run(["make", "-f", "opus/build.mk", "-j2", "opus"], check=True)
    sp.run([sys.executable, "opus/check.py"], check=True)
    shutil.copy2("out/opus/lacuna", engine)
    queue.save(record, dict(sources=code, geometry=digest(inputs()), engine=digest([engine])))


def main():
    for key in ("OPUS_STUDY", "OPUS_FRAMES", "NO_FADE", "PARTIAL_SCENE"):
        os.environ.pop(key, None)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proofs", action="store_true", help="sample one full-quality frame per shot")
    parser.add_argument("--status", action="store_true")
    args = parser.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    with (CACHE / "queue.lock").open("a") as lock:
        active = False
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            active = True
        if active or args.status:
            print("Opus queue is active." if active else "Opus queue is idle.")
            stats = queue.status()
            stats["proofs_complete"] = all(queue.filename(i).exists() and
                queue.filename(i).with_suffix(".json").exists() for i in PROOFS)
            print(json.dumps(stats, indent=2))
            return
        if queue.FINAL.exists():
            sp.run([sys.executable, "tools/verify.py", "movie", queue.FINAL], check=True)
            return
        prepare()
        for i in PROOFS:
            queue.render(i)
        sp.run([sys.executable, "tools/verify.py", "still",
                *(queue.filename(i) for i in PROOFS)], check=True)
        sp.run([sys.executable, "opus/compare.py"], check=True)
        if args.proofs:
            print(queue.stamp(), "All eight Opus proofs verified.")
            return
        for i in range(queue.N):
            if i not in PROOFS:
                queue.render(i)
        queue.finish()


if __name__ == "__main__":
    main()
