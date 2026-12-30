"""Zaanstad. The windmills of the Zaanse Schans across the river Zaan, looking east-north-east (75 degrees) from above the Zaandijk bank.

The order from left to right is the one seen from 52.4739 N, 4.8110 E, with the angles and distances pressed together. Bearings and distances from there:
the oil mill De Bonte Hen (18 degrees, 490 m, moved in from the far left), the saw mill Het Jonge Schaap (56, 455 m), the oil mill De Zoeker (62, 505 m),
the paint mill De Kat (75, 480 m), the Zaans Museum (93, 770 m, inland) and the mustard mill De Huisman (101, 385 m) beside the village of green houses.
Behind them lies the flat Kalverpolder. The two spires stand for Jisp and Purmerland. The caps face a west-north-westerly wind, so that the viewer
sees the sails from the front and the evening sun lights them.
De Kat follows its description: a pale thatched octagon, taken from another mill, on a gallery above low dark sheds with red-brown tiles. The outlines and colours
of the other mills, the museum, the farms and the spires are drawn from memory and kept plain. The near bank with its houses, gardens, tea houses, ditch and
drawbridge is invented in the manner of Zaandijk, and so are the boats and the lighting at night.
"""
from bisect import bisect_right
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 12., 190., 4.6
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from civic import lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments, sunrise, sunset

lot = Random(75)
lens = bd.Lens()
KIM, peil = .435, -.42                    # the horizon in the frame, and the water below the banks
polder = lens.recede(10.,-.3,172.,KIM)    # the meadows behind the dike, from its foot to the horizon
MIST = 12.,.02,172.,.52                   # the air over the polder
GRENS = 56.                               # from here on the meadows are painted on the sky


def lucht(d):
    return MIST[1]+(MIST[3]-MIST[1])*min(1.,max(0.,(d-MIST[0])/(MIST[2]-MIST[0])))**.75


def grond(d):
    """The banks and the dike are level, behind them lies the polder."""
    t = min(1.,max(0.,(d-7.8)/1.8))
    return 0. if t <= 0. else polder(d)*t*t*(3-2*t) if t < 1. else polder(d)


# --- Materials ---------------------------------------------------------------------------

def planken(name, tone, shade, bord=.105, schaduw='8b8580', kracht=.75):
    """Weatherboards. The shadow of each lap follows the height and turns every corner."""
    nt = surface(name,tone,.6,texture=(shade,(2.4,2.4,.7),.003)).node_tree
    new, link = nt.nodes.new, nt.links.new
    bs = nt.nodes['Principled BSDF']
    split, rijen, lap = new('ShaderNodeSeparateXYZ'), new('ShaderNodeMath'), new('ShaderNodeMath')
    link(new('ShaderNodeNewGeometry').outputs['Position'],split.inputs[0])
    rijen.operation, lap.operation = 'DIVIDE', 'FRACT'
    rijen.inputs[1].default_value = bord
    link(split.outputs['Z'],rijen.inputs[0])
    link(rijen.outputs[0],lap.inputs[0])
    ramp = new('ShaderNodeValToRGB')
    a, b = ramp.color_ramp.elements
    a.position, b.position = .1, .3
    a.color, b.color = color(schaduw), (1.,1.,1.,1.)
    link(lap.outputs[0],ramp.inputs[0])
    mix = new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = kracht
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])


for name,tone,shade in (('Zaans 0','3f7355','315c44'),('Zaans 1','4a8262','3a6a4e'),('Zaans 2','356658','295045'),('Zaans 3','5b8f63','48764f'),('Zaans 4','688c55','547344')):
    planken(name,tone,shade)
for name,tone,shade in (('Teer','4d4540','38312e'),('Schuurhout','6a5a4b','4f4238'),('Schuurgroen','3c5f4a','2f4b3b'),('Molengroen','4a7a5a','3a6347'),('Verweerd','8b7a66','6d5e4e'),
                        ('Bord crème','efe4c8','d8cba9')):
    planken(name,tone,shade)
for name,tone,shade in (('Riet','c2a67c','94774f'),('Riet oud','a88f72','7b6650'),('Riet grijs','b0a08a','857663'),('Riet donker','8f7658','66523c'),('Riet boerderij','7c6a50','574837')):
    surface(name,tone,.95,texture=(shade,(7.5,7.5,1.1),.02))       # thatch: the reeds run down the slope
for name,tone,shade in (('Pannen','c9633e','964429'),('Pannen oud','b0573c','803c2a'),('Pannen bruin','8f4b38','643226'),('Pannen oranje','d67446','a55130'),('Pannen blauw','59616a','3f454d')):
    city_pantiles(name,tone,shade,rib=.14,course=.12)
