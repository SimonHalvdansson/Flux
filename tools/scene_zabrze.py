"""Zabrze. The water tower of 1909 on its eight brick piers, looking south-west (215 degrees) over a miners' estate to the pits, the woods and the Beskids.

The camera stands north-east of the tower, so south-east lies on the left and the evening sun on the right. Bearings from there: headframe of the Queen
Luiza mine 166 degrees, Guido mine 201, water tower 215, stadium 255, radio tower of Gliwice 281. The frame shows some sixty degrees, so Luiza has moved in
to the left edge, the stadium and the radio tower from beyond the right one. Their order is the real one.

The tower is 46 m high and drawn at 1 : 4, a little wider than that: eight piers in a regular octagon round a ninth, arches between them, an eight-sided storey round the steel tank
of 7.2 m, a dark roof in several slopes and a small dome. The town behind lies low on purpose, so that it shows between the piers with a strip of sky above it.
Free inventions: the estate in front with its yard, gardens and pigeon lofts, the narrow-gauge line with its coal train, the bakery, the course of the tram.
"""
from bisect import bisect_right
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 13.6, 190., 5.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from city_plots import Plots
from civic import archivolt, lathe, rings, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

los, lens = Random(1909), bd.Lens()
MGŁA = (12.,0.,104.,.5)                   # no haze up to the park, then more with the distance
BLISKO, DALEKO, LINIA = 6., 100., .5015  # the ground falls away from BLISKO on and ends at LINIA in the frame

for name,tone,shade in (
        ('Kamień','a89d8d','7d7367'), ('Kamień jasny','ddd2bd','b5a78f'), ('Beton','bfb9ae','948d84'), ('Tynk krem','ecd9ae','cfb780'),
        ('Papa','6f6b74','504c56'), ('Papa stara','7d7470','5b5350'), ('Łupek','565c6b','3a3f4d'), ('Drewno','9d774f','6f5035'), ('Drewno stare','806b57','5a4a3b'), ('Kora','6b594a','45382c'),
        ('Podkład','5a4a40','3e332c'), ('Węgiel','2b2b31','18181d'), ('Rdza','7f4a36','5a3124')):
    surface(name,tone,.82,texture=(shade,(2.3,2.5,2.9),.012))
