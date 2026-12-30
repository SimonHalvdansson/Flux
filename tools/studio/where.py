"""Where the objects of a scene stand, for the points of the framing test.

    python tools/studio/where.py bonn "minster|spire"

Prints the highest point (x, d, z) of every object whose name matches the pattern, large and small letters alike. spot.py
tells where such a point lands on the phone. Builds the scene without rendering, a few seconds.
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
    import re
    import numpy as np
    from hillside import C, S, sc
    local = np.array(((C, -S, 0), (S, C, 0), (0, 0, 1)))
    for ob in sc.objects:
        if ob.type == 'MESH' and ob.data.vertices and re.search(word('find'), ob.name, re.I):
            points = np.empty(len(ob.data.vertices)*3, np.float32)
            ob.data.vertices.foreach_get('co', points)
            world = np.array(ob.matrix_world)
            points = (points.reshape(-1, 3) @ world[:3,:3].T+world[:3,3]) @ local.T
            print('WHERE', ob.name, [round(float(v), 3) for v in points[points[:,2].argmax()]], flush=True)


if __name__ == '__main__':
    if bpy:
        in_blender()
    else:
        explain(__doc__, 2)
        print(*build(__file__, sys.argv[1], 'WHERE', 'find='+'|'.join(sys.argv[2:])), sep='\n')
