"""Leiden on the third of October. The post mill De Put beside its white drawbridge and the old harbour of the Galgewater, looking east (92 degrees).

The order from left to right is the one seen from about 500 m west of the mill, with the angles and distances pressed together. Bearings from there, worked
out from coordinates known by heart (some 10 degrees off at worst): the tower mill De Valk (67), De Put with the drawbridge (83), the dome of the Marekerk (87),
the mound of the castle (97), the tower of the town hall (100), the Hooglandse Kerk (101), the Pieterskerk (112) and the old university with the botanical
garden (115). The Morspoort stands north, that is left, of the mill. Both big churches show their west front and their north side, the choirs point away to the
left. The long front of the town hall looks south-south-west in truth, here it is turned some 25 degrees towards the viewer.
Drawn from memory without photographs: sizes, colours and details are assumptions. In truth the museum ships lie east of the bridge, behind the mill; here the
harbour lies in front of it. The rows of houses, the ships, the fair on the quay and the near left bank are invented.
"""
from bisect import bisect_right
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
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
from dutch_gables import gabled_roof, spiegel
from hillside import TreeSpan, color, foliage, key, moments

lot, peil, KIM = Random(1574), -.8, .419   # the year of the relief, the water below the quays, the horizon in the frame
lens = bd.Lens()
grond = lens.recede(9.,0.,176.,KIM+.0015)  # one ground from the quays to the end of the polder

for name,tone,shade in (
        ('Wit','f5f1e6','dcd6c8'), ('Creme','eadfc6','cdbf9f'), ('Klinkers','b08d74','866553'), ('Kinderkopjes','99928a','6f6a66'), ('Kade','b3aba0','8d877f'),
        ('Stoep','c6beb2','a29a8f'), ('Arduin','9fa2a2','777b7e'), ('Gras','7f9d4e','567538'), ('Vlonder','a58a66','77603f'), ('Grind','d3c5a7','ae9f82'),
        ('Natuursteen','d5cab3','ada082'), ('Hardsteen','a9aca8','7f8584'), ('Grijssteen','b7b4aa','8c8a83'), ('Kerksteen','a58d72','7c6650'),
        ('Kerksteen licht','d2c5ab','aa9c80'), ('Beton','cfcabf','aaa499')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade in (('Baksteen','a5533b','773728'), ('Baksteen donker','7f4336','572d26'), ('Baksteen licht','bd7f5c','925840'), ('Baksteen bruin','8d6650','664636'),
                        ('Baksteen geel','cba87a','a18355'), ('Kaaimuur','8a6152','624339'), ('Molensteen','a35a41','77402e'), ('Poortsteen','cfb183','a48a5e'), ('Pietersteen','a0644a','744333')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade,course in (('Leien','5b6675','3c4754',.115), ('Lood','8a949d','626d77',.3), ('Molenkap','5a4a3e','3b3029',.13)):
    city_bond(surface(name,tone,.6,texture=(shade,(1.2,1.4,2.1),.02)),course=course)
for name,tone,shade in (('Pannen','c4603c','90432c'), ('Pannen donker','94503c','683629'), ('Pannen zwart','55565d','383a41'), ('Pannen oud','ae6a4b','7c4735')):
    city_pantiles(name,tone,shade,rib=.13,course=.1)
for name,tone,rough,metal in (
        ('Gietijzer','2c3536',.45,.35), ('Rood','c4362a',.5,0.), ('Rubber','26282b',.8,0.), ('Eik','7a5638',.6,0.), ('Mast','b57c42',.4,0.),
        ('Teer','2a2b30',.5,.05), ('Zink','9aa3a8',.45,.2), ('Haag','4f6f3a',.9,0.), ('Zeil','fbf3e0',.7,0.), ('Tanzeil','9a4f30',.75,0.), ('Tanzeil licht','a95b38',.75,0.),
        ('Bruin doek','74402e',.75,0.), ('Bruin doek 2','834b36',.75,0.), ('Doek','f3e7cd',.75,0.), ('Doek 2','e8d8b6',.75,0.),
        ('Scheepsgroen','2f5a45',.45,.05), ('Scheepsrood','8f2f28',.45,.05), ('Scheepsblauw','2b4b70',.45,.05), ('Scheepsbruin','6b4430',.45,.05), ('Scheepsgrijs','6f7b84',.45,.05),
        ('Mosterd','e0ab3e',.5,0.), ('Goud','f0bd55',.3,.7), ('Antraciet','3c4249',.5,.1), ('Galmgat','3d4048',.8,0.), ('Roede','6a2f25',.55,0.), ('Hekwerk','8d4a34',.6,0.),
        ('Molenwit','fbf8ef',.5,0.), ('Molengroen','2f6a50',.45,0.), ('Brugwit','f7f5ee',.45,0.), ('Hutspot','dd8a35',.7,0.), ('Kool','5a5f3f',.8,0.)):
    surface(name,tone,rough,metal)


def planken(name, tone, shade, bord=.12, schaduw='857b74', kracht=.8):
    """Weatherboards. The shadow of each lap follows the height and turns every corner."""
    nt = surface(name,tone,.62,texture=(shade,(2.4,2.4,.7),.003)).node_tree
    new, link = nt.nodes.new, nt.links.new
    bs = nt.nodes['Principled BSDF']
    split, rijen, lap_ = new('ShaderNodeSeparateXYZ'), new('ShaderNodeMath'), new('ShaderNodeMath')
    link(new('ShaderNodeNewGeometry').outputs['Position'],split.inputs[0])
    rijen.operation, lap_.operation = 'DIVIDE', 'FRACT'
    rijen.inputs[1].default_value = bord
    link(split.outputs['Z'],rijen.inputs[0])
    link(rijen.outputs[0],lap_.inputs[0])
    ramp = new('ShaderNodeValToRGB')
    a, b = ramp.color_ramp.elements
    a.position, b.position = .1, .3
    a.color, b.color = color(schaduw), (1.,1.,1.,1.)
    link(lap_.outputs[0],ramp.inputs[0])
    mix = new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = kracht
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])


planken('Molenhout','6b4f3c','4c372a',.15)
planken('Loodshout','5f4a3a','43342a',.13)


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
gloed('Peertje','ffd08a','fff1d2',day=.25,evening=2.2,dusk=3.4,night=3.6,dawn=1.2)
gloed('Vuur','ff7a2c','8a3a1c',day=1.2,evening=2.4,dusk=2.8,night=2.8,dawn=1.6)
gloed('Kas','ffc070','a3bcc4',day=0.,evening=.12,dusk=.5,night=.6,dawn=.15)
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


group('09  •  Galgewater')
MX, MD, MT, MS = -6.2, -.5, .5, 1.08      # De Put, how far its sails look to the right of the viewer, and its scale
buiten = Oever([(-10.9,-92.),(-10.9,-60.),(-11.,-36.),(-11.3,-20.),(-12.4,-13.4),(-15.6,-8.8),(-20.4,-5.2),(-25.4,-1.2),(-32.,4.4),(-46.,16.)])            # the near left bank and the outer side of the moat
stad_ = Oever([(-46.,28.),(-34.,18.),(-26.,11.6),(-19.8,6.8),(-15.2,2.9),(-11.6,-.8),(-9.2,-3.7),(-6.4,-5.2),(-3.8,-4.6),(-2.6,-2.6),(-2.4,.6),(-2.3,6.),(-2.,12.),(-1.5,18.),(-.9,22.4),
               (.2,24.),(2.6,24.3),(4.8,24.),(5.8,22.4),(5.9,18.),(5.7,12.),(5.5,6.),(5.5,1.6),(6.3,-.4),(8.6,-1.4),(11.6,-1.8),(13.2,-3.),(13.3,-6.),(12.5,-10.),(11.3,-15.),(9.8,-20.5),
               (8.,-26.),(6.1,-31.),(4.2,-36.),(2.6,-41.5),(1.5,-48.),(1.1,-56.),(.9,-66.),(.8,-92.)])
omtrek = [*buiten.punten,*stad_.punten]
KOP = stad_.bij(x=2.6)                    # the quay at the head of the canal
MOND = stad_.bij(x=-3.8)                  # the mouth of the canal, on the left
BRUG_L, BRUG_R = stad_.bij(d=2.2,vanaf=MOND), stad_.bij(d=2.2,vanaf=KOP)         # the two ends of the drawbridge
HOEK = stad_.bij(d=-3.2,vanaf=KOP)        # the corner where the quay of the fair begins
RECHTS = lambda d: stad_.bij(d=d,vanaf=HOEK)
GRACHT = lambda d: stad_.bij(d=d,vanaf=KOP)


def nat(X, D, rand):
    """Which of the points lie within an outline."""
    binnen = np.zeros(X.shape,bool)
    for (x,d),(p,q) in zip(rand,rand[1:]+rand[:1]):
        if d != q:
            binnen ^= ((D < d) != (D < q)) & (X < (p-x)*(D-d)/(q-d)+x)
    return binnen


VAART = []                                # moving boats: bow, course, length, half width and strength of the wake
ZON = 6.3                                 # the evening sun stands this far to the right in the frame, the dawn sun to the left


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
    xs, ds = np.arange(-40.,15.,stap), np.arange(-82.,26.,stap)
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
    ob = mesh('Galgewater',points,back.reshape(-1,4).tolist(),'Fjord',True)
    u = x*distance/(distance*cos(tilt)**2+d*cos(tilt)+(distance*sin(tilt)+target-peil)*sin(tilt))
    licht = lambda plek: np.exp(-((u-plek)/(.9+.03*np.maximum(0.,-d)))**2)*np.clip((d+60.)/40.,0.,1.)
    for label,waarde in (('Schuim',F),('Avond',licht(ZON)),('Ochtend',licht(-ZON)*np.clip((-d-6.)/12.,0.,1.))):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',waarde.astype(np.float32))


nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .018
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .085
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('27434a'), color('5d8286')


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
for label,deel in (('Avond',dict(evening=1.3,dusk=.15)),('Ochtend',dict(dawn=.7))):
    k = knoop('Math',knoop('Attribute',attribute_name=label).outputs['Fac'],0.,operation='MULTIPLY')
    for f,m in moments:
        key(k.inputs[1],'default_value',deel.get(m,0.),f)
    zonpad.append(k.outputs[0])
nt.links.new(knoop('Math',knoop('Math',*zonpad,operation='ADD').outputs[0],korrel((1.5,4.2,1.),.52,.7),operation='MULTIPLY').outputs[0],shader.inputs['Emission Strength'])
shader.inputs['Emission Color'].default_value = color('ffc98a')
wit = knoop('BsdfDiffuse',color('eef6f5'))
menging = knoop('MixShader',knoop('Math',knoop('Attribute',attribute_name='Schuim').outputs['Fac'],korrel((4.6,4.6,1.),.24,.64),operation='MULTIPLY').outputs[0],shader.outputs[0],wit.outputs[0])
nt.links.new(menging.outputs[0],nt.nodes['Material Output'].inputs['Surface'])


def vlakte(p, binnen, buiten_, delen, m, z=0.):
    """Ground between two lines with as many points. m may be a function of (x, d)."""
    for a,A,b,B in zip(binnen,buiten_,binnen[1:],buiten_[1:]):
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
GEVEL = 2.5                               # from the water to the fronts along the canal


def in_stad(x, d):
    """Where the streets of the old town lie, behind the fronts along the canal and the gardens along the moat."""
    return (stad_.ver(x,d) > GEVEL+3.7) & (d > 10.5)


VLAKKEN = [('Klinkers',[(-2.,-4.),(44.,-4.),(44.,-96.),(-2.,-96.)])]                # outlines on the land and what lies there, the last one wins


def rondom(punten, rond=3):
    """Round the corners of a closed outline."""
    for _ in range(rond):
        punten = [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(punten,punten[1:]+punten[:1]) for t in (.25,.75)]
    return punten


def bodem():
    """The land from the shores to the streets of the town, cut along the quays and the edges of the lawns."""
    from mathutils.geometry import delaunay_2d_cdt
    punten, randen = [], []
    for rand in (omtrek,*(q for _,q in VLAKKEN)):
        n, k = len(punten), len(rand)
        punten.extend(Vector(p) for p in rand)
        randen.extend((n+i,n+(i+1)%k) for i in range(k))
    for j,d in enumerate(np.arange(-80.,44.,1.6)):
        punten.extend(Vector((x+.8*(j%2),d)) for x in np.arange(-46.,40.,1.6))
    vs, _, fs, *_ = delaunay_2d_cdt(punten,randen,[],0,1e-4)
    P = np.array([v[:] for v in vs])
    drie = np.array([f for f in fs if len(f) == 3])
    x, d = P[drie].mean(1).T
    ver = np.maximum(buiten.ver(x,d),stad_.ver(x,d))
    binnen = in_stad(x-3.*np.sign(x),d-3.)
    goed = ~nat(x,d,omtrek) & (np.abs(x+3.) < 41.) & (np.abs(d+18.) < 60.) & ~binnen & (ver < 40.)
    soort = np.zeros(len(x),int)
    for i,(_,rand) in enumerate(VLAKKEN):
        soort[nat(x,d,rand)] = i+1
    p = city_parts()
    for f,i in zip(drie[goed],soort[goed]):
        p.face([(float(u),float(v),grond(float(v))) for u,v in P[f]],VLAKKEN[i-1][0] if i else 'Kinderkopjes')
    p.draw('Road bed',0,0,0)


for oever in (buiten,stad_):              # the quay walls and their coping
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


group('11  •  De Put')
NAAF, VLUCHT = 6.5, 4.3                   # height of the axle and length of a sail


def wiek(k, hoek, y, naaf=NAAF, L=VLUCHT, hout=('Roede','Hekwerk','Molenwit'), doek=('Bruin doek','Bruin doek 2'), zeil=.46, latten=17):
    """One sail in the plane v = y: a stock, boards on the side that leads, a lattice and the cloth on its inner part. The mill turns counterclockwise."""
    c, s, e = cos(hoek), sin(hoek), L/4.3
    op = lambda t,u,v=0.: (t*c-u*e*s,y+v*e,naaf+t*s+u*e*c)

    def plaat(q, m):
        k.face(q,m)
        k.face([(a,b+.014,h) for a,b,h in q[::-1]],m)
    k.tube(op(0.,0.),op(L,0.),.1*e,hout[0],.055*e,n=4)
    for i in range(4):                                                     # the leading boards in four pieces
        a, b = L*(.17+.205*i), L*(.17+.205*(i+1)-.006)
        plaat([op(a,.05,-.035),op(b,.05,-.035),op(b,.23-.01*i,-.085),op(a,.24-.01*i,-.085)],hout[2])
    for j in range(latten):
        t = L*(.16+.83*j/(latten-1))
        k.tube(op(t,.0),op(t,-.7),.018*max(e,.8),hout[1],n=3)
    for u in (-.24,-.47,-.7):
        k.tube(op(.16*L,u),op(.99*L,u),(.019 if u < -.6 else .014)*max(e,.8),hout[1],n=3)
    n = 6                                                                  # the cloth is set for a part of the length
    for i in range(n if zeil else 0):
        for j in range(3):
            a, b = L*(.19+zeil*i/n), L*(.19+zeil*(i+1)/n)
            u, v = -.05-.61*j/3, -.05-.61*(j+1)/3
            bol = lambda t,w: -.038-.05*sin(pi*(-w-.05)/.61)*sin(pi*min(1.,max(0.,(t/L-.19)/zeil)))**.5
            plaat([op(a,v,bol(a,v)),op(b,v,bol(b,v)),op(b,u,bol(b,u)),op(a,u,bol(a,u))],doek[j%2])


def de_put(p, x, d):
    """The post mill: a body of dark boards that turns on a post, above a round house of brick. Stairs and tail pole stand behind it."""
    b = Vak(p,x,d,grond(d),0.,MS)
    straal = lambda z: 2.02-.075*z
    lathe(b,0,0,[(-.4,straal(-.4)),(2.24,straal(2.24))],'Molensteen',40)
    lathe(b,0,0,[(-.06,2.09),(.2,2.075),(.24,2.0)],'Hardsteen',40)
    lathe(b,0,0,[(2.06,1.9),(2.1,1.95),(2.26,1.96)],'Baksteen donker',40)
    lathe(b,0,0,[(2.2,2.12),(2.27,2.13),(2.92,.7),(2.96,.6)],'Molenkap',28)   # its low round roof
    for a in (-1.25,-.62,.62,1.25):
        boograam(Vak(b,0,0,0,a),0,-straal(.9)-.004,.9,.4,.66,'Molenraam')
    f = Vak(b,0,0,0,.02)                                                   # the door to the quay
    boograam(f,0,-straal(0.)-.006,.05,.62,1.3,'Molengroen',roeden=False)
    vlak(f,-.012,.012,.05,1.24,-straal(0.)-.042,'Molenwit')
    f.block(0,-straal(0.)-.17,.02,.86,.32,.06,'Hardsteen')
    b.vertical(0,0,2.7,3.3,.24,'Eik',n=8)
    k = Vak(b,0,0,0,MT)                                                    # the body looks to the right of the viewer
    w, l, z0, z1 = 1.14, 1.62, 3.06, 5.72
    for u in (-.42,.42):
        k.block(u,0,z0-.1,.2,2*l+.1,.22,'Eik')
    k.block(0,0,z0-.16,2.1,.3,.2,'Eik')
    kap = [(1.17,z1),(1.08,6.12),(.93,6.52),(.68,6.88),(.36,7.14),(0.,7.28)]
    omtrek_ = [(-w,z0),(w,z0),(w,z1),*[(u-.04,z) for u,z in kap[1:]],*[(-u+.04,z) for u,z in kap[-2:0:-1]],(-w,z1)]
    polygon(k,omtrek_,-l,2*l,'Molenhout')
    for (u,z),(U,Z) in zip(kap,kap[1:]):                                   # a bent roof of shingles with white barge boards
        for s in (-1,1):
            q = [(s*u,-l-.1,z),(s*u,l+.12,z),(s*U,l+.12,Z),(s*U,-l-.1,Z)]
            k.face(q if s > 0 else q[::-1],'Molenkap')
            for v,t in ((-l-.1,-1),(l+.12,1)):
                # A return under the projecting shingles meets the gable.
                # The narrow white trim alone leaves daylight at the joint.
                k.face([(s*u,v,z),(s*U,v,Z),(s*U*.92,t*(l-.04),Z-.045),
                        (s*u*.92,t*(l-.04),z-.045)][::s*t],'Molenhout')
                k.tube((s*u,v,z),(s*U,v,Z),.055,'Molenwit',n=4)
    for s in (-1,1):                                                       # white corners and a skirt round the foot
        for v in (-l,l):
            k.block(s*w,v,(z0+z1)/2,.1,.1,z1-z0,'Molenwit')
        k.block(s*(w+.012),0,z0+.03,.05,2*l+.1,.12,'Molenwit')
    k.block(0,-l-.014,z0+.03,2*w+.1,.05,.12,'Molenwit')
    f = Vak(k)
    raam(f,-.55,-l,3.62,.36,.44,'Molenwit',2,'Molenraam')
    raam(f,.55,-l,3.62,.36,.44,'Molenwit',2,'Molenraam')
    raam(f,0.,-l,4.7,.4,.46,'Molenwit',2,'Molenraam')
    k.block(0,-l-.05,5.62,1.9,.1,.09,'Molenwit')                           # the beam below the axle and the painted board on it
    polygon(k,[(-.62,5.7),(.62,5.7),(.5,6.02),(0.,6.12),(-.5,6.02)],-l-.09,.09,'Molengroen')
    for s in (-1,1):
        q = Vak(k,0,0,0,s*pi/2)
        raam(q,-.7,-w,3.7,.34,.42,'Molenwit',2,'Molenraam')
        raam(q,.8,-w,4.86,.34,.42,'Molenwit',2,'Molenraam')
        vlak(q,.36,1.02,3.4,4.36,-w-.012,'Molenwit')                       # a hatch
        vlak(q,.42,.96,3.46,4.3,-w-.026,'Molengroen')
    k.tube((0,-l+.2,NAAF),(0,-l-.62,NAAF),.19,'Eik',.17,n=10)
    k.block(0,-l-.48,NAAF,.36,.42,.36,'Roede')
    k.tube((0,-l-.66,NAAF),(0,-l-.76,NAAF),.11,'Goud',n=10)
    for i in range(4):
        wiek(k,.7+i*pi/2,-l-.42-.1*(i%2))
    # A porch, the stairs and the tail pole on the lee side.
    k.block(0,l+.34,3.08,1.5,.62,.08,'Vlonder')
    k.face([(-.8,l,5.),(.8,l,5.),(.8,l+.72,4.62),(-.8,l+.72,4.62)],'Molenkap')
    for s in (-1,1):
        k.vertical(s*.7,l+.6,3.1,4.66,.035,'Molenwit',n=4)
        k.tube((s*.7,l+.62,3.76),(s*.7,l+.02,3.76),.025,'Molenwit',n=4)
        k.tube((s*.36,l+.6,3.06),(s*.36,l+3.1,.1),.06,'Molenwit',n=4)
        k.tube((s*.4,l+.6,3.72),(s*.4,l+3.1,.76),.028,'Molenwit',n=4)
        k.vertical(s*.4,l+3.06,.02,.8,.03,'Molenwit',n=4)
    for i in range(13):
        t = (i+.6)/13
        k.block(0,l+.6+2.5*t,3.06-2.96*t,.7,.17,.035,'Vlonder')
    k.tube((0,l-.4,2.96),(0,l+3.4,.62),.085,'Molenwit',.07,n=6)
    k.tube((-.36,l+3.3,.7),(.36,l+3.3,.7),.05,'Eik',n=6)
    return b


