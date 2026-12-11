"""Create an editable static edition of Lacuna from the film's triangle streams.

Run from the repository after generating the world:
    blender -b -t 2 -P tools/blender_scene.py

All mesh data, cameras, lights and shaders are stored inside out/Lacuna.blend.
Requires Blender 4.3+ with NumPy (included in the official Blender distribution).
"""
from pathlib import Path
import math
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
sys.path.insert(0, str(ROOT))
from world.geo import kinds
from world.vaults import SKYLIGHTS

# The packed 76-byte Face in renderer/world.h, emitted by world/geo.py
FACE = np.dtype([("position", "<f4", (3, 3)), ("normal", "<f4", (3, 3)),
                 ("kind", "u1"), ("color", "u1", (3,))])
PIGMENT = "Pigment"
SHOT_TIME = 8.0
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


def textured_normal(tree, bsdf, scale, detail, distance, strength, previous=None, y=-230):
    coord = node(tree, "TexCoord", -1030, y)
    noise = node(tree, "TexNoise", -790, y)
    tree.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    noise.inputs["Roughness"].default_value = .46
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
        geo = node(tree, "NewGeometry", -1230, 480)
        noise = node(tree, "TexNoise", -980, 480)
        noise.inputs["Scale"].default_value = 1.8
        noise.inputs["Detail"].default_value = 5
        noise.inputs["Roughness"].default_value = .58
        tree.links.new(geo.outputs["Position"], noise.inputs["Vector"])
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
        textured_normal(tree, shader, 13, 3, .035, .66)
    tree.links.new(color, shader.inputs["Base Color"])
    return m


def exact_weld(points):
    """Match only identical coordinates. Pigment and normal seams stay per corner."""
    points = np.ascontiguousarray(points.reshape(-1, 3))
    points[points == 0] = 0  # Canonicalize signed zero.
    key = points.view(np.dtype("V12")).ravel()
    unique, ix = np.unique(key, return_inverse=True)
    return unique.view("<f4").reshape(-1,3), ix.ravel().astype(np.int32)


def create_mesh(path, group, library):
    if path.stat().st_size % FACE.itemsize:
        raise ValueError(f"{path} is truncated")
    src = np.memmap(path, dtype=FACE, mode="r")
    name = NAMES.get(path.stem, path.stem.title())
    # Omit only collapsed faces such as those at the poles of spheres.
    points = src["position"]
    geom = np.cross(points[:,1]-points[:,0], points[:,2]-points[:,0])
    valid = np.any(geom != 0, axis=1)
    n = int(valid.sum())
    if not n:
        raise ValueError(f"{path} has no drawable faces")
    mesh = bpy.data.meshes.new(name)
    verts, corners = exact_weld(points[valid])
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


def skiff_pose(obj):
    # renderer/world.h applies the local Y rotation first, then X and Z.
    t = SHOT_TIME
    yaw = -.71 + .04*math.sin(t*.49)
    roll = .022*math.sin(t*1.94)
    tilt = .012*math.sin(t*2.4)
    offset = (-8.1 + .066*math.sin(t*.83), -16.95 + .055*math.cos(.5*t),
              .021*math.sin(t*1.82))
    obj.matrix_world = (Matrix.Translation(offset) @ Matrix.Rotation(yaw,4,"Z")
                        @ Matrix.Rotation(tilt,4,"X") @ Matrix.Rotation(-roll,4,"Y"))


def reservoir(group):
    mesh = bpy.data.meshes.new("Reservoir")
    mesh.from_pydata([(-31,-47,0), (31,-47,0), (31,47,0), (-31,47,0)], [], [(0,1,2,3)])
    m, tree, shader = surface("Reservoir • ripples", .052)
    m.diffuse_color = (.018, .15, .16, 1)
    shader.inputs["Base Color"].default_value = (.008,.088,.08,1)
    shader.inputs["IOR"].default_value = 1.333
    shader.inputs["Coat Weight"].default_value = .4
    shader.inputs["Coat Roughness"].default_value = .065
    long_wave = textured_normal(tree, shader, 1.45, 2.4, .041, .46, y=250)
    short_wave = textured_normal(tree, shader, 6.7, 1.4, .008, .29, previous=long_wave)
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
    mist.inputs["Density"].default_value = .015
    mist.inputs["Anisotropy"].default_value = .3
    tree.links.new(mist.outputs["Volume"],out.inputs["Volume"])
    mesh.materials.append(m)
    obj = add_object(group, mesh)
    obj.display_type = "WIRE"
    obj.hide_viewport = True


def cameras(group, scene):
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
        if i == 1:
            scene.camera = cam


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

This file is an editable still of the film set, with the skiff at eight seconds.
Use Numpad 0 to leave the camera and Shift + ` to fly. Press Shift + Alt + Z
to toggle overlays. Select a camera in the Outliner and use Ctrl + Numpad 0
to make it active. The scene uses metres and the water surface is at Z = 0.

The Solid viewport displays the Pigment attribute directly. Render with F12
for the Blender interpretation of the sunlight, haze and water. For a faster
render, switch off the Mist object's camera icon in the Outliner. Enable
Cycles denoising if your installation includes Open Image Denoise.

Each part has an editable mesh with per-corner color and normals. Material
slots separate the surface types. All data is local to this file.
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
    scene.render.fps = 24
    scene.render.filepath = "//Nave.png"
    scene.cycles.samples = 64
    scene.cycles.max_bounces = 5
    scene.cycles.volume_bounces = 1
    scene.cycles.use_denoising = False
    scene.cycles.use_preview_denoising = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .38
    structure = collection(scene,"01 • Architecture")
    features = collection(scene,"02 • Water and furnishings")
    illum = collection(scene,"03 • Daylight")
    lamps = collection(scene,"04 • Lanterns")
    camera_group = collection(scene,"05 • Cameras")
    library = {}
    for part in files:
        group = structure if part.stem in ("pillars","vaults","shores") else features
        shape = create_mesh(part,group,library)
        if part.stem == "skiff":
            skiff_pose(shape)
        fixtures(lamps,part.with_suffix(".lights"),shape)
    reservoir(features)
    daylight(illum,scene)
    atmosphere(illum)
    cameras(camera_group, scene)
    setup_view(scene)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "Lacuna.blend"),compress=True)
    print(f"Built Lacuna.blend in {time.monotonic()-start:.1f} s", flush=True)


if __name__ == "__main__":
    main()
