"""Rzeszów. The Lubomirski Castle beyond the Revolutionary Act monument, looking south-south-east at bearing 158 degrees.

The viewer hovers north of the monument. Aleja Cieplińskiego comes in at the lower left and runs south, that is to the right, towards
the castle, whose gate tower stands on the west wing: its front looks to the right (285 degrees) into the evening sun, the north
wing to the left. East is on the left, so the order from the right is castle, monument, Bernardine church and gardens, parish church,
town hall with the market square. Behind the left bastion stand the two towers of Olszynki Park on the near bank of the Wisłok. The
river comes from the reservoir, which lies upstream to the south and so behind the castle to the right, with its rowers and sails,
and leaves the picture on the left under the castle bridge. Beyond the water stand the slabs of Nowe Miasto and the cathedral, then
the foothills with their strip fields and wooden churches, and in very clear air the Bieszczady (Tarnica 154 degrees, 119 km).
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 17., 190., 4.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,6.,3.))
eye = 0., -distance*cos(tilt)

import backdrop as bd  # reads the camera above
import numpy as np
from city_plots import Plots
from civic import lathe, polygon, rings, strollers, tricolour
from hillside import Batch, TreeSpan, color, foliage, key, moments, sunrise, sunset

los, plots = Random(1354), Plots()
siatka = radians(-22.)                      # the streets run north to south, away from the viewer to the right
rog0 = -3.6, -27.5                          # the crossing of the two avenues in front of the monument
gs, gc = sin(siatka), cos(siatka)

for name,tone,shade in (
        ('Tynk','f1e2c3','d3c09a'), ('Tynk biały','f8f3e7','ddd4c2'), ('Tynk żółty','ecca86','cfab5e'), ('Tynk różowy','dfae98','c08d76'),
        ('Tynk zielony','c3ccab','a1ac87'), ('Tynk szary','cbc7bf','a9a49b'), ('Tynk piaskowy','dfcaa1','c0a677'), ('Tynk ceglany','cf9474','a86f52'),
        ('Tynk błękitny','b7c7cf','92a5b0'), ('Kamień','ddd2bd','bbae97'), ('Cokół','b0a698','928879'),
        ('Asfalt','75727a','5d5b63'), ('Kostka','a39789','8a7f73'), ('Chodnik','c0b6a8','a3998b'), ('Bruk','ccbfa9','aea08b'), ('Żwir','dccca9','c3ad86'),
        ('Trawa','829f55','5f8240'), ('Łąka','88a656','66873f'), ('Papa','8b878c','706c72'),
        ('Blacha','7d8993','626d77'), ('Blacha brązowa','75574b','5a4138'), ('Blacha zielona','6c9280','507566')):
    surface(name,tone,.76,texture=(shade,(2.6,2.8,3.1),.01))
for name,tone,shade in (('Dachówka','bb6340','8b4530'), ('Dachówka stara','9d5d45','733f30'), ('Dachówka jasna','c97e57','a35e3f'), ('Dachówka brązowa','875a4a','633f34')):
    city_pantiles(name,tone,shade,rib=.1,course=.055)
city_bond(surface('Cegła','a9593e',.8,texture=('813d2b',(3.,3.,3.),.01)))
city_bond(surface('Mur zamku','cdc0a8',.86,texture=('a4967d',(2.2,2.2,2.6),.014)),True)
city_paving(surface('Płyty','d6c7ae',.78,texture=('bda98d',(2.6,2.8,3.1),.008)),.3,.3,siatka)
surface('Beton','d2cdc2',.84,texture=('aca69a',(1.4,1.4,2.2),.02))
surface('Beton ciemny','a8a297',.85,texture=('857f75',(2.,2.,2.),.02))
surface('Miedź','6f9f8c',.5,.2,('4f7c6b',(3.1,3.3,1.4),.012))
surface('Hełm','5d7f72',.45,.3,('40594f',(3.1,3.3,1.4),.01))
surface('Złoto','f0c25e',.28,.7)
surface('Żelazo','2f3438',.45,.4)
surface('Stal','dfe3e5',.35,.4)
surface('Brąz','5d4d3a',.42,.5,('382f26',(3.,3.,2.),.012))
surface('Żywopłot','47752f',.85,texture=('305720',(7.,7.,7.),.03))
tynki = ('Tynk','Tynk żółty','Tynk biały','Tynk różowy','Tynk','Tynk piaskowy','Tynk zielony','Tynk szary','Tynk ceglany','Tynk biały','Tynk błękitny')
dachy = ('Dachówka','Dachówka stara','Dachówka','Blacha','Dachówka jasna','Dachówka brązowa','Dachówka stara','Blacha brązowa')
szyby = ('cool','smoke','cool','curtain','honey','cool','amber','smoke','honey')
J, K = 'Tynk biały', 'Kamień'


# --- Building blocks ---------------------------------------------------------------------------------------------------

class Rzut(city_parts):
    """Local axes inside a shared mesh: u to the right, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.k, self.a = into, (x,d,z), scale, turn+getattr(into,'a',0.)
        self.c, self.s = cos(turn)*scale, sin(turn)*scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Rzut) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def seen(self, least=-.05):
        """Whether a wall along u can show its front, on the last tab too."""
        x, d, _ = self.point(0,0,0)
        return (sin(self.a)*(eye[0]-x)-cos(self.a)*(eye[1]-d))/hypot(eye[0]-x,eye[1]-d) > least


def bryla(q, u0, u1, v0, v1, z0, z1, m):
    q.block((u0+u1)/2,(v0+v1)/2,(z0+z1)/2,u1-u0,v1-v0,z1-z0,m)


def gzyms(q, u0, u1, v0, v1, rows, m):
    """Courses round a block. Each is (bottom, top, projection)."""
    for a,b,o in rows:
        bryla(q,u0-o,u1+o,v0-o,v1+o,a,b,m)


def sciany(q, u0, u1, v0, v1):
    """The four walls of a block as (front, width). Only those in sight."""
    for f,w in ((Rzut(q,(u0+u1)/2,v0),u1-u0),(Rzut(q,u1,(v0+v1)/2,0.,pi/2),v1-v0),
                (Rzut(q,(u0+u1)/2,v1,0.,pi),u1-u0),(Rzut(q,u0,(v0+v1)/2,0.,-pi/2),v1-v0)):
        if f.seen():
            yield f, w


def okno(f, u, z, w, h, k=.03, trim=J, glass=None, rich=False, y=0.):
    """A window in the wall at v = y. k is the width of its frame."""
    a, b = y-.38*k, y-.76*k
    f.face([(u-w/2-k,a,z-k),(u+w/2+k,a,z-k),(u+w/2+k,a,z+h+k),(u-w/2-k,a,z+h+k)],trim)
    f.face([(u-w/2,b,z),(u+w/2,b,z),(u+w/2,b,z+h),(u-w/2,b,z+h)],glass or los.choice(szyby))
    if rich:                                                       # a cornice that throws a shadow, and a bar
        e, o, c, t = w/2+1.875*k, y-2.2*k, z+h+k, z+h+2.1*k
        f.face([(u-e,o,c),(u+e,o,c),(u+e,o,t),(u-e,o,t)],trim)
        f.face([(u-e,o,t),(u+e,o,t),(u+e,y,t),(u-e,y,t)],trim)
        g = y-1.05*k
        f.face([(u-.28*k,g,z),(u+.28*k,g,z),(u+.28*k,g,z+h),(u-.28*k,g,z+h)],trim)


