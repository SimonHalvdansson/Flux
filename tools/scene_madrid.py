"""Gran Vía and Calle de Alcalá from above the eastern end of the avenue."""
from math import exp, radians
from random import Random
from mathutils import noise

from city_districts import District
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, foliage, key, moments


pitch, distance, target = 17.21, 217., 4.174
aim_camera(xyz(0., -distance*cos(radians(pitch)), target+distance*sin(radians(pitch))), pitch, 432.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

# The centre lines of both streets are tangents to the same circular corner.
turn, sweep = -5.3, 72.24
origin = -.659, .31
radius, flank = 2.391, 9.216
corner = Frame('Rotonda • limestone shell', *origin, .109, turn)
avenue = Frame('Hand-laid limestone paving', *origin, 0., turn)
sn, cs = sin(radians(sweep)), cos(radians(sweep))

for name, base, shade in (
        ('Novelda limestone', 'f4d5a3', 'ba8961'), ('Pale carving', 'fff2cf', 'd7b487'),
        ('Ivory stucco', 'fff2db', 'd1b6a4'), ('White marble', 'fff8de', 'dfc6a3'),
        ('Warm sandstone', 'e2ad71', 'aa7352'), ('Colmenar stone', 'ecd1b4', 'c09975'),
        ('Ochre stucco', 'edb667', 'b67644'), ('Rose stucco', 'd98969', 'a94c34'),
        ('Salmón', 'efae87', 'b87455'), ('Albero', 'eaa54e', 'a86830'),
        ('Casa de ladrillo', 'ae5739', '843831'), ('Faded sage', 'a4b0a0', '687468'),
        ('Castilian clay', 'db6d42', '922c22'), ('Burnt tile', 'b9532d', '663223'),
        ('Red ochre', 'da8657', 'a74927'), ('Tar and gravel', '846c58', '5d4941'),
        ('Dark walnut', '694331', '382117'), ('Shutters', '384b40', '15241e'),
        ('Granite', 'a88f7c', '7a6654'), ('Setts', 'e1cebb', '998570'),
        ('Avenue', '646269', '414448'), ('Tactile paving', 'c89972', 'b18c5b')):
    surface(name, base, .68, texture=(shade, (5.3, 6.1, 8.9), .013))
surface('Pizarra', '233040', .424, .23, ('0a111c', (19., 16., 23.), .009))
surface('Oxidised lead', '515766', .384, .39, ('252e38', (11., 9., 13.), .012))
surface('Wrought rail', '27252b', .33, .62)
surface('Casting', '3c4035', .361, .546, ('182226', (5., 7., 11.), .012))
surface('Patinated bronze', '69523a', .422, .517, ('25302c', (8., 4., 7.), .017), glow=.119)
surface('Gold leaf', 'ffb327', .308, .63, ('d48c10', (9., 9., 8.), .004), glow=.182)
surface('Sunlit gold', 'ffd767', .274, .37, glow=.385)
surface('Patina', '9e6626', .34, .51)
surface('Arcade shadow', '352830', .597)
surface('Snow linen', 'ffecd0', .66)
surface('Granate', 'b3291b', .64)
surface('Awning green', '15634f', .62)
surface('Dusk lantern', 'ffde98', .3, glow=4.16)
surface('Clock enamel', '283448', .19, .184)
surface('Clock numerals', 'ffebbc', .254, glow=1.91)
surface('Portico lantern', 'ffbd61', .318, glow=1.84)
surface('Cobre verde', '589083', .429, .36, ('244647', (6.5, 7., 9.), .018))
surface('Road paint', 'e9dcca', .72)
surface('Bus lane', 'ca942b', .65)
surface('Bandera • rojo', 'd22029', .76)
surface('Bandera • gualda', 'ffc52b', .72)
surface('Granite nosing', 'c4b6a3', .62)
surface('Topsoil', '543e32', .84)
surface('Plane bark', '836749', texture=('433723', (15., 12., 3.), .023))
surface('Trimmed myrtle', '5c7322', texture=('254520', (9., 10., 7.), .051))
surface('Summer pink', 'd93f38')
surface('Saffron', 'fe9c22')
surface('Globe lamp', 'ffdd88', .31, glow=8.77)
surface('Curved tiles', 'cb6343', texture=('9f3e2d', (13., 6., 3.), .024))
surface('Golden tiles', 'e08d58', texture=('b34e2e', (13., 6., 3.), .024))
for name in ('Golden tiles', 'Curved tiles', 'Burnt tile', 'Castilian clay', 'Red ochre', 'Pizarra'):
    city_bond(material(name), course=.086 if name=='Pizarra' else .105)
surface('Brake lights', 'ff2b0e', .334, glow=3.341)
surface('Headlamps', 'ffe9b7', .268, glow=4.77)
surface('Tyre', '17161e', .81)
surface('Windscreen', '1d3546', .26, .391)
surface('City bus', '1880b8', .354, .31)
paint = ('Taxi', 'Carmine', 'Racing green', 'Steel blue', 'Graphite', 'Pearl')
for name, tone in zip(paint, ('fff6df', 'ba211e', '2f6150', '395372', '424049', 'bbbaba')):
    surface(name, tone, .281, .372)
for name, tone in (('Denim', '263950'), ('Shirt', '5f9eaf'), ('Jacket', '472b2e'),
                   ('Honey', 'e59429'), ('Linen', 'f9e3b7'), ('Umber', '8f4832'),
                   ('Clay', 'ce8258'), ('Apricot', 'f8b980')):
    surface(name, tone)
for i, tone in enumerate(('334b20', '4b671d', '799128', '9caf2d', 'b8c93b', 'd4d455')):
    foliage('Madrid leaf %d' % i, tone, ('4c6921', (12., 11., 9.), .071))

panes = []
for i, (base, shade, tint, gain) in enumerate((
        ('405463', '182331', '986549', .026), ('584b46', '241f27', 'c78747', .072),
        ('394d58', '222635', 'ffc065', .547), ('35444a', '17171e', 'ffbe73', 1.69),
        ('514139', '251d23', 'ef8b35', 1.226), ('605957', '262331', 'ffd291', 2.27),
        ('584c48', '2d2120', 'ffb36c', .213))):
    panes.append('Apartment %d' % i)
    mat = surface(panes[-1], base, .247, .218, (shade, (13., 14., 2.), .001))
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame, phase in moments:
        light = {'dawn': .631, 'day': .021, 'evening': .812, 'dusk': .913, 'night': 1.01}[phase]
        key(bs.inputs['Emission Strength'], 'default_value', light*gain, frame)


def pane(rng, warm=False):
    choices = (1, 2, 2, 3, 3, 4, 5, 6) if warm else (0, 0, 0, 1, 1, 1, 2, 3, 4, 5, 6, 6)
    return panes[rng.choice(choices)]


def polar(r, a, z):
    return r*sin(radians(a)), -r*cos(radians(a)), z


def spoke(f, r, a, z=0., name=None):
    return f.child(*polar(r, a, z), turn=a, name=name)


def lathe(f, profile, mat, n=24, start=0., end=360., caps=False):
    """A radial section defined by (height, radius) pairs."""
    ring = n+1
    angles = [start+(end-start)*i/n for i in range(ring)]
    points = [polar(r, a, z) for z, r in profile for a in angles]
    faces = []
    for j in range(len(profile)-1):
        for i in range(n):
            k = j*ring+i
            faces.append((k, k+1, k+ring+1, k+ring))
    if caps:
        faces += [tuple(range(n-1, -1, -1)), tuple(range(len(points)-ring, len(points)-1))]
    f.shape(points, faces, mat)


def radial_band(f, r, a, b, z, h, mat, n=8, depth=.087):
    lathe(f, [(z, r-depth), (z, r), (z+h, r), (z+h, r-depth)], mat, n, a, b)


def molding(f, r, z, h, mat='Pale carving', n=36):
    lathe(f, [(z, r-.113), (z, r), (z+h*.47, r), (z+h*.813, r+.041),
              (z+h, r+.041), (z+h, r-.133)], mat, n)


def paneled_arc(f, width, spring, rise, y, bevel, mat, n=10, glass=None):
    # Elliptical arches have a constant-width archivolt around the reveal.
    outer = [(-width*.5*cos(i*pi/n), spring+rise*sin(i*pi/n)) for i in range(n+1)]
    if glass:
        f.prism(outer[::-1], y+.018, .044, glass)
    for a, b in zip(outer, outer[1:]):
        f.beam((a[0], y, a[1]), (b[0], y, b[1]), bevel, bevel, mat)


def sash(f, w, h, glass, mat='Pale carving', arch=0., detail=True, cross=1):
    frame = .043 if detail else .034
    f.box(0, .057, h/2, w, .051, h, glass)
    for side in (-1, 1):
        f.box(side*(w*.5+.012), .001, h/2, frame, .112, h+.045, mat)
    if arch:
        paneled_arc(f, w+.014, h, arch, -.018, frame*1.41, mat, glass=glass)
    else:
        f.box(0, -.027, h+.017, w+.141, .104, .072, mat)
    f.box(0, -.051, -.026, w+.156, .172, .073, mat)
    if detail:
        for j in range(cross):
            f.box(w*((j+1)/(cross+1)-.5), .016, h*.5, .026, .039, h, 'Dark walnut')
        f.box(0, .012, h*.69, w, .042, .032, 'Dark walnut')


def rail(f, w, h=.263, depth=.18, detail=1):
    iron = 'Wrought rail'
    f.box(0, -.5*depth, -.039, w+.056, depth+.044, .079, 'Colmenar stone')
    f.box(0, -depth, h, w+.031, .032, .031, iron)
    if detail:
        f.box(0, -depth, .057, w+.019, .024, .023, iron)
    count = max(3, round(w/(.093 if detail else .164)))
    for k in range(count+1):
        u = w*(k/count-.5)
        f.box(u, -depth, h/2, .017, .017, h, iron)
        if detail>1 and k%2:
            for side in (-1, 1):
                f.beam((u, -depth, .058), (u+side*.071, -depth, h-.029), .016, .018, iron)
    for side in (-1, 1):
        f.box(side*w/2, -depth*.5, h, .021, depth, .029, iron)


def corinthian(f, h, r, n=11):
    lathe(f, [(0, 1.43*r), (.051, 1.43*r), (.068, r), (.109, 1.21*r),
              (.15, r), (h-.352, .841*r), (h-.312, r), (h-.268, .91*r),
              (h-.093, r*1.48), (h-.057, r*1.46)], 'Pale carving', n)
    f.box(0, 0, h-.034, r*3.16, r*3.22, .068, 'White marble')
    for i in range(5):
        a = i*64.-128
        x, d, z = polar(r*.989, a, h-.175)
        f.lump(x, d, z, r*.41, r*.441, r*.967, 'White marble', n=5, bands=2)
    for side in (-1, 1):
        f.tube((side*r, -r*1.453, h-.097), (side*r, 0, h-.097),
               .531*r, 'White marble', n=6)


def figure(f, h, mat, pose=1., ornate=False):
    """Folded robes, bent arms and an off-centre head for the statuary groups."""
    n = 16 if ornate else 9
    profile = ((.025, -.033, .166), (.214, .014, .129), (.397, -.016, .122),
               (.559, -.025, .092), (.681, .018, .118), (.757, .021, .106), (.814, .036, .038))
    vs, fs = [], []
    for j, (z, x, r) in enumerate(profile):
        for i in range(n):
            a = 2*pi*i/n
            k = j*n+i
            fold = r*(1.129 if i%2 else .867)
            vs.append((h*(x*pose+fold*cos(a)), h*(.78*fold*sin(a)+.015), z*h))
            if j:
                next_i = j*n+(i+1)%n
                fs.append((k-n, next_i-n, next_i, k))
    f.shape(vs, fs, mat)
    f.lump(.051*h*pose, .013*h, .883*h, .083*h, .083*h, h*.115, mat, n=9, bands=4)
    f.lump(.054*h*pose, .043*h, .923*h, .094*h, .088*h, h*.085, mat, n=7, bands=3)
    for side in (-1, 1):
        a = (h*.086*side, 0, h*.735)
        b = (h*.204*side, -.051*h, h*(.588 if side*pose>0 else .649))
        reach = (.341 if ornate else .153)*h
        c = (side*reach, -.151*h, (.553 if side*pose>0 else .733)*h)
        f.tube(a, b, .054*h, mat, .036*h, 6)
        f.tube(b, c, .037*h, mat, .026*h, 6)
        f.lump(*c, .032*h, .043*h, .036*h, mat, n=5, bands=2)


def victory():
    f = corner.child(z=10.051, turn=-10., name='Victoria • cast bronze')
    lathe(f, [(-.183, .336), (-.109, .283), (-.079, .186), (.023, .173), (.082, .21)],
          'Gold leaf', 20, caps=True)
    figure(f, 1.318, 'Patinated bronze', ornate=True)
    # The feathers have separate relief, with the longer primaries rising
    # above the figure so the wing tips read against the distant mountains.
    for side in (-1, 1):
        for j in range(9):
            t = j/8
            base = .083+.136*(1-t)
            tip = .426+.838*t
            z0, z1 = .91+.148*t, .659+.695*t+.062*sin(t*3*pi)
            feather = [(side*base, z0), (side*(.65*tip+.21), z1-.095),
                       (side*tip, z1), (side*(.53*tip+.156), z1+.052),
                       (side*.236, z0+.113)]
            f.prism(feather if side>0 else feather[::-1], .059+t*.072, .084, 'Patinated bronze')
        f.line([(side*.117, .057, .903), (side*.389, .046, 1.264),
                (side*.697, .101, 1.263), (side*1.197, .102, 1.302)], .043, 'Casting', 6)
        f.lump(side*.239, .028, 1.043, .126, .086, .179, 'Casting')
    f.line([(-.477+.091*cos(j*pi/6), -.198, 1.044+.092*sin(j*pi/6)) for j in range(13)],
           .016, 'Gold leaf', 5)
    f.light('Victoria floodlight', (-.619, -1.691, .662), 14.412, .771, 'ffc071', (0, 0, .992))


def dome():
    slate = corner.child(name='Rotonda • slate and gold')
    gold, lit = 'Gold leaf', 'Sunlit gold'
    profile = [(7.012, 2.136), (7.167, 2.099), (7.438, 2.073), (7.786, 1.977),
               (8.134, 1.841), (8.463, 1.687), (8.821, 1.436), (9.137, 1.147),
               (9.31, .891), (9.497, .563), (9.58, .459)]
    lathe(slate, profile, 'Pizarra', 56)

    def skin(z):
        for (a, r0), (b, r1) in zip(profile, profile[1:]):
            if z<=b:
                return r0+(r1-r0)*(z-a)/(b-a)
        return profile[-1][1]

    for i in range(28):
        a = 360*i/28
        rim = [polar(r+.006, a, z) for z, r in profile]
        slate.line(rim, .018, 'Oxidised lead', 5)
    for i in range(11):
        h = 7.211+i*.196
        lathe(slate, [(h-.019, skin(h-.019)+.009), (h, skin(h)+.023), (h+.019, skin(h+.019))],
              'Pizarra', 48)
    for z, r, h in ((7.027, 2.166, .124), (7.206, 2.131, .053), (9.511, .632, .091)):
        radial_band(slate, r, 0., 360., z, h, gold, 48)
    for k in range(12):
        a = k*30.
        # Flower bosses and trailing leaves at the base of the cupola.
        badge = spoke(slate, skin(7.771)+.029, a, 7.771)
        badge.tube((0, -.054, 0), (0, .196, 0), .173, 'Patina', n=12)
        badge.tube((0, -.083, 0), (0, -.049, 0), .151, lit, n=12)
        badge.tube((0, -.098, 0), (0, -.077, 0), .109, 'Pizarra', n=10)
        for j in range(6):
            t = pi*j/3
            badge.lump(.166*cos(t), -.079, .166*sin(t), .053, .052, .072, gold, n=5, bands=2)
        for side in (-1, 1):
            badge.line([(0, 0, .13), (side*.142, .037, .225), (side*.197, .035, .171)],
                       .031, lit, 5)
        for bottom, height, drop in ((7.142, .286, .069), (8.422, .251, .04)):
            points = []
            for j in range(13):
                z = bottom+height*(j/6.-1.)**2
                point = polar(skin(z)+.061, a-15.+2.5*j, z)
                points.append(point)
                if k<5 or k>7:
                    slate.lump(*point, .038, .038, .049+drop*(1 if j%2 else 0.), gold, n=6, bands=2)
            slate.line(points, .034, lit, 5)
        finial = spoke(slate, skin(8.569)+.046, a+15., 8.569)
        finial.lump(0, 0, .049, .107, .109, .172, gold, n=7, bands=3)
        finial.tube((0, .047, .143), (0, .128, .293), .092, lit, .016, 7)
        finial.tube((0, 0, 0), (0, -.161, -.347), .073, gold, .034)
        finial.lump(0, -.179, -.373, .061, .06, .104, lit, n=6, bands=3)
    lathe(slate, [(9.482, .582), (9.564, .662), (9.648, .575), (9.748, .351),
                  (9.808, .306), (9.851, .389)], 'Pizarra', 32)
    radial_band(slate, .399, 0., 360., 9.796, .086, lit, 32)
    for j in range(16):
        a = j*22.5
        ornament = spoke(slate, .551, a, 9.423)
        ornament.tube((0, -.313, -.134), (0, .013, .159), .036, gold, .104, 7)
        ornament.lump(0, -.217, -.032, .071, .104, .103, lit, n=7, bands=3)
    for a in (-74., -17., 43., 97.):
        slate.light('Dome floodlight', polar(3.184, a, 7.511), 8.476, .764, 'ffbb71',
                    polar(1.573, a, 8.835))
    victory()


def inscription():
    # Letter strokes follow the changing tangent of the carved frieze.
    forms = {
        'M': [[(0, 0), (0, 1), (.5, .262), (1, 1), (1, 0)]],
        'E': [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, .5), (.813, .5)]],
        'T': [[(0, 1), (1, 1)], [(.5, 0), (.5, 1)]],
        'R': [[(0, 0), (0, 1), (.76, 1), (1, .764), (.812, .512), (0, .512)],
              [(.537, .51), (1, 0)]],
        'O': [[(.248, 0), (0, .24), (0, .77), (.249, 1), (.767, 1),
               (1, .775), (1, .238), (.749, 0), (.248, 0)]],
        'P': [[(0, 0), (0, 1), (.763, 1), (1, .764), (.782, .524), (0, .524)]],
        'L': [[(0, 1), (0, 0), (1, 0)]],
        'I': [[(.5, 1), (.5, 0)], [(.14, 1), (.86, 1)], [(.14, 0), (.86, 0)]],
        'S': [[(.96, .885), (.707, 1), (.254, 1), (0, .82), (.125, .628),
               (.807, .397), (1, .203), (.752, 0), (.213, 0), (0, .112)]],
    }
    for j, letter in enumerate('METROPOLIS'):
        f = spoke(corner, 2.586, (j-4.5)*5.544, 5.673, 'Inscription • Metrópolis')
        for line in forms[letter]:
            stroke = [(.168*(x-.5), 0, .191*z) for x, z in line]
            for a, b in zip(stroke, stroke[1:]):
                f.beam(a, b, .025, .031, 'Casting')


