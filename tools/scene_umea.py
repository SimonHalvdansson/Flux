"""Umeå on Midsummer's Eve, looking north-east (bearing 40 degrees) from Teg over the Ume river.

From left to right: Tegs bridge (3 degrees, at the left edge), the town hall above its park (30), the cultural centre Väven (42), the town church (49), the Church
Bridge (54) and the art museum on the campus (82). Almost 80 degrees of horizon are squeezed into the frame. That is why the far bank lies across the picture on the
left and bends away on the right, and why the two bridges spread towards the viewer. The church stands true to the compass, tower in the west and choir in the east.
The feast on the near bank, the sheds, the floating sauna, the raft, the steamer and the sawmill on the edge of the woods are invented.
Drawn from memory and unchecked: which way the church faces, the plan of Väven, the turret of the hotel, the bridges, the water tower and the outline of the woods.
"""
from math import acos, atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np
from mathutils import Vector

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from country_homes import Frame, finish
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, mål = 13., 3.9
vinkel = radians(pitch)
aim_camera(xyz(0.,-focus*cos(vinkel),mål+focus*sin(vinkel)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,mål))

import backdrop as bd  # reads the camera

lens = bd.Lens()
ÄLV = -.7                                     # the river. The quay lies at nought
STAD = .5                                     # the town stands on the edge of the river bank
GATA = 7.                                     # how far the streets are turned
KAJ = 0., .9                                  # where the plan of the town begins, on the edge of the quay
# The ground of the town drops away behind the first streets. The blocks from the kit take over behind the houses drawn here.
staden = bd.City('Umeå',1622,near=12.,far=64.,top=.4405,level=STAD-.03,turn=.27,shrink=.4,cell=(8.2,6.6),storey=.44,pitch=.33,street=.5,haze=(.04,.4),paint=46.,start=17.)

# --- Materials -------------------------------------------------------------------------------


def yta(namn, ljus, mörk, råhet=.75, mått=(2.4,2.6,2.9), relief=.011, metall=0.):
    return surface(namn,ljus,råhet,metall,(mörk,mått,relief))


def dygn(namn, ton, styrka, andel):
    """Let a surface glow by the hour. andel holds the share from dawn to night."""
    bs = material(namn).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(ton)
    for bild,fas in moments:
        key(bs.inputs['Emission Strength'],'default_value',styrka*andel[('dawn','day','evening','dusk','night').index(fas)],bild)


def brädor(namn, ljus, mörk, bredd, liggande=False, fog='6a6460', styrka=.7):
    """Boards drawn by the shader on a wall of any bearing, upright or lying."""
    g = bd._Graph(surface(namn,ljus,.8,texture=(mörk,(.9,.9,14.) if liggande else (9.,9.,.8),.006)))
    geo = g.node('NewGeometry')
    längs = geo.outputs['Position']
    if not liggande:
        längs = g.node('VectorMath',geo.outputs['True Normal'],längs,operation='CROSS_PRODUCT').outputs[0]
    våg = g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',g.node('SeparateXYZ',längs).outputs[2],bredd)),.5))
    skarv = g.node('MapRange',våg,.4,.49,0.,styrka).outputs[0]
    bas = g.bs.inputs['Base Color']
    g.set(bas,g.blend(skarv,bas.links[0].from_socket,color(fog),'MULTIPLY'))
    stöt = g.node('Bump',.5,.014)
    g.set(stöt.inputs['Height'],g.math('SUBTRACT',1.,skarv))
    g.set(stöt.inputs['Normal'],g.bs.inputs['Normal'].links[0].from_socket)
    g.set(g.bs.inputs['Normal'],stöt.outputs[0])


for namn,ljus,mörk in (
        ('Puts vit','f3efe5','dcd5c7'), ('Puts grädde','f1e3c6','d9c7a3'), ('Puts ockra','e4b970','c89a50'), ('Puts gul','efd292','d5b56e'), ('Puts grå','d0ccc3','b5afa5'), ('Puts rosa','e3bca3','c99c82'),
        ('Sandsten','dccdb4','bfad91'), ('Kalkvitt','efe8da','d8cfbd'), ('Granit','b8b1a8','938b83'), ('Granit röd','bfa396','9a7d71'), ('Kajsten','a69c92','766d65'), ('Betong','ccc7be','a6a198'), ('Asfalt','8a8783','73706d'),
        ('Kajgolv','cbc0b1','aa9f90'), ('Papp','5a5d64','464a51'), ('Plåt svart','4a4e56','373b42'), ('Plåt grå','8d959b','727a81'), ('Plåt röd','9f4638','7f3429'), ('Plåt brun','74503f','5a3c30'), ('Plåt grön','6e9486','55796c'),
        ('Skiffer','545a66','40454f'), ('Koppar','86b8a3','5d9280'), ('Kopparmörk','648f80','4a7164'),
        ('Timmer','a9835c','7e5d3f'), ('Bryggträ','bb9a74','917254'), ('Grått trä','a89e91','80776c'), ('Tjärat','4b3a30','30251f'), ('Lackat trä','a8683c','7c4727'), ('Mahogny','8f5133','6a3823'), ('Däck','d0b182','a88659'),
        ('Stam','6f5644','4e3b2e'), ('Tallbark','ad6c4a','7f4d35'), ('Knutvit','f5f1e7','dcd5c7'), ('Järn','353a40','25292d'), ('Bark på stock','7b5d47','573f30')):
    yta(namn,ljus,mörk)
for namn,ton in (
        ('Vit','f8f5ed'), ('Röd','bf352c'), ('Vinröd','84282b'), ('Blå','2f62a6'), ('Mörkblå','25365c'), ('Ljusblå','86b5d6'), ('Grön','2f7350'), ('Mossgrön','5f7440'), ('Gul','f0bf42'), ('Svart','2b2c31'), ('Lin','e3d6bd'), ('Rosa','df879b'),
        ('Lila','8a70b2'), ('Orange','e6762f'), ('Turkos','45a09c'), ('Grå','8a8d93'), ('Jeans','46607f'), ('Skinnbyxor','dcb25e'), ('Hud','e2ab8a'), ('Mörk hud','9c6c4b'), ('Hår brunt','4a352b'), ('Hår ljust','d8b87a'), ('Hår grått','c3c0ba'),
        ('Gummi','2b2c31'), ('Rep','a08e70'), ('Jordgubb','cf2a28'), ('Vadare','56604c'), ('Flaggblå','2466ab'), ('Flagggul','fccb2a'), ('Skum','f3f7f7')):
    surface(namn,ton,.55)
surface('Stål','c4cad0',.28,.7)
surface('Mässing','dcab4b',.32,.65)
surface('Bilglas','31434f',.14,.3)
surface('Lyktglas','ffdca2',.3,glow=7.)
surface('Glödlampa','ffc981',.3,glow=6.)
surface('Vitt ljus','fff0cf',.3,glow=6.)
surface('Rött ljus','ff4433',.32,glow=6.)
surface('Grönt ljus','43f08a',.32,glow=5.)
surface('Eld','ff9a3c',.4,glow=7.)
city_bond(yta('Kyrktegel','9a4031','702b21',.86))
city_bond(yta('Rådhustegel','b9553d','8f3d2c',.86))
city_bond(yta('Tegel rött','b25c45','8b4231',.86))
city_bond(yta('Tegel mörkt','96503f','723a2e',.86))
city_bond(yta('Tegel gult','d9b67f','b9935b',.86))
city_paving(yta('Kajhällar','cdc2b2','ab9f8f',.84,(2.,)*3,.01),.62,.44,0.)
yta('Torvtak','86a34e','5b7538',.95,(5.,5.,5.),.05)
city_pantiles('Tegelpannor','bf6243','8f432d',rib=.17,course=.1)
brädor('Falu röd','a8392b','83291e',.13)
brädor('Panel gul','f0cd7c','dcb45e',.12)
brädor('Panel blå','b3cddb','93b1c2',.12)
brädor('Panel vit','f4f0e6','dbd5c8',.12)
brädor('Panel tjärad','5a4334','3d2c22',.13)
brädor('Lärk','efd6aa','d3b484',.15,False,'9c7d5a',.6)
brädor('Lärk grå','d8c5a8','b5a182',.13,False,'8a755b',.6)

rutor = []
for i,(ljus,mörk,ton,styrka) in enumerate((
        ('46606f','2b3f4c','8c6446',.02), ('566a77','323f4a','c78747',.05), ('3e5663','27353f','ffc065',.6),
        ('4a4e57','25272d','ffbe73',1.5), ('57504f','2c2a2f','f3a052',1.2), ('62605f','2f2f35','ffd292',1.9))):
    rutor.append('Ruta %d'%i)
    surface(rutor[-1],ljus,.2,.18,(mörk,(5.,5.,2.),.001))
    dygn(rutor[-1],ton,styrka,(.4,.02,.22,.95,1.05))
surface('Kyrkfönster','3f4756',.2,.2,('262c39',(6.,6.,3.),.001))
dygn('Kyrkfönster','ffb45e',1.7,(.3,.0,.1,.95,1.))
surface('Vävglas','3f5663',.12,.3,('263a46',(3.,3.,2.),.001))
dygn('Vävglas','ffd9a0',1.3,(.4,.02,.08,.9,1.))
surface('Vävglas ljust','6b8794',.12,.25,('46606d',(3.,3.,2.),.001))
dygn('Vävglas ljust','ffe7bd',2.2,(.4,.02,.2,.95,1.))
surface('Vävpanel','f4f4ef',.38)
surface('Urtavla','f4edda',.5)
dygn('Urtavla','ffe2ac',1.5,(.3,.0,.05,.9,1.))

for släkt,toner in (
        ('Björk',('4f6d27','68882f','83a23b','9ab84a','b3cc5d','cadd78','e0eca0')),
        ('Lind',('2f4f28','406533','55803d','6d9748','87ad56','a3c269','bfd486')),
        ('Tall',('1c3324','284634','385b39','4b7142','638a50','80a163','9db87c')),
        ('Vass',('4e6630','66803a','809a48','9bb15a','b5c572','cdd68d','e2e4ab')),
        ('Lupin',('4a3288','5f42a6','7a57c0','9a72d2','bb8fdf','d993cf','eeb4d6')),
        ('Hundkex',('9fae7a','c9d1ac','e9ebd8','f6f6ec','fbfbf5','fdfdf9','fffffd')),
        ('Smörblomma',('c79a16','dfb31c','f0c524','f8d43a','fbdf5c','fde985','fff2ae'))):
    for i,ton in enumerate(toner):
        foliage('%s %d'%(släkt,i),ton,(toner[max(0,i-1)],(9.,9.,9.),.02))
for i,ton in enumerate(('3f6a2c','55843a','6d9c48','86b257')):      # the birch leaves tied to the maypole do not move
    yta('Lövat %d'%i,ton,('2f5322','41692c','55813a','6b9648')[i],.8,(7.,7.,7.),.03)


def ruta(rng, varm=False):
    return rutor[rng.choice((0,1,2,3,3,4,5) if varm else (0,0,0,1,1,2,2,3,4,5))]


def fält(g, namn):
    return g.node('Attribute',attribute_name=namn).outputs['Fac']


def mellan(g, v, a, b):
    return g.node('MapRange',v,a,b,0.,1.).outputs[0]


def stadens_golv():
    """Streets with pavements, park walks, lawns and yards in one material. The mesh says what lies where."""
    g = bd._Graph(surface('Stadsgolv','bfb5a5',.86))
    gård = g.blend(mellan(g,g.noise(1.3,4.),.35,.65),color('b8ad9d'),color('cdc3b3'))
    gräs = g.blend(mellan(g,g.noise(.9,4.),.36,.64),color('6f8a3c'),color('8fa94e'))
    gräs = g.blend(g.math('MULTIPLY',mellan(g,g.noise(6.,2.),.5,.7),.4),gräs,color('b4c46a'))
    ut = g.blend(fält(g,'Gräs'),gård,gräs)
    ut = g.blend(mellan(g,fält(g,'Gång'),-.02,.02),ut,g.blend(mellan(g,g.noise(3.,3.),.3,.7),color('cdbb9c'),color('e2d3b8')))
    väg = fält(g,'Gata')
    ut = g.blend(mellan(g,väg,-.27,-.25),ut,g.blend(mellan(g,g.noise(4.,3.),.3,.7),color('c3b9aa'),color('d6ccbe')))
    ut = g.blend(mellan(g,väg,-.012,.012),ut,g.blend(mellan(g,g.noise(1.4,4.),.3,.7),color('827f7c'),color('94918d')))
    ut = g.blend(fält(g,'Strand'),ut,g.blend(mellan(g,g.noise(3.2,4.),.4,.6),color('756c62'),color('a89d8e')))
    g.set(g.bs.inputs['Base Color'],ut)


def ängens_mark():
    """The meadow: tall grass full of flowers, a mown lawn for the dance, trodden paths and a stony beach."""
    g = bd._Graph(surface('Äng','93a94e',.9))
    hög = g.blend(mellan(g,g.noise(.7,5.),.36,.64),color('6c8a38'),color('9cb14f'))
    hög = g.blend(g.math('MULTIPLY',mellan(g,g.noise(3.4,4.),.45,.7),.6),hög,color('4f7230'))
    for ton,skala,låg,stark in (('f3cf3a',8.5,.62,.9),('fbfaf0',10.5,.64,.85),('9a78c8',5.2,.67,.6)):      # buttercups, daisies, lupins far too many to model
        prick = g.math('MULTIPLY',mellan(g,g.noise(skala,1.),låg,låg+.05),mellan(g,g.noise(.55+.1*skala/5.,3.),.44,.6))
        hög = g.blend(g.math('MULTIPLY',prick,stark),hög,color(ton))
    klippt = g.blend(mellan(g,g.noise(1.1,4.),.36,.64),color('7f9b45'),color('a1b85c'))
    klippt = g.blend(g.math('MULTIPLY',mellan(g,g.noise(7.,3.),.5,.7),.35),klippt,color('c2cf7c'))
    ut = g.blend(fält(g,'Klippt'),hög,klippt)
    ut = g.blend(mellan(g,g.math('ADD',fält(g,'Stig'),g.math('MULTIPLY',g.math('SUBTRACT',g.noise(3.,3.),.5),.3)),-.05,.07),ut,g.blend(mellan(g,g.noise(3.4,3.),.3,.7),color('c5ab84'),color('dcc6a1')))
    sten = g.blend(mellan(g,g.noise(2.6,4.),.38,.62),color('8f8272'),color('cbbda6'))
    ut = g.blend(mellan(g,g.math('ADD',fält(g,'Strand'),g.math('MULTIPLY',g.math('SUBTRACT',g.noise(1.9,4.),.5),.7)),.42,.6),ut,sten)
    ut = g.blend(g.math('MULTIPLY',fält(g,'Vått'),.7),ut,color('4d463d'))
    ut = g.blend(mellan(g,fält(g,'Väg'),-.24,-.18),ut,g.blend(mellan(g,g.noise(3.,3.),.3,.7),color('b5a78f'),color('cbbda4')))
    ut = g.blend(mellan(g,fält(g,'Väg'),-.012,.012),ut,g.blend(mellan(g,g.noise(1.4,4.),.3,.7),color('827f7c'),color('94918d')))
    g.set(g.bs.inputs['Base Color'],ut)
    stöt = g.node('Bump',.5,.05)
    g.set(stöt.inputs['Height'],g.noise(3.2,5.))
    g.set(g.bs.inputs['Normal'],stöt.outputs[0])


def nävern():
    """White birch bark with dark marks that lie across the stem."""
    g = bd._Graph(surface('Näver','f2ede3',.72))
    märke = g.math('MULTIPLY',mellan(g,g.noise(1.,3.,(4.,4.,22.)),.55,.62),mellan(g,g.noise(1.,2.,(1.6,1.6,4.)),.4,.54))
    g.set(g.bs.inputs['Base Color'],g.blend(märke,g.blend(mellan(g,g.noise(2.,3.),.3,.7),color('d9d2c5'),color('f7f3ea')),color('38332f')))


stadens_golv()
ängens_mark()
nävern()

# --- Plan ------------------------------------------------------------------------------------


def stad(e, s):
    """A point of the town plan: e metres along the quay, s metres in from its edge."""
    a = radians(GATA)
    return KAJ[0]+e*cos(a)-s*sin(a), KAJ[1]+e*sin(a)+s*cos(a)


def karta(x, d):
    a = radians(GATA)
    x, d = x-KAJ[0], d-KAJ[1]
    return x*cos(a)+d*sin(a), d*cos(a)-x*sin(a)


def kurva(points, n=8):
    """A smooth line through (x, d) points."""
    p, ut = list(points), []
    m = len(p)
    for i in range(m-1):
        a, b, c, e = (p[min(m-1,max(0,i+k))] for k in (-1,0,1,2))
        for j in range(n):
            t = j/n
            ut.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in (0,1)))
    return ut+[tuple(p[-1])]


