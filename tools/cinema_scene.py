"""Rebuild the extended set as a standalone, editable Blender project."""
import math
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blender_scene as base

ROOT, OUT = base.ROOT, base.OUT
CINEMA = OUT / "cinema"
STREAM = OUT / "editing" / "flow.bin"
WATER = "Fountain • falling water"
WAVES = [(1.91,2.92,.00215,1.3),(-4.81,1.77,.00157,4.7),(5.19,5.67,.00109,2.1),
         (3.26,-9.17,.00073,5.6),(-8.37,11.46,.00055,.76)]


def read_flow(path):
    with path.open('rb') as f:
        vertices, faces = map(int, np.fromfile(f, dtype='<u4', count=2))
        corners = np.fromfile(f, dtype='<i4', count=3*faces)
        start = f.tell()
    if faces != 32624 or corners.min() < 0 or corners.max() >= vertices:
        raise ValueError("Invalid water topology")
    if path.stat().st_size != start+vertices*12*base.FRAMES:
        raise ValueError("Missing or incomplete animation")
    positions = np.memmap(path, dtype='<f4', mode='r', offset=start,
                          shape=(base.FRAMES, vertices, 3))
    return corners, positions


def key_flow_timing(keys):
    # Blender accumulates rounding as absolute keys are created. A ramp
    # between the endpoints drifts enough to blend recycled droplets on the
    # wrong side of an exposure. Pin each integer frame to its actual key.
    for i, block in enumerate(keys.key_blocks,1):
        keys.eval_time=block.frame
        keys.keyframe_insert('eval_time',frame=i)
    for curve in keys.animation_data.action.fcurves:
        for point in curve.keyframe_points:
            point.interpolation="LINEAR"
        curve.update()


