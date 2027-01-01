"""Alsace. A winegrower's house, a sandstone well and a walk through the vines.

The view goes west-northwest, about 300 degrees, from the edge of the Rhine plain near Bergheim: the
three castles of Ribeauvillé on the left, Haut-Kœnigsbourg on the right and the summer evening sun
between them. The angles are drawn closer together than they are.
"""
from math import degrees
from random import Random
from hillside import key, moments
from country_homes import (Frame, arch_stones, broadleaf, camera, coping, finish,
                           flower_cluster, lane, laying_course, leaf, leafy_crown,
                           pot, sward, wall, window)

camera(191., 12.35, 3.82, .17)
turn = 29.
ca, sa = cos(turn*pi/180), sin(turn*pi/180)
village = Frame('Village square', turn=turn)
stonework = ('Vosges sandstone', 'Limestone rose', 'Rose ashlar', 'Old pink')
surface('Vosges sandstone', 'c99472', texture=('8e5c47', (8, 8, 8), .014))
surface('Limestone rose', 'ddb599', texture=('a67961', (7, 8, 6), .021))
surface('Rose ashlar', 'caae8b', texture=('ac7659', (5, 9, 6), .027))
surface('Old pink', 'b88268', texture=('8c5c4c', (8, 8, 6), .019))
surface('Kaysersberg ochre', 'ffe4aa', texture=('cc965d', (2, 2, 3), .022))
surface('Limewash', 'ffebbf', texture=('dbb17f', (2.8, 2.8, 2.1), .027))
surface('Apricot', 'eeb488', texture=('bc8664', (2.8, 2.8, 2.1), .026))
surface('Woodland door', '314735', texture=('153127', (15, 15, 2), .011))
surface('Moss joinery', '586440', texture=('253e28', (3, 3, 10), .013))
surface('Sky shutters', '659084', texture=('365955', (8, 8, 3), .007))
surface('Rye straw', 'dab170', texture=('af803d', (5, 11, 19), .012))
surface('Cuvée', '6a4977', texture=('35213b', (7, 6, 7), .007))
surface('Muscat', '493447', texture=('201832', (7, 6, 7), .007))
surface('Pinot', '362b52', texture=('191630', (7, 6, 7), .007))
surface('Rim', 'aa9e8a', .32, .74)
surface('Enamel', '215451', .31, .44)
surface('Tyres', '191919', .65)
surface('Cigogne • ivory', 'fffdf2', .79)
surface('Cigogne • black', '272632', .82)
surface('Cigogne • vermilion', 'c44226', .74)
surface('Bottle green', '194238', .211, .39)
surface('Vine wire', '877156', .77, .18)
surface('Old clay', '945139', .77, texture=('5a3333', (7, 7, 8), .024))
surface('Old clay • rose', 'b15b3d', .71, texture=('6b413b', (7, 7, 8), .023))
for i, (a, b) in enumerate((
    ('ae5333', '692e20'), ('a1472f', '803227'), ('bd7046', '8d3822'),
    ('9b4c34', '732e27'), ('a54129', '7c372b'), ('87422e', '61261d'),
)):
    surface('Hearth tile %d' % i, a, .65, texture=(b, (7, 7, 8), .018))


def fish_scales(eave, width, run, rise, rng, size=.271, weathered=False):
    # Rounded beaver-tail tiles. Alternate courses break over the joints and
    # overlap the row below. Leave the clay edges visible on the eave.
    front = -width/2
    eave.face([(front, 0, 0), (-front, 0, 0), (-front, run, rise), (front, run, rise)], 'Hearth tile 5')
    eave.box(0, .037, -.081, width, .229, .175, 'Walnut')
    length = sqrt(run**2 + rise**2)
    n, rows = max(1, round(width/size)), max(1, round(length/(size*.88)))
    tile = width/n
    pitch = length/rows
    for row in range(rows):
        stagger = row%2*.5
        for col in range(n + row%2):
            lo, hi = max(0., col-stagger), min(n, col-stagger+1)
            middle = front + (lo+hi)*tile/2
            radius = (hi-lo)*tile*.488
            tone = 'Hearth tile %d' % rng.choice((0, 1, 3, 3, 4, 5) if size>.4 else (0, 0, 1, 2, 2, 4))
            if weathered:
                tone = 'Old clay' if tone[-1] in '013' else 'Old clay • rose'
            start = row*pitch + rng.uniform(-.012, .012)
            def vertex(dx, y, z):
                return (middle+dx, (start+y)*run/length, (start+y)*rise/length+z)
            curve = [vertex(radius*cos(i*pi/6), .31*tile*(1-sin(i*pi/6)), .061)
                     for i in range(7)]
            ends = [vertex(-radius, pitch+.131, .004), vertex(radius, pitch+.131, .004)]
            lower = [(x, d, z-.044) for x, d, z in curve]
            faces = [(1, 0, 8, 7, 6, 5, 4, 3, 2)] + [(i, i+1, i+10, i+9) for i in range(6)]
            eave.shape(curve+ends+lower, faces, tone)


def saddle(f, width, depth, rise, rng, size=.271, small=False, weathered=False):
    half = depth/2
    for sign in (-1, 1):
        eave = f.child(0, sign*half, turn=0 if sign == -1 else 180)
        fish_scales(eave, width, half, rise, rng, size, weathered)
        for edge in (-1, 1):
            side = eave.child(edge*(width*.5-.044), turn=90)
            side.beam((-.08, 0, -.08), (half+.03, 0, rise-.058), .174, .121, 'Chestnut')
        eave.tube((-width*.5, -.051, -.047), (width*.5, -.051, -.047),
                  .059 if small else .084, 'Weathered copper', n=9)
    coping(f, (-width/2-.058, 0, rise+.021), (width/2+.055, 0, rise+.021),
           .096 if small else .153, rng)


def dormer(f, rng, light):
    f.box(0, .876, .592, 1.324, 1.478, 1.21, 'Walnut')
    front = f.child(0, -.135)
    pane = (0, .104, .884, .947)
    wall(front, 1.324, 1.149, [pane], 'Walnut', .278)
    window(front, pane, light, frame='Sage', case=None, bars=(2, 2))
    front.prism([(-.662, 1.135), (.662, 1.135), (0, 1.793)], 0, 1.704, 'Summer oak')
    for x in (-.31, -.16, 0, .16, .31):
        front.box(x, -.023, 1.444-.49*abs(x), .036, .044, .56-abs(x), 'Walnut')
    saddle(f.child(0, .594, 1.11, 90), 2., 1.61, .796, rng, .19, small=True)


def lantern(f):
    f.line([(0, 0, .267), (0, -.213, .396), (0, -.421, .327), (0, -.421, .185)],
           .019, 'Wrought iron')
    f.box(0, -.051, .21, .135, .122, .231, 'Wrought iron')
    f.tube((0, -.421, -.146), (0, -.421, .139), .097, 'Lamplight', .159, n=6)
    for i in range(6):
        a = i*pi/3
        f.tube((.096*cos(a), -.421+.096*sin(a), -.153),
               (.16*cos(a), -.421+.16*sin(a), .145), .012, 'Wrought iron', n=4)
    f.tube((0, -.421, .139), (0, -.421, .235), .189, 'Wrought iron', .046, n=6)
    f.tube((0, -.421, -.191), (0, -.421, -.147), .051, 'Wrought iron', .117, n=6)
    f.light('Wrought iron lantern', (0, -.472, -.199), 26., .31, 'ffbd71')


def doorway(f, hero):
    f.box(0, .111, 1.201, 1.65, .136, 2.402, 'Woodland door')
    at = f.child(z=1.635)
    at.face([(r*.766, -.037, t*.766) for r, t in
             ((cos(j*pi/28), sin(j*pi/28)) for j in range(29))], 'Window light 1')
    arch_stones(at, .772, .285, .318, stonework, 13)
    # Wrought fanlight grille and a double leaf with sunk panels.
    for j in range(1, 10):
        a = pi*j/10
        at.tube((0, -.076, 0), (.762*cos(a), -.076, .762*sin(a)), .019, 'Wrought iron', n=5)
    at.line([(.456*cos(i*pi/16), -.08, .456*sin(i*pi/16)) for i in range(17)], .019, 'Wrought iron')
    for s in (-1, 1):
        for j in range(6):
            f.box(.921*s, -.044, .137+.273*j, .32 if j%2==0 else .289,
                  .311, .266, stonework[(j+1)%4])
        f.box(.402*s, -.021, .812, .796, .096, 1.632, 'Woodland door')
        for x in (-.288, .288):
            f.box(.402*s+x, -.075, .806, .078, .043, 1.53, 'Moss joinery')
        for z in (.084, .728, 1.528):
            f.box(.402*s, -.075, z, .658, .051, .086, 'Moss joinery')
        f.lump(.108*s, -.134, .746, .066, .058, .073, 'Brasswork')
        f.lump(.398*s, -.126, 1.253, .068, .04, .073, 'Brasswork')
        f.line([(.402*s+.071*cos(i*pi/6), -.147, 1.165+.089*sin(i*pi/6)) for i in range(13)],
               .015, 'Brasswork')
    f.box(0, -.048, 1.632, 1.61, .131, .095, 'Walnut')
    for j in range(3):
        f.box(0, -.177-j*.32, -.052-.116*j, 2.133+j*.39, .363, .118, 'Limestone rose')
    lantern(f.child(1.527, 0, 2.016))
    if hero:
        f.light('Front stoop', (0, -.52, 2.25), 33, .4, 'ffbc65', (0, -1.15, -.3))


def cellar_door(f, joinery):
    # Broad oak boards, strapped with a pair of blacksmith's hinges.
    f.box(0, .094, 1.202, 1.687, .162, 2.408, 'Chestnut')
    f.box(0, -.053, 2.362, 2.087, .205, .248, 'Vosges sandstone')
    f.box(0, -.099, 2.532, 2.182, .257, .11, 'Dry lime')
    for j in range(9):
        f.box((j-4)*.179, .012, .962, .17, .124, 1.922, joinery)
    for j in range(4):
        f.box((j-1.5)*.38, -.048, 2.082, .332, .082, .228, 'Window light 2')
    for side in (-1, 1):
        f.box(side*.916, -.048, 1.117, .216, .195, 2.248, 'Rose ashlar')
        for k in range(3):
            f.box(side*.534, -.066, .346+.613*k, .743, .073, .079, 'Wrought iron')
        f.lump(side*.121, -.111, .918, .071, .058, .071, 'Brasswork')
    f.box(0, -.176, -.206, 1.979, .446, .361, 'Coursed stone')
    lantern(f.child(-1.273, 0, 2.191))


def braces(f, width, height, side, hero):
    # A pair of St Andrew's crosses on each gable, braces on the street side.
    for s in (-1, 1):
        a = f.child(s*width/2, -.044)
        opening = (width*.5-1.26) if side else width*.092
        a.box(-s*.104, 0, height/2, .195, .157, height, 'Walnut')
        a.box(-s*opening, .014, height/2, .132, .118, height, 'Chestnut')
        a.beam((-s*.145, 0, height-.126), (-s*(opening-.028), 0, .087),
               .148, .128, 'Chestnut')
        if side:
            a.beam((-s*.145, -.002, .097), (-s*(opening-.028), -.002, height-.124),
                   .134, .127, 'Chestnut')
        else:
            a.box(-s*width*.348, -.004, height/2, .123, .136, height, 'Walnut')
        if hero:
            a.box(-s*opening*.53, -.008, height*.464, opening-.14, .116, .104, 'Walnut')
    f.box(0, -.067, .028, width+.105, .189, .177, 'Chestnut')
    f.box(0, -.161, .042, width+.108, .038, .038, 'Summer oak')