def rotunda():
    rng = Random(2821)
    bays = 5
    step = sweep*2/bays
    radial_band(corner, radius-.203, 0., 360., 0., 7.021, 'Arcade shadow', 48)
    radial_band(corner, radius-.158, -sweep, sweep, 1.319, .397, 'Novelda limestone', 32, .078)
    radial_band(corner, radius, sweep, 360.-sweep, 0., 6.086, 'Novelda limestone', 23)
    radial_band(corner, radius-.153, sweep, 360.-sweep, 6.017, 1.103, 'Ivory stucco', 24)
    for i in range(bays+1):
        a = -sweep+i*step
        pier = spoke(corner, radius, a)
        span = step*.193
        for j in range(11):
            radial_band(corner, radius+.075, a-span, a+span, .173*j, .164,
                        'Colmenar stone' if j%2 else 'Novelda limestone', 3, .217)
        radial_band(corner, radius, a-span, a+span, 1.884, 3.694, 'Novelda limestone', 3, .249)
        for sign in (-1, 1):
            base = spoke(corner, radius+.113, a+sign*3.08, 2.146, 'Rotonda • Corinthian order')
            corinthian(base, 3.326, .115)
        radial_band(corner, radius-.071, a-span, a+span, 6.033, 1.131, 'Ivory stucco', 4, .214)
        pedestal = spoke(corner, radius+.088, a, 6.064, 'Rotonda • allegories')
        pedestal.box(0, 0, .057, .637, .503, .181, 'Pale carving')
        for j in (-1, 1):
            shape = pedestal.child(j*.147, -.127, .131, j*22.)
            figure(shape, .76 if j==1 else .598, 'White marble', j)
        pier.box(0, -.035, .123, .59, .237, .241, 'Granite')
        if i==bays:
            continue
        a += step*.5
        face = spoke(corner, radius-.055, a, name='Rotonda • joinery')
        sash(face.child(z=.052), .727, 1.336, pane(rng, True), 'Dark walnut', .328, cross=2)
        face.box(0, -.058, 1.025, .762, .088, .196, 'Granate')
        for k in range(6):
            face.box(k*.099-.247, -.107, 1.027, .067, .014, .057, 'Gold leaf')
        for sign in (-1, 1):
            face.box(sign*.172, .003, .41, .036, .05, .692, 'Patina')
        for z, h in ((1.691, .522), (3.472, .347), (5.122, .454)):
            radial_band(corner, radius, a-step*.333, a+step*.333, z, h, 'Novelda limestone', 5, .218)
        for j, z in enumerate((2.221, 3.825)):
            bay = face.child(z=z)
            sash(bay, .667, 1.228, panes[(3, 1, 5, 2, 4, 1, 3, 6, 4, 1)[2*i+j]])
            rail(bay, .793, .262, .236, 2)
            for side in (-1, 1):
                bay.box(side*.37, .041, .632, .084, .126, 1.327, 'Pale carving')
        attic = spoke(corner, radius-.112, a, 6.194)
        sash(attic, .488, .649, pane(rng), 'Pale carving')
        for sign in (-1, 1):
            attic.box(sign*.322, -.016, .373, .141, .201, .823, 'White marble')
        attic.box(0, -.051, .797, .874, .243, .194, 'Ivory stucco')
        attic.box(0, .009, .933, 1.161, .211, .196, 'Novelda limestone')
        face.light('Rotunda wash', (0, -.826, 2.331), 13.621, .553, 'ffbc73', (0, 0, 5.073))
        face.light('Coronation', (0, -.746, 6.172), 2.516, .394, 'ffbc73', (0, 0, 6.751))
    for h, r, size in ((1.803, 2.504, .094), (1.928, 2.617, .145), (2.103, 2.598, .075),
                       (5.434, 2.578, .132), (5.553, 2.576, .069), (5.884, 2.658, .117),
                       (6.022, 2.692, .094), (6.931, 2.381, .111)):
        molding(corner, r, h, size)
    radial_band(corner, 2.569, 0., 360., 5.613, .294, 'Novelda limestone', 48, .327)
    inscription()
    for i in range(59):
        f = spoke(corner, 2.625, -94+i*3.23, 5.958)
        f.box(0, 0, 0, .074, .116, .162, 'Pale carving')
    pediment = spoke(corner, 2.436, 0, 6.871, 'Rotonda • carved pediment')
    outline = [(-.964, .01), (.964, .01), (.823, .133), (.554, .245),
               (.409, .381), (0, .464), (-.409, .381), (-.554, .245), (-.823, .133)]
    pediment.prism(outline, -.217, .581, 'Ivory stucco')
    for p, q in zip(outline[1:], outline[2:]+[outline[0]]):
        pediment.beam((p[0], -.237, p[1]), (q[0], -.237, q[1]), .089, .145, 'White marble')
    pediment.box(0, -.264, .158, .686, .108, .214, 'Colmenar stone')
    figure(pediment.child(z=.398), .753, 'White marble')
    for sign in (-1, 1):
        figure(pediment.child(sign*.276, -.076, .317, sign*52.), .566, 'Pale carving', sign)
    dome()


