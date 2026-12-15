"""Blender background exporter. See viewer/README.md.

Batch evaluated primitives by material, preserving bevels, procedural planting,
the camera, and original material inputs. No dependencies beyond Blender.
"""
import bpy
import gzip
import json
import math
import numpy as np
from pathlib import Path
import struct
from collections import defaultdict
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
site = scene.get('landscape', 'alpine')
wide = scene.get('wide', False)
location = root/'viewer/.cache-path'
cache = Path(location.read_text().strip()) if location.exists() else root/'build/review'
cache.mkdir(exist_ok=True, parents=True)
target = cache / (site + ('-wide' if wide else '') + '.glb.gz')
scene.frame_set(211)
deps = bpy.context.evaluated_depsgraph_get()
# Right-handed Y up. Keep world distances in metres.
def world(p):
    return [p[0], p[2], -p[1]]

cam = scene.camera
info = dict(eye=world(cam.location), target=world(cam.matrix_world @ Vector((0,0,-110))),
            span=[34.56,30.72] if wide else [21.009,44.7], timeline=[], lights=[])
sun = next(o for o in scene.objects if o.type=='LIGHT' and o.data.type=='SUN')
for frame in (1,61,79,151,211,235,253,289):
    scene.frame_set(frame)
    direction = sun.matrix_world.to_quaternion() @ Vector((0,0,1))
    sky = scene.world.node_tree.nodes.get('Background')
    info['timeline'].append(dict(hour=(frame-1)/12, sun=world(direction), color=list(sun.data.color),
        power=sun.data.energy, sky=list(sky.inputs[0].default_value)[:3], gain=sky.inputs[1].default_value))
scene.frame_set(211)
for lamp in scene.objects:
    if lamp.type=='LIGHT' and lamp!=sun:
        info['lights'].append([world(lamp.location),list(lamp.data.color),lamp.data.energy])
hubs=[]
if site=='wind':
    for row in (root/'app/src/main/assets/hillside/wind/turbines.csv').read_text().splitlines():
        x,d,z,r=map(float,row.split(','))
        c,s=math.cos(math.radians(36)),math.sin(math.radians(36))
        hubs.append([c*x+s*d,z,s*x-c*d])
info['hubs']=hubs

glb = dict(asset={'version':'2.0','generator':'Flux Blender review'}, scene=0,
    scenes=[dict(nodes=[], extras=info)], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[])
data = bytearray()
def push(arr, kind, ctype, bounds=False):
    arr=np.ascontiguousarray(arr)
    a=dict(bufferView=len(glb['bufferViews']),count=len(arr),componentType=ctype,type=kind)
    if bounds:
        a.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
    glb['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=arr.nbytes))
    glb['accessors'].append(a)
    data.extend(memoryview(arr).cast('B'))
    data.extend(b'\0'*(-len(data)%4))
    return len(glb['accessors'])-1

ids={}
def material(m):
    if m.name in ids: return ids[m.name]
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    base=list(bs.inputs['Base Color'].default_value)
    extra={'glow':bs.inputs['Emission Strength'].default_value}
    ramp=next((n for n in nt.nodes if n.type=='VALTORGB'),None)
    scale=next((n for n in nt.nodes if n.type=='VECT_MATH' and n.operation=='MULTIPLY'),None)
    if ramp:
        extra['dark']=list(ramp.color_ramp.elements[0].color)[:3]
        base=list(ramp.color_ramp.elements[-1].color)
    if scale: extra['grain']=list(scale.inputs[1].default_value)
    props=dict(baseColorFactor=[min(1,max(0,f)) for f in base],
        metallicFactor=bs.inputs['Metallic'].default_value, roughnessFactor=bs.inputs['Roughness'].default_value)
    item=dict(name=m.name, pbrMetallicRoughness=props,doubleSided=True, extras=extra)
    if extra['glow']: item['emissiveFactor']=props['baseColorFactor'][:3]
    if 'Low iron' in m.name:
        props['baseColorFactor'][3]=.19
        item['alphaMode']='BLEND'
    ids[m.name]=len(glb['materials'])
    glb['materials'].append(item)
    return ids[m.name]

groups=defaultdict(list)
def emit(key):
    m,rotor,plant=key
    blocks=groups.pop(key)
    points=np.concatenate([b[0] for b in blocks])
    normals=np.concatenate([b[1] for b in blocks])
    count=0
    faces=[]
    for p,_,idx in blocks:
        faces.append(idx+count)
        count+=len(p)
    tri=np.concatenate(faces).astype('<u4').reshape(-1)
    i=len(glb['nodes'])
    name=glb['materials'][m]['name']
    glb['scenes'][0]['nodes'].append(i)
    glb['nodes'].append(dict(name=name+' '+str(i),mesh=i, extras=dict(rotor=rotor,plant=plant)))
    primitive=dict(attributes=dict(POSITION=push(points,'VEC3',5126,True), NORMAL=push(normals,'VEC3',5126)),
                   indices=push(tri,'SCALAR',5125),material=m)
    glb['meshes'].append(dict(primitives=[primitive]))

for ob in scene.objects:
    if ob.type!='MESH' or ob.hide_render: continue
    plant=ob.name.startswith(('Ornamental grasses','Heather','Crown clusters','Pine foliage','Woodland fringe',
                              'Birch canopy','Ground cover','Boxwood','Wind •','Sedum & catmint'))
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
        rotor=int(np.linalg.norm(np.array(hubs)-points.mean(axis=0),axis=1).argmin())
    normal=np.empty(n*3,np.float32)
    mesh.vertices.foreach_get('normal',normal)
    normal=normal.reshape(-1,3) @ np.linalg.inv(mat[:,:3])
    normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-6)
    faces=mesh.loop_triangles
    indices=np.empty(len(faces)*3,np.int32)
    faces.foreach_get('vertices',indices)
    indices=indices.reshape(-1,3)
    slots=np.empty(len(faces),np.int32)
    faces.foreach_get('material_index',slots)
    for slot in np.unique(slots):
        m=mesh.materials[int(slot)]
        if m is None:continue
        key=material(m),rotor,plant
        if len(mesh.materials)==1:
            groups[key].append((points,normal,indices))
        else:
            used,idx=np.unique(indices[slots==slot].reshape(-1),return_inverse=True)
            groups[key].append((points[used],normal[used],idx.reshape(-1,3)))
        if sum(len(b[0]) for b in groups[key])>450000: emit(key)
for key in list(groups): emit(key)
glb['buffers']=[dict(byteLength=len(data))]
doc=json.dumps(glb,separators=(',',':'),allow_nan=False).encode()
doc+=b' '*(-len(doc)%4)
tmp=target.with_suffix('.tmp')
with gzip.open(tmp,'wb',compresslevel=2) as out:
    out.write(struct.pack('<4sIII4s',b'glTF',2,len(doc)+len(data)+28,len(doc),b'JSON'))
    out.write(doc)
    out.write(struct.pack('<I4s',len(data),b'BIN\0'))
    out.write(data)
tmp.replace(target)
print(target, len(glb['meshes']), 'meshes', len(data)//1048576, 'MiB unpacked',flush=True)
