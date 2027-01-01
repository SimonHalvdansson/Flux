"""Blender background exporter. See viewer/README.md.

Batch evaluated primitives by material, preserving bevels, procedural planting,
the camera, and original material inputs. No dependencies beyond Blender.
"""
import bpy
import json
import lzma
import math
import numpy as np
from pathlib import Path
import struct
import sys
from collections import defaultdict
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
site = scene.get('landscape', 'alpine')
wide = scene.get('wide', False)
city = scene.get('city_view', False)
sys.path.insert(0, str(root/'tools'))
from scene_cache import CACHE as cache
from scene_paths import art
cache.mkdir(exist_ok=True, parents=True)
target = cache / (site + ('-wide' if wide else '') + '.glb.xz')
evening = 211
frames = (1,61,79,151,evening,235,253,289)
scene.frame_set(evening)
deps = bpy.context.evaluated_depsgraph_get()
# Right-handed Y up. Keep world distances in metres.
def world(p):
    return [p[0], p[2], -p[1]]

cam = scene.camera
assert cam.data.type == 'PERSP' and cam.data.sensor_fit == 'VERTICAL'
coverage = scene['coverage']
span = [42.24 if city else 34.56,30.72] if wide else [21.009,44.7]
span = [v*coverage for v in span]
focal = span[1]*cam.data.lens/cam.data.sensor_height
# The camera may sit well behind the reference plane. Orbit around the
# neighbourhood at the centre of the site instead of a point in mid-air.
axis = cam.matrix_world.to_3x3() @ Vector((0,0,-1))
subject = Vector(scene.get('orbit_target', (0,0,3.76)))
distance = max(24., (subject-cam.location).dot(axis))
info = dict(eye=world(cam.location), target=world(cam.location+axis*distance),
            span=span, focal=focal, coverage=coverage, timeline=[], lights=[])
if 'actor_seconds' in scene:
    info['vehicle'] = dict(path=[world(scene['actor_'+k]) for k in ('start','center','end')],
                           seconds=scene['actor_seconds'])
sun = next(o for o in scene.objects if o.type=='LIGHT' and o.data.type=='SUN')
# The solar disc sits below the horizon outside dawn and evening. Its mesh
# is batched at the evening position, so export motion relative to that pose.
disc = scene.objects.get('Afterglow')
if disc:
    sunset = disc.matrix_world.translation.copy()
# Retain the animated emission gradients when orbiting outside the projector.
atmosphere = {}
airlight = {}
emitters = {}
opacities = {}
lamps = [(ob,[]) for ob in scene.objects
         if ob.type=='LIGHT' and ob!=sun and not ob.get('actor')]
for mat in bpy.data.materials:
    if mat.node_tree and (bs:=mat.node_tree.nodes.get('Principled BSDF')):
        emitters[mat.name] = (bs.inputs['Emission Color'],bs.inputs['Emission Strength'],[])
        opacities[mat.name] = (bs.inputs['Alpha'],[])
    if mat.name == 'Sky gradient' or mat.name.startswith('Range '):
        nodes = mat.node_tree.nodes
        ramp = nodes.get('Color Ramp')
        # A rock's noise ramp supplies albedo, not an emissive sky gradient.
        if ramp and any(link.from_socket.name=='Z' for link in ramp.inputs[0].links):
            atmosphere[mat.name] = (ramp.color_ramp.elements, [])
        else:
            mix = nodes.get('Mix Shader')
            if mix and mix.inputs[2].is_linked:
                light = mix.inputs[2].links[0].from_node
                if light.type=='EMISSION':
                    airlight[mat.name] = (light.inputs[0], mix.inputs[0].default_value, [])
