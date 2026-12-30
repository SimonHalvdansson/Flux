"""The Atomium on the Heysel plateau, looking south over Brussels.

The iron crystal is surveyed: a cube of 47 m that stands on one corner, with spheres
of 18 m on its corners and in the middle. The boulevard in front keeps that scale. Behind
it distance and houses shrink together, so that the park of Laeken, the canal, the old
centre and the upper town all stand between the steel and the Sonian Forest.
"""
from itertools import product
from math import atan2, ceil, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

import backdrop as bd
from civic import frieze, lathe, polygon, rings, tricolour
from hillside import TreeSpan, aim_camera, color, foliage, key, moments

m = .168                                                # one metre around the landmark
pitch, sight, target = radians(10.), 1.5*focus, 8.2
aim_camera(xyz(0., -sight*cos(pitch), target+sight*sin(pitch)), 10., 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))


def ease(t):
    t = min(1., max(0., t))
    return t*t*(3.-2.*t)


def across(u, d, z=0.):
    """The x that appears u metres right of the centre of the frame."""
    return u*(sight+d*cos(pitch)-(z-target)*sin(pitch))/focus


def smooth(ob, angle=38.):
    ob.data.polygons.foreach_set('use_smooth', [True]*len(ob.data.polygons))
    ob.data.set_sharp_from_angle(angle=radians(angle))
    return ob


class Placed(type(city_parts())):
    """A corner of a shared batch with its own origin, turn and size."""
    def __init__(self, parent, x, d, z, turn=0., size=1.):
        super().__init__()
        self.parent, self.at, self.k = parent, (x,d,z), (size*cos(turn), size*sin(turn), size)

    def add(self, vs, fs, finish):
        (x,d,z), (c,s,k) = self.at, self.k
        self.parent.add([(x+u*c-v*s, d+u*s+v*c, z+w*k) for u,v,w in vs], fs, finish)


# --- Light in the steel ------------------------------------------------------------------
# The painted sky is a flat picture that mirrors cannot see. Glossy rays get their own
# dome instead: dark ground, a bright horizon, the zenith, and the sun's side of the sky.
domes = {
    'evening': (('353744',.8), ('4d4a55',.8), ('ffc894',1.5), ('f2bfae',1.15), ('9ab3ea',.95), ('3f69c4',.8)),
    'day':     (('55616a',.8), ('74808a',.9), ('f4f8ff',1.35), ('cfe3ff',1.2), ('86b4f2',1.), ('2f6cc9',.85)),
    'dawn':    (('3b3b4b',.7), ('55506a',.7), ('ffc3a2',1.2), ('eab6bd',1.), ('97a0de',.85), ('4d62b8',.7)),
    'dusk':    (('1f2236',.6), ('30304c',.6), ('f4947e',.85), ('b9789d',.7), ('5a5fae',.6), ('26367f',.5)),
    'night':   (('0d1222',.6), ('1b2038',.6), ('8a7f94',.42), ('46548e',.4), ('1f3372',.42), ('0b1743',.4)),
}
glows = dict(evening=('ffa256',3.1), day=('fff3dc',.5), dawn=('ffb27e',1.4), dusk=('ff7f5c',1.), night=('ffb87a',.1))


def mirror_sky():
    nt = sc.world.node_tree
    new, link = nt.nodes.new, nt.links.new
    ray = new('ShaderNodeTexCoord').outputs['Generated']
    split = new('ShaderNodeSeparateXYZ')
    link(ray, split.inputs[0])
    level = new('ShaderNodeMapRange')
    level.inputs['From Min'].default_value = -1.
    link(split.outputs['Z'], level.inputs['Value'])
    ramp = new('ShaderNodeValToRGB')
    stops = ramp.color_ramp.elements
    for t in (.485, .503, .57, .7):
        stops.new(t)
    link(level.outputs[0], ramp.inputs[0])
    side = new('ShaderNodeVectorMath')
    side.operation = 'DOT_PRODUCT'
    side.inputs[1].default_value = xyz(.9, -.4, .18).normalized()
    link(ray, side.inputs[0])
    lobe = new('ShaderNodeMapRange')
    lobe.interpolation_type = 'SMOOTHERSTEP'
    lobe.inputs['From Min'].default_value = .25
    link(side.outputs['Value'], lobe.inputs['Value'])
    warm = new('ShaderNodeVectorMath')
    warm.operation = 'SCALE'
    link(lobe.outputs[0], warm.inputs['Scale'])
    total = new('ShaderNodeVectorMath')
    link(ramp.outputs[0], total.inputs[0])
    link(warm.outputs[0], total.inputs[1])
    for frame, phase in moments:
        for stop, tone in zip(stops, domes[phase]):
            key(stop, 'color', color(*tone), frame)
        key(warm.inputs[0], 'default_value', color(*glows[phase])[:3], frame)
    dome, mix = new('ShaderNodeBackground'), new('ShaderNodeMixShader')
    dome.name = 'Mirror dome'
    link(total.outputs[0], dome.inputs[0])
    link(new('ShaderNodeLightPath').outputs['Is Glossy Ray'], mix.inputs[0])
    link(nt.nodes['Background'].outputs[0], mix.inputs[1])
    link(dome.outputs[0], mix.inputs[2])
    link(mix.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD').inputs['Surface'])


mirror_sky()

# --- Finishes ----------------------------------------------------------------------------
def shine(name, tone, rough, levels, metal=0., light=None):
    """A finish that lights up by its own timetable."""
    bs = surface(name, tone, rough, metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(light or tone)
    for frame, phase in moments:
        key(bs.inputs['Emission Strength'], 'default_value', levels.get(phase,0.), frame)
    return name


surface('Inox', 'e3e8ee', .13, 1.)
surface('Geborsteld', 'c3cad3', .3, .95)
surface('Voeg', '3d4550', .5, .6)
surface('Staal', 'ccd2d8', .34, .8, ('a3abb5',(2.,2.,2.),.002))
shine('Ledring', 'e9ecf0', .3, dict(dawn=.7, evening=.3, dusk=6., night=9.), light='fff0d2')
shine('Patrijspoort', '1d2732', .1, dict(dawn=.6, evening=.35, dusk=1.7, night=2.6), .3, 'ffbe6e')
shine('Glaswand', '2b3a48', .08, dict(dawn=.5, evening=.35, dusk=1.3, night=1.9), .3, 'ffc47c')
surface('Beton', 'cfc8bb', .8, 0, ('b3aa9b',(1.6,1.6,1.6),.004))
surface('Blauwe steen', '8f969e', .7, 0, ('737b85',(2.,2.,2.),.004))
surface('Klinkers', 'd0bfa6', .8, 0, ('b9a588',(1.3,1.3,1.3),.004))
surface('Dolomiet', 'dfcfb2', .9, 0, ('cdb893',(1.1,1.1,1.1),.004))
surface('Asfalt', '62646d', .85, 0, ('54565f',(.8,.8,.8),.004))
surface('Markering', 'efeade', .7)
surface('Gazon', '86a14f', .95, 0, ('66863f',(.32,.32,.32),.02))
shine('Schuim', 'f4fbff', .5, dict(dawn=.12, dusk=.55, night=.8), light='cfe6ff')
surface('Wit', 'f3f1ea', .45, .05)

AIR = dict(dawn='b9a6c6', day='a9c4e4', evening='a9a4c6', dusk='6f6795', night='22315c')


def mist(mat, share=1., near=18., far=112., thick=.46):
    """Air between the plateau and whatever stands behind it, by true depth."""
    nt = material(mat).node_tree
    new, link = nt.nodes.new, nt.links.new
    depth = new('ShaderNodeVectorMath')
    depth.operation = 'DOT_PRODUCT'
    depth.inputs[1].default_value = xyz(0., 1., 0.)
    link(new('ShaderNodeNewGeometry').outputs['Position'], depth.inputs[0])
    fade = new('ShaderNodeMapRange')
    fade.inputs['From Min'].default_value, fade.inputs['From Max'].default_value = near, far
    fade.inputs['To Max'].default_value = thick*share
    link(depth.outputs['Value'], fade.inputs['Value'])
    air, mix = new('ShaderNodeEmission'), new('ShaderNodeMixShader')
    for frame, phase in moments:
        key(air.inputs[0], 'default_value', color(AIR[phase]), frame)
    out = nt.nodes['Material Output'].inputs['Surface']
    link(fade.outputs[0], mix.inputs[0])
    link(out.links[0].from_socket, mix.inputs[1])
    link(air.outputs[0], mix.inputs[2])
    link(mix.outputs[0], out)
    return mat


def town(name, tone, rough=.72, metal=0., *, grain=None, glow=0, flood=0., light=None):
    """A finish behind the plateau. flood is the strength of its floodlights after sunset."""
    if flood:
        levels = {k: flood*v for k,v in dict(dawn=.25, evening=.06, dusk=.8, night=1.).items()}
        mist(shine(name, tone, rough, levels, metal, light))
        return name
    surface(name, tone, rough, metal, grain, glow)
    return mist(name, .45 if glow else 1.)


walls = {k: [town('Gevel '+h, h) for h in tones] for k,tones in dict(
    wit=('f1e9d9','e3d6c0','d8cdbd'), geel=('dcc193','cdb187','e6d3ad'), baksteen=('a55f45','8c4c39','b87a5a'),
    grijs=('bdb8b2','a9a39c','cfc9c0')).items()}
tiles = [town('Pannen '+h, h) for h in ('ab5f40','8f4d38','b8744f','7c4434')]
slates = [town('Leien '+h, h, .5) for h in ('4a5466','5d6779','3f4757')]
flats = [town('Dak '+h, h) for h in ('8d8984','6f6e74','a39d93')]
pane = town('Ramen', '3a4658', .16, .3)
lit = shine('Verlicht', '56606c', .3, dict(dawn=1.3, evening=.75, dusk=2.7, night=3.), light='ffac54')
mist(lit, .45)
town('Kade', '9c9288')
town('Koper', '6fa58f', .5, .2, flood=.1, light='a8e0c0')
town('Witsteen', 'efe5d0', flood=.42, light='ffd9a0')
town('Gobertange', 'e9d3a4', flood=.85, light='ffc468')
town('Baksteen licht', 'b98a63', flood=.3, light='ffb878')
town('Goud', 'f2c14e', .28, .8, flood=.9, light='ffd070')
for h in ('4f7391','6b8ea6','3c5a78','8ca3b1','5b6c7e'):
    town('Glas '+h, h, .12, .5)
town('Kozijn', 'aab4be', .5)
town('Travertijn', 'dccfb8')
for name,tone,shade in (('Weide licht','8ba353','6f8d43'),('Weide donker','6c8a47','55743b'),('Hooiland','a3a45c','82914c')):
    surface(name, tone, .95, 0, (shade,(.5,.5,.5),.03))
    mist(name)
surface('Gras Laken', '7d9650', .95, 0, ('55743c',(.3,.3,.3),.03))
mist('Gras Laken')
surface('Wijken', '80796f', .9, 0, ('66705a',(.35,.35,.35),.03))
mist('Wijken')

# --- Ground ------------------------------------------------------------------------------
axis = radians(-9.)      # the boulevard comes in from the lower left
end = 101.
canal = [(-62.,39.5), (-34.,44.), (-16.,47.5), (0.,51.), (10.,54.5), (18.,59.5), (27.,67.), (42.,80.)]
canal_half, canal_level = 2.5, -3.72
# Streets that lead away from the plateau, each with its half width at the canal.
avenues = [([(-20.,41.),(-16.8,50.),(-12.4,102.)],1.3), ([(3.4,50.),(.4,102.)],1.35), ([(23.,54.),(15.,102.)],1.2),
           ([(-52.,70.),(-22.,73.),(0.,76.5),(22.,74.),(52.,69.)],.95)]
reserved = []
# Level ground under the pond, the pavilions and the stadium, (x, d, radius, z).
plots = [(-25.4,-27.5,7.4,-.12), (-22.5,3.2,6.4,0.), (22.6,-6.2,9.4,0.), (45.,18.,17.,-.3), (8.,17.5,3.,-.25),
         (23.6,-22.6,9.2,-.05), (-26.,-47.6,6.8,-.1), (15.4,-41.,10.6,-.14)]


def av(u, v):
    """u metres right of the axis, v metres from the crystal towards the viewer."""
    return u*cos(axis)+v*sin(axis), u*sin(axis)-v*cos(axis)


def along(path, x, d):
    """Distance to a polyline and the direction of its nearest segment."""
    best = 1e9, 0.
    for (a,p),(b,q) in zip(path, path[1:]):
        dx, dd = b-a, q-p
        t = min(1., max(0., ((x-a)*dx+(d-p)*dd)/(dx*dx+dd*dd)))
        gap = hypot(x-a-t*dx, d-p-t*dd)
        if gap < best[0]:
            best = gap, atan2(dd, dx)
    return best


def free(x, d, r=0.):
    """Whether a circle keeps clear of the water, the avenues and the monuments."""
    if d > 34. and along(canal, x, d)[0] < canal_half+1.2+r:
        return False
    if d > 40. and any(along(path, x, d)[0] < half*(1.-(d-50.)/150.)+r for path,half in avenues):
        return False
    return all(hypot(x-a, d-b) > r+c for a,b,c in reserved)


def clear(u, d, *spots):
    """Keep houses and trees off circles (x, d, r) around the point at u in the frame."""
    x = across(u, d)
    reserved.extend((x+a, d+c, r) for a,c,r in spots)
    return x


def ground(x, d):
    z = -3.45*ease((d-12.)/44.)-1.25*ease((d-88.)/26.)
    z += .85*exp(-((x+3.)/26.)**2-((d-82.)/8.)**2)
    z += 1.35*exp(-((x-14.)/8.)**2-((d-63.)/8.)**2)
    if d < 40.:
        wild = ease((hypot(x,d+4.)-17.)/10.)*ease((abs(x*cos(axis)+min(0.,d)*sin(axis))-13.)/8.)*ease((40.-d)/8.)
        z += wild*(.42*sin(.21*x+1.)*cos(.17*d)+.2*sin(.43*x-.31*d))
        for a,c,r,level in plots:
            z += (level-z)*(1.-ease((hypot(x-a,d-c)-r)/4.))
    return z


def turf(x, d):
    """The same slope between the points of its mesh, for anything laid flat on the grass."""
    i, j = x//1, d//1
    u, v = x-i, d-j
    return (ground(i,j)*(1.-u)+ground(i+1,j)*u)*(1.-v)+(ground(i,j+1)*(1.-u)+ground(i+1,j+1)*u)*v


def bed(x, d):
    return ground(x,d)-1.5*(1.-ease((along(canal,x,d)[0]-canal_half+.5)/1.))


group('01  •  Plateau')
grid_mesh('Plain', 116, 148, lambda i,j: (lambda x,d: xyz(x,d,bed(x,d)))(i-58., j-104.), 'Gras Laken')
grid_mesh('Road bed', 128, 90, lambda i,j: (lambda x,d: xyz(x,d,bed(x,d)))(i-64., j*.8+44.), 'Wijken')


def trace(path, step=1.5):
    """Points along a polyline with the normal of the street, (x, d, nx, nd)."""
    spots = []
    for (a,p),(c,q) in zip(path, path[1:]):
        n = max(1, round(hypot(c-a,q-p)/step))
        spots += [(a+(c-a)*i/n, p+(q-p)*i/n) for i in range(n)]
    found = []
    for i,(x,d) in enumerate(spots):
        (a,p),(c,q) = spots[max(0,i-1)], spots[min(len(spots)-1,i+1)]
        s = hypot(c-a,q-p)
        found.append((x, d, -(q-p)/s, (c-a)/s))
    return found


sea = material('Fjord').node_tree
for stop,tone in zip(sea.nodes['Color Ramp'].color_ramp.elements, ('38596f','567f99')):
    stop.color = color(tone)
sea.nodes['Principled BSDF'].inputs['Metallic'].default_value = .45
sea.nodes['Principled BSDF'].inputs['Roughness'].default_value = .06
sea.nodes['Bump'].inputs['Distance'].default_value = .014
mist('Fjord', .8)
bank = trace(canal)
mesh('Kanaal', [xyz(x+k*u,d+k*v,canal_level) for x,d,u,v in bank for k in (-canal_half-.3,canal_half+.3)],
     [(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(bank)-1)], 'Fjord')
b = city_parts()
for side in (-1,1):
    rows = []
    for x,d,u,v in bank:
        top = ground(x+side*(canal_half+.6)*u, d+side*(canal_half+.6)*v)+.05
        rows.append([(x+side*k*u, d+side*k*v, z) for k,z in
                     ((canal_half,canal_level-.3),(canal_half,top),(canal_half+1.2,top),(canal_half+1.2,top-1.))])
    for one,two in zip(rows,rows[1:]):
        for k in range(3):
            b.face([one[k],one[k+1],two[k+1],two[k]][::side], 'Kade')
b.draw('Kanaal • kaden', 0, 0, 0)

# --- Atomium -----------------------------------------------------------------------------
radius, foot = 9.*m, 11.6*m
turn = radians(21.)
axes = [np.array((sqrt(2/3)*cos(turn+i*tau/3), sqrt(2/3)*sin(turn+i*tau/3), 1/sqrt(3))) for i in range(3)]
corner = {c: np.array((0.,0.,foot))+47.*m*sum(k*e for k,e in zip(c,axes)) for c in product((0,1), repeat=3)}
heart = np.array((0.,0.,foot+47.*m*sqrt(3)/2))
spheres = list(corner.values())+[heart]


def unit(v):
    return v/np.linalg.norm(v)


def skin(rows=4):
    """Steel sheets, the nine great circles and their lamps, on a sphere of radius 1.

    The mirror planes of the cube cut every sphere into 48 triangles of 16 sheets each.
    """
    sheets, circles, lamps = [], [], []
    for i,j in ((0,1),(1,0),(0,2),(2,0),(1,2),(2,1)):
        for a,b,c in product((-1,1), repeat=3):
            p = a*axes[i]+b*axes[j]
            tri = (a*axes[i], unit(p), unit(p+c*axes[3-i-j]))
            if np.dot(np.cross(tri[1]-tri[0], tri[2]-tri[0]), tri[0]) < 0:
                tri = tri[::-1]
            grid = {}
            for s in range(rows+1):
                for t in range(rows+1-s):
                    w = np.array((rows-s-t, s, t))/rows*.966+.034/3
                    grid[s,t] = unit(sum(k*v for k,v in zip(w,tri)))
            for s in range(rows):
                for t in range(rows-s):
                    sheets.append((grid[s,t],grid[s+1,t],grid[s,t+1]))
                    if s+t < rows-1:
                        sheets.append((grid[s+1,t],grid[s+1,t+1],grid[s,t+1]))
    for n in axes+[unit(axes[i]+s*axes[j]) for i,j in ((0,1),(0,2),(1,2)) for s in (-1,1)]:
        p = unit(np.cross(n, axes[0] if abs(np.dot(n,axes[0])) < .5 else axes[1]))
        q = np.cross(n, p)
        circles.append((n,p,q))
        lamps += [(n, p*cos(a)+q*sin(a), q*cos(a)-p*sin(a)) for a in (tau*(i+.5)/36 for i in range(36))]
    return sheets, circles, lamps


def crystal():
    rng = Random(1958)
    sheets, circles, lamps = skin()
    vs, fs, normals = [], [], []
    trim, bulbs, ports = city_parts(), city_parts(), city_parts()
    for centre in spheres:
        joints = [unit(q-centre) for q in spheres if 1. < np.linalg.norm(q-centre) < 47.1*m]
        for tri in sheets:
            k = len(vs)
            flat = unit(np.cross(tri[1]-tri[0], tri[2]-tri[0]))
            # No sheet is quite flush with its neighbours, so each mirrors its own bit of sky.
            tilt = np.array([rng.gauss(0.,.008) for _ in range(3)])
            vs.extend(centre+radius*v for v in tri)
            fs.append((k,k+1,k+2))
            normals.extend(unit(.72*v+.28*flat+tilt) for v in tri)
        for n,p,q in circles:
            count = 48
            points = [centre+(p*cos(tau*i/count)+q*sin(tau*i/count))*(radius+.004)+n*k
                      for i in range(count) for k in (-.2*m,.2*m)]
            trim.add(points, [(2*i,2*i+1,(2*i+3)%(2*count),(2*i+2)%(2*count)) for i in range(count)], 'Geborsteld')
        for n,v,t in lamps:
            if not any(np.dot(v,j) > .966 for j in joints):
                p, r = centre+v*(radius+.011), .27*m
                bulbs.face([tuple(p+t*a*r+n*c*r) for a,c in ((-1,-.7),(1,-.7),(1,.7),(-1,.7))], 'Ledring')

        def port(azimuth, height, w, h, sides):
            v = np.array((cos(height)*cos(azimuth), cos(height)*sin(azimuth), sin(height)))
            if any(np.dot(v,j) > .94 for j in joints):
                return
            east, north = np.array((-sin(azimuth),cos(azimuth),0.)), np.cross(v,(-sin(azimuth),cos(azimuth),0.))
            ring_ = [unit(v+east*w*x+north*h*y) for x,y in
                     (((-1,-1),(1,-1),(1,1),(-1,1)) if sides==4 else
                      [(cos(tau*i/sides),sin(tau*i/sides)) for i in range(sides)])]
            ports.face([tuple(centre+p*(radius+.014)) for p in ring_], 'Patrijspoort')
        if centre[2] > 90.*m:
            # The panorama belt of the top sphere, with the restaurant above it.
            for i in range(30):
                port(tau*i/30, radians(7.), .088, .062, 4)
            for i in range(24):
                port(tau*(i+.5)/24, radians(25.), .045, .045, 8)
        elif centre[2] < 60.*m:
            for i in range(20):
                port(tau*i/20, radians(13.), .062, .062, 8)
                port(tau*(i+.5)/20, radians(-14.), .062, .062, 8)
    ob = mesh('Atomium • bollen', [xyz(*v) for v in vs], fs, 'Inox', True)
    ob.data.normals_split_custom_set([xyz(*n) for n in normals])
    smooth(trim.draw('Atomium • ribben', 0, 0, 0))
    bulbs.draw('Atomium • ledring', 0, 0, 0)
    ports.draw('Atomium • patrijspoorten', 0, 0, 0)
    core = city_parts()
    for x,d,z in spheres:
        lathe(core, x, d, [(z+radius*.99*sin(a), max(.002,radius*.99*cos(a))) for a in
                           (pi*(i/10-.5) for i in range(11))], 'Voeg', 20)
    core.draw('Atomium • binnenwerk', 0, 0, 0)
    material('Inox')['bake_density'] = 1.8


def lattice():
    """Twelve tubes along the edges of the cube, eight from the heart to its corners."""
    b = city_parts()
    pairs = [(heart, c, 1.65*m) for c in corner.values()]
    pairs += [(corner[a], corner[a[:i]+(1,)+a[i+1:]], 1.65*m) for a in corner for i in range(3) if not a[i]]
    for p,q,r in pairs:
        way = unit(q-p)
        a, c = p+way*radius*.97, q-way*radius*.97
        b.tube(a, c, r, 'Geborsteld', n=20)
        for end,s in ((p,1),(q,-1)):
            o = end+s*way*radius*.985
            b.tube(o, o+s*way*.1, r*1.24, 'Geborsteld', r*1.2, 20)
        span = np.linalg.norm(c-a)
        for i in range(1, round(span/.52)):
            o = a+way*.52*i
            b.tube(o-way*.011, o+way*.011, r*1.016, 'Voeg', n=20)
    smooth(b.draw('Atomium • buizen', 0, 0, 0))


def bipods():
    """Three A-frames under the lower ring. Each holds the emergency stairs of a sphere."""
    b = city_parts()
    for i in range(3):
        a = turn+i*tau/3
        out, side = np.array((cos(a),sin(a),0.)), np.array((-sin(a),cos(a),0.))
        head, base = out*41.*m+np.array((0,0,30.6*m)), out*50.*m
        fall = unit(head-base)
        for s in (-1,1):
            p, q = base+side*s*4.6*m, head+side*s*1.7*m
            rows = []
            for t,w,h in ((0.,.5,.5),(.04,.75,.8),(.45,1.05,1.25),(1.,.75,.8)):
                o = p+(q-p)*t
                rows.append([tuple(o+(side*u*w+out*v*h)*m) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))])
            rings(b, rows, 'Staal')
            lathe(b, p[0], p[1], [(-.02,1.7*m),(.7*m,1.6*m),(1.1*m,.95*m)], 'Beton', 12)
        # The stairs run up the middle, past one wide landing.
        for lo,hi,w in ((.03,.31,1.25),(.35,.97,1.05)):
            p, q = base+(head-base)*lo, base+(head-base)*hi
            rows = [[tuple(o+side*u*w*m+out*v*.45*m) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for o in (p,q)]
            rings(b, rows, 'Geborsteld')
            for k in range(1, round(np.linalg.norm(q-p)/.16)):
                o = p+fall*.16*k
                b.face([tuple(o+side*u*w*.94*m+out*.47*m+fall*v*.028) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))], 'Voeg')
        o = base+(head-base)*.33
        for z,w,h,mat in ((0.,5.2,.35,'Staal'),(1.2,5.2,.12,'Geborsteld')):
            rings(b, [[tuple(o+side*u*w*m+out*v*1.5*m+np.array((0,0,(z+k*h)*m))) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                      for k in (0,1)], mat)
        p, q = base+(head-base)*.68, side*2.9*m
        b.tube(p-q, p+q, .38*m, 'Staal', n=8)
    b.draw('Atomium • steunen', 0, 0, 0)


def pavilion():
    b = city_parts()
    lathe(b, 0, 0, [(0,2.62),(.07,2.62),(.07,2.42),(.14,2.42),(.14,.4)], 'Blauwe steen', 64)
    lathe(b, 0, 0, [(.13,1.95),(.76,1.95)], 'Glaswand', 64)
    lathe(b, 0, 0, [(.74,2.12),(.78,2.27),(.92,2.27),(.96,2.2),(.96,1.4),(1.06,1.3)], 'Wit', 64)
    for i in range(32):
        a = tau*i/32
        b.tube((1.965*cos(a),1.965*sin(a),.13),(1.965*cos(a),1.965*sin(a),.76),.014,'Staal',n=5)
    smooth(b.draw('Atomium • paviljoen', 0, 0, 0))


group('02  •  Atomium')
crystal()
lattice()
bipods()
pavilion()

# --- Trees -------------------------------------------------------------------------------
greens = [foliage('Loof '+h, h) for h in ('35512d','4c6c33','69893f','86a34d','a8b85e',
                                          '2a442f','3b5c3a','557546','759152','96ad64',
                                          '3f5a2c','5f7a33','839a3f','a5b04e','c4c768',
                                          '3b2428','553234','704643','8b5d52','a87b6a',
                                          '5d7043','7c9156','9aaa69','b4bf7f','ced29a')]
for g in greens:
    mist(g, thick=.38)


def blob(r, c, w, h, rows, leaves, size, vs, fs, ids, tone):
    """A soft, dark core of six sides under a coat of small sprays."""
    start, twist = len(vs), r.uniform(0,tau)
    levels = {3: ((-.8,.45),(.02,.9),(.8,.42)), 4: ((-.85,.3),(-.32,.86),(.36,.86),(.86,.32))}[rows]
    for k,(z,rad) in enumerate(levels):
        for i in range(6):
            a, t = twist+i*tau/6+.5*k, rad*r.uniform(.9,1.08)*w
            vs.append((c[0]+t*cos(a), c[1]+t*sin(a), c[2]+h*(z+.08*cos(2*a))))
        if k:
            o = start+6*(k-1)
            for i in range(6):
                fs.append((o+i,o+(i+1)%6,o+(i+1)%6+6,o+i+6))
                ids.append(max(0,min(4,tone+k-2)))
    o = start+6*(rows-1)
    fs += [(o,o+1,o+2,o+3),(o,o+3,o+4,o+5)]
    ids += [min(4,tone+rows-2)]*2
    for i in range(leaves):
        a, tip = 2.399*i+twist, -.72+1.7*(i+r.random())/leaves
        flat = sqrt(max(0.,1.-min(1.,tip)**2))
        out = np.array((cos(a)*flat, sin(a)*flat, min(1.,tip)))
        q = np.array(c)+out*np.array((w,w,h))*r.uniform(.9,1.08)
        # Sprays lie on the crown like shingles, each with its own tilt.
        n = out+np.array([r.gauss(0.,.42) for _ in range(3)])
        n /= np.linalg.norm(n)
        t = np.cross(n, (r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)))
        t *= size*r.uniform(.75,1.25)/np.linalg.norm(t)
        k = np.cross(n, t)*r.uniform(.55,.8)
        j = len(vs)
        vs.extend(map(tuple, (q-t, q-k, q+t, q+k)))
        fs.append((j,j+1,j+2,j+3))
        ids.append(max(0,min(4,tone+(1 if tip>.45 else 0 if tip>-.2 else -1)+r.choice((-1,0,0,0,1)))))


