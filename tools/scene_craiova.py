"""Craiova. The suspension bridge of Romanescu Park between its two knolls, over the lake to the town, looking north-north-west (330 degrees).

Bridge 44.3002 N 23.8105 E. From there St Demetrius stands at 318 degrees, the prefecture at 329, the Mihail palace at 330, the
university at 340, the stadium at 306, the stack of Ișalnița at 322. So the west and the evening sun lie on the left. The cathedral
turns its apse and its south flank to us. The monuments stand closer together than in the town, so that a phone shows them all, and
the towers of the bridge are half as tall again as the span would allow.
"""
from bisect import bisect_right
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 16., 215., 5.
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import frieze, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

plots, zar = Plots(), Random(1903)
lens = bd.Lens()

for name,tone,shade in (
        ('Gazon','86a04f','5f7b38'), ('Pietriș','d8c7a4','b19c78'), ('Asfalt','a79f94','8a8279'), ('Piatră de râu','a99f90','7a7166'), ('Pământ','6d5b46','4d3f31')):
    surface(name,tone,.82,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade,course in (('Piatră portal','ddcfb4','b7a686',.14), ('Piatră castel','c3b091','917f66',.17), ('Zidărie','b0a08a','81735f',.19), ('Cărămidă','ad5f45','83432f',.1)):
    city_bond(surface(name,tone,.8,texture=(shade,(2.6,2.8,3.1),.02)),course=course)
surface('Brâu','ece1ca',.74,texture=('cdbd9e',(3.,3.,3.),.012))
surface('Stejar','b48f61',.75,texture=('876441',(3.,3.,9.),.01))
surface('Lemn','8d6b4b',.75,texture=('654a33',(3.,3.,9.),.01))
surface('Fier alb','f1efe4',.42,.1)
surface('Cablu','4c5356',.4,.5)
surface('Fontă','2f3936',.45,.35)
surface('Umbră','3b342d',.9)
surface('Alb','f6f2e8',.55)
surface('Treaptă','cbbfa9',.85,texture=('9d907b',(3.,3.,3.),.015))
surface('Felinar','ffe2a8',.3,glow=5.)
city_bond(surface('Țiglă','b9573a',.7,texture=('8a3c2a',(1.2,1.4,2.1),.018)),course=.12)
geam = surface('Geam gotic','39404a',.22,.25).node_tree.nodes['Principled BSDF']
geam.inputs['Emission Color'].default_value = color('ffb052')
for frame,phase in moments:
    key(geam.inputs['Emission Strength'],'default_value',dict(night=1.5,dusk=1.2,dawn=.3,day=.01,evening=.12)[phase],frame)


class Rama(city_parts):
    """Local axes inside a shared mesh: u along the front, v away from the viewer, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Rama) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def curba(p, n=8, inchis=True):
    """A smooth line through the points, closed or open."""
    k, out = len(p), []
    at = (lambda i: p[i%k]) if inchis else (lambda i: p[min(k-1,max(0,i))])
    for i in range(k if inchis else k-1):
        a, b, c, e = (at(i+j) for j in (-1,0,1,2))
        for j in range(n):
            t = j/n
            out.append(tuple(.5*(2*q+(r-o)*t+(2*o-5*q+4*r-s)*t*t+(3*q-o-3*r+s)*t**3) for o,q,r,s in zip(a,b,c,e)))
    return out if inchis else out+[tuple(p[-1])]


class Alee:
    """A drive or a walk through (x, d) points, measured in metres from its start."""
    def __init__(self, p, inchis=False, n=8):
        self.p = curba(p,n,inchis) if n else list(p)
        if inchis:
            self.p.append(self.p[0])
        self.s = [0.]
        for (a,b),(c,e) in zip(self.p,self.p[1:]):
            self.s.append(self.s[-1]+hypot(c-a,e-b))
        self.lung = self.s[-1]

    def at(self, s, o=0.):
        """The point s metres along the way and o metres to its left, with the bearing there."""
        i = min(len(self.p)-2,max(0,bisect_right(self.s,s)-1))
        (a,b), (c,e) = self.p[i], self.p[i+1]
        L = self.s[i+1]-self.s[i]
        t, u, v = (s-self.s[i])/L, (c-a)/L, (e-b)/L
        return a+(c-a)*t-o*v, b+(e-b)*t+o*u, atan2(v,u)

    def dist(self, x, d):
        best = 1e9
        for (a,b),(c,e) in zip(self.p,self.p[1:]):
            w, h = c-a, e-b
            t = min(1.,max(0.,((x-a)*w+(d-b)*h)/(w*w+h*h+1e-12)))
            best = min(best,hypot(x-a-t*w,d-b-t*h))
        return best


def lin(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


def contur(ring, x, d):
    """Distance to a closed outline, negative inside, and the nearest point on it."""
    a = np.array(ring)
    best, px, pd, inside = np.full(x.shape,1e9), np.zeros(x.shape), np.zeros(x.shape), np.zeros(x.shape,bool)
    for (p,q),(u,v) in zip(a,np.roll(a,-1,0)):
        w, h = u-p, v-q
        t = np.clip(((x-p)*w+(d-q)*h)/(w*w+h*h+1e-12),0.,1.)
        r = np.hypot(x-p-t*w,d-q-t*h)
        near = r < best
        best, px, pd = np.where(near,r,best), np.where(near,p+t*w,px), np.where(near,q+t*h,pd)
        if q != v:
            inside ^= ((q > d) != (v > d)) & (x < w*(d-q)/(v-q)+p)
    return np.where(inside,-best,best), px, pd


group('10  •  Parcul Romanescu')
APA, MAL = -.6, -.47                      # the lake and the foot of its banks, measured from the lawns
A, B, PUNTE = (-7.4,-5.2), (4.4,2.5), 2.05    # the two portals and the level of the deck
LUNG, AX = hypot(B[0]-A[0],B[1]-A[1]), atan2(B[1]-A[1],B[0]-A[0])
CASTEL = 6.75, 8.3, 2.75
LAC = curba([(-34,-31.5),(-25,-31.4),(-16,-31.2),(-7,-30.2),(1,-28.2),(8,-25.2),(13.4,-21.8),(15.6,-17.4),(14.,-13.),(10.6,-10.9),(7.2,-9.4),(4.8,-6.4),
             (3.7,-1.8),(4.,2.4),(5.8,7.2),(7.,11.8),(4.4,15.2),(-2.,16.8),(-9.,16.6),(-16.,15.8),(-23.,15.2),(-31.,14.6),(-31.,10.8),(-23.,10.4),(-16.,9.2),
             (-10.4,7.),(-6.8,4.4),(-5.4,.8),(-5.3,-2.8),(-5.9,-6.4),(-7.2,-9.6),(-9.4,-12.6),(-13.,-15.8),(-18.,-18.8),(-25.,-20.8),(-34.,-21.6)])
INSULE = [(9.8,-18.2,2.6,1.4),(-10.4,12.2,2.5,1.2)]
MALURI = [LAC]+[curba([(x+a*cos(t)*(1+.08*sin(3*t+x)),d+b*sin(t)*(1+.07*cos(2*t))) for t in (tau*i/12 for i in range(12))],6) for x,d,a,b in INSULE]
PAS, SFARSIT = .5, 32.
gx, gd = np.arange(-38.,38.01,PAS), np.arange(-60.,SFARSIT+.01,PAS)
GX, GD = np.meshgrid(gx,gd,indexing='ij')

town = bd.City('Craiova',1475,near=20.,far=90.,top=.4225,level=-.04,turn=.31,shrink=.42,cell=(10.,8.4),storey=.56,pitch=.42,haze=(.04,.46))


def margine(x):
    """Where the park ends and the first gardens begin."""
    return 23.+1.2*np.sin(.21*x+1.)+4.5*(1-np.exp(-(x/17.)**4))


def uscat(x, d):
    """Metres from the shore, negative on the water."""
    out = contur(LAC,x,d)[0]
    for ring in MALURI[1:]:
        out = np.maximum(out,-contur(ring,x,d)[0])
    return out


def movila(x, d, cx, cd, rx, rd, h, varf):
    """A knoll with a level top that takes the share varf of its radius."""
    return h*(1-lin((np.hypot((x-cx)/rx,(d-cd)/rd)-varf)/(1-varf)))


def relief(x, d):
    z = .10*np.sin(.31*x+.17*d)+.08*np.sin(.23*d-.4*x+1.)
    z = z+movila(x,d,-10.6,-6.4,8.2,7.4,PUNTE,.46)
    z = np.maximum(z,movila(x,d,9.,6.4,9.8,8.8,CASTEL[2],.46))
    z = z+movila(x,d,24.,2.,12.,13.,1.5,.2)+movila(x,d,-26.,1.,12.,8.,1.2,.2)
    for (a,b),s in ((A,-1),(B,1)):        # level ground behind both portals
        near = 1-lin((np.hypot(x-a-s*.7*cos(AX),d-b-s*.7*sin(AX))-1.7)/1.4)
        z = z*(1-near)+(PUNTE-.07)*near
    return z*(1-lin((d-14.)/6.))-.04*lin((d-14.)/6.)


U = uscat(GX,GD)
Z = np.where(U > 0,MAL+(relief(GX,GD)-MAL)*lin(np.clip(U,0,None)/1.7+.12),MAL)
Z = np.where(GD > 20.,np.array([town.base(float(d)) for d in gd])[None,:]-.14*lin((GD-margine(GX)+.6)/1.2),Z)


def camp(F, x, d):
    """Read a map of the ground between its grid points."""
    i, j = min(len(gx)-1.001,max(0.,(x-gx[0])/PAS)), min(len(gd)-1.001,max(0.,(d-gd[0])/PAS))
    a, b = int(i), int(j)
    s, t = i-a, j-b
    return float((F[a,b]*(1-s)+F[a+1,b]*s)*(1-t)+(F[a,b+1]*(1-s)+F[a+1,b+1]*s)*t)


def sol(x, d):
    return camp(Z,x,d) if d < SFARSIT-.1 else town.ground(x,d)


def pajiste():
    """Lawns down to the water. The mesh ends exactly on the shore line."""
    cx, cd = GX[:-1,:-1]+PAS/2, GD[:-1,:-1]+PAS/2
    reach = np.array([lens.reach(d) for d in gd])
    apa = uscat(cx,cd)
    land, wet = (apa > 0) & (np.abs(cx) < reach[None,:-1]+4.) & (cd < margine(cx)+3.), apa <= 0
    X, D, H = GX.copy(), GD.copy(), Z.copy()
    edge = np.zeros(GX.shape,bool)
    for a in (0,1):
        for b in (0,1):
            edge[a:GX.shape[0]-1+a,b:GX.shape[1]-1+b] |= wet
    for ring in MALURI:
        r, px, pd = contur(ring,GX,GD)
        near = edge & (np.abs(r) < .8)
        X, D, H = np.where(near,px,X), np.where(near,pd,D), np.where(near,MAL,H)
    vs, fs, index = [], [], {}
    def colt(i, j):
        if (i,j) not in index:
            index[i,j] = len(vs)
            vs.append(xyz(X[i,j],D[i,j],H[i,j]))
        return index[i,j]
    for i,j in zip(*np.nonzero(land)):
        fs.append((colt(i,j),colt(i+1,j),colt(i+1,j+1),colt(i,j+1)))
    mesh('Continuous park',vs,fs,'Gazon',True)


def lac():
    """Still water with a faint swell, carried a little way under the banks."""
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .014
    for node in nt.nodes:
        if node.type == 'VECT_MATH':
            node.inputs[1].default_value = (1.6,2.6,1.)
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .075
    ramp = bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('1f4a4d'), color('5f918c')
    a, b = np.arange(-30.,16.6,.4), np.arange(-32.4,18.4,.4)
    X, D = np.meshgrid(a,b,indexing='ij')
    here = uscat(X[:-1,:-1]+.2,D[:-1,:-1]+.2) < .5
    vs, fs, index = [], [], {}
    def colt(i, j):
        if (i,j) not in index:
            x, d = X[i,j], D[i,j]
            index[i,j] = len(vs)
            vs.append(xyz(x,d,APA+.008*sin(1.9*x-2.6*d+sin(.8*x))+.005*sin(4.3*x+3.1*d)))
        return index[i,j]
    for i,j in zip(*np.nonzero(here)):
        fs.append((colt(i,j),colt(i+1,j),colt(i+1,j+1),colt(i,j+1)))
    mesh('Lacul',vs,fs,'Fjord',True)


def banda(b, alee, o0, o1, m, lift=.03, s0=0., s1=None, step=.5, n=None):
    """A walk draped over the ground between two offsets from its axis."""
    s1 = alee.lung if s1 is None else s1
    k, n = max(1,round((s1-s0)/step)), n or max(1,round(abs(o1-o0)/.45))
    def p(i, j):
        x, d, _ = alee.at(s0+(s1-s0)*i/k,o0+(o1-o0)*j/n)
        return x, d, sol(x,d)+lift
    for i in range(k):
        for j in range(n):
            b.face([p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)],m)


pajiste()
lac()
b = city_parts()
for ring in MALURI:                       # the banks below the turf
    n = len(ring)
    for i in range(n):
        (x,d), (u,v) = ring[i], ring[(i+1)%n]
        face = [(x,d,-1.1),(u,v,-1.1),(u,v,MAL-.012),(x,d,MAL-.012)]
        b.face(face,'Pământ')
        b.face(face[::-1],'Pământ')
b.draw('Bank',0,0,0)

ROND = 0., -43.2                          # the middle of the rose garden
ALEEA = Alee([(-32.,-35.4),(-24.,-35.6),(-16.,-35.4),(-7.,-34.2),(2.,-31.9),(10.,-28.4),(16.6,-23.2),(19.2,-16.4),(17.6,-9.8),(15.2,-4.2),(14.,.2),(11.6,3.6),(8.4,4.5),(6.2,3.67),(4.2,2.37)])
STANGA = Alee([(-7.2,-5.07),(-8.9,-6.15),(-11.2,-6.8),(-15.6,-5.6),(-21.,-4.4),(-31.,-5.)])
MALUL = Alee([(-10.9,-7.),(-13.2,-10.4),(-16.6,-14.6),(-22.,-17.4),(-32.,-18.4)])
NORD = Alee([(-34.,18.4),(-24.,18.2),(-14.,18.7),(-7.,19.6),(-1.4,20.2),(4.,19.6),(8.6,17.4),(13.6,15.4),(18.,10.6),(17.6,4.4),(14.,.2)])
INEL = Alee([(ROND[0]+5.9*cos(t),ROND[1]+4.9*sin(t)) for t in (tau*i/16+.2 for i in range(16))],True,4)
BRATE = [Alee([(-13.4,-35.),(-9.6,-36.6),(-6.6,-39.4),(-5.88,-42.4)]),Alee([(9.9,-28.5),(9.6,-33.),(7.8,-38.),(5.9,-42.)]),Alee([(-5.2,-45.6),(-7.4,-49.),(-8.6,-56.)]),Alee([(5.2,-45.6),(7.4,-49.),(8.6,-56.)])]
wege = city_parts()
banda(wege,ALEEA,-.75,.75,'Asfalt')
wege.draw('Road bed',0,0,0)
wege = city_parts()
banda(wege,STANGA,-.55,.55,'Pietriș')
banda(wege,MALUL,-.4,.4,'Pietriș',.036)
banda(wege,NORD,-.45,.45,'Pietriș',.033)
banda(wege,INEL,-.5,.5,'Pietriș',.034)
for i,w in enumerate(BRATE):
    banda(wege,w,-.5,.5,'Pietriș',.037+.003*i)
wege.draw('Gravel',0,0,0)
WALKS = [(ALEEA,.8),(STANGA,.6),(MALUL,.45),(NORD,.5),(INEL,.55)]+[(w,.55) for w in BRATE]


group('11  •  Podul suspendat')
def ogiva(u, z, w, h, n=4):
    """Outline of a pointed arch w wide and h high."""
    s = z+h-.866*w
    return ([(u-w/2,z),(u+w/2,z)]+[(u-w/2+w*cos(pi*i/(3*n)),s+w*sin(pi*i/(3*n))) for i in range(n+1)]
            +[(u+w/2-w*cos(pi*i/(3*n)),s+w*sin(pi*i/(3*n))) for i in range(n-1,-1,-1)])


def panou(f, outline, y, m):
    f.face([(u,y,z) for u,z in outline],m)


def fereastra(f, u, z, w, h, rama='Brâu', pane='Geam gotic', y=0.):
    """A pointed window that lies in thin layers on a solid wall."""
    panou(f,ogiva(u,z-.06*h,w*1.5,h*1.2),y-.012,rama)
    panou(f,ogiva(u,z,w*1.08,h*1.03),y-.02,'Umbră')
    panou(f,ogiva(u,z,w,h),y-.028,pane)
    f.block(u,y-.034,z+.42*h,.09*w,.012,.84*h,rama)


def cunună(q, w, l, z, m, trim='Brâu', n=3, k=1.):
    """Corbels, a parapet and merlons round the head of a square tower."""
    frieze(q,0,0,[(z-.16*k,w,l),(z,w+.17*k,l+.17*k),(z+.2*k,w+.17*k,l+.17*k)],m)
    q.block(0,0,z+.005,w+.2*k,l+.2*k,.05*k,trim)
    a, b = w/2+.085*k-.06*k, l/2+.085*k-.06*k
    spots = {(round(u,3),round(v,3)) for i in range(n) for u,v in (((2*i/(n-1)-1)*a,-b),((2*i/(n-1)-1)*a,b),(-a,(2*i/(n-1)-1)*b),(a,(2*i/(n-1)-1)*b))}
    for u,v in sorted(spots):
        s = 1.15*w/(2*n-1)
        q.block(u,v,z+.31*k,max(s,.12*k),max(s,.12*k),.24*k,m)
        q.block(u,v,z+.445*k,max(s,.12*k)+.035*k,max(s,.12*k)+.035*k,.035*k,trim)


def portal(q, inalt, dig):
    """Two crenellated towers of imitation stone with an arch between them, on an abutment that reaches dig metres down. Water towards +u."""
    m, lat, din = 'Piatră portal', .78, .56
    q.block(-.45,0,-dig/2-.02,2.6,2.9,dig,'Zidărie')
    q.block(-.45,0,-.03,2.7,3.,.1,'Brâu')
    for s in (-1,1):
        t = Rama(q,0,s*(din+lat/2),0.)
        frieze(t,0,0,[(0.,lat*1.22,lat*1.22),(.34,lat*1.16,lat*1.16),(.42,lat,lat),(inalt-.55,lat*.95,lat*.95)],m)
        t.block(0,0,.4,lat*1.2,lat*1.2,.06,'Brâu')
        t.block(0,0,.62*inalt,lat*1.07,lat*1.07,.07,'Brâu')
        cunună(t,lat*.95,lat*.95,inalt-.5,m)
        for a in (0,pi/2,pi,-pi/2):
            f = Rama(t,.49*lat*sin(a),-.49*lat*cos(a),0,a)
            panou(f,ogiva(0,.8,.17,.62),-.012,'Umbră')
            panou(f,ogiva(0,2.32,.13,.36),-.008,'Umbră')
    z, r = 1.72, din+.02                 # the arch over the deck, and a low parapet on it
    for v0,v1 in ((-.27,.27),):
        steps = 10
        for i in range(steps):
            a, c = pi*i/steps, pi*(i+1)/steps
            p = [(-r*cos(a),z+.62*r*sin(a)),(-r*cos(c),z+.62*r*sin(c))]
            for u,sign in ((v0,-1),(v1,1)):
                quad = [(u,p[0][0],p[0][1]),(u,p[1][0],p[1][1]),(u,p[1][0],2.5),(u,p[0][0],2.5)]
                q.face(quad if sign > 0 else quad[::-1],m)
            q.face([(v1,p[0][0],p[0][1]),(v0,p[0][0],p[0][1]),(v0,p[1][0],p[1][1]),(v1,p[1][0],p[1][1])][::-1],m)
    q.block(0,0,2.53,.66,2*r,.07,'Brâu')
    for v in (-.36,0.,.36):
        q.block(0,v,2.66,.5,.2,.2,m)


def pod():
    """The deck hangs from two cables. Its railings are lattice girders of white iron."""
    b = city_parts()
    q = Rama(b,(A[0]+B[0])/2,(A[1]+B[1])/2,PUNTE,AX)
    inalt, sag, half, wide = 3.3, .78, LUNG/2, .5
    bolta = lambda u: .34*(1-(u/half)**2)
    fir = lambda u: bolta(0)+sag+(inalt-.62-sag-bolta(0))*(u/half)**2
    portal(Rama(q,-half,0,0,0.),inalt,2.6)
    portal(Rama(q,half,0,0,pi),inalt,2.6)
    n = 60
    for i in range(n):
        u, v = -half+LUNG*i/n, -half+LUNG*(i+1)/n
        a, c = bolta(u), bolta(v)
        q.face([(u,-wide,a),(v,-wide,c),(v,wide,c),(u,wide,a)],'Stejar' if i%2 else 'Lemn')
        q.face([(u,wide,a-.05),(v,wide,c-.05),(v,-wide,c-.05),(u,-wide,a-.05)],'Lemn')
        if i%2 == 0:
            q.block(u,0,a-.09,.06,2*wide+.2,.08,'Fontă')
    m, h = 30, .5
    for s in (-1,1):
        y = s*(wide+.03)
        for i in range(m):
            u, v = -half+LUNG*i/m, -half+LUNG*(i+1)/m
            a, c = bolta(u), bolta(v)
            for lo,r in ((-.07,.036),(.07,.016),(h,.03)):
                q.tube((u,y,a+lo),(v,y,c+lo),r,'Fier alb',n=4)
            q.tube((u,y,a+.07),(v,y,c+h),.012,'Fier alb',n=4)
            q.tube((u,y,a+h),(v,y,c+.07),.012,'Fier alb',n=4)
            q.tube((u,y,a-.07),(u,y,a+h),.018,'Fier alb',n=4)
            w = (u+v)/2
            lathe(Rama(q,w,y,(a+c)/2+.285,0.),0,0,[(-.05,.012),(0,.052),(.05,.012)],'Fier alb',6)
            if 0 < i:
                q.tube((u,s*(wide+.05),a+h),(u,s*(wide+.05),fir(u)),.013,'Cablu',n=4)
        way = [(-half-3.7,-.05)]+[(-half+LUNG*i/40,fir(-half+LUNG*i/40)) for i in range(41)]+[(half+3.7,-.05)]
        for (u,z),(v,t) in zip(way,way[1:]):
            q.tube((u,s*(wide+.05),z),(v,s*(wide+.05),t),.042,'Cablu',n=6)
        for e in (-1,1):
            q.block(e*(half+3.7),s*(wide+.05),-.05,.7,.55,.5,'Zidărie')
            q.block(e*(half+3.7),s*(wide+.05),.21,.78,.63,.06,'Brâu')
    b.draw('Podul suspendat',0,0,0)


pod()
for p,s in ((A,-1),(B,1)):
    plots.reserve(p[0]+s*.6*cos(AX),p[1]+s*.6*sin(AX),3.2,3.2,AX,fixed=True)


group('12  •  Castelul Fermecat')
def creneluri(q, x, y, z, r, n, m, k=1., turn=0.):
    """A round parapet on corbels with n merlons."""
    lathe(q,x,y,[(z-.2*k,r),(z,r+.13*k),(z+.26*k,r+.13*k)],m,20)
    lathe(q,x,y,[(z-.02*k,r+.155*k),(z+.04*k,r+.155*k)],'Brâu',20)
    for i in range(n):
        a = turn+tau*i/n
        f = Rama(q,x+(r+.05*k)*cos(a),y+(r+.05*k)*sin(a),z+.26*k,a)
        f.block(0,0,.14*k,.17*k,.62*tau*r/n,.3*k,m)
        f.block(0,0,.3*k,.21*k,.68*tau*r/n,.05*k,'Brâu')


def turn_rotund(q, x, y, r, h, m='Piatră castel', etaje=3, k=1., n=11):
    lathe(q,x,y,[(-.6,r*1.16),(0.,r*1.14),(.5*k,r*1.03),(h,r*.97)],m,20)
    creneluri(q,x,y,h,r*.97,n,m,k)
    for j in range(etaje):
        z = .62*k+j*(h-.8*k)/etaje
        for i in range(5):
            a = -pi/2+(i-2)*.86+(.43 if j%2 else 0.)
            f = Rama(q,x+r*1.0*cos(a),y+r*1.0*sin(a),0,a+pi/2)
            fereastra(f,0,z,.24*k,.62*k,'Cărămidă',y=-.03)
    for j in (1,2):
        z = j*h/3
        lathe(q,x,y,[(z-.04*k,r*1.045),(z+.04*k,r*1.045)],'Brâu',20)


def iedera(q, zid):
    """Ivy on the round tower and on the broken wall."""
    z = Random(7)
    def frunza(f, u, w, k):
        a = z.uniform(-.7,.7)
        c, s = cos(a)*k, sin(a)*k
        f.face([(u-s*.9,-.03,w-c*.9),(u+c*.72,-.05,w-s*.72),(u+s,-.035,w+c),(u-c*.72,-.05,w+s*.72)],z.choice(('3f6130','4d7336','5f8740','6f9648','35522b')))
    for foot,high,wide in ((-2.75,3.3,.5),(-2.2,2.1,.42),(-1.05,2.7,.34)):       # bearing on the drum, height, spread
        for _ in range(round(150*high*wide)):
            w = high*z.random()**1.25
            a = foot+wide*(1-.72*w/high)*z.gauss(0,.5)+.12*sin(2.4*w)
            f = Rama(q,1.06*(1.05-.02*w)*cos(a),1.06*(1.05-.02*w)*sin(a),0,a+pi/2)
            frunza(f,0,.05+w,z.uniform(.055,.1))
    for _ in range(190):
        u = z.uniform(0,2.)
        w = (1.95-.82*u)*z.random()**.8
        if z.random() < .5+.5*sin(3*u+1.):
            frunza(Rama(q,zid,-.25-.17),u,w-.1,z.uniform(.055,.1))


def castel():
    b = city_parts()
    q = Rama(b,*CASTEL,-.12)
    turn_rotund(q,0,0,1.05,4.7)
    turn_rotund(q,1.02,.66,.44,5.6,etaje=2,k=.7,n=7)
    w, l, h = 3., 2.2, 2.2                 # the hall, with a brick frame round every window
    s = Rama(q,.7+w/2,.3)
    s.block(0,0,h/2-.3,w,l,h+.6,'Piatră castel')
    s.block(0,0,.06,w+.12,l+.12,.14,'Brâu')
    s.block(0,0,h-.2,w+.05,l+.05,.07,'Brâu')
    for i in range(9):
        for v in (-l/2,l/2):
            s.block(-w/2+.17+i*(w-.34)/8,v,h+.13,.24,.2,.3,'Piatră castel')
            s.block(-w/2+.17+i*(w-.34)/8,v,h+.3,.28,.24,.05,'Brâu')
    f = Rama(s,0,-l/2)
    for i in range(4):
        fereastra(f,-w/2+.56+i*.65,.62,.32,.95,'Cărămidă')
    r = Rama(q,.7+w,-.25)                  # a broken wall with an empty window carries on as the ruin
    for i,(u,t) in enumerate(((.0,1.9),(.35,1.55),(.7,1.7),(1.05,1.05),(1.4,.75),(1.75,.35))):
        r.block(u+.17,0,t/2-.2,.35,.34,t+.4,'Piatră castel')
    b.draw('Castelul Fermecat',0,0,0)
    b = city_parts()
    iedera(Rama(b,*CASTEL,-.12),.7+w)
    b.draw('Trailing flowers • Iederă',0,0,0)
    plots.reserve(CASTEL[0]+1.9,CASTEL[1]-.7,7.4,5.,-.12,fixed=True)


castel()


group('13  •  Orașul')
def catedrala(h=4.6):
    """St Demetrius: courses of brick and plaster, a Greek cross and five domes on drums."""
    b, k = city_parts(), h/4.6
    q = Rama(b,scale=k)
    def dungi(shape, z0, z1, n):
        for i in range(n):
            shape(z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n,('dfccaa','bd7358')[i%2])
    dungi(lambda a,c,m: q.block(0,0,(a+c)/2,3.2,1.5,c-a,m),0.,1.35,9)
    dungi(lambda a,c,m: q.block(-.1,0,(a+c)/2,1.25,2.3,c-a,m),0.,1.6,11)
    for x,y,r in ((1.6,0,.62),(-.1,-1.15,.55),(-.1,1.15,.55)):
        dungi(lambda a,c,m: lathe(q,x,y,[(a,r),(c,r)],m,12),0.,1.2,8)
        lathe(q,x,y,[(1.2,r*1.1),(1.28,r*1.1),(1.62,.05)],'7c9184',12)
    frieze(q,0,0,[(1.35,3.36,1.66),(1.75,2.9,.05)],'7c9184')
    frieze(q,-.1,0,[(1.6,1.4,2.46),(1.95,.05,2.1)],'7c9184')
    def turla(x, y, r, z0, z1, top):
        dungi(lambda a,c,m: lathe(q,x,y,[(a,r),(c,r)],m,12),z0,z1,7)
        for i in range(8):
            a = tau*i/8+.2
            f = Rama(q,x+r*cos(a),y+r*sin(a),0,a+pi/2)
            panou(f,ogiva(0,z0+.35*(z1-z0),.34*r,.5*(z1-z0)),-.012,'3a3f47')
        lathe(q,x,y,[(z1-.02,r*1.02),(z1+.03,r*1.2),(z1+.09,r*1.2)],'dcc7a3',16)
        t = top-z1
        lathe(q,x,y,[(z1+.08,r*1.22)]+[(z1+.09+.72*t*sin(a),r*1.16*cos(a)**.8) for a in (.15,.45,.75,1.05,1.35)]+[(z1+.8*t,.02)],'7c9184',16)
        q.vertical(x,y,z1+.76*t,z1+1.08*t,.022,'e6b552',n=5)
        q.block(x,y,z1+.98*t,.17,.03,.03,'e6b552')
    turla(-.1,0,.6,1.6,2.85,3.95)
    for x,y in ((-1.2,-.44),(-1.2,.44)):
        turla(x,y,.33,1.3,2.3,3.05)
    for x,y in ((.95,-.5),(.95,.5)):
        turla(x,y,.24,1.3,1.95,2.5)
    return b


def ferestre(q, w, z, h, n, y, m='39424c', arc=False, share=.5):
    for i in range(n):
        u = ((i+.5)/n-.5)*w
        if arc:
            r = share*w/n/2
            q.face([(u-r,y,z),(u+r,y,z)]+[(u+r*cos(pi*j/6),y,z+h-r+r*sin(pi*j/6)) for j in range(7)],m)
        else:
            r = share*w/n/2
            q.face([(u-r,y,z),(u+r,y,z),(u+r,y,z+h),(u-r,y,z+h)],m)


def prefectura():
    """The administrative palace: arcades, deep eaves, green glazed tiles and the clock tower."""
    b = city_parts()
    w, l, h = 5., 1.9, 1.55
    b.block(0,0,h/2,w,l,h,'efdcb4')
    b.block(0,0,.6,w+.06,l+.06,.06,'d9c08e')
    frieze(b,0,0,[(h,w+.5,l+.5),(h+.1,w+.44,l+.44),(h+.95,w-1.1,.1)],'4f7f62')
    for x in (-1.9,1.9):                   # the ends stand forward under roofs of their own
        b.block(x,-.95,h/2+.05,1.15,.7,h+.1,'efdcb4')
        frieze(b,x,-.95,[(h+.1,1.6,1.15),(h+.2,1.5,1.05),(h+1.15,.3,.1)],'4f7f62')
        ferestre(Rama(b,x,-1.302),1.05,.16,.4,3,0,arc=True)
        ferestre(Rama(b,x,-1.302),1.05,.84,.56,3,0,arc=True)
    ferestre(Rama(b,0,-.952),2.6,.14,.42,6,0,arc=True)
    ferestre(Rama(b,0,-.952),2.6,.84,.56,8,0,arc=True,share=.66)
    ferestre(Rama(b,w/2+.002,0,0,pi/2),1.7,.84,.56,4,0,arc=True)
    ferestre(Rama(b,w/2+.002,0,0,pi/2),1.7,.16,.4,4,0,arc=True)
    t = Rama(b,-.55,-.2)
    frieze(t,0,0,[(0,.92,.92),(3.85,.86,.86)],'efdcb4')
    for z in (2.8,3.42):
        t.block(0,0,z,.92,.92,.06,'d9c08e')
    for a in (0,pi/2,-pi/2):
        f = Rama(t,.435*sin(a),-.435*cos(a),0,a)
        ferestre(f,.74,3.5,.34,3,-.006,arc=True,share=.7)
        f.face([(.24*cos(tau*i/14),-.026,3.11+.24*sin(tau*i/14)) for i in range(14)],'fbf6e6')
        f.block(0,-.03,3.18,.028,.006,.15,'2d2d30')
        f.block(.05,-.03,3.11,.12,.006,.028,'2d2d30')
    frieze(t,0,0,[(3.85,1.28,1.28),(3.93,1.22,1.22),(4.8,.12,.12)],'4f7f62')
    t.vertical(0,0,4.75,5.2,.022,'e6b552',n=5)
    return b


def palatul_mihail():
    """The Mihail palace, now the art museum: pale stucco under slate mansards."""
    b = city_parts()
    for x,w,l,h in ((0,3.3,1.7,1.25),(-1.35,.95,2.,1.35),(1.35,.95,2.,1.35),(0,.95,2.05,1.42)):
        b.block(x,0,h/2,w,l,h,'f1e8d8')
        b.block(x,0,h,w+.12,l+.12,.07,'fbf5e8')
        frieze(b,x,0,[(h+.03,w,l),(h+.52,w-.32,l-.32),(h+.6,w-.7,l-1.)],'5a6673')
        ferestre(Rama(b,x,-l/2-.004),w-.1,.16,.4,max(2,round(w/.33)),0)
        ferestre(Rama(b,x,-l/2-.004),w-.1,.72,.42,max(2,round(w/.33)),0,arc=True)
        ferestre(Rama(b,x,-l/2+.06),w-.3,h+.13,.24,max(1,round(w/.5)),0,'e9dfc9')
    ferestre(Rama(b,1.827,0,0,pi/2),1.8,.72,.42,4,0,arc=True)
    return b


def universitatea():
    """The university, once the palace of justice: three levels, a portico of four columns and a squat domed tower."""
    b = city_parts()
    w, l, h = 5.8, 1.7, 1.6
    b.block(0,0,h/2,w,l,h,'f0ddae')
    b.block(0,0,.2,w+.08,l+.08,.4,'d8c394')
    b.block(0,0,h,w+.16,l+.16,.1,'faf1dc')
    frieze(b,0,0,[(h+.05,w,l),(h+.35,w-1.,.1)],'8b9298')
    for x in (-2.45,2.45,0):
        b.block(x,-.12,h/2+.05,1. if x else 1.7,l,h+.1,'f0ddae')
        b.block(x,-.12,h+.12,1.1 if x else 1.8,l+.1,.08,'faf1dc')
    for x,n,k in ((-1.4,5,1.1),(1.4,5,1.1),(-2.45,3,.9),(2.45,3,.9)):
        y = -l/2-.004-(.12 if abs(x) > 2 else 0)
        for z,t,arc in ((.08,.22,False),(.5,.4,True),(1.04,.38,False)):
            ferestre(Rama(b,x,y),k,z,t,n,0,arc=arc)
    ferestre(Rama(b,w/2+.052,-.12,0,pi/2),1.5,1.04,.38,4,0)
    ferestre(Rama(b,w/2+.052,-.12,0,pi/2),1.5,.5,.4,4,0,arc=True)
    for i in range(4):
        b.vertical((i-1.5)*.42,-l/2-.42,.4,1.55,.06,'faf1dc',.05,8)
    b.block(0,-l/2-.32,.2,1.7,.5,.4,'d8c394')
    b.block(0,-l/2-.32,1.6,1.75,.5,.12,'faf1dc')
    polygon(b,[(-.95,1.66),(.95,1.66),(0,2.06)],-l/2-.56,.5,'faf1dc')
    ferestre(Rama(b,0,-l/2-.13),1.2,.5,.6,3,0,arc=True)
    b.block(0,.1,2.1,1.35,1.2,.8,'f0ddae')
    b.block(0,.1,2.5,1.45,1.3,.08,'faf1dc')
    ferestre(Rama(b,0,-.502),1.1,2.1,.28,3,0,arc=True)
    frieze(b,0,.1,[(2.52,1.36,1.2),(2.8,1.22,1.06),(3.02,.86,.74),(3.12,.34,.3)],'7d868e')
    b.vertical(0,.1,3.1,3.45,.03,'7d868e',.01,6)
    return b


def repere():
    """The landmarks, in the order in which they stand from the left. Each has open ground before it."""
    town.avenue([(-15.,25.),(-10.,38.),(-5.4,50.),(-4.6,66.),(-5.6,86.)],1.5)
    for name,parts,u,top,turn,k,flood,haze,(w,l) in (
            ('Catedrala Sfântul Dumitru',catedrala(6.2),-6.5,.448,-.52,1.,.35,.1,(5.6,15.)),
            ('Prefectura',prefectura(),-2.3,.4395,.14,1.,.3,.13,(5.4,20.)),
            ('Palatul Mihail',palatul_mihail(),.75,.446,.06,.8,.3,.12,(3.2,15.)),
            ('Universitatea',universitatea(),3.75,.441,-.1,.78,.3,.13,(5.,18.)),
            ('Stadionul Ion Oblemenco',bd.stadium(7.2,5.,1.9,tone='dfe5ec',roof='f3f5f6'),-15.6,.444,.2,1.,.12,.14,(7.,12.))):
        x, d = town.spot(u,top)
        town.put(parts,x,d,turn,flood=flood,name=name,scale=k,haze=haze)
        town.reserve(x*(d-l/2-1.+206.7)/(d+206.7),d-l/2-1.,w,l)
    town.put(bd.chimney(5.2,tone='cfc6ba'),*town.spot(17.,.425),name='CET Craiova II')


def cartier(x, d):
    """Villas next to the park, the old centre, then rows of slab blocks."""
    k = hash((round(x*1.7),round(d*1.3)))%7
    if d < 34:
        return ('villas','villas','old','villas','quarter','villas','park')[k]
    if d < 52:
        return ('old','quarter','old','quarter','villas','old','quarter')[k] if abs(x) < 26 else ('estate','villas','quarter','estate','park','villas','estate')[k]
    if d < 74:
        return ('estate','estate','quarter','estate','villas','estate','park')[k]
    return ('villas','field','villas','field','villas','estate','field')[k]


repere()
for u,top,r in ((-9.1,.4575,.62),(-8.3,.4585,.5),(-4.35,.4545,.6),(-3.9,.456,.46),(-.95,.4515,.5),(-.5,.4535,.6),(.1,.4545,.46),(2.45,.4535,.6),(3.1,.4545,.5),(4.7,.453,.6),(5.3,.4545,.5),(-1.9,.4555,.5),(-2.6,.4545,.42)):
    town.tree(*town.spot(u,top),r)
town.fill(cartier,walls=('f1e3c4','ead0a0','efe9dc','dfb493','d9d6cb','cfd8c0','f3dcb0'),roofs=('a9573d','8f4a36','b4664a','7d5a4c','9c4b38','6c6a6c'),
          roof=('hip','gable','hip','flat'),old=('gable','hip','gable'),slabs=(4,4,5,4,8),parks=.05,lamps=4,leafy=1.7,where=lambda x,d: d > margine(x),fit=True)
town.stats()


group('16  •  Câmpia Olteniei')
def orizont():
    """Narrow strips of the plain, the Jiu among its poplars, the low hills of the Amaradia, and the Carpathians 110 km away."""
    lunca = bd.plain('Câmpia Olteniei',5,near=86.,far=164.,level=town.base(86.)-.12,top=.384,turn=.07,cell=(1.7,26.),haze=(.08,.38),sky=.1,fill=False,woods=.05,villages=.03)
    lunca.river([(-46.,99.),(-30.,104.),(-20.,113.),(-14.,125.),(-16.,139.),(-11.,160.)],3.4)
    lunca.put(bd.chimney(4.2,tone='cfc6ba'),*lunca.spot(-4.4,.396),name='Ișalnița',haze=.42)
    lunca.fill(kinds=lunca.farmland,paving='a39a63',lamps=0,glow=.1,cypress=.4,leafy=.32,crops=('f3d470','7fa53a','dba23c','a5bf4c','f6e39a','5f8a36','cf9650','ecc840','b57f4e'),
               roofs=('a65a41','8c4c3a'),walls=('efe6d6','e6d3b0'))
    bd.hills('Dealurile Amaradiei',[(-34,.2),(-24,.4),(-17,.28),(-11,.5),(-5,.34),(0,.46),(6,.36),(12,.6),(18,.42),(25,.6),(34,.3)],d=188.,foot=.3847,haze=.48,sky=.16)
    bd.mountains('Carpații Meridionali',[(-36,.5),(-30,.62),(-24,.84),(-19,.74),(-15.5,.96),(-12,.8),(-9.,1.02),(-6.,1.16),(-3.2,1.42),(-1.2,1.54),(1.,1.32),(3.4,1.),(6.6,1.04),
                 (9.6,1.2),(12.2,1.62),(14.4,1.8),(16.6,1.5),(19.6,1.14),(23,1.26),(27,1.04),(34,.6)],d=222.,foot=.3835,haze=.7,sky=.42,snow=1.,rugged=.8,mist=.3)


orizont()


group('14  •  Pe lac și pe mal')
HAINE = ('c8433a','3f6fa8','e8c04b','f2efe6','5a8f69','8a5a8c','e58a4a','2f4560','d9a5b0')
noroc = Random(1901)


def omulet(q, u, v, z, m, h=.17):
    """Somebody who sits: a coat and a head."""
    q.vertical(u,v,z,z+h,.05,m,.042,6)
    q.vertical(u,v,z+h,z+h+.085,.036,'c1845a',.03,6)
    q.vertical(u,v,z+h+.06,z+h+.1,.04,'49342a',.02,6)


def barca(b, x, d, a, m, oameni=2, k=1.25):
    """A rowing boat."""
    q = Rama(b,x,d,APA,a,k)
    corp = [(.46,0),(.27,.14),(-.2,.165),(-.42,.1),(-.42,-.1),(-.2,-.165),(.27,-.14)]
    rings(q,[[(u*e,v*e,z) for u,v in corp] for e,z in ((.72,-.03),(1.,.1),(.86,.1),(.74,.035))],m)
    for u in (-.2,.08):
        q.block(u,0,.085,.07,.26,.018,'Lemn')
    for i in range(oameni):
        omulet(q,(-.2,.08)[i],0,.09,noroc.choice(HAINE))
    if oameni:
        for s in (-1,1):
            q.tube((.06,s*.1,.14),(-.02,s*.52,.0),.01,'Lemn',n=4)


def hidrobicicleta(b, x, d, a, m, k=1.2, oameni=True):
    """A pedal boat: two floats, a bench and an awning."""
    q = Rama(b,x,d,APA,a,k)
    for s in (-1,1):
        rings(q,[[(u*e,s*.15+v*e,z) for u,v in ((.42,0),(.3,.075),(-.36,.075),(-.36,-.075),(.3,-.075))] for e,z in ((.85,-.03),(1.,.08),(.95,.11))],m)
    q.block(-.02,0,.13,.5,.36,.03,'Alb')
    q.block(-.2,0,.21,.05,.34,.15,m)
    for s in (-1,1):
        if oameni:
            omulet(q,-.12,s*.09,.15,noroc.choice(HAINE))
        q.vertical(-.24,s*.16,.12,.47,.009,'Alb',n=4)
        q.vertical(.16,s*.16,.12,.47,.009,'Alb',n=4)
    q.block(-.04,0,.48,.5,.4,.02,m)


def lebada(b, x, d, a, k=1.5):
    q = Rama(b,x,d,APA,a,k)
    rings(q,[[(o+l*cos(tau*j/8),w*sin(tau*j/8),z) for j in range(8)] for o,l,w,z in ((0,.1,.05,-.01),(0,.13,.07,.04),(-.02,.1,.05,.085),(-.05,.03,.02,.11))],'Alb')
    q.tube((.1,0,.05),(.12,0,.17),.016,'Alb',.012,5)
    q.tube((.11,0,.17),(.165,0,.155),.017,'Alb',.006,5)
    q.tube((.155,0,.158),(.185,0,.15),.008,'e08a2f',.004,4)


PAVILION = -1.5, 17.75, .05               # the boathouse, on the far bank between the portals
b = city_parts()
for x,d,a,m,n in ((-2.2,-9.4,.5,'b5533f',2),(1.7,-13.6,-.35,'3f6f62',2),(-9.8,-22.4,.2,'e6dcc4',2),(6.4,-20.6,2.7,'3d5f86',2),(1.2,6.4,.35,'e6dcc4',2),(-16.4,-26.4,-.2,'b5533f',2),(-3.4,-25.6,3.,'3d5f86',1)):
    barca(b,x,d,a,m,n)
for x,d,a,m in ((.6,-5.2,2.3,'e2b23f'),(-5.6,-17.4,.4,'d2553f'),(-1.2,11.4,-.2,'e2b23f'),(3.4,-24.4,3.3,'4b86b4'),(-13.6,-20.2,1.1,'5e9a5c')):
    hidrobicicleta(b,x,d,a,m)
for i in range(4):                        # moored at the landing stage
    barca(b,PAVILION[0]+2.35+.52*i,PAVILION[1]-1.95-.03*i,pi/2+.07*(i%3-1),('b5533f','3f6f62','e6dcc4','3d5f86')[i],0,1.1)
    hidrobicicleta(b,PAVILION[0]-2.4-.6*i,PAVILION[1]-1.95-.05*i,pi/2+.06*(i%3-1),('e2b23f','4b86b4','d2553f','5e9a5c')[i],1.,False) if i < 3 else None
b.draw('Bărci',0,0,0)
b = city_parts()
for x,d,a in ((-3.7,-8.,.3),(-3.1,-8.6,.6),(-3.9,-9.,.1),(6.4,-13.6,2.6),(6.9,-14.2,2.9),(12.4,-16.2,1.9),(-3.6,3.2,-.4),(-3.,2.8,-.2),(-7.6,-14.2,.9),(3.,-20.8,.2)):
    if camp(U,x,d) < -.25:
        lebada(b,x,d,a)
b.draw('Lebede',0,0,0)


def nuferi(b, x, d, r, n):
    """A raft of lily pads with a few open blossoms."""
    put = []
    for _ in range(n*9):
        a, w = noroc.uniform(0,tau), sqrt(noroc.random())
        u, v, k = x+r*w*cos(a), d+.62*r*w*sin(a), noroc.uniform(.09,.17)
        if len(put) < n and camp(U,u,v) < -.3 and all(hypot(u-p,v-q) > .8*(k+l) for p,q,l in put):
            put.append((u,v,k))
    for i,(u,v,k) in enumerate(put):
        a, z = noroc.uniform(0,tau), APA+.026+.002*(i%4)
        b.face([(u+.2*k*cos(a),v+.2*k*sin(a),z)]+[(u+k*cos(a+t),v+k*sin(a+t),z) for t in np.linspace(.32,tau-.32,8)],noroc.choice(('5f8f4a','77a356','8db463','6b9a50')))
        if i%4 == 1:
            m = noroc.choice(('f8eef0','f3bccb','f8eef0','e58fa8'))
            lathe(b,u,v,[(z+.005,.025),(z+.045,.075),(z+.055,.03)],m,7)
            lathe(b,u,v,[(z+.05,.022),(z+.075,.012)],'f0c04f',5)


b = city_parts()
for x,d,r,n in ((7.4,-12.2,1.9,58),(10.4,-13.2,1.5,34),(5.4,-10.3,.9,18),(-8.,-13.4,1.3,30),(-10.4,-16.4,1.2,22),(5.1,12.6,1.3,28),(-8.4,10.2,1.4,26),(12.6,-19.9,1.1,20)):
    nuferi(b,x,d,r,n)
b.draw('Nuferi',0,0,0)


def bolovan(b, x, d, z, r, m='Piatră de râu'):
    """An irregular boulder, sunk a little into the ground."""
    n, t, s = 7, noroc.uniform(0,tau), noroc.uniform(.62,.95)
    w = [noroc.uniform(.76,1.18) for _ in range(n)]
    rings(b,[[(x+r*e*w[i]*cos(t+tau*i/n),d+r*e*s*w[(i+2)%n]*sin(t+tau*i/n),z+r*h*(1+.12*w[(i+3)%n])) for i in range(n)] for e,h in ((.92,-.4),(1.,.1),(.74,.44),(.3,.6))],m)


pietre = city_parts()
for k,ring in enumerate(MALURI):          # boulders along the water's edge
    mal = Alee(ring,True,0)
    s = 0.
    while s < mal.lung:
        x, d, a = mal.at(s,0.)
        near = min(hypot(x-A[0],d-A[1]),hypot(x-B[0],d-B[1]),hypot(x-7.5,d+8.5))
        if abs(x) < 26 and noroc.random() < (.95 if near < 4.2 or k else .42):
            r = noroc.uniform(.1,.2)*(1.35 if near < 3.4 else 1.)
            bolovan(pietre,x+noroc.uniform(-.06,.06),d+noroc.uniform(-.06,.06),APA+.03,r)
        s += noroc.uniform(.26,.5)
stanca = [(4.95,.6,.42),(5.5,.2,.34),(5.25,-.5,.3),(6.1,-.9,.26),(5.6,6.9,.4),(5.35,7.6,.34),(7.5,6.95,.3),(5.8,6.3,.24),(10.5,7.1,.34),(11.2,7.5,.4),(11.8,8.2,.34),(12.2,9.,.3),
          (-6.35,-5.9,.36),(-6.2,-4.2,.34),(-6.5,-6.6,.28),(-6.05,-5.1,.24),(-7.5,-7.4,.26),(-6.8,-3.2,.26)]
for x,d,r in stanca:                      # the rockery round the castle and at the foot of the portals
    bolovan(pietre,x,d,sol(x,d)-.04,r)
    for _ in range(2):
        u, v = x+noroc.uniform(-.6,.6), d+noroc.uniform(-.5,.3)
        if camp(U,u,v) > .1:
            bolovan(pietre,u,v,sol(u,v)-.02,r*noroc.uniform(.35,.6))
TREPTE = Alee([(8.5,3.9),(9.4,1.6),(8.6,-.8),(8.9,-3.2),(9.8,-5.),(11.,-6.6),(13.,-7.9),(16.6,-8.4)])
s, i = .1, 0                              # steps of rough slabs wind down the knoll, a walk leads on from there
while s < 8.6:
    x, d, a = TREPTE.at(s)
    q = Rama(pietre,x,d,sol(x,d),a)
    q.block(0,0,-.03,.33,.74+.08*(i%3),.14,'Treaptă')
    if i%4 == 0:
        for e in (-1,1):
            u, v, _ = TREPTE.at(s,e*.52)
            bolovan(pietre,u,v,sol(u,v)-.02,noroc.uniform(.1,.17))
    s, i = s+.36, i+1
pietre.draw('Fieldstone',0,0,0)
wege = city_parts()
banda(wege,TREPTE,-.3,.3,'Pietriș',.04,8.5)
wege.draw('Compacted gravel',0,0,0)
WALKS.append((TREPTE,.5))


def debarcader():
    """The boathouse on the north bank: a white veranda under tiled hips, open to the water, with its landing stage."""
    b = city_parts()
    x, d, a = PAVILION
    q = Rama(b,x,d,sol(x,d),a)
    q.block(0,.1,-.12,5.1,1.9,.5,'Zidărie')
    q.block(0,.1,.14,5.2,2.,.05,'Brâu')
    w, l, h = 4.5, 1.3, .92
    q.block(0,.25,.16+h/2,w,l,h,'Alb')
    f = Rama(q,0,.25-l/2-.004,.16)
    for i in range(9):
        u = (i-4)*.49
        r = .17
        f.face([(u-r,0,.12),(u+r,0,.12)]+[(u+r*cos(pi*j/6),0,.52+r*sin(pi*j/6)) for j in range(7)],'Geam gotic')
        f.block(u,-.01,.42,.018,.014,.56,'Alb')
        f.block(u,-.01,.4,.32,.014,.016,'Alb')
    for u in (-w/2-.002,w/2+.002):
        g = Rama(q,u,.25,.16,pi/2 if u > 0 else -pi/2)
        for i in range(3):
            v = (i-1)*.38
            g.face([(v-.12,-.004,.12),(v+.12,-.004,.12)]+[(v+.12*cos(pi*j/6),-.004,.56+.12*sin(pi*j/6)) for j in range(7)],'Geam gotic')
    z = .16+h
    frieze(q,0,.25,[(z,w+.5,l+.5),(z+.05,w+.5,l+.5),(z+.5,w-.9,.08)],'Țiglă')
    frieze(q,0,.25,[(z-.06,w+.42,l+.42),(z,w+.46,l+.46)],'Lemn')
    frieze(q,0,.05,[(z+.02,1.5,1.5),(z+.42,1.5,1.5)],'Alb')           # a gabled lantern over the door
    frieze(q,0,.05,[(z+.42,1.8,1.8),(z+.46,1.8,1.8),(z+.98,.1,.1)],'Țiglă')
    for i in range(3):
        ferestre(Rama(q,(i-1)*.42,-.704,0),.36,z+.1,.24,1,0,'Geam gotic',arc=True,share=.8)
    q.vertical(0,.05,z+.95,z+1.3,.014,'Brâu',.006,5)
    q.block(0,-1.3,-.02,5.6,.95,.06,'Stejar')                         # the landing stage on its piles
    for u in np.linspace(-2.7,2.7,9):
        q.vertical(u,-1.72,-1.,.32,.032,'Lemn',n=5)
        q.vertical(u,-.9,-1.,.0,.03,'Lemn',n=5)
    for u,v in zip(np.linspace(-2.7,2.7,9)[:-1],np.linspace(-2.7,2.7,9)[1:]):
        if abs(u+v) > .9:
            q.tube((u,-1.72,.28),(v,-1.72,.28),.014,'Alb',n=4)
            q.tube((u,-1.72,.16),(v,-1.72,.16),.01,'Alb',n=4)
    b.draw('Debarcader',0,0,0)
    plots.reserve(x,d,6.,3.6,a,fixed=True)


debarcader()


group('15  •  Trandafiri, bănci, felinare')
flori = Batch([foliage('Rozariu '+t,t) for t in ('3c5f2f','5c8a3e','c3283a','e8809c','f7f0e4','f2c24e','f09a6c','96203a','7fa84e')])
ROSII, ROZ, ALBE, GALBENE, CAISE = (2,2,7), (3,3,4), (4,4,3), (5,5,4), (6,6,5)
lucru, gard = city_parts(), city_parts()


def bobite(corners, tones):
    """Add polygons (n, k, 3) in camera-local metres to the roses."""
    first, (n,k,_) = len(flori.vs), corners.shape
    p = corners.reshape(-1,3)
    flori.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    flori.fs.extend(tuple(range(i,i+k)) for i in range(first,first+k*n,k))
    flori.ids.extend(np.asarray(tones).tolist())


vant = np.random.default_rng(1475)
def petale(p, o, l, tones):
    """Round blossoms at p (n, 3) that face along o, l wide."""
    e = np.cross(o,np.array((.31,.17,.93)))
    e = e/np.linalg.norm(e,axis=1,keepdims=True)
    f, t = np.cross(o,e), tau*np.arange(6)/6
    bobite(p[:,None,:]+l[:,None,None]*(e[:,None,:]*np.cos(t)[None,:,None]+f[:,None,:]*np.sin(t)[None,:,None]),tones)


def spre(m, sus=.35):
    """Random directions, mostly upwards and a little towards the viewer."""
    o = np.stack((vant.normal(0,.5,m),vant.normal(-.35,.45,m),vant.uniform(sus,1.2,m)),1)
    return o/np.linalg.norm(o,axis=1,keepdims=True)


def trandafiri(spots, ton, h=.3, verde=9, boboci=7):
    """Rose bushes at (x, d) spots: a few dark leaves under open blossoms."""
    if not spots:
        return
    m = len(spots)
    at = np.repeat(np.array([(x,d,sol(x,d)) for x,d in spots]),verde,0)
    n = len(at)
    a, w, z = vant.uniform(0,tau,n), .19*np.sqrt(vant.random(n)), h*vant.uniform(.12,.8,n)
    p, o, l = at+np.stack((w*np.cos(a),w*np.sin(a),z),1), spre(n,.2), vant.uniform(.085,.13,(n,1))
    e = np.cross(o,np.stack((np.cos(a),np.sin(a),0*a),1))
    f = np.cross(o,e)
    bobite(np.stack((p-e*l,p-f*l*.62,p+e*l,p+f*l*.62),1),vant.choice((0,0,1,1,8),n))
    at = np.repeat(np.array([(x,d,sol(x,d)) for x,d in spots]),boboci,0)
    n = len(at)
    a, w, z = vant.uniform(0,tau,n), .18*np.sqrt(vant.random(n)), h*vant.uniform(.7,1.06,n)
    petale(at+np.stack((w*np.cos(a),w*np.sin(a),z),1),spre(n),vant.uniform(.036,.06,n),vant.choice(ton,n))


def glob(x, d, ton, h=.62, r=.16, bat=True):
    """A standard rose: a round head of leaves and blossoms on a stake."""
    z = sol(x,d)
    if bat:
        lucru.vertical(x,d,z-.02,z+h-.1,.014,'Lemn',.011,4)
    lathe(gard,x,d,[(z+h+r*sin(a),.9*r*cos(a)) for a in (-1.3,-.6,0.,.6,1.3)],'Cimișir',8)
    for n,tones,q,l in ((30,(0,1,1,8),1.,(.05,.08)),(26,ton,1.08,(.034,.052))):
        u, a = 1-2*(np.arange(n)+.5)/n, 2.39996*np.arange(n)+n
        o = np.stack((np.sqrt(1-u*u)*np.cos(a),np.sqrt(1-u*u)*np.sin(a),u),1)
        petale(np.array((x,d,z+h))+o*r*q,o+vant.normal(0,.22,(n,3)),vant.uniform(*l,n),vant.choice(tones,n))


def cimisir(points, inchis=True, w=.13, h=.17):
    """A clipped box edge along (x, d) points."""
    n = len(points)
    def rand(i):
        (a,b), (c,e) = points[(i-1)%n if inchis else max(0,i-1)], points[(i+1)%n if inchis else min(n-1,i+1)]
        k = w/2/max(1e-6,hypot(c-a,e-b))
        x, d = points[i%n]
        return [(x+s*(e-b)*k*g,d-s*(c-a)*k*g,sol(x,d)+z) for s,g,z in ((-1,1.,-.02),(-1,.86,h),(1,.86,h),(1,1.,-.02))]
    for i in range(n if inchis else n-1):
        lo, hi = rand(i), rand((i+1)%n)
        for j in range(3):
            gard.face([lo[j],lo[j+1],hi[j+1],hi[j]],'Cimișir')
    if not inchis:
        gard.face(rand(0)[::-1],'Cimișir')
        gard.face(rand(n-1),'Cimișir')


surface('Cimișir','4f7a37',.85,texture=('35572a',(9.,9.,9.),.03))
def strat(x, d, rx, rd, ton, inima=None):
    """A round bed of roses inside a box edge."""
    pas = .3 if min(rx,rd) > .8 else .22
    cimisir([(x+rx*cos(tau*i/28),d+rd*sin(tau*i/28)) for i in range(28)])
    spots, mijloc = [], []
    for j in range(-12,13):
        for i in range(-12,13):
            u, v = (i+.5*(j%2))*pas/(rx-.18), j*.87*pas/(rd-.18)
            if u*u+v*v < 1:
                (mijloc if inima and u*u+v*v < .24 else spots).append((x+u*(rx-.18)+noroc.uniform(-.04,.04),d+v*(rd-.18)+noroc.uniform(-.04,.04)))
    trandafiri(spots,ton)
    if inima:
        trandafiri(mijloc,inima,.4)
    plots.reserve(x,d,2*rx+.3,2*rd+.3,fixed=True)


def rozariu():
    """Four curved beds round a stone vase, with standard roses towards the drive."""
    x0, d0 = ROND
    rx, rd = 5.05, 4.05
    P = lambda r,t: (x0+rx*r*cos(t),d0+rd*r*sin(t))
    for k,ton in enumerate((ROSII,ROZ,CAISE,ALBE)):
        t0, t1 = k*pi/2+.2, (k+1)*pi/2-.2
        T = np.linspace(t0,t1,14)
        cimisir([P(.86,t) for t in T]+[P(.44,t) for t in np.linspace(t1-.12,t0+.12,9)])
        spots = []
        for j,r in enumerate((.51,.58,.65,.72,.79)):
            n = max(3,round((t1-t0-.18)*r*4.6/.31))
            spots += [P(r+noroc.uniform(-.008,.008),t0+.09+(t1-t0-.18)*(i+.5*(j%2))/(n-.5)) for i in range(n)]
        trandafiri(spots,ton,.31)
    strat(x0,d0,1.32,1.12,GALBENE,ROSII)
    q = Rama(lucru,x0,d0,sol(x0,d0))
    lathe(q,0,0,[(0,.17),(.42,.15),(.46,.2),(.52,.2),(.56,.07),(.66,.07),(.8,.24),(.98,.3),(1.02,.31)],'Brâu',12)
    glob(x0,d0,ROZ,1.1,.25,False)
    for k in range(16):                   # standard roses
        t = tau*(k+.5)/16
        glob(*P(.965,t),(ROSII,ROZ,ALBE,CAISE)[k%4])
    plots.reserve(x0,d0,11.6,9.6,fixed=True)


rozariu()
for x,d in ((-6.9,-40.3),(7.,-40.2),(-4.5,-47.6),(4.5,-47.6),(-8.7,-34.4),(8.4,-30.4)):
    lathe(gard,x,d,[(sol(x,d)-.03,.24),(sol(x,d)+.12,.3),(sol(x,d)+.86,.03)],'Cimișir',9)
    plots.reserve(x,d,.8,.8,fixed=True)
for x,d,rx,rd,ton,inima in ((-10.9,-40.6,1.5,1.2,ROZ,ALBE),(11.6,-34.6,1.4,1.1,ROSII,GALBENE),(-.4,-34.6,1.9,.85,CAISE,ROZ),
                            (15.2,-28.6,1.2,1.,ALBE,ROSII),(10.8,5.5,.9,.45,ROSII,None),(12.4,1.4,.7,.6,ROZ,None),(5.9,17.2,1.,.6,ROSII,GALBENE),(-6.6,18.3,.9,.5,ROZ,None),(-17.4,-38.4,1.3,1.,ALBE,ROZ)):
    strat(x,d,rx,rd,ton,inima)
flori.flush('Terrace flowers • Rozariu')
gard.draw('Clipped hedges • Cimișir',0,0,0)


SALCII = ((-10.1,-10.2,3.1),(-13.4,-14.4,3.2),(6.7,-7.3,2.5),(-7.7,6.4,2.4),(9.4,-18.4,2.6),(14.8,-13.2,3.),(-20.8,-19.4,3.1),(5.6,12.6,2.),(-14.,8.9,2.2),(-10.6,18.,2.3),(8.8,14.4,2.2))
for x,d,h in SALCII:
    plots.reserve(x,d,.8*h,.8*h,fixed=True)


def banca(x, d, a):
    q = Rama(lucru,x,d,sol(x,d)+.02,a)
    q.block(0,0,.085,.46,.12,.02,'Stejar')
    q.block(0,.065,.16,.46,.018,.09,'Stejar')
    for s in (-1,1):
        q.block(.18*s,.01,.04,.022,.11,.08,'Fontă')


def felinar(x, d, power=0., h=1.02, z=None, lights=True):
    """A cast-iron post with an opal globe. Only those with power light the ground."""
    z = sol(x,d) if z is None else z
    lucru.vertical(x,d,z-.05,z+.16,.04,'Fontă',.022,6)
    lucru.vertical(x,d,z+.12,z+.9*h,.015,'Fontă',.012,5)
    lathe(lucru,x,d,[(z+.88*h,.025),(z+.91*h,.06),(z+.97*h,.075),(z+1.03*h,.06),(z+1.07*h,.02)],'Felinar',7)
    lathe(lucru,x,d,[(z+1.055*h,.045),(z+1.1*h,.01)],'Fontă',5)
    if power:
        lamp('Felinar',xyz(x,d,z+1.2*h),power,.12,'ffc07a').visible_glossy = False
    plots.reserve(x,d,.3,.3,fixed=True)


for k,s in enumerate(np.arange(7.4,ALEEA.lung-3.,3.3)):
    side = 1 if k%2 else -1
    x, d, a = ALEEA.at(float(s),side*1.02)
    if abs(x) < lens.reach(d)+1. and plots.fits(x,d,.3,.3) and hypot(x-B[0],d-B[1]) > 3.:
        felinar(x,d,64.)
    x, d, a = ALEEA.at(float(s)+1.6,1.06)
    if k%2 and abs(x) < lens.reach(d) and camp(U,x,d) > .5 and plots.fits(x,d,.6,.4):
        banca(x,d,a+pi)
for walk,first,step,power,o in ((NORD,14.,4.6,46.,.75),(STANGA,3.4,4.4,46.,.8),(MALUL,5.,5.,40.,.65),(BRATE[0],3.6,40.,52.,.8),(BRATE[1],6.4,40.,52.,-.8),(INEL,1.4,INEL.lung/6,52.,.86)):
    for k,s in enumerate(np.arange(first,walk.lung-.6,step)):
        x, d, a = walk.at(float(s),(o if walk is INEL or k%2 else -o)*(-1 if walk is INEL else 1))
        if abs(x) < lens.reach(d) and d < 21.5 and (d > 19 or camp(U,x,d) > .4) and plots.fits(x,d,.24,.24):
            felinar(x,d,power,.9 if walk is NORD else 1.02)
for k in range(9):
    t = tau*(k+.32)/9
    x, d = ROND[0]+6.75*cos(t), ROND[1]+5.72*sin(t)
    if all(w.dist(x,d) > .85 for w in BRATE):
        banca(x,d,t-pi/2+pi)


def umbrela(x, d, m, r=.4):
    z = sol(x,d)+.03
    lucru.vertical(x,d,z,z+.66,.014,'Lemn',n=5)
    lathe(lucru,x,d,[(z+.54,r),(z+.565,r),(z+.74,.02)],m,8)
    lathe(lucru,x,d,[(z,.03),(z+.2,.025),(z+.205,.16),(z+.225,.16)],'Alb',7)
    for k in range(4):
        u, v = x+.27*cos(1.57*k+d), d+.27*sin(1.57*k+d)
        lucru.block(u,v,z+.07,.1,.1,.14,'Lemn')
        if (k+round(7*x))%3 == 0:
            omulet(lucru,u,v,z+.13,noroc.choice(HAINE),.15)


for x,d,m in ((7.7,6.15,'f3ead6'),(8.75,6.35,'b9473c'),(9.75,6.1,'f3ead6'),(10.8,6.4,'b9473c')):
    umbrela(x,d,m)
z0 = sol(PAVILION[0],PAVILION[1])
for u,m in ((-2.1,'c9402f'),(-1.3,'f3ead6'),(1.4,'f3ead6'),(2.2,'c9402f')):
    x, d = PAVILION[0]+u, PAVILION[1]-1.25
    lucru.vertical(x,d,z0,z0+.6,.013,'Lemn',n=4)
    lathe(lucru,x,d,[(z0+.5,.36),(z0+.52,.36),(z0+.68,.02)],m,8)
    omulet(lucru,x+.2,d-.05,z0+.1,noroc.choice(HAINE),.15)
lucru.draw('Bănci și felinare',0,0,0)

oameni = []
for walk,n in ((ALEEA,26),(NORD,16),(INEL,12),(STANGA,4),(MALUL,3),(BRATE[0],2),(BRATE[1],3),(TREPTE,3)):
    for _ in range(n):
        x, d, _ = walk.at(noroc.uniform(.06,.97)*walk.lung,noroc.uniform(-.3,.3))
        if abs(x) < lens.reach(d) and d < 21:
            oameni.append((x,d,0.,noroc.choice((1,2,2,2,3))))
strollers('Plimbăreți',17,oameni,HAINE,.42,ground=lambda x,d,z: sol(x,d)+.04)
strollers('Pe pod',5,[(A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t,PUNTE+.34*(1-(2*t-1)**2),n) for t,n in ((.18,2),(.42,2),(.5,1),(.68,2),(.86,1))],HAINE,.42)

c, s_ = cos(-.12), sin(-.12)              # a flag on the stair turret
x, d, z = CASTEL[0]+1.02*c-.66*s_, CASTEL[1]+1.02*s_+.66*c, CASTEL[2]+5.7
b = city_parts()
b.vertical(x,d,z,z+1.35,.022,'Alb',.012,6)
b.draw('Catarg',0,0,0)
tricolour('Drapelul',x,d,z+1.32,.95,('2b4c9b','f4c933','c8322f'),-.25,vertical=True)


def reflector(name, a, b, power, wide, tint='ffc684'):
    """A floodlight from a to b. Bright at night and at dusk, off by day."""
    ob = lamp(name,xyz(*a),power,wide,tint,xyz(*b))
    for frame,phase in moments:
        key(ob.data,'energy',power*dict(day=.0,dawn=.3,evening=.12,dusk=.75,night=1.)[phase],frame)


for (x,d),spots in ((A,((-8.4,-9.6,4.4,70.),(-3.6,-10.,2.4,80.))),(B,((2.6,-5.2,2.,64.),(8.6,-3.4,4.2,26.)))):   # the portals, the castle and the boathouse stand in warm light
    for a in spots:
        reflector('Portal',a[:3],(x,d,3.8),a[3],.5)
for t in (.12,.31,.5,.69,.88):
    lamp('Pod',xyz(A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t,PUNTE+1.15),30.,.12,'ffc684').visible_glossy = False
reflector('Castel',(CASTEL[0]+1.1,CASTEL[1]-6.6,3.5),(CASTEL[0],CASTEL[1],6.),150.,.7)
reflector('Castel',(CASTEL[0]+4.6,CASTEL[1]-6.,3.4),(CASTEL[0]+2.4,CASTEL[1],4.4),110.,.7)
reflector('Debarcader',(PAVILION[0],PAVILION[1]-6.,1.6),(PAVILION[0],PAVILION[1],.9),46.,.6)


group('17  •  Arbori')
frunze = Batch([foliage('Frunze '+t,t) for t in ('2f4a2b','3f6130','557c36','6d9440','89aa4c','a6bf5e','bccb74','7f9f6c','a2ba83','233f30','365640','5c3136','7d4646','c3bd68','f3e6ec','dc8fab')])
crengi, arta = city_parts(), np.random.default_rng(96)
surface('Scoarță','6b594a',.9,texture=('45382c',(5.,5.,3.),.02))
surface('Scoarță mesteacăn','e2ddd0',.85,texture=('8d877b',(3.,3.,9.),.01))
SUS = np.array((0.,0.,1.))
TEI, STEJAR, ARTAR, CASTAN, FRASIN, FAG, MESTEACAN, SALCIE, PLOP = (1,2,3,4), (0,1,2,2), (2,3,4,5), (0,1,2,3), (1,3,4), (11,11,12), (3,4,5,6), (2,7,8), (1,2,4)
SOIURI = TEI, CASTAN, STEJAR, ARTAR, FRASIN, TEI, MESTEACAN, STEJAR, CASTAN


def aseaza(corners, tones):
    """Add leaves given as an array (n, 4, 3) in camera-local metres."""
    first, n = len(frunze.vs), len(corners)
    p = corners.reshape(-1,3)
    frunze.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    frunze.fs.extend((k,k+1,k+2,k+3) for k in range(first,first+4*n,4))
    frunze.ids.extend(np.asarray(tones).tolist())


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)


def ramuri(c, r, h, n, ton, fire=2, miez=.26):
    """Sprigs of pointed leaves that spread from their centres c (m, 3), each r wide and h high. Leaves begin at the share miez of the way out."""
    m, ton = len(c), np.array(ton)
    a = arta.uniform(0,tau,(m,1))+2.39996*np.arange(n)[None,:]
    u = (1-2*(np.arange(n)+.5)/n)[None,:]+arta.uniform(-.1,.1,(m,n))
    out, side = np.stack((np.cos(a),np.sin(a),0*a),-1), np.stack((-np.sin(a),np.cos(a),0*a),-1)
    p, R, H, U_ = np.asarray(c)[:,None,:], np.asarray(r)[:,None,None], np.asarray(h)[:,None,None], u[...,None]
    tip = p+out*R*np.sqrt(np.clip(1-.8*U_*U_,0,1))+SUS*H*U_
    base = p+(tip-p)*miez
    mid, t = base+(tip-base)*.52+SUS*.1*H*(1-miez), side*R*(1-.8*miez)*arta.uniform(.22,.35,(m,n,1))
    aseaza(np.stack((base,mid-t,tip,mid+t),-2).reshape(-1,4,3),np.where(u > .12,arta.choice(ton[1:],(m,n)),arta.choice(ton[:2],(m,n))).ravel())
    for _ in range(fire):
        q = p+(tip-p)*arta.uniform(.35,1.05,(m,n,1))
        e = q+(out*.3+side*arta.choice((-.42,.42),(m,n,1))+SUS*arta.uniform(-.3,.24,(m,n,1)))*R
        w, k = unit(np.cross(e-q,SUS))*R*arta.uniform(.11,.18,(m,n,1)), q+(e-q)*.6+SUS*.05*R
        aseaza(np.stack((q,k-w,e,k+w),-2).reshape(-1,4,3),np.where(u > -.1,arta.choice(ton[1:],(m,n)),arta.choice(ton[:2],(m,n))).ravel())


def miez(x, d, z, h, r, jos, ton):
    """The dark heart of a crown. It keeps the light from shining straight through."""
    core = [[xyz(x+r*q*cos(j*tau/6),d+r*q*sin(j*tau/6),z+h*(jos+(1-jos)*c)) for j in range(6)] for c,q in ((.1,.4),(.42,.72),(.78,.42))]
    for low,high in zip(core,core[1:]):
        for j in range(6):
            frunze.face([low[j],low[(j+1)%6],high[(j+1)%6],high[j]],ton)
    frunze.face(core[2],ton)


def copac(x, d, h, ton=None, lat=1., jos=.3, buchete=None, n=None, fire=None, crengute=True):
    """A broad crown on a forked stem: sprigs climb round it in a spiral."""
    z = sol(x,d)
    aproape = d < -30
    fin = buchete is None                  # single trees have finer leaves than the woods
    buchete, n, fire = buchete or (40 if aproape else 32), n or (11 if fin else 7 if d < -8 else 6), fire or (3 if fin else 2)
    ton = ton or (SOIURI[hash((round(x/3.1),round(d/3.4),7))%len(SOIURI)] if zar.random() < .72 else zar.choice(SOIURI))
    scoarta = 'Scoarță mesteacăn' if ton is MESTEACAN else 'Scoarță'
    span = TreeSpan(x,d,z,frunze,crengi)
    apl = arta.uniform(-.06,.06)*h
    crengi.tube((x,d,z-.1),(x+apl,d,z+(jos+.14)*h),.028*h,scoarta,.016*h,6 if aproape else 5)
    j = np.arange(buchete)
    t, a = (j+.5)/buchete, 2.4*j+arta.uniform(-.25,.25,buchete)+arta.uniform(0,tau)
    w = lat*h*.3*np.sin(pi*(.24+.7*t))*np.where(j%3,1.,.45)*arta.uniform(.8,1.18,buchete)
    c = np.stack((x+apl+w*np.cos(a),d+w*np.sin(a),z+h*(jos+(.87-jos)*t)),1)
    k = h*arta.uniform(.16,.205,buchete)*(18/buchete)**.36
    if crengute:
        for i in range(0,buchete,2 if aproape else 4):
            crengi.tube((x+apl,d,z+(jos+.06)*h),tuple(c[i]),.011*h,scoarta,.004*h,4)
    miez(x+apl,d,z,h,.27*h*lat,jos,ton[0] if ton is FAG else min(1,ton[0]))
    ramuri(c,k*lat,k,n,ton,fire,.42 if fin else .2)
    span.finish()


def salcie(x, d, h, fire=None):
    """A weeping willow. Its strands hang down to the water."""
    z = sol(x,d)
    span = TreeSpan(x,d,z,frunze,crengi)
    dark, mid, light = SALCIE
    fire = fire or (170 if d < -4 else 100)
    crengi.tube((x,d,z-.15),(x+.03*h,d,z+.62*h),.05*h,'Scoarță',.025*h,n=6)
    miez(x,d,z,.94*h,.3*h,.42,mid)
    j = np.arange(12)
    w = .24*h*np.sqrt((j+.5)/12)
    c = np.stack((x+w*np.cos(2.4*j),d+w*np.sin(2.4*j),z+h*(.92-1.1*(w/h)**1.6)),1)
    ramuri(c,.16*h*np.ones(12),.09*h*np.ones(12),7,(2,7,8,5),2)
    a = 2.39996*np.arange(fire)
    w = h*arta.uniform(.12,.46,fire)
    at = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+h*(1.-1.05*(w/h)**1.6)),1)
    out, side = np.stack((np.cos(a),np.sin(a),0*a),1), np.stack((-np.sin(a),np.cos(a),0*a),1)
    low = np.maximum(z+h*arta.uniform(.02,.3,fire),APA+.05)
    for _ in range(9):
        alive = at[:,2] > low
        if not alive.any():
            break
        at, out, side, low = at[alive], out[alive], side[alive], low[alive]
        n = len(at)
        e = at-np.array((0,0,1))*arta.uniform(.1,.14,(n,1))*h+out*arta.uniform(-.006,.014,(n,1))*h+side*arta.uniform(-.016,.016,(n,1))*h
        mid_, l = (at+e)/2+out*.01*h, .024*h
        tip = e-np.array((0,0,.035*h))
        aseaza(np.stack((at,mid_-side*l,tip,mid_+side*l),1),arta.choice((mid,mid,light,light,light,5,dark),n))
        at = e
    span.finish()


def plop(x, d, h, ton=PLOP):
    """A Lombardy poplar."""
    z = sol(x,d)
    span = TreeSpan(x,d,z,frunze,crengi)
    crengi.tube((x,d,z-.1),(x,d,z+.4*h),.02*h,'Scoarță',.012*h,n=4)
    n = 230
    t, a = (np.arange(n)+.5)/n, 2.39996*np.arange(n)
    r = .115*h*np.sin(pi*np.clip(t,.02,1.)**.72)**.7*arta.uniform(.85,1.15,n)
    p = np.stack((x+r*np.cos(a),d+r*np.sin(a),z+h*(.1+.88*t)),1)
    out, side = np.stack((np.cos(a),np.sin(a),0*a),1), np.stack((-np.sin(a),np.cos(a),0*a),1)
    l = h*arta.uniform(.032,.056,(n,1))
    up_ = np.array((0.,0.,1.))+out*.25
    aseaza(np.stack((p-l*up_*.6,p-side*l*.5,p+l*up_,p+side*l*.5),1),arta.choice((ton[0],ton[1],ton[1],ton[2]),n))
    core = [[xyz(x+q*h*cos(j*tau/5),d+q*h*sin(j*tau/5),z+h*c) for j in range(5)] for c,q in ((.12,.04),(.45,.085),(.92,.02))]
    for lo,hi in zip(core,core[1:]):
        for j in range(5):
            frunze.face([lo[j],lo[(j+1)%5],hi[(j+1)%5],hi[j]],ton[0])
    span.finish()


def molid(x, d, h):
    """A spruce: tiers of drooping boughs round a dark cone."""
    z = sol(x,d)
    span = TreeSpan(x,d,z,frunze,crengi)
    crengi.vertical(x,d,z-.1,z+.3*h,.022*h,'Scoarță',.012*h,4)
    core = [[xyz(x+q*h*cos(j*tau/6),d+q*h*sin(j*tau/6),z+c*h) for j in range(6)] for c,q in ((.09,.12),(.5,.075),(.95,.008))]
    for low,high in zip(core,core[1:]):
        for j in range(6):
            frunze.face([low[j],low[(j+1)%6],high[(j+1)%6],high[j]],9)
    tiers = 15
    for k in range(tiers):
        t = k/(tiers-1)
        r, n = h*(.215*(1-t)**.9+.018), max(5,round(8*(1-t)+4))
        a = tau*(np.arange(n)+.5*(k%2))/n+arta.uniform(-.14,.14,n)
        out, side = np.stack((np.cos(a),np.sin(a),0*a),1), np.stack((-np.sin(a),np.cos(a),0*a),1)
        q = (r*arta.uniform(.82,1.14,n))[:,None]
        p = np.array((x,d,z+h*(.15+.85*t)))+0*out
        e = p+out*q-SUS*(q*arta.uniform(.42,.62,(n,1))+.02*h)
        m = p+(e-p)*.6+SUS*.06*q
        aseaza(np.stack((p,m-side*q*.36,e,m+side*q*.36),1),arta.choice((9,10,10,1),n))
    span.finish()


def tufa(x, d, r, ton=None, floare=None):
    """A round bush, on request with blossoms."""
    z = sol(x,d)
    span = TreeSpan(x,d,z,frunze,crengi)
    j, ton = np.arange(8), ton or zar.choice((TEI,TEI,STEJAR,ARTAR,CASTAN))
    w = .62*r*np.sqrt((j+.3)/8)
    c = np.stack((x+w*np.cos(2.4*j),d+w*np.sin(2.4*j),z+r*(1.02-.085*j)),1)
    ramuri(c,.5*r*np.ones(8),.42*r*np.ones(8),8,ton,1)
    miez(x,d,z-.1*r,1.2*r,.62*r,0.,ton[0])
    if floare:
        n = 26
        a, u = 2.39996*np.arange(n), arta.uniform(.25,1.,n)
        o = np.stack((np.sqrt(1-u*u*.9)*np.cos(a),np.sqrt(1-u*u*.9)*np.sin(a),u),1)
        e = np.stack((-np.sin(a),np.cos(a),0*a),1)
        p, l = np.array((x,d,z+.52*r))+o*np.array((1.06*r,1.06*r,.98*r)), arta.uniform(.05,.09,(n,1))
        aseaza(np.stack((p-e*l,p-np.cross(o,e)*l,p+e*l,p+np.cross(o,e)*l),1),np.full(n,floare))
    span.finish()


def stuf(x, d, r, n):
    """A stand of reeds in the shallows."""
    span = TreeSpan(x,d,APA,frunze,crengi)
    a, q = arta.uniform(0,tau,n*2), r*np.sqrt(arta.random(n*2))
    here = [(x+w*cos(t),d+.6*w*sin(t)) for t,w in zip(a,q)]
    here = [(u,v) for u,v in here if -1.5 < camp(U,u,v) < -.04][:n]
    if here:
        m = len(here)
        p = np.array([(u,v,APA-.03) for u,v in here])
        h, lean = arta.uniform(.34,.66,(m,1)), np.stack((arta.uniform(-.12,.12,m),arta.uniform(-.1,.1,m),0*a[:m]),1)
        w = np.stack((arta.uniform(.013,.022,m),arta.uniform(-.01,.01,m),0*a[:m]),1)
        aseaza(np.stack((p-w,p+w,p+lean*.4+SUS*h*.6+w*.7,p+lean+SUS*h),1),arta.choice((2,3,4,7,5),m))
    span.finish()


def liber(x, d, r):
    """Room for a crown beside the water, the walks and the buildings."""
    if d < 19 and camp(U,x,d) < .5+.35*r:
        return False
    return abs(x) < lens.reach(d)+1. and all(w.dist(x,d) > b+.5*r for w,b in WALKS) and plots.fits(x,d,1.3*r,1.3*r)


def crang(count, x0, x1, d0, d1, h, rar, ok=lambda x,d: True, art=copac, fix=True, **mai):
    """A loose stand of trees."""
    found = []
    for _ in range(count*30):
        x, d = zar.uniform(x0,x1), zar.uniform(d0,d1)
        if len(found) < count and ok(x,d) and liber(x,d,.3*h) and all(hypot(x-a,d-c) > rar for a,c in found):
            found.append((x,d))
    for x,d in found:
        art(x,d,h*zar.uniform(.78,1.18),**mai)
        if fix:
            plots.reserve(x,d,.3*h,.3*h,fixed=True)


# Single trees first, so that the woods keep their distance.
for x,d,h,ton in ((-15.8,-42.,4.4,CASTAN),(-12.4,-46.4,4.2,TEI),(-19.4,-38.,4.2,STEJAR),(15.2,-39.8,4.4,TEI),(18.6,-34.4,4.2,CASTAN),(11.8,-45.6,4.1,ARTAR),(-9.9,-51.,3.6,ARTAR),(9.4,-51.4,3.6,CASTAN),
                  (-16.,-49.4,4.3,STEJAR),(15.6,-47.6,4.2,TEI),(20.,-41.,4.3,STEJAR),(-20.4,-44.6,4.3,TEI)):
    copac(x,d,h,ton,1.12,.27)
    plots.reserve(x,d,1.4,1.4,fixed=True)
for w in SALCII:
    salcie(*w)
for x,d,h,ton in ((12.8,6.8,3.4,STEJAR),(13.6,9.,3.6,TEI),(10.9,10.8,3.4,CASTAN),(8.4,11.2,3.2,TEI),(4.4,9.6,2.6,ARTAR),(12.4,-1.6,2.7,FRASIN),(11.4,-3.8,2.3,FAG),(-10.4,-3.4,3.,TEI),(-12.6,-3.,3.2,FAG),(-9.2,-1.6,2.5,ARTAR),(11.2,-.9,2.5,ARTAR),(9.6,-6.3,1.9,MESTEACAN),(-8.7,-7.3,2.1,MESTEACAN)):
    if plots.fits(x,d,.8,.8):
        copac(x,d,h,ton)
        plots.reserve(x,d,1.1,1.1,fixed=True)
fata = lambda x,d: d < margine(x)-.5
crang(150,-34.,34.,20.4,28.,1.5,.8,lambda x,d: fata(x,d) and (abs(x) > 9 or d > 21.2),fix=False,buchete=12,n=6,jos=.2,lat=1.12,crengute=False)
crang(16,-34.,34.,18.,27.,2.6,2.2,lambda x,d: fata(x,d) and abs(x) > 9.5,art=plop,fix=False)
crang(14,-34.,34.,18.,27.,2.2,1.8,lambda x,d: fata(x,d) and abs(x) > 9.5,art=molid,fix=False)
crang(13,-24.,-11.5,-5.,9.5,3.5,2.,art=molid)
crang(20,13.,27.,-9.,20.,3.6,2.,art=molid)
crang(5,-24.,-13.,2.,9.5,4.2,2.6,art=plop)
crang(8,15.,27.,4.,20.,4.2,2.6,art=plop)
crang(170,-29.,-11.6,-4.4,9.6,2.7,.94,buchete=15,jos=.16,lat=1.12)
crang(290,12.4,31.,-9.,21.,2.8,.96,buchete=15,jos=.16,lat=1.12)
crang(60,17.4,29.,-31.,-9.,2.9,1.5,buchete=18,jos=.22,lat=1.1)
crang(26,-31.,-14.,-17.4,-6.,2.7,1.6,buchete=18,jos=.22)
crang(26,-32.,-11.5,10.4,20.,1.9,1.3,buchete=11)
crang(14,7.,13.,-20.4,-15.8,1.8,.9,buchete=11)
crang(7,-13.2,-7.6,11.,13.6,1.7,.9,buchete=11)
for x,d,r,f in ((5.35,-.15,.46,0),(5.95,-.75,.36,14),(5.1,.95,.42,0),(5.9,1.7,.34,0),(7.75,2.3,.44,15),(7.3,1.75,.34,0),(8.1,1.5,.28,0),(7.5,-.5,.46,0),(7.05,-1.05,.36,14),(7.65,-1.3,.3,0),
                (10.55,1.,.48,0),(11.05,.45,.38,15),(10.3,.25,.32,0),(11.7,2.35,.44,0),(12.3,2.9,.34,14),(7.2,-3.5,.44,0),(7.85,-4.1,.34,15),(6.,-3.9,.4,0),(5.6,-4.5,.3,0),(10.4,-3.3,.4,0),(10.9,-2.7,.32,14),
                (5.25,5.3,.46,0),(4.95,6.1,.4,14),(5.5,9.5,.48,0),(12.2,7.2,.42,0),(12.9,5.5,.4,15),(11.6,5.9,.34,0),(8.3,-6.4,.32,0),(11.6,-5.7,.4,0),
                (-6.7,-7.7,.44,0),(-7.35,-8.3,.36,14),(-8.05,-8.9,.32,0),(-9.,-3.5,.42,0),(-8.4,-2.7,.36,15),(-7.4,-1.6,.4,0),(-6.7,-.8,.34,0),(-11.9,-9.7,.4,0),(-11.2,-9.,.32,15),(-6.5,-6.9,.3,0)):
    if camp(U,x,d) > .35 and all(w.dist(x,d) > b+.35*r for w,b in WALKS):
        tufa(x,d,r,None,f)
for _ in range(120):                       # shrubs along the edges of the woods and the water
    x, d = zar.uniform(-24.,25.), zar.uniform(-32.,20.)
    if abs(x) < lens.reach(d)+.5 and camp(U,x,d) > .45 and all(w.dist(x,d) > b+.25 for w,b in WALKS) and plots.fits(x,d,.5,.5) and (abs(x) > 11 or camp(U,x,d) < 1.6):
        tufa(x,d,zar.uniform(.2,.42))
for x,d,r in ((-17.,-20.,.9),(-12.2,-16.,.7),(-8.4,-12.3,.6),(6.6,-9.7,.7),(11.6,-11.8,.8),(14.9,-15.2,.7),(13.6,-21.2,.7),(3.6,-27.,.7),(-10.,-30.2,.9),(-20.,-30.9,1.),(12.2,-18.,.5),(7.2,-18.4,.5),(4.3,4.4,.5),(5.7,8.9,.6),(-7.,5.2,.5),(-12.,8.2,.6),(-18.,10.,.7),(3.2,15.6,.6),(-8.4,16.4,.7),(-15.6,15.6,.8)):
    stuf(x,d,r,70)
crengi.draw('Trunchiuri',0,0,0)
frunze.flush('Crown clusters')['breeze'] = .34
