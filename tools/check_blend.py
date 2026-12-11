"""Reopen the delivered set and check its animation.

blender -b film/Lacuna.blend --python-exit-code 1 -t 2 -P tools/check_blend.py
"""
from hashlib import sha256
from pathlib import Path
import bpy

scene = bpy.context.scene
start = scene.frame_current
cuts = (1, 97, 193, 289, 481, 625, 721, 793)
marks = sorted((m for m in scene.timeline_markers if m.camera), key=lambda m: m.frame)
assert tuple(m.frame for m in marks) == cuts
assert (scene.frame_start,scene.frame_end,scene.render.fps) == (1,960,24)
assert len(bpy.data.cameras) == 12
assert sum(len(mesh.polygons) for mesh in bpy.data.meshes) >= 3209294
assert len(bpy.data.sounds)==1 and bpy.data.sounds[0].packed_file
assert not bpy.data.libraries
audio = Path(__file__).resolve().parents[1]/"audio"/"mix.wav"
assert sha256(bpy.data.sounds[0].packed_file.data).digest() == sha256(audio.read_bytes()).digest()

for cut, end in zip(marks, (*cuts[1:],961)):
    scene.frame_set(cut.frame)
    assert scene.camera == cut.camera
    pos = scene.camera.matrix_world.translation.copy()
    scene.frame_set(end - 1)
    assert scene.camera == cut.camera
    travel = (scene.camera.matrix_world.translation - pos).length
    assert travel>.3
    print(cut.name, 'camera displacement',round(travel,3),'m')
scene.frame_set(start)
print('Verified all camera cuts, triangle count, and packed audio.')
