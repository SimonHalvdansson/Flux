"""Arnhem. St Eusebius's and the John Frost Bridge, seen from above the floodplain south of the Nederrijn.

The eye hovers over Stadsblokken and Meinerswijk, south-west of the old town, and looks north-east, at 35 degrees. The
churches point east, so the tower shows its west side and the nave its south side, and St Walburga's follows to the right of
it. The axis of the bridge runs at about 16 degrees. From here one sees it at a slant, nearly 40 degrees to the right of the
picture's middle, and it is pulled in from there, as the Nelson Mandela Bridge, the Blue Waves and the station with its two
office towers are from the left. Nothing changes sides. In front lies the summer dike between the old clay pits, with the
small harbour of the houseboats at the foot of the bridge. Behind the town the wooded edge of the Veluwe rises, with the white
house of Sonsbeek and the mill on the left and the purple heath of the Posbank farther off on the right.
The bearings are from memory. Drawn without photographs: the details of towers, houses and ships, the spires of St Walburga's,
the town gate, the provincial house and the works in the east are assumptions.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 11.5, 190., 2.4
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from civic import lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

lot, lens = Random(1233), bd.Lens()
RIJN, KADE, WEI, DEK = -.7, 0., -.38, .95                       # water, quay, meadow and roadway
OOST = radians(35.)                                            # the east, along the axis of the churches
SPAN, HART = 13.9, .74                                         # the arch between its piers, half the distance of the ribs
KOERS = radians(-59.)                                          # over the bridge, away from the town
PIJLER = 4.92, -6.36                                           # the northern pier, just off the quay
KERK, SCHAAL = (-4.1,.3), 1.05                                 # the middle of the tower, and the size of the church
ZON = -6.8                                                     # the place of the low sun

for name,tone,shade in (
        ('Tufsteen','dbd0b6','b6a98a'), ('Tuf licht','ebe2cd','cdc0a2'), ('Tuf donker','a89b7e','857960'), ('Hardsteen','b9b6ac','8f8c82'),
        ('Brugstaal','c9cecb','a5aca9'), ('Brugstaal donker','a2aaa8','7f8886'), ('Marron','7c3531','5c2624'), ('Beton','c8c3b6','a19b8d'),
        ('Beton wit','ece9df','cdc9bc'), ('Asfalt','6d6d6e','58585a'), ('Fietspad','a4584a','86463b'), ('Stoep','c6bdae','a0978a'),
        ('Klinkers','a77b65','805d4c'), ('Schelpen','e6d8b6','c6b48e'), ('Wit','f3efe4','d9d3c5'), ('Crème','eadfc6','cdbf9f'),
        ('Stuc','f0e8d6','d6cbb3'), ('Hout','9a7a55','6d5237'), ('Vlonder','a98a63','7c6244'),
        ('Blauwe golf','2f77c4','225c9f'), ('Witte golf','f3f3ee','d9dad6'), ('Zand','dcc596','b59c6c'), ('Riet','b49a68','8d754a'), ('Wilgenbast','8b7a66','62533f'), ('Gras','7c9a4c','5f7d3c')):
    surface(name,tone,.8,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade in (('Baksteen','ab5d44','7f402d'), ('Baksteen donker','7f4538','592f27'), ('Baksteen licht','c08a68','976246'), ('Baksteen bruin','90664b','664734'),
                        ('Baksteen geel','cfb286','a88c5c'), ('Kaaimuur','857d72','5b544c')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade in (('Leien','5f6b78','414c58'), ('Lood','8a959a','677277')):
    city_bond(surface(name,tone,.6,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
for name,tone,shade in (('Pannen','b9583a','873d2a'), ('Pannen donker','8a4a39','613227'), ('Pannen zwart','575860','3a3c43'), ('Pannen oud','a5664b','734436')):
    city_pantiles(name,tone,shade,rib=.13,course=.1)
for name,tone,rough,metal in (
        ('Gietijzer','2c3536',.45,.35), ('Rubber','26282b',.8,0.), ('Zink','9aa3a8',.45,.2), ('Goud','f0bd55',.3,.7), ('Donker','2f2c2b',.9,0.),
        ('Galmgat','3d4048',.8,0.), ('Schip zwart','2b2e33',.45,.05), ('Schip rood','8f2f28',.45,.05), ('Schip blauw','2b4b70',.45,.05),
        ('Schip groen','2f5a45',.45,.05), ('Schip grijs','6f7b84',.45,.05), ('Schip wit','f4f3ee',.4,.03), ('Rood','c8392c',.5,0.),
        ('Antraciet','3c4249',.5,.1), ('Patina','7fae9c',.5,.2), ('Zeil','fbf3e0',.7,0.), ('Haag','4f6f3a',.9,0.), ('Stationsdak','eef0ee',.35,.1)):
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
gloed('Glas','ffcf94','9fb6bf',day=.02,evening=.2,dusk=.6,night=.8,dawn=.2)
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
    """A smooth line through (x, d) points. Shores have the land on its left."""
    def __init__(self, punten, stap=.5):
        weg = np.array(bd._walk(punten,stap))
        self.p, self.t = weg[:,:2], weg[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lengte = float(self.s[-1])

    def at(self, s, o=0.):
        """The point o metres to the left after s metres, and the course there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def bij(self, x):
        """How far along the line it reaches x."""
        k = np.argsort(self.p[:,0])
        return float(np.interp(x,self.p[k,0],self.s[k]))

    def af(self, x, d, ook=False):
        """The distance from the line, positive on its left. ook adds how far along it that is."""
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


# --- Lie of the land ------------------------------------------------------------------------------------------------------

group('09  •  Nederrijn')
KADELIJN = Oever([(-48.,9.),(-36.,3.6),(-26.,-1.4),(-18.,-4.7),(-11.,-6.5),(-4.5,-7.),(.5,-6.6),(4.6,-5.1),(9.,-2.6),(15.,1.1),(23.,6.),(33.,11.6),(48.,19.5)])
ZUIDOEVER = Oever([(48.,5.),(34.,-4.6),(24.,-11.6),(17.,-16.6),(12.7,-19.4),(6.,-22.2),(0.,-23.4),(-6.,-23.3),(-12.,-21.8),(-20.,-18.4),(-30.,-12.6),(-48.,-2.)])
HAVEN = Oever([(1.,-23.4),(2.8,-25.8),(6.,-27.7),(10.,-28.),(14.8,-26.4),(20.4,-22.8),(26.6,-18.6)])                                  # the small harbour, along its middle
DIJK = Oever([(4.4,-82.),(3.9,-72.),(2.4,-64.),(1.1,-57.),(1.8,-50.6),(4.3,-45.),(4.4,-39.6),(1.,-35.8),(-4.5,-33.2),(-10.,-30.4),(-17.,-26.4),(-26.,-20.6),(-42.,-11.)])
OPRIT = Oever([(3.17,-3.45),(2.84,-2.5),(2.78,-1.2),(2.95,.6),(3.3,2.8),(3.85,5.6),(4.5,8.6),(5.6,13.)],.3)                              # the ramp of the bridge into the town
MANDELA = Oever([(-34.,-28.),(-28.6,-18.2),(-24.,-10.),(-20.9,-4.2),(-19.,.2),(-18.1,4.4),(-18.2,8.6),(-19.2,12.6)],.4)                # the other bridge, landing at the far left
STRAAT = Oever([(-17.6,8.1),(-16.2,7.3),(-13.6,5.9),(-11.4,5.),(-9.3,4.4),(-7.4,4.2),(-5.9,4.6),(-4.6,5.6)],.4)                          # behind the blue square
PLASSEN = (((-8.5,-57.4,4.4,2.3),(-4.7,-59.,2.7,1.5),(-12.6,-55.2,3.6,1.8)), ((9.6,-48.4,3.4,1.6),(12.9,-46.4,3.2,1.6),(6.9,-49.8,1.7,.9)),
           ((-15.,-34.6,3.8,1.5),(-10.7,-36.5,2.9,1.2),(-20.,-32.,4.2,1.6)))                                                                      # pools in the old clay pits

stad = bd.City('Arnhem',1233,near=12.,far=104.,top=.428,level=.5,turn=.5,shrink=.4,cell=(7.,5.8),storey=.4,pitch=.32,street=.46,haze=(.03,.4),paint=66.,start=-1.)
stad.hill(-20.,28.,11.,1.1,10.5)
stad.hill(-9.6,21.,5.5,1.25,5.)                                  # the station stands on the foot of the moraine


def kade(s, o):
    """The point s metres up the river from the middle of the church and o metres behind the edge of the quay, and the course there."""
    return KADELIJN.at(KADELIJN.bij(KERK[0])+s,o)


GOLVEN = -10.2, -1.35                      # the blue square along the quay, from and to
GOLF_O = 3.2, 10.2                         # and its depth behind the edge
S0 = KADELIJN.bij(KERK[0])


def binnenstad(x, d):
    """The ground of the town: level behind the quay, then half a metre up to the churches."""
    o = KADELIJN.af(x,d)
    hoog = np.vectorize(stad.ground)(x,d)
    z = KADE+(hoog-KADE)*glad((o-4.)/4.6)
    return float(z) if np.ndim(z) == 0 else z


def plas(x, d):
    """How far a point lies inside one of the pools, negative on the land."""
    diep = np.full(np.shape(x),-99.)
    for deel in PLASSEN:
        som = sum(np.exp(2.2*(1-np.sqrt(((x-a)/r)**2+((d-b)/q)**2))) for a,b,r,q in deel)
        diep = np.maximum(diep,np.log(som)/2.2*1.7)
    return diep+.16*np.sin(1.7*x+.8*d)+.1*np.sin(.9*x-2.3*d)


def haven(x, d):
    af, mee = HAVEN.af(x,d,True)
    return np.interp(mee,(0.,2.6,5.5),(1.1,1.5,2.15))-np.abs(af)