def mjuk(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def avstånd(linje, X, D, sluten=True):
    """Signed distance of points from an outline, positive inside. Works on arrays."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    bäst, inne = np.full(X.shape,1e9), np.zeros(X.shape,bool)
    for (a,b),(p,q) in zip(linje,linje[1:]+(linje[:1] if sluten else [])):
        u, v = p-a, q-b
        t = np.clip(((X-a)*u+(D-b)*v)/max(1e-9,u*u+v*v),0.,1.)
        np.minimum(bäst,np.hypot(X-a-t*u,D-b-t*v),out=bäst)
        if sluten and b != q:
            inne ^= ((b > D) != (q > D)) & (X < a+(D-b)*u/v)
    return np.where(inne,bäst,-bäst) if sluten else bäst


KAJ_V, KAJ_H = -17.6, 10.6                    # the ends of the stone quay on the plan
norrstrand = kurva([(-44.,-7.),(-31.,-4.2),(-24.,-2.7),(-20.,-1.75),stad(KAJ_V,0.)])+kurva([stad(KAJ_H,0.),(13.8,3.9),(17.8,7.),(22.2,12.2),(27.4,20.4),(33.6,31.6),(41.,47.)])
norrland = norrstrand+[(41.,110.),(-44.,110.)]
söderstrand = kurva([(-42.,-48.),(-31.,-46.),(-23.5,-43.8),(-17.6,-41.),(-13.,-38.7),(-9.4,-36.7),(-6.2,-35.8),(-2.8,-35.3),(.4,-34.5),(3.6,-33.6),(7.,-32.3),(10.5,-30.4),(14.,-27.7),(17.6,-23.5),(21.2,-17.4),(25.8,-8.4),(31.6,3.4),(39.,18.)])
söderland = söderstrand+[(39.,-100.),(-42.,-100.)]


def gatan(e):
    """The street along the quay, metres in from the edge: it swings towards the river round the church."""
    return 2.95-.9*float(mjuk((e+2.2)/4.))


FÄSTE = [(-17.7,-.55),(-17.05,.85),stad(-16.2,2.95)]            # from the end of Tegsbron to that street


def mark(x, d):
    """Height of the ground north of the river. Works on arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    inn = avstånd(norrland,x,d)
    e, _ = karta(x,d)
    grund = np.interp(d,_djup,_fall)
    kaj = mjuk((inn-1.25)/(1.2-.78*mjuk((e+2.4)/3.6)))        # steeper where the street gives way to the church
    vild = mjuk((inn+.9)/4.2)*(1.+.9/STAD)-.9/STAD
    andel = mjuk((e-KAJ_V)/1.2)*mjuk((KAJ_H-e)/1.2)
    z = grund-STAD*(1.-(andel*kaj+(1.-andel)*vild))
    ramp, från = avstånd(FÄSTE,x,d,False), np.hypot(x-FÄSTE[0][0],d-FÄSTE[0][1])                 # the way up to Tegsbron
    return z+np.maximum(0.,.42+.1*mjuk(från/2.4)-z)*mjuk((1.7-ramp)/1.05)


_djup = np.linspace(-30.,130.,1601)
_fall = np.array([staden.base(float(d))+.03 for d in _djup])


def äng(x, d):
    """Height of the meadow on the near bank."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    inn = avstånd(söderland,x,d)
    z = np.where(inn > 0.,1.02*(1.-np.exp(-np.maximum(0.,inn)/2.1)),.5*inn)
    return ÄLV+z+.07*mjuk(inn/3.)*bd._fractal(.22*x+4.,.26*d,13,3)


def kohd(x, d):
    return float(mark(x,d))


def tabell(värden, x0, d0, steg):
    """Look numbers up on a grid of points, for the many small things of the meadow."""
    def slå(x, d):
        i, j = (x-x0)/steg, (d-d0)/steg
        a, b = min(värden.shape[0]-2,max(0,int(i))), min(värden.shape[1]-2,max(0,int(j)))
        u, v = i-a, j-b
        return float((värden[a,b]*(1.-u)+värden[a+1,b]*u)*(1.-v)+(värden[a,b+1]*(1.-u)+värden[a+1,b+1]*u)*v)
    return slå


_X, _D = np.meshgrid(np.arange(-46.,46.1,.25),np.arange(-84.,20.1,.25),indexing='ij')
ängd = tabell(äng(_X,_D),-46.,-84.,.25)


upptaget = []                                # footprints: x, d and a radius


def ta(x, d, r):
    upptaget.append((x,d,r))


def ledigt(x, d, r):
    return all(hypot(x-a,d-b) > r+q for a,b,q in upptaget)


# --- Building blocks -------------------------------------------------------------------------


def lokal(q):
    """Camera-local coordinates of a point in the world."""
    return C*q.x-S*q.y, S*q.x+C*q.y, q.z


def syns(f, n=(0.,-1.,0.), at=(0.,0.,0.), vara=9.):
    """Whether a surface with this local normal can face the camera on one of the tabs."""
    x, d, z = lokal(f.p(*at))
    a, b, c = lokal(f.x*n[0]+f.d*n[1]+f.z*n[2])
    return a*(lens.x-x)+b*(lens.d-d)+c*(lens.z-z) > -vara


def platta(f, x, d, z, w, h, mat):
    """An upright panel that faces -d, centred at z."""
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def golv(f, x, d, z, w, l, mat):
    f.face([(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def rund(f, x, z, r, mat, d=0., n=16):
    """A disc that faces -d."""
    f.face([(x+r*cos(2*pi*i/n),d,z+r*sin(2*pi*i/n)) for i in range(n)],mat)


def svarv(f, nivåer, mat, n=8, x=0., d=0., fas=None, lock=True):
    """Stack regular polygons given as (height, radius)."""
    fas = pi/n if fas is None else fas
    ring = [(cos(fas+2*pi*i/n),sin(fas+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in nivåer for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(nivåer)-1) for i in range(n)]
            +([tuple(range(n*len(nivåer)-n,n*len(nivåer)))] if lock else []),mat)


def skiva(f, points, tjock, mat):
    """A slab on a flat face whose corners run anticlockwise seen from outside."""
    p = [Vector(q) for q in points]
    n = (p[1]-p[0]).cross(p[-1]-p[0]).normalized()*tjock
    k = len(p)
    f.shape(p+[q+n for q in p],[tuple(reversed(range(k))),tuple(range(k,2*k))]
            +[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],mat)


def sadeltak(f, b, e, r, d0, d1, mat, ut=.08, tjock=.05):
    """Gable roof over a house of width b, its ridge running inland from d0 to d1."""
    k = 1.+2*ut/b
    for s in (-1,1):
        p = [(s*b/2*k,d0,e+r-r*k),(s*b/2*k,d1,e+r-r*k),(0.,d1,e+r),(0.,d0,e+r)]
        skiva(f,p if s > 0 else p[::-1],tjock,mat)


def valmtak(f, b, l, e, r, mat, ut=.1):
    """A hipped roof on a house b wide and l deep."""
    b, l = b+2*ut, l+2*ut
    h = max(.03,.5*b-.9*.5*l) if b > l else .03
    v = max(.03,.5*l-.9*.5*b) if l >= b else .03
    a = [(-.5*b,-.5*l,e),(.5*b,-.5*l,e),(.5*b,.5*l,e),(-.5*b,.5*l,e)]
    q = [(-h,-v,e+r),(h,-v,e+r),(h,v,e+r),(-h,v,e+r)]
    f.shape(a+q,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mat)


def sidor(f, b, l):
    """The four fronts of a b by l house as (frame, length, seen). Each faces -d in its own axes."""
    for turn,x,d,n in ((0.,0.,-l*.5,b),(90.,b*.5,0.,l),(180.,0.,l*.5,b),(-90.,-b*.5,0.,l)):
        g = f.child(x,d,0.,turn)
        yield g, n, syns(g)


def fönster(f, x, z, w, h, rng, karm='Vit', fin=2, glas=None, varm=False, d=0., spröjs=3):
    """Two casements in a raised frame, centred at z. No bar stands at a quarter, a half or three quarters of a pane."""
    y = d-.034
    if fin:
        f.box(x,d-.015,z,w+.08,.03,h+.08,karm)
    else:
        y = d-.024
        platta(f,x,d-.012,z,w+.08,h+.08,karm)
    glas = glas or ruta(rng,varm)
    for s in (-1,1):
        platta(f,x+s*(w*.25+.007),y,z,w*.5-.014,h,glas)
    if fin > 1:
        for k in ((-.155,.165) if spröjs == 3 else (.07,)):
            platta(f,x,y-.008,z+k*h,w,.017,karm)
        f.box(x,d-.032,z+.5*h+.056,w+.14,.075,.032,karm)
        f.box(x,d-.03,z-.5*h-.052,w+.12,.07,.024,karm)


def skorsten(f, x, d, z, h, mat='Tegel mörkt', k=1.):
    f.box(x,d,z+h*.5,.21*k,.21*k,h,mat)
    f.box(x,d,z+h+.02,.27*k,.27*k,.045,mat)
    f.box(x,d,z+h+.07,.1*k,.1*k,.07,'Svart')


def spets(f, x, z, w, h, mat, d=0., n=5):
    """A pointed arch as a flat panel, w wide and h high above its sill."""
    r = 1.05*w
    slut = acos(1.-.5*w/r)
    z0 = z+h-r*sin(slut)
    kant = [(.5*w-r+r*cos(slut*i/n),z0+r*sin(slut*i/n)) for i in range(n+1)]
    f.face([(x+.5*w,d,z)]+[(x+u,d,v) for u,v in kant]+[(x-u,d,v) for u,v in kant[-2::-1]]+[(x-.5*w,d,z)],mat)


def båge(f, x, z, w, h, mat, d=0., n=7):
    """A round-headed panel, w wide and h high above its sill."""
    f.face([(x+.5*w,d,z)]+[(x+.5*w*cos(pi*i/n),d,z+h-.5*w+.5*w*sin(pi*i/n)) for i in range(n+1)]+[(x-.5*w,d,z)],mat)


# --- Ground ----------------------------------------------------------------------------------


def matta(name, X, D, Z, mat, behåll=None, **värden):
    """A sheet over a grid of points. behåll says which points matter, värden are read by the shader."""
    n, m = X.shape
    i, j = np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij')
    a = (i*m+j).ravel()
    quads = np.stack((a,a+m,a+m+1,a+1),1)
    if behåll is not None:
        quads = quads[behåll.ravel()[quads].any(1)]
    used, back = np.unique(quads,return_inverse=True)
    points = np.stack((X.ravel(),D.ravel(),Z.ravel()),1)[used]
    ob = mesh(name,[xyz(*p) for p in points.tolist()],back.reshape(quads.shape).tolist(),mat,True)
    for label,v in värden.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.broadcast_to(v,X.shape).ravel()[used].astype(np.float32))
    return ob


def yta_(name, loop, mat, z=0.):
    """One piece of level ground inside an outline."""
    if sum(a*q-p*b for (a,b),(p,q) in zip(loop,loop[1:]+loop[:1])) < 0.:
        loop = loop[::-1]
    return mesh(name,[xyz(x,d,z) for x,d in loop],[tuple(range(len(loop)))],mat)


BRO = (9.2,3.05), (14.6,-28.)                # Kyrkbron, from the town to Teg
# Streets with half their width, then walks.
gator = [([stad(-48.,2.95),*(stad(e,gatan(e)) for e in np.linspace(-2.2,2.6,13)),stad(9.39,gatan(9.))],.42),(FÄSTE,.42),
         ([stad(-48.,8.3)]+kurva([stad(9.39,8.3),(11.6,11.3),(13.4,13.),(14.2,15.6),(15.6,18.8),(19.8,22.),(27.,30.)],6),.4),([stad(-48.,12.6),stad(14.9,12.6)],.38),
         ([stad(9.39,1.),stad(9.39,22.)],.42),([stad(-4.85,2.95),stad(-4.85,22.)],.32),([stad(-9.4,2.95),stad(-9.4,22.)],.34),([stad(-14.2,8.3),stad(-14.2,22.)],.34),([stad(1.5,8.3),stad(1.5,22.)],.34)]
gångar = [([stad(-17.7,.7),(-22.,-1.1),(-30.,-2.8),(-46.,-5.6)],.17),([stad(9.9,2.3),(12.7,5.1),(16.6,7.9),(20.2,12.),(24.8,18.6)],.17),([stad(-7.,2.3),stad(-7.,4.5)],.3),
          ([(1.25,4.2),(.75,3.55)],.24)]
kajplan = [stad(-15.7,0.),stad(8.35,0.),stad(8.35,1.22),stad(-15.7,1.22)]


def linjer(lines, X, D):
    """How far inside the nearest of these ways a point lies."""
    best = np.full(np.shape(X),-9.)
    for points,w in lines:
        best = np.maximum(best,w-avstånd(points,X,D,False))
    return best


def stadsmark():
    """The town and its river bank in one sheet, with streets, walks, lawns and a stony shore, and the paved quay beside it."""
    xs = np.linspace(-37.,37.,250)
    ds = np.concatenate((np.arange(-8.,17.,.25),np.arange(17.,27.1,.6)))
    X, D = np.meshgrid(xs,ds,indexing='ij')
    E, T = karta(X,D)
    inn, kaj = avstånd(norrland,X,D), avstånd(kajplan,X,D)
    H = mark(X,D)-.3*mjuk(kaj/.25)
    def fyrkant(e0, e1, t0, t1):
        return mjuk((E-e0)/.12+.5)*mjuk((e1-E)/.12+.5)*mjuk((T-t0)/.12+.5)*mjuk((t1-T)/.12+.5)
    gräs = np.maximum.reduce([fyrkant(-60.,8.4,1.24,2.44),fyrkant(KAJ_V-.1,-15.6,.2,1.3),fyrkant(-9.,-5.25,3.45,4.8),fyrkant(1.2,8.9,3.3,7.8),fyrkant(2.5,8.9,2.5,3.6),fyrkant(-60.,-9.85,3.45,7.8),
                              ((E > 9.9) | (E < KAJ_V))*mjuk((inn-.3)/.3)*np.maximum(mjuk((8.-T)/.3+.5),mjuk((1.7-inn)/.3+.5)),.9*(bd._fractal(.35*X,.4*D,8,3) > .05)*(T > 8.8)])
    vid_kaj = (E > KAJ_V-.1) & (E < KAJ_H+.1)
    matta('Castle hill',X,D,H,'Stadsgolv',np.where(vid_kaj,inn > .35,inn > -.9) & (kaj < .3),Gata=linjer(gator,X,D),Gång=linjer([(kurva(p,6),w) for p,w in gångar],X,D),Gräs=np.clip(gräs,0.,1.),
          Strand=((E < KAJ_V+.2) | (E > 8.6))*(1.-mjuk((inn-.3)/.3)))
    yta_('Open forum',kajplan,'Kajhällar')


VÄG = [(BRO[1][0]-.17*1.2,BRO[1][1]+1.2),BRO[1],(15.6,-34.5),(17.4,-41.),(20.6,-48.),(26.,-56.)]
stigar = [([(11.8,-33.2),(8.4,-36.6),(4.6,-38.4),(2.6,-37.6),(2.7,-34.4)],.2),([(4.6,-38.4),(1.6,-41.),(-.6,-44.6),(-1.6,-50.),(-.4,-58.),(1.4,-80.)],.24),([(-4.4,-43.6),(-8.4,-42.4),(-13.6,-45.6),(-19.,-49.4),(-30.,-54.)],.2),([(11.8,-33.2),(15.7,-34.6)],.2),
          ([(-6.6,-40.4),(-6.4,-36.6)],.2)]
FEST = -2.8, -41.2                            # where the maypole stands


def ängsmark():
    """The meadow of Teg: mown where people dance and eat, tall and full of flowers everywhere else."""
    xs, ds = np.linspace(-33.,33.,228), np.concatenate((np.arange(-78.,-54.,.5),np.arange(-54.,-4.,.33)))
    X, D = np.meshgrid(xs,ds,indexing='ij')
    inn = avstånd(söderland,X,D)
    klippt = np.maximum.reduce([mjuk(1.5*(1.-np.hypot((X-FEST[0])/6.4,(D-FEST[1])/6.2))+.3),mjuk(1.5*(1.-np.hypot((X-5.)/6.2,(D+47.6)/6.6))+.3),mjuk(1.5*(1.-np.hypot((X-9.4)/5.4,(D+35.4)/3.4))+.3)])
    väg = linjer([(kurva(VÄG,6),.62)],X,D)
    H = äng(X,D)
    höjd = np.interp(np.minimum(0.,D-BRO[1][1]),(-9.,-1.,0.),(.42,.34,.33))
    H = H+(höjd-H)*mjuk((väg+.75)/.6)*(D < BRO[1][1]+1.3)
    matta('Shore',X,D,H,'Äng',inn > -1.3,Klippt=np.clip(klippt,0.,1.),Stig=linjer([(kurva(p,5),w) for p,w in stigar],X,D),Väg=np.where(D < BRO[1][1]+1.2,väg,-9.),
          Strand=1.-mjuk((inn-.1)/1.3),Vått=np.exp(-(np.maximum(0.,H-ÄLV)/.12)**2))


# --- Trees and flowers -----------------------------------------------------------------------


def klunga(g, c, r, s, släkt, rng, blad=30, mått=(.3,.52), platt=1.1):
    """One loose clump of leaves: darker ones close to the twig, bright ones around them."""
    for j in range(blad):
        inne = j%3 == 0
        b, v = 2.4*j+rng.uniform(-.4,.4), rng.uniform(-1.,.95)*(.6 if inne else 1.)
        q = r*sqrt(1.-.75*v*v)*(rng.uniform(.05,.5) if inne else rng.uniform(.6,1.15))
        p = c[0]+q*cos(b), c[1]+q*sin(b), c[2]+r*(platt*v-.45*(v < 0.)*rng.random())
        e, k = r*rng.uniform(*mått)*(1.5 if inne else 1.), b+rng.uniform(-.9,.9)
        ton = '%s %d'%(släkt,max(0,min(6,s-(1 if inne else 0)+round(1.3*v+rng.uniform(-.7,.7)))))
        u, w = (cos(k)*e,sin(k)*e), (-sin(k)*.42*e,cos(k)*.42*e)
        g.face([p,(p[0]+.5*u[0]-w[0],p[1]+.5*u[1]-w[1],p[2]+.04*e),(p[0]+u[0],p[1]+u[1],p[2]-.5*e),(p[0]+.5*u[0]+w[0],p[1]+.5*u[1]+w[1],p[2]-.02*e)],ton)


def björk(x, d, h, rng, z=None, namn='Crown clusters • björkar', klungor=24, blad=32, mått=(.28,.5), häng=2, bred=1.):
    """A birch: a white stem that forks, thin rising limbs, loose clumps of small leaves and shoots that hang from them."""
    z = kohd(x,d) if z is None else z
    f = Frame('Stammar',x,d,z)
    a0, lutar = rng.uniform(0.,6.28), rng.uniform(.01,.045)*h
    def stam(t):
        return lutar*sin(3.*t)*cos(a0), lutar*sin(3.*t)*sin(a0), h*t
    for i in range(4):
        p, q = stam(.22*i), stam(.22*(i+1))
        f.tube((p[0],p[1],p[2]-(.06 if i == 0 else 0.)),q,.02*h**.9*(1.-.2*i),'Näver',.02*h**.9*(.8-.2*i),7)
    g = f.child(name=namn)
    start = len(g.parts.faces)
    for i in range(klungor):
        t = (i+.5)/klungor
        a = a0+2.39996*i+rng.uniform(-.25,.25)
        w = bred*h*.225*sin(pi*(.14+.8*t))**.8*(1.1-.35*t)*rng.uniform(.6,1.1)
        X, Y, _ = stam(.28+.6*t)
        c = X+w*cos(a), Y+w*sin(a), h*(.31+.64*t)
        if i%2 == 0:
            f.tube(stam(.2+.62*t),c,.006*h,'Näver',.0025*h,3)
        r = h*rng.uniform(.085,.115)*(24/klungor)**.3
        s = max(1,min(5,round(2.7+2.2*(t-.4)+rng.uniform(-.8,.8))))
        klunga(g,c,r,s,'Björk',rng,blad,mått)
        for j in range(häng if t < .86 else 0):          # hanging shoots, chains of small leaves
            b = a+rng.uniform(-1.1,1.1)
            p, k = [c[0]+.9*r*cos(b),c[1]+.9*r*sin(b),c[2]-.4*r], .8*r*mått[1]
            for m in range(rng.choice((3,4,5))):
                u, v = cos(b+.9*m)*k*.3, sin(b+.9*m)*k*.3
                g.face([(p[0],p[1],p[2]),(p[0]+u,p[1]+v,p[2]-.5*k),(p[0],p[1],p[2]-1.1*k),(p[0]-u,p[1]-v,p[2]-.6*k)],'Björk %d'%max(1,min(6,s+rng.choice((-1,0,1)))))
                p[0], p[1], p[2] = p[0]+rng.uniform(-.12,.12)*k, p[1]+rng.uniform(-.12,.12)*k, p[2]-.85*k
    g.finish_crown(start)


def lövträd(x, d, h, r, rng, släkt='Lind', klungor=9, namn='Crown clusters • staden', z=None, tät=False, bas=.3):
    """A town tree: a short trunk, a few limbs and a rounded crown, paler towards the top."""
    z = kohd(x,d) if z is None else z
    f = Frame('Stammar',x,d,z)
    f.tube((0.,0.,-.06),(0.,0.,(bas+.2)*h),.028*h**.8,'Stam',.018*h**.8,n=6)
    for a in (.4,2.5,4.6):
        f.tube((0.,0.,(bas+.05)*h),(.42*r*cos(a),.42*r*sin(a),(bas+.36)*h),.014*h**.8,'Stam',.006,n=4)
    g = f.child(name=namn)
    start = len(g.parts.faces)
    for i in range(klungor):
        c = 1.-2.*(i+.5)/klungor
        a, q = 2.39996*i+rng.uniform(-.3,.3), .62*r*sqrt(max(0.,1.-.8*c*c))*rng.uniform(.85,1.12)
        k = r*rng.uniform(.46,.58)
        klunga(g,(q*cos(a),q*sin(a),h*(bas+.36+.27*c+rng.uniform(-.02,.02))),k,max(1,min(5,round(3.+1.3*c+rng.uniform(-.6,.6)))),släkt,rng,64 if tät else 38,(.24,.42) if tät else (.32,.54),.17*h/k)
    g.finish_crown(start)


def tall(x, d, h, rng, z=None, namn='Pine foliage • stranden'):
    """An old pine: a stem that turns red towards the top and flat clouds of needles on crooked limbs."""
    z = kohd(x,d) if z is None else z
    f = Frame('Stammar',x,d,z)
    a0, lut = rng.uniform(0.,6.28), rng.uniform(-.05,.06)*h
    f.tube((0.,0.,-.06),(.3*lut,0.,.3*h),.026*h,'Stam',.021*h,7)
    f.tube((.3*lut,0.,.3*h),(.65*lut,0.,.65*h),.021*h,'Tallbark',.015*h,7)
    f.tube((.65*lut,0.,.65*h),(lut,0.,.95*h),.015*h,'Tallbark',.005*h,5)
    g = f.child(name=namn)
    start = len(g.parts.faces)
    for i in range(14):
        t = i/13.
        a, w = a0+2.4*i, .24*h*sin(pi*(.22+.7*t))**.9*rng.uniform(.65,1.1)
        c = lut*(.55+.45*t)+w*cos(a), w*sin(a), h*(.5+.48*t)
        f.tube((lut*(.5+.45*t),0.,h*(.45+.46*t)),c,.007*h,'Tallbark',.003*h,4)
        klunga(g,c,h*rng.uniform(.085,.115),max(1,min(6,round(2.4+2.4*t+rng.uniform(-.6,.6)))),'Tall',rng,88,(.16,.31),.46)
    g.finish_crown(start)


def vass(f, x, d, w, l, n, h, rng, z=ÄLV):
    """A bed of young green reeds."""
    for _ in range(n):
        a, q = rng.uniform(0.,6.283), sqrt(rng.random())
        p, o = x+w*q*cos(a), d+l*q*sin(a)
        k, lut, åt = h*rng.uniform(.65,1.1), rng.uniform(.03,.24), rng.gauss(.4,.8)
        u, v, b = cos(åt), sin(åt), .017*h+.008
        s = 'Vass %d'%rng.choice((1,1,2,2,3,3,4))
        f.face([(p-b*v,o+b*u,z-.05),(p+b*v,o-b*u,z-.05),(p+lut*k*u,o+lut*k*v,z+k)],s)
        f.face([(p+b*v,o-b*u,z-.05),(p-b*v,o+b*u,z-.05),(p+lut*k*u,o+lut*k*v,z+k)],s)


def lupin(f, x, d, z, h, rng, blå=True):
    """A lupin: a rosette of fingered leaves and tall candles of flowers, darker below and pale at the tip."""
    for i in range(5):
        a = 1.26*i+rng.uniform(-.3,.3)
        c = x+.2*h*cos(a), d+.2*h*sin(a), z+h*rng.uniform(.18,.34)
        for j in range(5):
            b = a+(j-2)*.62
            e = .17*h
            u, v = cos(b)*e, sin(b)*e
            f.face([c,(c[0]+.55*u+.24*v,c[1]+.55*v-.24*u,c[2]+.05*h),(c[0]+u,c[1]+v,c[2]+.01*h),(c[0]+.55*u-.24*v,c[1]+.55*v+.24*u,c[2]+.05*h)],'Vass %d'%rng.choice((0,0,1,2)))
    for i in range(rng.choice((1,2,2,3))):
        a, k = rng.uniform(0.,6.28), h*rng.uniform(.82,1.12)
        p, q = x+.1*h*cos(a), d+.1*h*sin(a)
        f.tube((x,d,z),(p,q,z+.5*k),.012*h,'Vass 1',n=3)
        ton = 1 if blå else 4
        for j in range(8):
            t = j/7.
            r = .072*k*(1.-.72*t)
            s = 'Lupin %d'%min(6,ton+(1 if j > 4 else 0)+rng.choice((0,0,1)))
            for m in range(4):
                b = 1.571*m+.7*j
                u, v, w = r*cos(b), r*sin(b), z+k*(.46+.54*t)
                f.face([(p+.3*u-.5*v,q+.3*v+.5*u,w),(p+1.2*u,q+1.2*v,w+.01*k),(p+.3*u+.5*v,q+.3*v-.5*u,w),(p+.3*u,q+.3*v,w+.075*k)],s)


def hundkex(f, x, d, z, h, rng):
    """Cow parsley: thin stalks under lacy white umbels."""
    f.tube((x,d,z),(x+.03*h,d,z+.62*h),.013*h,'Vass 2',n=3)
    for i in range(3):
        a = 2.1*i+rng.uniform(-.3,.3)
        f.face([(x,d,z+.16*h),(x+.26*h*cos(a)-.05*h*sin(a),d+.26*h*sin(a)+.05*h*cos(a),z+.24*h),(x+.36*h*cos(a),d+.36*h*sin(a),z+.17*h),(x+.26*h*cos(a)+.05*h*sin(a),d+.26*h*sin(a)-.05*h*cos(a),z+.22*h)],'Vass %d'%rng.choice((0,1)))
    for i in range(rng.choice((4,5,6))):
        a, q = 2.4*i+rng.uniform(-.3,.3), h*(.08+.055*i)
        p = x+.03*h+q*cos(a), d+q*sin(a), z+h*rng.uniform(.84,1.02)
        f.tube((x+.03*h,d,z+.6*h),(p[0],p[1],p[2]-.01*h),.006*h,'Vass 3',n=3)
        r = h*rng.uniform(.075,.11)
        for j in range(5):
            b = 1.257*j+a
            e = p[0]+r*.8*cos(b), p[1]+r*.8*sin(b), p[2]+.01*h*(j%2)
            k = .52*r
            f.face([(e[0]+k*cos(b+m*1.571),e[1]+k*sin(b+m*1.571),e[2]+.12*k*(m%2)) for m in range(4)],'Hundkex %d'%rng.choice((2,3,4,5,6)))


def tuva(f, x, d, z, h, rng, n=6, släkt='Vass'):
    """A tuft of grass."""
    for _ in range(n):
        a, k = rng.uniform(0.,6.283), h*rng.uniform(.6,1.1)
        u, v, b = cos(a), sin(a), .035*h
        p, q = x+.1*h*u, d+.1*h*v
        f.face([(p-b*v,q+b*u,z-.02),(p+b*v,q-b*u,z-.02),(p+.34*k*u,q+.34*k*v,z+k)],'%s %d'%(släkt,rng.choice((0,1,2,2,3))))


# --- People and small things -----------------------------------------------------------------


tyger = ('Röd','Blå','Gul','Grön','Orange','Turkos','Vit','Mörkblå','Lin','Vinröd','Ljusblå','Rosa','Vit','Lila')


def vandrare(f, rng, h=.42):
    """A walker for the middle distance on a light summer evening."""
    h *= rng.uniform(.86,1.06)
    topp, hud = rng.choice(tyger), rng.choice(('Hud','Hud','Hud','Mörk hud'))
    steg = rng.uniform(.02,.1)*h
    kjol = rng.random() < .32
    ben = hud if kjol or rng.random() < .3 else rng.choice(('Jeans','Jeans','Svart','Lin','Mörkblå'))
    for s in (-1,1):
        f.tube((s*.05*h,s*steg,0.),(s*.045*h,0.,.47*h),.04*h,ben,.056*h,n=4)
        f.tube((s*.115*h,0.,.77*h),(s*.15*h,-s*steg,.45*h),.032*h,rng.choice((topp,hud)),n=4)
    if kjol:
        f.tube((0.,0.,.27*h),(0.,0.,.6*h),.17*h,topp,.085*h,n=7)
    f.tube((0.,0.,.41*h),(0.,0.,.81*h),.1*h,topp,.12*h,n=6)
    f.lump(0.,0.,.905*h,.064*h,.068*h,.083*h,hud,n=6)
    f.tube((0.,.01*h,.925*h),(0.,.01*h,1.01*h),.075*h,rng.choice(('Hår brunt','Hår ljust','Hår ljust','Hår grått','Vit','Röd','Lin')),.045*h,n=6)


def folk(namn, platser, rng, h=.42, höjd=kohd):
    """Couples and small groups around (x, d, z or None, how many)."""
    f = Frame(namn)
    for x,d,z,n in platser:
        way = rng.uniform(0.,360.)
        for i in range(n):
            a, q = 6.283*i/n+rng.uniform(-.4,.4), 0. if n == 1 else (.33+.06*n)*h
            p, o = x+q*cos(a), d+q*sin(a)
            vandrare(f.child(p,o,höjd(p,o) if z is None else z,way+rng.uniform(-40.,40.)),rng,h)


def krans(f, z, r, rng, n=9, d=0.):
    """A wreath of leaves and flowers on someone's hair."""
    for i in range(n):
        a = 2*pi*i/n
        f.lump(r*cos(a),d+r*sin(a),z,.3*r,.3*r,.27*r,('Vit','Lövat 2','Gul','Lövat 1','Blå','Lövat 3','Rosa')[(i+rng.randrange(2))%7],n=5,bands=3)


def gäst(f, rng, h=1., topp=None, ben=None, sitter=None, händer=None, hatt=None, kjol=False, hud=None):
    """Someone in the foreground, standing or on a seat of the given height. händer is a point that both hands reach for."""
    h *= rng.uniform(.95,1.04)
    topp, hud = topp or rng.choice(tyger), hud or rng.choice(('Hud','Hud','Hud','Hud','Mörk hud'))
    ben = ben or rng.choice(('Jeans','Lin','Mörkblå','Jeans',hud))
    o = 0. if sitter is None else sitter-.47*h
    for s in (-1,1):
        if sitter is None:
            f.tube((s*.05*h,s*.03*h,.03*h),(s*.043*h,0.,.47*h),.033*h,hud if kjol else ben,.05*h,n=6)
            f.box(s*.05*h,s*.03*h-.025*h,.016*h,.05*h,.1*h,.032*h,'Svart')
        else:
            f.tube((s*.05*h,.02*h,sitter+.05*h),(s*.06*h,-.22*h,sitter+.05*h),.045*h,ben,n=6)
            f.tube((s*.06*h,-.22*h,sitter+.05*h),(s*.06*h,-.24*h,sitter-.22*h),.036*h,ben,n=6)
        hand = händer or (s*.14*h,-.08*h,.5*h+o)
        armbåge = (s*.15*h,-.04*h if händer is None else .3*hand[1],.6*h+o)
        f.tube((s*.115*h,0.,.77*h+o),armbåge,.034*h,topp,n=5)
        f.tube(armbåge,(hand[0]+s*.02*h,hand[1],hand[2]),.027*h,topp if rng.random() < .5 else hud,.024*h,n=5)
        f.lump(hand[0]+s*.02*h,hand[1],hand[2],.024*h,.024*h,.024*h,hud,n=6)
    if kjol and sitter is None:
        f.tube((0.,0.,.2*h),(0.,0.,.58*h),.17*h,topp,.09*h,n=10)
    f.tube((0.,0.,.44*h+o),(0.,0.,.58*h+o),.093*h,topp,.088*h,n=8)
    f.tube((0.,0.,.57*h+o),(0.,0.,.79*h+o),.086*h,topp,.118*h,n=8)
    f.tube((0.,0.,.79*h+o),(0.,0.,.83*h+o),.118*h,topp,.05*h,n=8)
    f.lump(0.,-.004*h,.9*h+o,.058*h,.064*h,.078*h,hud,n=8,bands=4)
    if hatt == 'krans':
        f.lump(0.,.016*h,.925*h+o,.064*h,.066*h,.072*h,rng.choice(('Hår ljust','Hår ljust','Hår brunt')),n=8,bands=4)
        krans(f,.965*h+o,.066*h,rng)
    elif hatt:
        f.tube((0.,.006*h,.95*h+o),(0.,.006*h,.966*h+o),.115*h,hatt,n=10)
        f.tube((0.,.006*h,.966*h+o),(0.,.006*h,1.03*h+o),.066*h,hatt,.054*h,n=8)
    else:
        f.lump(0.,.016*h,.925*h+o,.064*h,.066*h,.072*h,rng.choice(('Hår brunt','Hår ljust','Hår ljust','Hår grått')),n=8,bands=4)


def dansare(f, rng, h, kvinna, vid, drag=0.):
    """A dancer in folk dress who holds hands with both neighbours. vid is the distance to a hand, drag how far the feet are ahead."""
    hud = 'Hud'
    if kvinna:
        kjol, liv = rng.choice((('Röd','Svart'),('Mörkblå','Vinröd'),('Grön','Röd'),('Vinröd','Mörkblå'),('Blå','Gul'),('Svart','Grön'))), 'Vit'
        f.tube((0.,0.,.13*h),(drag*.4,0.,.6*h),.215*h,kjol[0],.082*h,n=12)
        f.tube((0.,0.,.105*h),(0.,0.,.15*h),.219*h,rng.choice(('Gul','Röd','Vit')),.212*h,n=12)        # a band along the hem
        f.face([(-.1*h,-.2*h,.17*h),(.1*h,-.2*h,.17*h),(.05*h,-.09*h,.585*h),(-.05*h,-.09*h,.585*h)],rng.choice(('Vit','Lin','Gul')))
        for s in (-1,1):
            f.tube((s*.05*h+drag,0.,.02*h),(s*.05*h,0.,.16*h),.028*h,'Vit',n=5)
            f.box(s*.05*h+drag,-.02*h,.014*h,.045*h,.09*h,.028*h,'Svart')
        f.tube((0.,0.,.58*h),(0.,0.,.79*h),.082*h,kjol[1],.112*h,n=8)
    else:
        väst, liv = rng.choice(('Blå','Röd','Mörkblå','Grön','Vinröd')), 'Vit'
        for s in (-1,1):
            f.tube((s*.055*h+drag*(1.+.5*s),0.,.03*h),(s*.05*h+.3*drag,0.,.27*h),.032*h,'Vit',.038*h,n=6)
            f.box(s*.055*h+drag*(1.+.5*s),-.02*h,.016*h,.05*h,.1*h,.032*h,'Svart')
            f.tube((s*.05*h+.3*drag,0.,.26*h),(s*.045*h,0.,.48*h),.046*h,'Skinnbyxor',.06*h,n=6)
        f.tube((0.,0.,.44*h),(0.,0.,.79*h),.098*h,väst,.122*h,n=8)
        f.box(0.,-.108*h,.64*h,.03*h,.03*h,.26*h,'Vit')
    f.tube((0.,0.,.79*h),(0.,0.,.835*h),.114*h,liv,.045*h,n=8)
    for s in (-1,1):
        q, r = (s*.115*h,0.,.765*h), (s*.5*vid,0.,.6*h)
        f.tube(q,r,.038*h,liv,.032*h,n=6)
        f.tube(r,(s*vid,0.,.565*h),.03*h,liv,.024*h,n=5)
        f.lump(s*vid,0.,.565*h,.03*h,.03*h,.03*h,hud,n=5,bands=3)
    f.lump(0.,-.004*h,.9*h,.058*h,.064*h,.078*h,hud,n=8,bands=4)
    if kvinna:
        f.lump(0.,.016*h,.925*h,.065*h,.067*h,.073*h,rng.choice(('Hår ljust','Hår ljust','Hår brunt')),n=8,bands=4)
        krans(f,.968*h,.068*h,rng)
    elif rng.random() < .7:
        f.lump(0.,.016*h,.92*h,.063*h,.066*h,.06*h,rng.choice(('Hår brunt','Hår grått')),n=8,bands=4)
        f.tube((0.,.006*h,.95*h),(0.,.006*h,.965*h),.118*h,'Svart',n=11)
        f.tube((0.,.006*h,.965*h),(0.,.006*h,1.035*h),.068*h,'Svart',.056*h,n=9)
        f.tube((0.,.006*h,.966*h),(0.,.006*h,.984*h),.071*h,'Röd',n=9)
    else:
        f.lump(0.,.016*h,.925*h,.065*h,.067*h,.073*h,rng.choice(('Hår ljust','Hår brunt')),n=8,bands=4)


def flagga(f, h, l, namn='Flaggor', o=0., stång=True):
    """The yellow cross on blue on a white pole. The cloth moves in the app."""
    if stång:
        f.tube((0.,0.,-.05),(0.,0.,h),.008+.006*h,'Vit',.01,n=7)
        f.lump(0.,0.,h,.03+.004*h,.03+.004*h,.03+.004*h,'Mässing',n=7,bands=4)
    us, vs = (0.,.1,.21,.3125,.375,.4375,.54,.65,.77,.885,1.), (0.,.2,.4,.5,.6,.8,1.)
    b, m = city_parts(), len(vs)
    points = [(l*u,.1*l*u*sin(6.4*u+.5*v),-.625*l*v-.1*l*u*u) for u in us for v in vs]
    for ton in ('Flaggblå','Flagggul'):
        faces = [(i*m+j,i*m+j+1,i*m+j+m+1,i*m+j+m) for i in range(len(us)-1) for j in range(m-1) if (i in (3,4) or j in (2,3)) == (ton == 'Flagggul')]
        used = sorted({k for quad in faces for k in quad})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in quad) for quad in faces],ton)
    b.draw(namn,*lokal(f.p(0.,0.,.985*h)),radians(9.+o))['breeze'] = 1.


