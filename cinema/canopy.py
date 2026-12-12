"""Fig boughs above the central well. Coordinates in metres."""
from pathlib import Path
from random import Random
from math import cos, sin, tau
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from world import geo
from world.geo import add, norm, mul, cross, tri, tube, mat

rng = Random(2134)
bark = mat("wood", "#736044")
leaves = [mat("leaf", color) for color in ("#65672e", "#61652d", "#657940",
                                            "#505f29", "#948f46", "#61692b")]


def leaf(tip, angle):
    # A folded five-lobed blade carried on a petiole.
    size = rng.uniform(.097, .185)
    elev = rng.uniform(-.95, .65)
    a = mul(norm((cos(angle), sin(angle), elev)), size)
    b = mul(norm((-sin(angle), cos(angle), rng.uniform(-.87, .87))), size)
    c = mul(norm(cross(a, b)), size)
    base = add(tip, mul(a, .34))
    tube([tip, base], .0014, bark, 4)
    outline = [(-.09,.21),(.075,.373),(.213,.437),(.196,.216),(.4,.42),
               (.575,.44),(.65,.39),(.514,.154),(.80,.18),(.95,.107),(1,0)]
    pigment = rng.choice(leaves)
    for side in (-1, 1):
        p = base
        for u, v in outline:
            q = add(base, add(mul(a,u), add(mul(b,side*v),mul(c,.33*v-.32*u*u))))
            if p != base:
                tri(base, p, q, pigment)
            p = q


def grow(root, axis, span, r, depth):
    path = [root]
    v = norm(axis)
    for _ in range(5):
        v = norm(add(v, (rng.uniform(-.17,.17),rng.uniform(-.19,.18),rng.uniform(-.21,.17))))
        path.append(add(path[-1],mul(v,span/5)))
    tube(path,[r*(1-.073*i) for i in range(6)],bark,5+depth*2)
    if depth <= 1:
        a = rng.uniform(0,tau)
        for i in range(2 if depth else 1,6):
            leaf(path[i],a+2.4*i)
    if depth:
        x,y,z = v
        for i,j in enumerate((2,4,5)):
            spread = (-1,.88,.12)[i]
            w=add(v,(-spread*y,spread*x,rng.uniform(-.79,.58)))
            grow(path[j], w, span*rng.uniform(.51,.68), r*.56, depth-1)


def build():
    grow((3.71,1.56,11.38),(-.98,.12,.65),2.03,.108,4)
    grow((-3.41,2.25,11.53),(.84,.018,.49),1.85,.087,4)
    grow((-2.35,-1.05,11.55),(.91,.38,.32),.58,.039,3)


if __name__=="__main__":
    os.chdir(ROOT)
    dest=Path("out/cinema/canopy.tri")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.with_suffix(".tmp").open("wb") as file:
        geo.output=file
        build()
    dest.with_suffix(".tmp").replace(dest)
    dest.with_suffix(".lights").write_text("")
    print(f"canopy: {geo.count:,} triangles")