def uiterwaard(x, d):
    """The height of the floodplain, also under water."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    a, (ver, _) = ZUIDOEVER.af(x,d), DIJK.af(x,d,True)
    rivier = np.interp(a,(-3.,-1.,0.,.5,1.3,2.6),(-1.9,-1.4,RIJN,-.58,-.47,WEI))
    kuil = np.interp(np.maximum(plas(x,d),haven(x,d)),(-1.6,-.7,0.,.6,1.4),(WEI,-.52,RIJN,-1.05,-1.4))
    z = np.minimum(rivier,kuil)
    z = z+np.clip((z+.62)*5.,0.,1.)*(.05*np.sin(.8*x+.45*d)+.03*np.sin(1.9*x-1.2*d))
    z = np.maximum(z,-.02-.44*glad((np.abs(ver)-.46)/1.3)-np.where(np.abs(ver) > 1.7,9.,0.))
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


def in_beeld(x, d, ruim=2.):
    """Within the widest view of all tabs."""
    return np.abs(x) < np.vectorize(lens.reach)(d)+ruim


def bodem(name, haze=None):
    """Meadow, bare ground and paving in one material. The attributes say what lies on a point and how wet it is."""
    g = bd._Graph(surface(name,'8ea556',.88))
    kaal, nat, droog, steen = (g.node('Attribute',attribute_name=k).outputs['Fac'] for k in ('Zand','Nat','Droog','Steen'))
    deel = lambda ruis, laag, hoog, a=0., b=1.: g.node('MapRange',ruis,laag,hoog,a,b).outputs[0]
    groen = g.blend(deel(g.noise(.8,4.),.34,.68),color('6f8f3f'),color('9ab257'))
    groen = g.blend(g.math('MULTIPLY',deel(g.noise(.42,3.),.46,.68,0.,.8),droog),groen,color('c9b867'))
    groen = g.blend(deel(g.noise(7.5,3.),.5,.75,0.,.3),groen,color('4f6e35'))
    zand = g.blend(deel(g.noise(2.6,4.),.35,.68),color('b79f70'),color('d9c591'))
    zand = g.blend(nat,zand,color('7d6c4c'))
    groen = g.blend(steen,groen,g.blend(deel(g.noise(3.4,4.),.35,.65),color('8f7868'),color('ab9786')))
    rand = deel(g.math('MULTIPLY_ADD',g.noise(3.2,5.),.7,g.math('SUBTRACT',kaal,.35)),.42,.58)
    g.set(g.bs.inputs['Base Color'],g.blend(rand,groen,zand))
    bobbel = g.node('Bump')
    bobbel.inputs['Strength'].default_value, bobbel.inputs['Distance'].default_value = .2,.02
    g.nt.links.new(g.noise(11.,3.),bobbel.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bobbel.outputs[0])
    if haze:
        bd._fade(material(name),haze,.1)
    return name


bodem('Uiterwaard')
bodem('Stadsgrond',(8.,0.,34.,.08))
ob, x, d, z = terrein('Shore',*rooster(np.arange(-34.,34.1,.34),np.arange(-76.,-1.,.34)),uiterwaard,lambda x,d,z: (z > RIJN-.35)&in_beeld(x,d,6.)&(ZUIDOEVER.af(x,d) > -1.),'Uiterwaard')
nat = np.maximum(plas(x,d),haven(x,d))
kenmerk(ob,Zand=np.maximum(1-glad((ZUIDOEVER.af(x,d)-.5)/.9),1-glad((-nat-.15)/.55)),Nat=1-glad((z-RIJN-.02)/.09),
        Droog=.35+.65*glad((np.abs(DIJK.af(x,d))-.4)/3.),Steen=np.zeros(len(x)))


def in_stad(x, d):
    """Where the streets of the kit begin."""
    o, mee = KADELIJN.af(x,d,True)
    voor = 11.5 if -17.4 < mee-S0 < 1.2 else 4.4 if mee-S0 < 0. else 6.9
    return o > voor and abs(OPRIT.af(x,d)) > 1.5 and abs(MANDELA.af(x,d)) > 1.6 and abs(STRAAT.af(x,d)) > .8


ob, x, d, z = terrein('Bank',*rooster(np.arange(-46.,46.1,.46),np.arange(-6.,30.,.46)),
                      lambda x,d: binnenstad(x,d)-np.where(np.vectorize(in_stad)(x,d),.012,0.)-.012,
                      lambda x,d,z: (KADELIJN.af(x,d) > 2.7)&((KADELIJN.af(x,d) < 15.)|(np.minimum(np.abs(MANDELA.af(x,d)),np.abs(OPRIT.af(x,d))) < 5.))&in_beeld(x,d),'Stadsgrond')
kenmerk(ob,Zand=np.zeros(len(x)),Nat=np.zeros(len(x)),Droog=np.full(len(x),.3),Steen=np.ones(len(x)))


def golf(x, d):
    h = np.sin(.7*x+.9*d)+.6*np.sin(.35*x-1.1*d)
    return .010*np.cos(1.3*x-1.1*d+h)+.006*np.sin(2.9*x+2.3*d+.8*h)+.004*np.sin(2.3*x-6.2*d)


VAART = []                                # moving ships: bow, course, length, half width and strength of the wake


def schuim(x, d):
    """Foam along the bow waves and behind the stern of the ships under way."""
    f = np.zeros(x.shape)
    for X,D,a,L,b,kracht in VAART:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        na = np.maximum(e-L,0.)
        # Two diverging ridges, a smaller trailing wave, and a broken stripe
        # of prop wash. Make the ridges wider than a single water-grid sample.
        r = np.maximum(e,0.)
        rand = t-b-.18*r
        boeg = np.exp(-(rand/(.185+.017*r))**2)+.46*np.exp(-((rand+.49)/(.13+.02*r))**2)
        boeg *= np.exp(-r/(2.6+.55*L))*(e > 0)
        hek = np.exp(-(t/(.82*b+.056*na))**2)*np.exp(-na/(2.+.55*L))*(e > .97*L)
        f = np.maximum(f,kracht*np.maximum(boeg,hek))
    return f


def water_leggen():
    """The river, the harbour and the pools at one level."""
    X, D = rooster(np.arange(-46.,46.1,.3),np.arange(-66.,18.,.3))
    diep = lambda x, d: np.maximum(np.maximum(plas(x,d),haven(x,d)),np.minimum(-KADELIJN.af(x,d),-ZUIDOEVER.af(x,d)))
    ob, x, d, z = terrein('Nederrijn',X,D,lambda x,d: RIJN+golf(x,d)*np.where(d < -29.,.35,1.),lambda x,d,z: (diep(x,d) > -.5)&in_beeld(x,d),'Fjord')
    u = x*np.vectorize(lens.scale)(d)
    ondiep = np.where(np.maximum(plas(x,d),haven(x,d)) > -.5,-np.maximum(plas(x,d),haven(x,d)),ZUIDOEVER.af(x,d))
    licht = lambda plek: np.exp(-((u-plek)/(.8+.035*np.maximum(0.,-d)))**2)*np.clip((d+66.)/40.,0.,1.)
    kenmerk(ob,Ondiep=np.clip(.72*np.exp(ondiep/.75),0.,.78),Schuim=schuim(x,d),Avond=licht(ZON),Ochtend=licht(-ZON))


g = bd._Graph(material('Fjord'))
g.nt.nodes['Bump'].inputs['Distance'].default_value = .024
g.bs.inputs['Roughness'].default_value = .085
verloop = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
verloop.elements[0].color, verloop.elements[1].color = color('1f4956'), color('589398')
merk = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
korrel = lambda maat, laag, hoog: g.node('MapRange',g.noise(1.,2.6,maat),laag,hoog).outputs[0]
g.set(g.bs.inputs['Base Color'],g.blend(merk('Ondiep'),g.bs.inputs['Base Color'].links[0].from_socket,color('9c9468')))
pad = g.math('ADD',g.math('MULTIPLY',merk('Avond'),g.daily(dict(day=0.,evening=.7,dusk=.08,night=0.,dawn=0.))),
             g.math('MULTIPLY',merk('Ochtend'),g.daily(dict(day=0.,evening=0.,dusk=0.,night=0.,dawn=.5))))
g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',pad,korrel((1.4,4.,1.),.52,.7)))
g.bs.inputs['Emission Color'].default_value = color('ffc98a')
wit = g.node('BsdfDiffuse',color('eef6f5'))
g.nt.links.new(g.node('MixShader',g.math('MULTIPLY',merk('Schuim'),korrel((4.2,4.2,1.),.29,.61)),g.bs.outputs[0],wit.outputs[0]).outputs[0],
               g.nt.nodes['Material Output'].inputs['Surface'])
bd._fade(material('Fjord'),(6.,0.,34.,.14),.15)


# --- The John Frost Bridge ------------------------------------------------------------------------------------------------

group('10  •  John Frostbrug')
PANELEN, PIJL = 14, 2.75                   # hangers and the rise of the arch above the girders
LANDHOOFD, ZUIDEIND = -3.4, 44.


def boog(q):
    """A slender arch in straight pieces on either side of the road. It stands on deep girders, which do the work."""
    m = 'Brugstaal'
    us = [SPAN*i/PANELEN for i in range(PANELEN+1)]
    hs = [DEK+.1+PIJL*(1-(2*i/PANELEN-1)**2) for i in range(PANELEN+1)]
    for v in (-HART,HART):
        ringen = []
        for i,(u,h) in enumerate(zip(us,hs)):
            a, b = max(0,i-1), min(PANELEN,i+1)
            t = Vector((us[b]-us[a],0,hs[b]-hs[a])).normalized()
            n = Vector((-t.z,0,t.x))*.115
            ringen.append([(u+n.x*k,v+.075*s,h+n.z*k) for k,s in ((-1,-1),(-1,1),(1,1),(1,-1))])
        rings(q,ringen,m)
        # A cap and the recessed dark lower flange outline the old steel ribs.
        for a,b in zip(ringen,ringen[1:]):
            for i,j,w,colour in ((0,1,.205,'Brugstaal donker'),(2,3,.2,m)):
                ends = [(p[i][0],v,p[i][2]) for p in (a,b)]
                balk(q,*ends,w,.036,colour)
        for u,h in zip(us[1:-1],hs[1:-1]):
            q.block(u,v,(DEK+h-.1)/2+.02,.045,.075,h-DEK-.14,m)
            q.block(u,v,DEK+.19,.105,.148,.13,'Brugstaal donker')
            q.block(u,v,h-.146,.11,.14,.11,m)
        for i in range(2*PANELEN+1):       # lamps along the top
            u = SPAN*i/PANELEN/2
            h = float(np.interp(u,us,hs))+.115
            lathe(q,u,v,[(h,.023),(h+.05,.042),(h+.1,.012)],'Booglamp',6)
    for i in range(2,PANELEN-1):           # portals and wind bracing
        a, b = (us[i],hs[i]), (us[i+1],hs[i+1])
        q.block(a[0],0,a[1],.09,2*HART-.15,.11,m)
        if i < PANELEN-2:
            for s in (-1,1):
                balk(q,(a[0]+.05,-s*(HART-.09),a[1]+.012*s),(b[0]-.05,s*(HART-.09),b[1]+.012*s),.05,.05,m,(0,0,1))


def rijweg(q, u0, u1):
    """The deck: girders, road, and a path outside them on both sides with maroon railings."""
    mid, lang = (u0+u1)/2, u1-u0
    q.block(mid,0,DEK-.05,lang,2*HART-.14,.1,'Asfalt')
    n = round(lang/.62)
    for i in range(n):
        q.block(u0+(i+.5)*lang/n,0,DEK+.004,.3,.03,.012,'Wit')
    for s in (-1,1):
        q.block(mid,s*HART,DEK-.16,lang,.13,.5,'Brugstaal')
        q.block(mid,s*HART,DEK+.105,lang,.2,.035,'Brugstaal')
        q.block(mid,s*(HART+.29),DEK-.03,lang,.44,.08,'Fietspad' if s < 0 else 'Stoep')
        q.block(mid,s*(HART+.53),DEK-.05,lang,.04,.16,'Brugstaal')
        for t in (.12,.25):
            q.block(mid,s*(HART+.53),DEK+t,lang,.018,.018,'Marron')
        n = round(lang/.42)
        for i in range(n):
            q.block(u0+(i+.5)*lang/n,s*(HART+.53),DEK+.14,.018,.016,.21,'Marron')
    n = round(lang/1.)
    for i in range(n):
        q.block(u0+(i+.5)*lang/n,0,DEK-.17,.07,2*HART+.98,.1,'Brugstaal donker')


def pijler(q, u, z0, z1, a, b, m='Beton'):
    """An elliptical river pier with a cap, a along the bridge and b across it."""
    ovaal = lambda k, z: [(u+a*k*cos(tau*i/20),b*k*sin(tau*i/20),z) for i in range(20)]
    rings(q,[ovaal(1.12,z0),ovaal(1.06,RIJN+.02),ovaal(1.,RIJN+.1),ovaal(.94,z1-.1)],m)
    rings(q,[ovaal(1.03,z1-.1),ovaal(1.03,z1)],'Hardsteen')


p = city_parts()
q = Vak(p,*PIJLER,0.,KOERS)
boog(q)
rijweg(q,LANDHOOFD,ZUIDEIND)
for u in (0.,SPAN):
    pijler(q,u,-1.9,DEK-.5,.52,1.5)
    for v in (-HART,HART):
        q.block(u,v,DEK-.43,.34,.26,.14,'Marron')
for i in range(8):
    # The southern approach strides over the floodplain on pairs of round columns.
    u = SPAN+3.1+3.3*i
    for v in (-.62,.62):
        q.vertical(u,v,-1.6,DEK-.42,.17,'Beton',.15,n=12)
    q.block(u,0,DEK-.41,.4,1.9,.12,'Beton')
q.block(LANDHOOFD-.12,0,.17,.3,2*HART+1.12,1.48,'Beton')
p.draw('John Frostbrug',0,0,0)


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


# --- Quay -----------------------------------------------------------------------------------------------------------------

group('11  •  Rijnkade')
p, z_, w_, b_ = (city_parts() for _ in range(4))
ss = np.arange(-44.,46.,.8)
for a,b in zip(ss,ss[1:]):
    rand_ = lambda o, z: [(*kade(s,o)[:2],z) for s in (a,b)]
    voet, kop = rand_(0.,-1.5), rand_(0.,KADE-.08)
    p.face([*voet,*kop[::-1]],'Kaaimuur')
    for (o0,z0),(o1,z1) in zip(((-.05,KADE-.08),(-.05,KADE+.02),(.25,KADE+.02),(.25,KADE-.03)),((-.05,KADE+.02),(.25,KADE+.02),(.25,KADE-.03),(.25,KADE-.03))):
        if (o0,z0) != (o1,z1):
            p.face([*rand_(o0,z0),*rand_(o1,z1)[::-1]],'Hardsteen')
    p.face([*rand_(-.05,KADE-.08)[::-1],*rand_(0.,KADE-.08)],'Hardsteen')
    z_.face([*rand_(.25,KADE),*rand_(1.75,KADE)[::-1]],'Klinkers')
    w_.face([*rand_(1.75,KADE-.02),*rand_(2.5,KADE-.02)[::-1]],'Asfalt')
    b_.face([*rand_(2.5,KADE),*rand_(3.2,KADE)[::-1]],'Stoep')
p.draw('Rijnkade • muur',0,0,0)
z_.draw('Quay coping',0,0,0)
w_.draw('Road bed',0,0,0)
b_.draw('Towpath',0,0,0)


# --- Church of St Eusebius ------------------------------------------------------------------------------------------------

group('12  •  Eusebiuskerk')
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


def spits(w, h, n=4):
    """Outline of a pointed window, w wide and h high."""
    z = h-.866*w
    lijn = [(-w/2+w*cos(pi/3*i/n),z+w*sin(pi/3*i/n)) for i in range(n+1)]
    return [(-w/2,0.),(w/2,0.),*lijn,*[(-u,v) for u,v in lijn[-2::-1]]]


def galm(f, u, y, z, w, h, m='Galmgat', rand=None, stijlen=0):
    """A pointed opening with a stone border and mullions."""
    if rand:
        f.face([(u+a,y-.012,z+b) for a,b in spits(w+.09,h+.07)],rand)
    f.face([(u+a,y-.024,z+b) for a,b in spits(w,h)],m)
    for i in range(stijlen):
        c = u+((i+1)/(stijlen+1)-.47)*w     # not exactly on a quarter, the baker needs the glass
        vlak(f,c-.014,c+.014,z,z+h-.62*w,y-.034,rand or 'Hardsteen')


def pinakel(q, u, v, z0, z1, w, m='Tuf licht'):
    """A square shaft with a slim pyramid on it."""
    k = z0+.45*(z1-z0)
    q.block(u,v,(z0+k)/2,w,w,k-z0,m)
    lathe(q,u,v,[(k,.86*w),(k+.03,.86*w),(z1,.008)],m,4,pi/4)


def borstwering(f, u0, u1, y, z, h=.16, m='Tuf licht', stap=.12):
    """An openwork balustrade."""
    n = max(2,round((u1-u0)/stap))
    for i in range(n+1):
        f.block(u0+(u1-u0)*i/n,y,z+.45*h,.03,.035,.9*h,m)
    f.block((u0+u1)/2,y,z+h,u1-u0+.04,.05,.035,m)


def eusebiustoren(q):
    """Two square storeys with buttresses, the tall octagon of 1964 in two tiers, a low tent roof and the glass balconies."""
    m, licht, b = 'Tufsteen', 'Tuf licht', .56
    q.block(0,0,.85,2*b,2*b,2.9,m)
    q.block(0,0,3.35,2*b-.06,2*b-.06,2.1,m)
    for h,k in ((.2,.1),(2.28,.12),(4.38,.14)):
        q.block(0,0,h,2*b+k,2*b+k,.07,licht)
    for f,span,uit,k in zijden(q,2*b,2*b):
        if k == 3:                              # the west side with the portal and its window
            galm(f,0,-uit-.03,-.02,.34,.62,'Donker',licht)
            galm(f,0,-uit,.78,.46,1.32,'Kerkraam',licht,3)
        else:
            galm(f,0,-uit,.4,.46,1.7,'Tuf donker',licht,3)
        for u in (-.17,.17):                    # belfry storey
            galm(f,u,-uit+.03,2.5,.2,1.66,'Tuf donker',licht,1)
            for i in range(4):
                f.block(u,-uit+.005,3.05+.17*i,.17,.02,.1,'Galmgat')
        for u in (-b+.09,b-.09):                # pairs of buttresses at the corners
            f.block(u,-uit-.09,.75,.17,.2,2.7,m)
            f.block(u,-uit-.075,2.12,.19,.19,.05,licht)
            f.block(u,-uit-.045,3.,.14,.15,1.8,m)
            f.block(u,-uit-.045,3.9,.16,.17,.05,licht)
            lathe(f,u,-uit-.045,[(3.92,.1),(4.22,.012)],licht,4,pi/4)
        borstwering(f,-b+.1,b-.1,-uit-.02,4.41,.17,licht)
    for s in (-1,1):
        for t in (-1,1):                        # corner turrets, like small towers themselves
            u, v = s*(b-.02), t*(b-.02)
            lathe(q,u,v,[(3.8,.15),(4.98,.14)],m,8,pi/8)
            lathe(q,u,v,[(4.96,.17),(5.02,.17),(5.62,.012)],licht,8,pi/8)
            for k in range(4):
                g_ = Vak(q,u,v,0,k*pi/2)
                galm(g_,0,-.135,4.5,.09,.36,'Tuf donker',None)
    lathe(q,-b-.02,-b-.02,[(-.6,.17),(3.8,.155)],m,8,pi/8)             # stair turret on the south-western corner
    for i in range(6):
        g_ = Vak(q,-b-.02,-b-.02,0,-pi/4)
        g_.block(0,-.158,.5+.55*i,.035,.02,.11,'Galmgat')
    for z0,z1,r0,r1,w,h,top in ((4.4,6.12,.5,.47,.19,1.3,6.62), (6.12,7.16,.37,.345,.14,.74,7.52)):
        lathe(q,0,0,[(z0,r0),(z1,r1)],m,8,pi/8)
        lathe(q,0,0,[(z1-.04,r1+.05),(z1+.03,r1+.065)],licht,8,pi/8)
        for k in range(8):
            f = Vak(q,0,0,0,k*pi/4)
            if cos(f.hoek) > -.35:
                galm(f,0,-r0*cos(pi/8)-.002,z0+.24,w,h,'Galmgat',licht,1)
            a = k*pi/4+pi/8
            q.vertical((r0+.03)*cos(a),(r0+.03)*sin(a),z0,z1+.12,.042,licht,.036,n=4)      # ribs that end in pinnacles
            q.vertical((r0+.03)*cos(a),(r0+.03)*sin(a),z1+.12,top,.05,licht,.005,n=4)
    lathe(q,0,0,[(7.18,.36),(7.24,.37),(7.36,.21),(7.56,.1),(7.86,.022)],'Lood',8,pi/8)
    lathe(q,0,0,[(7.84,.02),(7.89,.045),(7.94,.015)],'Goud',7)
    q.vertical(0,0,7.92,8.14,.011,'Goud',n=4)
    q.block(.03,0,8.08,.13,.014,.05,'Goud')
    for s in (-1,1):                            # one balcony to the west, one to the east, at 60 m
        q.block(s*.6,0,5.1,.36,.34,.025,'Antraciet')
        q.block(s*.775,0,5.2,.012,.34,.19,'Glas')
        for t in (-1,1):
            q.block(s*.6,t*.165,5.2,.35,.012,.19,'Glas')
        q.block(s*.5,0,5.32,.1,.2,.42,'Glas')


def eusebiuskerk(p, x, d, z):
    """The church with +u to the east and its south side towards the viewer. Four bays, a transept and a choir of two."""
    q = Vak(p,x,d,z,OOST,SCHAAL)
    m, licht, dak = 'Tufsteen', 'Tuf licht', 'Leien'
    eusebiustoren(q)
    breed, hart, goot, hoog, nok = 1.2, .47, 1.1, 2.06, 2.88
    vak, west, dwars, koor = .52, -.5, 2.64, 3.58
    apsis = koor+2*vak
    def beuk(u0, u1):
        """Aisles and high walls between two points of the axis."""
        c, l = (u0+u1)/2, u1-u0
        q.block(c,0,.25,l,2*breed,1.7,m)
        for s in (-1,1):
            q.face([(u0,s*(breed+.05),goot-.02),(u1,s*(breed+.05),goot-.02),(u1,s*hart,goot+.34),(u0,s*hart,goot+.34)][::-s],dak)
            q.block(c,s*(breed+.03),goot-.02,l,.1,.07,licht)
    beuk(west,dwars)
    beuk(dwars+.94,apsis)
    q.block((.5+dwars)/2,0,1.5,dwars-.5,2*hart,1.12,m)
    q.block((dwars+apsis)/2,0,1.5,apsis-dwars,2*hart,1.12,m)
    for u0,u1 in ((.5,apsis),):                 # the high roof
        for s in (-1,1):
            q.face([(u0,s*(hart+.06),hoog-.03),(u1,s*(hart+.06),hoog-.03),(u1,0,nok),(u0,0,nok)][::-s],dak)
            q.block((u0+u1)/2,s*(hart+.02),hoog-.03,u1-u0,.1,.07,licht)
        q.tube((u0,0,nok+.01),(u1,0,nok+.01),.022,'Lood',n=5)
    vensters = [west+.28,west+.8]+[.56+vak*(i+.5) for i in range(4)]+[koor+vak*(i+.5) for i in range(2)]
    for u in vensters:
        galm(q,u,-breed,.16,.3,.78,'Kerkraam',licht,2)
        f = Vak(q,u,0,0)
        borstwering(f,-vak/2+.05,vak/2-.05,-breed-.06,goot+.02,.11,licht,.1)
        if u > .5:
            galm(q,u,-hart,goot+.4,.27,.48,'Kerkraam',licht,1)
    for u in [.56+vak*i for i in range(5)]+[koor+vak*i for i in range(3)]+[west,west+.53]:      # buttresses, pinnacles and flying arches
        q.block(u,-breed-.1,.28,.09,.22,1.76,m)
        q.block(u,-breed-.09,1.16,.11,.2,.05,licht)
        pinakel(q,u,-breed-.07,1.18,1.86,.1)
        if u > .5:
            balk(q,(u,-breed-.03,1.36),(u,-hart-.01,1.83),.06,.07,licht,(1,0,0))
            balk(q,(u,-breed-.03,1.2),(u,-hart-.01,1.58),.05,.05,m,(1,0,0))
    c = dwars+.47                               # transept
    for s in (-1,1):
        f = Vak(q,c,0,0,0. if s < 0 else pi)
        f.block(0,-.72,.72,.94,1.44,2.64,m)
        for t in (-1,1):
            f.face([(t*.52,-1.46,hoog-.05),(t*.52,0,hoog-.05),(0,0,nok),(0,-1.46,nok)][::t],dak)
        f.face([(-.47,-1.44,hoog),(.47,-1.44,hoog),(0,-1.44,nok)],m)
        galm(f,0,-1.44,.66,.54,1.42,'Kerkraam',licht,3)
        galm(f,0,-1.45,-.02,.26,.46,'Donker',licht)
        galm(f,0,-1.44,2.2,.13,.34,'Tuf donker',licht)
        for t in (-1,1):
            f.block(t*.45,-1.5,.66,.12,.17,2.52,m)
            pinakel(f,t*.45,-1.5,1.92,2.66,.12)
            f.tube((t*.5,-1.45,hoog),(0,-1.45,nok+.05),.032,licht,n=4)
    hoeken = [-pi/2+pi*i/5 for i in range(6)]   # the apse, five sides of an octagon more or less
    k = Vak(q,apsis,0,0)
    for a,b in zip(hoeken,hoeken[1:]):
        r = hart+.02
        A, B = (r*cos(a),r*sin(a)), (r*cos(b),r*sin(b))
        k.face([(*A,-.6),(*B,-.6),(*B,hoog),(*A,hoog)],m)
        R = 1.14
        k.face([(R*A[0],R*A[1],hoog-.03),(R*B[0],R*B[1],hoog-.03),(0,0,nok)],dak)
        f = Vak(k,0,0,0,(a+b)/2+pi/2)
        galm(f,0,-r*cos(pi/10),.62,.2,1.2,'Kerkraam',licht,1)
        f.block(0,-r*cos(pi/10),hoog-.04,2*r*sin(pi/10)+.03,.08,.07,licht)
    for a in hoeken[1:-1]:
        r = hart+.1
        f = Vak(k,0,0,0,a+pi/2)
        f.block(0,-r,.62,.09,.2,2.44,m)
        pinakel(f,0,-r+.02,1.86,2.42,.1)


p = city_parts()
eusebiuskerk(p,*KERK,.35)
p.draw('Eusebiuskerk',0,0,0)
as_ = lambda u, v=0.: (KERK[0]+cos(OOST)*u-sin(OOST)*v,KERK[1]+sin(OOST)*u+cos(OOST)*v)
stad.reserve(*as_(2.6),7.4,4.,OOST)


# --- Houses ---------------------------------------------------------------------------------------------------------------

group('13  •  Rijnkade en Markt')
muren = ('Baksteen','Baksteen licht','Baksteen bruin','Baksteen','Stuc','Baksteen donker','Baksteen geel','Baksteen')
daken = ('Pannen','Pannen donker','Pannen zwart','Pannen','Pannen oud','Pannen donker')
doek = ('c8392c','2f6f8f','3f8f6a','d9a441','35506b')


def raam(f, u, y, z, w, h, lijst='Wit', fijn=1, glas=None):
    """A window in the wall v = y. fijn = 2 adds a sill and sash bars."""
    k = .028
    vlak(f,u-w/2-k,u+w/2+k,z-k,z+h+k,y-.012,lijst)
    vlak(f,u-w/2,u+w/2,z,z+h,y-.021,glas or lot.choice(ruiten))
    if fijn > 1:
        f.block(u,y-.04,z-.045,w+.12,.07,.03,lijst)
        vlak(f,u+.04*w-.011,u+.04*w+.011,z,z+h,y-.028,lijst)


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


def pui(f, y, span, h, kleur, uit=.5):
    """The glass front of a cafe under its awning."""
    n = max(2,round(span/.52))
    vlak(f,-span/2+.05,span/2-.05,.05,h,y-.012,'Antraciet')
    for i in range(n):
        a = (i-n/2)*(span-.1)/n
        vlak(f,a+.03,a+(span-.1)/n-.03,.1,h-.05,y-.021,('honey','amber','honey','cool')[lot.randrange(4)])
    luifel(f,0,y-.02,h+.02,span-.1,uit,kleur)


def voordeur(f, u, y, h, w=.26):
    f.block(u,y-.05,.03,w+.14,.14,.06,'Hardsteen')
    vlak(f,u-w/2-.03,u+w/2+.03,.06,h*1.3+.03,y-.012,'Wit')
    vlak(f,u-w/2,u+w/2,.06,h,y-.021,lot.choice(('2f4a3c','5a2f28','27384e','3c3a38','7a2f2b')))
    vlak(f,u-w/2,u+w/2,h+.03,h*1.3,y-.021,'honey')


def huis(p, x, d, z, turn, w, l, h, lagen, muur, dak, stijl='lijst', rise=None, *, lijst='Wit', fijn=2, cafe=None, kapellen=0, schouwen=1, band=None, diep=.6):
    """A brick house of the years of reconstruction, w x l on plan and h to the eaves. Its front looks towards -v.
    stijl: lijst has the ridge along the street, schild a hipped roof, punt a plain gable to the front. cafe is the colour of an awning."""
    q = Vak(p,x,d,z,turn)
    s, b = h/lagen, l/2
    q.block(0,0,(h-diep)/2,w,l,h+diep,muur)
    for f,span,uit,k in zijden(q,w,l):
        n = max(1,round(span/(.84*s)))
        t, deur = span/n, lot.randrange(n)
        f.block(0,-uit,.05,span+.03,.05,.1,'Hardsteen')
        for j in range(lagen):
            if band and j:
                f.block(0,-uit,(j-.02)*s,span+.03,.03,.045,band)
            if cafe and j == 0 and k in (0,1,3):
                pui(f,-uit,span,.84*s,cafe,.46 if k == 0 else .3)
                continue
            for i in range(n):
                u = (i+.5)*t-span/2
                if k == j == 0 and i == deur:
                    voordeur(f,u,-uit,.62*s)
                elif k%2 == 0 or lot.random() < .7:
                    raam(f,u,-uit,(j+.26)*s,min(.56*t,.46*s),.54*s,lijst,fijn if k == 0 else 1)
    k = 0.
    if stijl == 'punt':
        rise = rise or .62*w
        zadel(q,0,.03,w,l-.12,h,rise,dak,None,.04)
        for y,dik in ((-b,.12),(b-.1,.1)):
            polygon(q,[(-w/2,h),(w/2,h),(w/2,h+.05),(0,h+rise+.05),(-w/2,h+.05)],y,dik,muur)
        for t in (-1,1):
            q.tube((t*w/2,-b+.05,h+.06),(0,-b+.05,h+rise+.07),.035,lijst,n=4)
        for u,v in ((-.17*w,.16),(.17*w,.16),(0,.52)):
            raam(q,u,-b,h+v*rise,.26*s,.4*s,lijst,fijn)
    elif stijl == 'lijst':
        rise = rise or .38*l
        k = 2*rise/l
        zadel(q,0,0,l,w,h,rise,dak,muur,.07,pi/2)
        for f,span,uit,j in zijden(q,w,l):
            if j%2 and rise > .55:
                raam(f,0,-uit,h+.12*rise,.3*s,.42*s,lijst)
    else:
        rise = rise or .34*min(w,l)
        k = rise/(.85*min(w/2,l/2))
        schilddak(q,w,l,h,rise,dak)
    q.block(0,0,h-.03,w+.07,l+.07,.07,lijst)
    for i in range(schouwen):
        schouw(q,(.3 if i else -.34)*w*lot.uniform(.85,1.1),lot.uniform(.02,.2)*l,h+.1,h+rise*(.75 if k else 1.)+lot.uniform(.1,.3)*s)
    for i in range(kapellen if k else 0):
        dakkapel(q,((i+.5)/kapellen-.5)*.84*w,-b,.18*b,h,k,min(.62*s,.42,.7*w/kapellen),min(.5*s,.34),muur,'Zink')
    return q


def flat(p, x, d, z, turn, w, l, lagen, muur, gevel='Wit', s=.43, tuin=True):
    """A block of flats with glazed balconies and a roof that is lived on."""
    q = Vak(p,x,d,z,turn)
    h = lagen*s+.06
    q.block(0,0,(h-.6)/2,w,l,h+.6,muur)
    for f,span,uit,k in zijden(q,w,l):
        n = max(2,round(span/.62))
        t = span/n
        for j in range(lagen):
            z0 = j*s
            for i in range(n):
                u = (i+.5)*t-span/2
                if j == 0:
                    vlak(f,u-.42*t,u+.42*t,.06,.8*s,-uit-.014,('honey','smoke','amber','cool')[lot.randrange(4)])
                elif k == 0 and (i+j//3)%3 < 2:
                    vlak(f,u-.44*t,u+.44*t,z0+.06,z0+.86*s,-uit-.014,lot.choice(ruiten))
                    f.block(u,-uit-.09,z0+.015,t-.03,.18,.035,gevel)
                    vlak(f,u-.46*t,u+.46*t,z0+.035,z0+.18,-uit-.182,'Glas')
                else:
                    raam(f,u,-uit,z0+.24*s,.46*t,.54*s,gevel)
        f.block(0,-uit-.01,h-.02,span+.03,.05,.14,gevel)
    for s_,(a,b,c,e) in ((1,(0,l/2-.03,w,.06)),(1,(w/2-.03,0,.06,l-.12)),(1,(-w/2+.03,0,.06,l-.12))):
        q.block(a,b,h+.05,c,e,.12,gevel)
    q.block(0,0,h+.006,w-.13,l-.13,.014,'Haag' if tuin else 'Beton')
    q.block(.18*w,.12*l,h+.16,.34*w,.42*l,.32,'Antraciet')
    vlak(q,.18*w-.14*w,.18*w+.14*w,h+.05,h+.27,.12*l-.21*l-.008,'honey')
    q.block(.18*w,.12*l,h+.335,.38*w,.48*l,.03,gevel)
    for i in range(3):
        q.block((-.36+.13*i)*w,.16*l,h+.06,.09*w,.3*l,.02,'27384e')
    return q


def rij(p, s, o, breedtes, seed, l=(2.1,2.4), h=(1.2,1.6), stijlen=('lijst','lijst','schild','punt'), fijn=2, cafe=0., eerste=()):
    """Houses side by side along the river, their fronts o metres behind the edge of the quay."""
    r, vorige = Random(seed), (None,None,None)
    for i,w in enumerate(breedtes):
        e, k = r.uniform(*l), r.uniform(*h)
        kleur = r.choice([m for m in muren if m != vorige[0]]), r.choice([m for m in daken if m != vorige[1]]), r.choice([m for m in stijlen if m != 'punt' or vorige[2] != 'punt'])
        kleur = vorige = eerste[i] if i < len(eerste) else kleur
        x, d, a = kade(s+w/2,o+e/2+r.uniform(-.05,.06))
        huis(p,x,d,KADE if o < 4. else binnenstad(x,d),a,w,e,k,max(2,round(k/.5)),*kleur,lijst='Hardsteen' if kleur[0] == 'Stuc' else r.choice(('Wit','Wit','Crème')),fijn=fijn,
             kapellen=r.choice((1,2,2)) if kleur[2] == 'lijst' else 0,schouwen=r.choice((1,1,2)),cafe=r.choice(doek) if r.random() < cafe else None,
             band=r.choice((None,None,'Crème')))
        s += w


def provinciehuis(p, x, d, z, turn):
    """The seat of the province of 1954: stone frames filled with brick round a court, and a copper roof."""
    q = Vak(p,x,d,z,turn)
    w, l, h, s = 2.2, 1.9, 1.34, .42
    q.block(0,0,(h-.6)/2,w,l,h+.6,'Baksteen geel')
    for f,span,uit,k in zijden(q,w,l):
        n = max(4,round(span/.27))
        t = span/n
        for i in range(n+1):
            f.block(i*t-span/2,-uit-.012,h/2,.05,.06,h,'Tuf licht')
        for j,(z0,hoog) in enumerate(((.05,.3),(.42,.5),(1.,.24))):
            f.block(0,-uit-.01,z0+hoog+.045,span+.04,.055,.05,'Tuf licht')
            for i in range(n):
                vlak(f,(i+.5)*t-span/2-.075,(i+.5)*t-span/2+.075,z0,z0+hoog,-uit-.012,'honey' if j == 1 and lot.random() < .5 else lot.choice(ruiten))
        if k == 0:
            f.block(0,-uit-.1,.3,.34,.2,.62,'Tuf licht')
            vlak(f,-.1,.1,.02,.46,-uit-.204,'Donker')
            f.tube((0,-uit-.15,.64),(0,-uit-.32,1.06),.012,'Wit',n=4)
            vlaggen.append((*f.punt(0,-uit-.32,1.06),.34,('2a4f9e','f2c230','2a2a2c')))
    schilddak(q,w,l,h+.02,.36,'Patina',.09)


def sabelspoort(p, x, d, z, turn):
    """The town gate that is left of the walls: a brick house over the archway between two round towers."""
    q = Vak(p,x,d,z,turn)
    q.block(0,.1,.35,.74,.72,1.9,'Baksteen donker')
    zadel(q,0,.1,.74,.74,1.3,.46,'Pannen zwart','Baksteen donker',.05)
    galm(q,0,-.262,-.02,.3,.62,'Donker','Tuf licht')
    for u in (-.14,.14):
        raam(q,u,-.262,.82,.11,.22,'Tuf licht')
    raam(q,0,-.262,1.36,.1,.16,'Tuf licht')
    for s in (-1,1):
        lathe(q,s*.47,-.2,[(-.6,.25),(.1,.24),(1.18,.22)],'Baksteen donker',14)
        lathe(q,s*.47,-.2,[(.66,.245),(.7,.245)],'Tuf licht',14)
        lathe(q,s*.47,-.2,[(1.16,.27),(1.22,.27),(1.78,.012)],'Leien',14)
        for a in (-.7,0.,.7):
            f = Vak(q,s*.47,-.2,0,a)
            f.block(0,-.226,.94,.05,.03,.15,'Galmgat')


def walburgis(p, x, d, z, turn):
    """The oldest church of the town, sober and of brick. Its two western towers do not match."""
    q = Vak(p,x,d,z,turn)
    m, licht, dak = 'Baksteen', 'Tuf licht', 'Leien'
    for v,b,h,top,ring_ in ((-.44,.29,2.62,.86,3),(.44,.28,2.36,.5,2)):     # the southern and the northern tower
        t = Vak(q,0,v,0)
        t.block(0,0,(h-.6)/2,2*b,2*b,h+.6,m)
        for i in range(1,ring_+1):
            t.block(0,0,i*h/ring_-.02,2*b+.06,2*b+.06,.05,licht)
        for f,span,uit,k in zijden(t,2*b,2*b):
            for i in range(ring_):
                for u in (-.12,.12):
                    galm(f,u,-uit,(i+.22)*h/ring_,.12,.56*h/ring_,'Galmgat' if i == ring_-1 else 'Tuf donker',licht if i == ring_-1 else None)
        if v < 0:
            lathe(t,0,0,[(h,.44),(h+.03,.44),(h+top,.012)],dak,4,pi/4)
        else:                                   # four small gables round the foot of the other spire
            lathe(t,0,0,[(h,.3),(h+.2,.28),(h+top+.5,.012)],dak,8,pi/8)
            for k in range(4):
                f = Vak(t,0,0,0,k*pi/2)
                polygon(f,[(-b,h),(b,h),(0,h+.36)],-b,.06,m)
        t.vertical(0,0,h+(top if v < 0 else top+.5)-.03,h+(top if v < 0 else top+.5)+.2,.01,'Goud',n=4)
    l, breed, hart = 3., .84, .4
    u0 = .28+l/2
    q.block(u0,0,.1,l,2*breed,1.4,m)
    q.block(u0,0,.9,l,2*hart,1.,m)
    for s in (-1,1):
        q.face([(.28,s*(breed+.05),.78),(.28+l,s*(breed+.05),.78),(.28+l,s*hart,1.12),(.28,s*hart,1.12)][::-s],dak)
        q.face([(.28,s*(hart+.05),1.37),(.28+l,s*(hart+.05),1.37),(.28+l,0,2.),(.28,0,2.)][::-s],dak)
    for i in range(6):
        u = .28+(i+.5)*l/6
        galm(q,u,-breed,.14,.2,.54,'Kerkraam',licht,1)
        galm(q,u,-hart,1.14,.15,.2,'Kerkraam',licht)
        q.block(u-l/12,-breed-.05,.2,.07,.12,1.2,m)
    k = Vak(q,.28+l,0,0)
    hoeken = [-pi/2+pi*i/5 for i in range(6)]
    for a,b in zip(hoeken,hoeken[1:]):
        A, B = (hart*cos(a),hart*sin(a)), (hart*cos(b),hart*sin(b))
        k.face([(*A,-.6),(*B,-.6),(*B,1.4),(*A,1.4)],m)
        k.face([(1.14*A[0],1.14*A[1],1.37),(1.14*B[0],1.14*B[1],1.37),(0,0,2.)],dak)
        f = Vak(k,0,0,0,(a+b)/2+pi/2)
        galm(f,0,-hart*cos(pi/10),.3,.14,.86,'Kerkraam',licht)
    q.block(-.26,0,.24,.2,.5,.7,m)
    zadel(q,-.26,0,.5,.24,.59,.3,dak,m,.04,pi/2)


def viaduct(p, vlakken, streep, lijn, s0, s1, hoogte, dicht=True, half=HART):
    """A road between two paths on a concrete structure. hoogte is the level of the road after s metres.
    dicht gives it walls down to the ground, otherwise it is a beam."""
    n = max(2,round((s1-s0)/.45))
    ss = np.linspace(s0,s1,n+1)
    breed = ((-half-.53,-half-.03,'Stoep',.02),(-half-.03,half+.03,'Asfalt',0.),(half+.03,half+.53,'Fietspad',.02))
    def punt(s, o, z=0.):
        x, d, _ = lijn.at(s,o)
        return x, d, hoogte(s)+z
    for i,(a,b) in enumerate(zip(ss,ss[1:])):
        for o0,o1,m,z in breed:
            vlakken.face([punt(a,o0,z),punt(b,o0,z),punt(b,o1,z),punt(a,o1,z)][::-1],m)
        for t in (-1,1):
            o = t*(half+.55)
            voet = [binnenstad(*punt(s,o)[:2])-.2 if dicht else hoogte(s)-.36 for s in (a,b)]
            p.face([(*punt(a,o)[:2],voet[0]),(*punt(b,o)[:2],voet[1]),punt(b,o,.02),punt(a,o,.02)][::-t],'Beton' if dicht else 'Beton wit')
            p.face([punt(a,o,.02),punt(b,o,.02),punt(b,o-t*.05,.02),punt(a,o-t*.05,.02)][::-t],'Beton')
            for h in (.14,.26):
                p.tube(punt(a,o-t*.02,h),punt(b,o-t*.02,h),.012,'Marron' if lijn is OPRIT else 'Zink',n=4)
            if i%2 == 0:
                x, d, _ = punt(a,o-t*.02)
                p.vertical(x,d,hoogte(a),hoogte(a)+.27,.012,'Marron' if lijn is OPRIT else 'Zink',n=4)
            if dicht and hoogte(a)-voet[0] > .62 and i%3 == 1:                    # openings below the road
                x, d, c = lijn.at((a+b)/2,t*(half+.55))
                f = Vak(p,x,d,0.,c+(0. if t < 0 else pi))
                vlak(f,-.28,.28,voet[0]+.2,hoogte(a)-.22,-.012,'Donker')
        if i%2 == 0:
            streep.face([punt(a,-.015,.012),punt(b,-.015,.012),punt(b,.015,.012),punt(a,.015,.012)][::-1],'Wit')


def op_oprit(s):
    """Height of the road on the ramp of the John Frost Bridge."""
    return DEK-(DEK-.52)*float(glad(s/11.5))


LAND = MANDELA.bij(-20.4)                  # where the other bridge reaches the quay
VOET = binnenstad(*MANDELA.at(MANDELA.lengte)[:2])+.03


def op_mandela(s):
    return 1.3-(1.3-VOET)*float(glad((s-LAND-1.)/(MANDELA.lengte-LAND-1.4)))


def golfvlak(s, o):
    """The rolling pavement of the car park, well above the ground of the town."""
    x, d, _ = kade(s,o)
    t = (o-GOLF_O[0])/(GOLF_O[1]-GOLF_O[0])
    rand = min(1.,4.*t,5.*(1-t),(s-GOLVEN[0])*1.1,(GOLVEN[1]-s)*1.1)
    bult = .5+.5*sin(1.12*s+.62*o+.4)*cos(.36*s-.9*o)
    return x, d, binnenstad(x,d)+.05+.5*max(0.,rand)*bult


def blauwe_golven(p):
    """A thousand cars could park on this work of art of 1977: blue and white bands that roll over low hills."""
    n, m = 15, 60
    ss = np.linspace(*GOLVEN,m+1)
    def grens(k, s):
        zwaai = .3*sin(1.05*s+.5*k)+.15*sin(2.3*s-.4*k)
        return GOLF_O[0]+(GOLF_O[1]-GOLF_O[0])*(k/n)+zwaai*min(1.,1.8*k/n,1.8*(1-k/n))
    for k in range(n):
        for a,b in zip(ss,ss[1:]):
            for i in range(3):
                o = [[grens(k,s)+(grens(k+1,s)-grens(k,s))*(i+e)/3 for s in (a,b)] for e in (0,1)]
                p.face([golfvlak(a,o[0][0]),golfvlak(b,o[0][1]),golfvlak(b,o[1][1]),golfvlak(a,o[1][0])],('Blauwe golf','Witte golf')[k%2])


def trolley(p, x, d, z, a, k=1.):
    """An articulated trolleybus. Its poles lean back from the roof."""
    q = Vak(p,x,d,z,a,k)
    for u,l in ((.66,1.3),(-.7,1.12)):
        q.block(u,0,.28,l,.36,.36,'f1f0ea')
        q.block(u,0,.14,l+.006,.367,.09,'2b7fa8')
        q.block(u,0,.36,l+.006,.367,.15,'smoke')
        q.block(u,0,.475,l-.12,.29,.05,'c9cfd0')
        n = round(l/.19)
        for i in range(n):
            for t in (-1,1):
                f = Vak(q,u+((i+.5)/n-.5)*(l-.1),0,0,0. if t < 0 else pi)
                vlak(f,-.065,.065,.3,.42,-.188,('honey','honey','amber')[i%3])
    q.block(-.06,0,.28,.18,.32,.32,'3b4148')
    q.block(1.312,0,.35,.012,.3,.17,'smoke')
    for t in (-1,1):
        q.block(1.316,t*.12,.16,.012,.06,.04,'opal')
        q.block(-1.264,t*.13,.2,.012,.05,.06,'b43020')
        for u in (1.02,.26,-.42,-1.02):
            q.tube((u,t*.13,.075),(u,t*.186,.075),.075,'Rubber',n=8)
        q.tube((-.35,t*.05,.49),(-1.3,t*.1,.86),.01,'Rubber',n=3)


p = city_parts()
blauwe_golven(p)
p.draw('Gravel',0,0,0)
p, r_, w_ = city_parts(), city_parts(), city_parts()
for a,b in zip(np.arange(GOLVEN[0],GOLVEN[1]-.4,.5),np.arange(GOLVEN[0]+.5,GOLVEN[1]+.1,.5)):       # the kerb round it
    for o,t in ((GOLF_O[0]-.02,1),(GOLF_O[1]+.02,-1)):
        A, B = (golfvlak(q,min(max(o,GOLF_O[0]),GOLF_O[1])) for q in (a,b))
        p.face([(*A[:2],A[2]-.4),(*B[:2],B[2]-.4),(*B[:2],B[2]+.01),(*A[:2],A[2]+.01)][::t],'Hardsteen')
viaduct(p,r_,w_,MANDELA,0.,LAND+3.7,op_mandela,False)                           # it crosses the road on the quay
viaduct(p,r_,w_,MANDELA,LAND+3.7,MANDELA.lengte,op_mandela)
x, d, a = MANDELA.at(LAND+3.62)
z = op_mandela(LAND+3.62)-.02
Vak(p,x,d,0.,a).block(0,0,z/2-.2,.18,2*HART+1.08,z+.4,'Beton')
for s in (LAND-1.6,LAND-8.,LAND-14.4,LAND-20.8):                                  # its piers
    x, d, a = MANDELA.at(s)
    pijler(Vak(p,x,d,0.,a),0.,-1.9,op_mandela(s)-.34,.26,1.05,'Beton wit')
viaduct(p,r_,w_,OPRIT,0.,OPRIT.lengte-.2,op_oprit)
p.draw('Opritten',0,0,0)
r_.draw('Road bed',0,0,0)
w_.draw('Middenstreep',0,0,0)
p = city_parts()
lint(p,list(zip(*STRAAT.p.T,*STRAAT.t.T)),-.42,.42,'Asfalt',binnenstad,.045,2,.09)
p.draw('Road bed',0,0,0)


def grasveld(p):
    """The lawn between the ramp and the blue square, cut along the streets round it."""
    s1 = GOLVEN[0]-.35
    os_, ss = np.linspace(3.5,10.4,24), np.linspace(-17.,s1,30)
    links = [next((s for s in np.arange(-17.6,s1,.04) if MANDELA.af(*kade(s,o)[:2]) < -1.66),s1) for o in os_]
    achter = [next((o for o in np.arange(10.4,3.6,-.04) if STRAAT.af(*kade(s,o)[:2]) < -.66),3.6) for s in ss]
    def plek(u, v):
        s, o = s1-6.*(1-u), 3.5+6.*v
        for _ in range(12):
            a = float(np.interp(o,os_,links))
            s = a+(s1-a)*u
            o = 3.5+(float(np.interp(s,ss,achter))-3.5)*v
        x, d, _ = kade(s,o)
        return x, d, binnenstad(x,d)+.035
    net = [[plek(i/26,j/18) for j in range(19)] for i in range(27)]
    for a,b in zip(net,net[1:]):
        for j in range(18):
            p.face([a[j],b[j],b[j+1],a[j+1]],'Gras')


p = city_parts()
grasveld(p)
p.draw('Field',0,0,0)
p = city_parts()
rij(p,-.75,3.2,(1.15,1.2,1.15),17,l=(1.8,1.9),cafe=1.,h=(1.05,1.25),eerste=(('Stuc','Pannen zwart','punt'),('Baksteen','Pannen donker','lijst'),('Baksteen geel','Pannen','lijst')))
p.draw('Rijnkade • huizen',0,0,0)
p = city_parts()
x, d, a = kade(3.95,4.2)
provinciehuis(p,x,d,KADE,a)
x, d, a = kade(5.75,3.75)
sabelspoort(p,x,d,KADE,a-.12)
walburgis(p,1.7,8.,.48,OOST+.08)
p.draw('Markt en Walburgiskerk',0,0,0)
stad.reserve(2.9,9.,4.6,2.4,OOST+.08)
p = city_parts()
rij(p,10.6,3.3,(1.35,1.25),23,cafe=.7,h=(1.15,1.4))
x, d, a = kade(14.7,4.5)
flat(p,x,d,KADE,a,2.7,2.,5,'Baksteen geel')
rij(p,16.5,3.3,(1.4,1.2,1.5),29,cafe=.4,h=(1.2,1.5))
x, d, a = kade(22.4,4.6)
flat(p,x,d,KADE,a,2.9,2.1,6,'Stuc','Antraciet')
rij(p,24.3,3.3,(1.4,1.5,1.3,1.6,1.4,1.4,1.5,1.4),31,cafe=.3,h=(1.2,1.5),fijn=1)
p.draw('Nieuwe Kade • huizen',0,0,0)


# --- Town, moraine and heath from the kit ---------------------------------------------------------------------------------

group('14  •  Stad en Veluwe')
def wijken(x, d):
    r, u = stad.rng.random(), x*lens.scale(d)
    if d < 26.:
        return 'old' if r < .5 else 'quarter' if r < .94 else 'park'
    if d < 52.:
        return 'quarter' if r < .56 else 'old' if r < .7 else 'villas' if r < .88 else 'park'
    if d < 76.:
        return 'villas' if r < .5 else 'quarter' if r < .76 else 'copse' if r < .92 or -9. < u < 6. else 'estate'
    return 'copse' if r < .56 else 'villas'


def station():
    """The hall of 2015: one white sheet that rises, twists and dips to the square, with light under it."""
    b = city_parts()
    us, vs = np.linspace(-2.5,2.5,31), np.linspace(-1.3,1.1,7)
    def dak(u, v):
        return .42+.92*exp(-((u+.75+.35*v)/.95)**2)+.6*exp(-((u-1.35-.2*v)/.7)**2)-.13*v*(u/2.5)
    for i,(p,q) in enumerate(zip(us,us[1:])):
        for r,t in zip(vs,vs[1:]):
            b.face([(p,r,dak(p,r)),(q,r,dak(q,r)),(q,t,dak(q,t)),(p,t,dak(p,t))],'Stationsdak')
        y = vs[0]
        b.face([(p,y,dak(p,y)-.09),(q,y,dak(q,y)-.09),(q,y,dak(q,y)),(p,y,dak(p,y))],'Stationsdak')
        b.face([(p,y+.12,-.3),(q,y+.12,-.3),(q,y+.12,dak(q,y)-.04),(p,y+.12,dak(p,y)-.04)],('Glas','honey','Glas','cool')[i%4])
        if i%3 == 0:
            b.block(p,y+.1,.1,.03,.03,2*dak(p,y)-.4,'Wit')
    return b


def kantoor(h, w, l):
    """An office tower of the station square, brick with bands of windows, one side bent."""
    b = city_parts()
    b.block(0,0,(h-.6)/2,w,l,h+.6,'Baksteen bruin')
    b.block(0,0,h+.05,w-.2,l-.2,.16,'Antraciet')
    n = round(h/.24)
    for k in (0,1,3):
        f, span, uit = Vak(b,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2
        m = round(span/.17)
        for j in range(n):
            for i in range(m):
                u, z = ((i+.5)/m-.5)*(span-.06), .06+j*(h-.06)/n
                vlak(f,u-.06,u+.06,z+.04,z+.19,-uit-.012,lot.choice(('smoke','cool','smoke','honey','cool')))
    return b


def koepelkerk(h=2.3):
    """The round church on Jansplein: a low drum of brick and plaster, a dome and a lantern."""
    b = city_parts()
    lathe(b,0,0,[(-.6,.86),(.86,.86)],'Stuc',12)
    lathe(b,0,0,[(.84,.92),(.93,.92)],'Tuf licht',12)
    for i in range(12):
        f = Vak(b,0,0,0,tau*(i+.5)/12)
        if cos(f.hoek) > -.2:
            galm(f,0,-.86*cos(pi/12),.3,.18,.42,'Glas','Wit')
    lathe(b,0,0,[(.92,.84),(1.24,.76),(1.52,.56),(1.7,.3),(1.75,.2)],'Leien',16)
    lathe(b,0,0,[(1.74,.17),(2.06,.17)],'Wit',8)
    lathe(b,0,0,[(2.05,.21),(2.1,.21),(2.24,.1),(2.32,.02)],'Patina',8)
    b.vertical(0,0,2.3,2.52,.012,'Goud',n=4)
    b.block(0,-.92,.36,.9,.36,.96,'Stuc')
    polygon(b,[(-.5,.84),(.5,.84),(0,1.12)],-1.13,.4,'Wit')
    return b


def martinuskerk(h=4.3):
    """The neo-Gothic church in the east, one slender spire on a tower of brick."""
    b = city_parts()
    b.block(0,0,.7,.62,.62,2.6,'Baksteen donker')
    lathe(b,0,0,[(2.,.45),(2.06,.45),(2.5,.3),(h,.012)],'Leien',8,pi/8)
    for s in (-1,1):
        for t in (-1,1):
            lathe(b,s*.27,t*.27,[(1.9,.07),(2.1,.07),(2.5,.01)],'Leien',4,pi/4)
    b.block(1.5,0,.5,2.6,.8,1.6,'Baksteen donker')
    zadel(Vak(b),1.5,0,.84,2.6,1.3,.7,'Leien','Baksteen donker',.05,pi/2)
    for k in range(2):
        f = Vak(b,0,0,0,-k*pi/2)
        for u in (-.12,.12):
            galm(f,u,-.31,1.2,.13,.6)
    return b


stad.avenue([(4.6,9.),(5.6,13.),(6.9,19.),(9.,30.),(13.,50.),(19.,80.)],1.4,lamps=False)
stad.avenue([(-19.2,12.2),(-20.2,16.),(-22.,24.),(-25.,38.),(-28.,56.)],1.4,lamps=False)
for naam,maak,u,top,turn,kw in (('Station',station(),-8.35,.452,.12,{}),('Kantoor links',kantoor(2.95,1.25,1.),-8.72,.4395,.5,{}),('Kantoor rechts',kantoor(2.65,1.05,1.1),-7.5,.4395,.5,{}),
                                ('Koepelkerk',koepelkerk(),-5.55,.4745,.2,{}),('Martinuskerk',martinuskerk(),1.95,.4525,OOST,{})):
    stad.put(maak,*stad.spot(u,top),turn,name=naam,**kw)
x, d = stad.spot(-8.35,.452)
stad.reserve(x-.2,d-3.2,5.4,3.6,.12)       # the square in front of the station
for u,top,h,rook in ((16.6,.4475,3.2,2.2),(17.9,.4465,3.7,0.),(19.6,.4475,2.6,0.)):                # works on the river, far to the east
    stad.put(bd.chimney(h,steam=rook),*stad.spot(u,top),0.,name='Schoorsteen')
stad.fill(wijken,where=in_stad,fit=True,walls=('ab5f48','c4896a','8c5140','eadfcd','d8bb91','b4765a'),slabs=(4,5,6),roofs=('a8583f','83463a','585d67','94593f','6b5a56'),
          trees=('3f5f33','557a3c','6d8c48','4a6b45','7f9950'),old=('gable','gable','gabled'),floors=(2,3,3),roof=('gable','hip','gable','flat'),lit=.32,lamps=0,rise=.5,leafy=1.1)
stad.stats()
sonsbeek = bd.hills('Sonsbeek',[(-40,1.4),(-22,1.8),(-16,2.05),(-11,1.95),(-6,1.5),(-1,1.15),(5,.9),(12,.7),(23,.75),(40,.7)],d=118.,foot=.4305,haze=.2,detail=.7,seed=31,canopy=.1,woods=('35543c','5d7a48'),lights=(46,-34.,34.))
bd.hills('Veluwezoom',[(-40,1.4),(-20,1.5),(-8,1.6),(-2,1.75),(4,1.65),(10,1.4),(16,1.35),(24,1.6),(40,1.3)],d=140.,foot=.4295,haze=.34,detail=.6,seed=9,canopy=.06,lights=(60,-14.,14.))
bd.hills('Posbank',[(-40,.6),(-10,1.),(0,1.6),(5,2.2),(9,2.7),(13,2.85),(17,2.5),(22,2.),(40,1.4)],d=165.,foot=.429,haze=.42,detail=.5,seed=5,woods=('80607f','7f7a5c'),canopy=.02)


def landhuis():
    """The white country house of Sonsbeek, two storeys and a portico."""
    b = city_parts()
    b.block(0,0,.38,2.3,1.1,1.44,'Stuc')
    schilddak(Vak(b),2.3,1.1,1.1,.4,'Leien',.08)
    b.block(0,0,1.045,2.36,1.16,.075,'Wit')
    b.block(0,0,.52,2.34,1.14,.045,'Wit')
    b.block(0,-.66,.5,.8,.3,1.05,'c3b89e')
    for z in (0.,.58):
        vlak(b,-.28,.28,z,z+.4,-.814,'smoke')
    polygon(b,[(-.48,1.07),(.48,1.07),(0,1.38)],-.84,.4,'Wit')
    for i in range(4):
        b.vertical(-.33+.22*i,-.89,-.04,1.1,.045,'Wit',n=6)
    for j,z in enumerate((.1,.62)):
        for i in range(8):
            u = (i-3.5)*.29
            if abs(u) > .42:
                vlak(b,u-.07,u+.07,z,z+.32,-.562,'honey' if (i+j)%3 == 0 else 'smoke')
        for s in (-1,1):
            for v in (-.33,0.,.33):
                b.block(1.153*s,v,z+.16,.02,.14,.32,'smoke')
    b.block(0,-.04,-.24,2.88,2.22,.38,'928673')
    b.block(0,-.06,-.04,2.96,2.26,.06,'819058')
    b.block(0,-.97,.015,.91,.32,.07,'dfd1ac')
    # Keep the house, its terrace and the line of trees on the same skyline
    # layer. The spire of St Eusebius sweeps to their right at full tilt.
    rng = Random(903)
    for i in range(64):
        x = rng.uniform(-2.65,2.65)
        side = abs(x) > 1.34
        d = rng.uniform(-1.9,.26) if side else rng.uniform(-2.25,-1.35)
        h = rng.uniform(.48,1.45) if side else rng.uniform(.18,.6)
        z, r = -.45-.1*abs(x), rng.uniform(.28,.59)
        lathe(b,x,d,[(z-.23,.19*r),(z+.23*h,.9*r),(z+.6*h,r),(z+.85*h,.72*r),(z+h,.2*r)],
              rng.choice(('344e35','476237','658248','59743c','6c8b4b')),7)
    return b


for naam,maak,u,t,turn,k in (('Huis Sonsbeek',landhuis(),-10.44,.64,-.18,.84),('De Witte Molen',bd.windmill(2.6,wall='e9e2d2'),-13.6,.32,.3,.95),('Rosendael',bd.castle(3.,3.4,towers=1),6.6,.8,.2,.7)):
    bd.put(maak,naam,*sonsbeek.slope(u,t),turn,haze=.2,paint=True,sky=.1,scale=k)


# --- Ships ----------------------------------------------------------------------------------------------------------------

group('15  •  Schepen')
SPANT = (-.5,-.475,-.43,-.36,-.24,-.08,.1,.24,.33,.4,.45,.48,.5)
kleding = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
haar = ('49342a','322a23','c9a279')


def vaar(x, d, a, L, B, kracht=.8):
    """Give a moving ship its wake. Returns the place and the course again."""
    VAART.append((x+.5*L*cos(a),d+.5*L*sin(a),a,L,.46*B,kracht))
    return x, d, a


def boot(p, x, d, a):
    return Vak(p,x,d,RIJN,a)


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
    for s in (-1,1):
        f = Vak(q,(u0+u1)/2,0,z,0. if s < 0 else pi)
        for i in range(ramen):
            u = ((i+.5)/ramen-.5)*(u1-u0-.1)
            vlak(f,u-.36*(u1-u0)/ramen,u+.36*(u1-u0)/ramen,.3*h,.8*h,-b/2-.012,lot.choice(glas))


def reling(q, u0, u1, b, z, h=.16, m='Wit'):
    n = max(2,round((u1-u0)/.4))
    for s in (-1,1):
        q.tube((u0,s*b,z+h),(u1,s*b,z+h),.01,m,n=3)
        for i in range(n+1):
            q.block(u0+(u1-u0)*i/n,s*b,z+h/2,.014,.014,h,m)


NEDERLAND = 'b3282d', 'f4f1ea', '24458c'


def vlag_achter(q, u, z, w=.4):
    q.tube((u+.03,0,z-.02),(u-.1,0,z+.55),.012,'Hout',n=4)
    vlaggen.append((*q.punt(u-.1,0,z+.54),w,NEDERLAND))


def mens(q, u, v, z, kleur, h=.36):
    for s in (-1,1):
        q.tube((u,v+s*.075*h,z),(u,v+s*.045*h,z+.46*h),.055*h,'293445',n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,kleur,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'d9a27c',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,lot.choice(haar),.06*h,n=6)


def vrachtschip(p, x, d, a, L=8.8, B=1.08, kleur='Schip zwart', luik='Schip groen'):
    """A motor barge with its hatches closed. The skipper lives aft, his car stands on the roof."""
    q = boot(p,*vaar(x,d,a,L,B,1.))
    hoog = romp(q,L,B,kleur,(.42,.24,.5),.1,.09,.7,'Schip wit','Schip rood')
    q.block(.045*L,0,.29,.71*L,B-.25,.2,'Schip grijs')
    n = 12
    for i in range(n):
        u = (-.305+.7*(i+.5)/n)*L
        q.block(u,0,.4+(.016 if i%2 else 0.),.7*L/n-.03,B-.2,.05,luik)
        for t in (-1,1):
            q.block(u,t*.2,.44+(.016 if i%2 else 0.),.16,.03,.03,'Gietijzer')
    dekhuis(q,-.488*L,-.342*L,.84,.3,.28,5)
    q.block(-.415*L,0,.595,.156*L,.92,.03,'Schip wit')
    hut(q,-.372*L,.61,.5,.7,.4)
    q.block(-.45*L,0,.68,.46,.22,.1,'c8392c')
    q.block(-.455*L,0,.755,.26,.2,.07,'smoke')
    q.vertical(-.372*L,0,1.04,1.45,.014,'Schip wit',n=4)
    q.block(-.372*L,0,1.27,.04,.36,.03,'Schip wit')
    q.vertical(.455*L,0,.4,1.05,.014,'Schip wit',n=4)
    q.vertical(.455*L,0,1.02,1.095,.036,'Booglamp',n=6)
    for s in (-1,1):
        q.block(-.357*L,s*.363,.965,.11,.05,.078,'Rood' if s < 0 else 'Schip groen')
        q.block(-.37*L,s*.365,1.015,.055,.04,.046,'Booglamp')
        for i in range(4):
            u = (-.28+.19*i)*L
            q.tube((u,s*.49*B,.2),(u,s*.52*B,.2),.083,'Rubber',n=9)
    reling(q,-.33*L,.41*L,.45*B,.2,.13)
    lichten.append((q.punt(-.31*L,0.,1.1),12.))
    vlag_achter(q,-.5*L,hoog(-.5))


def containerschip(p, x, d, a, L=8.8, B=1.14):
    q = boot(p,*vaar(x,d,a,L,B,1.))
    hoog = romp(q,L,B,'Schip blauw',(.42,.26,.5),.09,.08,.7,'Schip wit','Schip rood')
    q.block(.05*L,0,.26,.7*L,B-.2,.2,'Schip grijs')
    for i in range(8):
        for j in range(3):
            for h in range(2 if (i+j)%4 else 1):
                q.block((-.25+.086*i)*L,(j-1)*.29,.46+.24*h,.71,.27,.225,lot.choice(('b8493a','2f5d86','d9a441','e6e3da','3f7d5c','8a4a36','6f7b84')))
    dekhuis(q,-.485*L,-.35*L,.86,.3,.26,4)
    hut(q,-.385*L,.56,.56,.74,.46)
    q.vertical(-.42*L,0,1.,1.4,.014,'Schip wit',n=4)
    vlag_achter(q,-.5*L,hoog(-.5))


def riviercruise(p, x, d, a, L=8.2, B=1.12):
    """A long white hotel ship at its berth."""
    q = boot(p,x,d,a)
    hoog = romp(q,L,B,'Schip wit',(.34,.3,.42),.09,.05,.86,'Schip blauw','Vlonder','Schip blauw')
    dekhuis(q,-.47*L,.38*L,B-.12,.26,.27,20)
    q.block(-.045*L,0,.545,.86*L,B-.02,.03,'Schip blauw')
    dekhuis(q,-.46*L,.34*L,B-.16,.56,.27,18)
    q.block(-.06*L,0,.845,.82*L,B-.06,.03,'Schip wit')
    reling(q,-.46*L,.33*L,B/2-.05,.86,.13)
    hut(q,.27*L,.86,.4,.6,.28)
    for i in range(6):
        q.block((-.4+.07*i)*L,(-1)**i*.12,.89,.4,.2,.03,('3f8f6a','e2ad55','f1e6d2')[i%3])
    q.block(.04*L,0,1.12,1.5,.8,.03,'Zeil')
    for u in (-.04,.12):
        for v in (-.36,.36):
            q.vertical(u*L,v,.86,1.11,.012,'Schip wit',n=4)
    for i in range(6):
        mens(q,(-.2+.04*i+.02*(i%2))*L,(-.3,.22,-.1)[i%3],.86,kleding[(3*i)%len(kleding)],.3)
    vlag_achter(q,-.5*L,hoog(-.5),.5)


def rondvaart(p, x, d, a, L=4.4, B=1.04):
    """The excursion boat: glass below, a sun deck with an awning above."""
    q = boot(p,x,d,a)
    hoog = romp(q,L,B,'Schip wit',(.36,.3,.52),.24,.1,.8,'Schip rood','Vlonder','Schip blauw')
    dekhuis(q,-.42*L,.3*L,B-.2,.26,.36,8,glas=('Lichtraam','honey','Lichtraam','cool'))
    q.block(-.06*L,0,.64,.8*L,B-.08,.035,'Schip wit')
    reling(q,-.46*L,.32*L,B/2-.06,.65,.17)
    hut(q,.23*L,.65,.44,.62,.36)
    q.block(-.2*L,0,1.03,.4*L,B-.26,.03,'Schip rood')
    for u in (-.39,-.2,-.01):
        for v in (-.38,.38):
            q.vertical(u*L,v,.65,1.02,.014,'Schip wit',n=4)
    for i in range(8):
        mens(q,(-.37+.055*i)*L,(-.24,.2,-.05,.26)[i%4],.65,kleding[i%len(kleding)],.31)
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


def sloep(q, L=1.7, kleur='Schip blauw', volk=0):
    """An open launch with thwarts."""
    romp(q,L,.4*L,kleur,(.2,.17,.27),.45,.1,.8,'Hout','Vlonder','Schip wit')
    for u in (-.22,.06):
        q.block(u*L,0,.2,.14,.34*L,.04,'Hout')
    q.block(-.42*L,0,.24,.12,.12,.2,'Rubber')
    for i in range(volk):
        mens(q,(-.25+.26*i)*L,(-1)**i*.05,.12,kleding[(2*i+3)%len(kleding)],.3)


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
    rings(q,[[(u*L,v*b,z) for v,z in ((-1.,.08),(-.6,0.),(.6,0.),(1.,.08),(0.,.1))] for u,b in ((-.5,.008),(-.32,.075),(0.,.1),(.32,.075),(.5,.008))],'Schip wit')
    for i in range(n):
        u = (i-(n-1)/2)*.62-.1
        q.vertical(u,0,.08,.28,.05,'e2ad55' if n > 1 else '3f6a8f',.06,n=6)
        q.vertical(u,0,.28,.37,.034,'d9a27c',.04,n=6)
        q.vertical(u,0,.35,.4,.042,lot.choice(haar),.026,n=6)
        for s in ((-1,1) if n == 1 else ((-1)**i,)):
            q.tube((u+.12,s*.04,.2),(u+.26,s*1.02,.03),.009,'Hout',n=4)
            q.face([(u+.24,s*.86,.055),(u+.32,s*.88,.055),(u+.34,s*1.1,.025),(u+.25,s*1.1,.025)][::s],'3f6a8f')
            q.tube((u+.02,s*.05,.25),(u+.14,s*.12,.2),.016,'d9a27c',n=4)
    if n > 1:
        q.vertical((n/2+.02)*.62+.06,0,.06,.24,.05,'39506a',.055,n=6)
        q.vertical((n/2+.02)*.62+.06,0,.24,.35,.036,'d9a27c',.04,n=6)


def woonboot(q, L, B, muur, dak, verd=False):
    """A house on a concrete tray, with plants on the roof and chairs on the deck."""
    q.block(0,0,.02,L,B,.36,'Schip zwart')
    q.block(0,0,.205,L+.05,B+.05,.03,'Vlonder')
    w, l, h = .7*L, B-.24, .46
    f0 = Vak(q,-.09*L,.03,.22)
    f0.block(0,0,h/2,w,l,h,muur)
    for f,span,uit,k in zijden(f0,w,l,-1.1):
        n = max(1,round(span/.44))
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.08)
            if k == 0 and i == n//2:
                vlak(f,u-.1,u+.1,.02,.37,-uit-.012,'5a2f28')
            else:
                raam(f,u,-uit,.13,.6*span/n,.22,'Wit')
    f0.block(0,0,h+.02,w+.12,l+.12,.05,dak)
    if verd:
        f0.block(-.12*w,0,h+.2,.5*w,.72*l,.32,'Hout')
        for i in range(3):
            raam(f0,(-.28+.16*i)*w,-.36*l,h+.13,.11*w,.17,'Wit')
        f0.block(-.12*w,0,h+.375,.56*w,.82*l,.04,'Antraciet')
    for i in range(4):
        f0.block((-.36+.24*i)*w,-.42*l,h+.08,.17*w,.09,.08,'Haag')
    f0.vertical(.4*w,.2*l,h,h+.3,.03,'Zink',n=6)
    q.block(.36*L,-.12,.29,.3,.22,.02,'Wit')
    for s in (-1,1):
        q.block(.36*L+s*.24,-.12,.28,.1,.14,.1,'3f6a8f')
    q.block(.44*L,.2*B,.28,.16,.16,.14,'Tuf donker')
    lathe(q,.44*L,.2*B,[(.34,.06),(.44,.11),(.56,.03)],'Haag',7)


MEE = lambda x: KADELIJN.at(KADELIJN.bij(x))[2]                 # course up the river
p = city_parts()
x, d, a = kade(-1.75,-.74)
riviercruise(p,x,d,a)
x, d, a = kade(5.15,-.68)
rondvaart(p,x,d,a+pi)
for s,l,k,m,n in ((11.9,2.2,0,'Schip wit',0),(14.6,2.,pi,'Schip groen',0),(17.4,2.4,0,'Schip wit',1),(20.6,2.1,pi,'Schip blauw',0),(24.4,2.3,0,'Schip wit',0),(-13.2,2.1,0,'Schip wit',0),(-15.8,1.9,pi,'Schip groen',0)):
    x, d, a = kade(s,-.52)
    kruiser(boot(p,x,d,a+k),l,m,n)
p.draw('Kade • schepen',0,0,0)
p = city_parts()
vrachtschip(p,-1.3,-12.,MEE(-3.)+.03)
p.draw('Vrachtschip',0,0,0)
p = city_parts()
containerschip(p,19.4,-4.2,MEE(19.)+pi+.02)
p.draw('Containerschip',0,0,0)
p = city_parts()
roeiboot(p,-13.6,-14.6,MEE(-14.)+pi-.05,4)
roeiboot(p,4.4,-19.4,.2,1)
kruiser(boot(p,*vaar(-15.4,-10.6,MEE(-15.)+pi,2.4,.86,1.)),2.4)
zeiljacht(boot(p,*vaar(-10.4,-18.2,pi-.3,2.4,.7,.5)),2.4,1)
sloep(boot(p,*vaar(8.6,-21.,-2.76,1.8,.6,.7)),1.8,'Schip rood',2)
p.draw('Kleine vaart',0,0,0)
p = city_parts()
for s,L,B,m,dak,v in ((5.6,2.5,1.,'Schip groen','Antraciet',False),(9.,3.,1.1,'Crème','Pannen donker',True),(12.7,2.6,1.,'Schip blauw','Schip wit',False)):
    x, d, a = HAVEN.at(s,1.3)
    woonboot(boot(p,x,d,a),L,B,m,dak,v)
    X, D, _ = HAVEN.at(s-.2,2.9)
    balk(p,(*HAVEN.at(s-.2,1.75)[:2],RIJN+.24),(X,D,uiterwaard(X,D)+.03),.05,.3,'Vlonder')
for s,l,m in ((6.8,1.6,'Schip rood'),(8.6,1.8,'Schip wit'),(10.5,1.6,'Schip blauw'),(12.2,1.7,'Schip groen')):
    x, d, a = HAVEN.at(s,-1.08)
    sloep(boot(p,x,d,a+pi/2),l,m)
kruiser(boot(p,*HAVEN.at(14.6,-1.1)[:2],HAVEN.at(14.6)[2]+.1),2.2,'Schip wit',0)
for a,b in zip(np.arange(5.6,13.4,.6),np.arange(6.2,13.8,.6)):                      # the jetty of the launches
    A, B, C, D = (HAVEN.at(s,o)[:2] for s,o in ((a,-2.02),(b,-2.02),(b,-2.4),(a,-2.4)))
    p.face([(*v,RIJN+.3) for v in (D,C,B,A)],'Vlonder')
    p.face([(*A,RIJN+.22),(*B,RIJN+.22),(*B,RIJN+.3),(*A,RIJN+.3)][::-1],'Hout')
    p.vertical(*A,-1.6,RIJN+.5,.045,'Hout',n=6)
    p.face([(*D,RIJN+.22),(*C,RIJN+.22),(*C,RIJN+.3),(*D,RIJN+.3)],'Hout')
for s in (6.6,11.4):
    x, d, _ = HAVEN.at(s,-3.4)
    balk(p,(*HAVEN.at(s,-2.36)[:2],RIJN+.31),(x,d,uiterwaard(x,d)+.02),.05,.34,'Vlonder')
p.draw('Woonboten',0,0,0)
water_leggen()


# --- Floodplain -----------------------------------------------------------------------------------------------------------

group('16  •  Uiterwaard')
HAVENPAD = Oever([(4.3,-40.4),(7.2,-36.4),(11.,-33.8),(16.,-32.4),(24.,-30.6)],.4)
KIJKPAD = Oever([(1.3,-55.3),(-2.,-53.5),(-6.5,-52.5),(-11.2,-51.5),(-14.,-50.4)],.4)
lijn_ = lambda lijn: list(zip(*lijn.p.T,*lijn.t.T))
p = city_parts()
lint(p,lijn_(DIJK),-.25,.25,'Schelpen',uiterwaard,.03,2,.07)
lint(p,lijn_(HAVENPAD)[1:],-.24,.24,'Schelpen',uiterwaard,.026,2,.07)
lint(p,lijn_(KIJKPAD)[1:],-.15,.15,'Zand',uiterwaard,.022,2,.06)
p.draw('Fine shingle',0,0,0)


def vrij(x, d, ruim=.5):
    """Clear of the paths."""
    return abs(DIJK.af(x,d)) > ruim and abs(HAVENPAD.af(x,d)) > ruim-.1 and abs(KIJKPAD.af(x,d)) > ruim-.18


def droog(x, d):
    return uiterwaard(x,d) > RIJN+.12


def galloway(p, x, d, turn, graast, m, gordel=False, k=1.):
    """A shaggy polled cow. gordel gives her a white belt."""
    q = Vak(p,x,d,uiterwaard(x,d)-.02,turn,k)
    lijf = ((-.4,.04,.05,.45),(-.375,.1,.115,.43),(-.31,.15,.165,.41),(-.13,.165,.18,.395),(.08,.16,.18,.395),(.21,.145,.185,.42),(.3,.105,.15,.46),(.36,.06,.09,.49))
    schil = lambda u, b, c, h, r=0.: [(u,(b+r)*cos(j*pi/5),h+(c+r)*sin(j*pi/5)*(1. if j < 5 else .92)) for j in range(10)]
    rings(q,[schil(*v) for v in lijf][::-1],m)
    if gordel:
        rings(q,[schil(*v,.008) for v in ((-.13,.165,.18,.395),(.07,.16,.18,.395))][::-1],'f3efe4')
    for u in (-.28,.2):
        for v in (-.08,.08):
            q.vertical(u,v,0.,.3,.036,m,.06,n=5)
    for v in (-1,1):                            # the long coat that hangs from the flanks
        for i in range(14):
            u, h = -.31+.043*i, lot.uniform(.14,.21)
            wit = gordel and -.13 < u+.02 < .07
            q.face([(u,v*.128,.31),(u+.05,v*.128,.31),(u+.035,v*.14,h),(u+.012,v*.14,h+.02)][::-v],'f3efe4' if wit else m)
    z = .15 if graast else .6
    hals = (.47,z+.05)
    q.tube((.24,0,.47),(hals[0],0,hals[1]),.135,m,.082,8)
    q.tube((hals[0]-.03,0,z+.07),(.6,0,z-.05),.088,m,.055,7)
    q.tube((.585,0,z-.04),(.63,0,z-.075),.058,'6f5a4c',.045,6)
    lathe(q,.45,0,[(z+.08,.075),(z+.15,.055),(z+.18,.01)],m,6)
    for v in (-1,1):
        oor = [(.44,v*.07,z+.1),(.4,v*.18,z+.08),(.45,v*.18,z+.03),(.48,v*.07,z+.06)]
        q.face(oor,m)
        q.face(oor[::-1],m)
    q.tube((-.39,0,.5),(-.45,0,.16),.016,m,.04,5)


def konik(p, x, d, turn, graast, m, k=.92):
    """A dun Konik pony with dark legs, mane and tail, grazing or with its head up."""
    q = Vak(p,x,d,uiterwaard(x,d)-.02,turn,k)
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


RUND = ('2f2a29','2f2a29','5f3d2e','6f4a36','ab8c64','2f2a29','7d5943')
p, r = city_parts(), Random(36)
kudde = [(3.7,-57.2,2.6,True,3,0,1.),(5.3,-55.9,.3,True,0,1,1.05),(4.6,-54.,3.4,False,2,0,1.),(3.2,-60.2,.5,True,4,0,1.),(5.9,-58.8,2.9,True,0,0,1.02),(4.4,-56.4,2.2,False,3,0,.6),
         (-2.6,-56.6,3.5,True,0,1,1.),(-1.9,-54.9,.2,True,2,0,.98),(-3.4,-55.1,2.8,False,4,0,1.04),(-1.4,-56.1,3.1,False,2,0,.58)]
for x0,d0,n in ((8.2,-51.8,5),(12.2,-50.4,4),(7.2,-44.8,4),(-10.6,-53.4,4),(-6.8,-44.4,5),(-13.2,-46.2,4)):
    for i in range(n):
        a = 2.4*i+r.random()
        kudde.append((x0+1.5*sqrt(i)*cos(a),d0+1.*sqrt(i)*sin(a),r.uniform(0,tau),r.random() < .75,r.randrange(7),r.random() < .3,r.uniform(.94,1.06) if i%4 else .62))
for x,d,turn,graast,m,g,k in kudde:
    if droog(x,d) and vrij(x,d,.7):
        galloway(p,x,d,turn,graast,RUND[m],bool(g) and RUND[m] == '2f2a29',k)
p.draw('Runderen',0,0,0)
p = city_parts()
for x0,d0,n in ((-3.6,-27.6,4),(-9.4,-26.4,3),(-15.6,-29.6,4),(-9.,-39.4,4),(.6,-29.4,3),(-19.4,-24.6,3),(8.6,-39.6,3)):
    for i in range(n):
        a = 2.4*i+r.random()
        u, v = x0+1.25*sqrt(i)*cos(a), d0+.8*sqrt(i)*sin(a)
        if droog(u,v) and vrij(u,v,.7):
            konik(p,u,v,r.uniform(0,tau),r.random() < .72,r.choice(('b49b78','a58d6d','c0a888','9c8a72')),.92 if i%4 else .62)
p.draw('Koniks',0,0,0)


def kijkhut(p, x, d, turn):
    """A hide for bird watchers, on posts at the water's edge."""
    q = Vak(p,x,d,uiterwaard(x,d),turn)
    for u in (-.5,.5):
        for v in (-.3,.3):
            q.vertical(u,v,-.4,.3,.04,'Hout',n=5)
    q.block(0,0,.3,1.2,.76,.05,'Vlonder')
    q.block(0,0,.6,1.1,.66,.56,'Hout')
    for f,span,uit,k in zijden(q,1.1,.66,-1.1):
        vlak(f,-span/2+.1,span/2-.1,.64,.74,-uit-.012,'Donker')
    for t in (-1,1):
        q.face([(-.64,t*.46,.8),(.64,t*.46,.8),(.64,0,1.16),(-.64,0,1.16)][::-t],'Riet')
        q.face([(t*.55,-.33,.88),(t*.55,.33,.88),(t*.55,0,1.12)][::t],'Hout')