def lyktstolpe(x, d, h=1.25, watt=0., z=None, namn='Lyktor', höjd=kohd):
    """A slim lamp post with a round head."""
    z = höjd(x,d) if z is None else z
    f = Frame(namn,x,d,z)
    svarv(f,[(-.05,.045*h),(.1*h,.04*h),(.12*h,.02*h),(.86*h,.014*h)],'Järn',7)
    svarv(f,[(.86*h,.03*h),(.9*h,.062*h),(.95*h,.064*h)],'Lyktglas',8)
    svarv(f,[(.95*h,.08*h),(.975*h,.07*h),(1.01*h,.015*h)],'Järn',8)
    if watt:
        f.light('Gatlykta',(0.,-.1*h,.82*h),watt,.1,'ffc27c')


def bänk(f, w=.8, k=1.):
    f.box(0.,0.,.2*k,w,.22*k,.035*k,'Lackat trä')
    f.box(0.,.12*k,.34*k,w,.03*k,.15*k,'Lackat trä')
    for s in (-1,1):
        f.box(s*w*.38,.01,.1*k,.04*k,.2*k,.2*k,'Järn')


def bil(f, l, lack, rng):
    """A small car, its nose at +x."""
    w = .42*l
    f.prism([(-.5*l,.06*l),(.5*l,.06*l),(.5*l,.17*l),(.27*l,.21*l),(-.47*l,.21*l),(-.5*l,.18*l)],-.5*w,w,lack)
    f.prism([(-.44*l,.21*l),(.24*l,.21*l),(.08*l,.335*l),(-.32*l,.34*l)],-.44*w,.88*w,'Bilglas')
    f.box(-.12*l,0.,.342*l,.4*l,.8*w,.016*l,lack)
    for x in (-.31,.31):
        for s in (-1,1):
            f.tube((x*l,s*.36*w,.075*l),(x*l,s*.515*w,.075*l),.078*l,'Gummi',n=10)
    for s in (-1,1):
        f.box(.5*l,s*.34*w,.15*l,.012*l,.16*w,.03*l,'Vitt ljus')
        f.box(-.5*l,s*.34*w,.16*l,.012*l,.14*w,.03*l,'Rött ljus')


def buss(f, l, lack):
    w, h = .22*l, .27*l
    f.box(0.,0.,.5*h+.03*l,l,w,h,lack)
    for s in (-1,1):
        f.box(0.,s*(.5*w+.002),.66*h+.03*l,.94*l,.01,.36*h,'Ruta 5')
        for x in (-.3,.33):
            f.tube((x*l,s*.38*w,.045*l),(x*l,s*.52*w,.045*l),.048*l,'Gummi',n=10)
        f.box(s*(.5*l+.002),0.,.62*h+.03*l,.01,.86*w,.46*h,'Ruta 5')
    f.box(0.,0.,h+.045*l,.5*l,.6*w,.03*l,'Vit')


def cykel(f, k, lack, tröja=None, rng=None):
    """A bicycle along x, with its rider if there is a shirt for one."""
    for x in (-.17,.17):
        f.line([(k*(x+.12*cos(2*pi*i/10)),0.,k*(.125+.12*sin(2*pi*i/10))) for i in range(11)],.012*k,'Gummi',n=3)
    for a,b in (((-.17,.125),(-.03,.13)),((-.03,.13),(.12,.3)),((.12,.3),(-.07,.3)),((-.07,.3),(-.17,.125)),((-.03,.13),(-.08,.36)),((.17,.125),(.1,.38))):
        f.tube((k*a[0],0.,k*a[1]),(k*b[0],0.,k*b[1]),.012*k,lack,n=4)
    f.beam((-.12*k,0.,.37*k),(-.04*k,0.,.37*k),.02*k,.04*k,'Svart')
    f.tube((.1*k,-.07*k,.39*k),(.1*k,.07*k,.39*k),.01*k,'Stål',n=4)
    if tröja:
        f.tube((-.08*k,0.,.4*k),(.02*k,0.,.68*k),.07*k,tröja,.075*k,n=6)
        f.lump(.05*k,0.,.79*k,.055*k,.05*k,.062*k,'Hud',n=6)
        f.lump(.045*k,0.,.815*k,.06*k,.055*k,.05*k,rng.choice(('Röd','Vit','Gul','Blå')),n=6)
        for s in (-1,1):
            f.tube((.02*k,s*.05*k,.64*k),(.11*k,s*.07*k,.4*k),.022*k,'Hud',n=4)
            f.tube((-.06*k,s*.03*k,.38*k),(.04*k+s*.03*k,s*.04*k,.26*k),.034*k,'Jeans',n=4)
            f.tube((.04*k+s*.03*k,s*.04*k,.26*k),(-.02*k,s*.05*k,.1*k),.026*k,'Hud',n=4)


# --- The town church -------------------------------------------------------------------------

KYRKA = 2.6, 5.37


def lansett(f, x, z, w, h, d=0.):
    """A tall church window: pale stone round two lancets and a small round light."""
    spets(f,x,z,w,h,'Sandsten',d-.014)
    for s in (-1,1):
        spets(f,x+s*.235*w,z+.06*h,.36*w,.68*h,'Kyrkfönster',d-.028,3)
    f.face([(x+.14*w*cos(2*pi*i/10),d-.028,z+.8*h+.14*w*sin(2*pi*i/10)) for i in range(10)],'Kyrkfönster')


def fial(f, x, d, z, r, h, tegel=True):
    """A pinnacle: a square shaft of brick, a stone cap and a steep copper hat."""
    if tegel:
        f.box(x,d,z+.18*h,1.5*r,1.5*r,.36*h,'Kyrktegel')
        f.box(x,d,z+.37*h,1.9*r,1.9*r,.05*h,'Sandsten')
    svarv(f,[(z+.38*h,1.15*r),(z+h,.02)],'Koppar',4,x,d,pi/4)
    f.lump(x,d,z+h+.02,.028,.028,.03,'Mässing',n=6)


def kyrkan(rng):
    """The town church of 1894: dark red brick with pale stone, a slender green spire in the west, a transept and a polygonal choir in the east."""
    x, d = KYRKA
    z = kohd(x,d)-.02
    f = Frame('Stadskyrkan',x,d,z,40.)
    t, sten, tak = 'Kyrktegel', 'Sandsten', 'Skiffer'
    w, h = 1.6, 4.85
    f.box(0.,0.,.08,w+.2,w+.2,.44,'Granit')
    f.box(0.,0.,.5*h+.1,w,w,h-.2,t)
    for z1 in (1.7,3.,h-.03):
        f.box(0.,0.,z1,w+.09,w+.09,.08,sten)
    for s in (-1,1):                          # stepped buttresses
        for q in (-1,1):
            for z0,z1,k in ((0.,1.66,.34),(1.66,3.06,.28),(3.06,4.3,.21)):
                f.box(s*(.5*w-.02),q*(.5*w-.02),.5*(z0+z1),k,k,z1-z0,t)
                f.box(s*(.5*w-.02),q*(.5*w-.02),z1+.02,k+.05,k+.05,.05,sten)
            fial(f,s*(.5*w-.09),q*(.5*w-.09),h,.15,1.5)
    for i,(g,_,ser) in enumerate(sidor(f,w,w)):
        if not ser or i == 2:
            continue
        for u in (-.29,.29):                  # the belfry
            spets(g,u,3.14,.4,1.12,sten,-.014)
            spets(g,u,3.19,.29,1.,'Svart',-.028)
            for q in range(6):
                g.box(u,-.034,3.3+.13*q,.28 if q < 5 else .2,.02,.03,'Grått trä')
        for u in range(7):                    # a blind arcade below the cornice
            spets(g,-.54+.18*u,4.42,.12,.3,sten,-.014,3)
        g.face([(-.64,-.02,h),(.64,-.02,h),(0.,-.02,h+1.12)],t)           # a gable with the clock
        for s in (-1,1):
            g.beam((s*.7,-.03,h-.02),(0.,-.03+.002*s,h+1.2),.08,.07,sten)
        rund(g,0.,h+.4,.27,sten,-.034,20)
        rund(g,0.,h+.4,.225,'Urtavla',-.042,20)
        g.beam((0.,-.05,h+.4),(.085,-.05,h+.53),.024,.008,'Svart')
        g.beam((0.,-.056,h+.4),(-.03,-.056,h+.585),.018,.008,'Svart')
        if i == 3:                            # the west front, towards the river
            spets(g,0.,1.86,.8,1.02,sten,-.014,7)
            for u,k in ((-.235,.66),(0.,.8),(.235,.66)):
                spets(g,u,1.92,.2,k,'Kyrkfönster',-.028,3)
            p = g.child(0.,-.17,0.)           # the gabled porch
            p.box(0.,0.,.72,1.02,.36,1.2,t)
            p.face([(-.51,-.18,1.32),(.51,-.18,1.32),(0.,-.18,1.84)],t)
            sadeltak(p,1.02,1.32,.52,-.22,.2,'Koppar',.05,.04)
            for s in (-1,1):
                p.beam((s*.56,-.2,1.28),(0.,-.2+.002*s,1.9),.07,.06,sten)
            for k,(b,c,mat) in enumerate(((.74,1.06,sten),(.62,.97,t),(.52,.9,sten),(.42,.83,'Mahogny'))):
                spets(p,0.,.3,b,c,mat,-.192-.01*k)
            p.box(0.,-.235,.62,.02,.012,.62,'Järn')
            rund(p,0.,1.52,.09,'Kyrkfönster',-.2,10)
            for k in range(3):
                p.box(0.,-.29-.11*k,.24-.09*k,1.16+.12*k,.27+.02*k,.1,'Granit')
        else:
            lansett(g,-.08,1.84,.5,1.04)
            lansett(g,-.08,.5,.44,.98)
    svarv(f,[(h-.02,.86),(h+.3,.72),(h+.95,.585),(8.6,.045),(8.65,.02)],'Koppar',8,fas=pi/8)      # the spire
    for k in range(8):
        a = pi/8+2*pi*k/8
        f.tube((.59*cos(a),.59*sin(a),h+.95),(.05*cos(a),.05*sin(a),8.6),.017,'Kopparmörk',.008,4)
    for k in range(4):                        # little gabled lights on the spire
        for v,n,r in ((90.*k,1.,.57),(45.+90.*k,2.05,.355)):
            g = f.child(0.,0.,0.,v)
            if not syns(g):
                continue
            m, zb = (.14,h+n) if n < 2 else (.09,h+n)
            g.face([(-m,-r-.06,zb),(m,-r-.06,zb),(m,-r-.06,zb+1.9*m),(0.,-r-.06,zb+3.4*m),(-m,-r-.06,zb+1.9*m)],'Kopparmörk')
            g.face([(-.55*m,-r-.068,zb+.3*m),(.55*m,-r-.068,zb+.3*m),(.55*m,-r-.068,zb+1.7*m),(0.,-r-.068,zb+2.5*m),(-.55*m,-r-.068,zb+1.7*m)],'Svart')
            for s in (-1,1):
                g.face([(s*1.2*m,-r-.08,zb+1.75*m),(0.,-r-.08,zb+3.7*m),(0.,-r+.18,zb+3.7*m),(s*1.2*m,-r+.12,zb+1.75*m)][::s],'Koppar')
    f.lump(0.,0.,8.7,.075,.075,.075,'Mässing',n=8,bands=4)
    f.box(0.,0.,8.94,.03,.03,.42,'Mässing')
    f.box(0.,0.,9.,.22,.03,.03,'Mässing')
    q = f.child(.5*w+.12,-.5*w+.02,0.)        # the stair turret in the corner of the nave
    svarv(q,[(0.,.31),(.3,.31),(.32,.27),(3.32,.27)],t,8,lock=False)
    for z1 in (1.7,3.,3.34):
        svarv(q,[(z1-.04,.3),(z1+.04,.3)],sten,8)
    svarv(q,[(3.38,.34),(4.5,.02)],'Koppar',8)
    for z1 in (.9,2.1,2.7):
        platta(q,.02,-.262,z1,.07,.3,'Kyrkfönster')
    # Nave, transept and choir run away to the right.
    L, B, e, r = 4.5, 3.2, 2.2, 2.
    n = f.child(.5*w+.5*L,0.)
    n.box(-.04,0.,.08,L+.08,B+.12,.42,'Granit')
    n.box(-.03,0.,.5*e+.1,L+.06,B,e-.2,t)
    q = n.child(0.,0.,0.,90.)
    sadeltak(q,B,e,r,-.5*L-.02,.5*L+.02,tak,.1,.06)
    for s in (-1,1):
        n.box(0.,s*(.5*B+.03),e-.07,L,.08,.1,sten)
    q.tube((0.,-.5*L,e+r+.07),(0.,.5*L,e+r+.07),.04,'Koppar',n=5)
    for k in range(4):                        # copper vents on the slope
        u = -1.7+1.05*k
        n.face([(u-.11,-.86,3.28),(u+.11,-.86,3.28),(u,-.86,3.52)],'Kopparmörk')
        for s in (-1,1):
            n.face([(u+s*.15,-.88,3.26),(u,-.88,3.57),(u,-.52,3.57),(u+s*.15,-.72,3.36)][::s],'Koppar')
    n.face([(.5*L,-.5*B,e-.1),(.5*L,.5*B,e-.1),(.5*L,0.,e+r-.02)],t)
    for i,(g,m,ser) in enumerate(sidor(n,L,B)):
        if i in (1,3) or not ser:
            continue
        k = 6
        for j in range(k+1):
            u = (j/k-.5)*(L-.2)
            if i == 0 and 1.05 < u < 1.95 or i == 0 and j == 0:
                continue
            g.box(u,-.1,.82,.16,.22,1.64,t)
            g.shape([(u-.09,-.23,1.64),(u+.09,-.23,1.64),(u+.09,0.,1.98),(u-.09,0.,1.98)],[(0,1,2,3)],sten)
            fial(g,u,-.1,1.7,.07,.72,False)
        for j in range(k):
            if i == 0 and j == 0:
                continue
            lansett(g,((j+.5)/k-.5)*(L-.2),.52,.4,1.3)
    p = f.child(.5*w+3.36,-.5*B-.32)          # the transept
    b, l = 1.5, 1.2
    p.box(0.,0.,.08,b+.12,l+.12,.42,'Granit')
    p.box(0.,0.,.5*e+.06,b,l,e-.12,t)
    p.face([(-.5*b,-.5*l,e),(.5*b,-.5*l,e),(0.,-.5*l,e+1.42)],t)
    sadeltak(p,b,e,1.36,-.5*l-.03,.5*l+1.2,tak,.07,.05)
    for s in (-1,1):
        p.beam((s*(.5*b+.09),-.5*l-.04,e-.08),(0.,-.5*l-.04-.002*s,e+1.5),.1,.08,sten)
        p.box(s*.5*b,-.5*l,1.15,.22,.22,2.3,t)
        fial(p,s*.5*b,-.5*l,2.3,.12,.95)
    p.box(0.,-.5*l-.05,e+1.62,.03,.03,.3,'Mässing')
    p.box(0.,-.5*l-.05,e+1.66,.14,.03,.03,'Mässing')
    g = p.child(0.,-.5*l,0.)
    spets(g,0.,.6,.86,1.72,sten,-.014,7)
    for u,k in ((-.25,.98),(0.,1.14),(.25,.98)):
        spets(g,u,.68,.2,k,'Kyrkfönster',-.028,3)
    for u,v in ((-.13,1.86),(.13,1.86),(0.,2.06)):
        rund(g,u,v,.1,'Kyrkfönster',-.028,10)
    rund(g,0.,e+.62,.2,sten,-.014,14)
    rund(g,0.,e+.62,.14,'Kyrkfönster',-.026,14)
    g = p.child(.5*b,0.,0.,90.)
    if syns(g):
        lansett(g,0.,.56,.4,1.2)
    c = f.child(.5*w+L,0.)                    # the choir
    piste = [(cos(a)*1.12,sin(a)*1.12) for a in (-pi/2,-pi/4,0.,pi/4,pi/2)]
    for (a,b_),(p_,q_) in zip(piste,piste[1:]):
        c.face([(a,b_,-.1),(p_,q_,-.1),(p_,q_,1.95),(a,b_,1.95)],t)
        c.face([(1.09*a,1.09*b_,1.93),(1.09*p_,1.09*q_,1.93),(.0,.04*(b_+q_),3.2)],tak)
        g = c.child(.5*(a+p_),.5*(b_+q_),0.,degrees(atan2(q_-b_,p_-a)))
        if syns(g):
            lansett(g,0.,.5,.38,1.2)
            g.box(0.,-.02,1.9,.86,.06,.09,sten)
            g.box(0.,-.02,.1,.9,.08,.44,'Granit')
        c.box(1.02*a,1.02*b_,.9,.15,.15,1.8,t)
    for u,v in ((-.1,-1.9),(2.2,-3.3),(4.3,-3.6),(6.2,-1.7)):
        f.light('Kyrkan',(u,v,.12),40.,.25,'ffcf94',(u*.9+.3,-.4,2.6))
    f.light('Kyrkan',(-2.1,-.7,.12),40.,.25,'ffcf94',(-.6,0.,3.8))
    f.light('Kyrkan',(-1.6,-1.6,3.),24.,.25,'ffe2b0',(0.,0.,7.))
    for u,v,k in ((0.,0.,1.5),(2.2,0.,1.95),(4.2,0.,1.95),(6.,0.,1.4)):
        ta(*lokal(f.p(u,v,0.))[:2],k)


# --- The town hall and the hotel -------------------------------------------------------------


def trappa(f, x, d0, d1, z0, z1, w, n, mat='Granit'):
    """Broad steps that climb from depth d0 to d1."""
    for i in range(n):
        t = (d1-d0)/n
        z = z0+(z1-z0)*(i+1)/n
        f.box(x,d0+t*(i+.5)+.02,z-.15,w,t+.04,.3,mat if i%2 else 'Granit röd')


