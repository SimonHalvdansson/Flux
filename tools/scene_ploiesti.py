"""Ploiești. The Central Market Halls of 1930-35 (Toma T. Socolescu) from above the market square, looking north at bearing 350.

The main front has its clock tower to the right of the entrance. Behind it lie, one after the other, the square main hall under
its single octagonal dome, the peasants' hall and the fish hall. One metre of the halls is .21 m of the model. From the south the
cathedral of St John (Bulevardul Republicii 12) stands to the left of the dome with its bell tower at the west end. The Palace of
Culture lies south of the halls and to the right of their axis: here it looks over the boulevard, closer to them than in life and at
four fifths of their scale. The horizon is drawn together, its order is kept: the Bucegi (322 degrees) with their plateau and the steep
side towards the Prahova valley, Ciucaș (353), the oil hills of Băicoi (315) and Boldești (5), the vineyards of Dealu Mare (50 to
70), which begin farther to the right in life. One refinery stands by the western station, the other one at Teleajen in the east.
From memory: the compass bearing of the main front (taken as south), the blue tiles of the dome, the elevations in detail, the
fronts of the cathedral and the palace, the round theatre and the places of the refineries. The cathedral is drawn at two thirds of
the scale of its neighbours so that its 60 m tower ends below the time card. Invented: the loop of the tram, which has its line
farther west, the garden with the bust, the stalls in front of the halls and the two sheds with green roofs beside them, which stand
for the open market along their north-eastern side. The evening sun goes down over the Bucegi plateau.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tan
from random import Random

from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 17., 205., 3.7
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))
eye = 0., -distance*cos(tilt)

import backdrop as bd  # reads the camera above
from city_plots import Plots, tramway
from civic import arch, archivolt, lathe, polygon, rings, strollers
from hillside import TreeSpan, color, foliage, key, moments

look, plots = Random(1930), Plots()
axa, K, near = radians(7.), .21, 12.
HALE = .15, -1.9                            # the middle of the main front

for name,tone,shade in (
        ('Hală','f5e9d0','e3d2b2'), ('Hală albă','fcf6e8','e8dfcb'), ('Soclu','b8ad9e','9a8f81'), ('Alb','f8f2e4','ded3bf'), ('Crem','f1dfb8','d8c296'),
        ('Ocru','e6bb74','c89a55'), ('Roz','e2ab97','c58b76'), ('Verde pal','c3ceab','a2b189'), ('Gri','cbc5bb','a9a297'), ('Piersică','eec199','d0a078'),
        ('Albastru pal','b9cad2','95a9b4'), ('Nisip','dccaa6','bea882'), ('Var','f4eee0','d9cdb8'), ('Cărămiziu','c98368','a7674e'),
        ('Asfalt','76727a','5e5b63'), ('Trotuar','c3b8a9','a79c8c'), ('Bordură','d9d1c4','b8aea0'), ('Iarbă','7a9f4f','567d38'), ('Alee','dbc9a7','c1ad8a'),
        ('Bitum','96918f','7a7577'), ('Beton','c2bbb0','a39c92'), ('Panou','d8d1c6','bbb3a7'), ('Pânză','f7f0df','ddd2ba'),
        ('Tablă','93a0aa','74818c'), ('Tablă verde','739d8b','527c6c'), ('Tablă brună','78594d','5d433a'), ('Tablă roșie','9d4b3c','7d382d')):
    surface(name,tone,.76,texture=(shade,(2.6,2.8,3.1),.01))
city_paving(surface('Pavaj','d3c4ad',.78,texture=('b9a88f',(2.6,2.8,3.1),.008)),.5,.5,axa)
city_paving(surface('Pavaj închis','a89a8d',.8,texture=('8d7f74',(2.6,2.8,3.1),.008)),.36,.36,axa)
for name,tone,shade in (('Țiglă','bc6443','8e4632'), ('Țiglă veche','9d5d46','724233'), ('Țiglă deschisă','c98058','a15e40'), ('Țiglă brună','875b4c','633f36')):
    city_pantiles(name,tone,shade)
for i,(tone,shade) in enumerate((('4a93c0','34749f'),('3a80b0','286490'),('2f6f9e','205680'),('66a8cc','4688b0'))):
    city_bond(surface(f'Smalț {i}',tone,.26,.08,(shade,(3.4,3.4,5.),.006)),course=.1)          # glazed tiles
surface('Smalț de coamă','23597f',.3,.1,('1a4663',(4.,4.,4.),.004))
surface('Fier','2f3438',.45,.4)
surface('Bronz','66543f',.42,.5,('3d3229',(3.,3.,2.),.012))
surface('Aur','efc15c',.28,.7)
surface('Lemn','8d6846',.8,texture=('6a4b31',(6.,6.,1.4),.012))
surface('Gard viu','4c7935',.85,texture=('345925',(7.,7.,7.),.03))
surface('Flacără','ff8226',.4,glow=2.6)
pereti = ('Crem','Ocru','Alb','Roz','Verde pal','Gri','Crem','Piersică','Albastru pal','Nisip','Var','Cărămiziu')
acoperis = ('Țiglă','Țiglă veche','Tablă','Țiglă','Țiglă deschisă','Tablă verde','Țiglă veche','Tablă roșie','Țiglă brună')
camere = ('cool','smoke','cool','curtain','honey','cool','amber','smoke','honey')


class Loc(city_parts):
    """Local axes inside a shared mesh: u to the right, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.k, self.a = into, (x,d,z), scale, turn+getattr(into,'a',0.)
        self.c, self.s = cos(turn)*scale, sin(turn)*scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Loc) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def seen(self, least=.03):
        """Whether a wall along u shows its front to the camera."""
        x, d, _ = self.point(0,0,0)
        return (sin(self.a)*(eye[0]-x)-cos(self.a)*(eye[1]-d))/hypot(eye[0]-x,eye[1]-d) > least


def cub(q, u0, u1, v0, v1, z0, z1, m):
    q.block((u0+u1)/2,(v0+v1)/2,(z0+z1)/2,u1-u0,v1-v0,z1-z0,m)


def geam(f, u, y, z, w, h, rama='Alb', sticla=None, bogat=True, k=.032):
    """A window with a frame k wide. Rich ones have a lintel and a bar, which stands off the middle of the pane."""
    a, b = y-.38*k, y-.76*k
    f.face([(u-w/2-k,a,z-k),(u+w/2+k,a,z-k),(u+w/2+k,a,z+h+k),(u-w/2-k,a,z+h+k)],rama)
    f.face([(u-w/2,b,z),(u+w/2,b,z),(u+w/2,b,z+h),(u-w/2,b,z+h)],sticla or look.choice(camere))
    if bogat:
        f.block(u,y-1.1*k,z+h+1.56*k,w+3.75*k,2.2*k,1.1*k,rama)
        f.block(u+.06*w,y-.88*k,z+h/2,.56*k,.38*k,h,rama)


def arcada(f, u, y, z, w, h, rama='Alb', sticla=None, b=.05, out=.05, n=8, bare=False):
    """A round-headed opening in a raised frame, with a sill. Its bars stand at a third and two thirds."""
    r = w/2
    arch(f,u,y-.3*out,z,w,h,r,sticla or look.choice(camere),n)
    archivolt(f,u,y-out,z+h-r,r,r,b,out,rama,n)
    for s in (-1,1):
        f.block(u+s*(r+b/2),y-out/2,z+(h-r)/2,b,out,h-r,rama)
    f.block(u,y-.7*out,z-.5*b,w+3.2*b,1.4*out,b,rama)
    if bare:
        for s in (-1,1):
            f.block(u+s*.17*w,y-.42*out,z+(h-.06*w)/2,.05*w,.1*out,h-.06*w,rama)
        for i in (.37,.71):
            f.block(u,y-.4*out,z+(h-r)*i,w,.1*out,.05*w,rama)


def sarpanta(q, u0, u1, v0, v1, z, rise, a=0., b=0., m='Țiglă', wall='Crem', o=.08, coama=None):
    """A roof with its ridge along u. a and b are the lengths of the hips, 0 makes a gable."""
    v, top = (v0+v1)/2, z+rise
    low = z-o*rise/((v1-v0)/2)
    A, B = (o if a else 0.), (o if b else 0.)
    e = [(u0-A,v0-o,low),(u1+B,v0-o,low),(u1+B,v1+o,low),(u0-A,v1+o,low)]
    r = [(u0+a,v,top),(max(u0+a+.03,u1-b),v,top)]
    q.face([e[0],e[1],r[1],r[0]],m)
    q.face([e[2],e[3],r[0],r[1]],m)
    q.face([e[1],e[2],r[1]],m if b else wall)
    q.face([e[3],e[0],r[0]],m if a else wall)
    if u1-b-u0-a > .1:
        t = .035 if o < .2 else .16
        q.block((u0+a+u1-b)/2,v,top+.3*t,u1-b-u0-a+t,2*t,1.6*t,coama or ('Țiglă veche' if m.startswith('Țiglă') else m))


def manzarda(q, u0, u1, v0, v1, z, rows, m, lid=None):
    """A hipped roof in courses of (rise, setback)."""
    def ring(up, i):
        return [(u0+i,v0+i,z+up),(u1-i,v0+i,z+up),(u1-i,v1-i,z+up),(u0+i,v1-i,z+up)]
    for j,((a,i),(b,o)) in enumerate(zip(rows,rows[1:])):
        lo, hi = ring(a,i), ring(b,o)
        for k in range(4):
            q.face([lo[k],lo[(k+1)%4],hi[(k+1)%4],hi[k]],lid if lid and j == len(rows)-2 else m)
    q.face(ring(*rows[-1]),lid or m)


def lucarna(q, u, v, z, w, h, deep, wall, roof, sticla=None):
    """A gabled dormer whose front stands at v."""
    q.block(u,v+deep/2,z+h/2,w,deep,h,wall)
    geam(q,u,v,z+.12*h,.62*w,.72*h,'Alb',sticla,bogat=False)
    e, up = .6*w, .55*w
    for s in (-1,1):
        a = [(u+s*e,v-.06,z+h-.04),(u,v-.06,z+h+up),(u,v+deep,z+h+up),(u+s*e,v+deep,z+h-.04)]
        q.face(a if s > 0 else a[::-1],roof)
    q.face([(u-w/2,v-.004,z+h),(u+w/2,v-.004,z+h),(u,v-.004,z+h+.88*up)],wall)


def copertina(q, u, y, z, w, out, drop, tone, n=6, poala=.07, alt='Pânză'):
    """A striped awning that falls by drop over out metres, with its valance."""
    for i in range(n):
        a, b, m = u-w/2+w*i/n, u-w/2+w*(i+1)/n, alt if i%2 else tone
        q.face([(a,y,z),(a,y-out,z-drop),(b,y-out,z-drop),(b,y,z)],m)
        q.face([(a,y-out,z-drop-poala),(b,y-out,z-drop-poala),(b,y-out,z-drop),(a,y-out,z-drop)],m)


def disc(f, u, y, z, r, m, n=18):
    f.face([(u+r*cos(2*pi*i/n),y,z+r*sin(2*pi*i/n)) for i in range(n)],m)


def cornisa(q, u0, u1, v0, v1, z, k=1., m='Hală albă', rows=((0.,.35,.16),(.35,.7,.36),(.7,1.02,.72))):
    """A cornice in three steps round a block. z is its lower edge."""
    for a,b,o in rows:
        cub(q,u0-o*k,u1+o*k,v0-o*k,v1+o*k,z+a*k,z+b*k,m)


# ---------------------------------------------------------------------------------------------------------------------
# The plan. The axis of the halls runs across the square: t metres to the right of it, s metres from the front.

def pt(t, s):
    return HALE[0]+t*cos(axa)+s*sin(axa), HALE[1]+t*sin(axa)-s*cos(axa)


town = bd.City('Ploiești',1597,near=near,far=80.,top=.4335,level=-.04,turn=.21,shrink=.42,cell=(8.8,7.2),storey=.5,
               pitch=.36,haze=(.02,.33),paint=62.,start=-2.)


def sol(x, d):
    """Height of the ground."""
    return 0. if d < near-.1 else town.ground(x,d)


def foaie(name, points, z, m):
    """A sheet of ground through (x, d) points, anticlockwise from above."""
    mesh(name,[xyz(x,d,z) for x,d in points],[tuple(range(len(points)))],m)


def plan(name, rect, z, m):
    """A sheet between two values of t and two of s."""
    t0, t1, s0, s1 = rect
    foaie(name,[pt(t0,s1),pt(t1,s1),pt(t1,s0),pt(t0,s0)],z,m)


STRADA, BULEVARD = (-15.4,-12.4), (11.4,15.2)     # the carriageways to the left and to the right of the square
BUCLA, RAZA = pt(.2,15.4), 4.3                    # the loop of the tram round the garden
group('09  •  Piața')
foaie('Road bed',((-60,-75),(60,-75),(60,near),(-60,near)),-.02,'Asfalt')
plan('Plain',(-12.4,11.4,-16.,56.),0.,'Pavaj')
plan('Gravel',(15.2,17.3,-12.3,56.),.004,'Trotuar')
foaie('Continuous park',[(BUCLA[0]+3.3*cos(i*pi/28),BUCLA[1]+3.3*sin(i*pi/28)) for i in range(56)],.05,'Iarbă')


