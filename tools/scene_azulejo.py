"""A blue-and-white azulejo house on the slopes of the Douro valley."""
from bisect import bisect_right
from math import ceil, tan
from random import Random
from hillside import color, key, moments
from country_homes import (Frame, bough, broadleaf, camera, chimney, finish, flower_cluster,
                           haze, hip_roof, laying_course, leaf, leafy_crown,
                           pot, sward, wall, window)

camera(189., 13.72, 4.18, -.285)
angle = 28.55
ca, sa = cos(angle*pi/180), sin(angle*pi/180)
street = Frame('Largo', .138, .184, .078, angle)
unit = .364
width, length = 22*unit+.824, 16*unit+.824
base, story = .762, unit*8
eave = base+story*3

surface('Chalk glaze', 'fff9e9', .315, texture=('e4e2d1', (18., 18., 16.), .002))
surface('Faience white', 'fff9e6', .34, texture=('e0e8ec', (15., 14., 16.), .002))
surface('Glazed indigo', '102978', .416, texture=('081149', (13., 15., 12.), .003))
surface('Cobalt', '113fa5', .386, texture=('0b1c69', (14., 14., 12.), .002))
surface('Royal blue', '2e56b6', .374, texture=('1a2e79', (15., 12., 11.), .004))
surface('Blue wash', '739ed7', .381, texture=('234887', (14., 14., 11.), .003))
surface('Grey joint', 'b9b5a7', .68, texture=('8c8576', (6., 7., 8.), .018))
surface('Lioz', 'fce5c1', texture=('cab49d', (8., 9., 5.), .013))
surface('Lioz cor de rosa', 'ddbbaa', texture=('b49a8c', (7., 8., 5.), .017))
surface('Moulding', 'fff2d7', texture=('e3cdb3', (9., 7., 6.), .008))
surface('Painted cream', 'fff0d7', texture=('e0c9ad', (11., 9., 3.), .003))
surface('Chestnut door', 'c28125', texture=('94551a', (16., 16., 2.), .007))
surface('Panel beading', 'f1bc56', texture=('c3812a', (11., 7., 3.), .005))
surface('Pale bronze', 'ab6f34', .36, .67)
surface('Vermilion plaster', 'e18166', texture=('b85345', (3., 2., 4.), .023))
surface('Ochre plaster', 'f0b960', texture=('c68b4e', (4., 3., 5.), .021))
surface('Blue stucco', '9ebbb2', texture=('648485', (2.45, 2.6, 4.), .016))
surface('Cast iron', '253b36', .38, .63, ('12251e', (6, 5, 2), .008))
surface('Bronze rain pipe', '645041', .371, .58)
surface('Recessed footlight', 'ffc57b', .43, glow=1.781)
surface('Orange peel', 'ff8919', .64, texture=('e55012', (19.,17.,18.), .003))
surface('Douro lemon', 'ffdc3e', .63)
surface('Canvas stripe', 'e8532d', .77, texture=('b23418', (12.,15.,12.), .004))
surface('Market denim', '284562', .82)
surface('Terra', 'c07c57')
surface('Pavement chalk', 'fff3da', texture=('c6b4a9', (9., 11., 7.), .012))
surface('Island limestone', 'ecd7be', texture=('b7a796', (11., 9., 6.), .013))
surface('Black basalt', '43424a', texture=('2a2932', (8., 9., 6.), .014))
surface('Grey basalt', '5d5d6d', texture=('302d2e', (4., 7., 3.), .018))
surface('Granite kerb', 'b59c81', texture=('776854', (5., 7., 6.), .021))
surface('Portland limestone', 'd7bda1', texture=('9c8069', (6., 7., 5.), .018))
surface('Fitted granite', '9f9187', texture=('75675f', (11., 7., 6.), .015))
for i, shade in enumerate(('674389', '8350a7', '9d65c3', 'b781d3', 'd59ef6', 'e8c2fc')):
    surface('Jacaranda blossom %d' % i, shade, .62)
stones = ('Pavement chalk', 'Island limestone', 'Carrara', 'Pavement chalk')
basalt = ('Black basalt', 'Black basalt', 'Grey basalt')
retaining = ('Granite kerb', 'Portland limestone', 'Lioz cor de rosa', 'Coursed stone')
quay = -6.893
foot = .138, .184+quay/ca
steps_width = 3.357


def brushwork():
    """A quarter of a rosette and its neighbouring quatrefoil, sharing
    the same diagonal. Use interlocking faces to keep the cobalt decoration
    visible on every tile, including in a plain material export.
    """
    count = 6
    for opposite in (False, True):
        colors = (('Cobalt', 'Chalk glaze', 'Glazed indigo', 'Chalk glaze',
                   'Royal blue', 'Glazed indigo', 'Chalk glaze') if not opposite else
                  ('Chalk glaze', 'Glazed indigo', 'Royal blue', 'Chalk glaze',
                   'Cobalt', 'Blue wash', 'Faience white'))
        previous = None
        for i in range(count+1):
            a = i*pi/(2*count)
            p = .5+.5*cos(4*a)
            if opposite:
                p = 1.-p
            radius = (0., .148, .218+.156*p, .338+.218*p, .461+.235*p,
                      .73+.078*p, .886, 1.)
            x = cos(a)/(cos(a)+sin(a))
            row = [(1-r*x, 1-r*(1-x)) if opposite else (r*x, r*(1-x)) for r in radius]
            if previous is not None:
                for j, color in enumerate(colors):
                    outline = [previous[j], previous[j+1], row[j+1]]
                    if j:
                        outline.append(row[j])
                    yield outline, color
            previous = row


design = list(brushwork())


def tiles(f, columns, windows):
    for i in range(columns):
        x = (i-(columns-1)*.5)*unit
        for j in range(24):
            z = base+(j+.5)*unit
            if any(abs(x-u)<w*.5 and v<z<v+h for u, v, w, h in windows):
                continue
            # Turn alternate squares a quarter or half turn, as a tile setter
            # would. The four corners meet to form a full painted flower.
            sx, sz = unit-.009, unit-.009
            if i%2:
                sx *= -1
            if j%2:
                sz *= -1
            for contour, mat in design:
                points = [(x+sx*(u-.5), -.023, z+sz*(v-.5)) for u, v in contour]
                f.face(points if sx*sz>0 else points[::-1], mat)


def front_door(f):
    w = 4*unit
    height = base+unit*6
    f.box(0, .084, height/2, w+.021, .155, height+.006, 'Chestnut door')
    for i in (-1, 1):
        f.box(i*(w/2+.094), -.02, height/2, .188, .191, height, 'Lioz')
        f.box(i*(w/2-.043), -.017, height/2, .084, .106, height, 'Panel beading')
        for z, size in ((.402, .568), (1.523, 1.472)):
            x = i*w*.223
            f.box(x, -.012, z, .463, .075, size, 'Panel beading')
            f.box(x, -.046, z, .381, .047, size-.109, 'Chestnut door')
        f.lump(i*.107, -.11, 1.117, .059, .078, .069, 'Brasswork')
        f.box(i*.109, -.044, 1.012, .073, .073, .244, 'Pale bronze')
    f.box(0, -.063, 1.189, .052, .052, 2.378, 'Panel beading')
    f.box(0, -.039, 2.393, w, .119, .102, 'Panel beading')
    f.box(0, -.063, height+.088, w+.475, .231, .193, 'Moulding')
    f.box(0, -.048, 2.667, w-.146, .043, .435, 'Window light 1')
    for j in range(5):
        x = (j-2)*.253
        f.line([(x-.122, -.09, 2.67), (x, -.09, 2.855), (x+.124, -.09, 2.67),
                (x, -.09, 2.481), (x-.122, -.09, 2.67)], .019, 'Pale bronze', 5)
    f.box(0, -.174, -.02, w+.294, .417, .102, 'Lioz')
    f.light('Hall lantern', (0, -.69, 2.437), 23., .433, 'ffb265', (0, -.117, .671))


def base_courses(f, span, opening, rng):
    colored = ('Lioz cor de rosa', 'Dry lime', 'Lioz')
    for i in range(2):
        for left, right in ([(-span/2, -.897), (.897, span/2)] if opening else [(-span/2, span/2)]):
            laying_course(f, left, right, -.054, base*(i+.5)/2, .14, base/2, 1.162, colored, rng, .009)


