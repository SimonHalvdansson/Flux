"""Pécs. The mosque of Pasha Qasim and the cathedral with its four towers below the Mecsek, seen across the potters' market on the big square.

The camera looks along a bearing of 358 degrees, north: x points east, d north. In their true order from left to right stand the round barbican of the town
wall (330 degrees), the cathedral (342), the television tower on the Misina (350), the mosque (4), the ruin on the Tettye behind it and the Zsolnay works (62).
The evening sun belongs in the west, on the left. The prayer niche of the mosque points towards Mecca, so the building shows us a corner: its south-west side
with the evening sun on the left, its south-east side on the right. The cathedral lies along the street with its choir in the east, at its right end.

Moved to fit the frame: the directions are squeezed to about two thirds, the Zsolnay works and the Zengő come in from the right. The potters' fair, the
dancers and the wine cart are put together on one day in May. The fountain and the mosque are drawn about a fifth to a half larger than their neighbours.
Everything on the square follows one natural perspective: lépték(d) is the length of a real metre at the depth d.
All shapes, proportions and colours come from memory.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, mats, moments

CÉL, DŐLÉS = 4.6, radians(14.5)
aim_camera(xyz(0.,-focus*cos(DŐLÉS),CÉL+focus*sin(DŐLÉS)),14.5,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,CÉL))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import archivolt, frieze, lathe, polygon, rings, strollers

kocka, szabad, lens = Random(1543), Plots(), bd.Lens()          # the mosque was begun about 1543
FELSŐ = .468                                                    # the last roofs of the town, from the top of the frame


def lépték(d):
    """Metres of the scene for one real metre at depth d."""
    return .27-.0118*d if d < 0. else max(.14,.27-.0088*d)


def lejt(d):
    """Height of the ground: level round the mosque, then the square falls gently towards us."""
    t = max(0.,-3.-d)
    return -.055*t*t/(t+1.5)


def tengely(d):
    """The middle line of the square."""
    return 3.2+.107*d


def téren(X, d):
    """The place X real metres to the right of the middle line."""
    return tengely(d)+X*lépték(d)


# --- Materials -------------------------------------------------------------------------------------------------------


def sáv(g, érték, alsó, felső, mennyi=1.):
    return g.node('MapRange',érték,alsó,felső,0.,mennyi).outputs[0]


def átmenet(g, t, *lépcsők):
    """A run of colours, given as (place, tone)."""
    n = g.node('ValToRGB',t)
    e = n.color_ramp.elements
    e[0].position, e[1].position = lépcsők[0][0], lépcsők[-1][0]
    e[0].color, e[1].color = color(lépcsők[0][1]), color(lépcsők[-1][1])
    for hely,szín in lépcsők[1:-1]:
        e.new(hely).color = color(szín)
    return n.outputs[0]


def alap(g, kép):
    """Lay a colour over what the surface has already. kép makes the new colour from the old one."""
    s = g.bs.inputs['Base Color']
    g.set(s,kép(s.links[0].from_socket if s.is_linked else tuple(s.default_value)))


def vakolat(név, szín, árny, folt=.3):
    """Plaster with faint clouds and streaks of rain."""
    g = bd._Graph(surface(név,szín,.88,texture=(árny,(1.7,1.7,2.2),.008)))
    alap(g,lambda c: g.blend(sáv(g,g.noise(1.,4.,(3.4,3.4,.5)),.56,.8,folt),c,color('9a8672')))
    return név


def fénylő(név, szín, hideg=None, **erő):
    """A surface that shines by itself, with a strength for each time of day. hideg is its colour without the light."""
    mat = surface(név,szín,.6 if hideg is None else .28,0,None,1.)
    bs = mat.node_tree.nodes['Principled BSDF']
    if hideg:
        bs.inputs['Base Color'].default_value = color(hideg)
    for f,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',erő[m],f)


def vászon(név, világos, sötét, fény=0.):
    """Cloth. After dark the awnings let the lamplight below them through."""
    g = bd._Graph(surface(név,világos,.9,texture=(sötét,(1.7,1.7,.8),.01)))
    if fény:
        g.set(g.bs.inputs['Emission Color'],g.blend(.6,g.bs.inputs['Base Color'].links[0].from_socket,color('ff9f4c'),'MULTIPLY'))
        g.set(g.bs.inputs['Emission Strength'],g.daily({m: fény*w for m,w in zip(('day','evening','dawn','dusk','night'),(0.,.1,.28,.8,1.))}))


for név,a,b in (('sárga','f0cb70','cfa04c'), ('rózsa','ebb0a0','cb8877'), ('krém','f4e6c8','d6c19a'), ('fehér','f8f3e8','ddd2c0'), ('okker','e0a85e','b98242'), ('barack','f2c093','d1966a'),
                ('zöld','b9cfa6','8fad80'), ('szürke','d8d2c5','b0a898'), ('palota','f3dc9c','d3b56d')):
    vakolat('Vakolat '+név,a,b)
for név,a,b in (('Cserép','c25a3c','8a3826'), ('Cserép régi','a14f39','6d3225'), ('Cserép világos','d06d4c','98452f'), ('Cserép barna','8d5542','5e3529')):
    city_pantiles(név,a,b,rib=.13,course=.06)
for név,a,b,sor in (('Tégla','b8644a','8b4733',.1), ('Tégla gyár','aa5540','7c3a2c',.11)):
    city_bond(surface(név,a,.86,texture=(b,(1.3,1.3,1.8),.012)),course=sor)
for név,a,b in (('Kő','bdae95','90826c'), ('Kő világos','dccfb8','b6a88e'), ('Lábazat','a89a86','7d7161'), ('Szobor','e6dcc8','c2b498')):
    surface(név,a,.86,texture=(b,(2.2,2.4,2.8),.014))
city_bond(surface('Mészkő','f1e7d1',.86,texture=('d3c4a5',(1.6,1.6,2.2),.012)),True,course=.13)
city_bond(surface('Várfal','c3b496',.92,texture=('8d7f66',(1.7,1.7,2.),.035)),True,course=.17)
for név,a,b in (('Fa','97683f','664428'), ('Fa világos','c49b64','966e42'), ('Fa sötét','6a4a33','47301f'), ('Donga','b57d47','7f512b'), ('Donga sötét','98643b','6a4224'), ('Bőr','6d452c','4a2e1e'),
                ('Vessző','c39c5e','8d6b3a'), ('Szalma','e0c47c','b8984f')):
    surface(név,a,.8,texture=(b,(5.,5.,1.2),.01))
surface('Vas','33363a',.45,.4)
surface('Bronz','7f8d74',.42,.5,('4c5a48',(4.,4.,3.),.01))
surface('Arany','ecb845',.28,.72)
surface('Ólom','aeb0a6',.5,.25,('85897f',(2.4,2.4,1.2),.008))
surface('Homály','2e2a28',.9)
surface('Keret','f7f3e9',.5)
surface('Arc','dca27c',.6)
surface('Arc barna','c48a63',.6)
for név,a,b in (('piros','c8382f','9c2822'), ('bordó','8c2f3c','6b222d'), ('sárga','efb83c','cc902a'), ('zöld','4f8a4a','3a6a37'), ('fehér','faf5e8','e4d9c2'), ('kék','35578f','263f69'), ('égkék','7fb0cf','5d8fb0'),
                ('rózsa','df8f98','bd6a74'), ('lila','77508c','583a69'), ('barna','7d5638','5c3e28'), ('fekete','2d2a2e','1d1b1f'), ('szürke','8f8d8a','6e6c69')):
    vászon('Ruha '+név,a,b)
    if név in ('piros','bordó','sárga','zöld','fehér','kék','égkék'):
        vászon('Ponyva '+név,a,b,.3)
fénylő('Ablak','ffbd6c','4d5a66',day=0.,evening=.1,dusk=1.,night=1.4,dawn=.28)
fénylő('Üveg','ffc680','5d6d78',day=0.,evening=.03,dusk=.28,night=.36,dawn=.08)
fénylő('Körte','ffce7a','ffe7b8',day=.35,evening=1.5,dusk=6.5,night=8.,dawn=2.)
fénylő('Óralap','fff0c8','f6efdc',day=0.,evening=.15,dusk=1.1,night=1.5,dawn=.4)
lámpák = []                                                     # (name, place, power, radius, colour, target) of the lamps


def dzsámi_köve():
    """Rough pale stone, taken from an older church, with torn courses of brick between."""
    g = bd._Graph(city_bond(surface('Dzsámi köve','ded0b2',.92,texture=('a6957a',(2.8,2.8,3.6),.035)),True,course=.15))
    z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
    csík = g.math('MULTIPLY',g.math('LESS_THAN',g.math('FRACT',g.math('DIVIDE',z,.56)),.24),sáv(g,g.noise(1.9,3.,(1.,1.,2.4)),.36,.5,.86))
    tégla = g.blend(sáv(g,g.noise(8.,2.,(1.,1.,3.)),.35,.65),color('93503b'),color('c47a5b'))
    alap(g,lambda c: g.blend(csík,c,tégla))


def kupola_reze():
    """Green copper in narrow sheets that run up to the top, with streaks of rain."""
    g = bd._Graph(surface('Kupola reze','74b9a3',.46,.3,('4e9180',(1.6,1.6,.7),.008)))
    x, y, z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    varrat = lambda q,szél: g.math('GREATER_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',q),.5)),.5-szél)
    korc = g.math('MAXIMUM',varrat(g.math('MULTIPLY',g.math('ARCTAN2',y,x),32./tau),.07),varrat(g.math('DIVIDE',z,.62),.03))
    csorgás = sáv(g,g.noise(2.6,3.,(1.,1.,.22)),.42,.7,.6)
    alap(g,lambda c: g.blend(g.math('MULTIPLY',korc,.55),g.blend(csorgás,c,color('9fd6c0')),color('3f7a6b')))


def mázas(név, fő, vonal, csomó, közép, rács=.2, meredek=1.):
    """Glazed tiles in a pattern of lozenges, laid by the shader along the eaves of any roof."""
    g = bd._Graph(surface(név,fő,.3,.08,(fő,(9.,9.,9.),.004)))
    at = g.node('NewGeometry')
    n = g.node('SeparateXYZ',at.outputs['True Normal']).outputs
    oldal = g.node('VectorMath',g.node('CombineXYZ',g.math('MULTIPLY',n[1],-1.),n[0],0.).outputs[0],operation='NORMALIZE').outputs[0]
    a = g.math('DIVIDE',g.node('VectorMath',at.outputs['Position'],oldal,operation='DOT_PRODUCT').outputs['Value'],rács)
    b = g.math('DIVIDE',g.node('SeparateXYZ',at.outputs['Position']).outputs[2],rács*meredek)
    i, j = (g.math('FLOORED_MODULO',g.math('FLOOR',g.math(op,a,b)),4.) for op in ('ADD','SUBTRACT'))
    egy, két = (g.math('LESS_THAN',q,.5) for q in (i,j))
    mag = g.math('MULTIPLY',g.math('COMPARE',i,2.,.1),g.math('COMPARE',j,2.,.1))
    c = g.blend(mag,g.blend(sáv(g,g.noise(6.,3.),.3,.7),color(fő),color(bd._shade(fő,1.32))),color(közép))
    c = g.blend(g.math('MAXIMUM',egy,két),c,color(vonal))
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',egy,két),c,color(csomó)))
    return név


def eozin(név, *lépcsők, érdes=.2):
    """The lustre of the Zsolnay works: a metallic glaze whose colour turns with the slope of the surface."""
    g = bd._Graph(surface(név,lépcsők[len(lépcsők)//2][1],érdes,.5))
    lejtés = g.node('VectorMath',g.node('NewGeometry').outputs['Normal'],tuple(xyz(-.42,-.3,.5)),operation='DOT_PRODUCT').outputs['Value']
    t = g.math('ADD',g.math('MULTIPLY_ADD',lejtés,.62,.5),g.math('MULTIPLY',g.math('SUBTRACT',g.noise(2.6,3.),.5),.7))
    g.set(g.bs.inputs['Base Color'],átmenet(g,t,*lépcsők))
    return név


dzsámi_köve()
kupola_reze()
mázas('Mázas tető zöld','2f7d52','e9b93f','f6ead0','a8482f',.135)
mázas('Mázas tető barna','8a4a2a','efd9a0','2f7d52','e2a63a',.13)
eozin('Eozin zöld',(.08,'1c4668'),(.32,'157a62'),(.6,'2f9450'),(.82,'86bb48'),(1.,'e6d06c'))
eozin('Eozin arany',(.1,'6a3a5e'),(.34,'a5552f'),(.56,'d3922f'),(.76,'e9c95a'),(.95,'a9cf7a'))
eozin('Eozin kék',(.1,'3a2f6e'),(.38,'2a63a8'),(.62,'2f9fae'),(.85,'a4d8a2'))


# --- Geometry --------------------------------------------------------------------------------------------------------


class Keret(city_parts):
    """Local axes inside another mesh: u to the right or forward, v away or to the left, w up. k is its scale."""
    def __init__(self, b, x=0., d=0., z=0., fordul=0., k=1.):
        super().__init__()
        self.b, self.at, self.k = b, (x,d,z), k
        self.c, self.s = cos(fordul)*k, sin(fordul)*k

    def pont(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.b.pont(*p) if isinstance(self.b,Keret) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.b.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Terepen(Keret):
    """The same on the square: w counts from the ground below each point, so that things follow the slope."""
    def pont(self, u, v, w=0.):
        x, d = self.at[0]+self.c*u-self.s*v, self.at[1]+self.s*u+self.c*v
        return x, d, lejt(d)+self.at[2]+self.k*w

    def add(self, vs, fs, m):
        self.b.add([self.pont(*p) for p in vs],fs,m)


def gyökér(q):
    while isinstance(q,Keret):
        q = q.b
    return q


def sima(q, tól, hány):
    """Note that these faces of a batch belong to a round form."""
    gyökér(q).__dict__.setdefault('kerek',[]).append((tól,tól+hány))


def kész(q, név, x=0., d=0., z=0., fordul=0.):
    """Hand a finished batch to Blender. Only the forms that were noted as round get round shading."""
    ob = q.draw(név,x,d,z,fordul)
    if ob and getattr(q,'kerek',None):
        jel = np.zeros(len(ob.data.polygons),bool)
        for a,e in q.kerek:
            jel[a:e] = True
        ob.data.polygons.foreach_set('use_smooth',jel.tolist())
    return ob


def egység(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)


def tag(q, út, sugarak, m, n=6, végek=True):
    """A limb or a body round a path. sugarak holds the half width across it and its half height."""
    P = np.array(út,float)
    R = np.array([(r,r) if np.isscalar(r) else r for r in sugarak],float)
    T = egység(np.gradient(P,axis=0))
    oldal = np.array((0.,1.,0.)) if abs(egység(P[-1]-P[0])[1]) < .8 else np.array((1.,0.,0.))
    A = egység(oldal-(T@oldal)[:,None]*T)
    B, a, k = np.cross(T,A), tau*np.arange(n)/n, len(P)
    vs = P[:,None]+A[:,None]*(R[:,:1]*np.cos(a))[...,None]+B[:,None]*(R[:,1:]*np.sin(a))[...,None]
    fs = [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]
    if végek:
        fs += [tuple(reversed(range(n))),tuple(range(k*n-n,k*n))]
    tól = len(gyökér(q).fs)
    q.add([tuple(p) for p in vs.reshape(-1,3).tolist()],fs,m)
    sima(q,tól,(k-1)*n)


def forgatott(q, u, v, profil, m, n=8, rot=0., **más):
    """A turned form with round shading."""
    tól = len(gyökér(q).fs)
    lathe(q,u,v,profil,m,n,rot,**más)
    sima(q,tól,(len(profil)-1)*n)


def gömb(q, c, r, m, n=8, h=None):
    """A ball round c, or an egg h high."""
    h = h or r
    forgatott(q,c[0],c[1],[(c[2]-h,.12*r),(c[2]-.72*h,.7*r),(c[2]-.1*h,r),(c[2]+.5*h,.84*r),(c[2]+.86*h,.5*r),(c[2]+h,.1*r)],m,n)


def gerenda(q, a, b, l, h, m):
    """A straight beam from a to b, l wide and h high."""
    a, b = np.array(a,float), np.array(b,float)
    t = egység(b-a)
    oldal = np.array((0.,1.,0.)) if abs(t[1]) < .8 else np.array((1.,0.,0.))
    A = egység(oldal-(t@oldal)*t)
    B = np.cross(t,A)
    q.add([tuple((p+A*i*l/2+B*j*h/2).tolist()) for p in (a,b) for i,j in ((1,-1),(1,1),(-1,1),(-1,-1))],
          [(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]+[(3,2,1,0),(4,5,6,7)],m)


def tábla(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y. (u, z) is the middle of its lower edge."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def oldalak(q, w, l):
    """The four sides of a house w wide and l deep, each with its own axes: front, right, back and left."""
    return [(Keret(q,*p,0.,a),b) for p,a,b in (((0.,-l/2),0.,w), ((w/2,0.),pi/2,l), ((0.,l/2),pi,w), ((-w/2,0.),-pi/2,l))]


def ív(u, z, w, h, n=6, forma='kerek'):
    """Outline of an opening, counterclockwise from its lower left. forma: a round, a pointed or an ogee head ('szamár', the donkey's back)."""
    r = w/2
    if forma == 'szamár':
        fél = [(1.,0.),(.97,.3),(.85,.58),(.63,.82),(.36,1.),(.15,1.2),(0.,1.5)]
        felül = [(r*a,r*b) for a,b in fél]+[(-r*a,r*b) for a,b in fél[-2::-1]]
        mag = 1.5*r
    elif forma == 'csúcs':
        felül = [((w*cos((1-abs(t))*pi/3)-r)*(-1 if t > 0 else 1),w*sin((1-abs(t))*pi/3)) for t in [i/n*2-1 for i in range(n+1)]]
        mag = w*sin(pi/3)
    else:
        felül, mag = [(r*cos(pi*i/n),r*sin(pi*i/n)) for i in range(n+1)], r
    return [(u-r,z),(u+r,z)]+[(u+a,z+h-mag+b) for a,b in felül]


def lap(f, pts, y, m):
    f.face([(a,y,b) for a,b in pts],m)


def szegély(f, pts, t, y, m, mély=.0, nyitott=True):
    """A moulding t wide round an outline, y in front of the wall and mély behind it. nyitott leaves out the sill."""
    pts = [p for i,p in enumerate(pts) if i == 0 or hypot(p[0]-pts[i-1][0],p[1]-pts[i-1][1]) > 1e-6]
    if hypot(pts[0][0]-pts[-1][0],pts[0][1]-pts[-1][1]) < 1e-6:
        pts = pts[:-1]
    n, ki = len(pts), []
    for i,(a,b) in enumerate(pts):
        (p,q), (r,s) = pts[i-1], pts[(i+1)%n]
        e, g = hypot(a-p,b-q), hypot(r-a,s-b)
        nx, nz = (b-q)/e+(s-b)/g, -(a-p)/e-(r-a)/g
        m2 = nx*nx+nz*nz
        ki.append((a+2*t*nx/max(m2,.9),b+2*t*nz/max(m2,.9)))
    if nyitott:
        ki[0], ki[1] = (ki[0][0],pts[0][1]), (ki[1][0],pts[1][1])
    for i in range(1 if nyitott else 0,n):
        j = (i+1)%n
        A, B, C_, D_ = pts[i], pts[j], ki[j], ki[i]
        f.add([(*A[:1],-y,A[1]),(*B[:1],-y,B[1]),(*C_[:1],-y,C_[1]),(*D_[:1],-y,D_[1]),(A[0],mély,A[1]),(B[0],mély,B[1]),(C_[0],mély,C_[1]),(D_[0],mély,D_[1])],
              [(3,2,1,0),(0,1,5,4),(2,3,7,6)],m)


def simít(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def zaj(x, y, mag, oktáv=3):
    return bd._fractal(np.asarray(x,float),np.asarray(y,float),mag,oktáv)


def nyeregtető(q, w, l, z, h, m, eresz=.1, vastag=.05, orom=None, vég=None):
    """A gabled roof with its ridge along u, on a house w wide and l deep. orom is the wall of the two gables, vég how far the roof goes past them."""
    s, e = h/(l/2), eresz if vég is None else vég
    for b in (-1,1):
        f = [(-w/2-e,b*(l/2+eresz),z-eresz*s),(w/2+e,b*(l/2+eresz),z-eresz*s),(w/2+e,0,z+h),(-w/2-e,0,z+h)]
        g = [(a,y,c+vastag) for a,y,c in f]
        q.add(f+g,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(3,0,4,7)] if b < 0 else [(7,6,5,4),(4,5,1,0),(5,6,2,1),(7,4,0,3)],m)
    if orom:
        for a in (-1,1):
            f = [(a*w/2,-l/2,z),(a*w/2,l/2,z),(a*w/2,0,z+h)]
            q.face(f if a > 0 else f[::-1],orom)


def kontytető(q, w, l, z, h, m, eresz=.1, u=0., v=0.):
    """A hipped roof with its ridge along the longer side."""
    a, b = w/2+eresz, l/2+eresz
    r, s = (max(.03,a-.8*b),.0) if w >= l else (.0,max(.03,b-.8*a))
    d = [(-a,-b),(a,-b),(a,b),(-a,b)]
    g = [(-r,-s),(r,-s),(r,s),(-r,s)]
    q.add([(u+x,v+y,z) for x,y in d]+[(u+x,v+y,z+h) for x,y in g],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)

# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Gázi Kászim pasa dzsámija')
MECSET, MEKKA, TERASZ = (4.2,2.55), radians(36.), .2            # its middle, its turn towards the south-east, the level of its terrace
TAN = sqrt(2.)-1.


def sarkos(a, b, c):
    """A rectangle 2a wide and 2b deep with cut corners, counterclockwise from its front left."""
    return [(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]


def félhold(q, z, r, m):
    """A crescent that opens upwards, with a cross between its horns."""
    n, y = 14, .03
    pár = []
    for i in range(n+1):
        t = -2.35+4.7*i/n
        w = .34*r*cos(t/2.35*pi/2)+.02*r
        pár.append(((r*sin(t),z-r*cos(t)),((r-w)*sin(t),z-(r-w)*cos(t))))
    for (A,B),(D_,E) in zip(pár,pár[1:]):
        q.add([(p[0],s*y,p[1]) for s in (-1,1) for p in (A,D_,E,B)],[(0,1,2,3),(7,6,5,4),(4,5,1,0),(3,2,6,7)],m)
    q.block(0,0,z+.42*r,.13*r,2*y,2.*r,m)
    q.block(0,0,z+.72*r,.86*r,2*y+.008,.14*r,m)


def dzsámi():
    """A cube of rough stone, an eight-sided drum and one large copper dome. Two rows of windows under ogee arches."""
    b = city_parts()
    q = Keret(b)
    a, h, m, kő = 6., 3.8, 'Dzsámi köve', 'Kő világos'
    q.block(0,0,h/2-.1,a,a,h+.2,m)
    q.block(0,0,.13,a+.16,a+.16,.3,'Lábazat')
    q.block(0,0,h-.03,a+.1,a+.1,.08,kő)
    q.block(0,0,h+.07,a+.24,a+.24,.12,kő)
    for i,(f,s) in enumerate(oldalak(q,a,a)):
        if i in (1,2):
            continue
        for j in range(38):                                     # a course of bricks set on edge below the cornice
            f.block(((j+.5)/38-.5)*s,-.03,h-.13,.075,.06,.1,'Tégla')
        for u in (-1.78,0.,1.78):                               # above: three slender windows
            p = ív(u,2.2,.66,1.24,forma='szamár')
            lap(f,p,-.012,'Ablak')
            szegély(f,p,.085,.09,kő,nyitott=False)
            f.block(u,-.025,2.7,.035,.03,1.02,kő)
            for z in (2.46,2.74,3.02):
                f.block(u,-.022,z,.62,.024,.022,kő)
        for u in (-1.78,1.78):                                  # below: a square window under a blind arch
            p = ív(u,.52,1.16,1.52,forma='szamár')
            lap(f,p,-.01,'Vakolat krém')
            szegély(f,p,.1,.1,kő,nyitott=False)
            f.block(u,-.03,1.32,.98,.06,.09,kő)
            tábla(f,u,-.022,.6,.84,.68,'Üveg')
            for k in range(1,5):
                f.block(u-.42+.84*k/5,-.035,.94,.02,.02,.68,'Vas')
            for z in (.79,1.02):
                f.block(u,-.04,z,.84,.018,.02,'Vas')
        if i == 3:                                              # the door, up three steps, on the side of the town
            p = ív(0.,.3,.98,1.62,forma='szamár')
            lap(f,p,-.012,'Fa sötét')
            szegély(f,p,.14,.16,kő)
            f.block(0,-.03,1.42,.98,.05,.07,kő)
            for k in (-1,1):
                f.block(k*.235,-.035,.84,.43,.04,1.04,'Fa')
            for k in range(3):
                f.block(0,-.2-.16*(2-k)/1.,.05+.1*k,1.5,.2+.32*(2-k)/1.,.1,'Kő világos')
        else:                                                   # a blind arch marks the place of the prayer niche
            p = ív(0.,.62,.8,1.4,forma='szamár')
            lap(f,p,-.01,'Vakolat krém')
            szegély(f,p,.09,.1,kő,nyitott=False)
            tábla(f,0.,-.02,.9,.16,.56,'Homály')
    A, H = 2.62, 5.12
    kör = lambda z,r: [(u,v,z) for u,v in sarkos(r,r,r*(1.-TAN))]
    rings(q,[[(u,v,h+.13) for u,v in sarkos(a/2+.1,a/2+.1,.03)],kör(h+.42,A+.05)],'Kupola reze')
    rings(q,[kör(h,A),kör(H,A)],m)
    for i in range(8):
        t = i*pi/4
        f = Keret(q,A*sin(t),-A*cos(t),0.,t)
        p = ív(0.,h+.52,.42,.7,forma='szamár')
        lap(f,p,-.01,'Ablak' if i%2 == 0 else 'Vakolat krém')
        szegély(f,p,.06,.06,kő,nyitott=False)
        for k in (-1,1):
            f.block(k*(A*TAN-.07),-.02,(h+.42+H)/2,.13,.06,H-h-.42,kő)
    rings(q,[kör(H-.02,A+.1),kör(H+.05,A+.1)],kő)
    rings(q,[kör(H+.05,A+.18),kör(H+.14,A+.18)],kő)
    z0, R, mag = H+.14, 2.62, 2.2
    forgatott(q,0,0,[(z0,R+.1),(z0+.05,R+.1),(z0+.06,R)]+[(z0+.06+mag*sin(t),R*cos(t)) for t in (.14,.29,.45,.62,.8,.98,1.16,1.34,1.47)],'Kupola reze',44,pi/44)
    z = z0+mag+.03
    forgatott(q,0,0,[(z,.26),(z+.06,.26),(z+.1,.09),(z+.2,.06),(z+.3,.17),(z+.42,.17),(z+.5,.05),(z+.62,.035),(z+.7,.09),(z+.78,.03)],'Arany',10)
    félhold(Keret(q,0,0,0.,-MEKKA+.12),z+1.06,.27,'Arany')
    return b


def terasz():
    """The paved terrace of the mosque with two steps."""
    b = city_parts()
    q = Keret(b,*MECSET,0.,MEKKA)
    for w,z in ((8.1,.07),(7.6,.14),(7.1,TERASZ)):
        q.block(0,0,z/2-.15,w,w,z+.3,'Kő világos')
    kész(b,'Dzsámi • terasz')


kész(dzsámi(),'Gázi Kászim pasa dzsámija',*MECSET,TERASZ-.01,MEKKA)
terasz()
szabad.reserve(*MECSET,8.4,8.4,MEKKA,fixed=True)

# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Székesegyház')
DÓM, DÓMFORDUL = (-6.12,11.6), -.32


def székesegyház():
    """Saints Peter and Paul: a long basilica with a square tower at each corner, blind arches along its side and three round apses in the east."""
    b = city_parts()
    q = Keret(b)
    m, L, W, h = 'Mészkő', 6.1, 2., 1.5
    for i in range(2):
        q.block(0,-.12,.03+.06*i,L+1.3-.3*i,W+1.6-.3*i,.16,'Kő világos')
    q.block(0,0,h/2,L,W,h,m)
    q.block(0,0,h+.03,L+.08,W+.1,.08,'Kő világos')
    q.block(0,0,h+.14,L-.02,W-.02,.16,m)
    q.block(.1,0,h+.3,L-.9,W*.5,.6,m)                           # the raised nave
    nyeregtető(Keret(q,.1,0),L-.9,W*.5,h+.6,.3,'Ólom',.05,.04,m)
    f = Keret(q,0,-W/2)
    n = 11
    for j in range(n):
        u = ((j+.5)/n-.5)*(L-1.75)-.08
        p = ív(u,.34,.26,.98)
        szegély(f,p,.045,.05,'Kő világos',nyitott=False)
        lap(f,p,-.01,'Vakolat krém' if j%2 else 'Üveg')
    for j in range(n+1):
        u = (j/n-.5)*(L-1.75)-.08
        f.block(u,-.035,h/2+.06,.07,.09,h-.1,m)
    for j in range(12):                                         # the twelve apostles on the parapet
        u = ((j+.5)/12-.5)*(L-1.8)-.08
        lathe(f,u,.02,[(h+.08,.07),(h+.14,.045),(h+.3,.055),(h+.42,.03),(h+.45,.035),(h+.52,.015)],'Szobor',5)
    p = ív(-.55,.1,.46,.86)                                     # the gate towards the square
    f.block(-.55,-.12,.56,.86,.2,.98,m)
    lap(Keret(f,0,-.22),p,-.008,'Bronz')
    szegély(Keret(f,0,-.22),p,.07,.05,'Kő világos')
    polygon(f,[(-1.02,1.05),(-.08,1.05),(-.55,1.34)],-.24,.22,m)
    for v,r,hh in ((0.,.52,1.3),(-.68,.3,.95),(.68,.3,.95)):    # the choir
        forgatott(q,L/2-.02,v,[(0.,r),(hh,r)],m,12)
        lathe(q,L/2-.02,v,[(hh,r+.05),(hh+.05,r+.05),(hh+.36,.03)],'Ólom',12)
        for i in range(5):
            t = -1.2+.6*i
            g = Keret(q,L/2-.02+r*cos(t),v+r*sin(t),0.,t+pi/2)
            lap(g,ív(0.,.4*hh,.13*r/.4,.4*hh,4),-.006 if r > .4 else .0,'Üveg')
    a, H = .84, 4.4
    for x in (-L/2+.3,L/2-.52):
        for y in (-1,1):
            t = Keret(q,x,y*(W/2-.02))
            t.block(0,0,H/2,a,a,H,m)
            for k in range(1,7):
                t.block(0,0,k*H/6,a+.09,a+.09,.055,'Kő világos')
            for i,(g,s) in enumerate(oldalak(t,a,a)):
                if i == 2:
                    continue
                for k in (-1,1):
                    g.block(k*(a/2-.05),-.012,H/2,.1,.04,H,m)
                for k in range(6):
                    z, db = k*H/6, (1,1,1,2,3,3)[k]
                    for j in range(db):
                        w, u = (.12,.13,.13,.17,.155,.155)[k], (j-(db-1)/2)*.195
                        lap(g,ív(u,z+.18,w,.42 if k > 2 else .34,5),-.008,'Homály' if k > 2 else 'Üveg')
                    if db > 1:
                        g.block(0,-.02,z+.16,.62,.05,.035,'Kő világos')
            t.block(0,0,H+.05,a+.16,a+.16,.09,'Kő világos')
            lathe(t,0,0,[(H+.09,.7071*(a+.1)),(H+1.02,.02)],'Ólom',4,pi/4)
            gömb(t,(0,0,H+1.03),.05,'Arany',6)
            t.block(0,0,H+1.2,.025,.025,.28,'Arany')
            t.block(0,0,H+1.23,.14,.026,.025,'Arany')
    return b


bd.put(székesegyház(),'Szent Péter és Szent Pál székesegyház',*DÓM,0.,DÓMFORDUL,haze=.04,flood=.34)
szabad.reserve(DÓM[0],DÓM[1],8.2,4.4,DÓMFORDUL,fixed=True)

# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Vármegyeháza')
PALOTA = (-.75,6.3)


def ablak(f, u, z, w, h, keret='Keret', üveg=None, osztott=True, párkány=True, szemöldök=None):
    """A window with its surround, a pane, bars and a sill. (u, z) is the middle of its lower edge."""
    f.block(u,-.012,z+h/2,w+.09,.05,h+.09,keret)
    tábla(f,u,-.04,z,w,h,üveg or kocka.choice(('Üveg','Üveg','Ablak')))
    if osztott:
        f.block(u,-.046,z+h/2,.024,.02,h,keret)
        f.block(u,-.045,z+.63*h,w,.018,.022,keret)
    if párkány:
        f.block(u,-.04,z-.05,w+.13,.1,.035,keret)
    if szemöldök == 'orom':
        polygon(f,[(u-w/2-.09,z+h+.07),(u+w/2+.09,z+h+.07),(u,z+h+.07+.3*w)],-.08,.08,keret)
    elif szemöldök:
        f.block(u,-.05,z+h+.085,w+.18,.1,.045,keret)


def megyeháza():
    """The county hall: yellow plaster, a gabled front bay, corner turrets and a steep roof of glazed tiles in green, gold and brown."""
    b = city_parts()
    q = Keret(b)
    w, l, h, m = 5.4, 3., 2.5, 'Vakolat palota'
    q.block(0,0,h/2-.1,w,l,h+.2,m)
    q.block(0,0,.12,w+.08,l+.08,.34,'Kő')
    for z,o,v in ((.92,.07,.06),(h-.06,.12,.07),(h+.03,.26,.09)):
        q.block(0,0,z,w+o,l+o,v,'Keret')
    for i,(f,s) in enumerate(oldalak(q,w,l)):
        if i in (1,2):
            continue
        n = 9 if i == 0 else 5
        for j in range(n):
            u = ((j+.5)/n-.5)*s*.97
            if i == 0 and abs(j-4) < 2:
                continue
            for z,hh,sz in ((.32,.42,None),(1.06,.56,'orom'),(1.86,.42,'egyenes')):
                ablak(f,u,z,.28,hh,szemöldök=sz)
        for j in range(n+1):
            f.block((j/n-.5)*s*.97,-.02,1.68,.08,.06,1.44,'Keret')
    f = Keret(q,0,-l/2-.16)                                     # the front bay with its curved gable
    f.block(0,.08,(h+.1)/2,1.86,.32,h+.1,m)
    oromzat = [(-.93,h+.05),(.93,h+.05),(.93,h+.3),(.72,h+.42),(.6,h+.72),(.3,h+.86),(.0,h+1.12),(-.3,h+.86),(-.6,h+.72),(-.72,h+.42),(-.93,h+.3)]
    polygon(f,oromzat,-.09,.2,m)
    szegély(Keret(f,0,-.09),oromzat,.05,.04,'Keret',nyitott=False)
    lap(Keret(f,0,-.09),ív(0.,h+.3,.44,.52),-.014,'Mázas tető barna')
    szegély(Keret(f,0,-.09),ív(0.,h+.3,.44,.52),.04,.04,'Keret',nyitott=False)
    for u in (-.58,0.,.58):
        p = ív(u,1.04,.36,.72)
        lap(Keret(f,0,-.08),p,-.014,'Ablak')
        szegély(Keret(f,0,-.08),p,.045,.05,'Keret',nyitott=False)
        ablak(Keret(f,0,-.08),u,1.92,.28,.4)
    p = ív(0.,.04,.62,.8)
    lap(Keret(f,0,-.08),p,-.014,'Fa sötét')
    szegély(Keret(f,0,-.08),p,.08,.08,'Kő világos')
    f.block(0,-.24,.98,1.3,.34,.07,'Kő világos')                # the balcony over the door
    for j in range(9):
        f.vertical(-.6+.15*j,-.38,1.01,1.2,.016,'Vas',n=4)
    f.tube((-.62,-.38,1.21),(.62,-.38,1.21),.02,'Vas',n=4)
    a, c = w/2+.1, l/2+.1
    teteje = [(z,(a-t,c-t)) for z,t in ((h+.08,0.),(h+1.2,.68),(h+1.24,.68),(h+1.52,1.24))]
    for i in (0,2):                                             # a steep glazed skirt and a flat hip above it
        (z0,(p,r)), (z1,(s,t)) = teteje[i], teteje[i+1]
        rings(q,[[(-p,-r,z0),(p,-r,z0),(p,r,z0),(-p,r,z0)],[(-s,-t,z1),(s,-t,z1),(s,t,z1),(-s,t,z1)]],'Mázas tető zöld' if i == 0 else 'Ólom',caps=i > 0)
    q.block(0,0,h+1.22,2*(a-.68)+.08,2*(c-.68)+.08,.06,'Keret')
    for k in range(7):
        u = -2.+4.*k/6
        gömb(q,(u,-c+.72,h+1.34),.06,'Eozin zöld',6,.1)
    for u in (-1.75,1.75):                                      # dormers
        g = Keret(q,u,-l/2+.12,h+.12)
        g.block(0,.1,.26,.44,.5,.52,'Keret')
        nyeregtető(Keret(g,0,.12,0,pi/2),.6,.44,.52,.24,'Mázas tető barna',.05,.03,'Keret')
        tábla(g,0,-.165,.1,.24,.36,'Ablak')
    for s in (-1,1):                                            # the turrets
        t = Keret(q,s*(w/2-.02),-l/2+.02)
        lathe(t,0,0,[(.95,.1),(1.2,.34),(h+.6,.34)],m,8,pi/8)
        for z in (h+.02,h+.56):
            lathe(t,0,0,[(z,.41),(z+.08,.41)],'Keret',8,pi/8)
        for i in range(8):
            g = Keret(t,.314*sin(i*pi/4),-.314*cos(i*pi/4),0.,i*pi/4)
            tábla(g,0,-.006,h+.16,.13,.32,'Üveg')
            if i in (0,1,7):
                tábla(g,0,-.006,1.4,.14,.5,'Üveg')
        lathe(t,0,0,[(h+.64,.42),(h+.78,.36),(h+1.1,.2),(h+1.55,.05),(h+1.62,.02)],'Mázas tető barna',8,pi/8)
        gömb(t,(0,0,h+1.66),.055,'Arany',6)
        t.vertical(0,0,h+1.66,h+1.95,.012,'Arany',n=4)
    return b


kész(megyeháza(),'Vármegyeháza',*PALOTA,-.02,.1)
szabad.reserve(*PALOTA,6.2,4.,.1,fixed=True)

# ---------------------------------------------------------------------------------------------------------------------
group('08  •  Széchenyi tér')
KÚT = (-3.6,-17.5)                                              # the fountain


def mélység(d):
    """Real metres from the mosque to the depth d."""
    d = np.asarray(d,float)
    return np.where(d < 0.,-np.log(np.maximum(.27-.0118*d,.05)/.27)/.0118,-np.log(np.maximum(.27-.0088*d,.12)/.27)/.0088)


def alaprajz(x, d):
    """The place of a point on the real plan of the square: metres to the right of its middle line, metres towards the mosque."""
    return (np.asarray(x)-3.2-.107*np.asarray(d))/np.where(np.asarray(d) < 0.,.27-.0118*np.asarray(d),np.maximum(.14,.27-.0088*np.asarray(d))),mélység(d)


def határ(x):
    """The town of the kit begins behind this line."""
    return float(np.interp(x,(-40.,-21.,-15.,-13.6,-10.6,-3.4,-2.7,7.4,9.,12.,24.,40.),(8.,8.,10.,11.6,14.8,14.2,9.2,8.8,8.4,13.6,13.8,12.)))


def tér_köve():
    """Pale slabs in rows, a wide net of darker bands and rings round the fountain. The shader works on the real plan, so the slabs shrink with distance."""
    g = bd._Graph(surface('Tér köve','dccfb6',.84,texture=('c2b194',(1.1,1.1,1.1),.008)))
    X, Y = (g.node('Attribute',attribute_name=n).outputs['Fac'] for n in ('Rajz X','Rajz Y'))
    sor = g.math('FLOOR',g.math('DIVIDE',Y,.82))
    eltolás = g.node('TexWhiteNoise',sor,noise_dimensions='1D').outputs['Value']
    oszlop = g.math('ADD',g.math('DIVIDE',X,1.5),eltolás)
    hely = g.node('CombineXYZ',g.math('FLOOR',oszlop),sor,0.).outputs[0]
    árnyalat = g.node('TexWhiteNoise',hely,noise_dimensions='2D').outputs['Value']
    szél = lambda q,w: g.math('GREATER_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',q),.5)),.5-w)
    fuga = g.math('MAXIMUM',szél(oszlop,.016),szél(g.math('DIVIDE',Y,.82),.03))
    kő = átmenet(g,árnyalat,(.0,'b9a88b'),(.3,'cbbca0'),(.62,'d8ccb3'),(.86,'cdb797'),(1.,'bfa88b'))
    csík = lambda q,osztás,w: g.math('LESS_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',q,osztás)),.5)),w/osztás)
    X0, Y0 = (float(v) for v in alaprajz(*KÚT))
    a, b = g.math('SUBTRACT',X,X0), g.math('SUBTRACT',Y,Y0)
    r = g.math('SQRT',g.math('ADD',g.math('MULTIPLY',a,a),g.math('MULTIPLY',b,b)))
    kinn = g.math('GREATER_THAN',r,13.)
    háló = g.math('MULTIPLY',kinn,g.math('MAXIMUM',csík(X,9.,.36),csík(Y,9.,.36)))
    gyűrű = lambda c,w: g.math('LESS_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',r,c)),w)
    sugár = g.math('MULTIPLY',g.math('MULTIPLY',g.math('LESS_THAN',r,12.7),g.math('GREATER_THAN',r,8.6)),
                   g.math('LESS_THAN',g.math('FRACT',g.math('MULTIPLY',g.math('ARCTAN2',b,a),24./tau)),.5))
    c = g.blend(g.math('MULTIPLY',háló,.36),kő,color('b0937a'))
    c = g.blend(g.math('MULTIPLY',sugár,.4),c,color('c39a78'))
    c = g.blend(g.math('MULTIPLY',g.math('MAXIMUM',gyűrű(12.9,.34),gyűrű(8.3,.34)),.75),c,color('9a6a52'))
    c = g.blend(g.math('MULTIPLY',fuga,.5),c,color('8d7d68'))
    kopás = sáv(g,g.noise(.35,4.),.36,.68,.34)
    g.set(g.bs.inputs['Base Color'],g.blend(kopás,c,g.blend(1.,c,color('d9cbb8'),'MULTIPLY')))


