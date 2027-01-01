"""A farm in the Val d'Orcia, with a shaded loggia and a terraced olive grove."""
from random import Random
from hillside import color, key, moments
from country_homes import (Frame, arch_stones, bough, camera, chimney,
                           cypress, finish, haze, hip_roof, lane,
                           laying_course, leaf, leafy_crown, pantiles,
                           sward, terrace, wall, window)

camera(176., 14.18, 3.37, .344)
turn = 26.8
center = 1.08, .31
house = Frame('Casa colonica', *center, .587, turn)
width, length = 10.834, 8.32
floor, eaves = 3.553, 6.764
bay, spring, radius = 3.422, 1.683, 1.431
limestone = ['Pietra %d' % i for i in range(8)]
for i, (a, b) in enumerate((
    ('dca872', 'ae7846'), ('edc68d', 'b78359'), ('d59157', '9e6a3f'),
    ('eabe8c', 'b98350'), ('dfaa76', '9c6546'), ('dca46f', 'a77247'),
    ('e6b374', 'ab7850'), ('f0c494', 'bb885c'),
)):
    surface(limestone[i], a, .71, texture=(b, (9., 9., 13.), .024))
surface('Pozzolana', 'ba966a', .78, texture=('926e4c', (9., 8., 8.), .02))
surface('Tumbled stone', 'e2bf93', texture=('ba8b64', (4., 6., 9.), .018))
surface('Honey travertine', 'efce9e', texture=('c59564', (4., 5., 7.), .014))
surface('Rosato', 'cc8765', texture=('9e5c39', (5., 6., 9.), .018))
surface('Umbrian cotto', 'c96945', texture=('944729', (9., 9., 6.), .007))
surface('Stone flag', 'ecd3a8', texture=('b08155', (7., 9., 7.), .018))
surface('Umber joinery', '845533', texture=('472b19', (12., 11., 2.), .012))
surface('Rush seat', 'd5a46f', texture=('97603a', (16., 13., 3.), .008))
surface('Canvas', 'ffedd1', texture=('cdad81', (6., 5., 8.), .012))
surface('Florentine red', 'af5234', texture=('883e29', (7., 9., 8.), .015))
surface('Green bottle', '425531', .18, .21)
surface('Tuscan urn', 'cb7346', texture=('994322', (6., 7., 9.), .016))
surface('Iris blue', '545680', texture=('2e315f', (4., 8., 8.), .006))
surface('Ginestra', 'ffc122', .71)
surface('Saffron', 'f28e0d', .76)
surface('Girasole', '5f3119', .84, texture=('281b16', (36., 33., 40.), .004))
for i, tone in enumerate(('653b85','9055aa','ab79ce','c593e3','dbb7f0')):
    surface('Glicine %d' % i, tone, .71)
carved = ('Honey travertine', 'Tumbled stone', 'Dry lime', 'Tumbled stone')


def valley_air():
    # A warm haze between the open fields and the Apennines. Preserve the
    # geometry, sky and sun path of the shared lighting rig.
    ridges = {
        'dawn': ('f8c69f', 'daa5a7', 'c89997', 'ac8485', '8b7673', '68625b'),
        'day': ('d5eafb', 'c0d5ed', 'a4bed8', '90abbe', '7d948c', '64785d'),
        'evening': ('fbd0b3', 'd9adad', 'c4a3a6', 'aa9299', '9c8886', '877468'),
        'dusk': ('e68d8a', 'b57990', '886683', '705675', '554465', '403856'),
        'night': ('7c79a1', '535a8c', '414d79', '314570', '263756', '1a2742'),
    }
    for i in range(5):
        stops = material('Range %d' % i).node_tree.nodes['Color Ramp'].color_ramp.elements
        for frame, phase in moments:
            for j, stop in enumerate(stops):
                key(stop, 'color', color(ridges[phase][i+j]), frame)


def fieldstone(f, w, h, windows, rng, shell=False):
    """Break the courses at real window recesses. Vary both the cut of the
    corners and the setback to leave uneven mortar joints in grazing light.
    """
    wall(f, w, h, windows, 'Pozzolana')
    face = f.child(name='Weathered calcare')
    cuts = sorted({0., h, *(sill for _, sill, _, _ in windows),
                   *(sill+height for _, sill, _, height in windows)})
    for base, end in zip(cuts, cuts[1:]):
        count = max(1, round((end-base)/(.27 if shell else .229)))
        gaps = sorted((x-a/2, x+a/2) for x, z, a, b in windows if z<=base and z+b>=end)
        bottom = base
        for row in range(count):
            top = end if row==count-1 else base+(end-base)*(row+rng.uniform(.896, 1.104))/count
            left = -w/2
            for right, resume in gaps + [(w/2, w/2)]:
                if right-left < .038:
                    left = resume
                    continue
                n = max(1, round((right-left)/rng.uniform(.313, .452)))
                unit = (right-left)/n
                start = left
                for i in range(n):
                    stop = right if i==n-1 else left+unit*(i+rng.uniform(.81, 1.19))
                    x0, x1, z0, z1 = start+.008, stop-.008, bottom+.008, top-.008
                    thickness = rng.uniform(.016, .041)
                    if shell:
                        face.box((x0+x1)/2, -.009, (z0+z1)/2, x1-x0, thickness, z1-z0,
                                 rng.choice(limestone))
                    else:
                        a, b, c, d = [rng.uniform(.016, .066) for _ in range(4)]
                        outline = [(x0+a, z0), (x1-b, z0), (x1, z0+b), (x1, z1-c),
                                   (x1-c, z1), (x0+d, z1), (x0, z1-d), (x0, z0+a)]
                        face.prism(outline, -thickness, thickness+.003, rng.choice(limestone))
                    start = stop
                left = resume
            bottom = top


def opening(f, h):
    # The spandrels to either side span all the way back to the ceiling.
    for j in range(20):
        t0, t1 = pi*(1-j/20), pi*(1-(j+1)/20)
        a, b = radius*cos(t0), radius*cos(t1)
        f.prism([(a, spring+radius*sin(t0)), (b, spring+radius*sin(t1)), (b, h), (a, h)],
                0, .569, 'Pietra 1')
    arch_stones(f.child(z=spring), radius, .264, .672, carved, 17, -.066)
    for s in (-1, 1):
        f.box(s*(radius+bay/2)/2, .263, (h+spring)/2, bay/2-radius, .526, h-spring, 'Pietra 5')


