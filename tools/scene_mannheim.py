"""Mannheim • over Friedrichsplatz and the Wasserturm to the Quadrate, the Rhine and the Haardt."""
from math import asin, atan2, degrees, exp, hypot, log, radians
from random import Random

import backdrop as bd
import numpy as np
from civic import saloon, strollers
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, foliage, key, moments
from mathutils import Vector

pitch, distance, target = 15., 190., 5.73
aim_camera(xyz(0., -distance*cos(radians(pitch)), target+distance*sin(radians(pitch))), pitch, 430.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
lens = bd.Lens()

# The Planken, the tower and the Augustaanlage share one axis. It leads away to the left.
turn = 5.5
platz = Frame('Platz', 2.2, 0., 0., turn)
mitte = -18.                                # centre of the round basin on that axis
sohle = -.56                                # floor of the sunken garden


def plan(p, q):
    a = radians(turn)
    return 2.2+p*cos(a)-q*sin(a), p*sin(a)+q*cos(a)


def ease(t):
    t = min(1., max(0., t))
    return t*t*(3-2*t)


# --- Materials ---------------------------------------------------------------------------

for name, base, shade in (
        ('Mainsandstein', 'e9c284', 'c09059'), ('Werkstein', 'f8e0b5', 'd5ab7a'),
        ('Rustika', 'd8a96d', 'a2744a'), ('Basalt', '74706e', '55535a'),
        ('Rotsandstein', 'ad6650', '7e4433'), ('Sandstein rosa', 'd8a285', 'b2775c'),
        ('Putz creme', 'f3e2c1', 'd9bd95'), ('Putz weiß', 'f3ede1', 'd3c6b4'),
        ('Putz ocker', 'e5b878', 'c18d53'), ('Putz grau', 'b9b4ae', '96918f'),
        ('Putz rosé', 'e0ab92', 'bf8069'), ('Klinker', 'a5553f', '763529'),
        ('Ziegel rot', '9f5542', '733a2e'), ('Ziegel braun', '7c5144', '58372f'),
        ('Ziegel hell', 'b87356', '8f5140'), ('Ziegel grau', '6d625e', '4f4745'), ('Bitumen', '8b8580', '6d6967'),
        ('Kiesdach', 'b7ab9b', '988c7e'), ('Beton', 'cfc8bd', 'aaa196'),
        ('Kies', 'dcc7a0', 'bea37b'), ('Asphalt', '67666c', '505058'),
        ('Gehweg', 'c0b5a8', 'a0958b'), ('Straßen', '8f8984', '77726f'), ('Pflaster', 'cbb79b', 'a8947b'),
        ('Rasen', '7c9640', '5a7a32'), ('Uferwiese', '89984a', '677c39'),
        ('Erde', '5a4433', '3d2e25'), ('Eibe', '3a5730', '24401f'), ('Hecke', '52713a', '375527')):
    surface(name, base, .72, texture=(shade, (5.1, 6.3, 7.7), .012))
surface('Schiefer', '4d5566', .42, .16, ('353b4b', (17., 15., 21.), .008))
surface('Kupferpatina', '86ab96', .5, .25, ('587f70', (5.2, 5.8, 3.1), .012))
surface('Kupfer alt', '5f7a68', .48, .3, ('465c50', (7., 7., 5.), .01))
surface('Bronzegewebe', '9a8468', .42, .35, ('6f5f4c', (9., 9., 4.), .01))
surface('Bronze', '58604a', .38, .55, ('39413a', (8., 7., 9.), .012))
surface('Eisen', '2c2d33', .42, .5)
surface('Holz weiß', 'efe6d3', .6)
surface('Tiefe', '3a2c2b', .8)
surface('Markierung', 'e9e2d4', .7)
surface('Radweg', 'a4584b', .8)
for name, tone in (('Reben', '5c8430'), ('Reben hell', '86a53a'), ('Acker', 'b8935a'), ('Raps', 'dcc040'),
                   ('Auwald', '41573a'), ('Weinberg', '55702a'), ('Weinberg hell', '71872f'), ('Weinberg braun', '8a7440')):
    surface(name, tone, .85)
surface('Rinde', '8d7860', .8, texture=('5b4a3c', (9., 9., 3.), .02))
surface('Schiene', '9a9ca0', .3, .7)
surface('Gischt', 'f3fbff', .3, glow=.22)
surface('Laterne', 'ffd894', .3, glow=5.2)
surface('Rücklicht', 'ff2f12', .33, glow=3.2)
surface('Scheinwerfer', 'ffeac0', .3, glow=4.6)
surface('Reifen', '1b1a20', .8)
surface('Glas', '2d4557', .16, .45)
surface('Glasfassade', '5d8399', .16, .5, ('3d5f76', (3., 3., 9.), .002), glow=.12)
surface('Bahn weiß', 'eeeeea', .3, .1)
surface('Bahn blau', '1d5fa8', .32, .15)
surface('Flußstahl', '6d8fa3', .5, .4)
surface('Rumpf', '2d3442', .5, .2)
for name in ('Mainsandstein', 'Rustika', 'Rotsandstein', 'Sandstein rosa'):
    city_bond(material(name), True, course=.17)
for name in ('Ziegel rot', 'Ziegel braun', 'Ziegel hell', 'Schiefer'):
    city_bond(material(name), course=.1)
for name, tone in (('Rosen rot', 'c4202c'), ('Rosen rosa', 'ee7f98'), ('Tagetes', 'f39a1d'),
                   ('Weißer Flor', 'fff4e2'), ('Salbei', '6b55b4'), ('Sonnenhut', 'ffd23c')):
    surface(name, tone, .6)
for i, tone in enumerate(('324c22', '4a6a28', '66852e', '86a038', 'a6b945', 'c9cd62')):
    foliage('Platane %d' % i, tone, ('43602a', (11., 12., 9.), .06))
lacke = ('Lack weiß', 'Lack rot', 'Lack blau', 'Lack silber', 'Lack schwarz', 'Lack grün')
for name, tone in zip(lacke, ('f2eee4', 'b3261e', '2f5b8c', 'b4b8bc', '34343c', '3f6a55')):
    surface(name, tone, .28, .35)

# Vapour: white against the hills, transparent along the edge of every puff.
for i, share in enumerate((.72, .5, .3)):
    mat = surface('Dampf %d' % i, 'f6eee9', 1.)
    tree = mat.node_tree
    bs, out = tree.nodes['Principled BSDF'], tree.nodes['Material Output'].inputs['Surface']
    bs.inputs['Emission Color'].default_value = color('fff3ec')
    for frame, phase in moments:
        key(bs.inputs['Emission Strength'], 'default_value',
            {'dawn': .3, 'day': .42, 'evening': .3, 'dusk': .12, 'night': .035}[phase], frame)
    facing, fade = tree.nodes.new('ShaderNodeLayerWeight'), tree.nodes.new('ShaderNodeMapRange')
    for socket, value in (('From Min', .15), ('From Max', .8), ('To Min', share), ('To Max', 0.)):
        fade.inputs[socket].default_value = value
    clear, mix = tree.nodes.new('ShaderNodeBsdfTransparent'), tree.nodes.new('ShaderNodeMixShader')
    tree.links.new(facing.outputs['Facing'], fade.inputs[0])
    tree.links.new(fade.outputs[0], mix.inputs[0])
    tree.links.new(clear.outputs[0], mix.inputs[1])
    tree.links.new(bs.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], out)

# Rooms are lit one by one: most stay dark by day, a third glow in the evening.
scheiben = []
for i, (base, shade, tint, gain) in enumerate((
        ('4a5c69', '26323f', '8a6a58', .03), ('55504c', '2b2a30', 'c78747', .09),
        ('42545f', '262b39', 'f0a24e', .42), ('3c4a50', '1f2026', 'f5a04a', .95),
        ('544740', '2a2224', 'e07c2c', .8), ('605a56', '2b2833', 'ffbb68', 1.25))):
    scheiben.append('Fenster %d' % i)
    mat = surface(scheiben[-1], base, .24, .2, (shade, (9., 9., 2.), .001))
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame, phase in moments:
        light = {'dawn': .6, 'day': .02, 'evening': .8, 'dusk': .95, 'night': 1.05}[phase]
        key(bs.inputs['Emission Strength'], 'default_value', light*gain, frame)


for name, base, tint, gain in (('Schaufenster', '5d4a40', 'ffb45e', 1.), ('Leuchtband', '4b382b', 'ffa848', 1.15)):
    mat = surface(name, base, .28, .1)
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame, phase in moments:
        key(bs.inputs['Emission Strength'], 'default_value',
            gain*{'dawn': .5, 'day': .04, 'evening': .52, 'dusk': .95, 'night': 1.15}[phase], frame)


def scheibe(rng, warm=False):
    return scheiben[rng.choice((1, 2, 3, 3, 4, 5) if warm else (0, 0, 0, 1, 1, 2, 2, 3, 4, 5))]


def lokal(p):
    """World space back to x, d, z."""
    e, r, n = xyz(1, 0, 0), xyz(0, 1, 0), xyz(0, 0, 1)
    return p.dot(e), p.dot(r), p.dot(n)


lackierung = ('Lack rot', 'Lack weiß', 'Lack blau', 'Lack silber', 'Lack schwarz')


# --- Round things ------------------------------------------------------------------------

def polar(r, a, z=0.):
    """Compass around a frame: 0 looks at the viewer, 90 to the right."""
    return r*sin(radians(a)), -r*cos(radians(a)), z


def spoke(f, r, a, z=0., name=None):
    return f.child(*polar(r, a, z), turn=a, name=name)


def lathe(f, profile, mat, n=24, start=0., end=360.):
    ring = n+1
    points = [polar(r, start+(end-start)*i/n, z) for z, r in profile for i in range(ring)]
    f.shape(points, [(j*ring+i, j*ring+i+1, j*ring+i+ring+1, j*ring+i+ring)
                     for j in range(len(profile)-1) for i in range(n)], mat)


def sector(f, r0, r1, a0, a1, z0, z1, mat, n=6):
    """A closed block between two radii, standing on z0."""
    lathe(f, [(z0, r1), (z1, r1), (z1, r0), (z0, r0)], mat, n, a0, a1)
    for a, flip in ((a0, 1), (a1, -1)):
        f.face([polar(r, a, z) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))][::flip], mat)


def scheitel(f, x, z, w, h, rise, d, mat, n=8):
    """Upright opening with a round head, facing -d."""
    f.face([(x-w/2, d, z), (x+w/2, d, z)] +
           [(x+w/2*cos(i*pi/n), d, z+h-rise+rise*sin(i*pi/n)) for i in range(n+1)], mat)


def bogen(f, x, z, w, h, rise, d, tief, breit, mat, n=8):
    """The raised surround of such an opening."""
    def ring(b):
        return ([(x+w/2+b, z)]+[(x+(w/2+b)*cos(i*pi/n), z+h-rise+(rise+b)*sin(i*pi/n)) for i in range(n+1)]
                + [(x-w/2-b, z)])
    m, inner, outer = n+3, ring(0.), ring(breit)
    f.shape([(u, y, v) for y in (d, d+tief) for row in (inner, outer) for u, v in row],
            [(i+1, i, m+i, m+i+1) for i in range(m-1)]
            + [(m+i+1, m+i, 3*m+i, 3*m+i+1) for i in range(m-1)]
            + [(i, i+1, 2*m+i+1, 2*m+i) for i in range(m-1)], mat)


def kugel(f, x, d, z, r, mat, n=8, bands=4):
    f.lump(x, d, z, r, r, r, mat, n=n, bands=bands)


# --- Trees -------------------------------------------------------------------------------

def baum(x, d, z, h, spread, rng, tone=1.6, limbs=12, sprigs=74, name='Friedrichsplatz', trunk=True):
    """A street plane: forked trunk, separate boughs and a ragged fringe of leaves."""
    crown = Frame('Crown clusters • '+name, x, d, z)
    first = len(crown.parts.faces)
    fork = (rng.uniform(-.03, .03)*h, rng.uniform(-.03, .03)*h, .34*h)
    start = rng.uniform(0, 2*pi)
    if trunk:
        wood = Frame('Platanen • Stämme', x, d, z-.05)
        wood.tube((0, 0, 0), fork, .03*h, 'Rinde', .02*h, 6)
        for j in range(3):
            a = start+j*2.1
            wood.tube(fork, (.42*spread*cos(a), .42*spread*sin(a), .6*h), .015*h, 'Rinde', .008*h, 4)
    for j in range(limbs):
        a, t = start+j*2.4, (j+.5)/limbs
        r = spread*(.66-.5*t**1.6)*rng.uniform(.82, 1.14) if limbs > 1 else 0.
        u, v, w = r*cos(a), r*sin(a), h*(.5+.4*t)+rng.uniform(-.03, .03)*h
        size = spread*rng.uniform(.27, .41)*(1. if limbs > 4 else 1.6)
        light = 2.4*(t-.42)-.7*u/spread
        k = max(0, min(4, round(tone+light+rng.uniform(-.6, .6))))
        crown.lump(u, v, w, size, size, .84*size, 'Platane %d' % k, rng, 7, 4)
        for _ in range(sprigs):
            b, c = rng.uniform(0, 2*pi), rng.uniform(-.75, 1.4)
            e = size*rng.uniform(.86, 1.42)
            m = min(5, max(0, k+rng.choice((-1, 0, 0, 1, 1))))
            leaf(crown, (u+e*cos(b)*cos(c), v+e*sin(b)*cos(c), w+.84*e*sin(c)), h*rng.uniform(.04, .075),
                 h*rng.uniform(.017, .03), b+rng.uniform(-.8, .8), h*rng.uniform(-.03, .025), 'Platane %d' % m)
    crown.finish_crown(first)


# --- Wasserturm --------------------------------------------------------------------------

def loewe(f, mat='Bronze'):
    """A crouching water lion, head towards -d."""
    f.lump(0, .1, .2, .15, .36, .15, mat, n=9, bands=5)
    f.lump(0, -.2, .29, .16, .17, .19, mat, n=9, bands=5)
    f.lump(0, -.33, .45, .15, .14, .15, mat, n=9, bands=5)
    f.lump(0, -.45, .42, .075, .09, .07, mat, n=7, bands=4)
    for s in (-1, 1):
        f.lump(s*.13, .3, .13, .09, .17, .13, mat, n=7, bands=4)
        f.tube((s*.1, -.22, .16), (s*.11, -.5, .04), .055, mat, .045, 6)
        f.lump(s*.09, -.29, .58, .035, .03, .045, mat, n=5)
    f.line([(0, .42, .16), (.12, .56, .1), (.2, .46, .2), (.16, .4, .32)], .028, mat, 5)


def amphitrite(f, k=1.):
    """The copper sea goddess on the lantern, trident raised."""
    m = 'Kupferpatina'
    f.tube((0, 0, 0), (0, 0, .42*k), .15*k, m, .085*k, 9)
    f.lump(.02*k, 0, .25*k, .13*k, .11*k, .26*k, m, n=8, bands=5)
    f.lump(0, 0, .55*k, .095*k, .07*k, .17*k, m, n=8, bands=5)
    f.lump(0, 0, .78*k, .052*k, .055*k, .068*k, m, n=7, bands=4)
    f.tube((.07*k, 0, .64*k), (.2*k, -.03*k, .8*k), .028*k, m, .022*k, 5)
    f.tube((.2*k, -.03*k, .8*k), (.21*k, -.04*k, 1.*k), .022*k, m, .018*k, 5)
    f.tube((-.07*k, 0, .64*k), (-.18*k, -.02*k, .48*k), .028*k, m, .02*k, 5)
    f.tube((.23*k, -.05*k, .52*k), (.2*k, -.05*k, 1.2*k), .011*k, m, n=5)
    for s in (-1, 0, 1):
        f.tube((.2*k+s*.045*k, -.05*k, 1.16*k), (.2*k+s*.05*k, -.05*k, 1.3*k), .009*k, m, .003*k, 4)
    f.line([(-.09*k, .05*k, .6*k), (-.2*k, .1*k, .42*k), (-.17*k, .08*k, .16*k)], .03*k, m, 5)


def treppe(f, z, side):
    """One curved flight, from the foot beside the axis up to the terrace."""
    n, low, high, top = 15, 24., 78., 1.73
    a = [side*(low+(high-low)*i/n) for i in range(n+1)]
    for i in range(n):
        lo, hi = sorted((a[i], a[i+1]))
        h = top*(i+1)/n
        lathe(f, [(h, 3.62), (h, 2.6)], 'Werkstein', 2, lo, hi)
        f.face([polar(r, a[i], u) for r, u in ((2.6, h-top/n), (3.62, h-top/n), (3.62, h), (2.6, h))][::-side],
               'Werkstein')
    # Solid balustrade: the wall climbs with the steps, a moulded coping on top.
    for r0, r1, lift, foot, mat in ((3.6, 3.78, .3, None, 'Mainsandstein'), (3.56, 3.83, .37, .3, 'Werkstein')):
        rows = []
        for i in range(n+1):
            h = top*i/n+.06
            rows.append([polar(r, a[i], u) for r, u in
                         ((r1, -.1 if foot is None else h+foot), (r1, h+lift), (r0, h+lift),
                          (r0, -.1 if foot is None else h+foot))])
        for p, q in zip(rows, rows[1:]):
            if side < 0:
                p, q = q, p
            for j in range(3):
                f.face([p[j], q[j], q[j+1], p[j+1]], mat)
        for end, flip in ((rows[0], side), (rows[-1], -side)):
            f.face([end[3], end[0], end[1], end[2]][::flip], mat)
    # Pedestals at the foot carry the water lions.
    s = spoke(z, 3.98, side*(low-2.))
    s.box(0, 0, .3, .62, .86, .8, 'Werkstein')
    s.box(0, 0, .73, .72, .96, .08, 'Mainsandstein')
    loewe(s.child(0, .03, .77, name='Wasserturm • Löwen'))


