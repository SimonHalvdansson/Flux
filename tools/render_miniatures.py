"""Flux dashboard artwork. Blender 5.2, no external assets.
blender -b -t 6 --factory-startup -P tools/render_miniatures.py -- oven washer car
Use tools/pack_miniatures.py to convert the transparent renders to Android drawables.
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

OUT = Path(__file__).resolve().parents[1] / "build" / "miniatures"
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 36
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
# Use the local GPU if OptiX is available. No preferences saved.
cycles = bpy.context.preferences.addons['cycles'].preferences
if 'OPTIX' in {d[0] for d in cycles.get_device_types(bpy.context)}:
    cycles.compute_device_type = 'OPTIX'
    cycles.refresh_devices()
    for device in cycles.devices:
        device.use = device.type == 'OPTIX'
        if device.use:
            scene.cycles.device = 'GPU'

materials = {}


def material(color, metal=0., gloss=.5, glow=0.):
    key = color, metal, gloss, glow
    if key in materials:
        return materials[key]
    m = bpy.data.materials.new(color)
    m.use_nodes = True
    node = m.node_tree.nodes.get('Principled BSDF')
    rgb = [(v / 255.) ** 2.2 for v in bytes.fromhex(color)] + [1.]
    node.inputs['Base Color'].default_value = rgb
    node.inputs['Metallic'].default_value = metal
    node.inputs['Roughness'].default_value = gloss
    if glow:
        node.inputs['Emission Color'].default_value = rgb
        node.inputs['Emission Strength'].default_value = glow
    materials[key] = m
    return m


def finish(obj, mat, bevel=0):
    obj.data.materials.append(material(mat) if isinstance(mat, str) else mat)
    if bevel:
        edge = obj.modifiers.new('Soft edges', 'BEVEL')
        edge.width = bevel
        edge.segments = 4
        edge.harden_normals = True
        obj.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    return obj


def block(pos, size, mat, bevel=.022, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.data.transform(Matrix.Diagonal(Vector((*size, 1))))
    obj.rotation_euler = rotation
    return finish(obj, mat, bevel)


def spindle(a, b, r, top, mat, bevel=.01, sides=32):
    d = Vector(b) - Vector(a)
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r, radius2=top,
                                    depth=d.length, location=Vector(a) + d / 2)
    obj = bpy.context.object
    obj.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return finish(obj, mat, bevel)


def ellipsoid(pos, scale, mat, detail=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1, location=pos)
    obj = bpy.context.object
    obj.scale = scale
    return finish(obj, mat)


def light(pos, target, color, power, width):
    bpy.ops.object.light_add(type='AREA', location=pos)
    obj = bpy.context.object
    obj.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    obj.data.color = color
    obj.data.energy = power
    obj.data.shape = 'DISK'
    obj.data.size = width


def setup(width, height, span, target, eye, ambient):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    bpy.ops.object.camera_add(location=Vector(target) + Vector(eye))
    scene.camera = cam = bpy.context.object
    cam.rotation_euler = (-Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = span
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (*ambient, 1.)


def appliance(name):
    # Three duration illustrations, each framed for a square button icon.
    car = name == 'car'
    setup(360, 360, 4.62 if car else 4.05, (0, 0, .85 if car else 1.35),
          (5, -9, 5) if car else (4, -9, 4), (.64, .73, 1.))
    light((-4, -4, 6), (0, 0, 1), (1, .82, .69), 890, 4)
    light((2, 4, 5), (0, 0, 1), (.67, .82, 1), 950, 3)
    bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, 0))
    bpy.context.object.is_shadow_catcher = True
    white = material('e6eaff', .18, .25)
    dark = material('191936', .18, .28)
    glass = material('253564', .46, .12)
    steel = material('b3bbdd', .64, .18)
    amber = material('ff9723', glow=3.)
    if car:
        mint = material('34ccc1', .28, .21)
        block((0, 0, .76), (2.11, 3.8, .91), mint, .38)
        block((0, .19, 1.28), (1.85, 2.48, 1.07), glass, .49)
        block((0, .19, 1.763), (1.34, 1.8, .12), mint, .06)
        block((0, -1.89, .62), (1.18, .09, .26), dark, .045)
        for side in (-1, 1):
            block((side*.919, .3, 1.33), (.08, .095, .36), dark, .033)
            block((side*1.05, -.64, 1.25), (.31, .21, .17), mint, .08)
            block((side*.654, -1.838, .914), (.47, .116, .174), amber, .055)
            for y in (-1.13, 1.13):
                def wheel(x1, x2, radius, mat):
                    spindle((x1*side, y, .44), (x2*side, y, .44), radius, radius, mat, .041, 48)
                wheel(.72, 1.12, .44, '17172c')
                wheel(1.12, 1.16, .264, steel)
                wheel(1.16, 1.19, .135, dark)
        return
    block((0, 0, 1.37), (2.13, 1.93, 2.7), white, .145)
    block((0, -.96, 2.32), (1.99, .082, .48), dark if name == 'oven' else white, .04)
    block((0, -.992, 2.32), (.66, .068, .26), dark)
    for i in range(3):
        block((i*.125-.125, -1.026, 2.32), (.08, .036, .063), amber, .009)
    for x in (-.66, .66):
        spindle((x, -1., 2.32), (x, -1.123, 2.32), .15, .15, steel, .032)
    if name == 'oven':
        block((0, -.995, 1.15), (1.96, .122, 1.74), dark, .06)
        block((0, -1.07, 1.01), (1.62, .069, 1.13), '733248', .031)
        for z in (.66, .95, 1.26):
            block((0, -1.115, z), (1.54, .043, .039), amber)
        block((0, -1.162, 1.79), (1.79, .17, .14), steel, .055)
        block((0, 0, 2.721), (1.95, 1.72, .06), dark)
        for x in (-.46, .46):
            for y in (-.4, .4):
                spindle((x, y, 2.75), (x, y, 2.765), .347, .347, '535273')
                spindle((x, y, 2.765), (x, y, 2.775), .30, .30, dark)
    else:
        for y, r, mat in [(1.045, .887, steel), (1.125, .759, dark), (1.17, .613, glass)]:
            spindle((0, -.95, 1.155), (0, -y, 1.155), r, r, mat, .047, 64)
        ellipsoid((0, -1.161, 1.155), (.545, .105, .545), material('384a83', .46, .16), 4)


for name in sys.argv[sys.argv.index('--')+1:]:
    appliance(name)
    scene.render.filepath = str(OUT / (name+'.png'))
    bpy.ops.render.render(write_still=True)
    if name in ('oven', 'washer', 'car'):
        # Feather the shadow catcher to transparent before the edge of the icon.
        icon = bpy.data.images.load(scene.render.filepath)
        w, h = icon.size
        pixels = np.array(icon.pixels[:], dtype=np.float32).reshape(h, w, 4)
        y, x = np.mgrid[:h, :w]
        distance = ((x / w - .5) / .49)**2 + ((y / h - .24) / .24)**2
        opacity = np.clip((1 - distance) * 1.5, 0, 1)
        alpha = pixels[:, :, 3]
        alpha[alpha < .8] *= opacity[alpha < .8] * .72
        icon.pixels.foreach_set(pixels.ravel())
        icon.save()
