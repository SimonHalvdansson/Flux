"""Brescia. The two cathedrals and the Broletto on Piazza Paolo VI, with the Loggia on the left, below the castle hill.

The view looks east-north-east, bearing 74 degrees, from above the western old town. The fronts of both cathedrals and
the clock tower look west and therefore face the camera. A place that lies u metres south and v metres east of the new
cathedral's front is citta(u,v) on the plan. The buildings stand at 1 : 9, the distances between them are shorter.

Palazzo della Loggia opens to the east, so its closed western end, the southern arcade and the lead roof are what shows.
Its square lies 110 to 160 metres further north in life. It is drawn closer, so that a phone shows it as well.
The Capitolium keeps its direction behind the Broletto, stands nearer and is turned 40 degrees towards the viewer.
The castle hill lies seven degrees further left in life, Monte Guglielmo and the Adamello far outside the frame.
The summit of the Maddalena is drawn a degree further right, clear of the dome.
Piazza della Vittoria, the houses and the outline of the hills are drawn from memory.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 17.5, focus, 5.6
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, foliage

plots = Plots()
caso = Random(303)
asse = -radians(16.)       # the bearing of the Roman streets, seen from here
scala = .86
fronte = 2.0, 10.5         # the middle of the new cathedral's front


def citta(u, v):
    """The place u metres south and v metres east of the new cathedral's front."""
    return fronte[0]+cos(asse)*u-sin(asse)*v, fronte[1]+sin(asse)*u+cos(asse)*v