p = city_parts()
kijkhut(p,-13.1,-52.6,.35)
p.draw('Kijkhut',0,0,0)


# --- Trees, reeds and flowers ---------------------------------------------------------------------------------------------

group('17  •  Bomen en gras')
lof = Batch([foliage('Blad '+h,h) for h in
             ('2f4a2a','40642f','587f38','759842','9db253','4f7048','7b9a55','9fb062','bcc27a','37603a','6a8b3f','a99a4e','c9ad5a')])
takken, tuin = city_parts(), Random(1233)
linde, plataan, populier, wilg, eik, meidoorn, riet = (0,1,2,3), (1,2,6,7,3), (1,9,2,3), (5,6,7,8), (0,1,9,10), (2,3,4,7), (6,7,10,3,11,12)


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


def knotwilg(x, d, z, h):
    """A pollard willow: a stout trunk with a head of young shoots."""
    span = TreeSpan(x,d,z,lof,takken)
    X = x+.04*h
    m = 'Wilgenbast'
    takken.tube((x,d,z-.1),(X,d,z+.4*h),.075*h,m,.06*h,9)
    lathe(takken,X,d,[(z+.36*h,.055*h),(z+.43*h,.088*h),(z+.5*h,.1*h),(z+.56*h,.07*h),(z+.58*h,.02*h)],m,9,.7*x)
    for j in range(30):
        a, s = 2.4*j, sqrt((j+.5)/30)
        end = X+.4*h*s*cos(a), d+.4*h*s*sin(a), z+h*(1.06-.4*s*s)
        if j%2:
            takken.tube((X,d,z+.53*h),end,.011*h,m,.004*h,3)
        for t in (.6,1.):
            pluk(xyz(X+t*(end[0]-X),d+t*(end[1]-d),z+.53*h+t*(end[2]-z-.53*h)),.1*h,.11*h,wilg,6,1.)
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


