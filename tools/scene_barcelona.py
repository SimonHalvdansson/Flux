"""Barcelona looking towards the sea, across the chamfered corners of the Eixample."""
from math import atan2, cos, exp, pi, radians, sin, sqrt
from random import Random

from mathutils import Vector

from city_plots import Plots, fit_plot
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sky_plan


pitch, distance, target = 18.12, 228., 4.06
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 432.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

# The streets, the axis of the nave and the paired gardens of the transept
# share an orientation. The port and Mediterranean meet them obliquely.
origin = .234, .164
turn = 30.67
ct, st = cos(radians(turn)), sin(radians(turn))
block, spacing, chamfer = 10.296, 12.117, 1.283
plaza = Frame('Hand-laid limestone paving', *origin, .063, turn)
temple = plaza.child(z=.103, name='Basílica • nave')

for name, tone, shade in (
        ('Montjuïc', 'daa875', '936344'), ('Honey stone', 'f3ca8b', 'b68559'),
        ('Portico stone', 'dcab78', '855232'), ('Buff stone', 'eabd91', 'a17b67'),
        ('Pink granite', 'e5b994', 'a66f50'), ('Pale sandstone', 'fce1b9', 'c09b73'),
        ('Lleida', 'faf2e3', 'cabaa9'), ('Porphyry', 'bd806c', '734532'),
        ('Basalt', '705342', '392735'), ('Recess', '49362c', '24191c'),
        ('Portal shadow', '231a1f', '120c11'), ('Oak door', '96623b', '543627'),
        ('Vault', '8f6348', '4e3326'), ('Apse roof', '857771', '534945'),
        ('Polished marble', 'fff8de', 'd7c5ac'), ('Broken tile', 'fff0bb', 'dfa54c')):
    surface(name, tone, .672, texture=(shade, (12.3, 12.3, 17.8), .023))

surface('Gaudí bronze', '446352', .418, .536, ('213536', (9., 11., 14.), .012))
surface('Gilt mosaic', 'ffbf3c', .309, .422, glow=.367)
surface('Star of Mary', 'fffdef', .243, .137, glow=4.18)
surface('Cross of light', 'fffbed', .264, .173, glow=1.771)
surface('Trencadís • vermilion', 'ea4324', .323, .123, glow=.137)
surface('Trencadís • gold', 'ffbd16', .271, .347, glow=.269)
surface('Trencadís • tangerine', 'f5841e', .313, .233, glow=.18)
surface('Trencadís • turquoise', '309eab', .174, .283, glow=.129)
surface('Trencadís • grape', '734a79', .318, .151, glow=.148)
surface('Trencadís • lime', '81a833', .313, .238, glow=.218)
surface('Lantern panes', '796754', .209, .366, ('332c29', (8., 9., 3.), .004))
surface('Narthex', 'ffbc49', .387, glow=2.549)
surface('Shrine', '8b4729', .534, glow=.451)
surface('Cypress', '3b4426', .712, texture=('1d2919', (18., 19., 27.), .047))
surface('Diagonal', '77727b', texture=('45464c', (6., 7., 9.), .008))
surface('Beach', 'edc787', texture=('d19e67', (5., 7., 9.), .014))
surface('Grey quay', 'aaa39e', texture=('74717a', (2., 3., 7.), .018))
surface('Breakwater', '77747c', texture=('3c454e', (3., 3., 7.), .036))
surface('Sea foam', 'e8f0e9', .426, glow=.167)
surface('Sailcloth', 'fff7d5', .684, glow=.129)
surface('Spinnaker • red', 'ed5640', .692, glow=.117)
surface('Spinnaker • saffron', 'ffbe43', .692, glow=.121)
surface('Spinnaker • blue', '2488ae', .649, glow=.089)
surface('Sail battens', '949da6', .412, .293)
surface('White hull', 'f2efea', .392)
surface('Vela • mirror', '538dad', .254, .237, ('326793', (3., 3., 16.), .009))
surface('Vela • edge', 'f6f5f0', .313, .271, glow=.261)
surface('Vela • reflection', 'b9d3da', .318, .184)
surface('Vela • windows', '7097ae', .206, .316, glow=.176)
surface('Marina lamps', 'ffdf9b', .314, glow=3.116)
surface('Port lamps', 'f28758', .313, glow=3.396)
for k, hue in enumerate(('265d80', '2e6996', '6596b6', '214767', '384c6b', '805453', 'a15f4a')):
    mat = surface('Glòries %d' % k, hue, .534, .098)
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color('2679da' if k<4 else 'db5039')
    for frame, phase in moments:
        gain = {'day': .027, 'dawn': .254, 'evening': .164, 'dusk': .623, 'night': .784}[phase]
        key(bs.inputs['Emission Strength'], 'default_value',
            gain*(.26, .45, .76, .061, .029, .483, .29)[k], frame)
haze(['Vela • mirror', 'Vela • edge', 'Vela • reflection', 'Vela • windows'], 11., 64., .211)
haze(['Glòries %d' % k for k in range(7)], 9., 45., .136)
haze(['Beach', 'Grey quay', 'Sailcloth', 'Sail battens', 'White hull', 'Breakwater'], 23., 66., .194)
haze(['Spinnaker • '+c for c in ('red', 'saffron', 'blue')], 23., 66., .167)

glass = []
for i, (base, tint, gain) in enumerate((
        ('193559', '4689c5', .872), ('203a4d', '41909a', .626),
        ('79472c', 'e15715', 1.827), ('432a25', 'ff8932', 1.348),
        ('63422d', 'f5be58', 2.886), ('4a2c3a', 'ae354a', .637),
        ('32293b', '725d98', .673), ('30303a', 'ffac53', .398))):
    mat = surface('Stained glass %d' % i, base, .218, .171)
    glass.append(mat.name)
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame, phase in moments:
        amount = {'dawn': .651, 'day': .173, 'evening': .874, 'dusk': .978, 'night': 1.1}[phase]
        key(bs.inputs['Emission Strength'], 'default_value', gain*amount, frame)


def radial(r, a, z=0.):
    return r*sin(a), -r*cos(a), z


def spoke(f, r, a, z=0.):
    return f.child(*radial(r, a, z), turn=a*180./pi)


def profile(f, levels, mat, n=16, phase=0., closed=False):
    """A section of circular or polygonal masonry specified as (height, radius)."""
    vs = [radial(r, phase+i*2*pi/n, z) for z, r in levels for i in range(n)]
    fs = []
    for i in range(n):
        for j in range(len(levels)-1):
            k, t = j*n+i, j*n+(i+1)%n
            fs.append((k, t, t+n, k+n))
    if closed:
        fs += [tuple(reversed(range(n))), tuple(range(len(vs)-n, len(vs)))]
    f.shape(vs, fs, mat)


def ring(f, r, z, h, mat='Pale sandstone', n=16):
    profile(f, [(z, r-.063), (z, r), (z+h, r), (z+h, r-.067)], mat, n)


def diamond(f, x, d, z, w, h, mat):
    f.face([(x-w*.5, d, z), (x, d, z-h*.5), (x+w*.5, d, z), (x, d, z+h*.5)], mat)


def lancet(f, w, base, rise, frame, mat, panes=None, lean=0., n=10):
    """A pointed opening with a deep continuous chamfer around the arch."""
    outline = [(-w/2., 0.)]
    for i in range(n+1):
        t = 2.*i/n-1.
        z = base+rise*(1.-abs(t)**1.47)**.814
        outline.append((t*w/2+lean*(z-base), z))
    outline.append((w/2., 0.))
    v, faces = [], []
    for i, (x, z) in enumerate(outline):
        a, b = outline[max(0, i-1)], outline[min(len(outline)-1, i+1)]
        u, h = b[0]-a[0], b[1]-a[1]
        scale = frame/max(.00001, sqrt(u*u+h*h))
        dx, dz = -h*scale, u*scale
        v += [(x, .019, z), (x, -frame*.79, z), (x+dx*.32, -frame*1.154, z+dz*.32),
              (x+dx, -.371*frame, z+dz), (x+dx, .024, z+dz)]
        if i:
            for k in range(4):
                j = (i-1)*5+k
                faces.append((j, j+1, j+6, j+5))
    f.shape(v, faces, mat)
    if panes:
        f.face([(x, .016, z) for x, z in reversed(outline)], panes)


def tiled_flower(f, r, mat, n=8):
    f.tube((0, .024, 0), (0, -.042, 0), r, mat, n=n)
    for i in range(n):
        a = (i+.5)*2*pi/n
        f.lump(r*.897*cos(a), -.047, r*.897*sin(a), .38*r, .309*r, .434*r,
               'Broken tile' if i%2 else mat, n=5, bands=2)


def pinnacle(f, z, tone):
    """The bishop's ring, mitre and glazed ceramic cross above a bell tower."""
    top = f.child(z=z, name='Trencadís • apostolic pinnacles')
    profile(top, [(0., .181), (.133, .169), (.203, .226), (.26, .201),
                  (.317, .103), (.531, .148), (.677, .059)], tone, 8)
    for i in range(8):
        a = pi*i/4
        g = spoke(top, .15, a)
        diamond(g, 0, -.059, .177, .128, .316, 'Gilt mosaic' if i%2 else 'Broken tile')
        g.lump(0, -.031, .245, .054, .064, .077, 'Gilt mosaic', n=5, bands=2)
        g.tube((0, .044, .316), (0, .097, .653), .034, 'Broken tile', .016, 4)
    ring(top, .143, .487, .063, 'Gilt mosaic', 8)
    top.tube((0, 0, .589), (0, 0, .991), .071, 'Gilt mosaic', .057, 7)
    for i in range(4):
        a = i*pi/2.
        end = radial(.173, a, .809)
        top.tube((0, 0, .809), end, .05, 'Gilt mosaic', .079, 5)
        top.lump(*end, .074, .068, .094, tone, n=5, bands=2)
    top.lump(0, 0, .985, .082, .083, .099, 'Broken tile', n=6, bands=2)


def saint(f, h, stone, gesture=0.):
    """Folded robes and upper body of a small limestone figure."""
    g = f.child(turn=17.*gesture)
    profile(g, [(0., .163*h), (.27*h, .116*h), (.52*h, .107*h),
                (.714*h, .151*h), (.821*h, .064*h)], stone, 7)
    g.lump(.021*h, -.047*h, .897*h, .094*h, .107*h, .119*h, stone, n=7, bands=3)
    for s in (-1, 1):
        a = (s*.104*h, 0, .716*h)
        b = (s*.176*h, -.087*h, (.518+gesture*s*.068)*h)
        c = (s*.066*h, -.178*h, (.513+gesture*s*.118)*h)
        g.tube(a, b, .067*h, stone, .049*h, 5)
        g.tube(b, c, .046*h, stone, .039*h, 5)


