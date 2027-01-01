"""Eindhoven. The Evoluon behind its pond, Strijp-S and the towers of the centre on the horizon.

The view looks east-north-east (bearing 60 degrees) over the Noord Brabantlaan. One unit is 6.2 metres. The
skyline from the Klokgebouw (bearing 50) to St Catherine's (108) is drawn together to fit the frame.

Known: two shells 77 metres across on twelve V-shaped columns of 8 metres round a glass hall, 48 windows in the
rim, a daylight dome of 8 metres, a concrete mast of 60 metres with clocks, aerials, lights and radar, a large
pond in front. Composed by eye: the curve of both shells, the places of pond, mast and boulevard, the paths, the
planting and the low glass pavilion, which stands in for the buildings at the foot. The tip of the mast stops at
59 metres to stay below the time.
"""
from bisect import bisect
from functools import lru_cache
from math import atan2, copysign, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

from hillside import aim_camera

pitch, distance, target = 10.7, 190., 4.25
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import frieze, lathe, rings, strollers
from hillside import TreeSpan, color, foliage, key, lighting, moments

plots = Plots()
lot = Random(1966)                        # the Evoluon opened in that year
M = 6.2                                   # metres in one unit
EX, ED = -2.35, 0.                        # the axis of the saucer
WS = -.32                                 # the terrace and the pavilion turn a little to the left
AS = -radians(42.)                        # from the axis to the middle of the pond

for name,tone,shade,rough,metal in (
        ('Schaal','f4f1e9','e2e2dc',.42,.08), ('Schaal warm','eee9de','dadad2',.44,.06), ('Naad','bec3c4','8e929b',.43,.25),
        ('Kom','b0a99e','938c81',.8,0.), ('Kom donker','a29b90','857e74',.82,0.), ('Kom licht','bdb6aa','a09889',.78,0.), ('Voeg','7c766d','645f57',.85,0.),
        ('Beton','cbc3b5','a89f91',.8,0.), ('Beton licht','e6e0d3','cbc4b5',.72,0.), ('Mast','b9aa95','988a76',.82,0.),
        ('Dakleer','8f8c89','74716f',.86,0.), ('Dakgrind','b7afa2','958d80',.92,0.), ('Sedum','8b9a58','66753f',.95,0.),
        ('Zink','a6adb2','838a90',.45,.4), ('Staal','59616a','42494f',.42,.5), ('Wit','f6f2e8','ddd8cb',.55,0.),
        ('Plint','8d8178','6f655d',.85,0.), ('Vlonder','a9875f','7d6041',.8,0.), ('Schutting','b8976d','8d6f4e',.88,0.)):
    surface(name,tone,rough,metal,(shade,(1.9,2.1,.8),.008))
for name,tone,shade in (('Baksteen rood','b0593f','84392a'), ('Baksteen bruin','96604a','6d4031'), ('Baksteen oranje','c47350','984f35'),
                        ('Baksteen geel','cfae7c','a98757')):
    city_bond(surface(name,tone,.8,texture=(shade,(1.6,1.8,2.2),.01)),course=.04)
for name,tone,shade in (('Pannen rood','c05f3e','8b3d29'), ('Pannen oranje','cf7449','a04f31'), ('Pannen bruin','8d5a46','643c2f'), ('Pannen grijs','6d6a6e','4e4c51')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.016)),course=.08)
for name,tone,shade,scale in (('Gras','88a34e','587a36',(.5,.6,1.3)), ('Gras licht','9db25a','72913d',(.7,.8,1.3)), ('Gras donker','6f8d45','4b6a31',(.6,.7,1.3)),
                              ('Asfalt','77757b','5c5a61',(1.4,1.5,1.7)), ('Fietspad','b4604c','8c4537',(1.6,1.7,1.9)), ('Halfverharding','dccaa6','b9a47e',(2.2,2.4,2.6)),
                              ('Tegels','c9beb0','a59a8c',(2.4,2.6,2.8)), ('Klinkers','a97f6b','86604f',(2.2,2.4,2.6))):
    surface(name,tone,.88,texture=(shade,scale,.01))
surface('Kozijn','f5f1e7',.6)
surface('Lijn','f1ecdf',.6)
surface('Haag','557630',.95,texture=('35522a',(9.,9.,9.),.05))
surface('Rood','c63a30',.45)
surface('Doek','f2e9d5',.7)
surface('Doek rood','c8503f',.7)
surface('Straal','e2eef2',.25,.1,glow=.35)
surface('Schuim','f7fbfa',.45,0.,glow=.4)
surface('Kunstgras','6d9a4c',.95,texture=('5a8440',(3.,3.,3.),.004))


