"""Enschede. The drowned church tower in the pond of the university campus, among the woods of Drienerlo.

The camera looks north-north-west, at 330 degrees, from the south-eastern shore (about 52.2416 N, 6.8542 E). By bearing the order from left to right is
Hengelo on the horizon (299 degrees, 4.6 km), the tower (330, 115 m) and the heart of the campus right behind the pond (8, 210 m). Those sixty degrees are
pressed into the picture. The evening sun stands on the left.

The tower is a work of art from 1979: only the bell chamber, with two large arched openings to a side, and the spire stand above the water, as if a village had
sunk there. It is drawn larger against the campus than it is, and in grey concrete with the joints of masonry, since one description names concrete and another brick.
The flared foot of the spire, its slates, the bells, the cock and the light in the bell chamber are made up. So are the outlines of the cultural centre and of
the campus buildings, the shape of the pond, the jetty, the footbridge, the brook, the places of the running track and the pool, the skyline of Hengelo and the
wind turbines.
"""
from math import atan2, ceil, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 13., 190., 4.5
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_parts, city_paving
from civic import archivolt, lathe, polygon, rings
from hillside import TreeSpan, color, focus, foliage, key, moments, sunrise, sunset

lot = Random(1979)
PEIL, KIM = -.34, .428                    # the level of the pond, and the horizon in the frame
HOOG = .5                                 # the campus lies this much above the near lawn
GRENS = 58.                               # from here on the land is painted on the sky
land = bd.plain('Twente',890,near=15.,far=150.,level=0.,top=KIM,turn=.35,shrink=.3,cell=(13.,8.),haze=(.02,.5),paint=GRENS,fill=False,woods=.16,villages=.07)
lens, NEVEL = land.lens, land.haze
_d = np.linspace(-90.,170.,1041)
_z = np.array([land.base(q) for q in _d])


# --- Small tools ----------------------------------------------------------------------------------------------------------

def glad(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Vak(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at_, self.k = into, (x,d,z), k
        self.hoek = turn+(into.hoek if isinstance(into,Vak) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def point(self, u, v, w=0.):
        x, d, z = self.at_
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Vak) else p

    def add(self, vs, fs, m):
        x, d, z = self.at_
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def kromme(punten, stap=.4, dicht=False):
    """A smooth line through the points, as (x, d) pairs about `stap` metres apart. dicht closes it."""
    p, n, out = [np.array(q,float) for q in punten], len(punten), []

    def bij(i):
        return p[i%n] if dicht else 2*p[0]-p[1] if i < 0 else 2*p[-1]-p[-2] if i >= n else p[i]
    for i in range(n if dicht else n-1):
        a, b, c, e = (bij(i+k) for k in (-1,0,1,2))
        m = max(2,ceil(hypot(*(c-b))/stap))
        out += [tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3)) for t in np.arange(m)/m]
    return out if dicht else out+[tuple(p[-1])]


class Lijn:
    """A smooth line. at(s, o) lies s metres along it and o metres to its left, with the course there."""
    def __init__(self, punten, stap=.4):
        self.p = np.array(kromme(punten,stap))
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lengte = float(self.s[-1])
        t = np.gradient(self.p,axis=0)
        self.t = t/np.hypot(*t.T)[:,None]

    def at(self, s, o=0.):
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)


def afstand(lijn, x, d, dicht=False):
    """Distance to a line of points, for numbers or arrays."""
    a = np.asarray(lijn)
    a, b = (a,np.roll(a,-1,0)) if dicht else (a[:-1],a[1:])
    q = np.stack(np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float)),-1)
    vorm, q, e = q.shape[:-1], q.reshape(-1,2), b-a
    out, ee = np.empty(len(q)), np.maximum((e*e).sum(1),1e-9)
    for i in range(0,len(q),3000):
        r = q[i:i+3000,None,:]-a
        t = np.clip((r*e).sum(2)/ee,0,1)
        out[i:i+3000] = np.sqrt(((r-t[...,None]*e)**2).sum(2).min(1))
    return out.reshape(vorm) if vorm else float(out[0])


def binnen(rand, x, d):
    """Which of the points lie within an outline."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    in_ = np.zeros(x.shape,bool)
    for (a,b),(p,q) in zip(rand,[*rand[1:],rand[0]]):
        if b != q:
            in_ ^= ((d < b) != (d < q)) & (x < (p-a)*(d-b)/(q-b)+a)
    return in_


# --- The lie of the land --------------------------------------------------------------------------------------------------

VIJVER = kromme([(-20.5,-10.),(-19.,-3.),(-15.6,2.),(-11.4,4.),(-7.,5.),(-3.,8.),(1.2,9.5),(4.8,9.1),(8.4,8.6),(12.,6.2),(15.4,1.4),(17.6,-4.),(15.8,-8.6),(12.4,-11.6),(13.2,-15.4),(15.6,-18.6),
                 (14.6,-24.),(11.,-28.2),(8.2,-31.),(6.7,-33.4),(6.1,-36.6),(6.1,-40.),(6.8,-44.4),(9.,-49.6),(12.4,-55.4),(16.6,-62.),(21.,-74.),(17.2,-74.),(13.2,-62.6),
                 (9.4,-56.4),(6.2,-51.),(4.2,-45.4),(3.3,-40.4),(2.8,-36.6),(1.,-33.6),(-1.6,-32.4),(-4.4,-30.8),(-7.6,-28.6),(-10.6,-26.4),(-12.2,-23.4),(-14.,-19.6),(-18.4,-18.4),
                 (-21.,-14.6)],.55,True)
KUNST = -8.7, 8.3, .1                     # the middle of the front of the cultural centre, and its turn
TRAP = 5.5, 8.7, -.1                      # the foot of the outdoor stairs
KUILEN = [(5.5,10.4,3.9,3.5,-.1,-.62),(-8.35,4.77,10.2,3.,.1,-.36)]    # places where a structure stands in the slope: middle, size, turn, level


def oever(x, d):
    """Distance to the shore, positive on the water."""
    return afstand(VIJVER,x,d,True)*np.where(binnen(VIJVER,x,d),1.,-1.)


def bodem(x, d):
    """The height of the ground, for numbers or arrays."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    z = np.interp(d,_d,_z)+HOOG*glad((x-1.6)/2.)*glad((d-9.9)/3.1)*(1-glad((d-27.)/14.))
    z = z+.12*np.sin(.31*x+.2*d+.6)*np.sin(.23*d-.17*x+1.)*glad((-16.-d)/8.)
    e = oever(x,d)
    z = z-(z-PEIL+.62)*glad((e+.9)/1.9)
    for X,D,w,l,a,diep in KUILEN:
        u, v = np.abs((x-X)*cos(a)+(d-D)*sin(a)), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        z = np.where((u < w/2-.25) & (v < l/2-.25),np.minimum(z,diep),z)
    return z if z.ndim else float(z)


def laag(x, d, w, l, turn=0.):
    """The lowest ground under a footprint."""
    c, s = cos(turn), sin(turn)
    return min(bodem(x+c*u-s*v,d+s*u+c*v) for u in (-w/2,0,w/2) for v in (-l/2,l/2))


# --- Finishes -------------------------------------------------------------------------------------------------------------

for name,tone,shade in (
        ('Schelpen','e0cfa8','bfa680'),('Beton','c6bfb1','a19a8c'),('Beton licht','ddd7c9','bfb8a8'),('Beton donker','a39d92','7f796f'),('Dakgrind','b3aea3','8f8a80'),
        ('Vlonder','b08e67','83643f'),('Hout','8d623f','5f3f28'),('Hout donker','5b4230','3a2a1f')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.9),.012))
city_paving(surface('Tegels','cfc6b6',.85,texture=('aaa192',(1.8,2.,2.),.008)),.62,.62,.1)
for name,tone,shade in (('Baksteen','b2614a','8a4535'),('Baksteen bruin','96604a','714433'),('Baksteen geel','d3b184','b08c60'),('Baksteen donker','7d4a3b','5b3429')):
    city_bond(surface(name,tone,.82,texture=(shade,(1.6,1.8,2.2),.012)))
city_bond(surface('Leien','5d6875',.5,.05,('3d4652',(1.5,1.7,2.6),.02)),course=.17)
for name,tone,rough,metal in (
        ('Kozijn','4b5054',.5,.2),('Wit','f5f1e6',.55,0.),('IJzer','30363a',.45,.35),('Rubber','25272a',.8,0.),('Lood','a4acb0',.45,.3),('Goud','f3c05a',.28,.75),('Brons','a47a45',.38,.6),
        ('Glas','8fa9b6',.13,.6),('Glas donker','526874',.13,.55),('Spiegelglas','b9cfd8',.06,.85),('Rood','c8402f',.5,0.),('Oker','dda63c',.55,0.),('Blauw','35688f',.5,0.),
        ('Bootgroen','2f6650',.4,.05),('Bootrood','b03a30',.4,.05),('Bootblauw','2f5f8c',.4,.05),('Gefieder','fdfaf2',.5,0.),('Snavel','ea9634',.5,0.),('Kauw','2b2e35',.6,0.),
        ('Parasol','f3e6c8',.7,0.),('Parasol rood','cf5542',.7,0.),('Lelieblad','6f9a4c',.45,0.),('Lelieblad 2','8bb054',.45,0.),('Lelieblad 3','557f42',.45,0.),
        ('Lelieblad 4','a8794a',.5,0.),('Lelie','fff6f2',.5,0.),('Lelie roze','f0a6c2',.5,0.),('Leliehart','ffcf4f',.5,0.),('Zwembad','2fb2c9',.45,0.),('Sportrood','cc6442',.85,0.),
        ('Sportgras','7fb54a',.9,0.)):
    surface(name,tone,rough,metal)


def gloed(name, tone, glas=None, **kracht):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,tone,.6 if glas is None else .22,0,None,1.)
    bs = mat.node_tree.nodes['Principled BSDF']
    if glas:
        bs.inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',kracht[m],f)


gloed('Kamer','ffb765','7f929b',day=0.,evening=.62,dusk=1.15,night=1.35,dawn=.45)          # rooms with the lamp on, plain glass by day
gloed('Kamer 2','ffa24e','6d7f88',day=0.,evening=.5,dusk=1.,night=1.15,dawn=.35)
gloed('Foyer','ffc681','8b9aa0',day=.12,evening=.95,dusk=1.45,night=1.6,dawn=.7)
gloed('Lampglas','ffdca2','f4eee0',day=.1,evening=2.2,dusk=4.4,night=5.,dawn=1.6)


def gras(name, tone, shade, dor, nevel=None):
    """Grass: tufts, and larger patches where it stands drier."""
    g = bd._Graph(surface(name,tone,.9,texture=(shade,(2.4,2.6,3.),.02)))
    base = g.bs.inputs['Base Color']
    plek = g.node('MapRange',g.noise(.27,4.),.42,.7,0.,.7).outputs[0]
    g.set(base,g.blend(plek,base.links[0].from_socket,color(dor)))
    if nevel:
        bd._fade(material(name),nevel,.1)


gras('Gras','86a94e','5f833a','b3b163')
gras('Gras ver','7fa04c','597b3a','a9a95e',NEVEL)


def torensteen(name, tone, shade, blok=(.6,.24)):
    """Concrete with the joints of masonry. Rain has streaked it, and moss climbs from the water."""
    g = bd._Graph(surface(name,tone,.88,texture=(shade,(1.3,1.3,1.7),.014)))
    bs = g.bs
    split = g.node('SeparateXYZ',g.nt.nodes['Texture Coordinate'].outputs['Object']).outputs
    steen = g.node('TexBrick',g.node('CombineXYZ',g.math('ADD',split[0],split[1]),split[2]).outputs[0])
    for socket,v in (('Scale',1.),('Brick Width',blok[0]),('Row Height',blok[1]),('Mortar Size',.011),('Mortar Smooth',.5),('Color1',color('fffdf8')),('Color2',color('cfc7ba')),
                     ('Mortar',color('8d857a'))):
        steen.inputs[socket].default_value = v
    base = g.blend(.75,bs.inputs['Base Color'].links[0].from_socket,steen.outputs['Color'],'MULTIPLY')
    streep = g.node('MapRange',g.noise(1.,3.,(3.4,3.4,.35)),.5,.72,0.,.42).outputs[0]
    base = g.blend(streep,base,color('6f6d60'))
    hoog = g.math('ADD',split[2],g.math('MULTIPLY',g.noise(2.6,3.),.7))
    mos = g.node('MapRange',hoog,PEIL+.42,PEIL+1.05,.92,0.).outputs[0]
    base = g.blend(mos,base,color('4f6335'))
    nat = g.node('MapRange',split[2],PEIL+.03,PEIL+.17,.8,0.).outputs[0]
    g.set(bs.inputs['Base Color'],g.blend(nat,base,color('2c3a2a')))
    voeg = g.node('Bump',.5,.014,None,None)
    voeg.invert = True
    g.nt.links.new(steen.outputs['Fac'],voeg.inputs['Height'])
    g.nt.links.new(bs.inputs['Normal'].links[0].from_socket,voeg.inputs['Normal'])
    g.nt.links.new(voeg.outputs[0],bs.inputs['Normal'])


torensteen('Torensteen','cdc4b4','a69d8e')
torensteen('Torensteen licht','e0d8c9','bfb6a6',(.5,.5))

zomer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0','d9b13f','6fa3ad')
haren = ('49342a','322a23','c9a279','7a5233','2a2422')
huiden = ('ebad87','e2a27c','c1845a','8a5a3e','f0bd98')
broeken = ('2f3f55','293445','4a595f','594236','6b7f93','d9cdb6')
lichten = []                              # lamps to come: place, power, size, tint, and whether the water may mirror the lamp itself


# --- Lawn and pond --------------------------------------------------------------------------------------------------------

group('09  •  Vijver en gazon')


def vel(name, X, D, Z, keep, m):
    """The cells of a grid that are kept, as one smooth sheet."""
    n = X.shape[1]
    i, j = np.nonzero(keep)
    quad = np.stack([i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1],1)
    used, terug = np.unique(quad,return_inverse=True)
    return used, mesh(name,[xyz(float(a),float(b),float(c)) for a,b,c in zip(X.ravel()[used],D.ravel()[used],Z.ravel()[used])],terug.reshape(-1,4).tolist(),m,True)


def cellen(a, hoe=np.any):
    return hoe(np.stack([a[:-1,:-1],a[1:,:-1],a[1:,1:],a[:-1,1:]]),axis=0)


