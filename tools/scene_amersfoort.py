"""Amersfoort. The Koppelpoort across the Eem, looking south-south-east (160 degrees) from above the old harbour.

Seen from there, some 255 m north-north-west of the gate, the order from left to right is: Kamperbinnenpoort (126 degrees), Sint-Joriskerk (139),
Koppelpoort (160), Onze-Lieve-Vrouwetoren (162), Eemhuis (204, as near as the gate) and the central station (220, left out). The angles are pressed
together, and the tower stands a little further to the right than it should, so that its outline stays clear of the gate. It is freestanding: its church
blew up in 1787. The churches show their north side. On the horizon lie the flat Gelderse Vallei on the left and the wooded ridge of the Utrecht hills
on the right. From the research notes: land gate and water gate in one, two round towers with steep pointed caps of slate, one arch over the water, a
projecting timber gallery, brick, the wheel house above the Eem. Not checked: which side the land gate stands on (drawn on the right, the west bank),
all sizes, the shape of the roofs and the church, the crown of the tower, the front of the Eemhuis. The drawbridge, the basin with its quays, the
houses, the ships, the boatyard on the left bank and the market are invented.
"""
from bisect import bisect_right
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 12., 190., 3.8
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from civic import lathe, polygon, rings, strollers, tricolour
from dutch_gables import gabled_roof
from hillside import TreeSpan, color, foliage, key, moments

lot, peil = Random(1425), -.75            # the year in which the gate was finished. The water lies this far below the quays
lens = bd.Lens()
grond = lens.recede(8.,0.,176.,.437)      # one ground from the harbour to the horizon

