"""Nijmegen. The Waal Bridge of 1936 and the old town on its hill, seen from above the river island on the north bank.

The axis of the bridge runs at about 165 degrees, so from the north the arch would be seen end-on. The camera stands to the
north-west and looks south-east, at 130 degrees. From there the arch crosses the picture at a slant and lands at the foot of
the Valkhof hill, and the town follows to its right: Belvedere, Barbarossa apse and chapel, then St Stephen's. The panorama
is pressed together and the arch is steeper than life, but nothing changes sides. The footbridge over the side channel
stands further west in reality. The bearings are from memory. Drawn without photographs: the details of towers, houses and
ships are assumptions.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 10.5, 200., 1.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from civic import arch, archivolt, lathe, polygon, rings, saloon, strollers, tricolour
from dutch_gables import gabled_roof
from hillside import TreeSpan, color, foliage, key, moments

lot, lens = Random(1936), bd.Lens()
WAAL, KADE, DEK, KRUIN, PLATEAU = -1.2, -.5, .85, 5.9, 1.6      # water, Waalkade, roadway, crown of the arch and Valkhof
NOORD, KOERS, SPAN, HART = (-8.1,-8.5), radians(57.), 19.6, .85  # northern pier, course and length of the arch, half its width
E, R = (cos(KOERS),sin(KOERS)), (sin(KOERS),-cos(KOERS))        # over the bridge into town, and down the river along the quay
KOP = NOORD[0]+SPAN*E[0]+1.85*R[0], NOORD[1]+SPAN*E[1]+1.85*R[1]
GEVEL, ZON = KOERS-pi/2, 4.4                                   # fronts that look at the river, and the place of the low sun

for name,tone,shade in (
        ('Staal crème','dccfa9','b9a981'), ('Staal groen','6e7663','4e5548'), ('Basalt','6d6a68','4b4947'), ('Graniet','b0a899','877f72'),
        ('Beton wit','fbf8ef','e6e1d4'), ('Beton','c6c0b2','9f988a'), ('Asfalt','6f6e6d','595857'), ('Fietspad','a4584a','86463b'),
        ('Stoep','c4bbac','9d9485'), ('Klinkers','a4765f','7c5747'), ('Schelpen','eee2c2','cdbd98'), ('Wit','f3efe4','d9d3c5'),
        ('Crème','eadfc6','cdbf9f'), ('Tufsteen','cbbd9b','9c8d6f'), ('Tuf donker','8d7f66','675a47'), ('Hout','9a7a55','6d5237'), ('Hardsteen','b3b0a6','8a877d'),
        ('Vlonder','a98a63','7c6244'), ('Kolen','35353a','222226'), ('Erts','9a5a41','6f3d2c'), ('Bouwzand','dcc596','b59c6c')):
    surface(name,tone,.8,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade in (('Baksteen','a9573f','7b3a2a'), ('Baksteen donker','83463a','5a2f27'), ('Baksteen licht','bd8462','935d42'), ('Kaaimuur','7d746c','544d48'),
                        ('Baksteen bruin','94694f','684735'), ('Baksteen geel','cdae82','a58658'), ('Stadsmuur','9a5d48','6f3f31')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade in (('Leien','5d6977','3e4a57'), ('Lood','7b868c','596469')):
    city_bond(surface(name,tone,.6,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
for name,tone,shade in (('Pannen','bd5b3b','8a3f2b'), ('Pannen donker','8f4a38','643226'), ('Pannen zwart','55565d','383a41'), ('Pannen oud','a9664a','774435')):
    city_pantiles(name,tone,shade,rib=.13,course=.1)
for name,tone,rough,metal in (
        ('Gietijzer','2c3536',.45,.35), ('Rubber','26282b',.8,0.), ('Zink','9aa3a8',.45,.2), ('Goud','f0bd55',.3,.7), ('Donker','2f2c2b',.9,0.),
        ('Galmgat','3d4048',.8,0.), ('Schip zwart','2b2e33',.45,.05), ('Schip rood','8f2f28',.45,.05), ('Schip blauw','2b4b70',.45,.05),
        ('Schip groen','2f5a45',.45,.05), ('Schip grijs','6f7b84',.45,.05), ('Schip wit','f4f3ee',.4,.03), ('Rood','c8392c',.5,0.), ('Baken groen','2f8a55',.5,0.),
        ('Antraciet','3c4249',.5,.1), ('Zeil','fbf3e0',.7,0.), ('Haag','4f6f3a',.9,0.)):
    surface(name,tone,rough,metal)
surface('Patina','86b3a2',.5,.2,('5a8a79',(3.1,3.3,1.4),.012))


def gloed(name, tone, glas=None, **kracht):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,tone,.6 if glas is None else .3,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',kracht[m],f)


gloed('Lichtraam','ffb868',day=.12,evening=.8,dusk=1.1,night=1.,dawn=.6)
gloed('Kerkraam','ffb260','59626b',day=.02,evening=.3,dusk=.7,night=.85,dawn=.3)
gloed('Booglamp','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
ruiten = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey','cool','amber')
vlaggen, lichten = [], []


class Vak(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.hoek = turn+(into.hoek if isinstance(into,Vak) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def punt(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.punt(*p) if isinstance(self.into,Vak) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def kade(s, o):
    """The point s metres down the river from the southern pier and o metres behind the edge of the quay."""
    return KOP[0]+s*R[0]+o*E[0], KOP[1]+s*R[1]+o*E[1]


def langs(x, d):
    """The same the other way round."""
    return (x-KOP[0])*R[0]+(d-KOP[1])*R[1], (x-KOP[0])*E[0]+(d-KOP[1])*E[1]


def aan_kade(p):
    """A mesh in which (u, v) are the metres along the quay and behind it."""
    return Vak(p,*KOP,0.,GEVEL)


def balk(q, a, b, breed, hoog, m, vlak=(0,1,0)):
    """A steel member from a to b. breed is measured along the normal of its plane, hoog across it."""
    a, b = Vector(a), Vector(b)
    t = (b-a).normalized()
    e = t.cross(Vector(vlak)).normalized()
    f = e.cross(t)
    ring = [f*(i*breed/2)+e*(j*hoog/2) for i,j in ((1,-1),(1,1),(-1,1),(-1,-1))]
    q.add([tuple(p+r) for p in (a,b) for r in ring],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)


def glad(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Oever:
    """A shore as a smooth line through (x, d) points with the land on its left."""
    def __init__(self, punten, stap=.5):
        weg = np.array(bd._walk(punten,stap))
        self.p, self.t = weg[:,:2], weg[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lengte = float(self.s[-1])

    def at(self, s, o=0.):
        """The point o metres inland after s metres, and the course there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def bij(self, x):
        """How far along the line it reaches x."""
        k = np.argsort(self.p[:,0])
        return float(np.interp(x,self.p[k,0],self.s[k]))

    def af(self, x, d, ook=False):
        """The distance from the line, positive on the land. ook adds how far along it that is."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        uit, mee = [], []
        for deel in np.array_split(q,max(1,len(q)//3000)):
            r = deel[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            weg = r-t[:,:,None]*b
            ver = np.hypot(weg[:,:,0],weg[:,:,1])
            k = ver.argmin(1)
            i = np.arange(len(deel))
            uit.append(ver[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
            mee.append(self.s[k]+t[i,k]*(self.s[k+1]-self.s[k]))
        uit, mee = (np.concatenate(w) for w in (uit,mee))
        uit, mee = (float(uit[0]),float(mee[0])) if np.ndim(x) == 0 else (uit.reshape(np.shape(x)),mee.reshape(np.shape(x)))
        return (uit,mee) if ook else uit


# --- The shores -----------------------------------------------------------------------------------------------------------

group('09  •  Waal en Spiegelwaal')
KRIBBEN, KRIBBEN_ZUID = (25.6,17.2,9.2,1.6,-16.4,-27.), (-8.,-18.,-28.5,-40.)      # where the groynes stand, as x


def met_kribben(lijn, xs, diep, tot=1e9):
    """Between the groynes the river has taken bays out of a shore, up to tot metres along it."""
    ks = [lijn.bij(x) for x in xs]
    return Oever([lijn.at(s,(diep*(1-max(exp(-((s-k)/2.1)**2) for k in ks))-.25)*float(glad((tot-s)/2.)))[:2] for s in np.linspace(0.,lijn.lengte,220)],.4)


waal_n = Oever([(60.,-44.),(36.,-35.5),(22.,-29.6),(12.,-24.2),(4.,-19.),(-3.,-13.6),(-8.8,-9.6),(-12.5,-6.6),(-19.,-2.4),(-30.,2.),(-46.,6.5),(-70.,11.)])
waal_z = Oever([(-70.,28.),(-46.,24.),(-30.,21.3),(-19.,19.4),(-11.,17.2),(-5.,14.6),(-1.6,11.9),*(kade(s,0.) for s in (-3.9,-3.4,-2.,0.,4.,10.,20.,36.,54.,74.))])
strand_n = met_kribben(waal_n,KRIBBEN,1.5)
strand_z = met_kribben(waal_z,KRIBBEN_ZUID,1.1,waal_z.bij(-1.2))
geul_z = Oever([(-70.,-12.),(-46.,-14.5),(-30.,-18.),(-19.,-23.),(-9.,-30.5),(0.,-36.),(10.,-40.5),(22.,-45.),(38.,-50.),(60.,-56.)])
geul_n = Oever([(60.,-68.),(38.,-62.),(22.,-57.5),(10.,-53.),(0.,-48.5),(-9.,-43.),(-19.,-35.5),(-30.,-30.),(-46.,-26.5),(-70.,-24.)])
TERPEN = ((-3.6,-29.4,3.2,1.6,.42),(-1.6,-41.9,2.2,1.35,1.62),(8.,-55.6,3.2,1.9,.42),(6.6,-31.4,3.4,1.7,.3),(-23.,-12.4,3.6,2.4,.5))   # x, d, half sizes, height

polder = bd.plain('Ooijpolder',1466,near=20.,far=150.,level=-.74,top=.433,turn=.5,shrink=.3,cell=(8.,7.5),haze=(.05,.42),paint=64.,fill=False)
stad = bd.City('Nijmegen',98,near=17.,far=100.,top=.411,level=PLATEAU,turn=.62,shrink=.42,cell=(8.2,6.8),storey=.5,pitch=.38,street=.5,haze=(.03,.4),paint=64.,start=8.)


def heuvel(x, d):
    """The ground behind the banks: the plateau of the town on the right, the polder on the left, a wooded slope between them."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    laag, hoog, schaal = (np.vectorize(f)(d) for f in (polder.base,stad.base,lens.scale))
    z = laag+(hoog-laag)*glad((x*schaal+8.5)/9.5)
    return float(z) if z.ndim == 0 else z


stad.ground = heuvel                      # the streets of the kit follow the same slope
WEG = Oever([(4.75,11.3),(5.33,12.2),(5.7,12.9),(5.55,14.4),(4.7,16.4),(3.3,19.6),(2.,25.),(1.,32.)],.3)      # the road from the bridge into town


def weg_z(s):
    return DEK+(PLATEAU-DEK)*glad((s-1.1)/5.5)


def noordland(x, d):
    """The height of the river island and of the near bank, also under water."""
    a, b, c = strand_n.af(x,d), geul_z.af(x,d), geul_n.af(x,d)
    waal = np.interp(a,(-3.,-1.,0.,.8,1.8,3.,4.2,7.),(-2.,-1.5,WAAL,-1.08,-.94,-.78,-.62,-.55))
    geul = np.interp(b,(-3.,-1.,0.,.7,1.6,2.6,4.),(-2.,-1.55,WAAL,-1.05,-.86,-.68,-.55))
    voor = np.interp(c,(-3.,-1.,0.,.7,1.8,3.2,8.,20.),(-2.,-1.55,WAAL,-1.02,-.8,-.6,-.4,-.3))
    z = np.maximum(np.minimum(waal,geul),voor)
    z = z+np.clip((z+.95)*2.5,0.,1.)*(.05*np.sin(.9*x+.5*d)+.035*np.sin(2.1*x-1.3*d))
    for u,v,r,l,h in TERPEN:
        z = z+h*np.exp(-((x-u)/r)**2-((d-v)/l)**2)
    return z


def in_stad(x, d):
    """Where the streets of the kit begin."""
    s, o = langs(x,d)
    return (o > 13.2 if s > .8 else d > 18.6) and x*lens.scale(d) > -7.6


def in_polder(x, d):
    return x*lens.scale(d) < -7.8 and waal_z.af(x,d) > 4.6


