"""'s-Hertogenbosch • St John's Cathedral above the city wall, seen across the wet meadows of the Bossche Broek.

The view looks north-north-east, at 15 degrees, from the middle of the meadows (51.6785 N, 5.3043 E): west is on the left,
east on the right. The cathedral shows its long south side with the brick west tower on the left, the south portal under
the domed crossing tower and the choir on the right. From left to right follow a round bastion (351 degrees), the town
hall with its carillon (356), the provincial museum (2) and the cathedral (15). The station (331) is out of the picture.

Not to scale: the cathedral stands nearer and is some three times as wide as the angles between the sights allow. The
bastion, town hall and museum keep their true order on its left. It is taken to lie due east and west, turned by 12
degrees instead of 15, so that the low sun still reaches its south side. The Dommel, paths, ditches, floods, footbridge
and the small gate in the wall are composed. The cap of the west tower, the second bastion, the brick church on the
right (St James's), the fronts of town hall and museum, the towers of the new town and the villages on the horizon are
drawn from memory.
"""
from math import acos, atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 11., 190., 2.75
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from civic import archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments, sunrise, sunset

lot, lens = Random(1185), bd.Lens()
WATER, WEI, PAD, WAL = -1.04, -.82, -.7, .42       # water, meadow, footpath and rampart. The streets lie at 0
K, GIRO, DOM = .13, radians(12.), (.35,2.4)        # the cathedral is drawn in metres. DOM is the middle of its axis


# --- Materials ------------------------------------------------------------------------------------------------------------

def metsel(name, tone, shade, w, h, grof=(2.2,2.4,3.), diep=.012):
    """Masonry with courses of w x h that follow every wall, whatever its bearing."""
    nt = city_bond(surface(name,tone,.82,texture=(shade,grof,diep))).node_tree
    add, link, steen = nt.nodes.new, nt.links.new, nt.nodes['Brick Texture']
    steen.inputs['Brick Width'].default_value, steen.inputs['Row Height'].default_value = w,h
    steen.inputs['Mortar Size'].default_value = .04*h
    plek, deel, kant, een, dot, hoog, uv = (add('ShaderNode'+k) for k in ('NewGeometry','SeparateXYZ','CombineXYZ','VectorMath','VectorMath','SeparateXYZ','CombineXYZ'))
    min_ = add('ShaderNodeMath')
    min_.operation, min_.inputs[1].default_value = 'MULTIPLY',-1.
    een.operation, dot.operation = 'NORMALIZE','DOT_PRODUCT'
    for a,b in ((plek.outputs['True Normal'],deel.inputs[0]),(deel.outputs[1],min_.inputs[0]),(min_.outputs[0],kant.inputs[0]),(deel.outputs[0],kant.inputs[1]),
                (kant.outputs[0],een.inputs[0]),(plek.outputs['Position'],dot.inputs[0]),(een.outputs[0],dot.inputs[1]),(plek.outputs['Position'],hoog.inputs[0]),
                (dot.outputs['Value'],uv.inputs[0]),(hoog.outputs[2],uv.inputs[1]),(uv.outputs[0],steen.inputs['Vector'])):
        link(a,b)
    return name


STEEN, LICHT, GRIJS = metsel('Natuursteen','ddd0b6','b3a68c',.17,.075,(1.1,1.2,.8)), metsel('Natuursteen licht','eee4cd','cfc2a5',.15,.07,(2.,2.,1.2)), metsel('Natuursteen grijs','b9ae9a','91866f',.17,.075,(1.4,1.5,1.))
TOREN = metsel('Baksteen toren','ab6e55','85503f',.13,.045,(1.6,1.7,1.2))
MUREN = [metsel(*q,.17,.06) for q in (('Baksteen','a2604a','7a4334'), ('Baksteen donker','845144','5f3a31'), ('Baksteen licht','bd8b6c','976a4b'), ('Baksteen bruin','967056','6c503d'), ('Baksteen geel','d3b88f','ac9166'))]
STADSMUUR = metsel('Stadsmuur','a06b51','7a4c3a',.2,.062,(1.1,1.3,1.8),.016)
for name,tone,shade in (('Wit','f4f0e6','dad4c6'), ('Creme','ecdfc4','cfbf9d'), ('Hardsteen','b5b2a8','8b887e'), ('Hout','a07d56','705439'), ('Vlonder','b3946a','856a48'),
                        ('Beton','c9c3b6','a29b8d'), ('Baal','d9bd72','ad8f47')):
    surface(name,tone,.8,texture=(shade,(2.2,2.4,2.8),.01))
LEI = 'Leien'
for name,tone,shade,course in (('Leien','66727f','46525f',.07), ('Leien huis','5b6672','3e4954',.085)):
    city_bond(surface(name,tone,.6,texture=(shade,(1.2,1.4,2.1),.02)),course=course)
for name,tone,shade in (('Pannen','b9674b','874937'), ('Pannen licht','c77c5a','955a40'), ('Pannen donker','955344','693a30'), ('Pannen oud','a9705a','78503f'), ('Pannen zwart','585f66','3b3e45')):
    city_pantiles(name,tone,shade,rib=.1,course=.075)
for name,tone,rough,metal in (('Gietijzer','2c3536',.45,.35), ('Lood','8d9ba2',.5,.25), ('Goud','f0bd55',.3,.7), ('Donker','37353a',.9,0.), ('Galmgat','4a4a52',.8,0.),
                              ('Deur','6d3a2a',.6,0.), ('Zink','9aa3a8',.45,.2), ('Doek','fbf3e0',.7,0.), ('Boot rood','c23c2b',.4,.03), ('Boot geel','eeb52f',.4,.03), ('Boot blauw','2f6f9f',.4,.03)):
    surface(name,tone,rough,metal)


def gloed(name, tone, glas=None, **kracht):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,tone,.6 if glas is None else .22,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',kracht[m],f)


gloed('Kerkraam','ffb260','4b5965',day=.015,evening=.12,dusk=.7,night=.95,dawn=.12)
gloed('Kerkraam donker','f0a050','3d4954',day=.01,evening=.05,dusk=.35,night=.5,dawn=.06)
gloed('Wijzerplaat','ffe2a8','f2e6c4',day=.03,evening=.3,dusk=1.2,night=1.6,dawn=.4)
gloed('Lampje','ffdf9e','fff1d2',day=.1,evening=1.4,dusk=3.4,night=4.4,dawn=1.)
RUITEN = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey')
lichten = []


# --- Frames, lines and grids ----------------------------------------------------------------------------------------------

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


