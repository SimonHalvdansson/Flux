"""Haarlem. The windmill De Adriaan in the bend of the Spaarne, looking south-west (218 degrees) from above the east bank.

The order from left to right is the one seen from some 240 m north-east of the mill, with the angles and distances pressed together. Bearings from there:
the domed prison (160 degrees) and the Amsterdamse Poort (169) on the east bank, the Waag, the Bakenesserkerk (206), Teylers Museum (208) and the
Gravestenenbrug, the Nieuwe Kerk (213), the mill (218), the Grote Kerk of St Bavo (226), the town hall (232) and the cathedral of St Bavo (237). The old
churches show their choir and their north side.
The horizon runs from the bulb fields of the south (200 to 215 degrees) to the dunes, the sea off Zandvoort (260) and the woods of Overveen and
Bloemendaal (from 290). The river really turns away to the north (right) below the mill, here it comes on towards the viewer. Drawn from memory without
photographs: sizes, colours and details are assumptions. The near bank with its houses, almshouse court and flower market is invented, and so are the
rows of houses and the boats.
"""
from bisect import bisect_right
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 13., 190., 3.8
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from civic import lathe, polygon, rings, strollers, tricolour
from dutch_gables import gabled_roof, gevel
from hillside import TreeSpan, color, foliage, key, moments

lot, peil = Random(1779), -.8             # the year of the mill. The water lies this far below the quays
lens = bd.Lens()
grond = lens.recede(9.,0.,172.,.4125)     # one ground from the river to the dunes

for name,tone,shade in (
        ('Wit','f5f1e6','dcd6c8'), ('Creme','eadfc6','cdbf9f'), ('Klinkers','96786a','6f5648'), ('Kinderkopjes','99928a','6f6a66'), ('Kade','b3aba0','8d877f'),
        ('Stoep','c6beb2','a29a8f'), ('Arduin','9fa2a2','777b7e'), ('Gras','7f9d4e','567538'), ('Vlonder','a58a66','77603f'), ('Grind','d3c5a7','ae9f82'),
        ('Natuursteen','d5cab3','ada082'), ('Hardsteen','a9aca8','7f8584'), ('Kerksteen','bcae95','94866c'),
        ('Kerksteen licht','d8ccb4','b6a98d'), ('Bakenes','f3ecdc','d6cbb2'), ('Beton','cfcabf','aaa499')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade in (('Baksteen','a5533b','773728'), ('Baksteen donker','7f4336','572d26'), ('Baksteen licht','bd7f5c','925840'), ('Baksteen bruin','8d6650','664636'),
                        ('Baksteen geel','cba87a','a18355'), ('Kaaimuur','8a6152','624339'), ('Molensteen','a85b41','7a3c2b'), ('Kathedraalsteen','b98f68','8f6846')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade,course in (('Leien','5b6675','3c4754',.115), ('Lood','78828b','545e68',.3), ('Koper','6fa794','457a69',.3), ('Molenrok','4c4038','2a2320',.12), ('Rok licht','6b5a4c','463a31',.12)):
    city_bond(surface(name,tone,.6,texture=(shade,(1.2,1.4,2.1),.02)),course=course)
for name,tone,shade in (('Pannen','bd5b3b','8a3f2b'), ('Pannen donker','8f4a38','643226'), ('Pannen zwart','55565d','383a41'), ('Pannen oud','a9664a','774435')):
    city_pantiles(name,tone,shade,rib=.13,course=.1)
for name,tone,rough,metal in (
        ('Gietijzer','2c3536',.45,.35), ('Rood','c4362a',.5,0.), ('Rubber','26282b',.8,0.), ('Eik','7a5638',.6,0.), ('Mast','a9743f',.45,0.),
        ('Teer','2a2b30',.5,.05), ('Zink','9aa3a8',.45,.2), ('Haag','4f6f3a',.9,0.), ('Zeil','fbf3e0',.7,0.), ('Tanzeil','9a4f30',.75,0.), ('Scheepsgroen','2f5a45',.45,.05),
        ('Scheepsrood','8f2f28',.45,.05), ('Scheepsblauw','2b4b70',.45,.05), ('Scheepsgrijs','6f7b84',.45,.05), ('Mosterd','e0ab3e',.5,0.),
        ('Goud','f0bd55',.3,.7), ('Antraciet','3c4249',.5,.1), ('Galmgat','3d4048',.8,0.),
        ('Molenwit','fbf8ef',.5,0.), ('Molenrood','c23428',.45,0.), ('Molengroen','2f6a50',.45,0.), ('Doek','fdf6e6',.75,0.), ('Doek licht','f3e8d2',.75,0.), ('Brugwit','f7f5ee',.45,0.)):
    surface(name,tone,rough,metal)


def gloed(name, tone, glas=None, **kracht):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,tone,.6 if glas is None else .3,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',kracht[m],f)


gloed('Lichtraam','ffb868',day=.12,evening=.8,dusk=1.1,night=1.,dawn=.6)
gloed('Kerkraam','ffb260','59626b',day=.02,evening=.3,dusk=.7,night=.85,dawn=.3)
gloed('Molenraam','ffb35c','4a4a4c',day=.05,evening=.7,dusk=1.1,night=1.2,dawn=.5)
gloed('Corso • boordlicht','ffbf71','ffefcd',day=.12,evening=1.9,dusk=2.4,night=3.,dawn=1.2)
gloed('Rondvaart • glas','ffbd70','3a5363',day=.03,evening=.38,dusk=.7,night=1.05,dawn=.36)
ruiten = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey','cool','amber')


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


def glad(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def stappen(a, b, stap):
    n = max(1,round(abs(b-a)/stap))
    return [a+(b-a)*i/n for i in range(n+1)]


class Oever:
    """A shore as a line of points with the land on its left."""
    kant = 1

    def __init__(self, punten, rond=4):
        for _ in range(rond):             # cut the corners until they are round
            punten = [punten[0],*[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(punten,punten[1:]) for t in (.25,.75)],punten[-1]]
        self.punten, self.weg = punten, [0.]
        for a,b in zip(punten,punten[1:]):
            self.weg.append(self.weg[-1]+hypot(b[0]-a[0],b[1]-a[1]))
        self.lengte = self.weg[-1]
        self.A = np.array(punten)

    def at(self, s, o=0.):
        """The point o metres inland after s metres, and the course there."""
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
        """Distance from the water, negative beyond the shore. Takes arrays too."""
        P = np.stack(np.broadcast_arrays(x,d),-1).astype(float)[...,None,:]
        a, e = self.A[:-1], self.A[1:]-self.A[:-1]
        t = np.clip(((P-a)*e).sum(-1)/(e*e).sum(-1),0.,1.)
        r = P-a-t[...,None]*e
        w = np.hypot(r[...,0],r[...,1])
        i = w.argmin(-1)
        kant = e[...,0]*r[...,1]-e[...,1]*r[...,0]
        return np.take_along_axis(w*np.sign(kant),i[...,None],-1)[...,0]


group('09  •  Spaarne')
MX, MD, MT, MS = -2.9, -1.5, .3, .905     # De Adriaan, how far its cap looks to the right of the viewer, and its scale
oost = Oever([(5.2,-92.),(4.9,-74.),(4.4,-62.),(3.3,-52.),(1.2,-43.5),(-2.2,-36.4),(-7.,-30.6),(-12.6,-26.8),(-19.5,-24.4),(-28.,-23.2),(-48.,-22.8)])
kaap = Oever([(-48.,-16.8),(-28.,-16.6),(-18.,-15.8),(-12.,-13.4),(-8.2,-10.),(-5.8,-7.),(-4.4,-5.),(-2.7,-4.3),(-.6,-3.6),(.1,-1.6),(-.6,.3),(-3.2,1.9),(-6.,3.4),(-8.6,5.4),
              (-11.2,8.2),(-14.2,12.),(-17.8,16.5),(-22.5,22.),(-29.,30.),(-36.,38.)])
west = Oever([(-33.,45.),(-26.,37.),(-20.,29.),(-14.8,22.),(-10.8,17.),(-7.4,12.8),(-4.4,9.2),(-1.8,6.4),(1.2,4.2),(5.,2.6),(9.6,1.5),(13.2,.4),(15.4,-2.4),(18.,.2),(24.,7.4),(32.,16.6),
              (34.,14.),(26.,4.6),(19.6,-2.8),(17.,-7.),(16.4,-13.),(16.,-25.),(15.6,-41.),(15.4,-62.),(15.4,-92.)])
omtrek = [*oost.punten,*kaap.punten,*west.punten]


def nat(X, D, rand):
    """Which of the points lie within an outline."""
    binnen = np.zeros(X.shape,bool)
    for (x,d),(p,q) in zip(rand,rand[1:]+rand[:1]):
        if d != q:
            binnen ^= ((D < d) != (D < q)) & (X < (p-x)*(D-d)/(q-d)+x)
    return binnen


VAART = []                                # moving boats: bow, course, length, half width and strength of the wake
ZON = 7.4                                 # the evening sun stands this far to the right in the frame, the dawn sun to the left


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
    stap = .24
    xs, ds = np.arange(-40.,33.,stap), np.arange(-82.,40.,stap)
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
    ob = mesh('Spaarne',points,back.reshape(-1,4).tolist(),'Fjord',True)
    u = x*distance/(distance*cos(tilt)**2+d*cos(tilt)+(distance*sin(tilt)+target-peil)*sin(tilt))
    licht = lambda plek: np.exp(-((u-plek)/(.9+.03*np.maximum(0.,-d)))**2)*np.clip((d+60.)/40.,0.,1.)
    for label,waarde in (('Schuim',F),('Avond',licht(ZON)),('Ochtend',licht(-ZON)*np.clip((-d-10.)/12.,0.,1.))):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',waarde.astype(np.float32))


nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .018
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .085
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('24414a'), color('5b8390')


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


zonpad = []                                # the low sun leaves a path on the water, on the other side at dawn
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


def vlakte(p, binnen, buiten, delen, m, z=0.):
    """Ground between two lines with as many points. m may be a function of (x, d)."""
    for a,A,b,B in zip(binnen,buiten,binnen[1:],buiten[1:]):
        for s,t in zip(delen,delen[1:]):
            q = [(p0+(p1-p0)*k,q0+(q1-q0)*k) for (p0,q0),(p1,q1),k in ((a,A,s),(b,B,s),(b,B,t),(a,A,t))]
            x, d = sum(e[0] for e in q)/4, sum(e[1] for e in q)/4
            if sum(e[0]*f[1]-f[0]*e[1] for e,f in zip(q,q[1:]+q[:1])) < 0:
                q = q[::-1]
            p.face([(u,v,grond(v)+z) for u,v in q],m(x,d) if callable(m) else m)


def strook(p, oever, s0, s1, o0, o1, m, z=.012, stap=.9):
    """A strip along the water between two distances from the edge."""
    ss = stappen(s0,s1,stap)
    vlakte(p,[oever.at(s,o0)[:2] for s in ss],[oever.at(s,o1)[:2] for s in ss],(0.,1.),m,z)


def lap(p, x, d, turn, w, l, m, z=.012):
    """A rectangular patch of ground, cut up so that it follows the slope."""
    q, vs = Vak(None,x,d,0.,turn), stappen(-l/2,l/2,1.4)
    vlakte(p,[q.point(-w/2,v)[:2] for v in vs],[q.point(w/2,v)[:2] for v in vs],(0.,.5,1.) if w > 2. else (0.,1.),m,z)


erf, zerk, wand = city_parts(), city_parts(), city_parts()
GEVEL = 3.1                               # from the water to the fronts on the west bank


def in_stad(x, d):
    """Where the streets of the old town lie: behind the fronts on the west bank and behind the Burgwal."""
    return (west.ver(x,d) > GEVEL+4.4) & (d > 9.) | (kaap.ver(x,d) > 2.4) & (d > 11.) & (np.asarray(x) < -13.4)


def bodem():
    """The land from the shores to the streets of the town, cut along the quays."""
    from mathutils.geometry import delaunay_2d_cdt
    punten = [Vector(p) for p in omtrek]
    randen = [(i,(i+1)%len(punten)) for i in range(len(punten))]
    for j,d in enumerate(np.arange(-80.,40.,1.6)):
        punten.extend(Vector((x+.8*(j%2),d)) for x in np.arange(-46.,36.,1.6))
    vs, _, fs, *_ = delaunay_2d_cdt(punten,randen,[],0,1e-4)
    P = np.array([v[:] for v in vs])
    C_ = P[np.array(fs)].mean(1)
    x, d = C_.T
    ver = np.maximum(np.maximum(oost.ver(x,d),kaap.ver(x,d)),west.ver(x,d))
    binnen = in_stad(x-4.*np.sign(x),d-4.)
    goed = ~nat(x,d,omtrek) & (np.abs(x+5.) < 41.) & (np.abs(d+20.) < 60.) & ~binnen & (ver < 40.)
    p = city_parts()
    for f in np.array(fs)[goed]:
        a, b = P[f].mean(0)
        p.face([(float(u),float(v),grond(float(v))) for u,v in P[f]],bedekking(a,b))
    p.draw('Road bed',0,0,0)


def bedekking(x, d):
    """Lawns, or clinkers in streets and yards."""
    if d < -18.:
        return 'Gras' if x > 8. and west.ver(x,d) > 3.2 or x < -12.6 and -49. < d < -34. and oost.ver(x,d) > 3.2 else 'Klinkers'
    if x > 14.5:
        return 'Gras' if west.ver(x,d) > 3.2 and d < 2. else 'Kinderkopjes'
    if d > 24. and x < -12.:
        return 'Gras' if west.ver(x,d) > 2.4 or kaap.ver(x,d) > 0. else 'Kinderkopjes'
    return 'Gras' if kaap.ver(x,d) > 0. and d < 11. else 'Kinderkopjes'


def plein(p, x, d, r, oever, m, z=.007):
    """A yard around a point, r metres wide where the water leaves room."""
    rand = []
    for i in range(72):
        a = 2*pi*i/72
        rand.append(next((x+t*cos(a),d+t*sin(a)) for t in np.arange(r,.2,-.05) if oever.ver(x+t*cos(a),d+t*sin(a)) > .2))
    for k0,k1 in ((0.,.4),(.4,.7),(.7,1.)):
        vlakte(p,[(x+(X-x)*k0,d+(D-d)*k0) for X,D in rand+rand[:1]],[(x+(X-x)*k1,d+(D-d)*k1) for X,D in rand+rand[:1]],(0.,1.),m,z)


for oever in (oost,kaap,west):            # the quay walls and their coping
    ss = stappen(0.,oever.lengte,.8)
    for a,b in zip(ss,ss[1:]):
        (x,d,_), (X,D,_), (p,q,_), (P,Q,_) = oever.at(a), oever.at(b), oever.at(a,-.05), oever.at(b,-.05)
        for face,m in (([(x,d,peil-.45),(X,D,peil-.45),(X,D,-.05),(x,d,-.05)],'Kaaimuur'),([(p,q,-.07),(P,Q,-.07),(P,Q,.035),(p,q,.035)],'Arduin')):
            (wand if m == 'Kaaimuur' else zerk).face([(u,v,grond(v)+w) for u,v,w in face],m)
    strook(zerk,oever,0.,oever.lengte,-.05,.28,'Arduin',.035,.8)


group('10  •  Onderdelen')
zomer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
haar = ('49342a','322a23','c9a279')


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


def raam(f, u, y, z, w, h, lijst='Wit', fijn=1, glas=None, luiken=None):
    """A window in the wall v = y. fijn = 2 adds a sill and sash bars."""
    k = .03
    vlak(f,u-w/2-k,u+w/2+k,z-k,z+h+k,y-.012,lijst)
    vlak(f,u-w/2,u+w/2,z,z+h,y-.021,glas or lot.choice(ruiten))
    if fijn > 1:
        f.block(u,y-.04,z-.045,w+.12,.07,.03,lijst)
        vlak(f,u+.04*w-.012,u+.04*w+.012,z,z+h,y-.028,lijst)
        vlak(f,u-w/2,u+w/2,z+.58*h,z+.58*h+.026,y-.03,lijst)
    if luiken:
        for t in (-1,1):
            c = u+t*(.73*w+.012)
            vlak(f,c-.195*w,c+.195*w,z-.02,z+h+.02,y-.022,luiken)


def spits(w, h, n=4):
    """Outline of a pointed window, w wide and h high."""
    z = h-.866*w
    boog = [(-w/2+w*cos(pi/3*i/n),z+w*sin(pi/3*i/n)) for i in range(n+1)]
    return [(-w/2,0.),(w/2,0.),*boog,*[(-u,v) for u,v in boog[-2::-1]]]


def galm(f, u, y, z, w, h, m='Galmgat', rand=None, stijlen=0):
    """A pointed opening with a stone border and mullions."""
    if rand:
        f.face([(u+a,y-.012,z+b) for a,b in spits(w+.1,h+.08)],rand)
    f.face([(u+a,y-.024,z+b) for a,b in spits(w,h)],m)
    for i in range(stijlen):
        c = u+((i+1)/(stijlen+1)-.47)*w     # not exactly on a quarter, the baker needs the glass
        vlak(f,c-.016,c+.016,z,z+h-.62*w,y-.034,rand or 'Kerksteen licht')


def zadel(q, u, v, w, l, h, rise, dak, muur=None, over=.05, turn=0.):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Vak(q,u,v,h,turn)
    a, b, k = w/2, l/2, 2*rise/w
    for t in (-1,1):
        r.face([(t*(a+over),-t*b,-k*over),(t*(a+over),t*b,-k*over),(0,t*b,rise),(0,-t*b,rise)],dak)
        if muur:
            r.face([(t*a,t*(b-.02),0),(-t*a,t*(b-.02),0),(0,t*(b-.02),rise)],muur)


def schilddak(q, w, l, h, rise, dak, over=.07):
    """A hipped roof with its ridge along the longer side."""
    a, b = w/2+over, l/2+over
    e, f = max(.03,a-.85*b), max(.03,b-.85*a)
    voet = [(-a,-b),(a,-b),(a,b),(-a,b)]
    rings(q,[[(u,v,h-.05) for u,v in voet],[(u,v,h) for u,v in voet],
             [(s*e,t*f,h+rise) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],dak)


def kapel(q, u, v0, t, h, k, w, f, muur, dak):
    """A dormer t metres up a roof of pitch k that starts at v0 and the height h."""
    v, z = v0+t, h+k*t
    back = v+f/k
    vlak(q,u-w/2,u+w/2,z,z+f,v,'Wit')
    raam(q,u,v,z+.16*f,.7*w,.68*f)
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],muur)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],muur)
    q.block(u,(v+back)/2-.03,z+f+.02,w+.1,back-v+.06,.045,dak)