p = city_parts()
de_put(p,MX,MD)
p.draw('De Put',0,0,0)


group('12  •  Bruggen')
def ophaalbrug(p, a, b, w=1.8, hoog=3.35):
    """A white wooden drawbridge with two leaves between the quays, closed. In front of each leaf stands a portal with its balance."""
    (x,d), (X,D) = a, b
    L, turn = hypot(X-x,D-d), atan2(D-d,X-x)
    q = Vak(p,(x+X)/2,(d+D)/2,grond((d+D)/2),turn)
    hier, dek = L/2-1.3, lambda u: .05+.3*(1-min(1.,abs(u)/(L/2+.7))**2)
    us = sorted({*stappen(-L/2-.7,L/2+.7,.4),0.})
    for u,U in zip(us,us[1:]):
        for v0,v1,m in ((-w/2,-w/2+.1,'Brugwit'),(-w/2+.1,w/2-.1,'Vlonder'),(w/2-.1,w/2,'Brugwit')):
            q.face([(u,v0,dek(u)),(U,v0,dek(U)),(U,v1,dek(U)),(u,v1,dek(u))],m)
        for s in (-1,1):                                                   # edge beam
            q.face([(u,s*w/2,dek(u)-.26),(U,s*w/2,dek(U)-.26),(U,s*w/2,dek(U)),(u,s*w/2,dek(u))][::-s],'Brugwit')
        q.face([(u,w/2,dek(u)-.26),(U,w/2,dek(U)-.26),(U,-w/2,dek(U)-.26),(u,-w/2,dek(u)-.26)],'Eik')
    n = round((L+1.2)/.82)
    for s in (-1,1):                                                       # the rail with crosses between the posts
        v = s*(w/2-.05)
        for i in range(n+1):
            u = (i/n-.5)*(L+1.2)
            q.vertical(u,v,dek(u),dek(u)+.56,.03,'Brugwit',n=4)
            if i < n:
                U = ((i+1)/n-.5)*(L+1.2)
                q.tube((u,v,dek(u)+.54),(U,v,dek(U)+.54),.034,'Brugwit',n=4)
                q.tube((u,v,dek(u)+.1),(U,v,dek(U)+.48),.016,'Brugwit',n=3)
                q.tube((u,v+.004,dek(u)+.48),(U,v+.004,dek(U)+.1),.016,'Brugwit',n=3)
    for s in (-1,1):
        q.block(s*(hier+.1),0,(peil-.5)/2-.12,.9,w+.6,-peil+.36,'Kaaimuur')
        q.block(s*(hier+.1),0,-.19,1.,w+.7,.09,'Arduin')
        for t in (-1,1):
            v = t*(w/2+.16)
            q.block(s*hier,v,hoog/2-.06,.19,.19,hoog+.12,'Brugwit')        # the portal, braced to the back
            q.tube((s*(hier+.95),v,-.08),(s*hier,v,1.6),.055,'Brugwit',n=4)
            q.tube((s*hier,t*(w/2+.12),hoog-.62),(s*hier,t*(w/2-.42),hoog-.06),.045,'Brugwit',n=4)
            q.block(s*hier,v,hoog+.13,.28,.26,.1,'Gietijzer')
            v = t*(w/2+.03)
            q.tube((s*.3,v,hoog+.4),(s*hier,v,hoog+.24),.062,'Brugwit',.1,n=4)       # the balance beam
            q.tube((s*hier,v,hoog+.24),(s*(hier+1.75),v,hoog+.02),.095,'Brugwit',.08,n=4)
            q.tube((s*.34,v,hoog+.38),(s*.34,t*(w/2-.03),dek(.34)),.017,'Gietijzer',n=3)
        q.block(s*hier,0,hoog-.02,.2,w+.14,.22,'Brugwit')
        q.block(s*(hier+1.56),0,hoog+.05,.44,w-.06,.3,'Brugwit')
        for u in (.04,.4,.72):
            z = hoog+.4-.16*u
            q.tube((s*(.3+u*(hier-.3)),-w/2-.02,z),(s*(.3+u*(hier-.3)),w/2+.02,z),.034,'Brugwit',n=4)
    return q, dek


p = city_parts()
brug, brugdek = ophaalbrug(p,stad_.at(BRUG_L,.06)[:2],stad_.at(BRUG_R,.06)[:2])
p.draw('Ophaalbrug',0,0,0)


def lantaarn(p, x, d, h=1.1, watt=0., z=None):
    """A lamp post with a lantern on top."""
    z = grond(d) if z is None else z
    p.vertical(x,d,z,z+.14,.045,'Gietijzer',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.019,'Gietijzer',n=5)
    lathe(p,x,d,[(z+h,.032),(z+h+.12,.058)],'opal',4,pi/4)
    lathe(p,x,d,[(z+h+.12,.074),(z+h+.18,.012)],'Gietijzer',4,pi/4)
    if watt:
        lichten.append(((x,d,z+h-.08),watt))


def boogbrug(p, a, b, w, hoog, bogen, banen, palen=(), watt=0., steen='Baksteen', lijst='Natuursteen'):
    """A brick bridge on round arches from a to b. bogen: (middle, half span), banen: strips of the deck, palen: posts along u."""
    L = hypot(b[0]-a[0],b[1]-a[1])
    q = Vak(p,(a[0]+b[0])/2,(a[1]+b[1])/2,grond((a[1]+b[1])/2),atan2(b[1]-a[1],b[0]-a[0]))
    voet = peil+.1
    dek = lambda u: .02+hoog*(1-(2*u/L)**2)

    def welf(u, c, r):
        return voet+(dek(c)-.2-voet)*sqrt(max(0.,1-((u-c)/r)**2))
    us = {-L/2,L/2}
    for c,k in bogen:
        us |= {c+k*cos(pi*i/12) for i in range(13)}
        for s in (-1,1):
            e = [(c+s*k,-w/2,-1.3),(c+s*k,w/2,-1.3),(c+s*k,w/2,voet),(c+s*k,-w/2,voet)]
            q.face(e if s < 0 else e[::-1],'Baksteen donker')
        for t in (-1,1):                                                   # the ring of the arch
            for i in range(12):
                p0, p1 = ((c+k*cos(pi*j/12),k*cos(pi*j/12)) for j in (i,i+1))
                h0, h1 = welf(p0[0],c,k), welf(p1[0],c,k)
                f = [(p0[0],t*(w/2+.02),h0),(p0[0]+.1*p0[1]/k,t*(w/2+.02),h0+.13),(p1[0]+.1*p1[1]/k,t*(w/2+.02),h1+.13),(p1[0],t*(w/2+.02),h1)]
                q.face(f if t > 0 else f[::-1],lijst)
    us = sorted(us)
    for s,t in zip(us,us[1:]):
        boog = next(((c,k) for c,k in bogen if abs((s+t)/2-c) < k),None)
        S, T = (welf(s,*boog),welf(t,*boog)) if boog else (-1.3,-1.3)
        for v0,v1,m in banen:
            q.face([(s,v0,dek(s)),(t,v0,dek(t)),(t,v1,dek(t)),(s,v1,dek(s))],m)
        q.face([(s,-w/2,S),(t,-w/2,T),(t,-w/2,dek(t)),(s,-w/2,dek(s))],steen)
        q.face([(t,w/2,T),(s,w/2,S),(s,w/2,dek(s)),(t,w/2,dek(t))],steen)
        if boog:
            q.face([(s,w/2,S),(t,w/2,T),(t,-w/2,T),(s,-w/2,S)],'Baksteen donker')
    n = round(L/.42)
    for s in (-1,1):
        for i in range(n):
            u, t = ((i+k)/n*L-L/2 for k in (0,1))
            v, e = s*(w/2-.05), .3
            q.face([(u,v-.05*s,dek(u)),(t,v-.05*s,dek(t)),(t,v-.05*s,dek(t)+e),(u,v-.05*s,dek(u)+e)][::-s],steen)
            q.face([(u,v+.05*s,dek(u)),(t,v+.05*s,dek(t)),(t,v+.05*s,dek(t)+e),(u,v+.05*s,dek(u)+e)][::s],steen)
            q.face([(u,v-.08,dek(u)+e),(t,v-.08,dek(t)+e),(t,v+.08,dek(t)+e),(u,v+.08,dek(u)+e)],lijst)
        for u in palen:
            q.block(u,s*(w/2-.05),dek(u)+.2,.24,.24,.5,lijst)
            x, d, z = q.point(u,s*(w/2-.05),dek(u)+.44)
            lantaarn(p,x,d,.72,watt if s < 0 else 0.,z)
    return q, dek


def morspoort(p, x, d, turn):
    """The western gate of the town: a low square block of yellow brick and stone under a dome with a lantern."""
    q, m, licht, w, h = Vak(p,x,d,grond(d),turn), 'Poortsteen', 'Natuursteen', 2.9, 2.35
    q.block(0,0,h/2-.3,w,w,h+.6,m)
    q.block(0,0,.08,w+.12,w+.12,.24,'Hardsteen')
    q.block(0,0,h-.34,w+.06,w+.06,.07,licht)
    q.block(0,0,h+.03,w+.3,w+.3,.1,licht)
    q.block(0,0,h+.11,w+.18,w+.18,.08,'Hardsteen')
    for f,span,uit,k in zijden(q,w,w,-1.1):
        for s in (-1,1):                                                   # corner blocks
            for i in range(8):
                f.block(s*(w/2-.17+.03*(i%2)),-uit-.012,.3+.235*i,.34-.06*(i%2),.05,.2,licht)
        if k%2 == 0:
            boograam(f,0,-uit-.02,.0,1.06,1.5,'Galmgat',licht,roeden=False)
            for s in (-1,1):
                f.block(s*.72,-uit-.05,.86,.24,.12,1.52,licht)
            f.block(0,-uit-.06,1.72,1.86,.16,.16,licht)
            polygon(f,[(-.95,1.8),(.95,1.8),(0.,2.24)],-uit-.12,.14,licht)
        else:
            for u in (-.6,.6):
                raam(f,u,-uit,.82,.36,.66,licht,2)
    voet = Vak(q,0,0)
    schilddak(voet,w,w,h+.15,.62,'Leien',.04)
    lathe(q,0,0,[(h+.3,.98),(h+1.18,.98)],m,8,pi/8)
    lathe(q,0,0,[(h+1.14,1.06),(h+1.24,1.08),(h+1.28,1.04)],licht,8,pi/8)
    for k in range(8):
        f = Vak(q,0,0,0,k*pi/4)
        boograam(f,0,-.98*cos(pi/8)-.004,h+.72,.3,.36,'Lichtraam',licht,roeden=False)
    lathe(q,0,0,[(h+1.26,1.02),(h+1.5,.98),(h+1.76,.82),(h+1.98,.54),(h+2.08,.3)],'Lood',16)
    achtkant(q,h+2.04,h+2.5,.25,'Wit',.04)
    lathe(q,0,0,[(h+2.56,.32),(h+2.68,.27),(h+2.8,.12),(h+3.1,.012)],'Lood',8,pi/8)
    lathe(q,0,0,[(h+2.94,.01),(h+2.99,.055),(h+3.04,.01)],'Goud',8)
    return q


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
    if kern:
        lathe(b,0,0,[(z0-.02,kern*r),(z1,kern*r)],kernkleur,8,pi/8)


PX, PD, PT = -11.1, 6.3, -.79             # the Morspoort looks out over the moat
p = city_parts()
morspoort(p,PX,PD,PT)
p.draw('Morspoort',0,0,0)
poortweg = Vak(None,PX,PD,0.,PT)          # its bridge runs straight on from the gate
v0 = next(v for v in np.arange(-1.,-12.,-.05) if stad_.ver(*poortweg.point(0.,v)[:2]) < .1)
v1 = next(v for v in np.arange(v0-1.,-30.,-.05) if buiten.ver(*poortweg.point(0.,v)[:2]) > .1)
p = city_parts()
l_ = (v0-v1)/3
boogbrug(p,poortweg.point(0.,v1)[:2],poortweg.point(0.,v0)[:2],1.7,.5,[(i*l_,.41*l_) for i in (-1,0,1)],((-.85,-.5,'Stoep'),(-.5,.5,'Klinkers'),(.5,.85,'Stoep')),(-1.5*l_+.2,1.5*l_-.2),0.)
p.draw('Morspoortbrug',0,0,0)
p = city_parts()                          # a stone bridge on three arches further up the canal
q, _dek = boogbrug(p,stad_.at(stad_.bij(d=17.4,vanaf=MOND),.05)[:2],stad_.at(GRACHT(17.4),.05)[:2],1.5,.52,((0.,1.42),(-2.62,.86),(2.62,.86)),((-.75,-.46,'Stoep'),(-.46,.46,'Klinkers'),(.46,.75,'Stoep')),(-3.3,0.,3.3),.9)
for u,m in ((-1.6,'c8322c'),(-1.3,'f4f1ea'),(.9,'3f6a8f'),(2.,'e2ad55')):
    mens(q,u,-.5,_dek(u),m,.44)
p.draw('Grachtbrug',0,0,0)


group('13  •  Galgewater')
muren = ('Baksteen','Baksteen donker','Baksteen licht','Baksteen bruin','Baksteen','Creme','Baksteen donker','Wit','Baksteen geel')
daken = ('Pannen','Pannen donker','Pannen','Pannen oud','Pannen zwart','Pannen')
doeken = ('c8392c','2f6f8f','3f8f6a','d9a441','8f2f28','35506b')


def rij(p, plek, breedtes, seed, l=(3.1,3.7), h=(1.75,2.2), lagen=None, stijlen=('trap','hals','klok','trap','tuit','lijst'), fijn=2, cafe=0., eerste=None):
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
        huis(p,x,d,t,w,e,k,lagen or max(2,round(k/.64)),kleur[0],kleur[1],kleur[2],lijst='Natuursteen' if kleur[0] in ('Wit','Creme') else r.choice(('Wit','Wit','Creme')),
             fijn=fijn,kapellen=r.choice((1,2)) if kleur[2] == 'lijst' else 0,schouwen=r.choice((1,1,2)),cafe=r.choice(doeken) if r.random() < cafe else None,
             band=r.choice((None,None,'Creme')),spek=kleur[2] == 'trap' and kleur[0] in ('Baksteen','Baksteen donker') and fijn > 1,
             luiken=r.choice((None,None,None,'2f5a45','8f2f28')) if kleur[0] in ('Wit','Creme','Baksteen geel') else None)
    return s


def lijn(oever, s0, s1, o):
    """The line of the fronts, o metres behind the water."""
    return Oever([oever.at(s,o)[:2] for s in stappen(s0,s1,.6)],0)


kade_r = Oever([(7.5,2.1),(10.6,1.9),(14.4,1.7),(18.6,1.),(25.,-.4),(32.,-2.2)],2)       # the fronts on the far quay, right of the bridge
p, s0 = city_parts(), .0
for w,l,h,lagen,muur_,dak,stijl,rise,look in (
        (1.95,3.3,2.05,3,'Baksteen','Pannen','trap',1.35,dict(lijst='Natuursteen',spek=True)),
        (1.7,3.1,1.9,3,'Baksteen donker','Pannen donker','hals',1.15,dict(lijst='Wit')),
        (2.1,3.2,1.75,2,'Creme','Pannen','klok',1.1,dict(lijst='Natuursteen',luiken='2f5a45')),
        (1.8,3.3,2.15,3,'Baksteen bruin','Pannen','trap',1.25,dict(lijst='Natuursteen')),
        (2.2,3.,1.8,2,'Baksteen licht','Pannen zwart','lijst',1.05,dict(kapellen=2,schouwen=2)),
        (1.75,3.2,2.,3,'Baksteen donker','Pannen','hals',1.2,dict(lijst='Wit',band='Creme')),
        (2.,3.3,1.85,2,'Baksteen','Pannen oud','trap',1.3,dict(lijst='Natuursteen',spek=True)),
        (1.8,3.1,1.95,3,'Wit','Pannen','tuit',1.1,dict(lijst='Natuursteen',luiken='8f2f28')),
        (2.1,3.2,1.8,2,'Baksteen bruin','Pannen donker','klok',1.1,dict(lijst='Wit')),
        (1.8,3.2,2.05,3,'Baksteen','Pannen','trap',1.2,dict(lijst='Natuursteen'))):
    x, d, t = kade_r.at(s0+w/2,l/2)
    huis(p,x,d,t,w,l,h,lagen,muur_,dak,stijl,rise,**look)
    s0 += w+.01