def upper_rail(f, span, count):
    f.box(0, 0, .053, span+.048, .207, .106, 'Novelda limestone')
    f.box(0, 0, .362, span+.042, .173, .091, 'Pale carving')
    for j in range(count+1):
        x = span*(j/count-.5)
        f.box(x, 0, .183, .154, .196, .417, 'Pale carving')
        f.box(x, 0, .431, .203, .223, .063, 'White marble')
        if j<count:
            for k in range(5):
                u = x+span/count*(k+1)/6.
                f.tube((u, 0, .071), (u, 0, .353), .041, 'White marble', .025, 5)


def wing(side, rng):
    span = flank
    a = side*sweep
    f = spoke(corner, radius, a, name='Metrópolis • flanking orders').child(side*span/2.)
    f.box(0, 1.403, 2.988, span+.006, 2.812, 5.986, 'Novelda limestone')
    f.box(0, .933, 6.297, span, 1.881, .864, 'Ivory stucco')
    for z, projection, h, mat in ((.106, .074, .221, 'Granite'), (1.79, .134, .083, 'Pale carving'),
            (1.967, .213, .164, 'Colmenar stone'), (2.121, .199, .107, 'White marble'),
            (5.42, .151, .119, 'Pale carving'), (5.623, .138, .213, 'Novelda limestone'),
            (5.833, .237, .149, 'Pale carving'), (5.983, .271, .082, 'White marble'),
            (6.763, .126, .123, 'Colmenar stone')):
        f.box(0, -.455*projection, z, span+.013, projection, h, mat)
    n = 8
    pitch = span/n
    for i in range(n):
        x = pitch*(i-(n-1)/2)
        bay = f.child(x, -.098)
        sash(bay.child(z=.127), .693, 1.17, pane(rng, True), 'Dark walnut', .325, cross=2)
        bay.box(0, -.047, 1.099, .776, .071, .147, 'Granate' if i%3 else 'Awning green')
        for x0 in (-.484, .484):
            bay.box(x0, .044, .923, .129, .191, 1.798, 'Colmenar stone')
        for j, z in enumerate((2.227, 3.836)):
            sash(bay.child(z=z), .554, 1.184, pane(rng, i<3 or j==0))
            rail(bay.child(z=z), .683, .243, .151, 0)
        sash(bay.child(z=6.104), .547, .492, pane(rng), detail=False)
        if i in (0, n-1, 4):
            for k in (-.423, .423):
                corinthian(bay.child(k, -.045, 2.193), 3.194, .093, 8)
                bay.box(k, 0, 6.344, .157, .281, .748, 'Pale carving')
        else:
            bay.box(0, -.06, 3.628, pitch, .247, .103, 'Pale carving')
        if i in (1, n-2, n//2):
            bay.light('Stone wash', (0, -.749, 2.282), 9.619, .466, 'ffb96e', (0, .173, 5.33))
    upper_rail(f.child(d=-.108, z=6.769), span, n)
    for i in range(4):
        x = (.5-i/3.)*(span-.333)
        shape = f.child(x, -.046, 7.152, turn=side*18., name='Metrópolis • roof figures')
        shape.box(0, 0, .037, .372, .391, .161, 'Pale carving')
        figure(shape.child(z=.112), rng.uniform(.441, .719), 'Ivory stucco', side)
    # The slopes and roof lights are set behind the balustrade.
    roof = f.child(d=.361, z=6.726, name='Metrópolis • pavilion roofs')
    outline = [(span*u, v, h) for u in (-.495, .495) for v, h in
               ((0., 0.), (.544, .579), (1.904, .579), (2.367, 0.))]
    roof.shape(outline, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3),
                         (3, 2, 1, 0), (4, 5, 6, 7)], 'Burnt tile')
    for i in range(n//2):
        g = roof.child((2*i-(n-2)/2)*pitch)
        g.box(0, .424, .299, .431, .481, .427, 'Oxidised lead')
        g.box(0, .181, .363, .278, .041, .252, pane(rng))
        g.box(0, .368, .563, .493, .433, .108, 'Ivory stucco')


def metropolis():
    rotunda()
    rng = Random(131)
    for side in (-1, 1):
        wing(side, rng)
    # Join both wings across the tapered block behind the dome.
    point = polar(radius-.517, sweep, 0.)
    x, d = point[0]+cs*(flank-.15), point[1]+sn*(flank-.15)
    core = corner.child(name='Metrópolis • inner court')
    for z0, z1, mat in ((-.02, 5.911, 'Colmenar stone'), (5.911, 6.721, 'Castilian clay')):
        core.shape([(u, v, z) for z in (z0, z1) for u, v in
                    ((-point[0], point[1]), (point[0], point[1]), (x, d), (-x, d))],
                   [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6),
                    (3, 0, 4, 7)], mat)
    for i in range(4):
        p = core.child(rng.uniform(-1.68, 1.72), 3.11+i*1.264, 6.718)
        p.box(0, 0, .407, .619, .364, .814, 'Colmenar stone')
        p.box(0, 0, .813, .702, .426, .108, 'Pale carving')
        for side in (-1, 1):
            p.tube((side*.151, 0, .852), (side*.151, 0, 1.119), .079, 'Burnt tile')


def grade(d):
    return -.192*max(0., d-15.)-.028*max(0., d-50.)-.195*max(0., d-101.)


def clock(face):
    face.tube((0, -.044, 0), (0, .048, 0), .484, 'Novelda limestone', n=24)
    face.tube((0, -.079, 0), (0, -.029, 0), .439, 'Casting', n=24)
    face.tube((0, -.087, 0), (0, -.066, 0), .399, 'Clock enamel', n=24)
    for i in range(12):
        a = i*pi/6
        edge = (.37*sin(a), -.102, .37*cos(a))
        start = .234 if not i%3 else .296
        face.beam((start*sin(a), -.102, start*cos(a)), edge, .041, .025, 'Clock numerals')
    for a, size in ((2.19, .223), (-.889, .313)):
        face.beam((0, -.119, 0), (size*sin(a), -.119, size*cos(a)), .041, .028, 'Clock numerals')