def crown(seed, blobs, rows, leaves, width, base, size=.06, lean=1.7):
    """A tree of height 1. Returns vertices, quads and tones."""
    r = Random(seed)
    vs, fs, ids = [], [], []
    for j in range(blobs):
        t, a = (j+.4)/blobs, j*2.4+r.uniform(-.4,.4)
        w = width*r.uniform(.42,.58)*(1.-.24*t) if blobs > 1 else width
        off = (width-w)*sqrt(max(0.,1.-t**lean))*r.uniform(.84,1.12)
        h = w*r.uniform(.78,.98)
        blob(r, (off*cos(a),off*sin(a),base+h*.8+(1.-base-1.7*h)*t), w, h, rows, leaves, size, vs, fs, ids,
             1 if t<.35 else 2)
    return np.array(vs), np.array(fs), np.array(ids)


def plume(seed):
    """A Lombardy poplar, a column of four long tufts."""
    r = Random(seed)
    vs, fs, ids = [], [], []
    for i,(z,w) in enumerate(((.2,.1),(.41,.135),(.63,.12),(.84,.075))):
        blob(r, (r.gauss(0,.012),r.gauss(0,.012),z), w, .2, 3, 22, .05, vs, fs, ids, 1 if i<2 else 2)
    return np.array(vs), np.array(fs), np.array(ids)


kinds = {
    'plataan':  [crown(11+i, 10, 3, 34, .43, .27, .05) for i in range(7)],
    'linde':    [crown(31+i, 7, 3, 22, .3, .2, .06) for i in range(6)],
    'populier': [plume(151+i) for i in range(5)],
    'bos':      [crown(51+i, 6, 3, 15, .4, .05, .08) for i in range(9)],
    'eik':      [crown(191+i, 7, 3, 23, .42, .07, .062) for i in range(8)],
    'veraf':    [crown(71+i, 3, 3, 5, .42, .02, .14) for i in range(8)],
    'wilg':     [crown(171+i, 8, 3, 20, .47, .03, .07, 2.6) for i in range(4)],
    'stip':     [crown(91+i, 1, 3, 4, .5, -.1, .21) for i in range(8)],
}


class Grove:
    """Many trees in one object. Crowns are cloned from a few models."""
    def __init__(self, name, sway):
        self.name, self.sway, self.rng = name, sway, Random(sum(map(ord,name)))
        self.vs, self.fs, self.ids, self.spans, self.n, self.k = [], [], [], [], 0, 0

    def plant(self, kind, x, d, z, h, spread=1., tone=0):
        vs, fs, ids = self.rng.choice(kinds[kind])
        a = self.rng.uniform(0,tau)
        c, s = cos(a)*h*spread, sin(a)*h*spread
        root = xyz(x,d,z)
        self.vs.append(np.stack((c*vs[:,0]-s*vs[:,1], s*vs[:,0]+c*vs[:,1], h*vs[:,2]),1)+np.array(root))
        self.fs.append(fs+self.n)
        self.ids.append(ids+5*tone)
        self.spans.append((self.k, self.k+len(fs), root))
        self.n += len(vs)
        self.k += len(fs)

    def grow(self):
        ob = mesh(self.name, np.concatenate(self.vs).tolist(), np.concatenate(self.fs).tolist(),
                  greens, True, np.concatenate(self.ids).tolist())
        TreeSpan.save(ob, self.spans)
        ob['breeze'] = self.sway
        return ob

# --- Boulevard du Centenaire -------------------------------------------------------------
def floor(name, u0, u1, v0, v1, z, finish):
    mesh('Ground cover • '+name, [xyz(*av(u,v),z) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))], [(3,2,1,0)], finish)