tér_köve()


def tér():
    """The square and the streets round it, up to the first houses of the town."""
    xs = np.arange(-38.,38.1,.8)
    ds = np.concatenate([np.arange(-70.,-46.,1.),np.arange(-46.,-3.,.72),np.linspace(-3.,21.5,31)])
    X, D = np.meshgrid(xs,ds,indexing='ij')
    jó = (np.abs(X) < np.vectorize(lens.reach)(D)+3.5)&(D < np.vectorize(határ)(X)+5.)
    jó = jó[1:,1:]|jó[:-1,1:]|jó[1:,:-1]|jó[:-1,:-1]
    n = X.shape[1]
    i, j = np.nonzero(jó)
    kell, vissza = np.unique(np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1),return_inverse=True)
    t = np.clip((D-np.vectorize(határ)(X)-.1)/.8,0.,1.)
    Z = np.vectorize(lejt)(D)-.13*t*t*(3.-2.*t)                 # it slips under the streets of the town
    ob = mesh('Open forum',[xyz(*p) for p in np.stack((X.ravel()[kell],D.ravel()[kell],Z.ravel()[kell]),1).tolist()],vissza.reshape(-1,4).tolist(),'Tér köve',True)
    for név,v in zip(('Rajz X','Rajz Y'),alaprajz(X,D)):
        ob.data.attributes.new(name=név,type='FLOAT',domain='POINT').data.foreach_set('value',v.astype(np.float32).ravel()[kell])