for frame in frames:
    scene.frame_set(frame)
    # Rooms, navigation lights and the solar receiver have different daily
    # curves. Some switch off exactly at the export frame.
    for lamp, powers in lamps:
        powers.append(lamp.data.energy * 2**lamp.data.exposure)
    for socket, values in opacities.values():
        values.append(socket.default_value)
    for color, strength, values in emitters.values():
        tint = color.default_value
        if color.is_linked and color.links[0].from_node.type=='VALTORGB':
            tint = color.links[0].from_node.color_ramp.evaluate(.5)
        values.append([v*strength.default_value for v in tint[:3]])
    for elements, colors in atmosphere.values():
        colors.append([list(stop.color)[:3] for stop in elements])
    for socket, _, colors in airlight.values():
        colors.append(list(socket.default_value)[:3])
    direction = sun.matrix_world.to_quaternion() @ Vector((0,0,1))
    sky = scene.world.node_tree.nodes.get('Background')
    info['timeline'].append(dict(hour=(frame-1)/12, sun=world(direction), color=list(sun.data.color),
        power=sun.data.energy, sky=list(sky.inputs[0].default_value)[:3], gain=sky.inputs[1].default_value))
    if disc:
        info['timeline'][-1]['discOffset'] = world(disc.matrix_world.translation - sunset)
scene.frame_set(evening)
for lamp, powers in lamps:
    info['lights'].append([world(lamp.location),list(lamp.data.color),max(powers),powers])
hubs=[]
if site in ('alpine','wind','offshore'):
    folder = art(site)
    if site == 'offshore' and wide:
        folder /= 'wide'
    for row in (folder/'turbines.csv').read_text().splitlines():
        x,d,z,r=map(float,row.split(','))
        c,s=math.cos(math.radians(36)),math.sin(math.radians(36))
        hubs.append([c*x+s*d,z,s*x-c*d])
info['hubs']=hubs

glb = dict(asset={'version':'2.0','generator':'Flux Blender review'}, scene=0,
    extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],
    scenes=[dict(nodes=[], extras=info)], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[])
data = bytearray()
def push(arr, kind, ctype, bounds=False):
    arr=np.ascontiguousarray(arr)
    a=dict(bufferView=len(glb['bufferViews']),count=len(arr),componentType=ctype,type=kind)
    if bounds:
        a.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
    # GLTF vertex strides must be aligned to four bytes even for VEC3.
    view=dict(buffer=0,byteOffset=len(data),byteLength=arr.nbytes)
    if kind=='VEC3' and arr.itemsize<4:
        view['byteStride']=4*arr.itemsize
        if ctype==5120: a['normalized']=True
        aligned=np.zeros((len(arr),4),arr.dtype)
        aligned[:,:3]=arr
        arr=aligned
        view['byteLength']=arr.nbytes
    glb['bufferViews'].append(view)
    glb['accessors'].append(a)
    data.extend(memoryview(arr).cast('B'))
    data.extend(b'\0'*(-len(data)%4))
    return len(glb['accessors'])-1

# Repeated patches of water, masonry and foliage often use the exact same
# connectivity. Share the accessor, so Three.js can reuse one index buffer.
index_streams = {}
def elements(indices, small):
    values=indices.astype('<u2' if small else '<u4',copy=False).reshape(-1)
    raw=values.tobytes()
    key=(small,hash(raw))
    if key in index_streams:
        accessor,offset,length=index_streams[key]
        if raw==data[offset:offset+length]:
            return accessor
    offset=len(data)
    accessor=push(values,'SCALAR',5123 if small else 5125)
    index_streams[key]=accessor,offset,len(raw)
    return accessor


