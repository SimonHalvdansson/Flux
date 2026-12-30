"""Gliwice. The wooden radio tower in its park, looking south-west (215 degrees) over the workers' quarter to the old town and the Beskids.

The camera stands north-east of the tower, so south-east lies on the left and the evening sun on the right. Bearings from there: railway
station 212 degrees, Piast castle 215, town hall 217, All Saints' church 220, palm house 224. Castle and town hall would stand exactly behind
the mast and have moved a little to its left and right. The church points east, to the left and towards us: it shows its north side and has
its tower at the right end. The red-brick college, the power station, the mines with their heap and Skrzyczne (161 degrees) have moved in from
beyond the left edge. The harbour (288 degrees) stays out.

The tower is 111 m high, an open lattice of larch. Here it has little more than half that height against the houses and people, and fewer and
thicker beams. The former technical building stands on one line with the mast, two houses of the station flank it farther back. Free
inventions: the fountain, the fan of walks, the flower beds that run round the mast like radio waves, the street with the tram behind the station.
"""
from bisect import bisect_right
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 12.5, 190., 4.9
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from civic import lathe, rings, saloon, strollers
from hillside import TreeSpan, color, foliage, key, moments

los, lens = Random(1935), bd.Lens()
MGŁA = (16.,0.,100.,.44)                  # no haze up to the houses of the station, then more with the distance
BLISKO, DALEKO, SKRAJ = 17., 100., 43.    # the ground falls away from BLISKO on, the workers' quarter ends at SKRAJ

for name,tone,shade in (
        ('Kamień','bdb3a0','8d8372'), ('Kamień jasny','ded5c2','b8ac96'), ('Beton','c4beb2','98928a'), ('Tynk biały','f2ecdd','d5ccb8'), ('Tynk krem','ecdcb6','cdb88c'),
        ('Tynk żółty','e8c981','c9a35c'), ('Tynk róż','dba58c','b98069'), ('Tynk zieleń','b9c3a0','96a27e'), ('Tynk błękit','b4c4cb','8fa2ac'), ('Papa','66626a','4b484f'),
        ('Drewno','9d774f','6f5035'), ('Drewno stare','806b57','5a4a3b'), ('Kora','6b594a','45382c'), ('Ziemia','6a5240','49382b'), ('Łupek','596271','3d4553')):
    surface(name,tone,.82,texture=(shade,(2.3,2.5,2.9),.012))
