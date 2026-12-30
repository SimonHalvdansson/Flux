"""What the orbiting camera can see of a city model, and how much texture each part of its ground needs.

The lighting captures hold everything within the lens, also the ground behind the houses. In a dense city two
thirds of it never comes into view at any tab or tilt. pack_models.py spends the texels on the rest, and
surface_charts.py lights no wall that stays hidden.
"""
import numpy as np

# Pixels per projected metre of the depth buffers. A gap between two houses is some .3 m wide.
GRID = 8
# Bars and railings narrower than this hide nothing. A lattice of them would close the view through a bridge.
THIN = .2
# Half of the landscape and of the portrait frame of a city in metres: 42.24 x 30.72 and 21.009 x 44.7 with the
# margin of 1.08 that the widest lens shows. Every screen shows a part of one of them, see ModelCamera.move().
FRAMES = (22.81, 16.59), (11.35, 24.14)


def widths(corners):
    """Height of triangles (n,3,2) above their longest side."""
    sides = [corners[:,(i+1)%3]-corners[:,i] for i in range(3)]
    area = np.abs(sides[0][:,0]*sides[1][:,1]-sides[0][:,1]*sides[1][:,0])
    return area/np.maximum(np.max([np.linalg.norm(s, axis=1) for s in sides], axis=0), 1e-6)


