"""Blender half of pack_models.py. Run on the saved, lit source model.

All sizes and positions are in metres in the same right, forward, up basis
as the FLX4 camera. The big environment surfaces have continuous UVs.
Their bakes exclude the architecture but retain its reflections and shadows.
"""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import model_layers as layers
from render_memory import patiently
import sightlines
import surface_charts as charts

SC = bpy.context.scene
ROOT = Path(__file__).resolve().parents[1]
LIGHTS = [('evening', 211), ('day', 151), ('night', 1), ('dawn', 79), ('dusk', 235)]


class View:
    def __init__(self, args):
        self.site = SC.get('landscape', 'alpine')
        self.city = bool(SC.get('city_view', False))
        self.out = args.out.resolve()
        self.out.mkdir(parents=True, exist_ok=True)
        self.proof = args.proof
        self.mesh_only = args.mesh_only
        self.sync = getattr(args, 'sync', None)
        self.only_surfaces = getattr(args, 'only', None) == 'surfaces'
        self.phases = LIGHTS[:1] if args.proof else LIGHTS
        self.rotation = Matrix.Rotation(math.radians(36), 4, 'Z')
        camera = SC.camera
        self.eye = np.array(self.rotation @ camera.location)
        look = self.rotation.to_3x3() @ camera.matrix_world.to_3x3() @ Vector((0, 0, -1))
        assert abs(look.x) < .0005
        self.cosine, self.sine = look.y, -look.z
        self.focal = (30.72 if SC.get('wide') else 44.7) * SC['coverage'] * camera.data.lens / camera.data.sensor_height
        subject = self.rotation @ Vector(SC.get('orbit_target', (0,0,3.76)))
        self.pivot = max(24., float((subject.y-self.eye[1])*self.cosine +
                                    (self.eye[2]-subject.z)*self.sine))
        self.near = self.pivot * .19
        self.chart_height = 1856 if self.city else 1216
        if self.site in ('wind', 'offshore', 'beacon', 'hydro'):
            self.chart_height = 800
        if self.site in ('city', 'alpine', 'geothermal', 'csp'):
            self.chart_height = 1536
        self.extent = 58 if self.city or self.site in ('offshore','wave') else 50
        self.rise = 58
        self.resolution = layers.PROOF_RESOLUTION if self.proof else layers.FULL_RESOLUTION

    def project(self, xyz):
        x, d, z = (xyz-self.eye).T
        distance = d*self.cosine-z*self.sine
        scale = self.focal/np.maximum(.01, distance)
        return np.stack((x*scale, (d*self.sine+z*self.cosine)*scale, distance), axis=1)

    def metadata(self):
        actor = []
        if 'actor_start' in SC:
            for key in ('start', 'center', 'end'):
                actor.extend(self.rotation @ Vector(SC['actor_'+key]))
            actor.append(SC['actor_seconds'])
        pins = SC.get('tower_pins')
        if pins is not None and not (self.sync and self.only_surfaces):
            lamps = [self.rotation @ Vector(pins[i:i+3]) for i in range(0,len(pins),3)]
            np.save(self.out/'pins.npy', np.asarray(lamps, np.float32))
        return dict(site=self.site, focal=self.focal, cosine=self.cosine, sine=self.sine,
                    eye=self.eye.tolist(), pivot=self.pivot, extent=self.extent, rise=self.rise,
                    resolution=self.resolution, actor=actor, pins=pins is not None)


