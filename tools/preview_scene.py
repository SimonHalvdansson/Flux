"""Render quick looks at a scene without touching any production files.

    python tools/preview_scene.py bonn                        evening, both crops marked
    python tools/preview_scene.py bonn --phases day night     other lights from the same build
    python tools/preview_scene.py bonn --zoom .2 .25 .8 .5    close-up, fractions from the top left
    python tools/preview_scene.py bonn --far                  far tab at full tilt, the widest camera travel
    python tools/preview_scene.py bonn --plan                 straight down on the layout
    python tools/preview_scene.py bonn --check                build and count triangles, no render
    python tools/preview_scene.py bonn --rows                 suggest depth cuts between the trees
    python tools/preview_scene.py bonn --overlaps             list faces that lie on each other, black specks in a bake

The full view also writes ID-phone-PHASE.jpg, the Standard framing on a tall phone
with the price, time and chart areas shaded. Give a draft a list of points as
"landmarks": [[x, d, z], ...] and every preview checks that they stay visible
between the time and the chart, by the same rule as SceneAssetsTest. Scenes in
the app are checked with the points listed in that test.

Previews take turns on the processor and the GPU, so the command may wait a while.
Images go to build/previews. Drafts in viewer/drafts work like catalog scenes.
"""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'build/previews'
# Scenes are built side by side, then take turns to render.
SLOTS = 3


