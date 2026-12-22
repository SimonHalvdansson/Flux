"""Unwrap architectural meshes in camera-aligned metres for Cycles.

There is no texture projection through the assembled scene. A chimney, a
window and the wall behind the window all get their own lighting samples.
"""
import bpy
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from model_layers import GLAZING, VEHICLE, SWELL

WIDTH = 2048
# R2 sequence. Keep the visibility probes away from seams and borders.
INTERIOR = [(.04 + .92 * (k * .754877666 % 1), .04 + .92 * (k * .569840291 % 1))
            for k in range(1, 25)]


def vertices(mesh):
    xyz = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get("co", xyz.ravel())
    return xyz


def coordinates(ob, transform, xyz=None):
    if xyz is None:
        xyz = vertices(ob.data)
    matrix = np.asarray(transform @ ob.matrix_world, dtype=np.float32)
    return xyz @ matrix[:3, :3].T + matrix[:3, 3]


def polygons(mesh, matrix):
    """Keep rectangular charts intact. Triangulate concave n-gons in Blender."""
    num = len(mesh.polygons)
    starts = np.empty(num + 1, np.int32)
    mesh.polygons.foreach_get("loop_start", starts[:-1])
    starts[-1] = len(mesh.loops)
    slots = np.empty(num, np.int32)
    mesh.polygons.foreach_get("material_index", slots)
    size = np.diff(starts)
    loops = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", loops)
    simple = size <= 4
    corners = starts[:-1][simple, None] + np.minimum(np.arange(4), size[simple, None]-1)
    smooth = np.empty(num, bool)
    mesh.polygons.foreach_get('use_smooth', smooth)
    if not simple.all():
        tri = np.empty((len(mesh.loop_triangles), 3), np.int32)
        sources = np.empty(len(tri), np.int32)
        mesh.loop_triangles.foreach_get("loops", tri.ravel())
        mesh.loop_triangles.foreach_get("polygon_index", sources)
        other = ~simple[sources]
        corners = np.concatenate((corners, tri[other][:, [0, 1, 2, 2]]))
        order = np.concatenate((np.flatnonzero(simple), sources[other]))
        slots, smooth = slots[order], smooth[order]
    # Each chart has its own vertices. Preserve the artist's original
    # corner normals across chart boundaries, including sharp end caps.
    normals = np.zeros((*corners.shape, 3), np.float32)
    if smooth.any():
        original = np.empty((len(loops),3), np.float32)
        mesh.corner_normals.foreach_get('vector', original.ravel())
        inverse = np.asarray(matrix.to_3x3().inverted_safe(), np.float32)
        world = original[corners[smooth]] @ inverse
        normals[smooth] = world/np.maximum(np.linalg.norm(world, axis=2, keepdims=True), 1e-8)
    return loops[corners], slots, normals


def tag(material):
    if material.name == 'Low iron glass':
        return GLAZING
    return 0


def geometry(objects, rotation):
    points, faces, effects, slots, shading, materials = [], [], [], [], [], []
    originals = []
    lookup = {}
    total = 0
    for ob in objects:
        if not ob.data.polygons:
            continue
        originals.append(vertices(ob.data))
        pos = coordinates(ob, rotation, originals[-1])
        f, indices, normals = polygons(ob.data, rotation @ ob.matrix_world)
        shading.append(normals)
        local = []
        for material in ob.data.materials:
            if material not in lookup:
                lookup[material] = len(materials)
                materials.append(material)
            local.append(lookup[material])
        if not local:
            raise ValueError("Missing material in " + ob.name)
        slots.append(np.asarray(local, np.int32)[indices])
        sway = ob.get('breeze', 0)
        if ob.get('actor') or ob.get('swell'):
            flags = np.full(len(pos), SWELL if ob.get('swell') else VEHICLE, np.uint16)
        elif sway == 1:
            delta = abs(pos[:, 0] - pos[0, 0])
            flags = 128 + np.rint(127 * delta / max(delta.max(), .0001)).astype(np.uint16)
        else:
            flags = np.full(len(pos), round(124 * sway), np.uint16)
        effects.append(flags)
        points.append(pos)
        faces.append(f + total)
        total += len(pos)
    arrays = points, faces, effects, slots, shading, originals
    return tuple(np.concatenate(v) for v in arrays) + (materials,)


