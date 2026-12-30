"""Parma. The baptistery of pink marble beside the cathedral on Piazza Duomo, above the roofs of the old town.

The view looks south-south-east, bearing 150 degrees, from above the gardens of San Paolo. The front of the cathedral
looks west over the square, so it turns forty degrees to the right here. The baptistery stands south of it, which is on
the right, and shows its north and west portals. A place that lies u metres south and v metres east of the cathedral's
front is citta(u,v) on the plan. The landmarks stand at about 1 : 4.6, the streets between them are shorter.

Moved into the frame, each on its true side: San Giovanni Evangelista lies further left behind the choir. The Steccata,
the Governor's palace and the torrent lie to the right, beside the viewer. Torrechiara and the peaks of the Apennines
stand up to sixty degrees to the right and keep their order. The Ducal Park is behind the viewer and is not shown.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 17.5, focus, 5.6
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, lathe, polygon, rings, strollers
from hillside import TreeSpan, foliage

plots = Plots()
caso = Random(602)
asse = radians(40.)        # the bearing of the Roman streets, seen from here
fronte = -6.1, 1.4         # the middle of the cathedral's front


def citta(u, v):
    """The place u metres south and v metres east of the cathedral's front."""
    return fronte[0]+cos(asse)*u-sin(asse)*v, fronte[1]+sin(asse)*u+cos(asse)*v


