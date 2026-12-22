"""Bake, unwrap and encode the full 3D models for Android GLES 3."""
import argparse
import collections
import json
import math
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import zlib

import numpy as np
from PIL import Image, ImageFilter

import model_layers as layers
import surface_samples
from scene_cache import source_blend
from city_skies import SKIES

ROOT = Path(__file__).resolve().parents[1]
SITES = {entry['id']:entry for entry in json.loads((ROOT/'viewer/catalog.json').read_text(encoding='utf8'))}
LIGHTS = ('evening', 'day', 'night', 'dawn', 'dusk')
WIDTH = 2048
# Leave headroom on 4096px hardware. Two active RGBA atlases take <= 56 MiB.
MAX_HEIGHT = 3584
CARDS = ('leaves', 'flowers', 'steam')


# Target texels per projected metre before fitting the shelves. Keep
# narrow, detailed materials sharp at the expense of larger, softer ones.
DENSITY = dict(sky=27, water=39, land=45, panels=56, rapids=55, leaves=42,
               flowers=49, steam=39, paving=44)
SCENE_DENSITY = {
    # Give the Grassmarket cobbles and the narrow shale shelves more room.
    'edinburgh': dict(paving=72),
    # St Mark's two shields have only three or four texels per tile.
    'zagreb': dict(paving=84),
    'genoa': dict(land=60, water=43),
    'nice': dict(land=60, water=42, leaves=70, flowers=70),
    # Preserve the reflections below the quays and shaded gardens.
    'vienna': dict(water=44),
    'hanover': dict(water=38),
    'berlin': dict(water=38, leaves=70, flowers=70),
    'bratislava': dict(water=40, leaves=62, flowers=62),
    'marseille': dict(water=43, sky=26, leaves=58, flowers=58),
    'prague': dict(water=41, land=38),
    'bilbao': dict(water=43),
    'espoo': dict(water=38),
    'oslo': dict(land=82, water=52),
    'barcelona': dict(water=31),
    'varna': dict(water=41),
}


# Vertical cut in projected metres from the image centre, then two bands.
# Each band lists horizontal cuts, target pixels per metre between the
# cuts, and the optional tile with fine joints to sharpen before reduction.
GROUND_BANDS = {
    # Keep the cycle lane, crossing and adjacent meadow in the 44 px/m bake.
    'city': (7.5, ((-8.81,8.48), (37,62,37), 1), ((-7.49,7.56), (35,61,35), 1)),
    # Give the winding tramway the detail otherwise spent under houses.
    'lisbon': (-3.4, ((), (53,), None), ((-10.5,5.25), (26,62,26), 1)),
    # The theatre and the cobbled lane leading up to Hisar Kapia.
    'plovdiv': (6.78, ((-14.7,14.), (25,70,25), None), ((-3.35,4.55), (25,74,25), 1)),
    # The parterre occupies a third of the width of the ground pass.
    'vienna': (14.9, ((-10.75,14.45), (37,64,37), 1), ((), (35,), None)),
    # Keep Castle Rock as sharp as the battlements above it.
    'edinburgh': (7.92, ((-12.7,12.7), (39,70,39), 1), ((), (33,), None)),
    # Follow the fork outside Metrópolis and the bend of the boulevard.
    'madrid': (4.52, ((-12.1,13.6), (31,61,31), 1), ((-14.5,5.5), (31,62,31), 1)),
    # Below the return wall the lower right corner is all open water.
    'berlin': (13.66, ((), (49,), 0), ((2.8,), (49,8), None)),
    # Keep the checkerboard of the Plaza de España above the park.
    'seville': (10.5, ((-13.6,14.), (32,64,32), 1), ((), (30,), None)),
    # The circular garden and the narrower tree-lined street below it.
    'brno': (9.5, ((-10.9,11.55), (36,67,36), 1), ((-3.5,6.6), (32,65,32), 1)),
    # The museum forecourt, promenade and reflecting pools.
    'aarhus': (10.85, ((-12.65,14.4), (36,64,36), 1), ((), (34,), None)),
    # The Athenaeum forecourt and the serpentine flower beds across the street.
    'bucharest': (6.6, ((-10.5,10.5), (36,64,36), 1), ((-8.3,8.3), (32,62,32), 1)),
    # The paths around the Maschteich are all above the southern lawn.
    'hanover': (15.4, ((-21.25,21.25), (29,48,29), 1), ((), (27,), None)),
    # Below Rive Neuve only the near quay enters the lower-left corner.
    'marseille': (6.4, ((), (42,), 0), ((-1.6,10.6), (40,34,10), 0)),
    # Keep the tram lines continuous from the station to the avenue.
    'antwerp': (8.95, ((-10.8,8.25), (29,62,29), 1), ((), (32,), None)),
    # The crossings and pink setts lead to the narrower line of fountains.
    'lublin': (8.82, ((-11.9,10.8), (31,66,31), 1), ((-5.8,3.8), (28,55,28), 1)),
    # Exposed slopes beneath the terraces, then the path to the pavilion.
    'sintra': (6.4, ((-15.,15.), (30,61,30), 1), ((-6.,6.), (17,47,17), 1)),
    # Kalemegdan and the near bank, followed by the winding path.
    'belgrade': (12.8, ((-14.9,14.4), (28,49,28), 1), ((-8.3,9.3), (25,46,25), 1)),
    # Keep both embankments and the winding path across the south lawn.
    'frankfurt': (11.4, ((-16.,17.), (29,48,29), 1), ((-8.2,9.1), (23,46,23), 1)),
    # Tramway and inlaid square, followed by the narrower Böttcherstraße.
    'bremen': (10.4, ((-14.4,14.4), (30,69,30), 1), ((-7.5,7.5), (24,59,24), 1)),
    # Most of the upper band is under the museum, river and stone terraces.
    'bilbao': (12.8, ((), (31,), None), ((-10.,10.), (25,53,25), 1)),
    # Coursed marble across St Mark's Square ends at the upper station.
    'zagreb': (8.6, ((-10.3,10.3), (33,68,33), 1), ((), (29,), None)),
    # Keep Castle Square and the narrower café terrace sharp between the roofs.
    'warsaw': (6.3, ((-12.,12.), (27,65,27), 1), ((-8.6,8.6), (26,60,26), 1)),
    # The upper court, then the path from the river to the bastion.
    'novisad': (5.2, ((-14.4,18.), (30,53,30), 1), ((-5.7,13.2), (15,52,36), 1)),
    # Campus steps and granite, then the narrow bridge and winding paths.
    'espoo': (11.2, ((-12.4,11.3), (30,58,30), 1), ((-7.96,12.1), (30,79,30), 1)),
    # Keep the parterre and paving around the Sagrada Família sharp.
    'barcelona': (9.4, ((-12.7,14.4), (23,52,23), 1), ((), (29,), None)),
    # Crossings and jet nozzles fall between the cathedral and the park.
    'varna': (12.36, ((-11.72,11.86), (28,76,28), 1), ((-5.1,5.1), (26,43,26), 1)),
}

# Centre of the garden in each framing. The bounds below are the
# right/left margin, lower margin and rear depth (relative to pivot).
# The last pair gives pixels per metre outside and inside this region.
GARDEN_TREES = {
    'seville': (21.5, 15., 1.031, 31, 58),
    'brno': (23.36, 19.2, 1.038, 39, 54),
    'aarhus': (21.5, 18.18, 1.031, 35, 54),
    'bucharest': (23.36, 19.2, 1.038, 35, 58),
    'prague': (21.5, 17.1, 1.031, 38, 62),
    'hanover': (21.5, 14.1, 1.031, 33, 62),
    'antwerp': (21.5, 16.4, 1.039, 34, 57),
    'lublin': (21., 19.2, 1.041, 34, 58),
    'sintra': (21.5, 19.2, 1.065, 31, 52),
    'belgrade': (21.5, 19.2, 1.071, 35, 60),
    'frankfurt': (21.5, 18.3, 1.055, 33, 56),
    'bremen': (20.1, 19.3, 1.039, 34, 57),
    'bilbao': (21.5, 20.5, 1.044, 33, 56),
    'zagreb': (21.5, 20., 1.047, 38, 62),
    'espoo': (21.75, 22.5, 1.045, 27, 51),
    'barcelona': (20., 19.2, 1.042, 32, 58),
    'varna': (21., 16., 1.021, 32, 53),
}


