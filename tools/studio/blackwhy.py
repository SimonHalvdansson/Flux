"""Black specks and lines in the lossless paintings of the last bake, and the faces that cause them.

    python tools/studio/blackwhy.py bonn            spots of 40 pixels and more
    python tools/studio/blackwhy.py --least 120 bonn

Looks for places that are nearly black by day amid light surroundings and asks the saved scene what stands there. A line
gives the pixels, the number of spots, the reason, the object and material (and what lies on it), and the largest spot: its
size, its place for blackcrop.py and the point in the scene for facesat.py. The reasons:
    plane   another face lies in the same plane, so light never reaches this one. Move one of them by a centimetre
    behind  the face is seen from its back. Turn it round
    void    nothing is there at all
Black window panes, tyres and railings have none of these and are left out. sheets/blackwhy-ID.jpg shows the largest.
Cities have one shared painting. Houses and energy scenes have separate
portrait and landscape paintings, each with its own saved camera.
"""
import argparse
from functools import partial
import json
from pathlib import Path
import subprocess
import sys
import tempfile
try:
    import bpy
except ImportError:
    bpy = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import RENDERS, ROOT, attempt, cut, each, grid, label, save, spot
from scene_cache import catalog


def painting(folder):
    """The static pass has dark holes wherever foliage hides the ground."""
    from PIL import Image
    with Image.open(folder/'hill_day.png') as image:
        base = image.convert('RGB')
    if (folder/'wind_day.png').is_file():
        with Image.open(folder/'wind_day.png') as wind:
            front = wind.convert('RGBA')
            base.paste(front, mask=front.getchannel('A'))
    return base