def bell_tower(x, side, h, index):
    """Open parabolic ribs with inclined sound baffles on the two transepts."""
    n = 12 if side<0 else 14
    stone = 'Montjuïc' if side<0 else 'Buff stone'
    b = temple.child(x, side*2.687, name='Nativity • bell towers' if side<0 else 'Passion • bell towers')
    start, end = 3.109, h-1.066
    b.box(0, 0, start*.46, .998, .991, start*.923, stone)
    profile(b, [(2.766, .491), (2.928, .592), (3.009, .568), (3.152, .52)], stone, n)
    ring(b, .61, 2.934, .082, 'Honey stone', n)
    for j in range(4):
        g = spoke(b, .503, j*pi/2)
        for s in (-1, 1):
            g.tube((s*.403, 0, .079), (s*.343, .017, 2.836), .109, stone, .071, 6)
        lancet(g.child(d=-.027, z=.712), .392, .924, .537, .082, 'Honey stone', 'Recess', n=7)
    for j in (1, 3):
        g = spoke(b, .515, j*pi/2, 2.34)
        g.box(0, .031, .083, .399, .374, .188, 'Pale sandstone')
        saint(g.child(d=-.151, z=.147), .512, 'Pink granite', -1 if index%2 else 1)

    def shape(t):
        return .521*(1.-.279*t-.413*t*t)+.019*sin(pi*t)

    rows = 10 if h>7.3 else 9
    profile(b, [(start, .29), (end, .121)], 'Portal shadow', n)
    for k in range(n):
        a = 2*pi*k/n
        pts, faces = [], []
        for j in range(rows+1):
            t = j/rows
            z, r = start+(end-start)*t, shape(t)
            arc = pi*(.326+.164*t)/n
            pts += [radial(r*scale, a+arc*offset, z) for offset, scale in
                    ((-1., .741), (-1., .934), (0., 1.023), (1., .934), (1., .741))]
            if j:
                for l in range(4):
                    v = (j-1)*5+l
                    faces.append((v, v+1, v+6, v+5))
        b.shape(pts, faces, 'Honey stone' if k%4==1 else stone)
    for j in range(rows):
        t = (j+.13)/rows
        z, r = start+t*(end-start), shape(t)*.942
        profile(b, [(z-.036, r*.671), (z-.017, r), (z+.049, r), (z+.103, r*.719)],
                stone, n)
    ring(b, .197, end-.063, .107, 'Pale sandstone', n)
    if side<0:
        for k in range(5):
            a = -.652+k*.326
            z = start+.223+k*.104
            g = spoke(b, shape((z-start)/(end-start)), a, z)
            diamond(g, 0, -.02, 0, .116, .154, 'Gilt mosaic')
    pinnacle(b, end, ('Trencadís • vermilion', 'Trencadís • gold', 'Trencadís • tangerine',
                      'Trencadís • vermilion')[index])


def crossing_lantern(f, base, top, radius, ribs, mat, texture):
    """Fluted lantern vault. Successive rings draw the ribs into their crown."""
    slices = 11
    for k in range(ribs):
        a, b = 2*pi*k/ribs, 2*pi*(k+1)/ribs
        arc = b-a
        pts, fs = [], []
        for j in range(slices+1):
            t = j/slices
            z = base+(top-base)*t
            r = radius*(1.-.161*t-.561*t*t)
            edge = (.036*(1.-t)+.016)*sin(t*pi)
            ring_pts = [(0., 1.077, 0.), (.193, .966, edge), (.497, .937, -edge),
                        (.807, .966, edge), (1., 1.077, 0.)]
            pts.extend(radial(r*m, a+u*arc, z+dz) for u, m, dz in ring_pts)
            if j:
                for l in range(4):
                    idx = (j-1)*5+l
                    fs.append((idx, idx+1, idx+6, idx+5))
        f.shape(pts, fs, mat if k%4 else 'Pink granite')
        for j in range(slices):
            idx = j*5
            a0, c0 = Vector(pts[idx+2]), Vector(pts[idx+7])
            lip = Vector(radial(.038*radius, a+arc*.5))
            left = (Vector(pts[idx+1])+Vector(pts[idx+6]))*.5+lip
            right = (Vector(pts[idx+3])+Vector(pts[idx+8]))*.5+lip
            lo, hi = a0*.906+c0*.094+lip, a0*.094+c0*.906+lip
            pane = texture if (j+2*k)%5 else glass[7]
            f.face([tuple(lo), tuple(right), tuple(hi), tuple(left)], pane)
    ring(f, radius*1.059, base-.058, .114, 'Honey stone', ribs)
    profile(f, [(top-.193, .411*radius), (top-.066, .397*radius), (top, .452*radius),
                (top+.073, .454*radius)], 'Broken tile', ribs)


def christ_cross(f):
    """The arms turn from square to octagonal, with a warm edge on the glass."""
    c = f.child(z=11.194, turn=-17.2, name='Tower of Jesus Christ • four-armed cross')
    for axis, length in (((0, 0, 1), .517), ((0, 0, -1), .885),
                         ((1, 0, 0), .617), ((-1, 0, 0), .617),
                         ((0, 1, 0), .617), ((0, -1, 0), .617)):
        normal = Vector(axis)
        side = Vector((1., 0., 0.)) if axis[2] else Vector((0., 0., 1.))
        up = normal.cross(side)
        vs, fs = [], []
        for i, (v, size) in enumerate(((0., .176), (.417, .134), (.797, .142), (1., .176))):
            for j in range(8):
                t = (j+.54*v)*pi/4
                form = side*cos(t)+up*sin(t)
                vs.append(tuple(normal*v*length+form*(size*(1. if j%2 else 1.107))))
                p, q = i*8+j, i*8+(j+1)%8
                if i:
                    fs.append((p-8, q-8, q, p))
        c.shape(vs, fs, 'Cross of light')
        c.face(vs[-8:], 'Broken tile')
        c.tube(tuple(normal*length), tuple(normal*(length+.011)), .098, 'Polished marble', n=8)


def morning_star(f, r):
    """Stellate the twelve pentagonal faces of a dodecahedron."""
    p = (1.+sqrt(5.))*.5
    pts = [Vector((x, y, z)) for x in (-1., 1.) for y in (-1., 1.) for z in (-1., 1.)]
    axes = []
    for s in (-1., 1.):
        for t in (-1., 1.):
            pts.extend(Vector(v) for v in ((0., s/p, t*p), (t*p, 0., s/p), (s/p, t*p, 0.)))
            axes.extend(Vector(v).normalized() for v in ((0., s*p, t), (t, 0., s*p), (s*p, t, 0.)))
    for normal in axes:
        basis = normal.cross(Vector((1., 1., 1.))).normalized()
        other = normal.cross(basis)
        face = sorted(pts, key=normal.dot, reverse=True)[:5]
        face.sort(key=lambda v: atan2(other.dot(v), basis.dot(v)))
        vs = [tuple(point*.215*r) for point in face]+[tuple(normal*r)]
        f.shape(vs, [(j, (j+1)%5, 5) for j in range(5)], 'Star of Mary')


def towers():
    for i, x in enumerate((-1.815, -.605, .605, 1.815)):
        bell_tower(x, -1, (7.281, 7.91, 7.91, 7.281)[i], i)
        bell_tower(x, 1, (7.328, 7.947, 7.947, 7.328)[i], i)
    center = temple.child(name='Tower of Jesus Christ')
    profile(center, [(3.614, .981), (5.699, .917)], 'Honey stone', 12)
    crossing_lantern(center, 5.682, 10.111, .936, 12, 'Pale sandstone', 'Lantern panes')
    ring(center, .417, 10.113, .132, 'Gilt mosaic', 12)
    profile(center, [(10.209, .373), (10.372, .229), (10.529, .172)], 'Lleida', 12)
    christ_cross(center)
    mary = temple.child(2.863, 0., name='Tower of the Virgin Mary')
    profile(mary, [(3.341, .866), (4.71, .811)], 'Pale sandstone', 14)
    crossing_lantern(mary, 4.668, 8.181, .817, 14, 'Buff stone', 'Lantern panes')
    for j in range(12):
        g = spoke(mary, .339, j*pi/6, 8.149)
        g.tube((0, 0, .026), (0, -.014, .375), .057, 'Broken tile', .008, 5)
    mary.tube((0, 0, 8.134), (0, 0, 8.911), .137, 'Lleida', .074, 9)
    morning_star(mary.child(z=8.974), .456)
    for x in (-1.137, 1.137):
        for d in (-1.124, 1.124):
            f = temple.child(x, d, name='Evangelists • lanterns')
            profile(f, [(3.676, .544), (5.164, .494)], 'Recess', 8)
            for j in range(8):
                g = spoke(f, .496, j*pi/4, 3.781)
                g.tube((0, 0, 0), (0, 0, 1.667), .091, 'Honey stone', .074, 5)
            f.tube((0, 0, 5.749), (-x*.762, -d*.762, 5.749), .112, 'Pale sandstone', n=5)
            crossing_lantern(f, 5.291, 8.167, .563, 8, 'Honey stone', 'Lantern panes')
            f.tube((0, 0, 8.188), (0, 0, 8.687), .173, 'Broken tile', .171, 8)
            f.box(0, -.031, 8.613, .369, .319, .268, 'Polished marble')
            f.lump(0, -.164, 8.839, .191, .216, .191, 'Lleida', n=8, bands=4)
            for side in (-1, 1):
                for j in range(4):
                    f.tube((0, .073, 8.647), (side*(.195+j*.058), .177, 9.201-j*.06),
                           .119, 'Polished marble', .03, 5)


def rose(f, radius, phase=0.):
    f.tube((0, -.031, 0), (0, .058, 0), radius*1.146, 'Pale sandstone', n=24)
    f.tube((0, -.069, 0), (0, -.029, 0), radius, 'Basalt', n=24)
    for j in range(12):
        t = j*pi/6.+phase
        petals = [(radius*r*cos(t+a), -.076, radius*r*sin(t+a))
                  for r, a in ((.139, 0.), (.59, -.218), (.943, 0.), (.59, .218))]
        f.face(petals, glass[(j*5+2)%7])
        f.tube((.271*radius*cos(t), -.09, .271*radius*sin(t)),
               (.952*radius*cos(t), -.09, .952*radius*sin(t)), .012, 'Pale sandstone', n=4)
    f.tube((0, -.107, 0), (0, -.064, 0), radius*.267, 'Broken tile', n=12)
    f.tube((0, -.117, 0), (0, -.096, 0), radius*.211, glass[4], n=10)


def fruit(f, r, variant):
    """Ceramic baskets of citrus, grapes and pomegranates atop the gables."""
    tone = ('Trencadís • grape', 'Trencadís • tangerine', 'Trencadís • vermilion')[variant%3]
    f.tube((0, 0, -.266), (0, 0, 0), .029, 'Pale sandstone', .083, 6)
    for i in range(7):
        a = (i+variant)*2.39996
        x, d = r*.629*cos(a), r*.629*sin(a)
        f.tube((0, 0, -.063), (x*1.721, d*1.721, .057), r*.282, 'Trencadís • lime', .01, 4)
        f.lump(x, d, r*(.185+.115*i), r*.531, r*.531, r*.616, tone if i%3 else 'Gilt mosaic',
               n=5, bands=2)
    f.lump(0, 0, r*1.339, r*.618, r*.623, r*.613, tone, n=5, bands=3)