def telefonica():
    """The stepped limestone clock building, set back on the next city block."""
    rng = Random(1929)
    base = Frame('Edificio Telefónica', 11.392, 29.13, grade(29.13)-.969, 23.6)
    for x, d, bottom, w, depth, height, floors, count in (
            (0., 0., -.781, 6.797, 6.248, 7.063, 9, 10),
            (.685, .218, 5.937, 4.787, 5.331, 2.114, 3, 7),
            (-.927, -.436, 5.574, 3.746, 4.61, 3.447, 4, 6),
            (-.89, -.821, 8.913, 2.652, 2.826, 1.354, 1, 4),
            (-.894, -.822, 10.241, 1.937, 1.961, 1.488, 1, 4)):
        f = base.child(x, d, bottom)
        f.box(0, 0, height*.5, w, depth, height, 'Ivory stucco')
        f.box(0, 0, height-.061, w+.16, depth+.161, .145, 'Pale carving')
        f.box(0, 0, height+.033, w+.06, depth+.06, .087, 'Colmenar stone')
        f.box(0, 0, height+.078, w-.134, depth-.134, .081, 'Oxidised lead')
        for k in range(4):
            span, size = (w, depth) if k%2==0 else (depth, w)
            face = f.child(turn=-90*k).child(d=-size*.5)
            gap = span/count
            for j in range(count):
                b = face.child((j+.5)*gap-span*.5)
                if j>0:
                    b.box(-gap/2, -.022, height*.524, .086, .11, height*.859, 'Pale carving')
                for level in range(floors):
                    z = height*(level+.462)/floors
                    h = .557*height/floors
                    if bottom==8.913 and j in (1, 2):
                        continue
                    b.box(0, -.026, z, gap*.467, .067, h, pane(rng))
                    if k<2 and bottom>-.7:
                        b.box(0, -.061, z-h*.5, gap*.594, .078, .045, 'Pale carving')
            if bottom==8.913:
                clock(face.child(z=.622))
            if bottom>=10:
                for j in range(5):
                    b = face.child(span*(j/4-.5))
                    b.box(0, -.03, .723, .118, .177, 1.75, 'Pale carving')
                    b.tube((0, -.032, 1.509), (0, -.032, 1.776), .101, 'White marble', .021, 5)
            if k<2 and bottom>5.:
                face.light('Tower wash', (0, -.88, .164), 5.201, .467, 'ffcd87', (0, 0, height*.672))
    top = base.child(-.894, -.822, 11.803)
    top.box(0, 0, .18, 1.119, 1.119, .36, 'Colmenar stone')
    top.tube((0, 0, .22), (0, 0, 1.519), .034, 'Casting', .015, 6)
    for s in (-1, 1):
        top.tube((s*.33, 0, .335), (0, 0, .998), .028, 'Wrought rail', n=5)
    for i in range(5):
        top.box(0, 0, 1.443-i*.171, .166+i*.079, .046, .049, 'Granate')
    top.lump(0, 0, 1.53, .052, .052, .062, 'Dusk lantern', n=6, bands=2)


def guadarrama():
    """Three granitic crests rise through the warm haze at the horizon."""
    r = Random(2381)
    t = radians(pitch)
    for band, (distance_d, altitude, strength, tone, shade, mist) in enumerate((
            (188., 8.841, .549, 'a0aacc', '585d82', .317),
            (163., 7.987, .782, '76839f', '344368', .264),
            (139., 7.184, .529, '798076', '474962', .239))):
        keyname = 'Granite folds %d' % band
        surface(keyname, tone, .87, texture=(shade, (.675, .198, .585), .129))
        haze([keyname], 74., distance_d-6., mist)
        phases = [r.random()*2*pi for _ in range(3)]

        def point(i, j):
            depth = distance_d+(j-15)*.961
            screen = (i-252)*.137
            low = sum(cos(screen*v+phases[k])*.617**k for k, v in enumerate((.179, .391, .66)))
            brow = (1.316*exp(-abs((screen+13.42)/3.184)**1.513)+
                    1.196*exp(-abs((screen-6.67)/2.471)**1.407)+
                    .758*exp(-abs((screen-18.337)/3.478)**1.421))
            depth_t = (j-15)*.157
            ravine = noise.fractal((.517*screen+.333*depth_t, .561*depth_t, 1.809*band), .916, 2.033, 5)
            terrain = strength*low+brow+.428*ravine
            height = altitude+terrain-.022*(j-15)**2-.034*max(0, 7-j)**2
            dz = (height*(distance+depth*cos(t))-focus*depth*sin(t))/(focus*cos(t)+height*sin(t))
            k = (distance+depth*cos(t)-dz*sin(t))/focus
            x = screen*k+.811*sin(.329*screen+j*.244)*min(1., abs(j-15)*.36)
            return xyz(x, depth, target+dz)

        grid_mesh('Sierra • Guadarrama', 504, 20, point, keyname)


def rooftops():
    """Short cross streets between the eaves, small bell towers and roof terraces."""
    rng = Random(925)
    for i, (d, average, width, blocks, mist) in enumerate((
            (23.183, 5.193, 5.414, 16, .083),
            (30.524, 5.481, 5.539, 16, .107), (37.866, 5.114, 5.437, 17, .155),
            (44.873, 4.467, 4.847, 19, .212), (51.554, 4.117, 4.414, 21, .242),
            (58.148, 3.781, 4.297, 23, .258), (64.748, 3.994, 4.126, 24, .274),
            (71.373, 3.615, 4.164, 25, .284), (77.421, 3.823, 3.823, 27, .304),
            (83.737, 3.672, 3.837, 28, .34), (90.611, 3.441, 3.561, 30, .367),
            (97.113, 3.662, 3.563, 32, .389), (103.267, 3.361, 3.122, 36, .412),
            (109.336, 3.451, 3.12, 38, .421), (115.118, 3.37, 3.674, 35, .449)), start=1):
        zone = 'Azoteas' if i<10 else 'Valley • outer barrios'
        dist = District(zone+' %02d' % i, 238+i, mist, spaced_dormers=True)
        x = -.5*width*blocks+rng.uniform(-2., 1.)
        while x<width*blocks*.5:
            w = width*rng.uniform(.665, 1.369)
            u, v = x+.5*w, d+rng.uniform(-.314, .303)
            x += w+rng.uniform(.19, 1.037)
            # Keep the first two streets clear of the upper manzanas,
            # the portico, campanario and clock building.
            if i==1 and (u<-37. or abs(u)-w/2<25.65):
                continue
            if i==2 and (-22.<u+w/2 and u-w/2<-4. or 6.46<u+w/2 and u-w/2<16.57):
                continue
            style = rng.choice(('hip', 'hip', 'gable', 'flat', 'flat'))
            height = average*rng.uniform(.813, 1.397)
            depth = min(5.121, width*rng.uniform(.724, 1.103))
            floor = grade(v)-.585
            height += .119*max(0., v-81.)
            tone = rng.choice(('white', 'rose', 'stone', 'redbrick', 'cream', 'sandstone', 'white'))
            roof = rng.choice(('redtile', 'terracotta', 'tile', 'tile', 'redtile', 'slate'))
            yaw, rise = radians(rng.uniform(-4.3, 5.2)), rng.uniform(.413, .817)
            dormers, stacks = i<8 and rng.random()<.184, rng.randint(0, 2)
            # Leave both cornices in the plot even on a skewed house.
            depth = min(depth, 5.38-w*abs(sin(yaw)))
            w -= .051+depth*abs(sin(yaw))
            if 25.<v<46. and abs(u)<8.:
                # Narrower roof terraces in the sightline behind the bronze.
                for side in (-1, 1):
                    x0 = u+side*w*.249
                    dist.house(x0, v+side*.219, floor, w*.498-.238, depth*.93,
                               height*(.713+.049*side)+.291, 4, 'rose' if side>0 else 'cream',
                               roof, yaw*.11, style='hip' if side<0 else style, rise=rise, bays=3,
                               dormers=dormers, chimneys=min(stacks, 1))
            else:
                dist.house(u, v, floor, w, depth, height+.585, 5 if i<6 else 4,
                           tone, roof, yaw, style=style, rise=rise, bays=5 if i<6 else 4,
                           dormers=dormers, chimneys=stacks)
            if rng.random()<.137 and i>2:
                dist.lantern(u, v, height+floor+.446, rng.uniform(1.394, 3.182), .324*width,
                             'cream', rng.choice(('slate', 'copper', 'zinc')), dome=rng.random()<.387)


inside, outside, half_road = 3.853, 8.461, 5.694
walk_blocks = ((-81., -47.23), (-43.41, -26.99), (-23.179, 23.))
medians = ((-79., -48.941), (-41.701, -28.711), (-21.572, -12.051))


def street_z(x, d):
    return grade(origin[1]+x*sin(radians(turn))+d*cos(radians(turn)))


def lateral(o, q):
    return o*sn+q*cs, q*sn-o*cs


def street(side, o, q, name, facing=0.):
    """q increases along either arm of the Y, o measures from the rotunda."""
    x, d = lateral(o, q)
    return avenue.child(side*x, d, street_z(side*x, d), side*sweep+facing, name=name)


def slab(f, x, d, z, w, length, mat):
    f.face([(x+i*w, d+j*length, z) for i, j in
            ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], mat)


def paving_stone(f, quad, side=1, mat='Setts'):
    if side<0:
        quad = quad[::-1]
    f.face([(x, d, street_z(x, d)+.109) for x, d in quad], mat)


def edge_course(f, start, end):
    (x, d), (u, v) = start, end
    a, b = street_z(x, d), street_z(u, v)
    f.face([(x, d, a-.103), (u, v, b-.103), (u, v, b+.109), (x, d, a+.109)],
           'Granite nosing')


def pavement():
    grid_mesh('Road bed', 28, 111, lambda i, j: xyz((i-14)*4.1, j*2.-84., grade(j*2.-84.)), 'Avenue')
    marks = avenue.child(name='Marble tiles • Gran Vía crossings')
    blocks = avenue.child(name='Marble tiles • sandstone edging')
    rim = [polar(inside, (i-18)*sweep/18., 0)[:2] for i in range(37)]
    for p, q in zip(rim, rim[1:]):
        edge_course(avenue, p, q)
        paving_stone(avenue, [p, q, (0., rim[0][1])])
    for j in range(26):
        x, d = lateral(inside, j)
        u, v = lateral(inside, j+1)
        edge_course(avenue, (x, d), (u, v))
        edge_course(avenue, (-u, v), (-x, d))
        paving_stone(avenue, [(-x, d), (x, d), (u, v), (-u, v)])
    edge_course(avenue, (u, v), (-u, v))
    for i in range(36):
        a = (i-18)*sweep/18.
        quad = [polar(r, a+j*sweep/18., .121) for r, j in
                ((inside-.223, .032), (inside, .032), (inside, .968), (inside-.223, .968))]
        blocks.face(quad, 'Pale carving' if i%3 else 'Granite nosing')
    for side in (-1, 1):
        kerb = (half_road*sn-outside)/cs
        for low, high in walk_blocks:
            cuts = sorted([low, high, *(j for j in range(-80, 23, 2) if low<j<high)])
            if low<kerb<high:
                cuts.append(kerb)
                cuts.sort()
            for a, b in zip(cuts, cuts[1:]):
                u, v = (side*max(half_road, (outside+t*cs)/sn) for t in (a, b))
                p, q = (u, a), (v, b)
                paving_stone(avenue, [p, (side*42., a), (side*42., b), q], side)
                edge_course(avenue, *([q, p] if side>0 else [p, q]))
                if max(a, b)<12.:
                    path = [(u, a), (u+side*.262, a), (v+side*.262, b), (v, b)]
                    if side<0:
                        path.reverse()
                    blocks.face([(x, d, .124) for x, d in path], 'Granite nosing')
            for d in (low, high):
                x = side*max(half_road, (outside+d*cs)/sn)
                p, q = (x, d), (side*42., d)
                edge_course(avenue, *([p, q] if (d==low)==(side>0) else [q, p]))
        # Four lanes on each arm with broken turning guides in the junction.
        for k in range(1, 4):
            o = inside+(outside-inside)*k/4.
            lane = spoke(marks, o, side*sweep)
            if k==2:
                for offset in (-.048, .048):
                    slab(lane, side*9.471, offset, .019, 11.493, .043, 'Road paint')
            for j in range(-3, 11):
                if j==1 or (k==2 and j>1):
                    continue
                slab(lane, side*(j*1.216+.894), 0, .02, .521, .048, 'Road paint')
        for q in (2.821, 12.641):
            for j in range(15):
                o = inside+.213+j*.298
                slab(spoke(marks, o, side*sweep), side*q, 0, .024, .926, .151, 'Road paint')
        for j in range(26):
            slab(spoke(blocks, inside-.114, side*sweep), side*(j+.5)*.533, 0, .121, .522, .216,
                 'Pale carving' if j%3 else 'Granite nosing')
        slab(spoke(marks, outside-.107, side*sweep), side*5., 0, .017, 17., .042, 'Bus lane')

    for a, b in medians:
        edge = [(s*.718*cos(pi*j/12.), y+s*.718*sin(pi*j/12.))
                for s, y in ((1, b), (-1, a)) for j in range(13)]
        for p, q in zip(edge, edge[1:]+[edge[0]]):
            edge_course(avenue, p, q)
            paving_stone(avenue, [p, q, (0., (a+b)*.5)])
        slab(blocks, 0, (a+b)*.5, .123, 1.141, b-a, 'Topsoil')
        for s in (-1, 1):
            for j in range(1, 4):
                x = s*(.777+j*(half_road-.777)/4.)
                for k in range(int((b-a)/1.672)):
                    slab(marks, x, a+.792+k*1.672, .019, .046, .647, 'Road paint')
            slab(marks, s*(half_road-.137), (a+b)*.5, .021, .042, b-a, 'Bus lane')
    for d in (-8.863, -22.48, -27.706, -42.742, -47.986):
        for i in range(-17, 18):
            slab(marks, i*.312, d, .017, .169, 1.046, 'Road paint')