def dark_spots(image, least):
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    top = np.asarray(image).max(2).astype(np.int16)
    light = np.asarray(Image.fromarray(top.astype(np.uint8)).resize((top.shape[1]//8, top.shape[0]//8), Image.Resampling.BOX)).astype(float)
    around = np.kron(ndimage.median_filter(light, 9), np.ones((8, 8)))[:top.shape[0], :top.shape[1]]
    around = np.pad(around, [(0, a-b) for a, b in zip(top.shape, around.shape)])
    dark = (top < 34) & (around > 105)
    marks, n = ndimage.label(dark, np.ones((3, 3)))
    sizes = np.bincount(marks.ravel())[1:]
    boxes = ndimage.find_objects(marks)
    found = []
    for i in np.argsort(-sizes)[:700]:
        if sizes[i] < least:
            break
        rows, columns = boxes[i]
        shape = marks[boxes[i]] == i+1
        y, x = np.nonzero(shape)
        # Three pixels well inside the spot, so that a thin line is met too.
        deep = ndimage.distance_transform_edt(np.pad(shape, 1))[1:-1, 1:-1]
        found.append(dict(size=int(sizes[i]), at=[[int(x[k]+columns.start), int(y[k]+rows.start)] for k in
                                                  (int(np.argmax(deep[y, x])), len(y)//4, 3*len(y)//4)]))
    return found, top.shape


def look(site, _=None, least=40, reasons=('plane', 'behind', 'void')):
    city = next(entry for entry in catalog() if entry['id'] == site).get('collection') == 'Cities'
    lines = []
    for wide in ((False,) if city else (False, True)):
        lines.extend(inspect(site, wide, city, least, reasons))
    return lines or ['ok']


def inspect(site, wide, city, least, reasons):
    from PIL import Image
    orientation = 'wide' if wide else 'tall'
    folder = RENDERS/('' if site == 'alpine' else site)/('wide' if wide else '')
    blend = (ROOT/'build/hillside'/('wide' if wide else '')/'Hillside.blend'
             if site == 'alpine' else folder/f'{site}.blend')
    if not blend.is_file() or not (folder/'hill_day.png').is_file():
        return [f'no saved {orientation} scene of the last bake, ok']
    image = painting(folder)
    spots, (h, w) = dark_spots(image, least)
    if not spots:
        return []
    with tempfile.TemporaryDirectory() as folder:
        job = Path(folder)/'spots.json'
        job.write_text(json.dumps(dict(size=(w,h),spots=spots)))
        done = subprocess.run(['blender', '-b', '--factory-startup', '--python-exit-code', '1', str(blend), '-P', __file__, '--', str(job)],
                              cwd=ROOT, capture_output=True, text=True)
    if done.returncode:
        return ['failed: '+done.stderr[-300:].replace('\n', ' / ')]
    faults = [json.loads(line[5:]) for line in done.stdout.splitlines() if line.startswith('SPOT ')]
    groups = {}
    for fault in faults:
        groups.setdefault((fault['why'], fault['a'], fault['b']), []).append(fault)
    lines = []
    for (why, a, b), group in sorted(groups.items(), key=lambda g: -sum(f['size'] for f in g[1]))[:8]:
        total, big = sum(f['size'] for f in group), max(group, key=lambda f: f['size'])
        if why in reasons and total >= least:
            x, y = (big['px'][0]+.5)/w, (big['px'][1]+.5)/h
            where = spot(x,y) if city else f'{orientation}:{x:.3f}:{y:.3f}'
            lines.append(f'{total} px in {len(group)}, {why}, {a} | {b}, largest {big["size"]} at {site}:{where}, '
                         f'point {",".join(map(str, big["loc"]))}')
    if not lines:
        return []
    cells = [label(cut(image, *fault['px'], 60).resize((240, 240), Image.Resampling.NEAREST), f'{fault["size"]} {fault["why"]} {fault["a"][:20]}')
             for fault in sorted(faults, key=lambda f: -f['size'])[:12]]
    save(grid(cells, 6), 'sheets', f'blackwhy-{site}{"-wide" if wide else ""}.jpg')
    return lines


def in_blender():
    import re
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    leaves = re.compile(r'canop|crown|trees|leaf|leaves|laub|courtyard|hedge|shrub|flower|vine|heather|ground cover', re.I)
    scene = bpy.context.scene
    job = json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text())
    # The city's saved .blend is portrait. export_hillside subsequently
    # widens it to cover both crops. Use the actual raster for every lens.
    w, h = job['size']
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.frame_set(151)
    camera, graph = scene.camera, bpy.context.evaluated_depsgraph_get()
    right_top, _, left_low, left_top = [camera.matrix_world @ v for v in camera.data.view_frame(scene=scene)]
    eye, trees = camera.matrix_world.translation, {}
    # The scripts count x to the right and d away from the camera.
    c, s = (camera.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized().xy

    def tree(ob):
        if ob.name not in trees:
            trees[ob.name] = BVHTree.FromObject(ob, graph), ob.evaluated_get(graph).data, ob.matrix_world.inverted()
        return trees[ob.name]

    def material(mesh, i):
        return mesh.materials[mesh.polygons[i].material_index].name if mesh.materials else '-'

    boxes = []
    for ob in scene.objects:
        if ob.type == 'MESH' and not ob.hide_render and len(ob.data.polygons):
            corners = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
            boxes.append((ob, [min(c[i] for c in corners)-.01 for i in range(3)], [max(c[i] for c in corners)+.01 for i in range(3)]))

    def neighbour(ob, face, place, normal):
        """Another face within 2.5 mm that looks the same way or the opposite one."""
        for other, low, high in boxes:
            if any(place[k] < low[k] or place[k] > high[k] for k in range(3)):
                continue
            faces, mesh, inverse = tree(other)
            p, n = inverse @ place, (inverse.to_3x3() @ normal).normalized()
            for q, qn, i, _ in faces.find_nearest_range(p, .0025):
                if other is ob and i == face or abs(qn.dot(n)) < .995 or (q-p).length > .0025:
                    continue
                if other is ob and len(set(mesh.polygons[i].vertices) & set(mesh.polygons[face].vertices)) >= 2:
                    continue  # the next face of a flat sheet
                return f'{other.name} / {material(mesh, i)}{"" if qn.dot(n) > 0 else " (turned)"}'

    for spot in job['spots']:
        votes = []
        for x, y in spot['at']:
            u, v = (x+.5)/w, (y+.5)/h
            ray = (left_top+(right_top-left_top)*u+(left_low-left_top)*v-eye).normalized()
            hit, place, normal, face, ob, _ = scene.ray_cast(graph, eye, ray)
            if not hit:
                votes.append(('void', '-', '-', (0, 0, 0)))
                continue
            name = f'{ob.name} / {material(tree(ob)[1], face)}'
            at = tuple(round(v, 2) for v in (c*place.x+s*place.y, c*place.y-s*place.x, place.z))
            if normal.dot(ray) > .02:
                if not leaves.search(name):
                    votes.append(('behind', name, '-', at))
            elif other := neighbour(ob, face, place, normal):
                votes.append(('plane', name, other, at))
        if len(votes) >= 2 or votes and spot['size'] < 120:
            why, a, b, at = votes[0]
            print('SPOT '+json.dumps(dict(size=spot['size'], px=spot['at'][0], why=why, a=a, b=b, loc=at)))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='+', metavar='ID')
    parser.add_argument('--least', type=int, default=40, metavar='PIXELS')
    args = parser.parse_args()
    for site, lines in zip(args.sites, each(partial(attempt, partial(look, least=args.least)), [(site, None) for site in args.sites], 3)):
        for line in lines:
            print(f'{site}: {line}', flush=True)


if __name__ == '__main__':
    in_blender() if bpy else main()
