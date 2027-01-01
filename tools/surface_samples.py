"""Preserve texture registration and recover the colour of thin reveals.

A window surround can be visible all the way around a pane, yet its centre
lies entirely behind the glass. Use the exposed rim in the matching Cycles
renders to identify a better sample in the model's own five-light palette.
The model keeps its own shading. Nothing is projected onto moving objects
and the AVIF atlases do not need another encode.
"""
from io import BytesIO
from functools import partial
import struct
import zlib

import numpy as np
from PIL import Image, ImageFilter

import model_layers as layers
from model_streams import HEADER, decoded, encode


LIGHTS = ('day', 'evening', 'night', 'dawn', 'dusk')


def inset(span, quad):
    """Keep the original texel spacing over a façade or roof.

    Cycles already extends each chart two pixels past its boundary.
    Insetting every edge half a texel shifts the baked shadows away
    from their frames. Keep a little more guard on thin or acute faces.
    """
    return np.where(quad & (span.min(axis=1)>=4),.094,.25)


def align_charts(vertices, faces, w, h):
    """Undo the old half-texel inset on existing independent UV charts."""
    uv = vertices[3:5].T
    faces = faces[(vertices[5,faces]==0).all(axis=1)]
    faces = faces[(np.ptp(uv[faces],axis=1)>0).all(axis=1)]
    if not len(faces):
        return 0
    # Each chart has three unique vertices, or four sharing one diagonal.
    # The two halves can be on opposite sides of the portrait index cut.
    ids, corners = np.unique(faces.ravel(), return_inverse=True)
    group = np.arange(len(ids))
    for _ in range(2):
        first = group[corners].reshape(-1,3).min(axis=1)
        np.minimum.at(group,corners,np.repeat(first,3))
    _, group, counts = np.unique(group,return_inverse=True,return_counts=True)
    scale = np.array([w,h])/65535.
    coords = uv[ids]*scale
    lo = np.full((len(counts),2), np.inf)
    hi = np.full_like(lo,-np.inf)
    np.minimum.at(lo,group,coords)
    np.maximum.at(hi,group,coords)
    # Only complete charts from the old packer have all four limits
    # at half-integers. Allow exactly the error of 16-bit quantisation.
    lower, upper = np.floor(lo),np.ceil(hi)
    error = np.maximum(abs(lo-lower-.5),abs(hi-upper+.5))
    use = ((counts>=3) & (counts<=4) & (error<=scale*.501).all(axis=1)
           & ((upper-lower)>=3).all(axis=1))
    pad = inset(upper-lower,counts==4)[:,None]
    target = np.where(coords==lo[group],(lower+pad)[group],
                      np.where(coords==hi[group],(upper-pad)[group],coords))
    selected = use[group]
    uv[ids[selected]] = np.rint(target[selected]/scale).astype('<u2')
    return int(use.sum())


def intervals(start, end):
    """Indices and pixel centres for half-open scanline intervals."""
    count = end-start
    ids = np.repeat(np.arange(len(count)), count)
    offset = np.cumsum(count)-end
    return ids, np.arange(len(ids)) - offset[ids]


def raster(points, faces, width, height, rows_each=8192):
    """Interpolate depth or other attributes at the covered pixel centres."""
    tri = points[faces]
    tri = np.take_along_axis(tri, tri[:,:,1].argsort(axis=1)[:,:,None], axis=1)
    y = np.clip(np.ceil(tri[:,:,1]-.5), 0, height).astype(int)
    rows, lines = intervals(y[:,0], y[:,2])
    for start in range(0, len(rows), rows_each):
        i, v = rows[start:start+rows_each], lines[start:start+rows_each]
        side = (v >= y[i,1]).astype(int)

        def edge(a, b):
            p, q = tri[i,a], tri[i,b]
            fraction = (v+.5-p[:,1])/(q[:,1]-p[:,1])
            return p+(q-p)*fraction[:,None]

        a, b = edge(0, 2), edge(side, side+1)
        x = np.clip(np.ceil(np.stack((a[:,0], b[:,0]))-.5), 0, width).astype(int)
        j, u = intervals(x.min(axis=0), x.max(axis=0))
        frac = (u+.5-a[j,0])/(b[j,0]-a[j,0])
        values = a[j,2:] + frac[:,None]*(b[j,2:]-a[j,2:])
        yield i[j], v[j]*width+u, values[:,0] if values.shape[1]==1 else values


