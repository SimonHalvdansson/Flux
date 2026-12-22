"""Joinery, garden planting and roofing for the three country houses.

The builder coordinates are metres, looking along +d. Each façade can have
its own axes. Keep objects grouped by the surface they belong to so the same
geometry works in Blender, the studio and the two mobile renderers.
"""
from math import atan2, cos, exp, floor, pi, radians, sin, sqrt
from random import Random
from mathutils import Vector
from hillside import (aim_camera, color, foliage, focus, grid_mesh, group, key,
                      lamp, material, mesh, moments, sc, surface, TreeSpan, xyz)


def camera(distance, angle, target, center=0.):
    a = radians(angle)
    aim_camera(xyz(center, -distance*cos(a), target + distance*sin(a)), angle, 400)
    for layer in sc.objects:
        if layer.name.startswith('Valley '):
            layer.parent = sc.objects['Sun and sky']
    sc['orbit_target'] = tuple(xyz(center, 0, target))
    group('10  •  Country house and gardens')
    palette()


def palette():
    surface('Old plaster', 'ffebc7', texture=('d6b188', (2.5, 2.5, 3.), .016))
    surface('Cottage cream', 'f9e8bc', texture=('c9a77b', (5, 5, 5), .014))
    surface('Wall shadow', '654538', texture=('412c26', (5, 5, 4), .017))
    surface('Walnut', '76402a', texture=('321e1b', (2, 4, 14), .009))
    surface('Summer oak', 'b17a47', texture=('674126', (11, 11, 2), .009))
    surface('Chestnut', '60331c', texture=('291911', (15, 16, 2), .007))
    surface('Sage', '708052', texture=('394e38', (11, 10, 2), .007))
    surface('Shutter rails', '889060', texture=('50613e', (5, 7, 3), .006))
    surface('Dry lime', 'ead3aa', texture=('b39575', (6, 9, 6), .012))
    surface('Coursed stone', 'c39d75', texture=('97745c', (7, 8, 9), .026))
    surface('Carrara', 'fff3de', texture=('d3ba9d', (8, 7, 4), .008))
    surface('Carmine pot', 'c5744e', texture=('93482d', (7, 6, 5), .016))
    surface('Flowerpot rim', 'df9262', texture=('b76140', (4, 6, 8), .013))
    surface('Soft clay', 'd69162', texture=('92482c', (7, 7, 8), .011))
    surface('Potting soil', '372619', texture=('281912', (14, 14, 7), .024))
    surface('Wrought iron', '24211e', .38, .53, ('513932', (5, 6, 7), .003))
    surface('Weathered copper', '865844', .39, .63, ('4f3022', (3, 5, 2), .004))
    surface('Brasswork', 'cc8a39', .29, .74)
    surface('Lamplight', 'ffdf98', .28, glow=3.7)
    surface('Lit shade', 'ffdd96', .34, glow=1.44)
    # Vary both the light and the reflection between individual rooms.
    for i, (tone, shade, glow) in enumerate((
        ('ffc471', 'd36527', 2.13), ('ffa339', 'bd521e', 1.45),
        ('ecaa5a', '93411a', .95), ('b77649', '523229', .37),
        ('858899', '372d29', 0.), ('6e6561', '382e30', 0.),
    )):
        mat = surface('Window light %d' % i, tone, .23, .18, (shade, (6, 6, 1.8), .001))
        if glow:
            tree = mat.node_tree
            bs = tree.nodes['Principled BSDF']
            tree.links.remove(bs.inputs['Base Color'].links[0])
            bs.inputs['Base Color'].default_value = color('322229')
            tree.links.new(tree.nodes['Color Ramp'].outputs[0], bs.inputs['Emission Color'])
            # Let the glass pick up the midday sky, then reveal the interior.
            for frame, phase in moments:
                amount = {'night': 1.13, 'dusk': 1., 'evening': .92, 'dawn': .57, 'day': .04}[phase]
                key(bs.inputs['Emission Strength'], 'default_value', glow*amount, frame)
    for keyname, tone, gain in [('Linen', 'd89c65', .36), ('Voile', 'f8d3ac', .62),
                                ('Tapestry', 'b97e4b', .21), ('Muslin', 'c4ac90', .05)]:
        surface(keyname, tone, texture=('98623f', (12, 11, 1), .002), glow=gain)
    for i, (base, dark) in enumerate((
        ('bf5733', '8d3926'), ('b54b29', '853a2b'), ('d07744', '9b4023'),
        ('d6834d', 'aa4c2d'), ('ad562e', '793321'), ('e59256', 'b35834'),
    )):
        surface('Oven tile %d' % i, base, .59, texture=(dark, (6, 6, 5), .016))
    surface('Branch', '735131', texture=('35271d', (14, 16, 2), .045))
    surface('Aged limb', '8d7150', texture=('433428', (14, 12, 2), .04))
    for keyname, tones in {
        'Lime': ('365023', '58742c', '758b2e', '91a536', 'a7b741'),
        'Vine': ('3c5628', '557020', '789120', '9aaa2f', 'b7bd45'),
        'Olive': ('425237', '59653a', '7d895e', '97a476', 'bab889'),
        'Cypress': ('172e21', '223f24', '365227', '445c2c', '69743b'),
        'Herbs': ('234120', '395722', '4e672e', '779438', '91ad54'),
    }.items():
        for i, tone in enumerate(tones):
            foliage(keyname + ' leaf %d' % i, tone, (tones[max(0, i-1)], (8, 9, 8), .023))
    for kind, shades in {
        'Poppy': ('a20c16', 'df1818', 'f43819', 'fe6838'),
        'Rose': ('b23863', 'd04d75', 'ec799f', 'fbb8bf'),
        'Lilac': ('65378d', '9354c2', 'b37cd8', 'dfb8f7'),
        'Blossom': ('c99078', 'f5cd8f', 'fff8da', 'fff9e6'),
    }.items():
        for i, tone in enumerate(shades):
            surface(kind + ' petal %d' % i, tone, .58)