def column(f, rng):
    f.box(0, .271, .127, .663, .698, .254, 'Tumbled stone')
    f.box(0, .271, .269, .602, .649, .076, 'Honey travertine')
    for i in range(5):
        f.box(0, .259, .429+.245*i, rng.uniform(.535, .562), .571, .24,
              rng.choice(carved))
    f.box(0, .271, 1.566, .61, .644, .127, 'Tumbled stone')
    f.box(0, .271, 1.667, .723, .727, .105, 'Honey travertine')


def tea_table(f, w, length, setting=True):
    f.box(0, 0, .784, w, length, .084, 'Summer oak')
    f.box(0, 0, .717, w-.108, length-.127, .098, 'Umber joinery')
    for i in (-1, 1):
        for j in (-1, 1):
            x, d = i*(w/2-.084), j*(length/2-.086)
            f.box(x, d, .383, .067, .067, .746, 'Summer oak')
    if not setting:
        return
    for i in (-1, 1):
        x = i*w*.32
        f.tube((x, -.025, .826), (x, -.025, .854), .117, 'Carrara', .147, 12)
        f.tube((x, .184, .826), (x, .184, .97), .047, 'Canvas', n=9)
    f.tube((-.069, .034, .824), (-.069, .034, 1.047), .071, 'Green bottle')
    f.tube((-.069, .034, 1.047), (-.069, .034, 1.114), .071, 'Green bottle', .027)
    f.tube((-.069, .034, 1.114), (-.069, .034, 1.233), .027, 'Green bottle')


def chair(f, cushion=False):
    w = .628 if cushion else .495
    f.box(0, 0, .454, w, .482, .079, 'Rush seat')
    for s in (-1, 1):
        for t in (-1, 1):
            f.tube((s*w*.468, .216*t, 0), (s*w*.428, .188*t, .441), .032, 'Umber joinery', .038)
        f.tube((s*w*.43, .187, .411), (s*w*.49, .306, .992), .035, 'Summer oak')
    for z in (.694, .917):
        f.box(0, .21+(z-.454)*.18, z, w, .047, .11, 'Summer oak')
    if cushion:
        f.box(0, 0, .557, w, .48, .134, 'Canvas')
        f.lump(0, .123, .795, .336, .165, .269, 'Rosato', n=9, bands=5)


def lamp_shade(f):
    f.tube((0, 0, 0), (0, 0, -.915), .016, 'Wrought iron')
    f.tube((0, 0, -.886), (0, 0, -1.056), .123, 'Weathered copper', .214)
    f.lump(0, 0, -1.057, .192, .192, .197, 'Lamplight', n=12, bands=6)
    f.light('Handblown glass', (0, 0, -1.282), 17., .292, 'ffb664')


def urn(f, h, rng, plant=True):
    a = f.child()
    profile = ((0., .264), (.104, .283), (.55, .422), (.708, .411),
               (.833, .304), (.939, .314), (1., .372))
    for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
        a.tube((0, 0, z0*h), (0, 0, z1*h), r0*h, 'Tuscan urn', r1*h, 14)
    a.tube((0, 0, .961*h), (0, 0, 1.028*h), .376*h, 'Flowerpot rim', n=14)
    a.tube((0, 0, 1.021*h), (0, 0, 1.033*h), .326*h, 'Potting soil', n=12)
    if plant:
        a.tube((0, 0, h), (0, 0, 1.454*h), .031, 'Aged limb')
        leaves = a.child(name='Sedum & catmint • olive pots')
        leafy_crown(leaves, (0, 0, 1.659*h), .413*h, .604*h, rng, 'Olive', 105)


def loggia(f, rng):
    # Below the arches the rear wall is set back by nearly a room's depth.
    depth = 2.447
    f.box(0, 1.254, floor-.125, width, 2.509, .246, 'Summer oak')
    for j in range(8):
        f.box((j-3.5)*1.38, 1.246, floor-.256, .137, 2.483, .149, 'Walnut')
    f.box(0, depth*.5, -.021, width, depth, .056, 'Umbrian cotto')
    tiles = f.child(name='Glazed floor of the loggia')
    for i in range(27):
        for j in range(6):
            tiles.box((i-13)*.4, .202+.405*j, .016, .388, .391, .018,
                      rng.choice(('Rosato', 'Umbrian cotto', 'Soft clay')))
    for i in range(3):
        opening(f.child((i-1)*bay), floor-.029)
    for i in range(4):
        column(f.child((i-1.5)*bay), rng)
    wallset = f.child(d=depth)
    apertures = [(-bay, .012, 1.723, 2.551), (0, .942, 1.197, 1.349),
                 (bay+.367, .884, 1.033, 1.442)]
    fieldstone(wallset, width, floor, apertures, rng, True)
    for n, rect in enumerate(apertures):
        window(wallset, rect, (0, 2, 1)[n], 'Umber joinery', 'Honey travertine',
               'Sage' if not n else None, (3, 4) if not n else (2, 3), sill=n!=0)
    # Side arch returns leave the shaded seats and doors visible around a pier.
    for side in (-1, 1):
        flank = f.child(side*width/2, depth/2, turn=side*90)
        fieldstone(flank, depth, floor, [], rng, True)
    room = f.child(z=.025)
    chair(room.child(-.542, 1.771, turn=-14), True)
    chair(room.child(.463, 1.734, turn=17), True)
    low = room.child(.082, 1.113)
    low.box(0, 0, .411, 1.124, .478, .071, 'Summer oak')
    for j in (-1, 1):
        low.box(j*.453, 0, .211, .084, .394, .427, 'Umber joinery')
    low.tube((.221, 0, .451), (.221, 0, .527), .139, 'Iris blue', .174, 10)
    tea_table(room.child(bay, 1.407), 1.361, .763)
    chair(room.child(bay-.926, 1.588, turn=82))
    chair(room.child(bay+.932, 1.431, turn=-77))
    lamp_shade(f.child(bay, 1.448, floor-.205))
    for i, x in enumerate((-bay, .0, bay)):
        f.light('The warm arcade', (x, 1.11, 2.734), (36., 25., 19.)[i], .736,
                'ffac60', (x, 2.183, .4))
    for x, d, r, plant in ((-5.41, -.622, .819, True), (-4.933, -.348, .53, False),
                           (4.944, -.471, .743, True), (5.394, -.383, .581, False)):
        urn(f.child(x, d), r, rng, plant)