def schouw(q, u, v, z0, z1, w=.17):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,lot.choice(('Baksteen','Baksteen donker','Baksteen licht')))
    q.block(u,v,z1,w*1.3,w*1.6,.045,'Arduin')
    for s in (-1,1):
        q.block(u,v+s*.05,z1+.06,.06,.06,.09,'e07f3f')


def luifel(f, u, y, z, w, uit, kleur, licht='Zeil', val=.2):
    """A striped awning."""
    n = max(2,round(w/.18))
    for i in range(n):
        a, b, m = u-w/2+w*i/n, u-w/2+w*(i+1)/n, kleur if i%2 else licht
        f.face([(a,y-uit,z-val),(b,y-uit,z-val),(b,y-.01,z),(a,y-.01,z)],m)
        f.face([(a,y-uit,z-val-.08),(b,y-uit,z-val-.08),(b,y-uit,z-val),(a,y-uit,z-val)],m)


def pui(f, y, span, h, kleur, uit=.55):
    """The glass front of a cafe under its awning."""
    n = max(2,round(span/.52))
    vlak(f,-span/2+.05,span/2-.05,.05,h,y-.012,'Antraciet')
    for i in range(n):
        a = (i-n/2)*(span-.1)/n
        vlak(f,a+.03,a+(span-.1)/n-.03,.1,h-.05,y-.021,('honey','amber','honey','cool')[lot.randrange(4)])
    f.block(0,y-.03,h+.06,span-.04,.05,.11,'Antraciet')
    luifel(f,0,y-.02,h+.02,span-.1,uit,kleur)


def voordeur(f, u, y, h, w=.26):
    f.block(u,y-.05,.03,w+.14,.14,.06,'Arduin')
    vlak(f,u-w/2-.03,u+w/2+.03,.06,h*1.3+.03,y-.012,'Wit')
    vlak(f,u-w/2,u+w/2,.06,h,y-.021,lot.choice(('2f4a3c','5a2f28','27384e','3c3a38','7a2f2b')))
    vlak(f,u-w/2,u+w/2,h+.03,h*1.3,y-.021,'honey')


def huis(p, x, d, turn, w, l, h, lagen, muur, dak, stijl='trap', rise=None, *, lijst='Wit', fijn=2, cafe=None, kapellen=0, schouwen=1, band=None,
         luiken=None, assen=None, z=None, spek=False):
    """A house of w x l on plan and h to the eaves. Its front looks towards -v. cafe is the colour of an awning, spek adds courses of white stone."""
    q = Vak(p,x,d,grond(d) if z is None else z,turn)
    s, a, b = h/lagen, w/2, l/2
    q.block(0,0,h/2-.3,w,l,h+.6,muur)
    for f,span,uit,k in zijden(q,w,l):
        n = assen if assen and k%2 == 0 else max(1,round(span/(.8*s)))
        t, deur = span/n, lot.randrange(n)
        f.block(0,-uit,.05,span+.03,.05,.1,'Arduin')
        for i in range(1,round(h/.2)) if spek else ():
            f.block(0,-uit,i*.2+.01,span+.012,.012,.034,'Natuursteen')
        for j in range(lagen):
            if band and j:
                f.block(0,-uit,(j-.02)*s,span+.03,.03,.045,band)
            if cafe and j == 0 and k in (0,1,3):
                pui(f,-uit,span,.84*s,cafe,.5 if k == 0 else .35)
                continue
            for i in range(n):
                u = (i+.5)*t-span/2
                if k == j == 0 and i == deur:
                    voordeur(f,u,-uit,.62*s)
                elif k%2 == 0 or lot.random() < .7:
                    raam(f,u,-uit,(j+.24)*s,min(.5*t,.42*s),.56*s,lijst,fijn if k == 0 or fijn > 2 else 1,None,luiken if k == 0 else None)
    k = 0.
    if stijl in ('trap','klok','hals','tuit'):
        rise = rise or .74*w
        gabled_roof(q,stijl,w,l,h,rise,dak,muur,lijst)
        for u,v in ((-.18*w,.12),(.18*w,.12),(0,.5)) if stijl != 'hals' else ((0,.14),(0,.56)):
            raam(q,u,-b,h+v*rise,.24*s,.4*s,lijst,fijn)
        for i in range(round(.7*rise/.2)) if spek else ():
            c = a*(1-i*.2/rise)-.12
            vlak(q,-c,c,h+.12+i*.2,h+.15+i*.2,-b-.008,'Natuursteen')
    elif stijl == 'lijst':                # the ridge along the street
        rise = rise or .4*l
        k = 2*rise/l
        zadel(q,0,0,l,w,h,rise,dak,muur,.07,pi/2)
        for f,span,uit,j in zijden(q,w,l):
            if j%2 and rise > .55:
                raam(f,0,-uit,h+.12*rise,.3*s,.42*s,lijst)
    else:
        rise = rise or .3*min(w,l)
        k = rise/(.85*min(w/2,l/2))
        schilddak(q,w,l,h,rise,dak)
    q.block(0,0,h-.03,w+.07,l+.07,.07,lijst)
    for i in range(schouwen):
        schouw(q,(.3 if i else -.34)*w*lot.uniform(.85,1.1),lot.uniform(.02,.2)*l,h+.1,h+rise*(.75 if stijl in ('trap','klok','hals','tuit') else 1.)+lot.uniform(.1,.3)*s)
    for i in range(kapellen if k else 0):
        kapel(q,((i+.5)/kapellen-.5)*.84*w,-b,.18*b,h,k,min(.62*s,.42,.7*w/kapellen),min(.5*s,.36),muur,'Zink')
    return q


def pot(q, u, v, z, k=1.):
    """A flower pot with a round shrub."""
    lathe(q,u,v,[(z,.05*k),(z+.1*k,.065*k)],'Pannen donker',6)
    lathe(q,u,v,[(z+.08*k,.05*k),(z+.16*k,.1*k),(z+.25*k,.07*k),(z+.3*k,.01)],lot.choice(('Haag','7f9d50','c9566a','5f8f4a')),6)


def mens(q, u, v, z, kleur, h=.4, hoofd=None):
    """Someone on board."""
    for s in (-1,1):
        q.tube((u,v+s*.075*h,z),(u,v+s*.045*h,z+.46*h),.055*h,'293445',n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,kleur,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'d9a27c',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,hoofd or lot.choice(haar),.06*h,n=6)


def boograam(f, u, y, z, w, h, glas=None, lijst='Molenwit', roeden=True):
    """A window or a door under a low arch."""
    def boog(a, z0, z1, k):
        return [(-a,z0),(a,z0)]+[(a*cos(t),z1-k+k*sin(t)) for t in (pi*i/6 for i in range(7))]
    f.face([(u+a,y-.012,z+b) for a,b in boog(w/2+.05,-.05,h+.05,.38*w)],lijst)
    f.face([(u+a,y-.026,z+b) for a,b in boog(w/2,0.,h,.33*w)],glas or lot.choice(ruiten))
    if roeden:
        vlak(f,u+.03*w-.012,u+.03*w+.012,z,z+h-.02,y-.036,lijst)
        for t in (.36,.69):
            vlak(f,u-w/2,u+w/2,z+t*h-.011,z+t*h+.011,y-.04,lijst)
        f.block(u,y-.04,z-.045,w+.14,.08,.035,lijst)


lichten, vlaggen = [], []


group('11  •  De Adriaan')
NAAF, VLUCHT = 8.6, 4.25                  # height of the axle and length of a sail


def wiek(k, hoek, y):
    """One sail in the plane v = y: a white stock, red boards on the side that leads, a lattice and the cloth. The mill turns counterclockwise."""
    c, s, L = cos(hoek), sin(hoek), VLUCHT
    op = lambda t,u,v=0.: (t*c-u*s,y+v,NAAF+t*s+u*c)

    def plaat(q, m):
        k.face(q,m)
        k.face([(a,b+.014,e) for a,b,e in q[::-1]],m)
    k.tube(op(0.,0.),op(L,0.),.092,'Molenwit',.052,n=4)
    for i in range(4):                                                     # the leading boards in four pieces
        a, b = L*(.15+.21*i), L*(.15+.21*(i+1)-.006)
        plaat([op(a,.045,-.035),op(b,.045,-.035),op(b,.21-.01*i,-.085),op(a,.22-.01*i,-.085)],'Molenrood')
    for j in range(16):
        t = L*(.14+.85*j/15)
        k.tube(op(t,.0),op(t,-.66),.016,'Molenwit',n=3)
    for u in (-.23,-.45,-.66):
        k.tube(op(.14*L,u),op(.99*L,u),.017 if u < -.6 else .012,'Molenwit',n=3)
    n = 7                                                                  # the cloth is set for two thirds of the length
    for i in range(n):
        for j in range(3):
            a, b = L*(.17+.62*i/n), L*(.17+.62*(i+1)/n)
            u, v = -.05-.58*j/3, -.05-.58*(j+1)/3
            bol = lambda t,w: -.036-.05*sin(pi*(-w-.05)/.58)*sin(pi*min(1.,max(0.,(t/L-.17)/.62)))**.5
            plaat([op(a,v,bol(a,v)),op(b,v,bol(b,v)),op(b,u,bol(b,u)),op(a,u,bol(a,u))],'Doek' if i%2 else 'Doek licht')


def adriaan(p, x, d):
    """The smock mill of 1779 on its round tower of brick, rebuilt in 2002. About 1:2.75, the gallery 12 m above the quay."""
    b = Vak(p,x,d,grond(d),0.,MS)
    straal = lambda z: 2.06-.0545*(z+1.2)
    lathe(b,0,0,[(-1.3,2.066),(4.3,straal(4.3))],'Molensteen',44)
    lathe(b,0,0,[(-.06,2.05),(.0,2.07),(.2,2.055),(.24,2.0)],'Hardsteen',44)
    lathe(b,0,0,[(4.06,1.77),(4.1,1.85),(4.3,1.87)],'Baksteen donker',44)
    for z,h,w,hoeken in ((.62,.62,.36,(-1.32,-.72,-.1,1.24)),(1.92,.62,.36,(-1.32,-.72,-.1,.52,1.14)),(3.1,.54,.32,(-1.32,-.72,-.1,.52,1.14))):
        for a in hoeken:
            f = Vak(b,0,0,0,a)
            boograam(f,0,-straal(z)-.004,z,w,h,'Molenraam' if lot.random() < .55 else None)
    f = Vak(b,0,0,0,.52)                                                   # the door to the quay
    boograam(f,0,-straal(0.)-.006,.03,.56,1.12,'Molengroen',roeden=False)
    vlak(f,-.012,.012,.03,1.08,-straal(0.)-.042,'Molenwit')
    f.block(0,-straal(0.)-.16,.02,.8,.3,.06,'Hardsteen')
    # The gallery on its struts.
    n, R = 32, 2.92
    lathe(b,0,0,[(4.3,1.5),(4.3,R-.02),(4.4,R-.02),(4.4,1.5)],'Vlonder',n)
    lathe(b,0,0,[(4.25,R),(4.42,R)],'Molenwit',n,caps=False)
    for k in range(n):
        a, A = 2*pi*k/n, 2*pi*(k+1)/n
        e, E = (cos(a),sin(a)), (cos(A),sin(A))
        if k%2 == 0:
            b.tube((straal(3.05)*e[0],straal(3.05)*e[1],3.05),(2.74*e[0],2.74*e[1],4.27),.05,'Molenwit',n=4)
        b.vertical((R-.05)*e[0],(R-.05)*e[1],4.4,4.9,.02,'Molenwit',n=4)
        for z,r in ((4.56,.011),(4.72,.011),(4.89,.02)):
            b.tube(((R-.05)*e[0],(R-.05)*e[1],z),((R-.05)*E[0],(R-.05)*E[1],z),r,'Molenwit',n=3)
    # The smock with eight sides, slightly hollow.
    rok = ((4.38,1.62),(5.4,1.4),(6.6,1.2),(7.86,1.04))
    lathe(b,0,0,rok,'Molenrok',8,pi/8)
    for k in range(8):
        a = pi/8+k*pi/4
        for (z,r),(Z,S) in zip(rok,rok[1:]):
            b.tube((r*cos(a),r*sin(a),z),(S*cos(a),S*sin(a),Z),.034,'Rok licht',n=4)
    for k,z,w,h in ((-1,5.05,.3,.42),(0,5.05,.3,.42),(1,4.4,.42,.78),(-1,6.5,.26,.36),(0,6.5,.26,.36),(1,6.5,.26,.36),(2,5.05,.3,.42),(-2,5.05,.3,.42)):
        r = next(r+(S-r)*(z-a)/(A-a) for (a,r),(A,S) in zip(rok,rok[1:]) if a <= z < A)*cos(pi/8)
        f = Vak(b,0,0,0,k*pi/4)
        if h > .6:
            vlak(f,-w/2-.05,w/2+.05,z,z+h+.05,-r-.012,'Molenwit')
            vlak(f,-w/2,w/2,z,z+h,-r-.026,'Molengroen')
        else:
            raam(f,0,-r-.006,z,w,h,'Molenwit',2,'Molenraam')
    # The cap looks to the right of the viewer.
    k = Vak(b,0,0,0,MT)
    lathe(k,0,0,[(7.84,1.12),(7.98,1.14)],'Molenwit',24)
    romp_ = ((-1.16,.76,1.2),(-.9,.92,1.36),(-.35,1.04,1.45),(.25,1.02,1.38),(.8,.86,1.14),(1.2,.62,.84),(1.4,.4,.58))
    rings(k,[[(w*cos(t),v,7.96+h*sin(t)**.8) for t in (pi*i/12 for i in range(13))] for v,w,h in romp_],'Molenrok')
    k.block(0,-.02,7.99,2.06,2.2,.07,'Molenwit')
    for grow,y,m in ((.06,-1.24,'Molenwit'),(-.03,-1.27,'Molengroen')):    # the painted front board and its beard
        boog = [((.8+grow)*cos(t),7.98+(1.22+grow)*sin(t)**.8) for t in (pi*i/12 for i in range(13))]
        polygon(k,[(-.8-grow,7.9),(.8+grow,7.9),*boog],y,.1,m)
    polygon(k,[(-.66,8.),(-.6,7.72),(-.3,7.6),(0,7.68),(.3,7.6),(.6,7.72),(.66,8.)],-1.3,.05,'Molenwit')
    polygon(k,[(-.56,7.96),(-.5,7.77),(-.28,7.67),(0,7.75),(.28,7.67),(.5,7.77),(.56,7.96)],-1.32,.05,'Molenrood')
    k.tube((0,-1.05,NAAF),(0,-1.92,NAAF),.16,'Molenrok',.14,n=10)
    k.block(0,-1.74,NAAF,.32,.34,.32,'Molenrood')
    k.tube((0,-1.9,NAAF),(0,-1.98,NAAF),.1,'Goud',n=10)
    for i in range(4):
        wiek(k,pi/4+i*pi/2,-1.7-.09*(i%2))
    # Tail pole and braces, down to the gallery behind the mill.
    k.tube((0,1.2,8.3),(0,2.56,4.62),.062,'Molenwit',n=4)
    for s in (-1,1):
        k.tube((s*1.3,.32,8.05),(s*.1,2.5,4.86),.042,'Molenwit',n=4)
        k.tube((s*.5,1.05,8.2),(s*.06,2.3,5.4),.036,'Molenwit',n=4)
    k.tube((-1.42,.32,8.04),(1.42,.32,8.04),.05,'Molenwit',n=4)
    k.tube((-.26,2.62,4.74),(.26,2.62,4.74),.05,'Molengroen',n=8)
    return b


p = city_parts()
adriaan(p,MX,MD)
p.draw('De Adriaan',0,0,0)
p = city_parts()                          # the low house at its foot, a wooden jetty and a flag
huis(p,MX-2.9,MD+.3,0.,2.3,2.6,.98,1,'Baksteen licht','Pannen','schild',.72,lijst='Molenwit',luiken='Molengroen',schouwen=1,assen=3)
x, d, a = kaap.at(kaap.bij(x=-5.6),-.42)
q = Vak(p,x,d,grond(d)-.3,a)
q.block(0,0,0,3.6,.8,.07,'Vlonder')
for u in (-1.7,-.6,.5,1.7):
    q.vertical(u,-.34,-1.,.26,.05,'Eik',n=6)
