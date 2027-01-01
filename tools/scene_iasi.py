"""Iași. The Palace of Culture above the Bahlui valley, looking south from the boulevard to the monastery hills.

One unit is about seven metres. The palace front runs along p and the boulevard along q.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 16., 170., 4.8
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots, tramway
from civic import frieze, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, foliage, key, moments

look, plots = Random(1906), Plots()
turn = .17                                  # the front looks a little to the right, into the evening sun


def la(p, q):
    """From the plan of the old town to camera-local metres."""
    return -.2+p*cos(turn)-q*sin(turn), p*sin(turn)+q*cos(turn)


group('09  •  Piatră, tencuială și ardezie')
for name,tone,shade in (
        ('Piatră','e4d6b8','c3b08d'), ('Piatră albă','f5edda','dccfb4'), ('Soclu','b7a88f','93836b'),
        ('Dale','dccfb8','c2b296'), ('Pavaj','c6b69d','a99980'), ('Asfalt','8b8587','716c70'), ('Linie','a39a92','857d78'), ('Bordură','ddd4c4','bdb2a0'),
        ('Gazon','7da047','5f8237'), ('Marmură','e2b5a3','c08f7e'), ('Fresc','f1e7d2','d8cbb0')):
    surface(name,tone,.76,texture=(shade,(2.6,2.8,3.1),.01))
city_bond(surface('Ardezie','566070',.5,.1,('39424f',(5,5,11),.005)),course=.085)
city_bond(surface('Olane','a4553c',.68,texture=('7c3b2b',(4,4,9),.006)),course=.085)
surface('Plumb','8b949a',.46,.35,('6b747b',(3,3,6),.004))
surface('Aur','edbd5a',.3,.65)
surface('Bronz','6d6a4f',.44,.5,('46493a',(6,6,6),.003))
surface('Fontă','333c3f',.45,.4)
panes = ('cool','smoke','cool','cool','honey','cool','smoke','cool','amber','cool')


class Plot(city_parts):
    """Local axes inside a shared mesh: u to the right, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), scale
        self.c, self.s = cos(turn)*scale, sin(turn)*scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def corp(q, u0, u1, v0, v1, z0, z1, m):
    q.block((u0+u1)/2,(v0+v1)/2,(z0+z1)/2,u1-u0,v1-v0,z1-z0,m)


def teren(name, points, z, m):
    """A sheet of ground through points of the plan, anticlockwise."""
    mesh(name,[xyz(*la(p,q),z) for p,q in points],[tuple(range(len(points)))],m)


group('10  •  Piața Palatului')
axa = -1.6                                  # the boulevard meets the square a little left of the clock tower
mesh('Road bed',[xyz(x,d,-.015) for x,d in ((-46,-74),(46,-74),(46,-5.),(-46,-5.))],[(0,1,2,3)],'Asfalt')
teren('Road bed',[(-10.7,-12.5),(12.6,-14.),(12.6,11.),(-10.7,11.)],.012,'Asfalt')
teren('Plain',[(-9.6,-11.2),(7.4,-11.2),(8.9,-10.5),(9.8,-9.3),(10.1,-8.),(10.1,8.8),(-9.6,8.8)],.03,'Dale')
teren('Plain',[(axa-1.9,-64),(axa+1.9,-64),(axa+1.9,-13.8),(axa-1.9,-13.8)],.03,'Pavaj')
for s in (-1,1):
    lawn = [(s*1.05,-4.5),(s*1.05,-6.9),(s*1.75,-7.6),(s*1.75,-9.7),(s*7.2,-9.7),(s*8.,-8.9),(s*8.,-5.3),(s*7.2,-4.5)]
    teren('Continuous park',lawn if s < 0 else lawn[::-1],.05,'Gazon')


group('11  •  Palatul Culturii')


def ogiva(u, z, w, h, k=4, rise=.9):
    """Outline of a pointed opening, anticlockwise from the lower left corner."""
    r = rise*w
    R = (r*r+w*w/4)/w
    s, t = z+h-r, atan2(r,R-w/2)
    side = [(u+w/2-R+R*cos(t*i/k),s+R*sin(t*i/k)) for i in range(k+1)]
    return [(u-w/2,z),(u+w/2,z)]+side+[(2*u-a,b) for a,b in side[-2::-1]]


def rama(q, inner, outer, y, m, out=.04):
    """A frame between two outlines with the same number of points. The sill stays open."""
    n = len(inner)
    for i in range(1,n):
        j = (i+1)%n
        (a,b), (c,d), (e,f), (g,h) = inner[i], outer[i], outer[j], inner[j]
        q.add([(a,y-out,b),(c,y-out,d),(e,y-out,f),(g,y-out,h),(c,y,d),(e,y,f),(a,y,b),(g,y,h)],
              [(0,1,2,3),(1,4,5,2),(6,0,3,7)],m)


def fereastra(q, u, y, z, w, h, kind='ogiva', glass=None, b=.045, out=.045, m='Piatră albă'):
    """A stone window. kind is ogiva, plata (flat arch) or cruce (square, with a label over it)."""
    if kind == 'cruce':
        def shape(g):
            return [(u-w/2-g,z),(u+w/2+g,z),(u+w/2+g,z+h+g),(u-w/2-g,z+h+g)]
    else:
        def shape(g):
            return ogiva(u,z,w+2*g,h+1.3*g,4,.9 if kind == 'ogiva' else .34)
    inner = shape(0.)
    q.face([(a,y-.01,c) for a,c in inner],glass or look.choice(panes))
    rama(q,inner,shape(b),y,m,out)
    q.block(u,y-.02,z+.46*h,.028,.03,.92*h,m)
    if h > .5:
        q.block(u,y-.018,z+.52*h,w,.026,.028,m)
    q.block(u,y-.03,z-.02,w+2.6*b,.09,.045,m)


def sarpanta(q, u0, u1, v0, v1, z, rise, a=0., b=0., m='Ardezie', wall='Piatră', o=.07):
    """A steep roof with its ridge along u. a and b are the lengths of the hips, 0 makes a gable."""
    v, top = (v0+v1)/2, z+rise
    low = z-o*rise/((v1-v0)/2)
    A, B = (o if a else 0.), (o if b else 0.)
    e = [(u0-A,v0-o,low),(u1+B,v0-o,low),(u1+B,v1+o,low),(u0-A,v1+o,low)]
    r = [(u0+a,v,top),(u1-b,v,top)]
    q.face([e[0],e[1],r[1],r[0]],m)
    q.face([e[2],e[3],r[0],r[1]],m)
    q.face([e[1],e[2],r[1]],m if b else wall)
    q.face([e[3],e[0],r[0]],m if a else wall)
    q.block((u0+a+u1-b)/2,v,top+.02,u1-b-u0-a+.04,.06,.07,'Plumb')


def fiala(q, u, v, z, h, w=.09, m='Piatră albă'):
    """A pinnacle."""
    frieze(q,u,v,[(z,w,w),(z+.45*h,w,w),(z+.47*h,1.5*w,1.5*w),(z+.54*h,.9*w,.9*w),(z+h,.012,.012)],m)


def turnulet(q, u, v, z0, z1, r, cone, m='Piatră', corbel=0., n=8):
    """A corner turret under a slate cone."""
    if corbel:
        lathe(q,u,v,[(z0-corbel,.03),(z0-.4*corbel,.62*r),(z0,r)],m,n,pi/n)
    lathe(q,u,v,[(z0,r),(z1,r)],m,n,pi/n)
    lathe(q,u,v,[(z0-.03,1.12*r),(z0+.05,1.12*r)],'Piatră albă',n,pi/n)
    lathe(q,u,v,[(z1-.06,1.02*r),(z1,1.24*r),(z1+.07,1.24*r)],'Piatră albă',n,pi/n)
    lathe(q,u,v,[(z1+.07,1.2*r),(z1+.2,.98*r),(z1+cone,.012)],'Ardezie',n,pi/n)
    lathe(q,u,v,[(z1+cone-.06,.01),(z1+cone,.035),(z1+cone+.06,.01)],'Aur',5)
    for k in range(n):
        f = Plot(q,u,v,0.,k*2*pi/n)
        f.face([(s*.16*r,-.93*r-.012,z) for s,z in ((-1,z1-.5),(1,z1-.5),(1,z1-.16),(-1,z1-.16))],'reveal')


def cos_fum(q, u, v, z, h, w=.2, l=.34):
    """A chimney stack with its pots."""
    q.block(u,v,z+h/2,w,l,h,'Piatră')
    q.block(u,v,z+h-.03,w+.07,l+.07,.07,'Piatră albă')
    for k in (-.27,.27):
        q.vertical(u,v+k*l,z+h,z+h+.13,.045,'Olane',.035,n=6)


def ochi(f, u, v, z, slope, w=.2):
    """A small slate dormer on the upper part of a roof that climbs away from the front of f."""
    h, back = 1.1*w, 1.75*w/slope
    f.face([(u-w/2,v,z),(u+w/2,v,z),(u,v,z+1.75*w)],'Plumb')
    f.face([(u-.28*w,v-.01,z+.14*w),(u+.28*w,v-.01,z+.14*w),(u,v-.01,z+1.15*w)],look.choice(('cool','honey','smoke')))
    for s in (-1,1):
        a = [(u+s*.62*w,v-.03,z-.1*w),(u,v-.03,z+1.9*w),(u,v+back+.02,z+1.9*w)]
        f.face(a if s > 0 else a[::-1],'Ardezie')
    f.tube((u,v-.02,z+1.85*w),(u,v-.02,z+2.6*w),.012,'Plumb',.004,n=4)


def arcas(q, u, v, z, h=.46):
    """A stone archer on guard with his long bow."""
    lathe(q,u,v,[(z,.15*h),(z+.08*h,.15*h),(z+.1*h,.1*h),(z+.45*h,.1*h),(z+.7*h,.14*h),(z+.78*h,.05*h)],'Piatră albă',6)
    lathe(q,u,v,[(z+.77*h,.04*h),(z+.86*h,.085*h),(z+h,.02*h)],'Piatră albă',6)
    q.tube((u+.2*h,v-.04,z+.05*h),(u+.27*h,v-.05,z+.5*h),.014,'Piatră albă',n=4)
    q.tube((u+.27*h,v-.05,z+.5*h),(u+.2*h,v-.04,z+.98*h),.014,'Piatră albă',n=4)


def lucarna(f, u, out, z, w=.44, h=.62, deep=.8, m='Piatră'):
    """A stone dormer that carries the wall on above the eaves."""
    f.block(u,-out+deep/2-.02,z+h/2,w,deep,h,m)
    y = -out-.02
    fereastra(f,u,y,z+.1,.44*w,.78*h,glass=look.choice(('cool','smoke','cool','honey')),b=.03,out=.03)
    e, top = w/2+.05, z+h+.62*w
    polygon(f,[(u-w/2,z+h),(u+w/2,z+h),(u,top)],y,.05,m)
    for s in (-1,1):
        a = [(u+s*e,y-.03,z+h-.05),(u,y-.03,top+.05),(u,y+deep+.3,top+.05),(u+s*e,y+deep,z+h-.05)]
        f.face(a if s > 0 else a[::-1],'Ardezie')
        b = [(u+s*(e+.02),z+h-.09),(u+s*(e+.02),z+h-.02),(u,top+.09),(u,top+.0)]
        polygon(f,b if s > 0 else b[::-1],y-.05,.07,'Piatră albă')
        fiala(f,u+s*(w/2+.02),-out-.01,z,h*1.15,.07)
    fiala(f,u,y,top,.24,.06)


def balustrada(f, u0, u1, out, z, step=.17, h=.17):
    """The pierced parapet along the eaves."""
    f.block((u0+u1)/2,-out,z+h,u1-u0,.06,.04,'Piatră albă')
    n = max(1,round((u1-u0)/step))
    for i in range(n):
        f.block(u0+(i+.5)*(u1-u0)/n,-out,z+h/2,.07,.045,h,'Piatră albă')


def travee(f, u, out, w, top, tall=False):
    """One bay of the long fronts: a low ground floor, the great halls and a row of small windows."""
    fereastra(f,u,-out,.42,.42*w,.46,'plata')
    if tall:
        fereastra(f,u,-out,1.16,.56*w,1.02)
    else:
        fereastra(f,u,-out,1.14,.56*w,.82,'cruce')
    fereastra(f,u,-out,2.28 if tall else 2.12,.46*w,.4,'plata' if tall else 'cruce',b=.035)


