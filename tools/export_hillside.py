"""Export the phone scene from the generated Hillside.blend.
Run blender -b build/hillside/Hillside.blend -P tools/export_hillside.py
Lighting is projected from the architectural camera. Keep orbit angles small.
Output: compact perspective depth grids, static and cutout light maps.
"""
import bpy
import struct
import sys
import numpy as np
from pathlib import Path
from math import radians, cos, sin
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out = Path(__file__).resolve().parents[1] / 'build' / 'mobile'
scene = bpy.context.scene
variant = scene.get('landscape')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_memory import patiently
from scene_cache import catalog
entry = next(item for item in catalog() if item['id']==(variant or 'alpine'))
city_view = entry.get('collection')=='Cities'
if city_view:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from model_layers import HAZY_WATER, layer as model_layer
if variant:
    out = out / variant
wide = scene.get('wide',False)
if wide: out = out / 'wide'
coverage = scene['coverage']
wide_extent = 42.24 if city_view else 34.56
span, rise = (wide_extent,30.72) if wide else (21.009,44.7)
span *= coverage
rise *= coverage
out.mkdir(parents=True, exist_ok=True)
scene.frame_set(211)
if not variant and not wide and 'mesh-only' not in sys.argv:
    # Capture the moving blades in the gallery image before the static pass.
    scene.render.filepath=str(out/'thumbnail.png')
    patiently(bpy.ops.render.render, write_still=True)
camera = scene.camera
to_camera = camera.matrix_world.inverted()
assert camera.data.type == 'PERSP' and camera.data.sensor_fit == 'VERTICAL'
focal = rise * camera.data.lens / camera.data.sensor_height
assert abs(focal - entry['perspectiveDistance']) < .001
objects = [ob for ob in scene.objects if ob.type == 'MESH' and ob.visible_camera]
actors = {ob for ob in scene.objects if ob.get('actor')}
for ob in objects:
    if ob.name.startswith('Rotor blade'):
        ob.hide_render = True


def neighbors(z):
    m = np.pad(z, 1, mode='edge')
    return (m[:-2,1:-1],m[2:,1:-1],m[1:-1,:-2],m[1:-1,2:],z)


# Separate crowns and flexible stems so a breeze can reveal the ground/sky behind them.
# Static geometry remains a holdout on the front pass, preserving all occlusion.
wind = {o for o in objects if not city_view and o.name.startswith((
    'Pine foliage','Crown clusters','Birch canopy','Woodland fringe','Wind •',
    'Ornamental grasses','Ground cover','Heather','Sedum & catmint','Boxwood'))}
if wind:
    # Nearest leaves in each cell. The matte supplies the fine silhouette.
    cols, rows = (192,172) if wide else (128,272)
    depth = np.full((rows+1,cols+1), 500., dtype=np.float32)
    for o in wind:
        coords = np.empty(len(o.data.vertices)*3, dtype=np.float32)
        o.data.vertices.foreach_get('co',coords)
        xf = np.asarray(to_camera @ o.matrix_world, dtype=np.float32)
        x,y,z = (xf[:3,:3] @ coords.reshape((-1,3)).T) + xf[:3,3:4]
        scale = focal / np.maximum(-z,.01)
        i = np.rint((x * scale / span+.5)*cols).astype(int)
        j = np.rint((.5-y * scale / rise)*rows).astype(int)
        mask = (z < -.1)&(i>=0)&(i<=cols)&(j>=0)&(j<=rows)
        np.minimum.at(depth,(j[mask],i[mask]),-z[mask])
    for _ in range(3):
        depth = np.minimum.reduce(neighbors(depth))
    for _ in range(6):
        depth = np.mean(neighbors(depth), axis=0)
    with (out/'canopy.mesh').open('wb') as buf:
        buf.write(struct.pack('<HH', cols, rows))
        buf.write(np.rint(depth*50).astype('<u2').tobytes())

# Use the same rays for the moving surfaces and mesh. The first hit on
# static geometry stays behind separate leaves and atmospheric effects.
water = entry.get('water',False)
hydro = variant == 'hydro'
if hydro:
    # All three spillways share the dam's transform. Undo its move and
    # scale about the waterline before measuring the fall in model space.
    falls = next(o for o in objects if o.name == 'Falls')
    to_falls = (to_camera @ falls.matrix_world).inverted()
water_materials = {'Fjord':255,'Whitewater':255,'Seine':255,'Tagus':255,'Spillway':108,'Foam':54}
if city_view:
    water_materials.update(dict.fromkeys(HAZY_WATER,255))
if variant == 'barcelona':
    # Its sea has a material of its own, with foam and glints lying on it.
    water_materials.update(dict.fromkeys(('Mediterranean','Sea foam','Reflection of the sun'),255))