for name,tone,shade in (('Cegła','b4573c','83392a'), ('Cegła ciemna','96493a','662f26'), ('Cegła jasna','cb7a55','9d553a'), ('Cegła gotycka','ab5440','7b3529')):
    city_bond(surface(name,tone,.82,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade in (('Dachówka','b8583a','7f3726'), ('Dachówka ciemna','8a4a3a','5f2d25'), ('Dachówka stara','a2684f','744534')):
    city_pantiles(name,tone,shade,rib=.13,course=.09)
for name,tone,shade in (('Trawnik','84a24b','5f7d35'), ('Żwirek','dcc9a2','c0aa80'), ('Bruk','cbbca2','a49378'), ('Asfalt','85838a','6b696f'), ('Chodnik','cfc5b2','ada28f'), ('Grządka','7d9148','5c6d34'),
                        ('Warzywa','5f8140','44622d'), ('Zagon','8a6f51','67503a'), ('Łubin','a9ad58','868b3f')):
    surface(name,tone,.88,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,rough,metal in (
        ('Żelazo','2e3337',.5,.35), ('Stal','8b9297',.4,.45), ('Guma','25262a',.8,0.), ('Biel','f6f2e6',.55,0.), ('Miedź','a8643a',.4,.5), ('Złoto','f0bf58',.3,.7),
        ('Szyba','3b4a58',.2,.4), ('Mrok','35302f',.9,0.), ('Czerwień','c8372c',.45,0.), ('Krem','f0e2bd',.5,0.), ('Woda fontanny','4f93a6',.12,.25), ('Piana','eef6f8',.5,0.)):
    surface(name,tone,rough,metal)
surface('Patyna','6fae9a',.5,.2,('4c8574',(3.1,3.3,1.4),.012))
surface('Bukszpan','4f7a37',.85,texture=('35572a',(9.,9.,9.),.03))


def żar(name, tone, off=None, **moc):
    """A surface that shines by itself, with a strength for each time of day. off is its colour without the light."""
    mat = surface(name,tone,.6 if off is None else .3,0,None,1.)
    bs = mat.node_tree.nodes['Principled BSDF']
    if off:
        bs.inputs['Base Color'].default_value = color(off)
    for f,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',moc[m],f)


żar('Okno ciepłe','ffb45e','4a4340',day=.02,evening=.17,dusk=1.1,night=1.15,dawn=.55)
żar('Lampa','ffe0a0','f4efe2',day=0.,evening=1.6,dusk=3.6,night=5.,dawn=1.4)
żar('Szkło palmiarni','a9cf9a','86aca6',day=.04,evening=.1,dusk=.26,night=.27,dawn=.12)
szyby = ('Szyba','Szyba','Okno ciepłe','Szyba','cool','Okno ciepłe','smoke','Szyba')


def gładko(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


# --- Small tools for walls, roofs and timber -----------------------------------------------------------------------------------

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

    def tafla(self, obrys, y, m):
        self.q.face([self.at(u,y,z) for u,z in obrys],m)

    def płyta(self, obrys, y, t, m):
        """An outline with an edge, without a back."""
        n = len(obrys)
        self.q.add([self.at(u,h,z) for h in (y+t,y) for u,z in obrys],[tuple(range(n))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)


def łuk(u, z, w, h, n=5):
    """The outline of a round-headed opening whose sill is at z."""
    r = w/2
    return [(u-r,z),(u+r,z)]+[(u+r*cos(i*pi/n),z+h-r+r*sin(i*pi/n)) for i in range(n+1)]


def ostrołuk(u, z, w, h):
    """The same with a pointed head."""
    r = w/2
    return [(u-r,z),(u+r,z),(u+r,z+h-1.5*r),(u+.66*r,z+h-.62*r),(u,z+h),(u-.66*r,z+h-.62*r),(u-r,z+h-1.5*r)]


def okno(f, u, z, w, h, rama='Tynk biały', szyba=None, *, krój=None, y=0., podział=True, rant=.03, t=.026):
    """A window: a surround, the pane and its glazing bars. z is the sill."""
    szyba = szyba or los.choice(szyby)
    if krój is None:
        f.block(u,y,z+h/2,w+2*rant,t,h+2*rant,rama)
        f.tafla([(u-w/2,z),(u+w/2,z),(u+w/2,z+h),(u-w/2,z+h)],y+t+.007,szyba)
    else:
        f.płyta(krój(u,z-rant,w+2*rant,h+2*rant),y,t,rama)
        f.tafla(krój(u,z,w,h),y+t+.007,szyba)
    if podział:
        f.block(u+.014*w,y+t,z+h/2,.09*w,.016,h,rama)
        if podział > 1:
            f.block(u,y+t,z+.63*h,w,.013,.07*w,rama)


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


def namiot(q, w, l, z, rise, dach, o=.1, u=0., v=0., gąsior=None, okap=None):
    """A hipped roof, on request with a gutter board and ridge tiles."""
    a, b = w/2+o, l/2+o
    r, e = max(.03,a-.8*b), max(.03,b-.8*a) if l > w else .03
    rings(q,[[(u-A,v-B,h),(u+A,v-B,h),(u+A,v+B,h),(u-A,v+B,h)] for A,B,h in ((a,b,z),(a,b,z+.04),(r,e,z+rise))],dach)
    if okap:
        q.block(u,v,z-.028,2*a-.03,2*b-.03,.05,okap)
    if gąsior:
        for i in (-1,1):
            for j in (-1,1):
                q.tube((u+i*a,v+j*b,z+.045),(u+i*r,v+j*e,z+rise+.005),.024,gąsior,n=5)
        q.tube((u-r-.02,v,z+rise+.01),(u+r+.02,v,z+rise+.01),.028,gąsior,n=5)
    return r


def belka(q, a, b, w, h, m, normal):
    """A beam from a to b, h thick along normal and w across it. Its ends stay open, they lie inside other timber."""
    a, b, n = Vector(a), Vector(b), Vector(normal)
    t = (b-a).normalized()
    e = t.cross(n).normalized()
    n = e.cross(t)
    ring = [e*(i*w/2)+n*(j*h/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    q.add([tuple(p+r) for p in (a,b) for r in ring],[(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)],m)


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

    def x(self, d):
        """Where the way crosses a depth."""
        for (a,b),(c,e) in zip(self.p,self.p[1:]):
            if min(b,e) <= d <= max(b,e) and b != e:
                return a+(c-a)*(d-b)/(e-b)
        return self.p[0][0] if d < self.p[0][1] else self.p[-1][0]


# --- The ground: a park with a fan of walks, an avenue, the streets behind it ------------------------------------------------------

group('10  •  Park')
town = bd.City('Gliwice',1276,near=BLISKO,far=DALEKO,top=.446,level=-.03,turn=.36,shrink=.42,cell=(9.4,7.6),storey=.5,pitch=.38,haze=(.05,.46))
huta = bd.City('Dzielnica',1857,near=BLISKO,far=DALEKO,top=.446,level=-.03,turn=.36,shrink=.42,cell=(9.4,7.6),storey=.5,pitch=.38,haze=(.05,.46))
ALEJA = Droga([(-28.,-9.),(-21.6,-.6),(-16.8,7.2),(-13.1,15.),(-10.3,24.),(-8.2,33.5),(-6.9,43.)])
ZAUŁEK = Droga([(-11.6,19.4),(-6.,19.),(2.,19.3),(10.,18.9),(20.,19.2),(32.,19.6)])
_dd = np.arange(BLISKO,DALEKO+1.,.5)
_dz = np.array([town.base(float(d)) for d in _dd])
WZGÓRKI = (21.,-24.,6.,11.,.75), (-19.,-33.,5.,9.,.6), (13.,-52.,6.,6.,.35), (-13.,-56.,6.,6.,.35)


def teren(x, d):
    """Height of the lawns. They are level round the tower, the fountain and the houses."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    z = (.09*np.sin(.21*x+.6)*np.cos(.17*d)+.06*np.sin(.33*x-.25*d))*gładko((np.hypot(x,d+14.)-20.)/12.)
    for a,b,p,q,h in WZGÓRKI:
        z = z+h*np.exp(-((x-a)/p)**2-((d-b)/q)**2)
    z = z*(1-gładko((d+4.)/8.))
    return z+np.interp(d,_dd,_dz,left=-.03)


def skala(d):
    """People and street furniture: large next to the viewer, smaller at the tower and beyond."""
    return float(np.interp(d,(-58.,-40.,-20.,-4.,14.,17.),(1.26,1.14,.93,.78,.7,.68)))*town.size(d)


def moje(x, d):
    """The part behind the station that is drawn here and not by the kit."""
    return x > ALEJA.x(d)+1.7*town.size(d) and d < SKRAJ+1.3*sin(.23*x)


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


# The fan: walks run out from the tower like rays, three round walks cross them.
kier = lambda a: (sin(a),-cos(a))         # a turns from the viewer to the right
R1, R2, R3, RF, OŚ = 8.6, 19.5, 39., 28.8, radians(-5.)
FONTANNA = RF*sin(OŚ), -RF*cos(OŚ)
PROMIENIE = [(radians(a),r0,r1,w) for a,r0,r1,w in (
    (-5,2.5,RF-3.7,.8), (-5,RF+3.7,74.,.8), (-22,R1,54.,.5), (12,R1,74.,.5), (-40,R1,35.,.5), (30,R1,44.,.5), (-59,2.5,27.,.5), (49,2.5,30.,.5), (-83,R1,21.2,.5), (74,R1,25.,.5), (192,2.5,11.2,.62))]
ŁUKI = [(R1,0.,tau,.48,.044), (R2,radians(-83),radians(74),.56,.048), (R3,radians(-41),radians(31),.5,.052)]


def murawa():
    """Turf, mown in rings round the tower."""
    g = bd._Graph(material('Trawnik'))
    at = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position'])
    r = g.math('SQRT',g.math('ADD',g.math('MULTIPLY',at.outputs[0],at.outputs[0]),g.math('MULTIPLY',at.outputs[1],at.outputs[1])))
    pas = g.node('MapRange',g.math('SINE',g.math('MULTIPLY',r,tau/2.8)),-.25,.25,.9,1.1).outputs[0]
    base = g.bs.inputs['Base Color']
    g.set(base,g.blend(1.,base.links[0].from_socket,g.node('CombineColor',pas,pas,g.math('MULTIPLY',pas,.94)).outputs[0],'MULTIPLY'))


murawa()
for m in ('Trawnik','Żwirek','Asfalt','Chodnik','Grządka','Warzywa','Zagon','Łubin','Bruk'):
    bd._fade(material(m),MGŁA,.1)


def łąka():
    """The lawns of the park and the ground below the gardens and the first streets behind it."""
    krok = .9
    gx, gd = np.arange(-42.,42.1,krok), np.arange(-72.,SKRAJ+12.,krok)
    X, D = np.meshgrid(gx,gd,indexing='ij')
    obce = np.array([[d > BLISKO and not moje(x,d) for d in gd] for x in gx])
    Z = teren(X,D)-.05*obce               # it runs on a little under the kit's streets, or gaps would open between the blocks
    reach = np.array([lens.reach(float(d)) for d in gd])
    vs, fs, index = [], [], {}
    def róg(i, j):
        if (i,j) not in index:
            index[i,j] = len(vs)
            vs.append(xyz(X[i,j],D[i,j],Z[i,j]))
        return index[i,j]
    for i in range(len(gx)-1):
        for j in range(len(gd)-1):
            if abs(X[i,j]) < reach[j]+4.:
                fs.append((róg(i,j),róg(i+1,j),róg(i+1,j+1),róg(i,j+1)))
    mesh('Continuous park',vs,fs,'Trawnik',True)


łąka()
b = city_parts()
for a,r0,r1,w in PROMIENIE:
    u, v = kier(a)
    n = max(2,round((r1-r0)/1.2))
    wstęga(b,[(u*(r0+(r1-r0)*i/n),v*(r0+(r1-r0)*i/n)) for i in range(n+1)],w,'Żwirek',.03)
for r,a0,a1,w,lift in ŁUKI:
    n = round(r*(a1-a0)/.8)
    wstęga(b,[(r*sin(a0+(a1-a0)*i/n),-r*cos(a0+(a1-a0)*i/n)) for i in range(n+1)],w,'Żwirek',lift)
n = 44
wstęga(b,[(FONTANNA[0]+3.35*cos(tau*i/n),FONTANNA[1]+3.35*sin(tau*i/n)) for i in range(n+1)],.75,'Żwirek',.056)
b.draw('Gravel',0,0,0)
b = city_parts()                          # the paved round below the tower
for r0,r1,k in ((0.,.9,16),(.9,1.8,32),(1.8,2.75,32)):
    for i in range(32 if r0 else 16):
        n = 32 if r0 else 16
        a, c = tau*i/n, tau*(i+1)/n
        q = [(r*sin(t),-r*cos(t),.034) for r,t in ((r1,a),(r1,c),(r0,c),(r0,a))]
        b.face(q if r0 else q[:3],'Bruk')
b.draw('Road bed',0,0,0)
ulica = city_parts()
kroki = np.arange(0.,ALEJA.dł+.01,1.)
for o,w,m,lift in ((0.,1.35,'Asfalt',.03),(1.72,.36,'Chodnik',.06),(-1.72,.36,'Chodnik',.06)):
    pkt, half = [], []
    for s in kroki:
        k = town.size(ALEJA.at(float(s))[1])
        pkt.append(ALEJA.at(float(s),o*k)[:2])
        half.append(w*k)
    wstęga(ulica,pkt,half,m,lift)
ulica.draw('Road bed',0,0,0)


def na_drodze(x, d, luz=0.):
    """True on a walk or on the avenue, luz metres to its side included."""
    r, a = hypot(x,d), atan2(x,-d)
    for k,r0,r1,w in PROMIENIE:
        if r0-luz < r < r1+luz and cos(a-k) > 0 and abs(r*sin(a-k)) < w+luz:
            return True
    for R,a0,a1,w,_ in ŁUKI:
        if abs(r-R) < w+luz and (a1-a0 > 6. or a0-.05 < a < a1+.05):
            return True
    return r < 2.8+luz or hypot(x-FONTANNA[0],d-FONTANNA[1]) < 4.1+luz or float(ALEJA.od(x,d)) < 2.1*town.size(d)+luz


# --- The tower ---------------------------------------------------------------------------------------------------------------------

group('11  •  Radiostacja')
WIEŻA, POMOSTY = 10.9, (4.,5.5,7.9,10.9)
surface('Modrzew','bd9160',.72,texture=('8c6338',(3.4,3.4,1.1),.012))


def złote_światło(name, wys, dół, góra, tone='ffbd3a'):
    """Lamps at the foot: the timber glows, most of all low down."""
    g = bd._Graph(material(name))
    z = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
    ile = g.node('MapRange',z,0.,wys,dół,góra).outputs[0]
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,g.blend(.45,g.bs.inputs['Base Color'].links[0].from_socket,color('dfb060')),color(tone),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',ile,g.daily(dict(day=0.,evening=.05,dusk=.8,night=1.,dawn=.16))))


złote_światło('Modrzew',WIEŻA,1.25,.86)


def pół(z):
    """Half the width between the corner posts: straight above, with a flare towards the feet."""
    return .165+.034*(WIEŻA-z)+.72*exp(-z/1.9)


def wieża():
    p = city_parts()
    drewno = 'Modrzew'
    poziomy = [.16]                       # levels of the ties, the bays shrink with the width of the tower
    for a,b,n in ((.16,1.68,1),(1.68,2.91,1),(2.91,4.,1),(4.,5.5,1),(5.5,7.9,2),(7.9,10.9,3)):
        waga = [(pół(b)/pół(a))**(i/n) for i in range(n)]
        poziomy += [a+(b-a)*sum(waga[:i+1])/sum(waga) for i in range(n)]
    gr = lambda z: .082-.0034*z           # half the thickness of a corner post
    fine = sorted(set(poziomy+[.16+.42*i for i in range(9)]))
    for i in (-1,1):
        for j in (-1,1):
            rings(p,[[(i*pół(z)+e*gr(z),j*pół(z)+f*gr(z),z) for e,f in ((-1,-1),(1,-1),(1,1),(-1,1))] for z in fine],drewno,False)
            x, y = i*pół(.05), j*pół(.05)
            rings(p,[[(x+e*q,y+f*q,z) for e,f in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,q in ((-.05,.25),(.14,.25),(.2,.17))],'Beton')
    osie = ((1,0),(0,-1)),((0,1),(1,0)),((-1,0),(0,1)),((0,-1),(-1,0))   # along each side, and out of it
    for (ax,ay),(nx,ny) in osie:
        def rama(s, z, out=0.):
            """A point on this side of the tower: s from -1 to 1 between its posts."""
            q = pół(z)
            return ax*s*q+nx*(q+out), ay*s*q+ny*(q+out), z
        N = (nx,ny,0)
        for i,(z0,z1) in enumerate(zip(poziomy,poziomy[1:])):
            t = .072-.0026*z0
            e = .4*t+.004
            belka(p,rama(-1,z1),rama(1,z1),t*1.1,t,drewno,N)
            if i == 0:
                belka(p,rama(-1,z0+.12),rama(1,z0+.12),t,t*.9,drewno,N)
            belka(p,rama(-1,z0,e),rama(1,z1,e),t,t*.8,drewno,N)
            belka(p,rama(1,z0,-e),rama(-1,z1,-e),t,t*.8,drewno,N)
            if i < 3:                     # short struts steady the long diagonals of the foot
                g = pół(z0)/(pół(z0)+pół(z1))
                zm = z0+(z1-z0)*g
                belka(p,rama(-1,zm),rama(-.06,zm),t*.8,t*.7,drewno,N)
                belka(p,rama(.06,zm),rama(1,zm),t*.8,t*.7,drewno,N)
    for i,z in enumerate(POMOSTY):        # the platforms with their parapets
        a = pół(z)+(.19,.17,.15,.16)[i]
        p.block(0,0,z+.03,2*a,2*a,.06,drewno)
        for s in (-1,1):
            p.block(0,s*(a-.018),z+.13,2*a,.036,.14,drewno)
            p.block(s*(a-.018),0,z+.13,.036,2*a-.072,.14,drewno)
        for s in (-1,1):
            for e in (-1,1):
                q = pół(z-.26)
                belka(p,(s*q,e*q,z-.26),(s*(a-.04),e*(a-.04),z),.045,.045,drewno,(s,-e,0))
    p.tube((0,0,.5),(0,0,WIEŻA+.03),.024,'Miedź',n=6)     # the aerial hangs free inside the timber
    lathe(p,0,0,[(.0,.2),(.3,.2),(.34,.1),(.5,.07),(.54,.03)],'Beton',10)
    for z in (.62,WIEŻA-.25):
        lathe(p,0,0,[(z-.06,.03),(z-.03,.055),(z+.03,.055),(z+.06,.03)],'Biel',8)
    p.vertical(0,0,WIEŻA+.06,WIEŻA+.5,.024,'Żelazo',.012,5)
    p.draw('Radiostacja • wieża',0,0,0)


wieża()


# --- The buildings of the station ----------------------------------------------------------------------------------------------------

group('12  •  Budynki stacji')
STACJA = radians(-12.)                    # the line from the mast to the technical building turns left of the view


def w_linii(a, o):
    """A place a metres behind the mast on the axis of the station and o metres to its right."""
    return a*sin(STACJA)+o*cos(STACJA), a*cos(STACJA)-o*sin(STACJA)


def lukarna(q, u, l, z, rise, k=1.):
    """A small hipped dormer in the front slope of a roof whose eaves lie at z."""
    v = -l/2-.1+.42*(l/2+.1)
    h = z+.36*rise
    q.block(u,v+.24*k,h+.1*k,.42*k,.5*k,.34*k,'Cegła ciemna')
    okno(Ściana(q,0,.42*k,0.,(u,v)),0.,h+.03*k,.24*k,.19*k,szyba=los.choice(szyby),rant=.022)
    g = Układ(q,u,v+.22*k,h+.27*k)
    rings(g,[[(-A,B0,z),(A,B0,z),(A,.46*k,z),(-A,.46*k,z)] for A,B0,z in ((.29*k,-.32*k,0.),(.29*k,-.32*k,.02),(.03,-.06*k,.2*k))],'Dachówka')


def dom_stacji(p, x, d, w, l, h, rise, osie, *, techniczny=False):
    q = Układ(p,x,d,float(teren(x,d)),-STACJA)
    q.block(0,0,.05,w+.09,l+.09,.3,'Cegła ciemna')
    q.block(0,0,h/2,w,l,h,'Cegła')
    q.block(0,0,h-.1,w+.05,l+.05,.05,'Cegła jasna')
    q.block(0,0,h-.03,w+.1,l+.1,.07,'Cegła ciemna')
    namiot(q,w,l,h+.02,rise,'Dachówka',.13,gąsior='Dachówka ciemna',okap='Tynk biały')
    for bok in range(4):
        f = Ściana(q,bok,w,l)
        n = osie if bok%2 == 0 else max(2,round(osie*l/w))
        for i in range(n):
            u = ((i+.5)/n-.5)*f.len*.95
            drzwi = bok == 0 and i == (n//2 if techniczny else 1)
            if techniczny:
                if drzwi:
                    f.block(u,0,.42,.56,.05,.86,'Kamień jasny')
                    f.tafla(łuk(u,.12,.34,.62),.058,'Drewno')
                    f.block(u,0,.1,.7,.3,.09,'Kamień')
                    f.block(u,0,.03,.8,.46,.08,'Kamień')
                else:
                    f.block(u,0,.9,.42,.03,.06,'Cegła jasna')
                    f.block(u,0,.2,.42,.05,.04,'Kamień')
                    okno(f,u,.24,.32,.6,podział=2)
            else:
                f.block(u,0,.53 if not drzwi else .6,.3,.034,.05,'Cegła jasna')
                if drzwi:
                    f.tafla([(u-.12,.13),(u+.12,.13),(u+.12,.56),(u-.12,.56)],.02,'Drewno')
                    f.block(u,0,.64,.46,.26,.045,'Dachówka ciemna')
                    f.block(u,0,.08,.42,.24,.1,'Kamień')
                else:
                    okno(f,u,.19,.2,.27,podział=2)
                okno(f,u,.7,.2,.27,podział=2)
    r = max(.1,w/2-.8*(l/2))
    for i in range(3 if techniczny else 2):
        lukarna(q,(i-1)*1.25 if techniczny else (i-.5)*1.05,l,h+.02,rise)
    for u in ((-r-.1,r+.1) if techniczny else (.1,)):
        q.block(u,.1,h+rise*.86,.24,.3,.75,'Cegła')
        q.block(u,.1,h+rise*.86+.39,.3,.36,.05,'Kamień')
        for e in (-.05,.05):
            q.vertical(u,.1+e,h+rise*.86+.41,h+rise*.86+.52,.034,'Cegła jasna',n=6)
    for s in (-1,1):                      # downpipes
        Ściana(q,0,w,l).block(s*(w/2-.05),0,h/2,.035,.035,h-.1,'Stal')
    return q


NADAWCZA, PRAWY, LEWY = w_linii(12.8,0.), w_linii(15.,6.2), w_linii(15.,-5.6)
p = city_parts()
dom_stacji(p,*NADAWCZA,4.5,1.95,1.06,1.08,7,techniczny=True)
dom_stacji(p,*PRAWY,2.75,1.85,1.12,1.02,4)
dom_stacji(p,*LEWY,2.75,1.85,1.12,1.02,4)
p.draw('Radiostacja • domy',0,0,0)
for (x,d),w,l in ((NADAWCZA,4.5,1.95),(PRAWY,2.75,1.85),(LEWY,2.75,1.85)):
    town.reserve(x,d,w+1.,l+1.,-STACJA)
b = city_parts()                          # short walks to the three doors
for a,(x,d),u in ((radians(161),PRAWY,-.35),(radians(216),LEWY,-.35)):
    q = Układ(b,x,d,0.,-STACJA)
    ex, ed, _ = q.punkt(u,-1.15)
    sx, sd = (R1+.3)*sin(a), -(R1+.3)*cos(a)
    wstęga(b,[(sx+(ex-sx)*t,sd+(ed-sd)*t) for t in (0.,.25,.5,.75,1.)],.3,'Żwirek',.036)
b.draw('Gravel',0,0,0)


# --- Rows of brick houses with their gardens ------------------------------------------------------------------------------------------

group('13  •  Familoki')
RZĄD = radians(63.)                       # the rows run back to the right and turn their long sides to the evening sun
ex, ed = cos(RZĄD), sin(RZĄD)


def familok(p, x, d, n, mur, dach, k, turn=RZĄD):
    """A row for workers' families, two storeys of brick and n bays long."""
    a, l = .4, 1.3
    w, h = n*a, 1.04
    q = Układ(p,x,d,float(teren(x,d)),turn,k)
    q.block(0,0,-.1,w+.05,l+.05,.44,'Kamień')
    q.block(0,0,h/2,w,l,h,mur)
    siodło(q,w,l,h,.66,dach,mur,.08,.045)
    jasna = 'Cegła jasna' if mur != 'Cegła jasna' else 'Cegła ciemna'
    f = Ściana(q,0,w,l)
    f.block(0,0.,.6,w,.022,.045,jasna)
    f.block(0,0.,1.,w,.04,.06,jasna)
    for i in range(n):
        u = ((i+.5)/n-.5)*w
        if i%4 == 1:
            f.block(u,0.,.28,.23,.022,.48,'Tynk biały')
            f.tafla([(u-.085,.06),(u+.085,.06),(u+.085,.48),(u-.085,.48)],.03,('Drewno','Czerwień','Warzywa')[(i//4)%3])
            f.block(u,0.,.04,.28,.16,.08,'Kamień')
        else:
            okno(f,u,.2,.17,.27,podział=False,rant=.024)
        okno(f,u,.68,.17,.25,podział=False,rant=.024)
    f = Ściana(q,3,w,l)
    f.block(0,0.,.6,l,.022,.045,jasna)
    f.block(0,0.,1.04,l,.025,.045,jasna)
    for u in (-.36,.36):
        okno(f,u,.2,.17,.27,podział=False,rant=.024)
        okno(f,u,.68,.17,.25,podział=False,rant=.024)
    okno(f,0.,1.18,.17,.25,podział=False,rant=.024)
    for i in range(max(2,round(n/4))):
        u = ((i+.5)/max(2,round(n/4))-.5)*w*.9
        q.block(u,0,h+.7,.22,.18,.36,mur)
        q.block(u,0,h+.89,.27,.23,.04,'Kamień')
    return q


grupy = {}
def grupa(d):
    """The batch for things at this depth, which decides on their share of haze."""
    k = min(4,max(0,int((d-17.)/5.4)))
    return grupy.setdefault(k,city_parts())


def kres(x, d):
    """How far the rows reach: in the middle a belt of lawns and gardens stays open before the old town."""
    u = x*lens.scale(d,town.base(d))
    return float(np.interp(u,(-5.,-4.2,-3.6,3.4,4.2,6.4,7.,10.4,11.2,14.),(24.,26.,30.,30.,33.,33.,28.,28.,38.,SKRAJ-1.)))


pola, dróżki, jabłonie = city_parts(), city_parts(), []
SKOK, RZUT = 6.6, 3.75
for i in range(-9,13):                    # laid out on the kit's even plan, so that streets and houses shrink together
    lane = []
    for j in range(-14,30):
        u0, v0 = 2.4+j*1.1*ex+(i+.36)*RZUT*ed, 6.+j*1.1*ed-(i+.36)*RZUT*ex
        x, d = town.place(u0,v0)
        if 19.8 < d < kres(x,d)+.6 and x > ALEJA.x(d)+2.2*town.size(d) and abs(x) < lens.reach(d)+2.:
            lane.append((x,d,.46*town.size(d)))
    if len(lane) > 2:
        wstęga(dróżki,[q[:2] for q in lane],[q[2] for q in lane],'Chodnik',.034)
    for j in range(-4,7):
        shift = 1.1*(i%2)
        u0, v0 = 2.4+(j*SKOK+shift)*ex+i*RZUT*ed, 6.+(j*SKOK+shift)*ed-i*RZUT*ex
        x, d = town.place(u0,v0)
        k = town.size(d)
        c, s = 2.6*k*ex, 2.6*k*ed
        if not (20.4 < d-abs(s) and d+abs(s) < kres(x+c,d+s) and x-c > ALEJA.x(d-s)+2.9*k and x-c > ALEJA.x(d+s)+2.6*k and abs(x) < lens.reach(d)+3.):
            continue
        familok(grupa(d),x,d,13,('Cegła','Cegła jasna','Cegła ciemna')[(i+2*j)%3],('Dachówka ciemna','Dachówka stara','Dachówka','Łupek')[(i*3+j)%4],k)
        # Behind every row its gardens: beds, a shed, a fruit tree.
        for e in range(4):
            for f in range(2):
                a, b_ = (e-1.5)*1.3, .95+.66*f
                q = Układ(pola,x,d,0.,RZĄD,k)
                róg = [q.punkt(a+g*.58,b_+h_*.29)[:2] for g,h_ in ((-1,-1),(1,-1),(1,1),(-1,1))]
                pola.face([(X,D,float(teren(X,D))+.03) for X,D in róg],los.choice(('Grządka','Warzywa','Zagon','Łubin','Warzywa')))
            X, D, _ = Układ(pola,x,d,0.,RZĄD,k).punkt((e-1.5)*1.3+.5,1.35)
            if e%2 == (i+j)%2:
                jabłonie.append((X,D,k))
            else:
                g = Układ(grupa(D),X,D,float(teren(X,D)),RZĄD,k)
                g.block(0,0,.1,.42,.34,.4,('Drewno','Drewno stare','Tynk zieleń')[(e+i)%3])
                siodło(g,.42,.34,.28,.14,'Papa',None,.05,.025)
wstęga(dróżki,[ZAUŁEK.at(t)[:2] for t in np.arange(0.,ZAUŁEK.dł,1.)],.74,'Asfalt',.04)
for u0,u1 in ((-4.2,-1.),(.8,4.),(6.6,10.4)):       # allotments between the rows and the old town, low enough to look over
    for d in np.arange(31.2,43.,1.75):
        k = lens.scale(float(d),town.base(float(d)))
        x0, x1 = u0/k, u1/k
        n = max(1,round((x1-x0)/1.7))
        for i in range(n):
            a, c = x0+(x1-x0)*(i+.06)/n, x0+(x1-x0)*(i+.94)/n
            if kres((a+c)/2,d) > d-.9 or los.random() < .24 or a < ALEJA.x(float(d))+1.9:
                continue
            for e in range(2):
                b0, b1 = d+.72*e, d+.72*e+.62
                pola.face([(X,D,float(teren(X,D))+.03) for X,D in ((a,b0),(c,b0),(c,b1),(a,b1))],los.choice(('Grządka','Warzywa','Zagon','Łubin','Warzywa')))
            if los.random() < .4:
                X = a+(c-a)*los.uniform(.2,.8)
                g = Układ(grupa(d),X,d+1.42,float(teren(X,d+1.42)),los.uniform(-.2,.2),town.size(d))
                g.block(0,0,.08,.4,.3,.36,los.choice(('Drewno','Drewno stare','Tynk zieleń','Tynk żółty')))
                siodło(g,.4,.3,.26,.13,'Papa',None,.05,.025)
            jabłonie.append((a+(c-a)*los.random(),d+1.45,town.size(d)))
pola.draw('Crop rotation',0,0,0)
dróżki.draw('Road bed',0,0,0)
for k,parts in grupy.items():
    bd.veil(parts,(.04,.08,.12,.16,.2)[k],0.,.06).draw(f'Familoki • {k}',0,0,0)


# --- The old town and its landmarks -----------------------------------------------------------------------------------------------------

group('14  •  Miasto')


def kościół():
    """All Saints': a brick hall with a steep roof. u runs from the choir in the east to the tower in the west."""
    p = city_parts()
    mur = 'Cegła gotycka'
    L, W, H = 2.9, 1.7, 1.42
    p.block(0,0,H/2-.2,L,W,H+.4,mur)
    siodło(p,L,W,H,1.42,'Dachówka',mur,.06,.05)
    q = Układ(p,-L/2,0.)
    wachlarz = [(0.,-.62),(-.8,-.62),(-1.22,-.28),(-1.22,.28),(-.8,.62),(0.,.62)][::-1]
    rings(q,[[(u,v,z) for u,v in wachlarz] for z in (-.4,1.32)],mur)
    rings(q,[[(u*s-(1-s)*.2,v*s*1.08,z) for u,v in wachlarz] for z,s in ((1.3,1.06),(1.34,1.06),(2.3,.04))],'Dachówka')
    f = Ściana(p,0,L,W)
    for i in range(5):
        u = (i-2)*.6
        if i < 4:
            f.tafla(ostrołuk(u+.3,.32,.24,.86),.012,'Okno ciepłe' if i%2 else 'Szyba')
        f.block(u,0,.52,.13,.2,1.1,mur)
        f.block(u,0,1.09,.15,.13,.07,'Kamień')
    q.face([(-.4+a,-.632,z) for a,z in ostrołuk(0,.3,.2,.86)],'Okno ciepłe')
    q.face([(-1.05,-.446,.3),(-.92,-.554,.3),(-.92,-.554,1.02),(-1.05,-.446,1.02)],'Szyba')
    T, t = Układ(p,L/2+.5,0.), 1.06
    T.block(0,0,1.75,t,t,4.3,mur)
    for z in (1.15,2.05,2.95,3.84):
        T.block(0,0,z,t+.07,t+.07,.06,'Kamień')
    for bok in (0,3,1):
        f = Ściana(T,bok,t,t)
        for s in (-1,1):
            f.block(s*(t/2-.07),0,1.,.14,.1,2.2,mur)
            f.tafla(ostrołuk(s*.2,3.1,.2,.6),.012,'Mrok')
            f.tafla(ostrołuk(s*.2,2.2,.16,.6),.012,'Cegła ciemna')
        f.block(0,0,1.62,.3,.03,.3,'Tynk krem')
    T.block(0,0,3.98,t+.12,t+.12,.12,mur)
    for i in (-1,1):
        for j in (-1,1):
            lathe(T,i*(t/2-.02),j*(t/2-.02),[(4.,.1),(4.34,.1),(4.38,.13),(4.66,.012)],mur,6)
    lathe(T,0,0,[(4.02,.44),(4.42,.43),(4.46,.5),(4.7,.34),(5.9,.02)],'Patyna',8,pi/8)
    T.vertical(0,0,5.86,6.16,.018,'Złoto',n=4)
    T.tube((-.09,0,6.04),(.09,0,6.04),.016,'Złoto',n=4)
    return p


def ratusz():
    """The little town hall: a pale body, a slim tower with a clock and a curved helm."""
    p = city_parts()
    p.block(0,0,.62,2.,1.5,1.64,'Tynk krem')
    p.block(0,0,1.42,2.12,1.62,.08,'Tynk biały')
    namiot(p,2.,1.5,1.46,.62,'Dachówka',.08)
    for bok in (0,1,3):
        f = Ściana(p,bok,2.,1.5)
        n = 5 if bok == 0 else 3
        f.block(0,0,.6,f.len,.03,.05,'Tynk biały')
        for i in range(n):
            u = ((i+.5)/n-.5)*f.len*.96
            f.tafla(łuk(u,.06,.22,.42),.012,'Mrok' if i != n//2 else 'Drewno')
            okno(f,u,.78,.16,.36,podział=False,rant=.03,szyba='Okno ciepłe' if i%2 == 0 else 'Szyba')
    T = Układ(p,0.,-.1)
    T.block(0,0,1.9,.56,.56,2.1,'Tynk krem')
    for z in (2.,2.92):
        T.block(0,0,z,.64,.64,.06,'Tynk biały')
    for bok in (0,1,3):
        f = Ściana(T,bok,.56,.56)
        f.tafla([(.15*cos(a),2.66+.15*sin(a)) for a in np.linspace(0,tau,12,False)],.014,'Biel')
        f.block(.03,.014,2.69,.02,.008,.09,'Mrok')
        f.tafla(łuk(0,2.1,.17,.32),.012,'Mrok')
    lathe(T,0,0,[(2.94,.4),(3.,.41),(3.12,.34),(3.24,.2),(3.3,.16),(3.52,.16),(3.56,.21),(3.66,.17),(3.78,.05),(4.12,.012)],'Patyna',8,pi/8)
    T.vertical(0,0,4.08,4.3,.014,'Złoto',n=4)
    return p


def zamek():
    """The Piast castle: a short brick keep under a steep roof, a lower wing and a piece of the town wall."""
    p = city_parts()
    mur = 'Cegła gotycka'
    p.block(-.7,0,.7,1.25,1.15,1.8,mur)
    p.block(-.7,0,.02,1.31,1.21,.5,'Kamień')
    namiot(p,1.25,1.15,1.6,1.05,'Dachówka',.07,u=-.7)
    q = Układ(p,.92,.1)
    q.block(0,0,.42,2.,.95,1.2,mur)
    siodło(q,2.,.95,1.02,.72,'Dachówka stara',mur,.06,.04)
    for f,us,z in ((Ściana(p,0,1.25,1.15,(-.7,0.)),(-.35,0.,.35),.98),(Ściana(p,0,1.25,1.15,(-.7,0.)),(-.2,.24),.42),(Ściana(q,0,2.,.95),(-.7,-.25,.25,.7),.5)):
        for u in us:
            f.tafla(łuk(u,z,.13,.26),.012,'Mrok' if u < 0 else 'Okno ciepłe')
    for s,L in ((1,1.7),(-1,1.2)):
        x = s*(L/2)+(1.9 if s > 0 else -1.34)
        p.block(x,-.1,.22,L,.22,1.,mur)
        for i in range(int(L/.26)):
            p.block(x-L/2+.13+.26*i,-.1,.79,.14,.2,.16,mur)
    return p


def dworzec():
    """The railway station: a long pale front with tall windows, a higher hall, and the roofs over the platforms behind it."""
    p = city_parts()
    p.block(0,0,.42,6.2,1.1,1.1,'Tynk krem')
    p.block(0,0,.99,6.34,1.24,.07,'Tynk biały')
    namiot(p,6.2,1.1,1.02,.3,'Papa',.06)
    p.block(0,-.12,.66,2.1,1.4,1.6,'Tynk krem')
    p.block(0,-.12,1.46,2.24,1.54,.08,'Tynk biały')
    namiot(p,2.1,1.4,1.5,.4,'Papa',.07,v=-.12)
    f = Ściana(p,0,2.1,1.4,(0.,-.12))
    for i in range(3):
        okno(f,(i-1)*.6,.3,.36,.94,'Tynk biały','Okno ciepłe',krój=łuk,podział=False,rant=.04)
    f.block(0,0,.2,2.3,.34,.05,'Stal')
    f = Ściana(p,0,6.2,1.1)
    for s in (-1,1):
        for i in range(5):
            okno(f,s*(1.36+.37*i),.18,.2,.58,'Tynk biały','Okno ciepłe' if (i+s)%3 == 0 else 'Szyba',podział=False)
    for v in (1.5,2.3):
        p.block(.3,v,.72,7.4,.5,.06,'Papa')
        for i in range(8):
            p.vertical(-3.2+i,v,-.1,.7,.03,'Stal',n=4)
    return p


def palmiarnia():
    """Glasshouses of different height, white ribs, palms behind the panes."""
    p = city_parts()
    for u,v,w,l,h in ((-1.55,.1,1.,1.2,.95),(-.45,0.,1.15,1.35,1.7),(.75,-.05,1.2,1.3,1.25),(1.8,.1,.85,1.1,.75)):
        q = Układ(p,u,v)
        q.block(0,0,h/2-.15,w,l,h+.3,'Szkło palmiarni')
        siodło(q,w,l,h,.28,'Szkło palmiarni','Szkło palmiarni',.02,.03)
        for e in (-1,1):
            for g in (-1,1):
                q.block(e*w/2,g*l/2,h/2,.05,.05,h,'Biel')
        for bok in (0,1,3):
            f = Ściana(q,bok,w,l)
            n = 4 if bok == 0 else 3
            for i in range(1,n):
                f.block((i/n-.5)*f.len+.01,0,h/2,.026,.02,h,'Biel')
            for z in (.04,.52*h,h-.02):
                f.block(0,0,z,f.len,.024,.034,'Biel')
            for i in range(n):            # crowns close to the glass
                a = ((i+.5)/n-.5)*f.len
                g = h*(.36+.18*((i*7+bok)%3))
                f.tafla([(a-.1,.1),(a+.1,.1),(a+.13,.5*g),(a+.05,g),(a-.06,.94*g),(a-.13,.45*g)],.006,('Warzywa','Bukszpan')[i%2])
    return p


def uczelnia():
    """The college of red brick: three storeys, a gabled middle, corner bays and a ridge turret."""
    p = city_parts()
    mur = 'Cegła'
    p.block(0,0,.72,5.2,1.35,1.9,mur)
    siodło(p,5.2,1.35,1.67,.78,'Łupek',mur,.06,.05)
    for u,w,h,r in ((0.,1.25,1.95,.95),(-2.2,.9,1.78,.7),(2.2,.9,1.78,.7)):
        q = Układ(p,u,-.1,0.,pi/2)
        q.block(0,0,h/2-.1,1.55,w,h+.2,mur)
        siodło(q,1.55,w,h,r,'Łupek',mur,.04,.05)
        f = Ściana(p,0,w,1.55,(u,-.1))
        f.block(0,0,h-.04,w,.03,.05,'Tynk biały')
        n = 3 if w > 1 else 2
        for i in range(n):
            a = ((i+.5)/n-.5)*w*.9
            for z in (.2,.72,1.26):
                okno(f,a,z,.16,.32,'Tynk biały',krój=łuk if z > 1 else None,podział=False,rant=.03)
        f.tafla(łuk(0,h+.12,.2,.38),.012,'Okno ciepłe')
    f = Ściana(p,0,5.2,1.35)
    for s in (-1,1):
        for i in range(3):
            for z in (.2,.72,1.24):
                okno(f,s*(.84+.32*i),z,.16,.3,'Tynk biały',podział=False,rant=.03)
    lathe(p,0,.2,[(2.4,.17),(2.86,.17),(2.9,.22),(3.5,.01)],'Patyna',8)
    return p


def postaw(name, parts, u, top, turn, k, *, flood=.3, haze=.12, przed=9., szer=1.):
    """Stand a landmark where it shows at u and top in the frame and keep the view to it open."""
    x, d = town.spot(u,top)
    town.put(parts,x,d,turn,name=name,scale=k,flood=flood,haze=haze)
    w = (max(v[0] for v in parts.vs)-min(v[0] for v in parts.vs))*szer
    for miasto in (town,huta):
        miasto.reserve(x*(d-przed/2-lens.d)/(d-lens.d),d-przed/2,w,przed)
        miasto.reserve(x,d,w+.6,2.4)
    return x, d


ZIEMIA = radians(35.)                     # west lies to the right and away
postaw('Politechnika',uczelnia(),-10.7,.486,.14,1.,haze=.08,przed=5.)
postaw('Dworzec',dworzec(),-5.3,.4695,.1,.9,haze=.12,przed=4.)
postaw('Zamek Piastowski',zamek(),-1.95,.4665,.12,.95,haze=.14,przed=6.,flood=.4)
RATUSZ = postaw('Ratusz',ratusz(),2.2,.4675,.2,1.05,haze=.13,przed=6.,flood=.4)
postaw('Wszystkich Świętych',kościół(),5.1,.469,ZIEMIA,1.,haze=.12,przed=8.,flood=.45)
postaw('Palmiarnia',palmiarnia(),8.45,.4765,.06,1.05,haze=.1,przed=5.,flood=0.)
for m in (town,huta):
    m.reserve(-8.6,62.,3.,3.)
town.put(bd.chimney(6.4,tone='cfc6ba',steam=2.2),*town.spot(-8.1,.4525),name='Elektrociepłownia',haze=.2)
town.put(bd.hall(3.2,1.6,1.1,naves=2,wall='Cegła',roof='7c8288'),*town.spot(-9.3,.4535),.2,haze=.2)
town.put(bd.headframe(3.),*town.spot(-12.2,.4545),.3,name='Szyb',haze=.18)
town.put(bd.headframe(4.),*town.spot(-4.6,.4535),.5,name='Szyb',haze=.2)
town.put(bd.hall(2.8,1.4,1.,naves=1,wall='Cegła ciemna',roof='6c6a6c'),*town.spot(-13.6,.455),.25,haze=.18)
x, d = RATUSZ                             # the houses with arcades on both sides of the market
for s in (-1,1):
    p = city_parts()
    for i in range(4):
        q = Układ(p,(i-1.5)*.66,0.)
        h = (1.1,1.25,1.02,1.18)[(i+s)%4]
        m = ('Tynk żółty','Tynk róż','Tynk biały','Tynk zieleń','Tynk błękit')[(i*2+s)%5]
        q.block(0,0,h/2-.1,.64,.9,h+.2,m)
        siodło(Układ(q,0,0,0,pi/2),.9,.64,h,.42,'Dachówka',m,.03,.035)
        f = Ściana(q,0,.64,.9)
        for a in (-.16,.16):
            f.tafla(łuk(a,.04,.22,.34),.01,'Mrok')
            okno(f,a,.52,.13,.22,podział=False,rant=.02)
        okno(f,0.,h+.06,.12,.16,podział=False,rant=.02)
    town.put(p,x+s*2.9,d+.9,.2,name='Rynek',scale=.86,haze=.13,flood=.25)
    town.reserve(x+s*2.7,d-3.,2.6,6.)


def śródmieście(x, d):
    """Old town in the middle, blocks of flats and villas round it, gardens and copses at the end."""
    u, q = x*lens.scale(d,town.base(d)), dzielnica.random()
    if d < 66 and -4.5 < u < 8.5:
        return 'old' if q < .86 else 'quarter'
    if d < 74:
        return 'quarter' if q < .6 else 'villas' if q < .84 else 'park'
    if d < 88:
        return 'estate' if q < .3 else 'villas' if q < .68 else 'copse' if q < .9 else 'quarter'
    return 'copse' if q < .5 else 'field' if q < .75 else 'villas'


def przy_alei(x, d):
    q = dzielnica.random()
    return 'quarter' if q < .46 else 'villas' if q < .86 else 'park'


dzielnica = Random(1250)
for s in (6.4,12.4):                      # room for two rows of houses beside the avenue
    huta.reserve(*ALEJA.at(float(np.interp(s,[q[1] for q in ALEJA.p],ALEJA.s)),4.3)[:2],6.6,3.,1.03)
z_dala = lambda x,d: float(ALEJA.od(x,d)) > 2.2*town.size(d)
huta.fill(przy_alei,walls=('b4573c','c9764f','9a4a38','d9b98e','b86a4a'),roofs=('8a4a3a','a9573d','6c5a56','94593f'),floors=(2,3,3),roof=('gable','hip'),lamps=3,leafy=1.2,lit=.32,
          where=lambda x,d: d < 46. and x < ALEJA.x(d) and z_dala(x,d),fit=True)
town.fill(śródmieście,walls=('f1e3c4','ead0a0','efe9dc','dfb493','c9764f','cfd8c0','f3dcb0','b86a4a'),roofs=('a9573d','8f4a36','b4664a','7d5a4c','9c4b38','6c6a6c'),floors=(2,3,3,4),
          roof=('hip','gable','hip'),slabs=(4,5,8),lamps=4,leafy=1.3,where=lambda x,d: z_dala(x,d) and (d >= 46. or x > ALEJA.x(d) and not moje(x,d)),fit=True)
town.stats()


# --- Woods, the heap of the mine and the mountains -----------------------------------------------------------------------------------------

group('15  •  Horyzont')
KIM = .4462
for n,(a,b,h) in enumerate(((-19.,-12.4,1.75),(-6.7,-3.9,1.32))):    # spoil heaps: steep flanks, a flat top, birches on the lower half
    c, w = (a+b)/2, (b-a)/2
    bd.hills(f'Hałda {n+1}',[(-31,-.4),(a-.3,-.4)]+[(c+w*t,h*q) for t,q in ((-1.,-.1),(-.62,.52),(-.34,.94),(-.06,1.),(.3,.9),(.66,.44),(1.,-.1))]+[(b+.3,-.4),(31,-.4)],d=112.+3.*n,foot=KIM,haze=.2,seed=3+n,
             detail=.8,woods=('6b6459','93826a'),canopy=.012)
bd.hills('Las bukowy',[(-31,.35),(-24,.3),(-18,.22),(-10,.2),(-4,.24),(1,.34),(5,.5),(9,.62),(13,.78),(18,.9),(24,1.),(31,.9)],d=128.,foot=KIM,haze=.26,seed=8,detail=.8,woods=('33503a','55713f'),canopy=.13,lights=(20,-20.,20.))
bd.hills('Płaskowyż',[(-31,.62),(-18,.5),(-8,.5),(0,.56),(6,.8),(12,1.05),(18,1.2),(25,1.3),(31,1.2)],d=158.,foot=KIM,haze=.44,seed=5,detail=.6,canopy=.05)
bd.mountains('Beskidy',[(-31,.9),(-26,1.2),(-22,1.05),(-18.6,1.35),(-15.4,1.22),(-12.6,1.5),(-10.4,1.62),(-8.9,1.86),(-7.3,2.3),(-5.8,1.95),(-4.2,1.5),(-2.6,1.34),(-1.,1.1),(1.2,.86),(3.6,.62),(7.,.4),(12.,.2),(31,-.1)],
             d=205.,foot=KIM,haze=.6,sky=.3,rugged=.42,cover=('5d7284','71879a'),treeline=1.4,seed=12,mist=.24)


# --- The fountain and the flowers ------------------------------------------------------------------------------------------------------------

group('20  •  Fontanna')


def struga(q, a, b, top, r=.02, n=8):
    """An arc of water from a to b that rises top metres."""
    pkt = [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t+4*top*t*(1-t)) for t in (i/n for i in range(n+1))]
    for i,(u,v) in enumerate(zip(pkt,pkt[1:])):
        q.tube(u,v,r*(1+.7*i/n),'Piana',r*(1+.7*(i+1)/n),n=4)


def fontanna():
    x, d = FONTANNA
    z = float(teren(x,d))
    p = city_parts()
    q = Układ(p,x,d,z)
    n = 48
    ring = lambda r,h: [(r*cos(tau*i/n),r*sin(tau*i/n),h) for i in range(n)]
    rings(q,[ring(*v) for v in ((2.52,-.05),(2.52,.24),(2.6,.27),(2.6,.33),(2.24,.33),(2.24,.27),(2.3,.24),(2.3,.02))],'Kamień jasny',False)
    lathe(q,0,0,[(.0,.62),(.3,.56),(.34,.3),(.72,.2),(.8,.3),(.9,.84),(.98,.88),(.98,.8)],'Kamień jasny',20)
    lathe(q,0,0,[(.9,.8),(.93,.1),(1.24,.09),(1.3,.16),(1.36,.4),(1.42,.42),(1.42,.36)],'Kamień jasny',16)
    for i in range(16):                   # jets from the rim, a veil from the bowls, a spout on top
        a = tau*(i+.5)/16
        struga(q,(2.12*cos(a),2.12*sin(a),.26),(1.02*cos(a),1.02*sin(a),.28),.74)
    for i in range(12):
        a = tau*i/12
        struga(q,(.8*cos(a),.8*sin(a),.97),(1.12*cos(a),1.12*sin(a),.26),.05,.026,5)
    for i in range(8):
        a = tau*(i+.3)/8
        struga(q,(.02*cos(a),.02*sin(a),1.42),(.3*cos(a),.3*sin(a),1.4),.72,.026,7)
    p.vertical(x,d,z+1.38,z+2.2,.05,'Piana',.02,6)
    p.draw('Fontanna',0,0,0)
    vs, fs = [xyz(x,d,z+.225)], []
    for k in range(1,9):
        r = 2.3*k/8
        vs += [xyz(x+r*cos(tau*i/n),d+r*sin(tau*i/n),z+.225+.006*sin(5.*r+.6*sin(3*tau*i/n))) for i in range(n)]
    for k in range(8):
        for i in range(n):
            j = (i+1)%n
            fs.append((0,1+i,1+j) if not k else (1+(k-1)*n+i,1+k*n+i,1+k*n+j,1+(k-1)*n+j))
    mesh('Fontanna • lustro',vs,fs,'Woda fontanny',True)


fontanna()

group('21  •  Kwiaty')
KWIAT = ('3f6a33','5f8f45','f8f1df','f6d24e','f29a34','dc3a30','ea7aa2','a95ab8','6470cf','f7c3cf')
ZIEL, BIEL, ŻÓŁĆ, POMARAŃCZ, CZERWIEŃ, RÓŻ, FIOLET, BŁĘKIT = (0,1), 2, 3, 4, 5, 6, 7, 8
kwiaty = Batch([foliage('Kwiat '+t,t) for t in KWIAT])
wiatr = np.random.default_rng(1935)
ziemia, bukszpan = city_parts(), city_parts()


def połóż(batch, rogi, tony):
    """Add quads (n, 4, 3) in camera-local metres to a batch of leaves."""
    first, p = len(batch.vs), rogi.reshape(-1,3)
    batch.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    batch.fs.extend((k,k+1,k+2,k+3) for k in range(first,first+len(p),4))
    batch.ids.extend(np.asarray(tony).tolist())


def płatki(p, r, tony, przechył=.45):
    """Small square blossoms round the points p, turned upwards and a little towards the viewer."""
    n = len(p)
    o = np.stack((wiatr.normal(0,przechył,n),wiatr.normal(-.45,przechył,n),np.full(n,1.)),1)
    o /= np.linalg.norm(o,axis=1,keepdims=True)
    e = np.cross(o,np.stack((np.cos(np.arange(n)*2.4),np.sin(np.arange(n)*2.4),0*p[:,0]+.1),1))
    e /= np.linalg.norm(e,axis=1,keepdims=True)
    g = np.cross(o,e)
    r = np.asarray(r).reshape(-1,1)*np.ones((n,1))
    połóż(kwiaty,np.stack((p-e*r,p-g*r,p+e*r,p+g*r),1),tony)


def grzędy(p, wys, ton, k=1.):
    """Plants at the points p (n, 2): two leaves and three blossoms each."""
    n = len(p)
    z = teren(p[:,0],p[:,1])+.03
    at = np.stack((p[:,0],p[:,1],z),1)
    for _ in range(2):
        płatki(at+np.stack((wiatr.normal(0,.05*k,n),wiatr.normal(0,.05*k,n),wys*wiatr.uniform(.25,.7,n)),1),wiatr.uniform(.08,.12,n)*k,wiatr.choice(ZIEL,n),.7)
    for _ in range(3):
        płatki(at+np.stack((wiatr.normal(0,.07*k,n),wiatr.normal(0,.07*k,n),wys*wiatr.uniform(.8,1.1,n)),1),wiatr.uniform(.05,.078,n)*k,wiatr.choice(ton,n))


def fala(r, szer, a0, a1, ton, *, mid=(0.,0.), gęsto=.2, wys=.17):
    """A curved bed round a centre, szer wide: soil, a low box edge on the near side and rows of flowers."""
    n = max(3,round(r*(a1-a0)/.55))
    P = lambda R,a: (mid[0]+R*sin(a),mid[1]-R*cos(a))
    for i in range(n):
        a, c = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n
        ziemia.face([(x,d,float(teren(x,d))+.024) for x,d in (P(r+szer/2,a),P(r+szer/2,c),P(r-szer/2,c),P(r-szer/2,a))],'Ziemia')
    pkt = []
    rzędy = max(2,round((szer-.16)/gęsto))
    for j in range(rzędy):
        R = r+(szer-.2)*((j+.5)/rzędy-.5)
        m = max(3,round(R*(a1-a0)/gęsto))
        pkt += [P(R,a0+(a1-a0)*(i+.3+.4*(j%2))/m) for i in range(m)]
    pkt = np.array(pkt)
    grzędy(pkt+wiatr.normal(0,.025,pkt.shape),wys,ton)


# Flowers in rings round the tower, like the waves it once sent out: yellow near the mast, then orange, red, pink and violet.
kąty = sorted({round(a,4):w for a,r0,r1,w in PROMIENIE if r0 < 3.}.items())
for r,szer,ton in ((4.3,.85,(BIEL,BIEL,ŻÓŁĆ)),(6.3,.95,(ŻÓŁĆ,ŻÓŁĆ,POMARAŃCZ))):
    for (a,w),(c,v) in zip(kąty,kąty[1:]+[(kąty[0][0]+tau,kąty[0][1])]):
        fala(r,szer,a+(w+.16)/r,c-(v+.16)/r,ton)
kąty = sorted((a,w) for a,r0,r1,w in PROMIENIE if a < pi/2 and (r0 < 10. and r1 > 12.))
for r,szer,ton in ((11.1,1.05,(POMARAŃCZ,POMARAŃCZ,ŻÓŁĆ)),(13.7,1.1,(CZERWIEŃ,CZERWIEŃ,CZERWIEŃ,POMARAŃCZ)),(16.4,1.15,(RÓŻ,RÓŻ,9,FIOLET))):
    for (a,w),(c,v) in zip(kąty,kąty[1:]):
        fala(r,szer,a+(w+.14)/r,c-(v+.14)/r,ton)
for a0,a1,ton in ((.52,1.36,(CZERWIEŃ,CZERWIEŃ,RÓŻ)),(1.78,2.62,(BIEL,9,RÓŻ)),(3.66,4.5,(BIEL,9,RÓŻ)),(4.92,5.76,(CZERWIEŃ,CZERWIEŃ,RÓŻ))):   # four beds round the fountain
    fala(5.35,1.1,a0-.17,a1+.12,ton,mid=FONTANNA)
ziemia.draw('Worked earth',0,0,0)
kwiaty.flush('Terrace flowers • Fale')['breeze'] = .12


# --- Trees ---------------------------------------------------------------------------------------------------------------------------

group('22  •  Drzewa')
TONY = ('33502c','49702f','5f8839','7ba345','98b554','b7c763','28482f','396140','4f7a50','562f33','733f46','8e5350')
GŁĘBIA = ('486b2d','223818'), ('5d8638','2d4821'), ('759a46','3c5b2b'), ('613840','382023')
liście = [foliage('Liść '+t,t) for t in TONY]+[foliage('Korona '+t,t,(c,(7.,7.,7.),.09)) for t,c in GŁĘBIA]
for m in liście:
    bd._fade(m,MGŁA,.1)
surface('Brzoza','e9e5da',.8,texture=('6a655c',(3.,3.,9.),.02))
LIPA, DĄB, KLON, BUK, BRZOZA, MŁODE = (1,2,2,3,4), (0,1,1,2,3), (1,2,3,4,5), (9,9,10,10,11), (3,4,4,5), (2,3,3,4)
korony, pnie = Batch(liście), city_parts()
zajęte = [(15.9,-19.4,2.9),(*NADAWCZA,2.6),(*PRAWY,1.9),(*LEWY,1.9)]          # (x, d, r) of what stands on the lawns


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


def krzew(x, d, r, tony=LIPA, kern=1):
    z = float(teren(x,d))
    span = TreeSpan(x,d,z,korony)
    bryła((x,d,z+.55*r),r*.9,r*.72,kern,6)
    listki((x,d,z+.55*r),r,r*.8,46,tony,.24*r,-.3)
    span.finish()


def świerk(x, d, h, r, n):
    """A spruce: whorls of drooping boughs round a dark cone."""
    z = float(teren(x,d))
    span = TreeSpan(x,d,z,korony)
    pnie.vertical(x,d,z-.12,z+.3*h,.02*h,'Kora',.016*h,5)
    m = max(6,round(sqrt(n*1.15)))
    k = max(5,round(n/m))
    for i in range(m):
        q = (i+.4)/m
        at, sięga, a0 = h*(.1+.89*q), r*(1-q)**.86+.02*h, los.uniform(0,tau)
        for j in range(k if q < .72 else max(4,k-2)):
            a, l, w = a0+tau*j/k, sięga*los.uniform(.82,1.14), sięga*los.uniform(.32,.46)+.012*h
            t, c, s = h*(.075+.05*(1-q))*los.uniform(.7,1.2), cos(a), sin(a)
            korony.face([xyz(x+.12*l*c,d+.12*l*s,z+at+.05*h),xyz(x+.62*l*c+w*s,d+.62*l*s-w*c,z+at-.42*t),xyz(x+l*c,d+l*s,z+at-t),xyz(x+.62*l*c-w*s,d+.62*l*s+w*c,z+at-.42*t)],
                        los.choice((6,7,7,8) if q < .7 else (7,8,8)))
    for j in range(6):
        a, c = j*pi/3, (j+1)*pi/3
        korony.face([xyz(x+.66*r*cos(a),d+.66*r*sin(a),z+.1*h),xyz(x+.66*r*cos(c),d+.66*r*sin(c),z+.1*h),xyz(x,d,z+.97*h)],6)
    span.finish()


# What crowns must leave in view, as (u0, u1, row): the park before the tower, the landmarks behind it.
PARK = (-21.5,-15.2,.63), (-15.2,-8.6,.70), (-8.6,8.4,.875), (8.4,15.2,.70), (15.2,21.5,.6)
TŁO = (-13.5,-8.,.487), (-7.4,-4.1,.474), (-3.3,-.4,.472), (.9,7.4,.474), (6.9,10.3,.482), (10.3,21.5,.468)


def strop(x, d, r):
    """The greatest height for a crown at this place."""
    z = float(teren(x,d))
    k = lens.scale(d,z)
    rows = [v for a,b,v in (PARK if d < 5. else TŁO) if (x+r)*k > a and (x-r)*k < b]
    return lens.at(x*k,max(rows),d)[1]-z if rows else 9.


def posadź(x, d, h, r, n, tony, *, wolno=False, luz=.35, **opcje):
    """Plant a tree if there is room: off the walks, clear of its neighbours and of the view."""
    if na_drodze(x,d,luz*r) or any(hypot(x-a,d-b) < .78*(r+q) for a,b,q in zajęte):
        return False
    top = 9. if wolno else strop(x,d,r)
    if top < .66*h:
        return False
    k = min(1.,top/h)
    zajęte.append((x,d,r))
    if tony == 'świerk':
        świerk(x,d,h*k,r*.72,n//2)
    else:
        drzewo(x,d,h*k,r*sqrt(k),n,tony,**opcje)
    return True


gaj = Random(1956)
ile = lambda d: float(np.interp(d,(-56.,-10.,20.,43.),(760.,480.,260.,120.)))
for s in np.arange(1.2,ALEJA.dł-7.,2.7):      # limes along the avenue, with gaps on the near side
    for o in (-1,1):
        k = town.size(ALEJA.at(float(s))[1])
        x, d, _ = ALEJA.at(float(s),o*2.72*k)
        if o > 0 or round(s/2.7)%2:
            posadź(x,d,2.5*k*gaj.uniform(.92,1.08),.98*k,int(.7*ile(d)),LIPA,wolno=d < 5.,luz=.3,wolne=.3)
for x,d,h,r,tony in ((-8.3,-50.6,3.7,1.6,LIPA),(-10.9,-47.4,4.,1.75,DĄB),(7.3,-54.6,3.9,1.75,KLON),(10.2,-50.6,4.1,1.7,BUK),(8.7,-60.6,3.6,1.7,DĄB),(-8.9,-57.4,3.6,1.6,KLON),   # frame the lower corners
                     (6.5,9.6,2.3,.95,BRZOZA),(8.3,12.8,2.2,.95,BRZOZA),(8.9,8.4,2.4,1.05,LIPA),(6.2,14.6,1.9,.8,BRZOZA),(9.6,15.7,1.9,.9,DĄB),            # beside the station
                     (-11.4,4.4,2.3,1.,KLON),(-13.2,1.2,2.4,1.05,DĄB),(-11.9,-3.4,2.3,1.,LIPA),(-.4,18.1,1.5,.66,KLON),(5.4,18.,1.6,.7,DĄB),(-13.,9.6,1.9,.8,BRZOZA)):
    posadź(x,d,h,r,int(ile(d)*(1.1 if h > 3 else .9)),tony,wolne=.3 if tony is BRZOZA else .2,kora='Brzoza' if tony is BRZOZA else 'Kora',kern=2 if tony is BRZOZA else 1)
for _ in range(2300):                         # groves on both sides
    d = gaj.uniform(-67.,3.5)
    k = lens.scale(d)
    p0, p1 = 8.9/k, 21.1/k
    x = gaj.choice((-1,1))*gaj.uniform(p0+1.,p1+4.2)
    if hypot(x,d) < 21.8 or gaj.random() > min(1.,(abs(x)-p0)/(p1-p0))**.8:
        continue
    r = gaj.uniform(1.1,1.8)
    tony = gaj.choice((LIPA,LIPA,LIPA,DĄB,DĄB,KLON,KLON,BRZOZA,BUK,'świerk'))
    b = tony is BRZOZA
    posadź(x,d,r*gaj.uniform(2.05,2.5)*(1.15 if b or tony == 'świerk' else 1.),r*(.76 if b else 1.),int(ile(d)*r/1.4),tony,**({} if tony == 'świerk' else dict(wolne=.28 if b else .18,kora='Brzoza' if b else 'Kora',kern=2 if b else 1)))
for q,(w,l) in ((NADAWCZA,(4.5,1.95)),(PRAWY,(2.75,1.85)),(LEWY,(2.75,1.85))):   # shrubs along the houses
    for u,v in ((-w/2-.32,-.5),(-w/2-.3,.35),(w/2+.32,-.45),(w/2+.3,.4),(-w/2+.4,-l/2-.34),(w/2-.4,-l/2-.34)):
        x, d, _ = Układ(None,*q,0.,-STACJA).punkt(u,v)
        krzew(x,d,gaj.uniform(.24,.34),gaj.choice((LIPA,DĄB,KLON)))
korony.flush('Crown clusters • park')['breeze'] = .36
for x,d,k in jabłonie:
    h = min(1.02*k*gaj.uniform(.85,1.15),strop(x,d,.4*k))
    if h > .55*k:
        drzewo(x,d,h,.44*k,64,gaj.choice((LIPA,MŁODE,MŁODE,KLON)),płatów=3,wolne=.3)
korony.flush('Crown clusters • ogrody')['breeze'] = .3
pnie.draw('Pnie',0,0,0)


# --- More flowers, box and allotments --------------------------------------------------------------------------------------------------

group('23  •  Ogrody')
def rabata(a, r0, r1, o, szer, ton, gęsto=.2):
    """A straight bed beside a ray, o metres to its right."""
    u, v = kier(a)
    P = lambda r,e: (u*r+cos(a)*e,v*r+sin(a)*e)
    n = max(1,round((r1-r0)/.8))
    for i in range(n):
        a0, a1 = r0+(r1-r0)*i/n, r0+(r1-r0)*(i+1)/n
        ziemia.face([(x,d,float(teren(x,d))+.024) for x,d in (P(a1,o-szer/2),P(a1,o+szer/2),P(a0,o+szer/2),P(a0,o-szer/2))],'Ziemia')
    m, k = round((r1-r0)/gęsto), max(2,round((szer-.14)/gęsto))
    pkt = np.array([P(r0+(r1-r0)*(i+.3+.4*(j%2))/m,o+(szer-.18)*((j+.5)/k-.5)) for i in range(m) for j in range(k)])
    grzędy(pkt+wiatr.normal(0,.025,pkt.shape),.17,ton)


def kwietna(x, d, a, b, n, ton):
    """A patch of wild flowers in the lawn, with a ragged edge."""
    t, r = wiatr.uniform(0,tau,n), np.sqrt(wiatr.random(n))
    r = r*(1+.12*np.sin(3*t+x)+.08*np.sin(5*t+d))
    pkt = np.stack((x+a*r*np.cos(t),d+b*r*np.sin(t)),1)
    pkt = pkt[[not na_drodze(float(u),float(v),.12) for u,v in pkt]]
    grzędy(pkt,.23,ton,.92)


def kula(x, d, r):
    z = float(teren(x,d))
    lathe(bukszpan,x,d,[(z-.03,.5*r),(z+.35*r,.9*r),(z+.9*r,r),(z+1.45*r,.8*r),(z+1.85*r,.3*r)],'Bukszpan',9)


ziemia = city_parts()
for i,(r0,r1) in enumerate(((34.4,38.),(40.1,45.6),(46.9,52.4),(53.7,59.2),(60.5,66.),(67.3,71.))):     # the approach: violet and blue beds, clipped cones between them
    for o in (-1.36,1.36):
        rabata(OŚ,r0,r1,o,.62,((FIOLET,FIOLET,9),(BŁĘKIT,FIOLET,BŁĘKIT))[i%2])
        u, v = kier(OŚ)
        for r in ((r1+.65,) if i else (r0-.55,r1+.4)):
            x, d = u*r+cos(OŚ)*o, v*r+sin(OŚ)*o
            z = float(teren(x,d))
            lathe(bukszpan,x,d,[(z-.03,.27),(z+.12,.33),(z+.55,.2),(z+.98,.02)],'Bukszpan',9)
for x,d,a,b,n,ton in ((1.9,-56.7,3.3,2.2,760,(CZERWIEŃ,CZERWIEŃ,BIEL,BŁĘKIT)),(7.9,-42.8,1.9,2.1,300,(BIEL,ŻÓŁĆ,BŁĘKIT)),(-9.4,-41.6,2.6,1.5,340,(CZERWIEŃ,BIEL,BŁĘKIT)),(10.7,-26.,1.5,2.6,300,(BIEL,BIEL,ŻÓŁĆ,CZERWIEŃ)),
                      (17.8,1.4,3.,1.7,330,(ŻÓŁĆ,BIEL,CZERWIEŃ)),(-15.4,-1.9,2.1,1.2,200,(BIEL,ŻÓŁĆ,BŁĘKIT))):
    kwietna(x,d,a,b,n,ton)
kąty = sorted({round(a,4):w for a,r0,r1,w in PROMIENIE if r0 < 3.}.items())
for (a,w),(c,v) in zip(kąty,kąty[1:]+[(kąty[0][0]+tau,kąty[0][1])]):          # a low hedge round the foot of the tower, with balls at its ends
    a0, a1 = a+(w+.34)/3.3, c-(v+.34)/3.3
    n = max(2,round((a1-a0)*3.3/.3))
    for i in range(n):
        t = a0+(a1-a0)*(i+.5)/n
        x, d = 3.3*sin(t), -3.3*cos(t)
        Układ(bukszpan,x,d,float(teren(x,d)),t).block(0,0,.09,3.3*(a1-a0)/n+.02,.19,.24+.01*(i%2),'Bukszpan')
    for t in (a0-.05,a1+.05):
        kula(3.3*sin(t),-3.3*cos(t),.19)
for a in (-.09,.09,pi-.09,pi+.09):
    kula(FONTANNA[0]+4.55*sin(OŚ+a*3.1),FONTANNA[1]-4.55*cos(OŚ+a*3.1),.24)

# Allotments right of the tower: plots between low hedges, each with a shed, beds and a small tree.
pola, szopy, pnie = city_parts(), city_parts(), city_parts()
for i in range(5):
    for j in range(4):
        q = Układ(None,11.4,6.1,0.,-STACJA*.4)
        x, d, _ = q.punkt(2.62*i,2.72*j)
        a = -STACJA*.4
        q = Układ(pola,x,d,0.,a)
        def łata(u0, u1, v0, v1, m, lift=.026):
            pola.face([(X,D,float(teren(X,D))+lift) for X,D,_ in (q.punkt(u0,v0),q.punkt(u1,v0),q.punkt(u1,v1),q.punkt(u0,v1))],m)
        s = 1 if (i+j)%2 else -1
        łata(*sorted((s*.1,s*1.1)),-1.05,-.15,los.choice(('Warzywa','Grządka')))
        łata(*sorted((s*.1,s*1.1)),0.,.98,los.choice(('Zagon','Łubin','Warzywa')))
        łata(*sorted((-s*.24,-s*1.1)),-1.05,-.1,los.choice(('Łubin','Zagon','Grządka')))
        łata(*sorted((-s*.16,s*.02)),-1.18,1.02,'Chodnik',.03)
        for u,v,w,l,h in ((0.,1.2,2.5,.13,.24),(-1.25,0.,.13,2.5,.27)):
            X, D, _ = q.punkt(u,v)
            Układ(bukszpan,X,D,float(teren(X,D)),a).block(0,0,.08,w,l,h,'Bukszpan')
        X, D, _ = q.punkt(-s*.68,.45)
        g = Układ(szopy,X,D,float(teren(X,D)),a)
        m = ('Drewno','Tynk zieleń','Drewno stare','Tynk żółty','Tynk błękit')[(2*i+j)%5]
        g.block(0,0,.2,.72,.52,.52,m)
        siodło(g,.72,.52,.46,.22,('Papa','Dachówka ciemna','Dachówka')[(i+j)%3],m,.06,.03)
        g.face([(-.2,-.272,.02),(-.02,-.272,.02),(-.02,-.272,.38),(-.2,-.272,.38)],'Tynk biały')
        g.face([(.1,-.272,.18),(.28,-.272,.18),(.28,-.272,.34),(.1,-.272,.34)],'Szyba')
        pkt = np.array([q.punkt(s*(.2+.8*los.random()),-1.+.8*los.random())[:2] for _ in range(16)])
        grzędy(pkt,.17,((CZERWIEŃ,ŻÓŁĆ),(ŻÓŁĆ,POMARAŃCZ),(RÓŻ,FIOLET,BIEL))[(i+2*j)%3])
        X, D, _ = q.punkt(s*.72,.62)
        h = min(1.25,strop(X,D,.5))
        if h > .8:
            drzewo(X,D,h,.52,110,gaj.choice((LIPA,MŁODE,KLON)),płatów=5,wolne=.24)
pola.draw('Crop rotation',0,0,0)
szopy.draw('Altany',0,0,0)
ziemia.draw('Worked earth',0,0,0)
kwiaty.flush('Terrace flowers • rabaty')['breeze'] = .14
bukszpan.draw('Clipped hedges • bukszpan',0,0,0)
korony.flush('Crown clusters • działki')['breeze'] = .3
pnie.draw('Pnie',0,0,0)


# --- People and what they use -----------------------------------------------------------------------------------------------------------------

group('24  •  Życie w parku')
STROJE = ('c9503f','3f6a8f','e2ad55','eff0ea','5d7f5a','8a5a7a','d98a8a','2f4a5e','f0d98a','b7c4cf','d8743c')
CERA, WŁOSY = ('ebad87','d9a27c','c1845a'), ('49342a','322a23','c9a279','8a5a36')
r_a = lambda r,a: (r*sin(radians(a)),-r*cos(radians(a)))      # a point on the lawns, r metres from the tower, a degrees to the right


def obok(a, r, o):
    """A place at r on the ray a, o metres to its right."""
    a = radians(a)
    return r*sin(a)+o*cos(a), -r*cos(a)+o*sin(a)


def ławka(p, x, d, turn):
    """A bench that looks along -v."""
    q = Układ(p,x,d,float(teren(x,d)),turn,skala(d))
    for u in (-.21,.21):
        q.block(u,0,.06,.045,.18,.18,'Żelazo')
        q.block(u,.095,.2,.04,.03,.18,'Żelazo')
    for v in (-.055,.035):
        q.block(0,v,.16,.62,.08,.026,'Drewno')
    q.block(0,.082,.245,.62,.022,.1,'Drewno')


def siedzący(p, x, d, z, turn, k, h=.165, strój=None):
    """Somebody who sits on a bench, or with h = 0 on the grass, and looks along -v."""
    q, m = Układ(p,x,d,z,turn,k), los.choice(('293445','443b3a','4a595f','594236'))
    for s in (-1,1):
        if h:
            q.tube((s*.035,0,h+.03),(s*.035,-.13,h+.03),.025,m,n=4)
            q.tube((s*.035,-.13,h+.03),(s*.035,-.15,.01),.021,m,n=4)
        else:
            q.tube((s*.03,0,.03),(s*.06,-.2,.025),.026,m,n=4)
    q.vertical(0,0,h,h+.17,.046,strój or los.choice(STROJE),.06,6)
    q.vertical(0,0,h+.17,h+.236,.028,los.choice(CERA),.037,6)
    q.vertical(0,0,h+.215,h+.257,.041,los.choice(WŁOSY),.028,6)


def wózek(p, x, d, turn, m):
    """A pram, pushed along +u."""
    q = Układ(p,x,d,float(teren(x,d))+.04,turn,skala(d))
    for u in (-.075,.075):
        for v in (-.055,.055):
            q.tube((u,v-.008,.045),(u,v+.008,.045),.045,'Guma',n=9)
        q.tube((-u,0,.05),(u,0,.13),.009,'Stal',n=4)
    rings(q,[[(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z)] for a,b,z in ((.07,.04,.12),(.115,.058,.17),(.115,.058,.21))],m)
    q.tube((.055,-.06,.21),(.055,.06,.21),.07,m,n=9)
    for v in (-.045,.045):
        q.tube((-.11,v,.19),(-.2,v,.27),.008,'Stal',n=4)
    q.tube((-.2,-.05,.27),(-.2,.05,.27),.01,'Guma',n=4)


def pies(p, x, d, turn, m, k=1.):
    q = Układ(p,x,d,float(teren(x,d))+.04,turn,1.1*k*skala(d))
    for u in (-.065,.06):
        for v in (-.02,.02):
            q.vertical(u,v,0,.09,.011,m,.014,4)
    q.tube((-.085,0,.1),(.075,0,.108),.036,m,.042,n=6)
    q.tube((.07,0,.12),(.1,0,.165),.026,m,.03,n=5)
    q.tube((.085,0,.17),(.16,0,.155),.03,m,.017,n=5)
    q.tube((-.08,0,.115),(-.14,0,.17),.012,m,.007,n=4)


def rowerzysta(p, x, d, turn, strój):
    q = Układ(p,x,d,float(teren(x,d))+.045,turn,1.1*skala(d))
    for u in (-.135,.135):
        q.tube((u,-.009,.092),(u,.009,.092),.092,'iron',n=12)
    for a,b in (((-.135,.092),(-.04,.225)),((-.04,.225),(.1,.235)),((-.02,.092),(.1,.235)),((.135,.092),(.09,.3))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.012,strój,n=4)
    q.tube((-.05,0,.24),(.02,0,.41),.055,strój,.065,n=6)
    q.tube((.01,0,.39),(.1,0,.31),.02,strój,n=4)
    q.tube((-.05,0,.24),(.02,0,.11),.028,'293445',n=4)
    q.vertical(.03,0,.42,.49,.03,los.choice(CERA),.038,6)
    q.vertical(.03,0,.47,.51,.043,los.choice(('c8372c','f0f0ec','3f6a8f')),.026,6)


def piknik(p, x, d, turn, m, n):
    """A chequered cloth on the grass, a basket and n people round it."""
    z, k = float(teren(x,d)), skala(d)
    q = Układ(p,x,d,z+.03,turn,k)
    for i in range(5):
        for j in range(4):
            a, b = (i-2.5)*.17, (j-2.)*.17
            q.face([(a,b,0.),(a+.17,b,0.),(a+.17,b+.17,0.),(a,b+.17,0.)],m if (i+j)%2 else 'Biel')
    q.block(.08,.05,.06,.17,.12,.11,'Drewno')
    q.block(.08,.05,.125,.18,.13,.02,'Biel')
    q.vertical(-.1,.02,0.,.09,.022,'Czerwień',.012,6)
    for i in range(n):
        a = tau*(i+.35)/n
        X, D, _ = q.punkt(.5*cos(a),.42*sin(a))
        siedzący(p,X,D,z+.01,turn+a-pi/2,k,0.)


gość = {}
def ludzie(x, d, n):
    """Note a group of n people, sorted by their height in the picture."""
    if hypot(x-FONTANNA[0],d-FONTANNA[1]) > 2.9 and abs(x) < 21.5/lens.scale(d):
        gość.setdefault(min(6,int((d+66.)/12.)),[]).append((x,d,0.,n))


p = city_parts()
ilu = Random(1287)
for a,r0,r1,krok,w in ((-5,3.2,24.,1.9,.5),(-5,33.8,70.,1.9,.5),(-22,9.8,46.,3.1,.2),(12,9.8,66.,2.7,.2),(-40,10.,34.,3.4,.2),(30,10.,38.,3.4,.2),(-59,3.4,24.,3.2,.2),(49,3.4,25.,3.2,.2),(-83,10.,21.,4.2,.2),(74,10.,25.,4.,.2),(192,4.,11.,2.6,.25)):
    for r in np.arange(r0+ilu.uniform(0.,krok),r1,krok):
        if ilu.random() < .84:
            ludzie(*obok(a,float(r)+ilu.uniform(-.6,.6),ilu.uniform(-w,w)),ilu.choice((1,2,2,2,3,3,4)))
for r,a0,a1,krok,w in ((R1,-180,176,17,.2),(R2,-80,72,8.5,.25),(R3,-38,28,5.5,.2)):
    for a in np.arange(a0+ilu.uniform(0,krok),a1,krok):
        if ilu.random() < .8:
            ludzie(*r_a(r+ilu.uniform(-w,w),float(a)+ilu.uniform(-2.,2.)),ilu.choice((1,2,2,3)))
for i in range(13):                       # round the fountain
    a = tau*i/13+.2
    ludzie(FONTANNA[0]+ilu.uniform(3.,3.8)*sin(a),FONTANNA[1]-ilu.uniform(3.,3.8)*cos(a),ilu.choice((1,2,2,3)))
for x,d,n in ((.9,1.9,2),(-1.6,-2.,3),(1.9,-1.4,2),(-.9,11.,2),(-3.2,10.6,3),(-1.7,10.2,1),(3.6,-51.6,2),(3.9,-44.2,2),(-1.6,-47.4,1),(6.6,-36.4,2),(-8.4,-36.6,2)):
    ludzie(x,d,n)
for a,r,o,s,m in ((-5,57.3,.42,1,'3f5f86'),(-5,43.6,-.4,-1,'c8372c'),(12,49.,.1,1,'e2ad55'),(-5,20.9,-.35,1,'5d7f5a'),(-22,30.5,0.,-1,'3f5f86'),(12,24.6,0.,1,'8a5a7a')):    # prams with somebody behind them
    x, d = obok(a,r,o)
    t = radians(a)+(pi/2 if s > 0 else -pi/2)    # s = 1 towards the tower
    wózek(p,x,d,t,m)
    k = .26*skala(d)
    ludzie(x-k*cos(t),d-k*sin(t),1)
for x,d,t,m,k in ((*obok(-5,62.6,.5),2.2,'a36a3c',1.),(3.6,-48.,.4,'e9dcc4',1.1),(5.6,-44.4,2.6,'2f2a28',.9),(*obok(12,40.6,.32),1.9,'6b4a30',1.),(*r_a(19.7,-14),.3,'e9dcc4',1.),(*obok(-22,37.,.3),1.2,'2f2a28',1.),(-1.,-44.9,.8,'a36a3c',.8),(*r_a(39.2,5.),2.9,'6b4a30',1.)):
    pies(p,x,d,t,m,k)
for x,d,t,m in ((*r_a(R2,-31),radians(-31),'c9503f'),(*r_a(R2+.1,24),radians(24)+pi,'3f6a8f'),(*r_a(R3,-14),radians(-14),'e2ad55'),(*obok(12,56.,-.12),radians(12)+pi/2,'c9503f'),(*obok(-40,27.,.1),radians(-40)-pi/2,'eff0ea'),(*r_a(R1,-66),radians(-66)+pi,'5d7f5a')):
    rowerzysta(p,x,d,t,m)
for x,d,t,m,n in ((1.5,-50.2,.3,'c8372c',4),(5.2,-47.2,-.4,'3f6a8f',3),(-.7,-43.2,.2,'e2ad55',3),(5.9,-33.4,.5,'c8372c',3),(-9.6,-33.4,-.3,'3f6a8f',4),(11.2,-33.6,.1,'e2ad55',3),(12.4,2.6,.4,'c8372c',3)):
    if not na_drodze(x,d,.4):
        piknik(p,x,d,t,m,n)
ławki = []
for a in (-71,-49.5,-31,-13.5,3.5,21,39.5,61):          # benches look at the tower from the edge of the round walks
    for s in (-1,1):
        ławki.append((*r_a(R2+.95,a+3.2*s),radians(a+3.2*s)+pi))
for a in (-71,-49,-31,-13.5,3.5,21,39.5,61.5,112,158,-112,-140):
    ławki.append((*r_a(R1+.86,a),radians(a)+pi))
for a in (.72,1.12,2.02,2.42,3.86,4.26,5.16,5.56):      # and at the fountain
    ławki.append((FONTANNA[0]+4.42*sin(a),FONTANNA[1]-4.42*cos(a),a+pi))
for r in (36.2,49.6,63.2):
    for o in (-2.05,2.05):
        ławki.append((*obok(-5,r,o),OŚ+(-pi/2 if o < 0 else pi/2)+pi))
for r,o in ((28.,.86),(43.,-.86),(54.,.86)):
    ławki.append((*obok(12,r,o),radians(12)+(pi/2 if o > 0 else -pi/2)))
for x,d,t in ławki:
    ławka(p,x,d,t)
    q = Układ(None,x,d,float(teren(x,d)),t,skala(d))
    for u in (-.17,.02,.19):
        if ilu.random() < .4:
            siedzący(p,*q.punkt(u,-.02,0.),t,skala(d))
# An ice-cream cart under its parasol, where the way to the fountain crosses the round walk.
x, d = obok(-5,21.6,2.)
q = Układ(p,x,d,float(teren(x,d)),.2,skala(d))
q.block(0,0,.24,.66,.32,.3,'Biel')
q.block(0,0,.13,.6,.28,.08,'Czerwień')
q.block(0,-.163,.27,.5,.012,.1,'Czerwień')
q.block(0,0,.4,.72,.38,.025,'Stal')
for u in (-.2,.2):
    for v in (-.17,.17):
        q.tube((u,v-.014,.09),(u,v+.014,.09),.09,'Guma',n=10)
q.vertical(.12,.02,.4,1.02,.014,'Stal',n=5)
for i in range(10):
    a, c = tau*i/10, tau*(i+1)/10
    q.add([(.12+.5*cos(a),.02+.5*sin(a),.84),(.12+.5*cos(c),.02+.5*sin(c),.84),(.12,.02,1.04)],[(0,1,2),(2,1,0)],'Czerwień' if i%2 else 'Biel')
for u,v,n in ((.05,.34,1),(-.2,-.5,2),(.35,-.62,3)):
    ludzie(*q.punkt(u,v)[:2],n)
# A playground on sand.
x, d = 15.9,-19.4
q = Układ(p,x,d,float(teren(x,d)),.4,.95)
piasek = city_parts()
for i in range(26):
    a, c = tau*i/26, tau*(i+1)/26
    for r0,r1 in ((0.,.8),(.8,1.6),(1.6,2.4)):
        rogi = [(x+r*cos(t),d+r*sin(t)) for r,t in ((r1,a),(r1,c),(r0,c),(r0,a))][:4 if r0 else 3]
        piasek.face([(X,D,float(teren(X,D))+.03) for X,D in rogi],'Żwirek')
piasek.draw('Gravel',0,0,0)
for u in (-.3,.3):
    for v in (-.3,.3):
        q.vertical(u-.5,v,0,1.45,.045,'3f6a8f',n=6)
q.block(-.5,0,.72,.74,.74,.06,'Drewno')
namiot(q,.74,.74,1.42,.45,'Czerwień',.08,u=-.5)
q.add([(-.12,-.2,.74),(-.12,.2,.74),(1.,.2,.07),(1.,-.2,.07)],[(3,2,1,0)],'e2ad55')
for v in (-.21,.21):
    belka(q,(-.12,v,.8),(1.,v,.13),.03,.12,'Czerwień',(0,1,0))
for i in range(5):
    q.block(-.95-.1*(4-i),0,.12*(i+1),.13,.5,.035,'e2ad55')
for u in (-1.2,.7):
    for s in (-1,1):
        q.tube((u,1.35+.32*s,0),(u,1.35,1.2),.032,'Czerwień',n=5)
q.tube((-1.24,1.35,1.2),(.74,1.35,1.2),.032,'Czerwień',n=5)
for u in (-.75,.25):
    for s in (-.1,.1):
        q.tube((u+s,1.35,1.2),(u+s,1.25,.36),.009,'Żelazo',n=3)
    q.block(u,1.25,.35,.26,.13,.03,'Guma')
for i in range(6):                        # a climbing dome
    a, c = tau*i/6, tau*(i+1)/6
    P = lambda t,r,z: (1.1+r*cos(t),-1.15+r*sin(t),z)
    for m,n in ((P(a,.62,0),P(a+tau/12,.5,.4)),(P(c,.62,0),P(a+tau/12,.5,.4)),(P(a+tau/12,.5,.4),P(c+tau/12,.5,.4)),(P(a+tau/12,.5,.4),P(0,0,.68))):
        q.tube(m,n,.02,'3f6a8f',n=4)
p.draw('Park • ławki i zabawy',0,0,0)
dzieci = lambda x,d,z: float(teren(x,d))+.045
strollers('Dzieci',77,[(x+u,d+v,0.,n) for u,v,n in ((-.6,-1.1,2),(1.3,.2,2),(.2,1.8,1),(1.9,-1.6,2),(-1.7,.9,1))]+[(2.6,-47.,0.,2),(4.6,-52.4,0.,2),(-2.3,-49.8,0.,1),(7.4,-30.6,0.,2)],STROJE,.27,ground=dzieci)
for k,grupki in sorted(gość.items()):
    d = sum(q[1] for q in grupki)/len(grupki)
    strollers(f'Spacerowicze {k}',100+k,grupki,STROJE,.43*skala(d),ground=dzieci)


# --- The avenue, the tram and two rows of houses beside it ------------------------------------------------------------------------------------------

group('25  •  Aleja i tramwaj')
s_d = lambda d: float(np.interp(d,[q[1] for q in ALEJA.p],ALEJA.s))      # metres along the avenue at a depth
tory = city_parts()
for droga,osie,s0,s1,lift in ((ALEJA,(-.36,.36),0.,ALEJA.dł-1.,.036),(ZAUŁEK,(0.,),0.,ZAUŁEK.dł,.046)):
    for o in osie:
        for e in (-.11,.11):
            pkt = []
            for t in np.arange(s0,s1,1.):
                k = town.size(droga.at(float(t))[1])
                pkt.append(droga.at(float(t),(o+e)*k)[:2])
            wstęga(tory,pkt,.016,'Stal',lift,1)
for o in (-.72,.72):                      # broken white lines between the rails and the lanes
    for t in np.arange(1.,ALEJA.dł-1.5,1.5):
        k = town.size(ALEJA.at(float(t))[1])
        wstęga(tory,[ALEJA.at(float(t)+e,o*k)[:2] for e in (0.,.7*k)],.022*k,'Biel',.035,1)
for i in range(9):                        # a crossing where the walk from the tower meets the avenue
    o = -1.2+.3*i
    t = s_d(-1.7)
    wstęga(tory,[ALEJA.at(t+e,o)[:2] for e in (-.3,.3)],.075,'Biel',.042,1)
tory.draw('Road bed',0,0,0)


def wagon(p, droga, s, o, k, *, odbierak=False):
    """One car of a tram, red below and cream above, with its middle s metres along the way."""
    x, d, kurs = droga.at(s,o*town.size(droga.at(s)[1]))
    q = Układ(p,x,d,float(teren(x,d))+.05,kurs,k)
    def obwód(a, b, z):
        return [(-a+.1,-b,z),(a-.1,-b,z),(a,-b+.05,z),(a,b-.05,z),(a-.1,b,z),(-a+.1,b,z),(-a,b-.05,z),(-a,-b+.05,z)]
    rings(q,[obwód(1.02,.17,.02),obwód(1.04,.18,.07)],'Guma')
    rings(q,[obwód(1.1,.21,.07),obwód(1.12,.215,.12),obwód(1.12,.215,.31)],'Czerwień')
    rings(q,[obwód(1.1,.205,.31),obwód(1.08,.2,.47)],'Okno ciepłe',False)
    rings(q,[obwód(1.1,.212,.47),obwód(1.1,.212,.52),obwód(1.03,.15,.57)],'Krem')
    for i in range(8):
        u = -1.02+2.04*i/7
        for v in (-1,1):
            q.block(u,v*.204,.39,.05,.014,.17,'Czerwień')
    for a in (-1,1):
        for v in (-1,1):
            q.block(a*1.085,v*.172,.39,.03,.06,.17,'Krem')
            q.block(a*1.122,v*.13,.2,.012,.05,.04,'Lampa')
        q.block(a*1.125,0,.12,.03,.2,.05,'Guma')
    q.block(.35,0,.59,.5,.2,.05,'Stal')
    if odbierak:
        for v in (-.1,.1):
            q.tube((-.42,v,.58),(-.18,v,.74),.011,'Żelazo',n=4)
            q.tube((-.18,v,.74),(-.4,v,.9),.011,'Żelazo',n=4)
        q.block(-.4,0,.905,.035,.3,.016,'Żelazo')


for i,(droga,s,o,k) in enumerate(((ZAUŁEK,3.5,0.,.98),(ZAUŁEK,25.4,0.,.95),(ALEJA,s_d(3.6),-.36,1.04),(ALEJA,s_d(35.5),.36,.86))):
    p = city_parts()
    for j in range(2):
        wagon(p,droga,s+2.36*k*j,o,k,odbierak=j == 0)
    d = droga.at(s)[1]
    (bd.veil(p,town.air(d),0.,.06) if d > 24. else p).draw('Tramwaj',0,0,0)
p = city_parts()                          # the stop behind the station, with a board, a bench and a shelter
x, d, kurs = ZAUŁEK.at(5.4,-1.05)
q = Układ(p,x,d,float(teren(x,d)),kurs,.9)
q.block(0,0,.02,1.5,.42,.08,'Kamień')
for u in (-.62,.62):
    q.vertical(u,-.14,.05,.62,.022,'Żelazo',n=5)
q.block(0,-.02,.64,1.44,.42,.04,'Papa')
q.block(-.1,-.05,.2,.8,.12,.03,'Drewno')
q.vertical(.92,.1,0.,.72,.016,'Stal',n=5)
q.block(.92,.1,.72,.18,.025,.18,'Czerwień')
for i,s in enumerate((6.4,12.4)):
    x, d, kurs = ALEJA.at(s_d(s),4.3)
    familok(p,x,d,13,('Cegła','Cegła jasna')[i],('Dachówka','Dachówka ciemna')[i],1.04,kurs)
p.draw('Familoki • przy alei',0,0,0)
lakier = ('c9ced1','39424a','8f2f2b','e9e6dd','3f5f7d','6d7a72','d8b24a','5a7a5c')
for i,(d,s) in enumerate(((-.4,1),(5.4,1),(9.6,-1),(13.4,1),(16.2,-1),(20.4,1),(24.6,-1),(27.6,1),(31.4,-1),(34.,1),(38.4,-1),(40.4,1))):
    k = town.size(d)
    x, y, kurs = ALEJA.at(s_d(d),s*1.04*k)
    saloon('Auto',x,y,float(teren(x,y))+.035,1.06*skala(y),kurs+(pi if s > 0 else 0.),lakier[(3*i+1)%8])
for i,(x,o) in enumerate(((10.4,.42),(30.5,-.42),(16.8,-.42))):
    x, d, kurs = ZAUŁEK.at(x,o)
    saloon('Auto',x,d,float(teren(x,d))+.045,.74,kurs+(pi if o > 0 else 0.),lakier[(2*i+2)%8])
chodnik = []
for i in range(19):
    d = 1.+2.1*i
    x, y, _ = ALEJA.at(s_d(d),(1.72 if i%2 else -1.72)*town.size(d))
    chodnik.append((x,y,0.,(2,1,3,2,1)[i%5]))
strollers('Na chodniku',61,[q for q in chodnik if q[1] < 20.],STROJE,.31,ground=lambda x,d,z: float(teren(x,d))+.065)
strollers('Na chodniku',62,[q for q in chodnik if q[1] >= 20.],STROJE,.26,ground=lambda x,d,z: float(teren(x,d))+.065)
strollers('Przystanek',63,[(*ZAUŁEK.at(s,-.98)[:2],0.,n) for s,n in ((4.,2),(5.2,1),(6.2,3),(7.4,2))],STROJE,.3,ground=lambda x,d,z: float(teren(x,d))+.055)


# --- Light -----------------------------------------------------------------------------------------------------------------------------------

group('26  •  Światło')
światła = []


def latarnia(p, x, d, h=1.12, watt=66.):
    """A lamp post with a lantern on top."""
    z, k = float(teren(x,d)), skala(d)
    p.vertical(x,d,z-.06,z+.15*k,.046*k,'Żelazo',.03*k,n=6)
    p.vertical(x,d,z+.15*k,z+h*k,.02*k,'Żelazo',n=5)
    lathe(p,x,d,[(z+h*k,.036*k),(z+(h+.13)*k,.064*k)],'Lampa',4,pi/4)
    lathe(p,x,d,[(z+(h+.13)*k,.08*k),(z+(h+.19)*k,.014*k)],'Żelazo',4,pi/4)
    if watt:
        światła.append(((x,d,z+(h-.09)*k),watt*k*k))


p = city_parts()
for a,r,o in ((-5,12.4,1.),(-5,12.4,-1.),(-5,17.95,1.),(-5,17.95,-1.),(-5,24.2,1.05),(-5,24.2,-1.05),(-22,17.95,.72),(12,12.4,.72),(12,17.95,-.72),(-40,12.4,-.72),(-40,17.95,.72),(30,12.4,-.72),(30,17.95,.72),(-59,17.95,-.72),(49,17.95,.72),
              (-59,5.3,.72),(49,5.3,-.72),(-5,34.,-2.1),(-5,39.95,1.1),(-5,39.95,-1.1),(-5,46.2,2.1),(-5,53.,-2.1),(-5,59.9,2.1),(-5,66.6,-2.1),(12,26.2,-.8),(12,33.,.8),(12,40.2,-.8),(12,47.5,.8),(12,55.,-.8),
              (-22,26.,-.8),(-22,34.,.8),(-40,28.,.8),(30,28.,-.8),(192,9.7,.86)):
    latarnia(p,*obok(a,r,o))
for a in (-31,39.5,112,-112):
    latarnia(p,*r_a(R1+.86,a+5.))
for a in (-13.5,21,61):
    latarnia(p,*r_a(R2+.98,a))
for a in (1.57,4.71):
    latarnia(p,FONTANNA[0]+4.44*sin(a),FONTANNA[1]-4.44*cos(a))
for d,s in ((2.,1),(7.2,-1),(13.,1),(19.,-1),(26.,1),(33.,-1),(40.,1)):
    k = town.size(d)
    latarnia(p,*ALEJA.at(s_d(d),s*2.0*k)[:2],1.35,54.)
for s in (4.6,13.4,22.):
    latarnia(p,*ZAUŁEK.at(s,.9)[:2],1.3,40.)
p.draw('Latarnie',0,0,0)
for (x,d,z),watt in światła:
    lamp('Latarnia',xyz(x,d,z),watt,.1,'ffc47c').visible_glossy = False


def reflektor(skąd, dokąd, watt, size=.3, tint='ffcf96'):
    lamp('Reflektor',xyz(*skąd),watt,size,tint,xyz(*dokąd)).visible_glossy = False


for a in (-.62,.62,2.5,3.8):              # the tower from below
    reflektor((2.45*sin(a),-2.45*cos(a),.12),(.2*sin(a),-.2*cos(a),5.2),42.,.35,'ffc060')
for (x,d),w in ((NADAWCZA,1.2),(PRAWY,.7),(LEWY,.7)):
    for u in ((-w,w) if w > 1. else (0.,)):
        X, D, _ = Układ(None,x,d,0.,-STACJA).punkt(u,-1.9)
        reflektor((X,D,.22),(X,D+1.,1.05),11.,.3)
for a in (.8,2.4,4.,5.5):                 # in the basin of the fountain
    lamp('Fontanna',xyz(FONTANNA[0]+1.8*sin(a),FONTANNA[1]-1.8*cos(a),float(teren(*FONTANNA))+.42),9.,.12,'d8ecff').visible_glossy = False

