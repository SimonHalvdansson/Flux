"""Faces with four sides that fold over themselves or have a dent, such as the hipped roof of a very narrow house.

    python tools/studio/folded.py bonn ghent
    python tools/studio/folded.py --waiting         every scene in the bake queue

Blender splits such a face along one diagonal, another program along the other, and the two shapes differ. Counts the ones in
the picture that nothing hides and where the difference covers 40 pixels or more. The first line of a scene has ok, or their
number and pixels. The next ones give the size, the place in the picture, the object, the material and the point in the
scene (x, d, z). Builds the scene without rendering, a few seconds.
"""
from pathlib import Path
import sys
try:
    import bpy
except ImportError:
    bpy = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import build, explain, queue, spot


def look(site):
    return build(__file__, site, 'FOLDED')


def in_blender():
    import numpy as np
    from mathutils import Vector
    import model_layers
    from hillside import C, S, sc
    site = sys.argv[sys.argv.index('--')+3]
    graph, camera = bpy.context.evaluated_depsgraph_get(), sc.camera
    width, height = sc.render.resolution_x, sc.render.resolution_y = 2304, 2438
    frame = np.array(camera.data.view_frame(scene=sc))  # right top, right low, left low, left top, one plane before the lens
    turn, eye = np.array(camera.matrix_world.to_3x3()), np.array(camera.location)
    local = np.array(((C, -S, 0), (S, C, 0), (0, 0, 1)))

    def picture(p):
        q = (p-eye) @ turn
        k = abs(frame[0,2])/np.maximum(-q[..., 2], 1e-3)
        return np.stack(((q[..., 0]*k-frame[3,0])/(frame[0,0]-frame[3,0])*width,
                         (frame[3,1]-q[..., 1]*k)/(frame[3,1]-frame[2,1])*height), -1), -q[..., 2]

    def in_sight(corners):
        """Does the middle of the face or of one of its halves lie open to the camera?"""
        for part in ((0,1,2,3), (0,1,2), (0,2,3), (0,1,3), (1,2,3)):
            ray = Vector(corners[list(part)].mean(0)-eye)
            hit, place, *_ = sc.ray_cast(graph, Vector(eye), ray.normalized())
            if not hit or (place-Vector(eye)).length > ray.length-.04:
                return True
        return False

    rows, total = [], 0
    for ob in sc.objects:
        if ob.type != 'MESH' or not ob.data.polygons or ob.hide_render:
            continue
        try:
            if model_layers.layer(site, ob) != 'architecture':
                continue
        except (AttributeError, IndexError):
            pass
        mesh = ob.data
        start, size, slot = (np.empty(len(mesh.polygons), np.int32) for _ in range(3))
        loops, points = np.empty(len(mesh.loops), np.int32), np.empty(len(mesh.vertices)*3, np.float32)
        for values, owner, name in ((start, mesh.polygons, 'loop_start'), (size, mesh.polygons, 'loop_total'), (slot, mesh.polygons, 'material_index'),
                                    (loops, mesh.loops, 'vertex_index'), (points, mesh.vertices, 'co')):
            owner.foreach_get(name, values)
        world = np.array(ob.matrix_world)
        points = points.reshape(-1, 3) @ world[:3,:3].T+world[:3,3]
        quads = np.flatnonzero(size == 4)
        if not len(quads):
            continue
        p = points[loops[start[quads,None]+np.arange(4)]]
        bad = (np.cross(p[:,1]-p[:,0], p[:,2]-p[:,0])*np.cross(p[:,2]-p[:,0], p[:,3]-p[:,0])).sum(1) < -1e-12
        total += int(bad.sum())
        if not bad.any():
            continue
        p, faces = p[bad], quads[bad]
        flat, depth = picture(p)
        across, one, two = flat[:,2]-flat[:,0], flat[:,1]-flat[:,0], flat[:,3]-flat[:,0]
        # How much picture lies between the two ways to split the face.
        odd = np.minimum(abs(one[:,0]*across[:,1]-one[:,1]*across[:,0]), abs(across[:,0]*two[:,1]-across[:,1]*two[:,0]))/2
        middle = flat.mean(1)
        inside = (middle > -60).all(1) & (middle < (width+60, height+60)).all(1)
        for i in np.flatnonzero((odd >= 40) & (depth.min(1) > 1) & inside):
            if in_sight(p[i]):
                material = ob.material_slots[slot[faces[i]]].material.name if ob.material_slots else '-'
                rows.append((float(odd[i]), ob.name, material, middle[i], local @ p[i].mean(0)))
    rows.sort(key=lambda row: -row[0])
    print(f'FOLDED {site}:', f'{len(rows)} in sight, {sum(row[0] for row in rows):.0f} pixels, {total} in all' if rows else
          f'ok, {total} in all, none in sight', flush=True)
    for odd, name, material, (x, y), at in rows[:8]:
        print(f'FOLDED   {odd:6.0f} px  {spot(x/width, y/height):18}  {name[:40]:40}  {material[:26]:26}  at {at[0]:.2f},{at[1]:.2f},{at[2]:.2f}', flush=True)


if __name__ == '__main__':
    if bpy:
        in_blender()
    else:
        from concurrent.futures import ThreadPoolExecutor
        explain(__doc__, 1)
        sites = [word for word in sys.argv[1:] if word != '--waiting']+(queue()['pending'] if '--waiting' in sys.argv else [])
        with ThreadPoolExecutor(4) as pool:
            for lines in pool.map(look, dict.fromkeys(sites)):
                print(*lines, sep='\n', flush=True)
