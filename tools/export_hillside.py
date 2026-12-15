"""Export the phone scene from the generated Hillside.blend.
Run blender -b build/hillside/Hillside.blend -P tools/export_hillside.py
Lighting is projected from the architectural camera. Keep orbit angles small.
Output: a compact little-endian triangle stream, static and cutout light maps.
"""
import bpy
import struct
import json
import sys
import numpy as np
from pathlib import Path

out = Path(__file__).resolve().parents[1] / 'build' / 'mobile'
scene = bpy.context.scene
variant = scene.get('landscape')
catalog = json.loads((Path(__file__).resolve().parents[1]/'viewer/catalog.json').read_text(encoding='utf8'))
entry = next(item for item in catalog if item['id']==(variant or 'alpine'))
city_view = entry.get('collection')=='Cities'
if variant:
    out = out / variant
wide = scene.get('wide',False)
if wide: out = out / 'wide'
wide_extent = 42.24 if city_view else 34.56
span, rise = (wide_extent,30.72) if wide else (21.009,44.7)
out.mkdir(parents=True, exist_ok=True)
scene.frame_set(211)
if not variant and not wide and 'mesh-only' not in sys.argv:
    # Capture the moving blades in the gallery image before the static pass.
    scene.render.filepath=str(out/'thumbnail.png')
    bpy.ops.render.render(write_still=True)
camera = scene.camera
to_camera = camera.matrix_world.inverted()
objects = [ob for ob in scene.objects if ob.type == 'MESH' and ob.visible_camera]
# Camera coordinates in millimetres. Positive depth is towards the viewer.
# Render with the same parallel projection as the source, no hidden proxy box.
vertices = []
indices = []
lookup = {}


def vertex(v, kind):
    x, y, z = v
    k = (round(x*1000), round(y*1000), round((z+110)*1000), kind)
    if k not in lookup:
        lookup[k] = len(vertices)
        vertices.append(k)
    return lookup[k]


def triangle(a,b,c,kind):
    if min(v.x for v in (a,b,c)) > span*.51 or max(v.x for v in (a,b,c)) < -span*.51:
        return
    if min(v.y for v in (a,b,c)) > rise*.51 or max(v.y for v in (a,b,c)) < -rise*.51:
        return
    if any(max(abs(v.x),abs(v.y),abs(v.z+110))>32.76 for v in (a,b,c)):
        return
    indices.extend(vertex(v,kind) for v in (a,b,c))


for ob in objects:
    if ob.name.startswith('Rotor blade'):
        ob.hide_render = True
        continue
    data = ob.data
    group = ob.users_collection[0].name[:2]
    xf = to_camera @ ob.matrix_world
    if ob.name.startswith('Sloping meadow') and not city_view:
        # Subsample the broad ground grid; preserve the stepped path separately.
        def point(i,j):
            return xf @ data.vertices[i*341+j].co
        for i in range(0,220,4):
            for j in range(90,310,4):
                a,b,c,d = point(i,j),point(i+4,j),point(i+4,j+4),point(i,j+4)
                triangle(a,b,c,0)
                triangle(a,c,d,0)
        continue
    if ob.name.startswith('Falls'):
        # Encode normalised time from lip to impact in the fourth vertex slot.
        for tri in data.loop_triangles:
            for j in tri.vertices:
                indices.append(vertex(xf @ data.vertices[j].co, 100 + j % 65))
        continue
    if group not in ('02','03','04','09') and not ob.name.startswith('Garden step'):
        continue
    mat = data.materials[0].name
    if variant and mat == 'Bark':
        continue  # fine branches are already projected into the planted layers
    kind = {'PV cells':2,'Low iron glass':3,'Light':4,'Fjord':6,'Whitewater':6,'Spillway':7,'Foam':7}.get(mat,1)
    if kind == 6:
        continue  # water is sampled with the shoreline mask below
    if group=='03' and kind!=2:
        continue  # cell separators are baked into the panel material
    # Use the construction mesh: fillets, joinery and fabric shading are baked.
    if len(data.vertices) > 150 and not ob.name.startswith("Tailwater"):
        continue
    points = [xf @ v.co for v in data.vertices]
    for tri in data.loop_triangles:
        triangle(*(points[j] for j in tri.vertices),kind)
# The projected construction mesh fits one indexed 16-bit draw per camera.
if not 0<len(vertices)<=65535:
    raise ValueError('Keep fine details in the Cycles pass and simplify the mobile mesh')
with (out / 'villa.mesh').open('wb') as buf:
    buf.write(struct.pack('<4sII',b'FLX2',len(vertices),len(indices)))
    for item in vertices:
        buf.write(struct.pack('<hhhH',*item))
    buf.write(struct.pack('<%dH'%len(indices),*indices))
