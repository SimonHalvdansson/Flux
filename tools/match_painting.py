"""Give the model's atlas the colours of the painting wherever the main view shows them.

Cycles bakes one average for each texel of a wall. Beside a cornice half of that average is the black inside of
the joint, and a small face has a single sample. The painting of the same scene holds the right colour of all these
spots, without noise. Look up which texels make up each of its pixels, and solve the atlas for it.

- A pixel counts only where one surface runs on all around it. Right beside a person or a lamp the painting mixes
  two colours, and the wrong one would stay behind on the pavement when the camera turns.
- The other texels at a visible surface keep their baked light, held inside the range of the painting around them.
  This takes out the dark joints without painting anything new.
- Where the painting is black by day and the bake is not, the bake is right. Two surfaces in one plane come out black
  in the painting, and a gap in the leaves of the model can open on a wall that dark leaves cover in the painting.
- What only the other tabs show keeps its baked light.

pack_models.py calls this before it encodes the atlas of a city. For a published city without its passes:

    python tools/match_painting.py lyon --destination build/iteration/stage
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import struct
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

import model_layers as layers
from scene_paths import art
from sightlines import FRAMES
from model_streams import HEADER, decoded
from surface_samples import raster

ROOT = Path(__file__).resolve().parents[1]
LIGHTS = ('evening', 'day', 'night', 'dawn', 'dusk')
# Textures that do not move: walls and roofs, the ground, and the sky with the painted distance.
FIRM = 0, layers.TERRAIN, layers.PAVING
LEAVES = layers.FOLIAGE, layers.STEAM
# These follow the lens instead of the surface, see ModelShaders.kt.
PROJECTED = (layers.GLASS, layers.WATER, layers.FALL, layers.FOAM, layers.GRASS, layers.FOLIAGE, layers.PAVING,
             layers.TERRAIN)
UNSEEN = layers.LAMP, layers.HALO, layers.BRIGHT_HALO
SPAN = 45.6192  # Metres across the painting of a city.


def around(picture, pick):
    """The least or the greatest value of each channel in the 3x3 pixels around."""
    for axis in (0,1):
        wide = np.concatenate([picture.take([0], axis), picture, picture.take([-1], axis)], axis)
        wide = np.moveaxis(wide, axis, 0)
        cut = [np.moveaxis(wide[i:len(wide)-2+i], 0, axis) for i in range(3)]
        picture = pick(pick(cut[0], cut[1]), cut[2])
    return picture


def crowd(mask, reach):
    """How many pixels are set in the square around each one."""
    size = 2*reach+1
    total = np.pad(mask, (reach+1,reach)).cumsum(axis=0, dtype=np.int32).cumsum(axis=1, dtype=np.int32)
    return total[size:,size:]-total[:-size,size:]-total[size:,:-size]+total[:-size,:-size]


class Match:
    def __init__(self, xyz, uv, tags, solid, coverage, view, atlas, painting, sky=False):
        """Find the texels behind every pixel of the painting.

        xyz, uv, tags: corners of the triangles as the app reads them, (n,3), (n,2) in texels and (n,).
        solid: how many of the corners are opaque, coverage: alpha of the last rows of the atlas, view: camera,
        atlas, painting: how the model and the picture look by day.
        """
        self.size, self.picture = size, picture = atlas.shape[1::-1], painting.shape[1::-1]
        self.tags = tags[::3]
        self.solid = solid//3
        self.firm = np.isin(self.tags, (*FIRM, layers.SKY) if sky else FIRM)
        w, h = picture
        x,d,z = (xyz-view['eye']).T
        c, s = view['cosine'], view['sine']
        near = 1/np.maximum(d*c-z*s, .05)
        scale = w/SPAN*view['focal']*near
        q = np.where(np.isin(tags, PROJECTED) | (tags >= layers.REFLECTION), 1., near)
        near = np.where(tags == layers.SKY, 1e-6, near)
        self.tri = np.column_stack((w*.5+x*scale, h*.5-(d*s+z*c)*scale, near, q, uv*q[:,None])).reshape(-1,3,6)
        self.coverage = coverage
        self.top = size[1]-coverage.shape[0]
        y, x = (np.arange(n)+.5 for n in (h, w))
        across, up = (abs(x-w/2)*SPAN/w, abs(y-h/2)[:,None]*SPAN/w)
        self.frame = np.any([(across <= a) & (up <= b) for a,b in FRAMES], axis=0)
        self.look()
        atlas, painting = atlas.reshape(-1,3), painting.reshape(-1,3)
        self.parts = [self.texels(*pixels(), atlas, painting) for pixels in (self.firm_pixels, self.leaf_pixels)]
        self.charts = self.owners()

    def fragments(self, faces, values):
        """Pixel by pixel, with the given columns of the corners in between."""
        points = self.tri[faces][:,:,[0,1,*values]].reshape(-1,2+len(values))
        for i, pixel, value in raster(points, np.arange(len(points)).reshape(-1,3), *self.picture, 65536):
            yield faces[i], pixel, value

    def look(self):
        """Which opaque triangle stands first at each pixel, and which leaf in front of it."""
        w, h = self.picture
        first = np.zeros(w*h, np.uint64)
        shown = np.flatnonzero(~np.isin(self.tags, UNSEEN))
        for face, pixel, near in self.fragments(shown[shown < self.solid], [2]):
            key = near.astype(np.float32).view(np.uint32).astype(np.uint64) << np.uint64(32) | face.astype(np.uint64)
            np.maximum.at(first, pixel, key)
        self.face = np.where(first > 0, (first & np.uint64(0xffffffff)).astype(np.int64), -1).reshape(h,w)
        depth = (first >> np.uint64(32)).astype(np.uint32).view(np.float32)
        self.near = depth.reshape(h,w)
        leaf = np.full(w*h, -1, np.int64)
        for face, pixel, value in self.fragments(shown[shown >= self.solid], [2,3,4,5]):
            keep = value[:,0] > depth[pixel]
            face, pixel, value = face[keep], pixel[keep], value[keep]
            keep = self.opacity(face, value[:,2]/value[:,1], value[:,3]/value[:,1]) > .012
            np.maximum.at(leaf, pixel[keep], face[keep])
        self.leaf = leaf.reshape(h,w)

    def opacity(self, face, u, v):
        kind = self.tags[face]
        value = np.where(kind == layers.GLAZING, .167, 1.)
        masked = np.isin(kind, (*LEAVES, layers.PAVING))
        cell, weight = self.around(u[masked], v[masked])
        cell -= self.top*self.size[0]
        inside = (cell >= 0).all(axis=1)
        value[masked] = np.where(inside, (self.coverage.ravel()[np.maximum(cell,0)]*weight).sum(axis=1)/255, 0)
        return value

    def around(self, u, v):
        """The four texels that the filter blends, and their shares."""
        w, h = self.size
        u, v = np.clip(u-.5, 0, w-1.001), np.clip(v-.5, 0, h-1.001)
        # The largest atlas is 2048 by 3584. Four 32-bit addresses per
        # pixel suffice even for the full-resolution source painting.
        x, y = u.astype(np.int32), v.astype(np.int32)
        a, b = (u-x).astype(np.float32), (v-y).astype(np.float32)
        at = y*w+x
        return (np.stack((at, at+1, at+w, at+w+1), axis=1),
                np.stack(((1-a)*(1-b), a*(1-b), (1-a)*b, a*b), axis=1))

    def plane(self, face, column):
        """Value of a column at the origin of the given triangles, and its slopes over the picture."""
        # The painting has millions of pixels but only thousands of triangles.
        # Calculate the plane once per triangle, then look up the coefficients.
        t = self.tri
        (x1,y1), (x2,y2) = (t[:,1,:2]-t[:,0,:2]).T, (t[:,2,:2]-t[:,0,:2]).T
        a, b = t[:,1,column]-t[:,0,column], t[:,2,column]-t[:,0,column]
        area = x1*y2-x2*y1
        area = np.where(abs(area) < 1e-9, 1e-9, area)
        gx, gy = (a*y2-b*y1)/area, (b*x1-a*x2)/area
        origin = t[:,0,column]-gx*t[:,0,0]-gy*t[:,0,1]
        return origin[face], gx[face], gy[face]

    def firm_pixels(self):
        """Pixels of walls and ground without leaves before them, and where they are clean."""
        face = np.where(self.leaf < 0, self.face, -1)
        bare = (face >= 0) & self.firm[face]
        y, x = np.nonzero(bare & self.frame)
        f = face[y,x]
        base, gx, gy = self.plane(f, 2)
        sky = self.tags[f] == layers.SKY
        # Everything else counts as standing right before the lens.
        far = np.where(bare, 1/np.maximum(self.near, 1e-4), 0)
        far[y[sky],x[sky]] = 1e4
        far = np.pad(far, 2, mode='edge')
        # The sky behind a gap between two stones keeps its own colour. The wall in the painting would turn up beside
        # the building on the other tabs.
        wide = crowd(crowd(far[2:-2,2:-2] == 1e4, 15) == 31*31, 15) > 0
        clean = ~sky | wide[y,x]
        behind = ~clean
        for ring in (1,2):
            for dy in (-ring,0,ring):
                for dx in (-ring,0,ring):
                    if dx or dy:
                        there = far[y+2+dy, x+2+dx]
                        here = np.where(sky, 1e4, 1/np.maximum(base+gx*(x+.5+dx)+gy*(y+.5+dy), 1e-4))
                        # The painting blurs a little. What stands well in front reaches a pixel further.
                        clean &= abs(there-here) < .03 if ring == 1 else there > here-.5
        return f[~behind], x[~behind], y[~behind], clean[~behind]

    def leaf_pixels(self):
        """Pixels that a leaf fills, and where the leaves of one tree fill all that is around them."""
        leaf = np.where((self.leaf >= 0) & np.isin(self.tags[self.leaf], LEAVES) & self.frame, self.leaf, -1)
        y, x = np.nonzero(leaf >= 0)
        f = leaf[y,x]
        near, q, u, v = (a+gx*(x+.5)+gy*(y+.5) for a,gx,gy in (self.plane(f, k) for k in (2,3,4,5)))
        full = self.opacity(f, u/q, v/q)
        far, dense = np.full(leaf.shape, np.inf), np.zeros(leaf.shape, bool)
        far[y,x], dense[y,x] = 1/near, full > .98
        far, dense = np.pad(far, 1, constant_values=np.inf), np.pad(dense, 1)
        clean = np.ones(len(f), bool)
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                clean &= dense[y+1+dy, x+1+dx] & (abs(far[y+1+dy, x+1+dx]-1/near) < 1)
        keep = full > .9
        return f[keep], x[keep], y[keep], clean[keep]

    def texels(self, face, x, y, clean, atlas, painting):
        q, u, v = (a+gx*(x+.5)+gy*(y+.5) for a,gx,gy in (self.plane(face, k) for k in (3,4,5)))
        cell, weight = self.around(u/q, v/q)
        pixel = y*self.picture[0]+x
        baked = np.einsum('nk,nkc->nc', weight, atlas[cell].astype(np.float32))
        keep = (painting[pixel].max(axis=1) >= 40) | (baked.max(axis=1) < 80)
        sky = self.tags[face] == layers.SKY
        if sky.any():
            # Tracery and twigs that the model lacks would stand in the sky beside the tower on the other tabs.
            solid = (self.face >= 0) & (self.tags[self.face] != layers.SKY) | (self.leaf >= 0)
            beside = sky & (crowd(solid, 10) > 0)[y,x]
            odd = abs(painting[pixel]-baked).max(axis=1)
            keep &= ~beside | (odd < np.where(baked.min(axis=1) > 190, 20, 40))
        # The black runs on a little into the pixels beside it.
        black = np.zeros(self.picture[::-1], bool)
        black.ravel()[pixel[~keep]] = True
        clean &= ~around(around(black, np.logical_or), np.logical_or).ravel()[pixel]
        cell, weight, pixel, clean = cell[keep], weight[keep], pixel[keep], clean[keep]
        # A dense atlas lookup gives exactly the sorted IDs and inverse
        # indices of unique(), without sorting four samples per pixel.
        present = np.zeros(len(atlas), bool)
        present[cell] = True
        used = np.flatnonzero(present)
        address = np.empty(len(atlas), np.int32)
        address[used] = np.arange(len(used), dtype=np.int32)
        cell = address[cell]
        total = np.bincount(cell[clean].ravel(), weight[clean].ravel(), len(used))
        near = weight > .04
        return dict(used=used, pixel=pixel, clean=clean, cell=cell, weight=weight, total=total,
                    touch=(cell[near], np.repeat(pixel, near.sum(axis=1))))

    def owners(self, margin=1):
        """Number the charts of the atlas. Whatever lies next to each other within one belongs together."""
        w, h = self.size
        grid = np.full((h,w), -1, np.int32)
        corner = self.tri[:self.solid,:,4:6]/self.tri[:self.solid,:,3:4]
        low, high = np.floor(corner.min(axis=1)+1e-3).astype(int), np.ceil(corner.max(axis=1)-1e-3).astype(int)
        kind = self.tags[:self.solid]
        ground = np.isin(kind, FIRM[1:])
        for (a,b),(c,d) in zip(low[ground].tolist(), high[ground].tolist()):
            grid[max(b,0):d+1, max(a,0):c+1] = 0
        chart = (kind == 0) & ((high-low).min(axis=1) > 0)
        for i,(a,b,c,d) in enumerate(np.unique(np.concatenate((low,high), axis=1)[chart], axis=0).tolist(), 1):
            grid[max(b-margin,0):d+margin, max(a-margin,0):c+margin] = i
        return grid.ravel()

    def __call__(self, atlas, painting, turns=4, reach=3):
        """Return the atlas in the light of this painting. Both are RGB arrays."""
        assert painting.shape[1::-1] == tuple(self.picture) and atlas.shape[1::-1] == tuple(self.size)
        low, high = (around(painting, pick).reshape(-1,3) for pick in (np.minimum, np.maximum))
        painting = painting.reshape(-1,3)
        out = atlas.reshape(-1,3).copy()
        for part, firm in zip(self.parts, (True,False)):
            used, clean, total = part['used'], part['clean'], part['total']
            if not len(used):
                continue
            owner, pixel = part['touch']
            lower, upper = np.full((len(used),3), 255, np.uint8), np.zeros((len(used),3), np.uint8)
            # Single channel indexed reductions use NumPy's 1D loop and
            # need only one byte per touched texel in the scratch array.
            for k in range(3):
                np.minimum.at(lower[:,k], owner, low[pixel,k])
                np.maximum.at(upper[:,k], owner, high[pixel,k])
            touched = (lower <= upper).all(axis=1)
            lower[~touched], upper[~touched] = 0, 255
            lower, upper = lower.astype(np.float32), upper.astype(np.float32)
            color = out[used].astype(np.float32)
            cell = part['cell'][clean].astype(np.intp, copy=False)
            weight = part['weight'][clean]
            goal = painting[part['pixel'][clean]].astype(np.float32)
            share = (np.minimum(total*2, 1)/np.maximum(total, 1e-3))[:,None].astype(np.float32)
            for _ in range(turns):
                # Do not allocate a four-corner RGB array for the entire
                # painting. The order of the bincounts stays unchanged.
                gap = np.empty(goal.shape, color.dtype)
                for offset in range(0, len(gap), 131072):
                    rows = slice(offset, offset+131072)
                    gap[rows] = goal[rows]-np.einsum('nk,nkc->nc', weight[rows], color[cell[rows]])
                step = np.empty((len(used), 3))
                for k in range(3):
                    step[:,k] = np.bincount(cell.ravel(), (weight*gap[:,k:k+1]).ravel(), len(used))
                color = np.clip(color+share*step, np.maximum(lower-6, 0), np.minimum(upper+6, 255))
            out[used] = np.rint(color)
            if firm:
                self.carry(out, used[touched], np.clip(lower[touched]-3, 0, 255), np.clip(upper[touched]+3, 0, 255), reach)
        return out.reshape(atlas.shape)

    def carry(self, out, known, lower, upper, reach):
        """Hold the texels just below whatever covers the rest of a chart inside the same range."""
        w = self.size[0]
        low, high = np.full(out.shape, 255, np.uint8), np.zeros(out.shape, np.uint8)
        done = np.zeros(len(out), bool)
        low[known], high[known], done[known] = lower, upper, True
        ring = known
        for _ in range(reach):
            adjacent = np.zeros(len(out)+2*w, bool)
            for step in (1,-1,w,-w):
                adjacent[ring+(w+step)] = True
            ring = np.flatnonzero(adjacent[w:-w] & (self.charts >= 0) & ~done)
            a, b = np.full((len(ring),3), 255, np.uint8), np.zeros((len(ring),3), np.uint8)
            for step in (1,-1,w,-w):
                other = np.clip(ring+step, 0, len(out)-1)
                fits = done[other] & (self.charts[other] == self.charts[ring])
                a[fits], b[fits] = np.minimum(a[fits], low[other[fits]]), np.maximum(b[fits], high[other[fits]])
            fits = (a <= b).all(axis=1)
            ring, a, b = ring[fits], a[fits], b[fits]
            low[ring], high[ring], done[ring] = a, b, True
            out[ring] = np.clip(out[ring], a, b)


def picture_of(site, light, root=ROOT):
    """The lossless render of a city, or the published painting if it is gone."""
    path = root/'build/mobile'/site/f'hill_{light}.png'
    if not path.is_file():
        path = art(site, root)/f'{light}.avif'
    with Image.open(path) as image:
        return np.asarray(image.convert('RGB'))


def read(live):
    """Corners of a packed model."""
    data = (live/'mesh.bin').read_bytes()
    _, solid, total, count, w, h, top, *meta = HEADER.unpack_from(data)
    data = decoded(data)
    vertices = np.frombuffer(data, '<u2', count*6).reshape(6,count).cumsum(axis=1, dtype='<u2').T
    index = np.frombuffer(data, '<u4', total, count*12).cumsum(dtype='<u4')
    coverage = np.frombuffer(data, np.uint8, offset=count*12+total*4).reshape(h-top,w)
    corner = vertices[index]
    xyz = corner[:,:3]*(np.array(meta[3:6])/65535)+meta[:3]
    return xyz, corner[:,3:5]*np.array([w,h])/65535, corner[:,5], solid, coverage


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='+')
    parser.add_argument('--source', type=Path, default=ROOT)
    parser.add_argument('--destination', type=Path, required=True)
    args = parser.parse_args()
    for site in args.sites:
        source = art(site, args.source)
        live = source/'live'
        _,_,_,_,_,focal,*eye,c,s = struct.unpack('<4sHH8f', (source/'villa.mesh').read_bytes()[:40])
        paintings = {light: picture_of(site, light) for light in LIGHTS}
        with Image.open(live/'day.avif') as image:
            day = np.asarray(image.convert('RGB'))
        match = Match(*read(live), dict(focal=focal, eye=eye, cosine=c, sine=s), day, paintings['day'], sky=True)
        target = art(site, args.destination)/'live'
        target.mkdir(parents=True, exist_ok=True)

        def convert(light):
            with Image.open(live/f'{light}.avif') as image:
                atlas = match(np.asarray(image.convert('RGB')), paintings[light])
            Image.fromarray(atlas).save(target/f'{light}.avif.new', 'AVIF', quality=68 if light in ('day','evening') else 64,
                                        speed=2, max_threads=4, subsampling='4:2:0')
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(convert, LIGHTS))
        for light in LIGHTS:
            (target/f'{light}.avif.new').replace(target/f'{light}.avif')
        if target != live:
            shutil.copy2(live/'mesh.bin', target/'mesh.bin')
        print(site, 'in the colours of its painting', flush=True)


if __name__ == '__main__':
    main()
