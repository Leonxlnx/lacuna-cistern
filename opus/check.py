"""Audit the assembled scene in bounded batches before admitting new renders."""
import os
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
from cinema.check import check as check_cinema
from opus.build import PARTS, OUT
from tools.verify import FACE, require
from world.geo import kinds


def check():
    check_cinema()
    previous = 3576926
    actual = sum(Path("out",n+".tri").stat().st_size//FACE.itemsize
                 for n in ("pillars","vaults","shores","fountain","garden","cinema/skiff",
                           "cinema/canopy","cinema/court")) - 12
    require(previous==actual,"The base mesh changed")
    lights=0
    for part in PARTS:
        path=OUT/(part+".tri")
        require(path.stat().st_size>0 and path.stat().st_size%FACE.itemsize==0, f"{part} is incomplete")
        faces=np.memmap(path,dtype=FACE,mode='r')
        for start in range(0,len(faces),100_000):
            batch=faces[start:start+100_000]
            p,n=batch['p'],batch['n']
            require(np.isfinite(p).all() and np.abs(p).max()<100, f"{part} position")
            require(np.allclose(np.sum(n*n,axis=2),1,atol=.001), f"{part} normal")
            require(batch["kind"].max()<len(kinds), f"{part} material")
            cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            require(cross.any(axis=1).all(),f"{part} contains a zero-area face")
            if part=='piscina':
                require(p[:,:,2].max()<2.17, "Inlay above water")
        locs=path.with_suffix(".lights").read_text().splitlines()
        for row in locs:
            v=np.array(row.split(),dtype=float)
            require(len(v)==8 and np.isfinite(v).all() and min(v[-2:])>0,"Invalid illumination")
        if part in ("celestial","skiff_relics"):
            require(not locs, "Animated parts use their parent lights")
        if part=="celestial":
            gears=np.loadtxt(path.with_suffix(".gears"),ndmin=2)
            require(gears.shape==(14,9) and np.isfinite(gears).all(),"Expected 14 gear drives")
            moving=np.zeros(len(faces),dtype=bool)
            for a,b,x,y,z,u,v,w,omega in gears:
                require(a.is_integer() and b.is_integer() and 0<=a<b<=len(faces),"Invalid range")
                require(not moving[int(a):int(b)].any(),"Overlapping wheel drives")
                require(np.isclose(u*u+v*v+w*w,1) and omega!=0,"Invalid rotation")
                moving[int(a):int(b)]=True
            require(not moving.all(),"Missing clock surround")
        print(f"{part:19} {len(faces):10,}  {len(locs):3} lights")
        lights+=len(locs)
        actual+=len(faces)
    require(actual>=4*previous,"Did not reach four times the cinema geometry")
    print(f"{actual:,} triangles, {actual/previous:.3f} times Cinema, {lights} new local lights.")
    return actual


if __name__=="__main__":
    check()