def luk(f, u, z, w, h, b=.4, trim=J, glass=None, n=8, bars=0, y=0.):
    """A round-arched window with a flat surround b wide."""
    def zarys(z, w, h):
        r = w/2
        return [(u-r,z),(u+r,z)]+[(u+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]
    f.face([(a,y-.3*b,c) for a,c in zarys(z-b,w+2*b,h+2*b)],trim)
    f.face([(a,y-.6*b,c) for a,c in zarys(z,w,h)],glass or los.choice(szyby))
    if bars:
        f.block(u,y-.7*b,z+h/2,.3*b,.12*b,h-.1*w,trim)
        for i in range(1,bars+1):
            f.block(u,y-.7*b,z+(h-w/2)*i/bars,w,.12*b,.24*b,trim)


def tarcza(f, u, y, z, r, m, n=16):
    f.face([(u+r*cos(2*pi*i/n),y,z+r*sin(2*pi*i/n)) for i in range(n)],m)


def dach(q, u0, u1, v0, v1, z, rise, a=0., b=0., m='Dachówka', wall='Tynk', o=.08, cap=None):
    """A roof with its ridge along u. a and b are the lengths of the hips, 0 makes a gable."""
    v, top = (v0+v1)/2, z+rise
    low = z-o*rise/((v1-v0)/2)
    A, B = (o if a else 0.), (o if b else 0.)
    e = [(u0-A,v0-o,low),(u1+B,v0-o,low),(u1+B,v1+o,low),(u0-A,v1+o,low)]
    r = [(u0+a,v,top),(u1-b,v,top)]
    q.face([e[0],e[1],r[1],r[0]],m)
    q.face([e[2],e[3],r[0],r[1]],m)
    q.face([e[1],e[2],r[1]],m if b else wall)
    q.face([e[3],e[0],r[0]],m if a else wall)
    if cap and u1-b-u0-a > .1:
        q.block((u0+a+u1-b)/2,v,top+.1*o,u1-b-u0-a+.3*o,.8*o,.7*o,cap)


def lamany(q, u0, u1, v0, v1, z, rows, m, lid=None):
    """A hipped mansard in courses of (rise, setback)."""
    def ring(up, i):
        e, g = min(i,(u1-u0)/2-.03), min(i,(v1-v0)/2-.03)          # a narrow house keeps a ridge
        return [(u0+e,v0+g,z+up),(u1-e,v0+g,z+up),(u1-e,v1-g,z+up),(u0+e,v1-g,z+up)]
    for j,((a,i),(b,o)) in enumerate(zip(rows,rows[1:])):
        lo, hi = ring(a,i), ring(b,o)
        for k in range(4):
            q.face([lo[k],lo[(k+1)%4],hi[(k+1)%4],hi[k]],lid if lid and j == len(rows)-2 else m)
    q.face(ring(*rows[-1]),lid or m)


def lukarna(q, u, v, z, w, h, deep, wall, roof, k=1., glass=None):
    """A gabled dormer whose front stands at v."""
    q.block(u,v+deep/2,z+h/2,w,deep,h,wall)
    f = Rzut(q,0.,v)
    okno(f,u,z+.12*h,.6*w,.72*h,.024*k,J,glass)
    e, up = .6*w, .5*w
    for s in (-1,1):
        a = [(u+s*e,v-.05*k,z+h-.03*k),(u,v-.05*k,z+h+up),(u,v+deep,z+h+up),(u+s*e,v+deep,z+h-.03*k)]
        q.face(a if s > 0 else a[::-1],roof)
    q.face([(u-w/2,v-.004,z+h),(u+w/2,v-.004,z+h),(u,v-.004,z+h+.83*up)],wall)


def figura(q, u, v, z, h, m=K):
    """A standing figure, for niches, cornices and pedestals."""
    lathe(q,u,v,[(z,.2*h),(z+.3*h,.16*h),(z+.62*h,.19*h),(z+.8*h,.13*h),(z+.84*h,.055*h),(z+.88*h,.085*h),(z+.96*h,.08*h),(z+h,.03*h)],m,6)


def krzyz(q, u, v, z, h, m='Złoto', r=None):
    r = r or .035*h
    q.tube((u,v,z),(u,v,z+h),r,m,n=4)
    q.tube((u-.24*h,v,z+.68*h),(u+.24*h,v,z+.68*h),r,m,n=4)


def pt(w, s):
    """w metres west of the avenue (to the right), s metres south of the crossing (away)."""
    return rog0[0]+w*gc-s*gs, rog0[1]+w*gs+s*gc


def plat(name, points, z, m):
    """A sheet of ground through (x, d) points, anticlockwise from above."""
    mesh(name,[xyz(x,d,z) for x,d in points],[tuple(range(len(points)))],m)


def pole(w0, w1, s0, s1):
    """The corners of a plot between two streets each way, anticlockwise."""
    return [pt(w0,s0),pt(w1,s0),pt(w1,s1),pt(w0,s1)]


def gladko(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


# --- The lie of the land -------------------------------------------------------------------------------------------------

M = .16                                     # metres of the model for one of the castle
zamek_x, zamek_d, zamek_a = .9, 10.2, radians(53.)
taras = 3.*M                                # height of the terrace on the bastions


def obrys(w=0.):
    """The outline of the bastions in metres, moved out by w. The gate side looks to -v."""
    a, b, c, e, t = 35., 23., 40., 25.6, 45.
    plan = [(-b,-a),(b,-a),(e,-c),(t,-t),(c,-e),(a,-b),(a,b),(c,e),(t,t),(e,c),(b,a),(-b,a),(-e,c),(-t,t),(-c,e),(-a,b),(-a,-b),(-c,-e),(-t,-t),(-e,-c)]
    out = []
    for (a,b),(c,e),(f,g) in zip(plan[-1:]+plan[:-1],plan,plan[1:]+plan[:1]):
        l, m = hypot(c-a,e-b), hypot(f-c,g-e)
        p, r = ((e-b)/l,-(c-a)/l), ((g-e)/m,-(f-c)/m)
        k = 1+p[0]*r[0]+p[1]*r[1]
        out.append((c+w*(p[0]+r[0])/k,e+w*(p[1]+r[1])/k))
    return out


zp = city_parts()
zamek = Rzut(zp,zamek_x,zamek_d,taras,zamek_a,M)
mur = [zamek.point(u,v)[:2] for u,v in obrys()]


def od_muru(x, d):
    """Distance from the castle's walls, 0 inside."""
    inside, best = False, 1e9
    for (a,b),(c,e) in zip(mur,mur[1:]+mur[:1]):
        if (b > d) != (e > d) and x < a+(d-b)*(c-a)/(e-b):
            inside = not inside
        u, v = c-a, e-b
        t = min(1.,max(0.,((x-a)*u+(d-b)*v)/(u*u+v*v)))
        best = min(best,hypot(x-a-t*u,d-b-t*v))
    return 0. if inside else best


town = bd.City('Rzeszów',1354,near=10.,far=92.,top=.43,level=0.,turn=siatka,shrink=.42,cell=(7.2,6.),storey=.33,
               pitch=.25,street=.5,haze=(.03,.44),paint=66.,start=-2.6)
lens = town.lens

NURT = [(-46.,3.),(-32.,6.4),(-22.,9.6),(-14.6,14.8),(-8.,21.8),(-2.,27.8),(4.,32.8)]       # the Wisłok, upstream to the right
BLIZEJ = [(1.,32.),(5.,26.4),(9.,22.8),(14.,21.),(20.,21.6),(28.,25.),(46.,32.)]         # near and far shore of the reservoir
DALEJ = [(1.,36.),(5.,44.),(9.,49.),(14.,53.),(20.,55.6),(28.,57.6),(46.,59.)]


def wzdluz(points, x):
    """A smooth line through (x, d) points."""
    if x <= points[0][0]:
        return points[0][1]
    for (a,b),(c,e) in zip(points,points[1:]):
        if x <= c:
            return b+(e-b)*(.5*(x-a)/(c-a)+.5*gladko((x-a)/(c-a)))
    return points[-1][1]


def szeroko(d):
    return 2.9-.012*max(0.,d-10.)


def lad(x, d):
    """Distance from the water, negative on it."""
    r, _, b = bd._apart(NURT,x,d)
    return min(r-szeroko(b),max(wzdluz(BLIZEJ,x)-d,d-wzdluz(DALEJ,x),2.-x))


town.ground = lambda x,d: town.base(d)
grunt = town.base


def teren(x, d):
    """The ground of the near streets, with the dry moat of the castle."""
    r = od_muru(x,d)
    return grunt(d)-(.3*gladko((2.5-r)/.8) if r < 2.5 else 0.)


group('09  •  Teren')


TRAWNIK = 4.2                               # how far the lawns reach out from the castle's walls


def scisnij(x, d, miara, granica):
    """The point itself, or the nearest one inside the limit of a distance field, so that lawns end in a smooth line."""
    for _ in range(3):
        r = miara(x,d)-granica
        if r <= .002:
            break
        a, b = (miara(x+.02,d)-miara(x-.02,d))/.04, (miara(x,d+.02)-miara(x,d-.02))/.04
        l = max(.2,a*a+b*b)
        x, d = x-r*a/l, d-r*b/l
    return x, d


def podloze():
    """Streets everywhere except in the moat, and the lawns round the castle. Nothing may share the level of the kit's streets."""
    p, q = city_parts(), city_parts()
    for i in range(-32,32):
        for j in range(-52,20):
            c = [(i+a,j+b) for a,b in ((0,0),(1,0),(1,1),(0,1))]
            if min(od_muru(*e) for e in c) < 2.7 or min(lad(*e) for e in c) < 1.:
                continue
            p.face([(x,d,grunt(d)-.1) for x,d in c],'Asfalt')
    p.draw('Road bed',0,0,0)
    s = .4
    for i in range(-39,41):
        for j in range(-20,66):
            c = [(zamek_x+s*(i+a),s*(j+b)) for a,b in ((0,0),(1,0),(1,1),(0,1))]
            r = [od_muru(*e) for e in c]
            if min(r) < TRAWNIK-.05 and max(r) > 0. and min(lad(*e) for e in c) > .4:
                q.face([(x,d,teren(x,d)-.04) for x,d in (scisnij(*e,od_muru,TRAWNIK) for e in c)],'Trawa')
    q.draw('Continuous park',0,0,0)


podloze()


# --- The castle -----------------------------------------------------------------------------------------------------------

group('10  •  Zamek Lubomirskich')


def mury(q):
    """Curtain walls and four bastions of stone, 5 m high, with a terrace behind the parapet."""
    rows = ((-5.4,1.1,'Mur zamku'),(-1.1,.1,K),(-1.1,.5,K),(-.6,.5,K),(-.6,.1,'Mur zamku'),(.8,.1,K),(.8,.35,K),(1.15,.35,K),(1.15,-1.,'Mur zamku'),(-.1,-1.,None))
    n = 20
    for (za,wa,m),(zb,wb,_) in zip(rows,rows[1:]):
        lo, hi = obrys(wa), obrys(wb)
        for i in range(n):
            j = (i+1)%n
            q.face([(*lo[i],za),(*lo[j],za),(*hi[j],zb),(*hi[i],zb)],m)
    low, high = obrys(1.2), obrys(.2)
    for i in (2,3,4,7,8,9,12,13,14,17,18,19):                      # quoins at the points and shoulders of the bastions
        for j in (i-1,(i+1)%n):
            def part(ring, w):
                l = hypot(ring[j][0]-ring[i][0],ring[j][1]-ring[i][1])
                return ring[i][0]+(ring[j][0]-ring[i][0])*w/l, ring[i][1]+(ring[j][1]-ring[i][1])*w/l
            f = [(*low[i],-5.4),(*part(low,1.5),-5.4),(*part(high,1.3),-1.1),(*high[i],-1.1)]
            q.face(f if j == (i+1)%n else f[::-1],K)
    q.face([(*p,-.1) for p in obrys(-.5)],'Trawa')
    q.face([(u,v,-.04) for u,v in ((-33,-33),(33,-33),(33,33),(-33,33))],'Bruk')


bok, glab, skrz = 29., 27.5, 11.5           # half the length and depth of the building, depth of a wing
okap, kalenica = 11.8, 18.6


def skrzydla(q):
    """Four wings round a square court under one ring of red roofs."""
    W = 'Tynk biały'
    a, b, i, j = bok, glab, bok-skrz, glab-skrz
    def ring(u, v, z):
        return [(-u,-v,z),(u,-v,z),(u,v,z),(-u,v,z)]
    rings(q,[ring(a,b,-.2),ring(a,b,okap)],W,False)
    rings(q,[ring(i,j,okap),ring(i,j,-.2)],W,False)
    for z0,z1,o in ((-.2,1.4,.25),(6.1,6.5,.22),(okap-1.,okap-.5,.25),(okap-.5,okap+.05,.7)):
        rings(q,[ring(a+o,b+o,z0),ring(a+o,b+o,z1),ring(a-.05,b-.05,z1)],K,False)
    m = skrz/2
    rings(q,[ring(a+.9,b+.9,okap-.1),ring(a-m,b-m,kalenica),ring(i-.6,j-.6,okap-.1)],'Dachówka',False)
    for u0,v0,u1,v1 in ((-a+m,-b+m,a-m,-b+m),(a-m,-b+m,a-m,b-m),(a-m,b-m,-a+m,b-m),(-a+m,b-m,-a+m,-b+m)):
        q.tube((u0,v0,kalenica+.1),(u1,v1,kalenica+.1),.3,'Dachówka stara',n=5)
    for f,w in sciany(q,-a,a,-b,b):
        n = 13
        front = w > 2*b+.1 and abs(f.a-zamek_a) < .1
        for k in range(n):
            u = (k+.5)*w/n-w/2
            if front and abs(u) < 6.6:
                continue
            okno(f,u,1.9,1.7,3.1,.3,K)
            okno(f,u,7.2,1.7,2.8,.3,K,rich=True)
        for s in (-1,1):                                           # quoins
            for k in range(9):
                f.block(s*(w/2-.85),-.12,.4+1.25*k,1.7-.5*(k%2),.24,.75,K)
        r = Rzut(f,0.,0.)
        for k in range(6):
            u = (k+.5)*(w-14.)/6-(w-14.)/2
            if front and abs(u) < 8.:
                continue
            lukarna(r,u,1.5,okap+1.3,1.9,1.5,3.2,W,'Dachówka',7.)
    for u,v in ((-20.,-22.6),(17.,-22.6),(-24.4,-10.),(-24.4,12.),(24.4,-6.),(12.,22.6),(-10.,22.6)):
        bryla(q,u-.8,u+.8,v-.6,v+.6,okap+4.,kalenica+2.2,W)
        bryla(q,u-1.,u+1.,v-.8,v+.8,kalenica+2.2,kalenica+2.6,'Cegła')
    for f,w in ((Rzut(q,0.,j,0.,0.),2*i),(Rzut(q,-i,0.,0.,pi/2),2*j)):          # the court, as far as it shows
        for k in range(8):
            u = (k+.5)*w/8-w/2
            luk(f,u,.4,2.4,4.4,.3,K,'smoke')
            okno(f,u,7.2,1.6,2.8,.3,K)


def wieza(q):
    """The gate tower in the middle of the west wing: six stages, a dome, a lantern and a spire, 55 m in all."""
    q = Rzut(q,0.,-glab+4.4)
    W = 'Tynk biały'

    def pudlo(h, z0, z1, m=W, cut=.01):
        ring = [(-h+cut,-h),(h-cut,-h),(h,-h+cut),(h,h-cut),(h-cut,h),(-h+cut,h),(-h,h-cut),(-h,-h+cut)]
        rings(q,[[(x,y,z) for x,y in ring] for z in (z0,z1)],m)

    def gzymsy(h, z, k=1., cut=.01):
        for a,b,o in ((0.,.5,.3),(.5,.95,.7),(.95,1.4,1.1)):
            pudlo(h+o*k,z+a*k,z+b*k,K,cut)
    pietra = ((6.3,-.2,9.4),(6.1,10.4,17.6),(5.9,18.6,25.),(5.7,26.,31.8),(5.5,32.8,38.))
    for h,a,b in pietra:
        pudlo(h,a,b)
        gzymsy(h,b-.3,.9)
    pudlo(4.9,38.8,43.4,W,1.5)
    gzymsy(4.9,43.,.95,1.5)
    for k in range(4):
        f = Rzut(q,0.,0.,0.,k*pi/2)
        if not f.seen():
            continue
        for h,a,b in pietra:                                       # corner strips, rusticated at the foot
            for s in (-1,1):
                if a < 0:
                    for i in range(7):
                        f.block(s*(h-.95),-h-.13,.5+1.25*i,1.9-.5*(i%2),.26,.8,K)
                else:
                    f.block(s*(h-.7),-h-.13,(a+b)/2,1.4,.26,b-a-.4,K)
        for h,a,b in pietra[1:3]:
            for u in (-2.,2.):
                okno(f,u,a+1.6,1.5,3.1,.3,K,rich=True,y=-h)
        h, a, b = pietra[3]
        for u in (-2.,2.):
            luk(f,u,a+1.,1.6,3.8,.3,K,y=-h)
        h, a, b = pietra[4]
        tarcza(f,0.,-h-.12,a+2.7,2.1,K,20)
        tarcza(f,0.,-h-.2,a+2.7,1.75,'Zegar',20)
        for t,r in ((.6,1.2),(2.4,.9)):
            f.tube((0.,-h-.28,a+2.7),(r*sin(t),-h-.28,a+2.7+r*cos(t)),.1,'Żelazo',n=4)
        luk(f,0.,39.4,2.2,3.4,.32,K,'reveal' if k%2 else 'honey',y=-4.9)
        for s in (-1,1):
            f.block(s*2.4,-5.,41.1,.7,.24,4.,K)
    for x in (-4.9,4.9):                                           # urns on the corners
        for y in (-4.9,4.9):
            lathe(q,x,y,[(38.8,.5),(39.6,.5),(39.8,.25),(40.6,.6),(41.4,.45),(42.4,.06)],K,6)

    def krag(z, r, n=8):
        return [(r*cos(2*pi*(i+.5)/n),r*sin(2*pi*(i+.5)/n),z) for i in range(n)]
    rings(q,[krag(z,r) for z,r in ((44.2,5.7),(44.6,5.5),(45.6,5.),(46.8,4.1),(47.8,2.9),(48.3,2.),(48.5,1.9),(48.5,2.2),(48.9,2.2))],'Hełm')
    rings(q,[krag(z,r) for z,r in ((48.9,1.05),(51.3,1.05))],'opal')
    for i in range(8):
        a = 2*pi*(i+.5)/8
        q.vertical(1.55*cos(a),1.55*sin(a),48.8,51.4,.24,'Hełm',n=4)
    rings(q,[krag(z,r) for z,r in ((51.3,2.),(51.7,2.),(52.2,1.75),(53.,1.3),(53.6,.6),(54.,.35),(57.2,.1))],'Hełm')
    lathe(q,0,0,[(54.2,.2),(54.5,.55),(54.9,.55),(55.2,.2)],'Złoto',8)
    krzyz(q,0,0,57.,1.9,'Złoto',.13)
    f = Rzut(q,0.,-6.3)                                            # the portal
    luk(f,0.,-.2,4.2,6.6,.9,K,'timber',10)
    for s in (-1,1):
        f.block(s*3.5,-.35,3.5,1.1,.7,7.4,K)
    f.block(0.,-.4,7.5,9.,.9,.8,K)
    polygon(f,[(-4.4,7.9),(4.4,7.9),(0.,10.2)],-.75,.7,K)
    tarcza(f,0.,-.9,8.7,.8,'Złoto',8)


surface('Zegar','f7f1df',.5)


def most(q):
    """The stone bridge across the moat, and the outer gate in the curtain wall."""
    q = Rzut(q,0.,-36.)
    bryla(q,-4.6,4.6,-1.4,1.6,-5.4,5.2,'Mur zamku')
    gzyms(q,-4.6,4.6,-1.4,1.6,((5.2,5.6,.3),(5.6,6.2,.7)),K)
    polygon(q,[(-4.9,6.2),(4.9,6.2),(3.2,8.),(0.,8.8),(-3.2,8.)],-1.2,1.8,K)
    luk(q,0.,-1.2,3.6,5.2,.7,K,'reveal',10,y=-1.4)
    tarcza(q,0.,-1.35,7.2,.75,'Złoto',8)
    for s in (-1,1):
        q.block(s*3.4,-1.6,2.,1.2,.5,6.4,K)
        lathe(q,s*4.4,-.1,[(6.2,.7),(7.,.7),(7.2,.35),(8.6,.05)],K,6)
    low, out = -1.35, -17.6
    bryla(q,-3.4,3.4,out,-1.4,low-.9,low,'Bruk')
    for s in (-1,1):
        bryla(q,min(s*3.4,s*4.),max(s*3.4,s*4.),out,-1.4,low-1.1,low+1.1,'Mur zamku')
        bryla(q,min(s*3.3,s*4.1),max(s*3.3,s*4.1),out,-1.4,low+1.1,low+1.35,K)
    for i in range(4):
        bryla(q,-3.8,3.8,-5.2-3.9*i,-4.1-3.9*i,-5.6,low-.9,'Mur zamku')
    for s in (-1,1):
        for i in range(2):
            q.block(s*3.7,out+.6+12.*i,low+1.75,1.,1.,.9,K)
            lathe(q,s*3.7,out+.6+12.*i,[(low+2.2,.35),(low+2.7,.5),(low+3.2,.4),(low+3.5,.05)],K,8)


mury(zamek)
skrzydla(zamek)
wieza(zamek)
most(zamek)
zp.draw('Zamek Lubomirskich',0,0,0)


# --- The monument, the gardens and the churches ---------------------------------------------------------------------------

group('11  •  Pomnik Czynu Rewolucyjnego')
POMNIK = pt(-3.1,4.3)


def wieniec(q):
    """Two laurel branches of concrete, 38 m high, that close to a wreath, with bronze figures between them."""
    rng = Random(1974)
    def brzegi(t):
        """Inner edge, outer edge and height at the share t of a branch."""
        inner = .35+4.5*max(0.,sin(pi*t**.92))**.9
        outer = 1.1+2.6*(1-t)**3+8.9*max(0.,sin(pi*min(1.,.07+.93*t)))**.8
        return inner, outer, 1.6+35.4*t
    n = 18
    for s in (-1,1):
        ring = []
        for i in range(n+1):
            a, b, z = brzegi(i/n)
            m, th = (a+b)/2, .35+1.5*sin(pi*min(1.,.12+.86*i/n))
            r = [(a,0.),(m-.2*(b-a),-th),(m+.22*(b-a),-.8*th),(b,0.),(m+.22*(b-a),.8*th),(m-.2*(b-a),th)]
            ring.append([(s*u,v,z) for u,v in (r if s > 0 else r[::-1])])
        rings(q,ring,'Beton')
        for i in range(12):                                        # laurel leaves, laid over each other like tiles
            t = .035+.078*i
            a, b, z = brzegi(t)
            c, e, y = brzegi(min(1.,t+.05))
            lean = atan2((c+e-a-b)/2,y-z)
            th = .35+1.5*sin(pi*min(1.,.12+.86*t))
            for j,(o,turn,size) in enumerate(((.2,-.34,.86),(.52,.06,1.),(.86,.5,1.06))):
                u, l = a+(b-a)*o, size*(3.9+1.5*sin(pi*t))
                g, w = lean+turn+rng.uniform(-.05,.05), .23*l
                v = -th*(1.,1.,.55)[j]-.16
                along, side = (sin(g),cos(g)), (cos(g),-sin(g))
                def at(k, m, lift):
                    return s*(u+k*along[0]+m*side[0]), v-lift, z+k*along[1]+m*side[1]
                base, tip, left, right, spine = at(0,0,.1), at(l,0,.5), at(.42*l,-w,.0), at(.42*l,w,.0), at(.45*l,0,.75)
                for f in ((base,right,spine),(right,tip,spine),(tip,left,spine),(left,base,spine)):
                    q.face(f if s > 0 else f[::-1],'Beton' if j%2 == i%2 else 'Beton jasny')
    for u,v,h,m in ((-1.7,-.5,8.4,'Brąz'),(.1,-1.,9.4,'Brąz'),(1.8,-.4,8.,'Brąz')):    # worker, peasant, soldier
        figura(q,u,v,2.4,h,m)
        q.tube((u+.5,v-.5,2.4+.72*h),(u+1.1,v-.9,2.4+1.02*h),.24,m,n=5)
    lathe(q,0,0,[(-.2,15.),(.35,15.),(.35,13.8),(.8,13.8),(.8,12.6),(1.25,12.6)],'Płyty ciemne',24)
    rings(q,[[(u*k,v*k,z) for u,v in ((-6.4,-3.4),(6.4,-3.4),(6.4,3.4),(-6.4,3.4))] for z,k in ((1.2,1.),(2.6,.86))],'Beton ciemny')


surface('Beton jasny','e2ddd2',.84,texture=('bfb9ad',(1.4,1.4,2.2),.02))
city_paving(surface('Płyty ciemne','b7aa98',.78,texture=('9c8e7c',(2.6,2.8,3.1),.008)),.24,.24,siatka)
p = city_parts()
wieniec(Rzut(p,*POMNIK,0.,radians(16.),.15))
p.draw('Pomnik',0,0,0)
plots.reserve(*pt(-4.4,4.3),5.6,5.4,siatka,fixed=True)


group('12  •  Kościoły')


def sygnaturka(q, u, v, z, h):
    """A ridge turret."""
    lathe(q,u,v,[(z,1.7),(z+.1*h,1.7),(z+.1*h,1.35),(z+.14*h,1.35)],'Hełm',8,pi/8)
    lathe(q,u,v,[(z+.12*h,.6),(z+.36*h,.6)],'honey',6)
    for i in range(6):
        a = 2*pi*i/6
        q.vertical(u+1.1*cos(a),v+1.1*sin(a),z+.12*h,z+.36*h,.2,'Hełm',n=4)
    lathe(q,u,v,[(z+.35*h,1.55),(z+.39*h,1.55),(z+.46*h,1.15),(z+.53*h,1.3),(z+.6*h,.7),(z+.66*h,.3),(z+.86*h,.08)],'Hełm',8,pi/8)
    krzyz(q,u,v,z+.84*h,.17*h)


def szczyt(f, u, z, w, h, wall, y=0.):
    """A gable with volutes."""
    form = [(1,0),(1.,.1),(.86,.16),(.72,.3),(.66,.5),(.52,.56),(.48,.78),(.3,.86),(.24,.97),(0,1.04)]
    form = form+[(-a,b) for a,b in form[-2::-1]]
    polygon(f,[(u+a*w/2,z+b*h) for a,b in form],y-.4,1.4,K)
    polygon(f,[(u+a*(w/2-.55),z+b*(h-.8)) for a,b in form],y-.62,.3,wall)


def bernardyni(q):
    """The Bernardine church: front to the west, that is local -v, choir and convent to the east."""
    T = 'Tynk biały'
    r = Rzut(q,0.,0.,0.,pi/2)                                      # u runs along the ridge
    bryla(q,-7.5,7.5,0.,34.,-1.,14.5,T)
    gzyms(q,-7.5,7.5,0.,34.,((-1.,1.2,.3),(13.4,14.1,.3),(14.1,14.7,.75)),K)
    dach(r,0.4,34.,-7.5,7.5,14.7,8.6,0.,4.,'Dachówka',T,.7,'Dachówka stara')
    bryla(q,-5.4,5.4,34.,47.,-1.,12.6,T)
    gzyms(q,-5.4,5.4,34.,47.,((11.8,12.6,.5),),K)
    dach(r,33.,47.,-5.4,5.4,12.6,6.6,0.,4.6,'Dachówka',T,.6)
    f = Rzut(q,0.,0.)
    for u in (-6.6,-2.9,2.9,6.6):
        f.block(u,-.22,7.2,.95,.44,14.4,K)
    luk(f,0.,.0,2.8,5.2,.6,K,'timber')
    luk(f,0.,7.2,2.4,5.,.4,K,'honey',bars=2)
    for u in (-4.7,4.7):
        luk(f,u,3.4,1.5,3.6,.3,K,'reveal')
        figura(f,u,-.3,3.8,2.6,J)
    szczyt(f,0.,14.7,15.,10.6,T)
    luk(f,0.,16.6,1.7,3.8,.35,K,'smoke',y=-.62)
    krzyz(f,0.,.2,25.6,2.8)
    for w,a in ((-7.5,-pi/2),(7.5,pi/2)):
        g = Rzut(q,w,0.,0.,a)
        if g.seen():
            for i in range(5):
                v = 4.+6.2*i
                u = -v if a < 0 else v
                luk(g,u,6.2,2.2,6.,.4,K,'honey' if i%2 else 'cool',bars=2)
                g.block(u+3.1*(-1 if a < 0 else 1),-.35,6.4,1.1,.7,13.,T)
    # The chapel on the north flank, with a dome of its own.
    bryla(q,-15.,-7.5,12.,22.,-1.,9.,T)
    gzyms(q,-15.,-7.5,12.,22.,((8.2,9.1,.5),),K)
    lathe(q,-11.2,17.,[(9.,3.9),(11.4,3.9)],T,8,pi/8)
    lathe(q,-11.2,17.,[(11.4,4.4),(12.,4.1),(14.,3.),(15.6,1.3),(16.,.9),(17.6,.9),(17.7,1.3),(19.,.1)],'Hełm',12)
    krzyz(q,-11.2,17.,18.8,1.8)
    g = Rzut(q,-15.,0.,0.,-pi/2)
    luk(g,-17.,3.,2.,4.4,.35,K,'honey')
    sygnaturka(q,0.,22.,22.6,12.5)
    # Two storeys of convent round a cloister.
    for u0,u1,v0,v1 in ((9.,17.,2.,44.),(-22.,-15.,24.,56.),(-15.,17.,48.,56.)):
        bryla(q,u0,u1,v0,v1,-1.,8.4,'Tynk')
        gzyms(q,u0,u1,v0,v1,((7.7,8.5,.45),),K)
        if u1-u0 > v1-v0:
            dach(q,u0,u1,v0,v1,8.5,4.6,4.,4.,'Dachówka stara','Tynk',.6)
        else:
            dach(r,v0,v1,-u1,-u0,8.5,4.6,3.6,3.6,'Dachówka stara','Tynk',.6)
        for f,w in sciany(q,u0,u1,v0,v1):
            m = max(2,round(w/3.6))
            for i in range(m):
                for z in (1.6,5.):
                    okno(f,(i+.5)*w/m-w/2,z,1.3,1.9,.24,K)


def fara(q):
    """The parish church of St Adalbert and St Stanislaus: brick choir of the 15th century to the east, a tall tower with a baroque helmet at the west end."""
    T = 'Tynk żółty jasny'
    r = Rzut(q,0.,0.,0.,pi/2)
    bryla(q,-9.,9.,7.,32.,-1.,13.,T)
    gzyms(q,-9.,9.,7.,32.,((12.,12.7,.3),(12.7,13.2,.7)),K)
    dach(r,7.,32.,-9.,9.,13.2,9.4,0.,0.,'Dachówka',T,.7,'Dachówka stara')
    bryla(q,-5.6,5.6,32.,50.,-1.,13.,T)
    dach(r,31.,50.,-5.6,5.6,13.,8.6,0.,4.6,'Dachówka stara',T,.6)
    for s in (-1,1):
        for v in (36.,42.,48.):
            q.block(s*6.2,v,5.,1.4,1.2,11.,T)
    g = Rzut(q,-9.,0.,0.,-pi/2)
    for i in range(4):
        luk(g,-10.-6.*i,4.6,2.3,6.6,.4,K,'honey' if i%2 else 'cool',bars=2)
    g = Rzut(q,-5.6,0.,0.,-pi/2)
    for v in (39.,45.):
        luk(g,-v,3.6,1.7,7.4,.35,K,'cool')
    h = 4.6
    for h,a,b in ((4.7,-1.,15.),(4.4,15.8,25.),(4.1,25.8,34.)):
        bryla(q,-h,h,3.-h,3.+h,a,b,T)
        gzyms(q,-h,h,3.-h,3.+h,((b-.4,b,.3),(b,b+.8,.75)),K)
    lathe(q,0.,3.,[(34.8,4.9),(35.4,4.7),(36.8,4.2),(38.4,3.),(39.4,1.9),(39.6,1.5)],'Hełm',8,pi/8)
    lathe(q,0.,3.,[(39.6,1.2),(42.4,1.2)],'honey',8,pi/8)
    lathe(q,0.,3.,[(42.4,2.),(43.,2.1),(44.4,1.5),(45.4,.5),(50.,.1)],'Hełm',8,pi/8)
    krzyz(q,0.,3.,49.6,2.6)
    for k in range(4):
        f = Rzut(q,0.,3.,0.,k*pi/2)
        if f.seen():
            luk(f,0.,27.,2.,5.,.35,K,'reveal',y=-4.1)
            tarcza(f,0.,-4.5,21.6,1.7,K,16)
            tarcza(f,0.,-4.58,21.6,1.35,'Zegar',16)
            luk(f,0.,7.,1.8,4.8,.35,K,'smoke',y=-4.7)
            for s in (-1,1):
                f.block(s*4.1,-4.8,7.,.9,.3,15.,K)
                f.block(s*3.7,-4.2,30.,.8,.3,8.,K)


def pijarzy(q):
    """The Piarist church of the Holy Cross. Its two low towers look at 3 Maja street, away from the viewer."""
    T = 'Tynk żółty jasny'
    r = Rzut(q,0.,0.,0.,pi/2)
    bryla(q,-7.,7.,4.,30.,-1.,12.,T)
    gzyms(q,-7.,7.,4.,30.,((11.,11.6,.3),(11.6,12.1,.65)),K)
    dach(r,4.,30.,-7.,7.,12.1,6.4,0.,3.6,'Blacha zielona',T,.6)
    for s in (-1,1):
        bryla(q,s*7.4-2.4,s*7.4+2.4,0.,4.8,-1.,17.6,T)
        gzyms(q,s*7.4-2.4,s*7.4+2.4,0.,4.8,((12.,12.6,.3),(17.,17.8,.5)),K)
        lathe(q,s*7.4,2.4,[(17.8,2.7),(18.6,2.6),(20.,1.9),(21.,.9),(22.4,.9),(22.5,1.2),(23.6,.7),(26.,.06)],'Hełm',8,pi/8)
        krzyz(q,s*7.4,2.4,25.6,1.7)
    for w,a in ((-7.,-pi/2),(7.,pi/2)):
        g = Rzut(q,w,0.,0.,a)
        if g.seen():
            for i in range(3):
                luk(g,(9.+7.*i)*(-1 if a < 0 else 1),4.2,2.,5.4,.35,K,'honey',bars=2)
    b = Rzut(q,0.,30.,0.,pi)
    luk(b,0.,4.6,2.2,5.4,.35,K,'cool')
    for s in (-1,1):                                               # school and museum on either side
        u0, u1 = (9.,34.) if s > 0 else (-34.,-9.)
        bryla(q,u0,u1,3.,14.,-1.,9.4,'Tynk biały')
        gzyms(q,u0,u1,3.,14.,((8.8,9.5,.5),),K)
        dach(q,u0,u1,3.,14.,9.5,5.,5.,5.,'Dachówka',T,.6)
        for f,w in sciany(q,u0,u1,3.,14.):
            m = max(2,round(w/3.4))
            for i in range(m):
                for z in (1.6,5.6):
                    okno(f,(i+.5)*w/m-w/2,z,1.4,2.2,.24,K)


surface('Tynk żółty jasny','f0e2bd',.76,texture=('d6c295',(2.6,2.8,3.1),.01))
zachod = siatka+pi/2                        # turn of a front that looks west
p = city_parts()
bernardyni(Rzut(p,*pt(-9.2,10.7),0.,zachod,.142))
p.draw('Bernardyni',0,0,0)
p = city_parts()
fara(Rzut(p,*pt(-12.6,17.6),0.,zachod,.118))
p.draw('Fara',0,0,0)
p = city_parts()
pijarzy(Rzut(p,*pt(-5.4,22.8),0.,siatka+pi,.105))
p.draw('Pijarzy',0,0,0)
for w,s,a,b in ((-13.1,10.8,8.4,5.8),(-15.6,17.6,6.6,2.8),(-5.4,21.4,7.6,3.4)):
    plots.reserve(*pt(w,s),a,b,siatka,fixed=True)


# --- Streets ----------------------------------------------------------------------------------------------------------------

group('13  •  Kamienice')
P = .37                                     # height of a floor beside the castle


def skala(d):
    return 1.+.0035*max(0.,-d)


def dom(p, x, d, w, l, floors, wall, roof, a, k, style='dwuspad', *, sklep=False, lukarny=0, kominy=1, bogaty=True):
    """A plastered town house, w x l on plan. Only walls in sight have windows."""
    q = Rzut(p,x,d,0.,a)
    s, m, n = P*k*(1+.07*((7.31*x+3.17*d)%1-.5)), w/2, l/2        # no two neighbours quite the same height
    h = floors*s+.05*k
    q.block(0,0,h/2-.04,w,l,h+.08,wall)
    o = 1+.35*((5.7*x+2.3*d)%1)                                    # mouldings of neighbours never share a plane
    q.block(0,0,.04*k,w+.03*o*k,l+.03*o*k,.1*k,'Cokół')
    for side in range(4):
        f, span = Rzut(q,*((0,-n),(m,0),(0,n),(-m,0))[side],0.,side*pi/2), l if side%2 else w
        if not f.seen(.03):
            continue
        bays = max(2,round(span/(.31*k)))
        t = span/bays
        for j in range(floors):
            for i in range(bays):
                u = (i+.5)*t-span/2
                if sklep and j == 0 and side == 0:
                    f.face([(u+e*.4*t,-.027*k,b) for e,b in ((-1,.05*k),(1,.05*k),(1,.7*s),(-1,.7*s))],los.choice(('honey','amber','cool','honey','smoke')))
                else:
                    okno(f,u,(j+.28)*s,min(.13*k,.46*t),.5*s,.02*k,rich=bogaty)
        if floors > 1:
            f.block(0,0,.98*s+.005*k*(side%2),span+.03*k,.05*o*k,.035*k,J)
    q.block(0,0,h-.02*k,w+.1*o*k,l+.1*o*k,.06*k,J)
    rise = l*los.uniform(.26,.4)
    if style == 'mansarda':
        rise = .62*l
        lamany(q,-m,m,-n,n,h,((.01,-.05*k),(.6*rise,.13*k),(rise*.86,n-.06)),roof,los.choice(('Blacha',None)))
    elif style == 'płaski':
        for e in (-1,1):
            q.block(0,e*(n-.03*k),h+.05*k,w,.06*k,.12*k,wall)
            q.block(e*(m-.03*k),0,h+.05*k,.06*k,l-.12*k,.12*k,wall)
        q.block(0,0,h+.015*k,w-.1*k,l-.1*k,.03*k,'Papa')
        q.block(.2*w,.1*l,h+.12*k,.34*k,.28*k,.2*k,wall)
        q.block(-.24*w,-.12*l,h+.07*k,.2*k,.26*k,.1*k,'zinc')
        rise = .1*k
    else:
        e = 0. if style == 'dwuspad' else min(.9*n,.8*m)
        dach(q,-m,m,-n,n,h,rise,e,e,roof,wall,.05*k)
    if style != 'płaski':
        for i in range(lukarny):
            u = ((i+.5)/lukarny-.5)*(w-.24*k)
            if style == 'mansarda':
                lukarna(q,u,-n+.04*k,h+.05*rise,.16*k,.38*rise,.26*k,J,roof,k)
            else:
                lukarna(q,u,-.72*n,h+.24*rise,.15*k,.13*k,.6*n,wall,roof,k)
    for i in range(kominy):
        u = (.3 if i else -.28)*w*los.uniform(.7,1.2)
        q.block(u,los.uniform(.05,.3)*l,h+.7*rise,.09*k,.13*k,.6*rise+.2*k,los.choice(('Cegła','Dachówka stara','Tynk szary')))


def rzad(p, A, B, k, *, w=(1.1,1.8), l=(.95,1.25), floors=(2,3,3,4), inset=(0.,0.), sklepy=0., przerwy=.05,
         styles=('dwuspad','dwuspad','kopertowy','dwuspad','mansarda','płaski')):
    """Houses side by side from A to B. The street is on the right hand."""
    t, at = atan2(B[1]-A[1],B[0]-A[0]), inset[0]
    long, last = hypot(B[0]-A[0],B[1]-A[1])-inset[1], None
    while at < long-.6*k:
        wide = los.uniform(*w)*k
        if long-at-wide < .75*k:
            wide = long-at
        deep = los.uniform(*l)*k
        u, v = at+wide/2, deep/2
        x, d = A[0]+u*cos(t)-v*sin(t), A[1]+u*sin(t)+v*cos(t)
        at += wide+(los.uniform(.3,.7)*k if los.random() < przerwy else .015)
        if x < -24.6+.1*max(0.,-d-6.) or x > 27.6-.06*max(0.,-d-6.) or od_muru(x,d) < 3.4 or not plots.fits(x,d,wide-.08,deep-.08,t):
            continue
        plots.reserve(x,d,wide,deep,t,fixed=True)
        wall = los.choice([m for m in tynki if m != last])
        last, style = wall, los.choice(styles)
        dom(p,x,d,wide,deep,los.choice(floors),wall,los.choice(dachy),t,k,style,sklep=los.random() < sklepy,
            lukarny=(los.choice((0,0,1,2)) if style != 'mansarda' else max(1,round(wide/(.5*k)))),kominy=los.choice((1,1,2)))


podworza = []                               # open ground in the yards, for the trees


def kwartal(name, w0, w1, s0, s1, seed, rows=(1,1,1,1), skrzydlo=.7, **kind):
    """A block of houses round its yard: near side, right, far side, left."""
    global los
    keep, los = los, Random(seed)
    corners = pole(w0,w1,s0,s1)
    plat('Gravel',corners,.012,'Chodnik')
    x, d = sum(q[0] for q in corners)/4, sum(q[1] for q in corners)/4
    plat('Continuous park',[(x+(a-x)*.66,d+(b-d)*.72) for a,b in corners],.026,'Trawa')
    p, (a,b,c_,e), k = city_parts(), corners, skala(d)
    for (m,n),inset,built in zip(((a,b),(c_,e),(b,c_),(e,a)),((0.,0.),(0.,0.),(1.25*k,1.25*k),(1.25*k,1.25*k)),(rows[0],rows[2],rows[1],rows[3])):
        if built:
            rzad(p,m,n,k,inset=inset,**kind)
    if w1-w0 > 5.5 and los.random() < skrzydlo:                    # a wing across the yard
        m = pt((w0+w1)/2,s0+1.6), pt((w0+w1)/2,s1-1.4)
        rzad(p,*m,k,inset=(.4*k,.2*k),floors=(1,2,2),l=(.6,.8),styles=('dwuspad','płaski'))
    p.draw(name,0,0,0)
    podworza.append(corners)
    los = keep


for name,w0,w1,s0,s1,seed,rows in (
        ('Ulica Asnyka',1.9,9.6,-9.4,-1.9,11,(1,1,1,1)), ('Ulica Asnyka',10.6,18.4,-9.4,-1.9,12,(1,1,1,1)),
        ('Ulica Asnyka',1.9,9.6,-18.,-10.4,13,(1,1,1,1)), ('Ulica Asnyka',10.6,18.4,-18.,-10.4,14,(1,1,1,1)), ('Ulica Asnyka',19.4,27.,-14.,-5.,15,(1,1,1,1)),
        ('Ulica Grottgera',-13.4,-6.4,-9.4,-1.9,16,(1,1,1,1)), ('Ulica Grottgera',-21.,-14.3,-9.4,-1.9,17,(1,1,1,1)), ('Ulica Grottgera',-11.4,-1.9,-18.,-10.4,18,(1,1,1,1)),
        ('Ulica Grottgera',-5.,-1.9,-9.4,-1.9,31,(1,1,1,0)),
        ('Ulica Sokoła',-15.6,-8.2,1.9,5.2,19,(1,0,0,0)), ('Ulica Sokoła',-23.6,-16.6,1.9,9.6,20,(1,1,1,1)),
        ('Ulica Kościuszki',-7.4,-1.9,14.8,20.,21,(1,1,1,1)),
        ('Ulica Zygmuntowska',10.8,17.6,1.9,9.4,22,(1,1,1,1)), ('Ulica Zygmuntowska',18.6,25.4,1.9,9.4,23,(1,1,1,1)),
        ('Ulica Hetmańska',1.9,9.8,10.4,16.8,24,(1,1,1,1)), ('Ulica Hetmańska',10.8,17.6,10.4,16.8,25,(1,1,1,1)), ('Ulica Hetmańska',18.6,25.4,10.4,16.8,26,(1,1,1,1)),
        ('Ulica Lisa-Kuli',1.9,9.8,17.8,24.2,27,(1,1,1,1)), ('Ulica Lisa-Kuli',10.8,17.6,17.8,24.2,28,(1,1,1,1)),
        ('Ulica Szopena',4.8,9.8,25.4,30.6,32,(1,1,1,1)), ('Ulica Szopena',10.8,17.6,25.4,31.4,33,(1,1,1,1)), ('Ulica Lisa-Kuli',18.6,25.4,17.8,24.2,45,(1,1,1,1)), ('Ulica Asnyka',19.4,27.,-22.6,-15.,46,(1,1,1,1)), ('Ulica Zygmuntowska',26.4,33.,1.9,9.4,47,(1,1,0,1)), ('Ulica Asnyka',28.,34.,-9.4,-1.9,48,(0,0,1,1)), ('Ulica Króla Kazimierza',-24.6,-17.2,20.6,26.2,35,(1,1,1,1)), ('Ulica Baldachówka',-32.,-25.6,19.,25.4,37,(1,1,1,1)), ('Ulica Baldachówka',-31.,-25.4,11.4,18.,38,(1,1,1,1)),
        ('Ulica Asnyka',1.9,9.6,-26.6,-19.,41,(0,1,1,1)), ('Ulica Asnyka',10.6,18.4,-26.6,-19.,42,(0,0,1,1)), ('Ulica Grottgera',-11.4,-1.9,-26.6,-19.,43,(0,1,1,1))):
    kwartal(name,w0,w1,s0,s1,seed,rows,sklepy=.3)
kwartal('Ulica 3 Maja',-16.,-8.9,19.7,21.7,36,(1,0,0,0),floors=(2,2,3),l=(1.05,1.2),sklepy=.9)


# --- The market square, the avenue and the gardens ---------------------------------------------------------------------------

group('14  •  Rynek')
RYNEK = -23.,-16.8,11.8,18.8                # w0, w1, s0, s1


def ratusz(q):
    """The town hall: three storeys, gables with volutes, little corner turrets and a slim turret on the ridge."""
    T = 'Tynk biały'
    a, b, h = 13., 8., 13.4
    bryla(q,-a,a,-b,b,-1.,h,T)
    gzyms(q,-a,a,-b,b,((-1.,1.,.25),(4.6,5.,.25),(h-.9,h-.4,.25),(h-.4,h+.1,.6)),K)
    dach(q,-a+.6,a-.6,-b,b,h+.1,8.6,0.,0.,'Dachówka',T,.5,'Dachówka stara')
    r = Rzut(q,0.,0.,0.,pi/2)
    for e in (-1,1):                                               # gables on both ends
        g = Rzut(q,e*a,0.,0.,e*pi/2)
        szczyt(g,0.,h,16.,11.,T)
        luk(g,0.,h+2.2,1.7,3.,.3,K,'honey',y=-.62)
        for v in (-1,1):
            lathe(q,e*(a-.3),v*(b-.3),[(h-4.,.3),(h-3.,1.7),(h+2.6,1.7),(h+2.8,2.1),(h+3.2,2.1),(h+4.4,1.3),(h+5.4,.5),(h+7.4,.06)],J,8,pi/8)
            lathe(q,e*(a-.3),v*(b-.3),[(h+3.2,2.15),(h+4.45,1.35),(h+5.45,.55),(h+7.5,.08)],'Hełm',8,pi/8)
    for f,w in sciany(q,-a,a,-b,b):
        n = max(3,round(w/3.7))
        for i in range(n):
            u = (i+.5)*w/n-w/2
            luk(f,u,1.2,1.7,2.9,.26,K,los.choice(('honey','amber','cool')))
            okno(f,u,5.8,1.5,2.7,.26,K,rich=True)
            okno(f,u,9.8,1.4,2.1,.24,K)
    lathe(q,0,0,[(h+7.6,1.9),(h+11.4,1.9),(h+11.6,2.3),(h+12.,2.3)],J,8,pi/8)
    lathe(q,0,0,[(h+12.,2.2),(h+13.2,1.7),(h+14.2,.8),(h+15.,.6),(h+15.1,.9),(h+16.4,.6),(h+20.,.05)],'Hełm',8,pi/8)
    for k in range(4):
        f = Rzut(q,0.,0.,0.,k*pi/2)
        if f.seen():
            tarcza(f,0.,-1.86,h+10.,1.,'Zegar',12)


def rynek():
    w0, w1, s0, s1 = RYNEK
    plat('Gravel',pole(w0-1.6,w1+1.4,s0-.4,s1+1.5),.012,'Chodnik')
    plat('Plain',pole(w0,w1,s0,s1),.03,'Płyty')
    p = city_parts()
    keep = dict(sklepy=.9,floors=(2,3,3),przerwy=0.,styles=('dwuspad','dwuspad','kopertowy','mansarda'),l=(1.25,1.45))
    k = 1.
    rzad(p,pt(w0,s1),pt(w1,s1),k,**keep)                           # the south side looks at the viewer
    rzad(p,pt(w0,s0),pt(w0,s1),k,**keep)                           # the east side, in the evening sun
    rzad(p,pt(w1+1.35,s1+.2),pt(w1+1.35,s0+2.6),k,**dict(keep,l=(1.2,1.3)))
    p.draw('Rynek',0,0,0)
    p = city_parts()
    ratusz(Rzut(p,*pt(-17.9,17.2),.03,siatka+.0,.118))
    q = Rzut(p,*pt(-20.2,15.),.03,siatka)                          # the old well under its roof
    lathe(q,0,0,[(0.,.26),(.12,.26),(.12,.2),(.02,.2)],K,10,caps=False)
    for i in range(6):
        a = 2*pi*i/6
        q.vertical(.22*cos(a),.22*sin(a),.1,.46,.014,'Żelazo',n=4)
    lathe(q,0,0,[(.44,.3),(.5,.27),(.62,.12),(.74,.02)],'Hełm',10)
    q = Rzut(p,*pt(-21.6,16.4),.03,siatka)                         # Tadeusz Kościuszko
    q.block(0,0,.05,.5,.5,.1,K)
    q.block(0,0,.3,.24,.24,.4,'Cokół')
    figura(q,0,0,.5,.4,'Brąz')
    for i in range(16):                                            # cafés
        w, s = los.uniform(w0+.7,w1-.9), los.uniform(s0+.8,s1-.9)
        if hypot(w+20.2,s-15.) < .9 or hypot(w+21.6,s-16.4) < .7 or w > -19.9 and s > 15.8:
            continue
        q = Rzut(p,*pt(w,s),.03,siatka)
        m = los.choice(('f1ead8','b8402f','f1ead8','2f6a58','e3b04a'))
        q.vertical(0,0,0.,.36,.012,'Żelazo',n=4)
        q.add([(-.24,-.24,.3),(.24,-.24,.3),(.24,.24,.3),(-.24,.24,.3),(0,0,.42)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],m)
        for a in (.4,2.5,4.6):
            q.block(.15*cos(a),.15*sin(a),.06,.07,.07,.12,'timber')
    p.draw('Rynek • ratusz i studnia',0,0,0)
    for w,s,a,b in ((-19.9,15.3,6.2,7.),):
        plots.reserve(*pt(w,s),a,b,siatka,fixed=True)


rynek()


group('15  •  Aleje i kładka')
kwiaty = []
for tone,shade in (('d8433a','96292a'),('f2c13a','c98a22'),('f4eee2','cfd3b0'),('e0709a','a9446c')):
    kwiaty.append('Kwiaty '+tone)
    surface(kwiaty[-1],tone,.85,texture=(shade,(12.,12.,12.),.03))
SZER = 1.72                                 # half the width of the avenues between the houses


znaki, klomby = city_parts(), city_parts()


def ulica(w0, w1, s0, s1, skip=()):
    """The surfaces of an avenue: pavements, two carriageways, a green strip with flowers. The long side gives its direction."""
    south = s1-s0 > w1-w0
    m = (w0+w1)/2 if south else (s0+s1)/2
    def na(o, t):
        return pt(m+o,t) if south else pt(t,m+o)
    def pas(o0, o1, a, b, z, mat, name='Plain'):
        plat(name,pole(m+o0,m+o1,a,b) if south else pole(a,b,m+o0,m+o1),z,mat)
    a, b = (s0,s1) if south else (w0,w1)
    for e in (-1,1):
        pas(*sorted((e*1.2,e*SZER)),a,b,.012,'Chodnik')
        for i in range(round((b-a)/.62)):                          # lane marks
            t = a+.62*(i+.5)
            c = [na(e*.7+x,t+y) for x,y in ((-.014,-.13),(.014,-.13),(.014,.13),(-.014,.13))]
            znaki.face([(x,d,-.07) for x,d in (c if south else c[::-1])],'f1ede2')
    pas(-.2,.2,a,b,.0,'Trawa','Continuous park')
    for i in range(round((b-a)/1.5)):
        t = a+1.5*(i+.5)
        x, d = na(0.,t)
        q = Rzut(klomby,x,d,0.,siatka+(pi/2 if south else 0.))
        q.block(0,0,.03,.74,.24,.07,kwiaty[i%4])
        q.block(0,0,.02,.82,.3,.05,'Żywopłot')


ulica(-SZER,SZER,2.,31.)
ulica(-SZER,SZER,-26.6,-2.)
ulica(2.,34.,-SZER,SZER)
ulica(-26.,-2.,-SZER,SZER)
for side in range(4):                                              # zebra crossings on the four arms
    for i in range(-5,6):
        for e in (-1,1):
            w, s = .5*e+.085*i, 1.86
            c = [(w-.028,s-.17),(w+.028,s-.17),(w+.028,s+.17),(w-.028,s+.17)]
            for _ in range(side):
                c = [(-y,x) for x,y in c]
            znaki.face([(*pt(*v),-.068) for v in c],'f1ede2')
znaki.draw('Road bed • znaki',0,0,0)
klomby.draw('Boxwood • Cieplińskiego',0,0,0)
plat('Plain',pole(-7.2,-1.72,1.72,7.2),.02,'Płyty')

KLADKA, R = pt(-5.9,.0), 2.55


def kladka(p):
    """The round footbridge above aleja Piłsudskiego: a steel ring on raking struts, four stairs and two lifts."""
    q = Rzut(p,*KLADKA,0.,siatka)
    n, z = 40, .92
    kolo = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    def pas(r0, z0, r1, z1, m):
        for (a,b),(c,e) in zip(kolo,kolo[1:]+kolo[:1]):
            q.face([(a*r0,b*r0,z0),(c*r0,e*r0,z0),(c*r1,e*r1,z1),(a*r1,b*r1,z1)],m)
    o, i = R+.24, R-.24
    pas(o,z,i,z,'Płyty')                                           # the deck
    pas(o+.03,z-.13,o+.03,z+.03,'Stal')
    pas(o+.03,z+.03,o,z+.03,'Stal')
    pas(i-.03,z+.03,i-.03,z-.13,'Stal')
    pas(i,z+.03,i-.03,z+.03,'Stal')
    pas(i-.03,z-.13,R,z-.2,'Stal')
    pas(R,z-.2,o+.03,z-.13,'Stal')
    pas(o+.035,z-.09,o+.035,z-.045,'Światło kładki')               # a band of light along the edge
    pas(i-.035,z-.045,i-.035,z-.09,'Światło kładki')
    for r,out in ((o-.01,1),(i+.01,-1)):                           # glass balustrades with a handrail
        pas(r,z+.03,r,z+.26,'Szkło kładki') if out > 0 else pas(r,z+.26,r,z+.03,'Szkło kładki')
        for (a,b),(c,e) in zip(kolo,kolo[1:]+kolo[:1]):
            q.tube((a*r,b*r,z+.27),(c*r,e*r,z+.27),.014,'Stal',n=4)
    for k in range(4):
        a = pi/4+k*pi/2
        c, s = cos(a), sin(a)
        for t in (-.34,.34):                                       # struts from the four corners of the crossing
            q.tube((1.0*R*c,1.0*R*s,0.),(R*cos(a+t),R*sin(a+t),z-.16),.05,'Stal',.035,6)
        q.block(R*c,R*s,.03,.3,.3,.1,K)
        f = Rzut(q,(R+.52)*c,(R+.52)*s,0.,0. if c > 0 else pi)
        f.block(-.12,0,z-.05,.5,.44,.1,'Stal')
        steps = 9
        for j in range(steps):
            f.block(.16+.16*j,0,z-.1-(z-.1)*(j+.5)/steps,.17,.36,.05,'Płyty')
        for e in (-.2,.2):
            f.tube((.08,e,z+.2),(.16+.16*steps,e,.26),.014,'Stal',n=4)
            f.face([(.08,e,z-.06),(.16+.16*steps,e,.0),(.16+.16*steps,e,.25),(.08,e,z+.19)],'Szkło kładki')
    for k in (0,2):                                                # lifts in glass shafts
        a = pi/4+k*pi/2+.42
        c, s = cos(a), sin(a)
        q.block((R+.48)*c,(R+.48)*s,.7,.34,.34,1.4,'cool')
        q.block((R+.48)*c,(R+.48)*s,1.42,.4,.4,.05,'Stal')
        for x in (-.17,.17):
            for y in (-.17,.17):
                q.vertical((R+.48)*c+x,(R+.48)*s+y,0.,1.42,.018,'Stal',n=4)


surface('Światło kładki','6fb4ff',.4,glow=7.)
surface('Szkło kładki','a9c6cc',.12,.3)
p = city_parts()
kladka(p)
p.draw('Okrągła kładka',0,0,0)


group('16  •  Ogrody Bernardyńskie')
OGROD = -8.6,-1.9,7.5,13.9                  # w0, w1, s0, s1


def ogrod():
    """Clipped parterres round a fountain, west of the church."""
    w0, w1, s0, s1 = OGROD
    plat('Gravel',pole(w0,w1,s0,s1),.02,'Żwir')
    p, kwiat = city_parts(), city_parts()
    q = Rzut(p,*pt((w0+w1)/2,(s0+s1)/2),.02,siatka)
    a, b = (w1-w0)/2, (s1-s0)/2
    def zyw(points, w=.09, h=.13, m='Żywopłot'):
        for i,((x,y),(c,e)) in enumerate(zip(points,points[1:])):
            l, up = hypot(c-x,e-y), h+.004*(i%3 if i < len(points)-2 else 3)
            r = Rzut(q,(x+c)/2,(y+e)/2,0.,atan2(e-y,c-x))
            r.block(0,0,up/2,l+w*.8,w*(1+.03*(i%2)),up,m)
    for i in (-1,1):
        for j in (-1,1):
            x0, x1, y0, y1 = .5, a-.35, .45, b-.35
            box = [(i*x,j*y) for x,y in ((x0+.75,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0+.75))]
            q.face([(*e,.012) for e in (box if i*j > 0 else box[::-1])],'Trawa')
            zyw(box+[box[0]])
            cx, cy = (x0+x1)/2+.12, (y0+y1)/2+.1
            for r,m in ((.98,'Żywopłot'),(.56,'Żywopłot')):        # scrolls of box
                ring = [(i*cx+r*1.12*cos(2*pi*k/14),j*cy+r*.84*sin(2*pi*k/14)) for k in range(15)]
                zyw(ring,.075,.11,m)
            for k in range(8):
                t = 2*pi*k/8
                q.block(i*cx+.86*cos(t),j*cy+.64*sin(t),.05,.24,.2,.1,kwiaty[(k+i+j)%3])
            lathe(q,i*cx,j*cy,[(.0,.2),(.3,.16),(.62,.02)],'Żywopłot',8)
            for x,y in ((x1-.05,y1-.05),(x1-.05,y0+.05),(x0+.05,y1-.05)):
                lathe(q,i*x,j*y,[(0.,.11),(.2,.13),(.42,.02)],'Żywopłot',7)
    lathe(q,0,0,[(0.,.62),(.12,.62),(.12,.54),(.05,.54)],K,20,caps=False)
    lathe(q,0,0,[(0.,.08),(.26,.06),(.3,.2),(.33,.2)],K,10)
    for e,l in ((0,a),(1,a),(2,b),(3,b)):                          # benches and urns along the edge
        f = Rzut(q,*((0,-b),(0,b),(-a,0),(a,0))[e],0.,(0,pi,-pi/2,pi/2)[e])
        for u in (-.62,-.3,.3,.62):
            f.block(u*l*1.2 if e < 2 else u*l*1.2,.2,.07,.34,.1,.03,'timber')
    for i in (-1,1):                                               # stone figures by the way to the church
        for y in (-.42,.42):
            q.block(i*(a-.14),y,.14,.14,.14,.28,K)
            figura(q,i*(a-.14),y,.28,.34,J)
    p.draw('Ogrody',0,0,0)
    x, d = pt((w0+w1)/2,(s0+s1)/2)
    krag('Staw ogrodowy',(x,d),.54,.13)
    plots.reserve(x,d,w1-w0,s1-s0,siatka,fixed=True)


def krag(name, c, r, z, n=24):
    """A round sheet of water that the phone sets in motion."""
    pts = [xyz(*c,z)]+[xyz(c[0]+r*k/3*cos(2*pi*i/n),c[1]+r*k/3*sin(2*pi*i/n),z+.004*cos(1.7*i+2.1*k)) for k in range(1,4) for i in range(n)]
    fs = [(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+k*n+i,1+(k+1)*n+i,1+(k+1)*n+(i+1)%n,1+k*n+(i+1)%n) for k in range(2) for i in range(n)]
    mesh(name,pts,fs,'Fjord')


ogrod()


# --- In front of the castle ---------------------------------------------------------------------------------------------------

group('17  •  Fontanna i Letni Pałac')
FONT, fa = (-4.9,-1.2), radians(-41.)       # the multimedia fountain, along the moat


def fontanna():
    """A long basin with rows of jets that are lit in colours after dark, and steps to sit on."""
    p = city_parts()
    q = Rzut(p,*FONT,.0,fa)
    a, b = 2.1, .95
    q.face([(u,v,.02) for u,v in ((-a-1.,-b-1.),(a+1.,-b-1.),(a+1.,b+.9),(-a-1.,b+.9))],'Płyty')
    for v0,v1,z in ((b+.12,b+.34,.1),(b+.34,b+.56,.2),(b+.56,b+.8,.3)):
        bryla(q,-a-.3-.01*z,a+.3+.01*z,v0,v1,0.,z,K)
    for u0,u1,v0,v1 in ((-a,a,-b,-b+.12),(-a,a,b-.12,b),(-a,-a+.12,-b,b),(a-.12,a,-b,b)):
        bryla(q,u0,u1,v0,v1,0.,.15 if u1-u0 > 1. else .153,K)
    def struga(u, v, h, m, lean=0.):
        r = .035+.02*h
        for z0,z1,r0,r1 in ((.08,.55*h,r,.8*r),(.55*h,h,.8*r,.35*r)):
            q.tube((u+lean*(z0/h)**2,v,z0),(u+lean*(z1/h)**2,v,z1),r0,m,r1,6)
        lathe(q,u,v,[(.1,2.8*r),(.13,2.2*r),(.18,r)],m,7)
    barwy = ('Woda błękitna','Woda fioletowa','Woda różowa','Woda zielona')
    for i in range(13):
        u = (i-6)*.29
        struga(u,-.12,.62+.62*cos(pi*u/(2*a))**2+(.4 if i == 6 else 0.),barwy[(i//2)%4])
    for i in range(9):
        struga((i-4)*.42,-.56,.34+.14*(i%2),barwy[(i+1)%4])
        struga((i-4)*.42,.44,.42+.12*(i%2),barwy[(i+2)%4])
    p.draw('Fontanna multimedialna',0,0,0)
    c, s = cos(fa), sin(fa)
    n, m = 14, 6
    vs = [xyz(FONT[0]+c*u-s*v,FONT[1]+s*u+c*v,.1+.004*sin(3.*i+2.2*j)) for i in range(n+1) for j in range(m+1) for u,v in ((-a+.1+(2*a-.2)*i/n,-b+.1+(2*b-.2)*j/m),)]
    mesh('Niecka',vs,[(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for i in range(n) for j in range(m)],'Fjord')
    plots.reserve(*FONT,2*a+2.,2*b+2.,fa,fixed=True)
    for u,t in ((-1.3,'5fa8ff'),(0.,'d06cff'),(1.3,'ff7ab0')):
        lamp('Fontanna • światło',xyz(FONT[0]+c*u+s*.3,FONT[1]+s*u-c*.3,.5),9.,.25,t)


for name,tone,glow in (('Woda błękitna','8fd0ff',1.5),('Woda fioletowa','c79cff',1.5),('Woda różowa','ff9ac6',1.5),('Woda zielona','8ff0c0',1.4)):
    barwna = surface(name,'eef8fb',.25,glow=glow)
    barwna.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color(tone)
fontanna()


def palac(q):
    """The summer palace of the Lubomirskis: two storeys under a mansard, a bow in the middle."""
    T = 'Tynk żółty'
    a, b = 13., 6.6
    bryla(q,-a,a,-b,b,-1.,7.6,T)
    gzyms(q,-a,a,-b,b,((-1.,.9,.25),(6.9,7.7,.5),),K)
    lamany(q,-a,a,-b,b,7.7,((0.,-.5),(3.8,1.3),(5.6,5.4)),'Dachówka','Dachówka stara')
    lathe(q,0.,-b,[(-1.,4.2),(8.6,4.2),(8.7,4.7),(9.2,4.7)],T,12,pi/12)
    lathe(q,0.,-b,[(9.2,4.6),(11.,4.),(12.8,2.6),(13.8,1.),(14.2,.4),(16.,.06)],'Hełm',12,pi/12)
    for f,w in sciany(q,-a,a,-b,b):
        n = max(3,round(w/3.3))
        for i in range(n):
            u = (i+.5)*w/n-w/2
            if w > 20. and abs(u) < 4.6 and f.a-q.a < .1:
                continue
            okno(f,u,1.2,1.4,2.3,.24,K)
            okno(f,u,4.6,1.3,1.7,.22,K)
        for i in range(max(2,n//2)):
            u = (i+.5)*w/max(2,n//2)-w/2
            if abs(u) > 4.8 or w < 20.:
                lukarna(f,u,.3,8.2,1.5,1.8,2.2,J,'Dachówka',7.)
    for i in range(-2,3):
        f = Rzut(q,0.,-b,0.,i*pi/6)
        if f.seen():
            luk(f,0.,.8,1.5,5.6,.24,K,'honey',y=-4.1)


p = city_parts()
palac(Rzut(p,-8.1,.1,0.,radians(-6.),.13))
p.draw('Letni Pałac',0,0,0)
plots.reserve(-8.1,.0,3.7,2.4,radians(-6.),fixed=True)


surface('Kamień jasny','ece5d8',.7,texture=('d6ccba',(2.6,2.8,3.1),.008))


def galeria(q):
    """A shopping centre with a round glass corner at the crossing and a hotel on its back. u runs west, v south."""
    a, b, h, n = 7.3, 6.7, 1.5, 4
    s = h/n
    bryla(q,.9,a,.12,b,-.1,h,'Kamień jasny')
    bryla(q,.12,a-.02,.9,b-.02,-.1,h-.004,'Kamień jasny')      # inside the first one where they meet
    q.block((a+.9)/2,(b+.9)/2,h+.01,a-1.1,b-1.1,.02,'Papa')
    for u0,u1,v0,v1 in ((.9,a,.06,.16),(a-.08,a+.02,.1,b),(.9,a,b-.1,b),(.06,.16,.9,b)):
        bryla(q,u0,u1,v0,v1,h-.02,h+.13,K)
    for f,w in ((Rzut(q,(a+1.7)/2,.12),a-1.7),(Rzut(q,a,(b+.1)/2,0.,pi/2),b-.3)):
        m = round(w/.42)
        for i in range(m):
            u = (i+.5)*w/m-w/2
            f.face([(u-.18,-.02,.04),(u+.18,-.02,.04),(u+.18,-.02,.33),(u-.18,-.02,.33)],los.choice(('honey','amber','honey','cool')))
            for j in range(1,n):
                if (i//3+j)%4 != 0:                                # glass bays between panels of stone
                    f.face([(u-.16,-.02,j*s+.07),(u+.16,-.02,j*s+.07),(u+.16,-.02,(j+1)*s-.05),(u-.16,-.02,(j+1)*s-.05)],los.choice(('cool','cool','smoke','cool','honey')))
            f.block(u+.21,-.05,(h+s)/2,.05,.1,h-s,K)
        f.block(0,-.12,s+.0,w,.26,.03,'Stal')
    r, cx = 1.35, 1.42
    k = 26                                                         # the glass drum
    for j in range(5):
        z = j*.4
        for i in range(k):
            p0, p1 = ((cx+r*cos(2*pi*e/k),cx+r*sin(2*pi*e/k)) for e in (i,i+1))
            q.face([(*p0,z+.05),(*p1,z+.05),(*p1,z+.4),(*p0,z+.4)],los.choice(('cool','cool','smoke','cool','honey','cool')))
        lathe(q,cx,cx,[(z,r+.05),(z+.05,r+.05)],'Tynk biały',k)
    lathe(q,cx,cx,[(2.,r+.09),(2.1,r+.09)],'Tynk biały',k)
    lathe(q,cx,cx,[(2.1,.9),(2.24,.9)],'Papa',14)
    for i in range(6):                                             # a glass roof over the mall
        u = 3.4+.58*i
        for v0,z0,v1,z1 in ((1.35,h+.02,1.85,h+.3),(1.85,h+.3,2.35,h+.02)):
            q.face([(u,v0,z0),(u+.53,v0,z0),(u+.53,v1,z1),(u,v1,z1)],'cool' if i%3 else 'smoke')
    q.block(5.1,1.85,h+.31,3.5,.04,.03,'Stal')
    for u,v,w,l in ((2.,3.4,.7,.5),(3.6,3.3,.5,.5),(6.6,2.9,.5,.8),(6.5,.9,.6,.4)):
        q.block(u,v,h+.12,w,l,.2,'zinc')
    for i in range(7):                                             # a garden on the roof
        q.block(2.9+.6*i,.62,h+.06,.44,.28,.08,'Żywopłot')
    u0, u1, v0, v1, up, m = 1.5, a-.25, 4.4, 6.2, 1.55, 5
    bryla(q,u0,u1,v0,v1,h,h+up,'Tynk biały')
    gzyms(q,u0,u1,v0,v1,((h+up,h+up+.07,.05),),K)
    q.block((u0+u1)/2,(v0+v1)/2,h+up+.05,u1-u0-.1,v1-v0-.1,.02,'Papa')
    q.block((u0+u1)/2-.9,(v0+v1)/2,h+up+.16,1.1,.7,.22,'zinc')
    for f,w in sciany(q,u0,u1,v0,v1):
        k = round(w/.27)
        for i in range(k):
            for j in range(m):
                okno(f,(i+.5)*w/k-w/2,h+.07+j*up/m,.15,.2,.014,K)


p = city_parts()
galeria(Rzut(p,*pt(2.1,2.1),0.,siatka))
p.draw('Galeria Rzeszów',0,0,0)
plat('Gravel',pole(1.72,10.2,1.72,9.6),.011,'Chodnik')
PLAC = 9.9,2.7                              # the square at the end of the avenue, in front of the gate
gate = zamek.point(0.,-54.)[:2]


def wstega(name, points, w, m, z=.03, step=.5, ground=None):
    """A path of width w through (x, d) points."""
    p, way, h = city_parts(), bd._walk(points,step), ground or grunt
    for (x,d,u,v),(a,b,e,f) in zip(way,way[1:]):
        p.face([(x+v*w/2,d-u*w/2,h(d)+z),(a+f*w/2,b-e*w/2,h(b)+z),(a-f*w/2,b+e*w/2,h(b)+z),(x-v*w/2,d+u*w/2,h(d)+z)],m)
    p.draw(name,0,0,0)


def krazek(name, x, d, r, z, m, n=28):
    plat(name,[(x+r*cos(2*pi*i/n),d+r*sin(2*pi*i/n)) for i in range(n)],z,m)


krazek('Plain',*PLAC,2.35,.024,'Płyty')
krazek('Gravel',*PLAC,2.62,.012,'Chodnik')
wstega('Allée',[gate,((gate[0]+PLAC[0])/2,(gate[1]+PLAC[1])/2),PLAC],1.1,'Płyty',.034)
p = city_parts()
q = Rzut(p,*PLAC,.024)
lathe(q,0,0,[(0.,.86),(.12,.86),(.12,.78),(.07,.78)],K,20)
for i in range(18):
    a = 2*pi*i/18
    q.block(.62*cos(a),.62*sin(a),.09,.16,.16,.1,kwiaty[i%3])
for i in range(9):
    a = 2*pi*i/9
    q.block(.34*cos(a),.34*sin(a),.1,.2,.2,.13,'Żywopłot')
lathe(q,0,0,[(.05,.12),(.3,.08),(.32,.3),(.36,.3)],K,12)
for i in range(8):                                                 # benches round it
    a = 2*pi*i/8+.2
    f = Rzut(q,1.62*cos(a),1.62*sin(a),0.,a+pi/2)
    f.block(0,0,.07,.36,.1,.03,'timber')
p.draw('Boxwood • Plac Śreniawitów',0,0,0)

# The parish square with the statue of Leopold Lis-Kula, and the pedestrian street down to the summer palace.
plat('Gravel',pole(-16.4,-8.62,16.2,19.6),.011,'Chodnik')
plat('Gravel',pole(-16.4,-8.62,5.3,16.18),.0,'Bruk')
plat('Plain',pole(-12.,-9.,16.4,19.4),.03,'Płyty')
wstega('Allée',[pt(-8.9,15.),pt(-8.3,19.),pt(-8.2,23.)],1.,'Płyty',.036)
plat('Gravel',pole(-16.4,-8.7,21.7,25.),.011,'Żwir')
p = city_parts()
q = Rzut(p,*pt(-10.2,17.7),.03,siatka)
for z0,z1,w in ((0.,.07,.62),(.07,.13,.48),(.13,.56,.26),(.56,.6,.32)):
    q.block(0,0,(z0+z1)/2,w,w,z1-z0,K)
figura(q,0,0,.6,.46,'Brąz')
p.draw('Plac Farny',0,0,0)

# The chestnut avenue along the northern moat.
nw = (-.602*3.95,-.799*3.95)
KASZTANY = [(2.7+nw[0],.12+nw[1]),(-3.4+nw[0],4.7+nw[1]),(-8.6+nw[0],8.6+nw[1])]
wstega('Allée',KASZTANY,.62,'Żwir',.02)


# --- Beyond the castle ------------------------------------------------------------------------------------------------------

group('18  •  Miasto za zamkiem')


def wolne(x, d):
    """Where the city of the kit may stand."""
    u, v = x-rog0[0], d-rog0[1]
    w, s = u*gc+v*gs, v*gc-u*gs
    if not (lad(x,d) > 2.6 and od_muru(x,d) > 5. and hypot(x-PLAC[0],d-PLAC[1]) > 3.4):
        return False
    if x > 3. and lad(x,d) < 3.4 and d < 26.:                      # the boulevard along the water stays open
        return False
    return s > (32.4 if w > 2. else 27.4) and not (-17. < w < -5. and s < 40.)


def strefa(x, d):
    k, u = int(abs(3.7*x+1.9*d)//5), x*lens.scale(d)
    if d > 28. and u < 2.:
        return ('estate','estate','villas','estate','park')[k%5]
    if x > 3. and lad(x,d) < 8.:
        return ('villas','park','villas','quarter')[k%4]
    if d < 24.:
        return ('quarter','old','quarter','villas','quarter')[k%5]
    return ('villas','estate','villas','copse','villas','park')[k%6]


surface('Szkło wieży','7d9fb1',.2,.35)
surface('Szkło wieży ciemne','5f8194',.2,.35)


def olszynka(q, a, b, floors, t, seed, steps):
    """A slim tower with rounded corners: bands of glass between white slabs. steps lists (floor, share of the plan)."""
    rng, n = Random(seed), 28
    def plan(k, o=0.):
        out = []
        for i in range(n):
            e = 2*pi*(i+.5)/n
            c, s = cos(e), sin(e)
            out.append(((a*k+o)*abs(c)**.6*(1 if c > 0 else -1),(b*k+o)*abs(s)**.6*(1 if s > 0 else -1)))
        return out
    for f in range(floors):
        k = [share for g,share in steps if f >= g][-1]
        glass, slab = plan(k), plan(k,.03)
        slab = [(x*(1+.022*sin(2*atan2(y,x)+.3*f)),y*(1+.022*sin(2*atan2(y,x)+.3*f))) for x,y in slab]
        z0, z1, z2 = f*t, (f+.24)*t, (f+1)*t
        for i in range(n):
            if sin(2*pi*(i+1)/n+q.a) > .45:                        # the back is never seen
                continue
            j = (i+1)%n
            q.face([(*slab[i],z0),(*slab[j],z0),(*slab[j],z1),(*slab[i],z1)],'Tynk biały')
            q.face([(*slab[i],z1),(*slab[j],z1),(*glass[j],z1),(*glass[i],z1)],'Tynk biały')
            q.face([(*glass[i],z1),(*glass[j],z1),(*glass[j],z2),(*glass[i],z2)],rng.choice(9*('Szkło wieży',)+('Szkło wieży ciemne','Szkło wieży ciemne','honey','curtain')))
    for g,share in steps[1:]+[(floors,.0)]:                        # the terraces and the roof
        k = [s for h,s in steps if g > h][-1]
        q.face([(*p,g*t+.004) for p in plan(k,.03)],'Papa')
    return floors*t


p = city_parts()
q = Rzut(p,0.,0.,0.,.25)
top = olszynka(q,.86,.74,43,.193,1,[(0,1.),(36,.84),(40,.62)])
lathe(q,0.,0.,[(top,.2),(top+.3,.17),(top+.34,.06),(top+2.95,.014)],'Stal',8)
q.block(0,0,top+2.95,.05,.05,.05,bd._spark('ff4a30',9.))
bryla(q,-1.25,1.1,-1.05,.95,-.5,.34,'Kamień jasny')
town.put(p,-7.9,14.7,name='Olszynki Park',clear=.2)
p = city_parts()
q = Rzut(p,0.,0.,0.,.25)
olszynka(q,.92,.7,21,.193,2,[(0,1.),(18,.8)])
bryla(q,-1.1,1.1,-.9,.9,-.5,.22,'Kamień jasny')
town.put(p,-6.45,17.1,name='Olszynki Park • niższa wieża',clear=.2)

# Newer towers and the cathedral on the other bank, the stadium on this one.
for u,top,h,w,l,style,crown in ((-18.2,.462,3.2,1.2,1.2,'glass','slope'),(-15.8,.458,4.1,1.15,1.15,'ribbon','flat'),(-13.7,.455,3.4,1.1,1.2,'glass','notch'),(-6.4,.45,3.3,1.,1.,'round','flat'),(12.6,.4445,3.,1.,1.,'ribbon','steps'),(18.6,.4445,3.4,1.,1.,'glass','flat')):
    x, d = town.spot(u,top)
    k = town.size(d)
    town.put(bd.skyscraper(h*k,w*k,l*k,style=style,crown=crown,pitch=.19*k,storey=.24*k,lit=.4),x,d,siatka+.2)


def nowa_katedra(q):
    """The cathedral of the Sacred Heart: a wide modern church under a steep copper roof with a slim open belfry."""
    bryla(q,-1.1,1.1,0.,2.2,0.,.7,'f1ece1')
    dach(q,-1.1,1.1,0.,2.2,.7,1.05,0.,0.,'7fa08e','f1ece1',.08)
    for s in (-1,1):
        q.block(1.75+s*.17,.3,1.75,.12,.26,3.5,'f1ece1')
    for z in (1.4,2.3,3.):
        q.block(1.75,.3,z,.34,.22,.08,'d9d2c4')
    q.block(1.75,.3,3.75,.04,.04,.7,'e8c56a')
    q.block(1.75,.3,3.86,.26,.04,.04,'e8c56a')


p = city_parts()
nowa_katedra(p)
x, d = town.spot(-4.7,.4385)
town.put(p,x,d,siatka+.5,name='Katedra',flood=.5,scale=1.15*town.size(d))
town.put(bd.stadium(4.6,6.2,1.15,masts=4),16.8,14.6,siatka+pi/2,name='Stadion')

# The castle bridge over the Wisłok and its road.
most_a, (mx,md) = 2.12, (-18.4,11.9)
bd.put(bd.bridge(8.6,1.05,kind='beam',width=1.2,deck=.86,spans=4,tone='c9c4ba'),'Most Zamkowy',mx,md,-.42,most_a,haze=.05)
c, s = cos(most_a), sin(most_a)
town.reserve(mx,md,12.,2.,most_a)
for e,far in ((-1,[(-14.8,5.6),(-13.4,2.6)]),(1,[(-24.,20.6),(-29.,27.)])):
    wstega('Road bed',[(mx+e*4.2*c,md+e*4.2*s),(mx+e*5.4*c,md+e*5.4*s)]+far,1.1,'Asfalt' if e < 0 else bd._matter('77747c',town.haze,town.sky),.035)

town.fill(strefa,walls=('f0dfbb','e9c994','efe6d3','dfb391','d3d2c4','cfd6b6','e9d2ab'),roofs=('a8583f','86503f','a0664c','776a63','6d6864','b06f52'),
          trees=('46642f','5a7a3a','38552f','6d8542'),roof=('gable','hip','flat','gable'),slabs=(5,5,8,10,11),parks=.1,lamps=2,leafy=.95,where=wolne)
town.stats()


def brzeg():
    """Lawns on both banks, sloping into the water."""
    s = .8
    p = city_parts()
    lawn = bd._matter('7b9754',town.haze,town.sky,shade=.72,grain=.9)
    def z(x, d):
        r = lad(x,d)
        return town.base(d)-.05-.75*(1-gladko((r+.5)/1.3))
    for i in range(-58,58):
        for j in range(4,83):
            c = [(s*(i+a),s*(j+b)) for a,b in ((0,0),(1,0),(1,1),(0,1))]
            near = c[0][1] < 14.5
            if max(lad(*e) for e in c) < -.5 or min(od_muru(*e) for e in c) < 3. or min(lad(*e) for e in c) > 2.5 and near:
                continue
            p.face([(x,d,z(x,d)) for x,d in (scisnij(*e,lad,2.6) if near else e for e in c)],lawn)
    p.draw('Shore',0,0,0)


def lustro(d):
    return town.base(d)-.4


lodzie = []                                 # x, d, heading in degrees, length and strength of the wake
koszulki = ('d8433a','f4f0e6','2f6fae','f1c232','f4f0e6','2f8a5a')


def wioslarze(p, x, d, yaw, n, k=1.):
    """A racing shell with n rowers, or a skiff for one with two oars. The bow points along +u."""
    k *= town.size(d)/town.size(24.)
    l = (.5+.17*n)*k
    q = Rzut(p,x,d,lustro(d)+.015,radians(yaw))
    kadlub = [(-.5,0.),(-.3,-.026),(.0,-.034),(.3,-.024),(.5,0.),(.3,.024),(.0,.034),(-.3,.026)]
    rings(q,[[(u*l*c,v*k*c*1.5,z*k) for u,v in kadlub] for z,c in ((.0,.96),(.055,1.))],los.choice(('f4f0e6','f1c232','d8433a')))
    m = los.choice(koszulki)
    for i in range(n):
        u = ((i+.5)/n-.5)*.72*l if n > 1 else 0.
        q.vertical(u,0.,.05*k,.15*k,.024*k,m,.032*k,5)
        q.vertical(u+.008*k,0.,.15*k,.195*k,.018*k,'c9906c',.014*k,5)
        for s in ((-1,1) if n < 4 else ((-1,1)[i%2],)):
            o = (.36 if n > 3 else .28)*k
            q.tube((u+.03*k,0.,.11*k),(u-.07*k,s*o,.02*k),.007*k,'f4efe4',n=3)
            q.block(u-.075*k,s*(o+.03*k),.02*k,.03*k,.08*k,.012*k,m)
    lodzie.append((x,d,yaw,l,.55 if n > 1 else .35))


def zaglowka(p, x, d, yaw, tone):
    k = town.size(d)/town.size(30.)
    q = Rzut(p,x,d,lustro(d)+.01,radians(yaw),k)
    kadlub = [(-.3,-.07),(.05,-.085),(.24,-.045),(.34,0.),(.24,.045),(.05,.085),(-.3,.07)]
    rings(q,[[(u*c,v*c,z) for u,v in kadlub] for z,c in ((0.,.9),(.09,1.))],'f4f0e6')
    q.block(-.04,0,.1,.3,.09,.03,'a98f6d')
    q.vertical(.04,0,.09,1.02,.009,'e8e4dc',n=4)
    for a,b_,c_,m in (((.03,.0,.16),(-.31,.075,.17),(.035,.02,1.),tone),((.33,0.,.12),(.05,.05,.15),(.045,.015,.8),'f8f4ea')):
        e = tuple((u+v+w)/3+o for u,v,w,o in zip(a,b_,c_,(0.,.03,0.)))
        for r,s_ in ((a,b_),(b_,c_),(c_,a)):
            q.face([r,s_,e],m)
    lodzie.append((x,d,yaw,.6*k,.3))


p = city_parts()
for x,d,yaw,n in ((10.2,26.6,196.,8),(13.8,29.4,14.,4),(8.6,31.,170.,1),(17.6,27.4,188.,8),(21.8,30.6,10.,2),(12.4,35.4,200.,1),(-7.,21.6,226.,8),(-12.6,16.2,44.,1),(-22.4,9.3,206.,4),(-27.,8.,24.,1),(25.2,36.,186.,4)):
    wioslarze(p,x,d,yaw,n,1.25)
p.draw('Wioślarze',0,0,0)
p = city_parts()
for x,d,yaw,tone in ((8.8,41.6,20.,'f8f4ea'),(11.6,45.4,160.,'f8f4ea'),(14.6,40.6,200.,'e8574a'),(17.8,46.6,30.,'f8f4ea'),(21.4,42.,170.,'f1c232'),(24.6,49.4,15.,'f8f4ea'),(29.,45.2,190.,'5f9bcf'),(7.4,37.4,150.,'f8f4ea')):
    zaglowka(p,x,d,yaw,tone)
bd.veil(p,town.air(42.),0.,town.sky).draw('Żagle',0,0,0)


def woda():
    """The river and the reservoir: lanes of wind, wakes, and the path of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .014
    for slot,value in (('Roughness',.16),('Metallic',.2),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('2b5661')
    ramp.color_ramp.elements[1].color = color('4d8290')

    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']

    def razy(op, a, b):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node

    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]

    mix = add('ShaderNodeMixRGB')
    link(field('Wiatr'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('93bccb')
    link(mix.outputs[0],bs.inputs['Base Color'])
    parts = []                              # the sun sets on one side and rises on the other. Each has a path of its own
    for label,share in (('Zachód',dict(evening=1.25,dusk=.14)),('Wschód',dict(dawn=.7))):
        node = razy('MULTIPLY',field(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    link(razy('MULTIPLY',razy('ADD',*parts).outputs[0],grain((2.4,2.4,1.),.45,.64)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f0f8f6')
    link(razy('MULTIPLY',field('Piana'),grain((6.4,6.4,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])

    xs, ds = np.linspace(-46.,46.,231), np.linspace(1.,61.,181)
    vs, fs, index = [], [], {}
    pola = {'Piana':[],'Wiatr':[],'Zachód':[],'Wschód':[]}

    def corner(i, j):
        if (i,j) not in index:
            x, d = float(xs[i]), float(ds[j])
            index[i,j] = len(vs)
            piana = 0.
            for p,q,yaw,l,power in lodzie:
                if abs(x-p) < 5. and abs(d-q) < 5.:
                    c, s = cos(radians(yaw)), sin(radians(yaw))
                    back, side = -((x-p)*c+(d-q)*s)-.2*l, abs((d-q)*c-(x-p)*s)
                    if back > -.5*l and side < 2.*l:
                        e = max(0.,back)
                        piana = max(piana,power*exp(-((side-.1-.2*e)/(.09+.05*e))**2)*exp(-e/1.9))
            u = x*lens.scale(d,lustro(d))
            pola['Piana'].append(min(1.,piana))
            pola['Wiatr'].append(max(0.,min(.6,.12+.44*(.5+.5*sin(.62*d+.9*sin(.3*x+.4)+.16*x)*cos(.31*d-.07*x+1.)))))
            for label,place in (('Zachód',sunset),('Wschód',sunrise)):
                pola[label].append(exp(-((u-place)/(1.3+.03*max(0.,60.-d)))**2))
            vs.append(xyz(x,d,lustro(d)+.012*sin(1.4*x+3.3*d+.8*sin(.9*x-.6*d))+.008*cos(1.9*x-5.2*d)+.014*piana))
        return index[i,j]
    for i in range(len(xs)-1):
        for j in range(len(ds)-1):
            if lad((xs[i]+xs[i+1])/2,(ds[j]+ds[j+1])/2) < .55:
                fs.append((corner(i,j),corner(i+1,j),corner(i+1,j+1),corner(i,j+1)))
    ob = mesh('Wisłok',vs,fs,'Fjord',True)
    for label,values in pola.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


brzeg()
woda()
bd._fade(material('Fjord'),(10.,.02,92.,.3),town.sky)

group('20  •  Horyzont')
pola = bd.plain('Pola',7,near=80.,far=170.,level=town.base(80.)-.05,top=.402,turn=.13,cell=(7.,6.4),haze=(.2,.46),paint=60.,fill=False,woods=.3,villages=.1)
pola.storey, pola.pitch = .19,.15
pola.fill(kinds=pola.farmland,paving='93905a',lamps=0,glow=.12,leafy=.55,roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e'),
          crops=('d8bd6a','8fa552','c9b46a','6f8f4a','e0cb84','a7b45c'))
pola.stats()
# The valley of the Wisłok opens in the middle, behind the tower of the castle. The hills rise on both sides of it.
bliskie = bd.hills('Pogórze Dynowskie',[(-34,1.3),(-28,1.75),(-22,1.05),(-16.5,1.8),(-12,1.15),(-7.4,1.6),(-3.4,.95),(0,.6),(4,.45),(7,.75),(10.6,1.5),(15,.95),(19.6,1.75),(25,1.15),(34,1.6)],
                   176.,.4035,haze=.2,seed=3,rugged=.14,detail=.5,lights=60)
bd.hills('Pogórze Przemyskie',[(-34,2.1),(-25,2.35),(-19,1.8),(-13,2.25),(-7,1.95),(-2,1.35),(3.6,.95),(8,1.3),(13.4,2.1),(18,1.7),(25,2.3),(34,1.9)],
                  204.,.402,haze=.4,seed=5,rugged=.14,detail=.5)
# From left to right: Halicz and Tarnica, the long backs of Połonina Caryńska and Połonina Wetlińska, Smerek.
bd.mountains('Bieszczady',[(-34,1.5),(-24,1.9),(-18,2.3),(-14.6,2.85),(-13.2,3.1),(-11.6,2.55),(-9.4,2.1),(-7.6,2.6),(-4.8,2.8),(-2.6,2.55),(-1.,2.),(.8,2.45),(2.6,2.65),(5.4,2.5),(7.8,2.05),(10.2,2.6),(12.4,2.1),(17.,1.8),(24.,1.6),(34,1.5)],
             236.,.402,haze=.58,rugged=.3,cover=('6d7a66','a09a68'),seed=9,detail=.6)


def zbocze(u, t):
    """A point on the front of the nearer hills, between the vertices of their grid."""
    us, i = bliskie.us, int(np.clip(np.searchsorted(bliskie.us,u)-1,0,len(bliskie.us)-2))
    j = min(bliskie.rows-1,int(t*bliskie.rows))
    a, b = (u-us[i])/(us[i+1]-us[i]), t*bliskie.rows-j
    g = bliskie.points
    p = (1-a)*(1-b)*g[i,j]+a*(1-b)*g[i+1,j]+(1-a)*b*g[i,j+1]+a*b*g[i+1,j+1]
    return tuple(float(v) for v in p)


def zagony():
    """The long narrow strip fields of the foothills, each farm with its own ribbon up the slope."""
    r, b = Random(1848), city_parts()
    lany = ('857a3c','5d7036','776c36','4f6830','94864a','69643a','64783a','7a7538')
    taken = []
    for _ in range(900):
        w, n, lean = r.uniform(.07,.15), r.randint(5,17), r.uniform(-1.1,1.1)
        u, t0, long, wide = r.uniform(-24.,24.), r.uniform(.12,.62), r.uniform(.16,.4), n*w
        t1 = min(.93,t0+long)
        if len(taken) > 34 or t1-t0 < .14 or any(u < q+.2 and u+wide > p-.2 and t0 < e+.07 and t1 > s-.07 for p,q,s,e in taken) or lens.see(*bliskie.crest(u+wide/2))[1] > .391:
            continue
        taken.append((u,u+wide,t0,t1))
        last, k = None, r.uniform(0,6.)
        for i in range(n):
            last = m = r.choice([q for q in lany if q != last])
            a, s, e = u+w*i, t0+.05*sin(.55*i+k), t1+.06*sin(.4*i+1.7*k)
            if e-s < .06:
                continue
            rows = [[(x,d-.9,z+.07) for x,d,z in (zbocze(a+o+lean*(v-t0),v) for o in (0.,.96*w))] for v in (s+(e-s)*j/7 for j in range(8))]
            for (p0,p1),(q0,q1) in zip(rows,rows[1:]):
                b.face([q0,q1,p1,p0],m)
    bd.put(b,'Zagony',0,0,0,haze=.26,paint=True,sky=.05)


def cerkiew(q):
    """A wooden church of the foothills: dark logs, steep shingled roofs, a tower with an onion, limes round it."""
    W, D = '5a4636','3b3836'
    bryla(q,-.9,.9,-1.7,1.5,-.3,1.,W)
    r = Rzut(q,0.,0.,0.,pi/2)
    dach(r,-1.7,1.5,-.9,.9,1.,1.5,0.,.5,D,W,.16)
    bryla(q,-.55,.55,-2.6,-1.5,-.3,2.5,W)
    lathe(q,0.,-2.05,[(2.4,.95),(2.9,.62),(3.2,.38),(3.5,.5),(3.75,.42),(4.1,.12),(4.7,.04)],D,8,pi/8)
    lathe(q,0.,.4,[(2.3,.2),(2.7,.2),(2.8,.3),(3.05,.22),(3.5,.04)],D,8,pi/8)


zagony()
for u,k,a in ((-6.6,.115,.7),(9.7,.12,-.6),(-17.2,.12,.5)):
    x, d, z = zbocze(u,.06)
    k = k/lens.scale(d)
    p = city_parts()
    cerkiew(p)
    bd.put(p,'Drewniany kościół',x,d-1.,z+.02,a,haze=.24,paint=True,sky=.08,scale=k)
    p = city_parts()
    for i in range(6):
        o = (-5.4,-3.6,-2.2,2.3,3.9,5.8)[i]
        e = los.uniform(.7,1.1)
        lathe(p,o,los.uniform(-.6,1.4),[(-.4,.3*e),(.4*e,.85*e),(1.2*e,.9*e),(2.*e,.5*e),(2.4*e,.08)],los.choice(('4d6838','5a7a3a','43603a')),7)
    bd.put(p,'Lipy przy kościele',x,d-.9,z,0.,haze=.28,paint=True,sky=.08,scale=k)


group('21  •  Zieleń')
odmiany = ('3f6a30','568438','6f9c40','8bb04e','a9c062','3a6129','d3b254','87a14a','a2b45a')
lombok = [foliage('Liść '+h,h) for h in odmiany]+[foliage('Kwiat kasztana','f6ecd8')]
dalekie = [bd._fade(foliage('Liść daleki '+h,h),town.haze,town.sky) for h in odmiany]


class Zielen:
    """Broadleaf trees. Lobes of overlapping leaves close round a dark core. Chestnuts carry white candles."""
    def __init__(self, name, paleta=lombok, breeze=.34):
        self.name, self.breeze, self.leaves, self.wood = name, breeze, Batch(paleta), city_parts()

    def drzewo(self, x, d, h, r, *, n=230, tones=(1,1,2,2,3), z=0., trunk=.2, kwiaty=0):
        los = Random(round(x*971)+round(d*389))
        z -= .01
        span = TreeSpan(x,d,z,self.leaves)
        self.wood.vertical(x,d,z-.05,z+.56*h,.028*h+.006,'Bark',.018*h,5)
        middle, tall, first = z+h*(1+trunk)/2, h*(1-trunk)/2, los.uniform(0,pi)
        lobes = [(0.,0.,-.1,.72),(los.uniform(-.2,.2),los.uniform(-.2,.2),.5,.5)]
        for j in range(6):
            a, o = first+j*pi/3+los.uniform(-.3,.3), los.uniform(.42,.62)
            lobes.append((o*cos(a),o*sin(a),los.uniform(-.42,.24),los.uniform(.38,.58)))
        total = sum(q*q for *_,q in lobes)
        for a,b,c_,q in lobes:
            m, spin = max(6,round(n*q*q/total)), los.uniform(0,2*pi)
            for j in range(m):
                s = 1-1.7*(j+.5)/m
                e, t = sqrt(1-s*s), spin+2.39996*j
                o, f = Vector((e*cos(t),e*sin(t),s)), q*los.uniform(.86,1.1)
                at = Vector((x+(a+o.x*f)*r,d+(b+o.y*f)*r,middle+(c_+o.z*f)*tall))
                side = Vector((-sin(t),cos(t),0))
                along = side.lerp(o.cross(side),los.random())
                along = (along+o*los.uniform(-.34,.34)).normalized()
                wide = (o.cross(along)+o*los.uniform(-.3,.3)).normalized()
                l = r*los.uniform(.1,.165)*(260/n)**.42
                tone = 0 if s < -.2 and los.random() < .6 else los.choice(tones)
                self.leaves.face([xyz(*(at+w)) for w in (-along*l,wide*l*.62,along*l,-wide*l*.62)],tone)
        for j in range(kwiaty):                                    # upright candles on the crown
            s, t = los.uniform(.05,.9), los.uniform(0,2*pi)
            e = sqrt(1-s*s)
            u, v, w, l = x+1.02*e*cos(t)*r, d+1.02*e*sin(t)*r, middle+(s+.02)*tall, .1*r
            for a in (0.,pi/2):
                self.leaves.face([xyz(u+i*l*cos(a),v+i*l*sin(a),w+k*l) for i,k in ((-.6,0.),(.6,0.),(.12,2.2),(-.12,2.2))],9)
        # The core keeps the light from shining straight through the crown.
        core = [[(x+r*q*cos(j*pi/3),d+r*q*sin(j*pi/3),middle+tall*c_) for j in range(6)] for c_,q in ((-.8,.36),(-.15,.74),(.6,.42))]
        for low,high in zip(core,core[1:]):
            for j in range(6):
                self.leaves.face([xyz(*w) for w in (low[j],low[(j+1)%6],high[(j+1)%6],high[j])],5)
        self.leaves.face([xyz(*w) for w in core[2]],5)
        span.finish()

    def gotowe(self):
        ob = self.leaves.flush(self.name)
        ob['breeze'] = self.breeze
        self.wood.draw('Pnie',0,0,0)


odcienie = ((1,1,2),(1,2,2,3),(2,2,3),(1,2,3),(0,1,1,2),(2,3,7),(1,2,8))
drzewa = 0


def sadz(gaj, x, d, h, r, room=1.3, *, fixed=True, **kind):
    """Plant a tree if there is room for it."""
    global drzewa
    if not plots.fits(x,d,room*r,room*r):
        return False
    plots.reserve(x,d,room*r,room*r,fixed=fixed)
    gaj.drzewo(x,d,h,r,**kind)
    drzewa += 1
    return True


aleje = Zielen('Avenue foliage')
for s0,s1 in ((-25.4,-2.6),(8.2,30.4)):
    n = round((s1-s0)/1.3)
    for i in range(n):
        s = s0+(i+.5)*(s1-s0)/n
        for w in (-1.47,1.47):
            x, d = pt(w,s)
            k = skala(d)
            aleje.drzewo(x,d,.9*k*los.uniform(.92,1.1),.31*k,n=210,z=.012,trunk=.28,tones=los.choice(odcienie))
for w0,w1 in ((-25.,-10.2),(3.,27.)):
    n = round((w1-w0)/1.3)
    for i in range(n):
        w = w0+(i+.5)*(w1-w0)/n
        for s in (-1.47,1.47):
            x, d = pt(w,s)
            if abs(x) < 20.:
                k = skala(d)
                aleje.drzewo(x,d,.86*k*los.uniform(.92,1.1),.3*k,n=200,z=.012,trunk=.28,tones=los.choice(odcienie))
aleje.gotowe()

kasztany = Zielen('Chestnut avenue')
way, gone = bd._walk(KASZTANY,.1), .5
for (x,d,u,v),(a,b,*_) in zip(way,way[1:]):
    gone += hypot(a-x,b-d)
    if gone > 1.16:
        gone = 0.
        for o in (-.52,.52):
            if hypot(x-v*o-FONT[0],d+u*o-FONT[1]) > 1.6:
                kasztany.drzewo(x+v*o,d-u*o,los.uniform(.74,.9),.36,n=300,z=teren(x+v*o,d-u*o)-.04,trunk=.24,tones=los.choice(((1,2,2,3),(1,1,2,2),(0,1,2,2))),kwiaty=16)
kasztany.gotowe()

ogrodowe = Zielen('Museum gardens')
w0, w1, s0, s1 = OGROD
for i in range(9):                                                 # limes behind the parterres and along their eastern edge
    ogrodowe.drzewo(*pt(w0+.4+(w1-w0-.8)*i/8,s1+.34),.86,.33,n=230,z=.02,tones=los.choice(odcienie))
for w,s in ((-9.6,8.4),(-9.7,9.6),(-9.6,14.),(-9.9,15.2),(-12.2,7.7),(-14.,7.6),(-15.6,7.6),(-7.6,6.9),(-7.9,5.7),(-8.,3.2)):
    ogrodowe.drzewo(*pt(w,s),los.uniform(.8,1.),.36,n=250,tones=los.choice(odcienie))
for i in range(260):                                               # the parish square and the slope to the palace
    w, s = los.uniform(-16.2,-8.9), los.uniform(16.3,25.)
    x, d = pt(w,s)
    if not (-12. < w < -8.9 and 16.2 < s < 19.5) and hypot(x-FONT[0],d-FONT[1]) > 3.2 and hypot(x+8.1,d) > 2.3 and od_muru(x,d) > 4.6 and abs(w+8.2) > .8:
        sadz(ogrodowe,x,d,los.uniform(.72,.95),los.uniform(.3,.4),1.5,n=230,z=.011,tones=los.choice(odcienie))
for i in range(200):                                               # the square at the gate, and lawns beside the bridge
    a, r = los.uniform(0,2*pi), los.uniform(2.7,4.6)
    x, d = PLAC[0]+r*cos(a), PLAC[1]+r*sin(a)
    w, s = (x-rog0[0])*gc+(d-rog0[1])*gs, (d-rog0[1])*gc-(x-rog0[0])*gs
    if od_muru(x,d) > 3. and abs(w) > 1.8 and hypot(x-gate[0],d-gate[1]) > 1.2 and (x > PLAC[0]-1. or d < PLAC[1]-2.):
        sadz(ogrodowe,x,d,los.uniform(.7,.9),los.uniform(.3,.36),1.4,n=230,z=teren(x,d)-.04 if od_muru(x,d) < 4.2 else -.09,tones=los.choice(odcienie))
ogrodowe.gotowe()

podworkowe = Zielen('Courtyard trees')
for a,b,c_,e in podworza:
    k = skala((a[1]+c_[1])/2)
    for _ in range(34):
        m, g = los.uniform(.1,.9), los.uniform(.1,.9)
        x, d = ((a[i]*(1-m)+b[i]*m)*(1-g)+(e[i]*(1-m)+c_[i]*m)*g for i in (0,1))
        if abs(x) < 20.5:
            sadz(podworkowe,x,d,los.uniform(.62,.95)*k,los.uniform(.26,.38)*k,1.5,n=170,z=.026,tones=los.choice(odcienie))
podworkowe.gotowe()

nadbrzezne = Zielen('Riverside avenue',dalekie)
for i in range(1500):                                              # both banks of the river, the boulevard and the edge of the lake
    x, d = los.uniform(-24.,24.), los.uniform(2.,34.)
    r, k = lad(x,d), town.size(d)
    if .75 < r < 2.9 and od_muru(x,d) > 4.4 and abs(x*lens.scale(d)) < 21.5 and abs((x-mx)*sin(most_a)-(d-md)*cos(most_a)) > 1.1 and hypot(x+7.9,d-14.7) > 1.8 and hypot(x+6.45,d-17.1) > 1.7 and (r > 1.6 or los.random() < .35):
        h = los.uniform(.66,1.)*k
        sadz(nadbrzezne,x,d,h,.4*h,1.7,n=130,z=town.base(d)-.08,tones=los.choice(odcienie))
nadbrzezne.gotowe()
print('TREES',drzewa)


group('22  •  Ruch i ludzie')


def auto(p, x, d, a, paint, k=1.1, z=-.1):
    q = Rzut(p,x,d,z,a,k)
    rings(q,[[(u*c,v*c,w) for u,v in ((-.2,-.08),(.2,-.08),(.2,.08),(-.2,.08))] for w,c in ((.03,.94),(.06,1.),(.1,.98))],paint)
    rings(q,[[(u,v,w) for u,v in r] for w,r in ((.1,((-.15,-.07),(.09,-.07),(.09,.07),(-.15,.07))),(.155,((-.11,-.058),(.03,-.058),(.03,.058),(-.11,.058))))],'cool')
    q.block(-.04,0,.158,.14,.11,.008,paint)
    q.block(0,0,.03,.31,.17,.05,'Żelazo')
    for v in (-.05,.05):
        q.block(.198,v,.075,.012,.03,.022,'opal')
        q.block(-.198,v,.075,.012,.03,.022,'c0392b')


def autobus(p, x, d, a, k, z=-.1):
    """A city bus, white with a blue skirt. The nose points along +u."""
    q = Rzut(p,x,d,z,a,k)
    for z0,z1,o,m in ((.04,.16,1.,'3a78b5'),(.16,.31,.985,'cool'),(.31,.36,1.,'f3f0ea')):
        rings(q,[[(-.56,-.12*o,z),(.56,-.12*o,z),(.56,.12*o,z),(-.56,.12*o,z)] for z in (z0,z1)],m)
    for u in (-.4,-.12,.14,.4):
        q.block(u,0,.24,.024,.244,.14,'f3f0ea')
    q.block(-.1,0,.375,.46,.14,.03,'dfe3e5')
    for u in (-.34,.34):
        q.block(u,0,.045,.11,.246,.09,'Żelazo')


lakiery = ('b8322b','e8e4dc','31475f','8d959c','2c3136','d9a43a','5f7f8c','efece6','f4f1ea','6f1f24')
p = city_parts()
for south,a0,a1 in ((True,-24.6,-2.6),(True,2.6,29.6),(False,-23.,-2.8),(False,2.8,26.)):
    for e in (-1,1):                                               # traffic keeps to the right
        for o in (.45,.95):
            t = a0+los.uniform(.2,1.4)
            while t < a1:
                x, d = pt(e*o,t) if south else pt(t,e*o)
                turn = siatka+(pi/2 if south else 0.)+(0. if (e > 0) == south else pi)
                k = 1.12*skala(d)
                bus = o > .9 and los.random() < .09
                if abs(x) < 20.:
                    (autobus(p,x,d,turn,k) if bus else auto(p,x,d,turn,los.choice(lakiery),k))
                t += los.uniform(.8,4.2)+(.9 if bus else 0.)
for w0,s0,w1,s1,n in ((-23.,10.5,-19.,10.5,3),(2.4,9.95,9.6,9.95,8),(10.2,-9.,10.2,-2.4,6),(10.3,2.4,10.3,9.,6),(2.4,-9.9,9.4,-9.9,7),(-11.,-9.9,-2.4,-9.9,8),(10.3,10.8,10.3,16.6,5),(2.4,17.3,9.6,17.3,7),(10.3,18.2,10.3,24.,5),(3.,24.8,9.6,24.8,6),
                      (11.,9.95,17.4,9.95,5),(11.,17.3,17.4,17.3,5),(11.,-9.9,18.,-9.9,6),(-13.9,-9.,-13.9,-2.4,5),(-16.1,2.4,-16.1,9.2,5),(4.4,26.,4.4,30.4,4),(10.3,25.8,10.3,31.,4),(-16.8,20.8,-16.8,26.,4),(18.1,2.4,18.1,9.,4)):
    for i in range(n):                                             # parked along the side streets
        t = (i+los.uniform(.3,.7))/n
        x, d = pt(w0+(w1-w0)*t,s0+(s1-s0)*t)
        if los.random() < .85 and abs(x) < 20.5:
            auto(p,x,d,siatka+(pi/2 if s0 != s1 else 0.),los.choice(lakiery),1.08*skala(d))
for o,e,n in ((-.24,1,3),(.24,-1,4)):                              # over the castle bridge
    for i in range(n):
        u = -3.4+6.8*(i+los.uniform(.2,.8))/n
        auto(p,mx+cos(most_a)*u-sin(most_a)*o,md+sin(most_a)*u+cos(most_a)*o,most_a+(0. if e > 0 else pi),los.choice(lakiery),.95,.53)
p.draw('Samochody',0,0,0)

ruhy = ('d8433a','2f6fae','f1c232','f4f0e6','3f7a5a','a64d79','4a4f58','e08a3c','7fb0c8','c9b79a')
spacer = []
for name,w0,w1,s0,s1,n,z in (('rynek',-22.4,-17.4,12.3,18.2,30,.03),('pomnik',-6.9,-2.,2.1,7.,20,.02),('farny',-11.8,-9.1,16.6,19.2,11,.03),('3 maja',-8.7,-7.8,15.4,23.,14,.036),('ogród',-8.3,-2.2,7.7,13.7,9,.02),
                             ('galeria',2.3,9.6,1.75,2.02,12,.012),('chodnik',-1.7,-1.24,-20.,30.,26,.012),('chodnik',1.24,1.7,-20.,30.,26,.012),('chodnik',3.,24.,-1.7,-1.24,12,.012)):
    for _ in range(n):
        x, d = pt(los.uniform(w0,w1),los.uniform(s0,s1))
        if hypot(x-POMNIK[0],d-POMNIK[1]) > 2.5 and abs(x) < 20.5:
            spacer.append((x,d,z,los.choice((1,2,2,3,4))))
for _ in range(16):
    a, r = los.uniform(0,2*pi), los.uniform(1.,2.2)
    spacer.append((PLAC[0]+r*cos(a),PLAC[1]+r*sin(a),.024,los.choice((1,2,3))))
for _ in range(13):                                                # on the round footbridge
    a = los.uniform(0,2*pi)
    spacer.append((KLADKA[0]+R*cos(a),KLADKA[1]+R*sin(a),.92,los.choice((1,1,2))))
c, s = cos(fa), sin(fa)
for _ in range(18):                                                # by the fountain
    u, v, z = los.choice(((los.uniform(-2.,2.),1.18,.1),(los.uniform(-2.,2.),1.4,.2),(los.uniform(-2.8,2.8),-1.5,.02)))
    spacer.append((FONT[0]+c*u-s*v,FONT[1]+s*u+c*v,z,1 if v > 0 else los.choice((1,2,3))))
strollers('Przechodnie',62,spacer,ruhy,.21)
spacer = [(*zamek.point(los.uniform(-2.4,2.4),v)[:2],taras-1.35*M,los.choice((1,2,2))) for v in (-40.,-43.,-47.,-51.)]
for _ in range(9):
    spacer.append((*zamek.point(los.uniform(-26.,26.),los.uniform(-33.,-29.5))[:2],taras-.04*M,los.choice((1,2,2,3))))
strollers('Goście zamku',63,spacer,ruhy,.19)

p = city_parts()
for i in range(6):                                                 # flags at the monument, by turns of Poland and of the city
    x, d = pt(-6.7+.62*i,2.05)
    p.vertical(x,d,0.,1.5,.02,'Stal',.012,5)
    lathe(p,x,d,[(1.49,.03),(1.54,.03),(1.56,.005)],'Złoto',6)
    tricolour('Flaga • pomnik',x+.02,d,1.46,.5,['f7f4ec','d22f3c'] if i%2 == 0 else ['3b6fb6','f7f4ec'],-.25+.06*(i%3))
x, d = pt(-17.9,15.8)
p.vertical(x,d,0.,1.2,.016,'Stal',.01,5)
tricolour('Flaga • ratusz',x+.02,d,1.18,.42,['f7f4ec','d22f3c'],-.2)
p.draw('Maszty',0,0,0)


group('23  •  Światła')
slupy = city_parts()


def latarnia(x, d, power=0., h=.78, arms=2, z=0., tint='ffbd74', turn=siatka):
    """A lantern with one or two globes. Only those with power light the ground."""
    k = skala(d)
    q = Rzut(slupy,x,d,z,turn,k)
    lathe(q,0,0,[(-.05,.04),(.07,.02),(h,.012)],'Żelazo',5)
    for s in ((-1,1) if arms == 2 else (0,)):
        if s:
            q.tube((0,0,h-.05),(s*.1,0,h),.009,'Żelazo',n=4)
        lathe(q,s*.1,0,[(h,.018),(h+.04,.046),(h+.09,.04),(h+.12,.008)],'opal',6)
    if power:
        lamp('Latarnia',xyz(x,d,z+k*(h+.18)),2.6*power*k*k,.08,tint)


for s0,s1 in ((-22.6,-3.2),(3.4,30.)):
    n = round((s1-s0)/2.7)
    for i in range(n+1):
        latarnia(*pt(.0,s0+i*(s1-s0)/n),9. if i%2 == 0 else 0.,.9)
for w0,w1 in ((-20.,-10.6),(3.6,20.)):
    n = round((w1-w0)/2.8)
    for i in range(n+1):
        x, d = pt(w0+i*(w1-w0)/n,0.)
        if abs(x) < 20.:
            latarnia(x,d,9. if i%2 == 0 else 0.,.9,turn=siatka+pi/2)
for w,s,power in ((-22.2,12.6,9.),(-19.4,13.,9.),(-21.,17.8,9.),(-6.8,6.8,8.),(-2.2,6.6,0.),(-8.3,10.6,8.),(-2.3,10.6,8.),(-5.2,13.8,0.),(-9.2,16.6,9.),(-11.7,19.2,0.),(-8.8,21.,8.),(-13.2,22.4,0.),
                  (10.25,-5.6,8.),(10.3,5.6,8.),(10.3,13.6,8.),(5.8,17.25,8.),(5.8,-9.8,8.),(-6.6,-9.85,8.),(10.3,21.,8.),(6.,24.75,8.),(-16.2,6.,8.),(14.,9.9,0.),(14.,17.3,8.),(-16.6,23.4,8.),(5.,9.9,8.),(-13.8,-6.,8.)):
    x, d = pt(w,s)
    if abs(x) < 20.5:
        latarnia(x,d,power,.78,1)
for i in range(4):
    a = pi/4+i*pi/2
    latarnia(PLAC[0]+1.95*cos(a),PLAC[1]+1.95*sin(a),9. if i%2 == 0 else 0.,.8,2)
way, gone, i = bd._walk(KASZTANY,.2), .8, 0
for (x,d,u,v),(a,b,*_) in zip(way,way[1:]):
    gone += hypot(a-x,b-d)
    if gone > 2.6:
        latarnia(x,d,8. if i%2 == 0 else 0.,.6,1,teren(x,d)-.04)
        gone, i = 0., i+1
slupy.draw('Latarnie',0,0,0)


def reflektor(name, a, b, power, wide, tint='ffcf96'):
    """A floodlight from a to b. Bright at night and dusk, dark by day."""
    ob = lamp(name,xyz(*a),power,wide,tint,xyz(*b))
    for frame,phase in moments:
        key(ob.data,'energy',power*dict(day=.0,dawn=.35,evening=.1,dusk=.75,night=1.)[phase],frame)


for a,b,power,wide in (((-64.,-16.,-1.),(-29.,-12.,9.),62,.5),((-64.,14.,-1.),(-29.,14.,9.),62,.5),((-22.,-64.,-1.),(-18.,-27.5,9.),54,.5),((22.,-64.,-1.),(18.,-27.5,9.),54,.5),
                       ((-12.,-58.,2.),(-1.,-29.,34.),110,.4),((-34.,-46.,12.),(-2.,-24.,40.),120,.4),((-46.,-60.,-3.),(-42.,-41.,2.),22,.6),((46.,-60.,-3.),(43.,-42.,2.),22,.6),((-60.,46.,-3.),(-43.,42.,2.),22,.6)):
    reflektor('Zamek • reflektor',zamek.point(*a),zamek.point(*b),power,wide)
q = Rzut(city_parts(),*POMNIK,0.,radians(16.),.15)
for a,b,power in (((-15.,-15.,1.),(-5.,-1.,17.),80),((15.,-15.,1.),(5.,-1.,17.),80),((-9.,9.,2.),(-3.,1.,24.),26),((9.,9.,2.),(3.,1.,24.),26)):
    reflektor('Pomnik • reflektor',q.point(*a),q.point(*b),power,.4,'ffe2bd')
q = Rzut(city_parts(),*pt(-9.2,10.7),0.,zachod,.142)
for a,b,power in (((-6.,-14.,1.),(-2.,0.,13.),30),((8.,-13.,1.),(3.,0.,13.),26),((-26.,6.,2.),(-7.5,12.,9.),34)):
    reflektor('Bernardyni • reflektor',q.point(*a),q.point(*b),power,.4)
q = Rzut(city_parts(),*pt(-12.6,17.6),0.,zachod,.118)
for a,b,power in (((-14.,-14.,1.),(-1.,-1.,25.),42),((10.,-14.,1.),(1.,-1.,24.),30)):
    reflektor('Fara • reflektor',q.point(*a),q.point(*b),power,.4)
q = Rzut(city_parts(),*pt(-17.9,17.2),.03,siatka,.118)
for a,b,power in (((-10.,-24.,1.),(-5.,-8.,9.),20),((9.,-24.,1.),(5.,-8.,9.),20)):
    reflektor('Ratusz • reflektor',q.point(*a),q.point(*b),power,.4)
