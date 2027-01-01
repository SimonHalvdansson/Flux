"""Bake, unwrap and encode the full 3D models for Android GLES 3."""
import argparse
import collections
from concurrent.futures import ThreadPoolExecutor
import copy
from functools import partial
import json
import math
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import zlib

import numpy as np
from PIL import Image, ImageChops, ImageFilter

import match_painting
import model_layers as layers
import sightlines
import surface_samples
from scene_cache import catalog, source_blend
from scene_paths import art
from city_skies import SKIES
from render_memory import render_finished

ROOT = Path(__file__).resolve().parents[1]
SITES = {entry['id']:entry for entry in catalog()}
LIGHTS = ('evening', 'day', 'night', 'dawn', 'dusk')
WIDTH = 2048
# Leave headroom on 4096px hardware. Two active RGBA atlases take <= 56 MiB.
MAX_HEIGHT = 3584
CARDS = ('leaves', 'flowers', 'steam')


# Target texels per projected metre before fitting the shelves. Keep
# narrow, detailed materials sharp at the expense of larger, softer ones.
DENSITY = dict(sky=27, water=39, land=45, panels=56, rapids=55, leaves=42,
               flowers=49, steam=39, paving=44)


# White spray and smoke before a darker ground hide more than their opacity says: the painting mixes light, the phone
# mixes colours. How many times the light of the ground they outweigh, measured against the paintings.
VEILS = dict(geneva=4.5, vantaa=3.3, potsdam=4.5, apeldoorn=4.5, tromso=2.6, stavanger=4., guimaraes=2.6, klaipeda=3.3, szeged=2.6, zabrze=2.6, jyvaskyla=2.6, lleida=2., oslo=2.6, bytom=3.3, setubal=2.6, miskolc=2.6, umea=2.6, leiden=2.6)
# Paving at two heights that must stay apart. One plane through both would hide the
# rails and the turntable in the arsenal's yard, which lie below the pavements.
TWO_LEVELS = {'kragujevac'}


# Vertical cut in projected metres from the image centre, then two bands.
# Each band lists horizontal cuts, target pixels per metre between the
# cuts, and the optional tile with fine joints to sharpen before reduction.
# The packer measures all of this itself for the cities, see Pack.seen_ground().
GROUND_BANDS = {
    # Keep the cycle lane, crossing and adjacent meadow in the 44 px/m bake.
    'city': (7.5, ((-8.81,8.48), (37,62,37), 1), ((-7.49,7.56), (35,61,35), 1)),
}

# Hills, districts and towers in the distance of a city share one card with the sky. Texels per
# metre of the soft sky, of the skyline and of its two ends, which come into view on wide screens
# only when the camera turns. The last value is half the width between those ends in metres.
SKYLINE = 17, 44, 26, 23.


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


def uncover(cover, black, origins, span, reach=64):
    """Which texel should lend its colour to each hidden one of the same chart.

    A pane, a cornice or a statue covers part of the wall behind it. Those
    texels bake black and bleed into the narrow strip that stays visible
    next to them, because a texel is as wide as a window frame. Carry the
    nearest visible colours of the chart in below whatever covers it, and
    out into its gutter. Leave a chart alone that nothing at all reaches.
    """
    height, width = cover.shape
    chart = np.full((height+2,width+2), -1, np.int32)
    lit = np.zeros(chart.shape, bool)
    for i,((x,y),(w,h)) in enumerate(zip(origins.tolist(),span.tolist())):
        chart[y-1:y+h+3,x-1:x+w+3] = i
        lit[y+1:y+h+1,x+1:x+w+1] = True
    lit[1:-1,1:-1] &= (cover >= 51) & ~black
    source = np.where(lit, np.arange(chart.size).reshape(chart.shape), -1).ravel()
    chart = chart.ravel()
    todo = np.flatnonzero((chart >= 0) & (source < 0))
    steps = (1, -1, width+2, -width-2)
    for turn in range(reach):
        if not len(todo):
            break
        lender = np.full(len(todo), -1, source.dtype)
        for k in range(4):
            # Start with another direction every time to avoid long streaks.
            near = todo + steps[(k+turn)%4]
            use = (lender < 0) & (chart[near] == chart[todo])
            lender[use] = source[near[use]]
        done = lender >= 0
        if not done.any():
            break
        source[todo[done]] = lender[done]
        todo = todo[~done]
    hidden = np.flatnonzero((chart >= 0) & ~lit.ravel() & (source >= 0))
    def flat(index):
        y, x = np.divmod(index, width+2)
        return (y-1)*width + x-1
    return flat(hidden), flat(source[hidden])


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