def haze(names, begin, far, strength):
    """Fade distant fields and tree lines through five colours of valley air."""
    for name in names:
        tree = material(name).node_tree
        depth = tree.nodes.new('ShaderNodeVectorMath')
        depth.operation = 'DOT_PRODUCT'
        depth.inputs[1].default_value = xyz(0, 1, 0)
        tree.links.new(tree.nodes.new('ShaderNodeNewGeometry').outputs['Position'], depth.inputs[0])
        fade = tree.nodes.new('ShaderNodeMapRange')
        fade.interpolation_type = 'SMOOTHSTEP'
        fade.inputs['From Min'].default_value = begin
        fade.inputs['From Max'].default_value = far
        fade.inputs['To Max'].default_value = strength
        tree.links.new(depth.outputs['Value'], fade.inputs[0])
        mist = tree.nodes.new('ShaderNodeEmission')
        for f, phase in moments:
            tint = {'dawn': 'efb8ae', 'day': 'c8dcf7', 'evening': 'f6c5ae',
                    'dusk': 'a77995', 'night': '394877'}[phase]
            key(mist.inputs[0], 'default_value', color(tint), f)
        mix = tree.nodes.new('ShaderNodeMixShader')
        output = tree.nodes['Material Output'].inputs['Surface']
        tree.links.new(fade.outputs[0], mix.inputs[0])
        tree.links.new(output.links[0].from_socket, mix.inputs[1])
        tree.links.new(mist.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], output)


class Parts:
    """One indexed mesh per object, even for many pieces of stone or joinery."""
    def __init__(self):
        self.points, self.faces, self.slots = [], [], []
        self.materials = {}
        self.crown_faces = []

    def add(self, points, faces, mat):
        start = len(self.points)
        self.points.extend(points)
        self.faces.extend(tuple(start + i for i in face) for face in faces)
        idx = self.materials.setdefault(mat, len(self.materials))
        self.slots.extend([idx]*len(faces))

    def face(self, points, mat):
        start = len(self.points)
        self.points.extend(points)
        self.faces.append(tuple(range(start, len(self.points))))
        self.slots.append(self.materials.setdefault(mat, len(self.materials)))


_parts = {}


def finish():
    for name in list(_parts):
        part = _parts.pop(name)
        if not part.faces:
            continue
        smooth = name.startswith(('Crown clusters', 'Valley • orchards'))
        ob = mesh(name, part.points, part.faces, list(part.materials), smooth, part.slots)
        TreeSpan.save(ob, part.crown_faces)
        # The mobile fallback uses a motion mask. Keep the custom crowns
        # at the same amplitude as the trees in the city kit.
        if sc.get('city_view') and name.startswith('Crown clusters'):
            ob['breeze'] = .36


_box = ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4),
        (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6))
_rings = {}


def ring(n):
    if n not in _rings:
        _rings[n] = [(cos(i*2*pi/n), sin(i*2*pi/n)) for i in range(n)]
    return _rings[n]