vs, fs, response = [], [], []
for ob in objects:
    if ob in wind or ob in actors or ob.hide_render:
        continue
    # The original landscape reserves collection 08 for hazy ridgelines.
    # City artists also use that number for streets, quays and even the
    # Ebro. Only omit objects painted into the skyline in those groups.
    if ob.users_collection[0].name.startswith('08') and (
            not city_view or model_layer(variant, ob) == 'sky'):
        continue
    xf = to_camera @ ob.matrix_world
    base = len(vs)
    vs.extend(xf @ v.co for v in ob.data.vertices)
    fs.extend(tuple(base+i for i in f.vertices) for f in ob.data.polygons)
    material = ob.data.materials[0].name
    wet = water_materials.get(material,0) if water else 0
    sway = round(255*ob.get('breeze',0)) if city_view else 0
    if sway == 255:
        # The first vertex of a flag is on the hoist.
        x = [p.x for p in vs[base:]]
        width = max(abs(u-x[0]) for u in x)
        for face in ob.data.polygons:
            offset = sum(abs(x[j]-x[0]) for j in face.vertices)/len(face.vertices)
            response.append((0,round(255*(offset/width)**.73),False))
    else:
        value = (wet,sway,material in ('PV cells','Low iron glass'))
        response.extend([value]*len(ob.data.polygons))
tree = BVHTree.FromPolygons(vs,fs)
del vs, fs


def ray(x,y):
    return tree.ray_cast((0,0,0),((x-.5)*span,(.5-y)*rise,-focal))


# FLX4 omits the redundant XY and triangle stream: Android reconstructs
# the reference rays from the regular grid. The high bit flags glazing.
nx, ny = (216,156) if wide else (112,232)
depths = np.empty((ny+1,nx+1),dtype='<u2')
for row in range(ny+1):
    for col in range(nx+1):
        hit, _, index, _ = ray(col/nx,row/ny)
        depth = -hit.z if hit is not None else 500.
        # FLX4's city shader has zero displacement at and beyond its
        # 500 m sky plane. Encode that limit before applying the glazing
        # bit, even when a long lens sees farther streets (Nyhavn).
        if city_view and depth > 500.:
            depth = 500.
        code = round(depth * 50)
        if not 0 < code <= 32767:
            raise ValueError(f'Outside the mobile depth range at {col},{row}: {depth}')
        if index is not None and response[index][2]:
            code |= 0x8000
        depths[row,col] = code
# The turbine shader and fallback still need the exact eye and look direction
# in the same horizontal, forward, elevation axes as the CSV hub tables.
yaw = radians(36)
right = Vector((cos(yaw),-sin(yaw),0))
along = Vector((sin(yaw),cos(yaw),0))
eye = camera.location
look = camera.matrix_world.to_3x3() @ Vector((0,0,-1))
with (out/'villa.mesh').open('wb') as buf:
    buf.write(struct.pack('<4sHH8f',b'FLX4',nx,ny,span,rise,focal,eye.dot(right),
                          eye.dot(along),eye.z,look.dot(along),-look.z))
    buf.write(depths.tobytes())
print('Grid',nx,ny,'lens',focal,'coverage',span,rise,flush=True)

if actors:
    route = [to_camera @ Vector(scene['actor_'+key]) for key in ('start','center','end')]
    # The deck railing and masonry sit in front of the moving lane. Classify
    # first hits against this vertical plane even when the bus is out of view.
    normal = (route[2]-route[0]).cross(to_camera.to_3x3() @ Vector((0,0,1)))
    normal /= normal.dot(route[0])

if water or city_view:
    pins = scene.get('tower_pins')
    channels = 3 if city_view and (actors or pins is not None) else 2 if city_view or hydro else 1
    mask = np.zeros((1024,480,channels),dtype=np.uint8)
    for row in range(1024):
        for col in range(480):
            hit, _, index, _ = ray((col+.5)/480,(row+.5)/1024)
            if index is None:
                continue
            wet,sway,_ = response[index]
            mask[row,col,0] = wet
            if city_view:
                mask[row,col,1] = sway
                if actors and normal.dot(hit) < 1.:
                    mask[row,col,2] = 255
            elif hydro and wet == 108:
                # Gravity accelerates each sheet. Recover its normalized flight
                # time from the 7.16 m fall, reserving 255 for the impact pool.
                height = (to_falls @ hit).z
                mask[row,col,1] = round(1+253*min(1.,max(0.,(5.26-height)/7.16)**.5))
            elif hydro and wet == 54:
                mask[row,col,1] = 255
    if pins is not None:
        # A lit rivet is smaller than a mask texel. Test the actual position
        # against the first hit, so pins on the far side don't shine through.
        for i in range(0,len(pins),3):
            p = to_camera @ Vector(pins[i:i+3])
            x,y = .5 - p.x*focal/(p.z*span), .5 + p.y*focal/(p.z*rise)
            if 0 <= x < 1 and 0 <= y < 1:
                hit = ray(x,y)[0]
                if hit is not None and hit.z - p.z < .5:
                    mask[int(y*1024),int(x*480),2] = 255
        print('Visible tower lights',np.count_nonzero(mask[:,:,2]),flush=True)
    if hydro:
        # Keep one dry texel between falling spray and the rippled river.
        wet = mask[:,:,0]
        spray = np.zeros_like(wet,dtype=np.float32)
        for zone in (108,54):
            layer = (wet == zone).astype(np.float32)
            for _ in range(2):
                layer = np.minimum.reduce(neighbors(layer))
            for _ in range(10):
                layer = np.mean(neighbors(layer),axis=0)
            spray = np.maximum(spray,layer)
        interior = np.minimum.reduce(neighbors((wet==108)|(wet==54)))
        mask[:,:,0] = np.where(wet==255,255,np.rint(108*spray*interior)).astype(np.uint8)
    if city_view:
        # Feather fine silhouettes by a texel.
        breeze = mask[:,:,1]
        halo = np.maximum.reduce(neighbors(breeze))
        mask[:,:,1] = np.maximum(breeze,np.rint(halo*.75).astype(np.uint8))
    filename = 'motion.mask' if city_view else 'water.mask'
    (out/filename).write_bytes(mask.tobytes())
    print(filename, 'pixels', np.count_nonzero(mask),flush=True)