def zuidland(x, d):
    """The left bank: beach and wooded slope, the ground below the bridge, the Valkhof behind its walls, the slope of the lower town."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    (s, o), p, hoog = langs(x,d), strand_z.af(x,d), heuvel(x,d)
    oever = np.interp(p,(-3.,-1.,0.,1.,2.2,3.6),(-2.,-1.5,WAAL,-1.05,-.92,-.8))
    oever = oever+(hoog-oever)*glad((p-3.4)/np.interp(s,(-16.,-5.),(2.2,7.6)))
    top = hoog-PLATEAU
    brug = np.interp(o,(2.3,3.8,4.2,5.2,7.),(KADE-.06,.1,.7,1.2,PLATEAU))+top
    hunner = np.interp(o,(1.46,2.7,3.4,3.9),(.42,.55,1.35,PLATEAU))+top
    trap = np.interp(o,(1.46,3.1,3.6),(-.62,.98,PLATEAU))+top
    burcht = np.interp(o,(1.46,2.3,2.95,3.25),(.25,.45,1.5,PLATEAU))+top
    beneden = np.interp(o,(4.8,6.2,8.8,10.2,12.6),(KADE-.06,-.36,.6,1.1,PLATEAU))+top
    beneden = burcht+(beneden-burcht)*glad((s-3.3)/2.3)
    z = np.select([s < -3.72,s < -.4,s < 1.15,s < 1.6,s < 3.3],[oever,brug,hunner,trap,burcht],beneden)
    ver, mee = WEG.af(x,d,True)
    z = np.where((o > 4.)&(s < 3.),weg_z(mee)-.06+(z-weg_z(mee)+.06)*glad((np.abs(ver)-1.25)/1.1),z)
    return float(z) if z.ndim == 0 else z


def rooster(xs, ds):
    return np.meshgrid(xs,ds,indexing='ij')


def terrein(name, X, D, hoogte, houd, m):
    """A height field on a grid, without the cells that houd leaves out. Returns the object and its points."""
    Z = hoogte(X,D)
    ok = houd(X,D,Z)
    cel = ok[:-1,:-1]|ok[1:,:-1]|ok[1:,1:]|ok[:-1,1:]
    i, j = np.nonzero(cel)
    n = X.shape[1]
    hoeken = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(hoeken,return_inverse=True)
    x, d, z = X.ravel()[used], D.ravel()[used], Z.ravel()[used]
    ob = mesh(name,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],back.reshape(-1,4).tolist(),m,True)
    return ob, x, d, z


def kenmerk(ob, **waarden):
    for label,w in waarden.items():
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.asarray(w,np.float32))


def uiterwaard(name, haze=None):
    """Meadow, sand and paving in one material. The attributes say how much sand or stone lies on a point and how wet it is."""
    g = bd._Graph(surface(name,'8ea556',.88))
    kaal, nat, droog, steen = (g.node('Attribute',attribute_name=k).outputs['Fac'] for k in ('Zand','Nat','Droog','Steen'))
    deel = lambda ruis, laag, hoog, a=0., b=1.: g.node('MapRange',ruis,laag,hoog,a,b).outputs[0]
    groen = g.blend(deel(g.noise(1.15,4.),.34,.68),color('6d8f42'),color('93ad58'))
    groen = g.blend(g.math('MULTIPLY',deel(g.noise(.5,3.),.5,.72,0.,.55),droog),groen,color('b9b468'))
    groen = g.blend(deel(g.noise(8.5,3.),.5,.75,0.,.3),groen,color('4f6e35'))
    zand = g.blend(deel(g.noise(2.6,4.),.35,.68),color('e2ca8c'),color('f6e5ae'))
    zand = g.blend(nat,zand,color('ab9468'))
    groen = g.blend(steen,groen,g.blend(deel(g.noise(3.4,4.),.35,.65),color('8f7565'),color('a99283')))
    rand = deel(g.math('MULTIPLY_ADD',g.noise(3.2,5.),.7,g.math('SUBTRACT',kaal,.35)),.42,.58)
    g.set(g.bs.inputs['Base Color'],g.blend(rand,groen,zand))
    bobbel = g.node('Bump')
    bobbel.inputs['Strength'].default_value, bobbel.inputs['Distance'].default_value = .2,.02
    g.nt.links.new(g.noise(11.,3.),bobbel.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bobbel.outputs[0])
    if haze:
        bd._fade(material(name),haze,.1)
    return name


uiterwaard('Uiterwaard')
uiterwaard('Uiterwaard zuid',(8.,0.,34.,.08))
STRAND = 1.3, 6.4                          # the middle and half the length of the beach on the side channel
ob, x, d, z = terrein('Northern shore',*rooster(np.arange(-46.,46.1,.42),np.arange(-84.3,14.,.42)),noordland,lambda x,d,z: z > WAAL-.4,'Uiterwaard')
eiland = geul_n.af(x,d) < -2.
af, mee = waal_n.af(x,d,True)
baai = 1-np.max([np.exp(-((mee-waal_n.bij(k))/2.4)**2) for k in KRIBBEN],0)      # wide beaches between the groynes
kenmerk(ob,Zand=np.where(eiland,np.maximum(1-glad((af-2.5-2.1*baai)/1.3),1-glad((geul_z.af(x,d)-1.1-2.1*np.exp(-((x-STRAND[0])/STRAND[1])**2))/.9)),1-glad((geul_n.af(x,d)-.5)/.7))
        *(np.exp(-((x+1.6)/2.)**2-((d+41.9)/1.25)**2) < .75),
        Nat=1-glad((z-WAAL-.02)/.09),Droog=np.where(eiland,1.,.5),Steen=np.zeros(len(x)))
ob, x, d, z = terrein('Bank',*rooster(np.arange(-46.,9.1,.42),np.arange(6.,27.,.42)),
                      lambda x,d: zuidland(x,d)-np.where(np.vectorize(in_stad)(x,d)|np.vectorize(in_polder)(x,d),.1,0.),
                      lambda x,d,z: (z > WAAL-.4)&(langs(x,d)[0] < -3.72)&((d < 19.4)|(strand_z.af(x,d) < 6.2)),'Uiterwaard zuid')
kenmerk(ob,Zand=1-glad((waal_z.af(x,d)-2.1)/1.2),Nat=1-glad((z-WAAL-.02)/.09),Droog=np.full(len(x),.6),Steen=np.zeros(len(x)))
ss = np.array([-4.1,-3.72,*np.arange(-3.4,-.5,.3),-.42,-.38,*np.arange(-.15,1.1,.25),1.14,1.16,1.38,1.59,1.61,*np.arange(1.85,3.2,.25),3.28,3.32,*np.arange(3.6,8.,.4),*np.arange(8.4,34.,.8)])
os = np.array([1.46,*np.arange(1.7,4.2,.2),*np.arange(4.4,14.9,.35)])
S, O = rooster(ss,os)
ob, x, d, z = terrein('Castle hill',*kade(S,O),lambda x,d: zuidland(x,d)-np.where(np.vectorize(in_stad)(x,d),.08,0.),
                      lambda x,d,z: (O > np.where(S < -.4,2.2,np.where(S < 3.3,1.4,2.2)))&(S < 34.),'Uiterwaard zuid')
s, o = langs(x,d)
kenmerk(ob,Zand=np.zeros(len(x)),Nat=np.zeros(len(x)),Droog=np.full(len(x),.3),Steen=np.maximum(glad((s-4.6)/1.2),((s < -.4)&(o < 3.4))*1.))


def golf(x, d):
    h = np.sin(.7*x+.9*d)+.6*np.sin(.35*x-1.1*d)
    return .012*np.cos(1.3*x-1.1*d+h)+.007*np.sin(2.9*x+2.3*d+.8*h)+.004*np.sin(2.3*x-6.2*d)


VAART = []                                # moving ships: bow, course, length, half width and strength of the wake


def schuim(x, d):
    """Foam along the bow waves and behind the stern of the ships under way."""
    f = np.zeros(x.shape)
    for X,D,a,L,b,kracht in VAART:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        na = np.maximum(e-L,0.)
        boeg = np.exp(-((t-b-.17*np.maximum(e,0.))/(.12+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(2.+.4*L))*(e > 0)
        hek = .85*np.exp(-(t/(.7*b+.05*na))**2)*np.exp(-na/(2.+.45*L))*(e > .97*L)
        f = np.maximum(f,kracht*np.maximum(boeg,hek))
    return f


def water_leggen():
    X, D = rooster(np.arange(-46.,46.1,.3),np.arange(-84.,29.,.3))
    zuid = strand_z.af(X,D)
    diep = np.maximum(np.maximum(np.minimum(strand_n.af(X,D),geul_z.af(X,D)),geul_n.af(X,D)),zuid)
    ob, x, d, z = terrein('Waal',X,D,lambda x,d: WAAL+golf(x,d),lambda x,d,z: diep < .5,'Fjord')
    noord = np.maximum(np.minimum(strand_n.af(x,d),geul_z.af(x,d)),geul_n.af(x,d))
    ondiep = np.maximum(noord,np.where(langs(x,d)[0] > -4.,-9.,strand_z.af(x,d)))
    for u,v,r,l,h in TERPEN[1:2]:         # the shallows round the islet
        ondiep = np.maximum(ondiep,(.82-np.sqrt(((x-u)/r)**2+((d-v)/l)**2))*1.7)
    u = x*np.vectorize(lens.scale)(d)
    licht = lambda plek: np.exp(-((u-plek)/(.8+.035*np.maximum(0.,-d)))**2)*np.clip((d+66.)/40.,0.,1.)
    kenmerk(ob,Ondiep=np.clip(.72*np.exp(ondiep/.75),0.,.78),Schuim=schuim(x,d),Avond=licht(ZON),Ochtend=licht(-ZON))


g = bd._Graph(material('Fjord'))
g.nt.nodes['Bump'].inputs['Distance'].default_value = .026
g.bs.inputs['Roughness'].default_value = .085
helling = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
helling.elements[0].color, helling.elements[1].color = color('2b4d57'), color('6c949b')
merk = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
korrel = lambda maat, laag, hoog: g.node('MapRange',g.noise(1.,2.6,maat),laag,hoog).outputs[0]
g.set(g.bs.inputs['Base Color'],g.blend(merk('Ondiep'),g.bs.inputs['Base Color'].links[0].from_socket,color('b9ab7c')))
pad = g.math('ADD',g.math('MULTIPLY',merk('Avond'),g.daily(dict(day=0.,evening=.7,dusk=.08,night=0.,dawn=0.))),
             g.math('MULTIPLY',merk('Ochtend'),g.daily(dict(day=0.,evening=0.,dusk=0.,night=0.,dawn=.5))))
g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',pad,korrel((1.4,4.,1.),.52,.7)))
g.bs.inputs['Emission Color'].default_value = color('ffc98a')
wit = g.node('BsdfDiffuse',color('eef6f5'))
g.nt.links.new(g.node('MixShader',g.math('MULTIPLY',merk('Schuim'),korrel((4.2,4.2,1.),.24,.62)),g.bs.outputs[0],wit.outputs[0]).outputs[0],
               g.nt.nodes['Material Output'].inputs['Surface'])
bd._fade(material('Fjord'),(6.,0.,34.,.14),.15)


# --- The Waal Bridge ------------------------------------------------------------------------------------------------------

group('10  •  Waalbrug')
VELDEN = 20
LANDHOOFD_N, LANDHOOFD_Z = -14.4, SPAN+4.


def onder(t):
    """The lower chord of the arch. It springs from the piers, well below the roadway."""
    return -.42+(KRUIN-.76+.42)*(1-(2*t-1)**2)


def boven(t):
    return DEK+.34+(KRUIN-DEK-.34)*(1-abs(2*t-1)**2.12)


def boog(q):
    """Two trussed ribs with two hinges each, their wind bracing, the hangers and a string of lamps along the top."""
    m = 'Staal crème'
    us = [SPAN*i/VELDEN for i in range(VELDEN+1)]
    lo, hi = ([f(i/VELDEN) for i in range(VELDEN+1)] for f in (onder,boven))
    for v in (-HART,HART):
        for i in range(VELDEN):
            a, b = us[i], us[i+1]
            balk(q,(a,v,lo[i]),(b,v,lo[i+1]),.17,.17,m)
            balk(q,(a,v,hi[i]),(b,v,hi[i+1]),.17,.15,m)
            links = i < VELDEN//2
            balk(q,(a,v,hi[i] if links else lo[i]),(b,v,lo[i+1] if links else hi[i+1]),.085,.085,m)
        for i in range(VELDEN+1):
            balk(q,(us[i],v,lo[i]),(us[i],v,hi[i]),.09,.13 if i in (0,VELDEN) else .085,m)
            if lo[i] > DEK+.12:
                balk(q,(us[i],v,DEK-.1),(us[i],v,lo[i]),.04,.05,m)
        for i in range(2*VELDEN+1):
            lathe(q,SPAN*i/VELDEN/2,v,[(boven(i/VELDEN/2)+.07,.02),(boven(i/VELDEN/2)+.13,.034),(boven(i/VELDEN/2)+.18,.01)],'Booglamp',5)
    for i in range(VELDEN+1):
        for rij_,dik in ((hi,.1),(lo,.09)):
            if rij_[i] > DEK+.95:
                balk(q,(us[i],-HART,rij_[i]),(us[i],HART,rij_[i]),.08,dik,m,(1,0,0))
                if rij_[min(i+1,VELDEN)] > DEK+.95:
                    for s in (-1,1):
                        balk(q,(us[i],-s*HART,rij_[i]),(us[i+1],s*HART,rij_[i+1]),.045,.045,m,(0,0,1))


def rijweg(q, u0, u1):
    """Roadway between the ribs, cycle paths and footways outside them, and the railings."""
    mid, lang = (u0+u1)/2, u1-u0
    q.block(mid,0,DEK-.06,lang,1.48,.12,'Asfalt')
    n = round(lang/.62)
    for i in range(n):
        q.block(u0+(i+.5)*lang/n,0,DEK+.004,.3,.03,.012,'Wit')
    for s in (-1,1):
        q.block(mid,s*.75,DEK+.02,lang,.05,.1,'Beton')
        q.block(mid,s*1.13,DEK-.03,lang,.38,.1,'Fietspad' if s > 0 else 'Stoep')
        q.block(mid,s*1.352,DEK-.09,lang,.06,.24,'Staal groen')
        for t in (.12,.27):
            balk(q,(u0,s*1.34,DEK+t),(u1,s*1.34,DEK+t),.022,.022,'Staal crème')
        n = round(lang/.3)
        for i in range(n+1):
            q.block(u0+lang*i/n,s*1.34,DEK+.14,.022,.022,.28,'Staal crème')
    n = round(lang/1.04)
    for i in range(n+1):
        q.block(u0+lang*i/n,0,DEK-.18,.08,2.56,.13,'Staal groen')


def pijler(q, u, z0, z1, a, b, m='Graniet', spits=.5):
    """A pier with pointed ends, a along the bridge and b across it."""
    def ring(z, k):
        return [(u+e*a/2*k,f*(b/2*k-(spits if g else 0.)),z) if g else (u,f*b/2*k,z) for e,f,g in
                ((-1,-1,1),(0,-1,0),(1,-1,1),(1,1,1),(0,1,0),(-1,1,1))]
    rings(q,[ring(z0,1.08),ring(z1-.1,1.)],m)
    rings(q,[ring(z1-.1,1.07),ring(z1,1.07)],'Hardsteen')


def zijboog(q, a, b, m='Staal groen'):
    """An approach span: two shallow arches below the roadway."""
    n = max(6,round((b-a)/.52))
    z = [-.32+(DEK-.36+.32)*(1-(2*i/n-1)**2) for i in range(n+1)]
    us = [a+(b-a)*i/n for i in range(n+1)]
    for v in (-HART,HART):
        for i in range(n):
            balk(q,(us[i],v,z[i]),(us[i+1],v,z[i+1]),.13,.15,m)
            if i and z[i] < DEK-.4:
                balk(q,(us[i],v,z[i]),(us[i],v,DEK-.16),.06,.06,m)
        balk(q,(a,v,DEK-.2),(b,v,DEK-.2),.11,.16,m)
    for i in range(1,n):
        balk(q,(us[i],-HART,z[i]),(us[i],HART,z[i]),.05,.06,m,(1,0,0))


def witboog(q, a, b):
    """A span of the new white bridge over the side channel: a concrete vault that grows out of its piers."""
    n = 12
    voet = [(a+(b-a)*i/n,-1.+(DEK-.34+1.)*(1-abs(2*i/n-1)**2.6)) for i in range(n+1)]
    polygon(q,[*voet,(b,DEK-.13),(a,DEK-.13)],-1.3,2.6,'Beton wit')
    q.block(a,0,-1.5,.34,2.3,1.2,'Beton wit')


p = city_parts()
q = Vak(p,*NOORD,0.,KOERS)
boog(q)
rijweg(q,-28.,SPAN+5.2)
for u in (0.,SPAN):
    pijler(q,u,-2.1,-.62,1.7,3.7,'Basalt',.7)
    pijler(q,u,-.72,-.42,1.4,3.2,'Graniet',.5)
    for v in (-HART,HART):
        q.block(u,v,-.36,.5,.36,.24,'Hardsteen')
    q.block(u+(-.42 if u == 0. else .42),0,.1,.3,2.3,1.1,'Graniet')
vakken = [0.,-4.8,-9.6,LANDHOOFD_N]
for a,b in zip(vakken[1:],vakken):
    zijboog(q,a+.25,b-(.6 if b == 0. else .25))
for u in vakken[1:3]:
    pijler(q,u,-1.4,-.3,.62,2.9)
zijboog(q,SPAN+.6,LANDHOOFD_Z)
q.block(LANDHOOFD_N-.9,0,-.3,1.8,2.9,1.98,'Graniet')
q.block(LANDHOOFD_N-.9,0,.62,1.9,3.,.12,'Hardsteen')
q.block(LANDHOOFD_Z+.7,0,-.1,1.4,2.9,1.6,'Graniet')
q.block(LANDHOOFD_Z+.6,0,.62,1.3,3.,.12,'Hardsteen')
for a in (-22.,-27.8):
    witboog(q,a,a+5.8)
for i in range(11):
    # Lamps on the railing, alternating between the sides.
    u, s = -13.5+3.4*i, 1 if i%2 else -1
    q.vertical(u,s*1.34,DEK,DEK+1.25,.02,'Zink',.014,n=5)
    q.tube((u,s*1.34,DEK+1.25),(u,s*.98,DEK+1.31),.013,'Zink',n=4)
    q.block(u,s*.92,DEK+1.3,.08,.18,.035,'opal')
    if i in (1,3,5,7,9):
        lichten.append((q.punt(u,s*.9,DEK+1.2),44.))
p.draw('Waalbrug',0,0,0)


# --- Quay and Valkhof -----------------------------------------------------------------------------------------------------

group('11  •  Waalkade en Valkhof')
def lint(p, weg, o0, o1, m, hoogte, z=.02, n=1, rok=0.):
    """A ribbon between two offsets to the left of a line, laid over the ground. weg comes from bd._walk, rok is the depth of its edges."""
    os_ = [o0+(o1-o0)*i/n for i in range(n+1)]
    for (x,d,u,v),(X,D,U,V) in zip(weg,weg[1:]):
        rij_ = [[(q,r,hoogte(q,r)+z) for q,r in ((x-v*a,d+u*a),(X-V*a,D+U*a))] for a in os_]
        for (a,b),(e,f) in zip(rij_,rij_[1:]):
            p.face([a,b,f,e],m)
        if rok:
            for (a,b),k in ((rij_[0],1),(rij_[-1],-1)):
                p.face([(*a[:2],a[2]-rok),(*b[:2],b[2]-rok),b,a][::k],m)


wand, zerk, baan = city_parts(), city_parts(), city_parts()
W, Z, B = (aan_kade(b) for b in (wand,zerk,baan))
ss = [-3.9,-2.6,-1.4,-.4,.75,1.9,3.3,*np.arange(4.6,74.,1.4)]
for a,b in zip(ss,ss[1:]):
    breed = 2.4 if b <= -.4 else 1.75 if b <= 3.3 else 5.2
    W.face([(a,0,-1.85),(b,0,-1.85),(b,0,KADE-.08),(a,0,KADE-.08)],'Kaaimuur')
    Z.face([(a,.24,KADE),(b,.24,KADE),(b,breed,KADE),(a,breed,KADE)],'Stoep')
    B.face([(a,.56,KADE+.014),(b,.56,KADE+.014),(b,1.2,KADE+.014),(a,1.2,KADE+.014)],'Klinkers')
    W.block((a+b)/2,.1,KADE-.03,b-a,.3,.1,'Graniet')
W.face([(-3.9,2.4,-1.4),(-3.9,0,-1.85),(-3.9,0,KADE),(-3.9,2.4,KADE)],'Kaaimuur')
for i in range(28):
    W.vertical(-3.1+1.9*i,.16,KADE,KADE+.13,.05,'Gietijzer',.06,n=7)
wand.draw('Waalkade • muur',0,0,0)
zerk.draw('Quay coping',0,0,0)
baan.draw('Towpath',0,0,0)
p, oprit = city_parts(), bd._walk([(5.33,12.2),(5.7,12.9),(5.55,14.4),(4.7,16.4),(3.6,18.9)],.42)
op_weg = lambda x, d: weg_z(WEG.af(x,d,True)[1])
lint(p,oprit,-.75,.75,'Asfalt',op_weg,.0)
p.draw('Road bed',0,0,0)
p = city_parts()
for a,b,m in ((-1.32,-.77,'Stoep'),(.77,1.32,'Fietspad')):
    lint(p,oprit,a,b,m,op_weg,.02)
p.draw('Gravel',0,0,0)
p = city_parts()
for i in range(1,len(oprit)-2,2):
    lint(p,oprit[i:i+2],-.02,.02,'Wit',op_weg,.012)
p.draw('Middenstreep',0,0,0)


def zijden(q, w, l, grens=-.22):
    """The walls of a body of w x l that show now or from the last tab: frame, length, distance to the axis, number."""
    X = q.punt(0.,0.)[0]/distance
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
    lijn = [(-w/2+w*cos(pi/3*i/n),z+w*sin(pi/3*i/n)) for i in range(n+1)]
    return [(-w/2,0.),(w/2,0.),*lijn,*[(-u,v) for u,v in lijn[-2::-1]]]


def galm(f, u, y, z, w, h, m='Galmgat', rand=None, stijlen=0):
    """A pointed opening with a stone border and mullions."""
    if rand:
        f.face([(u+a,y-.012,z+b) for a,b in spits(w+.1,h+.08)],rand)
    f.face([(u+a,y-.024,z+b) for a,b in spits(w,h)],m)
    for i in range(stijlen):
        c = u+((i+1)/(stijlen+1)-.47)*w     # not exactly on a quarter, the baker needs the glass
        vlak(f,c-.016,c+.016,z,z+h-.62*w,y-.034,rand or 'Hardsteen')


def rond(f, u, y, z, w, h, m='Galmgat', rand='Hardsteen'):
    """A round-headed opening with a border."""
    if rand:
        arch(f,u,y-.012,z-.02,w+.09,h+.06,w/2+.045,rand,8)
    arch(f,u,y-.024,z,w,h,w/2,m,8)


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
    rings(q,[[(u,v,h-.05) for u,v in voet],[(u,v,h) for u,v in voet],[(s*e,t*f,h+rise) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],dak)


def stadsmuur(q, u0, u1, v, z0, z1, dik=.22, nissen=0):
    """A piece of the old town wall with blind arches."""
    q.block((u0+u1)/2,v+dik/2,(z0+z1)/2,u1-u0,dik,z1-z0,'Stadsmuur')
    q.block((u0+u1)/2,v+dik/2,z1+.025,u1-u0+.05,dik+.08,.05,'Hardsteen')
    for i in range(nissen):
        rond(q,u0+(i+.5)*(u1-u0)/nissen,v,z0+.12,.62*(u1-u0)/nissen,.72*(z1-z0),'Tuf donker','Baksteen licht')


def belvedere(p, x, d, z):
    """The wall tower of the 15th century that became a lookout: brick with bands of stone, a terrace and a stair turret.
    Its plan is an assumption: no source that may be used here gives one, so it is round."""
    q = Vak(p,x,d,z,-.32)
    straal = lambda h: np.interp(h,(-1.1,.1,1.,2.5),(.68,.63,.58,.54))
    for h0,h1,m in ((-1.1,.1,'Stadsmuur'),(.1,1.,'Baksteen'),(1.,2.5,'Baksteen')):
        lathe(q,0,0,[(h0,straal(h0)),(h1,straal(h1))],m,24,pi/24)
    for h in (.1,1.,1.75):
        lathe(q,0,0,[(h-.035,straal(h)+.035),(h+.035,straal(h)+.035)],'Hardsteen',24,pi/24)
    lathe(q,0,0,[(2.46,.56),(2.54,.66),(2.62,.67)],'Hardsteen',24,pi/24)
    for k in range(8):
        f = Vak(q,0,0,0,k*pi/4)
        a = f.hoek
        if cos(a) > -.2:
            for h,b,hoog in ((.38,.13,.3),(1.2,.2,.36),(1.95,.2,.36)):
                v = -.992*straal(h+hoog/2)-.004
                f.block(0,v+.045,h-.03,b+.06,.09,hoog+.06,'Hardsteen')
                raam(f,0,v,h,b,hoog,'Hardsteen',2 if h > 1. else 1)
    hek = [(.62*cos(k*pi/8),.62*sin(k*pi/8)) for k in range(17)]
    for a,b in zip(hek,hek[1:]):
        q.vertical(*a,2.62,2.86,.026,'Hardsteen',n=4)
        for h in (2.72,2.85):
            q.tube((*a,h),(*b,h),.014,'Hardsteen',n=4)
    lathe(q,-.46,.3,[(-1.,.21),(3.,.19)],'Baksteen donker',10)
    lathe(q,-.46,.3,[(2.98,.25),(3.02,.25),(3.5,.02)],'Leien',10)
    lathe(q,-.46,.3,[(3.48,.028),(3.55,.036),(3.62,.01)],'Goud',6)
    q.vertical(.05,.05,2.6,4.,.018,'Wit',.012,n=5)
    vlaggen.append((*q.punt(.05,.05,3.97),.62))


def valkhofkapel(p, x, d, z):
    """St Nicholas' chapel: a sixteen-sided ring round a higher octagon, tuff patched with brick, the porch in the west."""
    q = Vak(p,x,d,z,radians(40.))
    lathe(q,0,0,[(-.6,.84),(.02,.84),(.07,.8),(.84,.8)],'Tufsteen',16,pi/16)
    lathe(q,0,0,[(.8,.87),(.85,.87),(1.16,.46)],'Leien',16,pi/16)
    lathe(q,0,0,[(1.1,.46),(1.64,.46)],'Tufsteen',8,pi/8)
    lathe(q,0,0,[(1.6,.53),(1.65,.53),(2.14,.05),(2.2,.035)],'Leien',8,pi/8)
    lathe(q,0,0,[(2.2,.03),(2.27,.055),(2.34,.012)],'Goud',7)
    for k in range(16):
        f = Vak(q,0,0,0,k*pi/8)
        if cos(f.hoek) > -.3 and k:
            for h in (.16,.52):
                rond(f,0,-.785,h,.12,.22,'Kerkraam' if h > .4 or k%2 else 'Donker','Baksteen licht')
            f.block(.156,-.79,.42,.05,.06,.8,'Baksteen licht')
    for k in range(8):
        f = Vak(q,0,0,0,k*pi/4)
        if cos(f.hoek) > -.3:
            rond(f,0,-.426,1.24,.14,.26,'Kerkraam','Baksteen licht')
    q.block(0,-.88,.2,.5,.42,.98,'Tufsteen')
    zadel(q,0,-.9,.5,.46,.69,.26,'Leien','Tufsteen',.04)
    rond(q,0,-1.09,.02,.2,.42,'Donker','Baksteen licht')