def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w, d, z+j*h) for i, j in
            ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], mat)


def sunshade(f, w, z, tone):
    for i in range(7):
        x, u = w*(i/7-.5), w*((i+1)/7-.5)
        mat = tone if i%2==0 else 'Snow linen'
        f.face([(x, -.383, z-.136), (u, -.383, z-.136), (u, 0., z), (x, 0., z)], mat)
        panel(f, (x+u)*.5, -.383, z-.169, u-x, .069, mat)


def frontage(f, w, h, floors, bays, wall, rng, detail=1, palace=False):
    step, interval = w/bays, (h-1.397)/floors
    trim = 'White marble' if wall in ('Novelda limestone', 'Colmenar stone') else 'Pale carving'
    shade = rng.choice(('Awning green', 'Granate', 'Snow linen'))
    for i in range(bays):
        x = (i-(bays-1)/2.)*step
        bay = f.child(x)
        if detail or palace:
            panel(bay, 0, -.032, .625, step*.779, 1.192, 'Dark walnut')
            panel(bay, 0, -.045, .666, step*.713, 1.037, pane(rng, True))
            panel(bay, 0, -.051, .666, .047, 1.037, 'Dark walnut')
            if not palace and i and detail>1:
                sunshade(bay, step*.927, 1.126, shade)
            if i==0 or i==bays-1 or palace:
                bay.box((-.423 if i==0 else .423)*step, -.039, .681, .133, .151, 1.353, trim)
        for j in range(floors):
            a = 1.397+interval*(j+.194)
            dw, dh = min(step*.498, .671), interval*.643
            v = a+dh/2
            if detail:
                panel(bay, 0, -.018, v, dw+.101, dh+.108, trim)
            panel(bay, 0, -.033, v, dw, dh, pane(rng))
            if detail:
                panel(bay, 0, -.048, v, .026, dh, 'Dark walnut')
                panel(bay, 0, -.051, v+.159*dh, dw, .027, 'Dark walnut')
            if detail>1 or palace:
                bay.box(0, -.047, a-.038, dw+.154, .158, .066, trim)
                if j==0 or palace:
                    bay.box(0, -.037, a+dh+.064, dw+.179, .194, .088, 'Ivory stucco')
            if detail and not palace and (j==0 or (j==floors-1 and i%2) or (j==1 and detail>1 and i%2)):
                # Open iron balconettes with a cantilevered stone base.
                bay.box(0, -.119, a-.046, dw+.243, .261, .084, trim)
                bay.box(0, -.247, a+.209, dw+.214, .029, .031, 'Wrought rail')
                for b in range(7):
                    panel(bay, (dw+.197)*(b/6.-.5), -.246, a+.091, .026, .225, 'Wrought rail')
        if palace:
            post = f.child(x-step*.495, -.151, 1.459)
            post.box(0, 0, .117, .38, .426, .261, 'Colmenar stone')
            post.tube((0, 0, .211), (0, 0, h-1.826), .137, 'Pale carving', .117, 9)
            post.box(0, 0, h-1.845, .336, .358, .193, 'Novelda limestone')
            post.box(0, 0, h-1.694, .409, .407, .113, 'White marble')
        elif detail and (i in (0, bays-1) or i%4==1):
            bay.box((-1 if i==0 else 1)*step*.439, -.038, .5*(1.428+h),
                    .116, .131, h-1.387, trim)
    if palace:
        f.box(0, -.152, h-.127, w+.132, .493, .243, 'Pale carving')
        f.box(0, -.183, 1.428, w+.206, .55, .194, 'Pale carving')
        f.box(0, -.137, h+.138, w+.187, .332, .136, 'Novelda limestone')
        upper_rail(f.child(d=-.07, z=h+.166), w, bays)


def tiled_roof(f, w, depth, rise, mat, rng, detail=0):
    a, b = w/2+.06, depth/2+.064
    if detail>1:
        rise = max(rise, .378*b)
    ridge = max(.069, a-.681*b)
    r = f.child(d=depth*.5)
    points = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0),
              (-ridge, 0, rise), (ridge, 0, rise)]
    if detail and mat!='Pizarra':
        # A continuous corrugated slope. Each ridge stops on the hip
        # instead of casting a black line onto a second roof underneath.
        r.shape(points, [(1, 2, 5), (3, 0, 4)], mat)
        clay = 'Golden tiles' if mat=='Red ochre' else 'Curved tiles'
        for start,end in ((-a,-ridge),(-ridge,ridge),(ridge,a)):
            count = max(1, round((end-start)/.177))
            for s in (-1, 1):
                def pair(t, lip):
                    x = start+(end-start)*t/count
                    run = min(1., (a-abs(x))/(a-ridge))
                    return [(x,s*b,lip), (x,(1.-run)*s*b,rise*run+lip)]
                for k in range(count):
                    coords = pair(k,0.)+pair(k+.5,.017)+pair(k+1,0.)
                    left = (0,2,3) if start==-a and k==0 else (0,2,3,1)
                    right = (2,4,3) if end==a and k==count-1 else (2,4,5,3)
                    faces = (left,right) if s<0 else (left[::-1],right[::-1])
                    r.shape(coords, faces, clay if k%4==2 else mat)
    else:
        r.shape(points, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], mat)
    if detail:
        for i, j in ((0, 4), (1, 5), (2, 5), (3, 4), (4, 5)):
            r.tube(points[i], points[j], .063, 'Red ochre' if mat!='Pizarra' else 'Oxidised lead', n=5)
    if detail>1:
        # Put the sills on the roof and the tails of the little pitched
        # caps into the slope. Narrow hips get fewer windows.
        span = ridge+.19*(a-ridge)
        colors = [pane(rng) for _ in range(5)]
        n = max(1,min(5,round(span*2/1.056)))
        sill,top,peak = .232*rise,.586*rise,.586*rise+.127
        front = -.768*b
        for i in range(n):
            x = span*((i+.5)*2/n-1.)
            r.prism([(x-.218,sill-.034),(x+.218,sill-.034),(x+.218,top-.011),
                     (x,peak-.011),(x-.218,top-.011)], front, b*(peak-sill)/rise, 'Ivory stucco')
            panel(r, x, front-.011, .413*rise, .302, .253*rise, colors[i])
            panel(r, x, front-.023, .413*rise, .033, .253*rise, 'Pale carving')
            for side in (-1,1):
                u,z = x+side*.267,top-.032
                cap = [(x,front-.047,peak),(u,front-.047,z),
                       (u,b*(z/rise-1),z),(x,b*(peak/rise-1),peak)]
                r.face(cap if side>0 else cap[::-1], 'Oxidised lead')
                r.tube(cap[0],cap[1],.017,'Oxidised lead',n=5)
    for i in range(rng.randint(1, 3)):
        c = r.child((1 if i%2 else -1)*a*rng.uniform(.391, .727),
                    b*rng.uniform(.517, .699) if i==2 else b*rng.uniform(.071, .246))
        h = rise+rng.uniform(.053, .371)
        c.box(0, 0, h*.5, .376, .343, h, rng.choice(('Colmenar stone', 'Rose stucco')))
        c.box(0, 0, h, .483, .436, .078, 'Pale carving')
        if detail:
            for side in (-1, 1):
                c.tube((side*.104, 0, h), (side*.104, 0, h+.241), .075, 'Burnt tile', .061, 5)


def cupola(foot, r, roof='Pizarra'):
    f = foot.child(name='Miradores • cupolas and pinnacles')
    lathe(f, [(-1.25, r), (.176, r), (.208, r+.091), (.276, r+.091),
              (.334, r), (1.049, r), (1.119, r+.107), (1.227, r+.119)],
          'Pale carving', 12)
    for i in range(12):
        g = spoke(f, r, 30.*i+15., .423)
        g.box(0, .028, .21, r*.263, .11, .557, 'Wrought rail')
        panel(g, 0, -.048, .196, r*.183, .451, 'Apartment 3' if i%3 else 'Apartment 1')
        g.box(-.227*r, .035, .261, .096, .139, .719, 'White marble')
    profile = [(1.191, r+.136), (1.283, r), (1.331, r*.959), (1.593, .921*r),
               (1.783, .776*r), (1.986, .573*r), (2.131, .317*r), (2.183, .12*r)]
    lathe(f, profile, roof, 24)
    for i in range(12):
        f.line([polar(w+.011, i*30., z) for z, w in profile], .029, 'Oxidised lead', 4)
    f.tube((0, 0, 2.075), (0, 0, 2.399), .119, 'Gold leaf', .071, 7)
    f.tube((0, 0, 2.299), (0, 0, 2.889), .051, 'Wrought rail', .018, 5)
    f.lump(0, 0, 2.324, .123, .123, .146, 'Patina', n=7, bands=3)
    f.light('Cupola uplight', (0, -r-.886, .47), 3.927, .519, 'ffb76e', (0, 0, 1.376))