def turm():
    f = platz.child(name='Wasserturm • Quader')
    z = platz.child(name='Wasserturm • Bauschmuck')
    k = platz.child(name='Wasserturm • Kupferdach')
    g = platz.child(name='Wasserturm • Fenster')
    rng = Random(1889)

    # Rusticated base and the terrace around it.
    course = 1.73/7
    profile = [(-.2, 2.66)]
    for i in range(7):
        a, r = i*course, 2.66-.011*i
        profile += [(a+.008, r-.035), (a+.036, r), (a+course-.028, r), (a+course, r-.035)]
    lathe(f, profile, 'Rustika', 60)
    lathe(z, [(1.73, 2.6), (1.76, 2.68), (1.86, 2.68), (1.92, 2.5), (2.04, 2.42), (2.13, 2.42), (2.14, 2.)],
          'Werkstein', 60)
    lathe(f, [(-.2, 3.78), (1.6, 3.78), (1.62, 3.86), (1.73, 3.86), (1.73, 2.6)], 'Rustika', 40, 78., 282.)
    lathe(z, [(1.73, 3.84), (1.8, 3.84), (1.8, 3.72), (1.73, 3.72)], 'Werkstein', 40, 78., 282.)
    lathe(z, [(2.06, 3.7), (2.06, 3.86), (2.15, 3.86), (2.15, 3.7), (2.06, 3.7)], 'Werkstein', 40, 78., 282.)
    for i in range(69):
        x, d, _ = polar(3.78, 78+i*3)
        z.tube((x, d, 1.8), (x, d, 2.06), .042, 'Werkstein', .03, 5)
    for side in (-1, 1):
        treppe(f, z, side)
        for a in (78., 112., 146.):
            s = spoke(z, 3.79, side*a)
            s.box(0, 0, 2., .26, .24, .56, 'Werkstein')
            s.box(0, 0, 2.3, .33, .31, .07, 'Mainsandstein')
            kugel(s, 0, 0, 2.43, .115, 'Werkstein')
        for a in (90., 100., 124., 135.):
            s = spoke(g, 3.785, side*a)
            scheitel(s, 0, .2, .34, 1.02, .17, -.012, 'Tiefe')
            bogen(s, 0, .2, .34, 1.02, .17, -.05, .06, .06, 'Werkstein')

    # Portal between the flights.
    s = spoke(z, 2.66, 0.)
    s.box(0, .06, .78, 1.5, .34, 1.76, 'Werkstein')
    s.box(0, .02, 1.7, 1.66, .46, .12, 'Mainsandstein')
    s.prism([(-.72, 1.76), (.72, 1.76), (0, 2.16)], -.08, .3, 'Werkstein')
    scheitel(s, 0, .02, .74, 1.42, .37, -.125, 'Tiefe')
    scheitel(s, 0, .02, .56, 1.24, .28, -.133, 'Leuchtband')
    bogen(s, 0, .02, .74, 1.42, .37, -.18, .07, .1, 'Mainsandstein')
    for i in (-1, 1):
        s.tube((i*.58, -.2, .1), (i*.58, -.2, 1.5), .075, 'Rotsandstein', .062, 9)
        s.box(i*.58, -.2, .05, .22, .22, .16, 'Werkstein')
        s.box(i*.58, -.2, 1.56, .2, .2, .13, 'Werkstein')

    # Ten tall niches between engaged columns.
    r0, r1, half, foot, spring, top = 2.28, 2.03, 11.8, 2.13, 5.83, 6.72
    n = 10
    head = [(-half*cos(i*pi/n), spring+r0*sin(radians(half))*sin(i*pi/n)) for i in range(n+1)]
    for bay in range(10):
        a = 36.*bay
        edge = [(-half, foot)]+head+[(half, foot)]
        for (b0, h0), (b1, h1) in zip(edge, edge[1:]):
            f.face([polar(r0, a+b0, h0), polar(r1, a+b0, h0), polar(r1, a+b1, h1), polar(r0, a+b1, h1)], 'Werkstein')
        for (b0, h0), (b1, h1) in zip(head, head[1:]):
            f.face([polar(r0, a+b0, h0), polar(r0, a+b1, h1), polar(r0, a+b1, top), polar(r0, a+b0, top)],
                   'Mainsandstein')
        lathe(f, [(foot, r0), (top, r0)], 'Mainsandstein', 3, a+half, a+36.-half)
        lathe(f, [(foot, r1), (6.32, r1)], 'Mainsandstein', 5, a-half, a+half)
        # Archivolt and keystone.
        for lo, hi, r in ((1., 1.2, r0+.04),):
            for (b0, h0), (b1, h1) in zip(head, head[1:]):
                p = [polar(r, a+b*m, spring+(h-spring)*m) for (b, h), m in
                     (((b0, h0), lo), ((b1, h1), lo), ((b1, h1), hi), ((b0, h0), hi))]
                z.face([p[0], p[1], p[2], p[3]], 'Werkstein')
                q = [polar(r0, a+b*hi, spring+(h-spring)*hi) for b, h in ((b0, h0), (b1, h1))]
                z.face([p[3], p[2], q[1], q[0]], 'Werkstein')
        s = spoke(z, r0, a)
        s.box(0, -.04, 6.36, .17, .16, .28, 'Werkstein')
        lathe(z, [(spring-.14, r0-.01), (spring-.12, r0+.055), (spring, r0+.075), (spring+.02, r0-.01)],
              'Werkstein', 3, a+half, a+36.-half)
        c = spoke(z, r0+.04, a+18.)
        c.box(0, 0, 2.23, .36, .3, .2, 'Werkstein')
        c.lump(0, 0, 2.37, .165, .165, .05, 'Werkstein', n=10)
        c.tube((0, 0, 2.38), (0, 0, 5.52), .128, 'Mainsandstein', .108, 10)
        c.tube((0, 0, 5.52), (0, 0, 5.72), .11, 'Werkstein', .18, 10)
        c.box(0, 0, 5.77, .4, .34, .1, 'Werkstein')
        c.box(0, .02, 6.3, .12, .1, .8, 'Werkstein')
        # Slit windows light the stair that winds between wall and tank.
        w = spoke(g, r1, a)
        for low, wide, tall in ((2.62, .3, .62), (3.72, .3, .74), (4.92, .34, .86)):
            scheitel(w, 0, low, wide, tall, wide*.5, -.012, scheibe(rng, True))
            bogen(w, 0, low, wide, tall, wide*.5, -.05, .07, .055, 'Werkstein', 6)
            w.box(0, -.03, low-.04, wide+.18, .1, .07, 'Werkstein')

    # Corbel table, drum, garland frieze and the dentilled main cornice.
    lathe(z, [(6.66, 2.27), (6.72, 2.36), (6.8, 2.42), (6.87, 2.42), (6.9, 2.24)], 'Werkstein', 60)
    for i in range(60):
        s = spoke(z, 2.33, i*6+3)
        s.box(0, 0, 6.62, .09, .14, .13, 'Werkstein')
    lathe(f, [(6.88, 2.25), (7.62, 2.25)], 'Mainsandstein', 60)
    lathe(z, [(7.6, 2.24), (7.62, 2.33), (7.7, 2.35), (7.73, 2.26), (8.2, 2.26)], 'Werkstein', 60)
    for i in range(20):
        a = i*18.
        s = spoke(g, 2.262, a)
        s.lump(0, -.0, 7.97, .115, .03, .115, scheibe(rng, True), n=10)
        s.shape([(cos(j*pi/6)*r, d, 7.97+sin(j*pi/6)*r) for r, d in ((.12, -.055), (.175, -.055)) for j in range(12)],
                [(j, (j+1)%12, 12+(j+1)%12, 12+j) for j in range(12)], 'Mainsandstein')
        t = spoke(z, 2.27, a+9)
        for j in range(5):
            u = (j-2)*.105
            t.lump(u, -.03, 7.92+.55*u*u*4, .062, .05, .05, 'Mainsandstein', n=6)
        t.box(0, -.02, 8.1, .14, .07, .09, 'Mainsandstein')
        if i%2 == 0:
            w = spoke(g, 2.255, a+9)
            scheitel(w, 0, 6.98, .2, .46, .1, -.012, scheibe(rng, True), 6)
            bogen(w, 0, 6.98, .2, .46, .1, -.045, .06, .045, 'Werkstein', 6)
    for i in range(90):
        s = spoke(z, 2.36, i*4.)
        s.box(0, 0, 8.24, .078, .14, .09, 'Werkstein')
    lathe(z, [(8.18, 2.26), (8.19, 2.32), (8.29, 2.34), (8.3, 2.46), (8.36, 2.48), (8.43, 2.6), (8.49, 2.6),
              (8.51, 2.3)], 'Werkstein', 60)
    lathe(f, [(8.5, 2.3), (8.86, 2.3)], 'Mainsandstein', 60)
    lathe(z, [(8.86, 2.3), (8.87, 2.36), (8.95, 2.36), (8.96, 2.12)], 'Werkstein', 60)
    for i in range(20):
        s = spoke(z, 2.3, i*18.+9)
        s.box(0, 0, 8.72, .16, .16, .5, 'Werkstein')
        s.lump(0, 0, 9.06, .085, .085, .11, 'Werkstein', n=7, bands=4)

    # The copper roof: a steep bell with ribs, two rows of hoods, then gallery and lantern.
    bell = [(8.93, 2.18), (9.08, 2.0), (9.3, 1.8), (9.6, 1.52), (9.95, 1.24), (10.3, 1.0), (10.56, .86)]
    lathe(k, bell, 'Kupferpatina', 60)
    for i in range(20):
        for (z0, q0), (z1, q1) in zip(bell, bell[1:]):
            k.tube(polar(q0+.01, i*18.+9, z0), polar(q1+.01, i*18.+9, z1), .032, 'Kupfer alt', n=5)
    for count, h, r, size in ((10, 9.2, 1.83, 1.), (10, 9.86, 1.26, .72)):
        for i in range(count):
            s = spoke(k, r, 36.*i+(0 if size == 1. else 18.), h)
            s.box(0, .16*size, .14*size, .24*size, .4*size, .3*size, 'Kupfer alt')
            scheitel(s, 0, .01, .17*size, .26*size, .085*size, -.05*size, 'Leuchtband', 6)
            s.prism([(-.17*size, .27*size), (.17*size, .27*size), (0, .46*size)], -.08*size, .4*size, 'Kupferpatina')
    lathe(k, [(10.52, .84), (10.56, 1.0), (10.64, 1.02), (10.66, .5)], 'Kupfer alt', 30)
    for i in range(20):
        x, d, _ = polar(.96, i*18.)
        k.tube((x, d, 10.64), (x, d, 10.9), .013, 'Kupferpatina', n=4)
    lathe(k, [(10.88, .94), (10.88, .98), (10.92, .98), (10.92, .94), (10.88, .94)], 'Kupferpatina', 30)
    lathe(k, [(10.64, .46), (11.42, .42)], 'Leuchtband', 16)
    for i in range(8):
        s = spoke(k, .5, i*45.)
        s.tube((0, 0, 10.64), (0, 0, 11.4), .06, 'Kupferpatina', .05, 6)
        s.box(0, .03, 10.72, .18, .12, .18, 'Kupferpatina')
    lathe(k, [(11.36, .46), (11.4, .66), (11.47, .68), (11.52, .56), (11.68, .5), (11.86, .36), (11.98, .3),
              (12.02, .36), (12.08, .36), (12.12, .24), (12.34, .2), (12.36, .02)], 'Kupferpatina', 24)
    amphitrite(k.child(0, 0, 12.3, turn=8.), .98)

    # Floodlights stand on the terrace. The lantern glows by itself.
    for a, watts in ((-68, 62), (-22, 52), (22, 46), (66, 40), (-112, 30)):
        platz.light('Wasserturm • Strahler', polar(4.5, a, 1.9 if abs(a) > 78 else 1.3), watts, .4,
                    'ffc67c', polar(1.6, a*.8, 6.6))
    for a, watts in ((-60, 15), (0, 15), (60, 12)):
        platz.light('Wasserturm • Dachstrahler', polar(3.4, a, 8.6), watts, .3, 'ffd79c', polar(.6, a, 10.6))
    platz.light('Wasserturm • Portal', (0, -3.3, 1.), 9., .3, 'ffbd6d')


# --- Sunken garden -----------------------------------------------------------------------

garten = platz.child(0, mitte)
becken, rinne = 5.2, 1.3                    # basin radius, half width of the channel


def halbkranz(f, r0, r1, z0, z1, mat, near=0., far=0., n=30):
    """Both halves of a ring, cut parallel to the axis for a path in front and the water behind."""
    for side in (-1, 1):
        rows = []
        for r, z in ((r0, z0), (r1, z1)):
            lo, hi = degrees(asin(min(1., near/r))), 180-degrees(asin(min(1., far/r)))
            rows += [polar(r, side*(lo+(hi-lo)*i/n), z) for i in range(n+1)]
        m = n+1
        f.shape(rows, [(i, m+i, m+i+1, i+1)[::-side] for i in range(n)], mat)


def ripple(r, a):
    return .014*sin(8.3*r-1.7)*exp(-.42*r)+.006*sin(2.1*r*cos(a)+4.7*r*sin(a))+.004*sin(5.9*r*cos(a)-1.3*r*sin(a))


def strahl(f, x, d, z, h, reach, a, mat='Gischt', r=.016, n=9, end=0.):
    """A ballistic jet that lands `reach` away in direction a."""
    points = []
    for i in range(n+1):
        t = i/n
        points.append((x+reach*t*sin(radians(a)), d-reach*t*cos(radians(a)), z+4*h*t*(1-t)+end*t))
    f.line(points, r, mat, 4)


def wasser():
    f = platz.child(name='Friedrichsplatz • Beckenrand')
    g = f.child(0, mitte)
    jet = platz.child(name='Friedrichsplatz • Fontänen')
    level = sohle+.12
    gap = degrees(asin((rinne+.24)/(becken+.3)))
    def disc(i, j):
        a, r = radians(i*5), .02+(becken+.05)*j/24
        return garten.p(r*sin(a), -r*cos(a), level+ripple(r, a))
    grid_mesh('Wasserbecken', 72, 24, disc, 'Fjord')
    def channel(i, j):
        p, q = -rinne+2*rinne*i/10, mitte+becken-.35+(5.+.35)*j/40
        return platz.p(p, q, level-.004+.006*sin(9*q+2*p)+.004*sin(4*p-5*q))
    grid_mesh('Wasserrinne', 10, 40, channel, 'Fjord')
    lathe(g, [(sohle-.05, 5.86), (sohle+.2, 5.86), (sohle+.25, 5.82), (sohle+.25, 5.3), (sohle+.2, 5.24),
              (sohle-.1, 5.24)], 'Werkstein', 66, -180+gap, 180-gap)
    # The channel meets the round basin between two pairs of sea creatures.
    top = -7.8
    for side in (-1, 1):
        f.box(side*(rinne+.17), (mitte+becken+top)/2-.05, sohle+.08, .34, top-mitte-becken+.2, .4, 'Werkstein')
        for q, r in ((-12.55, .62), (-8.2, .5)):
            f.box(side*(rinne+.42), q, sohle+.2, r+.16, r+.16, .62, 'Werkstein')
            f.box(side*(rinne+.42), q, sohle+.53, r+.26, r+.26, .08, 'Mainsandstein')
            t = platz.child(side*(rinne+.42), q, sohle+.57, turn=180+side*90 if q < -10 else 0,
                            name='Friedrichsplatz • Tritonen')
            loewe(t.child(0, 0, 0), 'Bronze' if q > -10 else 'Werkstein')
            if q < -10:
                t.lump(0, -.18, .62, .11, .1, .2, 'Werkstein', n=8, bands=5)
                t.lump(0, -.2, .88, .065, .065, .08, 'Werkstein', n=7, bands=4)
                t.tube((.08, -.2, .72), (.2, -.42, .84), .035, 'Werkstein', .025, 5)
                t.tube((-.08, -.2, .72), (-.18, -.06, .56), .035, 'Werkstein', .025, 5)
            strahl(jet, side*(rinne+.2), q-.1, sohle+.92, .34, .95, 90*-side, r=.02)
    # Water steps down from the terrace.
    steps = 6
    for i in range(steps):
        a, b = -4.05-i*.62, -4.05-(i+1)*.62
        z = level+.86*(1-(i+1)/steps)
        platz.child(name='Wassertreppe').face([(-rinne, b, z), (rinne, b, z), (rinne, a, z), (-rinne, a, z)], 'Fjord')
        drop = .86/steps
        jet.face([(-rinne, b-.01, z-drop), (rinne, b-.01, z-drop), (rinne, b-.01, z+.006), (-rinne, b-.01, z+.006)],
                 'Gischt')
        for side in (-1, 1):
            f.box(side*(rinne+.17), (a+b)/2, z-.1, .34, .62, .62, 'Werkstein')
    f.box(0, -3.98, level+.55, 2*rinne+.68, .16, .84, 'Werkstein')
    for x in (-.78, 0, .78):
        strahl(jet, x, -4.05, level+.95, .16, .95, 0, r=.024, end=-.3)

    # The tall centre jet stands in a stone bowl inside a crown of lower ones.
    g.tube((0, 0, sohle), (0, 0, level+.34), .34, 'Werkstein', .2, 14)
    lathe(g, [(level+.3, .2), (level+.36, .55), (level+.48, .8), (level+.54, .8), (level+.52, .7)], 'Werkstein', 24)
    h = jet.child(0, mitte)
    h.tube((0, 0, level+.4), (0, 0, level+3.1), .1, 'Gischt', .055, 8)
    h.tube((0, 0, level+3.1), (0, 0, level+3.9), .075, 'Gischt', .012, 7)
    for i in range(16):
        a = i*22.5
        strahl(h, *polar(.12, a, level+2.9-.5*(i%2)), .3+.22*(i%2), .5+.24*(i%3), a, r=.022, n=8, end=-2.4+.5*(i%2))
    for i in range(24):
        x, d, z = polar(3.6, i*15., level)
        strahl(h, x, d, z, 1.0, 2.3, i*15.+180, r=.017)
        kugel(h, *polar(1.32, i*15., level+.03), .06, 'Gischt', 5, 3)
    for i in range(5):
        garten.light('Friedrichsplatz • Wasserlicht', polar(1.5, i*72., level+.18), 20, .25, 'cfe6ff')
    for q in (-6.2, -9.6):
        platz.light('Friedrichsplatz • Rinnenlicht', (0, q, level+.3), 6, .2, 'bfe0ff')


def flor(f, r0, r1, a0, a1, z, rng, tones, density=70, h=.15):
    """Bedding plants: leaves below, a scatter of blossoms above."""
    count = round(density*abs(r1-r0)*radians(abs(a1-a0))*(r0+r1)/2)
    for i in range(count):
        r, a = rng.uniform(r0, r1), rng.uniform(a0, a1)
        x, d, _ = polar(r, a)
        tone = tones[int(len(tones)*(.5+.5*sin(a*.35+r*2.1)))%len(tones)]
        up_to = z+h*rng.uniform(.6, 1.2)
        s, t = rng.uniform(.05, .085), rng.uniform(0., pi)
        f.shape([(x+s*cos(t+j*pi/2), d+s*sin(t+j*pi/2), up_to-.02) for j in range(4)]+[(x, d, up_to+.035), (x, d, z)],
                [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], tone)
        if i%3 == 0:
            f.shape([(x-.09, d, z), (x+.09, d+.03, z), (x+.05, d-.02, up_to), (x-.05, d+.02, up_to)],
                    [(0, 1, 2, 3)], 'Hecke')


def kegel(f, x, d, z, h, r, mat, rng, n=9):
    """A clipped yew cone."""
    rows = [(0., .8), (.1, 1.), (.42, .72), (.76, .34), (1., .02)]
    f.shape([(x+r*k*rng.uniform(.93, 1.07)*cos(i*2*pi/n), d+r*k*rng.uniform(.93, 1.07)*sin(i*2*pi/n), z+h*t)
             for t, k in rows for i in range(n)],
            [(j*n+i, j*n+(i+1)%n, j*n+n+(i+1)%n, j*n+n+i) for j in range(4) for i in range(n)], mat)


def hecke(f, r, a0, a1, z, w, h, mat='Hecke', step=2.4):
    n = max(1, round(abs(a1-a0)/step))
    rng = Random(round(97*r+a0))
    rows = []
    for i in range(n+1):
        a, t = a0+(a1-a0)*i/n, h*rng.uniform(.93, 1.07)
        rows += [polar(r+k*w/2, a, z+v) for k, v in ((1, 0), (1.04, t*.85), (.7, t), (-.7, t), (-1.04, t*.85), (-1, 0))]
    flip = 1 if a1 > a0 else -1
    f.shape(rows, [(i*6+j, i*6+6+j, i*6+7+j, i*6+1+j)[::flip] for i in range(n) for j in range(5)]
            + [tuple(range(6))[::-flip], tuple(range(6*n, 6*n+6))[::flip]], mat)


def bank(f, r, a):
    s = spoke(f, r, a)
    for i in range(3):
        s.box(0, -.06+i*.075, .2, .72, .055, .03, 'Holz weiß')
    s.box(0, .15, .33, .72, .03, .15, 'Holz weiß')
    for x in (-.28, .28):
        s.box(x, .04, .09, .045, .24, .18, 'Eisen')