del tree, response

if 'mesh-only' in sys.argv or (wide and city_view):
    sys.exit(0)

for shape in bpy.data.shape_keys:
    if shape.animation_data:
        for curve in shape.animation_data.drivers:
            curve.mute=True
        for block in shape.key_blocks[1:]:
            block.value=0.
# The two city views differ only in crop. Render the union
# once and sample its centre in portrait or the full width in landscape.
# Both depth meshes and shorelines retain the original camera coordinates.
if city_view:
    scene.render.resolution_x=round(scene.render.resolution_y*wide_extent/44.7)
scene.render.resolution_percentage = 100
scene.render.image_settings.color_depth='8'
prefs=bpy.context.preferences.addons['cycles'].preferences
if 'OPTIX' in {d[0] for d in prefs.get_device_types(bpy.context)}:
    prefs.compute_device_type='OPTIX'
    prefs.refresh_devices()
    for device in prefs.devices:
        device.use = device.type=='OPTIX'
        if device.use:
            scene.cycles.device='GPU'
phases = [('evening',211),('day',151),('night',1),('dawn',79),('dusk',235)]

if actors:
    # A small transparent render for each exposure. Keep the environment
    # visible in reflections, and let the sea cut the hull at the waterline.
    render = scene.render
    points = [(to_camera @ ob.matrix_world) @ v.co
              for ob in actors if ob.type == 'MESH' for v in ob.data.vertices]
    # Include the entire wake, even the part outside the resting portrait crop.
    original_width = render.resolution_x
    required = max(abs(focal*p.x/p.z) for p in points)*2+.4
    render.resolution_x = max(original_width, round(required*render.resolution_y/rise))
    width = rise*render.resolution_x/render.resolution_y
    xs = [.5-focal*p.x/(p.z*width) for p in points]
    ys = [.5-focal*p.y/(p.z*rise) for p in points]
    render.use_border = True
    render.use_crop_to_border = False
    render.border_min_x, render.border_max_x = max(0,min(xs)-.01), min(1,max(xs)+.01)
    render.border_min_y, render.border_max_y = max(0,min(ys)-.01), min(1,max(ys)+.01)
    render.film_transparent = True
    render.image_settings.color_mode = 'RGBA'
    for ob in objects:
        ob.is_holdout = ob.name == 'Open sea'
        ob.visible_camera = ob in actors or ob.is_holdout
    for name, frame in phases:
        scene.frame_set(frame)
        render.filepath=str(out/('actor_'+name+'.png'))
        patiently(bpy.ops.render.render, write_still=True)
    render.use_border = False
    render.resolution_x = original_width
    # The same world-space path is used in the GLB. Store positive distances
    # for the Android camera so the vehicle changes scale during its journey.
    values = [coord for p in route for coord in (p.x,p.y,-p.z)]
    (out/'actor.path').write_bytes(struct.pack('<13f', *values, scene['actor_seconds'], width, rise, focal))
    for ob in actors:
        ob.hide_render = True

for front in (False, True):
    if front and not wind:
        break
    for o in objects:
        o.visible_camera = front or o not in wind
        o.is_holdout = front and o not in wind
    scene.render.film_transparent = front
    scene.render.image_settings.color_mode = 'RGBA' if front else 'RGB'
    samples = scene.cycles.samples
    for name, frame in phases:
        # In a city the denoiser gets by with fewer samples while the sun or the bright sky lights everything.
        scene.cycles.samples = min(samples, 32) if city_view and name != 'night' else samples
        scene.frame_set(frame)
        scene.render.filepath=str(out/(('wind_' if front else 'hill_')+name+'.png'))
        patiently(bpy.ops.render.render, write_still=True)