p.draw('Galgewater • gevels',0,0,0)
GL0, GL1 = stad_.bij(d=5.4,vanaf=MOND), stad_.bij(d=20.6,vanaf=MOND)       # the two sides of the canal
GR0, GR1 = GRACHT(20.6), GRACHT(5.4)
links_, rechts_ = lijn(stad_,GL0,GL1,GEVEL), lijn(stad_,GR0,GR1,GEVEL)
p = city_parts()
rij(p,links_.at,(1.75,1.6,1.9,1.7,1.55,1.8,1.65,1.7),61,h=(1.75,2.15),eerste=(('Baksteen','Pannen','trap'),('Creme','Pannen donker','klok')))
rij(p,rechts_.at,(1.7,1.6,1.8,1.65,1.75,1.55,1.8),67,h=(1.35,1.6),stijlen=('trap','hals','klok','tuit'))
p.draw('Gracht • gevels',0,0,0)
p = city_parts()                          # left of the head of the canal
rij(p,lambda s,terug: (-6.2+s,26.4+terug,0.),(1.6,1.5,1.7),73,l=(2.6,3.),h=(1.45,1.7),fijn=1)
rij(p,lambda s,terug: (6.6+s,25.8+terug,.05),(1.6,1.5),74,l=(2.4,2.7),h=(1.4,1.6),fijn=1)
p.draw('Kop van de gracht • gevels',0,0,0)


group('14  •  Kerken en burcht')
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


def pinakels(b, r, z, h, m, n=8, rot=pi/8, dik=.045):
    for k in range(n):
        a = rot+2*pi*k/n
        lathe(b,r*cos(a),r*sin(a),[(z,dik),(z+.4*h,dik),(z+h,.004)],m,4)


