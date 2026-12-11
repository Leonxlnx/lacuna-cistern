#!/usr/bin/env python3
"""Progressively sample the 4K master, resuming at any missing frame.

All rendering is local. The per-frame budget covers new camera, lens, light,
reflection and indirect samples. It excludes time with a suspended workspace.
"""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import time

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
WIDTH, HEIGHT, FPS, N = 3840, 1680, 24, 960
# Four rendering threads, with a CPU budget of 90 seconds per thread per
# frame. The integrator finishes its current sample batch before writing.
BUDGET = 360
CACHE = Path("out/master")
FINAL = Path("out/Lacuna-4K.mp4")
# Sample each setup early, so each shot can be reviewed during the build.
FIRST_LOOK = (377, 228, 526, 61, 674, 128, 744, 861)
LOG = CACHE/"render.log"


def stamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def save(path, data):
    tmp = path.with_suffix(".writing")
    tmp.write_text(json.dumps(data, indent=2)+"\n")
    tmp.replace(path)


def key():
    digest = hashlib.sha256()
    for path in sorted([*Path("renderer").glob("*.h"), *Path("renderer").glob("*.cpp"),
                        *Path("world").glob("*.py")]):
        digest.update(path.read_bytes())
    return digest.hexdigest()


def filename(i):
    return CACHE / f"frame-{i:04d}.png"


def status():
    records = [json.loads(p.read_text()) for p in CACHE.glob('frame-*.json') if p.with_suffix('.png').exists()]
    secs = sum(r['trace_cpu_seconds'] for r in records)
    walls = sum(r['trace_wall_seconds'] for r in records)
    return dict(as_of=stamp(), completed=len(records), total=N,
                cumulative_trace_cpu_hours=round(secs/3600,4),
                accumulated_frame_wall_hours=round(walls/3600,4),
                samples_per_pixel=sum(r['samples'] for r in records)/max(1,len(records)),
                verified_video=str(FINAL) if FINAL.is_file() else None)


def render(i):
    path = filename(i)
    if path.is_file() and path.with_suffix(".json").is_file():
        with Image.open(path) as check:
            if check.size != (WIDTH, HEIGHT):
                raise ValueError(f"{path} has unexpected dimensions")
            check.verify()
        return
    if shutil.disk_usage(CACHE).free < 2*1024**3:
        raise OSError("Less than 2 GiB free. Retaining completed frames.")
    print(stamp(), "Tracing", i, flush=True)
    with LOG.open('a') as log:
        print(stamp(), "frame", i, file=log, flush=True)
        started = time.monotonic()
        result = sp.run([str(CACHE/"engine"), str(WIDTH), str(HEIGHT), '12', str(i),
                         str(i+1), '1', '2', str(BUDGET)], stdout=sp.PIPE, stderr=log, check=True)
    line = LOG.read_text().splitlines()[-1].split()
    if line[:2] != ["frame", str(i)] or float(line[4]) < BUDGET:
        raise RuntimeError(f"Unfinished integration for {i}")
    image = Image.frombytes('RGB', (WIDTH, HEIGHT), result.stdout)
    tmp = path.with_suffix('.new')
    image.save(tmp, format='PNG', compress_level=2)
    tmp.replace(path)
    save(path.with_suffix(".json"), dict(frame=i, finished=stamp(), samples=int(line[2]),
         trace_cpu_seconds=float(line[4]), trace_wall_seconds=float(line[7]),
         total_wall_seconds=round(time.monotonic()-started,3),
         sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    stats = status()
    save(CACHE/"progress.json", stats)
    print(json.dumps(stats), flush=True)


def finish():
    for i in range(N):
        p = filename(i)
        info = json.loads(p.with_suffix(".json").read_text())
        if hashlib.sha256(p.read_bytes()).hexdigest() != info['sha256']:
            raise ValueError(f"Checksum mismatch: {p}")
    temp = CACHE/'master.tmp.mp4'
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-framerate',str(FPS),'-start_number','0',
            '-i',str(CACHE/'frame-%04d.png'),'-i','audio/mix.wav',
            '-vf','scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p',
            '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
            '-c:v','libx264','-preset','slow','-crf','15','-threads','4',
            '-c:a','aac','-b:a','256k','-movflags','+faststart',
            '-metadata','title=Lacuna','-metadata','comment='+Path("audio/credit.txt").read_text().strip(),
            str(temp)],check=True)
    sp.run([sys.executable,"tools/verify.py","movie",temp],check=True)
    temp.replace(FINAL)
    save(CACHE/"progress.json",status())
    print(stamp(), "Verified", FINAL, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--status",action="store_true",help="show completed frames and render time")
    args = parser.parse_args()
    CACHE.mkdir(parents=True,exist_ok=True)
    lock = (CACHE/"queue.lock").open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print('Render queue is active.')
        print(json.dumps(status(),indent=2))
        return
    if args.status:
        print('Render queue is idle.')
        print(json.dumps(status(),indent=2))
        return
    if FINAL.exists():
        sp.run([sys.executable,"tools/verify.py","movie",FINAL],check=True)
        return
    fingerprint = CACHE/"source.sha256"
    if fingerprint.exists() and key()!=fingerprint.read_text():
        raise ValueError('Scene or renderer changed. Keep the existing master cache separate from a new cut.')
    sp.run(['make','-j2'],check=True)
    sp.run([sys.executable,"tools/verify.py","geometry"],check=True)
    fingerprint.write_text(key())
    shutil.copy2("out/lacuna",CACHE/"engine")
    save(CACHE/"progress.json",status())
    for i in (*FIRST_LOOK, *(j for j in range(N) if j not in FIRST_LOOK)):
        render(i)
    finish()


if __name__=="__main__":
    main()