def stained_lights(f, w, h, seed, warm=True):
    rng = Random(seed)
    tones = (2, 3, 4, 4, 5, 6) if warm else (0, 1, 1, 3, 6, 7)
    lancet(f, w, .62*h, .38*h, .079, 'Buff stone', 'Basalt', n=8)
    for j in range(3):
        sub = f.child((j-1)*w*.299, -.037, .05)
        lancet(sub, w*.219, .427*h, h*(.201 if j==1 else .154),
               .024, 'Honey stone', glass[rng.choice(tones)], n=4)
        diamond(sub, 0, -.017, .323*h, .169*w, .297*h, glass[rng.choice(tones)])
    rose(f.child(d=-.037, z=h*.721), .143*w, .17*seed)


def buttress(foot, height, step, key0):
    h = height
    foot.tube((0, -.067, 0), (0, -.113, h*.517), .116, 'Portico stone', .095, 6)
    foot.tube((0, -.113, h*.464), (0, -.183, h*.892), .116, 'Honey stone', .054, 6)
    for s in (-1, 1):
        foot.tube((0, -.124, h*.541), (s*step*.411, -.082, h*.856),
                  .082, 'Pale sandstone', .039, 5)
        foot.tube((s*.073, -.094, h*.731), (0, -.189, h*.988),
                  .039, 'Buff stone', .017, 5)
    fruit(foot.child(d=-.173, z=h), .117, key0)


def nave():
    body = temple.child(name='Basílica • vaults and clerestory')
    body.box(-.998, 0, 1.142, 7.432, 3.692, 2.289, 'Buff stone')
    body.box(-.927, 0, 1.843, 7.344, 2.294, 3.693, 'Montjuïc')
    body.box(0., 0., 1.906, 4.312, 4.871, 3.819, 'Buff stone')
    body.box(0., 0., 2.316, 3.112, 3.143, 4.646, 'Honey stone')
    # Parabolic vault over the main nave, with its raised ceramic joints.
    barrel = [(-1.202, 3.618), (-1.157, 3.827), (-.812, 4.102), (-.307, 4.249),
              (0., 4.351), (.307, 4.249), (.812, 4.102), (1.157, 3.827), (1.202, 3.618)]
    for j in range(len(barrel)-1):
        body.face([(x, *barrel[j+k]) for x, k in
                   ((-4.611, 0), (2.639, 0), (2.639, 1), (-4.611, 1))], 'Apse roof')
    for j in range(11):
        x = -4.591+.708*j
        body.line([(x, y, z+.026) for y, z in barrel], .044, 'Pale sandstone', n=5)
    for side in (-1, 1):
        g = body.child(-3.442, side*1.857, turn=180. if side>0 else 0.)
        for j in range(3):
            bay = g.child((j-1)*.818)
            stained_lights(bay.child(d=-.047, z=.326), .59, 1.627, 13+j, side<0)
            bay.prism([(-.428, 2.14), (.429, 2.14), (0., 2.721)], -.044, .777, 'Honey stone')
            for s in (-1, 1):
                bay.beam((s*.432, -.079, 2.149), (0., -.091, 2.757),
                         .108, .122, 'Pale sandstone')
            rose(bay.child(d=-.087, z=2.297), .151)
            fruit(bay.child(d=-.138, z=2.879), .137, j)
            buttress(bay.child(-.403, -.051), 2.526, .758, 2+j)
            upper = bay.child(d=.684, z=2.581)
            stained_lights(upper, .612, 1.067, j+26, warm=side<0)
            upper.tube((-.383, 0, -.25), (-.383, .041, 1.161), .093, 'Honey stone', .044, 7)
            upper.tube((0., -.681, -.34), (0., .125, .496), .095, 'Lleida', .051, 5)
            upper.tube((-.383, .021, 1.003), (-.383, .103, 1.666), .125, 'Pale sandstone', .026, 6)
        lamp = g.child(d=-.997, z=.147)
        lamp.light('Nave light', (0, 0, 0), 7.458, .446, 'ffb268', (0, .853, 2.75))

    f = temple.child(-4.761, 0., turn=-90., name='Basílica • south transept')
    outline = [(-1.873, -.039), (1.873, -.039), (1.876, 2.139), (1.177, 3.409),
               (1.122, 3.746), (0, 4.515), (-1.122, 3.746), (-1.177, 3.409), (-1.876, 2.139)]
    f.prism(outline, -.01, .311, 'Buff stone')
    f.prism([(-1.287, 1.216), (1.287, 1.216), (1.093, 3.698), (0., 4.487), (-1.093, 3.698)],
            -.057, .387, 'Honey stone')
    for j in range(-2, 3):
        g = f.child(j*.693, -.104, .044)
        lancet(g, .511, 1.088-abs(j)*.156, .624, .066, 'Pale sandstone',
               'Gaudí bronze' if abs(j)==1 else glass[3], n=8)
        lancet(g.child(d=-.044), .39, .823-abs(j)*.092, .511, .039, 'Buff stone',
               'Oak door' if j else 'Narthex', n=6)
    rose(f.child(d=-.079, z=2.701), .773)
    for side in (-1, 1):
        f.beam((side*1.154, -.183, 3.54), (0, -.19, 4.564), .122, .153, 'Pale sandstone')
        for k in range(3):
            x = side*(.409+.649*k)
            h = (2.151, 3.925, 2.937)[k]
            f.tube((x, -.203, 0), (x*1.032, -.241, .658*h), .131, 'Honey stone', .097, 7)
            f.tube((x*1.032, -.241, .643*h), (x*.974, -.148, h),
                   .121, 'Pale sandstone', .027, 6)
            fruit(f.child(x*.974, -.148, h), .128, k+2)
        f.light('Rose wash', (side*.998, -1.372, .164), 13.554, .763, 'ffb678', (0., 0., 3.139))
    for k in range(3):
        f.box(0., -.337+k*.071, k*.036-.082, 3.618, .156, .064, 'Lleida')


def apse():
    f = temple.child(2.636, name='Basílica • apse and chapels')
    profile(f, [(0., 1.775), (2.185, 1.775), (2.672, 1.153), (3.602, 1.127),
                (3.801, 1.032), (4.391, .731)], 'Honey stone', 24)
    for j in range(9):
        a = (j+.5)*pi/9
        g = spoke(f, 1.764, a)
        lancet(g.child(d=-.032, z=.242), .373, 1.063, .609, .078, 'Pale sandstone',
               glass[(1, 0, 5, 2)[j%4]], n=7)
        buttress(g.child(x=-.298), 2.564, .599, j)
        g.tube((0, -.263, 1.584), (0, .571, 3.123), .072, 'Lleida', .11, 5)
        upper = spoke(f, 1.159, a, 2.721)
        lancet(upper, .267, .543, .351, .043, 'Buff stone', glass[1], n=6)
    for side in (-1, 1):
        g = temple.child(3.446, side*2.449)
        profile(g, [(-.051, .812), (1.647, .812), (1.853, .751)], 'Buff stone', 12)
        ring(g, .844, .149, .086, 'Pale sandstone', 12)
        for k in range(12):
            arch = spoke(g, .831, k*pi/6, .27)
            lancet(arch, .217, .739, .216, .049, 'Pale sandstone', glass[7], n=4)
        crossing_lantern(g, 1.712, 3.011, .778, 12, 'Honey stone', 'Gaudí bronze')
        g.tube((0, 0, 2.987), (0, 0, 3.396), .297, 'Broken tile', .034, 8)
        fruit(g.child(z=3.448), .159, 2)


def portal(f, w, opening, rise, main, rng):
    lancet(f, w, opening, rise, .142, 'Portico stone', 'Portal shadow', n=14)
    g = f.child(d=-.084)
    lancet(g, w*.823, opening*.896, rise*.84, .069, 'Honey stone', 'Shrine', n=12)
    door = g.child(d=-.04)
    lancet(door, w*.673, opening*.74, rise*.426, .054, 'Gaudí bronze',
           'Narthex' if main else glass[4], n=10)
    door.box(0, -.034, opening*.209, w*.649, .041, opening*.418, 'Oak door')
    door.box(0, -.053, opening*.436, .039, .071, opening*.889, 'Gaudí bronze')
    door.box(0, -.041, opening*.699, w*.669, .039, .05, 'Gaudí bronze')
    for k in (-3, -2, -1, 1, 2, 3):
        x = k*w*.091
        door.box(x, -.067, opening*.361, .017, .042, opening*.753, 'Gaudí bronze')
        door.box(x, -.061, opening*.198, w*.066, .017, opening*.306, glass[3])
    for side in (-1, 1):
        # Cascading stones frame the three recesses of the Nativity façade.
        for j in range(10):
            t = j*.102
            x = side*(.5*w+.059)*t
            z = opening+rise*(1.-t**1.47)**.814
            g.lump(x, -.122, z+.108, .111, .143, rng.uniform(.087, .201),
                   rng.choice(('Honey stone', 'Pink granite', 'Montjuïc')), rng, n=6, bands=3)
            g.tube((x, -.154, z+.118), (x+.051*side, -.201, z-rng.uniform(.091, .32)),
                   .088, 'Pale sandstone', .009, 5)
        for j in range(3):
            x = side*(w*.467+.032*j)
            g.tube((x, -.137-j*.044, .024), (x-.056*side, -.104, opening+.224),
                   .067, 'Pink granite' if j==1 else 'Honey stone', .039, 6)
    if main:
        arch = g.child(d=-.264, z=opening+rise-.131)
        arch.box(0, 0, 0, .993, .354, .131, 'Portico stone')
        for j in (-1, 0, 1):
            saint(arch.child(j*.294, -.069, .057), .508 if j else .681, 'Pale sandstone', j*.771)
    f.light('Light from within', (0, -.385, .637), 2.871, .262, 'ffb360', (0, -1.89, -.041))


def nativity():
    rng = Random(868)
    f = temple.child(d=-3.359, name='Nativity • portals of faith, hope and charity')
    f.box(0, .364, 1.059, 4.539, .579, 2.124, 'Portico stone')
    for k in (-1, 0, 1):
        w = 1.312 if k==0 else .987
        g = f.child(x=k*1.437, d=-.121)
        crest = 3.431 if k==0 else 2.58
        g.prism([(-.749, 1.568), (.749, 1.568), (.682, crest-.822), (0., crest),
                 (-.682, crest-.822)], .081, .471, 'Montjuïc')
        portal(g, w, 1.109 if not k else .966, 1.012 if not k else .763, not k, rng)
        for side in (-1, 1):
            branch = [(side*.716, -.134, 1.361), (side*.597, -.251, crest-.713),
                      (side*.354, -.283, crest-.397), (0., -.264, crest)]
            g.line(branch, .097, 'Honey stone', 6)
            for j in range(5):
                t = j*.199
                low, high = branch[1], branch[3]
                at = tuple(a*(1.-t)+b*t for a, b in zip(low, high))
                g.lump(*at, .128, .143, .159, 'Pale sandstone', rng, n=5, bands=3)
        if k:
            saint(g.child(d=-.314, z=1.763), .516, 'Lleida', k)
            tiled_flower(g.child(d=-.297, z=2.446), .134, 'Gilt mosaic')
    for s in (-1, 1):
        for x, h in ((.756, 2.461), (2.112, 2.229)):
            g = f.child(x*s, -.549)
            g.tube((0, 0, 0), (0, .162, h*.62), .136, 'Montjuïc', .079, 8)
            for side in (-1, 1):
                g.tube((0, .162, h*.542), (side*.301, .329, h), .095, 'Honey stone', .041, 6)
            g.lump(0, .161, 1.226, .159, .151, .211, 'Buff stone', rng, n=7, bands=3)
        f.light('Nativity flood', (s*1.858, -1.643, .271), 16.616, .682, 'ffb56f',
                (s*.976, .018, 2.963))
    tree = f.child(d=-.241, z=3.166)
    for j in range(7):
        r = .243-j*.021
        tree.lump(0., 0., .171*j, r, r*.75, .261, 'Cypress', rng, n=7, bands=3)
        for s in (-1, 1):
            tree.lump(s*r*.776, -r*.626, .139*j, .061, .044, .026, 'Lleida', n=5, bands=2)
    tree.box(0, 0, 1.246, .055, .059, .369, 'Gilt mosaic')
    tree.box(0, 0, 1.279, .239, .044, .049, 'Gilt mosaic')
    for j in range(4):
        f.box(0, -1.115+.123*j, -.109+.03*j, 4.473-.123*j, 1.142, .051, 'Pale sandstone')