tér()

# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Város a Mecsek alján')
város = bd.City('Belváros',1009,near=14.,far=84.,top=FELSŐ,level=-.03,turn=.31,shrink=.42,cell=(9.,7.4),storey=.5,pitch=.36,haze=(.03,.3),start=8.,paint=70.)
város.where = None


def városrész(x, d):
    u, r = x*lens.scale(d,város.base(d)), város.rng.random()
    if d < 34.:
        return 'old' if r < .86 else 'park' if r < .93 else 'quarter'
    if d < 52.:
        return 'old' if r < .42 else 'villas' if r < .74 else 'park' if r < .88 else 'copse'
    return 'villas' if r < .5 else 'copse' if r < .86 else 'park'


def állít(b, név, u, top, fordul, k=1., haze=None, flood=.34, clear=.3):
    x, d = város.spot(u,top)
    város.put(b,x,d,fordul,name=név,haze=haze,flood=flood,clear=clear,scale=k)
    return x, d


def tornyok():
    """Churches between the roofs. Only their caps tell them apart from here."""
    for név,u,top,h,k in (('Templom északon',-2.35,.4985,4.6,dict(wall='f6e3b4',head='onion',cap='6fae98')), ('Irgalmasok temploma',2.05,.5035,4.4,dict(wall='f4ead6',head='onion',cap='7a5a48')),
                          ('Ágoston tér temploma',12.9,.4955,4.8,dict(wall='f0cf96',head='onion',cap='6fae98')), ('Ferencesek temploma',-15.2,.504,4.6,dict(wall='f3ddb0',head='onion',cap='5f8f80')),
                          ('Külvárosi templom',18.6,.4855,4.6,dict(wall='f7efe0',head='needle',cap='7c4a3c')), ('Templom a domboldalon',-11.2,.4835,4.4,dict(wall='f7efe0',head='onion',cap='8a4b3a'))):
        állít(bd.church(h,1,roof='b0533c',clock=True,storeys=2,**k),név,u,top,.35 if u < 5. else -.4,.92)


tornyok()


def mázas_ház(w, l, h, tető, fal):
    """A town palace with a roof of patterned tiles."""
    b = city_parts()
    q = Keret(b)
    q.block(0,0,h/2-.2,w,l,h+.4,'Vakolat '+fal)
    q.block(0,0,h,w+.12,l+.12,.08,'Keret')
    for f,s in oldalak(q,w,l):
        n = max(2,round(s/.42))
        for j in range(n):
            for k in range(int(h/.55)):
                u, z = ((j+.5)/n-.5)*(s-.1),.14+.56*k
                tábla(f,u,-.01,z-.03,.24,.38,'Keret')
                tábla(f,u,-.018,z,.17,.31,'Üveg' if kocka.random() < .6 else 'Ablak')
    kontytető(q,w,l,h+.04,.42*min(w,l),tető,.07)
    return b


for név,u,top,w,l,h,tető,fal,fok in (('Mázas tetejű palota',-12.6,.528,2.6,1.7,1.7,'Mázas tető zöld','okker',.5), ('Mázas tetejű ház',11.7,.512,2.2,1.5,1.7,'Mázas tető barna','krém',-.35),
                                      ('Mázas tetejű sarokház',-1.1,.5015,2.1,1.4,1.5,'Mázas tető barna','sárga',.25), ('Mázas tetejű iskola',-18.2,.511,2.4,1.5,1.6,'Mázas tető barna','rózsa',.35)):
    állít(mázas_ház(w,l,h,tető,fal),név,u,top,fok,flood=.0,haze=.06)
város.fill(városrész,walls=('f0cb74','ecb6a4','f4e6c6','f8f2e4','e3b06a','c3d2ac','f1d9a8','dcd3c2'),roofs=('b5513a','a24630','c35f47','8f4b3a','ab5a40'),old=('gable','gabled','gable','gable'),roof=('gable','hip'),
           rise=.4,where=lambda x,d: d > határ(x),fit=True,apron=.4,lamps=4,lit=.32,glow=.6,leafy=.95,cypress=.2,paving='b5a894',lawn='86a356',crops=('8aa650','a9b962','7d9a4a'))
város.stats()

# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Mecsek')


def rajta(r, u, t, elé=.12):
    """A point on a painted range between its grid points, slightly in front of it. t runs from the crest (0) to the foot (1)."""
    i, j = np.interp(u,r.us,np.arange(len(r.us))), min(r.rows,max(0.,t*r.rows))
    a, b = min(int(i),len(r.us)-2), min(int(j),r.rows-1)
    p, q = i-a, j-b
    P = r.points
    x, d, z = (1-p)*((1-q)*P[a,b]+q*P[a,b+1])+p*((1-q)*P[a+1,b]+q*P[a+1,b+1])
    return float(x),float(d)-elé,float(z)


HEGYEK = {}


def hegyek():
    """From the back: a last faint ridge, the rounded Zengő on the right, the plateau of the Jakab-hegy on the left, the Misina and the slope of the Tettye above the town."""
    HEGYEK['Távoli'] = bd.hills('Távoli gerinc',[(-34,1.3),(-26,1.6),(-19,1.5),(-15,1.75),(-10,1.6),(-7.2,1.75),(-5.4,1.98),(-3.6,1.7),(0,1.3),(3,1.8),(4.6,2.),(6.2,1.8),(9.5,1.6),(11.6,1.9),(13.4,2.),(16,1.7),(20,1.95),(25,1.6),(34,1.8)],
                                d=210.,foot=.4475,haze=.56,seed=5,woods=('4f7f8a','6f9a96'),canopy=.0,sky=.18,detail=.5)
    HEGYEK['Zengő'] = bd.hills('Zengő',[(-34,.2),(0,.3),(3.2,.9),(4.8,1.4),(6.2,2.05),(7.2,2.42),(7.9,2.5),(8.6,2.42),(9.6,2.05),(11.2,1.5),(13,1.35),(16,1.72),(19,1.8),(23,1.4),(28,1.2),(34,1.3)],
                               d=190.,foot=.446,haze=.43,seed=17,woods=('356a62','5f8d78'),canopy=.03,sky=.12,detail=.6)
    HEGYEK['Jakab'] = bd.hills('Jakab-hegy',[(-34,1.),(-28,1.4),(-23,1.8),(-19,1.95),(-14.6,1.9),(-11.,1.98),(-8.2,1.95),(-7.2,1.8),(-5.8,1.3),(-3,.9),(0,.5),(12,.4),(34,.4)],
                               d=180.,foot=.447,haze=.34,seed=23,woods=('2f6650','5b8f64'),canopy=.05,sky=.1,detail=.65)
    HEGYEK['Misina'] = bd.hills('Misina',[(-34,1.4),(-27,1.2),(-21,1.1),(-16,1.25),(-12,1.1),(-8.8,1.22),(-6.4,1.42),(-4.,1.8),(-2.,2.06),(-.6,2.12),(1.4,1.98),(3.6,1.72),(5.6,1.36),(8.,1.1),(11,1.22),(14,1.45),(18,1.32),(23,1.2),(28,1.42),(34,1.3)],
                                d=150.,foot=.4475,haze=.18,seed=31,woods=('2c6238','7fa94a'),canopy=.15,detail=.95,mist=.1)
    HEGYEK['Tettye'] = bd.hills('Tettye',[(-34,1.4),(-28,1.1),(-23,1.3),(-18,1.),(-13.4,1.2),(-9.4,1.02),(-6,1.24),(-2.6,1.1),(1.4,1.2),(4.4,1.34),(6.6,1.56),(8.2,1.66),(9.8,1.5),(11.4,1.5),(12.6,1.72),(14.4,1.4),(18,1.2),(23,1.4),(28,1.1),(34,1.3)],
                                d=118.,foot=.4655,haze=.09,seed=44,woods=('86aa4e','bccb6e'),canopy=.0,detail=.75,mist=.05,rugged=.3)


hegyek()


def tévétorony():
    """The slim concrete needle on the highest point of the ridge, with one round widening and a red and white mast."""
    x, d, z = HEGYEK['Misina'].crest(-1.)
    k = lens.scale(d,z)
    top = lens.at(-1.,.3575,d)[1]
    bd.put(bd.tv_tower(top-z+.1,tone='c9c3b8',pods=1,pod=.41,wide=1.7,mast='c4402f'),'Misina • tévétorony',x,d,z-.1,0.,haze=.05,flood=.3,paint=True)
    print('TORONY',round(top-z,2),'m, skála',round(k,3),flush=True)


tévétorony()

# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Házak a tér körül')
FALAK = ('sárga','rózsa','krém','fehér','okker','barack','zöld','szürke')
TETŐK = ('Cserép','Cserép régi','Cserép világos','Cserép barna')
BAL, JOBB = -27., 22.5                                          # the two long sides of the square, in real metres from its middle line


def irány(X, d=-10.):
    """Bearing of a line that runs along the square at X real metres from its middle."""
    return atan2(1.,.107-.0118*X) if d < 0. else atan2(1.,.107-.0088*X)


def kémény(q, u, v, z, m='Tégla'):
    q.block(u,v,z,.26,.34,.9,m)
    q.block(u,v,z+.47,.34,.42,.08,'Kő világos')


def tetőablak(q, u, z, tető, fal):
    """A dormer in the front slope. z is the height of its sill, its front stands in v = 0."""
    q.block(u,.26,z+.2,.44,.56,.44,fal)
    nyeregtető(Keret(q,u,.3,0.,pi/2),.66,.5,z+.42,.2,tető,.05,.03,fal)
    ablak(q,u,z+.04,.24,.32,párkány=False)


def napellenző(q, u, w, z, mély, szín, n=6):
    """A striped awning over a window, w wide. z is the height of its upper edge."""
    for i in range(n):
        a, c = u-w/2+w*i/n, u-w/2+w*(i+1)/n
        m = 'Ponyva '+(szín if i%2 == 0 else 'fehér' if szín != 'fehér' else 'sárga')
        q.add([(a,-.05,z),(c,-.05,z),(c,-mély,z-.27),(a,-mély,z-.27),(c,-mély,z-.38),(a,-mély,z-.38)],[(0,3,2,1),(3,5,4,2),(0,1,2,3),(2,4,5,3)],m)


LUGASOK = []                                                    # beams that carry vines, as (points, thickness)


def loggia(q, w, l, fal, lugas=False):
    """A low arcade with a terrace on top. Behind it lies a garden. lugas puts an arbour with vines on the terrace."""
    h = 1.4
    q.block(0,l/2+.1,h+.09,w-.16,l-.12,.03,'Tégla')
    if lugas:
        for j in range(5):
            u = (j/4-.5)*(w-.5)
            for v in (.4,l-.3):
                q.vertical(u,v,h+.08,h+.98,.035,'Fa',n=5)
            gerenda(q,(u,.2,h+1.),(u,l-.1,h+1.),.06,.07,'Fa')
        for v in (.4,l-.3):
            gerenda(q,(-w/2+.15,v,h+.95),(w/2-.15,v,h+.95),.06,.06,'Fa')
        LUGASOK.append(([q.pont((i/39-.5)*(w-.4),.25+(l-.45)*((i*5)%8)/7,h+1.02) for i in range(40)],.34*q.k))
    n = round(w/1.05)
    q.block(0,l/2,h/2-.3,w,l,h+.6,'Vakolat '+fal)
    q.block(0,l/2,-.18,w+.07,l+.07,.62,'Lábazat')
    q.block(0,l/2,h+.02,w+.1,l+.2,.12,'Keret')
    for j in range(n):
        u = ((j+.5)/n-.5)*(w-.1)
        p = ív(u,.12,.74,1.04)
        lap(q,p,-.012,'Ablak')
        szegély(q,p,.06,.07,'Keret',nyitott=False)
        q.block(u,-.03,.6,.03,.04,.9,'Fa sötét')
    for j in range(5*n+1):
        q.vertical((j/(5*n)-.5)*(w-.06),.02,h+.08,h+.36,.035,'Keret',n=4)
    q.block(0,.02,h+.4,w+.04,.12,.07,'Keret')
    for j in range(n+1):
        q.block((j/n-.5)*(w-.1),.02,h+.26,.14,.15,.42,'Keret')
        if j%2 == 0:
            forgatott(q,(j/n-.5)*(w-.1),.02,[(h+.47,.06),(h+.6,.11),(h+.66,.12)],'Cserép világos',8)
            gömb(q,((j/n-.5)*(w-.1),.02,h+.76),.15,'Ruha zöld',7)


def lakóház(q, w, l, szint, fal, tető, dísz=0, bolt=True, tm=1.5):
    """A town house in units of three real metres. Its front lies in v = 0 and faces -v. dísz: 0 plain, 1 with a gable over the middle, 2 with pilasters."""
    r = kocka
    h0, hs = 1.34, 1.14
    h = h0+hs*(szint-1)+.12
    fal = 'Vakolat '+fal
    q.block(0,l/2,h/2-.3,w,l,h+.6,fal)
    q.block(0,l/2,-.18,w+.07,l+.07,.62,'Lábazat')
    q.block(0,-.03,h0,w+.05,.16,.1,'Keret')
    q.block(0,l/2,h+.055,w+.03,l+.34,.18,'Keret')
    nyeregtető(Keret(q,0,l/2),w,l+.1,h+.12,tm,tető,.2,.06,fal,.02)
    for i in (1,3):                                             # windows in the end walls
        f, s = oldalak(Keret(q,0,l/2),w,l)[i]
        for u in (-.5,.5):
            ablak(f,u,h+.32,.26,.4)
        for u in (-.24*l,0.,.24*l):
            for k in range(1,szint):
                ablak(f,u,h0+hs*(k-1)+.26,.34,.58)
    n = max(3,round(w/.98))
    közép = n//2 if n%2 else r.choice((n//2,n//2-1))
    párk = r.choice(('orom','egyenes',None))
    ponyva = r.choice(('piros','zöld','sárga','kék','bordó','fehér'))
    for j in range(n):
        u = ((j+.5)/n-.5)*(w-.16)
        if j == közép:                                          # the gateway to the yard
            p = ív(u,.02,.64,1.06)
            lap(q,p,-.012,'Fa sötét' if r.random() < .6 else 'Ruha zöld')
            szegély(q,p,.1,.08,'Kő világos')
            q.block(u,-.03,.56,.03,.05,.9,'Fa')
        elif bolt:
            p = ív(u,.16,.66,.92)
            lap(q,p,-.012,'Ablak')
            szegély(q,p,.06,.06,'Keret',nyitott=False)
            q.block(u,-.03,.6,.03,.04,.84,'Fa sötét')
            if r.random() < .62:                                # an awning over the shop window
                napellenző(q,u,.84,1.2,.6,ponyva)
        else:
            ablak(q,u,.36,.36,.6)
        for k in range(1,szint):
            ablak(q,u,h0+hs*(k-1)+.24,.38,.64,szemöldök=párk if k == 1 else None)
        if szint > 1 and r.random() < .3:                       # a box of geraniums
            q.block(u,-.13,h0+.2,.42,.12,.08,'Ruha zöld')
            q.block(u,-.135,h0+.26,.38,.1,.07,'Ruha piros' if r.random() < .6 else 'Ruha rózsa')
    if dísz == 2:
        for j in range(n+1):
            q.block((j/n-.5)*(w-.16),-.03,(h0+h)/2,.12,.08,h-h0-.1,'Keret')
    if dísz == 1:                                               # a baroque gable with a round window, and the roof behind it
        g = w*.4/2
        u = ((közép+.5)/n-.5)*(w-.16)
        s = [(-g,h+.1),(g,h+.1),(g,h+.3),(.82*g,h+.42),(.62*g,h+.78),(.3*g,h+.98),(0.,h+1.16),(-.3*g,h+.98),(-.62*g,h+.78),(-.82*g,h+.42),(-g,h+.3)]
        f = Keret(q,u,-.02)
        polygon(f,s,0.,.12,fal)
        szegély(f,s,.05,.06,'Keret',nyitott=False)
        hossz = .92*(l+.1)/2*.86/tm+.1
        nyeregtető(Keret(f,0,hossz/2+.1,0.,pi/2),hossz,1.2*g,h+.13,.86,tető,.05,.05,None,.0)
        kör = [(.15*cos(tau*i/12),h+.58+.15*sin(tau*i/12)) for i in range(12)]
        lap(f,kör,-.012,'Üveg')
        szegély(f,kör,.045,.05,'Keret',nyitott=False)
    else:
        db = r.choice((1,2,2,3))
        for i in range(db):
            tetőablak(Keret(q,0,.34),((i+.5)/db-.5)*w*.86,h+.2,tető,fal)
    for i in range(r.choice((1,2,2))):
        kémény(q,r.uniform(-.38,.38)*w,l/2+r.choice((-.3,.35)),h+tm+.12)
    for i in range(n):                                          # the plain back
        for k in range(szint):
            tábla(Keret(q,0,l,0,pi),((i+.5)/n-.5)*(w-.2),-.012,h0*(k > 0)+hs*max(0,k-1)+.32,.3,.52,'Üveg')
    q.block(w*.3,l+.7,.45,w*.36,1.3,1.5,fal)                    # a wing in the yard
    q.block(w*.3,l+.72,1.24,w*.36+.16,1.5,.1,tető)


VÉG = []


def házsor(X, d0, d1, oldal, terv):
    """Houses along one side of the square from the depth d0 towards us. oldal is -1 on the left."""
    d, i = d0, 0
    while d > d1:
        w, l, szint, fal, tető, dísz, tm = terv[i%len(terv)]
        Y = mélység(d)-3.*w/2
        dm = float((.27-.27*exp(-.0118*Y))/.0118)               # the depth of its middle
        k = 3.*lépték(dm)
        ny = hypot(1.,.107-.0118*X)
        b = city_parts()
        f = irány(X)-(0. if oldal < 0 else pi)
        q = Keret(b,0,0,0,0,k)
        if szint:
            lakóház(q,w*ny*.984,l,szint,fal,tető,dísz,True,tm)
            if oldal < 0:                                       # the end wall that looks towards us, for the ivy
                VÉG[:] = Keret(None,téren(X,dm),dm,lejt(dm)-.02,f,k),w*ny*.984,l,1.2*szint
        else:
            loggia(q,w*ny*.984,1.3 if oldal < 0 else 1.9,fal,oldal > 0)
        x = téren(X,dm)
        if LUGASOK and len(LUGASOK[-1]) == 2:
            LUGASOK[-1] = ([Keret(None,x,dm,lejt(dm)-.02,f).pont(*p) for p in LUGASOK[-1][0]],LUGASOK[-1][1],True)
        kész(b,'Ház a téren',x,dm,lejt(dm)-.02,f)
        szabad.reserve(x+oldal*(l*k/2+.2)*sin(irány(X)),dm-oldal*(l*k/2+.2)*cos(irány(X)),w*k+.1,l*k+1.8*k,f,fixed=True)
        d, i = float((.27-.27*exp(-.0118*(Y-3.*w/2)))/.0118), i+1


házsor(BAL,-2.6,-24.,-1,((4.6,3.8,2,'krém','Cserép',1,1.45),(5.4,4.1,2,'rózsa','Cserép régi',2,1.6),(4.3,3.9,2,'sárga','Cserép világos',0,1.3),(5.6,3.,0,'krém','Cserép',0,0.),(4.6,3.6,2,'okker','Cserép',1,1.2),(5.,3.6,2,'zöld','Cserép régi',0,1.2)))
házsor(JOBB,-1.6,-50.,1,((4.4,3.8,2,'sárga','Cserép régi',1,1.5),(5.2,4.2,3,'krém','Cserép',2,1.5),(4.6,3.9,2,'barack','Cserép világos',0,1.55),(5.6,4.1,3,'fehér','Cserép',2,1.5),(4.6,4.,2,'rózsa','Cserép régi',1,1.6),(5.6,3.,0,'okker','Cserép',0,0.),(5.6,3.,0,'krém','Cserép',0,0.)))


def kis_ház(b, w, l, szint, fal, tető, k):
    """A simple house for the blocks behind the square. It stands round its middle."""
    q = Keret(b,0,0,0,0,k)
    h = 1.12*szint+.1
    q.block(0,0,h/2-.4,w,l,h+.8,'Vakolat '+fal)
    q.block(0,0,h+.03,w+.03,l+.2,.13,'Keret')
    nyeregtető(q,w,l,h+.06,.42*l,tető,.16,.05,'Vakolat '+fal,.1)
    n = max(2,round(w/1.05))
    for i in (0,1,3):
        f, s = oldalak(q,w,l)[i]
        n = max(2,round(s/1.05))
        for j in range(n):
            for e in range(szint):
                u = ((j+.5)/n-.5)*(s-.2)
                tábla(f,u,-.012,1.12*e+.36,.44,.62,'Keret')
                tábla(f,u,-.024,1.12*e+.41,.32,.52,'Üveg' if kocka.random() < .6 else 'Ablak')
    kémény(q,kocka.uniform(-.3,.3)*w,.3,h+.42*l-.1)


VÁR = [(-31.,-6.),(-25.4,-1.2),(-20.6,2.1),(-18.2,3.1),(-16.,5.6),(-15.3,9.)]           # the line of the town wall; the barbican stands on its fourth point


def távolság(pontok, x, d):
    return min(hypot(x-a-t*(p-a),d-b-t*(q-b)) for (a,b),(p,q) in zip(pontok,pontok[1:]) for t in (min(1.,max(0.,((x-a)*(p-a)+(d-b)*(q-b))/((p-a)**2+(q-b)**2))),))