class Frame:
    """Right, inward and upward axes. A façade looks towards negative depth."""
    def __init__(self, name, x=0., d=0., z=0., turn=0.):
        self.origin = xyz(x, d, z)
        a = radians(turn)
        self.x, self.d, self.z = xyz(cos(a), sin(a), 0), xyz(-sin(a), cos(a), 0), xyz(0, 0, 1)
        self.parts = _parts.setdefault(name, Parts())

    def p(self, x, d, z):
        return self.origin + x*self.x + d*self.d + z*self.z

    def child(self, x=0., d=0., z=0., turn=0., name=None):
        other = Frame.__new__(Frame)
        a = radians(turn)
        other.origin = self.p(x, d, z)
        other.x = self.x*cos(a) + self.d*sin(a)
        other.d = self.d*cos(a) - self.x*sin(a)
        other.z = self.z
        other.parts = self.parts if name is None else _parts.setdefault(name, Parts())
        return other

    def light(self, name, at, watts, radius, tone='ffbc71', toward=None):
        lamp(name, self.p(*at), watts, radius, tone, self.p(*toward) if toward else None)

    def face(self, points, mat):
        self.parts.face((self.p(*p) for p in points), mat)

    def finish_crown(self, first):
        """Group the faces of one whole tree when splitting a shared mesh into rows."""
        self.parts.crown_faces.append((first, len(self.parts.faces), self.origin))

    def shape(self, points, faces, mat):
        self.parts.add((self.p(*v) for v in points), faces, mat)

    def box(self, x, d, z, w, length, h, mat):
        center = self.p(x, d, z)
        a, b, c = self.x*(w*.5), self.d*(length*.5), self.z*(h*.5)
        self.parts.add((center+i+j+k for k in (-c, c) for j in (-b, b) for i in (-a, a)), _box, mat)

    def beam(self, a, b, width, depth, mat):
        """Rectangular timber in the plane of a wall or a gable."""
        p, q = self.p(*a), self.p(*b)
        across = self.d.cross(q-p).normalized()*(width*.5)
        normal = self.d*(depth*.5)
        self.parts.add((end+i+j for end in (p, q) for j in (-normal, normal)
                        for i in (-across, across)), _box, mat)

    def tube(self, a, b, radius, mat, end=None, n=7):
        p, q = self.p(*a), self.p(*b)
        along = (q-p).normalized()
        side = along.cross(self.d if abs(along.dot(self.z)) > .72 else self.z).normalized()
        other = along.cross(side)
        r = radius if end is None else end
        v = [base + (ca*side + sa*other)*w for base, w in ((p, radius), (q, r))
             for ca, sa in ring(n)]
        faces = [(i, (i+1)%n, n+(i+1)%n, n+i) for i in range(n)]
        faces += [tuple(reversed(range(n))), tuple(range(n, 2*n))]
        self.parts.add(v, faces, mat)

    def line(self, points, radius, mat, n=6):
        for a, b in zip(points, points[1:]):
            self.tube(a, b, radius, mat, n=n)

    def lump(self, x, d, z, rx, rd, rz, mat, rng=None, n=7, bands=3):
        """An irregular crown, flower, or smooth turned knob when rng is omitted."""
        verts = [(x, d, z-rz)]
        faces = []
        for j in range(1, bands):
            a = pi*(j/bands - .5)
            for i, (ca, sa) in enumerate(ring(n)):
                f = rng.uniform(.81, 1.18) if rng else 1.
                verts.append((x+ca*rx*cos(a)*f, d+sa*rd*cos(a)*f, z+rz*sin(a)*f))
                k, t = 1+(j-1)*n+i, 1+(j-1)*n+(i+1)%n
                faces.append((0, t, k) if j == 1 else (k-n, t-n, t, k))
        end = len(verts)
        verts.append((x, d, z+rz))
        faces += [(end-n+i, end-n+(i+1)%n, end) for i in range(n)]
        self.shape(verts, faces, mat)

    def spray(self, x, d, z, rx, rd, rz, mat, rng, n=6, *, close=False, shades=None):
        """Break up a broadleaf crown with sprays growing out of a shaded core."""
        if shades is None:
            family, tone = mat.rsplit(' ', 1)
            tone = int(tone)
            shades = [f'{family} {i}' for i in range(7)]
        else:
            tone = shades.index(mat)
        # Keep the original number of random draws for the scaffold so
        # subsequent trees, pedestrians and lights stay where they were.
        self.lump(x,d,z,.76*rx,.76*rd,.73*rz,shades[max(0,tone-1)],rng,n=n)
        detail = Random(round(7907*x+3823*d+9973*z+6551*rx))
        start = detail.uniform(0, 2*pi)
        count = 38 if close else 17
        for i in range(count):
            a = start + i*2.39996
            v = 2*(i+detail.uniform(.1,.9))/count-1
            r = detail.uniform(.60,.88)
            u = r*sqrt(1-v*v)
            base = x+rx*u*cos(a), d+rd*u*sin(a), z+rz*v*r
            # Loose fans of tilted leaves. The palest new growth sits
            # on top, with gaps through to the darker inner branches.
            hue = tone + round(1.42*v) + detail.choice((-1,0,0,1))
            for j in (-1,0,1):
                length = rx*detail.uniform(.22,.44)
                rise = rz*(v*.31+detail.uniform(-.24,.19))
                shade = max(0,min(len(shades)-1,hue+int(j==0)))
                leaf(self,base,length,.44*length,a+j*.95,rise,shades[shade])

    def prism(self, outline, d, depth, mat):
        """Extrude an anticlockwise outline in the local wall plane."""
        n = len(outline)
        v = [(x, y, z) for y in (d, d+depth) for x, z in outline]
        faces = [tuple(range(n)), tuple(reversed(range(n, 2*n)))]
        faces += [(i, n+i, n+(i+1)%n, (i+1)%n) for i in range(n)]
        self.shape(v, faces, mat)