def koor(b, v, r, h, rise, m, licht, dak, n=5):
    """The round end of a choir at v, with tall windows between buttresses."""
    lathe(b,0,v,[(-.2,r),(h,r),(h+.03,r+.06)],m,12)
    lathe(b,0,v,[(h+.02,r+.07),(h+rise,.02)],dak,12)
    for k in range(-(n//2),n//2+1):
        galm(Vak(b,0,v,0,pi+k*pi/6),0,-r*cos(pi/12),.3*h,.3*r,.6*h,'Kerkraam',licht)
        g = Vak(b,0,v,0,pi+(k+.5)*pi/6)
        g.block(0,-r-.06,.44*h,.1,.16,.88*h,licht)
        lathe(g,0,-r-.06,[(.88*h,.08),(h,.08),(1.2*h,.005)],licht,4,pi/4)


def de_valk():
    """The tower mill of 1743: seven storeys of brick, a gallery half way up and long sails."""
    b = city_parts()
    straal = lambda z: 1.16-.105*z
    lathe(b,0,0,[(-.3,straal(-.3)),(4.95,straal(4.95))],'Molensteen',28)
    lathe(b,0,0,[(4.8,.7),(4.98,.72)],'Molenwit',28)
    for j in range(7):
        for a in (-1.25,-.42,.42,1.25):
            raam(Vak(b,0,0,0,a+.1*(j%2)),0,-straal(.62*j+.3)-.006,.3+.62*j,.17,.28,'Molenwit',1,'Molenraam' if lot.random() < .5 else None)
    n, R, z = 24, 1.5, 2.36
    lathe(b,0,0,[(z,.6),(z,R),(z+.07,R),(z+.07,.6)],'Vlonder',n)
    for k in range(n):
        a, A = 2*pi*k/n, 2*pi*(k+1)/n
        e, E = (cos(a),sin(a)), (cos(A),sin(A))
        if k%2 == 0:
            b.tube((straal(1.7)*e[0],straal(1.7)*e[1],1.7),(.94*R*e[0],.94*R*e[1],z),.028,'Molenwit',n=4)
        b.vertical(.97*R*e[0],.97*R*e[1],z+.07,z+.33,.013,'Molenwit',n=4)
        for h,r in ((z+.19,.008),(z+.32,.013)):
            b.tube((.97*R*e[0],.97*R*e[1],h),(.97*R*E[0],.97*R*E[1],h),r,'Molenwit',n=3)
    k = Vak(b,0,0,0,.55)                                                   # the cap turned into the same wind as De Put
    romp_ = ((-.72,.42,.5),(-.5,.6,.72),(-.05,.68,.8),(.4,.6,.72),(.74,.38,.44))
    rings(k,[[(w*cos(t),v,4.98+h*sin(t)**.8) for t in (pi*i/10 for i in range(11))] for v,w,h in romp_],'Molenkap')
    polygon(k,[(.48*cos(t),5.02+.6*sin(t)) for t in (pi*i/8 for i in range(9))],-.8,.07,'Molengroen')
    k.tube((0,-.6,5.36),(0,-1.14,5.36),.1,'Eik',.09,n=8)
    k.block(0,-1.02,5.36,.2,.22,.2,'Roede')
    for i in range(4):
        wiek(k,.5+i*pi/2,-.98-.06*(i%2),5.36,2.75,('Molenwit','Molenwit','Rood'),('Doek','Doek 2'),.4,12)
    k.tube((0,.7,5.1),(0,1.42,2.6),.04,'Molenwit',n=4)
    for s in (-1,1):
        k.tube((s*.7,.2,5.05),(s*.05,1.4,2.72),.026,'Molenwit',n=4)
    return b


def marekerk():
    """The round church of 1639: an octagon of brick and pale stone, a drum with arched windows and a dome of lead with a lantern."""
    b, licht = city_parts(), 'Natuursteen'
    lathe(b,0,0,[(-.2,1.72),(1.62,1.72)],'Baksteen licht',8,pi/8)
    lathe(b,0,0,[(1.56,1.8),(1.68,1.84),(1.72,1.8)],licht,8,pi/8)
    lathe(b,0,0,[(1.7,1.82),(2.24,1.2)],'Leien',8,pi/8)
    lathe(b,0,0,[(2.,1.28),(3.32,1.28)],'Baksteen licht',8,pi/8)
    lathe(b,0,0,[(3.26,1.35),(3.38,1.42),(3.46,1.38)],licht,8,pi/8)
    for k in range(8):
        f, a = Vak(b,0,0,0,k*pi/4), k*pi/4+pi/8
        boograam(f,0,-1.72*cos(pi/8)-.004,.36,.52,1.02,'Kerkraam',licht)
        boograam(f,0,-1.28*cos(pi/8)-.004,2.36,.44,.78,'Kerkraam',licht)
        for r,z0,z1 in ((1.73,-.1,1.6),(1.29,2.1,3.3)):                    # a pilaster on every corner
            b.vertical(r*cos(a),r*sin(a),z0,z1,.085,licht,n=6)
        lathe(b,1.6*cos(a),1.6*sin(a),[(1.7,.07),(1.94,.07),(2.2,.01)],licht,4)
        f.tube((0,-1.7*cos(pi/8),1.8),(0,-1.26*cos(pi/8),2.36),.045,licht,n=4)
    koepel = [(3.44,1.36),(3.6,1.3),(3.98,1.2),(4.32,1.),(4.62,.74),(4.82,.46),(4.92,.3)]
    lathe(b,0,0,koepel,'Lood',16,pi/16)
    for k in range(8):                                                     # ribs
        a = k*pi/4+pi/8
        for (z,r),(Z,R) in zip(koepel,koepel[1:]):
            b.tube((r*cos(a),r*sin(a),z),(R*cos(a),R*sin(a),Z),.034,'Zink',n=4)
    lathe(b,0,0,[(4.88,.36),(4.96,.36)],licht,8,pi/8)
    achtkant(b,4.94,5.56,.27,'Wit',.042)
    lathe(b,0,0,[(5.62,.34),(5.74,.3),(5.9,.16),(5.98,.07),(6.34,.012)],'Lood',8,pi/8)
    lathe(b,0,0,[(6.1,.01),(6.16,.07),(6.22,.01)],'Goud',8)
    return b


def burcht(h=2.9):
    """The castle: a steep round mound of grass under a ring wall with battlements, a stair and a gate."""
    b, r0, r1 = city_parts(), 3.7, 2.34
    lathe(b,0,0,[(-.3,r0+.14),(.22*h,.86*r0+.14*r1),(.6*h,.45*r0+.55*r1),(.94*h,r1+.06),(h,r1-.06)],'Gras',32)
    lathe(b,0,0,[(h-.06,r1-.2),(h+.86,r1-.24),(h+.86,r1-.44),(h+.02,r1-.44)],'Kerksteen',36,caps=False)
    lathe(b,0,0,[(h-.02,r1-.4),(h+.04,.02)],'Gras',24)
    for k in range(18):
        f = Vak(b,0,0,0,2*pi*k/18)
        f.block(0,-r1+.34,h+.96,.42,.2,.24,'Kerksteen')
        if k%2:
            boograam(f,.2,-r1+.235,h+.3,.12,.3,'Galmgat','Kerksteen licht',roeden=False)
    f = Vak(b,0,0,0,-.35)                                                  # the gate and the stairs up the slope
    f.block(0,-r1+.2,h+.44,.62,.26,1.,'Kerksteen licht')
    boograam(f,0,-r1+.06,h+.06,.36,.62,'Eik','Kerksteen licht',roeden=False)
    for i in range(12):
        t = (i+.5)/12
        f.block(0,-r1-.05-(r0-r1+.1)*(1-t),h*t-.12,.5,.17,.2,'Stoep')
    return b


def krulgevel(q, u, y, z, w, h, muur, dek, naald=True):
    """A Renaissance gable with scrolls and small obelisks. z is its foot, h its height."""
    a = w/2
    r = [(a,0.),(a,.1),(.94*a,.2),(.8*a,.3),(.72*a,.36),(.7*a,.46),(.62*a,.56),(.48*a,.62),(.42*a,.7),(.4*a,.8),(.24*a,.88),(.1*a,1.)]
    omtrek_ = [(u+e,z+h*t) for e,t in spiegel(r)]
    polygon(q,omtrek_,y,.16,muur)
    for (e,t),(E,T) in zip(r[1:],r[2:]):
        for s in (-1,1):
            q.tube((u+s*e,y,z+h*t),(u+s*E,y,z+h*T),.032,dek,n=4)
    for t,e in ((.1,1.),(.36,.72),(.62,.48)):
        q.block(u,y-.012,z+h*t,2*e*a+.02,.05,.045,dek)
    for e,t in ((.92,.12),(.66,.46),(0.,1.)) if naald else ((0.,1.),):
        for s in (-1,1) if e else (1,):
            lathe(q,u+s*e*a,y+.05,[(z+h*t,.05),(z+h*t+.08,.05),(z+h*t+.11,.035),(z+h*t+.34,.005)],dek,4,pi/4)


def stadhuis():
    """The town hall: a long Renaissance front of grey stone with three scrolled gables, behind it the slender tower that ends in an open lantern with bells."""
    b, m, licht, L, h = city_parts(), 'Grijssteen', 'Natuursteen', 6.8, 1.95
    b.block(0,.9,h/2-.2,L,1.8,h+.4,m)
    zadel(b,0,.9,1.8,L,h,1.25,'Leien',m,.05,pi/2)
    b.block(0,.9,h-.02,L+.08,1.88,.07,licht)
    for z in (.42,1.16):
        b.block(0,0,z,L+.05,.06,.06,licht)
    for i in range(13):
        u = (i-6)*.52
        if abs(u) > .3:
            for z,k in ((.52,.52),(1.26,.5)):
                raam(b,u,0.,z,.26,k,licht,1)
            raam(b,u,0.,.14,.2,.16,licht,1)
        if i%2 == 0:
            lathe(b,u,0.,[(h,.045),(h+.1,.045),(h+.34,.005)],licht,4,pi/4)
    for u,w,k in ((0.,1.5,1.62),(-2.36,1.24,1.3),(2.36,1.24,1.3)):
        b.block(u,.3,h+.2,w-.04,.7,.5,m)
        krulgevel(b,u,-.08,h,w,k,m,licht)
        for e in (-.24,.24):
            raam(b,u+e*w,-.08,h+.16,.17*w,.4,licht,1)
        raam(b,u,-.08,h+.5*k,.17*w,.32,licht,1)
        for s in (-1,1):
            b.block(u+s*(w/2-.07),-.05,h/2+.1,.1,.08,h-.2,licht)
    boograam(b,0,-.05,.46,.42,.76,'Eik',licht,roeden=False)                # the door above a double flight of steps
    b.block(0,-.34,.22,.9,.5,.44,'Hardsteen')
    for s in (-1,1):
        for i in range(6):
            b.block(s*(.53+.15*i),-.34,.2-.034*i,.15,.5,.4-.068*i,'Hardsteen')
    q = Vak(b,-.35,1.5,-.6)
    q.block(0,0,2.2,.98,.98,4.6,'Baksteen licht')
    for s in (-1,1):
        for t in (-1,1):
            q.block(s*.44,t*.44,2.2,.16,.16,4.6,licht)
    for z in (2.5,3.3,4.44):
        q.block(0,0,z,1.1,1.1,.07,licht)
    for k in range(4):
        f = Vak(q,0,0,0,k*pi/2)
        for u in (-.18,.18):
            boograam(f,u,-.49,2.66,.17,.44,'Galmgat',licht,roeden=False)
        f.tube((0,-.495,3.86),(0,-.52,3.86),.32,'Goud',n=16)
        f.tube((0,-.51,3.86),(0,-.532,3.86),.27,'27384e',n=16)
        f.block(0,-.54,3.96,.03,.012,.2,'Goud')
        f.block(.06,-.54,3.86,.15,.012,.03,'Goud')
        f.block(0,-.5,4.6,1.02,.05,.05,licht)                              # balustrade
        for i in range(6):
            f.block((i/5-.5)*.84,-.5,4.53,.05,.045,.12,licht)
        lathe(f,.5,-.5,[(4.47,.075),(4.72,.075),(4.76,.05),(5.16,.005)],licht,4,pi/4)
    lathe(q,0,0,[(4.46,.42),(5.1,.42)],m,8,pi/8)                            # the closed storey with eight sides
    for k in range(8):
        boograam(Vak(q,0,0,0,k*pi/4),0,-.42*cos(pi/8)-.004,4.62,.15,.36,'Lichtraam',licht,roeden=False)
    lathe(q,0,0,[(5.08,.46),(5.16,.52),(5.2,.48)],licht,8,pi/8)
    pinakels(q,.45,5.2,.3,licht,dik=.034)
    achtkant(q,5.2,6.06,.34,licht,.05,0.)                                   # the open lantern with its bells
    for i in range(8):
        a = i*pi/4
        lathe(q,.16*cos(a),.16*sin(a),[(5.6+.14*(i%2),.075),(5.66+.14*(i%2),.05),(5.74+.14*(i%2),.02)],'Goud',6)
    lathe(q,0,0,[(5.36,.16),(5.44,.12),(5.56,.08),(5.6,.02)],'Goud',8)
    q.vertical(0,0,5.2,6.1,.03,'Gietijzer',n=5)
    achtkant(q,6.14,6.66,.22,licht,.036,.2)
    lathe(q,0,0,[(6.73,.22),(6.8,.3),(6.94,.3),(7.08,.17),(7.16,.09),(7.3,.07),(7.96,.014)],'Lood',8,pi/8)
    lathe(q,0,0,[(7.5,.01),(7.56,.07),(7.62,.01)],'Goud',8)
    q.vertical(0,0,7.9,8.16,.014,'Goud',n=4)
    return b


def hooglandse():
    """The church on the high ground: transept and choir as tall as a cathedral, a lower nave and no tower. v runs to the choir, its north side is -u."""
    b, m, licht = city_parts(), 'Kerksteen', 'Kerksteen licht'
    beuk(b,-4.1,-.7,1.4,2.5,1.05,6,m,licht,'Leien',(-1,1),.66,.28,False)
    for s in (-1,1):                                                       # aisles of the nave and of the choir
        for v0,v1,n,top in ((-4.,-.8,5,1.62),(.8,3.4,4,1.9)):
            l, v = v1-v0, (v0+v1)/2
            b.block(s*1.05,v,top/2-.2,.76,l,top+.4,m)
            b.face([(s*1.5,v0,top),(s*1.5,v1,top),(s*.67,v1,top+.62),(s*.67,v0,top+.62)][::s],'Leien')
            for e in (v0+.01,v1-.01):
                b.face([(s*1.43,e,top+.02),(s*.67,e,top+.02),(s*.67,e,top+.6)],m)
            f = Vak(b,0,v,0,s*pi/2)
            for i in range(n):
                galm(f,((i+.5)/n-.5)*l,-1.43,.34,.46*l/n,top-.5,'Kerkraam',licht,1)
            for i in range(n+1):
                u = (i/n-.5)*l*.97
                f.block(u,-1.49,.5*top,.12,.16,top,licht)
                lathe(f,u,-1.49,[(top,.085),(top+.2,.085),(top+.6,.005)],licht,4,pi/4)
    beuk(b,.7,3.5,1.44,3.4,1.4,4,m,licht,'Leien',(-1,1),.64,.31,False)
    koor(b,3.5,.72,3.4,1.36,m,licht,'Leien')
    for s in (-1,1):                                                       # the huge transept
        q = Vak(b,0,0,0,s*pi/2)
        beuk(q,-2.9,0.,1.5,3.4,1.44,3,m,licht,'Leien',(-1,1),.34,.58)
        galm(q,0,-2.9,.9,.98,2.5,'Kerkraam',licht,4)
        galm(q,0,-2.92,.02,.46,.72,'Eik',licht)
        for t in (-1,1):
            lathe(q,t*.76,-2.9,[(0,.17),(3.7,.15),(3.75,.19),(3.85,.19),(4.6,.01)],licht,8)
        q.tube((0,-2.91,4.8),(0,-2.91,5.1),.025,'Goud',.01,n=4)
    lathe(b,0,0,[(4.7,.13),(5.,.13),(5.04,.18),(5.6,.012)],'Lood',8,pi/8)  # a small turret on the crossing
    q = Vak(b,0,-4.1)                                                      # the west front
    galm(q,0,0.,.8,.74,1.7,'Kerkraam',licht,3)
    galm(q,0,-.02,.02,.4,.62,'Eik',licht)
    for t in (-1,1):
        lathe(q,t*.72,0,[(0,.17),(2.9,.15),(2.95,.19),(3.05,.19),(3.7,.01)],licht,8)
    return b


def pieterskerk():
    """The oldest parish church: long and wide, of brick with courses of pale stone, a steep roof of slate with one small turret and no tower."""
    b, m, licht, dak = city_parts(), 'Pietersteen', 'Kerksteen licht', 'Leien'
    beuk(b,-4.4,.8,1.7,2.35,1.55,8,m,licht,dak,(-1,1),.68,.27,False)
    beuk(b,.8,3.4,1.6,2.35,1.5,4,m,licht,dak,(-1,1),.68,.27,False)
    koor(b,3.4,.8,2.35,1.46,m,licht,dak)
    for s in (-1,1):
        for v0,v1,n in ((-4.3,-.1,6),(1.7,3.3,3)):
            l, v = v1-v0, (v0+v1)/2
            b.block(s*1.3,v,.56,.94,l,1.5,m)
            for z in (.24,.62,1.):
                b.block(s*1.3,v,z,.98,l-.02,.05,licht)
            b.face([(s*1.85,v0,1.28),(s*1.85,v1,1.28),(s*.82,v1,1.86),(s*.82,v0,1.86)][::s],dak)
            for e in (v0+.01,v1-.01):
                b.face([(s*1.76,e,1.31),(s*.82,e,1.31),(s*.82,e,1.84)],m)
            f = Vak(b,0,v,0,s*pi/2)
            for i in range(n):
                galm(f,((i+.5)/n-.5)*l,-1.79,.3,.44*l/n,.84,'Kerkraam',licht,1)
            for i in range(n+1):
                u = (i/n-.5)*l*.97
                f.block(u,-1.84,.62,.12,.16,1.24,licht)
                lathe(f,u,-1.84,[(1.24,.085),(1.4,.085),(1.7,.005)],licht,4,pi/4)
        q = Vak(b,0,.8,0,s*pi/2)
        beuk(q,-2.5,0.,1.6,2.35,1.5,2,m,licht,dak,(-1,1),.3,.6)
        galm(q,0,-2.5,.7,.9,1.9,'Kerkraam',licht,3)
        for z in (.4,.9,1.4,1.9):
            q.block(0,-1.2,z,1.64,2.62,.05,licht)
        for t in (-1,1):
            lathe(q,t*.8,-2.5,[(0,.16),(2.7,.14),(2.75,.18),(3.4,.01)],licht,8)
    q = Vak(b,0,-4.4)                                                      # the west front between two stair turrets
    galm(q,0,0.,.8,.96,2.1,'Kerkraam',licht,4)
    galm(q,0,-.02,.02,.5,.7,'Eik',licht)
    for z in (.4,.9,1.4,1.9,2.4):
        for t in (-1,1):
            q.block(t*.7,.0,z,.28,.03,.05,licht)
    for t in (-1,1):
        lathe(q,t*.9,.06,[(0,.24),(2.9,.22),(2.95,.27),(3.02,.27)],m,8)
        lathe(q,t*.9,.06,[(3.,.28),(3.9,.012)],dak,8)
    t = Vak(b,0,.8)                                                        # the turret on the crossing
    lathe(t,0,0,[(3.5,.26),(4.1,.24),(4.14,.3),(4.18,.3)],'Lood',8,pi/8)
    achtkant(t,4.16,4.56,.2,'Lood',.034)
    lathe(t,0,0,[(4.62,.27),(4.74,.2),(5.6,.012)],'Lood',8,pi/8)
    lathe(t,0,0,[(5.4,.01),(5.45,.05),(5.5,.01)],'Goud',8)
    return b


def academie():
    """The old university: the brick chapel of a convent with tall windows, a steep roof and a pointed turret, and a wing beside it."""
    b, licht = city_parts(), 'Natuursteen'
    beuk(b,-2.7,2.7,2.,2.15,1.5,6,'Baksteen',licht,'Leien',(-1,1),.26,.62)
    q = Vak(b,0,-2.7)
    galm(q,0,0.,.62,.8,1.9,'Kerkraam',licht,3)
    boograam(q,0,-.02,.0,.44,.52,'Eik',licht,roeden=False)
    for z in (.5,1.1,1.7):
        for t in (-1,1):
            q.block(t*.72,.0,z,.5,.03,.05,licht)
    b.vertical(0,-1.5,3.4,3.95,.2,'Lood',n=8)                               # the turret
    achtkant(Vak(b,0,-1.5),3.94,4.4,.2,'Wit',.034)
    lathe(b,0,-1.5,[(4.46,.27),(4.56,.2),(5.5,.012)],'Lood',8,pi/8)
    lathe(b,0,-1.5,[(5.3,.01),(5.35,.05),(5.4,.01)],'Goud',8)
    huis(b,1.95,.9,pi/2,2.6,1.9,1.5,2,'Baksteen','Pannen','lijst',.8,lijst='Wit',z=0.,fijn=1,kapellen=2)
    return b


def hortus():
    """The glasshouse of the botanical garden: a long orangery of tall panes with a raised middle, palms behind the glass."""
    b, L = city_parts(), 5.2
    b.block(0,0,.14,L+.1,1.9,.3,'Baksteen')
    for u,w,l,h,k in ((0.,L,1.8,1.05,.42),(0.,1.7,2.1,1.7,.6)):
        b.block(u,0,h/2+.2,w,l,h,'Kas')
        q = Vak(b,u,0,h+.2)
        r = [(l/2*cos(t),k*sin(t)) for t in (pi*i/8 for i in range(9))]
        for (v,z),(V,Z) in zip(r,r[1:]):
            q.face([(-w/2,V,Z),(-w/2,v,z),(w/2,v,z),(w/2,V,Z)],'Kas')
        for s in (-1,1):
            q.face([(s*w/2,v,z) for v,z in (r if s > 0 else r[::-1])],'Kas')
        n = round(w/.36)
        for i in range(n+1):
            e = (i/n-.5)*w
            for s in (-1,1):
                b.block(u+e,s*l/2,h/2+.2,.035,.05,h,'Wit')
            for (v,z),(V,Z) in zip(r,r[1:]):
                q.tube((e,v,z+.008),(e,V,Z+.008),.014,'Wit',n=3)
        for z in (.62*h+.2,h+.2):
            for s in (-1,1):
                b.block(u,s*l/2,z,w+.04,.055,.04,'Wit')
        q.tube((-w/2,0,k+.01),(w/2,0,k+.01),.03,'Wit',n=4)
    vlak(b,-.24,.24,.02,1.1,-1.08,'Wit')
    vlak(b,-.19,.19,.02,1.04,-1.095,'Molengroen')
    return b


town = bd.City('Stad',1574,near=10.,far=88.,top=.456,level=0.,turn=.3,shrink=.42,start=8.,storey=.5,pitch=.4,street=.4,cell=(7.2,6.),haze=(.04,.4))
town.base = lambda d: grond(d)-.03
polder = bd.plain('Polder',1622,near=24.,far=176.,top=.42,turn=.12,shrink=.28,cell=(5.,13.5),haze=(.04,.42),fill=False)
polder.base = lambda d: grond(d)-.06


def zet(parts, name, x, d, turn, w, l, v=0., **look):
    """Put a monument up and keep its plot free: w x l around the point v metres along its axis."""
    k = look.get('scale',1.)
    town.reserve(*Vak(None,x,d,0.,turn,k).point(0.,v)[:2],w*k,l*k,turn)
    bd.put(parts,name,x,d,grond(d)-.03,turn,**look)


zet(de_valk(),'De Valk',-17.6,25.,0.,3.4,3.4,flood=.3,haze=.03)
zet(marekerk(),'Marekerk',-2.,31.,.2,4.4,4.4,flood=.36,haze=.05)
zet(burcht(),'Burcht',.2,46.,0.,8.4,8.4,flood=.3,haze=.09)
zet(stadhuis(),'Stadhuis',2.7,29.,.62,7.4,3.6,.4,flood=.42,haze=.04)
zet(hooglandse(),'Hooglandse Kerk',5.4,41.5,.55,6.6,9.4,-.2,scale=1.06,flood=.42,haze=.07)
zet(pieterskerk(),'Pieterskerk',10.,29.6,.78,5.6,9.4,-.2,scale=1.14,flood=.42,haze=.05)
zet(academie(),'Academiegebouw',15.6,14.6,.35,4.6,6.,flood=.3,haze=.02)
zet(hortus(),'Hortus',20.6,13.2,.1,5.8,2.8,flood=.0,haze=.02)


group('15  •  Stad')
town.reserve(PX,PD,3.6,3.6,PT)


def stadsrand(x):
    """Where the town ends and the polder begins: near on the left, further on the right."""
    return 42.+9.*glad((x+14.)/12.)+9.*glad((x-5.)/12.)


def aan_wal(x, d):
    return bool(9. < d < stadsrand(x) and stad_.ver(x,d) > GEVEL+3.7 and not (d < 13.5 and x > 6.))


wijkrng = Random(35)


def wijken(x, d):
    r = wijkrng.random()
    if d > stadsrand(x)-9.:               # the newer town round the old one
        return 'quarter' if r < .38 else 'estate' if r < .58 else 'villas' if r < .86 else 'park'
    return 'old' if r < .92 else 'quarter' if r < .95 else 'park'


for x,d,w,l,h,turn in ((15.,52.,2.6,1.3,2.,.3),(17.4,53.4,1.3,1.3,3.,.3),(21.6,54.6,3.4,1.3,1.8,.3),(24.8,54.,1.5,1.4,2.7,.3),(6.8,56.,2.6,1.2,1.7,.3)):       # white laboratories
    town.reserve(x,d,w+.5,l+.5,turn)
    bd.put(bd.skyscraper(h,w,l,style='ribbon',tone='f3f2ec',storey=.32,pitch=.3,podium=False),'Laboratorium',x,d,grond(d)-.05,turn,haze=.13)
town.fill(wijken,where=aan_wal,fit=True,apron=.5,walls=('a85a45','8a4c3c','c08468','96523f','e6d8c2','b06f56'),roofs=('c0623f','b0563b','a4543c','8f4634','6a4a42','c96f48'),
          old=('gabled','gabled','gable'),floors=(2,2,3),roof=('gable','gable','hip'),slabs=(3,4,5),lit=.34,glow=1.1,lamps=0,rise=.64,leafy=.75,trees=('4d6638','6b8245','3c5736','9a8a3e','b08a3c'))
town.stats()


group('16  •  Polder en Kaag')
def verte(name, u, top, parts, haze=.3, turn=.2, **look):
    """Paint a thing on the plain, u metres from the middle of the frame."""
    x, d = polder.spot(u,top)
    bd.put(parts,name,x,d,polder.ground(x,d)-.05,turn,haze=haze,paint=True,**look)


NEVEL = (24.,.04,176.,.42)
MEREN = (                                 # the lakes, as outlines (u, depth) seen from the viewer
    [(-27.,92.),(-21.,83.),(-15.6,85.),(-11.2,90.),(-8.4,97.),(-9.4,104.),(-12.6,108.),(-11.8,116.),(-14.6,126.),(-19.,131.),(-27.,134.)],
    [(-6.6,117.),(-3.4,112.),(.4,114.),(2.6,120.),(1.,128.),(-3.,132.),(-6.4,127.)],
    [(5.,136.),(9.,131.),(14.,133.),(13.,140.),(7.,143.)])


def in_meer(x, d, marge=0.):
    u = x*lens.scale(d,grond(d))
    for rand in MEREN:
        if nat(np.array([u]),np.array([d]),rand)[0]:
            return True
    return False


def plas(p, rand, m, z=.08):
    """A sheet of water on the plain, in rows that follow the ground."""
    for d0,d1 in zip(np.arange(80.,146.,2.),np.arange(82.,148.,2.)):
        rijen = []
        for d in (d0,d1):
            us = sorted(u+(U-u)*(d-e)/(E-e) for (u,e),(U,E) in zip(rand,rand[1:]+rand[:1]) if (e <= d) != (E <= d))
            rijen.append(us)
        a, b = rijen
        if not a and not b:
            continue
        lo, hi = min(e for _,e in rand), max(e for _,e in rand)
        if not a:
            u = min(rand,key=lambda q: q[1])[0]
            a, d0 = [u,u+.01], max(d0,lo)
        if not b:
            u = max(rand,key=lambda q: q[1])[0]
            b, d1 = [u,u+.01], min(d1,hi)
        x = lambda u,d: u/lens.scale(d,grond(d))
        (u0,u1), (w0,w1) = (a[0],a[-1]), (b[0],b[-1])
        p.face([(x(u0,d0),d0,polder.base(d0)+z),(x(u1,d0),d0,polder.base(d0)+z),(x(w1,d1),d1,polder.base(d1)+z),(x(w0,d1),d1,polder.base(d1)+z)],m)


polder.street, polder.warp = .34, .07     # straight ditches between long strips of grass
polder.fill(kinds=lambda x,d: wijkrng.choices(('field','copse','village'),(.9,.04,.06))[0],where=lambda x,d: d > stadsrand(x)-20. and not in_meer(x,d),
            paving='86a9ba',glow=0.,lamps=0,leafy=.12,crops=('86a552','93b05c','7a9a4c','a0b765','8aa858','74944a'),walls=('a85a45','c08468','e6d8c2'),roofs=('b0563b','8f4634','c0623f'))
p = city_parts()
for rand in MEREN:
    plas(p,rand,bd._wet(NEVEL,.35,'4b7c93'))
p.draw('Valley • Kagerplassen',0,0,0).visible_shadow = False
for i,(u,top,l) in enumerate(((-20.6,.441,2.1),(-18.2,.4365,1.8),(-16.4,.4395,2.2),(-14.2,.434,1.6),(-12.6,.4375,1.9),(-21.6,.4315,1.7),(-17.2,.4305,1.6),(-10.6,.4365,2.),(-15.6,.4285,1.4),(-4.2,.4305,1.5),(-1.4,.429,1.4),(-2.8,.4265,1.2),(8.,.4245,1.2),(10.8,.4242,1.1))):
    verte('Zeilboot',u,top,bd.ship(l,'sail',tone='fbf8f0'),.08+.02*(i%3),(.5,-.6,2.7,.2)[i%4],sky=.1)


def populieren(n, h, seed):
    """A row of tall poplars along a dike."""
    b, r = city_parts(), Random(seed)
    for i in range(n):
        x, k = (i-(n-1)/2)*.42*h+r.uniform(-.05,.05)*h, h*r.uniform(.86,1.1)
        lathe(b,x,r.uniform(-.1,.1),[(-.1,.03*k),(.12*k,.03*k),(.16*k,.1*k),(.45*k,.15*k),(.75*k,.11*k),(k,.01)],('4f6f42','6f8a48','8f9a48')[r.randrange(3)],6)
    return b


def kassen(n, w, l):
    """Glasshouses side by side, lit at night."""
    b, r = city_parts(), Random(n)
    for i in range(n):
        u, h = (i-(n-1)/2)*w, .3
        for s,m in ((-1,'Kas'),(1,r.choice(('Kas','a9c3cd')))):
            b.face([(u+s*w/2,-l/2,h),(u+s*w/2,l/2,h),(u,l/2,h+.13),(u,-l/2,h+.13)][::s],m)
        b.face([(u-w/2,-l/2,0),(u+w/2,-l/2,0),(u+w/2,-l/2,h),(u,-l/2,h+.13),(u-w/2,-l/2,h)],'Kas')
    return b


def koe(k, vlek):
    """A black and white cow, seen from the side."""
    b, zwart = city_parts(), '2c2a2b'
    for u0,u1,m in ((-.5,-.22,('f3efe6',zwart)[vlek%2]),(-.22,.12,(zwart,'f3efe6')[vlek%2]),(.12,.46,('f3efe6',zwart)[vlek%2])):
        b.block((u0+u1)/2*k,0,.5*k,(u1-u0)*k,.3*k,.4*k,m)
    b.tube((.42*k,0,.62*k),(.72*k,0,(.2,.66)[vlek%3 > 0]*k),.13*k,zwart,.08*k,5)
    for u in (-.42,-.32,.28,.38):
        b.block(u*k,0,.15*k,.07*k,.2*k,.34*k,'d8d2c6')
    return b


def trein(n):
    """A yellow train on its embankment."""
    b = city_parts()
    b.block(0,0,.1,2.3*n+9.,.7,.26,'7c8f55')
    b.block(0,0,.25,2.3*n+9.,.4,.04,'8a8078')
    for i in range(n):
        u = (i-(n-1)/2)*2.26
        b.block(u,0,.52,2.2,.34,.44,'f2c431')
        b.block(u,0,.62,2.04,.352,.16,'33404c')
        b.block(u,0,.33,2.2,.344,.07,'27476b')
    for s in (-1,1):
        b.block(s*(1.13*n),0,.46,.16,.3,.32,'f2c431')
    for i in range(round(1.15*n+4.5)):
        u = 2*i-1.15*n-4.
        b.vertical(u,.28,.2,1.16,.02,'9aa3a8',n=4)
    return b


for i,(u,top,h,a) in enumerate(((-13.4,.4445,2.9,.5),(-9.8,.4415,2.4,.3),(-5.8,.4365,2.,.6),(.7,.441,2.5,.35),(3.4,.4345,1.8,.6),(12.4,.4335,2.1,.2),(17.4,.4385,2.6,.5),(-19.6,.4275,1.5,.4),(6.4,.428,1.5,.3))):
    verte('Poldermolen',u,top,bd.windmill(h,wall=('6f4a35','7a5240','5d5146')[i%3]),.08+.05*(i%3),a)
for i,(u,top,n,h) in enumerate(((-17.,.4475,8,1.5),(-7.4,.4335,9,1.),(-2.,.4385,8,1.2),(5.2,.4395,9,1.2),(9.6,.4315,12,1.),(14.8,.4365,9,1.4),(19.8,.4425,8,1.7),(-13.,.4265,14,.8),(16.6,.4265,14,.8),(1.,.4255,12,.7))):
    verte('Populieren',u,top,populieren(n,h,i),.12+.14*(i%2),.1+.12*(i%3))
for i,(u,top,h) in enumerate(((-22.,.4265,1.6),(-11.2,.4245,1.3),(-.6,.4235,1.2),(4.6,.424,1.3),(9.,.4265,1.6),(15.4,.4245,1.3),(20.8,.428,1.6))):
    verte('Dorpskerk',u,top,bd.church(h,1,wall='brick',trim='stone',roof='slate',cap='slate',head='spire' if i%2 else 'needle',storeys=2),.22,pi+.3*(i%3))
verte('Kassen',13.2,.4405,kassen(16,.42,7.),.1,.12)
verte('Kassen',20.6,.4345,kassen(14,.42,6.),.16,.12)
verte('Trein',8.4,.4445,trein(5),.06,.05)
for i,(u,top) in enumerate(((-11.6,.4505),(-10.8,.449),(-10.1,.4515),(-8.9,.4485),(-4.7,.4445),(-4.,.446),(-3.3,.4435),(-1.4,.447),(-.7,.4455),(.2,.4475),(2.2,.4465),(3.,.4455),(4.4,.447),(-16.4,.4535),(-15.7,.452),(-18.4,.4545))):
    verte('Koe',u,top,koe(.52,i),.05,(.2,2.9,-.3)[i%3])
r, p = Random(11), city_parts()           # low woods and farms along the horizon
u = -34.
while u < 34.:
    w = r.uniform(.8,2.6)
    x, d = u/lens.scale(168.,grond(168.)), 168.
    lathe(p,x,d,[(polder.base(d)-.2,w),(polder.base(d)+.2*r.uniform(.5,1.4),.85*w),(polder.base(d)+.4*r.uniform(.5,1.3),.3*w)],bd._matter('6b8052',NEVEL,.1),7,r.uniform(0,1),stretch=.4)
    u += w*r.uniform(.6,3.4)
p.draw('Valley • horizon',0,0,0).visible_shadow = False


def wolk(name, tops, base, d, seed, share, haze=.5, low=.65, lobe=.3, foot=.3):
    """A cloud with a level base. tops are (u, h) points of its outline, base its height above the horizon. The base fades out over the share foot of its height."""
    r = Random(seed)
    us, hs = zip(*tops)
    left, right, tall, step = us[0]-lobe, us[-1]+lobe, max(hs)-base, .014+.086*lobe
    n, m = round((right-left)/step), max(12,round(1.35*tall/step/.7))
    U, H = np.meshgrid(np.linspace(left,right,n+1),np.linspace(base-.22*tall,base+1.13*tall,m+1),indexing='ij')
    a, b = U+.2*lobe*bd._fractal(U*2.6,H*2.6,seed,4,.6), H+.2*lobe*bd._fractal(U*2.6+7.,H*2.6,seed+1,4,.6)

    def dak(u):
        return float(np.mean(np.interp([u+k*lobe for k in (-.5,-.25,0,.25,.5)],us,hs)))-base
    koppen, u = [], us[0]                 # heads piled up under the outline, a row of them along the crown
    while u < us[-1]:
        maat = r.uniform(.5,1.05)
        koppen.append((u,maat,1.))
        u += 1.1*lobe*maat
    vlak_ = sum((q-p)*(g+h-2*base)/2 for (p,g),(q,h) in zip(tops,tops[1:]))
    koppen += [(r.uniform(us[0],us[-1]),r.uniform(.7,1.3),r.random()**.8) for _ in range(round(3.2*vlak_/lobe/lobe))]
    vast = np.clip((np.array([dak(u) for u in U[:,0]])[:,None]+base-H)/lobe-.5,0,1)
    bol = np.zeros_like(U)
    for u,maat,t in koppen:
        ruimte = dak(u)
        q = lobe*maat*min(1.,.3+ruimte/lobe/2.,.2+.5*min(u-us[0],us[-1]-u)/lobe)
        koepel = np.clip(1-((a-u)**2+(1.1*(b-base-t*max(0.,ruimte-.7*q)))**2)/(q*q),0,1)
        vast = np.maximum(vast,koepel)
        bol = np.maximum(bol,np.where(koepel > 0,q*np.sqrt(koepel)+.5*lobe*r.random(),0))

    def zacht(t):
        t = np.clip(t,0,1)
        return t*t*(3-2*t)
    bol, hoog = bd._blur(bol,1), np.clip((H-base)/tall,0,1)
    dekking = share*zacht(bd._blur(vast,1)/.5)*zacht((H-base)/(foot*tall)+.33+.33*bd._fractal(U*.6,0*U+4.,seed+5,3))
    gu, gh = np.gradient(bol,U[:,0],H[0])
    licht = [np.clip((-1.3*gu*x-1.1*gh*z+w)/np.sqrt(gu*gu+gh*gh+1),0,1)**1.4*(.5+.5*hoog) for x,w,z in (bd._suns()[q] for q in ('evening','dawn','day'))]
    mat = bd._painted(name,haze,low,(3.,.02),'f4f2f4')
    boom_ = mat.node_tree
    eind = boom_.nodes['Material Output'].inputs['Surface']
    toon, open_, deel = (boom_.nodes.new('ShaderNode'+k) for k in ('MixShader','BsdfTransparent','Attribute'))
    deel.attribute_name = 'Cover'
    g = bd._Graph(mat)                    # thinner in the dark, where nothing lights them
    g.set(toon.inputs[0],g.math('MULTIPLY',deel.outputs['Fac'],g.daily(dict(night=.115,dusk=.24,dawn=1.,day=1.,evening=.85))))
    boom_.links.new(open_.outputs[0],toon.inputs[1])
    boom_.links.new(eind.links[0].from_socket,toon.inputs[2])
    boom_.links.new(toon.outputs[0],eind)
    x, z = lens.at(U,KIM-H/lens.rise,d)
    i, j = np.meshgrid(np.arange(n),np.arange(m),indexing='ij')
    k = (i*(m+1)+j)[np.maximum(np.maximum(dekking[1:,1:],dekking[:-1,:-1]),np.maximum(dekking[1:,:-1],dekking[:-1,1:])) > .004]
    ob = mesh('Valley • '+name,np.stack((C*x+S*d,-S*x+C*d,z),-1).reshape(-1,3).tolist(),np.stack((k,k+m+1,k+m+2,k+1),1).tolist(),mat,True)
    ones = np.ones_like(U)
    for label,soort,slot,data in (('Sunlight','FLOAT_COLOR','color',np.stack((1.5*licht[0],1.5*licht[1],2.1*licht[2],ones),-1)),
                                  ('Tint','FLOAT_COLOR','color',np.stack((.93*ones,.92*ones,.94*ones,ones),-1)),
                                  ('Openness','FLOAT','value',.6+.4*hoog),('Mist','FLOAT','value',np.clip(haze+.35*(1-hoog)*(1-haze),0,.95)),('Cover','FLOAT','value',dekking)):
        ob.data.attributes.new(label,soort,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False


for i,(base,lobe,tops) in enumerate((     # towers of cloud over the flat land, clear of the sun on both sides
        (1.5,.55,[(-22.6,1.5),(-22.,2.4),(-20.6,2.7),(-19.8,3.8),(-18.7,4.3),(-18.,5.7),(-17.,6.2),(-16.2,5.4),(-15.6,4.1),(-14.5,3.8),(-13.7,4.6),(-12.9,4.4),(-12.3,3.1),(-11.2,2.5),(-10.4,1.5)]),
        (1.6,.58,[(10.2,1.6),(10.6,2.4),(11.9,2.7),(12.5,3.8),(13.4,4.3),(14.2,3.6),(15.1,4.3),(15.8,6.),(16.9,6.7),(17.9,6.),(18.5,4.4),(19.7,3.7),(20.8,2.6),(21.4,1.6)]),
        (1.9,.3,[(-4.,1.9),(-3.8,2.3),(-3.1,2.4),(-2.7,3.),(-2.1,3.2),(-1.7,2.7),(-1.2,2.8),(-.8,3.7),(-.2,4.),(.3,3.5),(.6,2.7),(1.,2.4),(1.2,1.9)]),
        (2.4,.7,[(21.6,2.4),(22.,3.6),(23.2,4.2),(24.,5.7),(25.2,6.),(26.2,4.6),(27.8,4.2),(28.6,2.4)]),
        (2.2,.7,[(-29.,2.2),(-28.,3.9),(-26.4,5.4),(-25.2,5.2),(-24.4,3.9),(-23.4,3.4),(-22.8,2.2)]),
        (.6,.15,[(8.1,.6),(8.4,.8),(9.,.84),(9.4,1.08),(9.9,1.16),(10.3,.92),(10.9,.9),(11.4,.78),(12.,.6)]),
        (.62,.15,[(-9.8,.62),(-9.4,.82),(-8.7,.86),(-8.2,1.12),(-7.7,1.18),(-7.2,.92),(-6.5,.88),(-5.9,.62)]),
        (.66,.14,[(2.7,.66),(2.9,.84),(3.6,.9),(4.,1.04),(4.4,.88),(4.8,.66)]))):
    wolk('Wolkenbank %d'%(i+1),tops,base,250.-.1*i,51+i,.86,.48-.12*(base > 1.),lobe=lobe,foot=.36)


def vuurwerk():
    """The closing fireworks over the polder. The arcs live on the distant sky plate."""
    r = Random(310)
    sparks = city_parts()
    for name,tone,strength in [('Sintels','ffa048',.88),('Goudregen','ffbb59',3.2),
                               ('Vonk','fff0c9',6.),('Scharlaken','ff3734',4.)]:
        mat = surface(name,'000000')
        bs = mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value = color(tone)
        bs.inputs['Emission Strength'].default_value = strength
        bs.inputs['Specular IOR Level'].default_value = 0
        for f,phase in moments:
            key(bs.inputs['Alpha'],'default_value',dict(night=1.,dusk=.29).get(phase,0.),f)

    for u,h,R,n,tip in ((-5.6,2.36,1.17,38,'Vonk'),(-4.19,1.53,.66,22,'Scharlaken'),
                        (13.7,4.02,1.89,52,'Scharlaken'),(16.4,3.51,1.23,30,'Vonk')):
        for i in range(n):
            angle = (i+r.uniform(-.32,.32))*2*pi/n
            radius = R*r.uniform(.62,1.08)
            drift = r.uniform(.18,.41)
            d = r.uniform(142.,152.)
            def point(t,side):
                a = u+radius*t*cos(angle)-side*sin(angle)+.08*t*t
                b = h+radius*t*sin(angle)+side*cos(angle)-R*drift*t*t
                x,z = lens.at(a,KIM-b/lens.rise,d)
                return x,d,z
            # Slow gold trails break into small bright cinders at the tips.
            for lo,hi,width,finish in ((.24,.57,.007,'Sintels'),(.58,.81,.009,'Goudregen'),
                                       (.85,.89,.011,tip),(.95,1.,.017,tip)):
                if r.random() < (.45 if lo < .5 else .1):
                    continue
                sparks.face([point(lo,-.6*width),point(hi,-width),point(hi,width),point(lo,.6*width)],finish)
    ob = sparks.draw('Valley • Vuurwerk • Drie October',0,0,0)
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False


vuurwerk()


group('17  •  Schepen')
SPANT = (-.5,-.475,-.43,-.36,-.24,-.08,.1,.24,.33,.4,.45,.48,.5)
TAAN, ROOM, BRUIN = ('Tanzeil','Tanzeil licht'), ('Doek','Doek 2'), ('Bruin doek','Bruin doek 2')
ROODWIT, DRIEKLEUR = ('c8322c','f6f2ea','c8322c'), ('b3282d','f4f1ea','24458c')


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


def roef(q, u0, u1, b, z, h, m, dak, n=3, lijst='Eik'):
    """A low cabin with small windows."""
    u, l = (u0+u1)/2, u1-u0
    q.block(u,0,z+h/2,l,b,h,m)
    q.block(u,0,z+h+.02,l+.08,b+.1,.045,dak)
    for k in range(4):
        f, m_, uit = Vak(q,u,0,z,k*pi/2), (1 if k%2 else n), (l if k%2 else b)/2
        for i in range(m_):
            raam(f,((i+.5)/m_-.5)*(.7*b if k%2 else .92*l),-uit,.34*h,min(.26,.5*l/n),.4*h,lijst,1,lot.choice(('Lichtraam','cool','Lichtraam')))


def bak(q, u, v, z, l, turn=0.):
    """A box of geraniums."""
    e = Vak(q,u,v,z,turn)
    e.block(0,0,.04,l,.11,.08,'Eik')
    for i in range(max(2,round(l/.13))):
        t = (i+.5)/max(2,round(l/.13))-.5
        lathe(e,t*l,.02*(-1)**i,[(.07,.05),(.13,.07),(.19,.03)],('5f7f3f','c8322c','d9484a')[i%3],5,i)
        lathe(e,t*l+.03,-.03*(-1)**i,[(.13,.03),(.19,.045),(.23,.01)],('c8322c','d9484a','e2624f')[i%3],5,i)


def zeil(q, hals, schoot, piek, klauw, bol, m=TAAN, n=7, k=6):
    """A sail between tack, clew, peak and throat, filled by the wind to a depth of bol along v."""
    def op(s, t):
        u, v, w = ((a*(1-s)+b*s)*(1-t)+(e*(1-s)+c*s)*t for a,b,c,e in zip(hals,schoot,piek,klauw))
        return u, v+bol*4*s*(1-s)*(.45+.55*sin(pi*min(1.,.15+.85*t))), w
    for i in range(n):
        for j in range(k):
            vier = op(i/n,j/k), op((i+1)/n,j/k), op((i+1)/n,(j+1)/k), op(i/n,(j+1)/k)
            for e,r in ((.007,1),(-.007,-1)):
                q.face([(u,v+e,w) for u,v,w in vier][::r],m[i%2])


def tuig(q, L, B, u, z, H, lij, hoek=.35, op=1., fok=1., kluiver=0., m=TAAN, wimpel='Rood'):
    """Mast, boom, a short bent gaff and sails, set to the side lij = 1 or -1 of the ship. op and fok tell how far the two sails are hoisted."""
    G, g, top = .5*L, .25*L, z+.7*H*op
    rond = lambda t, h, k=1.: (u-.06-t*cos(k*hoek),lij*t*sin(k*hoek),h)
    q.vertical(u,0,z,z+H,.056,'Mast',.026,n=7)
    q.vertical(u,0,z+H,z+H+.09,.036,'Goud',n=6)
    q.tube(rond(0,z+.62),rond(G,z+.8),.036,'Mast',n=5)
    for (a,b),(c,e) in zip(((0.,0.),(.45,.27),(.8,.42)),((.45,.27),(.8,.42),(1.,.47))):
        q.tube(rond(a*g,top+b*g*1.6,.9),rond(c*g,top+e*g*1.6,.9),.032,'Mast',n=5)
    zeil(q,rond(.05,z+.68),rond(.96*G,z+.86),rond(.97*g,top+.7*g,.9),rond(.04,top-.02),lij*(.24+.2*(1-op)),m)
    if op < .95:                                                           # the rest of the cloth lies on the boom
        for a,b,r in ((.06,.34,.1),(.34,.66,.12),(.66,.94,.08)):
            q.tube(rond(a*G,z+.64+.18*a),rond(b*G,z+.64+.18*b),r,m[0],.8*r,n=6)
    if fok:
        zeil(q,(.49*L,0,z+.5),(u-.2,lij*.44*B,z+.7),(u+(.47*L-u)*(1-fok)*.96,lij*.03,z+.4+(.88*H-.4)*fok),(u+(.49*L-u)*(1-fok)+.05,0,z+.4+(.9*H-.4)*fok),lij*.2,m,n=5)
    if kluiver:
        q.tube((.44*L,0,z+.4),(.5*L+kluiver,0,z+.74),.042,'Mast',.024,n=6)
        zeil(q,(.5*L+.94*kluiver,0,z+.8),(u+.46*L*.5,lij*.3*B,z+1.),(u+.03,lij*.03,z+.985*H),(u+.08,0,z+.995*H),lij*.2,m,n=5)
        q.tube((.5*L+kluiver,0,z+.74),(u,0,z+H-.02),.009,'Rubber',n=3)
    for a,c in ((.5*L,0.),(u-.4,.5*B),(u-.4,-.5*B),(u+.1,-lij*.5*B)):
        q.tube((u,0,z+H-.1),(a,c,z+.12),.009,'Rubber',n=3)
    q.tube(rond(G,z+.8),rond(g,top+.75*g,.9),.008,'Rubber',n=3)
    q.tube(rond(.8*g,top+.42*g*1.6,.9),(u,0,z+H-.12),.008,'Rubber',n=3)
    if wimpel:                                                             # a pennant in the wind
        a = WIND-q.hoek
        c, s = cos(a), sin(a)
        for e,r in ((.004,1),(-.004,-1)):
            q.face([(u-s*e,c*e,z+H+.07),(u+.8*c-s*e,.8*s+c*e,z+H-.03),(u-s*e,c*e,z+H-.13)][::r],wimpel)


WIND = pi-.75                             # it blows from the south-west, over the right shoulder of the viewer


def vlag_achter(q, u, z, w=.8, m=ROODWIT):
    q.tube((u+.04,0,z-.02),(u-.16,0,z+.95),.018,'Eik',n=4)
    x, d, h = q.point(u-.16,0,z+.93)
    vlaggen.append((x,d,h,w,m))


def tjalk(p, x, d, a, L=7.2, kleur='Teer', band='Mosterd', luik='Scheepsgroen', huid='Creme', vlag=ROODWIT, volk=2, **zeilen):
    """One of the old flat-bottomed barges, with leeboards, a low cabin with geraniums and its sails half hoisted."""
    B, z = .31*L, .3
    q = Vak(p,x,d,grond(d)+peil,a)
    hoog = romp(q,L,B,kleur,(.56,.33,.7),.32,.3,.42,band)
    roef(q,-.4*L,-.13*L,.6*B,z,.46,huid,luik,4)
    luiken(q,-.1*L,.17*L,.62*B,z-.04,luik)
    zwaard_groot(q,-.02*L,.52*B,.46,.16*L)
    q.face([(-.54*L,.0,-.1),(-.47*L,.0,-.1),(-.485*L,.0,.7),(-.54*L,.0,.62)],'Eik')
    q.face([(-.54*L,.012,.62),(-.485*L,.012,.7),(-.47*L,.012,-.1),(-.54*L,.012,-.1)],'Eik')
    q.tube((-.5*L,0,.64),(-.41*L,.05,.84),.036,'Eik',n=5)
    for s in (-1,1):                                                       # geraniums below the portholes and on the roof
        bak(q,-.27*L,s*(.3*B+.07),z+.1,.7)
    bak(q,-.2*L,0.,z+.5,.6,pi/2)
    H = zeilen.pop('H',.77*L)
    tuig(q,L,B,.24*L,z,H,**zeilen)
    q.tube((.4*L,-.3,.72),(.4*L,.3,.72),.09,'Gietijzer',n=8)
    r = Random(round(97*x+31*d))
    for u,v,h in ((-.445,.16,.46),(.36,-.2,.44),(-.02,.36,.46),(.3,.24,.42))[:volk]:
        mens(q,u*L,v*B,z+.06 if u > 0 else z+.12,r.choice(zomer),h)
    if vlag:
        vlag_achter(q,-.5*L,hoog(-.5),.8,vlag)
    return q


def zwaard_groot(q, u, b, z, l):
    """The leeboards: broad fans of oak that hang on both sides."""
    for s in (-1,1):
        pts = [(u-.1*l,z+.1),(u+.1*l,z+.1),(u+.24*l,z-.12),(u+.3*l,z-.34),(u+.12*l,z-.44),(u-.4*l,z-.42),(u-.74*l,z-.28),(u-.5*l,z-.02)]
        vorm = [(-e,h) for e,h in pts]
        for v,m,r in ((.09,'Mast',1),(.05,'Eik',-1)):
            hoek_ = [(e,s*(b+v),h) for e,h in vorm]
            q.face(hoek_[::-s*r],m)


def vaar(x, d, a, L, B, kracht=.8):
    """Give a moving ship its wake. Returns the place and the course again."""
    VAART.append((x+.5*L*cos(a),d+.5*L*sin(a),a,L,.46*B,kracht))
    return x, d, a


def juicher(q, u, v, z, kleur, h=.5, hoofd=None, sjerp=None):
    """Someone who cheers with both arms up."""
    mens(q,u,v,z,kleur,h,hoofd)
    for s in (-1,1):
        q.tube((u,v+s*.13*h,z+.74*h),(u+.05*h,v+s*.3*h,z+1.12*h),.04*h,kleur,n=4)
        q.tube((u+.05*h,v+s*.3*h,z+1.12*h),(u+.06*h,v+s*.31*h,z+1.2*h),.034*h,'d9a27c',n=4)
    if sjerp:
        q.tube((u+.11*h,v-.12*h,z+.76*h),(u+.11*h,v+.1*h,z+.44*h),.03*h,sjerp,n=4)


def slinger(p, a, b, door=.3, n=10):
    """A string of small bulbs from a to b."""
    punt = lambda t: tuple(s+(e-s)*t-(4*door*t*(1-t) if k == 2 else 0.) for k,(s,e) in enumerate(zip(a,b)))
    for i in range(8):
        p.tube(punt(i/8),punt((i+1)/8),.008,'Rubber',n=3)
    for i in range(n):
        x, d, z = punt((i+.5)/n)
        lathe(p,x,d,[(z-.1,.014),(z-.055,.046),(z,.014)],'Peertje',5)


# The ships at the left quay lie stern on, their bows point to the open water.
p = city_parts()
for d0,L,da,kleur,band,luik,huid,look in (
        (-19.6,6.6,.05,'Scheepsgroen','Creme','Scheepsrood','Creme',dict(m=TAAN,op=.74,fok=.7,lij=1,hoek=.16,vlag=DRIEKLEUR)),
        (-24.,7.2,-.03,'Teer','Mosterd','Scheepsgroen','Wit',dict(m=ROOM,op=.6,fok=.85,lij=1,hoek=.2)),
        (-28.6,6.8,.04,'Scheepsbruin','Wit','Teer','Creme',dict(m=BRUIN,op=.82,fok=.6,lij=1,hoek=.12,vlag=DRIEKLEUR)),
        (-33.4,7.4,-.05,'Teer','Mosterd','Scheepsrood','Wit',dict(m=TAAN,op=.66,fok=.78,lij=1,hoek=.22))):
    x = buiten.at(buiten.bij(d=d0))[0]+.5+L/2
    q = tjalk(p,x,d0,da,L,kleur,band,luik,huid,**look)
    for s in (-1,1):                                                       # lines to the quay and a gangway
        X, D, _ = buiten.at(buiten.bij(d=d0+s*.9),.2)
        p.tube(q.point(-.47*L,s*.3,.5),(X,D,.1),.012,'Creme',n=3)
    a, b = q.point(-.42*L,.62,.42), (buiten.at(buiten.bij(d=d0+.62),.3)[0],d0+.62,.06)
    p.face([(a[0],a[1]-.16,a[2]),(a[0],a[1]+.16,a[2]),(b[0],b[1]+.16,b[2]),(b[0],b[1]-.16,b[2])][::-1],'Vlonder')
    if L > 7.:                                                             # bulbs from the masthead to bow and stern
        top = q.point(.24*L,0,.3+.77*L)
        for u in (.5,-.5):
            slinger(p,top,q.point(u*L,0,.8),.35,11)
p.draw('Oude haven • linkerkade',0,0,0)
p = city_parts()                          # moored along the other quays
for s,o,L,keer,kleur,band,luik,look in (
        (RECHTS(-19.6),-1.35,6.8,1,'Teer','Mosterd','Scheepsgroen',dict(m=TAAN,op=.55,fok=.5,lij=1,hoek=.3)),
        (RECHTS(-10.6),-1.3,6.4,1,'Scheepsgroen','Creme','Scheepsrood',dict(m=ROOM,op=.6,fok=0.,lij=1,hoek=.3,vlag=DRIEKLEUR)),
        (stad_.bij(x=9.2,vanaf=KOP),-1.3,6.,-1,'Teer','Wit','Scheepsblauw',dict(m=ROOM,op=.7,fok=.6,lij=-1,hoek=.1)),
        (GRACHT(10.4),-1.05,5.4,1,'Scheepsbruin','Mosterd','Scheepsgroen',dict(m=BRUIN,op=.6,fok=0.,lij=1,hoek=.2,vlag=None)),
        (stad_.bij(d=13.,vanaf=MOND),-1.05,5.4,-1,'Scheepsgroen','Creme','Teer',dict(m=TAAN,op=.7,fok=0.,lij=1,hoek=.2,vlag=None))):
    x, d, a = stad_.at(s,o)
    tjalk(p,x,d,a+(0. if keer > 0 else pi),L,kleur,band,luik,'Creme',**look)
p.draw('Oude haven • schepen',0,0,0)


p = city_parts()                          # the large barge that sails in, with a crew of students
GX, GD, GA, GL = 1.7,-27.2,2.36,8.4
q = tjalk(p,*vaar(GX,GD,GA,GL,.31*GL,1.1),GL,'Teer','Mosterd','Scheepsgroen','Creme',ROODWIT,0,m=TAAN,op=1.,fok=1.,kluiver=1.5,lij=-1,hoek=.92,H=6.7)
# A strand of lights from the truck of the mast to the flagstaff on the stern.
slinger(q,(.24*GL,.033,6.96),(-.5*GL-.16,0.,1.44),.57,17)
for u,v,z in [(-.18*GL,.84,1.13),(.29*GL,.39,1.04)]:
    q.vertical(u,v,.37,z,.017,'Mast',n=5)
    lathe(q,u,v,[(z-.02,.071),(z+.105,.087),(z+.15,.055)],'Peertje',7)
    lathe(q,u,v,[(z+.15,.1),(z+.216,.018)],'Goud',7)
    lichten.append((q.point(u,v+.112,z+.09),.14))
r = Random(1574)
for u,v,m,sj in ((-.455,.12,'27384e',None),(-.36,.36,'f4f1ea','c8322c'),(-.3,-.38,'27384e','f4f1ea'),(-.06,.4,'f4f1ea','c8322c'),(.02,-.41,'c8322c','f4f1ea'),(.1,.4,'27384e','f4f1ea'),(.17,-.4,'f4f1ea','c8322c'),
                 (.31,.22,'c8322c','f4f1ea'),(.33,-.2,'f4f1ea','c8322c'),(.41,.04,'27384e','f4f1ea')):
    (mens if sj is None else juicher)(q,u*GL,v*.31*GL,.36,m,r.uniform(.5,.56),*((r.choice(haar),sj) if sj else ()))
p.draw('Zeilende tjalk',0,0,0)


def kapel_sloep(p, x, d, a):
    """A long sloop with a brass band."""
    L, B = 5.8, 1.7
    q = Vak(p,*(lambda x,d,a: (x,d,grond(d)+peil,a))(*vaar(x,d,a,L,B,.8)))
    hoog = romp(q,L,B,'Wit',(.4,.32,.56),.42,.12,.8,'Scheepsrood','Vlonder','Scheepsblauw')
    q.block(0,0,.24,.74*L,.66*B,.06,'Eik')
    r = Random(3)
    soorten = ('hoorn','trompet','trompet','schuif','tuba','hoorn','schuif','trompet','trom','tuba')
    for i,wat in enumerate(soorten):
        u, v = (-.32+.16*(i//2))*L, (.22 if i%2 else -.22)*B
        q.block(u-.04,v,.36,.24,.26,.2,'Eik')
        for s in (-1,1):                                                   # seated: the legs forward
            q.tube((u,v+s*.06,.48),(u+.2,v+s*.06,.48),.04,'293445',n=4)
            q.tube((u+.2,v+s*.06,.48),(u+.22,v+s*.06,.3),.034,'293445',n=4)
        q.vertical(u,v,.44,.76,.085,'b3282d',.105,n=7)
        q.vertical(u,v,.76,.88,.05,'d9a27c',.058,n=6)
        q.vertical(u,v,.86,.95,.075,'f4f1ea',.07,n=7)
        q.tube((u,v-.1,.72),(u+.2,v-.03,.72),.028,'b3282d',n=4)
        q.tube((u,v+.1,.72),(u+.2,v+.03,.7),.028,'b3282d',n=4)
        if wat == 'tuba':
            q.tube((u+.17,v,.5),(u+.15,v,.92),.05,'Goud',.075,n=7)
            q.tube((u+.15,v,.92),(u+.16,v,1.1),.08,'Goud',.2,n=9)
        elif wat == 'trom':
            q.tube((u+.3,v-.13,.74),(u+.3,v+.13,.74),.26,'f4f1ea',n=12)
            for s in (-1,1):
                q.tube((u+.3,v+s*.12,.74),(u+.3,v+s*.15,.74),.27,'Rood',n=12)
        else:
            l = .62 if wat == 'schuif' else .4
            q.tube((u+.1,v,.8),(u+.1+l,v,.84),.02,'Goud',n=5)
            q.tube((u+.1+l,v,.84),(u+.2+l,v,.85),.024,'Goud',.1,n=8)
            if wat != 'trompet':
                q.tube((u+.16,v,.74),(u+.1+.8*l,v,.78),.018,'Goud',n=4)
    mens(q,-.43*L,0.,.32,'27384e',.52)
    juicher(q,.43*L,0.,.34,'27384e',.5)
    vlag_achter(q,-.5*L,hoog(-.5),.8)


def roei_acht(p, x, d, a, n=8, hemd='f4f1ea', blad='c8392c', kleur='f3efe4', k=1.2):
    """A rowing eight or four with its cox, the blades in the water."""
    L = 1.3+.6*n
    q = Vak(p,*(lambda x,d,a: (x,d,grond(d)+peil,a))(*vaar(x,d,a,k*L,.22*k,.45)),k)
    rings(q,[[(u*L,v*b,z) for v,z in ((-1.,.1),(-.6,0.),(.6,0.),(1.,.1),(0.,.12))] for u,b in ((-.5,.008),(-.36,.08),(0.,.115),(.36,.08),(.5,.008))],kleur)
    for i in range(n):
        u, s = (i-(n-1)/2)*.6-.12, (-1)**i
        q.vertical(u,0,.1,.34,.06,hemd,.075,n=6)
        q.vertical(u,0,.34,.44,.04,'d9a27c',.048,n=6)
        q.vertical(u,0,.42,.48,.05,lot.choice(haar),.03,n=6)
        q.tube((u+.14,s*.05,.24),(u+.34,s*1.18,.05),.015,'f1e6d2',n=4)
        q.face([(u+.3,s*1.,.075),(u+.4,s*1.02,.075),(u+.42,s*1.3,.035),(u+.31,s*1.3,.035)][::s],blad)
        for t in (-1,1):
            q.tube((u+.02,t*.06,.3),(u+.15,s*.13,.25),.02,'d9a27c',n=4)
        q.tube((u,.03,.14),(u+.3,.03,.18),.034,'293445',n=4)
    u = (n/2+.02)*.6+.1
    q.vertical(u,0,.08,.3,.06,'27384e',.068,n=6)
    q.vertical(u,0,.3,.43,.044,'d9a27c',.048,n=6)
    q.vertical(u,0,.41,.47,.052,'c8392c',.03,n=6)


def kano(p, x, d, a, kleur, k=1.4):
    q = Vak(p,x,d,grond(d)+peil,a,k)
    rings(q,[[(u,v*b,z) for v,z in ((-1.,.07),(-.6,0.),(.6,0.),(1.,.07),(0.,.1))] for u,b in ((-.62,.01),(-.4,.075),(0.,.11),(.4,.075),(.62,.01))],kleur)
    for u in (-.17,.2):
        q.vertical(u,0,.05,.2,.04,'3f6a8f' if u < 0 else 'f1e6d2',.05,n=6)
        q.vertical(u,0,.2,.28,.03,'d9a27c',.034,n=6)
        q.vertical(u,0,.26,.3,.036,lot.choice(haar),.022,n=6)
        q.tube((u+.09,-.28,.1),(u+.07,.28,.28),.009,'Eik',n=4)


def roeiboot(p, x, d, a, L=2.5, kleur='Scheepsgroen', volk=2, varend=True):
    """A small wooden rowing boat."""
    B = .36*L
    if varend:
        vaar(x,d,a,L,B,.35)
    q = Vak(p,x,d,grond(d)+peil,a)
    romp(q,L,B,kleur,(.24,.2,.34),.5,.16,.74,'Wit','Vlonder','Scheepsrood')
    for u in (-.26,.02,.26):
        q.block(u*L,0,.17,.1,.74*B,.03,'Eik')
    if volk:
        mens(q,.02*L,0,.05,lot.choice(zomer),.5)
        for s in (-1,1):
            q.tube((.1*L,s*.1,.3),(.0,s*1.05,.06),.018,'f1e6d2',n=4)
            q.face([(-.02,s*.86,.1),(.1,s*.88,.1),(.12,s*1.2,.03),(-.01,s*1.2,.03)][::s],'f1e6d2')
    if volk > 1:
        mens(q,-.26*L,.03,.05,lot.choice(zomer),.48)
    return q


def bevoorrading(p, x, d, a, L=5.6, B=1.9):
    """An open barge that brings barrels of herring and baskets of white bread."""
    q = Vak(p,x,d,grond(d)+peil,a)
    rings(q,[[(t*u,s*v,z) for t,s in ((-1,-1),(1,-1),(1,1),(-1,1))] for u,v,z in ((.42*L,.42*B,-.15),(.5*L,.5*B,.24),(.5*L,.5*B,.4))],'Scheepsbruin')
    rings(q,[[(t*u,s*v,z) for t,s in ((-1,-1),(1,-1),(1,1),(-1,1))] for u,v,z in ((.5*L+.03,.5*B+.03,.36),(.5*L+.03,.5*B+.03,.46),(.47*L,.44*B,.46),(.47*L,.44*B,.3))],'Wit',False)
    q.block(0,0,.34,.95*L,.9*B,.03,'Vlonder')
    for i in range(5):
        for j in range(2):
            u, v = (-.38+.1*i)*L, (-.24+.48*j)*B
            lathe(q,u,v,[(.35,.17),(.6,.22),(.85,.17)],'Mast',10)
            for z in (.44,.72):
                lathe(q,u,v,[(z,.212),(z+.035,.213)],'Gietijzer',10,caps=False)
            lathe(q,u,v,[(.845,.15),(.88,.02)],('b9c6cd','9fb0ba')[(i+j)%2],8)
    for i in range(3):
        for j in range(2):
            mand(q,(.17+.12*i)*L,(-.22+.44*j)*B,.35,1.35)
    mens(q,-.46*L,.1*B,.38,'5a4636',.52,'2f3a4c')
    mens(q,.06*L,.04*B,.38,'c9a96a',.52)
    return q


def mand(q, u, v, z, k=1.):
    """A basket heaped with loaves."""
    lathe(q,u,v,[(z,.15*k),(z+.2*k,.21*k)],'c39a5c',9)
    for i in range(6):
        a = i*1.05
        t = .11*k if i < 5 else 0.
        q.tube((u+t*cos(a)-.06*k,v+t*sin(a),z+(.22 if i < 5 else .29)*k),(u+t*cos(a)+.06*k,v+t*sin(a),z+(.23 if i < 5 else .3)*k),.058*k,('f0d9a6','e8c98a')[i%2],.05*k,n=6)


def eend(p, x, d, h, m='7a5a3e', kop='2f5a45', k=1.7):
    q = Vak(p,x,d,grond(d)+peil,h,k)
    q.tube((-.12,0,.045),(.09,0,.05),.065,m,.045,n=6)
    q.tube((-.16,0,.1),(-.02,0,.07),.03,m,.05,n=5)
    q.tube((.08,0,.06),(.12,0,.15),.028,kop,.036,n=5)
    q.tube((.13,0,.15),(.19,0,.14),.018,'e2a53a',.008,n=5)


def zwaan(p, x, d, h, k=2.):
    q, n = Vak(p,x,d,grond(d)+peil,h,k), 8
    romp_ = ((-.17,.012,.1),(-.13,.04,.075),(-.05,.07,.06),(.04,.072,.05),(.1,.045,.05),(.125,.014,.06))
    rings(q,[[(u,r*cos(2*pi*i/n),z+.8*r*sin(2*pi*i/n)) for i in range(n)] for u,r,z in romp_],'Wit')
    for s in (-1,1):                                                       # the folded wings
        q.tube((-.15,s*.02,.125),(.06,s*.045,.09),.022,'Wit',.036,n=5)
    for a,b,r,t in (((.1,0,.07),(.15,0,.13),.024,.019),((.15,0,.13),(.13,0,.2),.019,.016),((.13,0,.2),(.165,0,.235),.016,.019),((.165,0,.235),(.2,0,.22),.02,.013)):
        q.tube(a,b,r,'Wit',t,n=5)
    q.tube((.2,0,.22),(.24,0,.2),.012,'e07f3f',.006,n=4)


p = city_parts()
kapel_sloep(p,-2.9,-38.6,.42)
p.draw('Sloep met blaaskapel',0,0,0)
p = city_parts()
roei_acht(p,-3.5,-48.,2.97)
p.draw('Roeiers • acht',0,0,0)
p = city_parts()
bevoorrading(p,*(lambda x,d,a: (x,d,a))(*stad_.at(RECHTS(-42.6),-1.15)))
for x,d,a,L,kleur,volk in ((-1.6,-17.6,2.7,2.6,'Scheepsrood',2),(-7.4,-52.,.5,2.6,'Scheepsgroen',2),(6.2,-7.4,.4,2.4,'Scheepsblauw',2),(-18.4,-2.6,2.3,2.4,'Scheepsgroen',2)):
    roeiboot(p,x,d,a,L,kleur,volk)
for x,d,a,kleur in ((-6.2,-42.4,.9,'Rood'),(-7.1,-44.6,.8,'Mosterd'),(-1.2,-12.4,2.1,'Rood'),(-1.2,-53.4,2.6,'2f6f8f'),(-15.8,-5.2,2.3,'Mosterd')):
    kano(p,x,d,a,kleur)
for x,d,h in ((.1,-41.,2.6),(-.8,-41.9,2.2),(-9.3,-39.4,.5),(-9.9,-40.6,.2),(1.4,-8.2,.8),(.7,-9.2,1.2)):
    zwaan(p,x,d,h)
for i,(x,d,h) in enumerate(((-4.6,-51.6,.6),(-5.3,-52.3,.3),(-4.1,-52.9,.9),(-8.3,-47.6,1.4),(-8.9,-48.4,1.),(.4,-45.,2.8),(-.2,-45.8,2.5),(-3.6,-9.8,.2),(-4.4,-10.4,.5))):
    eend(p,x,d,h,*(('7a5a3e','2f5a45') if i%2 else ('8f7657','8f7657')))
p.draw('Bootjes en zwanen',0,0,0)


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


def fiets(p, x, d, a, z=None, k=1.35, rijder=None):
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


STOFFEN = ('7a2f2b','2f4a5f','5a4a2f','3f5a3f','8a5a2c','4a3550','a5532f','2f3a44')


def oud(p, x, d, a, soort='man', h=.56, m=None, z=None):
    """Someone in the dress of 1574, facing -v: man, vrouw, schutter with a pike, trom with a drum or vaandrig with a banner."""
    q = Vak(p,x,d,grond(d)+.02 if z is None else z,a,h/.56)
    m = m or lot.choice(STOFFEN)
    if soort == 'vrouw':
        lathe(q,0,0,[(0.,.16),(.06,.158),(.2,.11),(.29,.066)],m,10)
        q.face([(-.07,-.157,.02),(.07,-.157,.02),(.045,-.075,.27),(-.045,-.075,.27)],'Wit')
        q.vertical(0,0,.28,.42,.064,lot.choice(STOFFEN),.076,n=7)
        lathe(q,0,0,[(.41,.085),(.425,.09),(.45,.045)],'Wit',9)
        q.vertical(0,0,.43,.52,.04,'d9a27c',.044,n=7)
        lathe(q,0,.012,[(.47,.06),(.53,.062),(.57,.022)],'Wit',9)
    else:
        for s in (-1,1):
            q.tube((s*.045,0,0),(s*.04,0,.22),.026,'e9e2d2' if soort != 'schutter' else 'c89a3a',n=5)
            q.block(s*.046,-.02,.014,.045,.09,.03,'2b2522')
            q.tube((s*.045,0,.17),(s*.04,0,.3),.05,m,.045,n=6)
        q.vertical(0,0,.28,.43,.062,m,.082,n=7)
        lathe(q,0,0,[(.425,.05),(.437,.095),(.455,.05)],'Wit',9)
        q.vertical(0,0,.44,.53,.04,'d9a27c',.044,n=7)
        if soort == 'schutter':
            lathe(q,0,0,[(.505,.08),(.515,.08),(.52,.055),(.57,.045),(.6,.01)],'Zink',9)
            q.tube((-.08,-.075,.4),(.08,-.075,.3),.02,'d9822b',n=4)
        else:
            lathe(q,0,0,[(.515,.095),(.525,.095),(.53,.055),(.585,.048),(.59,.01)],'2b2522',9)
            q.tube((.04,.02,.54),(.1,.08,.6),.016,('f6f2ea','c8322c')[lot.randrange(2)],.006,n=4)
    for s in (-1,1):
        hand = (s*.1,-.09,.36) if soort in ('schutter','vaandrig') and s > 0 else (s*.06,-.17,.34) if soort == 'trom' else (s*.085,-.06,.27)
        q.tube((s*.09,0,.4),hand,.026,m,.02,n=4)
    if soort == 'schutter':
        q.tube((.1,-.09,0.),(.1,-.09,1.35),.011,'Mast',n=4)
        q.tube((.1,-.09,1.35),(.1,-.09,1.47),.018,'Zink',.002,n=4)
    if soort == 'trom':
        q.tube((-.02,-.15,.16),(-.02,-.17,.32),.1,'Wit',n=10)
        for z in (.16,.31):
            q.tube((-.02,-.15-.001*z,z-.01),(-.02,-.152,z+.02),.106,'Rood',n=10)
    if soort == 'vaandrig':
        q.tube((.1,-.09,.1),(.16,-.14,1.35),.013,'Mast',n=4)
        X, D, Z = q.point(.158,-.137,1.32)
        vlaggen.append((X,D,Z,.8,ROODWIT))


def kraam(p, x, d, a, kleur, soort, w=1.7, l=.8):
    """A stall under a striped cloth with a string of bulbs. soort: haring, brood, kaas or snoep."""
    q = Vak(p,x,d,grond(d),a)
    q.block(0,-.06,.17,.94*w,.5,.34,'Eik')
    q.block(0,-.325,.17,.97*w,.02,.3,'Wit')
    for i in range(6):
        q.block((i-2.5)*.16*w,-.338,.17,.08*w,.012,.3,kleur)
    n = 6
    for i in range(n):
        for j in range(2):
            u, v, z = (i-(n-1)/2)*.15*w, -.2+.2*j, .36+.05*j
            if soort == 'haring':                                          # trays with silver fish
                q.block(u,v,z,.13*w,.17,.03,'Wit')
                for k in range(4):
                    q.tube((u-.075,v-.06+.04*k,z+.03),(u+.075,v-.06+.04*k,z+.035),.017,('b9c6cd','8fa3b0')[k%2],.007,n=4)
            elif soort == 'brood':
                for k in range(3):
                    q.tube((u-.08,v-.055+.055*k,z+.03),(u+.08,v-.055+.055*k,z+.03),.042,('f0d9a6','e8c98a')[(i+k)%2],.036,n=6)
            elif soort == 'kaas':
                lathe(q,u,v,[(z-.02,.08),(z+.02,.095),(z+.07,.08)],('f2c431','c8322c')[(i+j)%2],9)
            else:
                q.block(u,v,z+.02,.12*w,.16,.08,('d8506a','f0b83c','6f9f4c','e07f3f','f4ead2','8f5f3a')[(i*2+j)%6])
    for u in (-w/2,w/2):
        for v in (-l/2,l/2):
            q.vertical(u,v,0.,.98+.14*(v > 0),.02,'Zink',n=4)
    n = 10
    for i in range(n):
        u0, u1 = (i/n-.5)*1.1*w, ((i+1)/n-.5)*1.1*w
        m = kleur if i%2 else 'Zeil'
        q.face([(u0,-l/2-.2,.96),(u1,-l/2-.2,.96),(u1,.08,1.3),(u0,.08,1.3)],m)
        q.face([(u0,.08,1.3),(u1,.08,1.3),(u1,l/2+.14,1.06),(u0,l/2+.14,1.06)],m)
        q.face([(u0,-l/2-.2,.84),(u1,-l/2-.2,.84),(u1,-l/2-.2,.96),(u0,-l/2-.2,.96)],m)
    for i in range(6):
        lathe(q,(i-2.5)*.18*w,-l/2-.24,[(.78,.014),(.825,.044),(.88,.014)],'Peertje',5)
    q.block(0,.22,.62,.8*w,.04,.03,'Lichtraam')                             # a lamp below the cloth
    for u,m,b in ((-.24*w,'f4f1ea','3f5a78'),(.2*w,'f4f1ea','8f2f28')):    # who sells
        q.vertical(u,.16,0.,.5,.085,b,.09,n=6)
        q.vertical(u,.16,.36,.58,.092,m,.08,n=7)
        q.vertical(u,.16,.58,.68,.045,'d9a27c',.05,n=6)
        q.vertical(u,.16,.66,.73,.06,'Wit',.055,n=7)
    return q


def ketel(p, x, d, a, k=1.):
    """A big pot of stew over a wood fire, with a cook."""
    q = Vak(p,x,d,grond(d)+.02,a,k)
    for i in range(3):
        t = 2*pi*i/3+.5
        q.tube((.42*cos(t),.42*sin(t),0.),(-.03*cos(t),-.03*sin(t),1.16),.024,'Gietijzer',n=5)
    q.tube((0,0,1.1),(0,0,.66),.01,'Gietijzer',n=4)
    lathe(q,0,0,[(.18,.13),(.24,.24),(.38,.3),(.52,.285),(.55,.31),(.58,.31)],'Gietijzer',14)
    lathe(q,0,0,[(.575,.275),(.6,.18),(.615,.02)],'Hutspot',12)
    for i in range(7):
        q.block(.16*cos(2.4*i),.16*sin(2.4*i),.605,.05,.04,.035,('e9b04a','c8612c','7a4a34')[i%3])
    for i in range(5):
        t = 2*pi*i/5
        q.tube((.3*cos(t),.3*sin(t),.05),(.04*cos(t+.4),.04*sin(t+.4),.09),.038,'Eik',n=5)
        lathe(q,.12*cos(t+.3),.12*sin(t+.3),[(.06,.05),(.13,.045),(.23,.004)],'Vuur',5)
    return q


def cheval(q, robe, selle, k=1.):
    """A galloping wooden horse on its brass pole, nose to +u."""
    h = Vak(q,0,0,0,0,k)
    h.tube((-.24,0,.36),(.2,0,.38),.105,robe,.1,7)
    h.tube((.17,0,.4),(.33,0,.62),.075,robe,.055,6)
    h.tube((.3,0,.63),(.46,0,.53),.06,robe,.035,6)
    h.tube((.12,0,.5),(.29,0,.68),.03,selle,.02,4)
    h.tube((-.3,0,.4),(-.42,0,.2),.035,selle,.012,4)
    for s in (-1,1):
        h.tube((.17,s*.06,.32),(.32,s*.06,.16),.032,robe,.02,4)
        h.tube((-.24,s*.06,.32),(-.36,s*.06,.12),.032,robe,.02,4)
    h.block(-.03,0,.485,.2,.17,.05,selle)
    h.tube((-.03,0,.0),(-.03,0,1.1),.014,'Goud',n=5)


def draaimolen(p, x, d, R=1.75):
    """The small carousel: a red and white tent with a row of bulbs, twelve horses under it."""
    q, r = Vak(p,x,d,grond(d),.2), Random(1784)
    lathe(q,0,0,[(-.05,R+.24),(.08,R+.24),(.1,R+.02)],'Rood',24)
    lathe(q,0,0,[(.1,R),(.17,R),(.18,R-.05)],'Mosterd',24)
    q.face([((R-.05)*cos(i*pi/12),(R-.05)*sin(i*pi/12),.184) for i in range(24)],'Vlonder')
    lathe(q,0,0,[(.18,.5),(.26,.45),(1.36,.45),(1.44,.56)],'Creme',12)
    for i in range(12):
        vlak(Vak(q,0,0,0,i*pi/6+pi/12),-.09,.09,.4,1.2,-.45*cos(pi/12)-.006,('cool','Goud')[i%2])
    n = 20
    kring = lambda r_,z,i: (r_*cos(2*pi*i/n),r_*sin(2*pi*i/n),z)
    for i in range(n):
        m = ('Rood','Zeil')[i%2]
        for (r0,z0),(r1,z1) in (((R+.12,1.46),(.62*R,1.82)),((.62*R,1.82),(.12*R,2.4))):
            q.face([kring(r0,z0,i),kring(r0,z0,i+1),kring(r1,z1,i+1),kring(r1,z1,i)],m)
        q.face([kring(R+.12,1.46,i),kring(R+.12,1.46,i+1),kring(R-.3,1.4,i+1),kring(R-.3,1.4,i)][::-1],'Creme')
        o = [kring(R+.13,1.24,i),kring(R+.13,1.18,i+.5),kring(R+.13,1.24,i+1),kring(R+.13,1.49,i+1),kring(R+.13,1.49,i)]
        q.face(o,('Mosterd','2f5f7f')[i%2])
        q.face(o[::-1],'Creme')
        for j in (0.,.5):
            u, v, z = kring(R+.17,1.5,i+j)
            lathe(q,u,v,[(z-.045,.02),(z,.05),(z+.045,.02)],'Peertje',5)
    lathe(q,0,0,[(2.36,.14*R),(2.44,.34),(2.6,.3),(2.72,.1),(2.8,.04)],'Goud',12)
    X, D, Z = q.point(0,0,3.4)
    q.vertical(0,0,2.78,3.44,.02,'Mast',n=5)
    vlaggen.append((X,D,Z,.7,ROODWIT))
    for ring,s,aantal in ((0,.78*R,9),(1,.48*R,5)):
        for i in range(aantal):
            t = 2*pi*(i+.35*ring)/aantal
            c = Vak(q,s*cos(t),s*sin(t),.18+.12*r.random(),t+pi/2)
            cheval(c,r.choice(('f4ead6','f4ead6','6d4a35','d9b98c','c9c3bb')),r.choice(('Rood','2f6b52','34608a','d3963a')),.8-.08*ring)
            if r.random() < .5:                                            # a child in the saddle
                k = .8-.08*ring
                c.vertical(-.03*k,0,.5*k,.72*k,.07*k,r.choice(zomer),.08*k,n=6)
                c.vertical(-.03*k,0,.72*k,.86*k,.055*k,'d9a27c',.05*k,n=6)
                c.vertical(-.03*k,0,.82*k,.9*k,.06*k,r.choice(haar),.04*k,n=6)
    return q


def vlaggenmast(p, x, d, h=3.6, w=1.25, m=ROODWIT):
    z = grond(d)
    p.vertical(x,d,z,z+.12,.07,'Arduin',n=6)
    p.vertical(x,d,z+.1,z+h,.034,'Wit',.02,n=6)
    lathe(p,x,d,[(z+h,.012),(z+h+.05,.05),(z+h+.1,.012)],'Goud',7)
    vlaggen.append((x,d,z+h-.06,w,m))
    return x, d, z+h


for oever,s0,s1,banen in (
        (buiten,0.,buiten.bij(d=-14.),((.28,1.2,'Kade',.012),(1.2,2.9,'Kinderkopjes',.012),(2.9,3.6,'Stoep',.03))),
        (stad_,BRUG_L+3.4,KOP-2.2,((.28,.95,'Kade',.012),(1.9,2.46,'Stoep',.03))),
        (stad_,KOP+2.2,BRUG_R-3.4,((.28,.95,'Kade',.012),(1.9,2.46,'Stoep',.03))),
        (stad_,BRUG_R+1.4,HOEK-3.4,((.28,1.05,'Kade',.012),)),
        (stad_,HOEK+2.2,stad_.lengte,((.28,1.25,'Kade',.012),))):
    for o0,o1,m,z in banen:
        strook(erf,oever,s0,s1,o0,o1,m,z)
RIJEN = (                                 # rows of houses that face the viewer: first corner, side of the harbour, number, seed and the first house
    (19.,-9.6,1,3,41,('Baksteen','Pannen','trap')), (17.4,-20.8,1,3,42,('Creme','Pannen donker','klok')), (15.6,-32.,1,4,43,('Baksteen bruin','Pannen','hals')),
    (13.6,-43.4,1,4,44,('Baksteen','Pannen oud','trap')), (12.6,-55.,1,4,45,('Baksteen donker','Pannen','klok')), (12.,-66.6,1,4,46,('Baksteen','Pannen','trap')),
    (-15.4,-16.2,-1,4,51,('Baksteen donker','Pannen','trap')), (-15.1,-27.6,-1,4,52,('Baksteen','Pannen','hals')), (-15.,-39.,-1,4,53,('Baksteen bruin','Pannen donker','trap')),
    (-14.9,-50.6,-1,4,54,('Creme','Pannen','klok')), (-14.8,-62.4,-1,4,55,('Baksteen','Pannen','trap')))
p = city_parts()
for x0,d0,kant,n,seed,eerste in RIJEN:
    r = Random(seed)
    b = rij(p,lambda s,terug: (x0+kant*s,d0+terug,0.),[r.uniform(1.9,2.35) for _ in range(n)],seed,l=(3.1,3.5),h=(1.75,2.2),cafe=.3,eerste=(eerste,))
    lap(erf,x0+kant*(b/2-.1),d0-.42,0.,b+.8,.76,'Stoep',.037)
    x1, x2 = sorted((x0+kant*.9,x0+kant*(b+4.)))
    VLAKKEN.append(('Gras',[(x1,d0+4.3),(x2,d0+4.3),(x2,d0+8.2),(x1,d0+8.2)]))          # the gardens behind them
p.draw('Kades • gevels',0,0,0)
straat = [(18.4,-4.),(16.6,-8.),(15.,-20.),(13.2,-31.),(11.5,-42.5),(10.7,-54.),(10.2,-66.),(10.2,-96.)]                # grey setts along the houses behind the fair
VLAKKEN.insert(1,('Kinderkopjes',Oever(straat,2).punten+[(44.,-96.),(44.,-4.)]))
p = city_parts()
for oever,s,lang,keer in ((stad_,RECHTS(-25.6),2.,1),(stad_,RECHTS(-50.4),2.2,1),(buiten,buiten.bij(d=-12.6),1.8,1)):
    kadetrap(p,oever,s,lang,keer=keer)
for oever,s0,s1 in ((buiten,3.,buiten.bij(d=-14.)),(stad_,RECHTS(-7.),stad_.lengte-20.),(stad_,BRUG_R+2.,HOEK-3.)):
    for s in stappen(s0,s1,2.4):
        bolder(p,*oever.at(s,.17)[:2])
for s in stappen(16.,buiten.bij(d=-15.),5.2):
    x, d, a = buiten.at(s+1.1,.95)
    bankje(p,x,d,a)
for i,d in enumerate((-19.2,-20.6,-30.8,-32.2,-33.6,-42.2,-43.6)):          # tables under parasols on the left quay
    x, d, a = buiten.at(buiten.bij(d=d),2.9)
    parasol(p,x,d,.55,1.,'Zeil' if i%2 else 'c8322c')
    tafel(p,x+.05,d-.1,a+.3*(-1)**i,2)
p.draw('Kades • trappen en bolders',0,0,0)


group('19  •  Drie oktober')
p = city_parts()
X0, D0 = 5.1, -47.6
draaimolen(p,X0,D0)
p.draw('Draaimolen',0,0,0)
p = city_parts()
KRAMEN = ((12.7,-15.4,-1.25,'c8322c','haring'),(11.4,-20.6,-1.25,'2f5f7f','brood'),(10.,-26.,-1.2,'c8322c','snoep'),(8.1,-31.4,-1.12,'c8322c','brood'),(6.2,-36.8,-1.1,'c8322c','haring'),
          (10.4,-37.4,-1.3,'2f5f7f','kaas'),(9.7,-44.,-1.35,'c8322c','brood'),(9.2,-51.,-1.4,'2f5f7f','haring'),(4.2,-55.8,.1,'c8322c','brood'),(6.8,-56.2,.05,'2f5f7f','snoep'),
          (14.4,-18.4,-1.3,'c8322c','kaas'),(12.6,-29.,-1.3,'2f5f7f','snoep'))
for x,d,a,kleur,soort in KRAMEN:
    kraam(p,x,d,a,kleur,soort)
p.draw('Haring en wittebrood',0,0,0)
p = city_parts()
KETELS = ((4.5,-41.4),(9.3,-28.6),(3.3,-52.))
for x,d in KETELS:
    ketel(p,x,d,.4,1.15)
    oud(p,x+.5,d+.36,.7,'vrouw',m='2f4a5f')
    p.tube((x+.4,d+.24,grond(d)+.5),(x+.12,d+.06,grond(d)+.72),.013,'Eik',n=4)
r = Random(1574)
for x,d,a,soort in ((2.7,-44.8,-.3,'vaandrig'),(3.3,-44.4,-.2,'schutter'),(3.75,-44.7,-.3,'schutter'),(3.1,-43.9,-.2,'schutter'),(3.6,-43.8,-.3,'schutter'),(2.5,-50.,-.6,'vrouw'),(3.,-50.4,.6,'man'),(5.4,-41.,-1.1,'man'),
                    (5.1,-42.2,-.2,'vrouw'),(5.7,-43.,.8,'man'),(4.9,-38.6,-.8,'vrouw'),(4.6,-39.4,-.9,'man'),(8.5,-29.6,-1.,'man'),(8.5,-27.2,-1.2,'vrouw'),(10.2,-23.4,-1.,'man'),(10.6,-22.7,.3,'vrouw'),
                    (11.5,-17.4,-1.,'vrouw'),(11.9,-18.2,.5,'man'),(2.1,-54.2,-.5,'man'),(2.7,-54.6,.5,'vrouw'),(2.2,-58.6,-.2,'schutter'),(2.8,-58.4,-.2,'schutter'),(7.6,-48.6,1.2,'vrouw'),(7.9,-47.2,1.,'man')):
    oud(p,x,d,a,soort,r.uniform(.54,.6))
stoet = Oever([(14.6,-14.6),(13.6,-20.),(12.2,-26.),(10.6,-31.),(8.9,-35.4),(7.6,-39.6)],2)       # a parade between the stalls
for i in range(15):
    s = 1.+1.42*i
    for t in (-.3,.3):
        x, d, a = stoet.at(s+.1*t,t)
        oud(p,x,d,a+pi/2+r.uniform(-.1,.1),('vrouw' if i < 5 else 'schutter' if i < 10 else 'man' if i < 12 else 'trom' if i < 14 else 'vaandrig'),r.uniform(.54,.6))
masten = [vlaggenmast(p,*stad_.at(RECHTS(d),.62)[:2],4.1 if i%2 else 3.7) for i,d in enumerate((-8.6,-14.2,-22.6,-28.8,-34.6,-40.2,-46.,-53.,-60.))]
for (x,d,z),(X,D,Z) in zip(masten,masten[1:]):                             # strings of bulbs from pole to pole, and to the houses
    slinger(p,(x,d,z-.7),(X,D,Z-.7),.45,12)
for x,d,z in masten[1:]:                                                   # and across to the nearest row of houses
    X, D = min(((x0,d0+.4) for x0,d0,kant,*_ in RIJEN if kant > 0),key=lambda q: abs(q[1]-d))
    slinger(p,(x,d,z-.7),(X,D,grond(D)+2.2),.6,15)
for x,d,a in ((8.,-46.,.2),(7.6,-41.6,.1),(8.,-44.,.3)):              # long tables with benches
    q = Vak(p,x,d,grond(d)+.02,a)
    q.block(0,0,.27,1.5,.32,.035,'Vlonder')
    for u in (-.6,.6):
        q.block(u,0,.13,.05,.26,.26,'Eik')
    for v in (-.3,.3):
        q.block(0,v,.14,1.5,.13,.03,'Eik')
        for i in range(5):
            if r.random() < .8:
                u = (i-2)*.29
                q.vertical(u,v,.15,.37,.06,r.choice(zomer+STOFFEN),.076,n=6)
                q.vertical(u,v,.37,.47,.042,'d9a27c',.046,n=6)
                q.vertical(u,v,.45,.51,.055,r.choice(haar),.034,n=6)
    for i in range(5):
        lathe(q,(i-2)*.3,.04*(-1)**i,[(.29,.05),(.32,.06)],('Wit','Hutspot')[i%2],8)
p.draw('Drie oktober • volk',0,0,0)
for i,(x,d) in enumerate(KETELS[:2]):
    bd.plume('Hutspot',x,d,grond(d)+.72,1.5,mouth=.12,lean=-.55,wide=.13,haze=.04,seed=4+i,paint=False)


group('20  •  Groen')
crowns = Batch([foliage('Blad '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','c9a640','b9862f','d8b850')])
twigs, wood = city_parts(), Random(5038)
bloei = Batch([foliage('Bloem '+h,h) for h in ('d8506a','f0b83c','f4ead2','9a62a8','e07f3f','4f7f3f','6f9f4c')])
iep, linde, wilg, eik, goud, berk = (0,1,2,3), (1,2,3,4), (5,6,7,8), (0,9,10,3), (3,4,11,13), (10,4,11,8)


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


def boom(x, d, h, spread=1., tint=linde, takken=20, n=11, leaf=.8, z=None):
    z = grond(d) if z is None else z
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


for i,d0 in enumerate((-60.,-53.4,-46.6,-37.,-26.4,-14.6)):              # elms along the left quay
    boom(*buiten.at(buiten.bij(d=d0),1.6)[:2],wood.uniform(2.7,3.2),.95,(iep,iep,goud)[i%3],30,13)
bos()
for x,d,h,t in ((-9.9,.6,2.,linde),(-8.6,-2.4,1.5,goud),(-3.9,4.6,1.9,iep),(-7.4,6.6,2.3,linde),(-13.6,3.4,2.,eik),(-15.9,6.4,2.3,iep),(-18.6,9.,2.4,linde),(-22.4,11.8,2.4,goud),(-27.,15.,2.5,eik),
                (-19.8,-1.6,2.6,iep),(-23.6,1.6,2.6,linde),(-17.2,-5.,2.4,iep),(-14.6,-8.2,2.3,goud),(-21.2,-5.2,2.6,eik),(-25.6,-2.4,2.7,iep),(-18.6,-10.4,2.6,linde),(-23.6,-9.4,2.8,iep)):
    boom(x,d,h,1.,t,24,12)
treurwilg(-10.9,-2.6,2.2,-.2)
treurwilg(-17.3,3.6,2.1,.2)
bos()
for s,h,t in ((stad_.bij(d=7.6,vanaf=MOND),1.8,iep),(stad_.bij(d=11.4,vanaf=MOND),1.7,linde),(stad_.bij(d=15.6,vanaf=MOND),1.6,iep),(stad_.bij(d=19.6,vanaf=MOND),1.5,goud),
              (GRACHT(19.4),1.5,iep),(GRACHT(15.4),1.6,linde),(GRACHT(11.2),1.7,goud),(GRACHT(7.2),1.8,iep)):          # along the canal
    boom(*stad_.at(s,.7)[:2],h,.85,t,18,10)
for x0,h in ((8.2,1.7),(12.2,1.7),(16.6,1.8),(20.4,1.9),(24.4,2.)):       # and in front of the houses on the far quay
    x, d, a = kade_r.at(kade_r.bij(x=x0),-1.5)
    boom(x,d,h,.85,(iep,linde,goud)[round(x0)%3],20,11)
bos()
BH, mond = 2.9, grond(46.)-.03            # oaks on the slope of the castle and inside its wall
for i in range(11):
    a = -pi/2+.62+.5*i
    k = 2.95+.25*(i%2)
    boom(.2+k*cos(a),46.+k*sin(a),wood.uniform(1.4,1.7),1.05,(eik,iep,goud)[i%3],14,8,z=mond+BH*(3.7-k)/1.42)
for x,d in ((-.7,45.6),(.6,46.6),(1.1,45.2),(-.2,47.2)):
    boom(x,d,2.1,1.1,eik,16,9,z=mond+BH)
bos()
for x,d,h,t in ((7.6,-26.8,2.3,linde),(5.6,-34.2,2.4,iep),(7.4,-49.6,2.5,goud),(9.9,-19.4,2.2,linde),(14.6,-10.4,2.4,iep),(8.4,-58.6,2.6,linde),(2.9,-61.,2.5,iep),(15.4,-6.,2.2,linde),(17.6,-3.4,2.1,goud),
                (13.6,-28.4,2.5,iep),(11.6,-40.,2.5,linde),(10.6,-47.6,2.5,iep),(15.8,-17.2,2.4,goud)):      # on the quay of the fair
    boom(x,d,h,.95,t,26,12)
bos()
r = Random(77)
for x0,d0,kant,n,*_ in RIJEN:                                              # in the gardens, and a street tree in front
    for i in range(3 if kant > 0 else 3):
        boom(x0+kant*(1.6+2.7*i+r.uniform(-.4,.4)),d0+6.2+r.uniform(-.8,.8),r.uniform(2.1,2.8),1.05,r.choice((iep,linde,goud,eik,linde)),20,11)
    boom(x0+kant*(3.4+r.uniform(-.5,2.)),d0-1.6,r.uniform(1.8,2.2),.9,r.choice((iep,linde)),18,11)
bos()
for x,d,h,t in ((18.4,9.6,1.6,berk),(23.4,10.6,1.8,linde),(17.4,17.4,1.8,eik),(24.6,14.6,1.9,iep),(20.6,16.6,1.7,goud),(22.6,17.6,1.7,linde),(13.2,17.6,1.6,linde)):     # the garden of the university
    boom(x,d,h,1.05,t,18,10)
bos()
for x,d,a,b,n in ((18.4,11.2,.7,.4,60),(20.6,10.9,.9,.4,70),(22.8,11.4,.7,.4,60),(-7.8,-3.4,.5,.24,40),(-4.9,-3.7,.5,.2,40)):
    perk(x,d,a,b,n,(0,1,2,4))
bloei.flush('Terrace flowers')['breeze'] = .3


s0, s1 = stad_.bij(d=12.), stad_.bij(x=-3.6)                               # lawns on the bastion of the mill and outside the moat
gazon = [stad_.at(s,1.5)[:2] for s in stappen(s0,s1,.8)]
VLAKKEN.append(('Gras',gazon+[(-4.5,.8),(-4.7,6.),(-6.4,9.6),(-10.,11.6),(-16.,14.)]))
VLAKKEN.append(('Kinderkopjes',[(-14.,3.4),(-12.6,5.2),(-9.6,5.2),(-8.2,3.4),(-5.6,2.7),(-2.,3.2),(-2.,1.3),(-5.2,1.2),(-8.6,1.6),(-10.6,3.2),(-12.8,1.9)]))        # the path from the gate to the bridge
VLAKKEN.append(('Kinderkopjes',rondom([(MX+2.9*cos(a),MD+2.9*sin(a)) for a in (2*pi*i/12 for i in range(12))],1)))
s0, s1 = buiten.bij(d=-11.), buiten.bij(d=12.)
VLAKKEN.append(('Gras',[buiten.at(s,1.5)[:2] for s in stappen(s0,s1,.8)]+[buiten.at(s,11.)[:2] for s in stappen(s1,s0,1.5)]))
VLAKKEN.append(('Klinkers',[poortweg.point(u,v)[:2] for u,v in ((-.85,v1-.2),(-.85,v1-14.),(.85,v1-14.),(.85,v1-.2))]))


group('21  •  Mensen')
r, wandel = Random(1575), []
for n,oever,s0,s1,o0,o1 in ((34,buiten,4.,buiten.bij(d=-15.),.4,3.2),(26,stad_,BRUG_R+1.6,HOEK-2.,.4,1.4),(16,stad_,HOEK+2.,RECHTS(-14.),.5,2.6),(44,stad_,RECHTS(-14.),RECHTS(-34.),.9,6.),
                            (74,stad_,RECHTS(-34.),RECHTS(-62.),1.,9.),(9,stad_,BRUG_L+3.6,KOP-3.,.4,1.8),(9,stad_,KOP+3.,BRUG_R-3.6,.4,1.8),(9,stad_,stad_.bij(x=-9.),stad_.bij(x=-3.4),.4,1.)):
    for _ in range(n):
        x, d, _a = oever.at(r.uniform(s0,s1),r.uniform(o0,o1))
        if hypot(x-X0,d-D0) > 2.4 and all(hypot(x-a,d-b) > .8 for a,b in KETELS):
            wandel.append((x,d,grond(d)+.03,r.choice((1,2,2,3))))
strollers('Leidenaars',9,wandel,zomer,.5)
p = city_parts()
for u,v,k in ((-2.9,.3,1),(-1.5,-.34,-1),(.4,.3,1),(2.1,-.3,-1)):         # on the bridge
    x, d, z = brug.point(u,v,brugdek(u)+.02)
    fiets(p,x,d,brug.hoek+(0. if k > 0 else pi),z,rijder=r.choice(zomer))
for u,v,m in ((-.6,-.62,'c8322c'),(-.3,-.66,'f4f1ea'),(.95,-.64,'3f6a8f'),(1.2,-.62,'e2ad55'),(3.1,-.6,'5e7f63'),(-3.3,-.6,'8d5f86')):      # and along its rail
    mens(Vak(p,*brug.at,brug.hoek),u,v,brugdek(u),m,.48)
for oever,s,o,k in ((buiten,buiten.bij(d=-52.),2.2,1),(buiten,buiten.bij(d=-39.),2.4,-1),(buiten,buiten.bij(d=-26.),2.2,1),(stad_,stad_.bij(d=9.,vanaf=MOND),1.5,1),(stad_,GRACHT(13.),1.5,-1),(stad_,BRUG_R+4.6,1.6,1)):
    x, d, a = oever.at(s,o)
    fiets(p,x,d,a+(0. if k > 0 else pi),grond(d)+.035,rijder=r.choice(zomer))
for oever,s,n in ((buiten,buiten.bij(d=-45.),14),(stad_,BRUG_R+2.2,8),(stad_,GRACHT(17.4),8)):     # parked bicycles
    for i in range(n):
        if r.random() < .88:
            x, d, a = oever.at(s+.18*i,.66)
            fiets(p,x,d,a+pi/2+r.uniform(-.1,.1),grond(d)+.035)
p.draw('Fietsen',0,0,0)
def stadsvlag(label, x, d, z, w, m, rot):
    """The flag of the city, with two crossed keys on a white disc. The cloth hangs like the one of the kit, the disc lies on both sides of it."""
    b, R = city_parts(), .235
    def doek(u, v, op=0.):
        golf = sin(u*8.3+.692*v)+.26*sin(u*15.1-v*1.324)
        return w*(.942+.024*golf)*u, .138*w*u*golf+op, -w*(v*2/3+u*(.104+.082*golf))
    def lap(punt, n, k, tint, kant=-1):                                    # a smooth patch of n by k cells that looks to one side of the cloth
        pts = [punt(i/n,j/k) for i in range(n+1) for j in range(k+1)]
        vlak = [(t,t+1,t+k+2,t+k+1) for i in range(n) for j in range(k) for t in (i*(k+1)+j,)]
        (x0,_,z0),(x1,_,z1),(x2,_,z2) = (pts[t] for t in vlak[0][:3])
        b.add(pts,[q[::1 if ((z1-z0)*(x2-x1)-(x1-x0)*(z2-z1))*kant > 0 else -1] for q in vlak],tint)
    for j,tint in enumerate(m):
        lap(lambda u,v: doek(u,(j+v)/3),18,3,tint)
    for kant in (-1,1):
        def op(a, c, laag):                                                 # in radii of the disc from its middle, to the right and downwards
            return doek(.5+R*a,.5+1.5*R*c,kant*(.008+.004*laag))
        lap(lambda i,j: op((.02+.98*j)*cos(2*pi*i),(.02+.98*j)*sin(2*pi*i),1),20,4,m[1],kant)
        for s in (-1,1):                                                    # the bits point upwards and outwards
            def baard(t, q):
                return op(.707*s*(t+q),.707*(q-t),2.5+.5*s)
            for t0,t1,q0,q1,n in ((-.42,.8,-.08,.08,7),(.4,.54,.08,.36,1),(.65,.79,.08,.36,1)):
                lap(lambda i,j: baard(t0+(t1-t0)*i,q0+(q1-q0)*j),n,1,m[0],kant)
            lap(lambda i,j: baard(-.6+(.1+.14*j)*cos(2*pi*i),(.1+.14*j)*sin(2*pi*i)),12,1,m[0],kant)
    ob = b.draw(label,x,d,z,rot)
    ob['breeze'] = 1.
    return ob


for i,(x,d,z,w,m) in enumerate(vlaggen):
    (stadsvlag if m is ROODWIT else tricolour)('Vlag %d'%(i+1),x,d,z,w,m,WIND+.14*(i%3-1))


group('22  •  Licht')
p = city_parts()
for d0 in (-60.,-51.,-42.6,-34.,-25.8,-17.):
    lantaarn(p,*buiten.at(buiten.bij(d=d0),.6)[:2],1.25,2.)
for s in (stad_.bij(d=8.8,vanaf=MOND),stad_.bij(d=14.,vanaf=MOND),stad_.bij(d=19.,vanaf=MOND),GRACHT(18.),GRACHT(12.6),GRACHT(8.)):
    lantaarn(p,*stad_.at(s,.45)[:2],1.,1.1)
for x0 in (7.4,10.2,13.6,18.6,23.):
    x, d, a = kade_r.at(kade_r.bij(x=x0),-.9)
    lantaarn(p,x,d,1.05,1.3)
for x,d,k in ((-8.4,-2.2,1.),(-4.6,-3.2,1.),(-12.6,4.,1.),(11.8,-24.6,1.1),(15.4,-12.6,1.1),(12.2,-34.6,1.1),(11.6,-45.6,1.1),(11.,-53.6,1.1),(18.6,12.,.8)):
    lantaarn(p,x,d,1.2,k)
p.draw('Lantaarns',0,0,0)
for (x,d,z),k in lichten:
    # The lantern glass shows in the water, not the light source inside it.
    lamp('Leiden • licht',xyz(x,d,z),40.*k,.1,'ffc47c').visible_glossy = False
for x,d,*_ in KRAMEN:
    lamp('Leiden • kraam',xyz(x,d-.1,grond(d)+.8),26.,.14,'ffc078').visible_glossy = False
for x,d in KETELS:
    lamp('Leiden • vuur',xyz(x,d-.3,grond(d)+.3),24.,.1,'ff8a3c').visible_glossy = False
for a in (.4,2.5,4.6):
    lamp('Leiden • draaimolen',xyz(X0+1.1*cos(a),D0+1.1*sin(a),grond(D0)+1.3),34.,.2,'ffd08a').visible_glossy = False
for (x,d,z),(X,D,Z),k in (((-1.4,-7.4,1.6),(MX,MD,5.4),330.),((-9.6,-6.4,.8),(MX-.4,MD,4.),200.),((1.6,-3.6,.4),(1.6,2.2,2.4),150.),((-3.4,-3.2,.8),(-1.2,2.2,2.6),70.),((-13.4,.2,1.),(PX,PD,2.4),130.),
                          ((3.6,20.8,-1.2),(2.8,28.6,.4),170.),((3.4,-34.4,.5),(2.4,-26.,3.4),260.)):
    lamp('Schijnwerper',xyz(x,d,z),k,.5,'ffe2ba',xyz(X,D,Z)).visible_glossy = False


# The ground and the water come last: the quays and the wakes are known now.
bodem()
erf.draw('Gravel',0,0,0)
zerk.draw('Quay coping',0,0,0)
wand.draw('Kaaimuren',0,0,0)
water_leggen()