def balcony(f, rng, high):
    # Pale stone cantilevers, the forged balustrade and six-bell scrolls.
    w = 7.224
    f.box(0, -.459, -.075, w+.157, 1.047, .153, 'Lioz')
    f.box(0, -.429, -.159, w+.033, .969, .052, 'Moulding')
    iron = 'Wrought iron'
    for i in range(5):
        bracket = f.child((i-2)*1.597, turn=90)
        bracket.prism([(-.771, -.176), (-.084, -.554), (-.084, -.176)], -.075, .15, 'Lioz')
    for i in range(2):
        z = .112 if not i else 1.032
        f.box(0, -.936, z, w+.071, .049, .046 if not i else .071, iron)
        for side in (-1, 1):
            f.box(side*w/2, -.479, z, .055, .927, .061, iron)
    for sign in (-1, 1):
        for j in range(5):
            f.box(sign*w/2, -.163*j-.152, .523, .039, .036, 1.061, iron)
    for j in range(19):
        x = w*(j/18-.5)
        f.box(x, -.936, .52, .045 if j%3==0 else .031, .048, 1.04, iron)
        if not j%3:
            f.lump(x, -.935, 1.115, .059, .059, .069, 'Pale bronze')
        if j==18:
            continue
        for side in (-1, 1):
            u = x+w/36
            f.line([(u, -.939, .119), (u+.126*side, -.939, .288),
                    (u+.07*side, -.939, .525), (u+.129*side, -.939, .78),
                    (u, -.939, 1.023)], .016, iron, 5)
        f.lump(x+w/36, -.937, .56, .056, .044, .11, iron, n=5, bands=2)
    blooms = f.child(name='Sedum & catmint • balcony pots')
    for j, x in enumerate(((-2.218, 1.956, 2.671) if high else (-1.582, 2.969))):
        h = rng.uniform(.486, .671)
        pot(f, x, -.543, 0, h)
        leafy_crown(blooms, (x, -.684, h+.396), h*.693, h*.743, rng, 'Lime', 38)
        for k in range(3):
            flower_cluster(blooms, x+(k-1)*.21, -.899, h+rng.uniform(.56, .728), .266, rng,
                           'Lilac' if (j+high)%3 else 'Rose', 11)


def azulejos():
    rng = Random(163)
    for i in range(4):
        visible = i<2
        front = i==0
        half = length/2 if not i%2 else width/2
        span = width if not i%2 else length
        f = street.child(turn=-90*i, name='Glazed house').child(d=-half)
        columns = 16 if i%2 else 22
        xs = [0] if i%2 else [-unit*7, 0, unit*7]
        rectangles = []
        for k in range(3):
            for j, x in enumerate(xs):
                if front and k==0 and j==1:
                    rectangles.append((0., 0., unit*4, base+unit*6))
                    front_door(f)
                    continue
                dims = (x, base+story*k, unit*4, unit*6)
                rectangles.append(dims)
                light = (0, 1, 2, 3, 2, 0, 1, 2, 0)[3*k+j] if visible else rng.choice((2, 4, 5))
                window(f, dims, light, 'Painted cream', 'Moulding', bars=(2, 3), simple=not visible)
                f.box(x, -.019, dims[1]+unit*4.583, 4*unit, .082, .085, 'Painted cream')
        wall(f, span, eave, rectangles, 'Grey joint' if visible else 'Cottage cream')
        if visible:
            tiles(f.child(name='Azulejos • glazed rosettes'), columns, rectangles)
            for sign in (-1, 1):
                f.box(sign*(columns*unit/2-.032), -.039, (base+eave)/2, .064, .022, eave-base, 'Cobalt')
            for z in (base+.061, eave-.132):
                f.box(0, -.03, z, columns*unit, .029, .083, 'Glazed indigo')
            for x, y, w, h in rectangles:
                if y==0:
                    continue
                for sign in (-1, 1):
                    f.box(x+sign*(w/2+.156), -.036, y+h/2, .049, .018, h+.374, 'Cobalt')
                    f.box(x, -.036, y+h/2+sign*(h/2+.167), w+.354, .021, .042, 'Cobalt')
        base_courses(f, span, front, rng)
        for sign in (-1, 1):
            for k in range(12):
                f.box(sign*(span/2-.178), -.037, base+(2*k+1)*unit, .461, .153, 2*unit-.011, 'Lioz')
        f.box(0, -.04, eave-.014, span+.238, .17, .149, 'Lioz')
        f.box(0, -.084, eave+.111, span+.369, .243, .12, 'Moulding')
        f.box(0, -.102, eave+.211, span+.534, .314, .069, 'Lioz')
        if front:
            for k in (1, 2):
                balcony(f.child(z=base+k*story-.053, name='Varandas • wrought iron'), rng, k==2)
            for x in (-1.688, 1.688):
                pot(f, x, -.543, .0, .611)
                f.tube((x, -.549, .584), (x, -.543, 1.337), .031, 'Branch')
                bush = f.child(name='Sedum & catmint • doorway')
                leafy_crown(bush, (x, -.548, 1.312), .414, .623, rng, 'Olive', 143)
    hip_roof(street.child(z=eave+.371, name='Red clay hipped roof'), width+.767, length+.731,
             1.491, rng, spacing=.304)
    chimney(street.child(2.231, .449, eave+.991), 1.09, 'Lioz', False)


def stucco(f, w, d, h, tone, rng):
    for k in range(4):
        x, back = (w, d) if not k%2 else (d, w)
        a = f.child(turn=-90*k).child(d=-back/2)
        centers = [-x*.268, 0., x*.268] if x>=7.06 else [-x*.212, x*.212]
        openings = []
        for i in range(2):
            for j, u in enumerate(centers):
                if not i and not k and j==1:
                    openings.append((u, 0., 1.179, 2.564))
                    a.box(u, .147, 1.287, 1.203, .227, 2.6, 'Cast iron')
                    for side in (-1, 1):
                        a.box(u+side*.644, -.025, 1.293, .132, .115, 2.585, 'Lioz')
                        for n in range(2):
                            a.box(u+side*.271, .017, n*.98+.639, .431, .072, .825, 'Bronze rain pipe')
                    a.box(u, -.029, 2.55, 1.497, .15, .156, 'Moulding')
                    a.box(u, -.029, 2.271, .991, .063, .201, 'Window light 3')
                else:
                    rect = (u, .711+i*h/2, 1.069, 1.78)
                    openings.append(rect)
                    light = rng.choice((1, 2, 3, 4, 4, 5))
                    window(a, rect, light, 'Painted cream', 'Moulding', bars=(2, 3), simple=k>1)
        wall(a, x, h, openings, tone)
        a.box(0, -.053, h-.146, x+.141, .111, .173, 'Lioz')
        a.box(0, -.078, h-.052, x+.23, .146, .091, 'Moulding')
        for side in (-1, 1):
            a.box(side*(x*.5-.101), -.026, h/2, .242, .119, h, 'Lioz')
        a.tube((x*.5-.343, -.169, .146), (x*.5-.343, -.169, h), .054, 'Bronze rain pipe')
    hip_roof(f.child(z=h+.077, name='Hipped roofs • Douro houses'), w+.563, d+.624, 1.283,
             rng, spacing=.379)
    chimney(f.child(w*.266, .256, h+.526), .952, 'Lioz', False)


def lamp_post(f, height=3.413):
    metal = 'Cast iron'
    for bottom, top, r0, r1 in [(0., .096, .249, .246), (.086, .168, .18, .16),
                                (.164, .617, .138, .11), (.601, .671, .151, .146),
                                (.677, height-.58, .098, .057)]:
        f.tube((0, 0, bottom), (0, 0, top), r0, metal, r1, 10)
    for z in (.691, 1.084, height-.732):
        f.tube((0, 0, z-.026), (0, 0, z+.036), .113, 'Pale bronze', n=9)
    f.tube((0, 0, height-.587), (0, 0, height-.381), .063, metal, .191, 8)
    f.tube((0, 0, height-.376), (0, 0, height+.206), .19, 'Lamplight', .31, 6)
    for i in range(6):
        a = i*pi/3
        f.tube((.19*cos(a), .19*sin(a), height-.38), (.32*cos(a), .32*sin(a), height+.216),
               .019, metal, n=5)
    f.tube((0, 0, height+.202), (0, 0, height+.263), .366, metal, n=6)
    f.tube((0, 0, height+.261), (0, 0, height+.515), .373, metal, .088, 6)
    f.lump(0, 0, height+.547, .079, .079, .115, 'Pale bronze')
    f.light('Lantern light on the calçada', (0, -.18, height-.542), 56., .452, 'ffb765')


def tessera(f, u0, u1, lower, upper, mat, z=0.):
    f.face([(u0, lower(u0), z), (u1, lower(u1), z),
            (u1, upper(u1), z), (u0, upper(u0), z)], mat)