print('Villa',len(vertices),'vertices,',len(indices)//3,'triangles',flush=True)

# Separate crowns and flexible stems so a breeze can reveal the ground/sky behind them.
# Static geometry remains a holdout on the front pass, preserving all occlusion.
wind = {o for o in objects if not city_view and o.name.startswith((
    'Pine foliage','Crown clusters','Birch canopy','Woodland fringe','Wind •',
    'Ornamental grasses','Ground cover','Heather','Sedum & catmint','Boxwood'))}
print('Foliage',len(wind),[v.name for v in wind],flush=True)
# Construct a mobile canopy mesh from the nearest branches and grass in each cell.
# Smooth holes between leaves; the fine silhouette comes from the RGBA cutouts.
cols, rows = (192,172) if wide else (128,272)
depth = np.full((rows+1,cols+1), -40., dtype=np.float32)
for o in wind:
    coords = np.empty(len(o.data.vertices)*3, dtype=np.float32)
    o.data.vertices.foreach_get("co",coords)
    xf = np.asarray(to_camera @ o.matrix_world, dtype=np.float32)
    x,y,z = (xf[:3,:3] @ coords.reshape((-1,3)).T) + xf[:3,3:4]
    i = np.rint((x / span+.5)*cols).astype(int)
    j = np.rint((.5-y / rise)*rows).astype(int)
    mask = (i>=0)&(i<=cols)&(j>=0)&(j<=rows)
    np.maximum.at(depth,(j[mask],i[mask]),z[mask]+110)
depth = np.clip(depth,-31,31)
def neighbors(z):
    m = np.pad(z, 1, mode='edge')
    return (m[:-2,1:-1],m[2:,1:-1],m[1:-1,:-2],m[1:-1,2:],z)
for _ in range(3):
    depth = np.maximum.reduce(neighbors(depth))
for _ in range(6):
    depth = np.mean(neighbors(depth), axis=0)
with (out/'canopy.mesh').open('wb') as buf:
    buf.write(struct.pack('<HH', cols, rows))
    buf.write(np.rint(depth*4).astype(np.int8).tobytes())
# The first camera hit isolates the animated surface at each pixel, including
# coves outside the 32 m mesh. Cities add a green channel for moving leaves
# and cloth. Both effects share one depth test, lookup and texture unit.
water = entry.get('water',False)
if water or city_view:
    from mathutils.bvhtree import BVHTree
    vs, fs, response = [], [], []
    water_materials = {'Fjord':255,'Whitewater':255,'Seine':255,'Tagus':255,'Spillway':108,'Foam':54}
    for ob in objects:
        if ob in wind or ob.hide_render or ob.users_collection[0].name.startswith('08'):
            continue
        xf = to_camera @ ob.matrix_world
        base = len(vs)
        vs.extend(xf @ v.co for v in ob.data.vertices)
        fs.extend(tuple(base+i for i in f.vertices) for f in ob.data.polygons)
        wet = water_materials.get(ob.data.materials[0].name,0) if water else 0
        sway = round(255*ob.get('breeze',0)) if city_view else 0
        if sway == 255:
            # The first vertex of a flag is on the hoist. It can fly to either side.
            x = [p.x for p in vs[base:]]
            width = max(abs(u-x[0]) for u in x)
            for face in ob.data.polygons:
                offset = sum(abs(x[j]-x[0]) for j in face.vertices)/len(face.vertices)
                response.append((0,round(255*(offset/width)**.73)))
        else:
            value = (wet,sway) if city_view else wet
            response.extend([value]*len(ob.data.polygons))
    tree = BVHTree.FromPolygons(vs,fs)
    mask = np.zeros((1024,480,2) if city_view else (1024,480),dtype=np.uint8)
    for row in range(0 if city_view else 240,1024):
        for col in range(480):
            ray = (((col+.5)/480-.5)*span,(.5-(row+.5)/1024)*rise,0)
            index = tree.ray_cast(ray,(0,0,-1))[2]
            if index is not None: mask[row,col]=response[index]
    if variant == 'hydro':
        # Feather falling water and the impact pool separately. Otherwise the
        # scrolling texture picks up dark slivers of the dam at their edges.
        # Reserve a dry texel between the animated foam and open river.
        spray = np.zeros_like(mask,dtype=np.float32)
        for zone in (108,54):
            layer = (mask == zone).astype(np.float32)
            for _ in range(2):
                layer = np.minimum.reduce(neighbors(layer))
            for _ in range(10):
                layer = np.mean(neighbors(layer),axis=0)
            spray = np.maximum(spray,layer)
        interior = np.minimum.reduce(neighbors((mask==108)|(mask==54)))
        mask = np.where(mask==255,255,np.rint(108*spray*interior)).astype(np.uint8)
    if city_view:
        # A small transition around fine silhouettes lets a twig or the tip of
        # a flag travel a pixel beyond its resting outline. Avoid a hard seam.
        breeze = mask[:,:,1]
        halo = np.maximum.reduce(neighbors(breeze))
        mask[:,:,1] = np.maximum(breeze,np.rint(halo*.75).astype(np.uint8))
    filename = 'motion.mask' if city_view else 'water.mask'
    (out/filename).write_bytes(mask.tobytes())
    print(filename, 'pixels', np.count_nonzero(mask),flush=True)
    del vs, fs, tree, response

if 'mesh-only' in sys.argv or (wide and city_view):
    sys.exit(0)

for shape in bpy.data.shape_keys:
    if shape.animation_data:
        for curve in shape.animation_data.drivers:
            curve.mute=True
        for block in shape.key_blocks[1:]:
            block.value=0.
# The two orthographic city views differ only in crop. Render the union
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
for front in (False, True):
    if front and not wind:
        break
    for o in objects:
        o.visible_camera = front or o not in wind
        o.is_holdout = front and o not in wind
    scene.render.film_transparent = front
    scene.render.image_settings.color_mode = 'RGBA' if front else 'RGB'
    for name, frame in [('evening',211),('day',151),('night',1),('dawn',79),('dusk',235)]:
        scene.frame_set(frame)
        scene.render.filepath=str(out/(('wind_' if front else 'hill_')+name+'.png'))
        bpy.ops.render.render(write_still=True)