for name,tone,shade in (
        ('Intonaco crema','f3e3c4','d8c098'), ('Intonaco ocra','e4b56c','c28f4a'), ('Intonaco giallo','efd494','d0a964'),
        ('Intonaco rosa','e5b8a0','c68f78'), ('Intonaco mattone','cd8a6b','a6694d'), ('Intonaco bianco','f4eee2','d8ccb8'),
        ('Intonaco grigio','d5cfc4','b1a799'), ('Intonaco verde','c9cfb6','a1a88c'), ('Intonaco pesca','ecbf95','c99467'),
        ('Lastre','b7ada0','968b7e'), ('Porfido','94817a','74625c'), ('Selciato','a1968a','80756a'),
        ('Travertino','ddd2bf','beb09a'), ('Asfalto','86807b','6b6561'), ('Ghiaia','d2c0a2','ae9a7c'),
        ('Prato inglese','8ba64f','5f7f3a'), ('Orto','7d9150','596c3a'), ('Prato colle','7f9450','5c7038'), ('Terra','a98c68','866b4c')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Marmo','e7dcc8','c6b89f'), ('Botticino','f1eadb','d3c7b1'), ('Marmo antico','f1e8d8','c9bba2')):
    surface(name,tone,.66,texture=(shade,(2.6,2.8,3.1),.013))
for name,tone,shade in (('Medolo','c0b29c','8f8270'), ('Medolo chiaro','cfc3ae','a09480'), ('Medolo scuro','9b8d7b','6f6456')):
    city_bond(surface(name,tone,.84,texture=(shade,(3.4,3.6,4.2),.024)),True,course=.085)
for name,tone,shade in (('Cotto','ac6e53','835039'), ('Cotto scuro','985741','6f3a2a'), ('Cotto rosato','c39272','9c694f'),
                        ('Cotto antico','c2a88c','9c7f63')):
    city_bond(surface(name,tone,.78,texture=(shade,(1.4,1.5,2.),.018)),course=.075)
for name,tone,shade in (('Coppo','c27a50','905535'), ('Coppo nuovo','cf8a5c','a3623f'), ('Coppo antico','a96f51','764832'),
                        ('Coppo chiaro','cb9c72','9d724c'), ('Coppo bruno','946249','674130')):
    city_pantiles(name,tone,shade)
surface('Piombo','8b98a8',.42,.34,('66727f',(3.1,3.3,1.2),.01))
surface('Piombo chiaro','aab5c1',.4,.32,('8793a0',(3.1,3.3,1.2),.01))
surface('Rame','86b3a0',.5,.3,('5b8a79',(3.1,3.3,1.2),.012))
surface('Rame chiaro','a6cdba',.48,.28,('7fae9b',(3.1,3.3,1.2),.012))
surface('Ferro','353a3c',.45,.35)
surface('Legno','7b5438',.6,texture=('523624',(4.,4.,.6),.012))
surface('Portico buio','54433a',.8)
surface('Persiane verdi','55745a',.62)
surface('Persiane brune','80503a',.62)
surface('Persiane grigie','8f9a94',.62)
surface('Tela','fbf5e6',.7)
surface('Tela verde','6f9a78',.7)
surface('Tela rossa','c9573f',.7)
surface('Tela ocra','edb95c',.7)
surface('Tela celeste','7fb0c4',.7)
surface('Lapislazzuli','2f558c',.5)
surface('Acqua','86b4bd',.12,.2)
surface('Zampillo','eef7f8',.3)
surface('Globo','ffe6b0',.3,glow=5.4)
surface('Oro','edbd5a',.3,.65)
intonaci = ('Intonaco crema','Intonaco ocra','Intonaco giallo','Intonaco rosa','Intonaco mattone','Intonaco bianco',
            'Intonaco grigio','Intonaco verde','Intonaco pesca','Intonaco crema','Intonaco giallo')
tegole = ('Coppo','Coppo nuovo','Coppo antico','Coppo','Coppo chiaro','Coppo bruno')
imposte = ('Persiane verdi','Persiane verdi','Persiane brune','Persiane grigie')
panes = ('cool','smoke','cool','smoke','curtain','amber','honey')


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def quad(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def lati(q, w, l, all=False):
    """The walls of a block of w x l that the camera sees: number, a frame that looks outwards, length and plane."""
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        a, b = f.point(0,0), f.point(0,1)
        if all or b[1]-a[1] > .06*hypot(b[0]-a[0],b[1]-a[1]):
            yield k, f, (l if k%2 else w), -(w if k%2 else l)/2


def linea(points, t):
    """Height at t of a line through the points. It is level beyond both ends."""
    if t <= points[0][0]:
        return points[0][1]
    for (a,p),(b,q) in zip(points,points[1:]):
        if t < b:
            return p+(q-p)*(t-a)/(b-a)
    return points[-1][1]



def figura(q, h, r, m='Marmo'):
    """A man of learning in a gown. h is his height, r chooses the pose."""
    lean = r.uniform(-.04,.04)
    lathe(q,0,0,[(0.,.2*h),(.05*h,.2*h),(.3*h,.15*h),(.52*h,.13*h),(.7*h,.155*h),(.79*h,.13*h),(.84*h,.055*h)],m,7,r.random(),stretch=.8)
    lathe(q,lean*h,-.02*h,[(.83*h,.045*h),(.88*h,.075*h),(.95*h,.075*h),(1.*h,.035*h)],m,6)
    side = r.choice((-1,1))
    pose = r.randrange(4)
    if pose == 0:
        # He addresses his students.
        q.tube((side*.13*h,0,.74*h),(side*.31*h,-.12*h,.84*h),.045*h,m,.03*h,5)
        q.tube((side*.31*h,-.12*h,.84*h),(side*.36*h,-.14*h,1.02*h),.035*h,m,.022*h,5)
    elif pose == 1:
        q.tube((side*.14*h,0,.73*h),(side*.24*h,-.13*h,.56*h),.045*h,m,.035*h,5)
        q.block(side*.17*h,-.18*h,.58*h,.16*h,.05*h,.2*h,m)
    elif pose == 2:
        q.tube((side*.27*h,-.08*h,0.),(side*.25*h,-.06*h,1.02*h),.018*h,m,n=4)
        q.tube((side*.13*h,0,.74*h),(side*.26*h,-.07*h,.62*h),.045*h,m,.03*h,5)
    else:
        q.tube((side*.14*h,0,.74*h),(side*.2*h,-.1*h,.52*h),.05*h,m,.035*h,5)
        q.tube((side*.2*h,-.1*h,.52*h),(-side*.02*h,-.17*h,.6*h),.035*h,m,.028*h,5)
    # The cloak falls from one shoulder.
    a, b = -side*.17*h, -side*.06*h
    q.face([(a,.1*h,0.),(a,-.13*h,.02*h),(b,-.12*h,.74*h),(1.02*b,.08*h,.78*h)] if side > 0 else
           [(a,-.13*h,.02*h),(a,.1*h,0.),(1.02*b,.08*h,.78*h),(b,-.12*h,.74*h)],m)


def finestrone(f, u, y, z, w, h, ring='Botticino', glass='smoke', b=.045, n=8):
    """A round-headed window in a stone ring."""
    arch(f,u,y-.014,z-.03,w+2*b,h+b+.03,w/2+b,ring,n)
    arch(f,u,y-.026,z,w,h,w/2,glass,n)


def lunetta(f, u, y, z, w, ring='Botticino', glass='smoke', n=10):
    """A half-round window with two mullions, as in Roman baths."""
    arch(f,u,y-.012,z-.03,w+.1,w/2+.08,w/2+.05,ring,n)
    arch(f,u,y-.024,z,w,w/2,w/2,glass,n)
    for s in (-1,1):
        quad(f,u+s*.17*w,y-.034,z,.045*w+.01,.42*w,ring)


def falde(q, w, l, z, rise, m, wall, over=.1, colmo='Coppo chiaro'):
    """A gable roof over a plan of w x l centred on q. The ridge runs along v."""
    a, b = w/2+over, l/2+over
    drop = rise*over/(w/2)
    for s in (-1,1):
        pts = [(s*a,-b,z-drop),(s*a,b,z-drop),(0.,b,z+rise),(0.,-b,z+rise)]
        q.face(pts if s > 0 else pts[::-1],m)
        low = [(x,y,h-.05) for x,y,h in pts]
        q.face(low[::-1] if s > 0 else low,m)
        q.face([low[0],low[1],pts[1],pts[0]] if s > 0 else [low[1],low[0],pts[0],pts[1]],m)
        for v in (-b,b):
            f = [(s*a,v,z-drop-.05),(s*a,v,z-drop),(0.,v,z+rise),(0.,v,z+rise-.05)]
            q.face(f if s*v > 0 else f[::-1],m)
        tri = [(-w/2,s*l/2,z),(w/2,s*l/2,z),(0.,s*l/2,z+rise)]
        q.face(tri if s < 0 else tri[::-1],wall)
    q.tube((0,-b,z+rise+.01),(0,b,z+rise+.01),.045,colmo,n=6)


def cupola(q, u, v, z, r, drum, *, wall='Cotto', lead='Piombo', rib='Piombo chiaro', high=1.05, lantern=1., sides=24, bays=8, top='Oro', attic=0.):
    """A dome on a drum with windows, ribs, a lantern and a cross. Returns the height of the lantern's roof."""
    lathe(q,u,v,[(z-.1,1.06*r),(z+.05,1.06*r),(z+.05,r),(z+drum-.08,r),(z+drum-.08,1.05*r),(z+drum-.03,1.09*r),(z+drum,1.09*r)],wall,sides)
    for i in range(bays):
        a = 2*pi*i/bays+pi/bays
        f = Plot(q,u,v,0.,a+pi/2)
        if f.point(0,1)[1]-f.point(0,0)[1] > -.2:
            finestrone(f,0.,-r*.995,z+.24*drum,.3*r,.56*drum,glass='smoke',b=.03,n=6)
        f = Plot(q,u,v,0.,a+pi/2+pi/bays)
        f.block(0.,-r,z+.5*drum-.02,.09*r,.06,.84*drum,'Botticino')
    if attic:
        lathe(q,u,v,[(z+drum,1.01*r),(z+drum+attic-.05,1.01*r),(z+drum+attic-.05,1.06*r),(z+drum+attic,1.06*r)],wall,sides)
        z += attic
    h = r*high
    n = 9
    profile = [(z+drum+h*sin(pi/2*i/n),1.03*r*cos(pi/2*i/n)) for i in range(n)]
    lathe(q,u,v,[*profile,(z+drum+h,.12*r)],lead,sides)
    for i in range(16):
        a = 2*pi*i/16
        pts = [(u+1.012*k*cos(a),v+1.012*k*sin(a),e+.004) for e,k in profile[::2]]
        for s,e in zip(pts,pts[1:]):
            q.tube(s,e,.014+.008*r,rib,n=3)
    t, k = z+drum+h, lantern*r
    lathe(q,u,v,[(t-.04,.26*k),(t+.05*k,.26*k),(t+.05*k,.2*k),(t+.4*k,.2*k),(t+.4*k,.25*k),(t+.46*k,.25*k)],'Botticino',10)
    for i in range(8):
        f = Plot(q,u,v,0.,2*pi*i/8)
        quad(f,0.,-.2*k*.965,t+.1*k,.075*k,.25*k,'smoke')
    lathe(q,u,v,[(t+.46*k,.23*k),(t+.56*k,.2*k),(t+.68*k,.1*k),(t+.76*k,.03*k)],lead,10)
    lathe(q,u,v,[(t+.74*k,.02),(t+.78*k,.05*k+.012),(t+.84*k,.05*k+.012),(t+.88*k,.012)],top,6)
    q.block(u,v,t+.98*k,.012+.012*k,.02,.24*k,top)
    q.block(u,v,t+1.01*k,.12*k,.02,.012+.012*k,top)
    return t+.76*k


def abside(q, u, v, r, z0, z1, turn, wall='Cotto', roof='Piombo', n=9, lights=3):
    """Half a cylinder under half a cone. It bulges towards local -v, turned about (u, v)."""
    f = Plot(q,u,v,0.,turn)
    pts = [(r*cos(pi+pi*i/n),r*sin(pi+pi*i/n)) for i in range(n+1)]
    for (a,b),(c,e) in zip(pts,pts[1:]):
        f.face([(a,b,z0),(c,e,z0),(c,e,z1),(a,b,z1)],wall)
        f.face([(1.05*a,1.05*b,z1),(1.05*c,1.05*e,z1),(1.05*c,1.05*e,z1+.07),(1.05*a,1.05*b,z1+.07)],'Botticino')
        f.face([(a,b,z1),(c,e,z1),(1.05*c,1.05*e,z1),(1.05*a,1.05*b,z1)][::-1],'Botticino')
        f.face([(1.05*a,1.05*b,z1+.07),(1.05*c,1.05*e,z1+.07),(0.,0.,z1+.07+.42*r)],roof)
    for i in range(lights):
        g = Plot(f,0,0,0,(i-(lights-1)/2)*pi/(lights+.4))
        finestrone(g,0.,-r*.99,z0+.46*(z1-z0),.24*r,.36*(z1-z0),b=.035,n=6)



# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Duomo Nuovo')


def colonna(f, u, y, z0, z1, r, m='Botticino'):
    """A column with its base and a leafy capital."""
    f.block(u,y,z0+.05,2.8*r,2.8*r,.1,m)
    f.vertical(u,y,z0+.1,z1-.2,r,m,.86*r,n=10)
    lathe(f,u,y,[(z1-.2,.92*r),(z1-.15,1.04*r),(z1-.05,1.42*r)],m,8,pi/8)
    f.block(u,y,z1-.025,2.9*r,2.9*r,.05,m)


def trabeazione(f, w, y, z, h, m='Botticino', back=.6):
    """Architrave, frieze and a stepped cornice of height h. y is the plane of the wall."""
    for a,b,o in ((0.,.3,.12),(.3,.66,.09),(.66,.82,.18),(.82,1.,.27)):
        f.block(0,y+(back-o)/2,z+(a+b)/2*h,w+1.4*o,back+o,(b-a)*h,m)


def timpano(f, u, y, z, w, h, m='Botticino', deep=.1, curve=False):
    """A pediment, a triangle or the segment of a circle."""
    top = [(u+w/2*cos(pi*i/8),z+h*sin(pi*i/8)) for i in range(1,8)] if curve else [(u,z+h)]
    polygon(f,[(u-w/2,z),(u+w/2,z)]+top,y-deep,deep,m)


def portale(f, u, y, z, w, h, curve=False):
    f.block(u,y-.03,z+h/2+.03,w+.2,.08,h+.06,'Botticino')
    quad(f,u,y-.08,z,w,h,'Legno')
    quad(f,u,y-.088,z,.02,h,'Portico buio')
    f.block(u,y-.05,z+h+.1,w+.34,.16,.08,'Botticino')
    timpano(f,u,y,z+h+.142,w+.32,.2,deep=.12,curve=curve)


def duomo_nuovo():
    p = city_parts()
    g = Plot(p,*fronte,0.,asse,scala)
    white, wall = 'Botticino', 'Marmo'
    for i in range(5):
        g.block(0,-.78+.11*i,.02+.04*i,5.7-.06*i,1.3-.22*i,.04+.04*i,white if i%2 else 'Lastre')
    # The front in two orders, with Our Lady and four apostles on the gable.
    f = Plot(g,0,0,0)
    f.block(0,.35,1.5,5.5,.7,2.6,wall)
    f.block(0,.1,1.505,2.66,.64,2.6,wall)
    f.block(0,.3,.34,5.62,.9,.28,white)
    f.block(0,.05,.345,2.8,.9,.28,white)
    for s in (-1,1):
        for u in (.62,1.1):
            colonna(f,s*u,-.3,.48,2.36,.125)
        for u in (1.64,2.5):
            colonna(f,s*u,-.08,.48,2.36,.12)
        portale(f,s*2.07,0.,.2,.38,.84)
        f.block(s*2.07,-.02,1.86,.5,.07,.44,white)
        quad(f,s*2.07,-.064,1.72,.34,.28,'smoke')
    trabeazione(f,5.5,0.,2.36,.44)
    trabeazione(f,2.66,-.22,2.365,.45)
    portale(f,0.,-.22,.2,.6,1.2,True)
    lathe(f,0,-.33,[(1.74,.05),(1.82,.1),(1.9,.05),(1.98,.06),(2.06,.02)],white,7)
    f.block(0,.25,3.5,3.1,.7,1.42,wall)
    f.block(0,.2,2.9,3.24,.8,.2,white)
    for s in (-1,1):
        for u in (.5,.92,1.4):
            colonna(f,s*u,-.17,3.,3.98,.095)
        o = Plot(f,s*1.16,-.12,3.1)
        arch(o,0,-.012,0.,.26,.66,.13,'Medolo scuro',7)
        figura(Plot(f,s*1.16,-.2,3.12),.46,caso,white)
        scroll = [(1.54,2.8),(2.62,2.8),(2.6,2.95),(2.32,3.),(1.97,3.24),(1.76,3.62),(1.68,3.92),(1.54,3.92)]
        polygon(f,scroll if s > 0 else [(-u,z) for u,z in scroll[::-1]],.06,.3,white)
        f.block(s*2.5,.1,2.92,.3,.3,.24,white)
        figura(Plot(f,s*2.5,.1,3.04),.56,caso,white)
    finestrone(f,0.,-.1,3.12,.46,.8,white,'curtain',.07,10)
    trabeazione(f,3.1,-.1,3.98,.34)
    polygon(f,[(-1.86,4.32),(1.86,4.32),(0.,4.9)],-.34,.96,white)
    polygon(f,[(-1.4,4.38),(1.4,4.38),(0.,4.81)],-.352,.02,wall)
    lathe(f,0,-.37,[(4.42,.02),(4.48,.13),(4.62,.13),(4.68,.02)],white,8,stretch=.3)
    for u,z,h in ((0.,4.86,.68),(-.92,4.56,.56),(.92,4.56,.56),(-1.74,4.32,.56),(1.74,4.32,.56)):
        f.block(u,-.12,z+.06,.24,.24,.2,white)
        figura(Plot(f,u,-.12,z+.16),h,caso,white)
    f.block(0,-.12,5.86,.014,.02,.34,'Oro')
    # A Greek cross with lower chapels in its corners.
    g.block(0,4.6,1.35,5.2,8.,2.7,wall)
    g.block(0,4.75,2.,3.1,9.1,4.,wall)
    g.block(0,4.7,1.995,6.6,3.6,3.99,wall)
    g.block(0,4.6,2.66,5.38,8.18,.1,white)
    g.block(0,4.85,3.93,3.28,8.9,.15,white)
    g.block(0,4.7,3.92,6.78,3.78,.15,white)
    for s in (-1,1):
        for a,b in ((.7,2.9),(6.5,8.66)):
            pts = [(s*2.72,a,2.72),(s*2.72,b,2.72),(s*1.5,b,3.2),(s*1.5,a,3.2)]
            g.face(pts if s > 0 else pts[::-1],'Coppo antico')
        falde(Plot(g,s*2.6,4.7,0.,pi/2),3.6,1.6,4.,.62,'Coppo',wall,.1)
    for v,l in ((1.95,2.4),(8.,2.7)):
        falde(Plot(g,0,v),3.1,l,4.,.55,'Coppo',wall,.1)
    for k,f,span,y in lati(Plot(g,0,4.6),5.2,8.):
        if k%2:
            for u in (-3.86,-2.96,-2.1,2.1,2.96,3.86):
                f.block(u,y-.03,1.42,.17,.1,2.5,white)
            for u in (-2.5,-3.4,2.5,3.4):
                finestrone(f,u,y,1.25,.32,.86,white,'smoke',.05,7)
    for k,f,span,y in lati(Plot(g,0,4.7),6.6,3.6):
        if k%2:
            for u in (-1.66,-.98,.98,1.66):
                f.block(u,y-.03,2.02,.19,.1,3.7,white)
            lunetta(f,0.,y,2.86,1.24,white)
            portale(f,0.,y,0.,.5,1.1)
            for u in (-1.32,1.32):
                finestrone(f,u,y,1.2,.3,.8,white,'smoke',.05,7)
            f.block(0,y-.03,2.62,span,.1,.08,white)
    g.block(0,4.7,4.15,3.7,3.7,.9,wall)
    g.block(0,4.7,4.64,3.88,3.88,.1,white)
    cupola(g,0.,4.7,4.7,1.56,1.62,wall=white,lead='Rame',rib='Rame chiaro',high=1.13,sides=36,bays=12,lantern=.76,attic=.24)
    abside(g,0.,9.3,1.45,0.,3.3,pi,wall,'Coppo',9,3)
    p.draw('Duomo Nuovo',0,0,0)
    return g


duomo = duomo_nuovo()
x, d, _ = duomo.point(0,4.9)
plots.reserve(x,d,6.9*scala,11.6*scala,asse,fixed=True)


group('10  •  Duomo Vecchio')


def rotonda():
    """The round cathedral of around 1100: a ring of rough stone and a tall drum with a frieze of brick."""
    p = city_parts()
    x, d = citta(4.72,.75)
    q = Plot(p,x,d,0.,asse,scala)
    lathe(q,0,0,[(-.2,2.42),(1.28,2.42)],'Medolo',44,caps=False)
    lathe(q,0,0,[(1.28,2.42),(1.32,2.5),(1.38,2.5)],'Cotto rosato',44,caps=False)
    lathe(q,0,0,[(1.38,2.58),(1.42,2.58),(2.02,1.56)],'Coppo antico',44)
    lathe(q,0,0,[(1.7,1.58),(3.2,1.58)],'Medolo',44,caps=False)
    lathe(q,0,0,[(3.2,1.6),(3.6,1.6),(3.6,1.68),(3.68,1.7)],'Cotto rosato',44)
    lathe(q,0,0,[(3.68,1.78),(3.72,1.78),(4.46,.12),(4.5,.02)],'Coppo',44)
    lathe(q,0,0,[(4.44,.07),(4.6,.05),(4.64,.09),(4.72,.09),(4.78,.02)],'Botticino',8)
    q.block(0,0,4.9,.02,.02,.3,'Ferro')
    q.block(0,0,4.94,.14,.02,.02,'Ferro')
    for i in range(16):
        f = Plot(q,0,0,0,2*pi*i/16)
        if f.point(0,1)[1] < f.point(0,0)[1]-.2:
            continue
        # Tall niches between the windows of the drum, and small double-splayed windows below.
        if i%2:
            arch(f,0,-1.592,2.08,.4,1.06,.2,'Medolo scuro',9)
            arch(f,0,-1.604,2.26,.16,.62,.08,'smoke',7)
            archivolt(f,0,-1.63,2.94,.2,.2,.05,.04,'Cotto rosato',9)
        else:
            arch(f,0,-1.592,2.08,.34,1.02,.17,'Medolo chiaro',9)
            archivolt(f,0,-1.63,2.93,.17,.17,.05,.04,'Cotto rosato',9)
        for s in (-1,1):
            g = Plot(q,0,0,0,2*pi*(i+s*.25)/16)
            arch(g,0,-1.612,3.26,.2,.27,.1,'Medolo scuro',6)
            g = Plot(q,0,0,0,2*pi*(i+.25+s*.25)/16)
            g.block(0,-1.6,3.4,.05,.06,.38,'Cotto')
        if i:
            finestrone(f,0.,-2.42,.56,.17,.42,'Medolo chiaro','smoke' if i%2 else 'curtain',.05,6)
    # The entrance of the 16th century lies below the level of the square.
    q.block(0,-2.36,.62,1.16,.5,1.4,'Medolo chiaro')
    f = Plot(q,0,-2.6,0)
    portale(f,0.,-.01,-.06,.5,.92)
    f.block(0,.14,1.35,1.3,.5,.07,'Botticino')
    for s in (-1,1):
        q.block(s*.75,-2.95,.12,.07,.9,.24,'Botticino')
    # Transept and choir were added behind the drum.
    q.block(0,3.2,1.1,3.,3.,2.4,'Medolo')
    falde(Plot(q,0,3.3),3.,3.2,2.3,.5,'Coppo antico','Medolo',.1)
    q.block(0,3.3,1.,4.6,1.7,2.1,'Medolo')
    falde(Plot(q,0,3.3,0.,pi/2),1.7,4.6,2.05,.36,'Coppo antico','Medolo',.1)
    for k,f,span,y in lati(Plot(q,0,3.3),4.6,1.7):
        if k%2:
            finestrone(f,0.,y,.7,.4,1.,'Cotto rosato','curtain',.06,8)
    p.draw('Duomo Vecchio',0,0,0)
    return q


vecchio = rotonda()
plots.reserve(*citta(4.72,1.8),4.5,7.,asse,fixed=True)


group('11  •  Broletto')


def trifora(f, u, y, z, w, h, n=3, ring='Cotto rosato', glass='smoke'):
    """Round-headed lights with thin marble shafts under one arch of brick."""
    arch(f,u,y-.012,z-.04,w+.14,h+.17*w+.1,.34*w,ring,10)
    e = w/n
    for i in range(n):
        arch(f,u+(i-(n-1)/2)*e,y-.024,z,.76*e,h,.38*e,glass if i%2 else caso.choice(('smoke','curtain')),6)
    for i in range(n-1):
        f.vertical(u+(i-(n-2)/2)*e,y-.035,z,z+h-.3*e,.02,'Botticino',n=5)
    f.block(u,y-.03,z-.04,w+.16,.08,.04,'Botticino')


def coda(f, a, b, y, z, w=.26, h=.2, deep=.1, m='Medolo'):
    """Swallowtail battlements from a to b on the wall head."""
    n = max(1,round((b-a)/w))
    k = (b-a)/n
    for i in range(n):
        u, e = a+(i+.5)*k, .3*k
        polygon(f,[(u-e,z),(u+e,z),(u+e,z+h),(u,z+.5*h),(u-e,z+h)],y-deep/2,deep,m)


def corte(q, w, l, wing, h, wall, roof, dress):
    """Four wings round a court. dress(k, f, span, y) adds the windows of the outer walls that can be seen."""
    rise, o = .19*wing+.1, .1
    a, b, top = w/2, l/2, h+rise
    ring = lambda i,j: [(-i,-j),(i,-j),(i,j),(-i,j)]
    out, ridge, hole = ring(a+o,b+o), ring(a-wing/2,b-wing/2), ring(a-wing-o+.2,b-wing-o+.2)
    for k in range(4):
        e = (k+1)%4
        q.face([(*out[k],h),(*out[e],h),(*ridge[e],top),(*ridge[k],top)],roof)
        q.face([(*ridge[k],top),(*ridge[e],top),(*hole[e],h),(*hole[k],h)],roof)
        q.face([(*out[k],h-.05),(*out[e],h-.05),(*out[e],h),(*out[k],h)],roof)
        q.tube((*ridge[k],top),(*ridge[e],top),.04,'Coppo chiaro',n=5)
        q.tube((*out[k],h),(*ridge[k],top),.034,'Coppo chiaro',n=5)
    for k,f,span,y in lati(q,w,l,True):
        f.face([(-span/2,y,-.3),(span/2,y,-.3),(span/2,y,h),(-span/2,y,h)],wall)
        if f.point(0,1)[1] > f.point(0,0)[1]:
            dress(k,f,span,y)
        else:
            # The far wings turn an arcade to the court, and to the camera.
            i = Plot(q,0,0,0,(k+2)*pi/2)
            e, plane = span-2*wing+.2, (b if k%2 == 0 else a)-wing
            i.face([(-e/2,plane,0.),(e/2,plane,0.),(e/2,plane,h),(-e/2,plane,h)],wall)
            n = max(3,round(e/.56))
            for c in range(n):
                x = ((c+.5)/n-.5)*e
                arch(i,x,plane-.014,0.,.84*e/n,.46*h,.4*e/n,'Botticino',8)
                arch(i,x,plane-.026,0.,.66*e/n,.42*h,.32*e/n,'Portico buio',8)
                quad(i,x,plane-.02,.62*h,.2,.24*h,caso.choice(panes))
    q.block(0,0,0.,w-2*wing,l-2*wing,.05,'Lastre')


def broletto():
    p = city_parts()
    q = Plot(p,*citta(-7.75,3.95),0.,asse,scala)
    w, l, h = 8.1, 9., 2.05

    def dress(k, f, span, y):
        f.block(0,y-.03,.06,span+.08,.1,.12,'Medolo scuro')
        f.block(0,y-.02,h-.04,span+.1,.12,.07,'Cotto rosato')
        if k:
            for i in range(9):
                u = ((i+.5)/9-.5)*span
                finestrone(f,u,y,1.18,.26,.5,'Cotto rosato',caso.choice(('smoke','curtain')),.04,7)
                quad(f,u,y-.012,.34,.17,.26,'smoke')
            return
        for u,n,a in ((-3.3,3,.7),(-2.1,3,.7),(-.7,4,.95),(.75,4,.95),(2.05,3,.7)):
            trifora(f,u,y,1.12,a,.46,n)
        for u in (-3.3,-2.4,-.1,1.4,2.3):
            quad(f,u,y-.012,.36,.17,.26,'smoke')
        arch(f,-1.3,y-.014,0.,.86,.94,.43,'Botticino',12)
        arch(f,-1.3,y-.028,0.,.64,.82,.32,'Portico buio',12)
        # From the Loggia delle Grida the laws were read out to the people.
        f.block(3.3,y-.22,.86,1.1,.46,.08,'Botticino')
        for i in range(4):
            f.block(3.3+(i-1.5)*.34,y-.12,.74,.08,.28,.16,'Botticino')
            f.vertical(3.3+(i-1.5)*.34,y-.38,.9,1.42,.03,'Botticino',n=6)
        f.block(3.3,y-.42,1.,1.1,.05,.2,'Botticino')
        for i in range(3):
            archivolt(f,3.3+(i-1)*.34,y-.42,1.42,.13,.13,.05,.08,'Botticino',7)
        f.block(3.3,y-.2,1.64,1.16,.5,.06,'Coppo')
        arch(f,3.3,y-.014,.9,.4,.66,.2,'Portico buio',8)

    corte(q,w,l,1.75,h,'Medolo','Coppo antico',dress)
    # Torre del Pegol, 54 metres of rough stone with the bell that called the council.
    t = Plot(p,*citta(-3.73,.5),0.,asse,scala)
    t.block(0,0,2.95,1.06,1.06,6.3,'Medolo')
    for z in (2.15,4.2):
        t.block(0,0,z,1.12,1.12,.05,'Medolo chiaro')
    t.block(0,0,6.12,1.2,1.2,.1,'Medolo chiaro')
    for k,f,span,y in lati(t,1.06,1.06):
        for z in (1.2,2.7,3.6):
            quad(f,0.,y-.012,z,.09,.3,'reveal')
        arch(f,0.,y-.012,4.95,.62,.92,.31,'Medolo chiaro',10)
        arch(f,0.,y-.024,5.,.46,.8,.23,'reveal',10)
        f.vertical(0,y-.03,5.,5.5,.025,'Botticino',n=6)
    for k,f,span,y in lati(t,1.2,1.2,True):
        coda(f,-.6,.6,y+.05,6.17,.3,.26,.09,'Medolo')
    for s in (-1,1):
        t.block(s*.2,0,6.42,.05,.05,.5,'Ferro')
    t.block(0,0,6.68,.46,.05,.05,'Ferro')
    lathe(t,0,0,[(6.36,.15),(6.4,.15),(6.5,.1),(6.6,.07),(6.64,.02)],'bronze',10)
    p.draw('Broletto',0,0,0)
    return q, t


corti, pegol = broletto()
plots.reserve(*citta(-7.6,3.95),7.9,8.2,asse,fixed=True)


# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Case')


def tetto(q, w, l, z, rise, m, style='padiglione', o=.12, wall=None, colmo='Coppo chiaro'):
    """A low roof of curved tiles over a plan of w x l that is centred on q."""
    if style in ('capanna','fronte'):
        f = q if style == 'fronte' else Plot(q,0,0,0,pi/2)
        falde(f,*((w,l) if style == 'fronte' else (l,w)),z,rise,m,wall,o,colmo)
        return
    a, b = w/2+o, l/2+o
    e, g = (max(.03,a-.94*b),.01) if w >= l else (.01,max(.03,b-.94*a))
    base = [(-a,-b),(a,-b),(a,b),(-a,b)]
    top = [(-e,-g),(e,-g),(e,g),(-e,g)]
    rings(q,[[(u,v,z-.05) for u,v in base],[(u,v,z) for u,v in base],[(u,v,z+rise) for u,v in top]],m)
    for (u,v),(s,t) in zip(base,top):
        q.tube((u,v,z+.01),(s,t,z+rise),.034,colmo,n=5)
    if max(e,g) > .05:
        q.tube((-e,-g,z+rise),(e,g,z+rise),.042,colmo,n=6)


def finestra(f, u, y, z, w, h, trim, shutter, detail=2, glass=None):
    """A casement with a stone surround and open shutters in the wall v = y."""
    glass = glass or caso.choice(panes)
    quad(f,u,y-.012,z-.035,w+.08,h+.07,trim)
    quad(f,u,y-.022,z,w,h,glass)
    if detail < 2:
        if shutter:
            for s in (-1,1):
                quad(f,u+s*(.75*w+.045),y-.018,z-.01,.5*w,h+.02,shutter)
        return
    f.block(u,y-.03,z-.045,w+.13,.06,.03,trim)
    quad(f,u,y-.03,z,.02,h,'joinery')
    if shutter:
        for s in (-1,1):
            f.block(u+s*(.77*w+.03),y-.026,z+h/2,.5*w,.026,h+.02,shutter)


fioriere = []


def balcone(f, u, y, z, w, reach=.18, h=.24):
    f.block(u,y-reach/2,z-.02,w,reach,.045,'Botticino')
    f.block(u,y-reach+.012,z+h,w,.018,.018,'Ferro')
    n = max(4,round(w/.08))
    for i in range(n+1):
        quad(f,u+(i/n-.5)*(w-.02),y-reach+.012,z,.012,h,'Ferro')
    if caso.random() < .6:
        fioriere.append((f,u,y-reach-.02,z+h-.03,w*.8))


def camino(q, u, v, z0, z1, w=.13):
    """A chimney of the Veneto, with a flared pot against the sparks."""
    q.block(u,v,(z0+z1)/2,w,w*1.25,z1-z0,caso.choice(('Intonaco bianco','Cotto rosato','Intonaco crema','Cotto')))
    lathe(q,u,v,[(z1,.62*w),(z1+.12,1.02*w),(z1+.17,1.02*w),(z1+.2,.5*w)],'Cotto rosato',7)


def abbaino(q, u, y, z, wall, roof, w=.34):
    """A small dormer that lights the loft. y is the plane of its window."""
    q.block(u,y+.3,z+.02,w,.6,.4,wall)
    quad(q,u,y-.012,z-.02,.62*w,.2,'smoke')
    f = Plot(q,u,y+.26,0.)
    for s in (-1,1):
        pts = [(s*(w/2+.05),-.34,z+.18),(s*(w/2+.05),.4,z+.18),(0,.4,z+.32),(0,-.34,z+.32)]
        f.face(pts if s > 0 else pts[::-1],roof)
    f.face([(-w/2,-.262,z+.2),(w/2,-.262,z+.2),(0,-.262,z+.31)],wall)


def altana(q, u, v, z, w=1.1, l=.9, tenda=True):
    """A timber terrace above the ridge for the warm evenings."""
    for i in (-1,1):
        for j in (-1,1):
            q.block(u+i*(w/2-.03),v+j*(l/2-.03),z+.02,.05,.05,.9,'Legno')
    q.block(u,v,z+.14,w,l,.045,'Legno')
    for s in (-1,1):
        for h in (.24,.35):
            q.block(u,v+s*(l/2-.02),z+h,w,.025,.02,'Legno')
            q.block(u+s*(w/2-.02),v,z+h,.025,l,.02,'Legno')
    if tenda:
        q.block(u,v,z+.48,w+.04,l+.04,.025,caso.choice(('Tela','Tela','Tela ocra')))
    q.vertical(u+.1*w,v,z+.16,z+.29,.014,'Ferro',n=4)
    lathe(q,u+.1*w,v,[(z+.29,.11),(z+.305,.11)],'Botticino',8)


def portico(f, span, y, h, n, wall, trim, deep=.4, t=.13, lights=True):
    """An arcade with real depth. The body of the house has to start deep behind the plane y."""
    bay = span/n
    r = .36*bay
    zs = h-r-.1
    for i in range(n+1):
        u = -span/2+i*bay
        a, b = max(-span/2,u-bay/2+r), min(span/2,u+bay/2-r)
        f.block((a+b)/2,y+t/2,zs/2,b-a,t,zs,wall)
        f.block((a+b)/2,y+t/2,zs+.01,b-a+.05,t+.05,.05,trim)
    m = 8
    for i in range(n):
        u = -span/2+(i+.5)*bay
        for k in range(m):
            p, q = [(u-r*cos(pi*j/m),zs+r*sin(pi*j/m)) for j in (k,k+1)]
            f.face([(p[0],y,p[1]),(q[0],y,q[1]),(q[0],y,h),(p[0],y,h)],wall)
            f.face([(p[0],y,p[1]),(p[0],y+t,p[1]),(q[0],y+t,q[1]),(q[0],y,q[1])],trim)
        for s in (-1,1):
            a, b = sorted((u+s*r,u+s*bay/2))
            f.face([(a,y,zs),(b,y,zs),(b,y,h),(a,y,h)],wall)
        # Shop windows in the shade behind the pillars.
        quad(f,u,y+deep-.012,0.,1.5*r,.72*h,trim)
        quad(f,u,y+deep-.022,.05,1.26*r,.58*h,caso.choice(('amber','honey','honey','smoke','bottle')) if lights else 'smoke')


def casa(p, x, d, z, w, l, floors, turn=0., k=1., *, s=.5, wall='Intonaco ocra', roof='Coppo', trim='Botticino', style='padiglione',
         shutter='Persiane verdi', arcade=0, detail=2, balcony=0, stacks=1, bays=None, blind=(), pitch=.19, extra=None):
    """A town house of w x l centred on (x, d), drawn k times as large. Its front looks towards -v.

    blind lists the party walls: 1 right, 3 left. extra adds a dormer or a roof terrace.
    """
    q = Plot(p,x,d,z,turn,k)
    h = floors*s+.12
    deep = .4 if arcade else 0.
    low = 1.08*s if arcade else 0.
    if arcade:
        q.block(0,deep/2,low/2-.3,w,l-deep,low+.6,wall)
        q.block(0,0,(h+low)/2,w,l,h-low,wall)
        portico(Plot(q,0,0,0),w,-l/2,low,arcade,wall,trim,deep)
    else:
        q.block(0,0,(h-.8)/2,w,l,h+.8,wall)
    for side,f,span,y in lati(q,w,l):
        if side in blind:
            continue
        n = bays if bays and side%2 == 0 else max(1,round(span/.62))
        t = span/n
        for j in range(floors):
            for i in range(n):
                u = ((i+.5)/n-.5)*span*.97
                if j == 0:
                    if arcade and side == 0:
                        continue
                    if (i*7+floors+round(9*w))%3:
                        finestra(f,u,y,.32*s,.19,.42*s,trim,None,min(detail,1))
                    else:
                        quad(f,u,y-.012,0.,.32,.84*s,trim)
                        quad(f,u,y-.022,0.,.24,.77*s,caso.choice(('Legno','Persiane verdi','Persiane brune')))
                else:
                    small = j == floors-1 and floors > 2
                    tall = balcony == j and side%2 == 0
                    finestra(f,u,y,(j+(.04 if tall else .32 if small else .22))*s+.06,min(.22,.36*t),
                             (.74 if tall else .4 if small else .58)*s,trim,shutter,detail)
                    if tall and detail > 1 and i%2 == 0:
                        balcone(f,u,y,j*s+.08,.48)
        if detail > 1 and not (arcade and side):
            f.block(0,y,low+.02 if arcade else s+.03,span+.03,.05,.04,trim)
        f.block(0,y-.02,h-.035,span+.07,.1,.06,trim)
    a, b = (l,w) if style == 'fronte' else (w,l)
    rise = pitch*min(w,l)+.06 if style == 'padiglione' else pitch*b+.04
    tetto(q,w,l,h,rise,roof,style,.13,wall,'Coppo chiaro' if roof != 'Coppo chiaro' else 'Coppo')
    for i in range(stacks):
        u, v = (.3 if i%2 else -.32)*w*caso.uniform(.8,1.1), (.14 if i < 2 else -.2)*l*caso.uniform(.4,1.3)
        camino(q,u,v,h,h+rise*.8+caso.uniform(.1,.26))
    if extra == 'altana':
        altana(q,.06*w,.04*l,h+.66*rise,min(1.2,.5*w),min(.95,.42*l))
    elif extra == 'abbaino' and style != 'fronte':
        # On the slope that faces the camera.
        for side,f,span,y in lati(q,w,l):
            if side%2 == 0:
                e = .5*(l/2+.13)
                abbaino(f,.08*span,y+e*.62,h+rise*.5,wall,roof)
    return q


def grande(d):
    """Houses, trees and people grow towards the viewer. The square and everything behind it keeps its size."""
    return 1.+.021*max(0.,-d-13.)


def schiera(name, seed, points, *, w=(1.7,2.5), l=(2.,2.5), floors=(2,3,3,4), detail=2, s=(.46,.53), arcades=0., gaps=0.,
            sway=.03, step=.06, where=None, styles=('padiglione','capanna','padiglione','capanna','fronte'), extras=.16, size=grande):
    """Houses side by side. Their fronts follow the points, and they stand on the left-hand side of that line."""
    r, p = Random(seed), city_parts()
    run = [0.]
    for (x,d),(u,v) in zip(points,points[1:]):
        run.append(run[-1]+hypot(u-x,v-d))
    xs, ds = list(zip(run,(q[0] for q in points))), list(zip(run,(q[1] for q in points)))
    at, last, row = 0., (None,None), []
    w1, l1 = r.uniform(*w), r.uniform(*l)
    while at < run[-1]:
        k = size(linea(ds,at))
        a, b, c, e = linea(xs,at), linea(ds,at), linea(xs,at+k*w1), linea(ds,at+k*w1)
        if at+k*w1 > run[-1]+.3:
            break
        t = atan2(e-b,c-a)
        o = k*l1/2+r.uniform(-step,step)
        x, d = (a+c)/2-o*sin(t), (b+e)/2+o*cos(t)
        if abs(x) > lens.reach(d)+1.5 or d < -52. or not plots.fits(x,d,.92*k*w1,.88*k*l1,t) or (where and not where(x,d)):
            at += .2
            continue
        plots.reserve(x,d,k*w1,k*l1,t,fixed=True)
        row.append((at,at+k*w1,x,d,k,w1,l1,t+r.uniform(-sway,sway)))
        at += k*w1+(r.uniform(.4,1.) if r.random() < gaps else 0.)
        w1, l1 = r.uniform(*w), r.uniform(*l)
    for i,(start,stop,x,d,k,w1,l1,t) in enumerate(row):
        last = r.choice([q for q in intonaci if q != last[0]]), r.choice([q for q in tegole if q != last[1]])
        blind = [side for side,near in ((3,i > 0 and start-row[i-1][1] < .1),(1,i < len(row)-1 and row[i+1][0]-stop < .1)) if near]
        casa(p,x,d,0.,w1+.01,l1,r.choice(floors),t,k,s=r.uniform(*s),wall=last[0],roof=last[1],
             trim=r.choice(('Botticino','Botticino','Medolo chiaro')),style=r.choice(styles),shutter=r.choice(imposte),
             arcade=max(2,round(w1/.62)) if r.random() < arcades else 0,detail=detail,balcony=r.choice((0,0,1,2)),
             stacks=r.choice((1,1,2,2)),blind=blind,extra=r.choice(('altana','abbaino','abbaino')) if r.random() < extras else None)
    for start,stop,x,d,k,w1,l1,t in row:
        q = Plot(p,x,d,0.,t,k)
        q.block(0,-l1/2-.17,.015,w1+.02,.34,.05,'Lastre')
        q.block(0,-l1/2-.355,.015,w1+.02,.03,.056,'Botticino')
    p.draw(name,0,0,0)
    return row


def griglia(o, e, n):
    """A street grid: s metres along the street, t metres across it."""
    return lambda s,t: (o[0]+s*e[0]+t*n[0], o[1]+s*e[1]+t*n[1])


def palazzo(p, x, d, z, w, l, floors, turn, *, arcade, s=.6, wall='Intonaco giallo', trim='Botticino', roof='Coppo', bays=None,
            pediment=0., balcony=True, windows='tondo', k=1., vano=1.):
    """A palace on the square with an arcade, a tall main floor and a moulded cornice."""
    q = Plot(p,x,d,z,turn,k)
    low, h = 1.12*s, floors*s+.16
    deep = .5
    q.block(0,deep/2,low/2-.3,w,l-deep,low+.6,wall)
    q.block(0,0,(h+low)/2,w,l,h-low,wall)
    portico(Plot(q,0,0,0),w,-l/2,low,arcade,wall,trim,deep,.16)
    for side,f,span,y in lati(q,w,l):
        n = (bays or arcade) if side%2 == 0 else max(2,round(span/.6))
        for j in range(1,floors):
            for i in range(n):
                u = ((i+.5)/n-.5)*span*.97
                b = j*s+.14
                if j == 1:
                    if windows == 'tondo':
                        finestrone(f,u,y,b+.06,.22,.62*s,trim,caso.choice(panes),.04,8)
                    else:
                        finestra(f,u,y,b+.06,.22*vano,.6*s,trim,None,2)
                        polygon(f,[(u-.2*vano,b+.74*s),(u+.2*vano,b+.74*s),(u,b+.9*s)],y-.04,.05,trim)
                else:
                    finestra(f,u,y,j*s+.24*s+.08,.2*vano,(.34 if j == floors-1 else .5)*s*min(1.2,vano),trim,None,1)
            f.block(0,y,j*s+.1,span+.05,.06,.045,trim)
        for i,o in enumerate((.05,.09,.13)):
            f.block(0,y-o/2,h-.13+.045*i,span+2*o,o+.02,.045,trim)
        if balcony and side == 0:
            balcone(f,0.,y,s+.15,.32*span/n*3)
    rise = .19*min(w,l)+.06
    tetto(q,w,l,h,rise,roof,'padiglione',.16,wall,'Coppo chiaro')
    if pediment:
        f = Plot(q,0,-l/2-.03,0.)
        f.block(0,.12,h+.18,pediment,.3,.36,wall)
        polygon(f,[(-pediment/2-.08,h+.36),(pediment/2+.08,h+.36),(0.,h+.36+.2*pediment)],-.05,.34,trim)
    for i in (-1,1):
        camino(q,i*.3*w,.1*l,h,h+rise+.16,.15)
    return q


# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Piazza della Loggia')


def loggia():
    """The town hall of 1492-1574: an open arcade, a hall above it and a lead roof like an upturned hull."""
    p = city_parts()
    q = Plot(p,*citta(-4.55,-15.7),0.,asse,scala)
    w, l, c = 3.8, 6., -3.          # the front lies at v = 0 and looks east, away from the camera
    white, wall = 'Botticino', 'Marmo'
    low, mid, head = 1.5, 1.68, 2.86
    q.block(0,c,.05,w+.5,l+.5,.1,'Lastre')
    q.block(-.3,c+.1,low/2,w-.6,l-.8,low,wall)
    q.block(0,c,(low+head)/2,w,l,head-low,wall)
    for k,f,span,y in lati(Plot(q,0,c),w,l,True):
        n = 4 if k%2 else 3
        bay, lift = span/n, .008*(k%2)
        if k%2 and k == 1:
            portico(f,span,y,low,n,white,white,.55,.24,False)
        elif k == 0:
            # The western end is closed.
            f.face([(-span/2,y,0.),(span/2,y,0.),(span/2,y,low),(-span/2,y,low)],wall)
            for i in range(n):
                u = (i-(n-1)/2)*bay
                arch(f,u,y-.014,.1,.92,1.18,.46,white,12)
                arch(f,u,y-.028,.1,.74,1.08,.37,'Medolo chiaro' if i != 1 else 'Portico buio',12)
                if i != 1:
                    finestrone(f,u,y-.02,.42,.24,.5,white,'smoke',.05,7)
        for i in range(n+1):
            u = (i-n/2)*bay
            u -= .1*(i == n)-.1*(i == 0)
            f.block(u,y-.06,.78,.2,.16,1.4,white)
            f.block(u,y-.05,2.24,.18,.14,1.08,white)
            f.block(u,y-.08,2.77+lift,.26,.2,.14,white)
            if k%2 and i in (0,n):
                continue
            # An obelisk or a statue above every pilaster.
            f.block(u,y+.06,3.24,.2,.2,.32,white)
            if i%2:
                figura(Plot(f,u,y+.06,3.4),.42,caso,white)
            else:
                lathe(f,u,y+.06,[(3.4,.09),(3.46,.05),(3.86,.02)],white,4,pi/4)
        for i in range(n):
            u = (i-(n-1)/2)*bay
            f.block(u,y-.03,2.2,.72,.08,.98,white)
            quad(f,u,y-.08,1.84,.46,.72,caso.choice(('smoke','cool','curtain')))
            timpano(f,u,y-.02,2.62,.8,.16,white,.12,i%2 == 1)
            for s in (-1,1):
                # Heads of Roman emperors look out of the spandrels.
                lathe(f,u+s*.4*bay,y-.03,[(1.28,.02),(1.31,.08),(1.39,.08),(1.42,.02)],'Medolo scuro',7,stretch=.4)
        trabeazione(f,span,y,low+lift,mid-low+.02,white,.3)
        trabeazione(f,span,y,head-.04+lift,.24,white,.3)
        f.block(0,y+.06,3.38-lift,span-.1,.1,.05,white)
        for i in range(round(span/.11)):
            f.block((i+.5)*.11-span/2,y+.06,3.24,.035,.05,.24,white)
    # The hull.
    a, b, z, m = w/2-.14, l/2-.14, 3.04, 10
    rows, h = [], 2.36
    for i in range(m+1):
        t = 1.36*i/m
        k, e = cos(t)**.72, sin(t)/sin(1.36)
        rows.append([(s*a*k,c+r*(b-a*.86*(1-k)),z+h*e) for s,r in ((-1,-1),(1,-1),(1,1),(-1,1))])
    rings(q,rows,'Piombo')
    for i in range(17):
        r = (i/16-.5)*2
        for s in (-1,1):
            pts = [(s*(row[1][0]+.01),c+r*(row[2][1]-c)*.985,row[0][2]+.012) for row in rows]
            for e,o in zip(pts,pts[1:]):
                q.tube(e,o,.024,'Piombo chiaro',n=3)
    for i in range(11):
        r = (i/10-.5)*2
        for s in (-1,1):
            pts = [(r*row[1][0]*.975,c+s*(row[2][1]-c+.01),row[0][2]+.012) for row in rows]
            for e,o in zip(pts,pts[1:]):
                q.tube(e,o,.024,'Piombo chiaro',n=3)
    top = rows[-1]
    q.block(0,c,z+h+.04,2*top[1][0]+.1,top[2][1]-top[1][1]+.1,.1,'Piombo chiaro')
    for s in (-1,1):
        q.block(s*top[1][0],c,z+h+.26,.02,top[2][1]-top[1][1],.02,'Ferro')
        for i in range(8):
            q.block(s*top[1][0],c+(i/7-.5)*(top[2][1]-top[1][1]),z+h+.17,.018,.018,.2,'Ferro')
    p.draw('Palazzo della Loggia',0,0,0)
    return q


municipio = loggia()
x, d, _ = municipio.point(0,-3.)
plots.reserve(x,d,3.9*scala,6.2*scala,asse,fixed=True)


def orologio(q):
    """The clock tower. Its dial of 1546 shows the hours, the moon and the zodiac, two men of bronze strike the bell."""
    white = 'Botticino'
    q.block(0,.55,.95,1.26,1.1,1.9,white)
    arch(q,0,-.014,0.,.8,1.24,.4,'Marmo',12)
    arch(q,0,-.028,0.,.6,1.12,.3,'Portico buio',12)
    for z,w in ((1.93,1.4),(3.6,1.28),(4.44,1.24)):
        q.block(0,.55,z,w,w-.1,.09,white)
    q.block(0,.55,2.76,1.12,1.02,1.62,'Intonaco crema')
    q.block(0,.55,4.02,1.02,.92,.8,'Intonaco crema')
    for k,f,span,y in lati(Plot(q,0,.55),1.12,1.02):
        for s in (-1,1):
            f.block(s*(span/2-.05),y-.01,2.76,.12,.06,1.62,white)
        if k == 0:
            continue
        for z in (2.25,3.):
            quad(f,0.,y-.012,z,.2,.36,'smoke')
    y = .55-.51
    q.block(0,y-.015,2.76,1.,.07,1.,white)
    quad(q,0.,y-.056,2.31,.9,.9,'Lapislazzuli')
    disc = lambda r,o,m: q.face([(r*cos(2*pi*i/24),y-o,2.76+r*sin(2*pi*i/24)) for i in range(24)],m)
    disc(.42,.064,'Oro')
    disc(.37,.07,'Intonaco crema')
    disc(.29,.08,'Oro')
    disc(.25,.09,'Lapislazzuli')
    for i in range(12):
        a = 2*pi*i/12
        q.face([(.1*cos(a+.26),y-.1,2.76+.1*sin(a+.26)),(.21*cos(a),y-.1,2.76+.21*sin(a)),(.1*cos(a-.26),y-.1,2.76+.1*sin(a-.26))][::-1],'Oro')
    q.tube((0,y-.11,2.76),(.2,y-.11,3.02),.016,'Ferro',n=4)
    for k,f,span,y in lati(Plot(q,0,.55),1.02,.92):
        for s in (-1,1):
            finestrone(f,s*.22,y,3.76,.2,.44,white,'reveal',.04,7)
    lathe(q,0,.55,[(4.72,.2),(4.76,.2),(4.86,.15),(5.,.11),(5.04,.03)],'bronze',12)
    q.block(0,.55,5.1,.6,.05,.05,'Ferro')
    for s in (-1,1):
        q.block(s*.28,.55,4.78,.04,.04,.62,'Ferro')
        o = Plot(q,s*.4,.44,4.48)
        figura(o,.56,Random(5),'bronze')
        q.tube((s*.36,.42,4.92),(s*.2,.5,4.98),.016,'bronze',n=4)
        q.block(s*.19,.5,4.98,.06,.09,.06,'bronze')


def arcata(name, x, d, w, l, floors, turn, n, k=1., **kw):
    p = city_parts()
    palazzo(p,x,d,0.,w,l,floors,turn,arcade=n,k=k,**kw)
    p.draw(name,0,0,0)
    plots.reserve(x,d,w*k,l*k,turn,fixed=True)


# The eastern side, below the clock tower. Behind it lies the square of the cathedrals.
torre = citta(-4.4,-8.1)
p = city_parts()
orologio(Plot(p,*torre,0.,asse,scala))
p.draw('Torre dell’Orologio',0,0,0)
plots.reserve(*citta(-4.4,-7.6),1.2,1.1,asse,fixed=True)
for name,u,w,floors,n,wall in (('Portici • nord',-6.16,2.4,3,5,'Intonaco giallo'),('Portici • sud',-2.74,2.2,3,4,'Intonaco rosa')):
    arcata(name,*citta(u,-7.05),w,1.9,floors,asse,n,s=.46,wall=wall,roof='Coppo',balcony=False)
# The Monte di Pieta closes the south with two white houses and a little loggia between them.
p = city_parts()
for v,l,wall in ((-10.6,2.9,'Marmo'),(-14.1,2.7,'Marmo')):
    x, d = citta(-.86,v)
    casa(p,x,d,0.,1.7,l,2,asse,s=.5,wall=wall,roof='Coppo antico',style='fronte',shutter=None,detail=2,stacks=1)
    plots.reserve(x,d,1.7,l,asse,fixed=True)
x, d = citta(-.86,-12.4)
q = Plot(p,x,d,0.,asse)
q.block(0,0,.96,1.1,.76,.4,'Botticino')
for s in (-1,1):
    q.block(s*.5,0,.4,.1,.8,.8,'Botticino')
tetto(q,1.2,.8,1.16,.2,'Coppo')
p.draw('Monte di Pietà',0,0,0)
plots.reserve(x,d,1.2,.9,asse,fixed=True)
# Bella Italia, the monument to the ten days of 1849.
p = city_parts()
q = Plot(p,*citta(-6.5,-9.3),0.,asse)
q.block(0,0,.05,.8,.8,.1,'Lastre')
q.block(0,0,.3,.42,.42,.44,'Botticino')
q.block(0,0,.54,.5,.5,.05,'Botticino')
figura(Plot(q,0,0,.56),.66,Random(7),'Botticino')
p.draw('Bella Italia',0,0,0)


group('14  •  Piazza della Vittoria')
vittoria = 10.6, -15.8


def largo(u, v):
    """A place on Piazza della Vittoria: u metres south and v metres east of its middle."""
    return vittoria[0]+cos(asse)*u-sin(asse)*v, vittoria[1]+sin(asse)*u+cos(asse)*v


def torrione(q):
    """The tower of 1932, among the first tall buildings of Italy: brick above a stone base, with arches at the top."""
    white = 'Botticino'
    q.block(0,0,.55,2.16,2.16,1.1,white)
    q.block(0,0,1.12,2.26,2.26,.09,white)
    q.block(0,0,3.2,2.,2.,4.2,'Cotto')
    q.block(0,0,5.33,2.16,2.16,.1,white)
    q.block(0,0,5.95,2.,2.,1.2,'Cotto')
    q.block(0,0,6.6,2.2,2.2,.12,white)
    q.block(0,0,6.98,1.5,1.5,.7,'Cotto')
    q.block(0,0,7.36,1.62,1.62,.09,white)
    for k,f,span,y in lati(q,2.16,2.16):
        for i in (-1,0,1):
            arch(f,i*.66,y-.012,.0,.46,.92,.23,'Portico buio',9)
    for k,f,span,y in lati(q,2.,2.):
        for i in range(4):
            u = (i-1.5)*.46
            for j in range(9):
                quad(f,u,y-.012,1.34+.44*j,.24,.31,white)
                quad(f,u,y-.022,1.36+.44*j,.19,.27,caso.choice(panes))
        for i in range(3):
            u = (i-1)*.62
            arch(f,u,y-.012,5.42,.5,1.06,.25,white,10)
            arch(f,u,y-.024,5.42,.38,.98,.19,caso.choice(('smoke','honey','smoke')),10)
        for z in (2.2,3.52,4.84):
            f.block(0,y-.01,z,span+.02,.05,.045,white)
    for k,f,span,y in lati(q,1.5,1.5):
        for i in range(3):
            arch(f,(i-1)*.46,y-.012,6.7,.28,.52,.14,white,8)
            arch(f,(i-1)*.46,y-.024,6.7,.2,.46,.1,'smoke',8)
    q.vertical(0,0,7.4,8.1,.02,'Ferro',n=5)


def poste(q):
    """The post office in stripes of white and ochre stone. Tall pillars open its southern front."""
    w, l, h = 5.4, 2.5, 2.5
    for i in range(10):
        q.block(0,0,.25*i+.125,w,l,.25,'Botticino' if i%2 else 'Intonaco ocra')
    q.block(0,0,h+.05,w+.12,l+.12,.1,'Botticino')
    q.block(0,.1,h+.2,w-1.4,l-.9,.3,'Marmo')
    for k,f,span,y in lati(q,w,l):
        n = 8 if k%2 == 0 else 3
        e = (span-1.)/n if k%2 == 0 else span/n
        for i in range(n):
            u = (i-(n-1)/2)*e
            if k%2 == 0:
                quad(f,u,y-.014,.12,.66*e,1.9,'smoke' if i%3 else 'honey')
                for j in range(3):
                    f.block(u,y-.02,.6+.5*j,.66*e,.03,.04,'Botticino')
            else:
                for j in range(3):
                    quad(f,u,y-.014,.3+.76*j,.32,.44,caso.choice(panes))
        f.block(0,y-.1,.04+.006*(k%2),span+.3,.3,.08,'Botticino')


p = city_parts()
torre_ina = 4.3,-17.6
torrione(Plot(p,*torre_ina,0.,asse,.84))
p.draw('Torrione INA',0,0,0)
plots.reserve(*torre_ina,2.1,2.1,asse,fixed=True)
p = city_parts()
x, d = largo(-6.1,3.1)
poste(Plot(p,x,d,0.,asse+pi/2,.92))
p.draw('Palazzo delle Poste',0,0,0)
plots.reserve(x,d,5.2,2.5,asse+pi/2,fixed=True)
# The eastern side with its arcades and the slender tower with the clock, the southern side in front of it.
for name,u,w,floors,n,wall in (('Vittoria • quadriportico',-1.6,3.7,4,5,'Marmo'),('Vittoria • assicurazioni',2.5,3.9,5,6,'Travertino'),
                               ('Vittoria • albergo',6.6,3.6,4,5,'Marmo')):
    arcata(name,*largo(u,7.6),w,2.5,floors,asse,n,s=.46,wall=wall,trim='Botticino',roof='Coppo bruno',balcony=True,windows='piano',vano=1.4)
p = city_parts()
q = Plot(p,*largo(-4.4,6.9),0.,asse,.9)
q.block(0,0,1.9,1.1,1.1,3.8,'Botticino')
q.block(0,0,3.85,1.2,1.2,.1,'Botticino')
for k,f,span,y in lati(q,1.1,1.1):
    arch(f,0.,y-.012,0.,.6,1.2,.3,'Portico buio',10)
    for j in range(3):
        quad(f,0.,y-.014,1.5+.5*j,.3,.32,'smoke')
    for e,o,m in ((.25,.02,'Medolo scuro'),(.21,.04,'Tela')):
        polygon(f,[(e*cos(2*pi*i/20),3.32+e*sin(2*pi*i/20)) for i in range(20)],y-o,.05,m)
    f.tube((0,y-.05,3.32),(.08,y-.05,3.4),.013,'Ferro',n=4)
    f.tube((0,y-.05,3.32),(-.02,y-.05,3.48),.01,'Ferro',n=4)
p.draw('Torre della Rivoluzione',0,0,0)
plots.reserve(*largo(-4.4,6.9),1.2,1.2,asse,fixed=True)
# The speakers' pulpit of red stone.
p = city_parts()
q = Plot(p,*largo(-2.6,.4),0.,asse)
q.block(0,0,.03,1.2,1.2,.06,'Botticino')
q.block(0,0,.42,.6,.6,.8,'Cotto scuro')
q.block(0,0,.84,.7,.7,.06,'Botticino')
p.draw('Arengario',0,0,0)


# The squares, the lane to the cathedral and the street from the Pallata stay open.
lens = bd.Lens()
piazze = {
    'Paolo VI': [citta(u,v) for u,v in ((-12.6,-6.),(-2.2,-6.),(-2.2,-8.2),(10.6,-8.2),(10.6,-.6),(2.6,.4),(-2.6,.4),(-12.6,.2))],
    'Loggia': [citta(u,v) for u,v in ((-7.4,-15.5),(-1.7,-15.5),(-1.7,-8.1),(-7.4,-8.1))],
    'Vittoria': [largo(u,v) for u,v in ((-4.8,-5.6),(8.4,-5.6),(8.4,6.4),(-4.8,6.4))]}
# Both streets follow the grid of the Roman town from the west, one to the cathedrals and one past the Pallata.
via = [citta(u,v) for u,v in ((.2,-70.),(1.1,-56.),(.5,-42.),(1.2,-30.),(.8,-19.),(.8,-8.4))]
mameli = [citta(u,v) for u,v in ((-5.2,-66.),(-4.8,-52.),(-4.5,-41.),(-4.9,-30.),(-4.6,-18.6))]


def corsia(points, half):
    """Keep a street free of houses."""
    for (x,d),(u,v) in zip(points,points[1:]):
        n = round(hypot(u-x,v-d)/1.6)+1
        for i in range(n):
            t = (i+.5)/n
            e = d+(v-d)*t
            plots.reserve(x+(u-x)*t,e,2*half*grande(e),hypot(u-x,v-d)/n+.2,atan2(x-u,v-d),fixed=True)


corsia(via,.6)
corsia(mameli,.56)
for u,v,w,l in ((-7.4,-3.,10.6,5.8),(4.2,-4.2,12.6,7.9)):
    plots.reserve(*citta(u,v),w,l,asse,fixed=True)
plots.reserve(*citta(-4.55,-11.8),5.6,7.2,asse,fixed=True)
plots.reserve(*largo(1.8,.4),13.,11.8,asse,fixed=True)


# The western side of the cathedral square is low, or the square would vanish behind it.
bassa = dict(floors=(2,2,2,3),w=(1.7,2.3),s=(.4,.45),extras=0.,styles=('capanna','padiglione'))
schiera('Piazza Paolo VI • ponente',11,[citta(9.8,-8.25),citta(-2.,-8.25)],l=(1.7,1.8),arcades=1.,**bassa)
schiera('Piazza della Loggia • settentrione',12,[citta(-7.45,-15.8),citta(-7.45,-8.)],floors=(3,3,4),arcades=1.,s=(.42,.46),extras=.1)
schiera('Portici • angolo',13,[citta(-9.8,-8.),citta(-7.45,-8.)],floors=(3,3),l=(1.8,1.9),arcades=1.,s=(.42,.46))
schiera('Broletto • angolo',14,[citta(-7.5,-6.15),citta(-12.8,-6.15)],floors=(2,3),l=(1.7,1.8),s=(.42,.46))


def sponda(points, side, half):
    """The building line along one side of a street, with the houses on the outer side: -1 left, 1 right."""
    row = []
    for i,(x,d) in enumerate(points):
        (a,b), (c,e) = points[max(0,i-1)], points[min(len(points)-1,i+1)]
        l, k = hypot(c-a,e-b), half*grande(d)*side
        row.append((x+(e-b)/l*k,d-(c-a)/l*k))
    return row if side < 0 else row[::-1]


for i,(name,points,half) in enumerate((('Via dei Duomi',via,.98),('Corso Mameli',mameli,.94))):
    for side in (-1,1):
        schiera(f'{name} • {"nord" if side < 0 else "sud"}',20+2*i+(side > 0),sponda(points,side,half),floors=(3,3,4) if i else (2,3,3),
                arcades=.45,extras=.12,l=(2.,2.3))


def isolati():
    """Blocks of houses round a yard, in rows that grow towards the camera. Returns the middle of every yard."""
    r = Random(1512)
    yards = []
    v, j = 15.6, 0
    while v > -74.:
        k = grande(citta(0.,v)[1])
        deep, wide = 7.4*k, 9.2*k
        i0 = r.uniform(0.,wide)
        for i in range(-5,6):
            a, b = i*wide+i0-wide/2, v-deep
            x, d = citta(a,b+deep/2)
            if abs(x) > lens.reach(d)+5. or not -54. < d < 17.5:
                continue
            o, cut = .5*k, r.uniform(-.5,.5)*k
            c = [citta(p,q) for p,q in ((a-wide/2+o,b+o+cut),(a+wide/2-o,b+o),(a+wide/2-o,b+deep-o),(a-wide/2+o,b+deep-o+cut))]
            far = d < -33.
            for e in range(4):
                schiera(f'Case • {j}{i+5}{e}',1000+40*j+7*i+e,[c[e],c[(e+1)%4]],floors=(2,3,3,4) if d < -4 else (2,3,3),
                        arcades=.3 if d > -30. else 0.,extras=.2 if d < 0. else .06,detail=1 if far else 2,where=lambda x,d: d < 15.6)
            yards.append((x,d,k))
        v -= deep
        j += 1
    return yards


cortili = isolati()


def torre_pallata():
    """The gate tower of 1254 with swallowtails and a turret for its clock, above the fountain of 1596."""
    b = city_parts()
    b.block(0,0,2.,1.5,1.5,4.,'Medolo')
    b.block(0,0,.4,1.74,1.74,.8,'Medolo chiaro')
    b.block(0,0,4.04,1.72,1.72,.12,'Medolo chiaro')
    for k,f,span,y in lati(Plot(b),1.72,1.72,True):
        coda(f,-.86,.86,y+.06,4.1,.34,.32,.12,'Medolo chiaro')
        for z in (1.5,2.7):
            quad(f,0.,y+.098,z,.13,.4,'reveal')
        for e,o,m in ((.31,.08,'Medolo scuro'),(.27,.06,'Tela')):
            polygon(f,[(e*cos(2*pi*i/20),3.36+e*sin(2*pi*i/20)) for i in range(20)],y+o,.05,m)
        f.tube((0,y+.05,3.36),(.1,y+.05,3.47),.016,'Ferro',n=4)
        f.tube((0,y+.05,3.36),(-.03,y+.05,3.57),.012,'Ferro',n=4)
    b.block(0,.1,4.6,.7,.7,1.,'Medolo chiaro')
    for k,f,span,y in lati(Plot(b,0,.1),.7,.7,True):
        arch(f,0,y-.012,4.5,.3,.5,.15,'reveal',8)
    lathe(b,0,.1,[(5.1,.42),(5.16,.42),(5.6,.02)],'Coppo',4,pi/4)
    return b


pallata = -15.4,-27.6
p = torre_pallata()
ob = p.draw('Torre della Pallata',*pallata,0.,asse)
plots.reserve(*pallata,2.6,2.6,asse,fixed=True)


# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Pavimenti')
p = city_parts()
p.face([(-40.,-64.,0.),(40.,-64.,0.),(40.,14.6,0.),(-40.,14.6,0.)],'Selciato')
p.draw('Road bed',0,0,0)


def lastrico(name, at, u0, u1, v0, v1, m, line, step, z=.014):
    """A square with bands of pale stone."""
    p = city_parts()
    n = max(1,round((u1-u0)/3.)), max(1,round((v1-v0)/3.))
    for i in range(n[0]):
        for j in range(n[1]):
            a, b = u0+(u1-u0)*i/n[0], u0+(u1-u0)*(i+1)/n[0]
            c, e = v0+(v1-v0)*j/n[1], v0+(v1-v0)*(j+1)/n[1]
            p.face([(*at(*q),z) for q in ((a,c),(b,c),(b,e),(a,e))],m)
    p.draw('Open forum • '+name,0,0,0)
    p = city_parts()
    k = round((u1-u0)/step)
    for i in range(k+1):
        u = u0+(u1-u0)*i/k
        p.face([(*at(*q),z+.012) for q in ((u-.04,v0),(u+.04,v0),(u+.04,v1),(u-.04,v1))],line)
    k = round((v1-v0)/step)
    for i in range(k+1):
        v = v0+(v1-v0)*i/k
        p.face([(*at(*q),z+.02) for q in ((u0,v-.04),(u1,v-.04),(u1,v+.04),(u0,v+.04))],line)
    p.draw(name+' • fasce',0,0,0)


lastrico('Paolo VI',citta,-12.4,9.6,-8.1,-.02,'Lastre','Botticino',1.6)
lastrico('Loggia',citta,-7.3,-1.75,-15.6,-8.2,'Lastre','Travertino',1.1)
lastrico('Vittoria',largo,-4.8,8.4,-5.4,6.3,'Lastre','Travertino',1.3)


def fontana(q, name):
    """A round basin with a figure on a pillar."""
    lathe(q,0,0,[(.0,.74),(.1,.74),(.1,.66),(.3,.64),(.33,.69),(.37,.69)],'Botticino',20)
    lathe(q,0,0,[(.31,.6),(.375,.6)],'Acqua',20)
    lathe(q,0,0,[(.3,.2),(.62,.14),(.66,.26),(.72,.28),(.76,.14),(1.02,.1),(1.06,.15)],'Botticino',10)
    figura(Plot(q,0,0,1.06),.56,caso,'Botticino')
    for i in range(6):
        a = 2*pi*i/6
        pts = [((.2+.3*t)*cos(a),(.2+.3*t)*sin(a),.7+.16*4*t*(1-t)*.5-.33*t*t) for t in (0.,.25,.5,.75,1.)]
        for s,e in zip(pts,pts[1:]):
            q.tube(s,e,.014,'Zampillo',.013,4)


p = city_parts()
fontana(Plot(p,*citta(-6.6,-3.4),.02,asse),'Minerva')
fontana(Plot(p,*citta(6.4,-4.6),.02,asse),'Naiade')
p.draw('Fontane',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Città')
town = bd.City('Centro storico',594,near=17.4,far=104.,top=.4315,level=0.,turn=-.2,shrink=.42,cell=(7.4,6.2),
               storey=.4,pitch=.31,street=.5,warp=.2,haze=(.03,.44),paint=64.,start=15.9)
for u,v,w,l in ((-7.6,3.95,8.4,8.6),(0.,4.9,7.2,12.),(4.72,1.8,4.9,7.4)):
    town.reserve(*citta(u,v),w,l,asse)
p = city_parts()
# Up to the first street it covers the ragged edge of the city's floor, further back it lies below it.
steps = [(14.6,0.),(15.8,.02)]+[(d,town.base(d)+(.03 if d < 19. else -.06)) for d in (17.4,18.2,18.9,19.,19.8,20.8,22.,23.4,25.,27.,29.)]
for (a,z),(b,w) in zip(steps,steps[1:]):
    p.face([(-40.,a,z),(40.,a,z),(40.,b,w),(-40.,b,w)],'Selciato')
p.draw('Road bed • levante',0,0,0)


group('17  •  Colle Cidneo')
cidneo, cima = (-8.8,46.), -1.6


def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def alzata(x, d):
    """How far the hill lifts the ground at a place, 0 to 1."""
    p, q = (x-cidneo[0])/12.6, (d-cidneo[1])/11.4
    a, r = atan2(q,p), hypot(p,q)
    r *= 1+.05*sin(3*a+1.1)+.035*sin(5*a+.4)
    return smooth((1-r)/.6)


def colle(x, d):
    b, s = town.base(d), alzata(x,d)
    return b+s*(cima-b)-.05*(s < .02)


def pendio():
    """The ground of the hill, in the light haze of the city around it."""
    b = city_parts()
    n, m = 58, 46
    xs = [cidneo[0]-13.6+27.2*i/n for i in range(n+1)]
    ds = [cidneo[1]-12.2+24.4*j/m for j in range(m+1)]
    for i in range(n):
        for j in range(m):
            q = [(xs[i+a],ds[j+c]) for a,c in ((0,0),(1,0),(1,1),(0,1))]
            if max(alzata(*c) for c in q) > .02:
                b.face([(x,d,colle(x,d)) for x,d in q],'Prato colle')
    bd.veil(b,.12).draw('Castle hill • Cidneo',0,0,0)


pendio()


def cortina(b, points, top, low, m='Medolo', t=.22, merli=0.):
    """A battered wall through (a, b) points in the frame b, from the height low to top, with a round moulding."""
    for (x,y),(u,v) in zip(points,points[1:]):
        q = Plot(b,(x+u)/2,(y+v)/2,0.,atan2(v-y,u-x))
        n = hypot(u-x,v-y)
        rings(q,[[(-n/2,-t/2-o,z),(n/2,-t/2-o,z),(n/2,t/2,z),(-n/2,t/2,z)] for z,o in ((low,.24),(top,0.))],m)
        q.block(0,-.02,top-.14,n+.04,t+.08,.05,'Botticino')
        if merli:
            coda(q,-n/2,n/2,-t/2+.05,top,.26,merli,.08,m)


def castello():
    """The Falcon of Italy: Venetian bastions round the keep of the Visconti and the round Mirabella tower."""
    b = city_parts()
    q = Plot(b)
    fuori = [(-5.9,2.),(-6.3,-1.5),(-5.1,-3.3),(-2.9,-2.9),(-1.5,-4.3),(.9,-4.4),(2.,-3.),(4.3,-3.2),(5.8,-1.7),(5.6,1.9)]
    cortina(q,fuori,.32,-1.9)
    for x,y in ((-6.3,-1.5),(-5.1,-3.3),(4.3,-3.2),(5.8,-1.7)):
        lathe(q,x,y,[(-1.9,.42),(.24,.2),(.34,.2)],'Medolo',9)
    dentro = [(-3.3,1.5),(-3.5,-.9),(-1.,-1.5),(2.3,-1.4),(3.3,.3),(3.,1.7)]
    cortina(q,dentro,1.05,-.4,merli=.17)
    for x,y,r,h in ((-3.5,-.9,.52,1.35),(2.3,-1.4,.56,1.5),(-1.,-1.5,.36,1.3)):
        lathe(q,x,y,[(-.8,1.16*r),(h-.2,r),(h-.2,1.12*r),(h,1.12*r)],'Medolo',16)
        for i in range(9):
            f = Plot(q,x,y,0.,2*pi*i/9)
            f.block(0,-1.04*r,h+.07,.3*r,.1*r,.16,'Medolo')
        quad(Plot(q,x,y,0.,.3),0.,-1.02*r,.6*h,.08,.2,'reveal')
    # The keep, a long hall under a low tiled roof behind its battlements.
    o = Plot(q,.95,.2,0.,.06)
    o.block(0,0,.75,3.1,1.3,2.3,'Medolo')
    for k,f,span,y in lati(o,3.1,1.3,True):
        coda(f,-span/2,span/2,y+.04,1.9,.24,.2,.08,'Medolo')
    tetto(o,2.7,.95,1.9,.26,'Coppo','padiglione',.0)
    for k,f,span,y in lati(o,3.1,1.3):
        for i in range(5 if k%2 == 0 else 2):
            u = (i-(2 if k%2 == 0 else .5))*.56
            finestrone(f,u,y,1.1,.17,.34,'Medolo chiaro',caso.choice(('smoke','amber','smoke')),.04,6)
    # Mirabella, round above a square foot.
    m = Plot(q,-1.7,.1,0.,.2)
    m.block(0,0,.4,1.05,1.05,1.7,'Medolo scuro')
    lathe(m,0,0,[(1.2,.46),(2.72,.4),(2.72,.48),(2.86,.48)],'Medolo chiaro',20)
    for i in range(10):
        f = Plot(m,0,0,0.,2*pi*i/10)
        polygon(f,[(-.09,2.86),(.09,2.86),(.09,3.06),(0,2.96),(-.09,3.06)],-.48,.09,'Medolo chiaro')
    for z in (1.5,2.1):
        quad(Plot(m,0,0,0.,-.1),0.,-.462,z,.08,.22,'reveal')
    # Barracks and granaries along the western terrace, and the gate with its coat of arms.
    for x,y,w,l,t,wall in ((-4.4,.5,1.9,.85,1.35,'Intonaco crema'),(-2.4,-2.2,2.3,.8,-.2,'Intonaco pesca'),(3.7,-1.9,2.,.8,.1,'Intonaco giallo'),
                           (4.5,.5,1.7,.8,1.2,'Intonaco crema')):
        a = Plot(q,x,y,0.,t)
        a.block(0,0,.3,w,l,1.1,wall)
        for k,f,span,e in lati(a,w,l):
            for i in range(round(span/.4)):
                quad(f,((i+.5)/round(span/.4)-.5)*span,e-.012,.42,.13,.22,caso.choice(('smoke','amber','cool')))
        tetto(a,w,l,.85,.22,'Coppo','capanna',.08,wall)
    a = Plot(q,-.3,-4.42,0.,-.04)
    a.block(0,-.05,-.55,1.2,.5,1.9,'Botticino')
    arch(a,0,-.312,-1.4,.56,1.1,.28,'Portico buio',10)
    a.block(0,-.3,.06,.44,.05,.4,'Marmo')
    timpano(a,0,-.28,.42,1.3,.26,deep=.12)
    return b


castel = cidneo[0]+.6, cidneo[1]-2.4, cima, -.06
bd.put(castello(),'Castello',*castel,haze=.09,flood=.27)
p = city_parts()
f = Plot(p,castel[0],castel[1],castel[2],castel[3])
x, d, z = f.point(-1.7,.1,3.)
p.vertical(x,d,z,z+1.05,.025,'Ferro',n=5)
p.draw('Pennone',0,0,0)
tricolour('Tricolore',x+.02,d,z+1.02,.74,('3d8b57','f4f1e8','c8413a'),.1,vertical=True)


def nastro(p, points, w, m, lift=.05, n=5):
    """A road that follows the slope."""
    pts = []
    for (x,d),(u,v) in zip(points,points[1:]):
        pts.extend((x+(u-x)*i/n,d+(v-d)*i/n) for i in range(n))
    pts.append(points[-1])
    row = []
    for i,(x,d) in enumerate(pts):
        (a,b),(c,e) = pts[max(0,i-1)], pts[min(len(pts)-1,i+1)]
        l = hypot(c-a,e-b)
        s, t = -(e-b)/l*w/2, (c-a)/l*w/2
        row.append([(x+s,d+t,max(colle(x+s,d+t),colle(x,d))+lift),(x-s,d-t,max(colle(x-s,d-t),colle(x,d))+lift)])
    for q,r in zip(row,row[1:]):
        p.face([q[1],r[1],r[0],q[0]],m)


# Two hairpins lead from via Musei to the gate.
salita = [(1.2,35.4),(-2.6,36.2),(-6.4,36.6),(-9.6,37.4),(-11.,38.4),(-8.6,38.9),(-5.6,39.),(-4.2,39.8),(-6.4,40.6),(-8.4,41.2)]
p = city_parts()
nastro(p,salita,.62,'Ghiaia')
bd.veil(p,.12).draw('Gravel • salita al castello',0,0,0)

# The Pusterla vineyard covers the slope on the left. It is the largest inside the walls of a city in Europe.
p = city_parts()
filari = Random(9)
for i in range(20):
    # Every row climbs from the lane at the foot towards the bastion.
    (a,b), (c,e) = (-21.4+.46*i,42.4-.36*i), (-15.7+.2*i,45.6-.33*i)
    n = 9
    pts = [(a+(c-a)*k/n,b+(e-b)*k/n) for k in range(n+1)]
    l = hypot(c-a,e-b)
    s, w = (e-b)/l*.1, -(c-a)/l*.1
    for (x,d),(u,v) in zip(pts,pts[1:]):
        if not .04 < min(alzata(x,d),alzata(u,v)) < .93:
            continue
        lo, hi, m = colle(x,d), colle(u,v), filari.choice(('4f7034','5b7c3a','688a42','4a6a33'))
        rings(p,[[(x+k*s,d+k*w,lo+z),(u+k*s,v+k*w,hi+z),(u-k*s,v-k*w,hi+z),(x-k*s,d-k*w,lo+z)] for k,z in ((1.,-.02),(.8,.3))],m)
bd.veil(p,.12).draw('Vigneto Pusterla',0,0,0)


group('18  •  Capitolium')


def capitolium():
    """Vespasian's temple: a podium with stairs, six columns, half of them rebuilt in brick, and part of the gable."""
    b = city_parts()
    q = Plot(b)
    white, brick = 'Marmo antico', 'Cotto rosato'
    q.block(0,1.7,-.4,5.4,4.4,1.9,'Medolo')
    q.block(0,1.7,.56,5.5,4.5,.06,white)
    for i in range(7):
        q.block(0,-.62-.12*i,-.42+.0*i+(.5-.13*i)/2-.1,3.,.13,1.4+(.5-.13*i),white)
    for x,w in ((-1.76,1.6),(0.,1.9),(1.76,1.6)):
        q.block(x,3.05,1.45+.02*(x == 0.),w,1.7,1.8,'Cotto antico')
        q.block(x,2.18,1.18,.62,.06,1.2,white)
        quad(q,x,2.14,.6,.44,1.08,'Portico buio')
        q.block(x,3.05,2.38+.05*(x == 0.),w+.1,1.8,.08,white)
    for i in range(6):
        x = (i-2.5)*.94
        whole = i != 1
        top = 2.62 if whole else 1.7
        colonna(q,x,-.2,.6,top,.125,white if i in (0,3,4) else brick)
        if i in (0,5):
            colonna(q,x,.75,.6,2.62,.125,white if i else brick)
    q.block(1.17,-.2,2.76,2.7,.34,.26,white)
    q.block(-2.35,-.2,2.76,.44,.34,.26,white)
    for s in (-1,1):
        q.block(s*2.35,.6,2.75,.3,1.4,.24,white if s > 0 else brick)
    polygon(q,[(-.3,2.9),(2.62,2.9),(2.62,3.),(.36,3.76),(.02,3.7),(-.12,3.3)],-.34,.26,white)
    polygon(q,[(.1,3.),(2.05,3.),(.42,3.56),(.2,3.5)],-.352,.02,brick)
    # Broken shafts on the terrace of the forum.
    for x,y,h in ((-3.4,-1.6,.8),(-2.5,-2.1,.4),(2.7,-1.9,.6),(3.5,-1.4,1.1),(1.5,-2.4,.3)):
        q.vertical(x,y,-1.4,h-.5,.12,white,.11,8)
    return b


def teatro():
    """The Roman theatre beside the temple. Grass has taken most of its seats."""
    b = city_parts()
    q = Plot(b)
    n = 20
    at = lambda r,a,z: (r*cos(a),r*sin(a),z)
    for i in range(9):
        r, z = 1.25+.2*i, .13*i
        lo, hi = (.02,.98) if i < 5 else (.05+.03*(i-5),.95-.05*(i-5))
        m = 'Marmo antico' if i in (0,1,2,4,5) else 'Prato colle'
        for k in range(n):
            a, c = pi*(lo+(hi-lo)*k/n), pi*(lo+(hi-lo)*(k+1)/n)
            q.face([at(r,c,z),at(r,a,z),at(r,a,z+.13),at(r,c,z+.13)],'Medolo chiaro')
            q.face([at(r,a,z+.13),at(r+.2,a,z+.13),at(r+.2,c,z+.13),at(r,c,z+.13)],m)
    for s in (-1,1):
        side = [(1.25,-.6),(3.1,-.6),(3.1,1.05),(2.7,1.),(2.4,.7),(1.9,.6),(1.25,.2)]
        polygon(q,side if s > 0 else [(-u,z) for u,z in side[::-1]],-.26,.24,'Medolo')
        arch(q,s*2.6,-.272,-.3,.4,.8,.2,'Portico buio',8)
    q.add([(0,0,0.)]+[at(1.27,pi*k/18,0.) for k in range(19)],[(0,k+1,k+2) for k in range(18)],'Ghiaia')
    for i in range(6):
        q.block((i-2.5)*.7,-1.1,.0,.3,.24,.5+.5*(i%3 == 1),'Medolo chiaro')
    return b


tempio = -5.3,32.4
bd.put(capitolium(),'Capitolium',*tempio,colle(*tempio)+.9,.62,haze=.07,flood=.28,scale=.8)
arena = -.7,35.6
bd.put(teatro(),'Teatro romano',*arena,colle(*arena)+.35,.62,haze=.09,flood=.2,scale=.86)
for x,d,w,l,t in ((*tempio,6.4,6.,.62),(*arena,6.4,5.4,.62),(-4.6,28.9,7.,3.,.3)):
    town.reserve(x,d,w,l,t)


# ---------------------------------------------------------------------------------------------------------------------
group('19  •  Campanili e quartieri')


def poggiato(parts, x, d, turn, scale=1., **options):
    """Stand a building level with its front. The ground of the kit falls away behind it."""
    a, b, p, q = (f(v[i] for v in parts.vs)*scale for f,i in ((min,0),(min,1),(max,0),(max,1)))
    c, s = cos(turn), sin(turn)
    low = min(town.ground(x+u*c-v*s,d+u*s+v*c) for u in (a,p) for v in (b,q))
    town.put(parts,x,d,turn,scale=scale,sink=low-town.ground(x,d),**options)


def campanile(h, w, tip='cono', wall='Cotto', nave=None, roof='Coppo antico'):
    """A square bell tower with an open belfry, beside a church with a nave of the given width, length and height."""
    b = city_parts()
    q = Plot(b)
    q.block(0,0,.36*h,w,w,.72*h,wall)
    for z in (.24,.48,.7):
        q.block(0,0,z*h,1.06*w,1.06*w,.05,'Botticino')
    q.block(0,0,.79*h,.94*w,.94*w,.18*h,wall)
    q.block(0,0,.885*h,1.12*w,1.12*w,.07,'Botticino')
    for k,f,span,y in lati(q,.94*w,.94*w,True):
        for s in (-1,1):
            finestrone(f,s*.2*w,y,.725*h,.22*w,.13*h,'Botticino','reveal',.03,6)
        quad(f,0.,y-.04*w,.33*h,.12*w,.07*h,'reveal')
    z = .885*h+.03
    if tip == 'cono':
        lathe(q,0,0,[(z,.46*w),(z+.03*h,.46*w),(z+.03*h,.42*w),(z+.2*h,.02)],'Cotto rosato',8,pi/8)
    elif tip == 'piramide':
        lathe(q,0,0,[(z,.76*w),(z+.14*h,.02)],'Coppo',4,pi/4)
    else:
        lathe(q,0,0,[(z,.4*w),(z+.05*h,.4*w),(z+.05*h,.46*w),(z+.09*h,.44*w),(z+.13*h,.24*w),(z+.15*h,.1*w),(z+.22*h,.02)],'Rame',8,pi/8)
    if nave:
        a, l, e = nave
        o = Plot(q,a/2+w/2+.02,.3*l,0.)
        o.block(0,0,e/2-.3,a,l,e+.6,wall if wall != 'Medolo' else 'Intonaco crema')
        falde(o,a,l,e,.32*a,roof,'Intonaco crema',.08)
        for k,f,span,y in lati(o,a,l,True):
            if k%2:
                for i in range(4):
                    finestrone(f,(i-1.5)*l/4.4,y,.5*e,.11*l,.3*e,'Botticino','curtain',.04,6)
            else:
                portale(f,0.,y,0.,.2*a,.36*e)
                lunetta(f,0.,y,.58*e,.34*a,'Botticino')
    return b


def ottagono(h, w, nave=2.2):
    """A small baroque church with an octagonal drum and a lead dome."""
    b = city_parts()
    q = Plot(b)
    q.block(0,.5,.2*h,w,nave,.6*h,'Intonaco crema')
    tetto(Plot(q,0,.5),w,nave,.5*h,.12*w,'Coppo antico')
    cupola(q,0.,.3,.5*h,.4*w,.2*h,wall='Intonaco crema',lead='Piombo',rib='Piombo chiaro',high=.9,sides=16,bays=8,lantern=.8)
    return b


for name,parts,u,top,turn,k,haze,flood in (
        ('San Giuseppe',campanile(6.6,.92,'cono','Cotto',(2.3,5.2,2.2)),-15.6,.556,asse,1.,.02,.14),
        ('San Faustino',campanile(5.2,.95,'cupola','Medolo',(2.4,5.,2.2)),-18.8,.4665,asse,.95,.1,.24),
        ('San Zeno al Foro',campanile(4.2,.7,'piramide','Medolo',(1.7,3.6,1.6)),9.4,.4745,asse,1.,.08,.2),
        ('Santa Maria della Carità',ottagono(3.9,2.1),12.2,.4835,asse,1.,.06,.24),
        ('San Clemente',campanile(4.6,.72,'cono','Cotto',(1.6,3.6,1.6)),15.4,.468,asse,1.,.1,.2),
        ('Santa Maria in Calchera',campanile(4.4,.74,'cupola','Intonaco crema',(1.8,3.6,1.7)),19.2,.478,asse,1.,.07,.2),
        ('Santa Giulia',ottagono(3.8,2.4,3.4),10.6,.454,asse,1.,.16,.28),
        ('San Salvatore',campanile(4.4,.7,'piramide','Medolo'),12.4,.4515,asse,1.,.17,.3),
        ('Sant’Afra',campanile(4.6,.76,'cupola','Cotto',(1.8,3.8,1.6)),17.6,.4545,asse,.9,.17,.3),
        ('San Pietro in Oliveto',campanile(3.4,.6,'piramide','Medolo',(1.4,2.8,1.3)),1.9,.4555,asse,.9,.14,.3)):
    poggiato(parts,*town.spot(u,top),turn,k,name=name,haze=haze,flood=flood)

# North of the centre stand the stadium and the wings of the hospital, in the east the long slabs of San Polo.
town.put(bd.stadium(4.,2.9,.6,masts=4),*town.spot(-17.4,.4375),.3,name='Stadio Rigamonti',haze=.3)
for u,top in ((-20.6,.4435),(-19.6,.4425),(-18.7,.4435)):
    town.put(bd.skyscraper(1.5,2.2,.55,style='slab',pitch=.22,storey=.24,podium=False),*town.spot(u,top),.2,name='Spedali Civili',haze=.26)
for u,top,h in ((20.6,.4352,2.5),(18.9,.4345,2.4)):
    town.put(bd.skyscraper(h,1.9,.6,style='slab',pitch=.22,storey=.24),*town.spot(u,top),.35,name='San Polo',haze=.36)


def quartiere(x, d):
    r = town.rng.random()
    if d < 46:
        return 'old' if r < .5 else 'quarter' if r < .95 else 'park'
    if x > 6. and d > 74.:
        return 'villas' if r < .72 else 'copse' if r < .88 else 'field'
    if d < 72:
        return 'quarter' if r < .5 else 'old' if r < .6 else 'park' if r < .7 else 'villas'
    return 'villas' if r < .5 else 'estate' if r < .64 else 'industry' if r < .74 else 'park'


# The gardens and villas of the Ronchi climb the foot of the Maddalena.
for x,d,a,h,b in ((14.,97.,14.,1.3,9.),(28.,99.,12.,1.2,9.)):
    town.hill(x,d,a,h,b)

# Holm oaks, cypresses and limes on the slopes of the castle hill.
selva = Random(77)
for _ in range(1500):
    x, d = cidneo[0]+selva.uniform(-12.4,12.4), cidneo[1]+selva.uniform(-11.2,5.)
    s = alzata(x,d)
    if not .1 < s or not town.plots.fits(x,d,.7,.7):
        continue
    if x < -11.4 and d < 46. and s < .94:         # the vineyard
        continue
    a, b = (x-castel[0])*cos(castel[3])+(d-castel[1])*sin(castel[3]), (d-castel[1])*cos(castel[3])-(x-castel[0])*sin(castel[3])
    if -6.7 < a < 6.2 and b > -4.9:
        # Inside the walls only single trees.
        if not (selva.random() < .16 and b > -2.8 and not -4. < a < 3.6):
            continue
    if min(hypot(x-(p+(u-p)*t),d-(q+(v-q)*t)) for (p,q),(u,v) in zip(salita,salita[1:]) for t in (0.,.25,.5,.75)) < .62:
        continue
    if any(abs(x-p)+abs(d-q) < .56 for p,q,_,_ in town.trees[-60:]):
        continue
    town.tree(x,d,selva.uniform(.36,.62),colle(x,d))
print('SELVA',len(town.trees),flush=True)
town.fill(quartiere,walls=('f2e0ba','e8c48c','efd8a2','e0b196','d3997a','f1e8d6','d9cebc'),
          roofs=('b86d48','a45d3f','c37f57','8e5239'),roof=('hip','gable','hip'),old=('gable','hip','gabled'),rise=.18,
          lamps=0,glow=1.2,lit=.34,cypress=.2,pines=.06,slabs=(4,5,6,7),apron=.5,crops=('8c9557','96a062','78894a','9d9a62'),
          where=lambda x,d: alzata(x,d) < .06)
town.stats()


group('20  •  Orizzonte')
bd.air(day='9dbcdc',evening='b3a4c6')
# The snow of the Adamello shows beside the broad head of the Guglielmo.
bd.mountains('Adamello',[(-40,.5),(-24,.9),(-20.,1.2),(-18.2,2.1),(-17.,3.),(-15.9,2.7),(-14.8,3.15),(-13.4,2.5),(-11.6,1.9),(-9.,1.7),(-7.,1.3),(-3.,.8),
    (6.,.3),(40,.0)],d=212.,foot=.4275,haze=.5,sky=.2,snow=.9,rock=('c6bcc4','9d98a8'),treeline=.05,seed=5,detail=.7)
bd.mountains('Monte Guglielmo',[(-40,1.6),(-30,2.1),(-25.4,2.7),(-23.,3.3),(-21.4,3.55),(-19.8,3.2),(-18.2,2.2),(-16.,1.5),(-13.,1.5),(-10.,1.8),(-7.,1.6),(-4.,1.3),
    (-1.,1.1),(8.,.6),(40,.2)],d=188.,foot=.429,haze=.38,sky=.16,snow=2.3,rugged=.62,treeline=.5,seed=8)
bd.mountains('Prealpi di Nave',[(-40,1.2),(-26,1.4),(-22,1.05),(-19,1.3),(-16,1.1),(-13,1.6),(-10,2.05),(-7.,1.8),(-4.4,2.3),(-2.,2.),(.6,2.25),(3.4,1.8),(7,1.2),
    (12,.8),(40,.4)],d=164.,foot=.4295,haze=.3,rugged=.5,treeline=.85,seed=4)
cave = bd.mountains('Cave di Botticino',[(-40,-1.),(8,-.4),(11,.7),(14.,1.3),(16.4,1.8),(18.4,1.55),(20.4,1.95),(22.4,1.6),(25,1.2),(40,.8)],d=150.,foot=.43,haze=.34,rugged=.55,treeline=.7,seed=12)
maddalena = bd.hills('Monte Maddalena',[(-40,-1.4),(-9,-.8),(-5.,.4),(-2.,1.15),(1.,1.75),(3.6,2.2),(6.2,2.75),(8.6,3.15),(10.4,3.2),(12.4,2.75),(14.6,2.05),(17.,1.3),
    (20,.7),(24,.3),(40,-.4)],d=130.,foot=.4305,haze=.2,woods=('4b6650','728659'),seed=9,lights=50)
# The marble quarries of Botticino are pale steps in the hills on the right.
p = city_parts()
for u,w,t0,n in ((14.2,.5,.16,3),(16.2,.8,.12,5),(18.1,.45,.3,3),(20.3,.75,.14,4)):
    for i in range(n):
        a, b, c = t0+.085*i, t0+.085*i+.075, w*(1.-.14*abs(i-1.2))
        pts = [cave.slope(u+s*c+.08*sin(9*i+u),t) for s,t in ((-1,b),(1,b),(.86,a),(-.9,a))]
        p.face([(x,d-.8,z+.03) for x,d,z in pts],'Botticino')
bd.put(p,'Cave di Botticino • gradoni',0.,0.,0.,haze=.32,paint=True)
for u,h in ((8.4,.62),(9.1,.46)):
    bd.put(bd.tv_tower(h,lattice=True,pods=0),f'Antenne {u}',*maddalena.crest(u),haze=.24,paint=True)


# ---------------------------------------------------------------------------------------------------------------------
group('21  •  Cortili e alberi')
prati = city_parts()      # lawns in yards and gardens
verdi = []                # trees of the gardens: x, d, height, kind
r = Random(1849)


def aiuola(points, z=.03, m='Orto'):
    prati.face([(x,d,z) for x,d in points],m)


for x,d,k in cortili:
    if not plots.fits(x,d,1.5*k,1.1*k,asse) or d < -50.:
        continue
    a, b = r.uniform(1.4,1.8)*k, r.uniform(.9,1.2)*k
    if r.random() < .75:
        aiuola([(x+cos(asse)*u-sin(asse)*v,d+sin(asse)*u+cos(asse)*v) for u,v in ((-a,-b),(a,-b),(a,b),(-a,b))],.03,r.choice(('Orto','Prato inglese')))
    for _ in range(r.choice((1,2,2,3))):
        for _ in range(8):
            u, v = r.uniform(-1.5,1.5)*k, r.uniform(-1.,1.)*k
            e, g = x+cos(asse)*u-sin(asse)*v, d+sin(asse)*u+cos(asse)*v
            if plots.fits(e,g,.8*k,.8*k) and abs(e) < lens.reach(g)+1.:
                verdi.append((e,g,k*r.uniform(1.25,1.95),r.choice(('albero',)*5+('cipresso','magnolia'))))
                plots.reserve(e,g,.7*k,.7*k)
                break


# Where the houses leave a gap, a tree stands in its own bed.
for _ in range(9000):
    d = r.uniform(-50.,13.)
    x, k = r.uniform(-1.,1.)*(lens.reach(d)+1.2), grande(d)
    if len(verdi) > 104:
        break
    if plots.fits(x,d,1.25*k,1.25*k,asse):
        plots.reserve(x,d,1.05*k,1.05*k,asse)
        aiuola([(x+cos(asse)*u-sin(asse)*v,d+sin(asse)*u+cos(asse)*v) for u,v in ((-.5*k,-.5*k),(.5*k,-.5*k),(.5*k,.5*k),(-.5*k,.5*k))],.03,r.choice(('Orto','Prato inglese')))
        verdi.append((x,d,k*r.uniform(1.3,1.9),r.choice(('albero',)*7+('cipresso','magnolia'))))
print('ALBERI',len(verdi),flush=True)


crowns = Batch([foliage('Foglia '+h,h) for h in
                ('2c4a2b','3f6331','567f3a','75983f','96ab4a','24382b','33502f','436238','23452f','2f5a3a','4a7a4a','6b9455')])
twigs, bosco = city_parts(), Random(45)
tiglio, scuro, magnolia, felce = (0,1,2,3,4), (5,6,7,6), (8,9,1,9), (9,10,11,10)


def ciuffo(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+bosco.uniform(-.4,.4), bosco.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*bosco.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],bosco.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,bosco.uniform(.35,1.05))
            e = q+(out*.3+side*bosco.choice((-.42,.42))+up*bosco.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*bosco.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],bosco.choice(shade[1:] if u > -.1 else shade[:2]))


def albero(x, d, z, h, spread=1., shade=tiglio, sprigs=20, n=10, leaf=.8):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.42*h),.027*h,'Bark',.015*h,5)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+bosco.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,3)
        k = h*bosco.uniform(.16,.2)*(18/sprigs)**.36
        ciuffo(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def cipresso(x, d, z, h, n=24):
    """A dense spindle of upright sprays round a dark core."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.2*h),.022*h,'Bark',n=4)
    rows = [[xyz(x+.95*r*h*cos(k*pi/3),d+.95*r*h*sin(k*pi/3),z+t*h) for k in range(6)] for t,r in ((.05,.03),(.18,.062),(.45,.068),(.75,.044),(.97,.004))]
    for a,b in zip(rows,rows[1:]):
        for k in range(6):
            crowns.face([a[k],a[(k+1)%6],b[(k+1)%6],b[k]],5+k%2)
    for j in range(n):
        t, a = (j+.5)/n, 2.4*j
        w = h*.066*min(1.,4*(t+.05))*(1.04-t)**.45
        ciuffo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.05+.88*t)),h*.05*(1.2-.7*t),h*.1,scuro,7)


def raccogli():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    leaves = crowns.flush('Crown clusters')
    if leaves:
        leaves['breeze'] = .3


verdi.sort(key=lambda q: q[1])
for i,(x,d,h,kind) in enumerate(verdi):
    if kind == 'albero':
        albero(x,d,0.,h,r.uniform(.94,1.12),tiglio,*((20,10,.8) if d < -14. else (15,9,.86)))
    elif kind == 'magnolia':
        albero(x,d,0.,h*.9,.8,magnolia,22,11,.76)
    else:
        cipresso(x,d,0.,h*1.25)
    if i%24 == 23:
        raccogli()
raccogli()

# Geraniums on the balconies and along the terraces.
fiori = Batch([foliage('Geranio '+h,h) for h in ('3f6a35','5a8544','c8402f','e0604a','d9477a')])
for f,u,y,z,w in fioriere:
    a, b = xyz(*f.point(u-w/2,y,z)), xyz(*f.point(u+w/2,y,z))
    k = hypot(f.c,f.s)*(f.into.k if isinstance(f.into,Plot) else 1.)
    for j in range(16):
        c = a.lerp(b,(j+.5)/16)+up*.03*bosco.uniform(-1.,1.4)
        q = 2.4*j
        o, e = xyz(cos(q),sin(q),0)*.045, up*.05
        s = xyz(-sin(q),cos(q),0)*.02
        fiori.face([c,c+o-s+e*.4,c+o*1.5+e*.2,c+o+s+e*.4],j%2)
        if j%2:
            c = c+up*.045+o*.5
            fiori.face([c-s,c-o*.4+e*.5,c+s,c+o*.4+e*.3],2+(j//2)%2 if j%5 else 4)
fiori.flush('Terrace flowers')
prati.draw('Field • giardini',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('22  •  Vita in piazza')


def dentro(x, d, points):
    """True inside a polygon that runs counterclockwise."""
    return all((u-a)*(d-b)-(v-b)*(x-a) > 0 for (a,b),(u,v) in zip(points,points[1:]+points[:1]))


def ombrellone(p, x, d, r, tela, h=.52, turn=0.):
    """A square market umbrella with a valance."""
    q = Plot(p,x,d,0.,turn)
    q.vertical(0,0,0.,h+.2,.014,'Legno',n=5)
    ring = [(-r,-r),(r,-r),(r,r),(-r,r)]
    for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
        q.face([(a,b,h),(c,e,h),(0.,0.,h+.24)],tela)
        q.face([(a,b,h-.06),(c,e,h-.06),(c,e,h),(a,b,h)],tela)
        q.face([(c,e,h),(a,b,h),(0.,0.,h+.22)],'Tela')


def tavolini(p, x, d, k, turn, tela):
    """A cafe table with two chairs under a parasol."""
    ombrellone(p,x,d,.3*k,tela,.46*k,turn)
    q = Plot(p,x,d,0.,turn,k)
    lathe(q,0,0,[(.17,.12),(.185,.12)],'Botticino',8)
    for s in (-1,1):
        q.block(s*.2,0,.09,.09,.09,.018,'Legno')
        q.block(s*.24,0,.15,.016,.09,.12,'Legno')


def auto(p, x, d, turn, k, tone):
    """A small parked car, nose along u."""
    q = Plot(p,x,d,.0,turn,k)
    for sections,m in ((((0,.235,.09,.05),(0,.25,.098,.1),(-.01,.235,.096,.145)),tone),(((-.02,.17,.09,.143),(-.035,.11,.076,.215)),'cool'),
                       (((-.035,.112,.078,.212),(-.036,.1,.07,.226)),tone)):
        rings(q,[[(c+a*w,b*e,z) for a,b in ((-1,-.75),(-.93,-1),(.93,-1),(1,-.75),(1,.75),(.93,1),(-.93,1),(-1,.75))] for c,w,e,z in sections],m)
    for s in (-1,1):
        for v in (-1,1):
            q.tube((s*.15,v*.075,.04),(s*.15,v*.102,.04),.04,'iron',n=7)


p = city_parts()
tende = ('Tela','Tela','Tela ocra','Tela','Tela rossa')
# Cafe tables along the arcades and the market of the Saturday below the Loggia.
for u,v,k in [(-7.0+.0*i,-15.+.92*i,1.) for i in range(7)]+[(u,-7.55,1.) for u in (.2,1.1,4.6,5.5,6.4,7.3,8.2)]+[(-11.8+.95*i,-5.5,1.) for i in range(5)]:
    tavolini(p,*citta(u,v),k,asse,r.choice(tende))
for i in range(6):
    for j in range(2):
        tavolini(p,*largo(-3.+1.1*i,5.7-.9*j),1.05,asse,('Tela','Tela ocra')[j])
for i in range(8):
    for j in range(3):
        if (i,j) not in ((2,1),(5,0),(6,2)):
            ombrellone(p,*largo(-1.4+1.12*i,-3.6+1.9*j),.42,('Tela','Tela ocra','Tela rossa','Tela','Tela celeste')[(2*i+3*j)%5],.52,asse)
            q = Plot(p,*largo(-1.4+1.12*i,-3.6+1.9*j),0.,asse)
            q.block(0,-.1,.12,.6,.34,.2,'Legno')
            q.block(0,-.1,.235,.56,.3,.03,('Tela','Tela rossa','Lapislazzuli')[(i+j)%3])
for i,(u,v) in enumerate(((-3.2,-14.4),(-3.2,-13.2),(-3.2,-12.),(-3.2,-10.8),(-2.3,-13.8),(-2.3,-12.6),(-2.3,-11.4))):
    ombrellone(p,*citta(u,v),.4,tende[i%5],.5,asse)
p.draw('Tavolini',0,0,0)

paint = ('b8473d','e9dcc4','35506e','d9d9d6','6f8f8a','f2efe8','4a4f57','8b9590')
p = city_parts()
for d,s,flip in ((-13.4,.25,0),(-24.,-.25,1),(-31.5,.28,0),(-38.,-.28,1)):
    k = grande(d)
    x = linea([(q[1],q[0]) for q in via],d)+s*k
    auto(p,x,d,pi/2+asse+(pi if flip else 0.),1.05*k,r.choice(paint))
p.draw('Automobili',0,0,0)

panni = ('b8473d','e9dcc4','35506e','d9a441','6f8f6a','f2efe8','8d5a78','4a4f57','c77f5b','7fb0c4')
gente = Random(59)


def folla(name, points, at, box, n, seed, size=.25):
    """People on a square, in twos and threes."""
    folk = []
    while len(folk) < n:
        u, v = gente.uniform(*box[0]), gente.uniform(*box[1])
        x, d = at(u,v)
        folk.append((x,d,.03,gente.choice((1,2,2,3))))
    strollers('Gente • '+name,seed,folk,panni,size)


folla('Paolo VI',None,citta,((-12.,9.4),(-5.4,-.9)),58,61)
folla('Loggia',None,citta,((-6.8,-2.),(-15.2,-8.6)),30,62)
folla('Vittoria',None,largo,((-4.4,7.8),(-4.8,5.)),64,63,.27)
folk = []
for d in [1.6-1.7*i for i in range(32)]:
    if gente.random() < .8:
        folk.append((linea([(q[1],q[0]) for q in via],d)+gente.choice((-.42,.42))*grande(d),d,0.,gente.choice((1,2,2,3))))
strollers('Gente • via',64,folk,panni,.29)


# ---------------------------------------------------------------------------------------------------------------------
group('23  •  Luci')
lumi = []


def lampione(p, x, d, k=1., watts=0., heads=1, turn=0., z=0.):
    """A cast-iron post with one or two globes."""
    q = Plot(p,x,d,z,turn,k)
    q.vertical(0,0,0.,.1,.045,'Ferro',.03,n=7)
    q.vertical(0,0,.1,.86,.018,'Ferro',.013,n=6)
    for s in ((0,) if heads == 1 else (-1,1)):
        if s:
            q.tube((0,0,.78),(s*.17,0,.86),.012,'Ferro',n=4)
        lathe(q,s*.17,0,[(.86,.02),(.89,.05),(.94,.062),(.99,.05),(1.02,.02)],'Globo',8)
    if watts:
        # The light must be larger than the globe around it, or none gets out.
        lumi.append(((x,d,z+.94*k),watts*k*k,.1*k))

p = city_parts()
for u,v,w in ((-11.6,-1.,26.),(-8.4,-1.,0.),(-5.4,-1.2,26.),(-2.6,-1.1,0.),(2.7,-1.6,0.),(-10.4,-5.4,0.),(-6.6,-5.2,26.),(-3.4,-5.2,0.),(0.4,-4.6,26.),
              (3.4,-4.2,26.),(8.6,-3.4,26.),(6.8,-6.6,0.),(9.,-6.8,0.)):
    lampione(p,*citta(u,v),1.05,w,2,asse)
for u,v,w in ((-6.7,-14.6,0.),(-6.7,-12.2,28.),(-6.7,-9.9,0.),(-2.2,-9.4,28.),(-2.2,-14.9,28.),(-4.4,-9.,0.)):
    lampione(p,*citta(u,v),1.05,w,2,asse)
for i in range(4):
    for j,v in enumerate((-4.4,.6,5.2)):
        lampione(p,*largo(-3.6+3.4*i,v),1.15,34. if (i+j)%2 == 0 else 0.,2,asse)
for i,d in enumerate((.6,-4.,-8.4,-13.,-17.8,-22.6,-27.4,-32.6,-38.,-44.)):
    k = grande(d)
    lampione(p,linea([(q[1],q[0]) for q in via],d)+(.56 if i%2 else -.56)*k,d,1.05*k,34.)
for i,d in enumerate((-14.,-19.,-24.4,-30.,-36.,-42.)):
    k = grande(d)
    lampione(p,linea([(q[1],q[0]) for q in mameli],d)+(.52 if i%2 else -.52)*k,d,1.05*k,34. if i < 5 else 0.)
n = 0
for x,d,k in cortili:
    if -46. < d < 12. and abs(x) < 21. and plots.fits(x,d,.3,.3):
        lampione(p,x,d,1.05*k,30. if n < 24 else 0.)
        n += 1
# A lamp at the crossings between the blocks, first of all where no lit street passes.
n = 0
for x,d,k in sorted(cortili,key=lambda q: -q[0]):
    x, d = x+k*(4.6*cos(asse)-3.7*sin(asse)), d+k*(4.6*sin(asse)+3.7*cos(asse))
    if -47. < d < 9. and abs(x) < lens.reach(d) and plots.fits(x,d,.26,.26):
        lampione(p,x,d,1.05*k,32. if n < 20 else 0.)
        n += 1
p.draw('Lampioni',0,0,0)
for at,watts,size in lumi:
    lamp('Brescia • lampione',xyz(*at),watts,size,'ffc47c')


def illumina(name, q, spots, tint='ffcf98', size=.4):
    """Floodlights in the frame of a building: from (u, v, w) to (u, v, w) with their power."""
    for a,b,power in spots:
        lamp(name+' • proiettore',xyz(*q.point(*a)),power,size,tint,xyz(*q.point(*b)))


illumina('Duomo Nuovo',duomo,[((-1.8,-3.,.3),(-.8,0.,2.6),62.),((1.8,-3.,.3),(.8,0.,2.6),62.),((0.,-1.6,5.),(0.,3.4,6.3),46.),
                              ((3.2,1.6,4.6),(.6,4.4,6.6),52.),((-3.2,1.6,4.6),(-.6,4.4,6.6),40.),((1.4,2.2,7.2),(.2,4.6,8.4),16.),((4.9,4.7,3.2),(3.3,4.7,2.6),20.)])
illumina('Duomo Vecchio',vecchio,[((-1.6,-3.6,.3),(-.6,-1.6,2.6),36.),((2.4,-3.2,.3),(1.,-1.4,2.6),36.)])
illumina('Pegol',pegol,[((-.9,-1.8,2.2),(0.,-.5,5.2),24.),((1.3,-1.2,2.4),(.5,0.,5.2),18.)])
illumina('Broletto',corti,[((-2.7,-6.3,.2),(-2.2,-4.5,1.5),24.),((1.5,-6.3,.2),(1.2,-4.5,1.5),24.)])
illumina('Loggia',municipio,[((3.6,-3.6,.4),(1.6,-3.,2.4),34.),((-.6,-8.2,.5),(0.,-6.,2.4),34.),((3.4,-1.6,3.),(.6,-2.8,4.6),22.),((-.6,-7.6,3.),(0.,-5.,4.4),18.)])
q = Plot(city_parts(),*torre,0.,asse,scala)
illumina('Orologio',q,[((-.2,-1.7,1.6),(0.,0.,3.),16.)])
q = Plot(city_parts(),*pallata,0.,asse)
illumina('Pallata',q,[((-1.3,-2.5,3.3),(-.1,-.75,2.9),30.),((2.6,-1.,3.3),(.75,0.,2.9),26.)])
q = Plot(city_parts(),*torre_ina,0.,asse,.84)
illumina('Torrione',q,[((-1.6,-3.2,3.4),(-.2,-1.,4.6),40.),((3.2,-.8,2.8),(1.,0.,4.8),34.)])