def rådhuset(rng):
    """The town hall of 1890: red brick with pale stone, a stepped gable in the middle and a slim clock turret above the ridge."""
    x, d = stad(-7.05,5.95)
    f = Frame('Rådhuset',x,d,STAD,GATA)
    b, l, bas, kt, t, sten = 3.75, 2.1, .5, .74, 'Rådhustegel', 'Sandsten'
    top = bas+2*kt
    f.box(0.,0.,.5*bas-.1,b+.1,l+.1,bas+.2,'Granit')
    f.box(0.,0.,bas+kt,b,l,2*kt,t)
    for z,h in ((bas+.02,.06),(bas+kt,.07),(top-.02,.09)):
        f.box(0.,0.,z,b+.09,l+.09,h,sten)
    valmtak(f,b,l,top+.02,.98,'Skiffer',.1)
    m, y = 1.22, -.5*l-.08                    # the middle, a step forward
    f.box(0.,y,.5*(top+.3),m,.24,top+.3,t)
    f.box(0.,y,.5*bas-.1,m+.08,.32,bas+.2,'Granit')
    for z in (bas+.02,bas+kt,top-.02):
        f.box(0.,y,z+.003,m+.09,.33,.07,sten)
    for k,(w,h) in enumerate(((m,.3),(.92,.32),(.62,.3),(.32,.28))):           # the stepped gable
        z = top+sum((.3,.32,.3,.28)[:k])
        f.box(0.,y+.02,z+.5*h,w,.2,h,t)
        f.box(0.,y+.02,z+h+.02,w+.07,.26,.05,sten)
        for s in (-1,1):
            f.lump(s*(.5*w-.03),y+.02,z+h+.09,.035,.035,.05,sten,n=6)
    f.tube((0.,y+.02,top+1.22),(0.,y+.02,top+1.5),.018,'Mässing',.006,5)
    f.prism([(-.44,top+.0),(.44,top+.0),(.0,top+.95)],y+.1,.9,'Skiffer')
    for i,(g,n,ser) in enumerate(sidor(f,b,l)):
        if not ser or i == 2:
            continue
        for s in (-1,1):                      # quoins
            for j in range(7):
                g.box(s*(.5*n-.07),-.012,bas+.13+.205*j,.16 if j%2 else .11,.03,.1,sten)
        k = 9 if i == 0 else 5
        for a in range(k):
            u = (a-.5*(k-1))*(n-.26)/k
            ut = -.2-.0 if i == 0 and abs(u) < .55 else 0.
            platta(g,u,ut-(.075 if ut else .055),.26,.17,.16,'Ruta 1')
            if i == 0 and a == k//2:          # the door
                båge(g,u,.44,.42,.72,sten,ut-.014)
                båge(g,u,.44,.32,.65,'Mahogny',ut-.028)
            else:
                båge(g,u,bas+.12,.27,.52,sten,ut-.014)
                båge(g,u,bas+.16,.2,.44,ruta(rng,True),ut-.028)
                platta(g,u+.006,ut-.036,bas+.36,.014,.38,'Vit')
            fönster(g,u,bas+kt+.38,.19,.4,rng,'Vit',2,d=ut,spröjs=2)
            g.box(u,ut-.02,bas+kt+.65,.32,.05,.05,sten)
    g = f.child(0.,y-.12,0.)                  # windows in the gable
    for u in (-.26,0.,.26):
        båge(g,u,top+.1,.2,.42 if u else .56,sten,-.014)
        båge(g,u,top+.13,.14,.36 if u else .5,'Ruta 5',-.026)
    rund(g,0.,top+.86,.1,sten,.018,12)
    rund(g,0.,top+.86,.07,'Ruta 3',.008,12)
    for u in (-1.35,1.35):                    # small stepped dormers on the roof
        z = top+.02
        for w,h in ((.44,.36),(.28,.14),(.13,.12)):
            f.box(u,-.5*l+.1,z+.5*h,w,.16,h,t)
            z += h
            f.box(u,-.5*l+.1,z+.012,w+.05,.2,.035,sten)
        fönster(f.child(0.,-.5*l+.02,0.),u,top+.22,.17,.22,rng,'Vit',1,varm=True)
        f.prism([(u-.2,top+.0),(u+.2,top+.0),(u,top+.52)],-.5*l+.16,.7,'Skiffer')
    for u,v in ((-1.2,.3),(1.2,.3),(-.55,.5)):
        skorsten(f,u,v,top+.5,.72,'Tegel mörkt',1.05)
    z = top+.9                                # the clock turret
    f.box(0.,0.,z+.2,.56,.56,.5,'Skiffer')
    f.box(0.,0.,z+.47,.62,.62,.05,sten)
    f.box(0.,0.,z+.72,.46,.46,.5,t)
    f.box(0.,0.,z+.99,.58,.58,.06,sten)
    for i,(g,_,ser) in enumerate(sidor(f,.46,.46)):
        if ser and i != 2:
            rund(g,0.,z+.73,.19,sten,-.012,18)
            rund(g,0.,z+.73,.16,'Urtavla',-.022,18)
            g.beam((0.,-.03,z+.73),(.06,-.03,z+.82),.02,.008,'Svart')
            g.beam((0.,-.034,z+.73),(-.02,-.034,z+.86),.016,.008,'Svart')
    svarv(f,[(z+1.02,.31),(z+1.16,.24),(z+1.2,.2)],'Koppar',8)
    for k in range(8):                        # the open lantern
        a = pi/8+2*pi*k/8
        f.tube((.165*cos(a),.165*sin(a),z+1.18),(.165*cos(a),.165*sin(a),z+1.56),.024,'Kopparmörk',n=4)
    svarv(f,[(z+1.18,.1),(z+1.56,.1)],'Lyktglas',8)
    svarv(f,[(z+1.55,.24),(z+1.6,.25),(z+1.68,.2),(z+1.8,.13),(z+1.92,.07),(z+2.5,.012)],'Koppar',8)
    f.lump(0.,0.,z+2.52,.04,.04,.04,'Mässing',n=7,bands=4)
    f.box(.05,0.,z+2.62,.14,.012,.05,'Mässing')
    # Steps up to the door, and across the street the park steps down to the quay.
    f.box(0.,-.5*l-.62,.204,1.484,.5,.4,'Granit')
    trappa(f,0.,-.5*l-1.5,-.5*l-.86,.02,.4,1.5,4)
    for s in (-1,1):
        f.box(s*.82,-.5*l-1.02,.26,.14,1.3,.52,'Granit')
        f.lump(s*.82,-.5*l-1.52,.62,.1,.1,.09,'Kajsten',n=8,bands=4)
        f.lump(s*.82,-.5*l-1.52,.74,.13,.13,.1,'Lövat 2',rng,n=7)
        flagga(f.child(s*1.55,-.5*l-1.15,-.02),2.5,.62,'Flaggor • rådhuset')
    q = Frame('Parktrappan',*stad(-7.05,0.),0.,GATA)
    trappa(q,0.,1.24,2.44,0.,STAD+.02,1.9,6)
    for s in (-1,1):
        q.box(s*1.05,1.8,.24,.2,1.36,.6,'Granit')
        svarv(q,[(.54,.07),(.62,.05),(.7,.14),(.78,.16)],'Järn',9,s*1.05,1.2)
        q.lump(s*1.05,1.2,.84,.16,.16,.1,'Lövat 2',rng,n=8)
        for k in range(7):
            q.lump(s*1.05+.13*cos(.9*k),1.2+.13*sin(.9*k),.9,.04,.04,.035,('Röd','Vit','Rosa')[k%3],n=5,bands=3)
    f.light('Rådhuset',(-1.3,-.5*l-1.2,.3),24.,.25,'ffcf94',(-1.,-.5*l,1.5))
    f.light('Rådhuset',(1.3,-.5*l-1.2,.3),24.,.25,'ffcf94',(1.,-.5*l,1.5))
    f.light('Rådhuset',(0.,-1.1,top+.8),10.,.2,'ffdca8',(0.,0.,z+1.2))
    for u in (-1.,0.,1.):
        ta(*lokal(f.p(u,0.,0.))[:2],1.35)


def hotellet(rng):
    """The grand hotel of the 1890s: cream plaster, a mansard roof and a round turret at the corner."""
    x, d = stad(-3.05,7.15)
    f = Frame('Stora hotellet',x,d,STAD,GATA)
    b, l, bas, kt, v, sten = 2.75, 1.9, .3, .62, 'Puts grädde', 'Kalkvitt'
    top = bas+3*kt
    f.box(0.,0.,.05,b+.08,l+.08,.5,'Granit')
    f.box(0.,0.,.5*top+.1,b,l,top-.2,v)
    for z in (bas+kt,top):
        f.box(0.,0.,z,b+.1,l+.1,.07,sten)
    def fasad(g, n, k):
        for a in range(k):
            u = (a-.5*(k-1))*(n-.2)/k
            for j in range(3):
                y = bas+(j+.52)*kt
                if j == 0:
                    båge(g,u,bas+.08,.3,.48,sten,-.014)
                    båge(g,u,bas+.1,.23,.42,ruta(rng,True),-.026)
                else:
                    fönster(g,u,y,.21,.36,rng,'Vit',2,spröjs=2)
                    if j == 1:
                        g.face([(u-.19,-.045,y+.27),(u+.19,-.045,y+.27),(u,-.045,y+.38)],sten)
    for i,(g,n,ser) in enumerate(sidor(f,b,l)):
        if ser and i != 2:
            fasad(g,n,6 if i == 0 else 4)
    mh = .74                                  # the mansard: a steep skirt with dormers and a low hat
    a = [(-.5*b-.06,-.5*l-.06),(.5*b+.06,-.5*l-.06),(.5*b+.06,.5*l+.06),(-.5*b-.06,.5*l+.06)]
    c = [(u*.86,w*.82) for u,w in a]
    f.shape([(*p,top+.03) for p in a]+[(*p,top+mh) for p in c],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],'Skiffer')
    valmtak(f.child(0.,0.,0.),2*c[1][0]-.1,2*c[2][1]-.1,top+mh,.26,'Plåt svart',.08)
    f.box(0.,0.,top+mh,2*c[1][0]+.03,2*c[2][1]+.03,.05,'Kopparmörk')
    for i,(g,n,ser) in enumerate(sidor(f,b,l)):
        if ser and i != 2:
            for u in ([-.9,-.3,.3,.9] if i == 0 else [-.42,.42]):
                g.box(u,.16,top+.3,.3,.3,.42,sten)
                platta(g,u,.0,top+.3,.17,.27,ruta(rng,True))
                g.prism([(u-.19,top+.5),(u+.19,top+.5),(u,top+.65)],-.03,.4,'Kopparmörk')
    q = f.child(-.5*b,-.5*l,0.)               # the turret
    svarv(q,[(0.,.5),(.3,.5),(.32,.44),(top+.5,.44)],v,16,lock=False)
    for z in (bas+kt,top,top+.5):
        svarv(q,[(z-.04,.48),(z+.04,.5),(z+.05,.44)],sten,16)
    for k in range(5):
        g = q.child(0.,0.,0.,-90.+36.*k)
        if syns(g):
            for j in range(4):
                y = bas+(j+.52)*kt-(.12 if j == 3 else 0.)
                platta(g,0.,-.448,y,.2,.36 if j < 3 else .28,'Vit')
                platta(g,0.,-.458,y,.14,.3 if j < 3 else .22,ruta(rng,True))
    svarv(q,[(top+.52,.5),(top+.62,.49),(top+.8,.42),(top+.98,.28),(top+1.08,.16),(top+1.18,.13),(top+1.3,.13),(top+1.34,.17),(top+1.44,.1),(top+2.,.012)],'Koppar',14)
    q.lump(0.,0.,top+2.02,.035,.035,.035,'Mässing',n=6)
    for u,w in ((.2,.3),(.9,.2)):
        skorsten(f,u,w,top+mh+.1,.42,'Puts vit',1.1)
    f.light('Hotellet',(-1.9,-1.9,1.),16.,.2,'ffcf94',(-1.2,-.9,1.7))
    ta(x,d,1.7)


# --- Väven -----------------------------------------------------------------------------------


def näverhus(f, hörn, z0, z1, rng, steg=.19, tak='Papp'):
    """An angular volume clad in white panels with broken bands of glass, like the marks in birch bark. hörn run anticlockwise."""
    n = len(hörn)
    f.shape([(x,d,z) for z in (z0,z1) for x,d in hörn],[tuple(range(n,2*n)),tuple(reversed(range(n)))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],'Vävpanel')
    mx, md = sum(p[0] for p in hörn)/n, sum(p[1] for p in hörn)/n
    f.face([(mx+.94*(x-mx),md+.94*(d-md),z1+.004) for x,d in hörn],tak)
    rader = max(1,round((z1-z0-.05)/steg))
    for (a,b),(p,q) in zip(hörn,hörn[1:]+hörn[:1]):
        m = hypot(p-a,q-b)
        g = f.child(.5*(a+p),.5*(b+q),0.,degrees(atan2(q-b,p-a)))
        if not syns(g):
            continue
        for j in range(rader):
            z = z0+.03+(j+.5)*(z1-z0-.05)/rader
            u = -.5*m+rng.choice((.0,.03,.1))
            while u < .5*m-.12:
                w = min(rng.choice((.3,.55,.8,1.2,1.7)),.5*m-u)
                h = steg*rng.choice((.46,.56,.6,.7))
                o = rng.uniform(-.1,.1)*steg
                platta(g,u+.5*w,-.012,z+o,w,h,rng.choice(('Vävglas','Vävglas','Vävglas','Vävglas ljust')))
                delar = max(1,int(w/.22))
                for k in range(1,delar):
                    platta(g,u+k*w/delar,-.018,z+o,.011,h,'Järn')
                u += w+rng.choice((.04,.07,.12,.24))


def väven(rng):
    """The cultural centre at the river: angular blocks shifted against each other, with slots of glass between them, over a ground floor of glass."""
    x, d = stad(-1.35,5.05)
    f = Frame('Väven',x,d,STAD,GATA)
    def glasvägg(hörn, z0, z1, mat, delning=0.):
        n = len(hörn)
        f.shape([(a,b,z) for z in (z0,z1) for a,b in hörn],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)
        for (a,b),(p,q) in zip(hörn,hörn[1:]+hörn[:1]) if delning else ():
            m = hypot(p-a,q-b)
            g = f.child(.5*(a+p),.5*(b+q),0.,degrees(atan2(q-b,p-a)))
            if syns(g):
                k = round(m/delning)
                for i in range(k+1):
                    g.box(-.5*m+m*i/k,-.012,.5*(z0+z1),.022,.03,z1-z0,'Vävpanel')
                g.box(0.,-.01,.03,m,.04,.08,'Granit')
    glasvägg([(-2.25,-.8),(1.2,-.94),(2.05,-.6),(2.,.9),(-2.2,.9)],-.1,.52,'Vävglas ljust',.24)
    näverhus(f,[(-2.6,-1.),(1.05,-1.16),(1.95,-.82),(1.9,.95),(-2.5,1.)],.46,1.28,rng)
    glasvägg([(-1.6,-.7),(1.6,-.8),(1.7,.8),(-1.5,.9)],1.27,1.4,'Vävglas ljust')
    näverhus(f,[(-1.5,-.72),(1.9,-1.3),(2.6,-.42),(2.35,.92),(-1.35,1.05)],1.39,2.2,rng)
    glasvägg([(-1.,-.4),(.75,-.55),(.8,.75),(-.9,.8)],2.19,2.32,'Vävglas ljust')
    näverhus(f,[(-1.2,-.3),(.42,-.72),(.86,.7),(-.76,1.08)],2.31,4.6,rng)
    glasvägg([(1.2,-.3),(2.1,-.5),(2.2,.7),(1.3,.8)],2.19,2.3,'Vävglas ljust')
    näverhus(f,[(1.02,-.36),(2.3,-.78),(2.42,.66),(1.18,.95)],2.29,3.3,rng)
    f.box(-.2,.3,4.72,.6,.5,.26,'Vävpanel')
    f.box(1.7,.3,3.42,.5,.5,.24,'Vävpanel')
    # The roof terrace on the left with a deck, tables and a rail.
    golv(f,-2.03,.02,1.29,.8,1.7,'Bryggträ')
    for u,v in ((-2.2,-.6),(-1.9,.1),(-2.2,.6)):
        svarv(f,[(1.29,.02),(1.46,.02),(1.465,.12),(1.48,.12)],'Vit',8,u,v)
    for u,v,k in ((-1.86,-.4,80.),(-2.24,-.25,-40.),(-1.86,.4,190.)):
        vandrare(f.child(u,v,1.292,k),rng,.4)
    for a,b in (((-2.56,-.96),(-1.6,-1.)),((-2.46,.94),(-2.56,-.96))):
        for z in (1.4,1.5):
            f.tube((*a,z),(*b,z),.008,'Stål',n=3)
    for u in (-1.5,-.4,.7):                   # light over the entrance on the walk
        f.light('Väven',(u,-1.6,.42),10.,.2,'ffdfae',(u,-.8,.3))
    for u in (-1.6,0.,1.6):
        ta(*lokal(f.p(u,0.,0.))[:2],1.35)


# --- Houses ----------------------------------------------------------------------------------


def trähus(x, d, turn, b, l, vägg, tak, rng, *, n=2, veranda=0, z=None, brant=.5, frontespis=True):
    """A wooden town house: boards, white corners and window frames, a porch of turned posts and a gabled middle."""
    z = min(kohd(x+i*.5*b,d+j*.5*l) for i in (-1,1) for j in (-1,1)) if z is None else z
    f = Frame('Trähusen',x,d,z,turn)
    kt, bas = .54, .2
    top, r = bas+n*kt+.08, brant*l
    f.box(0.,0.,.02,b+.05,l+.05,.42,'Granit')
    for i,(g,m,ser) in enumerate(sidor(f,b,l)):
        g.face([(-.5*m,0.,.15),(.5*m,0.,.15),(.5*m,0.,top),*([(0.,0.,top+r)] if i%2 else []),(-.5*m,0.,top)],vägg)
        if not ser or i == 2:
            continue
        for s in (-1,1):
            g.box(s*(.5*m-.035),-.014,.5*(top+.2),.09,.04,top-.2,'Knutvit')
        g.box(0.,-.012,bas+kt+.02,m,.03,.05,'Knutvit')
        k = max(2,round((m-.1)/.46))
        for j in range(n):
            for a in range(k):
                u = (a-.5*(k-1))*(m-.24)/k
                if j == 0 and i == veranda and abs(u) < .4:
                    continue
                fönster(g,u,bas+(j+.56)*kt,.2,.3,rng,'Knutvit',2 if i == 0 else 1,spröjs=2)
        if i%2:
            fönster(g,0.,top+.32*r,.2,.24,rng,'Knutvit',1)
        if i == veranda:                      # the porch
            w, u0 = 1.02, 0.
            g.box(u0,-.3,.12,w,.6,.24,'Granit')
            platta(g,u0,-.016,bas+.3,.3,.52,'Knutvit')
            platta(g,u0,-.026,bas+.28,.22,.44,'Mahogny')
            for s in (-1,1):
                for v in (-.56,-.06):
                    g.tube((u0+s*.46,v,.24),(u0+s*.46,v,bas+.62),.026,'Knutvit',n=6)
                for o in (.38,.5):
                    g.beam((u0+s*.2,-.56,o),(u0+s*.46,-.56,o),.022,.03,'Knutvit')
                    g.tube((u0+s*.46,-.56,o),(u0+s*.46,-.06,o),.012,'Knutvit',n=4)
                for v in range(4):
                    g.box(u0+s*(.25+.055*v),-.56,.38,.018,.02,.26,'Knutvit')
                g.beam((u0+s*.46,-.56,bas+.5),(u0+s*.3,-.56,bas+.62),.025,.03,'Knutvit')
            g.box(u0,-.31,bas+.65,w+.1,.66,.05,'Knutvit')
            if frontespis:
                for v in range(9):            # a balcony with a rail on the porch
                    g.box(u0-.44+.11*v,-.58,bas+.8,.018,.02,.24,'Knutvit')
                g.box(u0,-.58,bas+.93,w,.04,.03,'Knutvit')
                for s in (-1,1):
                    g.box(u0+s*.5,-.3,bas+.93,.03,.56,.03,'Knutvit')
                    g.box(u0+s*.5,-.58,bas+.8,.04,.04,.3,'Knutvit')
            else:
                skiva(g,[(u0-.6,-.68,bas+.66),(u0+.6,-.68,bas+.66),(u0+.6,.0,bas+.86),(u0-.6,.0,bas+.86)],.04,tak)
            for k_ in range(2):
                g.box(u0,-.68-.13*k_,.14-.09*k_,.5,.16,.1,'Granit')
            if frontespis and i == 0:         # the gabled middle above it
                e = top+.42
                g.face([(-.46,-.02,top-.1),(.46,-.02,top-.1),(.46,-.02,e),(0.,-.02,e+.36),(-.46,-.02,e)],vägg)
                fönster(g,0.,top+.2,.26,.34,rng,'Knutvit',2,varm=True,d=-.02,spröjs=2)
                sadeltak(g,.92,e,.36,-.1,.62*l,tak,.07,.04)
                for s in (-1,1):
                    g.beam((s*.53,-.1,e-.05),(0.,-.1-.002*s,e+.4),.05,.05,'Knutvit')
                    g.box(s*.45,-.026,.5*(top+e)-.05,.06,.03,e-top+.1,'Knutvit')
    sadeltak(f.child(0.,0.,0.,90.),l,top,r,-.5*b-.1,.5*b+.1,tak,.1,.05)
    for s in (-1,1):
        for q in (-1,1):
            f.beam((s*(.5*b+.11),q*(.5*l+.1),top-.06),(s*(.5*b+.11),0.,top+r+.03),.05,.06,'Knutvit')
    for u in (-.24*b,.26*b):
        skorsten(f,u,.12*l,top+.62*r,.42,'Tegel rött',1.05)
    ta(x,d,.5*hypot(b,l)*.92)
    return f


def kvarter(e, s, b, l, n, vägg, tak, rng, *, kt=.5, form='valm', balkonger=(), butik=True, fin=1, pipor=2, band=False, turn=0., plats=None):
    """A block of flats or an office: plaster or brick, shops below, balconies one above the other."""
    x, d = plats or stad(e,s)
    v = 0. if plats else GATA
    z = min(kohd(x+i*.5*b,d+j*.5*l) for i in (-1,1) for j in (-1,1))
    f = Frame('Stadens hus',x,d,z,v+turn)
    top = .16+n*kt
    f.box(0.,0.,-.12,b+.05,l+.05,.5,'Granit')
    for i,(g,m,ser) in enumerate(sidor(f,b,l)):
        g.face([(-.5*m,0.,.1),(.5*m,0.,.1),(.5*m,0.,top),(-.5*m,0.,top)],vägg)
        if not ser or i == 2:
            continue
        k = max(2,round((m-.1)/.6))
        w = (m-.14)/k
        for j in range(n):
            y = .16+(j+.54)*kt
            for a in range(k):
                u = (a-.5*(k-1))*w
                if j == 0 and butik and i in (0,3):
                    platta(g,u,-.014,.38,w-.05,.44,'Järn')
                    platta(g,u,-.026,.37,w-.12,.36,rutor[rng.choice((2,3,4,5,5))])
                elif i in balkonger and a%3 == 1 and j:
                    g.box(u,-.15,y-.24,w,.3,.04,'Betong')
                    platta(g,u,-.014,y+.01,.62*w,.38,'Vit')
                    platta(g,u,-.026,y+.01,.54*w,.33,ruta(rng,True))
                    platta(g,u,-.302,y-.1,w,.23,balkonger[i])
                    for q in (-1,1):
                        g.face([(u+q*.5*w,-.3*(q < 0),y-.215),(u+q*.5*w,-.3*(q > 0),y-.215),(u+q*.5*w,-.3*(q > 0),y+.015),(u+q*.5*w,-.3*(q < 0),y+.015)],balkonger[i])
                elif band:
                    platta(g,u,-.014,y,w-.02,.3,'Vit')
                    platta(g,u,-.026,y,w-.07,.24,ruta(rng,True))
                else:
                    fönster(g,u,y,.27,.3,rng,'Vit',fin if i == 0 else min(fin,1))
        if butik and i in (0,3):
            a = rng.uniform(-.2,.2)*m
            g.face([(a-.22*m,-.28,.56),(a+.22*m,-.28,.56),(a+.22*m,-.02,.68),(a-.22*m,-.02,.68)],rng.choice(('Röd','Grön','Mörkblå','Lin','Orange')))
        g.box(0.,-.02,.64,m+.02,.05,.05,'Kalkvitt')
    if form == 'platt':
        f.box(0.,0.,top+.05,b+.1,l+.1,.12,'Kalkvitt')
        golv(f,0.,0.,top+.118,b-.06,l-.06,'Papp')
        f.box(rng.choice((-.2,.2))*b,.1*l,top+.32,.7,.6,.4,vägg)
        for a in range(3):
            f.box((a-1.)*.16*b,-.2*l,top+.2,.16,.16,.18,'Stål')
    else:
        höjd = rng.uniform(.24,.32)*l
        f.box(0.,0.,top+.02,b+.14,l+.14,.06,'Kalkvitt')
        if form == 'valm':
            valmtak(f,b,l,top+.05,höjd,tak,.1)
        else:
            sadeltak(f.child(0.,0.,0.,90.),l,top+.05,höjd,-.5*b-.06,.5*b+.06,tak,.1)
            for q in (0.,180.):
                f.child(0.,0.,0.,90.+q).face([(-.5*l,-.5*b,top),(.5*l,-.5*b,top),(0.,-.5*b,top+höjd)],vägg)
        for a in range(pipor):
            skorsten(f,(a-.5*(pipor-1))*.42*b+.06*b,.06*l,top+.6*höjd,.45*höjd+.22,rng.choice(('Tegel rött','Puts grå')),1.2)
    ta(x,d,.5*hypot(b,l)*.86)
    return f