def passion():
    f = temple.child(d=3.299, turn=180., name='Passion • narthex')
    f.box(0, .211, .72, 4.576, .632, 1.456, 'Vault')
    f.prism([(-2.261, 1.339), (2.261, 1.339), (0., 3.382)], -.223, .692, 'Buff stone')
    for i in (-1, 0, 1):
        f.box(1.364*i, -.131, .532, .906, .119, 1.069, 'Gaudí bronze')
    for side in (-1, 1):
        for k in range(3):
            x = side*(.473+.842*k)
            f.tube((x, -.731, 0), (x*.862, -.303, 1.719), .123, 'Lleida', .054, 6)
        for k in range(9):
            x = side*(.131+.247*k)
            f.tube((x, -.279, 2.72-.544*abs(x)), (x*.948, -.367, 3.317-.676*abs(x)),
                   .058, 'Pale sandstone', .042, 5)
        f.beam((side*2.293, -.292, 1.771), (0, -.351, 3.348), .109, .137, 'Lleida')


def basilica():
    towers()
    nave()
    apse()
    nativity()
    passion()
    for side in (-1, 1):
        temple.light('Illuminated towers', (2.913*side, -4.831, 3.561), 27.418, 1.116, 'ffd097',
                     (1.403*side, -2.682, 5.691))
        temple.light('Crossing floodlight', (2.361*side, -.783, 5.013), 24.117, .851, 'ffcc95',
                     (.461*side, 0., 8.177))
    temple.light('Altar', (0., 3.667, 3.847), 17.39, .812, 'ffcc76', (-.171, 2.456, 5.764))
    for eye, focus_at, power, hue in (
            ((-2.169, -4.44, 7.179), (0., 0., 8.82), 45.33, 'ffcd85'),
            ((2.939, -3.779, 6.391), (2.772, 0., 8.136), 18.719, 'ffcb8a'),
            ((-.125, -5.615, 3.734), (0., -2.759, 5.813), 23.18, 'ffd492'),
            ((-4.279, .584, 2.281), (-1.557, 1.973, 5.892), 34.73, 'ffbe79'),
            ((3.936, -1.626, 4.141), (1.012, .071, 6.263), 16.71, 'ffbd77')):
        ob = lamp('Evening illumination', temple.p(*eye), power, 1.325, hue, temple.p(*focus_at))
        for frame, phase in moments:
            dimmer = {'day': 0., 'dawn': .51, 'evening': .269, 'dusk': .841, 'night': 1.}[phase]
            key(ob.data, 'energy', power*dimmer, frame)


sea_level = -9.153
crest = 7.65


def street_level(d):
    return max(sea_level+.17, -.159*(d-crest)) if d>crest else 0.


def regatta(boat, wake, s, colour):
    """A full asymmetric kite, with the sheet trailing to the cockpit."""
    boat.prism([(x*s, z*s) for x, z in ((-.585, -.052), (.463, -.052), (.759, .152),
                                        (-.676, .127))], -.131*s, .262*s, 'White hull')
    boat.box(-.077*s, 0., .166*s, .481*s, .193*s, .115*s, 'Vela • edge')
    boat.box(-.104*s, -.09*s, .182*s, .337*s, .031*s, .043*s, 'Vela • mirror')
    boat.tube((0, 0, .141*s), (0, 0, 1.885*s), .018*s, 'Sail battens', n=5)
    boat.lump(0, 0, 1.898*s, .041*s, .041*s, .052*s, 'Marina lamps', n=5, bands=2)
    boat.face([(-.658*s, .142*s, .276*s), (-.042*s, 0., .239*s),
               (-.042*s, 0., 1.793*s), (-.213*s, .065*s, 1.607*s)], 'Sailcloth')

    def kite(u, v):
        # Bow the luff away from the mast and the middle panel towards us.
        belly = sin(pi*v)
        return ((.074+(.679*u+.097)*(1-v)+(.152+.308*u)*belly)*s,
                (-.124-.278*sin(pi*u))*(1-v+.47*belly)*s,
                (.358+1.391*v-.112*u*(1-v))*s)

    for j in range(8):
        mat = 'Sailcloth' if j in (2, 6) else 'Spinnaker • '+colour
        for i in range(4):
            points = [kite(i/4, j/8), kite((i+1)/4, j/8), kite((i+1)/4, (j+1)/8)]
            if j < 7:
                points.append(kite(i/4, (j+1)/8))
            boat.face(points, mat)
    boat.tube(kite(0., 0.), (-.473*s, -.13*s, .106*s), .008*s, 'Sail battens', n=4)
    for side in (-1, 1):
        for a, b in ((0., .43), (.49, 1.13), (1.32, 1.76), (1.94, 2.15)):
            def crest(t, w):
                return (.51-t)*s, side*(.109+.153*t+w)*s, .029
            wake.face([crest(a, 0.), crest(b, 0.), crest(b, .039), crest(a, .064)], 'Sea foam')


