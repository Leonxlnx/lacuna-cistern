#!/usr/bin/env python3
"""Check all new inputs and the size of the original gate's light panel."""
import os
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
from tools.verify import FACE, require
from world.geo import kinds


def check():
    total = 0
    for part in ("pillars", "vaults", "shores", "fountain", "garden",
                 "cinema/skiff", "cinema/canopy", "cinema/court"):
        path = Path("out") / f"{part}.tri"
        mesh = np.memmap(path, dtype=FACE, mode="r")
        require(len(mesh) > 0, f"{part} is empty")
        count = len(mesh)
        if part == "shores":
            panels = np.sum(mesh["kind"] == kinds.index("glow"))
            require(panels == 12, "Unexpected gate geometry")
            count -= int(panels)
        if part.startswith("cinema/"):
            p, n = mesh["p"], mesh["n"]
            require(np.isfinite(p).all(), f"bad vertex in {part}")
            require(np.allclose((n*n).sum(axis=2), 1, atol=.001), f"bad normal in {part}")
            require(mesh["kind"].max() < len(kinds), f"bad material in {part}")
            areas = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
            require(areas.any(axis=1).all(), f"degenerate face in {part}")
            if part == "cinema/court":
                require(p[:, :, 1].min() > 45.42, "courtyard inside the gate")
            if part == "cinema/skiff":
                require(np.allclose(np.loadtxt(path.with_suffix(".lights")),
                        [.017, 1.31, 1.06, 255, 162, 78, 4.6, .15]), "unexpected lamp")
        total += count
        print(f"{part:19} {count:10,}")
    print(f"{total:,} triangles after removing the closed gate backdrop")


if __name__ == "__main__":
    check()