def barbarossa(p, x, d, z):
    """The apse that is left of the palace chapel, open to the west behind an arch on two Roman columns."""
    q = Vak(p,x,d,z,radians(40.))
    b, n = .5, 9
    hoeken = [pi*i/n for i in range(n+1)]
    for (r,h0,h1,m),keer in (((b,-.5,.98,'Tufsteen'),1),((b-.1,0.,.72,'Tuf donker'),-1)):
        for a,c in zip(hoeken,hoeken[1:]):
            q.face([(r*cos(a),r*sin(a),h0),(r*cos(c),r*sin(c),h0),(r*cos(c),r*sin(c),h1),(r*cos(a),r*sin(a),h1)][::-keer],m)
    for r,h,keer,m in ((b+.05,.96,1,'Leien'),(b-.1,.72,-1,'Tufsteen')):       # the half dome, outside and inside
        for i in range(4):
            e, f = pi/2*i/4, pi/2*(i+1)/4
            for a,c in zip(hoeken,hoeken[1:]):
                punt = lambda w, t: (r*cos(t)*cos(w),r*cos(t)*sin(w),h+(.34 if keer > 0 else .3)*sin(t))
                q.face([punt(a,e),punt(c,e),punt(c,f),punt(a,f)][::keer],m)
    for a in hoeken[1::2]:
        q.block(b*cos(a)*1.02,b*sin(a)*1.02,.42,.07,.07,1.1,'Baksteen licht')
    for t in (-1,1):
        q.block(t*(b-.01),-.03,.42,.2,.2,1.76,'Tufsteen')
        lathe(q,t*(b-.17),-.1,[(-.02,.06),(.05,.06),(.07,.04),(.6,.036),(.62,.06),(.7,.075)],'Hardsteen',8)
        q.block(t*(b-.1),-.03,.73,.28,.26,.06,'Hardsteen')
    archivolt(q,0,-.15,.76,b-.16,b-.18,.15,.2,'Baksteen licht',10)
    polygon(q,[(-b-.11,.76),(-b+.02,.76),*((-(b-.02)*cos(pi*i/10),.76+(b-.04)*sin(pi*i/10)) for i in range(11)),(b+.11,.76),(b+.11,1.16),(.3,1.38),(-.2,1.42),(-b-.11,1.22)],-.1,.16,'Tufsteen')


p = city_parts()
q = aan_kade(p)
stadsmuur(q,-.4,1.15,1.46,-.8,.5,.22,4)
stadsmuur(q,1.6,3.423,1.46,-.8,.34,.22,0)
# Turn the brickwork into the slope alongside the first café. From upstream
# the gap between the bastion and the corner of the gable is in full view.
q.block(3.333,1.993,-.211,.228,.882,1.28,'Stadsmuur')
q.block(3.333,1.997,.456,.271,.947,.076,'Hardsteen')
q.block(-.4,3.,0.,.24,3.1,2.4,'Graniet')          # the wing wall beside the abutment
q.block(-.4,3.,1.22,.32,3.2,.06,'Hardsteen')
lathe(q,2.5,1.5,[(-.8,.68),(.36,.62)],'Stadsmuur',18)                      # the old bastion with the glass pavilion on top of it
lathe(q,2.5,1.5,[(.36,.66),(.42,.66)],'Hardsteen',18)
for i in range(5):
    a = pi+pi*(i+.5)/5
    f = Vak(q,2.5,1.5,0,a+pi/2)
    rond(f,0,-.665,-.32,.12,.26,'Lichtraam','Baksteen licht')
q.block(2.45,2.02,.7,1.5,.62,.52,'Antraciet')
for i in range(7):
    q.block(2.45+(i-3)*.206,1.72,.71,.17,.04,.4,('Lichtraam','cool','honey')[i%3])
q.block(2.45,2.,1.,1.66,.8,.07,'Antraciet')
q.block(2.45,2.,1.05,1.5,.66,.04,'Haag')
for i in range(15):                                 # the stairs from the quay up to the park
    q.block(1.38,1.34+.115*i,-1.+.055*i,.42,.13,1.+.11*i+.03,'Hardsteen')
for s in (1.14,1.61):
    q.face([(s,1.3,-.8),(s,3.1,-.8),(s,3.1,1.3),(s,1.3,-.28)],'Stadsmuur')
    q.face([(s,1.3,-.28),(s,3.1,1.3),(s,3.1,-.8),(s,1.3,-.8)],'Stadsmuur')
    q.tube((s,1.3,-.1),(s,3.1,1.5),.016,'Gietijzer',n=4)
q.block(2.5,3.02,1.55,1.7,.12,.3,'Stadsmuur')      # the parapet round the park
q.block(2.5,3.02,1.71,1.74,.18,.04,'Hardsteen')
belvedere(p,*kade(.5,2.15),.52)
barbarossa(p,*kade(.95,4.05),PLATEAU-.02)
valkhofkapel(p,*kade(2.42,4.05),PLATEAU)
p.draw('Valkhof',0,0,0)


# --- St Stephen's ---------------------------------------------------------------------------------------------------------

group('12  •  Sint-Stevenskerk')
def stevenstoren(q):
    """Square and heavy below, then the octagon with its onion and lantern as it was rebuilt after the war."""
    b, steen = .6, 'Hardsteen'
    q.block(0,0,1.3,2*b,2*b,3.8,'Baksteen bruin')
    for h in (.62,1.5,2.4,3.14):
        q.block(0,0,h,2*b+.09,2*b+.09,.06,steen)
    for f,span,uit,k in zijden(q,2*b,2*b):
        for u in (-b+.07,b-.07,-.2,.2):
            f.block(u,-uit-.02,1.6,.12 if abs(u) > .3 else .07,.07,3.1,'Baksteen licht')
        for u in (-.36,0.,.36):
            rond(f,u,-uit,.78,.15,.54,'Tuf donker',None)
            rond(f,u,-uit,1.66,.15,.56,'Tuf donker',None)
            rond(f,u,-uit,2.52,.17,.5,'Galmgat',steen)
        if k == 1:
            galm(f,0,-uit-.05,-.02,.3,.58,'Donker',steen)
    q.block(0,0,3.2,2*b+.16,2*b+.16,.09,steen)
    for t in range(4):                             # balustrade and corner pinnacles
        f = Vak(q,0,0,0,t*pi/2)
        for i in range(8):
            f.block(-b+.09+.146*i,-b-.02,3.34,.035,.035,.2,steen)
        f.block(0,-b-.02,3.45,2*b+.08,.06,.04,steen)
        lathe(q,(b-.02)*(1 if t in (0,3) else -1),(b-.02)*(1 if t < 2 else -1),[(3.24,.07),(3.5,.07),(3.72,.01)],steen,4,pi/4)
    lathe(q,0,0,[(3.24,.52),(3.3,.5),(4.06,.47)],'Crème',8,pi/8)
    lathe(q,0,0,[(4.04,.54),(4.1,.56),(4.15,.56)],steen,8,pi/8)
    for k in range(8):
        f = Vak(q,0,0,0,k*pi/4)
        if cos(f.hoek) > -.3:
            rond(f,0,-.448,3.38,.17,.42,'Galmgat','Patina')
            if k%2 == 0:                           # the clock
                schijf = [(.115*cos(pi*i/7),.115*sin(pi*i/7)) for i in range(14)]
                f.face([(u,-.47,3.92+w) for u,w in schijf],'Goud')
                f.face([(.84*u,-.48,3.92+.84*w) for u,w in schijf],'27384e')
                f.block(.0,-.485,3.95,.012,.006,.07,'Goud')
                f.block(.028,-.485,3.92,.06,.006,.012,'Goud')
    lathe(q,0,0,[(4.15,.4),(4.22,.47),(4.34,.52),(4.48,.51),(4.62,.42),(4.74,.29),(4.84,.2),(4.9,.17)],'Patina',16)
    for k in range(8):
        a = k*pi/4+pi/8
        q.vertical(.15*cos(a),.15*sin(a),4.88,5.2,.024,'Crème',n=4)
    lathe(q,0,0,[(4.88,.09),(5.2,.09)],'Galmgat',8)
    lathe(q,0,0,[(5.18,.2),(5.23,.21),(5.27,.13),(5.33,.16),(5.41,.17),(5.5,.12),(5.58,.05),(5.95,.012)],'Patina',12)
    lathe(q,0,0,[(5.72,.02),(5.77,.045),(5.82,.02)],'Goud',7)
    q.vertical(0,0,5.95,6.18,.012,'Goud',n=4)
    q.block(0,0,6.09,.12,.014,.016,'Goud')


