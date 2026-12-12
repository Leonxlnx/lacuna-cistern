"""Inspect a fresh load, including the world-space travel of each gear."""
import bpy
import sys
import runpy
import numpy as np
from pathlib import Path
from mathutils import Vector, Matrix

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tools')]
from opus.build import PARTS,OUT
import blender_scene as base
from opus.edit import titles

runpy.run_path(str(ROOT/'tools/check_blend.py'))
scene=bpy.context.scene
frame=scene.frame_current
expected=3576926+sum((OUT/f'{p}.tri').stat().st_size//76 for p in PARTS)
assert expected==scene['Opus modelled triangles']>=4*3576926
assert sum(len(o.data.polygons) for o in scene.objects if o.get('Triangle count'))==expected
assert not bpy.data.libraries and not bpy.data.cache_files
assert (scene.render.resolution_x,scene.render.resolution_y)==(3840,1680)
assert sum(len(k.key_blocks)==960 for k in bpy.data.shape_keys)==1
for p,name in titles.items():
    obj=bpy.data.objects[name]
    assert len(obj.data.polygons)==(OUT/f'{p}.tri').stat().st_size//76
assert bpy.data.objects[titles['skiff_relics']].parent==bpy.data.objects['Skiff']
gears=np.loadtxt(OUT/'celestial.gears',ndmin=2)
assert len(gears)==14
carrier=bpy.data.objects['Armillary • polar cage']
for f in (1,481,505,527,624,960):
    scene.frame_set(f)
    for i,(a,b,x,y,z,u,v,w,speed) in enumerate(gears,1):
        gear=bpy.data.objects[f'Pinion {i:02}']
        assert gear.parent==carrier
        assert len(gear.data.polygons)==int(b-a)
        relative=Vector((x,y,z))-Vector(base.PIVOT)
        angle=speed*((f-1)/24-21)
        turn=Matrix.Rotation(angle,3,Vector((u,v,w)))
        vertex=gear.data.vertices[0].co
        predicted=carrier.matrix_world @ (relative+turn@vertex)
        assert (gear.matrix_world@vertex-predicted).length<.00005,(f,i)
scene.frame_set(frame)
print(f'Verified {expected:,} triangles, 960 flow poses and 14 gear trajectories.')