def tömbök():
    """Red roofs between the square, the town wall and the first streets of the kit."""
    szabad.reserve(-12.6,8.4,4.4,3.4,.5,fixed=True)             # the bishop's palace
    szabad.reserve(17.6,8.6,9.4,8.6,-.1,fixed=True)             # the works
    r, b, db = Random(77), city_parts(), 0
    for oldal in (-1,1):
        for sor in range(9):
            X = (BAL-20.-15.5*sor) if oldal < 0 else (JOBB+20.+15.5*sor)
            Y = -108.+r.uniform(0,9.)
            while Y < 40.:
                w = r.uniform(3.6,5.4)
                Y += 1.5*w+.4
                d = float((.27-.27*exp(-.0118*Y))/.0118) if Y < 0. else float((.27-.27*exp(-.0088*Y))/.0088)
                Y += 1.5*w+(2.6 if r.random() < .25 else .3)
                k = 3.*lépték(d)
                x = téren(X,d)
                l = r.uniform(2.9,3.7)
                if d > határ(x)-.9 or d > 12. or abs(x) > lens.reach(d)+1. or d < (-24. if oldal < 0 else -44.) or -10.4 < x < 9.6 and d > -1.:
                    continue
                if oldal < 0 and (távolság(VÁR,x,d) < 2.3 or x < -14. and d > np.interp(x,[p[0] for p in VÁR],[p[1] for p in VÁR])-1.8):
                    continue
                f = irány(X,d)+pi*(sor%2)+r.uniform(-.05,.05)
                if not szabad.reserve(x,d,w*k,l*k,f):
                    continue
                q = Keret(b,x,d,lejt(d)-.03,f)
                kis_ház(q,w,l,r.choice((1,2,2,2)),r.choice(FALAK),r.choice(TETŐK),k)
                db += 1
    kész(b,'Házak a tér mögött')
    print('HÁZAK',db,flush=True)


tömbök()

# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Püspöki palota, barbakán, színház')


def palota():
    """The bishop's palace: pale yellow, two storeys, a row of statues and a hipped roof."""
    b = city_parts()
    q = Keret(b)
    w, l, h, m = 3.7, 1.7, 1.52, 'Vakolat palota'
    q.block(0,0,h/2-.1,w,l,h+.2,m)
    q.block(0,0,.06,w+.06,l+.06,.26,'Kő')
    for z,o,v in ((.78,.06,.05),(h,.18,.09)):
        q.block(0,0,z,w+o,l+o,v,'Keret')
    for i,(f,s) in enumerate(oldalak(q,w,l)):
        if i == 2:
            continue
        n = 9 if w == s else 4
        for j in range(n):
            u = ((j+.5)/n-.5)*(s-.1)
            if i == 0 and j == 4:
                p = ív(u,.05,.28,.56)
                lap(f,p,-.012,'Fa sötét')
                szegély(f,p,.05,.06,'Keret')
            else:
                ablak(f,u,.26,.17,.3)
            ablak(f,u,.92,.17,.36,szemöldök='egyenes')
        for j in range(n+1):
            f.block((j/n-.5)*(s-.1),-.015,1.14,.05,.04,.66,'Keret')
    kontytető(q,w+.1,l+.1,h+.045,.72,'Cserép régi',.08)
    f = Keret(q,0,-l/2)
    polygon(f,[(-.6,h+.05),(.6,h+.05),(0.,h+.42)],-.1,.24,'Keret')
    for u in (-1.5,-1.05,1.05,1.5):
        lathe(f,u,.04,[(h+.05,.07),(h+.12,.04),(h+.3,.05),(h+.4,.02)],'Szobor',5)
    kémény(Keret(q,0,0,0,0,.5),-1.6,.3,2.*(h+.7))
    kémény(Keret(q,0,0,0,0,.5),1.7,-.2,2.*(h+.7))
    return b


bd.put(palota(),'Püspöki palota',-12.5,8.6,-.02,.62,haze=.03,flood=.22)


def barbakán():
    """The round outwork of the west gate, the bridge over its ditch and the wall on both sides."""
    b = city_parts()
    x, d = VÁR[3]
    q = Keret(b,x,d,-.02)
    R, H, n, m = 1.95, 2.45, 30, 'Várfal'
    kör = lambda r,z: [(r*cos(tau*i/n),r*sin(tau*i/n),z) for i in range(n)]
    rings(q,[kör(R+.12,-.3),kör(R,.7),kör(R-.02,H)],m,caps=False)
    a, c = kör(R-.02,H), kör(R-.36,H)
    q.add(a+c,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'Kő')
    q.add(kör(R-.36,.0)+c,[((i+1)%n,i,n+i,n+(i+1)%n) for i in range(n)],m)
    lathe(q,0,0,[(H-.5,R-.02),(H-.5,R+.05),(H-.42,R+.05),(H-.42,R-.02)],'Kő',n,caps=False)
    for i in range(12):                                         # loopholes in two rows
        for k,z in enumerate((1.02,1.62)):
            t = tau*(i+.5*k)/12
            rr = R-.004
            f = Keret(q,rr*cos(t),rr*sin(t),0.,t+pi/2)
            tábla(f,0,-.02,z,.1,.24,'Homály')
            f.block(0,-.01,z+.28,.2,.05,.05,'Kő')
    lathe(q,0,0,[(1.66,R-.8),(1.66,R-.37),(1.72,R-.37),(1.72,R-.8),(1.66,R-.8)],'Fa',n,caps=False)      # the wooden gallery inside
    lathe(q,0,0,[(.05,R-.4),(.055,.02)],'Vakolat zöld',n,caps=False)                                    # a lawn in the yard
    for i in range(15):
        t = tau*i/15
        q.vertical((R-.8)*cos(t),(R-.8)*sin(t),.0,2.14,.03,'Fa',n=4)
    for i in range(15):
        s, t = tau*i/15, tau*(i+1)/15
        q.tube(((R-.8)*cos(s),(R-.8)*sin(s),1.98),((R-.8)*cos(t),(R-.8)*sin(t),1.98),.02,'Fa',n=4)
    g = Keret(q,R*sin(.35),-R*cos(.35),0.,.35)                  # the gate towards us, with a stone bridge
    p = ív(0.,.1,.62,1.,forma='csúcs')
    lap(g,p,-.1,'Homály')
    szegély(g,p,.12,.16,'Kő világos',.1)
    g.block(0,-1.1,.04,.86,2.1,.12,'Kő')
    for k in (-1,1):
        g.block(.46*k,-1.1,.2,.09,2.1,.3,m)
    fal = city_parts()
    for j,((a,c),(p,s)) in enumerate(zip(VÁR,VÁR[1:])):
        L = hypot(p-a,s-c)
        f = Keret(fal,(a+p)/2,(c+s)/2,-.02,atan2(s-c,p-a))
        h = 1.5+.016*(j%2)
        f.block(0,0,h/2-.3,L+.24,.34+.02*(j%2),h+.6,m)
        f.block(0,-.02,h+.02,L+.26,.44+.02*(j%2),.08,'Kő')
        for i in range(max(1,int(L/1.1))):
            tábla(Keret(f,0,-.17),((i+.5)/max(1,int(L/1.1))-.5)*L,-.012,.82,.08,.24,'Homály')
    kész(b,'Barbakán')
    kész(fal,'Városfal')


barbakán()


def színház():
    """The National Theatre: a cream front with round arches, corner cupolas and a large square dome with a figure on top."""
    b = city_parts()
    q = Keret(b)
    m = 'Vakolat krém'
    w, l, h = 3.3, 3.2, 1.75
    q.block(0,0,h/2-.1,w,l,h+.2,m)
    q.block(0,-.1,h/2+.05,1.9,l+.3,h+.3,m)
    q.block(0,0,h+.02,w+.14,l+.14,.09,'Keret')
    q.block(0,-.1,h+.24,2.04,l+.44,.09,'Keret')
    f = Keret(q,0,-l/2-.25)
    for u in (-.6,0.,.6):
        p = ív(u,.05,.36,.62)
        lap(f,p,-.012,'Ablak')
        szegély(f,p,.05,.05,'Keret')
        p = ív(u,.86,.38,.74)
        lap(f,p,-.012,'Ablak')
        szegély(f,p,.05,.05,'Keret',nyitott=False)
    for u in (-.92,-.3,.3,.92):
        f.vertical(u,-.05,.82,1.72,.05,'Keret',n=6)
    polygon(f,[(-1.,h+.29),(1.,h+.29),(0.,h+.74)],-.02,.3,'Keret')
    for u in (-1.35,1.35):
        for z in (.3,1.02):
            ablak(Keret(q,0,-l/2),u,z,.22,.42)
    for i in (1,3):
        g, s = oldalak(q,w,l)[i]
        for j in range(5):
            for z in (.3,1.02):
                ablak(g,((j+.5)/5-.5)*s,z,.22,.42)
    kontytető(q,w,l,h+.065,.5,'Ólom',.03)
    q.block(0,.15,h+.62,1.9,1.9,1.1,m)
    q.block(0,.15,h+1.18,2.06,2.06,.09,'Keret')
    for i,(g,s) in enumerate(oldalak(Keret(q,0,.15),1.9,1.9)):
        if i != 2:
            for u in (-.55,0,.55):
                kör = [(u+.15*cos(tau*k/10),h+.84+.15*sin(tau*k/10)) for k in range(10)]
                lap(g,kör,-.012,'Üveg')
                szegély(g,kör,.03,.04,'Keret',nyitott=False)
    z = h+1.22
    prof = [(z,.98),(z+.3,.94),(z+.62,.8),(z+.88,.58),(z+1.04,.34)]
    rings(q,[[(-r,.15-r,y),(r,.15-r,y),(r,.15+r,y),(-r,.15+r,y)] for y,r in prof],'Kupola reze')
    q.block(0,.15,z+1.08,.78,.78,.1,'Keret')
    lathe(q,0,.15,[(z+1.13,.1),(z+1.3,.07),(z+1.5,.09),(z+1.62,.03),(z+1.68,.045),(z+1.76,.01)],'Arany',6)
    for u in (-1.45,1.45):                                      # the corner cupolas
        lathe(q,u,-l/2+.22,[(h+.07,.27),(h+.5,.27)],m,8,pi/8)
        lathe(q,u,-l/2+.22,[(h+.5,.32),(h+.56,.32),(h+.74,.28),(h+.94,.15),(h+1.02,.05),(h+1.2,.015)],'Kupola reze',8,pi/8)
    return b


bd.put(színház(),'Nemzeti Színház',9.1,14.2,-.05,-.42,haze=.05,flood=.36)

# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Zsolnay-gyár')


def gyárkémény(q, u, v, h, r, z=0.):
    """A slender brick chimney with bands of glazed tiles and a wider head."""
    lathe(q,u,v,[(z-.1,r*1.9),(z+.5,r*1.9),(z+.56,r*1.35),(z+h-.62,r*.9),(z+h-.56,r*1.2),(z+h-.3,r*1.42),(z+h-.22,r*1.42),(z+h-.06,r*1.05),(z+h,r*1.05)],'Tégla gyár',10)
    for t,m in ((.3,'Eozin zöld'),(.62,'Ruha fehér')):
        y, rr = z+.56+(h-1.18)*t, r*(1.35-.45*t)
        lathe(q,u,v,[(y,rr+.012),(y+.1,rr+.01)],m,10)
    lathe(q,u,v,[(z+h-.24,r*1.46),(z+h-.16,r*1.46)],'Eozin zöld',10)
    lathe(q,u,v,[(z+h+.004,r*.8),(z+h+.004,.01)],'Homály',10)


def gyár():
    """Brick halls with pale bands and glazed ornament round a yard, a pavilion with a scaly dome and five slender chimneys."""
    b = city_parts()
    q = Keret(b)
    T = 'Tégla gyár'

    def csarnok(x, y, w, l, h, orom=False, tető='Cserép', n=None, fordul=0.):
        g = Keret(q,x,y,0.,fordul)
        g.block(0,0,h/2-.1,w,l,h+.2,T)
        g.block(0,0,.06,w+.05,l+.05,.26,'Kő világos')
        for z in (.52*h,.9*h):
            g.block(0,0,z,w+.03,l+.03,.05,'Vakolat krém')
        g.block(0,0,h+.02,w+.12,l+.12,.08,'Vakolat krém')
        for i,(f,s) in enumerate(oldalak(g,w,l)):
            if i == 2:
                continue
            k = max(2,round(s/.52))
            for j in range(k):
                u = ((j+.5)/k-.5)*(s-.08)
                for z in ((.2,.58*h) if h > 1.5 else (.24,)):
                    p = ív(u,z,.22,.4 if h > 1.5 else .5,5)
                    lap(f,p,-.012,'Ablak' if kocka.random() < .3 else 'Üveg')
                    szegély(f,p,.035,.03,'Vakolat krém',nyitott=False)
                f.block(u+.5*(s-.08)/k,-.02,h/2,.07,.05,h-.04,T) if j < k-1 else None
            for j in range(k):                                  # glazed roundels under the eaves
                u = ((j+.5)/k-.5)*(s-.08)
                kör = [(u+.055*cos(tau*e/8),.96*h-.0+.055*sin(tau*e/8)-.0) for e in range(8)]
                lap(f,kör,-.064,('Eozin kék','Eozin zöld','Eozin arany')[j%3])
        if orom:
            nyeregtető(g,w,l,h+.06,.36*l,tető,.07,.04,T)
        else:
            kontytető(g,w,l,h+.06,.34*min(w,l),tető,.05)
        return g
    csarnok(-1.6,-1.7,3.2,1.3,1.7,tető='Mázas tető zöld')
    csarnok(1.75,-1.5,2.5,1.5,1.25,True)
    csarnok(-2.6,.9,1.5,3.1,1.3,True,fordul=0.)
    csarnok(1.2,1.3,3.4,1.6,1.75,tető='Mázas tető barna')
    csarnok(3.4,.6,1.3,2.6,1.1,True)
    f = Keret(q,-1.6,-2.35)                                     # a shaped gable over the entrance
    s = [(-.52,1.62),(.52,1.62),(.52,2.),(.34,2.12),(.26,2.4),(0.,2.62),(-.26,2.4),(-.34,2.12),(-.52,2.)]
    polygon(f,s,-.05,.2,T)
    szegély(Keret(f,0,-.05),s,.045,.04,'Eozin zöld',nyitott=False)
    kör = [(.16*cos(tau*e/12),2.08+.16*sin(tau*e/12)) for e in range(12)]
    lap(Keret(f,0,-.05),kör,-.014,'Eozin kék')
    p = ív(0.,.05,.5,.84)
    lap(f,p,-.03,'Fa sötét')
    szegély(f,p,.08,.08,'Vakolat krém')
    g = Keret(q,.3,-.4)                                         # the pavilion
    lathe(g,0,0,[(-.1,.5),(1.5,.5)],T,8,pi/8)
    lathe(g,0,0,[(1.5,.58),(1.6,.58)],'Vakolat krém',8,pi/8)
    forgatott(g,0,0,[(1.6,.52),(1.78,.54),(2.,.46),(2.2,.28),(2.34,.08),(2.52,.03),(2.6,.05),(2.66,.01)],'Eozin zöld',12)
    for u,v,h,r in ((-3.9,-.6,4.6,.1),(-1.1,.2,5.5,.12),(.9,-.2,4.9,.1),(2.9,2.4,5.2,.11),(4.5,-1.2,4.2,.1)):
        gyárkémény(q,u,v,h,r)
    return b


bd.put(gyár(),'Zsolnay-gyár',17.6,7.4,-.04,-.16,haze=.03,flood=.26)

# ---------------------------------------------------------------------------------------------------------------------
group('17  •  A Tettye és a Havi-hegy')
SZŐLŐK = ((-8.3,-5.5,.16,.66), (-2.9,-.3,.2,.62), (.5,2.6,.12,.6), (10.4,12.,.36,.8), (-16.6,-13.4,.2,.7), (15.2,18.4,.2,.72), (21.,24.,.2,.7))       # (left, right, top, foot) of the terraces


def a_lejtőn():
    """Terraced vineyards with white press-houses, villas between cypresses, and flowering trees. Sizes are in frame metres."""
    r, h = Random(1009), HEGYEK['Tettye']
    k = 1./lens.scale(118.)
    b = city_parts()
    for u0,u1,t0,t1 in SZŐLŐK:
        n, m = round((t1-t0)*11), 16
        for i in range(n):
            for (e,g),szín in (((0.,.34),'e2d3ac'),((.34,.86),r.choice(('5f8a34','6f9a3c','83a945')))):
                sáv_ = []
                for j in range(m+1):
                    u = u0+(u1-u0)*j/m+.16*sin(3.*i/n)
                    for t in (e,g):
                        x, d, z = rajta(h,u,t1-(t1-t0)*(i+t)/n+.018*sin(1.7*u+i*.4),.1)
                        sáv_.append((x,d,z+.02))
                b.add(sáv_,[(2*j,2*j+2,2*j+3,2*j+1) for j in range(m)],szín)
    def házikó(u, t, w, m, fal, tető, fok, kontyos=False, ajtó=False):
        q = Keret(b,*rajta(h,u,t,.3),fok,k)
        q.block(0,0,m/2-.05,w,.7*w,m+.1,fal)
        if kontyos:
            kontytető(q,w,.7*w,m,.42*w,tető,.04)
        else:
            nyeregtető(q,w,.7*w,m,.36*w,tető,.035,.012,fal)
        f = Keret(q,0,-.35*w)
        if ajtó:
            tábla(f,0,-.008,0.,.3*w,.7*m,'5b4636')
        else:
            db = 3 if w > .4 else 2
            for j in range(db):
                tábla(f,((j+.5)/db-.5)*w*.94,-.008,.34*m,.13*w,.4*m,fények if r.random() < .55 else '6b7a86')
    fények = bd._lantern()
    foglalt = [(a-.12,c+.12,p-.06,q+.05) for a,c,p,q in SZŐLŐK]+[(6.9,9.4,-.1,.42),(11.7,13.4,-.1,.3)]
    for u0,u1,t0,t1 in SZŐLŐK:
        for _ in range(2):
            házikó(r.uniform(u0+.3,u1-.3),t0+(t1-t0)*r.uniform(.2,.75),r.uniform(.25,.32),.17,'f7f2e6','a8503a',r.uniform(-.3,.3),False,True)
    def szabad_e(u, t):
        return not any(a < u < c and p < t < q for a,c,p,q in foglalt)
    kész_, helyek = 0, []
    while kész_ < 190:
        u, t = r.uniform(-29.,29.),.1+.86*r.random()**.62
        if not szabad_e(u,t) or any(abs(u-a) < .5 and abs(t-c) < .09 for a,c in helyek):
            continue
        helyek.append((u,t))
        házikó(u,t,r.uniform(.3,.52),r.uniform(.18,.27),r.choice(('f4ecd8','f0d9a0','ecc4a8','fbf6ea','dfd8c8','e9c983')),r.choice(('b5543c','a24a36','c0654a','8d4d3c')),r.uniform(-.5,.5),r.random() < .5)
        kész_ += 1
    fák = 0
    while fák < 520:
        u, t = r.uniform(-29.,29.),r.random()**.8
        if not szabad_e(u,t):
            continue
        x, d, z = rajta(h,u,t,.18)
        fajta = r.random()
        if fajta < .24:                                         # a cypress
            a = r.uniform(.24,.42)*k
            lathe(b,x,d,[(z-.02,.1*a),(z+.3*a,.13*a),(z+.72*a,.08*a),(z+a,.01*a)],r.choice(('2f5538','3a6340')),5)
        else:
            a = r.uniform(.09,.17)*k
            m = r.choice(('c98fae','e6c3cf','d79ab6')) if fajta > .955 else r.choice(('5b8a40','6f9c48','86ae52','4a7a40','98b862'))
            lathe(b,x,d,[(z-.02,.55*a),(z+.5*a,a),(z+1.1*a,.84*a),(z+1.5*a,.3*a)],m,6)
        fák += 1
    bd.veil(b,.09)
    b.draw('Valley • Tettye • villák',0,0,0).visible_shadow = False


def rom():
    """What is left of the bishop's summer palace: walls with arches on a meadow."""
    h = HEGYEK['Tettye']
    b = city_parts()
    q = Keret(b,0,0,0,0,1./lens.scale(118.))
    kő, lyuk = 'd3c5a4', '7f9468'
    for u,pts,y in ((-.62,[(-.2,-.1),(.2,-.1),(.2,.36),(.1,.5),(.06,.62),(-.06,.7),(-.2,.66)],-.06),(-.02,[(-.42,-.1),(.42,-.1),(.42,.24),(.3,.3),(.2,.27),(.06,.38),(-.1,.33),(-.22,.4),(-.42,.36)],.0),
                    (.62,[(-.24,-.1),(.24,-.1),(.24,.4),(.15,.5),(.02,.47),(-.1,.34),(-.24,.27)],-.05)):
        polygon(Keret(q,u,y),pts,0.,.16,kő)
    for u,z,w,m,y in ((-.62,.0,.2,.34,-.065),(-.64,.42,.1,.16,-.065),(-.27,.0,.17,.25,-.005),(.0,.0,.17,.25,-.005),(.27,.0,.17,.22,-.005),(.62,.0,.24,.32,-.055)):
        lap(q,ív(u,z,w,m,6),y,lyuk)
    q.block(-.05,.42,.1,1.2,.12,.4,'bfb08e')
    x, d, z = rajta(h,8.05,.1,.35)
    bd.put(b,'Tettye • palotarom',x,d,z-.02,.12,haze=.07,flood=.3,paint=True)
    x, d, z = rajta(h,12.55,.02,.3)
    bd.put(bd.church(1.12/lens.scale(118.),1,wall='fbf7ee',roof='b05a42',head='onion',cap='8a4b3a',clock=False,storeys=1,nave=.62),'Havi-hegyi kápolna',x,d,z-.05,-.9,haze=.07,flood=.34,paint=True)