def gable(f, width, z, rise, rng, hero):
    a = f.child(z=z)
    a.prism([(-width/2, 0), (width/2, 0), (0, rise)], .001, .221, 'Kaysersberg ochre')
    a.box(0, -.063, -.012, width+.187, .179, .187, 'Chestnut')
    for sign in (-1, 1):
        a.beam((sign*width/2, -.051, -.033), (0, -.051, rise), .147, .154, 'Chestnut')
        for x in (1.214, 2.37):
            h = rise*(1.-x*2/width)
            a.box(sign*x, -.062, h/2, .113, .11, h, 'Walnut')
    if hero:
        for bar in (1.68, 2.48):
            a.box(0, -.061, bar, width*(1.-bar/rise), .132, .124, 'Chestnut')
        a.box(0, -.059, (2.409+rise)/2, .121, .141, rise-2.409, 'Chestnut')
        for side in (-1, 1):
            a.beam((0, -.053, 1.691), (side*.844, -.053, 2.469), .106, .108, 'Walnut')
    window(a.child(d=-.192), (0, .316, 1.086, 1.09), 1 if hero else 5, 'Walnut', None,
           'Sage', (2, 2), simple=not hero, boxes=(rng, 'Poppy') if hero else None)


def cellar_sign(f):
    """A gilded bunch of grapes on the lid of a coopered wine cask."""
    lantern(f.child(z=.926))
    f.tube((0, -.029, 0), (0, -.178, 0), .482, 'Weathered copper', n=20)
    f.tube((0, -.166, 0), (0, -.212, 0), .421, 'Chestnut', n=20)
    for i in range(4):
        for j in range(4-i):
            x = (j-(3-i)*.5)*.129
            f.lump(x, -.228, .109-i*.113, .067, .032, .071, 'Rye straw', n=6, bands=3)
    f.line([(0., -.246, .127), (.047, -.249, .274), (.173, -.246, .331)], .021, 'Brasswork')
    f.lump(-.096, -.244, .232, .118, .044, .069, 'Moss joinery')


def winemaker(parent, rng, hero=True, color='Limewash', width=11.04,
              depth=7.83, stories=3, shutters='Sage'):
    base = .358
    floors = (0, 2.778, 5.25, 7.718)[:stories+1]
    eave = floors[-1]
    root = parent.child(z=base)
    root.box(0, 0, -.238, width, depth, .479, 'Coursed stone')
    roof = root.child(z=eave-.308, name='Biberschwanz • Lapped clay' if hero else 'Cottage tiles')
    rise = .447*depth if hero else rng.uniform(.413, .498)*depth
    saddle(roof, width+.586, depth+.665, rise+.32, rng, .309 if hero else .391,
           weathered=not hero and shutters in ('Sky shutters', 'Walnut'))
    for s in (-1, 1):
        edge = root.child(s*width/2, turn=90*s)
        gable(edge, depth, eave, rise+.014, rng, hero and s<0)
    for i in range(4):
        side = i%2 == 1
        span, offset = (depth, width/2) if side else (width, depth/2)
        f = root.child(turn=-90*i).child(d=-offset)
        if i > 1:
            f.box(0, .11, eave/2, span, .22, eave, color)
            f.box(0, -.054, eave-.115, span+.027, .11, .162, 'Walnut')
            for x in (-span*.262, 0, span*.262):
                for j in range(stories):
                    window(f.child(x, -.2), (0, floors[j]+.56, 1.011, 1.33),
                           4 if j%2 else 2, 'Walnut', None, simple=True)
            continue
        face = f.child(name='Carpentry and shutters')
        if shutters=='Sky shutters' and side:
            cellar_sign(face.child(1.796, 0., 1.193))
        for j in range(stories):
            z0 = floors[j]
            h = floors[j+1] - z0
            section = face.child(z=z0)
            if j:
                braces(section, span, h, side, hero)
            openings = []
            centers = [0] if side else [-span*.282, 0., span*.282]
            for k, x in enumerate(centers):
                if not side and j==0 and k==1:
                    openings.append((0., 0., 1.62, 2.386))
                    if hero or stories==3:
                        doorway(section, hero)
                    else:
                        cellar_door(section, 'Summer oak' if shutters=='Sage' else 'Sky shutters')
                    continue
                dims = (x, .53 if j else .633, 1.335 if hero else 1.034, 1.501 if hero else 1.349)
                openings.append(dims)
                light = (1, 2, 0, 2, 0, 1, 1, 3, 2)[j*3+k] if hero else rng.choice((0, 2, 3, 4, 4, 5))
                planter = None
                if (hero and (j or side)) or (not hero and j==1 and k==2):
                    planter = (rng, 'Poppy')
                elif shutters=='Sky shutters' and side and not j:
                    planter = (Random(329), 'Rose')
                window(section, dims, light, frame='Walnut', case=None if j else 'Limestone rose',
                       shutters=shutters if j or side or x>0 else None,
                       shade=.12 if light==2 else 0., simple=not hero,
                       boxes=planter)
            wall(section, span, h, openings, color if j or not hero else 'Kaysersberg ochre')
        f.box(0, -.082, eave-.051, span+.198, .205, .183, 'Chestnut')
        for sign in (-1, 1):
            for k in range(9):
                w = .304 if (k+side)%2 else .53
                f.box(sign*(span-w+.055)/2, -.023, .145+.307*k, w, .103, .298, stonework[k%4])
        laying_course(f, -span/2, span/2, -.062, -.176, .16, .367, .604, stonework, rng)
    for s in (-1, 1):
        x = (width/2-.086)*s
        root.line([(x, -depth/2-.38, eave), (x, -depth/2-.378, eave-.213),
                   (x, -depth/2-.159, eave-.468), (x, -depth/2-.159, -.087),
                   (x, -depth/2-.294, -.261)], .056, 'Weathered copper')
        for z in (1., 3.87, 6.57):
            if z < eave:
                root.box(x, -depth/2-.155, z, .146, .131, .059, 'Wrought iron')
        if hero:
            dormer(root.child(s*1.868, -depth/2+.471, eave+.329), rng, 0 if s<0 else 1)
    chimney = root.child(-width*.242, .276, eave+rise-.612)
    chimney.box(0, 0, .668, .754, .631, 1.473, 'Limestone rose')
    for k in range(6):
        laying_course(chimney, -.386, .386, -.295, .316+.186*k, .083, .19, .393, stonework, rng)
    chimney.box(0, 0, 1.335, .882, .771, .137, 'Rose ashlar')
    chimney.box(0, 0, 1.463, .655, .541, .138, 'Wall shadow')
    chimney.box(0, 0, 1.586, .94, .792, .119, 'Old pink')
    if not hero and shutters=='Sky shutters':
        stork(chimney)
    if not hero and color=='Apricot':
        dormer(root.child(-width*.144, -depth/2+.523, eave+.308), Random(221), 1)
    if hero:
        for j in (0, 1):
            for k in (-1, 0, 1):
                z = floors[j+1] + 1.
                root.light('Window lanterns', (k*width*.282, -depth/2-.57, z), 5.75, .53, 'ffb660',
                           (k*width*.282, -depth/2, z-.41))


def draw_well(f):
    f.tube((0, 0, -.03), (0, 0, .112), .898, 'Limestone rose', n=8)
    f.tube((0, 0, .108), (0, 0, .192), .809, 'Vosges sandstone', n=8)
    f.tube((0, 0, .179), (0, 0, .781), .732, 'Rose ashlar', n=8)
    f.tube((0, 0, .756), (0, 0, .884), .818, 'Limestone rose', n=8)
    f.tube((0, 0, .883), (0, 0, .891), .553, 'Wall shadow', n=8)
    for k in range(8):
        facet = f.child(turn=45*k+22.5)
        for s in (-1, 1):
            facet.box(s*.228, -.679, .479, .043, .069, .493, 'Old pink')
            facet.box(0, -.68, .482+s*.226, .482, .064, .045, 'Old pink')
            for t in (-1, 1):
                facet.beam((s*.153, -.697, .479), (0, -.697, .479+t*.155), .048, .038, 'Dry lime')
        facet.lump(0, -.709, .479, .065, .043, .072, 'Vosges sandstone')
    iron = 'Wrought iron'
    for s in (-1, 1):
        f.tube((s*.634, 0, .873), (s*.634, 0, 1.899), .036, iron)
        for z in (.924, 1.913):
            f.tube((s*.634, 0, z-.055), (s*.634, 0, z+.056), .074, iron, .054)
        f.line([(s*.634*cos(i*pi/20), 0, 1.899+.532*sin(i*pi/20)) for i in range(11)], .031, iron)
        f.line([(s*(.439+.225*cos(i*pi/12)), -.013, 2.233+.213*sin(i*pi/12)) for i in range(21)],
               .018, iron, 5)
    f.lump(0, 0, 2.451, .129, .116, .141, 'Brasswork')
    f.tube((0, 0, 2.421), (0, 0, 2.686), .054, iron, .012)
    f.tube((0, 0, 1.426), (0, 0, 2.418), .023, 'Rye straw')
    f.tube((0, 0, .919), (0, 0, 1.306), .142, 'Summer oak', .212, 12)
    f.line([(.202*cos(i*pi/12), 0, 1.279+.238*sin(i*pi/12)) for i in range(13)], .014, iron)
    for z, r in [(.984, .172), (1.264, .221)]:
        f.tube((0, 0, z), (0, 0, z+.031), r, iron, n=12)


def bicycle(f):
    for x in (-.629, .629):
        for r, gauge, mat in ((.398, .032, 'Tyres'), (.368, .018, 'Rim')):
            f.line([(x + r*cos(i*pi/16), 0, .431+r*sin(i*pi/16)) for i in range(33)], gauge, mat)
        for i in range(16):
            a = i*pi/8
            f.tube((x, 0, .431), (x+.363*cos(a), 0, .431+.363*sin(a)), .005, 'Rim', n=4)
    f.line([(-.629, 0, .431), (-.248, 0, .953), (.382, 0, .951), (-.087, 0, .38),
            (-.629, 0, .431)], .028, 'Enamel')
    f.line([(-.087, 0, .38), (-.28, 0, 1.035)], .033, 'Enamel')
    f.line([(.629, 0, .431), (.389, 0, 1.013), (.428, 0, 1.163)], .031, 'Enamel')
    f.lump(-.296, 0, 1.043, .175, .124, .046, 'Walnut')
    f.tube((.42, -.264, 1.15), (.42, .264, 1.15), .022, 'Rim')
    for s in (-1, 1):
        f.tube((.428, .24*s, 1.15), (.268, .248*s, 1.138), .027, 'Walnut')
        f.box(.644+s*.204, 0, 1.045, .025, .316, .314, 'Summer oak')
        for k in range(6):
            f.box(.643, s*.155, .929+.049*k, .403, .018, .043, 'Rye straw')
    f.tube((-.087, -.074, .38), (-.087, -.049, .38), .12, 'Wrought iron', n=12)
    f.tube((-.087, -.081, .38), (.02, -.081, .258), .016, 'Rim')
    f.tube((.02, -.19, .258), (.02, -.076, .258), .034, 'Walnut')


def stork(chimney):
    """A white stork high above the cellar, tended reeds caught on an iron tray."""
    f = chimney.child(z=1.641, turn=-95., name='Cigogne')
    rng = Random(183)
    f.tube((0, 0, -.006), (0, 0, .082), .656, 'Wrought iron', .706, 14)
    f.tube((0, 0, .057), (0, 0, .341), .649, 'Chestnut', .773, 13)
    for i in range(59):
        a = 2.39996*i
        z = rng.uniform(.083, .368)
        r = .628+.26*z
        w = rng.uniform(.226, .442)
        tip = rng.uniform(-.071, .127)
        f.tube((r*cos(a)+w*sin(a), r*sin(a)-w*cos(a), z),
               (r*cos(a)-w*sin(a), r*sin(a)+w*cos(a), z+tip),
               rng.uniform(.018, .039), rng.choice(('Branch', 'Summer oak', 'Chestnut', 'Aged limb')),
               .017, 4)
    f.tube((0, 0, .319), (0, 0, .356), .557, 'Rye straw', n=12)
    # The two vermilion legs are separate in profile, even at the low sun.
    for side in (-1, 1):
        f.line([(.12*side, .08*side, .291), (.093*side+.021, .085*side, .587),
                (.041*side, .086*side, .831)], .032, 'Cigogne • vermilion', 6)
    f.lump(.05, 0., .923, .411, .199, .221, 'Cigogne • ivory', n=10, bands=6)
    for side in (-1,1):
        f.lump(.269, .079*side, .934, .321, .119, .16, 'Cigogne • black', n=9, bands=4)
        f.lump(.064, .119*side, 1.011, .281, .096, .133, 'Cigogne • ivory', n=8, bands=4)
    f.tube((-.238, 0, .968), (-.288, 0, 1.314), .131, 'Cigogne • ivory', .078, 8)
    f.tube((-.288, 0, 1.292), (-.205, 0, 1.533), .079, 'Cigogne • ivory', .086, 8)
    f.lump(-.217, 0, 1.538, .167, .109, .119, 'Cigogne • ivory', n=9, bands=5)
    f.tube((-.318, 0., 1.542), (-.754, 0., 1.458), .065, 'Cigogne • vermilion', .009, 6)
    f.lump(-.266, -.097, 1.574, .024, .019, .026, 'Cigogne • black')


