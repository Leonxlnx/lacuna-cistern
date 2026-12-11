"""Create a self-contained, animated Blender edition of Lacuna.

Run from the repository after generating the world:
    blender -b -t 2 -P tools/blender_scene.py [-- output.blend]

The default path is out/Lacuna.blend. Built with Blender 4.3 and NumPy.
"""
from pathlib import Path
import math
import sys
import time

import bpy
import numpy as np
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
sys.path.insert(0, str(ROOT))
from world.geo import kinds
from world.vaults import SKYLIGHTS

# The packed 76-byte Face in renderer/world.h, emitted by world/geo.py
FACE = np.dtype([("position", "<f4", (3, 3)), ("normal", "<f4", (3, 3)),
                 ("kind", "u1"), ("color", "u1", (3,))])
PIGMENT = "Pigment"
FPS = 24
FRAMES = FPS*40
PIVOT = (0,0,4.545)
VESSEL = Vector((-8.1,-16.95,0))
SUN = (.245, .155, 1)
NAMES = {"pillars": "Colonnade", "vaults": "Groin vaults", "shores": "Promenades",
         "skiff": "Skiff", "fountain": "Fountain", "garden": "Water garden"}


def collection(scene, name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group


def add_object(group, data):
    item = bpy.data.objects.new(data.name, data)
    group.objects.link(item)
    return item


def node(tree, typ, x, y):
    n = tree.nodes.new("ShaderNode" + typ)
    n.location = x, y
    return n


def surface(name, roughness, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    tree.nodes.clear()
    out = node(tree, "OutputMaterial", 400, 0)
    bsdf = node(tree, "BsdfPrincipled", 50, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    tree.links.new(bsdf.outputs[0], out.inputs["Surface"])
    return m, tree, bsdf


def textured_normal(tree, bsdf, scale, detail, distance, strength, previous=None, y=-230,
                    rate=None):
    coord = node(tree, "TexCoord", -1030, y)
    noise = node(tree, "TexNoise", -790, y)
    tree.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    noise.inputs["Roughness"].default_value = .46
    if rate:
        # Evolve each band in 4D to avoid translating the entire water texture.
        noise.noise_dimensions = "4D"
        w = noise.inputs["W"]
        for frame in (1, FRAMES):
            w.default_value = (frame-1)/FPS * rate
            w.keyframe_insert("default_value",frame=frame)
    bump = node(tree, "Bump", -230 if previous or y == -230 else -480, y)
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    if previous:
        tree.links.new(previous, bump.inputs["Normal"])
    tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return bump.outputs["Normal"]


def material(kind):
    r = {"marble": .24, "brick": .64, "stone": .52, "iron": .34, "bronze": .36,
         "brass": .26, "gold": .18, "ceramic": .18, "wood": .34, "water": .085,
         "moss": .7, "cloth": .81, "leaf": .34}
    metal = {"iron": .76, "bronze": .7, "brass": .88, "gold": .94}
    m, tree, shader = surface(kind.title(), r.get(kind,.48), metal.get(kind, 0))
    paint = node(tree, "VertexColor", -780, 110)
    paint.layer_name = PIGMENT
    color = paint.outputs["Color"]
    if kind in {"stone", "brick", "plaster", "granite", "marble", "wood", "bronze"}:
        # Weathered color at metre scale, separate bump for grain and pores.
        geo = node(tree, "TexCoord", -1230, 480)
        noise = node(tree, "TexNoise", -980, 480)
        noise.inputs["Scale"].default_value = 1.8
        noise.inputs["Detail"].default_value = 5
        noise.inputs["Roughness"].default_value = .58
        tree.links.new(geo.outputs["Object"], noise.inputs["Vector"])
        ramp = node(tree, "ValToRGB", -700, 500)
        tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        a, b = ramp.color_ramp.elements
        a.position = .26
        a.color = (.08,.45,.43,1) if kind == "bronze" else (.28,.27,.21,1)
        b.position = .65
        b.color = (1,1,1,1)
        mix = node(tree, "MixRGB", -290, 190)
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = .88
        tree.links.new(color, mix.inputs[1])
        tree.links.new(ramp.outputs[0], mix.inputs[2])
        color = mix.outputs[0]
        textured_normal(tree, shader, 31, 3, .017, .11 if kind == "marble" else .28)
    elif kind in {"flame", "glow"}:
        tree.links.new(color, shader.inputs["Emission Color"])
        shader.inputs["Emission Strength"].default_value = 19 if kind == "flame" else 4.3
    elif kind == "water":
        shader.inputs["Transmission Weight"].default_value = .36
        shader.inputs["IOR"].default_value = 1.333
        textured_normal(tree, shader, 13, 3, .035, .66, rate=.055)
    tree.links.new(color, shader.inputs["Base Color"])
    return m


def exact_weld(points):
    """Match only identical coordinates. Pigment and normal seams stay per corner."""
    points = np.ascontiguousarray(points.reshape(-1, 3))
    points[points == 0] = 0  # Canonicalize signed zero.
    key = points.view(np.dtype("V12")).ravel()
    unique, ix = np.unique(key, return_inverse=True)
    return unique.view("<f4").reshape(-1,3), ix.ravel().astype(np.int32)


def create_mesh(path, group, library, selection=None, name=None, pivot=None):
    if path.stat().st_size % FACE.itemsize:
        raise ValueError(f"{path} is truncated")
    src = np.memmap(path, dtype=FACE, mode="r")
    if selection is not None:
        src = src[selection]
    name = name or NAMES.get(path.stem, path.stem.title())
    # Omit only collapsed faces such as those at the poles of spheres.
    points = src["position"]
    geom = np.cross(points[:,1]-points[:,0], points[:,2]-points[:,0])
    valid = np.any(geom != 0, axis=1)
    n = int(valid.sum())
    if not n:
        raise ValueError(f"{path} has no drawable faces")
    mesh = bpy.data.meshes.new(name)
    verts, corners = exact_weld(points[valid])
    if pivot:
        verts -= np.asarray(pivot, dtype=np.float32)
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set("co", verts.ravel())
    mesh.loops.add(len(corners))
    mesh.loops.foreach_set("vertex_index", corners)
    mesh.polygons.add(n)
    mesh.polygons.foreach_set("loop_start", np.arange(0,n*3,3,dtype=np.int32))
    mesh.update(calc_edges=True)
    del verts, corners

    labels, index = np.unique(src["kind"][valid], return_inverse=True)
    for label in labels:
        kind = kinds[int(label)]
        if kind not in library:
            library[kind] = material(kind)
        mesh.materials.append(library[kind])
    mesh.polygons.foreach_set("material_index", index.astype(np.int32))
    colors = mesh.color_attributes.new(PIGMENT, "BYTE_COLOR", "CORNER")
    rgba = np.ones((n,3,4), dtype=np.float32)
    rgba[:,:,:3] = src["color"][valid, None, :].astype(np.float32)/255
    colors.data.foreach_set("color_srgb", rgba.ravel())
    mesh.color_attributes.active_color = colors
    del rgba

    # The ray tracer faces two-sided surfaces toward incoming rays. Give Blender
    # consistently oriented split normals within each triangle before saving.
    ns = src["normal"][valid]
    wrong = np.einsum("ijk,ik->ij",ns,geom[valid]) < 0
    ns[wrong] *= -1
    mesh.polygons.foreach_set("use_smooth", np.ones(n,dtype=np.bool_))
    mesh.normals_split_custom_set(ns.reshape(-1,3))
    mesh.update()
    shape = add_object(group,mesh)
    shape["Source"] = path.name
    shape["Triangle count"] = n
    print(f"{name}: {n:,} faces, {len(mesh.vertices):,} welded vertices, "
          f"{len(src)-n:,} zero-area triangles removed", flush=True)
    return shape


def fountain(path, group, library):
    """Split the drive ranges before welding to preserve independent pivots."""
    drives = []
    for line in path.with_suffix(".drive").read_text().splitlines():
        start, end, x, y, z, speed = line.split()
        drives.append((int(start),int(end),tuple(map(float,(x,y,z))),float(speed)))
    assert len(drives) == 3
    count = path.stat().st_size // FACE.itemsize
    indices = np.arange(count)
    owner = np.zeros(count, dtype=np.uint8)
    for i, (start,end,_,_) in enumerate(drives,1):
        assert 0 <= start < end <= count
        owner[start:end] = i
    fixed = create_mesh(path,group,library,indices[owner==0])
    parts = ("Armillary • polar cage", "Armillary • lapis", "Armillary • ivory")
    for i, (start,end,axis,speed) in enumerate(drives,1):
        shape = create_mesh(path,group,library,indices[owner==i],parts[i-1],PIVOT)
        if i == 1:
            carrier = shape
            carrier.location = PIVOT
        else:
            # Child axes rotate in the frame of the cage.
            shape.parent = carrier
        shape.rotation_mode = "AXIS_ANGLE"
        for frame in (1,FRAMES):
            shape.rotation_axis_angle = (speed*((frame-1)/FPS-21), *axis)
            shape.keyframe_insert("rotation_axis_angle", index=0, frame=frame)
    return fixed


def skiff_motion(obj):
    # renderer/world.h applies the local Y rotation first, then X and Z.
    obj.rotation_mode = "YXZ"
    for frame in range(1, FRAMES+1):
        t = (frame-1)/FPS
        obj.rotation_euler = (.012*math.sin(t*2.4), -.022*math.sin(t*1.94),
                              -.71 + .04*math.sin(t*.49))
        obj.location = VESSEL + Vector((.066*math.sin(t*.83),.055*math.cos(.5*t),
                                        .021*math.sin(t*1.82)))
        obj.keyframe_insert("rotation_euler",frame=frame)
        obj.keyframe_insert("location",frame=frame)


def reservoir(group):
    mesh = bpy.data.meshes.new("Reservoir")
    mesh.from_pydata([(-31,-47,0), (31,-47,0), (31,47,0), (-31,47,0)], [], [(0,1,2,3)])
    m, tree, shader = surface("Reservoir • ripples", .052)
    m.diffuse_color = (.018, .15, .16, 1)
    shader.inputs["Base Color"].default_value = (.008,.088,.08,1)
    shader.inputs["IOR"].default_value = 1.333
    shader.inputs["Coat Weight"].default_value = .4
    shader.inputs["Coat Roughness"].default_value = .065
    long_wave = textured_normal(tree, shader, 1.45, 2.4, .041, .46, y=250, rate=.42)
    short_wave = textured_normal(tree, shader, 6.7, 1.4, .008, .29, previous=long_wave,rate=.093)
    tree.links.new(short_wave, shader.inputs["Coat Normal"])
    mesh.materials.append(m)
    add_object(group,mesh)


def light(group, name, kind, xyz, color, watts, size=1, parent=None):
    data = bpy.data.lights.new(name, kind)
    data.energy, data.color = watts, color
    if kind == "AREA":
        data.shape = "DISK"
        data.size = size
    elif kind == "SUN":
        data.angle = math.radians(.82)
    else:
        data.shadow_soft_size = size
    obj = add_object(group, data)
    if parent:
        obj.parent = parent
    obj.location = xyz
    return obj


def fixtures(group, path, shape):
    if not path.exists():
        return
    for i, line in enumerate(path.read_text().splitlines(),1):
        if not line.strip():
            continue
        x,y,z,r,g,b,power,radius = map(float, line.split())
        color = tuple((v/255)**2.2 for v in (r,g,b))
        obj = light(group, f"{shape.name} • lantern {i:02}", "POINT", (x,y,z), color,
                    power*38, radius, shape if path.stem == "skiff" else None)
        obj.data.specular_factor = .56
        if power < 10:
            phase = x*32 + y*55
            for frame in range(1, FRAMES+1, 2):
                t = (frame-1)/FPS
                flicker = .98 + .045*math.sin(13*t+phase) + .035*math.sin(19.7*t+2*phase)
                obj.data.energy = power*38*flicker
                obj.data.keyframe_insert("energy",frame=frame)


def daylight(group,scene):
    sky = bpy.data.worlds.new("Sky")
    scene.world = sky
    sky.use_nodes = True
    bg = sky.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (.42,.69,1,1)
    bg.inputs["Strength"].default_value = .72
    sun = light(group,"Sun","SUN",(8,0,18),(1,.855,.61),29)
    sun.rotation_euler = (-Vector(SUN)).to_track_quat("-Z","Y").to_euler()
    for i,(x,y) in enumerate(SKYLIGHTS,1):
        light(group,f"Oculus {i:02}","AREA",(x,y,11.38),(.47,.80,1),1270,3.3)
        reflected = light(group, f"Water bounce {i:02}", "AREA",
                          (x-SUN[0]*10.7, y-SUN[1]*10.7,.04),(.13,.75,.68),112,3.75)
        reflected.rotation_euler.x = math.pi
        reflected.visible_glossy = False


def fill(group, scene):
    """Approximate the renderer's diffuse skylight down the central passage."""
    for y in range(-40,41,8):
        x = -8 if y == -16 else 0
        overhead = light(group, f"Water hall • {y:+03}", "AREA",
                         (x,y,8.4),(.45,.70,.85), 820 if y == 0 else 510,5.5)
        overhead.visible_glossy = False
    for name in ("Flame","Glow"):
        # The practical point lamps already cover these tiny visible surfaces.
        if name in bpy.data.materials:
            bpy.data.materials[name].cycles.emission_sampling = "NONE"
    scene.cycles.sample_clamp_indirect = 4
    scene.cycles.samples = 128
    scene.view_settings.exposure = .7
    volume = bpy.data.materials["Shafts of light"].node_tree.nodes
    next(n for n in volume if n.type == 'VOLUME_SCATTER').inputs["Density"].default_value = .009


def atmosphere(group):
    # A finite homogeneous volume keeps the outside sky and optional exterior views clear.
    mesh = bpy.data.meshes.new("Mist • render only")
    v = [(x,y,z) for z in (-.6,11.24) for y in (-45,45) for x in (-29,29)]
    mesh.from_pydata(v, [], [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)])
    m = bpy.data.materials.new("Shafts of light")
    m.use_nodes = True
    tree = m.node_tree
    tree.nodes.clear()
    out = node(tree,"OutputMaterial",100,0)
    mist = node(tree,"VolumeScatter",-220,0)
    mist.inputs["Color"].default_value = (.72,.86,1,1)
    mist.inputs["Anisotropy"].default_value = .3
    tree.links.new(mist.outputs["Volume"],out.inputs["Volume"])
    mesh.materials.append(m)
    obj = add_object(group, mesh)
    obj.display_type = "WIRE"
    obj.hide_viewport = True


def cameras(group):
    for i, (name, eye, aim, angle) in enumerate([
        ("Nave", (0,-13,1.5), (0,0,3.3), 72),
        ("Skiff", (-4.2,-17.55,1.15), (-7.95,-16.74,.56), 68),
        ("From the gallery", (1.25,-8.25,7.36), (0,0,3.25), 90),
        ("Colonnade", (-7.64,-8.95,3.16), (0,0,3.08), 80)
    ],1):
        data = bpy.data.cameras.new(f"{i:02} • {name}")
        data.sensor_fit = "HORIZONTAL"
        data.angle = math.radians(angle)
        data.clip_start, data.clip_end = .035, 180
        data.display_size = .4
        data.passepartout_alpha = 1
        data.dof.focus_distance = (Vector(aim)-Vector(eye)).length
        cam = add_object(group,data)
        cam.location = eye
        cam.rotation_euler = (Vector(aim)-Vector(eye)).to_track_quat("-Z","Y").to_euler()


def shot(i, u):
    """Shot-local camera paths, including roll and horizontal field of view."""
    u = .62*u + .38*u*u*(3-2*u)
    def mix(a,b):
        return Vector(a).lerp(Vector(b),u)
    if i == 0:
        return (mix((-.36,29.28,.32),(.15,33.13,.91)), mix((0,43.8,2.51),(0,43.5,2.92)),81,0,.016)
    if i == 1:
        return (mix((-2.39,-28.1,.39),(.1,-21,.79)), mix((-2,-14,2.7),(-6,-13,1.8)),81,0,.021)
    if i == 2:
        return (VESSEL+mix((4.32,-1,1.44),(2.84,2.89,1.03)), VESSEL+Vector((.18,.21,.64)),72,0,.019)
    if i == 3:
        return (mix((-1.73,-16,.86),(1.95,-9.6,2.12)), (0,0,3.10),67+u*14,0,.02)
    if i == 4:
        a = -1.87 + 1.48*u
        return ((math.cos(a)*4.72,math.sin(a)*4.72,2.21+u*1.33), (0,0,4.52),60,0,.032)
    if i == 5:
        return ((2.04-u*1.1,-8+u*5.8,7.36+u*1.26), (0,0,2.94),93,.08-u*.12,.018)
    if i == 6:
        return ((-.43+u,-7+u*4,4.84), (0,-2+u*2,9.7),98,-.19+u*.36,.019)
    return ((1.62-4.1*u,-13-7*u,.73+u*3.1), (0,0,3.43),79,0,.027)


def timeline(group, scene):
    cuts = (0,4,8,12,20,26,30,33,40)
    names = ("Water gate", "The crossing", "The boat", "Fountain", "The hours",
             "Above the basin", "Oculus", "Departure")
    for i, name in enumerate(names):
        start, end = cuts[i]*FPS+1, cuts[i+1]*FPS+1
        label = f"{i+1:02}  /  {name}"
        data = bpy.data.cameras.new(label)
        data.sensor_fit = "HORIZONTAL"
        data.clip_start, data.clip_end = .035, 180
        data.display_size = .32
        data.passepartout_alpha = 1
        data.dof.use_dof = True
        data.dof.aperture_blades = 9
        cam = add_object(group,data)
        cam.rotation_mode = "QUATERNION"
        scene.timeline_markers.new(label,frame=start).camera = cam
        for frame in range(start,end):
            pos, target, fov, roll, aperture = shot(i,(frame-start)/(end-start))
            cam.location = pos
            forward = Vector(target)-Vector(pos)
            cam.rotation_quaternion = (forward.to_track_quat("-Z","Y")
                                       @ Quaternion((0,0,1),roll))
            cam.keyframe_insert("location",frame=frame)
            cam.keyframe_insert("rotation_quaternion",frame=frame)
            data.angle = math.radians(fov)
            data.dof.focus_distance = forward.length
            data.dof.aperture_fstop = max(.7,data.lens/(2000*aperture))
            if i == 3:
                data.keyframe_insert("lens", frame=frame)
                data.dof.keyframe_insert("aperture_fstop",frame=frame)
            data.dof.keyframe_insert("focus_distance",frame=frame)
        if i == 0:
            scene.camera = cam


def soundtrack(scene):
    audio = ROOT/"audio"
    if not (audio/"mix.wav").exists():
        return
    seq = scene.sequence_editor_create()
    strips = seq.strips if hasattr(seq, "strips") else seq.sequences
    strip = strips.new_sound("Lacuna  /  Soundtrack",str(audio/"mix.wav"),1,1)
    strip.sound.pack()
    strip.sound.filepath = "//audio/mix.wav"
    assert strip.frame_final_duration == FRAMES
    scene.render.use_sequencer = False
    scene.sync_mode = "AUDIO_SYNC"
    bpy.data.texts.new("Audio credits").write((audio/"CREDITS.md").read_text())


def finishing(scene):
    """Cycles approximation of the film's bloom and head and tail fades."""
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    direct = tree.nodes.new("CompositorNodeRLayers")
    glow = tree.nodes.new("CompositorNodeGlare")
    glow.glare_type = "FOG_GLOW"
    glow.size = 7
    glow.threshold = 1.4
    glow.mix = -.56
    fade = tree.nodes.new("CompositorNodeMixRGB")
    fade.inputs[1].default_value = (0,0,0,1)
    for frame, value in [(1,0),(20,1),(925,1),(960,0)]:
        fade.inputs[0].default_value = value
        fade.inputs[0].keyframe_insert("default_value",frame=frame)
    final = tree.nodes.new("CompositorNodeComposite")
    for i,component in enumerate((direct,glow,fade,final)):
        component.location = (i*300,0)
    tree.links.new(direct.outputs["Image"],glow.inputs[0])
    tree.links.new(glow.outputs[0],fade.inputs[2])
    tree.links.new(fade.outputs[0],final.inputs[0])


def setup_view(scene):
    bpy.context.view_layer.update()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != "VIEW_3D":
                continue
            space = area.spaces.active
            space.clip_start, space.clip_end = .035, 180
            space.shading.type = "SOLID"
            space.shading.color_type = "VERTEX"
            space.shading.show_cavity = True
            space.shading.cavity_type = "SCREEN"
            space.overlay.show_overlays = False
            space.region_3d.view_distance = scene.camera.data.dof.focus_distance
            space.region_3d.view_location = (0,0,3.3)
            space.region_3d.view_rotation = scene.camera.matrix_world.to_quaternion()
            space.region_3d.view_perspective = "CAMERA"
    info = bpy.data.texts.new("Read me")
    info.write("""LACUNA   /   The cistern

Press Shift + Left Arrow to return to the water gate and Space to play.
There are eight camera cuts across 960 frames at 24 fps. Each cut has its own
camera and timeline marker. The four additional still cameras are in group 05.
Use Numpad 0 to leave the camera and Shift + ` to fly. The water surface is at
Z = 0. Distances are in metres. Shift + Alt + Z toggles overlays.

The Solid viewport displays the Pigment attribute directly. Render with F12
for the Blender interpretation of the sunlight, haze and water. For a faster
render, switch off the Mist object's camera icon in the Outliner. Enable
Cycles denoising if your installation includes Open Image Denoise.

The armillary uses a rotating cage with two independently revolving planets.
The boat and its lantern rock together. Water ripples animate in the shader.
The film's custom renderer adds particle effects and its own color treatment.
The audio mix is packed in the sequencer. See the Audio credits text block
for attribution and licensing. Each mesh stores per-corner color and normals.
""")


def main():
    start = time.monotonic()
    files = sorted(OUT.glob("*.tri"))
    if not files:
        raise FileNotFoundError("Generate the triangle streams in out/ before importing.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Lacuna"
    scene.unit_settings.system = "METRIC"
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 840
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.frame_start,scene.frame_end = 1,FRAMES
    scene.render.filepath = "//frames/Lacuna_"
    scene.cycles.max_bounces = 5
    scene.cycles.volume_bounces = 1
    scene.cycles.use_denoising = False
    scene.cycles.use_preview_denoising = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    structure = collection(scene,"01 • Architecture")
    features = collection(scene,"02 • Water and furnishings")
    illum = collection(scene,"03 • Daylight")
    lamps = collection(scene,"04 • Lanterns")
    camera_group = collection(scene,"05 • Still cameras")
    tracking = collection(scene,"06 • Film cameras")
    library = {}
    for part in files:
        group = structure if part.stem in ("pillars","vaults","shores") else features
        if part.stem == "fountain":
            shape = fountain(part,group,library)
        else:
            shape = create_mesh(part,group,library)
        if part.stem == "skiff":
            skiff_motion(shape)
        fixtures(lamps,part.with_suffix(".lights"),shape)
    reservoir(features)
    daylight(illum,scene)
    atmosphere(illum)
    fill(illum,scene)
    cameras(camera_group)
    timeline(tracking,scene)
    finishing(scene)
    soundtrack(scene)
    # Explicit interpolation matters for the continuously rotating clockwork.
    # Blender inserts Bezier handles even on the two-key polar rotation curves.
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = "LINEAR"
            curve.update()
    scene.frame_set(385)
    setup_view(scene)
    bpy.context.preferences.filepaths.save_version = 0
    target = Path(sys.argv[sys.argv.index("--")+1]) if "--" in sys.argv else OUT/"Lacuna.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(target.resolve()),compress=True)
    print(f"Built {target.name} in {time.monotonic()-start:.1f} s", flush=True)


if __name__ == "__main__":
    main()
