"""The faces of a scene's script around a point.

    python tools/studio/facesat.py bonn 3.2,14.5,1.1        within 6 cm
    python tools/studio/facesat.py bonn 3.2,14.5,1.1 .3     within 30 cm

The point is x, d, z as preview_scene.py --overlaps and blackwhy.py print it. A line gives the object, the number of the
face, its material, the direction it looks in, how far away it is and the box around it. Builds the scene without
rendering, a few seconds.
"""
from pathlib import Path
import sys
try:
    import bpy
except ImportError:
    bpy = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import build, explain, word


def in_blender():
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from hillside import C, S, sc
    x, d, z = map(float, word('at').split(','))
    point, reach = Vector((C*x+S*d, -S*x+C*d, z)), float(word('reach'))

    def local(v):
        return tuple(round(c, 3) for c in (C*v.x-S*v.y, S*v.x+C*v.y, v.z))
    for ob in sc.objects:
        if ob.type != 'MESH' or not ob.data.polygons:
            continue
        graph = bpy.context.evaluated_depsgraph_get()
        faces = BVHTree.FromObject(ob, graph)
        if faces is None:
            continue
        world, mesh, seen = ob.matrix_world, ob.evaluated_get(graph).data, set()
        for _, _, i, off in faces.find_nearest_range(world.inverted() @ point, reach):
            if i in seen:
                continue
            seen.add(i)
            face = mesh.polygons[i]
            corners = [local(world @ mesh.vertices[k].co) for k in face.vertices]
            print('FACE', ob.name, i, mesh.materials[face.material_index].name, 'looks', local(world.to_3x3() @ face.normal), f'off {off:.4f}',
                  'from', [min(c[k] for c in corners) for k in range(3)], 'to', [max(c[k] for c in corners) for k in range(3)], flush=True)


if __name__ == '__main__':
    if bpy:
        in_blender()
    else:
        explain(__doc__, 2)
        site, at, *reach = sys.argv[1:]
        print(*build(__file__, site, 'FACE', 'at='+at, 'reach='+(reach[0] if reach else '.06')), sep='\n')