def exposed(points, faces, tiles, dark, width, height, leaves):
    """Find visible samples on the quantised model, marking foliage separately."""
    depth = np.zeros(width*height)
    for _, pixel, inverse in raster(points, faces[~leaves], width, height):
        np.maximum.at(depth, pixel, inverse)
    canopy = np.zeros(width*height, bool)
    for _, pixel, inverse in raster(points, faces[leaves], width, height):
        canopy[pixel[inverse > depth[pixel]]] = True
    region = dark[tiles]
    samples, coords = [], []
    subset = tiles[region]
    for i, pixel, inverse in raster(points, faces[region], width, height):
        seen = inverse >= depth[pixel]
        samples.append(subset[i[seen]])
        coords.append(pixel[seen])
    if not samples:
        return np.empty(0,int), np.empty(0,int), np.empty(0,bool)
    pixel = np.concatenate(coords)
    return np.concatenate(samples), pixel, canopy[pixel]


def preserves_shade(ids, colors, palette, samples, replacements):
    """Veto a bright rim if its sunlit end misrepresents a long, shaded surface."""
    lookup = np.arange(len(palette))
    lookup[samples] = replacements
    before = abs(colors-palette[ids,0]).mean(axis=1)
    after = abs(colors-palette[lookup[ids],0]).mean(axis=1)
    # Include the pixels under leaf cards, which may be revealed during
    # motion. Allow small differences at leaf edges, up to the equivalent
    # of 64 pixels changing by a quarter of the brightness range.
    loss = np.bincount(ids, weights=after-before, minlength=len(palette))
    return loss[samples] <= 64*64


def match(palette, target):
    """Nearest five-exposure colour. Give night extra weight to avoid glow."""
    weight = np.array([1., .87, 1.31, .8, 1.02], np.float32)[None,:,None]
    rows = (palette*weight).reshape(-1,15)
    norm = (rows*rows).sum(axis=1)
    wanted = (target.astype(np.float32)*weight).reshape(-1,15)
    nearest = np.empty(len(wanted), int)
    for start in range(0, len(wanted), 32):
        group = wanted[start:start+32]
        distance = norm - 2*(group @ rows.T)
        nearest[start:start+len(group)] = distance.argmin(axis=1)
    error = np.linalg.norm((palette[nearest]-target)*weight, axis=(1,2))
    good = ((error < 55) & (palette[nearest,0].mean(axis=1) > 32)
            & (palette[nearest,2].max(axis=1) < target[:,2].max(axis=1)+15))
    return nearest, good


def projection(reference, vertices, meta, width, height):
    camera = struct.unpack_from('<4sHH8f',(reference/'villa.mesh').read_bytes())
    _,_,_,_,rise,focal,ex,ed,ez,c,s = camera
    pos = vertices[:3].T*(np.array(meta[3:6])/65535) + meta[:3]
    x,d,z = (pos-[ex,ed,ez]).T
    inv = 1/np.maximum(d*c-z*s,.01)
    scale = height*focal/rise*inv
    return np.column_stack((width*.5+x*scale,height*.5-(d*s+z*c)*scale,inv))


def city_crop(u, v):
    # Ignore the deliberately simplified corners between camera crops.
    return ((u>=579)&(u<1725)) | ((v>=381)&(v<2057))