def glad(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Lijn:
    """A smooth line through (x, d) points. Offsets are metres to its left."""
    def __init__(self, punten, stap=.4):
        weg = np.array(bd._walk(punten,stap))
        self.p, self.t = weg[:,:2], weg[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lengte = float(self.s[-1])

    def at(self, s, o=0.):
        """The point o metres to the left after s metres, and the course there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def bij(self, x, d):
        """How far along the line it comes closest to a point."""
        return float(self.af(x,d,True)[1])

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


def in_beeld(x, d, extra=3.4):
    """Within the widest view, with room for the outer tabs."""
    return np.abs(x) < np.vectorize(lens.reach)(d)+extra


# --- The meadows ----------------------------------------------------------------------------------------------------------

group('09  •  Bossche Broek')


def muur_d(x):
    """The city wall: a long, slightly bowed line."""
    return -12.6+.0042*x*x


BASTIONS = (-15.7,2.8), (10.4,2.5)         # middle and radius
POORT = -7.4                                # a small gate in the wall
muurlijn = []
x = -36.
for m,r in (*BASTIONS,(99.,0.)):
    while x < min(m-r-.2,36.):
        muurlijn.append((x,muur_d(x)))
        x += 1.
    if m < 90.:
        muurlijn += [(m-r*cos(pi*i/26),muur_d(m)-r*sin(pi*i/26)) for i in range(27)]
        x = m+r+.6
DOMMEL = Lijn([(9.8,-94.),(7.4,-79.),(3.4,-69.5),(.3,-62.5),(-.4,-56.5),(2.4,-51.),(5.2,-46.8),(4.8,-42.4),(1.4,-38.6),(-4.2,-35.6),(-9.6,-32.2),(-14.,-27.),(-19.,-21.8),(-27.,-18.2),(-42.,-15.4)])
PADEN = [Lijn(q) for q in (
    [(-4.4,-94.),(-4.7,-79.),(-5.6,-69.),(-5.3,-60.),(-3.6,-52.6),(-.8,-47.),(2.,-44.9),(3.2,-44.7)],                                  # from the viewer to the footbridge
    [(7.3,-44.4),(9.4,-43.4),(11.,-39.6),(10.5,-34.6),(8.8,-30.),(9.3,-25.),(8.9,-20.6),(6.2,-17.4),(2.4,-16.2)],                      # and on to the wall
    [(-34.,-10.4),(-24.,-12.),(-20.,-13.6),(-17.4,-16.6),(-14.2,-16.8),(-11.6,-14.6),(-6.,-15.2),(2.4,-16.2),(7.,-15.2),(9.4,-16.4),(11.8,-16.3),(14.4,-13.9),(22.,-12.8),(34.,-9.8)],
    [(POORT,-12.9),(POORT,-15.)])]
SLOTEN = [Lijn(q) for q in (
    [(12.8,-76.),(13.4,-52.),(12.8,-34.),(12.4,-18.6)], [(19.4,-70.),(18.6,-44.),(17.6,-17.)], [(26.,-56.),(24.6,-34.),(23.4,-15.4)], [(13.4,-47.5),(20.,-46.),(34.,-42.)],
    [(-10.4,-80.),(-11.6,-56.),(-12.2,-34.)], [(-17.8,-68.),(-18.2,-40.),(-18.4,-25.)], [(-11.8,-53.),(-18.,-51.5),(-32.,-47.)])]
# The floods: middle, half sizes, depth.
PLASSEN = ((-1.,-24.6,8.6,6.8,.46),(5.4,-25.6,5.,6.4,.4),(-8.2,-28.6,4.6,4.,.34),(15.2,-25.,2.6,5.6,.3),(21.4,-24.,2.8,5.,.3),(-23.4,-30.,4.6,5.6,.32),
           (-15.4,-40.,2.6,5.,.24),(9.4,-51.,2.8,2.8,.26),(16.2,-53.,2.6,4.6,.26),(-8.6,-58.,2.6,4.6,.27),(-14.6,-62.,2.6,6.,.26),(22.6,-52.,3.4,5.,.26))
EILANDEN = ((-5.4,-21.6,1.5,.55,.42),(5.9,-29.,1.7,.6,.44),(7.2,-22.4,1.,.5,.4),(-8.2,-25.8,1.3,.7,.4),(1.1,-30.6,1.2,.4,.4),(-3.4,-29.4,.9,.35,.36))      # dry spots in the flood


def breed(s):
    """Half the width of the Dommel."""
    return np.interp(s,(0.,30.,52.,66.,90.,130.),(2.3,1.9,1.45,1.2,1.05,1.2))


def broek(x, d):
    """The height of the wet meadows, also under water."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    grof, bult = bd._fractal(.4*x+3.1,.33*d-1.7,5), bd._fractal(1.15*x,.95*d,11,3)
    z = WEI+.05*grof+.03*bult
    a, b = x+1.7*bd._fractal(.3*x,.26*d,21,3), d+1.9*bd._fractal(.3*x+9.,.26*d,22,3)
    nat = 0.
    for u,v,r,l,h in PLASSEN:
        nat = np.maximum(nat,h*np.exp(-(((a-u)/r)**2+((b-v)/l)**2)**2*(1.+.5*grof)))
    z = z-nat*(1.+.75*bult+.35*grof)      # hummocks stand out of the shallow water
    for u,v,r,l,h in EILANDEN:
        z = z+h*np.exp(-(((a-u)/r)**2+((b-v)/l)**2)**2)
    for weg in PADEN:
        t = glad((np.abs(weg.af(x,d))-.55)/.9)
        z = PAD-.05+(z-PAD+.05)*t
    af, mee = DOMMEL.af(x,d,True)
    z = np.minimum(z,np.interp(np.abs(af)-breed(mee),(-2.3,-.7,0.,.2,.55,1.1),(-2.2,-1.6,WATER,-.92,-.78,9.)))
    for sloot in SLOTEN:
        z = np.minimum(z,np.interp(np.abs(sloot.af(x,d)),(0.,.26,.46,.8,1.2),(-1.35,WATER,-.88,-.77,9.)))
    return z


def grond(x, d):
    return float(broek(np.array([x]),np.array([d]))[0])


def grasmat(name):
    """Pasture, sedge, mown strips and flowers in one material. The attributes say what grows where."""
    g = bd._Graph(surface(name,'86a04e',.92))
    merk = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
    deel = lambda ruis, laag, hoog, a=0., b=1.: g.node('MapRange',ruis,laag,hoog,a,b).outputs[0]
    groen = g.blend(deel(g.noise(.9,4.),.34,.66),color('5f8a3a'),color('8fb04f'))
    groen = g.blend(deel(g.noise(.33,3.),.48,.7,0.,.6),groen,color('b3b758'))
    groen = g.blend(deel(g.noise(1.05,5.,(1.,.7,1.)),.53,.63,0.,.55),groen,color('4c7434'))
    groen = g.blend(deel(g.noise(2.7,5.),.56,.68,0.,.5),groen,color('a7ab57'))
    groen = g.blend(deel(g.noise(7.5,3.),.5,.74,0.,.5),groen,color('456a30'))
    zwad = g.math('PINGPONG',g.math('ADD',merk('Streep'),g.math('MULTIPLY',g.noise(1.3,3.),.34)),.5)
    kort = g.blend(deel(g.noise(3.2,4.),.36,.66),color('97b056'),color('b1c069'))
    kort = g.blend(g.math('MULTIPLY',deel(zwad,.36,.45),deel(g.noise(4.4,3.),.3,.5,.35,1.)),kort,color('cdbf7a'))
    groen = g.blend(g.math('MULTIPLY',merk('Perceel'),.5),groen,g.blend(deel(g.noise(1.6,4.),.35,.65),color('4f7a34'),color('789a44')))
    out = g.blend(deel(g.math('MULTIPLY_ADD',g.noise(1.7,5.),.6,g.math('SUBTRACT',merk('Maai'),.3)),.4,.6),groen,kort)
    zegge = g.blend(deel(g.noise(4.2,4.),.36,.66),color('7c8040'),color('b8a457'))
    rand_ = deel(g.math('MULTIPLY_ADD',g.noise(2.1,5.),.8,g.math('SUBTRACT',merk('Zegge'),.4)),.36,.6)
    out = g.blend(rand_,out,zegge)
    for k,(tint,maat,drempel) in enumerate((('f4d23c',17.,.6),('f7f3e4',21.,.63),('cf7fb0',15.,.65))):
        stip = g.math('MULTIPLY',deel(g.noise(maat,1.5),drempel,drempel+.06),deel(merk('Bloei'),.1+.2*k,.45+.2*k))
        out = g.blend(stip,out,color(tint))
    out = g.blend(merk('Nat'),out,g.blend(deel(g.noise(5.,3.),.4,.62),color('4c5a30'),color('7a7748')))
    g.set(g.bs.inputs['Base Color'],out)
    bobbel = g.node('Bump')
    bobbel.inputs['Strength'].default_value, bobbel.inputs['Distance'].default_value = .3,.03
    g.nt.links.new(g.noise(9.,4.),bobbel.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bobbel.outputs[0])


grasmat('Broek')
# What grows where: middle, half sizes, strength.
ZEGGE = ((-8.,-26.,3.4,2.4,1.),(8.,-32.4,2.4,2.6,.8),(-14.4,-37.,2.2,6.,.9),(-21.,-20.,4.,2.6,1.),(9.6,-56.,2.8,3.,1.),(-8.6,-64.,2.6,5.,1.),(15.4,-23.,2.,4.,.9),(22.,-30.,3.2,6.,.9),(1.6,-54.6,1.6,2.6,.8),
         (-2.2,-63.,1.6,3.4,.7),(-15.,-60.,2.,8.,.9),(5.4,-63.4,3.,3.,.9),(21.,-52.,3.,7.,.8),(-24.,-42.,3.6,6.,.8),(2.2,-33.2,3.,1.2,.7))
BLOEI = ((-2.6,-47.4,2.2,3.,.9),(-7.,-50.,2.2,4.,1.),(7.4,-49.,2.4,2.2,1.),(-7.6,-36.6,2.6,1.2,.8),(-6.6,-70.,2.6,6.,1.),(9.6,-64.,2.6,5.,1.),(-1.,-18.,6.,1.2,.7),(16.,-40.,2.,5.,.8),(-1.8,-58.,1.4,5.,.9),(-22.,-56.,5.,6.,.9),(20.,-62.,5.,5.,.9))
vlek = lambda lijst, x, d: np.clip(sum(k*np.exp(-(((x-u)/r)**2+((d-v)/l)**2)**1.5) for u,v,r,l,k in lijst),0.,1.)


def maaien(x, d):
    """The mown parcels between the ditches, with soft edges, and the metres across their swaths."""
    zacht = lambda *ruimte: np.prod([glad(q/.9) for q in ruimte],0)
    a, b, c, e = (sloot.af(x,d) for sloot in (SLOTEN[0],SLOTEN[1],SLOTEN[4],SLOTEN[5]))
    p, r = PADEN[1].af(x,d), DOMMEL.af(x,d)
    delen = (zacht(-a-.8,b-.8,-32.6-d,d+46.6), zacht(-a-.8,b-.8,-57.-d), zacht(c-.8,-e-.8,d+51.6,-45.6-d), zacht(p-.8,-r-2.2,-32.8-d,x-2.6,d+42.))
    return np.max(delen,0), np.where(delen[3] > .02,(x+.24*d)/1.25,(x+.05*d)/1.3)


ob, x, d, z = terrein('Sedge meadow',*rooster(np.arange(-34.,34.1,.31),np.arange(-83.,-7.5,.33)),broek,
                      lambda x,d,z: in_beeld(x,d)&(d < muur_d(x)+.34),'Broek')
kort, streep = maaien(x,d)
perceel = np.where(DOMMEL.af(x,d) > 0,np.where(SLOTEN[4].af(x,d) > 0,np.where(SLOTEN[5].af(x,d) > 0,.9,.2),.55),np.where(SLOTEN[0].af(x,d) > 0,.3,np.where(SLOTEN[1].af(x,d) > 0,.8,.1)))
kenmerk(ob,Perceel=perceel,Nat=1-glad((z-WATER-.015)/.1),Zegge=vlek(ZEGGE,x,d),Bloei=vlek(BLOEI,x,d),Maai=kort,Streep=streep)


def golf(x, d):
    h = np.sin(.7*x+.9*d)+.6*np.sin(.35*x-1.1*d)
    return .0035*np.cos(1.3*x-1.1*d+h)+.002*np.sin(2.9*x+2.3*d+.8*h)


ob, x, d, z = terrein('Dommel en plassen',*rooster(np.arange(-34.,34.1,.3),np.arange(-83.,-13.4,.3)),lambda x,d: WATER+golf(x,d),
                      lambda x,d,z: (broek(x,d) < WATER+.05)&in_beeld(x,d),'Fjord')
u = x*np.vectorize(lens.scale)(d)
licht = lambda plek: np.exp(-((u-plek)/(.7+.02*np.maximum(0.,-d)))**2)
kenmerk(ob,Ondiep=np.clip((broek(x,d)-WATER+.24)/.26,0.,1.),Avond=licht(sunset),Ochtend=licht(sunrise))
g = bd._Graph(material('Fjord'))
g.nt.nodes['Bump'].inputs['Distance'].default_value = .012
g.bs.inputs['Roughness'].default_value = .06
helling = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
helling.elements[0].color, helling.elements[1].color = color('35545c'), color('7b9ba0')
merk = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
korrel = lambda maat, laag, hoog: g.node('MapRange',g.noise(1.,2.6,maat),laag,hoog).outputs[0]
g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',merk('Ondiep'),.6),g.bs.inputs['Base Color'].links[0].from_socket,color('8c8a5a')))
pad = g.math('ADD',g.math('MULTIPLY',merk('Avond'),g.daily(dict(day=0.,evening=.55,dusk=.06,night=0.,dawn=0.))),
             g.math('MULTIPLY',merk('Ochtend'),g.daily(dict(day=0.,evening=0.,dusk=0.,night=0.,dawn=.45))))
g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',pad,korrel((1.6,4.6,1.),.52,.72)))
g.bs.inputs['Emission Color'].default_value = color('ffc98a')

surface('Wilgenbast','8d8272',.95,texture=('5a5046',(7.,7.,2.2),.05))
surface('Schelppad','d6cbb4',.9,texture=('b3a58a',(1.8,1.8,1.8),.006))
for k,weg in enumerate(PADEN):
    b, h = .37, PAD+.006*k                # a hair apart where they meet
    n = max(2,round(weg.lengte/.45))
    ps = [weg.at(weg.lengte*i/n) for i in range(n+1)]
    vs = [xyz(x-sin(a)*o,d+cos(a)*o,z) for x,d,a in ps for o,z in ((b+.04,h-.1),(b,h),(0.,h+.012),(-b,h),(-b-.04,h-.1))]
    mesh('Road bed',vs,[(i*5+j+1,(i+1)*5+j+1,(i+1)*5+j,i*5+j) for i in range(n) for j in range(4)],'Schelppad')


# --- The city wall --------------------------------------------------------------------------------------------------------

group('10  •  Stadsmuur')


def strijk(p, lijn, profiel, m):
    """Sweep a profile of (metres outwards, height) along a line that runs to the right. It goes up on the outside."""
    q = np.array(lijn,float)
    t = np.diff(q,axis=0)
    t /= np.hypot(*t.T)[:,None]
    n = np.stack([t[:,1],-t[:,0]],1)
    a, b = np.vstack([n[:1],n]), np.vstack([n,n[-1:]])
    n = (a+b)/(1+(a*b).sum(1))[:,None]
    k = len(profiel)
    p.add([(x+o*u,d+o*v,z) for (x,d),(u,v) in zip(q,n) for o,z in profiel],
          [(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(len(q)-1) for j in range(k-1)],m)


g = bd._Graph(material(STADSMUUR))         # repairs, dark runs below the coping, moss at the foot
deel = lambda ruis, laag, hoog, a=0., b=1.: g.node('MapRange',ruis,laag,hoog,a,b).outputs[0]
hoogte = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
kleur = g.bs.inputs['Base Color'].links[0].from_socket
kleur = g.blend(deel(g.noise(.55,3.),.52,.62,0.,.62),kleur,color('c08e6c'))
kleur = g.blend(deel(g.noise(.9,4.),.56,.7,0.,.6),kleur,color('6c463a'))
kleur = g.blend(g.math('MULTIPLY',deel(g.noise(1.,3.,(3.4,3.4,.28)),.5,.72),deel(hoogte,-.7,.5,.12,.6)),kleur,color('54403a'))
kleur = g.blend(g.math('MULTIPLY',deel(g.noise(1.9,4.),.34,.6),deel(hoogte,-.84,-.36,.85,0.)),kleur,color('6d7a45'))
g.set(g.bs.inputs['Base Color'],kleur)
p = city_parts()
strijk(p,muurlijn,[(.36,-1.3),(.3,-.84),(.1,-.2)],STADSMUUR)
strijk(p,muurlijn,[(.1,-.2),(.17,-.18),(.17,-.11),(.1,-.08)],'Hardsteen')
strijk(p,muurlijn,[(.1,-.08),(.1,.42)],STADSMUUR)
strijk(p,muurlijn,[(.1,.42),(.16,.42),(.16,.5),(-.26,.5),(-.26,.42),(-.2,.42)],'Hardsteen')
strijk(p,muurlijn,[(-.2,.42),(-.2,.3)],STADSMUUR)


def boogje(f, u, z, w, h, b=.07, m='Hardsteen', donker=True):
    """A round-headed opening in the brick, with a frame of stone blocks."""
    n, r = 8, w/2
    rand = [(u-r,z),(u+r,z),*[(u+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]]
    if donker:
        f.face([(a,-.012,c) for a,c in rand],'Donker')
    for s in (-1,1):
        f.block(u+s*(r+b/2),-.03,z+(h-r)/2,b,.09,h-r,m)
    archivolt(f,u,-.012,z+h-r,r,r,b,.065,m,n,0,pi)


lengte = [0.]
for (a,b),(c,e) in zip(muurlijn,muurlijn[1:]):
    lengte.append(lengte[-1]+hypot(c-a,e-b))
for s in np.arange(1.2,lengte[-1]-1.,2.75):  # shallow piers, and between them small openings of the casemates
    x, d = (float(np.interp(s,lengte,q)) for q in zip(*muurlijn))
    X, D = (float(np.interp(s+.05,lengte,q)) for q in zip(*muurlijn))
    vlakte = Vak(p,x,d,0.,atan2(D-d,X-x))
    krom = any(abs(x-m) < r+.7 for m,r in BASTIONS)
    if not krom:
        vlakte.add([(a,v,z) for z,v in ((-.92,-.42),(-.3,-.25),(-.21,-.12)) for a in (-.2,.2)],[(0,1,3,2),(2,3,5,4)],STADSMUUR)
        vlakte.add([(a,v,z) for a in (-.2,.2) for z,v in ((-.92,-.42),(-.3,-.25),(-.21,-.12),(-.21,0.),(-.92,0.))],[(4,3,2,1,0),(5,6,7,8,9)],STADSMUUR)
for m,r in BASTIONS:
    for a in (-.72,-.24,.24,.72):
        f = Vak(p,m+(r+.1)*sin(a),muur_d(m)-(r+.1)*cos(a),0.,a)
        boogje(f,0.,.1,.2,.24,.05)
poort = Vak(p,POORT,muur_d(POORT)-.36,0.,0.)   # a small gate to the meadows
poort.block(0,.17,-.62,.86,.34,.92,STADSMUUR)
poort.block(0,.15,-.13,.96,.4,.07,'Hardsteen')
boogje(poort,0.,PAD,.36,.48,.08)
poort.block(.1,-.03,PAD+.16,.15,.03,.32,'Deur')
p.draw('Stadsmuur',0,0,0)
surface('Walgras','7f9c4c',.92,texture=('5c7a37',(1.4,1.4,1.4),.02))
curtine = [(x,muur_d(x)) for x in np.arange(-36.,36.1,1.)]
wal = city_parts()
strijk(wal,curtine,[(-2.5,-.03),(-1.6,WAL),(-.19,WAL)][::-1],'Walgras')
for m,r in BASTIONS:
    c = m, muur_d(m)+.4
    boog_ = [(m-(r-.19)*cos(pi*i/26),muur_d(m)-(r-.19)*sin(pi*i/26),WAL-.006) for i in range(27)]
    wal.add([(*c,WAL-.006),(m-r+.19,c[1],WAL-.006),*boog_,(m+r-.19,c[1],WAL-.006)],[(0,i,i+1) for i in range(1,29)],'Walgras')
wal.draw('Bank',0,0,0)


def in_stad(x, d):
    """Where the streets of the kit begin."""
    return d > (7.4 if abs(x) < 9.6 else -1.4 if x > 0 else -1.4 if x < -17. else 5.2)


PLEIN = (-6.3,-7.4,8.,-.6)                # the Parade, the square south of the cathedral
g = bd._Graph(surface('Straatwerk','a98a76',.86))
merk = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
steen = g.blend(g.node('MapRange',g.noise(2.4,4.),.35,.65,0.,1.).outputs[0],color('96705c'),color('b08a72'))
steen = g.blend(merk('Plein'),steen,g.blend(g.node('MapRange',g.noise(1.7,4.),.35,.65,0.,1.).outputs[0],color('cdbb9a'),color('dfd0b2')))
g.set(g.bs.inputs['Base Color'],g.blend(merk('Tuin'),steen,g.blend(g.node('MapRange',g.noise(2.,4.),.35,.65,0.,1.).outputs[0],color('5f8a3c'),color('86a550'))))
ob, x, d, z = terrein('Road bed',*rooster(np.arange(-36.,36.1,.4),np.arange(-10.6,9.,.4)),lambda x,d: np.zeros(np.shape(x)),
                      lambda x,d,z: (d > muur_d(x)+2.1)&~np.vectorize(in_stad)(x,d-.8)&in_beeld(x,d,3.),'Straatwerk')
kenmerk(ob,Plein=((x > PLEIN[0])&(x < PLEIN[2])&(d > PLEIN[1])&(d < PLEIN[3]))*1.,
        Tuin=((x > -13.2)&(x < -7.6)&(d < -6.2))*1.+((x > 7.2)&(d > -1.2)&(x < 9.8))*1.)


# --- Gothic parts, in metres of the real building ---------------------------------------------------------------------------

group('11  •  Sint-Janskathedraal')


def omtrek(u, z, w, h, n=5, k=1.):
    """Outline of a pointed opening with its sill at z. k is the radius of its arcs in widths."""
    r = k*w
    a = acos((r-w/2)/r)
    s = z+h-r*sin(a)
    rechts = [(u+w/2-r+r*cos(a*i/n),s+r*sin(a*i/n)) for i in range(n+1)]
    return [(u-w/2,z),(u+w/2,z),*rechts,*[(2*u-x,y) for x,y in rechts[-2::-1]]]


def ruit(f, u, y, z, w, h, m, n=5, k=1.):
    f.face([(a,y,b) for a,b in omtrek(u,z,w,h,n,k)],m)


def dagkant(f, u, y, z, w, h, b, e, m=LICHT, n=5, k=1.):
    """A moulding of width b around a pointed opening, standing e out of the wall."""
    lijnen = [o[1:]+o[:1] for o in (omtrek(u,z,w,h,n,k),omtrek(u,z,w+2*b,h+1.5*b,n,k))]
    n = len(lijnen[0])
    f.add([(a,y-s,c) for lijn,s in ((0,0.),(0,e),(1,e),(1,0.)) for a,c in lijnen[lijn]],
          [(q*n+j,(q+1)*n+j,(q+1)*n+j+1,q*n+j+1) for q in range(3) for j in range(n-1)],m)


def ring(f, u, y, z, r, b, m=LICHT, n=12, e=.3):
    archivolt(f,u,y,z,r-b,r-b,b,e,m,n,0,tau)


def venster(f, u, y, z, w, h, delen=3, glas=None, b=.42, k=1., dorpel=True):
    """A traceried window: glass, mullions, circles in the head, a moulding and a sill."""
    ruit(f,u,y-.1,z,w,h,glas or lot.choice(('Kerkraam','Kerkraam','Kerkraam donker')),5,k)
    dagkant(f,u,y,z,w,h,b,.6,LICHT,5,k)
    if dorpel:
        f.block(u,y-.35,z-.3,w+1.2,1.,.5,LICHT)
    voet = h-.8*w*sqrt(k)
    for i in range(1,delen):
        f.block(u+(i/delen-(.5 if delen%2 else .515))*w,y-.27,z+voet/2+.1*w,.26,.3,voet+.2*w,LICHT)
    ring(f,u,y-.44,z+voet+.24*w,.22*w,.24,n=10)
    if delen > 2:
        for s in (-1,1):
            ring(f,u+s*.26*w,y-.44,z+voet-.03*w,.135*w,.2,n=8)


def wimberg(f, u, y, z, w, h, m=STEEN, hogels=3):
    """An ornamental gable: a plate with a trefoil, raking mouldings with crockets, a finial."""
    a = w/2
    polygon(f,[(u-a,z),(u+a,z),(u,z+h)],y,.4,m)
    ring(f,u,y-.18,z+.3*h,.17*w,.2,n=9,e=.2)
    f.face([(u+.14*w*cos(tau*i/9),y-.05,z+.3*h+.14*w*sin(tau*i/9)) for i in range(9)],'Donker')
    for s in (-1,1):
        f.tube((u+s*(a+.2),y-.02,z-.1),(u,y-.02,z+h+.2),.26,LICHT,n=4)
        for i in range(hogels):
            t = (i+.8)/(hogels+.6)
            f.block(u+s*a*(1-t)+s*.25,y-.02,z+h*t+.35,.5,.42,.5,LICHT)
    lathe(f,u,y+.1,[(z+h,.16),(z+h+.7,.2),(z+h+1.,.55),(z+h+1.3,.5),(z+h+1.9,.08)],LICHT,6)


def pinakel(t, u, v, z, w, h, m=LICHT, turn=0., hogels=3):
    """A pinnacle with small gables, crockets and a finial."""
    q = Vak(t,u,v,z,turn)
    q.block(0,0,.2*h,w,w,.4*h,m)
    frieze(q,0,0,[(.38*h,1.35*w,1.35*w),(.42*h,1.35*w,1.35*w),(.46*h,.84*w,.84*w),(.93*h,.16*w,.16*w)],m)
    for i in range(hogels):
        k = .54+.36*i/max(1,hogels)
        r = .4*w*(1.-(k-.46)/.5)+.1*w
        q.block(0,0,k*h,2.8*r,.36*r,.28*w,m)
        q.block(0,0,k*h,.36*r,2.8*r,.28*w,m)
    lathe(q,0,0,[(.92*h,.1*w),(.955*h,.34*w),(h,.06*w)],m,5)


def beer(f, u, y, w, trappen, m=STEEN, helling=1.3):
    """A buttress on the wall v = y. trappen lists (height, projection) from the ground up."""
    o = [(y,-3.),(y-trappen[0][1],-3.)]
    for (h,e),(_,g) in zip(trappen,[*trappen[1:],(0.,0.)]):
        o += [(y-e,h),(y-g,h+helling*(e-g))]
    n = len(o)
    f.add([(u+s*w/2,v,z) for s in (-1,1) for v,z in o],
          [tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)


def luchtboog(f, u, y0, z0, y1, z1, b=.8, dik=1., beelden=0, n=7):
    """A flying buttress from (y0, z0) on the pier up to (y1, z1) on the wall, with small figures sitting on it."""
    mix = lambda a, c, t: a+(c-a)*t
    ps = [(mix(y0,y1,i/n),mix(z0,z1,i/n)) for i in range(n+1)]
    lo = [(y,z-dik-2.4*(1-sqrt(1-(1-i/n)**2))) for i,(y,z) in enumerate(ps)]
    for (a,c),(e,g_),(p_,r),(s,t) in zip(ps,ps[1:],lo,lo[1:]):
        f.face([(u-b/2,a,c),(u+b/2,a,c),(u+b/2,e,g_),(u-b/2,e,g_)],LICHT)
        f.face([(u+b/2,p_,r),(u-b/2,p_,r),(u-b/2,s,t),(u+b/2,s,t)],STEEN)
        f.face([(u-b/2,p_,r),(u-b/2,a,c),(u-b/2,e,g_),(u-b/2,s,t)],STEEN)
        f.face([(u+b/2,a,c),(u+b/2,p_,r),(u+b/2,s,t),(u+b/2,e,g_)],STEEN)
    for i in range(beelden):
        t = (i+.75)/(beelden+.5)
        y, z, h = mix(y0,y1,t), mix(z0,z1,t), 1.55*lot.uniform(.9,1.12)
        lathe(f,u,y,[(z-.1,.42),(z+.35*h,.4),(z+.62*h,.36),(z+.7*h,.18),(z+.86*h,.27),(z+h,.1)],LICHT if i%3 else GRIJS,6)


def borstwering(f, u0, u1, y, z, h, stap=1., m=LICHT):
    """A pierced parapet along v = y."""
    n = max(1,round(abs(u1-u0)/stap))
    u, w = (u0+u1)/2, abs(u1-u0)
    f.block(u,y,z+.1*h,w,.36,.2*h,m)
    f.block(u,y,z+.92*h,w,.44,.16*h,m)
    for i in range(n+1):
        f.block(u0+(u1-u0)*i/n,y,z+.53*h,.3,.26,.66*h,m)


def dak(q, u0, u1, l, h, rise, m, over=.7, kam=1.3, rijen=0):
    """A steep roof with its ridge along u over a body l deep, with a crest and rows of small dormers."""
    k, b, e, top = 2*rise/l, l/2+over, h-2*rise/l*over, h+rise
    for s in (-1,1):
        a, c = (u0,u1)[::1 if s < 0 else -1]
        q.face([(a,s*b,e),(c,s*b,e),(c,0,top),(a,0,top)],m)
        q.face([(a,s*b,e-.5),(c,s*b,e-.5),(c,s*b,e),(a,s*b,e)],LICHT)
    q.tube((u0,0,top),(u1,0,top),.22,'Lood',n=5)
    for i in range(round((u1-u0)/kam)):
        q.block(u0+(i+.5)*kam,0,top+.4,.22,.14,.7,'Lood')
    for j in range(rijen):
        z = h+rise*(.26+.3*j)
        n = round((u1-u0)/(6.4 if j else 4.6))
        for i in range(n):
            u, v = u0+(i+.5+.25*(j%2))*(u1-u0)/n, -(top-z)/k
            if u < u1-1.5:
                q.face([(u-.6,v-.05,z),(u+.6,v-.05,z),(u+.6,v-.05,z+1.1),(u,v-.05,z+1.8),(u-.6,v-.05,z+1.1)],'Donker')
                for s in (-1,1):
                    q.face([(u+s*.8,v-.25,z+.95),(u,v-.25,z+2.05),(u,v+2.05/k,z+2.05),(u+s*.8,v+.95/k,z+.95)][::s],m)


def beeld(q, u, v, z, h, m=LICHT):
    lathe(q,u,v,[(z,.16*h),(z+.45*h,.125*h),(z+.7*h,.17*h),(z+.82*h,.07*h),(z+.86*h,.1*h),(z+.95*h,.08*h),(z+h,.02*h)],m,6)


def zijden(q, w, l, grens=-.3):
    """The walls of a body of w x l that show now or from the last tab: frame, length, distance to the axis, number."""
    X = q.punt(0.,0.)[0]/distance
    for k in range(4):
        a = q.hoek+k*pi/2
        if cos(a)-X*sin(a) > grens:
            yield Vak(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


# --- St John's -------------------------------------------------------------------------------------------------------------

GOOT, NOK, ZIJ = 28.5, 42., 14.4           # eaves and ridge of the nave, eaves of the aisles
BEREN = [14.6+6.3*i for i in range(8)]     # the eight buttresses of the nave, each with six figures on its arch
KRUIS, KOOR = 68., 97.                     # the crossing and the centre of the apse


def westtoren(M):
    """The brick tower: three stages, a pierced parapet, an octagon with the clock and a leaden cap."""
    t = Vak(M,7.25,0)
    for z0,z1,w in ((-3.,21.,14.8),(21.,35.6,14.4),(35.6,50.,14.)):
        t.block(0,0,(z0+z1)/2,w,w,z1-z0,TOREN)
        frieze(t,0,0,[(z1-.5,w+.1,w+.1),(z1-.1,w+1.1,w+1.1),(z1+.35,w+1.1,w+1.1),(z1+.7,w-.2,w-.2)],LICHT)
        for s in (-1,1):                  # two buttresses at every corner, dressed with stone
            for o in (-1,1):
                for a,c,p_,q_ in ((s*(w/2-1.1),o*(w/2+.35),2.2,1.7),(s*(w/2+.35),o*(w/2-1.1),1.7,2.2)):
                    t.block(a,c,(z0+z1-1.6)/2,p_,q_,z1-z0-1.6,TOREN)
                    t.block(a,c,z1-1.5,p_+.2,q_+.2,.5,LICHT)
                    n = round((z1-z0)/3.)
                    for i in range(n):
                        t.block(a,c,z0+(i+.6)*(z1-z0)/n,p_+.1,q_+.1,.42,GRIJS)
    for f,w,uit,k in zijden(t,14.4,14.4):
        if k == 3:                        # the west front: portal and great window
            for a,h,e in ((6.,8.6,1.2),(4.8,7.6,.7)):
                dagkant(f,0,-uit-.2,0.,a,h,.6,e)
            ruit(f,0,-uit-.3,0.,4.8,7.6,'Deur')
            venster(f,0,-uit-.2,10.4,5.,9.2,3,'Kerkraam')
        elif k == 0:
            venster(f,-3.,-uit-.2,8.,2.4,9.,2,'Donker')
        for s in (-1,1):                  # blind niches, then the openings of the belfry
            venster(f,s*2.75,-uit,23.4,3.,10.6,2,TOREN,.36,dorpel=False)
            venster(f,s*2.7,-uit+.2,38.,3.2,10.6,2,'Donker',.42)
            for i in range(6):
                f.block(s*2.7,-uit-.02,39.+1.25*i,3.,.3,.22,'Lood')
        borstwering(f,-6.6,6.6,-uit-.1,50.5,1.7,1.1)
    for s in (-1,1):
        for o in (-1,1):
            pinakel(t,s*6.9,o*6.9,50.3,1.5,7.6)
    # The octagon with the carillon, then the cap. Its true outline is not known here.
    lathe(t,0,0,[(50.,5.7),(51.4,5.7),(51.8,5.2),(57.6,5.),(58.,5.7),(58.7,5.7),(59.,5.)],'Zink',8,pi/8)
    for k in range(8):
        g_ = Vak(t,0,0,0,k*pi/4)
        if k%2:
            ruit(g_,0,-4.93,52.4,2.5,4.8,'Donker',4)
            dagkant(g_,0,-4.8,52.4,2.5,4.8,.3,.4,'Lood',4)
        else:
            g_.block(0,-4.8,54.8,3.9,.5,4.4,'Zink')
            g_.face([(1.6*cos(tau*i/16),-5.12,55.+1.6*sin(tau*i/16)) for i in range(16)],'Wijzerplaat')
            ring(g_,0,-5.3,55.,1.85,.3,'Goud',16,.25)
            for a,l in ((.5,1.2),(2.4,.8)):
                g_.tube((0,-5.24,55.),(l*sin(a),-5.24,55.+l*cos(a)),.1,'Donker',n=3)
    lathe(t,0,0,[(59.,5.1),(60.2,5.3),(61.6,4.9),(63.,3.7),(64.,2.4),(64.7,1.7)],'Lood',16)
    lathe(t,0,0,[(64.6,1.25),(67.2,1.15)],'Donker',8,pi/8)
    for k in range(8):
        t.tube((1.35*cos(k*pi/4),1.35*sin(k*pi/4),64.6),(1.3*cos(k*pi/4),1.3*sin(k*pi/4),67.2),.17,'Lood',n=4)
    lathe(t,0,0,[(67.,1.8),(67.4,1.8),(68.2,1.),(69.,.3),(71.4,.1)],'Lood',12)
    lathe(t,0,0,[(71.,.05),(71.4,.42),(71.8,.05)],'Goud',8)
    t.block(0,0,72.6,.2,.2,1.6,'Goud')
    t.block(0,0,72.7,1.2,.2,.22,'Goud')


def schip(M):
    """Nave, transept, aisles and the straight part of the choir, with their buttresses."""
    M.block((13.+KOOR)/2,0,12.7,KOOR-13.,14.,31.4,STEEN)
    M.block(KRUIS,0,12.72,15.6,60.4,31.44,STEEN)
    M.block((8.6+60.)/2,0,5.7,51.4,40.,17.4,STEEN)
    M.block((76.+KOOR)/2,0,5.7,KOOR-76.,40.,17.4,STEEN)
    dak(M,14.,KOOR,14.,GOOT,NOK-GOOT,LEI,rijen=2)
    T = Vak(M,KRUIS,0,0,pi/2)
    dak(T,-30.4,30.4,15.6,GOOT+.04,NOK-GOOT+.5,LEI,rijen=0)
    f = Vak(M,8.6,0,0,-pi/2)              # the west end of the aisle beside the tower
    venster(f,13.8,0,3.4,3.4,9.4,2)
    wimberg(f,13.8,-.3,13.4,5.2,5.4)
    borstwering(f,8.,20.,-.2,ZIJ,1.6)
    beer(f,19.4,0,1.5,((9.,2.),(17.,1.5)))
    pinakel(M,8.4,-19.4,16.6,1.56,9.)
    for a,c,grenzen in ((8.6,60.,[8.6,*BEREN[:-1],60.]),(76.,KOOR,[76.,83.,90.,KOOR])):
        M.face([(a,-19.6,ZIJ+.7),(c,-19.6,ZIJ+.7),(c,-6.9,19.2),(a,-6.9,19.2)],LEI)
        M.block((a+c)/2,-20.1,ZIJ+.1,c-a,.9,.6,LICHT)
        M.block((a+c)/2,-20.15,1.2,c-a,.6,2.4,GRIJS)
        borstwering(M,a,c,-20.2,ZIJ+.4,1.7,1.1)
        M.block((max(a,14.)+c)/2,-7.2,GOOT-.3,c-max(a,14.),1.,.6,LICHT)
        borstwering(M,max(a,14.),c,-7.55,GOOT+.1,1.8,1.)
        for i,(l,r) in enumerate(zip(grenzen,grenzen[1:])):
            u, w = (l+r)/2, r-l
            venster(M,u,-20.,3.2,min(4.1,.64*w),10.2,3)
            wimberg(M,u,-20.75,13.6,min(5.4,.84*w),5.2)
            if u > 14.:
                venster(M,u,-7.,19.9,min(4.1,.64*w),7.9,3)
                wimberg(M,u,-7.9,27.4,min(4.9,.78*w),5.6)
    for i,u in enumerate([*BEREN,83.,90.,KOOR-.4]):
        beer(M,u,-20.,1.6,((9.4,2.9),(22.6,2.3)))
        pinakel(M,u,-21.2,22.,1.55,9.6)
        M.block(u,-13.4,20.4,1.1,1.5,11.,STEEN)
        pinakel(M,u,-13.4,25.4,1.1,7.4,hogels=2)
        schip_ = i < 8
        for z0,z1,n in ((17.6,22.4,0),(22.9,27.8,6 if schip_ else 0)):
            luchtboog(M,u,-20.2,z0,-6.8,z1,beelden=n)
        M.block(u,-7.35,24.,1.1,1.,9.4,STEEN)
        pinakel(M,u,-7.7,GOOT-.4,1.,7.2)
    for v,z,w,h in ((-12.4,20.,3.8,7.6),(-25.6,4.,3.2,9.6),(-25.6,17.,3.4,10.2)):       # the sides of the transept
        for u,turn in ((60.2,-pi/2),(75.8,pi/2)):
            f = Vak(M,u,v,0,turn)
            venster(f,0,0,z,w,h,3 if h < 10. else 2)
            if z > 16.:
                wimberg(f,0,-.8,27.4,4.8,5.4)
    for s,turn in ((-1,-pi/2),(1,pi/2)):
        f = Vak(M,KRUIS+s*7.8,-19.,0,turn)
        borstwering(f,-11.2,11.2,-.5,GOOT+.1,1.8,1.05)
        f.block(0,-.3,GOOT-.3,22.8,.9,.6,LICHT)
        beer(f,0.,0,1.5,((16.,2.2),(24.6,1.5)))
        pinakel(f,0.,-.9,24.,1.4,9.6)


def zuidportaal(M):
    """The south front of the transept: portal, great window, gable and two turrets."""
    f = Vak(M,KRUIS,-30.2)
    for w,h,e,m in ((9.4,11.8,2.6,LICHT),(8.2,10.8,2.,STEEN),(7.,9.8,1.4,LICHT),(5.8,8.8,.8,STEEN)):
        dagkant(f,0,0,.2,w,h,.62,e,m,6)
    ruit(f,0,-.1,.2,5.8,8.8,LICHT,6)
    for s in (-1,1):
        f.block(s*1.4,-.2,2.6,2.3,.3,4.8,'Deur')
        for i in range(3):
            beeld(f,s*(3.4+.62*i),-1.-.6*i,3.2,2.5,GRIJS if i%2 else LICHT)
    f.block(0,-.55,3.,.5,.8,5.6,LICHT)
    beeld(f,0,-.95,3.4,2.4)
    for i in range(9):
        beeld(f,(i-4)*.56,-.5,5.4,1.25)
    beeld(f,0,-.6,6.7,1.7)
    wimberg(f,0,-2.7,11.2,11.4,6.6,hogels=5)
    for s in (-1,1):
        f.block(s*6.1,-1.5,6.6,1.3,2.8,13.4,STEEN)
        pinakel(f,s*6.1,-2.2,13.,1.3,8.4)
        beeld(f,s*6.1,-3.1,7.6,2.7)
    f.block(0,-.5,14.8,13.4,1.2,.7,LICHT)
    borstwering(f,-6.6,6.6,-.9,15.1,1.5,.95)
    venster(f,0,0,17.,9.6,14.6,5,'Kerkraam',.7,.92)
    f.block(0,.62,30.44,14.3,1.2,3.92,STEEN)
    ring(f,0,-.6,26.8,2.9,.36,n=18,e=.4)
    for i in range(6):
        a = tau*i/6
        ring(f,1.7*cos(a),-.62,26.8+1.7*sin(a),.75,.2,n=8)
    polygon(f,[(-7.2,32.4),(7.2,32.4),(0,45.6)],-.5,1.2,STEEN)
    f.block(0,-.7,32.2,14.8,1.4,.7,LICHT)
    borstwering(f,-6.8,6.8,-1.1,32.5,1.5,.95)
    for s in (-1,1):
        f.tube((s*7.5,-.4,32.2),(0,-.4,46.),.42,LICHT,n=4)
        for i in range(6):
            t = (i+.7)/6.6
            f.block(s*7.5*(1-t)+s*.4,-.4,32.2+13.8*t+.6,.7,.6,.8,LICHT)
        for i,(u,h) in enumerate(((1.3,7.4),(3.2,4.6),(5.,2.4))):
            ruit(f,s*u,-.56,34.2,1.1,h,'Donker',3)
            dagkant(f,s*u,-.5,34.2,1.1,h,.22,.3,LICHT,3)
    pinakel(f,0,-.3,45.2,1.2,6.6)
    for s in (-1,1):                      # octagonal turrets at the corners
        lathe(f,s*7.9,.6,[(-3.,2.2),(1.,2.2),(1.5,1.85),(33.,1.7)],STEEN,8,pi/8)
        for z in (8.6,15.2,22.,28.6,33.):
            lathe(f,s*7.9,.6,[(z-.4,1.8),(z,2.2),(z+.4,2.2),(z+.7,1.8)],LICHT,8,pi/8)
        lathe(f,s*7.9,.6,[(33.,1.55),(38.4,1.5),(38.8,1.95),(39.3,1.95),(39.6,1.4),(47.,.16),(47.4,.42),(48.,.06)],LICHT,8,pi/8)
        for k in range(8):
            g_ = Vak(f,s*7.9,.6,0,k*pi/4)
            ruit(g_,0,-1.5,34.,.6,3.6,'Donker',3)
        for z in (5.,18.,25.):
            beeld(f,s*7.9,-1.5,z,2.6)


def middentoren(M):
    """The tower over the crossing: an octagon with a window on every side under a ribbed leaden dome."""
    t = Vak(M,KRUIS,0)
    t.block(0,0,33.,15.2,15.2,12.,STEEN)
    frieze(t,0,0,[(38.6,15.2,15.2),(39.,16.2,16.2),(39.5,16.2,16.2),(39.9,15.,15.)],LICHT)
    lathe(t,0,0,[(39.,7.9),(52.,7.7)],STEEN,8,pi/8)
    lathe(t,0,0,[(51.6,7.8),(52.,8.4),(52.6,8.4),(53.,7.6)],LICHT,8,pi/8)
    for s in (-1,1):
        for o in (-1,1):
            pinakel(t,s*6.9,o*6.9,39.4,1.7,10.4)
    for k in range(8):
        g_ = Vak(t,0,0,0,k*pi/4)
        if cos(GIRO+k*pi/4) > -.45:
            venster(g_,0,-7.24,41.,3.3,8.8,2,'Kerkraam',.4)
            wimberg(g_,0,-7.7,49.,4.6,5.4)
            borstwering(g_,-2.9,2.9,-7.5,52.5,1.5,.9)
        g_ = Vak(t,0,0,0,(k+.5)*pi/4)
        g_.block(0,-7.9,45.2,1.3,1.3,12.6,STEEN)
        pinakel(g_,0,-8.,51.2,1.2,7.4)
    koepel = [(53.,7.),(54.6,6.9),(56.4,6.4),(58.,5.5),(59.4,4.2),(60.4,2.9),(61.,1.9)]
    lathe(t,0,0,koepel,'Lood',24)
    for k in range(16):
        a = tau*k/16
        for (z,r),(Z,R) in zip(koepel,koepel[1:]):
            t.tube((r*cos(a),r*sin(a),z),(R*cos(a),R*sin(a),Z),.16,'Zink',n=3)
    lathe(t,0,0,[(61.,1.7),(61.6,1.7),(61.8,1.2),(64.6,1.1),(64.9,1.7),(65.3,1.7),(66.6,.7),(67.4,.2),(69.4,.08)],'Lood',8,pi/8)
    for k in range(8):
        ruit(Vak(t,0,0,0,k*pi/4),0,-1.16,62.,.6,2.3,'Kerkraam',3)
    lathe(t,0,0,[(69.,.04),(69.4,.36),(69.8,.04)],'Goud',8)
    t.block(0,0,70.6,.18,.18,1.6,'Goud')
    t.block(0,0,70.8,1.,.18,.18,'Goud')


def koor(M):
    """The apse with its ambulatory and the seven chapels around it."""
    n = 7
    kroon = lambda r, z, m=n: [(KOOR+r*sin(pi*i/m),-r*cos(pi*i/m),z) for i in range(m+1)]
    rings(M,[kroon(13.4,-3.),kroon(13.4,15.4)],STEEN)
    rings(M,[kroon(7.,12.),kroon(7.,GOOT)],STEEN)
    rings(M,[kroon(7.1,GOOT-.6),kroon(7.7,GOOT-.3),kroon(7.7,GOOT+.1)],LICHT)
    for r,z,R,Z in ((13.6,15.2,6.9,19.2),(7.7,GOOT-1.35,.05,NOK)):
        for a,b,c,e in zip(kroon(r,z),kroon(r,z)[1:],kroon(R,Z)[1:],kroon(R,Z)):
            M.face([a,b,c,e],LEI)
    for i in range(n):
        a = pi*(i+.5)/n
        if cos(a+GIRO) < -.34:            # turned away from every tab
            continue
        f = Vak(M,KOOR+7.*cos(pi/(2*n))*sin(a),-7.*cos(pi/(2*n))*cos(a),0.,a)
        venster(f,0,0,19.9,2.,7.9,2)
        wimberg(f,0,-.8,27.4,2.9,4.8,hogels=2)
        borstwering(f,-1.6,1.6,-.55,GOOT+.1,1.8,.8)
        c = Vak(M,KOOR+14.4*sin(a),-14.4*cos(a),0.,a)
        lathe(c,0,0,[(-3.,3.9),(1.4,3.9),(1.8,3.6),(13.8,3.6)],STEEN,8,pi/8)
        lathe(c,0,0,[(13.6,3.6),(14.,4.1),(14.5,4.1),(14.9,3.5)],LICHT,8,pi/8)
        lathe(c,0,0,[(14.6,3.7),(20.4,.25)],LEI,8,pi/8)
        lathe(c,0,0,[(20.2,.3),(20.8,.45),(22.4,.05)],'Lood',6)
        for j in (-1,0,1):
            g_ = Vak(c,0,0,0,j*pi/4)
            venster(g_,0,-3.33,3.4,1.7,8.8,2,b=.3)
            wimberg(g_,0,-3.9,12.6,2.7,4.4,hogels=2)
        for j in (-1.5,-.5,.5,1.5):
            g_ = Vak(c,0,0,0,j*pi/4)
            beer(g_,0,-3.4,.9,((8.,1.4),(13.4,.9)))
            pinakel(g_,0,-3.8,13.6,.95,6.6,hogels=2)
    for i in range(1,n):
        a = pi*i/n
        if cos(a+GIRO) < -.34:
            continue
        f = Vak(M,KOOR+7.*sin(a),-7.*cos(a),0.,a)
        f.block(0,-10.6,9.,1.3,3.4,24.,STEEN)
        pinakel(f,0,-10.8,20.6,1.5,9.4)
        f.block(0,-.3,24.,1.,1.,9.4,STEEN)
        pinakel(f,0,-.6,GOOT-.4,.95,7.2)
        for z0,z1 in ((17.2,22.2),(21.4,27.4)):
            luchtboog(f,0,-9.4,z0,.1,z1,.7,.9)


p = city_parts()
sint_jan = Vak(p,DOM[0]-K*57.*cos(GIRO),DOM[1]-K*57.*sin(GIRO),0.,GIRO,K)
westtoren(sint_jan)
p.draw('Sint-Jan • westtoren',0,0,0)
for name,deel in (('schip',schip),('zuidportaal',zuidportaal),('middentoren',middentoren),('koor',koor)):
    p = city_parts()
    sint_jan.into = p
    deel(sint_jan)
    p.draw('Sint-Jan • '+name,0,0,0)


# --- Houses ----------------------------------------------------------------------------------------------------------------

group('12  •  Oude stad')
DAKEN = ('Pannen','Pannen licht','Pannen','Pannen oud','Pannen donker','Pannen zwart')
DOEK = ('b8402f','2f6f8f','3f8f6a','d9a441','8f2f28')


def vlak(f, u0, u1, z0, z1, y, m):
    """An upright panel."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def raam(f, u, y, z, w, h, lijst='Wit', fijn=1, glas=None, luiken=None):
    """A window in the wall v = y. fijn = 2 adds a sill and sash bars."""
    k = .024
    vlak(f,u-w/2-k,u+w/2+k,z-k,z+h+k,y-.01,lijst)
    vlak(f,u-w/2,u+w/2,z,z+h,y-.018,glas or lot.choice(RUITEN))
    if fijn > 1:
        f.block(u,y-.03,z-.04,w+.09,.055,.026,lijst)
        vlak(f,u+.04*w-.009,u+.04*w+.009,z,z+h,y-.024,lijst)
        vlak(f,u-w/2,u+w/2,z+.58*h,z+.58*h+.02,y-.026,lijst)
    if luiken:
        for t in (-1,1):
            c = u+t*(.73*w+.012)
            vlak(f,c-.195*w,c+.195*w,z-.02,z+h+.02,y-.02,luiken)


def zadel(q, w, l, h, rise, m, muur=None, over=.05, turn=0., v=0.):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Vak(q,0,v,h,turn)
    a, b, k = w/2, l/2, 2*rise/w
    for t in (-1,1):
        r.face([(t*(a+over),-t*b,-k*over),(t*(a+over),t*b,-k*over),(0,t*b,rise),(0,-t*b,rise)],m)
        if muur:
            r.face([(t*a,t*(b-.02),0),(-t*a,t*(b-.02),0),(0,t*(b-.02),rise)],muur)


def schilddak(q, w, l, h, rise, m, over=.07):
    """A hipped roof with its ridge along the longer side."""
    a, b = w/2+over, l/2+over
    e, f = max(.03,a-.85*b), max(.03,b-.85*a)
    voet = [(-a,-b),(a,-b),(a,b),(-a,b)]
    rings(q,[[(u,v,h-.05) for u,v in voet],[(u,v,h) for u,v in voet],[(s*e,t*f,h+rise) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],m)


def spiegel(rechts):
    """Close the right half of a gable, given from the foot to the top, into a full outline."""
    return [(-rechts[0][0],rechts[0][1]),*rechts,*((-u,h) for u,h in rechts[:0:-1])]


def topgevel(q, soort, w, z, rise, y, dik, muur, dek):
    """Stepped, bell-shaped and spout gables. y is the front, z the eaves."""
    a = w/2
    if soort == 'trap':
        n = 5 if w > 1.15 else 4
        s = a/n
        polygon(q,spiegel([(a-s*k,z+rise*(k+t)/n+(.05 if t else .05*(k > 0))) for k in range(n) for t in (0,1)]),y,dik,muur)
        for k in range(n):
            for t in (-1,1) if k < n-1 else (0,):
                q.block(t*(a-s*(k+.5)),y+dik/2,z+rise*(k+1)/n+.066,(s if t else 2*s)+.035,dik+.05,.034,dek)
        return
    if soort == 'klok':
        r = [(a,z),(a,z+.1*rise),(.9*a,z+.2*rise),(.7*a,z+.34*rise),(.52*a,z+.55*rise),(.42*a,z+.8*rise),(.42*a,z+.92*rise),(.2*a,z+1.06*rise)]
    else:
        r = [(a,z),(a,z+.1*rise),(.2*a,z+.9*rise),(.2*a,z+1.12*rise)]
    polygon(q,spiegel(r),y,dik,muur)
    for (u,h),(U,H) in zip(r[1:],r[2:]):
        for t in (-1,1):
            q.tube((t*u,y,h),(t*U,y,H),.024,dek,n=4)
    q.block(0,y+dik/2,r[-1][1],2*r[-1][0]+.06,dik+.05,.036,dek)


def dakkapel(q, u, v0, t, h, k, w, f, muur):
    """A dormer t metres up a roof of pitch k that starts at v0 and the height h."""
    v, z = v0+t, h+k*t
    eind = v+f/k
    vlak(q,u-w/2,u+w/2,z,z+f,v,'Wit')
    raam(q,u,v,z+.16*f,.66*w,.66*f)
    q.face([(u+w/2,v,z),(u+w/2,eind,z+f),(u+w/2,v,z+f)],muur)
    q.face([(u-w/2,v,z+f),(u-w/2,eind,z+f),(u-w/2,v,z)],muur)
    q.block(u,(v+eind)/2-.03,z+f+.016,w+.08,eind-v+.05,.036,'Zink')


def schouw(q, u, v, z0, z1, w=.13):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,lot.choice(MUREN[:3]))
    q.block(u,v,z1,w*1.3,w*1.6,.036,'Hardsteen')
    for s in (-1,1):
        q.block(u,v+s*.04,z1+.045,.046,.046,.07,'d9774a')


def luifel(f, u, y, z, w, uit, kleur, val=.15):
    """A striped awning."""
    n = max(2,round(w/.15))
    for i in range(n):
        a, b, m = u-w/2+w*i/n, u-w/2+w*(i+1)/n, kleur if i%2 else 'Doek'
        f.face([(a,y-uit,z-val),(b,y-uit,z-val),(b,y-.01,z),(a,y-.01,z)],m)
        f.face([(a,y-uit,z-val-.06),(b,y-uit,z-val-.06),(b,y-uit,z-val),(a,y-uit,z-val)],m)


def huis(p, x, d, turn, w, l, h, lagen, muur, pan, stijl='trap', rise=None, *, lijst='Wit', fijn=2, cafe=None, kapellen=0, schouwen=1, luiken=None, z=0.):
    """A house of w x l on plan and h to the eaves. Its front looks towards -v. cafe is the colour of an awning."""
    q = Vak(p,x,d,z,turn)
    s, b = h/lagen, l/2
    q.block(0,0,(h-.3)/2,w,l,h+.3,muur)
    for f,span,uit,k in zijden(q,w,l,-.22):
        n = max(1,round(span/(.8*s)))
        t, deur = span/n, lot.randrange(n)
        f.block(0,-uit,.04,span+.025,.04,.08,'Hardsteen')
        for j in range(lagen):
            if cafe and j == 0 and k == 0:
                vlak(f,-span/2+.05,span/2-.05,.04,.82*s,-uit-.01,'Gietijzer')
                for i in range(n+1):
                    a, c = -span/2+.08+i*(span-.16)/(n+1), -span/2+.08+(i+1)*(span-.16)/(n+1)
                    vlak(f,a+.02,c-.02,.08,.77*s,-uit-.018,('honey','amber','honey','cool')[lot.randrange(4)])
                luifel(f,0,-uit-.02,.88*s,span-.08,.36,cafe)
                continue
            for i in range(n):
                u = (i+.5)*t-span/2
                if k == j == 0 and i == deur:
                    vlak(f,u-.11,u+.11,.03,.82*s,-uit-.01,'Wit')
                    vlak(f,u-.09,u+.09,.03,.62*s,-uit-.018,lot.choice(('2f4a3c','5a2f28','27384e','3c3a38','7a2f2b')))
                    vlak(f,u-.09,u+.09,.65*s,.79*s,-uit-.018,'honey')
                elif k%2 == 0 or lot.random() < .6:
                    raam(f,u,-uit,(j+.24)*s,min(.5*t,.42*s),.56*s,lijst,fijn if k == 0 or fijn > 2 else 1,None,luiken if k == 0 else None)
    k = 0.
    if stijl in ('trap','klok','tuit'):
        rise = rise or .74*w
        zadel(q,w,l-.18,h,rise,pan,None,.03,0.,.04)
        for y in (-b,b-.12):
            topgevel(q,stijl,w,h,rise,y,.12,muur,lijst)
        for u,v in ((-.18*w,.12),(.18*w,.12),(0,.5)):
            raam(q,u,-b,h+v*rise,.24*s,.4*s,lijst,fijn)
    elif stijl == 'lijst':                # the ridge along the street
        rise = rise or .4*l
        k = 2*rise/l
        zadel(q,l,w,h,rise,pan,muur,.05,pi/2)
    else:
        rise = rise or .3*min(w,l)
        k = rise/(.85*min(w/2,l/2))
        schilddak(q,w,l,h,rise,pan)
    q.block(0,0,h-.025,w+.05,l+.05,.05,lijst)
    for i in range(schouwen):
        schouw(q,(.3 if i else -.34)*w*lot.uniform(.85,1.1),lot.uniform(.02,.2)*l,h+.1,h+rise*(.75 if k else 1.)+lot.uniform(.1,.25)*s)
    for i in range(kapellen if k else 0):
        dakkapel(q,((i+.5)/kapellen-.5)*.84*w,-b,.18*b,h,k,min(.6*s,.32,.7*w/kapellen),min(.5*s,.28),muur)
    return q


def rij(p, plek, breedtes, seed, l=(1.7,2.1), h=(1.02,1.36), stijlen=('trap','trap','klok','tuit','lijst','lijst'), fijn=2, cafe=0., eerste=()):
    """Houses side by side. plek(s, back) gives the point s metres along the street and the bearing of the fronts."""
    r, vorige, s = Random(seed), (None,None,None), 0.
    for i,w in enumerate(breedtes):
        e, hoog = r.uniform(*l), r.uniform(*h)
        muur = r.choice((*MUREN,MUREN[0],MUREN[2],'Wit','Creme'))
        keus = eerste[i] if i < len(eerste) else (muur if muur != vorige[0] else MUREN[1],r.choice([m for m in DAKEN if m != vorige[1]]),r.choice([m for m in stijlen if m != vorige[2] or m == 'trap']))
        vorige = keus
        x, d, turn = plek(s+w/2,e/2+r.uniform(-.03,.06))
        huis(p,x,d,turn,w,e,hoog,max(2,round(hoog/.44)),*keus,lijst='Hardsteen' if keus[0] in ('Wit','Creme') else r.choice(('Wit','Creme')),fijn=fijn,
             kapellen=r.choice((1,1,2)) if keus[2] == 'lijst' else 0,schouwen=r.choice((1,1,2)),cafe=r.choice(DOEK) if r.random() < cafe else None,
             luiken=r.choice((None,None,'2f5a45','8f2f28')) if keus[0] in ('Wit','Creme',MUREN[4]) else None)
        s += w
    return s


def langs_wal(x0, terug=0.):
    """The street behind the rampart. Its fronts look out over the meadows."""
    def plek(s, o):
        x = x0+s
        return x, muur_d(x)+2.95+terug+o, .0084*x
    return plek


maten = lambda n, seed, a=1.02, b=1.4: [round(Random(seed*97+i).uniform(a,b),2) for i in range(n)]
p = city_parts()
rij(p,langs_wal(-7.5),(1.12,1.3,1.06,1.22,1.36,1.1,1.24),5,eerste=((MUREN[0],'Pannen','trap'),('Wit','Pannen zwart','klok'),(MUREN[2],'Pannen licht','trap'),(MUREN[1],'Pannen oud','lijst'),(MUREN[4],'Pannen','trap'),('Creme','Pannen donker','tuit'),(MUREN[0],'Pannen','trap')))
rij(p,langs_wal(4.4),(1.2,1.08,1.32,1.14,1.26),8,eerste=((MUREN[1],'Pannen licht','trap'),('Creme','Pannen','klok'),(MUREN[2],'Pannen zwart','lijst'),(MUREN[0],'Pannen','trap'),('Wit','Pannen donker','trap')))
p.draw('Zuidwal • huizen',0,0,0)
p = city_parts()
rij(p,langs_wal(11.),maten(14,3),21)
rij(p,langs_wal(-32.),maten(15,4),22)
p.draw('Zuidwal • huizen ernaast',0,0,0)
p = city_parts()
rij(p,langs_wal(9.8,3.7),maten(15,6),23,fijn=1)
rij(p,langs_wal(-32.,3.7),maten(14,7),24,fijn=1)
west = lambda s, o: (-6.6-o,-3.1-s,pi/2)      # both sides of the Parade
oost = lambda s, o: (8.3+o,-6.9+s,-pi/2)
rij(p,west,(1.2,1.3,1.1),25,l=(1.5,1.6),h=(.98,1.15),stijlen=('lijst','trap'),cafe=1.)
rij(p,oost,(1.2,1.1,1.3,1.2),26,l=(1.4,1.5),h=(1.,1.2),stijlen=('lijst','trap'),cafe=.6)
p.draw('Parade • huizen',0,0,0)


def schuifraam(f, u, y, z, w, h, lijst='Wit'):
    """A tall sash window with small panes, in metres of the real building."""
    vlak(f,u-w/2-.26,u+w/2+.26,z-.2,z+h+.3,y-.02,lijst)
    vlak(f,u-w/2,u+w/2,z,z+h,y-.07,lot.choice(('cool','smoke','cool','honey','smoke','cool','curtain','amber')))
    f.block(u,y-.25,z-.3,w+.8,.5,.24,'Hardsteen')
    for t in (.33,.68):
        vlak(f,u+(t-.5)*w-.07,u+(t-.5)*w+.07,z,z+h,y-.11,lijst)
    for t,b in ((.26,.06),(.51,.13),(.76,.06)):
        vlak(f,u-w/2,u+w/2,z+t*h-b,z+t*h+b,y-.13,lijst)


def stadhuis(p, x, d, turn):
    """The town hall of 1670 behind its stone front, with a small carillon tower. In metres."""
    q = Vak(p,x,d,0.,turn,K)
    q.block(0,0,7.5,24.,15.,18.,LICHT)
    schilddak(q,24.,15.,16.6,8.,LEI,.6)
    frieze(q,0,0,[(15.4,24.2,15.2),(16.,25.4,16.4),(16.8,25.4,16.4),(17.1,24.,15.)],LICHT)
    q.block(0,0,2.6,24.5,15.5,.5,GRIJS)
    for f,span,uit,k in zijden(q,24.,15.):
        n = 7 if k%2 == 0 else 4
        for i in range(n):
            u = (i+.5)*span/n-span/2
            for z,h in ((4.,4.4),(9.8,4.2)):
                schuifraam(f,u,-uit-.1,z,1.7,h)
            f.block(u,-uit,1.2,1.2,.3,1.2,'Donker')
        for i in range(n+1):
            f.block(i*span/n-span/2,-uit-.1,9.,.8,.5,12.6,LICHT)
    f = Vak(q,0,-7.5)
    polygon(f,[(-5.4,16.6),(5.4,16.6),(0,20.6)],-.8,1.4,LICHT)
    ring(f,0,-1.,18.,.9,.25,'Goud',10)
    f.block(0,-1.9,1.5,7.,3.6,3.,GRIJS)
    q.block(0,0,25.,5.4,5.4,4.4,'Wit')
    borstwering(q,-2.9,2.9,-2.9,27.2,1.,.8,'Wit')
    lathe(q,0,0,[(27.,2.1),(32.,1.9),(32.3,2.6),(32.8,2.6)],'Wit',8,pi/8)
    for k in range(8):
        ruit(Vak(q,0,0,0,k*pi/4),0,-2.02,27.8,1.,3.7,'Donker',3)
    lathe(q,0,0,[(32.8,2.4),(34.,2.3),(35.2,1.5),(36.,.7),(37.4,.6),(37.8,.9),(38.4,.2),(41.,.06)],'Lood',8,pi/8)
    lathe(q,0,0,[(40.6,.05),(40.9,.36),(41.2,.05)],'Goud',7)


def museum(p, x, d, turn):
    """The provincial museum in the former governor's palace: two high storeys, a pediment and a hipped roof. In metres."""
    q = Vak(p,x,d,0.,turn,K)
    q.block(0,0,5.5,35.,12.,14.,'Creme')
    schilddak(q,35.,12.,12.4,6.4,LEI,.7)
    for f,span,uit,k in zijden(q,35.,12.):
        n = 11 if k%2 == 0 else 3
        for i in range(n):
            for z,h in ((1.6,4.),(7.2,3.6)):
                schuifraam(f,(i+.5)*span/n-span/2,-uit-.08,z,1.6,h)
        f.block(0,-uit,6.4,span+.3,.4,.4,'Hardsteen')
        f.block(0,-uit-.1,12.2,span+1.,.9,.8,'Hardsteen')
    f = Vak(q,0,-6.)
    f.block(0,-.4,6.4,9.6,.8,12.8,'Creme')
    for i in range(3):
        for z,h in ((1.6,4.),(7.2,3.6)):
            schuifraam(f,(i-1)*3.1,-.9,z,1.6,h)
    polygon(f,[(-5.4,12.6),(5.4,12.6),(0,16.4)],-1.,1.6,'Creme')
    for s in (-1,1):
        f.tube((s*5.6,-1.,12.5),(0,-1.,16.5),.28,'Hardsteen',n=4)
        for u in (5.,13.):
            q.block(s*u,0,17.8,1.,1.6,2.8,MUREN[0])


p = city_parts()
stadhuis(p,-13.6,1.6,.1)
museum(p,-10.5,-3.7,.03)
p.draw('Stadhuis en museum',0,0,0)


# --- The town behind, from the kit -----------------------------------------------------------------------------------------

group('13  •  Stad')
RAND, EINDER = 47., .444                  # where the town ends, and the horizon
aarde = lens.recede(14.,0.,172.,EINDER)
stad = bd.City('’s-Hertogenbosch',1185,near=14.,far=RAND+6.,top=.46,level=0.,turn=.16,shrink=.46,start=-1.4,storey=.42,pitch=.33,street=.42,cell=(6.8,5.6),haze=(.07,.44))
stad.base = lambda d: aarde(d)-.03
land = bd.plain('Brabant',1629,near=30.,far=172.,top=EINDER,turn=.42,shrink=.34,cell=(6.,11.),haze=(.1,.42),fill=False)
land.base = lambda d: aarde(d)-.06


def stadsrand(x):
    return RAND-.22*abs(x+4.)+1.6*sin(.31*x)


def zet(name, u, top, parts, turn=.1, **look):
    return stad.put(parts,*stad.spot(u,top),turn,name=name,**look)


def jacobskerk():
    """A brick church with a square tower and a dome over the crossing, plain. In tens of metres."""
    b = city_parts()
    b.block(0,1.9,.9,1.7,4.6,1.8,'Baksteen toren')
    zadel(b,1.7,4.6,1.8,.9,'Leien',None,.08,0.,1.9)
    b.block(0,2.6,.85,4.2,1.7,1.7,'Baksteen toren')
    lathe(b,0,2.6,[(1.7,1.15),(2.9,1.15),(3.,1.3),(3.1,1.3)],'Baksteen toren',8,pi/8)
    lathe(b,0,2.6,[(3.1,1.2),(3.6,1.05),(4.,.7),(4.3,.25),(4.7,.05)],'Leien',8,pi/8)
    b.block(-1.35,-.2,2.4,1.05,1.05,4.8,'Baksteen toren')
    b.block(-1.35,-.2,4.8,1.2,1.2,.12,'Hardsteen')
    lathe(b,-1.35,-.2,[(4.8,.8),(6.1,.03)],'Leien',4,pi/4)
    for z,h in ((1.,.8),(2.2,.8),(3.5,1.)):
        for s in (-1,1):
            ruit(b,-1.35+s*.2,-.74,z,.24,h,'Donker',3)
    for i in (-1,1):
        ruit(b,i*.4,-.42,.5,.34,1.1,'Kerkraam',3)
    return b


zet('Sint-Jacobskerk',9.7,.4985,jacobskerk(),.35,scale=.74,flood=.12,haze=.09)
for u,top,h,w,look in ((-21.2,.488,3.6,1.1,dict(style='glass')),(-19.7,.484,2.9,1.2,dict(style='stone',tone='b98468')),(-18.2,.487,3.3,.9,dict(style='ribbon')),(-16.9,.482,2.3,1.3,dict(style='slab')),
                       (10.9,.478,2.5,.85,dict(style='glass')),(12.1,.476,2.1,1.,dict(style='slab')),(17.8,.479,2.9,.9,dict(style='stone',tone='d9d2c2')),(-9.4,.476,2.2,.85,dict(style='ribbon')),(20.6,.475,2.,1.2,dict(style='slab'))):
    zet('Hoogbouw',u,top,bd.skyscraper(h,w,**look),.5,haze=.12)
for u,top,h,look in ((-8.5,.488,2.2,dict(head='needle')),(14.2,.484,2.6,dict(head='spire')),(-15.4,.491,2.4,dict(head='spire')),(19.4,.49,2.3,dict(head='needle')),(-19.4,.503,2.5,dict(head='dome',cap='slate'))):
    zet('Kerk',u,top,bd.church(h,1,wall='brick',trim='stone',roof='slate',cap=look.pop('cap','slate'),storeys=3,**look),pi+.3,flood=.2)


def aan_wal(x, d):
    return in_stad(x,d) and d < stadsrand(x)


wijkrng = Random(31)


def wijken(x, d):
    r = wijkrng.random()
    if d < 30.:
        return 'old' if r < .9 else 'quarter' if r < .96 else 'park'
    if d < 40.:
        return 'quarter' if r < .4 else 'old' if r < .64 else 'villas' if r < .84 else 'estate' if r < .9 else 'park'
    return ('villas','estate','villas','park','quarter','copse','industry','villas')[int(8*r)]


stad.reserve(8.6,-3.,4.4,9.)
stad.fill(wijken,where=aan_wal,apron=.5,walls=('a5664f','c08f70','8d5747','e8dcc6','d3b890','b27a62'),roofs=('b26650','9f5b49','8a5546','c07f62','636a70','75665f'),
          old=('gabled','gabled','gable'),floors=(2,3,3),roof=('gable','gable','hip','flat'),slabs=(4,5,6,8),lit=.34,glow=1.1,lamps=0,rise=.58,leafy=.8)
stad.stats()


# --- Flat Brabant ----------------------------------------------------------------------------------------------------------

group('14  •  Brabant')


def verte(name, u, top, parts, haze=.26, turn=.2, **look):
    """Paint a thing on the plain, u metres from the middle of the frame."""
    x, d = land.spot(u,top)
    bd.put(parts,name,x,d,land.ground(x,d)-.05,turn,haze=haze,paint=True,**look)


def populieren(n, h, seed):
    """A row of tall poplars along a field."""
    b, r = city_parts(), Random(seed)
    for i in range(n):
        x, k = (i-(n-1)/2)*.42*h+r.uniform(-.05,.05)*h, h*r.uniform(.86,1.1)
        lathe(b,x,r.uniform(-.1,.1),[(-.1,.03*k),(.12*k,.03*k),(.16*k,.1*k),(.45*k,.15*k),(.75*k,.11*k),(k,.01)],('4f6f42','5d7d48','466339')[r.randrange(3)],6)
    return b


land.avenue([(-64.,96.),(-34.,102.),(-12.,97.),(10.,104.),(34.,98.),(70.,107.)],.8,lamps=False)
land.fill(kinds=lambda x,d: wijkrng.choices(('field','copse','village'),(.87,.09,.04))[0],where=lambda x,d: d > stadsrand(x)-3.,lamps=0,leafy=.35,crops=('8fa55a','a7b56a','c3b872','7f9a50','b6a765','93a860'))
for i,(u,top,n,h) in enumerate(((-20.4,.462,13,1.7),(-15.2,.4565,16,1.3),(-9.6,.4625,10,1.6),(8.9,.4605,11,1.6),(13.,.4555,15,1.2),(17.6,.4615,14,1.7),(21.6,.4545,10,1.1),(-18.2,.4525,18,.9),(10.2,.452,16,.85),(3.2,.4535,12,.9),(-11.6,.4535,14,.9))):
    verte('Populieren',u,top,populieren(n,h,i),.12+.2*(i%2),.1+.12*(i%3))
for i,(u,top,h) in enumerate(((-21.8,.4585,1.8),(-13.2,.454,1.5),(-8.7,.4555,1.7),(9.9,.4545,1.7),(15.4,.4575,1.8),(19.6,.4535,1.4))):
    verte('Dorpskerk',u,top,bd.church(h,1,wall='brick',trim='stone',roof='slate',cap='slate',head='spire' if i%3 else 'needle',storeys=2),.24,pi+.3*(i%3))
verte('Molen',-10.9,.4585,bd.windmill(1.8,wall='6f4a35'),.16,.35)
bd.hills('Bossen van de Maashorst',[(-40,.3),(-26,.36),(-18,.24),(-11,.34),(-5,.2),(1,.3),(8,.22),(14,.36),(20,.26),(40,.34)],d=184.,foot=EINDER-.0004,haze=.46,detail=.5,seed=31)


# --- Footbridge and boats ----------------------------------------------------------------------------------------------------

group('15  •  Vonder en boten')
BRUG, OVER = ((2.95,-44.78),(7.6,-44.34)), .6          # the two ends, and how far it rises
brugas = atan2(BRUG[1][1]-BRUG[0][1],BRUG[1][0]-BRUG[0][0])
bruglengte = hypot(BRUG[1][0]-BRUG[0][0],BRUG[1][1]-BRUG[0][1])
brug_z = lambda t: PAD+.02+OVER*4*t*(1-t)
p = city_parts()
q = Vak(p,*BRUG[0],0.,brugas)
n = 38
for i in range(n):                        # planks
    t = (i+.5)/n
    u, z, h = t*bruglengte, brug_z(t), OVER*4*(1-2*t)/bruglengte
    w = .45*bruglengte/n
    q.add([(u+a*w,v,z+a*w*h+c) for c in (-.05,0.) for v in (-.42,.42) for a in (-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],'Vlonder' if i%3 else 'Hout')
for v in (-.34,.34):                      # beams, piles, railings
    for i in range(12):
        a, b = i/12, (i+1)/12
        q.tube((a*bruglengte,v,brug_z(a)-.12),(b*bruglengte,v,brug_z(b)-.12),.055,'Hout',n=4)
for t in (.24,.42,.6,.78):
    for v in (-.36,.36):
        q.vertical(t*bruglengte,v,-1.9,brug_z(t)-.08,.05,'Hout',n=6)
    q.tube((t*bruglengte,-.46,brug_z(t)-.2),(t*bruglengte,.46,brug_z(t)-.2),.04,'Hout',n=4)
m = 10
for v in (-.44,.44):
    for i in range(m+1):
        t = i/m
        q.vertical(t*bruglengte,v,brug_z(t)-.12,brug_z(t)+.42,.026,'Hout',n=5)
        if i < m:
            for h in (.2,.41):
                q.tube((t*bruglengte,v,brug_z(t)+h),((i+1)/m*bruglengte,v,brug_z((i+1)/m)+h),.02,'Vlonder',n=4)
p.draw('Vonder',0,0,0)
KLEDING = ('c9503f','3f6a8f','eff0ea','5e7f63','e2ad55','8d5f86','39506a','b7c3b0','d98b5f')


def mens(q, u, v, z, kleur, h=.4, broek_='293445', zit=False):
    """A person, standing or sitting, h metres tall when upright."""
    if zit:
        for s in (-1,1):
            q.tube((u,v+s*.05*h,z+.04*h),(u+.3*h,v+s*.07*h,z+.04*h),.05*h,broek_,n=4)
        z -= .4*h
    else:
        for s in (-1,1):
            q.tube((u,v+s*.055*h,z),(u,v+s*.03*h,z+.45*h),.044*h,broek_,n=4)
    q.vertical(u,v,z+.39*h,z+.81*h,.1*h,kleur,.135*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.06*h,lot.choice(('a36643','c1845a','ebad87','875644')),.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.094*h,lot.choice(('49342a','322a23','c9a279','8c7a68')),.066*h,n=6)


def romp(q, L, B, H, kleur, binnen='Hout'):
    """A small open hull, L long along u and B wide, its water line at z = 0."""
    n, vs = 8, []
    for i in range(n+1):
        a = -1+2*i/n
        b, h = B/2*(1-abs(a)**2.6)+.012, H*(1+.45*a*a)
        vs += [(a*L/2,s*b*k,z) for s,k,z in ((-1,1.,h),(-1,.72,-.05),(0,0.,-.09),(1,.72,-.05),(1,1.,h))]
    q.add(vs,[(i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j) for i in range(n) for j in range(4)],kleur)
    q.add([(v[0],v[1]*.9,v[2]-.035) for i in range(n+1) for v in (vs[i*5],vs[i*5+4])],[(i*2,i*2+2,i*2+3,i*2+1) for i in range(n)],binnen)


def kano(p, x, d, a, kleur, volk=2, slag=1):
    q = Vak(p,x,d,WATER+.01,a)
    romp(q,1.75,.36,.1,kleur,'Donker')
    for i in range(volk):
        u, s = .34-.72*i, slag*(-1)**i
        mens(q,u,0,.06,('e2662f','f0b93a','d8402f')[lot.randrange(3)],.46,zit=True)
        q.tube((u+.08,-s*.12,.42),(u+.16,s*.36,.02),.013,'Vlonder',n=4)
        q.block(u+.17,s*.38,-.01,.07,.05,.15,'Vlonder')


def roeiboot(p, x, d, a, kleur='Wit'):
    q = Vak(p,x,d,WATER+.01,a)
    romp(q,1.8,.62,.17,kleur)
    for u in (-.45,.05,.5):
        q.block(u,0,.1,.14,.5,.03,'Vlonder')
    mens(q,.05,0,.12,'eff0ea',.46,zit=True)
    mens(q,-.5,0,.12,'c9503f',.44,zit=True)
    for s in (-1,1):
        q.tube((.1,s*.12,.24),(-.08,s*.86,.0),.014,'Vlonder',n=4)
        q.block(-.1,s*.92,-.01,.09,.16,.03,'Vlonder')


p = city_parts()
for s,o,kleur,keer,slag in ((25.,.4,'Boot blauw',0,1),(40.6,-.62,'Boot rood',0,1),(44.,.2,'Boot geel',0,-1),(47.4,-.3,'Boot blauw',0,1)):
    x, d, a = DOMMEL.at(s,o)
    kano(p,x,d,a+pi*keer,kleur,2,slag)
x, d, a = DOMMEL.at(63.,.1)
roeiboot(p,x,d,a+pi)
x, d, a = DOMMEL.at(76.,-.1)
kano(p,x,d,a,'Boot rood',2)
q = Vak(p,*DOMMEL.at(38.6,2.2)[:2],0.,1.2)            # a landing stage with a moored boat
q.block(0,-.45,PAD+.02,1.3,.5,.05,'Vlonder')
for u in (-.55,.55):
    for v in (-.66,-.24):
        q.vertical(u,v,-1.7,PAD+.16,.035,'Hout',n=5)
q = Vak(p,*DOMMEL.at(38.6,1.24)[:2],WATER+.01,1.2)
romp(q,1.5,.5,.15,'Boot blauw')
p.draw('Boten',0,0,0)


# --- Trees, willows, reeds and flowers -----------------------------------------------------------------------------------------

group('16  •  Groen')
lof = Batch([foliage('Blad '+h,h) for h in
             ('2f4a2a','40642f','587f38','759842','9db253','55744c','7d9b57','a3b566','c0c67e','37603a','6a8b3f','a99a4e','c9ad5a')])
takken, tuin = city_parts(), Random(1629)
linde, wilg, eik, meidoorn, riet = (1,2,3,4), (5,6,7,8), (0,1,9,10), (2,3,4,7), (6,7,10,3,11,12)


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


def boom(x, d, z, h, spread=1., tint=linde, twijgen=20, n=10, blad=.84):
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


def knotwilg(x, d, z, h, scheuten=34, n=13):
    """A pollard willow: a stout, bent trunk with a knobbly head and a round broom of straight shoots."""
    span = TreeSpan(x,d,z,lof,takken)
    a, bast = tuin.uniform(0,tau), 'Wilgenbast'
    X, D, Z = x+.05*h*cos(a), d+.05*h*sin(a), z+.4*h
    romp_ = [(-.16,.115),(.0,.098),(.07*h,.08),(.2*h,.071),(.3*h,.078),(.355*h,.108),(.4*h,.12),(.45*h,.094),(.475*h,.04)]
    m = 9
    vs = [(x+(X-x)*max(0.,w/(.4*h))+r*h*(1.+.13*sin(3*j+a+9*w))*cos(tau*j/m),d+(D-d)*max(0.,w/(.4*h))+r*h*(1.+.13*sin(3*j+a+9*w))*sin(tau*j/m),z+w) for w,r in romp_ for j in range(m)]
    takken.add(vs,[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(len(romp_)-1) for j in range(m)],bast)
    for j in range(scheuten):
        b, el = 2.4*j+tuin.uniform(-.25,.25), radians(6.+80.*sqrt((j+.5)/scheuten)+tuin.uniform(-7.,7.))
        L = h*tuin.uniform(.4,.56)*(.86+.2*sin(el))
        uit, zij = xyz(cos(b),sin(b),0), xyz(-sin(b),cos(b),0)
        voet = xyz(X,D,Z+.03*h)+uit*.09*h*cos(el)
        plek = lambda t: voet+uit*L*cos(el)*(t+.12*t*t)+up*L*(sin(el)*t-.16*t*t*cos(el))
        if j%2 == 0:
            takken.tube((X+.08*h*cos(el)*cos(b),D+.08*h*cos(el)*sin(b),Z+.04*h),(X+(.09*h+.6*L)*cos(el)*cos(b),D+(.09*h+.6*L)*cos(el)*sin(b),Z+.04*h+L*(.56*sin(el)-.05)),.0085*h,bast,.004*h,3)
        for i in range(n):
            t = .16+.88*(i+.5)/n
            q, r = plek(t), h*tuin.uniform(.085,.125)
            for k in (-1,1):
                e = q+(uit*tuin.uniform(-.1,.6)+zij*k*tuin.uniform(.35,.95)+up*tuin.uniform(-.4,.7)).normalized()*r
                w = (e-q).cross(up).normalized()*r*.23
                lof.face([q,q.lerp(e,.5)-w,e,q.lerp(e,.5)+w],tuin.choice(wilg[1:] if t > .5 or el > 1. else wilg[:3]))
    span.finish()


def struik(x, d, z, r, tint=None):
    span = TreeSpan(x,d,z,lof,takken)
    tint = tint or tuin.choice((linde,wilg,meidoorn))
    for j in range(12):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/12)
        pluk(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*tuin.uniform(.7,1.)),.42*r,.36*r,tint,10,.8)
    span.finish()


def gaaf(naam='Crown clusters'):
    """Hand over what has been planted so far."""
    global takken
    if takken.vs:
        takken.draw(naam+' • takken',0,0,0)
    takken = city_parts()
    lof.flush(naam)['breeze'] = .34


for x,h,k in ((-6.6,1.35,linde),(-5.4,1.2,linde),(-1.7,1.3,eik),(-.5,1.45,linde),(6.7,1.3,linde),(7.9,1.4,linde),(14.2,1.4,linde),(15.6,1.25,eik),(19.4,1.45,linde),(20.7,1.3,linde),(22.,1.4,eik),(26.4,1.4,linde),(28.,1.3,linde),
              (-19.6,1.35,linde),(-21.,1.45,eik),(-24.2,1.3,linde),(-25.6,1.4,linde),(-29.,1.4,eik),(-12.4,1.3,linde),(-8.9,1.15,linde)):
    boom(x,muur_d(x)+1.,WAL-.02,h,1.12,k,18,9,.92)      # limes on the rampart
for m,r in BASTIONS:
    for a,h,k in ((.5,1.5,linde),(1.1,1.35,eik),(2.05,1.5,linde),(2.65,1.35,linde)):
        boom(m-(r-.95)*cos(a),muur_d(m)-(r-.95)*sin(a),WAL-.03,h,1.15,k,18,9,.92)
for x,d,h,k in ((-5.7,-6.7,.95,linde),(-5.7,-5.3,.95,linde),(-5.7,-3.9,.95,linde),(7.3,-6.3,.95,linde),(7.3,-4.9,.95,linde),(7.3,-3.5,.95,linde),(-3.4,-2.9,.8,linde),(8.9,-.2,1.2,eik),(9.3,1.,1.3,linde),(8.8,2.6,1.2,eik),
                (-12.4,-7.6,1.05,meidoorn),(-11.2,-8.4,.9,linde),(-8.4,-7.7,1.1,eik),(-9.6,-8.6,.8,meidoorn),(-12.7,-9.,1.,linde),(-8.1,-9.,.9,linde),(-9.,-.4,1.2,eik),(-8.3,.9,1.1,linde),(-16.2,.4,1.2,linde),(-11.4,1.2,1.2,eik)):
    boom(x,d,0.,h,1.15,k,16,9,.94)
for x,d,r in ((-10.4,-8.,.3),(-11.9,-8.9,.28),(-10.7,-9.2,.24),(-9.2,-7.2,.26),(-12.9,-6.7,.3),(8.6,-1.,.3),(-7.4,-.8,.3)):
    struik(x,d,0.,r)
for x in (-27.4,-24.6,-20.8,-10.9,-9.2,-5.2,-2.2,-.9,1.9,4.1,6.6,14.7,17.9,21.6,24.8):
    for i in range(tuin.randint(5,10)):       # what has rooted in the old brick and hangs over the coping
        u, z = x+tuin.gauss(0,.34), .44-.62*tuin.random()**1.5
        pluk(xyz(u,muur_d(u)-.17,z),.15,.13,tuin.choice((linde,meidoorn,wilg)),7,.8)
gaaf()
# Pollard willows in rows along the ditches, higher towards the viewer.
for x,d,h in ((13.1,-20.4,1.35),(13.6,-24.,1.4),(13.8,-28.4,1.55),(13.7,-33.2,1.7),(13.9,-38.6,1.85),(14.2,-44.6,2.05),(14.1,-51.2,2.25),(13.9,-58.4,2.5),(13.6,-65.6,2.7),
              (-12.9,-36.6,1.75),(-12.7,-41.6,1.9),(-12.4,-47.,2.05),(-12.2,-53.6,2.3),(-11.6,-60.8,2.5),(-12.1,-68.4,2.75),(-19.2,-28.6,1.5),(-19.1,-33.2,1.6),(24.2,-22.,1.45),(24.9,-29.,1.6),(18.3,-19.6,1.4),(-23.6,-21.7,1.4),(-26.,-21.,1.5)):
    knotwilg(x,d,grond(x,d),h,30 if h > 1.7 else 24,13 if h > 1.7 else 10)
gaaf()
for x,d,h in ((-7.7,-65.2,2.5),(8.1,-61.4,2.4),(-6.9,-49.8,1.95),(9.9,-47.6,1.95),(-9.6,-36.9,1.6),(11.9,-26.6,1.45),(10.6,-18.4,1.25),(-10.9,-19.6,1.3)):      # and a few within the phone's view
    knotwilg(x,d,grond(x,d),h,38 if h > 1.7 else 26,14 if h > 1.7 else 11)
for x,d,r in ((-10.6,-34.4,.42),(-12.9,-33.6,.5),(5.9,-40.4,.34),(-13.6,-24.4,.5),(11.7,-41.6,.42),(16.8,-61.6,.6),(-16.4,-57.,.6),(20.4,-40.6,.5),(-21.6,-46.,.6),(-15.4,-19.4,.4)):
    struik(x,d,grond(x,d)-.02,r)
gaaf()


def rietpol(x, d, z, h=.7, n=13):
    """A clump of reeds with brown heads."""
    for _ in range(n):
        a, b, k = x+tuin.uniform(-.28,.28), d+tuin.uniform(-.26,.26), h*tuin.uniform(.6,1.15)
        root = xyz(a,b,z-.1)
        buig, w = xyz(tuin.uniform(-.06,.2)*k,tuin.uniform(-.1,.1)*k,0), xyz(1,tuin.uniform(-.6,.6),0)*.02
        lof.face([root-w,root+w,root+up*k+buig],tuin.choice(riet[:4]))
        if tuin.random() < .42:
            top = root+up*(k+.08)+buig
            lof.face([top-w*.9,top+w*.9,top+up*.14+w*.4,top+up*.14-w*.4],tuin.choice((11,12)))


def halmen(x, d, h, n=7, tint=(1,2,3,4,10,11)):
    """Tall grass or sedge."""
    z = grond(x,d)
    for _ in range(n):
        a, b, k = x+tuin.uniform(-.17,.17), d+tuin.uniform(-.13,.13), h*tuin.uniform(.55,1.2)
        root, w = xyz(a,b,z-.03), xyz(1,tuin.uniform(-.7,.7),0)*.017
        lof.face([root-w,root+w,root+up*k+xyz(tuin.uniform(-.14,.17)*k/.3,0,0)],tuin.choice(tint))


def vrij(x, d, ruimte=.55):
    """Not on a path, not under the bridge."""
    return all(abs(weg.af(x,d)) > ruimte for weg in PADEN) and hypot((x-5.3)/2.7,(d+44.6)/.9) > 1.


n = 0
while n < 330:                            # reeds along the Dommel, thickest in its bends, and round the floods
    if n%5 < 3:
        s = tuin.uniform(14.,DOMMEL.lengte-18.)
        kant = tuin.choice((-1,1))
        if sin(.55*s+1.3*kant) < -.1:
            continue
        x, d, _ = DOMMEL.at(s,kant*(float(breed(s))+tuin.uniform(-.3,.4)))
    else:
        u,v,r,l,_ = tuin.choice(PLASSEN)
        a = tuin.uniform(0,tau)
        x, d = u+r*1.02*cos(a), v+l*1.02*sin(a)
        z = grond(x,d)
        if not WATER-.12 < z < WATER+.16 or (v > -27. and abs(x) < 6. and d > -22.):
            continue
    n += 1
    if vrij(x,d):
        rietpol(x,d,max(WATER,grond(x,d)),float(np.interp(d,(-75.,-45.,-18.),(.92,.66,.4))),12)


def pitrus(x, d, k):
    """A dark tuft of soft rush, the plant of wet pastures."""
    z = grond(x,d)
    for i in range(11):
        a, r = 2.4*i, .05*sqrt(i)*k
        root, w = xyz(x+r*cos(a),d+r*sin(a),z-.03), xyz(1,tuin.uniform(-.7,.7),0)*.016*k
        lof.face([root-w,root+w,root+up*k*tuin.uniform(.24,.42)+xyz(cos(a),sin(a),0)*k*.05*sqrt(i)],tuin.choice((0,1,9,1,10)))


n = 0
while n < 620:                            # in loose groups, thicker in the low spots
    x, d = tuin.uniform(-24.,24.), tuin.uniform(-80.,-15.5)
    if bd._fractal(np.array([.55*x]),np.array([.5*d]),41,3)[0] < .12 or tuin.random() > .3+.7*(d+80.)/64.:
        n += .02
        continue
    if vrij(x,d,.7) and grond(x,d) > WATER+.02 and vlek(ZEGGE,x,d) < .5 and maaien(np.array([x]),np.array([d]))[0][0] < .2:
        n += 1
        pitrus(x,d,float(np.interp(d,(-75.,-18.),(1.2,.72))))
for weg in PADEN[:2]:                     # longer grass that the mower leaves beside the paths
    for s in np.arange(.4,weg.lengte-.3,.17):
        o = tuin.choice((-1,1))*tuin.uniform(.42,.66)
        x, d, _ = weg.at(s,o)
        if hypot((x-5.3)/2.5,(d+44.6)/.7) > 1. and abs(x) < 16.:
            halmen(x,d,float(np.interp(d,(-75.,-18.),(.2,.1))),3,(1,2,3,10,2))
n = 0
while n < 2100:                           # tall grass near the viewer, sedge in its own patches
    if n%3 == 0:
        x, d, h = tuin.uniform(-13.,13.), -84.+38.*tuin.random()**.8, .3
        tint = (1,2,3,4,10,11)
    else:
        u,v,r,l,_ = tuin.choice(ZEGGE)
        a, k = tuin.uniform(0,tau), sqrt(tuin.random())
        x, d, h, tint = u+r*k*cos(a), v+l*k*sin(a), .34, (10,11,12,7,11,2)
    n += 1
    if vrij(x,d,.42) and grond(x,d) > WATER-.03:
        halmen(x,d,h*float(np.interp(d,(-75.,-20.),(1.1,.55))),6,tint)
lof.flush('Crown clusters • riet en zegge')['breeze'] = .3
bloemen = Batch([foliage('Bloem '+h,h) for h in ('f3cf36','f8f1e2','d274ae','8f6bb0','e9862f')])
for i in range(700):
    u,v,r,l,_ = tuin.choice(BLOEI)
    a, k = tuin.uniform(0,tau), sqrt(tuin.random())
    x, d = u+1.1*r*k*cos(a), v+1.1*l*k*sin(a)
    if not vrij(x,d) or grond(x,d) < WATER+.04:
        continue
    tint = tuin.choices((0,1,2,3,4),(5,4,3,1,.6) if i%2 else (2,2,5,2,.3))[0]
    for _ in range(8):
        a, b = x+tuin.uniform(-.34,.34), d+tuin.uniform(-.26,.26)
        q, r_ = xyz(a,b,grond(x,d)+tuin.uniform(.07,.22)), tuin.uniform(.024,.04)
        for k in range(3):
            c = pi*k/3
            bloemen.face([q+xyz(cos(c)*e*r_,sin(c)*e*r_,f*r_) for e,f in ((-1,0),(0,-.7),(1,0),(0,.7))],tint)
bloemen.flush('Quayside planting • natte weide')['breeze'] = .2


# --- Animals ------------------------------------------------------------------------------------------------------------------

group('17  •  Dieren')


def lijf(q, ringen, kleur, n=8):
    """A body through rings of (u, z, half width, half height). kleur(u, turn) names the paint of every patch."""
    delen = {}
    for (u,z,b,h),(U,Z,B,H) in zip(ringen,ringen[1:]):
        for j in range(n):
            a, c = tau*j/n, tau*(j+1)/n
            delen.setdefault(kleur((u+U)/2,(j+.5)/n),[]).append([(u,b*cos(a),z+h*sin(a)),(u,b*cos(c),z+h*sin(c)),(U,B*cos(c),Z+H*sin(c)),(U,B*cos(a),Z+H*sin(a))])
    for m,vs in delen.items():
        q.add([v for f in vs for v in f],[tuple(range(4*i,4*i+4)) for i in range(len(vs))],m)


def koe(p, x, d, turn, k=.8, vacht='zwart', houding='graast'):
    """A dairy cow: black or red pied, or a belted one. houding is graast, staat or ligt."""
    donker, wit, neer = dict(zwart='2d2b2e',rood='95503a',laken='2d2b2e')[vacht], 'f1ede3', houding == 'ligt'
    vlekken = [(lot.uniform(-.5,.5),lot.uniform(-.1,.6),lot.uniform(.17,.32)) for _ in range(5)]

    def kleur(u, a):
        if vacht == 'laken':
            return wit if abs(u+.03) < .19 else donker
        return donker if any(hypot(u-b,1.3*min(abs(a-c),1-abs(a-c))) < r for b,c,r in vlekken) else wit
    q = Vak(p,x,d,grond(x,d)-.015-(.3*k if neer else 0.),turn,k)
    lijf(q,[(-.57,.66,.05,.09),(-.53,.64,.17,.18),(-.36,.62,.21,.225),(-.1,.57,.235,.265),(.14,.57,.225,.255),(.34,.61,.185,.235),(.47,.65,.13,.18),(.53,.67,.05,.07)],kleur,10)
    for u,t in ((-.43,.0),(.34,.02)):
        for s in (-1,1):
            if neer:
                q.tube((u,s*.17,.38),(u+.26,s*.22,.33),.05,kleur(u,.9),.03,n=5)
            else:
                pas = lot.uniform(-.06,.06)
                q.tube((u,s*.11,.56),(u+.4*pas+t,s*.115,.27),.07,kleur(u,.75+.2*s),.036,n=5)
                q.tube((u+.4*pas+t,s*.115,.27),(u+pas,s*.115,.02),.034,wit,.036,n=5)
                q.block(u+pas+.01,s*.115,.025,.085,.075,.05,'3a3434')
    q.tube((-.56,0,.74),(-.62,0,.34),.016,donker,.026,n=4)
    if not neer:
        lathe(q,-.27,0,[(.32,.04),(.36,.09),(.45,.1)],'e0ae9c',6)
    if houding == 'graast':
        zij = lot.uniform(-.12,.12)
        nek, kop, snuit = (.69,zij,.42), (.67,zij,.45), (.8,zij*1.2,.12)
    else:
        zij = lot.uniform(-.2,.2)
        nek, kop, snuit = (.68,.5*zij,.84), (.65,.5*zij,.89), (.89,zij,.68)
    q.tube((.42,0,.7),nek,.16,donker,.1,n=7)
    a, bles = Vector(snuit)-Vector(kop), lot.random() < .6
    q.tube(kop,snuit,.105,donker,.066,n=7)
    if bles:                              # a white blaze down the forehead
        voor = Vector((-a.z,0,a.x)).normalized()*(.05 if a.x*-a.z > 0 else -.05)
        q.tube(tuple(Vector(kop)+a*.12+voor),tuple(Vector(snuit)-a*.1+voor*.6),.07,wit,.046,n=5)
    q.tube(tuple(Vector(snuit)-a*.1),tuple(Vector(snuit)+a*.08),.072,'d9a898',.052,n=7)
    for s in (-1,1):
        q.tube((kop[0]-.01,kop[1]+s*.07,kop[2]+.03),(kop[0]-.05,kop[1]+s*.21,kop[2]+.04),.045,donker,.016,n=4)


def steltloper(p, x, d, z, turn, k=.56, wit='f6f3ea', vleugel='2b2a2d', poot='c8462f', bek='d2492d', pikt=False):
    """A stork or heron on the look-out, or picking in the grass."""
    q = Vak(p,x,d,z,turn,k)
    for s in (-1,1):
        q.tube((.03*s,s*.045,-.06),(-.02,s*.045,.52),.017,poot,n=4)
    lijf(q,[(-.3,.52,.02,.02),(-.2,.55,.07,.07),(-.02,.61,.105,.115),(.13,.67,.085,.1),(.21,.73,.04,.05)],lambda u,a: wit,8)
    for s in (-1,1):
        q.tube((.02,s*.075,.62),(-.38,s*.035,.47),.062,vleugel,.02,n=5)
    if pikt:
        q.tube((.17,0,.7),(.33,0,.56),.042,wit,.032,n=5)
        q.tube((.33,0,.56),(.42,0,.36),.032,wit,.034,n=5)
        q.tube((.42,0,.37),(.51,0,.06),.024,bek,.006,n=4)
    else:
        q.tube((.17,0,.7),(.2,0,.95),.042,wit,.03,n=5)
        lathe(q,.215,0,[(.92,.02),(.96,.045),(1.,.045),(1.03,.012)],wit,6)
        q.tube((.25,0,.985),(.5,0,.92),.024,bek,.006,n=4)


def vogel(p, x, d, z, turn, k=1., kleur='f6f4ee', vleugel='e4e6e4', bek='e2a63a', hals=0.):
    """A duck, or a swan or goose with a long neck."""
    q = Vak(p,x,d,z,turn,k)
    rings(q,[[(u+a*cos(j*pi/3),b*sin(j*pi/3),h) for j in range(6)] for u,a,b,h in ((0.,.05,.03,.0),(0.,.12,.055,.03),(-.01,.11,.055,.08),(-.03,.04,.025,.11))],kleur)
    q.tube((-.03,0,.08),(-.18,0,.08),.036,vleugel,.006,n=5)
    q.tube((.08,0,.05),(.12,0,.12+hals),.022,kleur,.018,n=5)
    lathe(q,.125,0,[(.1+hals,.012),(.13+hals,.028),(.16+hals,.024),(.18+hals,.006)],kleur,6)
    q.tube((.145,0,.14+hals),(.19,0,.125+hals),.011,bek,.003,n=4)


p = city_parts()
kudde = ((3.4,-57.6,2.6,.92,'zwart','graast'),(5.2,-55.7,.4,.9,'zwart','staat'),(5.9,-58.7,3.5,.95,'rood','graast'),(7.2,-55.9,5.9,.9,'zwart','ligt'),(4.4,-60.7,.7,.96,'zwart','graast'),(8.6,-59.4,2.9,.95,'laken','graast'),
         (-7.7,-44.4,.3,.8,'zwart','graast'),(-6.3,-42.4,3.4,.78,'rood','graast'),(-4.7,-44.,.1,.8,'laken','staat'),(-3.5,-41.4,2.9,.76,'zwart','graast'),(-2.2,-43.2,.5,.78,'zwart','graast'),(-8.4,-40.6,.2,.76,'zwart','ligt'),
         (-5.4,-39.6,2.8,.74,'zwart','graast'),(-9.6,-42.6,3.3,.78,'rood','staat'),(-.4,-41.3,3.3,.76,'rood','graast'),(-10.4,-46.6,.2,.82,'zwart','graast'),(-10.2,-39.2,1.2,.74,'zwart','graast'),
         (15.6,-20.6,.4,.58,'zwart','graast'),(16.4,-32.2,2.8,.66,'zwart','graast'),(15.1,-49.4,3.,.82,'rood','graast'),(16.8,-47.8,.3,.8,'zwart','graast'),(21.2,-39.4,.4,.74,'zwart','graast'),(20.6,-35.8,3.4,.7,'zwart','ligt'),(22.4,-33.8,2.6,.7,'rood','graast'),
         (-14.6,-47.4,.4,.8,'zwart','graast'),(-16.4,-34.2,3.,.68,'zwart','graast'),(-14.6,-31.6,.3,.66,'rood','staat'),(-20.6,-39.6,.3,.72,'zwart','graast'),(-22.6,-36.4,2.8,.7,'zwart','graast'),(-14.2,-55.8,2.7,.88,'zwart','graast'))
for x,d,a,k,vacht,houding in kudde:
    koe(p,x,d,a+lot.uniform(-.2,.2),k,vacht,houding)
p.draw('Koeien',0,0,0)
p = city_parts()
for x,d,a,k,pikt in ((-2.8,-57.,2.6,.74,False),(-7.4,-55.4,.5,.74,True),(1.6,-33.4,2.2,.6,False),(3.4,-32.6,.6,.6,True),(-3.6,-30.,2.9,.58,False),(6.1,-29.,.4,.56,True),(-2.4,-32.4,.3,.6,True),(9.4,-54.2,2.8,.72,False),(16.6,-26.8,.5,.54,False),(-15.6,-43.6,2.6,.64,False)):
    steltloper(p,x,d,max(grond(x,d),WATER-.1),a,k,pikt=pikt)
for x,d,a,k,wit,vleugel in ((-5.3,-21.8,.3,.5,'c3c9cc','737f88'),(1.2,-30.9,2.9,.54,'c3c9cc','737f88'),(-1.6,-53.4,.2,.68,'c3c9cc','737f88'),(-8.4,-26.,.4,.52,'f7f6f0','eceae2'),(2.7,-48.,2.7,.62,'f7f6f0','eceae2'),(12.2,-55.,2.9,.66,'c3c9cc','737f88'),(20.6,-26.4,.4,.52,'f7f6f0','eceae2')):
    steltloper(p,x,d,max(grond(x,d),WATER-.1),a,k,wit,vleugel,'6a5b48','e0a13c')
for x,d,a,k,soort in ((-2.4,-24.6,.2,1.7,'z'),(-1.5,-25.4,.5,1.55,'z'),(3.6,-26.2,2.9,1.7,'z'),(-6.9,-28.4,.1,1.7,'e'),(-6.3,-28.8,.3,1.6,'e'),(-5.8,-28.1,.2,1.6,'e'),(4.6,-23.4,3.,1.5,'e'),(5.2,-23.8,2.8,1.5,'e'),(-.5,-61.2,1.9,1.9,'e'),(.6,-62.1,1.7,1.8,'e'),
                      (1.2,-23.2,.2,1.5,'e'),(1.9,-22.8,.1,1.5,'e'),(9.6,-51.2,.4,1.9,'e'),(8.9,-50.6,.2,1.8,'e'),(-8.6,-57.6,.3,2.,'e'),(15.6,-24.4,.3,1.6,'e'),(21.,-23.6,2.8,1.6,'z'),(-23.,-29.4,.2,1.7,'z'),(2.6,-24.4,2.7,1.4,'e'),(-3.8,-23.2,.4,1.4,'e')):
    if soort == 'z':
        vogel(p,x,d,WATER-.02,a,k,hals=.17)
    else:
        vogel(p,x,d,max(WATER-.015,grond(x,d)),a,k,*lot.choice((('8d7a64','6d5c4a','e2b03a'),('c9c4b8','8f887a','e2b03a'),('4a4f52','2f3436','f2efe6'))),.02)
for i in range(15):                       # geese on the short grass
    x, d = lot.gauss(4.6,1.5), lot.gauss(-37.2,1.)
    if PADEN[1].af(x,d) > .8 and DOMMEL.af(x,d) < -1.8 and grond(x,d) > WATER+.1:
        vogel(p,x,d,grond(x,d)+.02,lot.uniform(0,tau),1.7,'a89a86','7d705f','e58a3c',.1)
p.draw('Vogels',0,0,0)


# --- People -------------------------------------------------------------------------------------------------------------------

group('18  •  Mensen')


def fietser(p, x, d, z, turn, shirt, k=1.05):
    """Somebody on a bicycle."""
    q = Vak(p,x,d,z,turn,k)
    for u in (-.14,.14):
        q.tube((u,-.008,.1),(u,.008,.1),.1,'iron',n=12)
    for a,b in (((-.14,.1),(-.05,.24)),((-.05,.24),(.1,.25)),((-.02,.1),(.1,.25)),((.14,.1),(.09,.32))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.012,shirt,n=4)
    q.tube((-.055,0,.26),(.0,0,.45),.056,shirt,.068,n=6)
    for s in (-1,1):
        q.tube((-.0,s*.05,.42),(.1,s*.05,.33),.019,shirt,n=4)
    q.tube((-.055,.02,.26),(.05,.03,.24),.03,'293445',n=4)
    q.tube((.05,.03,.24),(.0,.03,.08),.022,'293445',n=4)
    q.tube((-.055,-.02,.26),(.03,-.03,.17),.03,'293445',n=4)
    q.tube((.03,-.03,.17),(-.05,-.03,.12),.022,'293445',n=4)
    lathe(q,.015,0,[(.45,.02),(.49,.046),(.54,.048),(.575,.012)],lot.choice(('c1845a','ebad87','d9a07a')),7)
    lathe(q,.008,0,[(.53,.052),(.565,.045),(.59,.01)],lot.choice(('49342a','322a23','c9a279','e8e4da')),7)


def visser(p, x, d, z, turn, jas):
    """An angler with a long rod on a folding stool."""
    q = Vak(p,x,d,z,turn)
    q.vertical(0,0,0,.18,.05,'443b3a',n=6)
    q.tube((0,.03,.17),(.17,.03,.16),.03,'443b3a',n=4)
    q.vertical(0,0,.17,.36,.058,jas,.064,n=7)
    lathe(q,0,0,[(.36,.02),(.39,.046),(.44,.046),(.47,.058),(.49,.012)],'a98b5c',7)
    q.tube((.03,0,.28),(1.35,0,.8),.011,'Hout',.004,n=3)
    q.block(-.2,.12,.06,.14,.1,.12,'3f6a8f')


def bank(p, x, d, z, turn):
    q = Vak(p,x,d,z,turn)
    for u in (-.24,.24):
        q.block(u,0,.06,.04,.18,.18,'Gietijzer')
    q.block(0,0,.16,.66,.2,.03,'Vlonder')
    q.block(0,.1,.28,.66,.03,.14,'Vlonder')


op = lambda k, s, o=0.: PADEN[k].at(s,o)[:2]
voet = lambda x, d, z: PAD+.03 if any(abs(w.af(x,d)) < .5 for w in PADEN) else grond(x,d)+.01
strollers('Wandelaars vooraan',14,[(*op(0,s,o),0.,n) for s,o,n in ((17.,.1,2),(25.4,-.1,3),(33.,.12,2),(39.6,-.12,2),(43.6,.1,1),(47.,-.1,3))]+[(6.7,-53.,0.,2),(-7.6,-70.,0.,2),(-1.6,-51.6,0.,2),(-3.1,-46.6,0.,1)],KLEDING,.52,ground=voet)
strollers('Wandelaars',15,[(*op(1,s,o),0.,n) for s,o,n in ((2.2,.1,2),(6.6,-.1,1),(9.8,.1,3),(13.6,-.1,2),(17.,.1,1),(20.2,-.12,2),(24.6,.1,3),(29.,-.1,2))]+[(3.1,-33.3,0.,2),(7.2,-39.6,0.,2)],KLEDING,.43,ground=voet)
strollers('Langs de muur',16,[(*op(2,s,o),0.,n) for s,o,n in ((5.,.1,2),(12.6,-.1,2),(17.2,.1,1),(21.4,.1,3),(25.,-.1,2),(29.6,.1,2),(33.,-.1,1),(36.2,.1,2),(39.2,-.1,3),(42.6,.1,2),(47.4,-.1,2),(50.6,.1,1),(54.,-.1,2),(58.6,.1,3),(65.,-.1,2))]+[(POORT,-13.6,0.,2)],KLEDING,.35,ground=voet)
wal_ = [(x,muur_d(x)+o,WAL,n) for x,o,n in ((-19.8,.6,2),(-12.,.55,2),(-9.6,.7,1),(-7.4,.6,2),(-4.2,.6,3),(-3.4,.7,1),(-1.,.55,2),(1.5,.6,2),(2.4,.7,3),(3.6,.55,2),(4.8,.6,1),(5.8,.6,2),(7.4,.55,2),(13.6,.6,2),(16.8,.6,2),(18.2,.6,1),(23.8,.6,2),(27.2,.6,2))]
wal_ += [(m+a,muur_d(m)-o,WAL,n) for m,a,o,n in ((-15.7,-1.2,.9,2),(-15.7,.8,1.2,2),(10.4,-.9,1.3,2),(10.4,.7,.8,3),(10.4,-1.4,.4,1))]
strollers('Op de wal',17,wal_,KLEDING,.33)
strollers('Op de Parade',18,[(x,d,.012,n) for x,d,n in ((1.6,-6.6,2),(2.9,-5.2,3),(3.8,-6.9,2),(.6,-4.4,2),(1.9,-3.4,2),(2.8,-2.2,4),(4.4,-3.8,2),(4.9,-5.6,1),(3.6,-1.8,2),(-1.2,-3.4,2),(5.8,-2.4,2),(2.2,-8.2,2),(1.4,-9.2,2),(3.3,-8.8,1),(6.4,-5.4,2))],KLEDING,.25)
strollers('Op de brug',19,[(*(BRUG[0][i]+(BRUG[1][i]-BRUG[0][i])*t+o*(-sin(brugas),cos(brugas))[i] for i in (0,1)),brug_z(t)+.01,n) for t,o,n in ((.3,-.12,2),(.55,.14,2),(.74,-.1,1))],KLEDING,.47)
p = city_parts()
for k,s,o,terug,m in ((0,20.8,.13,0,'3f6a8f'),(0,29.6,-.13,0,'c9503f'),(0,30.5,.12,0,'e2ad55'),(0,36.2,.14,1,'eff0ea'),(0,41.6,-.14,0,'5e7f63'),(0,42.5,.13,0,'c9503f'),(0,49.6,.13,1,'3f6a8f'),
                      (1,4.4,-.13,0,'e2ad55'),(1,11.6,.13,1,'3f6a8f'),(1,18.6,-.13,0,'c9503f'),(1,22.4,.13,1,'eff0ea'),(1,27.,-.12,0,'5e7f63'),
                      (2,9.4,-.12,0,'c9503f'),(2,19.,.12,1,'eff0ea'),(2,27.4,-.12,0,'3f6a8f'),(2,31.,.12,1,'e2ad55'),(2,34.8,-.12,0,'c9503f'),(2,45.,.12,1,'3f6a8f'),(2,52.4,-.12,0,'5e7f63'),(2,61.4,.12,1,'c9503f')):
    x, d, a = PADEN[k].at(s,o)
    fietser(p,x,d,PAD+.012+.006*k,a+pi*terug,m,float(np.interp(d,(-75.,-44.,-16.),(1.16,1.,.66))))
for (x,d),o,h in ((DOMMEL.at(50.,-2.)[:2],1.,'3f6a8f'),(DOMMEL.at(45.4,2.15)[:2],-1.,'5e7f63'),(DOMMEL.at(58.6,-1.95)[:2],1.,'c9503f')):
    visser(p,x,d,grond(x,d),DOMMEL.at(DOMMEL.bij(x,d))[2]+o*pi/2+.2,h)
for k,s,o in ((1,9.8,-.86),(1,17.2,-.8),(0,37.6,.92),(2,37.6,.62),(2,22.8,.62)):
    x, d, a = PADEN[k].at(s,o)
    bank(p,x,d,grond(x,d),a+(pi if o < 0 else 0.))
q = Vak(p,3.45,-33.1,grond(3.45,-33.1),1.9)       # a telescope for the birds
for i in range(3):
    q.tube((.16*cos(tau*i/3),.16*sin(tau*i/3),-.02),(0,0,.36),.012,'Gietijzer',n=4)
q.tube((-.1,0,.38),(.17,0,.39),.03,'Gietijzer',.04,n=7)
p.draw('Fietsers en vissers',0,0,0)
p = city_parts()
for x,d,a in ((7.7,-36.2,.5),(6.6,-34.4,.9),(8.7,-38.4,.3),(4.5,-34.7,.7),(6.9,-40.6,.6),(15.2,-36.,.4),(16.6,-38.6,.8),(15.6,-42.4,.2),(17.,-61.,.5),(15.4,-64.6,.9),(-13.8,-49.,.5),(-16.4,-48.,.3)):
    z = grond(x,d)
    q = Vak(p,x,d,z+.24,a)
    q.tube((-.22,0,0),(.22,0,0),.26,'Baal',n=16)
    for s in (-1,1):
        q.tube((s*.221,0,0),(s*.227,0,0),.2,'c9ab66',n=14)
        q.tube((s*.228,0,0),(s*.234,0,0),.1,'b3934f',n=10)
p.draw('Hooibalen',0,0,0)
q = city_parts()                          # a flag on the right bastion
q.vertical(8.3,muur_d(8.3)+.5,WAL-.1,WAL+2.1,.028,'Wit',.018,n=6)
q.draw('Vlaggenmast',0,0,0)
tricolour('Vlag',8.28,muur_d(8.3)+.5,WAL+2.06,.95,('b5313a','f7f4ee','2c4a86'),pi)


# --- Light --------------------------------------------------------------------------------------------------------------------

group('19  •  Licht')


def lantaarn(p, x, d, z, h=1.05, watt=0.):
    """A lamp post with a lantern on top."""
    p.vertical(x,d,z-.06,z+.14,.04,'Gietijzer',.026,n=6)
    p.vertical(x,d,z+.14,z+h,.017,'Gietijzer',n=5)
    lathe(p,x,d,[(z+h,.03),(z+h+.11,.052)],'opal',4,pi/4)
    lathe(p,x,d,[(z+h+.11,.068),(z+h+.17,.012)],'Gietijzer',4,pi/4)
    if watt:
        lichten.append(((x,d,z+h-.08),watt))


p = city_parts()
for i,x in enumerate((-27.4,-22.6,-18.8,-11.,-7.8,-3.4,.7,4.7,7.3,12.8,17.6,21.4,25.2)):
    lantaarn(p,x,muur_d(x)+1.75,WAL-.06,.86,30.)
for x,d in ((-5.2,-1.2),(-.8,-2.2),(1.1,-6.9),(4.2,-6.2),(5.4,-1.6),(7.6,-1.8)):
    lantaarn(p,x,d,0.,.86,30.)
for i,s in enumerate(np.arange(4.,70.,4.4)):
    x, d, _ = PADEN[2].at(s,.56)
    lantaarn(p,x,d,grond(x,d),.95,34. if i%2 else 0.)
for k,delen in ((1,(3.4,9.,14.4,19.8,25.4)),(0,(29.,35.2,41.4,47.6))):
    for s in delen:
        x, d, _ = PADEN[k].at(s,.62)
        lantaarn(p,x,d,grond(x,d),float(np.interp(d,(-70.,-20.),(1.5,1.05))),46.)
p.draw('Lantaarns',0,0,0)
for (x,d,z),watt in lichten:
    lamp('Lantaarn',xyz(x,d,z),watt,.1,'ffc47c').visible_glossy = False
for x in (-9.4,-4.4,1.,5.6):              # lights that are only there to be mirrored in the flood, hardly before dusk
    ob = lamp('Weerschijn',xyz(x,muur_d(x)-.5,WAL+.9),1.,.1,'ffc47c')
    ob.visible_diffuse = ob.visible_camera = False
    for f,m in moments:
        key(ob.data,'energy',dict(day=0.,evening=.2,dusk=1.6,night=2.4,dawn=.2)[m],f)


def schijnwerper(van, naar, watt, maat=.3, tint='ffcf98'):
    lamp('Schijnwerper',xyz(*van),watt,maat,tint,xyz(*naar)).visible_glossy = False


kerk = sint_jan.punt
for van,naar,watt in (((20.,-44.,5.),(20.,-10.,24.),230.),((34.,-44.,5.),(33.,-10.,24.),230.),((48.,-44.,5.),(47.,-10.,24.),230.),((60.,-52.,4.),(KRUIS,-28.,22.),190.),((78.,-52.,4.),(KRUIS,-28.,26.),190.),
                      ((92.,-40.,4.),(88.,-10.,24.),190.),((118.,-34.,5.),(104.,-6.,22.),190.),((-6.,-34.,8.),(3.,-6.,46.),260.),((12.,-36.,16.),(6.,-6.,58.),240.),
                      ((KRUIS-14.,-20.,44.),(KRUIS,0.,56.),110.),((KRUIS+14.,-20.,44.),(KRUIS,0.,56.),110.),((-8.,-22.,52.),(4.,0.,66.),70.)):
    schijnwerper(kerk(*van),kerk(*naar),.3*watt,.4)
for x in (-27.,-22.2,-17.6,-14.,-10.2,-6.,-2.,2.,6.,8.8,12.2,16.,20.4,25.):
    m = next((m for m,r in BASTIONS if abs(x-m) < r),None)
    D = muur_d(x) if m is None else muur_d(m)-sqrt(max(0.,dict(BASTIONS)[m]**2-(x-m)**2))
    schijnwerper((x,D-1.25,PAD+.1),(x,D,.3),17.,.2,'ffcb96')
for van,naar,watt in (((-13.2,-2.6,.8),(-13.5,.6,2.2),60.),((-10.2,-7.4,.7),(-10.5,-4.4,1.3),50.),((8.9,20.,3.),(9.4,25.,5.),120.)):
    schijnwerper(van,naar,watt)