def spread(corners, points, step, edge=False):
    """Yield points on triangles, no further apart than `step` where the lens projects them.

    corners: (n,3,2) projected metres, points: (n,3,k) values to interpolate, edge: also follow the longest side.
    A sliver is only half as long in its middle, and no other row comes near both of its tips.
    Yields (values, triangle).
    """
    corner, points = np.asarray(corners, np.float32), np.asarray(points, np.float32)
    sides = np.stack([np.linalg.norm(corner[:,(i+1)%3]-corner[:,i], axis=1) for i in range(3)], axis=1)
    longest = sides.argmax(axis=1)
    order = (longest[:,None]+np.arange(3)) % 3
    rows = np.arange(len(corner))
    points = points[rows[:,None], order]
    length = sides[rows, longest]
    a, b = corner[:,1]-corner[:,0], corner[:,2]-corner[:,0]
    height = np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])/np.maximum(length, 1e-6)
    # Classes of powers of two share one pattern of weights.
    along, across = (np.clip(np.ceil(np.log2(np.maximum(n/step, 1.))), 0, 12).astype(int) for n in (length, height))
    for key in np.unique(along*16+across):
        i = np.flatnonzero(along*16+across == key)
        n, m = 2**(key//16), 2**(key%16)
        s, t = ((np.arange(k)+.5)/k for k in (n, m))
        s, t = (v.ravel() for v in np.meshgrid(s, np.append(0., t) if edge else t))
        weights = np.stack(((1-s)*(1-t), s*(1-t), t), axis=1).astype(np.float32)
        size = max(1, 3_000_000//len(weights))
        for j in range(0, len(i), size):
            part = i[j:j+size]
            yield np.einsum('sv,tvc->tsc', weights, points[part]).reshape(-1, points.shape[2]), np.repeat(part, len(weights))


class Sightlines:
    """Depth buffers of the houses and the ground from the ends of the camera's orbit."""

    def __init__(self, view, triangles):
        focal, pivot = view['focal'], view['pivot']
        cosine, sine = view['cosine'], view['sine']
        self.focal, self.eye = focal, np.array(view['eye'], float)
        self.axes = cosine, sine
        turn, sway, drop = min(.033, 4.25/focal), min(.019, 2.55/focal), min(.013, 1.8/focal)
        self.eyes = []
        # From the first tab to the last in steps of half a degree, at both ends of the tilt. A gap between two
        # houses shows what is far behind it only for a moment.
        first, last = -sway, 2*turn+sway
        fan = np.linspace(first, last, 2+int((last-first)/.0095))
        # Up and down goes with the tabs, and the tilt adds to either side of them.
        for yaw, y in ((0.,0), (turn,0), (2*turn,0), *((float(f),y) for f in fan for y in (-1,1))):
            step = np.clip(yaw/turn, 0, 2)
            down = np.arctan2(sine, cosine)+drop*step-.0135*y
            away = pivot*(1+.009*step)
            a, b, g, j = np.cos(yaw), np.sin(yaw), np.cos(down), np.sin(down)
            at = self.eye+np.array([away*b*g, pivot*cosine-away*a*g, away*j-pivot*sine])
            self.eyes.append((at, a, b, g, j))
        self.half = np.max(FRAMES, axis=0)+.5
        self.shape = np.ceil(2*self.half*GRID).astype(int)[::-1]
        across, up = (np.abs((np.arange(n)+.5)/GRID-h) for n,h in zip(self.shape[::-1], self.half))
        self.frame = np.any([(across <= w+.3) & (up[:,None] <= h+.3) for w,h in FRAMES], axis=0).ravel()
        buffers = [np.zeros(self.shape.prod(), np.float32) for _ in self.eyes]
        flat = self.flat(triangles.reshape(-1,3)).reshape(-1,3,2)
        wide = widths(flat) > THIN
        for points, _ in spread(flat[wide], triangles[wide], .94/GRID):
            for eye, buffer in zip(self.eyes, buffers):
                cell, near = self.look(points, eye)
                np.maximum.at(buffer, cell, near)
        self.buffers = [self.gaps(b.reshape(self.shape)) for b in buffers]

    def flat(self, points):
        """Projected metres in the reference picture."""
        x,d,z = (points-self.eye).T
        c,s = self.axes
        k = self.focal/np.maximum(.05, d*c-z*s)
        return np.stack((x*k, (d*s+z*c)*k), axis=1)

    def place(self, points, eye):
        """Projected metres to the right and up in the picture of this eye, and the inverse of the distance."""
        at, a, b, g, j = eye
        x,d,z = (points-at.astype(np.float32)).T
        ahead = d*a-x*b
        near = 1/np.maximum(.05, ahead*g-z*j)
        return (x*a+d*b)*self.focal*near, (ahead*j+z*g)*self.focal*near, near

    def ends(self, points):
        """Projected metres of the points on the first tab and at both ends of the tilt on the first and the last."""
        return [np.stack(self.place(points, eye)[:2], axis=1) for eye in (self.eyes[0], *self.eyes[3:5], *self.eyes[-2:])]

    def look(self, points, eye, every=False):
        """Pixel and inverse depth of the points inside the picture, or of all with -1 for those outside."""
        x, y, near = self.place(points, eye)
        u, v = (x+self.half[0])*GRID, (self.half[1]-y)*GRID
        rows, columns = self.shape
        inside = (u >= 0) & (v >= 0) & (u < columns) & (v < rows)
        if every:
            cell = np.full(len(points), -1)
            cell[inside] = v[inside].astype(int)*columns+u[inside].astype(int)
            return cell, near
        return v[inside].astype(int)*columns+u[inside].astype(int), near[inside]

    @staticmethod
    def gaps(buffer):
        """Keep the furthest of the neighbouring pixels, so that no gap between houses ever closes."""
        wide = np.pad(buffer, 1, mode='edge')
        rows, columns = buffer.shape
        return np.min([wide[y:y+rows, x:x+columns] for y in range(3) for x in range(3)], axis=0)

    def painting(self, triangles, resolution):
        """What stands first in each pixel of the painting: distance along the lens, inf in the open.

        Returns the distance of anything at all, of the houses and the ground without thin bars and posts, and how
        far the latter run away from the camera on the way to the next pixel.
        """
        shape = np.ceil(2*self.half*resolution).astype(int)[::-1]
        near = np.zeros(shape.prod(), np.float32)
        flat = self.flat(triangles.reshape(-1,3)).reshape(-1,3,2)
        c,s = self.axes
        ahead = ((triangles-self.eye)@np.array([0.,c,-s]))[...,None]
        points = np.concatenate((flat, 1/np.maximum(ahead, .05)), axis=2).astype(np.float32)
        wide = widths(flat) > THIN
        found = []
        for part in (wide, ~wide):
            for values, _ in spread(flat[part], points[part], .94/resolution):
                u = np.floor((values[:,0]+self.half[0])*resolution).astype(int)
                v = np.floor((self.half[1]-values[:,1])*resolution).astype(int)
                inside = (u >= 0) & (v >= 0) & (u < shape[1]) & (v < shape[0])
                np.maximum.at(near, v[inside]*shape[1]+u[inside], values[inside,2])
            found.append(np.where(near > 0, 1/np.maximum(near, 1e-6), np.inf).reshape(shape))
        walls, first = found
        far = np.pad(np.minimum(walls, 1e4), 1, mode='edge')
        here = far[1:-1,1:-1]
        # On to the more similar neighbour, the other one can belong to a house behind.
        down = np.minimum(abs(far[:-2,1:-1]-here), abs(far[2:,1:-1]-here))
        side = np.minimum(abs(far[1:-1,:-2]-here), abs(far[1:-1,2:]-here))
        return first, walls, np.minimum(np.maximum(down, side), .25)

    def seen(self, points):
        """Whether any of the cameras sees each point."""
        points = np.asarray(points, np.float32)
        found = np.zeros(len(points), bool)
        for eye, buffer in zip(self.eyes, self.buffers):
            rest = np.flatnonzero(~found)
            cell, near = self.look(points[rest], eye, True)
            # The four corners outside both frames never show.
            inside = np.flatnonzero((cell >= 0) & self.frame[cell])
            found[rest[inside]] = near[inside]*1.004 >= buffer.ravel()[cell[inside]]
        return found


def stacked(face, quad, view, part, ground, resolution=32, rounding=(.0034,.0047,.003)):
    """Keep the surfaces that lie millimetres behind each other in order, as the mesh rounds its corners.

    face: (n,4,3) and quad as in charts.npz, part: the faces that take part, ground: (n,3,3) triangles of the land and
    the water, which cannot move, rounding: steps of the mesh in metres.
    Returns how far to push each face back along the lens, so that it stays behind what covers it.
    """
    count = len(face)
    own = np.concatenate((np.arange(count), np.flatnonzero(quad)))
    corner = np.concatenate((face[:,:3], face[quad][:,[0,2,3]])).astype(float)
    own, corner = own[part[own]], corner[part[own]]
    own, corner = np.append(own, count+np.arange(len(ground))), np.concatenate((corner, ground))
    c, s = view['cosine'], view['sine']
    at = corner-view['eye']
    far = np.maximum(at@[0.,c,-s], .05)
    flat = np.stack((at[...,0], at@[0.,s,c]), axis=2)*view['focal']/far[...,None]
    a, b = flat[:,1]-flat[:,0], flat[:,2]-flat[:,0]
    area = a[:,0]*b[:,1]-a[:,1]*b[:,0]
    good = abs(area) > 1e-7
    own, corner, far, flat, a, b, area = (v[good] for v in (own, corner, far, flat, a, b, area))
    normal = np.cross(corner[:,1]-corner[:,0], corner[:,2]-corner[:,0])
    normal /= np.linalg.norm(normal, axis=1)[:,None]
    ray = corner.mean(axis=1)-view['eye']
    slant = np.maximum(abs((normal*ray).sum(axis=1))/np.linalg.norm(ray, axis=1), .1)
    room = (abs(normal)*rounding).sum(axis=1)+.0005
    # The inverse of the distance is linear in the picture. Compare the planes themselves at one place.
    near = 1/far
    u, v = near[:,1]-near[:,0], near[:,2]-near[:,0]
    slope = np.stack((u*b[:,1]-v*a[:,1], a[:,0]*v-b[:,0]*u), axis=1)/area[:,None]
    def distance(k, point):
        return 1/np.maximum(near[k,0]+((point-flat[k,0])*slope[k]).sum(axis=1), 1e-4)
    def inside(k, point):
        d = point-flat[k,0]
        i, j = (d[:,0]*b[k,1]-d[:,1]*b[k,0])/area[k], (a[k,0]*d[:,1]-a[k,1]*d[:,0])/area[k]
        return (i > -.0005) & (j > -.0005) & (i+j < 1.0005)

    half = np.max(FRAMES, axis=0)+.5
    size = np.ceil(2*half*resolution).astype(int)
    point, k = (np.concatenate(v) for v in zip(*spread(flat, flat, .94/resolution)))
    cell = np.floor((point+half)*resolution).astype(int)
    keep = ((cell >= 0) & (cell < size)).all(axis=1)
    point, k, cell = point[keep].astype(float), k[keep], cell[keep]
    here = distance(k, (cell+.5)/resolution-half)
    cell = cell[:,1]*size[0]+cell[:,0]
    order = np.lexsort((here, cell))
    point, k, cell, here = (v[order] for v in (point, k, cell, here))
    # Pairs of samples of two parallel surfaces, one of them within the outline of the other.
    found = []
    for step in range(1, 5):
        i = np.flatnonzero((cell[step:] == cell[:-step]) & (here[step:]-here[:-step] < .1))
        i = i[own[k[i]] != own[k[i+step]]]
        # The ground rolls a little under a flat slab.
        soil = (own[k[i]] >= count).astype(int)+(own[k[i+step]] >= count)
        i = i[(soil < 2) & (abs((normal[k[i]]*normal[k[i+step]]).sum(axis=1)) > np.where(soil == 1, .97, .9995))]
        for one, other in ((i+step, i), (i, i+step)):
            hit = inside(k[other], point[one])
            place, one, other = point[one[hit]], k[one[hit]], k[other[hit]]
            gap = (distance(one, place)-distance(other, place))*slant[one]
            found.append(np.column_stack((own[one], own[other], gap, room[one], slant[one])))
    one, other, gap, need, tilt = np.concatenate(found).T
    # A slab must not sink into the ground below it.
    soil = np.maximum(one, other) >= count
    least = np.full(count, np.inf)
    np.minimum.at(least, np.minimum(one, other)[soil].astype(int),
                  (np.maximum(np.where(one >= count, gap, -gap)-need, 0)/tilt)[soil])
    one, other, gap, need, tilt = (v[~soil] for v in (one, other, gap, need, tilt))
    # Look at each pair from the side of its first face, positive where that one is behind.
    turn = one > other
    pair = np.where(turn, other*count+one, one*count+other).astype(int)
    gap = np.where(turn, -gap, gap)
    pair, index, cells = np.unique(pair, return_inverse=True, return_counts=True)
    low, high = np.full(len(pair), np.inf), np.full(len(pair), -np.inf)
    np.minimum.at(low, index, gap)
    np.maximum.at(high, index, gap)
    gap, need, tilt = (np.bincount(index, w, len(pair))/cells for w in (gap, need, tilt))
    # Two surfaces that cross, or share their plane, have no order. The corners come in tenths of millimetres.
    clear = (abs(gap) > .00012) & ((low > -.00012) | (high < .00012))
    one, other = np.divmod(pair[clear], count)
    gap, need, tilt = gap[clear], need[clear], tilt[clear]
    behind, before = np.where(gap > 0, one, other), np.where(gap > 0, other, one)
    push = np.zeros(count)
    for _ in range(12):
        last = push.copy()
        np.maximum.at(push, behind, np.minimum(last[before]+(need-abs(gap))/tilt, .08))
        push = np.minimum(push, least)
        if np.array_equal(push, last):
            break
    return push


def visible_blocks(sight, mesh, point, side, block):
    """Blocks of a capture, `side` pixels wide, where a camera sees something of this mesh."""
    fine = np.zeros((side, side), bool)
    scale = .11
    for points, _ in spread(sight.flat(mesh.reshape(-1,3)).reshape(-1,3,2), mesh, scale, edge=True):
        points = points[sight.seen(points)]
        x,y = np.floor(point(points)).astype(int).T
        inside = (x >= 0) & (y >= 0) & (x < side) & (y < side)
        fine[y[inside], x[inside]] = True
    # A margin of a few pixels round each point also closes the grid between them.
    reach = 6
    rows, columns = np.nonzero(fine)
    blocks = np.zeros((-(-side//block),)*2, bool)
    for dy in (-reach, 0, reach):
        for dx in (-reach, 0, reach):
            blocks[np.clip(rows+dy, 0, side-1)//block, np.clip(columns+dx, 0, side-1)//block] = True
    return blocks


def seen_boxes(sight, corners, uv, chart, count, step=.11):
    """Bounds in the texture of what the cameras see of each chart: lowest and highest corner, inf if nothing.

    corners: (n,3,3) triangles, uv: (n,3,2) their texture coordinates, chart: (n,) which one they belong to.
    """
    low, high = np.full((count,2), np.inf), np.full((count,2), -np.inf)
    flat = sight.flat(corners.reshape(-1,3)).reshape(-1,3,2)
    for values, triangle in spread(flat, np.concatenate((corners, uv), axis=2), step, edge=True):
        found = sight.seen(values[:,:3])
        ids = chart[triangle[found]]
        np.minimum.at(low, ids, values[found,3:])
        np.maximum.at(high, ids, values[found,3:])
    return low, high


def shelves(size, width, before=None, after=None):
    """Place rectangles in rows, tallest first. Returns their corners and the number of rows.

    before, after: what each one would need on either side of it for all of its chart. A row starts with those
    that need little to their left, and the rows that need little above them come first.
    """
    before, after = (np.zeros_like(size) if n is None else n for n in (before, after))
    rows = []
    for i in np.argsort(-size[:,1], kind='stable'):
        w = int(size[i,0])
        row = next((r for r in rows if r[0]+w <= width), None)
        if row is None:
            row = [0, []]
            rows.append(row)
        row[0] += w
        row[1].append(i)
    at, height = np.zeros_like(size), 0
    for _, row in sorted(rows, key=lambda r: before[r[1],1].max()):
        row = np.array(row)[np.argsort(before[row,0]-after[row,0], kind='stable')]
        at[row,0] = np.cumsum(size[row,0])-size[row,0]
        at[row,1] = height
        height += int(size[row,1].max())
    return at, height


def windows(low, high, origin, end, width, height, gutter=2):
    """Pack the windows low..high of charts that reach from origin to end. Returns low, high, their new corners, rows.

    The faces stay whole, as a cut would shift them against the surfaces that lie millimetres behind. The hidden
    rest of a face runs across its neighbours in the atlas. A chart that would leave the atlas there keeps more.
    """
    low, high = low.copy(), high.copy()
    while True:
        at, rows = shelves(high-low+2*gutter, width, low-origin, end-high)
        start, stop = at+gutter-(low-origin), at+gutter+(end-low)
        under, over = start < 0, stop > (width, max(height, rows))
        if not (under | over).any():
            return low, high, at+gutter, rows
        low, high = np.where(under, origin, low), np.where(over, end, high)


def needed(captures, blocks, block, resolution, levels, full):
    """Texels per metre that keep the detail of each visible block. 0 where nothing is ever seen."""
    # Blender's Python, which bakes with this module as well, does not have it.
    from PIL import Image, ImageChops, ImageFilter

    want = np.where(blocks, float(full), 0.)
    side = captures[0].width

    def share(texels):
        cells = np.zeros([n*block for n in blocks.shape], np.float32)
        cells[:side,:side] = texels
        return cells.reshape(blocks.shape[0], block, blocks.shape[1], block).mean(axis=(1,3))

    solid = None
    for image in captures:
        # The edges of the ground itself follow its mesh, not the picture.
        a = np.asarray(image.getchannel('A').filter(ImageFilter.MinFilter(7))) > 250
        solid = a if solid is None else solid & a
    for level in sorted(levels, reverse=True):
        gone = np.zeros(solid.shape, np.uint8)
        for image in captures:
            color = image.convert('RGB')
            small = color.resize([round(n*level/resolution) for n in color.size], Image.Resampling.LANCZOS)
            soft = small.resize(color.size, Image.Resampling.BILINEAR)
            gone = np.maximum(gone, np.asarray(ImageChops.difference(soft, color)).max(axis=2))
        gone = gone*solid
        # Neither a line or a kerb may blur, nor the grain of a lawn disappear.
        fine = (share(gone > 11) <= .006) & (share(gone) <= 1.7)
        # Only step down while the finer level was good enough as well.
        want[blocks & fine & (want == full)] = level
        full = level
    return want


def tiles(want, block, side, resolution, *, cell=3, idle=5., gutter=8, each=2500):
    """Cut a capture into rectangles, each with the texels per metre of its most demanding block.

    Finds the cheapest way to cut it from edge to edge again and again, on a grid of `cell` blocks. A piece costs
    its texels with the gutter around them, and `each` for the triangles that the cuts add.
    Returns ((x,y,u,v), density) in pixels of the capture.
    """
    n = -(-len(want)//cell)
    grid = np.zeros((n*cell,)*2)
    grid[:len(want),:len(want)] = want
    grid = grid.reshape(n,cell,n,cell).max(axis=(1,3))
    metres = cell*block/resolution
    # dense[h,w][y,x] is the largest demand in the rectangle of h by w cells at y,x. best holds its lowest cost.
    dense, best = {}, {}
    for h in range(1, n+1):
        for w in range(1, n+1):
            if h == 1 and w == 1:
                top = grid
            elif w > 1:
                top = np.maximum(dense[h,w-1][:,:-1], dense[h,1][:,w-1:])
            else:
                top = np.maximum(dense[h-1,1][:-1], grid[h-1:])
            dense[h,w] = top
            d = np.where(top > 0, top, idle)*metres
            low = (h*d+gutter)*(w*d+gutter)+each
            for k in range(1, h):
                low = np.minimum(low, best[k,w][:n-h+1]+best[h-k,w][k:])
            for k in range(1, w):
                low = np.minimum(low, best[h,k][:,:n-w+1]+best[h,w-k][:,k:])
            best[h,w] = low
    found, todo = [], [(0,0,n,n)]
    while todo:
        y,x,h,w = todo.pop()
        low = best[h,w][y,x]
        cut = next(((k,0) for k in range(1,h) if best[k,w][y,x]+best[h-k,w][y+k,x] <= low+1e-6), None) or next(
            ((0,k) for k in range(1,w) if best[h,k][y,x]+best[h,w-k][y,x+k] <= low+1e-6), None)
        if cut is None:
            size = cell*block
            found.append(((x*size, y*size, min(side,(x+w)*size), min(side,(y+h)*size)),
                          float(dense[h,w][y,x]) or idle))
        elif cut[0]:
            todo += [(y,x,cut[0],w), (y+cut[0],x,h-cut[0],w)]
        else:
            todo += [(y,x,h,cut[1]), (y,x+cut[1],h,w-cut[1])]
    return found


def pieces(used, cell, gutter, each=300., most=1400):
    """Cut a grid of cells into rectangles around everything that is used, and leave the gaps between them out.

    used: (rows,columns) cells, cell: width and height of one in texels, gutter: texels lost around every piece.
    Finds the cheapest way to cut from edge to edge again and again. `each` pays for the seam of a piece.
    Returns (left,top,right,bottom) in cells.
    """
    group = 1
    while -(-used.shape[0]//group)*-(-used.shape[1]//group) > most:
        group += 1
    rows, columns = (-(-n//group) for n in used.shape)
    grid = np.zeros((rows*group, columns*group), bool)
    grid[:used.shape[0],:used.shape[1]] = used
    grid = grid.reshape(rows,group,columns,group).any(axis=(1,3))
    total = np.pad(np.cumsum(np.cumsum(grid, axis=0), axis=1), ((1,0),(1,0)))
    across, down = cell[0]*group, cell[1]*group
    best = {}
    for h in range(1, rows+1):
        for w in range(1, columns+1):
            full = total[h:,w:]-total[:-h,w:]-total[h:,:-w]+total[:-h,:-w] > 0
            low = np.where(full, (h*down+gutter)*(w*across+gutter)+each, 0.)
            for k in range(1, h):
                low = np.minimum(low, best[k,w][:rows-h+1]+best[h-k,w][k:])
            for k in range(1, w):
                low = np.minimum(low, best[h,k][:,:columns-w+1]+best[h,w-k][:,k:])
            best[h,w] = low
    found, todo = [], [(0,0,rows,columns)]
    while todo:
        y,x,h,w = todo.pop()
        low = best[h,w][y,x]
        if not low:
            continue
        cut = next(((k,0) for k in range(1,h) if best[k,w][y,x]+best[h-k,w][y+k,x] <= low+1e-6), None) or next(
            ((0,k) for k in range(1,w) if best[h,k][y,x]+best[h,w-k][y,x+k] <= low+1e-6), None)
        if cut is None:
            found.append((x*group, y*group, min(used.shape[1],(x+w)*group), min(used.shape[0],(y+h)*group)))
        elif cut[0]:
            todo += [(y,x,cut[0],w), (y+cut[0],x,h-cut[0],w)]
        else:
            todo += [(y,x,h,cut[1]), (y,x+cut[1],h,w-cut[1])]
    return found


def fit(sizes, width, height, order, rule):
    """Place rectangles into every free corner, in the given order. Returns their corners, or None without room.

    Keeps the list of all the largest free rectangles. rule 0 takes the place that ends highest up, rule 1 the one
    that leaves the narrowest strip beside it.
    """
    free = np.array([[0, 0, width, height]])
    at = np.zeros_like(sizes)
    for i in order:
        w, h = map(int, sizes[i])
        room = free[(free[:,2]-free[:,0] >= w) & (free[:,3]-free[:,1] >= h)]
        if not len(room):
            return None
        if rule:
            spare = room[:,2:]-room[:,:2]-(w,h)
            best = np.lexsort((room[:,1], spare.max(axis=1), spare.min(axis=1)))[0]
        else:
            best = np.lexsort((room[:,0], room[:,1]))[0]
        x, y = map(int, room[best,:2])
        at[i] = x, y
        hit = (free[:,0] < x+w) & (free[:,2] > x) & (free[:,1] < y+h) & (free[:,3] > y)
        cut = np.repeat(free[hit][None], 4, axis=0)
        cut[0,:,2], cut[1,:,0], cut[2,:,3], cut[3,:,1] = x, x+w, y, y+h
        cut = cut.reshape(-1, 4)
        cut = cut[(cut[:,2] > cut[:,0]) & (cut[:,3] > cut[:,1])]
        every = np.unique(np.concatenate((free[~hit], cut)), axis=0)
        # Only keep those that do not lie inside another one.
        inside = ((every[:,None,:2] >= every[None,:,:2]) & (every[:,None,2:] <= every[None,:,2:])).all(axis=2)
        np.fill_diagonal(inside, False)
        free = every[~inside.any(axis=1)]
    return at