def husen(rng):
    """Wooden houses by the river and five-storey houses in white, ochre and brick behind them."""
    for e,s,turn,b,l,vägg,tak,v in ((-11.35,5.15,2.,2.1,1.5,'Panel gul','Plåt röd',0),(-14.5,5.3,-3.,2.2,1.55,'Panel blå','Plåt svart',0),(-17.7,5.1,3.,2.1,1.5,'Panel vit','Plåt grön',0),(-21.,5.4,-2.,2.2,1.5,'Falu röd','Plåt svart',0),(-24.4,5.3,4.,2.2,1.5,'Panel gul','Plåt brun',0)):
        trähus(*stad(e,s),GATA+turn,b,l,vägg,tak,rng,veranda=v)
    for x,d,turn,b,l,vägg,tak in ((12.35,9.45,16.,2.1,1.5,'Panel gul','Plåt svart'),(14.9,11.6,30.,2.1,1.5,'Panel vit','Plåt röd'),(10.15,9.,8.,1.9,1.4,'Panel blå','Plåt brun')):
        trähus(x,d,turn,b,l,vägg,tak,rng,frontespis=x > 11.)
    fasader = ('Puts vit','Tegel rött','Puts ockra','Puts grädde','Tegel gult','Puts vit','Puts gul','Tegel mörkt','Puts rosa','Puts vit','Puts ockra','Puts grå')
    tak = ('Plåt svart','Plåt brun','Plåt grå','Plåt röd','Plåt svart','Plåt grön','Plåt brun')
    kant = ('Vit','Puts grädde','Ljusblå','Puts grå','Lackat trä')
    i = 0
    def nästa(e, s, b, l, n, **k):
        nonlocal i
        räcken = {0:kant[i%5]} if i%3 != 1 else {}
        if i%4 == 0:
            räcken[3] = kant[(i+2)%5]
        kvarter(e,s,b,l,n,k.pop('vägg',fasader[(5*i+2)%12]),k.pop('tak',tak[(3*i+2)%7]),rng,**{**dict(form=('valm','valm','platt','sadel')[(3*i+1)%4],balkonger=räcken),**k})
        i += 1
    # The first row behind Storgatan, then the second and third.
    for e0,e1,s,l,n,kt in ((-8.95,-5.3,10.2,1.9,4,.5),(-4.4,-1.6,10.3,1.9,5,.5),(-1.4,1.05,10.3,1.9,5,.48),(1.95,5.4,10.3,1.9,4,.5),(5.6,8.9,10.3,1.9,5,.48),(-13.7,-9.85,10.2,1.9,4,.5),(-19.,-14.65,10.2,1.9,4,.48),(-24.6,-19.3,10.2,1.9,4,.48),
                           (-8.95,-5.3,14.6,2.,5,.46),(-4.4,1.05,14.7,2.,5,.46),(1.95,8.9,14.6,2.,5,.46),(-13.7,-9.85,14.6,2.,5,.46),(-19.,-14.65,14.7,2.,5,.46),(-24.6,-19.3,14.6,2.,5,.46),(9.95,14.2,14.9,2.,4,.46),(10.05,12.35,10.5,1.7,3,.5)):
        k = 1 if e1-e0 < 4. else 2
        delar = [rng.uniform(.85,1.15) for _ in range(k)]
        a = e0
        for q in delar:
            w = (e1-e0)*q/sum(delar)
            nästa(a+.5*w,s,w-.12,l,n,kt=kt)
            a += w


# --- The quay --------------------------------------------------------------------------------


def kajen(rng):
    """The stone quay with its broad walk, benches and rows of birches, and boats' rings in the wall."""
    f = Frame('Kajmuren',*stad(KAJ_V,0.),0.,GATA)
    m = 10.6-KAJ_V
    f.face([(0.,0.,-1.4),(m,0.,-1.4),(m,0.,-.08),(0.,0.,-.08)],'Kajsten')
    n = round(m/.8)
    for k in range(n):
        f.box(m*(k+.5)/n,.12,-.025,m/n-.014,.32,.15,'Granit')
    for k in range(round(m/1.7)):
        f.box(m*(k+.5)/round(m/1.7),-.05,-.4,.1,.1,.7,'Tjärat')
    f.face([(0.,3.,-1.4),(0.,0.,-1.4),(0.,0.,-.08),(0.,3.,-.08)],'Kajsten')
    f = Frame('Kajen',*stad(0.,0.),0.,GATA)
    for e in (-15.6,-12.9,-10.2,-4.6,-2.2,.6,3.4,6.2):
        svarv(f,[(.0,.09),(.16,.065),(.19,.11),(.26,.11),(.27,.05)],'Järn',10,e,.17)
    for e in (-13.6,-10.8,-4.,-.6,1.9,5.2,7.6):
        bänk(f.child(e,1.02,.004,180.),.9)
    ving = [(e,max(.12,kohd(*stad(e,.45))+.07)) for e in map(float,np.linspace(KAJ_V,-15.4,9))]          # a wing wall holds the ramp to Tegsbron
    for (e0,z0),(e1,z1) in zip(ving,ving[1:]):
        f.face([(e0,.25,-.1),(e1,.25,-.1),(e1,.25,z1),(e0,.25,z0)],'Granit')
        f.face([(e0,.25,z0),(e1,.25,z1),(e1,.52,z1),(e0,.52,z0)],'Kajsten')
    f.face([(-15.4,.25,-.1),(-15.4,.52,-.1),(-15.4,.52,ving[-1][1]),(-15.4,.25,ving[-1][1])],'Granit')
    for e in (-14.8,-11.7,-8.75,-5.35,-2.9,-.1,2.6,5.6,7.9):
        lyktstolpe(*stad(e,.72),1.62,22.,0.,'Kajens lyktor')
    for e0 in (-9.6,4.2):                     # steps down to the water with a floating stage
        for k in range(4):
            f.box(e0,-.1-.16*k,-.13-.13*k,1.5,.18,.3,'Granit')
        f.box(e0,-1.15,ÄLV+.1,2.6,.8,.14,'Bryggträ')
        for u in (-1.2,1.2):
            f.tube((e0+u,-1.5,-1.4),(e0+u,-1.5,-.28),.045,'Tjärat',n=7)
    g = f.child(-2.2,.62,.0)                  # a stall with strawberries on the walk
    g.box(0.,0.,.18,.9,.42,.36,'Vit')
    for k in range(6):
        g.box(-.36+.145*k,-.05,.39,.12,.26,.06,'Jordgubb' if k%2 else 'Grön')
    for s in (-1,1):
        for q in (-1,1):
            g.tube((s*.48,q*.3,0.),(s*.48,q*.3,.95),.018,'Vit',n=5)
    for k in range(6):
        u0, u1 = -.6+.2*k, -.4+.2*k
        for s in (-1,1):
            p = [(u0,0.,1.18),(u1,0.,1.18),(u1,s*.42,.95),(u0,s*.42,.95)]
            g.face(p if s < 0 else p[::-1],'Röd' if k%2 else 'Vit')
            p = [(u0,s*.42,.95),(u1,s*.42,.95),(u1,s*.42,.84),(u0,s*.42,.84)]
            g.face(p if s < 0 else p[::-1],'Vit' if k%2 else 'Röd')
    # Birches: one row on the walk, one on the slope behind it. The church, the town hall and Väven stay in view.
    for e in (-15.1,-13.4,-11.7,-10.,-4.5,-3.1,.55):
        x, d = stad(e,1.5+.12*(-1)**round(3*e))
        björk(x,d,rng.uniform(2.1,2.7),rng,namn='Crown clusters • kajens björkar',klungor=22,blad=34)
    for e,s in ((-14.3,2.2),(-12.6,2.2),(-10.8,2.2),(-5.35,2.2),(-3.9,2.2),(-.5,1.95),(5.5,2.85),(8.35,2.8)):
        x, d = stad(e,s)
        björk(x,d,rng.uniform(2.,2.5),rng,namn='Crown clusters • kajens björkar',klungor=20,blad=32)
    platser = []
    for _ in range(400):
        e, s = rng.uniform(-17.,8.), rng.uniform(.3,.95)
        x, d = stad(e,s)
        if ledigt(x,d,.1) and all(hypot(x-a,d-b) > .42 for a,b,*_ in platser) and abs(e+2.2) > .6:
            platser.append((x,d,.004,rng.choice((1,1,2,2,3))))
        if len(platser) > 26:
            break
    folk('Folk på kajen',platser,rng,.43)
    g = f.child(0.,.42,.004)
    for e,turn,tröja in ((-12.2,0.,'Orange'),(-6.2,180.,'Turkos'),(1.2,0.,'Gul'),(6.9,180.,'Röd')):
        cykel(g.child(e,0.,0.,turn),.58,rng.choice(('Röd','Blå','Vit')),tröja,rng)


def gatorna(rng):
    """Traffic, lamps, street trees and people between the houses."""
    def på_gatan(e, sida):                    # a place in one of the two lanes and the way it points
        x, d = stad(e,gatan(e)+.19*sida)
        return x, d, GATA+degrees(atan2(gatan(e+.4)-gatan(e-.4),.8))+(180. if sida > 0 else 0.)
    for e,sida,lack in ((-15.1,-1,'Röd'),(-11.2,1,'Vit'),(-8.6,-1,'Blå'),(-3.4,1,'Gul'),(.4,-1,'Stål'),(6.6,1,'Grön')):
        x, d, turn = på_gatan(e,sida)
        bil(Frame('Bilar',x,d,kohd(x,d)+.012,turn),.98,lack,rng)
    for e,s,turn,lack in ((-6.4,8.1,0.,'Röd'),(-12.,8.5,180.,'Mörkblå'),(4.2,8.1,0.,'Vit'),(9.2,5.6,-90.,'Blå'),(9.58,7.2,90.,'Orange')):
        x, d = stad(e,s)
        bil(Frame('Bilar',x,d,kohd(x,d)+.012,GATA+turn),.98,lack,rng)
    x, d, turn = på_gatan(-19.4,1)
    buss(Frame('Bussar',x,d,kohd(x,d)+.012,turn),2.2,'Blå')
    for e in (-16.,-13.,-10.1,-4.4,-1.6,.5,5.,8.5):
        lyktstolpe(*stad(e,gatan(e)+.57),1.25,10.)
    for e,s in ((-9.0,4.2),(-5.35,4.1),(-9.0,7.4),(-5.2,7.6),(8.75,4.),(8.8,6.8),(2.2,7.7),(4.2,8.95),(-.6,8.95),(-7.4,8.95),(-11.6,8.95),(7.2,8.95)):
        x, d = stad(e,s)
        if ledigt(x,d,.15):
            lövträd(x,d,1.7,.55,rng,'Lind',8)
            ta(x,d,.3)
    for e,s,h in ((7.35,3.65,2.2),(8.3,4.7,2.5),(-9.9,4.6,2.5),(-12.9,4.4,2.6),(-13.,6.4,2.7),(-16.1,4.3,2.6),(-16.1,6.5,2.5),(-19.4,4.4,2.6),(-19.3,6.7,2.6),(-22.6,4.4,2.6),(-22.8,6.8,2.7),(-26.,4.2,2.6),(1.35,4.7,2.1)):
        x, d = stad(e,s)
        if ledigt(x,d,.2):
            björk(x,d,h,rng,klungor=20,blad=32)
            ta(x,d,.5)
    platser = []
    for e,s,n in ((-7.9,4.1,2),(-6.2,3.9,1),(-7.1,3.6,3),(-3.,3.75,2),(-1.,3.72,3),(.4,3.7,1),(.9,3.35,2),(3.6,2.72,2),(4.6,2.68,1),(-11.3,3.7,2),(-14.4,3.75,1),(-4.55,5.4,1),(-4.6,7.,2),(1.5,6.,1),(8.7,3.6,1),(-5.2,2.36,2),(-1.6,2.3,2)):
        platser.append((*stad(e,s),None,n))
    folk('Folk i staden',platser,rng,.42)


# --- The bridges -----------------------------------------------------------------------------