def coastline():
    # Give the sea, the beach and the breakwaters their own depth.
    # A distant backdrop opens a second channel behind the last houses.
    # A vertex row at the change of grade keeps the pavement and the
    # carriageway parallel across the entire block.
    rows = sorted([*range(-86, 65, 2), crest])
    grid_mesh('Road bed', 42, len(rows)-1,
              lambda i, j: xyz((i-21)*3., rows[j], street_level(rows[j])), 'Diagonal')
    nt = surface('Mediterranean', '637fa7', .532, .217).node_tree
    bs = nt.nodes['Principled BSDF']
    nt.links.remove(nt.nodes['Material Output'].inputs['Surface'].links[0])
    coord = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']

    product = nt.nodes.new('ShaderNodeVectorMath')
    product.operation = 'DOT_PRODUCT'
    product.inputs[1].default_value = xyz(0., 1., 0.)
    nt.links.new(coord, product.inputs[0])
    depth = nt.nodes.new('ShaderNodeMapRange')
    depth.inputs['From Min'].default_value = 61.
    depth.inputs['From Max'].default_value = 93.
    nt.links.new(product.outputs['Value'], depth.inputs[0])
    blend = nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(depth.outputs[0], blend.inputs[0])
    colors = {'dawn': ('597ba1', '8da8cf'), 'day': ('2479a2', '609dd1'),
              'evening': ('477e9e', '899dc2'), 'dusk': ('35466b', '59608c'),
              'night': ('15233b', '253b60')}
    for frame, phase in moments:
        for j, tone in enumerate(colors[phase]):
            key(blend.inputs[j+1], 'default_value', color(tone), frame)
    light = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(blend.outputs[0], light.inputs[0])
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = .723
    nt.links.new(bs.outputs[0], mix.inputs[1])
    nt.links.new(light.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    def water_surface(i, j):
        # Let the ripples diminish to a level horizon.
        wave = .013*sin(2.215*j+.351*i)+.004*cos(i*.711-j*.415)
        return xyz((i-179.5)*.341, 61.49+j*.477, sea_level+wave*min(1., (65-j)/7.))

    grid_mesh('Mediterranean', 359, 65, water_surface, 'Mediterranean')
    grid_mesh('Barceloneta beach', 238, 8,
              lambda i, j: xyz((i-119)*.47, 63.58+j*(.354+.081*sin(.179*i)+.053*cos(.481*i)),
                               sea_level+.132-.021*j), 'Beach')
    harbour = Frame('Port • molls', 0., 64.31, sea_level)
    rng = Random(583)
    for k, x in enumerate((-42., -24.69, -16.27, -6.31, -1.58, 4.84, 19.776, 26.21, 39.83)):
        pier = harbour.child(x, rng.uniform(-.51, .11), turn=rng.uniform(-29., 27.))
        length = rng.uniform(3.13, 5.38)
        pier.box(0, length*.5, .067, .487, length, .184, 'Grey quay')
        pier.box(.73, length-.122, .057, 1.816, .39, .143, 'Grey quay')
        for j in range(7):
            pier.lump(-.196, length*(j/7.+.059), .051, .236, .429, .163, 'Breakwater',
                      rng, n=6, bands=2)
        pier.tube((0, length, .106), (0, length, .511), .047, 'Sail battens', n=5)
        pier.lump(0, length, .569, .081, .077, .101, 'Port lamps' if k%2 else 'Marina lamps',
                  n=5, bands=2)
    for i, (x, d, scale) in enumerate(((-38.61, 75.14, 1.146), (-27.62, 72.8, .906),
            (-22.18, 73.1, .743), (-17.142, 77.3, .813), (-10.27, 72.641, .863),
            (-3.123, 69.366, .568), (3.313, 70.458, .869), (9.43, 75.76, .531),
            (17.177, 73.238, 1.175), (25.37, 76.65, .833), (27.144, 74.908, .678),
            (33.88, 71.83, 1.16), (42.39, 73.539, .847))):
        g = Frame('Port • white sails', x, d+7.131, sea_level+.025, (-1)**i*13.3)
        g.prism([(u*scale, v*scale) for u, v in ((-.369, .021), (.299, .021), (.453, .143),
                                                 (-.454, .123))], -.101*scale, .212*scale, 'White hull')
        g.tube((0, 0, .084*scale), (0, 0, 1.091*scale), .018*scale, 'Sail battens', n=5)
        g.face([(-.436*scale, 0, .166*scale), (-.037*scale, 0, .166*scale),
                (-.037*scale, 0., 1.036*scale)], 'Sailcloth')
        g.face([(.041*scale, 0., .162*scale), (.317*scale, .039*scale, .162*scale),
                (.041*scale, 0., .893*scale)], 'Sailcloth')
    ripples = harbour.child(name='Sea glints')
    for x, d, turn, scale, fabric in ((-25.2, 8.7, 16., 1.03, 'blue'),
                                      (-15.43, 10.9, 10., .88, 'saffron'),
                                      (-8.82, 7.3, 17., 1.14, 'red'),
                                      (-5.64, 8.5, 12., .92, 'blue'),
                                      (5.39, 10.5, 9., 1.08, 'saffron'),
                                      (8.03, 7.1, 14., .86, 'red'),
                                      (21.13, 13.4, 9., 1.16, 'red'),
                                      (24.09, 11.3, 16., .94, 'saffron')):
        regatta(harbour.child(x, d, turn=turn, name='Port • regatta'),
                ripples.child(x, d, turn=turn), scale, fabric)
    for i in range(421):
        x, d = rng.uniform(-44., 44.), rng.uniform(5.84, 27.56)
        a = rng.uniform(.127, .681)
        ripples.face([(x, d, .021), (x+a, d+.049, .021), (x+.11, d+.076, .021)], 'Sea foam')
    # Carry a path of light down from the sun in both directions. Project
    # its screen x back onto the receding sea at the depth of each wave.
    for side, name, gains in ((1, 'Sunset glints', {'evening': .51, 'dusk': .16}),
                              (-1, 'Sunrise glints', {'dawn': .39})):
        glint = surface(name, 'f8dbbd', .731).node_tree
        output = glint.nodes['Material Output'].inputs['Surface']
        glint.links.remove(output.links[0])
        flash = glint.nodes.new('ShaderNodeEmission')
        flash.inputs[0].default_value = color('ffd8a3')
        flash.inputs[1].default_value = 1.71
        mix = glint.nodes.new('ShaderNodeMixShader')
        glint.links.new(glint.nodes.new('ShaderNodeBsdfTransparent').outputs[0], mix.inputs[1])
        glint.links.new(flash.outputs[0], mix.inputs[2])
        glint.links.new(mix.outputs[0], output)
        for frame, phase in moments:
            key(mix.inputs[0], 'default_value', gains.get(phase, 0.), frame)
        # Slight camber keeps crossing ribbons off the same plane.
        for i in range(154):
            d = rng.uniform(7.113, 28.17)
            depth = distance+(64.31+d)*cos(angle)+(target-sea_level)*sin(angle)
            x = rng.gauss(side*sky_plan.sun_x*depth/focus, 1.227-d*.026)
            w = rng.uniform(.107, .813)
            z = .036+.007*sin(i*2.4)
            ripples.face([(x-w, d, z), (x+w, d+.051, z),
                          (x+w*.447, d+.165, z+.004), (x-w*.762, d+.097, z+.004)], name)


glories = -11.303, 45.361


def torre_glories():
    f = Frame('Torre Glòries', *glories, street_level(glories[1]), 15.179)
    rng = Random(1473)
    n, steps = 33, 49

    def point(i, j):
        t = j/steps
        r = 1.051*max(.001, 1.-t**4.53)**.512
        x, d, z = radial(r, 2*pi*i/n, 6.513*t)
        return x-.131*t, d*.853, z*1.211

    for j in range(steps):
        for i in range(n):
            q = rng.random()
            mat = 'Glòries %d' % rng.choice((0, 1, 1, 1, 2, 3) if j>21 else (0, 1, 3, 4, 5, 6))
            if q<.033 and j%2==0:
                mat = 'Marina lamps'
            f.face([point(i, j), point(i+1, j), point(i+1, j+1), point(i, j+1)], mat)
    profile(f, [(-.373, 1.024), (.652, 1.034)], 'Glòries 3', 16)
    f.lump(-.131, 0, 7.839, .131, .132, .079, 'Glòries 2', n=10, bands=3)


def vela():
    f = Frame('Vela at the port', 11.391, 67.278, sea_level, 11.062)
    f.box(0., -.581, .084, 4.061, 3.982, .216, 'Grey quay')
    f.box(0., -.453, .354, 2.811, 1.291, .387, 'Vela • edge')
    f.box(.145, -.311, .543, 2.173, 1.217, .496, 'Vela • mirror')

    def contour(t):
        return 1.048-2.692*sqrt(1.-t*t), .812+3.697*t

    for i in range(23):
        x0, z0 = contour(i/23.)
        x1, z1 = contour((i+1)/23.)
        f.prism([(x0, z0), (1.151, z0), (1.151, z1), (x1, z1)], -.701, .829,
                'Vela • mirror' if i%3 else 'Vela • windows')
        f.beam((x0, -.719, z0), (x1, -.719, z1), .083, .122, 'Vela • edge')
        f.beam((x0+.062, -.756, z0), (1.151, -.756, z0), .02, .016, 'Vela • reflection')
    f.box(1.16, -.304, 2.602, .093, 1.069, 4.005, 'Vela • edge')
    f.box(.881, -.342, 2.471, .137, .973, 3.554, 'Vela • edge')



def terrassa(name, tone, shade):
    """Run the courses along the eaves on pitched roofs and the grid on flat terraces."""
    mat = surface(name, tone, .632, texture=(shade, (13., 13., 4.), .009))
    nt = mat.node_tree
    add, link = nt.nodes.new, nt.links.new
    geo = add('ShaderNodeNewGeometry')
    normal, position = geo.outputs['True Normal'], geo.outputs['Position']

    def vector(op, a, b=None):
        node = add('ShaderNodeVectorMath')
        node.operation = op
        link(a, node.inputs[0])
        if isinstance(b, (tuple, Vector)):
            node.inputs[1].default_value = b
        elif b is not None:
            link(b, node.inputs[1])
        return node.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH') else 'Vector']

    along = vector('CROSS_PRODUCT', normal, (0., 0., 1.))
    flat = add('ShaderNodeMath')
    flat.operation = 'LESS_THAN'
    link(vector('LENGTH', along), flat.inputs[0])
    flat.inputs[1].default_value = .002
    # A horizontal terrace has no slope from which to infer the eaves.
    axis = add('ShaderNodeVectorMath')
    axis.operation = 'SCALE'
    axis.inputs[0].default_value = xyz(ct, st, 0)
    link(flat.outputs[0], axis.inputs['Scale'])
    along = vector('NORMALIZE', vector('ADD', along, axis.outputs[0]))
    uv = add('ShaderNodeCombineXYZ')
    link(vector('DOT_PRODUCT', position, along), uv.inputs[0])
    link(vector('DOT_PRODUCT', position, vector('CROSS_PRODUCT', normal, along)), uv.inputs[1])
    tile = add('ShaderNodeTexBrick')
    link(uv.outputs[0], tile.inputs[0])
    for key, value in (('Color1', color(tone)), ('Color2', color(shade)), ('Mortar', color('744637')),
                       ('Scale', 1.), ('Brick Width', .161), ('Row Height', .112),
                       ('Mortar Size', .005), ('Mortar Smooth', .674)):
        tile.inputs[key].default_value = value
    bs = nt.nodes['Principled BSDF']
    clay = add('ShaderNodeMixRGB')
    clay.inputs[0].default_value = .483
    link(bs.inputs['Base Color'].links[0].from_socket, clay.inputs[1])
    link(tile.outputs['Color'], clay.inputs[2])
    link(clay.outputs[0], bs.inputs['Base Color'])
    joint = add('ShaderNodeBump')
    joint.invert = True
    joint.inputs['Strength'].default_value = .292
    joint.inputs['Distance'].default_value = .005
    link(tile.outputs['Fac'], joint.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket, joint.inputs['Normal'])
    link(joint.outputs[0], bs.inputs['Normal'])


plasters = []
tiles = []
shutters = []
city_panes = []
district = []
for j, (tone, shadow) in enumerate((
        ('ffe8c1', 'c7976b'), ('eabb8f', 'ba835a'), ('efae7e', 'a45e40'),
        ('db9459', 'ae6030'), ('e2b47f', 'bd8258'), ('dda08a', 'b26454'),
        ('fcf1da', 'd7bfac'), ('f4d3ae', 'aa8466'), ('c39a85', '926354'),
        ('e2d9c6', 'ad957b'), ('c5bf99', '8a8469'), ('c5724b', '84412f'))):
    plasters.append('Stucco %d' % j)
    surface(plasters[-1], tone, .733, texture=(shadow, (6., 8., 9.), .008))
for j, (tone, shadow) in enumerate((
        ('e89061', 'b55936'), ('df7943', '8d3926'), ('ce7749', '873824'),
        ('b94d2e', '843944'), ('bf7453', '7f4639'), ('eea46d', 'b4643c'),
        ('b68d71', '836554'), ('c18a6a', '94614b'), ('bba18c', '8f7364'))):
    tiles.append('Terrassa %d' % j)
    terrassa(tiles[-1], tone, shadow)
for j, tone in enumerate(('435438', '66382d', '39424a', '36372f', '8a5747')):
    shutters.append('Persiana %d' % j)
    surface(shutters[-1], tone, .662)
for j, (tone, bulb, value) in enumerate((
        ('263441', '533932', 0.), ('412b2e', '784230', .063), ('3d3e3c', 'fbbf87', .241),
        ('323944', 'ffcd7e', 1.824), ('4a3632', 'ffa242', .824), ('475358', 'f69649', .113),
        ('364756', 'ffcb8a', .489), ('42434a', 'ff9b31', 1.34))):
    city_panes.append('Eixample %d' % j)
    mat = surface(city_panes[-1], tone, .318, .254)
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(bulb)
    for frame, phase in moments:
        level = {'dawn': .642, 'day': .025, 'evening': .71, 'dusk': .974, 'night': 1.113}[phase]
        key(bs.inputs['Emission Strength'], 'default_value', level*value, frame)
for keyname, tone in (('Stone trim', 'f2d9b9'), ('Chalk', 'fff5d5'), ('Parapet', 'ceb194'),
                      ('Rod iron', '2d2636'), ('Roof ventilator', '758698'), ('Tile ridge', 'cc7243'),
                      ('Historic roofs', '539184'), ('Canvas red', 'a5362b'), ('Canvas green', '247564'),
                      ('City pavements', 'bda994'), ('Market paving', 'ebd7bc'), ('Facing', 'b59878'),
                      ('Plant pots', 'aa4f2a'), ('Courtyard garden', '5b762f')):
    surface(keyname, tone, .602)
    district.append(keyname)
haze(plasters+tiles+shutters+city_panes+district, 4., 54., .451)

surface('Plane bark', '836245', .794, texture=('3d3028', (12., 12., 4.), .021))
surface('Palm bark', '966545', .751, texture=('554334', (6., 6., 18.), .028))
surface('Summer lawns', '95a449', .799, texture=('4c6c20', (3., 4., 7.), .022))
surface('Garden walk', 'e9c38b', .69, texture=('c49567', (4., 4., 8.), .012))
surface('Sage hedge', '536a27', texture=('203a18', (9., 7., 11.), .028))
surface('Blossom', 'e85b73')
surface('Rose', 'a92552')
surface('Marigold', 'ffa82c')
surface('Lantern globe', 'ffe4a0', .268, glow=6.131)
surface('Road paint', 'deded1', .661)
surface('Yellow cab', 'f0ac25', .267, .321)
surface('Bus red', 'ca2630', .329, .28)
surface('Carbon', '212735', .277, .297)
surface('Sunroof', '293747', .173, .352)
surface('Bus roof', 'e3e3dd', .397, .169)
surface('Silver paint', 'a5b0b8', .285, .421)
surface('Running lights', 'fff0ca', .289, glow=4.39)
surface('Rear lights', 'f92618', .239, glow=2.193)
for names, tones in (
        ('Plane', ('23432c', '426128', '63812a', '91a637', 'b1b640', 'c2c746')),
        ('Palm', ('1d3932', '255339', '33633a', '557c2b', '819536', 'a3a947'))):
    materials = []
    for i, tone in enumerate(tones):
        name = '%s leaf %d' % (names, i)
        foliage(name, tone, (tones[max(0, i-1)], (12., 15., 13.), .031))
        materials.append(name)
    haze(materials, 6., 59., .383)


def ground_quad(f, x, d, z, w, length, mat):
    f.face([(x+i*w, d+j*length, z) for i, j in
            ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], mat)


def wall_quad(f, x, d, z, w, h, mat):
    f.face([(x+i*w, d, z+j*h) for i, j in
            ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], mat)


def octagon(a, c):
    b = a-c
    return [(-b, -a), (b, -a), (a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b)]


def split_at_crest(d, points):
    """Split the paving where the flat streets start to descend to the sea."""
    before, after = [], []
    u, v = points[-1]
    a = d+st*u+ct*v-crest
    for x, y in points:
        b = d+st*x+ct*y-crest
        if a*b < 0:
            t = a/(a-b)
            seam = (u+t*(x-u), v+t*(y-v))
            before.append(seam)
            after.append(seam)
        if b <= 0:
            before.append((x, y))
        if b >= 0:
            after.append((x, y))
        u, v, a = x, y, b
    return [side for side in (before, after) if len(side) >= 3]


def paving(f, d, points, tone, level):
    for side in split_at_crest(d, points):
        f.face([(u, v, street_level(d+u*st+v*ct)+level) for u, v in side], tone)


def street_block(x, d, park=False):
    g = Frame('Hand-laid limestone paving', x, d, 0., turn)
    outline = octagon(block*.5+.339, chamfer+.186)
    for side in split_at_crest(d, outline):
        ring = [(u, v, street_level(d+st*u+ct*v)+.063) for u, v in side]
        g.face(ring, 'Market paving' if park else 'City pavements')
        for a, b in zip(ring, ring[1:]+ring[:1]):
            # Only the outer edges of the block have kerbs.
            if abs((a[0]-b[0])*st+(a[1]-b[1])*ct) < .00001:
                continue
            g.face([(a[0], a[1], a[2]-.135), (b[0], b[1], b[2]-.135), b, a], 'Stone trim')


def house_front(f, w, h, floors, rng, trim, detail):
    count = max(3, round(w/.364))
    span = w/count
    step = h/floors
    width, high = min(.197, span*.447), step*.563
    shutter = rng.choice(shutters)
    canopy = rng.choice(('Canvas red', 'Canvas green', 'Chalk', 'Canvas green'))
    shades = (0, 0, 0, 1, 1, 1, 2, 3, 4, 5, 5, 5, 6, 7)
    for j in range(floors):
        z = (j+.437)*step
        for i in range(count):
            x = (i+.5)*span-w/2.
            width0, high0 = (span*.706, step*.742) if j==0 and detail else (width, high)
            mat = city_panes[rng.choice(shades)]
            if detail>1:
                wall_quad(f, x, -.011, z, width0+.037, high0+.053, trim)
            wall_quad(f, x, -.02, z, width0, high0, mat)
            if detail and j:
                if (i+j)%3==0:
                    wall_quad(f, x, -.029, z+high*.266, width0+.007, high*.462, shutter)
                elif detail>1:
                    wall_quad(f, x, -.029, z, .013, high0, trim)
                    wall_quad(f, x, -.028, z+high*.197, width, .013, trim)
            if j==0 and i%2 and detail>1:
                f.face([(x-span*.445, -.113, step*.682), (x+span*.445, -.113, step*.682),
                        (x+span*.445, 0., step*.896), (x-span*.445, 0., step*.896)], canopy)
        if detail and j in (1, floors-1) and (detail>1 or rng.random()<.474):
            low = z-high*.482
            f.box(0, -.05, low-.013, w-.097, .108, .027, trim)
            wall_quad(f, 0., -.107, low+.069, w-.119, .021, 'Rod iron')
            for k in range(count*2):
                wall_quad(f, (k+.5)*span*.5-w/2., -.107, low+.036, .013, .084, 'Rod iron')
        if detail and j==0:
            f.box(0., -.017, step*.952, w-.017, .039, .029, trim)


def roofscape(f, w, h, depth, skew, ratio, rng, detail):
    g = f.child(z=h)
    tile = rng.choice(tiles)
    a, b = .5*w, .5*w*ratio
    edge = [(-a, 0., 0.), (a, 0., 0.), (skew+b, depth, 0.), (skew-b, depth, 0.)]
    g.face(edge, tile)
    trim = rng.choice(('Chalk', 'Stone trim', 'Parapet'))
    g.box(0, -.006, -.017, w+.017, .074, .053, trim)
    if rng.random()<.357:
        height = rng.uniform(.185, .349)
        z = depth*.421
        ridge = [(skew*.421-a*.517, z, height), (skew*.421+a*.517, z, height)]
        g.shape(edge+ridge, [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)],
                rng.choice(tiles[:5]))
        if detail:
            g.tube(*ridge, .034, 'Tile ridge', n=5)
        if rng.random()<.68:
            g.box(skew*.5+a*.291, z, height*.6, .142, .146, height+.226, trim)
    else:
        g.box(0, .017, .047, w-.007, .044, .105, trim)
        if rng.random()<.783:
            v = rng.uniform(.478, .601)
            u = v*skew+rng.uniform(-.094, .094)*a
            k = g.child(u, depth*v)
            rise = rng.uniform(.181, .391)
            k.box(0, 0, rise*.5, w*.38, depth*.226, rise, rng.choice(plasters[:7]))
            k.box(0, 0, rise, w*.387, depth*.241, .051, rng.choice(tiles[:6]))
            if detail:
                wall_quad(k, -.029, -depth*.118, rise*.437, .131, .182, rng.choice(shutters))
                for j in range(rng.choice((0, 0, 1, 2))):
                    k.box(-.127+.248*j, 0, rise+.107, .112, .11, .193, 'Stone trim')
                    k.box(-.127+.248*j, 0, rise+.193, .146, .163, .052, 'Tile ridge')
        if detail:
            g.box(skew, depth-.026, .036, w*ratio, .051, .072, 'Parapet')
            # Stand the low coping just inside its parcel. The boundary
            # itself is also the next house's wall on a stepped terrace.
            dx = skew+b-a
            def curb(v, inset, z):
                return (a+dx*v/depth-inset, v, z)
            coping = [curb(v, t, z) for z in (0., .126)
                      for v,t in ((.036,.058),(.036,.01),(depth-.049,.01),(depth-.049,.058))]
            g.shape(coping, [(j,(j+1)%4,4+(j+1)%4,j+4) for j in range(4)]+[(4,5,6,7)], trim)
            if detail>1 and rng.random()<.421:
                cloth = rng.choice(('Canvas green', 'Canvas red', 'Chalk'))
                # Leave a clear bay between the awning and stair enclosure.
                t = g.child(skew*.18+a*.267, depth*.18)
                for s in (-1, 1):
                    for y in (-.249, .269):
                        t.tube((s*.241, y, 0), (s*.241, y, .234), .011, 'Rod iron', n=4)
                    t.box(s*.241, .01, .233, .019, .56, .018, 'Rod iron')
                for k in range(5):
                    ground_quad(t, (k-2)*.12, .01, .247, .118, .571, cloth if k%2 else 'Chalk')
            elif rng.random()<.276:
                g.box(skew*.213-a*.399, depth*.213, .066, .211, .264, .126, 'Roof ventilator')
    if detail and rng.random()<.231:
        pole = g.child(skew*.801, .801*depth)
        pole.tube((0, 0, 0), (0, 0, .573), .012, 'Rod iron', n=4)
        for j in range(3):
            pole.box(0., 0., .447+j*.054, .167, .012, .014, 'Rod iron')