def ring(name, r0, r1, z, finish, n=112):
    fan = [(r*cos(tau*i/n),r*sin(tau*i/n)) for i in range(n+1) for r in (r0,r1)]
    mesh('Ground cover • '+name, [xyz(x,d,z) for x,d in fan], [(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)], finish)


def way(name, path, width, finish, lift=.05, step=1.):
    """A path or a road that follows the lie of the land."""
    rows = trace(path, step)
    mesh('Ground cover • '+name, [xyz(x+k*u,d+k*v,ground(x+k*u,d+k*v)+lift) for x,d,u,v in rows for k in (-width/2,width/2)],
         [(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(rows)-1)], finish)
    return rows


def curve(points, n=9):
    """A smooth path through a few points."""
    pts = [points[0]]+list(points)+[points[-1]]
    found = []
    for a,b_,c,e in zip(pts,pts[1:],pts[2:],pts[3:]):
        for i in range(n):
            t = i/n
            found.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b_,c,e)))
    return found+[points[-1]]


group('03  •  Boulevard du Centenaire')
petals = [surface('Bloem '+h, h, .6).name for h in ('d8414f','f2c33f','f6f0e4','8f62bd','ef8436','e989a5')]
box_green, bed_green = 'Loof 3b5c3a', 'Loof 4c6c33'


def paving():
    ring('ringweg', 11., 13.4, .02, 'Asfalt')
    ring('gazonrand', 9.9, 11., .012, 'Gazon')
    ring('esplanade', 0., 9.9, .024, 'Klinkers')
    for r0,r1 in ((2.6,2.75),(4.7,4.84),(7.1,7.24),(9.66,9.9)):
        ring('band', r0, r1, .03, 'Blauwe steen')
    b = city_parts()
    for i in range(24):
        a, w = tau*(i+.5)/24, .045
        c, s = cos(a), sin(a)
        b.face([(r*c-k*s,r*s+k*c,.0285) for r,k in ((2.7,-w),(9.7,-w),(9.7,w),(2.7,w))], 'Blauwe steen')
    b.draw('Ground cover • naden', 0, 0, 0)
    for s in (-1,1):
        def strip(name, u0, u1, v0, v1, z, finish):
            floor(name, *sorted((s*u0,s*u1)), v0, v1, z, finish)
        strip('promenade', 2.95, 4.6, 9.5, end, .028, 'Dolomiet')
        strip('boord', 2.86, 2.96, 11.6, end, .034, 'Blauwe steen')
        strip('boord', 4.58, 4.7, 11.6, end, .034, 'Blauwe steen')
        strip('berm', 4.7, 5.9, 11.8, end, .018, 'Gazon')
        strip('rijbaan', 5.9, 8.5, 11.9, end, .022, 'Asfalt')
        strip('berm', 8.5, 9.9, 13., end, .018, 'Gazon')
        strip('stoep', 9.9, 11.2, 9., end, .026, 'Klinkers')
        strip('kantlijn', 5.99, 6.04, 13.6, end, .028, 'Markering')
        strip('kantlijn', 8.36, 8.41, 13.6, end, .028, 'Markering')
    b = city_parts()
    for s in (-1,1):
        for i in range(62):
            v = 15.6+i*1.4
            b.block(s*7.2, -v-.3, .029, .05, .62, .002, 'Markering')
        # Zebra crossings where the walks meet the ring road.
        for i in range(8):
            b.block(s*(5.98+i*.33), -14.1, .029, .17, .95, .002, 'Markering')
        for k in range(1,5):
            for i in range(8):
                b.block(s*(5.98+i*.33), -(12.4+k*17.6), .029, .17, 1.15, .002, 'Markering')
    b.draw('Ground cover • belijning', 0, 0, 0, axis)
    b = city_parts()
    for i in range(46):
        a, w = tau*i/46, .055
        if abs(sin(a)+1.) > .09:
            b.face([(r*cos(a+t),r*sin(a+t),.026) for r,t in ((12.17,-w*.5),(12.22,-w*.5),(12.22,w*.5),(12.17,w*.5))], 'Markering')
    b.draw('Ground cover • ringlijn', 0, 0, 0)