def bron(namn, a, b, rng, *, spann=4.4, halva=.95, höjd=lambda t: .5, trafik=(), bussar=(), cyklar=(), gående=(), lyktor=0, pelare='Betong'):
    """A low road bridge on slender piers: two lanes, a walk on the left side, rails, lamps and traffic."""
    m = hypot(b[0]-a[0],b[1]-a[1])
    f = Frame(namn,a[0],a[1],0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    n = max(1,round(m/spann))
    steg = m/n
    k = max(3,round(steg/.8))
    def balk(t):                              # the depth of the haunched girder
        return .16+.15*(2.*((t/steg)%1.)-1.)**4
    kant = halva-.1
    ts = [m*i/(n*k) for i in range(n*k+1)]
    for u,v in zip(ts,ts[1:]):
        p, q = höjd(u), höjd(v)
        for y0,y1,o,mat in ((-kant,kant-.6,0.,'Asfalt'),(kant-.6,kant,.05,'Kajgolv')):
            f.face([(u,y0,p+o),(v,y0,q+o),(v,y1,q+o),(u,y1,p+o)],mat)
        f.face([(u,kant-.6,p),(v,kant-.6,q),(v,kant-.6,q+.05),(u,kant-.6,p+.05)],'Kalkvitt')
        for s in (-1,1):
            y, o = (kant,.05) if s > 0 else (-kant,0.)
            sida = [(u,s*halva,p-.14),(v,s*halva,q-.14),(v,s*halva,q+.1),(u,s*halva,p+.1)]
            f.face(sida[::-1] if s > 0 else sida,'Kalkvitt')
            f.face([(u,y,p+.1),(v,y,q+.1),(v,s*halva,q+.1),(u,s*halva,p+.1)][::s],'Kalkvitt')
            f.face([(u,y,p+o),(v,y,q+o),(v,y,q+.1),(u,y,p+.1)][::s],'Kalkvitt')
            bal = [(u,s*.62*halva,p-balk(u)-.12),(v,s*.62*halva,q-balk(v)-.12),(v,s*.62*halva,q-.12),(u,s*.62*halva,p-.12)]
            f.face(bal[::-1] if s > 0 else bal,pelare)
            f.face([(u,s*.62*halva,p-.14),(v,s*.62*halva,q-.14),(v,s*halva,q-.14),(u,s*halva,p-.14)][::s],pelare)
            for o in (.22,.34):
                f.tube((u,s*(halva-.03),p+o),(v,s*(halva-.03),q+o),.013,'Stål',n=3)
            for w in (0.,.5):
                f.tube((u+w*(v-u),s*(halva-.03),p+w*(q-p)+.08),(u+w*(v-u),s*(halva-.03),p+w*(q-p)+.35),.012,'Stål',n=3)
        f.face([(u,-.62*halva,p-balk(u)-.12),(u,.62*halva,p-balk(u)-.12),(v,.62*halva,q-balk(v)-.12),(v,-.62*halva,q-balk(v)-.12)],pelare)
    for i in range(1,n):
        t = steg*i
        z = höjd(t)-.44
        f.prism([(t-.12,-1.5),(t+.12,-1.5),(t+.12,z+.04),(t-.12,z+.04)],-.6*halva,1.2*halva,pelare)
        for s in (-1,1):                      # ice breakers of granite
            f.shape([(t-.2,s*.56*halva,-1.4),(t+.2,s*.56*halva,-1.4),(t,s*(.62*halva+.36),-1.4),(t-.2,s*.56*halva,-.3),(t+.2,s*.56*halva,-.3),(t,s*(.62*halva+.1),-.3)],[(0,1,4,3),(1,2,5,4),(2,0,3,5),(3,4,5)] if s < 0 else [(3,4,1,0),(4,5,2,1),(5,3,0,2),(5,4,3)],'Granit')
        f.box(t,0.,-.76,.4,1.12*halva,.92,'Granit')
    for i in range(int(lyktor)):
        t = m*(i+.5)/lyktor
        s = 1 if i%2 else -1
        lyktstolpe(*lokal(f.p(t,s*(halva-.09),0.))[:2],1.25,13.,höjd(t)+.06,'Broarnas lyktor')
    for t,s,lack in trafik:
        bil(f.child(t,-kant+.32 if s > 0 else kant-.92,höjd(t)+.006,0. if s > 0 else 180.),.98,lack,rng)
    for t,s,lack in bussar:
        buss(f.child(t,-kant+.32 if s > 0 else kant-.92,höjd(t)+.006,0. if s > 0 else 180.),2.2,lack)
    for t,turn,tröja in cyklar:
        cykel(f.child(t,kant-.42,höjd(t)+.055,turn),.58,rng.choice(('Röd','Blå','Vit')),tröja,rng)
    for t in gående:
        vandrare(f.child(t,kant-.16,höjd(t)+.055,rng.choice((90.,-90.))),rng,.43)
    return f, m


def broarna(rng):
    """Kyrkbron to the right of the church and Tegsbron at the left edge of the picture."""
    b, a = BRO                                # from Teg to the town, so that the walk lies on the viewer's side
    m = hypot(b[0]-a[0],b[1]-a[1])
    def höjd(t):
        q = t/m
        return .36+(STAD+.02-.36)*q+.55*sin(pi*q)
    f, _ = bron('Kyrkbron',a,b,rng,höjd=höjd,lyktor=11,trafik=((3.4,1,'Röd'),(6.9,-1,'Vit'),(9.4,1,'Gul'),(13.8,1,'Blå'),(15.4,-1,'Turkos'),(21.6,1,'Stål'),(24.4,-1,'Röd'),(28.2,1,'Grön')),bussar=((18.6,-1,'Röd'),),
                cyklar=((3.2,0.,'Orange'),(8.2,180.,'Turkos'),(11.9,0.,'Rosa'),(12.6,0.,'Blå'),(19.8,180.,'Gul'),(26.,0.,'Röd')),gående=(1.4,4.8,5.2,7.4,10.4,14.4,14.8,17.,20.9,23.2,23.6,27.4,28.8,29.2))
    f.box(-.35,0.,-.48,1.1,1.94,1.6,'Granit')                     # the abutments
    f.box(m+.5,0.,-.36,1.5,1.94,1.66,'Granit')
    a, b = (-17.7,-.55), (-26.6,-19.8)
    bron('Tegsbron',a,b,rng,spann=4.8,höjd=lambda t: .44+.3*sin(pi*min(1.,t/21.)),lyktor=8,trafik=((2.4,1,'Vit'),(6.1,-1,'Röd'),(9.2,1,'Blå'),(13.,-1,'Gul')),cyklar=((4.4,0.,'Gul'),(8.,180.,'Röd')),gående=(1.6,5.6,6.,10.4,11.6))


# --- The campus and the edge of the town -----------------------------------------------------


def campus(rng):
    """The arts campus by the river: the art museum, a tall cube of pale larch with square windows scattered over it, and lower schools beside it."""
    x, d = 18.7, 12.9
    f = Frame('Bildmuseet',x,d,kohd(x,d)-.03,24.)
    b, h = 2.7, 4.3
    f.box(0.,0.,.06,b-.1,b-.1,.5,'Betong')
    f.box(0.,0.,.28+.5*h,b,b,h,'Lärk')
    f.box(0.,0.,.28+h+.02,b+.03,b+.03,.05,'Plåt grå')
    golv(f,0.,0.,.28+h+.05,b-.1,b-.1,'Papp')
    f.box(.3,.3,.28+h+.2,.8,.7,.34,'Lärk grå')
    lägen = {0:((.62,.66,.78),(-.2,1.5,.5),(.92,1.62,.44),(-.86,2.2,.74),(.42,2.5,.7),(-.1,3.16,.42),(.96,3.42,.5),(-.72,3.66,.62),(.3,3.82,.44)),
             3:((-.7,.7,.7),(.5,.9,.5),(-.1,1.7,.74),(.88,1.9,.46),(-.88,2.4,.46),(.2,2.72,.6),(.86,3.2,.6),(-.6,3.4,.7),(.2,3.8,.4)),
             1:((-.7,.8,.6),(.5,1.3,.7),(-.4,2.2,.5),(.6,2.8,.6),(-.6,3.4,.6))}
    for i,(g,_,ser) in enumerate(sidor(f,b,b)):
        for u,z,k in lägen.get(i,()) if ser else ():
            g.box(u,-.012,.28+z,k+.07,.045,k+.07,'Plåt grå')
            platta(g,u,-.042,.28+z,k,k,rng.choice(('Vävglas','Vävglas','Vävglas ljust')))
            platta(g,u+.11*k,-.048,.28+z,.02,k,'Plåt grå')
    g = f.child(0.,-.5*b,0.)                  # the entrance towards the river
    platta(g,-.55,-.03,.56,1.1,.62,'Vävglas ljust')
    for u in (-1.1,-.83,-.55,-.28,0.):
        g.box(u,-.04,.56,.035,.04,.66,'Plåt grå')
    g.box(-.55,-.16,.9,1.3,.36,.05,'Plåt grå')
    ta(x,d,1.9)
    for x,d,turn,b,l,n,vägg in ((15.9,14.9,24.,2.5,1.7,3,'Lärk grå'),(21.7,15.6,34.,2.6,1.9,3,'Lärk'),(19.4,17.2,24.,3.,1.6,4,'Lärk grå'),(24.6,20.1,40.,3.,1.9,3,'Lärk')):
        f = Frame('Konsthögskolan',x,d,kohd(x,d)-.03,turn)
        top = .22+.56*n
        f.box(0.,0.,.5*top,b,l,top,vägg)
        f.box(0.,0.,top+.02,b+.03,l+.03,.05,'Plåt grå')
        golv(f,0.,0.,top+.05,b-.1,l-.1,'Papp')
        f.box(.2*b,.1,top+.18,.7,.6,.3,'Plåt grå')
        for i,(g,m,ser) in enumerate(sidor(f,b,l)):
            if not ser or i == 2:
                continue
            k = max(3,round(m/.5))
            for j in range(n):
                for a in range(k):
                    platta(g,(a-.5*(k-1))*(m-.1)/k,-.012,.2+.56*(j+.5),.31,.35,'Plåt grå')
                    platta(g,(a-.5*(k-1))*(m-.1)/k,-.022,.2+.56*(j+.5),.27,.31,rng.choice(('Ruta 0','Ruta 1','Ruta 2','Vävglas','Vävglas ljust')))
        ta(x,d,.5*hypot(b,l))
    # A wooden deck by the water with steps, benches and students.
    f = Frame('Campusbryggan',17.6,9.55,.14,42.)
    f.box(0.,0.,-.04,3.8,.9,.1,'Bryggträ')
    for k in range(3):
        f.box(0.,-.55-.24*k,-.18-.16*k,3.8,.26,.1,'Bryggträ')
    for u in (-1.4,-.3,.9):
        bänk(f.child(u,.3,.01),.8)
    for u,v in ((-1.,-.1),(-.6,.05),(.3,-.55),(1.3,-.1),(1.5,.1),(-1.6,-.5)):
        vandrare(f.child(u,v,.01 if v > -.4 else -.13,rng.uniform(0.,360.)),rng,.43)
    for x,d in ((13.2,6.1),(15.6,7.7),(18.9,10.6),(20.6,12.7),(22.6,15.6)):
        lyktstolpe(x,d,1.35,14.)
    f, g = Frame('Strandens stenar'), Frame('Bank scrub • stadens vass')
    for (a,b_),(p,q) in zip(norrstrand,norrstrand[1:]):
        m = hypot(p-a,q-b_)
        if not (10.9 < a < 27. or -27. < a < -18.2):
            continue
        for _ in range(max(1,round(3.4*m))):
            t, o, r = rng.random(), rng.uniform(-.3,.3), rng.uniform(.06,.17)
            u, v = a+(p-a)*t+o*(q-b_)/m, b_+(q-b_)*t-o*(p-a)/m
            f.lump(u,v,max(ÄLV-.02,kohd(u,v))+.1*r,r*rng.uniform(.8,1.2),r*rng.uniform(.7,1.),r*rng.uniform(.5,.75),rng.choice(('Kajsten','Granit','Granit röd')),rng,n=7,bands=4)
        if rng.random() < .35:
            vass(g,a+.3,b_-.35,.6,.25,24,.55,rng)
    for x,d,h in ((11.2,5.6,2.5),(12.6,6.4,2.7),(13.7,7.5,2.4),(15.,8.8,2.6),(16.3,9.6,2.5),(20.6,11.6,2.6),(21.9,13.2,2.5),(23.4,15.6,2.6),(17.1,16.4,2.7),(11.,8.,2.5),(13.3,10.8,2.6),(16.6,12.7,2.5),(24.6,17.6,2.6)):
        if ledigt(x,d,.2):
            björk(x,d,h,rng,klungor=20,blad=30)
            ta(x,d,.5)
    folk('Folk på campus',[(12.2,5.,None,2),(14.6,6.6,None,1),(17.,8.4,None,2),(19.8,11.6,None,3),(21.2,13.4,None,1),(16.9,11.3,None,2)],rng,.42)


# --- Midsummer on the near bank --------------------------------------------------------------


def girland(f, a, b, r, rng, steg=.06, blom=.16):
    """Leaves and a few flowers bound round a pole or a hoop from a to b."""
    p, q = Vector(a), Vector(b)
    längs = (q-p).normalized()
    sida = längs.cross(Vector((0,0,1)) if abs(längs.z) < .8 else Vector((1,0,0))).normalized()
    upp = längs.cross(sida)
    f.tube(a,b,.62*r,'Lövat 0',n=6)
    n = max(1,round((q-p).length/steg))
    for i in range(n):
        for k in range(6):
            v = 1.047*k+2.4*i+rng.uniform(-.4,.4)
            ut = sida*cos(v)+upp*sin(v)
            åt = (ut+längs*rng.uniform(-1.,1.)).normalized()
            tvär = åt.cross(längs+ut*.3).normalized()
            c, e = p+(q-p)*((i+rng.random())/n)+ut*.4*r, r*rng.uniform(.85,1.4)
            f.face([c,c+åt*.5*e-tvär*.36*e,c+åt*e,c+åt*.5*e+tvär*.36*e],'Lövat %d'%rng.choice((1,1,2,2,3,3)))
        if rng.random() < blom:
            c = p+(q-p)*((i+.5)/n)+(sida*rng.uniform(-1.,1.)-(upp if abs(längs.z) < .8 else Vector((0,1,0)))*rng.uniform(.2,1.))*r*.9
            f.lump(*c,.42*r,.42*r,.42*r,rng.choice(('Vit','Gul','Röd','Blå','Rosa','Vit')),n=6,bands=3)


def majstången(rng):
    """The maypole: a tall mast bound with leaves and flowers, a cross arm and two hoops that hang from it."""
    x, d = FEST
    f = Frame('Majstången',x,d,ängd(x,d),10.)
    h, z, m = 8.7, 6.75, 1.95
    f.tube((0.,0.,-.2),(0.,0.,.5),.1,'Stam',.09,8)
    svarv(f,[(-.05,.42),(.1,.38),(.16,.2)],'Granit',9)
    girland(f,(0.,0.,.25),(0.,0.,h),.17,rng)
    girland(f,(-m,0.,z),(m,0.,z),.14,rng)
    for s in (-1,1):
        girland(f,(s*.1,0.,z-.85),(s*.85,0.,z-.06),.075,rng,.08,.05)
        c, r = (s*1.45,z-.98), .6
        ring = [(c[0]+r*cos(2*pi*i/18),0.,c[1]+r*sin(2*pi*i/18)) for i in range(19)]
        for a,b in zip(ring,ring[1:]):
            girland(f,a,b,.115,rng,.06,.24)
        for u in (-.3,0.,.3):
            f.tube((c[0]+u,0.,z-.05),(c[0]+u*.8,0.,c[1]+sqrt(r*r-.64*u*u)),.014,'Rep',n=4)
        for k in range(9):                    # ribbons below the hoops
            a = -pi*(.18+.08*k)
            p = (c[0]+r*cos(a),(-1)**k*.03,c[1]+r*sin(a)-.05)
            l, v = rng.uniform(.45,.75), rng.uniform(-.06,.12)
            for q0,q1 in ((0.,.5),(.5,1.)):
                f.face([(p[0]-.03+v*q0+.05*sin(5*q0+k),p[1],p[2]-l*q0),(p[0]+.03+v*q0+.05*sin(5*q0+k),p[1],p[2]-l*q0),(p[0]+.03+v*q1+.05*sin(5*q1+k),p[1],p[2]-l*q1),(p[0]-.03+v*q1+.05*sin(5*q1+k),p[1],p[2]-l*q1)],('Flaggblå','Flagggul')[k%2])
        f.lump(s*m,0.,z,.16,.16,.16,'Lövat 2',rng,n=8,bands=4)
    ring = [(.34*cos(2*pi*i/12),.34*sin(2*pi*i/12),h-.55) for i in range(13)]
    for a,b in zip(ring,ring[1:]):
        girland(f,a,b,.09,rng,.07,.3)
    f.lump(0.,0.,h+.08,.12,.12,.12,'Gul',n=8,bands=4)


def dansen(rng):
    """Two rings of dancers hand in hand round the pole, the grown-ups in folk dress outside, the children inside."""
    x, d = FEST
    f = Frame('Dansen')
    for r,n,h,o in ((2.95,18,1.08,.1),(1.5,10,.74,.35)):
        for i in range(n):
            a = 2*pi*i/n+o
            p, q = x+r*cos(a), d+r*sin(a)
            dansare(f.child(p,q,ängd(p,q),degrees(a)-90.),rng,h*rng.uniform(.95,1.04),i%2 == 0,r*sin(pi/n),rng.choice((.05,.08,.1))*h)
    for a in (.62,2.36,3.62,5.62):            # torches for the short night
        p, q = x+4.7*cos(a), d+4.7*sin(a)
        g = f.child(p,q,ängd(p,q))
        g.tube((0.,0.,-.05),(0.,0.,1.15),.028,'Järn',.022,6)
        svarv(g,[(1.1,.05),(1.22,.12),(1.26,.12)],'Järn',9)
        for z,r in ((1.3,.09),(1.4,.07),(1.52,.035)):
            g.lump(0.,0.,z,r,r,.09,'Eld',n=7,bands=4)
        g.light('Marschall',(0.,-.1,1.75),26.,.12,'ffa04c')
        ta(p,q,.3)
    # The crowd round the lawn, some on blankets.
    f = Frame('Publiken')
    for a,r,h,kjol,hatt in ((2.55,4.2,1.05,True,'krans'),(2.68,4.35,1.08,False,None),(2.82,4.15,.68,True,'krans'),(3.3,4.3,1.08,False,'Lin'),(3.42,4.2,1.04,True,'krans'),(3.95,4.45,1.06,False,None),(4.06,4.4,.62,False,None),(4.18,4.5,1.04,True,'krans'),
                            (5.3,4.5,1.05,True,'krans'),(5.42,4.55,1.08,False,'Lin'),(5.0,6.3,1.07,False,None),(5.08,6.35,1.03,True,'krans'),(5.16,6.2,.7,True,'krans'),(2.2,4.4,1.06,False,None),(4.75,4.75,1.05,True,'Lin'),(4.88,4.7,.66,False,None)):
        p, q = x+r*cos(a), d+r*sin(a)
        gäst(f.child(p,q,ängd(p,q),degrees(a)-90.+rng.uniform(-20.,20.)),rng,h,kjol=kjol,hatt=hatt)
        ta(p,q,.3)
    for p,q,turn,ton,antal in ((-8.6,-46.4,20.,'Röd',3),(-6.,-48.2,-15.,'Blå',4),(-2.4,-48.6,8.,'Gul',3),(-10.4,-42.6,30.,'Turkos',3)):
        filt(f.child(p,q,ängd(p,q)+.02,turn),rng,ton,antal)
        ta(p,q,.95)


def filt(f, rng, ton, antal):
    """A checked blanket on the grass with a basket, glasses and people sitting on it."""
    for i in range(6):
        for j in range(5):
            f.box(-.625+.25*i,-.5+.25*j,.0,.25,.25,.03,ton if (i+j)%2 else 'Vit')
    f.box(.3,.2,.11,.3,.22,.18,'Rep')
    f.tube((.3,.2,.18),(.3,.2,.34),.012,'Rep',n=4)
    for u,v in ((-.05,.05),(.05,-.2),(-.25,.15)):
        svarv(f,[(.015,.04),(.1,.045)],rng.choice(('Vit','Röd','Gul')),7,u,v)
    svarv(f,[(.015,.13),(.03,.14)],'Vit',10,-.1,-.05)
    f.lump(-.1,-.05,.055,.08,.08,.04,'Jordgubb',rng,n=7)
    for i in range(antal):
        a = 2.1*i+.6
        gäst(f.child(.62*cos(a),.5*sin(a),.0,degrees(a)-90.),rng,.98,sitter=.05,kjol=False,hatt=rng.choice(('krans',None,'Lin')))


def spelmän(rng):
    """The platform of the musicians: a fiddler, an accordion and a girl with a drum, between young birches."""
    x, d = 2.35, -41.6
    f = Frame('Spelmännen',x,d,ängd(x,d),-34.)
    for k in range(9):
        f.box(-1.2+.3*k,0.,.24,.28,1.6,.05,'Bryggträ')
    f.box(0.,0.,.1,2.6,1.5,.24,'Grått trä')
    f.box(0.,-.98,.08,1.,.3,.14,'Bryggträ')
    z = .27
    g = f.child(-.62,-.15,z,8.)               # the fiddler
    gäst(g,rng,1.1,'Vit','Skinnbyxor',händer=(-.14,-.3,.86),hatt='Svart',hud='Hud')
    g.box(0.,-.01,.72,.27,.2,.32,'Röd')
    g.lump(-.2,-.2,.875,.13,.075,.03,'Mahogny',n=9)
    g.lump(-.08,-.24,.88,.09,.06,.028,'Mahogny',n=9)
    g.tube((-.28,-.17,.885),(-.44,-.28,.87),.014,'Svart',n=5)
    g.tube((-.02,-.42,1.03),(-.3,-.14,.84),.007,'Stål',n=4)
    g = f.child(.3,-.05,z,-6.)                # the accordion
    gäst(g,rng,1.08,'Blå','Svart',händer=(0.,-.26,.66),hatt='Svart',hud='Hud')
    for k in range(7):
        g.box(-.15+.05*k,-.2,.67,.028,.17,.27+.02*(k%2),'Vinröd' if k%2 else 'Svart')
    for s in (-1,1):
        g.box(s*.2,-.2,.67,.07,.19,.3,'Vinröd')
    g = f.child(1.02,.2,z,-20.)
    gäst(g,rng,1.02,'Gul',None,händer=(0.,-.24,.62),hatt='krans',kjol=True,hud='Hud')
    svarv(g,[(.46,.15),(.62,.15)],'Röd',12,0.,-.27)
    svarv(g,[(.44,.16),(.47,.16)],'Vit',12,0.,-.27)
    for u,v in ((-1.3,.75),(1.35,.75),(-1.4,-.7),(1.45,-.7)):     # sapling birches tied to the corners
        g = f.child(u,v,0.)
        g.tube((0.,0.,0.),(.03,0.,2.1),.03,'Näver',.012,6)
        for k in range(12):
            t, a = .45+.045*k, 2.4*k
            c = (.24*(1.3-t)*cos(a),.24*(1.3-t)*sin(a),2.2*t+.1)
            for _ in range(11):
                b, e = rng.uniform(0.,6.28), rng.uniform(.09,.15)
                p = c[0]+.16*cos(b), c[1]+.16*sin(b), c[2]+rng.uniform(-.15,.15)
                g.face([p,(p[0]+.5*e*cos(b)-.3*e*sin(b),p[1]+.5*e*sin(b)+.3*e*cos(b),p[2]+.02),(p[0]+e*cos(b),p[1]+e*sin(b),p[2]-.05),(p[0]+.5*e*cos(b)+.3*e*sin(b),p[1]+.5*e*sin(b)-.3*e*cos(b),p[2]-.01)],'Lövat %d'%rng.choice((1,2,2,3,3)))
    ta(x,d,1.7)


def långbord(f, l, rng):
    """A long table under a white cloth with benches, food, flowers and guests."""
    f.box(0.,0.,.56,l,.78,.04,'Vit')
    for s in (-1,1):                          # the cloth falls in soft folds
        n = round(l/.16)
        for k in range(n):
            u0, u1 = -.5*l+l*k/n, -.5*l+l*(k+1)/n
            a, b = .02*(k%2), .02*((k+1)%2)
            p = [(u0,s*(.39+a),.36),(u1,s*(.39+b),.36),(u1,s*.39,.575),(u0,s*.39,.575)]
            f.face(p if s < 0 else p[::-1],'Vit' if k%2 else 'Kalkvitt')
        p = [(s*(.5*l+.01),-.39,.36),(s*(.5*l+.01),.39,.36),(s*(.5*l+.01),.39,.575),(s*(.5*l+.01),-.39,.575)]
        f.face(p if s > 0 else p[::-1],'Vit')
        for u in (-.42,0.,.42):
            f.beam((u*l,s*.3,0.),(u*l,s*.24,.54),.05,.05,'Bryggträ')
        f.box(0.,s*.72,.3,l-.1,.24,.045,'Bryggträ')
        for u in (-.4,.0,.4):
            f.box(u*l,s*.72,.14,.05,.2,.28,'Bryggträ')
    for u in np.linspace(-.42*l,.42*l,4).tolist():                   # midsummer flowers in jugs, cakes and bowls
        svarv(f,[(.58,.05),(.64,.07),(.72,.04),(.74,.05)],'Ljusblå',9,u,.02)
        for k in range(10):
            a = 2.4*k
            f.lump(u+.09*cos(a)*(k%3)/2.,.02+.09*sin(a)*(k%3)/2.,.82+.02*(k%4),.035,.035,.03,('Vit','Lövat 3','Gul','Blå','Lövat 2','Rosa')[k%6],n=5,bands=3)
    for u,mat in ((-.28,'Jordgubb'),(.28,'Vit'),(.0,'Lin')):
        svarv(f,[(.58,.14),(.6,.15),(.68,.14),(.7,.13)],'Vit' if mat != 'Vit' else 'Lin',12,u*l,.1)
        f.lump(u*l,.1,.72,.11,.11,.05,mat,rng,n=8)
    n = round(l/.5)
    for s in (-1,1):
        for k in range(n):
            u = -.5*l+l*(k+.5)/n
            svarv(f,[(.58,.085),(.59,.09)],'Ljusblå' if k%3 else 'Vit',9,u,s*.25)
            svarv(f,[(.58,.022),(.67,.028)],'Lyktglas' if False else 'Stål',6,u+.12,s*.14)
            if rng.random() < .8:
                gäst(f.child(u,s*.72,0.,180. if s < 0 else 0.),rng,1.03,sitter=.33,händer=(0.,-.3,.62),hatt=rng.choice(('krans','krans',None,None,'Lin')))


def vimplar(f, a, b, rng, n=17, häng=.34):
    """A string of small blue and yellow flags from a to b."""
    p = [tuple(a[k]+(b[k]-a[k])*i/n-(häng*sin(pi*i/n) if k == 2 else 0.) for k in range(3)) for i in range(n+1)]
    f.line(p,.008,'Rep',n=3)
    for i,(q,r) in enumerate(zip(p,p[1:])):
        u = tuple(q[k]+.12*(r[k]-q[k]) for k in range(3)), tuple(q[k]+.88*(r[k]-q[k]) for k in range(3))
        v = rng.uniform(-.05,.05)
        f.face([u[0],(.5*(u[0][0]+u[1][0])+v,.5*(u[0][1]+u[1][1])+v,.5*(u[0][2]+u[1][2])-.26),u[1]],('Flaggblå','Flagggul')[i%2])


def långborden(rng):
    """Two long tables on the lawn, strings of flags between leafy poles, and a game of kubb."""
    f = Frame('Långborden')
    for x,d,turn,l in ((5.5,-45.4,7.,4.6),(6.1,-49.2,5.,4.6)):
        långbord(f.child(x,d,ängd(x,d),turn),l,rng)
        for u in (-1.6,0.,1.6):
            ta(x+u,d,1.25)
    stolpar = [(3.3,-43.5),(6.2,-43.1),(9.2,-42.9),(9.6,-47.),(9.9,-51.2),(6.4,-51.9),(2.8,-51.9),(2.7,-47.8)]
    f = Frame('Vimplarna')
    topp = []
    for x,d in stolpar:
        z = ängd(x,d)
        g = f.child(x,d,z)
        g.tube((0.,0.,-.1),(0.,0.,2.5),.045,'Näver',.035,7)
        girland(g,(0.,0.,.9),(0.,0.,2.45),.085,rng,.08,.1)
        g.lump(0.,0.,2.56,.07,.07,.07,'Gul',n=7,bands=4)
        topp.append((x,d,z+2.42))
        ta(x,d,.2)
    for a,b in zip(topp,topp[1:]+topp[:1]):
        vimplar(f,a,b,rng,round(hypot(a[0]-b[0],a[1]-b[1])/.24))
    vimplar(f,topp[1],topp[5],rng,34,.5)
    vimplar(f,topp[3],topp[7],rng,28,.5)
    for a,b in ((topp[0],topp[7]),(topp[2],topp[3])):                # paper lanterns on the ends
        for t in (.3,.7):
            f.lump(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]-.34*sin(pi*t)-.12,.09,.09,.11,'Glödlampa',n=8,bands=4)
    f.light('Borden',(5.6,-46.8,3.1),60.,.35,'ffc98a',(5.6,-46.8,.8))
    f = Frame('Kubb',9.6,-38.2,ängd(9.6,-38.2),-20.)
    for u in (-.8,-.4,0.,.4,.8):
        for s in (-1,1):
            f.box(u,s*1.3,.12,.09,.09,.24,'Bryggträ')
    f.box(0.,0.,.18,.13,.13,.36,'Gul')
    f.lump(0.,0.,.4,.07,.07,.07,'Röd',n=7)
    for u,v,k,h in ((-.6,-2.,180.,1.05),(.5,-2.1,170.,1.08),(.2,2.,0.,1.04),(-.9,1.9,10.,.72)):
        gäst(f.child(u,v,0.,k),rng,h,hatt=rng.choice(('krans',None)),kjol=rng.random() < .4)
    ta(9.6,-38.2,2.)


def boden(f, b, l, e, r, rng, fram=0, tak='Tegelpannor'):
    """A red storage shed with white corners, a boarded double door and a tiled roof."""
    for s in (-1,1):
        for q in (-1,1):
            f.box(s*(.5*b-.15),q*(.5*l-.15),.0,.3,.3,.3,'Granit')
    f.box(0.,0.,.16,b+.03,l+.03,.1,'Grått trä')
    for i,(g,m,ser) in enumerate(sidor(f,b,l)):
        g.face([(-.5*m,0.,.18),(.5*m,0.,.18),(.5*m,0.,e),*([(0.,0.,e+r)] if i%2 == 0 else []),(-.5*m,0.,e)],'Falu röd')
        if not ser:
            continue
        for s in (-1,1):
            g.box(s*(.5*m-.045),-.016,.5*(e+.2),.12,.05,e-.2,'Knutvit')
        if i == fram:
            g.box(-.14*m,-.02,.72,.98,.05,1.12,'Knutvit')
            for s in (-1,1):
                platta(g,-.14*m+s*.22,-.052,.7,.42,1.02,'Panel tjärad')
                for q in (-.3,.3):
                    g.beam((-.14*m+s*.03,-.062,.7+q),(-.14*m+s*.38,-.062,.7+q),.03,.012,'Järn')
            fönster(g,.27*m,.82,.34,.4,rng,'Knutvit',2,glas='Ruta 5',spröjs=2)
            g.box(-.14*m,-.3,.09,1.1,.5,.14,'Granit')
        elif i%2 == 0:
            fönster(g,0.,.82,.4,.42,rng,'Knutvit',2,glas='Ruta 4',spröjs=2)
        else:
            fönster(g,-.1*m,.82,.4,.42,rng,'Knutvit',2,glas='Ruta 4',spröjs=2)
        if i%2 == 0:
            fönster(g,0.,e+.26*r,.26,.26,rng,'Knutvit',1,glas='Ruta 1')
    sadeltak(f,b,e,r,-.5*l-.2,.5*l+.2,tak,.18,.06)
    for q in (-1,1):
        for s in (-1,1):
            f.beam((s*(.5*b+.19),q*(.5*l+.21),e-.17),(0.,q*(.5*l+.21)+.002*s,e+r+.02),.12,.05,'Knutvit')
    f.tube((0.,-.5*l-.2,e+r+.07),(0.,.5*l+.2,e+r+.07),.05,tak,n=6)


def bodarna(rng):
    """Three red sheds at the water, with nets, oars and a barrow in front of them."""
    f = Frame('Bodarna')
    for i,(x,d,turn,b,l) in enumerate(((6.35,-34.3,22.,2.15,2.3),(9.,-33.05,27.,2.15,2.4),(11.7,-31.75,24.,2.15,2.3))):
        g = f.child(x,d,min(ängd(x+u,d+v) for u in (-1.,1.) for v in (-1.1,.6))+.02,turn)
        boden(g,b,l,1.36,.95,rng)
        ta(x,d,1.6)
        if i == 0:
            for k in range(3):                # oars against the wall
                g.tube((-.98+.1*k,-1.5,.0),(-1.0+.1*k,-1.2,1.5),.018,'Bryggträ',n=5)
                g.beam((-.98+.1*k,-1.52,.02),(-.985+.1*k,-1.44,.42),.09,.02,'Vit')
        elif i == 1:
            for k in range(8):                # a net hung up to dry
                g.tube((-1.25,-1.3-.12*k,.0+.02*(k%2)),(-1.25,-1.3-.12*k,.9-.1*sin(pi*k/7.)),.008,'Rep',n=3)
            g.tube((-1.25,-1.25,.95),(-1.25,-2.2,.95),.02,'Bryggträ',n=5)
            for v in (-1.25,-2.2):
                g.tube((-1.25,v,0.),(-1.25,v,1.),.03,'Bryggträ',n=5)
            for k in range(4):
                g.lump(-1.25,-1.35-.2*k,.86,.05,.05,.05,('Röd','Orange')[k%2],n=6)
        else:
            svarv(g,[(0.,.2),(.12,.25),(.36,.25),(.46,.2)],'Bryggträ',11,.95,-1.6)
            g.box(-1.35,-1.5,.18,.5,.4,.36,'Bryggträ')
    g = f.child(7.95,-35.7,ängd(7.95,-35.7),30.)      # an upturned boat on trestles
    skrov(g.child(0.,0.,.62,0.),2.3,.78,-.34,'Blå','Blå','Vit','Lackat trä',perä=.1,n=9,däck=None)
    for u in (-.6,.6):
        g.box(u,0.,.14,.09,.7,.3,'Grått trä')


# --- Boats -----------------------------------------------------------------------------------


def halvbredd(t, b, akter=.7):
    """Half the beam at t, from 0 at the stern to 1 at the stem."""
    if t < .42:
        return b/2*(akter+(1-akter)*sin(min(1.,t/.42)*pi/2))
    return b/2*max(.015,cos(((t-.42)/.58)**1.7*pi/2))


def skrov(f, l, b, h, botten, sida, rand, reling, *, perä=.7, lyft=.3, stäv=.06, n=11, tunn=False, däck='Däck'):
    """Lofted hull afloat at z = 0 with the bow at +x. The deck lies at .8 h."""
    nivå = ((.945,.09),(1.01,.74),(1.02,.8)) if tunn else ((.94,.09),(1.,.5),(1.02,.8))
    last = None
    for i in range(n+1):
        t = i/n
        w = halvbredd(t,b,perä)
        top = h*(1+lyft*((t-.42)/.58)**2*(1. if t > .42 else .45))
        spets_ = stäv*l*max(0.,(t-.7)/.3)**2
        half = [(0.,-.38*h),(.62*w,-.3*h),(.92*w,-.02*h),*((k*w,z*top) for k,z in nivå),(1.02*w,top),(.93*w,top),(.92*w,.8*top)]
        row = [[((t-.5)*l+spets_*max(0.,z/top),s*y,z) for y,z in half] for s in (-1,1)]
        if last:
            for k,(p,q) in enumerate(zip(last,row)):
                for j,m in enumerate((botten,botten,botten,sida,rand,sida,reling,reling)):
                    face = [p[j],q[j],q[j+1],p[j+1]]
                    f.face(face if (k == 0) == (h > 0) else face[::-1],m)
            if däck:
                f.face([last[0][8],row[0][8],row[1][8],last[1][8]],däck)
        else:
            f.face([*row[0][:7],*row[1][:7][::-1]],sida)
        last = row


def rutrad(f, x0, x1, n, b, z, w, h, glas, karm=None):
    """The same row of panes along both sides of a cabin of width b."""
    for s in (1,-1):
        a = f.child(turn=0. if s > 0 else 180.)
        for k in range(n):
            u = s*(x0+(x1-x0)*k/max(1,n-1))
            if karm:
                platta(a,u,-b/2-.005,z,w+.036,h+.036,karm)
            platta(a,u,-b/2-(.013 if karm else .006),z,w,h,glas if isinstance(glas,str) else glas[k%len(glas)])


def räcke(f, points, h, r, mat='Vit', tätt=.34):
    """A railing along points on a deck."""
    for o in (h,.55*h):
        f.line([(x,y,z+o) for x,y,z in points],r,mat,n=3)
    for (a,b,c),(p,q,s) in zip(points,points[1:]):
        n = max(1,round(hypot(p-a,q-b)/tätt))
        for k in range(n):
            t = k/n
            f.tube((a+(p-a)*t,b+(q-b)*t,c+(s-c)*t),(a+(p-a)*t,b+(q-b)*t,c+(s-c)*t+h),r,mat,n=3)


