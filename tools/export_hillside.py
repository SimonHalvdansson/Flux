"""Export the phone scene from the generated Hillside.blend.
Run blender -b build/hillside/Hillside.blend -P tools/export_hillside.py
Lighting is projected from the architectural camera. Keep orbit angles small.
Output: a compact little-endian triangle stream, static and cutout light maps.
"""
import bpy
import struct
import sys
import numpy as np
from pathlib import Path
from mathutils import Vector

out = Path(__file__).resolve().parents[1] / 'build' / 'mobile'
scene = bpy.context.scene
variant = scene.get('landscape')
if variant:
    out = out / variant
wide = scene.get('wide',False)
if wide: out = out / 'wide'
span, rise = (34.56,30.72) if wide else (21.009,44.7)
out.mkdir(parents=True, exist_ok=True)
scene.frame_set(211)
camera = scene.camera
to_camera = camera.matrix_world.inverted()
objects = [ob for ob in scene.objects if ob.type == 'MESH']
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
    if max(abs(v.z + 110) for v in (a,b,c)) > 32:
        return
    indices.extend(vertex(v,kind) for v in (a,b,c))


for ob in objects:
    if ob.name.startswith('Rotor blade'):
        ob.hide_render = True
        continue
    data = ob.data
    group = ob.users_collection[0].name[:2]
    xf = to_camera @ ob.matrix_world
    if ob.name.startswith('Sloping meadow'):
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
    kind = {'PV cells':2,'Low iron glass':3,'Light':4,'Fjord':6,'Spillway':7,'Foam':7}.get(mat,1)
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
with (out / 'villa.mesh').open('wb') as buf:
    buf.write(struct.pack('<4sII',b'FLX1',len(vertices),len(indices)))
    for item in vertices:
        buf.write(struct.pack('<hhhH',*item))
    buf.write(struct.pack('<%dI'%len(indices),*indices))
print('Villa',len(vertices),'vertices,',len(indices)//3,'triangles',flush=True)

# Separate crowns and flexible stems so a breeze can reveal the ground/sky behind them.
# Static geometry remains a holdout on the front pass, preserving all occlusion.
wind = {o for o in objects if o.name.startswith((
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
# Trace the architectural camera through the shoreline once at export time.
# This also covers the distant coves and the foreground beyond the 32 m mesh.
if variant in ('beacon','hydro','wind'):
    from mathutils.bvhtree import BVHTree
    vs, fs, wet = [], [], []
    for ob in objects:
        if ob in wind or ob.hide_render or ob.users_collection[0].name.startswith('08'):
            continue
        xf = to_camera @ ob.matrix_world
        base = len(vs)
        vs.extend(xf @ v.co for v in ob.data.vertices)
        fs.extend(tuple(base+i for i in f.vertices) for f in ob.data.polygons)
        kind = {'Fjord':255,'Spillway':108,'Foam':108}.get(ob.data.materials[0].name,0)
        wet.extend([kind]*len(ob.data.polygons))
    tree = BVHTree.FromPolygons(vs,fs)
    mask = np.zeros((1024,480),dtype=np.uint8)
    for row in range(240,1024):
        for col in range(480):
            ray = (((col+.5)/480-.5)*span,(.5-(row+.5)/1024)*rise,0)
            index = tree.ray_cast(ray,(0,0,-1))[2]
            if index is not None: mask[row,col]=wet[index]
    (out/'water.mask').write_bytes(mask.tobytes())
    print('Water pixels',np.count_nonzero(mask),flush=True)
    del vs, fs, tree, wet

if 'mesh-only' in sys.argv:
    sys.exit(0)

for shape in bpy.data.shape_keys:
    if shape.animation_data:
        for curve in shape.animation_data.drivers:
            curve.mute=True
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
    for o in objects:
        o.visible_camera = front or o not in wind
        o.is_holdout = front and o not in wind
    scene.render.film_transparent = front
    scene.render.image_settings.color_mode = 'RGBA' if front else 'RGB'
    for name, frame in [('evening',211),('day',151),('night',1),('dawn',79),('dusk',235)]:
        scene.frame_set(frame)
        scene.render.filepath=str(out/(('wind_' if front else 'hill_')+name+'.png'))
        bpy.ops.render.render(write_still=True)