def parterre():
    """Lawns with a chain of basins, as laid out for the exhibitions of 1935 and 1958."""
    r = Random(35)
    hedge, stone, spray, bloom = city_parts(), city_parts(), city_parts(), city_parts()
    floor('middenberm', -2.88, 2.88, 11.4, end, .014, 'Gazon')
    for k in range(5):
        v0 = 13.6+k*17.6
        v1 = v0+15.
        floor('dwarspad', -3., 3., v1+.1, v1+2.5, .025, 'Dolomiet')
        for u in (-2.62,2.62):
            hedge.block(u, -(v0+v1)/2, .08, .17, v1-v0, .16, box_green)
        for v in (v0,v1):
            for s in (-1,1):
                hedge.block(s*1.66, -v, .08, 1.75, .17, .16, box_green)
                hedge.vertical(s*2.62, -v, 0., .36, .17, box_green, .1, 8)
        # The basin, its blue stone rim and a row of fountains.
        c0, c1 = v0+2.1, v1-2.1
        floor('bassin', -.86, .86, c0, c1, .05, 'Fjord')
        for u in (-.93,.93):
            stone.block(u, -(c0+c1)/2, .05, .14, c1-c0+.28, .1, 'Blauwe steen')
        for v in (c0-.07,c1+.07):
            stone.block(0, -v, .05, 1.72, .14, .1, 'Blauwe steen')
        for i in range(6):
            v = c0+(i+.5)/6*(c1-c0)
            for u,h in ((0.,1.05),(-.5,.5),(.5,.5)):
                lathe(spray, u, -v, [(.05,.02),(.55*h,.028),(.86*h,.07*h+.02),(h,.02)], 'Schuim', 6)
                lathe(spray, u, -v, [(.052,.17*h+.05),(.075,.1*h)], 'Schuim', 8)
        for s in (-1,1):
            tones = r.sample(petals, 3)
            bloom.block(s*1.74, -(v0+v1)/2, .03, .74, v1-v0-2.4, .05, bed_green)
            for i in range(340):
                u, v = r.uniform(-.37,.37), r.uniform(v0+1.2,v1-1.2)
                size, z = r.uniform(.045,.085), r.uniform(.07,.13)
                a, tilt = r.uniform(0,tau), r.uniform(-.03,.03)
                tone = tones[min(2,int((u+.37)/.25))] if r.random() < .78 else bed_green
                bloom.face([(s*1.74+u+size*cos(a+q*pi/2), -v+size*sin(a+q*pi/2), z+tilt*(-1)**q) for q in range(4)], tone)
    hedge.draw('Clipped hedges • parterre', 0, 0, 0, axis)
    bloom.draw('Terrace flowers • parterre', 0, 0, 0, axis)
    stone.draw('Bassins • boord', 0, 0, 0, axis)
    smooth(spray.draw('Bassins • fonteinen', 0, 0, 0, axis))
    # A ring of flowers around the esplanade, open where people walk in.
    bloom, hedge = city_parts(), city_parts()
    for i in range(96):
        a = tau*i/96
        if min(abs((a-q+pi)%tau-pi) for q in (axis-pi/2,pi,0.,pi/2)) < .42:
            continue
        for r0,mat in ((10.02,box_green),(10.86,box_green)):
            hedge.block(r0*cos(a), r0*sin(a), .09, .12, .12, .18, mat)
        for _ in range(26):
            rho, t = r.uniform(10.15,10.75), a+r.uniform(-.034,.034)
            size, q = r.uniform(.045,.09), r.uniform(0,tau)
            tone = petals[(i//8)%len(petals)] if r.random() < .75 else bed_green
            bloom.face([(rho*cos(t)+size*cos(q+n*pi/2), rho*sin(t)+size*sin(q+n*pi/2), .09+r.uniform(-.02,.04)) for n in range(4)], tone)
    hedge.draw('Clipped hedges • ring', 0, 0, 0)
    bloom.draw('Terrace flowers • ring', 0, 0, 0)


def ticket_hall():
    """The boomerang roof beside the entrance."""
    b = city_parts()
    def bent(r0, r1, z0, z1, a0, a1, mat, n=14):
        rows = []
        for i in range(n+1):
            a = radians(a0+(a1-a0)*i/n)
            swell = sin(pi*i/n)
            rows.append([(q*cos(a),q*sin(a),z) for q,z in ((r0-.35*swell,z0),(r1+.25*swell,z0),(r1+.25*swell,z1),(r0-.35*swell,z1))])
        rings(b, rows, mat)
    bent(6.6, 7.5, .02, .52, 291., 331., 'Glaswand')
    bent(6.35, 7.95, .52, .62, 287., 336., 'Wit')
    for i in range(9):
        a = radians(289.+5.6*i)
        for q in (6.4,7.9):
            b.tube((q*cos(a),q*sin(a),0),(q*cos(a),q*sin(a),.54),.022,'Staal',n=6)
    b.draw('Atomium • kassa', 0, 0, 0)


def flag(x, d, h, colours, vertical=True, rot=0.):
    b = city_parts()
    b.vertical(0, 0, 0, h, .02, 'Wit', .013, 6)
    b.block(0, 0, .03, .13, .13, .06, 'Blauwe steen')
    b.block(0, 0, h+.02, .045, .045, .045, 'Goud')
    b.draw('Vlaggenmast', x, d, 0.)
    tricolour('Vlag', x+.02, d, h-.03, .74, colours, rot, vertical=vertical)


paving()
parterre()
ticket_hall()
union = [('1b1b1b','f7d23a','d22f38'), ('24489c',), ('2a50a8','f0c93c','c8333a'), ('27489c','f4f2ea','d8343f'),
         ('1b1b1b','c8333a','edbd3a'), ('1f8a50','f4f2ea','d23a42'), ('24489c',), ('c8333a','f4f2ea','3a78c2'),
         ('2f9a58','f4f2ea','ee8a3a'), ('c8333a','edbd3a','c8333a'), ('c8333a','f4f2ea','c8333a'), ('24489c',),
         ('1b1b1b','f7d23a','d22f38'), ('f4f2ea','c8333a')]
for i,tones in enumerate(union):
    a = axis+radians(216. + i*4.6 + (48. if i > 6 else 0.))
    flag(10.45*cos(a), 10.45*sin(a), 2.05, tones, i not in (4,7,9,10,13), .12)

allee, trunks = Grove('Avenue of plane trees', .4), city_parts()


def stem(x, d, z, h, girth=.02):
    trunks.tube((x,d,z-.05),(x,d,z+.42*h),girth*h,'Bark',girth*.62*h,7)
    for q in (.4,2.5,4.6):
        trunks.tube((x,d,z+.27*h),(x+.12*h*cos(q),d+.12*h*sin(q),z+.5*h),girth*.5*h,'Bark',girth*.25*h,5)


r = Random(58)
for s in (-1,1):
    for u in (5.28,9.2):
        for i in range(25):
            v = 15.4+i*3.55+(1.7 if u>9 else 0.)
            h = r.uniform(2.3,2.9)
            x,d = av(s*u, v)
            allee.plant('plataan', x, d, 0., h, r.uniform(.92,1.03), r.choice((0,0,2)))
            stem(x, d, 0., h)
allee.grow()
trunks.draw('Boulevard • stammen', 0, 0, 0)


def lantern(b, x, d, z, h, turn=0., arms=1, globe=False):
    """A street light of a few faces. The bulb glows, real lamps are set apart."""
    b = Placed(b, x, d, z, turn, h)
    b.vertical(0, 0, 0, .1, .036, 'Voeg', .024, 6)
    b.vertical(0, 0, .1, .9 if globe else 1., .014, 'Voeg', .01, 5)
    if globe:
        lathe(b, 0, 0, [(.86,.03),(.9,.075),(.95,.09),(1.,.075),(1.04,.02)], 'Straatlicht', 10)
        return
    for s in (-1,1)[:arms]:
        b.tube((0,0,.985), (s*.2,0,1.), .009, 'Voeg', n=4)
        b.block(s*.2, 0, 1.006, .14, .06, .018, 'Voeg')
        b.block(s*.2, 0, .99, .12, .05, .016, 'Straatlicht')


shine('Straatlicht', 'f3e2c0', .4, dict(dawn=2.5, evening=1.2, dusk=8., night=11.), light='ffc27c')
b = city_parts()
for s in (-1,1):
    for i in range(12):
        for u,v,h,arms in ((4.4,17.2+i*7.1,1.9,2),(10.05,20.4+i*7.1,1.7,1)):
            x,d = av(s*u, v)
            lantern(b, x, d, .02, h, axis+(pi if s>0 and arms==1 else 0.), arms)
            if arms == 2 and i < 9:
                lamp('Boulevardlicht', xyz(x,d,1.75), 46., .16, 'ffc684')
for i in range(12):
    lamp('Rijbaanlicht', xyz(*av(7.2 if i%3 else -7.2, 17.+5.6*i), 2.4), 40., .16, 'ffcf98')
for i in range(18):
    a = tau*(i+.5)/18
    lantern(b, 9.4*cos(a), 9.4*sin(a), .03, 1.05, globe=True)
    if i%3 == 1:
        lamp('Pleinlicht', xyz(9.2*cos(a),9.2*sin(a),1.1), 14., .12, 'ffc684')
b.draw('Boulevard • lantaarns', 0, 0, 0)

# --- Parks around the square -------------------------------------------------------------
group('04  •  Parks and pavilions')
paths = []
clothes = ('d8d2c4','8a3b3d','2f4a6b','c9973f','4f6b55','e9e2d3','5b4a62','b8604a','6f8fb0','f0c9c0')


def road(name, points, width, finish, lift=.05):
    path = curve(points)
    paths.append((path, width/2))
    return way(name, path, width, finish, lift)


road('Atomiumlaan', [(-13.2,-1.8),(-19.,-5.),(-28.,-8.5),(-40.,-7.),(-58.,-12.)], 1.9, 'Asfalt')
road('Voetballaan', [(13.2,1.6),(18.,5.6),(26.,6.4),(38.,1.),(58.,-2.)], 1.9, 'Asfalt')
road('Bouchoutlaan', [(-3.4,13.),(-5.5,19.),(-1.,26.),(6.,32.),(8.5,39.),(4.,46.),(3.6,49.)], 1.7, 'Asfalt')
road('wandelpad', [av(-11.2,15.), (-17.5,-18.6), (-25.,-19.), (-33.4,-23.), (-34.6,-31.), (-29.5,-36.4), (-21.5,-35.6), av(-11.2,37.)], .9, 'Dolomiet')
road('wandelpad', [(-29.5,-36.4), (-35.8,-41.), (-36.8,-50.), (-32.,-57.), av(-11.2,60.)], .9, 'Dolomiet')
road('wandelpad', [(-36.8,-50.), (-44.,-54.), (-56.,-52.)], .9, 'Dolomiet')
road('wandelpad', [av(11.2,13.4), (13.,-15.2), (22.,-15.7), (33.,-15.4), (56.,-19.)], .9, 'Dolomiet')
road('wandelpad', [av(11.2,30.), (9.4,-30.6), (15.,-31.8), (22.,-31.4), (27.2,-35.6), (27.4,-44.), (22.,-50.4), (11.6,-51.4), av(11.2,49.)], .9, 'Dolomiet')
road('wandelpad', [(27.2,-35.6), (36.,-33.), (56.,-37.)], .9, 'Dolomiet')
road('wandelpad', [(22.,-50.4), (24.,-60.), (35.,-68.), (56.,-72.)], .9, 'Dolomiet')
road('wandelpad', [av(11.2,71.), (8.,-69.), (17.,-62.), (24.,-60.)], .9, 'Dolomiet')
road('wandelpad', [(12.,20.),(18.,25.),(17.,33.),(8.5,39.)], .8, 'Dolomiet')


def bowl(z, r, h, steps=6):
    """Profile of a dome from its springing to its crown."""
    return [(z+h*sin(a), r*cos(a)+.02) for a in (pi/2*i/steps for i in range(steps+1))]


def lake(x, d, rx, rd, seed, jet=0.):
    """Water with an uneven shore of stones and reeds, willows, and sometimes a fountain."""
    z, r = ground(x,d), Random(seed)
    edge = [(1.+.07*sin(3*a+seed)+.05*sin(5*a)+.05*cos(2*a+.6*seed), a) for a in (tau*i/72 for i in range(72))]
    mesh('Ground cover • vijver', [xyz(x+rx*q*cos(a),d+rd*q*sin(a),z+.05) for q,a in edge], [tuple(range(72))], 'Fjord')
    b, reed = city_parts(), city_parts()
    for q,a in edge:
        for _ in range(2):
            t, s = a+r.uniform(-.04,.04), r.uniform(.1,.3)
            b.block(x+rx*(q+.015)*cos(t), d+rd*(q+.015)*sin(t), z+.04, s, s*.8, r.uniform(.08,.18), r.choice(('Blauwe steen','Beton')))
        if sin(3*a+seed*2.) > .3:
            for _ in range(5):
                t, h = a+r.uniform(-.05,.05), r.uniform(.25,.5)
                u, v = x+rx*(q-.03)*cos(t), d+rd*(q-.03)*sin(t)
                reed.vertical(u, v, z, z+h, .035, r.choice(('Loof 759152','Loof 96ad64','Loof 4c6c33')), .008, 3)
    b.draw('Vijver • oever', 0, 0, 0)
    reed.draw('Quayside planting • riet', 0, 0, 0)
    if jet:
        b = city_parts()
        lathe(b, x, d, [(z+.05,.05),(z+.58*jet,.07),(z+.88*jet,.17),(z+jet,.05)], 'Schuim', 7)
        lathe(b, x, d, [(z+.055,.62),(z+.1,.3)], 'Schuim', 10)
        smooth(b.draw('Vijver • straal', 0, 0, 0))
    n = ceil(max(rx,rd)/min(rx,rd)*2.)
    reserved.extend((x+(rx-min(rx,rd))*(2*i/n-1.), d+(rd-min(rx,rd))*(2*i/n-1.), min(rx,rd)*1.1+.2) for i in range(n+1))


def boating(x, d):
    """A tea house on an islet, its footbridge and a few rowing boats."""
    z, r, b = ground(x,d), Random(9), city_parts()
    u, v = x-4.9, d+.9
    lathe(b, u, v, [(z-.1,1.7),(z+.12,1.6),(z+.2,1.2)], 'Gras Laken', 18)
    lathe(b, u, v, [(z+.2,.86),(z+.28,.86),(z+.28,.02)], 'Beton', 8)
    for i in range(8):
        a = tau*(i+.5)/8
        b.vertical(u+.74*cos(a), v+.74*sin(a), z+.28, z+.95, .03, 'Wit', n=5)
    lathe(b, u, v, [(z+.93,1.02),(z+.98,1.),(z+1.25,.4),(z+1.5,.02)], 'Koper', 8, pi/8)
    for i in range(10):
        p, q = [(u-1.3-2.7*t, v+.9+1.9*t, z+.16+.34*sin(pi*t)) for t in (i/10,(i+1)/10)]
        rings(b, [[(e+.16*k,c+.23*k,w+h) for k,h in ((-1,-.05),(1,-.05),(1,0),(-1,0))] for e,c,w in (p,q)], 'Beton')
        for k in (-1,1):
            b.tube((p[0]+.16*k,p[1]+.23*k,p[2]+.2), (q[0]+.16*k,q[1]+.23*k,q[2]+.2), .012, 'Wit', n=4)
    for u,v in ((-1.2,-2.),(2.2,2.6),(1.,-3.8),(4.6,-1.6),(5.8,1.6),(-3.4,-3.6),(-7.2,-1.2)):
        boat = Placed(b, x+u, d+v, z+.06, r.uniform(0,tau), .8)
        rings(boat, [[(k*.5*a,k*.17*c,h) for a,c in ((-1,-.7),(.5,-1),(1.1,0),(.5,1),(-1,.7))] for k,h in ((.8,0),(1.,.13))],
              r.choice(('Bloem d8414f','Wit','Bloem f2c33f')))
        picnics.append((x+u, d+v, z+.1, 2))
    b.draw('Vijver • theehuis', 0, 0, 0)
    reserved.append((x-8.9, d+4., .9))


def theatre(x, d):
    """The round American pavilion of Expo 58, now a television studio."""
    z = ground(x,d)
    b = city_parts()
    lathe(b, 0, 0, [(-.4,4.7),(.1,4.7)], 'Beton', 48)
    lathe(b, 0, 0, [(.08,3.6),(1.95,3.6)], 'Glaswand', 48)
    lathe(b, 0, 0, [(1.9,4.35),(1.98,4.6),(2.2,4.6),(2.3,4.4),(2.36,2.9),(2.66,2.75),(2.72,2.2),(2.72,.02)], 'Wit', 48)
    lathe(b, 0, 0, [(2.38,2.93),(2.62,2.84)], 'Glaswand', 48)
    for i in range(36):
        a = tau*i/36
        b.tube((2.8*cos(a),2.8*sin(a),2.4),(4.42*cos(a),4.42*sin(a),2.33),.035,'Staal',n=4)
        b.tube((.3*cos(a),.3*sin(a),2.75),(2.2*cos(a),2.2*sin(a),2.73),.025,'Staal',n=4)
        b.tube((4.2*cos(a),4.2*sin(a),.1),(4.2*cos(a),4.2*sin(a),1.95),.05,'Wit',n=6)
    smooth(b.draw('Amerikaans Theater', x, d, z))
    reserved.append((x, d, 5.4))


def planetarium(x, d):
    z = ground(x,d)
    b = city_parts()
    lathe(b, 0, 0, [(-.5,2.1),(.62,2.1),(.7,2.2),(.78,2.2),(.8,1.7)], 'Baksteen licht', 40)
    lathe(b, 0, 0, [(.75+1.62*sin(a),1.66*cos(a)+.003) for a in (pi/2*i/9 for i in range(10))], 'Wit', 40)
    b.block(0, -2.3, .25, 1.5, 1., .7, 'Glaswand')
    b.block(0, -2.4, .64, 1.8, 1.3, .08, 'Wit')
    smooth(b.draw('Planetarium', x, d, z))
    reserved.append((x, d, 2.9))


def stadium(x, d, rx, rd):
    z, b, k = ground(x,d), city_parts(), rd/rx
    def bowl_(rows, finish, caps=False):
        lathe(b, 0, 0, [(h,rx*q) for h,q in rows], finish, 72, stretch=k, caps=caps)
    bowl_([(-.8,.98),(1.6,.99)], 'Travertijn')
    bowl_([(1.6,.985),(2.1,.99)], pane)
    bowl_([(2.1,1.),(2.6,1.02)], 'Wit')
    bowl_([(2.62,1.05),(2.95,1.),(3.12,.74),(3.,.74)], 'Wit')
    for i in range(9):
        h, q = 2.4-.26*i, .95-.04*i
        bowl_([(h,q),(h,q-.034),(h-.24,q-.04)], ('Gevel cfc9c0','Gevel b87a5a','Gevel cdb187')[i%3])
    bowl_([(.05,.6),(.06,.5)], 'Pannen ab5f40')
    bowl_([(.05,.5),(.055,.01)], 'Gazon')
    for i in range(72):
        a = tau*(i+.5)/72
        b.vertical(rx*cos(a), rd*sin(a), -.8, 2.1, .09, 'Wit', n=4)
        if i%3 == 0:
            p = rx*1.07*cos(a), rd*1.07*sin(a)
            b.tube((*p,-.6), (*p,3.9), .055, 'Wit', n=6)
            b.tube((*p,3.85), (rx*.8*cos(a),rd*.8*sin(a),3.1), .025, 'Staal', n=4)
    b.draw('Koning Boudewijnstadion', x, d, z)
    for i in range(4):
        a = tau*(i+.5)/4
        lamp('Stadionlicht', xyz(x+rx*.6*cos(a),d+rd*.6*sin(a),z+2.6), 120., .5, 'eaf2ff')
    reserved.append((x, d, rx*1.1))


def mini_europe(x0, d0):
    """The model park beside the Atomium, a miniature inside this one."""
    r = Random(27)
    z = ground(x0,d0)
    stone, red, grey, dark, roof = 'Beton', 'Baksteen licht', 'Blauwe steen', 'Voeg', 'Pannen b8744f'

    def spire(b, x, y, w, h, mat, cap):
        b.block(x, y, h*.36, w, w, h*.72, mat)
        lathe(b, x, y, [(h*.72,w*.74),(h,.004)], cap, 4, pi/4)

    def big_ben(b):
        spire(b, 0, 0, .2, 1.5, 'Travertijn', dark)
        b.block(1., .1, .22, 1.7, .4, .44, 'Travertijn')
        for i in range(8): spire(b, .24+i*.22, -.1, .055, .62, 'Travertijn', dark)

    def campanile(b):
        spire(b, 0, 0, .22, 1.35, red, 'Koper')
        b.block(.9, .1, .2, 1.3, .8, .4, 'Wit')
        for i in range(8): b.vertical(.32+i*.16, -.33, 0, .3, .025, stone, n=5)

    def eiffel(b):
        for s in (-1,1):
            for t in (-1,1):
                b.tube((s*.42,t*.42,0),(s*.16,t*.16,.85),.05,'Pannen 7c4434',.03,4)
                b.tube((s*.16,t*.16,.85),(0,0,2.5),.035,'Pannen 7c4434',.008,4)
        for q,w in ((.42,.62),(.87,.36)): b.block(0, 0, q, w, w, .05, 'Pannen 7c4434')

    def gate(b):
        for i in range(6): b.vertical(-.5+i*.2, -.2, 0, .5, .035, stone, n=6)
        b.block(0, 0, .56, 1.25, .5, .14, stone)
        b.block(0, .1, .72, .4, .3, .2, 'Koper')

    def arc(b):
        b.block(0, 0, .42, .95, .4, .34, 'Travertijn')
        for s in (-1,1): b.block(s*.35, 0, .13, .25, .4, .26, 'Travertijn')

    def parthenon(b):
        b.block(0, 0, .05, 1.6, 1., .1, stone)
        frieze(b, 0, 0, [(.38,1.4,.8),(.46,1.4,.8),(.64,1.38,.02)], stone)
        for i in range(8):
            for t in (-1,1): b.vertical(-.6+i*.17, t*.34, .1, .39, .035, stone, n=6)

    def basilica_(b):
        lathe(b, 0, 0, [(0,.36),(.5,.34)], 'Travertijn', 20)
        lathe(b, 0, 0, bowl(.5,.32,.32), 'Koper', 20)
        b.block(0, -.6, .2, 1., .7, .4, 'Travertijn')

    def mill(b):
        lathe(b, 0, 0, [(0,.24),(.62,.16)], 'Wit', 8)
        lathe(b, 0, 0, [(.62,.19),(.8,.02)], roof, 8)
        for q in (.4,.4+pi/2): b.tube((-.5*cos(q),-.24,.64-.5*sin(q)),(.5*cos(q),-.24,.64+.5*sin(q)),.02,dark,n=4)

    def gables(b):
        for i in range(6):
            h = r.uniform(.4,.62)
            b.block(i*.24, 0, h/2, .23, .4, h, r.choice((red,'Wit','Travertijn','Baksteen licht')))
            polygon(b, [(i*.24-.115,h),(i*.24+.115,h),(i*.24,h+.17)], -.2, .4, r.choice((roof,grey)))

    def bridge_(b):
        for s in (-1,1): b.block(s*.7, 0, .7, .12, .3, 1.4, 'Pannen ab5f40')
        b.block(0, 0, .42, 4., .3, .05, 'Pannen ab5f40')
        for s in (-1,1):
            for t in (-1,1):
                b.tube((s*.7,t*.14,1.38),(s*2.,t*.14,.45),.014,'Pannen ab5f40',n=4)
                b.tube((s*.7,t*.14,1.38),(0,t*.14,.5),.014,'Pannen ab5f40',n=4)
    for build,u,v,k,turn_ in ((big_ben,-5.4,2.3,1.5,.1),(campanile,1.8,2.7,1.4,-.1),(eiffel,5.7,-1.2,1.35,.4),(gate,-1.4,.2,1.4,.1),
                              (arc,-5.3,-3.6,1.5,-.2),(parthenon,1.6,-5.,1.3,.15),(basilica_,5.4,-5.8,1.4,0.),(mill,4.6,1.9,1.4,0.),
                              (mill,-2.2,-5.9,1.3,0.),(gables,-6.4,-.8,1.4,.1),(gables,2.,-1.5,1.4,-.15),(bridge_,-1.8,-3.5,.9,.2)):
        b = city_parts()
        build(b)
        b.draw('Mini-Europa', x0+u, d0+v, z+.05, turn_).scale = (k,k,k)
    hedge = city_parts()
    for u,v,w,l in ((0,-8.1,16.2,.26),(0,4.5,16.2,.26),(-8.,-1.8,.26,12.6),(8.,-1.8,.26,12.6)):
        hedge.block(x0+u, d0+v, .18, w, l, .4, box_green)
    for _ in range(46):
        u, v, q = r.uniform(-7.4,7.4), r.uniform(-7.6,4.), r.uniform(.12,.3)
        hedge.vertical(x0+u, d0+v, 0, q*1.5, q*.6, r.choice((box_green,bed_green)), q*.3, 6)
    hedge.draw('Clipped hedges • Mini-Europa', 0, 0, z)
    mesh('Ground cover • Mini-Europa', [xyz(x0+u,d0+v,z+.03) for u,v in ((-7.9,-8.),(7.9,-8.),(7.9,4.4),(-7.9,4.4))], [(0,1,2,3)], 'Dolomiet')
    for u,v,w,l in ((-4.6,1.8,5.4,3.),(2.,2.6,4.,2.4),(5.7,-1.2,2.8,3.),(-1.4,-.2,2.8,2.),(-5.,-3.8,3.6,3.),(1.6,-5.,3.6,2.4),(5.4,-5.8,2.6,3.2),(-2.2,-6.,2.4,2.2)):
        mesh('Ground cover • Mini-Europa gras', [xyz(x0+u+a*w/2,d0+v+c*l/2,z+.045) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))], [(0,1,2,3)], 'Gazon')
    mesh('Ground cover • Mini-Europa water', [xyz(x0+u,d0+v,z+.05) for u,v in ((-7.8,-4.4),(3.6,-3.4),(7.8,-3.6),(7.8,-3.),(3.6,-2.7),(-7.8,-3.6))], [(0,1,2,3,4,5)], 'Fjord')
    reserved.append((x0, d0-1.8, 9.2))


def football(x0, d0, turn_):
    """One of the training pitches of the Heysel."""
    z, w, l = ground(x0,d0)+.04, 15.2, 9.8
    c, s = cos(turn_), sin(turn_)
    def at(u, v):
        return x0+u*c-v*s, d0+u*s+v*c
    b = city_parts()
    for i in range(12):
        u = -w/2-.6+(w+1.2)*i/12
        b.face([(*at(a,v),z) for a,v in ((u,-l/2-.6),(u+(w+1.2)/12,-l/2-.6),(u+(w+1.2)/12,l/2+.6),(u,l/2+.6))],
               'Gazon' if i%2 else 'Weide licht')
    def line(u0, v0, u1, v1, t=.06):
        q = hypot(u1-u0,v1-v0)
        a, e = -(v1-v0)/q*t/2, (u1-u0)/q*t/2
        b.face([(*at(u,v),z+.012) for u,v in ((u0-a,v0-e),(u1-a,v1-e),(u1+a,v1+e),(u0+a,v0+e))], 'Markering')
    for q in (-1,1):
        line(-w/2, q*l/2, w/2, q*l/2)
        line(q*w/2, -l/2, q*w/2, l/2)
        line(q*(w/2-2.4), -2.9, q*(w/2-2.4), 2.9)
        line(q*(w/2-.8), -1.3, q*(w/2-.8), 1.3)
        for t in (-1,1):
            line(q*(w/2-2.4), t*2.9, q*w/2, t*2.9)
            line(q*(w/2-.8), t*1.3, q*w/2, t*1.3)
    line(0, -l/2, 0, l/2)
    for i in range(24):
        line(1.33*cos(tau*i/24), 1.33*sin(tau*i/24), 1.33*cos(tau*(i+1)/24), 1.33*sin(tau*(i+1)/24))
    b.draw('Ground cover • voetbalveld', 0, 0, 0)
    b, r = city_parts(), Random(11)
    for q in (-1,1):
        x,d = at(q*w/2, 0)
        goal = Placed(b, x, d, z, turn_)
        for t in (-1,1): goal.vertical(0, t*.6, 0, .4, .025, 'Wit', n=5)
        goal.tube((0,-.6,.4), (0,.6,.4), .025, 'Wit', n=5)
        for t in (-1,1):
            x,d = at(q*(w/2+.2), t*(l/2+1.))
            mast = Placed(b, x, d, z-.2, atan2(d0-d,x0-x))
            mast.vertical(0, 0, 0, 3.6, .05, 'Staal', .03, 6)
            mast.block(.03, 0, 3.7, .05, .62, .22, 'Voeg')
            mast.block(.065, 0, 3.7, .03, .5, .14, 'Straatlicht')
    b.draw('Voetbalveld • doelen', 0, 0, 0)
    for i in range(22):
        x,d = at(r.uniform(-6.6,6.6), r.uniform(-4.2,4.2))
        picnics.append((x, d, z, 1))
    lamp('Veldlicht', xyz(x0,d0,z+4.4), 170., .6, 'f2f3ff').visible_glossy = False
    reserved.extend((x0+q, d0+q*sin(turn_), 6.2) for q in (-4.4,0.,4.4))