group('10  •  Halele Centrale')
P, W, L, T = 'Hală', 'Hală albă', 'Soclu', 'Tablă'


def brau(q, u0, u1, y, z, pas=.9):
    """The row of small blocks under a cornice."""
    n = round((u1-u0)/pas)
    for i in range(n):
        q.block(u0+(i+.5)*(u1-u0)/n,y-.14,z,.42,.28,.5,W)


def pereche(q, u, y, z):
    """Two round-headed windows with a small column between them."""
    for s in (-1,1):
        arcada(q,u+s*.86,y,z,1.2,2.75,W,None,.17,.18,7)
    lathe(q,u,y-.2,[(z,.17),(z+.2,.11),(z+2.,.1),(z+2.2,.18)],W,6)


def pravalie(q, u, y, w=3., h=4.35, tone=None):
    """An arch of the arcade with a shop in it."""
    arcada(q,u,y,.42,w,h,W,look.choice(('honey','amber','honey','cool','honey')),.34,.34,10)
    for s in (-1,1):
        q.block(u+s*.18*w,y-.16,.42+.36*h,.1,.06,.72*h,'Fier')
    q.block(u,y-.15,.42+.62*h,w,.06,.12,'Fier')
    if tone:
        copertina(q,u,y-.36,3.7,w+.5,1.9,.85,tone,7,.32)