for u0,u1 in ((-1.7,-.6),(.5,1.7)):
    q.tube((u0,-.34,.2),(u1,-.34,.2),.018,'Eik',n=4)
x, d = MX-3.6, MD-2.9
p.vertical(x,d,grond(d),2.5,.035,'Molenwit',.02,n=6)
vlaggen.append((x,d,2.46,.95,('b3282d','f4f1ea','24458c')))
p.draw('De Adriaan • erf',0,0,0)


group('12  •  Gravestenenbrug')
def ophaalbrug(p, a, b, w=1.3, hoog=2.5):
    """A white wooden drawbridge with two leaves between the quays, closed. In front of each leaf stands a portal with its balance."""
    (x,d), (X,D) = a, b
    L, turn = hypot(X-x,D-d), atan2(D-d,X-x)
    q = Vak(p,(x+X)/2,(d+D)/2,grond((d+D)/2),turn)
    hier, dek = L/2-1.15, lambda u: .16+.2*(1-min(1.,abs(u)/(L/2+.5))**2)
    us = stappen(-L/2-.5,L/2+.5,.42)
    for u,U in zip(us,us[1:]):
        for v0,v1,m in ((-w/2,-w/2+.1,'Brugwit'),(-w/2+.1,w/2-.1,'Vlonder'),(w/2-.1,w/2,'Brugwit')):
            q.face([(u,v0,dek(u)),(U,v0,dek(U)),(U,v1,dek(U)),(u,v1,dek(u))],m)
        for s in (-1,1):                                                   # edge beam and rail
            q.face([(u,s*w/2,dek(u)-.22),(U,s*w/2,dek(U)-.22),(U,s*w/2,dek(U)),(u,s*w/2,dek(u))][::-s],'Brugwit')
            for z,r in ((.22,.012),(.44,.02)):
                q.tube((u,s*(w/2-.05),dek(u)+z),(U,s*(w/2-.05),dek(U)+z),r,'Brugwit',n=3)
            q.vertical(u,s*(w/2-.05),dek(u),dek(u)+.44,.02,'Brugwit',n=4)
    for s in (-1,1):
        q.block(s*hier,0,(peil-.5)/2,.5,w+.5,.3-peil+.2,'Kaaimuur')
        q.block(s*hier,0,-.02,.6,w+.6,.08,'Arduin')
        for t in (-1,1):
            q.block(s*hier,t*(w/2+.12),hoog/2,.13,.13,hoog,'Brugwit')
            q.tube((s*(hier+.62),t*(w/2+.12),.1),(s*hier,t*(w/2+.12),1.2),.04,'Brugwit',n=4)
            q.tube((s*hier,t*(w/2+.1),hoog-.5),(s*hier,t*(w/2-.34),hoog-.06),.035,'Brugwit',n=4)
            q.tube((s*(hier-hier+.12),t*(w/2+.02),hoog+.26),(s*(hier+1.35),t*(w/2+.02),hoog+.04),.06,'Brugwit',n=4)       # the balance beam
            q.tube((s*.16,t*(w/2+.02),hoog+.24),(s*.16,t*(w/2-.02),dek(.16)),.013,'Gietijzer',n=3)
        q.block(s*hier,0,hoog+.02,.16,w+.5,.16,'Brugwit')
        q.block(s*(hier+1.22),0,hoog+.07,.34,w+.02,.22,'Brugwit')
        q.tube((s*.14,-w/2,hoog+.26),(s*.14,w/2,hoog+.26),.035,'Brugwit',n=4)
    return q


sk = kaap.bij(x=-11.2,vanaf=kaap.bij(d=1.))
bx, bd_, ba = kaap.at(sk,.1)
breed = next(l for l in np.arange(3.,12.,.05) if west.ver(bx+l*sin(ba),bd_-l*cos(ba)) > .2)
p = city_parts()
brug = ophaalbrug(p,(bx,bd_),(bx+breed*sin(ba),bd_-breed*cos(ba)))
p.draw('Gravestenenbrug',0,0,0)


def lantaarn(p, x, d, h=1.1, watt=0., z=None):
    """A lamp post with a lantern on top."""
    z = grond(d) if z is None else z
    p.vertical(x,d,z,z+.14,.045,'Gietijzer',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.019,'Gietijzer',n=5)
    lathe(p,x,d,[(z+h,.032),(z+h+.12,.058)],'opal',4,pi/4)
    lathe(p,x,d,[(z+h+.12,.074),(z+h+.18,.012)],'Gietijzer',4,pi/4)
    if watt:
        lichten.append(((x,d,z+h-.08),watt))



group('13  •  Koudenhorn')
muren = ('Baksteen','Baksteen donker','Baksteen licht','Creme','Baksteen bruin','Wit','Baksteen geel','Baksteen')
daken = ('Pannen','Pannen donker','Pannen zwart','Pannen','Leien','Pannen oud')
doek = ('c8392c','2f6f8f','3f8f6a','d9a441','8f2f28','35506b')


def rij(p, plek, breedtes, seed, l=(3.1,3.7), h=(1.75,2.2), lagen=None, stijlen=('trap','klok','hals','tuit','lijst'), fijn=2, cafe=0., eerste=None):
    """Houses side by side. plek(s, back) gives the place and the turn of a house s metres along the row."""
    r, s, vorige = Random(seed), 0., (None,None,None)
    for i,w in enumerate(breedtes):
        e, k = r.uniform(*l), r.uniform(*h)
        x, d, t = plek(s+w/2,e/2+r.uniform(-.05,.08))
        s += w
        kleur = r.choice([m for m in muren if m != vorige[0]]), r.choice([m for m in daken if m != vorige[1]]), r.choice([m for m in stijlen if m != vorige[2]])
        if eerste and i < len(eerste):
            kleur = eerste[i]
        vorige = kleur
        huis(p,x,d,t,w,e,k,lagen or max(2,round(k/.64)),kleur[0],kleur[1],kleur[2],lijst='Natuursteen' if kleur[0] in ('Wit','Creme') else r.choice(('Wit','Creme')),
             fijn=fijn,kapellen=r.choice((1,2)) if kleur[2] == 'lijst' else 0,schouwen=r.choice((1,1,2)),cafe=r.choice(doek) if r.random() < cafe else None,
             band=r.choice((None,None,'Creme')),luiken=r.choice((None,None,None,'2f5a45','8f2f28')) if kleur[0] in ('Wit','Creme','Baksteen geel') else None)
    return s


def lijn(oever, s0, s1, o):
    """The line of the fronts, o metres behind the water."""
    return Oever([oever.at(s,o)[:2] for s in stappen(s0,s1,.6)],0)


W0, W1 = west.bij(x=-8.2), west.bij(x=12.9)
gevels = lijn(west,W0,W1,GEVEL)
p, s0 = city_parts(), .6
for w,l,h,lagen,muur_,dak,stijl,rise,look in (
        (1.75,3.1,1.5,2,'Baksteen donker','Pannen','klok',.95,dict(lijst='Creme')),
        (1.95,3.2,1.62,3,'Baksteen','Pannen','trap',1.15,dict(lijst='Natuursteen',spek=True)),
        (1.6,3.,1.45,2,'Wit','Pannen zwart','hals',1.05,dict(lijst='Natuursteen',luiken='2f5a45')),
        (2.1,2.8,1.3,2,'Baksteen licht','Pannen oud','lijst',.9,dict(kapellen=2,schouwen=2)),
        (1.8,3.,1.42,2,'Baksteen','Leien','klok',1.,dict(band='Creme')),
        (1.65,3.1,1.6,3,'Creme','Pannen','tuit',.95,dict(lijst='Natuursteen',luiken='2f5a45')),
        (2.05,3.2,1.5,2,'Baksteen donker','Pannen','trap',1.2,dict(lijst='Natuursteen',spek=True)),
        (1.7,3.,1.4,2,'Baksteen licht','Pannen zwart','hals',1.05,dict())):
    x, d, t = gevels.at(s0+w/2,l/2)
    huis(p,x,d,t,w,l,h,lagen,muur_,dak,stijl,rise,**look)
    s0 += w+.01
p.draw('Koudenhorn • gevels',0,0,0)


def teylers_hofje(p, x, d, turn):
    """The almshouses that Teyler left to the town: a white front of 1787 with four columns under a pediment."""
    q, w, l, h = Vak(p,x,d,grond(d),turn), 4.2, 2.6, 1.55
    q.block(0,l/2,h/2-.3,w,l,h+.6,'Creme')
    q.block(0,l/2,h+.02,w+.14,l+.14,.1,'Wit')
    q.block(0,l/2,h+.2,w-.1,l-.1,.3,'Creme')
    q.block(0,l/2,h+.36,w+.02,l+.02,.06,'Wit')
    schilddak(Vak(q,0,l/2+.1),w-.5,l-.7,h+.34,.5,'Leien')
    q.block(0,0,.05,w+.04,.06,.1,'Arduin')
    for s in (-1,1):
        for i in range(2):
            u = s*(.98+.62*i)
            raam(q,u,0.,.36,.3,.74,'Wit',2,None)
            q.block(u,-.03,1.24,.42,.06,.05,'Wit')
        q.block(s*2.06,-.02,h/2,.12,.06,h,'Wit')
    boograam(q,0,-.02,.06,.5,1.12,'2f4a3c','Wit',roeden=False)
    for u in (-.62,-.3,.3,.62):
        q.vertical(u,-.34,.08,1.34,.066,'Wit',.055,n=10)
        q.block(u,-.34,.05,.18,.18,.1,'Wit')
        q.block(u,-.34,1.37,.17,.17,.07,'Wit')
    q.block(0,-.2,.02,1.6,.52,.05,'Arduin')
    q.block(0,-.19,1.47,1.6,.5,.14,'Wit')
    polygon(q,[(-.84,1.54),(.84,1.54),(0,1.98)],-.44,.5,'Wit')
    polygon(q,[(-.58,1.6),(.58,1.6),(0,1.9)],-.452,.02,'Creme')
    return q


x, d, t = gevels.at(s0+2.3,0.)
p = city_parts()
teylers_hofje(p,x,d,t)
huis(p,*(lambda x,d,t: (x,d,t))(*gevels.at(s0+5.4,1.5)),1.75,3.,1.62,2,'Baksteen geel','Pannen donker','trap',1.05,luiken='8f2f28')
p.draw('Teylers Hofje',0,0,0)
HOEK = west.bij(x=15.6)                   # the corner where the Nieuwe Gracht turns off
NG0, NG1 = west.bij(x=19.2,vanaf=HOEK), west.bij(x=31.,vanaf=HOEK)
gracht = lijn(west,NG0,NG1,2.)
p = city_parts()
rij(p,lambda s,terug: gracht.at(s+.2,terug),(2.,1.8,2.1,1.9,2.2,2.),63,h=(1.4,1.9),fijn=1)
p.draw('Nieuwe Gracht • gevels',0,0,0)


group('14  •  Kerken en poorten')
def beuk(q, v0, v1, w, h, rise, n, m='Kerksteen', licht='Kerksteen licht', dak='Leien', kanten=(-1,), z=.3, hoog=.62, steun=True):
    """A vessel of a church along v: walls, saddle roof, pointed windows and buttresses on the sides that show."""
    l = v1-v0
    f0 = Vak(q,0,(v0+v1)/2)
    f0.block(0,0,h/2-.2,w,l,h+.4,m)
    zadel(f0,0,0,w,l,h,rise,dak,m,.05)
    f0.block(0,0,h-.03,w+.08,l-.02,.06,licht)
    for s in kanten:
        f = Vak(f0,0,0,0,s*pi/2)
        for i in range(n):
            galm(f,((i+.5)/n-.5)*l,-w/2,z*h,.46*l/n,hoog*h,'Kerkraam',licht,1)
        for i in range(n+1) if steun else ():
            u = (i/n-.5)*l*.98
            f.block(u,-w/2-.05,.44*h,.1,.14,.88*h,licht)
            lathe(f,u,-w/2-.05,[(.88*h,.08),(h,.08),(1.24*h,.005)],licht,4,pi/4)


def achtkant(b, z0, z1, r, m, post=.05, kern=.15, kernkleur='Galmgat'):
    """An open octagon: eight posts with pointed arches between them."""
    h = z1-z0
    for k in range(8):
        a, f = k*pi/4+pi/8, Vak(b,0,0,0,k*pi/4)
        b.vertical(r*cos(a),r*sin(a),z0,z1,post,m,n=5)
        y, w = -r*cos(pi/8), r*sin(pi/8)
        for s in (-1,1):
            f.face([(s*w,y,z1-.36*h),(s*w,y,z1),(0,y,z1),(s*.03*w,y,z1-.05*h),(s*.55*w,y,z1-.17*h)][::s],m)
    lathe(b,0,0,[(z1,r+.02),(z1+.03,r+.075),(z1+.09,r+.075)],m,8,pi/8)
    lathe(b,0,0,[(z0-.02,kern*r),(z1,kern*r)],kernkleur,8,pi/8)


def pinakels(b, r, z, h, m, n=8, rot=pi/8, dik=.045):
    for k in range(n):
        a = rot+2*pi*k/n
        lathe(b,r*cos(a),r*sin(a),[(z,dik),(z+.4*h,dik),(z+h,.004)],m,4)


def bavo():
    """The Grote Kerk, about 1:10. The origin lies under the tower, v runs to the choir. Its north side (-u) shows."""
    b, m, licht = city_parts(), 'Kerksteen', 'Kerksteen licht'
    beuk(b,-5.3,4.4,1.36,2.75,1.12,15,kanten=(-1,1),z=.735,hoog=.23,steun=False)
    for s in (-1,1):                                                       # the aisles with lean-to roofs
        for v0,v1,n in ((-5.1,-.66,5),(.66,4.4,4)):
            l, v = v1-v0, (v0+v1)/2
            b.block(s*1.03,v,.55,.72,l,1.5,m)
            b.face([(s*1.45,v0,1.26),(s*1.45,v1,1.26),(s*.67,v1,1.96),(s*.67,v0,1.96)][::s],'Leien')
            for e in (v0+.01,v1-.01):
                b.face([(s*1.38,e,1.3),(s*.67,e,1.3),(s*.67,e,1.94)],m)
            f = Vak(b,0,v,0,s*pi/2)
            for i in range(n):
                galm(f,((i+.5)/n-.5)*l,-1.39,.26,.46*l/n,.88,'Kerkraam',licht,1)
            for i in range(n+1):
                u = (i/n-.5)*l*.97
                f.block(u,-1.45,.62,.12,.16,1.24,licht)
                lathe(f,u,-1.45,[(1.24,.085),(1.44,.085),(1.86,.005)],licht,4,pi/4)
                f.tube((u,-1.42,1.4),(u,-.7,2.2),.034,licht,n=4)
    for s in (-1,1):                                                       # the transept
        q = Vak(b,0,0,0,s*pi/2)
        beuk(q,-2.75,0.,1.36,2.75,1.12,2,kanten=(-1,1),z=.3,hoog=.6,steun=False)
        galm(q,0,-2.75,.75,.86,1.95,'Kerkraam',licht,3)
        galm(q,0,-2.77,.03,.4,.6,'Eik',licht)
        for t in (-1,1):
            lathe(q,t*.68,-2.75,[(0,.15),(3.05,.13),(3.1,.17),(3.2,.17),(3.9,.01)],licht,8)
        q.tube((0,-2.76,3.86),(0,-2.76,4.16),.025,'Goud',.01,n=4)
    lathe(b,0,4.4,[(-.2,1.39),(1.27,1.39),(1.3,1.45),(1.95,.7)],m,12)       # ambulatory and choir
    lathe(b,0,4.4,[(1.28,1.47),(1.97,.68)],'Leien',12)
    lathe(b,0,4.4,[(0,.68),(2.75,.68),(2.78,.74),(3.86,.02)],m,12)
    lathe(b,0,4.4,[(2.76,.76),(3.9,.02)],'Leien',12)
    for k in range(-3,4):
        f = Vak(b,0,4.4,0,pi+k*pi/6)
        galm(f,0,-1.39*cos(pi/12),.26,.4,.88,'Kerkraam',licht,1)
        galm(f,0,-.68*cos(pi/12),2.03,.2,.6,'Kerkraam',licht)
        g = Vak(b,0,4.4,0,pi+(k+.5)*pi/6)
        g.block(0,-1.45,.62,.12,.16,1.24,licht)
        lathe(g,0,-1.45,[(1.24,.085),(1.44,.085),(1.86,.005)],licht,4,pi/4)
    q = Vak(b,0,-5.3)                                                      # the west front with two stair turrets
    galm(q,0,0.,.7,.8,1.9,'Kerkraam',licht,3)
    for t in (-1,1):
        lathe(q,t*.7,0,[(0,.17),(3.3,.15),(3.35,.19),(3.45,.19),(4.2,.01)],licht,8)
    # The slim tower over the crossing: wood under lead, two open lanterns and a bulb.
    b.block(0,0,3.7,.92,.92,1.4,'Lood')
    for k in range(4):
        f = Vak(b,0,0,0,k*pi/2)
        for u in (-.2,.2):
            galm(f,u,-.46,3.86,.22,.44,'Galmgat','Lood')
    b.block(0,0,4.43,1.06,1.06,.07,'Lood')
    for s in (-1,1):
        for t in (-1,1):
            lathe(b,s*.46,t*.46,[(4.46,.06),(4.7,.06),(5.12,.004)],'Lood',4,pi/4)
            b.tube((s*.44,t*.44,4.72),(s*.28,t*.28,5.2),.022,'Lood',n=3)
    achtkant(b,4.45,5.6,.36,'Lood',.052)
    pinakels(b,.44,5.66,.4,'Lood')
    achtkant(b,5.66,6.45,.25,'Lood',.042)
    lathe(b,0,0,[(6.52,.2),(6.6,.3),(6.74,.34),(6.9,.27),(7.02,.13),(7.08,.1),(7.26,.1),(7.3,.15),(7.42,.05),(7.9,.014)],'Lood',10)
    lathe(b,0,0,[(7.6,.01),(7.65,.06),(7.7,.01)],'Goud',8)
    b.vertical(0,0,7.88,8.12,.014,'Goud',n=4)
    b.block(.07,0,8.04,.18,.02,.09,'Goud')
    return b