def wall(f, width, height, openings, mat, depth=.22):
    """Lay solid courses between real apertures, including the reveals."""
    levels = sorted({0., height, *(z for _, z, _, _ in openings),
                     *(z+h for _, z, _, h in openings)})
    for a, b in zip(levels, levels[1:]):
        if b-a < .001:
            continue
        left = -width/2
        gaps = sorted((x-w/2, x+w/2) for x, z, w, h in openings if z <= a and z+h >= b)
        for right, back in gaps + [(width/2, width/2)]:
            if right-left > .001:
                f.box((right+left)/2, depth/2, (a+b)/2, right-left, depth, b-a, mat)
            left = back


def shutter(f, x, z, w, h, mat='Sage', slats=True):
    f.box(x, -.071, z, w, .061, h, mat)
    border = min(.057, w*.16)
    trim = 'Shutter rails' if mat == 'Sage' else mat
    for sign in (-1, 1):
        f.box(x+sign*(w-border)/2, -.106, z, border, .044, h, trim)
        f.box(x, -.107, z+sign*(h-border)/2, w, .042, border, trim)
    f.box(x, -.109, z, w, .038, .059, trim)
    if slats:
        count = max(3, round(h/.089))
        for i in range(count):
            top = z + (i+.87)*h/count - h/2
            f.face([(x-w/2+border, -.133, top-.064), (x+w/2-border, -.133, top-.064),
                    (x+w/2-border, -.104, top), (x-w/2+border, -.104, top)], mat)
        for dz in (-.35*h, .35*h):
            f.box(x, -.135, z+dz, .71*w, .023, .032, 'Wrought iron')


def window(f, rect, light, frame='Walnut', case='Dry lime', shutters=None, bars=(2, 3),
           shade=0, boxes=None, simple=False, sill=True):
    x, z, w, h = rect
    a = f.child(x, 0, z)
    a.box(0, .18, h/2, w+.012, .04, h+.012, 'Window light %d' % light)
    if not simple:
        # Drawn-back curtains of varying fullness. Their folds sit behind the sash.
        for side in (-1, 1):
            pull = (.093 + .036*sin(4.3*x+side+z))*w
            for j in range(4):
                outer = side*(w*.5-j*pull*.34)
                inner = outer-side*pull*.36
                cloth = 'Muslin' if light >= 4 else ('Linen' if j%2 == 0 else 'Voile')
                a.face([(outer, .123, .036), (inner, .137, .036), (inner-side*.044, .137, h-.027),
                        (outer-side*.044, .123, h-.027)], cloth)
        if shade:
            a.box(0, .103, h*(1-shade/2), w, .023, h*shade, 'Tapestry' if light<4 else 'Muslin')
        if light in (0, 1):
            # Table lamp, off-centre so it remains visible past the central stile.
            k = .218*w if x < 0 else -.218*w
            a.tube((k, .104, .034), (k, .104, h*.388), .018, 'Brasswork')
            a.tube((k, .106, h*.37), (k, .106, h*.486), .133, 'Lit shade', .078, 9)
    for side in (-1, 1):
        a.box(side*(w/2-.039), .043, h/2, .078, .118, h, frame)
        a.box(0, .043, h/2+side*(h/2-.034), w, .118, .068, frame)
        if case:
            a.box(side*(w/2+.063), -.018, h/2, .126, .092, h+.15, case)
        if shutters:
            sw = min(.534, w*.385)
            a.child(d=-.04 if case else 0).box(side*(w/2+.012), -.06, h/2, .028, .04, h, 'Wrought iron')
            shutter(a, side*(w/2+sw/2+(.14 if case else .035)), h/2, sw, h, shutters, not simple)
    if case:
        a.box(0, -.035, h+.068, w+.31, .142, .139, case)
    if sill:
        a.box(0, -.07, -.058, w+.34, .243, .116, case or 'Summer oak')
    for j in range(1, bars[0]):
        a.box(w*(j/bars[0]-.5), .054, h*.5, .05 if j*2==bars[0] else .032, .063, h, frame)
    for j in range(1, bars[1]):
        a.box(0, .057, h*j/bars[1], w, .057, .038 if j<bars[1]-1 else .047, frame)
    if boxes:
        planter(a, *boxes, width=.9*w)