def open_air_theatre(x0, d0):
    """The Theatre de Verdure of 1935, tiers of grass and stone around a small stage."""
    z, b, r = ground(x0,d0), city_parts(), Random(35)
    for i in range(9):
        q, h, arc = 2.3+.42*i, .1+.11*i, []
        for mat,r0,r1,z0,z1 in (('Beton',q,q+.15,z-.3,z+h+.05),(box_green if i==8 else 'Gazon',q+.15,q+.43,z-.3,z+h+(.26 if i==8 else .02))):
            rings(b, [[(x0+k*cos(a),d0+k*sin(a),e) for k,e in ((r0,z0),(r1,z0),(r1,z1),(r0,z1))]
                      for a in (radians(-14.+208.*j/26) for j in range(27))], mat)
        for _ in range(5+i):
            a = radians(r.uniform(-8.,188.))
            picnics.append((x0+(q+.1)*cos(a), d0+(q+.1)*sin(a), z+h-.06, 1))
    lathe(b, x0, d0, [(z-.2,1.7),(z+.16,1.7),(z+.16,.02)], 'Klinkers', 28)
    b.block(x0, d0-1.9, z+.1, 3.6, .2, .5, box_green)
    b.draw('Openluchttheater', 0, 0, 0)
    reserved.append((x0, d0+1., 6.6))


picnics = []
football(23.6, -22.6, radians(3.))
open_air_theatre(-26., -47.6)
lake(-25.4, -27.5, 6., 4.4, 1, 2.6)
lake(15.4, -41., 9.4, 6.6, 4)
boating(15.4, -41.)
theatre(-22.5, 3.2)
planetarium(8., 17.5)
stadium(45., 18., 17., 12.)
mini_europe(22.6, -5.2)


def patch(name, x, d, rx, rd, finish, turn_=0.):
    """A meadow or a bed with a soft outline, laid over the slope."""
    vs = [(x,d)]
    for q in (.35,.7,1.):
        for i in range(24):
            a = tau*i/24
            k = q*(1.+.1*sin(2*a+x)+.08*sin(3*a+d)+.05*sin(5*a+x*d))
            u, v = rx*k*cos(a), rd*k*sin(a)
            vs.append((x+u*cos(turn_)-v*sin(turn_), d+u*sin(turn_)+v*cos(turn_)))
    fs = [(0,1+i,1+(i+1)%24) for i in range(24)]
    fs += [(1+24*k+i,25+24*k+i,25+24*k+(i+1)%24,1+24*k+(i+1)%24) for k in (0,1) for i in range(24)]
    mesh('Ground cover • '+name, [xyz(a,c,turf(a,c)+.008) for a,c in vs], fs, finish)


# --- Woods -------------------------------------------------------------------------------
def off_axis(x, d):
    """Clear of the boulevard, the square and every path."""
    u, v = x*cos(axis)+d*sin(axis), x*sin(axis)-d*cos(axis)
    if hypot(x,d) < 14.4 or v > 0. and abs(u) < 12.1:
        return False
    return all(along(path,x,d)[0] > half+.45 for path,half in paths)


for x,d,rx,rd,finish,turn_ in (
        (-40.,-30.,4.4,4.,'Weide donker',-.3), (-31.,10.,7.,2.8,'Weide licht',.1), (-33.,-62.,6.,4.4,'Weide licht',.4), (-17.,8.,3.4,3.,'Weide donker',0.),
        (-26.,-13.,4.,2.4,'Weide licht',.1), (36.,-40.,5.,3.8,'Weide licht',.1), (12.,-24.,3.2,4.,'Weide licht',.3), (7.2,-57.5,2.6,4.,'Weide licht',.2),
        (16.,-56.,5.,3.,'Weide donker',.1), (19.5,10.8,5.4,2.4,'Weide licht',.1), (10.5,27.,3.,2.6,'Weide licht',.2),
        (-1.,24.,3.6,2.4,'Weide licht',.1), (-6.,38.5,4.6,2.4,'Weide donker',.3), (4.,44.,6.,2.2,'Weide licht',.4), (-22.,20.5,3.4,1.8,'Weide licht',0.)):
    patch('weide', x, d, rx, rd, finish, turn_)

planted = {}