def chart_weights(face, area, moving, view, exposed, indices):
    """Spend the most texels on exposed surfaces inside the two camera crops.

    The full orbital guard band remains drawable. A roof glimpsed at the
    edge of a tilt or a wall mostly behind shopfronts needs fewer samples
    than an equally large surface in the middle of the scene.
    """
    weights = np.ones(len(face), np.float32)
    test = np.flatnonzero((area > 100) & ~moving)
    if not len(test):
        return weights
    a,b,c,d = face[test].transpose(1,0,2)
    eye = Vector(view.eye)
    visible = np.zeros(len(test), np.float32)
    half_width = 23.3 if view.city else 19.25
    probes = INTERIOR[:12]
    for u,v in probes:
        p = (a*(1-u)+b*u)*(1-v) + (d*(1-u)+c*u)*v
        x,y,_ = np.abs(view.project(p)).T
        portrait = (x <= 11.8) & (y <= 24.6)
        wide = (x <= half_width) & (y <= 17.)
        for i in np.flatnonzero(portrait | wide):
            ray = Vector(p[i])-eye
            if exposed(eye, ray, indices[test[i]]):
                visible[i] += 1
    # A thin reveal needs to keep its colour when the eye moves past
    # a column. Never discard a polygon on the strength of these probes.
    weights[test] = .49 + .51*np.sqrt(visible/len(probes))
    return weights