def stevenskerk(p, x, d, z):
    """The church with +u to the west and its north side towards the viewer."""
    q = Vak(p,x,d,z,radians(-50.))
    muur, steen, dak = 'Baksteen bruin', 'Hardsteen', 'Leien'
    stevenstoren(q)
    lang, breed, hart, goot, licht, nok = 2.3, 1.16, .52, 1.1, 1.95, 2.72
    u0 = -.6-lang/2
    q.block(u0,0,.3,lang,2*breed,1.6,muur)
    q.block(u0,0,1.5,lang,2*hart,.94,muur)
    zadel(q,u0,0,2*hart,lang,licht,nok-licht,dak,None,.07,pi/2)
    for s in (-1,1):                               # lean-to roofs, clerestory, windows and buttresses of the nave
        q.face([(u0-lang/2,s*(breed+.06),goot-.03),(u0+lang/2,s*(breed+.06),goot-.03),(u0+lang/2,s*hart,goot+.44),(u0-lang/2,s*hart,goot+.44)][::-s],dak)
        q.block(u0,s*(breed+.02),goot-.03,lang,.1,.07,steen)
        q.block(u0,s*(hart+.02),licht-.03,lang,.08,.07,steen)
    n = 4
    for i in range(n):
        u = u0+((i+.5)/n-.5)*lang
        galm(q,u,-breed,.2,.27,.74,'Kerkraam',steen,1)
        galm(q,u,-hart,goot+.5,.22,.3,'Kerkraam',steen)
        q.block(u-lang/n/2,-breed-.09,.32,.09,.2,1.44,steen)
        lathe(q,u-lang/n/2,-breed-.09,[(1.04,.06),(1.12,.06),(1.34,.01)],steen,4,pi/4)
    t0 = u0-lang/2-.44                              # transept
    for s in (-1,1):
        f = Vak(q,t0,0,0,0. if s < 0 else pi)
        f.block(0,-.7,.7,.88,1.5,2.4,muur)
        zadel(f,0,-.7,.88,1.52,1.9,.74,dak,muur,.05)
        galm(f,0,-1.45,.34,.46,1.36,'Kerkraam',steen,2)
        galm(f,0,-1.45,2.06,.16,.3,'Donker',steen)
        for t in (-1,1):
            f.block(t*.44,-1.46,.66,.11,.14,2.1,steen)
            lathe(f,t*.44,-1.46,[(1.7,.07),(1.78,.07),(2.06,.01)],steen,4,pi/4)
            f.tube((t*.5,-1.46,1.87),(0,-1.46,2.69),.03,steen,n=4)
    k0, kl = t0-.44, 1.                             # choir with its ambulatory
    q.block(k0-kl/2,0,1.,kl,2*hart,1.9,muur)
    zadel(q,k0-kl/2+.3,0,2*hart,kl+.6,licht,nok-licht,dak,None,.07,pi/2)
    q.block(k0-kl/2,0,.3,kl,2*breed,1.6,muur)
    for s in (-1,1):
        q.face([(k0-kl,s*(breed+.06),goot-.03),(k0,s*(breed+.06),goot-.03),(k0,s*hart,goot+.44),(k0-kl,s*hart,goot+.44)][::-s],dak)
    c = Vak(q,k0-kl,0,0,pi/2)
    hoeken = [pi*i/6 for i in range(7)]
    for r,z0,z1 in ((breed,-.5,goot),(hart,goot,licht)):
        for a,b in zip(hoeken,hoeken[1:]):
            c.face([(r*cos(a),r*sin(a),z0),(r*cos(a),r*sin(a),z1),(r*cos(b),r*sin(b),z1),(r*cos(b),r*sin(b),z0)][::-1],muur)
    for a,b in zip(hoeken,hoeken[1:]):
        r, e = breed+.06, hart
        c.face([(r*cos(a),r*sin(a),goot-.03),(r*cos(b),r*sin(b),goot-.03),(e*cos(b),e*sin(b),goot+.44),(e*cos(a),e*sin(a),goot+.44)],dak)
        r = hart+.07
        c.face([(r*cos(a),r*sin(a),licht-.05),(r*cos(b),r*sin(b),licht-.05),(0,0,nok)],dak)
        m = (a+b)/2
        f = Vak(c,0,0,0,m+pi/2)
        galm(f,0,-breed*cos(pi/12),.2,.24,.74,'Kerkraam',steen,1)
        galm(f,0,-hart*cos(pi/12),goot+.5,.15,.32,'Kerkraam',steen)
    for i in range(2):
        u = k0-(i+.5)*kl/2
        galm(q,u,-breed,.2,.27,.74,'Kerkraam',steen,1)
        galm(q,u,-hart,goot+.5,.22,.3,'Kerkraam',steen)
        q.block(u-kl/4,-breed-.09,.32,.09,.2,1.44,steen)
    lathe(q,t0,0,[(nok-.1,.09),(nok+.3,.085),(nok+.32,.13),(nok+.95,.012)],'Lood',8)
    lathe(q,t0,0,[(nok+.93,.02),(nok+.98,.035),(nok+1.03,.01)],'Goud',6)


KERK = 8.75, 14.7
p = city_parts()
stevenskerk(p,*KERK,PLATEAU-.02)
p.draw('Sint-Stevenskerk',0,0,0)
stad.reserve(KERK[0]-1.6,KERK[1]+1.9,3.4,6.4,radians(-50.)+pi/2)


# --- Houses ---------------------------------------------------------------------------------------------------------------

group('13  •  Benedenstad')
muren = ('Baksteen','Baksteen donker','Baksteen licht','Crème','Baksteen bruin','Wit','Baksteen geel','Baksteen')
daken = ('Pannen','Pannen donker','Pannen zwart','Pannen','Leien','Pannen oud')
doek = ('c8392c','2f6f8f','3f8f6a','d9a441','8f2f28','35506b')


def dakkapel(q, u, v0, t, h, k, w, f, muur, dak):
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
    q.block(u,v,z1,w*1.3,w*1.6,.045,'Hardsteen')
    for s in (-1,1):
        q.block(u,v+s*.05,z1+.06,.06,.06,.09,'e07f3f')


def luifel(f, u, y, z, w, uit, kleur, val=.2):
    """A striped awning."""
    n = max(2,round(w/.18))
    for i in range(n):
        a, b, m = u-w/2+w*i/n, u-w/2+w*(i+1)/n, kleur if i%2 else 'Zeil'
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
    f.block(u,y-.05,.03,w+.14,.14,.06,'Hardsteen')
    vlak(f,u-w/2-.03,u+w/2+.03,.06,h*1.3+.03,y-.012,'Wit')
    vlak(f,u-w/2,u+w/2,.06,h,y-.021,lot.choice(('2f4a3c','5a2f28','27384e','3c3a38','7a2f2b')))
    vlak(f,u-w/2,u+w/2,h+.03,h*1.3,y-.021,'honey')


def huis(p, x, d, z, turn, w, l, h, lagen, muur, dak, stijl='trap', rise=None, *, lijst='Wit', fijn=2, cafe=None, kapellen=0, schouwen=1, band=None, luiken=None, diep=.6):
    """A house of w x l on plan and h to the eaves. Its front looks towards -v. cafe is the colour of an awning."""
    q = Vak(p,x,d,z,turn)
    s, b = h/lagen, l/2
    q.block(0,0,(h-diep)/2,w,l,h+diep,muur)
    for f,span,uit,k in zijden(q,w,l):
        n = max(1,round(span/(.8*s)))
        t, deur = span/n, lot.randrange(n)
        f.block(0,-uit,.05,span+.03,.05,.1,'Hardsteen')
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
    if stijl in ('trap','klok','tuit'):
        rise = rise or .74*w
        gabled_roof(q,stijl,w,l,h,rise,dak,muur,lijst)
        for u,v in ((-.18*w,.12),(.18*w,.12),(0,.5)):
            raam(q,u,-b,h+v*rise,.24*s,.4*s,lijst,fijn)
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
        schouw(q,(.3 if i else -.34)*w*lot.uniform(.85,1.1),lot.uniform(.02,.2)*l,h+.1,h+rise*(.75 if k else 1.)+lot.uniform(.1,.3)*s)
    for i in range(kapellen if k else 0):
        dakkapel(q,((i+.5)/kapellen-.5)*.84*w,-b,.18*b,h,k,min(.62*s,.42,.7*w/kapellen),min(.5*s,.36),muur,'Zink')
    return q


def rij(p, s, o, breedtes, seed, l=(2.5,2.9), h=(1.3,1.7), stijlen=('trap','klok','tuit','lijst','lijst'), fijn=2, cafe=0., eerste=()):
    """Houses side by side along the river, their fronts o metres behind the edge of the quay."""
    r, vorige = Random(seed), (None,None,None)
    for i,w in enumerate(breedtes):
        e, k = r.uniform(*l), r.uniform(*h)
        kleur = r.choice([m for m in muren if m != vorige[0]]), r.choice([m for m in daken if m != vorige[1]]), r.choice([m for m in stijlen if m != vorige[2]])
        kleur = vorige = eerste[i] if i < len(eerste) else kleur
        x, d = kade(s+w/2,o+e/2+r.uniform(-.05,.08))
        z = KADE if o < 3. else float(zuidland(*kade(s+w/2,o)))
        huis(p,x,d,z,GEVEL,w,e,k,max(2,round(k/.55)),*kleur,lijst='Hardsteen' if kleur[0] in ('Wit','Crème') else r.choice(('Wit','Crème')),fijn=fijn,
             kapellen=r.choice((1,2)) if kleur[2] == 'lijst' else 0,schouwen=r.choice((1,1,2)),cafe=r.choice(doek) if r.random() < cafe else None,
             band=r.choice((None,None,'Crème')),luiken=r.choice((None,None,'2f5a45','8f2f28')) if kleur[0] in ('Wit','Crème','Baksteen geel') else None)
        s += w


p = city_parts()
huis(p,*kade(4.16,3.),KADE,GEVEL,1.56,2.2,.98,2,'Crème','Pannen','lijst',.62,lijst='Hardsteen',cafe='c8392c',kapellen=2)   # low, the chapel stands above it
rij(p,4.96,1.85,(1.6,1.75,1.5,2.,1.7,1.6,2.1,1.75,1.9,1.6,2.,1.8,2.1,1.7),17,cafe=.75,
    eerste=(('Baksteen','Pannen donker','trap'),('Wit','Leien','klok'),('Baksteen donker','Pannen oud','tuit'),('Baksteen geel','Pannen zwart','lijst')))
p.draw('Waalkade • gevels',0,0,0)
p = city_parts()
rij(p,5.6,6.3,(1.7,1.9,2.1,1.6,2.,1.8,2.2,1.7,1.9,2.1,1.8,2.,1.7),23,h=(1.35,1.75))
p.draw('Benedenstad • huizen',0,0,0)
p = city_parts()
rij(p,2.2,8.3,(1.6,1.8),41,h=(1.1,1.3),l=(2.2,2.4),eerste=(('Crème','Pannen','lijst'),('Baksteen','Pannen donker','trap')))
rij(p,6.6,10.3,(2.,1.8,2.2,1.7,2.1,1.9,2.,2.2,1.8,2.1,1.9),29,h=(1.35,1.75),fijn=1)
p.draw('Bovenstad • huizen',0,0,0)


# --- Town, moraine and polder from the kit --------------------------------------------------------------------------------

group('14  •  Stuwwal en polder')
def wijken(x, d):
    r, u = stad.rng.random(), x*lens.scale(d)
    if u < -3.6:
        return 'copse' if r < .72 else 'field' if r < .86 else 'villas'
    if u < 2.6+.02*d:
        return 'copse' if r < .5 else 'villas' if r < .9 else 'park'
    if d < 34.:
        return 'old' if r < .72 else 'quarter'
    if d < 60.:
        return 'quarter' if r < .5 else 'old' if r < .7 else 'villas' if r < .9 else 'park'
    return 'villas' if r < .5 else 'quarter' if r < .7 else 'copse'


for x,d,turn,w,l in ((4.7,16.3,-1.,1.9,3.),(3.3,19.6,-1.17,1.9,4.4)):
    stad.reserve(x,d,l,w,turn)
for bouw,u,top,turn,flood in (
        (bd.church(4.2,wall='brick',roof='slate',cap='slate',head='spire',slim=.8),12.4,.4215,2.2,.35),
        (bd.church(3.6,wall='brick',roof='slate',cap='copper',head='needle',slim=.75),16.6,.4205,2.2,.3),
        (bd.skyscraper(4.4,2.6,.7,style='ribbon',tone='d9d6cf'),14.6,.4135,.5,.1),
        (bd.skyscraper(2.6,3.4,1.,style='slab'),18.6,.4138,.4,.1),
        (bd.church(3.,wall='brick',roof='slate',cap='slate',head='spire',slim=.8),-2.6,.4245,2.4,.3)):
    stad.put(bouw,*stad.spot(u,top),turn,flood=flood)
stad.fill(wijken,where=in_stad,apron=0.,drape=True,walls=('ae6048','c98a6a','8f4f3d','eae0cf','d9b98c','b87258'),roofs=('b0593f','8f4938','565a64','bf6c4c'),
          trees=('3f5f33','557a3c','6d8c48','4a6b45','7f9950'),old=('gable','gabled','gable'),floors=(2,3,3),roof=('gable','gable','hip','flat'),lit=.32,lamps=0,rise=.5,leafy=1.1)
stad.stats()
for bouw,u,top,turn in ((bd.church(2.,wall='white',roof='slate',cap='slate',head='pyramid',storeys=2),-12.4,.4395,.7),(bd.chimney(3.6,r=.12,tone='a5563c',bands=None,steam=2.4),-17.2,.4385,0.),
                        (bd.hall(3.4,1.5,1.1,naves=2,wall='brick',roof='a65a41'),-18.4,.4387,.5),(bd.church(2.6,wall='brick',roof='slate',cap='slate',head='spire',storeys=2),-20.6,.436,.9)):
    polder.put(bouw,*polder.spot(u,top),turn,flood=.2)