a_lejtőn()
rom()

# ---------------------------------------------------------------------------------------------------------------------
group('18  •  Zsolnay-kút')
for név,a in dict(fehér='f7f4ea',krém='efe0bb',kék='2f55a0',égkék='6fb3d6',zöld='2f8a55',sárga='eeb52c',piros='c8352c',barna='7c4326',fekete='26242a',türkiz='1f9c98',narancs='e07a2c',lila='6f4a94',rózsa='e58f9f').items():
    surface('Máz '+név,a,.2,.04)
víz = material('Fjord').copy()                                  # still water has a copy of its own
víz.name = 'Kút vize'
mats['Kút vize'] = víz
víz.node_tree.nodes['Bump'].inputs['Distance'].default_value = .006
víz.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .07
_sor = víz.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
_sor.elements[0].color, _sor.elements[1].color = color('2b7f86'), color('8fd0cc')
fénylő('Vízsugár','cfeaf6','eef7f8',day=.04,evening=.1,dusk=.4,night=.55,dawn=.2)
surface('Hab','f7fbfb',.4)


def bikafej(q):
    """A bull's head that looks along u, about 1.3 long, with a gilded muzzle, gilded horns and a rosette on its brow."""
    z = 0.
    tag(q,((-.3,0,.12),(.1,0,.16),(.42,0,.1),(.74,0,-.1),(1.,0,-.3),(1.12,0,-.4)),((.46,.5),(.47,.5),(.41,.43),(.3,.33),(.27,.27),(.2,.2)),'Eozin zöld',12)
    tag(q,((.84,0,-.2),(1.02,0,-.33),(1.2,0,-.45),(1.26,0,-.5)),((.29,.29),(.33,.29),(.29,.25),(.16,.14)),'Eozin arany',12)
    for s in (-1,1):
        gömb(q,(1.24,.13*s,-.35),.055,'Homály',6)                # nostrils
        tag(q,((.12,.3*s,.42),(.12,.62*s,.62),(.2,.86*s,.92),(.34,.84*s,1.24),(.44,.7*s,1.42)),(.13,.125,.1,.06,.015),'Eozin arany',8)
        q.add([(.02,.42*s,.3),(-.02,.96*s,.22),(.04,.92*s,.06),(.08,.44*s,.08),(-.12,.7*s,.16)],[(0,1,2,3),(0,4,1),(1,4,2),(2,4,3),(3,4,0)] if s < 0 else [(3,2,1,0),(1,4,0),(2,4,1),(3,4,2),(0,4,3)],'Eozin zöld')
        gömb(q,(.5,.33*s,.2),.095,'Eozin arany',8)
        gömb(q,(.55,.37*s,.21),.055,'Homály',6)
    for i in range(7):                                          # curls on the brow
        a = tau*i/6
        gömb(q,(.36+.09*cos(a)*(i < 6),.15*sin(a)*(i < 6),.55-.05*cos(a)*(i < 6)),.075,'Eozin arany',6)


def zsolnay_kút():
    """The glazed fountain: a basin of green and golden tiles, a pillar with four bulls' heads that spout water, and an urn on top."""
    b = city_parts()
    x, d = KÚT
    q = Keret(b,x,d,lejt(d)-.1,0.,.88)
    n = 24
    for r,z in ((4.25,.2),(3.85,.36)):
        lathe(q,0,0,[(-.35,r),(z,r)],'Kő világos',n,pi/n)
    lathe(q,0,0,[(.3,3.36),(.5,3.36),(.56,3.26),(1.06,3.26),(1.12,3.34)],'Eozin zöld',n,pi/n)
    for i in range(n):                                          # glazed panels with a rosette
        f = Keret(q,0,0,0.,tau*i/n)
        a, w = 3.26*cos(pi/n), 3.26*2*sin(pi/n)
        m = ('Eozin arany','Eozin kék')[i%2]
        g = Keret(f,0,-a)
        g.block(0,-.015,.81,.72*w,.05,.38,m)
        kör = [(.12*cos(tau*k/8),.81+.12*sin(tau*k/8)) for k in range(8)]
        lap(g,kör,-.052,('Máz fehér','Eozin arany')[i%2])
    forgatott(q,0,0,[(1.1,3.36),(1.16,3.44),(1.26,3.44),(1.31,3.34),(1.31,3.08),(1.2,3.)],'Eozin arany',n*2,caps=False)
    lathe(q,0,0,[(1.21,3.04),(.6,2.98)],'Eozin kék',n,pi/n,caps=False)
    lathe(q,0,0,[(1.08,3.03),(1.081,.02)],'Kút vize',n,pi/n,caps=False)
    forgatott(q,0,0,[(.6,1.5),(1.1,1.46),(1.24,1.3),(1.36,1.02),(1.5,.94)],'Eozin zöld',16)
    rings(q,[[(r*cos(pi/8+i*pi/4),r*sin(pi/8+i*pi/4),z) for i in range(8)] for z,r in ((1.45,1.),(3.2,.92))],'Eozin zöld')
    for z,r in ((1.62,1.03),(3.02,.98)):
        lathe(q,0,0,[(z,r),(z+.12,r)],'Eozin arany',8,pi/8)
    for i in range(4):
        t = pi/4+.36+i*pi/2
        bikafej(Keret(q,.62*cos(t),.62*sin(t),2.42,t,.98))
        f = Keret(q,.0,.0,0.,t+pi/4+pi/2)                       # a medallion between two heads
        kör = lambda r_: [(r_*cos(tau*k/14),2.3+1.25*r_*sin(tau*k/14)) for k in range(14)]
        lap(f,kör(.27),-.965,'Eozin arany')
        lap(f,kör(.19),-.975,'Eozin kék')
        lap(f,kör(.08),-.985,'Máz fehér')
        út = [(1.86+.98*s,0.,1.93+.16*s-.98*s*s) for s in np.linspace(0,1,7)]     # the water from the mouth
        tag(Keret(q,0,0,0.,t),út,[.07-.012*k/7 for k in range(7)],'Vízsugár',6,False)
        c, s = 2.82*cos(t), 2.82*sin(t)
        q.face([(c+.24*cos(tau*k/9),s+.24*sin(tau*k/9),1.092) for k in range(9)],'Hab')
    forgatott(q,0,0,[(3.14,.98),(3.2,1.16),(3.32,1.2),(3.38,1.12)],'Eozin arany',20)
    for i in range(16):
        a = tau*i/16
        gömb(q,(1.13*cos(a),1.13*sin(a),3.27),.085,('Eozin kék','Máz fehér')[i%2],6)
    forgatott(q,0,0,[(3.36,1.08),(3.52,.98),(3.74,.62),(3.84,.44)],'Eozin zöld',20)
    forgatott(q,0,0,[(3.82,.46),(3.9,.52),(3.96,.44)],'Eozin arany',16)
    forgatott(q,0,0,[(3.94,.3),(4.06,.42),(4.3,.6),(4.52,.6),(4.7,.42),(4.78,.3)],'Eozin kék',16)
    forgatott(q,0,0,[(4.76,.36),(4.84,.38),(4.9,.28),(5.06,.12),(5.2,.14),(5.34,.02)],'Eozin arany',12)
    kész(b,'Zsolnay-kút')
    szabad.reserve(x,d,8.,8.,fixed=True)
    for i,(c,e) in enumerate((('ffc86a',30.),('a6e6c4',18.),('ffc86a',30.))):
        a = -pi/2+(i-1)*1.15
        lámpák.append(('Kút',q.pont(2.7*cos(a),2.7*sin(a),1.36),e,.16,c,q.pont(0,0,3.4)))


zsolnay_kút()

# ---------------------------------------------------------------------------------------------------------------------
group('19  •  Szentháromság-szobor és lovasszobor')


def alak(q, h, m='Szobor', kar=None):
    """A stone figure in a long robe, h high, that looks along -v."""
    lathe(q,0,0,[(0,.2*h),(.12*h,.17*h),(.42*h,.12*h),(.6*h,.13*h),(.76*h,.12*h),(.82*h,.045*h)],m,7)
    gömb(q,(0,-.01*h,.91*h),.085*h,m,6)
    for s,k in ((-1,kar or .1),(1,.0)):
        tag(q,((.11*s*h,0,.74*h),(.2*s*h,-.06*h,(.6+.5*k)*h),(.17*s*h,-.17*h,(.58+2.2*k)*h)),(.045*h,.04*h,.03*h),m,5)


def szentháromság():
    """A stepped base with four saints, a column with clouds and little angels, and the golden rays on top."""
    b = city_parts()
    x, d = -.55,-5.6
    q = Keret(b,x,d,lejt(d)-.03,.18,1.08)
    m = 'Szobor'
    for r,z in ((1.2,.1),(1.02,.2),(.86,.3)):
        lathe(q,0,0,[(-.2,r),(z,r)],'Kő világos',8,pi/8)
    for w,z0,z1 in ((.92,.28,.4),(.76,.4,.98),(.9,.98,1.08)):
        q.block(0,0,(z0+z1)/2,w,w,z1-z0,m)
    for i in range(4):
        t = i*pi/2
        f = Keret(q,0,0,0.,t)
        f.block(0,-.39,.7,.42,.04,.36,'Kő világos')             # a relief without writing
        g = Keret(f,.5,-.5,.0,pi/4)
        g.block(0,0,.46,.3,.3,.4,m)
        alak(Keret(g,0,0,.66),.62)
    q.block(0,0,1.28,.46,.46,.42,m)
    alak(Keret(q,0,-.34,1.08),.5,kar=.12)
    lathe(q,0,0,[(1.48,.24),(1.56,.24),(1.6,.17),(2.7,.135),(2.74,.2),(2.84,.22)],m,10)
    r = Random(3)
    for i in range(16):                                         # clouds and angels' heads wind round the shaft
        t, z = 1.3*i, 1.7+.95*i/16
        gömb(q,(.17*cos(t),.17*sin(t),z),r.uniform(.055,.085),m,6)
    for i in range(9):
        t = tau*i/9
        gömb(q,(.2*cos(t),.2*sin(t),2.9+.05*(i%2)),.11,m,6)
    for s in (-1,1):
        alak(Keret(q,.15*s,-.03,2.94,-.3*s),.42,kar=.08)
    gömb(q,(0,0,3.42),.075,'Arany',8)
    for i in range(16):
        a, l = tau*i/16, (.34,.22)[i%2]
        q.add([(.05*cos(a+.35),0,3.42+.05*sin(a+.35)),(.05*cos(a-.35),0,3.42+.05*sin(a-.35)),(l*cos(a),0,3.42+l*sin(a)),(.05*cos(a),.02,3.42+.05*sin(a)),(.05*cos(a),-.02,3.42+.05*sin(a))],[(0,2,4),(4,2,1),(1,2,3),(3,2,0)],'Arany')
    kész(b,'Szentháromság-szobor')
    szabad.reserve(x,d,2.7,2.7,fixed=True)
    lámpák.append(('Szentháromság',(x-.9,d-2.,lejt(d)+.3),16.,.12,'ffd9a0',(x,d,lejt(d)+2.4)))


def ló(q, szőr, sörény, állás, nyak=1.):
    """A horse that looks along u, 1.6 m at the withers. állás holds the path of each leg."""
    tag(q,((-1.14,0,1.34),(-.98,0,1.31),(-.58,0,1.25),(0.,0,1.21),(.5,0,1.25),(.84,0,1.36),(1.02,0,1.43)),((.1,.14),(.28,.33),(.33,.37),(.34,.38),(.31,.38),(.24,.31),(.14,.2)),szőr,10)
    f = 2.06*nyak
    tag(q,((.7,0,1.42),(1.,0,1.78),(1.26,0,f)),((.18,.33),(.135,.24),(.105,.17)),szőr,8)
    tag(q,((1.17,0,f+.08),(1.37,0,f-.04),(1.61,0,f-.32),(1.71,0,f-.45)),((.085,.115),(.115,.17),(.08,.105),(.066,.08)),szőr,8)
    for v in (-.07,.07):
        q.tube((1.21,v,f+.1),(1.18,1.35*v,f+.3),.045,szőr,.01,4)
    g = [(.72,1.72),(1.,f-.02),(1.2,f+.2),(1.29,f+.16),(1.08,1.92),(.86,1.62)]
    q.add([(u,v,w) for v in (-.045,.045) for u,w in g],[tuple(range(6)),tuple(range(11,5,-1))]+[(i,6+i,6+(i+1)%6,(i+1)%6) for i in range(6)],sörény)
    tag(q,((-1.1,0,1.44),(-1.32,0,1.36),(-1.5,.02,1.05),(-1.6,0.,.62)),(.05,.09,.11,.03),sörény,6)
    for i,p in enumerate(állás):
        tag(q,p,(.17 if i < 2 else .13,.09,.06,.065),szőr,6)
        q.block(p[-1][0]+.03,p[-1][1],p[-1][2]-.04,.17,.14,.12,'Homály' if szőr != 'Bronz' else szőr)


LÉP = (((-.85,-.17,1.22),(-.82,-.19,.78),(-.98,-.19,.44),(-.94,-.19,.1)), ((-.85,.17,1.22),(-.72,.19,.78),(-.86,.19,.44),(-.76,.19,.1)),
       ((.72,-.16,1.14),(.82,-.17,.72),(.84,-.17,.42),(.96,-.17,.12)), ((.72,.16,1.14),(.76,.17,.7),(.68,.17,.4),(.62,.17,.1)))
EMEL = LÉP[:3]+(((.72,.16,1.14),(1.04,.17,.92),(1.16,.17,.62),(1.,.17,.46)),)


def lovasszobor():
    """A bronze rider in armour with a raised mace on a high stone base."""
    b = city_parts()
    x, d = 7.1,-7.4
    q = Keret(b,x,d,lejt(d)-.03,0.,1.)
    for w,l,z in ((2.5,1.7,.08),(2.2,1.4,.16)):
        q.block(0,0,z/2-.1,w,l,z+.2,'Kő világos')
    for w,l,z0,z1 in ((1.76,.98,.1,.3),(1.56,.78,.3,1.14),(1.74,.94,1.14,1.24)):
        q.block(0,0,(z0+z1)/2,w,l,z1-z0,'Kő')
    q.block(0,-.4,.74,1.,.04,.44,'Bronz')                       # a relief without writing
    f = Keret(q,.0,0,1.24,pi+.12,.5)
    f.block(0,0,.03,2.9,.9,.06,'Bronz')
    g = Keret(f,0,0,.04)
    ló(g,'Bronz','Bronz',EMEL,1.06)
    g.block(-.1,0,1.62,.7,.62,.1,'Bronz')
    for s in (-1,1):
        tag(g,((-.02,.2*s,1.72),(.26,.42*s,1.4),(.2,.42*s,.92),(.36,.42*s,.86)),(.15,.12,.08,.06),'Bronz',6)
    forgatott(g,-.06,0,[(1.62,.2),(1.86,.2),(2.2,.24),(2.38,.2),(2.46,.08)],'Bronz',8,stretch=1.25)
    gömb(g,(-.02,0,2.62),.14,'Bronz',8)
    lathe(g,-.02,0,[(2.62,.155),(2.72,.15),(2.86,.05),(2.98,.015)],'Bronz',8)
    tag(g,((-.06,-.27,2.32),(.1,-.5,2.42),(.24,-.52,2.8)),(.085,.07,.055),'Bronz',5)
    g.tube((.22,-.52,2.66),(.3,-.52,3.16),.028,'Bronz',n=5)
    gömb(g,(.31,-.52,3.22),.095,'Bronz',6)
    tag(g,((-.06,.27,2.32),(.14,.36,2.05),(.5,.12,1.96)),(.085,.07,.05),'Bronz',5)
    tag(g,((-.24,0,2.3),(-.52,0,1.9),(-.95,0,1.62)),((.26,.06),(.36,.06),(.42,.05)),'Bronz',6)       # his cloak
    kész(b,'Lovasszobor')
    szabad.reserve(x,d,2.8,2.,fixed=True)
    lámpák.append(('Lovasszobor',(x-1.1,d-1.7,lejt(d)+.25),13.,.12,'ffd9a0',(x,d,lejt(d)+2.)))


szentháromság()
lovasszobor()

# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Fazekasvásár')
sorsolás = Random(1853)                                         # the year in which the Zsolnay works began


def tányér(q, u, v, w, r, dől, minta, n=16, fok=0.):
    """A painted plate with its middle at (u, v, w). It leans back by dől (0 upright, pi/2 flat on the ground) and shows its face to -v."""
    s_, c_ = sin(dől), cos(dől)
    cf, sf = cos(fok), sin(fok)

    def P(e, a, h):
        x, y = e*r*cos(a), e*r*sin(a)
        p = (x,y*s_-h*r*c_,y*c_+h*r*s_)
        return u+cf*p[0]-sf*p[1],v+sf*p[0]+cf*p[1],w+p[2]
    sorok = ((.3,.0),(.56,.015),(.8,.08),(1.,.17))
    vs = [P(e,tau*(i+.5)/n,h) for e,h in sorok for i in range(n)]
    q.add(vs[:n],[tuple(range(n))],minta(0,0,n))
    for k in range(3):
        csop = {}
        for i in range(n):
            csop.setdefault(minta(i,k+1,n),[]).append(i)
        for m,js in csop.items():
            q.add([vs[t] for i in js for t in (k*n+i,k*n+n+i,k*n+n+(i+1)%n,k*n+(i+1)%n)],[(4*e,4*e+1,4*e+2,4*e+3) for e in range(len(js))],m)


M = lambda név: 'Máz '+név


def rajz(közép, szirom, alap_, pont, perem, fajta=0):
    """A pattern for a plate: petals round a heart, dots, and a coloured rim."""
    k, s, a, p, r = (M(x) for x in (közép,szirom,alap_,pont,perem))

    def minta(i, sor, n):
        if sor == 0:
            return k
        if fajta == 0:                                          # a flower with eight petals
            return (s if i%2 else a) if sor == 1 else (s if i%4 == 1 else p if i%4 == 3 else a) if sor == 2 else r
        if fajta == 1:                                          # rays
            return a if sor == 1 else (s if i%4 < 2 else a) if sor == 2 else (r if i%4 < 2 else p)
        if fajta == 2:                                          # a wreath of dots
            return s if sor == 1 else (p if i%2 else a) if sor == 2 else r
        return (s if i%4 < 2 else p) if sor == 1 else a if sor == 2 else (r if i%2 else a)      # a checked rim
    return minta


RAJZOK = {
 'népi': [rajz('piros','zöld','fehér','sárga','piros'),rajz('sárga','piros','fehér','zöld','zöld'),rajz('kék','piros','krém','kék','kék'),rajz('zöld','sárga','fehér','piros','sárga',2),rajz('piros','kék','fehér','piros','kék',3)],
 'kék': [rajz('fehér','kék','fehér','égkék','kék'),rajz('kék','égkék','fehér','kék','kék',1),rajz('égkék','kék','fehér','kék','égkék',2),rajz('sárga','kék','fehér','égkék','kék',3)],
 'eozin': [rajz('sárga','türkiz','zöld','sárga','türkiz'),rajz('türkiz','sárga','kék','türkiz','sárga',1),rajz('narancs','zöld','türkiz','sárga','zöld',2),rajz('piros','sárga','zöld','narancs','sárga',3)],
 'barna': [rajz('krém','sárga','barna','zöld','barna'),rajz('zöld','krém','barna','sárga','sárga',1),rajz('sárga','zöld','barna','krém','zöld',2),rajz('krém','narancs','barna','sárga','narancs',3)],
 'vidám': [rajz('sárga','rózsa','fehér','lila','rózsa'),rajz('piros','sárga','türkiz','fehér','sárga'),rajz('fehér','narancs','sárga','piros','narancs',1),rajz('lila','égkék','fehér','rózsa','lila',2),rajz('sárga','zöld','fehér','narancs','zöld',3)]}
SZÍNEK = {
 'népi': (('fehér','piros','fehér','zöld'),('piros','fehér','sárga','piros'),('zöld','sárga','fehér','zöld'),('krém','kék','krém','piros')),
 'kék': (('fehér','kék','fehér','kék'),('kék','fehér','égkék','kék'),('égkék','fehér','kék','fehér')),
 'eozin': (('türkiz','sárga','zöld','türkiz'),('zöld','sárga','kék','sárga'),('sárga','piros','narancs','sárga'),('kék','türkiz','sárga','kék')),
 'barna': (('barna','sárga','barna','zöld'),('barna','krém','barna','barna'),('zöld','barna','sárga','zöld'),('fekete','fekete','barna','fekete')),
 'vidám': (('sárga','narancs','fehér','sárga'),('rózsa','fehér','lila','rózsa'),('türkiz','fehér','sárga','türkiz'),('narancs','sárga','piros','narancs'))}
FORMÁK = {'váza': ((0,.36),(.05,.38),(.24,.82),(.42,1.),(.6,.8),(.76,.42),(.9,.34),(1.,.56)), 'korsó': ((0,.55),(.05,.58),(.3,1.),(.5,.96),(.7,.5),(.84,.34),(.94,.4),(1.,.36)),
          'kancsó': ((0,.6),(.06,.62),(.3,1.),(.52,.92),(.7,.6),(.84,.54),(.95,.66),(1.,.7)), 'fazék': ((0,.7),(.06,.74),(.36,1.),(.7,.96),(.88,.74),(.94,.84),(1.,.84)),
          'tál': ((0,.4),(.1,.42),(.14,.4),(.45,.72),(.8,.94),(1.,1.)), 'amfora': ((0,.3),(.06,.4),(.1,.24),(.4,.84),(.62,1.),(.78,.7),(.88,.36),(1.,.5))}