def barriques(f, rng):
    """Staves of two wine casks, with a small tasting board on the nearer one."""
    for x, d, turn in [(-.35, -.141, 21.), (.386, .137, 48.)]:
        barrel = f.child(x, d, turn=turn)
        for h0, h1, r0, r1 in [(0., .438, .312, .369), (.438, .876, .369, .312)]:
            for k in range(12):
                a, b = k*pi/6, (k+1)*pi/6
                barrel.face([(r*cos(t), r*sin(t), z) for t, z, r in
                             ((a,h0,r0), (b,h0,r0), (b,h1,r1), (a,h1,r1))],
                            rng.choice(('Summer oak', 'Mellow oak', 'Aged limb')))
        for z in (.029, .162, .729, .841):
            r = .328+.126*min(z, .876-z)
            barrel.tube((0, 0, z-.026), (0, 0, z+.026), r, 'Weathered copper', n=12)
        barrel.tube((0, 0, .823), (0, 0, .864), .309, 'Summer oak', n=12)
        barrel.tube((0, 0, .861), (0, 0, .894), .054, 'Chestnut', n=8)
    f.box(-.35, -.141, .918, .722, .526, .06, 'Summer oak')
    for j in range(2):
        x, y = -.473+.144*j, -.213+.061*j
        f.tube((x, y, .948), (x, y, 1.174), .056, 'Bottle green', .054, n=7)
        f.tube((x, y, 1.169), (x, y, 1.227), .054, 'Bottle green', .021, n=7)
        f.tube((x, y, 1.22), (x, y, 1.308), .022, 'Bottle green', n=7)
        f.tube((x, y, 1.275), (x, y, 1.314), .025, 'Brasswork', n=7)
        f.tube((x, y, 1.021), (x, y, 1.113), .058, 'Old plaster', n=7)


def harvest(f):
    """A low willow pannier of purple pinot grapes and a few broad leaves."""
    rng = Random(437)
    f.tube((0, 0, .014), (0, 0, .346), .249, 'Summer oak', .339, 12)
    for k in range(4):
        z = .051+.092*k
        f.tube((0, 0, z), (0, 0, z+.034), .269+.276*z, 'Rye straw', n=12)
    f.tube((0, 0, .326), (0, 0, .352), .334, 'Wall shadow', n=12)
    f.line([(.314*cos(i*pi/12), 0., .326+.311*sin(i*pi/12)) for i in range(13)],
           .024, 'Rye straw', 5)
    for i in range(25):
        a = i*2.4
        r = sqrt(i)*.054
        f.lump(r*cos(a), r*sin(a), .456-.316*r, .067, .067, .081, rng.choice(('Pinot', 'Cuvée')), rng, 5, 2)
    for k in range(5):
        a = k*1.256
        leaf(f, (.167*cos(a), .167*sin(a), .458), .193, .094, a, -.132, 'Vine leaf 3')


def courtyard(rng):
    cellar = village.child(d=-3.915, name='Front garden')
    draw_well(village.child(4.463, -5.782, .034, -4.))
    bicycle(village.child(-4.863, -4.514, .032, -11))
    harvest(village.child(-3.827, -4.945, .033, -24.))
    harvest(village.child(-3.234, -4.662, .033, 38.))
    barriques(village.child(-6.219, -3.46, .042, 19.), rng)
    barriques(village.child(7.263, -3.359, .042, -32.), rng)
    beds = cellar.child(name='Sedum & catmint • terracotta pots')
    for x, y, r in ((-1.63, -.782, .494), (1.654, -.544, .52), (-1.261, -.637, .307),
                    (1.875, -.831, .368), (4.728, -.312, .349)):
        pot(cellar, x, y, 0, r)
        flower_cluster(beds, x, y, r+.043, r*.774, rng, 'Poppy', 21)
    climber = cellar.child(name='Sedum & catmint • grapes on limestone')
    for chain in range(3):
        path = []
        for j in range(63):
            u = j/62
            x = -4.322 + .11*sin(u*22+chain) + max(0, (u-.559)*6.74)
            z = min(.56, u)*4.97 + .102*sin(u*32+chain)
            path.append((x, -.169, z))
            for _ in range(5):
                p = (x+rng.uniform(-.137, .135), -.241, z+rng.uniform(-.136, .136))
                leaf(climber, p, .157, .069, rng.uniform(0, 2*pi), rng.uniform(-.159, .065),
                     'Vine leaf %d' % rng.randrange(5))
        climber.line(path, .019, 'Branch', n=5)


def cottages():
    winemaker(village, Random(102))
    courtyard(Random(423))
    cottages = village.child(name='Neighbouring cellars')
    rng = Random(611)
    # Stagger the neighbours and open an alley on the east side of the well.
    for x, d, a, w, n, color, shutter in (
        (-22.82, 1.28, 2., 8.42, 3, 'Kaysersberg ochre', 'Walnut'),
        (-12.999, 1.61, -3., 7.85, 2, 'Apricot', 'Sage'),
        (13.686, 1.217, 59., 7.91, 2, 'Limewash', 'Sky shutters'),
        (22.18, 2.334, 5., 8.38, 3, 'Apricot', 'Walnut'),
        (-5.993, 11.726, 28., 7.26, 2, 'Kaysersberg ochre', 'Walnut'),
        (6.173, 11.633, -1., 7.46, 2, 'Limewash', 'Sage'),
    ):
        winemaker(cottages.child(x, d, .005, a), rng, False, color, w, 6.32, n, shutter)
    for x, angle in ((31.93,-32.), (-32.5,6.)):
        winemaker(cottages.child(x, 1.916, .005, angle), Random(418), False,
                  'Kaysersberg ochre', 7.261, 6.32, 2, 'Walnut')
    for x, d, h in ((-11.94, -5.649, 6.925), (8.358, -5.12, 5.223), (-18.481, -3.56, 8.49),
                    (18.264, -3.381, 6.735), (-7.246, 1.78, 6.35), (7.443, 6.889, 7.07),
                    (26.55, -3.41, 9.637), (28.38, -.41, 6.765), (-25.78, -3.31, 7.692)):
        trunk = village.child(x, d, .048, name='Pear trees')
        trunk.tube((0, 0, -.052), (0, 0, .039), .649, 'Dry lime', n=12)
        trunk.tube((0, 0, .021), (0, 0, .047), .563, 'Potting soil', n=12)
        broadleaf(trunk, h, rng, spread=.941, detailed=abs(x)<21)
    # Lime and limestone setts, with a continuous retaining course at the edge.
    pave = village.child(name='Hand-laid limestone paving')
    pave.box(0, 5.715, -.212, 75., 25.41, .422, 'Coursed stone')
    colors = ('e0cdb1', 'af9983', 'c6ac91', 'c6b49f', 'b1927a', 'ccb398')
    for j, c in enumerate(colors):
        surface('Village sett %d' % j, c, texture=('836955', (4, 4, 6), .012))
    setts = village.child(name='Marble tiles • cobbled square')
    for row in range(45):
        d = -6.813+.268*row
        for i in range(205):
            x = -36.908+.361*i+.178*(row%2)
            if d > -3.86 and abs(x)<5.439:
                continue
            setts.box(x, d, .013, rng.uniform(.336, .355), .251, rng.uniform(.039, .065),
                      'Village sett %d' % rng.randrange(6))
    laying_course(village, -35., 35., -6.955, -.023, .223, .232, .664, stonework, rng)


surface('Late summer', 'ab9e49', texture=('506031', (1.73, 1.77, 1.), .132))
surface('Weathered track', 'efd1a3', texture=('a77e4d', (6.1, 5.7, 3.), .047))
surface('Dry verge', 'b2975d', texture=('776236', (2.5, 2.9, 3.), .062))
surface('Mellow oak', '91603a', texture=('5e4127', (15, 15, 3), .022))
surface('Unlit slit', '2a2226', texture=('1d181c', (2., 2., 2.), .01))
for i, tint_ in enumerate(('5c4821', '8f5725', 'b65b21', 'd17d23', 'ecaa2f')):
    surface('October leaf %d' % i, tint_, .74)


def trail(d):
    return 1.391 + 2.482*cos((d+3.84)*.214) + .794*cos((d+15)*.089)


def track_width(d):
    return .861+.112*sin(.54*d+.17)+.052*cos(1.054*d)


def grade(x, d):
    along = min(0., ca*d-sa*x+6.916)
    lane = min(1., max(0., abs(x-trail(d))-track_width(d)-.12))
    roll = .205*sin(.317*x-.13*d)+.124*cos(.59*x+.455*d)+.042*sin(2.41*x+1.31*d)
    return -.107 + along*.055 + min(1., -along*.35)*(.19*lane+roll*(.27+.73*lane))


def vendanges():
    """A handcart returning to the cellar, with the last baskets still coming in."""
    surface('Madder red', 'bf3926', texture=('6d1713', (5, 24, 19), .004))
    surface('Linen', 'fff3cf', texture=('c1ae83', (19, 22, 18), .002))
    surface('Indigo', '364662', texture=('192638', (16, 12, 14), .003))
    surface('Ochre cotton', 'e59424', texture=('a25e1a', (11, 8, 8), .004))
    surface('Suntan', 'c98256')
    iron, red = 'Wrought iron', 'Madder red'
    d = -12.7
    x = trail(d)
    turn = atan2(1., trail(d+.5)-trail(d-.5))
    a, b = cos(turn), sin(turn)
    z = grade(x,d)
    w = Frame('Vendanges • handcart', x, d, z, degrees(turn))

    def floor(u, v):
        return grade(x+a*u-b*v, d+b*u+a*v)-z

    def picker(p, shirt, stride, pulling):
        # The pickers face along +x. The brim and ribbon give them a silhouette at phone size.
        for side in (-1, 1):
            step = side*stride
            p.lump(step+.049, side*.126, .074, .165, .073, .069, 'Chestnut', n=8)
            knee = (.088+step*.45, side*.12, .494)
            p.tube((step, side*.126, .097), knee, .077, 'Indigo', .089)
            p.tube(knee, (0, side*.103, .91), .09, 'Indigo', .11)
            cuff = (.053, side*.233, 1.116)
            hand = (-.061, side*.309, .884) if pulling else (.393, side*.258, 1.007)
            p.tube((.104, side*.164, 1.337), cuff, .091, shirt, .074)
            p.tube(cuff, hand, .058, 'Suntan', .043)
            p.lump(*hand, .061, .059, .074, 'Suntan')
        p.tube((0, 0, .83), (.09, 0, 1.335), .189, shirt, .218, n=9)
        p.lump(.09, 0, 1.312, .212, .242, .12, shirt)
        p.tube((.08, 0, 1.35), (.12, 0, 1.454), .112, red)
        p.lump(.137, 0, 1.545, .146, .131, .173, 'Suntan', n=9, bands=6)
        p.lump(.054, 0, 1.583, .113, .139, .137, 'Chestnut')
        p.tube((.135, 0, 1.622), (.135, 0, 1.652), .301, 'Rye straw', .283, 16)
        p.tube((.135, 0, 1.644), (.135, 0, 1.783), .183, 'Rye straw', .135, 11)
        p.tube((.135, 0, 1.658), (.135, 0, 1.707), .187, red, .163, 11)
        if not pulling:
            harvest(p.child(.406, 0, .648, 90.))

    # The axle follows the crossfall and both shafts end at the puller's hands.
    axles = [(0., s*.609, .493+floor(0.,s*.609)) for s in (-1,1)]
    w.tube(*axles, .069, iron)
    start = floor(1.95,0.)
    for s, axle in zip((-1,1),axles):
        hub = w.child(*axle)
        for k in range(12):
            t = k*pi/6
            hub.tube((0,0,0), (.445*cos(t),0,.445*sin(t)), .028, red, .019, 5)
        for radius, gauge, mat in ((.435,.046,red), (.478,.022,iron)):
            hub.line([(radius*cos(i*pi/16), 0, radius*sin(i*pi/16)) for i in range(33)], gauge, mat, 6)
        hub.tube((0, -s*.098, 0), (0, s*.086, 0), .12, red, .085, 9)
        hub.tube((0, s*.081, 0), (0, s*.112, 0), .058, 'Brasswork')
        w.beam((-.84, s*.309, .532), (1.959, s*.309, start+.883), .073, .066, red)
        for t in (-1,1):
            w.box(t*.799, s*.452, .809, .074, .067, .543, red)
        for i in range(3):
            mat = 'Summer oak' if i < 2 else red
            w.box(.013, s*.499, .748+i*.124, 1.709, .043, .104, mat)
            w.box(s*.843, 0, .744+i*.124, .051, .942, .107, mat)
    w.box(0,0,.633,1.724,1.023,.11,'Mellow oak')
    harvest(w.child(-.427, .038, .69, 37.))
    harvest(w.child(.339, -.054, .69, -39.))
    # A tall rear lamp picks out the far wheel and the curved edge of the lane.
    w.line([(-.811,-.46,1.),(-.811,-.46,1.591),(-1.029,-.46,1.591),(-1.029,-.46,1.48)],.021,iron)
    chimney = surface('Amber glass', 'f0ba79', .23, glow=3.)
    source = chimney.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for frame, phase in moments:
        key(source,'default_value',dict(day=0, evening=.94, night=4., dawn=1.2, dusk=2.5)[phase],frame)
    w.tube((-1.029,-.46,1.218),(-1.029,-.46,1.467),.082,'Amber glass',.104,6)
    for side in (-1,1):
        w.tube((-1.029,-.46+side*.089,1.227),(-1.029,-.46+side*.098,1.481),.013,iron,n=5)
    for h in (1.202,1.472):
        w.tube((-1.029,-.46,h),(-1.029,-.46,h+.044),.121,iron,.084,6)
    w.light('Storm lantern',(-1.084,-.543,1.187),17.,.14,'ffb95b')
    picker(w.child(1.95, 0, start), 'Linen', .259, True)
    d2 = -22.8
    x2 = trail(d2)-.31
    picker(Frame('Vendanges • returning picker',x2,d2,grade(x2,d2),104.),'Ochre cotton',-.227,False)