def visible(objects, view):
    pts, polys, flags, slots, shading, originals, materials = geometry(objects, view.rotation)
    tags = np.asarray([tag(m) for m in materials], np.uint16)[slots]
    moving = np.isin(flags[polys[:,0]], (VEHICLE, SWELL))
    flags = np.maximum(flags[polys], np.where(moving, 0, tags)[:,None])
    # A train or bus must not cull the platform behind it. Test other actors
    # independently for the same reason. Do not include leaves or flags here.
    static = flags[:, 0] == 0
    positions = view.project(pts)
    half = np.array((26 if view.city else 22, 26), dtype=np.float32)
    distance = np.maximum(positions[:, 2:3], 1)
    # Bound the angular change across the full camera and sensor travel.
    limit = half + np.abs(1. - view.pivot / distance) * view.focal * [.093, .052]
    outside = np.concatenate((positions[:, :2] < -limit, positions[:, :2] > limit,
                              positions[:, 2:] < view.near), axis=1)
    inside = ~outside[polys].all(1).any(1) | moving
    polys, slots, flags, static = (v[inside] for v in (polys, slots, flags, static))
    face = pts[polys]
    # Quad diagonals give twice the area and are stable on pinched ends.
    normal = np.cross(face[:, 1] - face[:, 3], face[:, 2] - face[:, 0])
    magnitude = np.linalg.norm(normal, axis=1)
    normal /= np.maximum(magnitude[:, None], 1e-10)
    center = face.mean(axis=1)
    sight = center - view.eye
    distance = np.maximum(np.linalg.norm(sight, axis=1), 1.)
    dot = (sight * normal).sum(axis=1) / distance
    ratio = view.focal / distance
    px = 56 * ratio
    area = .5 * magnitude * px**2 * np.minimum(1., np.abs(dot) + .12)
    keep = (area >= .075) & (magnitude > 1e-9)
    print('In frustum', len(face), 'candidates', int(keep.sum()), flush=True)
    # Occlusion tests at the camera path extrema. Test several points around
    # large polygons to retain surfaces partly hidden by a window or a mast.
    source = np.flatnonzero(static & (area > 1))
    blockers = polys[source]
    blockers = [p if p[2] != p[3] else p[:3] for p in blockers.tolist()]
    bvh = BVHTree.FromPolygons(pts.tolist(), blockers)
    del blockers, pts
    eyes = [Vector(view.eye + view.pivot * np.array(v)) for v in (
        (0, 0, 0), (-.021, 0, -.018), (-.021, 0, .018), (.034, -.014, .014),
        (.087, -.032, .043), (.087, -.032, -.003), (.061, -.032, .05))]
    cast = bvh.ray_cast

    flip = dot > 0

    def exposed(eye, ray, index):
        # The centre of a twisted quad can lie behind one of its own
        # triangles. Hitting that triangle confirms that the face is
        # visible, just as a clear ray to a planar face would.
        hit, _, blocker, _ = cast(eye, ray, ray.length-.003)
        return hit is None or source[blocker] == index

    def seen(p, i):
        for eye in eyes:
            ray = p - eye
            if exposed(eye, ray, i):
                # The reference eye may be just behind a quay wall that
                # comes into view on the next tab. Bake the side visible
                # from this eye or the receiver would be inside the bank.
                if eye is not eyes[0] and abs(dot[i]) < .22:
                    flip[i] = ray.dot(Vector(normal[i])) > 0
                return True
        return False

    radius = np.max(np.linalg.norm(face-center[:, None], axis=2), axis=1)*px
    active = keep & ~moving[inside]
    sample_corner = np.full(len(face), -1, np.int8)
    for i in np.nonzero(active)[0]:
        c = Vector(center[i])
        if seen(c, i):
            continue
        if radius[i] >= 3 or flags[i, 0] != 0:
            quad = [Vector(p) for p in face[i]]
            # A sash can hide all four corners and the centre of its
            # glazing. Probe between the bars, even on a small window,
            # and remember an exposed point for the single-colour bake.
            if area[i] >= 9 and polys[i,2] != polys[i,3]:
                for j,p in enumerate(quad):
                    if seen(p.lerp(c,.5), i):
                        sample_corner[i] = j
                        break
                if sample_corner[i] >= 0:
                    continue
            if any(seen(p.lerp(c, .03), i) for p in quad):
                continue
            if radius[i] >= 14 and any(seen(p.lerp(c, .46), i) or
                    seen(p.lerp(quad[j-1], .5).lerp(c, .05), i) for j,p in enumerate(quad)):
                continue
            # Window grids, cornices and shopfronts can hide every regular
            # sample without hiding the wall between them. Check the interior
            # at staggered points before discarding a substantial polygon.
            if area[i] >= 640:
                a, b, c0, d = quad
                if any(seen(a.lerp(b, u).lerp(d.lerp(c0, u), v), i)
                       for u, v in INTERIOR):
                    continue
        keep[i] = False
    # Filter out subpixel filigree first on very dense city models. Never
    # reduce a silhouetted hero to a regular screen mesh.
    if keep.sum() > 115000:
        priority = area + np.minimum(radius, 48) * .036 + (flags[:, 0] != 0) * 50
        priority[~keep] = 0
        keep[np.argpartition(priority, -115000)[:-115000]] = False
    face, normal, slots, flags, flip, ratio, sight = (
        a[keep] for a in (face, normal, slots, flags, flip, ratio, sight))
    weight = chart_weights(face, area[keep], moving[inside][keep], view, exposed, np.flatnonzero(keep))
    del cast, bvh
    # Normalise the winding for baking only. Both sides remain drawable.
    normal[flip] *= -1
    sample_corner = sample_corner[keep]
    swap = flip & (sample_corner >= 0)
    sample_corner[swap] = (2-sample_corner[swap])%4
    original = originals[polys[keep]]
    shading = shading[inside][keep]
    for data in (face, flags, shading, original):
        data[flip, :3] = data[flip, 2::-1]
    shading[np.einsum('ijk,ik->ij', shading, normal) < 0] *= -1
    # A triangle had a duplicate final vertex. Restore that convention.
    tri = np.all(face[:,0] == face[:,3], axis=1)
    for data in (face, flags, shading, original):
        data[tri, 3] = data[tri, 2]
    print('Baking', len(face), 'polygons', flush=True)
    edge = face - np.roll(face, 1, axis=1)
    length = np.linalg.norm(edge, axis=2)
    u = edge[np.arange(len(edge)), np.argmax(length, axis=1)]
    v = np.cross(normal, u)
    u = np.cross(v, normal)
    axes = np.stack((u,v), axis=1)
    axes /= np.maximum(np.linalg.norm(axes, axis=2, keepdims=True), 1e-10)
    coord = np.einsum('ijk,ilk->ijl', face-face[:, :1], axes)
    coord -= coord.min(axis=1, keepdims=True)
    extent = np.maximum(coord.max(axis=1), 1e-6)
    sight /= np.linalg.norm(sight, axis=1, keepdims=True)
    shortening = np.einsum('ijk,ik->ij', axes, sight)
    projected = np.sqrt(np.maximum(.024, 1.-shortening**2))
    # On a pitched roof seen almost edge-on the two projected axes can
    # point in nearly the same direction. Avoid charging for the entire
    # bounding rectangle of those axes. Allow for the change under tilt.
    coverage = (np.abs(dot[keep])+.09) / projected.prod(axis=1)
    weight *= np.sqrt(np.clip(coverage, .42, 1.))
    # Fine courses on curved roofs can cross several narrow faces. Let
    # their material request more samples from the same fixed-size atlas.
    density = np.array([m.get('bake_density',1.) for m in materials],np.float32)
    weight *= density[slots]
    size = extent * (ratio*weight)[:, None] * projected
    return face, normal, shading, original, flags, slots, materials, coord / extent[:, None], size, sample_corner


