"""Debrecen. The Great Church at the head of Kossuth tér, from above Piac utca, looking north at bearing 357 degrees.

Piac utca leaves the church at bearing 165, so it comes down to the lower right and the houses on its east side show their
fronts. The Aranybika stands among them on purpose: in life it is across the street, at the south-west corner of the
square (Piac utca 11-15), where only its back would be seen from here; the old town hall has changed sides with it. The
church is turned five degrees less than the street. The Small Church stands on the west side of the street, as in life but
half as far away, and the Déri Museum has moved in from the left (bearing 301). Behind the church lie the
Reformed College and Péterfia utca, which leads on to the Great Forest with the water tower (12) and the stadium (16).
The university (356) stands further left than in life: right behind the church its dome would seem to rise between the
towers. The horizon is the puszta of Hortobágy, moved in from the west (278 degrees, 41 km): the Nine-arched Bridge between
the towers, shadoofs, sheepfolds under reed, grey cattle and sunflowers.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tan
from random import Random

from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 17., 210., 3.7
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))
eye = 0., -distance*cos(tilt)

import backdrop as bd  # reads the camera above
from city_plots import Plots, tramway
from civic import arch, archivolt, lathe, polygon, rings, strollers
from hillside import TreeSpan, color, foliage, key, moments

look, plots = Random(1538), Plots()
tengely, near = radians(12.), 12.

for name,tone,shade in (
        ('Templomsárga','f3d186','dcb35f'), ('Fehér','faf3e4','e0d5bf'), ('Krém','f4e4c2','dac49b'), ('Okker','e8bd72','c99850'),
        ('Rózsa','e4ae98','c68971'), ('Zöld','c4cfa9','a1b085'), ('Szürke','cdc7bd','aca59a'), ('Barack','efc49d','d09f75'),
        ('Kék','b9c8cf','93a6b0'), ('Homok','dfcca8','c0a981'), ('Mész','f7f1e4','dcd0ba'), ('Lábazat','b2a797','93897a'),
        ('Szegély','dcd3c5','bab0a0'), ('Aszfalt','77737a','5f5c63'), ('Járda','bfb3a4','a39787'), ('Sétány','dcc9a6','c2ad8a'),
        ('Gyep','7c9f50','587e39'), ('Beton','bdb6ac','9f988f'), ('Bitumen','8b868b','706b71'),
        ('Bádog','7d8891','626c76'), ('Bádog zöld','6f9c8a','4e7b6b'), ('Bádog barna','74574b','5a4138')):
    surface(name,tone,.76,texture=(shade,(2.6,2.8,3.1),.01))
city_paving(surface('Térkő','d2c2aa',.78,texture=('b7a58c',(2.6,2.8,3.1),.008)),.5,.5,tengely)
city_paving(surface('Térkő sötét','a7978a',.8,texture=('8c7d72',(2.6,2.8,3.1),.008)),.36,.36,tengely)
for name,tone,shade in (('Cserép','bb6241','8d4431'), ('Cserép régi','9c5b44','714030'), ('Cserép világos','cb8057','a35e3f'), ('Cserép barna','875a4b','633f35')):
    city_pantiles(name,tone,shade)
city_bond(surface('Templomtető','a95a42',.72,texture=('7f4131',(3.,3.,5.),.01)),course=.1)
surface('Rézsisak','7fa596',.5,.2,('5b8474',(3.1,3.3,1.4),.012))
surface('Arany','f0c25e',.28,.7)
surface('Vas','2f3438',.45,.4)
surface('Bronz','66543f',.42,.5,('3d3229',(3.,3.,2.),.012))
surface('Sövény','4c7935',.85,texture=('345925',(7.,7.,7.),.03))
falak = ('Krém','Okker','Fehér','Rózsa','Zöld','Szürke','Krém','Barack','Kék','Homok','Fehér')
tetok = ('Cserép','Cserép régi','Cserép','Cserép világos','Bádog','Cserép régi','Cserép barna')
szobak = ('cool','smoke','cool','curtain','honey','cool','amber','smoke','honey')


class Plot(city_parts):
    """Local axes inside a shared mesh: u to the right, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.k, self.a = into, (x,d,z), scale, turn+getattr(into,'a',0.)
        self.c, self.s = cos(turn)*scale, sin(turn)*scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def seen(self, least=.03):
        """Whether a wall along u shows its front to the camera."""
        x, d, _ = self.point(0,0,0)
        return (sin(self.a)*(eye[0]-x)-cos(self.a)*(eye[1]-d))/hypot(eye[0]-x,eye[1]-d) > least


def hasab(q, u0, u1, v0, v1, z0, z1, m):
    q.block((u0+u1)/2,(v0+v1)/2,(z0+z1)/2,u1-u0,v1-v0,z1-z0,m)