LAWN = []
for _ in range(900):                        # the small park between the ramp and the blue square
    s, o = tuin.uniform(-17.,GOLVEN[0]-.7), tuin.uniform(3.9,10.2)
    x, d, _ = kade(s,o)
    if MANDELA.af(x,d) < -2. and STRAAT.af(x,d) < -.85 and min((hypot(x-a,d-b) for a,b in LAWN),default=9.) > 1.25:
        LAWN.append((x,d))
for x,d in LAWN:
    boom(x,d,binnenstad(x,d),tuin.uniform(1.25,1.65),1.1,tuin.choice((linde,eik,meidoorn,plataan)),16,9,.92)
for s,o,h,k in ((-9.4,1.5,1.02,plataan),(-6.6,1.5,1.,plataan),(-3.8,1.5,1.02,plataan),(-1.05,1.52,1.08,plataan),(3.05,1.5,1.06,plataan),(5.6,1.5,1.1,plataan)):
    boom(*kade(s,o)[:2],KADE,h,.95,k,16,8,.92)
for s in np.arange(11.4,41.,2.35):
    boom(*kade(s,1.5)[:2],KADE,1.12,.95,plataan,15,8,.92)
for s in (-28.6,-26.3,-24.,-21.7,-19.4,-13.9,-11.7):
    boom(*kade(s,1.5)[:2],KADE,1.12,.95,plataan,15,8,.92)