def edény(q, u, v, w, h, r, forma, színek, n=10, fül=0):
    """A vessel h high with bands of glaze. fül is the number of handles."""
    f, m = FORMÁK[forma], [M(c) for c in színek]
    kör = [[(u+r*e*cos(tau*i/n),v+r*e*sin(tau*i/n),w+h*z) for i in range(n)] for z,e in f]
    k = len(f)-1
    csop = {}
    for j in range(k):
        csop.setdefault(m[min(len(m)-1,j*len(m)//k)],[]).append(j)
    for név,js in csop.items():
        tól = len(gyökér(q).fs)
        q.add([p for j in js for p in kör[j]+kör[j+1]],[(2*n*e+i,2*n*e+(i+1)%n,2*n*e+n+(i+1)%n,2*n*e+n+i) for e in range(len(js)) for i in range(n)],név)
        sima(q,tól,len(js)*n)
    be = .82 if forma != 'tál' else .55
    alj = [(u+r*f[-1][1]*be*cos(tau*i/n),v+r*f[-1][1]*be*sin(tau*i/n),w+h*(.93 if forma != 'tál' else .5)) for i in range(n)]
    q.add(kör[-1]+alj,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m[-1])
    q.face(alj,'Homály' if forma != 'tál' else m[1])
    for i in range(fül):
        s = 1 if i == 0 else -1
        a, c = f[2][1] if forma != 'amfora' else f[4][1], f[-2][1]
        tag(q,((u+s*r*c*.9,v,w+.93*h),(u+s*r*(c+.62),v,w+.9*h),(u+s*r*(max(a,c)+.42),v,w+.62*h),(u+s*r*.9,v,w+.46*h)),(.1*r,.12*r,.12*r,.1*r),m[0],5,False)


def csempekép(q, u, v, w, nx, ny, a, dől, színek, keret='Fa'):
    """A picture of painted tiles that leans back by dől, with its lower edge at (u, v, w)."""
    s_, c_ = sin(dől), cos(dől)
    P = lambda x,y,h=0.: (u+x,v+y*s_-h*c_,w+y*c_+h*s_)
    A, B, C_, D_ = (M(c) for c in színek)
    W, H, e = nx*a/2, ny*a, .1*a
    q.add([P(-W-e,-e),P(W+e,-e),P(W+e,H+e),P(-W-e,H+e)],[(0,1,2,3)],keret)
    csop = {}
    for i in range(nx):
        for j in range(ny):
            x, y = -W+a*i, a*j
            c = (x+a/2,y+a/2)
            sz = [(x,y),(x+a,y),(x+a,y+a),(x,y+a)]
            for k in range(4):
                p, r_ = sz[k], sz[(k+1)%4]
                m1 = ((p[0]+r_[0])/2,(p[1]+r_[1])/2)
                külső = (i,j) in ((0,0),(nx-1,0),(0,ny-1),(nx-1,ny-1)) or i in (0,nx-1) or j in (0,ny-1)
                csop.setdefault(A if (i+j)%2 == 0 else (D_ if külső else C_),[]).append((p,m1,c))
                csop.setdefault(B if külső else A if (i+j)%2 else C_,[]).append((m1,r_,c))
    for m,hs in csop.items():
        q.add([P(*p,.02) for h in hs for p in h],[(3*i,3*i+1,3*i+2) for i in range(len(hs))],m)


def terítő(q, w, l, szín, szegő, csík):
    """A cloth on the paving with two borders and fringes at its ends."""
    for (a,b_),z,m in (((w/2,l/2),.03,'Ruha '+szegő),((w/2-.16,l/2-.16),.045,'Ruha '+csík),((w/2-.27,l/2-.27),.06,'Ruha '+szín)):
        vs = [(-a+a*i,-b_+b_*j,z) for i in range(3) for j in range(3)]
        q.add(vs,[(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(2) for j in range(2)],m)
    k = round(w/.24)
    for s in (-1,1):
        for i in range(k):
            x = (-w/2+w*(i+.2)/k,-w/2+w*(i+.8)/k)
            p = [(x[0],s*l/2,.03),(x[1],s*l/2,.03),((x[0]+x[1])/2,s*(l/2+.17),.03)]
            q.face(p if s > 0 else [p[1],p[0],p[2]],'Ruha '+szegő)


def polc(q, v, w, stílus, n=16, sorok=3, r0=.4):
    """A rack with three steps of leaning plates, w wide. Its front stands at v."""
    r = sorsolás
    for s in (-1,1):
        gerenda(q,(s*(w/2+.04),v-.12,0.),(s*(w/2+.04),v+.78,.48*sorok+.36),.07,.09,'Fa')
        gerenda(q,(s*(w/2+.04),v+.8,0.),(s*(w/2+.04),v+.76,.48*sorok+.3),.06,.06,'Fa')
    for k in range(sorok):
        y, z = v+.08+.27*k, .1+.58*k
        q.block(0,y,z,w+.1,.26,.05,'Fa világos')
        q.block(0,y-.12,z+.05,w+.1,.03,.07,'Fa')
        m = max(3,round(w/(2.16*r0)))
        for i in range(m):
            rr = r0*r.uniform(.88,1.02)
            tányér(q,((i+.5)/m-.5)*w,y+.02+rr*.36,z+.04+rr*.93,rr,.38,r.choice(RAJZOK[stílus]),n)


def ember(q, felső, nadrág='Ruha barna', ujj=None, szoknya=None, szegély_=None, kötény=None, haj='Fa sötét', kezek=None, kalap=None, mellény=None, kendő=None, ül=False, lép=.12, w=0., bő=.34, bőr='Arc', virág=None, alj=.22):
    """A person of 1.72 m who looks along u. kezek are the places of the right and the left hand, szoknya the colour of a skirt that is bő wide at its hem, alj metres above the ground."""
    j = w+(.45 if ül else .88)
    if ül:
        for v in (-.11,.11):
            tag(q,((0,v,j+.05),(.44,1.1*v,j+.07),(.5,1.1*v,j-.4)),(.115,.095,.06),szoknya or nadrág,4)
    elif szoknya:
        forgatott(q,0,0,[(w+alj,bő),(w+alj+.2,.8*bő),(w+max(.74,alj+.26),.19),(j+.12,.13)],szoknya,10,pi/10,caps=False)
        for v in (-.1,.1):
            tag(q,((0,v,w+alj+.18),(.02,v,w+.04),(.12,v,w+.03)),(.055,.045,.04),'Ruha fehér' if kendő or virág else bőr if alj > .3 else 'Bőr',4)
        if szegély_:
            forgatott(q,0,0,[(w+alj-.01,bő+.012),(w+alj+.09,.915*bő+.012)],szegély_,10,pi/10,caps=False)
        if kötény:
            q.face([(.98*bő,-.14,w+alj+.03),(.98*bő,.14,w+alj+.03),(.165,.075,j+.02),(.165,-.075,j+.02)][::-1],kötény)
    else:
        for v,s in ((-.1,1),(.1,-1)):
            tag(q,((0,v,j+.05),(s*lép*.6,1.1*v,j-.4),(s*lép,1.2*v,w+.04),(s*lép+.12,1.2*v,w+.03)),(.105,.08,.06,.045),nadrág,5)
        forgatott(q,0,0,[(j-.1,.18),(j+.0,.17),(j+.12,.13)],nadrág,8,.3,stretch=1.2,caps=False)
    forgatott(q,0,0,[(j+.08,.125),(j+.3,.135),(j+.5,.135),(j+.6,.05)],mellény or felső,8,.3,stretch=1.42,caps=False)
    for i,v in enumerate((-1,1)):
        m = (kezek or ((.2,-.27,j+.06),(.12,.28,j+.03)))[i]
        o = (0,.2*v,j+.52)
        tag(q,(o,((o[0]+m[0])/2-.02,(o[1]+m[1])/2+.09*v,(o[2]+m[2])/2-.04),m),(.066,.058,.045),ujj or felső,5)
        gömb(q,m,.05,bőr,5)
    forgatott(q,.01,0,[(j+.55,.05),(j+.64,.075),(j+.72,.105),(j+.8,.11),(j+.87,.075),(j+.9,.02)],bőr,8)
    if kendő:
        forgatott(q,-.025,0,[(j+.6,.1),(j+.7,.128),(j+.82,.128),(j+.9,.09),(j+.93,.03)],kendő,8)
        q.block(.1,0,j+.76,.05,.13,.15,bőr)
    else:
        forgatott(q,-.03,0,[(j+(.56 if szoknya else .68),.1),(j+.8,.118),(j+.88,.092),(j+.92,.03)],haj,8)
    if kalap:
        forgatott(q,-.01,0,[(j+.84,.21),(j+.862,.215),(j+.88,.125),(j+.99,.1),(j+1.,.03)],kalap,9)
        if virág:
            gömb(q,(.02,-.13,j+.93),.05,virág,5)
    elif virág:
        for a in (-1.,-.35,.35,1.):
            gömb(q,(.12*cos(a),.13*sin(a),j+.89),.045,virág,5)


NÉP = [city_parts() for _ in range(4)]                          # people in front, in the middle, behind, and the dancers
hányan = [0]
RUHÁK = ('piros','bordó','sárga','zöld','fehér','kék','égkék','rózsa','lila','fehér')
HAJAK = ('Fa sötét','Homály','Bőr','Fa világos','Ruha szürke')


def talaj(b, x, d, fok=0., k=1., z=0.):
    """Axes in real metres for something that stands on the square at (x, d). fok is where it looks: 0 to the right, pi/2 away from us."""
    return Keret(b,x,d,lejt(d)+z,fok,k*lépték(d))


def valaki(x, d, fok=0., k=1., r=sorsolás, **más):
    """Somebody in clothes of their own at (x, d). fok is where they look."""
    nő = más.pop('nő',r.random() < .52)
    más.setdefault('felső','Ruha '+r.choice(RUHÁK))
    if nő and r.random() < .8:
        más.setdefault('szoknya','Ruha '+r.choice(RUHÁK))
        más.setdefault('bő',r.uniform(.24,.34))
        más.setdefault('alj',r.choice((.22,.46,.5,.52)))
    más.setdefault('nadrág','Ruha '+r.choice(('kék','barna','szürke','fekete','kék')))
    más.setdefault('haj',r.choice(HAJAK))
    más.setdefault('bőr',r.choice(('Arc','Arc','Arc barna')))
    if not nő and r.random() < .3:
        más.setdefault('kalap',r.choice(('Szalma','Ruha barna','Szalma')))
    hányan[0] += 1
    ember(talaj(NÉP[0 if d < -31. else 1 if d < -13. else 2],x,d,fok,k*r.uniform(.98,1.08)),**más)


VÁSÁR = [city_parts() for _ in range(3)]                        # stands in front, in the middle, and carts and cafés


def ernyő(q, u, v, szín, r=1.5, h=2.5, másik='fehér', n=12):
    """A big parasol in two colours."""
    q.vertical(u,v,0.,h+.14,.035,'Fa világos',n=5)
    P = [(u+r*cos(tau*i/n+.2),v+r*sin(tau*i/n+.2),h-.46) for i in range(n)]
    for i in range(n):
        a, c = P[i], P[(i+1)%n]
        m = 'Ponyva '+(szín if i%2 else másik)
        q.face([a,c,(u,v,h)],m)
        q.face([c,a,(u,v,h-.03)],m)
        e, o = (a[0],a[1],a[2]-.16), (c[0],c[1],c[2]-.16)
        q.face([e,o,c,a],m)
    gömb(q,(u,v,h+.17),.05,'Arany',6)


def stand(x, d, fok, stílus, szín, szegő, csík, w=5.2, l=3.3, fajta='tányér', ernyős=None, k=1.):
    """A potter's place on a cloth: a rack with plates or pictures of tiles at the back, vases in the middle, bowls and plates in front."""
    r = sorsolás
    b = VÁSÁR[0 if d < -31. else 1]
    kk = lépték(d)*k
    T = Terepen(b,x,d,.0,fok,kk)
    q = Keret(b,x,d,lejt(d),fok,kk)
    közel = d < -31.
    n = 16 if közel else 12
    terítő(T,w,l,szín,szegő,csík)
    if fajta == 'csempe':
        for i,(u,a) in enumerate(((-1.62,.3),(-.05,.34),(1.6,.3))):
            z = SZÍNEK[stílus][i%len(SZÍNEK[stílus])]
            csempekép(q,u,l/2-1.05,.1,4 if i != 1 else 5,5 if i != 1 else 6,a*.95,.3,z)
            gerenda(q,(u,l/2-.05,.05),(u,l/2-.62,1.3),.07,.07,'Fa')
    elif fajta == 'váza':
        for i in range(6):
            h = (.95,1.2,.85,1.1,1.3,.9)[i]*1.15
            edény(q,-w/2+.55+(w-1.1)*i/5,l/2-.62+.1*(i%2),.06,h,.36*h**.6,('váza','amfora','kancsó','amfora','váza','korsó')[i],r.choice(SZÍNEK[stílus]),12 if közel else 9,(0,2,1,2,0,1)[i])
    else:
        polc(q,l/2-1.15,w-1.,stílus,n)
    m = 7 if fajta != 'váza' else 8
    for i in range(m):                                          # a row of vases and jugs
        h = r.uniform(.5,.8)
        edény(q,((i+.5)/m-.5)*(w-.7)+r.uniform(-.05,.05),-l/2+1.42+r.uniform(-.08,.08),.06,h,.27*(h/.6)**.5,r.choice(('váza','korsó','kancsó','fazék','váza')),r.choice(SZÍNEK[stílus]),10 if közel else 8,r.choice((0,1,1)))
    m = 6
    for i in range(m):                                          # plates and bowls that lie in front
        u = ((i+.5)/m-.5)*(w-.7)
        if i%3 == 1:
            edény(q,u,-l/2+.66,.06,.26,.36,'tál',r.choice(SZÍNEK[stílus]),12 if közel else 9)
        else:
            tányér(q,u,-l/2+.66+.04*(i%2),.22,.38,1.08,r.choice(RAJZOK[stílus]),n)
    if ernyős:
        ernyő(q,.1,l/2-.1,ernyős,1.9,3.05)
        lámpák.append(('Vásár',q.pont(0,l/2-1.2,2.3),20.*kk,.14,'ffbe74'))
    elif d > -46.:                                              # a small lamp on the paving that shines on the goods
        lámpák.append(('Vásár',q.pont(0,-l/2-.7,1.5),30.*kk*kk,.12,'ffc27c',q.pont(0,l/2-.8,.7)))
    a, c, _ = q.pont(-w/2-.25,l/2-1.,0.)                        # the potter beside the rack
    valaki(a,c,fok-pi/2+.5+r.uniform(-.3,.3),kötény='Ruha fehér' if r.random() < .5 else 'Ruha kék',felső='Ruha '+r.choice(('fehér','fehér','kék')),kezek=((.3,-.16,1.05),(.3,.16,1.1)))
    szabad.reserve(x,d,w*kk+.1,l*kk+.1,fok,fixed=True)
    return q


def fazekas(x, d, fok, k=1.05):
    """A potter at his wheel, with a jug that grows between his hands."""
    b = VÁSÁR[0]
    q = talaj(b,x,d,fok,k)
    q.block(.62,0,.36,.9,1.1,.08,'Fa')
    for u in (.24,1.):
        for v in (-.46,.46):
            q.block(u,v,.17,.08,.08,.36,'Fa sötét')
    lathe(q,.62,0,[(.08,.36),(.14,.36)],'Fa világos',14)
    q.vertical(.62,0,.1,.5,.04,'Vas',n=5)
    lathe(q,.62,0,[(.5,.27),(.54,.27)],'Fa világos',14)
    forgatott(q,.62,0,[(.54,.12),(.6,.18),(.72,.2),(.86,.12),(.95,.1),(1.,.13)],'Cserép világos',12)
    q.block(-.1,0,.2,.4,.5,.42,'Fa')
    ember(q,'Ruha fehér','Ruha kék',ül=True,kötény=None,mellény='Ruha barna',kezek=((.6,-.19,.8),(.6,.19,.78)),kalap='Szalma',haj='Ruha szürke')
    for i in range(3):
        edény(q,.9,.3-.3*i,.4,.22,.09,'korsó',('narancs','krém'),7)
    hányan[0] += 1


# Left and right of the lane, from the mosque towards us.
STANDOK = (  # X, d, turn, style, cloth, hem, stripe, kind, parasol
 (-5.6,-25.2,.12,'eozin','bordó','sárga','fehér','váza',None), (-12.6,-26.2,.25,'kék','fehér','kék','égkék','tányér','kék'),
 (5.4,-30.2,-.14,'vidám','kék','fehér','sárga','csempe',None), (12.4,-30.8,-.26,'népi','zöld','fehér','piros','tányér','zöld'),
 (-5.7,-31.,.14,'népi','fehér','piros','zöld','tányér',None), (-13.,-32.2,.26,'barna','sárga','bordó','fehér','váza',None),
 (5.5,-36.2,-.14,'kék','piros','fehér','kék','tányér',None), (12.6,-37.,-.28,'eozin','fehér','zöld','sárga','csempe',None),
 (-5.8,-37.1,.15,'vidám','zöld','sárga','fehér','csempe',None), (-13.2,-38.6,.28,'eozin','kék','fehér','sárga','tányér','piros'),
 (5.7,-42.8,-.15,'eozin','bordó','sárga','fehér','váza',None), (-5.9,-43.8,.15,'barna','fehér','barna','sárga','tányér',None), (12.9,-44.,-.28,'barna','égkék','fehér','kék','tányér','sárga'),
 (5.9,-50.4,-.15,'népi','zöld','fehér','piros','tányér',None), (-6.,-51.4,.15,'kék','sárga','kék','fehér','váza',None))
for X,d,fok,stílus,szín,szegő,csík,fajta,ernyős in STANDOK:
    stand(téren(X,d),d,fok,stílus,szín,szegő,csík,fajta=fajta,ernyős=ernyős)
fazekas(téren(.9,-33.8),-33.8,-1.9)
szabad.reserve(téren(.9,-33.8),-34.2,1.6,1.8,fixed=True)

# ---------------------------------------------------------------------------------------------------------------------
group('21  •  Néptánc')


def táncos(x, d, fok, férfi, szín, i):
    """One dancer of the ring, hand in hand with both neighbours. fok is where the dancer looks."""
    q = talaj(NÉP[3],x,d,fok,1.3)
    kéz = ((.12,-.76,1.36),(.12,.76,1.36))
    if férfi:
        ember(q,'Ruha fehér','Ruha fekete' if i%4 else 'Ruha fehér',mellény='Ruha fekete' if i%4 else 'Ruha kék',kalap='Ruha fekete',virág='Ruha piros',haj='Homály',kezek=kéz,lép=.2 if i%4 else -.18)
    else:
        ember(q,'Ruha fehér',szoknya='Ruha '+szín,szegély_='Ruha '+('fehér' if szín != 'fehér' else 'piros'),kötény='Ruha '+('fekete' if szín in ('piros','fehér') else 'fehér'),mellény='Ruha fekete' if i%4 else 'Ruha bordó',
              virág='Ruha piros' if i%4 else 'Ruha sárga',haj='Fa sötét' if i%3 else 'Fa világos',kezek=kéz,bő=.58,alj=.34)
    hányan[0] += 1


def körtánc():
    """Eight pairs in a ring, a couple that turns in its middle, and four musicians."""
    x, d = TÁNC
    n = 16
    for i in range(n):
        a = tau*i/n+.1
        sk = lépték(d)
        X, Y = 5.9*cos(a), 5.9*sin(a)
        táncos(x+X*sk,d+Y*lépték(d+.5*Y*sk),a+pi+.18,i%2 == 0,('piros','zöld','fehér','kék','piros','sárga','fehér','bordó')[i//2],i)
    q = talaj(NÉP[3],x,d,.7,1.34)
    ember(Keret(q,-.34,0,0,0.),'Ruha fehér','Ruha fekete',mellény='Ruha piros',kalap='Ruha fekete',virág='Ruha piros',haj='Homály',kezek=((.2,-.3,2.05),(.5,.12,1.2)),lép=.24)
    ember(Keret(q,.42,.06,0,pi),'Ruha fehér',szoknya='Ruha piros',szegély_='Ruha fehér',kötény='Ruha fekete',mellény='Ruha fekete',virág='Ruha sárga',haj='Fa világos',kezek=((.3,-.34,1.2),(.22,.36,2.02)),bő=.68,alj=.36)
    hányan[0] += 2
    p = talaj(NÉP[3],*ZENE,-.34,1.12)                           # the band on a low stage
    p.block(0,0,.1,1.9,5.,.3,'Fa')
    p.block(0,0,.26,2.,5.1,.04,'Fa világos')
    for v,mi in ((-1.8,'hegedű'),(-.6,'hegedű'),(.6,'klarinét'),(1.75,'bőgő')):
        f = Keret(p,.1,v,.28)
        h = .88
        kezek = {'hegedű':((.42,-.16,1.38),(.42,.3,1.42)), 'klarinét':((.34,-.06,1.18),(.3,.06,1.32)), 'bőgő':((.42,-.2,1.02),(.36,.16,1.66))}[mi]
        ember(f,'Ruha fehér','Ruha fekete',mellény='Ruha bordó',kalap='Ruha fekete' if v < 1. else None,haj='Homály',kezek=kezek,lép=.03)
        if mi == 'hegedű':
            tag(f,((.12,.12,1.44),(.26,.18,1.44),(.36,.24,1.44)),((.09,.03),(.06,.03),(.09,.03)),'Donga sötét',6)
            f.tube((.36,.24,1.45),(.58,.34,1.46),.018,'Homály',n=4)
            f.tube((.44,-.18,1.4),(.2,.34,1.52),.01,'Szalma',n=3)
        elif mi == 'klarinét':
            tag(f,((.12,0,1.5),(.36,0,1.24),(.48,0,1.1),(.52,0,1.06)),(.02,.024,.03,.05),'Homály',6)
        else:
            tag(f,((.44,.06,.12),(.45,.06,.4),(.44,.06,.72),(.43,.06,.96),(.42,.06,1.18)),((.32,.1),(.36,.12),(.23,.1),(.27,.1),(.06,.05)),'Donga sötét',8)
            f.tube((.42,.06,1.14),(.36,.06,1.86),.03,'Homály',n=5)
        hányan[0] += 1
    szabad.reserve(x,d,6.8,6.8,fixed=True)
    szabad.reserve(*ZENE,1.4,2.6,fixed=True)


TÁNC, ZENE = (5.0,-14.9), (.95,-12.9)
körtánc()

# ---------------------------------------------------------------------------------------------------------------------
group('22  •  Borosszekér, virágosok, kávéház')
for név,a,b in (('Ló barna','8a5232','613821'), ('Ló pej','a8683c','7a4727'), ('Ló szürke','e6dccb','bfb3a0')):
    surface(név,a,.55,texture=(b,(3.,3.,3.),.004))


def kerék(q, u, v, z, r, m='Fa', küllő='Fa világos', n=14):
    """A spoked wheel with an iron tyre in the plane v = const."""
    R = [[(u+a*cos(tau*i/n),v+b,z+a*sin(tau*i/n)) for i in range(n)] for a,b in ((r,-.05),(r,.05),(.84*r,.05),(.84*r,-.05))]
    for k,(a,b) in enumerate(zip(R,R[1:]+R[:1])):
        q.add(a+b,[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],'Vas' if k == 0 else m)
    for i in range(5):
        c, s = .86*r*cos(pi*i/5), .86*r*sin(pi*i/5)
        gerenda(q,(u-c,v,z-s),(u+c,v,z+s),.045,.05,küllő)
    q.block(u,v,z,.2*r+.05,.17,.2*r+.05,m)


def hordó(q, u, v, w=0., r=.27, h=.8):
    """A standing barrel."""
    forgatott(q,u,v,[(w,.82*r),(w+.25*h,.97*r),(w+.5*h,r),(w+.75*h,.97*r),(w+h,.82*r),(w+h-.03,.72*r)],'Donga',12)
    for t in (.1,.3,.7,.9):
        s = 1.-.18*(2*t-1)**2
        lathe(q,u,v,[(w+(t-.028)*h,(s+.014)*r),(w+(t+.028)*h,(s+.014)*r)],'Vas',12,caps=False)


def fekvő_hordó(q, u0, u1, v, z, r, n=16, abroncs='Vas'):
    """A barrel that lies along u, with hoops and a sunken head at both ends."""
    os = [(t,r*(1.-.17*(2*t-1)**2)) for t in (0.,.16,.33,.5,.67,.84,1.)]
    P = lambda t,a: [(u0+(u1-u0)*t,v+a*cos(tau*i/n),z+a*sin(tau*i/n)) for i in range(n)]
    tól = len(gyökér(q).fs)
    for (t,a),(s,b) in zip(os,os[1:]):
        q.add(P(t,a)+P(s,b),[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'Donga')
    sima(q,tól,len(gyökér(q).fs)-tól)
    for t,e in ((0.,-1),(1.,1)):
        g = P(t-.025*e,.77*r)
        q.face(g if e > 0 else g[::-1],'Donga sötét')
        q.add(P(t,.83*r)+g,[(i,(i+1)%n,n+(i+1)%n,n+i)[::e] for i in range(n)],'Donga')
        gömb(q,(u0+(u1-u0)*(t+.012*e),v,z-.5*r),.06*r+.02,'Arany',6)
    for t in (.05,.24,.76,.95):
        a = r*(1.-.17*(2*t-1)**2)+.018*r
        q.add(P(t-.02,a)+P(t+.02,a),[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],abroncs)


def szerszám(q, szín):
    """Collar, girth, blanket, reins and a tuft of red wool."""
    tag(q,((.78,0,1.04),(.7,-.3,1.3),(.72,-.25,1.66),(.76,0,1.84),(.72,.25,1.66),(.7,.3,1.3),(.78,0,1.04)),(.06,.075,.075,.06,.075,.075,.06),szín,5)
    for s in (-1,1):
        for a,z0,z1,m in ((.4,.98,1.18,szín),(.415,.93,1.0,'Ruha sárga')):
            f = [(-.62,s*a,z0),(.34,s*a,z0),(.34,s*a,z1),(-.62,s*a,z1)]
            q.face(f if s < 0 else f[::-1],m)
        f = [(-.62,s*.42,1.17),(.34,s*.42,1.17),(.34,s*.2,1.58),(-.62,s*.2,1.6)]
        q.face(f if s < 0 else f[::-1],szín)
        q.tube((.7,s*.32,1.3),(-1.9,s*.4,.95),.022,'Bőr',n=3)
        q.tube((1.6,s*.1,1.76),(.72,s*.26,1.72),.016,'Bőr',n=3)
    q.face([(-.62,-.2,1.6),(.34,-.2,1.58),(.34,.2,1.58),(-.62,.2,1.6)],szín)
    gömb(q,(1.24,0,2.3),.09,'Ruha piros',6,.13)


def borosszekér(x, d, fok, k=1.18):
    """The wine cart from the Villány side: barrels on a long cart, two horses, the vintner on his seat and a customer with a jug."""
    b = VÁSÁR[1]
    q = talaj(b,x,d,fok,k)
    for u in (-1.15,1.15):
        for v in (-.74,.74):
            r = .46 if u > 0 else .56
            kerék(q,u,v,r,r,'Ruha piros' if u > 0 else 'Ruha piros','Ruha sárga')
        q.block(u,0,.5,.1,1.48,.1,'Fa sötét')
    q.block(0,0,.78,3.3,1.25,.1,'Fa világos')
    for v in (-.64,.64):
        for z in (.92,1.14):
            q.block(-.12,v,z,3.,.05,.13,'Fa')
        for u in (-1.6,-.62,.36,1.3):
            q.block(u,1.06*v,1.,.07,.06,.52,'Fa sötét')
    for i,(u,v) in enumerate(((-1.28,-.3),(-1.28,.3),(.12,-.3),(.12,.3))):
        hordó(q,u,v,.83,.29,.88)
    fekvő_hordó(q,-1.,-.14,-.3,1.13,.3)
    fekvő_hordó(q,-1.,-.14,.3,1.13,.3)
    fekvő_hordó(q,-1.02,-.1,0.,1.64,.3)
    for i in range(7):                                          # vine leaves and ribbons on the rail
        gömb(q,(-1.5+.48*i,-.72,1.2-.05*(i%2)),.085,('Ruha zöld','Ruha piros','Ruha sárga')[i%3],6)
    q.block(1.02,0,1.16,.34,1.1,.08,'Fa')
    ember(Keret(q,.98,-.22,.74,0.),'Ruha fehér','Ruha fekete',ül=True,mellény='Ruha kék',kalap='Ruha fekete',kezek=((.45,-.15,.75),(.45,.15,.75)))
    ember(Keret(q,.98,.24,.74,0.),'Ruha fehér',szoknya='Ruha zöld',ül=True,mellény='Ruha bordó',kendő='Ruha piros',kezek=((.35,-.12,.7),(.35,.12,.7)))
    q.tube((1.5,0,.62),(4.6,0,.95),.04,'Fa',n=5)
    for v,m in ((-.48,'Ló barna'),(.48,'Ló pej')):
        g = Keret(q,3.45,v,0,0.)
        ló(g,m,'Homály',LÉP)
        szerszám(g,'Ruha zöld')
    ember(Keret(q,-2.3,-.5,0.,.35),'Ruha fehér','Ruha barna',mellény='Ruha barna',kalap='Szalma',kezek=((.42,-.12,1.15),(.4,.16,1.2)))
    edény(q,-1.88,-.42,1.05,.34,.13,'korsó',('barna','sárga','barna','barna'),8,1)
    hordó(q,-2.15,.62,0.,.34,.95)
    edény(q,-2.15,.62,.95,.3,.11,'kancsó',('zöld','sárga','zöld','zöld'),8,1)
    ember(Keret(q,-2.75,.75,0.,-.2),'Ruha égkék',szoknya='Ruha bordó',kezek=((.42,-.12,1.2),(.4,.16,1.05)))
    hányan[0] += 4
    c, s = cos(fok)*k*lépték(d), sin(fok)*k*lépték(d)
    szabad.reserve(x+1.3*c,d+1.3*s,8.*k*lépték(d),2.2*k*lépték(d),fok,fixed=True)


borosszekér(5.65,-22.9,pi+.16)


SZIROM = ('e23a3c','f7f3ec','f5bd3a','ee8aa5','7d58b4','e8763a','f7dc6c','c33d78','5f8c3c','3f6d33','d94f6d','8fb4e2')
sztuka = np.random.default_rng(1543)
FEL = np.array((0.,0.,1.))
SZIRMOK = Batch([foliage('Szirom '+h,h) for h in SZIROM])


def rakd(köteg, sarkok, tónusok):
    """Add quads given as an array (n, 4, 3) in camera-local metres."""
    tól, n = len(köteg.vs), len(sarkok)
    p = np.asarray(sarkok,float).reshape(-1,3)
    köteg.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    köteg.fs.extend((k,k+1,k+2,k+3) for k in range(tól,tól+4*n,4))
    köteg.ids.extend(np.asarray(tónusok).tolist())


def csokor(c, r, h, szín, n=26, zöld=(8,9)):
    """A bunch of flowers: green leaves below and small blossoms over a dome. c is the middle of its foot in camera-local metres."""
    c = np.asarray(c,float)
    a, t = 2.39996*np.arange(n)+sztuka.uniform(0,tau), (np.arange(n)+.5)/n
    ki = np.stack((np.cos(a)*np.sqrt(t),np.sin(a)*np.sqrt(t),0*a),1)
    p = c+ki*r+FEL*(h*(1.-.55*t))[:,None]
    nor = egység(ki*.9+FEL+sztuka.uniform(-.15,.15,(n,3)))
    e1 = egység(np.cross(nor,FEL+.01))
    e2, g = np.cross(nor,e1), (r*sztuka.uniform(.22,.32,n))[:,None]
    rakd(SZIRMOK,np.stack((p-e1*g,p-e2*g,p+e1*g,p+e2*g),1),np.where(sztuka.random(n) < .14,sztuka.choice(zöld,n),sztuka.choice(szín,n)))
    m = 9
    a = tau*np.arange(m)/m+.3
    ki, bok = np.stack((np.cos(a),np.sin(a),0*a),1), np.stack((-np.sin(a),np.cos(a),0*a),1)
    rakd(SZIRMOK,np.stack((c+ki*.2*r,c+ki*.8*r-bok*.3*r+FEL*.45*h,c+ki*1.22*r+FEL*.4*h,c+ki*.8*r+bok*.3*r+FEL*.45*h),1),sztuka.choice(zöld,m))


def virágos(x, d, fok, ernyő_='rózsa', k=1.15, n=7):
    """A flower stall: steps full of buckets under a big parasol, and the woman who sells them."""
    b = VÁSÁR[0 if d < -31. else 1]
    q = talaj(b,x,d,fok,k)
    span = TreeSpan(x,d,lejt(d),SZIRMOK)
    r = sorsolás
    for s in range(3):
        q.block(0,-.55+.5*s,.12+.26*s,3.3,.5,.26,'Fa')
        for i in range(n):
            u, v, w = ((i+.5)/n-.5)*3.1,-.55+.5*s,.25+.26*s
            forgatott(q,u,v,[(w,.13),(w+.3,.18),(w+.31,.16)],('Ónvödör','Máz zöld','Ónvödör','Máz kék')[(i+s)%4],8)
            szín = ((0,0,10),(1,1,6),(2,6),(3,3,1),(4,4,11),(5,2),(7,3),(11,1))[(3*i+5*s+n)%8]
            csokor(q.pont(u,v,w+.28),.25*q.k,.34*q.k,szín)
    for s in range(3):
        q.block(0,-.55+.5*s,.125*s-.02,3.24,.44,.25*s+.02,'Fa sötét')
    if ernyő_:
        ernyő(q,.2,.85,ernyő_,1.7,2.75)
    ember(Keret(q,1.95,.1,0.,-pi/2-.3),'Ruha fehér',szoknya='Ruha zöld',kötény='Ruha rózsa',kendő='Ruha sárga',kezek=((.36,-.1,1.12),(.36,.12,1.12)))
    csokor(q.pont(2.02,-.32,1.16),.2*q.k,.3*q.k,(0,3,1))
    hányan[0] += 1
    span.finish()
    lámpák.append(('Virágos',q.pont(0,-.9,2.2),24.*q.k,.14,'ffbe74'))
    szabad.reserve(x,d,3.8*q.k,2.3*q.k,fok,fixed=True)


surface('Ónvödör','b9bfc2',.35,.6)
for x,d,fok,e in ((-5.3,-8.9,.5,'piros'),(-6.3,-12.6,.62,'sárga'),(8.0,-11.2,-.55,'zöld'),(téren(-9.6,-34.6),-34.6,.42,None),(téren(9.4,-39.9),-39.9,-.4,'égkék')):
    virágos(x,d,fok,e,1.1 if d < -30. else 1.2,6 if d < -30. else 7)


def asztal(x, d, vendég=3, ernyő_=None, r=sorsolás, k=1.08):
    """A café table with guests, a jug of wine and glasses."""
    b = VÁSÁR[2]
    q = talaj(b,x,d,r.uniform(0,tau),k)
    lathe(q,0,0,[(.71,.5),(.75,.52),(.77,.5)],'Ruha '+r.choice(('fehér','piros','fehér')),12)
    q.vertical(0,0,0.,.71,.05,'Vas',n=5)
    lathe(q,0,0,[(-.02,.3),(.04,.26)],'Vas',8)
    edény(q,.12,.05,.77,.26,.08,'kancsó',r.choice((('zöld','sárga','zöld','zöld'),('fehér','kék','fehér','kék'))),7,1)
    for i in range(3):
        a = 2.1*i+.8
        lathe(q,.3*cos(a),.3*sin(a),[(.77,.035),(.88,.045)],('Ruha bordó','Máz fehér','Ruha sárga')[i],6)
    for i in range(vendég):
        a = tau*i/max(vendég,1)+r.uniform(-.25,.25)
        g = Keret(q,.92*cos(a),.92*sin(a),0.,a+pi)
        g.block(-.02,0,.42,.42,.42,.05,'Vessző')
        g.block(-.22,0,.68,.05,.42,.5,'Vessző')
        for m in (-.17,.17):
            for u in (.15,-.2):
                g.block(u,m,.2,.04,.04,.4,'Vas')
        nő = r.random() < .5
        ember(g,'Ruha '+r.choice(RUHÁK),'Ruha '+r.choice(('kék','barna','szürke','fehér')),haj=r.choice(HAJAK),ül=True,szoknya='Ruha '+r.choice(RUHÁK) if nő else None,kalap='Szalma' if r.random() < .25 else None,kezek=((.42,-.16,.84),(.4,.16,.84)))
        hányan[0] += 1
    if ernyő_:
        ernyő(q,0,0,ernyő_,1.5,2.5)
    szabad.reserve(x,d,2.7*q.k,2.7*q.k,fixed=True)


ASZTALOK = [(12.6,-35.2,'zöld'),(16.4,-34.4,None),(11.6,-38.9+3.4,None),(15.2,-38.2,'piros'),(18.9,-37.2,'sárga'),(12.9,-43.4,None),(16.6,-42.4,'zöld'),(20.,-41.6,None),(13.8,-47.6,'piros'),(18.2,-47.,None),
            (-17.4,-29.4,'piros'),(-21.,-28.,None),(-24.6,-29.6,'zöld'),(-18.6,-33.6,None),(-22.6,-33.2,'sárga'),(-26.4,-34.4,None),(-18.4,-43.2,'piros'),(-22.2,-42.6,None),(-26.,-41.4,'zöld'),(-19.6,-47.8,None),(-24.,-47.4,'sárga'),
            (17.6,-9.,'piros'),(18.6,-13.,'zöld'),(18.2,-17.4,None),(18.8,-21.4,'sárga'),(-22.6,-9.4,None),(-22.4,-12.8,None),(-22.8,-16.2,None)]
for i,(X,d,e) in enumerate(ASZTALOK):
    if szabad.fits(téren(X,d),d,1.2*lépték(d),1.2*lépték(d)):
        asztal(téren(X,d),d,2+i%3,e)


def nép():
    """Visitors in the lane, round the dancers and the fountain, before the mosque and in front of the houses."""
    r = sorsolás
    for i in range(24):                                         # they watch the dancers
        a = tau*i/24+r.uniform(-.08,.08)
        x, d = TÁNC[0]+4.05*cos(a)*r.uniform(.98,1.1), TÁNC[1]+3.75*sin(a)*r.uniform(.98,1.1)
        if (sin(a) < -.2 and abs(cos(a)) < .72) or not szabad.fits(x,d,.18,.18):
            continue
        valaki(x,d,a+pi+r.uniform(-.2,.2),kezek=((.32,-.06,1.28),(.32,.06,1.28)) if i%3 == 0 else None)
        szabad.reserve(x,d,.3,.3,fixed=True)
    for i in range(700):
        if hányan[0] > 172:
            break
        d = -r.uniform(-1.,54.)
        X = r.uniform(-3.,3.) if d < -23. and r.random() < .72 else r.uniform(-23.,21.)
        x = téren(X,d)
        if abs(x) > lens.reach(d) or not szabad.fits(x,d,.34*lépték(d)*2.,.34*lépték(d)*2.):
            continue
        fok = r.choice((pi/2,-pi/2,pi/2))+r.uniform(-.7,.7) if abs(X) < 2. else r.uniform(0,tau)
        k = r.uniform(.62,.74) if r.random() < .13 else 1.
        valaki(x,d,fok,k,kezek=((.26,-.2,.98),(.3,.18,1.12)) if r.random() < .3 else None)
        szabad.reserve(x,d,.62*lépték(d),.62*lépték(d),fixed=True)
        if r.random() < .4:                                     # somebody walks along
            s = .55*lépték(d)
            x1, d1 = x-s*sin(fok), d+s*cos(fok)
            valaki(x1,d1,fok+r.uniform(-.15,.15))
            szabad.reserve(x1,d1,.6*lépték(d),.6*lépték(d),fixed=True)
    for d in np.linspace(-48.,-24.,9):                          # customers who bend over the goods
        for s in (-1,1):
            X = s*(2.75+r.uniform(0.,.3))
            x = téren(X,float(d))
            if szabad.fits(x,float(d),.2,.2):
                valaki(x,float(d),(pi if s < 0 else 0.)+r.uniform(-.5,.5),kezek=((.42,-.12,1.02),(.42,.14,1.1)))
    b = city_parts()                                            # pigeons
    for i in range(46):
        a, l = r.uniform(0,tau), r.uniform(4.3,6.4)
        x, d = KÚT[0]+l*cos(a), KÚT[1]+.86*l*sin(a)
        if i > 26:
            x, d = -.4+r.gauss(0,1.5),-9.2+r.gauss(0,.8)
        if not szabad.fits(x,d,.1,.1):
            continue
        q = talaj(b,x,d,r.uniform(0,tau),1.5)
        m = r.choice(('Ruha szürke','Ruha fehér','Ólom'))
        tag(q,((-.2,0,.1),(-.06,0,.12),(.08,0,.13),(.13,0,.19)),((.04,.02),(.06,.05),(.055,.055),(.03,.03)),m,5)
        gömb(q,(.15,0,.22),.032,m,5)
    kész(b,'Galambok')


nép()

# ---------------------------------------------------------------------------------------------------------------------
group('30  •  Platánok és fügefák')
LOMB = ('3f6b2c','568838','74a346','94bd58','b4d071',                          # 0-4 plane trees in the fresh green of May
        '35592f','4a7638','668f43','86aa52',                                     # 5-8 fig trees and laurel
        '2c4a30','3b603a','4e7746',                                              # 9-11 cypresses
        '7c9168','98a97c','b6c197')                                              # 12-14 olive and almond
LEVELEK, TÖRZSEK = Batch([foliage('Lomb '+h,h) for h in LOMB]), city_parts()
surface('Platánkéreg','c9c0a4',.85,texture=('7f7a5c',(2.4,2.4,1.2),.012))
surface('Fügekéreg','a39a8a',.85,texture=('6f675a',(3.,3.,1.),.012))
surface('Kéreg','6a5646',.88,texture=('453629',(3.,3.,1.),.015))


def bokréták(c, r, h, n, tónus, szár=2, belül=.3, lóg=0., széles=1.):
    """Tufts of pointed leaves that spread from their centres c (m, 3), each r wide and h high. lóg lets them hang."""
    c, tónus, m = np.asarray(c,float), np.array(tónus), len(c)
    r, h = (np.broadcast_to(np.asarray(q,float),(m,))[:,None,None] for q in (r,h))
    a = sztuka.uniform(0,tau,(m,1))+2.39996*np.arange(n)[None,:]
    u = (1.-2.*(np.arange(n)+.5)/n)[None,:]+sztuka.uniform(-.1,.1,(m,n))
    ki, bok, U, p = np.stack((np.cos(a),np.sin(a),0*a),-1), np.stack((-np.sin(a),np.cos(a),0*a),-1), u[...,None], c[:,None,:]
    csúcs = p+ki*r*np.sqrt(np.clip(1.-.8*U*U,0.,1.))+FEL*h*(U-lóg)
    alja = p+(csúcs-p)*belül
    mid, t = alja+(csúcs-alja)*.52+FEL*.1*h*(1.-belül), bok*r*(1.-.8*belül)*sztuka.uniform(.2,.33,(m,n,1))*széles
    rakd(LEVELEK,np.stack((alja,mid-t,csúcs,mid+t),-2).reshape(-1,4,3),np.where(u > .12,sztuka.choice(tónus[1:],(m,n)),sztuka.choice(tónus[:2],(m,n))).ravel())
    for _ in range(szár):
        q = p+(csúcs-p)*sztuka.uniform(.35,1.05,(m,n,1))
        e = q+(ki*.3+bok*sztuka.choice((-.42,.42),(m,n,1))+FEL*(sztuka.uniform(-.3,.24,(m,n,1))-.7*lóg))*r
        w, k = egység(np.cross(e-q,FEL))*r*sztuka.uniform(.1,.17,(m,n,1))*széles, q+(e-q)*.6+FEL*.05*r
        rakd(LEVELEK,np.stack((q,k-w,e,k+w),-2).reshape(-1,4,3),np.where(u > -.1,sztuka.choice(tónus[1:],(m,n)),sztuka.choice(tónus[:2],(m,n))).ravel())


def mag(x, d, z, h, r, tól, tónus):
    """The dark heart of a crown, so that the light does not shine straight through."""
    w = [[xyz(x+r*q*cos(j*tau/6),d+r*q*sin(j*tau/6),z+h*(tól+(1-tól)*c)) for j in range(6)] for c,q in ((.1,.4),(.42,.72),(.78,.42))]
    for a,b in zip(w,w[1:]):
        for j in range(6):
            LEVELEK.face([a[j],a[(j+1)%6],b[(j+1)%6],b[j]],tónus)
    LEVELEK.face(w[2],tónus)


def platán(x, d, h, k=46, széles=1., tónus=(0,1,2,3,4)):
    """A plane tree: a pale mottled trunk that forks into rising branches under a broad crown."""
    z = lejt(d)
    span = TreeSpan(x,d,z,LEVELEK,TÖRZSEK)
    TÖRZSEK.tube((x,d,z-.1),(x+.01*h,d,z+.36*h),.034*h,'Platánkéreg',.026*h,8)
    j = np.arange(k)
    t, a = (j+.5)/k, 2.39996*j+sztuka.uniform(0,tau)
    w = széles*h*.36*np.sin(pi*(.16+.76*t))*np.where(j%4,1.,.52)*sztuka.uniform(.8,1.16,k)
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+h*(.36+.56*t)),1)
    for i in range(0,k,6):
        g = c[i].tolist()
        f = (x+(g[0]-x)*.45,d+(g[1]-d)*.45,z+h*.36+(g[2]-z-h*.36)*.62)
        TÖRZSEK.tube((x+.01*h,d,z+.3*h),f,.016*h,'Platánkéreg',.011*h,5)
        TÖRZSEK.tube(f,tuple(g),.011*h,'Platánkéreg',.004*h,4)
    mag(x,d,z,h,.27*h*széles,.32,tónus[0])
    e = h*sztuka.uniform(.1,.145,k)*(46./k)**.4
    bokréták(c,e*széles*1.12,e,9,tónus,2,.3,.0,1.15)
    span.finish()


def füge(x, d, h, z=0., k=20, törzs=3):
    """A fig tree: several grey stems from one foot and big lobed leaves, each of three blades."""
    z = lejt(d)+z
    span = TreeSpan(x,d,z,LEVELEK,TÖRZSEK)
    tónus = np.array((5,6,7,8,8))
    a0 = sztuka.uniform(0,tau)
    for i in range(törzs):
        a = a0+tau*i/törzs
        TÖRZSEK.tube((x+.03*h*cos(a),d+.03*h*sin(a),z-.05),(x+.13*h*cos(a),d+.13*h*sin(a),z+.36*h),.03*h,'Fügekéreg',.022*h,6)
        for e in (-.5,.5):
            TÖRZSEK.tube((x+.13*h*cos(a),d+.13*h*sin(a),z+.36*h),(x+.26*h*cos(a+e),d+.26*h*sin(a+e),z+.66*h),.02*h,'Fügekéreg',.01*h,5)
    mag(x,d,z,h,.3*h,.26,5)
    n = k*9
    j = np.arange(n)
    t, a = (j+.5)/n, 2.39996*j
    nor = np.stack((np.cos(a)*np.sqrt(1.-(1.-1.75*t)**2+1e-6),np.sin(a)*np.sqrt(1.-(1.-1.75*t)**2+1e-6),1.-1.75*t),1)
    p = np.array((x,d,z+.62*h))+nor*np.array((.4*h,.4*h,.36*h))*sztuka.uniform(.72,1.06,(n,1))
    le = egység(nor*.7+FEL*-.55+sztuka.uniform(-.28,.28,(n,3)))                # the tip of a leaf hangs outwards
    bok = egység(np.cross(le,FEL))
    s = (h*sztuka.uniform(.085,.12,n))[:,None]
    szín = np.where(nor[:,2] > .1,sztuka.choice(tónus[1:],n),sztuka.choice(tónus[:3],n))
    for e,l,w in ((0.,1.,.3),(-.8,.8,.25),(.8,.8,.25)):
        f = le*cos(e)+bok*sin(e)
        o = np.cross(f,np.cross(bok,le))
        m = p+f*s*l*.55+FEL*.12*s
        rakd(LEVELEK,np.stack((p,m-egység(o)*s*w,p+f*s*l,m+egység(o)*s*w),1),szín)
    span.finish()


def cserje(x, d, r, tónus=(5,6,7,8), magas=1.1, virág=None, z=0., k=9):
    """A clipped shrub or an oleander with flowers."""
    z = lejt(d)+z
    span = TreeSpan(x,d,z,LEVELEK,SZIRMOK)
    j = np.arange(k)
    t = (j+.5)/k
    w, a = r*.7*np.sin(pi*(.24+.7*t)), 2.39996*j+sztuka.uniform(0,tau)
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+r*magas*(.24+1.05*t)),1)
    mag(x,d,z-.12*r,1.3*r*magas,.62*r,0.,tónus[0])
    bokréták(c,.5*r,.44*r,8,tónus,1,.3)
    if virág:
        n = 5*k
        a = 2.39996*np.arange(n)
        s = 1.-1.5*(np.arange(n)+.5)/n
        ki = np.stack((np.cos(a)*np.sqrt(1.-s*s),np.sin(a)*np.sqrt(1.-s*s),s),1)
        p = np.array((x,d,z+.86*r*magas))+ki*np.array((1.12*r,1.12*r,.86*r*magas))
        e1 = egység(np.cross(ki,FEL+.02))
        e2, g = np.cross(ki,e1), (.12*r*sztuka.uniform(.8,1.25,n))[:,None]
        rakd(SZIRMOK,np.stack((p-e1*g,p-e2*g,p+e1*g,p+e2*g),1),sztuka.choice(virág,n))
    span.finish()


def ciprus(x, d, h):
    z = lejt(d)
    span = TreeSpan(x,d,z,LEVELEK,TÖRZSEK)
    TÖRZSEK.tube((x,d,z-.1),(x,d,z+.12*h),.02*h,'Kéreg',.016*h,5)
    k = 26
    j = np.arange(k)
    t = (j+.5)/k
    w, a = h*.085*np.sin(pi*np.clip(.12+.86*t,0,1))**.7, 2.39996*j
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+h*(.08+.88*t)),1)
    mag(x,d,z,h,.1*h,.05,9)
    bokréták(c,h*.06*(1.15-.7*t),h*.075,7,(9,10,10,11),1,.2)
    span.finish()


def dézsa(q, r=.62, h=.7, m='Cserép világos'):
    """A big terracotta tub."""
    forgatott(q,0,0,[(0.,.72*r),(.7*h,.94*r),(.72*h,1.06*r),(h,1.06*r),(h,.9*r),(.86*h,.86*r)],m,14)
    lathe(q,0,0,[(.88*h,.88*r),(.885*h,.02)],'Bőr',12,caps=False)


ÁG = VÁSÁR[2]
for X,d,h in ((9.7,-33.4,3.3),(10.2,-45.4,3.5),(-9.9,-28.6,3.2),(-9.8,-41.2,3.4),(-10.2,-48.6,3.4),(14.3,-31.6-1.8,3.),(17.8,-39.8,3.4),(-16.4,-37.6,3.4),(-20.6,-37.4,3.2),(-15.6,-46.4,3.4),(-20.4,-25.8,3.1),(20.2,-39.4,3.2),(20.4,-46.6,3.4),(20.,-52.8,3.4)):
    x = téren(X,d)
    k = lépték(d)
    if not szabad.fits(x,d,.9*k,.9*k):
        print('FÜGE NEM FÉR',X,d,flush=True)
        continue
    dézsa(talaj(ÁG,x,d))
    füge(x,d,h*k,.6*k,24 if d < -30. else 18)
    szabad.reserve(x,d,1.4*k,1.4*k,fixed=True)
for X,d,h in ((19.4,-11.6,9.),(19.6,-19.4,9.),(19.4,-27.2,9.),(20.6,-34.4,7.6),(-25.6,-26.6,7.4),(-29.4,-32.,7.),(-28.6,-38.4,7.2),(-29.6,-45.,7.),(-28.4,-51.4,7.),(38.,-43.,7.4),(37.,-51.,7.4),(35.,-37.,7.)):
    x, k = téren(X,d), lépték(d)
    platán(x,d,h*k,46 if abs(x) < 13. else 38,1.1)
    lathe(ÁG,x,d,[(lejt(d)-.05,.9*k),(lejt(d)+.03,.9*k)],'Kő',16)
    szabad.reserve(x,d,1.*k,1.*k,fixed=True)

# ---------------------------------------------------------------------------------------------------------------------
group('31  •  Kertek és fák a házak között')


def fa(x, d, h, fajta='lomb', k=26):
    """A tree behind the houses, where there is room for it."""
    if not szabad.fits(x,d,.34*h,.34*h) or d > határ(x)-.2 or abs(x) > lens.reach(d)+1.5:
        return False
    szabad.reserve(x,d,.42*h,.42*h,fixed=True)
    if fajta == 'ciprus':
        ciprus(x,d,h)
    elif fajta == 'mandula':
        platán(x,d,h,k,1.05,(12,12,13,13,14))
    else:
        platán(x,d,h,k,1.02,(0,0,1,2,3) if fajta == 'sötét' else (0,1,2,3,3))
    return True


r = Random(35)
for x,d,h,f in ((-10.7,8.9,1.5,'lomb'), (-10.1,7.2,1.45,'sötét'), (-9.1,6.6,1.35,'lomb'), (-7.9,6.3,1.3,'lomb'), (-6.7,6.,1.25,'sötét'), (-14.9,8.6,1.7,'ciprus'), (-14.4,6.7,1.9,'ciprus'), (-10.4,10.9,1.7,'ciprus'),
                (-13.6,4.9,1.6,'lomb'), (-12.3,5.6,1.5,'mandula'), (-15.4,1.6,2.,'sötét'), (-13.7,2.4,1.8,'lomb'), (-20.8,5.2,2.1,'sötét'), (-22.9,4.4,2.3,'lomb'), (-21.7,6.6,2.,'ciprus'), (-24.4,2.4,2.2,'sötét'),
                (-2.9,9.7,1.3,'ciprus'), (8.8,9.2,1.5,'lomb'), (10.6,8.6,1.6,'sötét'), (12.6,3.4,1.9,'lomb'), (14.4,2.2,2.,'sötét'), (11.6,5.6,1.7,'ciprus'), (12.2,6.4,1.8,'ciprus'), (20.6,1.6,2.1,'lomb'), (23.,3.4,2.2,'sötét'),
                (13.2,12.3,1.7,'sötét'), (14.9,13.,1.6,'lomb'), (16.7,13.1,1.5,'mandula'), (18.6,13.,1.7,'lomb'), (20.5,12.8,1.8,'sötét'), (22.6,12.2,1.8,'lomb'), (24.4,11.,1.9,'sötét'), (23.4,9.2,2.,'lomb'), (22.7,7.4,1.9,'ciprus'),
                (-8.2,13.9,1.5,'lomb'), (-6.7,13.7,1.4,'sötét'), (-10.8,12.9,1.8,'ciprus'), (-15.9,7.6,1.8,'lomb')):
    fa(x,d,h,f)
for _ in range(420):                                            # yards and gardens
    x, d = r.uniform(-25.,25.), r.uniform(-24.,7.)
    if -8.6 < x < 9.4 or abs(téren(0.,d)-x) < 24.5*lépték(d) and d < -1.:
        continue
    f = r.choice(('lomb','lomb','sötét','mandula','ciprus'))
    fa(x,d,lépték(d)*r.uniform(5.2,7.4)*(1.15 if f == 'ciprus' else 1.),f,24)
for X,d,rr,v in ((-24.6,-4.6,.8,(0,3)), (-24.4,-7.4,.8,(1,3)), (-23.6,-20.6,.9,(0,5)), (20.6,-4.2,.8,(3,1)), (20.6,-6.,.8,(0,2)), (21.,-8.8,.8,(3,1)), (20.8,-15.4,.8,(0,1)), (20.8,-23.4,.9,(3,7)), (20.8,-31.2,.9,(0,3))):
    x, k = téren(X,d), lépték(d)                                # oleanders in tubs before the houses
    if szabad.fits(x,d,rr*k,rr*k):
        q = talaj(ÁG,x,d)
        dézsa(q,.42,.5)
        cserje(x,d,rr*k*.8,(5,6,7,8),1.2,v,.42*k)
        szabad.reserve(x,d,rr*k,rr*k,fixed=True)

for pontok,vastag,_ in LUGASOK:                                 # vines over the terraces
    x, d, z = pontok[20]
    span = TreeSpan(x,d,z,LEVELEK)
    bokréták(pontok,vastag*.8,vastag*.5,9,(1,2,3,3,4),2,.12,.25,1.1)
    span.finish()

def borostyán(q, w, l, h, n=150):
    """Ivy on the end wall of a house. q holds the axes of the house, w, l and h are its width, its depth and the height of the wall."""
    r_, p = Random(12), []
    for i in range(n):
        v = l*(.46+.54*r_.random()**.8)
        p.append(q.pont(-w/2-.04,v,h*(.3+.62*sin(pi*(v/l-.36)*1.1))*r_.random()**.75))
    span = TreeSpan(*q.pont(-w/2,l/2,0.),LEVELEK)
    bokréták(p,.13*q.k,.17*q.k,7,(0,0,1,2,2),1,.15,.1)
    span.finish()


borostyán(*VÉG)

# ---------------------------------------------------------------------------------------------------------------------
group('32  •  Lámpák')


def utcai_lámpa(x, d, erő=1., karok=2):
    """A cast-iron post with two or three globes."""
    b = VÁSÁR[0 if d < -31. else 1 if d < -1. else 2]
    q = talaj(b,x,d,.2,1.12 if d < -1. else 1.3)
    lathe(q,0,0,[(-.1,.2),(.18,.2),(.22,.13),(.6,.1),(.64,.13),(.7,.07)],'Vas',8)
    q.vertical(0,0,.68,3.6,.055,'Vas',.04,6)
    for i in range(karok):
        a = tau*i/karok
        c, s = cos(a), sin(a)
        tag(q,((0,0,3.15),(.24*c,.24*s,3.06),(.42*c,.42*s,3.2),(.42*c,.42*s,3.36)),(.03,.03,.03,.03),'Vas',5,False)
        lathe(q,.42*c,.42*s,[(3.34,.08),(3.4,.1)],'Vas',8)
        gömb(q,(.42*c,.42*s,3.58),.19,'Körte',9)
    gömb(q,(0,0,3.9),.21,'Körte',9)
    lathe(q,0,0,[(3.6,.05),(3.72,.12)],'Vas',8)
    lámpák.append(('Utcai lámpa',q.pont(0,0,4.35),erő*(250. if d < -20. else 200.)*lépték(d)**2,.2,'ffbb68'))
    szabad.reserve(x,d,.5*q.k,.5*q.k,fixed=True)


def füzér(a, c, lóg, n=13, r=.05):
    """A string of bulbs between two points."""
    b = VÁSÁR[1]
    p = [tuple(s+(e-s)*i/n-(lóg*4*(i/n)*(1-i/n) if j == 2 else 0.) for j,(s,e) in enumerate(zip(a,c))) for i in range(n+1)]
    for s,e in zip(p,p[1:]):
        b.tube(s,e,.011,'Homály',n=3)
    for u,v,w in p[1:-1]:
        s = [(u+r*c_,v+r*e,w-r) for c_,e in ((1,0),(0,1),(-1,0),(0,-1))]
        b.add(s+[(u,v,w),(u,v,w-2*r)],[f for i in range(4) for f in ((i,(i+1)%4,4),((i+1)%4,i,5))],'Körte')


for X,d in ((-24.4,-5.8),(-24.2,-10.8),(-23.6,-16.4),(20.8,-3.2),(18.4,-7.4),(18.2,-15.4),(18.,-23.2),(18.4,-30.8),(-3.05,-27.9),(3.1,-33.2),(-3.1,-40.4),(3.1,-46.6),(-18.6,-31.2),(-23.,-38.2),(-17.6,-44.9),(15.2,-36.6),(15.6,-45.2)):
    utcai_lámpa(téren(X,d),d,1. if abs(X) > 4. else .85)
for x,d in ((.1,-2.5),(8.9,-2.2),(-3.7,3.2),(-9.7,5.2),(-4.6,6.6)):
    utcai_lámpa(x,d,1.7)
rúd = []
for X,d in ((9.6,-26.7),(-9.8,-32.9),(9.8,-36.6),(-10.,-44.9),(10.,-48.6)):
    x, k = téren(X,d), lépték(d)
    VÁSÁR[1].vertical(x,d,lejt(d)-.1,lejt(d)+4.7*k,.06*k,'Fa',.04*k,6)
    gömb(VÁSÁR[1],(x,d,lejt(d)+4.75*k),.1*k,'Arany',6)
    rúd.append((x,d,lejt(d)+4.62*k))
for a,c in zip(rúd,rúd[1:]):
    füzér(a,c,.55,19)
x, d = TÁNC
körben = [(x+3.3*cos(tau*i/6+.5),d+3.1*sin(tau*i/6+.5)) for i in range(6)]
k = lépték(d)
for a,c in körben:                                              # ribboned poles with bulbs round the dancers
    VÁSÁR[1].vertical(a,c,lejt(c)-.1,lejt(c)+4.1*k,.05*k,'Fa világos',.035*k,6)
    for i,m in enumerate(('piros','fehér','zöld')):
        lathe(VÁSÁR[1],a,c,[(lejt(c)+(3.4+.2*i)*k,.075*k),(lejt(c)+(3.58+.2*i)*k,.075*k)],'Ruha '+m,6)
for (a,c),(e,g) in zip(körben,körben[1:]+körben[:1]):
    füzér((a,c,lejt(c)+4.05*k),(e,g,lejt(g)+4.05*k),.3,9,.042)
lámpák.append(('Tánc',(x-1.2,d-1.6,lejt(d)+2.1),40.,.25,'ffc477'))
lámpák.append(('Tánc',(x+1.6,d+.9,lejt(d)+2.1),34.,.25,'ffc477'))

# Floodlights: the mosque from both sides and its dome from the roof, the cathedral, the county hall and the rest.
c, s = cos(MEKKA), sin(MEKKA)
mecset = lambda u,v,z: (MECSET[0]+c*u-s*v,MECSET[1]+s*u+c*v,z)
for hely,cél,erő,szín in ((mecset(-5.6,-1.2,.3),mecset(-2.6,-.4,2.6),62.,'ffd9a2'), (mecset(-5.4,2.,.3),mecset(-2.6,1.2,2.6),34.,'ffd9a2'), (mecset(-1.8,-5.6,.3),mecset(-.6,-2.6,2.6),62.,'ffd9a2'), (mecset(2.4,-5.4,.3),mecset(1.4,-2.6,2.6),48.,'ffd9a2'),
                          (mecset(-2.9,-2.9,4.5),mecset(-.6,-.6,6.6),17.,'d6f3dc'), (mecset(2.9,-2.7,4.5),mecset(.6,-.6,6.6),13.,'d6f3dc'), (mecset(-2.8,2.4,4.5),mecset(-.6,.4,6.6),11.,'d6f3dc')):
    lámpák.append(('Dzsámi',hely,erő,.14,szín,cél))
for hely,cél,erő in (((-8.2,7.7,.3),(-7.4,10.6,2.),26.), ((-4.9,7.4,.3),(-5.6,10.2,2.2),26.), ((-2.6,3.,.3),(-1.6,4.9,1.9),22.), ((.0,2.8,.3),(-.4,4.9,1.9),14.)):
    lámpák.append(('Székesegyház' if hely[1] > 5. else 'Vármegyeháza',hely,erő,.14,'ffdca8',cél))
lámpák.append(('Barbakán',(VÁR[3][0],VÁR[3][1],1.3),24.,.2,'ffb765'))
lámpák.append(('Barbakán',(VÁR[3][0]+2.6,VÁR[3][1]-2.7,.4),26.,.15,'ffcf94',(VÁR[3][0],VÁR[3][1],1.5)))
lámpák.append(('Püspöki palota',(-11.2,6.4,.4),18.,.15,'ffd9a2',(-12.2,8.,1.2)))
lámpák.append(('Zsolnay-gyár',(16.4,3.6,.4),24.,.15,'ffc98c',(16.,6.,1.4)))
lámpák.append(('Zsolnay-gyár',(17.8,7.2,1.9),18.,.2,'ffb765'))
lámpák.append(('Kávéház',(téren(-21.,-34.4),-34.4,1.7),60.,.25,'ffb765'))
lámpák.append(('Kávéház',(téren(17.8,-41.),-41.,1.7),74.,.25,'ffb765'))
if TÖRZSEK.vs:
    kész(TÖRZSEK,'Bark • Platánok')
if LEVELEK.fs:
    LEVELEK.flush('Crown clusters • Platánok és fügefák')['breeze'] = .24
if SZIRMOK.fs:
    SZIRMOK.flush('Terrace flowers • Virágosok')['breeze'] = .12

for név,b in zip(('Fazekasvásár elöl','Fazekasvásár hátul','Kocsik és kávéházak'),VÁSÁR):
    kész(b,név)
for név,b in zip(('Emberek elöl','Emberek középen','Emberek hátul','Táncosok'),NÉP):
    kész(b,név)
print('EMBEREK',hányan[0],flush=True)

for név,hely,erő,méret,szín,*cél in lámpák:
    lamp(név,xyz(*hely),erő,méret,szín,xyz(*cél[0]) if cél and cél[0] else None)