def calçada(rng):
    # The wave always follows the run of the pavement. Individual limestone
    # and basalt tesserae follow that curve instead of a square decal.
    pad = street.child(name='Hand-laid limestone paving')
    pad.box(0, 4.641, -.342, 73., 2*(4.641-quay), .647, 'Grey joint')
    f = street.child(name='Marble tiles • Calçada portuguesa')
    for row in range(21):
        def wave(x):
            return -5.246+.244*sin(1.865*x)+.073*sin(3.731*x+.763)
        def y(x, k):
            if k <= 9:
                t = k/9
                return (quay+.093)*(1.-t)+(wave(x)-.142)*t
            if k <= 11:
                return wave(x)+.142*(k-10.)
            t = (k-11)/10
            return (wave(x)+.142)*(1.-t)-3.119*t
        lower, upper = (lambda x: y(x, row)+.006), (lambda x: y(x, row+1)-.006)
        for j in range(343):
            a = (j-171.5)*.177+.089*(row%2)
            tessera(f, a+.005, a+.171, lower, upper,
                    rng.choice(basalt if row in (9, 10) else stones), rng.uniform(-.009, -.001))
    for j in range(32):
        d = -3.133+j*.303
        for k in range(134):
            x = (k-67.)*.394+.188*(j%2)
            f.box(x, d+.162, -.016, .378, .292, .029, rng.choice(('Fitted granite', 'Island limestone')))
    center = sa*quay/ca
    for a, b in ((-34., center-steps_width/2), (center+steps_width/2, 34.)):
        laying_course(street, a, b, quay+.012, -.135, .259, .303, .476, retaining, rng)


def jacaranda(root, height, rng):
    """Open vase-shaped branching with violet flower panicles on the outside."""
    h = height
    wood = root.child(name='Crown clusters • jacaranda twigs')
    bloom = root.child(name='Crown clusters • jacaranda blossom')
    heel = Vector((0, 0, -.074))
    knee = h*Vector((.022, -.012, .126))
    fork = h*Vector((-.018, .019, .274))
    bough(root, [heel, knee, fork], h*.0271, h*.0168, 'Aged limb')
    for j in range(7):
        a = j*2.39996+rng.uniform(-.192, .192)
        direction, side = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        start = fork.lerp(knee, rng.uniform(-.07, .327))
        spread = h*rng.uniform(.248, .344)
        if j in (2, 5):
            spread *= .397
        turn = start+direction*spread*.318+side*(h*rng.uniform(-.044, .053))
        turn.z = rng.uniform(.367, .454)*h
        elbow = turn+direction*(spread*.424)+side*(h*rng.uniform(-.053, .021))
        elbow.z = turn.z+h*rng.uniform(.083, .132)
        bough(root, [start, turn, elbow], h*rng.uniform(.012, .017), h*.0072, 'Aged limb')
        for k in range(4):
            end = fork+direction*spread*rng.uniform(.769, 1.233)+side*(h*(k-1.5)*.076)
            end.z = h*rng.uniform(.785, .936)-.606*spread
            if not k:
                end.z += .068*h
            middle = elbow.lerp(end, .484)+side*(h*rng.uniform(-.064, .042))
            middle.z += rng.uniform(-.046, .037)*h
            bough(wood, [elbow, middle, end], h*.0079, h*.0018, 'Branch')
            for i in range(5):
                branch = middle.lerp(end, rng.uniform(.338, .892))
                p = end+Vector((.072*cos(i*2.399), .068*sin(i*2.399), rng.uniform(-.079, .031)))*h
                wood.tube(branch, p, .0041*h, 'Branch', .0016*h, 4)
                for n in range(10):
                    t = branch.lerp(p, rng.random())
                    size = rng.uniform(.021, .044)*h
                    leaf(wood, t, size, size*.249, 2.399*n, size*rng.uniform(-.71, .47),
                         'Herbs leaf %d' % rng.randrange(1, 5))
                size = rng.uniform(.037, .065)*h
                hue = rng.choice((0, 1, 2, 2, 3))
                bloom.lump(*p, size, size*.917, size*.668, 'Jacaranda blossom %d' % hue, rng, 6, 3)
                for n in range(13):
                    a = n*2.39996
                    z = rng.uniform(-.419, .869)*size
                    reach = size*sqrt(1.-(z/size)**2)*rng.uniform(.617, 1.136)
                    bud = p+Vector((reach*cos(a), reach*sin(a), z))
                    r = rng.uniform(.196, .476)*size
                    shade = max(0, min(5, hue+rng.randint(-1, 2)+round(1.62*z/size)))
                    bloom.lump(*bud, r, r*.919, r*1.323, 'Jacaranda blossom %d' % shade, rng, 5, 2)


def wild_olive(root, h, rng, street_tree=False):
    """Thin sunlit spears of leaves around low, spreading olive branches."""
    crown = root.child(name='Crown clusters • silvery foliage')
    trunk = Vector((0, 0, -.073))
    elbow = Vector((rng.uniform(-.046, .058), .019, .163))*h
    fork = Vector((rng.uniform(-.063, .054), -.018, .345 if street_tree else .223))*h
    bough(root, [trunk, elbow, fork], h*.029, h*.0169, 'Aged limb')
    kind = 'Lime' if street_tree else 'Olive'
    for j in range(7):
        a = 2.39996*j
        heading = Vector((cos(a), sin(a), 0))
        side = Vector((-sin(a), cos(a), 0))
        base = fork.lerp(elbow, rng.uniform(-.196, .263))
        end = fork+heading*h*rng.uniform(.178, .295)
        end.z = h*rng.uniform(.475, .617) + (.088*h if street_tree else 0.)
        if j==6:
            end = (fork+end)*.5
            end.z += .263*h
        middle = base.lerp(end, .518)+side*h*rng.uniform(-.062, .037)
        middle.z -= .051*h
        bough(root, [base, middle], h*.0131, h*.0086, 'Aged limb')
        bough(crown, [middle, end], h*.0093, h*.0041, 'Aged limb')
        for k in range(4):
            tip = end+side*h*(k-1.52)*.082+heading*h*rng.uniform(-.123, .124)
            tip.z += h*rng.uniform(.106, .223)
            if k==0:
                tip.z += h*.081
            bough(crown, [middle.lerp(end, .61), tip], h*.0053, h*.0024, 'Branch')
            for n in range(6):
                a = n*2.39996+rng.uniform(-.218, .225)
                radius = h*rng.uniform(.022, .099)
                p = tip+Vector((radius*cos(a), radius*sin(a), h*rng.uniform(-.087, .074)))
                r = h*rng.uniform(.046, .069)
                crown.lump(*p, r*.882, r*.769, r*.683, kind+' leaf %d' % rng.randint(0, 2), rng, 6, 3)
                for i in range(20 if street_tree else 14):
                    b = i*2.137
                    foot = p+Vector((r*.781*cos(b), .616*r*sin(b), rng.uniform(-.586, .621)*r))
                    size = r*rng.uniform(.493, .918) if street_tree else r*rng.uniform(.703, 1.357)
                    for sign in (-1, 1):
                        leaf(crown, foot, size, size*.281, b+sign*.618, size*rng.uniform(-.723, .926),
                             kind+' leaf %d' % rng.choice((1, 1, 2, 2, 3, 4)))


def laranjeira(root, h, rng):
    """A compact orange tree, with the fruit hanging just outside the crown."""
    crown = root.child(name='Crown clusters • laranjeiras')
    fork = (-.092,.034,.36*h)
    root.line([(0,0,-.19),(.045,-.023,h*.191),fork],.041*h,'Branch')
    for i in range(8):
        a = 2.39996*i
        r = h*rng.uniform(.175,.251) if i < 6 else h*.076
        x, d = r*cos(a), r*sin(a)
        z = (.589+.052*sin(6.71*a) if i < 6 else .785)*h
        root.tube(fork,(x,d,z),h*.025,'Branch',h*.012)
        w = h*rng.uniform(.174,.24)
        leafy_crown(crown,(x,d,z),w,w*.944,rng,'Herbs',51)
        for j in range(6):
            t = a+rng.uniform(-1.33,1.33)
            u = rng.uniform(-.71,.29)
            span = w*sqrt(1-u*u)
            crown.lump(x+span*cos(t),d+.87*span*sin(t),z+.91*w*u,.087,.091,.09,'Orange peel',rng,6,3)