def colours(f, h, span):
    f.tube((0, 0, 0), (0, 0, h), .029, 'Pale carving', .015, 6)
    f.lump(0, 0, h+.036, .056, .055, .062, 'Gold leaf', n=5, bands=3)

    def silk(i, j):
        t, v = i/21., j/12.
        curl = sin(8.73*t+.672*v)+.246*sin(15.3*t-1.3*v)
        return f.origin+xyz(t*span*(.914+.017*curl), span*.143*curl*t,
                            h-.046-span*((1.-v)/1.5+t*(.213+.086*curl)))

    banner = grid_mesh('Bandera de España', 21, 12, silk, ['Bandera • rojo', 'Bandera • gualda'])
    banner['breeze'] = 1.
    for face in banner.data.polygons:
        _, j = divmod(face.index, 12)
        face.material_index = int(3<=j<9)


def mirador(f, h, glass, mat):
    """A projecting iron-and-glass gallery across the first two floors."""
    f.box(0, -.133, h*.5, 1.138, .344, h, glass)
    for z in (0., h*.5, h):
        f.box(0, -.167, z, 1.292, .423, .086, mat)
        f.box(0, -.156, z+.07, 1.147, .357, .097, 'Casting')
    for i in range(5):
        x = (i-2)*.282
        f.box(x, -.326, h*.5, .032, .062, h, 'Casting')
    for j in (.116, .392, .617, .867):
        panel(f, 0, -.337, h*j, 1.141, .036, 'Casting')
    f.box(0, -.157, h+.081, 1.366, .485, .092, 'Pale carving')


def rooftop_garden(roof, w, depth, rng, hand, pergola=None):
    top = roof.child(z=.076, name='Azoteas • rooftop gardens')
    shade = rng.choice(('Granate', 'Awning green', 'Snow linen'))
    foliage_tones = ['Madrid leaf %d' % i for i in range(6)]
    for side in (-1, 1):
        g = top.child(side*w*.303, .46)
        g.box(0, 0, .163, .986, .441, .329, 'Rose stucco')
        g.box(0, 0, .314, 1.032, .483, .067, 'Burnt tile')
        bed = g.child(name='Azoteas • flower boxes')
        for j in range(4):
            x = (j-1.5)*.247
            h = rng.uniform(.139, .287)
            bed.spray(x, 0, .421, .194, .217, h, foliage_tones[rng.randint(1, 4)], rng,
                      n=5, shades=foliage_tones)
            for k in range(3):
                bed.lump(x+.083*(k-1), -.129, .431+.467*h+.045*sin(x*71+k),
                         .046, .044, .053, 'Summer pink' if side>0 else 'Saffron', n=5, bands=2)
    if depth>3.7 and (rng.random()<.63 if pergola is None else pergola):
        # The stairwell occupies the other half of the terrace.
        g = top.child(hand*w*.261, depth*.571)
        for x in (-.631, .631):
            for v in (-.811, .811):
                g.tube((x, v, 0), (x, v, 1.041+v*.132), .032, 'Dark walnut', n=5)
        for v in (-.811, .811):
            g.box(0, v, 1.035+v*.132, 1.451, .068, .069, 'Dark walnut')
        for i in range(7):
            x = (i-3)*.21
            tone = shade if i%2 else 'Snow linen'
            g.face([(x+u,v,1.072+v*.132) for u,v in
                    ((-.105,-.892),(.105,-.892),(.105,.892),(-.105,.892))], tone)
            panel(g, x, -.892, .914, .21, .082, tone)
    if rng.random()<.716:
        aerial = top.child(-hand*w*.256, depth*.584)
        aerial.tube((0, 0, .584), (0, 0, 1.276), .019, 'Oxidised lead', n=4)
        for i in range(3):
            aerial.box(0, 0, 1.043+i*.103, .496-i*.044, .024, .026, 'Casting')


def palace_block(f, side, width, depth, height, plaster, roof, rng, *, detail=1,
                 palace=False, turret=False):
    """A complete corner building, including the return towards the camera."""
    w, h = width, height
    floors = max(2, round((h-1.321)/1.132))
    base = f.child(z=.109)
    base.box(0, depth/2, (h-1.)/2, w, depth, h+1., plaster)
    for z, lip, thick, mat in ((1.33, .137, .113, 'Colmenar stone'), (h-.203, .103, .112, 'Pale carving'),
                              (h-.021, .173, .118, 'White marble')):
        base.box(0, depth*.5, z, w+lip, depth+lip, thick, mat)
    frontage(base, w, h, floors, max(3, round(w/1.051)), plaster, rng, detail, palace)
    g = base.child(side*w*.5, depth*.5, turn=side*90.)
    frontage(g, depth, h, floors, max(3, round(depth/1.041)), plaster, rng, detail, palace)
    if base.d.dot(xyz(0,1,0))<-.16:
        # Across both arms of Alcalá the upper storeys of the courtyard
        # elevation are visible above the neighbours' pitched roofs.
        court = base.child(d=depth, turn=180.)
        bays = max(3, round(w/1.232))
        storey = (h-1.397)/floors
        for i in range(bays):
            x = ((i+.5)/bays-.5)*w
            for j in range(floors):
                z = 1.397+(j+.53)*storey
                panel(court, x, -.021, z, .519, storey*.683, 'Colmenar stone')
                panel(court, x, -.039, z, .427, storey*.581, panes[(i+2*j)%5])
                panel(court, x, -.052, z, .026, storey*.581, 'Dark walnut')
    top = base.child(z=h+.044)
    if roof:
        tiled_roof(top, w, depth, rng.uniform(.634, 1.134), roof, rng, detail)
    else:
        top.box(0, depth*.5, .035, w, depth, .083, 'Tar and gravel')
        top.box(0, .054, .161, w, .131, .367, 'Ivory stucco')
        top.box(side*w*.489, depth*.5, .161, .132, depth, .371, 'Ivory stucco')
        top.box(-side*w*.157, depth*.557, .303, w*.364, depth*.314, .604, 'Colmenar stone')
        top.box(-side*w*.157, depth*.557, .631, w*.383, depth*.326, .094, 'Pizarra')
        panel(top, -side*w*.242, depth*.4-.012, .322, .279, .492, 'Dark walnut')
        panel(top, -side*w*.082, depth*.4-.012, .421, .381, .223, 'Apartment 1')
    if turret:
        cupola(top.child(side*(w/2-.937), 1.131), 1.074, turret)


def streetfronts():
    r = Random(117)
    # The facing blocks continue both tangents. The little gaps between
    # them expose side streets and give the dark roofs separate silhouettes.
    for side in (-1, 1):
        inner = (('Ochre stucco', 'Burnt tile'), ('Ivory stucco', 'Red ochre'),
                 ('Casa de ladrillo', None), ('Colmenar stone', 'Castilian clay'))
        q = flank+.243
        # Stop at the portico and Telefónica, which close the two vistas.
        for j, (w, h) in enumerate(((5.461, 4.491), (4.278, 4.763), (5.814, 4.329))):
            mat, cap = inner[(j+side+1)%4]
            f = street(side, radius, q+w*.5, 'Gran Vía • upper blocks')
            palace_block(f, -side, w, 3.871, h, mat, cap, r, detail=2 if j<2 else 1)
            if j==0 and side>0:
                colours(f.child(.982, .434, h+.078), 2.567, 1.093)
            q += w+(.73 if j==1 else .356)

        districts = (
            (5.94, 4.537, 'Novelda limestone', 'Castilian clay'),
            (4.63, 5.126, 'Salmón', 'Burnt tile'),
            (7.71, 6.058, 'Colmenar stone', None),
            (4.68, 5.94, 'Rose stucco', 'Red ochre'),
            (5.88, 4.779, 'Ivory stucco', None),
            (5.94, 5.41, 'Faded sage', 'Burnt tile'),
        )
        q = -6.84
        for j, (w, h, wall, roof) in enumerate(districts):
            if side<0:
                w *= .902 if j%2 else 1.124
                h += .66 if j in (0, 2) else -.341
                wall = ('Ivory stucco', 'Albero', 'Novelda limestone', 'Faded sage', 'Rose stucco',
                        'Colmenar stone')[j]
                roof = ('Red ochre', None, 'Pizarra', 'Castilian clay', 'Burnt tile', None)[j]
            f = street(side, 9.831, q+w*.5, 'Alcalá • palaces', 180.)
            dome = 'Cobre verde' if side<0 and j==1 else ('Pizarra' if side>0 and j==2 else False)
            palace_block(f, side, w, r.uniform(4.619, 5.853), h, wall, roof, r,
                         detail=2 if j<4 else 1, palace=j==2, turret=dome)
            q += w+(1.251 if j==1 else .418)

    materials = ('Salmón', 'Ivory stucco', 'Rose stucco', 'Ochre stucco',
                 'Novelda limestone', 'Casa de ladrillo', 'Faded sage')
    roofs = ('Burnt tile', 'Castilian clay', None, 'Red ochre', 'Castilian clay')
    for side in (-1, 1):
        for block,(low,high) in enumerate(walk_blocks):
            # Set back the corner at the fork to clear the back wall
            # of the last palace on each angled arm of Alcalá.
            b = min(-11.677, high-.864)
            a = low+.761
            count = round((b-a)/5.741)
            for j in range(count):
                w = (b-a)/count-.327
                v = a+(j+.5)*(b-a)/count
                foot = avenue.child(side*7.311, v, turn=-side*90., name='Alcalá • near terraces')
                depth,h=r.uniform(3.816,5.041),r.uniform(4.242,5.716)
                plaster,roof=r.choice(materials),r.choice(roofs)
                # A pair of planted azoteas breaks up the close ranks of
                # tile roofs. A slate cupola marks the cross street.
                garden=side>0 and (block,j) in ((1,0),(0,4))
                turret='Pizarra' if side>0 and (block,j)==(1,2) else False
                if side>0 and (block,j)==(0,5):
                    roof='Pizarra'
                palace_block(foot,side,w,depth,h,plaster,None if garden else roof,r,
                             detail=1,turret=turret)
                if garden:
                    rooftop_garden(foot.child(z=h+.153),w,depth,Random(1923+j),side,pergola=block==1)