def modernisme(f, height, rng):
    crown = f.child(d=.326, z=height, name='Eixample • corner miradors')
    profile(crown, [(-.473, .461), (.043, .434), (.079, .496), (.127, .473),
                    (.208, .421), (.526, .421)], 'Stone trim', 10)
    for k in range(10):
        pane = spoke(crown, .42, k*pi/5.)
        wall_quad(pane, 0, -.018, .329, .146, .247, rng.choice(city_panes))
        pane.box(-.126, -.01, .353, .046, .04, .381, 'Chalk')
    roof = rng.choice(('Historic roofs', 'Tile ridge', 'Gaudí bronze'))
    profile(crown, [(.483, .471), (.569, .464), (.691, .413), (.859, .217),
                    (1.011, .089), (1.153, .021)], roof, 16)
    crown.lump(0, 0, 1.101, .052, .054, .081, 'Gilt mosaic', n=5, bands=3)


def eixample(x, d, seed):
    """Build the eight street fronts around an open court, parcel by parcel."""
    rng = Random(seed)
    detail = (2 if abs(d)<25. and abs(x)<22. else
              1 if d<29. and abs(x)<32. else 0)
    base = Frame('Eixample • terraces' if detail else 'Eixample • outer blocks', x, d, 0., turn)
    half = block*.5
    lot = octagon(half, chamfer)
    ratio = rng.uniform(.462, .611)
    mean = rng.uniform(1.584, 2.291) if d<39. else rng.uniform(1.279, 2.063)
    for k, ((u0, v0), (u1, v1)) in enumerate(zip(lot, lot[1:]+lot[:1])):
        length = sqrt((u1-u0)**2+(v1-v0)**2)
        nx, nd = (u1-u0)/length, (v1-v0)/length
        ux, vd = (u0+u1)/2, (v0+v1)/2
        depth = sqrt(ux*ux+vd*vd)*(1.-ratio)
        face = base.child(ux, vd, turn=k*45.)
        visible = cos(radians(turn+k*45.))>-.192
        divisions = 1 if k%2 else rng.choice((3, 3, 4))
        limits = [0.]+[(i+rng.uniform(-.142, .143))*length/divisions for i in range(1, divisions)]+[length]
        for left, right in zip(limits, limits[1:]):
            w = right-left
            t = (left+right-length)*.5
            floor = street_level(d+st*(ux+nx*t)+ct*(vd+nd*t))+.062
            f = face.child(t, z=floor)
            h = mean+rng.uniform(-.226, .281)
            floors = max(4, round(h/.328))
            skew = t*(ratio-1.)
            outline = [(-w*.5, 0.), (w*.5, 0.), (skew+w*.5*ratio, depth), (skew-w*.5*ratio, depth)]
            wall = rng.choice(plasters)
            f.shape([(a, b, z) for z in (-.747, h) for a, b in outline],
                    [(j, (j+1)%4, 4+(j+1)%4, j+4) for j in range(4)], wall)
            if visible:
                house_front(f, w, h, floors, rng, 'Stone trim', detail)
            elif detail:
                rear = f.child(skew, depth, turn=180.)
                house_front(rear, w*ratio, h, floors, rng, 'Parapet', 0)
            roofscape(f, w, h, depth, skew, ratio, rng, detail)
            if detail and k%2 and visible and rng.random()<.156:
                modernisme(f, h, rng)
    garden = octagon(half*ratio+.012, chamfer*ratio)
    paving(base, d, garden, 'Courtyard garden', .079)


waterfront = Plots()