def fruit_stall():
    """A fruit stand on the calçada, shaded by a scalloped market umbrella."""
    rng = Random(642)
    f = street.child(4.32, -5.463, -.005, -8., 'Laranjas • fruit stand')
    cream = 'Cottage cream'
    # The seams in the canvas run along the ribs. Bow the hem between them.
    mast = f.child(-.56, .48)
    mast.tube((0,0,0),(0,0,.13),.367,'Cast iron',.231,10)
    mast.tube((0,0,.126),(0,0,2.89),.036,'Painted cream',n=8)
    mast.lump(0,0,2.913,.061,.061,.09,'Pale bronze')
    for i in range(12):
        mat = cream if i%2 else 'Canvas stripe'
        def seam(j, r, z):
            a = (i+j/4)*pi/6
            return r*cos(a), r*sin(a), z-.049*r*sin(j*pi/4)
        for j in range(4):
            mast.face([(0,0,2.89), seam(j,.77,2.732), seam(j+1,.77,2.732)],mat)
            mast.face([seam(j,.77,2.732),seam(j,1.57,2.391),
                       seam(j+1,1.57,2.391),seam(j+1,.77,2.732)],mat)
            mast.face([seam(j,1.57,2.391),seam(j,1.566,2.251-.083*sin(j*pi/4)),
                       seam(j+1,1.566,2.251-.083*sin((j+1)*pi/4)),seam(j+1,1.57,2.391)],mat)
        mast.line([(0,0,2.363),seam(0,.769,2.695),seam(0,1.575,2.366)],.017,'Walnut',5)
    # A pair of wooden trestles and four tilted trays. Face the best fruit outwards.
    for side in (-1,1):
        for s in (-1,1):
            f.tube((side*.911,s*.498,.008),(side*.911,-s*.348,.824),.049,'Chestnut',n=5)
    f.box(0,0,.815,2.343,.888,.092,'Summer oak')
    for i in range(4):
        tray = f.child((i-1.5)*.572,0,.874)
        tray.child(turn=90.).prism([(-.39,-.014),(.39,-.014),(.39,.414),(-.39,.172)],
                                   -.262,.524,'Walnut')
        for s in (-1,1):
            tray.box(0,s*.391,.207+s*.105,.557,.035,.198,'Summer oak')
            tray.child(s*.266,0,0,90.).beam((-.391,0,.119),(.391,0,.314),.202,.032,'Summer oak')
        for j in range(5):
            for k in range(4):
                u,v = (k-1.5)*.126+rng.uniform(-.009,.009),(j-2)*.148
                h = .349+v*.31+rng.uniform(-.02,.02)
                tray.lump(u,v,h,.074,.075,.091 if i==2 else .076,
                          ('Orange peel','Douro lemon','Lime leaf 3','Orange peel')[i],rng,7,4)
                if not (k+2*j)%5:
                    leaf(tray,(u,v,h+.065),.116,.043,rng.random()*pi*2,.037,'Lime leaf 1')
    # A linen blouse, indigo apron and folded head scarf beside the stand.
    p = f.child(1.459,-.163,turn=-72.)
    for side in (-1,1):
        p.tube((side*.118,0,0),(side*.109,0,.831),.083,'Market denim',.097)
        p.tube((side*.198,0,1.357),(side*.274,-.126,1.096),.093,cream,.077)
        p.tube((side*.274,-.126,1.096),(side*.192,-.421,1.286),.063,'Terra',.046)
        p.lump(side*.192,-.421,1.286,.072,.066,.059,'Terra')
    p.tube((0,0,.887),(0,0,1.367),.188,cream,.223,10)
    p.lump(0,0,1.327,.24,.157,.131,cream)
    p.tube((0,0,.388),(0,0,.98),.359,'Market denim',.199,10)
    p.box(0,-.189,1.146,.314,.048,.389,'Market denim')
    p.tube((0,0,1.396),(0,0,1.578),.089,'Terra')
    p.lump(0,-.042,1.592,.15,.151,.184,'Terra',n=10,bands=6)
    p.lump(0,.011,1.693,.166,.176,.148,'Canvas stripe',n=9,bands=5)
    p.lump(.152,.078,1.661,.087,.125,.082,'Canvas stripe')
    mast.lump(.03,0,2.21,.111,.111,.144,'Recessed footlight')
    mast.light('Largo • fruit seller',(.673,-.737,2.134),25.,.29,'ffcf96')


def square():
    rng = Random(254)
    calçada(rng)
    fruit_stall()
    for x, d, t, w, depth, h, tone in [
        (-10.582, .161, 2., 7.235, 5.79, 6.108, 'Ochre plaster'),
        (11.247, .476, -1., 7.367, 6.294, 6.452, 'Vermilion plaster'),
        (-19.674, 1.197, 8., 7.43, 5.718, 6.247, 'Old plaster'),
        (19.996, 1.634, 5., 7.765, 6.196, 6.051, 'Blue stucco'),
        (-28.127, 2.029, 1., 6.992, 6.788, 5.917, 'Blue stucco'),
        (28.941, 2.137, -6., 7.486, 5.681, 5.995, 'Ochre plaster'),
    ]:
        stucco(street.child(x, d, 0, t, 'Largo • limewashed houses'), w, depth, h, tone, rng)
    for x, d, h in [(-8.749, -5.817, 3.489), (13.123, -5.674, 3.483), (-20.124, -4.232, 3.143),
                    (-5.887, 1.351, 3.246), (6.029, .471, 3.619)]:
        lamp_post(street.child(x, d, name='Candeeiros'), h)
    for x, d, h, bloom in ((-12.917, -5.194, 5.778, True), (8.074, -5.132, 5.412, True),
                           (16.492, -4.243, 10.413, False), (-18.374, -4.217, 12.374, False),
                           (-25.817, -5.017, 7.463, True), (25.988, -4.882, 7.164, True)):
        tree = street.child(x, d, name='Twisting trunks')
        tree.tube((0, 0, -.029), (0, 0, .059), .743, 'Lioz', n=12)
        tree.tube((0, 0, .042), (0, 0, .072), .633, 'Potting soil', n=12)
        if not bloom:
            wild_olive(tree, h, rng, True)
        elif abs(x)<18:
            jacaranda(tree, h, rng)
        else:
            broadleaf(tree, h, rng, 'Herbs', 1.027, 'Lilac', detailed=False)


def join_flights(start, end, rng):
    """Miter the flights with a landing. Continue the pavement across each
    trapezoidal bend and lay the kerb to the same three-dimensional profile.
    """
    x, d, z, theta = start
    u, v, phi = end
    half = steps_width/2

    def point(offset, t, h):
        return ((1-t)*(x+offset*cos(theta))+t*(u+offset*cos(phi)),
                (1-t)*(d+offset*sin(theta))+t*(v+offset*sin(phi)), z+h)

    def slab(f, u0, u1, t0, t1, lower, upper, mat):
        f.shape([point(i, j, k) for k in (lower, upper) for j in (t1, t0) for i in (u0, u1)],
                [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4),
                 (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)], mat)

    slab(Frame('Hand-laid limestone paving'), -half-.05, half+.05, 0, 1, -.336, -.019, 'Grey joint')
    border = Frame('Escadas • cut granite')
    for side in (-1, 1):
        u0 = side*(half+.171)
        length = sqrt(sum((a-b)**2 for a, b in zip(point(u0, 0, 0), point(u0, 1, 0))))
        n = max(2, round(length/.524))
        slab(border, u0-.153, u0+.153, 0, 1, -.421, .434, 'Fitted granite')
        for j in range(n):
            t0, t1 = (j+.013)/n, (j+.987)/n
            for i in range(3):
                slab(border, u0-.174, u0+.174, t0, t1, .245*(i-1), .245*i-.008, rng.choice(retaining))
            slab(border, u0-.19, u0+.19, t0, t1, .488, .592, rng.choice(stones))
    paving = Frame('Marble tiles • wave landings')

    def bend(s, k):
        center = .5+.113*sin(2.71*s)+.04*sin(4.12*s)
        if k<=8:
            return k/8*(center-.049)
        if k<10:
            return center
        return 1.-(18-k)/8*(1.-center-.049)

    for row in range(18):
        for i in range(21):
            a = (i/21-.5)*steps_width+.005
            b = a+steps_width/21-.009
            paving.face([point(a, bend(a, row+1)-.002, 0), point(b, bend(b, row+1)-.002, 0),
                         point(b, bend(b, row)+.002, 0), point(a, bend(a, row)+.002, 0)],
                        rng.choice(basalt if row in (8, 9) else stones))


def glazed_riser(f, y, h, rise, odd):
    """A row of indigo lozenges on white glazed tile, below the stone nosing."""
    bottom, top = h-rise-.004, h-.061
    f.box(0, y-.011, (bottom+top)/2, steps_width, .016, top-bottom, 'Faience white')
    for i in range(15):
        u = steps_width*((i+.5)/15-.5)
        half = steps_width/30-.007
        f.face([(u,y-.027,bottom), (u+half,y-.027,(bottom+top)/2),
                (u,y-.027,top),(u-half,y-.027,(bottom+top)/2)],
               'Royal blue' if (odd+i)%2 else 'Glazed indigo')


