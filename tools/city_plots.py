"""Street planning in camera-local metres. All bearings are in radians."""
from math import atan2, cos, hypot, sin


def fit_plot(width, depth, turn, overhang=.05):
    """Fit a house turned slightly off a street grid, including its eaves.

    The rotated footprint projects to w*cos(a) + d*sin(a) along the
    street and d*cos(a) + w*sin(a) across it. Solve for both dimensions
    together so the corners meet the lot boundaries at the chosen angle.
    """
    c, s = cos(turn), abs(sin(turn))
    if c <= s:
        raise ValueError('Measure the turn relative to the nearest street axis')
    width -= 2*overhang
    depth -= 2*overhang
    w = (width*c-depth*s)/(c*c-s*s)
    d = (depth*c-width*s)/(c*c-s*s)
    if min(w,d) <= 0:
        raise ValueError('The lot is too narrow for this bearing')
    return w, d


class Plots:
    """Reserve oriented footprints before placing buildings and street trees.

    Fixed landmarks can have several overlapping wings. Subsequent plots
    need a clear rectangle, including any projecting eaves or flower beds.
    """
    def __init__(self):
        self.plots = []

    def fits(self, x, d, width, depth, turn=0):
        a,b = width/2,depth/2
        c,s = cos(turn),sin(turn)
        for u,v,w,h,C,S in self.plots:
            dx,dy = u-x,v-d
            if max(abs(dx),abs(dy)) > a+b+w+h:
                continue
            # A separating axis can be perpendicular to any edge of
            # either rectangle. Project both boxes onto all four axes.
            along = abs(c*C+s*S)
            across = abs(s*C-c*S)
            if (abs(c*dx+s*dy) < a+w*along+h*across and
                abs(c*dy-s*dx) < b+h*along+w*across and
                abs(C*dx+S*dy) < w+a*along+b*across and
                abs(C*dy-S*dx) < h+b*along+a*across):
                return False
        return True

    def reserve(self, x, d, width, depth, turn=0, *, fixed=False):
        if not fixed and not self.fits(x,d,width,depth,turn):
            return False
        self.plots.append((x,d,width/2,depth/2,cos(turn),sin(turn)))
        return True

    def walls(self, x, d, radius):
        """Return the direction and distance to each block within reach."""
        for u,v,w,h,c,s in self.plots:
            dx,dy = u-x,v-d
            if max(abs(dx),abs(dy)) > w+h+radius:
                continue
            # Closest point of the rotated footprint, including its corners.
            a,b = c*dx+s*dy,c*dy-s*dx
            a -= min(w,max(-w,a))
            b -= min(h,max(-h,b))
            distance = hypot(a,b)
            if 0 < distance < radius:
                yield (a*c-b*s)/distance, (a*s+b*c)/distance, distance


def prune(points, first, x, y, walls):
    """Shorten growth towards a wall, preserving the open side of the tree."""
    for i in range(first,len(points)):
        u,v,z = points[i]
        dx,dy = u-x,v-y
        scale = 1.
        for nx,ny,limit in walls:
            reach = dx*nx+dy*ny
            if reach > limit*.6:
                # Ease along the branch from full length to just inside
                # the wall. A hard cut would leave a plane of flat leaves.
                length = limit - (.4*limit)**2 / (reach-.2*limit)
                scale = min(scale, length/reach)
        if scale < 1:
            points[i] = (x+dx*scale,y+dy*scale,z)


def tramway(road, wire, path, bands, tracks, height, *, wire_mat='Cast iron', wire_radius=.006):
    """Sweep the paving and contact wires along one alignment.

    Each band is (lateral offset, height, width, material). Mitre at the
    bisector so both edges meet without a step on the outside of a bend.
    The returned offset(station, lateral, z) also locates the wire supports.
    """
    angles = [atan2(v-d, u-x) for (x,d),(u,v) in zip(path,path[1:])]

    def offset(i, t, z):
        x,d = path[i]
        a = angles[max(0, i-1)]
        b = angles[min(i, len(angles)-1)]
        r = t/cos(.5*(a-b))
        return x-r*sin(.5*(a+b)), d+r*cos(.5*(a+b)), z

    for i in range(len(angles)):
        for t,z,w,mat in bands:
            road.face([offset(j,t+s*w*.5,z) for j,s in
                       ((i,-1),(i+1,-1),(i+1,1),(i,1))], mat)
        for t in tracks:
            wire.tube(offset(i,t,height), offset(i+1,t,height), wire_radius, wire_mat, n=4)
    return offset
