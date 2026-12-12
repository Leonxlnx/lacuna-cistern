"""Verify the standalone cinema .blend, camera lenses and animated water."""
from pathlib import Path
import math
import runpy
import sys

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from cinema_scene import STREAM, WATER, WAVES, base, read_flow

runpy.run_path(str(HERE/'check_blend.py'))
scene=bpy.context.scene
start=scene.frame_current
assert scene.render.resolution_x==3840 and scene.render.resolution_y==1680
assert sum(o.get("Triangle count",0) for o in scene.objects)==3576926
assert len(bpy.data.objects['Promenades'].data.polygons)==404863
assert len(bpy.data.objects['Court'].data.polygons)==112086
assert len(bpy.data.objects['Canopy'].data.polygons)==57312
assert len(bpy.data.objects['Skiff'].data.polygons)==326442
assert any(o.parent==bpy.data.objects['Skiff'] for o in scene.objects if o.type=='LIGHT')
assert not bpy.data.libraries and not bpy.data.cache_files
assert bpy.data.texts.get("Audio credits") and bpy.data.texts.get("Read me")
assert not [m.name for m in bpy.data.materials if m.use_nodes and
            any(not link.is_valid for link in m.node_tree.links)]

flow=bpy.data.objects[WATER]
pool=bpy.data.objects['Reservoir']
keys=flow.data.shape_keys
assert not keys.use_relative and len(keys.key_blocks)==960
expected_indices, poses = read_flow(STREAM)
actual_indices=np.empty(len(flow.data.loops),dtype=np.int32)
flow.data.loops.foreach_get('vertex_index',actual_indices)
assert np.array_equal(expected_indices,actual_indices)
timing=keys.animation_data.action.fcurves.find("eval_time")
assert timing and len(timing.keyframe_points)==960
coords=np.empty_like(poses[0])
for i,key in enumerate(keys.key_blocks):
    assert timing.evaluate(i+1)==key.frame, f'animation time mismatch at frame {i+1}'
    key.data.foreach_get('co',coords.ravel())
    assert np.array_equal(coords,poses[i]), f'changed water key {i+1}'
print("All 960 absolute keys match the baked fountain stream.", flush=True)

cuts=[0,96,192,288,480,624,720,792,960]
for f in (0,61,128,192,228,267,287,377,526,674,744,861,959):
    scene.frame_set(f+1)
    deps=bpy.context.evaluated_depsgraph_get()
    mesh=flow.evaluated_get(deps).data
    mesh.vertices.foreach_get('co',coords.ravel())
    delta=float(np.abs(poses[f]-coords).max())
    assert delta<.0005,(f,"flow",delta)
    p=pool.evaluated_get(deps).data
    assert len(p.vertices)>60000, len(p.vertices)
    q=np.empty((len(p.vertices),3),dtype=np.float32)
    p.vertices.foreach_get('co',q.ravel())
    x,y,z=q[::131].astype(float).T
    expected=sum(a*np.sin(x*kx+y*ky+phase-f/24*math.sqrt(9.81*math.hypot(kx,ky)))
                 for kx,ky,a,phase in WAVES)
    assert np.max(np.abs(expected-z))<2e-6,(f,"wave",np.max(np.abs(expected-z)))
    shot=next(i for i,end in enumerate(cuts[1:]) if f<end)
    u=(f-cuts[shot])/(cuts[shot+1]-cuts[shot])
    eye,target,angle,_,radius=base.shot(shot,u)
    focus=(base.Vector(target)-base.Vector(eye)).length
    if shot==2:
        t=min(1.,max(0.,(eye.y-base.VESSEL.y+.3)/2.2))
        focus-=.42+.38*t*t*(3-2*t)
    elif shot==4:
        focus-=.14
    cam=scene.camera.data
    assert abs(cam.dof.focus_distance-focus)<.0001,(f,"focus",cam.dof.focus_distance,focus)
    assert abs(math.degrees(cam.angle)-angle)<.0001,(f,"lens")
    if shot in (2,4,6):
        assert abs(cam.lens/(2000*cam.dof.aperture_fstop)-{2:.0088,4:.022,6:.014}[shot])<.0001
    print(f'Frame {f+1:03d} • focus {focus:.3f} m • max jet error {1000*delta:.5f} mm',flush=True)
scene.frame_set(start)
print('Verified cinema set, moving water, lens changes and embedded soundtrack.',flush=True)