def configure():
    SC.render.resolution_percentage = 100
    SC.render.image_settings.color_depth = '8'
    SC.render.image_settings.file_format = 'PNG'
    SC.render.use_persistent_data = True
    devices = bpy.context.preferences.addons['cycles'].preferences
    backends = {d[0] for d in devices.get_device_types(bpy.context)}
    for kind in ('OPTIX', 'METAL', 'CUDA', 'HIP'):
        if kind not in backends:
            continue
        devices.compute_device_type = kind
        devices.refresh_devices()
        for device in devices.devices:
            device.use = device.type == kind
            if device.use:
                SC.cycles.device = 'GPU'
                # Keep OIDN on the rendering device for the full-size RGBA
                # passes. Avoid a CPU readback for every row and light. On
                # Apple silicon it matches the CPU within two 8-bit steps and
                # takes a fifth (ground) to half (tree rows) off each pass.
                if kind in ('OPTIX','METAL') and hasattr(SC.cycles,'denoising_use_gpu'):
                    SC.cycles.denoising_use_gpu = True
        break
    SC.frame_set(211)
    # The zero pose is the atlas reference for the cloth simulation.
    for shape in bpy.data.shape_keys:
        if shape.animation_data:
            for curve in shape.animation_data.drivers:
                curve.mute = True
            for block in shape.key_blocks[1:]:
                block.value = 0.


def group_objects(view):
    groups = defaultdict(list)
    for ob in SC.objects:
        if ob.type != 'MESH' or ob.hide_render or not ob.visible_camera:
            continue
        name = layers.layer(view.site, ob)
        if name == 'rotors':
            # Blades are instanced at runtime. Do not leave a second set in
            # reflections, or a frozen shadow crossing the mast.
            ob.hide_render = True
        else:
            groups[name].append(ob)
    return groups


def separate_trees(view, groups):
    """Partition the builder's combined foliage batches into planted rows.

    Keep all rows present for secondary rays. A row has its own silhouettes,
    including branches that were hidden from the original camera.
    """
    cuts = layers.TREE_ROWS.get(view.site)
    if not cuts or not groups.get('leaves'):
        return
    rows = [[] for _ in range(len(cuts)+1)]
    for ob in groups.pop('leaves'):
        mesh = ob.data
        depth = charts.coordinates(ob, view.rotation)[:,1]
        if not len(depth) or not mesh.polygons:
            continue
        lo,hi = np.searchsorted(cuts, (depth.min(),depth.max()))
        spans = ob.get('crown_faces', ())
        if not len(spans) and (lo == hi or len(depth)<128):
            rows[np.searchsorted(cuts,depth.mean())].append(ob)
            continue
        starts = np.empty(len(mesh.polygons),np.int32)
        slots = np.empty_like(starts)
        smooth = np.empty(len(starts),np.bool_)
        mesh.polygons.foreach_get('loop_start',starts)
        mesh.polygons.foreach_get('material_index',slots)
        mesh.polygons.foreach_get('use_smooth',smooth)
        length = np.diff(starts,append=len(mesh.loops))
        indices = np.empty(len(mesh.loops),np.int32)
        mesh.loops.foreach_get('vertex_index',indices)
        mid = np.add.reduceat(depth[indices],starts)/length
        layers.group_crowns(mid, spans, (view.rotation @ ob.matrix_world)[1])
        membership = np.searchsorted(cuts,mid)
        if membership.min() == membership.max():
            rows[membership[0]].append(ob)
            continue
        points = np.empty((len(depth),3),np.float32)
        mesh.vertices.foreach_get('co',points.ravel())
        for i in np.unique(membership):
            use = membership == i
            v = indices[np.repeat(use,length)]
            keep = np.zeros(len(points),bool)
            keep[v] = True
            local = np.cumsum(keep,dtype=np.int32)-1
            first = np.cumsum(length[use],dtype=np.int32)-length[use]
            part = bpy.data.meshes.new('Foliage')
            part.vertices.add(int(keep.sum()))
            part.vertices.foreach_set('co',points[keep].ravel())
            part.loops.add(len(v))
            part.loops.foreach_set('vertex_index',local[v])
            part.polygons.add(len(first))
            part.polygons.foreach_set('loop_start',first.astype(np.int32))
            for mat in mesh.materials:
                part.materials.append(mat)
            part.polygons.foreach_set('material_index',slots[use])
            part.polygons.foreach_set('use_smooth',smooth[use])
            part.update(calc_edges=True)
            tree = ob.copy()
            tree.data = part
            SC.collection.objects.link(tree)
            rows[i].append(tree)
        ob.hide_render = True
    for i,group in enumerate(rows):
        if group:
            groups['leaves_'+str(i)] = group