def courtyards():
    rng = Random(516)
    extras = Random(1711)
    f = District('Manzanas • courtyards and terraces', 171, .021, spaced_dormers=True)
    for side in (-1, 1):
        for low, high in walk_blocks:
            a, b = low+.764, min(high-.591, 17.)
            rows = max(1, round((b-a)/5.716))
            depth = (b-a)/rows
            for j in range(rows):
                v = a+(j+.5)*depth
                x = max(12.896, (16.248+cs*(v+.5*depth))/sn)
                while x<39.36:
                    width = rng.uniform(4.826, 7.161)
                    u = side*(x+width/2.)
                    d = origin[1]+u*sin(radians(turn))+v*cos(radians(turn))
                    horizontal = origin[0]+u*cos(radians(turn))-v*sin(radians(turn))
                    x += width+rng.choice((.186, .539, 1.686))
                    mat = rng.choice(('cream', 'rose', 'white', 'redbrick', 'stone', 'sandstone'))
                    roof = rng.choice(('terracotta', 'slate', 'tile', 'redtile', 'tile'))
                    h = rng.uniform(4.128, 6.559)
                    if side>0 and 21.<u<27.:
                        h += 1.462
                    offset = rng.uniform(-2.3, 2.7)
                    yaw = turn+offset
                    # Trim the corners to the lot at this bearing. The
                    # shops keep their full frontage along the next street.
                    skew = abs(sin(radians(offset)))
                    lot = depth-.317-width*skew
                    width -= .166+depth*skew
                    style = rng.choice(('flat', 'hip', 'hip', 'gable'))
                    rise, dormers, chimneys = rng.uniform(.563, 1.133), rng.random()<.373, rng.randint(0, 3)
                    if abs(horizontal)<31. and d>-52.:
                        plaster = {'cream': 'Ivory stucco', 'rose': 'Salmón', 'white': 'Ivory stucco',
                                   'redbrick': 'Casa de ladrillo', 'stone': 'Colmenar stone',
                                   'sandstone': 'Warm sandstone'}[mat]
                        cap = {'terracotta': 'Castilian clay', 'slate': 'Pizarra', 'tile': 'Red ochre',
                               'redtile': 'Burnt tile'}[roof] if style!='flat' else None
                        face = Frame('Manzanas • balconies', horizontal, d, grade(d), yaw).child(
                            d=-lot*.5)
                        palace_block(face, -side, width, lot, h, plaster, cap, extras,
                                     detail=2 if dormers and d>-14. else 1)
                        if cap is None:
                            rooftop_garden(face.child(z=h+.153), width, lot, extras, -side)
                        if extras.random()<.36:
                            mirador(face.child(z=1.471), h*.47, pane(extras), 'Colmenar stone')
                    else:
                        f.house(horizontal, d, grade(d)-.381, width, lot, h+.49,
                                max(3, round(h/1.08)), mat, roof, radians(yaw), style=style,
                                rise=rise, bays=5, dormers=dormers, chimneys=chimneys)
    # A green copper belfry further up the hill, just above the eaves.
    belfry = Frame('Campanario • stone drum', -6.781, 28.172, grade(28.172), 12.7)
    belfry.box(0, 0, 3.131, 2.948, 2.834, 6.262, 'Novelda limestone')
    belfry.box(0, 0, 6.143, 3.068, 3.016, .193, 'White marble')
    for i in range(4):
        front = belfry.child(turn=90.*i).child(d=-1.478 if i%2 else -1.424)
        for x in (-1.239, 1.239):
            front.box(x, -.059, 3.04, .214, .141, 6.121, 'Colmenar stone')
        for z in (1.164, 2.725, 4.269):
            front.box(0, -.036, z-.189, 2.837, .173, .131, 'Pale carving')
            for x in (-.519, .519):
                sash(front.child(x, -.09, z), .557, .849, 'Apartment 1', arch=.277, detail=False)
    cupola(belfry.child(z=6.226), 1.323, 'Cobre verde')

    # A small stone portico on the next plaza, beyond the rows of planes.
    church = Frame('Plaza • baroque portico', -12.338, 27.321, grade(27.321), 10.8)
    church.box(0, 2.936, 1.849, 7.052, 5.872, 5.278, 'Salmón')
    church.box(0, .033, 2.316, 5.278, .562, 4.653, 'Colmenar stone')
    for z in (.257, 2.44, 4.441):
        church.box(0, -.317, z, 5.812, .861, .216, 'Pale carving')
    for i in range(-2, 3):
        x = i*1.178
        if i:
            corinthian(church.child(x, -.566, .344), 4.011, .182, 8)
        else:
            church.box(0, -.31, 1.369, 1.493, .142, 2.076, 'Dark walnut')
            sash(church.child(d=-.427, z=.457), 1.27, 1.196, 'Apartment 2', 'Pale carving', .547)
            sash(church.child(d=-.427, z=2.809), .767, .841, 'Apartment 3', 'Pale carving', .336)
    for side in (-1, 1):
        for z in (.522, 2.727):
            sash(church.child(side*1.726, -.392, z), .566, 1.142, 'Apartment 0', arch=.264)
        church.light('Portico lamps', (side*2.414, -1.771, .616), 23.963, .738,
                     'ffbc6c', (.842*side, 0, 3.825))
    church.prism([(-2.942, 4.441), (2.942, 4.441), (0, 5.621)], -.603, .81, 'Novelda limestone')
    for s in (-1, 1):
        church.beam((s*3.052, -.713, 4.421), (0, -.713, 5.674), .191, .264, 'Pale carving')
    church.tube((0, -.651, 4.933), (0, -.499, 4.933), .312, 'White marble', n=12)
    church.box(0, -.372, 5.937, .074, .051, .684, 'Casting')
    church.box(0, -.372, 6.021, .392, .054, .079, 'Casting')
    tiled_roof(church.child(d=.136, z=4.546), 7.169, 5.741, .973, 'Burnt tile', extras, 1)


def farola(f, h, candelabra=False):
    cast = 'Wrought rail'
    f = f.child(z=.109)
    # A fluted pedestal and cast scrolls below three opal lanterns at the point.
    if candelabra:
        f.box(0, 0, .079, .292, .287, .163, 'Granite')
        lathe(f, [(.113, .137), (.19, .137), (.233, .091), (.404, .083),
                  (.439, .099), (.478, .084), (.508, .049), (h-.589, .036),
                  (h-.519, .074), (h-.464, .039), (h-.13, .033)], cast, 8)
        for s in (-1, 1):
            f.line([(0, 0, h-.537), (s*.117, 0, h-.414), (s*.238, 0, h-.427),
                    (s*.291, 0, h-.344), (s*.291, 0, h-.295)], .024, cast, 5)
            f.tube((0, 0, h-.366), (s*.291, 0, h-.344), .024, cast, n=5)
    else:
        f.tube((0, 0, 0), (0, 0, h-.124), .044, cast, .026, 6)
        f.tube((0, 0, 0), (0, 0, .307), .081, cast, .057, 6)
    for k in ((-1, 0, 1) if candelabra else (0,)):
        g = f.child(x=k*.291, z=h-abs(k)*.17)
        g.tube((0, 0, -.16), (0, 0, -.109), .05, cast, .077, 6)
        g.tube((0, 0, -.115), (0, 0, .108), .069, 'Globe lamp', .104, 6)
        g.tube((0, 0, .103), (0, 0, .192), .131, cast, .028, 6)
        if candelabra:
            for j in range(4):
                a = pi*j/2
                g.tube((.072*cos(a), .072*sin(a), -.124), (.103*cos(a), .103*sin(a), .113),
                       .012, cast, n=4)
    f.light('Farola', (0, 0, h-.21), 14.24 if candelabra else 9.58, .341, 'ffb96e')


def plane_tree(foot, h, spread, rng):
    f = foot.child(z=.109, name='Paseo • trunks')
    pit = f.child(name='Marble tiles • gratings')
    slab(pit, 0, 0, .022, .621, .674, 'Topsoil')
    for s in (-1, 1):
        for j in range(4):
            slab(pit, s*(.132+.052*j), 0, .027, .024, .587, 'Casting')
    fork = (rng.uniform(-.055, .055), rng.uniform(-.069, .064), h*.368)
    f.tube((0, 0, 0), fork, h*.029, 'Plane bark', h*.021, 7)
    f.tube(fork, (fork[0], fork[1], h*.77), .058, 'Plane bark', .024, 6)
    canopy = f.child(name='Crown clusters • Madrid plane trees')
    # Each limb splits into an asymmetric fan of secondary boughs. The
    # sunward leaves get a lighter tone and a ragged translucent fringe.
    start = rng.uniform(0., pi)
    for j in range(8):
        a = start+j*2.4
        r = spread*rng.uniform(.54, .812)*(1.-j*.075)
        x, d = r*cos(a), r*sin(a)
        z = h*(.543+j*.044)+rng.uniform(-.089, .098)
        elbow = (x*.676, d*.688, z*.842)
        root = (fork[0], fork[1], fork[2]+.026*h*j)
        f.tube(root, elbow, .043, 'Plane bark', .023, 5)
        canopy.tube(elbow, (x, d, z), .027, 'Plane bark', .014, 5)
        for k in range(4):
            t = a+(k+.1)*1.543
            r0 = spread*rng.uniform(.222, .396)
            u = x+cos(t)*r0*.637
            v = d+sin(t)*r0*.772
            w = z+rng.uniform(-.137, .141)+.098
            light = (w/h-.524)*2.63-.621*u/spread
            index = max(0, min(4, round(1.434+light+rng.uniform(-.995, .913))))
            canopy.lump(u, v, w, r0*.926, r0*.891, r0*1.173, 'Madrid leaf %d' % index, rng, n=7, bands=3)
            for _ in range(42):
                b = rng.uniform(0., 2*pi)
                s = rng.uniform(-1.227, 1.34)
                edge = r0*rng.uniform(.827, 1.256)
                p = (u+edge*cos(b)*cos(s), v+edge*sin(b)*cos(s), w+edge*sin(s)*1.244)
                m = min(5, max(0, index+rng.choice((-1, 0, 0, 1, 1, 2))))
                leaf(canopy, p, rng.uniform(.071, .159), rng.uniform(.037, .071),
                     b+rng.uniform(-.723, .841), rng.uniform(-.103, .086), 'Madrid leaf %d' % m)