def gerenda(q, a, b, y0, y1, t, m):
    """A moulding t thick that climbs from a to b, two (u, w) points, between the depths y0 and y1."""
    (u0,z0),(u1,z1) = a, b
    l = hypot(u1-u0,z1-z0)
    n, o = -(z1-z0)/l*t, (u1-u0)/l*t
    q.add([(u,y,z) for y in (y0,y1) for u,z in ((u0,z0),(u1,z1),(u1+n,z1+o),(u0+n,z0+o))],
          [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)


def ablak(f, u, y, z, w, h, trim='Fehér', glass=None, rich=True, k=.032):
    """A window with a frame k wide. Rich ones have a lintel and a mullion."""
    a, b = y-.38*k, y-.76*k
    f.face([(u-w/2-k,a,z-k),(u+w/2+k,a,z-k),(u+w/2+k,a,z+h+k),(u-w/2-k,a,z+h+k)],trim)
    f.face([(u-w/2,b,z),(u+w/2,b,z),(u+w/2,b,z+h),(u-w/2,b,z+h)],glass or look.choice(szobak))
    if rich:
        f.block(u,y-1.1*k,z+h+1.56*k,w+3.75*k,2.2*k,1.1*k,trim)
        f.block(u,y-.88*k,z+h/2,.56*k,.38*k,h,trim)


def ives(f, u, y, z, w, h, trim='Fehér', glass=None, b=.05, out=.05, n=8, bars=0):
    """A round-headed opening in a raised frame, with a sill."""
    r = w/2
    arch(f,u,y-.3*out,z,w,h,r,glass or look.choice(szobak),n)
    archivolt(f,u,y-out,z+h-r,r,r,b,out,trim,n)
    for s in (-1,1):
        f.block(u+s*(r+b/2),y-out/2,z+(h-r)/2,b,out,h-r,trim)
    f.block(u,y-.7*out,z-.5*b,w+3.2*b,1.4*out,b,trim)
    if bars:
        f.block(u,y-.42*out,z+h/2,.07*w,.1*out,h,trim)
        for i in range(1,bars+1):
            f.block(u,y-.42*out,z+(h-r)*i/bars,w,.1*out,.06*w,trim)


def nyereg(q, u0, u1, v0, v1, z, rise, a=0., b=0., m='Cserép', wall='Krém', o=.08, cap=None):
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
    if u1-b-u0-a > .1:
        q.block((u0+a+u1-b)/2,v,top+.01,u1-b-u0-a+.04,.07,.06,cap or ('Cserép régi' if m.startswith('Cserép') else m))


def manzard(q, u0, u1, v0, v1, z, rows, ends, m, wall, lid=None):
    """A roof in courses of (rise, setback). An end of 0 stops at a fire wall, 1 makes a hip."""
    def ring(up, i):
        return [(u0+ends[0]*i,v0+i,z+up),(u1-ends[1]*i,v0+i,z+up),(u1-ends[1]*i,v1-i,z+up),(u0+ends[0]*i,v1-i,z+up)]
    for j,((a,i),(b,o)) in enumerate(zip(rows,rows[1:])):
        lo, hi = ring(a,i), ring(b,o)
        for k in range(4):
            bare = k%2 and not ends[k//2 == 0]
            q.face([lo[k],lo[(k+1)%4],hi[(k+1)%4],hi[k]],wall if bare else lid if lid and j == len(rows)-2 else m)
    q.face(ring(*rows[-1]),lid or m)


def tetoablak(q, u, v, z, w, h, deep, wall, roof, glass=None):
    """A gabled dormer whose front stands at v."""
    q.block(u,v+deep/2,z+h/2,w,deep,h,wall)
    ablak(q,u,v,z+.12*h,.62*w,.72*h,'Fehér',glass,rich=False)
    e, up = .6*w, .55*w
    for s in (-1,1):
        a = [(u+s*e,v-.06,z+h-.04),(u,v-.06,z+h+up),(u,v+deep,z+h+up),(u+s*e,v+deep,z+h-.04)]
        q.face(a if s > 0 else a[::-1],roof)
    q.face([(u-w/2,v-.004,z+h),(u+w/2,v-.004,z+h),(u,v-.004,z+h+.88*up)],wall)


# ---------------------------------------------------------------------------------------------------------------------
# The plan. Piac utca is the axis: t metres to the right of it and s metres from the church front towards the viewer.

kapu = -1., 0.


def pt(t, s):
    return kapu[0]+t*cos(tengely)+s*sin(tengely), kapu[1]+t*sin(tengely)-s*cos(tengely)


town = bd.City('Debrecen',1693,near=near,far=76.,top=.434,level=0.,turn=.24,shrink=.42,cell=(8.2,6.8),storey=.46,
               pitch=.34,haze=(.02,.34),paint=60.,start=-4.)


def talaj(x, d):
    """Height of the ground."""
    return 0. if d < near else town.ground(x,d)


def lap(name, points, z, m):
    """A sheet of ground through (x, d) points, anticlockwise from above."""
    mesh(name,[xyz(x,d,z) for x,d in points],[tuple(range(len(points)))],m)


group('09  •  Kossuth tér')
lap('Road bed',((-60,-70),(60,-70),(60,near),(-60,near)),-.02,'Aszfalt')
lap('Plain',[pt(-4.4,64),pt(5.3,64),pt(5.3,18.2),pt(-4.4,18.2)],0.,'Térkő')
lap('Plain',[pt(-4.4,18.2),pt(5.7,18.2),pt(5.7,13.6),pt(-4.4,13.6)],0.,'Térkő')
lap('Plain',[pt(-6.8,13.6),pt(5.7,13.6),pt(5.7,3.),pt(-6.8,3.)],0.,'Térkő')
lap('Plain',[pt(-6.8,3.),pt(5.7,3.),(6.9,near),(-7.,near)],0.,'Térkő')
lap('Continuous park',[pt(-34.,12.4),pt(-7.,12.4),pt(-7.,3.),(-7.2,near),(-60.,near),(-60.,pt(-34.,12.4)[1])],.02,'Gyep')


group('10  •  Nagytemplom')
Y, W, L = 'Templomsárga', 'Fehér', 'Lábazat'
K = .186                                    # metres of the model for one of the Great Church


def gerendazat(q, u0, u1, v0, v1, z, k=1.):
    """Architrave, frieze and cornice round a block, 3 m high. z is the lower edge."""
    for a,b,o,m in ((0.,.8,.22,W),(.8,1.9,.1,Y),(1.9,2.35,.55,W),(2.35,2.95,1.05,W)):
        hasab(q,u0-o*k,u1+o*k,v0-o*k,v1+o*k,z+a*k,z+b*k,m)


def sisak(q, u, v, z):
    """The copper cap of a tower: a bell on a square plan, an open lantern, a small bulb, a ball and the star."""
    def ring(r, p, h, n=16):
        out = []
        for i in range(n):
            c, s = cos(2*pi*(i+.5)/n), sin(2*pi*(i+.5)/n)
            m = r/(abs(c)**p+abs(s)**p)**(1/p)
            out.append((u+m*c,v+m*s,z+h))
        return out
    rings(q,[ring(r,p,h) for h,r,p in ((0.,5.9,9),(.4,5.9,9),(.6,5.3,8),(1.9,5.25,7),(3.5,4.85,6),(5.1,4.,5),(6.5,2.95,4),(7.4,2.35,3),(8.,2.2,3))],'Rézsisak')
    rings(q,[ring(r,2.6,h) for h,r in ((8.,2.6),(8.4,2.6),(8.41,1.5),(12.3,1.5),(12.31,2.3),(12.8,2.3))],'Rézsisak')
    for i in range(8):
        a = 2*pi*(i+.5)/8
        q.vertical(u+1.85*cos(a),v+1.85*sin(a),z+8.3,z+12.4,.3,'Rézsisak',n=5)
    rings(q,[ring(r,2.,h) for h,r in ((12.8,1.85),(13.6,2.15),(14.7,1.85),(16.,1.),(17.2,.45),(19.2,.16),(21.6,.1))],'Rézsisak')
    lathe(q,u,v,[(z+18.9,.1),(z+19.3,.5),(z+19.7,.5),(z+20.1,.1)],'Arany',8)
    for i in range(4):                                             # the star of the Reformed churches
        a = i*pi/4
        q.tube((u-.85*cos(a),v,z+22.3-.85*sin(a)),(u+.85*cos(a),v,z+22.3+.85*sin(a)),.13,'Arany',n=4)


def torony(q, u0, v0=4.8):
    h, g = 6., 4.9
    hasab(q,u0-h,u0+h,v0-h,v0+h,0.,21.,Y)
    hasab(q,u0-h-.3,u0+h+.3,v0-h-.3,v0+h+.3,0.,1.4,L)
    gerendazat(q,u0-h,u0+h,v0-h,v0+h,18.2)
    hasab(q,u0-5.6,u0+5.6,v0-5.6,v0+5.6,21.,23.7,Y)
    hasab(q,u0-5.9,u0+5.9,v0-5.9,v0+5.9,23.7,24.2,W)
    hasab(q,u0-g,u0+g,v0-g,v0+g,24.2,37.4,Y)
    for a,b,o in ((35.9,36.5,.35),(36.5,37.,.7),(37.,37.6,1.1)):
        hasab(q,u0-g-o,u0+g+o,v0-g-o,v0+g+o,a,b,W)
    for k in range(4):
        f = Plot(q,u0,v0,0.,k*pi/2)
        if not f.seen():
            continue
        for s in (-1,1):
            for u,w in ((5.05,1.2),(3.3,1.2)):
                f.block(s*u,-h-.18,9.9,w,.36,16.6,W)
                f.block(s*u,-h-.26,17.6,w+.42,.52,1.1,W)
                f.block(s*u,-h-.26,2.,w+.34,.52,1.1,W)
            f.block(s*3.95,-g-.2,29.9,1.5,.4,11.4,W)
            f.block(s*3.95,-g-.28,35.2,1.9,.56,1.1,W)
            f.block(s*3.95,-g-.28,24.9,1.8,.56,1.2,W)
        ives(f,0.,-h,9.7,2.7,6.6,W,'smoke',.42,.34,8,3)
        ives(f,0.,-h,1.5,2.7,5.6,W,'timber' if k == 0 else Y,.42,.34,8)
        f.block(0.,-h-.12,8.35,3.6,.24,.4,W)
        ives(f,0.,-g,25.4,3.3,6.6,W,'reveal',.45,.36,8)
        for i in range(6):                                         # louvres of the bell chamber
            f.block(0.,-g-.16,26.1+.72*i,3.1,.12,.16,'timber')
        lathe_disc(f,0.,-g-.3,34.1,1.5,W)
        lathe_disc(f,0.,-g-.36,34.1,1.24,'curtain')
        for a,r in ((.9,.95),(2.3,.7)):
            f.tube((0.,-g-.42,34.1),(r*sin(a),-g-.42,34.1+r*cos(a)),.09,'Vas',n=4)
    sisak(q,u0,v0,37.6)


def lathe_disc(f, u, y, z, r, m, n=16):
    f.face([(u+r*cos(2*pi*i/n),y,z+r*sin(2*pi*i/n)) for i in range(n)],m)


def nagytemplom(q):
    """In metres, from the middle of the front. 55 m wide, the towers 61 m high, the north arm behind."""
    hasab(q,-27.2,27.2,0.,15.,0.,21.,Y)
    hasab(q,-8.,8.,14.,37.,0.,20.8,Y)
    hasab(q,-27.5,27.5,-.25,15.3,0.,1.35,L)
    hasab(q,-8.3,8.3,15.,37.3,0.,1.35,L)
    gerendazat(q,-15.6,15.6,0.,15.,18.2)
    gerendazat(q,-8.,8.,16.5,37.,17.9)
    for s in (-1,1):
        hasab(q,*sorted((s*15.5,s*27.2)),10.9,15.9,18.3,20.9,W)
        torony(q,s*21.5)
    nyereg(q,-27.,27.,-.7,15.7,21.,7.4,5.,5.,'Templomtető',Y,.2,'Templomtető')
    r = Plot(q,0.,0.,0.,pi/2)                                      # the roof of the north arm runs away from the front
    nyereg(r,7.5,37.6,-8.6,8.6,20.8,7.2,0.,0.,'Templomtető',Y,.3,'Templomtető')
    # The portico: four Ionic columns before a shallow projection, and the pediment.
    hasab(q,-11.4,11.4,-.7,.2,0.,20.9,Y)
    hasab(q,-11.7,11.7,-1.,.2,0.,1.5,L)
    for i in range(5):
        hasab(q,-11.5-.45*i,11.5+.45*i,-2.9-.5*i,-.5,-.1,1.46-.3*i,'Szegély')
    for u in (-9.4,-3.35,3.35,9.4):
        q.block(u,-1.5,2.,2.7,2.3,1.,W)
        lathe(q,u,-1.5,[(2.5,1.3),(2.8,1.3),(3.05,1.05),(9.,1.04),(16.7,.86),(17.,.95)],W,14)
        q.block(u,-1.5,17.95,2.7,2.1,.5,W)
        for s in (-1,1):
            q.tube((u+s*1.12,-2.62,17.3),(u+s*1.12,-.6,17.3),.52,W,n=8)
    for a,b,o,m in ((18.2,19.1,0.,W),(19.1,20.1,-.12,Y),(20.1,20.6,.4,W),(20.6,21.25,.95,W)):
        hasab(q,-11.6-o,11.6+o,-2.7-o,.1,a,b,m)
    polygon(q,[(-11.4,21.2),(11.4,21.2),(0.,26.1)],-2.2,2.2,Y)
    gerenda(q,(-12.9,21.2),(0.,26.7),-3.6,.4,.62,W)
    gerenda(q,(0.,26.7),(12.9,21.2),-3.6,.4,.62,W)
    lathe_disc(q,0.,-2.24,23.,1.15,W)
    lathe_disc(q,0.,-2.28,23.,.86,'smoke')
    # The heavy attic that took the place of the dome.
    hasab(q,-13.4,13.4,1.2,4.6,21.,26.8,Y)
    hasab(q,-13.9,13.9,.8,5.,26.8,27.5,W)
    form = [(7.8*cos(pi*i/12),27.5+2.7*sin(pi*i/12)) for i in range(13)]
    polygon(q,form,1.3,3.2,Y)
    for a,b in zip(form,form[1:]):
        gerenda(q,b,a,.9,4.9,.5,W)
    for i,u in enumerate((-6.4,0.,6.4)):
        w = 2.9 if i == 1 else 2.5
        ives(q,u,-.7,1.54,w,6.2 if i == 1 else 5.6,W,'timber',.4,.3,8)
        ives(q,u,-.7,10.,2.6,6.4,W,'smoke',.4,.3,8,3)
        q.block(u,-.85,8.8,w+1.1,.3,.4,W)
    for s in (-1,1):
        ives(q,s*13.45,0.,10.,2.2,6.2,W,'smoke',.36,.3,8,3)
        ives(q,s*13.45,0.,1.6,2.,4.9,W,Y,.36,.3,8)
        for k in (-1,1):
            f = Plot(q,s*8.,26.,0.,s*pi/2)
            if f.seen():
                ives(f,k*6.2,0.,8.6,2.6,7.6,W,'smoke',.4,.3,8,3)
    f = Plot(q,-27.2,12.9,0.,-pi/2)
    ives(f,0.,0.,9.7,2.2,6.2,W,'smoke',.36,.3,8,3)


p = city_parts()
templom = Plot(p,-1.,.75,0.,radians(7.),K)
nagytemplom(templom)
p.draw('Nagytemplom',0,0,0)
x, d, _ = templom.point(0,6.)
plots.reserve(x,d,11.,3.8,radians(7.),fixed=True)
x, d, _ = templom.point(0,26.)
plots.reserve(x,d,3.6,5.,radians(7.),fixed=True)


group('11  •  Piac utca')


def kupola(q, u, v, z, r, kind, roof, n=12):
    form = dict(harang=((0,1.18),(.12,1.18),(.16,1.04),(.5,.92),(.95,.66),(1.3,.32),(1.6,.12),(2.3,.02)),
                kup=((0,1.22),(.12,1.22),(.2,1.02),(1.4,.45),(2.7,.02)),
                dom=((0,1.15),(.12,1.15),(.17,1.02),(.6,.9),(.95,.6),(1.15,.24),(1.35,.1),(1.9,.02)))[kind]
    lathe(q,u,v,[(z+a*r,b*r) for a,b in form],roof,n,pi/n)
    top = z+form[-1][0]*r
    lathe(q,u,v,[(top-.12*r,.02*r),(top,.09*r),(top+.12*r,.02*r)],'Arany',5)


def fel(q, u, y, profile, m, n=8):
    """Half a turned shape that stands out from the wall at y."""
    circle = [(cos(pi+pi*i/n),sin(pi+pi*i/n)) for i in range(n+1)]
    rows = [[(u+r*c,y+r*s,z) for c,s in circle] for z,r in profile]
    for lo,hi in zip(rows,rows[1:]):
        for i in range(n):
            q.face([lo[i],lo[i+1],hi[i+1],hi[i]],m)
    q.face(rows[-1],m)


def erker(q, u, r, z0, z1, floors, wall, cap='dom', roof='Bádog', n=6, trim='Fehér'):
    """A round bay on a corbel, with a dome or a balcony on top."""
    s, chord = (z1-z0)/floors, 2*r*sin(pi/2/n)
    fel(q,u,0.,[(z0-.6*r,.24*r),(z0-.18*r,.82*r),(z0,r),(z1,r)],wall,n)
    for j in range(floors+1):
        fel(q,u,0.,[(z0+j*s-.05*r,1.07*r),(z0+j*s+.05*r,1.09*r)],trim,n)
    for i in range(n):
        f = Plot(q,u,0.,0.,(i+.5)*pi/n-pi/2)
        if f.seen():
            for j in range(floors):
                ablak(f,0.,-r*cos(pi/2/n),z0+(j+.24)*s,.6*chord,.54*s,trim,rich=False)
    if cap == 'erkely':
        fel(q,u,0.,[(z1,1.1*r),(z1+.24*r,1.1*r)],trim,n)
    else:
        kupola(q,u,.12*r,z1+.04*r,r,cap,roof,2*n)


def saroktorony(q, u, v, r, z0, z1, floors, wall, cap, roof, n=10, trim='Fehér'):
    """A tower at the corner of a palace."""
    s, side = (z1-z0)/floors, 2*r*sin(pi/n)
    lathe(q,u,v,[(z0-.6*r,.3*r),(z0,r),(z1,r)] if z0 > .5 else [(z0,r),(z1,r)],wall,n,pi/n)
    for j in range(floors+1):
        lathe(q,u,v,[(z0+j*s-.04*r,1.06*r),(z0+j*s+.06*r,1.08*r)],trim,n,pi/n)
    for i in range(n):
        f = Plot(q,u,v,0.,2*pi*i/n)
        if f.seen():
            for j in range(floors):
                ablak(f,0.,-r*cos(pi/n),z0+(j+.24)*s,.5*side,.54*s,trim,rich=False)
    kupola(q,u,v,z1+.05*r,r,cap,roof,n)


oromzatok = dict(
    haromszog=((1,0),(0,1),(-1,0)),
    curgo=((1,0),(.98,.16),(.8,.27),(.72,.52),(.5,.72),(.28,.92),(0,1.),(-.28,.92),(-.5,.72),(-.72,.52),(-.8,.27),(-.98,.16),(-1,0)),
    iv=tuple((cos(i*pi/10),sin(i*pi/10)) for i in range(11)),
    csucs=((1,0),(.97,.24),(.84,.48),(.62,.68),(.34,.85),(0,1.),(-.34,.85),(-.62,.68),(-.84,.48),(-.97,.24),(-1,0)),
    attika=((1,0),(1,.5),(.88,.56),(.82,.8),(.5,.88),(.3,1.),(-.3,1.),(-.5,.88),(-.82,.8),(-.88,.56),(-1,.5),(-1,0)))


def oromzat(q, u, z, w, h, kind, wall, roof, deep, k=1., y=0., trim='Fehér', light=True):
    """A gable that rises from the cornice, with a saddle of roof behind it."""
    form = oromzatok[kind]
    polygon(q,[(u+a*(w/2+.07*k),z+b*(h+.08*k)) for a,b in form],y-.05*k,.19*k,trim)
    polygon(q,[(u+a*(w/2-.02*k),z+b*(h-.02*k)) for a,b in form],y-.1*k,.05*k,wall)
    low = [(u+a*.46*w,z+b*.88*h) for a,b in form]
    for (a,b),(c,e) in zip(low,low[1:]):
        q.face([(a,y+.12*k,b),(a,y+deep,b),(c,y+deep,e),(c,y+.12*k,e)],roof)
    if light:
        t = .15*w
        arch(q,u,y-.115*k,z+.12*h,2*t+.08*k,.56*h+.05*k,t,trim,8)
        arch(q,u,y-.13*k,z+.14*h,2*t,.52*h,t,look.choice(('honey','cool','amber')),8)
        q.block(u,y-.14*k,z+.36*h,.03*k,.02*k,.46*h,trim)


def erkely(q, u, z, w, out, k=1.):
    """A balcony with an iron rail."""
    q.block(u,-out/2,z-.025*k,w,out,.05*k,'Fehér')
    q.block(u,-out+.015,z+.2*k,w,.025*k,.025*k,'Vas')
    for s in (-1,1):
        q.block(u+s*(w/2-.012),-out/2,z+.2*k,.025*k,out,.025*k,'Vas')
    n = max(3,round(w/(.1*k)))
    for i in range(n+1):
        q.block(u-w/2+w*i/n,-out+.015,z+.1*k,.014*k,.014*k,.2*k,'Vas')


def kemenyek(q, L, D, z, k, n):
    """Chimney stacks beside the ridge."""
    for i in range(n):
        u, v = (i+look.uniform(.3,.7))*L/n, D*look.uniform(.52,.66)
        w = look.uniform(.3,.5)*k
        q.block(u,v,z,w,.17*k,.62*k,look.choice(('Cserép régi','Homok')))
        q.block(u,v,z+.32*k,w+.06*k,.23*k,.05*k,'Szegély')
        for e in (-1,1):
            q.vertical(u+e*.26*w,v,z+.34*k,z+.45*k,.04*k,'Cserép',n=5)


def palota(p, side, t, a, b, h, floors, wall, roof, *, lid=None, rise=1., ends=(0.,0.), bays=0, end=0, awnings=.4, deep=3.4, dormers=0, wide=.42):
    """The shell of a house on the street, from station a to station b. Returns its frame and sizes.

    The front looks at the street. u runs from the near end on the left and from the far end on the right.
    end is -1 or 1 when the wall at u = 0 or u = L is free, and so has windows.
    """
    A, B = pt(side*t,a), pt(side*t,b)
    if side < 0:
        A, B = B, A
    k = 1.
    q = Plot(p,*A,0.,atan2(B[1]-A[1],B[0]-A[0]))
    L, D, H = hypot(B[0]-A[0],B[1]-A[1]), deep, h
    g = 1.35*H/(floors+.35)
    s = (H-g)/(floors-1)
    hasab(q,0,L,0,D,-.02,H,wall)
    hasab(q,0,L,-.05,0,-.02,.1,'Lábazat')
    n = bays or max(2,round(L/.62))
    w = L/n
    front = [(q,n,w,L,0.)]
    if end:
        f = f_end = Plot(q,L if end > 0 else 0.,0. if end > 0 else D,0.,end*pi/2)
        front.append((f,round(D/.68),D/round(D/.68),D,0.))
    back = Plot(q,L,D,0.,pi)
    if back.seen(.02):
        front.append((back,n,w,L,1.))
    for f,m,w,span,plain in front:
        if not f.seen(.01):
            continue
        for i in range(m):
            u = (i+.5)*w
            if not plain:
                f.face([(u+e*.41*w,-.02,z) for e,z in ((-1,.08),(1,.08),(1,g-.24),(-1,g-.24))],look.choice(('honey','amber','honey','cool','smoke')))
                f.block(u,-.03,g-.38,.82*w,.03,.03,'Fehér')
                if look.random() < awnings:
                    tint = look.choice(('b8402f','2f6a58','e3b04a','3f5f8a','f1e6d2','f1e6d2'))
                    f.face([(u-.44*w,-.03,g-.2),(u-.44*w,-.36,g-.36),(u+.44*w,-.36,g-.36),(u+.44*w,-.03,g-.2)],tint)
            else:
                ablak(f,u,0.,.3*g,wide*w,.45*g,rich=False)
            for j in range(floors-1):
                ablak(f,u,0.,g+(j+.22)*s,wide*w,.56*s,rich=not plain)
        if not plain:
            f.block(span/2,-.05,g-.08,span,.16,.08,'Fehér')
        f.block(span/2,-.09,H-.03,span+(.16 if f is not q else 0.),.26,.1,'Fehér')
    if rise:
        manzard(q,0.,L,0.,D,H,((.02,-.12),(.66*rise,.62),(rise,D/2-.1)),ends,roof,'Homok',lid)
        for e,u in ((ends[0],.045),(ends[1],L-.045)):
            if not e:                                # fire walls stand a little above the tiles
                q.add([(u+c*.06,v,z) for c in (-1,1) for v,z in ((-.05,H),(.7,H+.74*rise),(D/2,H+rise+.07),(D-.7,H+.74*rise),(D,H))],
                      [(4,3,2,1,0),(5,6,7,8,9),(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8)],'Homok')
        if end and not ends[end > 0]:
            for e in (-.5,.5):
                ablak(f_end,D/2+e,-.02,H+.17,.2,.3,rich=False)
        for i in range(dormers):
            tetoablak(q,(i+.5)*L/dormers,-.02,H+.1,.36,.36,.72,'Fehér',lid or roof)
    for i in range(3):
        x, d, _ = q.point((i+.5)*L/3,D/2)
        plots.reserve(x,d,L/3+.05,D+.1,q.a,fixed=True)
    return q, L, D, H, g, s


def bika(q, u, v, w, k):
    """The golden bull of the hotel."""
    for a,b,r,t in (((-.5,0,.62),(.34,0,.68),.23,.27),((.34,0,.68),(.62,0,.86),.24,.15),((.6,0,.84),(.84,0,.72),.15,.1),((-.52,0,.7),(-.62,0,.3),.035,.05)):
        q.tube((u+k*a[0],v+k*a[1],w+k*a[2]),(u+k*b[0],v+k*b[1],w+k*b[2]),k*r,'Arany',k*t,8)
    for x in (-.4,.32):
        for y in (-.13,.13):
            q.tube((u+k*x,v+k*y,w+.5*k),(u+k*x,v+k*y,w),.09*k,'Arany',.06*k,6)
    for y in (-1,1):
        q.tube((u+.68*k,v+.08*y*k,w+.94*k),(u+.76*k,v+.27*y*k,w+1.16*k),.045*k,'Arany',.012*k,5)


def aranybika(p):
    """The hotel of 1915: two round bays under curved gables, a loggia between them, a corner turret and the golden bull."""
    A, B = pt(5.7,5.8), pt(5.7,17.8)
    q = Plot(p,*A,0.,atan2(B[1]-A[1],B[0]-A[0]))
    L, D, H, g, s = 12., 4.4, 4.25, 1.17, .77
    wall = 'Mész'
    hasab(q,0,L,0,D,-.02,H,wall)
    hasab(q,-.03,L+.03,-.05,D+.03,-.02,.12,'Lábazat')
    bays = (2.2,9.6)
    for c in bays:
        hasab(q,c-1.2,c+1.2,-.2,.02,.0,H+.01,wall)
        hasab(q,c-1.23,c+1.23,-.25,-.02,-.02,.112,'Lábazat')
    for i in range(12):
        u = i+.5
        y = -.2 if any(abs(u-c) < 1. for c in bays) else 0.
        ives(q,u,y,.13,.6,.82,'Fehér',look.choice(('honey','amber','honey','honey')),.05,.05,8,1)
    for z,h,o,m in ((g-.05,.1,.09,'Fehér'),(H-.27,.15,.035,'Zsolnay'),(H-.05,.12,.17,'Fehér')):
        q.block(L/2,-o/2,z+h/2,L+2*o,o,h,m)
        for c in bays:
            q.block(c,-.2-o/2,z+h/2,2.4+2*o,o,h,m)
    for i in range(7):                                             # the middle, between flat piers with round heads
        u = 3.4+.833*i
        hasab(q,u-.05,u+.05,-.06,.0,g+.05,H-.28,'Fehér')
        lathe(q,u,-.03,[(H+.07,.08),(H+.26,.08),(H+.31,.11),(H+.36,.03)],'Fehér',8)
        if i < 6:
            for j in range(3):
                ablak(q,u+.417,0.,g+(j+.2)*s,.4,.5)
            ives(q,u+.417,0.,g+3.12*s,.5,.42,'Fehér','smoke',.04,.05,7)
    erkely(q,5.9,g+.07,4.9,.32)
    erkely(q,5.9,g+3*s+.02,4.9,.24)
    for c in bays:
        f = Plot(q,c,-.2)
        erker(f,0.,.6,g+.16,g+3*s,3,wall,'erkely')
        for e in (-.86,.86):
            for j in range(3):
                ablak(f,e,0.,g+(j+.2)*s,.24,.5)
        for e in (-.55,0.,.55):
            ives(f,e,0.,g+3.14*s,.32,.42,'Fehér',None,.035,.04,7)
        oromzat(f,0.,H+.05,2.3,1.5,'curgo',wall,'Cserép',2.2,1.)
        lathe(f,0.,.04,[(H+1.55,.05),(H+1.66,.13),(H+1.78,.05),(H+2.1,.01)],'Arany',7)
    manzard(q,0.,L,0.,D,H+.02,((.0,-.14),(1.15,.66),(1.95,2.1)),(1.,1.),'Cserép',wall)
    for i in range(5):
        tetoablak(q,4.2+.85*i,.14,H+.18,.36,.4,.8,'Fehér','Cserép')
    polygon(q,[(5.15,H+.05),(6.65,H+.05),(6.65,H+.3),(6.3,H+.36),(6.2,H+.55),(5.6,H+.55),(5.5,H+.36),(5.15,H+.3)],-.1,.24,'Fehér')
    bika(q,5.88,.02,H+.55,.5)
    e = Plot(q,L,0.,0.,pi/2)                                       # the free end looks down Piac utca
    for i in range(5):
        u = .62+.79*i
        ives(e,u,0.,.13,.54,.82,'Fehér',look.choice(('honey','amber')),.05,.05,8,1)
        for j in range(4):
            ablak(e,u,0.,g+(j+.2)*s,.36,.48)
    for z,h,o,m in ((g-.05,.1,.09,'Fehér'),(H-.27,.15,.035,'Zsolnay'),(H-.05,.12,.17,'Fehér')):
        e.block(D/2,-o/2,z+h/2,D,o,h,m)
    oromzat(e,2.6,H+.05,1.9,1.2,'csucs',wall,'Cserép',1.6,1.)
    for j in (0,1,2):
        erkely(e,2.2,g+j*s+.05,.9,.26)
    saroktorony(q,L-.3,.3,.66,g,H+.55,4,wall,'dom','Bádog zöld',12)
    for i in range(4):
        u, v = ((2.,2.9),(6.,2.7),(9.4,3.),(11.1,2.6))[i]
        q.block(u,v,H+1.95,.4,.2,.7,'Cserép régi')
        q.block(u,v,H+2.32,.46,.26,.05,'Szegély')
    for i in range(4):
        x, d, _ = q.point((i+.5)*L/4,D/2)
        plots.reserve(x,d,L/4+.05,D+.1,q.a,fixed=True)


surface('Zsolnay','3f8580',.36,texture=('2c625f',(5.,5.,8.),.004))
p = city_parts()
aranybika(p)

q, L, D, H, g, s = palota(p,1,5.3,19.6,24.5,3.5,4,'Rózsa','Cserép régi',awnings=.6)
for e in (.2,.8):
    erker(q,e*L,.44,g+.1,H,3,'Rózsa','harang','Bádog')
oromzat(q,.5*L,H,1.7,1.15,'csucs','Rózsa','Cserép régi',1.5)
erkely(q,.5*L,g+.06,1.5,.28)
kemenyek(q,L,D,H+.95,1.,3)
q, L, D, H, g, s = palota(p,1,5.3,24.5,29.4,2.9,3,'Krém','Cserép',awnings=.4,dormers=4)
oromzat(q,.5*L,H,2.4,.85,'attika','Krém','Cserép',1.3)
for e in (.2,.5,.8):
    erkely(q,e*L,g+.06,.8,.26)
kemenyek(q,L,D,H+.95,1.,3)
q, L, D, H, g, s = palota(p,1,5.3,29.4,34.4,3.6,4,'Okker','Bádog',ends=(0.,1.),end=1,awnings=.6)
saroktorony(q,L-.34,.32,.66,g,H+.4,3,'Okker','harang','Bádog zöld')
for e in (.16,.48):
    erker(q,e*L,.42,g+.1,H-.1,3,'Okker','erkely')
oromzat(q,.32*L,H,1.9,1.1,'curgo','Okker','Bádog',1.5)
kemenyek(q,L,D,H+.95,1.,2)
q, L, D, H, g, s = palota(p,1,5.3,36.6,42.,3.2,4,'Zöld','Cserép régi',ends=(1.,0.),awnings=.5,dormers=3)
saroktorony(q,.36,.32,.64,g,H+.3,3,'Zöld','kup','Bádog zöld')
oromzat(q,.66*L,H,1.8,1.05,'iv','Zöld','Cserép régi',1.4)
kemenyek(q,L,D,H+.95,1.,3)
q, L, D, H, g, s = palota(p,1,5.3,42.,47.8,3.55,4,'Fehér','Cserép',awnings=.5)
for e in (.18,.82):
    oromzat(q,e*L,H,1.6,1.2,'curgo','Fehér','Cserép',1.5)
    erker(q,e*L,.46,g+.1,H-.1,3,'Fehér','erkely')
erkely(q,.5*L,g+.06,2.,.28)
kemenyek(q,L,D,H+.95,1.,3)
q, L, D, H, g, s = palota(p,1,5.3,47.8,57.,3.,3,'Barack','Cserép régi',end=1,awnings=.5,dormers=5)
oromzat(q,.5*L,H,2.2,1.1,'attika','Barack','Cserép régi',1.4)
kemenyek(q,L,D,H+.95,1.,4)

# The west side shows its roofs, the free ends and the long yards behind.
for a,b,h,n,wall,roof,end,k in ((16.2,20.4,2.3,3,'Krém','Cserép régi',0,3),(20.4,24.8,2.85,3,'Okker','Cserép',-1,3),
                                (44.6,50.2,3.,4,'Rózsa','Cserép',0,4),(50.2,58.,3.2,4,'Szürke','Cserép régi',-1,5)):
    q, L, D, H, g, s = palota(p,-1,4.4,a,b,h,n,wall,roof,awnings=.5,dormers=0,end=end)
    kemenyek(q,L,D,H+.95,1.,3)
    r = Plot(q,L,D,0.,pi)
    for i in range(k):                                             # dormers that look into the yard
        tetoablak(r,(i+.5)*L/k,-.02,H+.1,.36,.36,.72,'Fehér',roof)
q, L, D, H, g, s = palota(p,-1,4.4,26.8,34.,2.75,3,'Krém','Cserép',end=-1,awnings=0.,deep=3.8,bays=9)      # the old town hall
hasab(q,.32*L,.68*L,-.12,.9,H,H+.62,'Krém')
hasab(q,.31*L,.69*L,-.18,.96,H+.62,H+.72,'Fehér')
kemenyek(q,L,D,H+.95,1.,4)
q.vertical(.5*L,.4,H+.7,H+1.9,.022,'Vas',.012,5)
p.draw('Piac utca',0,0,0)


group('12  •  Tömbök')


def haz(p, x, d, w, l, h, floors, wall, roof, a=0., style='hip', rise=.6, *, shop=False, attic=0, stacks=1, rich=True):
    """A plastered town house, w x l on plan and h to the eaves. Only walls in sight have windows."""
    q = Plot(p,x,d,0.,a)
    s, m, n = h/floors, w/2, l/2
    q.block(0,0,h/2-.02,w,l,h+.04,wall)
    q.block(0,0,.05,w+.04,l+.04,.14,'Lábazat')
    for side in range(4):
        f, span = Plot(q,*((0,-n),(m,0),(0,n),(-m,0))[side],0.,side*pi/2), l if side%2 else w
        if not f.seen():
            continue
        bays = max(2,round(span/.5))
        t, gate = span/bays, int(abs(5*x+3*d))%bays if side == 0 else -1
        for j in range(floors):
            for i in range(bays):
                u = (i+.5)*t-span/2
                if j == 0 and i == gate:             # the gateway to the yard
                    ives(f,u,0.,.03,min(.34,.7*t),.82*s,'Fehér',look.choice(('timber','timber','5f4a3c')),.035,.04,6)
                elif shop and j == 0 and side == 0:
                    f.face([(u+e*.4*t,-.028,b) for e,b in ((-1,.07),(1,.07),(1,.66*s),(-1,.66*s))],look.choice(('honey','amber','cool','honey','smoke')))
                else:
                    ablak(f,u,0.,(j+.26)*s,min(.21,.44*t),.5*s,rich=rich)
        if floors > 1:
            f.block(0,0,.97*s,span+.04,.07,.05,'Fehér')
    q.block(0,0,h-.03,w+.17,l+.17,.09,'Fehér')
    if style == 'manzard':
        manzard(q,-m,m,-n,n,h,((.01,-.07),(.72*rise,.2),(rise,min(m,n)-.08)),(1.,1.),roof,wall,look.choice(('Bádog',None)))
    else:
        e = 0. if style == 'gable' else min(.9*n,.8*m)
        nyereg(q,-m,m,-n,n,h,rise,e,e,roof,wall)
    for i in range(attic):
        u = ((i+.5)/attic-.5)*(w-.4)
        if style == 'manzard':
            tetoablak(q,u,-n+.06,h+.08*rise,.24,.4*rise,.4,'Fehér',roof)
        else:
            tetoablak(q,u,-.72*n,h+.24*rise,.22,.2,.6*n,wall,roof)
    for i in range(stacks):
        u = (.3 if i else -.28)*w*look.uniform(.7,1.2)
        q.block(u,look.uniform(.05,.3)*l,h+.8*rise,.13,.18,.62*rise+.24,look.choice(('Homok','Cserép régi','Fehér')))


def sor(p, A, B, *, w=(1.7,2.7), l=(1.5,1.9), h=(1.0,1.9), inset=(0.,0.), shop=0., gaps=.06, styles=('hip','gable','gable','gable','manzard','hip')):
    """Houses side by side from A to B. The street is on the right hand."""
    t, at = atan2(B[1]-A[1],B[0]-A[0]), inset[0]
    long, last = hypot(B[0]-A[0],B[1]-A[1])-inset[1], None
    while at < long-.9:
        wide = look.uniform(*w)
        if long-at-wide < 1.1:
            wide = long-at
        deep = look.uniform(*l)
        u, v = at+wide/2, deep/2
        x, d = A[0]+u*cos(t)-v*sin(t), A[1]+u*sin(t)+v*cos(t)
        at += wide+(look.uniform(.5,1.1) if look.random() < gaps else .02)
        if abs(x) > 24.-.13*max(0.,-d-8.) or not plots.fits(x,d,wide-.1,deep-.1,t):
            continue
        plots.reserve(x,d,wide,deep,t,fixed=True)
        style, tall = look.choice(styles), look.uniform(*h)
        wall = look.choice([m for m in falak if m != last])
        last = wall
        haz(p,x,d,wide,deep,tall,max(2,round(tall/.52)),wall,look.choice(tetok),t,style,deep*look.uniform(.28,.42)*(1.2 if style == 'manzard' else 1.),
            shop=look.random() < shop,attic=look.choice((0,0,1,2)) if style != 'manzard' else max(1,round(wide/.8)),stacks=look.choice((1,1,2)))


udvarok = []                                # open ground in the yards, for the trees


def tomb(name, corners, seed, rows=(1,1,1,1), **kind):
    """A block of houses round its yard. Corners run anticlockwise from the near left one."""
    global look
    keep, look = look, Random(seed)
    lap('Gravel',corners,.012,'Járda')
    x, d = sum(q[0] for q in corners)/4, sum(q[1] for q in corners)/4
    lap('Continuous park',[(x+(a-x)*.66,d+(b-d)*.72) for a,b in corners],.026,'Gyep')
    p, (a,b,c_,e) = city_parts(), corners
    for (m,n),inset,built in zip(((a,b),(c_,e),(b,c_),(e,a)),((0.,0.),(0.,0.),(1.9,1.9),(1.9,1.9)),(rows[0],rows[2],rows[1],rows[3])):
        if built:
            sor(p,m,n,inset=inset,**kind)
    p.draw(name,0,0,0)
    udvarok.append(corners)
    look = keep


def negyed(t0, t1, s0, s1):
    """The corners of a block between two stations and two distances from the axis."""
    return pt(t0,s1), pt(t1,s1), pt(t1,s0), pt(t0,s0)


def gangos(p, t0, t1, s, w=1.25, h=1.7, wall='Mész', roof='Cserép régi'):
    """A wing along a deep yard, as behind most houses of Piac utca. Its upper floor opens onto a gallery."""
    (x0,d0), (x1,d1) = pt(t0,s), pt(t1,s)
    L = hypot(x1-x0,d1-d0)
    q = Plot(p,x0,d0,0.,tengely)
    hasab(q,0.,L,0.,w,-.02,h,wall)
    nyereg(q,0.,L,0.,w,h,.46*w,.3*w,0.,roof,wall,.06)
    n = max(3,round(L/.62))
    for i in range(n):
        u = (i+.5)*L/n
        ablak(q,u,0.,.2,.26,.42,rich=False,glass='timber' if i%3 == 1 else None)
        ablak(q,u,0.,.56*h+.12,.24,.4,rich=False)
    hasab(q,0.,L,-.3,0.,.52*h,.52*h+.05,'Szegély')
    hasab(q,0.,L,-.31,-.28,.52*h+.22,.52*h+.25,'timber')
    for i in range(n+1):
        hasab(q,i*L/n-.02,i*L/n+.02,-.31,-.27,0.,h-.05,'timber')
    q.face([(0.,-.36,h-.1),(L,-.36,h-.1),(L,0.,h+.06),(0.,0.,h+.06)],roof)
    x, d, _ = q.point(L/2,w/2-.15)
    plots.reserve(x,d,L,w+.35,tengely,fixed=True)


p = city_parts()
for t0,t1,s,w,h,wall in ((-12.6,-7.95,17.9,1.2,1.6,'Mész'),(-13.4,-7.95,20.9,1.2,1.8,'Homok'),(-12.2,-7.95,24.2,1.1,1.7,'Krém'),
                         (-13.6,-8.35,28.6,1.3,1.8,'Mész'),(-13.6,-8.35,33.7,1.3,1.8,'Mész'),(-12.8,-7.95,46.6,1.2,1.8,'Krém'),
                         (-13.6,-7.95,49.8,1.2,1.7,'Mész'),(-12.4,-7.95,53.4,1.2,1.9,'Homok'),
                         (8.75,12.4,23.6,1.2,1.7,'Mész'),(8.75,13.,28.4,1.2,1.7,'Krém'),(8.75,12.6,40.6,1.2,1.8,'Mész')):
    gangos(p,t0,t1,s,w,h,wall,look.choice(('Cserép','Cserép régi','Cserép barna')))
p.draw('Gangos udvarok',0,0,0)

for name,corners,seed,rows in (
        ('Hatvan utca',negyed(-17.2,-7.9,15.6,24.8),11,(0,0,1,1)), ('Hatvan utca',negyed(-25.8,-18.6,15.8,24.8),12,(1,1,1,1)),
        ('Simonffy utca',negyed(-17.2,-7.9,26.8,34.2),13,(0,0,0,1)), ('Simonffy utca',negyed(-25.8,-18.6,26.8,34.8),14,(1,1,1,1)),
        ('Révész tér',negyed(-24.6,-16.4,36.6,43.),15,(1,1,1,1)), ('Széchenyi utca',negyed(-17.2,-7.9,44.8,57.8),16,(1,0,1,1)),
        ('Széchenyi utca',negyed(-26.,-18.6,45.,54.),17,(1,1,1,1)), ('Miklós utca',negyed(-34.6,-27.4,16.4,25.4),18,(1,1,1,1)),
        ('Miklós utca',negyed(-34.6,-27.4,27.2,36.),19,(1,1,1,1)), ('Miklós utca',negyed(-33.6,-26.2,37.8,45.6),20,(1,1,1,1)),
        ('Csapó utca',negyed(10.4,17.2,7.,17.8),21,(1,1,1,0)), ('Csapó utca',negyed(18.8,26.,6.,16.6),22,(1,1,1,1)),
        ('Kossuth utca',negyed(8.8,15.4,19.8,34.4),23,(1,1,0,0)), ('Kossuth utca',negyed(17.,24.,18.6,28.6),24,(1,1,1,1)),
        ('Batthyány utca',negyed(8.8,15.4,36.8,55.),25,(1,1,1,0))):
    tomb(name,corners,seed,rows,shop=.3)
p = city_parts()
sor(p,(8.5,.3),(29.,4.6),w=(1.8,2.8),h=(1.4,2.2),shop=.8,gaps=0.)
p.draw('Csapó utca',0,0,0)


group('13  •  Kistemplom, Kollégium és Déri Múzeum')


def kistemplom(q):
    """The Small Church, in metres from the middle of its tower. It has ended in battlements since a storm took the onion dome in 1907."""
    M, F = 'Mész', 'Fehér'
    hasab(q,-4.4,4.4,-4.4,4.4,0.,29.4,M)
    hasab(q,-4.75,4.75,-4.75,4.75,0.,1.3,'Lábazat')
    for z,o,h in ((11.8,.4,.8),(20.2,.35,.7),(28.6,.6,.8)):
        hasab(q,-4.4-o,4.4+o,-4.4-o,4.4+o,z,z+h,F)
    hasab(q,-5.4,5.4,-5.4,5.4,29.4,32.1,M)
    hasab(q,-4.7,4.7,-4.7,4.7,32.1,32.16,'Bitumen')
    for k in range(4):
        f = Plot(q,0.,0.,0.,k*pi/2)
        for i in range(5):
            u = -4.75+2.375*i
            if i < 4:                                              # each side leaves the last corner to the next
                f.block(u,-4.95,33.1,1.35,.9,2.,M)
                f.block(u,-4.95,34.2,1.6,1.15,.3,F)
        if not f.seen():
            continue
        for i in range(8):
            f.block(-4.55+1.3*i,-4.75,28.9,.5,.9,1.1,F)
        ives(f,0.,-4.4,21.9,2.3,5.4,F,'reveal',.4,.35,8)
        for i in range(5):
            f.block(0.,-4.55,22.5+.7*i,2.2,.12,.16,'timber')
        ives(f,0.,-4.4,13.9,1.7,4.6,F,'smoke',.36,.3,8,2)
        ives(f,0.,-4.4,1.6,2.4,6.,F,'timber' if k == 1 else 'smoke',.4,.35,8)
        for s in (-1,1):
            f.block(s*3.75,-4.55,20.,1.1,.3,16.6,F)
    hasab(q,-37.,-4.2,-7.4,7.4,0.,12.6,M)
    hasab(q,-37.35,-4.2,-7.75,7.75,0.,1.2,'Lábazat')
    hasab(q,-37.6,-4.2,-8.,8.,12.2,13.,F)
    nyereg(q,-37.6,-4.2,-7.9,7.9,13.,8.8,7.,0.,'Cserép régi',M,.4)
    for i in range(5):
        u = -33.6+6.3*i
        ives(q,u,-7.4,4.2,2.3,6.6,F,'smoke',.42,.34,8,3)
        q.block(u+3.15,-7.6,6.,1.1,.4,12.,F)
    q.block(-36.7,-7.6,6.,.9,.4,12.,F)
    f = Plot(q,-37.,0.,0.,-pi/2)
    for s in (-1,1):
        ives(f,s*3.6,0.,4.2,2.2,6.4,F,'smoke',.42,.34,8,3)


def kollegium(q):
    """The Reformed College, in metres from the middle of its south front: four wings of three floors round a court."""
    M, F, R = 'Krém', 'Fehér', 'Cserép'
    for u0,u1,v0,v1 in ((-31.,31.,0.,13.),(-31.,31.,37.,50.),(-31.,-18.,13.,37.),(18.,31.,13.,37.)):
        hasab(q,u0,u1,v0,v1,0.,16.6,M)
    hasab(q,-31.4,31.4,-.4,50.4,-2.,1.3,'Lábazat')
    for a,b,o in ((5.4,5.8,.3),(15.6,16.2,.35),(16.2,16.9,.9)):
        for v0,v1 in ((-o,13.+o),(37.-o,50.+o)):
            hasab(q,-31.-o,31.+o,v0,v1,a,b,F)
        for s in (-1,1):
            hasab(q,*sorted((s*(18.-o),s*(31.+o))),13.+o,37.-o,a,b,F)
    nyereg(q,-31.,31.,0.,13.,16.9,6.4,6.5,6.5,R,M,.9)
    nyereg(q,-31.,31.,37.,50.,16.9,6.4,6.5,6.5,R,M,.9)
    r = Plot(q,0.,0.,0.,pi/2)
    for s in (-1,1):
        nyereg(r,6.5,43.5,*sorted((-s*18.,-s*31.)),16.88,6.3,0.,0.,R,M,.9)
    hasab(q,-9.4,9.4,-1.3,6.,0.,17.,M)
    hasab(q,-9.8,9.8,-1.7,6.,-2.,1.3,'Lábazat')
    for a,b,o in ((5.4,5.8,.3),(15.6,16.2,.35),(16.2,17.1,1.)):
        hasab(q,-9.4-o,9.4+o,-1.3-o,6.,a,b,F)
    polygon(q,[(-9.6,17.1),(9.6,17.1),(0.,21.6)],-1.2,7.,M)
    gerenda(q,(-10.8,17.1),(0.,22.2),-2.4,7.4,.6,F)
    gerenda(q,(0.,22.2),(10.8,17.1),-2.4,7.4,.6,F)
    for u in (-8.4,-3.,3.,8.4):
        q.block(u,-1.5,10.8,1.1,.4,9.8,F)
    ives(q,0.,-1.3,.3,3.2,4.8,F,'timber',.5,.4,8)
    for i in range(17):
        u = -28.8+3.6*i
        y = -1.3 if abs(u) < 9. else 0.
        for j,z in enumerate((1.9,6.8,11.6)):
            if not (j == 0 and abs(u) < 2.):
                ablak(q,u,y,z,1.5,2.6 if j else 2.4,k=.2)
    for s in (-1,1):
        f = Plot(q,s*31.,25.,0.,s*pi/2)
        if f.seen():
            for i in range(13):
                for z in (1.9,6.8,11.6):
                    ablak(f,-21.6+3.6*i,0.,z,1.5,2.5,k=.2,rich=False)
    for u in (-22.,-12.,12.,22.):
        q.block(u,5.2,23.4,1.4,1.1,4.4,'Cserép régi')


def deri_muzeum(q):
    """The Déri Museum, in metres from the middle of its front: neo-baroque of 1928 under a steep roof."""
    M, F, R = 'Okker', 'Fehér', 'Bádog barna'
    hasab(q,-24.,24.,0.,18.,0.,12.6,M)
    hasab(q,-24.4,24.4,-.4,18.4,-1.,1.4,'Lábazat')
    hasab(q,-8.6,8.6,-2.4,20.,0.,14.8,M)
    hasab(q,-9.,9.,-2.8,20.4,-1.,1.4,'Lábazat')
    for a,b,o in ((11.6,12.1,.3),(12.1,12.8,.9)):
        hasab(q,-24.-o,24.+o,-o,18.+o,a,b,F)
    for a,b,o in ((13.6,14.2,.3),(14.2,15.,1.)):
        hasab(q,-8.6-o,8.6+o,-2.4-o,20.+o,a,b,F)
    manzard(q,-24.,24.,0.,18.,12.8,((0.,-.9),(4.4,1.4),(6.6,6.4)),(1.,1.),R,M)
    manzard(q,-8.6,8.6,-2.4,20.,15.,((0.,-1.),(5.4,1.5),(7.8,5.6)),(1.,1.),R,M)
    for i in range(5):
        hasab(q,-7.-.5*i,7.+.5*i,-6.4-.6*i,-2.4,-1.,1.36-.3*i,'Szegély')
    for u in (-6.,-2.2,2.2,6.):
        lathe(q,u,-4.8,[(1.4,.75),(1.7,.6),(8.2,.52),(8.5,.75)],F,10)
    hasab(q,-7.2,7.2,-5.6,-2.4,8.5,9.5,F)
    hasab(q,-7.4,7.4,-5.8,-2.4,9.5,10.1,F)
    ives(q,0.,-2.4,1.44,2.6,5.4,F,'timber',.4,.3,8)
    for u in (-5.4,0.,5.4):
        ives(q,u,-2.4,10.2,1.7,3.2,F,None,.3,.25,7)
        tetoablak(q,u,-2.6,15.6,1.8,2.2,3.,F,R)
    for s in (-1,1):
        for i in range(4):
            u = s*(10.9+3.6*i)
            ives(q,u,0.,6.6,1.7,4.,F,None,.3,.25,8,2)
            ablak(q,u,0.,1.9,1.6,2.8,k=.2)
            if i%2:
                tetoablak(q,u-s*1.8,-.4,13.4,1.7,1.9,2.4,F,R)
        f = Plot(q,s*24.,9.,0.,s*pi/2)
        if f.seen():
            for i in range(4):
                ives(f,-6.3+4.2*i,0.,6.6,1.7,4.,F,None,.3,.25,8,2)
                ablak(f,-6.3+4.2*i,0.,1.9,1.6,2.8,k=.2)


p = city_parts()
x, d = pt(-6.4,38.)
kis = Plot(p,x,d,0.,tengely,.185)
kistemplom(kis)
p.draw('Kistemplom',0,0,0)
x, d, _ = kis.point(-16.,0.)
plots.reserve(x,d,8.2,3.2,tengely,fixed=True)

p = city_parts()
muzeum = Plot(p,-14.6,3.2,.02,radians(26.),.168)
deri_muzeum(muzeum)
p.draw('Déri Múzeum',0,0,0)
x, d, _ = muzeum.point(0.,8.)
plots.reserve(x,d,8.4,4.4,radians(26.),fixed=True)

p = city_parts()
kollegium(p)
town.put(p,-7.6,12.9,radians(8.),name='Református Kollégium',haze=.03,scale=.165,sink=.05)


group('14  •  Belváros és Nagyerdő')
p = city_parts()                            # the ground behind the church, up to the first blocks of the kit
for i in range(14):
    for j in range(7):
        x, d = -18.5+2.*i, 11.9+2.1*j
        p.face([(a,b,talaj(a,b)-.07) for a,b in ((x,d),(x+2.,d),(x+2.,d+2.1),(x,d+2.1))],'Gyep' if i < 12 else 'Járda')
bd.put(p,'Continuous park',0,0,0,haze=.07)


def sajat(x, d):
    """Whether the city of the kit may stand here: not on the squares, gardens and streets of the scene."""
    return d > (11.8 if x < -17 else 22.5 if x < -.4 else 12.6 if x < 5. else 6.4+.12*x)


peterfia = [(6.5,9.),(7.4,20.),(8.6,34.),(9.6,50.)]
town.avenue(peterfia,1.4)


def zona(x, d):
    """Low rows with gateways, slab estates to both sides, then the Great Forest."""
    k, u = int(abs(3.7*x+1.9*d)//7), x*town.lens.scale(d)
    if d < 26.:
        return ('old','quarter','old','villas','old')[k%5]
    if d < 37.:
        return 'estate' if (u < -11.4 or 3.4 < u < 6.4 or u > 13.8) and k%5 else 'villas'
    return 'copse'


def stadion(w, l, h, n=36):
    """The arena in the forest: red stands under a white ring, and the wavy promenade that runs round it on columns."""
    b = city_parts()
    def oval(s, z, wave=0.):
        return [(s*w/2*cos(2*pi*i/n),s*l/2*sin(2*pi*i/n),(z+wave*sin(10*pi*i/n))*h) for i in range(n)]
    rings(b,[oval(.82,0.),oval(.86,.8)],'b9b0a4',False)
    rings(b,[oval(1.,.34,.09),oval(1.03,.36,.09),oval(1.03,.5,.09),oval(1.,.5,.09),oval(.84,.44)],'f1ece1',False)
    for i in range(0,n,2):
        a = 2*pi*i/n
        b.vertical(.49*w*cos(a),.49*l*sin(a),0.,.4*h,.022*h,'cfc8bc',n=4)
    rings(b,[oval(.86,.8),oval(.94,.84),oval(.94,.92),oval(.74,1.),oval(.7,.95),oval(.84,.84)],'e8e4db',False)
    rings(b,[oval(.8,.84),oval(.5,.14)],'b04a3f',False)
    b.face([(x,y,.15*h) for x,y,_ in oval(.52,0.)],'6b8f4a')
    return b


egyetem = town.spot(-8.2,.4405)
p = bd.domed(4.3,3.3,wall='ead8b0',cap='6f8f86',wings=2.5)
for e in (-1,1):
    nyereg(p,*sorted((e*1.25,e*4.2)),-1.4,1.4,1.52,.85,.9 if e < 0 else 0.,.9 if e > 0 else 0.,'8f5a48','ead8b0',.08,'7a4a3c')
town.put(p,*egyetem,.06,name='Egyetem',flood=.35,sink=-.62)
town.reserve(egyetem[0],egyetem[1]-3.6,5.6,4.4)
town.put(stadion(5.4,4.2,1.35),*town.spot(10.4,.4405),0.,name='Nagyerdei Stadion',flood=.4,sink=-1.)
town.put(bd.tower(4.6,1.2,sides=16,top=1.5,wall='f1ece0',cap='8d5a48'),*town.spot(7.2,.439),name='Nagyerdei víztorony',flood=.4)
erdo = Random(1913)
for i in range(2700):
    d = 37.5+38.5*erdo.random()**.9
    x, r = erdo.uniform(-1,1)*town.lens.reach(d), town.storey*town.size(d)*erdo.uniform(1.55,2.55)
    if town.plots.fits(x,d,1.3*r,1.3*r) and bd._apart(peterfia,x,d)[0] > 1.1:
        town.tree(x,d,r)
town.fill(zona,walls=('f0dfbb','e8c48f','efe6d3','dfae90','d3d2c4','cfd6b6','e9cfa8'),roofs=('a8583f','86503f','a0664c','776a63','b06f52','6d6864'),
          trees=('46642f','5a7a3a','38552f','6d8542'),roof=('gable','hip','gable','hip'),slabs=(4,5,5,6),parks=.1,lamps=3,leafy=1.,where=sajat)
town.stats()


group('15  •  A puszta')
bd.air(day='a9c4e2',evening='c9a7ae')
puszta = bd.plain('Puszta',7,near=75.,far=172.,level=town.base(75.)-.05,top=.39,turn=.09,cell=(2.2,17.),haze=(.09,.36),paint=60.,fill=False,woods=0.,villages=0.)
legelok = (-1.,4.), (9.7,2.7), (-15.6,4.6)      # pastures: middle and half width in the frame


def mezo(x, d):
    """Open pasture around the wells, sunflowers and corn everywhere else."""
    u = x*puszta.lens.scale(d,puszta.base(d))
    return None if 82. < d < 140. and any(abs(u-a) < b for a,b in legelok) else puszta.farmland(x,d)


def ott(u, d):
    """The point (x, d) of the plain that shows at u."""
    return u/puszta.lens.scale(d,puszta.base(d)), d


def gemeskut(h, k=1):
    """A shadoof: the forked post, the beam with its weight, the rod over the well, and the trough. k mirrors it."""
    q, fa = city_parts(), '6a503d'
    q.tube((0,0,0),(0,0,.6*h),.03*h,fa,.024*h,5)
    for e in (-1,1):
        q.tube((0,0,.54*h),(e*.055*h,0,.68*h),.017*h,fa,n=4)
    q.tube((-.42*k*h,0,.3*h),(.62*k*h,0,h),.021*h,fa,.014*h,4)
    q.block(-.4*k*h,0,.3*h,.13*h,.08*h,.1*h,'5a4436')
    q.tube((.62*k*h,0,h),(.62*k*h,0,.12*h),.0095*h,fa,n=4)
    q.vertical(.62*k*h,0,0,.13*h,.085*h,'d8ccb6',n=8)
    q.block(.98*k*h,0,.045*h,.5*h,.09*h,.07*h,'a08a70')
    return q


def hodaly(w, l=1.1, nad='a98f68'):
    """A sheepfold: low white walls under a hipped roof of reed that nearly reaches the grass."""
    q = city_parts()
    q.block(0,0,.13,w,l,.26,'f2ebdc')
    for i in range(3):
        q.block((i-1)*.3*w,-l/2-.006,.1,.17,.012,.2,'5b4a3e')
    nyereg(q,-w/2,w/2,-l/2,l/2,.25,.52,.34*l,.34*l,nad,nad,.09,'86704f')
    return q


def csorda(name, u, d, n, seed, szin='dcd8d0', wide=1.5, deep=3., k=1., szarv=True):
    """A herd that grazes, spread over the pasture."""
    r, q = Random(seed), city_parts()
    x0, _ = ott(u,d)
    for i in range(n):
        x, y, a = x0+wide*r.uniform(-1,1), d+deep*r.uniform(-1,1), r.choice((0.,pi))+r.uniform(-.5,.5)
        f, low = Plot(q,x,y,puszta.ground(x,y)+.02,a,k), r.random() < .6
        f.block(0,0,.17,.34,.12,.13,szin)
        f.block(.2,0,.1 if low else .24,.1,.07,.08,szin)
        for e in (-.12,.12):
            f.block(e,0,.055,.035,.1,.11,'8e8780')
        if szarv:
            for e in (-1,1):
                f.tube((.2,e*.02,.13 if low else .27),(.21,e*.13,.2 if low else .37),.011,'4c443e',n=3)
    bd.put(q,name,0,0,0,haze=puszta.air(d),paint=True,sky=.1)


hid = bd.bridge(4.6,.62,'stone',spans=9,stone='f5eedf',lights=False)
for e in (-1,1):                                # the ramps
    a, b, w, h = 2.3, 3.4, .115, .57
    v = [(e*a,-w,h),(e*b,-w,0.),(e*a,-w,-.1),(e*a,w,h),(e*b,w,0.),(e*a,w,-.1)]
    hid.add(v,[(0,1,2) if e < 0 else (2,1,0),(3,5,4) if e < 0 else (4,5,3),(0,3,4,1) if e < 0 else (1,4,3,0)],'f0e8d6')
x, d = ott(-1.8,101.)
folyo = [(x-6.5,76.),(x-3.2,84.),(x-.8,92.),(x,101.),(x+.6,110.),(x+3.5,121.),(x+10.,131.)]
puszta._water(bd._walk(folyo,1.2),.62,-.12)
bd.put(hid,'Kilenclyukú híd',x,d,puszta.ground(x,d)+.1,0.,haze=.03,flood=.35,paint=True,sky=.05)
q = city_parts()                                # reeds behind the bridge
for i in range(26):
    q.block(-3.1+.25*i,look.uniform(-.1,.2),.17,.27,.3,look.uniform(.32,.46),('6f7a3c','7d8542','646f38')[i%3])
bd.put(q,'Nádas',x,d+1.1,puszta.ground(x,d+1.1)+.06,haze=.1,paint=True,sky=.05)
for name,u,d,h,k in (('Gémeskút',.95,96.,2.6,-1),('Gémeskút',8.8,98.,2.7,1),('Gémeskút',-17.2,97.,2.8,1),('Gémeskút',-2.9,126.,1.6,1),
                     ('Gémeskút',17.6,112.,2.,-1),('Gémeskút',-12.2,122.,1.8,-1)):
    x, d = ott(u,d)
    bd.put(gemeskut(h,k),name,x,d,puszta.ground(x,d)-.03,haze=.8*puszta.air(d),paint=True,sky=.1)
for u,d,w,turn in ((8.7,106.,3.,.1),(-14.6,104.,3.4,-.08),(1.2,118.,2.2,.05),(19.6,104.,3.,.1),(-19.8,118.,2.4,0.)):
    x, d = ott(u,d)
    bd.put(hodaly(w),'Hodály',x,d,puszta.ground(x,d-.5),turn,haze=.8*puszta.air(d),paint=True,sky=.1)
csorda('Szürkemarhák',-.6,90.,15,31)
csorda('Szürkemarhák',10.6,91.,13,32)
csorda('Szürkemarhák',-15.4,92.,15,33)
csorda('Racka juhok',8.4,100.,14,34,'efe8d8',1.3,1.4,.55,False)
csorda('Racka juhok',-13.2,99.,14,35,'efe8d8',1.3,1.4,.55,False)
for u,d,h,n,seed in ((5.7,150.,2.4,9,41),(-9.9,146.,2.2,8,42),(14.9,144.,2.6,11,43),(-21.4,150.,2.4,9,44)):
    r, (x,d) = Random(seed), ott(u,d)              # a village with its white church
    puszta.put(bd.church(h,wall='white',head='needle',storeys=2),x,d,.6,name='Falu',haze=.8*puszta.air(d),flood=.2,sink=-.1)
    q = city_parts()
    for i in range(n):
        a, b = x+r.uniform(-2.8,2.8), d-r.uniform(.6,3.6)
        f = Plot(q,a,b,puszta.ground(a,b),r.uniform(-.3,.3))
        hasab(f,-.3,.3,-.17,.17,-.05,.2,r.choice(('f3ebdb','ecd9b6','f3ebdb')))
        nyereg(f,-.3,.3,-.17,.17,.2,.2,m=r.choice(('b0654b','9b5743')),wall='f3ebdb',o=.04)
        puszta.tree(a+r.uniform(-.6,.6),b+r.uniform(.3,.9),r.uniform(.14,.26))
    bd.put(q,'Falu • házak',0,0,0,haze=.8*puszta.air(d),paint=True,sky=.1)
puszta.spark = lambda *at, **k: None            # no lanterns out here
puszta.fill(kinds=mezo,paving='b3ae66',lamps=0,glow=0.,leafy=.05,
            crops=('8f9a40','f9ae00','c0a84e','fbb808','f9ae00','a39e42','d0b866','788c36'))


group('16  •  A tér: burkolat, főnix, szobor, szökőkút')
p = city_parts()


def csik(t0, s0, t1, s1, w, m='Szegély', z=.012):
    """A line of light slabs between two points of the plan."""
    (a,b), (c,e) = pt(t0,s0), pt(t1,s1)
    n = w/2/hypot(c-a,e-b)
    u, v = -(e-b)*n, (c-a)*n
    p.face([(a-u,b-v,z),(c-u,e-v,z),(c+u,e+v,z),(a+u,b+v,z)],m)


for i in range(7):
    s0 = 2.6+2.4*i
    csik(-6.8 if s0 < 13.6 else -4.4,s0,5.6,s0,.08)
for i in range(5):
    csik(-5.4+2.4*i,2.6,-5.4+2.4*i,13.5 if i == 0 else 18.2,.08,z=.0125)
for t in (-2.7,2.9):
    csik(t,18.2,t,64.,.12)
for i in range(16):
    csik(-4.4,19.4+2.8*i,5.3,19.4+2.8*i,.07,z=.0125)
p.draw('Plain',0,0,0)

FONIX, KOSSUTH, KUT = (-.6,9.5), (-.9,4.9), (-.7,15.)
for name,tone in (('Mozaik kék','2f5f9f'),('Mozaik arany','edb93f'),('Mozaik piros','cf4430'),('Mozaik narancs','ef8c33'),('Mozaik zöld','5f9447'),('Mozaik fehér','f7f1e2')):
    surface(name,tone,.42)


def fonix(p, r):
    """The arms of the city in the paving: the phoenix with spread wings over the flames, on blue."""
    q = Plot(p,*pt(*FONIX),.0,tengely,r)
    def disc(a, z, m, b=0., n=40):
        for i in range(n):
            e, g = 2*pi*i/n, 2*pi*(i+1)/n
            pts = [(b*cos(e),b*sin(e),z),(a*cos(e),a*sin(e),z),(a*cos(g),a*sin(g),z),(b*cos(g),b*sin(g),z)]
            q.face(pts if b else pts[1:3]+[(0.,0.,z)],m)
    def form(points, m, z):
        q.face([(u,v,z) for u,v in points],m)
    disc(1.12,.014,'Szegély',1.)
    disc(1.,.016,'Mozaik arany',.92)
    disc(.92,.016,'Mozaik kék')
    form([(-.72,-.56),(-.4,-.8),(0.,-.9),(.4,-.8),(.72,-.56),(.4,-.5),(-.4,-.5)],'Mozaik zöld',.021)
    for i,(u,h) in enumerate(((-.42,.0),(-.24,.16),(0.,.08),(.24,.16),(.42,.0))):
        form([(u-.15,-.56),(u+.15,-.56),(u+.09,-.28),(u+.02,h),(u-.08,-.26)],'Mozaik piros' if i%2 else 'Mozaik narancs',.0235+.0015*(i%2))
    for k in (-1,1):
        for i in range(6):
            a = radians(8.+14.*i)
            l, w = (.8,.84,.82,.76,.66,.52)[i], .075
            c, e = cos(a), sin(a)
            pts = [(k*(.08+t*c-o*e),-.02+t*e+o*c) for t,o in ((0.,-.03),(.6*l,-w),(.97*l,-.5*w),(l,.0),(.9*l,w),(.5*l,w),(0.,.03))]
            form(pts if k > 0 else pts[::-1],'Mozaik arany' if i%2 == 0 else 'Mozaik narancs',.028+.0012*(5-i))
    form([(-.13,-.3),(.13,-.3),(.17,.0),(.11,.24),(.07,.44),(.17,.5),(.06,.58),(-.05,.56),(-.08,.42),(-.12,.2),(-.17,.0)],'Mozaik arany',.0385)
    form([(-.06,.6),(.0,.57),(.05,.6),(.08,.74),(.01,.66),(-.05,.76)],'Mozaik piros',.0385)


def viz(name, c, r, z, n=26):
    """A round sheet of water that the phone sets in motion."""
    pts = [xyz(*c,z)]+[xyz(c[0]+r*k/4*cos(2*pi*i/n),c[1]+r*k/4*sin(2*pi*i/n),z+.004*cos(1.7*i+2.1*k)) for k in range(1,5) for i in range(n)]
    fs = [(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+k*n+i,1+(k+1)*n+i,1+(k+1)*n+(i+1)%n,1+k*n+(i+1)%n) for k in range(3) for i in range(n)]
    mesh(name,pts,fs,'Fjord')


def alak(q, u, v, w, h, lean=0., arm=0.):
    """A bronze figure in a long coat."""
    lathe(q,u,v,[(w,.17*h),(w+.42*h,.12*h),(w+.6*h,.14*h),(w+.78*h,.13*h),(w+.84*h,.05*h),(w+.87*h,.075*h),(w+.95*h,.075*h),(w+h,.03*h)],'Bronz',8)
    if arm:
        q.tube((u+.1*h,v,w+.74*h),(u+.42*h,v-.1*h,w+(.74+arm)*h),.045*h,'Bronz',n=5)


p = city_parts()
fonix(p,1.45)
p.draw('Főnix mozaik',0,0,0)

p = city_parts()
q = Plot(p,*pt(*KOSSUTH),0.,tengely)                               # Kossuth among his men, on a stepped base
for i,(w,h) in enumerate(((2.1,.07),(1.7,.14),(1.3,.24))):
    q.block(0.,0.,h/2,w,.8*w,h,'Szegély')
lathe(q,0.,0.,[(.24,.42),(.34,.36),(.9,.3),(.96,.38),(1.02,.38)],'Lábazat',4,pi/4)
alak(q,0.,0.,1.02,.62,arm=.3)
for u,v,h in ((-.5,-.2,.42),(.5,-.24,.44),(-.12,-.42,.4),(.36,.26,.42),(-.42,.24,.42)):
    alak(q,u,v,.24,h,arm=.16 if u > 0 else 0.)
p.draw('Kossuth-szobor',0,0,0)

surface('Hab','eef5f5',.3)
p = city_parts()
q = Plot(p,*pt(*KUT),0.,tengely)
lathe(q,0.,0.,[(0.,1.36),(.1,1.36),(.105,1.24),(.24,1.24),(.27,1.28),(.31,1.28),(.31,1.1),(.12,1.08)],'Szegély',28,caps=False)
lathe(q,0.,0.,[(.1,.34),(.34,.3),(.42,.44),(.46,.44),(.44,.12),(.8,.09),(.86,.24),(.89,.24),(.87,.05)],'Lábazat',12)
for i in range(12):                                                # jets that bend inwards
    a = 2*pi*i/12
    way = [(1.*cos(a)*k,1.*sin(a)*k,h) for k,h in ((1.,.24),(.86,.52),(.7,.62),(.56,.55),(.47,.4))]
    for (b,c) in zip(way,way[1:]):
        q.tube(b,c,.016,'Hab',n=4)
for i in range(8):
    a = 2*pi*i/8
    q.tube((.22*cos(a),.22*sin(a),.87),(.36*cos(a),.36*sin(a),.47),.014,'Hab',n=4)
q.vertical(0.,0.,.87,1.3,.03,'Hab',.008,5)
p.draw('Szökőkút',0,0,0)
viz('Szökőkút • víz',pt(*KUT),1.1,.235)

# The garden before the museum: a long pool, a forecourt and the four bronzes of Medgyessy.
def kert(points, z, m, name='Plain'):
    lap(name,[muzeum.point(u,v)[:2] for u,v in points],z,m)


kert([(-15.,-28.),(15.,-28.),(15.,-6.),(-15.,-6.)],.035,'Sétány')
p = city_parts()
q = Plot(muzeum,0.,0.,0.)
q.into = Plot(p,*muzeum.at,radians(26.),.168)
for u0,u1,v0,v1 in ((-10.,10.,-22.,-21.2),(-10.,10.,-12.8,-12.),(-10.,-9.2,-21.2,-12.8),(9.2,10.,-21.2,-12.8)):
    hasab(q,u0,u1,v0,v1,0.,1.1,'Szegély')
for u in (-12.6,12.6):
    for v in (-10.,-24.):
        q.block(u,v,1.,3.4,1.7,2.,'Szegély')
        q.tube((u-1.2,v,2.6),(u+.5,v,2.9),.62,'Bronz',.5,6)
        q.tube((u+.4,v,2.8),(u+.9,v,4.4),.5,'Bronz',.42,6)
        q.tube((u+.9,v,4.4),(u+1.,v,5.3),.36,'Bronz',.3,6)
for i in range(7):
    q.vertical(-7.5+2.5*i,-17.,.7,3.2,.12,'Hab',.05,5)
p.draw('Déri tér',0,0,0)
grid_mesh('Déri tér • medence',24,10,lambda i,j: xyz(*muzeum.point(-9.2+18.4*i/24,-21.2+8.4*j/10)[:2],.14+.004*cos(1.9*i+2.3*j)),'Fjord')


def ut(points, w, m='Sétány', z=.034, name='Allée'):
    """A walk through the garden."""
    p, way = city_parts(), bd._walk(points,.6)
    edge = [[(x+s*v*w/2,d-s*u*w/2,z) for s in (-1,1)] for x,d,u,v in way]
    for (a,b),(c,e) in zip(edge,edge[1:]):
        p.face([a,b,e,c],m)
    p.draw(name,0,0,0)


a, b = muzeum.point(15.,-18.)[:2], muzeum.point(-4.,-28.)[:2]
ut([a,(-9.4,-.4),(-7.,-1.6)],.7)
ut([(-9.4,-.6),(-8.6,4.),(-7.4,8.)],.6,z=.036)
ut([b,(-12.4,-6.6),pt(-12.,12.3)],.7,z=.038)
ut([(-12.4,-6.6),(-9.,-6.4),(-6.6,-7.2)],.6,z=.036)


group('17  •  Villamos')
VAGANY = [pt(.5,66.),pt(.5,46.),pt(.5,26.),pt(1.,18.),pt(2.4,11.),(4.5,-3.6),(5.55,1.8),(6.05,6.),(6.5,near)]
sin_ = [(x,d) for x,d,_,_ in bd._walk(VAGANY,.7)]
road, wire = city_parts(), city_parts()
tramway(road,wire,sin_,[(s*.42,.006,.52,'Térkő sötét') for s in (-1,1)]+[(s*.42+e*.1,.016,.03,'Vas') for s in (-1,1) for e in (-1,1)],(-.42,.42),.98,wire_mat='Vas',wire_radius=.005)
road.draw('Road bed',0,0,0)


def palya(l):
    """A point of the tram line, l metres from its near end, and its bearing."""
    for (a,b),(c,e) in zip(sin_,sin_[1:]):
        n = hypot(c-a,e-b)
        if l < n:
            return a+(c-a)*l/n, b+(e-b)*l/n, atan2(e-b,c-a)
        l -= n
    return *sin_[-1], pi/2


hossz = sum(hypot(c-a,e-b) for (a,b),(c,e) in zip(sin_,sin_[1:]))
for i in range(int(hossz/4.6)):
    x, d, a = palya(1.8+4.6*i)
    q = Plot(wire,x,d,0.,a)
    for s in (-1,1):
        q.vertical(0.,s*1.05,0.,1.12,.02,'Vas',.014,5)
        q.tube((0.,s*1.05,1.06),(0.,s*.42,.99),.009,'Vas',n=4)
        plots.reserve(*q.point(0.,s*1.05)[:2],.2,.2,fixed=True)
wire.draw('Villamos • vezeték',0,0,0)


def villamos(p, l, side=1, n=5, seg=.72, k=1.2, low='edb12f', high='f5f1e6'):
    """A low-floor tram of five parts that follows the bends of the line."""
    w = .125
    for i in range(n):
        x, d, a = palya(l+k*seg*(i-(n-1)/2))
        q = Plot(p,x-side*.42*sin(a),d+side*.42*cos(a),.02,a,k)
        lo, hi = -seg/2+.015, seg/2-.015
        nose0, nose1 = .1*(i == 0), .1*(i == n-1)
        for z0,z1,out,m,cut in ((.03,.07,.94,'Vas',0.),(.07,.17,1.,low,0.),(.17,.29,.985,'honey' if i%2 else 'cool',.6),(.29,.335,1.,low,1.),(.335,.385,.8,high,1.)):
            a0, a1 = lo+nose0*(z0 > .1)*cut, hi-nose1*(z0 > .1)*cut
            rings(q,[[(a0,-w*out,z),(a1,-w*out,z),(a1,w*out,z),(a0,w*out,z)] for z in (z0,z1)],m)
        for t in (.22,.5,.78):
            for s in (-1,1):
                q.block(lo+(hi-lo)*t,s*w,.23,.03,.012,.12,low)
        if i < n-1:
            q.block(hi+.015,0.,.19,.05,.2,.24,'Vas')
        if i == n//2:
            q.tube((-.05,0.,.385),(.1,0.,.56),.008,'Vas',n=4)
            q.tube((.1,0.,.56),(-.02,0.,.76),.008,'Vas',n=4)
            q.block(-.02,0.,.77,.03,.22,.012,'Vas')
        for e,m in ((-1,i == 0),(1,i == n-1)):
            if m:
                q.block(e*seg/2,0.,.12,.02,.16,.03,'opal')


p = city_parts()
villamos(p,22.,1)
villamos(p,57.,-1)
p.draw('Villamosok',0,0,0)


group('18  •  Fák és virágok')
lombok = [foliage('Lomb '+h,h) for h in ('476f33','5f8d3c','7aa545','96b852','b2c466','43692f','d0b254','8fa54a','a9ba5e')]


class Liget:
    """Broadleaf trees. Lobes of overlapping leaves close round a dark core."""
    def __init__(self, name, breeze=.34):
        self.name, self.breeze, self.leaves, self.wood = name, breeze, Batch(lombok), city_parts()

    def fa(self, x, d, h, r, *, n=230, tones=(1,1,2,2,3), z=None, trunk=.2):
        look = Random(round(x*971)+round(d*389))
        z = talaj(x,d)+.02 if z is None else z
        span = TreeSpan(x,d,z,self.leaves)
        self.wood.vertical(x,d,z-.05,z+.56*h,.028*h+.008,'Bark',.018*h,5)
        middle, tall, first = z+h*(1+trunk)/2, h*(1-trunk)/2, look.uniform(0,pi)
        lobes = [(0.,0.,-.1,.72),(look.uniform(-.2,.2),look.uniform(-.2,.2),.5,.5)]
        for j in range(6):
            a, o = first+j*pi/3+look.uniform(-.3,.3), look.uniform(.42,.62)
            lobes.append((o*cos(a),o*sin(a),look.uniform(-.42,.24),look.uniform(.38,.58)))
        total = sum(q*q for *_,q in lobes)
        for a,b,c_,q in lobes:
            m, spin = max(8,round(n*q*q/total)), look.uniform(0,2*pi)
            for j in range(m):
                s = 1-1.7*(j+.5)/m
                e, t = sqrt(1-s*s), spin+2.39996*j
                o, f = Vector((e*cos(t),e*sin(t),s)), q*look.uniform(.86,1.1)
                at = Vector((x+(a+o.x*f)*r,d+(b+o.y*f)*r,middle+(c_+o.z*f)*tall))
                side = Vector((-sin(t),cos(t),0))
                along = side.lerp(o.cross(side),look.random())
                along = (along+o*look.uniform(-.34,.34)).normalized()
                wide = (o.cross(along)+o*look.uniform(-.3,.3)).normalized()
                l = r*look.uniform(.1,.165)*(260/n)**.42
                tone = 0 if s < -.2 and look.random() < .6 else look.choice(tones)
                self.leaves.face([xyz(*(at+w)) for w in (-along*l,wide*l*.62,along*l,-wide*l*.62)],tone)
        # The core keeps the light from shining straight through the crown.
        core = [[(x+r*q*cos(j*pi/3),d+r*q*sin(j*pi/3),middle+tall*c_) for j in range(6)] for c_,q in ((-.8,.36),(-.15,.74),(.6,.42))]
        for low,high in zip(core,core[1:]):
            for j in range(6):
                self.leaves.face([xyz(*w) for w in (low[j],low[(j+1)%6],high[(j+1)%6],high[j])],5)
        self.leaves.face([xyz(*w) for w in core[2]],5)
        span.finish()

    def done(self):
        ob = self.leaves.flush(self.name)
        ob['breeze'] = self.breeze
        self.wood.draw('Fatörzsek',0,0,0)


arnyalat = ((1,1,2),(1,2,2,3),(2,2,3),(1,2,3),(0,1,1,2))
utcai = Liget('Lime avenue')
for t,s0,s1 in ((-2.95,20.4,62.),(3.75,19.4,62.)):
    for i in range(int((s1-s0)/2.8)):
        s = s0+2.8*i
        h = look.uniform(1.35,1.7)
        utcai.fa(*pt(t,s),h,h*look.uniform(.36,.42),n=520,z=.0,trunk=.26,tones=look.choice(((1,2,2,3),(2,2,3,3),(1,1,2,2),(2,3,3,4))))
for i in range(5):
    h = look.uniform(1.4,1.7)
    utcai.fa(*pt(-6.2,3.9+2.05*i),h,.4*h,n=520,z=.0,trunk=.26,tones=(1,2,2,3))
for x,d in ((7.6,-.4),(8.,2.4),(4.1,8.6),(4.3,11.2),(7.9,5.4),(8.3,8.)):
    utcai.fa(x,d,1.6,.64,n=420,z=.0,trunk=.26,tones=(1,2,2,3))
utcai.done()

kerti = Liget('Museum gardens')
for u,v in ((-15.,-6.),(15.,-6.),(-15.,-28.),(15.,-28.),(0.,-17.)):
    x, d, _ = muzeum.point(u,v)
    plots.reserve(x,d,1.2,1.2,fixed=True)
x, d, _ = muzeum.point(0.,-16.)
plots.reserve(x,d,5.6,4.6,radians(26.),fixed=True)
for x,d,w in ((-9.4,-.5,.8),(-8.2,-1.2,.8),(-8.7,3.,.8),(-7.9,6.6,.8),(-10.8,-6.5,.9),(-8.4,-6.8,.9),(-12.4,-7.2,.8),(-13.1,-9.4,.8),(-13.4,-11.6,.8)):
    plots.reserve(x,d,w,w,fixed=True)
for i in range(1500):
    x, d = look.uniform(-26.,-6.8), look.uniform(-15.,11.)
    if d < pt(-34.,12.4)[1]+(x+34.8)*tan(tengely)+.7:
        continue
    if x > -16. and -4.4 < d < 2. and look.random() < .8:          # the lawn before the museum stays open
        continue
    r = look.uniform(.62,1.02)
    if plots.fits(x,d,1.5*r,1.5*r):
        plots.reserve(x,d,1.5*r,1.5*r,fixed=True)
        kerti.fa(x,d,r*look.uniform(2.,2.5),r,n=round(420*r+80),tones=look.choice(arnyalat+((2,3,6),)))
for x,d,h in ((-5.6,8.6,1.5),(-3.6,9.6,1.3),(.9,9.4,1.4),(2.4,10.4,1.5),(-1.6,10.6,1.2)):
    kerti.fa(x,d,h,.42*h,n=360,tones=(1,2,2,3))
kerti.done()

udvari = Liget('Courtyard trees')
for a,b,c_,e in udvarok:
    for _ in range(46):
        m, f = look.uniform(.08,.92), look.uniform(.08,.92)
        x, d = ((a[i]*(1-m)+b[i]*m)*(1-f)+(e[i]*(1-m)+c_[i]*m)*f for i in (0,1))
        if abs(x) < 23 and plots.fits(x,d,.8,.8):
            plots.reserve(x,d,.8,.8,fixed=True)
            udvari.fa(x,d,look.uniform(1.2,1.9),look.uniform(.46,.68),n=230,tones=look.choice(arnyalat+((2,3,6),)))
for t,s in ((-9.6,35.),(-12.4,35.4),(-15.2,35.8),(-9.,42.),(-11.6,42.2),(-14.2,41.6),(-15.6,38.6),(-4.9,35.6),(-4.8,41.8)):
    h = look.uniform(1.5,2.)
    udvari.fa(*pt(t,s),h,.42*h,n=420,z=.0,trunk=.24,tones=look.choice(((1,2,2,3),(2,2,3,3))))
for t0,t1,s in ((-34.,-6.4,13.1),(-34.,-19.,26.),(-17.,-8.2,25.9),(-34.,-17.,35.9),(-17.4,-8.,43.9)):
    for i in range(int((t1-t0)/2.6)):
        x, d = pt(t0+2.6*i+look.uniform(-.2,.2),s)
        if abs(x) < 23 and plots.fits(x,d,.4,.4):
            udvari.fa(x,d,look.uniform(1.,1.3),look.uniform(.36,.46),n=170,z=.0,trunk=.3,tones=look.choice(((1,2,2,3),(2,2,3,3))))
udvari.done()

viragok = []
for tone,shade in (('d8433a','96292a'),('f2c13a','c98a22'),('3f63b0','2a4484'),('f6f1e6','cfd3b0'),('e0709a','a9446c'),('e8823a','b3551f')):
    viragok.append('Virág '+tone)
    surface(viragok[-1],tone,.85,texture=(shade,(9.,9.,9.),.04))
p = city_parts()


def agyas(x, d, r, tones, z=0.):
    """A round bed in rings."""
    for k,(a,b,h) in enumerate(((1.,.82,.07),(.8,.5,.11),(.48,.16,.16))):
        rings(p,[[(x+r*c_*cos(i*pi/9),d+r*c_*sin(i*pi/9),z+w) for i in range(18)] for w,c_ in ((0.,a),(h,a),(h+.03,b))],tones[k])


def iv(x, d, r0, r1, a0, a1, h, m, n=14, z=0.):
    """A curved strip of planting between two radii."""
    for i in range(n):
        a, b = (radians(a0+(a1-a0)*(i+j)/n)+tengely for j in (0,1))
        v = [(x+r*cos(e),d+r*sin(e),w) for w in (z,z+h) for r,e in ((r0,a),(r1,a),(r1,b),(r0,b))]
        p.add(v,[(4,5,6,7),(1,2,6,5),(3,0,4,7)]+[(0,1,5,4)]*(i == 0)+[(2,3,7,6)]*(i == n-1),m)


for side in (0.,180.):                                             # two crescents round the statue
    x, d = pt(*KOSSUTH)
    for a,b,h,m in ((1.5,1.62,.12,'Sövény'),(2.18,2.3,.12,'Sövény')):
        iv(x,d,a,b,side-62.,side+62.,h,m)
    for k in range(6):
        iv(x,d,1.62,2.18,side-62.+124.*k/6,side-62.+124.*(k+1)/6,.13+.02*(k%2),viragok[(k if side else 5-k)%6],4)
for t in (-2.95,3.75):                                             # planters between the street trees
    for i in range(14):
        q = Plot(p,*pt(t,21.6+2.8*i),0.,tengely)
        q.block(0.,0.,.09,.34,1.1,.18,'Szegély')
        q.block(0.,0.,.2,.28,1.02,.1,viragok[i%6])
p.draw('Virágágyak',0,0,0)


group('19  •  Teraszok, autók, emberek')
p = city_parts()


def ernyo(x, d, tone, r=.27, z=.0):
    p.vertical(x,d,z,z+.42,.012,'Vas',n=4)
    lathe(p,x,d,[(z+.34,r),(z+.36,r),(z+.48,.02)],tone,8)
    lathe(p,x,d,[(z,.03),(z+.13,.03),(z+.135,.11),(z+.15,.11)],'Fehér',6)
    for k in range(3):
        p.block(x+.19*cos(2.1*k+d),d+.19*sin(2.1*k+d),z+.045,.075,.075,.09,'timber')


for t,s0,s1,step,tones in ((4.95,6.6,17.2,.72,('f3ead6','c9402f')),(4.35,6.9,17.4,.72,('f3ead6','f3ead6')),(4.75,20.4,23.8,.7,('2f6a58','f3ead6')),
                           (4.75,30.,33.6,.7,('e0a63e','f3ead6')),(4.75,43.,47.2,.7,('c9402f','f3ead6')),(-3.85,17.,24.,.72,('3f63b0','f3ead6')),
                           (-3.85,27.2,33.2,.72,('f3ead6','e0a63e')),(-3.85,45.4,52.,.72,('2f6a58','f3ead6'))):
    for i in range(int((s1-s0)/step)):
        ernyo(*pt(t+.1*(i%2),s0+step*i),tones[i%2],.26)
for i in range(18):                                                # benches along the street and round the square
    for t in (-2.2,3.05):
        q = Plot(p,*pt(t,20.2+2.4*i),0.,tengely+(pi/2 if t < 0 else -pi/2))
        q.block(0,0,.075,.34,.09,.02,'timber')
        q.block(0,.05,.14,.34,.015,.07,'timber')
        for u in (-.12,.12):
            q.block(u,.01,.035,.02,.09,.07,'Vas')
p.draw('Teraszok és padok',0,0,0)


def auto(p, x, d, a, paint, k=1.4, z=.0):
    q = Plot(p,x,d,z,a,k)
    rings(q,[[(x*c,y*c,z) for x,y in ((-.2,-.08),(.2,-.08),(.2,.08),(-.2,.08))] for z,c in ((.03,.94),(.06,1.),(.1,.98))],paint)
    rings(q,[[(x,y,z) for x,y in r] for z,r in ((.1,((-.15,-.07),(.09,-.07),(.09,.07),(-.15,.07))),(.155,((-.11,-.058),(.03,-.058),(.03,.058),(-.11,.058))))],'cool')
    q.block(-.04,0,.158,.14,.11,.008,paint)
    q.block(0,0,.03,.31,.17,.05,'Vas')
    for y in (-.05,.05):
        q.block(.198,y,.075,.012,.03,.022,'opal')
        q.block(-.198,y,.075,.012,.03,.022,'c0392b')


fenyezes = ('b8322b','e8e4dc','31475f','8d959c','2c3136','d9a43a','5f7f8c','efece6','f4f1ea','6f1f24')
p = city_parts()
for i in range(34):
    t = -33.+1.35*i+look.uniform(-.4,.4)
    if -34 < t < -6. and i%5:
        x, d = pt(t,14.2+.36*(-1)**i)
        if abs(x) < 23:
            auto(p,x,d,tengely+(0. if i%2 else pi),look.choice(fenyezes))
for i in range(15):
    x = 9.4+1.25*i+look.uniform(-.3,.3)
    auto(p,x,-2.3+.205*(x-9.4)+.38*(-1)**i,tengely+(0. if i%2 == 0 else pi),look.choice(fenyezes))
for t0,s in ((-24.,25.85),(-20.,25.6),(-14.,25.9),(-10.,25.6),(-22.,43.9),(-17.6,43.9),(-13.,43.6),(-9.,44.),(7.4,35.3),(9.8,35.7),(12.4,35.3),(-31.,26.2),(-28.,36.8)):
    auto(p,*pt(t0,s),tengely+look.choice((0.,pi)),look.choice(fenyezes))
for i in range(16):
    s = 17.+2.6*i
    for t in (-17.9,16.1):
        x, d = pt(t+look.choice((-.28,.28)),s)
        if look.random() < .6 and abs(x) < 22:
            auto(p,x,d,tengely+pi/2+look.choice((0.,pi)),look.choice(fenyezes))
p.draw('Autók',0,0,0)

ruhak = ['b8433a','2f4d6e','e8dcc4','6b7f4f','c98d3a','7a4a68','3b3f46','d9d4c8','4f8a8b','a35a3a']
nep = []
for i in range(120):
    t, s = look.uniform(-4.,5.), look.uniform(2.2,58.)
    if s < 13. and look.random() < .5:
        t = look.uniform(-6.4,4.)
    x, d = pt(t,s)
    if min(abs(t-.5),hypot(t-FONIX[0],s-FONIX[1])-1.2,hypot(t-KUT[0],s-KUT[1])-1.4,hypot(t-KOSSUTH[0],s-KOSSUTH[1])-2.1) < .45 or min(hypot(x-a,d-b) for a,b in sin_) < 1.:
        continue
    nep.append((x,d,.0,look.choice((1,2,2,3))))
nep += [(*pt(KUT[0]+1.75*cos(a),KUT[1]+1.75*sin(a)),.0,n) for a,n in ((.4,2),(1.6,3),(2.7,2),(3.9,2),(5.2,3))]
nep += [(*pt(FONIX[0]+1.8*cos(a),FONIX[1]+1.8*sin(a)),.0,n) for a,n in ((.2,3),(2.3,2),(4.1,3),(5.4,2))]
nep += [(*templom.point(u,v)[:2],.0,n) for u,v,n in ((-3.,-9.,2),(4.,-8.,3),(11.,-7.,2),(-14.,-6.,2),(18.,-6.,1))]
strollers('Emberek',51,nep,ruhak,.27)
strollers('Emberek • kert',52,[(*muzeum.point(u,v)[:2],.035,n) for u,v,n in ((-12.,-17.,2),(12.,-16.,3),(3.,-25.,2),(-5.,-9.,2),(6.,-8.,1),(0.,-26.,2))]+
          [(-8.4,-1.1,.035,2),(-8.8,2.6,.035,2),(-11.,-6.5,.035,3),(-7.7,6.,.035,1)],ruhak,.27)


group('20  •  Lámpák')
oszlopok = city_parts()


def kandelaber(x, d, power=0., h=.86, arms=2, z=None, tint='ffbd74'):
    """A cast-iron lantern with one or two globes. Only those with power light the ground."""
    z = talaj(x,d) if z is None else z
    q = Plot(oszlopok,x,d,z,tengely)
    lathe(q,0,0,[(-.03,.05),(.08,.024),(h,.014)],'Vas',5)
    for s in ((-1,1) if arms == 2 else (0,)):
        if s:
            q.tube((0,0,h-.06),(s*.12,0,h),.01,'Vas',n=4)
        lathe(q,s*.12,0,[(h,.022),(h+.05,.056),(h+.11,.05),(h+.145,.01)],'opal',6)
    if power:
        lamp('Kandeláber',xyz(x,d,z+h+.2),power,.08,tint)


for i in range(16):
    for t in (-1.75,2.65):
        s = 19.6+2.8*i
        kandelaber(*pt(t,s),19.+.12*s if (i+(t > 0))%2 == 0 and s < 58 else 0.)
for t,s,power in ((-5.2,3.6,16.),(-5.2,7.6,0.),(-5.2,11.6,16.),(-3.,3.,0.),(1.6,2.8,16.),(2.9,16.6,17.),(-3.2,17.,15.),(3.9,9.4,16.),(3.9,13.,0.),(3.3,5.4,0.),(-2.9,12.4,15.)):
    kandelaber(*pt(t,s),power)
for x,d,power in ((-9.8,-1.2,13.),(-12.,-6.2,13.),(-8.3,5.4,12.),(-17.4,-5.6,12.),(-20.4,-2.4,12.),(7.4,1.4,12.),(7.8,7.2,12.),(4.6,6.4,12.),(-5.6,10.6,10.),(.4,11.4,10.)):
    kandelaber(x,d,power,.8,1)
for t,s in ((-28.,13.6),(-20.,13.6),(-12.,13.6),(-17.9,20.),(-17.9,30.6),(-22.,35.8),(-12.,43.7),(-20.,44.),(-26.4,31.),(-17.9,50.),(7.6,35.6),(12.6,35.6),(16.1,24.),(16.1,12.),(16.1,42.)):
    if abs(pt(t,s)[0]) < 22:
        kandelaber(*pt(t,s),12.,.9,1)
for x in (11.,15.5,20.):
    kandelaber(x,-1.7+.205*(x-9.4),13.,.9,1)
oszlopok.draw('Kandeláberek',0,0,0)


def spot(name, a, b, power, wide, tint='ffc684'):
    """A floodlight from a to b. Bright at night and dusk, dark by day."""
    ob = lamp(name,xyz(*a),power,wide,tint,xyz(*b))
    for frame,phase in moments:
        key(ob.data,'energy',power*dict(day=.0,dawn=.35,evening=.1,dusk=.75,night=1.)[phase],frame)


for a,b,power,wide in (((-22.,-22.,1.),(-20.,0.,16.),70,.8),((22.,-22.,1.),(20.,0.,16.),70,.8),((0.,-26.,1.),(0.,0.,18.),80,.9),((-10.,-22.,1.),(-8.,0.,20.),40,.7),((10.,-22.,1.),(8.,0.,20.),40,.7),
                       ((-21.5,-7.,22.),(-21.5,4.,44.),26,.4),((21.5,-7.,22.),(21.5,4.,44.),26,.4),((-42.,4.,1.),(-28.,5.,20.),40,.7),((-34.,4.8,24.),(-22.,4.8,46.),20,.4)):
    spot('Nagytemplom • fényszóró',templom.point(*a),templom.point(*b),power,wide)
for a,b,power in (((-14.,-20.,1.),(-16.,-7.,8.),26),((-28.,-20.,1.),(-26.,-7.,8.),26),((6.,-16.,1.),(0.,-4.,20.),34),((3.,-9.,25.),(0.,-4.,34.),12)):
    spot('Kistemplom • fényszóró',kis.point(*a),kis.point(*b),power,.6)
for u in (-16.,0.,16.):
    spot('Déri Múzeum • fényszóró',muzeum.point(u,-12.,.5),muzeum.point(u,0.,8.),18,.5)
for s in (8.,12.,16.):
    spot('Aranybika • fényszóró',(*pt(3.8,s),.2),(*pt(5.7,s-.3),3.),22,.7)