polder.fill(kinds=polder.farmland,where=in_polder,fit=True,paving='93905a',glow=.12,lamps=0,leafy=.8,roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e'))
polder.stats()
bd.hills('Berg en Dal',[(-40,-.4),(-13,-.3),(-9,.15),(-5.5,.5),(-2.5,.65),(.5,1.05),(3.5,1.55),(6,1.8),(9,2.2),(12,2.55),(16,2.8),(22,2.5),(40,2.2)],d=112.,foot=.4305,haze=.24,detail=.7,seed=31,canopy=.09,woods=('35543c','5d7a48'))
bd.hills('Reichswald',[(-40,-.3),(-25,.1),(-18,.4),(-12,.62),(-6,.72),(0,.8),(12,.8),(40,.7)],d=140.,foot=.4295,haze=.4,detail=.6,seed=9,canopy=.05)
bd.hills('Montferland',[(-40,.5),(-23,.95),(-18,.8),(-12,.5),(-5,.35),(4,.2),(40,.2)],d=165.,foot=.429,haze=.54,detail=.5,seed=5)


# --- The footbridge -------------------------------------------------------------------------------------------------------

group('15  •  Zaligebrug')
def grondvlak(x, d):
    return float(noordland(x,d))


ZALIG = Oever([(10.4,-58.6),(8.6,-56.2),(6.3,-53.),(3.4,-50.2),(.6,-47.6),(-.9,-44.6),(-1.5,-41.4),(-3.,-38.),(-4.7,-35.),(-4.9,-31.8),(-3.4,-28.8)],.3)


def zalig_z(s):
    """The deck swings up over the water and dips on the islet."""
    a = min(1.,max(0.,s/ZALIG.lengte))
    x, d, _ = ZALIG.at(s)
    voet = [grondvlak(*ZALIG.at(e)[:2])+.03 for e in (0.,ZALIG.lengte)]
    return max(grondvlak(x,d)+.05,voet[0]*(1-a)+voet[1]*a+.36*sin(pi*a)**.8+.05*sin(4*pi*a))


p = city_parts()
stap = [ZALIG.lengte*i/84 for i in range(85)]
ringen, dek = [], []
for s in stap:
    x, d, a = ZALIG.at(s)
    z, b = zalig_z(s), .31+.05*sin(pi*s/ZALIG.lengte*3)
    ringen.append([(x-sin(a)*v,d+cos(a)*v,z+w) for v,w in ((-b,.075),(-b-.05,.03),(-b+.06,-.1),(b-.06,-.1),(b+.05,.03),(b,.075),(b-.05,.075),(b-.05,.0),(-b+.05,.0),(-b+.05,.075))])
    dek.append([(x-sin(a)*v,d+cos(a)*v,z+.006) for v in (-b+.05,b-.05)])
rings(p,ringen,'Beton wit')
for a,b in zip(dek,dek[1:]):
    p.face([a[0],b[0],b[1],a[1]],'Schelpen')
for i in range(1,len(stap)-1):
    # Two thin railings, and slender fins below them where the deck is in the air.
    s = stap[i]
    x, d, a = ZALIG.at(s)
    z, b = zalig_z(s), .31+.05*sin(pi*s/ZALIG.lengte*3)
    for k in (-1,1):
        v = k*(b-.01)
        q = Vak(p,x,d,z,a)
        q.vertical(0,v,.07,.34,.009,'Zink',n=4)
        if i < len(stap)-2:
            X, D, A = ZALIG.at(stap[i+1])
            Z, B = zalig_z(stap[i+1]), .31+.05*sin(pi*stap[i+1]/ZALIG.lengte*3)-.01
            for h,r in ((.34,.014),(.21,.006)):
                p.tube((x-sin(a)*v,d+cos(a)*v,z+h),(X-sin(A)*k*B,D+cos(A)*k*B,Z+h),r,'Zink',n=4)
    if i%6 == 3 and z-grondvlak(x,d) > .3:
        q = Vak(p,x,d,0.,a)
        for k in (-1,1):
            q.face([(-.05,k*.2-.05,-2.),(.05,k*.2-.05,-2.),(.05,k*.12-.05,z-.08),(-.05,k*.12-.05,z-.08)],'Beton wit')
            rings(q,[[(e*.06,k*w+f*.05,h) for e,f in ((-1,-1),(1,-1),(1,1),(-1,1))] for w,h in ((.24,-2.),(.12,z-.08))],'Beton wit')
    if i%7 == 2:
        q = Vak(p,x,d,z,a)
        for k in (-1,1):
            q.block(0,k*(b-.062),.045,.16,.012,.03,'Booglamp')
        if i%14 == 2:
            lichten.append(((x,d,z+.3),17.))
p.draw('Zaligebrug',0,0,0)
p = city_parts()
for i in range(10):                       # stepping stones from the beach to the islet
    t = i/9
    x, d = -.2+2.2*t+.35*sin(4*t), -41.+4.*t
    lathe(p,x,d,[(-2.,.24),(WAAL+.1,.21),(WAAL+.14,.17)],'Beton',7,.7*i)
p.draw('Stapstenen',0,0,0)
p = city_parts()
PADEN = [bd._walk(w,.5) for w in (
    [(-3.4,-28.8),(-2.,-26.6),(1.5,-26.2),(6.,-28.4),(11.,-31.6),(18.,-35.4),(28.,-39.8),(45.,-45.2)],
    [(-3.4,-28.8),(-4.6,-26.),(-9.6,-21.6),(-15.4,-18.6),(-22.,-15.6),(-32.,-9.),(-45.,-4.6)],
    [(-3.,-28.),(-.6,-31.),(2.6,-33.4),(4.2,-35.)],
    [(-45.,-31.),(-30.,-35.4),(-20.,-40.4),(-13.,-45.2),(-6.,-50.),(1.,-54.6),(6.6,-57.8),(12.,-59.8),(20.,-62.4),(32.,-66.),(45.,-70.)])]
for weg,b in zip(PADEN,(.3,.3,.2,.42)):
    lint(p,weg,-b,b,'Schelpen',grondvlak,.028,2,.07)
p.draw('Fine shingle',0,0,0)


# --- Ships ----------------------------------------------------------------------------------------------------------------

group('16  •  Schepen')
SPANT = (-.5,-.475,-.43,-.36,-.24,-.08,.1,.24,.33,.4,.45,.48,.5)
kleding = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
haar = ('49342a','322a23','c9a279')


def vaar(x, d, a, L, B, kracht=.8):
    """Give a moving ship its wake. Returns the place and the course again."""
    VAART.append((x+.5*L*cos(a),d+.5*L*sin(a),a,L,.46*B,kracht))
    return x, d, a


def boot(p, x, d, a):
    return Vak(p,x,d,WAAL,a)


def romp(q, L, B, kleur, boord, boeg, hek, achter, band='Wit', dek='Schip rood', onder='Schip rood'):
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
    rings(q,[ring(1.,lambda t: hoog(t)-.07),ring(1.03,lambda t: hoog(t)-.05,1.003),ring(1.03,hoog,1.003),ring(.94,hoog,.99)],band,False)
    for a,b in zip(SPANT,SPANT[1:]):
        q.face([(t*L*.99,s*.475*B*breed(t),hoog(t)-.05) for t,s in ((a,-1),(b,-1),(b,1),(a,1))],dek)
    return hoog


def hut(q, u, z, l, b, h, m='Schip wit', dak='Schip wit', glas='Lichtraam', over=.05):
    """A wheelhouse with windows all round."""
    q.block(u,0,z+.22*h,l,b,.44*h,m)
    q.block(u,0,z+.65*h,l-.04,b-.04,.42*h,glas)
    q.block(u,0,z+.93*h,l,b,.14*h,m)
    for s in (-1,.12,1):
        for t in (-1,1):
            q.block(u+s*(l/2-.02),t*(b/2-.02),z+.65*h,.04,.04,.44*h,m)
    for s in (-1,1):
        q.block(u+s*(l/2-.02),.03,z+.65*h,.04,.04,.44*h,m)
    q.block(u,0,z+h+.02,l+2*over,b+2*over,.04,dak)


def dekhuis(q, u0, u1, b, z, h, ramen, m='Schip wit', glas=('Lichtraam','cool','cool','honey')):
    """A deck of cabins with a row of windows on both sides."""
    q.block((u0+u1)/2,0,z+h/2,u1-u0,b,h,m)
    n = ramen
    for s in (-1,1):
        f = Vak(q,(u0+u1)/2,0,z,0. if s < 0 else pi)
        for i in range(n):
            u = ((i+.5)/n-.5)*(u1-u0-.1)
            vlak(f,u-.36*(u1-u0)/n,u+.36*(u1-u0)/n,.3*h,.8*h,-b/2-.012,lot.choice(glas))


def reling(q, u0, u1, b, z, h=.16, m='Wit'):
    n = max(2,round((u1-u0)/.4))
    for s in (-1,1):
        q.tube((u0,s*b,z+h),(u1,s*b,z+h),.01,m,n=3)
        for i in range(n+1):
            q.block(u0+(u1-u0)*i/n,s*b,z+h/2,.014,.014,h,m)


def vlag_achter(q, u, z, w=.4):
    q.tube((u+.03,0,z-.02),(u-.1,0,z+.55),.012,'Hout',n=4)
    vlaggen.append((*q.punt(u-.1,0,z+.54),w))


def mens(q, u, v, z, kleur, h=.36):
    for s in (-1,1):
        q.tube((u,v+s*.075*h,z),(u,v+s*.045*h,z+.46*h),.055*h,'293445',n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,kleur,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'d9a27c',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,lot.choice(haar),.06*h,n=6)


def duwbak(q, u, v, L, B, lading):
    """An open push barge with its cargo in two heaps."""
    q = Vak(q,u,v)
    polygon(q,[(-L/2+.1,-.2),(L/2-.5,-.2),(L/2-.02,.1),(L/2-.02,.26),(-L/2+.02,.26),(-L/2+.02,-.1)],-B/2+.015,B-.03,'Schip zwart')
    q.block(0,0,.27,L-.01,B-.01,.035,'Schip rood')
    for s in (-1,1):
        q.block(-.1,s*(B/2-.11),.35,L-.9,.05,.15,'Schip grijs')
        q.block(-.1+s*(L-.9)/2,0,.35,.05,B-.18,.15,'Schip grijs')
    for i in range(2):
        c, l = -.1+(i-.5)*(L-1.)/2, (L-1.)/2
        rings(q,[[(c+e*l/2*k,f*(B/2-.14)*w,h) for e,f in ((-1,-1),(1,-1),(1,1),(-1,1))] for k,w,h in ((1.,1.,.34),(.86,.8,.45),(.5,.3,.58),(.42,.1,.6))],lading)
    for s in (-1,1):
        q.block(s*(L/2-.24),.2,.31,.1,.05,.05,'Gietijzer')
        q.block(s*(L/2-.24),-.2,.31,.1,.05,.05,'Gietijzer')


def duwboot(q, u, L=2.8, B=1.3):
    """The pusher with its tall wheelhouse."""
    q = Vak(q,u,0)
    polygon(q,[(-L/2+.25,-.25),(L/2-.12,-.25),(L/2,-.05),(L/2,.34),(-L/2,.34),(-L/2,.0)],-B/2,B,'Schip blauw')
    q.block(0,0,.35,L+.03,B+.03,.03,'Schip rood')
    for s in (-1,1):
        q.block(L/2+.02,s*.36,.36,.1,.2,.72,'Rubber')
        for i in range(5):
            q.tube((-L/2+.3+.5*i,s*(B/2+.03),.16),(-L/2+.3+.5*i,s*(B/2+.07),.16),.1,'Rubber',n=8)
    dekhuis(q,-.95,.95,1.,.36,.34,7)
    q.block(0,0,.72,2.05,1.1,.035,'Schip blauw')
    dekhuis(q,-.55,.8,.8,.74,.3,4)
    q.block(.12,0,1.06,1.5,.9,.035,'Schip blauw')
    hut(q,.34,1.08,.62,.8,.46)
    for s in (-1,1):
        q.vertical(-.82,s*.3,.72,1.42,.09,'Schip blauw',.08,n=10)
        q.vertical(-.82,s*.3,1.36,1.46,.085,'Rubber',n=10)
    q.vertical(.2,0,1.56,2.05,.018,'Schip wit',n=5)
    q.block(.2,0,1.84,.05,.44,.04,'Schip wit')
    q.vertical(-.3,0,1.08,1.7,.014,'Schip wit',n=4)
    reling(q,-1.35,1.3,B/2-.05,.36,.15)
    vlag_achter(q,-L/2+.04,.4)


def tanker(p, x, d, a, L=8.6, B=1.02):
    q = boot(p,*vaar(x,d,a,L,B,1.))
    hoog = romp(q,L,B,'Schip blauw',(.4,.22,.44),.09,.08,.7,'Schip wit','Schip rood')
    q.block(.06*L,0,.24,.66*L,B-.22,.14,'Schip rood')
    for v in (-.22,-.12,0.,.12,.22):
        q.tube((-.27*L,v,.36),(.38*L,v,.36),.022,('Zink','Schip wit','Mosterdpijp','Schip wit','Zink')[round((v+.22)/.11)],n=6)
    for i in range(7):
        u = (-.24+.1*i)*L
        q.block(u,0,.33,.05,B-.3,.05,'Zink')
        lathe(q,u+.3,.3,[(.3,.085),(.4,.085),(.43,.04)],'Schip wit',8)
        lathe(q,u+.3,-.3,[(.3,.085),(.4,.085),(.43,.04)],'Schip wit',8)
    q.block(.06*L,0,.42,.3,.8,.1,'Zink')              # manifold and its small crane
    q.vertical(.1*L,.2,.3,.86,.028,'Schip wit',n=6)
    q.tube((.1*L,.2,.84),(.2*L,.05,.98),.02,'Schip wit',n=5)
    dekhuis(q,-.485*L,-.35*L,.82,.3,.26,4)
    hut(q,-.385*L,.5,.56,.72,.42)
    q.block(-.455*L,.0,.62,.42,.2,.12,'c8392c')       # the skipper's car on the roof
    q.block(-.455*L,.0,.7,.24,.18,.07,'smoke')
    q.vertical(-.36*L,0,.9,1.3,.014,'Schip wit',n=4)
    q.block(-.36*L,0,1.14,.04,.34,.03,'Schip wit')
    q.vertical(.46*L,0,.4,1.,.014,'Schip wit',n=4)
    reling(q,-.3*L,.42*L,.45*B,.2,.13)
    lichten.append((q.punt(-.32*L,0.,1.1),12.))
    vlag_achter(q,-.5*L,hoog(-.5))


def containerschip(p, x, d, a, L=9.2, B=1.14):
    q = boot(p,*vaar(x,d,a,L,B,1.))
    hoog = romp(q,L,B,'Schip zwart',(.42,.26,.5),.09,.08,.7,'Schip wit','Schip rood')
    q.block(.05*L,0,.26,.7*L,B-.2,.2,'Schip grijs')
    for i in range(9):
        for j in range(3):
            for h in range(2 if (i+j)%4 else 1):
                q.block((-.26+.0775*i)*L,(j-1)*.29,.46+.24*h,.66,.27,.225,lot.choice(('b8493a','2f5d86','d9a441','e6e3da','3f7d5c','8a4a36','6f7b84')))
    dekhuis(q,-.485*L,-.35*L,.86,.3,.26,4)
    hut(q,-.385*L,.56,.56,.74,.46)
    q.vertical(-.42*L,0,1.,1.4,.014,'Schip wit',n=4)
    vlag_achter(q,-.5*L,hoog(-.5))


def riviercruise(p, x, d, a, L=9., B=1.12):
    """A long white hotel ship at its berth."""
    q = boot(p,x,d,a)
    hoog = romp(q,L,B,'Schip wit',(.34,.3,.42),.09,.05,.86,'Schip blauw','Vlonder','Schip blauw')
    dekhuis(q,-.47*L,.38*L,B-.12,.26,.27,22)
    q.block(-.045*L,0,.545,.86*L,B-.02,.03,'Schip blauw')
    dekhuis(q,-.46*L,.34*L,B-.16,.56,.27,20)
    q.block(-.06*L,0,.845,.82*L,B-.06,.03,'Schip wit')
    reling(q,-.46*L,.33*L,B/2-.05,.86,.13)
    hut(q,.27*L,.86,.4,.6,.28)
    for i in range(6):
        q.block((-.36+.09*i)*L,(-1)**i*.12,.89,.4,.3,.03,('3f8f6a','e2ad55','f1e6d2')[i%3])
    q.block(-.12*L,0,1.12,1.6,.8,.03,'Zeil')
    for u in (-.2,-.04):
        for v in (-.36,.36):
            q.vertical(u*L,v,.86,1.11,.012,'Schip wit',n=4)
    vlag_achter(q,-.5*L,hoog(-.5),.5)


def rondvaart(p, x, d, a, L=5., B=1.08):
    """The excursion boat: glass below, a sun deck with an awning above."""
    q = boot(p,*vaar(x,d,a,L,B,1.))
    hoog = romp(q,L,B,'Schip wit',(.36,.3,.52),.24,.1,.8,'Schip rood','Vlonder','Schip blauw')
    dekhuis(q,-.42*L,.3*L,B-.2,.26,.36,9,glas=('Lichtraam','honey','Lichtraam','cool'))
    q.block(-.06*L,0,.64,.8*L,B-.08,.035,'Schip wit')
    reling(q,-.46*L,.32*L,B/2-.06,.65,.17)
    hut(q,.23*L,.65,.44,.62,.36)
    q.block(-.2*L,0,1.03,.4*L,B-.26,.03,'Zeil')
    for u in (-.39,-.2,-.01):
        for v in (-.38,.38):
            q.vertical(u*L,v,.65,1.02,.014,'Schip wit',n=4)
    for i in range(9):
        mens(q,(-.37+.05*i)*L,(-.24,.2,-.05,.26)[i%4],.65,kleding[i%len(kleding)],.31)
    lichten.append((q.punt(-.2*L,0.,.98),14.))
    vlag_achter(q,-.5*L,hoog(-.5),.44)


def kruiser(q, L, kleur='Schip wit', volk=2):
    """A small motor yacht."""
    B = .36*L
    romp(q,L,B,kleur,(.22,.18,.34),.42,.1,.84,'Hout' if kleur == 'Schip wit' else 'Wit','Vlonder','Schip blauw')
    q.block(.1*L,0,.25,.34*L,.66*B,.2,'Schip wit')
    voet, dak = [(-.09*L,-.31*B),(.17*L,-.29*B),(.17*L,.29*B),(-.09*L,.31*B)], [(-.09*L,-.27*B),(.08*L,-.25*B),(.08*L,.25*B),(-.09*L,.27*B)]
    rings(q,[[(u,v,.35) for u,v in voet],[(u,v,.52) for u,v in dak]],'cool')
    rings(q,[[(1.06*u,1.06*v,.52) for u,v in dak],[(1.06*u,1.06*v,.555) for u,v in dak]],'Schip wit')
    for i in range(volk):
        mens(q,-.27*L+.16*i,(-1)**i*.12*B,.2,kleding[(3*i+1)%len(kleding)],.3)


def zeiljacht(q, L=2.4, lij=1):
    """A small yacht on a broad reach."""
    B = .3*L
    romp(q,L,B,'Schip blauw',(.22,.18,.32),.4,.1,.8,'Wit','Vlonder','Schip rood')
    q.block(.04*L,0,.26,.34*L,.5*B,.14,'Schip wit')
    m = .1*L
    q.vertical(m,0,.2,3.1,.022,'Zink',.012,n=5)
    bol = lambda t: lij*(.1+.34*t)
    for keer,e in ((1,.004),(-1,-.004)):
        for i in range(6):
            a, b = i/6, (i+1)/6
            g = lambda t, h: (m-.05-t*.5*L*(1-h),bol(t)*(1-.7*h)+e,.55+2.45*h)
            q.face([g(0,a),g(1,a),g(1,b),g(0,b)][::keer],'Zeil')
            f = lambda t, h: (m+.06+(1-t)*.42*L*(1-h),bol(t)*.7*(1-h)+e,.4+2.3*h)
            q.face([f(0,a),f(1,a),f(1,b),f(0,b)][::-keer],'Schip wit')
    q.tube((m,0,.52),(m-.52*L,lij*.42,.56),.018,'Zink',n=4)
    mens(q,-.3*L,-lij*.12,.18,'c9503f',.32)


def roeiboot(p, x, d, a, n=4):
    """A coxed four, or a single scull."""
    L = 1.1+.62*n
    q = boot(p,*vaar(x,d,a,L,.2,.4))
    rings(q,[[(u*L,v*b,z) for v,z in ((-1.,.08),(-.6,0.),(.6,0.),(1.,.08),(0.,.1))] for u,b in ((-.5,.008),(-.32,.075),(0.,.1),(.32,.075),(.5,.008))],('Schip wit','e2ad55')[n == 1])
    for i in range(n):
        u = (i-(n-1)/2)*.62-.1
        q.vertical(u,0,.08,.28,.05,'c9503f' if n > 1 else '3f6a8f',.06,n=6)
        q.vertical(u,0,.28,.37,.034,'d9a27c',.04,n=6)
        q.vertical(u,0,.35,.4,.042,lot.choice(haar),.026,n=6)
        for s in ((-1,1) if n == 1 else ((-1)**i,)):
            q.tube((u+.12,s*.04,.2),(u+.26,s*1.02,.03),.009,'Hout',n=4)
            q.face([(u+.24,s*.86,.055),(u+.32,s*.88,.055),(u+.34,s*1.1,.025),(u+.25,s*1.1,.025)][::s],'c9503f')
            q.tube((u+.02,s*.05,.25),(u+.14,s*.12,.2),.016,'d9a27c',n=4)
    if n > 1:
        q.vertical((n/2+.02)*.62+.06,0,.06,.24,.05,'39506a',.055,n=6)
        q.vertical((n/2+.02)*.62+.06,0,.24,.35,.036,'d9a27c',.04,n=6)


def kano(p, x, d, a, kleur):
    q = boot(p,*vaar(x,d,a,1.3,.2,.3))
    rings(q,[[(u,v*b,z) for v,z in ((-1.,.07),(-.6,0.),(.6,0.),(1.,.07),(0.,.1))] for u,b in ((-.62,.01),(-.4,.075),(0.,.11),(.4,.075),(.62,.01))],kleur)
    q.vertical(0,0,.05,.22,.045,'3f6a8f',.055,n=6)
    q.vertical(0,0,.22,.31,.033,'d9a27c',.037,n=6)
    q.vertical(0,0,.29,.33,.04,lot.choice(haar),.022,n=6)
    q.tube((.07,-.34,.05),(.05,.34,.34),.01,'Hout',n=4)


surface('Mosterdpijp','d9a441',.5)
OP, AF = GEVEL+pi, GEVEL                  # up and down the river
p = city_parts()
q = boot(p,*vaar(*kade(1.2,-7.3),OP,14.9,1.96,1.))
for u,v,m in ((4.42,-.49,'Kolen'),(4.42,.49,'Erts'),(-1.65,-.49,'Kolen'),(-1.65,.49,'Bouwzand')):
    duwbak(q,u,v,6.05,.97,m)
duwboot(q,-6.1)
lichten.append((q.punt(-5.8,0.,1.7),16.))
p.draw('Duwvaart',0,0,0)
p = city_parts()
tanker(p,*kade(7.6,-13.7),AF)
p.draw('Tanker',0,0,0)
p = city_parts()
containerschip(p,*kade(-20.,-10.6),AF)
p.draw('Containerschip',0,0,0)
p = city_parts()
rondvaart(p,*kade(-9.8,-5.2),AF)
p.draw('Rondvaartboot',0,0,0)
p = city_parts()
riviercruise(p,*kade(12.6,-.8),OP)
q = boot(p,*kade(20.2,-.62),AF)
romp(q,5.,.98,'Schip zwart',(.42,.24,.56),.22,.2,.5,'Mosterdpijp','Vlonder')
dekhuis(q,-2.,-.6,.66,.22,.32,4,'Crème')
q.block(.5,0,.3,1.7,.64,.16,'Schip groen')
q.vertical(1.3,0,.2,2.9,.03,'Hout',.016,n=6)
q.tube((1.2,0,.7),(-1.,0,.86),.05,'Erts',.036,n=6)
for u,v in ((2.46,0.),(.9,.44),(.9,-.44),(-1.9,0.)):
    q.tube((1.3,0,2.84),(u,v,.4),.006,'Rubber',n=3)
kruiser(boot(p,*kade(24.6,-.5),OP),2.3,'Schip wit',0)
kruiser(boot(p,*kade(27.4,-.5),AF),2.1,'Schip groen',0)
kruiser(boot(p,*kade(5.6,-.46),OP),2.,'Schip wit',1)
kruiser(boot(p,*vaar(*kade(21.4,-15.4),OP,2.6,.9,1.)),2.6)
zeiljacht(boot(p,*vaar(*kade(26.5,-8.6),AF+.1,2.4,.7,.5)),2.4,-1)
zeiljacht(boot(p,*vaar(-20.5,16.2,OP+.25,2.2,.7,.5)),2.2,1)
p.draw('Kade • schepen',0,0,0)
p = city_parts()
roeiboot(p,3.4,-44.4,-.42,4)
roeiboot(p,-9.4,-37.2,pi-.62,1)
roeiboot(p,16.4,-50.4,pi-.35,4)
for x,d,a,m in ((8.6,-46.2,2.7,'e07f3f'),(9.9,-47.2,2.6,'c8392c'),(-13.,-33.2,-.6,'d9b23c'),(-24.6,-27.6,2.7,'3f8f6a')):
    kano(p,x,d,a,m)
p.draw('Roeiers',0,0,0)
water_leggen()


# --- Life on the island ---------------------------------------------------------------------------------------------------

group('17  •  Veur-Lent')
def krib(p, lijn, x, baken, lang=3.4):
    """A groyne of basalt with a beacon on its head. baken is red on the right bank and green on the left one."""
    s, r = lijn.bij(x), Random(round(100*x))
    rijen = []
    for i in range(9):
        t = i/8
        X, D, a = lijn.at(s,1.5-(lang+1.5)*t)
        top, b = WAAL+.42-.14*t, .3+.05*r.random()
        rijen.append([(X+cos(a)*e*w,D+sin(a)*e*w,z) for e,w,z in ((-1,b+.72,WAAL-.55),(1,b+.72,WAAL-.55),(1,b+.24,WAAL+.12),(1,b,top+r.uniform(-.03,.03)),(-1,b,top+r.uniform(-.03,.03)),(-1,b+.24,WAAL+.12))])
    X, D, a = lijn.at(s,-lang-.3)
    rijen.append([(X+cos(a)*e*w,D+sin(a)*e*w,z) for e,w,z in ((-1,.5,WAAL-.55),(1,.5,WAAL-.55),(1,.3,WAAL-.1),(1,.16,WAAL+.02),(-1,.16,WAAL+.02),(-1,.3,WAAL-.1))])
    rings(p,rijen,'Basalt')
    for _ in range(46):
        X, D, a = lijn.at(s+r.uniform(-.62,.62),r.uniform(-lang-.1,1.2))
        o = abs((X-lijn.at(s)[0])*cos(a)+(D-lijn.at(s)[1])*sin(a))
        lathe(p,X,D,[(WAAL-.3,.11),(WAAL+.4-.62*max(0.,o-.28)+r.uniform(-.06,.03),.1),(WAAL+.46-.62*max(0.,o-.28),.03)],r.choice(('Basalt','Basalt','Graniet')),5,r.uniform(0,tau))
    X, D, a = lijn.at(s,-lang+.3)
    p.vertical(X,D,WAAL,WAAL+1.5,.03,'Wit',n=6)
    for h in (.62,1.02):
        p.vertical(X,D,WAAL+h,WAAL+h+.2,.034,baken,n=6)
    lathe(p,X,D,[(WAAL+1.42,.13),(WAAL+1.72,.13 if baken == 'Rood' else .01)],baken,8)


p = city_parts()
for x in KRIBBEN:
    krib(p,waal_n,x,'Rood')
for x in KRIBBEN_ZUID[:3]:
    krib(p,waal_z,x,'Baken groen',3.)
p.draw('Kribben',0,0,0)


def konik(p, x, d, turn, graast, m, k=.92):
    """A grey Konik horse with dark legs, mane and tail, grazing or with its head up."""
    q = Vak(p,x,d,grondvlak(x,d)-.02,turn,k)
    rings(q,[[(u,b*cos(j*pi/4),h+c*sin(j*pi/4)) for j in range(8)] for u,b,c,h in
             ((-.36,.03,.05,.46),(-.32,.09,.11,.45),(-.2,.125,.14,.435),(0.,.125,.135,.41),(.16,.12,.14,.42),(.27,.09,.125,.45),(.34,.04,.07,.49))],m)
    for u,s,e in ((-.27,.075,-.03),(-.25,-.075,.04),(.2,.075,.03),(.22,-.075,-.02)):
        q.tube((u,s,.4),(u+e/2,s,.2),.05,m,.03,6)
        q.tube((u+e/2,s,.21),(u+e,s,.02),.028,'Donker',.026,5)
    nek, neus = ((.55,.27),(.66,.06)) if graast else ((.5,.68),(.68,.56))
    q.tube((.24,0,.49),(nek[0],0,nek[1]),.105,m,.062,7)
    q.tube((nek[0]-.03,0,nek[1]+.02),(neus[0],0,neus[1]),.062,m,.038,6)
    q.tube((.2,0,.6),(nek[0]-.05,0,nek[1]+.075),.03,'Donker',.028,4)
    for s in (-1,1):
        q.tube((nek[0]-.03,s*.03,nek[1]+.04),(nek[0]-.05,s*.04,nek[1]+.12),.018,m,.005,3)
    q.tube((-.34,0,.53),(-.44,0,.18),.035,'Donker',.014,5)


p, r = city_parts(), Random(22)
for x,d,n in ((3.6,-23.4,5),(-1.6,-21.8,3),(8.4,-27.6,3),(-8.,-16.6,2),(17.6,-32.4,4),(-19.6,-9.6,3)):
    for i in range(n):
        a = 2.4*i+r.random()
        u, v = x+.95*sqrt(i)*cos(a)*1.3, d+.95*sqrt(i)*sin(a)*.8
        konik(p,u,v,r.uniform(0,tau),r.random() < .72,r.choice(('9a8d7e','857a6e','a89b8a','7d7368')))
konik(p,2.2,-24.6,.5,True,'9c9080',.62)
konik(p,9.3,-28.3,2.6,False,'8d8174',.62)
p.draw('Koniks',0,0,0)


def parasol(p, x, d, z, m, r=.4, h=.62, scheef=0.):
    p.tube((x,d,z),(x+scheef,d,z+h),.013,'Wit',n=4)
    n = 8
    rand = [(x+scheef+r*cos(tau*i/n),d+r*sin(tau*i/n),z+h-.12-scheef*.6*cos(tau*i/n)) for i in range(n)]
    for i in range(n):
        p.face([rand[i],rand[(i+1)%n],(x+scheef,d,z+h+.03)],m if i%2 else 'Zeil')
        p.face([rand[(i+1)%n],rand[i],(x+scheef,d,z+h+.02)],m if i%2 else 'Zeil')


def zonner(p, x, d, z, turn, shirt):
    """Somebody on a towel."""
    q = Vak(p,x,d,z,turn)
    q.block(0,0,.012,.52,.24,.02,lot.choice(('3f6a8f','e2ad55','c9503f','f1e6d2','3f8f6a')))
    q.tube((-.16,0,.05),(.06,0,.06),.04,shirt,.036,n=6)
    for s in (-1,1):
        q.tube((-.16,s*.03,.045),(-.34,s*.04,.04),.02,'d9a27c',n=4)
        q.tube((.04,s*.05,.055),(.12,s*.09,.04),.014,'d9a27c',n=4)
    lathe(q,.13,0,[(.03,.01),(.05,.036),(.09,.036),(.11,.01)],'49342a',6)


def zwemmer(p, x, d, turn, boei=True):
    q = Vak(p,x,d,WAAL,turn)
    lathe(q,0,0,[(-.03,.02),(.02,.045),(.07,.042),(.1,.01)],lot.choice(('49342a','d9503f','3f6a8f','c9a279')),7)
    q.tube((-.05,0,.0),(-.22,0,-.02),.055,'d9a27c',.03,n=6)
    q.tube((-.02,.05,.01),(.12,.12,.02),.018,'d9a27c',n=4)
    q.tube((-.04,-.05,.02),(.03,-.12,.09),.018,'d9a27c',n=4)
    if boei:
        lathe(q,-.34,.08,[(-.02,.03),(.03,.065),(.08,.03)],'e07f3f',7)


p, r = city_parts(), Random(5)
strand = [(x,geul_z.at(geul_z.bij(x),o)[1]) for x,o in ((-1.9,1.4),(-.4,2.4),(1.,1.3),(2.1,2.7),(3.2,1.5),(4.6,2.5),(5.4,1.2),(6.7,2.),(8.,1.1),(9.2,1.7))]
for i,(x,d) in enumerate(strand):
    z = grondvlak(x,d)
    if i%2 == 0:
        parasol(p,x,d,z-.03,('c8392c','2f6f8f','d9a441','3f8f6a','c9566a')[i//2],.42,.66,r.uniform(-.1,.1))
    for k in range(r.choice((1,2,2))):
        u, v = x+.42+.34*k, d-.18+r.uniform(-.12,.12)
        zonner(p,u,v,grondvlak(u,v)+.01,r.uniform(-.5,.9)+(pi if r.random() < .3 else 0.),r.choice(kleding))
for x,d,a in ((.2,-38.6,2.6),(1.5,-39.8,.2),(2.7,-39.,-.4),(4.5,-40.9,3.),(5.4,-40.2,.3),(7.2,-41.8,-.3),(-6.4,-40.2,-.5),(-7.3,-39.4,-.6),(12.6,-45.4,2.7)):
    zwemmer(p,x,d,a)
p.draw('Strandleven',0,0,0)


def rasterhek(p, punten, stap=1.1):
    """Posts and two wires."""
    weg = bd._walk(punten,stap)
    for i,(x,d,_,_) in enumerate(weg):
        z = grondvlak(x,d)
        p.vertical(x,d,z-.05,z+.32,.022,'Hout',n=5)
        if i:
            X, D, *_ = weg[i-1]
            for h in (.16,.28):
                p.tube((X,D,grondvlak(X,D)+h),(x,d,z+h),.005,'Zink',n=3)


p = city_parts()
rasterhek(p,[(-22.,-44.),(-12.,-50.6),(-3.,-57.),(3.,-60.8),(9.,-63.4)])
rasterhek(p,[(13.,-64.6),(22.,-67.),(30.,-69.)])
huis(p,-22.6,-11.6,grondvlak(-22.6,-11.6),-.5,2.6,1.9,.85,2,'Baksteen licht','Pannen oud','lijst',1.05,luiken='2f5a45',schouwen=2)   # the old hamlet on its mound
huis(p,-25.4,-10.4,grondvlak(-25.4,-10.4),.9,2.8,1.7,.6,1,'Baksteen donker','Pannen','lijst',1.1,fijn=1,schouwen=0)
huis(p,-19.8,-12.6,grondvlak(-19.8,-12.6),-.3,1.5,1.2,.55,1,'Wit','Pannen donker','lijst',.7,schouwen=1)
p.draw('Veur-Lent',0,0,0)


# --- Trees, reeds and flowers ---------------------------------------------------------------------------------------------

group('18  •  Bomen en gras')
lof = Batch([foliage('Blad '+h,h) for h in
             ('2f4a2a','40642f','587f38','759842','9db253','4f7048','7b9a55','9fb062','bcc27a','37603a','6a8b3f','a99a4e','c9ad5a')])
takken, tuin = city_parts(), Random(1473)
linde, populier, wilg, eik, meidoorn, riet = (0,1,2,3), (1,9,2,3), (5,6,7,8), (0,1,9,10), (2,3,4,7), (6,7,10,3,11,12)


def pluk(p, r, h, tint, n, blad=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+tuin.uniform(-.4,.4), tuin.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        end = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(end,1.08-blad)
        mid, t = base.lerp(end,.52)+up*.1*h*blad, side*r*blad*tuin.uniform(.2,.33)
        lof.face([base,mid-t,end,mid+t],tuin.choice(tint[1:] if u > .15 else tint[:2]))
        for _ in range(3):
            q = p.lerp(end,tuin.uniform(.35,1.05))
            e = q+(out*.3+side*tuin.choice((-.42,.42))+up*tuin.uniform(-.3,.24))*r*blad
            w = (e-q).cross(up).normalized()*r*blad*tuin.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*blad
            lof.face([q,m-w,e,m+w],tuin.choice(tint[1:] if u > -.1 else tint[:2]))


def boom(x, d, z, h, spread=1., tint=linde, twijgen=22, n=10, blad=.82):
    span = TreeSpan(x,d,z,lof,takken)
    takken.tube((x,d,z-.12),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(twijgen):
        t, a = (j+.5)/twijgen, 2.4*j+tuin.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            takken.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*tuin.uniform(.16,.2)*(18/twijgen)**.36
        pluk(xyz(*c),k*spread,k,tint,n,blad)
    span.finish()


def slanke(x, d, z, h):
    """A black poplar."""
    span = TreeSpan(x,d,z,lof,takken)
    takken.tube((x,d,z-.12),(x,d,z+.8*h),.02*h,'Bark',.004*h,5)
    for j in range(46):
        t, a = (j+.5)/46, 2.4*j
        w = h*.085*min(1.,3.4*(t+.08))*(1.08-t)**.55
        pluk(xyz(x+w*cos(a),d+w*sin(a),z+h*(.09+.85*t)),h*.066*(1.15-.6*t),h*.085,populier,7)
    span.finish()


def treurwilg(x, d, z, h, lean=0.):
    """A willow whose strands hang almost to the ground."""
    span = TreeSpan(x,d,z,lof,takken)
    X, D = x+lean*h*.5, d+.06*h
    takken.tube((x,d,z-.12),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(30):
        a, w = 2.4*j, h*.36*sqrt((j+.5)/30)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-1.*(w/h)**1.6)
        if j%2:
            takken.tube((X,D,z+.46*h),c,.012*h,'Bark',.004*h,4)
        pluk(xyz(*c),.12*h,.1*h,wilg,13,.8)
    for j in range(150):
        a, w = 2.4*j+tuin.uniform(-.2,.2), h*(.16+.31*sqrt(tuin.random()))
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.92-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tint = tuin.choice(wilg)
        for i in range(tuin.randint(5,10)):
            e = q-up*.056*h+out*tuin.uniform(-.004,.014)*h+side*tuin.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.03*h-up*.03*h
                lof.face([q,q.lerp(t,.5)-out*.01*h-side*.004*h,t,q.lerp(t,.5)+out*.01*h+side*.004*h],tint if i%3 else tuin.choice(wilg))
            q = e
    span.finish()


def struik(x, d, z, r, tint=None):
    span = TreeSpan(x,d,z,lof,takken)
    tint = tint or tuin.choice((linde,wilg,meidoorn))
    for j in range(13):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/13)
        pluk(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*tuin.uniform(.7,1.)),.42*r,.36*r,tint,11,.8)
    span.finish()


def gaaf(naam='Crown clusters'):
    """Hand over what has been planted so far."""
    global takken
    takken.draw(naam+' • takken',0,0,0)
    takken = city_parts()
    lof.flush(naam)['breeze'] = .34


bos = []                                  # the slope to the left of the bridge
for _ in range(1500):
    x, d = tuin.uniform(-8.6,4.6), tuin.uniform(12.6,20.6)
    if min((hypot(x-a,d-b) for a,b in bos),default=9.) > .8 and langs(x,d)[0] < -4.4 and strand_z.af(x,d) > 4. and abs(WEG.af(x,d)) > 1.9:
        bos.append((x,d))
for x,d in bos:
    boom(x,d,float(zuidland(x,d)),tuin.uniform(1.5,2.3),1.12,tuin.choice((linde,eik,eik,meidoorn)),13,8,.95)
gaaf()
for s,o,h,k in ((.35,5.,1.25,linde),(1.35,5.6,1.35,eik),(3.6,4.7,1.45,linde),(2.5,6.1,1.5,eik),(3.7,6.2,1.5,linde),(.3,6.4,1.3,meidoorn),(4.7,5.7,1.6,eik),(4.6,7.3,1.6,linde),(6.,5.6,1.2,meidoorn),(9.4,5.5,1.2,linde),
                (13.2,5.6,1.3,eik),(17.,5.5,1.2,linde),(5.4,9.2,1.6,eik),(8.6,9.5,1.4,linde),(12.6,9.4,1.5,linde),(16.4,9.4,1.4,eik),(20.8,9.5,1.5,linde),(1.4,9.6,1.7,eik),(2.1,11.,1.8,linde),(4.1,11.4,1.8,eik)):
    x, d = kade(s,o)
    boom(x,d,float(zuidland(x,d))-.03,h,1.1,k,16,9,.92)
for s in (6.9,9.7,12.4,15.6,18.6,21.8,25.4,28.6):
    x, d = kade(s,1.5)
    boom(x,d,KADE,1.12,.92,linde,16,8,.92)
for s,o,r in ((1.95,2.6,.24),(3.05,2.62,.26),(2.35,2.72,.2),(.12,3.05,.26),(1.02,3.1,.24),(3.62,3.6,.34),(4.2,4.6,.36),(-.1,4.4,.3),(1.75,4.9,.26),(3.3,5.2,.3),(5.3,4.9,.4),(1.85,3.3,.18)):
    x, d = kade(s,o)
    struik(x,d,float(zuidland(x,d))-.03,r)
gaaf()
for x,d,h,soort in ((14.2,-28.,3.2,'e'),(15.6,-29.2,3.6,'p'),(22.6,-33.2,3.,'e'),(24.2,-34.6,3.8,'p'),(-24.,-13.2,2.2,'e'),(-26.6,-12.6,2.6,'e'),(-21.,-10.2,2.,'e'),(-18.6,-13.8,2.1,'e'),(-28.,-9.6,3.2,'p'),(-29.4,-8.8,3.6,'p'),
                    (-13.6,-22.6,2.2,'w'),(-20.6,-19.4,2.4,'w'),(20.4,-40.4,2.6,'w')):
    z = grondvlak(x,d)
    slanke(x,d,z,h) if soort == 'p' else treurwilg(x,d,z,h) if soort == 'w' else boom(x,d,z,h,1.12,eik,24,11,.85)
for x,d,r in ((-6.6,-19.,.42),(-5.8,-19.6,.34),(5.,-24.2,.4),(6.1,-25.4,.5),(11.4,-29.2,.5),(-10.4,-23.4,.5),(-11.6,-24.2,.42),(-8.6,-13.4,.4),(12.6,-34.4,.46),(-1.7,-41.8,.3),(10.6,-37.2,.42),(18.8,-38.,.5),(.4,-29.8,.34)):
    struik(x,d,grondvlak(x,d)-.02,r)
gaaf()
for x,d,h,soort in ((-9.6,-51.4,3.9,'w'),(-14.6,-46.6,4.4,'w'),(-17.6,-45.8,6.2,'p'),(-19.4,-44.,6.6,'p'),(-21.4,-43.,6.2,'p'),(-13.2,-52.6,3.4,'e'),(12.8,-60.8,3.4,'w'),(16.6,-60.,4.4,'w'),(19.8,-61.8,6.2,'p'),(21.6,-62.8,6.6,'p'),(15.2,-63.8,3.6,'e'),(-24.,-41.6,5.4,'e'),(24.4,-62.4,5.,'e')):
    z = grondvlak(x,d)
    slanke(x,d,z,h) if soort == 'p' else treurwilg(x,d,z,h,.05) if soort == 'w' else boom(x,d,z,h,1.15,eik,40,14,.74)
for x,d,r in ((-12.,-49.2,.6),(-7.4,-52.8,.5),(11.,-61.6,.55),(14.2,-58.6,.6),(-16.4,-48.6,.7),(18.4,-60.2,.7),(9.6,-54.4,.36),(-5.2,-46.4,.4),(4.6,-60.6,.4)):
    struik(x,d,grondvlak(x,d)-.02,r)
gaaf()


def rietpol(x, d, z, h=.75, n=13):
    """A clump of reeds with brown heads."""
    for _ in range(n):
        a, b, k = x+tuin.uniform(-.3,.3), d+tuin.uniform(-.26,.26), h*tuin.uniform(.6,1.15)
        root = xyz(a,b,z-.08)
        buig, w = xyz(tuin.uniform(-.06,.2)*k,tuin.uniform(-.1,.1)*k,0), xyz(1,tuin.uniform(-.6,.6),0)*.022
        lof.face([root-w,root+w,root+up*k+buig],tuin.choice(riet[:4]))
        if tuin.random() < .4:
            top = root+up*(k+.1)+buig
            lof.face([top-w*.9,top+w*.9,top+up*.16+w*.4,top+up*.16-w*.4],tuin.choice((11,12)))


def halmen(x, d, h, n=7):
    """Tall grass."""
    z = grondvlak(x,d)
    for _ in range(n):
        a, b, k = x+tuin.uniform(-.16,.16), d+tuin.uniform(-.12,.12), h*tuin.uniform(.55,1.2)
        root, w = xyz(a,b,z-.03), xyz(1,tuin.uniform(-.7,.7),0)*.018
        lof.face([root-w,root+w,root+up*k+xyz(tuin.uniform(-.1,.12),0,0)],tuin.choice((1,2,3,4,10,11)))


def vrij(x, d):
    """Not on a path, not on the footbridge."""
    return all(bd._apart([q[:2] for q in weg[::3]],x,d)[0] > .55 for weg in PADEN) and abs(ZALIG.af(x,d)) > .6


for i in range(230):
    x = tuin.uniform(-24.,24.)
    lijn, sterk = (geul_n,1.) if tuin.random() < .72 else (geul_z,.8)
    if sin(1.3*x+.6) > -.35 and (lijn is geul_n or x < -6. or x > 11.):
        X, D, _ = lijn.at(lijn.bij(x),tuin.uniform(-.45,.4))
        if vrij(X,D):
            rietpol(X,D,max(WAAL,grondvlak(X,D)),sterk*tuin.uniform(.5,.85))
i = 0
while i < 2500:
    # Tall grass, thick near the water and in front, thinner on the island.
    x = tuin.uniform(-20.,20.)
    if tuin.random() < .84:
        o = tuin.choice((tuin.uniform(.9,3.),tuin.uniform(3.,10.),tuin.uniform(6.,19.),tuin.uniform(8.,19.)))
        x, d, _ = geul_n.at(geul_n.bij(x),o)
    else:
        x, d, _ = geul_z.at(geul_z.bij(x),tuin.uniform(4.5,12.))
        if waal_n.af(x,d) < 4.:
            continue
    i += 1
    if vrij(x,d):
        halmen(x,d,.24 if i%5 else .36,6)
lof.flush('Crown clusters • riet en gras')['breeze'] = .3
bloemen = Batch([foliage('Bloem '+h,h) for h in ('d9452f','f3c936','f8f1e2','8f6bb0','5d86c4','e88fb0')])
for i in range(560):
    x, o = tuin.uniform(-15.,15.), tuin.choice((tuin.uniform(.9,3.2),tuin.uniform(2.,14.),tuin.uniform(6.,18.)))
    x, d, _ = geul_n.at(geul_n.bij(x),o)
    if not vrij(x,d):
        continue
    tint = tuin.choice((3,3,5,2)) if o < 2.4 else tuin.choice((0,1,1,2,2,4))
    for _ in range(8):
        a, b = x+tuin.uniform(-.34,.34), d+tuin.uniform(-.24,.24)
        q, r = xyz(a,b,grondvlak(a,b)+tuin.uniform(.1,.27)), tuin.uniform(.026,.042)
        for k in range(3):
            c = pi*k/3
            bloemen.face([q+xyz(cos(c)*e*r,sin(c)*e*r,f*r) for e,f in ((-1,0),(0,-.7),(1,0),(0,.7))],tint)
bloemen.flush('Quayside planting • uiterwaard')['breeze'] = .2


# --- People, traffic and birds --------------------------------------------------------------------------------------------

group('19  •  Mensen en verkeer')
def fietser(p, x, d, z, turn, shirt, k=1.05):
    """Somebody on a bicycle."""
    q = Vak(p,x,d,z,turn,k)
    for u in (-.13,.13):
        q.tube((u,-.008,.09),(u,.008,.09),.09,'iron',n=12)
    for a,b in (((-.13,.09),(-.04,.22)),((-.04,.22),(.1,.23)),((-.02,.09),(.1,.23)),((.13,.09),(.09,.29))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.011,shirt,n=4)
    q.tube((-.05,0,.24),(.02,0,.41),.055,shirt,.065,n=6)
    q.tube((.01,0,.39),(.1,0,.3),.02,shirt,n=4)
    q.tube((-.05,0,.24),(.02,0,.11),.027,'293445',n=4)
    lathe(q,.03,0,[(.42,.02),(.46,.045),(.52,.043),(.55,.01)],lot.choice(('c1845a','49342a','c9a279')),7)


def visser(p, x, d, z, turn, jas):
    """An angler with a long rod, on a folding stool."""
    q = Vak(p,x,d,z,turn)
    q.vertical(0,0,0,.18,.05,'443b3a',n=6)
    q.tube((0,.03,.17),(.17,.03,.16),.028,'443b3a',n=4)
    q.vertical(0,0,.17,.34,.055,jas,.06,n=7)
    lathe(q,0,0,[(.34,.02),(.37,.043),(.42,.043),(.45,.055),(.47,.012)],'a98b5c',7)
    q.tube((.03,0,.26),(1.35,0,.78),.01,'Hout',.004,n=3)
    q.block(-.2,.12,.06,.14,.1,.12,'3f6a8f')


def bank(p, x, d, z, turn):
    q = Vak(p,x,d,z,turn)
    for u in (-.22,.22):
        q.block(u,0,.06,.04,.17,.16,'Gietijzer')
    q.block(0,0,.15,.6,.18,.03,'Vlonder')
    q.block(0,.1,.26,.6,.03,.13,'Vlonder')


def vogel(p, x, d, z, turn, k=1., lijf='f6f4ee', vleugel='9aa3aa', bek='e2a63a', hals=0.):
    """A gull at rest, or a swan or goose with a long neck."""
    q = Vak(p,x,d,z,turn,k)
    rings(q,[[(u+a*cos(j*pi/3),b*sin(j*pi/3),h) for j in range(6)] for u,a,b,h in ((0.,.05,.03,.0),(0.,.12,.055,.03),(-.01,.11,.055,.08),(-.03,.04,.025,.11))],lijf)
    q.tube((-.03,0,.08),(-.18,0,.07),.035,vleugel,.006,n=5)
    q.tube((.08,0,.05),(.12,0,.12+hals),.022,lijf,.018,n=5)
    lathe(q,.125,0,[(.1+hals,.012),(.13+hals,.028),(.16+hals,.024),(.18+hals,.006)],lijf,6)
    q.tube((.145,0,.14+hals),(.19,0,.125+hals),.011,bek,.003,n=4)


def meeuw(p, x, d, z, turn, k=1.):
    """A gull in the air."""
    q = Vak(p,x,d,z,turn,k)
    q.tube((-.13,0,0),(.12,0,.01),.03,'f6f4ee',.018,n=6)
    for s in (-1,1):
        for a,b,e,f in (((.05,.02,.02),(-.05,.02,.02),(-.04,.2,.09),(.06,.2,.09)),((.06,.2,.09),(-.04,.2,.09),(-.08,.42,.05),(-.03,.42,.05))):
            v = [(u,s*w,h) for u,w,h in (a,b,e,f)]
            q.face(v[::-s],'d9dee2')
            q.face(v[::s],'d9dee2')


def vierdaagse(q):
    """Day one, following the route away from town. Teams spread out on the closed roadway."""
    keuze = Random(1607)
    # Start each party with a colour bearer. The large gaps between teams
    # are deliberate so the cream handrails stay legible against the road.
    groepen = (
        (-24.,6,'348e96'), (-20.,7,'f3ba48'), (-15.7,6,'488aca'), (-12.,7,'b54939'),
        (-8.2,6,'217bc6'), (-4.5,8,'e77732'), (-.7,6,'3b96be'), (2.5,7,'247a61'),
        (6.4,8,'296ab3'), (10.3,6,'e87533'), (13.9,7,'3192bb'), (17.8,5,'dc4c3c'), (21.,6,'4289bf'))
    for i,(begin,n,kleur) in enumerate(groepen):
        for rij in range(n):
            for j in range(4):
                drager = rij == 0 and j == 1
                if not drager and keuze.random() < .24:
                    continue
                u = begin+rij*.427+keuze.uniform(-.09,.09)
                v = (j-1.5)*.319+keuze.uniform(-.054,.054)
                h = keuze.uniform(.336,.426)
                pas = keuze.choice((-1,1))*keuze.uniform(.032,.074)
                jas = keuze.choice((kleur,kleur,kleur,'f0efe5','313e56'))
                for s in (-1,1):
                    q.tube((u+s*pas,v+s*.036,DEK),(u,v+s*.026,DEK+h*.48),.021,'354052',n=4)
                q.vertical(u,v,DEK+h*.41,DEK+h*.81,.047,jas,.065,n=5)
                q.vertical(u-.016,v,DEK+h*.8,DEK+h,.041,keuze.choice(('bc8059','dba57a','795039')),n=5)
                q.vertical(u-.014,v,DEK+h*.94,DEK+h*1.05,.054,keuze.choice(('Wit','343137',kleur)),.032,n=5)
                if keuze.random()<.45:
                    q.block(u+.064,v,DEK+h*.63,.069,.103,.119,keuze.choice(('465253','cf6628','264569')))
                if drager:
                    q.tube((u,v-.04,DEK+h*.74),(u-.09,v-.064,DEK+.24),.021,jas,n=4)
                    q.tube((u-.06,v-.06,DEK+.18),(u-.1,v-.06,DEK+.99),.014,'Wit',n=4)
                    tricolour('Vaandel',*q.punt(u-.1,v-.06,DEK+.97),.59,
                              ('2065ab','fcfaf1',kleur) if i%3 else ('b3282d','f4f1ea','24458c'),.22)
                elif j == 0 and rij%2 == 1:
                    q.block(u-.029,v-.054,DEK+h*.68,.039,.019,.034,'Booglamp')
        if i in (4,6,8,10,11):
            lichten.append((q.punt(begin+.84,-.4,DEK+.92),20.))


r = Random(1589)
brug = Vak(None,*NOORD,0.,KOERS)
p = city_parts()
vierdaagse(Vak(p,*NOORD,0.,KOERS))
p.draw('Vierdaagse',0,0,0)
for a,o,m in ((.3,-.37,'e9e6df'),(.62,.37,'35557a')):
    x, d, u, v = oprit[int(a*len(oprit))]
    saloon('Auto',x-v*o,d+u*o,op_weg(x-v*o,d+u*o)+.012,.78,atan2(v,u)+(pi if o > 0 else 0.),m)

for s,o,m,k in ((6.2,.88,'35557a',0.),(9.,.88,'e9e6df',0.),(14.6,.88,'b8403a',pi),(19.4,.88,'3c3f45',0.),(26.,.88,'c9b48a',pi)):
    saloon('Auto',*kade(s,o),KADE+.018,.78,GEVEL+k,m)
strollers('Op de Waalbrug',14,[(*brug.punt(u,-1.13)[:2],DEK+.02,n) for u,n in ((-17.,2),(-9.4,1),(-4.8,2),(.4,1),(3.8,2),(7.6,3),(10.4,1),(14.2,2),(18.6,2),(21.8,1))],kleding,.34)
strollers('Op de Zaligebrug',15,[(*ZALIG.at(a*ZALIG.lengte)[:2],zalig_z(a*ZALIG.lengte)+.012,n) for a,n in ((.1,2),(.24,1),(.33,2),(.47,2),(.56,1),(.68,3),(.83,2),(.93,1))],kleding,.38)
wandel = [(*weg[int(a*(len(weg)-1))][:2],0.,n) for weg,rij_ in zip(PADEN,(((.06,2),(.14,1),(.22,3),(.31,2),(.45,2)),((.1,2),(.24,1),(.36,2)),((.3,2),(.8,3)),((.3,2),(.38,1),(.44,3),(.5,2),(.555,2),(.62,1),(.68,2)))) for a,n in rij_]
wandel += [(*geul_z.at(geul_z.bij(x),o)[:2],0.,n) for x,o,n in ((-2.6,.7,2),(-.9,.5,1),(1.6,.4,2),(2.6,.7,1),(3.9,.5,3),(6.1,.4,2),(7.4,.6,1),(8.8,2.6,2),(5.,3.4,2),(-7.,1.4,1),(12.4,1.2,2))]
wandel += [(-2.4,-55.8,0.,3),(3.4,-58.6,0.,2),(-5.4,-53.9,0.,2),(-1.5,-42.,0.,1),(6.4,-55.4,0.,2),(-12.6,-19.9,0.,2)]
strollers('In de uiterwaard',16,wandel,kleding,.39,ground=lambda x,d,z: grondvlak(x,d)+.035)
kuier = [(*kade(s,o),KADE+.005,n) for s,o,n in ((-3.1,.45,2),(-1.2,1.6,1),(.2,.4,2),(.9,1.32,2),(1.7,.42,1),(2.6,.4,3),(3.5,1.4,2),(4.3,.42,2),(5.1,1.4,2),(5.9,.4,1),(7.,1.34,3),(8.3,1.4,2),(10.3,1.36,2),(11.6,1.4,3),
                                               (13.4,1.36,1),(16.4,.4,2),(17.4,1.4,2),(18.,.42,2),(20.6,1.4,2),(22.8,.42,1),(23.6,1.38,2),(25.6,.42,2),(28.,1.38,2))]
strollers('Op de Waalkade',17,kuier,kleding,.36)
park = [(*kade(s,o),0.,n) for s,o,n in ((1.7,3.35,2),(3.15,3.4,2),(1.55,4.6,1),(3.4,4.2,2),(.1,3.7,1),(1.38,3.4,1),(4.4,6.2,2),(.6,7.2,2))]
strollers('In het Valkhofpark',18,park,kleding,.34,ground=lambda x,d,z: float(zuidland(x,d))+.01)
strollers('Op de Belvédère',19,[(*kade(.42,1.86),.52+2.62,2)],kleding,.32)

p = city_parts()
for u,k,m in ((-12.,0,'c9503f'),(-6.2,1,'3f6a8f'),(1.8,0,'e2ad55'),(5.4,1,'eff0ea'),(9.3,0,'5e7f63'),(13.4,0,'c9503f'),(17.4,1,'3f6a8f')):
    x, d, _ = brug.punt(u,1.13-.08*k)
    fietser(p,x,d,DEK+.02,KOERS+(pi if k else 0.),m)
for s,o,k,m in ((-.6,.8,0,'c9503f'),(1.3,1.05,1,'eff0ea'),(4.8,.72,0,'3f6a8f'),(12.2,1.02,1,'5e7f63'),(17.8,.76,0,'e2ad55')):
    fietser(p,*kade(s,o),KADE+.018,GEVEL+(pi if k else 0.),m)
for weg,a,k,m in ((3,.35,0,'3f6a8f'),(3,.47,0,'c9503f'),(3,.482,0,'e2ad55'),(3,.59,1,'eff0ea'),(3,.72,0,'5e7f63'),(0,.18,0,'c9503f'),(0,.38,1,'3f6a8f'),(1,.17,1,'e2ad55')):
    x, d, u, v = PADEN[weg][int(a*(len(PADEN[weg])-1))]
    o = -.14 if k else .14
    fietser(p,x-v*o,d+u*o,grondvlak(x-v*o,d+u*o)+.03,atan2(v,u)+(pi if k else 0.),m)
for x,o,turn,m in ((1.95,-2.3,2.1,'39506a'),(9.5,-2.,.6,'5e7f63'),(17.5,-2.2,2.4,'8d5f86'),(-16.,-1.9,1.9,'b7c3b0')):
    X, D, _ = waal_n.at(waal_n.bij(x),o)
    visser(p,X,D,WAAL+.36,turn,m)
for x,d,turn,m in ((-6.,-46.,1.9,'5e7f63'),(3.9,-51.2,1.1,'8d5f86')):
    visser(p,x,d,grondvlak(x,d),turn,m)
for x,d,turn in ((-3.6,-53.4,pi-.5),(4.6,-58.1,pi-.4),(-.9,-27.1,pi),(8.6,-30.9,pi-.5),(-6.9,-24.6,.6)):
    bank(p,x,d,grondvlak(x,d),turn)
for s in (.55,2.,3.):
    bank(p,*kade(s,1.34),KADE,GEVEL)
for i,s in enumerate((3.9,4.7,6.3,7.2,8.2)):
    x, d = kade(s,.38)
    parasol(p,x,d,KADE,('c8392c','2f6f8f','3f8f6a')[i%3],.26,.52)
    p.vertical(x+.08,d-.06,KADE,KADE+.16,.08,'Hout',n=8)
for i in range(15):                       # sheep on the grass in front
    x = -13.+1.55*i+r.uniform(-.6,.6)
    X, D, _ = geul_n.at(geul_n.bij(x),r.uniform(10.2,15.5))
    q = Vak(p,X,D,grondvlak(X,D),r.uniform(0,tau),r.uniform(.95,1.1))
    m, kop = r.choice(('efe8d8','e6dcc6','f4efe2')), r.choice(('2f2c2b','d8cbb4','4b4340'))
    rings(q,[[(u,b*cos(j*pi/4),.25+c*sin(j*pi/4)) for j in range(8)] for u,b,c in ((-.24,.05,.06),(-.19,.12,.11),(0.,.15,.13),(.15,.12,.115),(.21,.05,.06))],m)
    for u,v in ((-.13,.06),(-.13,-.06),(.12,.06),(.12,-.06)):
        q.tube((u,v,.18),(u,v,.0),.02,kop,n=4)
    laag = i%3 != 1
    q.tube((.19,0,.29),(.32,0,.1 if laag else .4),.055,kop,.035,6)
for x,d,turn,k in ((-4.9,-39.8,.4,1.55),(-5.7,-40.5,.7,1.5),(12.4,-48.6,2.8,1.55),(13.2,-48.2,2.6,1.45)):
    vogel(p,x,d,WAAL-.01,turn,k,'f6f4ee','f6f4ee','e07f3f',.16)
for i in range(9):
    x, d = 5.6+1.5*r.random()+.3*i, -56.2-2.6*r.random()
    if vrij(x,d):
        vogel(p,x-14.,d+4.6,grondvlak(x-14.,d+4.6)+.05,r.uniform(0,tau),1.2,'8b7f73','5d564f','e07f3f',.1)
for i in range(13):
    k = KRIBBEN[i%5]
    X, D, _ = waal_n.at(waal_n.bij(k)+r.uniform(-.25,.25),r.uniform(-3.,-.6))
    vogel(p,X,D,WAAL+.42,r.uniform(0,tau),1.25)
for x,d,z,turn in ((1.2,-14.6,1.6,.5),(2.6,-15.4,2.1,.7),(-3.6,-24.,1.5,2.6),(6.8,-20.6,1.9,.2),(-6.4,-36.,1.4,.9),(11.8,-22.4,2.2,2.8)):
    meeuw(p,x,d,z,turn,1.25)
p.draw('Fietsers, vissers en vogels',0,0,0)
for x,d,z,w in vlaggen:
    tricolour('Vlag',x,d,z,w,('b3282d','f4f1ea','24458c'),.22)


# --- Light ----------------------------------------------------------------------------------------------------------------

group('20  •  Licht')
def lantaarn(p, x, d, z, h=1.05, watt=0.):
    """A lamp post with a lantern on top."""
    p.vertical(x,d,z-.06,z+.14,.045,'Gietijzer',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.019,'Gietijzer',n=5)
    lathe(p,x,d,[(z+h,.032),(z+h+.12,.058)],'opal',4,pi/4)
    lathe(p,x,d,[(z+h+.12,.074),(z+h+.18,.012)],'Gietijzer',4,pi/4)
    if watt:
        lichten.append(((x,d,z+h-.08),watt))


p = city_parts()
for i,s in enumerate(np.arange(-2.6,34.,2.45)):
    lantaarn(p,*kade(s,.34),KADE,1.05,54. if s < 6. or i%2 else 0.)
for weg,delen in ((3,(.31,.37,.43,.49,.55,.61,.67,.73)),(0,(.05,.17,.29,.41,.55)),(1,(.12,.26,.4))):
    for i,a in enumerate(delen):
        x, d, u, v = PADEN[weg][int(a*(len(PADEN[weg])-1))]
        lantaarn(p,x-v*.62,d+u*.62,grondvlak(x-v*.62,d+u*.62),1.1,48. if weg == 3 or i%2 == 0 else 0.)
for s,o in ((1.45,3.25),(3.5,3.9),(4.9,6.4),(7.2,5.7),(11.6,5.7),(16.2,5.7),(21.,5.7),(9.6,9.6),(15.,9.6),(1.,8.9)):
    x, d = kade(s,o)
    lantaarn(p,x,d,float(zuidland(x,d)),1.05,50.)
p.draw('Lantaarns',0,0,0)
for (x,d,z),watt in lichten:
    lamp('Lantaarn',xyz(x,d,z),watt,.1,'ffc47c').visible_glossy = False
for s in (-2.6,2.3,7.2,12.1,19.4,24.3,31.6):      # lights that are only there to be mirrored in the river, hardly before dusk
    ob = lamp('Weerschijn',xyz(*kade(s,.34),KADE+1.),1.,.1,'ffc47c')
    ob.visible_diffuse = ob.visible_camera = False
    for f,m in moments:
        key(ob.data,'energy',dict(day=0.,evening=3.,dusk=34.,night=48.,dawn=3.)[m],f)


def schijnwerper(van, naar, watt, maat=.3, tint='ffcf98'):
    lamp('Schijnwerper',xyz(*van),watt,maat,tint,xyz(*naar)).visible_glossy = False


for u,v,U,watt in ((1.2,-1.6,5.2,150.),(1.2,1.6,5.2,110.),(8.,-1.7,9.4,120.),(11.6,-1.7,10.4,120.),(18.4,-1.6,14.4,150.),(18.4,1.6,14.4,110.)):
    schijnwerper(brug.punt(u,v,.35),brug.punt(U,0.,boven(U/SPAN)),watt,.3,'ffe2b4')
hoek = lambda s, o, z: (*kade(s,o),z)
for van,naar,watt in ((hoek(-.25,1.1,-.35),hoek(.5,2.15,1.9),60.),(hoek(1.25,1.2,-.3),hoek(.5,2.15,2.2),60.),(hoek(1.75,3.2,1.75),hoek(2.42,4.05,2.7),40.),(hoek(3.15,3.2,1.75),hoek(2.42,4.05,2.8),40.),
                      (hoek(1.25,3.3,1.7),hoek(.95,4.05,2.3),22.),(hoek(2.6,1.3,-.35),hoek(2.4,2.,.6),24.)):
    schijnwerper(van,naar,watt)
for van,naar,watt in (((8.,11.4,3.),(8.75,14.5,5.6),170.),((10.6,12.4,3.2),(8.9,14.6,6.4),150.),((6.2,13.2,2.4),(7.4,16.,3.6),120.),((8.75,13.4,5.),(8.75,14.5,6.6),40.)):
    schijnwerper(van,naar,watt,.5)