def parterre(a,b):
    # The very low planting runs straight along the paving, including
    # the turn around each lamp. Model the hedge at ground depth so its
    # ends can't sink behind the median as the camera tilts.
    bed=avenue.child(name='Paseo • parterres')
    rng=Random(round(1257*a))
    n=round((b-a)/.317)
    for s in (-1,1):
        x=s*.352
        last=None
        for j in range(n+1):
            d=a+(b-a)*j/n
            h=rng.uniform(.306,.37)
            w=rng.uniform(.203,.236)*(.83 if j in (0,n) else 1.)
            crest=[(x+u*w,d,z) for u,z in
                   ((-1.,.11),(-.92,h-.074),(-.47,h),(.52,h+.008),(.89,h-.063),(1.,.11))]
            if last is None:
                bed.face(crest[::-1],'Trimmed myrtle')
            else:
                for k in range(5):
                    bed.face([last[k],last[k+1],crest[k+1],crest[k]],'Trimmed myrtle')
                # Stagger clusters of geraniums along the trimmed tops.
                for k in range(3):
                    u=x+(k-1)*.117+rng.uniform(-.038,.038)
                    v=d-rng.uniform(.067,.257)
                    z=(h+last[2][2])*.5
                    r=rng.uniform(.05,.083)
                    tone='Summer pink' if j%10<7 else 'Saffron'
                    petals=[(u+r*cos(t),v+r*sin(t),z-.032) for t in (j+i*pi/2 for i in range(4))]
                    for i in range(4):
                        bed.face([petals[i-1],petals[i],(u,v,z+.081)],tone)
            last=crest
        bed.face(last,'Trimmed myrtle')


def paseo():
    rng = Random(198)
    foot = 'Paseo • lighting'
    farola(avenue.child(-.011, -3.483, name=foot), 1.922, True)
    for side in (-1, 1):
        for q in (1.566, 6.017, 10.316, 14.586, 18.718):
            plane_tree(street(side, 3.326, q, foot), rng.uniform(2.503, 3.227), .823, rng)
        for q in (3.887, 8.116, 12.112, 16.402):
            farola(street(side, 3.706, q, foot), 1.761)
        for q in (-5.416, -.568, 3.973, 8.873, 13.216, 17.433):
            plane_tree(street(side, 9.019, q, foot), rng.uniform(2.937, 3.507), .946, rng)
            farola(street(side, 8.657, q+1.686, foot), 1.754)
        for a, b in walk_blocks:
            a += 1.983
            b = min(-10.971, b-2.37)
            count = round((b-a)/4.764)
            for j in range(count+1):
                v = a+(b-a)*j/count
                plane_tree(avenue.child(side*6.262, v), rng.uniform(2.839, 3.621), .976, rng)
                if j<count:
                    farola(avenue.child(side*5.923, v+2.133, name=foot), 1.764)
    for a, b in medians:
        count = round((b-a)/4.572)
        for j in range(count):
            v = a+(b-a)*(j+.5)/count
            plane_tree(avenue.child(0, v), rng.uniform(2.671, 3.513), 1.117, rng)
        farola(avenue.child(0, a-.317, name=foot), 1.962, True)
        parterre(a,b)


def tyre(f, x, d, r):
    s = 1 if x>0 else -1
    f.tube((x-s*.054, d, r), (x, d, r), r, 'Tyre', n=7)
    f.tube((x, d, r), (x+s*.006, d, r), r*.546, 'Oxidised lead', n=6)


def saloon(f, tone):
    # Three separate shells keep the sloping glass and coachwork legible.
    def body(profile, material):
        vertices, polygons = [], []
        for j, (z, a, b, u, v) in enumerate(profile):
            vertices.extend([(-a*.843, u, z), (a*.843, u, z), (a, u+.059, z),
                             (b, v-.051, z), (b*.879, v, z), (-b*.879, v, z),
                             (-b, v-.051, z), (-a, u+.059, z)])
            if j:
                for k in range(8):
                    i = (j-1)*8+k
                    t = (j-1)*8+(k+1)%8
                    polygons.append((i, t, t+8, i+8))
        polygons.append(tuple(range(len(vertices)-8, len(vertices))))
        f.shape(vertices, polygons, material)

    body([(.059, .211, .208, -.544, .514), (.127, .234, .231, -.561, .534),
          (.213, .217, .219, -.519, .507)], tone)
    body([(.209, .213, .212, -.336, .408), (.342, .171, .174, -.127, .277)], 'Windscreen')
    body([(.34, .182, .185, -.134, .289), (.356, .167, .163, -.114, .269)], tone)
    f.box(0, -.555, .127, .196, .023, .051, 'Tyre')
    for s in (-1, 1):
        for d in (-.329, .336):
            tyre(f, s*.242, d, .081)
        f.box(s*.141, -.552, .163, .079, .039, .046, 'Headlamps')
        f.box(s*.156, .519, .162, .089, .027, .063, 'Brake lights')
        f.tube((s*.212, .073, .207), (s*.177, .077, .347), .016, tone, n=4)
        if tone=='Taxi':
            v = [(.226, .043, .211), (.226, .114, .211), (.24, -.108, .069), (.24, -.183, .069)]
            f.face([(s*x, d, z) for x, d, z in (v if s<0 else v[::-1])], 'Granate')
    if tone=='Taxi':
        f.box(0, .137, .383, .217, .069, .067, 'Clock numerals')


def autobus(f):
    """A low-floor blue municipal bus, down to the roof ventilators and route lights."""
    f.box(0, 0, .397, .668, 2.941, .629, 'City bus')
    f.box(0, 0, .526, .676, 2.866, .287, 'Windscreen')
    f.box(0, 0, .748, .679, 2.964, .093, 'Snow linen')
    f.box(0, .322, .844, .571, 1.241, .13, 'Pearl')
    f.box(0, -.791, .812, .479, .384, .063, 'Graphite')
    for j in range(7):
        f.box(0, .389+j*.072, .914, .412, .024, .018, 'Oxidised lead')
    f.box(0, -1.474, .478, .592, .039, .386, 'Windscreen')
    f.box(0, -1.503, .638, .31, .021, .057, 'Portico lantern')
    for side in (-1, 1):
        for d in (-.941, .893):
            tyre(f, side*.349, d, .134)
        f.box(side*.213, -1.473, .189, .174, .057, .064, 'Headlamps')
        f.box(side*.259, 1.476, .247, .067, .026, .214, 'Brake lights')
        f.box(side*.338, 0, .347, .017, 2.943, .047, 'Ivory stucco')
        for k in range(7):
            f.box(side*.342, (k-3)*.367, .548, .022, .033, .314, 'City bus')
    for d in (-1.247, .077):
        f.box(.344, d, .403, .027, .366, .539, 'Windscreen')
        f.box(.359, d, .407, .011, .027, .543, 'Pearl')


def traffic():
    rng = Random(421)
    for side, lanes in ((-1, ((-1.571, 4.633, 8.431, 14.416), (1.253, 6.589, 10.793),
                             (-2.577, .814, 5.641, 9.638), (-3.091, 6.758, 10.991))),
                        (1, ((-2.176, 1.267, 6.181, 10.914), (1.276, 4.765, 9.364),
                            (-2.373, .797, 4.603, 10.561), (-3.394, 6.967, 10.883)))):
        for lane, positions in enumerate(lanes):
            for i, q in enumerate(positions):
                o = inside+(outside-inside)*(lane+.5)/4.+rng.uniform(-.079, .067)
                is_bus = lane==2 and i==2 and side<0
                f = street(side, o, q, 'EMT • blue city bus' if is_bus else 'Alcalá • taxis and cars',
                           90. if lane>1 else -90.)
                if is_bus:
                    autobus(f)
                else:
                    saloon(f, paint[rng.choice((0, 0, 0, 1, 2, 3, 4, 4, 5))])
    for s in (-1, 1):
        for j, (a, b) in enumerate(medians):
            for k in range(4):
                x = (.777+(half_road-.777)*(k+.5)/4.)*s
                d = a+rng.uniform(.217, 2.977)
                while d<b:
                    f = avenue.child(x+rng.uniform(-.113, .107), d, turn=180. if s>0 else 0.,
                                     name='Paseo • traffic')
                    if k==3 and j==1 and s<0 and d<a+3.:
                        autobus(f)
                        d += 1.154
                    else:
                        saloon(f, rng.choice(paint))
                    d += rng.uniform(3.139, 7.336)
    for s in (-1, 1):
        for v in (-25.058, -45.391):
            for i in range(7):
                u = s*(1.631+3.1*i+rng.uniform(-.691, .613))
                saloon(avenue.child(u, v-.527*s, turn=90.*s, name='Paseo • traffic'), rng.choice(paint))


def pedestrians():
    rng = Random(1090)

    def walker(foot):
        f = foot.child(z=.109, turn=rng.uniform(-180., 180.), name='Paseo • pedestrians')
        h = rng.uniform(.356, .474)
        top = rng.choice(('Jacket', 'Shirt', 'Granate', 'Linen', 'Snow linen', 'Honey', 'Awning green'))
        legs = rng.choice(('Denim', 'Jacket', 'Tyre'))
        skin = rng.choice(('Umber', 'Clay', 'Apricot'))
        stride = rng.uniform(.009, .066)
        for s in (-1, 1):
            f.tube((s*.026, 0, .463*h), (s*.033, stride*s, .006), .023, legs, .017, 4)
            f.tube((s*.046, 0, .736*h), (s*.067, -stride*s, .441*h), .019, top, .012, 4)
        f.tube((0, 0, .427*h), (0, 0, .781*h), .047, top, .056, 6)
        f.lump(0, -.008, h*.86, .041, .039, .049, skin, n=6, bands=3)
        f.lump(0, .003, h*.936, .043, .043, .037, rng.choice(('Dark walnut', 'Tyre', 'Honey')),
               n=5, bands=2)

    for a in (-64, -51, -38, -27, -18, 11, 24, 39, 44, 61):
        walker(spoke(avenue, rng.uniform(2.852, 3.492), a))
    for side in (-1, 1):
        for i in range(28):
            # Walk on the house side of the tree pits. Stagger the
            # groups along each pavement without putting two feet together.
            q = .629+(i//2)*.951+rng.uniform(-.234, .217)
            x = rng.uniform(2.831, 2.992) if i%2 else rng.uniform(9.371, 9.568)
            walker(street(side, x, q, 'Paseo • pedestrians'))
        for j in range(14):
            walker(avenue.child(side*rng.uniform(6.648, 7.041), -22.047+j*.872+rng.uniform(-.25, .234)))
    for i in (-15, -12, -6, -5, 1, 3, 4, 12):
        walker(avenue.child(i*.31, -8.77+rng.uniform(-.341, .236), -.109))


group('10  •  Metrópolis')
metropolis()
pavement()
streetfronts()
courtyards()
paseo()
traffic()
pedestrians()
group('11  •  Telefónica and the rooftops')
telefonica()
rooftops()
guadarrama()
finish()