def fatada(f, u0, u1, out, bays, top, tall=False, dormers=(), parapet=True):
    """A wall with its string courses, buttresses and pinnacles, seen from the front of f."""
    m, w, L = (u0+u1)/2, (u1-u0)/bays, u1-u0
    f.block(m,-out,.15,L,.12,.3,'Soclu')
    for z,h,o in ((1.02,.06,.09),(top-.62,.05,.08),(top-.06,.1,.14),(top+.02,.05,.2)):
        f.block(m,-out,z,L,o,h,'Piatră albă')
    for i in range(bays):
        travee(f,u0+(i+.5)*w,out,w,top,tall)
    for i in range(bays+1):
        u = min(u1-.04,max(u0+.04,u0+i*w))
        f.block(u,-out-.03,(top-.1)/2,.1,.14,top-.1,'Piatră')
        frieze(f,u,-out-.05,[(.3,.13,.2),(1.,.13,.2),(1.12,.1,.12)],'Piatră')
        if parapet:
            fiala(f,u,-out-.05,top-.12,.62,.09)
    if parapet:
        balustrada(f,u0,u1,out+.04,top+.05)
    for i in dormers:
        lucarna(f,u0+i*w,out,top)


p = city_parts()
c = Plot(p,*la(0.,0.),.1,turn)
corp(c,-9.1,9.1,-3.4,9.2,-.2,0.,'Dale')

# The wings beside the centre, with their stone dormers.
for s in (-1,1):
    u0, u1 = sorted((s*2.7,s*6.3))
    corp(c,u0,u1,0.,2.3,0.,2.7,'Piatră')
    fatada(c,*sorted((s*3.85,s*6.3)),0.,4,2.7,dormers=(1,3))
    sarpanta(c,u0,u1,0.,2.3,2.7,1.5)
# The centre stands higher and further forward.
corp(c,-2.75,2.75,-.35,2.6,0.,3.05,'Piatră')
for s in (-1,1):
    fatada(c,*sorted((s*1.02,s*2.75)),.35,3,3.05,True,dormers=(1.5,))
sarpanta(c,-2.75,2.75,-.35,2.6,3.05,1.9,.7,.7)


def turn_lateral(q, u):
    """One of the two towers with a vaulted passage to the courts."""
    t = Plot(q,u,-.15)
    corp(t,-.58,.58,-.1,2.3,0.,3.75,'Piatră')
    t.face([(a,-.115,b) for a,b in ogiva(0,0.,.6,1.05,5)],'reveal')
    rama(t,ogiva(0,0.,.6,1.05,5),ogiva(0,0.,.78,1.18,5),-.1,'Piatră albă',.08)
    fereastra(t,0,-.1,1.5,.42,1.05)
    fereastra(t,0,-.1,3.0,.3,.44,'plata')
    for z in (1.32,2.82,3.7):
        t.block(0,1.1,z,1.26,2.5,.08,'Piatră albă')
    for a in (-1,1):
        t.block(a*.56,-.12,1.8,.13,.13,3.6,'Piatră')
        fiala(t,a*.58,-.12,3.7,.72,.12)
    sarpanta(t,-.58,.58,-.1,2.3,3.74,2.,.5,.5)
    lucarna(t,0,.1,3.7,.36,.4,.6)


def pavilion(q, u, s):
    """The projecting end of a wing: a gable with a great window between two turrets."""
    t = Plot(q,u,0.)
    a = 1.12
    corp(t,-a,a,-1.75,2.5,0.,2.85,'Piatră')
    f = Plot(t,0,0)
    fatada(f,-a,a,1.75,3,2.85,parapet=False)
    # A crocketed gable in front of the roof, with an archer on either shoulder.
    y, g, top = -1.75, .92, 4.75
    polygon(f,[(-g,2.85),(g,2.85),(g,3.),(0,top),(-g,3.)],y-.02,.18,'Piatră')
    for k in (-1,1):
        rake = [(k*(g+.05),2.98),(k*(g+.05),3.1),(0,top+.13),(0,top-.02)]
        polygon(f,rake if k > 0 else rake[::-1],y-.08,.27,'Piatră albă')
        for i in range(1,6):
            e = i/6
            fiala(f,k*g*(1-e),y+.05,3.03+(top-3.)*e,.2,.075)
        f.block(k*(g+.04),y+.02,3.,.2,.26,.3,'Piatră albă')
        arcas(f,k*(g+.04),y+.02,3.15)
    fereastra(f,0,y-.02,2.98,.5,1.02,b=.06)
    f.face([(.13*cos(i*pi/6),y-.03,4.24+.13*sin(i*pi/6)) for i in range(12)],'honey')
    fiala(f,0,y+.06,top+.05,.62,.12)
    sarpanta(Plot(t,0,0,0,pi/2),-1.6,2.5,-a,a,2.85,1.95,0.,.7)
    for k in (-1,1):
        turnulet(t,k*(a+.02),-1.72,1.5,3.35,.24,1.25,corbel=.5)
    for side,facing in ((1,pi/2),(-1,-pi/2)):
        g = Plot(t,0,0,0,facing)
        lo, hi = (-1.75,0.) if side > 0 else (0.,1.75)
        if side != s:
            fatada(g,lo+.12*(side > 0),hi-.12*(side < 0),a,3,2.85,dormers=(1.5,))


def rezalit(q, u, v, r=.52, h=2.95):
    """A half-round projection in the corner between wing and pavilion, under its own cone."""
    lathe(q,u,v,[(0.,r+.05),(.3,r+.05),(.32,r),(h,r)],'Piatră',16,pi/16)
    for z,o in ((1.02,.04),(2.0,.04),(h-.05,.1)):
        lathe(q,u,v,[(z-.03,r),(z-.02,r+o),(z+.04,r+o),(z+.05,r)],'Piatră albă',16,pi/16)
    lathe(q,u,v,[(h+.03,r+.12),(h+.2,r-.02),(h+1.7,.02)],'Ardezie',16,pi/16)
    lathe(q,u,v,[(h+1.62,.02),(h+1.7,.05),(h+1.8,.012)],'Aur',5)
    for k in (-2,-1,0,1,2):
        f = Plot(q,u,v,0.,k*pi/8)
        for z,w,t,kind in ((.44,.13,.42,'plata'),(1.16,.15,.74,'ogiva'),(2.2,.13,.42,'plata')):
            fereastra(f,0.,-r*.985,z,w,t,kind,b=.03,out=.03)


for s in (-1,1):
    turn_lateral(c,s*3.3)
    pavilion(c,s*7.4,s)
    rezalit(c,s*6.02,-.12)
    for u in (4.2,5.45):
        ochi(c,s*u,.62,3.42,1.22)
    for u in (1.35,2.):
        ochi(c,s*u,.42,4.05,1.29)
    for u,v,z,h in ((3.95,1.5,3.6,1.25),(5.2,1.62,3.4,1.2),(2.42,1.7,4.1,1.3),(1.3,2.1,3.8,1.6)):
        cos_fum(c,s*u,v,z,h)
    # Side wings and the rear of the palace.
    corp(c,*sorted((s*6.3,s*8.5)),2.4,8.4,0.,2.55,'Piatră')
    sarpanta(Plot(c,0,0,0,pi/2),2.3,8.4,*sorted((-s*6.3,-s*8.5)),2.55,1.5,0.,.8)
corp(c,-6.4,6.4,6.2,8.3,0.,2.4,'Piatră')
sarpanta(c,-6.5,6.5,6.2,8.3,2.4,1.25)
for u in (-5.6,-4.2,-2.9,2.9,4.2,5.6):
    lucarna(Plot(c,0,0),u,-6.2,2.4,.4,.5,.6)
for u in (-4.9,-3.5,3.5,4.9):
    cos_fum(c,u,7.4,3.1,1.05)
corp(c,-1.9,1.9,5.9,8.6,0.,2.9,'Piatră')
sarpanta(c,-1.9,1.9,5.9,8.6,2.9,1.6,.7,.7)
corp(c,-1.2,1.2,2.5,6.,0.,2.3,'Piatră')
sarpanta(Plot(c,0,0,0,pi/2),2.5,6.,-1.2,1.2,2.3,1.1)
flank = Plot(c,0,0,0,-pi/2)
fatada(flank,-8.3,-2.4,8.5,9,2.55,dormers=(1.5,4.5,7.5))


surface('Cadran','fff0c2',.41,.094,glow=.93)
surface('Email','1e405b',.281,.271,('2e6387',(16.,4.,14.),.011))


def cadran(f):
    """Three stained-glass dials. Enlarge the indices for the distant view,
    keeping the ratio between the two hands of the palace clock."""
    def disc(x,z,d,r,m,n=36):
        f.face([(x+r*cos(2*pi*i/n),-d,z+r*sin(2*pi*i/n)) for i in range(n)],m)

    f.block(0,0,0,1.116,.077,1.132,'Piatră albă')
    for d,r,m in ((.041,.522,'Soclu'),(.046,.486,'Email'),(.052,.446,'Aur'),
                  (.057,.424,'Cadran'),(.061,.281,'Email'),(.065,.251,'Cadran')):
        disc(0,0,d,r,m)
    for u in (-1,1):
        for v in (-1,1):
            disc(.411*u,.417*v,.056,.065,'Email',9)
            disc(.411*u,.417*v,.059,.031,'Aur',7)
    bars = {'I':((0,-1,0,1),),'V':((-.53,1,0,-1),(0,-1,.53,1)),
            'X':((-.54,1,.54,-1),(.54,1,-.54,-1))}
    for i,digits in enumerate(('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')):
        a = i*pi/6
        def pos(u,v,d=.072):
            return u*cos(a)+v*sin(a),-d,v*cos(a)-u*sin(a)
        for j,digit in enumerate(digits):
            u = (j-(len(digits)-1)*.5)*.036
            for x,z,X,Z in bars[digit]:
                f.tube(pos(u+.031*x,.349+.047*z),pos(u+.031*X,.349+.047*Z),.009,'Fontă',n=4)
        f.tube(pos(0,.113),pos(0,.24),.008,'Aur',n=4)
        f.face([pos(-.046,.158),pos(0,.084),pos(.046,.158),pos(0,.233)],'Email')
    for a,l in ((.994,.328),(-.941,.236)):
        f.tube(pos(0,-.057,.091),pos(0,l,.091),.023,'Fontă',.013,n=6)
    disc(0,0,.12,.039,'Aur',10)
    for s in (-1,1):
        # Frescoes sit between the white surround and the engaged columns.
        x = .692*s
        f.block(x,-.051,-.013,.247,.042,.991,'b48641')
        f.block(x,-.078,-.043,.212,.016,.87,'704c34')
        for j in (-1,1):
            f.tube((x+.033*j,-.102,-.133),(x+.057*j,-.102,-.413),.031,'f8e6bc',.02,n=5)
            f.tube((x+.063*j,-.109,.136),(x+.09*j,-.109,-.018),.031,'f5e6cc',.021,n=4)
        f.block(x,-.101,.079,.126,.031,.299,'f4ecdc')
        f.block(x,-.127,-.071,.146,.021,.051,'9f311f')
        f.block(x,-.103,.259,.084,.014,.119,'e4a16c')
        f.block(x,-.119,.331,.108,.014,.071,'332d2c')
        f.tube((x-.093*s,-.141,-.394),(x-.095*s,-.141,.387),.011,'Aur',n=4)