for name,tone,shade in (
        ('Giallo Parma','f3c868','d29c42'), ('Giallo chiaro','f5da94','d6b369'), ('Ocra','e2a550','b97d38'), ('Ocra scura','d08f49','a36b33'),
        ('Rosso chiaro','d68b69','ac6448'), ('Rosa antico','e8bda4','c6937b'), ('Crema','f4e7cb','d9c59d'), ('Bianco','f5efe3','d9cebb'),
        ('Grigio','dad2c4','b5aa99'), ('Salvia','ccd1b3','a4a988'),
        ('Lastre','b9aea0','988c7f'), ('Porfido','9a8279','78655d'), ('Selciato','a79a8b','83776a'), ('Granito','d3c9bb','b0a596'),
        ('Ghiaia','d8c7a8','b39f80'), ('Prato inglese','8bab50','5f833b'), ('Orto','7d9150','596c3a')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Marmo bianco','f5eee2','d6c9b5'), ('Arenaria chiara','eadcc4','c7b495'), ('Marmo antico','f0dccd','d0ac9b')):
    surface(name,tone,.66,texture=(shade,(2.6,2.8,3.1),.014))
for name,tone,shade in (('Marmo rosa','eebfac','cb8a79'), ('Rosso di Verona','d18d79','a86253'), ('Marmo in ombra','b37869','875347'), ('Arenaria','e0ceb1','b9a180'), ('Arenaria scura','bfa98a','8f7b60')):
    city_bond(surface(name,tone,.72,texture=(shade,(1.7,1.9,2.6),.018)),True,course=.09)
for name,tone,shade in (('Cotto','b56f50','87482f'), ('Cotto scuro','985741','6f3a2a'), ('Cotto rosato','c98f6d','a0684b')):
    city_bond(surface(name,tone,.78,texture=(shade,(1.4,1.5,2.),.018)),course=.075)
for name,tone,shade in (('Coppo','bf7450','8e5136'), ('Coppo nuovo','cd865a','a05f3e'), ('Coppo antico','a66b4e','744730'),
                        ('Coppo chiaro','cb9a71','9c714c'), ('Coppo bruno','935f47','66412f')):
    city_pantiles(name,tone,shade)
surface('Piombo','93a1ad',.42,.34,('6c7986',(3.1,3.3,1.2),.01))
surface('Piombo chiaro','b3bec7',.4,.32,('8c99a5',(3.1,3.3,1.2),.01))
surface('Lastra','b4aea2',.72,.08,('8e887c',(2.1,2.3,2.),.012))
surface('Lastra chiara','cbc5b8',.7,.08)
surface('Rame','8fb7a4',.5,.3,('628f7d',(3.1,3.3,1.2),.012))
surface('Ferro','353a3c',.45,.35)
surface('Legno','7b5438',.6,texture=('523624',(4.,4.,.6),.012))
surface('Ombra','33291f',.85)
surface('Persiane verdi','55745a',.62)
surface('Persiane brune','80503a',.62)
surface('Persiane grigie','8f9a94',.62)
surface('Tela','fbf5e6',.7)
surface('Tela rossa','c9573f',.7)
surface('Tela ocra','edb95c',.7)
surface('Tela verde','6f9a78',.7)
surface('Acqua','86b4bd',.12,.2)
surface('Globo','ffe6b0',.3,glow=5.4)
surface('Oro','f0bf58',.28,.65)
intonaci = ('Giallo Parma','Giallo Parma','Giallo chiaro','Ocra','Ocra scura','Rosso chiaro','Rosa antico','Crema','Giallo Parma','Bianco',
            'Giallo chiaro','Ocra','Grigio','Salvia')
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


def figura(q, h, r, m='Marmo bianco'):
    """A saint in a gown. h is the height, r chooses the pose."""
    lean, side = r.uniform(-.04,.04), r.choice((-1,1))
    lathe(q,0,0,[(0.,.2*h),(.05*h,.2*h),(.3*h,.15*h),(.52*h,.13*h),(.7*h,.155*h),(.79*h,.13*h),(.84*h,.055*h)],m,7,r.random(),stretch=.8)
    lathe(q,lean*h,-.02*h,[(.83*h,.045*h),(.88*h,.075*h),(.95*h,.075*h),(1.*h,.035*h)],m,6)
    q.tube((side*.14*h,0,.74*h),(side*.25*h,-.13*h,r.uniform(.55,.86)*h),.045*h,m,.03*h,5)


def finestrone(f, u, y, z, w, h, ring='Marmo bianco', glass='smoke', b=.045, n=8):
    """A round-headed window in a stone ring."""
    arch(f,u,y-.014,z-.03,w+2*b,h+b+.03,w/2+b,ring,n)
    arch(f,u,y-.026,z,w,h,w/2,glass,n)


def sesto(c, r, spring, acuto=False, steps=8):
    """The line of a round or pointed arch from left to right."""
    row = []
    for j in range(steps+1):
        t = -cos(pi*j/steps)
        row.append((c+r*t,spring+r*sqrt(max(0.,2.25-(abs(t)+.5)**2 if acuto else 1-t*t))))
    return row


def arcata(f, a, b, y, z0, z1, n, r, spring, deep, wall, soffit=None, *, acuto=False, steps=8):
    """A wall from u = a to b with n open arches of radius r. deep is the thickness of the wall."""
    bay, soffit = (b-a)/n, soffit or wall
    for i in range(n):
        c = a+(i+.5)*bay
        row = sesto(c,r,spring,acuto,steps)
        for p,q in zip(row,row[1:]):
            f.face([(p[0],y,p[1]),(q[0],y,q[1]),(q[0],y,z1),(p[0],y,z1)],wall)
            f.face([(p[0],y,p[1]),(p[0],y+deep,p[1]),(q[0],y+deep,q[1]),(q[0],y,q[1])],soffit)
        for s in (-1,1):
            e, g = sorted((c+s*r,c+s*bay/2))
            if g-e > .004:
                f.face([(e,y,z0),(g,y,z0),(g,y,z1),(e,y,z1)],wall)
            side = [(c+s*r,y,z0),(c+s*r,y+deep,z0),(c+s*r,y+deep,spring),(c+s*r,y,spring)]
            f.face(side if s < 0 else side[::-1],soffit)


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


def abside(q, u, v, r, z0, z1, turn, wall, roof='Coppo', n=9, lights=3, rise=.42):
    """Half a cylinder under half a cone. It bulges towards local -v, turned about (u, v)."""
    f = Plot(q,u,v,0.,turn)
    pts = [(r*cos(pi+pi*i/n),r*sin(pi+pi*i/n)) for i in range(n+1)]
    for (a,b),(c,e) in zip(pts,pts[1:]):
        f.face([(a,b,z0),(c,e,z0),(c,e,z1),(a,b,z1)],wall)
        f.face([(1.05*a,1.05*b,z1),(1.05*c,1.05*e,z1),(1.05*c,1.05*e,z1+.07),(1.05*a,1.05*b,z1+.07)],'Arenaria chiara')
        f.face([(a,b,z1),(c,e,z1),(1.05*c,1.05*e,z1),(1.05*a,1.05*b,z1)][::-1],'Arenaria chiara')
        f.face([(1.05*a,1.05*b,z1+.07),(1.05*c,1.05*e,z1+.07),(0.,0.,z1+.07+rise*r)],roof)
    for i in range(lights):
        g = Plot(f,0,0,0,(i-(lights-1)/2)*pi/(lights+.4))
        finestrone(g,0.,-r*.99,z0+.42*(z1-z0),.2*r,.38*(z1-z0),'Arenaria chiara',b=.035,n=6)


# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Battistero')
lato = 2.28                                 # one side of the octagon
apotema = lato*(1+sqrt(2))/2
fonte = 7.95, -2.3                           # its middle on the plan


def prisma(q, rows, m):
    """An octagon with a side towards the front, from pairs of height and apothem."""
    lathe(q,0,0,[(z,a/cos(pi/8)) for z,a in rows],m,8,pi/8)


def strombo(f, y, r, spring, orders=4, step=.075, m=('Marmo antico','Rosso di Verona')):
    """A splayed portal of receding arches with a carved lunette over the door."""
    for j in range(orders):
        k, e, tone = r-(j+1)*step, y+j*step, m[j%2]
        archivolt(f,0,e,spring,k,k,step,step*1.2,tone,12)
        for s in (-1,1):
            f.block(s*(k+step/2),e+step*.6,spring/2,step,step*1.2,spring,tone)
            f.vertical(s*k,e+.02,.12,spring-.06,.026,m[(j+1)%2],n=6)
            f.block(s*k,e+.02,spring-.03,.075,.075,.06,'Marmo bianco')
    k, e = r-orders*step, y+orders*step
    arch(f,0,e-.012,spring,2*k,k,k,'Marmo bianco',10)
    for i in range(7):
        u = (i-3)*.27*k
        h = sqrt(max(.05,1-(u/k)**2))*k*.72
        lathe(f,u,e-.02,[(spring+.03,.05*k+.02),(spring+.03+.7*h,.05*k+.02),(spring+.03+.76*h,.02),(spring+.03+h,.035),(spring+.05+h,.01)],
              'Marmo antico' if i%2 else 'Rosso di Verona',6)
    f.block(0,e-.02,spring-.05,2*k,.05,.12,'Marmo bianco')
    quad(f,0,e-.012,0.,2*k,spring-.1,'Legno')
    quad(f,0,e-.02,0.,.02,spring-.1,'Ombra')


def battistero():
    p = city_parts()
    q = Plot(p,*citta(*fonte),0.,asse,1.05)
    a, h = apotema, lato/2
    prisma(q,[(-.3,a+.34),(.05,a+.34),(.05,a+.2),(.12,a+.2)],'Marmo antico')
    prisma(q,[(.1,a-.32),(2.7,a-.32)],'Marmo rosa')
    prisma(q,[(2.7,a-.34),(5.95,a-.34)],'Marmo in ombra')
    prisma(q,[(5.9,a-.13),(6.6,a-.13)],'Marmo rosa')
    # String courses, the floors of the galleries and the cornice.
    prisma(q,[(2.62,a),(2.64,a+.07),(2.72,a+.1),(2.76,a+.1),(2.8,a)],'Marmo bianco')
    piani = [2.8+.78*j for j in range(5)]
    for z in piani[1:]:
        prisma(q,[(z-.13,a-.005),(z-.03,a-.005),(z-.03,a+.03),(z+.02,a+.03)],'Marmo antico')
    for k in (5,6,7,0,1):
        f = Plot(q,0,0,0,k*pi/4)
        portal = k in (0,6)
        r = .84 if portal else .76
        arcata(f,-h,h,-a,.1,2.62,1,r,1.42,.32 if portal else .2,'Marmo rosa','Marmo antico',steps=14)
        archivolt(f,0,-a-.03,1.42,r,r,.07,.06,'Marmo bianco',14)
        if portal:
            strombo(f,-a,r,1.42)
        else:
            quad(f,0,-a+.2,.1,2*r,2.5,'Marmo rosa')
            for u in (-.36,.36):
                f.vertical(u,-a+.12,.12,1.46,.035,'Rosso di Verona',n=7)
                f.block(u,-a+.12,1.5,.1,.1,.08,'Marmo bianco')
            f.block(0,-a+.13,1.57,2*r,.12,.07,'Marmo bianco')
            finestrone(f,0,-a+.19,.62,.24,.5,'Marmo bianco','Ombra',.04,7)
            figura(Plot(f,0,-a+.15,1.61),.42,caso,'Marmo antico')
        # The frieze with the beasts of the zodiac.
        for i in range(12):
            u = (i-5.5)*.17
            if abs(u) > r+.06:
                f.block(u,-a-.005,.86,.13,.03,.13,'Marmo bianco')
        f.block(-(r+h)/2,-a-.01,.76,h-r-.1,.04,.03,'Marmo antico')
        f.block((r+h)/2,-a-.01,.76,h-r-.1,.04,.03,'Marmo antico')
        # Four open galleries with straight lintels.
        for j,z in enumerate(piani[:4]):
            for i in range(8):
                u = (i-3.5)*.247
                tone = ('Marmo bianco','Rosso di Verona','Marmo antico')[(i+2*j)%3]
                f.vertical(u,-a+.055,z+.05,z+.56,.03,tone,.026,n=6)
                f.block(u,-a+.055,z+.035,.075,.075,.04,'Marmo antico')
                f.block(u,-a+.055,z+.605,.085,.085,.09,'Marmo bianco')
        # Pointed arches below the cornice.
        z = piani[4]
        arcata(f,-h+.17,h-.17,-a,z+.02,z+.72,6,.12,z+.36,.12,'Marmo antico','Marmo bianco',acuto=True,steps=6)
        quad(f,0,-a+.12,z+.02,2*h-.34,.7,'Marmo rosa')
        for i in range(7):
            f.vertical(-h+.17+(2*h-.34)*i/6,-a-.005,z+.03,z+.36,.022,'Marmo bianco',n=6)
        # The parapet.
        for i in range(9):
            arch(f,(i-4)*.215,-a-.062,z+.94,.12,.2,.06,'Rosso di Verona',6)
    z = piani[4]+.74
    prisma(q,[(z,a),(z+.03,a+.05),(z+.1,a+.13),(z+.16,a+.13),(z+.16,a+.05),(z+.45,a+.05),(z+.45,a+.1),(z+.5,a+.1)],'Marmo antico')
    prisma(q,[(z+.4,a-.12),(z+1.02,.34),(z+1.03,.2)],'Lastra')
    for i in range(24):
        t = pi/8+2*pi*i/24
        k = (a-.16)/cos((t+pi/8)%(pi/4)-pi/8)
        q.tube((k*cos(t),k*sin(t),z+.43),(.3*cos(t),.3*sin(t),z+1.04),.016 if i%3 else .032,'Lastra chiara',n=4)
    lathe(q,0,0,[(z+.97,.25),(z+1.2,.25),(z+1.2,.31),(z+1.25,.31),(z+1.48,.03)],'Marmo antico',8,pi/8)
    # Piers at the corners carry the turrets.
    for k in range(8):
        t = Plot(q,0,0,0,k*pi/4+pi/8)
        e = -a/cos(pi/8)
        t.block(0,e+.1,(z+.1)/2,.36,.26,z+.1,'Marmo rosa')
        t.block(0,e+.08,2.6,.44,.34,.1,'Marmo bianco')
        t.block(0,e+.08,.25,.44,.32,.3,'Marmo antico')
        t.block(0,e+.1,z+.32,.4,.36,.5,'Marmo antico')
        t.block(0,e+.1,z+.6,.48,.44,.07,'Marmo bianco')
        for u in (-.13,.13):
            for v in (-.11,.11):
                t.vertical(u,e+.1+v,z+.63,z+1.03,.032,'Rosso di Verona',n=6)
        t.block(0,e+.1,z+.83,.15,.13,.4,'Marmo rosa')
        t.block(0,e+.1,z+1.06,.42,.38,.07,'Marmo bianco')
        lathe(t,0,e+.1,[(z+1.09,.26),(z+1.13,.2),(z+1.75,.018)],'Marmo antico',4,pi/4)
        lathe(t,0,e+.1,[(z+1.72,.02),(z+1.77,.045),(z+1.82,.01)],'Marmo bianco',6)
    p.draw('Battistero',0,0,0)
    plots.reserve(*citta(*fonte),2*a+1.4,2*a+1.4,asse,fixed=True)
    return q


fonte_q = battistero()


# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Duomo')


def leone(q, u, v, s=1.):
    """A lion of red marble that carries a column of the porch."""
    q.block(u,v,.09,.24,.46,.18,'Marmo antico')
    q.block(u,v+.02,.25,.15*s,.32,.14,'Rosso di Verona')
    q.block(u,v-.17,.3,.15,.13,.17,'Rosso di Verona')


def duomo():
    p = city_parts()
    q = Plot(p,*citta(0.,0.),0.,asse)
    a, h, top = 3.05, 4.6, 6.7
    cima = lambda u: top-(top-h)*abs(u)/a
    polygon(q,[(-a,-.3),(a,-.3),(a,h),(0.,top),(-a,h)],.2,.36,'Arenaria')
    q.block(0,.1,.86,2*a,.2,2.32,'Arenaria')
    q.block(0,.06,.06,2*a+.16,.36,.36,'Arenaria chiara')
    # Two rows of small arches run across the front, a third climbs with the gable.
    def loggia(u0, u1, n, z0, z1):
        bay = (u1-u0)/n
        arcata(q,u0,u1,0.,z0,z1,n,.42*bay,z0+.56*(z1-z0),.2,'Arenaria chiara','Arenaria scura',steps=6)
        for i in range(n+1):
            u = u0+i*bay
            q.vertical(u,-.005,z0+.03,z0+.5*(z1-z0),.024,'Marmo bianco',n=6)
            q.block(u,-.005,z0+.53*(z1-z0),.065,.065,.05,'Marmo antico')
        q.block((u0+u1)/2,-.02,z0,u1-u0+.05,.12,.05,'Marmo bianco')
        q.block((u0+u1)/2,-.02,z1+.02,u1-u0+.05,.1,.05,'Marmo bianco')
    loggia(-2.8,2.8,20,2.02,2.62)
    for s in (-1,1):
        q.block(s*2.925,.1,2.32,.25,.2,.6,'Arenaria')
        loggia(*sorted((s*.55,s*2.8)),8,3.05,3.65)
        q.block(s*2.925,.1,3.35,.25,.2,.6,'Arenaria')
        q.block(s*2.96,-.03,h/2,.2,.12,h,'Arenaria chiara')
    q.block(0,.1,2.835,2*a,.2,.43,'Arenaria')
    q.block(0,.1,3.35,1.1,.2,.6,'Arenaria')
    polygon(q,[(-a,3.65),(a,3.65),(a,h-.78),(0.,top-.78),(-a,h-.78)],0.,.2,'Arenaria')
    n = 20
    for i in range(n):
        u, bay = (i-(n-1)/2)*.28, .28
        z = cima(u)
        arcata(q,u-bay/2,u+bay/2,0.,z-.86,z-.12,1,.115,z-.42,.2,'Arenaria chiara','Arenaria scura',steps=6)
        q.vertical(u-bay/2,-.005,z-.8,z-.44,.024,'Marmo bianco',n=6)
        q.block(u,-.02,z-.82,bay,.1,.05,'Marmo bianco')
    for s in (-1,1):
        for y,t,z0,z1,m in ((-.07,.7,-.2,.03,'Arenaria chiara'),(-.13,.82,.03,.09,'Coppo antico')):
            strip = [(0.,top+z0),(s*(a+.1),cima(a+.1)+z0),(s*(a+.1),cima(a+.1)+z1),(0.,top+z1)]
            polygon(q,strip if s > 0 else strip[::-1],y,t,m)
    q.block(0,.1,top+.28,.035,.035,.5,'Marmo bianco')
    q.block(0,.1,top+.36,.24,.035,.035,'Marmo bianco')
    finestrone(q,0.,0.,2.74,.56,1.12,'Marmo bianco','smoke',.08,12)
    q.vertical(0.,-.04,2.74,3.6,.022,'Marmo bianco',n=6)
    for s in (-1,1):
        u = s*1.95
        f = Plot(q,u,0,0)
        arch(f,0,-.014,0.,.78,1.42,.39,'Marmo bianco',10)
        arch(f,0,-.026,.98,.56,.28,.28,'Marmo antico',10)
        quad(f,0,-.026,.12,.5,.8,'Legno')
        f.block(0,-.03,.95,.62,.06,.07,'Marmo bianco')
    # The porch on two lions, with an open room above the vault.
    f = Plot(q,0,0,0)
    f.block(0,-.45,.04,1.6,1.1,.08,'Marmo antico')
    for s in (-1,1):
        leone(f,s*.54,-.74)
        f.vertical(s*.54,-.74,.32,1.14,.052,'Rosso di Verona',n=8)
        lathe(f,s*.54,-.74,[(1.1,.05),(1.2,.085),(1.24,.095)],'Marmo bianco',8,pi/8)
        f.block(s*.6,-.43,1.62,.13,.84,.78,'Arenaria chiara')
        f.block(s*.6,-.06,.7,.13,.14,1.2,'Marmo antico')
    arcata(f,-.665,.665,-.86,1.24,2.01,1,.44,1.3,.12,'Marmo bianco','Arenaria chiara',steps=12)
    f.block(0,-.43,2.04,1.44,.98,.07,'Marmo bianco')
    arcata(f,-.62,.62,-.84,2.08,2.72,3,.155,2.4,.1,'Marmo antico',steps=7)
    for s in (-1,1):
        f.block(s*.57,-.42,2.4,.1,.72,.64,'Marmo antico')
    quad(f,0,-.02,2.08,1.,.6,'Ombra')
    falde(Plot(f,0,-.42),1.3,.92,2.72,.36,'Coppo','Marmo bianco',.07)
    arch(f,0,-.016,0.,.9,1.6,.45,'Marmo antico',12)
    arch(f,0,-.03,1.1,.68,.36,.34,'Marmo bianco',12)
    quad(f,0,-.03,.08,.6,1.,'Legno')
    # Nave and aisles. The chapels along the northern side are of brick.
    q.block(0,6.2,2.4,3.1,11.4,5.4,'Arenaria')
    falde(Plot(q,0,6.35),3.1,11.5,5.1,1.02,'Coppo','Arenaria')
    for s in (-1,1):
        q.block(s*2.28,6.2,1.3,1.5,11.3,3.2,'Cotto rosato')
        pts = [(s*3.13,.56,2.86),(s*3.13,11.9,2.86),(s*1.55,11.9,3.66),(s*1.55,.56,3.66)]
        q.face(pts if s > 0 else pts[::-1],'Coppo antico')
    g = Plot(q,0,0,0,-pi/2)                     # looks north, u runs west
    for i in range(6):
        u = -(1.55+1.86*i)
        finestrone(g,u,-1.55,4.0,.26,.72,'Arenaria chiara','smoke',.05,8)
        f = Plot(g,u,-3.03,0.)
        f.block(0,-.26,.85,1.44,.52,2.3,'Cotto')
        finestrone(f,0,-.52,.62,.32,.92,'Arenaria chiara','curtain' if i%3 else 'amber',.05,8)
        falde(Plot(f,0,-.24),1.46,.6,2.,.34,'Coppo','Cotto',.06)
        for s in (-1,1) if i == 5 else (1,):
            f.block(s*.93,-.36,1.1,.3,.52,2.8,'Cotto rosato')
            lathe(f,s*.93,-.36,[(2.5,.25),(2.56,.25),(2.62,.15),(3.,.02)],'Arenaria chiara',4,pi/4)
    arcata(g,-11.8,-.75,-1.6,4.62,5.02,36,.115,4.84,.05,'Arenaria chiara','Arenaria scura',steps=5)
    # Transept with an apse, crossing and choir.
    v = 13.4
    q.block(0,v,2.2,10.2,3.1,5.4,'Arenaria')
    falde(Plot(q,0,v,0,pi/2),3.1,10.3,4.9,.98,'Coppo','Arenaria')
    abside(q,-5.08,v,1.12,0.,3.1,-pi/2,'Arenaria',lights=3)
    f = Plot(g,0,0,0)
    arcata(f,-v-1.5,-v+1.5,-5.13,4.2,4.75,10,.12,4.5,.04,'Arenaria chiara','Arenaria scura',steps=6)
    finestrone(f,-v,-5.1,3.45,.3,.6,'Arenaria chiara','smoke',.05,8)
    q.block(0,17.,2.2,3.1,4.2,5.4,'Arenaria')
    falde(Plot(q,0,17.),3.1,4.2,4.9,.9,'Coppo','Arenaria')
    abside(q,0,19.,1.45,0.,3.9,pi,'Arenaria',lights=0)
    # The octagon that holds Correggio's Assumption.
    f = Plot(q,0,v,0.)
    k = 2.02
    prisma(f,[(4.6,k),(7.,k)],'Arenaria')
    prisma(f,[(5.95,k),(5.96,k+.07),(6.04,k+.07),(6.05,k)],'Arenaria chiara')
    for i in range(8):
        o = Plot(f,0,0,0,i*pi/4)
        arcata(o,-.78,.78,-k-.05,6.16,6.84,6,.105,6.58,.05,'Arenaria chiara','Arenaria scura',steps=6)
        for j in range(7):
            o.vertical(-.78+.26*j,-k-.06,6.2,6.56,.022,'Marmo bianco',n=5)
        finestrone(o,0,-k,5.2,.3,.6,'Arenaria chiara','smoke',.05,8)
    prisma(f,[(6.98,k),(7.02,k+.1),(7.1,k+.12),(7.1,k+.12)],'Arenaria chiara')
    prisma(f,[(7.1,k+.12),(7.45,k-.1),(7.85,k-.5),(8.15,k-1.1),(8.28,.4)],'Rame')
    lathe(f,0,0,[(8.24,.3),(8.7,.3),(8.7,.38),(8.76,.38),(9.05,.05)],'Arenaria chiara',8,pi/8)
    for i in range(8):
        quad(Plot(f,0,0,0,i*pi/4),0,-.285,8.34,.1,.28,'smoke')
    f.block(0,0,9.22,.03,.03,.4,'Oro')
    f.block(0,0,9.28,.2,.03,.03,'Oro')
    p.draw('Duomo',0,0,0)
    plots.reserve(*citta(0.,.6),7.4,4.,asse,fixed=True)
    plots.reserve(*citta(-.4,9.5),8.2,19.6,asse,fixed=True)
    plots.reserve(*citta(0.,v),12.8,4.4,asse,fixed=True)
    return q


duomo_q = duomo()


# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Campanile')


def angelo(q, z, h):
    """The gilded archangel on the tip of the spire. It turns with the wind."""
    lathe(q,0,0,[(z,.05*h),(z+.05*h,.17*h),(z+.4*h,.12*h),(z+.6*h,.15*h),(z+.7*h,.13*h),(z+.76*h,.045*h)],'Oro',8)
    lathe(q,0,0,[(z+.75*h,.04*h),(z+.82*h,.085*h),(z+.92*h,.085*h),(z+h,.03*h)],'Oro',8)
    for s in (-1,1):
        wing = [(s*.05*h,z+.44*h),(s*.3*h,z+.22*h),(s*.36*h,z+.5*h),(s*.3*h,z+.86*h),(s*.17*h,z+.92*h),(s*.05*h,z+.7*h)]
        polygon(q,wing if s > 0 else wing[::-1],.05*h,.05*h,'Oro')
    q.tube((.1*h,-.05*h,z+.62*h),(.26*h,-.2*h,z+.76*h),.035*h,'Oro',n=5)
    q.block(.27*h,-.21*h,z+.9*h,.03*h,.03*h,.42*h,'Oro')
    q.block(.27*h,-.21*h,z+1.*h,.16*h,.03*h,.03*h,'Oro')


def campanile():
    p = city_parts()
    q = Plot(p,*citta(4.08,1.0),0.,asse)
    w = 1.78
    q.block(0,0,3.6,w,w,7.8,'Cotto')
    q.block(0,0,.15,w+.2,w+.2,.9,'Arenaria')
    for z in (2.45,4.85,7.25):
        q.block(0,0,z+.05,w+.18,w+.18,.1,'Marmo bianco')
        q.block(0,0,z-.03,w+.1,w+.1,.08,'Cotto rosato')
    for k,f,span,y in lati(q,w,w,True):
        for s in (-1,1):
            f.block(s*(w/2-.11),y-.03,3.79,.24,.1,7.08,'Cotto rosato')
            f.vertical(s*(w/2+.02),y-.02,7.4,9.2,.05,'Marmo bianco',n=7)
        for z in (2.1,4.5,6.9):
            for i in range(6):
                arch(f,(i-2.5)*.215,y-.012,z,.15,.17,.075,'Cotto scuro',5)
        quad(f,0.,y-.014,1.35,.12,.4,'Ombra')
        quad(f,0.,y-.014,3.3,.12,.46,'Ombra')
        for s in (-1,1):
            finestrone(f,s*.17,y,5.4,.22,.72,'Marmo bianco','Ombra',.045,7)
        f.vertical(0,y-.05,5.4,5.95,.026,'Marmo bianco',n=6)
        # Three tall lancets on each side of the belfry.
        arch(f,0,y-.012,7.48,1.3,1.58,.5,'Marmo bianco',10)
        for i in (-1,0,1):
            arch(f,i*.38,y-.03,7.56,.29,1.22+.12*(i == 0),.2,'Ombra',8)
        for i in (-1,1):
            f.vertical(i*.19,y-.06,7.56,8.5,.032,'Marmo bianco',n=6)
        for i in range(8):
            arch(f,(i-3.5)*.2,y-.05,9.08,.14,.16,.07,'Cotto scuro',5)
        for i in range(8):
            f.vertical((i-3.5)*.21,y-.1,9.4,9.62,.024,'Marmo bianco',n=5)
        f.block(0,y-.1,9.64,span+.3,.09,.05,'Marmo bianco')
    q.block(0,0,8.4,w-.06,w-.06,1.8,'Cotto')
    q.block(0,0,9.33,w+.28,w+.28,.12,'Marmo bianco')
    q.block(0,0,9.24,w+.14,w+.14,.08,'Cotto rosato')
    for i in (-1,1):
        for j in (-1,1):
            u, v = i*(w/2+.02), j*(w/2+.02)
            q.block(u,v,9.6,.24,.24,.44,'Marmo bianco')
            lathe(q,u,v,[(9.82,.17),(9.86,.12),(10.35,.012)],'Marmo bianco',4,pi/4)
    lathe(q,0,0,[(9.36,.7),(9.72,.7),(9.72,.77),(9.79,.77),(9.79,.66),(10.95,.07)],'Cotto rosato',12)
    lathe(q,0,0,[(10.92,.05),(10.98,.09),(11.04,.09),(11.08,.03)],'Oro',8)
    angelo(q,11.06,.56)
    p.draw('Campanile',0,0,0)
    plots.reserve(*citta(4.08,1.),2.3,2.3,asse,fixed=True)
    return q


torre_q = campanile()


# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Case')


def finestra(f, u, y, z, w, h, trim, shutter, detail=2, glass=None):
    """A casement with a surround and open shutters in the wall v = y."""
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
    f.block(u,y-reach/2,z-.02,w,reach,.045,'Marmo bianco')
    f.block(u,y-reach+.012,z+h,w,.018,.018,'Ferro')
    n = max(4,round(w/.08))
    for i in range(n+1):
        quad(f,u+(i/n-.5)*(w-.02),y-reach+.012,z,.012,h,'Ferro')
    if caso.random() < .6:
        fioriere.append((f,u,y-reach-.02,z+h-.03,w*.8))


def camino(q, u, v, z0, z1, w=.14):
    """A brick chimney under its own little roof of tiles."""
    q.block(u,v,(z0+z1)/2,w,w*1.4,z1-z0,caso.choice(('Crema','Cotto rosato','Giallo chiaro','Cotto')))
    for i in (-1,1):
        q.block(u,v+i*.5*w,z1+.03,w*.9,w*.24,.07,'Cotto')
    q.block(u,v,z1+.08,w*1.35,w*1.75,.035,'Coppo antico')


def abbaino(q, u, y, z, wall, roof, w=.34):
    """A small dormer that lights the loft. y is the plane of its window."""
    q.block(u,y+.3,z+.02,w,.6,.4,wall)
    quad(q,u,y-.012,z-.02,.62*w,.2,'smoke')
    f = Plot(q,u,y+.26,0.)
    for s in (-1,1):
        pts = [(s*(w/2+.05),-.34,z+.18),(s*(w/2+.05),.4,z+.18),(0,.4,z+.32),(0,-.34,z+.32)]
        f.face(pts if s > 0 else pts[::-1],roof)
    f.face([(-w/2,-.262,z+.2),(w/2,-.262,z+.2),(0,-.262,z+.31)],wall)


def altana(q, u, v, z, w=1.1, l=.9, wall='Giallo chiaro', roof='Coppo'):
    """An open loggia above the roof, with a tiled roof of its own."""
    for i in (-1,1):
        for j in (-1,1):
            q.block(u+i*(w/2-.062),v+j*(l/2-.062),z+.22,.1,.1,.66,wall)
    q.block(u,v,z,w,l,.3,wall)
    for s in (-1,1):
        q.block(u,v+s*(l/2-.055),z+.2,w-.1,.05,.13,wall)
        q.block(u+s*(w/2-.055),v,z+.2,.05,l-.1,.13,wall)
    q.block(u,v,z+.33,w-.2,l-.2,.3,'Ombra')
    tetto(Plot(q,u,v),w,l,z+.55,.16,roof,'padiglione',.07)


def portico(f, span, y, h, n, wall, trim, deep=.4, t=.13):
    """An arcade with real depth. The body of the house has to start deep behind the plane y."""
    bay = span/n
    r = .36*bay
    arcata(f,-span/2,span/2,y,0.,h,n,r,h-r-.1,t,wall,trim)
    for i in range(n):
        u = -span/2+(i+.5)*bay
        # Shop windows in the shade behind the pillars.
        quad(f,u,y+deep-.012,0.,1.5*r,.72*h,trim)
        quad(f,u,y+deep-.022,.05,1.26*r,.58*h,caso.choice(('amber','honey','honey','smoke','bottle')))


def bottega(f, u, y, w, h, tela):
    """A shop front under an awning."""
    quad(f,u,y-.012,0.,w,h,'Legno')
    quad(f,u,y-.022,.06,w-.1,h-.14,caso.choice(('amber','honey','opal','honey')))
    pts = [(u-w/2,y-.02,h+.05),(u+w/2,y-.02,h+.05),(u+w/2,y-.34,h-.1),(u-w/2,y-.34,h-.1)]
    f.face(pts[::-1],tela)
    f.face([(u-w/2,y-.34,h-.15),(u+w/2,y-.34,h-.15),(u+w/2,y-.34,h-.1),(u-w/2,y-.34,h-.1)],tela)


def casa(p, x, d, z, w, l, floors, turn=0., k=1., *, s=.5, wall='Giallo Parma', roof='Coppo', trim='Crema', style='padiglione',
         shutter='Persiane verdi', arcade=0, detail=2, balcony=0, stacks=1, bays=None, blind=(), pitch=.2, extra=None, shops=False):
    """A town house of w x l centred on (x, d), drawn k times as large. Its front looks towards -v.

    blind lists the party walls: 1 right, 3 left. extra adds a dormer or a loggia on the roof.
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
        n = bays if bays and side%2 == 0 else max(1,round(span/.6))
        t = span/n
        for j in range(floors):
            for i in range(n):
                u = ((i+.5)/n-.5)*span*.97
                if j == 0:
                    if arcade and side == 0:
                        continue
                    if shops and side == 0:
                        bottega(f,u,y,.8*t,.8*s,caso.choice(('Tela','Tela rossa','Tela ocra','Tela verde','Tela')))
                    elif (i*7+floors+round(9*w))%3:
                        finestra(f,u,y,.32*s,.19,.42*s,trim,None,min(detail,1))
                    else:
                        arch(f,u,y-.012,0.,.34,.88*s,.17,trim,8)
                        arch(f,u,y-.022,0.,.25,.8*s,.125,caso.choice(('Legno','Persiane verdi','Persiane brune')),8)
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
        altana(q,.06*w,.04*l,h+.55*rise,min(1.1,.5*w),min(.9,.42*l),wall,roof)
    elif extra == 'abbaino' and style != 'fronte':
        # On the slope that faces the camera.
        for side,f,span,y in lati(q,w,l):
            if side%2 == 0:
                e = .5*(l/2+.13)
                abbaino(f,.08*span,y+e*.62,h+rise*.5,wall,roof)
    return q


def corte(q, w, l, wing, h, wall, roof, dress, loggia='Crema'):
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
                arch(i,x,plane-.014,0.,.84*e/n,.46*h,.4*e/n,loggia,8)
                arch(i,x,plane-.026,0.,.66*e/n,.42*h,.32*e/n,'Ombra',8)
                quad(i,x,plane-.012,.6*h,.28,.3*h,loggia)
                quad(i,x,plane-.02,.62*h,.2,.24*h,caso.choice(panes))
    q.block(0,0,0.,w-2*wing,l-2*wing,.05,'Lastre')


def grande(d):
    """Houses, trees and people grow towards the viewer. The square and everything behind it keeps its size."""
    return 1.+.021*max(0.,-d-13.)


lens = bd.Lens()


def schiera(name, seed, points, *, w=(1.8,2.7), l=(2.1,2.6), floors=(2,3,3,4), detail=2, s=(.46,.54), arcades=0., gaps=0., shops=0.,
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
             trim=r.choice(('Crema','Bianco','Marmo bianco')),style=r.choice(styles),shutter=r.choice(imposte),
             arcade=max(2,round(w1/.62)) if r.random() < arcades else 0,detail=detail,balcony=r.choice((0,0,1,2)),
             stacks=r.choice((1,1,2,2)),blind=blind,extra=r.choice(('altana','abbaino','abbaino')) if r.random() < extras else None,
             shops=r.random() < shops)
    for start,stop,x,d,k,w1,l1,t in row:
        q = Plot(p,x,d,0.,t,k)
        q.block(0,-l1/2-.17,.015,w1+.02,.34,.05,'Lastre')
        q.block(0,-l1/2-.355,.015,w1+.02,.03,.056,'Granito')
    p.draw(name,0,0,0)
    return row


# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Vescovado')


def vescovado():
    """The bishop's palace. Its back and its court are what shows from here, the front looks at the cathedral."""
    p = city_parts()
    q = Plot(p,*citta(-5.,-16.4),0.,asse)
    w, l, h = 9., 8.4, 1.62
    def dress(k, f, span, y):
        n = round(span/.62)
        for i in range(n):
            u = ((i+.5)/n-.5)*span*.97
            quad(f,u,y-.012,.24,.2,.26,'smoke')
            finestrone(f,u,y,.86,.24,.46,'Marmo bianco',caso.choice(panes),.04,7)
        f.block(0,y,.7,span+.04,.06,.05,'Arenaria chiara')
        f.block(0,y-.02,h-.04,span+.08,.12,.07,'Arenaria chiara')
        if k == 0:
            arch(f,0,y-.016,0.,.62,.66,.31,'Marmo bianco',10)
            arch(f,0,y-.03,0.,.46,.58,.23,'Legno',10)
    corte(q,w,l,2.1,h,'Cotto rosato','Coppo antico',dress,'Arenaria chiara')
    for u,v in ((-3.4,-2.),(3.4,1.2),(1.2,-3.1),(-1.6,3.2)):
        camino(q,u,v,h,h+.66,.16)
    lathe(q,0,0,[(.02,.34),(.24,.34),(.24,.42),(.3,.42)],'Marmo bianco',8)
    p.draw('Vescovado',0,0,0)
    plots.reserve(*citta(-5.,-16.4),9.2,8.6,asse,fixed=True)


vescovado()


def palazzo(name, u, v, w, l, h, wall, roof, shutter, k=1.):
    """A patrician palace with an arcaded court."""
    p = city_parts()
    q = Plot(p,*citta(u,v),0.,asse,k)
    def dress(i, f, span, y):
        n = round(span/.66)
        for j in range(n):
            x = ((j+.5)/n-.5)*span*.97
            finestra(f,x,y,.24*h,.2,.13*h,'Marmo bianco',None,1)
            finestra(f,x,y,.5*h,.24,.22*h,'Marmo bianco',shutter,2)
            finestra(f,x,y,.82*h,.2,.09*h,'Marmo bianco',None,1)
        for z,o in ((.4,.05),(.75,.05),(.97,.12)):
            f.block(0,y-.4*o,z*h,span+o,o+.02,.05,'Arenaria chiara')
        arch(f,0,y-.016,0.,.56,.34*h,.28,'Marmo bianco',10)
        arch(f,0,y-.03,0.,.4,.3*h,.2,'Legno',10)
    corte(q,w,l,1.9,h,wall,roof,dress)
    for x,y in ((-.36*w,-.2*l),(.36*w,.14*l),(.12*w,-.38*l)):
        camino(q,x,y,h,h+.6,.16)
    p.draw(name,0,0,0)
    plots.reserve(*citta(u,v),k*w+.3,k*l+.3,asse,fixed=True)


def santa_lucia():
    """A small baroque church with its front on Strada Cavour."""
    p = city_parts()
    q = Plot(p,*citta(8.,-25.9),0.,asse)
    white = 'Marmo bianco'
    q.block(0,2.9,1.15,2.,5.2,2.7,'Cotto rosato')
    falde(Plot(q,0,2.9),2.,5.2,2.5,.5,'Coppo','Cotto rosato')
    q.block(0,2.9,.5,3.2,4.8,1.6,'Cotto rosato')
    for s in (-1,1):
        side = [(s*1.68,.45,1.3),(s*1.68,5.4,1.3),(s*1.,5.4,1.72),(s*1.,.45,1.72)]
        q.face(side if s > 0 else side[::-1],'Coppo antico')
        for i in range(4):
            finestrone(Plot(q,0,0,0,s*pi/2),s*(1.1+1.2*i),-1.6,.5,.24,.5,'Arenaria chiara','smoke',.04,6)
            finestrone(Plot(q,0,0,0,s*pi/2),s*(1.1+1.2*i),-1.,1.9,.22,.4,'Arenaria chiara','curtain',.04,6)
    f = Plot(q)
    f.block(0,.12,.82,3.3,.4,1.9,'Crema')
    f.block(0,.12,2.4,2.1,.36,1.3,'Crema')
    for z,w in ((1.72,3.44),(1.84,3.5),(3.04,2.26)):
        f.block(0,.06,z,w,.56,.08,white)
    for u in (.42,.92,1.52):
        for s in (-1,1):
            f.block(s*u,-.11,.86,.14,.08,1.64,white)
            if u < 1.2:
                f.block(s*u,-.09,2.44,.12,.08,1.12,white)
    arch(f,0,-.092,.0,.62,1.04,.12,white,8)
    quad(f,0.,-.104,.0,.46,.94,'Legno')
    finestrone(f,0.,-.07,2.,.4,.7,white,'curtain',.06,9)
    for s in (-1,1):
        arch(f,s*1.22,-.09,.62,.26,.62,.13,'Arenaria scura',7)
        figura(Plot(f,s*1.22,-.1,.64),.46,caso,white)
        arch(f,s*.67,-.07,2.06,.2,.5,.1,'Arenaria scura',7)
        scroll = [(1.05,1.88),(1.64,1.88),(1.58,2.06),(1.36,2.16),(1.2,2.46),(1.1,2.66),(1.05,2.66)]
        polygon(f,scroll if s > 0 else [(-u,z) for u,z in scroll[::-1]],-.04,.26,white)
    polygon(f,[(-1.13,3.08),(1.13,3.08),(0.,3.56)],-.14,.42,white)
    polygon(f,[(-.82,3.14),(.82,3.14),(0.,3.45)],-.152,.03,'Crema')
    f.block(0,.04,3.74,.03,.03,.36,'Ferro')
    f.block(0,.04,3.8,.17,.03,.03,'Ferro')
    # The bell tower stands behind, on the southern side.
    t = Plot(q,1.3,4.6)
    t.block(0,0,2.,.8,.8,4.,'Giallo chiaro')
    t.block(0,0,4.04,.94,.94,.08,white)
    for k,g,span,y in lati(t,.8,.8,True):
        finestrone(g,0.,y,3.14,.28,.62,white,'Ombra',.05,7)
        g.block(0,y-.02,2.9,.88,.05,.06,white)
    lathe(t,0,0,[(4.08,.4),(4.3,.38),(4.5,.24),(4.62,.12),(4.95,.02)],'Rame',8,pi/8)
    p.draw('Santa Lucia',0,0,0)
    plots.reserve(*citta(8.,-22.9),3.6,6.4,asse,fixed=True)


santa_lucia()
palazzo('Palazzo • mezzogiorno',18.2,-14.8,7.4,7.2,2.3,'Giallo Parma','Coppo','Persiane verdi')
palazzo('Palazzo • settentrione',-17.4,-7.6,7.6,7.,2.2,'Rosa antico','Coppo antico','Persiane grigie',1.02)


# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Strade e isolati')
corso = [citta(u,-27.4) for u in (-50.,-36.,-24.,-12.,0.,12.,24.)]          # Strada Cavour
via = [citta(u,v) for u,v in ((1.2,-10.),(1.2,-18.),(1.2,-26.4))]            # Strada al Duomo


def corsia(points, half):
    """Keep a street free of houses."""
    for (x,d),(u,v) in zip(points,points[1:]):
        n = round(hypot(u-x,v-d)/1.6)+1
        for i in range(n):
            t = (i+.5)/n
            e = d+(v-d)*t
            plots.reserve(x+(u-x)*t,e,2*half*grande(e),hypot(u-x,v-d)/n+.2,atan2(x-u,v-d),fixed=True)


def sponda(points, side, half):
    """The building line along one side of a street, with the houses on the outer side: -1 left, 1 right."""
    row = []
    for i,(x,d) in enumerate(points):
        (a,b), (c,e) = points[max(0,i-1)], points[min(len(points)-1,i+1)]
        l, k = hypot(c-a,e-b), half*grande(d)*side
        row.append((x+(e-b)/l*k,d-(c-a)/l*k))
    return row if side < 0 else row[::-1]


corsia(corso,.8)
corsia(via,.7)
# The square, wide enough that its floor shows over the roofs in front of it.
for u,v,w,l in ((.9,-5.8,19.6,11.6),):
    plots.reserve(*citta(u,v),w,l,asse,fixed=True)
# The garden of San Paolo at the lower edge.
orto = 3.6,-40.5, 13.,13.
plots.reserve(*orto,asse,fixed=True)

schiera('Piazza Duomo • mezzogiorno',11,[citta(11.2,8.),citta(11.2,-11.6)],floors=(2,2,3),l=(2.,2.2),s=(.44,.5),extras=.1)
schiera('Piazza Duomo • ponente',12,[citta(10.6,-11.8),citta(2.4,-11.8)],floors=(2,2,2),l=(1.9,2.),s=(.42,.46),extras=0.,arcades=.4)
schiera('Piazza Duomo • settentrione',13,[citta(-9.4,-11.4),citta(-9.4,-.6)],floors=(2,2,3),l=(1.9,2.1),s=(.44,.5),extras=.1)
for i,(name,points,half,shops) in enumerate((('Strada al Duomo',via,1.,.8),('Strada Cavour',corso,1.2,.9))):
    for side in (-1,1):
        schiera(f'{name} • {"a" if side < 0 else "b"}',20+2*i+(side > 0),sponda(points,side,half),floors=(3,3,4) if i else (2,3,3),
                arcades=.1,extras=.14,l=(2.1,2.5),w=(1.9,2.9),shops=shops)


def isolati():
    """Blocks of houses round a yard, in rows that grow towards the camera. Returns the middle of every yard."""
    r = Random(1530)
    yards = []
    v, j = 24., 0
    while v > -74.:
        k = grande(citta(0.,v)[1])
        deep, wide = 7.6*k, 9.4*k
        i0 = r.uniform(0.,wide)
        for i in range(-7,8):
            a, b = i*wide+i0-wide/2, v-deep
            x, d = citta(a,b+deep/2)
            if abs(x) > lens.reach(d)+5. or not -54. < d < 17.5:
                continue
            o, cut = .5*k, r.uniform(-.5,.5)*k
            c = [citta(p,q) for p,q in ((a-wide/2+o,b+o+cut),(a+wide/2-o,b+o),(a+wide/2-o,b+deep-o),(a-wide/2+o,b+deep-o+cut))]
            far = d < -33.
            for e in range(4):
                schiera(f'Case • {j}{i+7}{e}',1000+40*j+7*i+e,[c[e],c[(e+1)%4]],floors=(2,3,3,4) if d < -4 else (2,3,3),
                        arcades=.12 if d > -30. else 0.,extras=.2 if d < 0. else .06,detail=1 if far else 2,where=lambda x,d: d < 15.6)
            yards.append((x,d,k))
        v -= deep
        j += 1
    return yards


cortili = isolati()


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


lastrico('Piazza Duomo',citta,-9.2,11.,-11.6,-.1,'Lastre','Granito',1.65)


# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Città')
town = bd.City('Centro storico',602,near=17.4,far=96.,top=.4465,level=0.,turn=-radians(50.),shrink=.42,cell=(7.6,6.2),
               storey=.4,pitch=.31,street=.5,warp=.2,haze=(.03,.42),paint=62.,start=15.9)
for u,v,w,l in ((-.4,9.5,8.2,19.6),(0.,13.4,12.8,4.4),(0.,18.,4.4,6.4)):
    town.reserve(*citta(u,v),w,l,asse)
# The torrent runs away from the viewer on the right, between the quays of the Lungoparma.
letto = [(town.lens.x+u/town.lens.scale(d,town.base(d)),d) for u,d in
         ((13.2,8.),(13.4,17.),(14.4,26.),(15.3,36.),(15.4,46.),(14.6,58.),(13.4,72.),(13.,86.),(13.4,97.))]
riva = lambda d: linea([(q[1],q[0]) for q in letto],d)
fiume, fondo = 3.5, .85
town.river(letto,fiume,drop=fondo,trees=False)


def ponte(name, d, n, turn=.1, width=.95):
    """A street that crosses the torrent on a bridge with n arches."""
    x, k, b = riva(d), town.size(d), city_parts()
    l, w, c, e = fiume/2+.35, width*k, cos(turn), sin(turn)
    for s,reach in ((-1,15.),(1,24.)):
        town.avenue([(x+s*c*l,d+s*e*l),(x+s*c*reach,d+s*e*reach)],width)
    r = .39*2*l/n
    arcata(Plot(b),-l,l,-w/2,-(fondo+.2)*k,.2*k,n,r,-.08*k-r,w,'Arenaria chiara','Arenaria')
    b.block(0,0,.0,2*l,.98*w,.1*k,'Selciato')
    b.block(0,w/2-.04,.12*k,2*l,.08,.18*k,'Arenaria chiara')
    b.block(0,-w/2-.02,.19*k,2*l,.1,.05*k,'Marmo bianco')
    for i in range(1,n):
        u = -l+2*l*i/n
        lathe(b,u,-w/2,[(-(fondo+.2)*k,.5*(l/n-r)+.12),(-.3*k,.5*(l/n-r)+.12),(-.16*k,.02)],'Arenaria',6)
    bd.put(b,name,x,d,town.ground(x,d),turn,haze=town.air(d),paint=d > 62.)


ponte('Ponte di Mezzo',28.5,3)
ponte('Ponte Caprazucca',43.,3,.06)
ponte('Ponte Italia',64.,3,.1)
p = city_parts()
# Up to the first street it covers the ragged edge of the city's floor, further back it lies below it.
steps = [(14.6,0.),(15.8,.02)]+[(d,town.base(d)+(.03 if d < 19. else -.06)) for d in (17.4,18.2,18.9,19.,19.8,20.8,22.,23.4,25.,27.,29.)]
for (a,z),(b,w) in zip(steps,steps[1:]):
    for i,j in (((-40.,-40.),(riva(a)-2.1,riva(b)-2.1)),((riva(a)+2.1,riva(b)+2.1),(40.,40.))) if a > 17. else (((-40.,-40.),(40.,40.)),):
        p.face([(i[0],a,z),(j[0],a,z),(j[1],b,w),(i[1],b,w)],'Selciato')
p.draw('Road bed • mezzogiorno',0,0,0)


def poggiato(parts, x, d, turn, scale=1., **options):
    """Stand a building level with its front. The ground of the kit falls away behind it."""
    a, b, p, q = (f(v[i] for v in parts.vs)*scale for f,i in ((min,0),(min,1),(max,0),(max,1)))
    c, s = cos(turn), sin(turn)
    low = min(town.ground(x+u*c-v*s,d+u*s+v*c) for u in (a,p) for v in (b,q))
    town.put(parts,x,d,turn,scale=scale,sink=low-town.ground(x,d),**options)


def cupola(q, u, v, z, r, drum, *, wall, lead='Piombo', rib='Piombo chiaro', high=1., lantern=.8, sides=24, bays=8, ring=0):
    """A dome on a drum with windows or a ring of columns, ribs, a lantern and a cross."""
    lathe(q,u,v,[(z-.1,1.06*r),(z+.05,1.06*r),(z+.05,r),(z+drum-.08,r),(z+drum-.08,1.05*r),(z+drum-.03,1.09*r),(z+drum,1.09*r)],wall,sides)
    for i in range(bays):
        f = Plot(q,u,v,0.,2*pi*i/bays+pi/bays+pi/2)
        finestrone(f,0.,-r*.995,z+.22*drum,.26*r,.56*drum,glass='smoke',b=.03,n=6)
    for i in range(ring):
        t = 2*pi*i/ring
        q.vertical(u+1.07*r*cos(t),v+1.07*r*sin(t),z+.05,z+drum-.05,.03*r+.01,'Marmo bianco',n=5)
    h, n = r*high, 9
    profile = [(z+drum+h*sin(pi/2*i/n),1.03*r*cos(pi/2*i/n)) for i in range(n)]
    lathe(q,u,v,[*profile,(z+drum+h,.12*r)],lead,sides)
    for i in range(16):
        t = 2*pi*i/16
        pts = [(u+1.012*k*cos(t),v+1.012*k*sin(t),e+.004) for e,k in profile[::2]]
        for s,e in zip(pts,pts[1:]):
            q.tube(s,e,.014+.008*r,rib,n=3)
    t, k = z+drum+h, lantern*r
    lathe(q,u,v,[(t-.04,.26*k),(t+.05*k,.26*k),(t+.05*k,.2*k),(t+.4*k,.2*k),(t+.4*k,.25*k),(t+.46*k,.25*k)],'Marmo bianco',10)
    for i in range(8):
        quad(Plot(q,u,v,0.,2*pi*i/8),0.,-.2*k*.965,t+.1*k,.075*k,.25*k,'smoke')
    lathe(q,u,v,[(t+.46*k,.23*k),(t+.56*k,.2*k),(t+.68*k,.1*k),(t+.76*k,.03*k)],lead,10)
    q.block(u,v,t+.9*k,.012+.012*k,.02,.3*k,'Oro')
    q.block(u,v,t+.95*k,.13*k,.02,.012+.012*k,'Oro')


def vaso(q, u, v, z, h=.3):
    lathe(q,u,v,[(z,.2*h),(z+.12*h,.2*h),(z+.2*h,.1*h),(z+.5*h,.3*h),(z+.66*h,.3*h),(z+.72*h,.14*h),(z+h,.04*h)],'Marmo bianco',6)


def balaustra(f, u, y, z, w, urns=2):
    f.block(u,y,z+.02,w,.07,.04,'Marmo bianco')
    f.block(u,y,z+.17,w,.07,.035,'Marmo bianco')
    n = max(3,round(w/.1))
    for i in range(n+1):
        f.block(u+(i/n-.5)*(w-.03),y,z+.1,.028,.04,.13,'Marmo bianco')
    for i in range(urns):
        vaso(f,u+(i/(urns-1)-.5)*w if urns > 1 else u,y,z+.18,.24)


def steccata():
    """Madonna della Steccata: four equal arms with half domes round a drum with columns. Only bays that can be seen."""
    b = city_parts()
    wall = 'Giallo chiaro'
    b.block(0,0,1.25,2.6,2.6,3.1,wall)
    b.block(0,0,2.74,2.78,2.78,.09,'Marmo bianco')
    for k in range(4):
        f = Plot(b,0,0,0,k*pi/2)
        f.block(0,-1.55,.95,2.1,.7,2.5,wall)
        r, v, top = .98, -1.9, 2.2
        for i in range(8):
            a, e = pi+pi*i/8, pi+pi*(i+1)/8
            f.face([(r*cos(a),v+r*sin(a),-.4),(r*cos(e),v+r*sin(e),-.4),(r*cos(e),v+r*sin(e),top),(r*cos(a),v+r*sin(a),top)],wall)
            f.face([(1.07*r*cos(a),v+1.07*r*sin(a),top),(1.07*r*cos(e),v+1.07*r*sin(e),top),(1.07*r*cos(e),v+1.07*r*sin(e),top+.1),(1.07*r*cos(a),v+1.07*r*sin(a),top+.1)],'Marmo bianco')
            for j in range(5):
                p, q = (pi/2*(j+m)/5 for m in (0,1))
                f.face([(r*1.05*cos(p)*cos(a),v+r*1.05*cos(p)*sin(a),top+.1+.62*sin(p)),(r*1.05*cos(p)*cos(e),v+r*1.05*cos(p)*sin(e),top+.1+.62*sin(p)),
                        (r*1.05*cos(q)*cos(e),v+r*1.05*cos(q)*sin(e),top+.1+.62*sin(q)),(r*1.05*cos(q)*cos(a),v+r*1.05*cos(q)*sin(a),top+.1+.62*sin(q))],'Piombo')
        for i in range(5):
            g = Plot(f,0,v,0,(i-2)*pi/5)
            g.block(0,-r,1.1,.1,.07,2.2,'Marmo bianco') if i%2 else finestrone(g,0,-r*.96,.95,.26,.8,'Marmo bianco','smoke',.05,7)
        f.block(0,-1.55,2.24,2.2,.8,.09,'Marmo bianco')
        rings(f,[[(u,w,z) for u,w in ((-1.05,-1.9),(1.05,-1.9),(1.05,-1.2),(-1.05,-1.2))] for z in (2.28,2.3)],'Piombo')
        balaustra(f,0,-1.32,2.8,2.7,4)
        g = Plot(f,1.72,-1.72,0)                 # a chapel in the corner
        g.block(0,0,.75,1.12,1.12,2.1,wall)
        g.block(0,0,1.82,1.24,1.24,.09,'Marmo bianco')
        for m in (0,1):
            o = Plot(g,0,0,0,m*pi/2)
            finestrone(o,0,-.56,.75,.24,.62,'Marmo bianco','smoke',.05,7)
            for s in (-1,1):
                o.block(s*.47,-.57,.9,.12,.05,1.8,'Marmo bianco')
            balaustra(o,0,-.56,1.87,1.2,2)
        lathe(g,0,0,[(1.87,.5),(2.02,.44),(2.14,.26),(2.2,.04)],'Piombo',10)
    cupola(b,0,0,2.75,1.2,.98,wall=wall,high=.86,lantern=.86,ring=20,bays=10)
    return b


def governatore():
    """The Governor's palace from behind: a long yellow range with the clock tower in its middle."""
    b = city_parts()
    w, l, h = 7.2, 1.9, 2.25
    b.block(0,0,h/2-.3,w,l,h+.6,'Giallo Parma')
    for k,f,span,y in lati(b,w,l,True):
        n = round(span/.56)
        for i in range(n):
            u = ((i+.5)/n-.5)*span*.98
            for z,e in ((.2,.34),(.9,.5),(1.68,.3)):
                finestra(f,u,y,z,.2,e,'Marmo bianco','Persiane grigie' if z > .5 else None,1)
        for z in (.7,1.52):
            f.block(0,y,z,span+.04,.05,.05,'Marmo bianco')
        f.block(0,y-.03,h-.04,span+.1,.14,.08,'Marmo bianco')
    tetto(b,w,l,h,.42,'Coppo')
    q = Plot(b,0,-.1,0)
    q.block(0,0,2.5,1.1,1.1,1.9,'Giallo Parma')
    q.block(0,0,3.44,1.26,1.26,.1,'Marmo bianco')
    q.block(0,0,3.95,.92,.92,.95,'Giallo Parma')
    q.block(0,0,4.42,1.1,1.1,.09,'Marmo bianco')
    for k,f,span,y in lati(q,1.1,1.1,True):
        for s in (-1,1):
            f.block(s*.47,y-.02,2.7,.12,.06,1.5,'Marmo bianco')
            f.block(s*.38,y+.07,3.95,.12,.06,.9,'Marmo bianco')
        for r,o,m in ((.33,.03,'Marmo bianco'),(.27,.05,'opal')):
            polygon(f,[(r*cos(2*pi*i/20),3.02+r*sin(2*pi*i/20)) for i in range(20)],y-o,.05,m)
        f.tube((0,y-.06,3.02),(.0,y-.06,3.2),.015,'Ferro',n=4)
        f.tube((0,y-.06,3.02),(.13,y-.06,2.98),.015,'Ferro',n=4)
        arch(f,0,y+.076,3.6,.36,.66,.18,'Marmo bianco',8)
        arch(f,0,y+.064,3.62,.28,.6,.14,'Ombra',8)
        polygon(f,[(-.5,4.46),(.5,4.46),(.38,4.62),(.18,4.72),(-.18,4.72),(-.38,4.62)],y+.04,.08,'Marmo bianco')
    lathe(q,0,0,[(4.46,.42),(4.62,.4),(4.82,.26),(4.95,.1),(5.1,.05)],'Piombo',8,pi/8)
    # The bells hang in an iron cage.
    for s in (-1,1):
        q.tube((s*.22,0,5.),(0,0,5.5),.02,'Ferro',n=4)
        q.tube((0,s*.22,5.),(0,0,5.5),.02,'Ferro',n=4)
    lathe(q,0,0,[(5.04,.13),(5.1,.1),(5.24,.07),(5.28,.02)],'Oro',7)
    q.block(0,0,5.62,.02,.02,.24,'Ferro')
    return b


def san_giovanni():
    """San Giovanni Evangelista: the white front of 1607, Correggio's dome and the tallest bell tower of the city."""
    b = city_parts()
    white = 'Marmo bianco'
    b.block(0,3.6,1.3,2.5,7.,3.2,'Cotto rosato')
    falde(Plot(b,0,3.7),2.5,6.9,2.9,.7,'Coppo','Cotto rosato')
    b.block(0,3.6,.7,4.,6.8,2.,'Cotto rosato')
    b.block(0,5.3,1.4,4.7,1.9,3.,'Cotto rosato')
    falde(Plot(b,0,5.3,0,pi/2),1.9,4.7,2.9,.55,'Coppo','Cotto rosato')
    for s in (-1,1):
        pts = [(s*2.05,.3,1.7),(s*2.05,7.,1.7),(s*1.25,7.,2.2),(s*1.25,.3,2.2)]
        b.face(pts if s > 0 else pts[::-1],'Coppo')
        for i in range(5):
            finestrone(Plot(b,0,0,0,s*pi/2),s*(1.2+1.2*i),-2.,.7,.24,.6,'Arenaria chiara','smoke',.04,6)
    # The front in two orders.
    f = Plot(b,0,0,0)
    f.block(0,.05,.95,4.1,.5,2.5,white)
    f.block(0,.05,2.95,2.7,.46,1.7,white)
    for z,w in ((2.05,4.3),(2.2,4.4),(3.62,2.9),(3.76,3.)):
        f.block(0,0,z,w,.66,.09,'Arenaria chiara')
    f.block(0,0,.1,4.2,.62,.3,'Arenaria chiara')
    for u in (.45,1.15,1.9):
        for s in (-1,1):
            f.vertical(s*u,-.24,.2,1.98,.085,white,.075,n=8)
            f.block(s*u,-.24,1.96,.2,.2,.09,'Arenaria chiara')
            if u < 1.5:
                f.vertical(s*u,-.22,2.3,3.55,.07,white,.06,n=8)
    for u,w,h in ((0.,.5,1.15),(1.52,.36,.85),(-1.52,.36,.85)):
        arch(f,u,-.212,.16,w+.14,h+.12,.08,'Arenaria',6)
        quad(f,u,-.224,.16,w,h,'Legno')
    for s in (-1,1):
        arch(f,s*.8,-.212,.7,.26,.62,.13,'Arenaria scura',7)
        figura(Plot(f,s*.8,-.22,.72),.46,caso,white)
        arch(f,s*1.52,-.212,1.3,.24,.4,.12,'Arenaria scura',7)
        arch(f,s*.8,-.192,2.5,.26,.66,.13,'Arenaria scura',7)
        figura(Plot(f,s*.8,-.2,2.52),.46,caso,white)
        scroll = [(1.35,2.26),(2.05,2.26),(1.98,2.46),(1.72,2.58),(1.55,2.95),(1.42,3.2),(1.35,3.2)]
        polygon(f,scroll if s > 0 else [(-u,z) for u,z in scroll[::-1]],-.1,.3,white)
        figura(Plot(f,s*1.86,-.05,2.42),.5,caso,white)
    finestrone(f,0,-.19,2.5,.42,.78,'Arenaria chiara','curtain',.07,10)
    # The curved gable.
    polygon(f,[(-1.45,3.8),(1.45,3.8)]+[(1.45*cos(pi*i/12),3.8+.62*sin(pi*i/12)) for i in range(1,12)],-.24,.5,white)
    polygon(f,[(-1.15,3.86),(1.15,3.86)]+[(1.15*cos(pi*i/12),3.86+.42*sin(pi*i/12)) for i in range(1,12)],-.252,.03,'Arenaria chiara')
    f.block(0,-.02,4.6,.035,.035,.44,'Ferro')
    f.block(0,-.02,4.66,.2,.035,.035,'Ferro')
    cupola(b,0,5.3,2.95,1.16,.8,wall='Giallo chiaro',high=.6,lantern=.9,bays=8)
    # The bell tower of 1613 on the southern side.
    q = Plot(b,2.75,.9,0)
    q.block(0,0,2.4,1.1,1.1,5.4,'Giallo Parma')
    for z in (1.7,3.3,5.):
        q.block(0,0,z,1.24,1.24,.09,white)
    q.block(0,0,5.6,.98,.98,1.2,'Giallo Parma')
    q.block(0,0,6.22,1.22,1.22,.1,white)
    for k,g,span,y in lati(q,1.1,1.1,True):
        for s in (-1,1):
            g.block(s*.48,y-.01,2.5,.13,.06,5.,white)
            g.block(s*.42,y+.05,5.62,.12,.06,1.1,white)
        for z in (.6,2.2,3.8):
            finestrone(g,0,y,z,.2,.5,white,'Ombra',.04,6)
        finestrone(g,0,y+.05,5.16,.36,.82,white,'Ombra',.06,8)
        balaustra(g,0,y-.0,6.27,1.16,2)
    lathe(q,0,0,[(6.24,.4),(6.95,.4),(6.95,.47),(7.02,.47)],'Giallo chiaro',8,pi/8)
    for i in range(8):
        quad(Plot(q,0,0,0,i*pi/4),0,-.375,6.42,.14,.38,'Ombra')
    lathe(q,0,0,[(7.02,.45),(7.2,.42),(7.4,.26),(7.5,.12),(7.95,.025)],'Rame',8,pi/8)
    q.block(0,0,8.06,.025,.025,.3,'Oro')
    return b


def campanile_minore(h, w, tip='cono', wall='Cotto', nave=None, roof='Coppo antico'):
    """A square bell tower with an open belfry, beside a church with a nave of the given width, length and height."""
    b = city_parts()
    q = Plot(b)
    q.block(0,0,.36*h,w,w,.72*h,wall)
    for z in (.24,.48,.7):
        q.block(0,0,z*h,1.06*w,1.06*w,.05,'Marmo bianco')
    q.block(0,0,.79*h,.94*w,.94*w,.18*h,wall)
    q.block(0,0,.885*h,1.12*w,1.12*w,.07,'Marmo bianco')
    for k,f,span,y in lati(q,.94*w,.94*w,True):
        finestrone(f,0.,y,.725*h,.34*w,.13*h,'Marmo bianco','Ombra',.03,6)
        quad(f,0.,y-.04*w,.33*h,.12*w,.07*h,'Ombra')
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
        o.block(0,0,e/2-.3,a,l,e+.6,wall if wall != 'Cotto' else 'Crema')
        falde(o,a,l,e,.32*a,roof,'Crema',.08)
        for k,f,span,y in lati(o,a,l,True):
            for i in range(4 if k%2 else 1):
                finestrone(f,(i-1.5)*l/4.4 if k%2 else 0.,y,.5*e,.11*l if k%2 else .3*a,.3*e,'Marmo bianco','curtain',.04,6)
            if k%2 == 0:
                quad(f,0.,y-.014,0.,.24*a,.36*e,'Legno')
    return b


def gradoni(rows, n, wall, roof='Coppo', windows=(.2,.44)):
    """A church in brick tiers. Every tier is (z0, z1, radius, next radius), with a tiled roof up to the next one."""
    b = city_parts()
    for z0,z1,r,k in rows:
        e = pi/n                             # a wall, not a corner, faces the front
        lathe(b,0,0,[(z0,r),(z1-.12,r),(z1-.12,1.05*r),(z1,1.07*r)],wall,n,e-pi/2)
        lathe(b,0,0,[(z1,1.1*r),(z1+.42*(r-k)+.1,k)],roof,n,e-pi/2)
        for i in range(n):
            f = Plot(b,0,0,0,2*pi*i/n)
            y, h = -r*cos(e)*1.004, z1-max(0.,z0)
            for s in (-1,1) if n < 8 else (0,):
                finestrone(f,s*.42*r*sin(e),y,max(0.,z0)+.34*h,windows[0]*r*sin(e)*2,windows[1]*h,'Marmo bianco','Ombra',.03,6)
    z0,z1,r,k = rows[-1]
    top = z1+.42*(r-k)+.1
    lathe(b,0,0,[(top-.05,.8*k),(top+.34,.8*k),(top+.34,1.1*k),(top+.62,.03)],'Marmo bianco',8)
    b.block(0,0,top+.7,.018,.018,.24,'Ferro')
    return b


for name,parts,at,turn,k,haze,flood in (
        ('Madonna della Steccata',steccata(),town.spot(6.15,.4905),asse,.9,.03,.3),
        ('Palazzo del Governatore',governatore(),town.spot(8.42,.4775),asse,.86,.05,.3),
        ('San Giovanni Evangelista',san_giovanni(),town.spot(-6.5,.4605),asse,.76,.07,.34),
        ('San Sepolcro',campanile_minore(4.6,.78,'cupola','Cotto',(1.8,3.8,1.7)),town.spot(-10.5,.4705),asse,.96,.08,.26),
        ('Santissima Annunziata',gradoni([(-.6,1.3,1.9,1.36),(1.4,2.9,1.32,.3)],10,'Cotto rosato','Coppo',(.3,.4)),town.spot(20.9,.469),asse,1.05,.09,.26),
        ('Santa Maria del Quartiere',gradoni([(-.6,1.15,1.75,1.18),(1.3,2.1,1.14,.74),(2.2,2.9,.7,.2)],6,'Cotto','Coppo antico'),town.spot(18.9,.459),asse,1.05,.16,.26),
        ('Sant’Antonio Abate',campanile_minore(4.2,.74,'cupola','Giallo chiaro',(1.8,3.4,1.7)),town.spot(-19.6,.478),asse,1.,.06,.22)):
    poggiato(parts,*at,turn,k,name=name,haze=haze,flood=flood)


def quartiere(x, d):
    r = town.rng.random()
    if d < 46:
        return 'old' if r < .5 else 'quarter' if r < .93 else 'park'
    if d < 70:
        return 'quarter' if r < .5 else 'old' if r < .6 else 'park' if r < .7 else 'villas'
    return 'villas' if r < .5 else 'estate' if r < .64 else 'industry' if r < .74 else 'park'


town.fill(quartiere,walls=('f3d892','e8c274','f4e2b4','e0ae68','d99c7c','f3ead8','e6bfa4'),
          roofs=('b86d48','a45d3f','c37f57','8e5239'),roof=('hip','gable','hip'),old=('gable','hip','gabled'),rise=.18,
          lamps=0,glow=1.2,lit=.34,cypress=.16,pines=.04,slabs=(4,5,6,7),apron=.5)
town.stats()


# ---------------------------------------------------------------------------------------------------------------------
group('17  •  Campagna e Appennino')
bd.air(day='98b8dc',evening='a99cc6')


def caseificio(w, sheds=2):
    """A dairy for parmesan: long pale halls with low roofs, and a silo."""
    b = city_parts()
    for i in range(sheds):
        o = Plot(b,0,1.5*i,0)
        o.block(0,0,.2,w*(1-.12*i),1.1,.8,'f3eadb')
        for s in (-1,1):
            side = [(-w*(1-.12*i)/2-.06,s*.62,.58),(w*(1-.12*i)/2+.06,s*.62,.58),(w*(1-.12*i)/2+.06,0.,.86),(-w*(1-.12*i)/2-.06,0.,.86)]
            o.face(side if s < 0 else side[::-1],'a8654a')
        for j in range(round(w/.42)):
            quad(o,(j-(round(w/.42)-1)/2)*.4*(1-.12*i),-.556,.3,.2,.14,'5d6b76')
    b.vertical(w/2+.4,.2,-.2,1.15,.2,'d9dde0',n=10)
    return b


land = bd.plain('Campagna',31,near=94.,far=138.,level=town.base(94.)-.05,top=.4365,haze=(.26,.44),paint=60.,fill=False)
for u,top,w,sheds,turn in ((-17.8,.4432,5.4,2,.24),(-12.,.441,4.6,1,-.2),(10.6,.4432,5.2,2,.2),(16.4,.4412,4.6,1,-.16),(21.,.4425,5.4,2,.22),(-21.6,.4402,4.,1,.1)):
    land.put(caseificio(w,sheds),*land.spot(u,top),turn,haze=.24)
land.river([(land.lens.x+u/land.lens.scale(d,land.base(d)),d) for u,d in ((13.3,92.),(13.6,102.),(12.9,114.),(13.3,126.),(12.9,139.))],2.8,drop=.3,trees=False)
land.fill(kinds=land.farmland,paving='93905a',lamps=0,glow=.12,roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e'))
# The Apennines in four planes. From left to right Cimone, Cusna, Succiso and the peaks above the Cisa pass.
bd.mountains('Crinale',[(-40,1.),(-28,1.3),(-22.4,1.6),(-19.4,2.3),(-17.6,2.),(-15.6,2.5),(-13.,1.9),(-10.5,1.6),(-7.4,1.4),(-4.4,1.7),(-1.6,2.),(.6,2.35),(2.2,2.05),
    (4.2,1.7),(7.4,1.4),(9.2,1.75),(10.8,2.05),(12.6,2.7),(13.8,2.45),(15.2,3.05),(16.8,2.5),(18.4,2.85),(19.8,3.1),(21.6,2.5),(24.5,1.9),(40,1.2)],
    d=216.,foot=.4335,haze=.46,sky=.2,snow=2.5,rock=('7c87ab','5c688f'),cover=('566c92','6a80a2'),treeline=.5,seed=5,rugged=.7)
bd.mountains('Monti Parmensi',[(-40,.9),(-26,1.2),(-21,1.45),(-17.,1.05),(-13.4,1.35),(-9.,1.),(-5.6,1.15),(-1.8,1.35),(1.6,1.1),(5.,1.1),(8.,.9),(10.6,1.2),(13.8,1.65),
    (16.8,1.25),(20.2,1.65),(24,1.2),(40,.8)],d=192.,foot=.4345,haze=.34,sky=.14,rock=('76829a','627089'),cover=('4a6a76','5f8080'),rugged=.5,treeline=1.2,seed=8)
bd.hills('Val Parma',[(-40,.5),(-24,.75),(-19,.95),(-14.5,.6),(-10,.8),(-6,.55),(-1,.75),(3.,.6),(6.,.7),(9.2,.5),(13.6,.9),(16.6,.6),(20.,.95),(24,.7),(40,.5)],
    d=172.,foot=.4355,haze=.22,woods=('43654d','688a5c'),seed=12)
colli = bd.hills('Colli di Langhirano',[(-40,.35),(-24,.5),(-17,.35),(-9,.5),(-4,.35),(1.,.45),(5.,.5),(8.4,.3),(10.1,.4),(10.9,1.12),(12.3,1.2),(13.3,.5),(15.,.35),(19.,.65),(22.,.4),(40,.3)],
    d=154.,foot=.437,haze=.12,woods=('587a42','8c9f58'),seed=9,lights=50)


def vigna(b, u0, u1, t0, t1, lean=0.):
    """Rows of vines that run down a slope, two columns of the hill's own net to a row."""
    n, m = round((u1-u0)/.17), max(1,round((t1-t0)*colli.rows))
    for i in range(n):
        for j in range(m):
            q = []
            for a,t in ((0,j),(1,j),(1,j+1),(0,j+1)):
                x, d, z = colli.slope(u0+(i+a)*.17+lean*t/m,t0+(t1-t0)*t/m)
                q.append((x,d-.3,z+.06))
            b.face(q[::-1],('a9ab5c','66823f')[i%2])


b = city_parts()
for row in ((-21.4,-19.2,.2,.7,.2),(-18.4,-16.6,.3,.8,-.2),(8.6,9.9,.25,.8,.2),(10.1,11.2,.45,.86,-.25),(12.6,14.,.3,.8,.3),(17.6,19.6,.2,.7,-.2),(20.2,21.8,.25,.75,.2),(5.2,7.,.2,.7,.1)):
    vigna(b,*row)
bd.put(b,'Vigneti',0,0,0,haze=.12,paint=True)


def torrechiara():
    """The castle of Torrechiara: a high keep between four towers with overhanging tops, inside two lower walls."""
    b = city_parts()
    brick, dark, tile, gap = 'c99a6e', 'b08259', '9c5b41', '4b3a34'
    def walls(w, l, z0, z1, y=0., t=.16):
        for k,f,span,o in lati(Plot(b,0,y),w,l,True):
            f.block(0,o+t/2,(z0+z1)/2,span,t,z1-z0,dark)
            for i in range(round(span/.2)):
                f.block((i+.5-round(span/.2)/2)*.2,o+t/2,z1+.05,.11,t,.1,dark)
    walls(4.5,2.9,-1.2,.34)
    walls(3.8,2.4,-.6,.68)
    b.block(0,0,.6,2.5,1.5,2.,brick)
    for k,f,span,o in lati(Plot(b),2.5,1.5,True):
        for i in range(round(span/.34)):
            quad(f,(i+.5-round(span/.34)/2)*.34,o-.01,1.05,.11,.2,gap)
    falde(Plot(b,0,0),2.6,1.6,1.6,.3,tile,brick)
    for i,j,h in ((-1,-1,2.5),(1,-1,2.15),(1,1,2.3),(-1,1,2.1)):
        q = Plot(b,i*1.28,j*.78)
        q.block(0,0,h/2-.5,.66,.66,h+1.,brick)
        q.block(0,0,h+.12,.84,.84,.36,brick)
        q.block(0,0,h-.09,.88,.88,.07,dark)
        for k,f,span,o in lati(q,.84,.84,True):
            for c in (-.25,0.,.25):
                quad(f,c,o-.01,h+.06,.12,.17,gap)
            quad(f,0.,o+.08,.55*h,.13,.2,gap)
        lathe(q,0,0,[(h+.3,.66),(h+.66,.03)],tile,4,pi/4)
    return b


x, d, z = colli.crest(11.6)
bd.put(torrechiara(),'Torrechiara',x,d,z-.1,-.32,haze=.1,paint=True,flood=.24,scale=.86)
b = city_parts()                             # the village at its foot
for u,t,w,m in ((9.9,.42,.8,'ead3a8'),(10.2,.55,.7,'e3bb8c'),(10.7,.62,.8,'e6d2ae'),(12.7,.4,.7,'e8c997'),(13.,.5,.8,'e3bb8c'),(12.5,.6,.7,'ead3a8'),(11.6,.66,.7,'e0b184')):
    x, d, z = colli.slope(u,t)
    b.block(x,d-.3,z+.2,w,.5,1.,m)
    falde(Plot(b,x,d-.3,z,pi/2),.5,w,.7,.14,'9c5b41',m,.05,'9c5b41')
bd.put(b,'Borgo di Torrechiara',0,0,0,haze=.12,paint=True)


# ---------------------------------------------------------------------------------------------------------------------
group('18  •  Giardino di San Paolo')
prati = city_parts()      # lawns in yards and gardens
verdi = []                # trees of the gardens: x, d, height, kind
r = Random(1524)
passo = 1.5               # the garden is close to the camera and grows like the houses beside it


def giardino(u, v):
    a, b = passo*u, passo*v
    return orto[0]+cos(asse)*a-sin(asse)*b, orto[1]+sin(asse)*a+cos(asse)*b


def aiuola(points, z=.03, m='Orto'):
    prati.face([(x,d,z) for x,d in points],m)


p = city_parts()
q = Plot(p,orto[0],orto[1],0.,asse,passo)
q.face([(-4.3,-4.3,.02),(4.3,-4.3,.02),(4.3,4.3,.02),(-4.3,4.3,.02)],'Ghiaia')
for i in (-1,1):
    for j in (-1,1):
        # Four lawns with a rounded inner corner round the basin.
        curve = [(1.45*cos(t),1.45*sin(t)) for t in [.34+(pi/2-.68)*n/6 for n in range(7)]]
        ring = [(.48,3.95),*[(u,v) for u,v in curve[::-1]],(3.95,.48),(3.95,3.95)]
        ring = [(i*u,j*v) for u,v in ring]
        aiuola([giardino(*c) for c in (ring if i*j > 0 else ring[::-1])],.05,'Prato inglese')
        for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
            q.tube((a,b,.05),(c,e,.05),.022,'Granito',n=4)
        q.block(i*2.4,j*.62,.1,1.5,.16,.12,'Orto')
lathe(q,0,0,[(.0,.72),(.16,.72),(.16,.62),(.1,.62)],'Granito',24)
lathe(q,0,0,[(.08,.6),(.13,.6)],'Acqua',24)
lathe(q,0,0,[(.1,.14),(.34,.09),(.38,.26),(.44,.28),(.47,.05)],'Marmo bianco',12)
for k,f,span,y in lati(q,8.8,8.8,True):
    for s in (-1,1):
        f.block(s*2.45,y,.2,3.9,.1,.44,'Cotto rosato')
        f.block(s*2.45,y,.44,3.96,.16,.05,'Marmo bianco')
        f.block(s*.56,y,.34,.2,.2,.72,'Cotto rosato')
        lathe(f,s*.56,y,[(.7,.13),(.74,.13),(.78,.05),(.86,.08),(.94,.02)],'Marmo bianco',8)
for a in range(8):
    t = a*pi/4+pi/8
    o = Plot(q,1.12*cos(t),1.12*sin(t),0.,t-pi/2)
    o.block(0,0,.1,.34,.1,.03,'Legno')
    o.block(0,.05,.17,.34,.02,.1,'Legno')
p.draw('Giardino di San Paolo',0,0,0)
for u,v,h,kind in ((-3.2,2.9,2.5,'albero'),(-1.5,3.1,2.1,'magnolia'),(1.7,3.2,2.3,'albero'),(3.3,2.6,2.7,'albero'),(3.1,-1.5,2.7,'magnolia'),(2.,-3.,2.9,'albero'),
                   (-2.2,-2.3,2.7,'albero'),(-3.5,-.9,2.4,'magnolia'),(3.6,1.1,2.1,'cipresso'),(-3.7,1.2,2.1,'cipresso'),(.8,-3.7,2.6,'albero'),(-.9,-3.6,2.2,'magnolia')):
    verdi.append((*giardino(u,v),passo*h,kind))


# ---------------------------------------------------------------------------------------------------------------------
group('19  •  Cortili e alberi')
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
                verdi.append((e,g,k*r.uniform(1.3,2.),r.choice(('albero',)*5+('cipresso','magnolia'))))
                plots.reserve(e,g,.7*k,.7*k)
                break
# Where the houses leave a gap, a tree stands in its own bed.
for _ in range(9000):
    d = r.uniform(-50.,13.)
    x, k = r.uniform(-1.,1.)*(lens.reach(d)+1.2), grande(d)
    if len(verdi) > 116:
        break
    if plots.fits(x,d,1.25*k,1.25*k,asse):
        plots.reserve(x,d,1.05*k,1.05*k,asse)
        aiuola([(x+cos(asse)*u-sin(asse)*v,d+sin(asse)*u+cos(asse)*v) for u,v in ((-.5*k,-.5*k),(.5*k,-.5*k),(.5*k,.5*k),(-.5*k,.5*k))],.03,r.choice(('Orto','Prato inglese')))
        verdi.append((x,d,k*r.uniform(1.3,1.9),r.choice(('albero',)*7+('cipresso','magnolia'))))
print('ALBERI',len(verdi),flush=True)


crowns = Batch([foliage('Foglia '+h,h) for h in
                ('2c4a2b','3f6331','567f3a','75983f','96ab4a','24382b','33502f','436238','23452f','2f5a3a','4a7a4a','6b9455')])
twigs, bosco = city_parts(), Random(45)
tiglio, scuro, magnolia = (0,1,2,3,4), (5,6,7,6), (8,9,1,9)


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
    span.finish()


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
        albero(x,d,0.,h,r.uniform(.94,1.12),tiglio,*((26,12,.74) if h > 3.2 else (20,10,.8) if d < -14. else (15,9,.86)))
    elif kind == 'magnolia':
        albero(x,d,0.,h*.9,.8,magnolia,22,11,.76)
    else:
        cipresso(x,d,0.,h*1.25)
    if i%24 == 23:
        raccogli()
raccogli()

# Geraniums on the balconies, roses in the beds of the garden.
fiori = Batch([foliage('Geranio '+h,h) for h in ('3f6a35','5a8544','c8402f','e0604a','d9477a')])
for f,u,y,z,w in fioriere:
    a, b = xyz(*f.point(u-w/2,y,z)), xyz(*f.point(u+w/2,y,z))
    for j in range(16):
        c = a.lerp(b,(j+.5)/16)+up*.03*bosco.uniform(-1.,1.4)
        q = 2.4*j
        o, e = xyz(cos(q),sin(q),0)*.045, up*.05
        s = xyz(-sin(q),cos(q),0)*.02
        fiori.face([c,c+o-s+e*.4,c+o*1.5+e*.2,c+o+s+e*.4],j%2)
        if j%2:
            c = c+up*.045+o*.5
            fiori.face([c-s,c-o*.4+e*.5,c+s,c+o*.4+e*.3],2+(j//2)%2 if j%5 else 4)
for i in (-1,1):
    for j in (-1,1):
        for n in range(150):
            c = xyz(*giardino(i*2.4+bosco.uniform(-.74,.74),j*.62+bosco.uniform(-.08,.08)),.24+bosco.uniform(0.,.12))
            q = 2.4*n
            o, e = xyz(cos(q),sin(q),0)*.08, up*.07
            s = xyz(-sin(q),cos(q),0)*.035
            fiori.face([c,c+o-s+e*.4,c+o*1.5+e*.2,c+o+s+e*.4],n%2 if n%3 else 2+n%4%3)
fiori.flush('Terrace flowers')
prati.draw('Field • giardini',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Vita in piazza')


def ombrellone(p, x, d, r, tela, h=.52, turn=0.):
    """A square umbrella with a valance."""
    q = Plot(p,x,d,0.,turn)
    q.vertical(0,0,0.,h+.2,.014,'Legno',n=5)
    ring = [(-r,-r),(r,-r),(r,r),(-r,r)]
    for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
        q.face([(a,b,h),(c,e,h),(0.,0.,h+.24)],tela)
        q.face([(a,b,h-.06),(c,e,h-.06),(c,e,h),(a,b,h)],tela)
        q.face([(c,e,h),(a,b,h),(0.,0.,h+.22)],'Tela')


def tavolini(p, x, d, k, turn, tela):
    """A cafe table with two chairs under a parasol."""
    ombrellone(p,x,d,.34*k,tela,.5*k,turn)
    q = Plot(p,x,d,0.,turn,k)
    lathe(q,0,0,[(.17,.12),(.185,.12)],'Marmo bianco',8)
    for s in (-1,1):
        q.block(s*.2,0,.09,.09,.09,.018,'Legno')
        q.block(s*.24,0,.15,.016,.09,.12,'Legno')


def bicicletta(p, x, d, turn, k, tone):
    """A parked bicycle, two metres in five."""
    q = Plot(p,x,d,.02,turn,k)
    for u in (-.115,.115):
        ring = [(u+.075*cos(pi*i/5),0.,.08+.075*sin(pi*i/5)) for i in range(10)]
        for a,b in zip(ring,ring[1:]+ring[:1]):
            q.tube(a,b,.007,'Ferro',n=3)
    for a,b in (((-.115,0,.08),(-.02,0,.08)),((-.02,0,.08),(.075,0,.18)),((-.05,0,.19),(.075,0,.19)),((-.02,0,.08),(-.055,0,.21)),((-.115,0,.08),(-.05,0,.18)),((.115,0,.08),(.07,0,.235))):
        q.tube(a,b,.0085,tone,n=3)
    q.block(-.058,0,.22,.06,.03,.016,'Legno')
    q.block(.07,0,.24,.014,.11,.012,'Ferro')


p = city_parts()
tende = ('Tela','Tela','Tela ocra','Tela','Tela rossa')
for i in range(6):
    tavolini(p,*citta(3.6+1.1*i,-10.5),1.,asse,'Tela')
for i in range(4):
    tavolini(p,*citta(9.9,-10.2+1.1*i),1.,asse,'Tela ocra')
p.draw('Tavolini',0,0,0)
p = city_parts()
for i in range(9):
    bicicletta(p,*citta(-7.4+.24*i,-.75),asse+pi/2+.12*sin(5*i),1.15,('b8473d','35506e','6f8f8a','d9a441','e9dcc4')[i%5])
for i in range(7):
    bicicletta(p,*citta(11.6-1.3,-3.6-.24*i),asse+.1*sin(4*i),1.15,('6f8f8a','b8473d','e9dcc4','35506e')[i%4])
p.draw('Biciclette',0,0,0)

panni = ('b8473d','e9dcc4','35506e','d9a441','6f8f6a','f2efe8','8d5a78','4a4f57','c77f5b','7fb0c4')
gente = Random(59)


def folla(name, at, box, n, seed, size=.27, keep=lambda u,v: True):
    """People on a square, in twos and threes."""
    folk = []
    while len(folk) < n:
        u, v = gente.uniform(*box[0]), gente.uniform(*box[1])
        if keep(u,v):
            x, d = at(u,v)
            folk.append((x,d,.03,gente.choice((1,2,2,3))))
    strollers('Gente • '+name,seed,folk,panni,size)


def libero(u, v):
    """Clear of the baptistery, the porch and the cafe tables."""
    return hypot(u-fonte[0],v-fonte[1]) > 3.7 and not (abs(u) < 1. and v > -1.3) and not (u > 3. and v < -9.8)


folla('Piazza Duomo',citta,((-8.8,10.6),(-11.,-.5)),74,61,keep=libero)
folla('San Paolo',giardino,((-3.9,3.9),(-3.9,3.9)),20,62,.4,keep=lambda u,v: (abs(u) < .4 or abs(v) < .4) and hypot(u,v) > .85)
folk = []
for i in range(46):
    u = -44.+1.5*i
    x, d = citta(u,-27.4+gente.uniform(-.55,.55)*grande(citta(u,-27.4)[1]))
    if abs(x) < 24. and gente.random() < .85:
        folk.append((x,d,0.,gente.choice((1,2,2,3))))
for v in (-12.,-13.6,-15.,-17.,-18.8,-20.6,-22.4,-24.):
    folk.append((*citta(1.2+gente.uniform(-.4,.4),v),0.,gente.choice((1,2,2))))
strollers('Gente • vie',64,folk,panni,.31)


# ---------------------------------------------------------------------------------------------------------------------
group('21  •  Luci')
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
for u,v,w in ((-8.,-9.,0.),(-8.,-5.,26.),(-8.2,-1.2,0.),(-4.4,-8.8,26.),(-3.,-1.6,0.),(-1.2,-9.4,0.),(2.2,-6.4,28.),(3.,-1.4,0.),(3.6,-9.4,0.),(6.6,-8.4,26.),
              (10.4,-6.6,0.),(4.2,-4.2,0.)):
    lampione(p,*citta(u,v),1.1,w,2,asse)
for i in range(16):
    u = -43.+3.9*i
    x, d = citta(u,-27.4+(.66 if i%2 else -.66)*grande(citta(u,-27.4)[1]))
    if abs(x) < lens.reach(d) and d > -50.:
        lampione(p,x,d,1.05*grande(d),32. if i%2 else 0.)
for v,w in ((-13.,0.),(-16.4,30.),(-20.,0.),(-23.4,30.)):
    lampione(p,*citta(.6,v),1.05*grande(citta(.6,v)[1]),w)
for u,v,w in ((-1.,-1.,34.),(1.,1.,0.),(3.,0.35,34.),(-3.,-.35,0.),(-.35,3.,34.),(.35,-3.,0.)):
    lampione(p,*giardino(u,v),1.6,w)
n = 0
for x,d,k in cortili:
    if -46. < d < 12. and abs(x) < 21. and plots.fits(x,d,.3,.3):
        lampione(p,x,d,1.05*k,30. if n < 22 else 0.)
        n += 1
# A lamp at the crossings between the blocks.
n = 0
for x,d,k in sorted(cortili,key=lambda q: -q[0]):
    x, d = x+k*(4.7*cos(asse)-3.8*sin(asse)), d+k*(4.7*sin(asse)+3.8*cos(asse))
    if -47. < d < 9. and abs(x) < lens.reach(d) and plots.fits(x,d,.26,.26):
        lampione(p,x,d,1.05*k,32. if n < 18 else 0.)
        n += 1
p.draw('Lampioni',0,0,0)
for at,watts,size in lumi:
    lamp('Parma • lampione',xyz(*at),watts,size,'ffc47c')


def illumina(name, q, spots, tint='ffcf98', size=.4):
    """Floodlights in the frame of a building: from (u, v, w) to (u, v, w) with their power."""
    for a,b,power in spots:
        lamp(name+' • proiettore',xyz(*q.point(*a)),power,size,tint,xyz(*q.point(*b)))


illumina('Battistero',fonte_q,[((-1.4,-6.2,.2),(-.4,-2.6,3.6),76.),((-6.2,-1.4,.2),(-2.6,-.4,3.6),60.),((-5.2,-5.2,.2),(-1.9,-1.9,3.8),70.)],'ffd2ac')
illumina('Duomo',duomo_q,[((-2.4,-3.8,.2),(-1.4,0.,3.2),52.),((2.2,-3.8,.2),(1.4,0.,3.2),52.),((-4.4,13.4,5.4),(-1.4,13.4,7.),26.),((0.,8.6,6.6),(0.,12.,7.4),16.)])
lamp('Santa Lucia • proiettore',xyz(*citta(7.2,-28.1),.3),34.,.4,'ffcf98',xyz(*citta(8.,-26.),2.2))
illumina('Campanile',torre_q,[((-1.2,-3.6,5.),(0.,-.9,8.2),38.),((-3.4,-.6,6.),(-.9,0.,8.2),26.),((-.4,-1.9,9.4),(0.,0.,11.),12.)])