def bakenes():
    """The Bakenesserkerk: a square tower of brick under a white lantern of stone, open to all sides. The choir lies towards v."""
    b, wit_ = city_parts(), 'Bakenes'
    b.block(0,0,1.75,1.08,1.08,3.9,'Baksteen')
    for s in (-1,1):
        for t in (-1,1):
            b.block(s*.5,t*.5,1.75,.2,.2,3.9,'Baksteen donker')
    for z in (1.15,2.35):
        b.block(0,0,z,1.24,1.24,.06,wit_)
    for k in range(4):
        f = Vak(b,0,0,0,k*pi/2)
        for u in (-.2,.2):
            galm(f,u,-.54,.35,.24,.68,'Baksteen donker',wit_)
            galm(f,u,-.54,1.3,.24,.9,'Baksteen donker',wit_)
            galm(f,u,-.54,2.5,.24,.62,'Galmgat',wit_)
        f.tube((0,-.55,3.38),(0,-.575,3.38),.21,'Goud',n=14)
        f.tube((0,-.57,3.38),(0,-.585,3.38),.175,'27384e',n=14)
        f.block(0,-.592,3.44,.022,.01,.13,'Goud')
        f.block(.04,-.592,3.38,.1,.01,.022,'Goud')
    b.block(0,0,3.7,1.3,1.3,.08,wit_)                                      # a balustrade round the foot of the lantern
    for k in range(4):
        f = Vak(b,0,0,0,k*pi/2)
        f.block(0,-.6,3.94,1.24,.05,.05,wit_)
        for i in range(7):
            f.block((i/6-.5)*1.1,-.6,3.84,.05,.045,.22,wit_)
        lathe(f,.6,-.6,[(3.74,.085),(4.06,.085),(4.5,.005)],wit_,4,pi/4)
    achtkant(b,3.74,5.05,.42,wit_,.062)
    pinakels(b,.51,5.12,.42,wit_,dik=.05)
    achtkant(b,5.12,5.95,.29,wit_,.05)
    q = [(6.02,.27),(6.16,.35),(6.32,.37),(6.5,.28),(6.66,.12),(6.76,.07)]  # the open crown
    for k in range(8):
        a = k*pi/4+pi/8
        for (z,r),(Z,R) in zip(q,q[1:]):
            b.tube((r*cos(a),r*sin(a),z),(R*cos(a),R*sin(a),Z),.03,wit_,n=4)
    lathe(b,0,0,[(6.02,.1),(6.7,.08),(6.78,.13),(6.86,.05),(7.3,.012)],'Lood',8)
    lathe(b,0,0,[(6.96,.01),(7.01,.055),(7.06,.01)],'Goud',8)
    beuk(b,.5,4.1,1.5,1.3,1.05,5,'Baksteen',wit_,'Leien',(-1,1),.2,.72)
    for s in (-1,1):                                                       # a low aisle on both sides
        q = Vak(b,s*1.15,0)
        beuk(q,.7,3.5,.8,.8,.62,4,'Baksteen licht',wit_,'Pannen donker',(-1,1),.2,.62,False)
    lathe(b,0,4.1,[(0,.72),(1.28,.72),(1.32,.79),(2.34,.02)],'Baksteen',8,pi/8)
    lathe(b,0,4.1,[(1.3,.81),(2.38,.02)],'Leien',8,pi/8)
    for k in (-1,0,1):
        galm(Vak(b,0,4.1,0,pi+k*pi/4),0,-.72*cos(pi/8),.3,.3,.86,'Kerkraam',wit_,1)
    return b


def stadhuis():
    """The town hall: a hall with stepped gables and the thin tower of brick behind it."""
    b = city_parts()
    huis(b,.9,0,0,2.8,1.7,1.35,2,'Baksteen licht','Leien','lijst',1.,lijst='Natuursteen',z=0.,fijn=1,spek=True)
    huis(b,-.3,-.7,0,1.05,1.2,1.55,2,'Baksteen','Leien','trap',.95,lijst='Natuursteen',z=0.,fijn=1,spek=True)
    b.block(.1,.9,1.6,.58,.58,3.2,'Baksteen')
    for z in (1.9,2.5,3.18):
        b.block(.1,.9,z,.66,.66,.06,'Natuursteen')
    q = Vak(b,.1,.9)
    for k in range(4):
        f = Vak(q,0,0,0,k*pi/2)
        galm(f,0,-.29,1.98,.24,.44,'Galmgat','Natuursteen')
        f.tube((0,-.295,2.84),(0,-.32,2.84),.2,'Goud',n=12)
        f.tube((0,-.31,2.84),(0,-.33,2.84),.16,'27384e',n=12)
        lathe(f,.29,-.29,[(3.2,.05),(3.36,.05),(3.6,.004)],'Natuursteen',4,pi/4)
    achtkant(q,3.2,3.86,.21,'Wit',.036)
    lathe(q,0,0,[(3.94,.17),(4.02,.24),(4.12,.23),(4.26,.1),(4.34,.06),(4.8,.01)],'Lood',8,pi/8)
    lathe(q,0,0,[(4.5,.008),(4.54,.045),(4.58,.008)],'Goud',8)
    return b


def kathedraal():
    """The cathedral of St Bavo on the Leidsevaart: a green dome over the crossing, small domes round the choir and two towers in the west."""
    b, m = city_parts(), 'Kathedraalsteen'
    beuk(b,-3.2,1.2,1.25,1.7,.6,8,m,'Natuursteen','Koper',(-1,1),.6,.32,False)
    for s in (-1,1):
        b.block(s*.95,-1.7,.45,.7,2.9,.9,m)
        b.face([(s*1.33,-3.1,.88),(s*1.33,-.3,.88),(s*.62,-.3,1.16),(s*.62,-3.1,1.16)][::s],'Koper')
        beuk(Vak(b,0,0,0,s*pi/2),-1.7,0.,1.25,1.7,.6,2,m,'Natuursteen','Koper',(-1,1),.35,.5,False)
        galm(Vak(b,0,0,0,s*pi/2),0,-1.7,.5,.62,1.2,'Kerkraam','Natuursteen',2)
        q = Vak(b,s*.82,-3.5)                                              # the west towers
        q.block(0,0,1.5,.6,.6,3.,m)
        for z in (1.1,2.1,2.98):
            q.block(0,0,z,.68,.68,.06,'Natuursteen')
        for k in range(4):
            galm(Vak(q,0,0,0,k*pi/2),0,-.3,2.24,.3,.6,'Galmgat','Natuursteen',1)
        lathe(q,0,0,[(3.,.28),(3.4,.28)],m,8,pi/8)
        lathe(q,0,0,[(3.38,.33),(3.5,.32),(3.66,.24),(3.8,.1),(3.86,.05),(4.3,.01)],'Koper',8,pi/8)
    for k in range(-3,4):                                                  # a wreath of chapels
        a = pi/2+k*.52
        x, y = 1.12*cos(a), 1.5+1.12*sin(a)
        lathe(b,x,y,[(0,.27),(.95,.27)],m,8)
        lathe(b,x,y,[(.93,.31),(1.08,.27),(1.2,.15),(1.26,.03)],'Koper',8)
    lathe(b,0,1.5,[(0,.82),(1.6,.82)],m,12)
    lathe(b,0,1.5,[(1.58,.87),(1.8,.8),(2.,.55),(2.12,.2),(2.16,.03)],'Koper',12)
    lathe(b,0,0,[(1.6,.9),(2.62,.9),(2.64,.97),(2.74,.97)],m,16)
    for k in range(16):
        galm(Vak(b,0,0,0,k*pi/8+pi/16),0,-.9,1.98,.17,.5,'Kerkraam','Natuursteen')
    for s in (-1,1):
        for t in (-1,1):
            lathe(b,s*.86,t*.86,[(1.5,.2),(2.5,.2)],m,8)
            lathe(b,s*.86,t*.86,[(2.48,.24),(2.62,.2),(2.74,.09),(2.98,.01)],'Koper',8)
    lathe(b,0,0,[(2.72,.93),*[(2.74+.98*sin(t),.92*cos(t)) for t in (.2,.45,.7,.95,1.2)],(3.7,.2)],'Koper',16)
    achtkant(b,3.68,4.02,.17,'Natuursteen',.03,.5)
    lathe(b,0,0,[(4.08,.2),(4.2,.13),(4.3,.04),(4.66,.01)],'Koper',8,pi/8)
    return b


def nieuwe_kerk():
    """The square church by Van Campen behind the tower of Lieven de Key."""
    b = city_parts()
    b.block(0,1.5,.65,2.3,2.3,1.5,'Baksteen')
    schilddak(Vak(b,0,1.5),2.3,2.3,1.4,.75,'Leien')
    for k in range(4):
        for u in (-.7,0.,.7):
            galm(Vak(b,0,1.5,0,k*pi/2),u,-1.15,.35,.34,.86,'Kerkraam','Natuursteen',1)
    b.block(0,0,1.1,.8,.8,2.3,'Baksteen')
    for z in (.8,1.55,2.24):
        b.block(0,0,z,.88,.88,.06,'Natuursteen')
    for k in range(4):
        f = Vak(b,0,0,0,k*pi/2)
        galm(f,0,-.4,1.62,.34,.5,'Galmgat','Natuursteen',1)
        galm(f,0,-.4,.9,.3,.5,'Baksteen donker','Natuursteen')
        lathe(f,.38,-.38,[(2.26,.075),(2.4,.075),(2.9,.01)],'Natuursteen',4,pi/4)
    achtkant(b,2.26,2.95,.3,'Natuursteen',.045,.4)
    pinakels(b,.33,3.03,.3,'Natuursteen')
    lathe(b,0,0,[(3.03,.24),(3.2,.2),(3.3,.12),(4.2,.012)],'Lood',8,pi/8)
    return b


def koepel():
    """The round prison of 1901 under its ribbed dome, with the wall and the gatehouse in front."""
    b = city_parts()
    lathe(b,0,0,[(-.2,2.65),(1.42,2.65),(1.46,2.76),(1.6,2.76)],'Baksteen',44)
    lathe(b,0,0,[(.02,2.7),(.14,2.68)],'Hardsteen',44)
    for z in (.5,.96):
        lathe(b,0,0,[(z,2.665),(z+.03,2.665)],'Natuursteen',44,caps=False)
    for j in range(3):
        for k in range(40):
            f = Vak(b,0,0,0,2*pi*(k+.5)/40)
            vlak(f,-.085,.085,.19+.45*j,.41+.45*j,-2.672,'Natuursteen')
            vlak(f,-.06,.06,.21+.45*j,.39+.45*j,-2.684,'honey' if (k*7+j*3)%5 == 0 else 'smoke')
    koep = [(1.6+1.75*sin(t),2.62*cos(t)) for t in (pi/2*i/9 for i in range(9))]
    lathe(b,0,0,[*koep,(3.34,.46)],'Koepeldak',44)
    for z,r in koep[2:8:2]:
        lathe(b,0,0,[(z-.012,r+.012),(z+.016,r+.004)],'Zink',44,caps=False)
    for k in range(22):
        a = 2*pi*k/22
        for (z,r),(Z,R) in zip(koep,koep[1:]+[(3.34,.46)]):
            b.tube((r*cos(a),r*sin(a),z),(R*cos(a),R*sin(a),Z),.028,'Zink',n=3)
    lathe(b,0,0,[(3.3,.42),(3.62,.42),(3.66,.5),(3.9,.05)],'Zink',12)
    lathe(b,0,0,[(3.36,.43),(3.56,.43)],'Lichtraam',12)
    return b


def amsterdamse_poort():
    """The last gate of the town: a high gatehouse with four turrets and a front gate between two round towers, all under pointed roofs of slate."""
    b, m = city_parts(), 'Baksteen licht'
    b.block(0,1.2,.95,1.5,1.3,2.1,m)
    zadel(b,0,1.2,1.3,1.5,2.,1.25,'Leien',None,.05,pi/2)
    for s in (-1,1):
        q = Vak(b,s*.75,1.2,0,s*pi/2)
        gevel(q,'trap',1.3,2.,1.25,-.08,.16,m,'Natuursteen')
        for t in (-1,1):
            x, y = s*.74, 1.2+t*.64
            lathe(b,x,y,[(1.25,.1),(1.5,.22),(2.35,.22),(2.38,.27),(2.44,.27)],m,8)
            lathe(b,x,y,[(2.42,.29),(3.5,.012)],'Leien',8)
            lathe(b,x,y,[(3.46,.006),(3.5,.035),(3.54,.006)],'Goud',6)
    for k in (0,2):
        f = Vak(b,0,1.2,0,k*pi/2)
        galm(f,0,-.65,.0,.66,.98,'Galmgat','Natuursteen')
        for u in (-.42,0.,.42):
            raam(f,u,-.65,1.3,.17,.34,'Natuursteen',1)
        f.block(0,-.66,1.12,1.5,.05,.05,'Natuursteen')
    for s in (-1,1):                                                       # the front gate
        b.block(s*.42,-.1,.55,.12,1.3,1.1,m)
        lathe(b,s*.62,-.95,[(0,.34),(1.62,.32),(1.66,.38),(1.76,.38)],m,12)
        lathe(b,s*.62,-.95,[(1.74,.41),(3.05,.014)],'Leien',12)
        lathe(b,s*.62,-.95,[(3.,.006),(3.05,.035),(3.1,.006)],'Goud',6)
        for a in (-.7,.1,.9):
            for z in (.5,1.1):
                raam(Vak(b,s*.62,-.95,0,a),0,-.335,z,.11,.24,'Natuursteen',1)
    b.block(0,-.95,1.,.72,.44,.75,m)
    b.block(0,-.95,1.4,.8,.52,.07,'Natuursteen')
    galm(Vak(b,0,-.95),0,-.22,.0,.56,.86,'Galmgat','Natuursteen')
    return b


def teylers():
    """Teylers Museum: the front of 1885 on the Spaarne, sandstone with statues on the parapet."""
    b, m = city_parts(), 'Zandsteen'
    b.block(0,1.4,.95,3.3,2.8,2.1,m)
    b.block(0,1.4,2.02,3.44,2.94,.1,'Natuursteen')
    b.block(0,1.4,2.18,3.2,2.7,.24,m)
    b.block(0,-.06,1.1,1.3,.2,2.4,m)
    b.block(0,-.06,2.34,1.42,.3,.1,'Natuursteen')
    polygon(b,[(-.6,2.4),(.6,2.4),(.6,2.52),(.3,2.62),(.22,2.82),(-.22,2.82),(-.3,2.62),(-.6,2.52)],-.16,.2,'Natuursteen')
    boograam(b,0,-.17,.08,.42,.9,'Eik','Natuursteen',roeden=False)
    boograam(b,0,-.17,1.24,.5,.84,None,'Natuursteen')
    b.block(0,0,1.04,3.34,.05,.07,'Natuursteen')
    for s in (-1,1):
        for u in (.36,.56):
            b.vertical(s*u,-.24,1.1,2.24,.055,'Natuursteen',n=8)
        for i in range(2):
            boograam(b,s*(.94+.42*i),0.,.3,.24,.6,None,'Natuursteen')
            boograam(b,s*(.94+.42*i),0.,1.2,.26,.68,None,'Natuursteen')
        q = Vak(b,0,1.4,0,s*pi/2)
        for i in range(4):
            boograam(q,-.98+.65*i,-1.65,1.2,.24,.66,None,'Natuursteen',roeden=False)
            boograam(q,-.98+.65*i,-1.65,.3,.24,.6,None,'Natuursteen',roeden=False)
        mens(b,s*.52,-.1,2.4,'Natuursteen',.44,'Natuursteen')
    mens(b,0,-.08,2.82,'Goud',.56,'Goud')
    for s in (-1,1):                                                       # wings of the figure in the middle
        b.face([(s*.05,-.02,3.14),(s*.3,.02,3.36),(s*.34,.02,3.1),(s*.08,-.02,3.)][::s],'Goud')
        b.face([(s*.05,-.01,3.14),(s*.3,.03,3.36),(s*.34,.03,3.1),(s*.08,-.01,3.)][::-s],'Goud')
    lathe(b,0,1.9,[(2.28,.5),(2.6,.5),(2.64,.56),(2.9,.2),(2.94,.16),(3.2,.16),(3.24,.2),(3.42,.02)],'Zink',8,pi/8)
    b.block(0,.8,2.36,1.8,.7,.14,'cool')
    return b