def donjon(q):
    """The clock tower: a fortified keep over the main door."""
    t = Plot(q,0.,-.15)
    a = 1.02
    corp(t,-a,a,-a,a,0.,5.75,'Piatră')
    corp(t,-a-.1,a+.1,-a-.1,a+.1,0.,.34,'Soclu')
    for z,o,h in ((2.5,.06,.08),(4.32,.06,.08),(5.62,.05,.08)):
        t.block(0,0,z,2*(a+o),2*(a+o),h,'Piatră albă')
    for i in (-1,1):
        for j in (-1,1):
            lathe(t,i*a,j*a,[(0.,.27),(2.5,.27),(2.6,.23),(5.6,.23)],'Piatră',8,pi/8)
            turnulet(t,i*(a+.03),j*(a+.03),5.75,7.,.27,1.2,corbel=.3)
    for k in range(4):
        f = Plot(t,0,0,0,k*pi/2)
        if k in (0,1,3):
            cadran(Plot(f,0,-a-.037,4.98))
        for i in range(7):
            f.block((i-3)*.3,-a-.12,5.72,.12,.26,.2,'Piatră albă')
        f.block(0,-a-.16,5.88,2*a+.5,.36,.12,'Piatră albă')
        for i in range(5):
            f.block((i-2)*.36,-a-.27,6.12,.22,.1,.38,'Piatră')
        fereastra(f,-.28,-.72,6.25,.26,.62,glass='reveal',b=.04)
        fereastra(f,.28,-.72,6.25,.26,.62,glass='reveal',b=.04)
        lucarna(f,0,.7,7.05,.36,.34,.5)
    f = Plot(t,0,0)
    corp(f,-.72,.72,-a-.3,-a,0.,1.9,'Piatră')
    f.face([(u,-a-.315,w) for u,w in ogiva(0,0.,.82,1.42,6)],'302624')
    rama(f,ogiva(0,0.,.76,1.36,6),ogiva(0,0.,1.06,1.58,6),-a-.3,'Piatră albă',.1)
    rama(f,ogiva(0,0.,1.04,1.56,6),ogiva(0,0.,1.19,1.716,6),-a-.386,'Soclu',.051)
    for s in (-1,1):
        f.block(.177*s,-a-.34,.396,.337,.023,.779,'timber')
        for k in range(3):
            f.block(.177*s,-a-.359,.14+.257*k,.25,.027,.184,'593424')
        f.block(.051*s,-a-.387,.384,.026,.029,.159,'Aur')
        for k in range(3):
            x = (.439+.084*k)*s
            lathe(f,x,-a-.441,[(0,.061),(.143,.059),(.194,.033),(.837,.036),(.889,.06)],'Piatră albă',7)
        fereastra(f,.163*s,-a-.367,.836,.263,.366,glass='honey',b=.022,out=.023)
        lathe(f,.691*s,-a-.534,[(.76,.032),(.817,.079),(.976,.069),(1.058,.013)],'opal',7)
    polygon(f,[(-.72,1.86),(.72,1.86),(0,2.62)],-a-.34,.3,'Piatră albă')
    polygon(f,[(-.46,1.93),(.46,1.93),(0,2.4)],-a-.36,.05,'Piatră')
    f.block(0,-a-.38,2.08,.2,.04,.24,'Aur')
    for i in (-1,1):
        f.block(i*.8,-a-.22,.95,.2,.32,1.9,'Piatră')
        fiala(f,i*.8,-a-.24,1.88,.8,.17)
        # The eagle spreads its wings over the door.
        wing = [(i*.03,2.86),(i*.16,2.92),(i*.44,3.12),(i*.36,2.86),(i*.2,2.7),(i*.05,2.68)]
        polygon(f,wing if i > 0 else wing[::-1],-a-.3,.05,'Bronz')
    lathe(f,0,-a-.28,[(2.58,.03),(2.66,.08),(2.86,.09),(2.95,.045),(3.03,.05),(3.08,.015)],'Bronz',6)
    fereastra(f,0,-a-.037,2.631,.997,1.584,glass='reveal',b=.077,out=.093)
    for j in (-1,0,1):
        fereastra(f,.293*j,-a-.091,2.662,.251,.97,glass='honey' if j==0 else 'Email',b=.031,out=.037)
    for r,y,m in ((.208,.109,'Piatră albă'),(.173,.123,'Email'),(.124,.132,'Cadran')):
        f.face([(r*cos(i*pi/12),-a-y,3.778+r*sin(i*pi/12)) for i in range(24)],m)
    for j in range(8):
        t0=j*pi/4
        f.tube((0,-a-.146,3.778),(.133*cos(t0),-a-.146,3.778+.133*sin(t0)),.013,'Aur',n=4)
    corp(t,-.72,.72,-.72,.72,5.7,7.05,'Piatră')
    t.block(0,0,7.06,1.6,1.6,.1,'Piatră albă')
    frieze(t,0,0,[(7.08,1.62,1.62),(7.26,1.42,1.42),(8.3,.52,.52)],'Ardezie')
    t.block(0,0,8.33,.62,.62,.06,'Plumb')
    frieze(t,0,0,[(8.36,.34,.34),(8.62,.34,.34)],'Piatră albă')
    frieze(t,0,0,[(8.62,.46,.46),(9.1,.02,.02)],'Ardezie')
    t.vertical(0,0,9.05,9.75,.018,'Fontă',n=5)


donjon(c)
p.draw('Palatul Culturii',0,0,0)
x, d, z = c.point(0.,-.15,9.72)
tricolour('Palatul Culturii • drapel',x,d,z,.95,('2b4f9e','f2c83a','c5342d'),-.1,vertical=True)
plots.reserve(*la(0.,3.),18.4,13.,turn,fixed=True)


group('12  •  Sfântul Nicolae Domnesc și Trei Ierarhi')
surface('Dantelă','f0d9a4',.72,texture=('d2ae72',(9,9,9),.006))
surface('Dantelă umbră','d3b47d',.8,texture=('ab8854',(9,9,9),.006))
city_bond(surface('Cărămidă','c98a68',.76,texture=('a5684b',(4,4,6),.006)),course=.06)
city_bond(surface('Smalț','6f8a5c',.42,texture=('4a6343',(5,5,9),.005)),course=.08)
eye = 0., -distance*cos(tilt)
rasarit = 2.96                              # altars look east, which is to the left and slightly away


def vede(x, d, a, least=.04):
    """Whether a wall at (x, d) with its front turned by a shows to the camera."""
    return (sin(a)*(eye[0]-x)-cos(a)*(eye[1]-d))/hypot(eye[0]-x,eye[1]-d) > least


def contur(west, east, b, side, r, off):
    """Plan of a Moldavian church, anticlockwise: a nave with an apse on both sides and the altar in the east."""
    def arc(u, v, r, a, e, n):
        return [(u+r*cos(a+(e-a)*i/n),v+r*sin(a+(e-a)*i/n)) for i in range(n+1)]
    s = atan2(b-off,sqrt(r*r-(b-off)**2))
    return ([(west,-b)]+arc(side,-off,r,pi+s,2*pi-s,8)+arc(east,0.,b,-pi/2,pi/2,10)
            +arc(side,off,r,s,pi-s,8)+[(west,b)])


def umfla(points, o):
    """Move an anticlockwise outline outwards by o."""
    out, n = [], len(points)
    for i,(u,v) in enumerate(points):
        a, b = points[i-1], points[(i+1)%n]
        p, q = (v-a[1],a[0]-u), (b[1]-v,u-b[0])
        P, Q = hypot(*p) or 1., hypot(*q) or 1.
        e, f = p[0]/P+q[0]/Q, p[1]/P+q[1]/Q
        k = 2*o/max(1.,e*e+f*f)
        out.append((u+e*k,v+f*k))
    return out


def brau(q, plan, z, h, o, m):
    """A moulding that runs all the way round."""
    rings(q,[[(u,v,w) for u,v in umfla(plan,e)] for w,e in ((z,0.),(z+.004,o),(z+h-.004,o),(z+h,0.))],m,False)


def pe_contur(q, plan, step, facing=True):
    """Frames at even steps along an outline, each with its front outwards."""
    for (u,v),(a,b) in zip(plan,plan[1:]+plan[:1]):
        L, t = hypot(a-u,b-v), atan2(b-v,a-u)
        n = max(1,round(L/step))
        x, d, _ = q.point((u+a)/2,(v+b)/2)
        if not vede(x,d,t+atan2(q.s,q.c),-.05):
            continue
        for i in range(n):
            e = (i+.5)/n
            yield Plot(q,u+(a-u)*e,v+(b-v)*e,0.,t), L/n


def cruce(q, u, v, z, h):
    q.block(u,v,z+h/2,.03,.03,h,'Aur')
    q.block(u,v,z+.62*h,.03,.5*h,.03,'Aur')


def turla(q, u, z, r, h, cone, wall, trim, roof, carved=False):
    """A slender lantern on a square and two crossed star bases."""
    frieze(q,u,0,[(z,2.5*r,2.5*r),(z+.36,2.5*r,2.5*r),(z+.46,2.1*r,2.1*r)],wall)
    q.block(u,0,z+.35,2.64*r,2.64*r,.05,trim)
    for a in (0.,pi/4):
        lathe(q,u,0,[(z+.36,1.56*r),(z+.72,1.56*r),(z+.8,1.2*r)],wall,4,a)
        lathe(q,u,0,[(z+.66,1.6*r),(z+.71,1.62*r)],trim,4,a)
    low, top = z+.76, z+.76+h
    lathe(q,u,0,[(low,r),(top,r)],wall,8,pi/8)
    rows = (.05,.16,.27,.38,.49,.6,.71,.82,.93) if carved else (.04,.8,.92)
    for t in rows:
        lathe(q,u,0,[(low+t*h-.012,r),(low+t*h-.01,1.05*r),(low+t*h+.02,1.05*r),(low+t*h+.022,r)],trim,8,pi/8,caps=False)
    for k in range(8):
        x, d, _ = q.point(u,0)
        if not vede(x,d,k*pi/4+atan2(q.s,q.c),-.05):
            continue
        f = Plot(q,u,0,0.,k*pi/4)
        y = -.924*r
        fereastra(f,0.,y-.012,low+.14*h,.24*r,.62*h,glass='reveal',b=.035,out=.03,m=trim)
        for s in (-1,1):
            f.block(s*.36*r,y,low+h/2,.06*r,.06,h,trim)
        if carved:
            for i in range(9):
                w = low+(rows[i]+.055)*h
                for s in (-1,1):
                    romb(f,s*.25*r,y-.004,w,.1*r,.1*h,trim)
    lathe(q,u,0,[(top-.04,r),(top,1.2*r),(top+.07,1.28*r),(top+.1,1.2*r)],trim,8,pi/8)
    lathe(q,u,0,[(top+.06,1.42*r),(top+.1,1.4*r),(top+.24,1.04*r),(top+.62*cone,.36*r),(top+cone,.015)],roof,8,pi/8)
    lathe(q,u,0,[(top+cone-.05,.012),(top+cone,.05),(top+cone+.05,.012)],'Aur',6)
    cruce(q,u,0,top+cone+.03,.32)


def romb(f, u, y, z, w, h, m, out=.028):
    """A carved boss with four facets."""
    p = [(u-w/2,y,z),(u,y,z-h/2),(u+w/2,y,z),(u,y,z+h/2),(u,y-out,z)]
    f.add(p,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],m)


def acoperis(q, west, east, b, side, r, off, z, rise, m, o=.13):
    """The nave under one ridge, and a cone over each apse that leans on it."""
    sarpanta(q,west,east,-b,b,z,rise,.55*b,0.,m,m,o)
    lathe(q,east,0,[(z-.03,b+o),(z+rise,.02)],m,20)
    for s in (-1,1):
        lathe(q,side,s*off,[(z-.03,r+o),(z+.72*rise,.02)],m,18)


p = city_parts()
q = Plot(p,*la(-7.7,-17.9),.04,rasarit,1.06)
plan = contur(-1.75,1.05,.66,.42,.5,.52)
H = 1.72
rings(q,[[(u,v,z) for u,v in umfla(plan,.05)] for z in (0.,.44)],'Piatră')
rings(q,[[(u,v,z) for u,v in plan] for z in (.4,H)],'Cărămidă')
brau(q,plan,.42,.07,.09,'Piatră albă')
brau(q,plan,1.26,.05,.05,'Piatră albă')
brau(q,plan,H-.1,.1,.09,'Piatră albă')
for i,(f,w) in enumerate(pe_contur(q,plan,.17)):
    # Two rows of niches under the eaves, with discs of glazed clay between them.
    f.face([(u,-.012,z) for u,z in ogiva(0.,1.33,.095,.18,3,.7)],'Piatră albă')
    for z in (1.21,1.57):
        f.face([(.045*cos(k*pi/3),-.02,z+.045*sin(k*pi/3)) for k in range(6)],('4a8a62','dba53a','8f4a2d','3f7399')[(i+round(z*7))%4])
for i,(f,w) in enumerate(pe_contur(q,plan,.36)):
    f.face([(u,-.012,z) for u,z in ogiva(0.,.52,.22,.62,4,.8)],'Piatră')
    if i%3 == 1:
        fereastra(f,0.,-.012,.62,.1,.44,glass=('cool','honey')[i%2],b=.03,out=.03)
acoperis(q,-1.75,1.05,.66,.42,.5,.52,H,1.12,'Smalț')
turla(q,.42,H+.5,.4,1.3,1.35,'Cărămidă','Piatră albă','Smalț')
f = Plot(q,-1.75,0,0,-pi/2)
f.face([(u,-.02,z) for u,z in ogiva(0.,.04,.34,.72,5)],'timber')
rama(f,ogiva(0.,.04,.34,.72,5),ogiva(0.,.04,.5,.84,5),-.01,'Piatră albă',.05)
p.draw('Sfântul Nicolae Domnesc',0,0,0)
plots.reserve(*la(-7.7,-17.9),4.4,2.9,rasarit,fixed=True)

