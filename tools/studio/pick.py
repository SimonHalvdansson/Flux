"""What lies under a place of the picture, from front to back.

    python tools/studio/pick.py bonn tall:.369:.612 wide:.15:.95

Places as the checks print them, without the ID. For each face on the way a line gives the distance, "front" or "BACK" (seen
from its back, it bakes dark), the object, the material and the point (x, d, z). Builds the scene without rendering, a few
seconds.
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
    from mathutils import Matrix
    from hillside import C, S, sc
    graph, camera = bpy.context.evaluated_depsgraph_get(), sc.camera
    turn = camera.matrix_world.to_3x3()
    sc.render.resolution_x, sc.render.resolution_y = 2304, 2438
    right_top, _, left_low, left_top = camera.data.view_frame(scene=sc)
    local = Matrix(((C, -S, 0), (S, C, 0), (0, 0, 1)))
    for spot in word('at').split('+'):
        frame, x, y = spot.split(':')
        x, y = float(x), float(y)
        # The whole picture has 2304 x 2438 pixels. painting() in phone.py cuts the same frames out of it.
        x, y = ((579+x*1146)/2304, y) if frame == 'tall' else (x, (381+y*1676)/2438)
        ray = (turn @ (left_top+(right_top-left_top)*x+(left_low-left_top)*y)).normalized()
        start, gone = camera.location.copy(), 0.
        print('PICK', spot)
        for _ in range(9):
            hit, place, normal, face, ob, _ = sc.ray_cast(graph, start, ray)
            if not hit:
                break
            gone += (place-start).length
            at = local @ place
            slot = ob.evaluated_get(graph).data.polygons[face].material_index
            material = ob.material_slots[slot].material.name if ob.material_slots and ob.material_slots[slot].material else '-'
            print(f'PICK   {gone:8.2f} m  {"front" if normal.dot(ray) < 0 else "BACK "}  {ob.name[:44]:44}  {material[:28]:28}  '
                  f'at {at.x:.2f},{at.y:.2f},{at.z:.2f}', flush=True)
            start, gone = place+ray*1e-3, gone+1e-3


if __name__ == '__main__':
    if bpy:
        in_blender()
    else:
        explain(__doc__, 2)
        print(*build(__file__, sys.argv[1], 'PICK', 'at='+'+'.join(sys.argv[2:])), sep='\n')
