"""Częstochowa. Jasna Góra at the head of the Avenue of the Blessed Virgin Mary, looking west by north at bearing 284 degrees.

The avenue climbs to the monastery at bearing 274, so it comes down to the lower right and the houses on its north side show
their fronts. The church stands east to west: the viewer sees the choir, the Chapel of Our Lady beside it (north, on the right),
the two domed chapels and the gate on the south flank, and the tower that rises over the west end. Biegański Square opens half way
down with the town hall on its south side and St James's opposite. The cathedral of the Holy Family (choir to the viewer, spires
at the far end) stands at the left edge, brought in from a kilometre farther east. The Jura with the castle of Olsztyn (119
degrees) lies behind the viewer. What shows beyond the hill is the west: the ponds of Lisiniec, the slabs and the hospital of
Parkitka (moved in from the right), fields with spoil heaps of the iron ore mines, the mast of Klepaczka and the pine woods of
Herby. Walking pilgrims fill the south carriageway, eight groups under their own colours, and climb the meadow.
"""
from math import atan2, ceil, cos, hypot, pi, radians, sin, sqrt, tan
from random import Random

from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 16.5, 205., 6.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,6.,4.))
eye = 0., -distance*cos(tilt)

import backdrop as bd  # reads the camera above
from city_plots import Plots, tramway
from civic import lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

los, plots = Random(1382), Plots()
aleje, blisko = radians(10.), 10.           # turn of the avenue, and the depth where the ground starts to fall away

for name,tone,shade in (
        ('Tynk','f2e3c4','d5c19b'), ('Tynk biały','faf4e6','e1d7c3'), ('Tynk żółty','efcf8c','d1ab62'), ('Tynk różowy','e4b69f','c69179'),
        ('Tynk zielony','c8cfae','a5af8a'), ('Tynk szary','cdc8bf','aba59a'), ('Tynk piaskowy','e1cca2','c2a779'), ('Tynk ceglany','d39a7a','ad7154'),
        ('Tynk błękitny','bccad0','96a8b0'), ('Kamień','dfd3bd','beb098'), ('Cokół','b3a99a','958b7c'),
        ('Asfalt','77747a','5f5d64'), ('Kostka','938a82','7b726b'), ('Chodnik','c2b7a8','a59b8c'), ('Bruk','cdbfa8','afa18b'), ('Żwir','d9c8a5','c0aa82'),
        ('Trawa','7b9f50','597f3a'), ('Łąka','8aa857','67883f'), ('Papa','8a868a','6e6a70'),
        ('Blacha','7c8791','616b75'), ('Blacha brązowa','75574b','5a4138'), ('Blacha zielona','6f9684','53776a')):
    surface(name,tone,.76,texture=(shade,(2.6,2.8,3.1),.01))
city_paving(surface('Płyty','dccab0',.78,texture=('c4b092',(2.6,2.8,3.1),.008)),.3,.3,aleje)
city_paving(surface('Płyty ciemne','b59f8c',.78,texture=('998472',(2.6,2.8,3.1),.008)),.24,.24,aleje)
for name,tone,shade in (('Dachówka','b9623f','8a4430'), ('Dachówka stara','9b5b44','713f30'), ('Dachówka jasna','c97e57','a35e3f'), ('Dachówka brązowa','875a4a','633f34')):
    city_pantiles(name,tone,shade,rib=.1,course=.055)
city_bond(surface('Cegła','a9593e',.8,texture=('813d2b',(3.,3.,3.),.01)))
city_bond(surface('Cegła jasna','dcc296',.8,texture=('bd9c6d',(3.,3.,3.),.01)))
city_bond(surface('Wapień','d9d1c0',.85,texture=('b0a795',(2.4,2.4,2.8),.014)),True)
surface('Skała','d8d2c4',.9,texture=('a39c8e',(4.,4.,5.),.05))
surface('Miedź','71a390',.5,.2,('50806e',(3.1,3.3,1.4),.012))
surface('Hełm','4d5450',.45,.35,('363c39',(3.1,3.3,1.4),.01))
surface('Złoto','f0c25e',.28,.7)
surface('Żelazo','2f3438',.45,.4)
surface('Brąz','66543f',.42,.5,('3d3229',(3.,3.,2.),.012))
surface('Żywopłot','4c7935',.85,texture=('345925',(7.,7.,7.),.03))
tynki = ('Tynk','Tynk żółty','Tynk biały','Tynk różowy','Tynk','Tynk piaskowy','Tynk zielony','Tynk szary','Tynk ceglany','Tynk biały','Tynk błękitny')
dachy = ('Dachówka','Dachówka stara','Dachówka','Blacha','Dachówka jasna','Dachówka brązowa','Dachówka stara','Blacha brązowa')
szyby = ('cool','smoke','cool','curtain','honey','cool','amber','smoke','honey')
J, K = 'Tynk biały', 'Kamień'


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