def pot(f, x, d, z, size, mat='Carmine pot'):
    a = f.child(x, d, z)
    a.tube((0, 0, 0), (0, 0, .92*size), .316*size, mat, .497*size, 12)
    a.tube((0, 0, .828*size), (0, 0, size), .531*size, 'Flowerpot rim', n=12)
    a.tube((0, 0, .98*size), (0, 0, 1.009*size), .46*size, 'Potting soil', n=12)
    return a.child(z=size)


def leaf(f, p, length, width, angle, rise, mat):
    ca, sa = cos(angle), sin(angle)
    x, d, z = p
    t = (x + .53*length*ca, d + .53*length*sa, z + rise*.58 + .24*width)
    roll = sin(21.7*angle+2.3*x-1.64*z)
    si, co = -sa*width*cos(roll), ca*width*cos(roll)
    f.face([p, (t[0]-si, t[1]-co, t[2]-width*roll), (x+length*ca, d+length*sa, z+rise),
            (t[0]+si, t[1]+co, t[2]+width*roll)], mat)


def flower_cluster(f, x, d, z, size, rng, kind='Poppy', count=9):
    a = f.child(x, d, z)
    a.lump(0, .03, size*.16, size*.78, size*.64, size*.526, 'Herbs leaf 1', rng)
    for i in range(count*3):
        p = (size*rng.uniform(-.52, .52), size*rng.uniform(-.38, .38), size*rng.uniform(-.13, .38))
        leaf(a, p, rng.uniform(.32, .79)*size, rng.uniform(.1, .31)*size, rng.uniform(0, 2*pi),
             rng.uniform(-.35, .56)*size, 'Herbs leaf %d' % rng.randrange(4))
    for i in range(count):
        px, pd = size*rng.uniform(-.71, .71), size*rng.uniform(-.74, .6)
        h = rng.uniform(.26, .84)*size
        a.face([(px-.013, pd, -.02), (px+.013, pd, -.02), (px, pd, h)], 'Herbs leaf 1')
        radius = rng.uniform(.172, .297)*size
        a.lump(px, pd, h, radius, radius, .9*radius, kind + ' petal %d' % rng.randrange(4),
               rng, 5, 2)


def planter(f, rng, kind='Poppy', width=1.12):
    f.box(0, -.212, .002, width, .296, .196, 'Carmine pot')
    f.box(0, -.213, .091, width+.04, .326, .055, 'Flowerpot rim')
    bed = f.child(name='Sedum & catmint • window boxes')
    for j in range(4):
        flower_cluster(bed, width*(j-1.5)/4, -.335, .157, rng.uniform(.267, .319), rng, kind, 13)


def arch_stones(f, radius, thickness, depth, colors, divisions=15, inset=-.128):
    """Spring point at the local origin. Each voussoir is a separate wedge."""
    for i in range(divisions):
        a, b = pi*(i+.018)/divisions, pi*(i+.982)/divisions
        crown = i*2 == divisions-1
        outer = radius + thickness + (.054 if crown else 0)
        outline = [(r*cos(t), r*sin(t)) for r, t in
                   ((radius, a), (outer, a), (outer, b), (radius, b))]
        f.prism(outline, inset-(.033 if crown else 0), depth, colors[i%len(colors)])


def coping(f, a, b, radius, rng, length=.43):
    """Curved overlapping ridge caps following a hip or the crest."""
    p, q = Vector(a), Vector(b)
    direction = (q-p).normalized()
    side = Vector((direction.y, -direction.x, 0)).normalized()
    up = side.cross(direction)
    count = max(1, round((q-p).length/length))
    for i in range(count):
        verts = []
        for base, r in ((p.lerp(q, i/count), radius), (p.lerp(q, (i+1.058)/count), radius*.89)):
            for j in range(7):
                angle = j*pi/6
                verts.append(base + side*(r*cos(angle)) + up*(r*sin(angle)))
        faces = [(j, j+1, j+8, j+7) for j in range(6)]
        faces += [tuple(range(7)), tuple(range(13, 6, -1))]
        f.shape(verts, faces, 'Oven tile %d' % rng.choice((2, 3, 5)))