p = city_parts()
q = Plot(p,*la(2.6,-21.4),.04,rasarit,1.06)
plan = contur(-2.05,1.15,.66,.5,.5,.5)
H = 1.72
rings(q,[[(u,v,z) for u,v in umfla(plan,.07)] for z in (0.,.2)],'Piatră')
rings(q,[[(u,v,z) for u,v in plan] for z in (.18,H)],'Dantelă umbră')
registers = [(.26,'patrat'),(.38,'romb'),(.5,'patrat'),(.62,'romb'),(.86,'romb'),(.98,'patrat'),(1.1,'romb'),(1.22,'patrat')]
for z,h,o,m in ((.18,.035,.05,'Dantelă'),(.3,.03,.03,'Dantelă'),(.42,.03,.03,'Dantelă'),(.54,.03,.03,'Dantelă'),
                (.68,.11,.07,'7f8d99'),(.91,.03,.03,'Dantelă'),(1.03,.03,.03,'Dantelă'),(1.15,.03,.03,'Dantelă'),
                (1.27,.035,.05,'Dantelă'),(1.6,.12,.1,'Dantelă')):
    brau(q,plan,z,h,o,m)
for i,(f,w) in enumerate(pe_contur(q,plan,.15)):
    for z,kind in registers:
        if kind == 'romb':
            romb(f,0.,-.006,z,.92*w,.088,'Dantelă')
        else:
            for s in (-1,1):
                romb(f,s*w/4,-.006,z,.46*w,.082,'Dantelă')
for i,(f,w) in enumerate(pe_contur(q,plan,.21)):
    # Arches in two rows close the carving under the eaves.
    f.face([(u,-.012,z) for u,z in ogiva(0.,1.33,.13,.26,3,.8)],'Piatră albă')
    f.face([(u,-.02,z) for u,z in ogiva(0.,1.34,.075,.19,3,.8)],'Dantelă umbră')
acoperis(q,-2.05,1.15,.66,.5,.5,.5,H,.8,'Plumb')
for u in (.5,-.95):
    turla(q,u,H+.2,.36,1.5,1.05,'Dantelă umbră','Dantelă','Plumb',True)
for s in (-1,1):
    f = Plot(q,0,0,0,0. if s < 0 else pi)
    for u in (-1.62,-.95,-.42):
        fereastra(f,-s*u if s > 0 else u,-.67,.36,.17,.82,glass='honey' if u < -1.5 else 'cool',b=.05,out=.05,m='Dantelă')
p.draw('Trei Ierarhi',0,0,0)
plots.reserve(*la(2.6,-21.4),4.8,2.9,rasarit,fixed=True)

p = city_parts()
q = Plot(p,*la(4.9,-17.),.04,turn-.05)      # the Gothic Hall
corp(q,-1.5,1.5,-.72,.72,0.,1.15,'Cărămidă')
corp(q,-1.55,1.55,-.77,.77,0.,.22,'Piatră')
for i in range(5):
    u = -1.2+.6*i
    fereastra(q,u,-.72,.36,.26,.62,glass=('honey','cool')[i%2],b=.05,out=.05)
    q.block(u+.3,-.76,.5,.12,.16,1.,'Piatră')
q.block(0,0,1.13,3.1,1.56,.08,'Piatră albă')
sarpanta(q,-1.5,1.5,-.72,.72,1.15,1.05,.35,.35,'Smalț')
q = Plot(p,*la(-11.4,-17.2),.04,turn+.1)     # Dosoftei House with its stone arcade
corp(q,-.95,.95,-.6,.8,0.,1.1,'Piatră')
for i in range(3):
    u = (i-1)*.6
    q.face([(a,-.615,b) for a,b in ogiva(u,.0,.4,.5,4,.55)],'reveal')
    rama(q,ogiva(u,0.,.4,.5,4,.55),ogiva(u,0.,.52,.58,4,.55),-.61,'Piatră albă',.05)
    fereastra(q,u,-.6,.68,.18,.28,'cruce',b=.035)
q.block(0,.1,.6,1.98,1.46,.05,'Piatră albă')
sarpanta(q,-.95,.95,-.6,.8,1.1,.85,.6,.6,'Olane',o=.16)
p.draw('Sala Gotică și Casa Dosoftei',0,0,0)
plots.reserve(*la(4.9,-17.),3.3,1.8,turn,fixed=True)
plots.reserve(*la(-11.4,-17.2),2.3,1.8,turn,fixed=True)


group('13  •  Case și străzi')
for name,tone,shade in (
        ('Ocru','ecc27a','cf9f58'), ('Crem','f3e2bd','d9c49a'), ('Roz','e6b39d','c9907a'), ('Alb','f8f1e1','ddd2bd'),
        ('Verde','cdd6b4','a7b38c'), ('Gri','d9d2c7','b7ada1'), ('Piersică','efc39a','d09f74'), ('Albastru','c3d0d2','9aacb1'),
        ('Tablă roșie','a4533f','7f3c2f'), ('Tablă brună','85584a','624037'), ('Tablă verde','7f9b84','5b7763'),
        ('Tablă gri','8b9197','697178'), ('Bitum','a39d97','85807c'), ('Beton','d8d0c2','b8ae9f')):
    surface(name,tone,.74,texture=(shade,(2.4,2.6,2.9),.009))
city_bond(surface('Olane roșii','bd6242',.7,texture=('8d422e',(4,4,9),.006)),course=.09)
zid = ('Ocru','Crem','Roz','Alb','Verde','Gri','Piersică','Crem','Albastru','Alb')
tabla = ('Tablă roșie','Tablă roșie','Tablă brună','Olane roșii','Olane','Tablă verde','Tablă gri','Olane roșii')
camere = panes+('honey',)


def geam(f, u, y, z, w, h, trim, glass=None, rich=True):
    k = .032
    f.face([(u-w/2-k,y-.012,z-k),(u+w/2+k,y-.012,z-k),(u+w/2+k,y-.012,z+h+k),(u-w/2-k,y-.012,z+h+k)],trim)
    f.face([(u-w/2,y-.022,z),(u+w/2,y-.022,z),(u+w/2,y-.022,z+h),(u-w/2,y-.022,z+h)],glass or look.choice(camere))
    if rich:
        f.block(u,y-.03,z+h+.05,w+.12,.07,.035,trim)
        f.block(u,y-.026,z+h/2,.018,.012,h,trim)


def casa(p, x, d, w, l, h, floors, wall, roof, a=0., style='hip', rise=.5, *, z=.04, shop=False, attic=0,
         stacks=1, trim='Piatră albă', rich=True):
    """A plastered town house, w x l on plan and h to the eaves. Only walls in sight have windows."""
    q = Plot(p,x,d,z,a)
    s, m, n = h/floors, w/2, l/2
    q.block(0,0,h/2,w,l,h,wall)
    q.block(0,0,.07,w+.04,l+.04,.14,'Soclu')
    for side in range(4):
        if not vede(x,d,a+side*pi/2):
            continue
        span, out = (l,m) if side%2 else (w,n)
        f, bays = Plot(q,0,0,0,side*pi/2), max(2,round(span/.5))
        t = span/bays
        for j in range(floors):
            for i in range(bays):
                u = (i+.5)*t-span/2
                if shop and j == 0 and side == 0:
                    f.face([(u+e*.4*t,-out-.0235,b) for e,b in ((-1,.07),(1,.07),(1,.66*s),(-1,.66*s))],
                           look.choice(('honey','amber','cool','honey','smoke')))
                    if look.random() < .45:
                        tint = look.choice(('b8402f','2f6a58','e3b04a','3f5f8a','f1e6d2'))
                        f.face([(u-.44*t,-out-.03,.82*s),(u-.44*t,-out-.26,.68*s),(u+.44*t,-out-.26,.68*s),(u+.44*t,-out-.03,.82*s)],tint)
                else:
                    geam(f,u,-out,(j+.26)*s,min(.21,.44*t),.5*s,trim,rich=rich)
        if floors > 1:
            f.block(0,-out,.97*s,span+.04,.07,.05,trim)
        for e in (-1,1):
            f.block(e*(span/2-.038),-out,h/2,.1,.054,h,trim)
    q.block(0,0,h-.03,w+.14,l+.14,.09,trim)
    if style == 'flat':
        q.block(0,0,h+.05,w+.04,l+.04,.12,trim)
        q.block(0,0,h+.115,w-.1,l-.1,.02,'Bitum')
        return
    if style == 'mansard':
        frieze(q,0,0,[(h,w+.1,l+.1),(h+.7*rise,w-.32,l-.32),(h+rise,.4*w,.06)],roof)
    else:
        e = 0. if style == 'gable' else min(.9*n,.8*m)
        sarpanta(q,-m,m,-n,n,h,rise,e,e,roof,wall,.08)
    for i in range(attic):
        u = ((i+.5)/attic-.5)*(w-.5)
        if style == 'mansard':
            geam(q,u,-n+.02,h+.16*rise,.17,.46*rise,trim,rich=False)
            q.block(u,-n+.16,h+.4*rise,.24,.34,.05,roof)
        else:
            ochi(q,u,-.62*n,h+.38*rise,rise/n,.17)
    for i in range(stacks):
        u = (.3 if i else -.28)*w*look.uniform(.7,1.2)
        q.block(u,look.uniform(.05,.3)*l,h+.8*rise,.12,.17,.62*rise+.2,look.choice(('Crem','Olane','Alb')))


def bloc(p, x, d, w, l, floors, wall, band, a=0., *, z=.04, s=.42, shop=True):
    """An apartment slab of the seventies: windows and loggias in turn, stair heads on the flat roof."""
    q = Plot(p,x,d,z,a)
    h, m, n = floors*s, w/2, l/2
    q.block(0,0,h/2,w,l,h,wall)
    for side in range(4):
        if not vede(x,d,a+side*pi/2):
            continue
        span, out = (l,m) if side%2 else (w,n)
        f = Plot(q,0,0,0,side*pi/2)
        bays = max(1,round(span/(.5 if side%2 == 0 else .75)))
        t = span/bays
        for j in range(floors):
            if shop and j == 0:
                f.block(0,-out-.05,.9*s,span+.06,.16,.07,'Beton')
                for i in range(bays):
                    u = (i+.5)*t-span/2
                    f.face([(u+e*.43*t,-out-.02,b) for e,b in ((-1,.05),(1,.05),(1,.78*s),(-1,.78*s))],look.choice(('honey','cool','amber','honey','smoke')))
                continue
            for i in range(bays):
                u = (i+.5)*t-span/2
                if side%2 == 0 and i%4 in (1,2):
                    f.face([(u+e*.47*t,-out-.012,b) for e,b in ((-1,(j+.1)*s),(1,(j+.1)*s),(1,(j+.94)*s),(-1,(j+.94)*s))],look.choice(('reveal','smoke','reveal','honey')))
                    f.block(u,-out-.07,(j+.23)*s,t-.008,.14,.4*s,band)
                else:
                    geam(f,u,-out,(j+.3)*s,.52*t if side%2 == 0 else .2,.44*s,'Alb',rich=False)
        if side%2 == 0:
            for i in range(bays+1):
                if i%4 in (1,3):
                    f.block(i*t-span/2,-out-.07,h/2+.5*s*shop,.05,.16,h-s*shop,wall)
    e = look.uniform(0.,.03)                 # neighbours of one height do not share a roof plane
    q.block(0,0,h+.05+e/2,w+.08,l+.08,.14+e,'Beton')
    q.block(0,0,h+.125+e,w-.08,l-.08,.02,'Bitum')
    for i in range(max(1,round(w/2.6))):
        u = ((i+.5)/max(1,round(w/2.6))-.5)*w
        q.block(u,.1*l,h+.28,.62,.55*l,.34,wall)
        q.block(u,.1*l,h+.47,.7,.55*l+.08,.05,'Beton')