def waag():
    """The Weigh House of 1598, a cube of grey stone on the corner of the quay."""
    b, m = city_parts(), 'Hardsteen'
    b.block(0,0,.85,1.7,1.7,1.9,m)
    b.block(0,0,1.02,1.76,1.76,.06,'Kerksteen licht')
    b.block(0,0,1.8,1.86,1.86,.1,'Kerksteen licht')
    schilddak(b_ := Vak(b,0,0),1.7,1.7,1.84,.95,'Leien')
    for k in range(4):
        f = Vak(b,0,0,0,k*pi/2)
        boograam(f,0,-.85,.04,.42,.78,'Eik','Kerksteen licht',roeden=False)
        for u in (-.55,.55):
            raam(f,u,-.85,.32,.22,.44,'Kerksteen licht',1)
        for u in (-.55,0.,.55):
            raam(f,u,-.85,1.18,.24,.46,'Kerksteen licht',1)
        f.block(0,-.74,2.08,.44,.3,.46,m)
        polygon(f,[(-.26,2.3),(.26,2.3),(0,2.6)],-.92,.3,'Kerksteen licht')
        raam(f,0,-.89,1.96,.2,.28,'Kerksteen licht',1)
    schouw(b,.3,.2,2.2,2.95)
    return b


surface('Koepeldak','87919a',.55,.1,('66707a',(1.2,1.2,2.2),.006))
surface('Zandsteen','d8c5a0',.82,texture=('b39c74',(2.2,2.4,2.8),.012))
KERKAS = pi-.733                          # the choirs of the old churches point to the front left (bearing 80 degrees)
town = bd.City('Stad',2011,near=10.,far=88.,top=.436,level=0.,turn=.3,shrink=.42,start=8.,storey=.5,pitch=.4,street=.4,cell=(7.2,6.),haze=(.03,.24))
town.base = lambda d: grond(d)-.03
polder = bd.plain('Bollenstreek',1637,near=34.,far=172.,top=.4145,turn=.42,shrink=.32,cell=(5.,11.),haze=(.05,.38),fill=False)
polder.base = lambda d: grond(d)-.06


def zet(parts, name, x, d, turn, w, l, v=0., **look):
    """Put a monument up and keep its plot free: w x l around the point v metres along its axis."""
    k = look.get('scale',1.)
    town.reserve(*Vak(None,x,d,0.,turn,k).point(0.,v)[:2],w*k,l*k,turn)
    bd.put(parts,name,x,d,grond(d)-.03,turn,**look)


zet(bavo(),'Grote of Sint-Bavokerk',5.4,34.,KERKAS,5.9,12.4,.3,flood=.42,haze=.05)
zet(bakenes(),'Bakenesserkerk',-11.,34.,KERKAS+.1,3.2,6.,2.1,flood=.4,haze=.05)
zet(stadhuis(),'Stadhuis',10.4,38.,.2,4.4,3.,flood=.3,haze=.06)
zet(kathedraal(),'Kathedraal Sint-Bavo',14.2,57.,KERKAS-.35,4.,7.4,-.8,flood=.3,haze=.11)
zet(nieuwe_kerk(),'Nieuwe Kerk',-9.6,46.,.4,2.6,3.6,1.2,flood=.3,haze=.08)
zet(teylers(),'Teylers Museum',-11.6,21.5,-.9,3.6,3.2,1.4,scale=1.3,flood=.3,haze=.02)
zet(waag(),'De Waag',-13.,26.4,-.86,2.,2.,scale=1.15,flood=.2,haze=.03)
zet(koepel(),'De Koepel',-18.4,-2.8,0.,6.,6.,scale=1.46,flood=.16)
zet(amsterdamse_poort(),'Amsterdamse Poort',-15.8,8.,-.9,2.2,3.4,.3,scale=1.12,flood=.3)


group('15  •  Stad')
def stadsrand(x):
    """Where the town ends and the farmland or the woods begin."""
    return 43.+20.*glad((x-2.)/9.)


def aan_wal(x, d):
    if d > stadsrand(x) or d < 9.:
        return False
    return bool(west.ver(x,d) > GEVEL+3.7) or bool(kaap.ver(x,d) > 2.4 and x < -14. and d > 11.)


wijkrng = Random(23)


def wijken(x, d):
    r = wijkrng.random()
    if x > 12. and d > 46.:
        return 'villas' if r < .62 else 'park' if r < .84 else 'copse'     # towards the woods of Overveen
    if d < 44.:
        return 'old' if r < .9 else 'quarter' if r < .95 else 'park'
    return 'quarter' if r < .3 else 'old' if r < .55 else 'villas' if r < .88 else 'park'


town.fill(wijken,where=aan_wal,fit=True,apron=.5,walls=('a85a45','c08468','8a4c3c','e6d8c2','cfae86','b06f56'),roofs=('b0563b','8f4634','6a4a42','bf6846','a4543c'),
          old=('gabled','gabled','gable'),floors=(2,2,3),roof=('gable','gable','hip'),lit=.34,glow=1.1,lamps=0,rise=.62,leafy=.7)
town.stats()
turf, p = lijn(west,west.bij(x=-31.6),west.bij(x=-19.6),2.4), city_parts()       # the last houses up the river
rij(p,lambda s,terug: turf.at(s+.1,terug),(1.25,1.15,1.35,1.2,1.3,1.4,1.15,1.25,1.3,1.2),88,l=(1.8,2.1),h=(.86,1.1),lagen=2,fijn=1)
bd.put(p,'Turfmarkt',0.,0.,0.,haze=.07)


group('16  •  Bollenvelden, duinen en zee')
TULP = ('e2609a','f2c12e','d3362f','7d4aa8','f4efe6','ee8a3a','f29ab8','b32a4e')


def verte(name, u, top, parts, haze=.3, turn=.2, **look):
    """Paint a thing on the plain, u metres from the middle of the frame."""
    x, d = polder.spot(u,top)
    bd.put(parts,name,x,d,polder.ground(x,d)-.05,turn,haze=haze,paint=True,**look)


def bollen(p, x, d, a, w, l, n, kleuren, seed):
    """A field of bulbs: n beds side by side, each in one colour, with a strip of bare earth between them."""
    r = Random(seed)
    q = Vak(None,x,d,0.,a)
    stof = lambda tone: bd._matter(tone,(40.,.03,172.,.36),.1,shade=.86,grain=1.2)
    vs = stappen(-l/2,l/2,3.5)
    kleur = None
    for i in range(n):
        kleur = r.choice([k for k in kleuren if k != kleur])
        u0, u1 = w*(i/n-.5), w*((i+.86)/n-.5)
        for a_,b_ in zip(vs,vs[1:]):
            q4 = [q.point(u,v)[:2] for u,v in ((u0,a_),(u1,a_),(u1,b_),(u0,b_))]
            p.face([(X,D,polder.ground(X,D)+.07) for X,D in q4],stof(kleur))


polder.fill(kinds=lambda x,d: 'field' if x < 8.+.1*d and d < 128. else wijkrng.choices(('copse','field'),(.7,.3))[0],
            where=lambda x,d: d > stadsrand(x)-(6. if x < -13. else 2.) and x < 9.6+.1*d,lamps=0,leafy=.06,crops=('7f9a4c','8fa656','6f8c47','9aae5e','7b8f4a'))
p = city_parts()                          # three ranks of fields, the beds slant to the same side
for i,(x,d,a,w,l,n) in enumerate(((-31.,54.,.5,12.,15.,8),(-17.5,53.,.5,12.,15.,8),(-4.5,53.5,.5,11.,14.,8),(-39.,74.,.42,15.,19.,9),(-22.5,73.,.42,14.,19.,9),(-7.,74.,.42,14.,19.,9),(7.,76.,.42,11.,17.,7),
                                  (-46.,99.,-.3,18.,24.,9),(-26.,99.,-.3,17.,24.,9),(-7.,100.,-.3,16.,24.,9),(11.,101.,-.3,15.,22.,8),(-52.,128.,-.3,20.,24.,8),(-28.,128.,-.3,20.,24.,8),(-5.,129.,-.3,19.,24.,8),(16.,129.,-.3,16.,22.,7))):
    bollen(p,x,d,a,w,l,n,TULP[:6] if i%2 else TULP,70+i)
p.draw('Valley • Bollenvelden',0,0,0).visible_shadow = False
for u,top,h,m in ((-17.6,.4385,2.2,'6f4a35'),(-6.2,.4365,2.1,'8a5a44')):
    verte('Molen',u,top,bd.windmill(h,wall=m),.1,.35)
overveen = bd.plain('Overveen',1893,near=58.,far=150.,top=.4145,turn=.2,shrink=.42,cell=(5.4,8.),haze=(.06,.32),fill=False)
overveen.base = lambda d: grond(d)-.05
overveen.fill(kinds=lambda x,d: wijkrng.choices(('copse','villas','park'),(.58,.26,.16))[0],where=lambda x,d: d > stadsrand(x)-2. and x > 8.+.1*d and d < 124.,lamps=0,leafy=1.5,
              walls=('f3eee2','e6d3b0','f3eee2'),roofs=('9a4f3a','6a4a42','4d5560'),trees=('3f5a34','55713c','6b8245','35502f'))
for i,(u,top,h) in enumerate(((-19.2,.4275,1.4),(-12.4,.4235,1.2),(-5.4,.4255,1.3),(1.6,.4225,1.1))):
    verte('Dorpskerk',u,top,bd.church(h,1,wall='brick',trim='stone',roof='slate',cap='slate',head='spire' if i%2 else 'needle',storeys=2),.24,pi+.3*(i%3))
for i,u in enumerate((-21.,-19.9,-18.6,-17.7)):
    verte('Schalkwijk',u,.4205,bd.skyscraper(1.3+.3*(i%2),.9,.4,style='slab'),.3,.4)
bd.hills('Keukenhof',[(-40,.3),(-24,.2),(-18,.3),(-13,.5),(-9.5,.54),(-6.,.4),(-2.5,.2),(1.,.12),(5,-.2)],d=166.,foot=.4148,haze=.36,detail=.5,seed=12)
bd.water('Noordzee',near=150.,far=210.,level=lens.at(0.,.419,150.)[1],top=.4045)
for i,u in enumerate((3.6,4.9,6.2,7.5,8.8,10.1,11.4,12.7)):
    x, d = (lambda q: (q[0],168.+3.*(i%2)))(lens.at(u,.407,168.))
    bd.put(bd.turbine(2.1,angle=.5+.8*i,tone='f4f6f6'),'Windpark',x,d,lens.at(u,.4075,d)[1],.25,haze=.12,paint=True)
bd.hills('Duinen',[(-14,-.2),(-9,.08),(-4,.16),(0,.12),(4,.22),(8,.14),(12,.26),(16,.42),(20,.56),(26,.6),(40,.6)],d=158.,foot=.4152,haze=.24,woods=('b9a878','ecdcb2'),canopy=.012,detail=.6,seed=31)
bd.hills('Aerdenhout',[(3.,-.3),(5.5,.1),(8.,.24),(11.,.36),(14.,.3),(17.,.5),(21.,.62),(26.,.6),(40,.6)],d=136.,foot=.4212,haze=.22,detail=.6,seed=9,woods=('35523f','5f7d4c'),canopy=.09)
bd.hills('Bloemendaal',[(11.4,-.3),(13.,.16),(15.2,.5),(18.,.66),(21.6,.8),(26.,.8),(40,.9)],d=112.,foot=.4305,haze=.12,detail=.6,seed=4,woods=('2f4a3a','58784a'),canopy=.12)


group('17  •  Schepen')
SPANT = (-.5,-.475,-.43,-.36,-.24,-.08,.1,.24,.33,.4,.45,.48,.5)
MATEN = {'tjalk':(5.6,1.62),'bol':(4.4,1.66),'steil':(5.4,1.36),'luxe':(6.4,1.32)}


def romp(q, L, B, kleur, boord, boeg, hek, achter, band='Mosterd', dek='Eik', onder='Scheepsrood'):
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


def luiken(q, u0, u1, b, z, m, rand='Teer'):
    """A hold under hatches that slope to both sides."""
    q.block((u0+u1)/2,0,z+.06,u1-u0,b,.18,rand)
    n, h = max(2,round((u1-u0)/.36)), b/2+.03
    for i in range(n):
        a, c, e = u0+(u1-u0)*i/n+.014, u0+(u1-u0)*(i+1)/n-.014, z+.16+.008*(i%2)
        q.face([(a,-h,e),(c,-h,e),(c,0,e+.09),(a,0,e+.09)],m)
        q.face([(c,h,e),(a,h,e),(a,0,e+.09),(c,0,e+.09)],m)
    q.face([(u0+.01,h,z+.15),(u0+.01,-h,z+.15),(u0+.01,0,z+.25)],rand)
    q.face([(u1-.01,-h,z+.15),(u1-.01,h,z+.15),(u1-.01,0,z+.25)],rand)


def hut(q, u, z, l, b, h, m, dak, glas='Lichtraam', over=.08):
    """A wheelhouse with windows all round."""
    q.block(u,0,z+.22*h,l,b,.44*h,m)
    q.block(u,0,z+.65*h,l-.04,b-.04,.42*h,glas)
    q.block(u,0,z+.93*h,l,b,.14*h,m)
    for s in (-1,.12,1):
        for t in (-1,1):
            q.block(u+s*(l/2-.02),t*(b/2-.02),z+.65*h,.045,.045,.44*h,m)
    for s in (-1,1):
        q.block(u+s*(l/2-.02),.03,z+.65*h,.045,.045,.44*h,m)
    q.block(u,0,z+h+.02,l+2*over,b+2*over,.05,dak)


def roef(q, u0, u1, b, z, h, m, dak, n=3, lijst='Eik'):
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
        pts = [(u+.62*(1-cos(a))/2*1.5-.1,z-.36*sin(a)*(.6+.4*(1-cos(a))/2)) for a in (pi*i/8 for i in range(9))]
        q.face([(x,s*(b+.05),h) for x,h in (pts if s < 0 else pts[::-1])],'Eik')
        q.face([(x,s*(b+.015),h) for x,h in (pts[::-1] if s < 0 else pts)],'Eik')


def vlag_achter(q, u, z, w=.6, m=('b3282d','f4f1ea','24458c')):
    q.tube((u+.04,0,z-.02),(u-.12,0,z+.72),.014,'Eik',n=4)
    x, d, h = q.point(u-.12,0,z+.7)
    vlaggen.append((x,d,h,w,m))


def schip(p, x, d, a, soort, kleur, band='Mosterd', luik='Scheepsgroen', wal=None, vlag=True):
    """One of the old barges. wal = (shore, metres along it) ties it to the quay with two lines and a gangway."""
    L, B = MATEN[soort]
    q = Vak(p,x,d,grond(d)+peil,a)
    if soort == 'luxe':
        hoog = romp(q,L,B,kleur,(.46,.26,.74),.2,.2,.5,band)
        luiken(q,-.1*L,.29*L,.9,.2,luik)
        hut(q,-.19*L,.24,.66,.88,.7,'Eik','Wit')
        roef(q,-.45*L,-.26*L,.82,.32,.32,'Wit',luik,3)
        q.vertical(.34*L,0,.3,2.1,.034,'Mast',.018,n=6)
        q.tube((.4*L,-.22,.6),(.4*L,.22,.6),.08,'Gietijzer',n=8)
    else:
        rond = soort != 'steil'
        hoog = romp(q,L,B,kleur,(.46,.26,.54) if rond else (.4,.24,.56),.32 if rond else .2,.3 if rond else .2,.4,band)
        roef(q,-.4*L,-.14*L,.6*B,.24,.4,'Wit' if rond else 'Creme',luik,3)
        luiken(q,-.1*L,.22*L,.62*B,.2,luik)
        u, H, G = .29*L, {'tjalk':3.1,'bol':2.7,'steil':2.9}[soort], .5*L
        q.vertical(u,0,.2,.2+H,.04,'Mast',.018,n=6)
        q.vertical(u,0,.2+H,.27+H,.026,'Goud',n=6)
        q.tube((u-.08,0,.82),(u-G,0,1.02),.024,'Mast',n=5)
        q.tube((u-.12,0,.93),(u-.94*G,0,1.12),.075,'Tanzeil',.05,n=7)       # the sail is furled on the boom
        q.tube((u-G,0,1.02),(u,0,.12+H),.006,'Rubber',n=3)
        for b,c in ((.49*L,0.),(u-.4,.44*B),(u-.4,-.44*B)):
            q.tube((u,0,.1+H),(b,c,.3),.006,'Rubber',n=3)
        zwaard(q,-.02*L,.52*B,.36)
        q.tube((-.5*L,0,.5),(-.4*L,0,.62),.03,'Eik',n=5)
        q.face([(-.53*L,.0,-.1),(-.47*L,.0,-.1),(-.485*L,.0,.56),(-.53*L,.0,.5)],'Eik')
        pot(q,-.12*L,-.2*B,.24,.8)
    if vlag:
        vlag_achter(q,-.5*L,hoog(-.5))
    if wal:
        oever, s = wal
        k = 1 if abs(cos(a-oever.at(s)[2])) == cos(a-oever.at(s)[2]) else -1
        e, land_, h = Vak(p,x,d,grond(d)+peil,oever.at(s)[2]), oever.kant, -peil+.03
        for t in (-.42,.42):
            X, D, _ = oever.at(s+t*L,.17)
            e.tube((.93*t*L,land_*.18*B,.42),(e.c*(X-x)+e.s*(D-d),e.c*(D-d)-e.s*(X-x),h+.07),.01,'Creme',n=3)
        v0, v1, u = land_*.34*B, land_*(B/2+.6), -k*.12*L
        e.face([(u-.13,v0,.34),(u+.13,v0,.34),(u+.13,v1,h),(u-.13,v1,h)][::land_],'Vlonder')
        for w in (-.13,.13):
            e.tube((u+w,v0,.56),(u+w,v1,h+.22),.012,'Wit',n=3)
    return q