def pantiles(f, width, run, rise, rng, hip=True, spacing=.279, simple=False, courses=None):
    """Barrel tiles laid from a straight eave up to a ridge, trimmed at the hips."""
    end = width*.5 - (run if hip else 0.)
    face = [(-width*.5, 0, 0), (width*.5, 0, 0), (end, run, rise)]
    if end > .0001:
        face.append((-end, run, rise))
    f.face(face, 'Oven tile 4')
    f.box(0, .019, -.066, width, .136, .147, 'Walnut')
    f.box(0, -.032, -.041, width+.037, .088, .087, 'Weathered copper')
    if simple:
        return
    length = sqrt(run*run+rise*rise)
    count = courses or max(1, round(length/.403))
    columns = max(1, round(width/spacing))
    step = width/columns
    for k in range(count):
        front, back = k/count, (k+1.03)/count
        limit = width*.5-(run*front if hip else 0.)
        for j in range(columns):
            x = step*j-width*.5
            if x >= limit or x+step <= -limit:
                continue
            mat = 'Oven tile %d' % rng.choice((0, 1, 2, 2, 3, 4, 5))
            verts, faces = [], []
            # The roll stands clear of the clay trough. Its thicker front
            # lip casts the little transverse shadow between two courses.
            for t, height in ((front, .027), (back, .004)):
                edge = max(.001, width*.5-(run*t if hip else 0.))
                for u, bulge in ((0., 0.), (.127, .226), (.37, .31), (.597, .226), (.75, 0.), (1., 0.)):
                    verts.append((min(edge, max(-edge, x+u*step)), t*run, t*rise+height+step*bulge))
            faces.extend((i, i+1, i+7, i+6) for i in range(5))
            if k == 0:
                faces.append((5, 4, 3, 2, 1, 0))
            f.shape(verts, faces, mat)


def hip_roof(f, width, length, rise, rng, simple=False, spacing=.279):
    """A hipped roof with open eaves, a visible soffit and round cappings."""
    if width < length:
        f, width, length = f.child(turn=90), length, width
    f.box(0, 0, -.118, width-.08, length-.08, .114, 'Chestnut')
    half = length*.5
    ridge = width*.5-half
    for x, d, turn, span in ((0, -half, 0, width), (width*.5, 0, 90, length),
                             (0, half, 180, width), (-width*.5, 0, -90, length)):
        pantiles(f.child(x, d, 0, turn), span, half, rise, rng, spacing=spacing, simple=simple)
    if simple:
        return
    for side in (-1, 1):
        for end in (-1, 1):
            coping(f, (end*width*.5, side*half, .04), (end*ridge, 0, rise+.029), .149, rng)
    if ridge > .04:
        coping(f, (-ridge-.055, 0, rise+.042), (ridge+.055, 0, rise+.042), .153, rng)


def chimney(f, height, mat, roof=True):
    f.box(0, 0, height*.5, .775, .64, height, mat)
    f.box(0, 0, height-.062, .86, .73, .124, mat)
    for y in (-.251, .251):
        for x in (-.311, -.105, .105, .311):
            f.box(x, y, height+.143, .086, .108, .314, 'Soft clay')
    f.box(0, 0, height+.315, .923, .787, .09, mat)
    if roof:
        for s in (-1, 1):
            f.prism([(-.48, height+.36), (.48, height+.36), (0, height+.632)],
                    .325*s-.055, .11, 'Dry lime')
            for j in range(6):
                f.tube((s*.551, j*.153-.382, height+.344), (0, j*.153-.382, height+.646),
                       .089, 'Oven tile %d' % ((j+2)%5), n=8)


def laying_course(f, x0, x1, d, z, depth, height, avg, colors, rng, joint=.016):
    count = max(1, round((x1-x0)/avg))
    left = x0
    for i in range(count):
        right = x1 if i == count-1 else x0 + (x1-x0)*(i+rng.uniform(.82, 1.18))/count
        f.box((left+right)*.5, d+rng.uniform(-.009, .009), z, right-left-joint,
              depth, height-joint, rng.choice(colors))
        left = right


def terrace(f, width, length, height, rng, colors=('Dry lime', 'Coursed stone')):
    f.box(0, 0, -height/2-.012, width-.084, length-.103, height-.024, 'Wall shadow')
    for i in range(4):
        face = f.child(turn=i*90)
        w, offset = (width, length/2) if i%2 == 0 else (length, width/2)
        n = max(1, round(height/.25))
        for j in range(n):
            laying_course(face, -w/2, w/2, -offset+.059, -height*(j+.5)/n,
                          .12, height/n, .5 if j%2 else .6, colors, rng)
    f.box(0, 0, .032, width+.066, length+.064, .073, 'Dry lime')