def turn_cu_ceas(q, u, v):
    """The clock tower, 6.2 m square and 48 m high."""
    h = 3.1
    cub(q,u-h,u+h,v-h,v+h,0.,30.6,P)
    cub(q,u-h-.25,u+h+.25,v-h-.25,v+h+.25,0.,1.3,L)
    for z,o in ((10.,.3),(20.4,.22)):
        cub(q,u-h-o,u+h+o,v-h-o,v+h+o,z,z+.5,W)
    cornisa(q,u-h,u+h,v-h,v+h,29.9,1.1)
    cub(q,u-3.25,u+3.25,v-3.25,v+3.25,31.,37.6,P)
    cornisa(q,u-3.25,u+3.25,v-3.25,v+3.25,37.4,1.)
    for a in (-1,1):                                               # the open belvedere
        for b in (-1,1):
            cub(q,u+a*2.55-.5,u+a*2.55+.5,v+b*2.55-.5,v+b*2.55+.5,38.4,42.,P)
    cub(q,u-3.,u+3.,v-3.,v+3.,38.38,39.2,W)
    cub(q,u-3.05,u+3.05,v-3.05,v+3.05,41.9,42.5,W)
    cub(q,u-3.7,u+3.7,v-3.7,v+3.7,42.5,42.85,W)
    for k in range(4):
        f = Loc(q,u,v,0.,k*pi/2)
        lathe(f,0.,-2.75,[(39.1,.3),(39.35,.2),(41.4,.18),(41.65,.32)],W,8)
        for s in (-1,1):
            archivolt(f,s*1.02,-3.02,40.95,.82,.82,.2,.5,W,8)
        if not f.seen():
            continue
        for s in (-1,1):
            f.block(s*2.55,-h-.1,20.2,.85,.2,19.,W)
            for z in (1.3,2.7,4.1):                                # little posts of the balcony
                f.block(s*z,-4.02,31.62,.16,.16,1.1,'Fier')
        f.block(0.,-4.02,32.2,8.3,.18,.14,'Fier')
        for i in range(4):
            arcada(f,0.,-h,11.6+4.4*i+(.8 if i > 1 else 0.),1.15,2.5,W,None,.2,.2,7)
        arcada(f,0.,-h,1.35,2.5,5.2,W,'honey',.36,.34,9)
        disc(f,0.,-3.4,34.4,2.42,'Fier',24)
        disc(f,0.,-3.45,34.4,2.2,'opal',24)
        for i in range(12):
            a = i*pi/6
            f.tube((1.72*sin(a),-3.5,34.4+1.72*cos(a)),(2.02*sin(a),-3.5,34.4+2.02*cos(a)),.07 if i%3 else .13,'Fier',n=4)
        for a,r,w in ((radians(312.),1.1,.17),(radians(72.),1.75,.12)):
            f.tube((-.2*sin(a),-3.52,34.4-.2*cos(a)),(r*sin(a),-3.52,34.4+r*cos(a)),w,'Fier',.6*w,4)
    rings(q,[[(u+a*r,v+b*r,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in ((42.85,3.8),(43.9,2.6),(45.2,1.35),(46.4,.42))],'Smalț 1')
    lathe(q,u,v,[(46.3,.42),(46.6,.5),(46.9,.2),(47.2,.36),(47.5,.12),(49.4,.04)],'Aur',8)


def cupola(q, v):
    """The octagonal dome of glazed tiles: a drum with three windows on every side, ribs, a skylight on the top."""
    z0, z1, R = 15., 20.4, 16.2
    a0 = pi/8
    lathe(q,0.,v,[(z0,R),(z1-1.,R)],P,8,a0)
    lathe(q,0.,v,[(z0,R+.3),(z0+.9,R+.3)],L,8,a0)
    lathe(q,0.,v,[(z1-1.,R+.2),(z1-.6,R+.45),(z1-.2,R+.95),(z1+.15,R+.95)],W,8,a0)
    side = 2*R*sin(pi/8)
    for k in range(8):
        f = Loc(q,0.,v,0.,k*pi/4)
        if f.seen(-.2):
            for i in (-1,0,1):
                arcada(f,i*3.75,-R*cos(pi/8),z0+1.15,2.5,3.1,W,'honey',.28,.26,9,True)
            for s in (-1,1):
                f.block(s*(side/2-.35),-R*cos(pi/8)-.12,z0+2.6,.55,.24,3.4,W)
    form = [(z1+.15,15.6),(21.6,15.45),(22.8,15.05),(24.,14.4),(25.2,13.5),(26.4,12.3),(27.5,10.95),(28.5,9.4),(29.4,7.7),(30.1,6.),(30.6,4.4)]
    corner = [(cos(a0+k*pi/4-pi/2),sin(a0+k*pi/4-pi/2)) for k in range(8)]
    r = Random(8)
    for (za,ra),(zb,rb) in zip(form,form[1:]):
        for m in range(2):
            z2, z3 = za+(zb-za)*m/2, za+(zb-za)*(m+1)/2
            r2, r3 = ra+(rb-ra)*m/2, ra+(rb-ra)*(m+1)/2
            n = max(3,round(r2/1.7))
            for k in range(8):
                (a,b), (c,e) = corner[k-1], corner[k]
                for i in range(n):
                    s, t = i/n, (i+1)/n
                    q.face([(r2*(a+(c-a)*s),v+r2*(b+(e-b)*s),z2),(r2*(a+(c-a)*t),v+r2*(b+(e-b)*t),z2),
                            (r3*(a+(c-a)*t),v+r3*(b+(e-b)*t),z3),(r3*(a+(c-a)*s),v+r3*(b+(e-b)*s),z3)],f'Smalț {r.choice((0,0,1,1,1,2,3))}')
    for a,b in corner:
        for (za,ra),(zb,rb) in zip(form,form[1:]):
            q.tube((ra*a,v+ra*b,za),(rb*a,v+rb*b,zb),.36,'Smalț de coamă',n=5)
    lathe(q,0.,v,[(30.3,4.9),(30.95,4.9),(31.,4.4)],W,8,a0)
    lathe(q,0.,v,[(30.9,3.9),(33.4,3.9)],'honey',8,a0)
    for a,b in corner:
        q.vertical(4.*a,v+4.*b,30.9,33.5,.24,W,n=4)
    lathe(q,0.,v,[(33.35,4.7),(33.7,4.7),(34.5,2.7),(35.1,.5)],'Smalț 1',8,a0)
    lathe(q,0.,v,[(35.,.5),(35.4,.55),(35.7,.2),(37.2,.05)],'Aur',8)


def hale(q):
    """In metres, from the middle of the front, which is 72 m wide."""
    dungi = ('Marchiză roșie','Marchiză albastră','Marchiză verde','Marchiză roșie','Marchiză galbenă')
    # The square hall and the sheds on both sides of it.
    cub(q,-24.,24.,9.4,54.,0.,14.96,P)
    cub(q,-24.5,24.5,8.9,54.5,13.9,14.5,W)
    for u0,u1,v0,v1 in ((-24.7,24.7,8.7,9.5),(-24.7,24.7,53.9,54.7),(-24.7,-23.9,9.5,53.9),(23.9,24.7,9.5,53.9)):
        cub(q,u0,u1,v0,v1,14.5,15.9,W)
    q.face([(-23.9,9.5,15.03),(23.9,9.5,15.03),(23.9,53.9,15.03),(-23.9,53.9,15.03)],'Bitum')
    for s in (-1,1):
        for i in range(4):
            arcada(q,s*(12.4+3.3*i),9.4,11.7,2.,2.,W,'honey',.24,.24,8)
        u0, u1 = sorted((s*24.02,s*35.4))
        cub(q,u0,u1,9.8,54.,0.,8.6,P)
        r = Loc(q,0.,0.,0.,pi/2)
        sarpanta(r,9.8,54.,-u1,-u0,8.6,2.3,0.,0.,T,P,.5)
        cub(q,(u0+u1)/2-1.5,(u0+u1)/2+1.5,12.5,51.5,10.4,11.6,'cool')
        cub(q,(u0+u1)/2-1.8,(u0+u1)/2+1.8,12.2,51.8,11.6,11.85,T)
        f = Loc(q,s*24.,31.7,0.,s*pi/2)
        if f.seen(.01):
            for i in range(8):
                arcada(f,-17.5+5.*i,0.,11.4,2.6,2.4,W,'honey',.24,.24,8)
        f = Loc(q,s*35.4,31.9,0.,s*pi/2)
        if f.seen(.01):
            for i in range(9):
                arcada(f,-19.2+4.8*i,0.,.9,3.,5.8,W,'honey',.34,.3,9,True)
            f.block(0.,-.2,8.2,44.4,.4,.7,W)
    cupola(q,32.)
    # The front building: two floors of shops and offices with a pavilion at each end.
    for s in (-1,1):
        u0, u1 = sorted((s*10.2,s*27.2))
        cub(q,u0,u1,0.,9.6,0.,10.5,P)
        cub(q,u0,u1,-.22,9.,0.,.85,L)
        cub(q,u0,u1,-.3,9.,5.35,5.8,W)
        for a,b,o in ((9.5,9.85,.2),(9.85,10.2,.45),(10.2,10.56,.9)):
            cub(q,u0,u1,-o,9.6,a,b,W)
        brau(q,u0,u1,0.,9.15)
        sarpanta(q,u0,u1,0.,9.6,10.6,2.2,0.,0.,T,P,1.)
        a0, a1 = sorted((s*27.2,s*36.4))
        cub(q,a0,a1,-.7,10.,0.,12.2,P)
        cub(q,a0-.2,a1+.2,-.95,10.2,0.,.88,L)
        cub(q,a0-.2,a1+.2,-1.,10.2,5.38,5.86,W)
        cornisa(q,a0,a1,-.7,10.,11.5,.9)
        manzarda(q,a0,a1,-.7,10.,12.4,((.02,-.75),(1.9,2.2),(2.5,4.3)),T)
        m = (a0+a1)/2
        for i in (-1,1):
            pravalie(q,m+i*2.15,-.7,3.,4.35)
        for i in (-1,0,1):                                         # a loggia with three arches
            arcada(q,m+2.55*i,-.7,6.5,1.9,3.9,W,'reveal' if s > 0 else None,.3,.3,9)
        cub(q,m-4.2,m+4.2,-1.75,-.72,5.95,6.2,W)
        cub(q,m-4.2,m+4.2,-1.75,-1.62,6.95,7.1,'Fier')
        for i in range(15):
            q.block(m-4.1+8.2*i/14,-1.68,6.6,.1,.1,.75,'Fier')
        f = Loc(q,s*36.4,4.65,0.,s*pi/2)
        if f.seen(.01):
            for i in (-1,1):
                arcada(f,i*2.5,0.,.95,2.9,4.1,W,'honey',.32,.3,9)
                pereche(f,i*2.5,0.,6.6)
    for i,u in enumerate((-25.05,-20.8,-16.55,-12.3,13.05,24.95)):
        pravalie(q,u,0.,3.,4.35,dungi[i%5] if i != 4 else None)
        pereche(q,u,0.,6.45)
    # The entrance: three tall portals under a stepped attic.
    cub(q,-10.4,10.4,-1.8,11.,0.,15.2,P)
    cub(q,-10.65,10.65,-2.05,11.,0.,1.,L)
    cornisa(q,-10.4,10.4,-1.8,11.,14.5,.9)
    for i in range(3):
        cub(q,-10.2-.5*i,10.2+.5*i,-3.3-.5*i,-1.7,-.05,.45-.15*i,'Bordură')
    for u,w,h in ((0.,5.8,10.9),(-7.,3.7,8.9),(7.,3.7,8.9)):
        arcada(q,u,-1.8,.5,w,h,W,'honey',.55,.5,14,True)
        archivolt(q,u,-1.98,.5+h-w/2,w/2+.7,w/2+.7,.25,.2,W,14)
        q.block(u,-2.02,1.75,.62*w,.1,2.5,'timber')
    for i in range(11):                                            # blind niches in the frieze
        if abs(i-5) > 2:
            arcada(q,(i-5)*1.72,-1.8,11.7,.95,1.7,W,L,.16,.16,6)
    for a,z0,z1,y in ((7.2,15.4,17.,-1.7),(4.,17.,18.6,-1.8)):
        cub(q,-a,a,y,1.6,z0,z1,P)
        cub(q,-a-.3,a+.3,y-.3,1.9,z1-.02,z1+.35,W)
    disc(q,0.,-1.86,17.,1.55,W,20)
    disc(q,0.,-1.92,17.,1.25,'Smalț 1',20)
    turn_cu_ceas(q,19.4,1.9)
    # Behind the dome: the peasants' hall with arches on its long sides, the passage and the fish hall.
    cub(q,-17.,17.,54.7,86.,0.,8.4,P)
    r = Loc(q,0.,0.,0.,pi/2)
    sarpanta(r,54.7,86.,-17.,17.,8.4,3.4,0.,0.,T,P,.7)
    cub(q,-2.,2.,57.,84.,11.2,12.7,'cool')
    cub(q,-2.4,2.4,56.6,84.4,12.7,13.,T)
    f = Loc(q,-17.,70.4,0.,-pi/2)
    for i in range(6):
        arcada(f,-12.4+4.96*i,0.,.9,3.2,5.6,W,'honey',.34,.3,9)
    cub(q,-13.,13.,92.,112.,0.,8.,P)
    manzarda(q,-13.,13.,92.,112.,8.,((.02,-.7),(3.4,7.4),(3.5,8.)),T)
    cub(q,-4.4,4.4,99.8,104.2,11.3,12.9,'cool')
    manzarda(q,-4.4,4.4,99.8,104.2,12.9,((.02,-.4),(.9,1.9)),T)


for name,tone,shade in (('Marchiză roșie','c8402f','a53023'),('Marchiză albastră','3c6fa6','2d5583'),('Marchiză verde','3f8058','2f6344'),
                        ('Marchiză galbenă','e3ab3e','c18a2a'),('Marchiză portocalie','dd7434','b85a25'),('Marchiză turcoaz','3f9196','2d7175')):
    surface(name,tone,.82,texture=(shade,(5.,5.,5.),.004))
p = city_parts()
halele = Loc(p,*HALE,0.,axa,K)
hale(halele)
p.draw('Halele Centrale',0,0,0)
for u,v,w,l in ((0.,4.5,74.,14.),(0.,32.,72.,46.),(0.,84.,36.,58.)):
    x, d, _ = halele.point(u,v)
    plots.reserve(x,d,w*K,l*K,axa,fixed=True)


# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Grădina și tramvaiul')
for tone,shade in (('d8433a','96292a'),('f2c13a','c98a22'),('f6f1e6','cfd3b0'),('e0709a','a9446c'),('7f5aa8','57397a'),('e8823a','b3551f')):
    surface('Floare '+tone,tone,.85,texture=(shade,(9.,9.,9.),.04))
flori = ['Floare '+t for t in ('d8433a','f2c13a','f6f1e6','e0709a','7f5aa8','e8823a')]
surface('Oțel','c6cbcd',.42,.5)
surface('Tramvai galben','f0b42a',.35,.1)
surface('Tramvai crem','f3ebd8',.4)


def inel(q, x, d, r0, r1, z0, z1, m, n=56):
    """A kerb ring: its flat top at z1, both edges down to z0."""
    for i in range(n):
        a, b = 2*pi*i/n, 2*pi*(i+1)/n
        A, B = (cos(a),sin(a)), (cos(b),sin(b))
        q.face([(x+r0*A[0],d+r0*A[1],z1),(x+r1*A[0],d+r1*A[1],z1),(x+r1*B[0],d+r1*B[1],z1),(x+r0*B[0],d+r0*B[1],z1)],m)
        q.face([(x+r1*A[0],d+r1*A[1],z0),(x+r1*B[0],d+r1*B[1],z0),(x+r1*B[0],d+r1*B[1],z1),(x+r1*A[0],d+r1*A[1],z1)],m)
        q.face([(x+r0*B[0],d+r0*B[1],z0),(x+r0*A[0],d+r0*A[1],z0),(x+r0*A[0],d+r0*A[1],z1),(x+r0*B[0],d+r0*B[1],z1)],m)


def alee(q, x0, d0, x1, d1, w, z, m):
    """A straight path between two points."""
    n = w/2/hypot(x1-x0,d1-d0)
    u, v = -(d1-d0)*n, (x1-x0)*n
    q.face([(x0-u,d0-v,z),(x1-u,d1-v,z),(x1+u,d1+v,z),(x0+u,d0+v,z)],m)


def rond(q, x, d, r, tonuri, z=0.):
    """A round flower bed in three rings."""
    for k,(a,b,h) in enumerate(((1.,.8,.07),(.78,.48,.12),(.46,.14,.17))):
        rings(q,[[(x+r*c*cos(i*pi/10),d+r*c*sin(i*pi/10),z+w) for i in range(20)] for w,c in ((0.,a),(h,a),(h+.03,b))],tonuri[k])


def banca(q, x, d, a, w=.36):
    """A bench whose front looks along the outward normal of a."""
    f = Loc(q,x,d,0.,a)
    f.block(0.,0.,.078,w,.1,.018,'Lemn')
    f.block(0.,.06,.15,w,.014,.08,'Lemn')
    for e in (-1,1):
        f.block(e*.36*w,.01,.036,.02,.1,.072,'Fier')


gx, gd = BUCLA
p = city_parts()
inel(p,gx,gd,3.3,3.44,0.,.07,'Bordură')
p.draw('Bordura grădinii',0,0,0)
a = city_parts()
for k,z in ((45.,.056),(135.,.062)):
    c, s = cos(radians(k)+axa), sin(radians(k)+axa)
    alee(a,gx-3.28*c,gd-3.28*s,gx+3.28*c,gd+3.28*s,.62,z,'Alee')
a.face([(gx+1.02*cos(i*pi/12),gd+1.02*sin(i*pi/12),.068) for i in range(24)],'Alee')
a.draw('Allée',0,0,0)
p = city_parts()
rond(p,gx,gd,.62,('Floare d8433a','Floare f2c13a','Floare f6f1e6'),.068)
for w,h,z,m in ((.34,.1,.068,'Bordură'),(.27,.4,.168,'Hală albă'),(.33,.05,.568,'Bordură')):
    p.block(gx,gd,z+h/2,w,w,h,m)
lathe(p,gx,gd,[(.61,.11),(.66,.16),(.74,.13),(.78,.06),(.83,.085),(.92,.08),(.98,.02)],'Bronz',8)
for k in range(4):
    f = radians(90*k)+axa
    banca(p,gx+1.3*cos(f),gd+1.3*sin(f),f-pi/2)
    for e in (-1,1):
        rond(p,gx+2.25*cos(f+e*.33),gd+2.25*sin(f+e*.33),.3,(flori[(2*k+(e > 0))%6],flori[(2*k+3)%6],'Gard viu'),.05)
p.draw('Bustul și ronduri de flori',0,0,0)


def bucla(phi):
    """A point of the loop. phi runs anticlockwise from the east."""
    return pt(.2+RAZA*cos(phi),15.4-RAZA*sin(phi))


# In along the eastern side of the square, once round the garden, out again beside itself. The track never crosses itself.
LINIE = [pt(4.5,s) for s in (54.,46.,38.,30.,22.,17.)]+[bucla(radians(9*i)) for i in range(31)]
LINIE += [pt(1.38+2.5*sin(radians(15*i)),22.2-2.5*cos(radians(15*i))) for i in range(7)]+[pt(3.88,s) for s in (26.,32.,40.,48.,54.)]
cale = [(x,d) for x,d,_,_ in bd._walk(LINIE,.4)]
sina, fire = city_parts(), city_parts()
tramway(sina,fire,cale,[(0.,.006,.56,'Pavaj închis')]+[(e*.15,.022,.024,'Fier') for e in (-1,1)],(0.,),1.15,wire_mat='Fier',wire_radius=.005)
sina.draw('Road bed',0,0,0)


def pe_cale(l):
    """A point of the line, l metres from its start, and the bearing of the track there."""
    for (a,b),(c,e) in zip(cale,cale[1:]):
        n = hypot(c-a,e-b)
        if l < n:
            return a+(c-a)*l/n, b+(e-b)*l/n, atan2(e-b,c-a)
        l -= n
    return *cale[-1], -pi/2


def stalp(q, x, d, brat, a, h=1.22):
    """A pole of the contact line with an arm of brat metres in direction a."""
    q.vertical(x,d,0.,h,.022,'Fier',.015,5)
    q.tube((x,d,h-.03),(x+brat*cos(a),d+brat*sin(a),h-.07),.009,'Fier',n=4)
    plots.reserve(x,d,.3,.3,fixed=True)


for i in range(9):
    f = radians(12.+30.*i)
    x, d = pt(.2+5.*cos(f),15.4-5.*sin(f))
    stalp(fire,x,d,.7,atan2(gd-d,gx-x))
for i in range(6):
    s = 24.5+5.2*i
    stalp(fire,*pt(5.08,s),1.2,pi+axa)
fire.draw('Tramvai • rețea',0,0,0)


sticla_tramvai = surface('Geam de tramvai','334655',.19,.32,glow=1.02)
sticla_tramvai.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color('ffcf86')


def vagon(q, x, d, a, bot):
    """One part of the tram. bot is the end with the driver's cab, 1 or -1."""
    f, L, w = Loc(q,x,d,.022,a), 1.85, .235
    b0, b1 = (-L/2+(.08 if bot < 0 else 0.)), (L/2-(.08 if bot > 0 else 0.))
    for z0,z1,o,m,cap in ((.05,.09,.94,'Fier',False),(.09,.27,1.,'Tramvai galben',False),(.27,.47,.965,'Geam de tramvai',False),(.47,.52,1.,'Tramvai galben',False),(.52,.575,.9,'Tramvai crem',True)):
        e0, e1 = (-L/2 if z1 <= .27 or z0 >= .52 else b0), (L/2 if z1 <= .27 or z0 >= .52 else b1)
        rings(f,[[(e0,-w*o,z),(e1,-w*o,z),(e1,w*o,z),(e0,w*o,z)] for z in (z0,z1)],m,cap)
    for i in range(7):                                             # window posts and doors
        u = -.78*L/2+i*.78*L/6
        for e in (-1,1):
            f.block(u,e*(w+.002),.37,.05 if i in (1,5) else .022,.014,.2,'Tramvai galben')
            if i in (2,4):
                f.block(u+.06,e*(w+.006),.27,.18,.008,.34,'cool')
    for e in (-.3,.3):                                             # bogies
        f.block(e*L,0.,.045,.34,.42,.09,'Fier')
        f.block(e*L*1.02,0.,.61,.22,.3,.07,'Tablă')
    if bot:
        u = bot*(L/2-.01)
        f.block(u,0.,.18,.03,.4,.1,'Tramvai crem')
        for e in (-.13,.13):
            f.block(u+bot*.016,e,.15,.014,.06,.05,'opal')
        f.block(u-bot*.06,0.,.62,.1,.3,.07,'Tramvai galben')
        f.block(u-bot*.01,0.,.62,.012,.2,.05,'amber')
        if bot > 0:
            lamp('Faruri',xyz(*f.point(u+.041,0,.21)),8.,.1,'ffe2aa',xyz(*f.point(u+1.05,0,-.02)))
    if bot > 0:                                                    # the pantograph
        f.tube((-.2,-.1,.575),(-.05,-.1,.8),.012,'Fier',n=4)
        f.tube((-.05,-.1,.8),(-.2,-.1,1.13),.012,'Fier',n=4)
        f.tube((-.2,.1,.575),(-.05,.1,.8),.012,'Fier',n=4)
        f.tube((-.05,.1,.8),(-.2,.1,1.13),.012,'Fier',n=4)
        f.block(-.2,0.,1.14,.03,.3,.012,'Fier')


def tramvai(q, l):
    """A tram of two parts, its middle l metres along the line."""
    for i in (0,1):
        x, d, a = pe_cale(l+(i-.5)*1.95)
        vagon(q,x,d,a,1 if i else -1)
    x, d, a = pe_cale(l)
    f = Loc(q,x,d,.022,a)
    f.block(0.,0.,.3,.1,.36,.42,'Fier')


p = city_parts()
tramvai(p,38.6+radians(234.)*RAZA)
tramvai(p,25.5)
p.draw('Tramvaie',0,0,0)
for l in (38.6+radians(234.)*RAZA,25.5):
    for e in (-1.6,-.5,.5,1.6):
        x, d, a = pe_cale(l+e)
        plots.reserve(x,d,1.2,.6,a,fixed=True)


def pe_sina(x, d, r=.72):
    """Whether a point is on the tracks or right beside them."""
    return min(hypot(x-a,d-b) for a,b in cale) < r


# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Târgul')
for name,tone,shade in (('Roșii','cf3f2c','a02c1f'),('Varză','9dbb62','7a9a45'),('Ardei','e6b833','c48f22'),('Morcovi','e0752c','b9561c'),('Struguri','6b4a7a','4e3459'),
                        ('Mere','b9402e','8d2c20'),('Cartofi','b9925f','94713f'),('Salată','6fa23c','4f7b28'),('Lămâi','eed24a','cfae2c'),('Vinete','4a3350','33213a')):
    surface(name,tone,.6,texture=(shade,(17.,17.,17.),.03))
marfa = ('Roșii','Varză','Ardei','Morcovi','Struguri','Mere','Cartofi','Salată','Lămâi','Vinete','Roșii','Salată')
tende = ('Marchiză roșie','Marchiză albastră','Marchiză verde','Marchiză galbenă','Marchiză portocalie','Marchiză turcoaz')


def umbrela(q, x, d, r, z, tone, alt='Pânză', n=8, h=None):
    """A striped umbrella: its edge at height z, the tip above it."""
    h = h or .32*r
    q.vertical(x,d,0.,z+h,.014,'Fier',n=4)
    for i in range(n):
        a, b = 2*pi*i/n, 2*pi*(i+1)/n
        A, B = (x+r*cos(a),d+r*sin(a)), (x+r*cos(b),d+r*sin(b))
        q.face([(*A,z),(*B,z),(x,d,z+h)],alt if i%2 else tone)
        q.face([(*A,z-.045),(*B,z-.045),(*B,z),(*A,z)],alt if i%2 else tone)


def galeata(q, u, v, z, tone):
    """A bucket of flowers."""
    lathe(q,u,v,[(z,.035),(z+.075,.045)],'Oțel',6)
    lathe(q,u,v,[(z+.07,.045),(z+.13,.075),(z+.17,.03)],tone,6)


def taraba(q, x, d, a, fel, tone):
    """A stall: marfa (goods in sloping crates), flori (flowers in buckets)."""
    f = Loc(q,x,d,0.,a)
    if fel == 'flori':
        for j,(v,z) in enumerate(((-.24,.0),(-.08,.09),(.08,.18))):
            if z:
                f.block(0.,v+.02,z/2,.86,.15,z,'Lemn')
            for i in range(6):
                galeata(f,-.36+.144*i,v,z,look.choice(flori))
    else:
        f.block(0.,-.02,.08,.8,.5,.16,look.choice(('Lemn','Cărămiziu','Tablă verde','Lemn')))
        n = look.choice((3,4,4,5))
        for i in range(n):
            u0, u1, m = -.4+.8*i/n+.012, -.4+.8*(i+1)/n-.012, look.choice(marfa)
            f.face([(u0,-.29,.155),(u1,-.29,.155),(u1,.09,.27),(u0,.09,.27)],m)
            f.face([(u0,-.3,.1),(u1,-.3,.1),(u1,-.3,.165),(u0,-.3,.165)],'Lemn')
            f.face([(u0,-.29,.155),(u0,.09,.27),(u0,.09,.16),(u0,-.29,.05)],'Lemn')
        if look.random() < .6:                                     # crates on the ground beside it
            for j in range(look.choice((2,3,4))):
                u = -.33+.22*j
                f.block(u,-.46,.045,.19,.15,.09,'Lemn')
                f.block(u,-.46,.095,.16,.12,.03,look.choice(marfa))
    f.block(0.,-.08,.5,.04,.04,.03,bd._spark('ffd08c',7.))
    if fel == 'flori':
        for u in (-.36,0,.36):
            f.vertical(u,-.344,.371,.429,.025,'opal',n=6)
        lamp('Florar',xyz(*f.point(0,-.421,.41)),1.65,.082,'ffd49a')
    roof = look.random()
    if roof < .45:
        for u in (-.42,.42):
            f.vertical(u,-.31,0.,.5,.012,'Fier',n=4)
            f.vertical(u,.27,0.,.64,.012,'Fier',n=4)
        copertina(f,0.,.29,.64,.92,.66,.14,tone,6,.05)
    elif roof < .8:
        for u in (-.42,.42):
            for v in (-.3,.28):
                f.vertical(u,v,0.,.56,.012,'Fier',n=4)
        copertina(Loc(f,0.,0.,0.,0.),0.,0.,.7,.92,.36,.14,tone,6,.05)
        copertina(Loc(f,0.,0.,0.,pi),0.,0.,.7,.92,.36,.14,tone,6,.05)
    else:
        umbrela(q,*f.point(0.,.0)[:2],.5,.55,tone)


def sat(t, s, w=.8, l=.7, r=.45):
    """Whether a stall may stand at t, s: off the tracks and off everything reserved."""
    x, d = pt(t,s)
    return plots.fits(x,d,w,l,axa) and not pe_sina(x,d,r)


p, locuri = city_parts(), []
for s in (3.05,5.15):                                              # the flower sellers in front of the halls
    for i in range(14):
        t = -7.3+1.05*i
        if abs(t) > 1.3 and sat(t,s):
            locuri.append((t,s,'flori'))
for j in range(9):                                                 # the rows of the market, with a passage in each
    s, gol = 24.2+2.35*j, look.choice((3,5,7,9))
    for i in range(14):
        t = -10.9+1.03*i+look.uniform(-.05,.05)
        if t < 2.95 and i != gol and i != gol+1 and sat(t,s):
            locuri.append((t,s,'marfa' if look.random() < .93 else 'flori'))
for j in range(8):
    s = 6.6+2.3*j
    for i in range(6):
        t = -11.1+1.05*i+look.uniform(-.05,.05)
        if i != 2+j%2 and sat(t,s,r=.95) and hypot(t-.2,s-15.4) > 5.7:
            locuri.append((t,s,'marfa'))
tarabe = []
for t,s,fel in locuri:
    x, d = pt(t,s)
    plots.reserve(x,d,.9,.95,axa,fixed=True)
    tarabe.append((x,d))
    taraba(p,x,d,axa+look.uniform(-.03,.03),fel,look.choice(tende))
p.draw('Tarabe',0,0,0)
print('TARABE',len(locuri))


def poarta_cu_flori():
    """Florists' arch on the way to the hall. Two wooden handcarts carry the extra buckets."""
    b = city_parts()
    f = Loc(b,*pt(0,7.55),0,axa)
    rng = Random(105)
    for s in (-1,1):
        g = Loc(f,3.21*s,-.28,0,-s*.22)
        for v in (-.35,.35):
            for u in (-.43,.43):
                g.tube((u,v-.033,.115),(u,v+.033,.115),.115,'Fier',n=10)
                g.tube((u,v-.04,.115),(u,v+.04,.115),.077,'Aur',n=8)
            g.block(0,v,.295,1.26,.035,.117,'Tablă verde')
            g.block(.73*s,v,.22,.47,.034,.038,'Lemn')
        g.block(0,0,.22,1.26,.71,.08,'Lemn')
        for j in range(7):
            for k in range(3):
                galeata(g,(j-3)*.176,(k-1)*.209,.264,flori[(j//2+k+s)%6])
        for edge in (-1.04,1.04):
            g.vertical(edge,0,0,1.28,.019,'Bronz',n=5)
        # Decorative strings across the carts. Avoid the overhead tram wires in the loop.
        def wire(t):
            return (2.08*(t-.5),0,1.28-.68*t*(1-t))
        for j in range(12):
            a, c = wire(j/12), wire((j+1)/12)
            g.tube(a,c,.008,'Fier',n=3)
            g.vertical(a[0],0,a[2]-.072,a[2],.03,'opal',n=5)
        lamp('Cărucior',xyz(*g.point(0,0,.917)),6.,.14,'ffd399')
    # An arched trellis between the stalls. The colours repeat the beds in the tram loop.
    for s in (-1,1):
        f.block(s*1.34,0,.565,.09,.17,1.13,'Tablă verde')
        lathe(f,s*1.34,0,[(0,.19),(.24,.23),(.27,.24)],'Tablă roșie',7)
    def arc(i):
        a = i*pi/20
        return (1.34*cos(a),0,1.12+.99*sin(a))
    for i in range(21):
        x,_,z = arc(i)
        if i:
            f.tube(arc(i-1),arc(i),.066,'Gard viu',n=6)
        f.vertical(x,-.08,z-.105,z-.035,.037,'opal',n=5)
        for j in range(5):
            u, v, h = x+rng.uniform(-.103,.103),rng.uniform(-.108,.05),z+rng.uniform(0,.133)
            lathe(f,u,v,[(h-.096,.024),(h,.096),(h+.074,.049)],rng.choice([flori[0],flori[2],flori[3],'Gard viu']),6)
    for s in (-1,1):
        lamp('Poartă',xyz(*f.point(s*.97,-.46,1.42)),8.,.14,'ffc289')
    b.draw('Intrarea în piața de flori',0,0,0)


poarta_cu_flori()


def masina(p, x, d, a, culoare, fel='mic', z=0.):
    """A car (mic), a van (duba) or a small truck (camion). Its nose points along u."""
    q = Loc(p,x,d,z,a)
    L, W = dict(mic=(.86,.36),duba=(1.02,.4),camion=(1.2,.42))[fel]
    for e in (-.29,.29):                                           # wheels
        q.block(e*L,0.,.05,.14,W+.012,.1,'Fier')
    q.block(0.,0.,.075,.96*L,.98*W,.04,'Fier')
    if fel == 'mic':
        rings(q,[[(e*L/2*c,f*W/2*c,h) for e,f in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,c in ((.09,.95),(.12,1.),(.19,1.),(.215,.96))],culoare)
        rings(q,[[(u,v,h) for u,v in r] for h,r in ((.215,((-.31,-.155),(.2,-.155),(.2,.155),(-.31,.155))),(.305,((-.24,-.135),(.05,-.135),(.05,.135),(-.24,.135))))],'cool')
        q.block(-.095,0.,.313,.27,.26,.016,culoare)
    elif fel == 'duba':
        rings(q,[[(e*L/2+(0. if e < 0 else -.12*(h > .3)),f*W/2,h) for e,f in ((-1,-1),(1,-1),(1,1),(-1,1))] for h in (.09,.3,.46)],culoare)
        q.face([(L/2+.004,-.42*W,.3),(L/2+.004,.42*W,.3),(L/2-.115,.42*W,.43),(L/2-.115,-.42*W,.43)],'cool')
        for f in (-1,1):
            q.face([(.2*L,f*(W/2+.007),.27),(.42*L,f*(W/2+.007),.27),(.38*L,f*(W/2+.007),.42),(.2*L,f*(W/2+.007),.42)][::f],'cool')
    else:
        q.block(.4*L,0.,.2,.22*L,W,.2,culoare)
        q.block(.38*L,0.,.36,.17*L,.92*W,.12,'cool')
        q.block(.385*L,0.,.43,.18*L,.94*W,.02,culoare)
        q.block(-.12*L,0.,.13,.74*L,W,.05,'Lemn')
        for e in (-1,1):
            q.block(-.12*L,e*(W/2-.01),.2,.74*L,.02,.1,'Lemn')
        q.block(-.49*L,0.,.2,.02,W,.1,'Lemn')
        for i in range(6):
            q.block(-.44*L+.13*i,look.uniform(-.08,.08),.2,.12,.34,.08,look.choice(marfa))
    for f in (-1,1):
        q.block(L/2-.005,f*.35*W,.15,.02,.05,.04,'opal')
        q.block(-L/2+.005,f*.35*W,.17,.02,.04,.05,'c0392b')


vopsele = ('b8322b','e8e4dc','31475f','8d959c','2c3136','d9a43a','5f7f8c','efece6','f4f1ea','6f1f24','3f6b57')
p = city_parts()
for i in range(11):                                                # vans and trucks along the left edge of the market
    s = 5.5+3.7*i+look.uniform(-.3,.3)
    masina(p,*pt(-12.05,s),axa+pi/2+(pi if look.random() < .5 else 0.),look.choice(('f4f1ea','e8e4dc','f4f1ea','c9bfa8','5f7f8c','d9a43a')),look.choice(('duba','duba','camion')))
for t,s,fel,k in ((2.3,24.2,'duba',.5),(-1.6,38.3,'camion',0.),(2.4,33.6,'camion',.5),(-6.2,31.3,'duba',.5)):
    x, d = pt(t,s)
    if plots.fits(x,d,1.,.6,axa+pi*k):
        plots.reserve(x,d,1.1,.6,axa+pi*k,fixed=True)
        masina(p,x,d,axa+pi*k,look.choice(('f4f1ea','c9bfa8','e8e4dc')),fel)
for i in range(13):                                                # traffic on the street to the left
    s = 1.5+4.1*i+look.uniform(-.8,.8)
    t, spate = look.choice(((-13.2,0.),(-14.6,pi)))
    masina(p,*pt(t,s),axa+pi/2+spate,look.choice(vopsele),look.choice(('mic','mic','mic','duba')))
p.draw('Autovehicule',0,0,0)

ruhe = ['b8433a','2f4d6e','e8dcc4','6b7f4f','c98d3a','7a4a68','3b3f46','d9d4c8','4f8a8b','a35a3a','d9b9a0','5b6f8a']
oameni = []
for j in range(9):
    s = 25.3+2.35*j
    for i in range(20):
        t = look.uniform(-11.2,3.)
        x, d = pt(t,s+look.uniform(-.2,.2))
        if plots.fits(x,d,.25,.25) and not pe_sina(x,d,.5):
            oameni.append((x,d,0.,look.choice((1,1,2,2,3))))
for j in range(8):
    s = 7.7+2.3*j
    for i in range(8):
        x, d = pt(look.uniform(-11.4,-5.),s+look.uniform(-.2,.2))
        if plots.fits(x,d,.25,.25) and not pe_sina(x,d,.5):
            oameni.append((x,d,0.,look.choice((1,2,2,3))))
for i in range(70):                                                # in front of the halls and round the garden
    t, s = look.uniform(-8.,8.4), look.choice((1.3,1.7,4.1,6.6,7.4,8.4))+look.uniform(-.25,.25)
    x, d = pt(t,s)
    if plots.fits(x,d,.25,.25) and not pe_sina(x,d,.5):
        oameni.append((x,d,0.,look.choice((1,1,2,2,3))))
for f,r in ((10.,1.9),(100.,1.55),(190.,1.8),(280.,1.6),(320.,2.6),(135.,2.2),(225.,2.7),(45.,2.4)):
    a = radians(f)+axa
    oameni.append((gx+r*cos(a),gd+r*sin(a),.07,look.choice((1,2))))
# Keep parcels, shoppers and flower buckets out of one another's way.
florari = [pt(t,7.66) for t in (-4.,-3.,-2.35,-1.34,1.34,2.35,3.,4.)]
oameni = [(x,d,z,n) for x,d,z,n in oameni if all(hypot(x-u,d-v) > .47 for u,v in florari)]
for t,s,n in ((-.42,7.75,2),(.54,7.3,2),(-3.,8.54,3),(2.83,8.64,2),(1.78,8.42,1),(.14,9.2,3)):
    oameni.append((*pt(t,s),0.,n))
strollers('Oameni la târg',71,oameni,ruhe,.375)
print('OAMENI',len(oameni))


# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Castani, terase, bulevardul')
frunze = [foliage('Frunză '+h,h) for h in ('44692f','5a8639','739c45','8fae54','a9bd68','3d602b','c7cf86','f1e4d0','eccfc2')]


class Castani:
    """Horse chestnuts in bloom. Leaves close round a dark core, white candles stand on the crown."""
    def __init__(self, nume, adiere=.34):
        self.nume, self.adiere, self.leaves, self.wood = nume, adiere, Batch(frunze), city_parts()

    def pom(self, x, d, h, r, *, n=420, tonuri=(1,1,2,2,3), z=None, trunchi=.24, lumanari=24):
        rng = Random(round(x*971)+round(d*389))
        z = sol(x,d) if z is None else z
        span = TreeSpan(x,d,z,self.leaves)
        self.wood.vertical(x,d,z-.05,z+.5*h,.03*h+.01,'Bark',.02*h,5)
        middle, tall, first = z+h*(1+trunchi)/2, h*(1-trunchi)/2, rng.uniform(0,pi)
        lobes = [(0.,0.,-.08,.74),(rng.uniform(-.2,.2),rng.uniform(-.2,.2),.46,.54)]
        for j in range(6):
            a, o = first+j*pi/3+rng.uniform(-.3,.3), rng.uniform(.4,.58)
            lobes.append((o*cos(a),o*sin(a),rng.uniform(-.4,.2),rng.uniform(.42,.6)))
        total = sum(q*q for *_,q in lobes)
        for a,b,c_,q in lobes:
            m, spin = max(8,round(n*q*q/total)), rng.uniform(0,2*pi)
            for j in range(m):
                s = 1-1.7*(j+.5)/m
                e, t = sqrt(1-s*s), spin+2.39996*j
                o, f = Vector((e*cos(t),e*sin(t),s)), q*rng.uniform(.86,1.1)
                at = Vector((x+(a+o.x*f)*r,d+(b+o.y*f)*r,middle+(c_+o.z*f)*tall))
                side = Vector((-sin(t),cos(t),0))
                along = side.lerp(o.cross(side),rng.random())
                along = (along+o*rng.uniform(-.34,.34)).normalized()
                wide = (o.cross(along)+o*rng.uniform(-.3,.3)).normalized()
                l = r*rng.uniform(.11,.17)*(260/n)**.42
                tone = 0 if s < -.2 and rng.random() < .6 else rng.choice(tonuri)
                self.leaves.face([xyz(*(at+w)) for w in (-along*l,wide*l*.66,along*l,-wide*l*.66)],tone)
        for j in range(lumanari):
            a, s = 2.39996*j+first, .08+.86*(j+.5)/max(1,lumanari)
            e = sqrt(1-s*s)*rng.uniform(.93,1.05)
            c_ = Vector((x+r*1.02*e*cos(a),d+r*1.02*e*sin(a),middle+tall*1.05*s))
            w, up, side = .032*h, .1*h*rng.uniform(.8,1.15), Vector((-sin(a),cos(a),0))
            out = Vector((cos(a),sin(a),0))*.3*up
            self.leaves.face([xyz(*(c_+v)) for v in (-side*w,side*w,side*w*.3+out+Vector((0,0,up)),-side*w*.3+out+Vector((0,0,up)))],7+(j%3 == 0))
        # The core keeps light from shining straight through the crown.
        core = [[(x+r*q*cos(j*pi/3),d+r*q*sin(j*pi/3),middle+tall*c_) for j in range(6)] for c_,q in ((-.8,.36),(-.15,.76),(.6,.44))]
        for low,high in zip(core,core[1:]):
            for j in range(6):
                self.leaves.face([xyz(*w) for w in (low[j],low[(j+1)%6],high[(j+1)%6],high[j])],5)
        self.leaves.face([xyz(*w) for w in core[2]],5)
        span.finish()

    def gata(self):
        ob = self.leaves.flush(self.nume)
        ob['breeze'] = self.adiere
        self.wood.draw('Trunchiuri',0,0,0)


tonuri = ((1,1,2),(1,2,2,3),(2,2,3),(1,2,3),(0,1,1,2))
gradina = Castani('Chestnut canopy')
for f,r,h in ((0.,2.8,1.75),(30.,2.86,1.6),(62.,2.8,1.8),(90.,2.75,1.7),(118.,2.84,1.85),(152.,2.8,1.65),(180.,2.8,1.8),(208.,2.84,1.4),(332.,2.84,1.4),(244.,2.86,1.15),(296.,2.86,1.15)):
    a = radians(f)+axa
    gradina.pom(gx+r*cos(a),gd+r*sin(a),h,.4*h,n=460,z=.05,tonuri=look.choice(tonuri),lumanari=30)
gradina.gata()

plan('Gravel',(7.2,9.05,1.,56.),.006,'Alee')
alee_ = Castani('Chestnut avenue')
for i in range(17):
    s = 8.2+2.75*i
    alee_.pom(*pt(6.45,s),look.uniform(1.65,1.95),look.uniform(.62,.74),n=460,z=.0,tonuri=look.choice(tonuri),lumanari=28)
for i in range(19):
    s = 5.4+2.75*i
    alee_.pom(*pt(9.75,s),look.uniform(1.65,1.95),look.uniform(.62,.74),n=460,z=.0,tonuri=look.choice(tonuri),lumanari=28)
for i in range(5):                                                 # beside the left flank of the halls
    alee_.pom(*pt(-8.75,.6-2.7*i),1.7,.62,n=360,z=.0,tonuri=(1,2,2,3),lumanari=20)
for t in (11.0,15.75):
    for i in range(25):
        s = -13.+2.85*i
        if -3. < s < 57. or t > 12.:
            alee_.pom(*pt(t,s),look.uniform(1.55,1.85),look.uniform(.56,.7),n=280,z=None,tonuri=look.choice(tonuri),lumanari=16)
for s in (1.5,4.5,7.5,10.5,13.5):
    alee_.pom(*pt(-15.55,s-12.),1.6,.58,n=220,z=.0,tonuri=(1,2,2,3),lumanari=10)
alee_.gata()

p = city_parts()
q = Loc(p,*HALE,0.,axa)                                            # u = t, v = -s
for t in (11.42,15.18,-12.42,-15.38):
    cub(q,t-.045,t+.045,-56.,12.25,-.02,.04,'Bordură')
for i in range(1,26):
    s = -14.+2.75*i
    cub(q,13.27,13.33,-s-.7,-s,-.014,-.008,'Hală albă')
    cub(q,-13.93,-13.87,-s-.7,-s,-.014,-.008,'Hală albă')
for i in range(17):                                                # benches between the chestnuts
    s = 6.8+2.75*i
    banca(p,*pt(7.05,s),axa-pi/2)
    banca(p,*pt(9.2,s),axa+pi/2)
for j in range(4):                                                 # the café in front of the right pavilion
    for i in range(6):
        t, s = 7.1+.78*i+.2*(j%2), 1.7+.86*j
        if plots.fits(*pt(t,s),.55,.55,axa) and (7.0 > t or t > 9.0 or s < 5.6):
            x, d = pt(t,s)
            m = ('Pânză','Marchiză roșie','Pânză')[(i+j)%3]
            umbrela(p,x,d,.31,.46,m,m,8)
            lathe(p,x,d,[(0.,.03),(.13,.03),(.135,.13),(.15,.13)],'Fier',7)
            for k in range(3):
                a = 2.1*k+i
                p.block(x+.22*cos(a),d+.22*sin(a),.05,.09,.09,.1,'Lemn')
            plots.reserve(x,d,.6,.6,axa,fixed=True)
p.draw('Terase, bănci, borduri',0,0,0)


def hala_piata(q, t0, t1, s0, s1, h=.92, rise=.42):
    """A long open shed of the market: green roof on posts, goods in rows beneath."""
    f = Loc(q,*HALE,0.,axa)
    v0, v1 = -s1, -s0
    r = Loc(f,0.,0.,0.,pi/2)
    sarpanta(r,v0,v1,-t1,-t0,h,rise,0.,0.,'Tablă verde','Tablă verde',.12)
    cub(f,(t0+t1)/2-.06,(t0+t1)/2+.06,v0+.12,v1-.12,h+.55*rise,h+rise+.06,'Tablă')
    n = round((v1-v0)/1.4)
    for i in range(n+1):
        v = v0+(v1-v0)*i/n
        for t in (t0+.1,t1-.1):
            f.vertical(t,v,0.,h+.05,.028,'Fier',n=4)
        cub(f,t0+.1,t1-.1,v-.02,v+.02,h-.03,h+.03,'Fier')
    for t in ((t0+t1)/2-.33*(t1-t0)/1.4,(t0+t1)/2+.33*(t1-t0)/1.4):
        for i in range(n):
            v = v0+(v1-v0)*(i+.5)/n
            f.block(t,v,.09,.4,1.05,.18,'Lemn')
            f.block(t,v,.2,.36,1.,.04,look.choice(marfa))


p = city_parts()
hala_piata(p,8.05,9.55,-13.6,-1.4)
hala_piata(p,9.85,11.1,-13.6,-1.4,.88,.4)
p.draw('Piața de lângă hale',0,0,0)
x, d = pt(9.55,-7.5)
plots.reserve(x,d,3.4,12.6,axa,fixed=True)


def troleibuz(p, x, d, a, culoare='3c8a8f'):
    """A trolleybus: low body, big windows, two poles up to the wires."""
    f, L, w = Loc(p,x,d,-.02,a), 2.45, .25
    for z0,z1,o,m,cap in ((.05,.1,.95,'Fier',False),(.1,.28,1.,culoare,False),(.28,.5,.965,'cool',False),(.5,.55,1.,'Tramvai crem',False),(.55,.61,.92,'Tramvai crem',True)):
        rings(f,[[(-L/2,-w*o,z),(L/2,-w*o,z),(L/2,w*o,z),(-L/2,w*o,z)] for z in (z0,z1)],m,cap)
    for i in range(8):
        for e in (-1,1):
            f.block(-.42*L+i*.12*L,e*(w+.004),.39,.025,.014,.2,'Tramvai crem')
    for e in (-.3,.3):
        f.block(e*L,0.,.05,.18,2*w+.01,.1,'Fier')
        f.tube((-.35,e*.35,.61),(-.95,e*.5,1.12),.011,'Fier',n=4)
    f.block(.1,0.,.64,.7,.34,.07,'Tablă')
    for e in (-.15,.15):
        f.block(L/2+.004,e,.17,.012,.07,.05,'opal')


p = city_parts()
for i in range(30):                                                # the boulevard: towards the viewer on the left, away on the right
    s = -12.+2.3*i+look.uniform(-.7,.7)
    if look.random() < .78:
        t, a = look.choice(((12.25,axa-pi/2),(12.85,axa-pi/2),(13.8,axa+pi/2),(14.4,axa+pi/2)))
        masina(p,*pt(t,s),a,look.choice(vopsele),look.choice(('mic','mic','mic','mic','duba')),-.02)
troleibuz(p,*pt(14.45,20.5),axa+pi/2)
troleibuz(p,*pt(12.2,9.8),axa-pi/2,'c0392b')
for i in range(9):
    s = -13.+2.35*i
    masina(p,*pt(-11.4,s-1.),axa,look.choice(vopsele),look.choice(('mic','mic','duba')))
p.draw('Bulevardul',0,0,0)

# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Case și blocuri')


def casa(p, x, d, w, l, h, etaje, zid, acop, a=0., stil='patru', urcare=.6, *, magazin=False, lucarne=0, hornuri=1, bogat=True, z=None):
    """A merchant's house, w wide and l deep, h to the eaves. Its front looks along -v."""
    q = Loc(p,x,d,sol(x,d) if z is None else z,a)
    m, n, s = w/2, l/2, h/etaje
    cub(q,-m,m,-n,n,-.05,h,zid)
    cub(q,-m+.012,m-.012,-n-.03,-n+.05,-.05,look.uniform(.07,.11),'Soclu')
    for side in range(4):
        f, span = Loc(q,*((0.,-n),(m,0.),(0.,n),(-m,0.))[side],0.,side*pi/2), l if side%2 else w
        if not f.seen():
            continue
        k = max(2,round(span/.52))
        t = span/k
        usa = int(abs(7*x+3*d))%k if side == 0 else -1
        for j in range(etaje):
            for i in range(k):
                u = (i+.5)*t-span/2
                if j == 0 and i == usa:
                    arcada(f,u,0.,.02,min(.3,.6*t),.72*s,'Alb','timber',.03,.03,6)
                elif magazin and j == 0 and side == 0:
                    f.face([(u+e*.4*t,-.02,b) for e,b in ((-1,.1),(1,.1),(1,.7*s),(-1,.7*s))],look.choice(('honey','amber','cool','honey','smoke')))
                    if look.random() < .4:
                        copertina(f,u,-.03,.85*s,.92*t,.24,.08,look.choice(tende),4,.03)
                else:
                    geam(f,u,0.,(j+.28)*s,min(.2,.42*t),.46*s,'Alb',None,bogat and look.random() < .55,.022)
        if etaje > 1 and side%2 == 0:
            f.block(0.,0.,.96*s,span+.02,.05,.04,'Alb')
    cub(q,-m-.07,m+.07,-n-.07,n+.07,h-.05,h+.03,'Alb')
    if stil == 'mansarda':
        manzarda(q,-m,m,-n,n,h+.03,((.0,-.08),(.7*urcare,.18),(urcare,min(m,n)-.05)),acop)
        for i in range(max(1,round(w/.8))):
            lucarna(q,((i+.5)/max(1,round(w/.8))-.5)*(w-.3),-.95*n,h+.08*urcare,.2,.24,.4*n,zid,acop)
    elif stil == 'doua':
        sarpanta(q,-m,m,-n,n,h+.03,urcare,0.,0.,acop,zid,.08)
    else:
        e = min(.85*n,.7*m)
        sarpanta(q,-m,m,-n,n,h+.03,urcare,e,e,acop,zid,.08)
    if stil != 'mansarda':
        for i in range(lucarne):
            lucarna(q,((i+.5)/lucarne-.5)*(w-.35),-.7*n,h+.18*urcare,.2,.2,.5*n,zid,acop)
    for i in range(hornuri):
        q.block(look.uniform(-.3,.3)*w,look.uniform(-.1,.28)*l,h+.6*urcare,.11,.15,urcare+.2,look.choice(('Cărămiziu','Nisip','Gri')))


def sir(p, A, B, *, lat=(1.7,2.6), ad=(1.6,2.1), h=(1.0,1.9), magazine=0., goluri=.05, z=None, bogat=True, stiluri=('patru','doua','doua','mansarda','patru')):
    """Houses side by side from A to B, their fronts on the right-hand side."""
    t, at = atan2(B[1]-A[1],B[0]-A[0]), 0.
    lung, ultim = hypot(B[0]-A[0],B[1]-A[1]), None
    while at < lung-.9:
        w = look.uniform(*lat)
        if lung-at-w < 1.1:
            w = lung-at
        l = look.uniform(*ad)
        u, v = at+w/2, l/2
        x, d = A[0]+u*cos(t)-v*sin(t), A[1]+u*sin(t)+v*cos(t)
        at += w+(look.uniform(.5,1.) if look.random() < goluri else .015)
        if not plots.fits(x,d,w-.1,l-.1,t):
            continue
        plots.reserve(x,d,w,l,t,fixed=True)
        stil, tall = look.choice(stiluri), look.uniform(*h)
        zid = look.choice([m for m in pereti if m != ultim])
        ultim = zid
        casa(p,x,d,w,l,tall,max(1,round(tall/.58)),zid,look.choice(acoperis),t,stil,l*look.uniform(.3,.42)*(1.2 if stil == 'mansarda' else 1.),
             magazin=look.random() < magazine,lucarne=look.choice((0,0,1,2)) if stil != 'mansarda' else 0,hornuri=look.choice((1,1,2)),z=z,bogat=bogat)


def bloc(p, x, d, w, l, etaje, zid, a=0., z=None, s=.52, balcoane=None):
    """A slab block of the seventies, w long and l deep, with loggias on its long sides."""
    q, h = Loc(p,x,d,sol(x,d) if z is None else z,a), etaje*s
    cub(q,-w/2,w/2,-l/2,l/2,-.1,h,zid)
    cub(q,-w/2-.025,w/2+.025,-l/2-.025,l/2+.025,h,h+.12*s/.52,'Beton')
    cub(q,-.32*w,-.18*w,-.2*l,.24*l,h+.05,h+.42*s/.52,'Panou')
    cub(q,.12*w,.26*w,-.2*l,.24*l,h+.05,h+.42*s/.52,'Panou')
    for side in range(4):
        f, span = Loc(q,*((0.,-l/2),(w/2,0.),(0.,l/2),(-w/2,0.))[side],0.,side*pi/2), l if side%2 else w
        if not f.seen():
            continue
        lung = side%2 == 0
        k = max(1,round(span/(.6*s/.52 if lung else .75*s/.52)))
        t = span/k
        for j in range(etaje):
            for i in range(k):
                u = (i+.5)*t-span/2
                if lung and i%3 == 1:
                    f.face([(u-.44*t,-.007,(j+.08)*s),(u+.44*t,-.007,(j+.08)*s),(u+.44*t,-.007,(j+.92)*s),(u-.44*t,-.007,(j+.92)*s)],look.choice(('reveal','smoke','cool')))
                    f.block(u,-.07*s/.52,(j+.3)*s,.9*t,.035,.42*s,balcoane or 'Panou')
                elif lung or i == 0:
                    geam(f,u,0.,(j+.3)*s,.42*t,.5*s,'Alb',None,False,.02)
            if lung:
                f.block(0.,-.004,(j+.0)*s,span,.02,.05*s,'Beton')


def palat(b):
    """The Palace of Culture in metres: a white front with a raised, columned middle and corner pavilions."""
    P, W, R = 'Var', 'Alb', 'Tablă'
    cub(b,-32.4,32.4,-9.4,9.4,0.,1.7,'Soclu')
    cub(b,-32.,32.,-9.,9.,0.,15.4,P)
    for e in (-1,1):
        cub(b,e*28.-6.,e*28.+6.,-11.,11.,0.,17.4,P)
        cub(b,e*28.-6.6,e*28.+6.6,-11.6,11.6,16.6,17.8,W)
        cub(b,e*28.-6.3,e*28.+6.3,-11.3,11.3,0.,1.7,'Soclu')
        cub(b,e*28.-6.3,e*28.+6.3,-11.3,11.3,7.9,8.5,W)
        manzarda(b,e*28.-6.,e*28.+6.,-11.,11.,17.8,((.0,-.4),(4.4,1.8),(5.4,4.)),'Tablă')
        f = Loc(b,e*28.+6.,0.,0.,pi/2)
        for u in (-5.,0.,5.):
            lucarna(f,u,.35,18.4,1.9,2.,1.9,W,R)
        for v in (-4.,5.):
            b.block(e*28.-3.6,v,23.4,1.,1.7,2.6,'Cărămiziu')
    cub(b,-32.6,32.6,-9.6,9.6,14.6,15.8,W)
    sarpanta(b,-22.,22.,-9.,9.,15.8,3.8,0.,0.,R,P,.6)
    cub(b,-11.,11.,-12.,10.,0.,18.6,P)
    cub(b,-11.6,11.6,-12.6,10.,17.8,19.2,W)
    polygon(b,[(-11.6,19.2),(11.6,19.2),(0.,24.4)],-12.6,2.2,W)
    polygon(b,[(-9.2,19.9),(9.2,19.9),(0.,23.6)],-12.8,.3,P)
    b.face([(-12.1,-12.4,19.2),(0.,-12.4,24.8),(0.,10.2,24.8),(-12.1,10.2,19.2)],R)
    b.face([(0.,-12.4,24.8),(12.1,-12.4,19.2),(12.1,10.2,19.2),(0.,10.2,24.8)],R)
    f = Loc(b,12.1,0.,0.,pi/2)
    for u in (-5.6,-.6,4.4):
        lucarna(f,u,1.4,19.7,1.9,1.7,3.4,W,R)
    for i in range(6):
        u = -8.5+3.4*i
        lathe(b,u,-12.9,[(3.6,.75),(4.2,.6),(15.6,.52),(16.4,.72),(17.4,.72)],W,10)
    for j in range(2):
        for u in [-22.+3.2*i for i in range(4)]+[12.4+3.2*i for i in range(4)]:
            geam(b,u,-9.,3.2+6.2*j,1.5,3.6,W,'honey',j == 0,.25)
        for u in (-8.5,-5.1,-1.7,1.7,5.1,8.5):
            geam(b,u,-12.,3.2+6.6*j,1.5,3.8,W,'honey',False,.25)
        for e in (-1,1):
            for k in (-1,1):
                geam(b,e*28.+k*2.8,-11.,3.2+6.4*j,1.6,3.6,W,'honey',j == 0,.25)
    for j in range(2):                                             # the end towards the viewer
        for u in (-7.2,-2.4,2.4,7.2):
            geam(Loc(b,34.,0.,0.,pi/2),u,0.,3.2+6.4*j,1.6,3.6,W,None,j == 0,.25)
    for i in range(3):
        cub(b,-12.-i,12.+i,-13.9-.6*i,-12.,0.,1.4-.45*i,'Bordură')


PALAT, PK = pt(19.82,7.4), .168                                      # its long front looks over the boulevard, to the west
plots.reserve(*PALAT,69.2*PK,28.*PK,axa-pi/2,fixed=True)
p = city_parts()
palatul = Loc(p,*PALAT,0.,axa-pi/2,PK)
palat(palatul)
p.draw('Palatul Culturii',0,0,0)
p = city_parts()
for i,(s0,s1) in enumerate(((-13.6,-1.6),(1.6,13.2),(15.2,27.4),(29.4,41.6),(43.6,55.8))):
    plan('Gravel',(-23.4,-15.42,s0-.6,s1+.6),.004,'Trotuar')
    plan('Continuous park',(-23.,-16.6,s0+1.,s1-1.),.014,'Iarbă')
    sir(p,pt(-23.2,s1),pt(-15.75,s1),magazine=.6,h=(1.1,2.1))
    sir(p,pt(-15.75,s1-2.3),pt(-15.75,s0+2.),magazine=.3,bogat=False)
    sir(p,pt(-15.75,s0),pt(-23.2,s0),bogat=False)
    plan('Gravel',(17.3,24.2,s0-.6,s1+.6),.004,'Trotuar')
    plan('Continuous park',(18.4,24.,s0+1.,s1-1.),.014,'Iarbă')
    sir(p,pt(17.35,s0),pt(17.35,s1),magazine=.8,h=(1.3,2.4),lat=(1.8,2.8),ad=(1.8,2.3))
    sir(p,pt(19.9,s1),pt(24.2,s1),magazine=.5,h=(1.2,2.2))
    sir(p,pt(24.2,s0),pt(19.9,s0),bogat=False)
sir(p,pt(10.3,-15.3),pt(16.9,-15.3),magazine=.8,h=(1.5,2.3),lat=(1.9,2.6))   # the end of the boulevard
town.reserve(*pt(13.6,-16.5),7.4,3.,axa)
capat = city_parts()                                               # the junction in front of them follows the ground
for i in range(6):
    s0, s1 = -12.2-.55*i, -12.75-.55*i
    capat.face([(*q,sol(*q)+.012) for q in (pt(9.6,s0),pt(17.6,s0),pt(17.6,s1),pt(9.6,s1))],'Pavaj închis')
capat.draw('Road bed',0,0,0)
print('SOL',[round(sol(*pt(13.6,-12.2-.55*i)),3) for i in range(7)])
p.draw('Case de negustori',0,0,0)

p = city_parts()
bloc(p,*pt(-10.35,-9.6),3.7,1.55,7,'Alb',axa,s=.5,balcoane='Marchiză turcoaz')
bloc(p,*pt(-19.3,-8.4),6.2,1.6,6,'Nisip',axa,s=.5,balcoane='Panou')
bloc(p,*pt(20.6,-8.6),6.4,1.6,6,'Crem',axa,s=.5,balcoane='Marchiză portocalie')
p.draw('Blocuri',0,0,0)
for t,s,w in ((-10.35,-9.6,4.1),(-19.3,-8.4,6.6),(20.6,-8.6,6.8)):
    plots.reserve(*pt(t,s),w,2.,axa,fixed=True)

curti = Castani('Courtyard trees')
for s0,s1 in ((-13.6,-1.6),(1.6,13.2),(15.2,27.4),(29.4,41.6),(43.6,55.8)):
    for t0,t1 in ((-21.4,-17.2),(19.4,23.2)):
        for _ in range(14):
            t, s = look.uniform(t0,t1), look.uniform(s0+1.6,s1-1.6)
            x, d = pt(t,s)
            if plots.fits(x,d,.9,.9):
                plots.reserve(x,d,.9,.9,fixed=True)
                curti.pom(x,d,look.uniform(1.2,1.9),look.uniform(.45,.65),n=200,tonuri=look.choice(tonuri),lumanari=0,z=.0)
curti.gata()

# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Orașul')


def spre(x, d):
    """The place of a point in the plan of the square: t and s."""
    a, b = x-HALE[0], d-HALE[1]
    return a*cos(axa)+b*sin(axa), a*sin(axa)-b*cos(axa)


def liber(x, d):
    """Where the city may stand."""
    t, s = spre(x,d)
    if s > -14.4:
        return t < -23.6 or t > 24.4
    return not (-9.2 < t < 11.6 and s > -25.4)


town.avenue([(-15.35,10.3),(-14.3,20.),(-11.5,38.),(-9.6,60.)],1.,trees=True)


def scara(d):
    """Model metres per real metre at depth d, in step with the houses there."""
    return K*town.size(d)


def catedrala():
    """St John the Baptist in metres. Its bell tower stands at the west end, the nave runs to the east."""
    b = city_parts()
    P, W, R = 'Crem', 'Alb', 'Tablă'
    cub(b,6.,46.,-9.,9.,0.,14.2,P)
    cub(b,5.6,46.4,-9.5,9.5,13.4,14.6,W)
    sarpanta(b,6.,46.,-9.,9.,14.6,4.6,0.,4.,R,P,.6)
    lathe(b,46.,0.,[(0.,7.),(12.6,7.),(13.2,7.4),(13.6,7.4),(17.4,.4)],P,12)
    for i in range(5):
        geam(b,11.+6.6*i,-9.,3.6,2.2,6.8,W,'honey',True,.3)
    lathe(b,27.,0.,[(14.,6.4),(21.4,6.4),(22.,7.2),(22.6,7.2)],P,16)
    lathe(b,27.,0.,[(22.55,6.95),(24.2,6.7),(27.2,5.2),(29.6,2.4),(30.4,.5)],R,16)
    for i in range(16):
        a = 2*pi*(i+.5)/16
        b.vertical(27.+6.45*cos(a),6.45*sin(a),15.4,20.4,.55,'honey',n=5)
    for e in (-1,1):                                               # the two lower turrets
        cub(b,3.6,8.4,e*8.2-2.4,e*8.2+2.4,0.,17.6,P)
        cub(b,3.2,8.8,e*8.2-2.8,e*8.2+2.8,17.2,18.2,W)
        lathe(b,6.,e*8.2,[(18.,2.2),(22.4,2.2),(23.,2.7)],P,10)
        lathe(b,6.,e*8.2,[(22.95,2.6),(24.6,2.25),(26.6,1.1),(28.4,.2)],R,10)
    for z0,z1,h in ((0.,24.,5.6),(24.,37.,5.2),(38.6,47.,4.7)):     # the tower, 12 m wide and 60 m high
        cub(b,-h,h,-h,h,z0,z1,P)
        cub(b,-h-.6,h+.6,-h-.6,h+.6,z1-.9,z1+.5,W)
    cub(b,-6.2,6.2,-6.2,6.2,0.,1.6,'Soclu')
    f = Loc(b,0.,-5.6)
    arcada(f,0.,0.,1.6,3.6,8.,W,'honey',.5,.45,10)
    for z in (13.,19.):
        geam(f,0.,0.,z,2.,4.,W,'honey',True,.35)
    f = Loc(b,0.,-5.2)
    disc(f,0.,-.3,31.,2.6,'opal',18)
    disc(f,0.,-.32,31.,2.2,'opal',18)
    for a,r in ((radians(60.),1.6),(radians(350.),2.1)):
        f.tube((0.,-.36,31.),(r*sin(a),-.36,31.+r*cos(a)),.16,'Fier',n=4)
    for e in (-1,1):
        f = Loc(b,e*2.2,-4.7,0.)
        arcada(f,0.,0.,39.6,2.2,5.6,W,'reveal',.35,.3,9)
    f = Loc(b,-5.6,0.,0.,-pi/2)
    for z in (6.,13.,19.):
        geam(f,0.,0.,z,2.,4.,W,'honey',True,.35)
    f = Loc(b,-4.7,0.,0.,-pi/2)
    for e in (-1,1):
        arcada(f,e*2.2,0.,39.6,2.2,5.6,W,'reveal',.35,.3,9)
    lathe(b,0.,0.,[(47.5,4.8),(50.,4.6),(52.4,3.6),(54.4,2.),(55.4,.9),(57.6,.7),(58.2,.3)],R,8,pi/8)
    b.vertical(0.,0.,57.8,61.4,.14,'Aur',n=4)
    b.block(0.,0.,60.4,1.5,.14,.14,'Aur')
    return b


def teatru():
    """The round theatre in metres, 34 m across: a white drum with vertical ribs under a wide flat rim."""
    b = city_parts()
    lathe(b,0.,0.,[(0.,16.),(1.2,16.)],'Soclu',40)
    lathe(b,0.,0.,[(1.2,15.),(5.4,15.)],'cool',40)
    lathe(b,0.,0.,[(5.4,17.),(6.2,17.),(13.6,16.6),(14.6,17.4),(15.4,17.4)],'Alb',40)
    for i in range(40):
        a = 2*pi*i/40
        b.vertical(16.9*cos(a),16.9*sin(a),6.,14.8,.38,'Hală albă',n=4)
    lathe(b,0.,0.,[(15.4,10.),(18.6,10.),(19.4,9.4)],'Panou',30)
    lathe(b,0.,0.,[(15.4,3.),(20.6,3.)],'Beton',12)
    for i in range(8):
        a = -pi/2+(i-3.5)*.16
        b.vertical(15.4*cos(a),15.4*sin(a),0.,5.4,.35,'Alb',n=6)
    return b


locuri_mari = []
for nume,build,u,top,turn,flood,k in (('Catedrala Sfântul Ioan',catedrala,-4.95,.4515,.12,.5,.66),('Teatrul',teatru,-7.75,.4665,.3,.4,.86)):
    x, d = town.spot(u,top)
    k *= scara(d)
    town.put(build(),x,d,turn,name=nume,flood=flood,scale=k,sink=.02)
    locuri_mari.append((nume,round(x,2),round(d,2),round(town.ground(x,d),2),round(k,4)))
print('LOCURI',locuri_mari)
for u,top,h,head in ((-11.4,.4705,4.2,'helm'),(9.6,.461,3.6,'onion'),(2.75,.4395,3.4,'helm'),(-13.8,.448,3.6,'dome')):
    x, d = town.spot(u,top)
    town.put(bd.church(h*town.size(d)/.6,1,wall='cream',head=head,roof='zinc'),x,d,.5,flood=.35)

oras = Random(11)


def zona(x, d):
    """Old houses and quarters near the halls, more and more slab blocks and villas farther out."""
    u = x*town.lens.scale(d)
    if (d >= 44. and (-13.5 < u < -5.9 or 6.6 < u < 14.)) or (d >= 24. and (-13. < u < -7.6 or 8.8 < u < 13.)):           # low roofs in front of the refineries
        return oras.choice(('villas','industry','old','villas','park'))
    if d < 48. and (-7.8 < u < -3. or 4.8 < u < 8.8):              # nothing tall before the cathedral and the hills
        return oras.choice(('old','quarter','old','villas'))
    if d < 26.:
        return oras.choice(('old','quarter','quarter','estate','quarter'))
    if d < 46.:
        return oras.choice(('estate','quarter','estate','old','park','quarter'))
    return oras.choice(('estate','villas','villas','industry','quarter','estate','park'))


town.fill(zona,walls=('f0dfbb','e6c48f','efe6d3','dfae90','d3d2c4','cfd6b6','e9cfa8','c9d2d6'),roofs=('a8583f','86503f','a0664c','7a6860','b06f52','7d8790'),
          trees=('46642f','5a7a3a','38552f','6d8542'),roof=('gable','hip','gable','hip'),slabs=(4,5,6,8,10),lamps=3,leafy=1.,where=liber)
town.stats()


# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Câmpia și rafinăriile')
lens = town.lens
camp = bd.plain('Câmpia',17,near=75.,far=152.,level=town.base(75.)-.05,top=.4262,turn=.14,cell=(8.,11.),haze=(.16,.44),paint=60.,fill=False,woods=.1,villages=.05)


def rafinarie(seed, lat=5.2, coloane=10, rezervoare=9, sfere=4, facle=((-1.9,2.2),), cosuri=()):
    """Columns with platforms, pipe racks, silver tanks, spheres and flares. Sizes are metres of the frame."""
    b, r = city_parts(), Random(seed)
    for i in range(coloane):
        u, v = lat*(-.42+.62*i/(coloane-1))+r.uniform(-.12,.12), r.uniform(-.25,.6)
        h, k = r.uniform(.5,1.7), r.uniform(.05,.1)
        b.vertical(u,v,0.,h,k,('Oțel','Alb','Tablă')[i%3],.8*k if h > 1.1 else k,10)
        for j in range(int(h/.3)):
            z = .26+.3*j
            b.vertical(u,v,z,z+.022,k+.045,'Fier',n=8)
        b.block(u+k+.05,v,.4*h,.035,.035,.8*h,'Oțel')
        if r.random() < .6:
            b.block(u-k-.03,v,h-.05,.035,.035,.035,bd._spark('ffd9a0',7.))
    for i in range(5):
        b.block(-.45*lat+.19*lat*i,.3,r.uniform(.1,.25),.6,.45,.45,r.choice(('Oțel','Beton','Panou')))
    for z in (.26,.4):
        for y in (-.5,-.42):
            b.block(-.1*lat,y,z,.75*lat,.035,.03,('Oțel','Tablă')[y > -.45])
    for i in range(12):
        b.block(-.47*lat+.068*lat*i,-.46,.2,.025,.14,.42,'Fier')
    for i in range(rezervoare):                                    # tanks in two rows
        u, k = .26*lat+.56*(i%5)+.28*(i//5), r.uniform(.2,.27)
        lathe(b,u,-.5+.62*(i//5),[(0.,k),(.26,k),(.31,.6*k),(.33,.02)],('Alb','Oțel','Panou')[i%3],16)
    for i in range(sfere):
        u = -.52*lat-.36*i
        lathe(b,u,-.35,[(.06,.04),(.1,.12),(.2,.16),(.3,.12),(.35,.03)],'Alb',12)
        for a in range(5):
            b.vertical(u+.13*cos(a*2*pi/5),-.35+.13*sin(a*2*pi/5),0.,.18,.012,'Fier',n=4)
    for u,h in facle:                                              # flares with a small flame
        b.tube((u,.7,0.),(u,.7,h),.022,'Oțel',.014,6)
        for a in range(3):
            b.tube((u+.4*cos(a*2*pi/3),.7+.4*sin(a*2*pi/3),0.),(u,.7,.72*h),.006,'Fier',n=3)
        rings(b,[[(u+dx+k*cos(t*2*pi/7),.7+k*sin(t*2*pi/7),z) for t in range(7)] for z,k,dx in ((h,.018,0.),(h+.08,.06,.02),(h+.2,.07,.05),(h+.34,.045,.1),(h+.5,.004,.17))],'Flacără')
    return b


# Steam only where it cannot drift in front of the sun, which stands at u = -7 in the evening and at 7 at dawn.
for nume,u,top,seed,facle in (('Rafinăria de vest',-9.6,.4306,5,((-1.1,1.75),(1.4,1.55))),('Rafinăria de est',9.9,.4306,8,((-1.7,1.75),(2.2,2.1)))):
    x, d = camp.spot(u,top)
    camp.put(rafinarie(seed,facle=facle),x,d,.04 if u < 0 else -.04,name=nume,flood=.45,scale=1.15/lens.scale(d),clear=.4)
    for j,(o,h,steam) in enumerate(((-.7,2.35,1.2),(.3,2.,0.),(3.4,2.5,1.4),(4.2,1.8,0.)) if u > 0 else ((-3.6,2.6,1.4),(-2.7,2.05,0.),(-4.8,2.3,1.2),(1.7,1.9,0.))):
        a, e = camp.spot(u+o,top-.0012)
        camp.put(bd.chimney(h,steam=steam),a,e,name=f'Coș • {nume} {j}',scale=1/lens.scale(e),flood=.2)
camp.spark = lambda *at, **k: None
camp.fill(kinds=camp.farmland,lamps=0,glow=.1,leafy=.5,crops=('b9ab55','c8b566','8f9e4a','a7a852','d4c27c','7f8f45'))
camp.stats()

group('17  •  Dealuri, sonde, vii, munți')
dealuri = bd.hills('Dealurile Boldești',[(-24,1.3),(-19,1.6),(-15,1.35),(-11,1.5),(-8.6,1.2),(-6.,1.25),(-3.,1.2),(0.,1.4),(3.,1.15),(6.,1.3),(9.,1.05),(13.,1.2),(18.,.9),(24,1.1)],
                   128.,.4258,haze=.34,seed=4,lights=(46,-24,4),woods=('4a6a42','7f8f52'))
dealumare = bd.hills('Dealu Mare',[(1.5,.05),(3.4,.5),(6.,1.25),(8.6,1.8),(11.,1.55),(14.,2.2),(17.5,1.9),(21.,2.35),(25.,2.)],
                     138.,.4252,haze=.4,seed=9,lights=(40,4,25),woods=('6d8a4a','8f9c55'),canopy=.0,rugged=.3)
bd.hills('Subcarpații',[(-24,1.7),(-18,1.4),(-13,1.55),(-9.5,1.3),(-7.,1.35),(-5,1.5),(-1,1.6),(3,1.5),(7,2.0),(12,2.4),(17,2.1),(24,2.5)],
         160.,.4246,haze=.52,seed=21,lights=(24,-22,22),woods=('46635a','6e8560'))
bd.mountains('Bucegi',[(-26,1.9),(-21,2.35),(-17.4,2.6),(-14.2,2.66),(-11.,2.52),(-9.2,2.38),(-7.6,2.3),(-6.5,2.24),(-5.9,1.85),(-5.2,1.45),(-3.5,1.15),(0.,.9),(4.,.7)],
             196.,.4242,haze=.3,sky=.1,rugged=1.,snow=1.8,seed=31,treeline=.3,lights=(18,-24,-8))
bd.mountains('Ciucaș',[(-8.,.6),(-4.5,1.3),(-2.,1.7),(.2,2.05),(1.4,2.5),(2.4,2.2),(4.,1.8),(6.5,1.5),(9.,1.9),(12.,1.6),(16.,1.35),(22.,1.6)],
             212.,.4244,haze=.4,sky=.14,rugged=1.05,snow=1.75,seed=44,treeline=.35)


def sonda(h, m='Lemn', baraca='Lemn'):
    """A derrick: four legs, rings and crossed braces, a shed at its foot. h to the crown block."""
    b, w, t = city_parts(), .24*h, .055*h
    def at(e, f, z):
        k = (w/2+(t/2-w/2)*z/h)
        return e*k, f*k, z
    for e in (-1,1):
        for f in (-1,1):
            b.tube(at(e,f,0.),at(e,f,h),.013*h,m,.009*h,4)
    levels = [0.,.17,.34,.5,.65,.79,.9]
    for z in levels[1:]:
        for a,c in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
            b.tube(at(*a,z*h),at(*c,z*h),.007*h,m,n=3)
    for z0,z1 in zip(levels,levels[1:]):
        for a,c in (((-1,-1),(1,-1)),((-1,1),(-1,-1)),((1,-1),(1,1))):
            b.tube(at(*a,z0*h),at(*c,z1*h),.005*h,m,n=3)
            b.tube(at(*c,z0*h),at(*a,z1*h),.005*h,m,n=3)
    b.block(0.,0.,h,.09*h,.09*h,.03*h,'Fier')
    b.block(0.,0.,.06*h,1.05*w,1.05*w,.12*h,baraca)
    sarpanta(Loc(b,0.,0.,0.),-.52*w,.52*w,-.52*w,.52*w,.12*h,.07*h,0.,0.,'Tablă brună',baraca,.02*h)
    return b


def pompa(h, k=1):
    """A nodding pump. Its head hangs on the side of k."""
    b = city_parts()
    for y in (-.12*h,.12*h):
        for e in (-1,1):
            b.tube((e*.28*h,y,0.),(0.,0.,.66*h),.03*h,'Cărămiziu',n=4)
    b.tube((-.5*k*h,0.,.5*h),(.5*k*h,0.,.78*h),.04*h,'Marchiză portocalie',n=4)
    b.block(.52*k*h,0.,.74*h,.1*h,.08*h,.28*h,'Marchiză portocalie')
    b.tube((.52*k*h,0.,.6*h),(.52*k*h,0.,0.),.014*h,'Fier',n=4)
    b.block(-.44*k*h,0.,.44*h,.16*h,.12*h,.2*h,'Cărămiziu')
    b.block(-.1*k*h,0.,.04*h,.9*h,.24*h,.08*h,'Beton')
    return b


for i,(u,t,h,m) in enumerate(((-20.4,.02,1.15,'Lemn'),(-18.2,.12,1.05,'Fier'),(-15.6,.05,1.2,'Lemn'),(-13.1,.08,1.0,'Fier'),(-11.4,.0,1.2,'Lemn'),(-10.1,.14,.95,'Lemn'),
                              (-5.3,.02,1.05,'Fier'),(-3.4,.06,.95,'Lemn'),(-1.6,.02,1.0,'Lemn'),(.5,.03,.9,'Fier'),(2.7,.04,1.0,'Lemn'),(5.2,.03,.9,'Fier'))):
    x, d, z = dealuri.crest(u) if t < .03 else dealuri.slope(u,t)
    k = 1/lens.scale(d)
    bd.put(sonda(h*k,m,'Lemn'),f'Sonda {i:02d}',x,d-.1,z-.05*k,.3,haze=.3,paint=True,sky=.08)
for i,(u,t,h) in enumerate(((-19.4,.3,.42),(-16.8,.25,.45),(-14.3,.3,.42),(-12.2,.28,.45),(-6.4,.25,.4),(-2.5,.25,.42),(1.6,.28,.4),(4.2,.25,.4))):
    x, d, z = dealuri.slope(u,t)
    k = 1/lens.scale(d)
    bd.put(pompa(h*k,1 if i%2 else -1),f'Pompă {i:02d}',x,d-.1,z-.03*k,.2,haze=.3,paint=True,sky=.08)


def vie(b, r, u0, u1, t0, t1, n, m):
    """A patch of vine rows on the front of a range."""
    for i in range(n):
        t = t0+(t1-t0)*i/n
        pts = [r.slope(u0+(u1-u0)*j/8,t+.012*sin(j)) for j in range(9)]
        low = [r.slope(u0+(u1-u0)*j/8,t+.42*(t1-t0)/n+.012*sin(j)) for j in range(9)]
        k = 1/lens.scale(pts[4][1])
        for j in range(8):
            a, b_, c, e = pts[j], pts[j+1], low[j+1], low[j]
            b.face([(e[0],e[1]-.05,e[2]+.05*k),(c[0],c[1]-.05,c[2]+.05*k),(b_[0],b_[1]-.05,b_[2]+.07*k),(a[0],a[1]-.05,a[2]+.07*k)],m)


q = city_parts()
r = Random(70)
for u0,u1,t0,t1 in ((5.4,6.9,.12,.42),(7.2,8.6,.08,.36),(8.8,10.2,.15,.45),(10.5,12.,.2,.5),(12.3,13.6,.08,.36),(13.8,15.3,.1,.4),(15.6,17.,.18,.46),
                    (17.3,18.8,.12,.4),(19.1,20.5,.1,.38),(20.8,22.,.14,.42),(6.2,7.6,.5,.72),(9.4,10.8,.55,.75),(13.4,15.,.48,.7),(17.8,19.2,.5,.72)):
    vie(q,dealumare,u0,u1,t0,t1,r.choice((7,8,9)),r.choice(('5d7a34','6f8a3c','7d9444','6a7f38')))
bd.put(q,'Vii',0,0,0,haze=.36,paint=True,sky=.06)
q = city_parts()                                                   # wineries and a manor between the vineyards
for u,t in ((7.05,.3),(10.35,.32),(12.15,.24),(15.45,.28),(18.95,.26),(9.,.62),(16.4,.6)):
    x, d, z = dealumare.slope(u,t)
    k = 1/lens.scale(d)
    q.block(x,d-.1,z+.06*k,.34*k,.2*k,.12*k,'Alb')
    sarpanta(Loc(q,x,d-.1,z+.12*k),-.19*k,.19*k,-.12*k,.12*k,0.,.1*k,.05*k,.05*k,'Țiglă veche','Alb',.02*k)
bd.put(q,'Crame',0,0,0,haze=.38,paint=True,sky=.06,flood=.3)


# ---------------------------------------------------------------------------------------------------------------------
group('18  •  Lumini')
stalpi = city_parts()


def felinar(x, d, power=0., h=.95, brate=2, z=None, tint='ffbd74'):
    """A street lantern with one or two globes. Only those with power light the ground."""
    z = sol(x,d) if z is None else z
    q = Loc(stalpi,x,d,z,axa)
    lathe(q,0.,0.,[(-.03,.05),(.06,.03),(.12,.024),(h,.014)],'Fier',5)
    for s in ((-1,1) if brate == 2 else (0,)):
        if s:
            q.tube((0.,0.,h-.06),(s*.12,0.,h),.01,'Fier',n=4)
        lathe(q,s*.12,0.,[(h,.022),(h+.05,.056),(h+.11,.05),(h+.145,.01)],'opal',6)
    if power:
        lamp('Felinar',xyz(x,d,z+h+.2),power,.08,tint)


for i in range(7):                                                 # along the front of the halls
    t = -7.2+2.35*i
    if abs(t) > .8:
        felinar(*pt(t,1.45),16. if i%2 == 0 else 0.)
for f in (20.,110.,200.,290.):                                     # in the garden
    a = radians(f)+axa
    felinar(gx+1.55*cos(a),gd+1.55*sin(a),16.,.85,1,.05)
for i in range(8):                                                 # between the rows of stalls
    felinar(*pt(-4.2+(i%2)*4.2,25.4+2.35*i),32.,1.05)
for j in range(4):
    felinar(*pt(-8.6,8.9+4.6*j),26.)
for i in range(12):                                                # the alley of chestnuts
    felinar(*pt(8.1,6.8+4.1*i),16. if i%2 == 0 else 0.,.9,1)
for i in range(9):                                                 # the boulevard and the street on the left
    s = -10.+7.2*i
    felinar(*pt(11.2,s),20. if i%2 == 0 else 0.,1.1,1)
    felinar(*pt(15.45,s+3.),0.,1.1,1)
    felinar(*pt(-12.2,s+1.5),20. if i%2 == 1 and s < 50. else 0.,1.1,1)
for i in range(5):                                                 # a few more over the field of stalls
    felinar(*pt(-9.6+2.3*(i%2)+3.*(i//2),27.6+3.3*i),26.,1.05)
for t,s in ((-10.4,-5.2),(-8.3,-2.6),(9.6,-13.9),(-20.,14.2),(20.6,14.2),(-20.,28.4),(20.6,28.4),(19.6,-1.2),(-19.,-1.2)):
    felinar(*pt(t,s),11.,1.,1)
stalpi.draw('Felinare',0,0,0)


def reflector(nume, a, b, power, larg, tint='ffc684'):
    """A floodlight from a to b. Bright at night and dusk, dark by day."""
    ob = lamp(nume,xyz(*a),power,larg,tint,xyz(*b))
    for frame,phase in moments:
        key(ob.data,'energy',power*dict(day=.0,dawn=.35,evening=.1,dusk=.75,night=1.)[phase],frame)


for u,a,b,w in ((-24.,.4,8.,24.),(-12.,.4,10.,24.),(0.,.6,12.,30.),(12.,.4,10.,24.),(28.,.4,9.,24.)):
    reflector('Hale • reflector',halele.point(u,-9.,a),halele.point(u,0.,b),w,.7)
for a,b,w in (((-16.,8.,16.),(0.,32.,28.),40.),((16.,8.,16.),(0.,32.,28.),40.),((0.,9.6,16.),(0.,32.,30.),30.)):
    reflector('Cupolă • reflector',halele.point(*a),halele.point(*b),w,.5)
for a,b,w in (((19.4,-3.,17.),(19.4,2.,42.),22.),((24.4,2.,14.),(19.4,2.,42.),14.)):
    reflector('Turnul cu ceas • reflector',halele.point(*a),halele.point(*b),w,.3)
for nume,x,d,_,k in locuri_mari:
    z = town.ground(x,d)
    if nume.startswith('Catedrala'):
        reflector('Catedrala • reflector',(x+1.2*k*10,d-14.*k,z+.6*k),(x,d,z+38.*k),16.,.3)
        reflector('Catedrala • reflector',(x-14.*k,d-8.*k,z+.6*k),(x,d,z+40.*k),14.,.3)
for u in (-24.,0.,24.):
    reflector('Palatul • reflector',palatul.point(u,-18.,.8),palatul.point(u,-9.,9.),14.,.4)
print('LUMINI', sum(o.type == 'LIGHT' for o in bpy.data.objects))


puncte = [halele.point(19.4,-1.3,46.),halele.point(0.,27.6,33.),halele.point(0.,-1.8,10.),halele.point(-31.8,-.7,11.),halele.point(31.8,-.7,11.)]
for nume,x,d,_,k in locuri_mari:
    if nume.startswith('Catedrala'):
        puncte.append((x,d-4.*k,town.ground(x,d)+50.*k))
print('PUNCTE',[[round(v,2) for v in q] for q in puncte])