def urn(p, rng, bloom):
    """Painted finials on the turns, with a little spill of geraniums."""
    p.box(0,0,.324,.47,.472,.634,'Lioz')
    p.box(0,0,.664,.532,.538,.081,'Moulding')
    p.tube((0,0,.699),(0,0,.796),.164,'Cobalt',.091,10)
    p.tube((0,0,.79),(0,0,.939),.102,'Chalk glaze',.24,12)
    p.tube((0,0,.93),(0,0,1.109),.24,'Faience white',.264,12)
    p.tube((0,0,1.037),(0,0,1.097),.268,'Royal blue',.27,12)
    p.tube((0,0,1.101),(0,0,1.162),.288,'Glazed indigo',.296,12)
    flowers = p.child(name='Sedum & catmint • geraniums')
    leafy_crown(flowers,(0,0,1.231),.342,.212,rng,'Lime',31)
    for i in range(6):
        a = i*pi/3
        flower_cluster(flowers,.246*cos(a),.246*sin(a),rng.uniform(1.186,1.451),.17,rng,bloom,9)


def stairway():
    runs = ((angle, 8, .463, .161), (-38., 9, .528, .166), (37., 10, .539, .157),
            (-8., 10, .486, .157), (-29., 10, .498, .162), (22., 10, .552, .153),
            (-8., 23, .539, .149))
    rng = Random(989)
    flower_rng = Random(693)
    banks = {-1: [], 1: []}
    half = steps_width/2
    x, d = foot
    z = .078
    for j, (turn, n, tread, rise) in enumerate(runs):
        theta = turn*pi/180
        f = Frame('Escadas • cut granite', x, d, z, turn)
        for side in (-1, 1):
            u = side*(half+.171)
            banks[side].append((d+u*sin(theta), x+u*cos(theta), z))
        for i in range(n):
            mid, h = -tread*(i+.5), -rise*(i+1)
            f.box(0, mid, h-.166, steps_width+.043, tread+.006, .228, 'Granite kerb')
            count = rng.choice((3, 4))
            for k in range(count):
                u = ((k+.5)/count-.5)*steps_width
                f.box(u, mid-.02, h-.032, steps_width/count-.011, tread+.045, .064,
                      rng.choice(('Lioz', 'Island limestone', 'Lioz cor de rosa')))
            if i < n-1:
                glazed_riser(f, mid-tread*.5, h, rise, i)
            for side in (-1, 1):
                u = side*(half+.171)
                f.box(u, mid, h-.023, .311, tread+.024, 1.016, 'Fitted granite')
                for k in range(2):
                    f.box(u, mid, h+.245*(k-.5), .347, tread-.012, .236, rng.choice(retaining))
                stone = f.child(u, mid, h, turn=90)
                run = tread*.488
                stone.prism([(-run, .244), (run, .244), (run, .48+rise), (-run, .48)],
                            -.174, .348, rng.choice(retaining))
                stone.prism([(-run, .488), (run, .488), (run, .592+rise), (-run, .592)],
                            -.189, .378, rng.choice(stones))
                stone.face([(-run,-.049,.601),(run,-.049,.601+rise),
                            (run,.049,.601+rise),(-run,.049,.601)],'Cobalt')
                if i == 0 and (j == 0 or (j < 6 and side*turn < 0)):
                    urn(f.child(u, mid, h+.12),flower_rng,'Rose' if j%2 == 0 else 'Lilac')
                if i==n//2 and side*turn>0:
                    f.box(side*(half-.019), mid, h+.357, .042, .244, .14, 'Bronze rain pipe')
                    f.box(side*(half-.044), mid, h+.345, .013, .183, .059, 'Recessed footlight')
                    f.light('Escada footlight', (side*(half-.089), mid, h+.34), 5.4, .163, 'ffba72',
                            (.821*side, mid-.351, h-.046))
        x += n*tread*sin(theta)
        d -= n*tread*cos(theta)
        z -= n*rise
        for side in (-1, 1):
            u = side*(half+.171)
            banks[side].append((d+u*sin(theta), x+u*cos(theta), z))
        if j<len(runs)-1:
            phi = runs[j+1][0]*pi/180
            # Leave a full tread of clearance on the inside of the sharpest turn.
            r = (half+.414)*tan(abs(phi-theta)*.5)+.594
            px, pd = x+r*(sin(theta)+sin(phi)), d-r*(cos(theta)+cos(phi))
            join_flights((x, d, z, theta), (px, pd, phi), rng)
            x, d = px, pd
    return banks


surface('Summer turf', '929337', texture=('3e541e', (.617, .774, .69), .071))
golden = ('c9751e', 'ec962c', 'fad451', 'ffd954')
meadow = ('405720', '537425', '6d8632', '829136', 'a2a147', 'afae53', 'c7b757')
for i, shade in enumerate(golden):
    surface('Sunrose petal %d' % i, shade)
for i, shade in enumerate(meadow):
    surface('Meadow %d' % i, shade)


def stair_edge(stations):
    """Each bank has its own trace, including the inside ends of the turns."""
    samples = sorted(stations)
    distances = [p[0] for p in samples]

    def at(d):
        if d<=distances[0]:
            return samples[0][1:]
        if d>=distances[-1]:
            return samples[-1][1:]
        i = bisect_right(distances, d)
        d0, x0, z0 = samples[i-1]
        d1, x1, z1 = samples[i]
        t = (d-d0)/(d1-d0)
        return x0+(x1-x0)*t, z0+(z1-z0)*t
    return at


def grade(x, d):
    return d-foot[1]-(x-foot[0])*sa/ca


def flowerbed(f, height, rng, kind):
    # Domes of low shrubs and sprays of colour around the path. Keep the
    # upright spires of lavender distinct from the sunroses and white daisies.
    grassy = kind=='Lilac'
    width = height*rng.uniform(.59, .946)
    foliage = rng.choice(('Lime', 'Herbs', 'Herbs'))
    if not grassy:
        leafy_crown(f, (0, 0, .371*height), width*.89, .474*height, rng, foliage, 52)
    else:
        f.lump(0, 0, .213*height, .63*width, .61*width, .343*height, 'Olive leaf 1', rng)
    for i in range(63 if grassy else 49):
        a = i*2.39996
        r = width*rng.uniform(.068, 1.013)
        u, v = cos(a)*r, sin(a)*r
        h = height*rng.uniform(.81, 1.163)-.329*r
        top = (u, v, h)
        f.face([(0, 0, .159*height), (.057, .023, .096), top], foliage+' leaf 1')
        if grassy:
            f.face([(u-.021, v, h-.168), (u+.022, v, h-.163), (1.136*u, 1.088*v, h+.081)],
                   kind+' petal %d' % rng.randint(0, 3))
        elif i%3:
            leaf(f, (.624*u, .624*v, .642*h), .49*r, .079*width, a, .367*h,
                 foliage+' leaf %d' % rng.randrange(1, 5))
            size = rng.uniform(.044, .08)*height
            f.lump(*top, size, size, size*.84, kind+' petal %d' % rng.randint(1, 3), rng, 5, 2)