def soften_noise(model, label, *, city=False):
    """Reduce sample noise within the 2 px gutters of each chart."""
    if label in ('night','dusk','dawn'):
        sigma = 34 if label == 'night' else 25
    elif city:
        # The daylight architecture pass in a city gets 64 samples.
        # Smooth only very similar neighbours, preserving fine joinery.
        sigma = 12
    else:
        return model
    padded = np.pad(model.astype(np.float32), ((1,1),(1,1),(0,0)), mode='edge')
    center = padded[1:-1,1:-1]
    total = center.copy()
    weights = np.ones(center.shape[:2], np.float32)
    for y,x in ((0,0),(0,1),(0,2),(1,0),(1,2),(2,0),(2,1),(2,2)):
        other = padded[y:y+len(model),x:x+WIDTH]
        diff = np.mean((center-other)**2,axis=2)
        weight = np.exp(-diff/(sigma*sigma))
        weights += weight
        total += weight[:,:,None]*other
    return np.rint(total/weights[:,:,None]).astype(np.uint8)


def detail_colors(model, x, y):
    # One sample at the centroid of each small face, with bilinear filtering.
    values = model[y-1,x-1].astype(np.uint16) + model[y-1,x] + model[y,x-1] + model[y,x]
    return np.rint(values * .25).astype(np.uint8)