def aan(p, oever, s, soort, kleur, keer=1, o=None, **look):
    """Moor a barge along a shore. keer = -1 turns its bow."""
    x, d, a = oever.at(s,-(MATEN[soort][1]/2+.16) if o is None else o)
    return schip(p,x,d,a+(0. if keer > 0 else pi),soort,kleur,wal=(oever,s) if o is None else None,**look)


def bootje(q, L, kleur, soort, volk=5):
    """A cruiser or an open sloop with people."""
    B = .37*L
    romp(q,L,B,kleur,(.22,.18,.32),.42,.1,.84,'Eik' if kleur == 'Wit' else 'Wit','Vlonder','Scheepsblauw' if kleur == 'Wit' else 'Scheepsrood')
    if soort == 'kruiser':
        q.block(.1*L,0,.25,.34*L,.66*B,.2,'Wit')
        voet, dak = [(-.09*L,-.31*B),(.17*L,-.29*B),(.17*L,.29*B),(-.09*L,.31*B)], [(-.09*L,-.27*B),(.08*L,-.25*B),(.08*L,.25*B),(-.09*L,.27*B)]
        rings(q,[[(u,v,.35) for u,v in voet],[(u,v,.52) for u,v in dak]],'cool')
        rings(q,[[(1.06*u,1.06*v,.52) for u,v in dak],[(1.06*u,1.06*v,.555) for u,v in dak]],'Wit')
        q.block(-.27*L,0,.2,.12*L,.6*B,.12,lot.choice(('Scheepsblauw','Rood','Creme')))
    else:
        q.block(0,0,.13,.72*L,.62*B,.06,'Eik')
        q.block(-.05*L,0,.24,.12*L,.2*B,.2,'Wit')
        for u,v,m in ((-.25,.12,'c9503f'),(-.24,-.14,'3f6a8f'),(.14,.13,'e2ad55'),(.16,-.13,'5e7f63'),(.3,.0,'f1e6d2'))[:volk]:
            q.vertical(u*L,v*L,.16,.34,.045,m,.055,n=6)
            q.vertical(u*L,v*L,.35,.42,.032,'d9a27c',.036,n=6)
            q.vertical(u*L,v*L,.4,.45,.042,lot.choice(haar),.026,n=6)


def vaar(x, d, a, L, B, kracht=.8):
    """Give a moving ship its wake. Returns the place and the course again."""
    VAART.append((x+.5*L*cos(a),d+.5*L*sin(a),a,L,.46*B,kracht))
    return x, d, a



def woonboot(q, L, B, muur, dak, verd=False):
    """A house on a concrete tray, with plants on the roof and chairs on the deck."""
    q.block(0,0,.02,L,B,.36,'Beton')
    q.block(0,0,.215,L+.06,B+.06,.04,'Vlonder')
    w, l, h = .72*L, B-.26, .62
    f0 = Vak(q,-.09*L,.03,.235)
    f0.block(0,0,h/2,w,l,h,muur)
    for f,span,uit,k in zijden(f0,w,l,-1.1):
        n = max(1,round(span/.56))
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.08)
            if k in (0,2) and i == n//2:
                vlak(f,u-.13,u+.13,.02,.5,-uit-.012,'5a2f28')
            else:
                raam(f,u,-uit,.17,.62*span/n,.3,'Wit',1)
    f0.block(0,0,h+.02,w+.14,l+.14,.06,dak)
    if verd:
        f0.block(-.12*w,0,h+.24,.5*w,.72*l,.4,'Eik')
        for f,span,uit,k in zijden(Vak(f0,-.12*w,0,h+.05),.5*w,.72*l,-1.1):
            for i in range(2 if k%2 == 0 else 1):
                raam(f,((i+.5)/(1+(k%2 == 0))-.5)*.8*span,-uit,.12,.3,.2,'Wit',1)
        f0.block(-.12*w,0,h+.46,.56*w,.82*l,.05,'Antraciet')
    else:
        f0.block(.12*w,.1*l,h+.09,.5,.34,.1,'cool')
    for i in range(5):
        pot(f0,(-.42+.2*i)*w,-.36*l,h+.05,.8)
    f0.vertical(.4*w,.2*l,h,h+.36,.035,'Zink',n=6)
    q.block(.38*L,-.12,.33,.34,.26,.025,'Wit')
    for s in (-1,1):
        q.block(.38*L+s*.27,-.12,.32,.11,.16,.12,'3f6a8f')
    pot(q,.46*L,.3*B,.23,1.2)
    pot(q,-.47*L,-.34*B,.23,1.)


def roeiboot(p, x, d, a, n=8, hemd='f4f1ea', blad='c8392c', kleur='f3efe4'):
    """A rowing eight or four with its cox, the blades in the water."""
    L = 1.3+.6*n
    q = Vak(p,*(lambda x,d,a: (x,d,grond(d)+peil,a))(*vaar(x,d,a,L,.22,.45)))
    rings(q,[[(u*L,v*b,z) for v,z in ((-1.,.1),(-.6,0.),(.6,0.),(1.,.1),(0.,.12))] for u,b in ((-.5,.008),(-.36,.08),(0.,.115),(.36,.08),(.5,.008))],kleur)
    for i in range(n):
        u, s = (i-(n-1)/2)*.6-.12, (-1)**i
        q.vertical(u,0,.1,.34,.06,hemd,.075,n=6)
        q.vertical(u,0,.34,.44,.04,'d9a27c',.048,n=6)
        q.vertical(u,0,.42,.48,.05,lot.choice(haar),.03,n=6)
        q.tube((u+.14,s*.05,.24),(u+.34,s*1.18,.05),.013,'f1e6d2',n=4)
        q.face([(u+.3,s*1.,.075),(u+.4,s*1.02,.075),(u+.42,s*1.3,.035),(u+.31,s*1.3,.035)][::s],blad)
        for t in (-1,1):
            q.tube((u+.02,t*.06,.3),(u+.15,s*.13,.25),.02,'d9a27c',n=4)
        q.tube((u,.03,.14),(u+.3,.03,.18),.034,'293445',n=4)
    u = (n/2+.02)*.6+.1
    q.vertical(u,0,.08,.3,.06,'27384e',.068,n=6)
    q.vertical(u,0,.3,.43,.044,'d9a27c',.048,n=6)
    q.vertical(u,0,.41,.47,.052,'c8392c',.03,n=6)


def rondvaart(p, x, d, a):
    """A long low tour boat with glass all round."""
    L, B = 5.4, 1.4
    q = Vak(p,*(lambda x,d,a: (x,d,grond(d)+peil,a))(*vaar(x,d,a,L,B,1.)))
    hoog = romp(q,L,B,'Wit',(.32,.26,.42),.3,.1,.86,'Scheepsblauw','Vlonder','Scheepsblauw')
    u0, u1 = -.38*L, .26*L
    q.block((u0+u1)/2,0,.3,u1-u0,1.04,.12,'Wit')
    q.block((u0+u1)/2,0,.5,u1-u0-.06,.98,.32,'Rondvaart • glas')
    q.block((u0+u1)/2,0,.69,u1-u0+.08,1.1,.06,'Wit')
    q.block((u0+u1)/2,0,.73,u1-u0-.5,.68,.03,'Rondvaart • glas')
    q.block((u0+u1)/2,0,.333,u1-u0+.06,1.1,.068,'Scheepsrood')
    for i in range(8):
        u = u0+.03+(u1-u0-.06)*i/7
        q.block(u,0,.75,.035,.76,.02,'Wit')
        for s in (-1,1):
            q.block(u,s*.5,.51,.044,.04,.32,'Eik')
            if i in (0,3,7):
                q.vertical(u,.7*s,.082,.269,.045,'Scheepsblauw',.068,n=6)
            if i%2:
                q.vertical(u,.51*s,.695,.779,.034,'Corso • boordlicht',n=6)
    for t in (-.46,.32):
        q.block(t*L,0,.26,.3,.5,.1,'Eik')
    mens(q,.33*L,.0,.3,'27384e',.46)
    vlag_achter(q,-.5*L,hoog(-.5),.55)


def zwaan(p, x, d, h):
    q = Vak(p,x,d,grond(d)+peil,h)
    q.tube((-.12,0,.045),(.09,0,.05),.065,'Wit',.045,n=6)
    q.tube((-.16,0,.1),(-.02,0,.07),.03,'Wit',.05,n=5)
    q.tube((.09,0,.06),(.14,0,.2),.017,'Wit',n=5)
    q.tube((.14,0,.2),(.195,0,.18),.019,'e07f3f',.009,n=5)


def corso(p, x, d, turn):
    """An imagined waterborne entry in the spring flower parade."""
    L,B = 5.18,1.54
    vaar(x,d,turn,L,B,.78)
    q = Vak(p,x,d,grond(d)+peil,turn)
    hoog = romp(q,L,B,'Scheepsgroen',(.42,.31,.53),.24,.19,.79,'Creme','Eik')
    vlag_achter(q,-.48*L,hoog(-.48),.48)
    q.block(-2.15,.24,.451,.51,.5,.18,'Eik')
    mens(q,-2.19,.31,.54,'34446c',.59,'dbb876')
    q.vertical(-2.19,.31,1.114,1.158,.076,'f4f1ea',.063,n=6)
    for s in (-1,1):
        q.tube((-2.19,.31+s*.075,.971),(-1.94,.24+s*.057,.824),.028,'34446c',.019,n=5)
    q.block(-1.78,0,.488,.14,.62,.32,'Eik')
    r = Random(174)
    # Layers of flowering bulbs, with little warm lamps under the edges.
    q.block(-.042,0,.431,3.42,1.35,.28,'375535')
    for j in range(19):
        u = (j-9)*.221
        b = .75*min(1.,1.43-.212*u*u)
        for k in range(-3,4):
            v = (k/3)*b+r.uniform(-.057,.057)
            z = .475+.2*(1-abs(k)/3)+r.uniform(-.05,.05)+.068*cos(3*u+k*.24)
            if j < 3:
                z -= .085
            m = ('e2496e','f99a4b','ffcd36','fff6cf','9560c6','c81f60')[int(6+.7*j+.31*k)%6]
            lathe(q,u,v,[(z-.135,.067),(z-.048,.143),(z+.07,.121)],m,6,r.random())
            for a in (r.random(),2.4,4.6):
                x,d = u+.081*cos(a),v+.081*sin(a)
                lathe(q,x,d,[(z+.052,.076),(z+r.uniform(.1,.167),.028)],m,5,a)
    for side in (-1,1):
        for j in range(11):
            u = (j-5)*.354
            v = side*(.806-.084*max(u-1.04,0.)-.13*max(-u-1.38,0.))
            lathe(q,u,v,[(.265,.025),(.319,.061),(.369,.03)],'Corso • boordlicht',5)
        lichten.append((q.point(-.37,side*.87,1.02),.23))

    def tulp(u,v,h,lean,scale,colors):
        # Curved stems and the two ranks of three cupped petals.
        stem = [(u+lean*t*t,v-.08*t,.59+(h-.59)*t) for t in (0,.45,.75,1.)]
        for a,b in zip(stem,stem[1:]):
            q.tube(a,b,.05,'507735',.046,n=6)
        for side in (-1,1):
            height = (h-.55)*r.uniform(.68,1.07)
            def leaf(t,w):
                bend = .56*t*t+w*sin(pi*t)*.13
                return u+side*bend,v-.22*t+.068*abs(w),.56+height*t
            for j in range(5):
                for k in (-1,1):
                    q.face([leaf(j/5,0),leaf(j/5,k),leaf((j+1)/5,k),leaf((j+1)/5,0)][::side*k],
                           '60843a' if k==1 else '879e43')
        x,d,z = stem[-1]
        for k in range(6):
            angle = k*pi/3+.15
            rows = []
            for j,(height,radius,span) in enumerate(((0.,.065,.65),(.19,.337,.61),(.45,.354,.58),(.662,.28,.46))):
                row = []
                for m in (-1.,-.5,0.,.5,1.):
                    t = angle+m*span
                    a = scale*radius*(1-.13*(k%2))*(1-.116*m*m)
                    H = scale*(height+(.076-.143*m*m+.05*(k%2) if j==3 else 0.))
                    row.append((x+a*cos(t)+lean*.36*H,d+a*sin(t),z+H))
                rows.append(row)
            q.add([p for row in rows for p in row],[(i,i+1,i+6,i+5) for i in range(15) if i%5!=4],
                  colors[k%2])
    tulp(-.64,.08,1.32,-.39,.92,('f87a5e','ffc0a1'))
    tulp(.08,.15,1.8,-.042,1.09,('d61949','ff5573'))
    tulp(.74,-.16,1.17,.43,.95,('ffac1f','ffe186'))
    for u,z in ((-1.1,1.37),(.18,1.84),(1.18,1.22)):
        pos = xyz(*q.point(u,.94,z))
        lamp('Corso • tulp',pos,9.,.46,'fff0cc',xyz(*q.point(u,0,z+.17))).visible_glossy = False


p = city_parts()                          # barges and houseboats along the near quay
for d0,soort,kleur,keer,look in ((-53.4,'tjalk','Scheepsgroen',1,dict(band='Creme',luik='Scheepsrood')),(-40.6,'luxe','Scheepsblauw',-1,dict(band='Wit',luik='Scheepsgrijs',vlag=False))):
    aan(p,oost,oost.bij(d=d0),soort,kleur,keer,**look)
for x0,soort,kleur,keer,look in ((-8.6,'bol','Teer',1,dict(luik='Creme')),(-20.6,'tjalk','Scheepsrood',-1,dict(band='Creme',vlag=False))):
    aan(p,oost,oost.bij(x=x0),soort,kleur,keer,**look)
for s,L,B,muur_,dak,verd in ((oost.bij(d=-60.2),4.6,1.6,'Scheepsgroen','Antraciet',True),(oost.bij(d=-46.9),4.4,1.56,'Creme','Zink',False),(oost.bij(x=-14.6),4.8,1.6,'9a4a3a','Antraciet',True)):
    x, d, a = oost.at(s,-(B/2+.24))
    woonboot(Vak(p,x,d,grond(d)+peil,a),L,B,muur_,dak,verd)
p.draw('Spaarne • woonboten',0,0,0)
p = city_parts()                          # along the Koudenhorn and the bank on the right
RB = lambda d: west.bij(d=d,vanaf=west.bij(x=30.,vanaf=HOEK))
for s,soort,kleur,keer,look in ((west.bij(x=2.6),'tjalk','Teer',1,dict(luik='Scheepsgroen')),(west.bij(x=9.4),'steil','Scheepsblauw',-1,dict(band='Creme',luik='Scheepsrood',vlag=False)),
                                (RB(-13.),'luxe','Scheepsgroen',1,dict(band='Wit',luik='Scheepsgrijs')),(RB(-27.4),'tjalk','Scheepsrood',1,dict(luik='Creme')),(RB(-41.),'steil','Teer',1,dict(band='Creme',vlag=False))):
    aan(p,west,s,soort,kleur,keer,**look)
for s,L,B,muur_,dak,verd in ((RB(-20.4),4.6,1.6,'Wit','Antraciet',False),(RB(-34.4),4.8,1.6,'5f7a86','Zink',True),(RB(-48.),4.6,1.6,'Creme','Antraciet',False)):
    x, d, a = west.at(s,-(B/2+.24))
    woonboot(Vak(p,x,d,grond(d)+peil,a+pi),L,B,muur_,dak,verd)
p.draw('Koudenhorn • schepen',0,0,0)
p = city_parts()
roeiboot(p,5.72,-18.6,2.66)
p.draw('Roeiers • acht',0,0,0)
p = city_parts()
corso(p,.64,-12.27,2.94)
p.draw('Bloemencorso',0,0,0)
p = city_parts()
roeiboot(p,12.3,-23.6,2.05,4,'e2ad55','27384e','e2ad55')
roeiboot(p,6.7,-31.4,2.52,8,'3f6a8f','f4f1ea','2b4b70')
rondvaart(p,4.3,-.9,-.62)
p.draw('Rondvaart',0,0,0)
p = city_parts()                          # small boats: moored, and open sloops under way
for oever,s,o,L,kleur,soort,keer in (
        (west,west.bij(x=-3.4),-.6,2.3,'Wit','kruiser',1),(west,west.bij(x=-6.2),-.6,2.2,'Scheepsblauw','sloep',-1),(west,west.bij(x=6.2),-.62,2.2,'Scheepsgroen','sloep',1),(west,west.bij(x=12.4),-.62,2.4,'Wit','kruiser',1),
        (oost,oost.bij(d=-36.),-.62,2.2,'Creme','sloep',1),(kaap,kaap.bij(x=-9.4),-.62,2.2,'Scheepsblauw','sloep',1),(kaap,kaap.bij(x=-15.4),-.62,2.4,'Wit','kruiser',-1),
        (kaap,kaap.bij(x=-4.6,vanaf=kaap.bij(d=1.)),-.6,2.1,'Scheepsgroen','sloep',1),(west,west.bij(x=21.4,vanaf=HOEK),-.6,2.2,'Wit','kruiser',1),(west,west.bij(x=25.,vanaf=HOEK),-.6,2.2,'Scheepsrood','sloep',1)):
    x, d, a = oever.at(s,o)
    bootje(Vak(p,x,d,grond(d)+peil,a+(0. if keer > 0 else pi)),L,kleur,soort,0)