def roomy(x, d, gap):
    cell = int(x//1.6), int(d//1.6)
    for i in (-1,0,1):
        for j in (-1,0,1):
            if any(hypot(x-a,d-c) < gap for a,c in planted.get((cell[0]+i,cell[1]+j),())):
                return False
    planted.setdefault(cell, []).append((x,d))
    return True


def wood(grove, seed, x0, d0, rx, rd, count, lo=1.8, hi=2.9, gap=1.25):
    """A clump of trees, tallest in the middle, with loose edges."""
    r = Random(seed)
    for _ in range(count*4):
        a, q = r.uniform(0,tau), sqrt(r.random())
        x, d = x0+rx*q*cos(a), d0+rd*q*sin(a)
        if count <= 0:
            break
        if not free(x,d,.7) or not off_axis(x,d) or not roomy(x,d,gap):
            continue
        h = (lo+(hi-lo)*(1.-q*q))*r.uniform(.84,1.16)
        grove.plant('eik' if d < -14. else 'bos', x, d, ground(x,d)-.04, h, r.uniform(.9,1.12),
                    r.choices((0,1,2,3), (40,40,20,6))[0])
        count -= 1
        # Shrubs tie the edge of a wood to the lawn.
        if r.random() < .3+.5*q:
            a, e = r.uniform(0,tau), r.uniform(.7,1.2)
            x, d = x+e*cos(a), d+e*sin(a)
            if free(x,d,.4) and off_axis(x,d):
                grove.plant('stip', x, d, ground(x,d)-.03, r.uniform(.45,.95), r.uniform(.9,1.3), r.choice((0,1,2)))


b = city_parts()
for n,(path,half) in enumerate(paths[3:]):
    for i,(x,d,u,v) in enumerate(trace(path, .5)[7::17]):
        p, q = x+(half+.3)*u, d+(half+.3)*v
        if abs(p) < 38. and hypot(p,q) > 14.4 and abs(p*cos(axis)+q*sin(axis)) > 11.6 and roomy(p,q,1.1):
            lantern(b, p, q, ground(p,q), 1.25, globe=True)
            if (i+n)%2 == 0 and abs(p) < 34. and q > -66.:
                lamp('Parklicht', xyz(p,q,ground(p,q)+1.35), 130., .13, 'ffc98c').visible_glossy = False
b.draw('Park • lantaarns', 0, 0, 0)

trunks = city_parts()
lanes = Grove('Lime trees • lanen', .34)
for index,gap,h0 in ((0,2.7,2.),(1,2.7,2.),(2,2.3,1.7)):
    path, half = paths[index]
    for x,d,u,v in trace(path, .1)[8::round(gap/.1)]:
        for side in (-1,1):
            p, q = x+side*(half+.62)*u, d+side*(half+.62)*v
            if free(p,q,.2) and off_axis(p,q) and roomy(p,q,1.2) and abs(p) < 52. and d < 43.:
                h = h0*lanes.rng.uniform(.88,1.12)
                lanes.plant('linde', p, q, ground(p,q), h, 1.1, lanes.rng.choice((0,0,2)))
                stem(p, q, ground(p,q), h, .02)
lanes.grow()
near = Grove('Forest canopy • Osseghem', .34)
for i,(x,d,rx,rd,n) in enumerate((
        (-35.,-78.,5.,16.,34), (-28.,-77.,3.4,14.,30), (-29.,-90.,6.,6.,16), (-40.,-40.,5.,7.,15), (-20.6,-45.,1.6,5.,8), (-29.5,-61.,5.,3.,13),
        (-41.,-20.,7.,7.,28), (-31.,-12.6,6.,2.4,13), (-17.6,-11.,2.,2.4,5), (-34.,1.,6.,6.,20), (-19.4,-26.5,1.2,3.6,5), (-18.8,-39.5,1.6,2.4,4),
        (33.,-81.,6.,12.,36), (20.5,-83.,7.,13.,50), (7.4,-83.,4.6,9.,17), (13.,-69.,3.4,4.,9), (32.,-58.,6.,5.,20), (31.,-46.,3.,5.,11),
        (8.4,-60.,2.4,3.4,6), (40.,-27.,7.,4.,16), (33.,-29.,3.4,2.,6), (12.6,-20.5,2.,3.,6), (17.4,-29.2,3.4,.9,5), (38.,-8.,5.4,6.,16), (33.,-1.5,2.4,2.4,5),
        (6.4,-37.,.9,3.,4))):
    wood(near, 100+i, x, d, rx, rd, n)
for x,d in ((7.3,-35.7),(12.2,-33.3),(20.3,-33.6),(25.7,-38.2),(-31.2,-23.6),(-28.2,-21.7),(-20.2,-22.6)):
    if off_axis(x,d) and roomy(x,d,1.5):
        near.plant('wilg', x, d, ground(x,d)-.05, near.rng.uniform(2.1,2.7), 1.05, 4)
for x0,d0,dx,dd,n in ((-37.5,12.6,1.25,-.35,9),(18.6,20.6,1.2,.35,8),(30.,-24.6,1.3,.5,9)):
    for i in range(n):
        x, d = x0+i*dx, d0+i*dd
        if free(x,d,.3) and off_axis(x,d) and roomy(x,d,1.):
            near.plant('populier', x, d, ground(x,d)-.05, near.rng.uniform(3.2,3.9), 1., near.rng.choice((0,1)))
near.grow()


def picnic():
    """Blankets on the lawns, each with a few people around it."""
    r, b, found = Random(26), city_parts(), []
    for x,d in ((4.4,-61.4),(8.8,-54.3),(12.8,-57.2),(3.,-66.),(10.4,-65.),(17.8,-54.),(26.8,-53.6),(30.6,-39.6),(14.4,-26.4),(9.8,-27.6),(5.6,-55.4),
                (15.4,-61.),(-18.6,-31.2),(-31.6,-39.8),(-21.8,-15.2),(-26.4,-39.4),(-17.6,-6.6),(29.4,-19.),(-29.4,-5.6),(19.2,-59.2),(6.8,-69.6)):
        if not free(x,d,.3) or not off_axis(x,d) or not roomy(x,d,.9):
            continue
        z, a = ground(x,d), r.uniform(0,tau)
        Placed(b, x, d, z, a).block(0, 0, .05, .85, .62, .03, r.choice(('c8433a','3f6ea5','e0b04a','e9e2d3','4f8b6b')))
        for _ in range(r.choice((2,3,4))):
            t = r.uniform(0,tau)
            found.append((x+.42*cos(t), d+.36*sin(t), z+.06, 1))
    b.draw('Picknickkleden', 0, 0, 0)
    return found


seated = picnic()

# --- Laeken ------------------------------------------------------------------------------
group('05  •  Laeken')
town('Serreglas', '9fc3bd', .12, .25, flood=.95, light='ffd592')
town('Wit ijzer', 'eef1ec', .5)
town('Lak', 'c2452f', .4, flood=.35, light='ff9a5c')


def stand(b, name, x, d, s, rot=0., lift=0.):
    """Draw a monument that was laid out in real metres."""
    ob = b.draw(name, x, d, ground(x,d)+lift, rot)
    ob.scale = (s,s,s)
    return ob


def ribs(b, x, y, profile, r, count, finish):
    """Bent glazing bars along the meridians of a dome."""
    for i in range(count):
        a = tau*i/count
        points = [(x+q*cos(a),y+q*sin(a),z) for z,q in profile]
        for p,q in zip(points,points[1:]):
            b.tube(p, q, r, finish, n=4)


def greenhouses(x, d, s):
    """The Winter Garden with its iron crown, the Congo house and the Iron Church."""
    b, glass, iron = city_parts(), 'Serreglas', 'Wit ijzer'
    lathe(b, 0, 0, [(-6,29.4),(1.4,29.4)], 'Witsteen', 48)
    for rows in ([(1.4,28.8),(5.6,28.5),(9.8,22.2)], [(9.8,21.2),(14.8,21.)], bowl(14.8,21.,12.2,9)):
        lathe(b, 0, 0, rows, glass, 48)
    ribs(b, 0, 0, [(1.4,29.1),(5.7,28.9),(10.,22.4),(14.8,21.3)]+[(z+.2,q+.25) for z,q in bowl(14.8,21.,12.2,9)[1:-1]], .3, 24, iron)
    for z,q,w in ((5.6,28.8,.6),(10.,22.2,.9),(14.9,21.4,.9),(21.,18.4,.4)):
        lathe(b, 0, 0, [(z-w/2,q),(z+w/2,q)], iron, 48, caps=False)
    lathe(b, 0, 0, [(26.4,4.6),(29.4,4.6),(30.4,3.4),(32.2,1.4),(33.,.9),(36.5,.1)], iron, 16)

    def vault(x0, x1, y, w, z0, z1, bars):
        arc = [(w/2*cos(a),z0+(z1-z0)*sin(a)) for a in (pi*i/8 for i in range(9))]
        rows = [[(u,y+v,z) for v,z in [(w/2,-6.)]+arc+[(-w/2,-6.)]] for u in (x0,x1)]
        n = len(rows[0])
        b.add(rows[0]+rows[1], [(i,i+n,i+n+1,i+1) for i in range(n-1)]+[tuple(range(n)),tuple(reversed(range(n,2*n)))], glass)
        for i in range(bars+1):
            u = x0+(x1-x0)*i/bars
            for (p,z),(q,h) in zip(arc,arc[1:]):
                b.tube((u,y+p*1.01,z+.05),(u,y+q*1.01,h+.05),.22,iron,n=4)
    vault(-54., -28., 2., 12., 4., 8.5, 7)
    vault(-104., -74., 2., 11., 4., 8., 8)
    vault(26., 58., 6., 10., 3.5, 7., 9)
    # Congo house, square with one dome and four small lanterns.
    b.block(-64., 2., 1., 25., 25., 14., glass)
    for u in range(-3,4):
        b.block(-64.+u*4., -10.6, 1., .3, .3, 14., iron)
    frieze(b, -64., 2., [(8.,25.6,25.6),(8.8,25.6,25.6),(13.,14.,14.)], glass)
    lathe(b, -64., 2., [(12.6,7.6)]+bowl(15.4,7.4,6.), glass, 20)
    ribs(b, -64., 2., [(12.6,7.8)]+[(z+.1,q+.2) for z,q in bowl(15.4,7.4,6.)], .24, 10, iron)
    b.vertical(-64., 2., 21., 25., .7, iron, .1, 6)
    for u in (-74.,-54.):
        for v in (-8.,12.):
            lathe(b, u, v, [(8.,3.),(11.,2.8),(13.4,1.7),(14.6,.1)], glass, 10)
    lathe(b, -116., 2., [(-6,15.),(6.,15.),(9.,10.)]+bowl(12.,9.6,8.), glass, 24)
    ribs(b, -116., 2., [(0,15.3),(6.1,15.3),(9.2,10.2)]+[(z+.1,q+.2) for z,q in bowl(12.,9.6,8.)], .26, 12, iron)
    b.vertical(-116., 2., 20., 26., .8, iron, .1, 6)
    rot = radians(9.)
    stand(b, 'Koninklijke Serres', x, d, s, rot)
    for u in (0.,-64.,-116.):
        lamp('Serre', xyz(x+u*s*cos(rot), d+u*s*sin(rot)-4.4*(u==0.), ground(x,d)+.6), 18. if u == 0. else 7., .5, 'ffcf8a')


def gothic_spire(b, x, y, w, h0, h1, h2, body, cap, sides=8):
    """Square tower to h0, octagon to h1, spire to h2, with four pinnacles."""
    b.block(x, y, h0/2-2., w, w, h0+4., body)
    for s in (-1,1):
        for t in (-1,1):
            b.block(x+s*w*.48, y+t*w*.48, h0/2, w*.2, w*.2, h0*1.02, body)
            lathe(b, x+s*w*.48, y+t*w*.48, [(h0,w*.13),(h0+w*.9,.05)], cap, 4, pi/4)
    lathe(b, x, y, [(h0,w*.44),(h1,w*.4)], body, sides, pi/8)
    lathe(b, x, y, [(h1,w*.42),(h2,.08)], cap, sides, pi/8)
    for k in range(4):
        a = k*pi/2
        u, v = x+cos(a)*w*.505, y+sin(a)*w*.505
        for q in (.45,.75):
            b.block(u, v, h0*q, w*(.2 if k%2 else .03), w*(.03 if k%2 else .2), h0*.2, pane)
        b.block(x+cos(a+pi/4)*w*.41, y+sin(a+pi/4)*w*.41, (h0+h1)/2, w*.12, w*.12, (h1-h0)*.6, pane)


def laeken_church(x, d, s):
    b, stone = city_parts(), 'Witsteen'
    b.block(0, 30, 8, 20, 66, 24, stone)
    frieze(b, 0, 30, [(20,20.6,67),(33,.4,66)], slates[0])
    for t in (-1,1):
        b.block(t*13., 32., 3., 9., 56., 14., stone)
        frieze(b, t*13., 32., [(10.,9.4,57.),(15.,.3,56.)], slates[0])
        for i in range(6):
            b.block(t*17.8, 9.+i*9., 6., 1.2, 1.6, 15., stone)
            b.block(t*17.55, 13.5+i*9., 5., .3, 3.4, 7., pane)
        gothic_spire(b, t*14., -3., 7., 30., 36., 54., stone, stone)
    gothic_spire(b, 0, -4., 11., 48., 66., 99., stone, stone)
    b.vertical(0, -4., 99., 103., .3, 'Goud', .1, 5)
    stand(b, 'Onze-Lieve-Vrouw van Laken', x, d, s, radians(24.))


def royal_castle(x, d, s):
    b, stone = city_parts(), 'Witsteen'
    for u,w,h,y in ((0.,96.,15.,0.),(-46.,18.,18.,-2.),(46.,18.,18.,-2.),(0.,30.,19.,-3.)):
        b.block(u, 10., h/2-2., w, 20.-2*y, h+4., stone)
        frieze(b, u, 10., [(h,w+1.,21.-2*y),(h+3.4,w-8.,8.)], slates[1])
        n = round(w/4.6)
        for i in range(n):
            for q in (.3,.72):
                b.block(u-w/2+(i+.5)*w/n, y-.05, h*q, 1.7, .3, h*.24, pane)
    for i in range(6):
        b.vertical(-10.+i*4., -5.4, 0, 16., .9, stone, n=8)
    b.block(0, -5., 17., 25., 3.6, 2., stone)
    lathe(b, 0, 9., [(19.,9.),(24.,8.8)], stone, 24)
    lathe(b, 0, 9., bowl(24.,8.9,7.), 'Koper', 24)
    b.vertical(0, 9., 31., 41., .25, 'Wit ijzer', .15, 5)
    stand(b, 'Kasteel van Laken', x, d, s, radians(-10.))


def japanese_tower(x, d, s):
    b, z, w = city_parts(), 0., 15.
    b.block(0, 0, -2., 19., 19., 6., 'Witsteen')
    for i in range(5):
        h = 7.4-.5*i
        b.block(0, 0, z+h/2+1., w*.72, w*.72, h+1., 'Lak')
        for t in (-1,1):
            for u in (-.24,0.,.24):
                b.block(u*w, t*w*.365, z+h*.6+.8, w*.12, .15, h*.4, pane)
                b.block(t*w*.365, u*w, z+h*.6+.8, .15, w*.12, h*.4, pane)
        # The eaves flare up at the corners.
        rings(b, [[(a*q,c*q,z+t+(1.1 if a and c and q > w*.6 else 0.)) for a,c in
                   ((-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0))]
                  for t,q in ((h+.2,w*.72),(h+.5,w*.7),(h+2.6,w*.3))], slates[2])
        z += h+1.5
        w *= .87
    b.vertical(0, 0, z, z+11., .5, 'Goud', .1, 6)
    for i in range(6):
        b.vertical(0, 0, z+2.+i*1.2, z+2.4+i*1.2, 1.3-.12*i, 'Goud', n=8)
    stand(b, 'Japanse Toren', x, d, s, radians(20.))


def leopold_monument(x, d, s):
    b, stone = city_parts(), 'Witsteen'
    lathe(b, 0, 0, [(-3,13.),(1.,13.),(1.,11.),(2.2,11.)], stone, 9)
    for i in range(9):
        c, t = cos(tau*i/9), sin(tau*i/9)
        b.tube((9.*c,9.*t,2.),(9.*c,9.*t,15.),1.,stone,.8,5)
        lathe(b, 9.*c, 9.*t, [(15.,1.2),(22.,.05)], stone, 4)
        b.tube((9.*c,9.*t,15.),(3.6*c,3.6*t,21.),.6,stone,n=4)
    lathe(b, 0, 0, [(13.,9.4),(15.,9.4),(16.,6.)], stone, 9)
    lathe(b, 0, 0, [(15.,4.4),(26.,3.6),(27.,4.),(45.,.1)], stone, 9)
    b.vertical(0, 0, 2., 13., 1.3, 'Goud', .8, 6)
    stand(b, 'Monument Leopold I', x, d, s)


greenhouses(clear(-6.95, 21., (0,0,4.3),(-4.4,-.6,3.),(-8.,-1.2,2.6),(-12.,-1.8,2.8),(-15.6,-2.4,2.6),(4.,.6,2.2),(6.6,1.,1.5)), 21., .128)
laeken_church(clear(-4.75, 40.5, (0,0,1.4),(-.8,2.,1.6),(-1.8,4.,1.8)), 40.5, .062)
royal_castle(clear(-18.4, 33., (0,0,4.6),(-3.6,1.,3.),(3.6,-1.,3.)), 33., .074)
japanese_tower(clear(-14.4, 24.5, (0,0,1.6)), 24.5, .1)
leopold_monument(clear(6.35, 27., (0,0,1.5)), 27., .078)

slope = Grove('Forest canopy • Laken', .3)
for i,(x,d,rx,rd,n,lo,hi) in enumerate((
        (-41.,17.,9.,8.,34,1.5,2.4), (-30.,27.,6.,4.,20,1.4,2.2), (-19.5,14.5,4.6,3.,13,1.4,2.2), (-14.,29.,6.,3.,17,1.4,2.1),
        (-9.5,14.8,1.9,1.4,4,1.2,1.6), (-3.6,31.5,3.2,2.6,10,1.3,1.9), (-1.8,19.2,2.6,1.8,6,1.2,1.7), (13.8,15.5,2.4,2.2,7,1.4,2.2), (3.4,22.5,2.6,2.2,7,1.2,1.8),
        (14.,27.,3.6,3.,12,1.4,2.1), (22.,17.,5.,5.,22,1.6,2.5), (22.,31.,6.,4.,24,1.4,2.2), (36.,33.,10.,5.,34,1.4,2.2), (1.5,37.5,3.4,2.4,10,1.1,1.6),
        (12.5,38.,4.,2.6,13,1.2,1.8), (29.,41.,7.,4.,24,1.2,1.9), (-46.,31.,6.,5.,16,1.4,2.1))):
    wood(slope, 300+i, x, d, rx, rd, n, lo, hi, gap=1.05)
slope.grow()
trunks.draw('Park • stammen', 0, 0, 0)

# --- City --------------------------------------------------------------------------------
group('06  •  Brussels')
canal_x, canal_d = zip(*canal)
roofs = [tiles[:3]*2+slates[:1], tiles[1:]*2+slates[:2], slates*2+tiles[:1], tiles+slates, flats*2+slates+tiles[:1]]


def house(b, r, x, d, a, w, deep, h, rise, wall, roof, floors, bays, share, chimney=0.):
    """A terraced house. (x, d) is the middle of the frontage, which faces -d at a = 0."""
    c, s = cos(a), sin(a)
    z = ground(x,d)
    def at(u, v, e):
        return x+u*c-v*s, d+u*s+v*c, z+e
    k, e = w/2, -.8
    if rise:
        b.add([at(u,v,q) for u in (-k,k) for v,q in ((0,e),(0,h),(deep/2,h+rise),(deep,h),(deep,e))],
              [(0,5,6,1),(3,8,9,4),(4,3,2,1,0),(5,6,7,8,9)], wall)
        o = .04*w
        b.add([at(u,v,q) for u in (-k,k) for v,q in ((-o,h-.02),(deep/2,h+rise+.015),(deep+o,h-.02))],
              [(0,3,4,1),(1,4,5,2)], roof)
        if chimney:
            b.block(*at(k-.07*w,deep*.36,h+rise*.9), .13*w, .13*w, chimney, walls['baksteen'][0])
    else:
        b.add([at(u,v,q) for q in (e,h) for u,v in ((-k,0),(k,0),(k,deep),(-k,deep))],
              [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], wall)
        b.add([at(u,v,h-.03) for u,v in ((-k,0),(k,0),(k,deep),(-k,deep))], [(0,1,2,3)], roof)
        if chimney:
            b.block(*at(.1*w,deep*.5,h+.06), .34*w, .3*deep, .2, wall)
    if abs(c) < .3:
        share *= .35
    front = c > -.05
    v = -.012 if front else deep+.012
    for i in range(floors):
        for j in range(bays):
            if r.random() < share:
                u, q = (j+.5)/bays*w-k, h*(i+.55)/floors
                p, t = .21*w/bays, .29*h/floors
                quad = [at(u-p,v,q-t),at(u+p,v,q-t),at(u+p,v,q+t),at(u-p,v,q+t)]
                b.face(quad if front else quad[::-1], lit if r.random()<.3 else pane)


yards = Grove('Linden canopy • tuinen', .16)


def quarter(name, seed, s, a, near, far, *, length=62., width=30., street=11., low=3, high=5, merge=1.,
            share=.9, reach=(-50.,50.), side=1, chimneys=False, green=.5):
    """Blocks of terraces between two depths. s is the size of one metre there."""
    r = Random(seed)
    b = city_parts()
    c, n = cos(a), sin(a)
    middle, x0 = (near+far)/2, (reach[0]+reach[1])/2
    pl, pw = (length+street)*s, (width+street)*s
    span = ceil((reach[1]-reach[0]+far-near)/2/min(pl,pw))+1
    for j in range(-span, span+1):
        for i in range(-span, span+1):
            p, q = (i+.37*(j%2)+r.uniform(-.06,.06))*pl, j*pw
            x, d = x0+p*c-q*n, middle+p*n+q*c
            if not near < d < far or not reach[0] < x < reach[1]:
                continue
            base, covering, tones = r.randint(low,high-1), r.choice(roofs), r.choice(list(walls.values()))
            other = r.choice(list(walls.values()))
            deep = 10.*s
            for k in range(4):
                t = a+k*pi/2
                run, off = ((length,width) if k%2==0 else (width-20.,length))
                run, off = run*s, off*s/2
                u = -run/2
                while u < run/2-2.*s:
                    w = r.uniform(5.6,8.8)*s*merge
                    if run/2-u-w < 3.4*s:
                        w = run/2-u
                    e, u = u+w/2, u+w
                    hx, hd = x+e*cos(t)+off*sin(t), d+e*sin(t)-off*cos(t)
                    if not free(hx,hd,.55*w) or side*(hd-np.interp(hx,canal_x,canal_d)) < canal_half+1.6:
                        continue
                    floors, kind = max(2, base+r.choice((-1,0,0,0,1))), r.random()
                    flat = kind < .16
                    if kind < .035:
                        floors += r.randint(2,4)
                    house(b, r, hx, hd, t, w, deep, floors*3.1*s, 0. if flat else r.uniform(2.8,4.4)*s,
                          r.choice(tones if r.random()<.7 else other), r.choice(flats if flat else covering), floors,
                          max(1,round(w/s/2.9)) if merge==1. else max(2,round(w/s/4.4)), share, 1.7*s if chimneys else 0.)
            for _ in range(3):
                u, v = r.uniform(-.38,.38)*length*s, r.uniform(-.12,.12)*width*s
                hx, hd = x+u*c-v*n, d+u*n+v*c
                if r.random() < green and free(hx,hd,.4) and side*(hd-np.interp(hx,canal_x,canal_d)) > canal_half+1.6:
                    yards.plant('stip', hx, hd, ground(hx,hd), r.uniform(8.,14.)*s, r.uniform(.8,1.2), r.choice((0,0,1)))
    return b.draw(name if name.startswith('Valley') else 'Wijk • '+name, 0, 0, 0)


def waterfront():
    """Tall houses and warehouses in one row along the far quay."""
    r, b, s = Random(12), city_parts(), .088
    line = trace([(x,d) for x,d in canal], .2)
    i = 0
    while i < len(line)-6:
        w = r.uniform(6.,10.)*s*(1.9 if r.random()<.16 else 1.)
        n = round(w/.2)
        x,d,u,v = line[min(len(line)-1,i+n//2)]
        i += n
        x, d = x+u*(canal_half+2.5), d+v*(canal_half+2.5)
        if abs(x) > 50. or not free(x,d,-.6) or any(along(path,x,d)[0] < half+.5*w for path,half in avenues):
            continue
        floors, big = r.choice((3,4,4,5,5,6)), n > 5
        flat = big and r.random() < .5
        house(b, r, x, d, atan2(-u,v), w, 12.*s, floors*3.2*s, 0. if flat else r.uniform(3.,5.)*s,
              r.choice(walls[r.choice(('wit','geel','baksteen','baksteen','grijs'))]),
              r.choice(flats if flat else tiles+slates), floors, max(2,round(w/s/2.7)), .97, 1.8*s)
    b.draw('Kaai • gevels', 0, 0, 0)


def lights_of(b, r, w, deep, h, floors, bays, share):
    """Lit offices on the three visible faces of a tower, in metres."""
    for i in range(floors):
        z = h*(i+.55)/floors
        t = .3*h/floors
        for j in range(bays):
            if r.random() < share:
                u, p = (j+.5)/bays*w-w/2, .4*w/bays
                b.face([(u-p,-deep/2-.35,z-t),(u+p,-deep/2-.35,z-t),(u+p,-deep/2-.35,z+t),(u-p,-deep/2-.35,z+t)], lit)
            for s in (-1,1):
                if r.random() < share:
                    v, p = (j+.5)/bays*deep-deep/2, .4*deep/bays
                    quad = [(s*(w/2+.35),v+q*p,z+e*t) for q,e in ((-1,-1),(1,-1),(1,1),(-1,1))]
                    b.face(quad[::s], lit)


def slab(w, deep, h, glass, trim='Kozijn', *, step=7., fins=0, seed=1, share=.2, band=1.1, b=None, x=0., y=0.):
    """A modern tower in metres: a glass body with spandrels and mullions."""
    own = b is None
    b = b or city_parts()
    b.block(x, y, h/2-4., w, deep, h+8., glass)
    for i in range(1, int(h/step)+1):
        b.block(x, y, min(h-.3,i*step), w+.5, deep+.5, band, trim)
    for i in range(fins+1 if fins else 0):
        b.block(x-w/2+w*i/fins, y, h/2, .7, deep+.9, h, trim)
    if own:
        lights_of(b, Random(seed), w, deep, h, int(h/step), max(4,round(w/6.)), share)
    return b


def monument(b, name, u, d, s, rot=0., *spots):
    x = clear(u, d, *(spots or ((0.,0.,.9),)))
    return stand(b, name, x, d, s, rot)


def towers():
    b = slab(80., 25., 145., 'Glas 6b8ea6', step=6., fins=13, seed=2, share=.17, band=.7)
    b.block(0, 0, 147., 60., 18., 7., 'Kozijn')
    monument(b, 'Financietoren', -7.75, 78., .04, .3, (0,0,1.9))
    b = city_parts()
    for x,h in ((-26.,102.),(26.,102.)):
        slab(29., 29., h, 'Glas 3c5a78', fins=5, b=b, x=x, step=6.4)
        frieze(b, x, 0, [(h,29.,29.),(h+9.,14.,14.),(h+10.,13.,13.)], 'Glas 6b8ea6')
        b.vertical(x, 0, h+9., h+30., .7, 'Kozijn', .2, 6)
    b.block(0, 0, 70., 30., 8., 6., 'Glas 8ca3b1')
    lights_of(b, Random(4), 81., 29., 100., 15, 13, .1)
    monument(b, 'Proximustorens', -5.75, 69., .044, .22, (-1.2,-.2,1.2),(1.2,.2,1.2))
    b = city_parts()
    for x,h in ((-24.,107.),(24.,107.)):
        slab(27., 27., h-10., 'Glas 4f7391', b=b, x=x, step=6.2, fins=3)
        frieze(b, x, 0, [(h-10.,27.,27.),(h+6.,1.,1.)], 'Glas 8ca3b1')
    b.block(0, 4., 24., 50., 24., 50., 'Glas 8ca3b1')
    lights_of(b, Random(5), 75., 27., 96., 14, 12, .1)
    monument(b, 'North Galaxy', -10.3, 67., .043, -.15, (0,0,1.7))
    b = city_parts()
    for x,w,h in ((-15.,18.,112.),(1.,20.,137.),(17.,16.,124.)):
        slab(w, 24., h, 'Glas 3c5a78', b=b, x=x, step=6., fins=3)
    lights_of(b, Random(6), 50., 24., 112., 20, 12, .34)
    monument(b, 'Rogiertoren', -3.55, 74., .04, -.12, (0,0,1.3))
    for u,d,w,h,tone,rot in ((-8.95,64.,36.,98.,'Glas 5b6c7e',.2),(-4.75,64.,34.,72.,'Glas 8ca3b1',.2),(-6.9,63.,46.,54.,'Glas 5b6c7e',.1),
                             (-11.9,72.,34.,88.,'Glas 4f7391',-.2),(-2.7,81.,30.,104.,'Glas 5b6c7e',.3)):
        monument(slab(w, 20., h, tone, step=6.4, fins=6, seed=round(h), share=.24), 'Noordwijk', u, d, .043, rot, (0,0,.03*w))
    # Upsite, the slim block of flats beside the canal.
    b = slab(26., 24., 140., 'Ramen', 'Gevel f1e9d9', step=3.9, band=1.7, seed=8, share=.3)
    monument(b, 'Upsite', -1.95, 60.5, .031, .3, (0,0,1.1))
    b = slab(38., 38., 148., 'Glas 3c5a78', step=6., fins=7, seed=9, share=.2, band=.7)
    b.block(0, 0, 151., 26., 26., 8., 'Glas 5b6c7e')
    monument(b, 'Zuidertoren', 10.9, 84., .034, .25, (0,0,1.2))
    r = Random(77)
    for u,d in ((-13.2,86.),(-14.1,88.),(-15.4,85.),(-16.6,88.),(-17.6,86.),(-19.2,89.),(-12.2,90.),(-9.4,88.),(-.4,90.)):
        h = r.uniform(34.,62.)
        monument(slab(r.uniform(30.,52.), 22., h, r.choice(('Glas 4f7391','Glas 6b8ea6','Glas 8ca3b1')), step=5., fins=6, seed=int(h*9)),
                 'Europese wijk', u, d, .04, r.uniform(-.4,.4), (0,0,1.2))
    for u,d in ((12.6,74.),(13.7,78.),(15.4,71.),(16.8,76.),(18.4,72.),(19.6,80.),(14.6,88.),(17.6,90.),(20.6,87.),(-20.4,74.),(-18.6,70.),(2.9,92.),(6.9,95.)):
        h = r.uniform(32.,58.)
        monument(slab(r.uniform(22.,46.), 14., h, r.choice(('Gevel e3d6c0','Gevel cfc9c0','Gevel bdb8b2')), 'Ramen', step=3.6, band=1.5, seed=int(h*7)),
                 'Flats', u, d, .042, r.uniform(-.5,.5), (0,0,1.))


def town_hall():
    b = city_parts()
    b.block(0, 26., 9., 62., 46., 26., 'Gobertange')
    frieze(b, 0, 26., [(22.,63.,47.),(38.,56.,8.),(38.6,55.,7.)], 'Leien 4a5466')
    for i in range(13):
        b.block(-28.+i*4.7, 2.8, 14., 2.2, .4, 6., pane)
        b.block(-28.+i*4.7, 2.8, 5., 2.6, .4, 5., lit if i%3 else pane)
    for x in (-31.,31.):
        for y in (3.,49.):
            lathe(b, x, y, [(-3.,2.6),(27.,2.4),(37.,.1)], 'Gobertange', 8)
    gothic_spire(b, -3., 5., 13., 50., 70., 91., 'Gobertange', 'Gobertange')
    b.vertical(-3., 5., 90.5, 97., .9, 'Goud', .3, 6)
    monument(b, 'Stadhuis', -1.78, 74., .054, .2, (0,.9,2.))


def cathedral():
    b = city_parts()
    b.block(0, 60., 11., 24., 100., 28., 'Witsteen')
    frieze(b, 0, 60., [(25.,25.,101.),(37.,.6,98.)], 'Leien 4a5466')
    for t in (-1,1):
        b.block(t*17., 62., 4., 12., 92., 14., 'Witsteen')
        b.block(t*14., 4., 30., 15., 15., 66., 'Witsteen')
        for y in (-3.6,11.6):
            for u in (-7.,7.):
                lathe(b, t*14.+u, y, [(58.,1.6),(69.,.1)], 'Witsteen', 6)
        for z in (24.,44.):
            for u in (-3.,3.):
                b.block(t*14.+u, -3.6, z, 2.6, .3, 13., pane)
                b.block(t*21.6, 4.+u, z, .3, 2.6, 13., pane)
    b.block(0, -2., 24., 9., .5, 14., pane)
    monument(b, 'Sint-Michiel en Sint-Goedele', -9.35, 81., .037, .5, (0,1.,1.4),(-.8,2.4,1.4))


def palace_of_justice():
    b, s = city_parts(), 'Witsteen'
    frieze(b, 0, 0, [(-6.,172.,140.),(14.,172.,140.),(14.,168.,136.),(26.,166.,134.),(27.5,170.,138.),(29.,164.,132.)], 'Travertijn')
    frieze(b, 0, 0, [(29.,112.,96.),(43.,110.,94.),(45.,114.,98.),(47.,104.,90.)], 'Travertijn')
    for x in (-74.,74.):
        frieze(b, x, -50., [(29.,24.,30.),(37.,23.,29.),(39.,25.,31.),(42.,16.,20.)], s)
    b.block(0, -70., 18., 50., 14., 38., s)
    frieze(b, 0, -70., [(37.,54.,16.),(46.,1.,15.)], s)
    for i in range(9): b.vertical(-22.+5.5*i, -78.6, 2., 34., 1.5, s, n=8)
    for x in (-1,1):
        for i in range(8): b.vertical(x*(34.+6.2*i), -70.6, 3., 24., 1.2, s, n=7)
        for i in range(8): b.block(x*(34.+6.2*i)+3.1, -70., 13., 2.6, .6, 12., pane)
    frieze(b, 0, 0, [(47.,50.,50.),(60.,49.,49.),(61.5,53.,53.),(63.,48.,48.)], s)
    frieze(b, 0, 0, [(63.,30.,30.),(80.,30.,30.),(81.,44.,44.),(83.5,45.,45.),(85.,36.,36.)], s)
    for i in range(7):
        for x,y in ((-18.+6.*i,-20.),(-18.+6.*i,20.),(-20.,-18.+6.*i),(20.,-18.+6.*i)):
            b.vertical(x, y, 63., 81., 1.25, s, n=7)
    lathe(b, 0, 0, [(85.,13.6),(95.,13.4),(96.,14.6),(97.,13.)], s, 20)
    lathe(b, 0, 0, [(97.+11.*sin(a),12.6*cos(a)+.02) for a in (radians(15.*i) for i in range(7))], 'Goud', 20)
    lathe(b, 0, 0, [(108.,3.),(111.,2.6),(116.,.2)], 'Goud', 8)
    monument(b, 'Justitiepaleis', 5.15, 86., .0335, -.16, (0,0,3.1),(2.,0,2.4),(-2.,0,2.4))


def basilica():
    """Koekelberg: brick and white stone, two slim front towers and the copper dome."""
    b, brick, s = city_parts(), 'Baksteen licht', 'Witsteen'
    def mass(x, y, w, l, h, step=2.4):
        frieze(b, x, y, [(-10.,w,l),(h-3.,w,l),(h-3.,w+1.4,l+1.4),(h-1.,w+1.4,l+1.4)], s if h < 14 else brick)
        frieze(b, x, y, [(h-1.,w-1.,l-1.),(h+step,w-6.,l-6.)], 'Koper')
    mass(-48., 0, 60., 42., 30.)
    mass(-48., 0, 66., 58., 13.)
    mass(0., 0, 34., 96., 30.)
    mass(0., 0, 42., 88., 13.)
    mass(38., 0, 50., 40., 30.)
    mass(38., 0, 58., 56., 13.)
    lathe(b, 62., 0, [(-10.,20.),(28.,20.),(29.,21.),(31.,17.)], brick, 20)
    lathe(b, 62., 0, [(30.,16.),(37.,9.),(39.,.1)], 'Koper', 20)
    for t in (-1,1):
        lathe(b, 0, t*48., [(-10.,17.),(28.,17.),(29.,18.),(31.,15.)], brick, 20)
        lathe(b, 0, t*48., [(30.,14.),(36.,7.),(38.,.1)], 'Koper', 20)
        # Front towers with their belfries and little domes.
        frieze(b, -74., t*21., [(-10.,13.,13.),(46.,12.6,12.6),(47.,14.,14.),(48.,12.,12.),(59.,11.6,11.6),(60.,13.,13.)], brick)
        lathe(b, -74., t*21., [(60.,5.8),(63.,5.4),(66.5,3.6),(69.,.8),(74.,.1)], 'Koper', 12)
        for z in (30.,53.):
            for u in (-3.,0.,3.):
                b.block(-80.6, t*21.+u, z, .5, 1.5, 9., pane)
                b.block(-74.+u, t*21.-6.6, z, 1.5, .5, 9., pane)
        for x in (-19.,19.):
            frieze(b, x, t*19., [(20.,11.,11.),(41.,10.6,10.6),(42.,12.,12.)], brick)
            lathe(b, x, t*19., [(42.,5.4),(45.,4.8),(48.,2.4),(50.,.1)], 'Koper', 10)
        for i in range(6):
            b.block(-72.+i*9., t*29.2, 6., 4., .5, 9., pane)
            b.block(-72.+i*9., t*21.3, 21., 4.4, .5, 11., pane)
            b.block(18.+i*8.6, t*20.3, 21., 4., .5, 11., pane)
    for i in range(5):
        b.block(-78.3, -13.+i*6.5, 12., .6, 3.6, 18., pane)
    frieze(b, 0, 0, [(29.,40.,40.),(43.,39.,39.),(44.,42.,42.),(46.,38.,38.)], brick)
    lathe(b, 0, 0, [(45.,18.4),(49.,18.4),(49.,17.4),(61.,17.2),(62.,19.),(63.4,19.)], s, 32)
    for i in range(16):
        a = tau*(i+.5)/16
        b.tube((17.6*cos(a),17.6*sin(a),50.5),(17.6*cos(a),17.6*sin(a),60.),1.1,pane,n=6)
    lathe(b, 0, 0, [(63.+19.*sin(a),17.6*cos(a)+.02) for a in (radians(10.*i) for i in range(10))], 'Koper', 32)
    ribs(b, 0, 0, [(63.2+19.*sin(a),17.8*cos(a)+.02) for a in (radians(15.*i) for i in range(6))], .35, 16, 'Koper')
    lathe(b, 0, 0, [(81.,3.6),(86.,3.2),(87.,3.8),(90.,.5),(95.,.1)], 'Koper', 12)
    monument(b, 'Basiliek van Koekelberg', 7.55, 61.5, .05, radians(37.), (0,0,2.6),(-2.6,-2.,2.4),(2.2,1.6,2.4))


def triumphal_arch(u, d, s):
    b = city_parts()
    for x in (-24.,-8.,8.,24.):
        b.block(x, 0, 14., 7.4, 18., 44., 'Witsteen')
    b.block(0, 0, 32., 56., 18.6, 12., 'Witsteen')
    b.block(0, 0, 39., 58., 20., 2., 'Witsteen')
    b.block(0, 0, 42., 24., 12., 5., 'Witsteen')
    for x in (-5.,-1.6,1.6,5.):
        b.block(x, -3., 48., 1.8, 5., 6., 'Koper')
    b.vertical(0, 1., 45., 56., 1.6, 'Koper', .5, 6)
    for x in (-1,1):
        b.block(x*66., 8., 11., 72., 9., 6., 'Witsteen')
        for i in range(12): b.vertical(x*(33.+6.*i), 4., -4., 9., 1.2, 'Witsteen', n=6)
    monument(b, 'Triomfboog', u, d, s, .15, (0,0,1.4),(-2.6,0,1.4),(2.6,0,1.4))


def parish(u, d, s, rot, tone, cap, seed):
    r = Random(seed)
    b = city_parts()
    b.block(0, 30., 5., 17., 46., 22., tone)
    frieze(b, 0, 30., [(16.,18.,47.),(27.,.5,46.)], cap)
    b.block(0, 32., 4., 36., 11., 20., tone)
    frieze(b, 0, 32., [(14.,37.,12.),(23.,35.,.5)], cap)
    for t in (-1,1):
        for i in range(5): b.block(t*8.6, 13.+i*8., 7., .4, 2.6, 9., pane)
    h = r.uniform(34.,42.)
    b.block(0, 2., h/2-3., 11., 11., h+6., tone)
    for z in (.45,.8):
        b.block(0, -3.6, h*z, 3.6, .4, 7., pane)
        b.block(-5.6, 2., h*z, .4, 3.6, 7., pane)
        b.block(5.6, 2., h*z, .4, 3.6, 7., pane)
    if r.random() < .3:
        lathe(b, 0, 2., [(h,6.),(h+4.,5.6),(h+8.,3.),(h+13.,.8),(h+19.,.1)], 'Koper', 10)
    else:
        lathe(b, 0, 2., [(h,7.4),(h+4.,4.6),(h+r.uniform(22.,30.),.1)], cap, 8, pi/8)
    monument(b, 'Parochiekerk', u, d, s, rot, (0,0,.9),(-28.*s*sin(rot),28.*s*cos(rot),1.2))


def tour_et_taxis(u, d, s, rot):
    """The sheds of the old customs depot beside the canal."""
    b = city_parts()
    for i in range(5):
        x = (i-2)*24.
        b.block(x, 60., 5., 23.6, 120., 20., walls['baksteen'][0])
        for t in (0,1):
            y = t*120.
            b.add([(x+k*11.9,y,z) for k,z in ((-1,15.),(1,15.),(0,23.))], [(0,1,2) if not t else (2,1,0)], walls['wit'][0])
        b.add([(x+k*12.2,y,z) for y in (-1.,121.) for k,z in ((-1,14.8),(-.36,20.6),(0,23.4),(.36,20.6),(1,14.8))],
              [(0,1,6,5),(3,4,9,8)], slates[1])
        b.add([(x+k*12.2,y,z) for y in (-1.,121.) for k,z in ((-.36,20.6),(0,23.4),(.36,20.6))], [(0,1,4,3),(1,2,5,4)], 'Glas 8ca3b1')
        for k in (-1,0,1):
            b.block(x+k*6.4, -.3, 6.5 if k else 8., 3.6, .5, 11. if k else 14., lit if k==0 else pane)
    monument(b, 'Gare Maritime', u, d, s, rot, *[(-q*sin(rot)+p*cos(rot),q*cos(rot)+p*sin(rot),2.2) for p in (-1.9,1.9) for q in (1.2,4.2,6.6)])


towers()
town_hall()
cathedral()
palace_of_justice()
basilica()
triumphal_arch(-13.6, 82., .04)
tour_et_taxis(3.35, 57.5, .056, -.28)
for i,(u,d,s,rot,tone,cap) in enumerate((
        (-13.4,57.,.066,.5,'Witsteen',slates[0]),(12.7,66.,.06,-.4,'Baksteen licht',slates[0]),
        (3.6,75.,.05,-.5,'Baksteen licht',slates[0]),(-17.2,63.,.06,.3,'Baksteen licht',slates[0]),(17.4,65.,.058,.6,'Witsteen',slates[0]),
        (1.9,83.,.046,.2,'Witsteen',slates[1]),(8.6,79.,.05,.4,'Baksteen licht',slates[0]),(-6.8,90.,.044,.2,'Witsteen',slates[0]),
        (-15.4,74.,.054,-.3,'Witsteen',slates[1]),(12.4,92.,.044,.1,'Baksteen licht',slates[0]))):
    parish(u, d, s, rot, tone, cap, 40+i)

for x,d,rx,rd in ((14.5,59.5,6.,3.),(9.2,58.5,3.4,2.),(19.,63.,4.,2.6),(6.5,47.,6.,2.6)):
    patch('Elisabethpark', x, d, rx, rd, 'Gras Laken')
waterfront()
quarter('Laken', 3, .092, radians(-26.), 27., 43., reach=(-54.,-21.), side=-1, chimneys=True)
quarter('Jette', 13, .092, radians(24.), 43., 68., reach=(11.5,47.), side=-1, share=.8, green=.8)
quarter('Kaai', 5, .083, radians(19.), 46., 66., reach=(-47.,47.), chimneys=True)
quarter('Vijfhoek', 7, .073, radians(-31.), 66., 79., width=26., reach=(-51.,51.))
quarter('Bovenstad', 9, .063, radians(14.), 79., 92., merge=1.6, share=.6, high=6, reach=(-55.,55.))
quarter('Valley • Rand', 11, .05, radians(-22.), 92., 105., merge=1.9, share=.5, green=.9, reach=(-60.,60.))

# --- Streets and quays -------------------------------------------------------------------
lanes = Grove('Lime avenue • Brussel', .2)
b = city_parts()
real = 0
for index,(path,half) in enumerate(avenues):
    points = trace(path, 1.25)
    for i,(x,d,u,v) in enumerate(points):
        k = half*(1.-(d-50.)/150.)
        size = 1.25*(1.-(d-45.)/120.)
        for s in (-1,1):
            p, q = x+s*k*.62*u, d+s*k*.62*v
            if abs(p) < 50. and along(canal,p,q)[0] > canal_half+1.3 and all(hypot(p-a,q-c) > e*.8 for a,c,e in reserved):
                lanes.plant('veraf', p, q, ground(p,q)-.03, size*lanes.rng.uniform(.85,1.12), 1., lanes.rng.choice((0,0,2)))
                if i%2 == 0:
                    b.block(p-s*.18*u, q-s*.18*v, ground(p,q)+size*.62, .06, .06, .08, 'Straatlicht')
        if index < 3 and i%7 == 3 and real < 16:
            lamp('Laanverlichting', xyz(x,d,ground(x,d)+.75), 15., .35, 'ffc07a')
            real += 1
    mesh('Ground cover • laan', [xyz(x+k*u,d+k*v,ground(x+k*u,d+k*v)+.05) for x,d,u,v in points for w in (half*(1.-(d-50.)/150.)*.42,) for k in (-w,w)],
         [(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(points)-1)], 'Kade')
for i,(x,d,u,v) in enumerate(trace(canal, 1.7)):
    for s in (-1,1):
        p, q = x+s*(canal_half+.95)*u, d+s*(canal_half+.95)*v
        if abs(p) > 48.:
            continue
        z = ground(p,q)+.05
        b.tube((p,q,z),(p,q,z+.42),.012,'Kozijn',n=4)
        b.block(p, q, z+.45, .07, .07, .07, 'Straatlicht')
        if s > 0 or i%3 == 0:
            lanes.plant('veraf', p+.55*u+.4, q+.55*v, z-.05, lanes.rng.uniform(.75,1.05), .9, 1)
b.draw('Straten • lantaarns', 0, 0, 0)
for x,d in ((-31.,49.),(-22.,51.),(-9.,53.),(-2.,55.),(9.,58.),(-26.,60.),(8.,70.),(-14.,68.),(-6.,82.),(14.,58.)):
    lamp('Stadslicht', xyz(x,d,ground(x,d)+1.9), 26., .8, 'ffb873')
lanes.grow()
yards.grow()


def bridge(x, d, angle, length, width):
    b = city_parts()
    z = ground(x,d-3.8)+.12
    for i in range(12):
        t0, t1 = -.5+i/12, -.5+(i+1)/12
        rise = lambda t: .32*(1.-4.*t*t)
        rings(b, [[(p,t*length,h) for p,h in ((-width/2,-.16+rise(t)*.9),(width/2,-.16+rise(t)*.9),(width/2,rise(t)),(-width/2,rise(t)))]
                  for t in (t0,t1)], 'Kade')
        for s in (-1,1):
            b.tube((s*width*.48,t0*length,rise(t0)+.16),(s*width*.48,t1*length,rise(t1)+.16),.014,'Kozijn',n=4)
    for t in (-.17,.17):
        b.block(0, t*length, -.8, width*.94, .24, 1.5, 'Kade')
    for t in (-.42,-.14,.14,.42):
        for s in (-1,1):
            b.tube((s*width*.48,t*length,.1),(s*width*.48,t*length,.75),.014,'Kozijn',n=4)
            b.block(s*width*.48, t*length, .78, .08, .08, .08, 'Straatlicht')
    b.draw('Kanaal • brug', x, d, z, angle)


def barge(x, d, turn_, k, tone):
    b = city_parts()
    rings(b, [[(k*u*q,k*v,k*z) for u,v in ((-3.1,0.),(-2.7,-.42),(2.4,-.42),(3.2,0.),(2.4,.42),(-2.7,.42))] for q,z in ((.94,-.2),(1.,.26))], tone)
    b.block(.2*k, 0, .3*k, 3.8*k, .6*k, .16*k, 'Kozijn')
    b.block(-2.2*k, 0, .46*k, .8*k, .6*k, .46*k, 'Wit')
    b.block(-2.2*k, -.31*k, .5*k, .6*k, .02, .2*k, lit)
    b.draw('Kanaal • schip', x, d, canal_level, turn_)


bridge(-17.4, 47.3, atan2(9.,3.2)-pi/2, 7.4, 1.9)
bridge(3.5, 52.1, -.04, 7.4, 1.8)
for x,s,k,tone in ((-28.,-.8,.44,'Lak'),(-9.,.5,.4,'Glas 3c5a78'),(-3.4,-1.1,.34,'Ramen'),(12.6,.4,.42,'Baksteen licht'),(-40.,.7,.42,'Ramen')):
    d = float(np.interp(x,canal_x,canal_d))+s
    barge(x, d, along(canal,x,d)[1]+.02, k, tone)

# --- Horizon -----------------------------------------------------------------------------
group('07  •  Brabant')
bd.air(**AIR)
bd.hills('Zoniënwoud', [(-26,1.),(-19,1.3),(-11,1.06),(-4,1.2),(3,1.42),(9,1.16),(16,1.46),(26,1.1)], d=112., foot=.4515, haze=.2,
         canopy=.13, woods=('2f4a3a','48653c'), mist=.1, detail=.8)
hill = bd.hills('Hallerbos', [(-26,1.62),(-15,1.3),(-6,1.72),(4,1.36),(13,1.86),(20,1.5),(26,1.7)], d=126., foot=.4495, haze=.5, seed=3, detail=.7)
ridge = bd.hills('Pajottenland', [(-26,1.75),(-17,2.2),(-9,1.8),(1,2.),(9,2.35),(18,1.9),(26,2.4)], d=142., foot=.448, haze=.7, seed=5, detail=.6)


def lion_mound(x, d, z):
    """The Lion of Waterloo on its cone of grass."""
    b = city_parts()
    lathe(b, 0, 0, [(-.7,3.),(.1,1.75),(1.,.2),(1.01,.01)], '6f8a4c', 28)
    b.face([(-.05,-1.76,.12),(.05,-1.76,.12),(.03,-.23,1.01),(-.03,-.23,1.01)], 'e6ddcc')
    b.block(0, 0, 1.1, .2, .16, .2, 'e6ddcc')
    b.block(0, 0, 1.27, .24, .07, .1, '4a4038')
    b.block(.1, 0, 1.33, .08, .07, .12, '4a4038')
    bd.put(b, 'Leeuw van Waterloo', x, d, z, haze=.42, paint=True)


lion_mound(*hill.crest(3.3))
for u,h,a in ((-17.9,2.7,.2),(-16.2,2.5,.9),(-14.7,2.7,1.6),(11.4,2.5,.5),(12.9,2.8,1.3),(14.6,2.6,.1),(16.4,2.8,1.8)):
    x, d, z = ridge.crest(u)
    bd.put(bd.turbine(h, angle=a, tone='aaa6ba'), 'Windmolens', x, d, z-.05, haze=.5, paint=True)

# --- People and traffic ------------------------------------------------------------------
group('08  •  Visitors')


def walkers(name, seed, groups, size=.3):
    """Visitors in twos and threes, three small blocks each."""
    r, b = Random(seed), city_parts()
    for x,d,z,count in groups:
        a = r.uniform(0,tau)
        for j in range(count):
            k = (j-(count-1)/2)*size*.42
            h = size*r.uniform(.9,1.1)*(r.uniform(.62,.95) if j > 1 else 1.)
            one = Placed(b, x+k*cos(a), d+k*sin(a), z, r.uniform(0,tau), h)
            one.vertical(0, 0, 0, .47, .07, r.choice(('2b3646','4a4038','56636d','7a6a55')), .1, 4)
            one.vertical(0, 0, .45, .83, .12, r.choice(clothes), .13, 5)
            one.vertical(0, 0, .84, 1., .07, r.choice(('c1845a','ebad87','875644','4a352a')), .06, 5)
    b.draw(name, 0, 0, 0)


def crowd():
    r = Random(1000)
    groups = []
    for _ in range(66):
        a, q = r.uniform(0,tau), r.uniform(2.9,9.1)
        x, d = q*cos(a), q*sin(a)
        if hypot(x-6.9*cos(radians(311.)), d-6.9*sin(radians(311.))) < 2.2 or \
                any(hypot(x-8.4*cos(turn+i*tau/3), d-8.4*sin(turn+i*tau/3)) < 1. for i in range(3)):
            continue
        groups.append((x, d, .03, r.choice((1,2,2,3,4))))
    for _ in range(88):
        x,d = av(r.choice((-1,1))*r.uniform(3.2,4.2), r.uniform(9.5,92.))
        groups.append((x, d, .03, r.choice((1,2,2,3))))
    for k in range(5):
        for _ in range(4):
            x,d = av(r.uniform(-2.4,2.4), 13.6+k*17.6+15.+r.uniform(.4,2.2))
            groups.append((x, d, .03, r.choice((2,2,3,4))))
    for _ in range(26):
        x,d = av(r.choice((-1,1))*r.uniform(10.2,11.), r.uniform(15.,90.))
        groups.append((x, d, .03, r.choice((1,2,2))))
    # The queue at the ticket hall.
    for i in range(9):
        a = radians(296.+i*3.6)
        groups.append((5.75*cos(a), 5.75*sin(a), .03, 2))
    for path,_ in paths[3:]:
        for _ in range(7):
            x,d = r.choice(path)
            if abs(x) < 40. and d < 30.:
                groups.append((x, d, ground(x,d)+.05, r.choice((1,2,2,3))))
    walkers('Bezoekers', 58, groups+picnics)
    walkers('Bezoekers • gras', 59, seated, .2)


def car(b, x, d, z, turn, paint, k=.76):
    b = Placed(b, x, d, z, turn, k)
    def tub(rows, finish):
        rings(b, [[(u0+a*l/2,c*w/2,h) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,l,w,u0 in rows], finish)
    tub([(.06,.98,.38,0),(.12,1.,.41,0),(.19,.98,.4,0),(.215,.9,.37,0)], paint)
    tub([(.21,.6,.36,-.06),(.32,.38,.3,-.08)], 'cool')
    b.block(-.08, 0, .323, .37, .3, .014, paint)
    for u in (-.31,.31):
        for s in (-1,1):
            b.tube((u,s*.15,.075), (u,s*.207,.075), .075, 'iron', n=7)
    for s in (-1,1):
        b.block(.495, s*.13, .16, .02, .09, .04, 'opal')
        b.block(-.495, s*.14, .165, .02, .08, .04, 'b43020')


def bus(x, d, z, rot, body, stripe, length=2.05):
    b = city_parts()
    k = length/12.
    b.block(0, 0, 1.75*k, 12.*k, 2.5*k, 2.7*k, body)
    b.block(0, 0, 3.16*k, 11.6*k, 2.3*k, .16*k, 'Wit')
    b.block(0, 0, 2.15*k, 11.4*k, 2.54*k, 1.05*k, 'cool')
    b.block(6.0*k, 0, 2.05*k, .06*k, 2.2*k, 1.5*k, 'cool')
    b.block(0, 0, .75*k, 11.8*k, 2.55*k, .3*k, stripe)
    for u in (-3.6,3.4):
        for s in (-1,1):
            b.tube((u*k,s*1.0*k,.48*k),(u*k,s*1.27*k,.48*k),.48*k,'iron',n=10)
    for s in (-1,1):
        b.block(6.03*k, s*.85*k, .9*k, .06*k, .4*k, .22*k, 'opal')
        b.block(-6.03*k, s*.95*k, 1.1*k, .06*k, .24*k, .4*k, 'b43020')
    b.draw('Lijnbus', x, d, z, rot)


def traffic():
    r, b = Random(14), city_parts()
    paint = ('2d3f55','b9bec4','8f2f2c','e9e7e1','3b3f45','56708a','c9b48c','2f5548')
    for s in (-1,1):
        for lane in (6.55,7.85):
            v = r.uniform(17.,22.)
            while v < 96.:
                x,d = av(s*lane, v)
                rot = axis+(pi/2 if s>0 else -pi/2)
                if r.random() < .15:
                    bus(x, d, .026, rot, 'c8c4ba' if r.random()<.6 else 'f1efe9', 'c8952f' if s>0 else '3465a4')
                    v += 2.
                else:
                    car(b, x, d, .024, rot, r.choice(paint))
                v += r.uniform(2.2,8.5)
    for i in range(11):
        a = tau*i/11+r.uniform(-.12,.12)
        q = 11.75 if i%2 else 12.7
        car(b, q*cos(a), q*sin(a), .022, a+pi/2, r.choice(paint))
    for a in (22.,36.,50.):
        q = radians(a)
        bus(13.0*cos(q), 13.0*sin(q), .026, q+pi/2, 'f1efe9', r.choice(('c23a34','3465a4','2f8a58')))
    for path,_ in paths[:3]:
        for q in range(4,len(path)-3,5):
            (x,d),(a,c) = path[q], path[q+1]
            if abs(x) < 44.:
                t, side = atan2(c-d,a-x), r.choice((-1,1))
                car(b, x+side*.44*sin(t), d-side*.44*cos(t), ground(x,d)+.052, t if side>0 else t+pi, r.choice(paint))
    b.draw('Verkeer', 0, 0, 0)


def furniture():
    b = city_parts()
    for s in (-1,1):
        for i in range(22):
            v = 18.4+i*3.6
            b.block(s*3.12, -v, .15, .13, .62, .03, 'timber')
            b.block(s*3.05, -v, .22, .03, .62, .11, 'timber')
            for t in (-.24,.24): b.block(s*3.12, -v+t, .08, .12, .04, .12, 'Staal')
    # Two waffle stands where the promenades meet the square.
    for s,tone in ((-1,'c8433a'),(1,'e0b04a')):
        b.block(s*3.75, -14.9, .3, .72, .95, .56, 'Wit')
        frieze(b, s*3.75, -14.9, [(.6,1.15,1.4),(.66,1.15,1.4),(.86,.3,.5)], tone)
        b.block(s*3.38, -14.9, .34, .03, .7, .26, 'amber')
    b.draw('Promenade • banken', 0, 0, 0, axis)


crowd()
traffic()
furniture()
for i in range(3):
    a = turn+i*tau/3+.35
    lamp('Schijnwerper', xyz(9.*cos(a),9.*sin(a),.3), 90., .4, 'ffe2b4', xyz(0,0,7.))
lamp('Paviljoen', xyz(0,-3.2,.55), 14., .4, 'ffc98a')