for s in np.arange(2.2,11.6,1.55):          # along the street behind the square
    x, d, _ = STRAAT.at(s,.66)
    boom(x,d,binnenstad(x,d),1.05,.9,linde,14,8,.92)
for x,d,h in ((.9,-.7,1.7),(1.5,1.,1.75),(1.1,2.6,1.7),(-.5,-1.,1.45),(5.7,-1.2,1.3),(5.3,.8,1.4),(6.2,2.6,1.5),(5.1,-3.,1.2),(-6.,.8,1.35),(-6.6,2.4,1.45)):
    boom(x,d,binnenstad(x,d),h,1.05,tuin.choice((linde,eik)),17,9,.92)
gaaf()
for x,d,h,soort in ((4.4,-24.9,1.5,'w'),(6.6,-24.6,1.9,'e'),(8.3,-24.9,1.6,'w'),(10.2,-24.8,1.8,'e'),(18.2,-19.4,2.4,'p'),(19.3,-18.4,2.7,'p'),(20.6,-17.6,2.5,'p'),
                    (6.3,-38.8,1.75,'k'),(8.4,-36.7,1.7,'k'),(10.5,-35.2,1.8,'k'),(12.9,-34.3,1.7,'k'),(15.4,-33.7,1.8,'k'),
                    (-19.,-22.4,2.2,'e'),(-21.2,-20.9,2.5,'e'),(-23.4,-19.6,2.2,'p'),(-24.6,-18.8,2.6,'p'),(17.4,-37.,2.8,'e'),(19.6,-36.2,3.2,'p'),(20.9,-35.6,3.4,'p')):
    z = uiterwaard(x,d)
    slanke(x,d,z,h) if soort == 'p' else knotwilg(x,d,z,h) if soort in 'kw' else boom(x,d,z,h,1.12,eik,22,11,.85)