def flow(group, library):
    """Native absolute shape keys keep the 960-frame performance inside the blend."""
    corners, xyz = read_flow(STREAM)
    mesh = bpy.data.meshes.new(WATER)
    mesh.vertices.add(xyz.shape[1])
    mesh.vertices.foreach_set('co', xyz[0].ravel())
    mesh.loops.add(len(corners))
    mesh.loops.foreach_set('vertex_index', corners)
    mesh.polygons.add(len(corners)//3)
    mesh.polygons.foreach_set('loop_start', np.arange(0,len(corners),3,dtype=np.int32))
    mesh.polygons.foreach_set('use_smooth', np.ones(len(corners)//3, dtype=np.bool_))
    mesh.update(calc_edges=True)
    colors = mesh.color_attributes.new(base.PIGMENT, 'BYTE_COLOR', 'CORNER')
    rgba = np.tile(np.array([194/255,236/255,223/255,1],np.float32), (len(corners),1))
    colors.data.foreach_set('color_srgb', rgba.ravel())
    mesh.color_attributes.active_color = colors
    if "water" not in library:
        library["water"] = base.material("water")
    mesh.materials.append(library["water"])
    water = base.add_object(group,mesh)
    water["Triangle count"] = len(corners)//3
    water["Contents"] = "Six jets, twelve filaments, ninety droplets and basin waves"
    water.cycles.use_deform_motion = False
    water.shape_key_add(name="Exposure 0001",from_mix=False)
    keys = mesh.shape_keys
    keys.name = "Flow at 24 fps"
    keys.use_relative = False
    for i,coords in enumerate(xyz[1:],2):
        sample = water.shape_key_add(name=f"Exposure {i:04d}",from_mix=False)
        sample.interpolation = 'KEY_LINEAR'
        sample.data.foreach_set('co',coords.ravel())
    key_flow_timing(keys)
    print(f"Embedded {len(keys.key_blocks)} editable fountain poses",flush=True)
    return water


def reservoir(group):
    """Drive the wide water plane with the five gravity waves in reservoir.h."""
    base.reservoir(group)
    obj = bpy.data.objects['Reservoir']
    tree = bpy.data.node_groups.new('Lacuna • gravity waves', 'GeometryNodeTree')
    for direction in ('INPUT','OUTPUT'):
        tree.interface.new_socket(name="Geometry",in_out=direction,socket_type='NodeSocketGeometry')

    def make(kind,x,y,label):
        n = tree.nodes.new(kind)
        n.location = x,y
        n.label = label
        return n

    link = tree.links.new
    def math_node(op,x,y,label,values):
        n = make('ShaderNodeMath',x,y,label)
        n.operation=op
        for socket,value in zip(n.inputs,values):
            if isinstance(value,(int,float)):
                socket.default_value = value
            else:
                link(value,socket)
        return n.outputs[0]

    src = make('NodeGroupInput',-1100,410,'Waterline')
    dst = make('NodeGroupOutput',1600,410,'Surface')
    fine = make('GeometryNodeSubdivideMesh',-420,410,'Subdivide the plane')
    link(src.outputs['Geometry'],fine.inputs['Mesh'])
    view = make('GeometryNodeIsViewport',-1100,230,'Viewport')
    grid = make('GeometryNodeSwitch',-850,220,'Subdivision levels')
    grid.input_type='INT'
    grid.inputs['False'].default_value=10
    grid.inputs['True'].default_value=8
    link(view.outputs[0],grid.inputs['Switch'])
    link(grid.outputs[0],fine.inputs['Level'])
    position=make('GeometryNodeInputPosition',-1350,-15,'Coordinates in metres')
    clock=make('GeometryNodeInputSceneTime',-1350,-230,'24 fps')
    seconds=math_node('MULTIPLY_ADD',-1110,-230,'Seconds from frame 1',
                      [clock.outputs['Frame'],1/24,-1/24])
    height=0
    for i,(kx,ky,amplitude,phase) in enumerate(WAVES):
        y=-i*380
        phase_node=make('ShaderNodeVectorMath',-830,y,f'Wave {i+1} direction')
        phase_node.operation='DOT_PRODUCT'
        link(position.outputs[0],phase_node.inputs[0])
        phase_node.inputs[1].default_value=(kx,ky,0)
        envelope=math_node('MULTIPLY_ADD',-610,y,'Phase and frequency',
                           [seconds,-math.sqrt(9.81*math.hypot(kx,ky)),phase])
        angle=math_node('ADD',-400,y,'Spatial phase',[phase_node.outputs['Value'],envelope])
        curve=math_node('SINE',-190,y,'Oscillation',[angle])
        height=math_node('MULTIPLY_ADD',20+i*183,y,'Height in metres',[curve,amplitude,height])
    vector=make('ShaderNodeCombineXYZ',940,-110,'Vertical displacement')
    link(height,vector.inputs['Z'])
    deform=make('GeometryNodeSetPosition',1110,410,'Waves')
    link(fine.outputs[0],deform.inputs['Geometry'])
    link(vector.outputs[0],deform.inputs['Offset'])
    smooth=make('GeometryNodeSetShadeSmooth',1350,410,'Smooth normals')
    link(deform.outputs[0],smooth.inputs[0])
    link(smooth.outputs[0],dst.inputs[0])
    mod=obj.modifiers.new('Five gravity waves','NODES')
    mod.node_group=tree


def camera_finish(scene):
    """Transfer the new lens radii and focus pulls to the three revised shots."""
    cuts = sorted(scene.timeline_markers,key=lambda marker:marker.frame)
    for i,radius in [(2,.0088),(4,.022),(6,.014)]:
        cam=cuts[i].camera.data
        cam.dof.aperture_fstop=cam.lens/(2000*radius)
        curve=cam.animation_data.action.fcurves.find('dof.focus_distance')
        for k in curve.keyframe_points:
            if i==2:
                u=(k.co.x-cuts[i].frame)/(cuts[i+1].frame-cuts[i].frame)
                y=base.shot(i,u)[0].y-base.VESSEL.y
                t=min(1.,max(0.,(y+.3)/2.2))
                k.co.y-=.42+.38*t*t*(3-2*t)
            if i==4:
                k.co.y-=.14


def fountain(group,library):
    """Exclude the rest pose of the jets before constructing the clock's pivots."""
    path=OUT/'fountain.tri'
    f=np.memmap(path,dtype=base.FACE,mode='r')
    frames=np.loadtxt(path.with_suffix('.drive'))
    owner=np.zeros(len(f),np.uint8)
    for i,(start,end,*_) in enumerate(frames,1):
        owner[int(start):int(end)] = i
    pool=f['kind']==base.kinds.index('water')
    assert pool.sum()==32624 and not owner[pool].any()
    fixed=base.create_mesh(path,group,library,(owner==0)&~pool)
    names=['Armillary • polar cage','Armillary • lapis','Armillary • ivory']
    for i,(_,_,x,y,z,speed) in enumerate(frames,1):
        obj=base.create_mesh(path,group,library,owner==i,names[i-1],base.PIVOT)
        if i==1:
            obj.location=base.PIVOT
            carrier=obj
        else:
            obj.parent=carrier
        obj.rotation_mode='AXIS_ANGLE'
        for frame in (1,base.FRAMES):
            obj.rotation_axis_angle=(speed*((frame-1)/24-21),x,y,z)
            obj.keyframe_insert("rotation_axis_angle",index=0,frame=frame)
    return fixed


def main():
    from cinema_surfaces import finish_materials
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='Lacuna • Cinema'
    scene.unit_settings.system='METRIC'
    scene.render.engine='CYCLES'
    scene.render.resolution_x,scene.render.resolution_y=3840,1680
    scene.render.resolution_percentage=100
    scene.render.fps=24
    scene.frame_start,scene.frame_end=1,960
    scene.render.filepath="//frames/Lacuna-Cinema_"
    scene.render.use_motion_blur=True
    scene.render.motion_blur_shutter=150/360
    scene.render.motion_blur_position='START'
    scene.cycles.max_bounces=5
    scene.cycles.volume_bounces=1
    scene.cycles.use_denoising=False
    scene.cycles.use_preview_denoising=False
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    structure,features,illum,lamps,stills,tracking,outside,moving=[
        base.collection(scene,f"{i:02} • {name}") for i,name in enumerate([
        'Architecture','Water and furnishings','Daylight','Lanterns','Still cameras',
        'Film cameras','Courtyard and canopy','Animated fountain'],1)]
    library={}
    for part in ('pillars','vaults','shores','fountain','garden','skiff','court','canopy'):
        path=(CINEMA if part in ('court','canopy','skiff') else OUT)/f'{part}.tri'
        if part=='fountain':
            shape=fountain(features,library)
        else:
            mask=None
            if part=='shores':
                data=np.memmap(path,dtype=base.FACE,mode='r')
                mask=data['kind']!=base.kinds.index('glow')
                assert (~mask).sum()==12
            group=outside if part in ('court','canopy') else (
                features if part in ('skiff','garden') else structure)
            shape=base.create_mesh(path,group,library,mask)
            if part=='skiff':
                base.skiff_motion(shape)
        base.fixtures(lamps,path.with_suffix('.lights'),shape)
    flow(moving,library)
    reservoir(features)
    finish_materials(library)
    base.daylight(illum,scene)
    base.atmosphere(illum)
    base.fill(illum,scene)
    base.cameras(stills)
    base.timeline(tracking,scene)
    camera_finish(scene)
    base.finishing(scene)
    base.soundtrack(scene)
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation="LINEAR"
            curve.update()
    scene.frame_set(378)
    base.setup_view(scene)
    note=bpy.data.texts['Read me']
    note.clear()
    note.write("""LACUNA   /   Cinema edition

This file opens at the fountain reveal. Press Shift + Left Arrow to return to
the water gate. Press Space to play. Numpad 0 leaves the camera view.
The eight shot cameras follow the timeline markers. Four extra still cameras
are in collection 05. The courtyard and fig canopy are in collection 07.

The fountain flow in collection 08 contains one absolute shape key per frame.
The jets and droplets are baked from the film simulation. The reservoir plane
has five gravity waves controlled by its Geometry Nodes modifier. The moving
boat, lantern and rotating clockwork are separate objects. The gate opens
onto a modeled courtyard. Scene distances are in metres.

The Solid viewport shows painted vertex colors. Press F12 to use the Cycles
interpretation of the scene. The film uses its own ray tracer with different
lighting, particle effects and surface shading. The audio is packed in the
sequencer. Read Audio credits for the recordings and their licences.
""")
    bpy.context.preferences.filepaths.save_version=0
    assert sum(o.get("Triangle count",0) for o in scene.objects)==3576926
    target=OUT/'Lacuna-Cinema.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    print('Saved',target,flush=True)


if __name__=='__main__':
    main()