def front(p, A, B, *, w=(1.7,2.7), l=(1.45,1.8), h=(1.15,1.72), setback=.22, inset=(0.,0.), shop=0., gaps=.05,
          styles=('hip','hip','gable','hip','mansard'), slabs=0.):
    """Houses side by side from A to B on the plan. The street is on the right hand."""
    t, at = atan2(B[1]-A[1],B[0]-A[0]), inset[0]
    long, last = hypot(B[0]-A[0],B[1]-A[1])-inset[1], None
    while at < long-.9:
        block = slabs and look.random() < slabs and long-at > 4.
        wide = look.uniform(3.4,5.2) if block else look.uniform(*w)
        if long-at-wide < 1.1:
            wide = long-at
        deep = look.uniform(1.35,1.6) if block else look.uniform(*l)
        u, v = at+wide/2, setback+deep/2
        q, r = A[0]+u*cos(t)-v*sin(t), A[1]+u*sin(t)+v*cos(t)
        at += wide+(look.uniform(.5,1.2) if look.random() < gaps else .02)
        x, d = la(q,r)
        if abs(x) > 25.5-.17*d or not plots.fits(x,d,wide-.1,deep-.1,t+turn):
            continue
        plots.reserve(x,d,wide,deep,t+turn,fixed=True)
        if block:
            bloc(p,x,d,wide,deep,look.choice((4,5,5,6)),look.choice(('Alb','Crem','Gri','Piersică')),
                 look.choice(('Alb','Ocru','Roz','Verde','Albastru')),t+turn,shop=shop > 0)
            continue
        style, tall = look.choice(styles), look.uniform(*h)
        wall = look.choice([m for m in zid if m != last])
        last = wall
        casa(p,x,d,wide,deep,tall,max(2,round(tall/.52)),wall,look.choice(tabla),t+turn,style,
             deep*look.uniform(.26,.42)*(1.25 if style == 'mansard' else 1.),shop=look.random() < shop,
             attic=look.choice((0,0,1,2)) if style != 'mansard' else max(1,round(wide/.8)),stacks=look.choice((1,1,2)))


curti = []                                  # open ground in the yards, for the trees


def insula(name, corners, seed, yards=5, **kind):
    """A block of houses round its yard. Corners of the plan run anticlockwise from the near left one."""
    global look
    keep, look = look, Random(seed)
    if all(abs(la(*q)[0]) > 27-.2*la(*q)[1] for q in corners):
        look = keep
        return
    teren('Gravel',corners,.04,'Bordură')
    cp, cq = sum(p for p,_ in corners)/4, sum(q for _,q in corners)/4
    teren('Continuous park',[(cp+(p-cp)*.62,cq+(q-cq)*.62) for p,q in corners],.055,'Gazon')
    p, (a,b,c_,d) = city_parts(), corners
    front(p,a,b,**kind)
    front(p,c_,d,**kind)
    front(p,b,c_,inset=(1.9,1.9),**kind)
    front(p,d,a,inset=(1.9,1.9),**kind)
    for _ in range(yards):
        # Low wings and sheds at the back.
        e, f = look.uniform(.2,.8), look.uniform(.2,.8)
        u = tuple((a[i]*(1-e)+b[i]*e)*(1-f)+(d[i]*(1-e)+c_[i]*e)*f for i in (0,1))
        x, d_ = la(*u)
        w, l, t = look.uniform(1.1,1.8), look.uniform(.9,1.2), turn+look.choice((0.,pi/2))
        if plots.fits(x,d_,w+.3,l+.3,t):
            plots.reserve(x,d_,w,l,t,fixed=True)
            casa(p,x,d_,w,l,look.uniform(.55,1.),1 if look.random() < .5 else 2,look.choice(zid),look.choice(tabla),t,
                 'gable',.3*l,rich=False)
    p.draw(name,0,0,0)
    curti.append(corners)
    look = keep


stanga, dreapta = axa-1.95, axa+1.95
for k,(a,b) in enumerate(((-33.4,-23.1),(-44.6,-35.),(-56.4,-46.2),(-68.,-58.))):
    insula('Ștefan cel Mare • est',[(-12.4,a),(stanga,a),(stanga,b),(-12.2,b+.4)],60+k,shop=.8)
    insula('Lăpușneanu',[(-23.4,a-.6),(-13.8,a-.2),(-13.6,b+.3),(-23.,b+.6)],70+k,slabs=.35)
    insula('Târgu Cucului',[(-34.,a-1.),(-24.8,a-.6),(-24.4,b+.6),(-34.,b+1.)],80+k,slabs=.5)
for k,(a,b) in enumerate(((-38.4,-27.8),(-50.,-39.8),(-62.,-51.4))):
    insula('Ștefan cel Mare • vest',[(dreapta,a),(9.4,a),(9.6,b),(dreapta,b)],90+k,shop=.8)
    insula('Sfântul Andrei',[(10.9,a),(20.4,a+.4),(20.6,b+.4),(11.1,b)],100+k,slabs=.35)
    insula('Costache Negri',[(21.9,a+.4),(31.,a+.8),(31.,b+.8),(22.1,b+.4)],110+k,slabs=.5)


insula('Strada Palat',[(11.1,-26.6),(20.4,-26.2),(20.6,-19.4),(11.1,-19.4)],131,yards=2,h=(.95,1.25))
insula('Strada Palat • vest',[(21.9,-26.2),(31.,-25.8),(31.,-19.4),(22.1,-19.4)],132,yards=2,h=(.95,1.25))

p = city_parts()
teren('Continuous park',[(-12.6,-22.4),(-3.8,-22.4),(-3.8,-14.4),(-12.6,-14.4)],.02,'Gazon')
teren('Plain',[(-10.6,-19.5),(-9.6,-20.3),(-5.6,-20.3),(-4.7,-19.4),(-4.7,-16.6),(-5.6,-15.7),(-9.4,-15.7),(-10.6,-16.4)],.036,'Dale')
teren('Plain',[(-4.7,-18.4),(-3.6,-18.4),(-3.6,-17.4),(-4.7,-17.4)],.036,'Dale')
teren('Plain',[(.4,-27.3),(9.3,-27.3),(9.3,-14.4),(.4,-14.4)],.02,'Dale')
teren('Continuous park',[(.7,-27.),(9.,-27.),(9.,-24.2),(.7,-24.2)],.036,'Gazon')
teren('Continuous park',[(6.6,-23.4),(9.,-23.4),(9.,-18.4),(6.6,-18.4)],.036,'Gazon')
teren('Continuous park',[(.7,-16.9),(2.6,-16.9),(2.6,-14.7),(.7,-14.7)],.036,'Gazon')
teren('Continuous park',[(-34.,-21.8),(-14.4,-21.8),(-14.4,-14.4),(-34.,-14.4)],.02,'Gazon')
teren('Plain',[(-34.,-18.4),(-14.4,-18.4),(-14.4,-17.7),(-34.,-17.7)],.036,'Dale')
teren('Continuous park',[(11.1,-18.8),(31.,-18.8),(31.,-14.8),(11.1,-14.8)],.02,'Gazon')


pier_ends = set()


def zid_jos(a, b, h=.2, m='Piatră'):
    """A low wall with a coping between two points of the plan."""
    x0, d0 = la(*a)
    x1, d1 = la(*b)
    q, l = Plot(p,(x0+x1)/2,(d0+d1)/2,0.,atan2(d1-d0,x1-x0)), hypot(x1-x0,d1-d0)
    q.block(0,0,h/2,l,.09,h,m)
    q.block(0,0,h+.015,l+.03,.13,.03,'Piatră albă')
    spans = max(1, round(l/1.1))
    for i in range(spans+1):
        if i in (0,spans):
            end = a if i == 0 else b
            if end in pier_ends:
                continue
            pier_ends.add(end)
        q.block(-l/2+l*i/spans,0,.5*h+.06,.13,.13,h+.12,m)


for a,b in (((-12.6,-14.4),(-3.8,-14.4)),((-3.8,-14.4),(-3.8,-17.3)),((-3.8,-18.5),(-3.8,-22.4)),((-12.6,-22.4),(-12.6,-18.8)),
            ((.4,-14.4),(9.3,-14.4)),((.4,-14.4),(.4,-20.4)),((.4,-22.),(.4,-27.3)),((9.3,-27.3),(9.3,-14.4))):
    zid_jos(a,b)
p.draw('Curtea bisericilor',0,0,0)


group('14  •  Statuia lui Ștefan cel Mare')
def lant(q, points, m, n=7):
    """A limb through (u, v, w, radius) points."""
    for a,b in zip(points,points[1:]):
        q.tube(a[:3],b[:3],a[3],m,b[3],n)


def voievod(q, m='Bronz'):
    """Stephen the Great on a walking horse, looking towards -v with the mace in his hand."""
    lant(q,[(0,.36,.63,.09),(0,.24,.63,.15),(0,0.,.61,.14),(0,-.18,.65,.15),(0,-.3,.72,.1)],m,9)
    lant(q,[(0,-.2,.7,.13),(0,-.32,.94,.08),(0,-.36,1.02,.06)],m)
    lant(q,[(0,-.33,1.04,.065),(0,-.48,.88,.036)],m,6)
    for leg in (((.07,-.22,.58,.06),(.08,-.42,.48,.036),(.08,-.4,.27,.03)), ((-.07,-.22,.58,.06),(-.07,-.24,.3,.036),(-.07,-.24,0.,.034)),
                ((.09,.24,.58,.085),(.09,.36,.32,.042),(.09,.3,0.,.034)), ((-.09,.24,.58,.085),(-.09,.24,.32,.042),(-.09,.14,0.,.034))):
        lant(q,leg,m,6)
    lant(q,[(0,.36,.68,.045),(0,.48,.5,.055),(0,.46,.2,.012)],m,6)
    lant(q,[(0,.04,.74,.1),(0,.04,1.02,.12),(0,.04,1.1,.05),(0,.03,1.13,.058),(0,.02,1.22,.06)],m,8)
    lathe(q,0,.02,[(1.22,.066),(1.27,.08),(1.31,.02)],m,6)
    for s in (-1,1):
        lant(q,[(s*.1,.02,.76,.06),(s*.17,-.1,.56,.045),(s*.17,-.04,.36,.036)],m,6)
    lant(q,[(.12,.04,1.04,.045),(.2,-.05,.88,.034),(.07,-.2,.88,.026)],m,6)
    lant(q,[(-.12,.04,1.04,.045),(-.24,-.02,.86,.034),(-.27,-.18,.94,.026)],m,6)
    lant(q,[(-.27,-.12,.88,.016),(-.27,-.3,1.14,.016),(-.27,-.34,1.2,.05),(-.27,-.38,1.24,.02)],m,6)
    q.add([(-.13,.1,1.06),(.13,.1,1.06),(.25,.4,.6),(-.25,.4,.6)],[(0,1,2,3),(3,2,1,0)],m)


p = city_parts()
q = Plot(p,*la(0.,-8.8),.03,turn-.2)
for w,l,z in ((1.9,2.6,.05),(1.55,2.25,.13),(1.2,1.9,.21)):
    q.block(0,0,z,w,l,.1,'Piatră')
frieze(q,0,0,[(.26,.92,1.52),(.36,.74,1.34),(1.06,.66,1.24),(1.1,.84,1.42),(1.19,.84,1.42)],'Marmură')
for s in (-1,1):
    q.block(s*.36,0,.7,.03,.9,.38,'Bronz')
    q.tube((s*1.2,-.75,.2),(s*1.2,-1.4,.32),.075,'Bronz',.05,8)
    q.block(s*1.2,-.6,.12,.1,.7,.07,'Fontă')
    for e in (-1,1):
        q.tube((s*1.2+e*.12,-.9,.17),(s*1.2+e*.15,-.9,.17),.16,'Fontă',n=10)
q.block(0,-.68,.74,.36,.03,.2,'Bronz')
voievod(Plot(q,0,.02,1.19,0,.8))
p.draw('Ștefan cel Mare',0,0,0)

