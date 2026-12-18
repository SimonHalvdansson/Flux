"""Alsace. A winegrower's house, a sandstone well and a walk through the vines."""
from random import Random
from country_homes import (Frame, arch_stones, broadleaf, camera, coping, finish,
                           flower_cluster, haze, lane, laying_course, leaf, leafy_crown,
                           pasture, pot, sward, wall, window)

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
surface('Pinot slope', '9e9f4c', texture=('5b773f', (.6, .7, .8), .066))
surface('Tree line', '384738', texture=('192f27', (4., 6., 3.), .045))
surface('Woodland', '4c6245', texture=('223429', (6., 7., 5.), .032))
haze(['Tree line', 'Woodland', 'Pinot slope'], 17., 94., .163)


def trail(d):
    return 1.391 + 2.482*cos((d+3.84)*.214) + .794*cos((d+15)*.089)


def track_width(d):
    return .861+.112*sin(.54*d+.17)+.052*cos(1.054*d)


def grade(x, d):
    along = min(0., ca*d-sa*x+6.916)
    lane = min(1., max(0., abs(x-trail(d))-track_width(d)-.12))
    roll = .205*sin(.317*x-.13*d)+.124*cos(.59*x+.455*d)+.042*sin(2.41*x+1.31*d)
    return -.107 + along*.055 + min(1., -along*.35)*(.19*lane+roll*(.27+.73*lane))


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
                leafy_crown(fruit, center, rng.uniform(.423, .562), rng.uniform(.32, .414), rng, 'Vine', 48)
                if rng.random() < .65:
                    px, pd = px+rng.uniform(-.093, .182), center[1]-.284
                    for j in range(4):
                        size = .104-.011*j
                        fruit.lump(px+.046*sin(j*3.98), pd, t-.257-.086*j, size, size, size*1.34,
                                   rng.choice(('Pinot', 'Cuvée', 'Muscat')), rng, 5, 2)


def donjon():
    """A broken curtain wall on the wooded ridge beyond the valley."""
    ruins = Frame('Valley • castle', -19.331, 43.619, 1.555, 17.)
    rng = Random(344)
    stone, trim, recess = 'Castle masonry', 'Worn sandstone', 'Unlit slit'
    for name, tone in ((stone,'73544b'), (trim,'976d54'), (recess,'251d21')):
        surface(name, tone, texture=('433434', (2.1, 2.1, 5.), .022))
    haze([stone, trim, recess], 17., 41., .183)
    keep = ruins.child(-.27, 0.)
    keep.tube((0,0,-1.716), (0,0,4.236), .981, stone, .839, 16)
    for i in range(16):
        face = keep.child(turn=22.5*i)
        face.box(0., -.831, 4.269, .347, .193, .185, trim)
        if i%2:
            face.box(0., -.827, 4.452, .329, .159, .243, stone)
        if i%2==0:
            face.box(0., -.86, 3.236, .124, .093, .521, recess)
        if i%4==1:
            face.box(0., -.913, 1.732, .129, .093, .486, recess)
    keep.tube((0,0,3.724), (0,0,3.917), .873, trim, .861, 16)
    keep.tube((0,0,1.316), (0,0,1.477), .962, trim, .949, 16)
    for x,d,angle,n in ((-.21,-1.43,-6.,16), (-2.68,-.83,-39.,7), (2.336,-.86,39.,7)):
        wall = ruins.child(x, d, turn=angle)
        for k in range(n):
            z = rng.uniform(.431,1.426)+.342*sin(k*1.724)
            u = (k-(n-1)*.5)*.306
            wall.box(u, 0., z*.5-.981, .312, .247, z+1.962, stone)
            if z>1.2:
                wall.box(u, -.126, .789, .081, .031, .262, recess)
    for x,z in [(-2.361,1.496), (1.813,1.61)]:
        end = ruins.child(x, -1.014, turn=17.)
        end.box(0., 0., z*.5-1.12, .651, .737, z+2.24, stone)
        end.box(0., 0., z+.075, .683, .777, .17, trim)
        end.box(0., -.37, z-.283, .104, .029, .343, recess)


def background():
    def mound(x, d):
        return exp(-.025*(x+19.331)**2-.047*(d-43.619)**2)
    def z(x, d):
        floor = -.69-.092*(d-12.)-.204*max(0., d-57.)
        relief = 1.236*sin(x*.147+.096*d) + .615*cos(d*.241-x*.153)
        return floor+min(1., max(0., (d-14)/27.))*relief+3.568*mound(x,d)
    donjon()
    pasture(6., 102., 59., None, z, 'Pinot slope')
    forest = Frame('Valley • orchards')
    rng = Random(8182)
    # Short conifers break the transition between painted mountain strata
    # and the roofs. Offset the tiers of boughs to vary each silhouette.
    for i in range(1231):
        d = rng.uniform(17., 67.)
        x = rng.uniform(-42., 42.)
        h = rng.uniform(2.32, 5.37) + .689*cos(x*.281+.18*d)
        h *= min(1., .167+1.456*(1.-mound(x,d))**2)
        w = h*rng.uniform(.126, .29)
        tree = forest.child(x, d, z(x, d))
        if i%4==1:
            tree.lump(0, 0, .396*h, 1.362*w, 1.252*w, .549*h, 'Woodland', rng, 8, 5)
            continue
        tree.tube((0, 0, -.05), (0, 0, h), w*.76, 'Tree line', .005, 6)
        for j in range(9):
            t = j/9
            base = h*(.054+.83*t)
            for i in range(5):
                a = 2*pi*i/5+j*.866
                r = w*(1.-t*.862)*rng.uniform(.856, 1.314)
                dx, dd = r*cos(a), r*sin(a)
                tree.face([(dx, dd, base), (dx*.46-dd*.62, dd*.46+dx*.62, base+.031*h),
                           (0., 0., base+h*.224), (dx*.46+dd*.62, dd*.46-dx*.62, base+.02*h)],
                          rng.choice(('Woodland', 'Tree line')))


background()
vineyard()
cottages()
finish()