def ångaren(f, l, rng):
    """The old white steamer: a slender hull, two rows of windows, a striped awning aft and a tall buff funnel. Her bow points at +x."""
    b, h = .205*l, .115*l
    skrov(f,l,b,h,'Grön','Vit','Mossgrön','Lackat trä',perä=.5,lyft=.5,stäv=.05,n=22,tunn=True)
    for x in np.linspace(-.38*l,.34*l,13).tolist():                  # portholes
        for s in (-1,1):
            y = 1.012*halvbredd(x/l+.5,b,.5)+.004
            q = [(x+.011*l*cos(2*pi*k/9),s*y,.05*l+.011*l*sin(2*pi*k/9)) for k in range(9)]
            f.face(q if s < 0 else q[::-1],'Ruta 4')
    d = .8*h
    f.box(-.04*l,0.,d+.038*l,.62*l,.76*b,.076*l,'Vit')                # the saloon
    rutrad(f,-.32*l,.24*l,13,.76*b,d+.044*l,.031*l,.036*l,('Ruta 5','Ruta 3','Ruta 5','Ruta 4'),'Lackat trä')
    g = f.child(.27*l,0.,0.,90.)
    for x in (-.2,.2):
        platta(g,x*b,-.006,d+.044*l,.24*b,.036*l,'Ruta 5')
    f.box(-.045*l,0.,d+.083*l,.72*l,.99*b,.014*l,'Kalkvitt')          # the upper deck
    golv(f,-.045*l,0.,d+.0905*l,.7*l,.93*b,'Däck')
    z = d+.0905*l
    f.box(-.005*l,0.,z+.03*l,.2*l,.46*b,.06*l,'Vit')                  # the smoking saloon with the funnel on top
    rutrad(f,-.075*l,.065*l,4,.46*b,z+.036*l,.026*l,.028*l,'Ruta 5','Lackat trä')
    f.box(-.005*l,0.,z+.064*l,.23*l,.6*b,.01*l,'Kalkvitt')
    f.box(.19*l,0.,z+.038*l,.1*l,.52*b,.076*l,'Lackat trä')           # wheelhouse
    rutrad(f,.157*l,.223*l,3,.52*b,z+.05*l,.022*l,.03*l,'Ruta 5','Vit')
    g = f.child(.24*l,0.,0.,90.)
    for x in (-.155,0.,.155):
        platta(g,x*b,-.005,z+.05*l,.13*b,.03*l,'Ruta 5')
    f.box(.19*l,0.,z+.081*l,.13*l,.62*b,.01*l,'Kalkvitt')
    svarv(f,[(z+.066*l,.029*l),(z+.08*l,.026*l),(z+.235*l,.0225*l)],'Puts gul',14,-.02*l)
    svarv(f,[(z+.235*l,.0235*l),(z+.25*l,.0235*l)],'Vit',14,-.02*l)
    svarv(f,[(z+.25*l,.0225*l),(z+.29*l,.022*l),(z+.294*l,.026*l),(z+.301*l,.026*l)],'Svart',14,-.02*l)
    f.tube((.012*l,0.,z+.066*l),(.012*l,0.,z+.2*l),.0045*l,'Mässing',n=6)
    for s in (-1,1):
        f.tube((-.02*l,s*.024*l,z+.22*l),(-.13*l,s*.4*b,z),.0016*l,'Järn',n=3)
        f.tube((-.02*l,s*.024*l,z+.22*l),(.08*l,s*.4*b,z),.0016*l,'Järn',n=3)
    for x in (-.375,-.285,-.195,-.12):                                # the awning over the after deck
        for s in (-1,1):
            f.tube((x*l,s*.44*b,z),(x*l,s*.44*b,z+.085*l),.0035*l,'Vit',n=4)
    for k in range(9):
        x0, x1 = (-.395+.032*k)*l, (-.363+.032*k)*l
        for s in (-1,1):
            q = [(x0,0.,z+.102*l),(x1,0.,z+.102*l),(x1,s*.49*b,z+.084*l),(x0,s*.49*b,z+.084*l)]
            f.face(q if s < 0 else q[::-1],'Ljusblå' if k%2 else 'Vit')
            q = [(x0,s*.49*b,z+.084*l),(x1,s*.49*b,z+.084*l),(x1,s*.49*b,z+.07*l),(x0,s*.49*b,z+.07*l)]
            f.face(q if s < 0 else q[::-1],'Vit' if k%2 else 'Ljusblå')
    for s in (-1,1):
        räcke(f,[(-.4*l,s*.46*b,z),(.305*l,s*.46*b,z)],.034*l,.0022*l)
    for x in (-.4,.305):
        räcke(f,[(x*l,-.45*b,z),(x*l,.45*b,z)],.034*l,.002*l)
    for x,y in ((.12,-.47),(-.1,-.47),(.12,.47)):                     # lifebuoys and boats on their chocks
        g = f.child(x*l,y*b,z+.02*l)
        g.line([(.014*l*cos(2*pi*k/10),0.,.014*l*sin(2*pi*k/10)) for k in range(11)],.005*l,'Röd',n=5)
    for s in (-1,1):
        skrov(f.child(.02*l,s*.36*b,z+.02*l),.12*l,.042*l,.024*l,'Vit','Vit','Lackat trä','Lackat trä',n=8)
    for x,k in ((.335,.44),(-.43,.33)):                               # two masts and the stays between them
        f.tube((x*l,0.,d),(x*l-.012*l,0.,k*l),.007*l,'Lackat trä',.004*l,7)
    f.tube((.324*l,0.,.43*l),(.5*l,0.,1.5*h),.0018*l,'Rep',n=3)
    f.tube((.324*l,0.,.43*l),(-.02*l,0.,z+.285*l),.0018*l,'Rep',n=3)
    f.tube((-.02*l,0.,z+.285*l),(-.44*l,0.,.32*l),.0018*l,'Rep',n=3)
    f.lump(.323*l,0.,.444*l,.007*l,.007*l,.008*l,'Lyktglas',n=6,bands=3)
    f.lump(.21*l,-.33*b,z+.09*l,.006*l,.006*l,.007*l,'Grönt ljus',n=6,bands=3)
    for k in range(9):                                                # signal flags on the forestay
        t = (k+.5)/9
        u, v = .5*l+(.324-.5)*l*t, 1.5*h+(.43*l-1.5*h)*t
        f.face([(u-.009*l,0.,v),(u+.009*l,0.,v),(u,0.,v-.026*l)][::-1],('Röd','Gul','Flaggblå','Vit')[k%4])
    f.tube((-.49*l,0.,.95*h),(-.525*l,0.,.27*l),.004*l,'Vit',n=5)     # the flag at the stern
    flagga(Frame('Ångarens flagga',*lokal(f.p(-.525*l,0.,0.))),.272*l,.12*l,'Flaggor • ångaren',5.,False)
    for k in range(20):                                               # passengers
        x, y = rng.uniform(-.37,-.13) if k < 11 else rng.uniform(.09,.13) if k < 14 else rng.uniform(.33,.42), rng.choice((-.36,-.2,.1,.3))
        gäst(f.child(x*l,(y if x < .3 else .4*y)*b,z if x < .3 else 1.*h*.88,rng.uniform(-50.,50.)),rng,.056*l,hatt=rng.choice((None,'Lin','krans')))
    f.light('Ångaren',(-.2*l,-.05*b,z+.07*l),12.,.15,'ffc884')
    f.light('Ångaren',(.1*l,-1.1*b,.12*l),16.,.2,'ffc884',(0.,0.,.1*l))
    return f.p(-.02*l,0.,z+.301*l)


def älvbåt(f, l, rng, folk_=(), sida='Tjärat', åror=True):
    """A river boat of the north: long, narrow and pointed at both ends."""
    b, h = .21*l, .105*l
    skrov(f,l,b,h,'Tjärat',sida,'Lackat trä','Lackat trä',perä=.1,lyft=.9,stäv=.055,n=13,däck='Grått trä')
    for x in (-.3,-.05,.2):
        f.box(x*l,0.,.92*h,.055*l,.82*2*halvbredd(x+.5,b,.1),.014*l,'Bryggträ')
    for x,turn,topp,händer,k in folk_:
        gäst(f.child(x*l,0.,.42*h,turn),rng,k*l,topp,sitter=.09*l,händer=händer,hatt=rng.choice((None,'Lin')))
    if åror:
        for s in (-1,1):
            f.tube((-.05*l,s*.14*b,h+.06*l),(.02*l,s*1.85*b,.02*l),.007*l,'Bryggträ',n=5)
            f.beam((.012*l,s*1.7*b,.035*l),(.03*l,s*2.2*b,-.02*l),.028*l,.008*l,'Vit')


def kanot(f, l, ton, rng):
    """An open canoe with two paddlers."""
    b, h = .19*l, .085*l
    skrov(f,l,b,h,ton,ton,'Lackat trä','Lackat trä',perä=.12,lyft=.85,stäv=.03,n=13)
    for x,s in ((-.26,1),(.18,-1)):
        q = f.child(x*l,0.,.35*h,90.)
        gäst(q,rng,.25*l,rng.choice(('Orange','Gul','Röd','Turkos')),sitter=.07*l,händer=(s*.05*l,-.075*l,.145*l),hatt=rng.choice((None,'Lin','krans')))
        f.tube((x*l+.07*l,-s*.02*l,.225*l),(x*l+.12*l,s*.135*l,.01*l),.0055*l,'Bryggträ',n=5)
        f.beam((x*l+.117*l,s*.125*l,.024*l),(x*l+.136*l,s*.175*l,-.045*l),.032*l,.006*l,'Bryggträ')


def motorbåt(f, l, rng, rand='Mörkblå'):
    """A small open motor boat with a windscreen."""
    b, h = .34*l, .17*l
    skrov(f,l,b,h,'Mörkblå','Vit',rand,'Lackat trä',perä=.88,lyft=.34,stäv=.09,n=12)
    d = .8*h
    f.prism([(.05*l,d),(.34*l,d),(.2*l,d+.07*l),(.05*l,d+.08*l)],-.34*b,.68*b,'Lackat trä')
    f.prism([(.03*l,d+.08*l),(.1*l,d+.08*l),(.02*l,d+.17*l),(.0*l,d+.17*l)],-.33*b,.66*b,'Bilglas')
    for x,y,t in ((-.08,-.18,'Röd'),(-.08,.18,'Vit'),(-.27,0.,'Gul')):
        gäst(f.child(x*l,y*b,d-.04*l,90.),rng,.3*l,t,sitter=.08*l)
    f.box(-.5*l,0.,h+.02*l,.09*l,.2*b,.16*l,'Svart')


def mås(f, l, flyger=True, luta=0.):
    """A gull, gliding or at rest."""
    f.lump(0.,0.,0.,.2*l,.075*l,.068*l,'Vit',n=7,bands=4)
    f.lump(.19*l,0.,.045*l,.06*l,.05*l,.05*l,'Vit',n=6,bands=3)
    f.tube((.235*l,0.,.045*l),(.3*l,0.,.03*l),.016*l,'Gul',.004*l,n=4)
    f.shape([(-.15*l,.03*l,.01*l),(-.15*l,-.03*l,.01*l),(-.29*l,.045*l,.012*l),(-.29*l,-.045*l,.012*l)],[(0,2,3,1)],'Vit')
    if flyger:
        for s in (-1,1):
            f.shape([(.07*l,0.,.03*l),(-.09*l,0.,.03*l),(.09*l,s*.3*l,(.13+luta*s)*l),(-.05*l,s*.3*l,(.13+luta*s)*l),(-.07*l,s*.64*l,(.05+2.*luta*s)*l)],[(0,1,3,2)[::s],(2,3,4)[::s]],'Stål')


def and_(f, l, hane=True):
    """A mallard on the water."""
    f.lump(0.,0.,.09*l,.42*l,.2*l,.17*l,'Grå' if hane else 'Stam',n=9,bands=5)
    f.lump(.2*l,0.,.1*l,.24*l,.18*l,.16*l,'Mahogny' if hane else 'Timmer',n=8,bands=4)
    f.tube((.32*l,0.,.15*l),(.36*l,0.,.36*l),.07*l,'Grön' if hane else 'Timmer',.065*l,n=7)
    f.lump(.39*l,0.,.41*l,.11*l,.085*l,.085*l,'Grön' if hane else 'Timmer',n=8,bands=4)
    f.tube((.46*l,0.,.4*l),(.6*l,0.,.37*l),.04*l,'Gul',.03*l,n=5)
    f.shape([(-.36*l,.08*l,.14*l),(-.36*l,-.08*l,.14*l),(-.58*l,0.,.22*l)],[(0,2,1)],'Vit')


kurser = []                                   # boats under way: x, d, heading, length and the strength of the wake


def flyt(f, x, d, turn, l, skum=0., djup=0.):
    """A place on the water for a boat of length l."""
    if skum:
        kurser.append((x,d,turn,l,skum))
    return f.child(x,d,ÄLV+.01-djup,turn)


def flotten(f, rng):
    """A raft of logs with a small hut, a steering oar, a fire on a stone slab and three people on board."""
    l, b = 4.6, 2.9
    for k in range(13):
        y = -.5*b+b*(k+.5)/13
        o = rng.uniform(-.2,.2)
        f.tube((-.5*l+o,y,.04),(.5*l+o,y,.04),.125*rng.uniform(.9,1.06),'Bark på stock',.11,9)
        for s in (-1,1):
            f.tube((s*(.5*l+.004)+o,y,.04),(s*(.5*l+.012)+o,y,.04),.1,'Bryggträ',n=9)
    for x in (-1.7,0.,1.7):
        f.tube((x,-.5*b-.1,.19),(x,.5*b+.1,.19),.055,'Timmer',n=6)
    for k in range(15):
        f.box(-1.62+.232*k,0.,.235,.215,2.3,.035,'Bryggträ' if k%4 else 'Grått trä')
    g = f.child(-.55,.1,.25)                  # the hut of rough boards under birch bark and turf
    w, m, e, r = 1.7, 1.3, .98, .46
    for i,(q,n,ser) in enumerate(sidor(g,w,m)):
        q.face([(-.5*n,0.,0.),(.5*n,0.,0.),(.5*n,0.,e),*([(0.,0.,e+r)] if i%2 else []),(-.5*n,0.,e)],'Lärk grå')
        if ser and i == 0:
            q.box(-.36,-.012,.42,.46,.03,.84,'Knutvit')
            platta(q,-.36,-.034,.41,.38,.78,'Panel tjärad')
            fönster(q,.34,.56,.34,.32,rng,'Knutvit',2,glas='Ruta 5',spröjs=2)
        elif ser and i%2:
            fönster(q,0.,.56,.32,.3,rng,'Knutvit',1,glas='Ruta 5')
    sadeltak(g.child(0.,0.,0.,90.),m,e,r,-.5*w-.14,.5*w+.14,'Torvtak',.14,.09)
    g.tube((.5,.25,e+.2),(.5,.25,e+.95),.05,'Plåt svart',n=8)
    g.tube((.5,.25,e+.95),(.5,.25,e+1.),.085,'Plåt svart',n=8)
    f.box(1.3,-.5,.29,.7,.6,.08,'Granit')      # the fire
    for k in range(5):
        a = 1.257*k
        f.tube((1.3+.2*cos(a),-.5+.2*sin(a),.34),(1.3,-.5,.5),.03,'Stam',n=5)
    f.lump(1.3,-.5,.44,.1,.1,.12,'Eld',rng,n=7,bands=4)
    f.tube((1.3,-.5,1.05),(1.3,-.5,.7),.006,'Järn',n=3)
    svarv(f,[(.56,.09),(.68,.11),(.7,.09)],'Järn',9,1.3,-.5)
    for a in (.4,2.5,4.6):
        f.tube((1.3+.34*cos(a),-.5+.34*sin(a),.3),(1.3,-.5,1.08),.016,'Stam',n=4)
    f.light('Flotten',(1.3,-.9,.75),16.,.12,'ff9b4a')
    gäst(f.child(1.95,-.75,.25,-60.),rng,.98,'Blå','Jeans',sitter=.16,hatt='Lin')
    gäst(f.child(1.55,.25,.25,10.),rng,.98,'Röd','Jeans',sitter=.16)
    gäst(f.child(-1.85,-.35,.25,60.),rng,1.03,'Grön','Mörkblå',händer=(.05,-.28,.62),hatt='Lin')
    f.tube((-1.6,-.4,.95),(-3.3,-.75,-.05),.03,'Bryggträ',n=6)       # the steering oar
    f.beam((-3.1,-.72,.05),(-3.75,-.85,-.18),.16,.03,'Bryggträ')
    f.tube((2.05,1.1,.2),(2.05,1.1,2.5),.028,'Näver',.018,6)
    flagga(Frame('Flottens flagga',*lokal(f.p(2.05,1.1,0.))),2.5,.72,'Flaggor • flotten',0.,False)


def flytbastun(rng):
    """The floating sauna: a hut of dark boards on a wide deck, moored to the meadow by a gangway, with bathers and a smoking chimney."""
    x, d = -6.5, -30.4
    f = Frame('Flytbastun',x,d,ÄLV,-5.)
    b, l = 4.3, 3.2
    for s in (-1,0,1):
        f.tube((-.5*b+.1,s*1.15,.06),(.5*b-.1,s*1.15,.06),.2,'Plåt grå',n=10)
    n = 18
    for k in range(n):
        f.box(-.5*b+b*(k+.5)/n,0.,.3,b/n-.02,l,.06,'Bryggträ' if k%5 else 'Grått trä')
    f.box(0.,-.5*l-.01,.24,b,.05,.14,'Grått trä')
    for s in (-1,1):
        f.box(s*(.5*b+.01),0.,.24,.05,l,.14,'Grått trä')
    g = f.child(-.62,.42,.33)                 # the hut
    w, m, e, r = 2.4,1.7,1.36,.6
    for i,(q,n,ser) in enumerate(sidor(g,w,m)):
        q.face([(-.5*n,0.,0.),(.5*n,0.,0.),(.5*n,0.,e),*([(0.,0.,e+r)] if i%2 else []),(-.5*n,0.,e)],'Panel tjärad')
        if not ser or i == 2:
            continue
        for s in (-1,1):
            q.box(s*(.5*n-.04),-.012,.5*e,.08,.04,e,'Knutvit')
        if i == 0:
            q.box(-.72,-.02,.56,.62,.05,1.12,'Knutvit')
            platta(q,-.72,-.052,.55,.5,1.04,'Lärk')
            platta(q,-.72,-.06,.78,.26,.34,'Ruta 5')
            q.box(.42,-.018,.72,1.04,.045,.66,'Knutvit')               # a wide window towards the river
            platta(q,.42,-.046,.72,.94,.56,'Ruta 5')
            q.box(.42,-.05,.72,.03,.012,.56,'Knutvit')
        else:
            fönster(q,0.,.8,.5,.46,rng,'Knutvit',2,glas='Ruta 5',spröjs=2)
    sadeltak(g.child(0.,0.,0.,90.),m,e,r,-.5*w-.2,.5*w+.2,'Torvtak',.22,.09)
    for s in (-1,1):
        for q in (-1,1):
            g.beam((s*(.5*w+.21),q*(.5*m+.22),e-.13),(s*(.5*w+.21),0.,e+r+.05),.09,.05,'Knutvit')
    g.box(.62,.2,e+r+.05,.32,.32,.8,'Granit')
    g.box(.62,.2,e+r+.47,.4,.4,.07,'Kajsten')
    p = lokal(g.p(.62,.2,e+r+.5))
    bd.plume('Flytbastun',p[0],p[1],p[2]-.02,5.2,mouth=.11,lean=.42,wide=.13,haze=.08,seed=7,paint=False)
    bänk(f.child(1.45,.7,.33,0.),1.,1.3)
    f.tube((1.9,1.4,.3),(1.9,1.4,1.7),.03,'Vit',n=6)
    f.lump(1.9,1.4,1.75,.09,.09,.11,'Glödlampa',n=8,bands=4)
    for k in range(3):                        # firewood
        for j in range(4-k):
            f.tube((-1.98,-.3+.17*j+.085*k,.42+.14*k),(-1.98+.34,-.3+.17*j+.085*k,.42+.14*k),.07,'Näver' if (j+k)%2 else 'Bryggträ',n=7)
    f.tube((1.95,-1.35,.9),(1.95,-1.35,.35),.02,'Vit',n=5)
    g = f.child(1.95,-1.35,.72,20.)
    g.line([(.15*cos(2*pi*k/12),-.03,.15*sin(2*pi*k/12)) for k in range(13)],.045,'Röd',n=6)
    for s in (-1,1):                          # the ladder
        f.tube((.7+s*.14,-.5*l-.06,-.5),(.7+s*.14,-.5*l-.06,.95),.02,'Stål',n=5)
    for k in range(3):
        f.tube((.56,-.5*l-.06,.12+.2*k),(.84,-.5*l-.06,.12+.2*k),.014,'Stål',n=4)
    gäst(f.child(1.25,.5,.33,-10.),rng,1.02,'Vit','Hud',sitter=.27,hud='Hud')
    gäst(f.child(1.72,.52,.33,14.),rng,1.02,'Röd','Hud',sitter=.27,hud='Hud')
    gäst(f.child(.2,-1.05,.33,-30.),rng,1.05,'Hud','Blå',hud='Hud')
    gäst(f.child(-1.1,-1.2,.33,25.),rng,1.03,'Vit','Vit',kjol=True,hud='Hud')
    f.light('Flytbastun',(-.2,-.75,1.2),20.,.18,'ffb868')
    f.light('Flytbastun',(1.9,1.2,1.6),10.,.12,'ffc27c')
    for u,v,k in ((1.6,-2.6,140.),(-.6,-2.5,200.)):                  # two swimmers
        q = f.child(u,v,.0,k)
        q.lump(0.,0.,.08,.075,.08,.095,'Hud',n=8,bands=4)
        q.lump(0.,.015,.115,.08,.08,.075,'Hår ljust' if u > 0 else 'Hår brunt',n=8,bands=4)
        q.lump(0.,.08,-.03,.17,.1,.07,'Hud',n=8,bands=4)
        a = lokal(q.p(0.,0.,0.))
        kurser.append((a[0],a[1],20.,.7,.35))
    kurser.append((x,d,85.,1.,.0))
    # The gangway to the meadow.
    a, b_ = (-6.45,-36.5), (-6.45,-32.05)
    brygga('Landgången',a,b_,.9,rng,ÄLV+.4)
    for s in (-1,1):
        q = Frame('Landgången',a[0],a[1],ÄLV+.42,90.)
        räcke(q,[(.2,s*.42,0.),(4.3,s*.42,0.)],.5,.018,'Vit',.7)