def layout(size, view):
    """Height-sorted shelves. Each independent chart gets a filtering gutter."""
    capacity = view.chart_height
    for density in range(70, 4, -1):
        dims = np.minimum(np.ceil(size*density).astype(np.int32), 592)
        mapped = (dims[:, 0] >= 4) & (np.prod(dims, axis=1) >= 64)
        rect = np.clip(dims, 3, 592) + 4
        # Don't spend the atlas on the hidden bottom and back of a pier.
        long = size.max(axis=1) > 26
        rect[long] = np.minimum(rect[long], [414, 135])
        rect[~mapped] = 0
        if np.prod(rect,axis=1).sum() > WIDTH * capacity:
            continue
        shelves = []
        origins = np.zeros_like(rect)
        row = 0
        for i in np.argsort(-rect[:, 1], kind='stable'):
            w, h = map(int, rect[i])
            if h == 0:
                break
            for shelf in shelves:
                if shelf[0]+w <= WIDTH:
                    x, y = shelf
                    break
            else:
                x, y = 0, row
                row += h
                shelf = [0, y]
                shelves.append(shelf)
            origins[i] = x+2, y+2
            shelf[0] += w
        if row <= capacity:
            break
    if row > capacity:
        raise ValueError('Cannot fit UV charts')
    start = (row+15) & ~15
    tiles = np.arange((~mapped).sum())
    columns = WIDTH//4
    height = start + 4*((len(tiles)+columns-1)//columns)
    origins[~mapped] = np.stack((4*(tiles%columns), start+4*(tiles//columns)), axis=1)
    rect[~mapped] = 8
    print('Islands', mapped.sum(), density, 'px/m,', start,'rows,', len(tiles),'small', flush=True)
    return height, start, mapped, origins, rect-4


def receiver_material(material):
    """Keep local brick courses and grain aligned when joining the surfaces."""
    nodes = material.node_tree.nodes
    local = [n.name for n in nodes if n.type == 'TEX_COORD' and n.object is None
             and n.outputs['Object'].is_linked]
    glass = material.name == 'Low iron glass'
    if not local and not glass:
        return material
    # The originals still cast shadows and appear in reflections.
    result = material.copy()
    tree = result.node_tree
    if local:
        coords = tree.nodes.new('ShaderNodeAttribute')
        coords.attribute_name = 'Source position'
        for name in local:
            for link in list(tree.nodes[name].outputs['Object'].links):
                tree.links.new(coords.outputs['Vector'], link.to_socket)
    if glass:
        # Bake just the reflected light. The model shader applies the
        # transparency once over the independently shaded room behind it.
        tree.links.new(tree.nodes['Principled BSDF'].outputs[0],
                       tree.nodes['Material Output'].inputs['Surface'])
    return result


def bake(objects, view):
    sc = bpy.context.scene
    face, normal, shading, original, flags, slots, materials, uv, size, corner = visible(objects, view)
    height, start, mapped, origins, span = layout(size, view)
    uv = origins[:, None] + uv * span[:, None]
    is_quad = np.any(face[:, 2] != face[:, 3], axis=1)
    samples = (uv[:,:3].sum(axis=1)+uv[:,3]*is_quad[:,None])/(3+is_quad[:,None])
    exposed = (corner>=0) & ~mapped
    samples[exposed] = .5*(samples[exposed]+uv[exposed,corner[exposed]])
    # Keep both bilinear taps in the original 4×4 tile on pinched quads.
    low = origins[~mapped]
    samples = np.clip(np.rint(samples[~mapped]).astype(np.int32),low+1,low+3)
    np.savez(view.out/'charts.npz', face=face, flags=flags, uv=uv.astype(np.float32),
             start=start, mapped=mapped, origins=origins, span=span, is_quad=is_quad,
             samples=samples)
    if view.mesh_only:
        return
    # Keep the static originals for bevels, indirect light and shadows.
    # Only the bus and train travel across the set. Keep their shadows
    # off the route. Moored floats still shade the sea and one another.
    for ob in objects:
        if ob.get('actor'):
            ob.hide_render = True
    # The receiver contributes nothing to the radiance it samples.
    xyz = face + normal[:, None]*.001
    present = np.ones((len(xyz), 4), dtype=bool)
    present[:, 3] = is_quad
    local = np.asarray(view.rotation.inverted(), dtype=np.float32)[:3, :3]
    xyz = xyz[present] @ local.T
    loops = np.arange(len(xyz), dtype=np.int32)
    offsets = np.cumsum(3+is_quad, dtype=np.int32) - 3-is_quad
    mesh = bpy.data.meshes.new('Unwrapped model')
    mesh.vertices.add(len(xyz))
    mesh.vertices.foreach_set('co', np.ascontiguousarray(xyz, np.float32).ravel())
    mesh.loops.add(len(loops))
    mesh.loops.foreach_set('vertex_index', loops)
    mesh.polygons.add(len(face))
    mesh.polygons.foreach_set('loop_start', offsets)
    mesh.update(calc_edges=True)
    source = mesh.attributes.new('Source position', 'FLOAT_VECTOR', 'POINT')
    source.data.foreach_set('vector', original[present].ravel())
    if shading.any():
        mesh.polygons.foreach_set('use_smooth', shading.any(axis=(1,2)))
        # A zero vector asks Blender to retain the receiver's flat normal.
        mesh.normals_split_custom_set_from_vertices(shading[present] @ local.T)
    layer = mesh.uv_layers.new(name='Baked radiance')
    coords = uv[present] / (WIDTH, height)
    coords[:, 1] = 1 - coords[:, 1]
    layer.data.foreach_set('uv', coords.astype(np.float32).ravel())
    image = bpy.data.images.new('Light', WIDTH, height, alpha=False, float_buffer=True)
    for material in materials:
        m = receiver_material(material)
        mesh.materials.append(m)
        node = m.node_tree.nodes.new('ShaderNodeTexImage')
        node.image = image
        m.node_tree.nodes.active = node
    mesh.polygons.foreach_set('material_index', slots)
    receiver = bpy.data.objects.new('Surface receiver', mesh)
    sc.collection.objects.link(receiver)
    for kind in ('shadow', 'diffuse', 'glossy', 'transmission', 'volume_scatter'):
        setattr(receiver, 'visible_' + kind, False)
    bpy.ops.object.select_all(action='DESELECT')
    receiver.select_set(True)
    bpy.context.view_layer.objects.active = receiver
    sc.cycles.use_denoising = False
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.bake.use_clear = True
    # A normal-incidence bake turns the aluminium around pipes and tanks
    # almost flat white. Capture glossy radiance from the reference eye.
    # The large panes of the Opera House and Hemisfèric also need the
    # camera angle to keep the sky reflected across the glass. On the
    # Guggenheim, this preserves the gradient across the titanium sheets.
    if not view.city or view.site in ('oslo', 'valencia', 'bilbao', 'varna'):
        sc.render.bake.view_from = 'ACTIVE_CAMERA'
    for label, frame in view.phases:
        sc.cycles.samples = 12 if view.proof else {
            'night': 192, 'dusk': 112, 'dawn': 96,
        }.get(label, 64 if view.city else 112)
        sc.frame_set(frame)
        bpy.ops.object.bake(type='COMBINED', margin=2, margin_type='EXTEND')
        image.save_render(str(view.out / ('model_'+label+'.png')), scene=sc)
        print('Baked', label, flush=True)