def belka(q, a, b, y0, y1, t, m):
    """A moulding t thick from a to b, two (u, w) points, between the depths y0 and y1."""
    (u0,z0),(u1,z1) = a, b
    l = hypot(u1-u0,z1-z0)
    n, o = -(z1-z0)/l*t, (u1-u0)/l*t
    q.add([(u,y,z) for y in (y0,y1) for u,z in ((u0,z0),(u1,z1),(u1+n,z1+o),(u0+n,z0+o))],
          [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)


def okno(f, u, z, w, h, k=.03, trim=J, glass=None, rich=False):
    """A window in the wall at v = 0. k is the width of its frame."""
    a, b = -.38*k, -.76*k
    f.face([(u-w/2-k,a,z-k),(u+w/2+k,a,z-k),(u+w/2+k,a,z+h+k),(u-w/2-k,a,z+h+k)],trim)
    f.face([(u-w/2,b,z),(u+w/2,b,z),(u+w/2,b,z+h),(u-w/2,b,z+h)],glass or los.choice(szyby))
    if rich:                                                       # a cornice that throws a shadow, and a bar
        e, o, c, t = w/2+1.875*k, -2.2*k, z+h+k, z+h+2.1*k
        f.face([(u-e,o,c),(u+e,o,c),(u+e,o,t),(u-e,o,t)],trim)
        f.face([(u-e,o,t),(u+e,o,t),(u+e,0.,t),(u-e,0.,t)],trim)
        f.face([(u-.28*k,1.4*b,z),(u+.28*k,1.4*b,z),(u+.28*k,1.4*b,z+h),(u-.28*k,1.4*b,z+h)],trim)


def zarys(u, z, w, h, sharp=False, n=8):
    """The outline of an arched opening, round or pointed."""
    r = w/2
    if sharp:
        top = 1.5*r                         # two arcs that meet in a point
        side = [(r-1.*r*(i/4)**1.7,top*sin(pi/2*i/4)) for i in range(5)]
        rim = side+[(-a,b) for a,b in side[3::-1]]
    else:
        top = r
        rim = [(r*cos(pi*i/n),r*sin(pi*i/n)) for i in range(n+1)]
    return [(u-r,z),(u+r,z)]+[(u+a,z+h-top+b) for a,b in rim[1:-1] if b > 1e-6 or not sharp] if sharp else [(u-r,z),(u+r,z)]+[(u+a,z+h-top+b) for a,b in rim]


def luk(f, u, z, w, h, b=.4, trim=J, glass=None, sharp=False, n=8, bars=0, y=0.):
    """An arched window with a flat surround b wide."""
    f.face([(a,y-.3*b,c) for a,c in zarys(u,z-b,w+2*b,h+2*b,sharp,n)],trim)
    f.face([(a,y-.6*b,c) for a,c in zarys(u,z,w,h,sharp,n)],glass or los.choice(szyby))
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
    A, B = (o if a else .003), (o if b else .003)      # a gable stands a hair before the wall below it
    e = [(u0-A,v0-o,low),(u1+B,v0-o,low),(u1+B,v1+o,low),(u0-A,v1+o,low)]
    r = [(u0+a,v,top),(u1-b,v,top)]
    q.face([e[0],e[1],r[1],r[0]],m)
    q.face([e[2],e[3],r[0],r[1]],m)
    q.face([e[1],e[2],r[1]],m if b else wall)
    q.face([e[3],e[0],r[0]],m if a else wall)
    if cap and u1-b-u0-a > .1:
        q.block((u0+a+u1-b)/2,v,top+.1*o,u1-b-u0-a+.3*o,.8*o,.7*o,cap)


def lamany(q, u0, u1, v0, v1, z, rows, ends, m, wall, lid=None):
    """A mansard in courses of (rise, setback). An end of 0 stops at a fire wall, 1 makes a hip."""
    def ring(up, i):
        e = min(i,(u1-u0)/2-.03)                                   # a narrow house keeps a ridge
        return [(u0+ends[0]*e,v0+i,z+up),(u1-ends[1]*e,v0+i,z+up),(u1-ends[1]*e,v1-i,z+up),(u0+ends[0]*e,v1-i,z+up)]
    for j,((a,i),(b,o)) in enumerate(zip(rows,rows[1:])):
        lo, hi = ring(a,i), ring(b,o)
        for k in range(4):
            bare = k%2 and not ends[k//2 == 0]
            q.face([lo[k],lo[(k+1)%4],hi[(k+1)%4],hi[k]],wall if bare else lid if lid and j == len(rows)-2 else m)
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


# ---------------------------------------------------------------------------------------------------------------------
# The plan. t metres to the right of the avenue, s metres from the park gate towards the viewer. Sizes grow with s.

brama_parku, wzrost, klasztor, stok = (1.78,-8.), .0165, (.1,8.), 2.1


def skala(d):
    """Size of a house at this depth. It falls towards the hill, and on through the city of the kit behind it."""
    return 1+wzrost*max(0.,(brama_parku[1]-d)/cos(aleje))


def pt(t, s):
    g = 1+wzrost*s
    return brama_parku[0]+s*sin(aleje)+t*g*cos(aleje), brama_parku[1]-s*cos(aleje)+t*g*sin(aleje)


def promien(x, d):
    """1 at the foot of the hill, 0 in the middle."""
    return hypot((x-klasztor[0])/15.5,(d-klasztor[1])/16.2)


M = .087                                    # metres of the model for one of the monastery
z0 = stok+.62                               # height of the courtyards


def obrys(w):
    """The outline of the ramparts in metres, moved out by w. The front looks at the viewer, the point (0, 0) is its middle."""
    plan = [(-40,0),(-43,-12),(-74,-20),(-68,13),(-58,17),(-58,87),(-68,91),(-74,124),(-43,116),(-40,104),
            (40,104),(43,116),(74,124),(68,91),(58,87),(58,17),(68,13),(74,-20),(43,-12),(40,0)][::-1]
    out = []
    for (a,b),(c,e),(f,g) in zip(plan[-1:]+plan[:-1],plan,plan[1:]+plan[:1]):
        l, m = hypot(c-a,e-b), hypot(f-c,g-e)
        p, r = ((e-b)/l,-(c-a)/l), ((g-e)/m,-(f-c)/m)
        k = 1+p[0]*r[0]+p[1]*r[1]
        out.append((c+w*(p[0]+r[0])/k,e+w*(p[1]+r[1])/k))
    return out


jg = city_parts()
gora = Rzut(jg,1.1,3.6,z0,radians(14.),M)
mur = [gora.point(u,v)[:2] for u,v in obrys(1.)]


def gladko(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def wzgorze(x, d):
    """The hill, and the dry moat round the walls."""
    r = promien(x,d)
    if r > 1:
        return 0.
    moat = .4*gladko((1.05-bd._apart(mur+mur[:1],x,d)[0])/.32) if r < .75 else 0.
    return stok*gladko((1-r)/.5)-moat


town = bd.City('Częstochowa',1717,near=blisko,far=90.,top=.426,level=0.,turn=.19,shrink=.4,cell=(7.2,6.),storey=.33,
               pitch=.25,street=.5,haze=(.02,.44),paint=66.,start=-7.4)
town.ground = lambda x,d: town.base(d)+wzgorze(x,d)
teren = town.ground


def plat(name, points, z, m):
    """A sheet of ground through (x, d) points, anticlockwise from above."""
    mesh(name,[xyz(x,d,z) for x,d in points],[tuple(range(len(points)))],m)


def wstega(name, points, w, m, z=.03, step=.6):
    """A walk laid over the slope along (x, d) points."""
    p, way = city_parts(), bd._walk(points,step)
    edge = [[(x+s*v*w/2,d-s*u*w/2) for s in (-1,1)] for x,d,u,v in way]
    for (a,b),(c,e) in zip(edge,edge[1:]):
        p.face([(*q,teren(*q)+z) for q in (a,b,e,c)],m)
    p.draw(name,0,0,0)


group('09  •  Wzgórze i Aleje')
plat('Road bed',((-60,-70),(60,-70),(60,blisko),(-60,blisko)),-.05,'Asfalt')
siatka = city_parts()
for x0,d0,w,nx,ny in ((klasztor[0]-22.4,-10.4,.8,56,51),(klasztor[0]-9.6,-2.4,.32,60,65)):    # finer steps round the moat
    for i in range(nx):
        for j in range(ny):
            quad = [(x0+w*(i+a),d0+w*(j+b)) for a,b in ((0,0),(1,0),(1,1),(0,1))]
            x, d = quad[0][0]+w/2, quad[0][1]+w/2
            if w > .5 and (min(promien(*q) for q in quad) > 1.42 or (abs(x-klasztor[0]) < 9.6 and -2.4 < d < 18.4)):
                continue
            siatka.face([(x,d,teren(x,d)-(.07 if promien(x,d) > 1. else .0)) for x,d in quad],'Trawa')
siatka.draw('Continuous park',0,0,0)
for s0,s1 in ((1.,33.6),(36.,62.)):
    plat('Plain',[pt(-1.2,s1),pt(1.2,s1),pt(1.2,s0),pt(-1.2,s0)],.03,'Płyty')
    for e in (-1,1):
        a, b = sorted((e*1.86,e*2.45))
        plat('Plain',[pt(a,s1),pt(b,s1),pt(b,s0),pt(a,s0)],.024,'Chodnik')
        a, b = sorted((e*1.2,e*1.86))
        plat('Road bed',[pt(a,s1),pt(b,s1),pt(b,s0),pt(a,s0)],-.03,'Kostka')
for t0,t1 in ((-8.4,-2.45),(2.45,8.6)):
    plat('Plain',[pt(t0,20.8),pt(t1,20.8),pt(t1,13.5),pt(t0,13.5)],.02,'Płyty')


group('10  •  Jasna Góra')


def mury(q):
    """Curtain walls and four bastions of brick on limestone, with grass on top. The dry moat lies 8 m lower."""
    n = 20
    rows = ((-18.,2.6,'Wapień'),(-8.,1.15,'Cegła'),(-1.5,.22,K),(-1.5,.75,K),(-.9,.75,K),(-.9,.15,'Cegła'),(.7,.15,K),(.7,.4,K),(1.1,.4,K),(1.1,-1.1,'Cegła'),(-.5,-1.1,None))
    for (za,wa,m),(zb,wb,_) in zip(rows,rows[1:]):
        lo, hi = obrys(wa), obrys(wb)
        for i in range(n):
            j = (i+1)%n
            q.face([(*lo[i],za),(*lo[j],za),(*hi[j],zb),(*hi[i],zb)],m)
    low, high = obrys(2.7), obrys(.36)
    for i in range(n):                                             # quoins at the points of the bastions
        for j in (i-1,(i+1)%n):
            def part(ring, w):
                l = hypot(ring[j][0]-ring[i][0],ring[j][1]-ring[i][1])
                return ring[i][0]+(ring[j][0]-ring[i][0])*w/l, ring[i][1]+(ring[j][1]-ring[i][1])*w/l
            f = [(*low[i],-18.),(*part(low,2.4),-18.),(*part(high,2.),-1.5),(*high[i],-1.5)]
            q.face(f if j == (i+1)%n else f[::-1],K)
    q.face([(*p,-.5) for p in obrys(-.6)],'Trawa')
    q.face([(u,v,-.42) for u,v in ((-56,1),(56,1),(56,103),(-56,103))],'Bruk')


def wieza(q, u0=-11., v0=64., k=1.13):
    """The tower, 106.3 m to the cross. Clocks, bells, four saints, four Doctors of the Church, then the dark tiers of the cap."""
    q = Rzut(q,u0,v0)
    u0 = v0 = 0.
    stare, k0 = q.add, k
    q.add = lambda vs,fs,m: stare([(k0*u,k0*v,w) for u,v,w in vs],fs,m)       # a little stouter than life, to read on a phone

    def osmiokat(h, cut, a, b, m=J):
        ring = [(-h+cut,-h),(h-cut,-h),(h,-h+cut),(h,h-cut),(h-cut,h),(-h+cut,h),(-h,h-cut),(-h,-h+cut)]
        rings(q,[[(u0+x,v0+y,z) for x,y in ring] for z in (a,b)],m)

    def wieniec(h, cut, z, k=1.):
        for a,b,o in ((0.,.5,.35),(.5,1.,.8),(1.,1.55,1.35)):
            osmiokat(h+o*k,cut,z+a*k,z+b*k,K)
    osmiokat(6.2,.01,-1.,33.,J)
    wieniec(6.2,.01,32.6,1.3)
    osmiokat(5.7,.9,34.4,48.2)
    wieniec(5.7,.9,47.6,1.25)
    osmiokat(4.7,1.25,49.4,61.6)
    wieniec(4.7,1.25,61.,1.1)
    osmiokat(3.75,1.3,62.6,72.6)
    wieniec(3.75,1.3,72.,1.)
    for h,z,k in ((5.6,34.6,3.9),(4.95,49.5,4.4),(4.1,62.7,4.)):    # obelisks and saints on the corners
        for a in (-1,1):
            for b in (-1,1):
                q.block(u0+a*h,v0+b*h,z+.5,1.5,1.5,1.,K)
                if h > 5:
                    q.vertical(u0+a*h,v0+b*h,z+1.,z+1.+k,.62,K,.1,4)
                else:
                    figura(q,u0+a*h,v0+b*h,z+1.,k)
    for k in range(4):
        f = Rzut(q,u0,v0,0.,k*pi/2)
        if not f.seen():
            continue
        for s in (-1,1):                                           # pilasters
            f.block(s*5.35,-6.35,16.,1.3,.3,33.,K)
            for u,w in ((4.35,1.),(2.95,.8)):
                f.block(s*u,-5.85,41.,w,.3,13.,K)
                f.block(s*u,-5.95,46.7,w+.5,.5,.9,K)
            f.block(s*2.75,-4.85,55.,.95,.3,11.6,K)
            f.block(s*2.75,-4.95,60.2,1.35,.5,.8,K)
            f.block(s*2.05,-3.88,67.4,.7,.26,9.4,K)
        luk(f,0.,21.,2.6,7.,.45,K,'smoke',y=-6.2)
        luk(f,0.,36.,2.7,6.2,.45,K,'smoke',y=-5.7)
        tarcza(f,0.,-5.95,45.4,2.35,'Złoto',20)
        tarcza(f,0.,-6.05,45.4,2.05,'Zegar',20)
        for a,r in ((.6,1.5),(2.35,1.1)):
            f.tube((0.,-6.12,45.4),(r*sin(a),-6.12,45.4+r*cos(a)),.13,'Żelazo',n=4)
        rim = [(3.1*cos(pi*i/10),47.9+2.*sin(pi*i/10)) for i in range(11)]       # the cornice bends over the dial
        polygon(f,rim,-6.5,1.2,J)
        for a,b in zip(rim,rim[1:]):
            belka(f,b,a,-7.1,-5.3,.62,K)
        luk(f,0.,51.,2.9,8.2,.5,K,'reveal',y=-4.7)
        for i in range(8):                                         # louvres before the bells
            f.block(0.,-5.08,51.7+.86*i,2.6,.1,.2,'timber')
        luk(f,0.,64.,2.1,6.4,.4,K,'honey' if k == 0 else 'smoke',y=-3.75)
        for i in range(9):                                         # the gallery
            f.block(-3.4+.85*i,-4.55,74.1,.16,.16,1.1,'Żelazo')
        f.block(0.,-4.55,74.7,7.4,.2,.2,'Żelazo')

    def krag(z, r, n=8):
        return [(u0+r*cos(2*pi*(i+.5)/n),v0+r*sin(2*pi*(i+.5)/n),z) for i in range(n)]
    rings(q,[krag(z,r) for z,r in ((73.5,4.),(74.4,4.),(74.8,3.7),(76.6,3.5),(78.6,2.85),(80.4,2.1),(81.4,1.95),(81.5,2.35),(82.1,2.35))],'Hełm')
    rings(q,[krag(z,r) for z,r in ((82.1,1.),(87.2,1.))],'opal')
    for i in range(8):
        a = 2*pi*(i+.5)/8
        q.vertical(u0+1.66*cos(a),v0+1.66*sin(a),82.,87.3,.3,'Hełm',n=5)
    rings(q,[krag(z,r) for z,r in ((87.2,2.3),(87.9,2.3),(88.2,1.75),(89.4,2.),(90.8,1.6),(92.2,.85),(93.,.62),(102.6,.2))],'Hełm')
    for z,r in ((93.4,.8),(98.,.52),(102.8,.62)):
        lathe(q,u0,v0,[(z-r,.2*r),(z-.5*r,.85*r),(z,r),(z+.5*r,.85*r),(z+r,.2*r)],'Złoto',8)
    for i in range(8):                                             # small gilded lights round the cap
        a = 2*pi*i/8
        q.block(u0+3.3*cos(a),v0+3.3*sin(a),77.,.8,.8,1.3,'Złoto')
    krzyz(q,u0,v0,103.2,3.1,'Złoto',.17)
    q.block(1.15,0.,103.7,1.3,.5,.55,'Żelazo')                     # the raven of St Paul the Hermit, a loaf in its beak
    q.block(1.8,0.,104.1,.5,.4,.45,'Żelazo')
    q.block(2.25,0.,104.05,.45,.45,.4,'Złoto')


surface('Zegar','f7f1df',.5)
surface('Ikona','4a2f20',.4,texture=('2a1a12',(6.,6.,6.),.0))


def szczyt_barokowy(f, u, z, w, h, wall, roof, deep, y=0.):
    """A gable with volutes over the choir, and the strip of roof that hides behind it."""
    form = [(1,0),(1.,.1),(.86,.16),(.72,.3),(.66,.5),(.52,.56),(.48,.78),(.3,.86),(.24,.97),(0,1.04)]
    form = form+[(-a,b) for a,b in form[-2::-1]]
    polygon(f,[(u+a*w/2,z+b*h) for a,b in form],y-.4,1.4,K)
    polygon(f,[(u+a*(w/2-.55),z+.0+b*(h-.8)) for a,b in form],y-.62,.3,wall)


def bazylika(q):
    """The church: nave and choir under one ridge, the domed chapels of St Paul the Hermit and the Sacred Heart to the south."""
    r = Rzut(q,0.,0.,0.,pi/2)                                      # u runs along the ridge, v = -u of the monastery
    bryla(q,-21,-1,12,58,-1,19.6,'Tynk')
    gzyms(q,-21,-1,12,58,((-1,1.5,.35),(18.4,19.2,.35),(19.2,19.8,.8)),K)
    dach(r,12,58.4,1,21,19.8,10.6,0,0,'Dach kościoła','Tynk',.9,'Miedź')
    bryla(q,-17.8,-4.2,3,12.5,-1,18.8,'Tynk')
    gzyms(q,-17.8,-4.2,3,12.,((-1,1.5,.35),(17.6,18.4,.35),(18.4,19.,.8)),K)
    dach(r,4.2,13,4.2,17.8,19.,8.4,0,0,'Dach kościoła','Tynk',.7,'Miedź')
    f = Rzut(q,-11.,3.)
    for u,w,h in ((-4.4,2.,8.6),(0.,2.6,10.8),(4.4,2.,8.6)):
        luk(f,u,5.4,w,h,.42,K,'honey',bars=3)
    for u in (-6.4,-2.3,2.3,6.4):
        f.block(u,-.16,9.2,.9,.32,18.,K)
    szczyt_barokowy(f,0.,19.,14.6,9.6,'Tynk','Dach kościoła',2.)
    luk(f,0.,20.6,1.8,3.6,.35,K,'smoke',y=-.62)
    krzyz(f,0.,.2,29.,2.6)
    g = Rzut(q,-21.,0.,0.,-pi/2)                                   # the south wall
    for i in range(7):
        luk(g,-16.-6.1*i,9.5,2.2,7.4,.4,K,'smoke',bars=2)
        g.block(-13.-6.1*i,-.2,9.,1.,.4,18.,K)
    g = Rzut(q,-17.8,0.,0.,-pi/2)
    luk(g,-7.6,6.,2.2,9.,.4,K,'honey',bars=2)
    for v,h in ((24.,1.),(42.,.94)):
        u, a = -27., 5.6
        bryla(q,u-a,u+a+1.,v-a,v+a,-1.,11.6*h,'Tynk')
        gzyms(q,u-a,u+a,v-a,v+a,((-1,1.4,.3),(10.6*h,11.3*h,.3),(11.3*h,11.9*h,.75)),K)
        lathe(q,u,v,[(11.8*h,5.),(16.6*h,5.),(16.6*h,5.6),(17.3*h,5.6)],J,8,pi/8)
        lathe(q,u,v,[(17.2*h,5.3),(17.8*h,5.),(20.*h,4.6),(22.2*h,3.4),(23.6*h,1.9),(24.1*h,1.5)],'Miedź',16)
        lathe(q,u,v,[(24.*h,1.2),(27.*h,1.2)],J,8)
        lathe(q,u,v,[(27.*h,1.6),(27.5*h,1.6),(28.8*h,.8),(30.4*h,.12)],'Miedź',8)
        krzyz(q,u,v,30.*h,2.4)
        for k in range(4):
            f = Rzut(q,u,v,0.,k*pi/2)
            if f.seen():
                luk(f,0.,4.,2.4,5.4,.35,K,'smoke',y=-a)
                for s in (-1,1):
                    f.block(s*4.7,-a-.16,5.4,1.2,.3,11.,K)
        for k in range(8):
            f = Rzut(q,u,v,0.,k*pi/4)
            if f.seen():
                luk(f,0.,12.8*h,1.5,3.2,.25,K,'honey',y=-4.64)
    sygnaturka(q,-11.,33.,29.4,14.5)


def sygnaturka(q, u, v, z, h):
    """The ridge turret."""
    lathe(q,u,v,[(z,1.7),(z+.1*h,1.7),(z+.1*h,1.35),(z+.14*h,1.35)],'Miedź',8,pi/8)
    lathe(q,u,v,[(z+.12*h,.6),(z+.36*h,.6)],'honey',6)
    for i in range(6):
        a = 2*pi*i/6
        q.vertical(u+1.1*cos(a),v+1.1*sin(a),z+.12*h,z+.36*h,.2,'Miedź',n=4)
    lathe(q,u,v,[(z+.35*h,1.55),(z+.39*h,1.55),(z+.46*h,1.15),(z+.53*h,1.3),(z+.6*h,.7),(z+.66*h,.3),(z+.86*h,.08)],'Miedź',8,pi/8)
    krzyz(q,u,v,z+.84*h,.17*h)


def kaplica(q):
    """The Chapel of Our Lady of Częstochowa, and in front of it the outdoor altar on the wall that everybody calls the Summit."""
    r = Rzut(q,0.,0.,0.,pi/2)
    bryla(q,2.,16.,2.,44.,-1,15.4,'Tynk')
    gzyms(q,2.,16.,2.,44.,((-1,1.5,.35),(14.2,14.9,.35),(14.9,15.5,.8)),K)
    dach(r,3.2,44.,-16.,-2.,15.5,9.2,0,0,'Dach kościoła','Tynk',.8,'Miedź')
    f = Rzut(q,9.,2.)
    szczyt_barokowy(f,0.,15.5,15.2,10.4,'Tynk','Dach kościoła',2.)
    luk(f,0.,17.4,2.,4.,.35,K,'smoke',y=-.62)
    krzyz(f,0.,.2,26.4,2.4)
    for u in (-6.6,-2.6,2.6,6.6):
        f.block(u,-.16,7.6,.9,.32,15.,K)
    for u in (-4.6,4.6):
        luk(f,u,5.2,2.,7.6,.4,K,'honey',bars=3)
    f.block(0.,-.5,8.4,5.,.7,8.8,'Złoto')                          # the icon in its gilded frame
    f.face([(u,-.9,z) for u,z in ((-1.7,5.2),(1.7,5.2),(1.7,11.4),(-1.7,11.4))],'Ikona')
    tarcza(f,.1,-.95,9.6,.95,'Złoto',12)
    tarcza(f,.1,-1.,9.5,.55,'Ikona',10)
    tarcza(f,-.75,-.95,7.4,.55,'Złoto',10)
    polygon(f,[(-2.9,12.8),(2.9,12.8),(0.,15.2)],-1.1,1.1,'Złoto')
    sygnaturka(q,9.,21.,24.,11.)
    # The terrace on the rampart, with a parapet of pale stone and the canopy over the altar.
    bryla(q,-3.,21.,-8.4,1.,-12.,1.,K)
    bryla(q,-3.6,21.6,-9.,1.,1.,1.5,J)
    f = Rzut(q,9.,-8.4)
    for i in range(9):
        f.block(-12.+3.*i,-.25,-5.,.9,.5,13.,J)
    for i in range(4):
        luk(f,-7.5+5.*i if i < 2 else -7.5+5.*i,-9.4,3.,7.4,.3,J,'Cegła',y=-.02)
    for i in range(33):
        f.block(-12.3+.77*i,-.3,2.2,.26,.26,1.3,J)
    f.block(0.,-.3,3.,25.4,.6,.35,J)
    for a in (-1,1):
        g = Rzut(f,a*12.4,4.4,0.,a*pi/2)
        for i in range(12):
            g.block(-4.2+.77*i,-.1,2.2,.26,.26,1.3,J)
        g.block(0.,-.1,3.,9.2,.5,.35,J)
        for v in (1.4,6.4):
            f.vertical(a*4.6,v,1.5,8.6,.24,J,n=6)
    bow = [(5.4*cos(pi*i/10),8.4+2.*sin(pi*i/10)) for i in range(11)]
    for (a,b),(c,e) in zip(bow,bow[1:]):
        f.add([(x,y,z+o) for o in (0.,.4) for x,y,z in ((a,.6,b),(c,.6,e),(c,7.2,e),(a,7.2,b))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(2,6,7,3),(1,5,6,2),(3,7,4,0)],J)
    f.block(0.,3.6,2.2,4.,1.5,1.3,J)
    f.block(0.,3.6,2.95,4.4,1.8,.2,'Złoto')


def skrzydlo(q, u0, u1, v0, v1, eave, rise, floors, ends=(1.,1.), wall='Tynk biały', roof='Dachówka', n=None, dormers=0):
    """A wing of the monastery with even rows of windows."""
    bryla(q,u0,u1,v0,v1,-1.,eave,wall)
    gzyms(q,u0,u1,v0,v1,((-1.,.9,.25),(eave-.9,eave-.3,.25),(eave-.3,eave+.1,.65)),K)
    long = u1-u0 > v1-v0
    r = q if long else Rzut(q,0.,0.,0.,pi/2)
    a, b, c, e = (u0,u1,v0,v1) if long else (v0,v1,-u1,-u0)
    half = (e-c)/2
    dach(r,a,b,c,e,eave,rise,ends[0]*half,ends[1]*half,roof,wall,.8,roof)
    for k in range(4):
        w = (u1-u0) if k%2 == 0 else (v1-v0)
        f = Rzut(q,*(((u0+u1)/2,v0),(u1,(v0+v1)/2),((u0+u1)/2,v1),(u0,(v0+v1)/2))[k],0.,k*pi/2)
        if not f.seen():
            continue
        m = max(2,round(w/3.5))
        s = (eave-1.4)/floors
        for j in range(floors):
            for i in range(m):
                okno(f,(i+.5)*w/m-w/2,1.+(j+.2)*s,1.35,.58*s,.22,K)
        if floors > 1:
            f.block(0.,-.1,.85+s,w,.24,.35,K)
    for i in range(dormers):
        lukarna(r,a+half+(i+.5)*(b-a-2*half)/dormers,c+.22*2*half,eave+.42*rise,2.,1.7,3.,wall,roof,7.)


def klasztorne(q):
    """Convent wings round two courts on the north side, arsenal, royal rooms and gates to the south."""
    skrzydlo(q,21.,57.,3.,14.,13.4,6.6,3,(0.,1.),dormers=4)
    skrzydlo(q,46.,57.,14.,88.,12.6,6.2,3,(0.,0.),'Tynk')
    skrzydlo(q,16.,46.,46.,57.,14.2,7.,3,(0.,0.),dormers=3)
    skrzydlo(q,3.,57.,88.,99.,12.,6.4,3,(1.,1.),'Tynk',dormers=6)
    skrzydlo(q,16.,26.,14.,46.,10.5,5.2,2,(0.,0.),'Tynk')
    skrzydlo(q,-56.5,-48.,24.,72.,6.4,4.6,2,(1.,1.),'Tynk żółty','Dachówka stara')
    skrzydlo(q,-44.,-16.,86.,98.,9.6,6.,2,(1.,1.),'Tynk biały',dormers=3)
    skrzydlo(q,-45.,-34.,4.,13.,7.,4.6,2,(1.,1.),'Tynk żółty')
    for u,v,h in ((-58.,79.,12.),(57.,88.,17.)):                    # turrets over the gate and at the corner of the convent
        a = 3.6
        bryla(q,u-a,u+a,v-a,v+a,-9.,h,J)
        gzyms(q,u-a,u+a,v-a,v+a,((h-1.,h-.4,.3),(h-.4,h+.2,.8)),K)
        lathe(q,u,v,[(h+.2,5.4),(h+.8,4.9),(h+2.6,3.4),(h+3.6,2.),(h+4.2,1.6),(h+4.3,1.1),(h+6.4,1.1),(h+6.5,1.7),(h+7.4,1.3),(h+8.6,.5),(h+11.,.06)],'Miedź',8,pi/8)
        for k in range(4):
            f = Rzut(q,u,v,0.,k*pi/2)
            if f.seen():
                luk(f,0.,h-6.6,2.2,4.4,.35,K,'honey',y=-a)
                if u < 0:
                    luk(f,0.,-7.6,3.4,6.,.5,K,'reveal',y=-a)


surface('Gont','6b5644',.85,texture=('4c3b2e',(3.,3.,6.),.02))
surface('Dach kościoła','86644f',.6,.15,('68493a',(3.,3.,5.),.01))
mury(gora)
bazylika(gora)
wieza(gora)
kaplica(gora)
klasztorne(gora)


group('11  •  Kamienice')
P = .34                                     # height of a floor at the park gate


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
        bays = max(2,round(span/(.3*k)))
        t = span/bays
        for j in range(floors):
            for i in range(bays):
                u = (i+.5)*t-span/2
                if sklep and j == 0 and side == 0:
                    f.face([(u+e*.4*t,-.018*k,b) for e,b in ((-1,.05*k),(1,.05*k),(1,.7*s),(-1,.7*s))],los.choice(('honey','amber','cool','honey','smoke')))
                else:
                    okno(f,u,(j+.28)*s,min(.13*k,.46*t),.5*s,.02*k,rich=bogaty)
        if floors > 1:
            f.block(0,0,.98*s,span+.03*k,.05*o*k,.035*k,J)
    q.block(0,0,h-.02*k,w+.1*o*k,l+.1*o*k,.06*k,J)
    rise = l*los.uniform(.26,.4)
    if style == 'mansarda':
        rise = .62*l
        lamany(q,-m,m,-n,n,h,((.01,-.05*k),(.6*rise,.13*k),(rise*.86,n-.06)),(1.,1.),roof,wall,los.choice(('Blacha',None)))
    elif style == 'płaski':
        for e in (-1,1):
            q.block(0,e*(n-.03*k),h+.05*k,w,.06*k,.12*k,wall)
            q.block(e*(m-.03*k),0,h+.05*k,.06*k,l-.12*k,.12*k,wall)
        q.block(0,0,h+.015*k,w-.1*k,l-.1*k,.03*k,'Papa')
        q.block(.2*w,.1*l,h+.12*k,.34*k,.28*k,.2*k,wall)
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
        if abs(x) > 25.5-.1*max(0.,-d-8.) or not plots.fits(x,d,wide-.08,deep-.08,t):
            continue
        plots.reserve(x,d,wide,deep,t,fixed=True)
        wall = los.choice([m for m in tynki if m != last])
        last, style = wall, los.choice(styles)
        dom(p,x,d,wide,deep,los.choice(floors),wall,los.choice(dachy),t,k,style,sklep=los.random() < sklepy,
            lukarny=(los.choice((0,0,1,2)) if style != 'mansarda' else max(1,round(wide/(.5*k)))),kominy=los.choice((1,1,2)))


podworza = []                               # open ground in the yards, for the trees


def kwartal(name, t0, t1, s0, s1, seed, rows=(1,1,1,1), **kind):
    """A block of houses round its yard: near side, right, far side, left."""
    global los
    keep, los = los, Random(seed)
    corners = pt(t0,s1), pt(t1,s1), pt(t1,s0), pt(t0,s0)
    plat('Gravel',corners,.012,'Chodnik')
    x, d = sum(q[0] for q in corners)/4, sum(q[1] for q in corners)/4
    plat('Continuous park',[(x+(a-x)*.66,d+(b-d)*.72) for a,b in corners],.026,'Trawa')
    p, (a,b,c_,e), k = city_parts(), corners, skala(d)
    for (m,n),inset,built in zip(((a,b),(c_,e),(b,c_),(e,a)),((0.,0.),(0.,0.),(1.25*k,1.25*k),(1.25*k,1.25*k)),(rows[0],rows[2],rows[1],rows[3])):
        if built:
            rzad(p,m,n,k,inset=inset,**kind)
    if (t1-t0)*k > 5.5 and los.random() < .8:                      # a wing across the yard
        m = pt((t0+t1)/2,s1-1.4*(1 if los.random() < .5 else 2)), pt((t0+t1)/2,s0+2.2)
        rzad(p,*m,k,inset=(1.*k,1.*k),floors=(1,2,2),l=(.6,.8),styles=('dwuspad','płaski'))
    p.draw(name,0,0,0)
    podworza.append(corners)
    los = keep


def kamienica(p, s0, s1, floors, wall, roof, *, wykusze=(), szczyt=None, balkony=(), wieza=0, mansarda=False, loggie=False, koniec=0, okna=0):
    """A house on the north side of the avenue between two stations. u runs towards the viewer, the front looks left."""
    A, B = pt(2.45,s0), pt(2.45,s1)
    q, L = Rzut(p,*A,0.,atan2(B[1]-A[1],B[0]-A[0])), hypot(B[0]-A[0],B[1]-A[1])
    k = skala((A[1]+B[1])/2)
    D, s, g = 1.3*k, 1.1*P*k, 1.3*P*k
    H = g+(floors-1)*s
    bryla(q,0,L,0,D,-.04,H,wall)
    bryla(q,0,L,-.03*k,0,-.02,.08*k,'Cokół')
    n = okna or max(3,round(L/(.33*k)))
    w = L/n
    fronts = [(q,n,w,L)]
    if koniec:
        fronts.append((Rzut(q,L if koniec > 0 else 0.,0. if koniec > 0 else D,0.,koniec*pi/2),4,D/4,D))
    for f,m,w_,span in fronts:
        if not f.seen():
            continue
        for i in range(m):
            u = (i+.5)*w_
            f.face([(u+e*.41*w_,-.014*k,z) for e,z in ((-1,.05*k),(1,.05*k),(1,g-.14*k),(-1,g-.14*k))],los.choice(('honey','amber','honey','cool','smoke')))
            if los.random() < .45:
                tint = los.choice(('b8402f','2f6a58','e3b04a','3f5f8a','f1e6d2','f1e6d2'))
                f.face([(u-.46*w_,-.02*k,g-.1*k),(u-.46*w_,-.24*k,g-.2*k),(u+.46*w_,-.24*k,g-.2*k),(u+.46*w_,-.02*k,g-.1*k)],tint)
            for j in range(floors-1):
                if loggie and f is q and 0 < j < 3 and 0 < i < m-1:
                    luk(f,u,g+(j+.12)*s,.7*w_,.76*s,.018*k,J,'reveal',y=-.012*k)
                    f.block(u,-.03*k,g+(j+.18)*s,.74*w_,.05*k,.16*s,J)
                else:
                    okno(f,u,g+(j+.22)*s,.44*w_,.58*s,.022*k,rich=True)
        for z,o in ((g-.05*k,.07),(H-.03*k,.12)):
            f.block(span/2,-.4*o*k,z,span+(o*k if f is not q else 0.),o*k,.055*k,J)
    for u,j0 in ((e*L,1) for e in wykusze):                        # oriels
        a, b, c = .26*k, .2*k, H-(.0 if szczyt else .3*s)
        rings(q,[[(u-a,0,z),(u-.6*a,-b,z),(u+.6*a,-b,z),(u+a,0,z)] for z in (g+.06*k,c)],wall)
        q.add([(u-a,0,c),(u-.6*a,-b,c),(u+.6*a,-b,c),(u+a,0,c),(u,0,c+.32*k)],[(0,1,4),(1,2,4),(2,3,4)],'Miedź')
        for j in range(floors-1):
            f = Rzut(q,u,-b)
            okno(f,0.,g+(j+.22)*s,.2*k,.58*s,.02*k)
    for u,j in balkony:
        z = g+j*s
        q.block(u*L,-.1*k,z,.5*k,.2*k,.03*k,J)
        q.block(u*L,-.19*k,z+.13*k,.5*k,.015*k,.02*k,'Żelazo')
        for i in range(7):
            q.block(u*L-.24*k+.08*i*k,-.19*k,z+.07*k,.012*k,.012*k,.13*k,'Żelazo')
    rise = .5*k
    if mansarda:
        lamany(q,0.,L,0.,D,H,((.01,-.06*k),(.36*k,.2*k),(.56*k,D/2-.05)),(0.,1. if koniec > 0 else 0.),roof,wall,'Blacha')
        for i in range(max(2,round(L/(.6*k)))):
            lukarna(q,(i+.5)*L/max(2,round(L/(.6*k))),-.01,H+.04*k,.2*k,.22*k,.3*k,J,'Blacha',k)
    else:
        dach(q,0.,L,0.,D,H,rise,0.,D/2 if koniec > 0 else 0.,roof,wall,.05*k)
    if szczyt:
        u, sw, sh = szczyt[0]*L, szczyt[1]*k, szczyt[2]*k
        form = [(1,0),(.98,.18),(.8,.28),(.7,.55),(.46,.74),(.26,.94),(0,1.)]
        form = form+[(-a,b) for a,b in form[-2::-1]]
        polygon(q,[(u+a*sw/2,H+b*sh) for a,b in form],-.05*k,.12*k,J)
        polygon(q,[(u+a*(sw/2-.05*k),H+b*(sh-.07*k)) for a,b in form],-.075*k,.03*k,wall)
        luk(q,u,H+.14*sh,.2*k,.52*sh,.025*k,J,y=-.076*k)
        low = [(u+a*.46*sw,H+.88*b*sh) for a,b in form]
        for (a,b),(c,e) in zip(low,low[1:]):
            q.face([(a,.06*k,b),(a,.8*k,b),(c,.8*k,e),(c,.06*k,e)],roof)
    if wieza:                                                      # a round corner turret at the near end
        u, v, r = L-.2*k, .18*k, .34*k
        lathe(q,u,v,[(g-.24*k,.1*k),(g,r),(H+.34*k,r)],wall,10)
        lathe(q,u,v,[(H+.32*k,1.14*r),(H+.38*k,1.14*r)],J,10)
        lathe(q,u,v,[(H+.38*k,1.06*r),(H+.52*k,.96*r),(H+.7*k,.66*r),(H+.82*k,.3*r),(H+.9*k,.2*r),(H+1.2*k,.02*r)],'Miedź',10)
        for i in range(10):
            f = Rzut(q,u,v,0.,2*pi*i/10)
            if f.seen():
                for j in range(floors):
                    okno(Rzut(f,0.,-r*cos(pi/10)),0.,g+(j+.22)*s,.11*k,.56*s,.018*k)
    for i in range(2):
        q.block((.25+.5*i+los.uniform(-.08,.08))*L,.62*D,H+.45*k,.18*k,.1*k,.36*k,los.choice(('Cegła','Tynk szary')))
    for i in range(3):
        x, d, _ = q.point((i+.5)*L/3,D/2)
        plots.reserve(x,d,L/3+.03,D+.06,q.a,fixed=True)


p = city_parts()
for row in (dict(s0=1.2,s1=3.9,floors=3,wall='Tynk biały',roof='Dachówka stara',szczyt=(.5,1.1,.62),balkony=((.5,0),)),
            dict(s0=3.9,s1=6.2,floors=4,wall='Tynk żółty',roof='Blacha',wykusze=(.5,),balkony=((.2,1),(.8,1))),
            dict(s0=6.2,s1=8.8,floors=3,wall='Tynk różowy',roof='Dachówka',mansarda=True,balkony=((.3,0),(.7,0))),
            dict(s0=8.8,s1=10.6,floors=3,wall='Tynk',roof='Dachówka brązowa',balkony=((.5,1),)),
            dict(s0=10.6,s1=13.,floors=4,wall='Tynk piaskowy',roof='Dachówka stara',wieza=1,koniec=1,balkony=((.3,1),(.3,0)),szczyt=(.35,.95,.55)),
            dict(s0=21.3,s1=23.9,floors=4,wall='Tynk szary',roof='Blacha brązowa',szczyt=(.5,1.3,.7),wykusze=(.2,.8)),
            dict(s0=23.9,s1=26.,floors=3,wall='Tynk biały',roof='Dachówka',mansarda=True,loggie=True,balkony=((.5,0),)),
            dict(s0=26.,s1=28.9,floors=4,wall='Tynk ceglany',roof='Dachówka stara',wykusze=(.25,.75),balkony=((.5,1),(.5,2)),szczyt=(.5,1.1,.7)),
            dict(s0=28.9,s1=31.,floors=3,wall='Tynk zielony',roof='Blacha',balkony=((.3,0),(.7,1))),
            dict(s0=31.,s1=33.4,floors=4,wall='Tynk żółty',roof='Dachówka',wieza=1,koniec=1,mansarda=True,balkony=((.35,1),(.35,2))),
            dict(s0=36.2,s1=39.2,floors=4,wall='Tynk różowy',roof='Dachówka stara',szczyt=(.5,1.3,.75),balkony=((.2,1),(.8,1))),
            dict(s0=39.2,s1=42.,floors=3,wall='Tynk biały',roof='Blacha brązowa',wykusze=(.5,)),
            dict(s0=42.,s1=45.4,floors=4,wall='Tynk piaskowy',roof='Dachówka',balkony=((.3,1),(.7,1),(.3,0),(.7,0)),mansarda=True)):
    kamienica(p,**row)
p.draw('Kamienice przy Alejach',0,0,0)

for name,t0,t1,s0,s1,seed,rows in (
        ('Ulica Pułaskiego',-7.9,-2.45,1.2,13.,11,(1,1,1,1)), ('Ulica Pułaskiego',2.45,8.1,1.2,13.,12,(1,1,1,0)),
        ('Ulica Śląska',-14.1,-8.8,1.2,13.,13,(1,1,1,1)), ('Ulica Śląska',-20.3,-15.,1.2,13.,14,(1,1,1,1)), ('Ulica Śląska',-26.2,-21.1,1.2,13.,15,(1,1,1,1)),
        ('Ulica Jasnogórska',9.,14.3,1.2,13.,16,(1,1,1,1)), ('Ulica Jasnogórska',15.2,20.8,1.2,13.,17,(1,1,1,1)),
        ('Ulica Nowowiejskiego',-14.4,-9.2,13.9,20.4,18,(1,1,1,1)), ('Ulica Nowowiejskiego',-20.6,-15.3,13.9,20.4,19,(1,1,1,1)),
        ('Ulica Kilińskiego',9.6,15.,13.9,20.4,20,(1,1,1,1)), ('Ulica Kilińskiego',15.9,20.6,13.9,20.4,21,(1,1,1,1)),
        ('Ulica Dąbrowskiego',2.45,8.1,21.3,33.4,22,(1,1,1,0)), ('Ulica Dąbrowskiego',9.,14.3,21.3,33.4,23,(1,1,1,1)),
        ('Druga Aleja',-7.9,-2.45,21.3,33.4,24,(1,1,1,1)),
        ('Pierwsza Aleja',-7.9,-2.45,36.2,47.,25,(1,1,1,1)), ('Pierwsza Aleja',-14.1,-8.8,36.2,47.,26,(1,1,1,1)), ('Pierwsza Aleja',-19.9,-15.,36.2,47.,27,(1,1,1,1)),
        ('Ulica Wilsona',2.45,7.9,36.2,47.,28,(1,1,1,0)), ('Ulica Wilsona',8.8,12.3,36.2,47.,29,(1,1,1,1))):
    kwartal(name,t0,t1,s0,s1,seed,rows,sklepy=.3)


group('12  •  Ratusz, św. Jakub i katedra')


def ratusz(q):
    """The town hall of 1828: a square block of two storeys and a round turret in two tiers with clocks and a gallery."""
    a = 13.
    bryla(q,-a,a,-a,a,-.6,12.,'Tynk biały')
    gzyms(q,-a,a,-a,a,((-.6,1.,.3),(5.7,6.2,.25),(11.,11.5,.3),(11.5,12.1,.8)),K)
    for k in range(4):
        f = Rzut(q,0.,0.,0.,k*pi/2)
        if not f.seen():
            continue
        f = Rzut(f,0.,-a)
        f.block(0.,-.3,6.2,9.6,.6,11.6,'Tynk biały')
        polygon(f,[(-5.4,12.),(5.4,12.),(0.,15.)],-1.,1.6,K)
        polygon(f,[(-4.,12.35),(4.,12.35),(0.,14.4)],-1.06,.1,J)
        for u in (-11.,-7.6,-4.4,-1.5,1.5,4.4,7.6,11.):
            f.block(u,-.18 if abs(u) > 5 else -.72,8.6,.7,.36,5.,K)
        for i in range(7):
            u, y = (i-3)*3.35+(0. if i == 3 else (i-3)/abs(i-3)*.5), -.6 if abs(i-3) < 2 else 0.
            g = Rzut(f,0.,y)
            luk(g,u,1.6,1.6,3.3,.24,K,los.choice(('honey','amber','cool')) if i != 3 else 'timber')
            okno(g,u,7.4,1.5,2.7,.24,K)
    frieze_ = [(12.1,13.7),(15.6,5.6)]
    rings(q,[[(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)] for z,r in frieze_],'Dachówka stara')
    lathe(q,0,0,[(12.,5.2),(21.4,5.2)],J,20)
    lathe(q,0,0,[(16.,5.45),(16.5,5.45)],K,20)
    lathe(q,0,0,[(20.8,5.4),(21.3,6.),(21.9,6.)],K,20)
    lathe(q,0,0,[(21.8,3.9),(29.6,3.9)],J,16)
    lathe(q,0,0,[(29.2,4.1),(29.7,4.6),(30.2,4.6)],K,16)
    lathe(q,0,0,[(30.2,4.3),(31.6,3.8),(33.,2.4),(33.8,1.),(34.2,.2)],'Miedź',16)
    q.vertical(0,0,34.,43.,.13,'Żelazo',.06,5)
    for i in range(20):
        t = 2*pi*i/20
        q.vertical(5.7*cos(t),5.7*sin(t),21.9,23.1,.09,'Żelazo',n=4)
    lathe(q,0,0,[(23.,5.62),(23.,5.82),(23.2,5.82),(23.2,5.62)],'Żelazo',20,caps=False)
    for i in range(10):
        f = Rzut(q,0.,0.,0.,2*pi*(i+.5)/10-pi/10)
        if f.seen():
            luk(f,0.,17.2,1.3,2.9,.2,K,'honey',y=-5.2)
    for i in range(8):
        f = Rzut(q,0.,0.,0.,2*pi*i/8)
        if f.seen():
            if i%2:
                luk(f,0.,23.4,1.2,3.6,.2,K,'smoke',y=-3.9)
            else:
                tarcza(f,0.,-4.,26.6,1.5,'Żelazo')
                tarcza(f,0.,-4.08,26.6,1.25,'Zegar')
                f.tube((0.,-4.14,26.6),(.5,-4.14,27.2),.1,'Żelazo',n=4)
                f.tube((0.,-4.14,26.6),(-.2,-4.14,27.7),.08,'Żelazo',n=4)


def jakub(q):
    """St James's, built in 1872 for the Orthodox garrison: apse to the viewer, a low octagon over the crossing, the tower at the west end."""
    r = Rzut(q,0.,0.,0.,pi/2)
    T, D = 'Tynk żółty', 'Blacha zielona'
    bryla(q,-6.5,6.5,-10.,17.,-.6,11.,T)
    bryla(q,-10.5,10.5,-5.,6.,-.6,11.,T)
    gzyms(q,-6.5,6.5,-10.,17.,((-.6,1.,.25),(10.,10.5,.25),(10.5,11.,.6)),J)
    gzyms(q,-10.5,10.5,-5.,6.,((-.6,1.,.25),(10.,10.5,.25),(10.5,11.,.6)),J)
    dach(r,-10.,17.,-6.5,6.5,11.,4.6,0,0,D,T,.6)
    dach(q,-10.5,10.5,-5.,6.,11.,4.6,0,0,D,T,.6)
    lathe(q,0.,-10.,[(-.6,4.6),(8.6,4.6)],T,12)
    lathe(q,0.,-10.,[(8.4,4.9),(9.,4.9)],J,12)
    lathe(q,0.,-10.,[(9.,4.8),(11.6,2.2),(12.6,.3)],D,12)
    lathe(q,0.,.5,[(11.,5.2),(19.,5.2)],T,8,pi/8)
    lathe(q,0.,.5,[(18.6,5.5),(19.4,5.8)],J,8,pi/8)
    lathe(q,0.,.5,[(19.4,5.9),(25.8,.3)],D,8,pi/8)
    krzyz(q,0.,.5,25.4,2.6)
    for s in (-1,1):                                               # two small lanterns beside the choir
        lathe(q,s*8.,-2.6,[(11.,1.5),(16.,1.5)],T,8,pi/8)
        lathe(q,s*8.,-2.6,[(16.,1.8),(18.8,.1)],D,8,pi/8)
    bryla(q,-4.4,4.4,17.,25.8,-.6,26.,T)
    gzyms(q,-4.4,4.4,17.,25.8,((14.,14.5,.25),(25.,25.5,.25),(25.5,26.2,.7)),J)
    rings(q,[[(-a,21.4-a,z),(a,21.4-a,z),(a,21.4+a,z),(-a,21.4+a,z)] for z,a in ((26.2,5.),(29.,3.),(37.,.15))],D)
    krzyz(q,0.,21.4,36.6,3.2)
    for k in range(4):
        f = Rzut(q,0.,21.4,0.,k*pi/2)
        if f.seen():
            for u in (-1.6,1.6):
                luk(f,u,18.6,1.7,4.6,.25,J,'reveal',y=-4.4)
        f = Rzut(q,0.,.5,0.,k*pi/2)
        if f.seen() and k%2:
            for u in (-2.8,0.,2.8):
                luk(f,u,3.4,1.5,4.8,.24,J,y=-10.5)
    for k in range(8):
        f = Rzut(q,0.,.5,0.,k*pi/4)
        if f.seen():
            for u in (-1.1,1.1):
                luk(f,u,13.,1.2,3.8,.2,J,'honey',y=-4.8)
    for k in range(-2,3):
        luk(Rzut(q,0.,-10.,0.,k*pi/6),0.,3.,1.3,3.8,.2,J,'honey',y=-4.44)
    f = Rzut(q,-6.5,0.,0.,-pi/2)
    for v in (-9.,-13.):
        luk(f,v,3.4,1.5,4.8,.24,J)
    for s in (-1,1):
        luk(q,s*8.4,3.4,1.3,4.8,.24,J,y=-5.)


def katedra(q):
    """The Gothic Revival cathedral of the Holy Family, 100 m long: choir and ambulatory to the viewer, twin spires of 80 m behind."""
    B, D = 'Cegła jasna', 'Dach katedry'
    r = Rzut(q,0.,0.,0.,pi/2)
    bryla(q,-13.5,13.5,-24.,44.,-1.,11.,B)
    bryla(q,-6.8,6.8,-30.,44.,-1.,23.,B)
    bryla(q,-20.,20.,-8.,6.,-1.,23.,B)
    for s in (-1,1):                                               # lean-to roofs of the aisles
        q.add([(s*14.3,-24.4,10.6),(s*14.3,44.,10.6),(s*6.7,44.,17.),(s*6.7,-24.4,17.)],[(0,1,2,3) if s > 0 else (3,2,1,0)],D)
        q.add([(s*13.5,-24.,11.),(s*6.8,-24.,11.),(s*6.8,-24.,16.8)],[(0,2,1) if s > 0 else (0,1,2)],B)
    dach(r,-30.,46.,-6.8,6.8,23.,10.,0,0,D,B,.7,K)
    dach(q,-20.,20.,-8.,6.,23.,9.4,0,0,D,B,.7,K)
    lathe(q,0.,-24.,[(-1.,13.4),(10.,13.4)],B,12,pi/12)
    lathe(q,0.,-24.,[(9.8,14.1),(10.6,14.1),(15.4,6.8)],D,12,pi/12)
    lathe(q,0.,-30.,[(8.,6.8),(22.6,6.8)],B,12,pi/12)
    lathe(q,0.,-30.,[(22.4,7.4),(23.,7.4),(32.6,.2)],D,12,pi/12)
    for i in range(-3,4):
        f = Rzut(q,0.,-24.,0.,i*pi/6)
        luk(f,0.,2.4,2.4,5.8,.3,K,'honey',True,y=-13.1)
        g = Rzut(q,0.,-24.,0.,(i+.5)*pi/6)
        if i < 3:
            g.block(0.,-14.4,4.4,1.1,2.6,10.8,B)
            g.add([(-.6,-15.8,9.8),(.6,-15.8,9.8),(.6,-13.2,11.6),(-.6,-13.2,11.6)],[(0,1,2,3)],K)
        f = Rzut(q,0.,-30.,0.,i*pi/6)
        luk(f,0.,13.,1.9,7.6,.28,K,'honey',True,y=-6.6)
    g = Rzut(q,-13.5,0.,0.,-pi/2)
    h = Rzut(q,-6.8,0.,0.,-pi/2)
    for i in range(7):
        v = 11.+5.4*i if i > 0 else 11.
        g.block(-v+2.7,-1.,5.,1.1,2.,12.,B)
        luk(g,-v,2.6,2.2,6.,.3,K,None,True)
        luk(h,-v,16.4,2.,5.4,.28,K,None,True)
    for v in (-13.,-18.4):
        luk(g,-v,2.6,2.2,6.,.3,K,None,True)
        luk(h,-v,16.4,2.,5.4,.28,K,None,True)
    f = Rzut(q,-20.,-1.,0.,-pi/2)                                  # the south transept with its rose
    luk(f,0.,3.,6.,16.,.5,K,'honey',True)
    f.block(0.,-.3,8.,5.6,.3,.7,K)
    for u in (-1.5,1.5):
        f.block(u,-.3,9.,.4,.3,11.,K)
    for u in (-6.4,6.4):
        f.block(u,-.9,11.,1.4,2.,24.,B)
        f.vertical(u,-.9,23.,29.,.9,K,.05,4)
    for u in (-14.,14.):
        luk(q,u,4.,2.4,12.,.3,K,None,True,y=-8.)
    lathe(q,0.,-1.,[(31.,1.5),(37.,1.5),(37.,1.9),(52.,.05)],D,8)
    for s in (-1,1):
        u, v, a = s*9.6, 49.6, 5.7
        bryla(q,u-a,u+a,v-a,v+a,-1.,45.,B)
        for z in (12.,24.,34.,44.4):
            gzyms(q,u-a,u+a,v-a,v+a,((z,z+.7,.35),),K)
        for x in (-1,1):
            for y in (-1,1):
                q.block(u+x*a,v+y*a,21.,1.9,1.9,44.,B)
                q.vertical(u+x*a,v+y*a,43.,53.5,1.2,K,.05,4)
        lathe(q,u,v,[(45.,5.1),(52.,5.1)],B,8,pi/8)
        lathe(q,u,v,[(51.6,5.6),(52.4,5.6)],K,8,pi/8)
        lathe(q,u,v,[(52.4,5.2),(80.,.12)],D,8,pi/8)
        krzyz(q,u,v,79.4,3.4)
        for k in range(4):
            f = Rzut(q,u,v,0.,k*pi/2)
            if f.seen():
                for x in (-1.7,1.7):
                    luk(f,x,35.,1.8,7.8,.28,K,'reveal',True,y=-a)
                luk(f,0.,25.8,2.6,6.6,.3,K,'smoke',True,y=-a)
                luk(f,0.,14.,2.4,7.6,.3,K,'smoke',True,y=-a)
                polygon(f,[(-2.6,51.),(2.6,51.),(0.,59.)],-5.3,1.,B)
                luk(f,0.,46.4,1.7,5.,.25,K,'reveal',True,y=-5.34)
    bryla(q,-4.,4.,44.,53.,-1.,26.,B)
    rings(q,[[(-4.4,43.5,z),(4.4,43.5,z),(4.4,y,z),(-4.4,y,z)] for z,y in ((26.,54.),(26.6,54.))],K)


surface('Dach katedry','5f6f70',.5,.3,('47575a',(3.,3.,3.),.012))
p = city_parts()
ratusz(Rzut(p,*pt(-5.5,17.),.0,aleje,.128))
jakub(Rzut(p,*pt(5.6,17.6),.0,aleje,.118))
p.draw('Ratusz i św. Jakub',0,0,0)
p = city_parts()
katedra(Rzut(p,-14.2,-31.6,.02,radians(14.),.1))
p.draw('Katedra',0,0,0)
for x,d,w,l,a in ((*pt(-5.5,17.),3.8,3.8,aleje),(*pt(5.6,17.6),3.,5.2,aleje),(-14.4,-31.4,4.6,11.,radians(14.))):
    plots.reserve(x,d,w,l,a,fixed=True)

# The street at the foot of the hill, with a green strip down the middle.
plat('Continuous park',[pt(-27.,-5.1),pt(-13.2,-5.1),pt(-13.2,-5.75),pt(-27.,-5.75)],.012,'Trawa')

# The churchyard: paving round the cathedral, lawns behind a low wall, coaches of the pilgrims along its side.
plac = (-20.4,-9.1,20.95,33.1)
def rog(t0, t1, s0, s1):
    return [pt(t0,s1),pt(t1,s1),pt(t1,s0),pt(t0,s0)]
plat('Gravel',rog(*plac),.01,'Chodnik')
plat('Continuous park',rog(-20.2,-12.5,21.15,32.8),.021,'Trawa')
plat('Continuous park',rog(-12.2,-9.35,21.15,24.6),.021,'Trawa')
plat('Road bed',rog(-12.2,-9.1,25.,32.),.018,'Asfalt')
kosciol = Rzut(city_parts(),-14.2,-31.6,.0,radians(14.),.1)
def przy(*points):
    return [kosciol.point(u,v)[:2] for u,v in points]
plat('Plain',przy((-24,-22),(-18,-36),(-9,-43),(9,-43),(18,-36),(24,-22),(24,58),(-24,58)),.034,'Płyty')
wstega('Allée',przy((4,-41),(14,-52),(22,-64))+[pt(-12.4,32.2)],.62,'Płyty',.04,.5)
wstega('Allée',przy((-12,-39),(-24,-54),(-34,-76)),.5,'Żwir',.038,.5)
wstega('Allée',przy((20,-28),(34,-27))+[pt(-9.4,24.8)],.55,'Płyty',.042,.5)
p = city_parts()
for (a,b),(c_,e) in ((pt(-20.2,32.85),pt(-12.9,32.85)),(pt(-12.35,32.4),pt(-12.35,25.3)),(pt(-9.3,24.55),pt(-9.3,21.2))):
    l, t = hypot(c_-a,e-b), atan2(e-b,c_-a)
    q, n = Rzut(p,a,b,.02,t), max(1,round(l/.95))
    q.block(l/2,0,.05,l,.09,.1,K)
    q.block(l/2,0,.24,l,.014,.014,'Żelazo')
    for i in range(n+1):
        q.block(i*l/n,0,.15,.12,.12,.3,'Cegła jasna')
        q.block(i*l/n,0,.31,.15,.15,.03,K)
        for j in range(1,5):
            if i < n:
                q.block((i+j/5)*l/n,0,.17,.012,.012,.14,'Żelazo')
q = Rzut(p,*przy((-24,-44))[0],.03,radians(14.))                   # the Holy Family on a pedestal between flower beds
q.block(0,0,.2,.3,.3,.4,K)
for u,h in ((-.08,.36),(.08,.33),(0.,.2)):
    figura(q,u,-.03*(h < .3),.4,h,J)
p.draw('Plac katedralny',0,0,0)


def autokar(p, x, d, a, paint, stripe, k):
    """A touring coach, 12 m long. The nose points along +u."""
    q = Rzut(p,x,d,.02,a,k)
    for z0,z1,o,m in ((.04,.17,1.,paint),(.17,.2,1.01,stripe),(.2,.32,.985,'cool'),(.32,.37,1.,paint)):
        rings(q,[[(-.6,-.125*o,z),(.57 if z < .25 else .53,-.125*o,z),(.57 if z < .25 else .53,.125*o,z),(-.6,.125*o,z)] for z in (z0,z1)],m)
    for u in (-.36,-.1,.16,.42):
        q.block(u,0,.26,.022,.254,.12,paint)
    q.block(-.1,0,.385,.5,.14,.03,'e6e2da')
    for u in (-.36,.36):
        q.block(u,0,.045,.11,.256,.09,'Żelazo')


p = city_parts()
for i,(paint,stripe) in enumerate((('f3f0ea','2f5f9e'),('f1c232','c0392b'),('f3f0ea','c0392b'),('3c6f8f','f3f0ea'))):
    s = 25.7+1.55*i
    autokar(p,*pt(-10.75,s),aleje+.05,paint,stripe,skala(pt(0,s)[1]))
p.draw('Autokary',0,0,0)


group('13  •  Zachód: Lisiniec i Parkitka')


def wolne(x, d):
    """Where the city of the kit may stand: beside and behind the hill."""
    return promien(x,d) > 1.03 and d > -7.


def strefa(x, d):
    """Tenements beside the hill, then villas with estates to the right, meadows and woods beyond."""
    k, u = int(abs(3.7*x+1.9*d)//5), x*town.lens.scale(d)
    if d < 12.:
        return ('quarter','old','quarter','villas','quarter')[k%5]
    if d < 34.:
        return ('villas','villas','quarter','villas','park','old')[k%6]
    if u > 6. and d < 56.:
        return ('estate','estate','villas','estate','park')[k%5]
    return ('villas','copse','villas','field','villas','copse','park')[k%7]


town.avenue([(-10.,24.),(-13.,40.),(-19.,62.),(-27.,88.)],1.1)

# Lisiniec Park: old clay pits, now bathing ponds, on level ground above the roofs that follow.
x, d = town.spot(-6.6,.488)
staw, brzeg = (x,d+4.7), teren(x,d)+.12
town.reserve(staw[0],staw[1]-.3,11.,10.)
town.reserve(-10.6,-5.4,2.6,5.)                                     # no lone house in front of the park


def owal(cx, cd, a, b, seed, n=30, wild=1.):
    """The shore of an old pit: an oval with bays."""
    r = Random(seed)
    waves = [(k,wild*r.uniform(.05,.12)/(1+.35*(k-2)),r.uniform(0,6)) for k in (2,3,5)]
    out = []
    for i in range(n):
        t = 2*pi*i/n
        e = 1+sum(h*sin(k*t+p) for k,h,p in waves)
        out.append((cx+a*e*cos(t),cd+b*e*sin(t)))
    return out


p, brzegi = city_parts(), Random(9)
lawn, sand = bd._matter('7a9354',town.haze,town.sky,shade=.72,grain=.9), bd._matter('e2cda2',town.haze,town.sky,shade=.92)
rim = owal(*staw,5.4,4.6,3,wild=.6)
p.face([(x,d,brzeg) for x,d in rim],lawn)
for (a,b),(c_,e) in zip(rim,rim[1:]+rim[:1]):
    p.face([(a,b,brzeg-2.4),(c_,e,brzeg-2.4),(c_,e,brzeg),(a,b,brzeg)],lawn)
stawy = ((-2.1,-1.1,2.3,1.45,11),(2.1,.35,1.65,1.15,12),(-1.1,2.5,2.,.75,13))
for i,(u,v,a,b,seed) in enumerate(stawy):
    x, d = staw[0]+u, staw[1]+v
    p.face([(x,d,brzeg+.02) for x,d in owal(x+(.34,-.25,0.)[i],d-.26,a,b,seed)],sand)      # the beach on one side only
    p.face([(x,d,brzeg+.05) for x,d in owal(x,d,a,b,seed)],bd._wet(town.haze,town.sky,'33616f'))
x, d = staw[0]-.35, staw[1]-1.5                                    # a jetty with rowing boats
p.block(x,d,brzeg+.11,1.1,.12,.05,'a98f6d')
for i in range(5):
    p.block(x-.5+.24*i,d-.17,brzeg+.09,.1,.24,.07,('e8574a','f4f0e6','f0c23a','f4f0e6','4a86b8')[i])
p.block(staw[0]+.35,staw[1]-1.75,brzeg+.2,.9,.4,.4,'efe5d0')
p.block(staw[0]+.35,staw[1]-1.75,brzeg+.43,1.05,.55,.07,'a3543c')
p.draw('Lisiniec',0,0,0)
for i in range(150):
    t, k = brzegi.uniform(0,2*pi), sqrt(brzegi.uniform(.1,.98))
    x, d = staw[0]+5.4*k*cos(t), staw[1]+4.6*k*sin(t)
    near = min(hypot((x-staw[0]-u)/(a+.35),(d-staw[1]-v)/(b+.3)) for u,v,a,b,_ in stawy)
    front = min((d-staw[1]-v)/(b+.3) for u,v,a,b,_ in stawy if abs(x-staw[0]-u) < a) if any(abs(x-staw[0]-u) < a for u,_,a,_,_ in stawy) else 1.
    if near > 1.08 and (front > -.9 or brzegi.random() < .14):
        town.tree(x,d,brzegi.uniform(.26,.5),brzeg)

# The regional hospital in Parkitka, white slabs with a red cross, moved in from the right.
for u,top,h,w,l,turn in ((12.6,.4545,2.5,4.4,.95,.12),(11.1,.4575,1.5,2.,.9,.12),(14.4,.4565,1.7,2.4,.9,.12)):
    x, d = town.spot(u,top)
    town.put(bd.skyscraper(h,w,l,style='slab',tone='efece4',pitch=.16,storey=.21,lit=.6),x,d,turn,name='Szpital na Parkitce')
    if h > 2:
        q = city_parts()
        q.block(0,0,.2,.34,.05,.11,'d8342c')
        q.block(0,0,.2,.11,.05,.34,'d8342c')
        bd.put(q,'Szpital • krzyż',x-1.5,d-.45,teren(x,d)+h,turn,haze=.8*town.air(d))
town.fill(strefa,walls=('f0dfbb','e9c994','efe6d3','dfb391','d3d2c4','cfd6b6','e9d2ab'),roofs=('a8583f','86503f','a0664c','776a63','6d6864','b06f52'),
          trees=('46642f','5a7a3a','38552f','6d8542'),roof=('gable','hip','flat','gable'),slabs=(4,5,5,8,10),parks=.1,lamps=2,leafy=.95,where=wolne)
town.stats()


group('14  •  Horyzont')
pola = bd.plain('Pola',7,near=84.,far=170.,level=town.base(84.)-.05,top=.4,turn=.13,cell=(7.,6.4),haze=(.2,.46),paint=60.,fill=False,woods=.34,villages=.1)
pola.storey, pola.pitch = .19,.15


def halda(h, w, seed):
    """A spoil heap of the iron ore mines, bare and reddish at the top, birches round its foot."""
    q, r = city_parts(), Random(seed)
    ring = [(2*pi*i/11,r.uniform(.86,1.14)) for i in range(11)]
    rings(q,[[(w*k*e*cos(a),w*k*e*sin(a),h*z) for a,e in ring] for z,k in ((-.1,1.1),(.3,.76))],'7d8a5c')
    rings(q,[[(w*k*e*cos(a),w*k*e*sin(a),h*z) for a,e in ring] for z,k in ((.3,.76),(.86,.27),(1.,.1))],'c99c80')
    return q


for u,top,h,w,seed in ((-11.6,.4045,1.7,3.,1),(-14.6,.405,1.25,2.7,2),(9.4,.4045,1.4,3.1,3)):
    x, d = pola.spot(u,top)
    pola.put(halda(h,w,seed),x,d,name='Hałda',haze=.8*pola.air(d))
pola.fill(kinds=pola.farmland,paving='93905a',lamps=0,glow=.12,leafy=.55,roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e'),
          crops=('d8bd6a','8fa552','c9b46a','6f8f4a','e0cb84','a7b45c'))
pola.stats()
for name,profile,d,foot,haze,seed in (
        ('Lasy',[(-34,.5),(-22,.42),(-14,.6),(-8,.3),(-3,.45),(3,.35),(8,.5),(14,.72),(20,.55),(34,.6)],176.,.4015,.3,3),
        ('Próg Herbski',[(-34,.9),(-24,1.1),(-17,.8),(-11,1.02),(-5,.7),(0,.52),(5,.72),(10,1.),(16,1.24),(22,1.),(34,1.1)],204.,.4,.5,5)):
    las = bd.hills(name,profile,d,foot,haze=haze,seed=seed,rugged=.12,detail=.5)
    if name == 'Lasy':
        gdzie = las.crest(4.6)


def maszt(h):
    """The guyed transmitter mast of Klepaczka, 358 m high, in red and white bands."""
    q, r = city_parts(), .0125*h
    for i in range(9):
        q.vertical(0,0,h*i/9,h*(i+1)/9,r,('c8503c','f0ece4')[i%2],n=4)
    q.vertical(0,0,h,1.05*h,.4*r,'c8503c',n=4)
    for z in (.36,.68,.97):
        for a in (.25,pi-.25,-.5*pi):
            q.tube((0,0,z*h),((.12+.36*z)*h*cos(a),(.12+.36*z)*h*sin(a),-.02*h),.0028*h,'a9a3a0',n=3)
        q.block(0,-1.2*r,z*h,2.6*r,2.6*r,2.6*r,bd._spark('ff4a30',9.))
    return q


bd.put(maszt(3.9),'Maszt w Klepaczce',*gdzie,haze=.22,paint=True)


group('15  •  Błonia i parki')
lombok = [foliage('Liść '+h,h) for h in ('3f6a30','568438','6f9c40','8bb04e','a9c062','3a6129','d3b254','87a14a','a2b45a')]+[foliage('Kwiat kasztana','f6ecd8')]
SZCZYT, POMNIK = gora.point(9.,-9.)[:2], pt(0.,-6.4)


class Zielen:
    """Broadleaf trees. Lobes of overlapping leaves close round a dark core. Chestnuts carry white candles."""
    def __init__(self, name, breeze=.34):
        self.name, self.breeze, self.leaves, self.wood = name, breeze, Batch(lombok), city_parts()

    def drzewo(self, x, d, h, r, *, n=230, tones=(1,1,2,2,3), z=None, trunk=.2, kwiaty=0):
        los = Random(round(x*971)+round(d*389))
        z = teren(x,d)-.01 if z is None else z
        span = TreeSpan(x,d,z,self.leaves)
        self.wood.vertical(x,d,z-.05,z+.56*h,.028*h+.006,'Bark',.018*h,5)
        middle, tall, first = z+h*(1+trunk)/2, h*(1-trunk)/2, los.uniform(0,pi)
        lobes = [(0.,0.,-.1,.72),(los.uniform(-.2,.2),los.uniform(-.2,.2),.5,.5)]
        for j in range(6):
            a, o = first+j*pi/3+los.uniform(-.3,.3), los.uniform(.42,.62)
            lobes.append((o*cos(a),o*sin(a),los.uniform(-.42,.24),los.uniform(.38,.58)))
        total = sum(q*q for *_,q in lobes)
        for a,b,c_,q in lobes:
            m, spin = max(8,round(n*q*q/total)), los.uniform(0,2*pi)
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
        for j in range(kwiaty):                                    # upright candles on the sunny side of the crown
            s, t = los.uniform(.05,.9), los.uniform(0,2*pi)
            e = sqrt(1-s*s)
            u, v, w, l = x+1.02*e*cos(t)*r, d+1.02*e*sin(t)*r, middle+(1.*s+.02)*tall, .1*r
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


def osiowo(x, d):
    """The (t, s) of a point, t in metres of the model."""
    u, v = x-brama_parku[0], d-brama_parku[1]
    return u*cos(aleje)+v*sin(aleje), u*sin(aleje)-v*cos(aleje)


def w_obrysie(x, d, ring):
    inside = False
    for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
        if (b > d) != (e > d) and x < a+(d-b)*(c-a)/(e-b):
            inside = not inside
    return inside


sciezki = ((1.5,'Płyty',[pt(0.,1.),pt(0.,-2.),pt(0.,-5.),pt(0.,-6.4),(1.2,1.1),(1.85,2.7)]),
           (.62,'Żwir',[pt(0.,-6.6),(-2.4,-1.9),(-5.2,-2.),(-7.4,.6),(-8.2,4.4),(-7.6,8.2)]),
           (.55,'Żwir',[pt(0.,-6.6),(3.4,-.4),(6.6,.7),(9.4,2.6),(10.4,6.4),(9.6,11.4)]),
           (.5,'Żwir',[pt(-1.,-.6),(-2.6,-5.6),(-6.4,-5.),(-9.8,-2.4),(-12.2,2.4),(-13.2,8.4)]),
           (.5,'Żwir',[pt(1.,-.6),(4.6,-5.8),(8.2,-4.4),(11.,-1.),(13.2,3.4),(13.6,9.4)]),
           (.4,'Żwir',[(-6.4,-5.),(-5.8,-2.)]), (.4,'Żwir',[(8.2,-4.4),(6.6,.7)]))
for i,(w,m,points) in enumerate(sciezki):
    wstega('Allée',points,w,m,.035+.004*i,.5)
fosa = [gora.point(u,v)[:2] for u,v in obrys(15.)]
OBSERWATORIUM, PAWILON = (6.6,-3.), (-5.4,-3.6)
for x,d,w in ((*OBSERWATORIUM,2.),(*PAWILON,2.2)):
    plots.reserve(x,d,w,w,fixed=True)


def park_wolny(x, d, r):
    t, s = osiowo(x,d)
    if 3.9 < x < 9.4 and -2.6 < d < 4.6 or -7.4 < x < -3.4 and -4.4 < d < 1.:
        return False                                               # the bastions stay in sight
    return (.3 < promien(x,d) < 1.02 and not w_obrysie(x,d,fosa) and not (abs(t) < 2.5+.4*r and s > -11.) and d > -7.7 and
            all(bd._apart(points,x,d)[0] > w/2+.42*r for w,_,points in sciezki))


odcienie = ((1,1,2),(1,2,2,3),(2,2,3),(1,2,3),(0,1,1,2),(2,3,7),(1,2,8))
parki = Zielen('Museum gardens')
for e in (-1,1):                                                   # the rows that close the meadow
    for i in range(5):
        x, d = pt(e*3.1,-.6-1.25*i)
        if not w_obrysie(x,d,fosa) and all(bd._apart(points,x,d)[0] > w/2+.2 for w,_,points in sciezki):
            plots.reserve(x,d,.8,.8,fixed=True)
            parki.drzewo(x,d,1.35,.52,n=420,tones=(1,2,2,3),trunk=.24,kwiaty=16)
for i in range(2600):
    x, d = los.uniform(-16.,16.4), los.uniform(-8.,25.)
    r = los.uniform(.5,.86)
    if park_wolny(x,d,r) and (d < 14. or abs(x-klasztor[0]) > 7. or los.random() < .3) and plots.fits(x,d,1.36*r,1.36*r):
        plots.reserve(x,d,1.36*r,1.36*r,fixed=True)
        parki.drzewo(x,d,r*los.uniform(1.9,2.4),r,n=round((330 if d < 9. else 200)*r+70),tones=los.choice(odcienie),kwiaty=los.choice((0,0,0,14)))
for u,v in ((-66,-12),(-58,-6),(-50,-6),(66,-12),(57,-7),(49,-6),(-64,4),(64,4),(-66,112),(-58,110),(-50,110),(62,110),(52,110),(-52,14),(-30,3),(-22,4)):
    x, d, z = gora.point(u,v,-.5)                                  # limes on the ramparts
    parki.drzewo(x,d,los.uniform(.75,1.),los.uniform(.3,.38),n=190,z=z,tones=los.choice(((1,2,2,3),(2,2,3,3))))
parki.gotowe()

kasztany = Zielen('Chestnut avenue')
for s0,s1 in ((1.8,13.),(21.2,33.4),(36.4,47.)):
    n = round((s1-s0)/1.12)
    for i in range(n):
        for t in (-.92,.92):
            s = s0+(i+.5)*(s1-s0)/n
            k = 1+wzrost*s
            kasztany.drzewo(*pt(t,s),1.12*k*los.uniform(.92,1.1),.4*k*los.uniform(.92,1.08),n=330,z=.02,trunk=.26,tones=los.choice(((1,2,2,3),(1,1,2,2),(0,1,2,2))),kwiaty=18)
kasztany.gotowe()

podworkowe = Zielen('Courtyard trees')
for a,b,c_,e in podworza:
    k = skala((a[1]+c_[1])/2)
    for _ in range(40):
        m, f = los.uniform(.08,.92), los.uniform(.08,.92)
        x, d = ((a[i]*(1-m)+b[i]*m)*(1-f)+(e[i]*(1-m)+c_[i]*m)*f for i in (0,1))
        if abs(x) < 23.5 and plots.fits(x,d,.55*k,.55*k):
            plots.reserve(x,d,.55*k,.55*k,fixed=True)
            podworkowe.drzewo(x,d,los.uniform(.85,1.3)*k,los.uniform(.32,.46)*k,n=190,tones=los.choice(odcienie))
for i in range(11):                                                # and in the street below the hill
    x, d = pt(-26.4+1.25*i,-5.42)
    podworkowe.drzewo(x,d,los.uniform(1.15,1.45),los.uniform(.42,.52),n=230,z=.0,tones=los.choice(odcienie))
for t,s in [(-9.75,21.7+1.35*i) for i in range(3)]+[(-11.6,21.8),(-11.5,23.9)]+[(-16.6+.85*i,32.1) for i in range(5)]+[(-15.9,24.4),(-16.1,26.6),(-15.4,28.6),(-14.9,30.6),(-16.,30.2),(-12.9,31.2),(-12.8,28.6)]:
    x, d = pt(t,s)                                                 # limes in the churchyard
    if abs(x) < 22. and plots.fits(x,d,.9,.9) and not (-14.9 < x < -11.6 and d < -36.):
        plots.reserve(x,d,.9,.9,fixed=True)
        podworkowe.drzewo(x,d,los.uniform(1.6,2.1),los.uniform(.55,.7),n=260,tones=los.choice(odcienie),kwiaty=los.choice((0,12)))
podworkowe.gotowe()


group('16  •  Pomniki i ogrody')


def skalka(q, u, v, z, w, h, seed, m='Skała'):
    """A block of pale Jurassic limestone."""
    r = Random(seed)
    ring = [(2*pi*i/7+r.uniform(-.25,.25),r.uniform(.8,1.15)) for i in range(7)]
    rings(q,[[(u+w*e*k*cos(a),v+w*e*k*sin(a),z+h*b) for a,e in ring] for b,k in ((-.3,1.1),(.35,1.),(.75,.8),(1.,.42))],m)


p = city_parts()
q = Rzut(p,*POMNIK,teren(*POMNIK),aleje)                           # Our Lady Immaculate, at the top of the avenue
lathe(q,0,0,[(-.1,.62),(.05,.62),(.05,.54),(.1,.54)],K,8,pi/8)
lathe(q,0,0,[(.1,.34),(.16,.34),(.16,.2),(.62,.15),(.62,.22),(.68,.22)],J,8,pi/8)
figura(q,0,0,.68,.42,J)
lathe(q,0,0,[(1.14,.07),(1.145,.075),(1.155,.075),(1.16,.07)],'Złoto',10,caps=False)
for i in range(8):
    a = 2*pi*i/8
    q.block(.56*cos(a),.56*sin(a),.13,.05,.05,.16,J)
for i,(u,v) in enumerate(((-27.,-7.5),(-14.,-7.5),(-35.,-8.),(31.,-8.),(41.5,-19.),(56.,-23.),(-42.,-20.),(-56.,-24.),(-71.,-27.),(-79.,-6.),(-74.,6.),(-67.,28.),(-67.,44.),(72.,-27.))):
    x, d, _ = gora.point(u,v)                                      # the Stations of the Cross on their rocks in the moat
    f, h = Rzut(p,x,d,teren(x,d),radians(14.)), .26
    skalka(f,0,0,0.,.2,h,i)
    for e in (-.07,.05):
        figura(f,e,0.,h-.01,.17,'Brąz')
    krzyz(f,.08,.03,h-.01,.27,'Brąz',.011)
q = Rzut(gora,-66.,-11.,-.5)                                       # Father Kordecki, who held the walls against the Swedes in 1655
q.block(0,0,1.2,4.6,4.6,2.4,K)
q.block(0,0,4.6,2.6,2.6,5.2,J)
figura(q,0,0,7.2,5.4,'Brąz')
q.tube((.8,0,10.6),(2.2,0,12.6),.28,'Brąz',n=4)
q = Rzut(gora,-52.,-4.,-.5)                                        # John Paul II on the bastion by the gate
q.block(0,0,1.4,3.,3.,2.8,J)
figura(q,0,0,2.8,4.6,'Kamień')
q = Rzut(gora,-77.,57.,-6.5,-pi/2)                                 # the Lubomirski gate, St Michael above the arch
bryla(q,-6.,6.,0.,9.,-6.,7.4,'Wapień')
gzyms(q,-6.,6.,0.,9.,((6.4,7.,.4),(7.,7.6,1.)),K)
luk(q,0.,-1.6,3.8,6.4,.7,K,'reveal')
for u in (-4.3,4.3):
    q.block(u,-.35,2.6,1.2,.7,8.6,K)
polygon(q,[(-3.4,7.6),(3.4,7.6),(2.6,9.8),(0.,11.2),(-2.6,9.8)],0.,1.2,K)
figura(q,0.,.6,11.2,3.6,'Brąz')
for u in (-5.,5.):
    lathe(q,u,.8,[(7.6,.8),(8.4,.8),(8.6,.4),(10.4,.06)],K,6)
x, d = OBSERWATORIUM                                               # the observatory of 1909 in Staszic Park
q = Rzut(p,x,d,teren(x,d)-.02,aleje+.16)
bryla(q,-.75,.75,-.3,.5,-.2,.42,'Tynk biały')
gzyms(q,-.75,.75,-.3,.5,((.38,.42,.03),(.42,.45,.06)),K)
dach(q,-.75,.75,-.3,.5,.45,.22,.3,.3,'Blacha zielona','Tynk biały',.05)
lathe(q,-.1,.1,[(.4,.34),(.95,.34),(.95,.38),(1.,.38)],J,14)
lathe(q,-.1,.1,[(1.,.35),(1.1,.33),(1.22,.26),(1.31,.14),(1.34,.03)],'Miedź',14)
q.add([(-.16,-.262,1.02),(-.04,-.262,1.02),(-.06,-.02,1.35),(-.14,-.02,1.35)],[(0,1,2,3)],'smoke')
for i in range(5):
    okno(Rzut(q,0.,-.3),-.56+.28*i,.1,.1,.2,.02,K)
x, d = PAWILON                                                     # a timber farmstead kept from the exhibition of 1909
q = Rzut(p,x,d,teren(x,d)-.02,aleje-.2)
bryla(q,-.62,.62,-.36,.36,-.2,.3,'timber')
dach(q,-.62,.62,-.36,.36,.3,.46,.2,.2,'Gont','timber',.1)
for i in range(3):
    okno(Rzut(q,0.,-.36),-.38+.38*i,.07,.1,.13,.018,J,'honey')
x, d = pt(-3.2,18.4)                                               # Marshal Piłsudski on the square
q = Rzut(p,x,d,.02,aleje)
q.block(0,0,.06,.7,.7,.12,K)
q.block(0,0,.36,.3,.3,.5,'Cokół')
figura(q,0,0,.6,.46,'Brąz')
p.draw('Pomniki',0,0,0)

kwiaty = []
for tone,shade in (('d8433a','96292a'),('f2c13a','c98a22'),('f6f1e6','cfd3b0'),('4f6fb8','34508f'),('e0709a','a9446c')):
    kwiaty.append('Kwiaty '+tone)
    surface(kwiaty[-1],tone,.85,texture=(shade,(12.,12.,12.),.03))
p = city_parts()
for s0 in (2.4,5.,7.6,10.2,22.2,24.8,27.4,30.,37.4,40.2,43.):       # beds along the middle of the promenade
    k = 1+wzrost*s0
    a, b, c_, e = pt(-.16,s0+1.2), pt(.16,s0+1.2), pt(.16,s0), pt(-.16,s0)
    x, d = (a[0]+c_[0])/2, (a[1]+c_[1])/2
    q = Rzut(p,x,d,.03,aleje)
    l = 1.2*(1+.0082*s0)
    bryla(q,-.2*k,.2*k,-l/2,l/2,0.,.04*k,K)
    bryla(q,-.17*k,.17*k,-l/2+.03,l/2-.03,0.,.075*k,'Żywopłot')
    for i in range(3):                                             # one colour to a bed, with a paler middle
        bryla(q,-.095*k,.095*k,(i-1.5)*.27*l+.03,(i-.5)*.27*l-.03,0.,.1*k,kwiaty[2 if i == 1 else int(3*s0)%5])
    for e in (-1,1):                                               # benches
        for v in (-.3,.3):
            q.block(e*.4*k,v*l,.05*k,.07*k,.32*k,.015*k,'timber')
            q.block(e*.4*k,v*l,.025*k,.05*k,.26*k,.05*k,'Żelazo')
p.draw('Rabaty i ławki',0,0,0)


group('17  •  Tramwaj i auta')
road, wire = city_parts(), city_parts()
tor = [pt(t,34.8) for t in (-30.,-20.,-10.,0.,8.,16.)]
tramway(road,wire,tor,[(e*.36,-.036,.5,'Płyty ciemne') for e in (-1,1)]+[(e*.36+f*.085,-.026,.026,'Żelazo') for e in (-1,1) for f in (-1,1)],(-.36,.36),1.2,wire_mat='Żelazo',wire_radius=.006)
road.draw('Tory',0,0,0)
for i in range(9):
    x, d = pt(-22.5+4.4*i,34.8)
    q = Rzut(wire,x,d,-.05,aleje)
    for e in (-1,1):
        q.vertical(0.,e*.82,0.,1.36,.022,'Żelazo',.014,5)
        q.tube((0.,e*.82,1.3),(0.,e*.36,1.25),.009,'Żelazo',n=4)
wire.draw('Tory • sieć',0,0,0)


def tramwaj(p, t, side, k=1.5, n=3, low='c9352c', high='f3efe6'):
    """A low-floor Twist of three parts in red and white."""
    for i in range(n):
        seg = .86
        x, d = pt(t+(i-(n-1)/2)*seg*k/1.57,34.8)
        q = Rzut(p,x-side*.36*sin(aleje),d+side*.36*cos(aleje),-.03,aleje,k)
        lo, hi, w = -seg/2+.015, seg/2-.015, .12
        nose0, nose1 = .13*(i == 0), .13*(i == n-1)
        for a,b,out,m,cut in ((.03,.07,.94,'Żelazo',0.),(.07,.17,1.,low,0.),(.17,.3,.985,'honey' if i%2 else 'cool',.6),(.3,.345,1.,high,1.),(.345,.4,.8,high,1.)):
            a0, a1 = lo+nose0*(a > .1)*cut, hi-nose1*(a > .1)*cut
            rings(q,[[(a0,-w*out,z),(a1,-w*out,z),(a1,w*out,z),(a0,w*out,z)] for z in (a,b)],m)
        for f in (.2,.5,.8):
            for e in (-1,1):
                q.block(lo+(hi-lo)*f,e*w,.235,.035,.012,.13,high)
        if i < n-1:
            q.block(hi+.015,0.,.2,.05,.19,.26,'Żelazo')
        if i == n//2:
            q.tube((-.05,0.,.4),(.1,0.,.58),.008,'Żelazo',n=4)
            q.tube((.1,0.,.58),(-.02,0.,.8),.008,'Żelazo',n=4)
            q.block(-.02,0.,.81,.03,.22,.012,'Żelazo')
        for e,m in ((-1,i == 0),(1,i == n-1)):
            if m:
                q.block(e*(seg/2-.01),0.,.12,.02,.15,.03,'opal')


p = city_parts()
tramwaj(p,1.35,1)
tramwaj(p,-2.7,-1)
p.draw('Tramwaje',0,0,0)


def auto(p, x, d, a, paint, k=1.1, z=-.03):
    q = Rzut(p,x,d,z,a,k)
    rings(q,[[(u*c,v*c,w) for u,v in ((-.2,-.08),(.2,-.08),(.2,.08),(-.2,.08))] for w,c in ((.03,.94),(.06,1.),(.1,.98))],paint)
    rings(q,[[(u,v,w) for u,v in r] for w,r in ((.1,((-.15,-.07),(.09,-.07),(.09,.07),(-.15,.07))),(.155,((-.11,-.058),(.03,-.058),(.03,.058),(-.11,.058))))],'cool')
    q.block(-.04,0,.158,.14,.11,.008,paint)
    q.block(0,0,.03,.31,.17,.05,'Żelazo')
    for v in (-.05,.05):
        q.block(.198,v,.075,.012,.03,.022,'opal')
        q.block(-.198,v,.075,.012,.03,.022,'c0392b')


lakiery = ('b8322b','e8e4dc','31475f','8d959c','2c3136','d9a43a','5f7f8c','efece6','f4f1ea','6f1f24')
p = city_parts()
for s0,s1 in ((1.,20.6),(21.4,33.),(36.6,47.)):                    # only the north carriageway, the other one belongs to the pilgrims
    s = s0+.6
    while s < s1:
        auto(p,*pt(1.42,s),aleje-pi/2,los.choice(lakiery),1.02*skala(pt(0,s)[1]))
        if los.random() < .7:
            auto(p,*pt(1.72,s+.3),aleje-pi/2,los.choice(lakiery),1.*skala(pt(0,s)[1]))
        s += los.uniform(.75,1.9)
for t0,s0,t1,s1,n in ((-27.,-4.35,-13.4,-4.35,7),(-27.,-6.5,-13.4,-6.5,6),(-27.,.35,-3.,.35,13),(3.,.35,21.,.35,10),(-21.,13.45,-9.,13.45,6),(9.2,13.45,20.,13.45,5),(-8.35,2.,-8.35,12.,5),(8.55,2.,8.55,12.6,5),(-14.55,2.,-14.55,12.,5),
                      (14.75,2.,14.75,12.,5),(-8.8,21.6,-8.8,33.,6),(8.55,21.6,8.55,33.,6),(-25.,33.9,-9.,33.9,8),(-14.5,37.,-14.5,46.,4),(-8.35,37.,-8.35,46.,4),(8.35,37.,8.35,46.,4),(-20.7,14.,-20.7,20.,3)):
    for i in range(n):
        f = (i+los.uniform(.15,.85))/n
        t, s, e = t0+(t1-t0)*f, s0+(s1-s0)*f, los.choice((-1,1))
        along = abs(t1-t0) > abs(s1-s0)
        x, d = pt(t+(0. if along else e*.17),s+(e*.2 if along else 0.))
        if abs(x) < 25:
            auto(p,x,d,aleje+(0. if along else pi/2)+(0. if e > 0 else pi),los.choice(lakiery),1.02*skala(d))
p.draw('Auta',0,0,0)


group('18  •  Pielgrzymi')
ruhy = ['c8503f','3f669a','f0e6d2','7f9a5c','e3ae4a','9a5f86','5b6470','f3eee2','5aa0a2','d2745a']
chusty = {'z':'f6c531','n':'3f86d0','c':'e0483d','b':'fbf7ec','g':'63b04f'}       # every group walks under its own colour


def pielgrzym(p, x, d, z, h, tone, colour, r):
    p.vertical(x,d,z,z+.44*h,.075*h,r.choice(('4b5c80','6f7480','94866c','b3a78e')),.1*h,n=4)
    p.vertical(x,d,z+.42*h,z+.85*h,.15*h,tone,.15*h,n=5)
    p.vertical(x,d,z+.85*h,z+1.02*h,.1*h,r.choice((colour,'f4ecda','d79a72','6a4a36')),.07*h,n=5)
    if r.random() < .4:
        p.block(x+.17*h*sin(aleje),d-.17*h*cos(aleje),z+.66*h,.19*h,.1*h,.26*h,r.choice((colour,'5d7f49','c25a3c','3f6690')))


ludzie, r, choragwie = city_parts(), Random(1711), []
swieca = bd._spark('ffc27a',7.)                                    # candles for the evening Appeal at nine
for g,(s0,s1,key_) in enumerate(((-4.7,-2.4,'z'),(.3,3.4,'n'),(4.5,8.,'c'),(9.4,13.,'z'),(14.8,18.8,'g'),(21.4,25.8,'c'),(27.6,32.2,'n'),(37.4,42.6,'z'))):
    k = 1+wzrost*s0
    n = round((s1-s0)/(.24*k))
    for i in range(n):
        s = s0+(i+.5)*(s1-s0)/n
        for j in range(4):
            if r.random() < .9:
                t = (-1.5 if s > 0 else 0.)+.165*(j-1.5)+r.uniform(-.03,.03)
                x, d = pt(t,s+r.uniform(-.05,.05))
                z = -.03 if s > .2 else teren(x,d)+.04
                pielgrzym(ludzie,x,d,z,.2*k*r.uniform(.88,1.1),r.choice((chusty[key_],chusty[key_],'f8f3e6','f8f3e6',r.choice(ruhy))),chusty[key_],r)
                if (i+j)%2:
                    ludzie.block(x-.04*k,d+.035*k,z+.23*k,.024*k,.024*k,.035*k,swieca)
    choragwie.append((s0-.24 if s0 > 0 else s0-.22,k,key_))
for s,k,key_ in choragwie:                                         # a cross and banners at the head of every group
    for t,kind in ((-1.5,'krzyz'),(-1.7,'a'),(-1.3,'b')):
        x, d = pt(t if s > 0 else t+1.5,s)
        z = -.03 if s > .2 else teren(x,d)+.04
        pielgrzym(ludzie,x,d,z,.2*k,'f8f3e6',chusty[key_],r)
        if kind == 'krzyz':
            krzyz(Rzut(ludzie,x,d-.02,0.,aleje),0.,0.,z+.1*k,.46*k,'timber',.012*k)
        else:
            ludzie.vertical(x,d-.03,z+.06*k,z+.56*k,.007*k,'timber',n=4)
            tricolour('Flaga • pielgrzymka',x,d-.03,z+.555*k,.23*k,[['f4efe4','f1c232'],['f4efe4','3f7fc0'],['f4efe4','cf2e3a']][(round(s)+(kind == 'a'))%3],aleje+(.2 if kind == 'a' else -.3))
ludzie.draw('Pielgrzymka',0,0,0)
tlum = []
for i in range(330):
    x, d = r.uniform(-9.,11.), r.uniform(-7.6,4.)
    t, s = osiowo(x,d)
    near = min(bd._apart(points,x,d)[0]-w/2 for w,_,points in sciezki)
    if near < -.08 and not (abs(t) < .42 and -5. < s < 0) and hypot(x-POMNIK[0],d-POMNIK[1]) > .8 and r.random() < .5:
        tlum.append((x,d,0.,r.choice((1,2,2,3))))
strollers('Pątnicy',61,tlum,ruhy,.17,ground=lambda x,d,z: teren(x,d)+.04)
spacer = []
for i in range(135):
    t, s = r.choice((r.uniform(-.62,.62),r.uniform(1.95,2.4),r.uniform(-2.4,-1.95))), r.uniform(1.,47.)
    if 33.6 < s < 36.2:
        continue
    spacer.append((*pt(t,s),.03,r.choice((1,2,2,3))))
for i in range(60):
    t, s = r.uniform(-8.,8.2), r.uniform(13.9,20.5)
    if abs(t) > 2.5 and plots.fits(*pt(t,s),.4,.4):
        spacer.append((*pt(t,s),.03,r.choice((1,2,2,3))))
for i in range(16):
    spacer.append((*kosciol.point(r.uniform(-22,22),r.uniform(-42,-37) if i < 9 else r.uniform(-36,-24))[:2],.04,r.choice((1,2,3))))
for i in range(12):
    spacer.append((*pt(-11.95+r.uniform(-.1,.1),r.uniform(25.6,31.6)),.02,r.choice((2,3))))
strollers('Przechodnie',62,[v for v in spacer if v[1] > -27.],ruhy,.205)
strollers('Przechodnie',63,[v for v in spacer if v[1] <= -27.],ruhy,.25)
dziedziniec = [(*gora.point(u,v,-.36),n) for u,v,n in ((-34.,30.,2),(-40.,44.,3),(-36.,60.,2),(-30.,72.,3),(-44.,70.,2),(-26.,58.,2),(-40.,20.,1),(4.,66.,2),(8.,76.,3),(-6.,80.,2))]
strollers('Pątnicy • dziedziniec',64,dziedziniec,ruhy,.15)
maszty = city_parts()
for i,(t,s) in enumerate([(e*1.05,-.4-1.05*j) for j in range(5) for e in (-1,1)]):
    x, d = pt(t,s)
    z = teren(x,d)
    maszty.vertical(x,d,z-.05,z+1.15,.012,'Kamień',.008,5)
    tricolour('Flaga • Błonia',x,d,z+1.14,.38,[['f4efe4','f1c232'],['f4efe4','3f7fc0'],['f4efe4','cf2e3a']][(i//2+i)%3],aleje+.25)
maszty.draw('Maszty',0,0,0)
x, d, z = Rzut(city_parts(),*pt(-5.5,17.),.0,aleje,.128).point(0,0,42.6)
tricolour('Flaga • ratusz',x,d,z,.55,['f4efe4','cf2e3a'],.35)


group('19  •  Latarnie')
slupy = city_parts()


def latarnia(x, d, power=0., h=.78, arms=2, z=None, tint='ffbd74', k=None):
    """A lantern with one or two globes. Only those with power light the ground."""
    z, k = teren(x,d) if z is None else z, k or skala(d)
    q = Rzut(slupy,x,d,z,aleje,k)
    lathe(q,0,0,[(-.03,.04),(.07,.02),(h,.012)],'Żelazo',5)
    for s in ((-1,1) if arms == 2 else (0,)):
        if s:
            q.tube((0,0,h-.05),(s*.1,0,h),.009,'Żelazo',n=4)
        lathe(q,s*.1,0,[(h,.018),(h+.04,.046),(h+.09,.04),(h+.12,.008)],'opal',6)
    if power:
        lamp('Latarnia',xyz(x,d,z+k*(h+.18)),power*k*k,.08,tint)


for s0,s1 in ((1.4,20.4),(21.6,33.2),(36.6,47.)):
    n = round((s1-s0)/2.5)
    for i in range(n+1):
        s = s0+i*(s1-s0)/n
        for t in (-.56,.56):
            latarnia(*pt(t,s),9. if (i+(t > 0))%2 == 0 else 0.)
        latarnia(*pt(2.,s+.5),0.,.7,1)
for t,s,power in ((-.95,-1.5,9.),(.95,-3.6,9.),(-.95,-5.4,8.),(1.2,-7.6,9.),(-1.2,-8.4,0.),(.95,-1.5,0.),(-.95,-3.6,0.),(.95,-5.4,0.)):
    latarnia(*pt(t,s),power)
for w,_,points in sciezki[1:5]:
    way, gone, i = bd._walk(points,.3), 1.6, 0
    for (x,d,u,v),(a,b,*_) in zip(way,way[1:]):
        gone += hypot(a-x,b-d)
        if gone > 3.1:
            latarnia(x+v*(w/2+.12),d-u*(w/2+.12),8. if i%2 == 0 else 0.,.62,1)
            gone, i = 0., i+1
for t,s in ((-6.8,14.4),(-8.,20.2),(8.,20.2),(-3.2,20.2),(3.2,14.4)):
    latarnia(*pt(t,s),9.,.8,2)
for t,s in ((-20.6,7.),(-14.5,4.),(-8.4,8.6),(-16.,.3),(-7.,.3),(8.6,7.6),(14.8,9.),(15.4,17.),(8.6,26.),(-8.55,24.),(-8.55,31.),(-12.6,29.),(-17.8,31.4)):
    if abs(pt(t,s)[0]) < 23.5:
        latarnia(*pt(t,s),8.5,.8,1)
slupy.draw('Latarnie',0,0,0)


def reflektor(name, a, b, power, wide, tint='ffcf96'):
    """A floodlight from a to b. Bright at night and dusk, dark by day."""
    ob = lamp(name,xyz(*a),power,wide,tint,xyz(*b))
    for frame,phase in moments:
        key(ob.data,'energy',power*dict(day=.0,dawn=.35,evening=.1,dusk=.75,night=1.)[phase],frame)


for a,b,power,wide in (((-11.,8.,34.),(-11.,56.,60.),42,.4),((-44.,54.,16.),(-14.,64.,56.),62,.5),((-36.,48.,30.),(-12.,64.,84.),34,.3),((-8.,26.,33.),(-11.,60.,88.),30,.3),
                       ((-11.,-16.,-3.),(-11.,3.,16.),34,.5),((9.,-16.,-3.),(9.,2.,14.),26,.5),((-46.,22.,3.),(-27.,30.,14.),26,.5),((40.,-14.,-6.),(38.,3.,8.),26,.6),
                       ((-26.,-18.,-8.),(-24.,0.,-3.),9,.6),((-60.,-34.,-8.),(-58.,-16.,-4.),10,.6),((58.,-36.,-8.),(58.,-16.,-4.),14,.6),((30.,-20.,-8.),(28.,0.,-3.),9,.6),((-52.,40.,3.),(-52.,76.,8.),10,.6)):
    reflektor('Jasna Góra • reflektor',gora.point(*a),gora.point(*b),power,wide)
kat = Rzut(city_parts(),-14.2,-31.6,.02,radians(14.),.1)
for a,b,power in (((-22.,-50.,2.),(-6.,-26.,14.),28),((18.,-50.,2.),(6.,-26.,14.),20),((-26.,28.,14.),(-11.,49.,52.),34),((2.,16.,36.),(8.,49.,62.),24)):
    reflektor('Katedra • reflektor',kat.point(*a),kat.point(*b),power,.5)
rat = Rzut(city_parts(),*pt(-5.5,17.),.0,aleje,.128)
for a,b,power in (((-10.,-26.,1.),(-4.,-13.,8.),9),((9.,-26.,1.),(5.,-13.,8.),9),((0.,-14.,14.),(0.,-4.,27.),6)):
    reflektor('Ratusz • reflektor',rat.point(*a),rat.point(*b),power,.4)
jak = Rzut(city_parts(),*pt(5.6,17.6),.0,aleje,.118)
reflektor('Św. Jakub • reflektor',jak.point(-12.,-24.,1.),jak.point(0.,0.,16.),14,.4)
jg.draw('Jasna Góra',0,0,0)
