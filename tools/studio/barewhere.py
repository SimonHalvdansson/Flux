"""Where the bare parts of edgetest.py lie: the points of the ground behind both of their ends.

    python tools/studio/barewhere.py bonn           the bake on the stage, else the published version (--app)

A line per bare part: the view with its tab and tilt, the edge, where the part begins and ends (from -1 to 1), and the points
x,d of the scene that are seen there, on ground at 0 m and at 0.3 m. Ground or water in the script has to reach beyond
them. The lines are many, because a part that is bare on one tab is usually bare on the others too.
"""
from common import check
from edgetest import EDGES, edges, view_name
from phone import ground


def look(site, base):
    lines = []
    for mesh, tab, tilt, name, parts in edges(site, base):
        _, axis, at, _ = next(edge for edge in EDGES if edge[0] == name)
        for part in parts:
            places = [[(v+1)/2 for v in ((at, along) if axis == 0 else (along, at))] for along in part]
            points = [' to '.join('{:.2f},{:.2f}'.format(*ground(mesh, *place, height, tab, tilt)) for place in places) for height in (0., .3)]
            lines.append(f'{view_name(mesh, tab, tilt)}, {name} edge from {part[0]:.3f} to {part[1]:.3f}: {points[0]} at 0 m, {points[1]} at 0.3 m')
    return lines or ['ok']


if __name__ == '__main__':
    check(look, __doc__)
