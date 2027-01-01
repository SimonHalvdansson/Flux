"""Luleå. Gammelstad church town in deep winter, with the medieval Nederluleå church in its middle.

The camera hangs north-west of the church (65.6472 N, 22.0246 E; the church 65.6457 N, 22.0282 E) and looks south-east, bearing 135.
The church lies east to west, so its west gable shows on the right and its long north side on the left. The detached belfry stands
west of it, on the right and nearer. The low sun of the evening belongs in the south-west, on the right; the dawn stands mirrored.
True bearings: the village 122, Gammelstadsviken 123, the steelworks 139, Luleå's cathedral 141, all in this order from left to right.

Moved: the angles behind the church are opened about twofold, so that Luleå (9 to 12 km away) stands in the gap between church and
belfry instead of behind the gable. The town is drawn larger, the bay lifted above the ridge, the belfry pulled a little nearer.
Invented: the course of the lanes and every single plot, barns, rinks and tracks, the houses of the town, the outline of the islands.
Not checked: the size of the church, its windows, portal and niches, a sacristy on the north side, the openings and the cap of the
belfry, the wall of the churchyard, light at night, the form of the steelworks.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

from city_kit import city_bond, city_parts
from city_plots import Plots
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, lighting, moments

helling, sikte = 13., 3.
aim_camera(xyz(0.,-focus*cos(radians(helling)),sikte+focus*sin(radians(helling))),helling,480.)
S_ = S                                  # the kit's sine of the yaw, before S comes to mean snow
sc['orbit_target'] = tuple(xyz(0.,0.,sikte))

import backdrop as bd  # reads the camera

lens = bd.Lens()
kyrka = 1.2, -.78                       # the middle of the west gable
torn = 6.25, -7.5                       # the belfry


# --- Finishes ----------------------------------------------------------------------------------

def dygn(name, share):
    """Scale the colour of a material through the day. Snow would burn out at noon."""
    nt = material(name).node_tree
    base = nt.nodes['Principled BSDF'].inputs['Base Color']
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type, mix.inputs[0].default_value = 'MULTIPLY', 1.
    nt.links.new(base.links[0].from_socket,mix.inputs[1])
    for frame,phase in moments:
        # At night the snow takes a little green from the sky.
        key(mix.inputs[2],'default_value',(*(share[phase]*k for k in ((.84,1.,.9) if phase == 'night' else (1.,1.,1.))),1.),frame)
    nt.links.new(mix.outputs[0],base)
    return name


def lysande(name, tone, glow, share, rough=.35, shade=None):
    """A surface with a light of its own that follows the hours."""
    bs = surface(name,tone,rough,0.,shade and (shade,(5.,5.,3.),.002)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(glow)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',share.get(phase,0.),frame)
    return name


def rand_(name, tone, shade, varv, lodrät=False, djup=.7):
    """Logs or boards: a dark joint in every course, level or upright on any wall."""
    nt = surface(name,tone,.72,texture=(shade,(2.7,2.7,.9),.004)).node_tree
    new, link = nt.nodes.new, nt.links.new
    bs = nt.nodes['Principled BSDF']
    geo, split, rows, lap, ramp, mix = (new('ShaderNode'+k) for k in ('NewGeometry','SeparateXYZ','Math','Math','ValToRGB','MixRGB'))
    if lodrät:
        over = new('ShaderNodeVectorMath')
        over.operation = 'CROSS_PRODUCT'
        link(geo.outputs['True Normal'],over.inputs[0])
        link(geo.outputs['Position'],over.inputs[1])
        link(over.outputs[0],split.inputs[0])
    else:
        link(geo.outputs['Position'],split.inputs[0])
    rows.operation, lap.operation = 'DIVIDE', 'FRACT'
    rows.inputs[1].default_value = varv
    link(split.outputs['Z'],rows.inputs[0])
    link(rows.outputs[0],lap.inputs[0])
    stops = ramp.color_ramp.elements
    stops[0].position, stops[1].position = .05, .3
    stops[0].color, stops[1].color = (.36,.33,.36,1.), (1.,1.,1.,1.)
    for at,v in ((.72,1.),(.97,.62)):
        stops.new(at).color = (v,v,v,1.)
    link(lap.outputs[0],ramp.inputs[0])
    mix.blend_type, mix.inputs[0].default_value = 'MULTIPLY', djup
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    return name


def fältsten(name, toner, fog, cell, mörk=1.):
    """Mixed boulders in wide joints: every cell of the pattern is a stone of its own colour."""
    mat = surface(name,toner[0],.86)
    g = bd._Graph(mat)
    at = g.node('NewGeometry').outputs['Position']
    at = g.node('VectorMath',at,(1.,1.,1.35),operation='MULTIPLY').outputs[0]
    at = g.node('VectorMath',at,g.node('VectorMath',g.node('TexNoise',at,None,3.1/cell*.3,2.,.5).outputs['Color'],(.28*cell,)*3,operation='MULTIPLY').outputs[0],operation='ADD').outputs[0]
    sten = g.node('TexVoronoi',at,None,1./cell)
    kant = g.node('TexVoronoi',at,None,1./cell,feature='DISTANCE_TO_EDGE').outputs['Distance']
    pick = g.node('SeparateColor',sten.outputs['Color']).outputs[0]
    ramp = g.node('ValToRGB',pick)
    ramp.color_ramp.interpolation = 'CONSTANT'
    stops = ramp.color_ramp.elements
    while len(stops) < len(toner):
        stops.new(.5)
    for i,(stop,tone) in enumerate(zip(stops,toner)):
        stop.position, stop.color = i/len(toner), color(tone,mörk)
    wear = g.node('MapRange',g.noise(5.,4.),.3,.7,.8,1.14).outputs[0]
    face = g.node('VectorMath',ramp.outputs[0],None,operation='SCALE')
    g.set(face.inputs['Scale'],wear)
    open_ = g.node('MapRange',kant,.03,.1,1.,0.).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(open_,face.outputs[0],color(fog,mörk)))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .55, .03
    g.set(bump.inputs['Height'],g.node('MapRange',kant,.02,.22,0.,1.).outputs[0])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    return name


# By day the sun stands high over the snow, the rest of the time it only brushes it.
ljus = dict(night=.92,dawn=.86,day=.6,evening=.8,dusk=.9)
for name,tone,shade in (('Snö','e6ecf5','d2dcec'),('Taksnö','eaeff7','d9e2f0'),('Drivsnö','e2e8f2','cad5e7')):
    surface(name,tone,.62,texture=(shade,(1.3,1.3,1.3),.03))
    dygn(name,ljus)
for name,tone,shade in (
        ('Granit','8e8a88','66625f'), ('Plank','6e5644','48382d'), ('Grått trä','8b867f','64605b'), ('Tjära','3b322e','251f1d'), ('Bark','66594f','42393a'), ('Näver','ded9d2','8d8786'), ('Ved','c49a68','8d6840'), ('Ved ljus','d9bd92','a88257'), ('Ved mörk','96683f','5f4028'), ('Hästpäls','7c4b2c','4e2d1b'),
        ('Vitputs','ded8cc','c0b8aa'), ('Tegel','9b5744','70392e'), ('Kalk','ebe4d5','cfc6b4'), ('Mursten','8f8a87','625d5c'), ('Kvist','857c86','5f5762'), ('Smide','2f3136','1f2024')):
    surface(name,tone,.82,texture=(shade,(2.4,2.6,3.),.012))
for name,tone in (
        ('Vit','f0ede5'), ('Dörr grön','4d6f60'), ('Dörr blå','55748d'), ('Dörr brun','6b4a35'), ('Dörr grå','8d9492'), ('Dörr ocker','b98a48'), ('Röd','b5362b'), ('Blå','3b6592'), ('Marin','2c3d59'), ('Senap','cf9c3d'), ('Skog','37573f'),
        ('Vinröd','74292f'), ('Ull','cfc6b6'), ('Hud','d9a27e'), ('Läder','5a4030'), ('Svart','26262a'), ('Orange','d06a2c'), ('Turkos','4b8f96'), ('Lila','6d5377')):
    surface(name,tone,.6)
surface('Järn','33363c',.45,.4)
surface('Plåt','3a3f47',.42,.45,('2b2f36',(2.,2.,1.4),.005))
surface('Lykta','ffd08a',.32,glow=6.)
lysande('Stjärnpapp','fff0bf','ffdf96',dict(dawn=1.2,day=.06,evening=2.,dusk=4.,night=5.))
lysande('Stjärnveck','dd8e43','ff992e',dict(dawn=.55,day=.02,evening=.78,dusk=1.8,night=2.3))
reds = ('a4352a','7c251e'), ('97301f','6f2218'), ('b03f2f','872c22'), ('8a2a22','651c19')
for i,(tone,shade) in enumerate(reds):
    rand_('Timmer %d'%i,tone,shade,.2)
    rand_('Timmer fjärr %d'%i,tone,shade,.13,djup=.6)
    rand_('Panel %d'%i,tone,shade,.17,True,.55)
rand_('Timmer grå','8d857b','625b54',.2)
rand_('Timmer fjärr grå','8d857b','625b54',.13,djup=.6)
rand_('Panel gul','d9b77a','b8935a',.17,True,.5)

rutor = []
for i,(base,shade,tint,gain) in enumerate((
        ('4a6377','2c3b4c','986549',.02), ('55636b','2f3440','c78747',.05), ('42525f','262c3b','ffc065',.8),
        ('46464a','212127','ffbe73',2.), ('52463d','292226','f79a3f',1.6), ('57534f','2a2830','ffd291',2.5))):
    rutor.append(lysande('Ruta %d'%i,base,tint,{k: v*gain for k,v in dict(dawn=.45,day=.03,evening=.6,dusk=.95,night=1.1).items()},.22,shade))


def ruta(rng, varm=False):
    return rutor[rng.choice((2,3,3,4,4,5) if varm else (0,0,1,1))]


def snöfläckar(name):
    """Patches of snow that held on to a steep roof, most of them near the eaves and the ridge."""
    g = bd._Graph(material(name))
    base = g.bs.inputs['Base Color']
    z = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
    t = g.node('MapRange',z,2.5,6.5,0.,1.).outputs[0]
    # Sample along the eaves to leave a ragged dusting just above the gutter.
    plats = g.node('NewGeometry').outputs['Position']
    längs = g.node('VectorMath',plats,xyz(-.707,.707,0.),operation='DOT_PRODUCT').outputs['Value']
    uv = g.node('CombineXYZ',längs,g.math('MULTIPLY',z,.38),0.).outputs[0]
    våg = g.node('TexNoise',uv,None,.84,4.,.54).outputs[0]
    kant = g.math('MULTIPLY_ADD',g.math('SUBTRACT',våg,.5),.62,t)
    lapp = g.node('MapRange',kant,.096,.157,1.,0.).outputs[0]
    vit = g.node('RGB').outputs[0]
    for frame,phase in moments:
        key(vit,'default_value',color('dfe6f1',ljus[phase]),frame)
    g.set(base,g.blend(lapp,base.links[0].from_socket,vit))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .8, .05
    g.set(bump.inputs['Height'],lapp)
    g.set(bump.inputs['Normal'],g.bs.inputs['Normal'].links[0].from_socket)
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


def blad(name, tone, share=None):
    """Twigs and needles, some light shines through. share follows the hours like dygn()."""
    nt = foliage(name,tone).node_tree
    inputs = nt.nodes['Principled BSDF'].inputs['Base Color'], next(n for n in nt.nodes if n.type == 'BSDF_TRANSLUCENT').inputs[0]
    for frame,phase in moments if share else ():
        for socket in inputs:
            key(socket,'default_value',color(tone,share[phase]),frame)
    return name


for i,tone in enumerate(('8a93ad','a3aec5','bac4d6','cfd7e5','dfe5ef','ebeff6','f5f7fb')):
    blad('Rimfrost %d'%i,tone,ljus)
for i,tone in enumerate(('1b2d28','263e34','355044','476552')):
    blad('Granris %d'%i,tone)
for i,tone in enumerate(('9b7d52','b79768','cdb183')):
    blad('Vass %d'%i,tone)


# --- Small helpers -------------------------------------------------------------------------------

def glatt(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def flat(f, x, d, z, w, h, mat):
    """An upright panel around (x, z) that faces the front."""
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def block(f, x0, x1, d0, d1, z0, z1, mat, lock=None):
    """A box given by its limits, without an underside."""
    a, b, c, e = (x0,d0), (x1,d0), (x1,d1), (x0,d1)
    for p,q in ((a,b),(b,c),(c,e),(e,a)):
        f.face([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],mat)
    f.face([(*p,z1) for p in (a,b,c,e)],lock or mat)


def ring(f, nivåer, mat, n=4, fas=None, lock=True, x=0., d=0.):
    """Regular polygons stacked at (height, half width)."""
    fas, k = pi/n if fas is None else fas, 1./cos(pi/n)
    varv = [(k*cos(fas+2*pi*i/n),k*sin(fas+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in nivåer for u,v in varv],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(nivåer)-1) for i in range(n)]
            +([tuple(range(n*len(nivåer)-n,n*len(nivåer)))] if lock else []),mat)


def båge(x, z, b, h, spets=1.25, n=5):
    """Outline of an opening b wide and h high, counterclockwise. spets above 1 gives a pointed arch, 1 a round one."""
    r = b*.5*spets                      # the radius of both halves of the arch
    topp = sqrt(max(0.,r*r-(r-b*.5)**2))
    fot = z+h-topp
    slut = atan2(topp,r-b*.5) if spets > 1. else pi/2
    höger = [(x+b*.5-r+r*cos(slut*i/n),fot+r*sin(slut*i/n)) for i in range(n+1)]
    vänster = [(2*x-p,q) for p,q in reversed(höger[:-1])]
    return [(x-b*.5,z),(x+b*.5,z)]+höger+vänster


def mur(f, omriss, hål, mat):
    """A wall in the local façade plane with real recesses: hål holds (outline, depth, back, reveal)."""
    slingor = [omriss]+[h[0] for h in hål]
    punkter = [p for s in slingor for p in s]
    for tri in tessellate_polygon([[Vector((x,z,0.)) for x,z in s] for s in slingor]):
        a, b, c = (punkter[i] for i in tri)
        if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]) < 0:
            b, c = c, b
        f.face([(p[0],0.,p[1]) for p in (a,b,c)],mat)
    for kant,djup,bak,smyg in hål:
        for p,q in zip(kant,kant[1:]+kant[:1]):
            f.face([(p[0],0.,p[1]),(p[0],djup,p[1]),(q[0],djup,q[1]),(q[0],0.,q[1])],smyg)
        if bak:
            f.face([(x,djup,z) for x,z in kant],bak)


class Mjuk:
    """Rounded snow. Everything of one name becomes one smooth mesh."""
    alla = {}

    def __init__(self, namn, mat='Taksnö'):
        self.v, self.f, self.mat = [], [], mat
        Mjuk.alla[namn] = self

    def nät(self, rader, sluten=False):
        """A sheet through rows of world points."""
        a, n = len(self.v), len(rader[0])
        self.v += [tuple(p) for r in rader for p in r]
        m = n if sluten else n-1
        self.f += [(a+j*n+i,a+j*n+(i+1)%n,a+j*n+n+(i+1)%n,a+j*n+n+i) for j in range(len(rader)-1) for i in range(m)]

    def kulle(self, f, x, d, z, rx, rd, h, rng=None, n=8, m=3):
        """A flat heap of snow, open below."""
        fas = rng.random()*6. if rng else 0.
        k = [rng.uniform(.84,1.14) if rng else 1. for _ in range(n)]
        rader = [[f.p(x+rx*k[i]*cos(t)*cos(fas+2*pi*i/n),d+rd*k[i]*cos(t)*sin(fas+2*pi*i/n),z+h*sin(t)) for i in range(n)]
                 for t in [pi/2*j/m for j in range(m)]]
        a = len(self.v)
        self.nät(rader,True)
        self.v.append(tuple(f.p(x,d,z+h)))
        q = a+n*(m-1)
        self.f += [(q+i,q+(i+1)%n,len(self.v)-1) for i in range(n)]

    def sträng(self, f, a, b, bredd, h, rng=None, steg=.5):
        """A bolster of snow on top of a wall, a rail or a log from a to b."""
        L = hypot(b[0]-a[0],b[1]-a[1])
        ux, ud = (b[0]-a[0])/L, (b[1]-a[1])/L
        n = max(2,round(L/steg))
        rader = []
        for i in range(n+1):
            t = i/n
            k = (.55 if i in (0,n) else 1.)*(rng.uniform(.8,1.2) if rng else 1.)
            x, d, z = (p+(q-p)*t for p,q in zip(a,b))
            rader.append([f.p(x-ud*u*bredd,d+ux*u*bredd,z+v*h*k) for u,v in ((-.53,-.04),(-.56,.45),(-.3,.92),(.0,1.06),(.3,.92),(.56,.45),(.53,-.04))])
        for r,s in ((rader[0],-1),(rader[-1],1)):
            pass
        self.nät(rader[::-1])
        for rad,vänd in ((rader[0],1),(rader[-1],-1)):
            a_ = len(self.v)
            self.v += [tuple(p) for p in rad]
            self.f.append(tuple(a_+i for i in range(len(rad)))[::vänd])

    @classmethod
    def klar(cls):
        for namn,m in cls.alla.items():
            if m.f:
                mesh(namn,m.v,m.f,m.mat,True)
        cls.alla.clear()


# --- The ground ------------------------------------------------------------------------------------

bakmark = lens.recede(10.,-.9,82.,.394)


def mått(d):
    """Size of houses and people: the village is drawn smaller towards the church."""
    return float(np.interp(d,(-56.,-38.,-25.,-12.,0.,14.),(1.,.86,.73,.58,.5,.42)))


def mark(x, d):
    # The church crowns a low hill: every row of cottages stands a little higher than the one before it.
    z = bakmark(d) if d > 10. else -.9-.072*max(0.,-d-13.)
    r = hypot((x-.3)/15.,(d+.5)/(13. if d < 0. else 14.))
    return z+.9*glatt((1.2-r)/.42)+.05*sin(.31*x+.2*d+1.)+.04*sin(.23*d-.17*x)


# Lanes through (x, d), with their width at the front. They bend round the church as in the plan of the church town.
gator = dict(
    kyrkgatan=([(-8.4,-72.),(-5.6,-58.),(-.6,-49.),(3.2,-41.),(2.4,-33.),(-2.2,-26.),(-1.8,-18.),(1.4,-9.6)],2.2),
    västra=([(-22.,-70.),(-17.4,-56.),(-13.4,-46.),(-14.8,-35.),(-11.4,-24.),(-10.4,-14.5),(-13.4,-5.),(-14.6,4.),(-12.4,14.)],1.9),
    östra=([(10.6,-72.),(10.8,-58.),(14.6,-47.),(12.4,-36.),(14.,-26.5),(11.8,-18.),(13.6,-9.),(14.6,1.),(12.,13.)],2.),
    ringen=([(-10.8,-12.6),(-6.,-12.4),(-.8,-14.2),(5.6,-15.),(12.2,-13.2)],1.8),
    stigen=([(1.4,-9.6),(1.,-6.8),(1.2,-4.4),(2.,-1.9)],1.9),
    tornstigen=([(1.6,-8.),(4.2,-9.1),(6.6,-9.5),(7.2,-8.6)],1.3),
    tvär1=([(-34.,-26.),(-22.,-25.4),(-11.6,-22.4),(-6.4,-20.6),(-1.8,-20.8),(4.6,-22.6),(12.6,-19.6),(21.,-18.),(34.,-13.)],1.6),
    tvär2=([(-34.,-37.),(-23.,-33.4),(-14.,-30.6),(-7.,-30.8),(.2,-29.),(7.,-29.6),(13.4,-29.),(21.,-25.),(34.,-22.)],1.7),
    tvär3=([(-34.,-46.),(-24.,-43.6),(-14.4,-40.4),(-7.,-38.2),(2.8,-38.6),(8.,-36.),(12.8,-38.4),(21.,-35.),(34.,-30.)],1.8),
    tvär4=([(-34.,-56.),(-24.,-52.),(-14.4,-49.4),(-7.4,-51.4),(-.8,-49.2),(6.6,-46.),(14.4,-47.),(23.,-42.6),(34.,-41.)],1.9),
    tvär5=([(-34.,-66.),(-18.4,-58.6),(-11.6,-60.6),(-5.8,-59.),(2.4,-57.6),(10.8,-56.4),(20.,-54.),(34.,-50.)],2.))
spår = {namn: bd._walk(p,.4) for namn,(p,_) in gator.items()}
_väg = np.array([(x,d,ux,ud,.5*gator[n][1]*mått(d)) for n,w in spår.items() for x,d,ux,ud in w])
kyrkogård = [(-11.4,1.),(-9.2,-4.4),(-4.,-7.6),(1.4,-9.3),(6.3,-10.5),(9.8,-8.9),(11.6,-3.4),(10.6,5.),(4.,11.),(-5.,13.2),(-11.,9.)]


släden = 3.3, -3.95                    # the horse sleigh that waits before the church


def väg(x, d):
    """Distance from the edge of the nearest lane, negative on it."""
    return float((np.hypot(_väg[:,0]-x,_väg[:,1]-d)-_väg[:,4]).min())


def inne(p, hörn):
    """Whether a point lies in a polygon."""
    x, y = p
    ute = False
    for (a,b),(c,e) in zip(hörn,hörn[1:]+hörn[:1]):
        if (b > y) != (e > y) and x < (c-a)*(y-b)/(e-b)+a:
            ute = not ute
    return ute


def snö(x, d):
    """Height of the snow, how trodden it is, and the distance from the middle of the lane."""
    e = np.hypot(_väg[:,0]-x,_väg[:,1]-d)
    k = int((e-_väg[:,4]).argmin())
    s, u = mått(d), e[k]/_väg[k,4]
    z = mark(x,d)-.05*s*glatt((1.12-u)/.3)+.1*s*exp(-((u-1.3)/.2)**2)*(.7+.5*sin(1.9*x+1.3*d))
    return float(z), glatt((1.16-u)/.34), ((x-_väg[k,0])*_väg[k,3]-(d-_väg[k,1])*_väg[k,2])/s


def snömark():
    """The village ground: untouched snow, lanes trodden into it, and their banks."""
    n, m = 200, 260
    ds = -67.+77.*np.linspace(0.,1.,m+1)
    pts, slit, mitt = [], [], []
    for i in range(n+1):
        for d in ds:
            x = (i/n*2-1)*(lens.reach(d)+2.)
            z, a, b = snö(x,d)
            pts.append(xyz(x,d,z))
            slit.append(a)
            mitt.append(b)
    faces = [(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for i in range(n) for j in range(m)]
    ob = mesh('Plain',pts,faces,'Snömark',True)
    for label,data in (('Slitage',slit),('Mitt',mitt)):
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.array(data,np.float32))


def markfinish():
    mat = surface('Snömark','e2e8f2',.66)
    g = bd._Graph(mat)
    def fält(namn):
        a = g.node('Attribute')
        a.attribute_name = namn
        return a.outputs['Fac']
    snö = g.blend(g.node('MapRange',g.noise(.8,4.),.3,.7,0.,1.).outputs[0],color('ccd7e8'),color('e8edf6'))
    packad = g.blend(g.node('MapRange',g.noise(2.6,4.),.3,.7,0.,1.).outputs[0],color('a9b2c0'),color('ccd3de'))
    slit = g.math('MULTIPLY',fält('Slitage'),g.node('MapRange',g.noise(1.7,3.),.2,.6,.6,1.).outputs[0],clamp=True)
    ton = g.blend(slit,snö,packad)
    # The runners of the sledges leave two bright lines.
    sida = g.math('ABSOLUTE',fält('Mitt'))
    rad = g.node('MapRange',g.math('ABSOLUTE',g.math('SUBTRACT',sida,.24)),.02,.05,1.,0.).outputs[0]
    ton = g.blend(g.math('MULTIPLY',g.math('MULTIPLY',rad,slit),.55),ton,color('8f9bb0'))
    g.set(g.bs.inputs['Base Color'],ton)
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .35, .05
    g.set(bump.inputs['Height'],g.noise(3.2,4.))
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    dygn('Snömark',ljus)


# --- Red cottages ------------------------------------------------------------------------------------

tomter = Plots()
stugor = []


def sida(f, w, l, var):
    """The wall of a w x l cottage around its middle that looks forward, back, right or left. Its x axis runs along the wall."""
    return dict(f=lambda: f.child(0.,-l*.5,0.,0.),b=lambda: f.child(0.,l*.5,0.,180.),h=lambda: f.child(w*.5,0.,0.,90.),v=lambda: f.child(-w*.5,0.,0.,-90.))[var]()


def lucka(f, x, z, b, h, s, mat):
    """One shutter: a panel with two battens."""
    flat(f,x,-.026*s,z,b,h,mat)
    for v in (-.3,.3):
        flat(f,x,-.036*s,z+v*h,b*.86,.055*s,'Vit' if mat != 'Vit' else 'Ull')


def fönster(f, x, z, b, h, s, rng, läge, lucktom, nära, varm, plats=9.):
    """A small window with a white casing, open or shut. plats is the distance to the next one."""
    flat(f,x,-.012*s,z,b+.13*s,h+.13*s,'Vit')
    if läge == 'stängd':
        for e in (-1,1):
            lucka(f,x+e*(b*.25+.006*s),z,b*.5-.012*s,h,s,lucktom)
    else:
        glas = ruta(rng,varm)
        rader = 3 if nära else 2
        for i in (-1,1):
            for j in range(rader):
                flat(f,x+i*b*.25,-.02*s,z+h*((j+.5)/rader-.5),b*.5-.035*s,h/rader-.035*s,glas)
        bred = min(.48*b,.5*(plats-b-.19*s))
        if läge == 'öppen' and bred > .26*b:
            for e in (-1,1):
                lucka(f,x+e*(.5*b+.075*s+.52*bred),z,bred,h+.06*s,s,lucktom)
    f.box(x,-.035*s,z+h*.5+.085*s,b+.18*s,.075*s,.04*s,'Vit')
    return läge != 'stängd' and varm


def dörr(f, x, b, h, s, mat, rng):
    """A boarded door between white posts, with its step."""
    flat(f,x,-.012*s,.12*s+h*.5,b+.16*s,h+.1*s,'Vit')
    flat(f,x,-.02*s,.1*s+h*.5,b,h,mat)
    for v in (.27,.73):
        flat(f,x,-.027*s,.1*s+h*v,b*.68,h*.34,rng.choice(('Vit','Vit',mat)))
    f.box(x,-.2*s,.04*s,b+.2*s,.36*s,.14*s,'Granit')


def taksnö(S, f, w, l, h, m, ut, gav, T, rng, n=4):
    """A thick, rounded blanket over a saddle roof whose ridge runs along the depth."""
    a, k = w*.5+ut, (m-h)/(w*.5)
    y0, y1, r = -l*.5-gav, l*.5+gav, .075*w
    sjunk = [rng.uniform(.8,1.15) for _ in range(n+6)]
    def halva(t, q):
        """Half a cross section from the eaves to the ridge, for a blanket t thick."""
        low, yta = m-k*a, lambda x: m+1.12*t-k*(sqrt(x*x+r*r)-r)
        return [(a+.004*w,low-.025*w),(a+.03*w,low+.34*t),(a+.012*w,low+.8*t),(a*.92,yta(a*.92)-.1*t),(a*.6,yta(a*.6)*1.-.12*t*(1-q)),(a*.25,yta(a*.25))], yta(0.)
    rader = []
    lägen = [(y0-.012*w,.1),(y0-.03*w,.5),(y0+.012*w,.86)]+[(y0+(y1-y0)*(i+1)/(n+1),rng.uniform(.9,1.14)) for i in range(n)]+[(y1-.012*w,.86),(y1+.03*w,.5),(y1+.012*w,.1)]
    for (y,q),j in zip(lägen,sjunk):
        höger, ås = halva(T*q,j)
        vänster, _ = halva(T*q,2.-j)
        rad = höger+[(0.,ås)]+[(-x,z) for x,z in reversed(vänster)]
        rader.append([f.p(x,y,z) for x,z in rad])
    # Both ends turn under and meet the boards of the roof. The gable stays free.
    slut = [[f.p(x,y,m-k*abs(x)-.012*w) for x,_ in rad] for y in (y0+.012*w,y1-.012*w)]
    S.nät(([slut[0]]+rader+[slut[1]])[::-1])


def drivor(S, f, w, l, s, rng, dörrsida):
    """Snow against the foot of the walls, dug away at the door."""
    a, b = w*.5, l*.5
    varv = [(-a,-b,'f'),(-a*.33,-b,'f'),(a*.33,-b,'f'),(a,-b,'f'),(a,-b*.33,'h'),(a,b*.33,'h'),(a,b,'b'),(0.,b,'b'),(-a,b,'v'),(-a,b*.33,'v'),(-a,-b*.33,'v')]
    höjd = [rng.uniform(.12,.3)*s*(.35 if v == dörrsida else 1.) for _,_,v in varv]
    ut = [rng.uniform(.3,.52)*s for _ in varv]
    rader = []
    for q,z in ((-.02,1.),(.3,.8),(.68,.3),(1.,0.)):
        rad = []
        for (x,y,_),h_,u in zip(varv,höjd,ut):
            r = hypot(x/a,y/b)
            rad.append(f.p(x*(1+q*u/a),y*(1+q*u/b),h_*z-.05*s*(q > .9)))
        rader.append(rad)
    S.nät(rader,True)


def adventsstjärna(f, x, z, r):
    """A pleated seven-point paper lantern under the ridge."""
    g = f.child(x,-.116*r,z)
    for i in range(7):
        a = 2*pi*i/7
        tip = (r*sin(a),0.,r*cos(a))
        for s in (-1,1):
            b = a+s*pi/7
            valley = (.383*r*sin(b),-.056*r,.383*r*cos(b))
            g.face([(0.,-.31*r,0.),tip,valley][::-s],'Stjärnpapp' if s < 0 else 'Stjärnveck')


def julkrans(f,x,z,r):
    """Overlapping spruce tips tied with a red bow and brass bells."""
    g = f.child(x,-.09*r,z)
    for i in range(18):
        a = pi*i/9
        def point(u,v,d):
            return r*(u*sin(a)+v*cos(a)),d*r,r*(u*cos(a)-v*sin(a))
        g.face([point(.54,0.,0.),point(.59,-.29,-.12),point(1.04,-.35,0.),point(.91,.24,-.19)],
               'Granris %d'%(i%3+1))
        if i%3==0:
            g.lump(*point(.75,0.,-.17),.12*r,.1*r,.12*r,'Stjärnveck',n=5,bands=2)
    for s in (-1,1):
        g.face([(0.,-.23*r,-.73*r),(.42*s*r,-.24*r,-.52*r),
                (.31*s*r,-.25*r,-.95*r)][::-s],'Röd')
        g.tube((s*.1*r,-.24*r,-.76*r),(s*.21*r,-.22*r,-1.14*r),.096*r,'Mässing',.18*r,n=6)


def stuga(p, S, rng):
    """A church cottage from its plot: walls, joinery, a chimney and a thick white roof."""
    x, d, turn, w, l, s = (p[k] for k in ('x','d','turn','w','l','s'))
    nära, fjärr = d < -36., d > -14.
    f = Frame('Stugor • '+('närmast' if d < -46. else 'nära' if d < -30. else 'mitten' if d < -14. else 'kyrkbyn'),x,d,p['z'],degrees(turn))
    h, m = p['h'], p['h']+p['bratt']*w*.5
    vägg = p['vägg']
    a, b = w*.5, l*.5
    for y,q in ((-b,1),(b,-1)):
        f.face([(-a,y,-.3*s),(a,y,-.3*s),(a,y,h),(0.,y,m),(-a,y,h)][::q],vägg)
    for q in (-1,1):
        f.face([(q*a,-b,-.3*s),(q*a,b,-.3*s),(q*a,b,h),(q*a,-b,h)][::q],vägg)
        for y in (-b,b):
            f.box(q*a,y,.5*h-.03*s,.13*s,.13*s,h-.02*s,'Vit')
    k, ut, gav = (m-h)/a, .15*s, .13*s
    low = h-k*ut
    for q in (-1,1):
        f.face([(q*(a+ut),-b-gav,low),(q*(a+ut),b+gav,low),(0.,b+gav,m),(0.,-b-gav,m)][::q],'Tjära')
        f.face([(q*(a+ut),-b-gav,low-.09*s),(q*(a+ut),b+gav,low-.09*s),(q*(a+ut),b+gav,low+.01*s),(q*(a+ut),-b-gav,low+.01*s)][::q],'Tjära')
        for y,e in ((-b-gav,1),(b+gav,-1)):
            f.face([(q*(a+ut),y,low-.12*s),(q*(a+ut),y,low+.02*s),(0.,y,m+.02*s),(0.,y,m-.14*s)][::-q*e],'Vit')
    taksnö(S,f,w,l,h,m,ut,gav,rng.uniform(.13,.21)*s,rng,3 if fjärr else 4)
    drivor(S,f,w,l,s,rng,p['dörr'])
    # Doors and windows on the walls that anybody sees.
    syn = Vector((-x,-184.-d)).normalized()
    lyst = []
    for var,nx,nd,bred in (('f',sin(turn),-cos(turn),w),('b',-sin(turn),cos(turn),w),('h',cos(turn),sin(turn),l),('v',-cos(turn),-sin(turn),l)):
        if nx*syn[0]+nd*syn[1] < -.15:
            continue
        g = sida(f,w,l,var)
        gavel = var in 'fb'
        antal = p['gavelrutor'] if gavel else max(2,round(l/(1.3*s)))
        platser = [((i+.5)/antal-.5)*bred*.9 for i in range(antal)]
        in_ = p['dörrplats']%antal if var == p['dörr'] else None
        for i,u in enumerate(platser):
            if i == in_:
                dörr(g,u,.5*s,min(1.02*s,h*.78),s,p['dörrton'],rng)
                continue
            varm = rng.random() < .62
            if fönster(g,u,.56*h+.06*s,p['fb']*s,p['fh']*s,s,rng,rng.choice(p['luckor']),p['lucktom'],nära,varm,bred*.9/antal):
                lyst.append((var,u))
        if gavel and p['vind']:
            fönster(g,0.,h+.33*(m-h),.24*s,.3*s,s,rng,rng.choice(('utan','stängd')),'Vit',False,rng.random() < .4)
        if gavel and d < -9. and nx*syn[0]+nd*syn[1] > .49:
            # Keep this independent of the placement and lighting seeds.
            val = Random(round(100*x)+100003*round(d*100)).random()
            if val < .28:
                r = min(.485*s,.37*(m-h))
                z = h+.35*(m-h)
                adventsstjärna(g.child(0.,-.132*s),0.,z,r)
                g.light('Stjärna',(0.,-.344*s,z),2.25*s*s,.185*s,'ff962e',(0.,0.,z))
            elif val < .49 and not p['vind']:
                julkrans(g,0.,h+.38*(m-h),min(.404*s,.332*(m-h)))
    p['ljusa'] = lyst
    if p['skorsten']:
        q, y = rng.choice((-1,1))*.12*w, rng.uniform(-.22,.22)*l
        z = m-k*abs(q)
        mur_ = rng.choice(('Vitputs','Vitputs','Tegel'))
        block(f,q-.16*s,q+.16*s,y-.14*s,y+.14*s,z-.2*s,m+.42*s,mur_)
        f.box(q,y,m+.44*s,.38*s,.34*s,.05*s,mur_)
        S.kulle(f,q,y,m+.465*s,.18*s,.16*s,.12*s,rng,8,3)
        p['rök'] = f.p(q,y,m+.5*s)


def rad_plats(x, d, along, across, turn, rng, dörrmot):
    """Take a plot if it is free: turn is the bearing of its first side."""
    s = mått(d)
    if not tomter.fits(x,d,along+.24*s,across+.24*s,turn):
        return False
    c, e = cos(turn), sin(turn)
    prov = [(x+u*along*.5*c-v*across*.5*e,d+u*along*.5*e+v*across*.5*c) for u in (-1,0,1) for v in (-1,0,1)]
    if min(väg(*q) for q in prov) < .12*s or any(inne(q,kyrkogård) for q in prov):
        return False
    return tomter.reserve(x,d,along,across,turn)


def bebygg(rng):
    """Cottages along both sides of every lane, then into the yards behind them."""
    def ny(x, d, s, w, l, turn, mot):
        """mot is the direction (x, d) towards the lane."""
        gavel = {'f':(sin(turn),-cos(turn)),'b':(-sin(turn),cos(turn)),'h':(cos(turn),sin(turn)),'v':(-cos(turn),-sin(turn))}
        dörr_ = max(gavel,key=lambda k: gavel[k][0]*mot[0]+gavel[k][1]*mot[1])
        z = min(mark(x+u*w*.5*cos(turn)-v*l*.5*sin(turn),d+u*w*.5*sin(turn)+v*l*.5*cos(turn)) for u in (-1,1) for v in (-1,1))
        fjärr = d > -30.
        ton = rng.choice((0,0,1,1,2,2,3))
        vägg = ('Timmer fjärr %d' if fjärr else 'Timmer %d')%ton
        slump = rng.random()
        if slump < .14:
            vägg = 'Panel %d'%ton
        elif slump < .17:
            vägg = 'Timmer fjärr grå' if fjärr else 'Timmer grå'
        stugor.append(dict(x=x,d=d,z=z,s=s,w=w,l=l,turn=turn,h=rng.uniform(1.75,2.25)*s,bratt=rng.uniform(.62,.86),vägg=vägg,dörr=dörr_,dörrplats=rng.randrange(6),
                           dörrton=rng.choice(('Dörr grön','Dörr blå','Dörr brun','Dörr grå','Dörr ocker','Vit')),lucktom=rng.choice(('Vit','Vit','Vit','Dörr grå','Dörr grön','Dörr blå')),
                           luckor=rng.choice((('öppen',),('öppen','stängd'),('utan',),('utan','stängd'),('öppen','utan'))),gavelrutor=rng.choice((1,2,2)),vind=rng.random() < .6,
                           fb=rng.uniform(.4,.5),fh=rng.uniform(.5,.6),skorsten=rng.random() < .62))
    for namn in ('ringen','tvär1','tvär2','tvär3','tvär4','tvär5','kyrkgatan','västra','östra'):
        linje = spår[namn]
        for sida_ in (-1,1):
            i, hopp = 2, 0.
            while i < len(linje)-3:
                x, d, ux, ud = linje[i]
                s = mått(d)
                if d < -66. or abs(x) > lens.reach(d)+2.5:
                    i += 2
                    continue
                w, l = rng.uniform(2.,2.7)*s, rng.choice((2.3,2.6,2.9,3.2,4.))*rng.uniform(.93,1.07)*s
                # Most cottages turn a gable to the viewer, whichever way the lane runs.
                gavel = rng.random() < (.8 if abs(ux) > abs(ud) else .2)
                along, across = (w,l) if gavel else (l,w)
                a = atan2(ud,ux)+rng.uniform(-.09,.09)
                inåt = .5*gator[namn][1]*s+across*.5+rng.choice((.2,.3,.45,.7,1.))*s
                nx, nd = -ud*sida_, ux*sida_
                cx, cd = x+ux*along*.5+nx*inåt, d+ud*along*.5+nd*inåt
                if rad_plats(cx,cd,along,across,a,rng,None):
                    ny(cx,cd,s,w,l,a if gavel else a+pi/2,(-nx,-nd))
                    i += max(1,round((along+rng.choice((.25,.35,.5,.8,1.3,1.9))*s)/.4))
                else:
                    i += 1
    # The yards.
    for försök in range(2600):
        d = rng.uniform(-66.,-9.)
        x = rng.uniform(-1.,1.)*(lens.reach(d)+2.)
        s = mått(d)*(1. if försök < 1500 else .84)
        w, l = rng.uniform(2.,2.5)*s, rng.uniform(2.2,3.1)*s
        e = np.hypot(_väg[:,0]-x,_väg[:,1]-d)
        k = int(e.argmin())
        a = atan2(_väg[k,3],_väg[k,2])+rng.uniform(-.25,.25)
        gavel = rng.random() < (.8 if abs(_väg[k,2]) > abs(_väg[k,3]) else .2)
        along, across = (w,l) if gavel else (l,w)
        if rad_plats(x,d,along,across,a,rng,None):
            ny(x,d,s,w,l,a if gavel else a+pi/2,(_väg[k,0]-x,_väg[k,1]-d))


# --- The church ----------------------------------------------------------------------------------------

L, W, hv, hr = 10.7, 4.8, 2.7, 6.5


def kyrkfönster(f, x, z, b, h, varm=.55):
    """Glass behind white bars in a pointed recess .13 deep."""
    d = .12
    inre = båge(x,z+.05,b-.1,h-.1,1.2)
    f.face([(p,d-.012,q) for p,q in inre],'Vit')
    n = 4
    rak = h*.68
    for i in (-1,1):
        for j in range(n):
            flat(f,x+i*(b-.1)*.245,d-.03,z+.07+rak*(j+.5)/n,(b-.1)*.5-.05,rak/n-.045,'Kyrkruta')
    topp = båge(x,z+.09+rak,b-.19,h-.2-rak,1.2)
    f.face([(p,d-.03,q) for p,q in topp],'Kyrkruta')


def spåntak(f, a, y0, y1, låg, topp, sidor=(-1,1)):
    """Steep shingle slopes from half width a at the eaves up to the ridge, with a kick at the foot."""
    for q in sidor:
        f.face([(q*a,y0,låg),(q*a,y1,låg),(q*a*.86,y1,låg+.2*(topp-låg)*.62),(q*a*.86,y0,låg+.2*(topp-låg)*.62)][::q],'Tjärspån')
        f.face([(q*a*.86,y0,låg+.124*(topp-låg)),(q*a*.86,y1,låg+.124*(topp-låg)),(0.,y1,topp),(0.,y0,topp)][::q],'Tjärspån')
        f.face([(q*a,y0,låg-.09),(q*a,y1,låg-.09),(q*a,y1,låg),(q*a,y0,låg)][::q],'Tjära')
        for y,e in ((y0,1),(y1,-1)):
            f.face([(q*a,y,låg-.09),(q*a,y,låg),(q*a*.86,y,låg+.124*(topp-låg)),(0.,y,topp),(0.,y,topp-.13),(q*a*.84,y,låg+.03*(topp-låg))][::-q*e],'Tjära')


def snötäcke(f,S,a,låg,topp):
    """Roll the wind-packed cap over the ridge and curl its broken edge into the pitch."""
    lut = .876*(topp-låg)/(.86*a)
    rng = Random(1507)
    rows = []
    for j in range(115):
        y = -.099+(L+.198)*j/114
        lip = min(1.,j*.58,(114-j)*.58)
        row = [f.p(0.,y,topp+.135*lip-.022)]
        for s in (-1,1):
            edge = .616+.057*sin(1.26*y+s)+.027*sin(4.4*y)+rng.uniform(-.014,.014)
            for at,reach,w in ((1.62,.089,.49),(3.82,.115,.48),(6.87,.094,.73),(9.14,-.061,.85)):
                edge += reach*exp(-((at-y)/w)**2)
            width = a*edge
            thick = lip*(.225+.044*sin(y*2.3)+rng.uniform(-.008,.008))
            for u,r in ((.05,.8),(.32,1.),(.73,.93),(.92,1.),(.994,.78),(1.,.46),(.993,0.)):
                x = width*u
                p = f.p(s*x,y,topp-lut*x+r*thick-.03)
                if s<0:
                    row.insert(0,p)
                else:
                    row.append(p)
        rows.append(row)
        if 1. < y < 6.99 and rng.random() < .23:
            f.tube((-a,y,låg-.034),(-a,y,låg-rng.uniform(.16,.32)),.038,'Taksnö',.004,n=5)
    S.nät(rows)


def kyrkan(rng):
    """A hall of mixed stone under a steep shingle roof, with brick gables and a sacristy on its north side."""
    f = Frame('Kyrkan',*kyrka,mark(*kyrka)-.02,45.)
    S = Mjuk('Kyrkan • snö')
    a = W*.5
    lut = (hr-hv)/a
    # The west front: a stepped brick portal below a gable with whitewashed niches.
    port = båge(0.,-.34,1.12,2.14,1.2,7)
    mur(f,[(-a,-.4),(a,-.4),(a,hv),(-a,hv)],[(port,.13,None,'Kyrktegel'),(båge(-1.5,1.1,.4,1.1,1.2),.13,'Glasgrund','Kyrktegel'),(båge(1.5,1.1,.4,1.1,1.2),.13,'Glasgrund','Kyrktegel')],'Kyrksten')
    for x in (-1.5,1.5):
        kyrkfönster(f,x,1.1,.4,1.1)
    inre = båge(0.,-.34,.9,1.98,1.2,7)
    f.face([(p,.13,q) for p,q in port],'Kyrktegel')
    f.face([(p,.12,q) for p,q in inre],'Glasgrund')
    for q in (-1,1):
        flat(f,q*.2,.105,.56,.36,1.12,'Dörr brun')
        for z in (.28,.86):
            flat(f,q*.2,.098,z,.3,.035,'Smide')
    f.box(0.,-.2,.03,1.5,.5,.12,'Granit')
    nischer = []
    for i in range(-3,4):
        x = i*.55
        topp = hr-.66-abs(x)*lut*1.02
        nischer.append((båge(x,hv+.32,.31,max(.42,topp-hv-.32),1.25),.07,'Kalk','Kyrktegel'))
    for x in (-.27,.27):
        nischer.append((båge(x,hr-1.02,.12,.2,1.),.06,'Kalk','Kyrktegel'))
    mur(f,[(-a,hv),(a,hv),(0.,hr)],nischer[:7],'Kyrktegel')
    f.box(0.,-.03,hv+.06,W+.02,.1,.1,'Kyrktegel')
    # Plain walls behind.
    f.face([(a,L,-.4),(-a,L,-.4),(-a,L,hv),(a,L,hv)],'Kyrksten')
    f.face([(a,L,hv),(-a,L,hv),(0.,L,hr)],'Kyrktegel')
    f.face([(a,0.,-.4),(a,L,-.4),(a,L,hv),(a,0.,hv)],'Kyrksten')
    # The north wall. Its x axis runs from the east end to the west front.
    n = f.child(-a,L*.5,0.,-90.)
    lägen = 4.1,2.35,.6,-1.1
    mur(n,[(-L*.5,-.4),(L*.5,-.4),(L*.5,hv),(-L*.5,hv)],[(båge(u,.85,.56,1.4,1.2),.13,'Glasgrund','Kyrktegel') for u in lägen],'Kyrksten')
    for u in lägen:
        kyrkfönster(n,u,.85,.56,1.4)
    ut, k = .17, lut
    spåntak(f,a+ut,-.1,L+.1,hv-k*ut*.55,hr+.03)
    snötäcke(f,S,a+ut,hv-k*ut*.55,hr+.03)
    # The sacristy near the east end shows its own brick gable.
    g = n.child(-2.75,-1.9,0.,0.)
    b, h1, h2 = 1.28, 1.7, 3.55
    mur(g,[(-b,-.4),(b,-.4),(b,h1),(-b,h1)],[(båge(0.,.62,.42,.86,1.2),.1,'Glasgrund','Kyrktegel')],'Kyrksten')
    kyrkfönster(g,0.,.62,.42,.86)
    mur(g,[(-b,h1),(b,h1),(0.,h2)],[(båge(x,h1+.2,.24,z,1.25),.06,'Kalk','Kyrktegel') for x,z in ((-.58,.5),(0.,1.05),(.58,.5))],'Kyrktegel')
    for q in (-1,1):
        g.face([(q*b,0.,-.4),(q*b,1.95,-.4),(q*b,1.95,h1),(q*b,0.,h1)][::q],'Kyrksten')
    spåntak(g,b+.13,-.08,2.6,h1-.1,h2+.03)
    # Snow that held on: along the eaves, on the ridge and round the foot of the walls.
    def takfot(y0, y1):
        låg, topp, e = hv-k*ut*.55, hr+.03, a+ut
        def eav(u, r, t):
            q = r/hypot(1.,lut)
            return f.p(-e+q,y0+(y1-y0)*u,float(np.interp(e-q,(0.,.86*e,e),(topp,låg+.124*(topp-låg),låg)))+t)
        return eav
    for y0,y1,b_ in ((-.05,2.9,.34),(3.1,4.3,.22),(4.5,6.9,.36)):
        snökant(S,takfot(y0,y1),max(6,round((y1-y0)*7)),rng,b_,.07)
    S.sträng(g,(0.,-.05,h2-.02),(0.,1.6,h2-.02),.13,.08,rng,.4)
    foten = [f.p(x,y,0.) for x,y in ((-a,0.),(-a,.6),(-a,1.6),(-a,2.8),(-a,4.),(-a,5.2),(-a,6.4),(-a,7.1))]
    for u0,u1 in ((-1.3,5.35),(-5.35,-4.2)):
        S.sträng(n,(u0,-.14,-.03),(u1,-.14,-.03),.34,.2,rng,.55)
    for x0,x1 in ((-2.4,-.75),(.75,2.4)):
        S.sträng(f,(x0,-.12,-.03),(x1,-.12,-.03),.32,.17,rng,.5)
    S.sträng(g,(-1.4,-.12,-.03),(1.4,-.12,-.03),.3,.18,rng,.5)
    f.light('Kyrkport',(0.,-1.1,1.5),16.,.12,'ffc27c')
    julkrans(f,0.,2.2,.366)
    for s in (-1,1):
        f.light('Gavel',(s*1.56,-1.74,.37),43.,.91,'ffc688',(s*.78,0.,3.64))
    for u in (-.27,1.47,3.23,4.96):
        n.light('Kyrksten',(u,-.83,.28),16.,.46,'ffb563',(u,0.,1.9))
    tomter.reserve(*lokal(f,0.,L*.5),W+1.,L+1.,pi/4,fixed=True)


def lokal(f, x, d):
    """Where a point of a frame lies on the plan."""
    p = f.p(x,d,0.)
    return C*p.x-S_*p.y, S_*p.x+C*p.y


def klocktornet(rng):
    """The detached belfry: rendered masonry in three stages below a timber top clad in metal."""
    f = Frame('Klocktornet',*torn,mark(*torn)-.02,45.)
    S = Mjuk('Klocktornet • snö')
    ring(f,[(-.4,1.36),(.3,1.36),(.38,1.28)],'Granit')
    # (foot, top, half width, openings on every side as (x, z, width, height))
    for z0,z1,r,hål in ((.38,3.,1.2,((0.,1.68,.42,.9),)),(3.25,5.4,1.1,((0.,3.74,.44,1.06),)),(5.65,7.6,1.01,((-.36,5.97,.46,1.22),(.36,5.97,.46,1.22)))):
        for i,(x,y,turn) in enumerate(((0.,-r,0.),(-r,0.,-90.),(r,0.,90.),(0.,r,180.))):
            g = f.child(x,y,0.,turn)
            if i > 1:
                g.face([(-r,0.,z0),(r,0.,z0),(r,0.,z1),(-r,0.,z1)],'Kalkputs')
                continue
            öppna = hål if i or z0 > .5 else ((0.,.38,.62,1.3),)
            mur(g,[(-r,z0),(r,z0),(r,z1),(-r,z1)],[(båge(u,z,b,h,1.,6),.1,'Glasgrund','Kalkputs') for u,z,b,h in öppna],'Kalkputs')
            for u,z,b,h in öppna:
                if z < .5:
                    flat(g,u,.085,z+.5*h*.86,b-.1,h*.84,'Dörr brun')
                    continue
                # Louvres in front of the bells, plain shutters below.
                m = round(h/.13)
                for j in range(m):
                    zz = z+.05+(h-.24)*(j+.5)/m
                    g.face([(u-b*.46,.03,zz-.045),(u+b*.46,.03,zz-.045),(u+b*.46,.085,zz+.04),(u-b*.46,.085,zz+.04)],'Lamell')
            for u in (-r+.13,r-.13):
                g.box(u,-.02,(z0+z1)*.5,.2,.05,z1-z0-.04,'Kalkputs')
        ring(f,[(z1,r+.02),(z1+.07,r+.13),(z1+.17,r+.15),(z1+.25,r-.04)],'Kalkputs')
    # The timber top: a skirt roof, a lantern with eight openings, a small bell roof and its cross.
    z = 7.82
    ring(f,[(z,1.02),(z+.02,1.3),(z+.1,1.3),(z+.22,1.12),(z+.48,.86),(z+.8,.7)],'Plåt')
    ring(f,[(z+.8,.6),(z+1.54,.57)],'Plåt',8)
    for i in range(8):
        g = f.child(0.,0.,0.,45.*i+22.5*0.)
        g.face([(p,-.63+.0,q) for p,q in båge(0.,z+.92,.26,.52,1.,5)],'Lamell')
    ring(f,[(z+1.54,.6),(z+1.58,.76),(z+1.66,.77),(z+1.75,.68),(z+1.99,.5),(z+2.16,.27),(z+2.29,.1),(z+2.44,.05)],'Plåt',8)
    f.lump(0.,0.,z+2.5,.075,.075,.075,'Mässing',n=8,bands=4)
    f.box(0.,0.,z+2.72,.035,.035,.36,'Smide')
    f.box(0.,0.,z+2.77,.18,.034,.034,'Smide')
    for x,y,turn in ((0.,-1.36,0.),(-1.36,0.,-90.)):
        g = f.child(x,y,0.,turn)
        S.sträng(g,(-1.3,-.12,-.05),(-.5,-.12,-.05),.3,.2,rng,.4)
        S.sträng(g,(.5,-.12,-.05),(1.3,-.12,-.05),.3,.2,rng,.4)
    for turn in (0.,-90.,90.):
        g = f.child(0.,0.,0.,turn)
        def eav(u, r, t):
            q = 1.3-.8*r
            return g.p((1.-2.*u)*q,-q,float(np.interp(q,(.7,.86,1.12,1.3),(z+.8,z+.48,z+.22,z+.1)))+t)
        snökant(S,eav,22,rng,.2)
    ring(f,[(z+.79,.72),(z+.84,.7),(z+.87,.6)],'Taksnö')
    f.light('Klocktorn',(.2,-2.7,.4),38.,.69,'ffc88a',(0.,-1.,5.4))
    f.light('Klocktorn',(-2.7,.2,.4),29.,.66,'ffc88a',(-1.,0.,5.4))
    tomter.reserve(*torn,3.6,3.6,pi/4,fixed=True)


# --- Trees ---------------------------------------------------------------------------------------------

def rimbjörk(f, h, rng, namn='byn', kvistar=4, blad_=6):
    """A birch in hoarfrost: a pale stem, rising limbs, and thin white twigs that hang from them."""
    lut, r0 = rng.uniform(-.05,.05)*h, .015*h+.012
    f.tube((0.,0.,-.12),(lut,0.,.5*h),r0,'Näver',.62*r0,n=6)
    f.tube((lut,0.,.5*h),(1.4*lut,.02*h,.93*h),.6*r0,'Kvist',.14*r0,n=5)
    krona = f.child(name='Birch canopy • '+namn)
    först = len(krona.parts.faces)
    grenar = [((1.1*lut,0.,.62*h),(1.4*lut,.02*h,.97*h),rng.random()*6.)]
    for i in range(9):
        t = i/8
        a = 2.39996*i+rng.random()*.6
        z = (.27+.52*t)*h
        r, upp = h*rng.uniform(.2,.27)*(1.-.5*t), h*rng.uniform(.17,.26)
        x = lut*min(1.4,z/h*1.8)
        p, q = (x,0.,z), (x+r*cos(a),r*sin(a),z+upp)
        f.tube(p,q,.36*r0,'Kvist',.1*r0,n=4)
        grenar.append((p,q,a))
    bredd = h*(.0046 if blad_ > 9 else .0062 if blad_ > 5 else .0105)
    for p,q,a in grenar:
        for j in range(kvistar):
            t = .28+.74*(j+rng.random()*.6)/kvistar
            x, y, z = (u+(v-u)*t for u,v in zip(p,q))
            v = a+(-1)**j*rng.uniform(.2,1.1)
            l = h*rng.uniform(.08,.16)
            ut = x+l*cos(v), y+l*sin(v), z+h*rng.uniform(-.01,.06)
            leaf(krona,(x,y,z),l*1.02,bredd*1.2,v,ut[2]-z,'Rimfrost %d'%rng.choice((1,2,3)))
            for k in range(blad_):
                u = rng.uniform(.05,1.05)
                x_, y_, z_ = x+(ut[0]-x)*u, y+(ut[1]-y)*u, z+(ut[2]-z)*u
                ton = 2.2+3.2*(z_/h-.35)+rng.uniform(-.8,1.6)
                häng = rng.random() < .62
                leaf(krona,(x_,y_,z_),h*(rng.uniform(.03,.07) if häng else rng.uniform(.06,.11)),bredd*rng.uniform(.8,1.3),v+rng.uniform(-1.2,1.2),h*(rng.uniform(-.13,-.06) if häng else rng.uniform(-.03,.05)),'Rimfrost %d'%min(6,max(1,round(ton))))
    krona.finish_crown(först)


def snögran(f, h, rng, namn='byn', bredd=.24, varv=8):
    """A spruce whose boughs hang under their snow."""
    f.tube((0.,0.,-.1),(0.,0.,.2*h),.022*h,'Bark',n=5)
    krona = f.child(name='Evergreen canopy • '+namn)
    först = len(krona.parts.faces)
    fas = rng.random()*6.
    kon = [(.17*bredd/.24*h*cos(k*pi/3),.17*bredd/.24*h*sin(k*pi/3),.1*h) for k in range(6)]
    for k in range(6):
        krona.face([kon[k],kon[(k+1)%6],(0.,0.,.97*h)],'Granris 0')
    for i in range(varv):
        t = i/varv
        z, r = h*(.13+.8*t), bredd*h*(1.-t)**.9+.02*h
        n = max(5,round(11-6*t))
        for k in range(n):
            a = fas+.55*i+2*pi*k/n+rng.uniform(-.12,.12)
            l, fall, b = r*rng.uniform(.84,1.14), h*.105*(1.-.6*t)*rng.uniform(.7,1.2), pi*r/n*rng.uniform(.95,1.25)
            ca, sa = cos(a), sin(a)
            def kvist(u, v, w):
                return u*ca-v*sa, u*sa+v*ca, w
            krona.face([kvist(0.,0.,z+.03*h),kvist(.62*l,-b,z-.45*fall),kvist(l,0.,z-fall),kvist(.62*l,b,z-.45*fall)],'Granris %d'%rng.choice((0,1,1,2)))
            if rng.random() < .9:
                krona.face([kvist(.12*l,0.,z+.036*h),kvist(.62*l,-.74*b,z-.42*fall+.016*h),kvist(.93*l,0.,z-.88*fall+.02*h),kvist(.62*l,.74*b,z-.42*fall+.016*h)],'Rimfrost %d'%rng.choice((3,4,4,5,5,6)))
    krona.finish_crown(först)


def snökant(S, punkt, n, rng, djup=.2, tjock=.055):
    """Snow that slid down to the eaves of a steep roof. punkt(u, r, t) is the point u (0 to 1) along them, r up the slope and t above it."""
    fas, rader = rng.random()*6., []
    for i in range(n+1):
        u = i/n
        r = max(.03,djup*(.62+.42*sin(.61*i+fas)+.34*sin(1.37*i+2.*fas))+rng.uniform(-.03,.03)*djup*5)*min(1.,.25+min(i,n-i)*.4)
        t = tjock*min(1.,.4+r/djup)
        rader.append([punkt(u,*q) for q in ((-.012,-.06),(-.03,.4*t),(.02,t),(.5*r+.02,.85*t),(r+.03,-.004))])
    S.nät(rader)


def rygg(S, punkter, bredd, h, rng, ojämn=0.):
    """A rounded bolster of snow along a line of (x, d, z)."""
    rader, fas = [], rng.random()*6.
    n = len(punkter)
    for i,(x,d,z_) in enumerate(punkter):
        (a,b,_), (c,e,_) = punkter[max(0,i-1)], punkter[min(n-1,i+1)]
        l = hypot(c-a,e-b)
        nx, nd = (e-b)/l, -(c-a)/l
        k = (.45 if i in (0,n-1) else 1.)*rng.uniform(.82,1.2)*(1.+ojämn*(sin(.83*i+fas)+.7*sin(.37*i+2.*fas)))
        rader.append([xyz(x+nx*u*bredd,d+nd*u*bredd,z_+v*h*k) for u,v in ((.52,-.12),(.57,.4),(.34,.92),(0.,1.05),(-.34,.92),(-.57,.4),(-.52,-.12))])
    S.nät(rader)


def bogårdsmur(rng):
    """The low stone wall of the churchyard with its gate, crosses under snow, frosted birches and people on their way to church."""
    f, S = Frame('Kyrkogården • mur'), Mjuk('Kyrkogården • snö')
    tomter.reserve(*släden,2.6,1.,fixed=True)
    hörn = kyrkogård[3:]+kyrkogård[:3]
    # It starts and ends at the gate, where the lane comes up from the village.
    x, d = hörn[0]
    linje = [(x+.62,d-.12)]+hörn[1:]+[(x-.62,d+.2)]
    w = bd._walk(linje,.5)
    t = .15
    rad = [[xyz(a+q*t*ud,b-q*t*ux,mark(a,b)+z) for q,z in ((1,-.3),(1,.36),(-1,.36),(-1,-.3))] for a,b,ux,ud in w]
    p = f.parts
    for r,q in zip(rad,rad[1:]):
        for i in range(3):
            p.face([r[i],q[i],q[i+1],r[i+1]],'Mursten')
    for r,v in ((rad[0],1),(rad[-1],-1)):
        p.face(r[::v],'Mursten')
    rygg(S,[(a,b,mark(a,b)+.35) for a,b,_,_ in w],.36,.12,rng,.2)
    rygg(S,[(a+.3*ud,b-.3*ux,mark(a,b)-.06) for a,b,ux,ud in w],.66,.19,rng,.42)
    for e in (-1,1):
        a, b = x+e*.58, d+(-.1 if e > 0 else .18)
        z = mark(a,b)
        f.box(a,b,z+.36,.24,.24,.8,'Mursten')
        S.kulle(f,a,b,z+.755,.17,.17,.15,rng,8,3)
        g = f.child(a-e*.12,b+.02,z,90.-e*24.)
        for zz in (.16,.44):
            g.box(.24,0.,zz,.46,.03,.05,'Vit')
        for i in range(4):
            g.box(.06+.12*i,-.02,.31,.05,.02,.46,'Vit')
    # Iron crosses and low stones, each with its cap of snow.
    antal = 0
    for _ in range(900):
        a, b = rng.uniform(-9.5,9.5), rng.uniform(-8.5,10.)
        if not inne((a,b),kyrkogård) or not tomter.fits(a,b,.5,.4) or väg(a,b) < .25 or min(bd._apart(linje,a,b)[0],9.) < .6:
            continue
        tomter.reserve(a,b,.42,.36)
        g = f.child(a,b,mark(a,b),45.+rng.uniform(-8.,8.),'Kyrkogården • vårdar')
        if rng.random() < .55:
            g.box(0.,0.,.19,.035,.03,.42,'Smide')
            g.box(0.,-.002,.29,.2,.026,.035,'Smide')
            S.kulle(g,0.,0.,.4,.045,.04,.04,rng,6,2)
        else:
            h = rng.uniform(.18,.3)
            g.box(0.,0.,h*.5,.24,.09,h,rng.choice(('Granit','Grått trä')))
            S.kulle(g,0.,0.,h-.005,.15,.075,.07,rng,7,2)
        antal += 1
        if antal > 34:
            break
    for a,b,h in ((-8.5,-1.8,2.7),(-6.1,-5.1,2.3),(9.7,-5.2,2.7),(10.4,.6,3.),(8.6,6.6,3.2),(3.2,10.,3.5),(-3.6,11.8,3.4),(-9.8,8.2,3.2),(-10.6,3.2,3.),(9.,-8.2,2.2)):
        rimbjörk(Frame('Träd • stammar',a,b,mark(a,b),rng.uniform(0.,360.)),h,rng,'kyrkogården',5,6)


# --- Everyday life --------------------------------------------------------------------------------------

def vedtrave(S, f, b, h, s, rng):
    """Split logs stacked against a wall, b long and h high, under their own roof of snow."""
    djup, r = .32*s, .058*s
    block(f,-b*.5,b*.5,-djup+.03*s,-.012*s,-.12*s,h,'Bark')
    n = max(2,int(b/(2*r)))
    r = b/(2*n)
    for j in range(int(h/(1.76*r))):
        for i in range(n-(j%2)):
            x, z, q, fas = -b*.5+r*(1+2*i+(j%2)), r*.9+1.76*r*j, r*rng.uniform(.86,1.02), rng.random()
            y = -djup-rng.uniform(-.004,.02)*s
            f.face([(x+q*cos(fas+k*pi/3),y,z+q*sin(fas+k*pi/3)) for k in range(6)],rng.choice(('Ved','Ved','Ved ljus','Ved mörk')))
    for q in (-1,1):
        f.box(q*(b*.5+.03*s),-djup*.5,h*.5,.05*s,.05*s,h+.2*s,'Grått trä')
    S.sträng(f,(-b*.5-.02*s,-djup*.52,h-.01*s),(b*.5+.02*s,-djup*.52,h-.01*s),djup*.66,.15*s,rng,.35*s)


def spark(f, k):
    """A kick sledge: long steel runners, a seat in front and a bar to push. It looks along -d."""
    for q in (-1,1):
        f.line([(q*.15*k,.62*k,.015*k),(q*.15*k,-.6*k,.015*k),(q*.15*k,-.74*k,.07*k),(q*.15*k,-.76*k,.16*k)],.014*k,'Smide',4)
        f.tube((q*.15*k,-.1*k,.02*k),(q*.14*k,.02*k,.56*k),.02*k,'Ved mörk',n=4)
        f.tube((q*.15*k,-.5*k,.02*k),(q*.13*k,-.42*k,.27*k),.018*k,'Ved mörk',n=4)
    f.box(0.,-.27*k,.28*k,.3*k,.36*k,.035*k,'Ved')
    f.tube((-.21*k,.02*k,.57*k),(.21*k,.02*k,.57*k),.02*k,'Ved mörk',n=5)
    f.box(0.,.0,.44*k,.27*k,.02*k,.05*k,'Ved')


KAPPOR = 'Röd','Blå','Marin','Senap','Skog','Vinröd','Orange','Turkos','Lila','Ull','Läder'


def folk(f, h, rng, gör='går', kappa=None):
    """Somebody in winter clothes, h tall, who looks along -d."""
    kappa = kappa or rng.choice(KAPPOR)
    byxa, mössa, halsduk = rng.choice(('Marin','Svart','Läder')), rng.choice(('Röd','Ull','Senap','Marin','Vinröd','Turkos')), rng.choice(('Röd','Senap','Ull','Turkos','Vinröd'))
    kjol = gör in ('går','står') and rng.random() < .36
    steg = 0. if gör in ('står','sitter') else rng.choice((-1,1))*(.15 if gör == 'skidor' else .1)
    z0 = 0.
    if gör == 'sitter':
        z0 = -.2*h
        for q in (-1,1):
            f.tube((q*.06*h,-.02*h,.26*h),(q*.07*h,-.24*h,.25*h),.055*h,byxa,n=5)
            f.tube((q*.07*h,-.24*h,.27*h),(q*.07*h,-.27*h,.06*h),.045*h,byxa,n=5)
    else:
        for q in (-1,1):
            f.lump(q*.068*h,(-.03+q*steg)*h,.035*h,.042*h,.085*h,.036*h,'Läder' if byxa != 'Läder' else 'Svart',n=6,bands=2)
            f.tube((q*.068*h,q*steg*h,.05*h),(q*.05*h,0.,.46*h),.043*h,byxa,.056*h,n=5)
    f.tube((0.,0.,(.14 if kjol else .34)*h+(z0 if gör != 'sitter' else z0+.04*h)),(0.,-.012*h,.8*h+z0),(.175 if kjol else .138)*h,kappa,.088*h,n=8)
    f.lump(0.,-.006*h,.775*h+z0,.118*h,.085*h,.06*h,kappa,n=7,bands=3)
    for q in (-1,1):
        a = (q*.115*h,-.01*h,.775*h+z0)
        b = {'skjuter': (q*.12*h,-.26*h,.56*h),'skidor': (q*.17*h,(-.16-1.1*q*steg)*h,.58*h),'sitter': (q*.1*h,-.17*h,.52*h+z0)}.get(gör,(q*.165*h,(-.03-.9*q*steg)*h,.47*h))
        f.tube(a,b,.044*h,kappa,.034*h,n=5)
        f.lump(*b,.034*h,.036*h,.036*h,halsduk,n=5,bands=2)
        if gör == 'skidor':
            f.box(q*.075*h,(-.12+q*steg)*h,.012*h,.05*h,1.16*h,.014*h,'Ved')
            f.tube((q*.075*h,(-.7+q*steg)*h,.014*h),(q*.075*h,(-.8+q*steg)*h,.06*h),.02*h,'Ved',.008*h,n=4)
            f.tube(b,(q*.21*h,b[1]+.24*h,.02*h),.009*h,'Smide',n=4)
    f.tube((0.,-.01*h,.79*h+z0),(0.,-.014*h,.85*h+z0),.072*h,halsduk,.062*h,n=7)
    f.box(.045*h,-.105*h,.7*h+z0,.045*h,.02*h,.17*h,halsduk)
    f.lump(0.,-.02*h,.9*h+z0,.062*h,.068*h,.072*h,'Hud',n=7,bands=4)
    f.lump(0.,-.006*h,.945*h+z0,.073*h,.08*h,.058*h,mössa,n=7,bands=3)
    f.lump(0.,-.002*h,1.012*h+z0,.025*h,.025*h,.025*h,halsduk,n=5,bands=2)


def häst(f, k):
    """A sturdy brown horse in harness. It walks along +x."""
    p, m = 'Hästpäls', 'Svart'
    f.lump(0.,0.,.62*k,.36*k,.165*k,.19*k,p,n=10,bands=6)
    f.lump(-.25*k,0.,.645*k,.2*k,.168*k,.2*k,p,n=9,bands=5)
    f.lump(.25*k,0.,.635*k,.18*k,.15*k,.2*k,p,n=9,bands=5)
    f.tube((.28*k,0.,.68*k),(.55*k,0.,1.04*k),.135*k,p,.08*k,n=8)
    f.lump(.555*k,0.,1.035*k,.085*k,.07*k,.09*k,p,n=8,bands=4)
    f.tube((.56*k,0.,1.04*k),(.77*k,0.,.86*k),.074*k,p,.046*k,n=7)
    f.lump(.775*k,0.,.855*k,.05*k,.045*k,.045*k,m,n=6)
    for q in (-1,1):
        f.tube((.53*k,q*.036*k,1.1*k),(.525*k,q*.045*k,1.2*k),.022*k,p,.006*k,n=4)
        for x,s_ in ((.27*k,1),(-.3*k,-1)):
            fram = .1*k*q*s_
            f.tube((x,q*.085*k,.6*k),(x+.5*fram+.02*k,q*.085*k,.31*k),.075*k,p,.04*k,n=6)
            f.tube((x+.5*fram+.02*k,q*.085*k,.32*k),(x+fram*.7-.02*k,q*.085*k,.07*k),.036*k,p,.028*k,n=6)
            f.tube((x+fram*.7-.02*k,q*.085*k,.08*k),(x+fram*.7,q*.085*k,0.),.035*k,m,.045*k,n=6)
        # Shafts and traces run back to the sleigh.
        f.line([(.4*k,q*.19*k,.56*k),(-.3*k,q*.23*k,.5*k),(-.98*k,q*.21*k,.32*k)],.016*k,'Ved mörk',4)
        f.line([(.54*k,q*.075*k,1.02*k),(.1*k,q*.12*k,.86*k),(-.95*k,q*.08*k,.83*k)],.007*k,'Läder',3)
    for i in range(6):
        x, z = (.3+.047*i)*k, (.86+.05*i)*k
        f.tube((x,0.,z),(x-.06*k,-.075*k,z-.1*k),.034*k,m,.01*k,n=4)
    f.line([(-.43*k,0.,.72*k),(-.53*k,0.,.62*k),(-.55*k,0.,.42*k),(-.53*k,0.,.24*k)],.045*k,m,5)
    f.lump(.3*k,0.,.66*k,.05*k,.19*k,.235*k,'Läder',n=9,bands=4)
    f.lump(.3*k,0.,.9*k,.035*k,.035*k,.04*k,'Mässing',n=6)
    f.lump(-.02*k,0.,.63*k,.035*k,.175*k,.2*k,'Läder',n=9,bands=4)


def släde(f, k, rng):
    """The sleigh behind it, with a driver and two passengers under a fur."""
    for q in (-1,1):
        f.line([(-.98*k,q*.22*k,.4*k),(-1.08*k,q*.22*k,.14*k),(-1.24*k,q*.22*k,.025*k),(-2.4*k,q*.22*k,.025*k)],.022*k,'Smide',5)
        for x in (-1.45,-2.1):
            f.tube((x*k,q*.22*k,.03*k),(x*k,q*.19*k,.2*k),.018*k,'Smide',n=4)
        # The curved side of the tub.
        sida_ = [(-1.16,.2),(-2.26,.2),(-2.36,.4),(-2.44,.8),(-2.32,.84),(-2.16,.58),(-1.95,.5),(-1.5,.48),(-1.28,.56),(-1.1,.74),(-1.02,.7),(-1.06,.4)]
        y = q*.225*k
        f.face([(x*k,y,z*k) for x,z in (sida_[::-1] if q < 0 else sida_)],'Vinröd')
        f.line([(x*k,y+q*.004*k,z*k) for x,z in sida_[3:11]],.016*k,'Mässing',4)
    f.box(-1.7*k,0.,.22*k,1.1*k,.44*k,.05*k,'Vinröd')
    f.beam((-2.24*k,0.,.24*k),(-2.4*k,0.,.82*k),.05*k,.44*k,'Vinröd')
    f.beam((-1.13*k,0.,.24*k),(-1.05*k,0.,.72*k),.04*k,.44*k,'Vinröd')
    f.box(-2.04*k,0.,.42*k,.36*k,.42*k,.06*k,'Läder')
    f.lump(-1.72*k,0.,.5*k,.3*k,.21*k,.13*k,'Ull',rng,n=9,bands=4)
    for x,q,kappa in ((-2.04,-.1,'Skog'),(-2.04,.1,'Röd')):
        folk(f.child(x*k,q*k,.24*k,90.),.86*k,rng,'sitter',kappa)
    f.box(-1.28*k,0.,.5*k,.2*k,.4*k,.05*k,'Läder')
    folk(f.child(-1.28*k,0.,.32*k,90.),.92*k,rng,'sitter','Marin')


def lyktstolpe(S, x, d, s, rng, watt=7.):
    """A black post with a warm lantern under a cap of snow."""
    f = Frame('Gårdar • lyktor',x,d,snö(x,d)[0],rng.uniform(0.,90.))
    h = 1.72*s
    f.tube((0.,0.,-.1*s),(0.,0.,h),.034*s,'Smide',.022*s,n=6)
    f.lump(0.,0.,.1*s,.06*s,.06*s,.08*s,'Smide',n=6)
    ring(f,[(h,.055*s),(h+.03*s,.075*s)],'Smide')
    ring(f,[(h+.03*s,.06*s),(h+.24*s,.085*s)],'Lykta',lock=False)
    for a in (-1,1):
        for b in (-1,1):
            f.tube((a*.062*s,b*.062*s,h+.03*s),(a*.087*s,b*.087*s,h+.24*s),.011*s,'Smide',n=4)
    ring(f,[(h+.235*s,.12*s),(h+.25*s,.12*s),(h+.33*s,.04*s)],'Smide')
    S.kulle(f,0.,0.,h+.262*s,.115*s,.115*s,.13*s,rng,8,3)
    f.light('Lykta',(0.,0.,h-.09*s),watt,.06,'ffbd73')


def snölykta(f, S, s, rng):
    """Balls of snow stacked round a candle."""
    f.lump(0.,0.,.14*s,.07*s,.07*s,.11*s,'Lykta',n=6,bands=3)
    for j,(n,r) in enumerate(((8,.19),(7,.15),(5,.1),(3,.055))):
        for i in range(n):
            a = 2*pi*(i+.5*(j%2))/n
            f.lump(r*s*cos(a),r*s*sin(a),(.05+.1*j)*s,.064*s,.064*s,.06*s,'Taksnö',n=6,bands=4)


def syns(x, d, s):
    """Whether no cottage stands between the ground at (x, d) and the viewer."""
    n = hypot(x,185.+d)
    return all(tomter.fits(x-t*s*x/n,d-t*s*(185.+d)/n,.1,.1) for t in (.5,.9,1.3,1.7,2.1,2.6,3.1,3.7,4.3,5.))


def gärdsgård(S, f, b, s, rng):
    """A roundpole fence: pairs of stakes, with split rails leaning between them."""
    n = max(2,round(b/(.62*s)))
    for i in range(n+1):
        x = -b*.5+b*i/n
        for y in (-.05,.05):
            f.tube((x,y*s,-.12*s),(x+rng.uniform(-.02,.02)*s,y*s,rng.uniform(.74,.9)*s),.02*s,'Grått trä',.014*s,n=4)
    for i in range(-1,n+1):
        x0, x1 = -b*.5+b*i/n, -b*.5+b*(i+2.1)/n
        a, c = max(0.,(-b*.5-x0)/(x1-x0)), min(1.,(b*.5-x0)/(x1-x0))
        f.tube((x0+(x1-x0)*a,0.,(.06+.62*a)*s),(x0+(x1-x0)*c,0.,(.06+.62*c)*s),.026*s,rng.choice(('Grått trä','Plank')),.02*s,n=4)
    f.tube((-b*.5,0.,.64*s),(b*.5,0.,.66*s),.024*s,'Grått trä',n=4)
    S.sträng(f,(-b*.5,0.,.66*s),(b*.5,0.,.68*s),.05*s,.06*s,rng,.3*s)


def gårdarna(rng):
    """What stands about between the cottages: wood, kick sledges, fences, lanterns, lamplight on the snow."""
    f, S = Frame('Gårdar • ved'), Mjuk('Gårdar • snö')
    travar = sparkar = 0
    for p in sorted(stugor,key=lambda p: p['d']):
        x, d, w, l, s, turn = (p[k] for k in ('x','d','w','l','s','turn'))
        if abs(x) > lens.reach(d)+1.:
            continue
        hus = f.child(x,d,p['z'],degrees(turn))
        for var,b in rng.sample((('f',w),('h',l),('v',l)),3):
            g = sida(hus,w,l,var)
            a = turn+{'f':0.,'h':pi/2,'v':-pi/2}[var]
            if cos(a) < -.2:
                continue
            if var != p['dörr'] and travar < 40:
                t = b*rng.uniform(.42,.72)
                q = rng.uniform(-.5,.5)*(b*.9-t)
                cx, cd = lokal(g,q,-.24*s)
                if syns(*lokal(g,q,-.5*s),s) and väg(cx,cd) > .1*s and tomter.reserve(cx,cd,t+.1*s,.4*s,a):
                    vedtrave(S,g.child(q,-.02*s,0.,0.),t,rng.uniform(.42,.62)*s,s,rng)
                    travar += 1
                    break
            elif var == p['dörr'] and sparkar < 24:
                q = rng.choice((-1,1))*.3*b
                cx, cd = lokal(g,q,-.62*s)
                if syns(*lokal(g,q,-1.1*s),s) and tomter.reserve(cx,cd,.4*s,1.2*s,a):
                    e = Frame('Gårdar • sparkar',cx,cd,snö(cx,cd)[0]+.02*s,degrees(a)+rng.choice((-14.,-6.,9.,170.)))
                    spark(e,.92*s)
                    sparkar += 1
    stolpar = 0
    for namn,start,steg in (('kyrkgatan',6,15),('västra',9,17),('östra',12,17),('tvär2',17,21),('tvär3',12,19),('tvär4',15,18),('tvär1',14,22),('ringen',8,13)):
        for i in range(start,len(spår[namn])-1,steg):
            x, d, ux, ud = spår[namn][i]
            s = mått(d)
            if d < -62. or abs(x) > lens.reach(d)-.3 or stolpar > 27:
                continue
            for q in rng.sample((-1,1),2):
                e = .5*gator[namn][1]*s+.13*s
                a, b = x-q*ud*e, d+q*ux*e
                if väg(a,b) > .02*s and tomter.reserve(a,b,.16*s,.16*s):
                    lyktstolpe(S,a,b,s,rng,24.*s)
                    stolpar += 1
                    break
    staket = 0
    for _ in range(1500):
        d = rng.uniform(-60.,-16.)
        x, s = rng.uniform(-1.,1.)*lens.reach(d), mått(d)
        e = np.hypot(_väg[:,0]-x,_väg[:,1]-d)
        k = int(e.argmin())
        a, b = atan2(_väg[k,3],_väg[k,2]), rng.choice((1.3,1.9,2.5))*s
        if .16*s < väg(x,d) < .5*s and syns(x,d,s) and tomter.reserve(x,d,b+.1*s,.24*s,a):
            gärdsgård(S,Frame('Gårdar • gärdsgårdar',x,d,snö(x,d)[0],degrees(a)),b,s,rng)
            staket += 1
            if staket > 13:
                break
    # Light from the windows and doors falls on the snow outside.
    ljuspunkter = 0
    for p in rng.sample(stugor,len(stugor)):
        x, d, s = p['x'], p['d'], p['s']
        if not -63. < d < -9. or abs(x) > lens.reach(d)-.5 or ljuspunkter > 53:
            continue
        for var,u in p['ljusa']:
            g = sida(f.child(x,d,p['z'],degrees(p['turn'])),p['w'],p['l'],var)
            if syns(*lokal(g,u,-.6*s),s):
                g.light('Fönster',(u,-.1*s,.56*p['h']),9.*s,.3*s,'ffb163',(u,-1.1*s,0.))
                ljuspunkter += 1
                break
    print('VED',travar,'SPARK',sparkar,'STOLPAR',stolpar,'STAKET',staket,'LJUS',ljuspunkter,flush=True)


def på_väg(namn, d, sida_=0.):
    """The point of a lane at depth d, sida_ lane widths to the right of its middle, and the bearing of the lane."""
    x, d, ux, ud = min(spår[namn],key=lambda p: abs(p[1]-d))
    e = sida_*gator[namn][1]*mått(d)
    return x+e*ud, d-e*ux, degrees(atan2(ux,-ud))


def livet(rng):
    """People on their way to church, on skis and with kick sledges, and the horse sleigh."""
    def person(x, d, a, gör='går', k=1., **o):
        s = mått(d)
        folk(Frame('Folk',x,d,snö(x,d)[0]+.012*s,a),rng.uniform(.88,.98)*s*k,rng,gör,**o)
    x, d = släden
    s = mått(d)
    e = Frame('Häst och släde',x,d,snö(x,d)[0]+.01,186.)
    häst(e.child(.95*s,0.,0.,0.),s)
    släde(e.child(.95*s,0.,0.,0.),s,rng)
    # Before the church.
    for x,d,a,gör,k in ((1.75,-1.75,140.,'går',1.),(2.1,-2.,136.,'går',1.),(1.15,-4.4,172.,'går',1.),(.75,-4.6,170.,'går',.66),(3.3,-2.5,-70.,'står',1.),(3.65,-2.3,100.,'står',1.),(.95,-6.6,176.,'går',1.),
                        (1.35,-6.9,180.,'går',1.),(.1,-3.2,70.,'står',1.),(7.25,-8.75,40.,'står',1.),(-3.4,-4.6,30.,'går',1.),(4.,-9.,96.,'går',1.),(2.1,-4.7,150.,'står',1.)):
        person(x,d,a,gör,k)
    # In the lanes: (lane, depth, sideways, direction, what, size).
    for namn,d,q,håll,gör,k in (('kyrkgatan',-12.4,.1,0.,'går',1.),('kyrkgatan',-13.,-.2,0.,'går',1.),('kyrkgatan',-13.1,.05,0.,'går',.62),('kyrkgatan',-17.,.2,180.,'går',1.),('kyrkgatan',-21.,-.15,0.,'går',1.),('kyrkgatan',-21.4,.15,0.,'går',1.),
                               ('kyrkgatan',-28.,.1,180.,'skidor',1.),('kyrkgatan',-35.4,-.15,0.,'går',1.),('kyrkgatan',-35.8,.2,0.,'går',1.),('kyrkgatan',-43.,.05,180.,'skidor',1.),('kyrkgatan',-46.5,.24,180.,'skidor',1.),('kyrkgatan',-54.6,.2,0.,'går',1.),('kyrkgatan',-55.,-.12,0.,'går',.64),
                               ('västra',-52.,.1,0.,'skidor',1.),('västra',-47.,-.2,180.,'går',1.),('västra',-38.,.1,0.,'går',1.),('västra',-38.3,-.2,0.,'går',1.),('västra',-27.,.05,180.,'skidor',1.),('västra',-17.,.1,0.,'går',1.),('västra',-9.,0.,180.,'går',1.),
                               ('östra',-56.,.15,0.,'går',1.),('östra',-50.,-.1,180.,'skidor',1.),('östra',-40.,.1,0.,'går',1.),('östra',-40.4,-.2,0.,'går',1.),('östra',-29.,.1,180.,'går',1.),('östra',-20.,0.,0.,'skidor',1.),('östra',-12.,.1,0.,'går',1.),('östra',-5.,0.,180.,'går',1.)):
        x, d, a = på_väg(namn,d,q)
        person(x,d,a+håll,gör,k)
    # Kick sledges on the move, one with a child on the seat.
    for namn,d,håll,barn in (('kyrkgatan',-24.6,180.,True),('kyrkgatan',-50.6,0.,True),('västra',-33.,180.,False),('östra',-34.,0.,True),('kyrkgatan',-15.2,0.,False)):
        x, d, a = på_väg(namn,d,-.12)
        s = mått(d)
        f = Frame('Folk',x,d,snö(x,d)[0]+.012*s,a+håll)
        spark(f,.95*s)
        folk(f.child(0.,.3*s),.94*s,rng,'skjuter')
        if barn:
            folk(f.child(0.,-.2*s,.09*s),.6*s,rng,'sitter')


def skorstensrök():
    """Thin smoke over a few hearths, as (u, v, height) of the chimney that is wanted."""
    kvar = [p for p in stugor if p.get('rök') is not None]
    for i,(u,v,h) in enumerate(((-11.6,.66,3.),(-6.9,.77,2.5),(6.2,.74,2.4),(11.6,.63,2.8),(15.6,.8,3.),(-15.8,.79,3.))):
        def fel(p):
            q = p['rök']
            x, d = C*q.x-S_*q.y, S_*q.x+C*q.y
            a = lens.see(x,d,q.z)
            return hypot(a[0]-u,48.28*(a[1]-v))
        p = min(kvar,key=fel)
        kvar.remove(p)
        q = p['rök']
        bd.plume('Skorstensrök %d'%(i+1),C*q.x-S_*q.y,S_*q.x+C*q.y,q.z,h,mouth=.1*p['s'],lean=.36,wide=.12,haze=.04,seed=20+3*i,paint=False)


def planterat(rng):
    """Birches and spruces where the cottages leave room."""
    antal = 0
    for _ in range(5000):
        d = rng.uniform(-64.,-10.)
        x = rng.uniform(-1.,1.)*(lens.reach(d)+1.)
        s = mått(d)
        if not tomter.fits(x,d,.55*s,.55*s) or väg(x,d) < .22*s or inne((x,d),kyrkogård):
            continue
        tomter.reserve(x,d,.5*s,.5*s)
        f = Frame('Träd • stammar',x,d,mark(x,d),rng.uniform(0.,360.))
        if rng.random() < .3:
            snögran(f,rng.uniform(2.6,4.)*s,rng,'gårdar')
        else:
            rimbjörk(f,rng.uniform(2.8,4.4)*s,rng,'gårdar',*((7,11) if d < -36. else (5,6)))
        antal += 1
        if antal > 105:
            break
    print('TRÄD',antal,flush=True)


# --- Behind the church ---------------------------------------------------------------------------------

luft = 10.,.02,82.,.4


def djup(v):
    """Depth at which the land behind the church stands at v in the frame."""
    nära, bort = 10., 82.
    for _ in range(40):
        d = .5*(nära+bort)
        nära, bort = (d,bort) if lens.see(0.,d,bakmark(d))[1] > v else (nära,d)
    return d


def läge(u, v):
    d = djup(v)
    return u/lens.scale(d,bakmark(d)), d


# Gammelstadsviken as it appears in the picture, (u, v).
viken = [(-27.,.4465),(-20.,.4445),(-15.,.4385),(-11.,.4365),(-7.6,.4305),(-4.,.4285),(-1.4,.4235),(.4,.4175),(.7,.4125),(-1.6,.4075),(-6.,.4062),(-11.,.4035),(-17.,.4042),(-22.,.4028),(-27.,.4035)]
_vik = [(u,v*48.28) for u,v in viken]


def strand(u, v):
    """Distance from the shore in frame metres, negative on the ice."""
    p = u, v*48.28
    r = min(bd._apart([a,b],*p)[0] for a,b in zip(_vik,_vik[1:]+_vik[:1]))
    return -r if inne(p,_vik) else r


def fjärrmark():
    """Snowy fields and the frozen bay, in one sheet whose shore the shader draws."""
    n, m = 210, 96
    ds = [9.85]+[djup(.5292-(.5292-.3946)*j/m) for j in range(m)]+[81.6]
    pts, kant = [], []
    for i in range(n+1):
        for j,d in enumerate(ds):
            x = (i/n*2-1)*(lens.reach(d)+2.)
            z = mark(x,d)-(.04 if j == 0 else 0.)
            pts.append(xyz(x,d,z))
            u, v = lens.see(x,d,bakmark(d))
            kant.append(strand(u,v) if v < .46 else 9.)
    k = len(ds)
    ob = mesh('Shore',pts,[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(n) for j in range(k-1)],'Vinterland',True)
    ob.data.attributes.new('Strand','FLOAT','POINT').data.foreach_set('value',np.array(kant,np.float32))


def vinterland():
    mat = surface('Vinterland','e0e6f0',.7)
    g = bd._Graph(mat)
    a = g.node('Attribute')
    a.attribute_name = 'Strand'
    kant = g.math('ADD',a.outputs['Fac'],g.math('MULTIPLY',g.math('SUBTRACT',g.noise(.9,4.),.5),.22))
    is_ = g.node('MapRange',kant,-.02,.02,1.,0.).outputs[0]
    snö = g.blend(g.node('MapRange',g.noise(.32,4.,(.5,1.,1.)),.32,.68,0.,1.).outputs[0],color('c3cfe1'),color('e6ebf4'))
    isen = g.blend(g.node('MapRange',g.noise(.3,4.,(.35,1.,1.)),.36,.64,0.,1.).outputs[0],color('b3c6db'),color('dde6f1'))
    ton = g.blend(is_,snö,isen)
    vass = g.math('MULTIPLY',g.node('MapRange',kant,.0,.05,0.,1.).outputs[0],g.node('MapRange',kant,.09,.2,1.,0.).outputs[0])
    vass = g.math('MULTIPLY',vass,g.node('MapRange',g.noise(1.3,3.),.44,.6,0.,.75).outputs[0])
    g.set(g.bs.inputs['Base Color'],g.blend(vass,ton,color('a98f68')))
    dygn('Vinterland',ljus)
    bd._fade(mat,luft,.1)


def hazad(tone, **k):
    return bd._matter(tone,luft,.1,**k)


class Fjärrhus:
    """Small houses for the distance, hazed with it, under a slab of snow."""
    def __init__(self):
        self.vägg = {n: [hazad(t,shade=.86,grain=1.1) for t in tones] for n,tones in dict(
            röd=('9c3227','8c2b22','a83c2e'),ljus=('e7ddc6','e0c48c','d8d2c6','c9b58f','b8c0b4'),grå=('857e76','76706a'),sten=('c9b9a0','b99a80','d5cbb8','a8a5a2','b7755d')).items()}
        self.vit, self.mörk = hazad('efebe3',shade=.93), hazad('4b4644')
        self.snö = hazad('dfe5f0',shade=.93,grain=.8)
        dygn(self.snö.name,ljus)
        self.tegel = hazad('9a6050')
        self.glas = []
        for i,(tone,sken,gain) in enumerate((('4a5866','c98a4c',.05),('4b4a4e','ffbd72',1.7),('55483c','ffa24a',1.35),('55504a','ffd49a',2.1))):
            namn = lysande('Fjärruta %d'%i,tone,sken,{k: v*gain for k,v in dict(dawn=.4,day=.01,evening=.5,dusk=.95,night=1.15).items()},.3)
            bd._fade(material(namn),luft,.1,.8)
            self.glas.append(material(namn))

    def hus(self, f, w, l, h, m, vägg, rng, *, etg=1, n=None, s=1., knut=True, dörr=True, skorsten=.7, ruta_=(.16,.2), lyst=.6):
        """w along the front, l deep, the ridge along the front. s is the size of its parts."""
        a, b, o = w*.5, l*.5, .09*s
        k = (m-h)/b
        f.face([(-a,-b,-.4*s),(a,-b,-.4*s),(a,-b,h),(-a,-b,h)],vägg)
        t = .13*s
        for e in (-1,1):
            f.face([(e*a,-b,-.4*s),(e*a,b,-.4*s),(e*a,b,h),(e*a,0.,m),(e*a,-b,h)][::e],vägg)
            # The snow: its top, and the edge that shows at the gable.
            f.face([(e*(a+o),-b-o,h-k*o),(e*(a+o),-b-o-.02*s,h-k*o+t),(e*(a+o),0.,m+t),(e*(a+o),0.,m-.01)][::-e],self.snö)
            f.face([(e*(a+o),0.,m-.01),(e*(a+o),0.,m+t),(e*(a+o),b+o,h-k*o+t),(e*(a+o),b+o,h-k*o)][::-e],self.snö)
            if knut:
                f.box(e*a,-b,.5*h,.09*s,.09*s,h,self.vit)
        f.face([(-a-o,-b-o-.02*s,h-k*o+t),(a+o,-b-o-.02*s,h-k*o+t),(a+o,0.,m+t),(-a-o,0.,m+t)],self.snö)
        f.face([(a+o,b+o,h-k*o+t),(-a-o,b+o,h-k*o+t),(-a-o,0.,m+t),(a+o,0.,m+t)],self.snö)
        f.face([(-a-o,-b-o,h-k*o-.02*s),(a+o,-b-o,h-k*o-.02*s),(a+o,-b-o-.02*s,h-k*o+t),(-a-o,-b-o-.02*s,h-k*o+t)],self.snö)
        n = n or max(2,round(w/(.46*s)))
        p, q = ruta_[0]*s*.5, ruta_[1]*s*.5
        for j in range(etg):
            z = .1*s+(h-.1*s)*(j+.55)/etg
            for i in range(n):
                u = ((i+.5)/n-.5)*w*.92
                if dörr and j == 0 and i == n//2:
                    f.face([(u+x*.1*s,-b-.012,y) for x,y in ((-1,.02),(1,.02),(1,.5*s),(-1,.5*s))],self.vit if rng.random() < .4 else self.mörk)
                    continue
                f.face([(u+x*(p+.035*s),-b-.01,z+y*(q+.035*s)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],self.vit)
                f.face([(u+x*p,-b-.018,z+y*q) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],self.glas[rng.choice((1,1,2,3)) if rng.random() < lyst else 0])
        for e in (-1,1):
            for y,z in ((-.2*l,.1*s+.55*(h-.1*s)/etg),(.2*l,.1*s+.55*(h-.1*s)/etg)):
                f.face([(e*(a+.012),y+e*u*p,z+v*q) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],self.glas[rng.choice((0,0,1,2))])
        if rng.random() < skorsten:
            x, y, r = rng.uniform(-.3,.3)*w, .02*l, .07*s
            block(f,x-r,x+r,y-r,y+r,m-.1*s,m+.34*s,self.tegel,self.snö)

    def lada(self, f, w, l, h, m, rng, s=1.):
        """A grey hay barn of the river meadows. Its log walls lean outwards."""
        v, a, b, o = rng.choice(self.vägg['grå']), w*.5, l*.5, .1*s
        k, lut, t = (m-h)/b, .07*w, .14*s
        f.face([(-a+lut,-b+lut,-.3*s),(a-lut,-b+lut,-.3*s),(a,-b,h),(-a,-b,h)],v)
        f.face([(-.18*w,-b+.42*lut,.05*s),(.12*w,-b+.42*lut,.05*s),(.12*w,-b+.1*lut-.012,.72*h),(-.18*w,-b+.1*lut-.012,.72*h)],self.mörk)
        for e in (-1,1):
            f.face([(e*(a-lut),-b+lut,-.3*s),(e*(a-lut),b-lut,-.3*s),(e*a,b,h),(e*a,0.,m),(e*a,-b,h)][::e],v)
            f.face([(e*(a+o),-b-o,h-k*o),(e*(a+o),-b-o,h-k*o+t),(e*(a+o),0.,m+t),(e*(a+o),0.,m)][::-e],self.snö)
        f.face([(-a-o,-b-o,h-k*o+t),(a+o,-b-o,h-k*o+t),(a+o,0.,m+t),(-a-o,0.,m+t)],self.snö)
        f.face([(-a-o,-b-o,h-k*o),(a+o,-b-o,h-k*o),(a+o,-b-o,h-k*o+t),(-a-o,-b-o,h-k*o+t)],self.snö)
        f.face([(a+o,b+o,h-k*o+t),(-a-o,b+o,h-k*o+t),(-a-o,0.,m+t),(a+o,0.,m+t)],self.snö)


def fgran(f, x, d, z, r, h, rng, bar, frost):
    """A spruce of the distance: three skirts of needles, snow on the lower rim of each."""
    g = f.child(x,d,z)
    först, fas = len(g.parts.faces), rng.random()
    for i,(a,b,w) in enumerate(((.05,.52,1.),(.3,.78,.74),(.56,1.,.46))):
        n = 6
        krans = [(r*w*rng.uniform(.82,1.15)*cos(fas+i+2*pi*k/n),r*w*rng.uniform(.82,1.15)*sin(fas+i+2*pi*k/n),h*(a+rng.uniform(-.03,.03))) for k in range(n)]
        for k in range(n):
            g.face([krans[k],krans[(k+1)%n],(0.,0.,h*b)],(frost if (k+i+int(fas*9))%3 == 0 else bar)[(k+i)%2])
    g.finish_crown(först)


def fbjörk(f, x, d, z, r, h, rng, toner, n=22):
    """A birch of the distance in hoarfrost: a bare stem and fine sprays that rise from it and part towards the rim."""
    g = f.child(x,d,z)
    först = len(g.parts.faces)
    g.tube((0.,0.,-.02),(0.,0.,.62*h),.022*h,toner[0],.01*h,n=3)
    for i in range(n):
        t = (i+.5)/n
        a = 2.39996*i+rng.random()
        fot, ut = h*(.2+.44*t), r*sqrt(max(.04,1.-(1.5*t-.42)**2))*rng.uniform(.62,1.08)
        qx, qd, dz = ut*cos(a), .8*ut*sin(a), h*(.24+.12*t)*rng.uniform(.8,1.16)
        b, l = r*rng.uniform(.06,.115), hypot(qx,dz)
        nx, nz = dz/l*b, -qx/l*b
        ton = toner[min(4,max(0,round(.7+3.1*t+rng.uniform(-.9,1.1))))]
        g.face([(.3*qx,.3*qd,fot),(.68*qx+nx,.68*qd,fot+.6*dz+nz),(qx,qd,fot+dz),(.68*qx-nx,.68*qd,fot+.6*dz-nz)],ton)
    g.finish_crown(först)


class Fjärrskog:
    """Trees with the haze of their distance."""
    def __init__(self):
        self.bar = [hazad(t,shade=.7,grain=3.,bump=.02,rough=.95) for t in ('2c4340','3d5550')]
        self.frost = [hazad(t,shade=.85,grain=3.,bump=.02,rough=.95) for t in ('b4c2d4','d3dce8')]
        self.rim = [hazad(t,shade=.8,grain=3.,bump=.02,rough=.95) for t in ('8e9ab2','a9b5c9','c0cadb','d8dfea','ebeff5')]
        for m in self.frost+self.rim:
            dygn(m.name,ljus)

    def träd(self, f, x, d, r, rng, gran=.6):
        z = mark(x,d)-.04*r
        if rng.random() < gran:
            fgran(f,x,d,z,r*rng.uniform(.5,.64),r*rng.uniform(2.3,3.3),rng,self.bar,self.frost)
        else:
            fbjörk(f,x,d,z,r*rng.uniform(.62,.86),r*rng.uniform(2.,2.7),rng,self.rim)


landsväg = [(9.4,14.6),(11.4,20.),(10.2,27.),(12.4,34.),(10.6,41.),(9.6,48.),(8.6,55.)]


def kyrkbyn(rng):
    """The village beside and behind the churchyard: small red houses, some larger ones in light colours."""
    f, H, T = Frame('Kyrkbyn • hus'), Fjärrhus(), Fjärrskog()
    skog = Frame('Crown clusters • kyrkbyn')
    led = bd._walk(landsväg,.5)
    fri = lambda x, d, m: not inne((x,d),kyrkogård) and väg(x,d) > .2 and min(hypot(x-p[0],d-p[1]) for p in led) > m
    antal = 0
    for i in range(5200):
        d = rng.uniform(-9.,28.) if i < 4000 else rng.uniform(14.,24.)
        x = rng.uniform(-1.,1.)*(lens.reach(d)+1.)
        # The village thins out towards the fields.
        if d > 17. and rng.random() < (d-17.)/9.+.05*abs(x)/(1.+.05*abs(x)):
            continue
        s = mått(min(d,14.))*(1.-.006*max(0.,d-14.))
        sort = rng.random()
        if sort < .66:
            w, l, h, stig, etg = rng.uniform(2.5,3.6)*s, rng.uniform(2.1,2.5)*s, rng.uniform(1.6,2.)*s, .74, 1
            v = rng.choice(H.vägg['röd'])
        elif sort < .86:
            w, l, h, stig, etg = rng.uniform(3.8,5.4)*s, rng.uniform(2.6,3.)*s, rng.uniform(2.7,3.3)*s, .66, 2
            v = rng.choice(H.vägg['ljus']+H.vägg['röd'])
        else:
            w, l, h, stig, etg = rng.uniform(1.6,2.4)*s, rng.uniform(1.5,1.9)*s, rng.uniform(1.2,1.5)*s, .7, 0
            v = rng.choice(H.vägg['röd']+H.vägg['grå'])
        a = .1*sin(.17*x+.3*d)+rng.uniform(-.16,.16)+(pi/2 if rng.random() < .52 else 0.)
        bred = max(w,l)
        if not fri(x,d,.6*bred) or not tomter.fits(x,d,w+.5*s,l+.7*s,a):
            continue
        tomter.reserve(x,d,w,l,a)
        z = min(mark(x+u*.5*bred,d+q*.4*bred) for u in (-1,0,1) for q in (-1,1))
        H.hus(f.child(x,d,z,degrees(a)),w,l,h,h+stig*l*.5,v,rng,etg=max(1,etg),s=1.5*s,dörr=etg > 0,skorsten=.75 if etg else 0.,lyst=.62 if etg else 0.)
        antal += 1
    print('KYRKBYN',antal,flush=True)
    for _ in range(2600):
        d = rng.uniform(-9.,30.)
        x = rng.uniform(-1.,1.)*(lens.reach(d)+1.)
        s = mått(min(d,14.))
        if fri(x,d,.5) and tomter.fits(x,d,.7*s,.7*s) and rng.random() < .22:
            tomter.reserve(x,d,.6*s,.6*s)
            if d > 12.:
                T.träd(skog,x,d,rng.uniform(.8,1.35)*s,rng,.36)
            elif rng.random() < .3:
                snögran(Frame('Träd • stammar',x,d,mark(x,d)),rng.uniform(2.6,3.8)*s,rng,'kyrkbyn',varv=6)
            else:
                rimbjörk(Frame('Träd • stammar',x,d,mark(x,d),rng.uniform(0.,360.)),rng.uniform(3.,4.4)*s,rng,'kyrkbyn',4,5)
    return H, T


def fält(H, T, rng):
    """Fields under snow with barns, fences and lines of brush along the ditches."""
    f, skog = Frame('Fälten • lador'), Frame('Crown clusters • fälten')
    for u,v,k,turn in ((-19.5,.466,1.,12.),(-16.2,.4585,.9,-20.),(-12.4,.4655,1.,24.),(-10.8,.455,.85,-8.),(-21.5,.4535,.85,30.),(-7.4,.448,.8,18.),(-3.4,.4425,.75,-14.),(-14.6,.449,.8,8.),
                       (2.1,.4545,.95,-24.),(3.5,.4465,.85,16.),(1.6,.4385,.75,-6.),(4.5,.4385,.75,30.),(8.6,.4585,.9,-12.),(11.6,.4665,1.05,20.),(13.4,.4545,.9,-28.),(16.4,.4615,1.,10.),(19.6,.4555,.9,-16.),(18.,.4465,.8,26.),(21.6,.4665,1.,6.),(7.6,.4425,.75,14.),(12.2,.4435,.75,-20.),(15.6,.4395,.7,12.)):
        x, d = läge(u,v)
        s = .62*k
        H.lada(f.child(x,d,mark(x,d),turn),rng.uniform(2.1,2.9)*s,1.9*s,1.15*s,1.75*s,rng,s)
    # Ditches: brush with a few birches in rows.
    for (u0,v0),(u1,v1),n in (((-26.,.4735),(-12.,.4705),44),((-24.,.4585),(-13.4,.4525),34),((-11.6,.4705),(-9.,.4475),22),((-9.4,.4515),(-1.,.4455),26),((1.2,.4615),(4.9,.4475),20),((1.8,.4335),(6.,.4315),20),
                              ((9.4,.4725),(26.,.4705),44),((8.2,.4545),(15.,.4505),26),((14.6,.4745),(16.8,.4475),22),((15.8,.4515),(26.,.4485),34)):
        for i in range(n):
            t = (i+rng.random())/n
            x, d = läge(u0+(u1-u0)*t,v0+(v1-v0)*t+rng.uniform(-.0006,.0006))
            T.träd(skog,x,d,rng.choice((.13,.16,.2,.26,.4)),rng,.12)
    staket = hazad('6b6460')
    g = Frame('Fälten • gärdsgårdar')
    for punkter in (((-24.,.4785),(-19.,.4765),(-13.4,.478)),((-19.,.4765),(-17.6,.4625),(-22.,.4595)),((9.,.4785),(13.,.4765),(18.,.4785),(24.,.476)),((13.,.4765),(12.4,.4615),(9.4,.4595)),((1.5,.4685),(4.6,.4665))):
        for (u0,v0),(u1,v1) in zip(punkter,punkter[1:]):
            (x0,d0), (x1,d1) = läge(u0,v0), läge(u1,v1)
            n = max(2,round(hypot(x1-x0,d1-d0)/.62))
            for i in range(n):
                p, q = ((x0+(x1-x0)*t,d0+(d1-d0)*t) for t in (i/n,(i+1)/n))
                z, y = mark(*p), mark(*q)
                g.tube((*p,z-.05),(*p,z+.36),.02,staket,n=3)
                for a,b in ((.06,.2),(.16,.3)):
                    g.tube((*p,z+a),(*q,y+b),.013,staket,n=3)


def spår_(namn, punkter, b, mat, steg=.6, löft=.014):
    """A narrow strip over the land behind, through points of the picture."""
    f = Frame(namn)
    w = bd._walk([läge(*p) for p in punkter],steg)
    kant = [[(x+q*b*ud,d-q*b*ux,mark(x+q*b*ud,d-q*b*ux)+löft) for q in (-.5,.5)] for x,d,ux,ud in w]
    for (a,c),(e,h) in zip(kant,kant[1:]):
        f.face([c,h,e,a],mat)


def isfolk(f, x, d, k, mat, rng):
    """Somebody on the ice or on skis, seen from afar."""
    z = mark(x,d)+.01
    f.box(x,d,z+.12*k,.07*k,.05*k,.24*k,rng.choice(('Marin','Svart')))
    f.box(x,d,z+.34*k,.12*k,.08*k,.22*k,mat)
    f.box(x,d,z+.5*k,.07*k,.07*k,.09*k,rng.choice(('Röd','Ull','Marin','Senap')))


def vikens_liv(T, rng):
    """Reeds round the bay, tracks across it, a swept rink and the people on it."""
    vass = Frame('Bank scrub • vass')
    strå = [hazad(t,shade=.8,grain=3.,bump=.01) for t in ('a5875a','c1a374','d6bf95')]
    n = 0
    for _ in range(9000):
        (a,b), (c,e) = (lambda i: (viken[i],viken[i+1]))(rng.choice((0,1,2,3,4,4,5,5,6,7,9,10,11)))
        t = rng.random()
        u, v = a+(c-a)*t+rng.uniform(-.3,.3), b+(e-b)*t+rng.uniform(-.0032,.0032)
        r = strand(u,v)
        if abs(r) > .13 or bd._noise(np.array(u*.55),np.array(v*60.),5) < -.12:
            continue
        x, d = läge(u,v)
        z, h = mark(x,d), rng.uniform(.14,.3)
        for k in range(2):
            leaf(vass,(x+rng.uniform(-.1,.1),d,z-.02),.07,.045,rng.uniform(0.,6.3),h*rng.uniform(.8,1.2),rng.choice(strå))
        n += 1
        if n > 1500:
            break
    linje = hazad('93a5bd')
    dygn(linje.name,ljus)
    for punkter in (((-20.,.4445),(-16.,.4315),(-9.,.4225),(-3.,.4175),(.2,.4135)),((-13.4,.4385),(-12.,.4295),(-14.6,.4185),(-19.,.4095)),((-7.2,.4305),(-7.8,.4215),(-5.,.4135),(-6.4,.4065)),((-24.,.4225),(-18.,.4215),(-12.6,.4255),(-7.4,.4295))):
        spår_('Wheel tracks',punkter,.05,linje)
        spår_('Wheel tracks',[(u+.13,v+.0012) for u,v in punkter],.05,linje)
    blank = hazad('8fa8c2',shade=.86,rough=.3)
    dygn(blank.name,ljus)
    rink = Frame('Channel')
    for u0,v0,ru,rv in ((-14.4,.4325,1.9,.0034),(-5.6,.4245,1.25,.0024)):
        ring_ = [(u0+ru*cos(2*pi*i/22)*(1.+.08*sin(3*2*pi*i/22)),v0-rv*sin(2*pi*i/22)) for i in range(22)]
        pts = [läge(*p) for p in ring_]
        rink.face([(x,d,mark(x,d)+.02) for x,d in pts],blank)
    f = Frame('Viken • folk')
    for u0,v0,ru,rv,n in ((-14.4,.4325,1.5,.0024,11),(-5.6,.4245,1.,.0016,7),(-9.4,.4225,2.2,.0006,3),(-17.,.4335,2.4,.0012,4),(-10.6,.4135,1.6,.0008,3)):
        for _ in range(n):
            a, r = rng.uniform(0.,2*pi), sqrt(rng.random())
            x, d = läge(u0+ru*r*cos(a),v0+rv*r*sin(a))
            isfolk(f,x,d,rng.uniform(.62,.8),rng.choice(('Röd','Blå','Senap','Orange','Turkos','Vinröd')),rng)


def skogen(T, rng):
    """Belts of forest round the bay and between the fields and the town."""
    skog = Frame('Crown clusters • skogen')
    for u0,v0,u1,v1,n,tjock,r in ((-27.,.4014,-12.,.4018,420,.0024,.26),(-13.,.4016,-1.,.4042,300,.002,.24),(-1.6,.4052,1.,.409,60,.0016,.22),(-27.,.448,-22.,.4485,60,.004,.4),(-10.5,.4405,-7.,.437,34,.003,.32),
                                  (5.6,.4315,9.4,.4305,50,.0016,.3),(9.,.4375,16.,.4355,110,.0024,.34),(17.,.4385,27.,.4365,150,.0034,.38),(1.4,.4325,3.6,.4305,30,.0012,.26),(17.,.4205,27.,.4185,120,.003,.26),(22.,.4075,27.,.407,90,.004,.24)):
        for _ in range(n):
            t = rng.random()
            x, d = läge(u0+(u1-u0)*t,v0+(v1-v0)*t+rng.gauss(0.,.5)*tjock)
            T.träd(skog,x,d,r*rng.uniform(.75,1.3),rng,.78)


def staden(H, T, rng):
    """Luleå on its peninsula: houses and blocks of flats round the brick cathedral, the steelworks to the left of it."""
    f, skog = Frame('Luleå • hus'), Frame('Crown clusters • staden')
    byggt = Plots()
    def ställ(delar, namn, u, v, turn, w, l, haze, **k):
        x, d = läge(u,v)
        byggt.reserve(x,d,w,l,turn,fixed=True)
        return bd.put(delar,namn,x,d,mark(x,d)-.05,turn,haze=haze,sky=.1,**k)
    # The cathedral: a brick church with one needle spire.
    ställ(bd.church(3.3,spires=1,wall='redbrick',trim='stone',roof='5b6a68',cap='56706a',head='needle',clock=False,nave=.6,storeys=3),'Luleå • domkyrkan',4.05,.4135,.75,1.6,2.4,.2,flood=.32)
    # The steelworks.
    ställ(bd.hall(2.9,1.1,.62,naves=3,wall='8b8f94',roof='d7deea',trim='a9adb1'),'Luleå • stålverk • valsverk',2.2,.4135,.12,3.2,1.5,.28)
    ställ(bd.chimney(2.1,r=.075,tone='b7b1aa',bands=None,steam=1.5),'Luleå • stålverk • skorsten 1',1.5,.4098,0.,.5,.5,.24)
    ställ(bd.chimney(1.55,r=.07,tone='a8a29c',bands=None,steam=1.05),'Luleå • stålverk • skorsten 2',2.72,.4092,0.,.5,.5,.24)
    b = city_parts()
    for x,y,z,w,l,h,m in ((0.,0.,.5,.62,.55,1.,'6d6a6c'),(0.,0.,1.15,.42,.4,.34,'7f7a78'),(.02,0.,1.42,.24,.24,.24,'5d5b60'),(-.46,.02,.32,.36,.5,.64,'867f7a'),(.52,0.,.28,.4,.5,.56,'777276')):
        b.block(x,y,z,w,l,h,m)
    b.tube((-1.15,0.,.02),(-.06,0.,1.3),.07,'5f5c60',n=4)
    for x in (.42,.6,.78):
        b.tube((x,-.1,.5),(x,-.1,.95),.07,'8b8683',n=8)
    ställ(b,'Luleå • stålverk • masugn',2.1,.4094,.12,1.9,.8,.22,scale=1.35)
    ställ(bd.gasometer(.85,tone='8c8f92'),'Luleå • stålverk • gasklocka',3.12,.4104,0.,.7,.7,.27)
    # Blocks of flats and houses in rows that follow the shore of the peninsula.
    glas = [bd.facade(t,.2,.21,pane=(.5,.55),lit=.42,haze=luft,sky=.1) for t in ('d9cdb8','c7a183','e2dccf','b9b4ac','c98d72')]
    antal = 0
    for försök in range(5200):
        u = rng.uniform(1.,23.)
        v = rng.uniform(.4025,.4265)
        mitt = exp(-((u-6.)/7.)**2)
        if rng.random() > .16+.84*mitt or v > .4185+.008*mitt or strand(u,v) < .25:
            continue
        x, d = läge(u,v)
        hög = u > 4.6 and rng.random() < .3*mitt+.05
        s = .62*(1.-.008*(d-50.))
        w, l = (rng.uniform(1.6,2.9)*s,1.05*s) if hög else (rng.uniform(1.1,1.8)*s,1.*s)
        a = .22+.12*sin(.3*x)+rng.uniform(-.1,.1)+(pi/2 if rng.random() < .3 else 0.)
        if not byggt.fits(x,d,w+.2*s,l+.55*s,a):
            continue
        byggt.reserve(x,d,w,l,a)
        z = mark(x,d)
        g = f.child(x,d,z,degrees(a))
        if hög:
            h = rng.choice((3,4,4,5,6,8))*.21
            vägg = rng.choice(glas)
            block(g,-w*.5,w*.5,-l*.5,l*.5,-.2,h,vägg,H.snö)
            block(g,-w*.5-.02,w*.5+.02,-l*.5-.02,l*.5+.02,h+.004,h+.07,H.snö)
        else:
            h = rng.choice((1,2,2))
            H.hus(g,w,l,(.25+.42*h)*s,(.25+.42*h+.42)*s,rng.choice(H.vägg['ljus']+H.vägg['sten']+H.vägg['röd']),rng,etg=h,s=.8*s,knut=False,dörr=False,skorsten=.3,lyst=.55)
        antal += 1
    print('LULEÅ',antal,flush=True)
    for _ in range(900):
        u, v = rng.uniform(1.,25.), rng.uniform(.4025,.4275)
        x, d = läge(u,v)
        r = rng.uniform(.16,.3)
        if strand(u,v) > .2 and byggt.fits(x,d,r,r) and rng.random() < .75:
            T.träd(skog,x,d,r,rng,.42)


def skärgården():
    """The frozen Bothnian Bay with its flat islands, painted plane by plane."""
    n, m = 24, 18
    is_ = bd._matter('d3deeb',(84.,.4,235.,.74),.2,shade=.93,grain=.12)
    dygn(is_.name,ljus)
    def punkt(i, j):
        d = 84.+150.*(j/m)**1.2
        x = (i/n*2-1)*(lens.reach(d)+6.)
        topp = .3965-.0125*(j/m)**.72
        return xyz(x,d,lens.at(0.,topp,d)[1])
    ob = grid_mesh('Valley • Havsisen',n,m,punkt,is_)
    ob.visible_shadow = False
    # The sheet goes on below its near edge, for the last tab.
    ner = grid_mesh('Valley • Havsisen • fot',n,3,lambda i,j: xyz((i/n*2-1)*(lens.reach(84.)+6.),83.9+.1*j/3,lens.at(0.,.4465-.05*j/3,84.)[1]),is_)
    ner.visible_shadow = False
    skog = dict(rugged=.3,soft=False,canopy=.055,treeline=2.,mist=.1,skirt=0)
    bd.hills('Fastlandet',[(-31,.34),(-22,.42),(-15,.3),(-9.5,.36),(-5.,.22),(-3.4,.0),(-1.2,.0),(.6,.2),(3.4,.3),(8.,.24),(10.2,.34),(15.,.44),(21.,.36),(31,.42)],d=99.,foot=.3932,haze=.36,woods=('4d6268','8397a2'),seed=3,**skog)
    bd.hills('Öarna',[(-31,.2),(-24,.26),(-19.6,.0),(-17.8,.0),(-15.,.2),(-11.,.24),(-8.,.0),(-6.6,.0),(-4.6,.2),(-.6,.25),(1.4,.0),(2.4,.0),(4.4,.16),(7.6,.2),(9.4,.0),(12.4,.0),(14.6,.22),(19.6,.26),(22.,.0),(31,.16)],d=140.,foot=.3891,haze=.52,woods=('566b74','8b9daa'),seed=5,sky=.12,**skog)
    bd.hills('Ytterskären',[(-31,.0),(-26.,.14),(-21.,.17),(-18.,.0),(-12.6,.0),(-9.8,.14),(-4.4,.16),(-2.4,.0),(1.6,.0),(3.6,.13),(8.6,.17),(11.4,.0),(16.,.0),(18.,.15),(24.,.16),(31,.0)],d=190.,foot=.3862,haze=.66,woods=('5f7480','93a4b2'),seed=8,sky=.2,**skog)


# --- The scene -----------------------------------------------------------------------------------------

fältsten('Kyrksten',('8f8b8a','a09b97','827d7b','9a8078','aaa39d','8d7169','96928f','777372'),'a8a099',.17)
city_bond(surface('Kyrktegel','a05541',.8,texture=('70382e',(3.,3.,3.),.01)),course=.075)
city_bond(surface('Tjärspån','5a504d',.78,texture=('372e2b',(1.6,1.8,2.2),.012)),course=.09)
snöfläckar('Tjärspån')
surface('Kalkputs','ebe3d1',.85,texture=('d6ccb7',(1.2,1.3,1.6),.01))
surface('Glasgrund','2b2a30',.4)
surface('Lamell','5c6066',.6)
surface('Mässing','c9a25a',.35,.6)
lysande('Kyrkruta','59636f','ffb45e',dict(dawn=.2,day=.01,evening=.32,dusk=.95,night=1.25),.2,'2c3038')

group('09  •  Marken')
markfinish()
vinterland()
snömark()
fjärrmark()
group('10  •  Kyrkan')
kyrkan(Random(1492))
klocktornet(Random(1851))
bogårdsmur(Random(1492))
group('11  •  Kyrkstaden')
bebygg(Random(404))
band = {k: Mjuk('Stugor • snö '+k) for k in ('närmast','nära','mitten','kyrkbyn')}
rng_ = Random(1621)
for p in stugor:
    d = p['d']
    stuga(p,band['närmast' if d < -46. else 'nära' if d < -30. else 'mitten' if d < -14. else 'kyrkbyn'],rng_)
print('STUGOR',len(stugor),flush=True)
gårdarna(Random(7))
livet(Random(1621))
planterat(Random(33))
skorstensrök()
group('12  •  Fjärran')
hus_, skog_ = kyrkbyn(Random(1336))
fält(hus_,skog_,Random(72))
skogen(skog_,Random(9))
vikens_liv(skog_,Random(18))
staden(hus_,skog_,Random(1621))
skärgården()
Mjuk.klar()
finish()
bd.northern_lights(((-27.,15.,.329,.18,.89),(-11.,28.,.295,.21,.73),(-4.,22.,.348,.127,.42)),
                   green='3bf6ad',crown='9766f3',seed=131,glow=1.32)