def gartenhof():
    kies = garten.child(name='Gravel')
    rasen = garten.child(name='Continuous park')
    beete = garten.child(name='Terrace flowers • Friedrichsplatz')
    eiben = garten.child(name='Clipped hedges • Friedrichsplatz')
    stein = garten.child(name='Friedrichsplatz • Einfassungen')
    rng = Random(1907)
    z = sohle+.045
    cut = rinne+.4
    halbkranz(kies, 5.8, 12.95, sohle, sohle, 'Kies', 0., cut, 60)
    # Inner lawn, then a ring of bedding with clipped cones.
    gap = degrees(asin(2.2/6.6))
    lathe(rasen, [(sohle, 7.15), (z, 7.13), (z, 5.95), (sohle, 5.93)], 'Rasen', 60, 12, 180-gap)
    lathe(rasen, [(sohle, 7.15), (z, 7.13), (z, 5.95), (sohle, 5.93)], 'Rasen', 60, -180+gap, -12)
    for side in (-1, 1):
        lo, hi = sorted((side*13., side*(180-gap-1)))
        flor(beete, 6.4, 6.95, lo, hi, z, rng, ('Rosen rot', 'Tagetes', 'Weißer Flor', 'Rosen rosa', 'Salbei'), 75)
        for i in range(8):
            a = side*(18+i*19.2)
            x, d, _ = polar(6.68, a)
            kegel(eiben, x, d, z, .95, .27, 'Eibe', rng)
        for i in range(17):
            a = side*(20+i*8.4)
            x, d, _ = polar(6.1, a)
            eiben.lump(x, d, z+.1, .13, .13, .12, 'Hecke', rng, 6)
        # Lawns between the radial paths, edged with roses.
        for a0, a1 in ((11., 49.), (57., 93.), (101., 137.), (145., 163.)):
            lo, hi = sorted((side*a0, side*a1))
            lathe(rasen, [(sohle, 11.38), (z, 11.36), (z, 8.72), (sohle, 8.7)], 'Rasen', max(4, round((hi-lo)/3)), lo, hi)
            for a, flip in ((lo, 1), (hi, -1)):
                rasen.face([polar(8.7, a, sohle), polar(11.38, a, sohle), polar(11.36, a, z), polar(8.72, a, z)][::flip],
                           'Rasen')
            tone = rng.choice((('Rosen rot', 'Rosen rosa'), ('Sonnenhut', 'Tagetes', 'Weißer Flor'),
                               ('Salbei', 'Weißer Flor', 'Rosen rosa')))
            flor(beete, 8.85, 9.2, lo+1.5, hi-1.5, z, rng, tone, 80)
            flor(beete, 10.9, 11.22, lo+1.5, hi-1.5, z, rng, tone[::-1], 70)
            hecke(eiben, 11.42, lo, hi, sohle, .16, .24)
            m = (lo+hi)/2
            # An oval bed in the middle of every lawn.
            x, d, _ = polar(10.05, m)
            for i in range(46):
                t, q = rng.uniform(0, 2*pi), rng.uniform(0, 1)**.5
                s = spoke(beete, 10.05, m)
                s.lump(q*cos(t)*.95, q*sin(t)*.42, z+.09, .07, .07, .06, rng.choice(tone), n=5)
            kegel(eiben, x, d, z, .6, .2, 'Eibe', rng)
    # Grass bank up to the street, with a hedge along the pavement.
    steps = 2.05
    halbkranz(rasen, 12.95, 14.55, sohle, .03, 'Rasen', 1.6, rinne+steps, 60)
    halbkranz(rasen, 14.55, 14.95, .03, .03, 'Rasen', 1.6, rinne+steps, 60)
    for side in (-1, 1):
        hi = 180-degrees(asin((rinne+steps)/14.75))-1
        for a0, a1 in ((8., 60.), (64., 118.), (122., hi)):
            lo, up_to = sorted((side*a0, side*a1))
            hecke(eiben, 14.75, lo, up_to, .02, .34, .4)
        # Stairs from the terrace beside the water, and from the avenue in front.
        for i in range(7):
            h = sohle*(i+1)/7
            q = -mitte-4.3-i*.27
            stein.box(side*(rinne+1.2), q, (sohle-.1+h)/2, 1.72, .28, h-sohle+.101, 'Werkstein')
        stein.box(side*(rinne+2.12), -mitte-5.2, -.12, .2, 2.3, .74, 'Werkstein')
        kugel(stein, side*(rinne+2.12), -mitte-6.3, .36, .13, 'Mainsandstein')
        stein.box(side*1.72, -13.75, -.15, .22, 2.1, .72, 'Werkstein')
        for q in (-12.8, -14.7):
            stein.box(side*1.72, q, -.05, .36, .36, .95, 'Werkstein')
            kugel(stein, side*1.72, q, .55, .17, 'Mainsandstein')
    for i in range(7):
        h = sohle+(i+1)*.08
        stein.box(0, -12.95-i*.27, (h+sohle-.1)/2, 3.22, .28, h-sohle+.1, 'Werkstein')
    for side in (-1, 1):
        for a, watts in ((24., 30.), (53., 30.), (97., 30.), (141., 30.), (160., 20.)):
            x, d, _ = lokal(garten.p(*polar(8.5, side*a)))
            city_lamp(x, d, sohle, 1.1, 'globe', watts)
        for a in (30., 66., 88.):
            x, d, _ = lokal(garten.p(*polar(12.75, side*a)))
            city_lamp(x, d, sohle, 1.1, 'globe', 24. if a > 60 else 0.)
    bänke = garten.child(name='Friedrichsplatz • Bänke')
    for side in (-1, 1):
        for a in (20, 32, 44, 70, 82):
            bank(bänke, 12.62, side*a)
        for a in (29, 41, 53, 79, 91, 115, 127):
            bank(bänke, 7.42, side*a)


def laube():
    """Two arcs of rose-covered pergola on the tower side of the garden."""
    f = garten.child(name='Friedrichsplatz • Laubengang')
    ranken = garten.child(name='Trailing flowers • Laubengang')
    rng = Random(4)
    for side in (-1, 1):
        a0, a1, n = 100., 160., 13
        for i in range(n+1):
            a = side*(a0+(a1-a0)*i/n)
            for r in (11.62, 12.62):
                x, d, _ = polar(r, a)
                f.box(x, d, sohle+.08, .2, .2, .18, 'Werkstein')
                f.tube((x, d, sohle+.1), (x, d, sohle+1.12), .062, 'Werkstein', .05, 7)
                f.box(x, d, sohle+1.14, .17, .17, .07, 'Werkstein')
                if rng.random() < .8:
                    for j in range(5):
                        t = rng.uniform(0, 2*pi)
                        ranken.lump(x+.08*cos(t), d+.08*sin(t), sohle+.2+j*.2, .1, .1, .15, 'Hecke', rng, 5)
        for r in (11.62, 12.62):
            lo, hi = sorted((side*(a0-1.4), side*(a1+1.4)))
            sector(f, r-.045, r+.045, lo, hi, sohle+1.17, sohle+1.27, 'Holz weiß', 26)
        for i in range(2*n+1):
            a = side*(a0+(a1-a0)*i/(2*n))
            f.tube(polar(11.35, a, sohle+1.31), polar(12.9, a, sohle+1.31), .036, 'Holz weiß', n=4)
        for i in range(150):
            r, a = rng.uniform(11.4, 12.85), side*rng.uniform(a0-1, a1+1)
            x, d, _ = polar(r, a)
            ranken.lump(x, d, sohle+1.36+rng.uniform(0, .1), .2, .2, .09, rng.choice(('Hecke', 'Eibe', 'Hecke')), rng, 6)
            if rng.random() < .75:
                ranken.lump(x+.07, d-.09, sohle+1.46, .06, .06, .05, rng.choice(('Rosen rosa', 'Rosen rot', 'Weißer Flor')), n=5)


def boden():
    def point(i, j):
        x, d = (i-90)*.6, j*.5-68.
        a = radians(turn)
        p, q = (x-2.2)*cos(a)+d*sin(a), d*cos(a)-(x-2.2)*sin(a)
        r = hypot(p, q-mitte)
        return xyz(x, d, -.02-1.1*(1-ease((r-14.15)/.7))-.3*max(0., d-9.4))
    grid_mesh('Road bed', 180, 160, point, 'Asphalt')




# --- The square: ring road, arcades, Rosengarten and Kunsthalle ---------------------------

def ringstraße():
    f = garten.child(name='Friedrichsplatz • Gehweg')
    m = garten.child(name='Marble tiles • Fahrbahn')
    # Pavement around the garden. It stops at the terrace of the tower.
    for side in (-1, 1):
        lo, hi = sorted((side*7., side*157.))
        lathe(f, [(-.4, 14.92), (.045, 14.94), (.05, 15.95), (-.1, 15.98)], 'Gehweg', 70, lo, hi)
        lathe(f, [(-.1, 18.75), (.05, 18.78), (.055, 24.4), (-.1, 24.45)], 'Gehweg', 70, *sorted((side*17.5, side*81.)))
        for i in range(30):
            a = side*(16+i*4.3)
            lathe(m, [(.0, 17.42), (.0, 17.34)], 'Markierung', 3, a, a+1.9)
    p = platz.child(name='Friedrichsplatz • Terrasse')
    lathe(p, [(-.4, 5.3), (.02, 5.28), (.02, 2.4)], 'Pflaster', 48)
    for a in range(0, 360, 15):
        if abs(a-180) < 140:
            lathe(platz.child(name='Friedrichsplatz • Terrasse, Einlagen'), [(.028, 5.05), (.028, 4.05)], 'Mainsandstein', 2, a-.7, a+.7)


eaves, crest = 2.86, 3.74
innen, außen = 20.2, 23.6


def bogenfeld(f, w, h, rise, breit, hoch, tief, mat, n=8):
    """One bay of an arcade: piers, spandrel and reveal around an open arch."""
    row = [(-w/2, 0.)]+[(-w/2*cos(i*pi/n), h-rise+rise*sin(i*pi/n)) for i in range(n+1)]+[(w/2, 0.)]
    f.face([(-breit/2, 0, 0), (-w/2, 0, 0), (-w/2, 0, h-rise), (-breit/2, 0, h-rise)], mat)
    f.face([(w/2, 0, 0), (breit/2, 0, 0), (breit/2, 0, h-rise), (w/2, 0, h-rise)], mat)
    f.face([(-breit/2, 0, h-rise), (-w/2, 0, h-rise), (-w/2, 0, hoch), (-breit/2, 0, hoch)], mat)
    f.face([(w/2, 0, h-rise), (breit/2, 0, h-rise), (breit/2, 0, hoch), (w/2, 0, hoch)], mat)
    for (a, u), (b, v) in zip(row[1:-1], row[2:-1]):
        f.face([(a, 0, u), (b, 0, v), (b, 0, hoch), (a, 0, hoch)], mat)
    for (a, u), (b, v) in zip(row, row[1:]):
        f.face([(a, 0, u), (a, tief, u), (b, tief, v), (b, 0, v)], mat)


def paar(f, g, x, z, w, h, gap, rng, warm=False, frame='Sandstein rosa'):
    """Coupled windows in one stone frame."""
    f.box(x, -.02, z+h/2, 2*w+gap+.14, .05, h+.14, frame)
    f.box(x, -.05, z-.08, 2*w+gap+.24, .1, .05, frame)
    pane = scheibe(rng, warm)
    for s in (-1, 1):
        u = x+s*(w+gap)/2
        g.face([(u-w/2, -.052, z), (u+w/2, -.052, z), (u+w/2, -.052, z+h), (u-w/2, -.052, z+h)], pane)
        g.box(u, -.056, z+.66*h, w, .012, .028, 'Holz weiß')
        g.box(u, -.056, z+.5*h, .024, .012, h, 'Holz weiß')


def arkaden(side):
    """One half of the Jugendstil crescent, 1899-1903, in red Main sandstone."""
    f = garten.child(name='Arkadenhäuser • Mauerwerk')
    z = garten.child(name='Arkadenhäuser • Zierrat')
    d = garten.child(name='Arkadenhäuser • Dächer')
    rng = Random(1903+side)
    start, stop, bays = 21., 78., 12
    step = (stop-start)/bays
    lo, hi = sorted((side*start, side*stop))
    wide = 2*außen*sin(radians(step/2))
    lathe(d, [(eaves-.02, außen+.12), (crest, außen-.5), (crest+.2, (innen+außen)/2), (crest, innen+.5),
              (eaves-.02, innen-.12)], 'Schiefer', 36, lo, hi)
    lathe(d, [(crest-.02, außen-.47), (crest+.05, außen-.5), (crest+.02, außen-.6)], 'Kupferpatina', 36, lo, hi)
    lathe(z, [(1.3, außen), (1.32, außen+.08), (1.41, außen+.1), (1.44, außen-.02)], 'Sandstein rosa', 36, lo, hi)
    lathe(z, [(eaves-.24, außen-.02), (eaves-.2, außen+.07), (eaves-.1, außen+.1), (eaves-.02, außen+.2),
              (eaves+.03, außen+.2), (eaves+.04, außen+.05)], 'Sandstein rosa', 36, lo, hi)
    lathe(f, [(1.3, außen-.1), (1.3, außen-1.05), (0, außen-1.05)], 'Putz creme', 36, lo, hi)
    lathe(f, [(eaves, innen), (0, innen)], 'Rotsandstein', 36, lo, hi)
    for a, flip in ((lo, 1), (hi, -1)):
        section = [(innen, 0), (außen, 0), (außen, eaves), (außen-.5, crest), ((innen+außen)/2, crest+.2),
                   (innen+.5, crest), (innen, eaves)]
        f.face([polar(r, a, h) for r, h in section][::flip], 'Rotsandstein')
    for k in range(bays):
        a = side*(start+(k+.5)*step)
        s = spoke(f, außen, a)
        t, w = s.child(name='Arkadenhäuser • Zierrat'), s.child(name='Arkadenhäuser • Fenster')
        giebel = k in (0, 5, 6, 11)
        bogenfeld(s, 1.36, 1.14, .6, wide+.02, 1.34, .3, 'Rotsandstein', 10)
        bogen(t, 0, 0, 1.36, 1.14, .6, -.045, .06, .11, 'Sandstein rosa', 10)
        t.box(0, -.06, 1.17, .16, .1, .26, 'Sandstein rosa')
        # Shops behind the arcade.
        w.face([(-.62, 1.03, .1), (.62, 1.03, .1), (.62, 1.03, .98), (-.62, 1.03, .98)], 'Schaufenster')
        for u in (-.62, -.2, .2, .62):
            w.box(u, 1.02, .52, .045, .04, 1.04, 'Holz weiß' if k%3 else 'Eisen')
        w.box(0, 1.0, 1.02, 1.36, .05, .09, rng.choice(('Bronze', 'Lack grün', 'Lack rot', 'Holz weiß')))
        s.face([(-wide/2-.01, 0, 1.34), (wide/2+.01, 0, 1.34), (wide/2+.01, 0, eaves-.02), (-wide/2-.01, 0, eaves-.02)],
               'Rotsandstein')
        for u in (-1, 1):
            t.box(u*wide/2, -.015, 2.05, .2, .09, 1.3, 'Sandstein rosa')
            t.box(u*wide/2, -.02, .6, .34, .1, 1.2, 'Rotsandstein')
        if giebel:
            t.prism([(-.86, eaves-.25), (.86, eaves-.25), (.86, 3.3)]
                    + [(.72*cos(i*pi/10), 3.36+.62*sin(i*pi/10)) for i in range(11)]+[(-.86, 3.3)],
                    -.07, .5, 'Rotsandstein')
            bogen(t, 0, 3.32, 1.36, .66, .62, -.12, .1, .1, 'Sandstein rosa', 10)
            for u in (-.42, 0, .42):
                scheitel(w, u, 2.92, .27, .62+(.12 if u == 0 else 0), .13, -.09, scheibe(rng, True), 6)
                bogen(t, u, 2.92, .27, .62+(.12 if u == 0 else 0), .13, -.11, .05, .045, 'Sandstein rosa', 6)
            kugel(t, 0, -.02, 4.14, .1, 'Sandstein rosa', 7)
            for u in (-.8, .8):
                kugel(t, u, 0, 3.42, .085, 'Sandstein rosa', 7)
            # A bay window with a balcony under the gable.
            t.box(0, -.18, 1.86, 1.12, .36, .84, 'Sandstein rosa')
            for u in (-.36, 0, .36):
                w.face([(u-.13, -.372, 1.6), (u+.13, -.372, 1.6), (u+.13, -.372, 2.16), (u-.13, -.372, 2.16)],
                       scheibe(rng, True))
            t.box(0, -.18, 2.32, 1.22, .44, .07, 'Kupferpatina')
            for u in range(9):
                t.box(-.56+u*.14, -.37, 2.45, .02, .02, .2, 'Eisen')
            t.box(0, -.37, 2.56, 1.16, .03, .03, 'Eisen')
        else:
            for u in (-.44, .44):
                paar(t, w, u, 1.56, .2, .52, .05, rng)
                paar(t, w, u, 2.24, .2, .34, .05, rng)
            # Slate dormer in the mansard.
            r = d.child(*polar(außen-.12, a, 2.98), turn=a)
            r.box(0, .2, .2, .62, .5, .42, 'Sandstein rosa')
            r.prism([(-.4, .4), (.4, .4), (.24, .54), (0, .6), (-.24, .54)], -.1, .62, 'Schiefer')
            for u in (-.14, .14):
                r.face([(u-.1, -.056, .06), (u+.1, -.056, .06), (u+.1, -.056, .36), (u-.1, -.056, .36)], scheibe(rng))
        c = spoke(d, (innen+außen)/2+.72, a-1.4*side)
        c.box(0, 0, crest+.12, .5, .42, .16, 'Kupferpatina')
        c.box(0, 0, crest+.21, .42, .34, .03, 'Fenster 2')
        if k%2:
            c = spoke(d, (innen+außen)/2+.5, a+1.2*side)
            c.box(0, 0, crest+.28, .34, .3, .62, 'Klinker')
            for u in (-.08, .08):
                c.tube((u, 0, crest+.58), (u, 0, crest+.74), .045, 'Ziegel hell', n=6)
    # The turret beside the avenue carries a copper bell and a small lantern.
    for a, r, k in ((side*(start-.6), außen-.62, 1.), (side*(stop+.6), außen-.62, .82)):
        c = garten.child(*polar(r, a), name='Arkadenhäuser • Mauerwerk')
        t, w, e = (c.child(name='Arkadenhäuser • '+n) for n in ('Zierrat', 'Fenster', 'Dächer'))
        R = .86*k
        lathe(c, [(0, R), (3.24, R)], 'Rotsandstein', 24)
        for h in (.0, 1.3, 2.62, 3.18):
            lathe(t, [(h, R), (h+.03, R+.08), (h+.11, R+.1), (h+.14, R-.02)], 'Sandstein rosa', 24)
        for i in range(8):
            b = i*45.+side*8
            u = spoke(w, R, b)
            for low, tall in ((1.6, .58), (2.32, .24), (2.84, .28)):
                scheitel(u, 0, low, .24, tall, .1, -.012, scheibe(rng, True), 5)
                bogen(spoke(t, R, b), 0, low, .24, tall, .1, -.04, .05, .045, 'Sandstein rosa', 5)
            scheitel(u, 0, .08, .36, .98, .18, -.012, 'Schaufenster', 6)
        lathe(e, [(3.3, R+.12), (3.42, R+.02), (3.66, R-.12), (3.96, R-.3), (4.2, R-.5), (4.32, .3), (4.36, .34),
                  (4.4, .22)], 'Kupferpatina', 24)
        lathe(e, [(4.4, .2), (4.7, .19)], 'Leuchtband', 10)
        for i in range(6):
            x, y, _ = polar(.23, i*60.)
            e.tube((x, y, 4.38), (x, y, 4.72), .028, 'Kupfer alt', n=5)
        lathe(e, [(4.7, .32), (4.78, .3), (4.95, .16), (5.12, .05), (5.2, .07), (5.28, .02), (5.62, .012)], 'Kupferpatina', 12)
    for i in range(5):
        a = side*(start+6+i*11.4)
        garten.light('Arkaden • Laterne', polar(außen-.5, a, 1.), 11., .25, 'ffb866')


def fensterreihe(f, xs, z, w, h, rng, frame='Sandstein rosa', warm=False, d=0.):
    """Framed panes with a transom."""
    for x in xs:
        f.box(x, d-.015, z+h/2, w+.12, .05, h+.12, frame)
        f.face([(x-w/2, d-.045, z), (x+w/2, d-.045, z), (x+w/2, d-.045, z+h), (x-w/2, d-.045, z+h)], scheibe(rng, warm))
        f.box(x, d-.05, z+.62*h, w, .012, .03, 'Holz weiß')
        f.box(x, d-.05, z+h/2, .026, .012, h, 'Holz weiß')


