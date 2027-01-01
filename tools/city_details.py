"""Local infill and festival details for city scripts, in camera-axis metres."""


def ground_patch(material, across, along, height, *, cells, surface='Road bed', place=None, below=.08):
    """Continue an existing surface under a joint, with the same slope.

    The bounds and height(u, v) use local coordinates. Pass place(u, v)
    to turn them into (x, depth) along a road or river. Bounds are inclusive.
    Use only on dry ground. Keep the patch below its visible neighbours.
    """
    from hillside import grid_mesh, xyz

    nx, ny = cells
    a, b = across
    c, d = along
    if nx < 1 or ny < 1 or b <= a or d <= c or below <= 0:
        raise ValueError('Use increasing bounds, positive cell counts and a positive setback')

    def vertex(i, j):
        u, v = a+(b-a)*i/nx, c+(d-c)*j/ny
        x, depth = place(u, v) if place else (u, v)
        z = height(u, v) if callable(height) else height
        return xyz(x, depth, z-below)

    return grid_mesh(surface, nx, ny, vertex, material)


def festoon(parts, a, b, count, *, sag, cord, radius=.008, flags=(), drop=.23, breeze=.07):
    """Hang a cord between unequal supports. Return evenly spaced attachment points.

    With flags, add folded pennants in the supplied repeating colours.
    With just a cord, use the returned points to hang lamps or flower baskets.
    One continuous curve sets the tangents of both the cord and the cloth.
    """
    from math import hypot, sin

    dx, dy, dz = (end-start for start, end in zip(a, b))
    length = hypot(dx, dy)
    if count < 1 or length <= 0 or sag < 0 or radius <= 0 or drop <= 0:
        raise ValueError('Check the supports, count, sag and cord dimensions')

    def at(t):
        return (a[0]+t*dx, a[1]+t*dy, a[2]+t*dz-4*sag*t*(1-t))

    def drift(point, wind, fall):
        x, y, z = point
        return x-wind*dy/length, y+wind*dx/length, z-fall

    previous = a
    anchors = []
    for i in range(count):
        left, centre, right = (at((i+t)/count) for t in (.14, .5, .86))
        for end in (left, centre, right, at((i+1)/count)):
            parts.tube(previous, end, radius, cord, n=4)
            previous = end
        anchors.append(centre)
        if flags:
            cloth = flags[i % len(flags)]
            tip = drift(centre, breeze*(1+.24*sin(i*1.7)), drop)
            fold = drift(centre, breeze*.52+drop*.072, drop*.43)
            parts.face((left, centre, fold), cloth)
            parts.face((centre, right, fold), cloth)
            parts.face((right, tip, fold), cloth)
            parts.face((tip, left, fold), cloth)
    return anchors