for x,d,a,L,kleur in ((11.2,-8.6,2.2,2.5,'Scheepsblauw'),(-9.8,-20.4,.25,2.4,'Wit'),(9.2,-44.,1.9,2.7,'Scheepsgroen')):
    x, d, a = vaar(x,d,a,L,.37*L,1.)
    bootje(Vak(p,x,d,grond(d)+peil,a),L,kleur,'sloep')
for x,d,h in ((-2.6,-8.4,.4),(-1.9,-9.,.9),(-3.6,-9.4,.1),(5.4,-37.6,2.),(6.,-38.4,2.4),(-16.6,-19.8,3.),(12.8,-19.6,1.9)):
    zwaan(p,x,d,h)
p.draw('Sloepen en zwanen',0,0,0)


group('18  •  Kades')
def kadetrap(p, oever, s, lang=2.2, b=.66, keer=1):
    """Stone steps along the quay wall, down to a landing just above the water."""
    x, d, a = oever.at(s)
    e, n, k = Vak(p,x,d,grond(d),a), 7, -oever.kant
    for i in range(n):
        h = peil+.12+(i+1)/n*(-peil-.1)
        e.block(keer*(i+.5-n/2)*lang/n,k*(b/2+.03),(h+peil-.4)/2,lang/n,b,h-peil+.4,'Arduin' if i%2 else 'Stoep')
    e.block(keer*(-lang/2-.42),k*(b/2+.03),(peil*2-.28)/2,.84,b,.52,'Arduin')
    for i in (0,n//2,n):
        u, h = keer*(i/n-.5)*lang, peil+.12+i/n*(-peil-.1)
        e.vertical(u,k*(b-.02),h,h+.36,.014,'Gietijzer',n=4)
    e.tube((keer*-.5*lang,k*(b-.02),peil+.46),(keer*.5*lang,k*(b-.02),.36),.016,'Gietijzer',n=5)


def bolder(p, x, d):
    z = grond(d)
    lathe(p,x,d,[(z,.06),(z+.04,.06),(z+.06,.04),(z+.16,.038),(z+.18,.06),(z+.23,.05)],'Gietijzer',7)


def bankje(p, x, d, a):
    q = Vak(p,x,d,grond(d),a)
    q.block(0,0,.13,.62,.2,.03,'Eik')
    q.block(0,.1,.24,.62,.025,.12,'Eik')
    for u in (-.24,.24):
        q.block(u,.02,.07,.04,.2,.14,'Gietijzer')


def parasol(p, x, d, s=.42, h=.78, m='Zeil'):
    z = grond(d)
    p.vertical(x,d,z,z+h,.016,'Gietijzer',n=4)
    lathe(p,x,d,[(z+h-.17,s),(z+h-.13,s),(z+h,.03)],m,8,pi/8,caps=False)


def tafel(p, x, d, a, gasten=0):
    q = Vak(p,x,d,grond(d),a)
    q.vertical(0,0,0,.17,.02,'Gietijzer',n=4)
    q.vertical(0,0,.16,.18,.12,'Wit',n=8)
    for s in (-1,1):
        q.block(s*.23,0,.1,.11,.11,.02,'Eik')
        q.block(s*.28,0,.17,.02,.11,.14,'Eik')
        if gasten:
            gasten -= 1
            q.vertical(s*.23,0,.11,.27,.045,lot.choice(zomer),.055,n=6)
            q.vertical(s*.23,0,.28,.35,.032,'d9a27c',.036,n=6)
            q.vertical(s*.23,0,.33,.38,.042,lot.choice(haar),.026,n=6)


def fiets(p, x, d, a, z=None, k=1.2, rijder=None):
    """A bicycle, with someone upright in the saddle if rijder names a coat."""
    q = Vak(p,x,d,grond(d)+.02 if z is None else z,a,k)
    m = rijder and '2f3a4c' or lot.choice(('2f3a4c','23262b','7a2f2b','3d6a72','c9c4b8','23262b','35506b'))
    for u in (-.088,.088):
        q.tube((u,-.006,.056),(u,.006,.056),.056,'Rubber',n=8)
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


def auto(p, x, d, a, kleur=None, z=.02):
    q, kleur = Vak(p,x,d,grond(d)+z,a), kleur or lot.choice(('b23a33','e9e6df','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce'))
    def bak(rows, m):
        rings(q,[[(o+c*l,e*w,h) for c,e in ((-1,-.8),(-.92,-1),(.9,-1),(1,-.75),(1,.75),(.9,1),(-.92,1),(-1,.8))] for o,l,w,h in rows],m)
    bak([(0,.44,.18,.05),(0,.45,.185,.12),(-.01,.42,.175,.18)],kleur)
    bak([(-.05,.31,.16,.18),(-.07,.21,.135,.29)],'cool')
    q.block(-.07,0,.297,.41,.26,.016,kleur)
    for s in (-1,1):
        q.block(.445*s,.11,.12,.02,.06,.04,'opal' if s > 0 else 'b43020')
        q.block(.445*s,-.11,.12,.02,.06,.04,'opal' if s > 0 else 'b43020')
        for u in (-.28,.28):
            q.block(u,.17*s,.055,.16,.045,.11,'Rubber')


def kraam(p, x, d, a, kleur, waren=('d8506a','f0b83c','6f9f4c','e07f3f','f4ead2','8f5f3a'), w=1.02, l=.6):
    """A market stall under a striped cloth, with crates on the counter."""
    q = Vak(p,x,d,grond(d),a)
    q.block(0,-.04,.13,.9*w,.42,.26,'Eik')
    q.block(0,-.26,.13,.94*w,.02,.22,'Zeil')
    for i in range(6):
        for j in range(2):
            q.block((i-2.5)*.15*w,-.16+.18*j,.285+.03*j,.125*w,.15,.06,waren[(i*(j+1)+j)%len(waren)])
    for u in (-w/2,w/2):
        for v in (-l/2,l/2):
            q.vertical(u,v,0.,.6+.1*(v > 0),.014,'Zink',n=4)
    for i in range(8):
        u0, u1 = (i/8-.5)*1.12*w, ((i+1)/8-.5)*1.12*w
        m = kleur if i%2 else 'Zeil'
        q.face([(u0,-l/2-.12,.6),(u1,-l/2-.12,.6),(u1,.06,.78),(u0,.06,.78)],m)
        q.face([(u0,.06,.78),(u1,.06,.78),(u1,l/2+.1,.66),(u0,l/2+.1,.66)],m)
        q.face([(u0,-l/2-.12,.52),(u1,-l/2-.12,.52),(u1,-l/2-.12,.6),(u0,-l/2-.12,.6)],m)



TIP = kaap.bij(d=1.)
for oever,s0,s1,banen in (
        (oost,0.,oost.lengte,((.28,1.1,'Kade',.012),(1.1,2.45,'Kinderkopjes',.012),(2.45,3.1,'Stoep',.03))),
        (kaap,kaap.bij(x=-34.),kaap.bij(x=-20.,vanaf=TIP),((.28,.95,'Kade',.012),)),
        (kaap,kaap.bij(x=-34.),kaap.bij(x=-7.4),((.95,1.7,'Grind',.012),)),
        (kaap,kaap.bij(x=-3.6,vanaf=TIP),kaap.bij(x=-20.,vanaf=TIP),((.95,2.35,'Klinkers',.012),)),
        (west,W1,NG0,((.28,.95,'Kade',.012),)),
        (west,west.bij(x=-22.),W1,((.28,.95,'Kade',.012),(.95,2.35,'Kinderkopjes',.012),(2.35,3.06,'Stoep',.03))),
        (west,NG0,NG1+4.,((.28,1.2,'Kinderkopjes',.012),(1.2,1.96,'Stoep',.03))),
        (west,RB(-6.),west.lengte,((.28,1.1,'Kade',.012),(1.1,2.4,'Kinderkopjes',.012),(2.4,3.1,'Stoep',.03)))):
    for o0,o1,m,z in banen:
        strook(erf,oever,s0,s1,o0,o1,m,z)
p = city_parts()
for oever,s,lang,keer in ((oost,oost.bij(d=-49.8),2.,1),(oost,oost.bij(x=-11.4),1.8,-1),(west,west.bij(x=-.6),1.6,1),(kaap,kaap.bij(x=-1.8),1.5,1)):
    kadetrap(p,oever,s,lang,keer=keer)
for oever,s0,s1 in ((oost,3.,oost.lengte-22.),(west,west.bij(x=-9.),W1),(kaap,kaap.bij(x=-20.),kaap.bij(x=-8.,vanaf=kaap.bij(d=1.))),(west,RB(-8.),west.lengte-24.)):
    for s in stappen(s0,s1,2.5):
        bolder(p,*oever.at(s,.17)[:2])
for oever,s0,s1 in ((oost,14.,oost.lengte-24.),(kaap,kaap.bij(x=-19.),kaap.bij(x=-9.))):
    for s in stappen(s0,s1,5.4):
        x, d, a = oever.at(s+1.3,.9)
        bankje(p,x,d,a)
p.draw('Kades • trappen en bolders',0,0,0)


group('19  •  De oostelijke oever')
def hofje(p, x, d, turn):
    """An almshouse court: white cottages on three sides of a garden, open to the viewer behind a low wall with a gate."""
    q, r = Vak(p,x,d,grond(d),turn), Random(1395)
    for i in range(6):
        huis(q,-2.55+1.02*i,2.35+.008*(i%2),0.,1.02,1.3,.86+.006*(i%2),1,'Wit',r.choice(('Pannen','Pannen','Pannen oud')),'lijst',.78,fijn=2,z=0.,kapellen=1,lijst='Molengroen',schouwen=i%2,assen=2)
    for s in (-1,1):
        for i in range(4):
            huis(q,s*(3.2+.008*(i%2)),-2.2+1.02*i,-s*pi/2,1.02,1.2,.845+.006*(i%2),1,'Wit',r.choice(('Pannen','Pannen','Pannen oud')),'lijst',.72,fijn=1,z=0.,kapellen=1,lijst='Molengroen',schouwen=i%2,assen=2)
        q.block(s*1.62,-2.86,.26,2.1,.12,.52,'Baksteen')
        q.block(s*1.62,-2.86,.54,2.16,.18,.05,'Natuursteen')
        q.block(s*.46,-2.86,.5,.22,.22,1.,'Baksteen')
    q.block(0,-2.86,1.12,1.2,.24,.26,'Baksteen')                           # the gate under a stepped gable
    gevel(q,'trap',1.2,1.24,.6,-2.96,.2,'Baksteen','Natuursteen')
    for s in (-1,1):
        q.face([(0,-2.862,.0),(s*.35,-2.862,.0),(s*.35,-2.862,.9),(0,-2.862,.98)][::s],'2f5a45')
    for w,l,u,v,m,z in ((5.1,4.4,0.,-.45,'Gras',.012),(.5,4.4,0.,-.45,'Grind',.02),(2.2,.5,-1.36,-.5,'Grind',.02),(2.2,.5,1.36,-.5,'Grind',.02)):
        lap(erf,*q.point(u,v)[:2],turn,w,l,m,z)
    lathe(q,0,-.5,[(0,.34),(.1,.34),(.1,.26)],'Hardsteen',10)               # the pump
    q.block(0,-.5,.42,.2,.2,.7,'Hardsteen')
    lathe(q,0,-.5,[(.77,.15),(.86,.12),(.98,.02)],'Lood',4,pi/4)
    q.tube((-.1,-.52,.56),(-.32,-.56,.5),.025,'Gietijzer',n=5)
    return q


strook(erf,oost,oost.bij(d=-66.),oost.bij(d=-42.6),3.1,14.2,'Kinderkopjes',.012,.9)
plein(erf,MX-.6,MD+.2,4.7,kaap,'Klinkers')
p = city_parts()
HX, HD = -11.3, -37.7
hof = hofje(p,HX,HD,0.)
p.draw('Hofje',0,0,0)
p = city_parts()
naar_links = lambda x0,d0: (lambda s,terug: (x0-s,d0+terug,0.))
rij(p,naar_links(-13.2,-32.2),(2.1,1.9,2.2,2.,2.1),41,l=(2.7,3.),h=(1.6,1.95))
rij(p,naar_links(-15.9,-41.2),(2.1,2.2,2.),47,l=(3.1,3.5),h=(1.7,2.1))
rij(p,naar_links(-8.7,-51.4),(2.2,2.,2.3,2.1,2.,2.2),52,l=(3.1,3.5),h=(1.6,2.),cafe=.5,eerste=(('Baksteen','Pannen','trap'),('Creme','Pannen zwart','klok'),('Baksteen donker','Pannen oud','hals')))
rij(p,naar_links(-9.4,-63.),(2.1,2.3,2.,2.2,2.1,2.),58,l=(3.2,3.5),h=(1.6,2.),fijn=1)
for d0,n in ((-11.6,71),(-23.8,72),(-36.2,73),(-48.6,74)):                 # behind the trees on the right bank
    rij(p,lambda s,terug: (20.7+s,d0+terug,0.),(2.1,2.2,2.),n,l=(3.,3.4),h=(1.6,2.),fijn=1)
p.draw('Oostoever • huizen',0,0,0)
for x,d,w,l,m in ((-15.6,-54.4,15.6,2.6,'Kinderkopjes'),(-15.6,-52.4,13.6,1.,'Stoep'),(-15.6,-56.5,12.6,1.,'Stoep'),(-14.6,-42.2,13.,1.2,'Stoep'),(-14.8,-44.,13.8,1.8,'Kinderkopjes'),(-19.4,-33.2,12.2,1.6,'Stoep')):
    lap(erf,x,d,0.,w,l,m,.007 if m != 'Stoep' else .03)
KX, KD = -18.4, -2.8                      # a gravel ring and the wall round the prison, with its gatehouse
vlakte(erf,*([(KX+r_*cos(2*pi*i/60),KD+r_*sin(2*pi*i/60)) for i in range(61)] for r_ in (3.6,5.5)),(0.,.5,1.),'Grind',.012)
p = city_parts()
for i in range(26):
    a, A = 2*pi*i/26, 2*pi*(i+1)/26
    if i not in (20,21):
        f = Vak(p,KX+5.6*(cos(a)+cos(A))/2,KD+5.6*(sin(a)+sin(A))/2,0.,(a+A)/2+pi/2)
        f.block(0,0,.28,5.6*.243,.12,.76,'Baksteen donker')
        f.block(0,0,.68,5.6*.243,.19,.06,'Natuursteen')
huis(p,KX+5.5*cos(2*pi*21/26),KD+5.5*sin(2*pi*21/26),2*pi*21/26+pi/2,2.5,1.5,1.05,1,'Baksteen','Leien','schild',.6,lijst='Natuursteen',z=0.,assen=3)
p.draw('De Koepel • muur',0,0,0)


def bloemkraam(p, x, d, a, kleur):
    """A stall with tulips on the counter and in buckets on the cobbles in front."""
    kraam(p,x,d,a,kleur,('d8506a','f0b83c','c8392c','f4ead2','9a62a8','e07f3f'),1.2,.7)
    q = Vak(p,x,d,grond(d),a)
    for i in range(5):
        for j in range(2):
            u, v = (i-2)*.24, -.62-.2*j
            q.vertical(u,v,.01,.13,.06,('Zink','Antraciet')[j],.075,n=7)
            X, D, _ = q.point(u,v)
            emmers.append((X,D,(i+2*j+int(x*3))%5))


emmers = []
p = city_parts()
for x,d,a,m in ((-6.3,-47.6,.08,'c8392c'),(-4.2,-47.2,-.04,'2f6f8f'),(-2.2,-46.4,-.12,'3f8f6a'),(-5.6,-53.2,.06,'d9a441'),(-3.4,-52.9,0.,'c8392c'),(-1.2,-52.4,-.08,'2f6f8f'),(-4.6,-58.8,.05,'3f8f6a'),(-2.3,-58.4,-.06,'c8392c')):
    bloemkraam(p,x,d,a,m)
q = Vak(p,-5.,-43.9,grond(-43.9),.2)       # a barrel organ
q.block(0,0,.42,1.1,.5,.62,'Creme')
q.block(0,0,.76,1.22,.6,.07,'Goud')
polygon(q,[(-.56,.78),(.56,.78),(.4,.98),(.14,1.1),(-.14,1.1),(-.4,.98)],-.24,.14,'Creme')
for i in range(7):
    q.vertical((i-3)*.14,-.27,.24,.62+.05*(3-abs(i-3)),.034,'Goud' if i%2 else '2f6f8f',n=6)
q.block(0,-.27,.17,1.02,.06,.1,'Rood')
for u in (-.4,.4):
    for v in (-.3,.3):
        q.tube((u,v-.02,.13),(u,v+.02,.13),.13,'Rood',n=12)
p.draw('Bloemenmarkt',0,0,0)


group('20  •  Groen')
crowns = Batch([foliage('Blad '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','5d2f33','7c4140','94554a')])
twigs, wood = city_parts(), Random(5038)
kern = city_parts()
bloei = Batch([foliage('Bloem '+h,h) for h in ('d8506a','f0b83c','f4ead2','9a62a8','e07f3f','4f7f3f','6f9f4c')])


iep, linde, wilg, kastanje, berk, beuk_ = (0,1,2,3), (1,2,3,4), (5,6,7,8), (0,1,10,3), (10,3,4,7), (11,11,12,13)


def twijg(p, w, h, tint, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*w*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(tint[1:] if u > .15 else tint[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*w*leaf
            s = (e-q).cross(up).normalized()*w*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*w*leaf
            crowns.face([q,m-s,e,m+s],wood.choice(tint[1:] if u > -.1 else tint[:2]))


def boom(x, d, h, spread=1., tint=linde, takken=20, n=11, leaf=.8):
    z = grond(d)
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(takken):
        t, a = (j+.5)/takken, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/takken)**.36
        twijg(xyz(*c),k*spread,k,tint,n,leaf)
    span.finish()


def treurwilg(x, d, h, lean=0.):
    """A weeping willow. The strands hang almost to the water."""
    z = grond(d)
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+lean*h*.5, d-.06*h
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


def riet(x, d, n, b, h=.55):
    """Reeds in the shallow water."""
    span = TreeSpan(x,d,grond(d),crowns,twigs)
    for _ in range(n):
        X, D, k = x+wood.gauss(0,b), d+wood.gauss(0,.5*b), h*wood.uniform(.6,1.15)
        q, a = xyz(X,D,grond(D)+peil-.05), wood.uniform(0,pi)
        s, tip = xyz(cos(a),sin(a),0)*.017, q+up*k+xyz(wood.uniform(-.2,.04),wood.uniform(-.06,.1),0)*k
        crowns.face([q-s,q+s,tip+s*.2,tip-s*.2],wood.choice((2,3,4,7)))
    span.finish()


def bos():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


def haag(punten, h=.3, b=.2, tint=(5,2,1,3), dicht=85):
    """A clipped hedge: small leaves on a dark core."""
    for (x0,d0),(x1,d1) in zip(punten,punten[1:]):
        L, a = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
        z = grond((d0+d1)/2)
        Vak(kern,x0,d0,z,a).block(L/2,0,.45*h,L,.84*b,.94*h,'Haag')
        for _ in range(round(L*dicht)):
            t, s = wood.random(), wood.choice((-1,0,0,1))
            w, y = (wood.uniform(-.5,.5)*b, h*wood.uniform(.92,1.06)) if s == 0 else (s*b*.46, h*wood.uniform(.08,.96))
            c = xyz(x0+(x1-x0)*t-sin(a)*w,d0+(d1-d0)*t+cos(a)*w,z+y)
            e = Vector([wood.uniform(-1,1) for _ in range(3)]).normalized()*wood.uniform(.04,.075)
            f = e.orthogonal().normalized()*e.length*.6
            crowns.face([c-e,c-f,c+e,c+f],wood.choice(tint))


def perk(x, d, a, b, n, kleuren, turn=0., z=.03):
    """A bed of flowers."""
    for _ in range(n):
        t, k = wood.uniform(0,2*pi), sqrt(wood.random())
        u, v = a*k*cos(t), b*k*sin(t)
        X, D = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
        q = xyz(X,D,grond(D)+z)
        h, w = wood.uniform(.07,.15), wood.uniform(.028,.045)
        e, f = xyz(cos(t),sin(t),0), xyz(-sin(t),cos(t),0)
        for i in range(2):
            s = (e if i else f)*w*1.5
            bloei.face([q-s*.4,q+s*.4,q+s+up*h*.8,q-s+up*h*.8],wood.choice((5,6)))
        top = q+up*h
        bloei.face([top-e*w-f*w*.3,top-f*w+e*.2*w,top+e*w+up*.4*w,top+f*w+up*.3*w],wood.choice(kleuren))



TULPEN = ((0,0,4),(1,1,1),(4,4,0),(2,2,2),(3,3,0))
for X,D,i in emmers:                      # tulips in the buckets
    perk(X,D,.085,.085,9,TULPEN[i],z=.12)
tuin = lambda u,v: hof.point(u,v)[:2]
for u0,u1,v0,v1 in ((-2.4,-.35,-2.5,-.85),(.35,2.4,-2.5,-.85),(-2.4,-.35,-.15,1.4),(.35,2.4,-.15,1.4)):      # four beds in the hofje, each with a hedge of box
    for a,b in (((u0,v0),(u1,v0)),((u0,v1),(u1,v1)),((u0,v0),(u0,v1)),((u1,v0),(u1,v1))):
        haag([tuin(*a),tuin(*b)],.17,.14,dicht=60)
    perk(*tuin((u0+u1)/2,(v0+v1)/2),.78,.5,70,((0,2),(1,4),(3,2),(0,1))[(u0 > 0)+2*(v0 > -1)],0.)
bos()
for x,d,h,t in ((*tuin(-1.5,.4),1.25,berk),(*tuin(1.6,-1.5),1.15,linde)):
    boom(x,d,h,1.,t,14,9)
bos()
for i,d0 in enumerate((-61.,-55.6,-50.,-44.2,-38.4)):                      # elms along the near quay
    boom(*oost.at(oost.bij(d=d0),.72)[:2],wood.uniform(2.3,2.7),.95,iep,32,14)
bos()
for x0 in (-5.2,-10.,-15.,-20.6,-26.):
    boom(*oost.at(oost.bij(x=x0),.72)[:2],wood.uniform(2.1,2.5),.95,iep,30,14)
bos()
for x,d,h,t in ((-6.8,-55.8,2.5,linde),(-7.2,-50.2,2.2,linde),(-11.,-56.6,2.,linde),(-15.4,-56.6,2.1,kastanje),(-19.4,-56.6,2.,linde),(-7.2,-43.4,1.9,berk),(-17.8,-36.6,2.6,kastanje),(-21.,-37.4,2.7,linde),(-12.8,-46.6,2.4,linde),(-17.4,-46.4,2.6,kastanje),(-21.,-47.,2.4,berk)):
    boom(x,d,h,1.,t,28,13)
bos()
for x,d,h,t in ((-12.4,-9.8,2.3,iep),(-14.8,-12.6,2.6,kastanje),(-18.6,-13.6,2.5,iep),(-22.4,-13.8,2.7,beuk_),(-26.,-13.4,2.6,iep),(-11.2,-6.,2.1,linde),(-26.4,-8.6,2.8,kastanje),(-10.6,-2.,1.8,iep),(-11.2,2.,1.5,linde),(-9.2,-5.2,1.7,berk),(-15.6,-9.4,2.1,linde),(-21.,-10.4,2.3,linde),
                (-25.8,1.4,2.8,iep),(-22.6,4.8,2.7,kastanje),(-21.4,7.6,2.4,iep),(-25.8,8.4,2.7,linde),(-11.9,4.9,1.3,berk),(-21.2,11.,2.3,iep),(-28.6,-3.,2.8,beuk_),(-20.2,12.4,2.1,linde)):
    boom(x,d,h,1.,t,27,13)
treurwilg(-10.9,-9.9,2.1,.25)
bos()
for x,d,h,t in ((-17.6,34.4,1.9,linde),(-20.6,38.2,2.,kastanje),(-23.8,39.4,1.8,linde),(-15.4,35.6,1.7,iep),(-26.6,43.,2.,linde),(-13.2,38.4,1.8,kastanje),(-18.6,41.,1.9,iep),(-12.6,30.4,1.6,linde),(-28.4,28.6,2.2,iep),(-26.2,24.4,2.2,linde)):
    boom(x,d,h,1.,t,18,10)
bos()
for x0,h in ((-8.4,1.6),(-3.9,1.6),(.3,1.55),(4.4,1.6),(8.9,1.65)):       # young elms on the Koudenhorn
    boom(*west.at(west.bij(x=x0),.62)[:2],h,.86,iep,22,11)
for d0 in (-10.,-16.6,-23.8,-31.,-38.,-45.,-52.):
    boom(*west.at(RB(d0),.75)[:2],wood.uniform(2.2,2.6),.98,iep,28,13)
bos()
for x,d,h,t in ((20.6,-7.4,2.4,linde),(20.8,-12.6,2.6,kastanje),(20.,-19.4,2.6,linde),(19.6,-26.4,2.5,iep),(19.2,-33.6,2.6,linde),(23.4,-3.4,2.3,iep),(18.9,-40.6,2.5,kastanje),(18.6,-47.,2.5,linde),(22.8,-9.6,2.6,linde),(22.4,-16.,2.7,iep),(15.2,.9,1.7,linde),(17.,2.9,1.6,linde),(14.8,3.4,1.7,iep)):
    boom(x,d,h,1.,t,26,13)
for d0,d1 in ((-13.4,-19.8),(-25.2,-32.2),(-37.6,-44.6),(-50.,-58.)):    # front gardens on the right bank
    haag([(20.1,d0),(20.1,d1)],.34,.24,dicht=50)
    haag([(20.1,d1),(23.6,d1)],.34,.24,dicht=50)
    perk(21.4,(d0+d1)/2,.9,1.6,46,(0,1,2,4),0.,.0)
for x0 in (21.4,25.6,29.6):
    boom(*west.at(west.bij(x=x0,vanaf=HOEK),.6)[:2],1.5,.85,iep,14,9)
bos()
for x,d,n,b in ((-13.2,-15.,60,.3),(-20.6,-16.7,70,.4),(-10.4,-12.6,40,.2)):
    riet(x,d,n,b)
bos()
kern.draw('Heggen',0,0,0)
bloei.flush('Terrace flowers')['breeze'] = .3


group('21  •  Mensen')
r = Random(1613)
wandel = []
p = city_parts()
for x0,n,kleur in ((-4.8,4,'c8392c'),(5.6,4,'2f6f8f')):                     # two terraces on the Koudenhorn
    for i in range(n):
        x, d, a = west.at(west.bij(x=x0)+1.05*i,1.75)
        parasol(p,x,d,.42,.72,'Zeil' if i%2 else kleur)
        tafel(p,x+.05,d-.08,a+r.uniform(-.4,.4),r.choice((1,2,2)))
for i in range(3):                                                         # and one under the mill
    x, d = MX-4.9+.95*i, MD-2.1-.2*(i%2)
    parasol(p,x,d,.42,.74,'Zeil' if i%2 else '2f5a45')
    tafel(p,x+.05,d-.08,r.uniform(-.4,.4),2)
for x,d,a in ((15.9,-.2,.5),(14.2,1.7,-.3),(17.2,1.2,.9)):              # the corner of the Nieuwe Gracht
    bankje(p,x,d,a)
for i in range(9):
    fiets(p,14.+.16*i,2.5-.03*i,pi/2+r.uniform(-.1,.1),.02)
wandel += [(14.9,-.6,.02,2),(16.2,.7,.02,3),(13.6,.9,.02,2),(15.4,1.9,.02,1)]
p.draw('Terrassen',0,0,0)
for n,oever,s0,s1,o0,o1 in ((40,oost,2.,oost.lengte-24.,.4,1.05),(16,oost,2.,oost.lengte-24.,2.6,3.),(26,west,west.bij(x=-9.),W1,.4,.9),(18,west,west.bij(x=-7.),W1,2.4,3.),(16,kaap,kaap.bij(x=-20.),kaap.bij(x=-7.,vanaf=kaap.bij(d=1.)),.4,.9),
                            (12,west,RB(-6.),west.lengte-30.,.4,1.),(8,west,NG0,NG1,.4,1.)):
    for _ in range(n):
        x, d, _a = oever.at(r.uniform(s0,s1),r.uniform(o0,o1))
        wandel.append((x,d,grond(d)+.03,r.choice((1,2,2,3))))
for _ in range(58):
    wandel.append((r.uniform(-7.6,-.4),r.choice((-49.4,-48.9,-54.8,-55.4,-44.8,-45.2,-60.4))+r.uniform(-.3,.3),.02,r.choice((1,2,2,3))))
for u,v,n in ((-.1,-1.6,2),(1.,-.5,1),(-1.6,-.5,2),(0.,1.7,1)):
    wandel.append((*tuin(u,v),.03,n))
for _ in range(12):
    wandel.append((r.uniform(-21.,-9.),r.choice((-52.4,-42.3)),.04,r.choice((1,2))))
for u in (-.4,.9):                                                         # on the gallery of the mill
    wandel.append((MX+2.5*MS*sin(u),MD-2.5*MS*cos(u),grond(MD)+4.4*MS,2 if u < 0 else 1))
strollers('Haarlemmers',9,wandel,zomer,.4)
p = city_parts()
for oever,s,o,k in ((oost,oost.bij(d=-57.4),1.6,1),(oost,oost.bij(d=-47.6),2.,-1),(oost,oost.bij(d=-42.),1.5,1),(oost,oost.bij(d=-34.6),2.,-1),(oost,oost.bij(x=-9.6),1.5,1),(oost,oost.bij(x=-16.),1.9,-1),
                    (west,west.bij(x=-2.),1.4,1),(west,west.bij(x=3.4),1.8,-1),(west,west.bij(x=8.),1.4,1),(west,west.bij(x=11.2),1.8,-1),(west,RB(-15.),1.6,1),(west,RB(-24.),1.9,-1)):
    x, d, a = oever.at(s,o)
    fiets(p,x,d,a+(0. if k > 0 else pi),grond(d)+.035,rijder=r.choice(zomer))
for u,v,k in ((-.9,.22,1),(.7,-.24,-1)):                                   # on the bridge
    x, d, z = brug.point(u,v,.33)
    fiets(p,x,d,brug.hoek+(0. if k > 0 else pi),z,rijder=r.choice(zomer))
for oever,s,n in ((oost,oost.bij(d=-52.6),14),(oost,oost.bij(d=-40.4),12),(west,west.bij(x=-1.8),9),(west,west.bij(x=9.8),9)):      # rows of parked bicycles
    for i in range(n):
        if r.random() < .88:
            x, d, a = oever.at(s+.15*i,.62)
            fiets(p,x,d,a+pi/2+r.uniform(-.1,.1),grond(d)+.035)
for x0,d0,n in ((-9.4,-52.6,10),(-14.2,-52.6,8)):
    for i in range(n):
        fiets(p,x0-.16*i,d0,pi/2+r.uniform(-.1,.1),.05)
for x,d,a in ((-11.4,-54.2,0.),(-16.6,-55.2,pi),(-19.6,-54.2,0.),(-12.6,-44.4,pi),(-18.4,-43.7,0.)):
    auto(p,x,d,a,z=.03)
for oever,o,s0,s1 in ((oost,2.28,oost.bij(x=-12.),oost.lengte-26.),(west,2.2,RB(-8.),west.lengte-34.)):
    for s in stappen(s0,s1,1.14):
        if r.random() < .55:
            x, d, a = oever.at(s,o)
            auto(p,x,d,a+(0. if r.random() < .5 else pi),z=.03)
for s in stappen(W0+1.,W1-1.,.8):
    if r.random() < .55:
        pot(p,*west.at(s,2.98)[:2],.02,r.uniform(1.,1.5))
p.draw('Fietsen en auto’s',0,0,0)
for i,(x,d,z,w,m) in enumerate(vlaggen):
    tricolour('Vlag %d'%(i+1),x,d,z,w,m,.3-.14*(i%3))


group('22  •  Licht')
p = city_parts()
for i,d0 in enumerate((-63.,-58.2,-53.,-47.4,-41.4,-35.8)):
    lantaarn(p,*oost.at(oost.bij(d=d0),.5)[:2],1.15,1.2)
for i,x0 in enumerate((-7.4,-12.4,-17.8,-23.)):
    lantaarn(p,*oost.at(oost.bij(x=x0),.5)[:2],1.15,1.2)
for i,x0 in enumerate((-10.2,-6.,-1.8,2.4,6.8,11.,13.)):
    lantaarn(p,*west.at(west.bij(x=x0),.42)[:2],1.,1.2)
for i,x0 in enumerate((-20.,-13.6,-7.6,-3.8,-.7)):
    lantaarn(p,*kaap.at(kaap.bij(x=x0),.5)[:2],1.05,1.1)
for i,d0 in enumerate((-9.,-18.6,-29.4,-40.)):
    lantaarn(p,*west.at(RB(d0),.5)[:2],1.15,1.2)
for x,d,k in ((-3.9,-49.8,1.4),(-3.4,-55.8,1.2),(-10.,-53.,1.1),(-16.,-53.,1.1),(-11.6,-42.6,1.),(-20.,-42.6,1.),(-11.3,-36.7,.9),(-15.4,-7.6,1.),(-6.4,-50.6,1.2),(-1.2,-49.4,1.2),(-6.2,-56.4,1.2),(-7.2,-45.2,1.1),(-19.4,-34.,1.),(15.4,2.2,1.2),(-9.6,1.4,1.)):
    lantaarn(p,x,d,1.1,k)
p.draw('Lantaarns',0,0,0)
for (x,d,z),k in lichten:
    # The lantern glass shows in the water, not the light source inside it.
    lamp('Haarlem • licht',xyz(x,d,z),40.*k,.1,'ffc47c').visible_glossy = False
for (x,d,z),(X,D,Z),k in (((3.4,-9.4,2.6),(MX,MD,4.6),330.),((-6.8,-7.3,.9),(MX,MD,3.),120.),((-3.,-12.4,3.2),(MX+.4,MD-1.,8.),330.),((-6.4,3.4,1.4),(-9.6,10.6,1.4),120.),
                          ((3.6,-1.4,.6),(2.4,8.,1.4),120.),((9.4,-3.4,.6),(10.,4.4,1.2),130.)):
    lamp('Schijnwerper',xyz(x,d,z),k,.5,'ffe2ba',xyz(X,D,Z)).visible_glossy = False


# The ground and the water come last: the quays and the wakes are known now.
bodem()
erf.draw('Road bed • paden',0,0,0)
zerk.draw('Quay coping',0,0,0)
wand.draw('Kaaimuren',0,0,0)
water_leggen()