for name,tone,shade in (('Cegła','a9543d','7b392b'), ('Cegła ciemna','874438','5c2e29'), ('Cegła jasna','cd8d68','a26646'), ('Cegła wieży','93503f','673629'), ('Cegła ruda','b26142','834231')):
    city_bond(surface(name,tone,.82,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade in (('Dachówka','a9553b','773629'), ('Dachówka ciemna','7c4a3e','553029'), ('Dachówka stara','96604a','6c4133')):
    city_pantiles(name,tone,shade,rib=.13,course=.09)
for name,tone,shade in (('Trawnik','7f9c4a','5b7834'), ('Żwirek','d9c6a0','bda77f'), ('Bruk','b5a798','8f8174'), ('Asfalt','7f7c86','65636c'), ('Chodnik','c8beae','a69c8d'), ('Podwórko','bba587','9a8468'),
                        ('Tłuczeń','8f857c','6d645d'), ('Grządka','6f5442','503c2f'), ('Piasek','e6d2a0','cdb67f')):
    surface(name,tone,.88,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,rough,metal in (
        ('Żelazo','2e3337',.5,.35), ('Stal','8b9297',.4,.45), ('Guma','25262a',.8,0.), ('Biel','f6f2e6',.55,0.), ('Złoto','f0bf58',.3,.7), ('Mosiądz','d9a441',.32,.6),
        ('Szyba','36444f',.2,.4), ('Mrok','332c2b',.9,0.), ('Karmin','c23327',.5,0.), ('Zieleń','2f7d50',.5,0.), ('Krem','f0e2bd',.5,0.), ('Granat','31557d',.5,0.), ('Żółć','eab53c',.5,0.),
        ('Stal wieży','5d7a6c',.5,.25), ('Czerń','26282c',.45,.3), ('Lokomotywa','2f5a45',.4,.2), ('Chleb','cf8c3c',.7,0.), ('Słonecznik','c58a06',.95,0.), ('Jądro','4b3122',.9,0.), ('Blacha','4b5260',.45,.35)):
    surface(name,tone,rough,metal)
surface('Kapusta','8fb07a',.7,texture=('5f8757',(9.,9.,9.),.03))
surface('Bukszpan','4f7a37',.85,texture=('35572a',(9.,9.,9.),.03))


def żar(name, tone, off=None, **moc):
    """A surface that shines by itself, with a strength for each time of day. off is its colour without the light."""
    mat = surface(name,tone,.6 if off is None else .3,0,None,1.)
    bs = mat.node_tree.nodes['Principled BSDF']
    if off:
        bs.inputs['Base Color'].default_value = color(off)
    for f,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',moc[m],f)


żar('Okno ciepłe','ffb45e','4a4340',day=.02,evening=.2,dusk=1.15,night=1.2,dawn=.55)
żar('Witryna','ffc67a','8a6a48',day=.1,evening=.55,dusk=1.7,night=1.8,dawn=1.1)
żar('Lampa','ffe0a0','f4efe2',day=0.,evening=1.6,dusk=3.6,night=5.,dawn=1.4)
szyby = ('Szyba','Szyba','Okno ciepłe','Szyba','cool','Okno ciepłe','smoke','Szyba')


def gładko(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


# --- Small tools for walls, roofs and steel ------------------------------------------------------------------------------------

class Układ(city_parts):
    """Local axes inside a shared mesh: u to the right, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def punkt(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.punkt(*p) if isinstance(self.into,Układ) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Ściana:
    """One side of a block of w x l metres: u along it, y out of it. Side 0 looks at the viewer, 1 to the right, 2 back, 3 left."""
    def __init__(self, q, bok, w, l, o=(0.,0.)):
        self.q, self.o, self.len = q, o, l if bok%2 else w
        self.a, self.b = ((1,0),(0,1),(-1,0),(0,-1))[bok]
        self.far = (w if bok%2 else l)/2

    def at(self, u, y, z):
        y += self.far
        return self.o[0]+self.a*u+self.b*y, self.o[1]+self.b*u-self.a*y, z

    def block(self, u, y, z, w, t, h, m):
        """A block whose back lies in the wall and whose face stands y+t in front of it."""
        self.q.block(*self.at(u,y+t/2,z),*((t,w) if self.b else (w,t)),h,m)

    def tube(self, a, b, r, m, n=5):
        self.q.tube(self.at(*a),self.at(*b),r,m,n=n)

    def tafla(self, obrys, y, m):
        self.q.face([self.at(u,y,z) for u,z in obrys],m)

    def pole(self, u0, u1, z0, z1, y, m):
        self.tafla([(u0,z0),(u1,z0),(u1,z1),(u0,z1)],y,m)

    def płyta(self, obrys, y, t, m):
        """An outline with an edge, without a back."""
        n = len(obrys)
        self.q.add([self.at(u,h,z) for h in (y+t,y) for u,z in obrys],[tuple(range(n))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)


def łuk(u, z, w, h, n=5):
    """The outline of a round-headed opening whose sill is at z."""
    r = w/2
    return [(u-r,z),(u+r,z)]+[(u+r*cos(i*pi/n),z+h-r+r*sin(i*pi/n)) for i in range(n+1)]


def odcinek(u, z, w, h):
    """The same with the shallow brick arch of the miners' houses."""
    k = .17*w
    return [(u-w/2,z),(u+w/2,z),(u+w/2,z+h-k),(u+.27*w,z+h-.26*k),(u,z+h),(u-.27*w,z+h-.26*k),(u-w/2,z+h-k)]


def okno(f, u, z, w, h, rama, *, y=0., krój=odcinek, parapet=True, pełne=True):
    """A window: a painted reveal, white sashes, four panes, a sill and a flat arch of pale brick. z is the sill."""
    if pełne:
        f.płyta(krój(u,z-.03,w+.13,h+.095),y,.022,rama)
        if parapet:
            f.block(u,y,z-.055,w+.2,.07,.05,'Kamień jasny')
    else:
        f.tafla(krój(u,z-.03,w+.13,h+.095),y+.014,rama)
    f.tafla(krój(u,z,w,h),y+.029,'Biel')
    m, a, t = los.choice(szyby), w/2-.028, z+.61*h
    for u0,u1 in ((u-a,u-.004),(u+.018,u+a)):
        f.pole(u0,u1,z+.026,t,y+.036,m)
        f.pole(u0,u1,t+.028,z+h-.06,y+.036,m)


def siodło(q, w, l, h, rise, dach, mur=None, o=.08, t=.045, u=0., v=0.):
    """A gable roof of some thickness with its ridge along u, and the two gables below it."""
    s = rise/(l/2)
    a, b = w/2+o, l/2+o
    prof = [(-b,h-o*s),(0.,h+rise),(b,h-o*s),(b,h-o*s+t),(0.,h+rise+t*1.25),(-b,h-o*s+t)]
    vs = [(u+e*a,v+y,z) for e in (-1,1) for y,z in prof]
    q.add(vs,[(5,4,10,11),(4,3,9,10),(0,5,11,6),(3,2,8,9),(1,0,6,7),(2,1,7,8)],dach)
    for k in (0,6):
        for quad in ((0,1,4,5),(1,2,3,4)):
            q.add([vs[k+i] for i in (quad if k else quad[::-1])],[(0,1,2,3)],dach)
    if mur:
        q.face([(u+w/2,v-l/2,h),(u+w/2,v+l/2,h),(u+w/2,v,h+rise)],mur)
        q.face([(u-w/2,v+l/2,h),(u-w/2,v-l/2,h),(u-w/2,v,h+rise)],mur)


def pulpit(q, w, l, h0, h1, dach, o=.07, t=.04):
    """A lean-to roof that falls towards the front."""
    a, b, s = w/2+o, l/2+o, (h1-h0)/l
    dół = [(-a,-b,h0-o*s),(a,-b,h0-o*s),(a,b,h1+o*s),(-a,b,h1+o*s)]
    q.add(dół+[(u,v,z+t) for u,v,z in dół],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],dach)


def belka(q, a, b, w, h, m, normal=(0.,1.,0.)):
    """A beam from a to b, h thick along normal and w across it. Its ends stay open, they lie inside other parts."""
    a, b, n = Vector(a), Vector(b), Vector(normal)
    t = (b-a).normalized()
    e = t.cross(n).normalized()
    n = e.cross(t)
    ring = [e*(i*w/2)+n*(j*h/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    q.add([tuple(p+r) for p in (a,b) for r in ring],[(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)],m)


def skrzynia(q, a, b, m):
    """A tapered box between two rectangles (half width, front, back, z)."""
    rings(q,[[(-w,-f,z),(w,-f,z),(w,t,z),(-w,t,z)] for w,f,t,z in (a,b)],m)


class Droga:
    """A smooth way through (x, d) points, measured in metres from its start."""
    def __init__(self, p, n=8):
        k, out = len(p), []
        at = lambda i: p[min(k-1,max(0,i))]
        for i in range(k-1):
            a, b, c, e = (at(i+j) for j in (-1,0,1,2))
            for j in range(n):
                t = j/n
                out.append(tuple(.5*(2*q+(r-o)*t+(2*o-5*q+4*r-s)*t*t+(3*q-o-3*r+s)*t**3) for o,q,r,s in zip(a,b,c,e)))
        self.p = out+[tuple(p[-1])]
        self.s = [0.]
        for (a,b),(c,e) in zip(self.p,self.p[1:]):
            self.s.append(self.s[-1]+hypot(c-a,e-b))
        self.dł = self.s[-1]

    def at(self, s, o=0.):
        """The point s metres along the way and o metres to its left, with the course there."""
        i = min(len(self.p)-2,max(0,bisect_right(self.s,s)-1))
        (a,b), (c,e) = self.p[i], self.p[i+1]
        L = self.s[i+1]-self.s[i]
        t, u, v = (s-self.s[i])/L, (c-a)/L, (e-b)/L
        return a+(c-a)*t-o*v, b+(e-b)*t+o*u, atan2(v,u)

    def od(self, x, d):
        """Distance from the way, also for arrays."""
        x, d = np.asarray(x,float), np.asarray(d,float)
        best = np.full(np.broadcast(x,d).shape,1e9)
        for (a,b),(c,e) in zip(self.p,self.p[1:]):
            w, h = c-a, e-b
            t = np.clip(((x-a)*w+(d-b)*h)/(w*w+h*h+1e-12),0.,1.)
            best = np.minimum(best,np.hypot(x-a-t*w,d-b-t*h))
        return best

    def przy(self, x):
        """How far along the way it reaches x. For ways that run from left to right."""
        return float(np.interp(x,[p[0] for p in self.p],self.s))


# --- The ground ------------------------------------------------------------------------------------------------------------------

group('10  •  Grunt')
town = bd.City('Zabrze',1922,near=BLISKO,far=DALEKO,top=LINIA,level=0.,turn=.42,shrink=.42,cell=(9.2,7.4),storey=.5,pitch=.4,haze=(.05,.5))
ULICA = Droga([(-46.,-18.4),(-30.,-16.8),(-15.,-15.2),(0.,-13.7),(15.,-12.1),(30.,-10.4),(46.,-8.4)])
TOR = Droga([(-46.,-43.),(-36.,-38.4),(-24.,-34.6),(-14.,-32.7),(-4.,-31.9),(6.,-32.3),(16.,-34.4),(26.,-38.2),(36.,-43.6),(46.,-50.5)])
DROŻYNA = Droga([(2.7,-72.),(2.5,-60.),(2.1,-50.),(1.5,-42.),(1.7,-36.),(2.4,-31.9),(3.1,-26.),(2.9,-20.5),(2.,-15.9)])
PAGÓREK = .25
_dd = np.arange(BLISKO,DALEKO+1.,.5)
_dz = np.array([town.base(float(d)) for d in _dd])
ŚCIEŻKI = [(Droga(p),w) for p,w in (
    ([(1.5,-11.6),(.9,-8.),(.2,-4.4)],.72), ([(-9.6,-12.7),(-6.6,-7.4),(-3.3,-3.2)],.46), ([(11.4,-9.8),(10.5,-5.6),(7.,-2.4),(3.9,-.9)],.46),
    ([(-4.3,1.2),(-8.4,-1.2),(-12.6,-6.4),(-14.8,-13.2)],.46), ([(4.1,1.4),(8.6,3.),(12.4,6.4)],.46), ([(-.6,4.4),(-1.2,8.6)],.46))]


def teren(x, d):
    """Height of the ground: level, a low rise under the tower, falling away behind the park."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    return PAGÓREK*(1-gładko((np.hypot(x,d)-4.6)/3.))+np.interp(d,_dd,_dz,left=0.)


def granica(x):
    """Where the streets of the kit begin."""
    return float(np.interp(x,(-14.,-6.4,-5.4,11.,13.),(12.4,12.4,6.9,7.3,11.2)))


def skala(d):
    """People and street furniture: large next to the viewer, smaller at the tower and beyond."""
    return float(np.interp(d,(-58.,-34.,-20.,-6.,9.),(1.32,1.18,1.06,.94,.86)))*town.size(d)


def wstęga(b, punkty, pół, m, lift=.03, n=2):
    """A walk or a street along (x, d) points, draped over the ground. pół is half its width, a number or one for each point."""
    k = len(punkty)
    pół = [pół]*k if isinstance(pół,(int,float)) else pół
    koło = hypot(punkty[0][0]-punkty[-1][0],punkty[0][1]-punkty[-1][1]) < 1e-6
    rząd = []
    for i,(x,d) in enumerate(punkty):
        (a,b_), (c,e) = (punkty[-2],punkty[1]) if koło and i in (0,k-1) else (punkty[max(0,i-1)],punkty[min(k-1,i+1)])
        L = hypot(c-a,e-b_)
        u, v = -(e-b_)/L, (c-a)/L
        rząd.append([(x+u*o,d+v*o,float(teren(x+u*o,d+v*o))+lift) for o in (pół[i]*(1-2*j/n) for j in range(n+1))])
    for p,q in zip(rząd,rząd[1:]):
        for j in range(n):
            b.face([p[j+1],q[j+1],q[j],p[j]],m)


def droga(b, w, pół, m, lift=.03, s0=0., s1=None, o=0., krok=1., n=2):
    """Part of a Droga as a ribbon, o metres to its left."""
    s1 = w.dł if s1 is None else s1
    k = max(1,round((s1-s0)/krok))
    wstęga(b,[w.at(s0+(s1-s0)*i/k,o)[:2] for i in range(k+1)],pół,m,lift,n)


def łata(b, rogi, m, lift=.03, krok=1.4):
    """A four-sided patch on the ground, in pieces small enough to follow it. The corners run counterclockwise."""
    (a,b0), (c,d0), (e,f0), (g,h0) = rogi
    n, k = max(1,round(hypot(c-a,d0-b0)/krok)), max(1,round(hypot(g-a,h0-b0)/krok))
    P = lambda s,t: ((a*(1-s)+c*s)*(1-t)+(g*(1-s)+e*s)*t,(b0*(1-s)+d0*s)*(1-t)+(h0*(1-s)+f0*s)*t)
    G = [[(*P(i/n,j/k),float(teren(*P(i/n,j/k)))+lift) for j in range(k+1)] for i in range(n+1)]
    for i in range(n):
        for j in range(k):
            b.face([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],m)


for m in ('Trawnik','Żwirek','Bruk','Asfalt','Chodnik','Podwórko'):
    bd._fade(material(m),MGŁA,.1)


def murawa():
    """The lawns, and the ground below the first streets of the kit."""
    krok = 1.
    gx, gd = np.arange(-46.,46.1,krok), np.arange(-74.,24.1,krok)
    X, D = np.meshgrid(gx,gd,indexing='ij')
    Z = teren(X,D)-.05*np.array([[d > granica(x) for d in gd] for x in gx])
    reach = np.array([lens.reach(float(d)) for d in gd])
    vs, fs, index = [], [], {}
    def róg(i, j):
        if (i,j) not in index:
            index[i,j] = len(vs)
            vs.append(xyz(X[i,j],D[i,j],Z[i,j]))
        return index[i,j]
    for i in range(len(gx)-1):
        for j in range(len(gd)-1):
            if abs(X[i,j]) < reach[j]+5.:
                fs.append((róg(i,j),róg(i+1,j),róg(i+1,j+1),róg(i,j+1)))
    mesh('Continuous park',vs,fs,'Trawnik',True)


murawa()
PRZEJAZD = TOR.przy(2.38)                 # where the lane crosses the line
b = city_parts()
for w,pół in ŚCIEŻKI:
    droga(b,w,pół,'Żwirek',.03)
droga(b,TOR,.36,'Tłuczeń',.034,0.,PRZEJAZD-1.02)
droga(b,TOR,.36,'Tłuczeń',.034,PRZEJAZD+1.02)
b.draw('Gravel',0,0,0)
b = city_parts()
droga(b,ULICA,1.5,'Asfalt',.03,n=4)
for o in (-1.82,1.82):
    droga(b,ULICA,.32,'Chodnik',.036,o=o)
droga(b,DROŻYNA,.72,'Bruk',.03)
łata(b,[(-7.,-29.3),(1.95,-29.3),(1.7,-16.6),(-3.3,-17.3)],'Podwórko',.026)
łata(b,[(-26.,-59.4),(-.2,-58.),(-.2,-55.7),(-26.,-57.5)],'Chodnik',.028)
łata(b,[(4.4,-57.6),(30.,-55.2),(30.,-53.3),(4.4,-55.6)],'Chodnik',.028)
for r0,r1,n in ((0.,2.2,24),(2.2,4.5,24)):            # the paved round under the tower
    for i in range(n):
        a, c = tau*i/n, tau*(i+1)/n
        q = [(r*sin(t),-r*cos(t),PAGÓREK+.034) for r,t in ((r1,a),(r1,c),(r0,c),(r0,a))]
        b.face(q if r0 else q[:3],'Bruk')
b.draw('Road bed',0,0,0)


# --- The water tower -----------------------------------------------------------------------------------------------------------

group('11  •  Wieża ciśnień')
OBRÓT, ÓSMA, R = radians(2.), tau/8, 2.8  # a pier looks at the viewer, so that the gaps on both sides of it stay open right through
NASADA, SZCZYT = 6.35, 13.4               # spring line of the arches, tip of the finial


def ośmiokąt(ap, z):
    """An octagon whose corners stand over the piers, ap metres from the centre to its sides."""
    r = ap/cos(pi/8)
    return [(r*sin(ÓSMA*k),-r*cos(ÓSMA*k),z) for k in range(8)]


def filar(f):
    """One of the eight piers. It steps back twice on the outside like a buttress."""
    def trzon(z0, z1, w, out, into, m='Cegła wieży'):
        f.block(0,(into-out)/2,(z0+z1)/2,w,out+into,z1-z0,m)
    trzon(-.4,.3,.94,.62,.5,'Kamień')
    skrzynia(f,(.47,.62,.5,.3),(.4,.55,.43,.4),'Kamień jasny')
    for z0,z1,w,out,into in ((.3,3.,.74,.5,.4),(3.,5.85,.68,.41,.38),(5.85,7.7,.62,.33,.345)):
        trzon(z0,z1,w,out,into)
        if z1 < 7.:
            skrzynia(f,(w/2+.05,out+.05,into+.012,z1-.07),(w/2-.02,out-.075,into-.01,z1+.13),'Kamień jasny')
            f.block(0,(into-out)/2,(z0+z1)/2+.1,w+.03,out+into+.03,.05,'Cegła jasna')
            for e in (-1,1):              # raised edges round a sunken field
                f.block(e*(w/2-.075),-out-.012,(z0+z1)/2+.02,.11,.04,z1-z0-.5,'Cegła wieży')
            f.face([(-w/2+.13,-out-.006,z0+.34),(w/2-.13,-out-.006,z0+.34),(w/2-.13,-out-.006,z1-.3),(-w/2+.13,-out-.006,z1-.3)],'Cegła ciemna')
            f.block(0,-out-.012,z1-.24,w-.04,.045,.1,'Cegła jasna')


def arkada(g):
    """The wall between two piers with its arch, seen from both sides."""
    r, n, top = .74, 10, 7.62
    va, vb = -R*cos(pi/8)-.2, -R*cos(pi/8)+.2
    kr = [(-1.,NASADA)]+[(-r*cos(i*pi/n),NASADA+r*sin(i*pi/n)) for i in range(n+1)]+[(1.,NASADA)]
    for (a,p),(c,q) in zip(kr,kr[1:]):
        g.face([(a,va,p),(c,va,q),(c,va,top),(a,va,top)],'Cegła wieży')
        g.face([(a,vb,top),(c,vb,top),(c,vb,q),(a,vb,p)],'Cegła wieży')
        g.face([(a,va,p),(a,vb,p),(c,vb,q),(c,va,q)],'Cegła ciemna')
    archivolt(g,0,va-.045,NASADA,r-.01,r-.01,.15,.05,'Cegła jasna',12)
    g.block(0,va-.03,NASADA+r+.09,.13,.1,.28,'Kamień jasny')
    for e in (-1,1):
        g.block(e*.86,(va+vb)/2,NASADA-.07,.4,.5,.15,'Kamień jasny')


def lukarna_wieży(g, ap):
    """A dormer on the steep part of the roof."""
    f = Ściana(g,0,.56,2*ap-.2)
    g.block(0,-ap+.36,10.72,.56,.52,.56,'Blacha')
    siodło(Układ(g,0,-ap+.4,0,pi/2),.62,.56,11.,.24,'Łupek','Blacha',.05,.03)
    f.pole(-.2,.2,10.55,10.96,.012,'Biel')
    f.pole(-.17,-.01,10.58,10.93,.018,'Okno ciepłe')
    f.pole(.02,.17,10.58,10.93,.018,'Okno ciepłe')


def wieża():
    p = city_parts()
    q = Układ(p,0.,0.,PAGÓREK,OBRÓT)
    C1, KJ, ap = 'Cegła wieży', 'Kamień jasny', 3.
    for k in range(8):
        a = ÓSMA*k
        filar(Układ(q,R*sin(a),-R*cos(a),0.,a))
        arkada(Układ(q,0,0,0,a+ÓSMA/2))
        belka(q,(.35*sin(a),-.35*cos(a),7.),(2.5*sin(a),-2.5*cos(a),7.),.24,.5,'Cegła ciemna',(0.,0.,1.))
    # The ninth pillar holds the stairs.
    lathe(q,0,0,[(-.2,.62),(.42,.62),(.47,.52),(7.5,.48)],C1,8,pi/8)
    for z in (1.9,3.5,5.1):
        lathe(q,0,0,[(z,.54),(z+.06,.54)],KJ,8,pi/8)
    for k in range(8):
        g = Układ(q,0,0,0,ÓSMA*k+.2)
        z = 1.05+(k*1.37)%5.2
        g.face([(-.07,-.525,z),(.07,-.525,z),(.07,-.52,z+.34),(-.07,-.52,z+.34)],'Okno ciepłe')
    rings(q,[ośmiokąt(2.55,7.38),ośmiokąt(2.55,7.56)],'Cegła ciemna')
    # Corbels carry the wider storey round the steel tank.
    rings(q,[ośmiokąt(2.79,7.46),ośmiokąt(2.87,7.5),ośmiokąt(2.87,7.58),ośmiokąt(2.8,7.6)],KJ,False)
    rings(q,[ośmiokąt(2.8,7.6),ośmiokąt(2.8,7.86)],C1,False)
    rings(q,[ośmiokąt(2.7,7.84),ośmiokąt(3.06,7.84),ośmiokąt(3.09,7.88),ośmiokąt(3.09,7.98),ośmiokąt(3.0,8.02)],KJ,False)
    rings(q,[ośmiokąt(ap,7.95),ośmiokąt(ap,10.02)],C1,False)
    rings(q,[ośmiokąt(ap,9.02),ośmiokąt(3.045,9.02),ośmiokąt(3.045,9.1),ośmiokąt(ap,9.12)],KJ,False)
    rings(q,[ośmiokąt(ap,9.92),ośmiokąt(3.08,9.98),ośmiokąt(3.1,10.08),ośmiokąt(3.22,10.14),ośmiokąt(3.24,10.24),ośmiokąt(3.,10.25)],KJ,False)
    bok = 2*ap*sin(pi/8)/cos(pi/8)
    for k in range(8):
        g = Układ(q,0,0,0,ÓSMA*(k+.5))
        f = Ściana(g,0,bok,2*ap)
        for i in range(9):
            g.block((i-4)*.262,-2.93,7.72,.1,.27,.26,'Cegła jasna')
        for i in range(4):
            u = (i-1.5)*.545
            f.płyta(łuk(u,8.17,.36,.74),0.,.022,'Cegła jasna')
            f.tafla(łuk(u,8.2,.26,.66),.029,'Okno ciepłe' if (3*i+k)%4 else 'Szyba')
            f.block(u+.008,.027,8.5,.022,.012,.6,'Biel')
            f.block(u,0.,8.155,.4,.055,.045,KJ)
            f.block(u,0.,9.52,.36,.022,.52,'Cegła jasna')
            f.pole(u-.13,u+.13,9.32,9.72,.029,'Okno ciepłe' if (i+k)%5 else 'Szyba')
            f.block(u+.008,.027,9.52,.02,.012,.4,'Biel')
            f.block(u,.027,9.59,.26,.01,.022,'Biel')
            f.block(u,0.,9.285,.38,.05,.04,KJ)
        f.block(0,0.,8.98,bok-.4,.03,.05,'Cegła ciemna')
        e = Układ(q,0,0,0,ÓSMA*k)         # a pilaster on every corner, in line with the pier below it
        e.block(0,-3.2,8.96,.46,.18,1.96,C1)
        e.block(0,-3.2,9.88,.52,.22,.09,KJ)
        lukarna_wieży(g,3.12)
    # The roof: steep, then flat, then a lantern under a small dome.
    rings(q,[ośmiokąt(3.24,10.24),ośmiokąt(3.3,10.28),ośmiokąt(3.3,10.35)],'Blacha')
    rings(q,[ośmiokąt(*v) for v in ((3.28,10.34),(3.05,10.52),(2.72,10.95),(2.47,11.42))],'Łupek')
    rings(q,[ośmiokąt(*v) for v in ((2.52,11.4),(2.57,11.44),(2.57,11.5),(2.45,11.55))],'Blacha')
    rings(q,[ośmiokąt(*v) for v in ((2.44,11.53),(1.9,11.72),(1.36,12.),(1.02,12.22))],'Łupek')
    rings(q,[ośmiokąt(.8,12.1),ośmiokąt(.8,12.58)],'Blacha',False)
    for k in range(8):
        f = Ściana(Układ(q,0,0,0,ÓSMA*(k+.5)),0,.6,1.6)
        f.pole(-.2,.2,12.26,12.52,.01,'Okno ciepłe')
        f.block(.012,.006,12.39,.03,.012,.26,'Blacha')
    rings(q,[ośmiokąt(*v) for v in ((.8,12.54),(.92,12.6),(.94,12.65),(.84,12.67))],'Blacha')
    lathe(q,0,0,[(12.64,.84),(12.74,.82),(12.88,.68),(12.99,.45),(13.06,.18),(13.09,.05)],'Łupek',16)
    lathe(q,0,0,[(13.04,.06),(13.1,.04),(13.13,.09),(13.2,.09),(13.23,.03),(SZCZYT,.012)],'Złoto',8)
    for e in (-1,1):                      # doors in the pillar, with a step
        g = Układ(q,0,0,0,e*pi/2.6)
        g.block(0,-.56,.55,.5,.12,1.02,KJ)
        g.block(0,-.6,.5,.36,.08,.86,'Zieleń')
        g.block(0,-.72,.06,.7,.36,.12,'Kamień')
    # Drawn at 1 : 3.4 above, then fitted between the price and the chart of the app: a little slimmer, the storey and the roof lower than the piers, so that the sky shows below the arches.
    p.vs = [(x*.91,d*.91,PAGÓREK+(.95*z if z < 7.5 else 7.125+.7*(z-7.5))) for x,d,z in ((x,d,z-PAGÓREK) for x,d,z in p.vs)]
    ob = p.draw('Wieża ciśnień',0,0,0)
    ob.data.polygons.foreach_set('use_smooth',[False]*len(ob.data.polygons))


wieża()


# --- The headframe of the Queen Luiza mine -------------------------------------------------------------------------------------

group('12  •  Królowa Luiza')
SZYB = (-7.65,4.2,radians(-17.),.92)       # place, turn and size
MASZYNA = (-15.7,6.6,radians(-14.))


def koło(q, u, v, z, r, m, n=20, szprych=8, grub=.045):
    """A wheel that turns about the v axis."""
    P = lambda k,s: (u+s*r*cos(tau*k/n),v,z+s*r*sin(tau*k/n))
    for k in range(n):
        q.tube(P(k,1.),P(k+1,1.),grub,m,n=5)
    for k in range(szprych):
        q.tube((u,v,z),P(k*n/szprych+.4,.97),.4*grub,m,n=4)
    q.tube((u,v-.1,z),(u,v+.1,z),.1*r+.03,m,n=8)


def wieża_szybowa():
    """A steel trestle of 31.5 m with two wheels, raking legs towards the engine house, a platform to look out from and its stairs."""
    p = city_parts()
    x, d, a, k = SZYB
    q, S = Układ(p,x,d,float(teren(x,d)),a,k), 'Stal wieży'
    gu, gv, gz = .56, .5, 6.7
    for i in (-1,1):
        for j in (-1,1):
            q.block(i*gu,j*gv,gz/2,.13,.13,gz,S)
            q.block(i*gu,j*gv,.08,.3,.3,.3,'Beton')
    nz = 7
    for k in range(nz):
        z0, z1 = .25+(gz-.25)*k/nz, .25+(gz-.25)*(k+1)/nz
        for j in (-1,1):
            q.block(0,j*gv,z1,2*gu-.1,.07,.09,S)
            q.block(j*gu,0,z1,.07,2*gv-.1,.09,S)
            s = 1 if k%2 else -1
            q.tube((-s*gu,j*gv,z0),(s*gu,j*gv,z1),.03,S,n=4)
            q.tube((j*gu,-s*gv,z0),(j*gu,s*gv,z1),.03,S,n=4)
    for j in (-1,1):                      # the raking legs, braced against each other
        dół, góra = (-3.9,j*1.05,-.05), (-.35,j*.42,6.75)
        belka(q,dół,góra,.2,.17,S)
        q.block(-3.9,j*1.05,.1,.5,.46,.36,'Beton')
    for k in range(6):
        t0, t1 = (k+.15)/6, (k+1.)/6
        P = lambda t,j: (-3.9+3.55*t,j*(1.05-.63*t),-.05+6.8*t)
        q.tube(P(t1,-1),P(t1,1),.035,S,n=4)
        q.tube(P(t0,-1 if k%2 else 1),P(t1,1 if k%2 else -1),.026,S,n=4)
    q.block(-.05,0,6.78,2.1,1.7,.1,S)     # the head with its two wheels under a light roof
    for j in (-1,1):
        for u in (-.98,.88):
            q.block(u,j*.78,7.6,.08,.08,1.6,S)
        q.block(-.05,j*.78,8.42,2.1,.08,.1,S)
        koło(q,-.05,j*.33,7.58,.66,'Żelazo',22,8,.05)
        q.block(-.05,j*.33,7.05,.34,.5,.44,S)
    q.block(-.05,0,8.52,2.4,1.9,.07,'Blacha')
    for u in (-1.08,.98):
        for z in (7.02,7.22):
            q.tube((u,-.82,z),(u,.82,z),.016,S,n=4)
    for z in (7.02,7.22):
        q.tube((-1.08,-.83,z),(.98,-.83,z),.016,S,n=4)
    zb = 4.62                             # the platform for visitors
    q.block(.16,-.1,zb,2.3,2.1,.09,S)
    for z in (.16,.3,.42):
        for u0,v0,u1,v1 in ((-.99,-1.15,1.31,-1.15),(1.31,-1.15,1.31,.95),(-.99,-1.15,-.99,.95),(-.99,.95,1.31,.95)):
            q.tube((u0,v0,zb+z),(u1,v1,zb+z),.013,S,n=4)
    for u in (-.99,-.4,.2,.76,1.31):
        q.block(u,-1.15,zb+.22,.03,.03,.42,S)
    biegi = 6                             # flights of stairs beside the tower
    for k in range(biegi):
        z0, z1, s = zb*k/biegi, zb*(k+1)/biegi, 1 if k%2 == 0 else -1
        v = -.78 if s > 0 else -1.0
        a0, a1 = 1.0-s*.52, 1.0+s*.52
        for e in (-.1,.1):
            q.tube((a0,v+e,z0+.05),(a1,v+e,z1+.05),.022,S,n=4)
            q.tube((a0,v+e,z0+.36),(a1,v+e,z1+.36),.012,S,n=4)
        for i in range(6):
            q.block(a0+(a1-a0)*(i+.5)/6,v,z0+(z1-z0)*(i+.5)/6+.05,.14,.2,.022,S)
        q.block(a1+s*.12,-.89,z1+.03,.28,.44,.035,S)
    for u in (.42,1.6):
        q.block(u,-1.1,zb/2,.05,.05,zb,S)
    # The brick house over the shaft.
    q.block(.1,.55,.72,2.5,2.3,1.5,'Cegła')
    siodło(q,2.5,2.3,1.47,.62,'Papa','Cegła',.09,.05,.1,.55)
    f = Ściana(q,0,2.5,2.3,(.1,.55))
    f.block(0,0.,1.36,2.52,.04,.08,'Cegła jasna')
    for u in (-.86,-.28):
        okno(f,u,.55,.3,.55,'Biel',krój=łuk)
    f.block(.75,0.,.45,.62,.03,.92,'Zieleń')
    # The ropes run down to the engine house.
    X, D, A = MASZYNA
    for j in (-1,1):
        s = q.punkt(-.2,j*.33,8.22)
        t = Układ(None,X,D,float(teren(X,D)),A).punkt(1.7,j*.33-.1,2.9)
        p.tube(s,t,.017,'Żelazo',n=4)
        s = q.punkt(-.5,j*.33,7.12)
        p.tube(s,(t[0],t[1],t[2]-.34),.017,'Żelazo',n=4)
    p.draw('Szyb Carnall',0,0,0)


def szczyt_schodkowy(q, bok, w, l, h, rise, m='Cegła'):
    """A stepped gable in front of a roof."""
    f, n = Ściana(q,bok,w,l), 4
    for i in range(n):
        a = l/2*(1-i/n)
        f.block(0,-.12,h+(i+.5)*rise/n+.02,2*a+.12,.2-.006*i,rise/n+.03,m)
        for e in (-1,1):
            f.block(e*(a-.1),-.15,h+(i+1)*rise/n+.07,.36,.26,.07,'Kamień jasny')
    f.block(0,-.12,h+rise+.12,.4,.2,.3,m)
    f.block(0,-.15,h+rise+.3,.5,.26,.07,'Kamień jasny')


def hala(q, w, l, h, rise, osie, *, mur='Cegła', dach='Papa', okna=.62, schodki=True):
    """An engine hall of brick with tall arched windows between its pilasters."""
    q.block(0,0,h/2-.1,w,l,h+.2,mur)
    q.block(0,0,.05,w+.07,l+.07,.42,'Kamień')
    siodło(q,w-.1,l,h,rise,dach,mur,.02 if schodki else .1,.05)
    if schodki:
        for bok in (1,3):
            szczyt_schodkowy(q,bok,w,l,h,rise,mur)
    for bok,m,k in ((0,osie,w),(3,2,l),(1,2,l)):
        f = Ściana(q,bok,w,l)
        f.block(0,0.,h-.1,k+.02,.072,.12,'Cegła jasna' if mur != 'Cegła jasna' else 'Cegła ciemna')
        for i in range(m+1):
            f.block((i/m-.5)*(k-.16),0.,h/2,.17,.06,h-.02,mur)
        for i in range(m):
            u = ((i+.5)/m-.5)*(k-.16)
            z, b_ = .46, min(.62,.56*k/m)
            f.płyta(łuk(u,z-.05,b_+.14,okna*h+.12,7),0.,.03,'Cegła jasna')
            f.tafla(łuk(u,z,b_,okna*h,7),.037,'Okno ciepłe' if (i+bok)%3 else 'Szyba')
            for e in (-.165,.155):
                f.block(u+e*b_,.036,z+.45*okna*h,.022,.012,.9*okna*h,'Biel')
            for t in (.3,.62):
                f.block(u,.036,z+t*okna*h,b_,.01,.024,'Biel')


p = city_parts()
x, d, a = MASZYNA
q = Układ(p,x,d,float(teren(x,d)),a)
hala(q,4.6,3.,2.5,1.25,4,dach='Dachówka ciemna')
q.block(0,0,3.86,2.2,.6,.34,'Blacha')
siodło(q,2.3,.7,4.02,.2,'Papa',None,.06,.04)
hala(Układ(q,-4.6,.5),3.6,2.5,1.75,.8,3,mur='Cegła ciemna',dach='Papa',schodki=False)
hala(Układ(q,-8.9,-1.2,0,.03),4.2,2.7,2.1,.95,4,mur='Cegła jasna',dach='Dachówka stara')
p.draw('Maszynownia',0,0,0)
wieża_szybowa()


# --- The miners' estate --------------------------------------------------------------------------------------------------------

group('13  •  Familoki')
plan = Plots()                            # footprints, so that trees and sheds keep off the houses
OŚ, GŁĘB, OKAP = .62, 2.7, 2.2            # window bay, depth and eaves of a house


def komin(q, u, v, z0, z1, m='Cegła ciemna'):
    q.block(u,v,(z0+z1)/2,.36,.3,z1-z0,m)
    q.block(u,v,z1+.03,.44,.38,.07,'Kamień')
    for e in (-.085,.085):
        q.vertical(u+e,v,z1+.05,z1+.2,.05,'Dachówka ciemna',.042,6)


def drzwi(f, u, z, m, rama, y=0.):
    f.płyta(odcinek(u,z,.44,.96),y,.03,rama)
    f.tafla(odcinek(u,z,.32,.88),y+.037,m)
    f.pole(u-.12,u+.12,z+.66,z+.79,y+.043,'Okno ciepłe')
    f.pole(u-.12,u-.012,z+.1,z+.58,y+.043,'Mrok')
    f.pole(u+.018,u+.12,z+.1,z+.58,y+.043,'Mrok')
    f.block(u,y,.05,.62,.34,.13,'Kamień')
    f.block(u,y,.15,.5,.2,.09,'Kamień jasny')


def familok(p, x, d, n, turn, *, k=1., mur='Cegła', dach='Papa', barwy=(('Karmin','Zieleń'),('Zieleń','Karmin')), szczyty=(), boki=(0,1,2,3), z=None):
    """A terrace of red brick for miners' families, n bays long. barwy holds the paint of the windows and of the doors, house by house."""
    w, l, h, r = n*OŚ+.24, GŁĘB, OKAP, 1.02
    q = Układ(p,x,d,float(teren(x,d)) if z is None else z,turn,k)
    plan.reserve(x,d,(w+.5)*k,(l+.7)*k,turn,fixed=True)
    jasna = 'Cegła jasna' if mur != 'Cegła jasna' else 'Cegła ciemna'
    q.block(0,0,.01,w+.07,l+.07,.42,'Kamień')
    q.block(0,0,h/2,w,l,h,mur)
    siodło(q,w,l,h,r,dach,mur,.1,.05)
    for i in range(round(w/.44)):         # ridge tiles
        q.block((i+.5)/round(w/.44)*w-w/2,0,h+r+.07,.4,.13,.05,'Dachówka ciemna')
    na = lambda u: .07 if any(abs(u-(c-(n-1)/2)*OŚ) < 1.5*OŚ for c in szczyty) else 0.
    for bok in boki:
        f = Ściana(q,bok,w,l)
        if bok%2:                         # gable ends
            for e in (-1,1):
                f.block(e*(l/2-.09),0.,h/2+.1,.18,.035,h-.2,mur)
            f.block(0,0.,1.2,l-.36,.028,.07,jasna)
            f.block(0,0.,h+.03,l+.03,.045,.08,jasna)
            for u in (-.62,.62):
                okno(f,u,.46,.3,.52,barwy[0][0],pełne=bok == 3)
                okno(f,u,1.42,.3,.5,barwy[0][0],pełne=bok == 3)
            f.płyta(łuk(0,h+.2,.38,.5),0.,.024,jasna)
            f.tafla(łuk(0,h+.24,.26,.4),.03,los.choice(szyby))
            continue
        f.block(0,0.,1.2,w-.36,.028,.07,jasna)
        f.block(0,0.,h-.13,w+.02,.05,.09,jasna)
        if bok == 0:
            for i in range(3*n):
                f.block(((i+.5)/(3*n)-.5)*(w-.4),0.,h-.225,.08,.04,.09,jasna)
            for c in szczyty:             # a cross gable over three bays
                u = (c-(n-1)/2)*OŚ
                f.block(u,0.,h/2+.13,3*OŚ,.07,h-.14,mur)
                siodło(Układ(q,u,-l/2+.63,0,pi/2),1.4,3*OŚ,h+.2,.8,dach,mur,.09,.045)
                f.block(u,.07,1.2,3*OŚ-.02,.028,.07,jasna)
                f.block(u,.07,h+.2,3*OŚ+.03,.035,.08,jasna)
                okno(f,u,h+.36,.3,.42,barwy[0][0],y=.07)
        for i in range(n):
            u, para = (i-(n-1)/2)*OŚ, barwy[(i//5)%len(barwy)]
            y = na(u) if bok == 0 else 0.
            if bok == 0 and i%5 == 2:
                drzwi(f,u,.2,para[1],'Kamień jasny',y)
            else:
                okno(f,u,.46,.3,.52,para[0],y=y,pełne=bok == 0)
            okno(f,u,1.42,.3,.5,para[0],y=y,pełne=bok == 0)
        for i in range(0,n+1,5):          # pilasters between the houses, with a drainpipe beside them
            u = (i-n/2)*OŚ
            u = max(-w/2+.09,min(w/2-.09,u))
            if not na(u) or bok:
                f.block(u,0.,h/2+.06,.17,.036,h-.24,mur)
                if bok == 0 and i < n:
                    f.tube((u+.13,.05,.1),(u+.13,.05,h-.05),.022,'Blacha',5)
        f.tube((-w/2-.06,.13,h-.03),(w/2+.06,.13,h-.03),.035,'Blacha',5)
    m = max(2,round(n/4))
    for i in range(m):
        komin(q,((i+.5)/m-.5)*w*.94+.12,.12*(1 if i%2 else -1),h+.7,h+r+.42)
    for i in range(1,n-1,3):              # skylights and small dormers on the front slope
        u = (i-(n-1)/2)*OŚ
        if na(u) or na(u-OŚ) or na(u+OŚ):
            continue
        s = r/(l/2)
        if i%2:
            v0, v1 = -.86*l/2+.1, -.52*l/2
            P = lambda e,v,o: (u+e,v,h+r+s*v+.062+o)
            q.face([P(-.17,v0,0.),P(.17,v0,0.),P(.17,v1,0.),P(-.17,v1,0.)],'Blacha')
            q.face([P(-.13,v0+.05,.012),(P(.13,v0+.05,.012)),P(.13,v1-.05,.012),P(-.13,v1-.05,.012)],'Szyba')
        else:
            q.block(u,-.62,h+.5,.5,.9,.5,'Blacha')
            siodło(Układ(q,u,-.56,0,pi/2),1.1,.5,h+.74,.2,dach,'Blacha',.06,.035)
            g = Ściana(q,0,.5,2.14,(u,0.))
            g.pole(-.17,.17,h+.36,h+.7,.012,'Biel')
            g.pole(-.14,-.012,h+.39,h+.67,.018,los.choice(szyby))
            g.pole(.018,.14,h+.39,h+.67,.018,los.choice(szyby))
    return q


SKOS = radians(66.)                       # the rows run back to the right and turn their long sides to the evening sun
MURY, DACHY = ('Cegła','Cegła ruda','Cegła ciemna'), ('Papa','Dachówka ciemna','Papa stara','Dachówka stara')
CZ, ZI, NI = ('Karmin','Zieleń'), ('Zieleń','Karmin'), ('Karmin','Granat')
DOMY = (                                  # x, d, bays, turn, brick, roof, cross gables, paint
    (-24.6,-25.6,14,SKOS,0,1,(),(CZ,ZI)), (-16.4,-24.3,14,SKOS,1,0,(),(ZI,CZ)), (-7.9,-23.2,14,SKOS,0,0,(7,),(CZ,ZI)), (11.6,-21.9,14,SKOS,0,1,(7,),(ZI,CZ)), (20.2,-21.,14,SKOS,1,2,(),(CZ,NI)), (28.4,-20.2,14,SKOS,0,0,(),(ZI,)),
    (-20.4,-43.4,12,SKOS,2,2,(),(CZ,)), (-12.3,-42.6,12,SKOS,1,1,(),(ZI,CZ)), (17.2,-42.4,12,SKOS,0,0,(),(CZ,ZI)), (25.4,-43.6,12,SKOS,1,2,(),(ZI,)),
    (-20.3,-54.7,18,radians(4.5),1,0,(4,13),(ZI,CZ)), (-6.9,-53.6,19,radians(4.5),0,1,(4,14),(CZ,ZI)), (10.9,-52.9,19,radians(4.5),0,0,(4,14),(ZI,CZ)), (24.6,-51.9,18,radians(4.5),1,1,(9,),(CZ,ZI)),
    (15.8,-3.2,12,SKOS,0,1,(),(ZI,CZ)), (23.2,-1.6,13,SKOS,1,0,(),(CZ,)), (17.6,7.2,11,SKOS,2,2,(),(CZ,)))
for i,(x,d,n,a,m,t,szczyty,barwy) in enumerate(DOMY):
    p = city_parts()
    familok(p,x,d,n,a,mur=MURY[m],dach=DACHY[t],szczyty=szczyty,barwy=barwy)
    p.draw(f'Familok • {i+1:02d}',0,0,0)


# --- The town behind and its landmarks -------------------------------------------------------------------------------------------

group('14  •  Miasto')


W = lambda g: LINIA+g*(.56-LINIA)          # a row of the frame between the horizon (0) and the near edge of the town (1)


def postaw(name, parts, u, g, turn=0., k=1., *, flood=0., haze=.12, przed=5., szer=1.):
    """Stand a landmark where it shows at u and W(g) in the frame and keep the view to it open."""
    x, d = town.spot(u,W(g))
    town.put(parts,x,d,turn,name=name,scale=k,flood=flood,haze=haze)
    w = (max(v[0] for v in parts.vs)-min(v[0] for v in parts.vs))*szer
    town.reserve(x*(d-przed/2-lens.d)/(d-lens.d),d-przed/2,w,przed)
    return x, d


def kopalnia_guido():
    """The second headframe, with its engine house and a hall, farther off."""
    p, vs = city_parts(), bd.headframe(4.6,tone='7a4a3a')
    for m,i in vs.slots.items():
        p.add(vs.vs,[f for f,j in zip(vs.fs,vs.ids) if j == i],m)
    hala(Układ(p,3.7,.4),2.6,1.7,1.35,.6,3,schodki=False)
    hala(Układ(p,-2.7,.9,0,.06),2.9,1.8,1.5,.7,3,mur='Cegła ruda',dach='Dachówka stara',schodki=False)
    return p


def stadion():
    """A football ground: high stands under white roofs on three sides, a low bank towards us, four masts with floodlights."""
    p, W, L = city_parts(), 8.6, 6.4
    p.block(0,0,-.2,W+2.6,L+2.6,.5,'Beton')
    p.face([(-W/2,-L/2,.07),(W/2,-L/2,.07),(W/2,L/2,.07),(-W/2,L/2,.07)],'5f9a45')
    for u0,u1,v0,v1 in ((-.03,.03,-2.7,2.7),(-3.7,3.7,-2.75,-2.68),(-3.7,3.7,2.68,2.75),(-3.74,-3.67,-2.7,2.7),(3.67,3.74,-2.7,2.7)):
        p.face([(u0,v0,.084),(u1,v0,.084),(u1,v1,.084),(u0,v1,.084)],'Biel')
    for a,far,w,wys in ((0,L/2,W,0),(pi/2,W/2,L,1),(pi,L/2,W,1),(-pi/2,W/2,L,1)):
        q = Układ(p,0,0,0,a)
        for j,m in enumerate(('Granat','Biel','Karmin') if wys else ('Granat',)):
            v0, v1, z0, z1 = far+.1+.42*j, far+.52+.42*j, .16+.34*j, .5+.34*j
            q.face([(w/2+.1,-v0,z0),(-w/2-.1,-v0,z0),(-w/2-.1,-v1,z1),(w/2+.1,-v1,z1)],m)
            q.face([(-w/2-.1,-v0,z0-.34 if j else 0.),(w/2+.1,-v0,z0-.34 if j else 0.),(w/2+.1,-v0,z0),(-w/2-.1,-v0,z0)][::-1],'Beton')
        if not wys:
            continue
        q.block(0,-far-1.44,.75,w+.4,.1,1.5,'Beton')
        n = round(w/.6)
        for k in range(n):
            u = ((k+.5)/n-.5)*w
            q.block(u,-far-1.51,.66,.42,.05,.9,'Okno ciepłe')
            q.tube((u,-far-1.44,1.4),(u,-far-1.3,2.12),.035,'Biel',n=4)
        dach = [(e*(w/2+.45),-far-v,z+t) for t in (0.,.1) for v,z in ((1.8,1.8),(-.05,2.12)) for e in (-1,1)]
        q.add(dach,[(4,5,7,6),(1,0,2,3),(0,1,5,4),(3,2,6,7),(2,0,4,6),(1,3,7,5)],'Biel')
    for x in (-1,1):
        for d in (-1,1):
            u, v = x*(W/2+1.5), d*(L/2+1.5)
            for e in (-.1,.1):
                p.tube((u+e,v,0),(u+.3*e,v,4.),.05,'Stal',n=4)
            p.block(u,v,4.2,.96,.12,.6,'Blacha')
            p.face([(u-.42,v-.07,3.96),(u+.42,v-.07,3.96),(u+.42,v-.07,4.44),(u-.42,v-.07,4.44)],'Lampa')
    return p


def koksownia():
    """A coking plant: the long battery, a coal tower and the quenching tower under its cloud."""
    p = city_parts()
    p.block(0,0,.6,5.6,1.1,1.2,'Cegła ciemna')
    for i in range(18):
        p.block((i-8.5)*.3,-.57,.56,.11,.05,.9,'Czerń')
    p.block(0,0,1.26,5.7,1.24,.1,'Beton')
    p.block(1.2,0,1.85,1.2,1.2,3.4,'Beton')
    p.block(1.2,0,3.62,1.3,1.3,.14,'Blacha')
    p.block(2.6,.2,2.4,2.4,.3,.26,'Rdza')
    q = Układ(p,-3.7,.1)
    skrzynia(q,(.75,.7,.7,0.),(.52,.5,.5,2.7),'Drewno stare')
    q.block(0,0,2.74,1.12,1.08,.1,'Blacha')
    p.plumes = [(2.7,.42,4.4)]
    return p


postaw('Guido',kopalnia_guido(),-5.15,0.73,.12,.86,haze=.1,przed=3.)
postaw('Stadion',stadion(),9.6,0.62,.1,.8,haze=.08,przed=9.,flood=.25)
postaw('Koksownia',koksownia(),6.,0.39,.08,.86,haze=.2,przed=4.)
for u,g,h,para in ((3.75,0.35,5.6,2.2),(4.35,0.34,4.4,0.),(8.1,0.31,5.,1.8)):
    town.put(bd.chimney(h,tone='b98a72' if h < 5 else 'c9bdb0',bands=None if h < 5 else 'c2503a',steam=para),*town.spot(u,W(g)),name='Komin',haze=.24)
for u,g,h,w,l in ((-13.9,0.39,4.6,2.6,1.),(-16.2,0.36,4.6,2.6,1.),(-18.6,0.4,4.6,2.6,1.),(-3.6,0.33,3.4,2.4,1.),(14.6,0.35,4.2,2.6,1.),(17.9,0.36,4.8,1.5,1.5),(19.7,0.35,4.8,1.5,1.5)):
    town.put(bd.skyscraper(h*.62,w*.74,l*.8,style='ribbon',tone='d9d2c6'),*town.spot(u,W(g)),.2,name='Osiedle',haze=.2)


def dzielnice(x, d):
    """Streets of brick next to the park, then blocks of flats, gardens and woods."""
    u, q = x*lens.scale(d,town.base(d)), okolica.random()
    if d < 30:
        return 'quarter' if q < .62 else 'villas' if q < .9 else 'park'
    if d < 58:
        return 'quarter' if q < .42 else 'villas' if q < .7 else 'industry' if q < .82 else 'copse'
    return 'copse' if q < .5 else 'villas' if q < .72 else 'estate' if q < .8 else 'field'


okolica = Random(1905)
town.fill(dzielnice,walls=('b4573c','c9764f','9a4a38','e6cfa4','efe3cc','b86a4a','d9b58e'),roofs=('8a4a3a','7d5a4c','a9573d','6c6470','94593f'),floors=(2,3,3),roof=('gable','hip','gable'),
          slabs=(4,5,8),lamps=4,leafy=1.3,lit=.32,where=lambda x,d: d > granica(x)+.15,fit=True)
town.stats()


# --- The spoil heap, the woods, the power station and the mountains ------------------------------------------------------------------

group('15  •  Horyzont')
KIM = LINIA+.0002
bd.hills('Las makoszowski',[(-31,.42),(-24,.5),(-18,.36),(-12,.44),(-7,.3),(-3.4,.2),(0,.17),(3.4,.2),(6,.3),(10,.34),(14,.42),(19,.5),(25,.42),(31,.46)],d=118.,foot=KIM,haze=.27,seed=8,detail=.8,
         woods=('3a5a40','5f7a48'),canopy=.13,lights=(16,-22.,22.))
bd.hills('Hałda',[(-31,-.4),(6.6,-.4),(7.6,.16),(9.,1.12),(9.8,1.62),(12.6,1.8),(14.2,1.58),(15.,1.08),(16.6,.94),(18.4,.2),(19.2,-.4),(31,-.4)],d=112.,foot=KIM,haze=.22,seed=5,detail=.8,
         woods=('5f7a48','8a9a5c'),canopy=.015)
rybnik = bd.hills('Płaskowyż Rybnicki',[(-31,.62),(-20,.5),(-9,.42),(-3,.3),(0,.24),(3,.34),(8,.5),(14,.66),(20,.78),(31,.7)],d=150.,foot=KIM,haze=.46,seed=15,detail=.6,canopy=.05)
bd.mountains('Beskidy',[(-31,1.2),(-27,1.5),(-23.5,1.3),(-20.5,1.72),(-17.8,1.5),(-15.2,1.95),(-13.1,1.66),(-10.8,1.84),(-8.6,1.4),(-6.6,1.22),(-4.6,.84),(-2.8,.5),(-1.2,.32),(2.,.2),(8.,.1),(31,-.1)],
             d=205.,foot=KIM,haze=.6,sky=.3,rugged=.42,cover=('5d7284','71879a'),treeline=1.4,seed=21,mist=.24)
bd.mountains('Jesioniki',[(-31,-.5),(-4.,.2),(-2.,.72),(1.,.8),(2.4,.86),(5.,.86),(8.,.98),(11.5,1.2),(14.,1.05),(17.5,1.26),(21.,1.02),(26,.9),(31,.8)],d=284.,foot=KIM,haze=.74,sky=.34,rugged=.24,cover=('6a7f92','7d91a4'),
             treeline=1.5,seed=33,mist=.2)
for u,h in ((4.55,1.5),(5.5,1.6),(6.45,1.5)):       # the power station on its lake, 27 km away
    x, d, z = rybnik.crest(u)
    bd.put(bd.cooling_tower(h/lens.scale(d,z),steam=1.6/lens.scale(d,z) if h > 1.55 else 0.),'Elektrownia',x,d,z-.12*h,haze=.42,paint=True,sky=.2)
for u,h in ((3.7,2.7),(7.3,2.5)):
    x, d, z = rybnik.crest(u)
    bd.put(bd.chimney(h/lens.scale(d,z),r=.05/lens.scale(d,z)),'Elektrownia',x,d,z-.1,haze=.42,paint=True,sky=.2)
x, d, z = rybnik.crest(20.6)              # the wooden radio tower of Gliwice, small and far to the right
bd.put(bd.tv_tower(1.5/lens.scale(d,z),lattice=True,mast='7a5236'),'Radiostacja Gliwice',x,d,z-.1,haze=.3,paint=True)


# --- The coal train ------------------------------------------------------------------------------------------------------------------

group('20  •  Kolejka wąskotorowa')
SZYNA, SKŁAD = .1, 1.2                    # top of the rails, size of the train
ROZSTAW = .125*SKŁAD
p = city_parts()
n = round(TOR.dł/.9)
for i in range(n):
    (x0,d0,_), (x1,d1,_) = TOR.at(TOR.dł*i/n), TOR.at(TOR.dł*(i+1)/n-1e-6)
    a = atan2(d1-d0,x1-x0)
    for o in (-ROZSTAW,ROZSTAW):
        u, v = -sin(a)*o, cos(a)*o
        belka(p,(x0+u,d0+v,float(teren(x0,d0))+SZYNA-.018),(x1+u,d1+v,float(teren(x1,d1))+SZYNA-.018),.026,.036,'Stal',(0.,0.,1.))
for i in range(round(TOR.dł/.29)):
    s = .1+.29*i
    if s < TOR.dł and abs(s-PRZEJAZD) > .86:
        x, d, a = TOR.at(s)
        Układ(p,x,d,float(teren(x,d)),a).block(0,0,.045,.1,.54,.05,'Podkład')
p.draw('Tor',0,0,0)


def parowóz(p, s):
    """A small tank engine on four axles, heading right."""
    x, d, a = TOR.at(s)
    q, L, Cz = Układ(p,x,d,float(teren(x,d))+SZYNA,a,SKŁAD), 'Lokomotywa', 'Czerń'
    q.block(0,0,.21,2.12,.3,.11,Cz)
    for u in (-1.08,1.08):
        q.block(u,0,.22,.05,.54,.17,'Karmin')
        q.tube((u,0,.2),(u*1.1,0,.2),.05,'Stal',n=8)
    for v in (-1,1):
        for u in (-.6,-.21,.18,.57):
            q.tube((u,v*.1,.13),(u,v*.17,.13),.13,'Stal',n=14)
            q.tube((u,v*.17,.13),(u,v*.182,.13),.1,'Karmin',n=12)
        q.block(-.015,v*.2,.11,1.3,.02,.04,'Stal')
        q.tube((.18,v*.225,.12),(.76,v*.225,.21),.02,'Stal',n=4)
        q.tube((.7,v*.25,.23),(1.,v*.25,.23),.09,Cz,n=10)
        q.block(.1,v*.29,.5,.96,.13,.4,L)
        q.face([(u,v*.361,z) for u,z in ((-.33,.35),(.53,.35),(.53,.65),(-.33,.65))][::-v],'Żółć')
        q.face([(u,v*.364,z) for u,z in ((-.31,.37),(.51,.37),(.51,.63),(-.31,.63))][::-v],L)
        q.block(-.67,v*.33,.86,.06,.05,.44,L)
        q.face([(u,v*.312,z) for u,z in ((-.9,.72),(-.42,.72),(-.42,1.04),(-.9,1.04))][::-v],'Mrok')
    q.tube((-.36,0,.62),(.74,0,.62),.23,L,n=16)
    q.tube((.74,0,.62),(1.03,0,.62),.237,Cz,n=16)
    q.tube((1.03,0,.62),(1.05,0,.62),.17,'Stal',n=12)
    q.block(.87,0,.34,.27,.32,.2,Cz)
    for u in (.61,.735):
        q.tube((u-.012,0,.62),(u+.012,0,.62),.243,'Mosiądz',n=16)
    lathe(q,.88,0,[(.8,.1),(.88,.068),(1.18,.074),(1.22,.108),(1.3,.108),(1.3,.07)],Cz,10)
    lathe(q,.36,0,[(.8,.12),(.97,.115),(1.03,.08),(1.06,.02)],'Mosiądz',10)
    lathe(q,.02,0,[(.8,.1),(.94,.095),(.99,.04)],L,10)
    q.block(-.67,0,.5,.62,.64,.5,L)
    q.block(-.67,0,.9,.56,.62,.34,'Mrok')
    for u in (-.375,-.965):
        q.block(u,0,.9,.05,.66,.4,L)
        for v in (-.19,.19):
            q.tube((u-.03,v,.94),(u+.03,v,.94),.075,'Szyba',n=9)
    rings(q,[[(-1.06,-b,z),(-.27,-b,z),(-.27,b,z),(-1.06,b,z)] for b,z in ((.38,1.08),(.39,1.11),(.27,1.17),(.1,1.2))],Cz)
    q.block(-1.04,0,.47,.12,.62,.44,L)
    q.block(-1.03,0,.71,.16,.5,.07,'Węgiel')
    for v,z,r in ((0.,.93,.065),(-.2,.36,.045),(.2,.36,.045)):
        q.tube((1.02,v,z),(1.1,v,z),r,'Lampa',n=9)
        q.tube((.98,v,z),(1.05,v,z),r*1.2,Cz,n=9)
    q.vertical(-.66,-.24,.72,.95,.06,'Granat',.075,6)
    q.vertical(-.66,-.24,.95,1.04,.045,'ebad87',n=6)
    return q.punkt(.88,0,1.26)


def wagonik(p, s, m):
    """A steel wagon on two axles, heaped with coal."""
    x, d, a = TOR.at(s)
    q = Układ(p,x,d,float(teren(x,d))+SZYNA,a,SKŁAD)
    q.block(0,0,.2,1.24,.26,.07,'Czerń')
    for u in (-.4,.4):
        for v in (-1,1):
            q.tube((u,v*.1,.11),(u,v*.16,.11),.11,'Stal',n=11)
    rings(q,[[(-a_,-b_,z),(a_,-b_,z),(a_,b_,z),(-a_,b_,z)] for a_,b_,z in ((.5,.18,.24),(.6,.3,.4),(.6,.3,.72))],m)
    for v in (-1,1):
        q.block(0,v*.31,.7,1.24,.04,.05,'Czerń')
        for u in (-.55,-.2,.2,.55):
            q.block(u,v*.31,.55,.05,.03,.3,'Czerń')
    for u in (-.62,.62):
        q.tube((u,0,.2),(u*1.16,0,.2),.03,'Stal',n=5)
    g = 9                                 # a lumpy heap
    top = [[.74+.19*max(0.,1-(2*i/g-1)**4)*max(0.,1-(2*j/4-1)**2)*los.uniform(.75,1.15) for j in range(5)] for i in range(g+1)]
    P = lambda i,j: (1.16*(i/g-.5),.54*(j/4-.5),top[i][j])
    for i in range(g):
        for j in range(4):
            q.face([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],'Węgiel')


p = city_parts()
SP = TOR.przy(6.2)
komin_parowozu = parowóz(p,SP)
for i in range(8):
    wagonik(p,SP-(1.14+.74+1.46*i)*SKŁAD,('Rdza','Kamień','Rdza','Lokomotywa')[i%4])
p.draw('Pociąg z węglem',0,0,0)
bd.plume('Parowóz',komin_parowozu[0],komin_parowozu[1],komin_parowozu[2],2.7,mouth=.09,lean=-1.1,wide=.25,haze=.02,seed=6,paint=False)


def płot(p, punkty, h=.36, m='Drewno stare', gęsto=.17, k=1.):
    """A picket fence through (x, d) points."""
    for (a,b),(c,e) in zip(punkty,punkty[1:]):
        L, kurs = hypot(c-a,e-b), atan2(e-b,c-a)
        q = Układ(p,a,b,float(teren((a+c)/2,(b+e)/2)),kurs,1.)
        for z in (.3,.78):
            q.block(L/2,.012,z*h,L,.02,.035,m)
        n = max(1,round(L/gęsto))
        for i in range(n+1):
            if i%7 == 0:
                q.block(L*i/n,.02,h*.5,.05,.05,h*1.08,m)
            else:
                q.block(L*i/n,-.008,h*.5,.06,.016,h*(.94+.1*(i%2)),m)


p = city_parts()                          # the level crossing: barriers down, crosses and lamps
for s,o in ((-1,-.95),(1,.95)):
    x, d, a = TOR.at(PRZEJAZD,o)
    q = Układ(p,x,d,float(teren(x,d)),a+(pi if s > 0 else 0.))
    q.block(-1.02,0,.24,.13,.13,.48,'Stal')
    for i in range(9):
        q.block(-.98+.24*(i+.5),0,.47,.24,.035,.05,'Karmin' if i%2 else 'Biel')
    q.block(1.12,0,.23,.05,.05,.46,'Stal')
    q.vertical(-1.3,.05,0,1.15,.025,'Stal',n=5)
    for e in (-1,1):
        belka(q,(-1.3-.22,.013*e,1.02-.11*e),(-1.3+.22,.013*e,1.02+.11*e),.07,.02,'Biel')
    q.tube((-1.3,-.02,.74),(-1.3,-.07,.74),.055,'Karmin',n=8)
p.draw('Przejazd',0,0,0)


# --- Plants ----------------------------------------------------------------------------------------------------------------------------

group('21  •  Ogródki')
KWIAT = ('3f6a33','5f8f45','f8f1df','f6d24e','f29a34','dc3a30','ea7aa2','a95ab8','6470cf','f7c3cf','8fb552')
ZIEL, BIEL, ŻÓŁĆ, POMARAŃCZ, CZERWIEŃ, RÓŻ, FIOLET, BŁĘKIT, JASNA = (0,1), 2, 3, 4, 5, 6, 7, 8, 10
kwiaty = Batch([foliage('Kwiat '+t,t) for t in KWIAT])
wiatr = np.random.default_rng(1909)


def połóż(batch, rogi, tony):
    """Add quads (n, 4, 3) in camera-local metres to a batch of leaves."""
    first, p = len(batch.vs), rogi.reshape(-1,3)
    batch.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    batch.fs.extend((k,k+1,k+2,k+3) for k in range(first,first+len(p),4))
    batch.ids.extend(np.asarray(tony).tolist())


def płatki(p, r, tony, przechył=.45):
    """Small square leaves or blossoms round the points p, turned upwards and a little towards the viewer."""
    n = len(p)
    o = np.stack((wiatr.normal(0,przechył,n),wiatr.normal(-.45,przechył,n),np.full(n,1.)),1)
    o /= np.linalg.norm(o,axis=1,keepdims=True)
    e = np.cross(o,np.stack((np.cos(np.arange(n)*2.4),np.sin(np.arange(n)*2.4),0*p[:,0]+.1),1))
    e /= np.linalg.norm(e,axis=1,keepdims=True)
    g = np.cross(o,e)
    r = np.asarray(r).reshape(-1,1)*np.ones((n,1))
    połóż(kwiaty,np.stack((p-e*r,p-g*r,p+e*r,p+g*r),1),tony)


def grzędy(p, wys, ton, k=1., liść=2, kwiat=3, r=.065):
    """Plants at the points p (n, 2): some leaves and some blossoms each."""
    n = len(p)
    at = np.stack((p[:,0],p[:,1],teren(p[:,0],p[:,1])+.03),1)
    for _ in range(liść):
        płatki(at+np.stack((wiatr.normal(0,.05*k,n),wiatr.normal(0,.05*k,n),wys*wiatr.uniform(.25,.7,n)),1),wiatr.uniform(.08,.12,n)*k,wiatr.choice(ZIEL,n),.7)
    for _ in range(kwiat):
        płatki(at+np.stack((wiatr.normal(0,.07*k,n),wiatr.normal(0,.07*k,n),wys*wiatr.uniform(.8,1.1,n)),1),wiatr.uniform(.8,1.2,n)*r*k,wiatr.choice(ton,n))


pola, płoty, szopy, zielnik = city_parts(), city_parts(), city_parts(), city_parts()


def uprawa(q, u0, u1, v0, v1, co):
    """A bed of soil with rows of one crop."""
    P = lambda u,v: q.punkt(u,v)[:2]
    łata(pola,[P(u0,v0),P(u1,v0),P(u1,v1),P(u0,v1)],'Grządka',.034,2.)
    a = {'kapusta':.27,'sałata':.2,'marchew':.15,'ziemniaki':.24,'fasola':.4,'pomidory':.3,'słoneczniki':.32,'dalie':.24,'truskawki':.2}[co]
    nu, nv = max(1,round((u1-u0-.1)/a)), max(1,round((v1-v0-.1)/max(.2,a)))
    pkt = np.array([P(u0+.05+(u1-u0-.1)*(i+.5)/nu,v0+.05+(v1-v0-.1)*(j+.5)/nv) for i in range(nu) for j in range(nv)])
    pkt = pkt+wiatr.normal(0,.012,pkt.shape)
    n, z = len(pkt), teren(pkt[:,0],pkt[:,1])+.03
    at = np.stack((pkt[:,0],pkt[:,1],z),1)
    if co == 'kapusta':
        for x,d,h in at.tolist():
            r = los.uniform(.095,.125)
            lathe(zielnik,x,d,[(h-.01,.6*r),(h+.5*r,1.1*r),(h+1.2*r,.8*r),(h+1.6*r,.2*r)],'Kapusta',6,los.random())
        płatki(np.repeat(at,2,0)+np.stack((wiatr.normal(0,.08,2*n),wiatr.normal(0,.08,2*n),np.full(2*n,.06)),1),.07,wiatr.choice((1,JASNA),2*n),.6)
    elif co == 'sałata':
        płatki(np.repeat(at,4,0)+np.stack((wiatr.normal(0,.035,4*n),wiatr.normal(0,.035,4*n),wiatr.uniform(.03,.1,4*n)),1),.06,wiatr.choice((JASNA,JASNA,1),4*n),.6)
    elif co == 'marchew':
        płatki(np.repeat(at,3,0)+np.stack((wiatr.normal(0,.04,3*n),wiatr.normal(0,.04,3*n),wiatr.uniform(.06,.17,3*n)),1),.05,wiatr.choice((1,1,0,JASNA),3*n),.8)
    elif co == 'ziemniaki':
        grzędy(pkt,.17,(1,1,BIEL),1.1,3,1,.04)
    elif co == 'truskawki':
        grzędy(pkt,.1,(CZERWIEŃ,),.9,3,1,.035)
    elif co == 'dalie':
        grzędy(pkt,.27,((CZERWIEŃ,POMARAŃCZ,ŻÓŁĆ),(RÓŻ,FIOLET,BIEL),(RÓŻ,RÓŻ,CZERWIEŃ))[los.randrange(3)],1.05,3,3,.075)
    elif co == 'pomidory':
        for x,d,h in at.tolist():
            zielnik.tube((x,d,h),(x+.01,d,h+.5),.012,'Drewno',n=4)
        płatki(np.repeat(at,7,0)+np.stack((wiatr.normal(0,.055,7*n),wiatr.normal(0,.055,7*n),wiatr.uniform(.08,.46,7*n)),1),.065,wiatr.choice(ZIEL,7*n),.8)
        płatki(np.repeat(at,3,0)+np.stack((wiatr.normal(0,.07,3*n),wiatr.normal(-.05,.04,3*n),wiatr.uniform(.1,.38,3*n)),1),.03,np.full(3*n,CZERWIEŃ),.5)
    elif co == 'fasola':                  # beans on tents of poles
        for x,d,h in at.tolist():
            for k in range(4):
                b = tau*k/4+.5
                zielnik.tube((x+.15*cos(b),d+.15*sin(b),h),(x-.03*cos(b),d-.03*sin(b),h+.78),.011,'Drewno',n=4)
        t = wiatr.uniform(0,1,14*n)
        b = wiatr.uniform(0,tau,14*n)
        płatki(np.repeat(at,14,0)+np.stack((.15*(1-t)*np.cos(b),.15*(1-t)*np.sin(b),.08+.64*t),1),.062,wiatr.choice((0,1,1,1,JASNA),14*n),.8)
        płatki(np.repeat(at,3,0)+np.stack((wiatr.normal(0,.08,3*n),wiatr.normal(-.03,.06,3*n),wiatr.uniform(.2,.6,3*n)),1),.028,np.full(3*n,CZERWIEŃ),.6)
    else:                                 # sunflowers
        for x,d,h in at.tolist():
            g = los.uniform(.62,.86)
            zielnik.tube((x,d,h),(x+.02,d-.02,h+g),.014,'Bukszpan',n=4)
            o = Vector((.05,-.9,.24)).normalized()
            e = o.cross(Vector((0,0,1))).normalized()
            t = e.cross(o)
            m, r = Vector((x+.03,d-.05,h+g)), los.uniform(.1,.13)
            zielnik.add([tuple(m)]+[tuple(m+(e*cos(-tau*i/20)+t*sin(-tau*i/20))*r*(1.08 if i%2 else .74)) for i in range(20)],[(0,i+1,(i+1)%20+1) for i in range(20)],'Słonecznik')
            zielnik.face([tuple(m+o*.012+(e*cos(-tau*i/7)+t*sin(-tau*i/7))*r*.56) for i in range(7)],'Jądro')
        płatki(np.repeat(at,5,0)+np.stack((wiatr.normal(0,.06,5*n),wiatr.normal(0,.06,5*n),wiatr.uniform(.1,.55,5*n)),1),.08,wiatr.choice(ZIEL,5*n),.8)


def altana(q, u, v, w, l, h, m, dach, turn=0.):
    """A garden shed with a door and a window."""
    g = Układ(q,u,v,0.,turn)
    x, d, _ = g.punkt(0.,0.)
    g.block(0,0,h/2-.02,w,l,h+.04,m)
    siodło(g,w,l,h,.34*l,dach,m,.07,.03)
    f = Ściana(g,0,w,l)
    f.pole(-.34*w,-.06*w,.03,.8*h,.012,'Biel')
    f.pole(-.31*w,-.09*w,.05,.77*h,.018,('Zieleń','Karmin','Granat')[round(9*h)%3])
    f.pole(.1*w,.38*w,.38*h,.8*h,.012,'Biel')
    f.pole(.13*w,.35*w,.42*h,.76*h,.018,'Szyba' if round(100*(x+d))%3 else 'Okno ciepłe')


def gołąb(q, u, v, z, a, m='Biel'):
    """A pigeon at rest."""
    c, s = cos(a), sin(a)
    q.tube((u-.055*c,v-.055*s,z+.045),(u+.045*c,v+.045*s,z+.065),.022,m,.032,n=5)
    q.tube((u+.04*c,v+.04*s,z+.07),(u+.06*c,v+.06*s,z+.115),.02,m,.017,n=5)
    q.tube((u-.05*c,v-.05*s,z+.05),(u-.12*c,v-.12*s,z+.035),.02,m,.012,n=4)


def gołębnik(q, u, v, turn, barwa, k=1.):
    """A pigeon loft: a striped cabin on a brick base, with landing boards, a wire run and a ladder."""
    g = Układ(q,u,v,0.,turn,k)
    g.block(0,0,.24,1.5,.96,.52,'Cegła ciemna')
    g.block(0,0,.88,1.56,1.02,.76,'Biel')
    f = Ściana(g,0,1.56,1.02)
    for i in range(7):                    # painted boards
        f.block((i-3)*.222,0.,.88,.111,.02,.74,barwa)
    for bok,w in ((1,1.02),(3,1.02)):
        e = Ściana(g,bok,1.56,1.02)
        for i in range(5):
            e.block((i-2)*.2,0.,.88,.1,.02,.74,barwa)
    siodło(g,1.56,1.02,1.26,.4,'Papa','Biel',.1,.04)
    for i in range(4):
        for j in range(2):
            u_, z = (i-1.5)*.3-.08, .72+.27*j
            f.płyta(łuk(u_,z-.02,.2,.23,4),.02,.014,'Biel')
            f.tafla(łuk(u_,z,.15,.18,4),.04,'Mrok')
            f.block(u_,.02,z-.03,.24,.15,.024,'Drewno')
    f.pole(.5,.72,.52,1.18,.026,'Zieleń')
    for i in range(6):                    # a ladder to the door
        f.block(.61,.12+.05*(5-i),.06+.08*i,.24,.03,.025,'Drewno')
    f.block(-.08,.02,1.2,1.24,.24,.03,'Drewno')
    for u_,v_,z,a,m in ((-.5,0.,1.68,.4,'Biel'),(-.22,0.,1.68,2.6,'Kamień'),(.1,0.,1.68,.2,'Biel'),(.42,0.,1.68,3.3,'Blacha'),(-.4,-.63,1.215,4.4,'Biel'),(.14,-.63,1.215,4.9,'Kamień'),(.42,-.63,1.215,4.2,'Biel')):
        gołąb(g,u_,v_,z,a,m)


jabłonie = []
CO = ('kapusta','sałata','marchew','ziemniaki','fasola','pomidory','słoneczniki','dalie','truskawki')


def działka(x, d, turn, w, l, wzór, szopa=None, drzewo=None, bramka=True):
    """A plot between picket fences: four beds along a path, a shed and an apple tree in two of its corners."""
    q = Układ(None,x,d,float(teren(x,d)),turn)
    P = lambda u,v: q.punkt(u,v)[:2]
    a, b = w/2-.08, l/2-.08
    plan.reserve(x,d,w,l,turn,fixed=True)
    płot(płoty,[P(-a,b),P(-a,-b),P(-.26,-b)],.34)
    płot(płoty,[P(.26,-b),P(a,-b)],.34)
    łata(pola,[P(-.15,-b),P(.15,-b),P(.15,b),P(-.15,b)],'Chodnik',.04,3.)
    pola_ = [(-a+.1,-.2,-b+.12,-.06),(.2,a-.1,-b+.12,-.06),(-a+.1,-.2,.06,b-.08),(.2,a-.1,.06,b-.08)]
    for (u0,u1,v0,v1),co in zip(pola_,wzór):
        if co:
            uprawa(q,u0,u1,v0,v1,co)
    if szopa:
        u, m, dach = szopa
        altana(Układ(szopy,x,d,float(teren(x,d)),turn),u*(a-.52),b-.42,.94,.7,.74,m,dach)
    if drzewo:
        jabłonie.append((*P(drzewo*(a-.5),b-.55),1.35))


D1, S1, Z1 = 'Drewno', 'Drewno stare', 'Zieleń'
DZIAŁKI = (                               # left of the lane, then right of it, then beside the upper yard
    (-7.3,-36.3,.05,3.,2.7,('kapusta','dalie','sałata',None),(1,D1,'Papa'),None), (-4.2,-36.2,.03,2.9,2.7,('truskawki','kapusta','pomidory','marchew'),None,1), (-1.2,-36.2,0.,2.8,2.7,('dalie','sałata',None,'fasola'),(-1,'Tynk krem','Dachówka ciemna'),None),
    (-6.6,-39.5,.05,3.,2.9,('marchew','ziemniaki','słoneczniki','fasola'),None,None), (-3.5,-39.4,.03,2.9,2.9,('dalie','kapusta','dalie',None),(1,'Granat','Papa'),-1), (-.6,-39.4,0.,2.7,2.9,('sałata','truskawki','kapusta','słoneczniki'),None,None),
    (-7.4,-42.8,.05,3.,2.9,('kapusta','marchew',None,'pomidory'),(-1,S1,'Papa'),1), (-4.3,-42.7,.03,2.9,2.9,('ziemniaki','dalie','sałata','kapusta'),None,-1), (-1.3,-42.7,0.,2.7,2.9,('fasola','truskawki','dalie',None),(1,Z1,'Dachówka stara'),None),
    (4.7,-36.7,-.03,2.8,2.7,('dalie','kapusta',None,'słoneczniki'),(-1,Z1,'Papa'),None), (7.7,-37.2,-.1,2.9,2.7,('sałata','pomidory','kapusta','dalie'),None,-1), (10.8,-37.9,-.15,2.9,2.7,('kapusta','ziemniaki','fasola',None),(1,D1,'Dachówka ciemna'),None),
    (4.6,-39.9,-.03,2.8,2.9,('truskawki','marchew','pomidory','sałata'),None,1), (7.6,-40.4,-.1,2.9,2.9,('kapusta','dalie',None,'ziemniaki'),(-1,'Tynk krem','Papa'),None), (10.7,-41.1,-.15,2.9,2.9,('dalie','sałata','słoneczniki','kapusta'),None,-1),
    (4.7,-43.1,-.03,2.8,2.9,('ziemniaki','fasola','dalie',None),(1,S1,'Papa'),None), (7.7,-43.7,-.1,2.9,2.9,('marchew','kapusta','sałata','dalie'),None,1),
    (6.,-27.5,.06,3.2,2.5,('kapusta','dalie','sałata','pomidory'),None,None), (6.4,-24.7,.06,3.2,2.6,('truskawki','kapusta','fasola',None),(1,D1,'Papa'),None), (6.8,-21.8,.08,3.4,2.6,('dalie','sałata','słoneczniki','kapusta'),None,-1))
for x,d,a,w,l,wzór,szopa,drz in DZIAŁKI:
    działka(x,d,a,w,l,wzór,szopa,drz)
for x,d,a,w,l,m,dach in ((-14.6,-35.8,.1,1.1,.8,Z1,'Papa'),(13.8,-35.2,-.2,1.1,.8,D1,'Papa'),(-22.6,-37.6,.2,1.2,.9,S1,'Papa'),(21.6,-37.,-.3,1.2,.9,'Granat','Papa'),(-9.,-46.2,.1,1.1,.8,D1,'Dachówka stara'),(12.6,-46.,-.1,1.1,.8,S1,'Papa')):
    altana(Układ(szopy,x,d,float(teren(x,d)),a),0,0,w,l,.8,m,dach)
    plan.reserve(x,d,w+.2,l+.2,a,fixed=True)


# --- The yard ----------------------------------------------------------------------------------------------------------------------------

group('22  •  Podwórko')


def komórki(p, x, d, n, turn, m='Cegła ruda'):
    """A row of brick sheds for coal, rabbits and bicycles."""
    a, l = .56, 1.15
    q, w = Układ(p,x,d,float(teren(x,d)),turn), n*a+.16
    plan.reserve(x,d,w+.3,l+.3,turn,fixed=True)
    q.block(0,0,.44,w,l,.98,m)
    pulpit(q,w,l,.95,1.16,'Papa')
    for e in (-1,1):                      # brick fills the ends below the sloping roof
        q.add([(e*(w/2-.02),v,z) for v,z in ((-l/2,.9),(l/2,.9),(l/2,1.15),(-l/2,.95))],[(0,1,2,3) if e > 0 else (3,2,1,0)],m)
    f = Ściana(q,0,w,l)
    for i in range(n):
        u = (i-(n-1)/2)*a
        f.pole(u-.19,u+.19,.0,.76,.012,'Biel')
        f.pole(u-.16,u+.16,.0,.73,.02,('Zieleń','Karmin','Granat','Zieleń','Drewno')[i%5])
        f.block(u+.09,.02,.38,.04,.02,.05,'Mosiądz')


def sznur(p, x0, d0, x1, d1, seed, h=.92):
    """A washing line between two posts, with sheets, shirts, trousers and towels."""
    rng, L = Random(seed), hypot(x1-x0,d1-d0)
    q = Układ(p,x0,d0,float(teren(x0,d0)),atan2(d1-d0,x1-x0))
    for u in (0.,L):
        q.vertical(u,0,0,h+.06,.026,'Stal',n=6)
        q.block(u,0,h+.04,.035,.46,.035,'Stal')
    for v in (-.18,.18):
        q.tube((0,v,h+.03),(L,v,h+.03),.007,'Biel',n=3)
        u = .12+.2*rng.random()
        while u < L-.5:
            co = rng.choice(('prześcieradło','koszula','koszula','spodnie','ręcznik','prześcieradło'))
            w = dict(prześcieradło=.62,koszula=.36,spodnie=.27,ręcznik=.26)[co]
            m = rng.choice(('Biel','Biel','Krem','bcd3e6','e7a9a0') if co == 'prześcieradło' else ('Biel','Karmin','Granat','8fb6d8','e8c257','d98a8a','Zieleń') if co != 'spodnie' else ('Granat','3b4a63','5a5550'))
            t, s = h+.035, rng.uniform(-.03,.03)
            if co == 'koszula':
                obrys = [(u+.09,t-.42),(u+.27,t-.42),(u+.27,t-.16),(u+.35,t-.24),(u+.39,t-.17),(u+.27,t),(u+.09,t),(u-.03,t-.17),(u+.01,t-.24),(u+.09,t-.16)]
            elif co == 'spodnie':
                obrys = [(u,t-.56),(u+.1,t-.56),(u+.135,t-.2),(u+.17,t-.56),(u+.27,t-.56),(u+.26,t),(u+.01,t)]
            else:
                g = .58 if co == 'prześcieradło' else .4
                obrys = [(u,t-g+s),(u+w*.5,t-g-s*.5),(u+w,t-g+s*.3),(u+w,t),(u,t)]
            n = len(obrys)
            P = lambda y: [(a,v+y+(.05*sin(7*a+v)*(t-b)/.5),b) for a,b in obrys]
            q.add(P(-.006)+P(.006),[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)
            u += w+rng.uniform(.03,.1)


def trzepak(p, x, d, turn):
    """The frame for beating carpets, meeting place of every yard."""
    q = Układ(p,x,d,float(teren(x,d)),turn)
    for u in (-.55,.55):
        q.tube((u,0,0),(u,0,.68),.026,'Stal',n=6)
    for z in (.68,.38):
        q.tube((-.56,0,z),(.56,0,z),.024,'Stal',n=6)
    for v,z0 in ((-.03,.2),(.03,.34)):
        q.block(-.14,v,(z0+.7)/2,.5,.02,.7-z0,'Karmin')
        q.block(-.14,v*1.5,(z0+.7)/2,.38,.012,.56-z0,'Żółć')
    q.block(-.14,0,.71,.5,.08,.02,'Karmin')


p = city_parts()
komórki(p,-1.2,-18.1,8,radians(6.))
gołębnik(Układ(p,0,0,0.),-2.9,-20.6,.12,'Granat',1.05)
gołębnik(Układ(p,0,0,0.),7.7,-18.9,.05,'Zieleń',1.05)
gołębnik(Układ(p,0,0,0.),8.4,-46.4,-.05,'Karmin',1.05)
gołębnik(Układ(p,0,0,0.),-11.4,-36.1,.1,'Karmin',1.05)
for x,d in ((-2.9,-20.6),(7.7,-18.9),(8.4,-46.4),(-11.4,-36.1)):
    plan.reserve(x,d,2.1,1.5,0.,fixed=True)
SZNURY = (-5.5,-24.3,-1.6,-23.7), (-6.1,-26.2,-2.2,-25.6), (-4.9,-22.5,-1.,-21.9), (-15.,-19.9,-11.7,-19.4), (14.6,-19.4,17.6,-18.9), (-9.6,-49.3,-6.2,-49.1), (-3.6,-49.,-.6,-48.8), (4.8,-48.7,8.2,-48.7), (17.6,-37.3,20.4,-38.)
for i,v in enumerate(SZNURY):
    sznur(p,*v,31+i)
trzepak(p,.35,-21.,.5)
trzepak(p,-13.6,-29.2,-.3)
q = Układ(p,-.35,-27.6,0.,.1)            # a sandpit
for u,v,w,l in ((0,-.72,1.7,.09),(0,.72,1.7,.09),(-.8,0,.09,1.36),(.8,0,.09,1.36)):
    q.block(u,v,.08,w,l,.2,D1)
q.face([(-.76,-.68,.09),(.76,-.68,.09),(.76,.68,.09),(-.76,.68,.09)],'Piasek')
for u,v in ((-.3,.2),(.1,-.2),(.32,.3)):
    lathe(q,u,v,[(.08,.13),(.17,.05),(.18,.02)],'Piasek',7)
q.vertical(.44,-.36,.09,.17,.04,'Karmin',.05,7)
p.draw('Podwórko • komórki i gołębniki',0,0,0)
p = city_parts()                          # hopscotch, chalked on the lane
x, d, a = DROŻYNA.at(47.8)
q = Układ(None,x,d,0.,a-pi/2)
for u,v in ((0,0),(0,.3),(-.15,.6),(.15,.6),(0,.9),(-.15,1.2),(.15,1.2)):
    for u0,u1,v0,v1 in ((u-.14,u+.14,v-.14,v-.115),(u-.14,u+.14,v+.115,v+.14),(u-.14,u-.115,v-.115,v+.115),(u+.115,u+.14,v-.115,v+.115)):
        p.face([(*q.punkt(a_,b_)[:2],.042) for a_,b_ in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))],'Biel')
p.draw('Road bed',0,0,0)
pola.draw('Crop rotation',0,0,0)
płoty.draw('Sztachety',0,0,0)
szopy.draw('Altany',0,0,0)
zielnik.draw('Clipped hedges • warzywa',0,0,0)
for x,d,n,a in ((-7.9,-23.2,14,SKOS),(-6.9,-53.6,19,radians(4.5)),(10.9,-52.9,19,radians(4.5)),(-16.4,-24.3,14,SKOS),(-12.3,-42.6,12,SKOS),(11.6,-21.9,14,SKOS)):     # geraniums on some of the sills
    q = Układ(None,x,d,0.,a)
    pkt = [q.punkt((i-(n-1)/2)*OŚ+e*.05,-GŁĘB/2-.13,z) for i in range(n) for z in (.5,1.46) if not (z < 1. and i%5 == 2) and los.random() < .42 for e in (-2,-1,0,1,2)]
    pkt = np.array(pkt)
    płatki(pkt+wiatr.normal(0,.015,pkt.shape),.052,wiatr.choice((1,CZERWIEŃ,CZERWIEŃ,CZERWIEŃ,RÓŻ),len(pkt)),.6)
    pkt = np.array([q.punkt(u,-GŁĘB/2-.32,0.)[:2] for u in np.arange(-n*OŚ/2+.1,n*OŚ/2,.24) if abs((u/OŚ+n/2)%5-2.5) > .62])
    grzędy(pkt+wiatr.normal(0,.04,pkt.shape),.3,(RÓŻ,BIEL,CZERWIEŃ,ŻÓŁĆ,FIOLET),1.1,3,3,.06)          # and flowers along the foot of the wall
kwiaty.flush('Terrace flowers • Ogródki')['breeze'] = .14


# --- The street with the tram and the bakery ------------------------------------------------------------------------------------------------

group('23  •  Ulica')
b = city_parts()
for o in (-.42,.42):
    for e in (-.14,.14):
        droga(b,ULICA,.018,'Stal',.036,o=o+e,n=1)
for x in np.arange(-44.,44.,1.7):         # broken lines beside the tracks
    s = ULICA.przy(float(x))
    if abs(x-1.6) > 1.6:
        for o in (-.92,.92):
            droga(b,ULICA,.022,'Biel',.036,s,s+.8,o,1.,1)
for i in range(9):                        # a crossing from the lane to the park
    o = -1.32+.33*i
    s = ULICA.przy(1.6)
    droga(b,ULICA,.09,'Biel',.042,s-.55,s+.55,o,1.,1)
b.draw('Road bed',0,0,0)


def tramwaj(p, s, o, k, pałąk=False):
    """One car of a tram, red with a cream band and without lettering."""
    x, d, kurs = ULICA.at(s,o)
    q = Układ(p,x,d,float(teren(x,d))+.045,kurs,k)
    def obrys(a, b, z):
        return [(-a+.16,-b,z),(a-.16,-b,z),(a,-b+.1,z),(a,b-.1,z),(a-.16,b,z),(-a+.16,b,z),(-a,b-.1,z),(-a,-b+.1,z)]
    rings(q,[obrys(1.72,.27,.03),obrys(1.74,.28,.12)],'Guma')
    rings(q,[obrys(1.82,.34,.11),obrys(1.86,.35,.2),obrys(1.86,.35,.46)],'Karmin')
    rings(q,[obrys(1.866,.356,.44),obrys(1.866,.356,.52)],'Krem',False)
    rings(q,[obrys(1.84,.335,.5),obrys(1.79,.32,.82)],'Okno ciepłe',False)
    rings(q,[obrys(1.83,.345,.8),obrys(1.83,.345,.89),obrys(1.72,.25,.97)],'Karmin')
    for v in (-1,1):
        for i in range(9):
            u = -1.62+3.24*i/8
            q.block(u,v*.334,.67,.06,.03,.32,'Karmin')
        for u in (-1.18,.02,1.2):         # doors
            q.block(u,v*.349,.45,.36,.02,.68,'Krem')
            for e in (-.085,.085):
                q.face([(u+w_,v*.3605,z) for w_,z in ((e-.065,.24),(e+.065,.24),(e+.065,.74),(e-.065,.74))][::-v],'Szyba')
    for e in (-1,1):
        for v in (-1,1):
            q.block(e*1.8,v*.27,.67,.06,.1,.32,'Karmin')
            q.block(e*1.862,v*.21,.32,.02,.09,.07,'Lampa')
        q.block(e*1.87,0,.17,.04,.34,.07,'Guma')
    q.block(.5,0,1.,.9,.3,.07,'Stal')
    if pałąk:
        for v in (-.14,.14):
            q.tube((-.8,v,.98),(-.42,v,1.24),.016,'Żelazo',n=4)
            q.tube((-.42,v,1.24),(-.78,v,1.5),.016,'Żelazo',n=4)
        q.block(-.77,0,1.51,.05,.5,.022,'Żelazo')
    for u in (-1.05,1.05):
        for e in (-.24,.24):
            for v in (-.17,.17):
                q.tube((u+e,v-.03,.1),(u+e,v+.03,.1),.1,'Żelazo',n=9)


for s,o in ((ULICA.przy(-1.),-.42),(ULICA.przy(21.),.42)):
    p = city_parts()
    for j in range(2):
        tramwaj(p,s-3.86*j,o,1.,j == 0)
    p.draw('Tramwaj',0,0,0)
p = city_parts()                          # masts with brackets, and the contact wire
prev = None
for i in range(14):
    x, d, kurs = ULICA.at(ULICA.przy(-39.+6.1*i),1.68)
    z = float(teren(x,d))
    q = Układ(p,x,d,z,kurs)
    q.vertical(0,0,0,1.95,.036,'Stal wieży',.026,6)
    q.tube((0,0,1.78),(0,-2.2,1.84),.016,'Stal wieży',n=4)
    q.tube((0,0,1.92),(0,-1.2,1.82),.01,'Stal wieży',n=3)
    here = [q.punkt(0,-1.68+o,1.6) for o in (-.42,.42)]
    if prev:
        for a,c in zip(prev,here):
            p.tube(a,c,.007,'Żelazo',n=3)
    prev = here
p.draw('Trakcja',0,0,0)


def precel(q, u, v, z, r, m='Mosiądz'):
    """A golden pretzel, the sign of the baker."""
    def P(t):
        # A bow whose two ends cross in the middle.
        a = -.62+(pi+1.24)*t
        x, y = 1.02*cos(a), .82*sin(a)
        return x, y
    for linia in ([P(i/18) for i in range(19)],[P(0.),(.42,-.52),(0.,-.12),(-.34,.34),(-.5,.72)],[P(1.),(-.42,-.52),(0.,-.12),(.34,.34),(.5,.72)]):
        for (a,b_),(c,e) in zip(linia,linia[1:]):
            q.tube((u+r*a,v,z+r*b_),(u+r*c,v,z+r*e),.15*r,m,n=7)


PIEKARNIA = (7.2,-9.,radians(6.3),.94)    # place, turn and size


def piekarnia(p, x, d, turn, k):
    """The bakery: a shop with a striped awning below, the baker's flat above, a pretzel over the door."""
    q, w, l, h = Układ(p,x,d,float(teren(x,d)),turn,k), 4.6, 2.5, 2.3
    plan.reserve(x,d,w+.5,l+1.5,turn,fixed=True)
    q.block(0,0,.02,w+.1,l+.13,.36,'Kamień')
    q.block(0,0,h/2,w,l,h,'Cegła jasna')
    q.block(0,-.02,.6,w+.05,l+.04,1.,'Tynk krem')
    siodło(q,w,l,h,1.,'Dachówka','Cegła jasna',.11,.05)
    f = Ściana(q,0,w,l)
    f.block(0,.02,1.17,w+.06,.09,.15,'Karmin')
    f.block(0,0.,h-.08,w+.02,.06,.1,'Kamień jasny')
    for u in (-1.5,1.42):                 # shop windows with loaves on their shelves
        f.block(u,.02,.63,1.36,.05,.86,'Biel')
        f.pole(u-.62,u+.62,.27,1.,.078,'Witryna')
        for j,z in enumerate((.3,.52,.74)):
            f.block(u,.074,z-.012,1.24,.05,.02,'Drewno')
            for i in range(7-j%2):
                a = u-.5+i*.168+.08*(j%2)
                q.tube(f.at(a-.055,.1,z+.05),f.at(a+.055,.1,z+.05),.048,'Chleb',.04,7)
        for e in (-.2,.215):
            f.block(u+e,.078,.63,.028,.03,.74,'Biel')
    f.block(-.05,.02,.56,.6,.05,1.,'Biel')
    f.pole(-.28,.18,.08,.98,.078,'Karmin')
    f.pole(-.2,.1,.42,.92,.085,'Witryna')
    f.block(-.05,.0,.05,.86,.5,.1,'Kamień jasny')
    n = 18                                # the awning
    for i in range(n):
        a, c, m = w*(i/n-.5)*.98, w*((i+1)/n-.5)*.98, 'Karmin' if i%2 else 'Biel'
        f.q.add([f.at(a,.12,1.2),f.at(c,.12,1.2),f.at(c,.8,.98),f.at(a,.8,.98),f.at(a,.8,.88),f.at(c,.8,.88)],[(0,3,2,1),(3,4,5,2)],m)
        f.q.add([f.at(a,.12,1.18),f.at(c,.12,1.18),f.at(c,.79,.96),f.at(a,.79,.96)],[(0,1,2,3)],m)
    for i in range(5):
        okno(f,(i-2)*.86,1.42,.32,.52,'Zieleń')
    siodło(Układ(q,0,-l/2+.6,0,pi/2),1.32,1.7,h-.02,.88,'Dachówka','Cegła jasna',.1,.05)
    okno(f,0.,h+.18,.28,.4,'Zieleń',y=.06)
    f.tube((-.95,0.,1.92),(-.95,.75,1.92),.02,'Żelazo')
    precel(Układ(q,-.95,-l/2-.56,0,.35),0.,0.,1.55,.3)
    f = Ściana(q,3,w,l)
    for u in (-.6,.6):
        okno(f,u,1.42,.3,.5,'Zieleń')
    komin(q,1.3,.3,h+.6,h+1.5)
    komin(q,-1.5,.2,h+.6,h+1.4)
    for i in range(3):                    # crates of rolls and a handcart in front
        q.block(1.95-.34*i,-l/2-1.02,.14,.3,.24,.2,'Drewno')
        for j in range(3):
            q.tube((1.86-.34*i+.09*j,-l/2-1.1,.27),(1.86-.34*i+.09*j,-l/2-.95,.27),.045,'Chleb',n=6)


p = city_parts()
piekarnia(p,*PIEKARNIA)
p.draw('Piekarnia',0,0,0)


# --- Trees ---------------------------------------------------------------------------------------------------------------------------

group('24  •  Drzewa')
TONY = ('32512d','486f2f','5d8838','79a445','97b554','b8c865','27482f','386140','4e7a50','5a3034','76404a','90545a')
GŁĘBIA = ('476b2e','223919'), ('5c8638','2c4822'), ('749a46','3b5b2c'), ('633941','392123')
liście = [foliage('Liść '+t,t) for t in TONY]+[foliage('Korona '+t,t,(c,(7.,7.,7.),.09)) for t,c in GŁĘBIA]
for m in liście:
    bd._fade(m,MGŁA,.1)
surface('Brzoza','e9e5da',.8,texture=('6a655c',(3.,3.,9.),.02))
LIPA, DĄB, KLON, BUK, BRZOZA, MŁODE = (1,2,2,3,4), (0,1,1,2,3), (1,2,3,4,5), (9,9,10,10,11), (3,4,4,5), (2,3,3,4)
korony, pnie = Batch(liście), city_parts()
zajęte = []                               # (x, d, r) of the crowns that stand already
odcinki = np.array([(*a,*c,pół) for w,pół in [(ULICA,2.2),(TOR,.7),(DROŻYNA,.8)]+ŚCIEŻKI for a,c in zip(w.p,w.p[1:])]).T


def na_drodze(x, d, luz):
    """Is this place on a way, or closer to one than luz?"""
    a, b_, c, e, pół = odcinki
    w, h = c-a, e-b_
    t = np.clip(((x-a)*w+(d-b_)*h)/(w*w+h*h),0.,1.)
    return hypot(x,d) < 4.7+luz or bool((np.hypot(x-a-t*w,d-b_-t*h) < pół+luz).any())


def bryła(at, r, h, ton, n=6):
    """A dark lobe inside a crown, lighter on top."""
    x, d, z = at
    rz = []
    for q,w in ((-.5,.8),(.42,.84)):
        a = wiatr.uniform(0,1.)
        rz.append([xyz(x+r*w*e*cos(a+tau*j/n),d+r*w*e*sin(a+tau*j/n),z+h*q) for j,e in enumerate(wiatr.uniform(.84,1.16,n))])
    dół, góra = xyz(x,d,z-h*.95), xyz(x+.1*r*wiatr.uniform(-1,1),d,z+h)
    for j in range(n):
        k = (j+1)%n
        for rogi,step in (((dół,rz[0][k],rz[0][j]),0),((rz[0][j],rz[0][k],rz[1][k],rz[1][j]),1),((rz[1][j],rz[1][k],góra),2)):
            korony.face(rogi,len(TONY)+(3 if ton == 3 else min(2,step+(ton if step else 0))))


def listki(mid, r, h, n, tony, maat, od=-.5):
    """Leaves round a lobe, turned with its surface: the darkest low down, the palest on top."""
    s = 1-(1-od)*(np.arange(n)+.5)/n
    e, t = np.sqrt(1-s*s), wiatr.uniform(0,tau)+2.39996*np.arange(n)
    o = np.stack((e*np.cos(t),e*np.sin(t),s),1)
    p = np.asarray(mid)+o*np.stack((r*np.ones(n),r*np.ones(n),h*np.ones(n)),1)*wiatr.uniform(.86,1.06,(n,1))
    norm = lambda v: v/np.linalg.norm(v,axis=1,keepdims=True)
    a = np.stack((-np.sin(t),np.cos(t),0*t),1)
    a = norm(a+(np.cross(o,a)-a)*wiatr.random((n,1))+o*wiatr.uniform(-.4,.4,(n,1)))
    b = norm(np.cross(o,a)+o*wiatr.uniform(-.3,.3,(n,1)))
    l = maat*wiatr.uniform(.7,1.1,(n,1))
    ton = wiatr.choice(tony,n)
    ton = np.where((s < 0) & (wiatr.random(n) < .55),min(tony),np.where((s > .6) & (wiatr.random(n) < .4),max(tony),ton))
    połóż(korony,np.stack((p-a*l,p+b*l*.6,p+a*l,p-b*l*.6),1),ton)


def drzewo(x, d, h, r, n, tony, *, kern=1, wolne=.22, płatów=7, kora='Kora'):
    """A broadleaf tree of height h with a crown of radius r and about n leaves."""
    z = float(teren(x,d))
    span = TreeSpan(x,d,z,korony)
    pnie.vertical(x,d,z-.12,z+.5*h,.028*h+.008,kora,.016*h,5)
    mid, wys, a = h*(1+wolne)/2, h*(1-wolne)/2, wiatr.uniform(0,tau)
    k = max(2,płatów-2)
    płaty = [(wiatr.uniform(-.1,.1),wiatr.uniform(-.1,.1),.36,.62)]
    if płatów > 5:
        płaty.append((wiatr.uniform(-.2,.2),wiatr.uniform(-.2,.2),-.2,.66))
    płaty += [(.5*cos(a+j*tau/k),.5*sin(a+j*tau/k),wiatr.uniform(-.4,.14),wiatr.uniform(.48,.63)) for j in range(k)]
    suma = sum(q*q for *_,q in płaty)
    for u,v,w,q in płaty:
        at = x+u*r, d+v*r, z+mid+w*wys
        bryła(at,q*r*.9,q*wys*.92,3 if tony is BUK else kern,6 if płatów > 5 else 5)
        listki(at,q*r,q*wys,max(4,round(n*q*q/suma)),tony,r*min(.21,2.3/sqrt(n)))
    span.finish()


def krzew(x, d, r, tony=LIPA, kern=1, n=46):
    z = float(teren(x,d))
    span = TreeSpan(x,d,z,korony)
    bryła((x,d,z+.55*r),r*.9,r*.72,kern,6)
    listki((x,d,z+.55*r),r,r*.8,n,tony,.24*r,-.3)
    span.finish()


# What crowns must leave in view, as (from d, to d, left, right, row): the train, the street, the tower and what shows on both sides of it.
WIDOK = ((-80.,-46.,-9.8,9.8,.868), (-80.,-33.4,-11.4,11.4,.822), (-80.,-33.4,-23.,-11.4,.752), (-80.,-33.4,11.4,23.,.752),
         (-33.4,-10.6,-12.6,-4.2,.624), (-33.4,-10.6,-4.2,4.2,.66), (-33.4,-10.6,4.2,11.6,.642), (-33.4,-10.6,-23.,-12.6,.582), (-33.4,-10.6,11.6,23.,.575),
         (-10.6,4.6,-3.9,3.9,.64), (-10.6,4.6,-11.,-3.9,.56), (-10.6,4.6,3.9,12.,.558), (-10.6,4.6,-23.,-11.,.548), (-10.6,4.6,12.,23.,.53),
         (4.6,30.,-3.6,3.6,.555), (4.6,30.,-8.,-3.6,.545), (4.6,30.,3.6,14.6,.54), (4.6,30.,-23.,-8.,.515), (4.6,30.,14.6,23.,.52))


def strop(x, d, r):
    """The greatest height for a crown at this place."""
    z = float(teren(x,d))
    k = lens.scale(d,z)
    rows = [v for p,q,a,b,v in WIDOK if p <= d < q and (x+r)*k > a and (x-r)*k < b]
    return lens.at(x*k,max(rows),d)[1]-z if rows else 9.


def posadź(x, d, h, r, n, tony, *, luz=.3, **opcje):
    """Plant a tree if there is room: off the ways and the plots, clear of its neighbours and of the view."""
    if na_drodze(x,d,luz*r) or not plan.fits(x,d,1.5*r,1.5*r) or any(hypot(x-a,d-b) < .8*(r+q) for a,b,q in zajęte):
        return False
    top = strop(x,d,r)
    if top < .64*h:
        return False
    k = min(1.,top/h)
    zajęte.append((x,d,r))
    drzewo(x,d,h*k,r*sqrt(k),n,tony,**opcje)
    return True


for u,v,w,l in ((-5.6,-.2,16.4,4.4),):    # the halls of the mine, the shaft and its raking legs, the washing lines and the yard
    x, d, _ = Układ(None,MASZYNA[0],MASZYNA[1],0.,MASZYNA[2]).punkt(u,v)
    plan.reserve(x,d,w,l,MASZYNA[2],fixed=True)
x, d, _ = Układ(None,SZYB[0],SZYB[1],0.,SZYB[2]).punkt(-1.4,.2)
plan.reserve(x,d,6.6,3.4,SZYB[2],fixed=True)
for x0,d0,x1,d1 in SZNURY:
    plan.reserve((x0+x1)/2,(d0+d1)/2,hypot(x1-x0,d1-d0)+.5,1.3,atan2(d1-d0,x1-x0),fixed=True)
plan.reserve(-2.3,-23.,8.,12.6,fixed=True)
gaj = Random(1956)
ile = lambda d: float(np.interp(d,(-56.,-10.,20.),(600.,350.,210.)))
for o,x0,x1 in ((-2.95,-34.,-11.),(-2.95,14.,36.),(2.95,-36.,-10.4),(2.95,13.4,38.)):          # limes along the street, none in front of the tower
    for s in np.arange(ULICA.przy(x0),ULICA.przy(x1),3.1):
        x, d, _ = ULICA.at(float(s)+gaj.uniform(-.2,.2),o)
        posadź(x,d,2.5*gaj.uniform(.92,1.1),.95,int(.8*ile(d)),LIPA,luz=.1,wolne=.32)
for x,d,h,r,tony in ((-10.4,-49.9,3.1,1.35,LIPA),(-.1,-46.9,2.5,1.05,KLON),(3.9,-46.6,2.4,1.,LIPA),(12.6,-49.2,3.2,1.4,DĄB),(-15.9,-48.9,3.4,1.5,KLON),(19.4,-48.6,3.3,1.5,LIPA),(1.2,-52.4,2.,.8,BRZOZA),   # behind the first row
                     (-13.,-37.2,3.,1.25,DĄB),(14.2,-38.,3.1,1.3,LIPA),(-9.4,-34.6,2.2,.9,KLON),(13.2,-32.,2.6,1.1,BUK),(-10.6,-29.6,2.6,1.1,LIPA),(-5.6,-30.6,1.9,.75,KLON),(5.2,-30.2,1.9,.8,LIPA),(9.6,-29.8,2.5,1.05,KLON),   # along the line
                     (-12.6,-3.6,2.2,1.,BUK),(-14.9,-1.6,2.4,1.05,LIPA),(-17.8,-3.4,2.3,1.,DĄB),(-20.8,-1.,2.4,1.05,KLON),(-11.6,.6,1.8,.7,BRZOZA),(-12.6,1.9,1.9,.7,BRZOZA),                 # in front of the mine
                     (10.4,1.2,2.2,.95,LIPA),(12.6,-7.4,2.2,.95,KLON),(13.2,2.8,2.,.85,DĄB),(8.6,5.8,1.5,.65,BRZOZA),(11.6,9.,1.5,.65,LIPA),(-5.2,7.6,1.1,.5,BRZOZA)):
    b_ = tony is BRZOZA
    posadź(x,d,h,r,int(ile(d)*(1.1 if h > 2.8 else .85)),tony,wolne=.28 if b_ else .2,kora='Brzoza' if b_ else 'Kora',kern=2 if b_ else 1)
for _ in range(1500):                         # the outer yards, with clearings, and the ground beyond the right edge of the park
    d = gaj.uniform(-66.,12.)
    k = lens.scale(d)
    x = gaj.choice((-1,1))*gaj.uniform(8.,25.)/k
    if gaj.random() > float(np.interp(abs(x)*k,(8.,13.,25.),(.05,.45,.9))) or abs(x)*k < 11.8 and d > -33. or d > -10.6 and x < 0 or sin(.62*x+.3*d+1.)+sin(.5*d-.21*x) < -.35:
        continue
    r = gaj.uniform(.8,1.45)*(1. if d < -10. else .85)
    tony = gaj.choice((LIPA,LIPA,LIPA,DĄB,DĄB,KLON,KLON,BRZOZA,BUK))
    b_ = tony is BRZOZA
    posadź(x,d,r*gaj.uniform(2.05,2.45)*(1.15 if b_ else 1.),r*(.76 if b_ else 1.),int(ile(d)*r/1.3),tony,wolne=.28 if b_ else .18,kora='Brzoza' if b_ else 'Kora',kern=2 if b_ else 1)
for i in range(6):                        # Lombardy poplars at the end of the mine yard
    x, d = -26.6+1.5*i, 11.6-.25*i
    drzewo(x,d,min(2.9*gaj.uniform(.9,1.1),strop(x,d,.4)+1.2),.42,150,LIPA,płatów=5,wolne=.1)
korony.flush('Crown clusters • osiedle')['breeze'] = .36
for x,d,h in jabłonie:
    drzewo(x,d,h*gaj.uniform(.95,1.15),.62,150,gaj.choice((LIPA,MŁODE,KLON)),płatów=5,wolne=.28)
    pkt = np.array([(x+.56*cos(a)*e,d+.56*sin(a)*e-.1,h*(.62+.3*f)) for a,e,f in ((gaj.uniform(0,tau),gaj.uniform(.5,1.),gaj.uniform(-1,1)) for _ in range(26))])
    płatki(pkt,.045,wiatr.choice((CZERWIEŃ,CZERWIEŃ,ŻÓŁĆ),len(pkt)))
młode = []
for w,co in ((ŚCIEŻKI[1][0],((1.9,1),(4.4,1),(6.9,1),(9.3,1),(1.9,-1),(4.4,-1),(6.9,-1))),(ŚCIEŻKI[2][0],((3.2,1),(5.7,1),(8.2,1),(8.2,-1))),(ŚCIEŻKI[3][0],((4.6,-1),(7.2,-1),(9.8,-1),(12.4,-1),(15.,-1),(9.8,1),(12.4,1))),(ŚCIEŻKI[4][0],((2.6,1),(5.2,1),(7.8,1),(2.6,-1),(5.2,-1)))):
    for s,o in co:
        młode.append(w.at(s,o*1.2)[:2])
for x,d in młode:                         # young trees, each tied between two stakes
    if plan.fits(x,d,.5,.5) and not any(hypot(x-a,d-b) < .7*(.5+q) for a,b,q in zajęte):
        zajęte.append((x,d,.5))
        drzewo(x,d,min(1.75*gaj.uniform(.9,1.1),strop(x,d,.45)),.46,120,gaj.choice((MŁODE,LIPA,KLON)),płatów=4,wolne=.36)
        z = float(teren(x,d))
        for e in (-.15,.15):
            pnie.vertical(x+e,d-.03,z-.05,z+.66,.018,'Drewno',n=5)
        pnie.block(x,d-.03,z+.58,.32,.03,.035,'Krem')
for x,d,r in ((3.4,7.2,.3),(4.2,7.7,.36),(-6.6,8.4,.34),(-7.5,8.9,.4),(5.4,8.2,.34),(-8.6,9.4,.36),(7.2,8.9,.4),(-10.9,-8.6,.34),(-11.5,-9.2,.3),(12.2,-4.4,.36),(12.9,-5.,.3),(4.9,-7.6,.3),(10.6,-7.6,.32),(-5.2,-16.9,.34),(3.9,-17.4,.32),(4.6,-17.8,.28)):
    krzew(x,d,r,gaj.choice((LIPA,DĄB,KLON)))
korony.flush('Crown clusters • park')['breeze'] = .32
pnie.draw('Pnie',0,0,0)


# --- People and what they use ------------------------------------------------------------------------------------------------------------

group('25  •  Ludzie')
STROJE = ('c9503f','3f6a8f','e2ad55','eff0ea','5d7f5a','8a5a7a','d98a8a','2f4a5e','f0d98a','b7c4cf','d8743c')
CERA, WŁOSY, SPODNIE = ('ebad87','d9a27c','c1845a'), ('49342a','322a23','c9a279','8a5a36','b9b2a8'), ('293445','443b3a','4a595f','594236')
LUZ, MACHA, PCHA, WIESZA, NIESIE = ((-.15,-.03,.47),(.15,-.03,.47)), ((-.15,-.03,.47),(.25,-.05,1.04)), ((-.08,-.22,.6),(.08,-.22,.6)), ((-.1,-.13,.99),(.1,-.13,1.02)), ((-.09,-.17,.52),(.12,-.17,.56))
lud = lambda d: 1.68*skala(d)             # scale of the seated figures and small things, whose people are .31 m tall


def osoba(p, x, d, turn=0., k=1., strój=None, ręce=LUZ, krok=.05, głowa=None, spódnica=False, z=None):
    """Somebody who stands and looks along -v. ręce are the places of the hands in parts of the height, k is .6 to .75 for children."""
    q, m = Układ(p,x,d,float(teren(x,d))+.036 if z is None else z,turn,.31*lud(d)*k), los.choice(SPODNIE)
    strój = strój or los.choice(STROJE)
    for s in (-1,1):
        q.tube((s*.05,s*krok,0),(s*.042,0,.47),.038,m,.052,n=5)
    if spódnica:
        q.vertical(0,0,.2,.5,.145,strój,.085,8)
    q.vertical(0,0,.42,.8,.09,strój,.125,7)
    for s,r in zip((-1,1),ręce):
        q.tube((s*.12,0,.76),r,.04,strój,.028,n=4)
    q.vertical(0,0,.8,.95,.06,los.choice(CERA),.082,7)
    q.vertical(0,.014,.9,1.01,.092,głowa or los.choice(WŁOSY),.062,7)
    return q


def ławka(p, x, d, turn):
    """A bench that looks along -v."""
    q = Układ(p,x,d,float(teren(x,d))+.02,turn,lud(d))
    for u in (-.21,.21):
        q.block(u,0,.06,.045,.18,.18,'Żelazo')
        q.block(u,.095,.2,.04,.03,.18,'Żelazo')
    for v in (-.055,.035):
        q.block(0,v,.16,.62,.08,.026,'Drewno')
    q.block(0,.082,.245,.62,.022,.1,'Drewno')


def siedzący(p, x, d, z, turn, k, h=.165, strój=None, głowa=None):
    """Somebody who sits on a bench, or with h = 0 on the ground, and looks along -v."""
    q, m = Układ(p,x,d,z,turn,k), los.choice(SPODNIE)
    for s in (-1,1):
        if h:
            q.tube((s*.035,0,h+.03),(s*.035,-.13,h+.03),.025,m,n=4)
            q.tube((s*.035,-.13,h+.03),(s*.035,-.15,.01),.021,m,n=4)
        else:
            q.tube((s*.03,0,.03),(s*.06,-.2,.025),.026,m,n=4)
    q.vertical(0,0,h,h+.17,.046,strój or los.choice(STROJE),.06,6)
    q.vertical(0,0,h+.17,h+.236,.028,los.choice(CERA),.037,6)
    q.vertical(0,0,h+.215,h+.257,.041,głowa or los.choice(WŁOSY),.028,6)


def na_ławce(p, x, d, turn, kto):
    """A bench and those who sit on it: (place along it, clothes, hair or scarf)."""
    ławka(p,x,d,turn)
    q = Układ(None,x,d,0.,turn,lud(d))
    for u,strój,głowa in kto:
        X, D, _ = q.punkt(u,-.01)
        siedzący(p,X,D,float(teren(x,d))+.02,turn,lud(d),strój=strój,głowa=głowa)


def wózek(p, x, d, turn, m):
    """A pram, pushed along +u by somebody behind it."""
    q = Układ(p,x,d,float(teren(x,d))+.04,turn,lud(d))
    for u in (-.075,.075):
        for v in (-.055,.055):
            q.tube((u,v-.008,.045),(u,v+.008,.045),.045,'Guma',n=9)
        q.tube((-u,0,.05),(u,0,.13),.009,'Stal',n=4)
    rings(q,[[(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z)] for a,b,z in ((.07,.04,.12),(.115,.058,.17),(.115,.058,.21))],m)
    q.tube((.055,-.06,.21),(.055,.06,.21),.07,m,n=9)
    for v in (-.045,.045):
        q.tube((-.11,v,.19),(-.2,v,.27),.008,'Stal',n=4)
    q.tube((-.2,-.05,.27),(-.2,.05,.27),.01,'Guma',n=4)
    X, D, _ = q.punkt(-.27,0.)
    osoba(p,X,D,turn+pi/2,1.,spódnica=True,ręce=PCHA)


def pies(p, x, d, turn, m, k=1.):
    q = Układ(p,x,d,float(teren(x,d))+.04,turn,1.1*k*lud(d))
    for u in (-.065,.06):
        for v in (-.02,.02):
            q.vertical(u,v,0,.09,.011,m,.014,4)
    q.tube((-.085,0,.1),(.075,0,.108),.036,m,.042,n=6)
    q.tube((.07,0,.12),(.1,0,.165),.026,m,.03,n=5)
    q.tube((.085,0,.17),(.16,0,.155),.03,m,.017,n=5)
    q.tube((-.08,0,.115),(-.14,0,.17),.012,m,.007,n=4)


def rower(p, x, d, turn, m, jeździec=True):
    """A bicycle, with or without somebody on it."""
    q = Układ(p,x,d,float(teren(x,d))+.045,turn,1.1*lud(d))
    for u in (-.135,.135):
        q.tube((u,-.009,.092),(u,.009,.092),.092,'iron',n=12)
    for a,c in (((-.135,.092),(-.04,.225)),((-.04,.225),(.1,.235)),((-.02,.092),(.1,.235)),((.135,.092),(.09,.3))):
        q.tube((a[0],0,a[1]),(c[0],0,c[1]),.012,m,n=4)
    if jeździec:
        q.tube((-.05,0,.24),(.02,0,.41),.055,m,.065,n=6)
        q.tube((.01,0,.39),(.1,0,.31),.02,m,n=4)
        q.tube((-.05,0,.24),(.02,0,.11),.028,'293445',n=4)
        q.vertical(.03,0,.42,.49,.03,los.choice(CERA),.038,6)
        q.vertical(.03,0,.47,.51,.043,los.choice(WŁOSY),.026,6)


def piłka(p, x, d):
    k = lud(d)
    lathe(p,x,d,[(float(teren(x,d))+.03+.036*k*(1-cos(i*pi/6)),max(.002,.036*k*sin(i*pi/6))) for i in range(7)],'Biel',9)


def taczka(p, x, d, turn, co='Kapusta'):
    """A handcart with cabbages, drawn along +u."""
    q = Układ(p,x,d,float(teren(x,d))+.036,turn,.9*skala(d)/1.2)
    for v in (-.26,.26):
        q.tube((-.05,v-.015,.17),(-.05,v+.015,.17),.17,'Drewno stare',n=12)
        q.tube((-.05,v-.022,.17),(-.05,v+.022,.17),.05,'Stal',n=8)
        q.tube((.3,.6*v,.27),(.92,.35*v,.36),.016,'Drewno',n=4)
    rings(q,[[(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z)] for a,b,z in ((.36,.18,.22),(.42,.22,.42))],'Drewno')
    for i in range(4):
        for j in range(2):
            lathe(q,-.27+.18*i,-.1+.2*j,[(.36,.06),(.44,.1),(.52,.07),(.55,.02)],co,6,i+j)


p = city_parts()
# The lane, from the front row to the street.
for s,o,turn,kw in ((21.5,-.18,2.9,dict(k=1.05,głowa='Papa')),(21.6,.2,2.95,dict(spódnica=True)),(22.4,.02,3.1,dict(k=.66,strój='e2ad55')),       # a family on its way home
                    (32.3,.3,.4,dict(k=.7,strój='c9503f')),(33.2,-.26,2.4,dict(k=.72,strój='3f6a8f')),(33.9,.34,-2.2,dict(k=.64,strój='eff0ea')),       # children with a ball
                    (37.7,-.38,pi,dict(k=.7,ręce=MACHA,strój='e2ad55')),(37.75,-.06,pi,dict(k=.62,ręce=MACHA,strój='c9503f')),(37.65,.26,pi,dict(spódnica=True,strój='3f6a8f')),    # waving at the train
                    (43.4,.24,-.5,dict(strój='5d7f5a',głowa='Papa'))):
    x, d, a = DROŻYNA.at(s,o)
    osoba(p,x,d,a-pi/2+turn,**kw)
piłka(p,*DROŻYNA.at(33.1,.05)[:2])
x, d, a = DROŻYNA.at(27.4,-.1)
taczka(p,x,d,a+pi,'Kapusta')
X, D, _ = DROŻYNA.at(26.4,-.1)
osoba(p,X,D,a-pi/2,1.02,'594236',PCHA,.09,'Papa')
x, d, a = DROŻYNA.at(43.1,-.18)
pies(p,x,d,a+.4,'8a5a36')
x, d, a = DROŻYNA.at(36.5,.36)
rower(p,x,d,a,'3f5f86',False)
wózek(p,*DROŻYNA.at(45.4,-.3)[:2],DROŻYNA.at(45.4)[2],'3f5f86')
q = Układ(None,*DROŻYNA.at(47.8)[:2],0.,DROŻYNA.at(47.8)[2]-pi/2)        # hopscotch
for u,v,a,k in ((0.,.62,.1,.68),(.42,-.2,.9,.7),(-.34,-.3,-.6,.64)):
    osoba(p,*q.punkt(u,v)[:2],a,k,strój=los.choice(('c9503f','e2ad55','d98a8a')),spódnica=k > .67)
# The yard: the sandpit, the carpet, the washing, a game that has come to rest and the benches by the wall.
for x,d,z,a in ((-.72,-27.4,.1,.5),(.1,-27.7,.1,-.8)):
    siedzący(p,x,d,z,a,.68*lud(d),0.,los.choice(('c9503f','f0d98a')))
na_ławce(p,-2.35,-28.3,-.35,((-.14,'5d7f5a','c9a279'),(.12,'d98a8a','Karmin')))
osoba(p,.55,-21.5,.5,strój='8a5a7a',ręce=((-.15,-.03,.47),(.2,-.2,.84)),spódnica=True,głowa='Krem')
osoba(p,-.35,-20.6,-.6,.7,'3f6a8f')
for x,d,a in ((-4.4,-25.95,.15),(-2.6,-24.5,.1),(-12.7,-20.1,.1),(15.9,-19.7,.1),(-8.,-49.7,0.),(6.6,-49.2,0.)):
    osoba(p,x,d,a+pi,strój=los.choice(('d98a8a','b7c4cf','e2ad55')),ręce=WIESZA,spódnica=True)
    lathe(p,x+.42,d-.1,[(.04,.13),(.2,.17)],'Drewno',9)
    lathe(p,x+.42,d-.1,[(.17,.15),(.25,.1),(.27,.03)],'Biel',8)
for x,d,a,k in ((-1.3,-19.7,1.2,.72),(.75,-24.6,2.8,.7),(.1,-25.4,.4,.66),(-1.1,-25.2,-1.5,.72)):
    osoba(p,x,d,a,k)
piłka(p,-.1,-24.7)
for x,d,n,u,turn,kto in ((-7.9,-23.2,14,-2.3,SKOS,((-.19,'8a5a7a','Krem'),(.02,'2f4a5e','b9b2a8'),(.2,'5d7f5a','Karmin'))),(11.6,-21.9,14,-1.6,SKOS,((-.12,'594236','Papa'),(.14,'d98a8a','Krem'))),(-16.4,-24.3,14,1.5,SKOS,((-.1,'b7c4cf','b9b2a8'),)),
                         (-12.3,-42.6,12,-.9,SKOS,((-.14,'c9503f','Krem'),(.13,'3f6a8f','Papa')))):
    X, D, _ = Układ(None,x,d,0.,turn).punkt(u,-GŁĘB/2-.72)
    na_ławce(p,X,D,turn,kto)
# The keepers of the pigeons and the gardeners.
for x,d,a,kw in ((-3.7,-21.6,-.4,dict(strój='594236',głowa='Papa',ręce=NIESIE)),(6.6,-19.8,.5,dict(strój='2f4a5e',głowa='Papa')),(7.5,-47.4,.6,dict(strój='594236',głowa='Papa',ręce=NIESIE)),(-10.4,-37.1,-.5,dict(strój='c9503f',ręce=NIESIE)),
                 (-4.2,-36.5,1.2,dict(spódnica=True,głowa='Krem',ręce=NIESIE)),(-6.6,-39.9,-.7,dict(strój='594236',głowa='e6c56e')),(-.6,-39.,.4,dict(spódnica=True,strój='d98a8a',głowa='e6c56e')),(-4.3,-43.2,.1,dict(strój='3f6a8f',głowa='e6c56e',ręce=NIESIE)),
                 (7.7,-37.6,-.6,dict(strój='5d7f5a',głowa='e6c56e')),(4.6,-40.3,.3,dict(spódnica=True,strój='c9503f',głowa='Krem',ręce=NIESIE)),(10.7,-41.5,-.3,dict(strój='594236',głowa='Papa')),(7.7,-43.9,.2,dict(k=.68,strój='f0d98a')),
                 (6.,-27.8,-.8,dict(strój='b7c4cf',głowa='e6c56e')),(6.4,-25.1,.5,dict(k=.7,strój='c9503f'))):
    osoba(p,x,d,a,**kw)
for x,d in ((-6.35,-39.95),(7.95,-37.65),(5.8,-27.95)):      # spades
    z = float(teren(x,d))
    p.tube((x,d,z+.02),(x+.03,d-.02,z+.52),.014,'Drewno',n=4)
    p.block(x,d,z+.09,.12,.02,.16,'Stal')
for x,d in ((-4.05,-36.7),(4.75,-40.5),(-4.15,-43.4)):       # watering cans
    z = float(teren(x,d))+.03
    p.vertical(x,d,z,z+.15,.065,'Zieleń',.055,8)
    p.tube((x+.05,d,z+.05),(x+.17,d-.02,z+.17),.012,'Zieleń',n=4)
p.draw('Podwórko • ludzie',0,0,0)


# --- The park and the street, with those who use them ------------------------------------------------------------------------------------------

group('26  •  Park i ulica')


def przy(w, s, o):
    """A place beside a walk and the turn of somebody there who looks at it."""
    x, d, a = w.at(s,o)
    return x, d, a+(0. if o > 0 else pi)


p = city_parts()
KTO = ('8a5a7a','Krem'), ('2f4a5e','Papa'), ('c9503f','49342a'), ('5d7f5a','b9b2a8'), ('d98a8a','c9a279'), ('b7c4cf','322a23'), ('e2ad55','8a5a36')
for i,(w,s,o,n) in enumerate(((0,3.1,1.12,2),(0,5.6,-1.12,1),(1,3.2,-.86,2),(1,8.1,.86,1),(2,7.,.86,2),(2,4.4,-.86,0),(3,5.9,-.86,2),(3,11.2,-.86,0),(3,13.6,.86,1),(4,3.8,-.86,1))):
    na_ławce(p,*przy(ŚCIEŻKI[w][0],s,o),[((-.13,.15)[j] if n > 1 else -.08,*KTO[(3*i+j)%7]) for j in range(n)])
for a in (-1.95,-1.2,1.2,1.95,2.8):       # benches round the tower that look at the park
    na_ławce(p,4.15*sin(a),-4.15*cos(a),a,[(.08,*KTO[int(3*a)%7])] if a < 1. else [])
# The mine: tubs planted with flowers, pit props in stacks.
WÓZKI = (-6.1,-1.6,.25), (-4.9,-1.95,.05), (-1.9,-10.5,.1)
for x,d,a in WÓZKI:
    q, k = Układ(p,x,d,float(teren(x,d)),a,.8*skala(d)), 0
    for v in (-.17,.17):
        q.block(0,v,.05,1.7,.035,.05,'Stal')
    for u in (-.55,0.,.55):
        q.block(u,0,.03,.09,.5,.05,'Podkład')
    for u in (-.3,.3):
        for v in (-.17,.17):
            q.tube((u,v-.025,.17),(u,v+.025,.17),.1,'Stal',n=10)
    q.block(0,0,.24,1.,.3,.07,'Czerń')
    rings(q,[[(-a_,-b_,z),(a_,-b_,z),(a_,b_,z),(-a_,b_,z)] for a_,b_,z in ((.42,.17,.27),(.52,.28,.44),(.52,.28,.76))],'Stal wieży')
    q.block(0,0,.77,1.08,.6,.05,'Rdza')
    q.face([(-.5,-.26,.8),(.5,-.26,.8),(.5,.26,.8),(-.5,.26,.8)],'Grządka')
    pkt = np.array([q.punkt(los.uniform(-.46,.46),los.uniform(-.24,.24),los.uniform(.84,1.08)) for _ in range(54)])
    płatki(pkt,.062,wiatr.choice((CZERWIEŃ,RÓŻ,BIEL,1,1,ŻÓŁĆ),len(pkt)),.5)
for x,d,a in ((-19.8,1.9,-.2),(-17.6,1.3,-.2)):
    q = Układ(p,x,d,float(teren(x,d)),a)
    for r in range(4):
        for i in range(8-r):
            v, z = (i-(7-r)/2)*.165, .1+.142*r
            q.tube((-.75+.04*((i+r)%3),v,z),(.75+.05*((2*i+r)%3),v,z),.082,'Drewno' if (i+2*r)%3 else 'Drewno stare',n=7)
# Two flags beside the walk: the national one and the yellow and blue of Upper Silesia.
for x,d,barwy in ((-.75,-9.5,('f6f2e6','d2283a')),(2.3,-9.1,('f2c230','2f62a8'))):
    z = float(teren(x,d))
    p.vertical(x,d,z,z+2.2,.03,'Biel',.018,7)
    lathe(p,x,d,[(z+2.19,.02),(z+2.23,.04),(z+2.27,.004)],'Złoto',7)
    p.vertical(x,d,z,z+.12,.12,'Kamień',.1,8)
    tricolour('Flaga',x+.02,d,z+2.14,.92,barwy)
# The tram stop, with a shelter, a board and a bench.
x, d, a = ULICA.at(ULICA.przy(3.7),2.42)
q = Układ(p,x,d,float(teren(x,d)),a)
q.block(0,-.1,.0,1.7,.72,.09,'Chodnik')
for u in (-.74,.74):
    for v in (-.28,.2):
        q.vertical(u,v,.04,1.02,.022,'Zieleń',n=6)
    q.face([(u,-.24,.2),(u,.18,.2),(u,.18,.92),(u,-.24,.92)][::1 if u > 0 else -1],'smoke')
q.face([(-.72,.2,.2),(.72,.2,.2),(.72,.2,.92),(-.72,.2,.92)],'smoke')
q.block(0,-.04,1.05,1.74,.76,.05,'Zieleń')
q.block(0,-.04,1.09,1.6,.6,.04,'Biel')
q.block(0,.06,.26,1.1,.2,.035,'Drewno')
for u in (-.42,.42):
    q.block(u,.06,.14,.04,.16,.22,'Żelazo')
q.vertical(-1.16,-.24,0.,1.2,.02,'Stal',n=6)
q.block(-1.16,-.24,1.16,.3,.03,.24,'Karmin')
q.block(-1.16,-.258,1.16,.2,.01,.14,'Biel')
for u,v,h,kw in ((-.3,.05,.27,('c9503f','49342a')),(.12,.05,.27,('8a5a7a','Krem'))):
    X, D, Z = q.punkt(u,v)
    siedzący(p,X,D,Z+.1,a,lud(d),.165,*kw)
for u,v,t,kw in ((-.86,-.42,.3,dict(strój='3f6a8f')),(.62,-.5,-.4,dict(strój='e2ad55',spódnica=True)),(1.2,-.36,.8,dict(k=.72,strój='d8743c'))):
    X, D, _ = q.punkt(u,v)
    osoba(p,X,D,a+t,**kw)
# The queue at the bakery and the man with the handcart.
q = Układ(None,*PIEKARNIA[:2],0.,*PIEKARNIA[2:])
for u,v,t,kw in ((.12,-1.62,pi,dict(spódnica=True,strój='3f6a8f')),(.34,-2.02,2.8,dict(strój='eff0ea')),(.42,-2.12,2.6,dict(k=.68,strój='c9503f')),(-.42,-2.1,.4,dict(strój='5d7f5a',ręce=NIESIE)),(-1.35,-1.75,2.9,dict(spódnica=True,strój='d98a8a'))):
    osoba(p,*q.punkt(u,v)[:2],t+radians(6.3),**kw)
rower(p,*q.punkt(-1.95,-1.62)[:2],.3,'c8372c',False)
# Under the tower and up on the headframe.
for x,d,t,kw in ((-1.55,-4.05,2.4,dict(strój='c9503f')),(-1.15,-4.2,2.9,dict(strój='b7c4cf',spódnica=True)),(1.75,-3.9,3.6,dict(strój='3f6a8f')),(2.1,-3.65,3.9,dict(k=.68,strój='f0d98a')),(.05,-1.55,.3,dict(strój='5d7f5a')),(-3.75,-.7,.9,dict(strój='e2ad55')),
                 (3.65,-1.3,-.9,dict(strój='8a5a7a',spódnica=True)),(3.9,.3,-1.4,dict(strój='eff0ea')),(1.05,-1.,-.5,dict(strój='d8743c',ręce=((-.15,-.03,.47),(.1,-.2,.96))))):
    osoba(p,x,d,t,z=PAGÓREK+.036,**kw)
q = Układ(None,SZYB[0],SZYB[1],float(teren(*SZYB[:2])),*SZYB[2:])
for u,v,t,kw in ((-.75,-.9,0.,dict(strój='c9503f')),(-.28,-.93,.2,dict(strój='eff0ea',ręce=MACHA)),(.95,-.86,.5,dict(k=.7,strój='e2ad55')),(1.14,-.3,1.2,dict(strój='3f6a8f'))):
    X, D, Z = q.punkt(u,v,4.67)
    osoba(p,X,D,SZYB[2]+t,z=Z,**kw)
for u,v,t,kw in ((-.4,-1.4,2.6,dict(głowa='Żółć',strój='594236')),(.15,-1.55,3.3,dict(głowa='Żółć',strój='5d7f5a')),(.55,-1.3,3.9,dict(k=.72,głowa='Żółć',strój='3f6a8f')),(.9,-1.7,2.2,dict(głowa='Biel',strój='2f4a5e',ręce=((-.15,-.03,.47),(.26,-.12,.7))))):    # visitors with helmets and their guide
    osoba(p,*q.punkt(u,v)[:2],SZYB[2]+t,**kw)
# On the walks.
for w,s,o,n in ((0,1.6,.2,2),(0,4.6,-.25,1),(1,2.4,0.,2),(1,6.,.1,1),(1,9.8,-.1,3),(2,1.6,0.,2),(2,5.9,.1,2),(2,10.4,0.,1),(3,2.6,0.,2),(3,8.4,.1,1),(3,12.2,-.1,2),(4,2.2,0.,2),(4,6.8,0.,1),(5,2.,0.,1)):
    x, d, a = ŚCIEŻKI[w][0].at(s,o)
    for j in range(n):
        osoba(p,x+(j-(n-1)/2)*.3,d+.07*(j%2),a+(pi/2 if (w+s) % 2 < 1 else -pi/2)+los.uniform(-.3,.3),.7 if j == 2 else 1.,spódnica=j%2 == 1)
wózek(p,*ŚCIEŻKI[1][0].at(4.2,.05)[:2],ŚCIEŻKI[1][0].at(4.2)[2],'c8372c')
rower(p,*ŚCIEŻKI[3][0].at(7.1,-.12)[:2],ŚCIEŻKI[3][0].at(7.1)[2],'e2ad55')
rower(p,*ULICA.at(ULICA.przy(-8.9),-1.25)[:2],ULICA.at(ULICA.przy(-8.9))[2],'d8743c')
for x,d,a,m,k in ((-1.9,-7.1,.5,'eff0ea',1.),(5.7,-3.7,2.5,'5a4a3b',1.1),(-9.4,-7.9,3.,'c9a279',.9)):
    pies(p,x,d,a,m,k)
osoba(p,-2.3,-7.4,.8,strój='3f6a8f')
osoba(p,6.3,-3.9,-1.4,.7,'c9503f')
for x,d,t,m in ((-3.4,-7.6,.3,'c9503f'),(5.2,-5.9,-.2,'3f6a8f')):      # a chequered cloth on the grass and those who sit round it
    z, k = float(teren(x,d)), lud(d)
    q = Układ(p,x,d,z+.03,t,k)
    for i in range(5):
        for j in range(4):
            a, c = (i-2.5)*.17, (j-2.)*.17
            q.face([(a,c,0.),(a+.17,c,0.),(a+.17,c+.17,0.),(a,c+.17,0.)],m if (i+j)%2 else 'Biel')
    q.block(.08,.05,.06,.17,.12,.11,'Drewno')
    for i in range(3):
        a = tau*(i+.35)/3
        X, D, _ = q.punkt(.5*cos(a),.42*sin(a))
        siedzący(p,X,D,z+.02,t+a-pi/2,k,0.)
p.draw('Park • ludzie i ławki',0,0,0)
lakier = ('c9ced1','39424a','8f2f2b','e9e6dd','3f5f7d','6d7a72','d8b24a','5a7a5c')
for i,(x,o) in enumerate(((-14.4,-1.16),(-20.6,1.16),(-27.4,-1.16),(4.9,1.16),(11.9,1.16),(12.9,-1.16),(26.4,-1.16),(31.6,1.16),(-9.6,1.16))):
    X, D, a = ULICA.at(ULICA.przy(x),o)
    saloon('Auto',X,D,float(teren(X,D))+.034,1.42,a+(pi if o > 0 else 0.),lakier[(3*i+1)%8])
chodnik = [(*ULICA.at(ULICA.przy(x),o)[:2],0.,n) for x,o,n in ((-31.,1.8,2),(-24.,-1.8,1),(-18.2,1.8,2),(-12.6,1.8,3),(-10.4,-1.8,2),(-6.9,1.8,2),(-3.1,1.8,1),(-.4,1.85,2),(3.3,-1.8,2),(5.3,-1.8,1),(11.4,-1.8,3),(12.6,1.8,2),(17.4,1.8,1),(18.6,-1.8,2),(24.,1.8,2),(29.,-1.8,1))]
chodnik += [(*ULICA.at(ULICA.przy(x),o)[:2],0.,n) for x,o,n in ((1.2,.9,2),(2.,1.3,1),(1.5,-1.2,2))]      # crossing the street
strollers('Na chodniku',61,chodnik,STROJE,.5,ground=lambda x,d,z: float(teren(x,d))+.045)
# Meadow strips with poppies and cornflowers, daisies in the lawns.
łąka = Random(77)
pkt = []
while len(pkt) < 900:
    x, d = łąka.uniform(-27.,-4.5), łąka.uniform(-12.,1.)
    if sin(.9*x+1.4*d)+sin(1.7*d-.55*x+2.) > .55 and not na_drodze(x,d,.3) and plan.fits(x,d,.1,.1):
        pkt.append((x,d))
grzędy(np.array(pkt),.24,(CZERWIEŃ,CZERWIEŃ,CZERWIEŃ,BŁĘKIT,BIEL,ŻÓŁĆ),1.,2,2,.05)
pkt = []
while len(pkt) < 1500:
    d = łąka.uniform(-60.,6.)
    x = łąka.uniform(-1,1)*lens.reach(d)*.86
    if not na_drodze(x,d,.05) and plan.fits(x,d,.1,.1):
        pkt.append((x,d))
pkt = np.array(pkt)
płatki(np.stack((pkt[:,0],pkt[:,1],teren(pkt[:,0],pkt[:,1])+.06),1),np.interp(pkt[:,1],(-55.,5.),(.036,.03)),wiatr.choice((BIEL,BIEL,ŻÓŁĆ),len(pkt)),.3)
kwiaty.flush('Terrace flowers • Łąka')['breeze'] = .14


# --- Light -----------------------------------------------------------------------------------------------------------------------------------

group('27  •  Światło')
światła = []


def latarnia(p, x, d, h=1.45, watt=70.):
    """A lamp post with a lantern on top."""
    z, k = float(teren(x,d)), skala(d)
    p.vertical(x,d,z-.06,z+.2*k,.052*k,'Żelazo',.034*k,n=6)
    p.vertical(x,d,z+.2*k,z+h*k,.023*k,'Żelazo',n=5)
    lathe(p,x,d,[(z+h*k,.04*k),(z+(h+.15)*k,.074*k)],'Lampa',4,pi/4)
    lathe(p,x,d,[(z+(h+.15)*k,.092*k),(z+(h+.22)*k,.016*k)],'Żelazo',4,pi/4)
    if watt:
        światła.append(((x,d,z+(h-.1)*k),watt*k*k))


p = city_parts()
for s,o in ((19.6,-1.),(25.6,1.),(31.2,-1.),(36.4,1.),(43.2,-1.),(50.2,1.02),(55.6,-1.)):          # the lane
    latarnia(p,*DROŻYNA.at(s,o)[:2])
for x,o in ((-33.,-2.35),(-26.4,2.35),(-20.,-2.35),(-13.2,2.35),(-9.4,-2.35),(-4.4,2.35),(3.,-2.35),(10.1,2.35),(13.6,-2.35),(19.4,2.35),(25.4,-2.35),(32.,2.35)):      # the street
    latarnia(p,*ULICA.at(ULICA.przy(x),o)[:2],1.6,76.)
for w,s,o in ((0,2.2,-1.),(0,5.9,1.),(1,3.4,.78),(1,8.6,-.78),(2,3.2,.78),(2,9.4,-.78),(3,4.2,.78),(3,9.,-.78),(3,14.4,.78),(4,3.4,.78),(4,7.4,-.78),(5,2.6,.78)):    # the park
    latarnia(p,*ŚCIEŻKI[w][0].at(s,o)[:2],1.35,58.)
for x,d in ((-6.4,-28.2),(-3.9,-21.4),(-11.8,-24.8),(-20.6,-27.),(8.7,-26.6),(15.2,-25.4),(23.6,-24.),(-9.9,-47.8),(9.8,-47.9),(-16.6,-41.4),(21.2,-41.8),(-12.4,3.2),(-19.6,3.6),(19.2,-4.6),(5.5,-34.2),(-6.9,-34.3),(-17.2,-57.3),(-10.2,-56.8),(-3.6,-56.3),(7.6,-55.4),(14.2,-54.9),(21.4,-54.3)):      # the yards, the line and the front row
    latarnia(p,x,d,1.45,62.)
słupki = [(1.5,-17.),(1.95,-22.9),(1.95,-28.9),(-3.4,-29.1)]          # strings of small lamps along two sides of the yard
for x,d in słupki:
    p.vertical(x,d,-.05,2.,.03,'Drewno stare',.024,6)
for (x0,d0),(x1,d1) in zip(słupki,słupki[1:]):
    n = round(hypot(x1-x0,d1-d0)/.42)
    P = lambda t: (x0+(x1-x0)*t,d0+(d1-d0)*t,1.97-.42*4*t*(1-t))
    for i in range(n):
        p.tube(P(i/n),P((i+1)/n),.008,'Żelazo',n=3)
        if i:
            x, d, z = P(i/n)
            lathe(p,x,d,[(z-.1,.012),(z-.065,.036),(z-.02,.026)],'Lampa',5)
p.draw('Latarnie',0,0,0)
for (x,d,z),watt in światła:
    lamp('Latarnia',xyz(x,d,z),watt,.1,'ffc47c').visible_glossy = False


def reflektor(skąd, dokąd, watt, size=.3, tint='ffcf96'):
    lamp('Reflektor',xyz(*skąd),watt,size,tint,xyz(*dokąd)).visible_glossy = False


for a in (-1.18,-.39,.43,1.22,2.8,-2.8):  # the tower: from outside at the foot of the arches
    reflektor((4.2*sin(a),-4.2*cos(a),.36),(2.2*sin(a),-2.2*cos(a),7.),84.,.35,'ffc887')
for a in (.35,2.44,4.54):                 # and from inside, so that the vault glows between the piers
    reflektor((1.25*sin(a),-1.25*cos(a),.5),(1.75*sin(a),-1.75*cos(a),6.2),42.,.3,'ffb866')
q = Układ(None,SZYB[0],SZYB[1],float(teren(*SZYB[:2])),*SZYB[2:])
reflektor(q.punkt(-1.2,-2.1,.2),q.punkt(-.1,0.,5.),70.,.3,'e6f0d8')
reflektor(q.punkt(1.7,-1.9,.2),q.punkt(0.,0.,6.5),70.,.3,'e6f0d8')
reflektor(q.punkt(-.05,-1.2,5.1),q.punkt(-.05,0.,7.7),14.,.2,'ffdca0')
q = Układ(None,MASZYNA[0],MASZYNA[1],float(teren(*MASZYNA[:2])),MASZYNA[2])
for u in (-1.6,1.2):
    reflektor(q.punkt(u,-3.1,.2),q.punkt(u,-1.4,2.),34.,.3)
q = Układ(None,*PIEKARNIA[:2],0.,*PIEKARNIA[2:])
for u in (-1.5,1.4):                      # the light from the shop falls on the pavement
    reflektor(q.punkt(u,-1.45,.95),q.punkt(u,-2.6,0.),20.,.4,'ffc27a')
x, d, a = TOR.at(SP+1.5)                  # the headlamp of the engine
reflektor((x,d,1.2),(x+4.,d-1.2,.1),40.,.12,'ffe2b0')