def clear_foliage(model, reference, city, vertices, faces, alpha, top, meta):
    """Remove old unlit foliage visible through roofs at the limits of a tilt."""
    faces = faces[(vertices[5,faces]==layers.FOLIAGE).all(axis=1)]
    if not len(faces):
        return 0
    dark = alpha>48
    for light in ('day','evening'):
        with Image.open(model/(light+'.avif')) as atlas:
            dark &= np.asarray(atlas.convert('RGB'))[top:].max(axis=2)<15
    if not dark.any():
        return 0
    # A deep shadow on a real branch should stay. Check the lit surface
    # in the original view, including the moving layer on non-city sites.
    with Image.open(reference/'day.avif') as image:
        day = image.convert('RGB')
    matte = reference/'canopy.alpha'
    if not city and matte.is_file():
        data = matte.read_bytes()+(reference/'wind_day.webp').read_bytes()[12:]
        with Image.open(BytesIO(b'RIFF'+struct.pack('<I',4+len(data))+b'WEBP'+data)) as plants:
            day.paste(plants,(0,day.height-plants.height),plants)
    day = day.convert('L')
    nearby = np.asarray(day.filter(ImageFilter.GaussianBlur(1.35)))
    bright = (np.asarray(day)>64) & (nearby>55)
    # The leaf cards use projected UVs. In the original camera the mapping
    # between their atlas triangles and the reference is affine.
    height,width = alpha.shape
    uv = vertices[3:5].T*(np.array([width,height+top])/65535.) - [0,top]
    points = projection(reference,vertices,meta,day.width,day.height)
    coords = np.column_stack((uv,points[:,:2]))
    count = 0
    for _, pixel, xy in raster(coords,faces,width,height):
        check = dark.flat[pixel]
        if not check.any():
            continue
        x,y = np.floor(xy[check]).astype(int).T
        inside = (x>=0)&(x<day.width)&(y>=0)&(y<day.height)
        if city:
            inside &= city_crop(x,y)
        discard = pixel[check][inside][bright[y[inside],x[inside]]]
        alpha.flat[discard] = 0
        count += len(discard)
    return count