def options(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('site')
    parser.add_argument('--phases', nargs='+', default=['evening'],
                        choices=['night', 'dawn', 'day', 'evening', 'dusk'])
    parser.add_argument('--height', type=int, default=1150, help='pixels for the full frame')
    parser.add_argument('--samples', type=int, default=12)
    parser.add_argument('--zoom', nargs=4, type=float, metavar=('X0', 'Y0', 'X1', 'Y1'))
    parser.add_argument('--far', action='store_true')
    parser.add_argument('--plan', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--rows', action='store_true')
    parser.add_argument('--overlaps', action='store_true')
    parser.add_argument('--wide', action='store_true', help='separate landscape layout, houses and energy only')
    parser.add_argument('--tag', default='', help='suffix to keep an image from being overwritten')
    if '--tag' in argv[:-1]:
        # argparse would take the value of "--tag -b" for another option.
        i = argv.index('--tag')
        argv = [*argv[:i], '--tag='+argv[i+1], *argv[i+2:]]
    return parser.parse_args(argv)


def phone(aspect, bias, focal, eye, cosine, sine):
    """Project camera-local metres to screen fractions at the Standard framing.

    Follows SceneFraming.kt and SceneCamera.kt for the portrait dashboard.
    """
    span, rise = 21.009*1.08, 44.7*1.08
    source = 21.009/44.7
    mx, my = max(0,source/aspect-1)*.5, max(0,aspect/source-1)*.5
    zoom = max(1.04, 1.18*(1-1.25*my))
    margin = (zoom-1)/2
    wanted = .09*bias
    drop = max(-margin, min(margin, wanted))
    crop = max(-1, min(1, -(wanted-drop)/(my*zoom))) if my else 0

    def project(x, d, z):
        scale = focal/((d-eye[1])*cosine-(z-eye[2])*sine)
        u, v = (x-eye[0])*scale, ((d-eye[1])*sine+(z-eye[2])*cosine)*scale
        return (.5+u*(1+2*mx)/span*zoom, .5-(v*(1+2*my)/rise+crop*my)*zoom+drop)
    return project


def tested(site):
    """Landmark points of a scene that the app already ships, from the framing test."""
    import re
    test = ROOT/'app/src/test/java/io/github/simonhalvdansson/flux/SceneAssetsTest.kt'
    found = re.findall(rf'landmark\(Scene\.{site.upper()}, ([^)]*)\)', test.read_text(encoding='utf8'))
    return [[float(v.strip().rstrip('f')) for v in row.split(',')] for row in found]


def tree_rows(sc, site, forward, limit=22):
    """Cut where the leaves are sparsest, with a similar number of them in each row.

    Batches that keep a record of their trees count tree by tree, as the baker keeps those whole.
    It slices the others leaf by leaf, so here they count leaf by leaf too.
    """
    import model_layers
    import numpy as np
    from mathutils import Vector
    depths, weights = [], []
    for ob in sc.objects:
        if ob.type != 'MESH' or not ob.data.polygons or model_layers.layer(site, ob) != 'leaves':
            continue
        spans = np.array(ob.get('crown_faces', ())).reshape(-1,5)
        axis = ob.matrix_world.transposed() @ Vector((*forward, 0.))   # a direction, so no offset
        if len(spans):
            depths.append(spans[:,2:] @ np.array(axis[:3])+axis[3])
            weights.append(spans[:,1]-spans[:,0])
        else:
            mesh = ob.data
            points = np.empty(len(mesh.vertices)*3, np.float32)
            corners = np.empty(len(mesh.loops), np.int32)
            starts = np.empty(len(mesh.polygons), np.int32)
            mesh.vertices.foreach_get('co', points)
            mesh.loops.foreach_get('vertex_index', corners)
            mesh.polygons.foreach_get('loop_start', starts)
            z = points.reshape(-1,3) @ np.array(axis[:3])+axis[3]
            depths.append(np.add.reduceat(z[corners], starts)/np.diff(starts, append=len(corners)))
            weights.append(np.ones(len(starts)))
    if not depths:
        return []
    depths, weights = np.concatenate(depths), np.concatenate(weights)
    # Leaves per .1 m, the share of them nearer than each place and how many stand within half a metre.
    first = depths.min()-1
    count = np.bincount(((depths-first)*10).astype(int), weights, round(np.ptp(depths)*10)+20)
    share = np.cumsum(count)/count.sum()
    crowd = np.convolve(count, np.ones(11), 'same')
    cuts = []
    for q in np.arange(1,limit)/limit:
        near = np.nonzero(np.abs(share-q) < .5/limit)[0]
        if len(near):
            sparse = near[crowd[near] <= crowd[near].min()+.01]
            gap = max(np.split(sparse, np.nonzero(np.diff(sparse) > 1)[0]+1), key=len)
            cuts.append(round(float(first+(gap[0]+gap[-1]+1)/20), 1))
    # Closer rows than this gain nothing from their own silhouette.
    kept = []
    for cut in sorted(set(cuts)):
        if not kept or cut-kept[-1] >= 2.5:
            kept.append(cut)
    return kept


def reach(sc, site, local, eye, cosine, sine):
    """Compare the farthest modelled thing with the distance of the painted sky.

    The phone draws the sky as a flat card with a depth of its own, so any
    building behind the card disappears. Water and land may cross it.
    """
    import model_layers
    import numpy as np
    from city_skies import SKIES
    from mathutils import Vector
    if site not in SKIES:
        return
    target = local @ Vector(sc.get('orbit_target', (0,0,3.76)))
    pivot = max(24., (target.y-eye.y)*cosine+(eye.z-target.z)*sine)
    depth = SKIES[site].depth
    far = []
    for ob in sc.objects:
        if ob.type != 'MESH' or not ob.data.vertices or ob.hide_render:
            continue
        try:
            layer = model_layers.layer(site, ob)
        except (AttributeError, IndexError):
            continue
        if layer in ('sky', 'water', 'land', 'cover', None) or ob.name in ('Sky', 'Afterglow'):
            continue
        points = np.empty(len(ob.data.vertices)*3, np.float32)
        ob.data.vertices.foreach_get('co', points)
        matrix = np.array(local.to_4x4() @ ob.matrix_world)
        x, d, z = (points.reshape(-1,3) @ matrix[:3,:3].T + matrix[:3,3] - np.array(eye)).T
        axis = d*cosine-z*sine
        # Leave out whatever lies beside the picture.
        seen = np.abs(x)*pivot < 24.*np.maximum(axis, .01)
        if seen.any():
            far.append((float(axis[seen].max()), layer, ob.name))
    far.sort(reverse=True)
    if not far:
        return
    limit = pivot*depth
    lost = [row for row in far if row[0] > limit-1.]
    print(f'DEPTH sky card at {limit:.0f} m ({depth} x {pivot:.0f}), farthest model part at {far[0][0]:.0f} m',
          'ok' if not lost else f'{len(lost)} OBJECTS BEHIND THE CARD, sky depth must be at least '
          f'{(far[0][0]+2.)/pivot:.3f}: '+', '.join(f'{name} ({layer}, {at:.0f} m)' for at,layer,name in lost[:6]), flush=True)


def gaps(sc, site, local, eye, cosine, sine, focal):
    """Look for bare sky between the last modelled ground and the painted distance.

    Hills and plains named after model_layers.DISTANT are painted on the sky card. The last tab
    lifts the camera and shows a little more of the card than the picture does. Whatever is drawn
    there has to continue downwards behind the nearer things, or a pale strip of sky opens.
    """
    import bpy
    import model_layers
    import numpy as np
    from city_skies import SKIES
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from bisect import bisect
    from math import atan2, cos, sin
    if site not in SKIES:
        return
    world = local.transposed()
    target = local @ Vector(sc.get('orbit_target', (0,0,3.76)))
    pivot = max(24., (target.y-eye.y)*cosine+(eye.z-target.z)*sine)
    card = pivot*SKIES[site].depth
    kinds, verts, faces = {}, [], []
    soil, plots, owners, starts = [], [], [], []
    # Sheets that no camera sees only give light or reflections. They cover nothing.
    for ob in sc.objects:
        if ob.type == 'MESH' and not ob.visible_camera:
            ob.hide_viewport = True
    bpy.context.view_layer.update()
    for ob in sc.objects:
        if ob.type != 'MESH' or not ob.data.vertices or ob.hide_render or not ob.visible_camera:
            continue
        try:
            kinds[ob.name] = model_layers.layer(site, ob)
        except (AttributeError, IndexError):
            continue
        if kinds[ob.name] == 'sky' and ob.name not in ('Sky', 'Afterglow', 'Sky • northern lights'):
            start, matrix = len(verts), local.to_4x4() @ ob.matrix_world
            verts.extend(matrix @ v.co for v in ob.data.vertices)
            faces.extend(tuple(start+i for i in q.vertices) for q in ob.data.polygons)
        elif kinds[ob.name] in ('land', 'paving'):
            start, matrix = len(soil), local.to_4x4() @ ob.matrix_world
            owners.append(ob.name); starts.append(len(plots))
            soil.extend(matrix @ v.co for v in ob.data.vertices)
            plots.extend(tuple(start+i for i in q.vertices) for q in ob.data.polygons)
    if not faces:
        return
    ground = BVHTree.FromPolygons(soil or [Vector((0,0,-900)),Vector((1,0,-900)),Vector((0,1,-900))], plots or [(0,1,2)])
    # Nobody sees a gap through a wall, but through smoke.
    clear = {name for name, kind in kinds.items() if kind in ('sky', 'steam')}
    distant = BVHTree.FromPolygons(verts, faces)
    ahead, right, up = Vector((0,cosine,-sine)), Vector((1,0,0)), Vector((0,sine,cosine))

    def painted(u, w):
        return distant.ray_cast(eye, ahead*focal+right*u+up*w)[0] is not None
    # The skyline of the card, one column for every half metre of the picture.
    tops = {}
    def top(u):
        k = round(u*2)
        if k not in tops:
            tops[k] = next((w for w in np.arange(19.,-9.,-.2) if painted(k/2, w)), None)
        return tops[k]
    graph = bpy.context.evaluated_depsgraph_get()
    worst, wide, columns, places, views = 0., 0, 0, [], []
    sunk, high = {}, 0.
    watch = world @ eye
    def shaded(u, w):
        # Sky that the picture shows, under a trail of smoke for example, is no gap.
        hit, _, _, _, ob, _ = sc.ray_cast(graph, watch, (world @ (ahead*focal+right*u+up*w)).normalized())
        return hit and ob.name in kinds and ob.name not in clear
    pitch = atan2(sine, cosine)
    for lean in (-1,1):
        yaw = min(.033,4.25/focal)*2-min(.019,2.55/focal)*lean
        down = pitch+min(.013,1.8/focal)*2+.0135
        far = pivot*1.018
        spot = Vector((eye.x+far*sin(yaw)*cos(down), eye.y+pivot*cosine-far*cos(yaw)*cos(down), eye.z+far*sin(down)-pivot*sine))
        f = Vector((-sin(yaw)*cos(down), cos(yaw)*cos(down), -sin(down)))
        r = Vector((cos(yaw), sin(yaw), 0))
        n = Vector((-sin(yaw)*sin(down), cos(yaw)*sin(down), cos(down)))
        origin = world @ spot
        views.append((spot, f, r, n))
        for u in np.arange(-22.5,22.6,.75):
            columns += 1
            bare, under = 0, {}
            for w in np.arange(-6.,15.,.1):
                ray = f*focal+r*float(u)+n*float(w)
                hit, _, _, _, ob, _ = sc.ray_cast(graph, origin, (world @ ray).normalized())
                if hit and ob.name not in clear:
                    continue
                # On the phone the painted things have moved to the card, and ground below them comes into view.
                below = ground.ray_cast(spot, ray)
                if below[0] is not None and not (hit and 'steam' in ob.name):
                    name = owners[bisect(starts, below[2])-1]
                    under[name] = under.get(name, 0)+1
                    continue
                at = spot+ray*((card-(spot-eye).dot(ahead))/ray.dot(ahead))-eye
                x, y = at.dot(right)*focal/card, at.dot(up)*focal/card
                edge = top(x)
                if edge is not None and y < edge-.1 and not painted(x, y) and shaded(x, y):
                    bare += 1
            worst, wide = max(worst, bare*.1), wide+(bare > 1)
            if sum(under.values()) > 1:
                high = max(high, sum(under.values())*.1)
                for name in under:
                    sunk.setdefault(name, []).append(float(u))
            if bare > 1:
                places.append(float(u))
    # Painted smoke lies on the card. A modelled stack below it would slide away.
    for ob in sc.objects:
        if kinds.get(ob.name) == 'sky' and '• steam' in ob.name:
            mouth = sum((local.to_4x4() @ ob.matrix_world @ v.co for v in ob.data.vertices[:37]), Vector())/37
            # A stack that is painted on the card itself keeps its smoke.
            inside = world @ (mouth+Vector((0,.02,-.15)))
            _, _, _, _, stack, _ = sc.ray_cast(graph, inside, world @ right, distance=2.)
            if stack and kinds.get(stack.name) == 'sky':
                continue
            drift = 0.
            for spot, f, r, n in views:
                shown = []
                for at in (mouth, eye+(mouth-eye)*(card/(mouth-eye).dot(ahead))):
                    ray = at-spot
                    shown.append(Vector((ray.dot(r), ray.dot(n)))*focal/ray.dot(f))
                drift = max(drift, (shown[1]-shown[0]).length)
            print(f'SMOKE {ob.name.split(" • ")[1]} moves {drift:.1f} m off its stack at the last tab',
                  'ok' if drift < .95 else 'draw it with plume(..., paint=False)', flush=True)
    share = sum(any(abs(u-v) < .3 for v in vs) for u in np.arange(-22.5,22.6,.75) for vs in [sum(sunk.values(), [])])/61
    if share > .03:
        print(f'CARD ground under the painted distance shows dark at the last tab, {high:.1f} m high, {share:.0%} of the width: '
              'END THIS GROUND where the painted distance begins: '
              +', '.join(f'{name} ({min(v):.0f} to {max(v):.0f} m)' for name,v in sunk.items()), flush=True)
    print(f'CARD bare sky under the distance at the last tab: {worst:.1f} m high, {wide/columns:.0%} of the width',
          'ok, filled with the colour above it when packed' if worst < .8 or wide/columns < .25 else
          'CONTINUE THE DISTANT GROUND DOWNWARDS behind the nearer things, '
          f'seen {min(places):.0f} to {max(places):.0f} m from the middle of the picture', flush=True)


def ripples(sc, site, local, eye, cosine, sine):
    """Compare the water in the picture with "water" in the catalog entry.

    The phone only moves water, and the bake only masks it, where the entry asks for it.
    """
    import bpy
    import numpy as np
    from mathutils import Vector
    from model_layers import HAZY_WATER
    from scene_cache import catalog
    marked = bool(next(item for item in catalog() if item['id'] == site).get('water'))
    span, shown = {}, set()
    graph, watch = bpy.context.evaluated_depsgraph_get(), local.transposed() @ eye
    for ob in sc.objects:
        if ob.type != 'MESH' or not ob.data.vertices or ob.hide_render or not ob.data.materials:
            continue
        # The same materials as in export_hillside.py. Barcelona paints a still sea with one of its own.
        if ob.data.materials[0] is None or ob.data.materials[0].name not in ('Fjord', 'Seine', 'Tagus', 'Whitewater', *HAZY_WATER):
            continue
        points = np.empty(len(ob.data.vertices)*3, np.float32)
        ob.data.vertices.foreach_get('co', points)
        matrix = np.array(local.to_4x4() @ ob.matrix_world)
        x, d, z = (points.reshape(-1,3) @ matrix[:3,:3].T + matrix[:3,3] - np.array(eye)).T
        axis = np.maximum(d*cosine-z*sine, .01)
        focal = next(item for item in catalog() if item['id'] == site)['perspectiveDistance']
        seen = (np.abs(x)*focal/axis < 21.12) & (np.abs(d*sine+z*cosine)*focal/axis < 22.35)
        if seen.any():
            span[ob.name] = int(seen.sum())
        # The packer and the Android tests want moving water in both pictures of such a scene. Look at points all
        # over its triangles, since the corners of a long pool may lie outside the picture.
        if len(shown) < 2 and len(ob.data.loop_triangles):
            face = np.array([tri.vertices[:] for tri in ob.data.loop_triangles])
            corner = np.stack((x, d, z), axis=1)[face]
            size = np.linalg.norm(np.cross(corner[:,1]-corner[:,0], corner[:,2]-corner[:,0]), axis=1)
            draw = np.random.default_rng(3)
            pick, share = draw.choice(len(face), 40_000, p=size/size.sum()), np.sqrt(draw.random((40_000,1)))
            turn = draw.random((40_000,1))
            spot = corner[pick,0]*(1-share)+corner[pick,1]*share*(1-turn)+corner[pick,2]*share*turn
            far = np.maximum(spot[:,1]*cosine-spot[:,2]*sine, .01)
            across, up = np.abs(spot[:,0])*focal/far, np.abs(spot[:,1]*sine+spot[:,2]*cosine)*focal/far
            for shape, inside in (('portrait', (across < 10.5) & (up < 22.35)), ('landscape', (across < 21.12) & (up < 15.36))):
                for at in spot[inside][:0 if shape in shown else 1500]:
                    ray = local.transposed() @ Vector(at.tolist())
                    hit, _, _, _, on, _ = sc.ray_cast(graph, watch, ray.normalized())
                    if hit and on.name == ob.name:
                        shown.add(shape)
                        break
    if span or marked:
        names = ', '.join(sorted(span, key=span.get, reverse=True)[:4]) or 'none in the picture'
        print(f'WATER {names}:', 'ok' if bool(span) == marked else
              'SET "water": true in the catalog entry' if span else 'REMOVE "water" from the catalog entry', flush=True)
    if span and marked and len(shown) < 2:
        print(f'WATER shows in {" and ".join(shown) or "neither"} only: MOVE some of it into the other picture as well, or draw it with '
              'another material and take "water" out of the catalog entry', flush=True)


def buried(sc, site, local, eye, cosine, sine, focal):
    """Find ground cover that lies on a modelled slab instead of on the ground.

    The phone's model has the ground with the cover painted on it, but no cover of its own. A slab under a
    patch bakes black, since no light gets between the two, and the black shows on the phone.
    """
    from collections import Counter
    import bpy
    import model_layers
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    kinds = {}
    for ob in sc.objects:
        if ob.type == 'MESH' and ob.data.polygons and not ob.hide_render:
            try:
                kinds[ob] = model_layers.layer(site, ob)
            except (AttributeError, IndexError):
                pass
    if 'cover' not in kinds.values():
        return
    meshes, names = {'land': ([], []), 'architecture': ([], [])}, []
    for ob, kind in kinds.items():
        if kind in meshes:
            verts, faces = meshes[kind]
            start = len(verts)
            verts.extend(ob.matrix_world @ v.co for v in ob.data.vertices)
            faces.extend(tuple(start+i for i in q.vertices) for q in ob.data.polygons)
            if kind == 'architecture':
                names.extend([ob.name]*len(ob.data.polygons))
    ground, slabs = (BVHTree.FromPolygons(*meshes[k]) if meshes[k][1] else None for k in ('land', 'architecture'))
    if slabs is None:
        return
    dg = bpy.context.evaluated_depsgraph_get()
    draw, spot = np.random.default_rng(5), local.transposed() @ eye
    # Pixels of a picture 1500 high, as black.py counts them.
    scale, down = focal*1500/44.7, Vector((0,0,-1))
    dark, where = Counter(), {}
    for ob, kind in kinds.items():
        if kind != 'cover':
            continue
        ob.data.calc_loop_triangles()
        turned, shift = ob.matrix_world.to_3x3(), ob.matrix_world.translation
        for face in ob.data.loop_triangles:
            a, b, c = (turned @ ob.data.vertices[i].co+shift for i in face.vertices)
            normal = (b-a).cross(c-a)
            size = normal.length/2
            # Leave out blades of grass, which only throw a little shade.
            if size < .012 or abs(normal.z) < size:
                continue
            view = spot-(a+b+c)/3
            pixels = abs(normal.dot(view))/2/view.length*(scale/view.length)**2
            tries = min(5000, int(pixels/12)+1)
            for u, v in draw.random((tries, 2)):
                if u+v > 1:
                    u, v = 1-u, 1-v
                at = a+(b-a)*u+(c-a)*v
                x, d, z = local @ at-eye
                axis = d*cosine-z*sine
                if axis < 1 or abs(x)*focal/axis > 21.12 or abs(d*sine+z*cosine)*focal/axis > 22.35:
                    continue
                top = at+Vector((0,0,.002))
                hit = slabs.ray_cast(top, down, .12)
                # Whatever lies level with the patch or just above it catches light. A face seen from
                # below means that the point is inside a wall.
                if hit[0] is None or hit[3] < .0025 or hit[1].z < .5:
                    continue
                under = ground.ray_cast(top, down, .12) if ground else (None,)
                if under[0] is not None and under[3] <= hit[3]:
                    continue
                # Seen from the camera, not inside an edging stone. Another patch above changes nothing.
                over = sc.ray_cast(dg, top, (spot-at).normalized())
                if not over[0] or kinds.get(over[4].original) == 'cover':
                    dark[ob.name, names[hit[2]]] += pixels/tries
                    where.setdefault((ob.name, names[hit[2]]), []).append(
                        (.5+x*focal/axis/42.24, .5-(d*sine+z*cosine)*focal/axis/44.7))
    rows = [(n, pair) for pair, n in dark.most_common(6) if n > 150]
    print('COVER', 'ok' if not rows else 'BAKES BLACK: '+', '.join(
        '{} on {} ({:.0f} px, {:.2f}-{:.2f} x {:.2f}-{:.2f})'.format(*pair, n, *np.percentile(
            np.array(where[pair]), (5, 95), axis=0).T.ravel()) for n, pair in rows), flush=True)


def edges(sc, site, local, eye, cosine, sine, focal):
    """Look for bare places along the lower edge of the screen, the way checkGround of the Android test does.

    The first tab with the phone tilted fully down shows a strip below the picture, and every tab a little more on
    both sides. Only ground, water and buildings fill it. Leaves and paving are blended over them and do not count.
    """
    import model_layers
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from math import atan2, cos, sin
    target = local @ Vector(sc.get('orbit_target', (0,0,3.76)))
    pivot = max(24., (target.y-eye.y)*cosine+(eye.z-target.z)*sine)
    verts, faces = [], []
    for ob in sc.objects:
        if ob.type != 'MESH' or not ob.data.vertices or ob.hide_render or not ob.visible_camera or ob.name in ('Sky', 'Afterglow'):
            continue
        try:
            layer = model_layers.layer(site, ob)
        except (AttributeError, IndexError):
            continue
        if layer in ('sky', 'steam', 'leaves', 'flowers', 'paving', 'cover', None):
            continue
        points = np.empty(len(ob.data.vertices)*3, np.float32)
        ob.data.vertices.foreach_get('co', points)
        matrix = np.array(local.to_4x4() @ ob.matrix_world)
        points = points.reshape(-1,3) @ matrix[:3,:3].T + matrix[:3,3]
        x, d, z = (points-np.array(eye)).T
        axis = np.maximum(d*cosine-z*sine, .01)
        u, w = x*focal/axis, (d*sine+z*cosine)*focal/axis
        # Whatever lies above the horizon or well inside the picture has no part in its edge.
        if not ((w < -14.) | (np.abs(u) > 9.)).any():
            continue
        start = len(verts)
        verts.extend(map(tuple, points.tolist()))
        faces.extend(tuple(start+i for i in q.vertices) for q in ob.data.polygons)
    if not faces:
        return
    solid = BVHTree.FromPolygons(verts, faces)
    pitch, worst, share, sides, names = atan2(sine, cosine), 0., 0., 0, set()
    for shape,span,rise in (('phone',22.69,48.28),('landscape',45.62,33.18)):
        for step in range(3):
            for lean in (-1,1):
                for tilt in (-1,1):
                    yaw = min(.033,4.25/focal)*step-min(.019,2.55/focal)*lean
                    down = pitch+min(.013,1.8/focal)*step-.0135*tilt
                    far = pivot*(1.+.009*step)
                    spot = Vector((eye.x+far*sin(yaw)*cos(down), eye.y+pivot*cosine-far*cos(yaw)*cos(down), eye.z+far*sin(down)-pivot*sine))
                    f = Vector((-sin(yaw)*cos(down), cos(yaw)*cos(down), -sin(down)))
                    r = Vector((cos(yaw), sin(yaw), 0))
                    n = Vector((-sin(yaw)*sin(down), cos(yaw)*sin(down), cos(down)))
                    def bare(u, w):
                        return solid.ray_cast(spot, f*focal+r*float(u)+n*float(w))[0] is None
                    floor = -.4995*rise
                    empty = [u for u in np.linspace(-.4995*span,.4995*span,64) if bare(u, floor)]
                    if len(empty) > 1:
                        high = max(next((k*.1 for k in range(1,60) if not bare(u, floor+k*.1)), 6.) for u in empty[::4])
                        worst, share = max(worst, high), max(share, len(empty)/64)
                        names.add(f'{shape}, tab {step+1}')
                    lost = sum(bare(side*.4995*span, w) for side in (-1,1) for w in np.linspace(-.076*rise,-.499*rise,24))
                    if lost > 1:
                        sides = max(sides, lost)
                        names.add(f'{shape}, tab {step+1}')
    where = '; '.join(sorted(names))
    if worst:
        print(f'CARD bare strip along the lower edge with the phone tilted: {worst:.1f} m high, {share:.0%} of the width ({where}): '
              f'LET GROUND AND WATER BEGIN {worst+.6:.1f} m of picture height farther below the picture, at row 1.07 of the frame', flush=True)
    if sides:
        print(f'CARD bare places at the sides of the picture with the phone tilted ({where}): '
              'CONTINUE GROUND OR WATER farther to the side', flush=True)
    if not worst and not sides:
        print('CARD lower edge and sides covered on every tab at every tilt: ok', flush=True)


def daylight(sc, site, local, eye, cosine, sine, focal, bias):
    """Say where the low sun stands on the phone, whether something hides it, and where it would stand free.

    The evening sun follows sun_x and sun_z of the sky, the dawn sun stands mirrored. The cards with the price and
    the time reach down to .305 of the phone's height, with a narrow gap between them at .235 to .262.
    """
    import bpy
    from mathutils import Matrix
    from hillside import back, frames, sky_plan
    sun = sc.objects.get('Afterglow')
    if not sun or not sky_plan:
        return
    now, start, on_phone = sc.frame_current, local.transposed() @ eye, phone(810/1818, bias, focal, eye, cosine, sine)
    sc.frame_set(frames['evening'])
    graph = bpy.context.evaluated_depsgraph_get()
    base = sun.evaluated_get(graph).matrix_world @ Matrix.Translation(-sun.evaluated_get(graph).location)
    ring = [v.co for v in sun.data.vertices]
    ring = [ring[round(k*len(ring)/12)] for k in range(12)]

    def spot(x, z):
        # The disc hangs a little above sun_z, by a relief that is nought in a city.
        frame = base @ Matrix.Translation(back(x, z+.12, 79))
        return frame, on_phone(*(local @ frame.translation))

    def covered(frame, most=99):
        names = {}
        for point in [frame.translation]+[frame @ (co*share) for share in (.55, .95) for co in ring]:
            way, at = (point-start).normalized(), start
            while (point-at).dot(way) > .5:
                hit, where, _, _, ob, _ = sc.ray_cast(graph, at, way, distance=(point-at).dot(way)-.3)
                if not hit:
                    break
                if not ob.name.startswith(('Sky', 'Afterglow')) and ' • steam' not in ob.name:
                    names[ob.name] = names.get(ob.name, 0)+1
                    break
                at = where+way*.02
            if sum(names.values()) > most:
                break
        return names

    x, z = sky_plan.sun_x, sky_plan.sun_z
    poor = 0
    for phase, side in (('evening', 1), ('dawn', -1)):
        frame, (u, v) = spot(side*x, z)
        names = covered(frame)
        share = sum(names.values())/25
        said = 'ok'
        if .236 < v-.010 and v+.010 < .263:
            said = 'ok, in the gap between the two cards'
        elif v < .314:
            said = 'BEHIND THE CARDS, which end at .305'
        elif not .02 < u < .98:
            said = 'OUTSIDE the phone'
        if share > .4:
            said = f'HIDDEN by {share*100:.0f} %: '+', '.join(sorted(names, key=names.get, reverse=True)[:3])
        if not said.startswith('ok'):
            poor += 1 if phase == 'dawn' else 2
        print(f'SUN {phase} at {u:.2f}, {v:.3f}', said, flush=True)
    if poor > 1:
        # The evening counts most. Look for open sky below the cards first, then for the gap between them.
        best = None
        for step in range(0, 26):
            for way in ((1, -1) if step else (1,)):
                across = abs(x)+way*step*.3
                if not 1.5 <= across <= 8.6:
                    continue
                across = across if x > 0 else -across
                for wanted in (.316, .320, .324, .330, .336, .249):
                    high = z
                    for _ in range(4):
                        high += (spot(across, high)[1][1]-wanted)/.0255
                    frame, (u, v) = spot(across, high)
                    if not .05 < u < .95 or abs(v-wanted) > .002:
                        continue
                    evening = sum(covered(frame, 5).values())
                    if evening > 5:
                        continue
                    dawn = sum(covered(spot(-across, high)[0], 12).values())
                    cost = evening*.12+min(dawn, 13)*.05+step*.045+(1.2 if wanted < .3 else 0)
                    if best is None or cost < best[0]:
                        best = cost, across, high, u, v, evening, dawn
        if best:
            _, across, high, u, v, evening, dawn = best
            print(f'SUN try "sun_x": {across:.2f}, "sun_z": {high:.2f}: evening at {u:.2f}, {v:.3f}'
                  f'{" in the gap between the cards" if v < .3 else ""}, {evening*4} % of it hidden, {dawn*4} % at dawn', flush=True)
        else:
            print('SUN finds no open sky: the skyline is too high, leave it', flush=True)
    sc.frame_set(now)


def in_blender():
    from math import atan2, cos, sin
    from time import monotonic
    import bpy
    from mathutils import Matrix, Vector
    import model_layers
    from hillside import C, S, focus, frames, pitch, sc, xyz
    from render_memory import patiently, turn
    opts = options(sys.argv[sys.argv.index('--')+1:][-1].split('\x1f'))
    totals = {}
    for ob in sc.objects:
        if ob.type != 'MESH':
            continue
        try:
            layer = model_layers.layer(opts.site, ob)
        except (AttributeError, IndexError):
            layer = '?'
        row = totals.setdefault(layer, [0, 0])
        ob.data.calc_loop_triangles()
        row[0] += len(ob.data.loop_triangles)
        row[1] += 1
    print('TRIANGLES total', sum(t for t,_ in totals.values()), '|',
          ', '.join(f'{k} {t} in {n}' for k,(t,n) in sorted(totals.items(), key=lambda r:-r[1][0])), flush=True)
    lamps = sum(ob.type == 'LIGHT' for ob in sc.objects)
    print('LAMPS', lamps, flush=True)
    camera = sc.camera
    local = Matrix(((C,-S,0),(S,C,0),(0,0,1)))
    eye = local @ camera.location
    look = local @ (camera.matrix_world.to_3x3() @ Vector((0,0,-1)))
    cosine, sine = look.y, -look.z
    from scene_cache import catalog, drafts
    entry = next(scene for scene in catalog() if scene['id'] == opts.site)
    if entry.get('collection') == 'Cities':
        print('CAMERA', focus, *eye, cosine, sine, entry.get('portraitBias', 0), flush=True)
        points = drafts().get(opts.site, {}).get('landmarks') or tested(opts.site)
        for x,d,z in points:
            for aspect in (810/1818, 720/1280):
                u, v = phone(aspect, entry.get('portraitBias', 0), focus, eye, cosine, sine)(x,d,z)
                good = .03 <= u <= .97 and .323 <= v <= .607
                print(f'LANDMARK ({x}, {d}, {z}) on {aspect:.2f} at {u:.3f}, {v:.3f}', 'ok' if good else
                      'OUTSIDE 0.03-0.97 x 0.323-0.607', flush=True)
        if not points and opts.site in drafts():
            print('LANDMARK none yet. Add 4-6 key points of the landmark to the draft as "landmarks": [[x, d, z], ...]', flush=True)
        reach(sc, opts.site, local, eye, cosine, sine)
        ripples(sc, opts.site, local, eye, cosine, sine)
        if opts.check:
            gaps(sc, opts.site, local, eye, cosine, sine, focus)
            buried(sc, opts.site, local, eye, cosine, sine, focus)
            edges(sc, opts.site, local, eye, cosine, sine, focus)
            daylight(sc, opts.site, local, eye, cosine, sine, focus, entry.get('portraitBias', 0))
    if opts.rows:
        print('LANDMARK rows', tree_rows(sc, opts.site, local.transposed() @ Vector((0,1,0))), flush=True)
    if opts.overlaps:
        import coplanar
        coplanar.report(sc, C, S)
    if opts.check or opts.rows or opts.overlaps:
        return
    if opts.far:
        # The far tab with the phone tilted, following ModelCamera.move.
        target = local @ Vector(sc.get('orbit_target', (0,0,3.76)))
        pivot = max(24., (target.y-eye.y)*cosine+(eye.z-target.z)*sine)
        yaw = min(.033,4.25/focus)*2+min(.019,2.55/focus)
        down = atan2(sine,cosine)+min(.013,1.8/focus)*2+.0135
        far = pivot*1.018
        camera.location = xyz(eye.x+far*sin(yaw)*cos(down),
                              eye.y+pivot*cosine-far*cos(yaw)*cos(down),
                              eye.z+far*sin(down)-pivot*sine)
        camera.rotation_euler = xyz(-sin(yaw)*cos(down),cos(yaw)*cos(down),-sin(down)).to_track_quat('-Z','Y').to_euler()
    # City cameras share one centre. Show the union of both crops, like the bake.
    aspect = 42.24/44.7 if sc.get('city_view') else sc.render.resolution_x/sc.render.resolution_y
    sc.render.resolution_y = opts.height
    sc.render.resolution_x = round(opts.height*aspect)
    if opts.plan:
        camera.data.type = 'ORTHO'
        camera.data.ortho_scale = 150
        camera.location = xyz(0,30,160)
        # Up in the image is away from the reference camera.
        forward = xyz(0,1,0)
        camera.matrix_world = Matrix.Translation(camera.location) @ Matrix((
            (xyz(1,0,0).x,forward.x,0),(xyz(1,0,0).y,forward.y,0),(0,0,1))).to_4x4()
        camera.data.clip_end = 1000
        sc.render.resolution_x = sc.render.resolution_y = 1100
        for name in ('Sky','Afterglow'):
            if name in sc.objects:
                sc.objects[name].hide_render = True
    if opts.zoom:
        x0,y0,x1,y1 = opts.zoom
        # Spend the pixels on the crop, at up to four times the full frame.
        scale = min(5., 1050/(opts.height*(y1-y0)), 1250/(opts.height*aspect*(x1-x0)))
        sc.render.resolution_y = round(opts.height*scale)
        sc.render.resolution_x = round(opts.height*aspect*scale)
        sc.render.use_border = sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x = x0, x1
        sc.render.border_min_y, sc.render.border_max_y = 1-y1, 1-y0
    kind = 'plan' if opts.plan else 'far' if opts.far else 'zoom' if opts.zoom else 'full'
    start = monotonic()
    # Blender holds on to the memory until it quits, so keep the turn just as long.
    global place
    place = turn(OUT/'.processor', OUT/'.gpu')
    if place.__enter__().name == '.processor':
        sc.cycles.device = 'CPU'
    print('WAITED', round(monotonic()-start), flush=True)
    for phase in opts.phases:
        sc.frame_set(frames[phase])
        path = OUT/f'{opts.site}-{kind}-{phase}{opts.tag}.png'
        sc.render.filepath = str(path)
        patiently(bpy.ops.render.render, write_still=True)
        print('RENDERED', path, flush=True)


def board(path, city, full, camera=None):
    """Mark the phone and landscape crops, plus the gap in the dashboard."""
    from PIL import Image, ImageDraw
    with Image.open(path) as source:
        image = source.convert('RGB')
    if full and city and camera:
        focal, x, y, z, cosine, sine, bias = camera
        aspect = 810/1818
        project = phone(aspect, bias, focal, (x,y,z), cosine, sine)
        # Two points on the reference plane give the linear screen mapping.
        span, rise = 42.24*1.08, 44.7*1.08
        def screen(u, v):
            # A point on the plane at the reference distance, u and v in metres.
            return project(x+u, y+focal*cosine+v*sine, z-focal*sine+v*cosine)
        (u0,v0),(u1,v1) = screen(0,0), screen(1,-1)
        w, h = image.size
        left, right = (((t-u0)/(u1-u0)/span+.5)*w for t in (0,1))
        top, bottom = (((t-v0)/(v1-v0)/rise+.5)*h for t in (0,1))
        view = image.crop(tuple(map(round,(left,top,right,bottom)))).resize((560,round(560/aspect)), Image.LANCZOS)
        shade = ImageDraw.Draw(view, 'RGBA')
        for a,b in ((.075,.235),(.262,.305),(.625,.9)):
            shade.rounded_rectangle((24,b and view.height*a,536,view.height*b), 26, fill=(20,24,32,60),
                                    outline=(255,255,255,120))
        view.save(path.with_name(path.name.replace('-full-','-phone-')).with_suffix('.jpg'), quality=88)
    if full:
        w, h = image.size
        d = ImageDraw.Draw(image, 'RGBA')
        if city:
            left, right = w*579/2304, w*1725/2304
            top, bottom = h*381/2438, h*2057/2438
            for x in (left, right):
                d.line((x, 0, x, h), fill=(255,255,255,110), width=1)
            for y in (top, bottom):
                d.line((0, y, w, y), fill=(255,255,255,70), width=1)
        else:
            left, right = 0, w-1
        # The landmark should sit between the price and the chart.
        for f in (.33, .6):
            for x in (left, right-14):
                d.rectangle((x, h*f-1, x+14, h*f+1), fill=(255,80,60,220))
    target = path.with_suffix('.jpg')
    image.save(target, quality=88)
    path.unlink()
    return target


def launch(argv):
    import fcntl
    import os
    import subprocess
    import time
    sys.path.insert(0, str(ROOT/'tools'))
    from scene_cache import catalog
    opts = options(argv)
    entry = {scene['id']: scene for scene in catalog()}.get(opts.site)
    if entry is None:
        sys.exit(f'Unknown scene {opts.site}. Add viewer/drafts/{opts.site}.json first.')
    OUT.mkdir(parents=True, exist_ok=True)
    generator = 'hillside.py' if opts.site == 'alpine' else 'landscapes.py'
    command = ['blender', '-b', '--factory-startup', '--python-exit-code', '1', '-P', 'tools/'+generator,
               '-P', 'tools/preview_scene.py', '--', str(opts.height), str(opts.samples)]
    command.append(opts.site)
    command += ['metal', 'review'] if sys.platform == 'darwin' else ['review']
    if opts.wide:
        command.append('wide')
    # Everything after this belongs to the second script.
    command.append('\x1f'.join(argv))
    start = time.monotonic()
    slot = None
    while slot is None:
        for i in range(SLOTS):
            handle = open(OUT/f'.slot-{i}', 'w')
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                slot = handle
                break
            except BlockingIOError:
                handle.close()
        else:
            time.sleep(1)
    waited = time.monotonic()-start
    # The same scene may be looked at from several sides at once.
    log = OUT/f'{opts.site}-{os.getpid()}.log'
    with log.open('w') as stream:
        result = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
    slot.close()
    lines = log.read_text(errors='replace').splitlines()
    log.replace(OUT/f'{opts.site}.log')
    camera = None
    for line in lines:
        if line.startswith(('TRIANGLES', 'LAMPS', 'LANDMARK', 'DEPTH', 'WATER', 'CARD', 'SMOKE', 'COVER', 'SUN', 'SPECKS')):
            print(line)
        elif line.startswith('WAITED '):
            waited += int(line.split()[1])
        elif line.startswith('CAMERA '):
            camera = tuple(map(float, line.split()[1:]))
        elif line.startswith('RENDERED '):
            path = Path(line[9:])
            print(board(path, entry.get('collection') == 'Cities', not (opts.zoom or opts.plan),
                        None if opts.far or opts.zoom or opts.plan else camera))
    print(f'{time.monotonic()-start:.0f} s, {waited:.0f} s waiting')
    if result.returncode:
        print('\n'.join(lines[-28:]))
    sys.exit(result.returncode)


if __name__ == '__main__':
    try:
        import bpy
    except ImportError:
        launch(sys.argv[1:])
    else:
        in_blender()