ids={}
def material(m):
    if m.name in ids: return ids[m.name]
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    base=list(bs.inputs['Base Color'].default_value)
    extra={}
    emission=emitters[m.name][2]
    ramp=next((n for n in nt.nodes if n.type=='VALTORGB'),None)
    scale=next((n for n in nt.nodes if n.type=='VECT_MATH' and n.operation=='MULTIPLY'),None)
    if m.name in atmosphere:
        elements,colors=atmosphere[m.name]
        extra['gradient']=dict(stops=[e.position for e in elements],colors=colors)
    if m.name in airlight:
        _,amount,colors=airlight[m.name]
        extra['airlight']=dict(amount=amount,colors=colors)
    # At a window the warm ramp can drive only the light behind dark
    # glass. Applying it to the base colour leaves the room lit at noon.
    if ramp and bs.inputs['Base Color'].is_linked:
        extra['dark']=list(ramp.color_ramp.elements[0].color)[:3]
        base=list(ramp.color_ramp.elements[-1].color)
    if scale: extra['grain']=list(scale.inputs[1].default_value)
    props=dict(baseColorFactor=[min(1,max(0,f)) for f in base],
        metallicFactor=bs.inputs['Metallic'].default_value, roughnessFactor=bs.inputs['Roughness'].default_value)
    item=dict(name=m.name, pbrMetallicRoughness=props,doubleSided=True, extras=extra)
    if any(max(value)>0 for value in emission):
        extra['emission']=emission
        item['emissiveFactor']=[min(1,v) for v in emission[frames.index(evening)]]
    # Night-only details such as the Leiden fireworks fade with the sky.
    opacity=opacities[m.name][1]
    if max(opacity)-min(opacity) > .001:
        extra['opacity']=opacity
        props['baseColorFactor'][3]=opacity[frames.index(evening)]
        item['alphaMode']='BLEND'
    elif 'Low iron' in m.name or m.name.startswith('Vapour'):
        props['baseColorFactor'][3]=.17 if m.name.startswith('Vapour') else .19
        item['alphaMode']='BLEND'
    ids[m.name]=len(glb['materials'])
    glb['materials'].append(item)
    return ids[m.name]

def batches(points, normals, faces, transparent):
    # Construction order follows the planting and masonry. Group nearby
    # triangles to fit 16-bit indices, including any shared boundary vertices.
    # Leave translucent faces in their original order.
    if len(points) <= 65535 or transparent:
        yield points,normals,faces
        return
    bins = faces[:,0] // 60000
    if np.any(bins[:-1] > bins[1:]):
        order = np.argsort(bins,kind='stable')
        faces,bins = faces[order],bins[order]
    cuts = np.flatnonzero(bins[:-1] != bins[1:])+1
    for chunk in np.split(faces,cuts):
        used, indices = np.unique(chunk.reshape(-1),return_inverse=True)
        yield points[used],normals[used],indices


groups=defaultdict(list)
counts=defaultdict(int)
def emit(key):
    m,rotor,plant,vehicle,swell=key
    blocks=groups.pop(key)
    counts.pop(key)
    points=np.concatenate([b[0] for b in blocks])
    normals=np.concatenate([b[1] for b in blocks])
    count=0
    faces=[]
    for p,_,idx in blocks:
        faces.append(idx+count)
        count+=len(p)
    tri=np.concatenate(faces)
    # Use an isotropic, power-of-two grid in each batch. The offset is on
    # that grid too. Normals stay in world space and the web viewer stores
    # geometry in the same compact representation it reads from the GLB.
    low,high=points.min(axis=0),points.max(axis=0)
    step=2.**math.ceil(math.log2(max(float((high-low).max()),1.)/65530))
    origin=np.rint((low+high)*(.5/step))*step
    quantized=np.rint((points-origin)/step)
    if np.abs(quantized).max()>32767: raise ValueError('Position outside the batch grid')
    name=glb['materials'][m]['name']
    if name in atmosphere:
        glb['materials'][m]['extras']['height']=[float(low[1]),float(high[1])]
    # Quantize before splitting so shared edges stay coincident.
    translucent = glb['materials'][m].get('alphaMode') == 'BLEND'
    for positions,directions,indices in batches(quantized.astype('<i2'),normals,tri,translucent):
        i=len(glb['nodes'])
        glb['scenes'][0]['nodes'].append(i)
        glb['nodes'].append(dict(name=name+' '+str(i),mesh=i,scale=[step]*3,translation=origin.tolist(),
                                 extras=dict(rotor=rotor,plant=plant,vehicle=vehicle,swell=swell)))
        small=len(positions)<=65535
        primitive=dict(attributes=dict(POSITION=push(positions,'VEC3',5122,True),
                                       NORMAL=push(directions,'VEC3',5120)),
                       indices=elements(indices,small),material=m)
        glb['meshes'].append(dict(primitives=[primitive]))