def brygga(namn, a, b, w, rng, z0, steg=.24):
    """A plank jetty on piles from a to b."""
    m = hypot(b[0]-a[0],b[1]-a[1])
    f = Frame(namn,a[0],a[1],z0,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    for s in (-1,1):
        f.box(.5*m,s*.36*w,-.07,m,.08,.1,'Tjärat')
    n = round(m/steg)
    for k in range(n):
        f.box(m*(k+.5)/n,rng.uniform(-.015,.015),rng.uniform(-.004,.004),m/n-.022,w,.045,'Grått trä' if k%4 == 1 else 'Bryggträ')
    k = max(1,round(m/1.6))
    for i in range(k+1):
        o = .08 if i == 0 else -.08 if i == k else 0.
        for s in (-1,1):
            f.tube((m*i/k+o,s*.52*w,ÄLV-z0-.5),(m*i/k+o,s*.52*w,.16 if i%2 else .34),.055,'Tjärat',n=7)
    return f, m


def bryggan(rng):
    """The jetty with rowing boats on both sides, children on its edge and an angler in the shallows beside it."""
    f, m = brygga('Båtbryggan',(3.2,-35.),(4.1,-26.),1.05,rng,ÄLV+.42)
    b = Frame('Båtar vid bryggan')
    for t,s,l,sida,turn in ((3.,1,2.9,'Röd',-7.),(5.1,1,3.1,'Tjärat',5.),(7.2,1,2.8,'Ljusblå',-4.),(4.1,-1,3.,'Lackat trä',186.),(6.4,-1,2.9,'Vit',176.)):
        x, d, _ = lokal(f.p(t+.3,s*(.53+.3+.105*l),0.))
        älvbåt(flyt(b,x,d,84.3+turn,l),l,rng,(),sida,False)
        f.tube((t-.6,s*.5,.2),(t-.9,s*(.75+.05*l),.0),.01,'Rep',n=4)
    for t,s,turn,h in ((8.6,.1,96.,.74),(8.65,-.3,84.,.7)):
        gäst(f.child(t,s,.03,turn),rng,h,sitter=.02,hatt='krans')
    gäst(f.child(5.7,-.1,.03,30.),rng,1.05,kjol=True,hatt='krans')
    gäst(f.child(6.2,.1,.03,-120.),rng,1.08)
    lyktstolpe(*lokal(f.p(8.,.42,0.))[:2],1.5,22.,ÄLV+.44,'Bryggans lykta')
    # The salmon angler with his two-handed rod.
    x, d = -.4, -32.5
    f = Frame('Laxfiskaren',x,d,ÄLV-.36,-28.)
    gäst(f,rng,1.16,'Mossgrön','Vadare',händer=(.05,-.3,.76),hatt='Lin',hud='Hud')
    f.tube((0.,0.,.4),(0.,0.,.76),.125,'Vadare',.13,9)
    p = [(.05,-.16,.62),(.05,-.36,.84),(.06,-1.2,1.75),(.08,-2.1,2.5),(.1,-2.9,2.95)]
    f = f.child(0.,0.,0.,205.)                # the rod and the line reach out over the river
    p = [(.05,.1,.62),(.05,-.3,.86),(.06,-1.3,1.8),(.08,-2.3,2.55),(.1,-3.1,2.95)]
    f.line(p,.014,'Svart',n=5)
    q = [(.1+.12*k,-3.1-.62*k,2.95-.012*k-.052*k*k) for k in range(8)]
    f.line(q,.0055,'Vit',n=3)
    kurser.append((x,d,60.,.8,.3))


def båtarna(rng):
    """Everything under way on the river."""
    f = Frame('Båtarna')
    x, d, l = 4.75, -9.6, 7.8
    p = lokal(ångaren(flyt(f,x,d,-4.,l,.62,.012*l),l,rng))
    bd.plume('Ångaren',p[0],p[1],p[2]-.02,1.9,mouth=.1,lean=.85,wide=.15,haze=.1,seed=4,paint=False)
    flotten(flyt(f,6.2,-20.6,8.,4.8,.14,.03),rng)
    kanot(flyt(f,.5,-23.6,20.,3.2,.16),3.2,'Röd',rng)
    kanot(flyt(f,-1.2,-26.2,24.,3.2,.16),3.2,'Grön',rng)
    l = 3.4
    älvbåt(flyt(f,-6.6,-13.6,196.,l,.12),l,rng,((-.02,90.,'Röd',(.0,-.26,.42),.27),(-.31,-90.,'Gul',None,.25)),'Tjärat')
    # In the wide picture.
    kanot(flyt(f,-13.6,-16.8,14.,3.,.16),3.,'Gul',rng)
    l = 3.2
    älvbåt(flyt(f,-18.6,-21.4,-158.,l,.12),l,rng,((-.02,90.,'Turkos',(.0,-.26,.42),.27),),'Röd')
    älvbåt(flyt(f,-12.2,-7.8,168.,3.,.1),3.,rng,((-.02,90.,'Vit',(.0,-.26,.42),.27),(-.31,-90.,'Rosa',None,.25)),'Lackat trä')
    motorbåt(flyt(f,17.2,-7.8,158.,2.7,.85),2.7,rng,'Röd')
    kanot(flyt(f,17.,-16.4,196.,2.9,.16),2.9,'Turkos',rng)
    motorbåt(flyt(f,20.2,2.6,-34.,2.4,.7),2.4,rng,'Turkos')
    g = Frame('Änderna')
    for x,d,turn,hane in ((-2.2,-31.8,20.,True),(-2.9,-32.4,30.,False),(-3.1,-31.4,10.,False),(7.6,-28.4,190.,True),(8.3,-28.9,180.,False),(-13.4,-36.2,30.,True),(-14.1,-35.6,20.,False)):
        and_(g.child(x,d,ÄLV,turn),.5,hane)
    g = Frame('Måsarna')
    for x,d,z,s in ((-1.6,-24.,4.4,1.),(-4.4,-18.,3.2,.95),(7.2,-14.,3.4,.9),(.6,-12.,2.4,.85),(9.6,-24.,4.2,1.),(-9.4,-16.,2.6,.9),(-15.,-20.,3.,1.),(15.6,-13.,3.2,1.)):
        mås(g.child(x,d,ÄLV+z,rng.uniform(0.,360.)),.8*s,True,rng.uniform(-.14,.14))


# --- The meadow ------------------------------------------------------------------------------


def ängen(rng):
    """Birches, lupins, cow parsley, buttercups, reeds and stones on the near bank, and what stands by the paths."""
    for x,d,h in ((-9.1,-52.6,8.4),(-11.,-54.4,9.),(-12.7,-51.4,8.2),(-14.6,-55.,8.8),(-16.6,-51.8,7.6),(-18.4,-55.4,8.2),(11.2,-55.4,8.8),(12.9,-52.6,8.4),(14.6,-56.,8.8),(16.4,-51.8,7.8)):
        björk(x,d,h,rng,ängd(x,d),'Crown clusters • ängens björkar',40,84,(.138,.244),4,.92)
        ta(x,d,.5)
    for x,d,h in ((-12.8,-41.6,4.6),(-15.6,-43.2,5.2),(-18.4,-45.4,4.8),(16.6,-29.4,4.4),(18.4,-32.2,5.),(20.9,-34.8,5.2)):
        björk(x,d,h,rng,ängd(x,d),'Crown clusters • strandens björkar',30,64,(.18,.32),3)
        ta(x,d,.4)
    for x,d,h in ((19.1,-26.2,5.8),(20.7,-28.2,5.1),(17.9,-24.9,4.7)):          # a few old pines among them
        tall(x,d,h,rng,ängd(x,d))
        ta(x,d,.4)
    klippt = ((FEST[0],FEST[1],6.4,6.2),(5.,-47.6,6.2,6.6),(9.4,-35.4,5.4,3.4))
    fri = np.minimum.reduce([4.*(np.hypot((_X-a)/b,(_D-c)/e)-1.02) for a,c,b,e in klippt]+[avstånd(kurva(p,4),_X,_D,False)-w for p,w in [(p,w+.22) for p,w in stigar]+[(VÄG,.95)]])
    fri, inn = tabell(fri,-46.,-84.,.25), tabell(avstånd(söderland,_X,_D),-46.,-84.,.25)
    def vild(x, d, r=.12):
        return fri(x,d) > 0. and ledigt(x,d,r)
    f = Frame('Bank scrub • lupiner')
    antal = 0
    härdar = [(rng.uniform(-21.,21.),rng.uniform(-68.,-37.)) for _ in range(60)]+[(-4.6,-52.4),(-1.,-53.6),(3.6,-54.6),(7.4,-54.2),(-12.2,-47.2),(-9.6,-49.2),(12.4,-48.4),(13.4,-45.2),(1.,-56.),(-6.6,-55.4),(5.4,-57.6),(-3.,-58.),(-13.,-39.6),(14.2,-41.)]
    for a,c in härdar:
        blå = rng.random() < .68
        for _ in range(9):
            x, d = rng.gauss(a,.75), rng.gauss(c,.7)
            if inn(x,d) > 1.1 and vild(x,d) and antal < 264:
                lupin(f,x,d,ängd(x,d)-.02,rng.uniform(.62,.98),rng,blå)
                antal += 1
    f = Frame('Bank scrub • hundkex')
    antal = 0
    härdar = [(rng.uniform(-21.,21.),rng.uniform(-68.,-37.)) for _ in range(54)]+[(-2.6,-52.8),(5.8,-55.2),(-8.4,-55.8),(11.2,-47.6),(-10.8,-46.6),(2.4,-58.6),(-14.4,-40.2),(13.,-37.6),(-5.,-57.)]
    for a,c in härdar:
        for _ in range(8):
            x, d = rng.gauss(a,.8), rng.gauss(c,.75)
            if inn(x,d) > .9 and vild(x,d) and antal < 300:
                hundkex(f,x,d,ängd(x,d)-.02,rng.uniform(.6,1.),rng)
                antal += 1
    f, g = Frame('Bank scrub • gräs'), Frame('Bank scrub • smörblommor')
    n = 0
    for _ in range(9000):
        x, d = rng.uniform(-21.,21.), rng.uniform(-69.,-31.)
        if abs(x)*lens.scale(d) > 24.4 or inn(x,d) < .6 or not vild(x,d,.02):
            continue
        z = ängd(x,d)
        if n%2:
            tuva(f,x,d,z,rng.uniform(.22,.46),rng,5)
        else:
            for _ in range(3):
                p, q, h = x+rng.uniform(-.25,.25), d+rng.uniform(-.25,.25), rng.uniform(.2,.38)
                s = rng.choice(('Smörblomma 2','Smörblomma 3','Smörblomma 4','Hundkex 4') if rng.random() < .8 else ('Lupin 1','Lupin 5'))
                g.face([(p-.008,q,z),(p+.008,q,z),(p,q,z+h)],'Vass 1')
                e = rng.uniform(.036,.052)
                g.face([(p+e*cos(1.0472*k),q+.75*e*sin(1.0472*k),z+h+.6*e*sin(1.0472*k)) for k in range(6)],s)
        n += 1
        if n > 2600:
            break
    # Stones and reeds along the shore.
    f, g = Frame('Strandens stenar'), Frame('Bank scrub • vass')
    linje = [q for q in söderstrand if -24. < q[0] < 25.]
    for (a,b),(p,q) in zip(linje,linje[1:]):
        m = hypot(p-a,q-b)
        nx, nd = -(q-b)/m, (p-a)/m             # out over the water
        for _ in range(max(1,round(1.5*m))):
            t, o = rng.random(), rng.uniform(-.7,.5)
            x, d, r = a+(p-a)*t+o*nx, b+(q-b)*t+o*nd, rng.uniform(.08,.25)
            if ledigt(x,d,.1) and abs(x-3.3) > .8 and abs(x+6.45) > .7:
                f.lump(x,d,max(ÄLV-.03,ängd(x,d))+.1*r,r*rng.uniform(.8,1.2),r*rng.uniform(.7,1.),r*rng.uniform(.5,.75),rng.choice(('Kajsten','Granit','Granit röd')),rng,n=8,bands=4)
    for x,d,w,n in ((-9.4,-36.3,1.1,90),(-12.4,-38.,1.3,110),(-16.,-39.9,1.3,100),(-19.6,-41.4,1.4,90),(-4.6,-35.1,.5,34),(1.4,-33.8,.6,40),(5.,-32.6,.5,36),(12.9,-28.2,.6,46),(16.9,-23.8,1.1,80),(19.6,-19.6,1.1,80),(22.,-15.4,1.1,70)):
        vass(g,x,d,w,.42,n,1.05,rng)
    # Bicycles by the path, a flagpole and a lamp or two.
    f = Frame('Cyklarna')
    for x,d,turn,lack in ((-10.4,-45.2,24.,'Röd'),(-10.9,-45.7,20.,'Blå'),(-11.4,-46.1,28.,'Vit'),(12.6,-35.4,-14.,'Turkos'),(13.,-35.9,-10.,'Gul')):
        cykel(f.child(x,d,ängd(x,d),turn),1.08,lack)
    x, d = 1.0, -38.1
    f = Frame('Flaggstången',x,d,ängd(x,d))
    svarv(f,[(-.05,.3),(.12,.26)],'Granit',9)
    flagga(f,6.3,1.75,'Flaggor • ängen')
    for x,d in ((-12.2,-43.6),(12.9,-34.2),(15.,-33.2)):
        lyktstolpe(x,d,1.9,20.,ängd(x,d),'Ängens lyktor')
    f = Frame('Bilar på Teg')
    for x,d,turn,lack in ((16.1,-37.4,-74.,'Röd'),(18.6,-44.6,120.,'Blå')):
        bil(f.child(x,d,.36,turn),1.5,lack,rng)


# --- Water -----------------------------------------------------------------------------------


def vattenytan():
    """The colour of the river: dark blue, brown over the shallows, with lanes of wind, wakes and the path of the low sun."""
    tree = material('Fjord').node_tree
    g = bd._Graph(material('Fjord'))
    bs = g.bs
    tree.nodes['Bump'].inputs['Distance'].default_value = .016
    for slot,v in (('Roughness',.09),('Metallic',.3),('Specular IOR Level',.42)):
        bs.inputs[slot].default_value = v
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0f3a66')
    ramp.color_ramp.elements[1].color = color('1f6595')
    ut = ramp.outputs[0]
    for label,ton in (('Grunt','77805a'),('Vind','8bb8d2')):
        ut = g.blend(fält(g,label),ut,color(ton))
    g.set(bs.inputs['Base Color'],ut)
    väg = g.node('MixRGB',0.,fält(g,'Kväll'),fält(g,'Morgon'))
    for bild,fas in moments:
        key(väg.inputs[0],'default_value',float(fas == 'dawn'),bild)
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.45,'evening':1.2,'dusk':.14}.get(fas,0.)),bild)
    g.set(bs.inputs['Emission Strength'],g.math('MULTIPLY',väg.outputs[0],mellan(g,g.noise(1.,2.8,(3.9,3.9,1.)),.5,.68)))
    skum = fält(g,'Skum')
    andel = g.math('MAXIMUM',mellan(g,g.math('ADD',g.math('MULTIPLY',skum,1.45),mellan(g,g.noise(1.,2.8,(2.6,2.6,1.)),.22,.62)),1.1,1.5),
                   mellan(g,g.math('ADD',g.math('MULTIPLY',skum,1.6),mellan(g,g.noise(1.,2.8,(7.5,7.5,1.)),.25,.5)),1.35,1.75))
    vit = g.node('BsdfDiffuse',color('eef5f5'))
    g.set(tree.nodes['Material Output'].inputs['Surface'],g.node('MixShader',andel,bs.outputs[0],vit.outputs[0]).outputs[0])


def älven():
    """The river as one sheet from shore to shore, out past the bend on the right."""
    vattenytan()
    ds = np.concatenate((np.arange(-52.,-22.,.38),np.arange(-22.,34.,.36)))
    n = 170
    D = np.broadcast_to(ds,(n,ds.size))
    X = lens.x+np.linspace(-1.,1.,n)[:,None]*np.array([lens.reach(d)+2.4 for d in ds])
    norr, söder = -avstånd(norrland,X,D), -avstånd(söderland,X,D)
    E, T = karta(X,D)
    strand = np.minimum(np.where((E > KAJ_V) & (E < KAJ_H),9.,norr),söder)
    Z = .009*np.sin(.7*X+2.9*D+.7*np.sin(.746*X+.681*D))+.007*np.cos(.847*X-4.6*D+.5*np.cos(1.413*X-.841*D))
    skum = np.zeros(X.shape)
    for x,d,turn,l,k in kurser:
        c, s = cos(radians(turn)), sin(radians(turn))
        fram, sida = (X-x)*c+(D-d)*s, np.abs((D-d)*c-(X-x)*s)
        akter = np.maximum(0.,-fram-.3*l)
        gren = np.exp(-((sida-.11*l-.22*(akter+.3*l))/(.1+.03*akter))**2)*np.exp(-akter/(.95*l))*(fram < .42*l)
        spår = np.exp(-(sida/(.05+.09*l+.1*akter))**2)*np.exp(-akter/(1.1*l))*(fram < -.36*l)
        skum = np.maximum(skum,k*np.maximum(.8*gren,spår))
    skum = np.maximum(skum,np.interp(D,(-20.,0.),(.36,.2))*np.exp(-((np.abs(strand-.04)+.14*bd._fractal(1.1*X,1.1*D,44,4))/.13)**2))
    Z = Z+.02*skum
    stråk = bd._fractal(.09*X+.02*D,.27*D-.09*X,49,4)
    vind = np.clip(.02+.6*mjuk(.4+2.5*stråk)*np.interp(D,(-50.,-26.,8.),(.4,.7,1.)),0.,.7)
    synlig = X*np.array([lens.scale(d,ÄLV) for d in ds])
    solväg = {label: np.exp(-((synlig-at)/(.7+.02*np.maximum(0.,8.-D)))**2)*np.interp(D,(-50.,-28.,-10.,6.),(0.,.14,.4,.8)) for label,at in (('Kväll',sunset),('Morgon',sunrise))}
    matta('Umeälven',X,D,ÄLV+Z,'Fjord',(norr > -.8) & (söder > -1.1),Skum=np.clip(skum,0.,1.3),Grunt=np.clip(.8*np.exp(-np.maximum(0.,strand)/1.5),0.,1.),Vind=vind,**solväg)


# --- The distance ----------------------------------------------------------------------------


def bortom(rng):
    """The town behind the first streets, the hospital, the water tower and the sawmill, then ridge after ridge of forest up to a flat horizon."""
    bd.air(evening='b4a9c0',day='abc7e4',dawn='bfaac2')
    def innanför(x, d):
        return float(avstånd(norrland,x,d)) > 3.2 and karta(x,d)[1] > 16.4
    def torn(parts, u, top, skala, namn, turn=0., **k):
        x, d = staden.spot(u,top)
        staden.put(parts,x,d,turn,name=namn,scale=skala*staden.size(d),**k)
        return x, d
    v = city_parts()                          # the water tower: a drum on a slim shaft
    for z0,z1,r0,r1 in ((0.,.3,.5,.46),(.3,4.,.3,.26),(4.,4.9,.26,1.02),(4.9,5.9,1.02,1.05),(5.9,6.,1.1,1.1),(6.,6.35,1.05,.3),(6.35,6.7,.2,.2)):
        v.vertical(0.,0.,z0,z1,r0,bd._pale('ece5d8' if z0 != 5.9 else 'b7b2aa'),r1,20)
    torn(v,-4.1,.4585,1.,'Vattentornet',haze=.09,flood=.3)
    for u,top,h,w,l in ((13.2,.474,4.4,3.,1.2),(15.2,.472,5.2,1.6,1.4),(11.6,.4695,3.6,2.6,1.2),(17.4,.474,3.4,3.2,1.3)):
        torn(bd.skyscraper(h,w,l,style='slab',crown='flat',tone='e6dccb' if u < 16. else 'a8583f',pitch=.3,storey=.42,podium=False),u,top,1.,'Sjukhuset %.1f'%u,.2,haze=.1)
    torn(bd.chimney(6.6,bands='c2503a',steam=2.6),14.35,.4685,1.,'Sjukhusets skorsten',haze=.1)
    def sort(x, d):
        r = rng.random()
        if 4.6 < x*lens.scale(d) < 10.4 and d > 20.:                  # nothing high in front of the sawmill
            return 'villas' if r < .62 else 'copse'
        if d < 27.:
            return 'quarter' if r < .55 else 'estate' if r < .7 else 'villas' if r < .88 else 'copse'
        if d < 42.:
            return 'villas' if r < .4 else 'estate' if r < .58 else 'copse' if r < .9 else 'quarter'
        return 'copse' if r < .62 else 'villas' if r < .88 else 'field'
    staden.fill(sort,where=innanför,fit=True,apron=.5,walls=('f3efe5','e4b970','b25c45','f0e2c6','efd292','d8d3c8'),roofs=('545860','6e5146','8b4a3a','747a80','4c5057'),
                trees=('5d7f38','7d9c48','466b34','94ad58'),roof=('hip','gable'),rise=.3,floors=None,slabs=(4,5,5,6,8),leafy=.7,lit=.2,lamps=4,lawn='7f9a4a',crops=('8fa850','a9b65a','7c9a48','b9b860'))
    staden.stats()
    r1 = bd.hills('Stadsliden',[(-31,.5),(-24,.62),(-17,.42),(-11,.5),(-6,.34),(-1,.42),(3.5,.3),(6.,.24),(8.6,.3),(10.6,.8),(13.2,1.05),(16.,.98),(18.6,.62),(21.,.4),(26,.6),(31,.7)],72.,.4425,haze=.07,woods=('24402a','4a6b36'),canopy=.13,seed=3,lights=30,detail=.8,skirt=2.2)
    def sjö(namn, d0, t0, d1, t1, vänster, höger, dis):
        bd.water(namn,near=d0,far=d1,level=lens.at(0.,t0,d0)[1],top=t1,left=vänster,right=höger,deep='86abc4',haze=(dis,dis+.08),sky=.5,glitter=.6)
    sjö('Nydalasjön',76.,.4345,90.,.4265,15.4,31.,.05)
    r2 = bd.hills('Tavelsjö skogar',[(-31,.75),(-24.,1.),(-21.,.62),(-19,.4),(-14.5,.36),(-12.4,.6),(-9.6,1.),(-6.,.92),(-2.5,.62),(1.,.36),(4.6,.34),(6.8,.62),(10,.7),(14.,.42),(17.,.2),(21,.34),(25,.6),(31,.8)],94.,.4335,haze=.16,woods=('284435','486a3b'),canopy=.1,seed=11,lights=16,detail=.8,skirt=2.)
    sjö('Tavelsjön',98.,.428,108.,.4195,-22.4,-11.,.14)
    sjö('Tavlefjärden',98.,.428,108.,.4205,-1.4,6.4,.14)
    r3 = bd.hills('Sävar skogar',[(-31,.8),(-24,.7),(-18,1.05),(-13,1.2),(-8,1.05),(-3,.72),(1,.6),(5,.84),(9,.95),(13,.74),(17,.55),(21,.62),(26,.82),(31,.9)],114.,.428,haze=.32,woods=('304d42','4e6a48'),canopy=.07,seed=17,detail=.65,skirt=1.8)
    r4 = bd.hills('Bygdeå skogar',[(-31,.9),(-23,1.1),(-16,.92),(-9,.8),(-4,.95),(1,1.02),(6,.8),(11,.7),(16,.82),(22,.72),(31,.8)],138.,.4235,haze=.48,woods=('3c5b55','587361'),canopy=.045,seed=23,detail=.45,skirt=1.6)
    bd.hills('Kustlandet',[(-31,1.02),(-20,.92),(-10,1.02),(0,.9),(10,.98),(20,.88),(31,.96)],166.,.4195,haze=.64,woods=('4c6a6c','667f79'),canopy=.025,seed=29,detail=.36,skirt=1.4)
    bd.hills('Horisonten',[(-31,1.06),(-15,1.1),(0,1.05),(15,1.1),(31,1.06)],196.,.4165,haze=.8,woods=('62808c','7a919a'),canopy=.01,seed=31,detail=.36,skirt=1.2)
    # The sawmill on a clearing in the second ridge: halls, stacks of pale timber and steam.
    b = city_parts()
    def gård(u, v):
        x, d, z = r2.slope(u+.1*sin(3.*v),v)
        return x, d-.3, z+.02
    n = 12
    rad = [[gård(5.3+3.7*i/n,v*(.9+.1*cos(5.*i/n))) for v in (.3,.42,.54,.66)] for i in range(n+1)]
    for a,c in zip(rad,rad[1:]):
        for k in range(3):
            b.add([a[k],c[k],c[k+1],a[k+1]],[(0,1,2,3),(3,2,1,0)],bd._pale('a9ad6c'))
    def stapel(u, v, w, h, ton, tak=None):
        x, d, z = r2.slope(u,v)
        k = 1./lens.scale(d,z)
        b.block(x,d-.7,z+(.5*h-.04)*k,w*k,.5*w*k,(h+.08)*k,bd._pale(ton))
        if tak:
            b.block(x,d-.7,z+(h+.03)*k,1.1*w*k,.62*w*k,.07*k,bd._pale(tak))
    for u,w,h,ton in ((5.75,.62,.2,'a8583f'),(6.65,.8,.27,'d0b48c'),(7.45,.46,.2,'a8583f')):
        stapel(u,.36,w,h,ton,'5d626b')
    for j,v in enumerate((.49,.61)):
        for i in range(12):
            if (i+3*j)%6 != 5:
                stapel(5.6+.27*i+.1*j,v,.2,.12+.03*((i+j)%2),('f0cf96','e2b876','ead09c','9b7350')[(i+j)%4])
    bd.veil(b,.17)
    b.draw('Valley • Sågverket',0,0,0).visible_shadow = False
    x, d, z = r2.slope(7.95,.36)
    k = 1./lens.scale(d,z)
    bd.put(bd.chimney(.95*k,bands=None,tone='c9bdb0',lights=False,steam=.85*k),'Sågverkets skorsten',x,d-.6,z-.05*k,0.,haze=.17,paint=True)
    for i,(r,u,h,v) in enumerate(((r3,-15.2,1.5,.2),(r3,-13.7,1.55,.9),(r3,-12.1,1.5,.5),(r3,-10.5,1.45,1.2),(r4,-.4,1.1,.7),(r4,1.,1.15,.1),(r4,2.5,1.1,1.))):
        x, d, z = r.crest(u)
        k = 1./lens.scale(d,z)
        bd.put(bd.turbine(h*k,angle=v),'Vindkraftverk %d'%i,x,d+.4,z-.1*k,.25,haze=.3 if r is r3 else .44,paint=True)


# --- Everything in its place -----------------------------------------------------------------

group('10  •  Stranden mot Teg')
stadsmark()
finish()
group('11  •  Stadskyrkan')
kyrkan(Random(13))
finish()
group('12  •  Rådhuset och Väven')
rådhuset(Random(14))
hotellet(Random(15))
väven(Random(16))
finish()
group('13  •  Staden')
husen(Random(17))
campus(Random(18))
finish()
group('14  •  Kajen')
kajen(Random(19))
gatorna(Random(20))
broarna(Random(21))
finish()
group('15  •  Midsommar')
ängsmark()
majstången(Random(22))
dansen(Random(23))
spelmän(Random(24))
långborden(Random(25))
bodarna(Random(26))
bryggan(Random(27))
flytbastun(Random(28))
finish()
group('16  •  Umeälven')
båtarna(Random(29))
finish()
älven()
finish()
group('17  •  Ängen')
ängen(Random(30))
finish()
group('18  •  Skogslandet')
bortom(Random(31))
finish()
for ob in sc.objects:                         # the glowing lanterns mirror in the river, the lights inside them leave no spots
    if ob.type == 'LIGHT' and ob.name.split('.')[0] in ('Gatlykta','Flytbastun','Ångaren','Flotten','Borden','Marschall'):
        ob.visible_glossy = False