def detail_tiles(folder, pixels):
    """Group similar 2×2 samples so AVIF preserves small highlights.

    Sorting just by day makes a lit window share a block with dark masonry
    at night. Interleave the bits of all five brightnesses and two chroma
    channels (Morton order). Geometry order and texture dimensions stay put.
    """
    luma = []
    for label in LIGHTS:
        with Image.open(folder / ('model_'+label+'.png')) as image:
            r,g,b = detail_colors(np.asarray(image.convert('RGB')), *pixels).astype(np.int32).T
        luma.append((r + 2*g + b) // 4)
        if label == 'evening':
            warm = (r-b+255) // 2
        elif label == 'day':
            green = (2*g-r-b+510) // 4
    key = np.zeros(len(warm), dtype=np.int64)
    for channel in (luma[0], luma[1], luma[2], warm, green, luma[3], luma[4]):
        key <<= 1
        channel = channel.astype(np.int64)
        for bit in range(8):
            key |= ((channel >> bit) & 1) << (bit*7)
    # Return the destination of each sample, preserving ties in mesh order.
    tile = np.empty(len(key), dtype=np.int32)
    tile[np.argsort(key, kind='stable')] = np.arange(len(key))
    return tile


def corners(quad, is_quad=None):
    if is_quad is None:
        return quad[[0,1,2,0,2,3]]
    triangles = quad[:,[0,1,2,0,2,3]].reshape(-1,3,6)
    return triangles[np.column_stack((np.ones_like(is_quad),is_quad)).ravel()].reshape(-1,6)


def draw_order(vertices, front):
    triangles = vertices.reshape(-1,3,6)
    key = triangles[:,:,1].mean(axis=1)
    order = np.argsort(key//8 if front else -key,kind='stable')
    return triangles[order].reshape(-1,6)


def portrait_triangles(vertices, view):
    """Conservatively exclude triangles outside *every* portrait framing.

    ModelCamera looks at a fixed pivot. In pivot-relative coordinates
    horizontal position is x*cos(yaw) + d*sin(yaw), even on the dolly.
    Bound both that value and the furthest possible camera-space depth.
    Test entire triangles, not centres. Keep anything crossing an edge.
    """
    pivot, focal = view['pivot'], view['focal']
    c,s = view['cosine'],view['sine']
    x,d,z = (vertices[:,:3]-view['eye']).T
    d,z = d-pivot*c,z+pivot*s
    tag = vertices[:,3]
    water = np.clip((tag-layers.REFLECTION)/255,0,1)
    left = -min(.019,2.55/focal)
    right = 2*min(.033,4.25/focal)-left
    # At most .085 rad yaw, .040 rad pitch change and 1.8% retreat.
    # Reflections follow part of the eye motion. Budget the discrepancy
    # from a linear shift plus the maximum sway of a branch or flag.
    offset = d+water*pivot*c
    lo,hi = offset*left,offset*right
    slack = .004*abs(x)+.006*pivot*water+.30
    far = (1.018*pivot+d*c-z*s+.045*abs(d)+.04*abs(z)
           +.086*abs(x)+.008*pivot*water+.45)
    # Half of 21.009 * 1.08, rounded out for gutters and quantization.
    edge = far*(11.7/focal)+slack
    outside_left = x+np.maximum(lo,hi)<-edge
    outside_right = x+np.minimum(lo,hi)>edge
    moving = tag==layers.VEHICLE
    return (moving.reshape(-1,3).any(1) |
            ~(outside_left.reshape(-1,3).all(1) | outside_right.reshape(-1,3).all(1)))


def sloping_paving(points):
    """Fit the Grassmarket's rising grade through the tops of its setts.

    The material already carries the outlines, gaps, kerbs and camber.
    Use a quadratic surface for the actual hill instead of drawing the
    sides and bottoms of nine thousand separate blocks in the alpha pass.
    """
    a,b,c = points.reshape(-1,3,3).transpose(1,0,2)
    top = np.cross(b-a,c-a)[:,2] > 1e-5
    samples = np.concatenate((a[top], b[top], c[top]))
    x0,d0 = samples[:,:2].mean(axis=0)

    def basis(x,d):
        x,d = x-x0,d-d0
        return np.column_stack((np.ones(x.size), x, d, x*d, x*x, d*d))

    terms = basis(*samples[:,:2].T)
    coefficients = np.linalg.lstsq(terms, samples[:,2], rcond=None)[0]
    if np.max(np.abs(terms @ coefficients - samples[:,2])) > .032:
        raise ValueError("Check the Edinburgh street grade against the paving")
    # The interpolation error stays below 2 mm at this spacing.
    x,d = (a.ravel() for a in np.meshgrid(*(
        np.linspace(axis.min(), axis.max(), 17) for axis in points[:,:2].T)))
    z = basis(x,d) @ coefficients
    grid = np.column_stack((x,d,z,np.full(x.size,layers.PAVING)))
    base = np.arange(x.size).reshape(17,17)[:-1,:-1].ravel()
    triangles = base[:,None] + [0,1,18,0,18,17]
    return grid[triangles.ravel()]


def visible_stone_faces(points, eye, pivot, site):
    """Only closed, consistently wound rocks qualify for backface removal.

    The eye moves at most .085 rad in yaw and .040 rad in pitch, with a
    dolly of .018 times the pivot distance. Bound all eye positions by
    one sphere. Use the final quantised triangles, including the small
    facets on the silhouette.
    """
    a,b,c = points.transpose(1,0,2)
    normal = np.cross(b-a,c-a)
    visible = np.sum((eye-a)*normal,axis=1) >= -.12*pivot*np.linalg.norm(normal,axis=1)
    if site in layers.CHANNELS:
        # Discard submerged faces in the interior of the pinned opaque
        # water grid. The 7 cm allowance exceeds the largest wave. Stop
        # well short of the grid edges even along the shallowest sightline.
        level, far = layers.CHANNELS[site]
        x,d,z = points.transpose(2,0,1)
        below = ((z < level-.07) & (z > level-2.5) &
                 (np.abs(x) < 21) & (d < far) & (d > -56))
        visible &= ~below.all(axis=1)
    return visible


def indexed(vertices):
    """Share all three attributes. Neighbours on different UV islands stay split.

    Visit vertices in first-use order, with short runs of increments for both
    triangles of each quad. Delta coding is modulo 2^16 and 2^32 respectively.
    """
    keys = np.ascontiguousarray(vertices).view('V12')
    _, first, inverse = np.unique(keys, return_index=True, return_inverse=True)
    order = np.argsort(first)
    index = np.argsort(order)[inverse.ravel()].astype('<u4')
    stream = vertices[first[order]].T
    return (len(first), np.diff(stream,axis=1,prepend=np.zeros((6,1),'<u2')).astype('<u2').tobytes(),
            np.diff(index,prepend=np.zeros(1,'<u4')).astype('<u4').tobytes())


def clip(mesh, margins):
    """Clip large ground faces before clamping UVs to the edges of their chart."""
    tri = mesh.reshape(-1,3,4)
    dist = margins.reshape(-1,3)
    inside = dist >= 0
    count = inside.sum(axis=1)
    if np.all(count == 3):
        return mesh
    parts = [tri[count == 3]]
    for n in (1,2):
        rows = np.nonzero(count == n)[0]
        if not len(rows):
            continue
        pivot = (inside[rows] == (n == 1)).argmax(axis=1)
        ix = (rows[:,None], (pivot[:,None]+np.arange(3))%3)
        p,d = tri[ix],dist[ix]
        t = d[:, :1] / (d[:, :1]-d[:, 1:])
        edge = p[:,:1] + (p[:,1:]-p[:,:1])*t[:,:,None]
        if n == 1:
            parts.append(np.concatenate((p[:,:1],edge),axis=1))
        else:
            poly = np.concatenate((edge, p[:,1:]),axis=1)
            parts.extend((poly[:,[0,2,3]], poly[:,[0,3,1]]))
    return np.concatenate(parts).reshape(-1,4)


def components(matte, cell):
    """Connected silhouettes, each with a little transparent margin."""
    mask = np.asarray(matte) > 5
    h,w = mask.shape
    mask = np.pad(mask, ((0, -h%cell),(0, -w%cell)))
    grid = mask.reshape(len(mask)//cell,cell,-1,cell).any(axis=(1,3))
    rows,cols = grid.shape
    for r,c in zip(*np.nonzero(grid)):
        if not grid[r,c]:
            continue
        queue = [(r,c)]
        grid[r,c] = False
        for y,x in queue:
            for j in range(max(0,y-1),min(rows,y+2)):
                for i in range(max(0,x-1),min(cols,x+2)):
                    if grid[j,i]:
                        grid[j,i] = False
                        queue.append((j,i))
        y,x = np.asarray(queue).T
        xx,yy = x.min(),y.min()
        rect = (int(xx*cell),int(yy*cell),int(min(w,(x.max()+1)*cell)),int(min(h,(y.max()+1)*cell)))
        region = np.zeros((int(y.max()-yy+1),int(x.max()-xx+1)),np.uint8)
        region[y-yy,x-xx] = 255
        mask = Image.fromarray(region).resize((region.shape[1]*cell,region.shape[0]*cell),Image.Resampling.NEAREST)
        mask = mask.crop((0,0,rect[2]-rect[0],rect[3]-rect[1]))
        if np.count_nonzero(np.minimum(mask, matte.crop(rect)) > 24) >= 4:
            yield rect, mask


def clean_canopy(matte, daylight):
    """Exclude the interiors of roofs from the support of a moving tree.

    An isolated Cycles pass can see enclosed leaf samples between the walls
    of a house. In the original view the walls hide them, but at an angle
    the unlit samples pull a black silhouette out of the surrounding masonry.
    Use only truly dark, solid *day* samples, even on the night maps.
    """
    pixels = np.asarray(daylight)
    occluded = (pixels[:, :, 3] > 76) & (pixels[:, :, :3].max(axis=2) < 7)
    return Image.fromarray(np.where(occluded, 0, np.asarray(matte)).astype(np.uint8))


def shaded_ground(daylight, plants):
    """Nearest soil under the silhouette of a bush when viewed from the side.

    Only touch opaque, lightless patches under a plant within 18 capture
    pixels of real ground. Leave contact shade and enclosed rooms alone.
    Keep the same donor texel across lighting changes.
    """
    data = np.asarray(daylight)
    solid = data[:, :, 3] > 247
    value = data[:, :, :3].max(axis=2)
    y, x = np.nonzero(solid & (value < 8) & plants)
    if not len(y):
        return None
    ground = solid & (value > 19)
    u, v = x.copy(), y.copy()
    remaining = np.arange(len(x))
    for radius in (1, 2, 3, 5, 8, 12, 18):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                       (1, 1), (-1, 1), (-1, -1), (1, -1)):
            if not len(remaining):
                break
            step = round(radius*.707) if dx and dy else radius
            a = np.clip(x[remaining]+dx*step, 0, ground.shape[1]-1)
            b = np.clip(y[remaining]+dy*step, 0, ground.shape[0]-1)
            found = ground[b, a]
            u[remaining[found]], v[remaining[found]] = a[found], b[found]
            remaining = remaining[~found]
    keep = (x != u) | (y != v)
    return y[keep], x[keep], v[keep], u[keep]


class Patch:
    def __init__(self, view, layer, box, mask=None, distance=None):
        self.layer = layer
        self.box = box
        self.mask = mask
        self.distance = distance
        self.crown = None
        self.repair = None
        self.clip = None
        self.resolution = view['resolution']
        # Maximum projected travel of a point at unit depth for this lens.
        self.travel = view['pivot'] * min(.10*view['focal'], 15.)
        self.left = self.top = self.width = self.height = 0
        site = view['site']
        family = layers.family(layer)
        target = 43 if site in layers.PARKS and layer=='water' else DENSITY[family]
        self.density = SCENE_DENSITY.get(site, {}).get(family,target)
        self.sharpen = (layer=='paving' and site in ('edinburgh','zagreb') or
                        layer=='land' and site in ('genoa','nice'))
        self.park_tree = site in layers.PARKS and family=='leaves'
        if site in GARDEN_TREES and family in ('leaves','flowers'):
            # Favour the gardens. The last park rows appear only at
            # the limits of travel, and the rear row is behind roofs.
            x,y,r,_ = np.array(box)/self.resolution
            side = max(view['extent']/2-r, x-view['extent']/2)
            down = y-view['rise']/2
            span,limit,depth,outer,inner = GARDEN_TREES[site]
            edge = down>limit or side>span
            self.density = outer if edge or distance>depth*view['pivot'] else inner
        elif site in GARDEN_TREES and layer=='sky':
            self.density = 26
        elif self.park_tree:
            # Use the same lighting pass on the whole crown. Favour the
            # nearest trees, except those wholly outside both base crops.
            x,y,r,b = np.array(box)/self.resolution
            dx = max(view['extent']*.5-r,x-view['extent']*.5)
            dy = max(view['rise']*.5-b,y-view['rise']*.5)
            depth = distance/view['pivot']
            if (dx>22 or dy>16) and (dx>10.5 or dy>23):
                self.density = 27
            else:
                self.density = 54 if depth<.94 else 46 if depth<1.045 else 34

    def size(self, scale):
        pixels = self.density*scale/self.resolution
        w,h = self.box[2]-self.box[0], self.box[3]-self.box[1]
        self.width = min(WIDTH-8, max(8, round(pixels*w/2)*2))
        self.height = max(8, round(pixels*h/2)*2)
        return self.width+8,self.height+8

    def uv(self, point):
        x,y,u,v = self.box
        return (self.left+np.clip((point[:,0]-x)/(u-x),0,1)*self.width,
                self.top+np.clip((point[:,1]-y)/(v-y),0,1)*self.height)

    def bend(self, pos, depth):
        """Follow the branches of a row of overlapping trees.

        A single plant can use one flat cutout. The silhouettes of whole
        avenues often join up, even when one tree is several buildings
        behind the next. Fit their support to the actual vertex positions
        so distant crowns stay behind walls as the eye moves.
        """
        if len(pos) < 6 or depth.min() <= .1 or np.ptp(self.travel/depth) < .065:
            return
        x,y,u,v = self.box
        # Planter boxes and flower beds sit close to walls and paving. Fit
        # their low silhouettes more tightly than the high crowns of trees.
        spacing = self.resolution*(.29 if layers.family(self.layer)=='flowers' else .46)
        nx,ny = math.ceil((u-x)/spacing), math.ceil((v-y)/spacing)
        col,row = np.rint((pos-[x,y])*[nx/(u-x),ny/(v-y)]).astype(int).T
        cells = row*(nx+1)+col
        order = np.lexsort((depth,cells))
        occupied, first, counts = np.unique(cells[order],return_index=True,return_counts=True)
        # The front of the crown covers its own twigs. A percentile
        # avoids pulling an entire branch up to one stray leaf.
        grid = np.zeros((ny+1,nx+1))
        grid.flat[occupied] = depth[order[first+(counts-1)//6]]
        # Extend the nearest sampled branches across the transparent
        # border. Smooth once so the supports turn gently between trees.
        def neighbours(a):
            b = np.pad(a,1,mode='edge')
            return b[1:-1,:-2]+b[1:-1,2:]+b[:-2,1:-1]+b[2:,1:-1]
        while (grid == 0).any():
            n = neighbours((grid>0).astype(int))
            grid = np.where(grid>0,grid,neighbours(grid)/np.maximum(n,1))
        # Two overlapping crowns may belong to trees many metres apart.
        # Bound the change of apparent displacement per pixel, rather than
        # the world-space slope. Steep jumps in inverse depth stretch the
        # painted branches into spikes or fold a support over itself.
        # Pitch moves much less than yaw. Allow a steeper gradient up
        # the tree where its branches turn away behind a wall or hedge.
        # Keeping the *projected* horizontal slope well below one still
        # prevents folding at both ends of the orbit.
        def envelope(a):
            for axis, length in ((0, v-y), (1, u-x)):
                steps = a.shape[axis]
                slope = np.linspace(0, (.56 if axis==0 else .235)*length/self.resolution, steps)
                if axis == 0:
                    slope = slope[:, None]
                for _ in range(2):
                    a = np.flip(np.minimum.accumulate(a-slope, axis=axis)+slope, axis)
            return a
        shift = self.travel / (.72*grid+.07*neighbours(grid))
        # Prefer the nearer crown where two silhouettes overlap.
        shift = .43*envelope(shift)-.57*envelope(-shift)
        grid = self.travel / shift - .095
        px = np.column_stack([a.ravel() for a in np.meshgrid(np.linspace(x,u,nx+1),np.linspace(y,v,ny+1))])
        # Exclude empty cells in the corners and between branches, leaving
        # a ring for filtering, motion and the edge of the actual coverage.
        cells = self.mask.resize((nx,ny), Image.Resampling.BOX)
        keep = np.asarray(cells.filter(ImageFilter.MaxFilter(3))) > 0
        ids = np.arange(grid.size).reshape(grid.shape)[:-1,:-1][keep]
        tri = ids[:,None]+np.array([0,nx+1,nx+2,0,nx+2,1])
        self.crown = px,grid.ravel(),tri.ravel()

    def shoreline(self, color, alpha):
        # Under the opaque banks Cycles can see the *inside* of a rock or
        # a bridge footing in a water reflection. Extend the adjacent water
        # beneath it so the camera can move away from that exact sightline.
        # Derive the mask in sunlight once, then share it with night and dusk.
        if not hasattr(self,'submerged'):
            visible = ((color.max(axis=2)>16) & (alpha>200)).astype(np.uint8)
            clear = np.asarray(Image.fromarray(visible).filter(ImageFilter.MinFilter(5)))>0
            def nearest(valid):
                width = valid.shape[1]
                i = np.arange(width,dtype=np.int32)[None,:]
                left = np.maximum.accumulate(np.where(valid,i,-width),axis=1)
                right = np.minimum.accumulate(np.where(valid,i,2*width)[:,::-1],axis=1)[:,::-1]
                return np.where(i-left<right-i,left,right)
            y,x = np.nonzero((~clear)&(alpha>0))
            u,v = nearest(clear)[y,x],nearest(clear.T)[x,y]
            # A river crossing or the far bank may hide an entire row.
            good_x, good_y = (u>=0)&(u<self.width), (v>=0)&(v<self.height)
            across = good_x & (~good_y | (abs(u-x)<abs(v-y)))
            u,v = np.where(across,u,x), np.where(~across&good_y,v,y)
            a = np.clip(u+np.clip(u-x,-72,72),0,self.width-1)
            b = np.clip(v+np.clip(v-y,-72,72),0,self.height-1)
            self.submerged = y,x,np.where(clear[b,a],b,v),np.where(clear[b,a],a,u)
        y,x,b,a = self.submerged
        color[y,x] = color[b,a]

    def paste(self, atlas, alpha, image):
        part = image.crop(self.box)
        if self.repair is not None:
            data = np.array(part)
            y,x,b,a = self.repair
            original = data[y,x,:3]
            data[y,x,:3] = np.rint(.38*original + .62*data[b,a,:3]).astype(np.uint8)
            part = Image.fromarray(data)
        if self.sharpen:
            coverage = part.getchannel('A')
            part = part.convert('RGB').filter(ImageFilter.UnsharpMask(1,85,3))
            part.putalpha(coverage)
        if self.mask:
            part.putalpha(Image.fromarray(np.minimum(self.mask, part.getchannel('A'))))
        part = part.resize((self.width,self.height), Image.Resampling.LANCZOS)
        data = np.asarray(part)
        a = data[:,:,3]
        color = data[:,:,:3].copy()
        if self.layer == 'water':
            self.shoreline(color,a)
        if self.layer == 'sky':
            # The mountain backdrop meets the opaque ground. Extend the
            # lowest colour in each column into the overscan, never black.
            indices = np.maximum.accumulate(np.where(a > 120, np.arange(len(a))[:,None], 0))
            color = color[indices, np.arange(a.shape[1])[None,:]]
            # The sides of the painted ridges are trapezoidal in a perspective
            # view. Carry the last wooded slope around both corners of the
            # panorama, beyond the widest framing and maximum tilt.
            border = round(self.width * .074)
            color = np.pad(color[:,border:-border], ((0,0),(border,border),(0,0)), mode='reflect')
        elif not self.mask and self.layer != 'paving' and (a < 245).any():
            # Reducing the tessellation uncovers a few texels behind the
            # rocks and cataracts. Pull their own colour across the edge at
            # progressively coarser scales, never the sky or the river below.
            for factor in (4,16,64,256,1024,4096):
                if a.min() >= 228:
                    break
                small = part.resize((max(1,self.width//factor),max(1,self.height//factor)),
                                    Image.Resampling.BOX)
                fill = np.asarray(small.resize(part.size, Image.Resampling.BILINEAR))
                take = (a < 228) & (fill[:,:,3] > 0)
                color[take] = fill[:,:,:3][take]
                a = np.where(take,255,a)
        elif (a == 0).any():
            # Store unassociated colour next to a shared opacity map. Dilate
            # around leaf edges before AVIF chroma filtering and bilinear GL.
            valid = a > 5
            for _ in range(3):
                prev = np.pad(color*valid[:,:,None],((1,1),(1,1),(0,0)),mode='edge')
                active = np.pad(valid,1,mode='edge')
                total = np.zeros_like(color, dtype=np.uint16)
                count = np.zeros(valid.shape,dtype=np.uint8)
                for dx,dy in ((0,1),(1,0),(2,1),(1,2)):
                    total += prev[dy:dy+len(a),dx:dx+self.width]
                    count += active[dy:dy+len(a),dx:dx+self.width]
                take = ~valid & (count>0)
                color[take] = total[take]//count[take,None]
                valid[take] = True
        if self.park_tree:
            # Recover fine fronds lost to resampling followed by GL_LINEAR.
            # Filter after colour dilation, keeping the shared alpha intact.
            color = np.asarray(Image.fromarray(color).filter(ImageFilter.UnsharpMask(1,35,4)))
        y,x,h,w = self.top,self.left,self.height,self.width
        atlas[y-4:y+h+4,x-4:x+w+4] = np.pad(color, ((4,4),(4,4),(0,0)), mode='edge')
        if self.mask or self.layer == 'paving':
            alpha[y:y+h,x:x+w] = a


# Local quay angle, origin x/d, far and near bank, stationary hull boxes.
RIVER_BANKS = {
    'gdansk': (35.739, 1.914, 5.762, -4.24, -34.46,
               ((-13.58,-6.81,4.25,1.43), (2.23,-31.18,9.2,1.65))),
    'lyon': (28.113, -.317, -.273, 0., -24.57,
             ((-9.46,-2.6,2.64,.95), (-5.24,-11.42,2.64,1.10),
              (22.37,-5.24,2.19,.91), (0.,-21.30,1.74,1.3))),
    'zaragoza': (-26.438, -2.278, 1.077, 0., -25.516, ()),
}


def bank_travel(site, eye, x, d):
    """Follow the reflection across the water, stationary at walls and hulls."""
    if site == 'valencia':
        angle, x0, d0 = 8.41, -.381, .12
    else:
        angle, x0, d0, bank, near, hulls = RIVER_BANKS[site]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    u, v = c*(x-x0) + s*(d-d0), c*(d-d0) - s*(x-x0)
    eye_v = c*(eye[1]-d0) - s*(eye[0]-x0)
    if site == 'valencia':
        # The mirrored shell sits above a curved plinth. At the centre
        # the ribs appear to recede into the water from further behind.
        front = -35.382 + 18.811*np.abs(u/15.197)**2.034
        plinth = 10.74 - np.sqrt(10.74**2 - np.clip(u, -8.847, 8.847)**2) - 4.94
        anchor = plinth + .143*np.maximum(0., -v-9.)
        travel = (v-anchor)/(eye_v-anchor)
        # Let the two background pools behind the footbridges follow the
        # far side of the water, tapering at the low connecting paths.
        beyond = np.minimum((v-8.649)/(eye_v-8.649), .014*(v-.638))
        outside = np.minimum(beyond, .014*(np.abs(u)-8.91))
        travel = np.maximum(travel, outside)
        travel = np.minimum(travel, .015*(15.17-np.abs(u)))
        return np.minimum(travel, .035*(v-front-.055)/(1.+2.45*np.abs(u)/15.197))

    # A vertical post in the water paints a ray from its foot toward the
    # eye. Compute the ray fraction in the bank's own coordinates. Other
    # hulls, piers and walls appear in front of that first reflection.
    eye_u = c*(eye[0]-x0) + s*(eye[1]-d0)
    travel = np.minimum((v-bank+.10)/(eye_v-bank), .014*(v-near-.32))
    for cx, cd, hw, hd in hulls:
        # The reflection fans out in projected x. Follow its near edge
        # and return smoothly to the embankment at either end of the hull.
        reach = np.maximum(0., (v-cd+hd)/(eye_v-cd+hd))
        along = np.abs(u-cx-reach*(eye_u-cx)) - hw*(1.-reach)
        fade = np.maximum(np.maximum(along,v-cd-hd),0.)
        travel = np.minimum(travel, reach+.014*fade)
    if site == 'zaragoza':
        # Upstream face of the diagonal stone bridge, allowing the same
        # ray to follow each of the six arches across its own reflection.
        across = u + 2.497 - .372*v
        offset = eye_u + 2.497 - .372*eye_v
        bridge = np.maximum((across-1.63)/(offset-1.63), -.011*(across+1.63))
        travel = np.minimum(travel, np.maximum(0.,bridge))
    return np.minimum(travel, .014*(30.95-np.abs(x)))


class Pack:
    def __init__(self, source, target, proof, wide=False):
        self.source = source
        self.target = target
        self.proof = proof
        self.wide = wide
        self.view = v = json.loads((source/'view.json').read_text())
        self.c = v['cosine']
        self.s = v['sine']
        self.eye = np.asarray(v['eye'])
        self.res = v['resolution']
        self.center = np.array([v['extent'],v['rise']]) * self.res * .5
        self.focal = v['focal']
        # Register the painted foothills with the far shore or field.
        # A nearby valley needs much less separation than the open sea.
        site = v['site']
        relative = dict(wave=3.75, hydrogen=1.56, loch=1.49, polder=1.54,
                        solar=1.08, csp=1.31, wind=1.46, offshore=4.9,
                        hydro=1.42, beacon=1.34, oil=1.195)
        ratio = SKIES[site].depth if site in SKIES else relative.get(site,1.85)
        self.horizon = v['pivot']*ratio
        if v['site'] == 'gas':
            # The low sun is reflected between the plant and the
            # breakwater off the village, at the back of the bay.
            self.horizon = (37.-self.eye[1])*self.c + (self.eye[2]+1.1)*self.s
        self.solid, self.alpha = [], []
        self.patches = []
        target.mkdir(exist_ok=True, parents=True)

    def point(self, xyz):
        x,d,z = (xyz-self.eye).T
        k = self.focal*self.res/np.maximum(d*self.c-z*self.s,.01)
        return self.center + np.stack((x*k,-(d*self.s+z*self.c)*k),axis=1)

    def plane(self, points, distance):
        x,h = ((points-self.center) * (np.asarray(distance)[...,None]/(self.focal*self.res))).T
        return self.eye + np.stack((x, distance*self.c-h*self.s, -distance*self.s-h*self.c),axis=1)

    def trim(self, mesh, box=None, *, apron=False):
        # Intersect with the four planes of the lighting capture. A slab
        # supporting several paved paths can extend beyond the fitted UV
        # rectangle. Clamping the corners would pull all the paving inward.
        lo = np.zeros(2) if box is None else np.asarray(box[:2])
        hi = self.center*2 if box is None else np.asarray(box[2:])
        left, top = self.center-lo
        right, bottom = hi-self.center
        planes = [(0,-1,left),(0,1,right),(1,-1,bottom),(1,1,top)]
        if apron:
            planes.append(planes.pop(1))
        for axis,bound,limit in planes:
            x,d,z = (mesh[:,:3]-self.eye).T
            depth = d*self.c-z*self.s
            offset = x if axis==0 else d*self.s+z*self.c
            margin = depth*limit-offset*(self.res*self.focal*bound)
            if apron and axis == 0 and bound == 1:
                # Wide framing at full tilt reveals a little extra ground
                # and open water on the right at shallow camera angles.
                # Preserve the real surface beyond the colour capture. Split
                # at its edge so UV clamping never smears the visible paths.
                outer = clip(mesh, -margin)
                a,d,z = (outer[:,:3]-self.eye).T
                extent = (d*self.c-z*self.s)*(limit+4*self.res)
                return np.concatenate([clip(mesh, margin), clip(outer, extent-a*self.res*self.focal)])
            mesh = clip(mesh, margin)
        return mesh

    def structures(self):
        data = np.load(self.source/'charts.npz')
        self.mapped = mapped = data['mapped']
        self.start = start = int(data['start'])
        face, flags, uv = data['face'], data['flags'], data['uv']
        is_quad = data['is_quad']
        # Use the visible sample chosen by the unwrapping pass. Older
        # caches sampled every small face at the polygon centroid.
        if 'samples' in data:
            self.pixels = data['samples'].T
        else:
            center = (uv[:,:3].sum(axis=1)+uv[:,3]*is_quad[:,None])/(3+is_quad[:,None])
            self.pixels = np.rint(center[~mapped]).astype(int).T
        count = self.pixels.shape[1]
        tile = np.arange(count) if self.proof or count < 1024 else detail_tiles(self.source, self.pixels)
        self.u, self.v = 2*(tile%(WIDTH//2)), start+2*(tile//(WIDTH//2))
        self.offset = start + math.ceil(count/(WIDTH//2))*2
        uv[~mapped,:,0] = self.u[:,None]+1
        uv[~mapped,:,1] = self.v[:,None]+1
        origin, span = data['origins'][mapped], data['span'][mapped]
        pad = surface_samples.inset(span,is_quad[mapped])[:,None,None]
        uv[mapped] = np.clip(uv[mapped],origin[:,None]+pad,origin[:,None]+span[:,None]-pad)
        glass = flags[:,0] == layers.GLAZING
        geometry = np.concatenate((face,flags[:,:,None],uv),axis=2)
        self.solid.append(corners(geometry[~glass],is_quad[~glass]))
        if glass.any():
            self.alpha.append(corners(geometry[glass],is_quad[glass]))

    def ground_regions(self, box):
        """Share the capture across the real ground, split at the same camera planes."""
        layout = GROUND_BANDS.get(self.view['site'])
        if layout is None:
            return [Patch(self.view,'land',box)]
        w,h = (2*self.center).astype(int)
        split, upper, lower = layout
        edge = round(self.center[1]+split*self.res)
        patches = []
        for y,t,band in ((0,edge,upper),(edge,h,lower)):
            cuts, densities, sharpen = band
            edges = [0, *(round(self.center[0]+u*self.res) for u in cuts), w]
            for i,(x,r,density) in enumerate(zip(edges,edges[1:],densities)):
                # Include a few extra source pixels for filtering along a cut.
                rect = max(x-4,box[0]),max(y-4,box[1]),min(r+4,box[2]),min(t+4,box[3])
                if rect[2]<=rect[0] or rect[3]<=rect[1]:
                    continue
                patch = Patch(self.view,'land',rect)
                patch.clip = x,y,r,t
                patch.density = density
                patch.sharpen = i==sharpen
                patches.append(patch)
        return patches

    def regions(self):
        canopy = None
        ground = []
        for name in self.view['layers']:
            with Image.open(self.source/(name+'_evening.png')) as image:
                matte = image.getchannel('A')
            plants = layers.family(name) in ('leaves', 'flowers')
            if plants and not self.proof:
                with Image.open(self.source/(name+'_day.png')) as image:
                    matte = clean_canopy(matte, image)
                if 'land' in self.view['layers']:
                    occupied = np.asarray(matte) > 60
                    if canopy is None:
                        canopy = occupied
                    else:
                        canopy |= occupied
            box = matte.getbbox()
            if not box:
                print('Empty layer',name)
                continue
            if layers.family(name) not in CARDS:
                if name == 'land':
                    ground = self.ground_regions(box)
                    self.patches.extend(ground)
                else:
                    self.patches.append(Patch(self.view,name,box))
                continue
            points = np.load(self.source/(name+'.npy'))
            pos = points[:,:2]*[self.res,-self.res] + self.center
            for rect,mask in components(matte,max(5,self.res//4)):
                x,y,u,v = rect
                idx = np.nonzero((pos[:,0]>=x)&(pos[:,0]<u)&(pos[:,1]>=y)&(pos[:,1]<v))[0]
                if len(idx):
                    a,b = (pos[idx]-[x,y]).astype(int).T
                    idx = idx[np.asarray(mask)[b,a] > 0]
                if not len(idx):
                    idx = np.array([np.argmin(np.sum((pos-[(x+u)/2,(y+v)/2])**2,axis=1))])
                # A leaf card is attached to its canopy, independent of the
                # moving camera and of all the branches and façades behind.
                distance = float(np.percentile(points[idx,2], 24))
                patch = Patch(self.view,name,rect,mask,distance)
                if plants:
                    # Place the near side of a leaf ahead of its centre.
                    # Keep only this component of the common foliage mask.
                    patch.mask = Image.fromarray(np.minimum(mask, matte.crop(rect)))
                    patch.distance -= .095
                    patch.bend(pos[idx],points[idx,2])
                self.patches.append(patch)
        if ground and canopy is not None:
            with Image.open(self.source/'land_day.png') as image:
                for patch in ground:
                    x,y,u,v = patch.box
                    patch.repair = shaded_ground(image.crop(patch.box),canopy[y:v,x:u])

    def arrange(self):
        # Sintra has over twenty overlapping rows of tree canopies. If
        # the shelves still overflow, soften the foliage furthest from the
        # subject first. Keep all five bakes, the branch silhouettes and
        # the original resolution of the architecture.
        for step in range(35):
            scale = 1. - min(step, 23)*.026

            def size(patch):
                if step <= 23 or layers.family(patch.layer) != 'leaves':
                    return patch.size(scale)
                depth = abs(patch.distance / self.view['pivot'] - 1.)
                weight = min(1., max(.25, 5.*depth))
                return patch.size(scale * (1. - (step-23)*.05*weight))

            rows = []
            height = (self.offset+7)&~7
            # Both open-sea scenes have a strip of reflected sunlight
            # in the lower right corner, alongside the sky.
            ocean = self.view['site'] in ('offshore', 'oil')
            for patch in sorted(self.patches,key=lambda p:(ocean and p.layer=='sky', -size(p)[1])):
                w,h = size(patch)
                if ocean and patch.layer=='sky':
                    # Reserve the complete bottom row including the
                    # 600×744 reflection and its four-pixel border.
                    patch.width = min(patch.width, WIDTH-608-8)
                    w,h = WIDTH,max(h,752)
                # Stack small crowns in the free space below shorter
                # neighbours. Keep the wide rows available for paving,
                # water and long tree lines, including their gutters.
                shelf = min((row for row in rows
                             if row[2]-row[0] >= w and row[3] >= h),
                            key=lambda row: (row[3],row[2]-row[0]), default=None)
                if shelf is None:
                    x,y = 0,height
                    shelf = [0,y,WIDTH,h]
                    height += h
                    rows.append(shelf)
                else:
                    x,y = shelf[:2]
                    if shelf[3]-h >= 16:
                        rows.append([x,y+h,x+w,shelf[3]-h])
                patch.left,patch.top = x+4,y+4
                shelf[0] += w
            if height <= MAX_HEIGHT:
                break
        if height > MAX_HEIGHT:
            raise ValueError(f"{self.view['site']} needs {height} atlas rows, limit {MAX_HEIGHT}")
        # Use the empty end of a row for horizontal detail, without
        # extending into a neighbouring stack or the reflected sun strip.
        for patch in self.patches:
            if patch.width <= WIDTH//3 and not patch.mask:
                continue
            limit = WIDTH-608 if ocean and patch.top+patch.height+4 > height-752 else WIDTH
            for other in self.patches:
                if (other.left > patch.left and other.top < patch.top+patch.height+8
                        and other.top+other.height+8 > patch.top):
                    limit = min(limit,other.left-4)
            factor = min(1.24, 1./scale) if patch.mask else 1./scale
            patch.width = max(patch.width,min(limit-patch.left-4,round(patch.width*factor)))
        # Two long strips sometimes only fit by sharing a row, leaving
        # several hundred unused scanlines. Scale the boundaries together
        # so the gutters cannot overlap, even in a stack of small crowns.
        base = (self.offset+7)&~7
        if height > base and scale < 1 and MAX_HEIGHT-height > 64:
            stretch = min((MAX_HEIGHT-base)/(height-base), 1.24, 1./scale)
            def boundary(y):
                return base + round((y-base)*stretch/2)*2
            for patch in self.patches:
                top = boundary(patch.top-4)+4
                patch.height = boundary(patch.top+patch.height+4)-4-top
                patch.top = top
            height = boundary(height)
        self.height = (height+15)&~15
        self.alpha_top = min((p.top-4 for p in self.patches if p.mask or p.layer=='paving'),default=self.height)
        print('Charts:',self.offset,'total height',self.height,'sample scale',round(scale,2),
              collections.Counter(p.layer for p in self.patches))

    def water(self, mesh):
        """Approximate the travel of a reflected ray at each vertex.

        A mooring reflects about its waterline, the sky follows the far
        plane. Carry the reflection across the surface as the eye moves,
        avoiding a second full scene draw on the phone.
        """
        x,d,z = mesh[:,:3].T
        pivot = self.view['pivot']
        depth = (d-self.eye[1])*self.c-(z-self.eye[2])*self.s
        site = self.view['site']
        travel = 1-depth/pivot
        if site in ('hydro', 'beacon', 'nuclear', 'polder', 'wave', 'hydrogen', 'vienna'):
            # Most of the channel is beside a stone bank, the wall of
            # the dam or a mooring. Pin the reflections and contact
            # shadows to their actual position on the water.
            travel = np.zeros_like(depth)
        elif site == 'gas':
            travel = 1-depth/self.horizon
        elif site == 'copenhagen':
            distance = -.512*d + math.sqrt(1-.512**2)*x
            travel = (distance-2)/(-.512*self.eye[1]-2)
        elif site in ('stockholm', 'zurich', 'coal'):
            # Angle and offset of the steamer, bridge piers or timber
            # fenders along each quayside. Their reflections start here.
            angle, anchor, reach = {
                'stockholm': (.349, (0., -11.96), 2.4),
                'zurich': (.24, (-4.238, -33.45), 1.055),
                'coal': (0., (0., -4.5), .573),
            }[site]
            outward = np.array([math.sin(angle), -math.cos(angle)])
            edge = outward @ anchor + reach
            travel = (x*outward[0] + d*outward[1] - edge)/(self.eye[:2] @ outward - edge)
            if site == 'zurich':
                # Both quays angle away from the bridge. Allow a grid
                # cell for interpolation across the waterline, including
                # the gunwale of the launch moored at the left wall.
                for x0,d0,nx,nd,margin in ((-3.488,-35.817,35.756,-40.512,3.54),
                                           (12.89,-30.672,-40.542,-31.11,2.38)):
                    edge = nx*x0 + nd*d0 + margin*math.hypot(nx,nd)
                    across = nx*x + nd*d - edge
                    travel = np.minimum(travel,across/(nx*self.eye[0]+nd*self.eye[1]-edge))
        elif site == 'hanover':
            # Ease the Rathaus reflection into the shore on both sides
            # and finish the transition before the swans. An abrupt change
            # of slope bends the reflected masonry at full parallax.
            travel = (d+7.61)/(self.eye[1]+7.61)
            along = np.clip((d+30.75)/19.,0,1)
            across = np.clip((9.37-np.abs(x))/6.73,0,1)
            travel *= along**2*(3-2*along)*across**2*(3-2*across)
        elif site == 'marseille':
            # Beyond the last swinging mooring the water reflects open
            # sky. Let this strip follow the eye to cover the lower right
            # corner of the landscape camera. Keep the boats and the
            # opposing fish quay pinned to their own reflections.
            travel = .18*np.clip((x-17.)/9,0,1)*np.clip((-d-52.)/19,0,1)
        elif site == 'london':
            # The launch is moored 10 m in front of the bridge. Its
            # reflection starts at the hull, not at the viaduct's feet.
            plane = (-11.67-self.eye[1])*self.c - (-2.14-self.eye[2])*self.s
            side = np.abs(x-self.eye[0]-(1.051-self.eye[0])*depth/plane)
            local = np.maximum(0.,1-depth/plane)
            travel = np.minimum(travel,local+.018*np.maximum(0.,side-2.5))
        elif site == 'offshore':
            # Every piling and its striped reflection share a vertical
            # plane. Keep the full waterline still, including triangles
            # crossing behind the base. The sun moves separately.
            travel = np.full_like(depth,.51)
            u = self.focal*(x-self.eye[0])/np.maximum(.1,depth)
            hubs = np.loadtxt(ROOT/'app/src/main/assets/hillside/offshore/wide/turbines.csv',delimiter=',')
            for hx,hd,_,radius in hubs[::-1]:
                offset = .72*radius/4.66
                plane = hd-self.eye[1]+offset*.809
                delta = np.abs(u-self.focal*(hx+offset*.588)/plane)
                # Use the closest tower's reflection plane. Extend it by
                # a grid cell either side, then taper its influence across
                # the adjacent water and into the next row behind it.
                side = np.maximum(0.,delta-.67)*depth/self.focal
                behind = np.maximum(0.,depth-1.048*plane)
                local = np.maximum(0.,1.-depth/(plane*self.c+self.eye[2]*self.s)-.011)
                travel = np.minimum(travel,local+.108*side+.037*behind)
            # The moored launch and buoy have their own contact plane,
            # in front of the first tower. Fade it into the open sea.
            plane = (-18.5-self.eye[1])*self.c+self.eye[2]*self.s
            side = np.abs(x-self.eye[0]-(-2.31-self.eye[0])*depth/plane)
            local = np.maximum(0.,1-depth/plane-.009)
            travel = np.minimum(travel,local+.092*np.maximum(0.,side-1.88)
                                +.051*np.maximum(0.,depth-plane-1.1))
        elif site in RIVER_BANKS or site == 'valencia':
            travel = bank_travel(site, self.eye, x, d)
        elif site in SKIES and site not in ('oslo', 'lisbon'):
            # Dense city quays, canals and pools have several nearby
            # reflection planes. Keep contact at every hull and pier.
            # Oslo's open fjord and the distant Tagus use the shared
            # horizon approximation above.
            travel = np.zeros_like(depth)
        mesh[:,3] = layers.REFLECTION + np.rint(255*np.clip(travel,0,.94))

    def attach(self, patch):
        layer = patch.layer
        if layer == 'sky' or layers.family(layer) in CARDS:
            x,y,u,v = patch.box
            point = np.array([[x,y],[x,v],[u,v],[u,y]])
            if layer == 'sky':
                # Extend the sky underneath the entire ground and over the
                # lateral camera guard bands. Texture borders have gutters.
                px = self.center+np.array([[-38,-34],[-38,36],[38,36],[38,-34]])*self.res
                px = np.concatenate((point,px))
                z = self.horizon
                at = np.clip(px,[x,y],[u,v])
                pos = self.plane(px,z)
                mesh = np.column_stack((pos,np.full(len(px),layers.SKY),*patch.uv(at)))
                self.solid.append(mesh[[0,1,2,0,2,3, 4,5,1,4,1,0, 0,3,7,0,7,4,
                                        3,2,6,3,6,7, 1,5,6,1,6,2]])
            elif patch.crown is not None:
                px,distance,indices = patch.crown
                xyz = self.plane(px,distance)
                mesh = np.column_stack((xyz,np.full(len(px),layers.FOLIAGE),*patch.uv(px)))
                self.alpha.append(mesh[indices])
            else:
                tag = layers.STEAM if layer=='steam' else layers.FOLIAGE
                mesh = np.column_stack((self.plane(point,patch.distance),np.full(4,tag),*patch.uv(point)))
                self.alpha.append(corners(mesh))
        else:
            mesh = np.load(self.source/(layer+'.npy'))
            if layer == 'paving':
                # A flagstone tessellation can often be represented by one
                # coplanar support. Keep the original slope on inclined streets.
                points = mesh[:,:3].astype(np.float64)
                center = points.mean(axis=0)
                axes = np.linalg.eigh(np.cov((points-center).T))[1]
                basis = axes[:,1:]
                local = (points-center)@basis
                lower = local.min(axis=0)
                upper = local.max(axis=0)
                offset = (points-center)@axes[:,0]
                # Stockholm's granite kerbs stand a little higher than the
                # 7 cm setts. Both fit on the same sloping quay surface.
                if np.ptp(offset) < .17:
                    plane = np.array([lower,[lower[0],upper[1]],upper,[upper[0],lower[1]]])
                    height = offset.max() if axes[2,0]>0 else offset.min()
                    block = plane@basis.T + center + axes[:,0]*height
                    mesh = corners(np.column_stack((block,np.full(4,layers.PAVING))))
                elif self.view['site'] == 'edinburgh':
                    mesh = sloping_paving(points)
                else:
                    mesh[:,3] = layers.PAVING
            apron = (layer == 'land' and self.view['site'] in ('valencia', 'zaragoza', 'hanover')
                     or layer == 'water' and self.view['site'] in ('hanover', 'bratislava'))
            mesh = self.trim(mesh, patch.box if layer == 'paving' else patch.clip, apron=apron)
            if layer == 'water':
                self.water(mesh)
            group = self.alpha if layer=='paving' else self.solid
            group.append(np.column_stack((mesh,*patch.uv(self.point(mesh[:,:3])))))

    def pin_lights(self):
        if not self.view['pins']:
            return
        # Keep the warm rivets in the opaque bake. The animated glints sit
        # just ahead of the lights' front faces, still behind nearer girders.
        p = np.load(self.source/'pins.npy')
        p -= np.array([0., self.c, -self.s])*.064
        dx,dy = np.array([.055,0,0]), np.array([0,0,.055])
        corners3 = p[:,None] + np.array([-dx-dy,-dx+dy,dx+dy,dx-dy])
        sizes = np.tile([[0,0],[0,1],[1,1],[1,0]],(len(p),1,1))
        lamps = np.concatenate((corners3,np.full((len(p),4,1),layers.LAMP),sizes*[WIDTH,self.height]),axis=2)
        self.alpha.append(corners(lamps,np.ones(len(p),bool)))

    def halos(self):
        """Diffuse warmth around the brightest lamps in the night bake.

        Each emitter shares the existing translucent pass. Use its *world*
        position and the opaque depth buffer so nearer walls hide its light.
        Bound the total footprint as well as the count in a dense city.
        """
        if self.proof:
            return
        with np.load(self.source/'charts.npz') as data:
            uv, face = data['uv'], data['face']
            quad = data['is_quad'][:,None]
            static = data['flags'][:,0] == 0

        def centres(points):
            return (points[:,:3].sum(axis=1)+points[:,3]*quad)/(3+quad)

        x,y = np.rint(centres(uv)).astype(int).T
        with Image.open(self.source/'model_night.png') as image:
            rgb = detail_colors(np.asarray(image.convert('RGB')), x, y)
        r,g,b = rgb.astype(np.float32).T
        position = centres(face)
        xy = (self.point(position)-self.center)/self.res
        u,v = xy.T
        area = .5*np.linalg.norm(np.cross(face[:,1]-face[:,3],face[:,2]-face[:,0]),axis=1)
        lit = static & (r>208) & (g>122) & (g>1.05*b) & ((r-b>27.) | (r>234.))
        lit &= (abs(u)<25.5) & (abs(v)<21.) & (area>.00085) & (area<2.6)
        if not lit.any():
            return

        ray = position-self.eye
        depth = ray[:,1]*self.c-ray[:,2]*self.s
        bright = np.clip((r*.58+g*.42-131.)/93.,.24,1.)
        size = np.clip(np.sqrt(area)*self.focal/depth,.04,.63)
        radius = np.clip(.36+.60*size,.39,.67)*(.86+.2*bright)
        # Prefer compact hot emitters and the centre of the portrait.
        score = bright*(.68+.32*np.maximum(.1,1.-np.abs(size-.175)/.355))
        score[abs(u)>11.4] *= .65
        chosen = []
        budget = 156.  # Square metres on the reference projection, including quad corners.
        for i in np.flatnonzero(lit)[np.argsort(-score[lit],kind='stable')]:
            # Merge adjacent panes and the multiple faces of a lantern.
            if any((u[i]-u[j])**2+(v[i]-v[j])**2 < (.55*(radius[i]+radius[j]))**2
                   for j in chosen):
                continue
            budget -= 4*radius[i]**2
            if budget < 0:
                break
            chosen.append(i)
            if len(chosen) >= 150:
                break

        ids = np.asarray(chosen)
        pos = position[ids]-.111*ray[ids]/depth[ids,None]
        dx, dy = np.array([1,0,0]), np.array([0,self.s,self.c])
        rad = radius[ids]*depth[ids]/self.focal
        xyz = pos[:,None]+rad[:,None,None]*np.array([-dx-dy,-dx+dy,dx+dy,dx-dy])
        n = len(ids)
        coords = np.tile([[0,0],[0,1],[1,1],[1,0]],(n,1,1))*[WIDTH,self.height]
        power = np.where(bright[ids]>.77, layers.BRIGHT_HALO, layers.HALO)
        tags = np.broadcast_to(power[:,None,None],(n,4,1))
        self.alpha.append(corners(np.concatenate((xyz,tags,coords),axis=2),np.ones(n,bool)))

    def mesh(self):
        for patch in self.patches:
            self.attach(patch)
        self.pin_lights()
        self.halos()
        first = draw_order(np.concatenate(self.solid), True)
        separate = self.view['site'] in layers.TWO_SETS
        portrait = len(first)
        if not separate or not self.wide:
            keep = portrait_triangles(first,self.view)
            triangles = first.reshape(-1,3,6)
            portrait = int(keep.sum())*3
            # A shared model starts with all the opaque geometry a portrait
            # screen might need. Separate portrait models omit the rest.
            first = (triangles[keep] if separate else
                     np.concatenate((triangles[keep],triangles[~keep]))).reshape(-1,6)
        total = np.concatenate((first,draw_order(np.concatenate(self.alpha),False))) if self.alpha else first
        if not np.isfinite(total).all():
            raise ValueError(f"{self.source}: non-finite vertex data")
        lower = total[:,:3].min(axis=0)
        size = np.maximum(total[:,:3].max(axis=0)-lower,.001)
        xyz = np.rint((total[:,:3]-lower)/size*65535).astype('<u2')
        uv = np.rint(total[:,4:]*[65535/WIDTH,65535/self.height]).astype('<u2')
        tags = total[:,3].astype('<u2')
        solid = len(first)
        stones = tags[::3] == layers.STONE
        if stones.any():
            faces = xyz.reshape(-1,3,3)[stones] * (size/65535) + lower
            keep = np.ones(len(stones),bool)
            keep[stones] = visible_stone_faces(faces,self.eye,self.view['pivot'],self.view['site'])
            tags[tags==layers.STONE] = layers.TERRAIN
            solid = int(keep[:solid//3].sum())*3
            portrait = int(keep[:portrait//3].sum())*3
            keep = np.repeat(keep,3)
            xyz,uv,tags = xyz[keep],uv[keep],tags[keep]
        # Apply the Android decoder limit to the final index stream.
        if len(xyz) > 1_200_000:
            raise ValueError(f"{self.source}: {len(xyz)//3} triangles exceed the 400000 triangle limit")
        actor = self.view['actor'] or [0.]*10
        count, points, indices = indexed(np.column_stack((xyz,uv,tags)))
        header = struct.pack('<4s6I17fI', b'FLM3', solid,len(xyz),count,WIDTH,self.height,
                             self.alpha_top,*lower,*size,self.view['pivot'],*actor,portrait)
        buf = points+indices+self.coverage.tobytes()
        dest = self.target/'mesh.bin'
        dest.write_bytes(header+zlib.compress(buf,9))
        print(portrait//3,'portrait,',solid//3,'opaque,',(len(xyz)-solid)//3,'transparent triangles,',
              count,'vertices,',dest.stat().st_size,'bytes',flush=True)

    def atlas(self,label):
        with Image.open(self.source/('model_'+label+'.png')) as image:
            model = np.asarray(image.convert('RGB'))
        if model.max() < 16:
            raise ValueError('Empty Cycles surface bake: '+str(self.source)+' '+label)
        atlas = np.zeros((self.height,WIDTH,3),np.uint8)
        alpha = np.zeros((self.height,WIDTH),np.uint8)
        city = SITES[self.view['site']].get('collection') == 'Cities'
        atlas[:self.start] = soften_noise(model[:self.start],label,city=city)
        pixels = detail_colors(model, *self.pixels)
        for dx in range(2):
            for dy in range(2):
                atlas[self.v+dy,self.u+dx] = pixels
        for name in self.view['layers']:
            with Image.open(self.source/(name+'_'+label+'.png')) as img:
                for patch in self.patches:
                    if patch.layer == name:
                        patch.paste(atlas,alpha,img)
        if (self.view['site']=='offshore' and label!='night' or
                self.view['site']=='oil' and label not in ('night','day')):
            from offshore_surface import pack_sun
            with (Image.open(self.source/('sun_'+label+'.png')) as sun,
                  Image.open(self.source/('flat_'+label+'.png')) as flat):
                pack_sun(sun,flat,atlas,self.view['extent'])
        if label == 'evening':
            self.coverage = alpha[self.alpha_top:]
        dest = self.target/(label+'.avif')
        # Keep the full atlas dimensions at every exposure. Give the
        # two brightest bakes extra precision for fine sunlit detail.
        quality = (68 if city else 66) if label in ('day','evening') else 64
        Image.fromarray(atlas).save(dest,quality=quality,speed=7 if self.proof else 2,
                                    max_threads=4,subsampling='4:2:0')
        print(dest.name,dest.stat().st_size,'bytes',flush=True)

    def encode(self):
        self.structures()
        self.regions()
        self.arrange()
        self.atlas('evening')
        self.mesh()
        if not self.proof:
            for label in LIGHTS[1:]:
                self.atlas(label)


def check_source(site, wide, work, proof, destination=ROOT):
    """Prevent a stale atlas or a quick preview from replacing a production set."""
    view = json.loads((work/'view.json').read_text())
    expected = layers.PROOF_RESOLUTION if proof else layers.FULL_RESOLUTION
    if view['site'] != site or view['resolution'] != expected:
        raise ValueError(f'Unexpected bake for {site} at {work}. Run --bake again.')
    model = [view['focal'], *view['eye'], view['cosine'], view['sine']]
    folder = '' if site == 'alpine' else site
    baked = ROOT/'build/mobile'/folder
    packaged = destination/'app/src/main/assets/hillside'/folder
    # The same live model serves both reference cameras for most scenes.
    for variant in ([wide] if site in layers.TWO_SETS else [False, True]):
        relative = Path('wide' if variant else '')/'villa.mesh'
        # A proof can precede publishing either of the new camera grids.
        path = (baked if proof or not (packaged/relative).exists() else packaged)/relative
        with path.open('rb') as stream:
            header = struct.unpack('<4sHH8f', stream.read(40))
        if header[0] != b'FLX4' or not np.allclose(header[5:], model, atol=1e-4, rtol=0):
            raise ValueError(f'{path} and {work} have different cameras. Rebuild both renderers.')


def build(site, wide, args):
    use_wide = site in layers.WIDE_SET or wide
    base = args.destination/'app/src/main/assets/hillside'/('' if site=='alpine' else site)
    dest = base/('wide' if wide else '')/'live'
    reference = base/('wide' if use_wide else '')
    city = SITES[site].get('collection') == 'Cities'
    if args.recover_samples or args.recover_foliage:
        # A matched pair of published bakes contains everything required
        # for this pass. Leave the geometry and all five atlases intact.
        data, count = surface_samples.recover(dest, reference, city,
                                              legacy=args.recover_samples, foliage=args.recover_foliage)
        if count:
            with TemporaryDirectory(dir=dest.parent) as temp:
                updated = Path(temp)/'mesh.bin'
                updated.write_bytes(data)
                updated.replace(dest/'mesh.bin')
        print(dest, count, 'cleared foliage texels' if args.recover_foliage else
              'realigned charts and recovered colour samples')
        return
    blend = source_blend(site, use_wide)
    cache = args.work/'proofs' if args.proof else args.work
    work = cache/(site+('-wide' if wide else ''))
    if args.proof:
        dest = work/'live'
    if args.bake:
        if not blend.is_file():
            raise FileNotFoundError('Generate the landscape bakes first: '+str(blend))
        command = [args.blender,'-b','--factory-startup','--python-exit-code','1',str(blend),
                   '-P','tools/bake_models.py','--','--out',str(work.resolve())]
        if args.proof:
            command.append('--proof')
        # Keep Cycles' persistent render session out of the UV bake. On
        # some OptiX versions a previous transparent pass leaves the entire
        # bake black, despite Blender reporting a successful operation.
        for part in ('environment', 'surfaces'):
            subprocess.run(command+['--only',part],cwd=ROOT,check=True)
    check_source(site, wide, work, args.proof, args.destination)
    if args.proof:
        Pack(work,dest,True,wide).encode()
        return
    # Each mesh references all five maps by UV. Keep an interrupted bake
    # or a failed encode out of the APK. Stage outside the asset tree.
    stage = args.destination/'build'
    stage.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=stage, prefix='model-'+site+'-') as temp:
        Pack(work,Path(temp),False,wide).encode()
        # Use the matching lightweight renders in this staging directory
        # only. A standalone model export can precede their publication.
        if (reference/'villa.mesh').is_file() and all((reference/(l+'.avif')).is_file() for l in LIGHTS):
            data, count = surface_samples.recover(Path(temp), reference, city)
            if count:
                (Path(temp)/'mesh.bin').write_bytes(data)
            print(count, 'recovered colour samples')
        dest.mkdir(exist_ok=True, parents=True)
        for name in [*(label+'.avif' for label in LIGHTS), 'mesh.bin']:
            (Path(temp)/name).replace(dest/name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sites',nargs='+',choices=[*SITES,'all'])
    parser.add_argument('--bake',action='store_true',help='Recompute lighting in Blender before packing')
    parser.add_argument('--proof',action='store_true',help='Evening only, keep the test model off the APK')
    repair = parser.add_mutually_exclusive_group()
    repair.add_argument('--recover-samples',action='store_true',
                        help='Align charts and repair hidden samples in a matching pair without rebaking')
    repair.add_argument('--recover-foliage',action='store_true',
                        help='Clear unlit foliage against a matching daylight reference without rebaking')
    parser.add_argument('--work',type=Path,default=ROOT/'build/models')
    parser.add_argument('--destination',type=Path,default=ROOT)
    parser.add_argument('--blender',default='blender')
    parser.add_argument('--camera',choices=['both','portrait','wide'],default='both')
    args = parser.parse_args()
    if (args.recover_samples or args.recover_foliage) and (args.bake or args.proof):
        parser.error('Recovery requires existing production bakes')
    for site in SITES if 'all' in args.sites else args.sites:
        if args.camera != 'wide' or site not in layers.TWO_SETS:
            build(site,False,args)
        if args.camera != 'portrait' and site in layers.TWO_SETS:
            build(site,True,args)
