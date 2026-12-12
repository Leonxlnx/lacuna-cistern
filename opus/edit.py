"""Append the sculptural sets to an editable copy of the Cinema scene."""
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tools')]
import blender_scene as base
from opus.build import PARTS,OUT

titles={
    'skiff_relics':'Survey gear, textiles and charts',
    'tazza':'Dolphins and scallop shell',
    'lamps':'Polycandela',
    'lapidary':'Pier carvings and garlands',
    'lilies':'Lotus beds and arrowheads',
    'portico':'Processional gate',
    'loggia':'Arcaded galleries',
    'vaultmosaic':'Coffers, ribs and tesserae',
    'piscina':'Submerged rosette and offerings',
}


def astronomical(group,lib):
    path=OUT/'celestial.tri'
    gears=np.loadtxt(path.with_suffix('.gears'),ndmin=2)
    cage=bpy.data.objects['Armillary • polar cage']
    owner=np.zeros(path.stat().st_size//base.FACE.itemsize,dtype=np.int8)
    for i,(first,last,*_) in enumerate(gears,1):
        region=owner[int(first):int(last)]
        assert not region.any()
        region[:]=i
    dial=base.create_mesh(path,group,lib,owner==0,'Calendar • signs and mounts',base.PIVOT)
    dial.parent=cage
    for i,(_,_,x,y,z,u,v,w,speed) in enumerate(gears,1):
        pivot=(x,y,z)
        obj=base.create_mesh(path,group,lib,owner==i,f'Pinion {i:02}',pivot)
        obj.parent=cage
        obj.location=Vector(pivot)-Vector(base.PIVOT)
        obj.rotation_mode='AXIS_ANGLE'
        for f in (1,base.FRAMES):
            obj.rotation_axis_angle=(speed*((f-1)/base.FPS-21),u,v,w)
            obj.keyframe_insert('rotation_axis_angle',index=0,frame=f)
        curve=obj.animation_data.action.fcurves[0]
        for key in curve.keyframe_points:key.interpolation='LINEAR'
        curve.update()


def main():
    scene=bpy.context.scene
    assert sum(o.get('Triangle count',0) for o in scene.objects)==3576926
    lib={m.name.lower():m for m in bpy.data.materials}
    decor=base.collection(scene,'09   /   Carvings and inlay')
    gears=base.collection(scene,'10   /   Epicyclic train')
    banks=base.collection(scene,'11   /   Water gardens')
    lamps=base.collection(scene,'12   /   Oil lamps')
    extras=base.collection(scene,'13   /   Survey equipment')
    astronomical(gears,lib)
    for part,title in titles.items():
        path=OUT/f'{part}.tri'
        group={'skiff_relics':extras,'lilies':banks,'lamps':lamps}.get(part,decor)
        o=base.create_mesh(path,group,lib,name=title)
        if part=='skiff_relics':
            o.parent=bpy.data.objects['Skiff']
        base.fixtures(lamps,path.with_suffix('.lights'),o)
    count=sum(o.get('Triangle count',0) for o in scene.objects)
    assert count==3576926+sum((OUT/f'{part}.tri').stat().st_size//76 for part in PARTS)
    scene['Opus modelled triangles']=count
    scene.frame_set(378)
    note=bpy.data.texts['Read me']
    text=note.as_string().replace('Cinema edition','Opus edition')
    note.clear()
    note.write(text+"""
The new sets live in collections 09 through 13. Hide individual collections
to simplify the viewport on a smaller machine. The two gear trains contain
14 separately animated wheels. Each pinion turns about its own local axis
while travelling with the polar cage. The textile, surveying instrument and
charts inherit the skiff motion. Look down at the rosette through the water
at frame 675 and up through the coffered opening at 745.
""")
    bpy.context.preferences.filepaths.save_version=0
    target=ROOT/'out/Lacuna-Opus.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    print(f'Saved {target} with {count:,} faces',flush=True)


if __name__=='__main__':main()