for ob in scene.objects:
    if ob.type!='MESH' or ob.hide_render or not ob.visible_camera: continue
    plant=bool(ob.get('breeze')) if city else ob.name.startswith(('Ornamental grasses','Heather','Crown clusters',
              'Pine foliage','Woodland fringe','Birch canopy','Ground cover','Boxwood','Wind •','Sedum & catmint'))
    swell=bool(ob.get('swell'))
    if swell: plant=False
    ev=ob.evaluated_get(deps)
    mesh=ev.data
    if not mesh.materials or not len(mesh.polygons): continue
    n=len(mesh.vertices)
    v=np.empty(n*3,np.float32)
    mesh.vertices.foreach_get('co',v)
    mat=np.array(ev.matrix_world,dtype=np.float32)[[0,2,1],:]
    mat[2]*=-1
    points=v.reshape(-1,3) @ mat[:,:3].T+mat[:,3]
    rotor=-1
    if ob.name.startswith('Rotor blade'):
        # The root is next to the hub. A blade tip can be closer to a different
        # turbine in a receding offshore array.
        rotor=int(np.linalg.norm(np.array(hubs)-points[0],axis=1).argmin())
    faces=mesh.loop_triangles
    indices=np.empty(len(faces)*3,np.int32)
    # Preserve split normals on architecture. Averaging the roof, parapet,
    # window and underside of a cornice together makes every corner gleam.
    if mesh.normals_domain!='POINT' and not plant and len(mesh.loops)<500000:
        corners=np.empty(len(mesh.loops),np.int32)
        mesh.loops.foreach_get('vertex_index',corners)
        points=points[corners]
        normal=np.empty(len(corners)*3,np.float32)
        mesh.corner_normals.foreach_get('vector',normal)
        faces.foreach_get('loops',indices)
    else:
        normal=np.empty(n*3,np.float32)
        mesh.vertices.foreach_get('normal',normal)
        faces.foreach_get('vertices',indices)
    normal=normal.reshape(-1,3) @ np.linalg.inv(mat[:,:3])
    normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-6)
    normal=np.rint(normal*127).astype('i1')
    indices=indices.reshape(-1,3)
    slots=np.empty(len(faces),np.int32)
    faces.foreach_get('material_index',slots)
    for slot in np.unique(slots):
        m=mesh.materials[int(slot)]
        if m is None:continue
        key=material(m),rotor,plant,bool(ob.get('actor')),swell
        if len(mesh.materials)==1:
            groups[key].append((points,normal,indices))
        else:
            used,idx=np.unique(indices[slots==slot].reshape(-1),return_inverse=True)
            groups[key].append((points[used],normal[used],idx.reshape(-1,3)))
        counts[key]+=len(groups[key][-1][0])
        if counts[key]>450000: emit(key)
for key in list(groups): emit(key)
glb['buffers']=[dict(byteLength=len(data))]
doc=json.dumps(glb,separators=(',',':'),allow_nan=False).encode()
doc+=b' '*(-len(doc)%4)
tmp=target.with_suffix('.tmp')
with lzma.open(tmp,'wb',preset=4) as out:
    out.write(struct.pack('<4sIII4s',b'glTF',2,len(doc)+len(data)+28,len(doc),b'JSON'))
    out.write(doc)
    out.write(struct.pack('<I4s',len(data),b'BIN\0'))
    out.write(data)
tmp.replace(target)
# Superseded gzip copy of an earlier export.
target.with_suffix('.gz').unlink(missing_ok=True)
print(target, len(glb['meshes']), 'meshes', len(data)//1048576, 'MiB unpacked',flush=True)