def garden_side(side, stations, rng):
    trace = stair_edge(stations)

    def ground(x, d):
        curb, z = trace(d)
        distance = abs(x-curb)
        relief = .283*cos(.631*x-.191*d)+.352*sin(.397*d-.126*x)+.074*sin(2.19*x+d)
        outer = .206*grade(x, d)+relief
        inner = z+.262+.043*sin(1.923*d)
        mix = min(1., max(0., (distance-.363)/6.89))
        return min(inner+(outer-inner)*mix*mix*(3-2*mix), -.083-.533*min(0., grade(x, d)))

    # Put a vertex at every corner of the stepped parapet. That way the
    # soil stays inside the stonework even on the tightest inside bends.
    depths = []
    corner = sorted(d for d, x, z in stations)+[16.]
    for a, b in zip(corner, corner[1:]):
        count = ceil((b-a)/.731)
        depths.extend(a+(b-a)*k/count for k in range(count))
    depths.append(corner[-1])

    def bank(i, j):
        d = depths[j]
        curb = trace(d)[0]
        left, right = (-38., curb) if side<0 else (curb, 38.)
        x = left+(right-left)*i/68
        return xyz(x, d, ground(x, d))

    grid_mesh('Farm pasture', 68, len(depths)-1, bank, 'Summer turf')
    grass = Frame('Ground cover • grasses and daisies')
    flowers = Frame('Sedum & catmint • flowering beds')
    colors = ['Meadow %d' % i for i in range(len(meadow))]
    white = ['Blossom petal 2', 'Blossom petal 3', 'Sunrose petal 3']
    for k in range(10137):
        d = rng.uniform(-49., 5.921)
        offset = rng.uniform(.21, 3.621 if k%7==0 else 25.)
        x = trace(d)[0]+side*offset
        if grade(x, d)>-.33:
            continue
        h = rng.uniform(.117, .287)*(.947+.252*sin(x*.781-d*.718))
        sward(grass.child(x, d, ground(x, d)), h, .753, rng, colors, 12, white if not k%8 else None)
    # Follow the contours with groups of one species. Leave some turf
    # between beds to show the fall of the land beside the landings.
    kinds = ('Herbs', 'Lilac', 'Blossom', 'Blossom', 'Sunrose', 'Sunrose', 'Rose', 'Rose')
    for k in range(43):
        d = rng.uniform(-46., -7.667)
        x = trace(d)[0]+side*rng.uniform(.656, 2.739 if k%2 else 17.613)
        kind = rng.choice(kinds)
        scale = rng.uniform(.614, 1.163)
        for j in range(rng.randint(2, 6)):
            a = 2.413*j
            u, v = x+.39*sqrt(j)*cos(a), d+.561*sqrt(j)*sin(a)
            if grade(u, v)>-.651 or side*(u-trace(v)[0])<.49:
                continue
            h = scale*rng.uniform(.641, 1.114)
            f = flowers.child(u, v, ground(u, v)-.039)
            if kind=='Herbs':
                leafy_crown(f, (0, 0, h*.472), h*.712, h*.573, rng, kind, 84)
            else:
                flowerbed(f, h, rng, kind)
    trees = Frame('Twisting trunks')
    for x, d, h in ((8.15, -17.119, 3.482), (7.127, -30.314, 3.086), (10.221, -39.756, 4.869),
                    (14.791, -13.781, 5.922), (17.865, -16.792, 4.883),
                    (15.936, -23.132, 3.273), (19.623, -37.619, 6.149)):
        u, v = side*x, d+(1.21 if side>0 else -3.164)
        if grade(u, v)<-1:
            tree = trees.child(u, v, ground(u, v)-.106)
            if (side < 0 and x == 8.15) or (side > 0 and x == 7.127):
                laranjeira(tree, h, rng)
            else:
                wild_olive(tree, h, rng)

    # Short grasses and sunroses continue alongside the last flight,
    # visible below the turn when the entire slope is in frame.
    verge = Random(1378+side)
    for j in range(1350):
        d = verge.uniform(-58.72, -49.)
        x = trace(d)[0]+side*verge.uniform(.269, 17.6)
        h = verge.uniform(.113, .296)
        sward(grass.child(x, d, ground(x, d)), h, .74, verge, colors, 12,
              white if j%6==0 else None)
    for j in range(23):
        d = verge.uniform(-56.4, -46.32)
        x = trace(d)[0]+side*verge.uniform(.816, 12.8)
        flowerbed(grass.child(x, d, ground(x, d)-.066), verge.uniform(.37, .698),
                  verge, verge.choice(('Sunrose', 'Blossom', 'Lilac')))


def gardens():
    for side, stations in stairway().items():
        garden_side(side, stations, Random(793+side))


surface('Douro olives', '7e7f36', texture=('384e25', (3.7, 3., 2.), .054))
surface('Douro oaks', '506338', texture=('263b2c', (3.7, 3., 2.), .054))
surface('Douro lanes', 'ebcaa1', texture=('b18658', (2.91, 4., 3.), .019))
surface('Douro walls', 'fae4c6', texture=('d6b997', (2.479, 3.512, 4.), .028))
surface('Douro clay', 'd47647', texture=('83392e', (7., 4., 3.), .025))
surface('Douro windows', 'ffbb63', glow=.82)
surface('Douro shutters', '4e4532')
surface('Douro ochre', 'e6af50', texture=('c18643', (2., 4., 3.), .018))
surface('Douro rose', 'cd7852', texture=('b0583d', (4., 2., 3.), .018))
surface('Douro limewash', 'fffce5', texture=('e1d3b5', (6., 7., 4.), .019))
surface('Schist retaining walls', 'be9d6b', texture=('886640', (5., 4., 6.), .021))
surface('Touriga vines', '526b22', texture=('25441b', (4., 4., 2.), .034))
surface('Bridge masonry', 'b39c7a', texture=('8a7058', (5., 3., 7.), .027))
surface('Verdigris steel', '294749', .43, .29)
surface('Iron flanges', '557577', .388, .334)
surface('Bridge lights', 'ffc36d', .35, glow=2.4)
surface('Gilded cross', 'f8c768', .31, .52)
surface('Belfry dome', '65746b', .492, .26)
for i, (shade, light) in enumerate((
        ('63552a', 'ab953e'), ('6b591f', 'cbbd5a'), ('847045', 'c6a15d'),
        ('354e27', '729032'), ('5e7524', 'a6a043'), ('b48c49', 'c9a259'))):
    surface('Vine terrace %d' % i, light, texture=(shade, (.623, .458, 1.89), .05))
haze(['Douro olives', 'Douro oaks', 'Douro lanes', 'Douro walls', 'Douro clay', 'Douro ochre',
      'Douro windows', 'Douro shutters', 'Douro rose', 'Douro limewash', 'Touriga vines',
      'Schist retaining walls']+['Vine terrace %d' % i for i in range(6)], 19., 127., .369)
haze(['Verdigris steel', 'Iron flanges', 'Bridge lights', 'Bridge masonry', 'Gilded cross',
      'Belfry dome'], 27., 119., .321)


def quinta(f, width, rng, tone='Douro walls', rise=.587):
    w, d, h = width, .681*width, rise*width
    # Sink the downhill corners into the steep, terraced parcels.
    f.box(0, 0, .027*h, w, d, 1.946*h, tone)
    roof = [(-.567*w, -.576*d, h), (.567*w, -.576*d, h),
            (.567*w, .576*d, h), (-.567*w, .576*d, h),
            (-.216*w, 0, h+.218*w), (.216*w, 0, h+.218*w)]
    f.shape(roof, [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)], 'Douro clay')
    f.box(w*.148, 0, h+w*.223, w*.109, w*.108, w*.256, tone)
    for k in range(3):
        for i in range(2):
            lit = rng.random()<.413
            f.box((k-1)*w*.33, -d/2, (.3+.462*i)*h, .116*w, .053, .269*h,
                  'Douro windows' if lit else 'Douro shutters')
    for side in (-1, 1):
        for j in range(2):
            f.box(side*w*.501, (.317*j-.158)*w, h*.686, .042, .123*w, .29*h, 'Douro shutters')


level = -5.14
bridge_x, bridge_d, bridge_angle = -11.64, 63.42, 39.4
bridge_c, bridge_s = cos(bridge_angle*pi/180.), sin(bridge_angle*pi/180.)


def channel(d):
    center = -11.422+8.437*cos((d-52)*.16)+2.134*cos((d-68)*.09)
    half = max(2.436, 8.838-.111*(d-45)-.157*max(0., d-79.))
    return center, half


def relief(x, d):
    axis, width = channel(d)
    offset = abs(x-axis)-width+max(0., d-91.)+max(0., 39.-d)
    hills = .876*sin(.276*x-.197*d)+1.229*cos(.133*d+.234*x)+.376*sin(.583*x+.294*d)
    far = 1.713+.919*cos(.184*x-.128*d)+.627*sin(.334*x+.082*d)+.44*sin(.583*x+.019*d)
    crest = max(.65, far, 5.18-.094*max(0., d-39)+hills)
    fall = .387+.092*sin(.467*d+.145*x)+.073*cos(.271*x+.071*d)
    riverbank = level-.162+min(crest, fall*max(-1., offset))-.387*max(0., d-102.)
    u = abs((x-bridge_x)*bridge_c+(d-bridge_d)*bridge_s)
    v = abs((d-bridge_d)*bridge_c-(x-bridge_x)*bridge_s)
    # Carry the upper road onto both hillsides. Its supporting walls disappear
    # into the same grade as the surrounding vineyards.
    if 4.89<u<16.2 and v<5.:
        bank = level+2.964-.911*max(0., v-.49)-.89*max(0., 8.942-u)-.772*max(0., u-10.654)
        riverbank = max(riverbank, bank)
    blend = max(0., min(1., (d-10.)/22.))
    return -.116+(riverbank+.116)*blend*blend*(3.-2*blend)


def vine_patch(side, offset, d, lift=0.):
    axis, width = channel(d)
    # Only the inner edge follows the tight bends of the river. Further
    # uphill long, gentle curves cross the terraces.
    if offset<0:
        x = axis+side*width*(1+offset/10.)
    else:
        x = axis*(1.-.011*offset)+side*(offset+width)
    return x, d, relief(x, d)+lift