def neighborhood():
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, d = origin[0]+spacing*(i*ct-j*st), origin[1]+spacing*(j*ct+i*st)
            if d<-78. or d>57. or abs(x)>max(26., 39.+.173*d):
                continue
            park = (i==0 and abs(j)<=1) or (i==1 and j==4)
            street_block(x, d, park)
            if park:
                if i or j:
                    garden(x, d, 1378+37*j, i==0 and j<0)
            elif d>44.:
                harbourside(x, d, 489+33*i+7*j)
            else:
                eixample(x, d, 5197+103*i+11*j)
                street_trees(x, d, 2100+313*i+23*j)

    # At the old port the grid breaks up into lower roofs along the seafront.
    rng = Random(649)
    x = -52.
    while x<52.:
        w = rng.uniform(.913, 2.68)
        d = rng.uniform(58.641, 61.924)
        h = rng.uniform(.827, 1.534)
        if abs(x)<5.771:
            h *= .714
        elif rng.random()<.127 and abs(x)>15.:
            h += rng.uniform(.616, 1.397)
        # Measure the rotated footprint at its centre. Where a chamfered
        # block reaches the harbour, step the row back towards the beach.
        bearing = rng.uniform(-12., 12.)
        a = radians(bearing)
        size = (w-1.71*abs(sin(a)))/cos(a)-.04
        if size > .56:
            for j in range(10):
                mid = d+.834+j*.347
                if mid+.86*cos(a)+size*.5*abs(sin(a))>63.92:
                    break
                if waterfront.reserve(x+w*.5, mid, size+.087, 1.753, a):
                    centre = Frame('Poblenou • port buildings', x+w*.5, mid, street_level(mid), bearing)
                    f = centre.child(d=-.834)
                    f.box(0, .834, h*.5-.183, size, 1.664, h+.386, rng.choice(plasters))
                    f.box(0, .834, h, size+.04, 1.71, .097, rng.choice(tiles))
                    house_front(f, size, h, max(3, round(h/.291)), rng, 'Parapet', 0)
                    break
        x += w+rng.uniform(.079, .326)
    marina_towers()


def harbourside(x, d, seed):
    """Shorter, irregular plots in the transition from the grid to the port."""
    rng = Random(seed)
    for row in range(-2, 3):
        width = rng.randint(4, 7)
        for col in range(width):
            u = (col+.5)*9.671/width-4.836
            v = row*1.944+rng.uniform(-.052, .052)
            if abs(u)+abs(v)>7.873:
                continue
            x0, d0 = x+ct*u-st*v, d+st*u+ct*v
            floor = street_level(d0)
            tilt = rng.uniform(-4., 5.)
            w, b = fit_plot(9.671/width, rng.uniform(1.556, 1.831), radians(tilt), .061)
            if not waterfront.reserve(x0, d0, w+.099, b+.101, radians(turn+tilt)):
                continue
            g = Frame('Barceloneta • port terraces', x0, d0, floor, turn+tilt)
            h = rng.uniform(.843, 1.658)
            if abs(x0)<4.4:
                h *= .783
            g.box(0, 0, h*.5-.171, w, b, h+.353, rng.choice(plasters))
            house_front(g.child(d=-b*.5), w, h, max(3, round(h/.283)), rng, 'Stone trim', 0)
            g.box(0, 0, h, w+.074, b+.079, .087, rng.choice(tiles))
            if rng.random()<.671:
                g.box(0, .099, h+.096, .38*w, .29*b, .194, rng.choice(plasters))
                g.box(0, .099, h+.193, .421*w, .337*b, .046, rng.choice(tiles))


def marina_towers():
    for j, (x, d, h) in enumerate(((-22.689, 56.91, 5.463), (-20.313, 55.761, 5.518))):
        tower = Frame('Port Olímpic • twin towers', x, d, street_level(d), 15.52)
        size = 1.327
        tower.box(0, 0, h*.5-.152, size, size, h+.326, 'Glòries 3' if j else 'Vela • mirror')
        for side in (0., -90.):
            face = tower.child(turn=side).child(d=-size*.5)
            for i in range(27):
                wall_quad(face, 0, -.013, h*(i+.5)/27., size, .047, 'Vela • reflection')
            for k in range(6):
                face.box((k-2.5)*size*.201, -.034, h*.5, .034, .059, h+.061, 'Vela • edge')
            if not j:
                for k in range(4):
                    for s in (-1, 1):
                        y = -.084+.008*s
                        face.beam((s*.731, y, k*h/4.), (-s*.731, y, (k+1)*h/4.),
                                  .059, .051, 'Vela • edge')
        tower.box(0, 0, h+.027, size+.081, size+.081, .139, 'Vela • edge')
        tower.lump(0, 0, h+.149, .062, .062, .079, 'Port lamps', n=5, bands=2)


def plant_base(x, d, u, v, name='Eixample • trunks', height=.059):
    dx, dd = x+ct*u-st*v, d+st*u+ct*v
    return Frame(name, dx, dd, street_level(dd)+height, turn)