for x,d,r_ in ((-6.4,-24.6,.36),(-7.5,-24.3,.44),(-12.6,-23.,.42),(-14.2,-22.4,.5),(-16.6,-21.8,.46),(5.4,-23.9,.36),(9.3,-24.,.4),(12.2,-23.,.4),(2.2,-28.6,.34),(4.2,-31.6,.42),(13.8,-30.4,.4),(17.2,-28.8,.5),
               (-2.6,-42.4,.5),(-1.5,-43.2,.36),(.4,-47.6,.42),(-4.6,-48.8,.4),(-4.8,-37.6,.42),(-6.2,-38.6,.36),(-19.,-36.2,.5),(-12.4,-31.6,.4),(5.8,-46.4,.4),(14.4,-43.4,.55)):
    struik(x,d,uiterwaard(x,d)-.02,r_)
gaaf()
for x,d,h,soort in ((-14.6,-45.6,4.,'e'),(-16.4,-44.,4.8,'p'),(-17.8,-43.,5.2,'p'),(-15.6,-52.6,3.,'k'),(-14.6,-58.4,3.,'k'),(12.6,-56.8,3.,'k'),(14.8,-54.4,3.1,'k'),(16.6,-52.,4.6,'e'),(17.6,-49.,5.2,'p'),(18.8,-47.6,5.6,'p')):
    z = uiterwaard(x,d)
    slanke(x,d,z,h) if soort == 'p' else knotwilg(x,d,z,h) if soort == 'k' else boom(x,d,z,h,1.15,eik,38,13,.76)