def bough(f, points, r0, r1, mat='Branch'):
    radii = [r0+(r1-r0)*i/(len(points)-1) for i in range(len(points))]
    for a, b, r, s in zip(points, points[1:], radii, radii[1:]):
        v = (b-a).normalized()
        f.tube(a-v*(.34*r), b+v*(.34*s), r, mat, s, 7)


def leafy_crown(f, center, w, h, rng, kind, count):
    """Rounded masses interleaved with sprays of distinct leaves at the silhouette."""
    a = f.child(*center)
    shades = [kind+' leaf %d' % j for j in range(5)]
    a.lump(0, 0, -.036*h, .877*w, .804*w, h*.87, shades[rng.choice((0, 1, 1, 2))], rng, 8, 5)
    for j in range(count):
        theta = rng.random()*pi*2
        v = rng.uniform(-1., 1.)
        r = sqrt(1-v*v)*rng.uniform(.78, 1.09)*w
        x, d, z = r*cos(theta), .89*r*sin(theta), v*h
        size = w*rng.uniform(.154, .344)
        for k in range(3):
            shade = min(4, max(0, int(1.6 + 1.25*v + rng.uniform(-1., 2.))))
            leaf(a, (x, d, z), size, size*(.23 if kind=='Olive' else .521),
                 theta+rng.uniform(-1.46, 1.46), size*rng.uniform(-1.17, 1.04), shades[shade])


def street_linden(f, h, r, rng, close=False, *, name):
    """Multi-stemmed street trees, the high edge catching the last of the light."""
    crown = f.child(name='Crown clusters • '+name)
    birch = rng.random()<.29
    bark = 'Zinc' if birch else 'Oak'
    lean = (rng.uniform(-.149,.172),rng.uniform(-.142,.186),h*.612)
    fork = (lean[0]*.746,lean[1]*.746,h*.409)
    f.tube((.0,.0,-.117),fork,h*.037,bark,h*.024,n=6)
    crown.tube(fork,lean,h*.024,bark,h*.016,n=6)
    count = 15 if close else 9
    summer = rng.choice((0,0,1,1,2))
    start = rng.random()*2.*pi
    for i in range(count):
        t = (i+.5)/count
        a = start+i*2.399
        radius = rng.uniform(.474,.841)*r*(1.-.617*t)
        x = lean[0]+radius*cos(a)
        d = lean[1]+radius*sin(a)
        z = h*(.504+.413*t)+rng.uniform(-.053,.054)
        size = rng.uniform(.431,.761)*r*(1.-.293*t)
        if t<.497:
            crown.tube(fork,(x,d,z),.021*h,bark,.008*h,n=5)
        tone = min(6,summer+int(2.841*t)+rng.randint(0,2))
        mat = ('Birch' if birch else 'Lime')+' leaf %d'%tone
        crown.spray(x,d,z,size,.869*size,1.049*size,mat,rng,close=close)
        if close:
            for j in range(10):
                q = a+j*2.393
                p = (x+size*.761*cos(q),d+size*.713*sin(q),z+rng.uniform(-.141,.127))
                leaf(crown,p,rng.uniform(.107,.174),.049,q,rng.uniform(-.173,.096),mat)


def broadleaf(root, height, rng, kind='Lime', spread=1., bloom=None, detailed=True):
    """Open, crooked scaffold limbs bearing separate, irregular clumps of foliage."""
    olive = kind == 'Olive'
    bark = 'Aged limb' if olive else 'Branch'
    crown = root.child(name='Crown clusters • '+kind)
    small = crown.child(name='Crown clusters • twigs')
    h = height
    r = h*(.043 if olive else .021)
    bottom = Vector((0, 0, -.05))
    lean = Vector((rng.uniform(-.065, .065), rng.uniform(-.042, .042), .24 if olive else .322))*h
    elbow = lean*.53+Vector((.023*h, -.019*h, 0))
    bough(root, [bottom, elbow, lean], r, r*.67, bark)
    if detailed:
        for i in range(5):
            a = i*2*pi/5
            root.tube((0, 0, 1.21*r), (1.85*r*cos(a), 1.85*r*sin(a), -.046), .56*r, bark, .22*r)
    count = rng.randint(6, 8) if detailed else 5
    for j in range(count):
        a = j*2*pi/count + rng.uniform(-.17, .17)
        lateral = Vector((cos(a), sin(a), 0))
        side = Vector((-sin(a), cos(a), 0))
        base = lean.lerp(elbow, rng.uniform(0, .24))
        reach = h*rng.uniform(.181, .29)*spread
        tip = lean + reach*lateral
        tip.z = h*rng.uniform(.518, .748)
        if j == count-1:
            tip = lean+.048*h*lateral
            tip.z = h*.854
        middle = base.lerp(tip, .441) + side*(h*rng.uniform(-.054, .069))
        middle.z += h*rng.uniform(-.076, .043)
        bough(root, [base, middle], r*rng.uniform(.31, .59), r*.27, bark)
        bough(small, [middle, tip], r*.295, r*.081, bark)
        for k in range(3 if detailed else 2):
            end = tip if not k else middle.lerp(tip, rng.uniform(.51, 1.))
            if k:
                end += side*(h*rng.uniform(.069, .145)*(1 if k == 1 else -1))
                end.z += h*rng.uniform(-.025, .106)
                bough(small, [middle.lerp(tip, .47), end], r*.154, r*.05, bark)
            width = h*rng.uniform(.105, .178)*spread
            high = width*rng.uniform(.64, 1.02)
            leafy_crown(crown, end, width, high, rng, kind, 66 if detailed else 23)
            if bloom:
                for i in range(31 if detailed else 14):
                    angle = rng.uniform(0, 2*pi)
                    vx = rng.uniform(-.74, 1.)
                    radius = width*sqrt(1-vx*vx)*rng.uniform(.84, 1.13)
                    u, v, w = end+Vector((radius*cos(angle), .9*radius*sin(angle), vx*high))
                    s = width*rng.uniform(.09, .217)
                    crown.lump(u, v, w, s, s, s*1.14, bloom+' petal %d' % rng.randrange(4), rng, 5, 2)