def plane(f, h, r, rng, detail=1):
    c = f.child(name='Crown clusters • planes')
    first = len(c.parts.faces)
    trunk = f if detail else c
    head = (rng.uniform(-.033, .042), rng.uniform(-.037, .048), h*.564)
    trunk.tube((0, 0, 0), head, h*.025, 'Plane bark', h*.016, 5)
    start = rng.uniform(0., pi)
    value = rng.choice((0, 1, 1, 2))
    for i in range(6 if detail else 4):
        t = start+2.4*i
        dist = r*rng.uniform(.417, .721)*(1.-.106*i)
        u, v = cos(t)*dist, sin(t)*dist
        w = h*(.584+.056*i)+rng.uniform(-.062, .083)
        radius = r*rng.uniform(.476, .809)
        index = min(5, value+rng.choice((0, 1, 2))+i//3)
        if detail and i<3:
            c.tube((0., 0., h*.377), (u, v, w), h*.019, 'Plane bark', h*.009, 5)
        c.lump(u, v, w, radius, radius*.96, radius*1.194, 'Plane leaf %d' % index,
               rng, n=6 if detail else 5, bands=3)
        for _ in range((0, 12, 23)[detail]):
            angle0, lat = rng.uniform(0., pi*2.), rng.uniform(-1.134, 1.315)
            dx = radius*cos(angle0)*cos(lat)
            dd = radius*sin(angle0)*cos(lat)
            edge = (u+dx, v+dd, w+radius*1.173*sin(lat))
            tone = max(0, min(5, index+rng.choice((-1, 0, 1, 2))))
            leaf(c, edge, .277*r, .128*r, angle0+.426, rng.uniform(-.073, .062),
                 'Plane leaf %d' % tone)
    c.finish_crown(first)


def palm(f, h, rng):
    """Date palms with a leaning ringed stem and arching, divided fronds."""
    tilt = rng.uniform(-.103, .116)
    f.tube((0, 0, 0), (tilt, .034, h), .058, 'Palm bark', .038, 7)
    for i in range(11):
        z = (i+1)*h*.083
        f.tube((tilt*z/h, .034*z/h, z), (tilt*z/h, .034*z/h, z+.036),
               .063-i*.0011, 'Plane bark', .056-i*.001, 6)
    crown = f.child(tilt, .034, h, name='Crown clusters • date palms')
    first = len(crown.parts.faces)
    crown.lump(0, 0, -.021, .113, .121, .171, 'Palm bark', rng)
    for i in range(15):
        a = i*2.39996
        length = h*rng.uniform(.247, .381)
        side = 1 if i%2 else -1
        tone = min(5, i//5+rng.randint(0, 3))
        reach = length*(1.-.481*i/14.)
        def point(t):
            r = reach*t
            theta = a+t*.126*side
            z = length*((.962+i*.033)*t-(1.411-i*.073)*t*t)
            return r*cos(theta), r*sin(theta), z
        prev = point(0.)
        for j in range(1, 11):
            p = point(j*.1)
            mat = 'Palm leaf %d' % tone
            if j%2==0:
                crown.tube(prev, p, .013, mat, .009, 4)
                prev = p
            for s in (-1, 1):
                span = length*(.274-.018*j)*rng.uniform(.875, 1.27)
                leaf(crown, p, span, .032, a+s*(1.306-j*.063),
                     -.069-.048*cos(j*.221), mat)
    crown.finish_crown(first)


def street_trees(x, d, seed):
    rng = Random(seed)
    near = abs(d)<31. and abs(x)<31.
    edge = block*.5+.243
    for k in range(4 if near else 2):
        a = (0., pi*1.5, pi, pi*.5)[k]
        if k>1 and rng.random()<.426:
            continue
        count = rng.randint(4, 6)
        for j in range(count):
            q = (j/(count-1)-.5)*6.311+rng.uniform(-.214, .22)
            u, v = q*cos(a)+edge*sin(a), q*sin(a)-edge*cos(a)
            g = plant_base(x, d, u, v)
            h = rng.uniform(1.136, 1.738)
            plane(g, h, rng.uniform(.361, .513), rng, int(near))
    # The building perimeter surrounds an open, planted inner court.
    if d<26.:
        court = Plots()
        for _ in range(rng.randint(4, 9)):
            u, v = rng.uniform(-1.818, 1.818), rng.uniform(-1.669, 1.669)
            if not court.reserve(u, v, .334, .334):
                continue
            g = plant_base(x, d, u, v, height=.075)
            plane(g, rng.uniform(1.413, 2.193), rng.uniform(.446, .871), rng,
                  2 if near and d<0. else 1)


def walkway(f, d, points, width, paths, height=.116):
    pairs = []
    for i, (x, v) in enumerate(points):
        ax, av = points[max(0, i-1)]
        bx, bv = points[min(len(points)-1, i+1)]
        u, w = bx-ax, bv-av
        scale = width/max(.001, 2.*sqrt(u*u+w*w))
        pairs.append(((x+w*scale, v-u*scale), (x-w*scale, v+u*scale)))
    for (p0, q0), (p1, q1) in zip(pairs, pairs[1:]):
        paving(f, d, [p0, p1, q1, q0], 'Garden walk', height)
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        dx, dy = x1-x0, y1-y0
        paths.reserve((x0+x1)/2, (y0+y1)/2, sqrt(dx*dx+dy*dy), width,
                      atan2(dy, dx), fixed=True)


def garden(x, d, seed, sunny):
    r = Random(seed)
    ground = Frame('Marble tiles • gardens and walks', x, d, 0., turn)
    outline = octagon(5.042, 1.516)
    paving(ground, d, outline, 'Summer lawns', .094)
    # Bow the paths around the circular flower bed and leave the walks clear.
    paths = Plots()
    for side in (-1, 1):
        walkway(ground, d, [(side*(.889+.954*sin(pi*j/26)), j*.388-5.044)
                            for j in range(27)], .439, paths)
        end = 1.26 if sunny else 0.
        walkway(ground, d, [(side*(end+(5.044-end)*j/13.), side*.436*sin(pi*j/13.))
                            for j in range(14)], .446, paths, .111)      # below the bowed walks it crosses
    for i in range(32):
        a, b = 2*pi*i/32., 2*pi*(i+1)/32.
        band = [(rad*cos(theta), rad*sin(theta)) for theta, rad in
                ((a, 3.119), (a, 3.492), (b, 3.492), (b, 3.119))]
        paving(ground, d, band, 'Garden walk', .121)
    for j in range(49 if sunny else 93):
        a = j*2.39996
        span = r.uniform(3.921, 5.219) if j%3 else r.uniform(1.663, 2.769)
        u, v = span*cos(a), span*sin(a)
        if abs(u)>4.776 or abs(v)>4.769 or j%3 and abs(u)+abs(v)>7.681:
            continue
        if sunny and ((u<.164 and v>2.74) or v<0. and abs(u)<2.):
            continue
        if (x+ct*u-st*v-glories[0])**2+(d+st*u+ct*v-glories[1])**2 < 1.56**2:
            continue
        if not paths.reserve(u, v, .326, .326):
            continue
        g = plant_base(x, d, u, v, height=.089)
        if j%9==1 and (not sunny or abs(u)>2.961):
            palm(g, r.uniform(1.681, 2.341), r)
        else:
            size = .735 if sunny else .84
            plane(g, size*r.uniform(1.273, 2.336), size*r.uniform(.438, .828), r, 2 if sunny else 1)
    if sunny:
        garden_mosaic(plant_base(x, d, 0., 0., 'Park • parterre'), r)
        for p, q in ((3.41, 3.314), (-4.13, .811), (-3.616, -.659)):
            if paths.reserve(p, q, .352, .352):
                palm(plant_base(x, d, p, q, height=.089), r.uniform(1.843, 2.153), r)


def garden_mosaic(f, r):
    """A small circular, trencadís-edged parterre in the park opposite the church."""
    f.tube((0., 0., .014), (0., 0., .091), 1.39, 'Market paving', n=28)
    ring(f, 1.151, .077, .184, 'Lleida', 36)
    f.tube((0., 0., .094), (0., 0., .229), 1.091, 'Sage hedge', n=28)
    tiles0 = f.child(name='Park • mosaic')
    bed = f.child(name='Hydrangea • parterres')
    for k in range(36):
        a = 2*pi*k/36.
        g = spoke(tiles0, 1.144, a, .282)
        ground_quad(g, 0, .02, 0, .196, .211, 'Trencadís • turquoise' if k%2 else 'Broken tile')
        bed.lump(*radial(.858, a, .287), .179, .216, .146, 'Sage hedge', r, n=6, bands=3)
        for _ in range(8):
            z = r.uniform(.352, .426)
            p = radial(r.uniform(.739, .927), a+r.uniform(-.128, .193), z)
            bed.lump(*p, .058, .045, .056, r.choice(('Rose', 'Blossom', 'Marigold')), n=5, bands=2)


def fanal(foot, h, twin=False, shine=False):
    f = foot.child(name='Fanal • street lamps')
    f.tube((0, 0, 0), (0, 0, h-.016), .024, 'Rod iron', .013, 6)
    f.tube((0, 0, 0), (0, 0, .133), .039, 'Rod iron', .026, 5)
    for k in (-1, 1) if twin else (0,):
        if twin:
            f.line([(0, 0, h-.212), (k*.109, 0, h-.137), (k*.133, 0, h-.057)],
                   .014, 'Gaudí bronze', 4)
        g = f.child(k*.133, 0, h)
        g.tube((0, 0, -.069), (0, 0, .058), .036, 'Lantern globe', .057, 6)
        g.tube((0, 0, .058), (0, 0, .107), .067, 'Rod iron', .013, 6)
    if shine:
        f.light('Walkway lantern', (0, 0, h-.112), 1.627, .154, 'ffc16f')


def cypress(foot, h, rng):
    foot.tube((0, 0, 0), (0, 0, h*.574), .037, 'Plane bark', .023, 6)
    f = foot.child(name='Crown clusters • cypresses')
    first = len(f.parts.faces)
    for i in range(8):
        t = i/7.
        r = h*(.14-.079*t*t)
        f.lump(.019*cos(i*2.3), .022*sin(i*2.1), h*(.259+.651*t), r, r, .163*h,
               'Plane leaf %d' % rng.choice((0, 0, 1, 1, 2)), rng, n=6, bands=4)
    f.finish_crown(first)


def piazza():
    rng = Random(1774)
    plaza.box(0., 0., .051, 9.798, 7.471, .104, 'Stone trim')
    paving_detail = plaza.child(name='Marble tiles • church forecourt')
    for j in range(-17, 18):
        ground_quad(paving_detail, .189*j, -5.242, .012, .182, .257,
                    'Facing' if j%3==0 else 'Stone trim')
    for u, v, h in ((-4.984, 2.563, 2.181), (-3.671, -4.646, 1.981),
                    (3.271, -4.427, 2.166), (4.641, -2.767, 2.273)):
        palm(plaza.child(u, v, .103 if abs(v)<3.735 and abs(u)<4.899 else 0., name='Plaça • palms'), h, rng)
    for side in (-1, 1):
        for j in range(3):
            cypress(plaza.child(side*(4.411-.437*j), -3.984, name='Plaça • cypress trunks'),
                    rng.uniform(.766, 1.317), rng)
        fanal(plaza.child(side*2.457, -4.871), .674, True, True)
        fanal(plaza.child(-5.154, side*2.177), .733, True, True)
        for j in range(9):
            g = plaza.child(side*(2.766+j*.177), -4.212, name='Hydrangea • forecourt planting')
            g.lump(0, 0, .168, .161, .269, .187, 'Sage hedge', rng, n=6, bands=3)
            for k in range(8):
                g.lump(rng.uniform(-.121, .121), rng.uniform(-.156, .142), rng.uniform(.228, .338),
                       .061, .047, .044, rng.choice(('Blossom', 'Rose', 'Marigold')), n=5, bands=2)
        for j in range(8):
            g = plaza.child(5.114*side, j*.561-1.962, name='Plaça • bollards')
            g.tube((0, 0, 0), (0, 0, .146), .024, 'Gaudí bronze', n=5)
            g.lump(0, 0, .151, .032, .032, .034, 'Rod iron', n=5, bands=2)
    visitors = Plots()
    for j in range(8):
        visitors.reserve(-5.114, j*.561-1.962, .077, .077)
    for i in range(46):
        if i<24:
            u, v = rng.uniform(-2.014, 2.131), rng.uniform(-5.322, -4.421)
            # Set both feet on the same tread or the inlaid border below.
            if v < -5.083:
                v, level = -5.231, .012
            else:
                step = min(3, max(0, int((v+5.045)/.123)))
                u = max(-1.97, min(u, 1.97))
                v = -4.984+.123*step if step<3 else max(v, -4.617)
                level = .0195+.03*step
        elif i<32:
            u, v, level = rng.uniform(-5.241, -5.079), rng.uniform(-1.561, 1.737), 0.
        else:
            u, v, level = rng.choice((-1., 1.))*rng.uniform(2.793, 3.737), rng.uniform(-5.258, -4.887), 0.
            if v < -5.084 and abs(u)<3.35:
                v = -5.241
                level = .012 if abs(u)<3.304 else 0.
        for shift in (0., -.081, .081, -.162, .162):
            spot = round((u+shift)/.189)*.189 if level==.012 else u+shift
            if visitors.reserve(spot, v, .069, .069):
                u = spot
                break
        g = plaza.child(u, v, level, rng.uniform(-129., 177.), name='Plaça • visitors')
        h = rng.uniform(.137, .181)
        for s in (-1, 1):
            g.tube((s*.009, s*.016, 0), (s*.009, 0., h*.457), .007, 'Rod iron', .009, 4)
        g.tube((0, 0, h*.391), (0, 0, h*.822), .019,
               rng.choice(('Canvas red', 'Lleida', 'Honey stone', 'Carbon', 'Canvas green')), .022, 6)
        g.lump(0, 0, h*.892, .016, .017, .021, 'Montjuïc', n=5, bands=2)


def vehicle(f, color0, bus):
    """A two-tone city taxi, or the longer red and white bus."""
    size, w = (1.014, .214) if bus else (.371, .161)
    for s in (-1, 1):
        f.tube((s*.321*size, -.509*w, .036), (s*.321*size, .509*w, .036),
               .036, 'Rod iron', n=8)
        f.box(size*.501, s*.053, .075, .018, .037, .027, 'Running lights')
        f.box(-size*.501, s*.056, .083, .018, .029, .031, 'Rear lights')
    if bus:
        f.box(0, 0, .099, size, w, .121, 'Bus red')
        f.box(0, 0, .186, size-.009, w+.006, .111, 'Sunroof')
        f.box(0, 0, .253, size+.006, w+.012, .039, 'Bus roof')
        f.box(-.11, 0., .284, .473, w*.856, .053, 'Silver paint')
        for j in range(6):
            f.box((j-2.5)*.157, 0, .187, .013, w+.009, .114, 'Carbon')
    else:
        f.box(0, 0, .071, size, w, .081, 'Carbon' if color0=='Yellow cab' else color0)
        f.prism([(-.148, .107), (.131, .107), (.063, .167), (-.092, .167)],
                -.067, .134, 'Sunroof')
        f.box(-.014, 0, .168, .143, .121, .014, 'Carbon' if color0=='Yellow cab' else color0)
        if color0=='Yellow cab':
            f.box(-.021, 0, .081, .19, w+.009, .067, color0)
            f.box(-.047, 0, .187, .031, .072, .024, 'Gilt mosaic')


def transport():
    rng = Random(741)
    markings = Frame('Marble tiles • road paint')
    for i in range(-4, 3):
        for j in range(-4, 3):
            x, d = origin[0]+spacing*(i*ct-j*st), origin[1]+spacing*(j*ct+i*st)
            for direction in (0., 90.):
                a = radians(turn+direction)
                nx, nd = cos(a), sin(a)
                xc, dc = x+nd*.5*spacing, d-nx*.5*spacing
                if abs(xc)>25. or dc>1.9 or dc<-39.:
                    continue
                road = markings.child(xc, dc, turn=turn+direction)
                for k in (-1, 1):
                    for side in (-1, 1):
                        lamp_x, lamp_d = xc+nx*3.557*k-nd*.746*side, dc+nd*3.557*k+nx*.746*side
                        fanal(Frame('Eixample • ironwork', lamp_x, lamp_d, .063, turn+direction),
                              .586, shine=abs(lamp_x)<13. and lamp_d>-17.)
                    for line in range(-4, 5):
                        ground_quad(road, k*3.868, line*.109, .013, .343, .059, 'Road paint')
                for k in range(-4, 5):
                    ground_quad(road, .803*k, 0., .013, .353, .027, 'Road paint')
                for side in (-1, 1):
                    for k in range(rng.randint(1, 3)):
                        pos = -2.189+k*2.249+rng.uniform(-.297, .448)
                        offset = -.252*side
                        u, v = xc+pos*nx-nd*offset, dc+pos*nd+nx*offset
                        body = Frame('Eixample • traffic', u, v, 0., turn+direction+(180 if side<0 else 0))
                        bus = side==1 and k==0 and direction==0 and i==0 and j in (0, -2)
                        vehicle(body, rng.choice(('Yellow cab', 'Bus red', 'Carbon', 'Bus roof',
                                                  'Carbon', 'Silver paint', 'Yellow cab')), bus)


group('10  •  Sagrada Família')
basilica()
piazza()
group('11  •  Seafront')
coastline()
torre_glories()
vela()
group('12  •  Eixample')
neighborhood()
transport()
finish()