def recover(model, reference, city, *, legacy=False, foliage=False):
    """Return a repaired stream in its original format and number of corrected samples."""
    original = (model/'mesh.bin').read_bytes()
    magic, solid, total, n, w, h, top, *meta = HEADER.unpack_from(original)
    data = decoded(original)
    repack = partial(encode, original[:HEADER.size], compress=partial(zlib.compress, level=9), compact=magic == b'FLM4')
    vertices = np.frombuffer(data,'<u2',n*6).reshape(6,n).cumsum(axis=1,dtype='<u2')
    indices = np.frombuffer(data,'<u4',total,n*12).cumsum(dtype='<u4').reshape(-1,3)
    if foliage:
        cells = n*12 + total*4
        alpha = np.frombuffer(data,np.uint8,offset=cells).reshape(h-top,w).copy()
        count = clear_foliage(model,reference,city,vertices,indices[solid//3:],alpha,top,meta)
        if not count:
            return original, 0
        return repack(data[:cells]+alpha.tobytes()), count
    count = align_charts(vertices,indices[:solid//3],w,h) if legacy else 0
    count += recover_reveals(model,reference,city,vertices,indices,solid,w,h,meta)
    if not count:
        return original, 0
    vertices[:,1:] -= vertices[:,:-1]
    stream = vertices.tobytes() + data[vertices.nbytes:]
    return repack(stream), count


def covered_surrounds(points, faces, tile, sample, counts):
    """Find partly hidden faces wide enough to identify a rim around a pane."""
    tri = points[faces,:2]
    u,v = (tri[:,1]-tri[:,0]).T
    r,t = (tri[:,2]-tri[:,0]).T
    area = np.bincount(tile,weights=.5*np.abs(u*t-v*r))[sample]
    # A thin rail can look pale in the reference through antialiasing.
    # Estimate thickness from area and the longest edge in screen pixels.
    # Only use a single triangle or the two triangles of one quad.
    edge_sq = np.maximum.reduce((u*u+v*v, r*r+t*t, (u-r)**2+(v-t)**2))
    triangles = np.bincount(tile)
    longest = np.zeros(len(triangles))
    np.maximum.at(longest,tile,edge_sq)
    return ((triangles[sample] <= 2) & (area >= 1.75*np.sqrt(longest[sample]))
            & (counts >= 7) & (counts < .88*area))


def recover_reveals(model, reference, city, vertices, indices, solid, w, h, meta):
    tags = vertices[5]
    # Exclude sky and light sprites from depth testing. Vehicles and
    # transparent or animated objects can occlude, but never borrow UVs.
    active = ~np.isin(tags[indices[:,0]], (layers.SKY,layers.LAMP,layers.HALO,layers.BRIGHT_HALO))
    uv = vertices[3].astype(np.uint32)*65536 + vertices[4]
    flat = ((np.arange(len(indices)) < solid//3) & (tags[indices[:,0]] == 0)
            & (uv[indices[:,0]] == uv[indices[:,1]]) & (uv[indices[:,0]] == uv[indices[:,2]]))
    if not flat.any():
        return 0
    keys, first, tile = np.unique(uv[indices[flat,0]], return_index=True, return_inverse=True)
    # The final entry is a sentinel for non-constant faces.
    tiles = np.full(len(indices), len(keys), int)
    tiles[flat] = tile
    x,y = np.rint(vertices[3:5,indices[flat,0][first]] * (np.array([[w],[h]])/65535)).astype(int)
    assert (x % 2 == 1).all() and (y % 2 == 1).all()
    palette = []
    for label in LIGHTS:
        with Image.open(model/(label+'.avif')) as image:
            rgb = np.asarray(image.convert('RGB'))
        palette.append(.25*(rgb[y,x].astype(np.float32)+rgb[y-1,x]+rgb[y,x-1]+rgb[y-1,x-1]))
    palette = np.stack(palette, axis=1)
    dark = palette[:,0].mean(axis=1) < 48
    if not dark.any():
        return 0
    with Image.open(reference/'day.avif') as image:
        width, height = image.size
    points = projection(reference,vertices,meta,width,height)
    leaves = tags[indices[active,0]] == layers.FOLIAGE
    all_ids, pixels, behind = exposed(points, indices[active], tiles[active],
                                      np.append(dark,False), width, height, leaves)
    if city:
        inside = city_crop(pixels%width, pixels//width)
        all_ids,pixels,behind = all_ids[inside],pixels[inside],behind[inside]
    # A glimpse through a moving leaf is never evidence for a new colour.
    ids,pixel = all_ids[~behind],pixels[~behind]
    if not len(ids):
        return 0
    sample, group, counts = np.unique(ids, return_inverse=True, return_counts=True)
    mean = np.zeros((len(sample),5,3))
    for i,label in enumerate(LIGHTS):
        with Image.open(reference/(label+'.avif')) as image:
            source = np.asarray(image.convert('RGB')).reshape(-1,3)
            colors = source[pixel]
        np.add.at(mean[:,i], group, colors)
        if i == 0:
            daylight = colors.mean(axis=1)
            day = source[pixels]
    mean /= counts[:,None,None]
    light = mean.mean(axis=2)
    deviation = np.sqrt(np.bincount(group, weights=(daylight-light[group,0])**2)/counts)
    # The centre of a window surround can be in deep shadow all day
    # or receive light from the pane at night. In the latter case require
    # occlusion and a strong, consistent daylight reference.
    initial = palette[sample]
    shade = ((initial[:,0].max(axis=1) < 26) & (initial.max(axis=(1,2)) < 36)
             & (counts >= 3) & (light[:,0] >= 64) & (light[:,1] >= 32)
             & (light[:,2] < 60) & (deviation < .41*light[:,0]+4))
    covered = covered_surrounds(points,indices[flat],tile,sample,counts)
    rim = (covered & (light[:,0] > initial[:,0].mean(axis=1)+64)
           & (light[:,0] > 94) & (light[:,1] > 42) & (light[:,2] < 98)
           & (deviation < .30*light[:,0]))
    use = shade | rim
    if not use.any():
        return 0
    # Keep part of the original contact shadow on narrow edges.
    blend = np.where(shade,.74+.12*np.minimum(1,counts*.075),.89)[use,None,None]
    target = mean[use]*blend + initial[use]*(1-blend)
    choice, good = match(palette, target)
    # A bright pane can legitimately light part of the frame. Only
    # replace it if the new colour also fits each of the other lights.
    before = abs(initial[use]-mean[use]).mean(axis=2)
    after = abs(palette[choice]-mean[use]).mean(axis=2)
    good &= shade[use] | ((after <= before+5).all(axis=1)
                          & (after.sum(axis=1) < .56*before.sum(axis=1))
                          & (palette[choice,0].mean(axis=1) > 60))
    if behind.any():
        good &= shade[use] | preserves_shade(all_ids,day,palette,sample[use],choice)
    if not good.any():
        return 0
    old, new = keys[sample[use][good]], keys[choice[good]]
    change = np.isin(uv,old) & (tags == 0)
    replacement = new[np.searchsorted(old,uv[change])]
    vertices[3,change] = replacement >> 16
    vertices[4,change] = replacement & 65535
    return len(old)