def grid_indices(nx, ny, dx, dy, *, keep_x=(), keep_y=()):
    x = np.append(np.arange(0, nx-1, dx), nx-1)
    y = np.append(np.arange(0, ny-1, dy), ny-1)
    if keep_x:
        x = np.union1d(x, keep_x)
    if keep_y:
        y = np.union1d(y, keep_y)
    cells = x[:, None]*ny + y[None, :]
    a,b,c,d = cells[:-1,:-1], cells[1:,:-1], cells[1:,1:], cells[:-1,1:]
    return np.stack((a,b,c,a,c,d), axis=-1).reshape(-1,3)


def needed_lines(xyz, seen, nx, ny, dx, dy, tolerance=.05, most=24_000):
    """Columns and rows that a thinned height field needs to stay close to the ground as it was drawn.

    A chord across the foot of a bank rises through the pavement beside it. What shows there is ground that lies
    in the dark below the slabs. seen: which vertices any screen shows, most: triangles that a sheet may take."""
    grid, seen = xyz.reshape(nx, ny, 3), seen.reshape(nx, ny)

    def astray(grid, seen, step):
        kept, line = np.append(np.arange(0, len(grid)-1, step), len(grid)-1), np.arange(len(grid))
        i = np.clip(np.searchsorted(kept, line, 'right')-1, 0, len(kept)-2)
        a, b = grid[kept[i]], grid[kept[i+1]]
        way = b[..., :2]-a[..., :2]
        t = ((grid[..., :2]-a[..., :2])*way).sum(2)/np.maximum((way**2).sum(2), 1e-9)
        off = np.abs(a[..., 2]+(b[..., 2]-a[..., 2])*t-grid[..., 2])
        off[kept] = 0.
        return kept, np.where(seen, off, 0.).max(axis=1)

    (columns, across), (rows, along) = astray(grid, seen, dx), astray(grid.transpose(1,0,2), seen.T, dy)
    most = max(most, 2*(len(columns)-1)*(len(rows)-1))
    while True:
        x, y = np.flatnonzero(across > tolerance), np.flatnonzero(along > tolerance)
        if 2*(len(columns)+len(x)-1)*(len(rows)+len(y)-1) <= most:
            return tuple(x.tolist()), tuple(y.tolist())
        tolerance *= 1.25


def stone_indices(rows, stride, columns=20, bands=11):
    # Preserve the poles and silhouette of the original irregular stone.
    rings = (1+np.array(rows)[:,None]*columns+np.arange(0,columns,stride)[None,:])
    pole = columns*bands+1
    rings = np.column_stack((rings, rings[:, 0]))
    # Increasing latitude then longitude winds inward. Reverse the
    # sides so the packed solid has the same outward winding as its caps.
    sides = rings.ravel()[grid_indices(*rings.shape,1,1)][:,::-1]
    return np.vstack((sides, [[0,b,a] for a,b in zip(rings[0,:-1], rings[0,1:])],
                      [[pole,a,b] for a,b in zip(rings[-1,:-1], rings[-1,1:])]))


LARGE_SHORE_ROCK = stone_indices([1,3,4,5,6,7,9], 2)
SHORE_ROCK = stone_indices([1,3,5,7,9], 2)
ROCK = stone_indices([1,4,7,9], 3)
PEBBLE = stone_indices([2,5,8], 4)
GRAVEL = stone_indices([3,7], 5)


def lava_indices(mesh):
    """Retain the separate basalt rocks and their softer caps.

    scene_geothermal.hummock batches two ring meshes into a single object.
    Keep their contact points and silhouette, letting the surface map carry
    the fine corrugations and the granules of moss.
    """
    basalt = stone_indices([1, 4, 7, 9], 3, 19, 11)
    moss = stone_indices([1, 3, 5], 2, 11, 6)
    result = []
    face = point = 0
    while face < len(mesh.polygons):
        rocky = mesh.polygons[face].material_index >= 3
        sides, rings = (19, 11) if rocky else (11, 6)
        result.append(point + (basalt if rocky else moss))
        face += sides * (rings + 1)
        point += sides * rings + 2
    assert point == len(mesh.vertices) and face == len(mesh.polygons)
    return np.concatenate(result)