def dach(f, w, t, z, rise, mat, hip=.5, over=.12):
    """Hipped roof over a rectangle whose front edge is d=0."""
    a, b = w/2+over, t/2+over
    r = max(.02, a-hip*b)
    f.shape([(-a, -over, z), (a, -over, z), (a, t+over, z), (-a, t+over, z), (-r, t/2, z+rise), (r, t/2, z+rise)],
            [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], mat)


def rosengarten():
    """The congress hall of 1903: a giant arch between two squat towers."""
    f = spoke(garten, 20.3, 118.5, 0., 'Rosengarten')
    f = f.child(turn=180.)                  # the front looks at the fountain
    rng = Random(1903)
    red, pale = 'Rotsandstein', 'Sandstein rosa'
    f.box(0, 4.1, .06, 15.4, 9., .16, 'Gehweg')
    f.box(0, 2.6, 1.7, 4.6, 5.2, 3.4, red)
    gable = [(-2.3, 3.3), (2.3, 3.3)]+[(2.3*cos(i*pi/14), 3.4+1.5*sin(i*pi/14)) for i in range(15)]
    f.prism(gable, -.06, .6, red)
    bogen(f, 0, 3.4, 4.3, 1.45, 1.4, -.14, .1, .14, pale, 14)
    scheitel(f, 0, .3, 3.1, 2.9, 1.4, -.075, 'Schaufenster', 14)
    for i in range(5):
        for z, h in ((.34, .66), (1.12, .66), (1.92, .56 if i in (0, 4) else .86 if i in (1, 3) else 1.1)):
            x = (i-2)*.6
            f.face([(x-.24, -.082, z), (x+.24, -.082, z), (x+.24, -.082, z+h), (x-.24, -.082, z+h)], scheibe(rng, True))
    bogen(f, 0, .3, 3.1, 2.9, 1.4, -.2, .16, .22, pale, 14)
    for x in (-1.05, -.35, .35, 1.05):
        f.box(x, -.11, 1.55, .1, .1, 2.5, pale)
    for z in (1.05, 1.85):
        f.box(0, -.1, z, 3.1, .08, .1, pale)
    for i in range(5):
        f.box(0, -.5-.16*i, .16-.03*i, 4.4+.3*i, .3, .3-.05*i, 'Werkstein')
    n = 16                                  # barrel roof of the Mozart hall
    f.shape([(2.42*cos(i*pi/n), y, 3.36+1.42*sin(i*pi/n)) for y in (.5, 7.4) for i in range(n+1)],
            [(i, n+1+i, n+2+i, i+1) for i in range(n)], 'Kupferpatina')
    f.box(0, 5.9, 1.7, 4.8, 3., 3.4, red)
    for side in (-1, 1):
        t = f.child(side*3.15, -.25)
        t.box(0, .85, 2.15, 1.7, 1.7, 4.3, red)
        for z in (1.45, 2.7, 4.1, 4.34):
            t.box(0, .85, z, 1.86, 1.86, .1, pale)
        for x in (-.8, .8):
            t.box(x, 0, 2.1, .16, .1, 4.2, pale)
        for z, h in ((.35, .85), (1.7, .72)):
            scheitel(t, 0, z, .5, h, .25, -.03, scheibe(rng, True), 8)
            bogen(t, 0, z, .5, h, .25, -.08, .08, .08, pale, 8)
        for x in (-.42, 0, .42):
            scheitel(t, x, 3.02, .24, .82, .12, -.03, 'Tiefe', 6)
            bogen(t, x, 3.02, .24, .82, .12, -.07, .07, .05, pale, 6)
        flank = t.child(side*-.85, .85, turn=90*side*-1)
        for z, h in ((1.7, .72), (3.05, .8)):
            scheitel(flank, 0, z, .5, h, .25, -.02, scheibe(rng, True), 8)
        c = t.child(0, .85, 4.38)
        lathe(c, [(0, 1.36), (.12, 1.3), (.5, .98), (.82, .5), (.94, .42), (1.16, .4), (1.24, .5), (1.4, .3), (1.62, .07), (2.1, .012)],
              'Kupferpatina', 4, 45, 405)
        w = f.child(side*5.7, .5)
        w.box(0, 1.9, 1.2, 3.5, 3.8, 2.4, red)
        w.box(0, 1.9, 1.26, 3.6, 3.9, .1, pale)
        w.box(0, 1.9, 2.42, 3.66, 3.96, .12, pale)
        dach(w, 3.5, 3.8, 2.46, 1.1, 'Schiefer')
        for x in (-1.2, -.4, .4, 1.2):
            scheitel(w, x, .1, .56, .98, .28, -.03, 'Schaufenster', 8)
            bogen(w, x, .1, .56, .98, .28, -.08, .08, .08, pale, 8)
        fensterreihe(w, (-1.25, -.75, -.25, .25, .75, 1.25), 1.5, .26, .62, rng, warm=True)
        for x in (-.9, 0, .9):
            r = w.child(x, .5, 2.72)
            r.box(0, 0, .12, .42, .5, .36, red)
            r.prism([(-.3, .3), (.3, .3), (0, .6)], -.3, .6, 'Kupferpatina')
            r.face([(-.13, -.26, 0), (.13, -.26, 0), (.13, -.26, .27), (-.13, -.26, .27)], scheibe(rng, True))
    # The glass wing of 2007 behind it.
    f.box(1.2, 7.9, 1.45, 11.4, 1.3, 2.9, 'Glasfassade')
    f.box(1.2, 7.9, 2.95, 11.8, 1.6, .12, 'Putz weiß')
    for a in (-60., -20., 20., 60.):
        f.light('Rosengarten • Strahler', (a/14, -1.5, .5), 11, .3, 'ffb96c', (a/16, 0., 3.))


def kunsthalle():
    """Hermann Billing's gallery of 1907 with the mesh-clad cubes of 2017 behind it."""
    f = spoke(garten, 21.2, -119., 0., 'Kunsthalle')
    f = f.child(turn=180.)
    red, pale = 'Rotsandstein', 'Sandstein rosa'
    f.box(0, 4.2, .06, 17., 9.2, .16, 'Gehweg')
    f.box(0, 1.6, 1.5, 3.4, 3.4, 3., red)
    f.prism([(-1.86, 3.), (1.86, 3.), (1.2, 3.56), (0, 3.86), (-1.2, 3.56)], -.16, .7, pale)
    f.box(0, -.04, 2.94, 3.6, .24, .14, pale)
    scheitel(f, 0, .2, 1.1, 1.9, .55, -.11, 'Leuchtband', 10)
    bogen(f, 0, .2, 1.1, 1.9, .55, -.2, .14, .18, pale, 10)
    for x in (-1.3, -.86, .86, 1.3):
        f.tube((x, -.2, .2), (x, -.2, 2.72), .12, pale, .1, 9)
        f.box(x, -.2, 2.78, .3, .3, .14, pale)
    for i in range(5):
        f.box(0, -.55-.17*i, .16-.03*i, 3.6+.3*i, .3, .3-.05*i, 'Werkstein')
    c = f.child(0, 1.7, 3.)
    lathe(c, [(0, 1.7), (.3, 1.66), (.34, 1.76), (.44, 1.74), (.72, 1.56), (1.06, 1.12), (1.28, .56), (1.34, .4)], 'Kupferpatina', 24)
    lathe(c, [(1.32, .36), (1.62, .34)], 'Leuchtband', 12)
    lathe(c, [(1.6, .46), (1.68, .4), (1.86, .12), (2.2, .012)], 'Kupferpatina', 12)
    for side in (-1, 1):
        w = f.child(side*4.2, .3)
        w.box(0, 2.1, 1.1, 5., 4.2, 2.2, red)
        w.box(0, 2.1, .32, 5.12, 4.32, .12, pale)
        w.box(0, 2.1, 2.24, 5.2, 4.4, .14, pale)
        for x in (-1.9, -.95, 0, .95, 1.9):
            # Blind niches with statues, as on the windowless picture rooms.
            scheitel(w, x, .5, .56, 1.42, .28, -.02, 'Tiefe', 8)
            bogen(w, x, .5, .56, 1.42, .28, -.08, .08, .08, pale, 8)
            w.box(x, -.02, .56, .3, .16, .12, pale)
            w.lump(x, -.04, 1., .1, .08, .32, 'Werkstein', n=7, bands=5)
            w.lump(x, -.05, 1.4, .055, .055, .07, 'Werkstein', n=6)
        w.box(0, 2.1, 2.44, 4.4, 3.6, .3, 'Kupfer alt')
        w.shape([(-2.1, .5, 2.6), (2.1, .5, 2.6), (2.1, 3.7, 2.6), (-2.1, 3.7, 2.6), (-1.6, 2.1, 3.06), (1.6, 2.1, 3.06)],
                [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], 'Glasfassade')
    for x, w, h in ((-5., 5., 3.1), (0., 4.2, 3.7), (4.9, 4.8, 3.3)):
        f.box(x, 7., h/2, w, 3.2, h, 'Bronzegewebe')
        for i in range(round(w/.3)):
            f.box(x-w/2+.15+i*.3, 5.38, h/2, .05, .06, h*.96, 'Beton')
        f.box(x+.1*w, 5.35, .7*h, .5*w, .05, .5, 'Schaufenster')
    for x in (-3.4, 0., 3.4):
        f.light('Kunsthalle • Strahler', (x, -1.6, .5), 9, .3, 'ffbd74', (x, 0., 2.6))


ring = 5.65                                 # d of the tram tracks on the Kaiserring


def mast(f, x, d, h, arms=(-1, 1)):
    f.tube((x, d, 0), (x, d, h), .035, 'Eisen', .022, 6)
    for a in arms:
        f.tube((x, d, h*.93), (x, d+a*.42, h*.95), .014, 'Eisen', n=4)
        f.tube((x, d, h), (x, d+a*.42, h*.95), .008, 'Eisen', n=3)


def kaiserring():
    """Trams, traffic and plane trees between the tower and the first blocks."""
    f = Frame('Kaiserring • Gleise')
    m = Frame('Marble tiles • Kaiserring')
    g = Frame('Continuous park')
    f.box(0, ring, .0, 62., 1.56, .1, 'Gehweg')
    g.face([(-31, ring-.7, .058), (31, ring-.7, .058), (31, ring+.7, .058), (-31, ring+.7, .058)], 'Rasen')
    for track in (-.36, .36):
        for r in (-.13, .13):
            f.box(0, ring+track+r, .066, 62., .03, .03, 'Schiene')
    for d in (ring-1.42, ring+1.36):
        for i in range(30):
            m.face([(-29+i*2, d, .0), (-28+i*2, d, .0), (-28+i*2, d+.05, .0), (-29+i*2, d+.05, .0)], 'Markierung')
    w = Frame('Kaiserring • Oberleitung')
    for i in range(10):
        mast(w, -26+i*5.8, ring, 1.7)
    for track in (-.36, .36):
        w.tube((-31, ring+track, 1.44), (31, ring+track, 1.44), .008, 'Eisen', n=3)
        w.tube((-31, ring+track, 1.6), (31, ring+track, 1.6), .006, 'Eisen', n=3)
    straßenbahn(Frame('Kaiserring • Linie 3', -7.4, ring-.36, .07), 6., .44)
    straßenbahn(Frame('Kaiserring • Linie 4', 12.6, ring+.36, .07, 180.), 6., .44)
    straßenbahn(Frame('Kaiserring • Linie 5', -21.5, ring+.36, .07, 180.), 6., .44)
    for x in (-19., -5.6, 9.4, 21.):
        w.light('Kaiserring • Licht', (x, ring, 1.62), 26., .2, 'ffc684')
    # Stop: raised platforms and glass shelters.
    h = Frame('Kaiserring • Haltestelle')
    for x, d in ((-15.6, ring-.93), (8.2, ring-.93), (-13., ring+.93)):
        h.box(x, d, .07, 5.6, .42, .16, 'Pflaster')
        for u in (-1.4, 1.):
            h.box(x+u, d, .74, 1.5, .44, .04, 'Glasfassade')
            for v in (-.7, .7):
                h.tube((x+u+v, d+.14, .14), (x+u+v, d+.14, .74), .018, 'Eisen', n=4)
            h.box(x+u, d+.16, .42, 1.36, .015, .42, 'Glas')
            h.box(x+u, d, .7, 1.2, .06, .03, 'Leuchtband')
        h.box(x+2.4, d, .6, .05, .05, .9, 'Eisen')
        h.box(x+2.4, d, .98, .5, .05, .2, 'Bahn blau')
    rng = Random(12)
    colours = ('b3261e', 'eee9dc', '2f5b8c', '3a3b42', 'b9bdc0', '55705b', 'c79b3b')
    for d, turned, xs in ((ring-1.2, 0., (-24., -17.2, -11.8, -4.1, 9.6, 14.2, 19.8)),
                          (ring+1.14, pi, (-19.4, -14.6, -9.2, -3.3, 7.8, 12.1, 17.3, 23.6))):
        for x in xs:
            saloon('Kaiserring • Wagen', x+rng.uniform(-.6, .6), d, .0, .84, turned, rng.choice(colours), taxi=rng.random() < .15)


def vorplatz():
    """Plane trees and lawns either side of the tower, up to the kerb of the ring."""
    f, g = Frame('Friedrichsplatz • Vorplatz'), Frame('Continuous park')
    rng = Random(6)
    f.face([(-2.95, -3.35, .0), (7.9, -2.35, .0), (7.9, ring-1.9, .0), (-2.95, ring-1.9, .0)], 'Pflaster')
    f.box(2.5, ring-1.88, -.05, 10.9, .08, .1, 'Werkstein')
    for side in (-1, 1):
        edge = [lokal(garten.p(*polar(15.97, side*(108+i*2.6)))) for i in range(21)]
        for a, b in zip(edge, edge[1:]):
            if side > 0:
                a, b = b, a
            f.face([(a[0], a[1], .05), (b[0], b[1], .05), (b[0], ring-1.9, .05), (a[0], ring-1.9, .05)], 'Gehweg')
        far, near = edge[0], edge[-1]
        f.box((far[0]+near[0])/2, ring-1.88, -.02, abs(far[0]-near[0]), .08, .16, 'Werkstein')
        f.box(far[0], (far[1]+ring-1.9)/2, -.02, .08, ring-1.9-far[1], .16, 'Werkstein')
        lawn = [lokal(garten.p(*polar(17.2, side*(118+i*2.4)))) for i in range(15)]
        lawn = [(x, d) for x, d, _ in lawn if d < 2.4]
        for a, b in zip(lawn, lawn[1:]):
            if side > 0:
                a, b = b, a
            g.face([(*a, .09), (*b, .09), (b[0], 2.7, .09), (a[0], 2.7, .09)], 'Rasen')
        blumen = Frame('Terrace flowers • Vorplatz')
        for i in range(90):
            t = rng.uniform(0, 1)
            x, d = lawn[0][0]+(lawn[-1][0]-lawn[0][0])*t, rng.uniform(1.9, 2.4)
            blumen.lump(x, d, .15, .08, .08, .08, rng.choice(('Rosen rot', 'Weißer Flor', 'Tagetes')), n=5)
        for i in range(6):
            x, d, _ = lokal(garten.p(*polar(18.7, side*(127+i*5.1))))
            baum(x, d, .05, rng.uniform(2.1, 2.5), 1.02, rng, 1.9)
        for i in range(4):
            x, d, _ = lokal(garten.p(*polar(16.6, side*(112+i*13))))
            city_lamp(x, d, .05, 1.15, 'double', 0 if i%2 else 24., radians(turn))


def stadthaus(f, w, t, h, wall, roof, rng, stein='Werkstein', vorn=True, hinten=True):
    """A five-storey town house near the viewer. The street side is d=0."""
    f.box(0, t/2, h/2-.05, w, t, h+.1, wall)
    floors = max(3, round(h/.74))
    storey = (h-.1)/floors
    n = max(2, round(w/.72))
    xs = [(i-(n-1)/2)*w/n for i in range(n)]
    rear = f.child(d=t, turn=180)
    for face, wanted in ((f, vorn), (rear, hinten)):
        if not wanted:
            continue
        for j in range(floors):
            z = .1+j*storey
            if j == 0 and face is f:
                for x in xs:
                    face.box(x, -.01, .36, .54, .05, .62, stein)
                    face.face([(x-.22, -.04, .06), (x+.22, -.04, .06), (x+.22, -.04, .6), (x-.22, -.04, .6)], 'Schaufenster')
                face.box(0, -.12, .74, w*.96, .3, .05, rng.choice(('Lack rot', 'Lack grün', 'Holz weiß', 'Lack blau')))
            else:
                fensterreihe(face, xs, z+.13, .27, .44, rng, stein)
        face.box(0, -.04, .82, w, .1, .06, stein)
        face.box(0, -.05, h-.03, w+.02, .16, .12, stein)
        if face is rear:
            # Balconies in one column of the yard side.
            x = rng.choice(xs)
            for j in range(1, floors):
                z = .1+j*storey
                face.box(x, -.24, z+.04, .8, .46, .05, 'Beton')
                face.box(x, -.46, z+.2, .8, .03, .28, rng.choice(('Eisen', 'Holz weiß')))
                for u in (-.39, .39):
                    face.box(x+u, -.24, z+.2, .03, .46, .28, 'Eisen')
                if rng.random() < .6:
                    f.child(name='Terrace flowers • Balkone').lump(-x+rng.uniform(-.2, .2), t+.47, z+.36, .16, .07, .08,
                                                                   rng.choice(('Rosen rot', 'Rosen rosa', 'Tagetes')), rng, 6)
    a = w/2+.01
    if roof in ('Kiesdach', 'Bitumen'):
        f.box(0, t/2, h+.09, w, t, .2, wall)
        f.face([(-a+.1, .1, h+.2), (a-.1, .1, h+.2), (a-.1, t-.1, h+.2), (-a+.1, t-.1, h+.2)], roof)
        f.box(.2*w, t*.55, h+.48, .8, .8, .6, wall)
        f.box(-.22*w, t*.5, h+.24, .4*w, .6*t, .05, 'Holz weiß')
        for i in range(5):
            f.child(name='Terrace flowers • Dachgarten').lump(-.4*w+i*.1*w, t*.82, h+.36, .13, .13, .16,
                                                              rng.choice(('Hecke', 'Eibe', 'Rosen rosa')), rng, 6)
        return
    rise = rng.uniform(1.05, 1.3)
    rows = ([(-.12, 0), (.3, .82), (t/2, 1.12), (t-.3, .82), (t+.12, 0)] if roof == 'Schiefer' else
            [(-.14, 0), (t/2, rise), (t+.14, 0)])
    m = len(rows)
    f.shape([(x, d, h+z) for x in (-a, a) for d, z in rows],
            [(i, m+i, m+i+1, i+1) for i in range(m-1)]+[tuple(range(m)), tuple(range(2*m-1, m-1, -1))], roof)
    for face in ((f, rear) if hinten else (f,)):
        count = 2 if w > 2.4 else 1
        for i in range(count):
            r = face.child((i-(count-1)/2)*w*.46, .34, h+.12)
            r.box(0, .2, .26, .5, .66, .52, wall)
            r.prism([(-.33, .5), (.33, .5), (0, .8)], -.22, .9, roof)
            r.box(0, -.14, .27, .36, .03, .4, 'Holz weiß')
            r.face([(-.14, -.16, .1), (.14, -.16, .1), (.14, -.16, .44), (-.14, -.16, .44)], scheibe(rng))
    for x in (-.34*w, .3*w):
        if rng.random() < .8:
            z = h+(1.12 if roof == 'Schiefer' else rise)
            f.box(x, t/2+.2, z-.05, .3, .3, .7, 'Klinker')
            f.box(x, t/2+.2, z+.31, .36, .36, .05, 'Werkstein')
            for u in (-.07, .07):
                f.tube((x+u, t/2+.2, z+.3), (x+u, t/2+.2, z+.46), .045, 'Ziegel hell', n=6)


def wagen(f, r, a, rng, back=False, length=.98):
    x, d, _ = lokal(f.p(*polar(r, a)))
    saloon('Friedrichsplatz • Wagen', x, d, .0, length, radians(a+turn)+(pi if back else 0.), rng.choice(autos))