def lean_to(rng):
    # An old olive press adjoining the house, with an independent shed roof.
    w, d = 2.929, 5.083
    x, y = -(width+w)/2, 1.043
    wing = house.child(x, y)
    wing.box(0, 0, .007, w, d, .021, 'Rosato')
    for side in (-1, 1):
        face = wing.child(0, side*d/2, 0, 0 if side<0 else 180)
        dims = (0., .023, 1.372, 2.395)
        fieldstone(face, w, 2.95, [dims], rng, side>0)
        window(face, dims, 1 if side<0 else 4, 'Umber joinery', 'Honey travertine', 'Sage',
               bars=(2, 4), sill=False)
        higher = -side*w/2
        face.prism([(-w/2, 2.949), (w/2, 2.949), (higher, 4.034)], 0, .194, 'Pietra 6')
    flank = wing.child(-w/2, turn=-90)
    dims = (.203, .714, 1.414, 1.752)
    fieldstone(flank, d, 2.966, [dims], rng)
    window(flank, dims, 2, 'Umber joinery', 'Honey travertine', 'Sage')
    edge = wing.child(-w/2-.224, 0, 2.867, -90)
    pantiles(edge, d+.583, w+.244, 1.107, rng, hip=False)
    for side in (-1, 1):
        end = edge.child(side*(d/2+.237), turn=90)
        end.beam((-.032, 0, -.019), (w+.273, 0, 1.078), .116, .134, 'Umber joinery')


def tendrils(f, points, rng, sag, bush):
    vines = f.child(name='Sedum & catmint • pergola vines')
    vines.line(points, .028, 'Branch', 5)
    for i, (x, d, z) in enumerate(points):
        for j in range(12):
            a = rng.uniform(0, 2*pi)
            p = (x+rng.uniform(-bush, bush), d+rng.uniform(-bush, bush),
                 z+rng.uniform(-sag*.5, sag*.21))
            leaf(vines, p, rng.uniform(.104, .247), rng.uniform(.057, .116), a, rng.uniform(-.172, .13),
                 'Vine leaf %d' % rng.randrange(5))
        if not i%7:
            height = rng.uniform(.196, .327)
            vines.tube((x, d, z), (x, d, z-height), .011, 'Branch', n=4)
            for k in range(5):
                a = k*2.451
                p = (x+.029*cos(a), d+.041*sin(a), z-height-.046*k)
                vines.lump(*p, .062, .062, .083, 'Vine leaf 1', rng, 5, 2)


def pergola(rng):
    f = house.child(-6.876, -3.109, name='Pergola and table')
    for x in (-1.237, 1.237):
        for d in (-1.389, 1.411):
            f.box(x, d, 1.241, .122, .121, 2.467, 'Umber joinery')
            f.box(x, d, .078, .174, .18, .146, 'Tumbled stone')
        f.box(x, -.017, 2.454, .132, 3.49, .166, 'Summer oak')
        f.beam((x, -1.389, 1.989), (.831*x, -1.389, 2.488), .091, .113, 'Umber joinery')
        f.box(0, x, 2.349, 2.89, .137, .153, 'Umber joinery')
    for i in range(9):
        d = (i-4)*.38
        f.box(0, d, 2.602, 2.831, .09, .159, 'Summer oak')
        if i%2 or not i:
            vine = [(-1.247, d, .116), (-1.271, d, 1.036), (-1.201, d, 2.472)] if not i else []
            vine.extend([(j*.172-1.312, d+.067*sin(1.33*j), 2.658+rng.uniform(-.12, .082)) for j in range(16)])
            tendrils(f, vine, rng, .295, .232)
    for i in (-1, 0, 1):
        vine = [(i*.88+.14*sin(7*j), j*.23-1.491, 2.76+.105*sin(2.135*j)) for j in range(13)]
        tendrils(f, vine, rng, .192, .216)
    tea_table(f.child(0, -.133, 0, 5), 1.26, .818)
    chair(f.child(-.903, .053, turn=81))
    chair(f.child(.792, .213, turn=-79))
    chair(f.child(.209, -.881, turn=168))
    f.light('Supper on the terrace', (0, 0, 2.149), 23., .45, 'ffbc6e')
    lamp_shade(f.child(.167, 0, 2.866))