def vineyard():
    rng = Random(237)
    lane(-88, 13, 36, trail, track_width, grade, 'Late summer', 'Weathered track', 'Dry verge')
    turf = Frame('Ground cover • vetch and clover')
    colors = ['Vine leaf %d' % i for i in (0, 1, 2, 3, 4)] + ['Rye straw']
    buds = ['Blossom petal %d' % i for i in (0, 1, 2, 3)]
    for i in range(13767):
        d = rng.uniform(-86, 3.)
        width = track_width(d)
        x = (rng.uniform(-23, 23) if i%5 else
             trail(d)+rng.choice((-1, 1))*rng.uniform(width+.194, width+.699))
        if d*ca-sa*x > -7.26:
            continue
        p = turf.child(x, d, grade(x, d))
        if abs(x-trail(d)) < width+.089:
            r = rng.uniform(.017, .084)
            p.lump(0, 0, .009, r, r*.792, r*.37, rng.choice(('Dry lime', 'Coursed stone')), rng, 5, 2)
        else:
            sward(p, rng.uniform(.116, .29), .324, rng, colors, 11, buds if i%4==0 else None)
    # Scarlet flowers in drifts on the headland at the foot of each run.
    flowers = Frame('Ground cover • field poppies')
    for j in range(41):
        d = rng.uniform(-79., -11.)
        x = trail(d)+rng.choice((-1, 1))*(track_width(d)+rng.uniform(.38, 2.39))
        for k in range(9):
            u, v = x+rng.uniform(-.61, .61), d+rng.uniform(-1.281, 1.282)
            if abs(u-trail(v)) > track_width(v)+.091:
                sward(flowers.child(u, v, grade(u, v)), rng.uniform(.176,.367),
                      .551, rng, colors, 10, ('Poppy petal 1','Poppy petal 2','Poppy petal 3'))
    posts = Frame('Trained vines')
    fruit = Frame('Crown clusters • espalier leaves')
    for row in range(17):
        def depth(x):
            return (-11.857-4.133*row-3.621/(1+exp(4.998-row))
                    +x*(.542+.149*sin(row*.414))+.331*cos(x*.21+row*.216))
        prev = None
        for i in range(56):
            x = (i-27)*1.081
            d = depth(x)
            if (d*ca-sa*x> -8.079 or abs(x-trail(d)) < track_width(d)+.975
                    or d < -83 or (d< -53 and abs(x)>16.7)):
                prev = None
                continue
            z = grade(x, d)
            t = z+1.084 + .121*sin(.643*x+row*.6)
            if row in (3, 8):
                # Low contour walls. Keep the opening wider than the path.
                slope = (depth(x+.54)-depth(x-.54))/1.08
                edge = posts.child(x, d, z, atan2(slope, 1)*180/pi)
                w = .54*sqrt(1+slope**2)
                for k in range(2):
                    for s in (-1, 1):
                        edge.box(s*.5*w, 0, .064+.23*k, w-.01, .414, .223, rng.choice(stonework))
                continue
            post = i%3==0 or prev is None
            if post:
                posts.tube((x, d, z-.117), (x+.028, d, t-.417), .063, 'Mellow oak', .053, 5)
                fruit.tube((x+.028, d, t-.421), (x+.037, d, t+.17), .053, 'Mellow oak', .048, 5)
            # The buried twigs and training wires share the leaf layer, so a
            # bob of the camera cannot reveal a dark line across the crown.
            fork = (x+.043, d+.005, t-.526)
            posts.tube((x+.115, d, z-.069), fork, .046, 'Branch', n=5)
            fruit.line([fork, (x-.135, d-.023, t-.059), (x+.361, d+.211, t-.043)],
                       .046, 'Branch', n=5)
            if prev:
                for dz in (-.231, .064):
                    fruit.tube((prev[0], prev[1], prev[2]+dz), (x, d, t+dz), .011, 'Vine wire', n=4)
            prev = x, d, t
            for k in range(2):
                px = x+(k-.5)*.516
                center = (px, depth(px)+rng.uniform(-.064, .065), t+rng.uniform(-.052, .128))
                # The first copper leaves turn in patches, with greener rows between.
                autumn = sin(.63*px+.71*row)+.77*cos(.93*px-1.35*row)>1.07
                leafy_crown(fruit, center, rng.uniform(.423, .562), rng.uniform(.32, .414), rng,
                            'October' if autumn else 'Vine', 48)
                if rng.random() < .65:
                    px, pd = px+rng.uniform(-.093, .182), center[1]-.284
                    for j in range(4):
                        size = .104-.011*j
                        fruit.lump(px+.046*sin(j*3.98), pd, t-.257-.086*j, size, size, size*1.34,
                                   rng.choice(('Pinot', 'Cuvée', 'Muscat')), rng, 5, 2)


# --- The wine road behind the square ---------------------------------------------------------
#
# Laid out in real metres and drawn in one perspective: `u` is the place in the frame (metres right
# of the centre), `y` the distance from the viewer and `h` the height above the square. The village
# is modelled. The hills and mountains behind it belong to the painted sky.

import backdrop as bd
from city_kit import city_parts
from city_plots import Plots
from civic import lathe, rings, strollers
from hillside import color
from math import hypot, tan

for layer in range(5):
    bpy.data.objects.remove(sc.objects['Valley %d' % layer])
bd.air(dawn='b9a4c6', day='93b5de', evening='a592c6')
lens = bd.Lens()
horizon, eye, reach = 6.2, 18., 51.6


def spot(u, y, h=0.):
    """A point of the landscape as x, d, z, and the length of a real metre there."""
    s = reach/y
    d = 1400/(6.53+eye*s)-90
    x, z = lens.at(u, .5-(horizon-(eye-h)*s)/lens.rise, d)
    return x, d, z, s/lens.scale(d, z)


def relief(u, y):
    """The village climbs towards the church on the left and stays low behind the stork."""
    t, k = min(1., max(0., (y-225)/230)), min(1., max(0., (-2.5-u)/4.5))
    return t*t*(3-2*t)*(1.+4.6*k*k*(3-2*k)+.4*sin(u*.61+y*.02))


def village_air(d):
    return .06+.17*min(1., max(0., (d-14)/58))**.8


def tint(name, tone, dark=.8, share=None, *, scale=(2.2, 2.2, 2.2), sky=.05, rough=.88):
    """A mottled colour behind this share of air. Returns the name of the material."""
    name = '%s • %s' % (name, tone)
    if name not in bpy.data.materials:
        surface(name, tone, rough, texture=(dark if isinstance(dark, str) else bd._shade(tone, dark), scale, .02))
        if share is not None:
            bd._fade(material(name), share, sky)
    return name


# --- Parts of buildings. p(a, q, h) turns metres to the right, inwards and up into the scene.

def local(at, turn):
    x, d, z, m = at
    c, s = cos(turn), sin(turn)
    return lambda a, q, h: (x+m*(a*c-q*s), d+m*(a*s+q*c), z+m*h)