autos = ('b3261e', 'eee9dc', '2f5b8c', '3a3b42', 'b9bdc0', '55705b', 'c79b3b', '7c2f2b')


def augustaanlage():
    """The boulevard of plane trees that runs up to the garden gate."""
    f = platz.child(name='Augustaanlage • Bordsteine')
    g = platz.child(name='Continuous park')
    m = platz.child(name='Marble tiles • Augustaanlage')
    beet = platz.child(name='Terrace flowers • Augustaanlage')
    rng = Random(1907)
    near, far = -70., -37.6
    f.box(0, (near+far)/2, -.02, 3.7, far-near, .18, 'Werkstein')
    g.face([(-1.72, near, .078), (1.72, near, .078), (1.72, far-.12, .078), (-1.72, far-.12, .078)], 'Rasen')
    for side in (-1, 1):
        lo, hi = sorted((side*5.3, side*7.7))
        f.face([(lo, near, .05), (hi, near, .05), (hi, -42.2, .05), (lo, -42.2, .05)], 'Gehweg')
        f.box(side*5.3, (near-42.2)/2, -.02, .1, -42.2-near, .15, 'Werkstein')
        for i in range(17):
            q = -41.-i*1.75
            m.face([(side*3.52-.035, q-.8, .0), (side*3.52+.035, q-.8, .0), (side*3.52+.035, q, .0), (side*3.52-.035, q, .0)],
                   'Markierung')
        for i in range(8):
            q = -43.4-i*3.
            x, d = plan(side*1.05, q)
            baum(x, d, .06, rng.uniform(2.2, 2.6), 1.05, rng, 1.7)
            if i%2 == 0:
                x, d = plan(side*6., q-1.4)
                baum(x, d, .05, rng.uniform(1.9, 2.2), .9, rng, 1.4)
            else:
                x, d = plan(side*5.6, q-1.4)
                city_lamp(x, d, .05, 1.5, 'modern', 52. if i in (1, 3) else 0.)
        for i, (q, s) in enumerate(((-41.6, 1), (-47.2, 1), (-51., 1), (-56.4, 1), (-45., 0), (-49.4, 0), (-54., 0))):
            x, d = plan(side*(2.75 if s else 4.4), q+rng.uniform(-.8, .8))
            saloon('Augustaanlage • Wagen', x, d, .0, 1., radians(turn+90*side), autos[(i*3+side) % 8], taxi=q == -47.2)
    for i in range(240):
        p, q = rng.uniform(-1., 1.), rng.uniform(-41.2, -38.4)
        if hypot(p, (q+39.8)/1.3) < 1:
            beet.lump(p, q, .15, .085, .085, .08, ('Rosen rot', 'Weißer Flor', 'Tagetes')[int(2.99*hypot(p, (q+39.8)/1.3))], n=5)
    # Zebra crossings where the avenue meets the ring.
    for side in (-1, 1):
        for i in range(7):
            m.face([(side*(2.2+i*.44)-.12, -37.4, .0), (side*(2.2+i*.44)+.12, -37.4, .0), (side*(2.2+i*.44)+.12, -36.2, .0),
                    (side*(2.2+i*.44)-.12, -36.2, .0)], 'Markierung')


def höfe():
    """Yards, garages and gardens behind the crescents, then the street and the next row of houses."""
    rng = Random(1905)
    f = garten.child(name='Höfe • Mauern')
    g = garten.child(name='Continuous park')
    hecken = garten.child(name='Clipped hedges • Höfe')
    for side in (-1, 1):
        lathe(f, [(-.1, 27.65), (.05, 27.68), (.05, 30.9), (-.1, 30.93)], 'Gehweg', 40, *sorted((side*16.5, side*96.)))
        for i in range(12):
            a = side*(20.+i*6.2)
            kind = (i+1)%4
            if kind == 0:
                sector(f, 28.3, 30.2, a-2.4, a+2.4, .05, .78, rng.choice(('Putz creme', 'Klinker', 'Putz weiß')), 3)
                lathe(f, [(.78, 30.3), (.84, 30.3), (.84, 28.2), (.78, 28.2)], 'Bitumen', 3, a-2.5, a+2.5)
                for k in (-1.4, 0, 1.4):
                    t = spoke(f, 30.2, a+k)
                    t.face([(-.28, -.02, .08), (.28, -.02, .08), (.28, -.02, .62), (-.28, -.02, .62)],
                           rng.choice(('Holz weiß', 'Lack grün', 'Putz grau')))
            else:
                lathe(g, [(.06, 30.4), (.09, 30.38), (.09, 28.22), (.06, 28.2)], 'Rasen', 4, a-2.5, a+2.5)
                hecke(hecken, 30.5, a-2.5, a+2.5, .05, .22, .34)
                for k in (-2.6, 2.6):
                    sector(f, 28.1, 30.6, a+k-.1, a+k+.1, .05, .42, 'Klinker', 1)
                x, d, _ = lokal(garten.p(*polar(29.2+rng.uniform(-.3, .3), a+rng.uniform(-1, 1))))
                baum(x, d, .06, rng.uniform(1.35, 1.7), .66, rng, rng.choice((1.2, 1.8, 2.6)), 8, 56, 'Höfe')
        for i in range(9):
            if rng.random() < .75:
                wagen(garten, 27.1, side*(25+i*6.4+rng.uniform(-1, 1)), rng, side < 0)
        for a in (33., 58.):
            wagen(garten, 25.4, side*(a+rng.uniform(-4, 4)), rng, side > 0)
        for i in range(5):
            x, d, _ = lokal(garten.p(*polar(27.9, side*(26+i*12.5))))
            city_lamp(x, d, .05, 1.4, 'modern', 30. if i%2 else 0.)


def hinterhof(r, lo, hi, rng, side):
    """The garden behind one town house, on the side we look at, with the back lane beyond its wall."""
    mauer, park = garten.child(name='Höfe • Mauern'), garten.child(name='Continuous park')
    mid = (lo+hi)/2
    sector(mauer, r-.05, r+.62, lo, hi, -.1, .06, 'Gehweg', 3)
    lathe(park, [(.03, r+2.98), (.05, r+2.96), (.05, r+.64), (.03, r+.62)], 'Rasen', 4, lo, hi)
    lathe(mauer, [(-.1, r+3.1), (.4, r+3.1), (.4, r+2.98), (-.1, r+2.98)], 'Klinker', 4, lo, hi)
    lathe(mauer, [(.4, r+3.14), (.45, r+3.14), (.45, r+2.94), (.4, r+2.94)], 'Werkstein', 4, lo, hi)
    spoke(garten, r+1.76, lo, 0., 'Clipped hedges • Höfe').box(0, 0, .19, .15, 2.3, .34, 'Hecke')
    beet = spoke(garten, r+1.8, hi, 0., 'Terrace flowers • Höfe')
    tones = rng.sample(('Rosen rot', 'Rosen rosa', 'Tagetes', 'Weißer Flor', 'Salbei', 'Sonnenhut'), 2)
    for i in range(9):
        beet.lump(-.26+rng.uniform(-.06, .06), -.95+i*.23, .11, .11, .11, .1, rng.choice(tones), rng, 5)
    at = spoke(garten, r+rng.uniform(1.9, 2.3), mid+rng.uniform(-.8, .8)).p(0, 0, 0)
    if rng.random() < .7:
        x, d, _ = lokal(at)
        baum(x, d, .03, rng.uniform(1.4, 1.75), .68, rng, rng.choice((1.3, 1.9, 2.5)), 8, 56, 'Höfe')
    else:
        shed = spoke(garten, r+2.35, mid+.9, 0., 'Höfe • Mauern')
        shed.box(0, 0, .36, .95, .8, .72, rng.choice(('Holz weiß', 'Lack grün', 'Klinker')))
        shed.shape([(-.55, -.48, .72), (.55, -.48, .72), (.55, .48, .72), (-.55, .48, .72), (-.55, 0, .96), (.55, 0, .96)],
                   [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], 'Bitumen')
    wagen(garten, r+3.8, mid, rng, side > 0)


def vordergrund():
    """The next row of town houses frames the lower edge."""
    rng = Random(1911)
    walls = ('Putz creme', 'Putz ocker', 'Putz weiß', 'Putz rosé', 'Klinker', 'Putz grau', 'Sandstein rosa')
    roofs = ('Ziegel rot', 'Ziegel braun', 'Schiefer', 'Ziegel hell', 'Ziegel rot', 'Kiesdach')
    pflaster, höfchen = garten.child(name='Höfe • Mauern'), Random(1908)
    for side in (-1, 1):
        for lo, hi, r in ((13., 34., 38.4), (34., 52., 36.6), (52., 76., 33.6)):
            lathe(pflaster, [(-.1, r-1.7), (.05, r-1.68), (.05, r+.6)], 'Gehweg', 12, *sorted((side*lo, side*hi)))
        for i in range(5):
            a = side*(19.+i*7.4)
            r = 36.4-5.6*ease((abs(a)-30.)/42.)
            x, d, _ = lokal(garten.p(*polar(r+.5, a)))
            baum(x, d, .05, rng.uniform(1.5, 1.9), .74, rng, rng.choice((1.3, 1.9)), 8, 56, 'Häuserzeile')
            wagen(garten, r-1., a+3.4, rng, side < 0)
        a = 11.9
        while a < 74.:
            r = 38.5-5.6*ease((a-30.)/42.)
            w = rng.uniform(2.7, 3.7)
            step = degrees(w/r)
            f = spoke(garten, r, side*(a+step/2), .0, 'Häuserzeile').child(turn=180.)
            stadthaus(f, w+.03, 2.9, rng.uniform(3., 3.7), rng.choice(walls), rng.choice(roofs), rng)
            x, d, _ = lokal(garten.p(*polar(r+4.5, side*(a+step/2))))
            u, top = lens.see(x, d, 0.)
            if abs(u) < 26 and top < 1.06:
                hinterhof(r+2.9, *sorted((side*a, side*(a+step))), höfchen, side)
            a += step
    for side in (-1, 1):
        # Side streets out of the picture, seen between the crescents and the museums.
        for i in range(4):
            f = spoke(garten, 31.4+i*.0, side*(84.+i*6.), .0, 'Häuserzeile').child(turn=180.)
            stadthaus(f, 3.32, 2.9, rng.uniform(3., 3.6), walls[(i*2+side)%7], roofs[(i+side)%5], rng)