def glas(name, tone, light, power, rough=.14, metal=.3, avond=.35):
    """Glass that mirrors the sky by day and lights up after dark. avond is the share of the light at sunset."""
    bs = surface(name,tone,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(light)
    for frame,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',power*lighting[m][-1]*dict(evening=avond,day=.1).get(m,1.),frame)


glas('Raam Evoluon','183440','ffbd72',2.8,.16,.18,.058)
glas('Raam verdieping','2c4b54','ffa552',1.73,.16,.23,.06)
glas('Koepel','83b0c1','fff0d2',1.1,.14,.35,.4)
glas('Hal','375367','ffc87c',1.3,.16,.3,.4)
glas('Koele lijn','b2c4c3','7eebff',2.46,.19,.31,.12)
glas('Amethist','7771ab','a892ff',3.17,.23,.15,.54)
glas('Maansteen','8cbacf','78edff',3.71,.23,.15,.54)
glas('Opaal','fff5cf','ffe29c',3.76,.23,.15,.57)
glas('Paviljoen','5d6b6e','ffcf8e',1.3,.14,.35,.35)
glas('Raam warm','5b5a5a','ffb45e',1.7,.2,.3,.4)
glas('Raam licht','73777a','ffd49a',1.5,.2,.3,.4)
glas('Raam donker','3b4850','ffc27a',.02,.14,.45,.2)
glas('Wijzerplaat','f3eee0','fff1cf',1.6,.5,0.,.25)
glas('Busraam','263745','ffcb8d',.633,avond=.24)
surface('Zonnepaneel','2c3a56',.2,.5)

nt = material('Fjord').node_tree          # calm water under a park sky
a, b = nt.nodes['Color Ramp'].color_ramp.elements
a.color, b.color = color('2f5f6b'), color('8fb0b9')
nt.nodes['Bump'].inputs['Distance'].default_value = .0035
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .1
nt.nodes['Principled BSDF'].inputs['Metallic'].default_value = .4


class Stuk(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. k is the size of one unit."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*k, sin(turn)*k, k
        self.C, self.S = getattr(into,'C',1.), getattr(into,'S',0.)
        self.C, self.S = self.C*cos(turn)-self.S*sin(turn), self.S*cos(turn)+self.C*sin(turn)

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def plek(self, u, v):
        """From these axes to those around them."""
        return self.at[0]+self.c*u-self.s*v, self.at[1]+self.s*u+self.c*v


class Weg:
    """A rounded polyline by arc length. Offsets are metres to the right of it."""
    def __init__(self, points):
        for _ in range(3):
            points = ([points[0]]+[(a+t*(u-a),b+t*(v-b)) for (a,b),(u,v) in zip(points,points[1:])
                                   for t in (.25,.75)]+[points[-1]])
        self.p, self.s = points, [0.]
        for (a,b),(u,v) in zip(points,points[1:]):
            self.s.append(self.s[-1]+hypot(u-a,v-b))
        self.length = self.s[-1]

    def at(self, s, u=0.):
        """The point (x, d) and the bearing at station s."""
        i = min(max(bisect(self.s,s)-1,0),len(self.p)-2)
        def heading(j):
            (a,b),(c,d) = self.p[max(0,j-1)],self.p[min(len(self.p)-1,j+1)]
            return atan2(d-b,c-a)
        (a,b),(c,d) = self.p[i],self.p[i+1]
        t = (s-self.s[i])/(self.s[i+1]-self.s[i])
        h0, h1 = heading(i),heading(i+1)
        h = h0+((h1-h0+pi)%tau-pi)*t
        return a+t*(c-a)+u*sin(h), b+t*(d-b)-u*cos(h), h

    @lru_cache(None)
    def near(self, x, d):
        """Signed offset and station of the nearest point."""
        best = 1e9, 0., 0.
        for i,((a,b),(u,v)) in enumerate(zip(self.p,self.p[1:])):
            n = self.s[i+1]-self.s[i]
            p, q = (u-a)/n, (v-b)/n
            t = min(n,max(0.,(x-a)*p+(d-b)*q))
            r = hypot(x-a-t*p,d-b-t*q)
            if r < best[0]:
                best = r, (x-a)*q-(d-b)*p, self.s[i]+t
        return (best[0] if best[1] > 0 else -best[0]), best[2]

    def cross(self, value, axis):
        """The station where x (axis 0) or d (axis 1) reaches value."""
        for i,(p,q) in enumerate(zip(self.p,self.p[1:])):
            if min(p[axis],q[axis]) <= value <= max(p[axis],q[axis]) and p[axis] != q[axis]:
                return self.s[i]+(self.s[i+1]-self.s[i])*(value-p[axis])/(q[axis]-p[axis])
        return 0. if abs(value-self.p[0][axis]) < abs(value-self.p[-1][axis]) else self.length


def stappen(a, b, step):
    n = max(1,round((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def strook(b, weg, stations, section, mat):
    """Sweep a cross-section of (offset, height) along a way, from left to right."""
    rows = [[(*weg.at(s,u)[:2],z) for u,z in section] for s in stations]
    for p,q in zip(rows,rows[1:]):
        for k in range(len(section)-1):
            b.face([p[k],p[k+1],q[k+1],q[k]],mat)


def krans(b, x, d, rows, m, n=48, start=0., stop=tau):
    """Rings round a centre from (radius, height) rows, listed from the outside in."""
    for (r,z),(q,w) in zip(rows,rows[1:]):
        for i in range(n):
            a, c = (start+(stop-start)*k/n for k in (i,i+1))
            b.face([(x+r*cos(a),d+r*sin(a),z),(x+r*cos(c),d+r*sin(c),z),(x+q*cos(c),d+q*sin(c),w),(x+q*cos(a),d+q*sin(a),w)],m)


breed = lambda d: 21.12*(distance+d)/distance


group('09  •  Wegen')
NBL = Weg([(x,-28.6+.38*x+.0035*x*x) for x in range(-46,51,12)])
TILBURG = Weg([(-26.,-52.),(-22.8,-41.6),(-21.4,-27.9),(-21.8,-6.1),(-18.6,14.6),(-17.3,20.2)])
BEUKEN = Weg([(-34.,27.),(-17.,24.8),(.3,21.),(21.2,14.8),(44.,8.)])
B = 2.75                                  # half the width of the Noord Brabantlaan
town = bd.City('Eindhoven',378,near=26.,far=106.,top=.42,level=.012,turn=-.3,shrink=.4,cell=(7.8,6.4),
               storey=.33,pitch=.25,haze=(.05,.5),start=12.,paint=72.)


def terrein(x, d):
    """Nearly level ground that slips under the town where that begins to recede."""
    return .009*sin(.31*x+.17*d)+.008*sin(.13*x-.37*d)-.026+town.base(max(d,26.))-.012-.05*(d > 26.)


grid_mesh('Continuous park',116,120,lambda i,j: xyz(-58.+i,-92.+j,terrein(-58.+i,-92.+j)),'Gras')
wegen, stoepen, lijnen = city_parts(), city_parts(), city_parts()
s0, s1 = NBL.cross(-23.,0), NBL.cross(29.,0)
halt = stappen(s0,s1,1.)
for u0,u1 in ((-1.62,-.42),(.42,1.62)):
    strook(wegen,NBL,halt,[(u0,.05),(u1,.05)],'Asfalt')
for s in (-1,1):
    u = sorted((s*1.98,s*2.4))
    strook(wegen,NBL,halt,[(u[0],.05),(u[1],.05)],'Fietspad')
    for lo,hi in ((1.62,1.7),(1.92,1.98),(2.4,2.72)):
        u = sorted((s*lo,s*hi))
        strook(stoepen,NBL,halt,[(u[0],-.06),(u[0],.085),(u[1],.085),(u[1],-.06)],'Tegels')
b = city_parts()
strook(b,NBL,halt,[(-.42,.05),(-.42,.09),(.42,.09),(.42,.05)],'Gras licht')
for s in (-1,1):
    u = sorted((s*1.7,s*1.92))
    strook(b,NBL,halt,[(u[0],.06),(u[1],.06)],'Gras licht')
b.draw('Forum meadow',0,0,0)
for u in (-1.57,-.47,.47,1.57):
    strook(lijnen,NBL,halt,[(u-.011,.058),(u+.011,.058)],'Lijn')
for s in stappen(s0,s1,1.2):
    for u in (-1.02,1.02):
        strook(lijnen,NBL,[s,s+.5],[(u-.013,.058),(u+.013,.058)],'Lijn')


def straat(weg, a, b, w, stoep=.34, m='Asfalt', fiets=0.):
    """A side street with pavements, a broken centre line and cycle tracks if fiets is their width."""
    halt = stappen(a,b,1.)
    strook(wegen,weg,halt,[(-w/2,.045),(w/2,.045)],m)
    for s in (-1,1):
        if fiets:
            u = sorted((s*(w/2+.12),s*(w/2+.12+fiets)))
            strook(wegen,weg,halt,[(u[0],.045),(u[1],.045)],'Fietspad')
        lo = w/2+(.12+fiets if fiets else 0.)
        u = sorted((s*lo,s*(lo+stoep)))
        strook(stoepen,weg,halt,[(u[0],-.06),(u[0],.08),(u[1],.08),(u[1],-.06)],'Tegels')
    if m == 'Asfalt':
        for s in stappen(a+.3,b-.6,1.):
            strook(lijnen,weg,[s,s+.45],[(-.012,.053),(.012,.053)],'Lijn')


def zebra(weg, s, u0, u1, l=.6, z=.062):
    """A crossing over a carriageway between the offsets u0 and u1."""
    n = round((u1-u0)/.16)
    for i in range(n):
        u = u0+(i+.25)*(u1-u0)/n
        strook(lijnen,weg,[s-l/2,s+l/2],[(u,z),(u+.5*(u1-u0)/n,z)],'Lijn')


straat(TILBURG,0.,TILBURG.length,1.3,.3,fiets=.36)
straat(BEUKEN,BEUKEN.cross(-28.,0),BEUKEN.cross(33.,0),2.3,.3,fiets=.34)
RONDO, RO = (-17.2,23.4), 2.6
krans(wegen,*RONDO,[(RO,.056),(1.5,.056)],'Asfalt',40)
krans(stoepen,*RONDO,[(1.5,.05),(1.5,.1),(1.3,.1)],'Tegels',32)
for x in (2.2,-13.5):
    s = NBL.cross(x,0)
    zebra(NBL,s,-1.6,-.44)
    zebra(NBL,s,.44,1.6)
wegen.draw('Road bed',0,0,0)
stoepen.draw('Paving',0,0,0)
lijnen.draw('Lijnen',0,0,0)


group('10  •  Evoluon')
def schaal(r, a, z):
    """Metres from the axis of the saucer, the angle and the height to (x, d, z)."""
    return EX+r/M*cos(a), ED+r/M*sin(a), z/M


b = city_parts()
N = 192
KOM = [(17.+21.2*s,7.+8.4*s**1.25) for s in (0.,.2,.45,.72,1.)]  # nearly a cone, a little hollow
for i in range(N):                        # the bowl of grey concrete plates
    a, c = tau*i/N, tau*(i+1)/N
    for (r,z),(q,w) in zip(KOM,KOM[1:]):
        b.face([schaal(r,a,z),schaal(r,c,z),schaal(q,c,w),schaal(q,a,w)],lot.choice(('Kom','Kom','Kom','Kom licht','Kom donker')))
    if sin(a) < .4:
        e = .09/27.
        for (r,z),(q,w) in zip(KOM,KOM[1:]):
            if i%2 == 0:
                b.face([schaal(r,a-e*27./r,z-.05),schaal(r,a+e*27./r,z-.05),schaal(q,a+e*27./q,w-.05),schaal(q,a-e*27./q,w-.05)],'Voeg')
for r,z in KOM[1:4]:
    krans(b,EX,ED,[((r-.1)/M,(z-.12)/M),((r+.12)/M,(z-.03)/M)],'Voeg',N)
RAND = [(37.3+1.2*cos(s),16.35+1.05*sin(s)) for s in (-.72,-.35,0.,.4,.85,1.35)]
RAND = [KOM[-1]]+RAND+[(36.6,17.4)]
for (r,z),(q,w) in zip(RAND,RAND[1:]):    # the smooth white rim
    for i in range(N):
        a, c = tau*i/N, tau*(i+1)/N
        b.face([schaal(r,a,z),schaal(r,c,z),schaal(q,c,w),schaal(q,a,w)],'Schaal')
RAMEN = 48
# Recess the band of windows behind splayed reveals. Two narrow
# strips of aluminium carry the light of the pond around the lip.
for r,z,m in ((38.43,16.11,'Naad'),(38.39,16.93,'Koele lijn')):
    krans(b,EX,ED,[(r/M,(z-.092)/M),((r+.144)/M,z/M),(r/M,(z+.104)/M)],m,N)
for i in range(RAMEN):                    # 48 windows between splayed white fins
    m, h = tau*(i+.5)/RAMEN, pi/RAMEN
    def p(r, w, z):
        return schaal(r,m+w,z)
    A, C = [p(31.4,s*h,21.) for s in (-1,1)], [p(36.6,s*h,17.4) for s in (-1,1)]
    T, P, O = [p(33.5,s*1.31/33.5,19.93) for s in (-1,1)], [p(33.5,s*1.31/33.5,17.6) for s in (-1,1)], [p(36.3,s*1.86/36.3,17.55) for s in (-1,1)]
    b.face([P[0],P[1],T[1],T[0]],'Raam verdieping' if i%5==1 else 'Raam Evoluon')
    for u in (-1.27,1.27):
        b.tube(p(33.56,u/33.5,17.59),p(33.56,u/33.5,19.93),.016,'Staal',n=5)
    b.tube(p(33.56,-1.31/33.5,19.52),p(33.56,1.31/33.5,19.52),.012,'Staal',n=5)
    b.face([O[0],O[1],P[1],P[0]],'Schaal warm')
    b.face([P[1],O[1],T[1]],'Schaal warm')
    b.face([P[0],T[0],O[0]],'Schaal warm')
    b.face([C[0],C[1],O[1],O[0]],'Schaal')
    b.face([O[1],C[1],A[1],T[1]],'Schaal')
    b.face([O[0],T[0],A[0],C[0]],'Schaal')
    b.face([T[0],T[1],A[1],A[0]],'Schaal')
for (r,z),(q,w) in zip(((31.4,21.),(31.9,21.1),(31.9,21.35),(31.2,21.4)),((31.9,21.1),(31.9,21.35),(31.2,21.4))):
    krans(b,EX,ED,[(r/M,z/M),(q/M,w/M)],'Naad',N)
for i in range(N):                        # the posts for the window cleaners
    a = tau*i/N
    b.tube(schaal(31.6,a,21.35),schaal(31.6,a,22.25),.011,'Zink',n=3)
BOL = (31.2**2+9.**2)/18.                 # the upper shell is a cap of a sphere, 9 metres high
KAP = [(r,21.4+9.-BOL+sqrt(BOL*BOL-r*r)) for r in (31.2,28.5,25.5,22.4,19.,15.4,11.8,8.,4.)]
for (r,z),(q,w) in zip(KAP,KAP[1:]):
    for i in range(N):
        a, c = tau*i/N, tau*(i+1)/N
        b.face([schaal(r,a,z),schaal(r,c,z),schaal(q,c,w),schaal(q,a,w)],lot.choice(('Schaal','Schaal','Schaal','Schaal warm')))
for i in range(RAMEN):
    a = tau*i/RAMEN
    for (r,z),(q,w) in zip(KAP,KAP[1:]):
        if i%2 == 0 or r > 16.:
            b.face([schaal(r,a-.07/r,z+.03),schaal(r,a+.07/r,z+.03),schaal(q,a+.07/q,w+.03),schaal(q,a-.07/q,w+.03)],'Naad')
for r,z in KAP[3:7:3]:
    krans(b,EX,ED,[((r+.08)/M,(z)/M+.005),((r-.08)/M,(z+.04)/M+.005)],'Naad',N)
DAG = KAP[-1][1]                          # the daylight dome
lathe(b,EX,ED,[(DAG/M-.02,4.3/M),((DAG+.6)/M,4.3/M),((DAG+.6)/M,4./M)],'Zink',36,caps=False)
glazen = [(4.*cos(s),DAG+.6+1.6*sin(s)) for s in (0.,.4,.8,1.2,1.56)]
for (r0,z0),(r1,z1) in zip(glazen,glazen[1:]):
    krans(b,EX,ED,[(r0/M,z0/M),(r1/M,z1/M)],'Koepel',28)
    for j in range(14):
        b.tube(schaal(r0+.02,tau*j/14,z0+.02),schaal(r1+.02,tau*j/14,z1+.02),.012,'Wit',n=4)
krans(b,EX,ED,[(4.37/M,(DAG+.25)/M),(4.37/M,(DAG+.49)/M)],'Koele lijn',36)

VLOER = .2                                # the terrace round the foot
GANG = .28                                # half the width of the glass passage over it
for k in range(12):                       # twelve V-shaped columns
    a = tau*(k+.5)/12+WS
    voet = schaal(14.6,a,1.2)
    for s in (-1,1):
        b.tube(voet[:2]+(VLOER,),schaal(18.2,a+s*.15,7.9),.085,'Beton licht',.115,6)
    q = Stuk(b,*voet[:2],VLOER,a)
    q.block(0,0,.05,.3,.36,.1,'Beton')
krans(b,EX,ED,[(18.6/M,7.4/M),(18.6/M,7.05/M),(16.4/M,6.9/M)][::-1],'Beton',72)
for i in range(72):                       # the glazed hall behind them
    a, c = tau*i/72, tau*(i+1)/72
    for lo,hi in ((1.3,4.1),(4.5,7.2)):
        b.face([schaal(12.6,a,lo),schaal(12.6,c,lo),schaal(12.6,c,hi),schaal(12.6,a,hi)],'Hal')
    b.tube(schaal(12.7,a,1.2),schaal(12.7,a,7.1),.017,'Wit',n=4)
for z0,z1,r in ((1.2,1.45,12.8),(4.05,4.5,13.4),(6.9,7.2,12.8)):
    krans(b,EX,ED,[(12.5/M,z0/M),(r/M,z0/M),(r/M,z1/M),(12.5/M,z1/M)][::-1],'Wit',72)
b.draw('Evoluon',0,0,0)
plots.reserve(EX,ED,11.4,11.4,WS,fixed=True)

b = city_parts()
P = Stuk(b,EX,ED,0.,WS)                   # the axes of the terrace
RT = 4.4
P.block(0,0,VLOER/2-.05,2*RT,2*RT,VLOER+.1,'Beton licht')
for i in range(8):
    for j in range(8):
        u, v = -RT+.08+(2*RT-.16)*(i+.5)/8, -RT+.08+(2*RT-.16)*(j+.5)/8
        e = (RT-.08)/8-.012
        P.face([(u-e,v-e,VLOER+.004),(u+e,v-e,VLOER+.004),(u+e,v+e,VLOER+.004),(u-e,v+e,VLOER+.004)],'Tegels')
for k in range(3):                        # steps on the sides of the lawn and of the pond
    P.block(-1.2,-RT-.09-.16*k,.075-.05*k,4.6,.18,.15-.0*k,'Beton licht')
for s in (-1,1):
    P.block(s*3.,-RT-.02,.26,2.4 if s > 0 else 0.6,.06,.14,'Wit')
for i in range(7):                        # tables of the cafe under parasols
    for v in (-3.75,-2.95):
        u = -3.6+1.05*i+(.5 if v < -3. else 0.)
        if GANG+.27 < abs(u) < 3.9:
            P.vertical(u,v,VLOER,VLOER+.42,.012,'Wit',n=4)
            P.vertical(u,v,VLOER+.33,VLOER+.43,.27,'Doek' if (i+(v < -3.))%2 else 'Doek rood',.03,n=8)
            P.vertical(u,v,VLOER+.1,VLOER+.125,.11,'Vlonder',n=8)
            for k in range(3):
                a = tau*k/3+i
                P.block(u+.19*cos(a),v+.19*sin(a),VLOER+.06,.07,.07,.12,'Staal')
b.draw('Evoluon • terras',0,0,0)


group('11  •  Vijver')
T = Stuk(city_parts(),EX,ED,0.,AS)        # u runs from the saucer to the pond
VX, VD = T.plek(10.9,0.)
VR = 5.5
grid_mesh('Vijver',84,18,lambda i,j: xyz(VX+(.01+VR*j/18)*cos(tau*i/84),VD-(.01+VR*j/18)*sin(tau*i/84),.03),'Fjord')
b = city_parts()
krans(b,VX,VD,[(VR+.2,-.05),(VR+.2,.09),(VR-.02,.09),(VR-.02,-.02)],'Beton licht',96)
b.draw('Vijver • rand',0,0,0)

def boog(b, x, d, z, a, reik, top, n=9, r=.016):
    """One stream of water that rises to top and falls at a distance reik in direction a."""
    def p(t):
        return x+reik*t*cos(a),d+reik*t*sin(a),z+4*top*t*(1-t)
    for j in range(n):
        b.tube(p(j/n),p((j+.96)/n),r*(1.+.5*j/n),'Straal' if j%3 else 'Schuim',n=4)


def fontein(b, x, d, h, stralen, reik):
    """A plume in the middle and a ring of lower streams."""
    druppels = Random(round(97*x))
    for k in range(7):
        a = tau*k/7
        boog(b,x,d,.04,a,.16+.05*(k%2),h*(.86+.07*(k%3)),12,.02)
    for k in range(stralen):
        a = tau*k/stralen+.2
        boog(b,x,d,.04,a,reik,.42*h)
        for _ in range(6):
            r = reik*druppels.uniform(.93,1.12)
            e = a+druppels.uniform(-.12,.12)
            b.vertical(x+r*cos(e),d+r*sin(e),.02,.02+druppels.uniform(.03,.1),.03,'Schuim',.008,n=4)
    krans(b,x,d,[(.34,.034),(.02,.05)],'Schuim',14)


b = city_parts()
FONTEINEN = [T.plek(11.2,.1),T.plek(13.2,2.2),T.plek(9.,-2.3)]
fontein(b,*FONTEINEN[0],1.7,14,1.35)
for x,d in FONTEINEN[1:]:
    fontein(b,x,d,.95,9,.7)
b.draw('Vijver • fonteinen',0,0,0)


def lichtkunst():
    """A floating light installation inspired by the hexagons inside the dome."""
    b=city_parts()
    for j,(a0,n) in enumerate(((-2.93,8),(-1.89,10),(-.66,6))):
        for k in range(n):
            a=a0+.128*k
            r=4.56+.27*sin(1.16*k+j)
            x,d=VX+r*cos(a),VD+r*sin(a)
            h=.109+.136*(.5+.5*sin(1.13*k+1.51*j))
            m=('Amethist','Maansteen','Opaal','Maansteen')[(k//2+j)%4]
            # The small dark hexagon centres leave a visible ring of
            # light even on the nearest and most foreshortened modules.
            lathe(b,x,d,[(.012,.109),(h-.043,.233)],'Wit',6,a)
            lathe(b,x,d,[(h-.043,.237),(h,.237),(h+.021,.201)],m,6,a)
            lathe(b,x,d,[(h+.016,.136),(h+.03,.106)],'Zonnepaneel',6,a)
            if k%3 == 0:
                krans(b,x,d,[(.367,.036),(.341,.039)],'Schuim',14,a+.6,a+2.71)
            if k%3==1:
                lamp('Lichtkunst',xyz(x,d,h+.07),.88,.162,
                     {'Amethist':'9380fb','Maansteen':'6ac9ff','Opaal':'ffcb71'}[m])
    b.draw('Vijver • lichtkunst',0,0,0)


lichtkunst()

group('12  •  Mast')
b = city_parts()
MX, MD = 7.3,3.6
q = Stuk(b,MX,MD,0.,WS,1/M)               # in metres
q.block(0,0,.3,8.4,8.4,.9,'Beton licht')
q.block(0,0,1.1,5.4,5.4,.9,'Beton')
frieze(q,0,0,[(1.5,3.4,3.4),(50.,3.4,3.4)],'Mast')  # one section all the way up, as a sliding mould leaves it
for z in stappen(5.4,38.,4.):
    q.block(0,0,z,3.44,3.44,.1,'Voeg')
for i in range(8):
    q.block(0,-1.71,7.4+4.*i,.45,.06,1.4,'Voeg')
q.block(0,0,42.6,4.7,4.7,5.2,'Staal')     # a clock on every side
for z in (39.85,45.35):
    q.block(0,0,z,5.1,5.1,.3,'Wit')
for a in (0.,-pi/2,pi/2,pi):
    k = Stuk(q,0,0,42.6,a)
    k.face([(2.1*cos(t),-2.38,2.1*sin(t)) for t in (tau*i/24 for i in range(24))],'Wijzerplaat')
    for i in range(12):
        t = tau*i/12
        k.block(1.75*cos(t),-2.41,1.75*sin(t),.22,.04,.22,'Staal')
    k.block(0,-2.43,.6,.24,.05,1.4,'Staal')
    k.block(.5,-2.43,0.,1.1,.05,.24,'Staal')
q.block(0,0,50.,6.2,6.2,.45,'Beton licht')  # the gallery with the lights
for s_ in (-1,1):
    for z in (50.75,51.3):
        q.block(3.*s_,0,z,.09,6.1,.09,'Staal')
        q.block(0,3.*s_,z,6.1,.09,.09,'Staal')
    for t in (-1,1):
        q.block(3.*s_,3.*t,50.75,.12,.12,1.2,'Staal')
        q.block(1.5*t,3.3*s_,50.1,1.1,.5,.9,'Wijzerplaat')
        q.block(3.3*s_,1.5*t,50.1,.5,1.1,.9,'Wijzerplaat')
    for z,r in ((34.6,2.5),(30.2,2.5)):   # aerials on brackets
        q.block(r*s_,0,z,.35,.8,2.8,'Wit')
        q.block(0,r*s_,z,.8,.35,2.8,'Wit')
        q.block(2.*s_,0,z,.9,.2,.2,'Staal')
        q.block(0,2.*s_,z,.2,.9,.2,'Staal')
lathe(q,0,0,[(50.2,1.5),(52.6,1.3),(53.,.7),(53.9,.6)],'Zink',10)
k = Stuk(q,0,0,54.3,.35)                  # the radar and the pole of the television aerial
k.block(0,0,0,6.6,.55,.85,'Wit')
k.block(0,-.32,0,6.2,.1,.5,'Zink')
q.tube((0,0,54.6),(0,0,59.2),.17,'Staal',.09,5)
for z,l,t in ((56.,1.5,0),(57.1,1.2,1),(58.2,.9,0)):
    q.tube((-l*(1-t),-l*t,z),(l*(1-t),l*t,z),.08,'Staal',n=4)
b.draw('Evoluon • mast',0,0,0)
plots.reserve(MX,MD,1.6,1.6,WS,fixed=True)


def wanden(q, w, l, alle=False):
    """The walls of a w x l house that the viewer can see: a frame with its origin at the left end, and the length."""
    p = (-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)
    for i in range(4):
        a, c = p[i],p[(i+1)%4]
        f = Stuk(q,*a,0.,i*pi/2)
        if alle or f.C > -.2:             # its normal is (S, -C)
            yield f, hypot(c[0]-a[0],c[1]-a[1])


group('13  •  Paviljoen')
b = city_parts()
RU, RV, RW, RL, RH = -1.5, -7.9, 7.6, 2.5, .86  # one long glass room, and tables in front of it
q = Stuk(b,*P.plek(RU,RV),0.,WS)
q.block(0,0,.04,RW-.1,RL-.1,.16,'Beton')
q.block(0,0,RH/2+.03,RW-.5,RL-.5,RH-.1,'Paviljoen')
q.block(0,0,RH+.02,RW,RL,.16,'Wit')
q.block(0,0,RH+.105,RW-.2,RL-.2,.02,'Dakgrind')
for f,L in wanden(q,RW-.5,RL-.5):
    n = round(L/.36)
    for i in range(n+1):
        f.block(L*i/n,-.012,RH/2,.03,.04,RH-.05,'Wit')
    f.block(L/2,-.012,.55,L,.03,.03,'Wit')
for i in range(9):
    for s in (-1,1):
        q.vertical((i-4)*(RW-.24)/8,s*(RL/2-.12),0.,RH,.032,'Wit',n=6)
for i in range(4):                        # roof lights, a green roof and solar panels
    for j in range(2):
        u, v = -.9+.75*i, -.48+.95*j
        q.block(u,v,RH+.16,.46,.46,.12,'Wit')
        q.block(u,v,RH+.225,.38,.38,.02,'Raam licht')
q.face([(-3.6,-1.05,RH+.12),(-1.35,-1.05,RH+.12),(-1.35,1.05,RH+.12),(-3.6,1.05,RH+.12)],'Sedum')
for i in range(3):
    for j in range(3):
        u, v = 2.15+.62*i, -.72+.78*j
        q.add([(u-.27,v-.3,RH+.13),(u+.27,v-.3,RH+.13),(u+.27,v+.22,RH+.27),(u-.27,v+.22,RH+.27)],[(0,1,2,3)],'Zonnepaneel')
HU, HL_ = 5.6, 2.1                        # the tables outside
q.block(.6,-RL/2-HL_/2,0.,HU,HL_,.1,'Beton licht')
for i in range(6):
    for j in range(2):
        u, v = .6-HU/2+HU*(i+.5)/6, -RL/2-HL_+HL_*(j+.5)/2
        q.face([(u-.455,v-.514,.054),(u+.455,v-.514,.054),(u+.455,v+.514,.054),(u-.455,v+.514,.054)],'Tegels')
for u,w in ((-.95,2.3),(2.15,2.3)):
    q.block(u,-RL/2-HL_+.1,.13,w,.13,.17,'Haag')
for i,(u,v) in enumerate(((-1.7,-.75),(-.8,-1.35),(.1,-.7),(1.1,-1.4),(2.,-.75),(2.8,-1.35))):
    v -= RL/2
    q.vertical(u,v,.05,.47,.012,'Wit',n=4)
    q.vertical(u,v,.38,.48,.27,'Doek' if i%2 else 'Doek rood',.03,n=8)
    q.vertical(u,v,.15,.175,.11,'Vlonder',n=8)
    for k in range(3):
        a = tau*k/3+i
        q.block(u+.19*cos(a),v+.19*sin(a),.11,.07,.07,.12,'Staal')
g = Stuk(b,EX,ED,0.,WS)                   # the passage to the hall between the columns
G0, G1 = RV+RL/2-.25, -2.
g.block(0,(G0-RT)/2,.08,2*GANG+.08,-RT-G0,.24,'Beton licht')
g.block(0,(G0+G1)/2,.725,2*GANG+.1,G1-G0,.05,'Wit')
for s in (-1,1):
    lo, hi = (G0,G1) if s > 0 else (G1,G0)
    g.face([(s*GANG,lo,VLOER),(s*GANG,hi,VLOER),(s*GANG,hi,.7),(s*GANG,lo,.7)],'Paviljoen')
    for i in range(13):
        g.block(s*(GANG+.012),G0+(G1-G0)*(i+.5)/13,(VLOER+.7)/2,.04,.03,.5,'Wit')
b.draw('Evoluon • paviljoen',0,0,0)
plots.reserve(*P.plek(RU,RV),RW+.5,RL+.5,WS,fixed=True)
plots.reserve(*P.plek(RU+.6,RV-RL/2-HL_/2),HU+.4,HL_+.4,WS,fixed=True)


group('14  •  Park')
paden = city_parts()


def vijverpad(r, a0, a1, w, z=.014, m='Halfverharding'):
    krans(paden,VX,VD,[(r+w/2,z),(r-w/2,z)],m,max(6,round(abs(a1-a0)*r/.7)),a0,a1)


def pad(punten, w=.36, z=.016, m='Halfverharding'):
    weg = Weg(punten)
    strook(paden,weg,stappen(0.,weg.length,.7),[(-w/2,z),(w/2,z)],m)
    return weg


om = lambda r,a: (VX+r*cos(a),VD+r*sin(a))
RING = VR+4.4                             # the outer walk
vijverpad(VR+1.05,-3.1,2.25,.62)          # the walk along the water, up to the terrace
vijverpad(RING,-2.5,.9,.42,.013)
rand = lambda x: (x,NBL.at(NBL.cross(x,0),-2.6)[1])
PADEN = [pad([om(VR+1.2,-2.9),(-2.1,-12.9),(-6.,-15.),(-11.5,-16.2),(-17.,-19.4),rand(-19.)],.46),
         pad([om(RING,-2.5),(-3.2,-14.2)],.4),
         pad([om(VR+1.2,-1.05),om(VR+2.8,-1.1),om(RING+.1,-1.)],.4),
         pad([om(RING,-1.),om(RING+2.6,-1.1),rand(12.6)],.4),
         pad([om(VR+1.2,.15),om(VR+3.,.05),om(RING+.1,.15),om(RING+5.,.1)],.4),
         pad([om(VR+1.2,1.5),(MX+.9,MD-.4),(MX+3.6,MD+2.6),(MX+6.2,MD+6.6),(MX+7.6,MD+11.2)],.4),
         pad([(MX-.6,MD+.6),(3.2,8.),(3.6,12.6),(4.2,17.6)],.4),
         pad([rand(2.2),(2.,-20.6),om(RING,-2.05)],.4)]
paden.draw('Gravel',0,0,0)


b = city_parts()
for name,tone,shade in (('Tulp rood','d0372f','a32a26'), ('Tulp geel','f1c844','d3a233'), ('Tulp roze','e58fa3','c56f86'), ('Tulp wit','f6f1e4','dcd3c0'), ('Tulp oranje','ea8a3c','c96d2b')):
    surface(name,tone,.8,texture=(shade,(9.,9.,9.),.01))


def perk(x, d, w, l, turn, tinten):
    """A bed of tulips in drifts of one colour, with their leaves between them."""
    q, n = Stuk(b,x,d,0.,turn), round(46*w*l)
    for i in range(n):
        a, t = i*2.399, sqrt((i+.5)/n)
        u, v = w/2*t*cos(a), l/2*t*sin(a)
        k = lot.uniform(.055,.085)
        m = 'Haag' if lot.random() < .22 else tinten[min(len(tinten)-1,int(len(tinten)*(u/w+.5+lot.uniform(-.06,.06))) % len(tinten))]
        lathe(q,u,v,[(0.,.7*k),(.05,1.1*k),(.075+.5*k,.5*k)],m,5,a)
    plots.reserve(x,d,w,l,turn,fixed=True)


def bank(x, d, turn):
    q = Stuk(b,x,d,.014,turn)
    q.block(0,0,.075,.42,.11,.018,'timber')
    q.block(0,.06,.135,.42,.018,.075,'timber')
    for s in (-1,1):
        q.block(.16*s,.01,.035,.02,.1,.07,'Staal')


BED = VR+2.72                             # halfway between the two walks
for r_,a,w,l,m in ((BED,-1.72,2.5,.95,('Tulp rood','Tulp oranje')),(BED,-1.36,2.2,.95,('Tulp geel','Tulp wit')),(BED,-.68,2.3,1.,('Tulp roze','Tulp wit')),
                   (BED,-2.32,2.1,.9,('Tulp wit','Tulp geel')),(RING+1.3,-1.78,2.6,1.05,('Tulp geel','Tulp oranje','Tulp rood')),(RING+1.3,-1.5,2.4,1.05,('Tulp roze','Tulp rood'))):
    perk(*om(r_,a),w,l,a+pi/2,m)
for x,d,w,l,t,m in ((-8.9,-13.9,2.3,.8,-.2,('Tulp rood','Tulp geel')),(-12.4,-14.,2.,.8,-.1,('Tulp oranje','Tulp geel')),(8.9,8.8,1.8,.8,.5,('Tulp wit','Tulp roze'))):
    perk(x,d,w,l,t,m)
for a in stappen(-2.7,1.4,.32):
    bank(*om(VR+1.62,a),a-pi/2)
for a in stappen(-2.4,.8,.5):
    bank(*om(RING-.36,a),a+pi/2)
b.draw('Bloemperken',0,0,0)


def fiets(b, x, d, h, z=.02, k=1.):
    """A parked bicycle."""
    q = Stuk(b,x,d,z,h,k)
    for u in (-.088,.088):
        q.tube((u,-.006,.056),(u,.006,.056),.056,'iron',n=8)
    m = lot.choice(('2f3a4c','1f2023','7a2f2b','3d6a72','c9c4b8','1f2023'))
    for p,e in (((-.088,0,.056),(-.04,0,.15)),((-.04,0,.12),(.055,0,.14)),((-.02,0,.05),(.05,0,.13)),((.088,0,.056),(.055,0,.19)),((.05,-.045,.19),(.05,.045,.19))):
        q.tube(p,e,.008,m,n=3)
    q.block(-.045,0,.158,.05,.03,.016,'iron')


b = city_parts()                          # bicycles at the door
F = Stuk(b,*P.plek(-3.6,-5.5),0.,WS)
F.face([(-2.4,-.75,.015),(1.1,-.75,.015),(1.1,.75,.015),(-2.4,.75,.015)],'Klinkers')
for i in range(22):
    for v in (-.42,.34):
        if lot.random() < .86:
            fiets(b,*F.plek(-2.25+.15*i,v),WS+pi/2+lot.uniform(-.08,.08))
b.draw('Fietsenstalling',0,0,0)
plots.reserve(*F.plek(-.65,0.),3.8,1.8,WS,fixed=True)

b = city_parts()                          # swans and ducks
for i in range(13):
    a, r_ = lot.uniform(-2.9,.6), VR*lot.uniform(.62,.93)
    x, d = om(r_,a)
    if any(hypot(x-u,d-v) < 1.5 for u,v in FONTEINEN):
        continue
    q = Stuk(b,x,d,.03,lot.uniform(0.,tau),1. if i%3 else .62)
    m = 'Schuim' if i%3 else '5b4a38'
    rings(q,[[(o+l*cos(tau*j/8),w*sin(tau*j/8),z) for j in range(8)] for o,l,w,z in ((0,.1,.05,0.),(0,.13,.07,.045),(-.02,.1,.05,.09),(-.05,.03,.02,.11))],m)
    q.tube((.1,0,.05),(.12,0,.17),.017,m,.013,5)
    q.tube((.11,0,.17),(.16,0,.16),.018,m,.006,5)
b.draw('Zwanen',0,0,0)


group('15  •  Buurt aan de Noord Brabantlaan')
def ruit(share=.3):
    return lot.choice(('Raam warm','Raam licht')*3+('curtain',)) if lot.random() < share else lot.choice(('Raam donker','Raam donker','smoke'))


def raam(f, u, z, w, h, kozijn='Kozijn', glas_=None, share=.3, out=.012, stijl=True):
    """A window on a wall frame. The dark strip under the lintel stands for the reveal."""
    def vlak(a, c, lo, hi, o, m):
        f.face([(a,-o,lo),(c,-o,lo),(c,-o,hi),(a,-o,hi)],m)
    e = .022
    vlak(u-w/2-e,u+w/2+e,z-e,z+h+e,out,kozijn)
    vlak(u-w/2,u+w/2,z,z+h,out+.006,glas_ or ruit(share))
    vlak(u-w/2,u+w/2,z+.9*h,z+h,out+.009,'reveal')
    if stijl:
        vlak(u-.012,u+.012,z,z+.9*h,out+.011,kozijn)


HW, HL, HH, HT = .94, 1.42, 1.04, 1.68    # a terraced house: width, depth, height of the eaves and the ridge
DEUREN = ('2f4a3c','7a2f2b','2f4560','d9c9a4','4c4c50','8a5a34','f1ece0','3d6a72')


def rij(b, x, d, turn, n, steen, pan, voor):
    """A terrace of n houses. The viewer sees the street side, or the garden side if voor is false."""
    q = Stuk(b,x,d,0.,turn)
    L, e, goot = n*HW, .09, HH-.07
    q.block(0,0,goot/2-.06,L,HL,goot+.12,steen)
    q.block(0,0,.0,L+.03,HL+.03,.14,'Plint')
    r = L/2+.012                              # a wider verge would shade the whole gable in the low sun
    nok = [(-r,0,HT),(r,0,HT)]
    voet = [(-r,-HL/2-e,goot),(r,-HL/2-e,goot),(r,HL/2+e,goot),(-r,HL/2+e,goot)]
    q.add(voet+nok,[(0,1,5,4),(2,3,4,5)],pan)
    # Close the shaded eaves without laying an upside-down face over
    # the entire top of the wall. Both gables meet the same roof pitch.
    edge = HL/2+e
    for s in (-1,1):
        q.face([(-r,s*edge,goot),(r,s*edge,goot),(r,s*HL/2,goot),(-r,s*HL/2,goot)][::s],pan)
        q.face([(s*L/2,-edge*s,goot),(s*L/2,edge*s,goot),(s*L/2,0,HT)],steen)
        for t in (-1,1):
            q.face([(s*r,edge*t,goot-.038),(s*r,0,HT-.038),
                    (s*r,0,HT),(s*r,edge*t,goot)][::(-s*t)],'Wit')
        f = Stuk(q,s*L/2,-HL/2*s,0.,s*pi/2)
        if f.C > -.2:
            raam(f,.42*HL,.72,.2,.24)
            if lot.random() < .6:
                raam(f,.7*HL,.22,.2,.26)
        q.block(0,s*(HL/2+e),goot+.012,L+.04,.045,.045,'Wit')
    q.block(0,0,HT,L+.03,.09,.04,pan)

    def helling(u, t, o):
        """A point on the slope that faces the viewer, t from the gutter to the ridge."""
        return u,-(HL/2+e)*(1-t)-.6*o,goot+(HT-goot)*t+.8*o

    def op_dak(u, w, t0, t1, o, m):
        q.face([helling(u-w/2,t0,o),helling(u+w/2,t0,o),helling(u+w/2,t1,o),helling(u-w/2,t1,o)],m)
    f = Stuk(q,-L/2,-HL/2,0.)
    for i in range(n):
        u, k = i*HW, -1 if i%2 else 1       # the doors of neighbours are paired
        m = u+HW/2
        if voor:
            deur = lot.choice(DEUREN)
            f.face([(m-k*.28-.085,-.014,.06),(m-k*.28+.085,-.014,.06),(m-k*.28+.085,-.014,.43),(m-k*.28-.085,-.014,.43)],deur)
            raam(f,m+k*.13,.15,.44,.31,share=.42)
            f.block(m,-.07,.5,.84,.14,.03,'Wit')
        else:
            raam(f,m+k*.16,.07,.4,.38,share=.42)
            raam(f,m-k*.27,.2,.18,.22)
            if lot.random() < .3:
                f.block(m+k*.14,-.27,.24,.56,.54,.5,lot.choice((steen,'Wit')))
                f.block(m+k*.14,-.27,.5,.6,.58,.03,'Dakleer')
                g = Stuk(f,m+k*.14-.28,-.54,0.)
                raam(g,.28,.06,.42,.36,share=.5)
        raam(f,m-.22,.63,.24,.25)
        raam(f,m+.22,.63,.26,.25)
        r = lot.random()
        if r < .34:                         # the box dormer of a Dutch attic
            v0, z0 = helling(m-L/2,.24,0.)[1:]
            q.block(m-L/2,v0+.26,z0+.15,.56,.52,.3,'Wit')
            q.block(m-L/2,v0+.24,z0+.31,.62,.58,.03,'Dakleer')
            raam(Stuk(q,m-L/2-.28,v0,z0),.28,.05,.46,.17,share=.35)
        elif r < .66:
            op_dak(m-L/2,.7,.2,.84,.02,'Zonnepaneel')
            for t in (.41,.62):
                op_dak(m-L/2,.7,t,t+.012,.026,'Zink')
        elif r < .86:
            op_dak(m-L/2-.05,.18,.46,.68,.018,'Raam donker')
        if i%2 == 0:
            q.block(i*HW-L/2+.02*(i == 0),.02,HT+.1,.15,.24,.34,steen)
            q.block(i*HW-L/2+.02*(i == 0),.02,HT+.28,.18,.28,.03,'Beton')
    plots.reserve(x,d,L+.3,HL+.3,turn,fixed=True)


NX, ND, NH = NBL.at(NBL.cross(.4,0))
buurt = city_parts()
Q = Stuk(buurt,NX,ND,0.,NH)               # u along the boulevard, v towards it: the houses stand at negative v
Vb = -7.7                                 # the street along the green
bestrating, gras, grind = city_parts(), city_parts(), city_parts()
lijnen, wegen, stoepen = city_parts(), city_parts(), city_parts()
GROENWEG = Weg([Q.plek(-27.,Vb+.6),Q.plek(-10.,Vb),Q.plek(8.,Vb),Q.plek(27.,Vb+1.)])
straat(GROENWEG,0.,GROENWEG.length,.95,.26,'Klinkers')
DWARS = [Weg([Q.plek(-29.,v),Q.plek(0.,v),Q.plek(29.,v)]) for v in (-19.6,-31.8)]
for weg in DWARS:
    straat(weg,0.,weg.length,.9,.22,'Klinkers')
STRATEN, S0 = [], 9.4                     # distance between the streets
for k in range(-2,3):
    u = -2.6+S0*k
    top = -GROENWEG.near(*Q.plek(u,Vb))[0]
    weg = Weg([Q.plek(u,Vb),Q.plek(u,-20.),Q.plek(u,-46.)])
    for a,c in ((.735-top,11.23),(12.57,23.43),(24.77,weg.length)):
        straat(weg,a,c,.95,.26,'Klinkers')
    STRATEN.append((u,weg))

wegen.draw('Road bed',0,0,0)
stoepen.draw('Paving',0,0,0)

BOMEN = []                                # small trees for the gardens and streets: (x, d, height)
LAKIER = ('b23a33','e9e6df','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce','7f8e9c','d9b23c')
ruch = Random(9)


def auto(b, x, d, h, kleur=None, k=.72, z=.055):
    """A simple car: two lofted shells, lamps and dark wheels."""
    q, kleur = Stuk(b,x,d,z,h,k), kleur or ruch.choice(LAKIER)
    def bak(rows, m):
        rings(q,[[(o+a*l,c*w,t) for a,c in ((-1,-.8),(-.92,-1),(.9,-1),(1,-.75),(1,.75),(.9,1),(-.92,1),(-1,.8))]
                 for o,l,w,t in rows],m)
    bak([(0,.49,.195,.05),(0,.5,.2,.13),(-.01,.47,.19,.19)],kleur)
    bak([(-.05,.34,.175,.19),(-.07,.23,.145,.31)],'cool')
    q.block(-.07,0,.318,.46,.28,.016,kleur)
    for s in (-1,1):
        for v in (-.13,.13):
            q.block(.495*s,v,.125,.02,.07,.045,'opal' if s > 0 else 'b43020')
        for u in (-.31,.31):
            q.block(u,.185*s,.06,.17,.05,.12,'iron')


def heg(q, u0, v0, u1, v1, w=.11, h=.16):
    """A clipped hedge in short uneven lengths."""
    L = hypot(u1-u0,v1-v0)
    p, n = Stuk(q,u0,v0,0.,atan2(v1-v0,u1-u0)), max(1,round(L/.4))
    for i in range(n):
        p.block(L*(i+.5)/n,lot.uniform(-.012,.012),.45*h,L/n+.02,w*lot.uniform(.86,1.12),h*lot.uniform(1.,1.25),'Haag')


def tuinen(u, v0, n, s, diep=1.66):
    """The back gardens of a row, on the side s of its axis."""
    for i in range(n):
        v = v0-(i+.5)*HW
        a, c = u+s*(HL/2+.02), u+s*(HL/2+diep)
        def g(x0, x1, y0, y1, z, m, into=gras):
            p = [Q.plek(x_,y_) for x_,y_ in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
            into.face([(*r,z) for r in (p if x1 > x0 else p[::-1])],m)
        g(a,a+s*.5,v-.45,v+.45,.018,'Tegels',bestrating)
        g(a+s*.5,c,v-.45,v+.45,.012,lot.choice(('Gras licht','Gras licht','Gras licht','Tegels')))
        if lot.random() < .45:
            heg(Q,a,v-HW/2,c-s*.04,v-HW/2,.09,.13)
        else:
            Q.block((a+c)/2,v-HW/2,.075,abs(c-a)-.02,.02,.15,'Schutting')
        Q.block(c,v,.075,.02,HW,.15,'Schutting')
        t = lot.choice((-1,1))
        if lot.random() < .7:
            Q.block(c-s*.22,v+t*.24,.15,.36,.38,.32,lot.choice(('Schutting','Schutting','Baksteen oranje','Wit')))
            Q.block(c-s*.22,v+t*.24,.325,.42,.44,.03,lot.choice(('Sedum','Dakgrind','Dakgrind')))
        r = lot.random()
        if r < .16:                         # a trampoline
            Q.vertical(a+s*.86,v-t*.12,.1,.12,.2,'Staal',n=12)
            for w in range(4):
                Q.vertical(a+s*.86+.19*cos(w*tau/4),v-t*.12+.19*sin(w*tau/4),0.,.24,.01,'Staal',n=3)
        elif r < .4:                        # a parasol over the table
            kleur = lot.choice(('f3ead6','c63a30','e0b64c','4f7f92'))
            Q.vertical(a+s*.32,v+t*.16,0.,.36,.01,'Wit',n=4)
            Q.vertical(a+s*.32,v+t*.16,.3,.38,.2,kleur,.02,n=8)
            Q.block(a+s*.32,v+t*.16,.12,.2,.2,.02,'Vlonder')
        elif r < .82:
            BOMEN.append((*Q.plek(a+s*lot.uniform(.75,1.1),v-t*.2),lot.uniform(.62,1.1)))


def voortuinen(u, v0, n, s, diep=.62):
    for i in range(n):
        v = v0-(i+.5)*HW
        a, c = u+s*HL/2, u+s*(HL/2+diep)
        heg(Q,c,v-.45,c,v+.18)
        if lot.random() < .5:
            heg(Q,a+s*.1,v-.46,c,v-.46,.08,.12)
        if lot.random() < .22:
            BOMEN.append((*Q.plek(a+s*.36,v),lot.uniform(.45,.75)))


STENEN = (('Baksteen rood','Pannen oranje'),('Baksteen oranje','Pannen rood'),('Baksteen bruin','Pannen grijs'),('Baksteen geel','Pannen bruin'),
          ('Baksteen rood','Pannen grijs'),('Baksteen bruin','Pannen rood'))
AFSTAND = .48+.26+.62+HL/2                # from the middle of the street to the middle of the houses
for k,(us,_) in enumerate(STRATEN):
    for s in (-1,1):                      # the row on the right of the street shows its front
        u = us+s*AFSTAND
        for j,(v0,n) in enumerate(((Vb-1.35,10),(-20.9,10),(-33.1,10))):
            x, d = Q.plek(u,v0-n*HW/2)
            if abs(x) > breed(d)+7. or d < -69.:
                continue
            steen, pan = STENEN[(2*k+j+(s > 0)*3)%6]
            rij(buurt,x,d,NH-pi/2,n,steen,pan,s > 0)
            voortuinen(u,v0,n,-s)
            tuinen(u,v0,n,s)
    for j in range(34):                   # cars along the kerbs
        for s in (-1,1):
            if ruch.random() < .5 and abs(j-11.6) > 1.4 and abs(j-23.9) > 1.4 and Q.plek(us,Vb-1.4-.98*j)[1] > -64.:
                auto(buurt,*Q.plek(us+s*.33,Vb-1.4-.98*j),NH+s*pi/2,k=.66)
    for j in range(10):
        BOMEN.append((*Q.plek(us+(.62 if j%2 else -.62),Vb-2.2-3.9*j),lot.uniform(1.2,1.6)))
for i,(x,d,n) in enumerate(((-27.4,2.,9),(-31.8,2.4,9),(-27.6,13.6,9),(-32.,13.6,9),(-28.,-10.,9))):
    steen, pan = STENEN[(i+2)%6]
    rij(buurt,x,d,atan2(1.,-.12)-pi,n,steen,pan,i%2 == 0)
buurt.draw('Buurt',0,0,0)
gras.draw('Sunlit hillside',0,0,0)
bestrating.draw('Tuintegels',0,0,0)

# The green between the houses and the boulevard.
groen = Weg([Q.plek(-25.,-5.),Q.plek(-14.,-4.4),Q.plek(-5.,-5.5),Q.plek(4.,-4.5),Q.plek(13.,-5.4),Q.plek(25.,-4.4)])
strook(grind,groen,stappen(0.,groen.length,.7),[(-.17,.014),(.17,.014)],'Halfverharding')
for u in (-12.,-2.6,6.8,16.2):
    weg = Weg([Q.plek(u,Vb+.8),Q.plek(u+.3,-5.),Q.plek(u,-2.75)])
    strook(grind,weg,stappen(0.,weg.length,.7),[(-.15,.016),(.15,.016)],'Halfverharding')
speel = city_parts()
S = Stuk(speel,*Q.plek(2.2,-6.),0.,NH)    # a small playground
grind.face([(*S.plek(1.25*cos(tau*i/24),.72*sin(tau*i/24)),.02) for i in range(24)],'Fietspad')
for x in (-.7,-.2):
    for s in (-1,1):
        S.tube((x,.1-.12*s,0.),(x,.1,.42),.018,'Rood',n=4)
S.tube((-.7,.1,.42),(-.2,.1,.42),.018,'Rood',n=4)
for x in (-.57,-.35):
    S.tube((x,.1,.42),(x,.04,.14),.007,'Staal',n=3)
    S.block(x,.04,.135,.1,.05,.016,'timber')
S.block(.55,.1,.3,.24,.24,.03,'3f7fae')
for x in (.45,.65):
    for y in (0.,.2):
        S.vertical(x,y,0.,.55,.016,'3f7fae',n=4)
S.add([(.4,-.05,.55),(.7,-.05,.55),(.7,.25,.55),(.4,.25,.55),(.55,.1,.72)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Rood')
S.face([(.48,-.55,.05),(.62,-.55,.05),(.62,0.,.31),(.48,0.,.31)],'e9b93c')
speel.draw('Speelplek',0,0,0)
grind.draw('Gravel',0,0,0)


group('16  •  Parkeerterrein')
b, vak, lijn = city_parts(), city_parts(), city_parts()


def parkeren(x, d, turn, n, rijen, vol=.65, w=.42, l=.82):
    """Rows of n bays on one sheet of asphalt. rijen holds (offset, direction) of the noses."""
    q = Stuk(vak,x,d,0.,turn)
    p = Stuk(lijn,x,d,0.,turn)
    lo, hi = min(v for v,_ in rijen)-.5*l-.1,max(v for v,_ in rijen)+.5*l+.1
    e = n*w/2+.15
    for i in range(8):
        q.face([(-e+e*i/4,lo,.02),(-e+e*(i+1)/4,lo,.02),(-e+e*(i+1)/4,hi,.02),(-e+e*i/4,hi,.02)],'Asfalt')
    for v,s in rijen:
        for i in range(n+1):
            u = (i-n/2)*w
            p.face([(u-.014,v-l/2,.027),(u+.014,v-l/2,.027),(u+.014,v+l/2,.027),(u-.014,v+l/2,.027)],'Lijn')
            if i < n and ruch.random() < vol:
                auto(b,*q.plek(u+w/2,v+ruch.uniform(-.04,.04)),turn+s*pi/2,k=.68,z=.025)
    plots.reserve(*q.plek(0.,(lo+hi)/2),2*e,hi-lo,turn,fixed=True)


PH = atan2(26.,6.)-pi/2
for v in (0.,-3.5):
    parkeren(-16.3,-6.2+v,.16,17,((-.95,1),(.95,-1)),.7)
b.draw('Auto’s • Evoluon',0,0,0)
vak.draw('Service lane',0,0,0)
lijn.draw('Vakken',0,0,0)


group('17  •  Bomen')
stam = city_parts()
surface('Bark','6f5a48',.9,texture=('47372b',(5.,5.,3.),.02))
surface('Berkenbast','e8e4da',.8,texture=('8d877c',(3.,3.,9.),.01))
leaves.palette = [foliage('Blad '+t,t) for t in ('2f4a28','4c6c30','70903c','97ac4a','bcc45e','d6ae44','6c7e2e','557a3f','54282f','854048','8fa84f','b4c26a')]
GROEN = ((0,1,2),(0,1,2),(1,2,3),(0,7,2),(1,2,3),(1,7,3))
BEUK, BERK, WILG = ((8,8,9),), ((2,10,11),(7,10,11)), (6,2,10)
tuin = Random(77)


def kroon(c, r, h, ton, n, hang=0.):
    """One mass of a crown: a dark faceted heart in a broken fringe of leaf sprays."""
    dark, mid, light = ton
    k = 8
    hart = [c+xyz(.72*r*cos(a),.72*r*sin(a),h*tuin.uniform(-.19,.19)) for a in (i*tau/k+tuin.uniform(-.25,.25) for i in range(k))]
    low, top = c-up*h*.63, c+up*h*.71
    for p,q in zip(hart,hart[1:]+hart[:1]):
        leaves.face([low,q,p],dark)
        leaves.face([p,q,top],tuin.choice((dark,mid,mid,light)))
    for i in range(n+n//2):
        a, t = i*2.399+tuin.uniform(-.2,.2), tuin.uniform(-.6,1.)
        reach = xyz(cos(a),sin(a),0)*r*sqrt(1-t*t)+up*h*t
        bud, tip = c+reach*.6, c+reach*tuin.uniform(.96,1.2)-up*hang*h*tuin.uniform(.5,1.2)
        mid_ = bud.lerp(tip,.5)+up*h*.11
        v = xyz(-sin(a),cos(a),0)*r*tuin.uniform(.13,.23)
        tone = tuin.choice((mid,light,light,mid) if t > .1 else (mid,dark))
        leaves.face([bud,mid_+v,tip,mid_-v],tone)
        if i%2:
            for s in (-1,1):
                stem, end = mid_+v*s*.4, tip+s*v*tuin.uniform(.6,1.1)+up*h*tuin.uniform(-.11,.09)
                body, w = stem.lerp(end,.42)+up*h*.08, v*tuin.uniform(.3,.55)
                leaves.face([stem,body+w,end,body-w],tuin.choice((mid,tone,light)))


def boom(x, d, h, sire=1., ton=GROEN, z=None):
    """An oak or a lime: a ring of low boughs and a smaller one on top. Coarser farther away."""
    z = terrein(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaves,stam)
    ton = tuin.choice(ton)
    stam.tube((x,d,z-.1),(x+tuin.uniform(-.03,.03)*h,d,z+.5*h),.034*h,'Bark',.016*h,n=5)
    delen = ([(.2,.5,.215)]*3+[(.0,.72,.25)] if h < 1.2 else
             [(.2,.5,.215)]*5+[(.0,.68,.27)]+[(.12,.8,.18)]*3 if d < 5 else [(.19,.52,.25)]*3+[(.05,.76,.25)])
    turn, ringen = tuin.uniform(0,tau), 5 if len(delen) == 9 else 3
    for i,(ver,nad,r) in enumerate(delen):
        a = turn+i*tau/(ringen if i < ringen else 3)+tuin.uniform(-.25,.25)
        ver, r = ver*h*sire*tuin.uniform(.85,1.15), r*h*sire*tuin.uniform(.88,1.14)
        kroon(xyz(x+ver*cos(a),d+ver*sin(a),z+h*nad*tuin.uniform(.96,1.04)),r,.86*r/sire**.5,ton,13 if h < 1.2 else 26 if d < -14 else 21 if d < 5 else 14)
    span.finish()


def beuk(x, d, h):
    """A copper beech."""
    boom(x,d,1.1*h,1.1,BEUK)


def berk(x, d, h):
    """A birch: white stems in a light crown."""
    z = terrein(x,d)
    span = TreeSpan(x,d,z,leaves,stam)
    ton = tuin.choice(BERK)
    for k in range(tuin.choice((1,2,2))):
        a = tuin.uniform(0,tau)
        x1, d1 = x+.1*h*k*cos(a),d+.1*h*k*sin(a)
        stam.tube((x+.02*k,d,z-.1),(x1,d1,z+.86*h),.02*h,'Berkenbast',.006*h,n=5)
        for i,(nad,r) in enumerate(((.42,.13),(.56,.15),(.7,.13),(.84,.1),(.95,.07))):
            b_ = a+i*2.1
            kroon(xyz(x1+.07*h*cos(b_),d1+.07*h*sin(b_),z+nad*h),r*h,1.1*r*h,ton,13,.35)
    span.finish()


def wilg(x, d, h):
    """A weeping willow: a broad crown with strands that hang to the grass."""
    z = terrein(x,d)
    span = TreeSpan(x,d,z,leaves,stam)
    dark, mid, light = WILG
    stam.tube((x,d,z-.1),(x+.03*h,d,z+.6*h),.05*h,'Bark',.025*h,n=6)
    for i in range(7):
        a = tau*i/7+tuin.uniform(-.2,.2)
        kroon(xyz(x+.24*h*cos(a),d+.24*h*sin(a),z+h*tuin.uniform(.66,.76)),.2*h,.17*h,WILG,16,.7)
    kroon(xyz(x,d,z+.86*h),.26*h,.16*h,WILG,20,.6)
    for i in range(120):
        a, r = i*2.399+tuin.uniform(-.2,.2), h*tuin.uniform(.2,.44)
        top = xyz(x+.86*r*cos(a),d+.86*r*sin(a),z+h*tuin.uniform(.56,.82))
        end = xyz(x+1.06*r*cos(a),d+1.06*r*sin(a),z+h*tuin.uniform(.07,.4))
        v, m = xyz(-sin(a),cos(a),0)*h*tuin.uniform(.012,.024), top.lerp(end,.35)+xyz(cos(a),sin(a),0)*.04*h
        t = tuin.choice((mid,mid,mid,light,dark))
        leaves.face([top,m+v,m-v],t)
        leaves.face([m-v,m+v,end],t)
    span.finish()


def struik(x, d, r, ton=GROEN):
    """A shrub."""
    z = terrein(x,d)
    span = TreeSpan(x,d,z,leaves,stam)
    kroon(xyz(x,d,z+.6*r),r,.8*r,tuin.choice(ton),11)
    span.finish()


WEGEN = [(NBL,B),(TILBURG,1.6),(BEUKEN,2.1),(GROENWEG,.8)]+[(w,.35) for _,w in STRATEN]+[(w,.7) for w in DWARS]


def vrij(x, d, r):
    """Is there room for a crown beside the roads, the houses and the water?"""
    return (abs(x) < breed(d)+4. and all(abs(way.near(x,d)[0]) > w+.5*r for way,w in WEGEN) and hypot(x-EX,d-ED) > 6.5+r
            and hypot(x-VX,d-VD) > VR+1.4+.6*r and plots.fits(x,d,1.5*r,1.5*r))


def groep(count, x0, x1, d0, d1, h, afstand, soort=boom, ok=lambda x,d: True):
    """A loose stand of trees."""
    found = []
    for _ in range(count*40):
        x, d = tuin.uniform(x0,x1),tuin.uniform(d0,d1)
        if len(found) < count and ok(x,d) and vrij(x,d,.2*h) and all(hypot(x-a,d-c) > afstand for a,c in found):
            found.append((x,d))
    for x,d in found:
        soort(x,d,h*tuin.uniform(.75,1.2))
        plots.reserve(x,d,.3*h,.3*h)


def laan(weg, a, b, krok, u, h, soort=boom):
    """A row of trees along a way."""
    for s in stappen(a,b,krok):
        x, d, _ = weg.at(s+tuin.uniform(-.2,.2),u+tuin.uniform(-.05,.05))
        k = h*tuin.uniform(.86,1.14)
        if abs(x) < breed(d)+2. and plots.fits(x,d,.3*k,.3*k) and all(way is weg or abs(way.near(x,d)[0]) > w for way,w in WEGEN):
            soort(x,d,k)


in_park = lambda x,d: NBL.near(x,d)[0] < -3.1
gordel = lambda x,d: -7.2 < NBL.near(x,d)[0] < -3.4 and not -1.6 < x < 12.8
groep(16,-20.,20.,-40.,-10.,1.7,1.7,berk,ok=lambda x,d: gordel(x,d) or (-8.8 < NBL.near(x,d)[0] < -6. and x > 13.))
groep(5,-20.,20.,-40.,-12.,2.1,5.,beuk,ok=lambda x,d: gordel(x,d))
groep(50,-22.,20.,-40.,-8.,2.,1.35,ok=gordel)
for x,d,h in ((VX+7.8,VD+2.2,2.5),(VX+5.8,VD+7.4,2.2)):
    wilg(x,d,h)
    plots.reserve(x,d,2.,2.,fixed=True)
for x,d,k,ton in [(*om(BED,a),k,ton) for a,k,ton in ((-2.05,.3,GROEN),(-1.02,.34,GROEN),(-.93,.28,BEUK),(-.36,.36,GROEN),(-.24,.3,GROEN),(.5,.34,GROEN))]+[
        (-11.5,-10.6,.36,GROEN),(-11.8,-9.4,.42,GROEN),(-11.7,-8.2,.34,GROEN),(-10.4,-4.4,.32,GROEN),(-10.9,-5.6,.36,GROEN),(-3.6,-13.1,.28,BEUK)]:
    for i in range(3):
        struik(x+tuin.uniform(-.5,.5),d+tuin.uniform(-.25,.25),k*tuin.uniform(.7,1.1),ton)
groep(6,13.8,23.,-12.,14.,2.2,3.4,beuk,ok=in_park)
groep(14,13.6,24.,-18.,12.,1.8,1.8,berk,ok=in_park)
groep(40,14.,26.,-20.,14.,2.1,1.4,ok=in_park)
groep(18,-19.,-9.,-17.,18.,2.1,1.9,ok=in_park)
groep(10,-19.,-9.4,-4.,18.,1.8,1.8,berk,ok=in_park)
groep(26,-34.,-22.,-20.,20.,1.9,1.8)
groep(34,-20.,20.,9.,21.,1.9,1.4)
laan(TILBURG,2.,TILBURG.length-3.,2.2,1.55,1.6)
laan(BEUKEN,BEUKEN.cross(-13.,0),BEUKEN.cross(26.,0),1.9,2.05,1.5)
laan(GROENWEG,1.,GROENWEG.length,3.1,-1.05,1.35)
groep(24,-22.,24.,-48.,-20.,1.6,2.,ok=lambda x,d: 4.3 < NBL.near(x,d)[0] < 6.4)
for x,d,h in BOMEN:
    if abs(x) < breed(d)+1.5 and plots.fits(x,d,.1*h,.1*h):
        boom(x,d,h)
stam.draw('Bark',0,0,0)


group('18  •  Verkeer en mensen')
def fietser(b, x, d, h, kleur, k=1., z=.05):
    """A cyclist who sits upright, as they do here."""
    q = Stuk(b,x,d,z,h,k)
    for u in (-.088,.088):
        q.tube((u,-.006,.056),(u,.006,.056),.056,'iron',n=10)
    for p,r in (((-.088,0,.056),(-.02,0,.05)),((-.02,0,.05),(.06,0,.13)),((-.088,0,.056),(-.04,0,.14)),((-.04,0,.14),(-.02,0,.05)),((.088,0,.056),(.055,0,.18)),((.055,-.04,.18),(.055,.04,.18))):
        q.tube(p,r,.007,'iron',n=3)
    for s in (-1,1):
        q.tube((-.035,.018*s,.15),(.01+.015*s,.022*s,.04),.016,'2f3a4c',n=4)
        q.tube((-.02,.03*s,.25),(.05,.035*s,.185),.011,kleur,n=4)
    q.vertical(-.032,0,.14,.27,.034,kleur,.03,n=6)
    q.vertical(-.028,0,.27,.325,.02,'c98f68',.022,n=6)
    q.vertical(-.03,0,.305,.34,.026,ruch.choice(('49342a','322a23','c9a279')),.016,n=6)


def schil(b, weg, s, u, lengte, lagen, toe, z=.05):
    """Loft the layers (low, high, half width, finish) of a bus along a way. toe narrows both ends."""
    halt = [(0.,toe[0]),(.1,.5*toe[0]),(.3,0.),(lengte/2,0.),(lengte-.3,0.),(lengte-.1,.5*toe[1]),(lengte,toe[1])]
    for low,high,w,m in lagen:
        rows = []
        for t,smal in halt:
            k = w*(1-.42*smal)
            (a,c,_),(e,f,_) = weg.at(s+t,u-k),weg.at(s+t,u+k)
            rows.append([(a,c,z+low),(e,f,z+low),(e,f,z+high),(a,c,z+high)])
        for p,q in zip(rows,rows[1:]):
            for k in range(4):
                b.face([p[k],p[(k+1)%4],q[(k+1)%4],q[k]][::-1],m)
        b.face(rows[0],m)
        b.face(rows[-1][::-1],m)


def bus(weg, s, u, kleur='Rood'):
    """An articulated electric bus."""
    b, lagen = city_parts(), ((.04,.12,.17,'iron'),(.1,.222,.205,'Wit'),(.222,.438,.2,'Busraam'),(.438,.5,.205,kleur),(.5,.531,.164,'Zink'))
    schil(b,weg,s,u,1.45,lagen,(0.,0.))
    x, d, h = weg.at(s+1.5,u)
    Stuk(b,x,d,.05,h).block(0,0,.28,.18,.35,.4,'iron')
    schil(b,weg,s+1.55,u,1.3,lagen,(0.,.3))
    def section(t):
        x,d,h=weg.at(s+t,u)
        return Stuk(b,x,d,.05,h)
    for i in (.27,1.16,1.853,2.42):
        q=section(i)
        for side in (-1,1):
            q.tube((0,.176*side,.093),(0,.217*side,.093),.093,'iron',n=10)
            q.tube((0,.217*side,.093),(0,.222*side,.093),.046,'Zink',n=8)
    for i in (.036,.286,.541,.795,1.051,1.251,1.425,1.579,1.781,2.03,2.29,2.5,2.767):
        q=section(i)
        for side in (-1,1):
            q.block(0,side*(.184 if i>2.6 else .199),.329,.033,.024,.22,'iron')
    for i in (.647,1.947):
        q=section(i)
        q.block(0,0,.548,.54,.273,.071,'Wit')
        for k in range(6):
            q.block(.031*k-.19,0,.586,.017,.193,.009,'Staal')
    for i in (1.34,2.621):
        q=section(i)
        q.block(0,-.202,.187,.179,.021,.209,'Staal')
        q.block(0,-.215,.289,.026,.021,.288,'iron')
    for i in range(4):
        section(1.457+i*.029).block(0,0,.29,.019,.392,.417,'Staal')
    q=section(2.85)
    q.block(.005,0,.419,.019,.237,.045,'iron')
    q.block(.016,0,.419,.009,.163,.027,'Opaal')
    for side in (-1,1):
        q.block(.008,side*.119,.156,.018,.052,.041,'Wijzerplaat')
    b.draw('Bus',0,0,0)


BUSSEN = ((NBL,NBL.cross(-3.4,0),1.3,'Rood'),(NBL,NBL.cross(11.,0),-.74,'Rood'),(TILBURG,30.,.36,'Rood'),(BEUKEN,BEUKEN.cross(9.,0),.6,'Rood'))
for weg,s,u,kleur in BUSSEN:
    bus(weg,s,u,kleur)
b = city_parts()
for weg,a,c,stroken in ((NBL,s0,s1,((-1.32,3.4,.62),(-.74,4.4,.5),(.74,4.2,.5),(1.32,3.3,.62))),
                        (BEUKEN,BEUKEN.cross(-26.,0),BEUKEN.cross(29.,0),((-.82,3.,.6),(-.3,4.,.4),(.3,4.,.4),(.82,3.,.6))),
                        (TILBURG,1.,TILBURG.length-2.4,((-.34,3.2,.6),(.34,3.4,.6)))):
    for u,krok,dicht in stroken:
        for s in stappen(a+1.,c-1.,krok):
            s += ruch.uniform(-.8,.8)
            x, d, h = weg.at(s,u)
            if (ruch.random() < dicht and abs(x) < breed(d)+1. and
                    all(w is not weg or abs(u-v) > .45 or not -.8 < s-t < 3.4 for w,t,v,_ in BUSSEN)):
                auto(b,x,d,h+(pi if u < 0 else 0.),k=.7,z=.055+terrein(x,d)*(weg is BEUKEN))
b.draw('Verkeer',0,0,0)
b = city_parts()
JASSEN = ('a83e35','2f4f6f','d8a33c','e9e2d4','3f6a4a','7b4a6b','c66b3d','45526b','d9c7a2')
for weg,a,c,u,krok in ((NBL,s0,s1,2.19,1.15),(NBL,s0,s1,-2.19,1.3),(TILBURG,2.,TILBURG.length-3.,.95,1.7),(TILBURG,2.,TILBURG.length-3.,-.95,1.9),
                       (groen,2.,groen.length-2.,0.,4.2),(GROENWEG,2.,GROENWEG.length-2.,.2,4.6)):
    for s in stappen(a,c,krok):
        if ruch.random() < .62:
            s += ruch.uniform(-.4,.4)
            for k in range(ruch.choice((1,1,2))):
                x, d, h = weg.at(s+.12*k,u+(.1 if k else -.06))
                if abs(x) < breed(d)+1.:
                    fietser(b,x,d,h+(pi if u < 0 else 0.),ruch.choice(JASSEN))
b.draw('Fietsers',0,0,0)
langs = lambda weg,krok,u=0.: [weg.at(s,u)[:2] for s in stappen(.6,weg.length-.6,krok)]
strollers('Terras • gasten',1,[(*P.plek(u,v),VLOER,n) for u,v,n in [(ruch.uniform(-4.1,4.1),ruch.uniform(-4.2,-2.6),ruch.choice((1,2,3))) for _ in range(16)] if abs(u) > GANG+.15]
          +[(*P.plek(ruch.uniform(3.4,4.2),ruch.uniform(-3.8,3.8)),VLOER,2) for _ in range(9)]
          +[(*P.plek(RU+u,RV-RL/2+v),.055,n) for u,v,n in ((-1.2,-1.2,2),(.6,-1.1,1),(1.6,-1.2,2),(2.4,-.5,1))],JASSEN,.29)
strollers('Park • wandelaars',2,[(x+ruch.uniform(-.1,.1),d,.016,ruch.choice((1,2,2,3))) for weg in PADEN for x,d in langs(weg,1.5) if ruch.random() < .6]
          +[(*om(VR+1.05+ruch.uniform(-.2,.2),a),.016,ruch.choice((1,2,2,3))) for a in stappen(-3.,1.5,.17)]
          +[(*om(RING,a),.016,2) for a in stappen(-2.4,.8,.3)],JASSEN,.29)
strollers('Buurt • bewoners',3,[(*weg.at(s,u)[:2],.085,ruch.choice((1,2,2,3))) for _,weg in STRATEN for u in (-.6,.6) for s in stappen(1.8,24.,2.6) if ruch.random() < .5]
          +[(*groen.at(s)[:2],.016,2) for s in stappen(1.,groen.length,3.)]+[(*S.plek(ruch.uniform(-1.,1.),ruch.uniform(-.5,.4)),.02,2) for _ in range(5)],JASSEN,.27)
strollers('Boulevard • voetgangers',4,[(*NBL.at(s,u)[:2],.09,ruch.choice((1,2,2))) for u in (-2.56,2.56) for s in stappen(s0,s1,2.2) if ruch.random() < .6],JASSEN,.28)


group('19  •  Strijp-S en het centrum')
surface('Philipswit','efe8d8',.7,0.,('d5ccba',(1.2,1.3,2.),.006))
surface('Stadion grijs','d9d8d2',.6,0.,('bdbbb4',(1.2,1.3,2.),.006))
surface('Groen balkon','56783a',.95,texture=('3b5a2a',(5.,5.,5.),.03))
surface('Roestrood','a9553d',.7,0.,('8a4331',(1.2,1.3,2.),.006))
glas('Fabrieksglas','45575f','ffc983',.03,.18,.4,.2)
glas('Fabrieksglas licht','6c787a','ffc983',1.25,.18,.3,.35)


def fabriek(b, x, y, w, l, n, h=.29, baai=.36, dak=True):
    """A Philips factory of the 1920s: a white concrete frame that is filled with steel windows."""
    q, H = Stuk(b,x,y), n*h
    q.block(0,0,H/2,w-.06,l-.06,H,'Fabrieksglas')
    for f,L in wanden(q,w,l):
        m = max(2,round(L/baai))
        for i in range(m):
            for j in range(n):
                if lot.random() < .3:
                    f.face([(L*i/m,.022,j*h),(L*(i+1)/m,.022,j*h),(L*(i+1)/m,.022,(j+1)*h),(L*i/m,.022,(j+1)*h)],'Fabrieksglas licht')
        for i in range(m+1):
            f.block(min(max(L*i/m,.045),L-.045),0.,H/2,.09,.05,H,'Philipswit')
        for j in range(n+1):
            f.block(L/2,.003,j*h+(.03 if j < n else .02),L,.045,.13,'Philipswit')
    q.block(0,0,H+.06,w+.06,l+.06,.08,'Philipswit')
    if dak:
        q.block(-.2*w,0,H+.17,.2*w,.5*l,.24,'Philipswit')
        q.block(.26*w,0,H+.13,.1*w,.4*l,.16,'Zink')
    return q


def klok(q, w, z, r):
    """Clock faces on the two sides of a square tower that the viewer sees."""
    for f,L in wanden(q,w,w):
        f.face([(L/2+1.16*r*cos(tau*i/24),-.03,z+1.16*r*sin(tau*i/24)) for i in range(24)],'Staal')
        f.face([(L/2+r*cos(tau*i/24),-.04,z+r*sin(tau*i/24)) for i in range(24)],'Wijzerplaat')
        for i in range(12):
            a = tau*i/12
            f.tube((L/2+.78*r*cos(a),-.05,z+.78*r*sin(a)),(L/2+.93*r*cos(a),-.05,z+.93*r*sin(a)),.035*r/.4,'Staal',n=3)
        for a,k in ((1.9,.62),(.35,.44)):
            f.tube((L/2,-.055,z),(L/2+k*r*cos(a),-.055,z+k*r*sin(a)),.045*r/.4,'Staal',n=4)


STRIJP = -.32
b = city_parts()                          # the Klokgebouw, with the tower that gave it its name
fabriek(b,-.4,0.,4.6,1.35,8)
q = Stuk(b,1.15,-.16)
KT = 4.35
q.block(0,0,KT/2,1.3,1.3,KT,'Philipswit')
for f,L in wanden(q,1.3,1.3):
    for i in range(3):
        for j in range(11):
            f.face([(.17+.34*i,-.008,.12+.29*j),(.45+.34*i,-.008,.12+.29*j),(.45+.34*i,-.008,.33+.29*j),(.17+.34*i,-.008,.33+.29*j)],
                   'Fabrieksglas licht' if lot.random() < .3 else 'Fabrieksglas')
klok(q,1.3,KT-.56,.43)
q.block(0,0,KT+.04,1.42,1.42,.09,'Philipswit')
q.block(0,0,KT+.2,.8,.8,.26,'Philipswit')
for s in (-1,1):
    q.vertical(.3*s,0,KT+.3,KT+.95,.02,'Staal',.01,n=4)
town.put(b,*town.spot(-7.,.4765),STRIJP,name='Klokgebouw',flood=.5)
b = city_parts()                          # the Hoge Rug: Anton, Gerard and the Veemgebouw in one line
fabriek(b,0.,0.,5.4,1.3,7)
fabriek(b,1.7,-.7,.9,.8,8,dak=False)
town.put(b,*town.spot(-13.4,.4735),STRIJP,name='Hoge Rug',flood=.3)
b = city_parts()
fabriek(b,0.,0.,4.6,1.4,7)
town.put(b,*town.spot(-18.8,.4705),STRIJP,name='Veemgebouw',flood=.3)

b = city_parts()                          # the Trudo Toren, a wood in the air
TW, TL, TN, TV = 1.25,1.05,19,.235
b.block(0,0,TN*TV/2,TW-.1,TL-.1,TN*TV,'Fabrieksglas')
# One continuous slab turns the corners behind each band of planters.
for j in range(TN):
    b.block(0,0,TV*(j+1)-.02,TW,TL,.07,'Philipswit')
for f,L in wanden(b,TW,TL):
    for j in range(TN):
        if lot.random() < .8:
            f.face([(.12,.045,TV*j+.03),(L-.12,.045,TV*j+.03),(L-.12,.045,TV*j+.18),(.12,.045,TV*j+.18)],lot.choice(('Fabrieksglas','Fabrieksglas','Fabrieksglas licht')))
        for i in range(2):                # planters stand out in turn
            u = L*(.27+.46*i)
            if (i+j)%2:
                f.block(u,-.09,TV*j+.05,.42*L,.2,.09,'Philipswit')
                for k in range(3):
                    r = lot.uniform(.075,.12)
                    lathe(f,u+(k-1)*.13*L,-.1,[(TV*j+.07,.6*r),(TV*j+.1+.7*r,r),(TV*j+.12+1.9*r,.2*r)],'Groen balkon',6)
b.block(0,0,TN*TV+.07,TW+.05,TL+.05,.16,'Philipswit')
for i in range(6):
    r = lot.uniform(.1,.15)
    lathe(b,lot.uniform(-.45,.45),lot.uniform(-.35,.35),[(TN*TV+.12,.6*r),(TN*TV+.2+r,r),(TN*TV+.22+2.2*r,.1*r)],'Groen balkon',6)
town.put(b,*town.spot(-4.3,.4685),STRIJP,name='Trudo Toren')

b = city_parts()                          # Haasje Over jumps over a workshop
q = Stuk(b)
q.block(0,.1,.42,3.2,1.2,.84,'Philipswit')
q.block(0,.1,.6,3.22,1.22,.2,'Fabrieksglas')
for x in (-.62,-.2,.2,.62):
    q.vertical(x,-.6,0.,1.3,.06,'Roestrood',n=5)
town.put(b,*town.spot(-9.9,.4655),STRIJP,name='Haasje Over • werkplaats')
x, d = town.spot(-9.9,.4655)
town.put(bd.skyscraper(4.6,1.7,1.05,style='stone',tone='b8644a',pitch=.19,storey=.21,lit=.42),x,d+.6,STRIJP,name='Haasje Over')


def toren(name, u, top, h, w, l, turn=STRIJP, **look):
    town.put(bd.skyscraper(h,w,l,**dict(dict(pitch=.17,storey=.185,lit=.42),**look)),*town.spot(u,top),turn,name=name)


toren('NEXT',-15.8,.4625,3.8,1.2,1.1,style='ribbon',tone='d9d5ca')
toren('Blok 59',-11.9,.4635,2.7,1.5,1.,style='slab',tone='8b8f92')
toren('Sint-Petrus',-17.6,.4405,2.9,.9,.9,style='slab',tone='d3cabb',pitch=.14,storey=.15)
toren('Porthos',-20.6,.4425,3.9,1.,.9,style='slab',tone='cfd3d2',pitch=.14,storey=.15)
toren('Bunkertoren',-2.5,.4475,3.7,.95,.85,style='stone',tone='bdb8ae',pitch=.14,storey=.15)
toren('Atlas',-1.2,.4465,2.1,2.4,.7,style='glass',tone='7d929d',pitch=.14,storey=.15)
toren('Vertigo',-3.9,.4455,1.9,1.6,.7,style='ribbon',tone='a9b2b4',pitch=.14,storey=.15)
toren('Kennedytoren',-.2,.4475,3.2,.95,.9,style='glass',tone='848e95',pitch=.14,storey=.15)
for u,h,tone in ((.85,2.9,'d5cdbd'),(1.6,3.2,'b5745a')):
    toren('Stationsplein',u,.4465,h,.75,.75,style='stone',tone=tone,pitch=.14,storey=.15)


def prisma(b, punten, z0, z1, m, dak='Zink'):
    """A block on an outline that runs counterclockwise."""
    for (a,c),(e,f) in zip(punten,punten[1:]+punten[:1]):
        b.face([(a,c,z0),(e,f,z0),(e,f,z1),(a,c,z1)],m)
    b.face([(*p,z1) for p in punten],dak)


b = city_parts()                          # the Philips Stadium: four stands and four corner towers
SW, SL, SH = 7.2, 5.2, 1.45


def ovaal(w, l, r, z, n=7):
    """A rectangle with round corners, counterclockwise."""
    out = []
    for k,(sx,sy) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
        for i in range(n):
            a = -pi/2+k*pi/2+pi/2*i/(n-1)
            out.append((sx*(w/2-r)+r*cos(a),sy*(l/2-r)+r*sin(a),z))
    return out


rings(b,[ovaal(SW-.3,SL-.3,.9,0.),ovaal(SW-.3,SL-.3,.9,.3)],'Raam licht',False)
rings(b,[ovaal(SW,SL,1.,.3),ovaal(SW,SL,1.,.42)],'Rood',False)
rings(b,[ovaal(SW,SL,1.,.42),ovaal(SW+.14,SL+.14,1.05,1.12)],'Stadion grijs',False)
rings(b,[ovaal(SW+.18,SL+.18,1.05,1.12),ovaal(SW+.2,SL+.2,1.05,1.24)],'Rood',False)
rings(b,[ovaal(SW+.24,SL+.24,1.05,1.24),ovaal(SW+.24,SL+.24,1.05,1.36),ovaal(SW-2.2,SL-2.2,.4,1.2),ovaal(SW-2.2,SL-2.2,.4,1.1)],'Wit',False)
rings(b,[ovaal(SW-2.2,SL-2.2,.4,1.05),ovaal(SW-.9,SL-.9,.8,.95),ovaal(SW-2.9,SL-2.9,.3,.22)],'Rood',False)
b.face(ovaal(SW-2.9,SL-2.9,.3,.2),'Kunstgras')
buiten = ovaal(SW+.02,SL+.02,1.,.42)
for (a,c,_),(e,f,_) in zip(buiten,buiten[1:]+buiten[:1]):
    m = max(1,round(hypot(e-a,f-c)/.24))
    for i in range(m):
        t = (i+.5)/m
        b.tube((a+(e-a)*t,c+(f-c)*t,.42),(1.012*(a+(e-a)*t),1.014*(c+(f-c)*t),1.12),.022,'Wit',n=4)
for sx in (-1,1):
    for sy in (-1,1):
        q = Stuk(b,sx*(SW/2-.36),sy*(SL/2-.36))
        q.block(0,0,.95,.86,.86,1.9,'Wit')
        for f,L in wanden(q,.86,.86):
            for i in range(3):
                f.face([(L*(.06+.33*i),-.012,.06),(L*(.22+.33*i),-.012,.06),(L*(.22+.33*i),-.012,1.86),(L*(.06+.33*i),-.012,1.86)],'Rood')
        q.block(0,0,1.95,.94,.94,.1,'Stadion grijs')
for u in stappen(-SW/2+1.3,SW/2-1.3,.62):
    for s in (-1,1):
        b.block(u,s*(SL/2-1.12),1.27,.34,.07,.1,'opal')
town.put(b,*town.spot(3.7,.4745),-.42,name='Philips Stadion',clear=.5)
for w_,v in ((9.4,-4.4),):                # open ground in front of it
    x, d = town.spot(3.7,.4745)
    town.reserve(x+.5,d+v,w_,2.6,-.42)

b = city_parts()                          # the Lichttoren, seven sides of glass and white concrete
LN = 9
for j in range(LN):
    lathe(b,0,0,[(.235*j,.62),(.235*j+.085,.62)],'Philipswit',7,.2,caps=False)
    lathe(b,0,0,[(.235*j+.085,.6),(.235*(j+1),.6)],'Fabrieksglas licht',7,.2,caps=False)
lathe(b,0,0,[(.235*LN,.64),(.235*LN+.12,.64)],'Philipswit',7,.2)
lathe(b,0,0,[(.235*LN+.1,.4),(.235*LN+.5,.4)],'Raam licht',7,.2)
lathe(b,0,0,[(.235*LN+.5,.44),(.235*LN+.58,.44)],'Philipswit',7,.2)
town.put(b,*town.spot(2.95,.4535),.1,name='Lichttoren')
toren('Admirant',4.05,.4495,4.75,1.05,.9,style='fins',crown='notch',tone='d8d5cc',pitch=.14,storey=.155)
toren('De Regent',5.,.4475,4.2,.85,.85,style='stone',tone='a5664c',pitch=.14,storey=.155)
b = city_parts()                          # the Vesteda tower, a wedge on a lozenge
VH = 4.35
ruit_ = [(-.78,0.),(0.,-.3),(.78,0.),(0.,.3)]
prisma(b,ruit_,0.,VH,bd.facade('d8c7a6',.13,.155,pane=(.62,.62),frame='efe4cd',glass=('33434f','93a9b6'),lit=.42))
prisma(b,[(1.03*x,1.03*y) for x,y in ruit_],VH-.32,VH+.03,'Wit')
town.put(b,*town.spot(5.95,.4485),-.25,name='Vestedatoren')
town.put(bd.church(3.5,2,wall='brick',trim='stone',roof='slate',cap='slate',head='spire'),*town.spot(8.45,.4495),pi+.24,name='Sint-Catharinakerk',flood=.35)
town.put(bd.church(2.9,1,wall='brick',trim='stone',roof='slate',cap='slate',head='spire',slim=.8),*town.spot(13.4,.4425),pi+.4,name='Sint-Joriskerk',flood=.35)
for u,h,a in ((14.7,2.3,.4),(16.1,2.1,1.3),(17.3,2.2,.9),(18.8,2.,.1),(-14.6,1.8,.7),(-13.6,1.9,1.5)):
    town.put(bd.turbine(h,angle=a),*town.spot(u,.4225),-.2,name='Windmolen')
town.put(bd.church(3.5,1,wall='brick',trim='stone',roof='slate',cap='slate',head='spire'),*town.spot(11.4,.4755),pi-.5,name='Sint-Trudokerk',flood=.35)


group('20  •  Stad')
def achter(x, d):
    """The town starts beyond the Beukenlaan."""
    return d > BEUKEN.at(BEUKEN.cross(x,0))[1]+2.3 and hypot(x-RONDO[0],d-RONDO[1]) > RO+1.2


def wijken(x, d):
    """Streets of small brick houses, works at Strijp-S, estates and woods at the edge."""
    r, u = town.rng.random(), x*distance/(distance+d)
    if d < 38 and u < -4.:
        return 'industry' if r < .3 else 'park' if r < .5 else 'quarter'
    if d < 44:
        return 'quarter' if r < .62 else 'villas' if r < .84 else 'park'
    if d < 66:
        return 'quarter' if r < .56 else 'villas' if r < .68 else 'estate' if r < .76 else 'park'
    if d < 76:
        return 'villas' if r < .4 else 'park' if r < .7 else 'copse'
    return ('copse','villas','copse','field','copse','copse','copse')[int(7*r)]


town.fill(wijken,walls=('b06a4e','9c5f49','cf9a75','dccaa9','e8dfcc','bb8a66'),roofs=('b05a3e','bd6e4c','8f5643','736d70'),floors=(2,2,3,3,4),
          roof=('gable','gable','hip','flat'),lamps=0,glow=1.2,lit=.34,slabs=(4,5,6,9),leafy=1.25,where=achter)
town.stats()


group('21  •  Kempen')
bd.hills('Peel',[(-40,.5),(-28,.42),(-16,.55),(-6,.46),(4,.58),(14,.44),(26,.56),(40,.5)],d=182.,foot=.4185,haze=.52,detail=.5,seed=3)
bd.hills('Strabrechtse Heide',[(-40,.1),(-6,.12),(0,.3),(5,.42),(9,.36),(13,.46),(18,.34),(24,.42),(31,.3),(40,.1)],d=164.,foot=.4185,haze=.36,detail=.5,seed=31,woods=('8a6f86','9a8290'))
bd.hills('Bossen van Geldrop',[(-40,.42),(-30,.5),(-20,.36),(-10,.46),(-2,.3),(4,.2),(10,.3),(16,.18),(22,.34),(30,.46),(40,.4)],d=148.,foot=.4185,haze=.32,detail=.55,seed=8)
bd.hills('Bossen van Heeze',[(-40,.36),(-28,.26),(-19,.38),(-12,.24),(-5,.32),(2,.18),(9,.3),(17,.2),(24,.34),(40,.3)],d=132.,foot=.4192,haze=.18,detail=.66,seed=15,lights=50)


group('22  •  Licht')
lantaarns = city_parts()


def lantaarn(x, d, power=0., h=1.3, z=0., armen=()):
    """A street light. Only some carry a real lamp, the others just a bright head."""
    lantaarns.vertical(x,d,z-.05,z+h,.02,'Staal',.012,n=5)
    for a in armen or (None,):
        u, v = (x,d) if a is None else (x+.3*cos(a),d+.3*sin(a))
        if a is not None:
            lantaarns.tube((x,d,z+h-.01),(u,v,z+h+.03),.011,'Staal',n=3)
        lantaarns.block(u,v,z+h+.03,.11,.09,.035,'opal')
        lantaarns.block(u,v,z+h+.055,.14,.12,.018,'Staal')
    if power:
        lamp('Lantaarn',xyz(x,d,z+h-.06),power,.1,'ffbe78')


W = 34.
for i,s in enumerate(stappen(s0+1.,s1-1.,3.1)):
    x, d, h = NBL.at(s,0.)
    if abs(x) < breed(d)+1.:
        lantaarn(x,d,1.7*W if i%2 == 0 else 0.,1.55,.08,(h+pi/2,h-pi/2))
for i,s in enumerate(stappen(BEUKEN.cross(-13.,0),BEUKEN.cross(24.,0),3.4)):
    x, d, h = BEUKEN.at(s,1.7)
    lantaarn(x,d,1.4*W if i%3 == 1 else 0.,1.45,.05,(h+pi/2,))
for i,s in enumerate(stappen(12.,TILBURG.length-4.,3.6)):
    x, d, h = TILBURG.at(s,-1.4)
    if abs(x) < breed(d)+1.:
        lantaarn(x,d,1.3*W if i%3 == 0 else 0.,1.4,.05,(h-pi/2,))
for k,(us,weg) in enumerate(STRATEN):
    for i,s in enumerate(stappen(2.2,26.4,3.7)):
        x, d, h = weg.at(s,.56 if i%2 else -.56)
        if abs(x) < breed(d)+.6:
            lantaarn(x,d,.7*W if i%2 == 0 else 0.,.98,.08,(h+(pi/2 if i%2 else -pi/2),))
for i,a in enumerate(stappen(-2.9,1.5,.42)):
    lantaarn(*om(VR+1.5,a),.7*W if i%3 == 1 else 0.,.85)
for i,a in enumerate(stappen(-2.4,.8,.44)):
    lantaarn(*om(RING+.35,a),.8*W if i%3 == 0 else 0.,.85)
lantaarns.draw('Lantaarns',0,0,0)


def schijnwerper(ort, ziel, power, size=.3, tint='dfe8ff', spread=1.7):
    """A floodlight at (x, d, z), aimed at another point."""
    licht = lamp('Schijnwerper',xyz(*ort),power,size,tint,xyz(*ziel)).data
    licht.spread = spread
    for frame,m in moments:
        key(licht,'energy',power*lighting[m][-1]*dict(evening=.12,day=0.,dawn=.4).get(m,1.),frame)


for i in range(8):                        # cool light under the bowl, on the side of the viewer
    a = -2.95+i*.39+(.15 if i == 3 else 0.)  # one of them clear of the passage
    schijnwerper((EX+5.1*cos(a),ED+5.1*sin(a),.3),schaal(28.,a,10.8),52.,.35,
                 '99cbff' if i%3 else 'b297ff')
for a in (-2.4,-1.57,-.7):                # warm light from the hall between the columns
    lamp('Hal',xyz(*schaal(15.6,a,5.6)),12.,.3,'ffc987')
for i,(x,d) in enumerate(FONTEINEN):
    schijnwerper((x,d,.149),(x,d,1.),14.,.183,'84dbff' if i else 'c1a9ff',2.3)
schijnwerper((MX-1.2,MD-.81,.19),(MX,MD,4.8),21.,.19,'93bdff',.87)