def cypress(root, height, rng):
    root.tube((0, 0, -.03), (0, 0, height*.92), height*.017, 'Branch', height*.006)
    leaves = root.child(name='Crown clusters • Cypress')
    bend = rng.uniform(-.038, .047)
    width = rng.uniform(.073, .102)*height
    for j in range(10):
        t = j/9.
        w = width*(1-t*.71)*rng.uniform(.84, 1.12)
        h = height*(.119-.051*t)
        p = (height*t*t*bend, .018*height*sin(4*t), height*(.186+.746*t))
        leafy_crown(leaves, p, w, h, rng, 'Cypress', 64)


def pasture(near, far, half, edge, height, mat, nx=112, ny=146, name='Farm pasture'):
    """A continuous heightfield beside a path, or across the whole valley."""
    def point(i, j):
        d = near + (far-near)*j/ny
        left, right = edge(d) if edge else (-half, half)
        x = left + (right-left)*i/nx
        return xyz(x, d, height(x, d))
    grid_mesh(name, nx, ny, point, mat)


def lane(near, far, half, axis, radius, height, grass, track, border, *, meadow_end=None):
    """Build the road and meadow from the same samples so their edges meet."""
    def edge(d):
        return axis(d) + .066*sin(3.17*d) + .037*sin(7.16*d)
    a = lambda d: edge(d)-radius(d)
    b = lambda d: edge(d)+radius(d)
    strips = [
        (lambda d: (-half, a(d)-.15), grass, 72, 'Farm pasture'),
        (lambda d: (a(d)-.15, a(d)), border, 2, 'Access track edge'),
        (lambda d: (a(d), b(d)), track, 10, 'Wheel path'),
        (lambda d: (b(d), b(d)+.15), border, 2, 'Access track edge'),
        (lambda d: (b(d)+.15, half), grass, 72, 'Farm pasture'),
    ]
    for span, finish, count, name in strips:
        pasture(near, far, half, span, height, finish, count, 180, name)
    if meadow_end is not None:
        # Continue with the same vertices at the end of the road. Using
        # an independent grid here opens cracks on uneven ground.
        for span, _, count, _ in strips:
            limits = span(far)
            pasture(far, meadow_end, half, lambda d: limits, height, grass, count, 25)


def sward(f, h, width, rng, colors, blades=12, blossoms=None):
    """Blades, dry stems and scattered flowers, all baked into the turf."""
    for i in range(blades):
        a = rng.uniform(0, pi*2)
        size = rng.uniform(.041, .53)*width
        x, d = cos(a)*size, sin(a)*size
        reach = rng.uniform(.38, 1.32)*h
        w = min(.033, h*rng.uniform(.043, .172))
        dx, dd = w*cos(a+.8), w*sin(a+.8)
        tip = (x+.42*reach*cos(a)+.18*reach, d+.39*reach*sin(a), reach)
        f.face([(x+dx, d+dd, -.054), (x-dx, d-dd, -.054), tip], rng.choice(colors))
        if blossoms and not i%4:
            t = min(.059, reach*.29)
            u, v, z = tip
            f.face([(u-t, v, z-.012), (u, v-.017, z-.69*t), (u+t, v, z),
                    (u, v+.013, z+t*.69)], rng.choice(blossoms))