p = city_parts()
flori = (('d8433a','f0c23c','f4efe6'),('c43f78','f4efe6','8e5aa8'))
for s in (-1,1):
    for a,b in (((s*2.,-9.45),(s*7.,-9.45)),((s*1.3,-4.75),(s*7.,-4.75))):
        t, n = atan2(b[1]-a[1],b[0]-a[0]), round(hypot(b[0]-a[0],b[1]-a[1])/.17)
        for j in range(3):
            for i in range(n):
                k = (i+.5)/n
                x, d = la(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k+(j-1)*.16)
                p.block(x,d,.09,.12,.12,look.uniform(.05,.1),flori[s > 0][(i//4+j)%3])
        x, d = la((a[0]+b[0])/2,(a[1]+b[1])/2+.32)
        Plot(p,x,d,.05,turn).block(0,0,.07,abs(b[0]-a[0]),.12,.14,'4f7436')
    for v in (-8.6,-7.4,-6.2):
        # Clipped cones along the way to the main door.
        x, d = la(s*(1.75 if v > -7 else 2.15),v)
        lathe(p,x,d,[(.05,.05),(.1,.2),(.62,.02)],'4a7038',8)
p.draw('Piața Palatului • flori',0,0,0)


group('15  •  Tramvaie și mașini')
sina = [(-46.,-12.42),(6.6,-12.42)]
sina += [(6.6+4.5*sin(a),-7.92-4.5*cos(a)) for a in (.3,.6,.9,1.2,1.5)]
sina += [(11.1,q) for q in (-7.,0.,11.)]
road, wire = city_parts(), city_parts()
tramway(road,wire,[la(*q) for q in sina],
        [(s*.33,.03,.5,'Linie') for s in (-1,1)]+[(s*.33+e*.085,.042,.03,'Fontă') for s in (-1,1) for e in (-1,1)],
        (-.33,.33),.86,wire_mat='Fontă',wire_radius=.007)
road.draw('Road bed',0,0,0)


def stalp(p_, q_, reach, z=.92):
    """A pole of the tramway with its arm over both tracks."""
    q = Plot(wire,*la(p_,q_),0.,turn)
    q.vertical(0,0,0.,z+.1,.024,'Fontă',.016,5)
    q.tube((0,0,z),(*reach,z),.01,'Fontă',n=4)


for u in (-20.,-15.4,-10.8,-6.2,-3.,2.2,5.6):
    stalp(u,-11.45,(0,-1.3))
for v in (-5.,-.4,4.2,8.6):
    stalp(12.1,v,(-1.35,0))
wire.draw('Tramvai • fire',0,0,0)


def tramvai(p, x, d, a, length=3.4, low='b8322b', high='f3ecdd'):
    """An articulated tram along its own u axis."""
    p, n, w = Plot(p,x,d,.02,a,1.3), 5, .13
    for i in range(n):
        lo, hi = -length/2+i*length/n+.02, -length/2+(i+1)*length/n-.02
        nose0, nose1 = .1*(i == 0), .1*(i == n-1)
        for z0,z1,out,m,cut in ((.03,.07,.94,'Fontă',0.),(.07,.17,1.,low,0.),(.17,.29,.985,'honey' if i%2 else 'cool',.6),
                                (.29,.34,1.,high,1.),(.34,.38,.8,'d9dcdf',1.)):
            a0, a1 = lo+nose0*(z0 > .1)*cut, hi-nose1*(z0 > .1)*cut
            rings(p,[[(a0,-w*out,z),(a1,-w*out,z),(a1,w*out,z),(a0,w*out,z)] for z in (z0,z1)],m)
        for k in (.25,.5,.75):
            for s in (-1,1):
                p.block(lo+(hi-lo)*k,s*w,.23,.03,.012,.12,high)
        if i < n-1:
            p.block(hi+.02,0,.19,.05,.2,.24,'Fontă')
    p.tube((0,-.04,.37),(.16,0,.5),.008,'Fontă',n=4)
    p.tube((.16,0,.5),(.02,0,.63),.008,'Fontă',n=4)
    p.block(.02,0,.635,.03,.2,.012,'Fontă')
    for s in (-1,1):
        p.block(s*(length/2+.01),0,.12,.02,.16,.03,'opal')


p = city_parts()
for u,v,a,low in ((.7,-12.75,0.,'b8322b'),(-16.4,-12.09,0.,'b8322b'),(10.77,1.6,pi/2,'2f6d8c')):
    tramvai(p,*la(u,v),turn+a,low=low)
p.draw('Tramvai',0,0,0)


def masina(p, x, d, a, paint, k=1.5):
    q = Plot(p,x,d,.02,a,k)
    rings(q,[[(x*c,y*c,z) for x,y in ((-.2,-.08),(.2,-.08),(.2,.08),(-.2,.08))] for z,c in ((.03,.94),(.06,1.),(.1,.98))],paint)
    rings(q,[[(x,y,z) for x,y in r] for z,r in ((.1,((-.15,-.07),(.09,-.07),(.09,.07),(-.15,.07))),
          (.155,((-.11,-.058),(.03,-.058),(.03,.058),(-.11,.058))))],'cool')
    q.block(-.04,0,.158,.14,.11,.008,paint)
    q.block(0,0,.03,.31,.17,.05,'Fontă')
    for y in (-.05,.05):
        q.block(.198,y,.075,.012,.03,.022,'opal')
        q.block(-.198,y,.075,.012,.03,.022,'c0392b')


vopsea = ('b8322b','e8e4dc','31475f','8d959c','2c3136','d9a43a','5f7f8c','efece6','f4f1ea','6f1f24')
trafic = [(u,-11.62,pi) for u in (-24.,-19.6,-11.2,-9.6,4.9,7.6)]+[(u,-13.32,0.) for u in (-21.,-17.4,-8.8,-2.4,3.7,8.9,14.,18.3)]
trafic += [(12.,v,pi/2) for v in (-15.4,-5.2,-3.6,4.4,8.)]+[(10.35,v,-pi/2) for v in (-21.4,-17.2,-1.8,6.4,-26.,-34.4)]
trafic += [(-13.05+look.uniform(-.1,.1),v,look.choice((-pi/2,pi/2))) for v in (-25.,-28.6,-31.4,-37.,-42.,-47.6)]
trafic += [(21.3,v,pi/2) for v in (-30.,-36.,-44.)]
for a,b in ((-34.2,(-12.,-4.)),(-45.4,(-11.6,-4.2)),(-39.1,(.6,9.)),(-50.7,(1.,9.)),(-22.85,(-20.,-13.8))):
    trafic += [(look.uniform(*b),a+look.choice((-.22,.22)),look.choice((0.,pi))) for _ in range(3)]
p = city_parts()
for u,v,a in trafic:
    masina(p,*la(u,v),turn+a,look.choice(vopsea))
p.draw('Mașini',0,0,0)


group('16  •  Palas, hotelul și teatrul')
town = bd.City('Podu Roș',488,near=26.,far=108.,top=.402,level=0.,turn=.32,shrink=.36,cell=(7.2,6.),
               storey=.42,pitch=.31,street=.62,haze=(.05,.5),paint=62.,start=-10.)
town.reserve(*la(1.,-1.),25.4,25.,turn)
town.reserve(0.,-46.,96.,64.)
town.reserve(-.5,19.5,24.,15.5)
for x,d,h,w,l in ((-9.6,24.4,4.5,2.3,1.7),(-13.2,20.4,5.2,2.4,1.8),(-13.6,26.2,4.,2.6,1.5)):
    town.put(bd.skyscraper(h,w,l,style='glass',pitch=.3,storey=.44),x,d,.2,name='Palas • United Business Center')
    plots.reserve(x,d,w+.9,l+.9,.2,fixed=True)
p = city_parts()
q = Plot(p,*la(-17.6,1.6),.0,turn)
corp(q,-4.,4.,-5.,5.,0.,1.75,'Alb')
corp(q,-4.05,4.05,-5.05,5.05,0.,.12,'Soclu')
for side,(span,out) in enumerate(((8.,5.),(10.,4.),(8.,5.),(10.,4.))):
    if side == 2:
        continue
    f = Plot(q,0,0,0,side*pi/2)
    n = round(span/.62)
    for i in range(n):
        u = (i+.5)*span/n-span/2
        f.face([(u+e*.25,-out-.02,b) for e,b in ((-1,.12),(1,.12),(1,.62),(-1,.62))],look.choice(('honey','cool','amber','honey')))
        geam(f,u,-out,.82,.34,.68,'Piatră',rich=False)
    f.block(0,-out-.12,.72,span+.2,.26,.07,'Piatră')
    f.block(0,-out,1.78,span+.1,.12,.12,'Piatră')
corp(q,-3.4,3.4,-4.3,4.3,1.75,2.1,'Piatră')
rings(q,[[(u,v,z) for u,v in ((-a,-3.6),(a,-3.6),(a,3.6),(-a,3.6))] for z,a in ((2.1,1.3),(2.45,1.1),(2.62,.5))],'cool')
p.draw('Palas Mall',0,0,0)
town.reserve(*la(-17.4,.6),14.,15.6,turn)

p = city_parts()
q = Plot(p,*la(16.2,-2.6),.04,turn)          # Hotel International
corp(q,-2.3,2.3,-1.5,1.6,0.,.85,'Piatră albă')
corp(q,-1.75,1.75,-.72,.72,.85,5.5,'Alb')
for k in (0,1,3):
    span, out = ((3.5,.72),(1.44,1.75))[k%2]
    f = Plot(q,0,0,0,k*pi/2)
    for j in range(10):
        n = 8 if k == 0 else 2
        for i in range(n):
            geam(f,(i+.5)*span/n-span/2,-out,.98+.44*j,.26,.28,'Gri',rich=False)
        if k == 0:
            f.block(0,-out-.02,1.34+.44*j,span,.05,.07,'Ocru')
for i in range(8):
    u = (i-3.5)*.56
    q.face([(u+e*.24,-1.52,b) for e,b in ((-1,.08),(1,.08),(1,.68),(-1,.68))],look.choice(('honey','amber','cool')))
corp(q,-1.9,1.9,-.86,.86,5.5,5.62,'Piatră')
corp(q,-1.3,1.3,-.6,.6,5.62,5.98,'cool')
corp(q,-1.36,1.36,-.66,.66,5.98,6.06,'Piatră')
q = Plot(p,*la(16.4,-9.),.04,turn)           # Luceafărul Theatre
corp(q,-2.6,2.6,-1.6,1.8,0.,1.35,'Alb')
corp(q,-1.3,1.7,.1,1.7,1.35,2.5,'Piatră')
for i in range(13):
    q.block((i-6)*.42,-1.68,.8,.09,.2,1.3,'Piatră albă')
for i in range(12):
    u = (i-5.5)*.42
    q.face([(u-.16,-1.61,.1),(u+.16,-1.61,.1),(u+.16,-1.61,1.15),(u-.16,-1.61,1.15)],look.choice(('honey','cool','honey','smoke')))
corp(q,-2.75,2.75,-1.85,-1.5,1.3,1.5,'Piatră')
p.draw('Hotel International și Teatrul Luceafărul',0,0,0)
town.reserve(*la(16.2,-5.6),7.4,14.,turn)

group('17  •  Grădina Palas')
mesh('Continuous park',[xyz(x,d,.02) for x,d in ((-10.9,8.),(9.6,11.4),(10.6,27.),(-15.6,27.),(-15.6,18.6),(-11.4,18.))],[tuple(range(6))],'Gazon')
lac = [(-4.6+4.2*cos(a)*(1+.12*sin(2*a)),23.2+2.2*sin(a)*(1+.15*cos(3*a))) for a in (i*pi/16 for i in range(32))]
mesh('Lacul Palas',[xyz(x,d,.05) for x,d in lac],[tuple(range(32))],'Fjord')
p = city_parts()
for i,((x0,d0),(x1,d1)) in enumerate(zip(lac,lac[1:]+lac[:1])):
    a = atan2(d1-d0,x1-x0)
    Plot(p,(x0+x1)/2,(d0+d1)/2,0.,a).block(0,-.1,.05,hypot(x1-x0,d1-d0)+.06,.24,.12+.012*(i%2),'Piatră albă')
q = Plot(p,-4.6,23.2,.04,.42)                # the footbridge crosses at a gazebo
q.block(0,0,.16,6.2,.3,.06,'Dale')
for s in (-1,1):
    q.block(0,s*.15,.3,6.2,.02,.02,'Fontă')
    for i in range(21):
        q.block((i-10)*.3,s*.15,.24,.015,.015,.14,'Fontă')
lathe(q,0,0,[(.1,.62),(.22,.62)],'Dale',8)
for i in range(8):
    q.vertical(.5*cos(i*pi/4),.5*sin(i*pi/4),.2,.95,.03,'Piatră albă',n=5)
lathe(q,0,0,[(.95,.62),(1.,.62),(1.5,.03)],'Tablă roșie',8)
p.draw('Grădina Palas • pod',0,0,0)

group('18  •  Orașul din vale')
town.river([(-60.,45.),(-20.,42.5),(0.,41.),(18.,39.5),(60.,36.)],2.4,drop=.2)
town.avenue([(12.6,27.),(11.6,44.),(10.4,66.),(9.4,104.)],1.5)
town.put(bd.church(4.6,2,wall='white',cap='bdc3c4',roof='slate',head='dome',crossing='dome'),*town.spot(3.4,.436),.9,name='Mănăstirea Frumoasa',flood=.35)
town.put(bd.church(4.4,1,wall='white',cap='copper',roof='copper',head='helm'),*town.spot(-3.6,.43),.2,name='Mănăstirea Socola',flood=.35)
town.put(bd.chimney(6.,bands='c2503a'),*town.spot(15.6,.428),name='CUG')


def zona(x, d):
    """Old streets beside the palace, the estates of Podu Roș and Nicolina, gardens under the hills."""
    k = int(abs(3.7*x+1.9*d)//9)
    if d < 24.:
        return ('quarter','estate','quarter','villas')[k%4] if x > 0 else ('quarter','villas','estate')[k%3]
    return ('quarter','villas','estate','park','quarter','estate')[k%6] if d < 62. else ('villas','copse','quarter','villas','estate','villas')[k%6]


town.fill(zona,walls=('efe3cd','e9d2ac','f4eee0','dfc7a6','d9d8cc','e3bfa0'),roofs=('b0563c','9a4a38','8d8f92','a8654a'),
          roof=('hip','flat','gable'),slabs=(4,4,5,6,8),parks=.1,lamps=0,leafy=1.15,where=lambda x,d: d > -11.)

group('19  •  Colinele Iașilor')
bd.air(day='9dbbe0',evening='a89fc0')
bd.hills('Podișul Moldovei',[(-40,3.6),(-30,4.1),(-23,3.75),(-15,4.25),(-9,3.95),(-3,3.35),(2,3.3),(7,3.6),(12,4.05),(18,3.75),(26,4.2),(40,3.7)],
         d=215.,foot=.424,haze=.62,sky=.18,seed=3,detail=.5)
repedea = bd.hills('Repedea',[(-40,3.1),(-30,3.5),(-22,3.2),(-15,3.6),(-10,3.55),(-6.6,3.2),(-3.6,2.5),(-.5,2.15),(3,2.2),(8,2.6),(13,3.1),(20,3.1),(28,3.3),(40,2.9)],
         d=180.,foot=.424,haze=.43,sky=.1,seed=5,detail=.55,canopy=.1,woods=('2f5a3a','5f7f42'))
bucium = bd.hills('Bucium',[(-40,2.6),(-28,2.85),(-20,2.5),(-14,2.75),(-9.5,2.45),(-6,1.9),(-3,1.3),(0,.85),(4,.5),(8,.1),(40,0.)],
         d=150.,foot=.424,haze=.27,seed=7,detail=.55,canopy=.1,woods=('47702f','a39a48'),lights=70)
cetatuia = bd.hills('Cetățuia',[(-40,-.3),(-2,.2),(.5,1.),(2.6,2.2),(4.,3.05),(5.4,3.3),(7.2,2.95),(9.6,2.1),(12.4,1.4),(16,1.),(20,.4),(40,0)],
         d=130.,foot=.424,haze=.18,seed=9,detail=.65,canopy=.2,woods=('2c552c','6a8a3c'))
galata = bd.hills('Galata',[(-40,-.4),(8,.1),(11.5,1.1),(14.5,2.2),(17.6,2.75),(22,2.5),(29,2.8),(40,2.7)],
         d=118.,foot=.424,haze=.14,seed=11,detail=.55,canopy=.14,woods=('3b6330','8a9440'),lights=(60,12.,30.))


def manastire(gate='Olane'):
    """A walled monastery: white ramparts with corner towers round a church with two spires."""
    p = city_parts()
    for u,v,w,l in ((0,-1.3,3.4,.12),(0,1.3,3.4,.12),(-1.7,0,.12,2.7),(1.7,0,.12,2.7)):
        p.block(u,v,-.1,w,l,1.24,'white')
        p.block(u,v,.55,w+.06,l+.1,.07,'redtile')
    for s in (-1,1):
        for e in (-1,1):
            lathe(p,s*1.7,e*1.3,[(-.8,.33),(.8,.28)],'white',8)
            lathe(p,s*1.7,e*1.3,[(.8,.36),(1.2,.02)],'redtile',8)
    p.block(-.5,-1.32,.6,.6,.5,1.2,'white')
    lathe(p,-.5,-1.32,[(1.2,.46),(1.75,.02)],'redtile',4,pi/4)
    p.block(-.5,-1.58,.26,.24,.04,.46,'smoke')
    p.block(-.5,-1.593,.821,.163,.037,.313,'smoke')
    for j in range(13):
        u = 1.45-j*.233
        if abs(u+.5)>.346:
            p.block(u,-1.366,.339,.049,.036,.139,'smoke')
            p.block(u,-1.391,.49,.069,.097,.056,'redtile')
    for s in (-1,1):
        lathe(p,1.7*s,-1.3,[(.628,.289),(.69,.31),(.742,.297)],'dad2bf',8)
        p.block(1.7*s,-1.59,.45,.074,.032,.153,'smoke')
    p.block(-.5,-1.32,1.74,.036,.028,.34,'583b29')
    p.block(-.5,-1.32,1.812,.141,.028,.039,'583b29')
    p.block(1.,.7,.36,1.1,.5,.72,'white')
    frieze(p,1.,.7,[(.72,1.24,.64),(1.02,.7,.04)],'redtile')
    p.block(.1,-.1,.5,1.8,.62,1.,'white')
    lathe(p,1.,-.1,[(0,.31),(1.,.31)],'white',8)
    frieze(p,.1,-.1,[(1.,1.98,.78),(1.36,1.3,.04)],'slate')
    for u in (-.25,.5):
        lathe(p,u,-.1,[(1.1,.2),(1.86,.19)],'white',8)
        lathe(p,u,-.1,[(1.86,.27),(2.42,.02)],'slate',8)
        for k in range(8):
            a = (k+.5)*pi/4
            p.block(u+.19*cos(a),-.1+.19*sin(a),1.52,.07,.07,.36,'smoke')
    return p


bd.put(manastire(),'Mănăstirea Cetățuia',*cetatuia.crest(5.2),.25,haze=.1,paint=True,flood=.5,scale=1.15)
bd.put(bd.church(2.6,1,wall='white',cap='slate'),'Mănăstirea Galata',*galata.crest(17.6),.3,haze=.12,paint=True,flood=.4)
p = city_parts()
for i in range(9):
    p.block(0,0,.25+.5*i,.2,.2,.5,('c23b2e','f3efe6')[i%2])
bd.put(p,'Releul Pietrăria',*repedea.crest(-5.4),.4,haze=.3,paint=True)


def vii(hill, u0, u1, t0, t1, n, tone, up=.07):
    """A vineyard: rows of vines down the slope of a painted hill."""
    p = city_parts()
    for i in range(n):
        a = u0+(u1-u0)*i/n
        w = .52*(u1-u0)/n
        rows = [(hill.slope(a,t0+(t1-t0)*k/5),hill.slope(a+w,t0+(t1-t0)*k/5)) for k in range(6)]
        for (a0,b0),(a1,b1) in zip(rows[1:],rows):
            p.face([(x,d-.25,z+up) for x,d,z in (a0,b0,b1,a1)],tone)
    return p


for u0,u1,t0,t1,n,tone in ((-8.9,-7.3,.2,.52,17,'7f9436'),(-7.,-5.6,.3,.62,15,'5f7f2f'),(-11.6,-9.6,.24,.6,20,'8c9a3c'),(-15.4,-13.,.2,.55,22,'7f9436'),(-19.6,-17.2,.25,.6,22,'66842f')):
    bd.put(vii(bucium,u0,u1,t0,t1,n,tone),'Podgoria Bucium',0,0,0,haze=.27,paint=True)
for u0,u1,t0,t1,n,tone in ((12.6,14.4,.3,.62,17,'7f9436'),(20.,22.6,.2,.55,22,'8c9a3c')):
    bd.put(vii(galata,u0,u1,t0,t1,n,tone),'Podgoria Galata',0,0,0,haze=.14,paint=True)
p = city_parts()
for hill,spots in ((bucium,((-9.3,.62),(-8.5,.66),(-7.2,.7),(-6.1,.72),(-5.2,.55),(-12.3,.66),(-10.4,.7),(-16.3,.62),(-14.4,.66),(-20.4,.7),(-3.6,.6))),
                   (cetatuia,((3.2,.62),(4.5,.7),(6.6,.72),(8.3,.6),(9.6,.55),(10.8,.62),(2.4,.7))),
                   (galata,((12.2,.7),(14.9,.72),(16.4,.66),(18.6,.7),(19.8,.6),(23.4,.66)))):
    for u,t in spots:
        q = Plot(p,*hill.slope(u,t+look.uniform(-.24,.04)),look.uniform(-.5,.7),look.uniform(.75,1.15))
        q.block(0,0,.1,.95,.7,.9,look.choice(('white','cream','f0dcb8')))
        frieze(q,0,0,[(.55,1.1,.84),(.95,.66,.04)],look.choice(('redtile','8c4c3a')))
        for k in (-.25,.25):
            q.block(k,-.36,.3,.16,.02,.2,'honey')
bd.put(p,'Vile sub podgorii',0,0,0,haze=.2,paint=True)

group('20  •  Copaci')
frunze = [foliage('Frunze '+h,h) for h in ('476f33','5f8d3c','7aa545','96b852','b2c466','43692f','d0b254')]


class Dumbrava:
    """Broadleaf trees. Lobes of overlapping leaves close round a dark core."""
    def __init__(self, name, breeze=.34):
        self.name, self.breeze, self.leaves, self.wood = name, breeze, Batch(frunze), city_parts()

    def pom(self, x, d, h, r, *, n=230, tones=(1,1,2,2,3), z=.03, trunk=.28):
        look = Random(round(x*971)+round(d*389))
        span = TreeSpan(x,d,z,self.leaves)
        self.wood.vertical(x,d,z,z+.56*h,.028*h+.008,'Bark',.018*h,5)
        middle, tall, first = z+h*(1+trunk)/2, h*(1-trunk)/2, look.uniform(0,pi)
        lobes = [(0.,0.,-.08,.8),(look.uniform(-.1,.1),look.uniform(-.1,.1),.42,.58)]
        lobes += [(.47*cos(first+j*2*pi/5),.47*sin(first+j*2*pi/5),look.uniform(-.34,.16),look.uniform(.48,.62)) for j in range(5)]
        total = sum(q*q for *_,q in lobes)
        for a,b,c_,q in lobes:
            m, spin = max(8,round(n*q*q/total)), look.uniform(0,2*pi)
            for j in range(m):
                s = 1-1.7*(j+.5)/m
                e, t = sqrt(1-s*s), spin+2.39996*j
                o, f = Vector((e*cos(t),e*sin(t),s)), q*look.uniform(.9,1.07)
                at = Vector((x+(a+o.x*f)*r,d+(b+o.y*f)*r,middle+(c_+o.z*f)*tall))
                side = Vector((-sin(t),cos(t),0))
                along = side.lerp(o.cross(side),look.random())
                along = (along+o*look.uniform(-.34,.34)).normalized()
                wide = (o.cross(along)+o*look.uniform(-.3,.3)).normalized()
                l = r*look.uniform(.1,.165)
                tone = 0 if s < -.2 and look.random() < .6 else look.choice(tones)
                self.leaves.face([xyz(*(at+w)) for w in (-along*l,wide*l*.62,along*l,-wide*l*.62)],tone)
        # The core keeps the light from shining straight through the crown.
        core = [[(x+r*q*cos(j*pi/3),d+r*q*sin(j*pi/3),middle+tall*c_) for j in range(6)] for c_,q in ((-.8,.4),(-.1,.78),(.62,.5))]
        for low,high in zip(core,core[1:]):
            for j in range(6):
                self.leaves.face([xyz(*w) for w in (low[j],low[(j+1)%6],high[(j+1)%6],high[j])],5)
        self.leaves.face([xyz(*w) for w in core[2]],5)
        span.finish()

    def done(self):
        ob = self.leaves.flush(self.name)
        ob['breeze'] = self.breeze
        self.wood.draw('Trunchiuri',0,0,0)


tei = Dumbrava('Lime avenue')
for s in (-1,1):
    for i in range(30):
        if (i,s) in ((5,1),(9,-1),(14,1),(20,-1)):
            continue
        h = look.uniform(1.25,1.8)
        tei.pom(*la(axa+s*1.22+look.uniform(-.08,.08),-15.2-1.62*i+.5*(s > 0)),h,h*look.uniform(.32,.37),n=430,
                tones=look.choice(((1,2,2,3),(2,2,3,3),(1,1,2,2),(2,3,3,4))))
tei.done()

curte = Dumbrava('Crown clusters')
for (a,b,c_,d_) in curti:
    for _ in range(26):
        e, f = look.uniform(.18,.82), look.uniform(.18,.82)
        x, d = la(*((a[i]*(1-e)+b[i]*e)*(1-f)+(d_[i]*(1-e)+c_[i]*e)*f for i in (0,1)))
        if abs(x) < 24 and plots.fits(x,d,.75,.75,turn):
            plots.reserve(x,d,.75,.75,turn,fixed=True)
            curte.pom(x,d,look.uniform(1.,1.6),look.uniform(.4,.6),n=300,tones=look.choice(((1,1,2),(1,1,2),(2,3,3),(1,2,3),(2,3,6))),z=.05)
for p_,q_,h,r in ((-12.1,-21.3,1.6,.6),(-11.9,-19.7,1.3,.5),(-10.9,-15.,1.3,.5),(-4.4,-15.1,1.6,.6),(-4.4,-21.2,1.5,.55),(-9.2,-21.7,1.,.42),(-6.8,-21.9,.8,.36),
                  (8.8,-15.4,1.6,.6),(8.9,-19.,1.5,.55),(8.6,-22.6,1.7,.62),(7.6,-25.9,1.4,.52),(1.1,-15.8,1.4,.52),(5.4,-26.4,1.1,.44),(1.3,-26.2,1.1,.44),
                  (-15.4,-15.6,1.6,.6),(-17.6,-17.4,1.4,.55),(-19.4,-15.4,1.7,.62),(-16.2,-19.9,1.5,.56),(-20.8,-19.6,1.6,.6),(-23.2,-16.2,1.5,.55),(-24.6,-19.4,1.7,.6),
                  (12.2,-17.,1.6,.6),(14.4,-15.6,1.5,.55),(16.6,-17.4,1.7,.6),(19.,-15.8,1.6,.6),(21.4,-17.2,1.5,.55),(24.,-16.,1.6,.6)):
    curte.pom(*la(p_,q_),h,r,n=400,tones=look.choice(((1,1,2),(1,2,2,3),(2,2,3))))
for p_,q_,h,r in ((-12.6,-6.4,1.6,.6),(-14.6,-7.2,1.4,.55),(-16.8,-6.1,1.7,.65),(-19.,-7.,1.5,.55),(-21.4,-6.2,1.6,.6),(-12.3,-3.4,1.4,.5),(-12.4,1.2,1.6,.6),(-12.2,4.6,1.4,.55),
                  (-12.6,7.4,1.6,.6),(14.,-12.,1.5,.55),(16.2,-12.4,1.3,.5),(18.6,-12.2,1.6,.6),(14.2,1.,1.4,.55)):
    curte.pom(*la(p_,q_),h,r,tones=(1,2,2,3))
for i in range(11):
    curte.pom(*la(-10.15,-9.6+1.75*i),look.uniform(1.4,1.7),look.uniform(.5,.6),tones=(1,2,2,3))
    curte.pom(*la(12.95,-9.6+1.75*i),look.uniform(1.3,1.6),look.uniform(.45,.55),tones=(1,2,2,3))
curte.done()

parc = Dumbrava('Museum gardens')
for i in range(420):
    x, d = look.uniform(-15.2,10.4), look.uniform(13.4,26.6)
    if ((x+4.6)/5.1)**2+((d-23.2)/3.1)**2 < 1 or -2.6 < x < 2.8 or abs(x+4.6) < 5.4 and d < 22:
        continue
    if plots.fits(x,d,.95,.95):
        plots.reserve(x,d,.95,.95,fixed=True)
        parc.pom(x,d,look.uniform(1.3,2.2),look.uniform(.55,.85),n=230,tones=look.choice(((1,1,2),(1,2,2),(2,2,3),(1,2,3),(2,3,6))))
parc.done()

p = city_parts()


def banca(p_, q_, a=0.):
    q = Plot(p,*la(p_,q_),.03,turn+a)
    q.block(0,0,.075,.3,.09,.02,'timber')
    q.block(0,.05,.14,.3,.015,.07,'timber')
    for u in (-.11,.11):
        q.block(u,.01,.035,.02,.09,.07,'Fontă')


def umbrela(p_, q_, tone, r=.27):
    x, d = la(p_,q_)
    p.vertical(x,d,.03,.42,.012,'Fontă',n=4)
    lathe(p,x,d,[(.34,r),(.36,r),(.47,.02)],tone,8)
    lathe(p,x,d,[(.03,.03),(.13,.03),(.135,.11),(.15,.11)],'Piatră albă',6)
    for k in range(3):
        p.block(x+.19*cos(2.1*k+q_),d+.19*sin(2.1*k+q_),.075,.075,.075,.09,'timber')


for i in range(29):
    for s in (-1,1):
        banca(axa+s*.86,-16.-1.62*i+.5*(s > 0),-s*pi/2)
for i in range(26):
    s = (-1,1)[i%2]
    v = -28.4-1.33*i-.6*(i%3)
    umbrela(axa+s*1.66,v,('c9402f','f3ead6','2f6a58','e0a63e')[i//4%4])
for u in (-7.6,-6.,-4.4,-2.8,2.8,4.4,6.,7.6):
    banca(u,-10.15,pi)
    banca(u,-4.1)
p.draw('Bănci și terase',0,0,0)

# Zebra crossings and lane marks
road = city_parts()


def dunga(p0, q0, p1, q1, w):
    (x0,d0), (x1,d1) = la(p0,q0), la(p1,q1)
    l = hypot(x1-x0,d1-d0)
    n, e = (-(d1-d0)/l*w/2,(x1-x0)/l*w/2), .024 if q0 > -14. else -.003
    road.face([(x0-n[0],d0-n[1],e),(x1-n[0],d1-n[1],e),(x1+n[0],d1+n[1],e),(x0+n[0],d0+n[1],e)],'Fresc')


for i in range(10):
    dunga(axa-1.45+.32*i,-13.72,axa-1.45+.32*i,-13.05,.16)
    dunga(axa-1.45+.32*i,-11.86,axa-1.45+.32*i,-11.3,.16)
for i in range(26):
    dunga(-13.3,-23.4-1.5*i,-13.3,-24.1-1.5*i,.05)
    dunga(10.2,-27.6-1.5*i,10.2,-28.3-1.5*i,.05)
road.draw('Road bed',0,0,0)

group('21  •  Oameni')
haine = ['b8433a','2f4d6e','e8dcc4','6b7f4f','c98d3a','7a4a68','3b3f46','d9d4c8','4f8a8b','a35a3a']
grup = [(*la(axa+look.uniform(-.75,.75),-14.4-.95*i),.04,look.choice((1,2,2,3))) for i in range(50)]
grup += [(*la(axa+s*look.uniform(1.62,1.8),-23.8-1.9*i),.05,look.choice((1,2))) for i in range(20) for s in (-1,1)]
strollers('Oameni • bulevard',51,grup,haine,.27)
grup = [(*la(look.uniform(-.8,.8),v),.04,look.choice((2,2,3,4))) for v in (-10.6,-10.1,-7.1,-6.3,-5.6,-4.1,-3.4,-2.7,-2.2)]
grup += [(*la(u,v),.04,look.choice((1,2,3))) for u,v in ((-9.,-3.2),(-6.6,-2.9),(-4.,-3.6),(3.2,-3.2),(6.1,-2.8),(8.7,-3.4),(9.1,-7.),(-8.8,-7.6),(-5.8,-10.5),
                                                         (-2.6,-10.6),(2.9,-10.5),(5.4,-10.7),(8.3,-10.4),(1.5,-9.3),(-1.4,-7.7))]
strollers('Oameni • piață',52,grup,haine,.27)

group('22  •  Lumini')
stalpi = city_parts()


def felinar(p_, q_, power=0., h=.66, arms=2, z=.04):
    """A cast-iron lantern with one or two globes. Only those with power light the ground."""
    x, d = la(p_,q_)
    q = Plot(stalpi,x,d,z,turn)
    lathe(q,0,0,[(0.,.045),(.08,.02),(h,.013)],'Fontă',5)
    for s in ((-1,1) if arms == 2 else (0,)):
        if s:
            q.tube((0,0,h-.06),(s*.11,0,h),.01,'Fontă',n=4)
        lathe(q,s*.11,0,[(h,.022),(h+.045,.05),(h+.1,.044),(h+.13,.01)],'opal',6)
    if power:
        lamp('Felinar',xyz(x,d,z+h+.2),power,.08,'ffbd74')


for i in range(15):
    for s in (-1,1):
        felinar(axa+s*.62,-15.6-3.24*i-.8*(s > 0),10. if (i+(s > 0))%2 == 0 and i < 12 else 0.)
for s in (-1,1):
    for u,v,power in ((1.4,-10.6,0.),(4.6,-10.6,9.),(8.6,-10.2,0.),(1.45,-3.9,7.),(5.,-3.4,0.),(8.9,-6.4,8.)):
        felinar(s*u+.2*(s > 0),v,power,.74)
for u,v,power in ((-12.9,-23.4,0.),(-13.9,-29.,8.),(-12.9,-35.,0.),(-13.9,-41.,8.),(9.9,-24.,0.),(10.8,-30.5,8.),(9.9,-38.,0.),(10.8,-45.,8.),
                  (-16.,-13.9,8.),(-21.,-13.9,0.),(-26.,-13.9,8.),(12.6,-13.9,8.),(17.,-13.9,0.),(22.,-13.9,8.),(12.7,-7.,0.),(12.7,-1.,8.),(12.7,5.,0.),(-8.2,-33.8,8.),(-6.4,-44.9,8.),
                  (-9.,-57.2,8.),(5.2,-39.4,8.),(4.4,-51.,8.),(-13.9,-52.,8.)):
    felinar(u,v,power,.8,1,0.)
for x,d,power in ((-9.6,20.6,9.),(-1.8,20.4,0.),(-.4,25.2,9.),(5.4,20.6,9.),(9.4,17.,0.),(8.6,24.,9.)):
    lathe(stalpi,x,d,[(0.,.045),(.08,.02),(.7,.013)],'Fontă',5)
    lathe(stalpi,x,d,[(.7,.022),(.745,.05),(.8,.044),(.83,.01)],'opal',6)
    if power:
        lamp('Felinar',xyz(x,d,.95),power,.08,'ffbd74')
stalpi.draw('Felinare',0,0,0)
lamp('Foișor',xyz(-4.6,23.2,.95),9.,.12,'ffc684')
for u,v,power in ((-19.6,-4.6,12.),(-15.4,-4.6,12.),(14.6,-4.9,11.),(16.4,-11.4,14.)):
    lamp('Intrare',xyz(*la(u,v),.9),power,.3,'ffc684')


def spot(name, a, b, power, wide, tint='ffc684'):
    """A floodlight from a to b. Bright at night and dusk, dark by day."""
    ob = lamp(name,xyz(*a),power,wide,tint,xyz(*b))
    for frame,phase in moments:
        key(ob.data,'energy',power*dict(day=.0,dawn=.4,evening=.1,dusk=.75,night=1.)[phase],frame)


def pal(u, v, w):
    """From the axes of the palace to camera-local metres."""
    return Plot(None,*la(0.,0.),.1,turn).point(u,v,w)


for u in (-6.6,-4.2,-2.3,2.3,4.2,6.6):
    spot('Palat • fațadă',pal(u,-5.,.2),pal(u,-.6,1.7),34,1.)
spot('Palat • poartă',pal(0.,-5.4,.2),pal(0.,-1.2,1.8),30,.8)
for s in (-1,1):
    spot('Palat • turn',pal(s*3.4,-3.6,3.6),pal(s*.3,-1.,5.4),46,.8)
spot('Palat • coroană',pal(0.,-3.2,5.),pal(0.,-.4,7.6),26,.6)
spot('Palat • aripa de est',pal(-12.2,1.4,.3),pal(-8.4,2.,2.),24,.9)
x, d = la(0.,-8.8)
spot('Ștefan cel Mare',(x+1.,d-2.1,.2),(x,d,1.75),30,.4)
for (u,v),(a,b),h,power in (((-8.4,-21.8),(-7.8,-18.),1.4,42),((-4.3,-19.8),(-6.6,-17.9),2.6,30),((1.4,-25.4),(2.2,-21.6),1.2,42),((5.2,-24.8),(3.4,-21.4),1.8,40)):
    spot('Biserică',(*la(u,v),.25),(*la(a,b),h),power,.6)