def draw_order(vertices, front, *, ground_paving=False):
    triangles = vertices.reshape(-1,3,6)
    key = triangles[:,:,1].mean(axis=1)
    order = np.argsort(key//8 if front else -key,kind='stable')
    if ground_paving and not front:
        # A whole quay can be a single pair of translucent triangles.
        # Their centres can lie in front of a tree rooted on the quay,
        # cutting the tree in half. Paint the ground decals first, keeping
        # the depth order within each group and the opaque depth test.
        paving = triangles[order,0,3] == layers.PAVING
        if paving.any():
            order = np.concatenate((order[paving], order[~paving]))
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
    lanes = mesh.shape[1]
    tri = mesh.reshape(-1,3,lanes)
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
    return np.concatenate(parts).reshape(-1,lanes)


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


def clean_canopy(matte, daylight, hidden=None):
    """Exclude the interiors of roofs from the support of a moving tree.

    An isolated Cycles pass can see enclosed leaf samples between the walls
    of a house. In the original view the walls hide them, but at an angle
    the unlit samples pull a black silhouette out of the surrounding masonry.
    Use only truly dark, solid *day* samples, even on the night maps.

    The shade inside a dense crown is as dark, and leaving it out opens holes
    in the tree. hidden: tells which leaves at the given rows and columns a
    wall covers in the original view.
    """
    pixels = np.asarray(daylight)
    occluded = (pixels[:, :, 3] > 76) & (pixels[:, :, :3].max(axis=2) < 7)
    if hidden is not None:
        y, x = np.nonzero(occluded)
        occluded[y, x] = hidden(y, x)
    return Image.fromarray(np.where(occluded, 0, np.asarray(matte)).astype(np.uint8))


def nearest_leaves(leaf, step):
    """Middle of each block of `step` pixels that holds leaves, and the distance of the nearest one there."""
    rows, columns = (-(-n//step) for n in leaf.shape)
    far = np.full((rows*step, columns*step), np.inf, np.float32)
    far[:leaf.shape[0],:leaf.shape[1]] = np.where(leaf > 0, leaf, np.inf)
    far = far.reshape(rows,step,columns,step).min(axis=(1,3))
    j,i = np.nonzero(np.isfinite(far))
    return np.minimum(np.column_stack((i,j))*step+step/2, np.array(leaf.shape[::-1])-1.), far[j,i]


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


def carry_down(color, valid, hidden=None, reach=12, inside=3):
    """Extend the lowest colour of each column of the sky card, over hidden bare sky as well."""
    rows, columns = np.arange(len(color))[:,None], np.arange(color.shape[1])[None,:]
    if hidden is None or not hidden.any():
        return color[np.maximum.accumulate(np.where(valid, rows, 0)), columns]
    # The marks come from a coarse grid. Start a little inside the hill, past its blended edge.
    hidden = hidden | ~valid & hidden.any(axis=0)
    for _ in range(inside):
        hidden[:-1] |= hidden[1:]
    source = np.maximum.accumulate(np.where(valid & ~hidden, rows, 0))
    filled = color[source, columns]
    # Mix the columns sideways. A lit window at the foot of the hill must not leave a streak.
    wide = np.pad(filled.astype(np.int64), ((0,0),(reach+1,reach),(0,0)), mode='edge').cumsum(axis=1)
    soft = (wide[:,2*reach+1:]-wide[:,:-2*reach-1])//(2*reach+1)
    filled[hidden] = soft[hidden]
    return filled


def shaded_ground_under(day, walls, resolution):
    """Painted ground that goes on below the streets of the city, in their shade.

    The houses hide most of it in the picture, and the last tab looks over them onto a black strip. Compare what
    lies at their upper edge or behind them with the ground a little further up in the same column.
    """
    color = np.asarray(day.convert('RGB')).astype(np.float32)
    light = color@np.array([.3,.59,.11], np.float32)
    height, width = light.shape
    rows, columns = np.arange(height)[:,None], np.arange(width)[None]
    edge, reach = round(.45*resolution), round(.35*resolution)
    below = np.pad(walls, ((1,edge),(0,0))).cumsum(axis=0)
    covered = below[edge:edge+height]-below[:height] > 0
    last = np.maximum.accumulate(np.where(covered, -1, rows), axis=0)
    first = np.maximum(last+1-reach, 0)
    size = np.maximum(last+1-first, 1)
    above = [(total[last+1,columns]-total[first,columns])/size
             for total in (np.pad(color[...,i], ((1,0),(0,0))).cumsum(axis=0, dtype=np.float64) for i in range(3))]
    # The sky is grey by day. A dark line of woods below it stays.
    ground = np.max(above, axis=0)-np.min(above, axis=0) > .13*np.max(above, axis=0)
    above = .3*above[0]+.59*above[1]+.11*above[2]
    dark = covered & (last >= 0) & (light < 100) & (light < .55*above) & (ground | walls)
    # No lone windows or trunks.
    return np.asarray(Image.fromarray(dark).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(9)))


def skyline_rows(captures, hidden, density, resolution):
    """First and last row of the sky card with detail that disappears at this density, or None."""
    busy = np.zeros(captures[0].height)
    for image in captures:
        # The lower rim of the card is ragged, and always behind the city.
        solid = np.asarray(image.getchannel('A').filter(ImageFilter.MinFilter(9))) > 250
        if hidden is not None:
            solid &= ~hidden
        color = image.convert('RGB')
        small = color.resize([round(n*density/resolution) for n in color.size], Image.Resampling.LANCZOS)
        soft = np.asarray(small.resize(color.size, Image.Resampling.BILINEAR)).astype(np.int16)
        lost = np.abs(soft-np.asarray(color)).max(axis=2) > 12
        # Several texels side by side. A lone one is grain in the capture.
        busy = np.maximum(busy, np.convolve((lost & solid).sum(axis=1), np.ones(5)/5, 'same'))
    rows = np.flatnonzero(busy >= 4)
    return (int(rows[0]), int(rows[-1])+1) if len(rows) else None


class Patch:
    def __init__(self, view, layer, box, mask=None, distance=None):
        self.layer = layer
        self.box = box
        self.mask = mask
        self.distance = distance
        self.crown = None
        self.cells = None
        self.repair = None
        self.hidden = None
        # Texels to either side that mix where the colour of the sky card is carried down.
        self.reach = 12
        self.unlit = None
        # The painting under this patch of water, to tell the shade under a jetty from the inside of a rock.
        self.painted = None
        self.clip = None
        self.fixed = False
        # Density of the finest patches of its kind, if this one needs less than they get.
        self.finest = None
        # Texels around the patch that repeat its edge.
        self.rim = 4
        self.resolution = view['resolution']
        # Maximum projected travel of a point at unit depth for this lens.
        self.travel = view['pivot'] * min(.10*view['focal'], 15.)
        self.left = self.top = self.width = self.height = 0
        site = view['site']
        family = layers.family(layer)
        self.density = DENSITY[family]
        self.sharpen = layer=='paving' and site in ('edinburgh','zagreb')
        self.park_tree = site in layers.PARKS and family=='leaves'

    def size(self, scale):
        # The skyline is a narrow strip in the middle of the picture. A full atlas takes the
        # space from the larger patches.
        pixels = self.density*(1. if self.fixed else scale)
        if self.finest:
            pixels = min(self.density, self.finest*scale)
        pixels /= self.resolution
        w,h = self.box[2]-self.box[0], self.box[3]-self.box[1]
        self.width = min(WIDTH-2*self.rim, max(8, round(pixels*w/2)*2))
        self.height = max(8, round(pixels*h/2)*2)
        return self.width+2*self.rim,self.height+2*self.rim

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
        self.cells = nx,ny
        self.crown = px,grid.ravel(),self.support(keep)

    def settle(self, ends, low=.58, high=1.5):
        """Bound how far the card folds or stretches when the camera turns.

        Where a tree stands far in front of the next one, the corners behind it come up towards it in steps, and
        those of the next cells as far as they have to.
        ends: gives the corners at their distances in the reference picture and in those from the ends of the orbit.
        """
        px,distance,tri = self.crown
        corner = tri.reshape(-1,3)

        def area(point):
            a,b,c = point[corner].transpose(1,0,2)
            return (b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])

        for _ in range(200):
            whole, *turned = map(area, ends(px,distance))
            share = np.array(turned)/whole
            steep = corner[(share.min(axis=0) < low) | (share.max(axis=0) > high)]
            if not len(steep):
                break
            near = distance.copy()
            np.minimum.at(near, steep, distance[steep].min(axis=1)[:,None])
            distance = distance-.3*(distance-near)
        self.crown = px,distance,tri

    def stand(self, leaf, nearest, ends=None):
        """Keep the leaves on the same side of every roof, wall and post as they are in the painting.

        The support takes the middle between two trees, and that can lie behind the house that one of them stands
        in front of. Its own limbs can also come out ahead of it. Move each corner between what the leaves around
        it hide and what hides them. Where one house does both, clear the leaves behind it.
        leaf: distance of the nearest leaf for each pixel of the box, 0 where there is none, nearest: gives what
        stands first at positions in the capture, see Sightlines.painting(), ends: see settle().
        """
        if self.crown is None:
            return
        px,distance,tri = self.crown
        x,y,u,v = self.box
        nx,ny = self.cells
        mask = np.array(self.mask)
        row,column = np.nonzero(mask)
        first = leaf[row,column]
        at = np.column_stack((column,row))+.5
        thing,wall,slope = nearest(at+[x,y])
        at *= [nx/(u-x),ny/(v-y)]
        cell = np.minimum(at.astype(int), [nx-1,ny-1])
        s,t = (at-cell).T
        corner = (cell[:,1]*(nx+1)+cell[:,0])[:,None]+[0,1,nx+1,nx+2]
        some = np.maximum(np.bincount(corner[first > 0].ravel(), minlength=len(distance)), 1)

        def shift(use, bound, side):
            """Bring the corners to the near (-1) or the far side (1) of what the chosen pixels show."""
            at = corner[use].ravel()
            to = np.repeat(bound[use]+.1*side, 4)
            wrong = np.bincount(at, side*(to-distance[at]) > 0, len(distance))
            limit = np.full(len(distance), -np.inf*side)
            (np.minimum if side < 0 else np.maximum).at(limit, at, to)
            # A few twigs do not move a crown, and no crown moves further than it is deep.
            way = side*(limit-distance)
            move = (way > 0) & ((wrong > np.maximum(40, .25*some)) & (way < 9.) |
                                (wrong > np.maximum(12, .03*some)) & (way < 2.5))
            return np.where(move, limit, distance)

        distance = shift((first > thing+slope+.02) & np.isfinite(thing), thing, 1)
        distance = shift((first > 0) & (first < thing+.02), thing, -1)
        self.crown = px,distance,tri
        if ends is not None:
            self.settle(ends)
            distance = self.crown[1]
        # On the two triangles of support().
        weight = np.column_stack((1-np.maximum(s,t), np.maximum(s-t,0), np.maximum(t-s,0), np.minimum(s,t)))
        card = (distance[corner]*weight).sum(axis=1)
        clear = (first > wall+slope+.02) & (card < wall+.25)
        if clear.any():
            mask[row[clear],column[clear]] = 0
            self.mask = Image.fromarray(mask)

    @staticmethod
    def support(keep):
        """Two triangles for each cell of the grid that holds a part of a crown."""
        ny,nx = keep.shape
        ids = np.arange((ny+1)*(nx+1)).reshape(ny+1,nx+1)[:-1,:-1][keep]
        return (ids[:,None]+np.array([0,nx+1,nx+2,0,nx+2,1])).ravel()

    def pieces(self, seen):
        """Cut a card along its cells, without the gaps between the trees and what is always behind houses.

        seen: positions of the leaves that come into view. Neighbouring pieces share the corners of their
        support, so no gap opens between them.
        """
        if self.crown is None:
            return [self]
        x,y,u,v = self.box
        nx,ny = self.cells
        size = np.array([(u-x)/nx,(v-y)/ny])
        # The leaves sway by a texel or two.
        leaves = np.asarray(self.mask.filter(ImageFilter.MaxFilter(9))) > 5
        leaves = np.maximum.reduceat(leaves, (np.arange(ny)*size[1]).astype(int), axis=0)
        leaves = np.maximum.reduceat(leaves, (np.arange(nx)*size[0]).astype(int), axis=1)
        view = np.zeros((ny+2,nx+2), bool)
        col,row = np.clip((seen-[x,y])//size, 0, [nx-1,ny-1]).astype(int).T
        view[row+1,col+1] = True
        view = np.any([view[j:j+ny,i:i+nx] for j in range(3) for i in range(3)], axis=0)
        keep = leaves & view
        # Some pixels beyond the cut keep the texture the same on both sides of it.
        rim = 3
        scale = .8*self.density/self.resolution
        found = []
        for a,b,c,d in sightlines.pieces(keep, size*scale, 8+2*rim*scale):
            part = np.zeros_like(keep)
            part[b:d,a:c] = keep[b:d,a:c]
            piece = copy.copy(self)
            left,top = np.floor([x+a*size[0],y+b*size[1]]).astype(int)-rim
            right,bottom = np.ceil([x+c*size[0],y+d*size[1]]).astype(int)+rim
            piece.box = max(x,int(left)),max(y,int(top)),min(u,int(right)),min(v,int(bottom))
            piece.mask = self.mask.crop((piece.box[0]-x,piece.box[1]-y,piece.box[2]-x,piece.box[3]-y))
            piece.crown = self.crown[0],self.crown[1],self.support(part)
            found.append(piece)
        return found

    def shaded(self, color):
        """Dark water that the painting shows as well, as in the gap under a deck. The black of a hull does not count."""
        painted = np.asarray(self.painted.resize((self.width,self.height), Image.Resampling.BOX))
        apart = np.abs(painted.astype(np.int16)-color).max(axis=2).astype(np.uint8)
        apart = np.asarray(Image.fromarray(apart).filter(ImageFilter.BoxBlur(2)))
        light = np.asarray(Image.fromarray(painted.max(axis=2)).filter(ImageFilter.MaxFilter(9)))
        return (apart < 14) & (light > 20)

    def shoreline(self, color, alpha):
        # Under the opaque banks Cycles can see the *inside* of a rock or
        # a bridge footing in a water reflection. Extend the adjacent water
        # beneath it so the camera can move away from that exact sightline.
        # Derive the mask in sunlight once, then share it with night and dusk.
        if not hasattr(self,'submerged'):
            visible = color.max(axis=2) > 16
            if self.painted is not None:
                visible |= self.shaded(color)
            visible = (visible & (alpha>200)).astype(np.uint8)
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

    def behind(self, size):
        """The bare sky that nearer things hide, from bake_models.behind(), at the size of this patch."""
        if self.hidden is None:
            return None
        if self.hidden.shape != (self.height,self.width):
            cells = Image.fromarray(self.hidden.astype(np.uint8)*255).resize(size, Image.Resampling.NEAREST)
            cells = cells.crop(self.box).resize((self.width,self.height), Image.Resampling.BOX)
            self.hidden = np.asarray(cells) > 127
        return self.hidden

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
        if self.unlit is not None:
            part.putalpha(ImageChops.darker(part.getchannel('A'), self.unlit.crop(self.box)))
        part = part.resize((self.width,self.height), Image.Resampling.LANCZOS)
        data = np.asarray(part)
        a = data[:,:,3]
        color = data[:,:,:3].copy()
        if self.layer == 'water':
            self.shoreline(color,a)
        if self.layer == 'sky' and self.clip is None:
            # The mountain backdrop meets the opaque ground. Extend the
            # lowest colour in each column into the overscan, never black.
            color = carry_down(color, a > 120, self.behind(image.size), self.reach)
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
                # A colour with hardly any coverage is only rounding noise.
                take = (a < 228) & (fill[:,:,3] > (0 if self.unlit is None else 24))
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
        y,x,h,w,n = self.top,self.left,self.height,self.width,self.rim
        atlas[y-n:y+h+n,x-n:x+w+n] = np.pad(color, ((n,n),(n,n),(0,0)), mode='edge')
        if self.mask or self.layer == 'paving':
            alpha[y:y+h,x:x+w] = a


# Local quay angle, origin x/d, far and near bank, stationary hull boxes.
RIVER_BANKS = {
    'gdansk': (35.739, 1.914, 5.762, -4.24, -34.46,
               ((-13.58,-6.81,4.25,1.43), (2.23,-31.18,9.2,1.65), (-15.4,-17.3,.96,2.4))),
    'lyon': (28.113, -.317, -.273, 0., -24.57,
             ((-9.46,-2.6,2.64,.95), (-5.24,-11.42,2.64,1.10),
              (22.37,-5.24,2.19,.91), (0.,-21.30,1.74,1.3))),
    'zaragoza': (-26.438, -2.278, 1.077, 0., -25.516,
                 ((17.62,-31.48,2.16,.99), (18.81,-29.71,3.39,1.40),
                  (32.40,-16.90,7.78,2.28), (30.60,-25.60,1.21,.64))),
}


# The two turbines on their skerries and the cutter of the wind scene.
WIND_MOORINGS = ((-3.487,13.71), (-12.37,27.91), (-9.46,7.4))


# Towers that stand in still water right in front of the viewer: their place x/d, and their outline as
# height above the water and half the width.
MIRRORS = {
    'enschede': (0., 0., ((0.,2.45),(4.2,2.45),(4.26,2.81),(4.6,1.92),(5.4,1.4),(5.8,1.25),(10.3,.05),(11.,.27))),
}


def mirror_travel(site, eye, c, s, x, depth, level):
    """Keep the image of a tower under it, while every boat and lily pad beside it stays with its own.

    The image runs from the foot towards the viewer. The last tab moves it to the right, so the water there
    needs more room to give way than on the left.
    """
    tx, td, outline = MIRRORS[site]
    high = eye[2]-level
    heights, halves = np.array(outline).T
    axis, foot = ((d-eye[1])*c+high*s for d in (td, td-halves[0]))
    share = depth/axis
    rise = high*(1/np.maximum(share,.01)-1)
    aside = x-eye[0]-(tx-eye[0])*share
    gap = np.abs(aside)-np.interp(rise, heights, halves)*share
    gap = np.clip(gap/np.where(aside > 0, 5.5, 1.1), 0, 1)
    end = np.clip(1-(rise-heights[-1])/1.2, 0, 1)
    return np.maximum(0, 1-depth/foot)*(1-gap*gap*(3-2*gap))*end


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
    sight = None  # What the cameras see of a city, set by look_around().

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
        self.card = None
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

    def look_around(self, face, is_quad, fixed):
        """Find out what the houses and the ground of a city hide from every camera."""
        solid = np.concatenate((face[fixed][:,:3], face[fixed & is_quad][:,[0,2,3]]))
        ground = [np.load(f)[:,:3].reshape(-1,3,3) for f in (self.source/'land.npy',) if f.is_file()]
        triangles = np.concatenate([solid,*ground]).astype(np.float32)
        self.sight = sightlines.Sightlines(self.view, triangles)
        self.houses = self.sight.painting(triangles, self.res)

    def seen_charts(self, face, is_quad, uv, origin, span, fixed):
        """Which faces come into view at all, and the window of each chart that does, in texels."""
        n = len(face)
        faces = np.concatenate((np.arange(n), np.flatnonzero(is_quad)))
        tri = np.concatenate((np.tile([0,1,2],(n,1)), np.tile([0,2,3],(int(is_quad.sum()),1))))
        faces, tri = faces[fixed[faces]], tri[fixed[faces]]
        low, high = sightlines.seen_boxes(self.sight, face[faces[:,None],tri].astype(np.float32),
                                          uv[faces[:,None],tri].astype(np.float32), faces, n)
        seen = ~fixed | (low[:,0] <= high[:,0])
        # The probes are four texels apart. Keep a little more than the distance to the next one.
        low = np.where(seen[:,None] & fixed[:,None], np.maximum(origin, np.floor(low)-6), origin)
        high = np.where(seen[:,None] & fixed[:,None], np.minimum(origin+span, np.ceil(high)+6), origin+span)
        whole = (high-low).prod(axis=1) > .87*span.prod(axis=1)
        low[whole], high[whole] = origin[whole], (origin+span)[whole]
        return seen, low.astype(int), high.astype(int)

    def structures(self):
        data = np.load(self.source/'charts.npz')
        self.mapped = mapped = data['mapped']
        self.start = start = int(data['start'])
        face, flags, uv = data['face'], data['flags'], data['uv']
        is_quad = data['is_quad']
        origins, spans = data['origins'], data['span']
        picked = data['samples'] if 'samples' in data else None
        self.moved = None
        if self.view['site'] in SKIES and not self.proof:
            fixed = flags[:,0] == 0
            ground = [np.load(f)[:,:3].reshape(-1,3,3) for name in ('land','paving','water')
                      if (f := self.source/(name+'.npy')).is_file()]
            push = sightlines.stacked(face, is_quad, self.view, fixed | (flags[:,0] == layers.GLAZING),
                                      np.concatenate(ground) if ground else face[:0,:3])
            print('Pushed back', int((push > 0).sum()), 'faces that rounding could bring forward', flush=True)
            away = face-self.eye
            face = self.eye+away*(1+push[:,None]/np.maximum(away@[0.,self.c,-self.s], .05))[...,None]
            self.look_around(face, is_quad, fixed)
            seen, low, high = self.seen_charts(face, is_quad, uv, origins, spans, fixed)
            print('Never in view', int((~seen).sum()), 'of', len(seen), 'faces', flush=True)
            if picked is not None:
                picked = picked[seen[~mapped]]
            face, flags, uv, is_quad, origins, spans, mapped, low, high = (
                a[seen] for a in (face, flags, uv, is_quad, origins, spans, mapped, low, high))
            self.mapped = mapped
            start = self.move_charts(low[mapped], high[mapped], origins[mapped], (origins+spans)[mapped])
        # Use the visible sample chosen by the unwrapping pass. Older
        # caches sampled every small face at the polygon centroid.
        if picked is not None:
            self.pixels = picked.T
        else:
            center = (uv[:,:3].sum(axis=1)+uv[:,3]*is_quad[:,None])/(3+is_quad[:,None])
            self.pixels = np.rint(center[~mapped]).astype(int).T
        self.rows = start
        count = self.pixels.shape[1]
        tile = np.arange(count) if self.proof or count < 1024 else detail_tiles(self.source, self.pixels)
        self.u, self.v = 2*(tile%(WIDTH//2)), start+2*(tile//(WIDTH//2))
        self.offset = start + math.ceil(count/(WIDTH//2))*2
        self.hidden = None
        if (self.source/'cover.npy').is_file() and mapped.any():
            cover = np.load(self.source/'cover.npy')[:self.start]
            # Nothing at all reaches the inside of a cornice or a chimney.
            black = np.ones(cover.shape, bool)
            for label in LIGHTS:
                if (self.source/('model_'+label+'.png')).is_file():
                    with Image.open(self.source/('model_'+label+'.png')) as image:
                        black &= np.asarray(image.convert('RGB'))[:self.start].max(axis=2) < 3
            self.hidden = uncover(cover, black, origins[mapped], spans[mapped])
            print('Covered texels', len(self.hidden[0]), 'of', int(spans[mapped].prod(axis=1).sum()), flush=True)
        uv[~mapped,:,0] = self.u[:,None]+1
        uv[~mapped,:,1] = self.v[:,None]+1
        origin, span = origins[mapped], spans[mapped]
        pad = surface_samples.inset(span,is_quad[mapped])[:,None,None]
        uv[mapped] = np.clip(uv[mapped],origin[:,None]+pad,origin[:,None]+span[:,None]-pad)
        glass = flags[:,0] == layers.GLAZING
        geometry = np.concatenate((face,flags[:,:,None],uv),axis=2)
        if self.moved is not None:
            geometry[mapped,:,4:] += self.moved[:,None]
        self.solid.append(corners(geometry[~glass],is_quad[~glass]))
        if glass.any():
            self.alpha.append(corners(geometry[glass],is_quad[glass]))

    def move_charts(self, low, high, origin, end):
        """Pack the visible window of every chart afresh. Returns the rows they take."""
        # The atlas is always higher than this.
        low, high, at, rows = sightlines.windows(low, high, origin, end, WIDTH, 2048)
        # The bake reaches two texels past each chart. A window goes on into the rest of it.
        self.moved = at-low
        w,h = (high-low+4).T
        count = w*h
        ids = np.repeat(np.arange(len(count)), count)
        n = np.arange(count.sum())-np.repeat(np.cumsum(count)-count, count)
        y,x = np.divmod(n, w[ids])
        x,y = x-2, y-2
        self.copy = ((low[ids,1]+y)*WIDTH+low[ids,0]+x, (at[ids,1]+y)*WIDTH+at[ids,0]+x)
        print('Charts take', rows, 'rows instead of', self.start, flush=True)
        return (rows+7)&~7

    def seen_blocks(self, name, mesh=None):
        """Half-metre blocks of the capture where the ground or the water comes into view."""
        mesh = np.load(self.source/(name+'.npy')) if mesh is None else mesh
        return sightlines.visible_blocks(self.sight, mesh[:,:3].reshape(-1,3,3), self.point,
                                         round(2*self.center[0]), self.res//2)

    def seen_ground(self):
        """Give each part of the ground the texels that its detail needs, and next to none behind the houses."""
        block, side = self.res//2, round(2*self.center[0])
        captures = [Image.open(self.source/f'land_{label}.png') for label in ('evening','day','night')]
        want = sightlines.needed(captures, self.seen_blocks('land'), block, self.res, (12,20,30), DENSITY['land'])
        for image in captures:
            image.close()
        patches = []
        for clip, density in sightlines.tiles(want, block, side, self.res):
            x,y,u,v = clip
            patch = Patch(self.view,'land',(max(x-4,0),max(y-4,0),min(u+4,side),min(v+4,side)))
            # Let the pieces overlap by a pixel. Rounded positions must not open a crack between them.
            patch.clip = max(x-1,0),max(y-1,0),min(u+1,side),min(v+1,side)
            patch.density, patch.finest, patch.sharpen = density, DENSITY['land'], False
            patches.append(patch)
        print('Ground in', len(patches), 'parts, %.0f%% of it comes into view' % (
            100*(want > 0).sum()/max(1,self.held('land',block).sum())), flush=True)
        return patches

    def held(self, name, block):
        """Blocks of the capture that hold anything of this layer."""
        with Image.open(self.source/(name+'_day.png')) as image:
            a = np.asarray(image.getchannel('A')) > 0
        n = -(-a.shape[0]//block)
        cells = np.zeros((n*block,n*block),bool)
        cells[:a.shape[0],:a.shape[1]] = a
        return cells.reshape(n,block,n,block).any(axis=(1,3))

    def seen_box(self, name, box, mesh=None):
        """The part of a capture's box that comes into view, or None."""
        rows, columns = np.nonzero(self.seen_blocks(name, mesh))
        if not len(rows):
            return None
        block = self.res//2
        x,y,u,v = box
        rect = (max(x,columns.min()*block), max(y,rows.min()*block),
                min(u,(columns.max()+1)*block), min(v,(rows.max()+1)*block))
        return rect if rect[0] < rect[2] and rect[1] < rect[3] else None

    def water_regions(self, box):
        """One patch for the water in view, as its waves run on across it, and small ones for the rest."""
        mesh = np.load(self.source/'water.npy')
        self.water(mesh)
        # The size and the reach of the waves in ModelShaders.kt follow the texels. A sharper atlas must not
        # turn them into ripples.
        calm = Patch(self.view,'water',box)
        calm.density, calm.fixed = .7*calm.density, True
        calm.painted = self.painted(box)
        # Water that carries its reflections along moves across the edge of a crop. The image of a tower stays inside.
        moves = (mesh[:,3] != layers.REFLECTION).any() and self.view['site'] not in MIRRORS
        inner = None if moves else self.seen_box('water', box, mesh)
        if inner is None:
            return [calm]
        x,y,u,v = (int(n) for n in box)
        a,b,c,d = (int(n) for n in inner)
        patches = []
        for clip in ((a,b,c,d), (x,y,u,b), (x,d,u,v), (x,b,a,d), (c,b,u,d)):
            if clip[2]-clip[0] < 1 or clip[3]-clip[1] < 1:
                continue
            patch = Patch(self.view,'water',(max(clip[0]-4,x),max(clip[1]-4,y),min(clip[2]+4,u),min(clip[3]+4,v)))
            patch.clip = clip
            patch.density, patch.fixed = 5 if patches else calm.density, True
            patch.painted = self.painted(patch.box)
            patches.append(patch)
        return patches

    def painted(self, box):
        """The evening painting of a city under a box of the captures, at their scale, or None. White beside the picture."""
        site = self.view['site']
        path = ROOT/'build/mobile'/site/'hill_evening.png'
        if site not in SKIES or self.proof or not path.is_file():
            return None
        with Image.open(path) as image:
            scale = image.width/match_painting.SPAN/self.res
            x,y = ((box[i]-self.center[i])*scale+image.size[i]/2 for i in (0,1))
            return image.convert('RGB').transform((box[2]-box[0],box[3]-box[1]), Image.Transform.AFFINE,
                                                  (scale,0,x,0,scale,y), Image.Resampling.BILINEAR, fillcolor=(255,255,255))

    def ground_regions(self, box):
        """Share the capture across the real ground, split at the same camera planes."""
        if self.sight:
            return self.seen_ground()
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

    def front_leaves(self, name):
        """Distance to the nearest leaf for each pixel of a capture, 0 where there is none."""
        file = self.source/(name+'_depth.npz')
        if not file.is_file():
            raise ValueError(f"The passes of {self.view['site']} lack {file.name}, add it with bake_models.py --only depth")
        leaf = np.load(file)['arr_0'].astype(np.float32)*.01
        # The soft rim of a leaf belongs to it as well.
        for _ in range(2):
            wide = np.pad(np.where(leaf > 0, leaf, np.inf), 1, constant_values=np.inf)
            rows,columns = leaf.shape
            around = np.min([wide[a:a+rows,b:b+columns] for a in range(3) for b in range(3)], axis=0)
            leaf = np.where((leaf == 0) & np.isfinite(around), around, leaf)
        return leaf

    def first_house(self, pos):
        """What stands first at positions in the capture, see Sightlines.painting()."""
        across,down = (pos-self.center+self.sight.half*self.res).T.astype(int)
        rows,columns = self.houses[0].shape
        inside = (across >= 0) & (down >= 0) & (across < columns) & (down < rows)
        found = np.full((3,len(pos)), np.inf)
        found[2] = 0
        found[:,inside] = [values[down[inside],across[inside]] for values in self.houses]
        return found

    def indoors(self, leaf, y, x):
        """Whether a wall hides the leaves at these rows and columns of a capture. leaf: see front_leaves()."""
        first = leaf[y,x]
        wall,slope = self.first_house(np.column_stack((x,y))+.5)[1:]
        return (first == 0) | (first > wall+slope+.02)

    def both_ends(self, pos, distance):
        """Positions of a capture, at these distances, in the pictures from the ends of the orbit."""
        return self.sight.ends(self.plane(pos, distance))

    def seen_crown(self, seen, rect):
        """The part of a tree or a row of trees that is not always behind houses."""
        margin = .4*self.res
        x,y,u,v = rect
        (a,b),(c,d) = seen.min(axis=0)-margin, seen.max(axis=0)+margin
        crop = max(x,int(a)), max(y,int(b)), min(u,math.ceil(c)), min(v,math.ceil(d))
        # A few hidden twigs are not worth an edge.
        return crop if (crop[2]-crop[0])*(crop[3]-crop[1]) < .88*(u-x)*(v-y) else rect

    def sky_regions(self, box):
        """Keep the painted skyline as sharp as its capture, and the soft sky around it coarser."""
        hidden = None
        if (self.source/'hidden.npy').is_file():
            marks = np.load(self.source/'hidden.npy').astype(np.uint8)*255
            size = tuple((2*self.center).astype(int))
            hidden = np.asarray(Image.fromarray(marks).resize(size, Image.Resampling.NEAREST)) > 127
        captures = [Image.open(self.source/f'sky_{label}.png') for label in ('evening','day','night')]
        walls = np.zeros(captures[1].size[::-1], bool)
        top,left = np.rint(self.center[::-1]-np.array(self.houses[1].shape)/2).astype(int)
        walls[top:top+len(self.houses[1]),left:left+len(self.houses[1][0])] = np.isfinite(self.houses[1])
        dark = shaded_ground_under(captures[1], walls, self.res)
        if dark.any():
            hidden = dark if hidden is None else hidden | dark
            print('Painted ground in the shade of the city: %.1f square metres' % (dark.sum()/self.res**2), flush=True)
        sky, skyline, ends, half = SKYLINE
        rows = skyline_rows(captures, hidden, sky, self.res)
        for image in captures:
            image.close()
        if rows is None:
            return []
        x,y,u,v = box
        first, last = rows[0]-round(.45*self.res), rows[1]+round(.3*self.res)
        # Leave no narrow leftovers above or below.
        first = y if first-y < 2*self.res else first
        last = v if v-last < 1.5*self.res else last
        # High mountains fill much of the sky. Let them have what the single patch had.
        area = 27**2*(v-y) - sky**2*(v-y-last+first)
        density = min(skyline, max(ends, math.sqrt(area/(last-first)/1.05)))
        middle = [round(self.center[0]+i*half*self.res) for i in (-1,1)]
        columns = [x, *(c for c in middle if x < c < u), u]
        lines = [r for r in (y,first,last,v) if y <= r <= v]
        self.card = box, hidden, columns, sorted(set(lines))
        patches = []
        for top,bottom in zip(self.card[3],self.card[3][1:]):
            band = top == first
            edges = columns if band else (x,u)
            for left,right in zip(edges,edges[1:]):
                rect = max(left-4,x),max(top-4,y),min(right+4,u),min(bottom+4,v)
                patch = Patch(self.view,'sky',rect)
                patch.clip = left,top,right,bottom
                patch.density = sky if not band else density if left >= middle[0] and right <= middle[1] else ends
                patch.fixed = band
                patches.append(patch)
        print('Skyline from %.1f to %.1f m at %.0f px/m' % (
            *((self.center[1]-r)/self.res for r in (first,last)), density), flush=True)
        return patches

    def shaded(self, marks):
        """The marks of a painted sea that runs on below the modelled water, if it lies in the dark there."""
        rows, columns = marks.shape
        with Image.open(self.source/'sky_day.png') as image:
            light = np.asarray(image.convert('L').resize((columns,rows), Image.Resampling.BOX)).astype(float)
        first = marks.argmax(axis=0)
        i = np.flatnonzero(marks.any(axis=0) & (first > 5) & (first < rows-8))
        if not len(i):
            return None
        above, below = (np.mean([light[first[i]+k,i] for k in steps], axis=0) for steps in ((-4,-3,-2), (2,3,4,5)))
        dark = float(np.median(below/np.maximum(above,1)))
        print('Painted distance under the water: %.2f as bright as above it' % dark, flush=True)
        return marks if dark < .8 else None

    def unlit(self, name):
        """Where to keep the ground of a capture. No light reaches it under rocks, and another camera sees a little there."""
        with Image.open(self.source/(name+'_day.png')) as image:
            data = np.asarray(image)
        black = Image.fromarray((data[:,:,3] > 245) & (data[:,:,:3].max(axis=2) < 5))
        black = np.asarray(black.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)))
        if not black.any():
            return None
        print('Unlit ground: %.2f square metres' % (black.sum()/self.res**2), flush=True)
        return Image.fromarray(np.where(black,0,255).astype(np.uint8))

    def veil(self, name, image):
        """A capture, or its opacity alone, with the opacity that VEILS asks for."""
        weight = VEILS.get(self.view['site']) if name == 'steam' else None
        if weight is None:
            return image
        share = np.arange(256)/255
        table = np.rint(weight*share/(1+(weight-1)*share)*255).astype(int).tolist()
        if image.mode == 'L':
            return image.point(table)
        image = image.copy()
        image.putalpha(image.getchannel('A').point(table))
        return image

    def sky_card(self, image):
        """The sky capture with the foot of its hills carried down and its two sides repeated."""
        (x,y,u,v), hidden = self.card[:2]
        data = np.asarray(image.crop((x,y,u,v)))
        color = carry_down(data[:,:,:3].copy(), data[:,:,3] > 120, None if hidden is None else hidden[y:v,x:u],
                           reach=20, inside=5)
        side = round((u-x)*.074)
        color = np.pad(color[:,side:-side], ((0,0),(side,side),(0,0)), mode='reflect')
        filled = Image.new('RGBA', image.size)
        filled.paste(Image.fromarray(color), (x,y))
        return filled

    def regions(self):
        canopy = None
        ground = []
        for name in self.view['layers']:
            with Image.open(self.source/(name+'_evening.png')) as image:
                matte = self.veil(name, image.getchannel('A'))
            plants = layers.family(name) in ('leaves', 'flowers')
            leaves = self.front_leaves(name) if plants and self.sight else None
            if plants and not self.proof:
                with Image.open(self.source/(name+'_day.png')) as image:
                    matte = clean_canopy(matte, image, None if leaves is None else partial(self.indoors, leaves))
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
                    if not self.sight:
                        unlit = self.unlit(name)
                        for patch in ground:
                            patch.unlit = unlit
                elif name == 'sky' and self.sight and (bands := self.sky_regions(box)):
                    self.patches.extend(bands)
                elif name == 'water' and self.sight:
                    self.patches.extend(self.water_regions(box))
                elif name == 'paving' and self.sight:
                    seen = self.seen_box(name, box)
                    if seen:
                        self.patches.append(Patch(self.view,name,seen))
                else:
                    self.patches.append(Patch(self.view,name,box))
                    if name == 'sky' and (self.source/'hidden.npy').is_file():
                        marks = np.load(self.source/'hidden.npy')
                        self.patches[-1].hidden = marks if self.sight else self.shaded(marks)
                        if not self.sight:
                            # The reflection of a lighthouse must not leave a pale block on the open sea.
                            self.patches[-1].reach = 90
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
                if plants and self.sight:
                    spot, far = nearest_leaves(leaves[y:v,x:u]*(np.asarray(mask) > 0), 4)
                    spot += [x,y]
                    seen = spot[self.sight.seen(self.plane(spot, far))]
                    if not len(seen):
                        continue
                    crop = self.seen_crown(seen, rect)
                    if crop != rect:
                        mask = mask.crop((crop[0]-x,crop[1]-y,crop[2]-x,crop[3]-y))
                        rect = x,y,u,v = crop
                        idx = idx[(pos[idx,0]>=x)&(pos[idx,0]<u)&(pos[idx,1]>=y)&(pos[idx,1]<v)]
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
                    if self.sight:
                        patch.stand(leaves[y:v,x:u], self.first_house, self.both_ends)
                self.patches.extend(patch.pieces(seen) if plants and self.sight else [patch])
        if ground and canopy is not None:
            with Image.open(self.source/'land_day.png') as image:
                for patch in ground:
                    x,y,u,v = patch.box
                    patch.repair = shaded_ground(image.crop(patch.box),canopy[y:v,x:u])

    def arrange_tight(self):
        """Find the highest density at which the many pieces of a city fit into the atlas."""
        for patch in self.patches:
            # Moving water reaches further beyond its edge.
            patch.rim = 4 if patch.layer == 'water' else 2
            # No capture holds more than this.
            patch.density = min(patch.density, patch.resolution)
        base = (self.offset+7)&~7
        # What has no mask comes first, so that the shared mask can start below it.
        masked = np.array([patch.mask is not None or patch.layer == 'paving' for patch in self.patches])
        found = None

        def attempt(scale):
            sizes = np.array([patch.size(scale) for patch in self.patches])
            if sizes.prod(axis=1).sum() > WIDTH*(MAX_HEIGHT-base):
                return None
            for key in (sizes[:,1], sizes.max(axis=1), sizes.prod(axis=1)):
                for order in (np.lexsort((-key,masked)), np.argsort(-key,kind='stable')):
                    for rule in (0,1):
                        at = sightlines.fit(sizes, WIDTH, MAX_HEIGHT-base, order, rule)
                        if at is not None:
                            return scale, at, int((at+sizes)[:,1].max())
            return None

        low, high = .3, 1.
        found = attempt(high)
        while found is None or high-low > .006:
            if found is not None and found[0] >= high:
                break
            middle = (low+high)/2
            trial = attempt(middle)
            if trial:
                found, low = trial, middle
            else:
                high = middle
            if found is None and high < .31:
                raise ValueError(f"{self.view['site']} does not fit into {MAX_HEIGHT} atlas rows")
        scale, at, height = found
        for patch,(x,y) in zip(self.patches,at):
            patch.size(scale)
            patch.left,patch.top = int(x)+patch.rim,int(y)+base+patch.rim
        self.height = (base+height+15)&~15
        used = sum((p.width+2*p.rim)*(p.height+2*p.rim) for p in self.patches)
        self.alpha_top = min((p.top-p.rim for p,m in zip(self.patches,masked) if m),default=self.height)
        print('Charts:',self.offset,'total height',self.height,'sample scale',round(scale,3),
              'filled %.0f%%' % (100*used/(WIDTH*max(1,height))),
              collections.Counter(p.layer for p in self.patches),flush=True)

    def arrange(self):
        if self.sight:
            return self.arrange_tight()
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
        if site in ('hydro', 'beacon', 'nuclear', 'polder', 'wave', 'hydrogen', 'vienna', 'stockholm', 'tampere'):
            # Most of the channel is beside a stone bank, the wall of
            # the dam or a mooring. Pin the reflections and contact
            # shadows to their actual position on the water. Stockholm
            # has boats at every distance from the quay, Tampere foam
            # below its dams.
            travel = np.zeros_like(depth)
        elif site == 'gas':
            travel = 1-depth/self.horizon
        elif site == 'oil':
            # Only the long streak from the platform follows the camera.
            # Let it die out toward the shore. The launch, its wake and
            # the buoy each have their own contact with the water.
            fade = np.clip((d+40.)/18.,0.,1.)
            travel *= fade*fade*(3.-2.*fade)
            launch, buoy = layers.oil_water_marks(self.wide)
            for (cx,cd),width,breadth in ((launch,3.5,2.2),(buoy,1.3,1.3)):
                side = (np.abs(x-cx)-width)/4.
                along = (np.abs(d-cd)-breadth)/5.
                near = np.clip(np.maximum(side,along),0.,1.)
                travel *= near*near*(3.-2.*near)
        elif site == 'coal':
            # The reflections start at the timber fenders along the quayside.
            travel = (-d-5.073)/(-self.eye[1]-5.073)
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
        elif site == 'offshore':
            # Every piling and its striped reflection share a vertical
            # plane. Keep the full waterline still, including triangles
            # crossing behind the base. The sun moves separately. Lights
            # of the painted coast and ships end at the painted horizon.
            travel = np.clip(1-depth/self.horizon,0.,.51)
            u = self.focal*(x-self.eye[0])/np.maximum(.1,depth)
            hubs = np.loadtxt(art('offshore')/'wide/turbines.csv',delimiter=',')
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
        elif site == 'wind':
            # The lighthouse, the boathouses and the wooded islands mirror
            # at the far side of the channel, the two turbines on their
            # skerries and the cutter in front of it.
            def plane(at):
                return (at-self.eye[1])*self.c + (self.eye[2]+1.65)*self.s
            travel = 1-depth/plane(32.6)
            for hx,hd in WIND_MOORINGS:
                near = plane(hd)
                side = np.abs(x-self.eye[0]-(hx-self.eye[0])*depth/near)
                travel = np.minimum(travel,np.maximum(0.,1-depth/near)
                                    +.07*np.maximum(0.,side-1.5)
                                    +.05*np.maximum(0.,depth-near))
            # The surface ends just outside the landscape frame. Its rim must
            # not follow the eye into the picture on the last tab.
            rim = x-x[depth<pivot].min()
            travel = np.minimum(travel,1-depth/pivot+.05*np.maximum(0.,rim-.5))
        elif site in RIVER_BANKS or site == 'valencia':
            travel = bank_travel(site, self.eye, x, d)
        elif site in MIRRORS:
            travel = mirror_travel(site, self.eye, self.c, self.s, x, depth, float(np.median(z)))
        elif site in SKIES and site != 'lisbon':
            # Dense city quays, canals and pools have several nearby
            # reflection planes. Keep contact at every hull and pier.
            # The distant Tagus uses the shared horizon approximation above.
            travel = np.zeros_like(depth)
        mesh[:,3] = layers.REFLECTION + np.rint(255*np.clip(travel,0,.94))

    def sky_cells(self, patch):
        """The part of the sky card that one patch covers, out into the guard bands.

        All patches share the corners of one grid, so that no gap opens between them.
        """
        x,y,u,v = patch.clip
        box, _, columns, lines = self.card
        # Texture borders have gutters. Past the capture its outermost colours go on.
        far = self.center+np.array([[-38,-34],[38,36]])*self.res
        a = [c for c in columns if x <= c <= u]
        b = [r for r in lines if y <= r <= v]
        a = [far[0,0]]*(x == box[0]) + a + [far[1,0]]*(u == box[2])
        b = [far[0,1]]*(y == box[1]) + b + [far[1,1]]*(v == box[3])
        for left,right in zip(a,a[1:]):
            for top,bottom in zip(b,b[1:]):
                px = np.array([[left,top],[left,bottom],[right,bottom],[right,top]], float)
                at = np.clip(px,[x,y],[u,v])
                pos = self.plane(px,self.horizon)
                self.solid.append(corners(np.column_stack((pos,np.full(4,layers.SKY),*patch.uv(at)))))

    def attach(self, patch):
        layer = patch.layer
        if layer == 'sky' and patch.clip is not None:
            self.sky_cells(patch)
        elif layer == 'sky' or layers.family(layer) in CARDS:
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
                # The rising billows need the outlet of a power station. Over a city the smoke sways a little.
                tag = layers.STEAM if layer=='steam' and self.view['site'] not in SKIES else layers.FOLIAGE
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
                if np.ptp(offset) < .17 and self.view['site'] not in TWO_LEVELS:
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
            # Only the part at the right edge of the capture goes on past it.
            apron = apron and (patch.clip is None or patch.clip[2] >= 2*self.center[0])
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
        total = first
        if self.alpha:
            # Zagreb uses the paving shader on a pitched tile roof.
            alpha = draw_order(np.concatenate(self.alpha), False,
                               ground_paving=self.view['site'] != 'zagreb')
            total = np.concatenate((first, alpha))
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
        # The corners as the app reads them.
        return xyz*(size/65535)+lower, uv*np.array([WIDTH,self.height])/65535, tags, solid

    def atlas(self,label):
        with Image.open(self.source/('model_'+label+'.png')) as image:
            model = np.asarray(image.convert('RGB'))
        if model.max() < 16:
            raise ValueError('Empty Cycles surface bake: '+str(self.source)+' '+label)
        atlas = np.zeros((self.height,WIDTH,3),np.uint8)
        alpha = np.zeros((self.height,WIDTH),np.uint8)
        city = SITES[self.view['site']].get('collection') == 'Cities'
        charts = model[:self.start]
        if self.hidden:
            charts = charts.copy()
            charts.reshape(-1,3)[self.hidden[0]] = charts.reshape(-1,3)[self.hidden[1]]
        charts = soften_noise(charts,label,city=city)
        if self.moved is None:
            atlas[:self.start] = charts
        else:
            atlas.reshape(-1,3)[self.copy[1]] = charts.reshape(-1,3)[self.copy[0]]
        pixels = detail_colors(model, *self.pixels)
        for dx in range(2):
            for dy in range(2):
                atlas[self.v+dy,self.u+dx] = pixels
        for name in self.view['layers']:
            with Image.open(self.source/(name+'_'+label+'.png')) as img:
                source = self.sky_card(img) if name == 'sky' and self.card else self.veil(name, img)
                for patch in self.patches:
                    if patch.layer == name:
                        patch.paste(atlas,alpha,source)
        if (self.view['site']=='offshore' and label!='night' or
                self.view['site']=='oil' and label not in ('night','day')):
            from offshore_surface import pack_sun
            with (Image.open(self.source/('sun_'+label+'.png')) as sun,
                  Image.open(self.source/('flat_'+label+'.png')) as flat):
                pack_sun(sun,flat,atlas,self.view['extent'])
        if label == 'evening':
            self.coverage = alpha[self.alpha_top:]
        return atlas

    def save(self, label, atlas, match=None):
        if match:
            atlas = match(atlas, match_painting.picture_of(self.view['site'], label))
        city = SITES[self.view['site']].get('collection') == 'Cities'
        dest = self.target/(label+'.avif')
        # Keep the full atlas dimensions at every exposure. Give the
        # two brightest bakes extra precision for fine sunlit detail.
        if city:
            quality = 64 if label in ('day','evening') else 60
        else:
            quality = 61 if label in ('day','evening') else 57
        Image.fromarray(atlas).save(dest,quality=quality,speed=7 if self.proof else 2,
                                    max_threads=4,subsampling='4:2:0')
        print(dest.name,dest.stat().st_size,'bytes',flush=True)

    def encode(self):
        self.structures()
        self.regions()
        self.arrange()
        atlas = self.atlas('evening')
        corners = self.mesh()
        site, match = self.view['site'], None
        if site in SKIES and not self.proof and (ROOT/'build/mobile'/site/'hill_day.png').is_file():
            day = self.atlas('day')
            match = match_painting.Match(*corners, self.coverage, self.view, day, match_painting.picture_of(site, 'day'), sky=True)
            print('Matching', sum(len(part['used']) for part in match.parts), 'texels to the painting', flush=True)
        with ThreadPoolExecutor(2) as pool:
            jobs = [pool.submit(self.save, 'evening', atlas, match)]
            for label in () if self.proof else LIGHTS[1:]:
                jobs.append(pool.submit(self.save, label, day if match and label == 'day' else self.atlas(label), match))
            for job in jobs:
                job.result()


def check_source(site, wide, work, proof, destination=ROOT):
    """Prevent a stale atlas or a quick preview from replacing a production set."""
    view = json.loads((work/'view.json').read_text())
    expected = layers.PROOF_RESOLUTION if proof else layers.FULL_RESOLUTION
    if view['site'] != site or view['resolution'] != expected:
        raise ValueError(f'Unexpected bake for {site} at {work}. Run --bake again.')
    model = [view['focal'], *view['eye'], view['cosine'], view['sine']]
    baked = ROOT/'build/mobile'/('' if site == 'alpine' else site)
    packaged = art(site, destination)
    # The same live model serves both reference cameras for most scenes.
    for variant in ([wide] if site in layers.TWO_SETS else [False, True]):
        relative = Path('wide' if variant else '')/'villa.mesh'
        # A proof can precede publishing either of the new camera grids.
        path = (baked if proof or not (packaged/relative).exists() else packaged)/relative
        with path.open('rb') as stream:
            header = struct.unpack('<4sHH8f', stream.read(40))
        if header[0] != b'FLX4' or not np.allclose(header[5:], model, atol=1e-4, rtol=0):
            raise ValueError(f'{path} and {work} have different cameras. Rebuild both renderers.')


def passes_fit(site, work):
    """Passes of foliage only serve again while the trees are split into the same rows, with their distances."""
    if not any(work.glob('land_day*.png')) or not (work/'view.json').is_file():
        return False
    view = json.loads((work/'view.json').read_text())
    plants = [name for name in view['layers'] if layers.family(name) in ('leaves','flowers')]
    return view.get('rows') == list(layers.TREE_ROWS.get(site, ())) and (
        site not in SKIES or all((work/(name+'_depth.npz')).is_file() for name in plants))


def build(site, wide, args):
    use_wide = site in layers.WIDE_SET or wide
    base = art(site, args.destination)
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
        kept = args.surfaces and passes_fit(site, work)
        from render_pipeline import headroom, light_city
        if (args.overlap or args.stagger) and not kept and city and not args.proof and headroom():
            light_city(command, ROOT, stagger=args.stagger)
        else:
            for part in ('surfaces',) if kept else ('environment', 'surfaces'):
                subprocess.run(command+['--only',part],cwd=ROOT,check=True)
        render_finished()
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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--overlap', action='store_true', help='Prepare city surfaces during environment lighting on Windows')
    mode.add_argument('--stagger', action='store_true', help='Also allow overlapping GPU passes with sufficient headroom')
    parser.add_argument('--proof',action='store_true',help='Evening only, keep the test model off the APK')
    parser.add_argument('--surfaces',action='store_true',
                        help='With --bake: light the architecture again and keep the passes of ground and foliage, '
                             'unless the rows of trees have changed')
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
    for site in [entry['id'] for entry in catalog(unfinished=False)] if 'all' in args.sites else args.sites:
        if args.camera != 'wide' or site not in layers.TWO_SETS:
            build(site,False,args)
        if args.camera != 'portrait' and site in layers.TWO_SETS:
            build(site,True,args)