for name,tone,shade in (
        ('Wit','f4f0e5','dad4c6'), ('Creme','e9ddc3','ccbe9e'), ('Klinkers','a3887a','7c6456'), ('Kinderkopjes','99928a','6f6a66'), ('Kade','b0a698','8a8279'),
        ('Stoep','c6beb2','a29a8f'), ('Arduin','9fa2a2','777b7e'), ('Gras','7c9c4c','547236'), ('Vlonder','a58a66','77603f'), ('Grind','cdbd9d','a99a7d'),
        ('Plein','b9ad9d','938777'), ('Natuursteen','d5cab3','ada082'), ('Hardsteen','a9aca8','7f8584'), ('Kerksteen','bfb29a','978a71'),
        ('Kerksteen licht','ddd2ba','bbae92'), ('Beton','cfcabf','aaa499'), ('Glazuursteen','6f6a68','4f4b4b')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade in (('Baksteen','a5533b','773728'), ('Baksteen donker','7c4133','552b24'), ('Baksteen licht','bb7a57','8f543c'), ('Baksteen bruin','8a624c','634333'),
                        ('Baksteen geel','cba87a','a18355'), ('Kaaimuur','8a6152','624339'), ('Poortsteen','9d6049','6e402f'), ('Torensteen','a1745a','785240')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade,course in (('Leien','4f5b6b','333f4d',.115), ('Leien oud','616b77','434d59',.115), ('Lood','76818b','525d68',.3), ('Eikplank','a5835f','7b5d41',.3), ('Eikplank licht','b7966f','8c6c4c',.3)):
    city_bond(surface(name,tone,.6,texture=(shade,(1.2,1.4,2.1),.02)),course=course)
for name,tone,shade in (('Pannen','c05c3a','8c402a'), ('Pannen donker','8f4a38','643226'), ('Pannen zwart','55565d','383a41'), ('Pannen oud','ab674a','774435')):
    city_pantiles(name,tone,shade,rib=.13,course=.1)
for name,tone,rough,metal in (
        ('Gietijzer','2c3536',.45,.35), ('Rood','c4362a',.5,0.), ('Rubber','26282b',.8,0.), ('Eik','7a5638',.6,0.), ('Balk','5a3f2c',.7,0.), ('Mast','a9743f',.45,0.),
        ('Teer','2a2b30',.5,.05), ('Zink','9aa3a8',.45,.2), ('Haag','4f6f3a',.9,0.), ('Zeil','fbf3e0',.7,0.), ('Tanzeil','8c4c34',.75,0.), ('Scheepsgroen','2f5a45',.45,.05),
        ('Scheepsrood','8f2f28',.45,.05), ('Scheepsblauw','2b4b70',.45,.05), ('Scheepsgrijs','6f7b84',.45,.05), ('Mosterd','e0ab3e',.5,0.),
        ('Goud','f0bd55',.3,.7), ('Antraciet','3c4249',.5,.1), ('Galmgat','3d4048',.8,0.), ('Schietgat','2b2422',.9,0.), ('Brugwit','f8f6ef',.45,0.),
        ('Metaal','b4bcc4',.34,.5), ('Metaal licht','d2d8dc',.34,.45), ('Algen','5d5a3e',.7,0.), ('Lelieblad','55803f',.45,0.)):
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
gloed('Poortlicht','ffa552','3b2d27',day=.02,evening=.34,dusk=.85,night=1.1,dawn=.25)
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


group('09  •  Eem')
GX, GD, GT = -1.7, .4, .1                 # the Koppelpoort: middle of the arch, its front, and how far that looks to the right of the viewer
GAT, DIEP = 2.1, 3.9                      # half the width of the arch, and the depth of the water gate
plek = lambda u, v=0.: Vak(None,GX,GD,0.,GT).point(u,v)[:2]
ACHTER = 19.                              # the canal behind the gate ends here
gang = [plek(u,v) for u,v in ((-GAT,.3),(-GAT,ACHTER),(GAT,ACHTER),(GAT,.3))]
oost = Oever([(-7.9,-92.),(-7.3,-64.),(-6.9,-50.),(-6.55,-40.),(-6.45,-34.),(-6.8,-28.),(-7.6,-22.),(-8.,-16.),(-8.1,-10.),(-7.9,-5.8),(-7.2,-3.),(-6.2,-1.2),plek(-3.2,.3)])
west = Oever([plek(3.2,.3),(2.7,-.7),(4.2,-2.3),(5.9,-4.4),(6.9,-7.8),(7.3,-13.),(7.1,-18.6),(6.2,-23.6),(4.6,-27.8),(2.2,-30.6),(-.2,-32.),(-1.7,-33.6),(-2.3,-36.4),(-2.4,-41.),
              (-2.5,-50.),(-2.6,-64.),(-2.8,-92.)])
omtrek = [*oost.punten,*gang,*west.punten]


def nat(X, D, rand):
    """Which of the points lie within an outline."""
    binnen = np.zeros(X.shape,bool)
    for (x,d),(p,q) in zip(rand,rand[1:]+rand[:1]):
        if d != q:
            binnen ^= ((D < d) != (D < q)) & (X < (p-x)*(D-d)/(q-d)+x)
    return binnen


VAART = []                                # moving boats: bow, course, length, half width and strength of the wake
ZON = 4.7                                 # the evening sun stands this far to the right in the frame, the dawn sun to the left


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
    stap = .2
    xs, ds = np.arange(-10.,9.,stap), np.arange(-86.,20.,stap)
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
    ob = mesh('Eem',points,back.reshape(-1,4).tolist(),'Fjord',True)
    u = x*distance/(distance*cos(tilt)**2+d*cos(tilt)+(distance*sin(tilt)+target-peil)*sin(tilt))
    licht = lambda plaats: np.exp(-((u-plaats)/(.9+.03*np.maximum(0.,-d)))**2)*np.clip((d+60.)/40.,0.,1.)
    for label,waarde in (('Schuim',F),('Avond',licht(ZON)),('Ochtend',licht(-ZON)*np.clip((-d-10.)/12.,0.,1.))):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',waarde.astype(np.float32))


nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .016
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .08
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('24414a'), color('55808c')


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
STADSVOET = 9.                            # the streets of the town begin at this depth


def bodem():
    """The land from the shores to the streets of the town, cut along the quays."""
    from mathutils.geometry import delaunay_2d_cdt
    punten = [Vector(p) for p in omtrek]
    randen = [(i,(i+1)%len(punten)) for i in range(len(punten))]
    for j,d in enumerate(np.arange(-86.,23.,1.6)):
        punten.extend(Vector((x+.8*(j%2),d)) for x in np.arange(-42.,42.,1.6))
    vs, _, fs, *_ = delaunay_2d_cdt(punten,randen,[],0,1e-4)
    P = np.array([v[:] for v in vs])
    x, d = P[np.array(fs)].mean(1).T
    goed = ~nat(x,d,omtrek) & (np.abs(x) < 41.) & (d > -85.) & (d < np.where(np.abs(x-GX+.1*d) < 5.6,ACHTER+2.,STADSVOET+4.))
    p = city_parts()
    for f in np.array(fs)[goed]:
        a, b = P[f].mean(0)
        p.face([(float(u),float(v),grond(float(v))) for u,v in P[f]],bedekking(a,b))
    p.draw('Road bed',0,0,0)


def bedekking(x, d):
    """Clinkers on the quays and squares, lawns and gardens behind them."""
    l, r = float(oost.ver(x,d)), float(west.ver(x,d))
    if d > .6:
        return 'Kinderkopjes' if 2. < x < 8. or x > 11. else 'Gras'
    if x < -5.:
        return 'Klinkers' if l < 4.4 and d < -5. or -31.4 < d < -15. or d < -60.6 else 'Gras'
    if x > 2. and d > -16.:
        return 'Kinderkopjes' if x < 9.2 else 'Plein'
    return 'Klinkers' if r < 4.6 or x < 9.5 or d < -46. else 'Gras'


for oever in (oost,west):                 # the quay walls and their coping
    ss = stappen(0.,oever.lengte,.8)
    for a,b in zip(ss,ss[1:]):
        (x,d,_), (X,D,_), (p,q,_), (P,Q,_) = oever.at(a), oever.at(b), oever.at(a,-.05), oever.at(b,-.05)
        for face,m in (([(x,d,peil-.45),(X,D,peil-.45),(X,D,-.05),(x,d,-.05)],'Kaaimuur'),([(p,q,-.07),(P,Q,-.07),(P,Q,.035),(p,q,.035)],'Arduin')):
            (wand if m == 'Kaaimuur' else zerk).face([(u,v,grond(v)+w) for u,v,w in face],m)
    strook(zerk,oever,0.,oever.lengte,-.05,.28,'Arduin',.035,.8)


group('10  •  Onderdelen')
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
        f.block(0,-uit,.05-.003*(k%2),span+.03,.05,.1,'Arduin')
        for i in range(1,round(h/.2)) if spek else ():
            f.block(0,-uit,i*.2+.01,span+.012,.012,.034,'Natuursteen')
        for j in range(lagen):
            if band and j:
                f.block(0,-uit,(j-.02)*s-.003*(k%2),span+.022,.03,.045,band)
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


lichten, vlaggen = [], []


def lantaarn(p, x, d, h=1.1, watt=0., z=None):
    """A lamp post with a lantern on top."""
    z = grond(d) if z is None else z
    p.vertical(x,d,z,z+.14,.045,'Gietijzer',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.019,'Gietijzer',n=5)
    lathe(p,x,d,[(z+h,.032),(z+h+.12,.058)],'opal',4,pi/4)
    lathe(p,x,d,[(z+h+.12,.074),(z+h+.18,.012)],'Gietijzer',4,pi/4)
    if watt:
        lichten.append(((x,d,z+h-.08),watt))


group('11  •  Koppelpoort')
TU, TV, TR = 3.2, .1, 1.28                # the round towers: place along the front and behind it, radius
GEBOORTE, KRUIN = .25, 1.7                # springing line and crown of the arch
DAKVOET, NOK, GOOT, SPITS = 4.76, 6.72, 4.72, 8.2       # eaves and ridge of the wheel house, eaves and tip of the towers
poort = lambda p, u=0., v=0., w=0., turn=0.: Vak(Vak(p,GX,GD,0.,GT),u,v,w,turn)


def doorgang(q, boog, voet, y0, y1, b, top, m, gewelf='Baksteen donker'):
    """A wall y1-y0 thick with an arched passage. boog runs from the right jamb over the crown to the left one, b is half the width of the wall."""
    a0 = boog[0][0]
    for v,s in ((y0,1),(y1,-1)):
        for t in (-1,1):
            q.face([(a,v,z) for a,z in ((t*a0,voet),(t*b,voet),(t*b,top),(t*a0,top))][::t*s],m)
        for (a,z),(c,e) in zip(boog,boog[1:]):
            q.face([(c,v,e),(a,v,z),(a,v,top),(c,v,top)][::s],m)
    for t in (-1,1):
        q.face([(t*b,y0,voet),(t*b,y1,voet),(t*b,y1,top),(t*b,y0,top)][::t],m)
    for (a,z),(c,e) in zip([(a0,voet)]+boog,boog+[(-a0,voet)]):
        q.face([(a,y0,z),(c,y0,e),(c,y1,e),(a,y1,z)],gewelf)


def boogstenen(q, boog, y, dik, n, m, licht, uit=.05, om=3):
    """Wedge stones around an arch, every third one of stone."""
    weg = [0.]
    for (a,z),(c,e) in zip(boog,boog[1:]):
        weg.append(weg[-1]+hypot(c-a,e-z))

    def op(s):
        i = min(max(bisect_right(weg,s)-1,0),len(boog)-2)
        t = (s-weg[i])/(weg[i+1]-weg[i])
        (a,z), (c,e) = boog[i:i+2]
        l = hypot(c-a,e-z)
        return a+(c-a)*t, z+(e-z)*t, (e-z)/l, (a-c)/l
    for i in range(n):
        (a,z,p,r), (c,e,P,R) = op(weg[-1]*(i+.03)/n), op(weg[-1]*(i+.97)/n)
        k = dik+(.07 if i%om == n//2%om else 0.)
        polygon(q,[(a,z),(a+p*k,z+r*k),(c+P*k,e+R*k),(c,e)],y-uit,uit+.06,licht if i%om == n//2%om else m)


def kap(q, r, z, top, m='Leien', n=36, bol=.08):
    """A steep pointed cap that flares at the eaves, with a ball and a vane."""
    lathe(q,0,0,[(z,r),(z+.05,r+.01),(z+.05+.13*r,.87*r),(z+.05+.4*r,.72*r),(top,.045)],m,n)
    lathe(q,0,0,[(top-.12,.07),(top+.02,.05),(top+.05,.02)],'Lood',8)
    lathe(q,0,0,[(top+.05,.01),(top+.05+.4*bol,.8*bol),(top+.05+bol,bol),(top+.05+1.6*bol,.8*bol),(top+.05+2*bol,.01)],'Goud',10)
    q.vertical(0,0,top+2*bol,top+.52+bol,.014,'Goud',n=4)
    q.block(.09,0,top+.42+bol,.22,.016,.1,'Goud')


def ronde_toren(p, u):
    """A round tower at the water, brick under a cap of slate."""
    t = poort(p,u,TV)
    lathe(t,0,0,[(peil-.5,TR+.15),(peil+.5,TR+.04),(.1,TR)],'Poortsteen',40)
    lathe(t,0,0,[(peil-.3,TR+.137),(peil+.13,TR+.103)],'Algen',40,caps=False)
    lathe(t,0,0,[(.1,TR),(GOOT-.36,TR),(GOOT-.27,TR+.1),(GOOT-.02,TR+.1)],'Poortsteen',40)
    for z,h,uit in ((.08,.09,.035),(2.32,.07,.03),(GOOT-.07,.07,.13)):
        lathe(t,0,0,[(z,TR+uit),(z+h,TR+uit)],'Natuursteen',40)
    for k in range(30):                                                    # corbels under the eaves
        Vak(t,0,0,0,2*pi*(k+.5)/30).block(0,-TR-.05,GOOT-.45,.1,.12,.2,'Baksteen donker')
    for z,hoeken in ((.78,(-.95,.1,.95)),(2.78,(-1.25,-.42,.42,1.25))):
        for a in hoeken:
            f = Vak(t,0,0,0,a)
            f.block(0,-TR-.004,z+.3,.32,.05,.72,'Natuursteen')
            if z < 2.:
                vlak(f,-.045,.045,z+.06,z+.56,-TR-.034,'Schietgat')
                vlak(f,-.1,.1,z+.28,z+.36,-TR-.036,'Schietgat')
            else:
                vlak(f,-.1,.1,z+.05,z+.55,-TR-.034,'Poortlicht')
                f.block(.012,-TR-.034,z+.3,.02,.02,.5,'Eik')
    kap(t,TR+.27,GOOT,SPITS)


def luik(f, u, y, z, w, h):
    """A shutter in the red and white of the town, parted along the diagonal."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h)],'Rood')
    f.face([(u-w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],'Wit')


def galerij(q):
    """The timber gallery that projects in front of the wheel house: boards on beams and brackets, a row of hatches, a roof of slate."""
    y, z0, z1, b = -1.02, 2.5, 3.98, 2.6
    q.block(0,y/2+.02,z0-.07,2*b,-y+.06,.14,'Balk')
    q.block(0,y+.1,(z0+z1)/2,2*b,.06,z1-z0-.01,'Balk')
    n = 26
    for i in range(n):
        u = ((i+.5)/n-.5)*2*b
        q.block(u,y+.03+.012*(i%2),(z0+z1)/2,2*b/n-.014,.05,z1-z0,('Eikplank','Eikplank licht','Eikplank')[i%3])
    for z,h in ((z0+.05,.15),(z1-.06,.12),(z0+.42,.07)):
        q.block(0,y-.025,z,2*b,.08,h,'Balk')
    for i in range(6):                                                     # posts, each on a bracket that rests on the wall
        u = (i/5-.5)*(2*b-.42)
        q.block(u,y-.028,(z0+z1)/2,.11,.09,z1-z0-.02,'Balk')
        q.block(u,-.05,2.16,.13,.1,.54,'Balk')
        q.tube((u,-.06,1.96),(u,y+.1,z0-.12),.065,'Balk',n=4)
        q.block(u,y/2-.05,z0-.17,.11,-y+.1,.1,'Balk')
    for i in range(5):
        u, z, w, h = ((i+.5)/5-.5)*(2*b-.42), z0+.6, .3, .56
        q.block(u,y-.012,z+h/2,w+.08,.05,h+.08,'Balk')
        vlak(q,u-w/2,u+w/2,z,z+h,y-.046,'Poortlicht')
        q.block(u+.01,y-.05,z+h/2,.018,.012,h,'Balk')
        for t in (-1,1):
            luik(q,u+t*(w/2+.115),y-.045,z-.01,.19,h+.02)
    r0, r1, k = y-.18, .02, .62                                            # its roof leans against the wall below the eaves
    hoog = lambda v, e=0.: z1+.02+(v-r0)*k+e
    q.face([(-b-.02,r0,hoog(r0,.05)),(b+.02,r0,hoog(r0,.05)),(b+.02,r1,hoog(r1,.05)),(-b-.02,r1,hoog(r1,.05))],'Leien oud')
    q.face([(-b-.02,r0,hoog(r0)),(b+.02,r0,hoog(r0)),(b+.02,r0,hoog(r0,.05)),(-b-.02,r0,hoog(r0,.05))],'Lood')
    q.face([(-b,r0+.01,hoog(r0+.01)),(-b,0.,hoog(0.)),(b,0.,hoog(0.)),(b,r0+.01,hoog(r0+.01))],'Balk')


def waterpoort(p):
    """The wheel house over the Eem: one broad arch, the gallery and a hipped roof between the towers."""
    q, B = poort(p), TU-.18
    boog = [(GAT*cos(pi*i/28),GEBOORTE+(KRUIN-GEBOORTE)*sin(pi*i/28)) for i in range(29)]
    doorgang(q,boog,peil-.5,0.,DIEP,B,DAKVOET,'Poortsteen')
    boogstenen(q,boog,0.,.27,33,'Baksteen donker','Natuursteen')
    # The low ribs inside the barrel vault pick up light from the two side lamps.
    for v in (.43,DIEP-.45):
        for (a,z),(b,h) in zip(boog,boog[1:]):
            q.tube((a,v,z),(b,v,h),.085,'Poortsteen',n=6)
    for t in (-1,1):                                                       # stone at the waterline of the piers
        q.block(t*(GAT-.02),DIEP/2,peil+.05,.09,DIEP+.06,.5,'Hardsteen')
        u = t*(GAT-.42)
        q.tube((u,.5,.18),(u,.5,1.16),.023,'Gietijzer',n=5)
        lathe(q,u,.5,[(.07,.065),(.12,.1),(.29,.115)],'Lichtraam',6)
        lathe(q,u,.5,[(.29,.15),(.39,.04)],'Gietijzer',6)
        lichten.append((q.point(u-t*.16,.46,.16),.68))
    a, c = B+.13, DIEP/2+.13
    r = Vak(q,0.,DIEP/2)
    r.block(0,0,DAKVOET+.02,2*a-.06,2*c-.06,.1,'Baksteen donker')
    voet = [(-a,-c),(a,-c),(a,c),(-a,c)]
    rings(r,[[(u,v,DAKVOET+.07) for u,v in voet],[(u,v,DAKVOET+.12) for u,v in voet],
             [(s*1.6,t*.05,NOK) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],'Leien oud')
    r.tube((-1.62,0,NOK),(1.62,0,NOK),.055,'Lood',n=6)
    for s in (-1,1):
        lathe(r,s*1.6,0,[(NOK,.03),(NOK+.16,.08),(NOK+.24,.03),(NOK+.5,.008)],'Lood',8)
    k = (NOK-DAKVOET-.12)/(c-.05)
    for u in (-.95,.95):                                                   # two boarded dormers
        v, h = -c+.62, DAKVOET+.12+.62*k
        r.block(u,v+.22,h+.2,.46,.44,.44,'Eikplank')
        vlak(r,u-.13,u+.13,h+.06,h+.36,v-.012,'Poortlicht')
        for t in (-1,1):
            r.face([(u+t*.31,v-.08,h+.36),(u,v-.08,h+.72),(u,v+.75,h+.72),(u+t*.31,v+.75,h+.36)][::-t],'Leien')
        r.face([(u-.23,v-.004,h+.42),(u+.23,v-.004,h+.42),(u,v-.004,h+.68)],'Eikplank licht')
    schouw(r,1.3,.55,NOK-1.1,NOK+.32,.22)


def wapen(f, u, y, z, w):
    """The arms of the town: a red cross on white."""
    schild = [(-.5,1.),(-.5,.42),(-.36,.14),(0.,-.08),(.36,.14),(.5,.42),(.5,1.)]
    f.block(u,y-.02,z+.5*w,1.5*w,.06,1.5*w,'Natuursteen')
    polygon(f,[(u+a*w,z+b*w) for a,b in schild],y-.09,.04,'Wit')
    vlak(f,u-.1*w,u+.1*w,z-.03*w,z+w,y-.097,'Rood')
    vlak(f,u-.5*w,u+.5*w,z+.5*w,z+.7*w,y-.099,'Rood')


def landpoort(p):
    """The gate for the street beside the water gate: a pointed arch between two slim turrets."""
    q, W, D, H = poort(p,6.12,.35), 1.42, 3.9, 3.45
    boog = spits(1.34,1.86,8)[1:]
    doorgang(q,boog[1:],-.3,0.,D,W,H,'Poortsteen')
    boogstenen(q,boog[1:],0.,.2,19,'Baksteen donker','Natuursteen',.045)
    for i in range(5):                                                     # blocks along the jambs
        for t in (-1,1):
            q.block(t*(.77+.04*(i%2)),-.005,.1+.15*i,.2+.08*(i%2),.07,.135,'Natuursteen')
    q.block(0,-.02,2.2,2*W-.5,.1,.07,'Natuursteen')
    q.block(0,D/2,H,2*W+.14,D+.14,.1,'Natuursteen')
    for t in (-1,1):
        q.block(t*.72,-.01,2.72,.36,.05,.56,'Natuursteen')
        vlak(q,t*.72-.12,t*.72+.12,2.5,2.94,-.042,'Poortlicht')
        q.block(t*.72+.014,-.045,2.72,.022,.02,.44,'Eik')
        for s in (-1,1):
            luik(q,t*.72+s*.265,-.05,2.48,.15,.48)
    wapen(q,0.,-.01,2.5,.36)
    r = Vak(q,0.,D/2)
    a, c = W+.13, D/2+.13
    rings(r,[[(u,v,H+.05) for u,v in ((-a,-c),(a,-c),(a,c),(-a,c))],[(u,v,H+.1) for u,v in ((-a,-c),(a,-c),(a,c),(-a,c))],
             [(s*.05,t*.95,5.65) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],'Leien oud')
    r.tube((0,-.97,5.65),(0,.97,5.65),.05,'Lood',n=6)
    for t in (-1,1):
        lathe(r,0,t*.95,[(5.65,.03),(5.79,.07),(5.86,.03),(6.08,.008)],'Lood',8)
    for t in (-1,1):                                                       # the turrets
        s = Vak(q,t*W,-.04)
        lathe(s,0,0,[(-.3,.47),(.1,.44),(.16,.4),(3.62,.4),(3.7,.47),(3.86,.47)],'Poortsteen',8,pi/8)
        for z in (2.17,3.8):
            lathe(s,0,0,[(z,.43 if z < 3. else .5),(z+.07,.43 if z < 3. else .5)],'Natuursteen',8,pi/8)
        for a_ in (-pi/4,0.,pi/4):
            f = Vak(s,0,0,0,a_)
            for z in (1.1,2.75):
                f.block(0,-.372,z+.2,.17,.03,.5,'Natuursteen')
                vlak(f,-.035,.035,z+.03,z+.38,-.392,'Schietgat' if z < 2. else 'Poortlicht')
        kap(s,.58,3.87,6.05,'Leien',16,.055)


def stadsmuur(p, u0, u1, h, eind):
    """A stub of the town wall with battlements, broken off in steps at one end."""
    v, dik, L = .95, .56, abs(u1-u0)
    t = 1 if u1 > u0 else -1
    q = poort(p,u0,v)
    q.block(t*L/2,0,h/2-.3,L,dik,h+.6,'Poortsteen')
    q.block(t*L/2,0,.12,L+.02,dik+.1,.12,'Hardsteen')
    q.block(t*(L/2-.02),0,h+.03,L-.04,dik+.12,.08,'Natuursteen')
    n = round(L/.78)
    for i in range(n):
        u = t*(i+.5)*L/n
        q.block(u,-.16,h+.3,.44,.2,.46,'Poortsteen')
        q.block(u,-.16,h+.55,.5,.26,.05,'Natuursteen')
        if i%2 == 0:
            f = Vak(q,u,0.)
            f.block(0,-dik/2,h*.5,.26,.05,.62,'Natuursteen')
            vlak(f,-.035,.035,h*.5-.24,h*.5+.24,-dik/2-.03,'Schietgat')
        else:
            q.block(u,-dik/2-.09,h*.36-.1,.3,.2,h*.72+.2,'Poortsteen')
            q.face([(u-.15,-dik/2-.19,h*.72),(u+.15,-dik/2-.19,h*.72),(u+.15,-dik/2,h*.72+.2),(u-.15,-dik/2,h*.72+.2)],'Natuursteen')
    for i in range(eind):                                                  # the ruined end
        k = h*(1-(i+1)/(eind+1))
        q.block(t*(L+.19+.38*i),0,k/2-.3,.38,dik-.03*(i+1),k+.6,'Poortsteen')


p = city_parts()
ronde_toren(p,-TU)
ronde_toren(p,TU)
p.draw('Koppelpoort • torens',0,0,0)
p = city_parts()
waterpoort(p)
galerij(poort(p))
p.draw('Koppelpoort • waterpoort',0,0,0)
p = city_parts()
landpoort(p)
stadsmuur(p,-4.3,-9.9,1.95,3)
stadsmuur(p,7.75,10.6,1.75,3)
p.draw('Koppelpoort • landpoort en muur',0,0,0)
for t in (-1,1):                                                           # the quays along the canal behind the gate
    vs = stappen(DIEP,ACHTER,1.1)
    for a,b in zip(vs,vs[1:]):
        q = [plek(t*u,v) for u,v in ((GAT,a),(GAT,b),(GAT+.45,b),(GAT+.45,a))]
        hoog = lambda i, w: (*q[i],grond(q[i][1])+w)
        wand.face([hoog(0,peil-.45),hoog(1,peil-.45),hoog(1,.04),hoog(0,.04)][::-t],'Kaaimuur')
        zerk.face([hoog(i,.04) for i in (0,3,2,1)][::t],'Arduin')


group('12  •  Torens van de stad')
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


def lange_jan():
    """The Onze-Lieve-Vrouwetoren, 98 m: two square stages of brick and stone, an open octagon and a crown of slate and lead. In tens of metres."""
    b, m, licht = city_parts(), 'Torensteen', 'Kerksteen licht'
    for i,(z0,z1,w) in enumerate(((-.6,2.95,1.3),(2.95,5.15,1.16))):
        b.block(0,0,(z0+z1)/2,w,w,z1-z0,m)
        for s in (-1,1):
            for t in (-1,1):                                               # a pair of buttresses on every corner
                b.block(s*(w/2-.1),t*(w/2+.045),(z0+z1)/2-.06,.2,.17,z1-z0-.12,licht)
                b.block(s*(w/2+.045),t*(w/2-.1),(z0+z1)/2-.06,.17,.2,z1-z0-.12,licht)
        b.block(0,0,z1,w+.22,w+.22,.09,licht)
        for z in ((.95,1.95) if i == 0 else (4.02,)):
            b.block(0,0,z,w+.05,w+.05,.05,licht)
        for k in (0,1,3):
            f = Vak(b,0,0,0,k*pi/2)
            if i == 0:
                if k == 0:
                    galm(f,0,-w/2,-.02,.44,.7,'Eik',licht)
                for z,h in ((1.04,.82),(2.04,.82)):
                    for u in (-.22,.22):
                        galm(f,u,-w/2,z,.3,h,'Kerkraam' if z > 2. else 'Galmgat',licht,1)
            else:
                for u in (-.21,.21):
                    galm(f,u,-w/2,3.12,.28,.82,m,licht,1)
                    galm(f,u,-w/2,4.1,.28,.94,'Galmgat',licht,1)
    for i in range(7):                                                     # the parapet around the first gallery
        for s in (-1,1):
            b.block((i/6-.5)*1.24,s*.62,5.27,.07,.05,.16,licht)
            b.block(s*.62,(i/6-.5)*1.24,5.27,.05,.07,.16,licht)
    b.block(0,-.62,5.36,1.3,.07,.04,licht)
    b.block(.62,0,5.36,.07,1.17,.04,licht)
    b.block(-.62,0,5.36,.07,1.17,.04,licht)
    for s in (-1,1):
        for t in (-1,1):
            lathe(b,s*.62,t*.62,[(5.2,.1),(5.62,.1),(5.66,.13),(6.1,.008)],licht,4,pi/4)
            b.tube((s*.56,t*.56,5.5),(s*.36,t*.36,5.98),.035,licht,n=4)
    r = .52
    lathe(b,0,0,[(5.1,r),(5.42,r)],licht,8,pi/8)
    achtkant(b,5.4,6.95,r,licht,.075,.5)
    for k in range(8):
        f = Vak(b,0,0,0,k*pi/4)
        f.block(0,-r*cos(pi/8),6.,.03,.04,1.2,licht)
        f.block(0,-r*cos(pi/8),6.12,2*r*sin(pi/8),.04,.05,licht)
    pinakels(b,r+.04,7.02,.42,licht)
    # The crown: a slate bell, an open lantern, a small bulb and the vane.
    lathe(b,0,0,[(6.98,r-.04),(7.12,.42),(7.26,.4),(7.42,.46),(7.62,.52),(7.82,.5),(8.02,.38),(8.18,.25),(8.28,.2)],'Leien',16)
    for k in range(8):
        a = k*pi/4+pi/8
        w = [(7.26,.4),(7.42,.46),(7.62,.52),(7.82,.5),(8.02,.38),(8.18,.25)]
        for (z,m0),(Z,M0) in zip(w,w[1:]):
            b.tube((m0*cos(a),m0*sin(a),z),(M0*cos(a),M0*sin(a),Z),.02,'Lood',n=3)
    achtkant(b,8.26,8.78,.17,'Lood',.034,.3,'Lichtraam')
    lathe(b,0,0,[(8.84,.24),(8.9,.25),(8.98,.15),(9.04,.14),(9.12,.19),(9.2,.18),(9.3,.08),(9.4,.045),(9.83,.012)],'Lood',10)
    lathe(b,0,0,[(9.5,.01),(9.555,.065),(9.61,.01)],'Goud',8)
    b.block(.09,0,9.76,.22,.018,.1,'Goud')
    return b


def sint_joris():
    """The Sint-Joriskerk, a hall church of three equal vessels with its square west tower half inside. v runs to the choir, the north side is -u."""
    b, m, licht = city_parts(), 'Baksteen bruin', 'Natuursteen'
    for u,kanten in ((-1.14,(-1,)),(0.,()),(1.14,())):
        q = Vak(b,u)
        beuk(q,.35,5.2,1.16,1.62,1.02,6,m,licht,'Leien oud',kanten)
        lathe(q,0,5.2,[(-.2,.58),(1.62,.58),(1.65,.63),(1.7,.63),(2.64,.02)],m,8,pi/8)
        lathe(q,0,5.2,[(1.66,.65),(2.68,.02)],'Leien oud',8,pi/8)
        for k in (-2,-3,-4) if u < 0 else (-3,-4):
            galm(Vak(q,0,5.2,0,k*pi/4),0,-.58*cos(pi/8),.45,.24,1.,'Kerkraam',licht)
        f = Vak(q,0,.35)                                                   # the west gable of each vessel
        if u:
            galm(f,0,0.,.5,.42,1.25,'Kerkraam',licht,1)
    b.block(0,.2,1.7,1.1,1.1,3.8,m)
    for s in (-1,1):
        for t in (-1,1):
            b.block(s*.5,.2+t*.5,1.62,.2,.2,3.64,licht)
    for z in (1.9,2.75):
        b.block(0,.2,z,1.18,1.18,.06,licht)
    b.block(0,.2,3.6,1.26,1.26,.1,licht)
    for k in range(4):
        f = Vak(b,0,.2,0,k*pi/2)
        for u in (-.22,.22):
            galm(f,u,-.55,2.86,.26,.62,'Galmgat',licht,1)
    galm(Vak(b,0,-.35),0,0.,-.02,.5,.8,'Eik',licht)
    lathe(b,0,.2,[(3.64,.86),(3.7,.86),(4.1,.5),(6.1,.03)],'Leien',8,pi/8)
    lathe(b,0,.2,[(6.05,.01),(6.12,.07),(6.19,.01)],'Goud',8)
    b.vertical(0,.2,6.15,6.5,.014,'Goud',n=4)
    lathe(b,0,3.4,[(2.5,.13),(3.,.13),(3.04,.18),(3.6,.01)],'Lood',8,pi/8)    # a ridge turret
    return b


def kamperbinnenpoort():
    """The gate of the first town wall in the Langestraat: two slim eight-sided towers beside a passage."""
    b, m = city_parts(), 'Baksteen licht'
    boog = spits(.86,1.16,6)[2:]
    q = Vak(b,0,-.35)
    doorgang(q,boog,-.3,0.,1.3,.78,1.66,m)
    boogstenen(q,boog,0.,.13,11,'Baksteen donker','Natuursteen',.04)
    zadel(q,0,.65,1.3,1.56,1.66,.95,'Leien oud',m,.04,pi/2)
    for i in range(4):
        q.block((i/3-.5)*1.1,.02,1.74,.2,.12,.2,m)
    vlak(q,-.1,.1,1.28,1.56,-.02,'Poortlicht')
    for s in (-1,1):
        t = Vak(b,s*.98,-.2)
        lathe(t,0,0,[(-.3,.42),(.1,.4),(.14,.37),(2.5,.37),(2.58,.45),(2.7,.45)],m,8,pi/8)
        for z in (1.2,2.02):
            lathe(t,0,0,[(z,.39),(z+.05,.39)],'Natuursteen',8,pi/8)
        for a in (-pi/4,0.,pi/4):
            for z in (.62,1.5,2.16):
                vlak(Vak(t,0,0,0,a),-.05,.05,z,z+.26,-.36,'Poortlicht' if z > 1. else 'Schietgat')
        kap(t,.54,2.7,4.5,'Leien',8,.05)
    return b


def eemhuis():
    """The Eemhuis: a glazed foot with the library, a closed box of glazed brick on top, and three metal beams that reach out over the square."""
    b, r = city_parts(), Random(2014)
    glas = lambda warm: r.choice(('honey','amber','curtain')) if r.random() < warm else r.choice(('cool','cool','smoke'))
    b.block(0,2.6,.9,7.4,5.2,1.8,'Antraciet')
    for f,span,uit,k in zijden(Vak(b,0,2.6),7.4,5.2):                      # tall panes between thin fins, two floors
        n = round(span/.46)
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.1)
            vlak(f,u-.2,u+.2,.08,.84,-uit-.012,glas(.45))
            vlak(f,u-.2,u+.2,.98,1.68,-uit-.012,glas(.3))
        f.block(0,-uit-.03,.91,span+.02,.08,.09,'Metaal')
        f.block(0,-uit-.03,1.78,span+.08,.1,.11,'Metaal')
    b.block(.5,2.9,2.45,6.8,4.8,1.3,'Glazuursteen')                        # the archive, closed, with a few long windows
    for f,span,uit,k in zijden(Vak(b,.5,2.9),6.8,4.8):
        for j in range(1,6):
            f.block(0,-uit-.004,1.86+.2*j,span+.01,.012,.018,'Lood')
        for i in range(round(span/1.1)):
            if r.random() < .6:
                u = (i-(round(span/1.1)-1)/2)*1.1
                vlak(f,u-.4,u+.4,2.5,2.64,-uit-.016,glas(.6))
    b.block(.5,2.9,3.13,6.9,4.9,.08,'Beton')
    for i,(u,v0,l,h) in enumerate(((-2.2,-1.5,6.4,1.),(.1,-.8,6.,1.14),(2.4,-2.,6.6,1.))):      # the three beams of the arts school
        c = Vak(b,u,v0+l/2,3.2)
        c.block(0,0,h/2,1.9,l,h,'Metaal')
        for f,span,uit,k in zijden(c,1.9,l):
            if k%2 == 0:
                vlak(f,-span/2+.08,span/2-.08,.08,h-.08,-uit-.008,'Antraciet')
                for j in range(4):
                    s = (j-1.5)*.43
                    vlak(f,s-.195,s+.195,.12,h-.12,-uit-.016,glas(.5))
            else:
                n = round(span/.3)
                for i_ in range(n):                                        # panels in two shades
                    for j in range(3):
                        if (i_*2+j*3+i)%4 < 2:
                            vlak(f,(i_/n-.5)*span+.015,((i_+1)/n-.5)*span-.015,.04+j*(h-.08)/3,.04+(j+1)*(h-.08)/3-.02,-uit-.01,'Metaal licht')
        n = round(l/.62)                                                   # the same panels on the roof, with skylights between them
        for i_ in range(n):
            v = ((i_+.5)/n-.5)*l
            for s in (-.62,0.,.62):
                if s == 0. and i_%3 == 1:
                    c.block(0,v,h+.05,.44,.5,.1,'Antraciet')
                    c.face([(-.19,v-.22,h+.106),(.19,v-.22,h+.106),(.19,v+.22,h+.106),(-.19,v+.22,h+.106)],glas(.4))
                elif (i_+round(s/.62))%2 == 0:
                    c.face([(s-.29,v-.29,h+.008),(s+.29,v-.29,h+.008),(s+.29,v+.29,h+.008),(s-.29,v+.29,h+.008)],'Metaal licht')
    for u in (-3.,-1.,1.,3.):
        b.vertical(u,-.9,0.,1.8,.05,'Metaal',n=8)
    return b


group('13  •  Huizen aan de haven')
muren = ('Baksteen','Baksteen donker','Baksteen licht','Creme','Baksteen bruin','Baksteen','Baksteen geel','Baksteen donker')
daken = ('Pannen','Pannen donker','Pannen zwart','Pannen','Leien','Pannen oud')
doek = ('b8322a','f0e2c4','7d3b2f','d9a441','3f6f5a','b8322a')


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


def recht(x0, d0, turn, kant=1):
    """A straight row that begins at (x0, d0) and runs to the right, or to the left with kant = -1. Its fronts look towards the viewer."""
    def plaats(s, terug):
        return x0+kant*s*cos(turn)-terug*sin(turn), d0+kant*s*sin(turn)+terug*cos(turn), turn
    return plaats


VOOR = (2.3,-49.4,.13)                    # the row nearest to the viewer: its left corner and its turn
p, s0 = city_parts(), 0.
for w,l,h,lagen,muur_,dak,stijl,rise,look in (
        (2.5,3.5,2.42,3,'Baksteen donker','Pannen','trap',1.8,dict(lijst='Natuursteen',cafe='b8322a',luiken='8f2f28',schouwen=2)),
        (2.2,3.3,2.06,3,'Creme','Pannen zwart','klok',1.6,dict(lijst='Natuursteen',luiken='2f5a45')),
        (2.7,3.6,2.5,3,'Baksteen','Pannen oud','trap',1.9,dict(cafe='3f6f5a',band='Creme')),
        (2.2,3.3,2.2,3,'Baksteen geel','Pannen donker','hals',1.6,dict(luiken='2f5a45')),
        (2.6,3.5,2.3,3,'Baksteen bruin','Pannen','trap',1.8,dict(cafe='d9a441')),
        (2.4,3.4,2.1,3,'Baksteen','Pannen zwart','trap',1.7,dict(luiken='8f2f28'))):
    x, d, t = recht(*VOOR)(s0+w/2,l/2)
    huis(p,x,d,t,w,l,h,lagen,muur_,dak,stijl,rise,fijn=3,**look)
    s0 += w
p.draw('Haven • voorste rij',0,0,0)
p = city_parts()
for i,(plaats,breed,fijn,l,h) in enumerate((
        (recht(8.6,-1.5,.06),(1.9,1.8,2.),2,(2.7,3.),(1.6,1.9)),               # beside the land gate
        (recht(10.6,-20.6,-.04),(2.3,2.1,2.4,2.2,2.3),2,(3.1,3.6),(1.8,2.2)),
        (recht(8.,-35.6,.1),(2.2,2.4,2.1,2.3,2.2,2.4),2,(3.1,3.6),(1.8,2.2)),
        (recht(9.4,-62.4,.06),(2.4,2.3,2.4,2.2),1,(3.1,3.6),(1.8,2.2)),
        (recht(17.9,-47.3,.1),(2.3,2.4,2.2),1,(3.1,3.6),(1.8,2.2)),            # only seen when the picture is moved aside
        (recht(-12.4,-13.6,.06,-1),(2.2,2.3,2.1,2.4,2.2),2,(3.1,3.6),(1.7,2.1)),
        (recht(-11.2,-37.2,.02,-1),(2.4,2.2,2.3,2.1,2.3),2,(3.1,3.6),(1.8,2.2)),
        (recht(-11.2,-48.8,.0,-1),(2.2,2.4,2.2,2.3),2,(3.1,3.6),(1.8,2.2)),
        (recht(-11.4,-60.4,.0,-1),(2.3,2.1,2.4,2.2),1,(3.1,3.6),(1.8,2.2)))):
    rij(p,plaats,breed,41+i,l=l,h=h,fijn=fijn,cafe=.5 if i < 2 else .2,stijlen=('trap','klok','trap','tuit','lijst','hals'))
p.draw('Haven • huizen',0,0,0)


group('14  •  Stad')
town = bd.City('Stad',1259,near=11.,far=86.,top=.443,level=0.,turn=.3,shrink=.4,start=9.,storey=.58,pitch=.42,street=.5,cell=(8.2,7.),haze=(.07,.36))
town.base = lambda d: grond(d)-.03
vallei = bd.plain('Gelderse Vallei',1472,near=30.,far=176.,top=.437,turn=.5,shrink=.32,cell=(5.,12.),haze=(.14,.46),fill=False)
vallei.base = lambda d: grond(d)-.06


def zet(parts, name, x, d, turn, w, l, v=0., **look):
    """Put a monument up and keep its plot free: w x l around the point v metres along its axis."""
    k = look.get('scale',1.)
    town.reserve(*Vak(None,x,d,0.,turn,k).point(0.,v)[:2],w*k,l*k,turn)
    bd.put(parts,name,x,d,grond(d)-.03,turn,**look)


OOSTWEST = 1.22                           # churches point their choir to the left and a little away from the viewer
jan = lange_jan()
JANHOOG = 9.92
x, z = lens.at(7.5,.349,31.)             # the vane just below the card with the time
zet(jan,'Onze-Lieve-Vrouwetoren',x,31.,-.35,1.6,1.6,flood=.42,haze=.09,scale=(z-grond(31.))/JANHOOG)
zet(sint_joris(),'Sint-Joriskerk',-9.15,26.,OOSTWEST,3.8,6.4,2.6,flood=.32,haze=.08)
zet(kamperbinnenpoort(),'Kamperbinnenpoort',-20.6,24.,-.5,2.9,2.4,.3,flood=.34,haze=.08)
zet(eemhuis(),'Eemhuis',16.6,2.6,-.16,8.,8.4,1.6,scale=.94)


for u,top,h,w,look in ((-19.2,.4585,1.9,1.5,dict(style='slab')),(-15.6,.4565,1.6,1.7,dict(style='slab')),(-13.7,.4555,2.,.8,dict(style='stone',tone='c9a98a')),(-5.7,.4545,1.5,1.7,dict(style='slab')),
                       (12.6,.456,1.7,1.5,dict(style='slab')),(15.9,.4575,2.2,.9,dict(style='stone',tone='b98f74')),(18.4,.4575,1.7,1.6,dict(style='slab'))):
    x, d = town.spot(u,top)
    town.put(bd.skyscraper(h,w,.7,**look),x,d,.24,name='Nieuwe wijken',haze=.3)


def stadsrand(x):
    """Where the town ends and the farmland or the villas on the hill begin."""
    return 72.+8.*glad((x+4.)/16.)


def aan_wal(x, d):
    if d > stadsrand(x) or d < STADSVOET:
        return False
    if x > 10.5 and d < 13.:
        return False
    return not (d < ACHTER+3. and abs(x-(GX-.1*(d-GD))) < 5.4)


wijkrng = Random(23)


def wijken(x, d):
    r = wijkrng.random()
    if d < 46.:
        return 'old' if r < .88 else 'quarter' if r < .94 else 'park'
    if d < 61.:
        return 'quarter' if r < .42 else 'old' if r < .66 else 'villas' if r < .88 else 'park'
    return ('quarter','estate','villas','park','quarter','estate','villas','copse')[int(8*r)]


town.fill(wijken,where=aan_wal,fit=True,apron=.5,walls=('a85a45','c08468','8a4c3c','e6d8c2','cfae86','b06f56'),roofs=('b8583a','8f4634','6a4a42','c26846','a8543a'),
          old=('gabled','gabled','gable'),floors=(2,3,3),roof=('gable','gable','hip','flat'),lit=.34,glow=1.1,lamps=0,rise=.6,leafy=.8,slabs=(4,5,6))
town.stats()


group('15  •  Vallei en Heuvelrug')
def verte(name, u, top, parts, haze=.3, turn=.2, **look):
    """Paint a thing on the plain, u metres from the middle of the frame."""
    x, d = vallei.spot(u,top)
    bd.put(parts,name,x,d,vallei.ground(x,d)-.05,turn,haze=haze,paint=True,**look)


vallei.avenue([(-64.,84.),(-34.,92.),(-12.,87.),(10.,96.),(34.,88.),(70.,99.)],.8,lamps=False)
vallei.avenue([(-70.,112.),(-30.,104.),(6.,113.),(40.,103.),(80.,115.)],.8,lamps=False)
vallei.fill(kinds=lambda x,d: wijkrng.choices(('field','copse','village'),(.86,.1,.04) if x < 8. else (.4,.6,0.))[0],where=lambda x,d: d > stadsrand(x)-3.,lamps=0,leafy=.3)
for i,(u,top,h) in enumerate(((-20.4,.4475,1.6),(-16.2,.4425,1.35),(-12.2,.4455,1.5),(-9.9,.4405,1.15),(-2.6,.4415,1.2))):
    verte('Dorpskerk',u,top,bd.church(h,1,wall='brick',trim='stone',roof='slate',cap='slate',head='spire' if i%3 else 'needle',storeys=2),.22,pi+.3*(i%3))
bd.hills('Leusderheide',[(-40,.2),(-26,.14),(-18,.22),(-11,.12),(-4,.16),(1,.26),(5,.5),(9,.74),(13,.96),(17,1.2),(22,1.34),(28,1.4),(40,1.5)],d=172.,foot=.4372,haze=.46,detail=.5,seed=31)
bd.hills('Amersfoortse Berg',[(2.4,-.3),(5.2,.12),(8.6,.4),(12.,.72),(15.6,1.08),(19.,1.24),(22.6,1.36),(28.,1.5),(40,1.6)],d=138.,foot=.4418,haze=.3,detail=.6,seed=9,
         woods=('33513d','5f7d4c'),canopy=.1,lights=46)


group('16  •  Schepen')
SPANT = (-.5,-.475,-.43,-.36,-.24,-.08,.1,.24,.33,.4,.45,.48,.5)
zomer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
haar = ('49342a','322a23','c9a279')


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


MATEN = {'tjalk':(5.8,1.7),'bol':(4.6,1.72),'steil':(5.6,1.42),'luxe':(6.4,1.36)}


def schip(p, x, d, a, soort, kleur, band='Mosterd', luik='Scheepsgroen', wal=None, vlag=True, zeil=False):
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
        if zeil:
            doek_ = lambda s,t: ((1-t)*((1-s)*(u-.07)+s*(u-.95*G))+t*((1-s)*(u-.07)+s*(u-.62*G)),-.34*sin(pi*(.1+.8*s))*(.35+.65*sin(pi*min(1.,t+.2))),
                                 (1-t)*(.95+.16*s)+t*(.76*H+s*.28*H))
            for i in range(6):            # a mainsail between boom and gaff, with a belly, and a foresail
                for j in range(5):
                    q.face([doek_(i/6,j/5),doek_((i+1)/6,j/5),doek_((i+1)/6,(j+1)/5),doek_(i/6,(j+1)/5)],'Tanzeil')
            q.tube(doek_(0.,1.),doek_(1.,1.),.024,'Mast',n=5)
            q.tube(doek_(1.,1.),(u,0,.1+H),.006,'Rubber',n=3)
            hals, top, schoot = (.47*L,0.,.62), (u+.06,0.,.2+.8*H), (u+.14,-.3,.8)
            q.face([hals,(u+.6,-.16,1.3),top],'Tanzeil')
            q.face([hals,schoot,(u+.6,-.16,1.3)],'Tanzeil')
            q.face([schoot,top,(u+.6,-.16,1.3)],'Tanzeil')
        else:
            q.tube((u-.12,0,.93),(u-.94*G,0,1.12),.075,'Tanzeil',.05,n=7)   # the sail is furled on the boom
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


def vaar(x, d, a, L, B, kracht=.8):
    """Give a moving ship its wake. Returns the place and the course again."""
    VAART.append((x+.5*L*cos(a),d+.5*L*sin(a),a,L,.46*B,kracht))
    return x, d, a


def roeiboot(p, x, d, a, kleur, volk=2, L=1.75):
    """An open rowing boat with thwarts and oars. Without people the oars lie inside."""
    B, z0 = .39*L, grond(d)+peil
    q = Vak(p,x,d,z0,a)
    breed = lambda t: max(.04,(1-max(0.,(t-.1)/.4)**2.2)**.7*(1-.32*max(0.,(-.2-t)/.3)**1.6))
    hoog = lambda t: .2+.1*max(0.,(t-.1)/.4)**2+.03*max(0.,(-.2-t)/.3)
    ts = (-.5,-.4,-.2,.05,.24,.38,.47,.5)

    def ring(k, z, g=1.):
        zij = [(t*L*g,.5*B*breed(t)*k,z(t)) for t in ts]
        return [(u,-v,h) for u,v,h in zij]+[(u,v,h) for u,v,h in zij[::-1]]
    rings(q,[ring(.62,lambda t: -.12,.94),ring(1.,hoog)],kleur,False)
    rings(q,[ring(1.,hoog),ring(1.07,lambda t: hoog(t)+.012,1.01),ring(.88,lambda t: hoog(t)+.012,.975)],'Eik',False)
    rings(q,[ring(.88,lambda t: hoog(t)+.012,.975),ring(.7,lambda t: .055,.93)],'Vlonder',False)
    for t,s in zip(ts,ts[1:]):
        q.face([(e*L*.93,f*.35*B*breed(e),.055) for e,f in ((t,-1),(s,-1),(s,1),(t,1))],'Vlonder')
    for t in (-.3,-.02,.26):
        q.block(t*L,0,.17,.13,.86*B*breed(t),.025,'Eik')
    if not volk:
        for s in (-1,1):
            q.tube((-.34*L,s*.09,.2),(.36*L,s*.16*B,.22),.016,'Mast',n=4)
        return q
    mens(q,-.02*L,0.,.17,lot.choice(zomer),.4)
    for s in (-1,1):                                                       # the oars dip into the water
        q.tube((.02*L,s*.12,.3),(-.22*L,s*(.5*B+.62),.02),.015,'Mast',n=4)
        q.face([(-.2*L,s*(.5*B+.52),.05),(-.17*L,s*(.5*B+.5),.05),(-.25*L,s*(.5*B+.84),.012),(-.28*L,s*(.5*B+.8),.012)][::-s],'Zeil')
    if volk > 1:
        mens(q,-.32*L,.02,.14,lot.choice(zomer),.38)
    if volk > 2:
        mens(q,.28*L,-.02,.14,lot.choice(zomer),.3)
    return q


def rondvaart(p):
    """A low open launch turning out of the water gate. The back seats fit under a short canvas hood."""
    L, B = 4.4, 1.34
    x, d, a = vaar(-2.52,-3.24,-2.19,L,B,.42)
    q = Vak(p,x,d,grond(d)+peil,a)
    romp(q,L,B,'Scheepsblauw',(.28,.22,.33),.18,.14,.73,'Wit','Eikplank licht')
    vlag_achter(q,-2.12,.27,.39)
    kleuren = Random(1967)
    for s in (-1,1):
        q.tube((-1.83,s*.59,.26),(1.39,s*.59,.26),.024,'Mast',n=6)
        for u in (-1.8,-.77):
            q.tube((u,s*.55,.23),(u,s*.55,.92),.016,'Metaal',n=5)
        q.face([(-1.9,0,1.02),(-.67,0,1.02),(-.67,s*.61,.92),(-1.9,s*.61,.92)][::s],'cf572e')
        q.block(-1.285,s*.61,.88,1.23,.02,.08,'Zeil')
        for u in (-1.38,.87):
            lathe(q,u,s*.69,[(.04,.027),(.09,.056),(.21,.052),(.27,.019)],'Brugwit',6)
    q.block(-1.58,0,.345,.31,.85,.28,'Eik')
    mens(q,-1.26,-.09,.26,'Scheepsblauw',.51,'Zeil')
    for i in range(5):
        u = -.48+i*.445
        q.block(u,0,.32,.23,1.1,.08,'Eik')
        q.block(u-.09,0,.418,.043,1.1,.16,'Mast')
        for j,v in enumerate((-.38,0,.38)):
            if (i,j) in ((0,0),(2,1),(3,2)):
                continue
            h = kleuren.uniform(.385,.51)
            jas = kleuren.choice(zomer)
            mens(q,u,v,.17,jas,h,kleuren.choice(haar))
            if (i+j)%4 == 1:
                z = .17+h
                lathe(q,u,v,[(z,.089),(z+.013,.089),(z+.014,.052),(z+.06,.041)],'Zeil',8)
            if (i,j)==(3,0):                                               # a wave to the quay
                q.tube((u,v-.042,.49),(u+.04,v-.12,.665),.024,jas,n=5)
                q.tube((u+.04,v-.12,.66),(u+.04,v-.13,.73),.024,'d9a27c',n=5)
    lathe(q,1.94,0,[(.27,.049),(.4,.032)],'Metaal',6)
    lathe(q,1.94,0,[(.4,.057),(.51,.057),(.55,.02)],'Lichtraam',6)
    lichten.append((q.point(1.84,0,.59),.21))


p = city_parts()                          # a tjalk under sail in the middle of the harbour
rondvaart(p)
q = schip(p,*vaar(3.4,-15.2,pi+.34,5.8,1.7),'tjalk','Teer',luik='Scheepsgroen',zeil=True)
mens(q,-2.62,.3,.44,'3f5a78',.46,'2f3a4c')
mens(q,1.9,.34,.4,'e2ad55',.44)
for oever,s,soort,kleur,keer,look in (
        (oost,oost.bij(d=-46.6),'tjalk','Scheepsgroen',1,dict(band='Creme',luik='Scheepsrood')), (oost,oost.bij(d=-24.6),'steil','Scheepsblauw',1,dict(band='Creme',luik='Scheepsrood',vlag=False)),
        (oost,oost.bij(d=-11.8),'bol','Scheepsrood',1,dict(luik='Creme')), (west,west.bij(d=-9.4),'luxe','Scheepsgroen',-1,dict(vlag=False,band='Wit',luik='Scheepsgrijs')),
        (west,west.bij(d=-18.8),'tjalk','Teer',-1,dict(luik='Creme'))):
    aan(p,oever,s,soort,kleur,keer,**look)
p.draw('Oude haven • schepen',0,0,0)


def loods(p, x, d, turn, w, l, h, rise):
    """A tarred wooden shed with open doors and a hull inside."""
    q = Vak(p,x,d,grond(d),turn)
    for u in (-w/2+.06,w/2-.06):
        q.block(u,0,h/2,.12,l,h,'Teer')
    q.block(0,l/2-.06,h/2,w,.12,h,'Teer')
    zadel(q,0,0,w,l,h,rise,'Pannen oud',None,.12)
    for y in (-l/2,l/2-.1):
        polygon(q,[(-w/2,h-.02),(w/2,h-.02),(0,h+rise-.02)],y,.1,'Teer')
    n = 13
    for i in range(n):                                                     # battens on the gable
        u = (i/(n-1)-.5)*(w-.2)
        q.block(u,-l/2-.012,h+.5*rise*(1-2*abs(u)/w),.04,.024,rise*(1-2*abs(u)/w)-.04,'Balk')
    q.block(0,-l/2-.03,h,w+.04,.06,.13,'Wit')
    for t in (-1,1):
        q.tube((t*(w/2+.1),-l/2-.05,h-.09),(0,-l/2-.05,h+rise+.03),.05,'Wit',n=4)
        q.block(t*(w/2-.07),-l/2-.03,h/2,.14,.07,h,'Wit')
        g = Vak(q,t*(w/2-.04),-l/2-.05,0.,-t*2.1)                          # the doors stand open
        g.block(-t*.7,0,h/2-.02,1.4,.06,h-.12,'Scheepsgroen')
        for z in (.3,h-.4):
            g.block(-t*.7,-.04,z,1.36,.03,.09,'Wit')
    raam(q,0,-l/2,h+.4*rise,.4,.42,'Wit',2,'Lichtraam')
    q.face([(-w/2+.12,l/2-.13,.02),(w/2-.12,l/2-.13,.02),(w/2-.12,l/2-.13,h),(-w/2+.12,l/2-.13,h)],'Poortlicht')
    romp(Vak(q,0,.3,.42,-pi/2),3.4,1.2,'Eik',(.42,.3,.56),.32,.3,.44,'Vlonder','Vlonder','Eik')
    return q


def op_stapel(p, x, d, turn):
    """A tjalk on the slip in fresh paint: hull on blocks and props, a ladder, a stage and two men at work."""
    q = Vak(p,x,d,grond(d),turn)
    L, B, z = 5.6, 1.7, .72
    h = Vak(q,0,0,z)
    romp(h,L,B,'Teer',(.5,.3,.6),.32,.3,.42,'Mosterd')
    roef(h,-.4*L,-.14*L,.6*B,.26,.4,'Creme','Scheepsgroen',3)
    luiken(h,-.1*L,.22*L,.62*B,.22,'Scheepsgroen')
    lathe(h,.3*L,0,[(.2,.07),(.62,.06)],'Mast',8)
    zwaard(h,-.02*L,.52*B,.38)
    h.face([(-.53*L,.0,-.16),(-.47*L,.0,-.16),(-.485*L,.0,.6),(-.53*L,.0,.54)],'Eik')
    for i in range(6):
        u = (i/5-.5)*.78*L
        q.block(u,0,(z-.2)/2,.2,.62,z-.2,'Balk')
        for s in (-1,1):
            q.tube((u,s*(B/2+.42),0.),(u,s*(B/2-.03),z+.12),.04,'Mast',n=4)
    y = -B/2-.36                                                           # the stage on the side of the viewer
    q.block(.5,y,.42,2.2,.34,.05,'Vlonder')
    for u in (-.45,.5,1.45):
        for s in (-1,1):
            q.tube((u+s*.12,y-.12,0.),(u,y,.42),.024,'Mast',n=4)
    mens(q,.1,y,.44,'3f6a8f',.46)
    mens(q,1.1,y,.44,'e2ad55',.46)
    for s in (-1,1):
        q.tube((-1.5+s*.13,y-.2,0.),(-1.5+s*.13,-B/2,z+.36),.022,'Mast',n=4)
    for i in range(5):
        k = (i+.8)/6
        q.tube((-1.63,y-.2+k*.56,k*(z+.36)),(-1.37,y-.2+k*.56,k*(z+.36)),.016,'Mast',n=4)
    return q


def havenkraan(p, x, d, turn):
    """The old hand crane on the quay, turned by a wheel."""
    q = Vak(p,x,d,grond(d),turn)
    lathe(q,0,0,[(0,.42),(.16,.42),(.2,.34),(.3,.34)],'Hardsteen',8,pi/8)
    q.vertical(0,0,.3,1.75,.09,'Balk',.075,n=8)
    q.tube((-.5,0,1.42),(1.62,0,2.42),.075,'Balk',.055,n=6)
    q.tube((0,0,.62),(.98,0,2.08),.055,'Balk',n=6)
    q.tube((-.5,0,1.42),(0,0,.62),.05,'Balk',n=6)
    q.tube((1.6,0,2.4),(1.6,0,1.3),.012,'Gietijzer',n=3)
    q.block(1.6,0,1.22,.2,.2,.16,'Eik')
    for i in range(12):
        a, b = 2*pi*i/12, 2*pi*(i+1)/12
        q.tube((-.42+.36*cos(a),-.16,1.+.36*sin(a)),(-.42+.36*cos(b),-.16,1.+.36*sin(b)),.022,'Gietijzer',n=4)
        if i%3 == 0:
            q.tube((-.42,-.16,1.),(-.42+.36*cos(a),-.16,1.+.36*sin(a)),.014,'Gietijzer',n=3)


p = city_parts()                          # a small yard for wooden ships on the left bank
loods(p,-16.6,-19.4,.1,4.4,4.6,1.9,1.55)
op_stapel(p,-13.4,-26.2,.09)
havenkraan(p,*oost.at(oost.bij(d=-20.4),.95)[:2],.25)
for x,d,a,n in ((-18.4,-25.4,.3,5),(-19.2,-28.,-.1,4),(-12.6,-17.8,1.4,4)):      # stacked timber
    q = Vak(p,x,d,grond(d),a)
    for j in range(n):
        for i in range(5):
            q.block(.004*(j%2),(i-2)*.21,.12+.13*j,2.6-.16*((i+j)%3),.18,.08,('Vlonder','Eikplank licht','Eikplank')[(i+2*j)%3])
        for u in (-.9,.9):
            q.block(u,0,.05+.13*j,.08,1.04,.05,'Balk')
q = Vak(p,-17.4,-30.4,grond(-30.4),.06)                                     # masts on trestles
for u in (-1.9,0.,1.9):
    q.block(u,0,.36,.07,.9,.07,'Balk')
    for s in (-1,1):
        q.tube((u-.14,s*.36,0.),(u,s*.36,.36),.03,'Balk',n=4)
        q.tube((u+.14,s*.36,0.),(u,s*.36,.36),.03,'Balk',n=4)
for v,l in ((-.26,2.7),(0.,2.9),(.26,2.5)):
    q.tube((-l,v,.45),(l,v,.45),.075,'Mast',.045,n=7)
for i,(x,d) in enumerate(((-10.6,-28.4),(-10.3,-28.),(-10.9,-27.9),(-15.2,-23.),(-14.8,-23.3))):
    lathe(p,x,d,[(0,.13),(.12,.16),(.24,.16),(.36,.13)],'Eik' if i%2 else 'Teer',10)
p.draw('Scheepswerf',0,0,0)


group('17  •  Ophaalbrug en kades')
def ophaalbrug(p, a, b, w=1.5, hoog=2.9):
    """A white wooden drawbridge from a (the right bank) to b, closed. One portal carries the balance with its counterweight over the road."""
    (x,d), (X,D) = a, b
    L, turn = hypot(X-x,D-d), atan2(d-D,x-X)
    q = Vak(p,(x+X)/2,(d+D)/2,grond((d+D)/2),turn)
    dek = lambda u: .04+.24*(1-min(1.,abs(u)/(L/2+.7))**2)
    hier, punt, staart = L/2-1.05, -L/2+.82, L/2+1.15                      # the portal, the free end of the leaf, the counterweight
    us = sorted({*stappen(-L/2-.7,L/2+.7,.34),punt,hier+.1})
    for u,U in zip(us,us[1:]):
        for v0,v1,m in ((-w/2,-w/2+.09,'Brugwit'),(-w/2+.09,w/2-.09,'Vlonder'),(w/2-.09,w/2,'Brugwit')):
            q.face([(u,v0,dek(u)),(U,v0,dek(U)),(U,v1,dek(U)),(u,v1,dek(u))],m)
        for s in (-1,1):                                                   # edge beam
            q.face([(u,s*w/2,dek(u)-.24),(U,s*w/2,dek(U)-.24),(U,s*w/2,dek(U)),(u,s*w/2,dek(u))][::-s],'Brugwit')
        q.face([(u,w/2,dek(u)-.24),(U,w/2,dek(U)-.24),(U,-w/2,dek(U)-.24),(u,-w/2,dek(u)-.24)],'Balk')
    n = 10
    for s in (-1,1):                                                       # the rail with crosses between the posts
        v = s*(w/2-.05)
        for i in range(n+1):
            u = (i/n-.5)*(L+1.2)
            q.vertical(u,v,dek(u),dek(u)+.52,.026,'Brugwit',n=4)
            if i < n:
                U = ((i+1)/n-.5)*(L+1.2)
                q.tube((u,v,dek(u)+.5),(U,v,dek(U)+.5),.03,'Brugwit',n=4)
                q.tube((u,v,dek(u)+.08),(U,v,dek(U)+.46),.014,'Brugwit',n=3)
                q.tube((u,v,dek(u)+.46),(U,v,dek(U)+.08),.014,'Brugwit',n=3)
    for u,b_ in ((L/2-.42,1.),(-L/2+.36,.8)):                              # brick piers with a stone cap
        q.block(u,0,(peil-.5)/2-.12,b_,w+.44,-peil+.34,'Kaaimuur')
        q.block(u,0,-.17,b_+.1,w+.54,.09,'Arduin')
    for t in (-1,1):
        v = t*(w/2+.14)
        q.block(hier,v,hoog/2-.06,.17,.17,hoog+.12,'Brugwit')              # the portal, braced to the back
        q.tube((hier+.92,v,-.1),(hier,v,1.55),.05,'Brugwit',n=4)
        q.tube((hier,t*(w/2+.1),hoog-.55),(hier,t*(w/2-.42),hoog-.06),.045,'Brugwit',n=4)
        q.block(hier,v,hoog+.12,.26,.24,.1,'Gietijzer')
        b_, e = (punt+.02,t*(w/2+.02),hoog+.12), (staart,t*(w/2+.02),hoog+.36)      # the balance beam
        q.tube(b_,(hier,t*(w/2+.02),hoog+.27),.055,'Brugwit',.085,n=4)
        q.tube((hier,t*(w/2+.02),hoog+.27),e,.085,'Brugwit',.075,n=4)
        q.tube((punt+.04,t*(w/2+.02),hoog+.1),(punt+.04,t*(w/2-.03),dek(punt)),.018,'Gietijzer',n=4)
        q.tube((hier-.5*(hier-punt),t*(w/2+.02),hoog+.2),(hier,t*(w/2+.02),hoog+.62),.022,'Gietijzer',n=3)
        q.tube((hier,t*(w/2+.02),hoog+.62),(staart-.3,t*(w/2+.02),hoog+.36),.022,'Gietijzer',n=3)
        q.vertical(hier,t*(w/2+.02),hoog+.2,hoog+.64,.03,'Brugwit',n=4)
    q.block(hier,0,hoog-.02,.2,w+.1,.2,'Brugwit')
    q.block(staart-.16,0,hoog+.33,.5,w-.1,.34,'Brugwit')
    q.block(staart-.16,0,hoog+.33,.52,w-.4,.12,'Rood')
    for u in (.18,.5,.82):
        q.tube((punt+u*(hier-punt),-w/2-.02,hoog+.12+.15*u),(punt+u*(hier-punt),w/2+.02,hoog+.12+.15*u),.03,'Brugwit',n=4)
    return q, dek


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
    q.vertical(.03,.02,.18,.215,.016,'opal',n=4)                           # a candle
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


def slinger(p, a, b, door=.3, n=10):
    """A string of small bulbs from a to b."""
    punt = lambda t: tuple(s+(e-s)*t-(4*door*t*(1-t) if k == 2 else 0.) for k,(s,e) in enumerate(zip(a,b)))
    for i in range(8):
        p.tube(punt(i/8),punt((i+1)/8),.007,'Rubber',n=3)
    for i in range(n):
        x, d, z = punt((i+.5)/n)
        lathe(p,x,d,[(z-.075,.012),(z-.04,.034),(z,.012)],'opal',5)


def draaiorgel(p, x, d, a):
    """A street organ on wheels, its painted front with the pipes towards the public."""
    q = Vak(p,x,d,grond(d),a)
    q.block(0,0,.62,1.3,.5,.84,'Creme')
    q.block(0,0,.19,1.36,.56,.07,'Mosterd')
    q.block(0,0,1.075,1.44,.62,.07,'Mosterd')
    for u in (-.45,.45):
        for v in (-.24,.24):
            q.tube((u,v-.025,.11),(u,v+.025,.11),.11,'Rood',n=10)
    vlak(q,-.4,.4,.3,1.02,-.262,'2f5a45')
    for i in range(9):
        q.vertical((i-4)*.082,-.3,.42,.76+.2*(1-abs(i-4)/4),.032,'Goud',n=6)
    for s in (-1,1):
        vlak(q,s*.52-.1,s*.52+.1,.28,1.02,-.262,'b8322a')
        q.vertical(s*.52,-.3,.3,.6,.06,'Wit',.05,n=6)
        q.vertical(s*.52,-.3,.6,.7,.04,'d9a27c',.045,n=6)
        q.vertical(s*.52,-.3,.69,.76,.05,'24458c',.03,n=6)
    polygon(q,[(-.7,1.11),(.7,1.11),(.56,1.24),(.24,1.27),(0,1.42),(-.24,1.27),(-.56,1.24)],-.3,.07,'Rood')
    for i in range(7):
        lathe(q,(i-3)*.2,-.32,[(1.05,.01),(1.075,.026),(1.1,.01)],'opal',5)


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
    for u in (-.3*w,0.,.3*w):
        lathe(q,u,-l/2-.06,[(.47,.012),(.505,.034),(.545,.012)],'opal',5)


bs = west.bij(d=-38.4)
bx, bd_, _ = west.at(bs,.1)
X_, D_, _ = oost.at(oost.bij(d=-38.),.1)
p = city_parts()
brug, brugdek = ophaalbrug(p,(bx,bd_),(X_,D_))
p.draw('Ophaalbrug',0,0,0)


def zwaan(p, x, d, h):
    q = Vak(p,x,d,grond(d)+peil,h)
    q.tube((-.12,0,.045),(.09,0,.05),.065,'Wit',.045,n=6)
    q.tube((-.16,0,.1),(-.02,0,.07),.03,'Wit',.05,n=5)
    q.tube((.09,0,.06),(.14,0,.2),.017,'Wit',n=5)
    q.tube((.14,0,.2),(.195,0,.18),.019,'e07f3f',.009,n=5)


def steiger(p, x, d, a, l, b=.62):
    """A wooden jetty on piles, from (x, d) out over the water."""
    q = Vak(p,x,d,grond(d),a)
    n = round(l/.17)
    for i in range(n):
        q.block((i+.5)*l/n,0,-.2+.004*(i%2),l/n-.02,b,.045,'Vlonder')
    for v in (-b/2+.08,b/2-.08):
        q.block(l/2,v,-.27,l,.07,.09,'Eik')
    for i in range(round(l/1.3)+1):
        for v in (-b/2-.03,b/2+.03):
            q.vertical(min(l-.08,.1+1.3*i),v,peil-.5,.14,.05,'Eik',n=6)
    return q


T0 = west.bij(x=1.2,vanaf=west.bij(d=-20.))                                # the steps in the middle of the near quay
strook(erf,west,west.bij(d=-3.4),west.lengte,.28,1.75,'Kade')
strook(erf,oost,0.,oost.bij(d=-4.4),.28,1.75,'Kade')
strook(erf,west,west.bij(d=-7.),T0-1.2,2.8,3.8,'Stoep',.03)
strook(erf,oost,0.,oost.bij(d=-9.),3.6,4.6,'Stoep',.03)
vloer = Vak(None,VOOR[0]-2.4,VOOR[1],0.,VOOR[2])                           # pale panels in the paving of the square
for i in range(10):
    for j in range(6):
        x, d, _ = vloer.point(.8+1.62*i,-.9-1.62*j)
        if west.ver(x,d) > 2.7:
            lap(erf,x,d,VOOR[2],1.48,1.48,'Plein',.02)
for i in range(7):                        # and along the lane to the water
    lap(erf,.95+.02*i,-47.6+1.62*i,.04,1.9,1.48,'Plein',.02)
for i in range(9):                        # the square in front of the Eemhuis
    for j in range(5):
        if (i+j)%2 == 0 and west.ver(11.6+2.1*i,-2.9-2.1*j) > 5.2:
            lap(erf,11.6+2.1*i,-2.9-2.1*j,-.02,1.96,1.96,'Kinderkopjes',.02)
p = city_parts()
kadetrap(p,west,T0,2.2)
kadetrap(p,oost,oost.bij(d=-18.),2.,keer=-1)
x, d, a = west.at(T0-2.6,-.3)
jet = steiger(p,x,d,a-pi/2-.12,4.2)
for u,v,h,volk,kleur in ((1.1,-.78,pi/2,0,'Rood'),(2.3,-.86,pi/2-.1,0,'Wit'),(3.5,-.8,pi/2+.08,0,'Scheepsblauw'),(1.7,.8,-pi/2,0,'Scheepsgroen'),(3.,.84,-pi/2+.1,0,'Mosterd')):
    X, D, _ = jet.point(u,1.18*(1 if v > 0 else -1))
    roeiboot(p,X,D,jet.hoek+h,kleur,volk)
for x,d,a,kleur,volk in ((-3.4,-12.4,2.5,'Rood',2),(-1.2,-21.4,.5,'Wit',3),(.1,-9.3,1.9,'Scheepsgroen',2),(-5.2,-29.6,4.5,'Scheepsblauw',1)):
    roeiboot(p,*vaar(x,d,a,1.75,.5,.4),kleur,volk)
for oever,s0,s1,o in ((oost,2.,oost.lengte-4.,.17),(west,4.,west.lengte-8.,.17)):
    for s in stappen(s0,s1,2.3):
        bolder(p,*oever.at(s,o)[:2])
for oever,s0,s1 in ((oost,8.,oost.lengte-6.),(west,8.,T0-4.),(west,T0+4.,west.lengte-24.)):
    for s in stappen(s0,s1,4.6):
        x, d, a = oever.at(s,.95)
        bankje(p,x,d,a)
for x,d in ((-4.2,-26.6),(-3.86,-26.9),(-3.8,-26.4),(5.3,-11.2),(5.6,-11.6),(5.05,-11.7)):      # mooring piles
    z = grond(d)+peil
    p.tube((x,d,z-.5),(x+.06*(1 if x < 0 else -1),d+.05,z+1.15),.085,'Balk',.075,n=8)
    p.vertical(x+.06*(1 if x < 0 else -1),d+.05,z+1.13,z+1.2,.085,'Wit',n=8)
bootje = Vak(p,*plek(-1.35,8.2),grond(8.6)+peil,GT+pi/2+.04)               # a covered boat behind the gate
romp(bootje,2.6,.95,'Scheepsblauw',(.22,.18,.32),.42,.1,.84,'Wit','Vlonder')
bootje.block(-.1,0,.26,1.5,.7,.12,'Creme')
for x,d,h in ((-5.4,-9.2,.5),(-5.,-8.6,.8),(-5.9,-8.2,.3),(2.2,-23.8,2.4),(2.8,-23.2,2.7)):
    zwaan(p,x,d,h)
for x,d,h in ((-.4,-5.6,2.6),(-.8,-5.2,2.9),(.1,-5.1,2.4),(-4.4,-17.6,.6),(-4.,-18.1,.9),(-4.7,-18.4,.4),(-3.5,-43.6,.5),(-4.1,-43.1,.8),(-3.4,-52.8,.4),(-3.9,-53.3,.2)):       # ducks
    q = Vak(p,x,d,grond(d)+peil,h,1.2)
    q.tube((-.07,0,.03),(.05,0,.035),.036,'8d7a63',.028,n=6)
    q.tube((.05,0,.04),(.07,0,.08),.02,'2f5a45',.02,n=5)
    q.tube((.07,0,.08),(.105,0,.074),.012,'Mosterd',.006,n=4)
p.draw('Kades • trappen, steiger en roeiboten',0,0,0)


group('18  •  Groen')
crowns = Batch([foliage('Blad '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','5d2f33','7c4140','94554a')])
twigs, wood = city_parts(), Random(5038)
linde, wilg, kastanje, berk, beuk = (1,2,3,4), (5,6,7,8), (0,1,10,3), (10,3,4,7), (11,11,12,13)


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


def struik(x, d, h, tint=linde, n=6):
    """A round shrub down to the ground."""
    z = grond(d)
    span = TreeSpan(x,d,z,crowns,twigs)
    for j in range(n):
        a, w = 2.4*j, .42*h*sqrt(j/n)
        twijg(xyz(x+w*cos(a),d+w*sin(a),z+h*(.62-.36*j/n)),.42*h,.4*h,tint,8,.8)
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


for s in stappen(west.bij(d=-9.8),west.bij(d=-20.6),5.4):
    boom(*west.at(s,1.7)[:2],wood.uniform(2.2,2.5),.95,linde,28,13)
bos()
for s,o in ((T0-6.4,2.8),(T0-3.2,2.8),(T0+2.4,1.4),(T0+5.,1.5)):
    boom(*west.at(s,o)[:2],wood.uniform(2.2,2.4),.95,linde,30,14)
bos()
for s in stappen(west.bij(d=-42.4),west.bij(d=-76.),6.2):
    boom(*west.at(s,1.45)[:2],wood.uniform(2.5,2.8),.92,linde,34,14)
bos()
for s in stappen(4.,oost.bij(d=-7.),6.8):
    boom(*oost.at(s,1.5)[:2],wood.uniform(2.4,2.8),.95,linde,28,13)
bos()
for u,v,h,t in ((-5.2,-.7,1.3,linde),(-7.4,-.5,1.5,linde),(-9.6,-.3,1.8,kastanje),(-11.4,1.2,2.6,linde),(-13.4,2.,2.9,kastanje),(-6.6,4.,2.4,linde),(-9.2,4.6,2.8,beuk),(-12.,5.,3.,linde),
                (9.8,3.2,2.2,linde),(8.6,5.,2.3,kastanje)):
    boom(*plek(u,v),h,1.,t)
bos()
for x,d,h,t in ((-15.8,5.6,3.1,kastanje),(-19.4,4.6,3.,linde),(-23.2,5.8,3.2,beuk),(-17.2,.6,2.8,linde),(-21.4,.2,3.,kastanje),(-25.2,1.4,3.1,linde),(-14.2,-3.,2.4,berk),(-19.,-3.8,2.6,linde),
                (-23.4,-4.6,2.8,kastanje),(-12.,-6.6,2.1,linde),(-16.4,-7.2,2.3,beuk),(-27.,-6.,3.,linde),
            (21.4,7.6,2.8,kastanje),(23.4,5.2,3.,linde),(21.9,2.2,2.6,linde),(24.4,8.8,3.1,beuk),(23.6,-.6,2.7,linde),(20.9,11.4,2.9,linde)):
    boom(x,d,h,1.,t,22,11)
bos()
for i in range(5):
    for j in range(2):
        boom(12.7+2.1*i+.9*j,-4.6-4.*j,wood.uniform(2.,2.3),.85,linde,18,10)
bos()
for x,d0 in ((-21.6,-23.4),(-20.4,-15.8),(-22.8,-19.4),(-15.4,-31.4),(-19.4,-31.),(-23.,-31.8),(-14.8,-43.),(-18.6,-43.4),(-15.,-54.6),(-18.4,-54.2),(13.8,-14.4),(17.6,-14.),(21.2,-14.8),
             (12.8,-27.4),(16.6,-27.),(20.4,-27.8),(6.8,-41.6),(10.4,-42.2),(14.2,-41.6),(17.8,-42.2)):
    boom(x,d0,wood.uniform(2.7,3.3),1.,wood.choice((linde,kastanje,berk)),18,10)
bos()


group('19  •  Mensen')
r = Random(404)
wandel = []
p = city_parts()
for x,d,a in ((-14.8,-1.2,.2),(-18.2,-1.8,.1),(-21.8,-2.4,.2),(-13.4,-4.8,1.),(13.7,-6.8,0.),(15.9,-6.7,0.),(18.,-6.8,0.),(20.1,-6.7,0.),(14.6,-3.,pi),(18.9,-3.1,pi)):
    bankje(p,x,d,a)
for i in range(4):                        # the terrace under the limes, between the steps and the lane
    for k in range(3):
        x, d = -.2+1.1*k+r.uniform(-.1,.1), -35.4-1.15*i+r.uniform(-.1,.1)
        parasol(p,x,d,.5,.86,doek[(i+k)%2])
        tafel(p,x+.06,d-.08,r.uniform(-.5,.5),2)
q = Vak(None,*VOOR[:2],0.,VOOR[2])
for i in range(9):                        # and in front of the houses
    for k in (0,1):
        x, d, _ = q.point(.5+1.05*i+.3*k,-1.1-.95*k)
        parasol(p,x,d,.46,.84,doek[(i+k)%2])
        tafel(p,x+.06,d-.08,r.uniform(-.5,.5),r.choice((1,2,2)))
for i,(x,d,a) in enumerate(((.6,-53.2,.12),(2.4,-54.4,.16),(4.3,-54.2,.1),(6.2,-54.,.05),(8.1,-53.8,.12),(10.,-53.4,.1),(3.3,-57.,.12),(5.3,-56.8,.08),(7.3,-56.6,.12))):
    kraam(p,x,d,a,'b8322a' if i%2 else '3f6f5a',w=1.2)
    wandel += [(x-.5+k,d-.8,.01,n) for k,n in ((.1,1),(.7,2))]
    if i%2 == 0:
        lichten.append(((x,d-.5,grond(d)+.5),.6))
masten = [(-.1,-55.9),(3.6,-55.6),(7.2,-55.3),(10.7,-55.)]                 # strings of lights over the market and the terrace at the water
for x,d in masten:
    p.vertical(x,d,grond(d),grond(d)+1.75,.026,'Gietijzer',.018,n=5)
for (x,d),(X,D) in zip(masten,masten[1:]):
    slinger(p,(x,d,grond(d)+1.72),(X,D,grond(D)+1.72),.32,11)
masten = [(-.95,-35.),(2.75,-35.3),(-.85,-39.5),(2.7,-39.4)]
for x,d in masten:
    p.vertical(x,d,grond(d),grond(d)+1.55,.024,'Gietijzer',.017,n=5)
for i,j in ((0,1),(2,3),(0,3),(1,2)):
    slinger(p,(*masten[i],grond(masten[i][1])+1.52),(*masten[j],grond(masten[j][1])+1.52),.22,9)
for x,d,k in ((.2,-37.4,.8),(1.9,-36.2,.8)):
    lichten.append(((x,d,grond(d)+.72),k))
for u in (1.4,4.6,7.8,11.):
    x, d, _ = q.point(u,-1.45)
    lichten.append(((x,d,grond(d)+.7),.8))
draaiorgel(p,.85,-49.9,.06)
wandel += [(.1,-51.2,.03,1),(.8,-51.5,.03,2),(1.6,-51.1,.03,1)]
def pomp(p, x, d):
    """The town pump: a stone pillar on a step, with a lantern."""
    q = Vak(p,x,d,grond(d),.2)
    lathe(q,0,0,[(0,.62),(.1,.62),(.1,.5),(.2,.5)],'Arduin',8,pi/8)
    q.block(0,0,.62,.32,.32,.86,'Hardsteen')
    q.block(0,0,1.07,.42,.42,.07,'Arduin')
    lathe(q,0,0,[(1.1,.17),(1.22,.2),(1.36,.06),(1.42,.03)],'Hardsteen',8,pi/8)
    q.vertical(0,0,1.4,1.62,.018,'Gietijzer',n=5)
    lathe(q,0,0,[(1.62,.05),(1.78,.085)],'opal',4,pi/4)
    lathe(q,0,0,[(1.78,.11),(1.88,.014)],'Gietijzer',4,pi/4)
    q.tube((-.16,0,.84),(-.32,0,.8),.03,'Goud',n=6)
    q.tube((.16,0,.95),(.36,-.1,.6),.022,'Gietijzer',n=4)
    q.block(-.36,0,.3,.3,.34,.22,'Hardsteen')


pomp(p,.95,-44.5)
for i in range(7):                        # tubs with shrubs along the terrace and the fronts
    pot(p,1.95+.02*(i%2),-34.8-.95*i,.02,1.9)
for i in range(12):
    x, d, _ = q.point(.35+1.2*i,-.34)
    pot(p,x,d,.02,1.5)
p.draw('Terrassen en markt',0,0,0)
for n,oever,s0,s1,o0,o1 in ((30,oost,4.,oost.lengte-4.,.5,3.),(34,west,4.,T0,.5,3.),(34,west,T0,west.lengte-24.,.5,3.)):
    for _ in range(n):
        x, d, _a = oever.at(r.uniform(s0,s1),r.uniform(o0,o1))
        wandel.append((x,d,grond(d)+.03,r.choice((1,2,2,3))))
for _ in range(26):
    wandel.append((r.uniform(9.,21.),r.uniform(-10.,-2.),.02,r.choice((1,2,3))))
for _ in range(12):
    wandel.append((r.uniform(0.,10.),r.choice((r.uniform(-52.2,-51.6),r.uniform(-58.4,-55.8))),.02,r.choice((1,2,2))))
strollers('Amersfoorters',9,wandel,zomer,.46)
p = city_parts()
for u,m in ((-1.2,'3f6a8f'),(.7,'c9503f')):
    x, d, z = brug.point(u,-.3 if u > 0 else .3,brugdek(u)+.02)
    fiets(p,x,d,brug.hoek+(0. if u > 0 else pi),z,k=1.35,rijder=m)
for x,d,a,m in ((3.9,-3.1,-.7,'c9503f'),(5.1,-3.3,2.5,'39506a'),(8.4,-9.4,-1.5,'e2ad55'),(8.9,-15.,1.6,'5e7f63'),(-.3,-46.2,1.5,'3f6a8f'),(.5,-51.2,-1.6,'d98a70'),(-.2,-55.4,1.7,'eff0ea'),
                  (-9.4,-12.6,1.6,'c9503f'),(-9.8,-33.,-1.5,'eff0ea'),(-9.2,-41.4,1.5,'8d5f86')):
    fiets(p,x,d,a,grond(d)+.035,k=1.35,rijder=m)
for x0,d0,a,n in ((-.15,-41.4,1.52,14),(2.1,-45.6,1.7,8),(9.7,-11.4,0.,16),(9.4,-40.4,.1,10),(-8.75,-34.6,1.55,10),(11.9,-1.7,-.16,14),(16.4,-2.4,-.16,16)):      # parked in racks
    for i in range(n):
        if r.random() < .9:
            fiets(p,x0+.19*i*cos(a),d0+.19*i*sin(a),a+pi/2+r.uniform(-.1,.1),grond(d0)+.035,k=1.35)
for s in stappen(3.,oost.bij(d=-33.),1.5):       # cars along the houses of the left bank
    if r.random() < .55:
        x, d, a = oost.at(s,3.5)
        auto(p,x,d,a+(0. if r.random() < .5 else pi),z=.03)
for x,d,a in ((-9.6,-15.6,1.6),(-9.4,-10.4,1.62),(10.6,-24.2,.0),(13.,-24.4,.0),(15.4,-24.2,pi),(9.2,-27.6,.9)):
    auto(p,x,d,a,z=.03)
p.draw('Fietsen en auto’s',0,0,0)
for i,(x,d,z,w,m) in enumerate(vlaggen):
    tricolour('Vlag %d'%(i+1),x,d,z,w,m,.3-.14*(i%3))


group('20  •  Licht')
p = city_parts()
for i,s in enumerate(stappen(12.,oost.lengte-3.,4.4)):
    lantaarn(p,*oost.at(s,.62)[:2],1.15,1.3 if i%4 != 2 else 0.)
for i,s in enumerate(stappen(4.,west.bij(d=-70.),4.4)):
    lantaarn(p,*west.at(s,.62)[:2],1.15,1.3 if i%4 != 2 else 0.)
for s in stappen(oost.bij(d=-57.),oost.bij(d=-14.),8.4):                   # along the houses of the left bank
    lantaarn(p,*oost.at(s,4.75)[:2],1.15,1.2)
for x,d,k in ((11.4,-4.2,1.3),(15.6,-5.,1.3),(19.8,-4.4,1.3),(12.4,-24.6,1.2),(17.4,-24.8,1.2),(10.4,-39.2,1.2),(15.2,-38.9,1.2)):
    lantaarn(p,x,d,1.15,k)
p.draw('Lantaarns',0,0,0)
for (x,d,z),k in lichten:
    # The lantern glass shows in the water, not the light source inside it.
    lamp('Amersfoort • licht',xyz(x,d,z),42.*k,.1,'ffc47c').visible_glossy = False
for a,b,k in (((-7.6,-9.4,1.2),plek(-3.2,0.)+(3.4,),190.),((5.8,-8.6,1.4),plek(3.2,0.)+(3.4,),190.),((-1.2,-11.,.4),plek(0.,0.)+(3.,),170.),((7.6,-6.4,1.6),plek(6.1,.4)+(2.6,),130.)):
    lamp('Schijnwerper',xyz(*a),k,.5,'ffe2ba',xyz(*b)).visible_glossy = False


# The ground and the water come last: the quays and the wakes are known now.
bodem()
erf.draw('Compacted gravel',0,0,0)
zerk.draw('Quay coping',0,0,0)
wand.draw('Kaaimuren',0,0,0)
water_leggen()