for x,d,r_ in ((-13.4,-48.6,.6),(-11.6,-49.2,.5),(-16.2,-49.8,.7),(13.4,-52.6,.55),(15.8,-56.2,.7),(11.4,-59.4,.5),(-12.8,-60.4,.6),(14.4,-60.6,.7)):
    struik(x,d,uiterwaard(x,d)-.02,r_)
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
    z = uiterwaard(x,d)
    for _ in range(n):
        a, b, k = x+tuin.uniform(-.16,.16), d+tuin.uniform(-.12,.12), h*tuin.uniform(.55,1.2)
        root, w = xyz(a,b,z-.03), xyz(1,tuin.uniform(-.7,.7),0)*.018
        lof.face([root-w,root+w,root+up*k+xyz(tuin.uniform(-.1,.12),0,0)],tuin.choice((1,2,3,4,10,11)))


N = 30000
x, d = np.random.default_rng(1).uniform((-20.,-71.5),(20.,-24.),(N,2)).T
nat = np.maximum(plas(x,d),haven(x,d))
zicht = in_beeld(x,d,.5)
riet_ = [(a,b,c) for a,b,c,e in zip(x,d,nat,zicht) if e and -.4 < c < .28 and sin(.9*a+.4*b)+sin(1.7*b-.6*a) > -.5]
for a,b,c in riet_[:330]:
    if vrij(a,b,.6):
        rietpol(a,b,max(RIJN,uiterwaard(a,b)),tuin.uniform(.42,.68)*(1. if c < .1 else 1.15))
oever = ZUIDOEVER.af(x,d)
gras = [(a,b,c) for a,b,c,e,o in zip(x,d,nat,zicht,oever) if e and c < -.55 and o > 1. and (b < -51. or sin(.55*a-.3*b)+sin(.8*b+.3*a) > .55)]
for i,(a,b,c) in enumerate(gras[:3300]):
    if vrij(a,b,.42):
        halmen(a,b,.34 if i%6 == 0 else .2,5)
for _ in range(420):                       # the tall edge right in front of the viewer
    a, b = tuin.uniform(-15.,15.), tuin.uniform(-71.,-65.)
    if vrij(a,b,.5) and droog(a,b):
        halmen(a,b,.55,7)
lof.flush('Crown clusters • riet en gras')['breeze'] = .3
bloemen = Batch([foliage('Bloem '+h,h) for h in ('d9452f','f3c936','f8f1e2','8f6bb0','5d86c4','e88fb0')])
for a,b,c in gras[3300:4000]:
    if not vrij(a,b,.5):
        continue
    langs, tint = abs(DIJK.af(a,b)), tuin.choice((1,1,2,2,3,5))
    if langs < 2.2:
        tint = tuin.choice((0,0,1,2,4))
    elif c > -1.3:
        tint = 3
    for _ in range(8):
        e, f = a+tuin.uniform(-.34,.34), b+tuin.uniform(-.24,.24)
        q, r_ = xyz(e,f,uiterwaard(e,f)+tuin.uniform(.1,.27)), tuin.uniform(.026,.042)
        for k in range(2):
            g_ = .4+pi*k/2
            bloemen.face([q+xyz(cos(g_)*u*r_,sin(g_)*u*r_,v*r_) for u,v in ((-1,0),(0,-.7),(1,0),(0,.7))],tint)
bloemen.flush('Quayside planting • uiterwaard')['breeze'] = .2


# --- People, traffic and birds --------------------------------------------------------------------------------------------

group('18  •  Mensen en verkeer')
def fietser(p, x, d, z, turn, shirt, k=1.05):
    """Somebody on a bicycle."""
    q = Vak(p,x,d,z,turn,k)
    for u in (-.13,.13):
        # Open centres let the paving show through at the scale of the phone.
        def rim(i, r, v):
            a = i*tau/12.
            return (u+r*cos(a),v,.09+r*sin(a))
        for i in range(12):
            for s in (-1,1):
                q.face([rim(i,.09,0.),rim(i+1,.09,0.),rim(i+1,.071,s*.009),rim(i,.071,s*.009)][::-s],'iron')
            if i%3 == 0:
                q.face([(u,0.,.09),rim(i,.08,0.),rim(i+.15,.08,0.)],'Zink')
    for a,b in (((-.13,.09),(-.04,.22)),((-.04,.22),(.1,.23)),((-.02,.09),(.1,.23)),((.13,.09),(.09,.29)),((-.13,.09),(-.02,.09))):
        q.tube((a[0],.012,a[1]),(b[0],.012,b[1]),.009,shirt,n=4)
    q.block(.09,0.,.29,.019,.137,.013,'Gietijzer')
    q.tube((-.05,0,.24),(.02,0,.41),.055,shirt,.065,n=6)
    for s in (-1,1):
        q.tube((.01,.04*s,.39),(.09,.056*s,.3),.019,shirt,n=4)
        knee, pedal = (.018+.02*s,.036*s,.172+.025*s), (-.027+.026*s,.036*s,.109+.032*s)
        q.tube((-.05,.022*s,.24),knee,.025,'293445',n=5)
        q.tube(knee,pedal,.019,'293445',.014,n=5)
    lathe(q,.03,0,[(.42,.02),(.46,.045),(.52,.043),(.55,.01)],lot.choice(('c1845a','49342a','c9a279')),7)
    lathe(q,.028,0,[(.508,.05),(.536,.054),(.56,.029)],'Wit',7)


def bank(p, x, d, z, turn):
    q = Vak(p,x,d,z,turn)
    for u in (-.22,.22):
        q.block(u,0,.06,.04,.17,.16,'Gietijzer')
    q.block(0,0,.15,.6,.18,.03,'Vlonder')
    q.block(0,.1,.26,.6,.03,.13,'Vlonder')


def hond(p, x, d, z, turn, m='8a5a3a'):
    q = Vak(p,x,d,z,turn)
    q.tube((-.1,0,.13),(.09,0,.14),.045,m,.05,6)
    q.tube((.08,0,.16),(.15,0,.22),.035,m,.032,5)
    q.tube((.14,0,.22),(.21,0,.2),.03,m,.018,5)
    q.tube((-.1,0,.15),(-.18,0,.24),.012,m,.008,4)
    for u in (-.08,.08):
        for v in (-.03,.03):
            q.tube((u,v,.12),(u,v,0.),.014,m,n=4)


def parasol(p, x, d, z, m, r=.4, h=.62):
    p.tube((x,d,z),(x,d,z+h),.013,'Wit',n=4)
    n = 8
    rand = [(x+r*cos(tau*i/n),d+r*sin(tau*i/n),z+h-.12) for i in range(n)]
    for i in range(n):
        p.face([rand[i],rand[(i+1)%n],(x,d,z+h+.03)],m if i%2 else 'Zeil')
        p.face([rand[(i+1)%n],rand[i],(x,d,z+h+.02)],m if i%2 else 'Zeil')


def tafel(p, x, d, z, turn):
    """A round table and two people."""
    q = Vak(p,x,d,z,turn)
    q.vertical(0,0,0.,.17,.015,'Gietijzer',n=5)
    q.vertical(0,0,.17,.185,.1,'Hout',n=9)
    for s in (-1,1):
        q.block(s*.19,0,.07,.09,.1,.13,'Hout')
        q.vertical(s*.18,0,.13,.28,.05,lot.choice(kleding),.055,n=6)
        q.vertical(s*.18,0,.28,.37,.03,'d9a27c',.037,n=6)
        q.vertical(s*.18,0,.35,.4,.042,lot.choice(haar),.024,n=6)
        q.tube((s*.17,0,.13),(s*.08,0,.12),.03,'293445',n=4)


def vogel(p, x, d, z, turn, k=1., lijf='f6f4ee', vleugel='9aa3aa', bek='e2a63a', hals=0.):
    """A gull at rest, or a swan or goose with a long neck."""
    q = Vak(p,x,d,z,turn,k)
    rings(q,[[(u+a*cos(j*pi/3),b*sin(j*pi/3),h) for j in range(6)] for u,a,b,h in ((0.,.05,.03,.0),(0.,.12,.055,.03),(-.01,.11,.055,.08),(-.03,.04,.025,.11))],lijf)
    q.tube((-.03,0,.08),(-.18,0,.07),.035,vleugel,.006,n=5)
    q.tube((.08,0,.05),(.12,0,.12+hals),.022,lijf,.018,n=5)
    lathe(q,.125,0,[(.1+hals,.012),(.13+hals,.028),(.16+hals,.024),(.18+hals,.006)],lijf,6)
    q.tube((.145,0,.14+hals),(.19,0,.125+hals),.011,bek,.003,n=4)


def ooievaar(p, x, d, turn, k=1.):
    """A white stork, black at the wing tips, on red legs."""
    q = Vak(p,x,d,uiterwaard(x,d)-.01,turn,k)
    for v in (-.025,.025):
        q.vertical(0.,v,0.,.24,.011,'Rood',n=4)
    rings(q,[[(u,w*cos(j*pi/3),z+t*sin(j*pi/3)) for j in range(6)] for u,w,t,z in ((-.17,.02,.03,.24),(-.05,.06,.065,.27),(.08,.05,.06,.3),(.14,.02,.03,.34))][::-1],'f6f4ee')
    rings(q,[[(u,w*cos(j*pi/3),z+t*sin(j*pi/3)) for j in range(6)] for u,w,t,z in ((-.24,.02,.015,.235),(-.09,.064,.04,.262))][::-1],'Donker')
    q.tube((.11,0.,.33),(.17,0.,.49),.028,'f6f4ee',.022,5)
    lathe(q,.18,0.,[(.46,.015),(.49,.035),(.53,.03),(.55,.008)],'f6f4ee',6)
    q.tube((.19,0.,.5),(.38,0.,.45),.016,'Rood',.004,4)


def meeuw(p, x, d, z, turn, k=1.):
    """A gull in the air."""
    q = Vak(p,x,d,z,turn,k)
    q.tube((-.13,0,0),(.12,0,.01),.03,'f6f4ee',.018,n=6)
    for s in (-1,1):
        for a,b,e,f in (((.05,.02,.02),(-.05,.02,.02),(-.04,.2,.09),(.06,.2,.09)),((.06,.2,.09),(-.04,.2,.09),(-.08,.42,.05),(-.03,.42,.05))):
            v = [(u,s*w,h) for u,w,h in (a,b,e,f)]
            q.face(v[::-s],'d9dee2')
            q.face(v[::s],'d9dee2')