def rabelo():
    """A little wine carrier on the Douro below the bridge."""
    boat = Frame('Rabelo • pipas e vela', -8.961, 55.31, level, 23.)
    hull, rail = 'Verdigris steel', 'Douro ochre'
    # Flat-bottomed hull, high bow at one end, steering sweep at the other.
    stations = [(-1.271, .022, .402), (-.977, .218, .251), (-.568, .312, .175),
                (.327, .326, .164), (.813, .286, .229), (1.161, .118, .364)]
    for (a, w, h), (b, W, H) in zip(stations, stations[1:]):
        for side in (-1, 1):
            c, d = side*w, side*W
            face = [(a, c*.67, -.113), (b, d*.67, -.113), (b, d, H), (a, c, h)]
            boat.face(face if side<0 else face[::-1], hull)
            boat.tube((a, c, h), (b, d, H), .021, rail, n=5)
        boat.face([(a, -w, h), (b, -W, H), (b, W, H), (a, w, h)], 'Douro clay')
    for x, w, h in (stations[0], stations[-1]):
        end = [(x, -w, h), (x, w, h), (x, w*.67, -.113), (x, -w*.67, -.113)]
        boat.face(end if x<0 else end[::-1], hull)
    for i in range(4):
        x = -.519+i*.293
        boat.tube((x, -.204, .302), (x, .204, .302), .141, 'Douro ochre', n=8)
        for v in (-.138, .138):
            boat.tube((x, v-.018, .302), (x, v+.018, .302), .148, 'Iron flanges', n=8)
    for v in (-.179, .179):
        boat.tube((.733, v, .196), (.733, v, .581), .029, hull, n=5)
    boat.box(.733, 0, .579, .347, .458, .043, rail)
    boat.tube((.597, 0, .683), (1.731, 0, .018), .034, hull, .072, 5)
    boat.tube((-.176, 0, .194), (-.176, 0, 1.942), .037, hull, .016, 5)
    boat.tube((-.921, 0, 1.659), (.526, 0, 1.823), .024, hull, n=5)
    boat.face([(-.176, 0, 1.913), (.309, 0, 1.97), (-.176, 0, 1.815)], 'Douro rose')
    # Give the canvas belly in both directions, with the foot above the casks.
    def cloth(i, j):
        u, t = i/6., j/4.
        return (-.986+1.537*u+.076*t, -.057-.237*sin(pi*u)*sin(pi*t),
                .613+1.041*t+.153*u-.059*sin(pi*u))
    for i in range(6):
        for j in range(4):
            boat.face([cloth(i, j), cloth(i+1, j), cloth(i+1, j+1), cloth(i, j+1)],
                      'Douro limewash' if i not in (0, 5) else 'Douro walls')


def iron_bridge():
    """Two decks and a single open iron arch rising between granite abutments."""
    bridge = Frame('Ponte • ironwork', bridge_x, bridge_d, level, bridge_angle)
    stone = 'Bridge masonry'
    beam, flange = 'Verdigris steel', 'Iron flanges'
    radius, deck, lower = 4.463, 2.933, .698
    for side in (-1, 1):
        pier = bridge.child(side*4.83, name='Ponte • granite piers')
        for z, w, depth, h in ((-.198, .932, 1.362, 1.422), (.51, 1.032, 1.416, .157),
                               (1.664, .667, 1.226, 2.21), (2.777, .855, 1.313, .153)):
            pier.box(0, 0, z, w, depth, h, stone)
        for n in range(2):
            x = side*(n+1)*1.351
            pier.box(x, 0, 1.39, .332, 1.08, 2.797, stone)
            pier.box(x, 0, 2.719, .496, 1.19, .213, stone)
        pier.box(3.706*side, 0, 1.994, 1.773, 1.097, 1.685, stone)
        pier.box(1.997*side, 0, 2.738, 4.453, 1.212, .256, stone)
    bridge.box(0, 0, deck, 18.937, 1.112, .144, beam)
    bridge.box(0, 0, lower, radius*2.14, .867, .092, beam)
    for side in (-1, 1):
        frame = bridge.child(d=.448*side)
        frame.box(0, 0, deck-.138, radius*2.179, .094, .134, flange)
        frame.box(0, .101*side, deck+.246, 18.86, .047, .041, flange)
        frame.box(0, 0, lower+.161, radius*2.14, .036, .036, flange)
        for i in range(57):
            x = (i-28)*.335
            frame.box(x, .101*side, deck+.156, .037, .038, .177, beam)
            if abs(x)<radius:
                frame.box(x, 0, lower+.103, .031, .036, .148, beam)
            if not i%7:
                frame.box(x, .103*side, deck+.316, .034, .034, .533, beam)
                frame.box(x, .103*side, deck+.611, .091, .078, .112, 'Bridge lights')
        for j in range(21):
            t = j/10.-1.
            x = radius*t
            upper, underside = 2.755-2.354*t*t, 2.428-2.352*t*t
            if j:
                frame.beam((px, 0, pz), (x, 0, upper), .087, .114, beam)
                frame.beam((px, 0, pb), (x, 0, underside), .082, .11, beam)
                frame.beam((px, 0, pz), (x, 0, underside), .05, .057, flange)
                frame.beam((px, 0, pb), (x, 0, upper), .048, .048, flange)
            frame.box(x, 0, (deck+upper-.169)/2, .061, .072, max(.055, deck-upper-.153), beam)
            if side==1:
                bridge.box(x, 0, upper-.074, .058, .964, .116, beam)
            px, pz, pb = x, upper, underside


def chapel():
    """A whitewashed pilgrimage church with ochre mouldings and an open belfry."""
    church = Frame('Ermida • tiled nave', 10.864, 59.837, -1.857, 22.)
    white, gold, roof = 'Douro limewash', 'Douro ochre', 'Douro clay'
    church.box(0, .097, -.494, 3.946, 3.841, 1.052, 'Bridge masonry')
    church.box(0, .1, -.009, 4.11, 3.914, .118, white)
    church.box(-.466, 0, 1.048, 2.338, 3.027, 2.076, white)
    gable = church.child(-.466, -1.521)
    gable.prism([(-1.169, 2.057), (1.169, 2.057), (0, 2.787)], 0, 3.041, white)
    for s in (-1, 1):
        panel = [(0, -.028, 2.799), (s*1.299, -.028, 2.07),
                 (s*1.299, 3.164, 2.07), (0, 3.164, 2.799)]
        gable.face(panel if s>0 else panel[::-1], roof)
        gable.box(s*1.209, 1.481, 2.038, .227, 3.12, .129, gold)
        gable.box(s*1.037, -.032, 1.12, .198, .159, 2.124, gold)
        gable.box(s*.726, -.036, 1.197, .201, .098, .612, 'Douro windows')
        for k in range(3):
            gable.box(1.164*s, k*.942+.571, 1.357, .081, .291, .647, 'Douro windows')
    gable.box(0, -.049, 2.037, 2.546, .192, .152, gold)
    cap = [(-1.227, 2.061), (-1.131, 2.487), (-.751, 2.447),
           (-.476, 2.706), (0, 2.984), (.476, 2.706), (.751, 2.447), (1.131, 2.487), (1.227, 2.061)]
    gable.prism(cap[::-1], -.127, .214, white)
    for p, q in zip(cap, cap[1:]):
        gable.beam((p[0], -.139, p[1]), (q[0], -.139, q[1]), .084, .129, gold)
    gable.box(0, -.055, .589, .712, .146, 1.122, gold)
    gable.box(0, -.121, .573, .514, .073, 1.043, 'Douro shutters')
    gable.tube((0, -.204, 1.611), (0, .042, 1.611), .247, gold, n=10)
    gable.tube((0, -.227, 1.611), (0, -.199, 1.611), .161, 'Douro windows', n=10)
    tower = church.child(1.152, -.947, name='Ermida • bells and lantern')
    tower.box(0, 0, 1.321, 1.087, 1.064, 2.643, white)
    for sign in (-1, 1):
        for j in (-1, 1):
            tower.box(.467*sign, .464*j, 1.321, .167, .177, 2.634, gold)
            tower.box(.458*sign, .447*j, 3.08, .239, .241, .969, white)
            tower.lump(.54*sign, .535*j, 3.843, .068, .068, .185, gold, n=6, bands=2)
    for height in (2.615, 3.561):
        tower.box(0, 0, height, 1.277, 1.241, .183, gold)
        tower.box(0, 0, height+.096, 1.34, 1.303, .087, white)
    tower.tube((0, 0, 2.791), (0, 0, 3.342), .291, 'Gilded cross', .103, 9)
    tower.box(0, 0, 3.372, .131, .131, .327, 'Douro shutters')
    for z, height, r, tip in ((3.69, .213, .657, .603), (3.903, .161, .603, .421),
                               (4.064, .222, .421, .211), (4.286, .163, .211, .081)):
        tower.tube((0, 0, z), (0, 0, z+height), r, 'Belfry dome', tip, 8)
    for f, z in ((tower, 4.419), (gable, 2.94)):
        f.box(0, 0, z+.207, .069, .073, .502, 'Gilded cross')
        f.box(0, 0, z+.269, .308, .068, .063, 'Gilded cross')