def passanten():
    """Walkers on the garden paths, the pavements and the ring."""
    rng = Random(1896)
    coats = ('263950', '5f9eaf', '8c2f34', 'e59429', 'f2e4c4', '8f4832', 'c9707a', '3c5b46', 'd8d5cf', '5b4b7a')
    paths = []
    def group_at(r, a, level, count):
        x, d, _ = lokal(garten.p(*polar(r, a)))
        paths.append((x, d, level, count))
    for i in range(34):
        group_at(rng.uniform(7.7, 8.4), rng.choice((-1, 1))*rng.uniform(4., 154.), sohle, rng.choice((1, 2, 2, 3)))
    for i in range(24):
        group_at(rng.uniform(11.9, 12.4), rng.choice((-1, 1))*rng.uniform(12., 96.), sohle, rng.choice((1, 2, 2, 4)))
    for i in range(26):
        group_at(rng.uniform(15.1, 15.7), rng.choice((-1, 1))*rng.uniform(12., 150.), .05, rng.choice((1, 2, 3)))
    for i in range(26):
        group_at(rng.uniform(23.7, 24.2), rng.choice((-1, 1))*rng.uniform(22., 78.), .055, rng.choice((1, 2, 2)))
    for i in range(18):
        x, d = plan(rng.choice((-1, 1))*rng.uniform(5.8, 7.4), rng.uniform(-60., -42.))
        paths.append((x, d, .05, rng.choice((1, 2, 2, 3))))
    for i in range(18):
        group_at(rng.uniform(16., 19.), rng.choice((-1, 1))*rng.uniform(148., 160.), .05, rng.choice((1, 2, 3)))
    for x, d, count in ((-16.4, ring-.93, 3), (-14.7, ring-.93, 2), (7.4, ring-.93, 3), (9.6, ring-.93, 2), (-12.2, ring+.93, 3)):
        paths.append((x, d, .15, count))
    for i in range(6):
        x, d = plan(rng.uniform(-1.4, 1.4), rng.uniform(-37., -33.6))
        paths.append((x, d, -.0, rng.choice((1, 2))))
    strollers('Friedrichsplatz • Passanten', 1896, paths, coats, .4)
    paths = []
    for i in range(30):
        paths.append((rng.uniform(-24., 24.), rng.uniform(7.75, 8.35), .02, rng.choice((1, 2, 2, 3))))
    strollers('Kaiserring • Passanten', 1897, paths, coats, .3)
    f = Frame('Friedrichsplatz • Cafés')
    for i in range(22):
        side = 1 if i%2 else -1
        if i < 12:
            x, d, _ = lokal(garten.p(*polar(16.9+.95*(i//2%3), side*(151.+3.1*(i//6)))))
        else:
            x, d, _ = lokal(garten.p(*polar(24.05, side*(27.+11.*(i-12)/2))))
        c = f.child(x, d, .05)
        c.tube((0, 0, 0), (0, 0, .62), .014, 'Eisen', n=4)
        tone = ('Weißer Flor', 'Lack rot', 'Weißer Flor', 'Tagetes')[i%4]
        lathe(c, [(.5, .36), (.53, .36), (.66, .02)], tone, 8)
        c.tube((0, 0, .2), (0, 0, .22), .13, 'Holz weiß', n=8)
        for j in range(3):
            c.box(.2*cos(j*2.1), .2*sin(j*2.1), .1, .1, .1, .2, 'Holz weiß')
    for a, back in ((24, 0), (47, 1), (71, 0), (-36, 1), (-58, 0), (-88, 1), (93, 0), (-14, 0)):
        wagen(garten, 16.8 if back else 18.1, a+rng.uniform(-3, 3), rng, back, .94)


# --- Quadrate: the chessboard behind the ring ----------------------------------------------
# West of the Kaiserring everything is drawn in street metres: P to the right of the Planken,
# Q away from the ring, h upwards. The scale shrinks with Q, so the grid runs to one vanishing
# point and the Rhine, the chemical works and the vineyards fit in behind it.

reach, first = 38., 8.6
vanish, horizon, start = -4.2, 3.8, -.7
floor = (.5-lens.see(0., first, 0.)[1])*lens.rise
unit = lens.scale(first)


def stadt(P, Q, h=0.):
    s = reach/(reach+Q)
    d = first+1.08*reach*log(1./s)
    x, z = lens.at(vanish+(start+P*unit-vanish)*s, .5-(horizon-(horizon-floor)*s)/lens.rise, d)
    return xyz(x, d, z+h*unit*s/lens.scale(d, z))


def quer_bei(u, Q):
    """The P that appears u metres right of the frame's centre at distance Q."""
    return ((u-vanish)*(reach+Q)/reach-start+vanish)/unit


class Viertel(Frame):
    """A frame in street metres. Every vertex goes through stadt()."""
    def __init__(self, name, P=0., Q=0., h=0., turn=0.):
        Frame.__init__(self, name)
        self.at, self.angle = (P, Q, h), radians(turn)

    def p(self, x, d, z):
        P, Q, h = self.at
        c, s = cos(self.angle), sin(self.angle)
        return stadt(P+x*c-d*s, Q+x*s+d*c, h+z)

    def child(self, x=0., d=0., z=0., turn=0., name=None):
        P, Q, h = self.at
        c, s = cos(self.angle), sin(self.angle)
        other = Viertel(name or 'Quadrate • Mauern', P+x*c-d*s, Q+x*s+d*c, h+z)
        other.angle = self.angle+radians(turn)
        if name is None:
            other.parts = self.parts
        return other

    def box(self, x, d, z, w, length, h, mat):
        a, b, c = w/2, length/2, h/2
        self.shape([(x+i*a, d+j*b, z+k*c) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)],
                   ((4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)), mat)

    def tube(self, a, b, radius, mat, end=None, n=6):
        a, b = Vector(a), Vector(b)
        along = (b-a).normalized()
        side = along.cross(Vector((0, 1, 0)) if abs(along.z) > .7 else Vector((0, 0, 1))).normalized()
        over = along.cross(side)
        r = radius if end is None else end
        ring = [(cos(i*2*pi/n), sin(i*2*pi/n)) for i in range(n)]
        self.shape([tuple(m+(c*side+t*over)*k) for m, k in ((a, radius), (b, r)) for c, t in ring],
                   [(i, (i+1)%n, n+(i+1)%n, n+i) for i in range(n)]+[tuple(range(n, 2*n))], mat)


wände = ('Putz creme', 'Putz weiß', 'Putz creme', 'Putz ocker', 'Putz grau', 'Putz rosé', 'Putz weiß', 'Klinker',
         'Sandstein rosa')
dächer = ('Ziegel rot', 'Ziegel braun', 'Ziegel rot', 'Ziegel hell', 'Ziegel grau', 'Schiefer')


def fassade(f, w, h, d, rng, shops, flip=1):
    """Panes on one side of a house. flip=-1 turns them to the yard."""
    n = max(1, round(w/.46))
    low = .42 if shops else .16
    rows = max(2, round((h-low)/.36))
    a, b = w/n, (h-low)/rows
    if shops:
        f.face([(-.45*w, d, .06), (.45*w, d, .06), (.45*w, d, .33), (-.45*w, d, .33)][::flip],
               'Schaufenster' if rng.random() < .6 else rng.choice(scheiben))
    for j in range(rows):
        for i in range(n):
            x, z = (i-(n-1)/2)*a, low+(j+.2)*b
            f.face([(x-.26*a, d, z), (x+.26*a, d, z), (x+.26*a, d, z+.58*b), (x-.26*a, d, z+.58*b)][::flip], scheibe(rng))


def haus(f, w, t, h, wall, roof, rng, front=True, back=False, shops=True):
    """A town house with its street side at d=0 and the ridge along the street."""
    f.box(0, t/2, h/2-.05, w, t, h+.1, wall)
    if front:
        fassade(f, w, h, -.02, rng, shops)
    if back:
        fassade(f, w, h, t+.02, rng, False, -1)
    a, r = w/2+.01, f.child(z=h)
    if roof in ('Kiesdach', 'Bitumen', 'Beton'):
        r.box(0, t/2, .03, w, t, .1, wall)
        r.face([(-a+.05, .06, .085), (a-.05, .06, .085), (a-.05, t-.06, .085), (-a+.05, t-.06, .085)], roof)
        r.box(rng.uniform(-.25, .25)*w, t*.55, .2, .3, .28, .3, rng.choice(('Beton', 'Putz weiß', 'Glasfassade')))
        return
    rise = rng.uniform(.38, .52)
    if roof == 'Schiefer':
        rows = [(-.06, 0), (.12, .3), (t/2, .3+.4*rise), (t-.12, .3), (t+.06, 0)]
    else:
        rows = [(-.07, 0), (t/2, rise), (t+.07, 0)]
    m = len(rows)
    r.shape([(x, d, z) for x in (-a, a) for d, z in rows],
            [(i, m+i, m+i+1, i+1) for i in range(m-1)]+[tuple(range(m)), tuple(range(2*m-1, m-1, -1))], roof)
    slope = 0 if front else 1
    for x in ((-.25*w, .25*w) if w > 1.2 else (0,)):
        if rng.random() < .6:
            d = .2 if not slope else t-.2
            r.box(x, d, .2, .24, .26, .26, wall)
            r.box(x, d, .345, .3, .32, .035, roof)
            y = d-.145 if not slope else d+.145
            r.face([(x-.08, y, .1), (x+.08, y, .1), (x+.08, y, .3), (x-.08, y, .3)][::1 if not slope else -1], scheibe(rng))
    if rng.random() < .75:
        r.box(rng.uniform(-.4, .4)*w, t*.55, .5, .13, .16, .45, 'Klinker')


def quadrat(P, Q, w, t, h, rng, kind='alt'):
    """One block of the chessboard: four wings around a yard."""
    f = Viertel('Quadrate • Mauern', P, Q)
    if kind == 'kaufhaus':
        tone = rng.choice(('Putz weiß', 'Beton', 'Glasfassade', 'Sandstein rosa'))
        f.box(0, 0, .62*h, w, t, 1.24*h, tone)
        for g, wide in ((f.child(d=-t/2), w), (f.child(x=w/2 if P < vanish/unit else -w/2, turn=90 if P < vanish/unit else -90), t)):
            g.face([(-.47*wide, -.02, .05), (.47*wide, -.02, .05), (.47*wide, -.02, .36), (-.47*wide, -.02, .36)], 'Schaufenster')
            for j in range(3):
                z = .48+j*(1.24*h-.55)/3
                for i in range(6):
                    x = (i-2.5)*wide/6.4
                    g.face([(x-.07*wide, -.02, z), (x+.07*wide, -.02, z), (x+.07*wide, -.02, z+.16), (x-.07*wide, -.02, z+.16)], scheibe(rng))
        r = f.child(z=1.24*h)
        r.box(0, 0, .03, w, t, .1, tone)
        r.face([(-w/2+.08, -t/2+.08, .09), (w/2-.08, -t/2+.08, .09), (w/2-.08, t/2-.08, .09), (-w/2+.08, t/2-.08, .09)], 'Kiesdach')
        r.box(-.2*w, .1*t, .2, .3*w, .4*t, .3, 'Beton')
        for i in range(4):
            r.box(.1*w+i*.09*w, -.12*t, .14, .06*w, .3*t, .1, 'Glasfassade')
        return
    wing = min(1.25, .3*t)
    f.box(0, 0, .01, w-2*wing+.1, t-2*wing+.1, .1, 'Rasen' if rng.random() < .5 else 'Gehweg')
    left = P > (vanish-start)/unit
    main = rng.choice(('Ziegel rot', 'Ziegel braun', 'Ziegel hell', 'Schiefer', 'Ziegel rot', 'Ziegel grau', 'Kiesdach'))
    for side in (0, 180, 90, -90):
        across = side%180 == 0
        span = w if across else t-2*wing
        g = f.child(turn=side).child(d=-(t if across else w)/2)
        n = max(1, round(span/rng.uniform(1.2, 1.7)))
        cuts = [0.]+sorted((i+rng.uniform(-.2, .2))/n for i in range(1, n))+[1.]
        for a, b in zip(cuts, cuts[1:]):
            facing = side == 0 or side == (-90 if left else 90)
            roof = main if rng.random() < .72 else rng.choice(dächer+('Kiesdach', 'Bitumen'))
            haus(g.child((a+b-1)*span/2), (b-a)*span, wing, h*rng.uniform(.84, 1.16), rng.choice(wände), roof, rng,
                 facing, not facing, Q < 30)


planken, gasse, breite, tiefe, quer = 3.7, 1.75, 5.2, 4., 1.75
ufer, stadtufer = 31., 43.                  # near and far bank of the Neckar


def straßen():
    """Asphalt under the whole grid, and the pale paving of the Planken."""
    def grid(i, j):
        Q = -.95+64.95*j/40
        lo = quer_bei(-28.5, Q)
        P = lo+(min(ufer-1.6, quer_bei(28.5, Q))-lo)*i/60
        return stadt(P, Q, .02)
    grid_mesh('Hand-laid limestone paving', 60, 40, grid, 'Straßen')
    f = Viertel('Marble tiles • Planken')
    for i in range(24):
        a, b = -.9+i*2.6, -.9+(i+1)*2.6
        f.face([(-1.55, a, .04), (1.55, a, .04), (1.55, b, .04), (-1.55, b, .04)], 'Pflaster')
        for x in (-.42, -.18, .18, .42):
            f.face([(x-.02, a, .055), (x+.02, a, .055), (x+.02, b, .055), (x-.02, b, .055)], 'Schiene')
    k = Viertel('Quadrate • Bordstein')
    lo, hi = quer_bei(-28.5, -.95), ufer-1.6
    k.face([(lo, -.96, -.2), (hi, -.96, -.2), (hi, -.96, .03), (lo, -.96, .03)], 'Gehweg')


# Plots kept for squares and landmarks: centre P, Q and half sizes.
frei = [(18.4, 17.2, 2.4, 5.4), (18.4, 26.2, 3.2, 3.), (-4.45, 32., 2.4, 5.2), (-10.5, 51.5, 4.6, 5.), (-29., 56., 17., 7.),
        (16.4, 37.4, 2.4, 2.4), (28.4, 48., 3.6, 13.), (28., 14., 2.6, 3.4), (-35.7, 20.6, 2.6, 2.6)]
läden = {(-1, 0, 0), (1, 0, 0), (-1, 0, 2), (1, 0, 3), (-1, 0, 3), (1, 0, 5), (-1, 1, 1), (1, 3, 0), (-1, 3, 2), (-1, 2, 4)}


def belegt(P, Q, w=breite/2, t=tiefe/2):
    return any(abs(P-a) < w+x and abs(Q-b) < t+y for a, b, x, y in frei)


def quadrate():
    rng = Random(1607)
    for row in range(11):
        Q = .8+tiefe/2+row*(tiefe+quer)
        h = 1.55 if not row else 1.18
        for side in (-1, 1):
            for k in range(16):
                P = side*(planken/2+breite/2+k*(breite+gasse))
                if abs(lens.see(*lokal(stadt(P, Q)))[0]) > 28 or belegt(P, Q) or P > ufer-3.4 or row > 9 and P > -9:
                    continue
                quadrat(P, Q, breite, tiefe, h, rng, 'kaufhaus' if (side, k, row) in läden else 'alt')


def laternen():
    """Panes of light along the streets, and a few real lamps where they pool."""
    f = Viertel('Quadrate • Laternen')
    rng = Random(24)
    for row in range(12):
        Q = .1+row*(tiefe+quer)
        for side in (-1, 1):
            for k in range(12):
                P = side*(planken/2+.12+k*(breite+gasse))
                if P > ufer-2 or abs(lens.see(*lokal(stadt(P, Q)))[0]) > 27 or belegt(P, Q, .2, .2):
                    continue
                for q in (Q, Q+2.9):
                    f.box(P, q, .36, .025, .025, .72, 'Eisen')
                    f.box(P, q, .74, .1, .1, .07, 'Laterne')
    for i in range(90):
        side, k = rng.choice((-1, 1)), rng.randrange(9)
        P, Q = side*(planken/2+breite+gasse/2+k*(breite+gasse))+rng.choice((-.4, .4)), rng.uniform(.5, 44.)
        if P < ufer-5 and abs(lens.see(*lokal(stadt(P, Q)))[0]) < 27 and not belegt(P, Q, .3, .3):
            f.box(P, Q, .12, .28, .66, .14, lackierung[i%5])
            f.box(P, Q+.04, .22, .25, .36, .1, 'Glas')
    for i in range(150):
        P, Q = rng.uniform(-1.7, 1.7), rng.uniform(-.6, 30.)
        if abs(P) > .62:
            f.box(P, Q, .11, .06, .05, .16, rng.choice(lackierung))
            f.box(P, Q, .215, .045, .045, .05, 'Putz ocker')
    for Q, watts in ((.2, 9.), (5.5, 8.), (11.5, 7.), (18.5, 6.), (27., 5.), (38., 4.5)):
        f.light('Planken • Licht', (rng.choice((-.7, .7)), Q, 1.), watts, .22, 'ffbd72')
    for P, Q, watts in ((-9.7, 1., 6.), (-23., .6, 6.), (13., .6, 6.), (18.4, 20., 7.), (-29., 50.6, 5.), (-20., 50.6, 4.), (-38., 50.6, 4.),
                        (-10.4, 44.6, 4.), (16.6, 34.4, 3.5), (52., 26., 5.), (50., 10., 5.)):
        f.light('Quadrate • Licht', (P, Q, .9), watts, .25, 'ffb566')


def neckarstadt():
    rng = Random(1872)
    for row in range(8):
        Q = 1.6+row*5.9
        for k in range(9):
            P = stadtufer+7.+k*7.
            if lens.see(*lokal(stadt(P, Q)))[0] < 29 and not (k == 0 and row in (3, 5, 7)):
                quadrat(P, Q, 5.4, 4.2, 1.25, rng)


def grün(P, Q, h, spread, rng, tone=1.5, limbs=6, sprigs=16, trunk=False):
    """A tree in street metres, far enough away to do without twigs."""
    x, d, z = lokal(stadt(P, Q, .02))
    k = unit*reach/(reach+Q)/lens.scale(d, z)
    baum(x, d, z, h*k, spread*k, rng, tone, limbs, sprigs, 'Stadt', trunk)


def stadtgrün():
    rng = Random(1652)
    # Rows along the Planken, around the squares and on the quays.
    for i in range(17):
        for side in (-1, 1):
            Q = 1.4+i*3.5
            if not (side < 0 and 27 < Q < 37):
                grün(side*1.42, Q, rng.uniform(.95, 1.15), .42, rng, 1.8, 5, 18, i < 5)
    for i in range(14):
        grün(-2.3-(i%4)*1.5, 27.6+(i//4)*2.7, rng.uniform(1.3, 1.7), .72, rng, 1.6)            # Paradeplatz
    for x in (-2.4, 2.4):
        for i in range(5):
            grün(18.4+x, 12.8+i*2.3, 1.15, .5, rng, 1.4)                                       # Marktplatz
    for i in range(30):
        grün(rng.uniform(25.6, 29.4), rng.uniform(37.5, 59.5), rng.uniform(1.4, 2.1), .85, rng, rng.choice((.8, 1.5, 2.2)))
    for i in range(46):
        P = -78.+i*2.1
        if not -14 < P < -6:
            grün(P, 60.3+rng.uniform(-.4, .4), rng.uniform(1.2, 1.7), .72, rng, 1.3)           # Rhine promenade
    for i in range(34):
        grün(rng.choice((rng.uniform(-62, -47), rng.uniform(-44, -14))), rng.uniform(49.5, 51.5), rng.uniform(1.2, 1.7), .7, rng, 1.1)
    for i in range(24):
        grün(stadtufer+2.6+rng.uniform(-.5, 1.), 1.+i*2.4, rng.uniform(1.3, 1.9), .75, rng, 1.8)
        if i > 3:
            grün(ufer-2.4, 1.+i*2.4, rng.uniform(1.1, 1.5), .6, rng, 1.2)
    for row in range(10):
        Q = .8+tiefe/2+row*(tiefe+quer)
        for side in (-1, 1):
            for k in range(12):
                P = side*(planken/2+breite/2+k*(breite+gasse))
                if rng.random() < .62 and not belegt(P, Q) and P < ufer-4 and abs(lens.see(*lokal(stadt(P, Q)))[0]) < 27:
                    grün(P+rng.uniform(-1, 1), Q+rng.uniform(-.3, .3), rng.uniform(1.5, 1.95), .6, rng, rng.choice((.8, 1.4, 2.)), 4, 10)
    # Kaiserring: low street trees in front of the first houses.
    for i in range(24):
        x = -26.5+i*2.3
        if abs(x+.6) > 2.6:
            baum(x+rng.uniform(-.2, .2), ring+2.08, .02, rng.uniform(1.15, 1.4), .55, rng, 1.6, 8, 34, 'Kaiserring')


# --- Landmarks of the city ----------------------------------------------------------------

def dachreiter(f, x, d, z, r, mat='Schiefer', k=1.):
    """A baroque hood: bell, open lantern, onion and spike."""
    c = f.child(x, d, z)
    lathe(c, [(0, r*1.16), (.06*k, r*1.16), (.16*k, r*.98), (.38*k, r*.84), (.6*k, r*.46), (.68*k, r*.4)], mat, 8, 22.5, 382.5)
    lathe(c, [(.66*k, r*.36), (.96*k, r*.34)], 'Leuchtband', 8, 22.5, 382.5)
    lathe(c, [(.94*k, r*.5), (1.04*k, r*.46), (1.2*k, r*.2), (1.3*k, r*.09), (1.7*k, .01)], mat, 8, 22.5, 382.5)


def uhr(f, x, d, z, r):
    f.shape([(x+r*cos(i*pi/6), d, z+r*sin(i*pi/6)) for i in range(12)], [tuple(range(12))], 'Leuchtband')


def reihe(f, xs, d, z, w, h, mat=None, rng=None):
    for x in xs:
        f.face([(x-w/2, d, z), (x+w/2, d, z), (x+w/2, d, z+h), (x-w/2, d, z+h)], mat or scheibe(rng))


def walmdach(f, w, t, z, rise, mat, over=.08, hip=None):
    a, b = w/2+over, t/2+over
    r = max(0., a-(b if hip is None else hip))
    f.shape([(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z), (-r, 0, z+rise), (r, 0, z+rise)],
            [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], mat)


def rathaus():
    """Old Town Hall and St Sebastian: twin baroque fronts joined by one tower, on the market."""
    f = Viertel('Quadrate • Altes Rathaus', 18.4, 25.2)
    rng = Random(1701)
    for side in (-1, 1):
        c = f.child(side*1.62)
        c.box(0, 1.2, .95, 2.4, 2.4, 1.9, 'Putz ocker')
        for x in (-1.18, -.44, .44, 1.18):
            c.box(x, -.03, .95, .1, .08, 1.9, 'Rotsandstein')
        c.box(0, -.03, 1.88, 2.52, .14, .1, 'Rotsandstein')
        c.box(0, -.02, .98, 2.44, .08, .06, 'Rotsandstein')
        reihe(c, (-.8, 0, .8), -.05, 1.16, .24, .48, None, rng)
        reihe(c, (-.8, .8), -.05, .3, .24, .46, 'Schaufenster')
        scheitel(c, 0, 0., .36, .72, .18, -.05, 'Leuchtband', 6)
        walmdach(c.child(d=1.2), 2.4, 2.4, 1.92, .92, 'Schiefer')
        c.prism([(-.62, 1.92), (.62, 1.92), (0, 2.34)], -.08, .5, 'Rotsandstein')
    f.box(0, .8, 1.75, .92, 1., 3.5, 'Putz ocker')
    for x in (-.44, .44):
        f.box(x, .28, 1.75, .1, .1, 3.5, 'Rotsandstein')
    for z in (1.9, 2.72, 3.5):
        f.box(0, .8, z, 1.06, 1.14, .09, 'Rotsandstein')
    reihe(f, (0,), .28, 2.05, .3, .5, 'Leuchtband')
    uhr(f, 0, .27, 3.12, .24)
    f.box(0, .8, 3.82, .74, .82, .6, 'Putz ocker')
    scheitel(f, 0, 3.6, .3, .44, .15, .37, 'Tiefe', 5)
    dachreiter(f, 0, .8, 4.1, .46, 'Kupfer alt', 1.05)
    # Market fountain, stalls and trees in front of it.
    m = Viertel('Quadrate • Marktplatz', 18.4, 17.5)
    m.face([(-2.9, -5.6, .035), (2.9, -5.6, .035), (2.9, 6.6, .035), (-2.9, 6.6, .035)], 'Pflaster')
    m.box(0, 1., .4, .5, .5, .8, 'Rotsandstein')
    m.lump(0, 1., 1.05, .3, .3, .32, 'Sandstein rosa', rng, 6)
    for i in range(16):
        x, d = -2.1+(i%4)*1.4, 2.6+(i//4)*.85
        m.box(x, d, .22, .5, .4, .36, 'Holz weiß')
        m.shape([(x-.36, d-.3, .4), (x+.36, d-.3, .4), (x+.36, d+.3, .4), (x-.36, d+.3, .4), (x, d, .64)],
                [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], rng.choice(('Lack rot', 'Bahn weiß', 'Lack grün', 'Tagetes')))


def jesuitenkirche():
    """Twin belfries, a long nave and the 75 m dome beside the palace."""
    f = Viertel('Quadrate • Jesuitenkirche', -10.9, 47.6, 0., -24.)
    rng = Random(1756)
    f.box(0, .5, 1.5, 1.5, 1., 3., 'Sandstein rosa')
    f.prism([(-.82, 3.), (.82, 3.), (.46, 3.5), (0, 3.74), (-.46, 3.5)], -.04, .5, 'Rotsandstein')
    for x in (-.7, -.28, .28, .7):
        f.box(x, -.03, 1.4, .1, .08, 2.8, 'Rotsandstein')
    f.box(0, -.04, 1.62, 1.6, .1, .09, 'Rotsandstein')
    f.box(0, -.04, 2.92, 1.66, .12, .1, 'Rotsandstein')
    scheitel(f, 0, .05, .4, 1.05, .2, -.05, 'Leuchtband', 6)
    scheitel(f, 0, 1.8, .4, .8, .2, -.05, scheibe(rng, True), 6)
    for side in (-1, 1):
        t = f.child(side*1.2, .5)
        t.box(0, 0, 1.95, .86, .9, 3.9, 'Sandstein rosa')
        for z in (1.62, 2.92, 3.9):
            t.box(0, 0, z, .98, 1.02, .1, 'Rotsandstein')
        for z in (.5, 1.85, 3.1):
            scheitel(t, 0, z, .24, .64, .12, -.46, 'Tiefe', 5)
        dachreiter(t, 0, 0, 3.94, .5, 'Schiefer', 1.15)
    f.box(0, 4.3, 1.4, 2.6, 6.8, 2.8, 'Putz creme')
    f.shape([(-1.45, .9, 2.8), (1.45, .9, 2.8), (1.45, 7.8, 2.8), (-1.45, 7.8, 2.8), (0, .9, 3.75), (0, 7.8, 3.75)],
            [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], 'Schiefer')
    f.box(0, 5.2, 1.45, 4.2, 2.1, 2.9, 'Putz creme')
    walmdach(f.child(d=5.2), 4.2, 2.1, 2.9, .8, 'Schiefer', hip=.5)
    c = f.child(0, 5.2)
    lathe(c, [(2.8, 1.36), (4.2, 1.36), (4.22, 1.5), (4.34, 1.5)], 'Sandstein rosa', 8, 22.5, 382.5)
    for i in range(8):
        s = spoke(c, 1.27, i*45)
        scheitel(s, 0, 3.2, .42, .8, .21, -.02, scheibe(rng, True), 5)
    lathe(c, [(4.32, 1.42), (4.7, 1.36), (5.1, 1.16), (5.45, .82), (5.68, .42), (5.72, .36)], 'Kupferpatina', 16)
    lathe(c, [(5.7, .3), (6.15, .28)], 'Leuchtband', 8)
    lathe(c, [(6.12, .42), (6.24, .36), (6.44, .14), (6.56, .06), (7.1, .012)], 'Kupferpatina', 8)


def konkordienkirche():
    f = Viertel('Quadrate • Konkordienkirche', 16.6, 36.4)
    f.box(0, 2.6, 1.2, 1.9, 4.2, 2.4, 'Putz creme')
    f.shape([(-1.08, .4, 2.4), (1.08, .4, 2.4), (1.08, 4.8, 2.4), (-1.08, 4.8, 2.4), (0, .4, 3.4), (0, 4.8, 3.4)],
            [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], 'Schiefer')
    f.box(0, 0, 1.9, 1.05, 1.05, 3.8, 'Sandstein rosa')
    for z in (1.3, 2.6, 3.8):
        f.box(0, 0, z, 1.16, 1.16, .09, 'Rotsandstein')
    for z in (1.5, 2.8):
        scheitel(f, 0, z, .3, .8, .15, -.54, 'Leuchtband' if z > 2 else 'Tiefe', 5)
    uhr(f, 0, -.55, 3.58, .16)
    for x in (-.5, .5):
        for d in (-.5, .5):
            f.tube((x, d, 3.8), (x, d, 4.5), .08, 'Rotsandstein', .01, 4)
    lathe(f, [(3.84, .5), (4.4, .47), (4.42, .54), (4.5, .46), (6.9, .03), (7.3, .01)], 'Schiefer', 8, 22.5, 382.5)


def flügel(f, x, d, w, t, h, rng, turn=0.):
    """Two storeys and a mansard, the module of the palace."""
    c = f.child(x, d, turn=turn)
    c.box(0, t/2, h/2, w, t, h, 'Putz ocker')
    m = max(1, round(w/.62))
    for i in range(m+1):
        c.box(-w/2+w*i/m, -.02, h/2, .07, .07, h, 'Rotsandstein')
    for i in range(m):
        u = -w/2+w*(i+.5)/m
        reihe(c, (u,), -.03, .2, .22, .5, None, rng)
        reihe(c, (u,), -.03, 1.08, .22, .5, None, rng)
    c.box(0, t/2, .92, w+.08, t+.08, .07, 'Rotsandstein')
    c.box(0, t/2, h, w+.16, t+.16, .1, 'Rotsandstein')
    a, b = w/2+.1, t/2+.1
    c.child(d=t/2, z=h+.04).shape(
        [(i*a, j*b, 0) for j in (-1, 1) for i in (-1, 1)]+[(i*(a-.22), j*(b-.22), .5) for j in (-1, 1) for i in (-1, 1)]
        + [(-a+.6, 0, .74), (a-.6, 0, .74)],
        [(0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6), (4, 5, 9, 8), (5, 7, 9), (7, 6, 8, 9), (6, 4, 8)], 'Schiefer')
    for i in range(0, m, 2):
        c.box(-w/2+w*(i+.5)/m, .1, h+.26, .2, .3, .28, 'Putz creme')


def schloss():
    """The palace of 1760, 440 m from wing to wing, closes the grid in front of the Rhine."""
    f = Viertel('Quadrate • Schloss', -29., 55.)
    rng = Random(1760)
    flügel(f, 0, 3.6, 13., 1.7, 1.95, rng)
    for side in (-1, 1):
        flügel(f, side*5.6, 1.9, 5.4, 1.5, 1.8, rng, -90 if side > 0 else 90)
        flügel(f, side*9.7, .2, 8.2, 1.5, 1.8, rng)
        flügel(f, side*14.3, -.5, 1.8, 2.6, 2.3, rng)
    flügel(f, 0, 3.1, 3.4, 2.4, 2.5, rng)
    f.prism([(-1.2, 2.5), (1.2, 2.5), (0, 3.1)], 3.02, .5, 'Rotsandstein')
    dachreiter(f, 0, 4.2, 3.1, .34, 'Schiefer', .8)
    f.face([(-5.2, -3., .04), (5.2, -3., .04), (5.2, 3., .04), (-5.2, 3., .04)], 'Kies')
    for x in (-2.8, 2.8):
        f.box(x, .4, .05, 3.2, 3., .06, 'Rasen')
    # Palace church at the end of the right wing.
    f.box(15.8, .6, 1.4, 1.3, 2.4, 2.8, 'Sandstein rosa')
    dachreiter(f, 15.8, .6, 2.8, .5, 'Kupfer alt', 1.)


def hochhaus(P, Q, w, t, h, tone, rng, rows=None, crown='Beton', name='Quadrate • Hochhäuser', turn=0.):
    """A residential tower with balconies in shallow relief."""
    f = Viertel(name, P, Q, 0., turn)
    f.box(0, 0, h/2, w, t, h, tone)
    left = P > (vanish-start)/unit
    rows = rows or round(h/.27)
    for g, wide in ((f.child(d=-t/2), w), (f.child(x=-w/2 if left else w/2, turn=-90 if left else 90), t)):
        n = max(3, round(wide/.42))
        for j in range(rows):
            z = .3+j*(h-.4)/rows
            g.box(0, -.05, z-.06, wide*.98, .1, .05, crown)
            for i in range(n):
                if rng.random() < .8:
                    x = (i-(n-1)/2)*wide/n
                    g.face([(x-.3*wide/n, -.015, z), (x+.3*wide/n, -.015, z), (x+.3*wide/n, -.015, z+.14),
                            (x-.3*wide/n, -.015, z+.14)], scheibe(rng))
    f.box(0, 0, h+.12, w*.62, t*.62, .26, crown)
    f.tube((.2*w, 0, h+.2), (.2*w, 0, h+.95), .03, 'Eisen', n=4)
    f.box(.2*w, 0, h+.96, .07, .07, .07, 'Rücklicht')


def fernmeldeturm():
    """The telecommunications tower in Luisenpark, 213 m."""
    f = Viertel('Quadrate • Fernmeldeturm', 29.3, 44.)
    lathe(f, [(0, .62), (.5, .42), (2., .33), (7.6, .2)], 'Beton', 14)
    lathe(f, [(7.2, .22), (7.5, .74), (7.62, .92), (7.8, .94)], 'Bahn weiß', 20)
    lathe(f, [(7.8, .92), (8.02, .92)], 'Fenster 5', 20)
    lathe(f, [(8.02, .96), (8.12, .96), (8.14, .7), (8.2, .66)], 'Bahn weiß', 20)
    lathe(f, [(8.2, .64), (8.36, .62)], 'Fenster 3', 20)
    lathe(f, [(8.36, .68), (8.46, .64), (8.6, .3), (8.62, .15), (9.8, .13)], 'Bahn weiß', 20)
    for j in range(5):
        lathe(f, [(9.8+j*.62, .105-.014*j), (10.42+j*.62, .096-.014*j)], 'Lack rot' if j%2 == 0 else 'Bahn weiß', 8)
    f.box(0, 0, 12.98, .12, .12, .12, 'Rücklicht')
    f.box(0, -.95, 8.2, .1, .08, .1, 'Rücklicht')


def hafen():
    """Cranes and silos where the Neckar meets the Rhine."""
    f = Viertel('Quadrate • Hafen')
    rng = Random(1840)
    for P, Q, reach_, lean, turn in ((24.2, 60., 3.4, 4.6, -30.), (27.4, 59.6, 3., 4.2, 24.), (20.6, 60.2, 3.2, 4.4, 10.),
                                     (46.4, 57., 3.2, 4.8, -18.), (50.4, 59.6, 3.4, 4.6, 32.), (57., 60., 3.2, 4.4, -26.), (64., 60., 3.4, 4.8, 12.)):
        c = f.child(P, Q, turn=turn)
        tone = rng.choice(('Lack blau', 'Sonnenhut', 'Lack rot'))
        for x in (-.55, .55):
            for d in (-.45, .45):
                c.tube((x, d, 0), (x*.6, d*.6, 1.7), .07, tone, n=4)
        c.box(0, 0, 1.76, 1., .9, .14, tone)
        c.box(-.1, 0, 2.2, .8, .7, .74, 'Bahn weiß')
        c.face([(-.4, -.36, 2.2), (.2, -.36, 2.2), (.2, -.36, 2.45), (-.4, -.36, 2.45)], 'Schaufenster')
        for d in (-.14, .14):
            c.tube((.1, d, 2.3), (reach_, 0, lean), .06, tone, .035, 4)
            c.tube((-.1, d, 2.5), (-.25, 0, 3.5), .05, tone, n=4)
        c.tube((-.25, 0, 3.5), (reach_, 0, lean), .025, 'Eisen', n=3)
        c.tube((reach_, 0, lean), (reach_, 0, 1.2), .014, 'Eisen', n=3)
        c.box(reach_, 0, lean+.08, .1, .1, .1, 'Rücklicht')
    for P, Q, w, h, tone in ((22.4, 57.6, 4.2, 1.5, 'Klinker'), (27., 57.4, 3.4, 1.3, 'Putz grau'), (47.8, 54.5, 5.4, 1.6, 'Beton'),
                             (54.4, 56., 6., 1.4, 'Klinker'), (61.6, 56.4, 6., 1.8, 'Putz weiß'), (69.6, 57., 7., 1.3, 'Putz grau')):
        haus(f.child(P, Q), w, 2., h, tone, 'Kiesdach', rng, True, False, False)
    for i in range(6):
        f.tube((52.2+i*1.1, 53., 0), (52.2+i*1.1, 53., 3.1), .56, 'Beton', .56, 10)
    f.box(55., 53., 3.4, 7., 1.1, .6, 'Beton')
    for i in range(34):
        f.box(rng.uniform(45., 74.), rng.uniform(58., 59.6), .14+.28*rng.choice((0, 0, 1)), .74, .3, .27, rng.choice(lackierung))


def neckarbrücke(Q, name):
    f = Viertel('Rheinbrücken • '+name)
    a, b, n = ufer-1.6, stadtufer+3.4, 14
    rise = lambda t: .42+.5*sin(pi*t)
    for i in range(n):
        s, t = i/n, (i+1)/n
        x0, x1 = a+(b-a)*s, a+(b-a)*t
        f.shape([(x0, Q-.8, rise(s)), (x1, Q-.8, rise(t)), (x1, Q+.8, rise(t)), (x0, Q+.8, rise(s)),
                 (x0, Q-.8, rise(s)-.26-.2*abs(cos(2*pi*s))), (x1, Q-.8, rise(t)-.26-.2*abs(cos(2*pi*t)))],
                [(0, 1, 2, 3), (4, 5, 1, 0)], 'Beton')
        f.box((x0+x1)/2, Q-.76, rise((s+t)/2)+.1, (x1-x0), .03, .12, 'Flußstahl')
        if i%3 == 1:
            f.box(x0, Q-.3, rise(s)+.12, .5, .2, .17, lackierung[i%5])
            f.tube((x0, Q-.7, rise(s)), (x0, Q-.7, rise(s)+.8), .025, 'Eisen', n=4)
            f.box(x0, Q-.62, rise(s)+.8, .12, .16, .06, 'Laterne')
    for t in (.26, .74):
        f.box(a+(b-a)*t, Q, .1, .5, 1.5, .9, 'Beton')
    straßenbahn(f.child(a+(b-a)*.46, Q+.3, rise(.5)+.02, 0.), 5.4, .4)


def straßenbahn(f, length, k=1.):
    """Low-floor articulated tram along x: white body, blue ends and skirt."""
    n = 5
    w, m = 1.06*k, length/n
    for i in range(n):
        x = (i-(n-1)/2)*m
        f.box(x, 0, .2*k, m*.965, w, .3*k, 'Bahn blau')
        f.box(x, 0, .5*k, m*.965, w, .32*k, 'Bahn weiß')
        f.box(x, 0, .94*k, m*.955, w*.985, .58*k, 'Schaufenster' if i%2 else 'Glas')
        f.box(x, 0, 1.3*k, m*.965, w, .16*k, 'Bahn weiß')
        f.box(x, 0, 1.44*k, m*.7, w*.7, .14*k, 'Beton')
        for u in (-.34, .02, .36):
            f.box(x+u*m, 0, .9*k, .07*k, w*1.012, .68*k, 'Bahn weiß')
        if i < n-1:
            f.box(x+m/2, 0, .8*k, m*.07, w*.9, 1.1*k, 'Reifen')
    for s in (-1, 1):
        e = s*length/2
        f.shape([(e, -w/2, .1*k), (e, w/2, .1*k), (e+s*.3*k, w*.36, .12*k), (e+s*.3*k, -w*.36, .12*k),
                 (e-s*.05*k, -w/2, 1.38*k), (e-s*.05*k, w/2, 1.38*k), (e+s*.34*k, -w*.36, .56*k), (e+s*.34*k, w*.36, .56*k)],
                [(3, 2, 7, 6), (6, 7, 5, 4), (0, 3, 6, 4), (2, 1, 5, 7)], 'Bahn blau')
        f.box(e+s*.17*k, 0, .92*k, .22*k, w*.66, .36*k, 'Glas')
        for u in (-.3, .3):
            f.box(e+s*.35*k, u*k, .42*k, .05*k, .16*k, .1*k, 'Scheinwerfer' if s > 0 else 'Rücklicht')
    f.line([(-.2*k, 0, 1.5*k), (.3*k, 0, 1.86*k), (-.1*k, 0, 2.2*k)], .025*k, 'Eisen', 4)
    f.box(-.1*k, 0, 2.22*k, .05*k, .9*k, .04*k, 'Eisen')


# --- The rivers, Ludwigshafen, the chemical works and the Palatinate ----------------------

def dunst(names, begin=14., far=130., strength=.5):
    """Air between us and the far bank. Cooler than the low sky, so every band keeps its edge."""
    tones = {'dawn': 'c4adc6', 'day': 'aecbea', 'evening': 'c2b0c4', 'dusk': '7f7399', 'night': '2b3a63'}
    for name in names:
        tree = material(name).node_tree
        depth = tree.nodes.new('ShaderNodeVectorMath')
        depth.operation = 'DOT_PRODUCT'
        depth.inputs[1].default_value = xyz(0, 1, 0)
        tree.links.new(tree.nodes.new('ShaderNodeNewGeometry').outputs['Position'], depth.inputs[0])
        fade = tree.nodes.new('ShaderNodeMapRange')
        for socket, value in (('From Min', begin), ('From Max', far), ('To Max', strength)):
            fade.inputs[socket].default_value = value
        tree.links.new(depth.outputs['Value'], fade.inputs[0])
        air, mix = tree.nodes.new('ShaderNodeEmission'), tree.nodes.new('ShaderNodeMixShader')
        for frame, phase in moments:
            key(air.inputs[0], 'default_value', color(tones[phase]), frame)
        output = tree.nodes['Material Output'].inputs['Surface']
        tree.links.new(fade.outputs[0], mix.inputs[0])
        tree.links.new(output.links[0].from_socket, mix.inputs[1])
        tree.links.new(air.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], output)


nah, drüben = 61., 128.                     # the Rhine between Mannheim and Ludwigshafen


def flüsse():
    def welle(P, Q):
        return -.3+.03*sin(.9*P+1.7*Q)+.022*sin(2.3*P-1.1*Q+sin(.4*Q))+.012*sin(5.1*P+3.7*Q)
    def rhein(i, j):
        Q = nah-.5+(drüben-nah+1.)*(j/60)**1.15
        P = quer_bei(-28.5+57.*i/220, Q)
        return stadt(P, Q, welle(P*1.6, Q*2.1))
    grid_mesh('Rhein', 220, 60, rhein, 'Fjord')
    def neckar(i, j):
        P, Q = ufer-.6+(stadtufer-ufer+1.2)*i/24, -2.+(nah+2.)*j/110
        return stadt(P, Q, welle(P*3., Q*4.))
    grid_mesh('Neckar', 24, 110, neckar, 'Fjord')
    bank = Viertel('Bank')
    for j in range(16):
        a, b = -2.+j*3.95, -2.+(j+1)*3.95
        for lo, hi, l, h in ((ufer-1.7, ufer-.2, .03, -.36), (stadtufer+.2, stadtufer+3.4, -.36, .02)):
            bank.face([(lo, a, l), (hi, a, h), (hi, b, h), (lo, b, l)], 'Uferwiese')
    lo, hi = quer_bei(-28.5, nah), ufer-.2
    bank.shape([(lo+(hi-lo)*i/30, nah+q, h) for i in range(31) for q, h in ((-1.2, .03), (.6, -.4))],
               [(i*2, i*2+1, i*2+3, i*2+2)[::-1] for i in range(30)], 'Beton')
    def nord(i, j):
        Q = -2.+(nah+2.)*j/20
        P = stadtufer+3.3+(max(stadtufer+4., quer_bei(28.5, Q))-stadtufer-3.3)*i/20
        return stadt(P, Q, .02)
    grid_mesh('Hand-laid limestone paving', 20, 20, nord, 'Straßen')


felder = ('Reben hell', 'Reben', 'Acker', 'Raps', 'Uferwiese', 'Reben', 'Acker')


def ebene():
    """The far bank, then orchards, stubble and tree belts all the way to the foot of the hills."""
    f = Viertel('Valley • Vorderpfalz')
    wald = Viertel('Valley • Baumreihen')
    rng = Random(67)
    rows = [drüben-.4, drüben+.6, 153., 186., 225., 260., 302., 355., 425., 520., 660., 880., 1250., 1950., 3600.]
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        P, end, k = quer_bei(-29., b), quer_bei(29., b), (reach+a)/reach/unit
        h = -.35 if j == 0 else 0.
        while P < end:
            # Both edges aim at the vanishing point, as straight lanes do.
            wide = rng.uniform(.8, 2.8)*k
            tone = 'Beton' if j == 0 else rng.choice(('Straßen', 'Straßen', 'Uferwiese')) if j < 3 else rng.choice(felder)
            f.face([(P, a, h), (P+wide, a, h), (P+wide, b, 0.), (P, b, 0.)], tone)
            P += wide
    for Q, tall in ((238., .2), (281., .17), (337., .15), (410., .13), (505., .12), (645., .1), (870., .09), (1240., .08)):
        P, end, k = quer_bei(-27., Q), quer_bei(27., Q), (reach+Q)/reach/unit
        while P < end:
            for _ in range(rng.randint(2, 9)):
                r = .5*tall*k*rng.uniform(.7, 1.3)
                wald.lump(P, Q*rng.uniform(.988, 1.012), .8*r, r*rng.uniform(.9, 1.5), .012*(reach+Q), r, 'Auwald', rng, 6)
                P += r*rng.uniform(1.3, 2.4)
            P += k*rng.uniform(.5, 4.)
    # Villages of the wine route: a cluster of roofs around each spire.
    for u, Q, n in ((-21.5, 300, 9), (-15.5, 420, 8), (-10.5, 330, 8), (-6.4, 480, 7), (6.2, 420, 7), (9.6, 300, 8),
                    (14.5, 380, 9), (20.5, 330, 9), (-18.4, 620, 7), (12., 640, 6)):
        P, k = quer_bei(u, Q), (reach+Q)/reach
        for _ in range(n):
            x, w = P+rng.gauss(0, .5)*k, rng.uniform(.16, .3)*k
            f.box(x, Q+rng.uniform(-4, 4), .06*k, w, 3., .12*k, 'Putz weiß')
            f.shape([(x-.52*w, Q-5, .12*k), (x+.52*w, Q-5, .12*k), (x+.5*w, Q, .2*k), (x-.5*w, Q, .2*k)], [(0, 1, 2, 3)], 'Ziegel rot')
        f.box(P, Q+3, .16*k, .1*k, 3., .32*k, 'Putz creme')
        f.tube((P, Q+3, .3*k), (P, Q+3, .52*k), .08*k, 'Schiefer', .004, 5)
    # Worms Cathedral down the Rhine: four round towers and a dome over either choir.
    P, k = quer_bei(16.85, 520.), (reach+520.)/reach
    f.box(P, 520., .12*k, .7*k, 5., .24*k, 'Rotsandstein')
    for x, r, h, cap in ((-.42, .04, .46, .16), (-.2, .04, .46, .16), (.2, .04, .46, .16), (.42, .04, .46, .16),
                         (-.31, .09, .34, .15), (.31, .09, .34, .15)):
        f.tube((P+x*k, 516., 0.), (P+x*k, 516., h*k), r*k, 'Rotsandstein')
        f.tube((P+x*k, 516., h*k), (P+x*k, 516., (h+cap)*k), 1.15*r*k, 'Schiefer', .003)


def ziel(u, Q, name='Valley • Ludwigshafen', turn=0.):
    """A frame on the far bank by its place in the picture."""
    return Viertel(name, quer_bei(u, Q), Q, 0., turn)


def ludwigshafen():
    rng = Random(1853)
    for Q, h, gap in ((133., 1.7, .16), (141., 2., .1), (151., 2.2, .1), (163., 2.5, .08), (177., 2.6, .05)):
        x = -29.
        while x < (2.5 if Q < 170 else 29.):
            w = rng.uniform(1.8, 3.6)
            u = x+w*unit*reach/(reach+Q)/2
            if rng.random() > gap:
                f = ziel(u, Q+rng.uniform(-1.5, 1.5))
                tall = h*rng.uniform(.75, 1.35)
                haus(f, w, 2.6, tall, rng.choice(wände), rng.choice(('Ziegel rot', 'Ziegel braun', 'Kiesdach', 'Schiefer')),
                     rng, True, False, False)
            x += w*unit*reach/(reach+Q)+rng.uniform(0., .09)
    # Tower blocks, the town hall slab and the twin spires of St Ludwig.
    for u, Q, w, h, tone in ((-26.4, 150, 3., 6.4, 'Putz weiß'), (-23.2, 158, 2.8, 5.4, 'Beton'), (-19.3, 146, 2.6, 7.6, 'Beton'),
                             (-17.9, 152, 2.6, 6.6, 'Putz weiß'), (-13.4, 147, 4.4, 5.4, 'Putz grau'), (-11.2, 158, 2.5, 6.3, 'Beton'),
                             (-8.6, 144, 3.6, 7.2, 'Glasfassade'), (-5.2, 155, 2.7, 6.1, 'Putz weiß'), (-2.7, 147, 3., 5.6, 'Beton')):
        f = ziel(u, Q)
        f.box(0, 1.2, h/2, w, 2.4, h, tone)
        f.box(.1*w, 1.2, h+.2, .5*w, 1.4, .5, 'Beton')
        for j in range(round(h/.62)):
            for i in range(4):
                x, z = (i-1.5)*w/4.3, .5+j*.6
                f.face([(x-.09*w, -.03, z), (x+.09*w, -.03, z), (x+.09*w, -.03, z+.3), (x-.09*w, -.03, z+.3)], scheibe(rng))
    f = ziel(-15.6, 134.)
    f.box(0, 2, 1.1, 2.2, 5, 2.2, 'Klinker')
    for x in (-.8, .8):
        f.box(x, -.6, 1.9, .9, .9, 3.8, 'Klinker')
        f.tube((x, -.6, 3.7), (x, -.6, 6.3), .56, 'Schiefer', .02, 6)
    # The gallery on the river front rolls a white membrane over its courts.
    f = ziel(-6.8, 130.5)
    f.box(0, 1.5, .7, 17., 3., 1.4, 'Glasfassade')
    n = 24
    f.shape([(-9+18*i/n, y, 1.55+.34*sin(i*1.57+k)) for k, y in ((0, -.3), (.6, 3.2)) for i in range(n+1)],
            [(i, i+1, n+2+i, n+1+i) for i in range(n)], 'Bahn weiß')


def dampf(u, top, d, rise, drift, size, rng, n=13):
    """A plume in the painted layer. Its puffs thin out towards their edges."""
    f = Frame('Valley • Dampf', 0, d)
    for i in range(n):
        t = (i/(n-1))**1.35
        r = size*(.16+.84*t**.8)*rng.uniform(.88, 1.12)
        v = u+drift*t**.86+rng.uniform(-.09, .09)*size, top-(rise*t+.5*r)/lens.rise
        x, z = lens.at(*v, d)
        r /= lens.scale(d)
        f.lump(x, rng.uniform(-1, 1), z, r, r*.7, r*.86, 'Dampf %d' % min(2, int(3.2*t)), rng, 12, 8)


def werk():
    """The works on the far bank: stacks, columns, spheres and pipe bridges for ten kilometres."""
    rng = Random(1865)
    f0 = Viertel('Valley • Chemiewerk')
    for i in range(120):
        u, Q = rng.uniform(-.6, 28.), rng.uniform(131., 176.)
        f = f0.child(quer_bei(u, Q), Q)
        w, h = rng.uniform(1.4, 5.), rng.choice((.9, 1.3, 1.8, 2.3, 2.9))
        tone = rng.choice(('Beton', 'Putz weiß', 'Putz grau', 'Flußstahl', 'Klinker', 'Putz creme'))
        f.box(0, 0, h/2, w, 3., h, tone)
        f.face([(-w/2, -1.52, h*.62), (w/2, -1.52, h*.62), (w/2, -1.52, h*.78), (-w/2, -1.52, h*.78)], scheibe(rng, True))
        if rng.random() < .5:
            f.box(rng.uniform(-.3, .3)*w, 0, h+.2, .3*w, 1.6, .4, 'Flußstahl')
    for i in range(46):
        u, Q = rng.choice((1.2, 5.2, 7.4, 10.6, 13.9, 17.2, 21.5, 24.6))+rng.gauss(0, .62), rng.uniform(132., 160.)
        f = f0.child(quer_bei(u, Q), Q)
        h, r = rng.uniform(2.4, 5.6), rng.uniform(.16, .36)
        f.tube((0, 0, 0), (0, 0, h), r, rng.choice(('Flußstahl', 'Bahn weiß', 'Flußstahl')), r*.92, 7)
        for j in range(2, round(h/.7)):
            f.tube((0, 0, j*.7), (0, 0, j*.7+.07), r*1.6, 'Eisen', r*1.6, 7)
            if rng.random() < .5:
                f.box(r*1.5, -r*1.5, j*.7+.2, .16, .1, .16, 'Laterne')
    for u, Q, h, r, tone in ((2.6, 150, 11.5, .36, 'Beton'), (5.9, 156, 12.6, .38, 'Beton'), (6.7, 158, 9.6, .3, 'Klinker'),
                             (8.6, 148, 10.4, .34, 'Beton'), (11.8, 152, 13.4, .42, 'Beton'), (12.7, 156, 10.2, .34, 'Klinker'),
                             (16.1, 150, 12., .38, 'Beton'), (19.4, 146, 9.4, .32, 'Klinker'), (20.6, 152, 12.8, .4, 'Beton'),
                             (24.4, 148, 11., .36, 'Beton'), (-.4, 158, 9., .32, 'Klinker')):
        f = f0.child(quer_bei(u, Q), Q)
        f.tube((0, 0, 0), (0, 0, h), r*1.35, tone, r*.8, 9)
        for j in range(3):
            f.tube((0, 0, h*(.8+j*.07)), (0, 0, h*(.8+j*.07)+.34), r*1.02, 'Lack rot' if j%2 == 0 else 'Bahn weiß', r*.98, 9)
        f.box(0, -r, h+.1, .2, .1, .2, 'Rücklicht')
    for u in (4.6, 6.4, 7., 9.4, 14.6, 15.3, 18.4, 22.8, 23.5):
        f = f0.child(quer_bei(u, 131.), 131.)
        f.lump(0, 0, 1.1, 1., 1., 1., 'Bahn weiß', n=12, bands=7)
        for i in range(4):
            f.tube((cos(i*1.57+.8), sin(i*1.57+.8), 0), (.86*cos(i*1.57+.8), .86*sin(i*1.57+.8), 1.), .08, 'Eisen', n=4)
    for a, b, z in ((3.2, 9.8, 1.15), (10.2, 18.6, 1.3), (19., 28., 1.1)):
        P0, P1 = quer_bei(a, 130.), quer_bei(b, 130.)
        for k in range(3):
            f0.tube((P0, 130., z+k*.16), (P1, 130., z+k*.16), .07, ('Flußstahl', 'Lack grün', 'Bahn weiß')[k], n=4)
        for i in range(round((P1-P0)/2.4)):
            f0.box(P0+i*2.4, 130., z/2, .1, .1, z, 'Eisen')
    for u, high, rise, drift, size in ((5.9, 12.6, 1.5, 2.5, .5), (8.6, 10.4, .9, 1.7, .36), (11.8, 13.4, 2., 3.1, .62), (16.1, 12., 1.1, 2.1, .44),
                                       (20.6, 12.8, 1.7, 2.6, .55), (2.6, 11.5, 1., 1.6, .36), (24.4, 11., 1., 2., .4),
                                       (10.2, 3., .8, 1.2, .3), (17.6, 2.6, .9, 1.4, .34), (4.5, 2.8, .6, 1., .26)):
        dampf(u, lens.see(*lokal(stadt(quer_bei(u, 152.), 152., high)))[1], lokal(stadt(0, 152.))[1]+3., rise, drift, size, rng)


def seilbrücke(P0, Q0, P1, Q1, at, high, back, name, h=1.05):
    """A cable-stayed bridge with a single A-shaped pylon."""
    f = Viertel(name)
    n = 22
    def deck(t, y=0., z=0.):
        dP, dQ = P1-P0, Q1-Q0
        k = hypot(dP, dQ)
        return P0+dP*t-dQ/k*y, Q0+dQ*t+dP/k*y, h*min(1., 5.*t, 5.*(1-t)+.3)+z
    for i in range(n):
        a, b = i/n, (i+1)/n
        row = [deck(t, y, z) for t in (a, b) for y, z in ((-.7, 0), (.7, 0), (.7, -.26), (-.7, -.26))]
        f.shape(row, [(0, 1, 5, 4), (3, 0, 4, 7), (1, 2, 6, 5)], 'Beton')
        f.shape([deck(a, -.72, 0), deck(b, -.72, 0), deck(b, -.72, .14), deck(a, -.72, .14)], [(0, 1, 2, 3)], 'Flußstahl')
        if i%3 == 1:
            f.box(*deck(a, .1, .16), .5, .2, .18, lackierung[i%5])
        if i%2:
            f.box(*deck(a, -.6, .42), .05, .05, .8, 'Eisen')
            f.box(*deck(a, -.45, .82), .14, .1, .07, 'Laterne')
    for t in (.12, .3, .84):
        x, y, z = deck(t, 0, -.26)
        f.box(x, y, (z-.5)/2, .5, .5, z+.5, 'Beton')
    head = deck(at, 0, high)
    for y in (-.95, .95):
        f.tube(deck(at, y, -h-.3), head, .2, 'Beton', .14, 6)
    f.tube(head, (head[0], head[1], head[2]+.7), .15, 'Beton', .1, 6)
    for i in range(1, 9):
        for t in (at-i*(at-.1)/9, at+i*(back-at)/9):
            z = head[2]-.12*i
            f.tube((head[0], head[1], head[2]+.4-.1*i), deck(t, 0, .05), .035, 'Bahn weiß', n=3)




def frachter(P, Q, turn, length, cargo, rng):
    """A Rhine barge. Hoppers, containers or a tanker deck."""
    f = Viertel('Rhein • Schiffe', P, Q, -.3, turn)
    a = length/2
    hull = [(-a, -.42), (a-.9, -.42), (a, 0), (a-.9, .42), (-a, .42)]
    f.shape([(x, y, 0) for x, y in hull]+[(x*1.01, y*1.08, .34) for x, y in hull],
            [(i, (i+1)%5, 5+(i+1)%5, 5+i) for i in range(5)]+[(5, 6, 7, 8, 9)], 'Rumpf')
    if cargo == 'container':
        for i in range(round((length-3.)/.75)):
            for j in range(rng.choice((1, 2, 2))):
                f.box(-a+2.4+i*.75, 0, .5+j*.28, .7, .64, .26, rng.choice(lackierung+('Lack grün', 'Ziegel hell')))
    elif cargo == 'tank':
        f.box(.4, 0, .42, length-3.4, .5, .18, 'Lack rot')
        for i in range(5):
            f.box(-a+2.6+i*(length-4)/5, 0, .55, .2, .3, .14, 'Bahn weiß')
    else:
        for i in range(4):
            f.lump(-a+2.6+i*(length-3.8)/4, 0, .36, .8, .38, .26, 'Acker', rng, 7)
    f.box(-a+.9, 0, .62, 1.1, .62, .56, 'Bahn weiß')
    f.box(-a+.95, 0, .98, .6, .5, .2, 'Glas')
    f.box(-a+.95, -.32, .72, .7, .02, .18, 'Schaufenster')
    f.tube((a-.7, 0, .3), (a-.7, 0, .95), .025, 'Eisen', n=4)
    f.box(a-.7, 0, .96, .1, .1, .1, 'Laterne')


def burg(w):
    """Hambach Castle: a crenellated hall of three storeys, its stair tower and the ring wall."""
    b = bd.city_parts()
    stone, dark = 'e0b466', 'b98f55'
    b.block(-.06*w, 0, .26*w, .62*w, .24*w, .52*w, stone)
    b.block(.3*w, -.04*w, .35*w, .15*w, .2*w, .7*w, stone)
    b.block(-.42*w, .02*w, .19*w, .16*w, .26*w, .38*w, dark)
    b.block(0, -.22*w, .07*w, 1.24*w, .1*w, .22*w, dark)
    for i in range(7):
        b.block((-.34+i*.0933)*w, -.105*w, .545*w, .045*w, .03*w, .05*w, stone)
        for j in range(3):
            b.block((-.34+i*.0933)*w, -.121*w, (.2+.12*j)*w, .036*w, .004*w, .07*w, 'cool')
    for x in (.24, .3, .36):
        b.block(x*w, -.125*w, .725*w, .03*w, .03*w, .05*w, stone)
    return b


def weinberge(wall):
    """Vines on the foot of the wall below the woods, in two tiers of plots with lanes between them."""
    f, rng, eye = Frame('Valley • Weinberge'), Random(1832), (lens.x, lens.d, lens.z)
    tops = [np.maximum.accumulate([lens.see(*q)[1] for q in line]) for line in wall.points[:,:wall.rows+1]]
    def hang(u, top):
        # The point of the slope seen at this place in the frame, a touch nearer the eye so that nothing flickers.
        i = int(np.argmin(np.abs(wall.us-u)))
        t = float(np.interp(top, tops[i], range(wall.rows+1)))
        k = min(int(t), wall.rows-1)
        q = wall.points[i, k]*(k+1-t)+wall.points[i, k+1]*(t-k)
        return tuple(e+(float(c)-e)*.997 for c, e in zip(q, eye))
    def rand(u, tier):
        # Lower edge, the lane between the tiers, and the edge of the woods.
        return (.4275, .4221+.0004*sin(1.3*u), .4192+.0011*sin(.62*u+1.)+.0006*sin(1.9*u))[tier]
    for tier in (0, 1):
        u = -26.
        while u < 25:
            wide, lean = rng.uniform(.5, 1.5), rng.uniform(-.25, .25)
            tone = rng.choice(('Weinberg hell', 'Weinberg hell', 'Weinberg', 'Weinberg braun'))
            n = max(4, round(wide/.1))
            for i in range(n):
                a, b = u+.94*wide*i/n, u+.94*wide*(i+1)/n
                for j in range(3):
                    f.face([hang(v+lean*t, rand(v, tier)-.0002+(rand(v, tier+1)+.0002-rand(v, tier))*t)
                            for v, t in ((a, j/3), (b, j/3), (b, (j+1)/3), (a, (j+1)/3))], tone if i%2 else 'Weinberg')
            u += wide


def haardt():
    """The wooded wall above the wine route with its castles, and the lone Donnersberg."""
    bd.air(evening='b7abc6', day='b4cbe6', dawn='bba8c6')
    donner = bd.hills('Donnersberg', [(-24,.5),(-8,.4),(.5,.55),(3,.85),(5,1.45),(7,1.75),(9.4,1.7),(11.5,1.2),(14,.8),(18,.9),(24,.6)],
                      205., .4238, haze=.68, detail=.7, seed=3)
    x, d, z = donner.crest(6.6)
    k = 1/lens.scale(d)
    Frame('Valley • Sender', x, d, z).tube((0, 0, -.2*k), (0, 0, .5*k), .016*k, 'Lack rot', .006*k, 4)
    bd.hills('Pfälzerwald', [(-24,2.6),(-21,2.9),(-18,2.45),(-14.5,2.75),(-11,2.15),(-8,1.85),(-5,1.45),(-2,1.),(2,.6),(9,.35),(24,.35)],
             190., .4252, haze=.56, detail=.75, seed=5)
    wall = bd.hills('Haardt', [(-24,1.35),(-20.5,1.95),(-17.6,1.2),(-15.4,1.75),(-12.6,1.05),(-9.8,1.4),(-7.8,.8),(-6.2,1.25),(-4.6,.7),
                               (-2,.42),(3,.2),(10,.25),(16,.5),(24,.35)], 172., .4277, haze=.27, detail=.85, seed=8, mist=.1, lights=54)
    weinberge(wall)
    x, d, z = wall.crest(-6.2)
    k = 1/lens.scale(d)
    bd.put(burg(.95*k), 'Burgen • Hambach', x, d-.5, z-.12*k, haze=.22, flood=.55, paint=True)
    x, d, z = wall.crest(-15.4)
    bd.put(bd.castle(.75*k, .8*k, wall='cda670', style='fort', towers=2), 'Burgen • Wachtenburg', x, d-.5, z-.1*k, .3,
           haze=.24, flood=.45, paint=True)
    for i, u in enumerate((11.6, 12.7, 13.9, 17.4, 18.5, 19.9, 21.6)):
        x, z = lens.at(u, .4108-.002*(i%3), 171.)
        f = Frame('Valley • Windräder', x, 171., z)
        h = 1.05/lens.scale(171.)
        f.tube((0, 0, -.6*h), (0, 0, .62*h), .022*h, 'Bahn weiß', .012*h, 5)
        for j in range(3):
            a = 2*pi*j/3+i*.7
            f.tube((0, -.03, .62*h), (.4*h*sin(a), -.03, .62*h+.4*h*cos(a)), .016*h, 'Bahn weiß', .003*h, 4)


group('10  •  Wasserturm')
turm()
finish()

group('11  •  Friedrichsplatz')
boden()
wasser()
gartenhof()
laube()
finish()

group('12  •  Arkaden')
ringstraße()
arkaden(-1)
arkaden(1)
finish()

group('13  •  Kaiserring')
rosengarten()
kunsthalle()
vorplatz()
kaiserring()
finish()

group('14  •  Augustaanlage')
augustaanlage()
höfe()
vordergrund()
passanten()
finish()

group('15  •  Quadrate')
straßen()
quadrate()
laternen()
stadtgrün()
finish()

group('16  •  Wahrzeichen')
neckarstadt()
rathaus()
jesuitenkirche()
konkordienkirche()
schloss()
fernmeldeturm()
hafen()
tone = Random(97)
hochhaus(-35.7, 20.6, 1.7, 3., 7.6, 'Glasfassade', tone, crown='Flußstahl')
hochhaus(28., 13.4, 2.4, 2., 7.3, 'Putz weiß', tone)
hochhaus(26.6, 15.8, 2.2, 1.6, 4.2, 'Beton', tone)
for P, Q, h in ((48.4, 20.4, 7.8), (48., 32.2, 8.1), (47.6, 43.6, 7.6)):
    hochhaus(P, Q, 2.2, 2.2, h, 'Beton', tone, crown='Putz weiß')
    hochhaus(P+1.6, Q+.8, 1.6, 1.8, h*.86, 'Putz grau', tone, crown='Putz weiß')
straßenbahn(Viertel('Quadrate • Straßenbahn', .3, 13.5, .05, 90.), 5.6, .42)
straßenbahn(Viertel('Quadrate • Straßenbahn', -.3, 33., .05, 90.), 5.6, .42)
neckarbrücke(28., 'Kurpfalzbrücke')
finish()

group('17  •  Rhein und Neckar')
flüsse()
seilbrücke(3.4, 57., 13., 133., .74, 9.4, .99, 'Rheinbrücken')
seilbrücke(-22., 135., -60., 162., .5, 9.8, .96, 'Valley • Pylonbrücke', 1.7)
for P, Q, turn, length, cargo in ((-22., 88., 4., 12., 'container'), (-62., 100., -3., 11., 'tank'), (24., 97., 176., 12.5, 'schüttgut'),
                                  (-4., 108., 2., 10., 'schüttgut'), (62., 84., 172., 13., 'container'), (-95., 80., 5., 12., 'schüttgut'),
                                  (36., 24., 88., 6.5, 'tank')):
    frachter(P, Q, turn, length, cargo, Random(round(P)))
finish()

group('18  •  Pfalz')
ebene()
ludwigshafen()
werk()
haardt()
finish()
for puff in sc.objects:
    if puff.name.startswith('Valley • Dampf'):
        puff.data.polygons.foreach_set('use_smooth', [True]*len(puff.data.polygons))
dunst(dict.fromkeys(('Auwald', 'Weinberg', 'Weinberg hell', 'Weinberg braun', *felder)), strength=.32)
dunst(dict.fromkeys((
    *wände, *dächer, *scheiben, *lacke, 'Rotsandstein', 'Sandstein rosa', 'Kupferpatina', 'Kupfer alt', 'Kiesdach', 'Bitumen',
    'Beton', 'Glas', 'Glasfassade', 'Tiefe', 'Schaufenster', 'Leuchtband', 'Laterne', 'Rücklicht', 'Eisen', 'Flußstahl', 'Rumpf',
    'Bahn blau', 'Bahn weiß', 'Schiene', 'Reifen', 'Straßen', 'Asphalt', 'Pflaster', 'Gehweg', 'Kies', 'Rasen', 'Fjord')))