r = Random(1589)
brug = Vak(None,*PIJLER,0.,KOERS)
p = city_parts()
x, d, a = OPRIT.at(5.6,-.37)
trolley(p,x,d,op_oprit(5.6)+.01,a)
x, d, _ = brug.punt(19.4,-.37)
trolley(p,x,d,DEK+.012,KOERS+pi)
x, d, a = MANDELA.at(LAND+3.,.37)
trolley(p,x,d,op_mandela(LAND+3.)+.01,a+pi)
x, d, a = STRAAT.at(8.6,-.2)
trolley(p,x,d,binnenstad(x,d)+.055,a)
p.draw('Trolleybussen',0,0,0)
lak = ('e9e6df','b8403a','35557a','3c3f45','d9d6cf','5d7f5a','c9b48a','6f8fa3')
for i,(u,v) in enumerate(((-1.8,.37),(1.2,-.37),(3.9,.37),(6.6,-.37),(9.4,.37),(11.6,-.37),(14.8,.37),(23.4,-.37),(25.6,.37),(28.6,-.37))):
    x, d, _ = brug.punt(u,v)
    saloon('Auto',x,d,DEK+.004,.72,KOERS+(0. if v < 0 else pi),lak[i%8])
for i,(lijn,z,s,o) in enumerate(((OPRIT,op_oprit,2.6,.37),(OPRIT,op_oprit,8.6,.37),(OPRIT,op_oprit,10.8,-.37),(MANDELA,op_mandela,LAND-2.6,-.37),(MANDELA,op_mandela,LAND-6.6,.37),(MANDELA,op_mandela,LAND+.4,-.37),(MANDELA,op_mandela,LAND+6.6,-.37),(MANDELA,op_mandela,LAND+8.6,.37))):
    x, d, a = lijn.at(s,o)
    saloon('Auto',x,d,z(s)+.004,.72,a+(pi if o > 0 else 0.),lak[(3*i+1)%8])
for i,(s,o,k) in enumerate(((-13.6,2.12,0.),(-7.6,2.12,0.),(-4.6,2.12,pi),(6.9,2.12,0.),(12.7,2.12,pi),(16.2,2.12,0.),(21.6,2.12,0.),(26.4,2.12,pi))):
    x, d, a = kade(s,o)
    saloon('Auto',x,d,KADE-.012,.7,a+k,lak[(5*i+2)%8])
for i,(s,o) in enumerate(((-9.2,4.),(-8.7,4.),(-7.7,4.),(-9.,8.9),(-8.,8.9),(-7.5,8.9),(-4.3,8.9),(-3.8,8.9))):       # parked on the waves
    x, d, z = golfvlak(s,o)
    saloon('Auto',x,d,z+.012,.6,kade(s,o)[2]+pi/2,lak[(3*i)%8])
strollers('Op de brug',14,[(*brug.punt(u,-HART-.3)[:2],DEK+.02,n) for u,n in ((-2.4,2),(1.6,1),(5.2,2),(8.4,2),(11.,1),(15.6,2),(21.,2),(26.,1))],kleding,.34)
kuier = [(*kade(s,o)[:2],KADE+.005,n) for s,o,n in ((-12.4,.6,2),(-10.6,1.1,1),(-8.2,.5,2),(-6.9,1.1,3),(-5.2,.55,2),(-4.2,1.2,1),(-2.4,.6,2),(-1.6,1.15,2),(3.6,.5,2),(4.6,1.1,3),(5.4,.5,1),(6.6,.6,2),(7.6,1.1,2),(10.6,1.1,2),(12.4,.5,2),
                                                   (14.,1.1,1),(15.6,.6,3),(18.4,1.1,2),(20.2,.5,2),(22.8,1.1,2),(25.2,.6,1),(27.8,1.1,2),(.1,2.86,1),(1.6,2.86,2),(4.,2.86,2),(-2.1,2.86,1))]
strollers('Op de kade',17,kuier,kleding,.35)
strollers('Op de golven',21,[(*golfvlak(s,o),n) for s,o,n in ((-6.4,5.2,2),(-5.4,7.4,3),(-3.4,5.4,2),(-2.6,7.6,1),(-8.4,6.4,2))],kleding,.34)
dijk = lambda x, d, o=0.: DIJK.at(DIJK.af(x,d,True)[1],o)
wandel = [(*dijk(x,d,o)[:2],0.,n) for x,d,o,n in ((1.5,-53.4,.1,1),(3.4,-46.6,-.05,2),(3.2,-37.6,.05,2),(-7.,-31.7,0.,3),(-17.6,-26.,0.,2))]
wandel += [(-5.4,-52.8,0.,2),(-9.2,-51.9,0.,1),(8.2,-35.7,0.,2),(13.2,-33.1,0.,2),(-2.2,-24.3,0.,2),(-9.4,-23.6,0.,1),(7.,-30.9,0.,2)]
strollers('In de uiterwaard',16,wandel,kleding,.39,ground=lambda x,d,z: uiterwaard(x,d)+.035)

p = city_parts()
for u,k,m in ((-.6,0,'c9503f'),(3.,1,'3f6a8f'),(7.2,0,'e2ad55'),(10.,1,'eff0ea'),(13.,0,'5e7f63'),(17.4,0,'c9503f'),(23.,1,'3f6a8f')):
    x, d, _ = brug.punt(u,HART+.32-.08*k)
    fietser(p,x,d,DEK+.02,KOERS+(pi if k else 0.),m)
for s,o,k,m in ((-11.6,1.95,0,'c9503f'),(-2.9,2.3,1,'eff0ea'),(3.4,2.05,0,'3f6a8f'),(9.6,2.2,1,'5e7f63'),(19.8,1.98,0,'e2ad55')):
    x, d, a = kade(s,o)
    fietser(p,x,d,KADE-.012,a+(pi if k else 0.),m)
for x,d,o,k,m in ((1.05,-58.4,-.11,0,'c9503f'),(1.1,-57.7,.1,0,'e2ad55'),(2.4,-49.4,.1,1,'eff0ea'),(4.5,-41.6,-.1,0,'3f6a8f'),(-1.8,-34.3,.1,1,'5e7f63'),(-2.8,-33.9,.1,1,'c9503f'),(-11.6,-29.4,-.1,0,'eff0ea'),(-20.6,-24.1,.1,1,'e2ad55')):
    X, D, a = dijk(x,d,o)
    fietser(p,X,D,uiterwaard(X,D)+.032,a+(pi if k else 0.),m,1.1)
X, D, a = dijk(1.7,-52.7,-.1)
hond(p,X,D,uiterwaard(X,D)+.03,a+.3)
for s,o in ((-10.8,.42),(-7.4,.42),(-4.6,.42),(4.,.42),(6.2,.42),(13.4,.42),(17.,.42),(20.8,.42)):
    x, d, a = kade(s,o)
    bank(p,x,d,KADE,a+pi)
for x,d,turn in ((2.3,-54.,-1.),(5.4,-39.6,.8),(-5.6,-32.9,.4)):
    bank(p,x,d,uiterwaard(x,d),turn)
for i,s in enumerate(np.arange(-.45,2.8,.62)):                                 # the terraces under the planes
    for o in (.72,1.28):
        x, d, a = kade(s+(.3 if o > 1. else 0.),o)
        tafel(p,x,d,KADE,a+lot.uniform(-.5,.5))
        if (i+(o > 1.))%2 == 0:
            parasol(p,x+.02,d+.05,KADE,('c8392c','2f6f8f')[o > 1.],.32,.62)
for s in np.arange(-19.,32.,1.45):
    x, d, _ = kade(s,.1)
    lathe(p,x,d,[(KADE+.01,.035),(KADE+.09,.03),(KADE+.1,.05),(KADE+.13,.045),(KADE+.15,.01)],'Gietijzer',7)
for x,d,turn,k in ((-3.7,-21.6,.4,1.55),(-3.,-22.,.7,1.5),(1.4,-21.3,2.9,1.5),(-5.3,-58.1,.5,1.6),(-4.5,-58.6,.2,1.55),(-6.2,-57.1,2.9,1.5),(-13.4,-34.2,2.7,1.5),(-14.2,-33.8,2.5,1.5),(10.4,-48.,.4,1.5)):
    vogel(p,x,d,RIJN-.01,turn,k,'f6f4ee','f6f4ee','e07f3f',.16)
for i in range(4):
    vogel(p,-4.9+.24*i,-57.75+.07*(i%2),RIJN-.005,.4,.62,'b7aa98','a89a88','5a4a40',.05)
for i in range(11):
    x, d = 6.6+1.9*r.random()+.28*i, -47.-3.*r.random()
    if plas(x,d) < -.5 and vrij(x,d):
        vogel(p,x,d,uiterwaard(x,d)+.05,r.uniform(0,tau),1.2,'8b7f73','5d564f','e07f3f',.1)
for x,d,turn in ((-3.4,-53.9,.6),(-4.4,-54.4,2.8),(2.6,-51.4,.2),(-7.4,-41.8,2.)):
    ooievaar(p,x,d,turn,1.15)
for x,d,z,turn in ((-1.4,-9.4,1.3,.5),(2.6,-14.4,1.7,.7),(-6.6,-13.8,1.5,2.6),(-4.8,-20.2,1.2,.2),(9.4,-24.4,2.1,2.8),(-12.,-12.6,1.8,.9)):
    meeuw(p,x,d,z,turn,1.25)
p.draw('Fietsers, terrassen en vogels',0,0,0)
for x,d,z,w,kleuren in vlaggen:
    tricolour('Vlag',x,d,z,w,kleuren,.22)


# --- Light ----------------------------------------------------------------------------------------------------------------

group('19  •  Licht')
def lantaarn(p, x, d, z, h=1.05, watt=0.):
    """A lamp post with a lantern on top."""
    p.vertical(x,d,z-.06,z+.14,.045,'Gietijzer',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.019,'Gietijzer',n=5)
    lathe(p,x,d,[(z+h,.032),(z+h+.12,.058)],'opal',4,pi/4)
    lathe(p,x,d,[(z+h+.12,.074),(z+h+.18,.012)],'Gietijzer',4,pi/4)
    if watt:
        lichten.append(((x,d,z+h-.08),watt))


def mast(p, x, d, z, koers, uit, h=1.35, watt=0.):
    """A tall street lamp with an arm over the road."""
    c, s = cos(koers)*uit, sin(koers)*uit
    p.vertical(x,d,z,z+h,.022,'Antraciet',.014,n=5)
    p.tube((x,d,z+h-.02),(x+c,d+s,z+h+.03),.014,'Antraciet',n=4)
    p.tube((x+.7*c,d+.7*s,z+h+.01),(x+1.15*c,d+1.15*s,z+h+.03),.028,'opal',n=5)
    if watt:
        lichten.append(((x+c,d+s,z+h-.08),watt))


p = city_parts()
for i,s in enumerate(np.arange(-24.6,40.,2.35)):
    if not -18.8 < s < -15.2 and not 7.8 < s < 10.2:
        x, d, _ = kade(s,.42)
        lantaarn(p,x,d,KADE,1.05,46. if -10. < s < 7. else 42. if 10. < s < 24. and i%2 else 0.)
for s,o,w in ((-10.55,3.5,0.),(-10.6,9.9,44.),(-6.2,10.35,40.),(-1.7,10.5,40.),(-14.4,4.4,44.),(-13.2,7.8,0.)):
    x, d, _ = kade(s,o)
    lantaarn(p,x,d,binnenstad(x,d),1.05,w)
for lijn,z,s,t,w in ((OPRIT,op_oprit,1.4,1,0.),(OPRIT,op_oprit,4.4,1,42.),(OPRIT,op_oprit,7.6,1,0.),(OPRIT,op_oprit,10.6,1,42.),(OPRIT,op_oprit,13.6,1,0.),
                     (MANDELA,op_mandela,LAND-9.,1,0.),(MANDELA,op_mandela,LAND-5.6,1,0.),(MANDELA,op_mandela,LAND-2.2,1,42.),(MANDELA,op_mandela,LAND+1.4,1,0.),(MANDELA,op_mandela,LAND+4.8,1,42.),(MANDELA,op_mandela,LAND+8.2,1,0.)):
    x, d, a = lijn.at(s,t*(HART+.5))
    mast(p,x,d,z(s),a-t*pi/2,.5,1.35,w)
for u,w in ((16.4,0.),(19.8,42.),(23.2,0.),(26.6,42.),(30.,0.)):
    x, d, _ = brug.punt(u,HART+.5)
    mast(p,x,d,DEK,KOERS-pi/2,.5,1.35,w)
for x,d,w in ((-5.9,1.6,40.),(.5,.6,0.),(1.9,3.4,40.),(5.5,-.2,40.)):
    lantaarn(p,x,d,binnenstad(x,d),1.05,w)
for lijn,s,o,w in ((HAVENPAD,2.6,.45,44.),(HAVENPAD,7.4,.45,44.),(HAVENPAD,12.6,.45,0.)):
    x, d, _ = lijn.at(s,o)
    lantaarn(p,x,d,uiterwaard(x,d),1.05,w)
for x,d,w in ((2.3,-61.,40.),(1.6,-54.3,44.),(3.2,-47.4,40.),(4.6,-41.6,0.),(-1.4,-34.6,40.),(-7.8,-31.8,0.),(-14.6,-28.4,40.),(-22.,-23.8,0.)):
    X, D, _ = DIJK.at(DIJK.af(x,d,True)[1],.42)
    lantaarn(p,X,D,uiterwaard(X,D),1.1,w)
p.draw('Lantaarns',0,0,0)
for (x,d,z),watt in lichten:
    lamp('Lantaarn',xyz(x,d,z),watt,.1,'ffc47c').visible_glossy = False
for s,o in ((5.6,1.3),(9.,1.3),(12.7,1.3)):                                    # light from the houseboats on their decks
    x, d, _ = HAVEN.at(s+.8,o-.7)
    lamp('Woonboot',xyz(x,d,RIJN+.75),12.,.1,'ffb86a').visible_glossy = False
for s in (-8.6,-4.6,-.6,3.4,12.4,17.6,24.):      # lights that are only there to be mirrored in the river, hardly before dusk
    x, d, _ = kade(s,.34)
    ob = lamp('Weerschijn',xyz(x,d,KADE+1.),1.,.1,'ffc47c')
    ob.visible_diffuse = ob.visible_camera = False
    for f,m in moments:
        key(ob.data,'energy',dict(day=0.,evening=3.,dusk=34.,night=48.,dawn=3.)[m],f)


def schijnwerper(van, naar, watt, maat=.3, tint='ffc689'):
    lamp('Schijnwerper',xyz(*van),watt,maat,tint,xyz(*naar)).visible_glossy = False


T = lambda u, v, z: (*as_(u*SCHAAL,v*SCHAAL),.35+SCHAAL*z)                       # around the church, u to the east from the middle of the tower
for van,naar,watt,maat in ((T(-1.7,-1.5,.5),T(-.3,-.3,3.4),46.,.3),(T(-2.1,.2,1.),T(-.4,0.,4.),40.,.3),(T(.3,-2.,1.9),T(0.,-.5,4.4),36.,.3),(T(-1.5,-1.4,4.),T(0.,0.,6.6),30.,.3),(T(.75,-1.3,4.5),T(0.,0.,6.6),26.,.3),
                           (T(0.,0.,5.3),T(0.,-.02,7.),10.,.15),(T(1.9,-2.1,.9),T(1.8,-.4,1.9),24.,.3),(T(4.,-2.4,.9),T(3.3,-.6,2.1),30.,.3),(T(5.9,-1.5,.8),T(4.9,0.,1.8),22.,.3)):
    schijnwerper(van,naar,watt,maat)
for u,v,U,h,watt in ((1.,-1.5,4.6,1.9,95.),(1.,1.5,4.6,1.9,70.),(6.2,-1.6,7.2,2.6,80.),(12.9,-1.5,9.6,1.9,95.),(12.9,1.5,9.6,1.9,70.)):
    schijnwerper(brug.punt(u,v,.4),brug.punt(U,0.,DEK+h),watt,.3,'ffe6c0')
for van,naar,watt in (((.2,5.9,1.6),(1.6,7.9,2.6),34.),((3.4,6.,1.5),(3.,8.6,1.5),26.)):
    schijnwerper(van,naar,watt)