def vine_contours(crops, corners):
    """Trace stone bench walls directly across the valley triangles. Each
    higher row of vines wraps around the hillside at a constant elevation.
    """
    for tri in ((corners[0], corners[1], corners[2]), (corners[0], corners[2], corners[3])):
        bottom, top = min(p[2] for p in tri), max(p[2] for p in tri)
        dz = .376
        for n in range(max(1, ceil((bottom-level)/dz)), ceil((top-level)/dz)):
            z = level+n*dz
            line = []
            for a, b in zip(tri, tri[1:]+tri[:1]):
                if (a[2]<=z)==(b[2]<=z):
                    continue
                t = (z-a[2])/(b[2]-a[2])
                line.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t))
            if len(line)==2:
                p, q = line
                for lo, hi, mat in ((-.062, .084, 'Schist retaining walls'), (.084, .206, 'Touriga vines')):
                    crops.face([(*p, z+lo), (*q, z+lo), (*q, z+hi), (*p, z+hi)], mat)


def riverside(side, rng):
    u = (-10., 0., 4., 9., 15., 24., 36., 47., 61., 75.)
    # The valley starts beneath the back of the square. Bringing it forward
    # to the eye would expose the underside above the descending flowerbeds.
    v = (10., 16., 27., 39., 52., 67., 76., 85., 94., 104., 123., 141.)
    crops = Frame('Hayfield • vine terraces')
    trees = Frame('Crown clusters • distant groves')
    for i, (u0, u1) in enumerate(zip(u, u[1:])):
        for j, (d0, d1) in enumerate(zip(v, v[1:])):
            def patch(a, b):
                t = a/15. if side>0 else 1.-a/15.
                return xyz(*vine_patch(side, u0+(u1-u0)*t, d0+(d1-d0)*b/18.))
            tone = rng.choice((1, 1, 2, 3, 4, 5))
            grid_mesh('Farm parcels', 15, 18, patch, 'Vine terrace %d' % tone)
            if i<1 or d0<23 or d0>109 or u0>42:
                continue
            # The darker lines run parallel to the river, with an occasional
            # farm track and trees breaking between them.
            def stripe(a, b, mat):
                for k in range(18):
                    near = d0+(d1-d0)*k/18
                    far = d0+(d1-d0)*(k+1)/18
                    face = [vine_patch(side, a, near, .066), vine_patch(side, b, near, .063),
                            vine_patch(side, b, far, .064), vine_patch(side, a, far, .066)]
                    crops.face(face if side>0 else face[::-1], mat)
            contour = (i+2*j)%4!=3 and d0>=39 and u0<=36.
            if contour:
                rows = [[vine_patch(side, u0+(u1-u0)*k/15., d0+(d1-d0)*t/18.)
                         for k in range(16)] for t in range(19)]
                for near, far in zip(rows, rows[1:]):
                    for k in range(15):
                        vine_contours(crops, (near[k], near[k+1], far[k+1], far[k]))
            if not contour and rng.random()<.72:
                count = max(2, round((u1-u0)*rng.uniform(1.11, 1.369)))
                for k in range(count):
                    a = u0+(u1-u0)*(k+.243)/count
                    stripe(a, a+.134, 'Douro olives')
            if not (i+j)%3:
                stripe(u0, u0+.286, 'Douro lanes')
            if not i%3 or rng.random()>.576:
                for k in range(24):
                    d = d0+(d1-d0)*rng.random()
                    p = vine_patch(side, u0+rng.uniform(.27, 1.23), d)
                    tree = trees.child(*p)
                    h = rng.uniform(.353, .926)
                    for n in range(5):
                        x = rng.uniform(-.331, .316)*h
                        tree.lump(x, .141*(2-n), h*.433, .364*h, .355*h, h*rng.uniform(.376, .584),
                                  rng.choice(('Douro olives', 'Douro oaks')), rng, 6, 3)


def river_light():
    # Reflect the muted blue of the sky under peach evening light.
    tree = material('Fjord').node_tree
    a, b = tree.nodes['Color Ramp'].color_ramp.elements
    a.color, b.color = color('245a75'), color('6896ab')
    tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .126
    tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .327
    tree.nodes['Bump'].inputs['Distance'].default_value = .011
    haze(['Fjord'], 27., 117., .178)
    ridges = {
        'dawn': ('fbcbbb', 'd89dab', 'bd919a', 'a47b82', '8e7576', '70685f'),
        'day': ('c4e1f7', 'a8c9dc', '8aaaca', '81a3bc', '6b957f', '627a65'),
        'evening': ('faccb8', 'e2aab0', 'bd9aa7', 'a78b98', '97818a', '857272'),
        'dusk': ('ec9688', 'b57491', '8c6a87', '6b5577', '514568', '43375c'),
        'night': ('7278a8', '515990', '414d79', '314570', '263756', '1a2742'),
    }
    for i in range(5):
        stops = material('Range %d' % i).node_tree.nodes['Color Ramp'].color_ramp.elements
        for frame, phase in moments:
            for j, stop in enumerate(stops):
                key(stop, 'color', color(ridges[phase][i+j]), frame)


def douro():
    rng = Random(7115)
    river_light()

    def ripple(i, j):
        d = 23.+.223*j
        axis, width = channel(d)
        x = axis+(i/48.-1.)*(width+2.729)
        h = .012*cos(1.929*d+1.292*x)+.009*sin(1.13*x-3.146*d+.76*cos(.481*d))
        return xyz(x, d, level+h)

    grid_mesh('Douro', 96, 353, ripple, 'Fjord')
    riverside(-1, rng)
    riverside(1, rng)
    villas = Frame('Quintas')
    for x, d, w, turn in ((-23.845, 54., 1.846, -4.), (-26.1, 82.23, 1.628, 24.),
                          (-7.84, 74.18, 1.382, 29.), (6.171, 63.816, 1.967, -36.),
                          (11.189, 85.96, 2.148, 11.), (19.431, 58.47, 2.128, -16.),
                          (25.723, 79.85, 1.989, 38.), (-33.11, 66.88, 2.98, 31.)):
        for j in range(2):
            u, v = x+w*j*1.08, d+.372*j
            quinta(villas.child(u, v, relief(u, v), turn-21*j), w*(1.-.328*j), rng)
        for j in range(4):
            u, v = x+w*rng.uniform(-1.122, 1.536), d+w*rng.uniform(.525, 1.033)
            tree = villas.child(u, v, relief(u, v))
            h = w*rng.uniform(.693, 1.369)
            tree.lump(0, 0, h*.431, h*.107, h*.114, h*.521, 'Douro oaks', rng, 6, 5)
    iron_bridge()
    rabelo()
    chapel()
    village = Frame('Encosta • hillside village')
    for x, d, w, turn in (
            (7.343, 59.478, 2.439, 24.), (5.384, 58.863, 1.349, 18.),
            (8.934, 56.703, 1.826, 14.), (11.072, 56.644, 1.936, 17.),
            (13.021, 57.283, 1.612, 26.), (14.541, 57.803, 1.354, 33.),
            (14.674, 61.38, 2.195, -21.), (16.945, 61.101, 1.694, 22.),
            (13.48, 64.211, 2.356, -8.), (10.92, 64.417, 1.529, 18.),
            (11.49, 69.311, 1.723, 17.), (9.863, 69.724, 1.154, -7.),
            (13.31, 69.147, 1.581, 17.), (16.041, 72.017, 1.583, 21.),
            (-12.437, 85.44, 1.556, -19.), (-14.068, 85.789, 1.382, 14.),
            (-15.688, 86.144, 1.592, -10.), (-17.348, 86.09, 1.429, -17.),
            (-12.751, 88.481, 1.334, 14.), (-10.981, 88.171, 1.528, 3.),
            (-14.517, 88.972, 1.662, -21.), (-18.279, 89.612, 1.175, 24.),
            (-18.456, 54.337, 1.794, 22.), (-16.34, 55.436, 1.983, 21.),
            (-14.886, 53.763, 1.464, 29.), (-17.287, 52.695, 1.523, 12.)):
        tone = rng.choice(('Douro limewash', 'Douro walls', 'Douro limewash', 'Douro ochre', 'Douro rose'))
        quinta(village.child(x, d, relief(x, d), turn), w, rng, tone, rng.uniform(.464, .69))
    for x, d in ((-10.129, 87.834), (-15.634, 88.616), (-16.167, 88.517), (-18.815, 87.156),
                 (-20.381, 55.197), (8.557, 62.718), (9.149, 62.824), (13.935, 59.024),
                 (14.573, 59.172), (17.799, 61.218), (8.621, 69.414), (17.931, 71.612)):
        h = rng.uniform(1.59, 2.713)
        village.lump(x, d, relief(x, d)+h*.427, h*.104, h*.109, h*.562, 'Douro oaks', rng, 6, 5)


douro()
gardens()
square()
azulejos()
finish()