def gazon():
    ds = np.concatenate([np.arange(-73.,-24.,.42),np.arange(-24.,15.,.5),np.arange(15.,GRENS-1.,.95)])
    half = np.array([lens.reach(q)+2.4 for q in ds])
    X = np.linspace(-1.,1.,119)[:,None]*half[None,:]
    D = np.broadcast_to(ds,X.shape)
    Z = bodem(X,D)
    droog = cellen(oever(X,D) < 1.5)
    ver_ = cellen(D,np.min) >= 14.6
    vel('Continuous park',X,D,Z,droog & ~ver_,'Gras')
    vel('Sedge meadow',X,D,Z,droog & ver_,'Gras ver')


gazon()
ZOG = []                                  # rowing boats and swans under way: place of the bow, course, length, half width, strength


def golf(x, d):
    t = np.sin(.9*x+.5*d)+.5*np.sin(.3*x-1.1*d)
    return .0022*np.cos(1.9*x-.7*d+t)+.0017*np.sin(4.1*x+1.3*d+.6*t)


def schuim(x, d):
    """The rings behind a boat."""
    f = np.zeros(x.shape)
    for X,D,a,L,b,kracht in ZOG:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        boeg = np.exp(-((t-b-.24*np.maximum(e,0.))/(.05+.015*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.3*L))*(e > 0)
        f = np.maximum(f,kracht*boeg)
    return f


def vijver():
    """The pond: dark woodland water that mirrors the tower, with the path of the low sun."""
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .0042
    bs = g.bs
    bs.inputs['Roughness'].default_value = .035
    ramp = bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('122c27'), color('355f55')
    paden = []
    for label,deel in (('Avond',dict(evening=.75,dusk=.1)),('Ochtend',dict(dawn=.5))):
        paden.append(g.math('MULTIPLY',g.node('Attribute',attribute_name=label).outputs['Fac'],g.daily({p: deel.get(p,0.) for _,p in moments})))
    vlek = g.node('MapRange',g.noise(1.,2.6,(1.7,4.6,1.)),.52,.7,0.,1.).outputs[0]
    g.set(bs.inputs['Emission Strength'],g.math('MULTIPLY',g.math('ADD',*paden),vlek))
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    out = g.nt.nodes['Material Output'].inputs['Surface']
    spiegel = g.node('BsdfGlossy',color('b4cdbd'),.02)
    glans = g.node('MixShader',.3,out.links[0].from_socket,spiegel.outputs[0]).outputs[0]
    wit = g.node('MixShader',g.math('MULTIPLY',g.node('Attribute',attribute_name='Schuim').outputs['Fac'],.5),glans,g.node('BsdfDiffuse',color('e9f3f1')).outputs[0])
    g.set(out,wit.outputs[0])
    xs, ds = np.arange(-23.,24.,.34), np.arange(-75.,11.4,.34)
    X, D = np.meshgrid(xs,ds,indexing='ij')
    used, ob = vel('Vijver',X,D,PEIL+golf(X,D),cellen(oever(X,D) > -.6),'Fjord')
    x, d = X.ravel()[used], D.ravel()[used]
    u = x*focus/((d-lens.d)*lens.c-(PEIL-lens.z)*lens.s)
    licht = lambda plek: np.exp(-((u-plek)/(.6+.022*np.maximum(0.,8.-d)))**2)*np.clip((d+46.)/30.,0.,1.)
    for label,waarde in (('Schuim',schuim(x,d)),('Avond',licht(sunset)),('Ochtend',licht(sunrise))):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',waarde.astype(np.float32))


BRUG = (2.5,-42.95), (7.6,-41.2)          # the ends of the footbridge
PADEN = {
    'links': (Lijn([(-14.4,-72.),(-10.2,-59.),(-6.,-50.4),(-2.9,-46.2),(.2,-43.9),BRUG[0]]),1.15),
    'rechts': (Lijn([BRUG[1],(10.,-40.),(13.,-36.),(15.8,-30.4),(18.6,-24.),(20.6,-16.),(20.9,-6.),(18.8,2.4),(17.3,6.8),(15.5,9.8),(14.25,11.7)]),1.15),
    'oever': (Lijn([(-3.75,-47.),(-6.4,-42.4),(-9.2,-37.6),(-13.,-33.4),(-17.6,-29.4),(-22.,-23.),(-24.,-14.),(-23.,-4.),(-20.2,2.8),(-16.6,5.9),(-13.2,6.9)]),1.),
    'steiger': (Lijn([(-8.4,-38.6),(-7.5,-35.),(-6.3,-30.6)]),.85),
    'campus': (Lijn([(14.3,12.9),(15.,14.6),(17.,16.2),(21.,17.),(28.,17.4)]),.9),
    'bos': (Lijn([(-16.9,5.8),(-19.,9.6),(-19.2,14.6),(-15.4,17.4),(-9.,18.4),(-2.,16.4),(3.7,13.5)]),.8)}


def naast_pad(x, d):
    """Metres from the edge of the nearest path."""
    return np.min([afstand(l.p,x,d)-b/2 for l,b in PADEN.values()],axis=0)


def pad_leggen(lijn, breed, lift, m='Schelpen'):
    """A path that follows the lawn, closed down to the grass at both edges."""
    n, rij = max(2,round(lijn.lengte/.42)), (-1.,-1.,-.5,0.,.5,1.,1.)
    P = np.array([[lijn.at(lijn.lengte*min(1.,max(0.,i/n)),o*breed/2)[:2] for o in rij] for i in range(-1,n+2)])
    Z = bodem(P[...,0],P[...,1])+np.array([-.05,*[lift]*5,-.05])
    Z[[0,-1]] = bodem(P[[0,-1],:,0],P[[0,-1],:,1])-.05
    grid_mesh('Gravel',n+2,len(rij)-1,lambda i,j: xyz(float(P[i,j,0]),float(P[i,j,1]),float(Z[i,j])),m)


for i,(l,b) in enumerate(PADEN.values()):
    pad_leggen(l,b,.034+.004*i)


# --- Drawing houses -------------------------------------------------------------------------------------------------------

def vlak(f, u0, u1, z0, z1, y, m):
    """An upright panel."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def zijden(q, w, l, grens=-.24):
    """The walls of a body of w x l that show now or from the last tab: frame, length, distance to the axis, number."""
    X = q.point(0.,0.)[0]/distance
    for k in range(4):
        a = q.hoek+k*pi/2
        if cos(a)-X*sin(a) > grens:
            yield Vak(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


def rand(q, w, l, z, h, dik, m):
    """A band round a body of w x l, without a doubled corner."""
    for s in (-1,1):
        q.block(0,s*(l/2+dik/2),z+h/2,w+2*dik,dik,h,m)
        q.block(s*(w/2+dik/2),0,z+h/2,dik,l,h,m)


def dak(q, w, l, h, r, opbouw=2, m='Beton licht'):
    """A flat roof with a parapet, lights and plant."""
    rand(q,w-.16,l-.16,h,.13,.1,m)
    q.block(0,0,h+.012,w-.16,l-.16,.03,'Dakgrind')
    for i in range(opbouw):
        a, b, c = r.uniform(.4,.9), r.uniform(.3,.5), r.uniform(.16,.34)
        u = ((i+.5)/opbouw-.5)*.8*w+r.uniform(-.2,.2)
        q.block(u,r.uniform(-.12,.2)*l,h+.02+c/2,a,min(b,.5*l),c,r.choice(('Beton','Lood','Beton donker')))


def ruit(r, licht):
    return r.choice(('Kamer','Kamer','Kamer 2')) if r.random() < licht else r.choice(('Glas','Glas','Glas donker','cool'))


def blok(p, x, d, turn, w, l, lagen, hoog, muur, *, band='Beton licht', stijl='band', vak=.46, licht=.26, opbouw=3, ingang=None, z=None):
    """A building of the sixties: floors with bands of windows between slabs of concrete (band), or a grid of concrete ribs (raster)."""
    r = Random(round(97*x+31*d))
    q = Vak(p,x,d,laag(x,d,w,l,turn) if z is None else z,turn)
    H = lagen*hoog+.05
    q.block(0,0,H/2-.4,w,l,H+.8,muur)
    for f,span,uit,k in zijden(q,w,l):
        n = max(2,round((span-.24)/vak))
        t, u0 = (span-.24)/n, -(span-.24)/2
        if k%2 and stijl == 'band':                                        # the short ends are blind but for one window
            n, t, u0 = 1, .36*span, -.18*span
        for i in range(lagen):
            a, b = (i+(.08 if i == 0 and k == 0 else .32 if stijl == 'band' else .16))*hoog, (i+.8)*hoog
            vlak(f,u0-.03,-u0+.03,a-.03,b+.03,-uit-.013,'Kozijn')
            for j in range(n):
                vlak(f,u0+j*t+.018,u0+(j+1)*t-.018,a,b,-uit-.024,ruit(r,licht))
            if stijl == 'raster':
                for j in range(n+1):
                    f.block(u0+j*t,-uit-.05,(i+.5)*hoog,.06,.1,hoog-.04,band)
        if k == 0 and ingang is not None:
            u = ingang*w
            f.block(u,-uit-.3,.86*hoog,1.1,.6,.06,band)
            for s in (-1,1):
                f.vertical(u+.46*s,-uit-.52,-.3,.84*hoog,.028,'IJzer',n=6)
            vlak(f,u-.36,u+.36,.0,.78*hoog,-uit-.036,'Foyer')
            f.block(u,-uit-.045,.4*hoog,.03,.03,.76*hoog,'Kozijn')
    for i in range(1,lagen+1):
        rand(q,w,l,i*hoog-.045,.09,.05 if stijl == 'band' else .11,band)
    dak(q,w,l,H,r,opbouw)
    return q


def kooi(f, u0, u1, z0, z1, y, n, m=1, glas=None, r=lot, licht=.7, dik=.028):
    """A wall of glass in a steel frame, n panes wide and m high."""
    vlak(f,u0,u1,z0,z1,y,'Kozijn')
    t, h = (u1-u0)/n, (z1-z0)/m
    for i in range(n):
        for j in range(m):
            vlak(f,u0+i*t+dik,u0+(i+1)*t-dik,z0+j*h+dik,z0+(j+1)*h-dik,y-.011,glas or ('Foyer' if r.random() < licht else ruit(r,.3)))


# --- The drowned tower ----------------------------------------------------------------------------------------------------

group('10  •  Het torentje')
DRAAI = -.47                              # the front looks a little to the left, towards the evening sun
HB, DIK = 1.82, .38                       # half the width of the shaft, and the thickness of its walls
GAT, HART = .98, .69                      # the width of an opening and its distance from the middle
DREMPEL, GEBOORTE, LIJST = .62, 2.5, 3.66  # sill, springing line and the underside of the cornice
PUNT = 9.95                               # the tip of the spire


def klokkenkamer(q):
    """The walls round the bells, pierced by two openings on every side."""
    m, r, voet = 'Torensteen', GAT/2, PEIL-1.
    for k in range(4):
        f = Vak(q,0.,0.,0.,k*pi/2)
        e, y = (HB if k%2 == 0 else HB-DIK), -HB+DIK/2                     # the side walls stand between the front and the back
        f.block(0,y,(voet+DREMPEL)/2,2*e,DIK,DREMPEL-voet,m)
        f.block(0,y,(DREMPEL+LIJST)/2,2*(HART-r),DIK,LIJST-DREMPEL,m)
        for s in (-1,1):
            a = HART+r
            f.block(s*(a+e)/2,y,(DREMPEL+LIJST)/2,e-a,DIK,LIJST-DREMPEL,m)
            boog = [(s*HART+r*cos(pi*i/14),GEBOORTE+r*sin(pi*i/14)) for i in range(15)]
            polygon(f,[(s*HART+r,LIJST),(s*HART-r,LIJST),*boog[::-1]],-HB,DIK,m)
            archivolt(f,s*HART,-HB-.06,GEBOORTE,r,r,.15,.075,'Torensteen licht',14)
            f.block(s*HART,-HB-.02,DREMPEL-.03,GAT+.2,.2,.1,'Torensteen licht')
            f.block(s*(HART+r+.1),-HB-.035,GEBOORTE-.05,.24,.1,.1,'Torensteen licht')
            # Flat strips on the corners. Those of the front and the back carry the corner itself.
            u, w = (HB-.17,.46) if k%2 == 0 else (HB-.2,.4)
            f.block(s*u,-HB-.03,(voet+LIJST)/2,w,.06,LIJST-voet,m)
        f.block(0,-HB-.035,GEBOORTE-.05,2*(HART-r)+.06,.1,.1,'Torensteen licht')
        n = 11
        for i in range(n):                                                 # a row of dentils carries the cornice
            f.block((i-(n-1)/2)*.255,-HB-.045,LIJST-.09,.13,.09,.18,'Torensteen licht')
    rand(q,2*HB+.12,2*HB+.12,.16,.13,.05,'Torensteen licht')
    q.block(0,0,DREMPEL-.1,2*(HB-DIK),2*(HB-DIK),.08,'Hout donker')
    for z,h,uit in ((LIJST,.12,.1),(LIJST+.12,.14,.2)):
        q.block(0,0,z+h/2,2*(HB+uit),2*(HB+uit),h,'Torensteen licht')
    # Two bells, each hung where an opening in the front shows it.
    for u,v,g in ((-.3,.1,.95),(-1.02,-.72,.66)):
        z = GEBOORTE-.1
        q.block(0,v,z+.12,2*(HB-DIK),.15,.16,'Hout donker')
        lathe(q,u,v,[(z-1.02*g,.4*g),(z-.96*g,.41*g),(z-.8*g,.31*g),(z-.5*g,.235*g),(z-.26*g,.2*g),(z-.17*g,.07*g),(z+.06,.05)],'Brons',14)
        q.vertical(u,v,z-1.12*g,z-.9*g,.05*g,'IJzer',n=6)


def spits(q):
    """A flared foot, then a slender needle with eight sides, in slates with lead on the ridges."""
    z0 = LIJST+.26

    def acht(z, a, c):
        b = a-c
        return [(a,-b,z),(a,b,z),(b,a,z),(-b,a,z),(-a,b,z),(-a,-b,z),(-b,-a,z),(b,-a,z)]
    rijen = [(z0,HB+.24,.03),(z0+.05,HB+.24,.03),(z0+.36,HB-.04,.13),(z0+.76,HB-.35,.36),(z0+1.16,HB-.55,.55),(z0+1.5,HB-.66,.585),(PUNT,.05,.029)]
    ringen = [acht(z,a,c if c < .5 else .5858*a) for z,a,c in rijen]
    rings(q,ringen,'Leien')
    for i in range(8):
        for a,b in zip(ringen[4:],ringen[5:]):
            q.tube(a[i],b[i],.034,'Lood',.022,5)
    q.block(0,0,z0+.02,2*(HB+.27),2*(HB+.27),.05,'Lood')
    apo = lambda z: np.interp(z,[r[0] for r in rijen],[r[1] for r in rijen])
    for k in range(4):                                                     # a small dormer on every side
        f, z, w, h = Vak(q,0.,0.,0.,k*pi/2), z0+1.75, .4, .44
        y = -float(apo(z))-.1
        achter = -float(apo(z+h+.28))
        f.face([(-w/2,y,z),(w/2,y,z),(w/2,y,z+h),(0,y,z+h+.27),(-w/2,y,z+h)],'Lood')
        f.face([(-.32*w,y-.01,z+.06),(.32*w,y-.01,z+.06),(.32*w,y-.01,z+h-.02),(0,y-.01,z+h+.14),(-.32*w,y-.01,z+h-.02)],'reveal')
        for i in range(3):
            f.block(0,y-.02,z+.13+.12*i,.6*w,.03,.03,'Lood')
        for s in (-1,1):
            f.face([(s*w/2,y,z),(s*w/2,-float(apo(z))+.06,z),(s*w/2,-float(apo(z+h))+.06,z+h),(s*w/2,y,z+h)][::s],'Leien')
            f.face([(s*(w/2+.05),y-.05,z+h-.05),(s*(w/2+.05),-float(apo(z+h))+.08,z+h-.05),(0,achter+.06,z+h+.3),(0,y-.05,z+h+.3)][::s],'Leien')
    # Ball, cross and cock.
    lathe(q,0,0,[(PUNT-.12,.05),(PUNT-.03,.12),(PUNT+.07,.15),(PUNT+.17,.12),(PUNT+.24,.04)],'Goud',10)
    q.vertical(0,0,PUNT+.2,PUNT+.74,.024,'IJzer',n=5)
    v = Vak(q,0.,0.,PUNT+.42,.35)
    v.block(0,0,0,.44,.035,.04,'IJzer')
    haan = [(-.24,.36),(-.2,.3),(-.1,.31),(-.02,.24),(.08,.24),(.17,.31),(.2,.42),(.25,.43),(.2,.47),(.2,.53),(.15,.55),(.12,.48),(.05,.38),(-.06,.37),(-.13,.42),(-.17,.52),(-.27,.55),(-.31,.46)]
    polygon(v,haan,-.018,.036,'Goud')


p = city_parts()
klokkenkamer(p)
spits(p)
p.draw('Torentje van Drienerlo',0,0,0,DRAAI)
lichten.append(((0.,-.5,GEBOORTE+.5),105.,.2,'ffb565',False))
lichten.append(((0.,.2,DREMPEL+.4),36.,.2,'ffb565',False))



# --- The cultural centre --------------------------------------------------------------------------------------------------

group('11  •  Cultureel centrum')


def parasol(p, x, d, z, s=.62, h=1.02, m='Parasol'):
    p.vertical(x,d,z,z+h,.02,'Wit',n=5)
    lathe(p,x,d,[(z+h-.2,s),(z+h-.17,s),(z+h,.03)],m,8,pi/8)


def terras(p, x, d, z, turn, scherm=None, gasten=2):
    """A round table with chairs, some of them taken."""
    q = Vak(p,x,d,z,turn)
    q.vertical(0,0,0,.27,.025,'IJzer',n=5)
    q.vertical(0,0,.26,.29,.2,'Wit',n=10)
    if scherm:
        parasol(q,0,0,0,m=scherm)
    for i in range(3):
        a = i*tau/3+.3
        f = Vak(q,.36*cos(a),.36*sin(a),0,a-pi/2)
        f.block(0,0,.15,.17,.17,.025,'Hout')
        f.block(0,.09,.27,.17,.02,.2,'Hout')
        f.block(0,0,.07,.13,.13,.14,'IJzer')
        if i < gasten:
            zittend(f,0.,.02,.16,.5,lot.choice(zomer))


def zittend(p, u, v, z, h, jas):
    """Someone on a chair, a bench or a step. z is the height of the seat."""
    q, broek, huid = Vak(p,u,v,z,0.,h), lot.choice(broeken), lot.choice(huiden)
    for s in (-1,1):
        q.tube((.06*s,.02,.04),(.07*s,-.24,.05),.055,broek,.045,5)
        q.tube((.07*s,-.24,.05),(.07*s,-.27,-.23),.042,broek,.034,5)
        q.tube((.13*s,.02,.33),(.11*s,-.15,.16),.032,jas,.026,4)
    q.tube((0,.03,.0),(0,.05,.38),.1,jas,.12,6)
    hoofd(q,0.,.045,.38)


def hoofd(q, u, v, z, haar=None, huid=None):
    """A head on the shoulders at z, in units of the height of the body."""
    huid = huid or lot.choice(huiden)
    q.vertical(u,v,z-.01,z+.06,.034,huid,n=5)
    lathe(q,u,v,[(z+.035,.034),(z+.07,.054),(z+.12,.06),(z+.17,.05)],huid,7)
    lathe(q,u,v+.018,[(z+.085,.058),(z+.13,.068),(z+.175,.06),(z+.205,.036),(z+.213,.004)],haar or lot.choice(haren),7)


def centrum():
    """Low halls of brick round a tall one, behind a foyer of glass under a deep edge of concrete."""
    X, D, a = KUNST
    p, r = city_parts(), Random(1969)
    q = Vak(p,X,D,.03,a)
    # The foyer.
    q.block(-.9,1.35,-.2,7.1,2.7,.5,'Beton')
    for u0,u1,y in ((-4.35,2.55,.3),):
        kooi(q,u0,u1,.05,1.18,y,15,1,None,r,.8)
    kooi(Vak(q,-4.4,1.5,0.,-pi/2),-1.2,1.2,.05,1.18,0.,5,1,None,r,.8)
    q.block(-.9,1.55,.6,6.86,2.4,1.1,'Hout donker')
    for i in range(8):
        q.block(-4.3+.98*i,.08,.6,.13,.16,1.24,'Beton licht')
    q.block(-.9,1.25,1.36,7.6,3.1,.3,'Beton licht')
    q.block(-.9,1.4,1.52,7.3,2.6,.03,'Dakgrind')
    for u in (-3.4,-1.6,.2):
        q.block(u,1.5,1.6,.8,.5,.14,'Glas')
    # The hall with its stage tower.
    q.block(-.7,4.6,1.,6.4,3.8,2.6,'Baksteen')
    z = Vak(q,-.7,4.6)
    rand(z,6.4,3.8,2.06,.24,.05,'Beton licht')
    z.block(0,0,2.31,6.3,3.7,.03,'Dakgrind')
    for i in range(9):
        vlak(z,-2.95+.68*i,-2.95+.68*i+.44,1.66,1.95,-1.925,r.choice(('Kamer','Glas','Kamer 2','Glas donker')))
    t = Vak(q,.2,5.)
    t.block(0,0,1.7,2.6,2.3,3.3,'Baksteen')
    for f,span,uit,k in zijden(t,2.6,2.3):
        for i in range(6):
            f.block((i-2.5)*(span-.14)/5,-uit-.04,2.72,.14,.08,1.5,'Beton licht')
    rand(t,2.6,2.3,3.33,.16,.1,'Beton licht')
    t.block(0,0,3.37,2.58,2.28,.04,'Dakgrind')
    # A smaller hall on the right, with one large window towards the pond.
    s = Vak(q,3.55,2.2)
    s.block(0,0,.85,2.2,3.6,2.3,'Baksteen donker')
    kooi(s,-.72,.72,.3,1.55,-1.815,3,2,None,r,.9)
    for i in range(4):
        f = Vak(s,0,0,0,pi/2)
        vlak(f,-1.3+.7*i,-1.3+.7*i+.4,.35,1.45,-1.114,r.choice(('Kamer','Glas','Glas donker','Foyer')))
    rand(s,2.2,3.6,1.9,.2,.06,'Beton licht')
    s.block(0,0,2.02,2.18,3.58,.03,'Dakgrind')
    p.draw('Cultureel centrum',0,0,0)
    blok_links()
    # The terrace, two steps, and a deck on posts over the water.
    p = city_parts()
    q = Vak(p,X,D,0.,a)
    hoek = [q.point(u,v) for u,v in ((-4.8,-2.5),(4.75,-2.5),(4.75,.55),(-4.8,.55))]
    mesh('Road bed',[xyz(x,d,.055) for x,d,_ in hoek],[(0,1,2,3)],'Tegels')
    q.block(0,-2.56,-.2,9.6,.14,.55,'Beton')
    for s_ in (-1,1):
        q.block(s_*4.83,-1.1,-.3,.14,3.1,.75,'Beton')
    for i in range(38):
        q.block(-4.6+.246*i,-3.6,-.06,.222,1.92,.05,'Vlonder')
    for u in np.arange(-4.5,4.6,1.):
        for v in (-4.45,-3.1):
            q.vertical(u,v,-1.3,-.09,.055,'Hout donker',n=6)
    q.block(0,-4.5,-.13,9.2,.07,.09,'Hout')
    for i,(u,v,g) in enumerate(((-4.1,-1.55,2),(-3.,-.75,3),(-1.75,-1.6,2),(-.5,-.8,1),(.8,-1.6,3),(2.,-.8,2),(3.2,-1.65,2),(4.1,-.75,1))):
        terras(q,u,v,.055,i*1.1,('Parasol','Parasol rood','Parasol')[i%3] if i%4 != 3 else None,g)
    for i in range(6):                                                     # students on the edge of the deck, their feet over the water
        zittend(q,-3.9+1.5*i+.2*sin(5*i),-4.4,-.035,.54,lot.choice(zomer))
    # A string of bulbs over the terrace.
    top = [(-4.7+1.88*i,-2.3) for i in range(6)]
    for u,v in top:
        q.vertical(u,v,.05,1.5,.024,'IJzer',n=5)
    for (u,v),(e,_) in zip(top,top[1:]):
        lijn = [(u+(e-u)*t,v,1.48-.5*t*(1-t)) for t in np.arange(6)/5]
        for i,(m,n) in enumerate(zip(lijn,lijn[1:])):
            q.tube(m,n,.008,'IJzer',n=3)
            if i:
                q.vertical(m[0],v,m[2]-.075,m[2]-.01,.022,'Lampglas',.03,n=5)
    p.draw('Terras aan de vijver',0,0,0)
    for u,v,z,w in ((-3.2,-1.5,1.25,9.),(0.,-1.5,1.25,9.),(3.2,-1.5,1.25,9.),(-2.6,1.,.95,14.),(1.2,1.,.95,14.)):
        x, d, z = q.point(u,v,z)
        lichten.append(((x,d,z),w,.14,'ffbf78',False))


def blok_links():
    """The wing with studios on the left, and a long building of yellow brick behind it."""
    p = city_parts()
    blok(p,-15.6,11.2,.1,4.,2.6,2,.82,'Baksteen',ingang=.2,vak=.5,licht=.4)
    p.draw('Ateliers',0,0,0)


centrum()


# --- Outdoor stairs and campus --------------------------------------------------------------------------------------------

group('12  •  Campus')


def buitentrap():
    """Broad steps between the campus and the water, a place to sit."""
    X, D, a = TRAP
    p = city_parts()
    q = Vak(p,X,D,0.,a)
    n, b = 8, 3.7
    z0, z1 = PEIL+.13, HOOG+.035
    for i in range(n):
        z = z0+(z1-z0)*(i+1)/n
        q.block(0,.42*i+.21,z/2-.45,b,.42,z+.9,('Beton licht','Beton')[i%2])
    for s in (-1,1):                                                       # concrete cheeks with a planter at the top
        q.block(s*(b/2+.13),1.5,-.12,.26,3.9,.96,'Beton')
        q.block(s*(b/2+.13),3.1,.52,.5,.62,.4,'Beton licht')
    r = Random(8)
    for i,u in ((1,-1.3),(1,-.75),(2,.35),(3,-.95),(3,1.2),(4,-1.45),(4,.1),(5,.75),(5,1.3),(6,-.7),(2,1.45)):
        z = z0+(z1-z0)*(i+1)/n
        zittend(q,u,.42*i+.3,z,.5,r.choice(zomer))
    p.draw('Buitentrap',0,0,0)
    hoek = [q.point(u,v) for u,v in ((-2.3,3.36),(8.4,3.36),(8.4,5.4),(-2.3,5.4))]
    mesh('Road bed',[xyz(x,d,z1) for x,d,_ in hoek],[(0,1,2,3)],'Tegels')
    p = city_parts()
    for (x,d,_),(e,f,_) in zip(hoek,hoek[1:]+hoek[:1]):
        p.face([(x,d,z1-.9),(e,f,z1-.9),(e,f,z1),(x,d,z1)],'Beton')
    p.draw('Rand van het plein',0,0,0)
    return q


plein = buitentrap()


def spiegelhuis():
    """A cube of glass by the square."""
    p, r = city_parts(), Random(4)
    x, d, _ = plein.point(1.6,6.3)
    q = Vak(p,x,d,HOOG+.03,-.1)
    w, l, h = 3.1, 2.1, 2.1
    q.block(0,0,h/2-.3,w-.06,l-.06,h+.6,'Kozijn')
    for f,span,uit,k in zijden(q,w,l):
        n = 7 if k%2 == 0 else 5
        for i in range(n):
            for j in range(4):
                a, b, t = -span/2+span*i/n, span/n, h/4
                m = r.choice(('Spiegelglas','Spiegelglas','Spiegelglas','Kamer','Glas')) if j else r.choice(('Foyer','Glas','Foyer'))
                vlak(f,a+.02,a+b-.02,j*t+.02,(j+1)*t-.02,-uit+.005,m)
    rand(q,w-.1,l-.1,h-.02,.1,.08,'Wit')
    q.block(0,0,h+.01,w-.1,l-.1,.03,'Dakgrind')
    q.block(.5,.2,h+.14,.9,.7,.26,'Beton')
    q.block(-.9,-l/2-.35,.62,.9,.7,.05,'Wit')
    for s in (-1,1):
        q.vertical(-.9+.4*s,-l/2-.62,0,.6,.025,'IJzer',n=5)
    p.draw('Glazen gebouw',0,0,0)


spiegelhuis()


def woontoren(x, d, turn, lagen=12, hoog=.37, w=1.62, l=1.4):
    """The slim tower with student flats: balconies on the front, plain concrete with one strip of windows on the sides."""
    p, r = city_parts(), Random(64)
    q = Vak(p,x,d,laag(x,d,w,l,turn),turn)
    H = lagen*hoog+.3
    q.block(0,0,H/2-.4,w,l,H+.8,'Beton licht')
    for f,span,uit,k in zijden(q,w,l):
        for i in range(lagen):
            z = .3+i*hoog
            if k%2 == 0:
                for j in range(4):
                    u, t = (j-1.5)*span/4, span/4
                    vlak(f,u-t/2+.03,u+t/2-.03,z+.03,z+hoog-.05,-uit-.012,ruit(r,.42))
                    f.block(u,-uit-.12,z+.075,t-.05,.03,.15,r.choice(('Wit','Wit','Oker','Blauw','Wit')))
                f.block(0,-uit-.075,z-.01,span+.06,.15,.035,'Beton')
            else:
                vlak(f,-.16,.16,z+.05,z+hoog-.07,-uit-.012,ruit(r,.4))
                f.block(0,-uit-.02,z-.01,span,.04,.03,'Beton')
        if k%2 == 0:
            for j in range(5):
                f.block((j-2)*span/4,-uit-.08,H/2+.1,.035,.16,H-.3,'Beton licht')
    dak(q,w,l,H,r,1)
    q.block(.2,.1,H+.25,.6,.6,.5,'Beton')
    q.vertical(.2,.1,H+.5,H+1.05,.018,'IJzer',n=4)
    p.draw('Woontoren',0,0,0)


woontoren(8.9,27.,-.12)
p = city_parts()
blok(p,11.6,20.6,.07,12.6,2.2,3,.62,'Baksteen',ingang=-.3,opbouw=5)
p.draw('Lang gebouw van baksteen',0,0,0)
p = city_parts()
blok(p,18.4,27.4,.1,11.,2.,4,.56,'Beton',band='Beton licht',stijl='raster',opbouw=4)
blok(p,-15.8,21.8,.16,9.4,2.,3,.58,'Baksteen geel',opbouw=4)
p.draw('Gebouwen tussen de bomen',0,0,0)


def kubussen():
    """Cubes that stand on their points round a stair, as the architects of those years liked them."""
    p, r = city_parts(), Random(7)
    for u,v,n in ((0,0,2),(1.7,.2,3),(3.3,.1,2),(.9,1.6,3),(2.6,1.7,2),(4.7,1.3,3)):
        x, d = 16.4+u, 12.6+v
        q = blok(p,x,d,.78,1.42,1.42,n,.6,('Baksteen donker','Baksteen bruin')[n%2],vak=.42,opbouw=1,z=bodem(x,d-.8),stijl='raster',licht=.35)
    p.draw('Kubussen',0,0,0)


kubussen()


# --- Woods, sports grounds and the land beyond ----------------------------------------------------------------------------

group('13  •  Bossen en sportvelden')
for name in ('Sportrood','Sportgras','Zwembad'):
    bd._fade(material(name),NEVEL,.1)
for name,tone in (('Tegels ver','d8cfbf'),('Wit ver','f7f4ea')):
    bd._fade(surface(name,tone,.8),NEVEL,.1)


def grond(d):
    """The height of the open land at a depth, without the pond and the campus."""
    return float(np.interp(d,_d,_z))


def plek(u, top):
    """The ground (x, d) that appears at a place in the frame."""
    ds = np.arange(15.,150.,.5)
    d = float(np.interp(-top,[-lens.see(0.,q,grond(q))[1] for q in ds],ds))
    return u/lens.scale(d,grond(d)), d


def ovaal(u, boven, onder, half, kleur, lift, binnen_=0., uit=1., n=44):
    """A flat oval with straight sides on the ground, between two heights in the frame, or a ring of it."""
    (x,d1), (_,d0) = plek(u,boven), plek(u,onder)
    D, b = (d0+d1)/2, (d1-d0)/2
    vorm = [(np.sign(cos(t))*abs(cos(t))**.7,np.sign(sin(t))*abs(sin(t))**.86) for t in np.arange(n)*tau/n]

    def punt(i, j):
        a, e = vorm[-i%n]
        s = (binnen_,uit)[j]
        q = D+b*(e*s if s else 0.)
        return xyz(x+half*a*s,q,grond(q)+lift)
    grid_mesh('Road bed',n,1,punt,kleur)
    return x, D, half, b


BAAN = ovaal(-4.4,.4602,.4752,3.6,'Sportrood',.05,.62)                     # the running track, with the pitch inside it
ovaal(-4.4,.4602,.4752,3.6,'Sportgras',.05,0.,.62)
for f in (.63,.99):
    ovaal(-4.4,.4602,.4752,3.6,'Wit ver',.075,f-.014,f)
BAD = 3.1, *[plek(3.1,t)[1] for t in (.4785,.4655)]                        # the outdoor pool: place in the frame, front and back


def zwembad():
    """A pool of 25 metres with a children's pool, a white deck, a hedge and sunshades."""
    u, d0, d1 = BAD
    p = city_parts()
    x = u/lens.scale((d0+d1)/2,grond((d0+d1)/2))

    def vloer(name, a, b, c, e, lift, m):
        n = 6
        grid_mesh(name,1,n,lambda i,j: xyz(x+(a,b)[i],c+(e-c)*j/n,grond(c+(e-c)*j/n)+lift),m)
    vloer('Road bed',-2.5,2.5,d0,d1,.05,'Tegels ver')
    for a,b,c,e in ((-2.05,1.05,d0+1.1,d1-1.4),(1.45,2.15,d0+1.6,d1-2.6)):
        for i in range(8):
            q0, q1 = c+(e-c)*i/8, c+(e-c)*(i+1)/8
            p.face([(x+a,q0,grond(q0)+.08),(x+b,q0,grond(q0)+.08),(x+b,q1,grond(q1)+.08),(x+a,q1,grond(q1)+.08)],'Zwembad')
    for i in range(1,5):                                                   # the lanes
        a = x-2.05+.62*i
        for j in range(6):
            q0, q1 = d0+1.1+(d1-d0-2.5)*j/6, d0+1.1+(d1-d0-2.5)*(j+1)/6
            p.face([(a-.03,q0,grond(q0)+.1),(a+.03,q0,grond(q0)+.1),(a+.03,q1,grond(q1)+.1),(a-.03,q1,grond(q1)+.1)],'Wit ver')
    p.block(x+.2,d1+.7,grond(d1)+.3,3.4,.9,.9,'Wit ver')
    p.block(x+.2,d1+.7,grond(d1)+.79,3.7,1.2,.08,'Tegels ver')
    for i in range(6):
        p.block(x-1.2+.56*i,d1+.24,grond(d1)+.36,.34,.03,.4,'cool')
    for a,q in ((-2.8,.3),(-2.9,.62),(2.9,.4),(2.8,.75),(-.4,.02),(1.2,-.04)):
        parasol(p,x+a,d0+(d1-d0)*q,grond(d0+(d1-d0)*q),.42,.8,'Wit ver')
    p.draw('Buitenbad',0,0,0)
    return x


BADX = zwembad()
p = city_parts()                          # floodlight masts and a small stand by the track
for a,q in ((-1.04,-.9),(1.04,-.9),(-1.04,.95),(1.04,.95)):
    x, d = BAAN[0]+a*BAAN[2], BAAN[1]+q*BAAN[3]
    z = grond(d)
    p.vertical(x,d,z-.1,z+2.2,.035,'Lood',.022,n=5)
    p.block(x,d-.04,z+2.25,.42,.08,.16,'Tegels ver')
for i in range(3):
    d = BAAN[1]+BAAN[3]+.7+.3*i
    p.block(BAAN[0],d,grond(d)+.12+.1*i,2.6,.3,.3+.2*i,('Wit ver','Tegels ver')[i%2])
p.draw('Sportveld',0,0,0)

WOUD = []
for licht,donker in (('5a8440','3a5a2b'),('6b9446','486c31'),('4a723a','2f4f2a'),('80a04c','5a7a38'),('35593f','213f2a'),('436a42','2b4a2e'),('96a850','6f8038'),
                     ('b9a046','8a7530'),('cf9440','9c6a2c'),('b8693a','884a28')):
    bd._fade(surface('Woud '+licht,licht,.92,texture=(donker,(6.,6.,6.),.05)),NEVEL,.1)
    WOUD.append('Woud '+licht)
OPEN = [(BAAN[0],BAAN[1],BAAN[2]+1.,BAAN[3]+1.4),(BADX,(BAD[1]+BAD[2])/2,3.7,(BAD[2]-BAD[1])/2+1.9),(17.5,38.,5.,2.6),(-20.5,33.,6.,2.6),(-23.,49.,6.,3.),(24.,50.,7.,3.)]
ZICHT = [(-8.4,-.7,.4765,.4602),(1.2,5.1,.4795,.4655)]                     # between these heights lie the track and the pool: nothing in front may hide them


def vrij(x, d, z, r):
    """How high a crown may be here."""
    hoog = 99.
    for u0,u1,top,eind in ZICHT:
        k = lens.scale(d,z)
        if u0 < (x+r)*k and (x-r)*k < u1 and lens.see(x,d,z)[1] > eind:
            hoog = min(hoog,lens.at(x*k,top,d)[1]-z)
    return hoog


def kruin(p, x, d, z, r, h, m, look, n=7, bollen=0):
    """The round top of one tree of the woods, with smaller lobes on it where it stands near."""
    turn, vs = look.uniform(0,pi), []
    for t,q in ((-.1,.7),(.4,1.),(.8,.68)):
        for j in range(n):
            a, s = turn+tau*j/n, r*q*look.uniform(.86,1.14)
            vs.append((x+s*cos(a),d+s*sin(a),z+h*(t+look.uniform(-.05,.05)*(t > 0))))
    vs.append((x+look.uniform(-.1,.1)*r,d+look.uniform(-.1,.1)*r,z+h))
    fs = [(k+j,k+(j+1)%n,k+(j+1)%n+n,k+j+n) for k in (0,n) for j in range(n)]
    p.add(vs,fs+[(2*n+j,2*n+(j+1)%n,3*n) for j in range(n)],m)
    for j in range(bollen):
        a, t = 2.4*j+turn, look.uniform(.34,.82)
        q = r*(.78 if t < .6 else .5)
        kruin(p,x+q*cos(a),d-.5*q*abs(sin(a)),z+h*(t-.22),r*look.uniform(.4,.56),h*look.uniform(.36,.46),m,look,5)


def glad_tekenen(p, naam):
    ob = p.draw(naam,0,0,0)
    ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
    return ob


def tint(x, d, look):
    """Greens that change from stand to stand, with a first touch of autumn."""
    a = sin(.23*x+.11*d+1.)+sin(.09*x-.31*d+2.3)+look.gauss(0,.35)
    if a > 1.35:
        return look.choice(WOUD[6:9]+WOUD[7:10])
    if a < -.95:
        return look.choice(WOUD[4:6])
    return look.choice(WOUD[:4]+WOUD[:4]+WOUD[6:8])


look = Random(33)
for lo,hi in ((27.,33.),(33.,40.),(40.,48.),(48.,56.6)):
    p, d = city_parts(), lo
    while d < hi:
        stap = 1.3-.013*(d-26.)
        x = -(lens.reach(d)+1.)
        while x < lens.reach(d)+1.:
            a, b = x+look.uniform(-.4,.4)*stap, min(56.7,d+look.uniform(-.4,.4)*stap)
            r = look.uniform(.5,.68)*stap
            h = look.uniform(1.25,1.9)*stap*(1.-.42*glad((b-34.)/14.))
            z = grond(b)
            weide = b > 43. and sin(.21*a+2.1)+.7*sin(.46*b+.06*a) > .72
            if not weide and not any(((a-u)/w)**2+((b-v)/l)**2 < 1 for u,v,w,l in OPEN) and vrij(a,b,z,r) > .75*h:
                kruin(p,a,b,z,r,h,tint(a,b,look),look,7,5 if b < 34. else 3 if b < 44. else 0)
            x += .96*stap
        d += .8*stap
    glad_tekenen(p,'Wooded shore')


# The land of Twente: fields between woods, farms, church spires, and Hengelo on the horizon on the left.
for x,d,h,turn,kap in ((-10.5,72.,2.5,.5,'8c4c3a'),(5.4,82.,2.3,-.6,'8c4c3a'),(23.,76.,2.6,.4,'8c4c3a'),(-33.,84.,2.4,.3,'8c4c3a'),(-22.5,103.,2.9,.5,'8c4c3a'),(-7.4,112.,3.6,-.4,'74504a')):
    land.put(bd.church(h,1,wall=('b4694c' if h < 2.55 else 'd9c7a8'),roof=kap,cap='4d5a66',head='needle',slim=.9),x,d,turn)
STAD = lambda x,d: 92. < d < 131. and -33. < x*lens.scale(d,grond(d)) < -2.6
for u,top,h,w,l in ((-3.6,.4362,1.9,1.5,.7),(-7.7,.436,2.2,1.7,.8),(-9.1,.4338,3.1,.8,.8),(-11.6,.4362,2.,2.,.8),(-14.6,.4342,2.5,1.6,.8),(-18.4,.436,1.9,2.,.8)):
    x, d = plek(u,top)
    land.put(bd.skyscraper(h,w,l,style='slab' if w > 1.2 else 'stone',tone=('d9d2c6','cbb9a4','e2ddd2')[round(-u)%3],pitch=.2,storey=.24,podium=False),x,d,.25*sin(5*u))
mix = land.farmland
land.fill(kinds=lambda x,d: ('estate' if (x*7+d*3)%5 < 1.4 else 'quarter') if STAD(x,d) else mix(x,d),where=lambda x,d: d > GRENS+3.4,paving='8d9a5c',lamps=0,glow=.12,leafy=.55,
          roofs=('a65a41','8c4c3a','74504a'),walls=('b4694c','e6d3b0','d9b48e'),crops=('8fa556','a9b562','7a9549','c9bd6c','b5ab5a','9db35c'),trees=('4b6a38','66803f','3d5937','9a8f45'))
land.stats()
ds = np.arange(56.4,150.1,2.4)
grid_mesh('Valley • Weiden',16,len(ds)-1,lambda i,j: xyz((i/8-1)*(lens.reach(ds[j])+4.),float(ds[j]),grond(ds[j])-.05-.0012*(ds[j]-56.)),'Gras ver').visible_shadow = False
p, look = city_parts(), Random(91)
for _ in range(74):                                                        # copses
    d = GRENS+1.5+58.*look.random()**1.35
    u = look.uniform(-25.,25.)
    if STAD(u/lens.scale(d,grond(d)),d):
        continue
    x, a = u/lens.scale(d,grond(d)), look.uniform(.8,3.4)
    m = look.choice(WOUD[:6]+WOUD[:4]+WOUD[6:8])
    for _ in range(look.randint(7,18)):
        X, D = x+look.gauss(0,a), max(GRENS+.4,d+look.gauss(0,.45))
        s = 1.-.0042*(D-GRENS)
        kruin(p,X,D,grond(D)-.05,look.uniform(.44,.7)*s,look.uniform(.55,.95)*s,m if look.random() < .7 else look.choice(WOUD),look,6)
glad_tekenen(p,'Valley • Bosjes').visible_shadow = False
rug = bd.hills('Heuvels',[(-40,.3),(-28,.22),(-20,.34),(-13,.2),(-8,.3),(-3,.2),(2.,.34),(7.,.24),(12.,.42),(18.,.3),(25.,.44),(40,.3)],d=165.,foot=KIM-.0005,haze=.52,
               woods=('4a6350','70855a'),canopy=.09,detail=.6,seed=12)
for i,(u,h) in enumerate(((2.3,4.1),(3.8,3.6),(10.9,4.2),(12.9,3.7),(15.4,4.1))):
    x, d = plek(u,KIM+.0012)
    land.put(bd.turbine(h,angle=.3+1.1*i,tone='939da7'),x,d,-.1,sink=.06,haze=.1)


# --- Trees ----------------------------------------------------------------------------------------------------------------

group('14  •  Bomen')
ARTEN = dict(                             # tones from the shade to the light, dark core, breadth
    eik=(('3b5c2d','4d7234','678c3d','85a349','a2b24f','c2ad48'),'3b5c2d',.5),
    beuk=(('4f632f','6f7a35','98893a','bd8f3d','d39f49','dcb75f'),'6d6230',.47),
    linde=(('4c7434','6d923e','93ac48','b9b84f','d8c056','ecd070'),'4d7236',.42),
    berk=(('5b8238','7d9f43','a2b64e','c6c455','e2cb5a','eed676'),'62803b',.31),
    esdoorn=(('6b4a2b','97502f','bb5b35','d1743f','e0934a','eab25c'),'81482a',.45),
    els=(('365a30','4a7036','5f8840','789d4a','90ac52','a5b85a'),'36592f',.36),
    wilg=(('637f3d','7f9a48','9bb158','b2c266','c9d07d','d6cf74'),'5f7d3c',.52),
    den=(('27452f','35573a','486c47','608253','7a985e','8ca468'),'28482f',.36),
    riet=(('7a8f45','95a050','b1ac5d','c9b56c','a98a63','dcc39c'),'5c6b38',1.))
TINTEN = [h for t,*_ in ARTEN.values() for h in t]
blad = [foliage('Blad '+h,h) for h in TINTEN]+[foliage('Kern '+h,h,(''.join(f'{round(.62*int(h[i:i+2],16)):02x}' for i in (0,2,4)),(6.,6.,6.),.07)) for _,h,_ in ARTEN.values()]
TOON = {a: [i*6+j for j in range(6)] for i,a in enumerate(ARTEN)}
KERN = {a: len(TINTEN)+i for i,a in enumerate(ARTEN)}
kronen, takken = Batch(blad), city_parts()
surface('Schors','6d5a48',.9,texture=('42352a',(5.,5.,1.6),.02))
surface('Berkenschors','ece6da',.7,texture=('6d675f',(3.,3.,14.),.004))
surface('Dennenschors','a9683f',.9,texture=('6d422a',(5.,5.,2.),.02))


def knobbel(b, x, d, z, r, h, m, look, n=6):
    """A dark lobe inside a crown."""
    ringen = []
    for q,w in ((-.5,.8),(.42,.84)):
        turn = look.uniform(0,1.)
        ringen.append([xyz(x+r*w*g*cos(turn+tau*j/n),d+r*w*g*sin(turn+tau*j/n),z+h*q) for j in range(n) for g in (look.uniform(.84,1.16),)])
    voet, top = xyz(x,d,z-.95*h), xyz(x+.1*r*look.uniform(-1,1),d,z+h)
    for j in range(n):
        k = (j+1)%n
        b.face([voet,ringen[0][k],ringen[0][j]],m)
        b.face([ringen[0][j],ringen[0][k],ringen[1][k],ringen[1][j]],m)
        b.face([ringen[1][j],ringen[1][k],top],m)


def blaadje(p, langs, breed, l, i, smal=.6):
    kronen.face([xyz(*w) for w in (p-langs*l,p+breed*l*smal,p+langs*l,p-breed*l*smal)],i)


VORMEN = {4: [(.66,-.5,.36,7),(.64,-.05,.38,7),(.42,.32,.4,5),(.2,.62,.36,3),(0.,-.1,.62,1)], 3: [(.62,-.42,.42,6),(.52,.02,.46,5),(.3,.42,.48,3),(0.,.52,.44,1),(0.,-.2,.62,1)],
          2: [(.55,-.32,.5,5),(.42,.22,.52,4),(0.,.46,.5,1)], 1: [(.45,-.2,.6,4),(0.,.34,.6,1)], 5: [(.6,-.3,.44,5),(.44,.24,.46,4),(.1,.6,.44,2)]}


def boom(x, d, h, art='eik', n=900, *, r=None, z=None):
    """A tree: dark lobes closed in by small leaves that grow paler, and turn first, towards the light."""
    look, tonen = Random(round(x*971)+round(d*389)), TOON[art]
    z = bodem(x,d) if z is None else z
    h = min(h,vrij(x,d,z,.4*h))
    r = r or ARTEN[art][2]*h*look.uniform(.94,1.06)
    r = min(r,.66*h)
    span = TreeSpan(x,d,z,kronen)
    voet = z+dict(berk=.3,den=.56).get(art,.2)*h
    schors, dik = {'berk': ('Berkenschors',.022), 'den': ('Dennenschors',.026)}.get(art,('Schors',.032))
    takken.tube((x,d,z-.15),(x+.02*h,d,z+.42*h),dik*h,schors,.7*dik*h,6)
    if art in ('berk','den'):
        takken.tube((x+.02*h,d,z+.42*h),(x-.01*h,d,z+.9*h),.7*dik*h,schors,.005*h,5)
    for j in range(4 if n > 600 else 0):
        a = j*tau/4+look.uniform(0,1.2)
        takken.tube((x+.01*h,d,z+(.5 if art == 'den' else .26)*h),(x+.5*r*cos(a),d+.5*r*sin(a),z+look.uniform(.46,.6)*h+(.16*h if art == 'den' else 0.)),.5*dik*h,schors,.007*h,5)
    mitte, half = (voet+z+h)/2, (z+h-voet)/2
    wild = .22 if n > 600 else .12
    lobben = []
    for wijd,hoog,q,m in VORMEN[5 if art == 'den' else 4 if n > 1600 else 3 if n > 600 else 2 if n > 250 else 1]:
        a0 = look.uniform(0,tau)
        for j in range(m):
            a = a0+tau*j/m+look.uniform(-.3,.3)
            lobben.append((wijd*look.uniform(1-wild,1+.5*wild)*cos(a),wijd*look.uniform(1-wild,1+.5*wild)*sin(a),hoog+look.uniform(-wild,wild)*.7,q*look.uniform(1-wild,1+.7*wild)))
    som = sum(q*q for *_,q in lobben)
    n = round(1.75*n)
    maat = min(.2,2.15/sqrt(n))*r
    for a,c,e,q in lobben:
        cx, cd, cz = x+a*r, d+c*r, mitte+e*half
        knobbel(kronen,cx,cd,cz,q*r*.86,q*half*.88,KERN[art],look,8 if n > 1500 else 6)
        m, turn = max(5,round(n*q*q/som)), look.uniform(0,tau)
        geel = look.uniform(-.12,.16)
        for j in range(m):
            s = 1-1.55*(j+.5)/m
            f, t = sqrt(1-s*s), turn+2.39996*j
            o = Vector((f*cos(t),f*sin(t),s))
            if o.x*a+o.y*c+o.z*e < -.3 and n > 430:
                o = -o                    # no leaves deep inside the crown
            if o.y > .4 and look.random() < .62:
                continue                  # few leaves on the side that nobody sees
            g = q*look.uniform(.84,1.1)
            p = Vector((cx+o.x*g*r,cd+o.y*g*r,cz+o.z*g*half))
            langs = Vector((-o.y,o.x,0.)) if abs(o.z) < .98 else Vector((1.,0.,0.))
            langs = langs.normalized().lerp(o.cross(langs.normalized()),look.random())
            langs = (langs+o*look.uniform(-.45,.45)).normalized()
            breed = (o.cross(langs)+o*look.uniform(-.3,.3)).normalized()
            hel = (p.z-voet)/(z+h-voet)*.6+.36*max(0.,o.z)+geel+look.uniform(-.2,.2)
            blaadje(p,langs,breed,maat*look.uniform(.7,1.15),tonen[min(5,max(0,int(hel*6)))])
    span.finish()


def treurwilg(x, d, h, n=360):
    """An old weeping willow by the water."""
    look, z, tonen = Random(round(x*97)+round(d*31)), bodem(x,d), TOON['wilg']
    r = .52*h
    span = TreeSpan(x,d,z,kronen)
    takken.tube((x,d,z-.2),(x-.06*h,d,z+.4*h),.045*h,'Schors',.03*h,7)
    for j in range(6):
        a = j*tau/6+look.uniform(0,.8)
        takken.tube((x-.05*h,d,z+.34*h),(x+.5*r*cos(a),d+.5*r*sin(a),z+look.uniform(.68,.84)*h),.02*h,'Schors',.008*h,5)
    for a,c,e,q in ((0.,0.,.76,.62),(.4,.1,.7,.44),(-.42,.05,.7,.44),(.1,-.4,.66,.42),(-.05,.42,.7,.42)):
        knobbel(kronen,x+a*r,d+c*r,z+e*h,q*r*.92,.2*h,KERN['wilg'],look,7)
    for j in range(n):
        a, q = 2.39996*j, sqrt((j+.5)/n)
        p = Vector((x+.94*q*r*cos(a),d+.94*q*r*sin(a),z+h*(1.-.3*q*q)*look.uniform(.94,1.02)))
        uit = Vector((cos(a),sin(a),0.))
        lang, m = (.16+.52*q)*h*look.uniform(.7,1.1), 3+round(5*q)
        dwars = Vector((-uit.y,uit.x,0.)).lerp(uit,look.uniform(0.,.5)).normalized()
        for k in range(m):
            val = Vector((uit.x*.22*(1-k/m),uit.y*.22*(1-k/m),-1.)).normalized()
            l = .62*lang/m
            c = p+val*l*.8
            if c.z > z+.1:
                blaadje(c,(val+dwars*look.uniform(-.3,.3)).normalized(),dwars,.86*l,tonen[(5,4,3,4,2,3,2,3)[k] if look.random() < .8 else 1],.2 if k else .34)
            p = p+val*lang/m+dwars*look.uniform(-.02,.02)*h
    span.finish()


def struik(x, d, h, art='els', n=520, z=None):
    """A bush of four or five uneven lobes."""
    look, z, tonen = Random(round(x*311)+round(d*57)), bodem(x,d) if z is None else z, TOON[art]
    span = TreeSpan(x,d,z,kronen)
    m = look.choice((4,5))
    for j in range(m):
        a, q = j*tau/m+look.uniform(-.5,.5), look.uniform(.34,.56)*h
        X, D, Z = x+look.uniform(.3,.62)*h*cos(a), d+.4*h*sin(a), z+look.uniform(.26,.5)*h
        knobbel(kronen,X,D,Z,.8*q,.37*h,KERN[art],look,6)
        for i in range(n//m):
            s, t = 1-1.4*look.random(), look.uniform(0,tau)
            f = sqrt(1-s*s)
            o = Vector((f*cos(t),f*sin(t),s))
            if o.y > .5:
                continue
            langs = (Vector((-o.y,o.x,look.uniform(-.8,.8)))+o*look.uniform(-.4,.5)).normalized()
            blaadje(Vector((X+o.x*q*look.uniform(.86,1.1),D+o.y*q*look.uniform(.86,1.1),Z+.48*h*o.z)),langs,(o.cross(langs)+o*look.uniform(-.3,.3)).normalized(),
                    look.uniform(1.3,2.1)*h/sqrt(n),tonen[min(5,max(0,int((.46+.4*o.z+look.uniform(-.24,.24))*6)))])
    span.finish()


for x,d,h,art,n in (
        (-10.9,-41.4,6.7,'eik',3500),(13.5,-40.7,6.3,'eik',3300),(-14.,-51.4,3.7,'esdoorn',1300),                              # the big ones near the viewer
        (-15.8,-30.2,5.2,'berk',900),(-16.9,-28.9,4.7,'berk',800),(-8.7,-31.7,4.2,'berk',900),
        (9.4,-34.7,4.8,'berk',900),(10.7,-33.3,5.1,'berk',900),(8.5,-37.1,4.1,'berk',800),
        (17.6,-30.6,5.4,'beuk',1300),(-20.2,-24.8,5.2,'linde',1200),(-18.,-34.6,4.9,'den',900),(19.2,-36.4,5.2,'den',900),
        (21.8,-25.4,4.6,'eik',900),(22.9,-17.6,4.2,'linde',800),(23.4,-9.6,4.,'eik',700),(23.,-1.6,3.7,'beuk',700),(22.,5.4,3.4,'eik',620),(19.8,7.8,3.,'linde',620),
        (-22.6,-9.2,4.,'eik',700),(-21.6,-1.6,3.7,'beuk',700),(-19.,3.9,3.3,'eik',620),(-21.8,8.,3.4,'linde',620),(-23.,-17.4,4.4,'els',700),
        (14.8,4.9,2.9,'els',620),(17.3,.2,2.7,'wilg',620),
        (-3.5,10.8,2.4,'berk',460),(-2.3,12.3,2.7,'eik',560),(-.7,12.9,2.7,'beuk',560),(1.,13.1,2.8,'eik',560),(2.4,11.9,2.3,'linde',460),(3.,15.4,2.4,'esdoorn',420),  # behind the tower
        (-1.6,15.4,2.3,'linde',420),(.4,16.4,2.4,'eik',420),
        (10.9,15.4,1.9,'linde',360),(13.1,15.,1.8,'linde',360),(15.4,18.2,2.,'esdoorn',360),(8.7,17.7,2.3,'berk',360),(22.9,14.6,2.7,'eik',460),(24.2,19.4,2.9,'beuk',420),  # campus
        (12.2,24.6,2.7,'eik',380),(6.4,24.9,2.5,'beuk',360),(14.9,24.7,2.6,'linde',360),(20.6,22.3,2.5,'eik',360),
        (-12.9,15.6,2.5,'eik',420),(-20.,17.9,2.6,'linde',420),(-22.4,13.6,3.,'eik',460),(-11.2,19.4,2.1,'berk',360),(-20.4,9.4,2.7,'esdoorn',420),(-13.6,18.9,1.9,'linde',340)):
    boom(x,d,h,art,n)
for x,d,h in ((12.3,-13.3,4.3),(-13.9,-17.4,4.),(15.6,-26.3,4.4)):
    treurwilg(x,d,h)
look = Random(6)
for i in range(46):                                                        # the edge of the woods
    x, d = -24.5+1.09*i+look.uniform(-.4,.4), 25.3+2.2*look.random()
    if any(((x-u)/w)**2+((d-v)/l)**2 < 1 for u,v,w,l in OPEN) or vrij(x,d,grond(d),.8) < 1.5 or 12.6 < x < 24.4 and d < 29.2 or 7.6 < x < 10.2:
        continue
    boom(x,d,look.uniform(1.9,2.7),look.choice(('eik','eik','beuk','linde','berk','esdoorn','den')),300)
for x,d,h,art in ((-15.2,-47.4,1.1,'els'),(-15.9,-54.,1.2,'els'),(-12.4,-56.8,.9,'linde'),(14.8,-48.6,1.2,'els'),(15.6,-53.6,1.2,'linde'),(16.4,-45.4,1.,'beuk'),(12.6,-24.2,.9,'els'),
                  (-15.4,-23.4,1.,'els'),(-17.6,2.8,.9,'els'),(-14.8,5.6,.8,'beuk'),(11.4,8.6,.7,'els'),(13.2,7.4,.8,'esdoorn'),(9.9,10.6,.6,'els'),(-3.4,8.9,.6,'els'),(-1.4,10.4,.7,'els'),
                  (.6,10.9,.6,'beuk'),(2.7,10.6,.6,'els'),(-14.3,8.9,.6,'els'),(12.6,18.6,.6,'els'),(6.6,18.9,.6,'els'),(-5.2,15.6,.8,'els'),(4.9,17.3,.7,'beuk'),(18.9,-21.8,1.1,'els'),
                  (-2.6,20.6,.8,'els'),(1.9,21.4,.9,'beuk'),(3.2,23.4,.8,'els'),(-9.4,23.,1.,'els'),(-6.2,24.4,.9,'linde')):
    struik(x,d,h,art)


# --- Lilies and reeds -----------------------------------------------------------------------------------------------------

group('15  •  Waterlelies en riet')


def lelies(b, x, d, a, c, n, look):
    """A raft of lily pads in an oval, some of them in flower."""
    ligt = []
    for _ in range(40*n):
        t, q = look.uniform(0,tau), sqrt(look.random())
        u, v, r = x+a*q*cos(t), d+c*q*sin(t), look.uniform(.13,.27)
        if oever(u,v) < .3 or max(abs(u*cos(DRAAI)+v*sin(DRAAI)),abs(v*cos(DRAAI)-u*sin(DRAAI))) < HB+.4 or any(hypot(u-e,v-f) < .94*(r+g) for e,f,g in ligt):
            continue
        ligt.append((u,v,r))
        z, a0 = PEIL+.014+.0012*(len(ligt)%5), look.uniform(0,tau)
        b.face([(u,v,z)]+[(u+r*cos(a0+.26+i*(tau-.52)/9),v+r*sin(a0+.26+i*(tau-.52)/9),z) for i in range(10)],
               look.choice(('Lelieblad','Lelieblad','Lelieblad 2','Lelieblad 2','Lelieblad 3','Lelieblad 4' if look.random() < .4 else 'Lelieblad')))
        if look.random() < .34:
            m, e, f, k = look.choice(('Lelie','Lelie','Lelie roze')), u+.5*r, v-.35*r, look.uniform(.85,1.2)
            for i in range(14):
                t, w, h, rond = i*tau/8 if i < 8 else i*tau/6+.4, (.15 if i < 8 else .085)*k, (.07 if i < 8 else .12)*k, .04*k
                b.face([(e+.03*k*cos(t),f+.03*k*sin(t),z+.008),(e+.6*w*cos(t)+rond*sin(t),f+.6*w*sin(t)-rond*cos(t),z+.45*h),(e+w*cos(t),f+w*sin(t),z+h),
                        (e+.6*w*cos(t)-rond*sin(t),f+.6*w*sin(t)+rond*cos(t),z+.45*h)],m)
            lathe(b,e,f,[(z+.01,.05*k),(z+.06*k,.03*k)],'Leliehart',5)
        if len(ligt) == n:
            break


b, look = city_parts(), Random(12)
for x,d,a,c,n in ((-1.1,-7.4,1.7,1.5,26),(1.9,-11.6,1.5,1.8,26),(-1.9,-17.8,1.5,2.2,28),(1.1,-23.4,1.5,2.4,26),(-3.1,-1.2,.9,1.6,12),(3.3,1.,1.,2.,14),(-3.6,-26.4,2.2,1.5,20),(5.6,-28.4,1.8,1.7,24),
                  (-12.6,-8.6,2.6,3.,40),(-16.6,-12.4,1.9,2.4,26),(10.4,-5.4,2.2,2.6,34),(14.6,-2.,1.6,2.,20),(11.9,-20.4,1.8,2.2,26),(5.1,-38.6,.8,2.6,16),(6.9,-48.2,1.,2.2,14),(10.2,-55.6,1.2,2.,10),
                  (-8.6,-19.4,1.8,2.2,22),(2.4,7.2,1.6,1.1,14)):
    lelies(b,x,d,a,c,n,look)
b.draw('Waterlelies',0,0,0)


def rietkraag(x, d, h, look, n=16):
    """Reeds with their plumes, and a few bulrushes."""
    z, tonen = PEIL-.06, TOON['riet']
    for j in range(n):
        a, q = look.uniform(0,tau), .26*sqrt(look.random())
        u, v = x+q*cos(a), d+q*sin(a)
        l, over, b0 = h*look.uniform(.62,1.1), look.uniform(.02,.2)*h, look.uniform(0,tau)
        w = Vector((cos(b0),sin(b0),0.))*.021*(.6+.5*h)
        voet, top = Vector((u,v,z)), Vector((u+over*cos(a),v+over*sin(a),z+l))
        kronen.face([xyz(*(voet-w)),xyz(*(voet+w)),xyz(*top)],look.choice(tonen[:4]))
        if j%3 == 0:                      # a plume
            e = Vector((top.x+.05*h,top.y,top.z+.02))
            kronen.face([xyz(e.x-.02*h,e.y,e.z-.2*h),xyz(e.x+.035*h,e.y,e.z-.12*h),xyz(e.x+.06*h,e.y,e.z+.03*h),xyz(e.x-.035*h,e.y,e.z-.09*h)],look.choice(tonen[4:]))


def langs_oever(delen, look):
    """Reeds along pieces of the shore: from and to as shares of the outline, height."""
    n, stengels = len(VIJVER), 0
    for van,tot,h in delen:
        for i in range(round(van*n),round(tot*n)):
            (x,d), (u,v) = VIJVER[i%n], VIJVER[(i+1)%n]
            l = hypot(u-x,v-d) or 1.
            span = TreeSpan(x,d,PEIL,kronen)
            for t in (0.,.36,.7):
                o = look.uniform(.02,.42)
                X, D = x+(u-x)*t, d+(v-d)*t
                s = 1 if binnen(VIJVER,X-(v-d)/l*.15,D+(u-x)/l*.15) else -1
                if look.random() < .9:
                    rietkraag(X-s*(v-d)/l*o,D+s*(u-x)/l*o,h*look.uniform(.75,1.1),look)
                    stengels += 1
            span.finish()
    print('RIET',stengels,flush=True)


def aandeel(x, d):
    """The share of the outline nearest to a point."""
    return min(range(len(VIJVER)),key=lambda i: hypot(VIJVER[i][0]-x,VIJVER[i][1]-d))/len(VIJVER)


langs_oever([(aandeel(-20.5,-10.),aandeel(-17.6,-.6),.8),(aandeel(-15.,2.4),aandeel(-13.4,3.4),.55),(aandeel(-3.6,7.4),aandeel(2.4,9.4),.5),(aandeel(8.6,8.5),aandeel(13.4,4.6),.6),
             (aandeel(16.4,-.8),aandeel(15.4,-9.),.8),(aandeel(13.4,-15.8),aandeel(15.2,-21.),.95),(aandeel(11.6,-27.4),aandeel(7.2,-32.4),.9),(aandeel(6.1,-37.8),aandeel(6.6,-40.2),.6),
             (aandeel(7.6,-46.6),aandeel(11.6,-54.),.85),(aandeel(8.4,-54.8),aandeel(5.2,-48.4),.75),(aandeel(3.2,-39.6),aandeel(1.8,-34.4),.75),(aandeel(-1.6,-32.4),aandeel(-3.4,-31.4),.7),
             (aandeel(-9.6,-27.2),aandeel(-12.6,-22.6),.9),(aandeel(-15.4,-18.7),aandeel(-19.6,-17.6),.9)],Random(5))


# --- Jetty, boats and birds -----------------------------------------------------------------------------------------------

group('16  •  Steiger, boten en vogels')


def steiger(p, a, b, breed, z=.04):
    """Planks on posts between two points."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    q = Vak(p,*a,z,atan2(b[1]-a[1],b[0]-a[0]))
    n = round(l/.21)
    for i in range(n):
        q.block((i+.5)*l/n,0,-.025,l/n-.022,breed,.05,('Vlonder','Vlonder','Hout')[(i*7)%3 if i%5 == 0 else 0])
    for s in (-1,1):
        q.block(l/2,s*(breed/2-.12),-.09,l,.07,.08,'Hout donker')
    return q, l


p = city_parts()
q, l = steiger(p,(-6.25,-30.7),(-5.15,-21.7),1.05)
for u in np.arange(1.6,l,1.45):
    for s in (-1,1):
        q.vertical(u,s*.5,-1.3,.24 if round(u)%3 else .62,.055,'Hout donker',n=7)
        q.vertical(u,s*.5,.24 if round(u)%3 else .62,.27 if round(u)%3 else .65,.06,'Wit',n=7)
hoofd_ = steiger(p,(-7.9,-21.5),(-2.4,-20.75),1.15,.044)
for u in (.12,1.5,2.8,4.1,5.4):
    for s in (-1,1):
        hoofd_[0].vertical(u,s*.55,-1.3,.5 if u in (.12,5.4) else .2,.06,'Hout donker',n=7)
f = Vak(hoofd_[0],5.1,.42,0.)             # a post with a life-buoy
f.vertical(0,0,0,.92,.03,'Wit',n=6)
for i in range(10):
    a, c = i*tau/10, (i+1)*tau/10
    f.tube((.15*cos(a),-.05,.68+.15*sin(a)),(.15*cos(c),-.05,.68+.15*sin(c)),.042,'Rood' if i%5 < 3 else 'Wit',n=6)
p.draw('Steiger',0,0,0)


def roeiboot(p, x, d, a, L=2.5, kleur='Bootgroen', volk=0):
    """A wooden rowing boat. x, d is its middle, a the course."""
    q, n, B = Vak(p,x,d,PEIL,a), 12, .2*L
    st = []
    for i in range(n+1):
        t = 2*i/n-1
        st.append((t*L/2,B*(1-max(0.,t)**2.6)*(1-.36*max(0.,-t)**3)+.012,.2+.06*t*t+.1*max(0.,t)**2,-.12+.16*max(0.,t)**3))
    for s in (-1,1):
        for (u,b,h,k),(v,c,g,m) in zip(st,st[1:]):
            half = lambda b,h,k: (.93*b,.42*h+.58*k+.03)
            (b1,h1), (c1,g1) = half(b,h,k), half(c,g,m)
            for een,twee,drie,vier,mat in (((u,s*.5*b,k),(v,s*.5*c,m),(v,s*c1,g1),(u,s*b1,h1),kleur),((u,s*b1,h1),(v,s*c1,g1),(v,s*c,g-.05),(u,s*b,h-.05),kleur),
                                           ((u,s*b,h-.05),(v,s*c,g-.05),(v,s*(c+.012),g),(u,s*(b+.012),h),'Wit'),((u,s*(b+.012),h),(v,s*(c+.012),g),(v,s*max(.0,c-.05),g),(u,s*max(.0,b-.05),h),'Hout'),
                                           ((u,s*max(0.,b-.05),h),(v,s*max(0.,c-.05),g),(v,s*max(0.,.8*c-.03),.05),(u,s*max(0.,.8*b-.03),.05),'Hout')):
                q.face([een,twee,drie,vier][::s],mat)
            q.face([(u,0.,.05),(v,0.,.05),(v,s*max(0.,.8*c-.03),.05),(u,s*max(0.,.8*b-.03),.05)][::s],'Vlonder')
    u, b, h, k = st[0]
    q.face([(u,b,h),(u,-b,h),(u,-.93*b,.42*h+.58*k+.03),(u,-.5*b,k),(u,.5*b,k),(u,.93*b,.42*h+.58*k+.03)],kleur)
    for t in (-.3,.02,.3):
        q.block(t*L,0,.17,.17,2*B*(.86 if t < .2 else .7),.03,'Vlonder')
    if volk:
        zittend(Vak(q,.04*L,0,.185,-pi/2),0,0,0,.78,'Rood')
        zittend(Vak(q,-.32*L,0,.185,pi/2),0,0,0,.76,'Oker')
        for s in (-1,1):
            q.tube((-.02*L,s*.13,.4),(.09*L,s*(B+.95),.05),.018,'Vlonder',n=5)
            q.face([(.05*L,s*(B+.72),.12),(.11*L,s*(B+.7),.12),(.15*L,s*(B+1.2),.0),(.05*L,s*(B+1.24),.0)][::s],'Vlonder')
        ZOG.append((x+.5*L*cos(a),d+.5*L*sin(a),a,L,B,.5))
    else:
        for s in (-1,1):
            q.tube((-.34*L,s*.1,.21),(.34*L,s*.16,.215),.018,'Vlonder',n=5)
    return q


p = city_parts()
roeiboot(p,-3.5,-22.05,.13,2.5,'Bootrood')
roeiboot(p,-4.55,-25.9,1.36,2.5,'Bootgroen')
roeiboot(p,-7.05,-24.4,1.62,2.4,'Bootblauw')
for (a,c),(e,f) in (((-2.5,-21.95),(-2.42,-21.3)),((-4.3,-24.7),(-4.95,-23.9)),((-7.1,-23.2),(-6.9,-22.1))):
    p.tube((a,c,PEIL+.26),(e,f,.05),.013,'Wit',n=4)
roeiboot(p,5.6,-14.4,2.72,2.6,'Bootblauw',2)
p.draw('Roeiboten',0,0,0)


def eend(b, x, d, turn, k=.3, lijf='b3aca2', borst='6d4a34', kop='2f6d4c'):
    q = Vak(b,x,d,PEIL,turn,k)
    omtrek = ((-.5,0.),(-.3,-.2),(.12,-.25),(.4,-.13),(.48,0.),(.4,.13),(.12,.25),(-.3,.2))
    rings(q,[[(s*u+v,s*w,z) for u,w in omtrek] for z,s,v in ((-.06,.8,0.),(.1,1.,0.),(.24,.78,-.03),(.32,.3,-.1))],lijf)
    q.tube((.3,0.,.12),(.45,0.,.42),.13,borst,.08,6)
    lathe(q,.47,0.,[(.36,.05),(.44,.12),(.54,.105),(.6,.03)],kop,6)
    q.block(.63,0.,.46,.15,.09,.045,'Snavel')


def zwaan(b, x, d, turn, k=.62, veren='Gefieder'):
    q = Vak(b,x,d,PEIL,turn,k)
    omtrek = ((-.55,0.),(-.3,-.19),(.1,-.22),(.36,-.12),(.45,0.),(.36,.12),(.1,.22),(-.3,.19))
    rings(q,[[(s*u+v,s*w,z) for u,w in omtrek] for z,s,v in ((-.05,.8,0.),(.09,1.,0.),(.24,.84,-.03),(.36,.5,-.12),(.4,.14,-.22))],veren)
    hals = [(.36,.12),(.5,.32),(.45,.55),(.42,.72),(.5,.84),(.6,.82)]
    for (a,z0),(c,z1),r in zip(hals,hals[1:],(.075,.06,.052,.05,.055)):
        q.tube((a,0.,z0),(c,0.,z1),r,veren,r-.004,6)
    q.tube((.6,0.,.82),(.74,0.,.77),.034,'Snavel',.014,5)


surface('Reiger','a7b0b8',.7)
surface('Jonge zwaan','b5a99b',.7)


def reiger(b, x, d, z, turn, h=.75):
    q = Vak(b,x,d,z,turn,h)
    for s in (-1,1):
        q.tube((.02,s*.035,-.1),(0.,s*.02,.44),.013,'Snavel',n=4)
    q.tube((-.34,0.,.42),(-.1,0.,.52),.035,'Reiger',.1,6)
    q.tube((-.1,0.,.52),(.14,0.,.63),.1,'Reiger',.05,6)
    for (a,z0),(c,z1) in zip(((.12,.62),(.24,.72),(.13,.84),(.18,.95)),((.24,.72),(.13,.84),(.18,.95),(.3,.98))):
        q.tube((a,0.,z0),(c,0.,z1),.036,'Gefieder',.03,5)
    q.tube((.3,0.,.98),(.52,0.,.94),.02,'Snavel',.004,4)
    q.tube((.22,0.,.985),(.04,0.,.96),.018,'Kauw',.004,4)


def kauw(q, u, v, z, turn, k=.24):
    f = Vak(q,u,v,z,turn,k)
    f.tube((-.55,0,.3),(.3,0,.42),.13,'Kauw',.16,6)
    f.tube((.28,0,.4),(.42,0,.66),.13,'Kauw',.1,6)
    f.tube((.42,0,.66),(.66,0,.62),.045,'Kauw',.01,4)
    for s in (-1,1):
        f.tube((0,.07*s,0),(0,.05*s,.3),.02,'Kauw',n=3)


b = city_parts()
for x,d,turn,k in ((2.9,-19.4,2.7,.66),(4.,-20.5,2.5,.62)):
    zwaan(b,x,d,turn,k)
    ZOG.append((x+.4*k*cos(turn),d+.4*k*sin(turn),turn,.8,.1,.35))
for x,d,turn in ((3.6,-19.2,2.6),(4.4,-19.5,2.7),(4.9,-20.1,2.6)):
    zwaan(b,x,d,turn,.32,'Jonge zwaan')
zwaan(b,-10.4,-14.4,.5,.62)
for i,(x,d,turn) in enumerate(((-1.2,-28.6,.4),(-.6,-28.1,.6),(-1.6,-27.8,.3),(7.4,-24.4,2.2),(8.,-23.8,2.),(-9.4,-23.2,.9),(-6.4,1.2,.4),(-5.7,1.6,.5),(7.4,4.4,2.6),(8.,4.8,2.8),(5.2,-34.6,2.),(4.9,-35.6,1.6),
                               (13.,-8.6,2.9),(6.9,-45.6,1.2),(7.6,-47.,1.4))):
    eend(b,x,d,turn,.32,*(('b3aca2','6d4a34','2f6d4c'),('9a7a58','86663f','7a5c3c'))[i%2])
reiger(b,7.3,-32.5,PEIL+.06,2.6)
q = Vak(b,0,0,0,DRAAI)
for u,v,t in ((-1.5,-1.96,-1.4),(-1.05,-1.98,-1.9),(1.98,-1.2,-.2),(.4,-1.97,-1.2)):
    kauw(q,u,v,LIJST+.26,t)
b.draw('Vogels',0,0,0)


# --- Footbridge -----------------------------------------------------------------------------------------------------------

group('17  •  Voetbrug')


def voetbrug():
    """A wooden bridge with a gentle arch over the mouth of the brook."""
    (x0,d0), (x1,d1) = BRUG
    l = hypot(x1-x0,d1-d0)
    p = city_parts()
    q = Vak(p,(x0+x1)/2,(d0+d1)/2,0.,atan2(d1-d0,x1-x0))
    L, a, b = l/2+.12, bodem(x0,d0)+.05, bodem(x1,d1)+.05
    zf = lambda u: a+(b-a)*(u/L+1)/2+.62*(1-(u/L)**2)

    def ligger(u0, u1, v0, v1, laag_, hoog_, m):
        """A piece that follows the arch, between two heights above it."""
        z = [(zf(u)+o) for u in (u0,u1) for o in (laag_,hoog_)]
        vs = [(u0,v0,z[0]),(u0,v1,z[0]),(u0,v1,z[1]),(u0,v0,z[1]),(u1,v0,z[2]),(u1,v1,z[2]),(u1,v1,z[3]),(u1,v0,z[3])]
        q.add(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)],m)
    n = 27
    for i in range(n):
        ligger(-L+2*L*i/n+.012,-L+2*L*(i+1)/n-.012,-.62,.62,-.05,0.,'Vlonder')
    m = 9
    for s in (-1,1):
        for i in range(12):
            u0, u1 = -L+2*L*i/12, -L+2*L*(i+1)/12
            ligger(u0,u1,s*.55-.05,s*.55+.05,-.24,-.055,'Hout donker')
            ligger(u0,u1,s*.63-.045,s*.63+.045,.56,.615,'Hout')
            ligger(u0,u1,s*.63-.02,s*.63+.02,.3,.345,'Hout')
        for i in range(m+1):
            u = -L+.06+(2*L-.12)*i/m
            q.block(u,s*.63,zf(u)+.19,.075,.07,.73,'Hout')
    for u in (-1.35,1.35):                                                 # two trestles in the brook
        for s in (-1,1):
            q.vertical(u,s*.5,PEIL-.9,zf(u)-.2,.07,'Hout donker',n=7)
        q.block(u,0,zf(u)-.29,.12,1.3,.1,'Hout donker')
    p.draw('Voetbrug',0,0,0)
    return q, zf


brug, brughoogte = voetbrug()


# --- People, bicycles and lamps -------------------------------------------------------------------------------------------

group('18  •  Studenten, fietsen en lantaarns')
lot.seed(2026)


def staand(p, x, d, z, h, jas, turn=0., stap=0., tas=None, rok=None, hond=False):
    """Someone who stands, or walks with a stride. Looks along (sin, -cos) of turn."""
    q, broek, huid, haar = Vak(p,x,d,z,turn,h), lot.choice(broeken), lot.choice(huiden), lot.choice(haren)
    for s in (-1,1):
        q.tube((.05*s,0.,.48),(.052*s,-.5*s*stap,.25),.056,huid if rok else broek,.045,5)
        q.tube((.052*s,-.5*s*stap,.25),(.055*s,-s*stap+.03*(s*stap < 0),.03),.045,huid if rok else broek,.032,5)
        q.block(.055*s,-s*stap-.02,.02,.055,.13,.04,'Rubber')
        q.tube((.118*s,0.,.78),(.15*s,-.02+.35*s*stap,.62),.034,jas,.03,4)
        q.tube((.15*s,-.02+.35*s*stap,.62),(.14*s,-.07+.7*s*stap,.48),.028,jas,.022,4)
    if rok:
        lathe(q,0,0,[(.34,.14),(.52,.09)],rok,7)
    q.tube((0,0,.45),(0,0,.8),.088,jas,.108,6)
    hoofd(q,0.,0.,.8,haar,huid)
    if tas:
        q.block(0,.12,.64,.17,.1,.24,tas)
    if hond:
        f = Vak(q,.5,-.35,0,-pi/2)
        f.tube((-.17,0,.2),(.13,0,.21),.075,'Hout',.085,6)
        f.tube((.13,0,.22),(.24,0,.36),.05,'Hout',.05,5)
        f.tube((.22,0,.37),(.36,0,.34),.055,'Hout',.028,5)
        f.tube((-.17,0,.22),(-.3,0,.36),.022,'Hout',.01,4)
        for a in (-.13,.1):
            for s in (-1,1):
                f.tube((a,.05*s,.18),(a,.05*s,0),.024,'Hout',n=4)
        q.tube((.14,-.09,.48),(.5,-.2,.32),.006,'IJzer',n=3)


def op_gras(p, x, d, z, h, jas, turn=0., boek=True, lui=False):
    """Someone who sits on the grass with a book, or leans back on the arms."""
    q, broek, huid, haar = Vak(p,x,d,z,turn,h), lot.choice(broeken), lot.choice(huiden), lot.choice(haren)
    for s in (-1,1):
        q.tube((.06*s,0.,.075),(.1*s,-.2,.2 if s < 0 or lui else .1),.06,broek,.048,5)
        q.tube((.1*s,-.2,.2 if s < 0 or lui else .1),(.05*s,-.4 if lui else -.3,.04),.045,broek,.034,5)
        q.block(.05*s,-.43 if lui else -.33,.045,.05,.1,.06,'Rubber')
    e = .12 if lui else -.03
    q.tube((0,.02,.05),(0,.02+e,.38),.1,jas,.115,6)
    hoofd(q,0.,.02+e,.38,haar,huid)
    for s in (-1,1):
        if lui:
            q.tube((.12*s,.13,.35),(.17*s,.3,.03),.032,jas,.024,4)
        else:
            q.tube((.12*s,0.,.34),(.13*s,-.13,.2),.032,jas,.026,4)
            q.tube((.13*s,-.13,.2),(.05*s,-.22,.25),.026,huid,.02,4)
    if boek and not lui:
        for s in (-1,1):
            q.face([(0,-.23,.24),(s*.1,-.21,.27),(s*.1,-.27,.4),(0,-.29,.37)][::-s],'Wit')
            q.face([(0,-.236,.235),(s*.105,-.216,.265),(s*.105,-.278,.4),(0,-.298,.37)][::s],lot.choice(('Rood','Blauw','Oker')))


def liggend(p, x, d, z, h, jas, turn=0.):
    """Someone who lies on the stomach and reads. The head is towards -v."""
    q, broek, huid = Vak(p,x,d,z,turn,h), lot.choice(broeken), lot.choice(huiden)
    for s in (-1,1):
        q.tube((.05*s,.0,.07),(.07*s,.24,.06),.058,broek,.046,5)
        q.tube((.07*s,.24,.06),(.06*s,.34 if s < 0 else .46,.27 if s < 0 else .05),.044,broek,.032,5)
        q.tube((.12*s,-.3,.17),(.14*s,-.42,.04),.032,jas,.028,4)
        q.tube((.14*s,-.42,.04),(.05*s,-.55,.05),.026,huid,.02,4)
    q.tube((0,.02,.07),(0,-.33,.16),.095,jas,.1,6)
    q.tube((0,-.33,.18),(0,-.4,.24),.04,huid,.045,5)
    lathe(q,0,-.42,[(.2,.045),(.26,.07),(.33,.07),(.38,.03)],lot.choice(haren),7)
    for s in (-1,1):
        q.face([(0,-.52,.03),(s*.11,-.52,.045),(s*.11,-.68,.045),(0,-.68,.03)][::-s],'Wit')


def over(q, p):
    """The same axes in another mesh."""
    return Vak(p,*q.at_,q.hoek)


def kleed(p, x, d, turn, w, l, m, streep):
    """A rug that lies on the grass."""
    q, n = Vak(p,x,d,0.,turn), 6
    for i in range(n):
        u0, u1 = -w/2+w*i/n, -w/2+w*(i+1)/n
        hoek = [(u0,-l/2),(u1,-l/2),(u1,l/2),(u0,l/2)]
        q.face([(u,v,bodem(*q.point(u,v)[:2])+.045) for u,v in hoek],m if i%2 else streep)
    return q


def mand(q, u, v, z):
    q.block(u,v,z+.07,.2,.14,.14,'Hout')
    q.block(u,v,z+.146,.21,.15,.014,'Vlonder')
    q.vertical(u+.22,v+.02,z,z+.17,.03,'Bootgroen',.02,n=6)
    q.vertical(u+.31,v-.05,z,z+.06,.055,'Wit',n=8)


def fiets(p, x, d, a, z=None, k=1., kleur='IJzer', wie=None, krat=False):
    """A Dutch upright bicycle of the near size. wie names the coat of the rider."""
    q = Vak(p,x,d,bodem(x,d)+.05 if z is None else z,a,k)
    for u in (-.235,.235):
        wiel = [(u+.15*cos(i*tau/12),.155+.15*sin(i*tau/12)) for i in range(12)]
        for (b,c),(e,f) in zip(wiel,wiel[1:]+wiel[:1]):
            q.tube((b,0.,c),(e,0.,f),.0145,'Rubber',n=4)
        for i in range(4):
            t = i*tau/8+.2
            q.tube((u-.14*cos(t),0,.155-.14*sin(t)),(u+.14*cos(t),0,.155+.14*sin(t)),.004,'Lood',n=3)
    for (b,c),(e,f) in (((-.235,.155),(-.03,.14)),((-.03,.14),(-.1,.4)),((-.03,.14),(.17,.36)),((-.085,.35),(.165,.38)),((.235,.155),(.155,.46)),((-.235,.155),(-.09,.35))):
        q.tube((b,0.,c),(e,0.,f),.014,kleur,n=5)
    q.tube((.155,0,.46),(.12,0,.5),.012,'Lood',n=4)
    q.tube((.12,-.11,.5),(.12,.11,.5),.012,'IJzer',n=4)
    q.block(-.1,0.,.415,.12,.07,.03,'Hout donker')
    q.block(-.27,0,.335,.2,.075,.015,'IJzer')
    q.tube((-.385,0,.2),(-.37,0,.31),.014,'Rood',n=4)
    if krat:
        q.block(.25,0,.45,.15,.17,.11,krat)
    if not wie:
        return
    broek, huid = lot.choice(broeken), lot.choice(huiden)
    for s,(b,c) in ((-1,(.05,.2)),(1,(-.08,.09))):
        q.tube((-.09,.045*s,.44),(.06,.055*s,.34),.042,broek,.034,5)
        q.tube((.06,.055*s,.34),(b-.02,.06*s,c),.034,broek,.024,5)
        q.block(b,.06*s,c-.02,.1,.04,.03,'Rubber')
        q.tube((-.04,.085*s,.69),(.05,.1*s,.57),.026,wie,.022,4)
        q.tube((.05,.1*s,.57),(.12,.1*s,.51),.022,wie,.017,4)
    q.tube((-.09,0,.42),(-.045,0,.71),.07,wie,.082,6)
    f = Vak(q,-.04,0,0,-pi/2,.78)
    hoofd(f,0,0,.91,None,huid)


def bank(p, x, d, turn, z=None):
    """A bench of planks. It looks along -v."""
    q = Vak(p,x,d,bodem(x,d)+.02 if z is None else z,turn)
    for i in range(3):
        q.block(0,-.14+.13*i,.235,1.35,.1,.035,'Vlonder')
    for i in range(2):
        q.block(0,.2,.36+.13*i,1.35,.035,.1,'Vlonder')
    for s in (-1,1):
        q.block(.5*s,0,.1,.06,.34,.24,'Beton')
        q.tube((.5*s,.19,.2),(.5*s,.235,.56),.02,'IJzer',n=4)
    return q


def lantaarn(p, x, d, h=1.55, watt=24., z=None):
    """A slim mast under a flat disc."""
    z = bodem(x,d) if z is None else z
    p.vertical(x,d,z-.1,z+.12,.05,'IJzer',.04,n=7)
    p.vertical(x,d,z+.1,z+h,.026,'IJzer',.02,n=6)
    lathe(p,x,d,[(z+h-.02,.06),(z+h+.01,.17),(z+h+.09,.165),(z+h+.095,.0)],'Lampglas',10)
    lathe(p,x,d,[(z+h+.09,.27),(z+h+.12,.26),(z+h+.17,.05)],'IJzer',10)
    if watt:
        lichten.append(((x,d,z+h-.1),watt,.12,'ffc27a',False))


def langs(naam, s, o):
    """A place along a path: x, d, height and course."""
    lijn = PADEN[naam][0]
    x, d, a = lijn.at(s if s >= 0 else lijn.lengte+s,o)
    return x, d, bodem(x,d)+.05, a


p = city_parts()
for naam,van,stap,kant,h,w in (('links',4.2,5.3,1,1.6,52.),('rechts',2.6,5.6,-1,1.55,46.),('oever',7.4,6.2,1,1.5,42.),('campus',2.,5.,1,1.2,24.),('bos',3.,6.4,-1,1.15,20.)):
    lijn, b = PADEN[naam]
    for i,s in enumerate(np.arange(van,lijn.lengte-.6,stap)):
        x, d, _ = lijn.at(float(s),kant*(b/2+.26))
        if abs(x) < lens.reach(d)-1.5 and d > -60.:
            lantaarn(p,x,d,h,w)
for u,v in ((-1.9,3.9),(2.6,4.95),(5.6,3.7),(7.9,4.9)):
    x, d, _ = plein.point(u,v)
    lantaarn(p,x,d,1.25,28.,HOOG+.03)
x, d, _ = hoofd_[0].point(.35,.4)
lantaarn(p,x,d,1.2,30.,.05)
p.draw('Lantaarns',0,0,0)

p = city_parts()                          # bicycles
x0, d0 = -5.05,-46.1
rek = Vak(p,x0,d0,0.,atan2(4.,-2.6))
for i in range(9):
    x, d, _ = rek.point(.42*i,.72)
    if i != 5:
        fiets(p,x,d,.42+.05*sin(3*i),None,1.12,('IJzer','Bootrood','Bootblauw','IJzer','Bootgroen','Lood','IJzer','Oker','IJzer')[i],None,('Hout','Bootblauw',False,False,'Rood',False)[i%6])
    p.vertical(x+.36,d+.1,bodem(x,d)-.1,bodem(x,d)+.4,.018,'Lood',n=5)
for x,d,a,m in ((3.,-47.6,.25,'Bootblauw'),(2.75,-48.3,.1,'IJzer'),(10.3,-42.9,2.7,'Bootrood'),(-7.7,-33.6,.5,'IJzer')):
    fiets(p,x,d,a,None,1.12,m)
for naam,s,o,richting,m,jas,krat in (('links',13.6,-.24,0.,'IJzer','c9503f','Hout'),('links',9.4,.2,pi,'Bootblauw','e2ad55',False),('links',24.4,-.2,0.,'Bootrood','3f6a8f',False),
                                     ('rechts',21.,.2,pi,'IJzer','f1e6d2','Hout'),('oever',11.6,-.1,pi,'IJzer','6fa3ad',False),('rechts',33.6,-.1,0.,'Bootgroen','c9503f',False)):
    x, d, z, a = langs(naam,s,o)
    fiets(p,x,d,a+richting,z,1.12 if d < -20 else .95,m,jas,krat)
for i in range(11):                                                        # by the square
    x, d, _ = plein.point(4.2+.3*i,5.05)
    fiets(p,x,d,1.2+.06*sin(4*i),HOOG+.04,.72,('IJzer','Lood','Bootrood','IJzer','Bootblauw')[i%5])
p.draw('Fietsen',0,0,0)

p = city_parts()                          # people in the near part of the picture
for x,d,turn,w,l,m,streep,wie in (
        (-1.,-39.6,.25,1.9,1.3,'Rood','Wit',(('op',-.5,.1,.5,True),('op',.45,.2,-.6,False),('mand',.1,-.35))),
        (1.,-49.4,-.2,2.,1.35,'Blauw','Wit',(('lig',-.5,.1,.35),('op',.5,.2,-.5,True),('mand',.55,-.4))),
        (-2.8,-52.6,.3,1.8,1.3,'Oker','Parasol',(('lui',-.4,.1,.3),('lui',.35,.15,-.2),('mand',.02,-.4))),
        (11.2,-45.6,-.35,1.9,1.3,'Bootgroen','Parasol',(('op',-.45,.15,.6,True),('lig',.4,.1,-.3),('mand',-.1,-.4))),
        (-.1,-36.2,.5,1.6,1.15,'Bootblauw','Lelieblad 2',(('lig',0.,.15,.9),))):
    q = kleed(p,x,d,turn,w,l,m,streep)
    for soort,u,v,*rest in wie:
        z = bodem(*q.point(u,v)[:2])+.05
        jas = lot.choice(zomer)
        if soort == 'mand':
            mand(q,u,v,z)
        elif soort == 'lig':
            liggend(q,u,v,z,.8,jas,rest[0])
        else:
            op_gras(q,u,v,z,.8,jas,rest[0],soort == 'op' and rest[-1],soort == 'lui')
for x,d,t,soort in ((-3.7,-41.7,.4,'op'),(-3.1,-41.2,-.7,'op'),(3.1,-51.6,.2,'lui'),(-5.6,-36.4,.6,'op'),(8.7,-43.4,-.4,'lui'),(-.4,-43.,-.2,'op'),(-8.9,-49.,.5,'lui')):
    op_gras(p,x,d,bodem(x,d)+.02,.8,lot.choice(zomer),t,soort == 'op',soort == 'lui')
for naam,s,o,richting,stap,extra in (('links',18.2,.24,1,.17,dict(tas='Rood')),('links',18.5,-.22,1,-.16,{}),('links',28.4,.1,-1,.16,dict(tas='Bootblauw')),('links',6.4,-.2,1,.16,dict(rok='Oker')),
                                     ('links',6.7,.24,1,-.17,dict(tas='Bootgroen')),('rechts',4.7,.1,1,.16,dict(hond=True)),('rechts',13.2,.2,-1,.16,dict(tas='Rood')),('rechts',13.5,-.2,-1,-.16,{}),
                                     ('oever',6.6,.15,-1,.17,dict(tas='Oker')),('oever',17.2,.1,1,.16,{}),('oever',17.6,-.24,1,-.15,dict(rok='Rood')),('steiger',4.4,.1,1,.16,{})):
    x, d, z, a = langs(naam,s,o)
    staand(p,x,d,z-.01,.8,lot.choice(zomer),a+pi/2 if richting > 0 else a-pi/2,stap,**extra)
for u,v,t,stap in ((-1.4,.2,pi/2,.16),(-.9,-.22,pi/2,-.16),(1.3,.36,-.25,0.),(1.72,.38,.3,0.)):
    staand(over(brug,p),u,v,brughoogte(u),.8,lot.choice(zomer),t,stap,lot.choice(('Rood','Bootblauw',None)))
for u,v,t in ((1.3,-.1,.5),(1.75,.2,-.9)):
    staand(over(hoofd_[0],p),u,v,0.,.78,lot.choice(zomer),t)
for u in (2.9,3.5):
    zittend(over(hoofd_[0],p),u,-.5,.0,.78,lot.choice(zomer))
for x,d,t in ((-3.9,-35.6,pi-.25),(-13.6,-31.8,pi+.5),(12.9,-33.2,pi-.7)):
    q = bank(p,x,d,t)
    for u in (-.3,.25):
        zittend(q,u,.02,.25,.8,lot.choice(zomer))
p.draw('Studenten',0,0,0)

p = city_parts()                          # and on the far shore
look = Random(71)
for i in range(15):
    x, d, _ = plein.point(-1.8+9.6*look.random(),3.7+1.1*look.random())
    staand(p,x,d,HOOG+.036,.54,look.choice(zomer),look.uniform(0,tau),look.choice((0.,.15,-.15)),look.choice(('Rood','Blauw',None)))
for naam,s,o in (('rechts',26.,.2),('rechts',26.4,-.2),('rechts',38.,.1),('oever',33.,.1),('oever',42.,-.1),('bos',6.,.1),('bos',19.,0.),('campus',4.,.1)):
    x, d, z, a = langs(naam,s,o)
    staand(p,x,d,z-.01,.64 if d < 0 else .54,look.choice(zomer),a+look.choice((-1,1))*pi/2,.16,look.choice(('Rood','Blauw',None)))
for x,d,t in ((-3.9,8.9,.2),(-2.9,9.9,-.3),(1.4,10.7,.1),(11.4,9.6,.4),(12.3,9.2,-.2),(13.8,7.3,.5),(-13.6,6.6,.2),(-15.9,4.6,.4),(16.6,6.9,-.3)):
    op_gras(p,x,d,bodem(x,d)+.02,.6,look.choice(zomer),t,x > 0,x < 0)
p.draw('Studenten aan de overkant',0,0,0)


# --- Flowers and fallen leaves --------------------------------------------------------------------------------------------

group('19  •  Gras en bloemen')
veld = Batch([foliage('Spriet '+h,h) for h in ('6f9440','8fb04f','b5b55a','fffaf0','f6cf4c','c79ad6','e9b0c8')])
look = Random(44)


def pol(x, d, h, n, bloem=None):
    z = bodem(x,d)-.02
    for j in range(n):
        a, q = look.uniform(0,tau), look.uniform(0.,.13)
        u, v, b0 = x+q*cos(a), d+q*sin(a), look.uniform(0,tau)
        w, l = .016, h*look.uniform(.6,1.15)
        veld.face([xyz(u-w*cos(b0),v-w*sin(b0),z),xyz(u+w*cos(b0),v+w*sin(b0),z),xyz(u+.3*l*cos(a),v+.3*l*sin(a),z+l)],look.choice((0,0,1,1,2)))
        if bloem and j%3 == 0:
            e, f, g, r = u+.3*l*cos(a), v+.3*l*sin(a), z+l, .034
            for k in range(3):
                t = k*tau/3+b0
                veld.face([xyz(e,f,g-.02),xyz(e+r*cos(t-.7),f+r*sin(t-.7),g+.012),xyz(e+1.25*r*cos(t),f+1.25*r*sin(t),g+.02),xyz(e+r*cos(t+.7),f+r*sin(t+.7),g+.012)],bloem)


gezet = 0
while gezet < 1500:
    d = look.uniform(-59.,-20.)
    x = look.uniform(-1.,1.)*(lens.reach(d)-1.)
    e = oever(x,d)
    if e > -.35 or naast_pad(x,d) < .12:
        continue
    dicht = .16+.84*exp(-(e+.4)**2/1.2)+(.5 if sin(.7*x+.4*d)+sin(.33*x-.9*d) > .8 else 0.)
    if look.random() > dicht:
        continue
    gezet += 1
    kleur = {0: 3, 1: 4, 2: 5, 3: 3}.get(int(2.2*(sin(.5*x+1.)+sin(.41*d))+2.),6)
    pol(x,d,look.uniform(.12,.2) if e < -1.6 else look.uniform(.18,.36),7,kleur if look.random() < .42 else None)
ob = veld.flush('Terrace flowers')
ob['breeze'] = .3
p = city_parts()                          # the first leaves on the lawn under the big trees
for X,D,r,m in ((-10.9,-41.4,4.2,150),(13.5,-40.7,4.,120),(-14.,-51.4,2.6,140),(9.6,-35.,2.4,90),(-11.6,-30.6,2.4,80)):
    for _ in range(m):
        a, q, t = look.uniform(0,tau), r*sqrt(look.random()), look.uniform(0,tau)
        x, d = X+q*cos(a), D+q*sin(a)
        if oever(x,d) > -.6:
            continue
        s, z = look.uniform(.035,.06), bodem(x,d)+.055
        p.face([(x+s*cos(t),d+s*sin(t),z),(x-.6*s*sin(t),d+.6*s*cos(t),z+.012),(x-s*cos(t),d-s*sin(t),z),(x+.6*s*sin(t),d-.6*s*cos(t),z+.012)],
               look.choice(('d9b04a','c98a3a','b8693a','e2c45a')))
p.draw('Gevallen blad',0,0,0)
ob = kronen.flush('Crown clusters')
ob['breeze'] = .34
takken.draw('Crown clusters • branches',0,0,0)


# --- Water and lamps ------------------------------------------------------------------------------------------------------

group('20  •  Water en lampen')
vijver()
for i,(plek_,watt,maat,tint_,spiegel) in enumerate(lichten):
    ob = lamp(f'Licht {i}',xyz(*plek_),watt,maat,tint_)
    ob.visible_glossy = spiegel
