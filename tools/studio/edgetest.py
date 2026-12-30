"""Does a finished model cover the lower edge of the picture? The rule of checkGround in the Android tests, before publishing.

    python tools/studio/edgetest.py bonn ghent      the bake on the stage, else the published version (--app)

On every tab, with the phone tilted into each corner, opaque triangles must cover the lowest row of the frame and the
lower part of both sides. A line ends in ok or says how many of the 72 edges have a bare part and describes the worst:
its share of the edge, the view with its tab and tilt, and where it begins, from -1 to 1. Then the ground in the script
ends too early. barewhere.py says where, nearedge.py can stretch it without a new bake.
"""
import numpy as np

from common import check
from phone import pose, read_mesh
import model_layers as layers

# The coordinate that is fixed on each edge, and where the part begins that has to be covered.
EDGES = ('lower', 1, .999, -.999), ('left', 0, -.999, .15), ('right', 0, .999, .15)


def bare(across, along, at, start):
    """The parts of an edge that no triangle covers, with their begin and end."""
    a, b, c = across.T
    p, q, r = along.T
    ab, ac = (a < at) != (b < at), (a < at) != (c < at)
    use = ab | ac
    a, b, c, p, q, r, ab, ac = (v[use] for v in (a, b, c, p, q, r, ab, ac))
    with np.errstate(all='ignore'):
        on_ab, on_ac, on_bc = p+(q-p)*((at-a)/(b-a)), p+(r-p)*((at-a)/(c-a)), q+(r-q)*((at-b)/(c-b))
    one, two = np.where(ab, on_ab, on_bc), np.where(ac, on_ac, on_bc)
    low, high = np.minimum(one, two), np.maximum(one, two)
    order = np.argsort(low)
    low, high = low[order], np.maximum.accumulate(high[order])
    end = np.maximum(start, np.concatenate(([start], high)))
    following = np.concatenate((low, [.999]))
    holes = (following > end+.002) & (end < .999)
    return np.column_stack((end, np.minimum(following, .999)))[holes].tolist()


def edges(site, base):
    """Every edge that has bare parts: the model, tab, tilt, name of the edge, parts."""
    for wide in (False, True):
        mesh = read_mesh(site, wide, base)
        span, rise, focal, *eye, _, _ = mesh.camera
        triangles = mesh.index[:mesh.solid if wide else mesh.portrait].reshape(-1, 3)
        triangles = triangles[mesh.kind[triangles[:,0]] != layers.SKY]
        travel = np.maximum(0., mesh.kind.astype(float)-512.)/255.
        for tab in range(3):
            for tilt in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                (a, b, g, j), move = pose(mesh, tab, tilt)
                x, d, z = (mesh.points-eye-move).T
                x = x+move[0]*travel
                forward = d*a-x*b
                scale = 2*focal/(forward*g-z*j)
                place = (x*a+d*b)*scale/span, -(forward*j+z*g)*scale/rise
                for name, axis, at, start in EDGES:
                    if parts := bare(place[axis][triangles], place[1-axis][triangles], at, start):
                        yield mesh, tab, tilt, name, parts


def view_name(mesh, tab, tilt):
    return f'{"landscape" if mesh.wide else "portrait"}, tab {tab+1}, tilt {tilt}'


def look(site, base):
    found = [(sum(end-begin for begin, end in parts), name, view_name(mesh, tab, tilt), parts[0][0])
             for mesh, tab, tilt, name, parts in edges(site, base)]
    if not found:
        return ['ok']
    size, name, frame, first = max(found, key=lambda f: f[0])
    return [f'BARE at {len(found)} of 72 edges, worst {size/2:.1%} of the {name} edge, {frame}, from {first:.3f}']


if __name__ == '__main__':
    check(look, __doc__)
