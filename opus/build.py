"""Generate the new sets independently. Only out/opus receives triangle streams."""
from pathlib import Path
import importlib
import os
import sys
import time

from world import geo

PARTS=('celestial','lapidary','vaultmosaic','lilies','skiff_relics','portico','tazza','lamps','loggia','piscina')
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'out'/'opus'


def build(name):
    if name not in PARTS: raise ValueError(f'Unknown set {name}')
    os.chdir(ROOT)
    OUT.mkdir(exist_ok=True,parents=True)
    file=OUT/name
    start=time.monotonic()
    module=importlib.import_module('opus.'+name)
    geo.count=0
    geo.lights=[]
    with file.with_suffix('.tmp').open('wb',buffering=2**20) as geo.output:
        module.build()
    if not geo.count: raise ValueError(f'{name} has no faces')
    file.with_suffix('.tmp').replace(file.with_suffix('.tri'))
    with file.with_suffix('.lights').open('w') as stream:
        for record in geo.lights: print(*record,file=stream)
    if name=='celestial':
        with file.with_suffix('.gears').open('w') as stream:
            for lo,hi,pivot,axis,speed in getattr(module,'gears',[]):
                assert 0<=lo<hi<=geo.count and abs(geo.length(axis)-1)<1e-4
                print(lo,hi,*pivot,*axis,speed,file=stream)
    print(f'{name}: {geo.count:,} faces {len(geo.lights)} lights in {time.monotonic()-start:.2f}s',flush=True)


if __name__=='__main__':
    for name in sys.argv[1:] or PARTS:
        build(name)