def glicine():
    """A twisting trunk on the corner pier and long flower trusses over the loggia."""
    root = house.child(d=-length/2-.187, name='Glicine • trunk')
    crown = root.child(name='Sedum & catmint • glicine')
    rng = Random(172)
    for s in (-1,1):
        path = [(-5.087+s*.084*cos(i*.78), .063*sin(i*.78), i*.182) for i in range(19)]
        root.line(path, .049 if s==1 else .026, 'Aged limb')
        path = [path[-1]]
        for j in range(55 if s==1 else 32):
            x = -5.05+j*.121
            d = -.081+.109*cos(j*.287+s)
            z = 3.51+.144*sin(2.65*x+s)+.107*cos(.63*j+.15)-.23*max(0.,1.-j*.121)
            path.append((x,d,z))
            for _ in range(6):
                p = (x+rng.uniform(-.154,.164),d+rng.uniform(-.109,.103),z+rng.uniform(-.127,.2))
                leaf(crown,p,.263,.091,rng.random()*pi*2,rng.uniform(-.18,.07),'Vine leaf %d'%rng.randrange(5))
            if rng.random() < .51:
                continue
            length_ = rng.uniform(.319,.722)
            for i in range(7):
                a = i*2.4
                r = .083-.007*i
                crown.lump(x+.046*cos(a),d-.147+.04*sin(a),z-.026-i*length_/6,
                           r,r,1.41*r,'Glicine %d'%min(4,i//2+rng.randint(0,1)),rng,6,3)
        crown.line(path,.029,'Branch',5)
    # The cable dips through the flowers between three wall brackets.
    bulbs = surface('Festa', 'f6e1bb', .26, glow=5.)
    output = bulbs.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for t, phase in moments:
        key(output,'default_value',dict(day=0., evening=.89, night=5., dawn=.3, dusk=4.)[phase],t)
    for i in range(3):
        x = (i-1.5)*bay
        root.line([(x,.219,3.354),(x,-.461,3.479),(x,.225,3.51)],.022,'Wrought iron',5)
    for j in range(2):
        wire = [((j-1.5+i/16)*bay,-.448,3.479-.436*sin(pi*i/16)) for i in range(17)]
        root.line(wire,.014,'Wrought iron',4)
        for i in range(2,16,3):
            x,d,z = wire[i]
            root.tube((x,d,z+.01),(x,d,z-.11),.026,'Wrought iron',n=5)
            root.lump(x,d,z-.164,.057,.057,.079,'Festa',n=7,bands=4)
            if i in (5,11):
                root.light('Festa',(x,d-.085,z-.248),6.,.164,'ffbc69')


def casale():
    rng = Random(981)
    thickness = .618
    w, d = 15.324, 10.86
    yard = house.child(-1.417, -.371, -.071, name='Cortile')
    terrace(yard, w, d, thickness, rng, carved)
    pave = yard.child(z=.079, name='Hand-laid limestone paving')
    pave.face([(-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0)], 'Tumbled stone')
    stones = pave.child(name='Marble tiles • court')
    for i in range(25):
        for j in range(23):
            if 7<i<23 and 3<j<21:
                continue
            stones.box(w*(i-12)/25, d*(j-11)/23, .004, w/25-.014, d/23-.013, .014,
                       rng.choice(('Stone flag', 'Honey travertine', 'Tumbled stone')))
    for i in range(4):
        stair = yard.child(1.417, -d/2-.159-.305*i, .004-.149*i)
        laying_course(stair, -1.452-i*.163, 1.452+i*.163, 0., 0., .351, .167,
                      .69, ('Stone flag', 'Tumbled stone'), rng, .007)
        stair.box(0, 0, -.139, 2.762+i*.325, .298, .16, 'Pozzolana')
    loggia(house.child(d=-length/2), rng)
    for i in range(4):
        flank = i%2
        span, back = (length, width) if flank else (width, length)
        side = house.child(turn=-90*i)
        upper = side.child(d=-back/2, z=floor)
        xs = [-.632] if flank else [-2.616, 2.616]
        rectangles = [(x, .694, 1.429, 1.783) for x in xs]
        fieldstone(upper, span, eaves-floor, rectangles, rng, i>1)
        for j, rect in enumerate(rectangles):
            light = (1, 2)[j] if not i else 3 if i==1 else 4
            window(upper, rect, light, 'Umber joinery', 'Honey travertine', 'Sage', (2, 3),
                   shade=.144 if i else 0., simple=i>1,
                   boxes=(Random(671+j), 'Poppy' if j else 'Rose') if not i else None)
        upper.box(0, -.039, .0, span+.126, .134, .124, 'Honey travertine')
        upper.box(0, -.038, eaves-floor-.113, span+.149, .154, .236, 'Tumbled stone')
        if i:
            lower = (house.child(-width/2 if i==1 else width/2, 1.223, turn=-90*i)
                     if flank else side.child(d=-back/2))
            apertures = [(x, .767, 1.347, 1.832) for x in xs] if i!=1 else []
            fieldstone(lower, span-2.447 if flank else span, floor, apertures, rng, True)
            for opening_rect in apertures:
                window(lower, opening_rect, 4, 'Umber joinery', 'Tumbled stone', simple=True)
        for s in (-1, 1):
            for j in range(11):
                q = .326+.163*((j+flank)%2)
                upper.box((span-q+.105)*.5*s, -.018, .181+j*.292, q, .112, .277,
                          rng.choice(carved))
    roof = house.child(z=eaves, name='Terracotta • coppi')
    hip_roof(roof, width+.694, length+.736, 1.824, rng, spacing=.313)
    chimney(house.child(2.653, .376, 7.451), 1.576, 'Tumbled stone')
    for sign in (-1, 1):
        x = sign*(width/2+.09)
        y = -length/2
        house.line([(x, y-.357, eaves-.088), (x, y-.335, eaves-.341),
                    (x, y+.056, eaves-.748), (x, y+.056, .326), (x+.126*sign, y-.055, .104)],
                   .057, 'Weathered copper', 8)
        for z in (.868, 2.756, 5.761):
            house.box(x, y+.056, z, .131, .141, .034, 'Umber joinery')
    lean_to(rng)
    pergola(rng)
    glicine()
    vine = [(-4.952+.054*sin(j*1.99), -4.296, .223*j+.163) for j in range(12)]
    vine += [(-4.956+.142*j, -4.29, 2.771+.688*sin(.174*j)) for j in range(12)]
    tendrils(house, vine, rng, .396, .166)


surface('Wheat stubble', 'd7ac61', texture=('795a29', (2.57, 2.73, 4.), .116))
surface('White road', 'f4d7a7', texture=('be9057', (6., 9., 5.), .037))
surface('White road edging', 'cca16a', texture=('866632', (3., 6., 2.), .056))
straw = []
for i, tone in enumerate(('916227', 'b2843e', 'c5a451', 'd7a45b', 'f1c478', 'dec284', 'c39a49')):
    straw.append('Grain %d' % i)
    surface(straw[-1], tone, .72)
for i, (tone, darker) in enumerate((
    ('d3a568', 'a97a41'), ('789344', '355d2c'), ('b9a249', '796236'),
    ('b18a51', '835938'), ('cfb16b', '957438'), ('91a043', '476b30'),
)):
    surface('Crete field %d' % i, tone, texture=(darker, (.41, .67, 2.37), .086))
surface('Chianti green', '505a2d', texture=('273519', (3.21, 4.21, 2.6), .08))
surface('Umbrian clay', 'b8734d', texture=('963825', (1., 5., 3.), .023))
surface('Distant villa', 'ecca97', texture=('c08862', (2.5, 2., 4.), .023))
surface('Distant shutter', '564a39', .6)
surface('Distant window', 'ffbf73', .37, glow=.853)
surface('Pale hedges', '7a8142', texture=('4a532f', (2.5, 2., 4.), .029))
surface('Tree-lined road', 'edd2a3', texture=('b8946e', (3., 3., 2.), .032))
haze(['Crete field %d' % i for i in range(6)] + ['Chianti green', 'Umbrian clay', 'Distant villa',
      'Distant window', 'Distant shutter', 'Pale hedges', 'Tree-lined road'], 13., 139., .437)


def axis(d):
    # Hermite interpolation keeps the reverse bends smooth at both turns.
    points = [(-88., -5.26, -.381), (-70., -7., .205), (-49., -2.563, .395), (-28.31, 3.217, -.004),
              (-16.76, -.223, -.012), (-6.023, 4.176, .354), (-3.5, 4.92, .211)]
    for (a, x0, m0), (b, x1, m1) in zip(points, points[1:]):
        if d <= b:
            t = (d-a)/(b-a)
            return x0+(x1-x0)*t*t*(3.-2*t) + (b-a)*t*(1.-t)*((1.-t)*m0-t*m1)
    return points[-1][1]


def lane_width(d):
    return 1.053+.073*sin(.68*d)+.039*cos(1.058*d)


def ground(x, d):
    outside = min(0., cos(turn*pi/180)*(d-center[1])-sin(turn*pi/180)*(x-center[0])+5.856)
    rise = min(1., max(0., (abs(x-axis(d))-lane_width(d))*.78))
    hummock = .281*cos(x*.384+.22*d)+.11*sin(1.37*x+.383*d)+.043*sin(1.98*d+2.131*x)
    return -.045 + .049*outside + min(1., -.295*outside)*(.152*rise + (.17+.83*rise)*hummock)


def girasoli():
    """Loose groups of sunflowers turning in the same direction along the white road."""
    rng = Random(619)
    stems = Frame('Sedum & catmint • girasoli')
    for side, center_d, count, depth in ((1,-11.,16,3.1),(-1,-13.31,13,3.),
                                         (1,-21.32,19,3.2),(-1,-30.,26,4.7),
                                         (1,-37.,16,4.1),(-1,-47.,21,4.2)):
        for k in range(count):
            d = center_d+depth*(k/count-.5)+rng.uniform(-.15,.15)
            x = axis(d)+side*(lane_width(d)+.53+.522*(k%3)+rng.uniform(-.139,.139))
            h = rng.uniform(1.08,1.693)+.083*(k%3)
            f = stems.child(x,d,ground(x,d),rng.uniform(-30,52))
            f.line([(0,0,-.065),(-.049,.025,.64*h),(0,0,h)],.021,'Vine leaf 1',4)
            for j in range(6):
                a = 2.399*j+rng.uniform(-.55,.55)
                leaf(f,(-.014,0,h*(.265+j*.126)),.341,.127,a,rng.uniform(-.113,.123),'Lime leaf %d'%rng.randrange(1,5))
            r = rng.uniform(.151,.227)
            f.lump(0,0,h,.55*r,.29*r,.539*r,'Girasole',n=9,bands=3)
            for j in range(14):
                a = j*pi/7
                def petal(t, radius, y):
                    return radius*cos(t),y+.27*radius*sin(t),h+radius*sin(t)
                f.face([petal(a,.35*r,.014),petal(a-.263,.72*r,-.032),
                        petal(a,r*rng.uniform(.919,1.12),rng.uniform(-.071,.012)),petal(a+.263,.72*r,-.031)],
                       'Ginestra' if j%4 else 'Saffron')


def galline():
    """A few hens scratching at the bend. One has stopped with its chicks."""
    surface('Comb', 'bf291b')
    surface('Marans', '253129', .42)
    f = Frame('Galline')
    for d, offset, turn_, colour, peck in ((-13.79,.286,-21.,'Canvas',False),(-14.21,.98,160.,'Florentine red',True),
                                            (-15.73,.651,43.,'Marans',False),(-16.42,1.12,-31.,'Canvas',True)):
        x = axis(d)+offset
        hen = f.child(x,d,ground(x,d),turn_)
        for s in (-1,1):
            hen.tube((.019,.065*s,0),(.023,.061*s,.194),.014,'Saffron',n=4)
            hen.tube((-.119,s*.043,.29),(-.31,s*.077,.434),.088,'Marans' if colour!='Canvas' else 'Canvas',.016,6)
        hen.lump(0,0,.249,.211,.149,.161,colour,n=9,bands=5)
        h = .098 if peck else .455
        hen.tube((.103,0,.264),(.214,0,h),.118,colour,.06,7)
        hen.lump(.217,0,h,.08,.071,.079,colour)
        hen.lump(.21,0,h+.079,.058,.019,.041,'Comb')
        hen.tube((.256,0,h-.009),(.327,0,h-.052),.033,'Saffron',.006,5)
    for d, offset in ((-14.48,-.04),(-14.207,-.279),(-14.62,-.573),(-15.,-.31)):
        x = axis(d)+offset
        chick = f.child(x,d,ground(x,d),43.)
        chick.lump(0,0,.09,.079,.061,.075,'Ginestra')
        chick.lump(.065,0,.162,.049,.05,.051,'Saffron')


def lavender(f, size, rng):
    f.lump(0, 0, .173*size, .381*size, .372*size, .24*size, 'Olive leaf 1', rng)
    for j in range(70):
        a = rng.uniform(0, pi*2)
        r = size*rng.uniform(.087, .632)
        z = rng.uniform(.643, .95)*size - .54*r
        dx, dd = r*cos(a), r*sin(a)
        f.face([(0, 0, .076), (.068, 0, .042), (dx, dd, z)], 'Olive leaf %d' % rng.randrange(1, 5))
        f.face([(dx-.029, dd, z-.128), (dx+.029, dd, z-.132), (1.104*dx, 1.107*dd, z+.056)],
               'Lilac petal %d' % rng.randint(1, 3))


def olive_tree(f, h, rng, detailed):
    """Old, repeatedly pruned trees. The trunk forks close to the soil and
    the small sprays of silvery leaves grow from the outer wood only.
    """
    foliage = f.child(name='Crown clusters • olive leaves')
    a = rng.uniform(-.079, .079)
    foot = Vector((0, 0, -.029))
    knee = Vector((a*.64-.043, .016, .094))*h
    fork = Vector((a, -.032, .253))*h
    bough(f, [foot, knee, fork], h*.056, h*.038, 'Aged limb')
    for j in range(5):
        phase = 2*pi*j/5+rng.uniform(-.31, .31)
        direction = Vector((cos(phase), sin(phase), 0))
        side = Vector((-sin(phase), cos(phase), 0))
        branch = fork.lerp(knee, rng.uniform(-.096, .202))
        shoulder = branch+direction*(h*rng.uniform(.16, .213))+side*(h*.044)
        shoulder.z = h*rng.uniform(.37, .473)
        elbow = branch.lerp(shoulder, .59)-side*(h*.034)
        bough(f, [branch, elbow, shoulder], h*.031, h*.017, 'Aged limb')
        for k in range(4 if detailed else 3):
            end = shoulder + direction*(h*rng.uniform(-.147, .193)) + side*(h*(k-1.36)*.096)
            end.z = h*rng.uniform(.614, .786)
            if not k:
                end -= direction*(h*.117)
                end.z += h*.131
            bend = shoulder.lerp(end, .533) + direction*(h*rng.uniform(-.047, .084))
            bough(foliage, [shoulder, bend, end], h*.013, h*.005, 'Aged limb')
            for n in range(6 if detailed else 4):
                angle = n*2.418
                spread = h*rng.uniform(.032, .129)
                point = end+Vector((spread*cos(angle), spread*sin(angle), h*rng.uniform(-.091, .082)))
                w = h*rng.uniform(.048, .079)
                foliage.lump(*point, 1.235*w, .89*w, w*.736, 'Olive leaf %d' % rng.choice((1, 1, 2, 2, 3)), rng, 6, 3)
                for v in range(17 if detailed else 9):
                    direction_leaf = 2*pi*rng.random()
                    p = point+Vector((1.154*w*cos(direction_leaf), .734*w*sin(direction_leaf),
                                      w*rng.uniform(-.681, .706)))
                    for sign in (-1, 1):
                        size = w*rng.uniform(.693, 1.284)
                        leaf(foliage, p, size, size*.341, direction_leaf+sign*.623, size*rng.uniform(-.823, .921),
                             'Olive leaf %d' % rng.randint(1, 4))


def tractor():
    """A narrow old orchard tractor, parked alongside the stone terrace."""
    f = Frame('Orchard tractor', .025, -8.598, -.163, 19.6)
    rubber, lug, red, enamel, steel = ('Rubber', 'Tread', 'Oxide primer', 'Enamel', 'Gunmetal')
    cream = 'Dry lime'
    for name, tone, metallic in ((rubber, '252324', .03), (lug, '312d2b', .05),
                                 (red, '8b281b', .21), (enamel, 'd44e29', .31), (steel, '52555a', .63)):
        surface(name, tone, .476 if metallic>.10 else .814, metallic)

    def wheel(x, y, r, w):
        # Three chamfered shoulders, open hub and oblique tread blocks.
        a = f.child(x, y, r)
        s = 1 if y>0 else -1
        n = 18 if r>.5 else 14
        profile = [(-.424,.572), (-.51,.771), (-.367,.969), (.322,.969),
                   (.477,.856), (.51,.686), (.436,.508)]
        angles = [2*pi*j/n for j in range(n)]
        vs = [(cos(k)*r*v, w*u*s, sin(k)*r*v) for u,v in profile for k in angles]
        faces = []
        for i in range(len(profile)-1):
            for j in range(n):
                b, c = i*n+j, i*n+(j+1)%n
                face = (b,c,c+n,b+n)
                faces.append(face if s<0 else face[::-1])
        a.shape(vs, faces, rubber)
        a.tube((0, -s*w*.421, 0), (0, s*w*.458, 0), .63*r, cream, .563*r, n)
        a.tube((0, s*w*.441, 0), (0, s*w*.491, 0), .416*r, red, .372*r, n)
        a.tube((0, s*w*.465, 0), (0, s*w*.636, 0), .197*r, cream, .169*r, 8)
        for k in angles:
            u,v = cos(k),sin(k)
            a.beam((.977*r*u-.061*r*v, -.23*w, .977*r*v+.061*r*u),
                   (.977*r*u+.061*r*v, -.23*w, .977*r*v-.061*r*u),
                   .072*r, .407*w, lug)
            a.beam((.977*r*u-.119*r*v, .217*w, .977*r*v+.119*r*u),
                   (.977*r*u+.012*r*v, .217*w, .977*r*v-.012*r*u),
                   .074*r, .482*w, lug)
    for s in (-1, 1):
        wheel(.833, .607*s, .634, .325)
        wheel(-.916, .586*s, .382, .219)
        # Curled mudguards, toolbox step and side vents.
        rim = f.child(.833, .592*s, .634)
        for k in range(7):
            a, b = .25+.314*k, .25+.314*(k+1)
            rim.beam((.716*cos(a), 0., .716*sin(a)),
                     (.716*cos(b), 0., .716*sin(b)), .063, .41, enamel)
        f.box(.814, s*.398, .948, .994, .041, .491, red)
        f.box(.097, s*.368, .451, .357, .296, .084, steel)
        f.box(-.561, s*.338, .811, .944, .049, .312, red)
        for j in range(9):
            f.box(-.99+.072*j, .368*s, .816, .027, .022, .223, steel)
        f.box(-.664, .365*s, 1.015, .971, .034, .041, cream)
        f.tube((-1.078, s*.383, 1.061), (-1.235, s*.383, 1.061), .087, steel, .105, 8)
        f.tube((-1.238, s*.383, 1.061), (-1.25, s*.383, 1.061), .093, 'Carrara', n=8)
    for x,z in ((.833,.634), (-.916,.382)):
        f.tube((x,-.571,z), (x,.571,z), .094, steel, n=7)
    f.box(.074, 0., .526, 2.374, .524, .267, steel)
    f.box(-.597, 0., .823, 1.223, .662, .689, enamel)
    f.box(-.597, 0., 1.156, 1.136, .612, .075, enamel)
    f.box(-1.209, 0., .822, .031, .544, .538, steel)
    for j in range(7):
        f.box(-1.238, (j-3)*.071, .823, .023, .023, .492, 'Walnut')
    f.box(-1.29, 0., .472, .132, .909, .119, red)
    f.tube((-.674, .119, 1.164), (-.674, .119, 1.824), .039, steel, n=6)
    f.tube((-.674, .119, 1.263), (-.674, .119, 1.627), .076, steel, .071, 7)
    f.tube((-.674, .119, 1.801), (-.77, .119, 1.846), .039, steel, n=6)
    # Saddle, footwell, steering column and wheel.
    f.box(.567, 0., .769, .303, .302, .414, red)
    f.lump(.586, 0., 1.027, .28, .277, .086, 'Chestnut', n=9, bands=4)
    f.lump(.789, 0., 1.156, .081, .213, .187, 'Walnut', n=9, bands=4)
    f.tube((-.066, 0., .858), (.217, 0., 1.294), .027, steel, n=6)
    f.line([(.217+.129*cos(i*pi/7), .152*sin(i*pi/7), 1.294-.086*cos(i*pi/7))
            for i in range(15)], .017, rubber, 4)


def olive_grove():
    rng = Random(5071)
    lane(-88., -3.5, 34., axis, lane_width, ground, 'Wheat stubble', 'White road',
         'White road edging', meadow_end=13.)
    stubble = Frame('Ground cover • summer oats')
    blossoms = ['Blossom petal %d' % i for i in range(4)]
    for i in range(17943):
        d = rng.uniform(-83., 10.)
        center_x = axis(d)
        half = lane_width(d)
        x = (rng.uniform(-23.7, 23.7) if i%9 else center_x+rng.choice((-1, 1))*rng.uniform(half+.127, half+.946))
        if d> -6. and abs(x)<6.5:
            continue
        grass = stubble.child(x, d, ground(x, d))
        if abs(x-center_x) < half+.093:
            r = rng.uniform(.016, .072)
            grass.lump(0, 0, .006, r, r*.77, r*.381, rng.choice(('Coursed stone', 'Stone flag')), rng, 5, 2)
        else:
            h = rng.uniform(.161, .354) + .055*sin(.99*d+x*.78)
            if abs(x-.025)<1.66 and abs(d+8.598-.361*x)<.926:
                h *= .243
            sward(grass, h, .804, rng, straw, 14, blossoms if i%7==0 else None)
    # Poppies grow where the stubble meets the chalk track. Leave long gaps
    # to keep the winter ochre visible and a clear strip around the wheels.
    edge = Frame('Ground cover • papaveri')
    reds = ['Poppy petal %d' % k for k in (0,1,2,2,3)]
    field = Random(133)
    for j in range(55):
        d = field.uniform(-72., -8.9)
        x = axis(d)+field.choice((-1,1))*(lane_width(d)+field.uniform(.18,8.74))
        for k in range(field.randrange(11,38)):
            a, r = 2.39996*k, sqrt(k)*.243
            u, v = x+r*cos(a), d+1.246*r*sin(a)
            if abs(u-axis(v))<lane_width(v)+.16 or (-1.92<u<1.12 and -9.5<v<-7.32):
                continue
            bud = edge.child(u, v, ground(u, v))
            z = field.uniform(.189,.496)
            bud.face([(-.026,.003,0.), (.018,0.,-.02), (.031,.027,z)], 'Olive leaf 2')
            bud.lump(.031, .027, z, .067, .053, .048, field.choice(reds), field, 5, 2)
    plants = Frame('Ground cover • lavender')
    for side in (-1, 1):
        for _ in range(43):
            x, d = rng.uniform(4.92, 21.72)*side, rng.uniform(-43., -8.639)
            if abs(x-axis(d)) < 2.31:
                continue
            lavender(plants.child(x, d, ground(x, d)), rng.uniform(.493, 1.056), rng)
    for x, d, k in [(-8.361, -4.177, .968), (-6.952, -6.035, .894), (-5.362, -9.541, .861),
                    (-4.918, -9.756, 1.021), (-4.378, -9.537, .679), (6.945, -3.798, 1.04),
                    (7.641, -2.946, .831), (8.218, -2.189, 1.036)]:
        lavender(plants.child(x, d, ground(x, d)), k, rng)
    trees = Frame('Old olive trunks')
    for x, d, h in ((-8.065, 5.113, 9.08), (-9.311, 6.935, 7.81), (-11.646, 6.106, 5.845),
                    (13.849, 6.315, 6.914), (15.351, 7.214, 8.215)):
        # The cypress is just a narrow spire around a central stem.
        # The stem and sprays move as a unit in the crown layer.
        cypress(trees.child(x, d, ground(x, d), name='Crown clusters • Cypress'), h, rng)
    for x, d, h in ((-10.4, -4.617, 4.985), (9.38, 2.866, 4.687),
                    (-6.16, -19.454, 3.475), (6.751, -15.687, 3.811),
                    (-5.957, -38.47, 3.822), (7.948, -38.314, 3.191),
                    (-8.725, -52.02, 4.107), (4.718, -53.847, 3.845)):
        olive_tree(trees.child(x, d, ground(x, d)), h, rng, True)
    for side in (-1, 1):
        for i in range(6):
            for j in range(3):
                x = side*(11.247+j*6.263)+rng.uniform(-1.844, 1.762)
                d = -32.46+i*8.364+rng.uniform(-1.643, 1.775)
                olive_tree(trees.child(x, d, ground(x, d)), rng.uniform(3.254, 5.062), rng, False)


def roll(x, d):
    # Grey clay ridges run into gold fields. Let the ground recede beneath
    # the far crest instead of ending a surface against the sky.
    z = -.045-.108*(d-13)-.236*max(0., d-111.)
    relief = (1.719*cos(.137*d+.079*x) + 1.223*sin(.129*x-.108*d)
              + .747*cos(.183*x-.143*d) + .419*sin(.461*x+.326*d))
    return z+relief*min(1., max(0., (d-13)/16.))


def parcel(x, d, lift=0.):
    fade = min(1., max(0., (d-13.)/9.))
    xx = x + fade*(2.67*sin(d*.117+x*.061)+2.144*cos(.069*d+.027*x))
    dd = d + fade*(2.313*sin(.094*x+.086*d)+2.544*cos(.025*x-.045*d))
    return xx, dd, roll(xx, dd)+lift


def distant_villa(f, rng, w):
    d = .638*w
    h = rng.uniform(.403, .676)*w
    f.box(0, 0, h*.389, w, d, 1.222*h, 'Distant villa')
    # Tile roofs and even a few shutter openings on the distant farmsteads.
    for side in (-1, 1):
        face = f.child(0, 0, h, turn=90 if side>0 else -90)
        face.child(d=-w/2).prism([(-d/2, 0), (d/2, 0), (0, .18*w)], 0, w*.527, 'Distant villa')
        roof = [(-.557*w, .56*d*side, h), (.557*w, .56*d*side, h),
                (.557*w, 0, h+.183*w), (-.557*w, 0, h+.183*w)]
        f.face(roof if side<0 else roof[::-1], 'Umbrian clay')
    f.box(w*.291, 0, h+.189*w, w*.094, w*.092, w*.183, 'Distant villa')
    for k in range(3):
        lit = k==1 or (k==0 and w>1.8)
        f.box((k-1)*w*.294, -d/2, h*.711, .085*w, .049, h*.289,
              'Distant window' if lit else 'Distant shutter')
    f.box(0, -d/2, h*.171, w*.149, .043, h*.366, 'Distant shutter')


def distant_tree(f, h, rng, tall=True):
    if tall:
        w = h*rng.uniform(.074, .121)
        f.tube((0, 0, -.132*h), (0, 0, .38*h), w*.31, 'Chianti green', n=5)
        f.lump(0, 0, h*.41, w, w, .331*h, 'Chianti green', rng, 6, 4)
        f.tube((0, 0, .48*h), (.227*w, 0, h), w, 'Chianti green', .063*w, 6)
    else:
        w = h*rng.uniform(.43, .61)
        f.lump(0, 0, h*.34, w, w, h*.506, 'Chianti green', rng, 6, 3)
        for j in range(5):
            a = j*2.399
            x, d = .641*w*cos(a), .641*w*sin(a)
            r = rng.uniform(.414, .673)*w
            f.lump(x, d, h*rng.uniform(.363, .819), r, r, .279*h,
                   rng.choice(('Chianti green', 'Pale hedges')), rng, 5, 2)


def hills():
    rng = Random(312)
    u = [-54., -38., -23., -12., -4., 7., 22., 35., 54.]
    v = [13., 26., 38., 51., 66., 81., 99., 111., 127., 145.]
    # Each field follows the same rolling surface. Preserve all edge samples
    # where ploughed earth and ripe grain share a boundary.
    for i, (x0, x1) in enumerate(zip(u, u[1:])):
        for j, (d0, d1) in enumerate(zip(v, v[1:])):
            def patch(a, b):
                return xyz(*parcel(x0+(x1-x0)*a/20., d0+(d1-d0)*b/20.))
            tone = (i*2+j+rng.randrange(3))%6
            grid_mesh('Farm parcels', 20, 20, patch, 'Crete field %d' % tone)
    crops = Frame('Hayfield • rows of grain')
    for a, b, d0, d1 in ((-23., -12., 38., 51.), (-4., 7., 66., 81.),
                          (7., 22., 38., 51.), (7., 22., 81., 99.),
                          (-38., -23., 51., 66.), (22., 35., 66., 81.),
                          (-12., -4., 81., 99.), (-23., -12., 99., 111.),
                          (-4., 7., 99., 111.), (22., 35., 111., 127.)):
        count = round((b-a)*2.42)
        for k in range(count):
            x = a+(b-a)*(k+.38)/count
            for j in range(20):
                left, right = d0+(d1-d0)*j/20, d0+(d1-d0)*(j+1)/20
                crops.face([parcel(x, left, .062), parcel(x+.165, left, .063),
                            parcel(x+.165, right, .063), parcel(x, right, .062)], 'Crete field 2')
    for d0 in (26., 51., 81., 111.):
        for k in range(79):
            a = k-39
            crops.face([parcel(a, d0-.318, .071), parcel(a+1, d0-.318, .071),
                        parcel(a+1, d0+.321, .071), parcel(a, d0+.321, .071)], 'Tree-lined road')
    far = Frame('Cypress avenue')
    for d0 in (26., 51., 81.):
        for k in range(57):
            a = k*1.46-41.
            if cos(.229*a+.616*d0)<.481 or rng.random()<.15:
                continue
            h = rng.uniform(1.156, 2.124)
            distant_tree(far.child(*parcel(a, d0+.632)), h, rng)
    fringe = Frame('Crown clusters • hedgerows')
    for j in range(28):
        along = j%3==0
        d = rng.choice(v[1:-1]) if along else rng.uniform(18, 106)
        x = rng.uniform(-36, 31) if along else rng.choice(u[1:-1])
        offset = d if along else x
        for i in range(rng.randint(12, 24)):
            edge = offset+rng.uniform(-.297, .323)
            point = parcel(x+i*.479, edge) if along else parcel(edge, d+i*.459)
            distant_tree(fringe.child(*point), rng.uniform(.392, .926), rng, False)
    for x, d, w, turn in ((-7.644, 93., 1.834, 32.), (10.45, 48., 1.832, 14.),
                          (-23., 60., 2.635, -14.), (21.446, 73., 2.218, 18.)):
        for i in range(2):
            u, v = x+.968*w*i, d+.462*i
            distant_villa(far.child(u, v, roll(u, v), turn-29*i), rng, w*(1.-.277*i))
        for k in range(5):
            u, v = x+rng.uniform(-.968, 1.616)*w, d+.617*w
            distant_tree(far.child(u, v, roll(u, v)), w*rng.uniform(.716, 1.249), rng)


valley_air()
hills()
olive_grove()
girasoli()
galline()
tractor()
casale()
finish()