for name,tone,shade in (('Baksteen','a85f45','7b4131'),('Baksteen geel','c9a677','a0814f')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade,course in (('Leien','5f6b79','414b57',.115),('Koper','74a894','4f8370',.3),('Shingels','5d5046','42382f',.12)):
    city_bond(surface(name,tone,.6,texture=(shade,(1.2,1.4,2.1),.02)),course=course)
for name,tone,shade in (
        ('Wit','f7f3e8','e2ddcf'),('Crème','ecdfc2','d2c39f'),('Vlonder','a98a68','7b6242'),('Beschoeiing','7d6a55','574839'),('Hardsteen','a9aca8','7f8584'),
        ('Gras','83a550','64863c'),('Klinkers','b0765c','86543f'),('Schelpen','e0d4b8','c4b592'),('Aarde','8a6a4e','6a4f39')):
    surface(name,tone,.85,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,rough,metal in (
        ('Rood','c4392c',.5,0.),('IJzer','2f3638',.45,.35),('Rubber','26282b',.8,0.),('Eik','80593a',.6,0.),('Mast','b27c47',.45,0.),('Zwarte teer','35302e',.55,0.),
        ('Taan','a4532f',.75,0.),('Taan licht','b4633a',.75,0.),('Zeildoek','f5ead3',.75,0.),('Zeildoek 2','ead9b9',.75,0.),('Bruin doek','7f4a35',.75,0.),('Bruin doek 2','915840',.75,0.),
        ('Oker doek','d9a65a',.75,0.),('Oker doek 2','c9934a',.75,0.),('Goud','f0bd55',.3,.7),('Zink','a3abb0',.45,.2),('Haag','4f6f3a',.9,0.),('Mosterd','e0ab3e',.5,0.),
        ('Scheepsgroen','2f5a45',.45,.05),('Scheepsrood','8f2f28',.45,.05),('Scheepsblauw','2f5580',.45,.05),('Nokpan','a9543a',.8,0.),('Roede','8c3a2c',.5,0.),('Roede bruin','5b4334',.6,0.)):
    surface(name,tone,rough,metal)


def gloed(name, tone, glas=None, **kracht):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,tone,.6 if glas is None else .3,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',kracht[m],f)


gloed('Lichtraam','ffb868','7d7266',day=.06,evening=.42,dusk=1.,night=1.1,dawn=.4)
gloed('Molenraam','ffb35c','4a4a4c',day=.05,evening=.7,dusk=1.1,night=1.3,dawn=.5)
gloed('Kamer','ffb765','6b7a82',day=0.,evening=.62,dusk=1.1,night=1.3,dawn=.45)       # rooms with the lamp on, plain glass by day
gloed('Kamer 2','ffa652','75756f',day=0.,evening=.55,dusk=1.,night=1.15,dawn=.4)
ruiten = ('cool','Kamer','smoke','cool','Kamer 2','cool','Kamer','curtain','cool','Kamer','smoke','cool')


# --- Drawing in local axes ---------------------------------------------------------------

class Vak(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.hoek = turn+(into.hoek if isinstance(into,Vak) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Vak) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def stappen(a, b, stap):
    n = max(1,round(abs(b-a)/stap))
    return [a+(b-a)*i/n for i in range(n+1)]


def rond(punten, keer=3):
    """Cut the corners of a line until they are round."""
    for _ in range(keer):
        punten = [punten[0],*[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(punten,punten[1:]) for t in (.25,.75)],punten[-1]]
    return punten


class Lijn:
    """A rounded line, a shore or a path. Land lies on the left of a shore."""
    def __init__(self, punten, keer=3):
        self.punten, self.weg = rond(punten,keer), [0.]
        for a,b in zip(self.punten,self.punten[1:]):
            self.weg.append(self.weg[-1]+hypot(b[0]-a[0],b[1]-a[1]))
        self.lengte = self.weg[-1]
        self.A = np.array(self.punten)

    def at(self, s, o=0.):
        """The point o metres to the left after s metres, and the course there."""
        def op(s):
            s = min(max(s,0.),self.lengte)
            i = min(bisect_right(self.weg,s)-1,len(self.punten)-2)
            t = (s-self.weg[i])/max(1e-6,self.weg[i+1]-self.weg[i])
            (x,d), (X,D) = self.punten[i:i+2]
            return x+(X-x)*t, d+(D-d)*t
        (x,d), (X,D), (p,q) = op(s-.3), op(s+.3), op(s)
        a = atan2(D-d,X-x)
        return p-o*sin(a), q+o*cos(a), a

    def bij(self, d=None, x=None, vanaf=0.):
        """How far along the way it first reaches a depth or a distance from the middle."""
        k, doel = (1,d) if x is None else (0,x)
        for a,b,s,t in zip(self.punten,self.punten[1:],self.weg,self.weg[1:]):
            if t > vanaf and min(a[k],b[k]) <= doel <= max(a[k],b[k]) and a[k] != b[k]:
                return s+(t-s)*(doel-a[k])/(b[k]-a[k])
        return min((abs(p[k]-doel),s) for p,s in zip(self.punten,self.weg))[1]

    def ver(self, x, d):
        """Distance from the line, positive on its left. Takes arrays too."""
        P = np.stack(np.broadcast_arrays(x,d),-1).astype(float)[...,None,:]
        a, e = self.A[:-1], self.A[1:]-self.A[:-1]
        t = np.clip(((P-a)*e).sum(-1)/(e*e).sum(-1),0.,1.)
        r = P-a-t[...,None]*e
        w = np.hypot(r[...,0],r[...,1])
        i = w.argmin(-1)
        kant = e[...,0]*r[...,1]-e[...,1]*r[...,0]
        return np.take_along_axis(w*np.sign(kant),i[...,None],-1)[...,0]

    def strook(self, breed, s0=0., s1=None, stap=.8):
        """The outline of a band of this width along the line."""
        ss = stappen(s0,self.lengte if s1 is None else s1,stap)
        return [self.at(s,-breed/2)[:2] for s in ss]+[self.at(s,breed/2)[:2] for s in ss[::-1]]


def nat(X, D, rand):
    """Which of the points lie within an outline."""
    binnen = np.zeros(np.shape(X),bool)
    for (x,d),(p,q) in zip(rand,rand[1:]+rand[:1]):
        if d != q:
            binnen ^= ((D < d) != (D < q)) & (X < (p-x)*(D-d)/(q-d)+x)
    return binnen


# --- The river ---------------------------------------------------------------------------

group('09  •  De Zaan')
over = Lijn([(-40.,-13.),(-30.,-10.6),(-24.,-8.),(-20.4,-6.2),(-16.6,-5.),(-13.,-4.9),(-9.6,-4.5),(-8.4,-2.8),(-6.6,-1.4),(-4.6,-1.8),(-3.5,-3.8),(-1.,-4.5),(3.4,-4.7),(6.,-5.4),(9.,-6.2),(12.4,-7.1),
             (13.4,-7.2),(13.9,-6.2),(14.3,-3.),(15.,2.),(15.7,8.),(16.,11.),(16.1,14.),(17.5,14.),(17.4,11.),(17.1,8.),(16.4,2.),(15.7,-3.),(15.5,-6.6),(16.2,-7.9),(19.6,-9.),(24.,-10.6),(30.,-13.),(40.,-17.)])
rechts = Lijn([(40.,-18.2),(30.,-19.4),(24.,-21.2),(18.,-23.8),(13.,-26.6),(9.,-29.6),(5.6,-32.2),(3.,-33.6),(1.7,-34.),(1.3,-35.2),(1.35,-38.),(1.6,-42.),(1.3,-46.),(.2,-51.),(-.9,-57.),(-1.4,-64.),(-1.5,-86.)])
links = Lijn([(-3.5,-86.),(-3.4,-64.),(-2.9,-57.),(-1.8,-51.),(-.7,-46.),(-.35,-42.),(-.6,-38.),(-.75,-35.6),(-1.2,-34.4),(-2.8,-34.),(-6.,-33.2),(-10.,-31.8),(-15.,-29.8),(-21.,-27.8),(-28.,-26.),(-40.,-24.)])
omtrek = [*over.punten,*rechts.punten,*links.punten]
VAART = []                                # moving boats: bow, course, length, half width and strength of the wake


def golf(x, d):
    h = np.sin(.9*x+.5*d)+.5*np.sin(.3*x-1.1*d)
    return .009*np.cos(1.9*x-.7*d+h)+.005*np.sin(4.1*x+1.3*d+.6*h)+.003*np.sin(2.3*x-6.2*d)


def schuim(x, d):
    """Foam along the bow waves and behind the stern of the boats under way."""
    f = np.zeros(x.shape)
    for X,D,a,L,b,kracht in VAART:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        na = np.maximum(e-L,0.)
        boeg = np.exp(-((t-b-.2*np.maximum(e,0.))/(.12+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.1*L))*(e > 0)
        hek = .8*np.exp(-(t/(.6*b+.05*na))**2)*np.exp(-na/(.9*L))*(e > .9*L)
        f = np.maximum(f,kracht*np.maximum(boeg,hek))
    return f


def water_leggen():
    stap = .28
    xs, ds = np.arange(-40.,40.2,stap), np.arange(-86.,13.2,stap)
    X, D = np.meshgrid(xs,ds,indexing='ij')
    N = nat(X,D,omtrek)
    cel = N[:-1,:-1]|N[1:,:-1]|N[1:,1:]|N[:-1,1:]
    i, j = np.nonzero(cel)
    n = len(ds)
    hoeken = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(hoeken,return_inverse=True)
    x, d = X.ravel()[used], D.ravel()[used]
    F = schuim(x,d)
    points = [xyz(float(a),float(b),grond(float(b))+peil+float(h)) for a,b,h in zip(x,d,golf(x,d)+.02*F)]
    ob = mesh('Zaan',points,back.reshape(-1,4).tolist(),'Fjord',True)
    u = x*distance/(distance*cos(tilt)**2+d*cos(tilt)+(distance*sin(tilt)+target-peil)*sin(tilt))
    licht = lambda plek: np.exp(-((u-plek)/(.8+.03*np.maximum(0.,-d)))**2)*np.clip((d+58.)/36.,0.,1.)
    for label,waarde in (('Schuim',F),('Avond',licht(sunset)),('Ochtend',licht(sunrise))):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',waarde.astype(np.float32))


nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .018
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .085
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('22434d'), color('578693')
stil = material('Fjord').copy()           # the ditches of the polder lie still
stil.name = 'Stil water'
sloot = bd._fade(stil.copy(),MIST,.1)
sloot.name = 'Sloot'


def knoop(soort, *invoer, **eigen):
    """A shader node with its inputs: numbers, colours or outputs of other nodes."""
    k = nt.nodes.new('ShaderNode'+soort)
    for naam,waarde in eigen.items():
        setattr(k,naam,waarde)
    for i,waarde in enumerate(invoer):
        if hasattr(waarde,'node'):
            nt.links.new(waarde,k.inputs[i])
        elif waarde is not None:
            k.inputs[i].default_value = waarde
    return k


def korrel(maat, laag, hoog):
    """Noise that breaks foam and light into flecks."""
    waar = knoop('VectorMath',knoop('NewGeometry').outputs['Position'],maat,operation='MULTIPLY')
    ruis = knoop('TexNoise',waar.outputs[0])
    ruis.inputs['Scale'].default_value, ruis.inputs['Detail'].default_value = 1., 2.6
    return knoop('MapRange',ruis.outputs[0],laag,hoog).outputs[0]


zonpad = []                               # the low sun leaves a path on the water, on the other side at dawn
for label,deel in (('Avond',dict(evening=.8,dusk=.1)),('Ochtend',dict(dawn=.55))):
    k = knoop('Math',knoop('Attribute',attribute_name=label).outputs['Fac'],0.,operation='MULTIPLY')
    for f,m in moments:
        key(k.inputs[1],'default_value',deel.get(m,0.),f)
    zonpad.append(k.outputs[0])
nt.links.new(knoop('Math',knoop('Math',*zonpad,operation='ADD').outputs[0],korrel((1.5,4.2,1.),.52,.7),operation='MULTIPLY').outputs[0],shader.inputs['Emission Strength'])
shader.inputs['Emission Color'].default_value = color('ffc98a')
wit = knoop('BsdfDiffuse',color('eef6f5'))
menging = knoop('MixShader',knoop('Math',knoop('Attribute',attribute_name='Schuim').outputs['Fac'],korrel((4.6,4.6,1.),.24,.64),operation='MULTIPLY').outputs[0],shader.outputs[0],wit.outputs[0])
nt.links.new(menging.outputs[0],nt.nodes['Material Output'].inputs['Surface'])

p = city_parts()                          # low walls of planks and posts hold the banks
for oever in (over,rechts,links):
    ss = stappen(0.,oever.lengte,.7)
    for i,(a,b) in enumerate(zip(ss,ss[1:])):
        (x,d,_), (X,D,_), (e,f,h), (E,F,_) = oever.at(a), oever.at(b), oever.at(a,-.05), oever.at(b,-.05)
        z, Z = grond(d), grond(D)
        if max(d,D) > 9.7:                                                 # the inlet runs into the ditch along the dike
            continue
        p.face([(x,d,z+peil-.5),(X,D,Z+peil-.5),(X,D,Z-.01),(x,d,z-.01)],'Beschoeiing')
        p.face([(e,f,z-.07),(E,F,Z-.07),(E,F,Z+.035),(e,f,z+.035)],'Eik')
        u, v, _ = oever.at(a,.1)
        U, V, _ = oever.at(b,.1)
        p.face([(e,f,z+.035),(E,F,Z+.035),(U,V,Z+.035),(u,v,z+.035)],'Eik')
        if i%2 and f < 9.:
            p.vertical(e,f,z+peil-.4,z+.1,.045,'Eik',n=6)
p.draw('Beschoeiing',0,0,0)


# --- Parts of houses ---------------------------------------------------------------------

group('10  •  Onderdelen')
zomer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
haar = ('49342a','322a23','c9a279')
lichten, vlaggen = [], []


def zijden(q, w, l, grens=-.22):
    """The walls of a body of w x l that show now or from the last tab: frame, length, distance to the axis, number."""
    X = q.point(0.,0.)[0]/distance
    for k in range(4):
        a = q.hoek+k*pi/2
        if cos(a)-X*sin(a) > grens:
            yield Vak(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


def vlak(f, u0, u1, z0, z1, y, m):
    """An upright panel."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def raam(f, u, y, z, w, h, lijst='Wit', fijn=1, glas=None, luiken=None, luik=None):
    """A window in the wall v = y. fijn = 2 adds a sill and glazing bars, 3 small panes. luik is the width of the shutters."""
    k = .035
    vlak(f,u-w/2-k,u+w/2+k,z-k,z+h+k,y-.012,lijst)
    glas = glas or lot.choice(ruiten)
    vlak(f,u-w/2,u+w/2,z,z+h,y-.021,glas)
    if fijn > 1:
        f.block(u,y-.035,z-.05,w+.13,.07,.03,lijst)
        for t in (.36,.69) if fijn > 2 else (.53,):
            vlak(f,u-w/2+t*w-.011,u-w/2+t*w+.011,z,z+h,y-.028,lijst)
        for t in (.3,.61) if fijn > 2 else (.58,):
            vlak(f,u-w/2,u+w/2,z+t*h-.011,z+t*h+.013,y-.031,lijst)
        if fijn > 2 and h > .6 and lot.random() < .55:                     # a short curtain hides the room
            vlak(f,u-w/2,u+w/2,z,z+.27*h,y-.0245,'Crème')
    if luiken:
        b = luik or .42*w
        for t in (-1,1):
            c = u+t*(.5*w+.05+.5*b)
            vlak(f,c-b/2,c+b/2,z-.03,z+h+.03,y-.02,'Wit')
            vlak(f,c-b/2+.02,c+b/2-.02,z-.008,z+h+.008,y-.028,luiken)


def voordeur(f, u, y, h, w=.36, kleur='Scheepsgroen'):
    f.block(u,y-.1,.05,w+.2,.24,.1,'Hardsteen')
    vlak(f,u-w/2-.045,u+w/2+.045,.1,h+.3,y-.012,'Wit')
    vlak(f,u-w/2,u+w/2,.1,h,y-.021,kleur)
    vlak(f,u-w/2,u+w/2,h+.05,h+.25,y-.021,'Kamer')
    vlak(f,u-.3*w,u+.3*w,.2,.44*h,y-.028,'Wit')
    vlak(f,u-.24*w,u+.24*w,.23,.42*h,y-.034,kleur)
    vlak(f,u-.3*w,u+.3*w,.52*h,.9*h,y-.028,'Wit')


def rand(q, punten, y, dik, breed, m, uit=.02):
    """A board that follows an outline from its right foot over the top to the left one, with mitred corners."""
    n = len(punten)
    binnen, buiten = [], []
    for i,(u,z) in enumerate(punten):
        a, b = punten[max(0,i-1)], punten[min(n-1,i+1)]
        e, f = (u-a[0],z-a[1]) if i else (b[0]-u,b[1]-z), (b[0]-u,b[1]-z) if i < n-1 else (u-a[0],z-a[1])
        e, f = (tuple(v/max(1e-6,hypot(*k)) for v in k) for k in (e,f))
        s, t = -(e[1]+f[1]), e[0]+f[0]                                     # the inner side lies to the left
        k = 2/max(.5,s*s+t*t)
        binnen.append((u+s*k*breed,z+t*k*breed))
        buiten.append((u-s*k*uit,z-t*k*uit))
    for (a,b),(c,e) in zip(zip(buiten,buiten[1:]),zip(binnen,binnen[1:])):
        q.face([(a[0],y,a[1]),(b[0],y,b[1]),(e[0],y,e[1]),(c[0],y,c[1])],m)
        q.face([(a[0],y+dik,a[1]),(b[0],y+dik,b[1]),(b[0],y,b[1]),(a[0],y,a[1])],m)
        q.face([(c[0],y,c[1]),(e[0],y,e[1]),(e[0],y+dik,e[1]),(c[0],y+dik,c[1])],m)


def spiegel(half):
    """Close the right half of a gable, given from the foot to the top, into a line to the left foot."""
    return [*half,*((-u,h) for u,h in half[::-1] if u > 1e-6)]


def zadel(q, w, l, h, rise, dak, over=.07, voor=0., nok='Nokpan'):
    """A saddle roof with its ridge along l. voor shortens it behind a gable at the front."""
    a, k, v0, v1 = w/2, 2*rise/w, -l/2+voor, l/2+(.1 if voor < 0 else 0.)
    for t in (-1,1):
        q.face([(t*(a+over),v0 if t > 0 else v1,h-k*over),(t*(a+over),v1 if t > 0 else v0,h-k*over),(0,v1 if t > 0 else v0,h+rise),(0,v0 if t > 0 else v1,h+rise)],dak)
        q.block(t*(a+over-.01),(v0+v1)/2,h-k*over-.03,.07,v1-v0,.07,'Wit')
    if nok:
        q.tube((0,v0,h+rise+.01),(0,v1,h+rise+.01),.05,nok,n=6)


VORMEN = {'klok':((1.,0.),(1.,.12),(.93,.22),(.74,.34),(.57,.52),(.47,.74),(.45,.9),(.27,1.03),(0.,1.1)),
          'hals':((1.,0.),(1.,.08),(.5,.1),(.48,.92),(.32,1.05),(0.,1.15)),
          'tuit':((1.,0.),(1.,.1),(.25,.88),(.25,1.12),(0.,1.12))}


def gevel(q, soort, w, h, rise, y, muur, lijst='Wit'):
    """The wooden gables of the Zaan: pointed, bell, neck, spout and stepped, all with a white edge. y is the front of the wall."""
    a = w/2
    if soort == 'punt':
        polygon(q,[(-a,h-.02),(a,h-.02),(0,h+rise-.02)],y,.12,muur)         # just below the tiles
        k = 2*rise/w
        rand(q,[(a+.1,h-.1*k),(0,h+rise),(-a-.1,h-.1*k)],y-.13,.09,.13,lijst,.03)
        q.block(0,y-.16,h+rise+.02,.075,.06,.62,lijst)                     # the makelaar on the ridge
        lathe(q,0,y-.16,[(h+rise+.33,.02),(h+rise+.37,.055),(h+rise+.42,.055),(h+rise+.5,.01)],lijst,6)
        return
    if soort == 'trap':
        n = 4 if w < 2.7 else 5
        s = a/(n-.45)
        half = [(a,h)]
        for i in range(n):
            u = a-s*i
            half += [(u,h+.1+(rise+.1)*(i+(i > 0)*.0)/(n-1)*.98+.12)]
            half += [(max(0.,a-s*(i+1)) if i < n-1 else 0.,half[-1][1])]
    else:
        half = [(a*u,h+rise*t) for u,t in VORMEN[soort]]
    lijn = spiegel(half)
    polygon(q,[(-a,h-.02),(a,h-.02),*lijn[1:-1]],y,.12,muur)
    rand(q,lijn,y-.03,.17,.085,lijst)
    if soort == 'hals':                                                    # carved claws beside the neck
        for t in (-1,1):
            q.face([(t*u*a,y-.036,h+rise*z) for u,z in ((.96,.09),(.95,.17),(.83,.2),(.71,.29),(.63,.43),(.59,.6),(.5,.66),(.5,.11))][::t],lijst)
    if soort in ('klok','hals'):
        lathe(q,0,y+.05,[(half[-1][1]-.02,.04),(half[-1][1]+.06,.075),(half[-1][1]+.13,.05),(half[-1][1]+.24,.012)],lijst,6)


def kapel(q, u, v0, t, h, k, w, f, muur, dak='Zink'):
    """A dormer t metres up a roof of pitch k that starts at v0 and the height h."""
    v, z = v0+t, h+k*t
    back = v+f/k
    vlak(q,u-w/2,u+w/2,z,z+f,v,'Wit')
    raam(q,u,v,z+.16*f,.7*w,.68*f)
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],muur)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],muur)
    q.block(u,(v+back)/2-.03,z+f+.02,w+.12,back-v+.08,.05,dak)


def schouw(q, u, v, z0, z1, w=.24):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,lot.choice(('Baksteen','Baksteen','Baksteen geel')))
    q.block(u,v,z1,w*1.3,w*1.6,.05,'Wit')
    for s in (-1,1):
        q.vertical(u,v+s*.07,z1+.02,z1+.15,.045,'Nokpan',n=6)


def huis(p, x, d, turn, w, l, h, muur, dak, vorm='punt', *, rise=None, fijn=2, z=None, assen=3, deur=1, zijdeur=None, kapellen=0, schouwen=1, luiken=None, sok='Zwarte teer',
         lijst='Wit', ramen=True, top=None, achter='punt'):
    """A wooden house of w x l on plan and h to the eaves. Its front looks towards -v. deur is the bay of the front door, zijdeur places barn doors in a long wall."""
    q = Vak(p,x,d,grond(d) if z is None else z,turn)
    a, b = w/2, l/2
    rise = rise or .62*w
    q.block(0,0,h/2-.3,w,l,h+.6,muur)
    q.block(0,0,.03,w+.05,l+.05,.22,sok)
    for f,span,uit,k in zijden(q,w,l):
        for t in (-1,1):
            f.block(t*(span/2-.035),-uit,(h+.14)/2,.09,.03,h-.14,lijst)
        n = assen if k%2 == 0 else max(1,round(span/1.05))
        for i in range(n if ramen else 0):
            u, breed = ((i+.5)/n-.5)*(span-.16), min(.46,.62*(span-.16)/n)
            if k == 0 and i == deur:
                voordeur(f,u,-uit,min(1.02,.72*h),min(.4,breed))
            elif k%2 == 0 or lot.random() < .8:
                raam(f,u,-uit,.4,breed,min(.86,h-.62),lijst,fijn if k == 0 or fijn > 2 else 1,None,luiken if k == 0 and breed > .3 else None,min(.42*breed,.5*((span-.16)/n-breed)-.065))
        if zijdeur is not None and k%2:
            for u,m in zijdeur:
                vlak(f,u-.46,u+.46,.02,1.12,-uit-.014,lijst)
                vlak(f,u-.41,u-.012,.05,1.07,-uit-.024,m)
                vlak(f,u+.012,u+.41,.05,1.07,-uit-.024,m)
    if vorm == 'lijst':                                                    # a straight cornice before a hipped roof
        e, f = max(.03,a-.72*b), max(.03,b-.72*a)
        rings(q,[[(s*(a+.08),t*(b+.08),h+.04) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],[(s*e,t*f,h+rise) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],dak)
        q.block(0,0,h-.03,w+.2,l+.2,.12,lijst)
    else:
        zadel(q,w,l,h,rise,dak,voor=-.1 if vorm == 'punt' else .1)
        gevel(q,vorm,w,h,rise,-b-.02,muur,lijst)
        gevel(Vak(q,0,0,0,pi),achter,w,h,rise,-b-.02,muur,lijst)
        y = -b-.02
        if w > 2.1:
            for t in (-1,1):
                raam(q,t*.19*w,y,h+.13*rise,.13*w,.27*rise,lijst,fijn,None,luiken if fijn > 2 else None)
            raam(q,0,y,h+.55*rise,.1*w,.17*rise,lijst,1,top)
        else:
            raam(q,0,y,h+.2*rise,.17*w,.3*rise,lijst,fijn,top)
    k = 2*rise/w
    for i in range(kapellen):
        for s in (-1,1):
            f = Vak(q,0,0,0,s*pi/2)
            if vorm != 'lijst':
                kapel(f,((i+.5)/kapellen-.5)*.7*l,-a,.2*a,h,k,min(.62,.5*l/kapellen),.4,muur)
    for i in range(schouwen):
        v = (.24,-.22)[i%2]*l
        schouw(q,0. if vorm != 'lijst' else .2*w,v,h+.55*rise,h+rise+lot.uniform(.32,.46))
    return q


def pot(q, u, v, z, k=1.):
    """A flower pot with a round shrub."""
    lathe(q,u,v,[(z,.05*k),(z+.1*k,.065*k)],'Nokpan',6)
    lathe(q,u,v,[(z+.08*k,.05*k),(z+.16*k,.1*k),(z+.25*k,.07*k),(z+.3*k,.01)],lot.choice(('Haag','7f9d50','c9566a','5f8f4a')),6)


def mens(q, u, v, z, kleur, h=.46, hoofd=None):
    """Someone who stands still."""
    for s in (-1,1):
        q.tube((u,v+s*.075*h,z),(u,v+s*.045*h,z+.46*h),.055*h,'293445',n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,kleur,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'d9a27c',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,hoofd or lot.choice(haar),.06*h,n=6)


def lantaarn(p, x, d, h=1.25, watt=0., z=None):
    """A lamp post with a lantern on top."""
    z = grond(d) if z is None else z
    p.vertical(x,d,z,z+.16,.05,'Scheepsgroen',.03,n=6)
    p.vertical(x,d,z+.16,z+h,.022,'Scheepsgroen',n=5)
    lathe(p,x,d,[(z+h,.036),(z+h+.14,.066)],'opal',4,pi/4)
    lathe(p,x,d,[(z+h+.14,.085),(z+h+.21,.012)],'Scheepsgroen',4,pi/4)
    if watt:
        lichten.append(((x,d,z+h-.08),watt))


def steiger(p, x, d, a, l, b=.8, z=-.1, palen=True):
    """A jetty of planks on posts that starts on the bank and runs l metres along its axis."""
    q = Vak(p,x,d,z,a)
    n = max(2,round(l/.24))
    for i in range(n):
        q.block((i+.5)*l/n,0,0,l/n-.02,b,.05,'Vlonder')
    for s in (-1,1):
        q.block(l/2,s*(b/2-.1),-.055,l,.07,.06,'Eik')
        for u in stappen(.3,l-.12,1.):
            q.vertical(u,s*(b/2+.02),peil-.6-z,.2 if palen else -.02,.045,'Eik',n=6)
    return q


# --- Windmills ---------------------------------------------------------------------------

group('11  •  Molens')
WIND = -.36                               # the caps look to the left of the viewer


def wiek(k, hoek, y, naaf, L, b, kleuren, doek, deel):
    """One sail in the plane v = y: stock, boards on the side that leads, lattice and cloth. The mill turns counterclockwise."""
    c, s = cos(hoek), sin(hoek)
    roede, bord, hek = kleuren
    op = lambda t,u,v=0.: (t*c-u*s,y+v,naaf+t*s+u*c)

    def plaat(q, m):
        k.face(q,m)
        k.face([(a,e+.016,f) for a,e,f in q[::-1]],m)
    k.tube(op(0.,0.),op(L,0.),.1,roede,.055,n=4)
    for i in range(4):                                                     # the leading boards in four pieces
        t, T = L*(.15+.21*i), L*(.15+.21*(i+1)-.008)
        plaat([op(t,.05,-.035),op(T,.05,-.035),op(T,.24-.012*i,-.09),op(t,.25-.012*i,-.09)],bord)
    n = 19
    for j in range(n):
        t = L*(.13+.86*j/(n-1))
        k.tube(op(t,0.),op(t,-b),.018,hek,n=3)
    for u,r in ((-.36*b,.014),(-.68*b,.014),(-b,.022)):
        k.tube(op(.13*L,u),op(.99*L,u),r,hek,n=3)
    if doek is None:
        return
    a0, a1 = deel
    if a1-a0 < .1:                                                         # the cloth is rolled up along the stock
        k.tube(op(.17*L,-.06,-.07),op(.95*L,-.06,-.07),.055,doek[0],.03,n=5)
        return
    n = 8
    bol = lambda t,w: -.034-.06*sin(pi*min(1.,max(0.,(-w-.05)/(b-.08))))*sin(pi*min(1.,max(0.,(t/L-a0)/(a1-a0))))**.5
    for i in range(n):
        t, T = L*(a0+(a1-a0)*i/n), L*(a0+(a1-a0)*(i+1)/n)
        for j in range(3):
            u, v = -.05-(b-.08)*j/3, -.05-(b-.08)*(j+1)/3
            plaat([op(t,v,bol(t,v)),op(T,v,bol(T,v)),op(T,u,bol(T,u)),op(t,u,bol(t,u))],doek[i%2])
    if a1 < .85:
        k.tube(op(a1*L,-.05,-.05),op(a1*L,-b+.03,-.05),.05,doek[0],n=5)


def stelling(b, z, R, r, n, voet, dek='Vlonder', hek=('Wit','Scheepsgroen')):
    """The gallery on its struts. voet is the height and the radius at which they leave the body."""
    lathe(b,0,0,[(z-.1,r),(z-.1,R-.02),(z,R-.02),(z,r)],dek,n)
    lathe(b,0,0,[(z-.14,R),(z+.02,R)],hek[0],n,caps=False)
    for k in range(n):
        a, A = 2*pi*k/n, 2*pi*(k+1)/n
        e, E = (cos(a),sin(a)), (cos(A),sin(A))
        if k%2 == 0:
            b.tube((voet[1]*e[0],voet[1]*e[1],voet[0]),((R-.2)*e[0],(R-.2)*e[1],z-.12),.05,hek[1],n=4)
        b.vertical((R-.05)*e[0],(R-.05)*e[1],z,z+.5,.024,hek[1],n=4)
        for h,q,m in ((.17,.014,hek[0]),(.33,.014,hek[0]),(.5,.028,hek[0])):
            b.tube(((R-.05)*e[0],(R-.05)*e[1],z+h),((R-.05)*E[0],(R-.05)*E[1],z+h),q,m,n=3)


def molen(p, x, d, z, k, *, n=8, onder, rok, galerij, hoek, L, b, kleuren, doek, deel, kap='Riet', baard=('Molengroen','Wit','Rood'), draai=WIND, ramen=(), hekwerk=('Wit','Scheepsgroen'),
          kiel=None, kapmaat=(1.,1.,1.), naam=None):
    """A smock mill. onder and rok are (profile, finish) of the body below and above the gallery, galerij its height, radius and sides, ramen (facet, height, width, height).

    The cap stands on the last ring of rok and carries the sails of length L and width b, turned by hoek. All in metres of De Kat, k is the scale.
    """
    q = Vak(p,x,d,z,0.,k)
    rot = pi/n if n%4 == 0 else 0.
    if onder:
        lathe(q,0,0,onder[0],onder[1],n,rot)
    lathe(q,0,0,rok[0],rok[1],n,rot)
    top, straal = rok[0][-1]
    for i in range(n if kiel else 0):                                      # boards or ridges on the corners of the body
        a = rot+2*pi*i/n
        for (h,r),(H,R) in zip(rok[0],rok[0][1:]):
            q.tube((r*cos(a),r*sin(a),h),(R*cos(a),R*sin(a),H),.034,kiel,n=4)
    alles = [*(onder[0] if onder else ()),*rok[0]]
    for i,h,w,hoog in ramen:
        r = next(r+(S-r)*(h-e)/(E-e) for (e,r),(E,S) in zip(alles,alles[1:]) if e <= h < E)*cos(pi/n)
        f = Vak(q,0,0,0,2*pi*i/n)
        if hoog > .6:
            vlak(f,-w/2-.05,w/2+.05,h,h+hoog+.05,-r-.03,'Wit')
            vlak(f,-w/2,w/2,h,h+hoog,-r-.045,'Molengroen')
        else:
            raam(f,0,-r-.03,h,w,hoog,'Wit',2,'Molenraam')
    if galerij:
        h, R, m = galerij
        r = next(r+(S-r)*(h-.95-e)/(E-e) for (e,r),(E,S) in zip(alles,alles[1:]) if e <= h-.95 < E)
        stelling(q,h,R,.6*r,m,(h-.95,r*cos(pi/n)+.02),hek=hekwerk)
    # The cap, shaped like a boat upside down, with its painted front.
    c = Vak(q,0,0,0,draai)
    B, D, H = (straal*v for v in kapmaat)
    lathe(c,0,0,[(top-.03,straal+.07),(top+.11,straal+.09)],hekwerk[0],24)
    romp_ = ((-1.12,.74,1.12),(-.86,.92,1.3),(-.3,1.04,1.4),(.3,1.02,1.3),(.84,.86,1.04),(1.22,.62,.76),(1.42,.38,.5))
    rings(c,[[(B*w*cos(t),D*v,top+.08+H*h*sin(t)**.8) for t in (pi*i/12 for i in range(13))] for v,w,h in romp_],kap)
    naaf = top+.08+.68*H
    for grow,y,m in ((.07,-1.17*D,baard[1]),(-.03,-1.17*D-.035,baard[0])):
        boog = [((.78*B+grow)*cos(t),top+.1+(1.12*H+grow)*sin(t)**.8) for t in (pi*i/12 for i in range(13))]
        polygon(c,[(-.78*B-grow,top+.02-grow),(.78*B+grow,top+.02-grow),*boog],y,.1,m)
    y = -1.17*D-.09
    polygon(c,[(-.64*B,top+.1),(-.58*B,top-.17),(-.3*B,top-.3),(0,top-.21),(.3*B,top-.3),(.58*B,top-.17),(.64*B,top+.1)],y,.05,baard[1])
    polygon(c,[(-.54*B,top+.05),(-.49*B,top-.12),(-.28*B,top-.22),(0,top-.14),(.28*B,top-.22),(.49*B,top-.12),(.54*B,top+.05)],y-.02,.05,baard[2])
    voor = -1.17*D-.58
    c.tube((0,-.9*D,naaf),(0,voor-.12,naaf),.17,'Zwarte teer',.14,n=10)
    c.block(0,voor,naaf,.34,.36,.34,baard[2])
    c.tube((0,voor-.17,naaf),(0,voor-.27,naaf),.1,'Goud',n=10)
    for i in range(4):
        wiek(c,hoek+i*pi/2,voor+.05-.1*(i%2),naaf,L,b,kleuren,doek,deel)
    # Tail pole and braces, down to the gallery or the ground behind the mill.
    h, R = (galerij[0]+.32,galerij[1]-.42) if galerij else (.3,2.3)
    c.tube((0,1.16*D,top+.45*H),(0,R,h),.07,hekwerk[0],n=4)
    for s in (-1,1):
        c.tube((s*1.32*B,.2*D,top+.24),(s*.1,R-.08,h+.24),.045,hekwerk[0],n=4)
        c.tube((s*.5*B,1.*D,top+.4),(s*.07,R-.24,h+.9),.038,hekwerk[0],n=4)
    c.tube((-1.42*B,.2*D,top+.24),(1.42*B,.2*D,top+.24),.05,hekwerk[0],n=4)
    c.tube((-.28,R+.08,h+.12),(.28,R+.08,h+.12),.05,baard[0],n=8)
    q.naaf = c.point(0,voor,naaf)
    return q


def vat(p, x, d, z, m, r=.14, h=.34):
    """A barrel. m is the colour of what lies in it."""
    lathe(p,x,d,[(z,.84*r),(z+.5*h,r),(z+h,.84*r)],'Eik',9)
    lathe(p,x,d,[(z+h,.72*r),(z+h+.035,.4*r)],m,9)


KX, KD = 0., .2                           # De Kat
p = city_parts()
molen(p,KX,KD,0.,1.,onder=(((-.1,2.04),(3.42,1.88)),'Teer'),rok=(((3.4,1.72),(4.5,1.5),(5.8,1.28),(7.2,1.1)),'Riet'),galerij=(3.46,2.95,24),hoek=pi/4+.07,L=4.15,b=.84,
            kleuren=('Roede','Wit','Crème'),doek=('Taan','Taan licht'),deel=(.16,.8),kap='Riet oud',baard=('Molengroen','Wit','Rood'),kiel='Riet grijs',
            ramen=((-1,4.2,.34,.44),(0,4.2,.34,.44),(1,3.5,.46,.86),(-1,5.7,.28,.36),(0,5.7,.28,.36),(1,5.7,.28,.36),(0,2.72,.4,.44),(-1,2.72,.4,.44),(1,2.72,.4,.44)))
p.draw('De Kat',0,0,0)
p = city_parts()                          # the low sheds around its foot, tarred boards under red-brown tiles
huis(p,KX+1.5,KD-2.45,pi/2,2.5,4.5,1.34,'Teer','Pannen bruin','punt',rise=1.25,fijn=2,schouwen=0,zijdeur=((-1.,'Scheepsgroen'),(1.15,'Scheepsgroen')),deur=9)
huis(p,KX-2.05,KD-2.05,0.,2.1,3.4,1.26,'Teer','Pannen oud','punt',rise=1.3,fijn=2,schouwen=0,assen=3,deur=1)
huis(p,KX+4.5,KD-2.3,0.,1.4,2.5,1.,'Schuurhout','Pannen bruin','punt',rise=.9,fijn=1,schouwen=1,assen=2,deur=0)
q = steiger(p,KX+.55,-4.45,-pi/2,1.9,1.6)
for i,(u,v,m) in enumerate(((.5,-.5,'d2a03a'),(.8,-.2,'b23c2c'),(.55,.15,'2f5f8f'),(.86,.45,'4f7f4a'),(.3,.55,'e9dfc6'),(1.15,-.55,'8a4a2e'),(1.2,.1,'d2a03a'))):
    x, d, h = q.point(u,v)
    vat(p,x,d,h+.02,m)
p.draw('De Kat • schuren',0,0,0)

ZX, ZD = -6.4, 3.4                        # De Zoeker, set back behind a small harbour
p = city_parts()
molen(p,ZX,ZD,0.,.745,onder=(((-.1,2.2),(2.9,2.02)),'Molengroen'),rok=(((2.88,1.84),(4.2,1.52),(5.6,1.3),(7.5,1.12)),'Riet donker'),galerij=(2.94,3.,20),hoek=pi/4-.3,L=3.95,b=.8,
      kleuren=('Roede bruin','Mosterd','Wit'),doek=('Zeildoek','Zeildoek 2'),deel=(.16,.94),kap='Shingels',baard=('Scheepsrood','Wit','Mosterd'),hekwerk=('Crème','Schuurhout'),
      kapmaat=(1.,1.08,.94),ramen=((-1,3.9,.32,.42),(0,3.9,.32,.42),(1,3.9,.32,.42),(0,5.8,.28,.36),(-1,5.8,.28,.36),(0,1.4,.5,.56),(-1,1.4,.5,.56)),draai=WIND+.06)
huis(p,ZX+.55,ZD-2.35,0.,2.7,2.6,1.16,'Schuurgroen','Pannen','punt',rise=1.5,fijn=2,schouwen=1,deur=0)
huis(p,ZX-1.75,ZD-1.75,pi/2,1.7,2.2,.94,'Teer','Pannen bruin','punt',rise=.95,fijn=1,schouwen=0,deur=9)
steiger(p,ZX+.5,-1.6,-1.75,1.5,.7)
p.draw('De Zoeker',0,0,0)

JX, JD = -11.9, -.5                       # Het Jonge Schaap, a saw mill with six sides between its open sheds
p = city_parts()
molen(p,JX,JD,0.,.76,n=6,onder=(((-.1,2.),(3.,1.9)),'Schuurhout'),rok=(((2.98,1.8),(4.4,1.52),(5.8,1.32),(7.4,1.16)),'Verweerd'),galerij=(3.04,2.9,18),hoek=.2,L=3.95,b=.78,
      kleuren=('Roede bruin','Wit','Crème'),doek=('Bruin doek','Bruin doek 2'),deel=(.16,.6),kap='Pannen blauw',baard=('Scheepsblauw','Wit','Rood'),hekwerk=('Wit','Eik'),kiel='Wit',
      kapmaat=(1.,1.12,.88),ramen=((0,4.,.36,.46),(-1,4.,.36,.46),(1,4.,.36,.46),(0,5.9,.3,.36)),draai=WIND-.05)


def zaagschuur(p, x, d, w, l, h, rise, n):
    """An open saw shed: a tiled roof on posts over a floor full of timber."""
    q = Vak(p,x,d,0.,0.)
    for t in (-1,1):
        q.block(0,t*(l/2-.06),h-.08,w,.1,.16,'Schuurhout')
        q.face([(-w/2-.12,t*(l/2+.1),h-.06),(w/2+.12,t*(l/2+.1),h-.06),(w/2+.12,0,h+rise),(-w/2-.12,0,h+rise)][::-t],'Pannen')
        for i in range(n+1):
            q.block(-w/2+.06+i*(w-.12)/n,t*(l/2-.06),h/2-.05,.11,.11,h+.1,'Wit' if t < 0 else 'Schuurhout')
    for s in (-1,1):
        q.face([(s*w/2,-l/2,h-.06),(s*w/2,l/2,h-.06),(s*w/2,0,h+rise-.04)][::s],'Schuurhout')
        f = Vak(q,0,0,0,s*pi/2)
        rand(f,[(l/2+.12,h-.1),(0,h+rise+.02),(-l/2-.12,h-.1)],-w/2-.17,.06,.11,'Wit',.02)
    q.block(0,l/2-.1,h/2,w-.1,.05,h,'Zwarte teer')
    q.tube((-w/2-.12,0,h+rise+.01),(w/2+.12,0,h+rise+.01),.05,'Nokpan',n=6)
    r = Random(17)
    for i in range(n):                                                     # sawn planks between the posts
        for j in range(r.randint(3,6)):
            q.block(-w/2+(i+.5)*w/n,-.1+.03*(j%2),.06+.09*j,w/n-.24,.8-.05*j,.07,r.choice(('d8b27a','c99a62','e2c490')))
    return q


zaagschuur(p,JX-2.55,JD-1.35,2.9,2.1,1.1,1.05,4)
zaagschuur(p,JX+1.9,JD-1.35,1.9,2.1,1.1,1.05,3)
huis(p,JX-.05,JD-1.9,0.,1.9,1.7,1.2,'Schuurhout','Pannen oud','punt',rise=1.2,fijn=2,schouwen=0,assen=2,deur=0)
r = Random(23)
for x,d,a,n in ((JX-3.4,-6.1,.06,6),(JX+.4,-6.5,-.05,7),(JX-1.4,-7.9,.12,5)):  # logs float in front of it
    for i in range(n):
        L = r.uniform(1.9,2.3)
        q = Vak(p,x,d+.2*i,peil,a+r.uniform(-.03,.03))
        q.tube((-L/2+r.uniform(-.1,.1),0,.02),(L/2,0,.02),.1,r.choice(('8f6a48','7a583c','a07a54')),n=8)
p.draw('Het Jonge Schaap',0,0,0)

BX, BD = -19.3, -.6                       # De Bonte Hen, far to the left
p = city_parts()
molen(p,BX,BD,0.,.715,onder=(((-.1,2.1),(3.2,1.95)),'Teer'),rok=(((3.18,1.8),(4.5,1.5),(5.8,1.3),(7.3,1.1)),'Riet grijs'),galerij=(3.24,2.95,20),hoek=pi/4+.34,L=3.95,b=.8,
      kleuren=('Roede','Wit','Wit'),doek=('Zeildoek','Zeildoek 2'),deel=(.16,.17),kap='Riet donker',baard=('Mosterd','Wit','Scheepsgroen'),hekwerk=('Wit','Molengroen'),
      ramen=((0,4.,.34,.44),(1,4.,.34,.44),(-1,4.,.34,.44),(0,5.7,.28,.36),(1,2.4,.4,.42),(0,2.4,.4,.42)),draai=WIND-.12)
huis(p,BX+.9,BD-2.05,pi/2,1.9,3.6,1.1,'Schuurgroen','Pannen','punt',rise=1.05,fijn=2,schouwen=1,zijdeur=((-.9,'Teer'),),deur=9)
huis(p,BX-1.9,BD-1.7,0.,1.6,2.3,1.1,'Teer','Pannen oud','punt',rise=1.05,fijn=1,schouwen=0,assen=2,deur=0)
p.draw('De Bonte Hen',0,0,0)

HX, HD = 6.95, -2.2                        # De Huisman, a small mill on a storehouse
p = city_parts()
q = Vak(p,HX,HD,0.)
q.block(0,0,1.05,2.7,2.5,2.3,'Zaans 1')
q.block(0,0,.03,2.76,2.56,.24,'Zwarte teer')
for f,span,uit,k in zijden(q,2.7,2.5):
    for t in (-1,1):
        f.block(t*(span/2-.035),-uit,1.16,.09,.03,2.04,'Wit')
    for j,h in ((0,.42),(1,1.42)):
        for i in range(3):
            if j == 0 and i == 1 and k == 0:
                voordeur(f,0,-uit,.94,.42,'Scheepsrood')
            else:
                raam(f,(i-1)*.82,-uit,h,.4,.56 if j == 0 else .5,'Wit',2)
    f.block(0,-uit-.02,2.2,span+.16,.1,.1-.008*(k%2),'Wit')
molen(p,HX,HD,0.,.715,onder=(((2.7,1.88),(3.75,1.8)),'Molengroen'),rok=(((3.72,1.66),(4.9,1.44),(6.2,1.24),(7.7,1.08)),'Riet'),galerij=(3.78,2.75,20),hoek=pi/4+.24,L=3.8,b=.8,
      kleuren=('Wit','Scheepsgroen','Wit'),doek=('Oker doek','Oker doek 2'),deel=(.16,.94),kap='Riet donker',baard=('Molengroen','Wit','Mosterd'),kiel='Riet oud',kapmaat=(1.04,1.,.94),
      ramen=((0,4.5,.34,.44),(-1,4.5,.34,.44),(1,4.5,.34,.44),(0,6.1,.28,.36),(-1,6.1,.28,.36)),draai=WIND+.1)
huis(p,HX+2.35,HD+.1,0.,1.9,2.6,1.2,'Zaans 2','Pannen oranje','klok',fijn=2,assen=2,deur=0)
steiger(p,HX-.3,-6.05,-1.45,1.3,.8)
p.draw('De Huisman',0,0,0)


# --- The village on the far bank ---------------------------------------------------------

group('12  •  Kalverringdijk')
dijkweg = Lijn([(-42.,.5),(-30.,2.8),(-20.,4.6),(-12.,6.),(-5.,6.7),(1.,6.4),(7.,5.6),(12.,4.6),(17.,3.4),(22.,1.6),(30.,-1.6),(42.,-7.)])


def wit_bruggetje(p, x, d, a, l, b=.9, hoog=.34, z=0.):
    """A white footbridge with a hump over a ditch, its middle at (x, d)."""
    q = Vak(p,x,d,z,a)
    us, dek = stappen(-l/2-.35,l/2+.35,.3), lambda u: .05+hoog*max(0.,1-(2*u/(l+.7))**2)
    for u,U in zip(us,us[1:]):
        q.face([(u,-b/2,dek(u)),(U,-b/2,dek(U)),(U,b/2,dek(U)),(u,b/2,dek(u))],'Vlonder')
        for s in (-1,1):
            q.face([(u,s*(b/2+.02),dek(u)-.16),(U,s*(b/2+.02),dek(U)-.16),(U,s*(b/2+.02),dek(U)+.03),(u,s*(b/2+.02),dek(u)+.03)][::-s],'Wit')
            for h,r in ((.24,.014),(.46,.024)):
                q.tube((u,s*b/2,dek(u)+h),(U,s*b/2,dek(U)+h),r,'Wit',n=3)
    for u in us[1:-1:2]:
        for s in (-1,1):
            q.vertical(u,s*b/2,dek(u)-.1,dek(u)+.48,.026,'Wit',n=4)


dorp = (                                  # x, d, turn, w, l, eaves, boards, tiles, gable, dormers
    (12.75,-3.3,.05,2.1,3.2,1.3,'Zaans 0','Pannen','punt',0), (18.2,-5.2,-.1,2.5,3.6,1.45,'Zaans 1','Pannen oranje','trap',1), (21.4,-6.4,-.16,2.3,3.4,1.35,'Zaans 4','Pannen oud','klok',0),
    (24.8,-8.,-.2,2.5,3.6,1.4,'Zaans 2','Pannen','punt',1), (28.4,-9.8,-.24,2.4,3.4,1.4,'Zaans 0','Pannen oranje','punt',0),
    (12.3,1.1,.5*pi+.06,2.2,3.4,1.3,'Zaans 3','Pannen oranje','punt',1), (18.9,-.6,.1,2.2,3.2,1.35,'Zaans 2','Pannen','hals',0), (22.4,-2.3,.5*pi-.1,2.3,3.6,1.3,'Zaans 1','Pannen oud','punt',1), (26.4,-4.2,-.1,2.4,3.4,1.4,'Zaans 3','Pannen','klok',0),
    (8.9,8.6,-.12,2.3,3.2,1.35,'Zaans 1','Pannen','klok',0), (12.,7.4,.1,2.1,3.2,1.3,'Bord crème','Pannen oud','punt',0),
    (19.4,6.2,-.08,2.4,3.4,1.4,'Zaans 0','Pannen oranje','punt',1), (23.4,4.4,.12,2.2,3.2,1.3,'Zaans 4','Pannen','trap',0), (27.6,2.6,-.1,2.4,3.4,1.4,'Zaans 1','Pannen oud','punt',0),
    (13.4,13.2,.5*pi,2.2,3.4,1.25,'Zaans 0','Pannen','punt',1), (20.6,12.4,.1,2.3,3.2,1.3,'Zaans 2','Pannen','klok',0), (24.8,11.2,.5*pi+.1,2.2,3.6,1.3,'Zaans 3','Pannen oranje','punt',1), (29.4,9.8,0.,2.4,3.4,1.4,'Teer','Pannen oud','punt',0),
    (10.,14.6,.1,1.9,2.8,1.15,'Teer','Pannen bruin','punt',0))
p = city_parts()
for i,(x,d,a,w,l,h,muur,dak,vorm,k) in enumerate(dorp):
    huis(p,x,d,a,w,l,h,muur,dak,vorm,fijn=2 if d < 3. else 1,kapellen=k,deur=(1,0,2)[i%3],z=grond(d)-(.0 if d < 8. else .12))
p.draw('Zaanse Schans • huizen',0,0,0)
p = city_parts()
wit_bruggetje(p,15.55,3.9,dijkweg.at(dijkweg.bij(x=15.5))[2],1.7,1.1)
p.draw('Zaanse Schans • bruggetjes',0,0,0)


def museum():
    """The museum: a long low hall under a curved roof, a wooden wall and a glass front. Kept plain."""
    b = city_parts()
    w, l, h = 7.2, 3., 1.25
    b.block(0,0,h/2-.2,w,l,h+.4,'Verweerd')
    boog = [(l/2+.2)*cos(pi*i/10) for i in range(11)]
    hoog = [h+.05+.85*sin(pi*i/10)**.9 for i in range(11)]
    for (v,z),(V,Z) in zip(zip(boog,hoog),zip(boog[1:],hoog[1:])):
        b.face([(-w/2-.2,v,z),(w/2+.2,v,z),(w/2+.2,V,Z),(-w/2-.2,V,Z)],'Zink')
    for s in (-1,1):
        b.face([(s*(w/2+.02),v,z-.02) for v,z in (zip(boog,hoog) if s > 0 else zip(boog[::-1],hoog[::-1]))],'Verweerd')
    for i in range(12):
        u = (i+.5-6)*(w-.5)/12
        vlak(b,u-.24,u+.24,.08,h-.1,-l/2-.02,'Lichtraam' if i%3 else 'cool')
        b.block(u-.29,-l/2-.05,h/2,.05,.1,h,'Eik')
    b.block(-w/2-1.1,.2,.5,2.2,2.2,1.2,'Lichtraam')                        # a glass wing
    b.block(-w/2-1.1,.2,1.13,2.4,2.4,.08,'Zink')
    for i in range(5):
        b.block(-w/2-2.1+.5*i,-.93,.5,.05,.05,1.2,'Wit')
    return b


mx, md = 5.4, 30.
bd.put(museum(),'Zaans Museum',mx,md,grond(md)-.05,-.12,haze=lucht(md)+.02,scale=.92)


# --- The polder --------------------------------------------------------------------------

group('13  •  Kalverpolder')
VT = .1                                   # the ditches lean to the right as they run away
KOLOM = (-62.,-55.4,-49.8,-43.2,-37.6,-31.4,-26.2,-20.3,-14.9,-9.7,-4.1,1.6,7.2,11.8,16.9,22.4,28.,33.4,39.6,45.,51.,57.4,64.)
RIJ = (9.7,19.5,32.,GRENS,76.,102.,134.,174.)
weide = ('7fa646','93b853','6d983e','a6bd58','7ba048','8db14e','b9bf64','71993f')


def veld(tone, **look):
    return bd._matter(tone,MIST,.1,**look)


def plek(u, d):
    """The place on the plain that shows u metres from the middle of the frame."""
    return u/lens.scale(d,polder(d))+lens.x, d


r = Random(1574)
dichtbij, verre, sloten_, verre_sloten = city_parts(), city_parts(), city_parts(), city_parts()


def lap(p, hoeken, m, laag=0.):
    """A piece of the plain. The corners are (u, d, height): u follows the lean of the ditches."""
    q = [(u+VT*(d-10.),d,polder(d)+h-laag) for u,d,h in hoeken]
    p.face(q if sum(e[0]*f[1]-f[0]*e[1] for e,f in zip(q,q[1:]+q[:1])) > 0 else q[::-1],m)


for j,(d0,d1) in enumerate(zip(RIJ,RIJ[1:])):
    ver_ = d0 >= GRENS
    land_, water_ = (verre,verre_sloten) if ver_ else (dichtbij,sloten_)
    b, c = .24+.0042*d0, .24+.0042*d1                                      # half the width of the ditches here and at the far side
    begin = d0-9. if d0 == GRENS else d0                                   # the painted part runs on a little below the modelled one
    stap = 5. if ver_ else 2.2
    for i,(u0,u1) in enumerate(zip(KOLOM,KOLOM[1:])):
        tint, n, rietland = r.choice(weide), r.choice((2,3,3,4)), r.random() < .1
        banen = r.random() < .6
        ds = stappen(begin if ver_ and d0 == GRENS else d0+b+.12,d1-c-.12,stap)
        for e,f in zip(ds,ds[1:]):
            laag = .07 if ver_ and e < GRENS else 0.
            for m in range(n):
                v0, v1 = u0+b+.12+(u1-u0-2*b-.24)*m/n, u0+b+.12+(u1-u0-2*b-.24)*(m+1)/n
                lap(land_,((v0,e,0.),(v1,e,0.),(v1,f,0.),(v0,f,0.)),veld('b5a263' if rietland else bd._shade(tint,1.09) if banen and m%2 else tint,shade=.8,grain=1.5),laag)
            for t,u in ((1,u0+b),(-1,u1-b)):                               # the banks of the ditches
                lap(land_,((u,e,-.15),(u+.12*t,e,0.),(u+.12*t,f,0.),(u,f,-.15)),veld('557338' if (i+j)%3 else 'a89a5c',shade=.8,grain=2.4),laag)
        us = stappen(u0+b,u1-b,3.)
        for e,f in zip(us,us[1:]):
            for d,t in ((d0+b,1),(d1-c,-1)):
                if not (ver_ and d0 == GRENS and t > 0):
                    lap(land_,((e,d,-.15),(f,d,-.15),(f,d+.12*t,0.),(e,d+.12*t,0.)),veld('557338',shade=.8,grain=2.4))
            lap(water_,((e,d1-c-.02,-.14),(f,d1-c-.02,-.14),(f,d1+c+.02,-.14),(e,d1+c+.02,-.14)),sloot)
    ds = stappen(begin,d1,stap)
    for u in KOLOM:
        for e,f in zip(ds,ds[1:]):
            lap(water_,((u-b-.02,e,-.14),(u+b+.02,e,-.14),(u+b+.02,f,-.14),(u-b-.02,f,-.14)),sloot,.07 if ver_ and e < GRENS else 0.)
for u in stappen(KOLOM[0],KOLOM[-1],3.)[:-1]:                               # a ditch along the foot of the dike
    lap(sloten_,((u,9.66,-.14),(u+3.,9.66,-.14),(u+3.,10.,-.14),(u,10.,-.14)),sloot)
dichtbij.draw('Crop rotation',0,0,0)
sloten_.draw('Sloten',0,0,0)
verre.draw('Valley • weilanden',0,0,0).visible_shadow = False
verre_sloten.draw('Valley • sloten',0,0,0).visible_shadow = False


def stolp(w=3.1, h=.85, rise=1.95, muur='Zaans 0', dak='Riet boerderij', pannen='Pannen oud'):
    """A farmhouse of North Holland under one pyramid roof, a field of tiles in the thatch above the front door."""
    q = city_parts()
    q.block(0,0,h/2-.1,w,w,h+.2,muur)
    q.block(0,0,.02,w+.06,w+.06,.2,'Baksteen')
    a = w/2+.14
    rings(q,[[(s*b,t*b,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,b in ((h-.06,a),(h,a),(h+rise,.14))],dak)
    schouw(q,0,0,h+rise-.4,h+rise+.26,.32)
    f = Vak(q)
    k = (a-.14)/rise
    f.face([(s*.5*(a-k*t*rise),-(a-k*t*rise)-.02,h+rise*t+.012) for s,t in ((-1,.0),(1,.0),(1,.42),(-1,.42))],pannen)
    for i in range(4):
        if i == 1:
            vlak(f,-.55,-.17,.02,.72,-w/2-.014,'Wit')
            vlak(f,-.5,-.22,.05,.66,-w/2-.024,'Scheepsgroen')
        else:
            raam(f,(i-1.5)*.72,-w/2,.26,.36,.42,'Wit',1,lot.choice(('Lichtraam','cool')))
    return q


def kapberg(h=1.9):
    """A hay barrack: a roof on four poles above the stack."""
    q = city_parts()
    for s in (-1,1):
        for t in (-1,1):
            q.vertical(s*.62,t*.62,0,h+.3,.045,'Eik',n=5)
    lathe(q,0,0,[(0,.78),(.7*h,.72)],'d9b765',8,pi/8)
    lathe(q,0,0,[(.72*h,1.),(.74*h,1.),(h+.42,.03)],'Riet',4,pi/4)
    return q


def verte(name, u, d, parts, turn=.2, haze=None, sink=.08, **look):
    """Stand a thing on the plain, u metres from the middle of the frame."""
    x, d = plek(u,d)
    bd.put(parts,name,x,d,polder(d)-sink,turn,haze=lucht(d) if haze is None else haze,paint=d > GRENS,**look)


for u,d,h,a in ((-15.6,132.,2.7,pi+.4),(4.3,126.,2.9,pi-.5)):
    verte('Dorpskerk',u,d,bd.church(h,1,wall='brick',trim='stone',roof='slate',cap='slate',head='needle',storeys=2),a,haze=.27)
    r = Random(round(u))
    for i in range(8):                                                     # a few roofs around the church
        b = city_parts()
        w = r.uniform(.9,1.3)
        b.block(0,0,.2,w,1.2,.7,r.choice(('Zaans 1','Bord crème','Baksteen','Zaans 3')))
        zadel(b,w,1.2,.55,.5,r.choice(('Pannen oud','Pannen bruin')),nok=None)
        verte('Dorp',u+r.uniform(-1.9,1.9),d+r.uniform(-6.,-1.),b,r.uniform(-.5,.5),haze=.32)
bos_ = bd.plain('Bosjes',1643,near=74.,far=172.,top=KIM+.0005,turn=.3,shrink=.5,cell=(8.,8.),haze=(.2,.5),fill=False)
bos_.base = lambda d: polder(d)-.04
bos_._floor = bos_.spark = bos_._street_tree = lambda *a: None             # only the trees, the meadows lie there already
bosrng = Random(5)
for u,d,a,k,look in ((-13.4,40.,.25,.95,dict(muur='Zaans 0')),(-2.6,50.,-.2,.9,dict(muur='Zaans 1',dak='Riet donker')),(12.4,46.,.2,.95,dict(muur='Bord crème')),(-20.2,64.,.3,.8,dict(muur='Zaans 2')),
                     (8.1,72.,.15,.76,dict(muur='Zaans 0')),(-7.6,84.,-.3,.7,dict(muur='Zaans 1')),(19.4,66.,.2,.8,dict(muur='Zaans 0',dak='Riet donker')),(1.9,98.,.2,.62,dict(muur='Zaans 0'))):
    verte('Stolpboerderij',u,d,stolp(**look),a,scale=k)
    verte('Hooiberg',u+2.4*k*lens.scale(d,polder(d))*(1 if u < 0 else -1),d-.4,kapberg(),.3,scale=.75*k)
    X, D = plek(u,d)
    for i in range(9):                                                     # tall trees keep the wind off the yard
        a = -.35+(pi+.7)*(i+.5)/9
        bos_.tree(X+k*2.7*cos(a),D+k*(1.1+2.3*sin(a)),k*bosrng.uniform(.42,.72))
for u0,d0,u1,d1,stap in ((-36.,101.,-9.,104.,2.1),(3.,104.,34.,100.,2.1),(8.6,77.5,25.,79.5,2.3),(-30.,78.,-17.,79.,2.3),(-6.,133.,14.,135.,2.4)):
    for t in stappen(0.,1.,stap/hypot(u1-u0,d1-d0)):                       # the roads of the polder are lined with trees
        if bosrng.random() < .86:
            bos_.tree(*plek(u0+(u1-u0)*t+bosrng.uniform(-.2,.2),d0+(d1-d0)*t+bosrng.uniform(-.3,.3)),bosrng.uniform(.4,.58))
for i,d0,d1 in ((4,60.,98.),(6,78.,132.),(10,79.,132.),(12,80.,130.),(15,60.,96.),(18,60.,128.)):    # and so are some of the ditches
    for d in np.arange(d0,d1,3.1):
        if bosrng.random() < .8:
            bos_.tree(KOLOM[i]+VT*(d-10.)+.8,d+bosrng.uniform(-.5,.5),bosrng.uniform(.34,.52))
bos_.fill(kinds=lambda x,d: bosrng.choices((None,'copse'),(.84,.16))[0],lamps=0,leafy=1.1,trees=('4a6638','5f7c45','71894c','42593a'))
bd.hills('Horizon',[(-40,.3),(-26,.22),(-21,.34),(-16,.2),(-11,.3),(-7.4,.16),(-3,.26),(1.,.14),(5.,.24),(9.,.18),(14.,.34),(19.,.22),(25.,.36),(40,.3)],d=164.,foot=KIM+.002,haze=.5,woods=('4a6350','70855a'),canopy=.1,detail=.6,seed=12)


# --- The near bank -----------------------------------------------------------------------

group('14  •  Zaandijk')
pad = Lijn([(-42.,-31.4),(-30.,-33.6),(-22.,-35.6),(-15.,-38.4),(-9.,-41.6),(-4.6,-43.8),(-1.2,-43.6),(2.4,-42.1),(5.6,-40.9),(10.,-38.9),(15.,-35.8),(21.,-32.4),(29.,-29.4),(42.,-26.4)])
kerkpad = Lijn([(-1.9,-43.7),(-2.2,-46.5),(-3.2,-51.),(-4.3,-57.),(-4.9,-64.),(-5.,-86.)],2)


def ophaalbrug(p, x, d, a, l=2.5, b=1.35, hoog=2.35):
    """A white wooden drawbridge with one leaf. The gate with its balance stands on the left bank."""
    q = Vak(p,x,d,0.,a)
    us, dek = stappen(-l/2-.5,l/2+.5,.3), lambda u: .06+.2*(1-min(1.,abs(u)/(l/2+.5))**2)
    for u,U in zip(us,us[1:]):
        for v0,v1,m in ((-b/2,-b/2+.09,'Wit'),(-b/2+.09,b/2-.09,'Vlonder'),(b/2-.09,b/2,'Wit')):
            q.face([(u,v0,dek(u)),(U,v0,dek(U)),(U,v1,dek(U)),(u,v1,dek(u))],m)
        for s in (-1,1):
            q.face([(u,s*b/2,dek(u)-.24),(U,s*b/2,dek(U)-.24),(U,s*b/2,dek(U)),(u,s*b/2,dek(u))][::-s],'Wit')
            for h,r in ((.26,.018),(.5,.028)):
                q.tube((u,s*(b/2-.05),dek(u)+h),(U,s*(b/2-.05),dek(U)+h),r,'Wit',n=4)
            q.vertical(u,s*(b/2-.05),dek(u),dek(u)+.52,.026,'Wit',n=4)
    u0 = -l/2+.12
    for s in (-1,1):
        q.block(s*(l/2+.05),0,-.3,.34,b+.5,.72,'Baksteen')
        q.block(u0,s*(b/2+.14),hoog/2-.1,.15,.15,hoog+.2,'Wit')
        q.tube((u0-.62,s*(b/2+.14),.1),(u0,s*(b/2+.14),1.25),.045,'Wit',n=4)
        q.tube((u0,s*(b/2+.1),hoog-.5),(u0,s*(b/2-.32),hoog-.04),.04,'Wit',n=4)
        q.tube((u0-1.35,s*(b/2),hoog-.02),(l/2-.18,s*(b/2),hoog+.36),.062,'Wit',n=4)
        q.tube((l/2-.2,s*(b/2),hoog+.34),(l/2-.2,s*(b/2-.03),dek(l/2-.2)),.016,'IJzer',n=4)
    q.block(u0,0,hoog+.04,.17,b+.62,.17,'Wit')
    q.block(u0-1.2,0,hoog-.0,.42,b+.12,.2,'Wit')
    q.tube((l/2-.22,-b/2,hoog+.35),(l/2-.22,b/2,hoog+.35),.04,'Wit',n=4)
    return q


p = city_parts()
bs = pad.bij(x=.6)
bx, bd0, ba = pad.at(bs)
brug = ophaalbrug(p,bx,bd0,ba)
p.draw('Ophaalbrug',0,0,0)


def theekoepel(p, x, d, turn, kleur='Zaans 1', dak='Leien', n=6, r=.8, h=1.2, plat=.42, luik='Wit'):
    """A tea house: windows all round under a bell-shaped roof, on a deck over the water's edge."""
    q = Vak(p,x,d,.12,turn)
    R = r+plat
    lathe(q,0,0,[(-.1,R),(0.,R)],'Vlonder',n,pi/n)
    lathe(q,0,0,[(-.16,R+.02),(-.03,R+.02)],'Wit',n,pi/n,caps=False)
    for i in range(n):
        a, A = pi/n+2*pi*i/n, pi/n+2*pi*(i+1)/n
        q.vertical(.88*R*cos(a),.88*R*sin(a),-1.2,-.1,.06,'Eik',n=6)
        if i%n not in (0,):                                                # a rail, open towards the garden
            for z,s in ((.2,.014),(.4,.022)):
                q.tube((.95*R*cos(a),.95*R*sin(a),z),(.95*R*cos(A),.95*R*sin(A),z),s,'Wit',n=3)
            for t in (0.,.33,.66,1.)[:3+(i == n-1)]:
                X, D = .95*R*(cos(a)+(cos(A)-cos(a))*t), .95*R*(sin(a)+(sin(A)-sin(a))*t)
                q.vertical(X,D,0,.42,.017,'Wit',n=4)
    lathe(q,0,0,[(0.,r),(.42,r)],kleur,n,pi/n)
    lathe(q,0,0,[(.42,r-.05),(h,r-.05)],'Lichtraam',n,pi/n)
    lathe(q,0,0,[(.4,r+.035),(.46,r+.035)],'Wit',n,pi/n)
    lathe(q,0,0,[(h-.02,r+.03),(h+.12,r+.05)],'Wit',n,pi/n)
    zij = r*cos(pi/n)
    for i in range(n):
        a = pi/n+2*pi*i/n
        q.block(r*cos(a),r*sin(a),h/2,.085,.085,h,'Wit')
        f = Vak(q,0,0,0,2*pi*i/n+(pi/n if n%4 else 0.))
        half = r*sin(pi/n)
        for t in (-.3,.36):
            vlak(f,t*half-.014,t*half+.014,.46,h,-zij+.035,'Wit')
        vlak(f,-half,half,.86,.89,-zij+.03,'Wit')
        vlak(f,-.7*half,.7*half,.08,.34,-zij-.012,luik)
        vlak(f,-.6*half,.6*half,.11,.31,-zij-.02,kleur)
    klok = ((.12,1.2),(.17,1.18),(.34,.86),(.56,.6),(.82,.42),(1.04,.25),(1.2,.06))
    lathe(q,0,0,[(h+z,r*k) for z,k in klok],dak,n,pi/n)
    lathe(q,0,0,[(h+1.17,.05),(h+1.26,.085),(h+1.36,.05),(h+1.56,.01)],'Goud',7)
    return q


p = city_parts()
theekoepel(p,-3.35,-35.3,.2,'Zaans 1','Leien',6)
theekoepel(p,3.75,-34.95,-.1,'Bord crème','Koper',8,.78,1.16,.4,'Zaans 2')
theekoepel(p,-13.1,-31.6,.25,'Zaans 3','Pannen',6,.74)
theekoepel(p,12.9,-28.2,-.4,'Zaans 0','Leien',6,.78)
theekoepel(p,22.4,-23.2,-.3,'Bord crème','Leien',8,.74,1.1)
theekoepel(p,-23.4,-28.6,.2,'Zaans 2','Koper',6,.74)
p.draw('Theekoepels',0,0,0)

huizen = (                                # x, d, turn, w, l, eaves, boards, tiles, gable, dormers, windows, extras
    (-6.6,-38.0,-.14,2.75,3.6,1.6,'Zaans 0','Pannen','klok',1,3,{}),
    (-11.2,-35.7,-.06,2.6,3.5,1.55,'Zaans 1','Pannen oranje','punt',0,3,{}),
    (-15.6,-33.6,-.2,2.9,3.4,1.65,'Zaans 2','Pannen oud','trap',1,3,{}),
    (-20.3,-32.,-.1,2.5,3.5,1.5,'Zaans 4','Pannen','punt',1,3,{}),
    (-25.2,-30.8,-.16,2.7,3.5,1.55,'Zaans 0','Pannen oranje','hals',0,3,{}),
    (6.9,-36.9,-.1,2.8,3.6,1.65,'Zaans 2','Pannen oranje','trap',1,3,{}),
    (11.3,-34.1,-.16,2.6,3.6,1.55,'Zaans 3','Pannen','punt',1,3,{}),
    (16.,-31.2,-.06,2.75,3.5,1.6,'Zaans 0','Pannen oud','hals',0,3,{}),
    (20.8,-28.4,-.14,2.5,3.5,1.5,'Zaans 1','Pannen oranje','punt',1,3,{}),
    (25.6,-26.2,-.1,2.8,3.5,1.6,'Bord crème','Pannen','klok',0,3,{}),
    (-6.9,-51.2,-.12,2.7,3.8,1.55,'Zaans 1','Pannen oranje','punt',1,3,{}),
    (-12.3,-47.4,.5*pi-.2,2.6,4.,1.5,'Zaans 0','Pannen','punt',2,3,{}),
    (-17.4,-43.8,-.16,2.8,3.6,1.6,'Zaans 3','Pannen oud','klok',1,3,{}),
    (-22.6,-41.6,.5*pi-.12,2.6,3.9,1.5,'Teer','Pannen','punt',1,3,{}),
    (-28.,-40.,-.1,2.7,3.6,1.55,'Zaans 1','Pannen oranje','punt',0,3,{}),
    (5.7,-51.4,-.08,2.75,3.8,1.6,'Zaans 0','Pannen','hals',0,3,{}),
    (10.8,-47.6,.5*pi+.24,2.6,4.,1.5,'Zaans 1','Pannen oud','punt',2,3,{}),
    (16.2,-43.,-.18,2.8,3.6,1.6,'Zaans 2','Pannen oranje','punt',1,3,{}),
    (21.4,-39.4,.5*pi+.2,2.6,3.9,1.5,'Zaans 4','Pannen','punt',1,3,{}),
    (26.8,-37.,-.1,2.7,3.6,1.55,'Zaans 0','Pannen','trap',0,3,{}),
    (-13.4,-56.4,-.1,2.7,3.6,1.55,'Zaans 2','Pannen','punt',1,3,{}),
    (-18.8,-53.2,.5*pi-.1,2.6,3.9,1.5,'Zaans 4','Pannen oranje','punt',1,3,{}),
    (11.4,-57.,-.14,2.7,3.6,1.55,'Zaans 3','Pannen oranje','klok',1,3,{}),
    (17.2,-53.,.5*pi+.16,2.6,3.9,1.5,'Zaans 0','Pannen oud','punt',1,3,{}))
p = city_parts()
for i,(x,d,a,w,l,h,muur,dak,vorm,k,n,look) in enumerate(huizen):
    huis(p,x,d,a,w,l,h,muur,dak,vorm,fijn=3,kapellen=k,deur=(1,0,2,0)[i%4],luiken='Scheepsgroen' if i%3 == 0 else None,**look)
p.draw('Zaandijk • huizen',0,0,0)


# --- Boats -------------------------------------------------------------------------------

group('15  •  Schepen')
SPANT = (-.5,-.475,-.43,-.36,-.24,-.08,.1,.24,.33,.4,.45,.48,.5)


def romp(q, L, B, kleur, boord, boeg, hek, achter, band='Mosterd', dek='Vlonder', onder='Scheepsrood'):
    """A hull with its bow towards +u. boord is the height of the gunwale at the stern, in the waist and at the bow."""
    def breed(t):
        if t > .5-boeg:
            return max(.05,(1-((t-.5+boeg)/boeg)**2.3)**.6)
        return 1-(1-achter)*max(0.,(-.5+hek-t)/hek)**1.8

    def hoog(t):
        return boord[1]+(boord[2]-boord[1])*max(0.,(t-.05)/.45)**2+(boord[0]-boord[1])*max(0.,(-.1-t)/.4)**2

    def ring(k, z, g=1.):
        zij = [(t*L*g,.5*B*breed(t)*k,z(t)) for t in SPANT]
        return [(u,-v,h) for u,v,h in zij]+[(u,v,h) for u,v,h in zij[::-1]]
    rings(q,[ring(.7,lambda t: -.2,.95),ring(.93,lambda t: .02,.975)],onder,False)
    rings(q,[ring(.93,lambda t: .02,.975),ring(1.,lambda t: hoog(t)-.07)],kleur,False)
    rings(q,[ring(1.,lambda t: hoog(t)-.07),ring(1.05,lambda t: hoog(t)-.05,1.005),ring(1.05,hoog,1.005),ring(.92,hoog,.99)],band,False)
    for a,b in zip(SPANT,SPANT[1:]):
        q.face([(t*L*.99,s*.47*B*breed(t),hoog(t)-.05) for t,s in ((a,-1),(b,-1),(b,1),(a,1))],dek)
    return hoog


def roef(q, u0, u1, b, z, h, m, dak, n=3, lijst='Wit'):
    """A low cabin with small windows."""
    u, l = (u0+u1)/2, u1-u0
    q.block(u,0,z+h/2,l,b,h,m)
    q.block(u,0,z+h+.02,l+.08,b+.1,.045,dak)
    for k in range(4):
        f, m_, uit = Vak(q,u,0,z,k*pi/2), (1 if k%2 else n), (l if k%2 else b)/2
        for i in range(m_):
            raam(f,((i+.5)/m_-.5)*(.7*b if k%2 else .92*l),-uit,.34*h,min(.26,.5*l/n),.4*h,lijst,1,lot.choice(('Lichtraam','cool','Lichtraam')))


def zwaard(q, u, b, z):
    """The leeboards of a flat-bottomed ship."""
    for s in (-1,1):
        pts = [(u+.66*(1-cos(a))/2*1.5-.1,z-.42*sin(a)*(.6+.4*(1-cos(a))/2)) for a in (pi*i/8 for i in range(9))]
        q.face([(x,s*(b+.05),h) for x,h in (pts if s < 0 else pts[::-1])],'Eik')
        q.face([(x,s*(b+.015),h) for x,h in (pts[::-1] if s < 0 else pts)],'Eik')


def vaar(x, d, a, L, B, kracht=.8):
    """Give a moving ship its wake. Returns the place and the course again."""
    VAART.append((x+.5*L*cos(a),d+.5*L*sin(a),a,L,.46*B,kracht))
    return x, d, a


def doek(q, hoeken, bol, m, n=7):
    """A sail between four corners (or three), filled by the wind. Two sides."""
    a, b, c, e = (Vector(v) for v in (hoeken if len(hoeken) == 4 else (*hoeken,hoeken[-1])))
    recht = (b-a).cross(e-a).normalized()
    def op(i, j, uit=0.):
        s, t = i/n, j/n
        v = (a*(1-s)+b*s)*(1-t)+(e*(1-s)+c*s)*t
        return tuple(v+recht*(bol*sin(pi*min(1.,s*1.05+.02))**.8*sin(pi*(.12+.8*t))+uit))
    for i in range(n):
        for j in range(n):
            q.face([op(i,j),op(i+1,j),op(i+1,j+1),op(i,j+1)],m[(j//2)%len(m)])
            q.face([op(i,j+1,.012),op(i+1,j+1,.012),op(i+1,j,.012),op(i,j,.012)],m[(j//2)%len(m)])


def platbodem(p, x, d, a, L=5.2, kleur='Zwarte teer', band='Mosterd', zeil=('Taan','Taan licht'), uit=.5, H=4.3, kracht=.8, vlag=True):
    """A flat-bottomed sailing boat with leeboards under a gaff sail and a jib. uit is the angle of the boom."""
    B = .34*L
    q = Vak(p,*(lambda x,d,a: (x,d,peil,a))(*vaar(x,d,a,L,B,kracht)))
    hoog = romp(q,L,B,kleur,(.5,.3,.66),.36,.3,.42,band)
    roef(q,.04*L,.26*L,.56*B,.24,.3,'Eik','Vlonder',2)
    m = .16*L
    q.vertical(m,0,.2,.2+H,.05,'Mast',.022,n=7)
    q.vertical(m,0,.2+H,.3+H,.03,'Goud',n=6)
    c, s = cos(pi-uit), sin(pi-uit)
    G, K = .56*L, .3*L                                                     # boom and gaff
    giek = lambda t,z: (m+t*c,t*s,z)
    q.tube(giek(.06,.86),giek(G,1.),.034,'Mast',n=5)
    q.tube(giek(.05,.74*H),giek(K,.2+.98*H),.026,'Mast',n=5)
    doek(q,(giek(.07,.92),giek(.97*G,1.04),giek(.97*K,.17+.97*H),giek(.06,.74*H)),.2,zeil)
    doek(q,((.5*L,0,.72),(m+.04,.1*s,.86),(m+.03,0,.86*H)),-.14,zeil[::-1])
    for v in ((.51*L,0.,.66),(m-.4,.45*B,.34),(m-.4,-.45*B,.34)):
        q.tube((m,0,.1+H),v,.008,'IJzer',n=3)
    zwaard(q,.0,.52*B,.4)
    q.tube((-.5*L,0,.54),(-.36*L,0,.66),.03,'Eik',n=5)
    q.face([(-.54*L,.0,-.1),(-.47*L,.0,-.1),(-.485*L,.0,.6),(-.54*L,.0,.54)],'Eik')
    for u,v,k in ((-.33,.1,'c9503f'),(-.2,-.22,'3f6a8f')):
        mens(q,u*L,v*B,.26,k,.5)
    if vlag:
        q.tube((-.49*L,0,.5),(-.53*L,0,1.3),.016,'Eik',n=4)
        X, D, h = q.point(-.53*L,0,1.28)
        vlaggen.append((X,D,h,.66,('b3282d','f4f1ea','24458c')))
    return q


def dekschuit(p, x, d, a, L=4.4, B=1.5, lading='hooi', varend=False, kleur='Zwarte teer'):
    """An open cargo barge, laden with hay, barrels or planks."""
    if varend:
        vaar(x,d,a,L,B,.7)
    q = Vak(p,x,d,peil,a)
    rings(q,[[(t*u,s*v,z) for t,s in ((-1,-1),(1,-1),(1,1),(-1,1))] for u,v,z in ((.42*L,.42*B,-.15),(.5*L,.5*B,.2),(.5*L,.5*B,.3))],kleur)
    rings(q,[[(t*u,s*v,z) for t,s in ((-1,-1),(1,-1),(1,1),(-1,1))] for u,v,z in ((.5*L+.03,.5*B+.03,.26),(.5*L+.03,.5*B+.03,.34),(.48*L,.46*B,.34))],'Mosterd')
    q.block(0,0,.31,.92*L,.88*B,.03,'Vlonder')
    r = Random(round(97*x))
    if lading == 'hooi':
        for u in (-.22,.04,.3):
            lathe(q,u*L,0,[(.32,.5*B-.1),(.62,.5*B-.06),(.92,.3*B),(1.06,.06)],'d9b765',9,r.random())
    elif lading == 'vaten':
        for i in range(7):
            for j in range(3):
                if r.random() < .85:
                    vat(q,(-.36+.12*i)*L,(j-1)*.3*B,.33,r.choice(('d2a03a','b23c2c','2f5f8f','4f7f4a','e9dfc6','8a4a2e')))
    else:
        for j in range(5):
            for i in range(3):
                q.block((-.02+.02*(i%2))*L,(i-1)*.27*B,.36+.08*j,.74*L,.24*B,.07,r.choice(('d8b27a','c99a62','e2c490')))
    mens(q,-.44*L,.1*B,.33,'27384e',.5)
    q.tube((-.42*L,.28*B,.3),(-.58*L,.46*B,1.7),.02,'Mast',n=4)            # a pole
    return q


def roeiboot(p, x, d, a, L=2.3, kleur='Scheepsgroen', volk=2, varend=True):
    """A small wooden rowing boat."""
    B = .36*L
    if varend:
        vaar(x,d,a,L,B,.35)
    q = Vak(p,x,d,peil,a)
    romp(q,L,B,kleur,(.24,.2,.34),.5,.16,.74,'Wit','Vlonder','Scheepsrood')
    for u in (-.26,.02,.26):
        q.block(u*L,0,.17,.1,.74*B,.03,'Eik')
    if volk:
        mens(q,.02*L,0,.05,lot.choice(zomer),.46)
        for s in (-1,1):
            q.tube((.1*L,s*.1,.3),(.0,s*1.05,.06),.016,'f1e6d2',n=4)
            q.face([(-.02,s*.86,.1),(.1,s*.88,.1),(.12,s*1.2,.03),(-.01,s*1.2,.03)][::s],'f1e6d2')
    if volk > 1:
        mens(q,-.26*L,.03,.05,lot.choice(zomer),.44)
    if not volk:
        for s in (-1,1):
            q.tube((-.3*L,s*.12,.2),(.3*L,s*.16,.2),.014,'f1e6d2',n=4)
    return q


def eend(p, x, d, h, m='7a5a3e', kop='2f5a45', k=1.):
    q = Vak(p,x,d,peil,h,k)
    q.tube((-.12,0,.045),(.09,0,.05),.065,m,.045,n=6)
    q.tube((-.16,0,.1),(-.02,0,.07),.03,m,.05,n=5)
    q.tube((.08,0,.06),(.12,0,.15),.028,kop,.036,n=5)
    q.tube((.13,0,.15),(.19,0,.14),.018,'e2a53a',.008,n=5)


def zwaan(p, x, d, h, k=1.4):
    q = Vak(p,x,d,peil,h,k)
    q.tube((-.12,0,.045),(.09,0,.05),.065,'Wit',.045,n=6)
    q.tube((-.16,0,.1),(-.02,0,.07),.03,'Wit',.05,n=5)
    q.tube((.09,0,.06),(.14,0,.2),.017,'Wit',n=5)
    q.tube((.14,0,.2),(.195,0,.18),.019,'e07f3f',.009,n=5)


p = city_parts()
platbodem(p,5.2,-19.4,2.75,5.4,uit=.62)
p.draw('Platbodem',0,0,0)
p = city_parts()
platbodem(p,-14.6,-17.2,.16,5.,'Scheepsgroen','Wit',('Zeildoek','Zeildoek 2'),.5,4.,vlag=False)
platbodem(p,17.6,-15.4,-2.9,4.8,'Eik','Mosterd',('Bruin doek','Bruin doek 2'),.5,3.9,.6,False)
dekschuit(p,-6.9,-13.4,.1,4.6,1.5,'hooi',True)
dekschuit(p,1.75,-6.9,.02,4.2,1.4,'vaten')
dekschuit(p,-20.,-9.6,-.12,4.2,1.4,'planken',False,'Scheepsgroen')
p.draw('Schuiten',0,0,0)
p = city_parts()
roeiboot(p,-1.6,-24.6,.5,2.4,'Scheepsrood')
roeiboot(p,10.4,-22.4,2.5,2.3,'Scheepsblauw')
roeiboot(p,-10.6,-25.2,-.3,2.3,'Wit',1)
for x,d,a,k in ((-5.6,-32.2,-.2,'Scheepsgroen'),(6.4,-30.5,.36,'Scheepsrood'),(.75,-47.4,1.35,'Scheepsblauw'),(-16.4,-28.2,.36,'Scheepsrood'),(15.8,-24.1,.5,'Scheepsgroen'),(-6.4,-2.8,.2,'Scheepsblauw'),(12.2,-8.1,-.3,'Wit')):
    roeiboot(p,x,d,a,2.2,k,0,False)
for x,d,h in ((-3.4,-28.6,.4),(-2.7,-29.2,.9),(-4.2,-29.6,.1),(8.6,-26.9,2.),(-18.,-23.4,3.)):
    zwaan(p,x,d,h)
for x,d,h in ((.35,-38.6,1.8),(.7,-39.3,2.2),(.2,-39.6,1.4),(-.9,-53.4,1.2),(-1.2,-54.,1.7),(1.,-36.6,.3)):
    eend(p,x,d,h,k=1.2)
p.draw('Roeiboten en zwanen',0,0,0)


# --- Gardens and jetties -----------------------------------------------------------------

group('16  •  Tuinen')
VLAK = []                                 # (outline, finish): the first outline that holds a point decides, elsewhere there is grass


def langs(lijn, x0, x1, o, stap=1.):
    """Points along a path, o metres to its left."""
    return [lijn.at(s,o)[:2] for s in stappen(lijn.bij(x=x0),lijn.bij(x=x1),stap)]


def hek(p, punten, h=.38, m='Wit', stap=.13):
    """A picket fence."""
    for j,((x0,d0),(x1,d1)) in enumerate(zip(punten,punten[1:])):
        L, a = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
        q = Vak(p,x0,d0,grond((d0+d1)/2),a)
        for z in (.12,.28):
            q.block(L/2,0,z,L,.02,.035,m)
        n = max(1,round(L/stap))
        for i in range(n+(j == len(punten)-2)):
            if i in (0,n):
                q.block(i*L/n,0,h/2+.02,.05,.05,h+.1,m)
            else:
                q.block(i*L/n,-.016,h/2+.02,.045,.014,h-.02,m)


def bankje(p, x, d, a, m='Wit'):
    q = Vak(p,x,d,grond(d),a,1.25)
    q.block(0,0,.15,.7,.22,.03,m)
    q.block(0,.11,.28,.7,.025,.15,m)
    for u in (-.27,.27):
        q.block(u,.02,.08,.04,.22,.16,'IJzer')


def tafel(p, x, d, a, gasten=0):
    q = Vak(p,x,d,grond(d),a,1.35)
    q.vertical(0,0,0,.19,.02,'IJzer',n=4)
    q.vertical(0,0,.18,.2,.15,'Wit',n=8)
    for s in (-1,1):
        q.block(s*.27,0,.11,.12,.12,.02,'Eik')
        q.block(s*.33,0,.19,.02,.12,.16,'Eik')
        if gasten:
            gasten -= 1
            q.vertical(s*.27,0,.12,.3,.05,lot.choice(zomer),.06,n=6)
            q.vertical(s*.27,0,.31,.39,.035,'d9a27c',.04,n=6)
            q.vertical(s*.27,0,.37,.42,.046,lot.choice(haar),.028,n=6)


def parasol(p, x, d, s=.5, h=.86, m='Zeildoek'):
    z = grond(d)
    p.vertical(x,d,z,z+h,.018,'IJzer',n=4)
    lathe(p,x,d,[(z+h-.18,s),(z+h-.14,s),(z+h,.03)],m,8,pi/8,caps=False)


p = city_parts()
for oever,s,l,a_,b in ((links,links.bij(x=-6.3),1.9,0.,.7),(links,links.bij(x=-16.8),1.8,.1,.7),(links,links.bij(x=-10.),2.2,-.1,.8),(rechts,rechts.bij(x=6.4),2.,0.,.7),(rechts,rechts.bij(x=10.2),2.3,.1,.8),(rechts,rechts.bij(x=16.4),1.9,-.1,.7),
                       (rechts,rechts.bij(x=20.),2.,0.,.7)):
    x, d, a = oever.at(s,.25)
    steiger(p,x,d,a-pi/2+a_,l,b,.02)
p.draw('Steigers',0,0,0)


# --- Planting ----------------------------------------------------------------------------

group('17  •  Groen')
tinten = ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','5d2f33','7c4140','94554a','c9b36a')
crowns = Batch([foliage('Blad '+h,h) for h in tinten])
verre_kronen = Batch([bd._fade(foliage('Ver blad '+h,h),MIST,.1) for h in tinten])
twigs, wood = city_parts(), Random(1911)
kern = city_parts()
bloei = Batch([foliage('Bloem '+h,h) for h in ('d8506a','f0b83c','f4ead2','9a62a8','e07f3f','4f7f3f','6f9f4c','6f9a86','a9c25a','7a3f55')])
iep, linde, wilg, kastanje, berk, appel = (0,1,2,3), (1,2,3,4), (5,6,7,8), (0,1,10,3), (10,3,4,7), (1,2,10,3)


def twijg(p, w, h, tint, n, leaf=1., blad=None):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    blad = blad or crowns
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*w*leaf*wood.uniform(.2,.33)
        blad.face([base,mid-t,tip,mid+t],wood.choice(tint[1:] if u > .15 else tint[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*w*leaf
            s = (e-q).cross(up).normalized()*w*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*w*leaf
            blad.face([q,m-s,e,m+s],wood.choice(tint[1:] if u > -.1 else tint[:2]))


def boom(x, d, h, spread=1., tint=linde, takken=20, n=11, leaf=.8, ver=False):
    z, blad = grond(d), verre_kronen if ver else crowns
    span = TreeSpan(x,d,z,blad,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(takken):
        t, a = (j+.5)/takken, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/takken)**.36
        twijg(xyz(*c),k*spread,k,tint,n,leaf,blad)
    span.finish()


def treurwilg(x, d, h, lean=0.):
    """A weeping willow. The strands hang almost to the water."""
    z = grond(d)
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+lean*h*.5, d+.06*h
    twigs.tube((x,d,z-.05),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(18):
        a, w = 2.4*j, h*.32*sqrt((j+.5)/18)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.014*h,'Bark',.005*h,4)
        twijg(xyz(*c),.13*h,.1*h,wilg,8)
    for j in range(84):
        a, w = 2.4*j+wood.uniform(-.2,.2), h*wood.uniform(.16,.46)
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.93-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tint = wood.choice(wilg)
        for i in range(wood.randint(7,12)):
            e = q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],
                            tint if i%3 else wood.choice(wilg))
            q = e
    span.finish()


def knotwilg(x, d, h=1.7, roeden=44, ver=False):
    """A pollard willow: a stout trunk with a knob from which the young rods shoot up."""
    z, s, blad = grond(d), .44*h, verre_kronen if ver else crowns
    span = TreeSpan(x,d,z,blad,twigs)
    X = x+wood.uniform(-.06,.06)*h
    twigs.tube((x,d,z-.1),(X,d,z+s),.08*h,'Bark',.065*h,7)
    lathe(twigs,X,d,[(z+s-.08*h,.07*h),(z+s-.01*h,.115*h),(z+s+.05*h,.105*h),(z+s+.09*h,.03*h)],'Bark',7)
    for j in range(roeden):
        a, e = 2.4*j+wood.uniform(-.2,.2), .16+1.2*sqrt((j+.5)/roeden)
        L = h*(.6-.13*(e/1.36)**2)*wood.uniform(.84,1.12)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        p0 = xyz(X,d,z+s)+out*.07*h*sin(e)+up*.05*h*cos(e)
        p1 = p0+(out*sin(e)+up*cos(e))*L
        for i in range(11):
            t = .2+.8*(i+.5)/11
            q = p0.lerp(p1,t)
            r = (out*wood.uniform(-.2,.9)+side*wood.uniform(-1.,1.)+up*wood.uniform(-.7,.6)).normalized()*.15*h*wood.uniform(.75,1.15)
            w = r.cross(up).normalized()*.032*h
            blad.face([q,q+r*.5-w,q+r,q+r*.5+w],wood.choice(wilg if t > .45 else wilg[:3]))
    span.finish()


def riet(x, d, n, b, h=.6, z=None, ver=False):
    """Reeds in the shallow water."""
    blad = verre_kronen if ver else crowns
    span = TreeSpan(x,d,grond(d),blad,twigs)
    for _ in range(n):
        X, D, k = x+wood.gauss(0,b), d+wood.gauss(0,.5*b), h*wood.uniform(.6,1.15)
        q, a = xyz(X,D,(grond(D)+peil if z is None else z)-.05), wood.uniform(0,pi)
        s, tip = xyz(cos(a),sin(a),0)*.019, q+up*k+xyz(wood.uniform(-.2,.04),wood.uniform(-.06,.1),0)*k
        blad.face([q-s,q+s,tip+s*.2,tip-s*.2],wood.choice((2,3,4,7,14)))
    span.finish()


def bos():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    for b in (crowns,verre_kronen):
        if (ob := b.flush('Crown clusters')):
            ob['breeze'] = .34


def haag(punten, h=.34, b=.22, tint=(5,2,1,3), dicht=85):
    """A clipped hedge: small leaves on a dark core."""
    for (x0,d0),(x1,d1) in zip(punten,punten[1:]):
        L, a = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
        z = grond((d0+d1)/2)
        Vak(kern,x0,d0,z,a).block(L/2,0,.45*h,L,.84*b,.94*h,'Haag')
        for _ in range(round(L*dicht)):
            t, s = wood.random(), wood.choice((-1,0,0,1))
            w, y = (wood.uniform(-.5,.5)*b, h*wood.uniform(.92,1.06)) if s == 0 else (s*b*.46, h*wood.uniform(.08,.96))
            c = xyz(x0+(x1-x0)*t-sin(a)*w,d0+(d1-d0)*t+cos(a)*w,z+y)
            e = Vector([wood.uniform(-1,1) for _ in range(3)]).normalized()*wood.uniform(.045,.08)
            f = e.orthogonal().normalized()*e.length*.6
            crowns.face([c-e,c-f,c+e,c+f],wood.choice(tint))


def bol(x, d, r, tint=(5,2,1,3)):
    """A clipped ball of box."""
    lathe(kern,x,d,[(grond(d),.3*r),(grond(d)+.5*r,.86*r),(grond(d)+r,.9*r),(grond(d)+1.6*r,.5*r)],'Haag',7)
    for _ in range(46):
        a, u = wood.uniform(0,2*pi), wood.uniform(-.5,1.)
        k = sqrt(max(0.,1-u*u))
        c = xyz(x+r*k*cos(a),d+r*k*sin(a),grond(d)+.85*r+.9*r*u)
        e = Vector([wood.uniform(-1,1) for _ in range(3)]).normalized()*.06
        f = e.orthogonal().normalized()*.036
        crowns.face([c-e,c-f,c+e,c+f],wood.choice(tint))


def perk(x, d, a, b, n, kleuren, turn=0., z=.02):
    """A bed of flowers."""
    for _ in range(n):
        t, k = wood.uniform(0,2*pi), sqrt(wood.random())
        u, v = a*k*cos(t), b*k*sin(t)
        X, D = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
        q = xyz(X,D,grond(D)+z)
        h, w = wood.uniform(.09,.18), wood.uniform(.034,.055)
        e, f = xyz(cos(t),sin(t),0), xyz(-sin(t),cos(t),0)
        for i in range(2):
            s = (e if i else f)*w*1.5
            bloei.face([q-s*.4,q+s*.4,q+s+up*h*.8,q-s+up*h*.8],wood.choice((5,6)))
        top = q+up*h
        bloei.face([top-e*w-f*w*.3,top-f*w+e*.2*w,top+e*w+up*.4*w,top+f*w+up*.3*w],wood.choice(kleuren))


def bed(x, d, a, b, n, kleuren, turn=0.):
    """A flower bed with its patch of earth."""
    q = Vak(None,x,d,0.,turn)
    VLAK.append(([q.point(1.08*a*cos(2*pi*i/16),1.08*b*sin(2*pi*i/16))[:2] for i in range(16)],'Aarde'))
    perk(x,d,a,b,n,kleuren,turn)


def struik(x, d, r, tint=(5,2,1,3), bloem=None):
    """A loose shrub, in flower if bloem names the colours."""
    z = grond(d)
    for _ in range(40):
        a, u = wood.uniform(0,2*pi), wood.uniform(-.4,1.)
        k = sqrt(max(0.,1-u*u))*wood.uniform(.7,1.05)
        c = xyz(x+r*k*cos(a),d+r*k*sin(a),z+.6*r+.7*r*u)
        e = Vector([wood.uniform(-1,1) for _ in range(3)]).normalized()*.085
        f = e.orthogonal().normalized()*.045
        crowns.face([c-e,c-f,c+e,c+f],wood.choice(tint))
        if bloem and u > .1 and wood.random() < .5:
            g = c+(xyz(cos(a)*k,sin(a)*k,0)+up*u)*.05
            bloei.face([g-e*.5-f,g-f*.9+e*.4,g+e*.5+f,g+f*.9-e*.4],wood.choice(bloem))


def voortuin(x, d, turn, w, l, deur, assen, kleuren, naar=None):
    """Flower borders on both sides of the front door, shrubs at the corners and a path of shells to the road or to the points in naar."""
    q = Vak(None,x,d,0.,turn)
    u = ((deur+.5)/assen-.5)*(w-.16)
    if naar:
        VLAK.append((Lijn([q.point(u,-l/2+.3)[:2],q.point(u,-l/2-.7)[:2],*naar],2).strook(.5),'Schelpen'))
    else:
        ver = 1.5
        for t in np.arange(.3,4.,.1):
            X, D, _ = q.point(u,-l/2-t)
            if abs(float(pad.ver(X,D))) < .7 or abs(float(kerkpad.ver(X,D))) < .5:
                ver = t
                break
        VLAK.append(([q.point(*e)[:2] for e in ((u-.24,-l/2-ver),(u+.24,-l/2-ver),(u+.24,-l/2+.3),(u-.24,-l/2+.3))],'Schelpen'))
    for a,b in ((-w/2-.1,u-.36),(u+.36,w/2+.1)):
        if b-a < .3:
            continue
        VLAK.append(([q.point(*e)[:2] for e in ((a,-l/2-.46),(b,-l/2-.46),(b,-l/2+.3),(a,-l/2+.3))],'Aarde'))
        X, D, _ = q.point((a+b)/2,-l/2-.26)
        perk(X,D,(b-a)/2,.17,round(26*(b-a)),kleuren,turn)
    for s in (-1,1):
        X, D, _ = q.point(s*(w/2+.32),-l/2+.1)
        struik(X,D,.3,wood.choice(((5,2,1,3),(5,6,7,2),(1,2,3,10))),wood.choice((kleuren,None)))
        X, D, _ = q.point(s*(w/2+.34),.22*l)
        struik(X,D,.34)


def moestuin(x, d, turn, w, l, rijen):
    """A kitchen garden with a row of every crop, the first one at the back."""
    q = Vak(None,x,d,0.,turn)
    VLAK.append(([q.point(s*w/2,t*l/2)[:2] for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],'Aarde'))
    for j,gewas in enumerate(rijen):
        v = l/2-(j+.5)*l/len(rijen)
        if gewas == 'bonen':                                               # beans climb their crossed poles
            for u in np.arange(-w/2+.22,w/2-.1,.3):
                for s in (-1,1):
                    a, b, c = q.point(u,v-.15*s)
                    A, B, _ = q.point(u,v+.05*s)
                    twigs.tube((a,b,c),(A,B,c+.95),.014,'Eik',n=3)
                for _ in range(26):
                    t, s = wood.random(), wood.choice((-1,1))
                    a, b, c = q.point(u+wood.uniform(-.13,.13),v-.15*s*(1-1.3*t))
                    m = xyz(a,b,c+.08+.86*t)
                    e = Vector([wood.uniform(-1,1) for _ in range(3)]).normalized()*.062
                    f_ = e.orthogonal().normalized()*.04
                    bloei.face([m-e,m-f_,m+e,m+f_],wood.choice((5,6,5,6,0)))
            continue
        tint, r, stap, hoog = {'kool':((7,7,5),.15,.34,.5),'sla':((8,8,6),.12,.27,.35),'biet':((9,9,5),.1,.24,.9),'prei':((5,7),.05,.13,2.6),'wortel':((6,8),.07,.15,1.5)}[gewas]
        for u in np.arange(-w/2+.2,w/2-.1,stap):
            a, b, c = q.point(u+wood.uniform(-.02,.02),v)
            m = xyz(a,b,c)
            for i in range(9):
                t, k = 2.4*i, r*(1.1-.07*i)
                out, side = xyz(cos(t),sin(t),0), xyz(-sin(t),cos(t),0)
                tip = m+out*k+up*(k*hoog*(.6+.12*i))
                mid = m.lerp(tip,.6)+up*.02
                bloei.face([m+up*.01,mid-side*.42*r,tip,mid+side*.42*r],wood.choice(tint))


NAAR = {10:[(-5.6,-54.3),(-3.9,-54.5)],15:[(4.2,-55.),(1.8,-55.4),(-.4,-55.5)]}
for i,(x,d,a,w,l,h,muur,dak,vorm,k,n,look) in enumerate(huizen):
    voortuin(x,d,a,w,l,(1,0,2,0)[i%4],n,((0,2),(1,4),(2,3),(0,1,2),(4,2),(3,0))[i%6],NAAR.get(i))
for punten in ([(-3.15,-42.4),(-2.95,-40.4),(-3.5,-38.3),(-3.4,-36.7)],[(3.05,-41.4),(2.95,-39.4),(3.5,-37.6),(3.7,-36.3)]):    # to the tea houses
    VLAK.append((Lijn(punten,2).strook(.46),'Schelpen'))
moestuin(3.05,-47.1,.06,2.3,3.2,('bonen','kool','sla','prei','biet','kool','wortel'))
moestuin(-9.4,-47.9,-.14,1.5,2.6,('bonen','sla','kool','biet','wortel'))
moestuin(14.6,-47.4,.2,2.4,2.2,('kool','sla','prei','kool'))
moestuin(-17.4,-49.2,-.1,2.4,2.,('bonen','kool','sla','biet'))
bos()
treurwilg(-9.1,-32.7,3.3,.18)
bos()
for x,d,h,t,s in ((-4.6,-39.4,1.7,appel,1.1),(4.6,-38.6,1.6,appel,1.15),(-4.6,-48.4,1.9,appel,1.15),(4.7,-44.4,2.,appel,1.15),(9.4,-42.2,2.6,linde,.95),(-9.9,-44.2,2.7,linde,.95),(13.9,-39.4,2.7,kastanje,1.),(-14.6,-40.6,2.6,iep,1.),
                  (9.1,-33.4,2.2,berk,.9),(-13.4,-36.,2.4,linde,.9),(13.6,-31.6,2.3,linde,.9),(18.4,-28.4,2.4,iep,.95),(-18.,-31.4,2.4,kastanje,.95),(-22.8,-30.2,2.4,linde,.95),(23.2,-25.8,2.4,berk,.95),
                  (19.2,-36.,2.6,linde,1.),(-19.8,-38.6,2.7,linde,1.),(24.4,-33.,2.7,iep,1.),(-25.4,-37.,2.7,kastanje,1.),(-10.2,-54.6,2.5,appel,1.1),(8.6,-54.8,2.5,appel,1.1),(-15.4,-51.2,2.6,linde,1.),(14.2,-51.,2.6,kastanje,1.),
                  (2.2,-58.2,2.,appel,1.1),(4.6,-57.6,2.1,appel,1.1),(6.9,-58.6,2.1,appel,1.1),(-7.8,-57.4,2.3,linde,1.),(20.4,-48.6,2.8,linde,1.),(-21.6,-48.8,2.8,iep,1.),(4.8,-62.5,2.6,linde,1.),(-10.4,-62.,2.6,kastanje,1.),
                  (12.2,-62.,2.6,linde,1.),(-17.,-60.,2.7,linde,1.)):
    boom(x,d,h,s,t,42,16,.74)
bos()
for x,d,h,t in ((10.2,1.9,2.2,linde),(16.9,-1.2,2.4,iep),(20.3,-3.,2.4,linde),(24.4,-4.8,2.6,kastanje),(6.2,10.2,2.2,linde),(10.1,10.2,2.3,iep),(14.4,9.4,2.4,linde),(17.9,8.8,2.6,kastanje),(21.6,8.2,2.4,linde),(25.6,7.,2.6,iep),
                (15.8,16.4,2.4,linde),(22.8,14.6,2.6,linde),(27.2,13.4,2.6,iep),(11.9,17.8,2.4,linde),(7.9,17.6,2.2,berk),(28.,-6.4,2.6,linde),(-22.6,2.6,2.4,linde),(-15.6,3.8,2.2,iep)):
    boom(x,d,h,1.,t,30,13)
bos()
r = Random(31)
for u,d0,d1 in ((KOLOM[7],11.,40.),(KOLOM[9],10.8,31.),(KOLOM[11],12.,31.),(KOLOM[5],10.8,44.),(KOLOM[14],20.,46.),(KOLOM[16],20.,46.)):    # pollard willows along some of the ditches
    for d in np.arange(d0,d1,4.6):
        if r.random() < .8:
            knotwilg(u+VT*(d-10.)+.42,d+r.uniform(-.6,.6),r.uniform(1.4,1.8),34,True)
bos()
for x,d,n,b,h in ((-11.8,-30.8,120,.6,.75),(-20.4,-27.6,140,.8,.75),(-26.4,-26.,120,.8,.75),(8.,-29.9,70,.4,.65),(18.6,-23.2,120,.7,.75),(26.6,-20.,120,.8,.75),(-.95,-36.6,40,.18,.55),(1.55,-37.4,30,.16,.55),(-1.9,-53.,40,.25,.55),
                  (-25.4,-8.9,140,.9,.7),(-16.6,-5.5,90,.6,.65),(-9.3,-4.7,70,.3,.6),(-4.2,-2.4,50,.25,.6),(10.8,-7.,70,.4,.6),(17.4,-8.7,90,.5,.65),(23.4,-10.8,120,.8,.7)):
    riet(x,d,n,b,h)
bos()
for u in KOLOM[5:15]:                                                      # and reeds beside the nearest ditches
    for d in np.arange(10.4,30.,1.1):
        if r.random() < .6:
            riet(u+VT*(d-10.)+r.choice((-.26,.26)),d,13,.2,.42,polder(d)-.16,True)
bos()
for punten in (langs(pad,-9.8,-5.,-1.08),langs(pad,4.4,8.6,-1.08),langs(pad,10.4,13.6,-1.08),langs(pad,-14.6,-11.4,-1.08),langs(pad,-21.4,-16.,-1.08),langs(pad,15.4,20.6,-1.08),langs(kerkpad,-3.9,-4.6,-.8)):
    haag(punten,.36,.24,dicht=70)
for (x0,d0),(x1,d1) in (((4.6,-45.2),(4.4,-49.4)),((-9.3,-38.8),(-8.9,-35.2)),((9.2,-37.6),(9.,-34.3)),((13.6,-35.4),(13.2,-32.2)),((-13.2,-37.2),(-13.1,-34.4)),((-18.2,-35.),(-17.8,-31.2)),((18.6,-32.4),(18.2,-29.)),
                        ((-10.6,-50.4),(-14.8,-50.)),((9.,-52.),(13.,-50.4)),((-8.4,-49.3),(-10.6,-49.6))):
    haag([(x0,d0),(x1,d1)],.36,.24,dicht=70)
for x,d,a,b,n,kl,t in ((-2.05,-38.9,.32,.6,40,(0,2),.1),(-4.3,-36.7,.3,.5,30,(1,4),.2),(-4.2,-41.1,.5,.3,34,(3,2),0.),(2.25,-38.4,.3,.6,38,(3,2),-.1),(4.4,-39.85,.45,.26,34,(0,1),.2),(4.6,-36.9,.25,.5,28,(4,1),0.),(1.75,-50.8,.6,.5,56,(0,2,3),0.),
                       (3.3,-51.4,.5,.4,44,(1,4,0),0.),(-4.5,-46.,.4,.5,40,(1,4,0),.1),(10.4,-37.,1.,.22,36,(4,1),.4),(-10.9,-39.,1.,.22,36,(0,2),-.3),(15.2,-34.4,1.,.22,36,(3,2),.5),(-15.3,-36.6,1.,.22,36,(1,0),-.2),
                       (9.6,-31.6,.7,.3,32,(0,1),.3),(-8.3,-35.4,.5,.3,30,(3,2),0.),(6.,-55.3,.8,.3,44,(0,1,2),0.),(-6.6,-55.4,.8,.3,44,(3,2),0.),(-4.15,-50.4,.2,.6,30,(0,2),.2)):
    bed(x,d,a,b,n,kl,t)
for x,d in ((-3.05,-37.),(-3.85,-37.1),(3.3,-36.6),(4.05,-36.5),(2.65,-40.9),(3.5,-40.8),(-3.6,-41.9),(-2.7,-41.9)):
    bol(x,d,.22)
bos()


def pollen(n, x0, x1, d0, d1, h, bloem=.12):
    """Tufts of grass, daisies and buttercups on the open lawn."""
    X = np.array([wood.uniform(x0,x1) for _ in range(n)])
    D = np.array([wood.uniform(d0,d1) for _ in range(n)])
    vrij = ~nat(X,D,omtrek)
    for l,b in ((pad,.86),(kerkpad,.66),(dijkweg,.76)):
        vrij &= np.abs(l.ver(X,D)) > b
    for l in (over,rechts,links):
        vrij &= np.abs(l.ver(X,D)) > .2
    for q,_ in VLAK:
        vrij &= ~nat(X,D,q)
    for x,d,a,w,l,*_ in (*huizen,*dorp):
        u, v = (X-x)*cos(a)+(D-d)*sin(a), (D-d)*cos(a)-(X-x)*sin(a)
        vrij &= (np.abs(u) > w/2+.08)|(np.abs(v) > l/2+.08)
    for x,d in zip(X[vrij],D[vrij]):
        q = xyz(float(x),float(d),grond(float(d))-.01)
        for _ in range(4):
            a, k = wood.uniform(0,2*pi), h*wood.uniform(.6,1.2)
            out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
            tip = q+out*.45*k+up*k
            bloei.face([q-side*.13*h,q+side*.13*h,tip],wood.choice((5,6,6,8)))
        if wood.random() < bloem:
            m, r_ = q+up*1.15*h, .026
            bloei.face([m+xyz(r_,0,0),m+xyz(0,r_,.01),m-xyz(r_,0,0),m-xyz(0,r_,.01)],wood.choice((1,2,2)))


def plompen(x, d, n, a, b):
    """Water lilies in the lee of the bank."""
    vol = []
    for _ in range(9*n):
        t, k = wood.uniform(0,2*pi), sqrt(wood.random())
        X, D, r = x+a*k*cos(t), d+b*k*sin(t), wood.uniform(.09,.15)
        if len(vol) == n:
            break
        if not bool(nat(np.array(X),np.array(D),omtrek)) or min(abs(float(l.ver(X,D))) for l in (over,rechts,links)) < .22 or any(hypot(X-p,D-q) < r+e for p,q,e in vol):
            continue
        vol.append((X,D,r))
        t = wood.uniform(0,2*pi)
        bloei.face([xyz(X+r*cos(t+.35+5.6*i/8),D+r*sin(t+.35+5.6*i/8),peil+.028) for i in range(9)]+[xyz(X,D,peil+.028)],wood.choice((5,6,6)))
        if wood.random() < .3:
            for i in range(6):
                e = xyz(cos(t+i*pi/3),sin(t+i*pi/3),0)
                f_ = xyz(-sin(t+i*pi/3),cos(t+i*pi/3),0)
                m = xyz(X,D,peil+.035)
                bloei.face([m,m+e*.035+f_*.02+up*.03,m+e*.06+up*.06,m+e*.035-f_*.02+up*.03],2)


for x,d,n,a,b in ((-1.75,-32.7,20,.95,.6),(2.35,-32.3,16,.8,.6),(.9,-37.4,9,.3,1.),(.45,-48.8,9,.35,1.),(-1.7,-58.4,10,.4,1.),(-9.9,-30.6,16,1.2,.6),(-7.4,-2.7,12,.7,.4),(12.2,-8.,16,1.2,.5),(18.2,-10.4,18,1.4,.5)):
    plompen(x,d,n,a,b)
pollen(5200,-30.,30.,-61.,-25.,.1)
pollen(1500,-28.,30.,-9.,7.6,.1,.08)
kern.draw('Heggen',0,0,0)
bloei.flush('Terrace flowers')['breeze'] = .3


# --- Life --------------------------------------------------------------------------------

group('18  •  Mensen en dieren')


def fiets(p, x, d, a, z=None, k=1.75, rijder=None):
    """A bicycle, with someone upright in the saddle if rijder names a coat."""
    q = Vak(p,x,d,grond(d)+.02 if z is None else z,a,k)
    m = rijder and '2f3a4c' or lot.choice(('2f3a4c','23262b','7a2f2b','3d6a72','c9c4b8','23262b','35506b'))
    for u in (-.088,.088):
        q.tube((u,-.006,.056),(u,.006,.056),.056,'Rubber',n=9)
    for a_,b_ in (((-.088,0,.056),(-.04,0,.15)),((-.04,0,.12),(.055,0,.14)),((-.02,0,.05),(.05,0,.13)),((.088,0,.056),(.055,0,.19)),((.05,-.045,.19),(.05,.045,.19))):
        q.tube(a_,b_,.008,m,n=3)
    if not rijder:
        q.block(-.045,0,.158,.05,.03,.016,'Rubber')
        return
    for s in (-1,1):
        q.tube((-.035,.018*s,.15),(.01+.015*s,.022*s,.04),.016,'2f3a4c',n=4)
        q.tube((-.02,.03*s,.25),(.05,.035*s,.185),.011,rijder,n=4)
    q.vertical(-.032,0,.14,.27,.034,rijder,.03,n=6)
    q.vertical(-.028,0,.27,.325,.02,'c98f68',.022,n=6)
    q.vertical(-.03,0,.305,.34,.026,lot.choice(haar),.016,n=6)


def koe(p, x, d, a, graast=True, vlekken=0, k=1.):
    """A black and white cow. Every number of vlekken gives another pattern."""
    q, r = Vak(p,x,d,grond(d),a,k), Random(40+vlekken)
    vlek = [(r.uniform(-.32,.3),r.uniform(0.,2*pi),r.uniform(.085,.15)) for _ in range(8)]
    ringen, n = ((-.35,.43,.05),(-.33,.42,.115),(-.24,.41,.15),(-.12,.4,.15),(0.,.4,.155),(.12,.41,.15),(.23,.43,.145),(.32,.45,.11),(.37,.47,.07)), 10
    punt = lambda i,j: (ringen[i][0],.92*ringen[i][2]*cos(2*pi*j/n),ringen[i][1]+1.08*ringen[i][2]*sin(2*pi*j/n))
    for i in range(len(ringen)-1):
        for j in range(n):
            u, t = (ringen[i][0]+ringen[i+1][0])/2, 2*pi*(j+.5)/n
            zwart = any(hypot(u-U,.15*((t-T+pi)%(2*pi)-pi)) < R for U,T,R in vlek)
            q.face([punt(i,j),punt(i,j+1),punt(i+1,j+1),punt(i+1,j)][::-1],ZWART if zwart else WITBONT)
    q.face([punt(0,j) for j in range(n)],WITBONT)
    kop, snuit = ((.47,0,.3),(.57,0,.1)) if graast else ((.49,0,.56),(.64,0,.5))
    q.tube((.33,0,.47),kop,.09,ZWART if vlekken%2 else WITBONT,.06,n=7)
    q.tube(kop,snuit,.066,ZWART,.045,n=7)
    for s in (-1,1):
        q.tube((kop[0]-.01,s*.05,kop[2]+.05),(kop[0]-.04,s*.13,kop[2]+.07),.022,ZWART,n=4)
        for u in (-.26,.25):
            q.tube((u,s*.075,.34),(u+.01,s*.08,0),.036,WITBONT if (u > 0) == bool(vlekken%2) else ZWART,.024,n=5)
    q.tube((-.35,0,.5),(-.38,0,.18),.012,ZWART,.02,n=4)


def schaap(p, x, d, a, k=1.):
    q = Vak(p,x,d,grond(d),a,k)
    rings(q,[[(u,s*cos(2*pi*j/8),.3+1.05*s*sin(2*pi*j/8)) for j in range(8)] for u,s in ((-.25,.05),(-.2,.14),(0.,.17),(.17,.14),(.23,.06))],WITBONT)
    q.tube((.2,0,.36),(.33,0,.26),.065,'5a5048',.04,n=6)
    for s in (-1,1):
        for u in (-.13,.12):
            q.tube((u,s*.07,.2),(u,s*.07,0),.022,'5a5048',n=4)


def kip(p, x, d, a, m='f1ece0'):
    q = Vak(p,x,d,grond(d),a,1.3)
    q.tube((-.09,0,.17),(.05,0,.13),.055,m,.05,n=6)
    q.tube((.05,0,.14),(.09,0,.23),.036,m,.024,n=5)
    q.block(.095,0,.265,.045,.012,.03,'Rood')
    q.tube((.1,0,.23),(.14,0,.22),.012,'Mosterd',.003,n=3)
    for s in (-1,1):
        q.tube((0,s*.025,.09),(0,s*.025,0),.007,'Mosterd',n=3)


def waslijn(p, x, d, a, L, goed):
    """The washing between two posts."""
    q = Vak(p,x,d,grond(d),a)
    for s in (-1,1):
        q.vertical(s*L/2,0,0,1.05,.03,'Wit',n=5)
        q.block(s*L/2,0,1.02,.04,.3,.04,'Wit')
    for v in (-.12,.12):
        q.tube((-L/2,v,1.045),(L/2,v,1.045),.008,'Zeildoek',n=3)
    u = -L/2+.12
    for w,h,m in goed:
        for v,k in ((-.13,1),(-.118,-1)):
            q.face([(u,v,1.04-h),(u+w,v,1.04-h),(u+w,v,1.04),(u,v,1.04)][::k],m)
        u += w+.07


ZWART, WITBONT = bd._fade(surface('Zwartbont','2f2c2e',.8).copy(),MIST,.1), bd._fade(surface('Witbont','f3efe6',.8).copy(),MIST,.1)
r = Random(1613)
p = city_parts()
i = 0
for m0,m1,d0,d1,n,dier in ((8,9,11.4,18.,4,'koe'),(9,10,12.,18.6,4,'koe'),(9,10,21.,30.,5,'koe'),(7,8,21.,30.,5,'koe'),(10,11,11.4,18.6,7,'schaap'),(6,7,11.,18.4,5,'koe'),(10,11,21.,30.,4,'koe'),(8,9,34.,50.,6,'koe'),
                           (11,12,21.,30.,6,'schaap'),(5,6,20.6,30.,6,'schaap'),(11,12,34.,50.,6,'koe'),(12,13,34.,50.,5,'koe'),(13,14,21.,31.,4,'koe'),(4,5,12.,30.,6,'koe'),(15,16,21.,31.,5,'schaap'),(7,8,34.,52.,6,'koe')):
    staan = []
    for _ in range(60):
        if len(staan) == n:
            break
        u, d = r.uniform(KOLOM[m0]+.9,KOLOM[m1]-.9), r.uniform(d0,d1)
        if all(hypot(u-a,d-b) > 1.3 for a,b in staan):
            staan.append((u,d))
            i += 1
            (koe if dier == 'koe' else schaap)(p,u+VT*(d-10.),d,r.choice((0.,pi))+r.uniform(-.6,.6),*((r.random() < .7,i,1.05) if dier == 'koe' else (1.05,)))
p.draw('Koeien en schapen',0,0,0)

p = city_parts()
wandel = []
for lijn_,s0,s1,o,n in ((pad,pad.bij(x=-24.),pad.bij(x=-1.6),.45,26),(pad,pad.bij(x=2.6),pad.bij(x=25.),.45,26),(kerkpad,1.,16.,.3,9),(dijkweg,dijkweg.bij(x=-22.),dijkweg.bij(x=14.4),.4,24),(dijkweg,dijkweg.bij(x=17.),dijkweg.bij(x=26.),.4,8)):
    for _ in range(n):
        x, d, _a = lijn_.at(r.uniform(s0,s1),r.uniform(-o,o))
        wandel.append((x,d,grond(d)+.01,r.choice((1,2,2,3))))
for x,d,n in ((-6.6,-34.8,2),(7.2,-33.8,2),(1.95,-45.2,1),(-3.2,-39.6,2),(3.05,-38.6,2),(3.2,-49.3,1),(-8.2,-46.4,1),(9.9,-40.9,2),(1.2,-55.2,1),(-5.4,-54.2,1),(2.1,-52.6,1),(3.9,-3.9,2),(-1.4,-4.0,2),(1.4,-3.95,1),(7.2,-5.1,2),(9.9,-5.3,2),(-4.9,-.9,2),(-13.8,-4.1,2),(-8.9,-3.4,1),
              (-17.6,-3.8,2),(11.2,-5.4,2),(17.,-7.4,2),(20.,-8.2,2)):
    wandel.append((x,d,.01,n))
for a in (-.55,.35):                                                       # on the gallery of De Kat
    wandel.append((KX+2.45*sin(a),KD-2.45*cos(a),3.47,2 if a < 0 else 1))
strollers('Wandelaars',9,[e for e in wandel if e[1] < -25.],zomer,.62)
strollers('Wandelaars • Zaanse Schans',10,[e for e in wandel if e[1] > -25.],zomer,.52)
for lijn_,plekken in ((pad,((-19.,1),(-11.4,-1),(-3.,1),(3.4,-1),(8.,1),(13.2,-1),(18.8,1),(23.,1))),(dijkweg,((-16.,1),(-7.6,-1),(-2.6,1),(5.9,1),(11.2,-1),(19.4,1)))):
    for x0,k in plekken:
        x, d, a = lijn_.at(lijn_.bij(x=x0),-.36*k)
        fiets(p,x,d,a+(0. if k > 0 else pi),rijder=r.choice(zomer))
for s,k in ((3.6,1),(9.,-1),(13.4,1)):
    x, d, a = kerkpad.at(s,-.3*k)
    fiets(p,x,d,a+(0. if k > 0 else pi),rijder=r.choice(zomer))
x, d, z = brug.point(.5,.2,.24)                                            # and one on the drawbridge
fiets(p,x,d,brug.hoek,z,rijder='c9503f')
for x0,d0,n in ((-3.05,-45.15,5),(3.7,-43.35,5),(1.8,-3.85,4)):
    for i in range(n):
        fiets(p,x0-.24*i,d0,pi/2+r.uniform(-.12,.12))
for x,d,a in ((-2.,-37.6,.3),(2.4,-36.7,.2),(-4.1,-47.2,2.4),(-11.6,-33.,.2),(11.2,-30.8,-.4),(1.35,-49.3,1.3),(9.4,-4.9,.1),(19.4,-8.,-.2)):
    bankje(p,x,d,a)
for x,d,a,n in ((-5.,-35.,.4,2),(5.8,-33.7,.9,2),(-6.7,-35.2,-.3,2),(9.9,-31.3,.2,2),(3.3,-3.95,.3,0)):
    tafel(p,x,d,a,n)
for x,d,m in ((-6.7,-35.05,'Rood'),(9.9,-31.15,'Zeildoek')):
    parasol(p,x,d,.6,1.05,m)
for x0,x1 in ((-8.7,-7.55),(-6.75,-3.5),(-2.75,-1.7),(2.2,2.7),(3.4,5.3),(6.,8.8),(-12.9,-10.),(10.2,12.8),(-17.6,-14.4),(14.2,18.)):
    hek(p,langs(pad,x0,x1,1.08))
hek(p,[rechts.at(e,.34)[:2] for e in stappen(rechts.bij(d=-44.4),rechts.bij(d=-49.6),1.)])
wit_bruggetje(p,-1.65,-55.55,.04,2.3,.8)
waslijn(p,2.9,-53.4,.12,2.5,((.42,.5,'f4f0e6'),(.24,.32,'8fb0cf'),(.24,.32,'d8705a'),(.5,.56,'f4f0e6'),(.22,.4,'e8c66a'),(.36,.44,'f4f0e6')))
waslijn(p,-9.1,-56.4,-.1,1.9,((.46,.5,'f4f0e6'),(.24,.36,'5f8f7a'),(.3,.42,'f4f0e6'),(.24,.32,'d8705a')))
for x,d,a in ((3.4,-56.2,.4),(3.9,-56.6,2.8),(4.5,-56.1,5.),(2.9,-56.9,1.2),(5.3,-56.8,3.6),(-8.3,-54.2,.2),(-8.8,-54.7,2.2),(-7.9,-54.9,4.)):
    kip(p,x,d,a,r.choice(('f1ece0','f1ece0','a8643a','5a4a42')))
for x,d,z,a in ((-9.7,-39.4,0.,2.),(2.45,-34.7,0.,1.6)):                      # flag poles
    p.vertical(x,d,z,z+2.7,.035,'Wit',.02,n=6)
    vlaggen.append((x,d,z+2.66,.95,('b3282d','f4f1ea','24458c')))
p.draw('Fietsen en hekken',0,0,0)
for i,(x,d,z,w,m) in enumerate(vlaggen):
    tricolour('Vlag %d'%(i+1),x,d,z,w,m,.3-.14*(i%3))


# --- Light -------------------------------------------------------------------------------

group('19  •  Licht')
p = city_parts()
for x0 in (-23.,-17.4,-12.,-7.6,-2.9,3.6,8.6,13.6,18.4,23.4):
    lantaarn(p,*pad.at(pad.bij(x=x0),.88)[:2],1.3,1.1)
for s in (4.6,10.4,16.8):
    lantaarn(p,*kerkpad.at(s,.72)[:2],1.25,1.)
for x0 in (-20.,-14.4,-9.2,-3.,3.6,7.,10.4,14.,18.,22.4):
    lantaarn(p,*dijkweg.at(dijkweg.bij(x=x0),.8)[:2],1.2,1.)
for x,d,k in ((-3.3,-3.4,1.1),(4.9,-4.,1.1),(-13.6,-4.,.9),(-9.6,-4.05,.8),(-4.4,-.6,.9),(6.9,-5.1,1.),(10.3,-5.6,1.),(-17.4,-4.1,.8),(-21.4,-3.6,.8),(16.6,-7.1,1.),(20.4,-8.4,1.),(22.95,-8.7,.9),(-4.85,-36.3,.9),(5.1,-36.4,.9),(3.9,-54.3,1.),(-9.4,-34.4,.8),(9.6,-31.4,.8),
              (-14.9,-31.8,.8),(16.6,-27.6,.8),(12.,12.,.8),(20.,9.,.8),(8.4,12.2,.8)):
    lantaarn(p,x,d,1.2,k)
p.draw('Lantaarns',0,0,0)
for (x,d,z),k in lichten:
    # The lantern glass shows in the water, not the light source inside it.
    lamp('Zaan • licht',xyz(x,d,z),40.*k,.1,'ffc47c').visible_glossy = False
for (x,d,z),(X,D,Z),k in (((-3.6,-6.,2.4),(KX,KD,6.4),330.),((4.2,-6.6,3.),(KX+.3,KD,8.),260.),((-7.6,-4.7,1.2),(ZX,ZD,4.8),200.),((-14.8,-6.2,1.4),(JX,JD,5.),130.),((5.4,-6.4,1.4),(HX,HD,4.8),130.),((-22.2,-6.4,1.4),(BX,BD,4.6),90.)):
    lamp('Schijnwerper',xyz(x,d,z),k,.5,'ffe2ba',xyz(X,D,Z)).visible_glossy = False


# --- Ground and water, now that the paths, the beds and the wakes are known ---------------

def bodem():
    """Both banks as one sheet, cut along the shores, the paths and the beds, so that nothing lies on top of it."""
    from mathutils.geometry import delaunay_2d_cdt
    vlakken = [*VLAK,(pad.strook(1.5),'Klinkers'),(kerkpad.strook(1.1),'Klinkers'),(dijkweg.strook(1.3),'Klinkers'),
               ([(KX-3.4,-4.),(KX+6.,-4.2),(KX+6.2,1.6),(KX-3.6,1.6)],'Klinkers'),([(HX-1.8,-5.4),(HX+3.8,-6.2),(HX+3.8,.2),(HX-1.8,.4)],'Klinkers'),([(JX-4.3,-4.2),(JX+3.2,-4.),(JX+3.2,1.),(JX-4.3,1.2)],'Schelpen'),
               ([(ZX-3.,-.6),(ZX+2.2,-1.),(ZX+2.4,4.6),(ZX-3.2,4.6)],'Schelpen'),([(BX-3.,-4.6),(BX+3.2,-3.6),(BX+3.2,1.2),(BX-3.,1.2)],'Schelpen')]
    punten, randen = [], []
    def lijn(q, dicht=True):
        n = len(punten)
        punten.extend(Vector(e) for e in q)
        randen.extend((n+i,n+(i+1)%len(q)) for i in range(len(q)-(not dicht)))
    lijn(omtrek)
    for q,_ in vlakken:
        lijn(q)
    for d in (7.8,8.4,9.,9.6):
        lijn([(x,d) for x in np.arange(-42.,42.1,1.4)],False)
    for j,d in enumerate(np.arange(-86.,7.,1.7)):
        punten.extend(Vector((x+.85*(j%2),d)) for x in np.arange(-42.,42.,1.7))
    vs, _, fs, *_ = delaunay_2d_cdt(punten,randen,[],0,1e-4)
    P = np.array([v[:] for v in vs])
    F = np.array(fs)
    x, d = P[F].mean(1).T
    goed = ~nat(x,d,omtrek) & (np.abs(x) < 42.) & (d > -86.) & (d < 9.7)
    soort = np.full(len(F),'Gras',object)
    for q,m in vlakken[::-1]:
        soort[nat(x,d,q)] = m
    p = city_parts()
    for f,m in zip(F[goed],soort[goed]):
        p.face([(float(u),float(v),grond(float(v))) for u,v in P[f]],m)
    p.draw('Road bed',0,0,0)


bodem()
water_leggen()