def solid(b, p, loops, mat, caps=False):
    """Loft rectangles, each (height, width, depth) or (height, width, depth, right, inwards)."""
    rows = []
    for h, w, l, *off in loops:
        a, q = (*off, 0., 0.)[:2]
        rows.append([p(a+i*w/2, q+j*l/2, h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    rings(b, rows, mat, caps)


def turned(b, p, a, q, profile, mat, sides=8):
    """Round or many-sided about the upright axis (a, q). The profile lists (height, radius)."""
    rings(b, [[p(a+r*cos((k+.5)*2*pi/sides), q+r*sin((k+.5)*2*pi/sides), h) for k in range(sides)]
              for h, r in profile], mat)


def plank(b, f, start, end, wide, mat, out=.05):
    """A flat timber on a wall. f(u, h, out) gives the points of that wall. Beams lie over posts and
    posts over braces, a little apart, so that no two faces share a plane."""
    (u0, h0), (u1, h1) = start, end
    n = hypot(u1-u0, h1-h0)
    i, j = -(h1-h0)/n*wide/2, (u1-u0)/n*wide/2
    b.face([f(u0-i, h0-j, out), f(u1-i, h1-j, out), f(u1+i, h1+j, out), f(u0+i, h0+j, out)], mat)


def panel(b, f, u, low, wide, tall, mat, out=.05):
    b.face([f(u-wide/2, low, out), f(u+wide/2, low, out), f(u+wide/2, low+tall, out), f(u-wide/2, low+tall, out)], mat)


def lancet(b, f, u, low, wide, tall, mat, out=.05):
    b.face([f(u+i*wide, low+j*tall, out) for i, j in ((-.5, 0), (.5, 0), (.5, .7), (.27, .9), (0, 1), (-.27, .9), (-.5, .7))], mat)


facades = [tint('Fachwerk', tone) for tone in
           ('f3dfb4', 'eab987', 'd99a72', 'c9806a', 'b9c3a0', '9fb8bd', 'efe7d3', 'e6c25f', 'b56a58')]
tiles = [tint('Biberschwanz', tone, .6, scale=(4., 4., 19.), rough=.75) for tone in
         ('a85a3e', '8f4631', 'b46a4a', '7a4c3d', 'a8705a', '84594b', '6f4a41')]
timbers = [tint('Fachwerk', tone, .7) for tone in ('5b3524', '472a20', '7a3a2a')]
blinds = [tint('Fensterladen', tone) for tone in ('5f7f6c', '7b4636', '4e6d86', 'd8c8a2')]
socle = tint('Fachwerk', 'cda68a')
gate_wood = tint('Hoftor', '4a4a35', .65)
orchard = [tint('Obstbaum', tone, .7, scale=(3., 3., 3.)) for tone in ('41592a', '5f7a30', '87993f')]


def maison(b, at, turn, w, l, eave, rise, rng, *, gable=False, close=True, hip=0., lucarnes=0, barn=False):
    """A steep half-timbered house, w metres along the street and l deep. The two sides that show get
    timber and windows. `gable` turns the end of the roof to the street."""
    p, side = local(at, turn), -1 if turn > 0 else 1
    paint, tile, oak, blind = (rng.choice(k) for k in (facades, tiles, timbers, blinds))
    base = 2.9 if eave > 4.6 else .7
    solid(b, p, [(-3., w, l), (base, w, l)], socle)
    w, l = w+.32, l+.32
    solid(b, p, [(base, w, l), (eave, w, l)], paint)

    def front(u, h, out=0.):
        return p(u, -l/2-out, h)

    def flank(u, h, out=0.):
        return p(side*(w/2+out), side*u, h)

    def light(f, u, low, wide=1.1, tall=1.45, shutters=close):
        glow = rng.choice((0, 0, 1, 1, 2, 3) if rng.random() < .56 else (4, 5))
        panel(b, f, u, low, wide, tall, 'Window light %d' % glow, .09)
        for t in (-1, 1) if shutters else ():
            panel(b, f, u+t*(wide/2+.3), low-.05, .54, tall+.1, blind, .1)

    for f, width, peak in ((front, w, gable), (flank, l, not gable)):
        floors, bays = max(1, round((eave-base)/2.7)), max(2, round(width/2.9))
        step = (eave-base)/floors
        for j in range(floors+1):
            plank(b, f, (-width/2, base+j*step), (width/2, base+j*step), .32, oak, .07)
        for i in range(bays+1):
            u = (i/bays-.5)*(width-.3)
            plank(b, f, (u, base), (u, eave), .3, oak)
        for j in range(floors):
            low = base+j*step
            for i in range(bays):
                u, t = ((i+.5)/bays-.5)*width, 1 if i else -1
                if i in (0, bays-1) and bays > 2:
                    plank(b, f, (u+.42*t*width/bays, low+.1), (u-.42*t*width/bays, low+step-.1), .26, oak, .03)
                elif not barn and rng.random() < .88:
                    light(f, u, low+.75)
        # The ground floor is of sandstone, with a gateway or a door.
        if barn and f is front:
            panel(b, f, 0., 0., 4., 4.1, gate_wood, .2)
        elif base > 2:
            way = rng.randrange(bays) if f is front else -1
            for i in range(bays if f is front else max(1, bays//2)):
                u = ((i+.5)/(bays if f is front else max(1, bays//2))-.5)*width
                if i == way:
                    panel(b, f, u, 0., 2., 2.35, gate_wood, .06)
                else:
                    light(f, u, .8, 1.2, 1.4)
        if peak:
            b.face([f(-width/2, eave), f(width/2, eave), f(0, eave+rise)], oak if barn else paint)
            h, slope = eave, 2*rise/width
            while h+2.5 < eave+rise and not barn:
                half = width/2-(h+2.5-eave)/slope
                plank(b, f, (-half, h+2.48), (half, h+2.48), .27, oak, .07)
                for t in (-1, 1) if half > .9 else ():
                    plank(b, f, (t*(half+1.1), h+.1), (t*(half*.45+.2), h+2.4), .25, oak, .03)
                for u in ((-1.15, 1.15) if half > 2.2 else (0.,) if half > .7 else ()):
                    light(f, u, h+.6, 1., 1.25, False)
                h += 2.6
            if h < eave+rise-.5:
                plank(b, f, (0, h), (0, eave+rise-.4), .25, oak)
    # r(a, e, h) runs along and across the ridge.
    r = (lambda a, e, h: p(e, a, h)) if gable else p
    half, ends, top, over = (w if gable else l)/2, (l if gable else w)/2+.4, eave+rise, .55
    k, cut = rise/half, hip*rise
    low, back = eave-over*k, cut/k*.8
    for t in (-1, 1):
        edge = [(-ends, t*(half+over), low), (ends, t*(half+over), low)]
        edge += [(ends, t*cut/k, top-cut), (ends-back, 0, top), (back-ends, 0, top), (-ends, t*cut/k, top-cut)] if cut else [
            (ends, 0, top), (-ends, 0, top)]
        slope = [r(a, e, h+.12) for a, e, h in edge]
        b.face(slope if (t < 0) != gable else slope[::-1], tile)
        if cut:
            b.face([r(t*ends, -t*cut/k, top-cut+.1), r(t*ends, t*cut/k, top-cut+.1), r(t*(ends-back), 0, top+.12)], tile)
        if t != (side if gable else -1):
            continue
        b.face([r(-ends, t*(half+over), low-.16), r(ends, t*(half+over), low-.16), slope[1], slope[0]], oak)
        for i in range(lucarnes):
            # Shed dormers in a row above the eaves.
            a = ((i+.5)/lucarnes-.5)*(2*ends-1.1)*.86
            e0, e1 = t*.7*half, t*(.7*half-1.55/(k*.68))
            h0, h1 = eave+.3*half*k, top-abs(e1)*k
            wall_ = lambda u, h, out=0.: r(a+u, e0+t*out, h)
            panel(b, wall_, 0., h0, 1.9, 1.55, oak, 0.)
            panel(b, wall_, 0., h0+.3, 1.2, 1., 'Window light %d' % rng.choice((0, 0, 1, 2, 5)), .05)
            b.face([r(a-1.15, e0+t*.3, h0+1.5), r(a+1.15, e0+t*.3, h0+1.5), r(a+.95, e1, h1+.13), r(a-.95, e1, h1+.13)], tile)
            for u in (-.95, .95):
                b.face([r(a+u, e0, h0), r(a+u, e0, h0+1.55), r(a+u, e1, h1)], paint)
    for e in (-1, 1) if not cut else ():
        t = (-1 if gable else side)*(ends+.02)
        b.face([r(t, e*(half+over), low-.18), r(t, e*(half+over), low+.14), r(t, 0, top+.14), r(t, 0, top-.22)], oak)
    a, e = rng.uniform(-.3, .3)*2*ends, rng.uniform(-.8, .8)
    if not barn:
        stack = lambda i, j, h: r(a+i, e+j, h)
        solid(b, stack, [(top-1.6, 1., .84), (top+1.1, 1., .84)], socle)
        solid(b, stack, [(top+1.1, 1.24, 1.08), (top+1.3, 1.24, 1.08)], tile, True)


def arbre(b, at, tall, wide, tones, rng, *, sides=8, sprays=30, bark=None):
    """A broad crown of three tones, dark below. Loose sprays break up the outline of the nearer ones."""
    x, d, z, m = at
    h, r = tall*m, wide*m/2
    if bark:
        b.vertical(x, d, z-.4*m, z+.45*h, .035*h, bark, .02*h, 5)
    shape = ((0., .55), (.2, .98), (.48, 1.), (.76, .72), (.95, .3)) if sides > 6 else ((0., .55), (.3, 1.), (.65, .85), (.95, .3))
    lobes = ((0., .2 if sprays else 0., 1.), (rng.uniform(-.6, .6), .16, .7)) if sprays else ((0., 0., 1.),)
    for off, low, size in lobes:
        cx, cd, cz, rise = x+off*r, d-abs(off)*.6*r, z+low*h, h*(1-low)*size
        loops = [[(cx+r*g*size*rng.uniform(.84, 1.14)*cos((i+.5*f)*2*pi/sides),
                   cd+r*g*size*rng.uniform(.84, 1.14)*sin((i+.5*f)*2*pi/sides), cz+rise*(f+rng.uniform(-.04, .04)))
                  for i in range(sides)] for f, g in shape]
        for k, (a, e) in enumerate(zip(loops, loops[1:])):
            for i in range(sides):
                tone = (0, 1, 1, 2)[k] if i % 3 else (0, 0, 1, 2)[k]
                b.face([a[i], a[(i+1) % sides], e[(i+1) % sides], e[i]], tones[tone])
        b.face(loops[-1], tones[-1])
        for i in range(sprays):
            a, f = rng.uniform(0, 2*pi), rng.uniform(.05, 1.05)
            g = r*size*sqrt(max(.05, 1-(1.2*f-.32)**2))*rng.uniform(.9, 1.06)
            v, e = (cx+g*cos(a), cd+g*sin(a), cz+.96*rise*f), r*rng.uniform(.07, .14)
            i, j, k = e*cos(a+1.4), e*sin(a+1.4), h*rng.uniform(.03, .08)
            b.face([(v[0]-i, v[1]-j, v[2]), (v[0], v[1], v[2]-k), (v[0]+i, v[1]+j, v[2]),
                    (v[0]+r*rng.uniform(-.06, .06), v[1], v[2]+k)], tones[min(2, int(rng.uniform(.3, 1.)*(1+2*f)))])


def hut(b, at, turn, w, l, eave, rise, paint, tile, rng, lit=.6):
    """A plain house for the far villages."""
    p, side = local(at, turn), -1 if turn > 0 else 1
    a, q = w/2, l/2
    solid(b, p, [(-2., w, l), (eave, w, l)], paint)
    for t in (-1, 1):
        b.face([p(t*a, -q, eave), p(t*a, q, eave), p(t*a, 0, eave+rise)], paint)
        b.face([p(-a-.4, t*(q+.5), eave-.4), p(a+.4, t*(q+.5), eave-.4), p(a+.4, 0, eave+rise), p(-a-.4, 0, eave+rise)], tile)
    front = lambda u, h, out: p(u*w, -q-out, h)
    flank = lambda u, h, out: p(side*(a+out), side*u*l, h)
    for f, width in ((front, w), (flank, l)):
        for i in (-1, 0, 1):
            if rng.random() < lit:
                panel(b, f, .3*i, .42*eave if i or f is front else eave+.2, 1.5/width, 1.9, 'Window light %d' % rng.choice((0, 0, 1)), .12)


def glazed_tiles():
    """Lozenges of green, ochre and red tiles around a spire of unit height."""
    mat = surface('Tuiles vernissées', '4f7a52', .42)
    g = bd._Graph(mat)
    x, y, z = g.node('SeparateXYZ', g.node('TexCoord').outputs['Object']).outputs
    around, climb = g.math('MULTIPLY', g.math('ARCTAN2', y, x), 4/pi), g.math('MULTIPLY', z, 5.5)
    spiral = [g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.math(way, around, climb)), .5)) for way in ('ADD', 'SUBTRACT')]
    rim = g.math('MAXIMUM', *spiral)
    tone = g.blend(g.math('GREATER_THAN', rim, .36), color('3f7050'), color('e0b553'))
    g.set(g.bs.inputs['Base Color'], g.blend(g.math('LESS_THAN', rim, .17), tone, color('a4452f')))
    return mat


def church(at, turn, share):
    """The choir looks east, towards the viewer and to the right. The tower stands behind the nave."""
    b, p = city_parts(), local(at, turn)
    stone, tile = facades[0], tiles[2]
    for w, l, q, eave in ((12., 24., -2., 9.), (8.4, 9., -17., 8.)):
        solid(b, p, [(-2, w, l, 0, q), (eave, w, l, 0, q)], stone)
    for w, near, far, eave, ridge, hip in ((6.45, -14.4, 10.2, 8.8, 16.5, 0.), (4.6, -21.9, -14., 7.8, 13.4, 2.6)):
        for t in (-1, 1):
            b.face([p(t*w, near, eave), p(t*w, far, eave), p(0, far, ridge), p(0, near+hip, ridge)], tile)
        inset = 0. if hip else .4
        b.face([p(inset-w, near+inset, eave), p(w-inset, near+inset, eave), p(0, near+inset+hip, ridge-inset)], tile if hip else stone)
    choir = lambda u, h, out: p(u, -21.5-out, h)
    for u in (-2.2, 2.2):
        lancet(b, choir, u, 2.6, 1.3, 4.6, 'Window light 1')
    for q in (-19., -15., -10.5, -6., -1.5, 3., 7.5):
        w = 4.2 if q < -14 else 6.
        south = lambda u, h, out: p(-w-out, -u, h)
        lancet(b, south, -q, 2.6, 1.3, 4.8, 'Window light %d' % (2 if q > -8 else 1))
        solid(b, p, [(-1, .9, .9, -w-.4, q+2.2), (6.2, .5, .7, -w-.2, q+2.2)], socle)
    # String course, belfry with twin openings, a clock and four pinnacles around the spire.
    y = 13.4
    solid(b, p, [(h, w, w, 0, y) for h, w in ((-2, 7.4), (12., 7.2), (12., 7.8), (12.5, 7.8), (12.5, 6.9), (20.4, 6.9), (20.4, 8.), (21.2, 8.))], stone, True)
    for i, j in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        solid(b, p, [(0, 1.3, 1.3, 3.2*i, y+3.2*j), (20.4, 1., 1., 3.1*i, y+3.1*j)], socle)
        turned(b, p, 3.1*i, y+3.1*j, [(21.2, .9), (23., .8), (26., .05)], tile, 6)
    for f in (lambda u, h, out: p(u, y-3.5-out, h), lambda u, h, out: p(-3.5-out, y-u, h)):
        for u in (-1.35, 1.35):
            lancet(b, f, u, 14., 1.5, 4.6, 'Unlit slit')
        b.face([f(1.25*cos(k*pi/6), 9.6+1.25*sin(k*pi/6), .25) for k in range(12)], 'Lit shade')
    # A second pair of storks nests on the gable of the nave.
    turned(b, p, 0., -13.4, [(16.4, .9), (17.4, 1.35)], 'Rye straw', 9)
    turned(b, p, .1, -13.4, [(18.2, .3), (18.7, .62), (19.3, .3), (20.2, .12)], 'Cigogne • ivory', 6)
    bd.veil(b, share, .3).draw('Saint-Maurice', 0, 0, 0)
    # The spire keeps its own axis, which the pattern of its tiles winds around.
    b = city_parts()
    lathe(b, 0, 0, [(0., .245), (.05, .19), (.97, .008), (1., .008)], glazed_tiles(), 8, pi/8)
    bd.veil(b, share).draw('Saint-Maurice • flèche', *p(0, y, 21.), turn).scale = (19*at[3],)*3


def gate_tower(at, turn, share):
    """Sandstone around the arch, three timbered floors above it, and the bell on top of the roof."""
    b, p = city_parts(), local(at, turn)
    w, l, oak = 8.1, 7.3, timbers[0]
    solid(b, p, [(-3, w+.1, l+.1), (.6, w, l), (.6, w-.5, l-.5), (8.2, w-.5, l-.5)], 'Vosges sandstone')
    solid(b, p, [(8.2, w, l), (17.6, w, l)], facades[0], True)
    front = lambda u, h, out: p(u, -l/2-out, h)
    flank = lambda u, h, out: p(-w/2-out, -u, h)
    span = [(cos(k*pi/8), sin(k*pi/8)) for k in range(9)]
    for half, spring, crown, right, mat, out in ((2.25, 2.7, 3.1, 0., 'Rose ashlar', -.19), (1.75, 2.7, 2.5, 0., 'Unlit slit', -.13),
                                                 (1.08, 2., 1.85, .35, 'Late summer', -.07)):
        b.face([front(right+i*half, h, out) for i, h in [(-1, 0), (1, 0)]+[(c, spring+crown*s) for c, s in span]], mat)
    for i in range(7):
        for t in (-1, 1):
            solid(b, p, [(.6+1.05*i, .9, .3, t*3.4, -3.45), (1.2+1.05*i, .9, .3, t*3.4, -3.45)], stonework[1+i % 2])
    for f, wide in ((front, w), (flank, l)):
        for j in range(4):
            plank(b, f, (-wide/2, 8.35+3.1*j), (wide/2, 8.35+3.1*j), .42, oak, .07)
        for i in range(5):
            u = (i/4-.5)*(wide-.3)
            plank(b, f, (u, 8.2), (u, 17.6), .34, oak)
        for j in range(3):
            low, tip = 8.5+3.1*j, 2.8*(j % 2)
            for t in (-1, 1):
                plank(b, f, (t*wide*.48, low+2.8-tip), (t*wide*.27, low+tip), .28, oak, .03)
                panel(b, f, t*wide*.125, low+.8, 1., 1.4, 'Window light %d' % (0, 1, 5, 2, 4, 1)[2*j+(t+1)//2], .08)
    solid(b, p, [(17.2, w+1.4, l+1.4), (17.5, w+1.4, l+1.4), (22.4, 2.4, 1.9)], tiles[0], True)
    solid(b, p, [(21.6, 1.9, 1.6), (24.4, 1.9, 1.6)], facades[0])
    lancet(b, lambda u, h, out: p(u, -.8-out, h), 0., 22.5, 1., 1.6, 'Unlit slit')
    lancet(b, lambda u, h, out: p(-.95-out, -u, h), 0., 22.5, .9, 1.6, 'Unlit slit')
    solid(b, p, [(24.3, 2.7, 2.4), (24.5, 2.7, 2.4), (28.2, .1, .1)], tiles[3], True)
    bd.veil(b, share, .3).draw('Porte Haute', 0, 0, 0)


def bourg(seed=1291):
    """The village behind the square: streets of steep roofs, yards, the church and the gate of the old wall."""
    rng, plots, rows = Random(seed), Plots(), {}
    thin = (14., .06, 72., .23)

    def on(u, y, h=0.):
        return spot(u, y, relief(u, y)+h)

    def far(u, j):
        # The ground ends where the painted hills begin.
        return 1/(1/118-(1/118-1/min(476., max(408., 463-10.4*u)))*j/22)

    def batch(d):
        return rows.setdefault(min(3, max(0, int((d-14)/15))), city_parts())

    def build(u, y, w, l, eave, rise, angle, look, **options):
        """Put a house on a free plot."""
        x, d, z, m = at = on(u, y)
        if plots.reserve(x, d, w*m+.1, l*m+.1, angle):
            maison(batch(d), at, angle, w, l, eave, rise, Random(look), **options)
    grid_mesh('Farm pasture', 54, 22, lambda i, j: xyz(*on(i-27., far(i-27., j))[:3]), tint('Hof', 'bfa67e', '8b8a50', thin, scale=(.42,)*3))
    # The paving of the square stays free, and so does the lane from the stork's house to the gate.
    plots.reserve(-5.715*sa, 5.715*ca, 75., 26.6, turn*pi/180, fixed=True)
    lane_ = [128+7.4*k for k in range(19)]
    for y in lane_:
        x, d, z, m = on(4.15, y)
        plots.reserve(x, d, 8.4*m, 3.*m, fixed=True)

    def paved(u, y):
        x, d, z, m = on(u, y, .1)
        t = min(1., max(0., (y-168)/40))
        return x, d, z*t-.03*(1-t), m
    mesh('Road bed', [xyz(*paved(4.4+t*3.*reach/y, y)[:3]) for y in lane_ for t in (-1, 1)],
         [(2*k, 2*k+1, 2*k+3, 2*k+2) for k in range(18)], tint('Pavés', 'c9ab8b', .78, thin, scale=(2.6,)*3), True)
    gate, kirk = (4.35, 262.), (-6.85, 418.)
    for (u, y), w, l in ((gate, 7.6, 7.), (kirk, 12., 30.)):
        x, d, z, m = on(u, y)
        plots.reserve(x, d, w*m, l*m, .3, fixed=True)
    gate_tower(on(*gate), .3, village_air(47.))
    church(on(*kirk), .5, village_air(68.))
    # Houses along the lane, behind the big one, come into view when the camera moves.
    for k, (u, y, w, l, eave) in enumerate(((3.05, 196., 8.2, 12., 6.6), (3.2, 240., 7.8, 11., 7.2), (2.2, 268., 11., 8.6, 6.))):
        build(u, y, w, l, eave, .62*min(w, l), .3, k, gable=w < l, close=False, lucarnes=2)
    # The streets rise to the right like the row on the square.
    for start in (150, 176, 208, 246, 288, 334, 384, 436):
        X = -150.
        while X < 190:
            y = start+.5*X*start/250
            gable = rng.random() < .5
            w, l = (rng.uniform(7.2, 9.4), rng.uniform(10, 13.5)) if gable else (rng.uniform(9.5, 14), rng.uniform(8, 9.6))
            eave, rise, angle = rng.uniform(5.2, 8.2), .5*min(w, l)*rng.uniform(1.2, 1.45), .36+rng.uniform(-.12, .12)
            gap, barn = rng.choice((.3, .3, 3.5)), rng.random() < .12
            X += w/2+.7
            u, last = X*reach/max(y, 1.), X
            X += w/2+gap
            if not 128 < y < 462 or abs(u) > 22 or y > (452 if u < -5. else 372 if u < 3. else 312 if u < 11. else 400):
                continue
            # The vines are a calm background for the stork.
            if 5.7 < u < 8.4 and horizon-(eye-relief(u, y)-eave-rise)*reach/y > 4.6:
                continue
            build(u, y, w, l, eave*(.8 if barn else 1.), rise, angle, round(last*31+y*17), gable=gable, close=y < 300, barn=barn,
                  hip=.32 if round(last) % 3 == 0 else 0., lucarnes=0 if barn else 2+round(y) % 2)
    # Walnut and pear trees in the yards between them.
    for i in range(160):
        X, y, tall = rng.uniform(-110, 130), rng.uniform(215, 430), rng.uniform(8., 13.)
        u = X*reach/y
        x, d, z, m = at = on(u, y)
        if abs(u) < 18 and not 3.2 < u < 8.4 and plots.reserve(x, d, .55*tall*m, .55*tall*m):
            arbre(batch(d), at, tall, tall*rng.uniform(.75, .95), orchard, rng, sides=9, sprays=round(20+16000/y), bark='Aged limb')
    for k, b in sorted(rows.items()):
        bd.veil(b, village_air(21+15*k)).draw('Rue des Tonneliers • %d' % k, 0, 0, 0)
    # What is left of the town wall runs on from the gate.
    b = city_parts()
    for k in range(15):
        X, y = 28.3+4*k, gate[1]+2+.7*k
        p, top = local(on(X*reach/y, y), .1), 5.6+.5*sin(k*.92+6)
        solid(b, p, [(-3, 4.1, 1.5), (top, 4.1, 1.5)], 'Vosges sandstone', True)
        solid(b, p, [(top, 1.9, .7, -.6, -.4), (top+1.15, 1.9, .7, -.6, -.4)], 'Limestone rose', True)
    bd.veil(b, village_air(47.)).draw('Porte Haute • rempart', 0, 0, 0)
    # A family on its way home, and lanterns where a facade or a crown catches their light.
    for k, (u, y, count) in enumerate(((4.6, 180., 2), (4.74, 206., 1), (4.6, 230., 1))):
        x, d, z, m = paved(u, y)
        strollers('Rue de la porte • %d' % k, 5+k, [(x, d, z, count)], ('8f3f35', '3f5a76', 'd8c6a0', '6d6470'), 1.75*m)
    for name, u, y, h, power in (('Porte Haute', 4.2, 244., 4.4, 30.), ('Rue de la porte', 4.62, 196., 4., 26.), ('Parvis', -5.9, 384., 12.5, 60.),
                                 ('Cour du pressoir', -8.7, 318., 11.5, 60.), ('Rue des Tonneliers', -13.6, 330., 11.5, 60.),
                                 ('Ruelle', -5.2, 352., 11., 50.), ('Rue du rempart', 15.4, 330., 11., 50.)):
        x, d, z, m = on(u, y, h)
        lamp('Lanterne • '+name, xyz(x, d, z), power, .3*m, 'ffb566')


# --- The painted hills -----------------------------------------------------------------------

class Coteau:
    """A vineyard hill between two distances. `foot` and `crest` are heights in the frame, so the
    outline [(u, height), ...] stays where it is drawn."""
    def __init__(self, name, near, far, foot, crest, share, seed):
        self.name, self.near, self.far, self.foot, self.crest, self.share = name, near, far, foot, crest, share
        self.rng = Random(seed)

    def at(self, u, y, lift=0.):
        t = (y-self.near)/(self.far-self.near)
        top = self.crest[-1][1]
        for (a, p), (b, q) in zip(self.crest, self.crest[1:]):
            if u <= b:
                k = max(0., (u-a)/(b-a))
                top = p+(q-p)*k*k*(3-2*k)
                break
        v = self.foot+((top-self.foot)*sin(min(1., t)*pi/2) if t > 0 else max(1.6, top-self.foot)*t*pi/2)-3*max(0., t-1)
        s = reach/y
        d = 1400/(6.53+eye*s)-90
        x, z = lens.at(u, .5-v/lens.rise, d)
        m = s/lens.scale(d, z)
        return x, d, z+lift*m, m

    def tones(self, name, *colours, dark=.76, scale=(3., 3., 3.)):
        return [tint(name+' '+self.name, c, dark, self.share, scale=scale) for c in colours]

    def plant(self, left, right, tiers, angles, free=lambda u, y: True):
        """Parcels between lanes and low walls, each with rows of its own direction."""
        rng, length = self.rng, self.far-self.near
        # The slope runs on far below its foot. The last tab looks behind the roofs in front of it.
        far = lambda j: self.near+length*1.12*(j-1)/26 if j else self.near-140
        grid_mesh('Valley • Coteau '+self.name, 70, 27, lambda i, j: xyz(*self.at(left-1.5+(right-left+3)*i/70, far(j))[:3]),
                  tint('Friche '+self.name, 'a3a052', '77853f', self.share))
        vines = self.tones('Vignes', '5f7d2b', '6f8b34', '88993c', '9aa544', '4f6c2b')
        earth = self.tones('Terres', 'a7a052', 'b59a5e', '9c9a4a', 'ad8a5e', dark=.84)
        stone = self.tones('Murs', 'c99d82', 'b98a74', 'd8b196')
        rows, soil, walls = city_parts(), city_parts(), city_parts()
        for lower, upper in zip(tiers, tiers[1:]):
            y0, y1 = self.near+lower*length+3., self.near+upper*length-1.5
            X, end = left*(y0+y1)/2/reach, right*(y0+y1)/2/reach
            way, shade = rng.randrange(9), rng.randrange(9)
            while X < end:
                # Neighbours never share a colour or a direction.
                w, way, shade = rng.uniform(26., 58.), way+rng.choice((1, 2)), shade+rng.choice((1, 2, 3))
                lean, tone, floor = tan(angles[way % len(angles)]*pi/180), vines[shade % len(vines)], rng.choice(earth)
                x0, x1 = X+1.2, X+w-1.2
                X += w
                n = max(2, round((y1-y0)/9))
                for i in range(6):
                    for j in range(n):
                        quad = [(x0+(x1-x0)*(i+p)/6, y0+(y1-y0)*(j+q)/n) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))]
                        soil.face([self.at(px*reach/y, y, .12)[:3] for px, y in quad], floor)
                for k in range(int((w+abs(lean)*(y1-y0))/3.)+1):
                    root, y, run = x0+.6+3.*k-max(0., lean)*(y1-y0), y0, []
                    while y <= y1:
                        px = root+(y-y0)*lean
                        if x0 <= px <= x1 and free(px*reach/y, y):
                            x, d, z, m = self.at(px*reach/y, y)
                            h, e, off = m*rng.uniform(1.5, 2.15), m*rng.uniform(.5, .82), m*rng.uniform(-.12, .12)
                            run.append(((x-e, d, z), (x+off, d, z+h), (x+e, d, z)))
                        elif run:
                            hedge(rows, run, tone)
                            run = []
                        y += 5.
                    hedge(rows, run, tone)
            if lower == tiers[0]:
                continue
            # A retaining wall of pink sandstone below the terrace.
            y = y0-2.
            n = round((right-left)*y/reach/5)
            for k in range(n):
                u0, u1 = left+(right-left)*k/n, left+(right-left)*(k+1)/n
                if free((u0+u1)/2, y):
                    (a, d, z, m), (e, f, g, _) = self.at(u0, y), self.at(u1, y)
                    h = m*rng.uniform(1.7, 2.)
                    walls.add([(a, d, z-m), (e, f, g-m), (e, f, g+h), (a, d, z+h), (e, f+m, g+h), (a, d+m, z+h)],
                              [(0, 1, 2, 3), (3, 2, 4, 5)], rng.choice(stone))
        soil.draw('Valley • Parcelles '+self.name, 0, 0, 0)
        rows.draw('Valley • Vignes '+self.name, 0, 0, 0)
        walls.draw('Valley • Murs '+self.name, 0, 0, 0)


def hedge(b, run, tone):
    """One row of vines through points on its left foot, top and right foot."""
    if len(run) > 1:
        b.add([p for three in run for p in three],
              [f for k in range(len(run)-1) for f in ((3*k, 3*k+3, 3*k+4, 3*k+1), (3*k+1, 3*k+4, 3*k+5, 3*k+2))], tone)


def coteaux():
    """Three hills of vines with a chapel, and a tractor on the lane that winds up the middle one."""
    Coteau('Osterberg', 690., 880., 5., ((-30., 7.2), (-22., 7.6), (-17., 7.75), (-13., 7.45), (-9., 6.8), (-5., 6.), (-2., 5.)),
           .27, 7).plant(-28., -3.5, (0., .4, .72, 1.02), (-16, -7, 5, 14))
    Coteau('Rosacker', 420., 560., 4.1, ((2.5, 4.1), (5., 4.5), (7.4, 5.05), (9.4, 5.75), (13.5, 6.55), (17., 6.75), (22., 6.4), (28., 5.8)),
           .2, 11).plant(3., 27., (0., .45, 1.02), (-15, -6, 8, 17))
    hill = Coteau('Kirchberg', 500., 680., 4.4, ((-14., 5.6), (-10.5, 6.6), (-7., 7.2), (-3.5, 7.65), (-.5, 7.65), (2.4, 7.2), (5., 6.3),
                                                (7.5, 5.3), (9., 4.6)), .22, 5)
    bends = ((4.6, 492.), (3.2, 512.), (1., 540.), (-2., 566.), (-4.7, 586.), (-4.9, 604.), (-2.6, 622.), (.6, 640.), (3.2, 668.))
    path = [((a+(e-a)*k/12)*(y+(w-y)*k/12)/reach, y+(w-y)*k/12) for (a, y), (e, w) in zip(bends, bends[1:]) for k in range(12)]

    def free(u, y):
        return hypot((u-1.75)*y/reach, y-603) > 13. and all(hypot(u*y/reach-a, y-e) > 4.2 for a, e in path)
    hill.plant(-13., 8., (0., .3, .6, 1.02), (-18, -9, -3, 6, 13, 21), free)
    b = city_parts()
    dust = hill.tones('Chemin', 'dcc49b', dark='b99a70')[0]
    for (a, q), (c, r) in zip(path, path[1:]):
        n = hypot(c-a, r-q)
        i, j = -(r-q)/n*2.6, (c-a)/n*2.6
        b.face([hill.at((X+t*i)*reach/(y+t*j), y+t*j, .25)[:3] for X, y, t in ((a, q, -1), (c, r, -1), (c, r, 1), (a, q, 1))], dust)
    # The chapel stands among the vines between two lime trees.
    p = local(hill.at(1.75, 603.), .5)
    plaster, tile, dark, crown = (hill.tones('Chapelle', *c) for c in (('f7ead0',), ('a04f3b',), ('4a3c3c',), ('4a6430', '68843a', '3a5230')))
    solid(b, p, [(-3, 6.4, 10.5), (4.2, 6.4, 10.5)], plaster[0])
    b.face([p(-3.2, -5.27, 4.2), p(3.2, -5.27, 4.2), p(0, -5.27, 8.1)], plaster[0])
    for t in (-1, 1):
        b.face([p(t*3.6, -5.6, 3.9), p(t*3.6, 5.6, 3.9), p(0, 5.6, 8.4), p(0, -5.6, 8.4)], tile[0])
    solid(b, p, [(6.5, 1.9, 1.9, 0, -3.8), (10.4, 1.9, 1.9, 0, -3.8)], plaster[0])
    solid(b, p, [(10.3, 2.5, 2.5, 0, -3.8), (14., .1, .1, 0, -3.8)], tile[0])
    lancet(b, lambda u, h, out: p(u, -5.27-out, h), 0, 0, 1.7, 3., 'Window light 2')
    lancet(b, lambda u, h, out: p(u, -4.75-out, h), 0, 8.2, .9, 1.6, dark[0])
    for u in (-3.6, -.6, 2.6):
        lancet(b, lambda u, h, out: p(-3.2-out, -u, h), u, 1.2, 1., 2.3, 'Window light 1')
    for u, y, h in ((1.02, 607., 10.), (2.5, 606., 8.5), (-5.6, 600., 7.), (-8.1, 560., 7.5), (4.4, 566., 7.), (-.9, 648., 6.5), (-10.3, 604., 8.)):
        arbre(b, hill.at(u, y), h, h*.9, crown, hill.rng, sides=9, sprays=46)
    b.draw('Valley • Chapelle', 0, 0, 0)
    # The tractor, half as large again as it should be, pulls an empty trailer.
    b, (x, d, z, m) = city_parts(), hill.at(-3.05, 574., .3)
    p = local((x, d, z, 1.7*m), 2.72)
    red, steel, wood, tyre = (tint('Tracteur', c, share=.13) for c in ('c2402c', '6b7075', '8f7a4e', '2b2a2a'))
    for h0, h1, w, l, a, mat in ((.8, 1.5, 1.7, .9, .8, red), (.7, 1.4, 1.3, 1.2, -.6, red), (1.4, 2.45, 1.1, 1.1, -.6, steel),
                                 (2.45, 2.6, 1.5, 1.4, -.55, red), (.7, 1.5, 3., 1.5, -3.5, wood)):
        solid(b, p, [(h0, w, l, a), (h1, w, l, a)], mat, True)
    for a, q, r in ((-.7, .79, .75), (-.7, -.79, .75), (1.3, .63, .45), (1.3, -.63, .45), (-3.6, .84, .5), (-3.6, -.84, .5)):
        b.face([p(a+r*cos(k*pi/5), q, r+r*sin(k*pi/5)) for k in range(10)], tyre)
    b.draw('Valley • Tracteur', 0, 0, 0)


def next_village():
    """The valley floor with its hedges, and the next wine village on a rise around its steeple."""
    rng, share = Random(77), .3
    meadow = tint('Plaine', 'a9a45c', '7f8f4a', (70., .2, 113., .36), scale=(.5,)*3, sky=.08)

    def floor(u, y):
        return spot(u, y, 3.-(6. if y < 470 else 0.)+1.3*sin(u*.5+y/170.))

    def rise(u, y):
        return spot(u, y, 3.+9.5*exp(-((u-6.6)/2.6)**2-((y-800.)/170.)**2))
    grid_mesh('Valley • Plaine', 60, 24, lambda i, j: xyz(*floor(i-30., 1/(1/200-(1/200-1/2700)*j/24))[:3]), meadow)
    grid_mesh('Valley • Butte', 30, 14, lambda i, j: xyz(*rise(1.2+i*.36, 640.+j*24.)[:3]), meadow)
    paints, roofs, trees = ([tint(name, c, share=share) for c in tones] for name, tones in (
        ('Beblenheim', ('f1e2c0', 'e6b78f', 'd9c7a4', 'c98a72')), ('Beblenheim • toits', ('9c5140', '86483a', 'aa6248')),
        ('Haies', ('4b6034', '657a3c', '7b8a46'))))
    b = city_parts()
    for i in range(34):
        at = rise(6.75+rng.gauss(0, 1.), rng.uniform(690., 860.))
        hut(b, at, rng.uniform(-.7, .9), rng.uniform(9, 13), rng.uniform(8, 9.5), rng.uniform(5, 7), rng.uniform(5, 6.5),
            rng.choice(paints), rng.choice(roofs), rng)
    for i in range(50):
        at = rise(6.6+max(-3.8, min(3.8, rng.gauss(0, 1.5))), rng.uniform(680, 880))
        arbre(b, at, rng.uniform(7, 12), rng.uniform(6, 10), trees, rng, sides=7, sprays=26)
    for i in range(100):
        at = floor(rng.uniform(3., 26.), 1/rng.uniform(1/2500, 1/900))
        arbre(b, at, rng.uniform(7, 13), rng.uniform(6, 11), trees, rng, sides=6, sprays=0)
    b.draw('Valley • Beblenheim', 0, 0, 0)
    x, d, z, m = rise(6.35, 790.)
    bd.put(bd.church(36*m, wall='ecdcb8', trim='c39d82', roof='8d4a3b', cap='54606a', head='needle', slim=1.05, nave=.62),
           'Beblenheim • église', x, d, z, -2.2, haze=share, flood=.5, paint=True)
    # As the phone tilts, a narrow band of the painted hill comes out from
    # behind the last street. Continue the orchards down into that band.
    verger, rng = city_parts(), Random(3401)
    pears, apples = ([tint('Verger', c, share=.24) for c in tones] for tones in
                     (('475731', '738540', 'a5ae55'), ('63572f', '929142', 'c7aa51')))
    for i in range(3):
        u = -23.+rng.uniform(-.45, .25)
        while u < 23.:
            y = 307.+34.*i+9.*sin(.83*u+i*.4)+rng.uniform(-5., 5.)
            h = rng.uniform(6.4, 10.) if i else rng.uniform(4., 7.1)
            # Keep the stork silhouetted against the rows of vines.
            if 5.6 < u < 8.65:
                h = min(h, 7.45)
            arbre(verger, floor(u, y), h, rng.uniform(5., 8.1), apples if rng.random() < .27 else pears,
                  rng, sides=7, sprays=0)
            u += rng.uniform(.51, .94)
    verger.draw('Valley • Verger', 0, 0, 0)


def castle(name, at, turn, size, tones, build, flood):
    """Stand a castle on a crest. build(b, p, ...) draws it in metres of the frame."""
    x, d, z = at
    b, p = city_parts(), local((0., 0., 0., size/lens.scale(d, z)), 0.)
    build(b, p, *tones)
    bd.put(b, name, x, d+.8, z-.02*size/lens.scale(d, z), turn, flood=flood, paint=True)


def saint_ulrich(b, p, wall_, trim, dark):
    """The keep and the knights' hall with its row of windows."""
    solid(b, p, [(-.3, .17, .16, .2), (.6, .16, .15, .2), (.6, .185, .175, .2), (.63, .185, .175, .2)], wall_, True)
    for a in (.13, .2, .27):
        solid(b, p, [(.63, .035, .16, a), (.67, .035, .16, a)], trim, True)
    ruin = ((-.36, -.3), (.1, -.3), (.1, .3), (.02, .33), (-.06, .27), (-.16, .31), (-.28, .25), (-.36, .34))
    rings(b, [[p(a, q, h) for a, h in ruin] for q in (.1, -.1)], wall_)
    for k in range(5):
        lancet(b, lambda u, h, out: p(u, -.1-out, h), .08*k-.3, .12, .045, .1, dark, .002)
    for h, w, l, a in ((.12, .29, .14, -.5), (.24, .12, .12, -.675), (.1, .33, .1, .42)):
        solid(b, p, [(-.35, w, l, a, -.02), (h, w-.02, l, a, -.02)], trim if w < .2 else wall_, True)


def girsberg(b, p, wall_, trim, dark):
    solid(b, p, [(-.3, .42, .3), (.02, .3, .2), (.12, .2, .16)], trim, True)
    solid(b, p, [(.05, .15, .14, .02), (.5, .13, .12, .02)], wall_, True)
    solid(b, p, [(.5, .05, .12, -.02), (.58, .05, .12, -.02)], wall_, True)
    solid(b, p, [(0, .18, .08, -.14), (.2, .16, .08, -.14)], wall_, True)


def ribeaupierre(b, p, wall_, trim, dark):
    """The round keep, highest of the three."""
    turned(b, p, .05, 0, [(-.3, .1), (.52, .09), (.52, .102), (.56, .102)], wall_, 10)
    for a in (-.02, .05, .12):
        solid(b, p, [(.56, .035, .1, a), (.6, .035, .1, a)], trim, True)
    for h, w, a in ((.16, .35, -.2), (.27, .1, -.36), (.1, .23, .26)):
        solid(b, p, [(-.3, w, .1, a), (h, w-.01, .1, a)], wall_, True)


def koenigsbourg(b, p, wall_, trim, dark, tile):
    """The great bastion with its round towers in the west, keep and residence, the lower courts in the east."""
    solid(b, p, [(-.5, 2., .5, .02), (.05, 1.94, .46, .02), (.12, 1.92, .44, .02)], wall_, True)
    for a, r, h, cap in ((-.86, .15, .34, .16), (-.55, .15, .37, .16), (.95, .09, .2, .14)):
        turned(b, p, a, -.12, [(-.4, r), (h, r*.95), (h, r*1.1), (h+.04, r*1.1)], wall_, 12)
        turned(b, p, a, -.12, [(h+.04, r*1.13), (h+.04+cap, .01)], tile, 12)
        for u in (-.05, .05) if r > .1 else ():
            lancet(b, lambda u, h, out: p(u, -.12-1.02*r-out, h), a+u, h-.11, .035, .06, dark, 0.)
    solid(b, p, [(0, .3, .16, -.7), (.33, .3, .16, -.7)], trim, True)
    for a, w, l, eave, ridge, mat in ((-.16, .52, .3, .42, .66, trim), (.42, .34, .26, .3, .48, trim), (.74, .3, .2, .2, .33, wall_)):
        solid(b, p, [(0, w, l, a), (eave, w, l, a)], mat, True)
        solid(b, p, [(eave-.01, w+.04, l+.04, a), (ridge, w-.1, .02, a)], tile, True)
    solid(b, p, [(0, .2, .2, .19, .05), (.78, .19, .19, .19, .05)], wall_, True)
    solid(b, p, [(.78, .225, .225, .19, .05), (.82, .225, .225, .19, .05)], trim, True)
    solid(b, p, [(.82, .22, .22, .19, .05), (1.02, .01, .01, .19, .05)], tile, True)
    for k in range(6):
        for j, h in enumerate((.15, .29)):
            panel(b, lambda u, h, out: p(u, -.15-out, h), .08*k-.36, h, .032, .06, 'Window light 1' if (k+j) % 3 == 1 else dark, .002)
    for k in range(3):
        panel(b, lambda u, h, out: p(u, -.13-out, h), .33+.09*k, .16, .032, .06, dark, .002)
    lancet(b, lambda u, h, out: p(u, -.05-out, h), .19, .6, .04, .09, dark, .002)


def vosges():
    """Four planes of rounded, wooded summits, each a step paler. The outlines leave a saddle under both suns."""
    def plane(name, d, foot, haze, line, woods, **options):
        return bd.hills(name, [(u, v-foot) for u, v in line], d, .5-foot/lens.rise, haze=haze, woods=woods, rugged=.36, **options)
    plane('Ballons', 196., 6.6, .84, (
        (-31, 9.4), (-24, 9.7), (-19.5, 10.1), (-15, 9.6), (-11, 10.05), (-8.4, 9.5), (-6, 8.7), (-3.4, 8.9), (.6, 9.35), (3.2, 9.6), (4.7, 9.),
        (6.1, 8.2), (7.6, 8.3), (10, 8.9), (13, 9.7), (16, 10.05), (19.5, 9.6), (25, 9.9), (31, 9.5)), ('5a6f64', '7c8c68'),
        rock=('a7a878', '94996a'), treeline=.7, canopy=0., mist=.3, sky=.36, seed=9, detail=.7)
    plane('Hautes Vosges', 178., 6.2, .58, (
        (-31, 9.2), (-26, 9.4), (-22, 9.05), (-16.5, 9.3), (-13, 8.9), (-9.2, 9.05), (-6.4, 8.4), (-4.2, 8.7), (-1.6, 9.2), (1.4, 8.95), (4, 8.35),
        (6, 7.95), (8.6, 8.35), (11, 8.8), (14, 8.65), (18, 9.2), (23, 9.0), (31, 9.3)), ('46604f', '6e8157'),
        rock=('a3a56c', '8d955b'), treeline=.8, canopy=.02, mist=.3, sky=.24, seed=14, detail=.75)
    mid = plane('Schlossberg', 160., 5.9, .38, (
        (-31, 8.4), (-25, 8.7), (-19, 8.35), (-15, 8.5), (-11, 8.1), (-6, 7.95), (-3, 8.2), (0, 8.4), (3, 7.95), (5.5, 7.5), (7.8, 8.2), (10.2, 7.8),
        (14, 8.15), (19, 8.6), (25, 8.3), (31, 8.4)), ('2f4d3a', '566b43'), canopy=.04, mist=.26, sky=.08, seed=4, detail=.85)
    near = plane('Taennchel', 142., 5.4, .22, (
        (-31, 7.9), (-26, 8.), (-20, 8.2), (-14, 7.75), (-9.5, 7.6), (-6.8, 7.9), (-5.5, 7.9), (-4.2, 8.2), (-2, 7.85), (1, 7.6), (4, 7.1), (6, 6.7),
        (9, 7.1), (12, 7.5), (16, 7.4), (20, 7.8), (26, 8.1), (31, 8.)), ('28432c', '4f6a35'), canopy=.05, mist=.22, sky=.05, seed=6, detail=.9)
    # Single firs and beeches on the nearest plane, with clearings between them.
    rng, b = Random(3), city_parts()
    fir, beech = ([tint('Bergwald', c, .7, .22) for c in tones] for tones in (('27432a', '1f3828', '3c5a2d'), ('27432a', '3c5a2d', '58703a')))
    for i in range(4600):
        u, t = rng.uniform(-29, 29), .75*rng.random()**1.3
        if sin(u*1.7+t*9)+sin(u*.63-t*14+1.) > 1.25:
            continue
        x, d, z = near.slope(u, t)
        h, r = rng.uniform(.15, .27)/lens.scale(d, z), rng.uniform(.2, .27)
        if rng.random() < .5:
            ring_ = [(x+r*h*cos(k*.4*pi+u), d+r*h*sin(k*.4*pi+u), z) for k in range(5)]
            tone = rng.choice(fir)
            for k in range(5):
                b.face([ring_[k], ring_[(k+1) % 5], (x, d, z+h*1.15)], tone)
        else:
            arbre(b, (x, d, z-.1*h, h), 1., rng.uniform(.8, 1.1), beech, rng, sides=5, sprays=0)
    b.draw('Valley • Bergwald', 0, 0, 0).visible_shadow = False
    # The three castles of Ribeauvillé on the first plane, Haut-Kœnigsbourg on the second.
    ruin = [tint('Burg', c, .78, .3, scale=(6.,)*3) for c in ('b98873', 'd0a48c', '5a4348')]
    for name, u, turn_, size, build in (('Saint-Ulrich', -5.55, .25, 1.05, saint_ulrich), ('Girsberg', -6.75, -.2, .8, girsberg),
                                        ('Haut-Ribeaupierre', -4.2, .1, .95, ribeaupierre)):
        castle(name, near.crest(u), turn_, size, ruin, build, .34)
    castle('Haut-Kœnigsbourg', mid.crest(7.8), .12, 1.06,
           [tint('Hohkönigsburg', c, .8, .44, scale=(5.,)*3, sky=.12) for c in ('a8705d', 'bd8a74', '55383a', '6b4238')], koenigsbourg, .42)
    # A few farms high on the slopes keep a light on.
    b = city_parts()
    paint, tile = tint('Ferme', 'ead9bb', share=.4), tint('Ferme', '8d5546', share=.4)
    for ridge_, u, t in ((mid, -1.7, .3), (mid, -1.35, .33), (mid, 3.5, .42), (mid, -8.4, .34), (mid, 11.7, .36), (mid, -15.2, .4), (mid, 16.4, .3),
                         (near, 9.6, .3), (near, -12.4, .34), (near, 5.2, .3), (near, -18.6, .4)):
        x, d, z = ridge_.slope(u, t)
        hut(b, (x, d-.4, z, .0145/lens.scale(d, z)), rng.uniform(-.5, .5), 14, 9, 4.5, 5, paint, tile, rng, .75)
    b.draw('Valley • Fermes', 0, 0, 0)


bourg()
coteaux()
next_village()
vosges()
vineyard()
vendanges()
cottages()
finish()