def thinned(mesh, count):
    """Simplify a fine sheet that was cut to its shores and is no regular grid any more."""
    ob = bpy.data.objects.new('Thinned', mesh)
    SC.collection.objects.link(ob)
    modifier = ob.modifiers.new('Thinned', 'DECIMATE')
    modifier.ratio = count/len(mesh.loop_triangles)
    result = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    return result


def surface(ob, view, layer):
    xyz = charts.coordinates(ob, view.rotation)
    mesh = ob.data
    first = mesh.polygons[0].vertices[:]
    pos = view.project(xyz)
    stone = ob.name.startswith('Fieldstone') and len(xyz) == 222
    if ob.name == 'Mossy clinker':
        stone = True
        tri = lava_indices(mesh)
    elif stone:
        pixels = np.ptp(pos[:,:2],axis=0).max() * 56
        tri = GRAVEL if pixels < 8 else PEBBLE if pixels < 22 else ROCK
        if pixels >= 45 and view.site in layers.CHANNELS:
            # The intersection with the water exposes a long facet even
            # when a stone almost disappears below the waves. Preserve the
            # widest ring, and two more parallels on the largest boulders.
            level, far = layers.CHANNELS[view.site]
            z = xyz[:,2]
            if z.min() < level+.08 and z.max() > level-.07 and xyz[:,1].max() < far+1:
                tri = LARGE_SHORE_ROCK if pixels >= 84 else SHORE_ROCK
    elif (len(first) == 4 and first[0] == 0 and first[1] > 1 and
          first[2:] == (first[1]+1, 1) and len(xyz) % first[1] == 0 and
          len(mesh.polygons) == (len(xyz)//first[1]-1)*(first[1]-1)):
        # These are the real height fields (including overhangs at the
        # spillway). Preserve boundaries when reducing their tessellation.
        nx,ny = len(xyz)//first[1], first[1]
        if layer == 'water':
            # Keep the same cross-shore samples at the shared seams. The
            # long, distant swell only needs half as many rows in depth.
            if view.site == 'wave' and ob.name == 'Outer sound':
                steps = (108, 96)
            elif view.site == 'genoa':
                # Resolve the shingle beach and small wakes in the cove.
                steps = (104, 127)
            elif view.site == 'nice':
                # The shallow breakers cross both axes of this grid.
                steps = (108, 128)
            else:
                steps = (108, 148) if view.site in ('offshore','wave') else (56, 93)
        elif layer == 'rapids':
            steps = (12, 25)
        elif ob.name == 'Glacial valley':
            steps = (206, 61)
        elif view.site == 'beacon' and ob.name == 'Northern shore':
            # Retain the small inlets where the trees meet the water.
            # The slope inland is much smoother along the depth axis.
            steps = (nx, 18)
        elif view.site == 'oil' and ob.name == 'Windward bluff':
            # Resolve the saddle and low shelves beneath the heather.
            steps = (144, 116)
        elif view.site == 'genoa' and ob.name == 'Fine shingle':
            # Keep the outline across the beach and the grade beneath
            # the launching timbers. The beach is smoother in depth.
            steps = (nx,64)
        elif view.site == 'nice' and ob.name == 'Fine shingle':
            steps = (nx, ny)
        elif view.site == 'hydrogen' and ob.name.startswith(('Shore','Sierra')):
            # Keep the eroded headlands and the inlets between them.
            # Each spur already tapers to a point under the waterline.
            steps = (nx, ny)
        elif view.site == 'amsterdam' and ob.name.partition('.')[0] == 'Towpath':
            # Keep the one-metre changes of grade and the two abrupt
            # turns of the setts coincident with the kerbs and coping.
            steps = (nx, ny)
        else:
            steps = (70, 92)
        # The Brda bed and both quay walls occupy five adjacent rows in
        # scene_bydgoszcz.terraces. A uniform stride bridges the channel
        # with a slope that hides the river and the moored boats.
        keep_x=keep_y=()
        if view.site == 'bydgoszcz' and ob.name == 'Towpath':
            keep_y=range(97, 102)
        elif view.site == 'sintra' and ob.name == 'Castle hill':
            # Keep the actual grade at the granite outcrops and stairs.
            # A chord across the hill exposes unlit parts of the walls.
            keep_x=range(91, 154)
            keep_y=range(236, 295)
        dx, dy = (max(1, round(n/most)) for n,most in zip((nx,ny), steps))
        if view.city and layer == 'land' and steps == (70, 92) and not keep_x and not keep_y:
            within = np.abs(pos[:,:2]) < [view.extent*.5, view.rise*.5]
            keep_x, keep_y = needed_lines(xyz, within.all(1) & (pos[:,2] > view.near), nx, ny, dx, dy)
        tri = grid_indices(nx, ny, dx, dy, keep_x=keep_x, keep_y=keep_y)
    else:
        if layer == 'water' and len(mesh.loop_triangles) > 40_000:
            # Cologne cuts the Rhine to its two banks. The full tessellation of its
            # ripples alone would fill most of the triangle budget of the phone.
            mesh = thinned(mesh, 24_000)
            xyz = charts.coordinates(ob, view.rotation, charts.vertices(mesh))
            pos = view.project(xyz)
        tri = np.empty((len(mesh.loop_triangles),3),np.int32)
        mesh.loop_triangles.foreach_get('vertices',tri.ravel())
    # A vertex must survive if any adjacent triangle spans the safety margin.
    slack = np.abs(1.-view.pivot/np.maximum(1.,pos[:,2:])) * view.focal * [.096,.058]
    size = np.array((24 if view.city else 20, 25))
    if layer == 'water':
        size = np.array((view.extent*.5, view.rise*.5))
    outside = np.concatenate((pos[:,:2] < -size-slack, pos[:,:2] > size+slack,
                              pos[:,2:] < view.near),axis=1)
    tri = tri[~outside[tri].all(1).any(1)]
    if not len(tri):
        return None
    tag = 0
    if (stone or ob.name in ('Castle Rock • dolerite', 'Tilted faces of the dolerite plug')
            or ob.name.partition('.')[0] in layers.ROCKS.get(view.site, ())):
        assert layer == 'land'
        tag = layers.STONE
    elif layer == 'land':
        tag = layers.GRASS if ob.name.partition('.')[0] in layers.SWAYING else layers.TERRAIN
    elif layer == 'panels':
        tag = layers.GLASS
    elif layer == 'water':
        tag = layers.WATER
    elif layer == 'rapids':
        tag = layers.FALL if mesh.materials[0].name == 'Spillway' else layers.FOAM
    return np.column_stack((xyz[tri.ravel()], np.full(tri.size, tag, np.float32)))


def detach_receiver_glow():
    """The lightweight painting includes the tower halo on the far sky.
    The model shader puts it at the moving receiver's projection instead.
    Keep its contribution to reflections when baking the other materials.
    """
    tree = bpy.data.materials['Sky gradient'].node_tree
    emission = next(n for n in tree.nodes if n.type == 'EMISSION')
    add = emission.inputs[0].links[0].from_node
    assert add.operation == 'ADD' and add.inputs[0].links[0].from_node.operation == 'SCALE'
    tree.links.new(add.inputs[1].links[0].from_socket,emission.inputs[0])
    return lambda: tree.links.new(add.outputs[0],emission.inputs[0])


def sea_glint(view, reflected, objects, label):
    """Capture the reflected sun without silhouettes of the pilings.

    Keep the two renders on identical wave crests. The packer stores
    only the additional light in a narrow band under the low sun.
    """
    render = SC.render
    render.use_border = True
    render.use_crop_to_border = False
    render.border_min_x,render.border_max_x = (.19 if view.site=='oil' else .22),.51
    render.border_min_y,render.border_max_y = 0.,.63
    visible = [ob for ob in objects if not ob.hide_render]
    for ob in visible:
        ob.hide_render = True
    for name in ('sun','flat'):
        reflected.visible_glossy = name == 'sun'
        render.filepath = str(view.out / (name+'_'+label+'.png'))
        patiently(bpy.ops.render.render, write_still=True)
    for ob in visible:
        ob.hide_render = False
    render.use_border = False


def render_bounds(view, objects):
    """Keep the original canvas but skip empty pixels around a static pass."""
    lower, upper = np.full(2, np.inf), np.full(2, -np.inf)
    for ob in objects:
        # A base mesh is not a bound for evaluated or animated geometry.
        if (ob.modifiers or ob.parent or ob.animation_data or ob.constraints or
                ob.data.shape_keys or ob.data.animation_data):
            return None
        pos = view.project(charts.coordinates(ob, view.rotation))
        if not len(pos):
            continue
        if pos[:,2].min() <= .01:
            return None
        lower = np.minimum(lower, pos[:,:2].min(axis=0))
        upper = np.maximum(upper, pos[:,:2].max(axis=0))
    # Leave space for filtering and the denoiser on all four sides.
    span = np.array([view.extent, view.rise])
    lo = np.maximum(0., .5+(lower-24/view.resolution)/span)
    hi = np.minimum(1., .5+(upper+24/view.resolution)/span)
    return (lo, hi) if (lo < hi).all() and np.prod(hi-lo)<.95 else None


def plant_samples(view, group):
    """Attach cards to the actual crowns and outlets. Retain a sparse sample of the source positions."""
    samples = []
    for ob in group:
        pos = view.project(charts.coordinates(ob, view.rotation))
        samples.append(pos[::max(1,len(pos)//26000)].copy())
    return np.concatenate(samples).astype(np.float32)


def front_leaves(view, group):
    """Distance to the nearest leaf for each pixel of a capture in centimetres, 0 between them.

    The packer needs it to tell which leaves stand in front of a house in the painting, and which behind it.
    """
    size = np.array((view.extent, view.rise))*view.resolution
    near = np.zeros(size.prod(), np.float32)
    for ob in group:
        mesh = ob.data
        triangles = np.empty(3*len(mesh.loop_triangles), np.int32)
        mesh.loop_triangles.foreach_get('vertices', triangles)
        corner = view.project(charts.coordinates(ob, view.rotation))[triangles.reshape(-1,3)].astype(np.float32)
        corner[:,:,2] = 1/np.maximum(corner[:,:,2], .05)
        for point, _ in sightlines.spread(corner[:,:,:2], corner, .94/view.resolution):
            x,y = np.floor(size/2 + point[:,:2]*(view.resolution,-view.resolution)).astype(int).T
            inside = (x >= 0) & (y >= 0) & (x < size[0]) & (y < size[1])
            np.maximum.at(near, y[inside]*size[0]+x[inside], point[inside,2])
    leaf = near > 0
    near[leaf] = np.clip(np.rint(100/near[leaf]), 1, 65535)
    return near.reshape(size[::-1]).astype(np.uint16)


def distances(view, groups):
    """Add front_leaves() to passes that were rendered without them."""
    separate_trees(view, groups)
    for name, group in groups.items():
        if group and layers.family(name) in ('leaves','flowers'):
            before = np.load(view.out/(name+'.npy'))
            if not np.array_equal(plant_samples(view, group), before):
                raise ValueError(f'{view.site} has other plants than its passes')
            np.savez_compressed(view.out/(name+'_depth.npz'), front_leaves(view, group))


def capture(view, groups, *, passes=None):
    separate_trees(view,groups)
    camera = SC.camera
    SC.cycles.use_denoising = True
    SC.render.film_transparent = True
    SC.render.image_settings.color_mode = 'RGBA'
    SC.render.resolution_x = view.resolution * view.extent
    SC.render.resolution_y = view.resolution * view.rise
    camera.data.lens = camera.data.sensor_height * view.focal / view.rise
    # Fold wildflowers and the little grass blades into the ground texture.
    # Tall leaves have independent silhouettes and move above the ground.
    if groups['cover'] and not groups['land']:
        groups['flowers'].extend(groups.pop('cover'))
    all_objects = [ob for group in groups.values() for ob in group]
    info = view.metadata()
    info['layers'] = []
    info['rows'] = list(layers.TREE_ROWS.get(view.site, ()))
    leaves = [name for name in groups if layers.family(name)=='leaves']
    for layer in ('sky', 'water', 'land', 'panels', 'paving', 'rapids', *leaves, 'flowers', 'steam'):
        group = groups.get(layer)
        if not group:
            continue
        if layers.family(layer) in ('leaves','flowers','steam'):
            np.save(view.out/(layer+'.npy'), plant_samples(view, group))
            if view.city and not view.proof and layers.family(layer) != 'steam':
                np.savez_compressed(view.out/(layer+'_depth.npz'), front_leaves(view, group))
        elif layer != 'sky':
            faces = [m for ob in group if ob.data.polygons and (m:=surface(ob, view, layer)) is not None]
            if not faces:
                continue
            np.save(view.out/(layer+'.npy'), np.concatenate(faces))
            if layer == 'land' and view.sync:
                (view.sync/'ground').touch()
        info['layers'].append(layer)
        if view.mesh_only or (passes is not None and layer not in passes):
            continue
        active = set(group)
        if layer == 'land':
            active.update(groups['cover'])
        elif layer == 'panels':
            active.update(groups['wiring'])
        for ob in all_objects:
            ob.visible_camera = ob in active
            if ob.get('actor'):
                # A moving vehicle mustn't leave a parked reflection or
                # shadow behind at the start of its route.
                ob.hide_render = True
        # Retain secondary rays so the water sees the boats and the
        # terrain receives the trees' dappled shadows. At a beach, expose
        # the full strip under the swash. The reduced wave mesh can
        # uncover this strip, which the opaque sea otherwise bakes black.
        water_shadows = []
        if layer == 'land' and view.city:
            for ob in groups['water']:
                water_shadows.append((ob, ob.visible_shadow))
                ob.visible_shadow = False
        restore = detach_receiver_glow() if layer == 'sky' and view.site == 'csp' else None
        sun_strip = {'oil': 'Sun on swell', 'offshore': 'Sun on water'}.get(view.site)
        reflection = SC.objects[sun_strip] if layer == 'water' and sun_strip else None
        bounds = None
        if layer != 'sky' and (layer != 'steam' or view.city) and reflection is None:
            bounds = render_bounds(view, active)
        if bounds is not None:
            SC.render.use_crop_to_border = False
            SC.render.border_min_x, SC.render.border_min_y = bounds[0]
            SC.render.border_max_x, SC.render.border_max_y = bounds[1]
            SC.render.use_border = True
        for label, frame in view.phases:
            # The denoiser evens out what is left. Ground and trees of a city also get the colours of its painting.
            SC.cycles.samples = 6 if view.proof else (16 if layer=='sky' or view.city else 32)
            SC.frame_set(frame)
            # Leave the animated hide_render keys in Oil intact. Cycles
            # evaluates them again as soon as the render starts.
            if reflection is not None:
                reflection.visible_glossy = False
            SC.render.filepath = str(view.out / (layer+'_'+label+'.png'))
            patiently(bpy.ops.render.render, write_still=True)
            if reflection is not None:
                if label != 'night' and (label != 'day' or view.site != 'oil'):
                    sea_glint(view, reflection, groups['architecture'], label)
                reflection.visible_glossy = True
        SC.render.use_border = False
        for ob, visible in water_shadows:
            ob.visible_shadow = visible
        if restore is not None:
            restore()
    (view.out/'view.json').write_text(json.dumps(info), encoding='utf8')


# Cities whose painted fields run on below the modelled ones, in their shade: the name of the modelled fields.
PLAINS = {'ravenna': 'Plain', 'zaanstad': 'Crop rotation'}


def behind(view, groups):
    """Mark the bare sky under the distant hills that nearer things hide in the picture.

    Hills, plains and painted districts lie on one card far away. The last tab lifts the camera and
    shows a little more of that card behind the city. The packer carries the colour of the hills down
    over the marked part, so that no strip of bright sky opens there. Cells are .2 by .1 m.

    A painted sea often runs on below the modelled one. It lies in the dark there, so everything from
    the far edge of the modelled water down is marked as well.
    """
    distant = [ob for ob in groups['sky'] if layers.forms_skyline(ob.name)]
    if not distant or not (view.city or groups.get('water')):
        return

    def solid(objects):
        verts, faces = [], []
        for ob in objects:
            start = len(verts)
            verts.extend(charts.coordinates(ob, view.rotation).tolist())
            faces.extend(tuple(start+i for i in face.vertices) for face in ob.data.polygons)
        return BVHTree.FromPolygons(verts, faces)
    card = solid(distant)
    # In the country a painted sea or plain runs on below the modelled water, dark in its shade.
    surface = None if view.city else solid(groups['water'])
    if view.site in PLAINS:
        surface = solid(ob for group in groups.values() for ob in group if ob.name.startswith(PLAINS[view.site]))
    near = {ob.name for name, group in groups.items() if name not in ('sky','steam') for ob in group}
    far = {ob.name for ob in groups['sky']}
    graph = bpy.context.evaluated_depsgraph_get()
    turn = view.rotation.to_3x3().transposed()
    eye = Vector(view.eye.tolist())
    origin = turn @ eye

    def covered(ray):
        """Whether something nearer than the card comes first."""
        spot, ray = origin.copy(), (turn @ ray).normalized()
        for _ in range(40):
            hit, at, _, _, ob, _ = SC.ray_cast(graph, spot, ray)
            if not hit or ob.name in far:
                return False
            if ob.name in near:
                return True
            spot = at+ray*.001
        return True
    columns, rows = round(view.extent/.2), round(view.rise/.1)
    hidden = np.zeros((rows, columns), bool)
    span = range(round((view.rise/2-20)/.1), round((view.rise/2+10)/.1))
    for i in range(columns):
        x = (i+.5)*.2-view.extent/2
        rays = [Vector((x, view.focal*view.cosine+y*view.sine, y*view.cosine-view.focal*view.sine))
                for y in (view.rise/2-(j+.5)*.1 for j in span)]
        reach = [card.ray_cast(eye, ray)[3] for ray in rays]
        painted = [distance is not None for distance in reach]
        if True not in painted:
            continue
        if surface:
            for k, ray in enumerate(rays):
                shade = surface.ray_cast(eye, ray)[3]
                if painted[k] and shade is not None and shade < reach[k]:
                    hidden[span[k]:, i] = True
                    break
            continue
        first, last = painted.index(True), len(painted)-painted[::-1].index(True)
        for k in range(first, len(rays)):
            # Beside the picture there is nothing to hide the lower edge of the hills.
            if not painted[k] and (k >= last and abs(x) > 21.2 or covered(rays[k])):
                hidden[span[k], i] = True
        if hidden[span[-1], i]:
            hidden[span[-1]+1:, i] = True
    np.save(view.out/'hidden.npy', hidden)
    print(f'Bare sky behind the city: {hidden[span[0]:span[-1]+1].sum()*.02:.1f} m2', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--proof',action='store_true')
    parser.add_argument('--mesh-only',action='store_true')
    parser.add_argument('--only',choices=['surfaces','environment','behind','depth'])
    parser.add_argument('--sync',type=Path,help=argparse.SUPPRESS)
    parser.add_argument('--passes',nargs='+',help='Render these layers of the environment again and keep the others')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    configure()
    view = View(args)
    groups = group_objects(view)
    print(view.site, view.metadata(), {k:len(v) for k,v in groups.items()}, flush=True)
    if args.only == 'depth':
        distances(view, groups)
        return
    if args.only != 'surfaces':
        behind(view, groups)
        if args.only == 'behind':
            return
        capture(view, groups, passes=args.passes)
        for group in groups.values():
            for ob in group:
                ob.visible_camera = True
                ob.hide_render = False
        SC.render.film_transparent = False
        SC.frame_set(211)
    if args.only != 'environment':
        charts.bake(groups['architecture'], view)


if __name__ == '__main__':
    main()
