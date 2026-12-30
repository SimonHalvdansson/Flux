"""Padua. The canal and the statues of Prato della Valle, below Santa Giustina and the basilica of Saint Anthony.

The view looks north-east, bearing 52 degrees, across the island named after Andrea Memmo. The camera's x and d of
a place are .616 E - .788 N and .788 E + .616 N, in metres from the fountain in the middle. Corso Vittorio
Emanuele II comes in from the lower right, via Umberto I leaves on the left.

Santa Giustina belongs further to the right, and stands nearer the axis so that a phone shows it next to the square.
The Palazzo della Ragione and the observatory lie outside the frame on the left and are moved in to its edge.
The basilica of Saint Anthony is close to its true bearing, and the botanical garden lies between the two churches.
The cattle market with its gate, the streets and gardens in front of the square and the stalls are drawn from memory.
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
from civic import arch, lathe, polygon, rings, strollers
from hillside import TreeSpan, color, foliage

plots = Plots()
caso = Random(558)

for name,tone,shade in (
        ('Intonaco crema','f4e4c3','d9c196'), ('Intonaco ocra','e8ba74','c8934e'), ('Intonaco giallo','f1d28e','d3a962'),
        ('Intonaco rosa','e7b29b','c88c75'), ('Intonaco mattone','d08a68','aa674b'), ('Intonaco bianco','f7f0e3','dccfba'),
        ('Intonaco grigio','dad1c4','b7ab9b'), ('Intonaco salvia','ccd0b2','a4aa89'), ('Intonaco arancio','eaac78','c88553'),
        ('Trachite','a1988f','7c736c'), ('Trachite chiara','b9ad9f','978a7d'), ('Selciato','ab9e8e','87796b'),
        ('Asfalto','86807b','6b6561'), ('Piazza','a2978a','82776b'), ('Ghiaia','d2c0a2','ae9a7c'), ('Prato inglese','8ba64f','5f7f3a'),
        ('Orto','7d9150','596c3a')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Pietra tenera','f1e9d9','cfc2aa'), ('Istria','f5f0e6','d6cdbe'), ('Pietra antica','ddd3c0','b3a68f')):
    surface(name,tone,.7,texture=(shade,(2.6,2.8,3.1),.015))
for name,tone,shade in (('Cotto','b27654','86503a'), ('Cotto scuro','9a6145','744330'), ('Cotto rosato','c39272','9c694f')):
    city_bond(surface(name,tone,.78,texture=(shade,(1.4,1.5,2.),.018)),course=.075)
for name,tone,shade in (('Coppo','c67f52','965a38'), ('Coppo nuovo','d38f5e','a86741'), ('Coppo antico','ae7350','7a4c33'),
                        ('Coppo chiaro','cfa074','a2774f'), ('Coppo bruno','99664c','6c4532')):
    city_pantiles(name,tone,shade)
surface('Piombo','9fabb8',.44,.32,('77838f',(3.1,3.3,1.2),.01))
surface('Piombo chiaro','b9c3cc',.42,.3,('929da8',(3.1,3.3,1.2),.01))
surface('Ferro','353a3c',.45,.35)
surface('Legno','7b5438',.6,texture=('523624',(4.,4.,.6),.012))
surface('Portico buio','5b4538',.8)
surface('Persiane verdi','55745a',.62)
surface('Persiane brune','80503a',.62)
surface('Persiane grigie','8f9a94',.62)
surface('Tela','fbf5e6',.7)
surface('Tela verde','6f9a78',.7)
surface('Tela rossa','c9573f',.7)
surface('Tela ocra','edb95c',.7)
surface('Tela celeste','7fb0c4',.7)
surface('Globo','ffe6b0',.3,glow=5.4)
surface('Oro','edbd5a',.3,.65)
intonaci = ('Intonaco crema','Intonaco ocra','Intonaco giallo','Intonaco rosa','Intonaco mattone','Intonaco bianco',
            'Intonaco grigio','Intonaco salvia','Intonaco arancio','Intonaco crema','Intonaco giallo')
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


# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Isola Memmia')
heart = -.6, 3.              # the fountain
bearing = atan2(-.682,.731)   # of the long axis, which runs almost north and south
outer, inner, water_level = (10.2,6.6), (8.5,4.9), -.24
turns = [2*pi*i/128 for i in range(129)]


def ovale(t, a, b, z=None):
    """A point on an oval around the fountain. The first quarter starts at the southern bridge."""
    u, v = a*cos(t), b*sin(t)
    x, d = heart[0]+u*cos(bearing)-v*sin(bearing), heart[1]+u*sin(bearing)+v*cos(bearing)
    return (x,d) if z is None else (x,d,z)


def anello(p, lo, hi, z, m, sub=1):
    """Level paving between two ovals."""
    for a,b in zip(turns,turns[1:]):
        for k in range(sub):
            r = [(lo[0]+(hi[0]-lo[0])*t/sub,lo[1]+(hi[1]-lo[1])*t/sub) for t in (k,k+1)]
            p.face([ovale(a,*r[0],z),ovale(a,*r[1],z),ovale(b,*r[1],z),ovale(b,*r[0],z)],m)


def sponda(p, at, z0, z1, m, inward=False):
    """A wall along an oval. It looks outwards, or towards the fountain."""
    for a,b in zip(turns,turns[1:]):
        if inward:
            a, b = b, a
        p.face([ovale(a,*at,z0),ovale(b,*at,z0),ovale(b,*at,z1),ovale(a,*at,z1)],m)


def wider(at, w):
    return at[0]+w, at[1]+w


nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .02
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .1
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2b6152'), color('78a98a')


def onda(i, j):
    x, d = ovale(2*pi*i/300,inner[0]-.1+j*.19,inner[1]-.1+j*.19)
    h = .008*cos(2.9*x-1.7*d+sin(.9*x+.5*d))+.005*sin(5.1*x+3.3*d)
    return xyz(x,d,water_level+h)


grid_mesh('Canale',300,10,onda,'Fjord')
p = city_parts()
sponda(p,inner,water_level-.3,.07,'Pietra antica')
sponda(p,outer,water_level-.3,.07,'Pietra antica',True)
for lo,hi in ((wider(inner,-.3),inner),(outer,wider(outer,.3))):
    anello(p,lo,hi,.07,'Istria')
sponda(p,wider(inner,-.3),0.,.07,'Istria',True)
sponda(p,wider(outer,.3),0.,.07,'Istria')
p.draw('Canale • sponde',0,0,0)

# The ground outside the canal is one piece with an oval hole, out to the first row of the painted plan.
edge = (-52.,-66.), (52.,15.2)


def limite(t):
    """Where the ray from the fountain leaves the ground."""
    c, s = ovale(t,1.,1.)
    c, s = c-heart[0], s-heart[1]
    n = hypot(c,s)
    k = min((edge[c > 0][0]-heart[0])/c if abs(c) > 1e-6 else 1e9,(edge[s > 0][1]-heart[1])/s if abs(s) > 1e-6 else 1e9)
    return heart[0]+c*k, heart[1]+s*k


def verso(x, d):
    """The turn of the ray through a point, on the circle that limite uses."""
    return (atan2(d-heart[1],x-heart[0])-bearing)%(2*pi)


p = city_parts()
corners = [verso(x,d) for x in (edge[0][0],edge[1][0]) for d in (edge[0][1],edge[1][1])]
rays = sorted(set(turns[:-1]+corners))
for a,b in zip(rays,rays[1:]+[rays[0]+2*pi]):
    # Points of the oval that lie on the same rays.
    rim = []
    for t in (a,b):
        k = 1/hypot(cos(t)/(outer[0]+.25),sin(t)/(outer[1]+.25))
        rim.append((heart[0]+k*(cos(t)*cos(bearing)-sin(t)*sin(bearing)),heart[1]+k*(cos(t)*sin(bearing)+sin(t)*cos(bearing))))
    p.face([(*rim[0],0.),(*limite(a),0.),(*limite(b),0.),(*rim[1],0.)],'Piazza')
p.draw('Road bed',0,0,0)
p = city_parts()
anello(p,wider(outer,.25),wider(outer,1.35),.014,'Trachite chiara',2)
anello(p,wider(outer,1.35),wider(outer,1.5),.018,'Istria')
anello(p,wider(outer,1.5),wider(outer,2.8),.01,'Asfalto',2)
anello(p,wider(outer,2.8),wider(outer,2.9),.016,'Istria')
p.draw('Open forum',0,0,0)
p = city_parts()
anello(p,(7.1,3.5),wider(inner,-.25),.02,'Ghiaia',2)
p.draw('Gravel • viale',0,0,0)
p = city_parts()
for a,b in zip(turns,turns[1:]):
    for k in range(4):
        r = [(7.1*t/4,3.5*t/4) for t in (k,k+1)]
        pts = [ovale(a,*r[0],.05),ovale(a,*r[1],.05),ovale(b,*r[1],.05),ovale(b,*r[0],.05)]
        p.face(pts[1:] if k == 0 else pts,'Prato inglese')
sponda(p,(7.1,3.5),0.,.05,'Prato inglese')
p.draw('Field • Isola Memmia',0,0,0)
p = city_parts()
m = Plot(p,*heart,0.,bearing)
for w,l,turn in ((14.,.95,0.),(.95,6.9,0.)):
    f = Plot(m,0,0,0,turn)
    f.block(0,0,.045,w,l,.05,'Ghiaia')
lathe(m,0,0,[(.03,2.05),(.078,2.05)],'Trachite chiara',40)
lathe(m,0,0,[(.05,1.75),(.084,1.75)],'Ghiaia',40)
p.draw('Gravel • croce',0,0,0)


def ponte(p, t, w=1.25):
    """One of the four stone bridges to the island, with two obelisks at the outer end."""
    a, b = ovale(t,*wider(inner,-.35)), ovale(t,*wider(outer,.35))
    x, d = (a[0]+b[0])/2, (a[1]+b[1])/2
    l = hypot(b[0]-a[0],b[1]-a[1])
    q = Plot(p,x,d,0.,atan2(b[1]-a[1],b[0]-a[0])-pi/2)
    n = 12
    hump = lambda s: .09+.17*sin(pi*s)**.8
    vault = lambda s: -.4+.47*sin(pi*min(1.,max(0.,(s-.17)/.66)))**.6
    for i in range(n):
        s, e = i/n, (i+1)/n
        u, v = (s-.5)*l, (e-.5)*l
        q.face([(-w/2,u,hump(s)),(w/2,u,hump(s)),(w/2,v,hump(e)),(-w/2,v,hump(e))],'Trachite chiara')
        for k in (-1,1):
            pts = [(k*w/2,u,vault(s)),(k*w/2,v,vault(e)),(k*w/2,v,hump(e)+.05),(k*w/2,u,hump(s)+.05)]
            q.face(pts if k > 0 else pts[::-1],'Pietra antica')
        q.face([(-w/2,v,vault(e)),(w/2,v,vault(e)),(w/2,u,vault(s)),(-w/2,u,vault(s))],'Pietra antica')
        for k in (-1,1):
            c = k*(w/2-.03)
            rings(q,[[(c-.05,y,z+o),(c+.05,y,z+o),(c+.05,y2,z2+o),(c-.05,y2,z2+o)]
                     for o in (.25,.3) for y,z,y2,z2 in ((u,hump(s),v,hump(e)),)],'Istria')
            for j in range(2):
                f = s+(j+.5)/(2*n)
                q.vertical(c,(f-.5)*l,hump(f),hump(f)+.25,.022,'Istria',n=5)
    for i in (-1,1):
        for k in (-1,1):
            q.block(i*(w/2-.03),k*(l/2-.02),.24,.15,.15,.42,'Istria')
    for i in (-1,1):
        o = Plot(q,i*(w/2+.2),l/2+.22,0.,0.)
        o.block(0,0,.06,.36,.36,.12,'Istria')
        o.block(0,0,.28,.27,.27,.34,'Pietra tenera')
        o.block(0,0,.47,.34,.34,.05,'Istria')
        lathe(o,0,0,[(.49,.155),(1.72,.085),(1.84,.008)],'Pietra tenera',4,pi/4)
        ball = [(1.82,.01),(1.86,.045),(1.91,.045),(1.95,.01)]
        lathe(o,0,0,ball,'Istria',6)


p = city_parts()
for i in range(4):
    ponte(p,i*pi/2)
p.draw('Ponti e obelischi',0,0,0)


def figura(q, h, r, m='Pietra tenera'):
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


def piedistallo(p, x, d, turn, r, empty=False):
    q = Plot(p,x,d,.07,turn)
    k = r.uniform(.94,1.07)
    q.block(0,0,.035,.35,.35,.07,'Pietra antica')
    q.block(0,0,.24*k,.25,.25,.36*k,'Pietra tenera')
    q.block(0,0,.44*k,.33,.33,.05,'Istria')
    if not empty:
        figura(Plot(q,0,0,.46*k,0.,1.),.62*r.uniform(.93,1.06),r)


def lungo(at, start, stop, n):
    """n points at even distances along an oval."""
    k = 60
    ts = [start+(stop-start)*i/k for i in range(k+1)]
    run = [0.]
    for a,b in zip(ts,ts[1:]):
        p, q = ovale(a,*at), ovale(b,*at)
        run.append(run[-1]+hypot(q[0]-p[0],q[1]-p[1]))
    return [linea(list(zip(run,ts)),run[-1]*i/(n-1)) for i in range(n)]


statues = Random(1775)
p = city_parts()
vuoti = {(1,6),(3,4)}
for ring,at in enumerate((wider(outer,.17),wider(inner,-.17))):
    for k in range(4):
        # The clear space at a bridge is wider in turns where the oval bends more.
        gap = [(1.12 if ring else 1.3)/hypot(at[0]*sin(t),at[1]*cos(t)) for t in (k*pi/2,(k+1)*pi/2)]
        n = 11 if ring else 9
        for i,t in enumerate(lungo(at,k*pi/2+gap[0],(k+1)*pi/2-gap[1],n)):
            x, d = ovale(t,*at)
            e = ovale(t+.01,*at)
            look = atan2(e[1]-d,e[0]-x)+(0. if ring else pi)
            piedistallo(p,x,d,look+statues.uniform(-.12,.12),statues,ring == 1 and (k,i) in vuoti)
p.draw('Statue del Prato',0,0,0)


def zampillo(p, x, d, z, reach, h, a, r=.02, n=7):
    """An arc of water that starts at (x, d) and falls inwards."""
    pts = [(x+reach*cos(a)*t,d+reach*sin(a)*t,z+4*h*t*(1-t)) for t in (i/n for i in range(n+1))]
    for q,e in zip(pts,pts[1:]):
        p.tube(q,e,r,'Foam',r*.9,5)


p = city_parts()
m = Plot(p,*heart,.08,bearing)
lathe(m,0,0,[(0.,1.22),(.07,1.22),(.07,1.14),(.26,1.12),(.3,1.17),(.34,1.17)],'Istria',36,caps=False)
lathe(m,0,0,[(.34,1.17),(.34,1.02)],'Istria',36,caps=False)
rings(m,[[(1.02*cos(2*pi*i/36),1.02*sin(2*pi*i/36),z) for i in range(36)][::-1] for z in (.34,.2)],'Istria',caps=False)
lathe(m,0,0,[(.2,.36),(.42,.3),(.5,.2),(.62,.18),(.68,.42),(.73,.44)],'Istria',18)
lathe(m,0,0,[(.7,.12),(1.02,.05),(1.5,.012)],'Foam',8)
lathe(m,0,0,[(.7,.3),(.76,.22),(.82,.1)],'Foam',12)
for i in range(14):
    a = 2*pi*i/14
    zampillo(m,.94*cos(a),.94*sin(a),.27,-.62,.44,a)
p.draw('Fontana',0,0,0)
grid_mesh('Fontana • vasca',36,1,lambda i,j: xyz(*(heart[k]+(.3+.73*j)*(cos,sin)[k](2*pi*i/36) for k in (0,1)),.36),'Fjord')


# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Santa Giustina')


def finestrone(f, u, y, z, w, h, ring='Istria', glass='smoke', b=.045, n=8):
    """A round-headed window in a stone ring."""
    arch(f,u,y-.014,z-.03,w+2*b,h+b+.03,w/2+b,ring,n)
    arch(f,u,y-.026,z,w,h,w/2,glass,n)


def lunetta(f, u, y, z, w, ring='Istria', glass='smoke', n=10):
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


def cupola(q, u, v, z, r, drum, *, wall='Cotto', lead='Piombo', high=1.05, lantern=1., sides=24, bays=8, top='Oro'):
    """A lead dome on a drum with windows, ribs, a lantern and a cross. Returns the height of the lantern's roof."""
    lathe(q,u,v,[(z-.1,1.06*r),(z+.05,1.06*r),(z+.05,r),(z+drum-.08,r),(z+drum-.08,1.05*r),(z+drum-.03,1.09*r),(z+drum,1.09*r)],wall,sides)
    for i in range(bays):
        a = 2*pi*i/bays+pi/bays
        f = Plot(q,u,v,0.,a+pi/2)
        if f.point(0,1)[1]-f.point(0,0)[1] > -.2:
            finestrone(f,0.,-r*.995,z+.24*drum,.3*r,.56*drum,glass='smoke',b=.03,n=6)
        f = Plot(q,u,v,0.,a+pi/2+pi/bays)
        f.block(0.,-r,z+.5*drum-.02,.09*r,.06,.84*drum,'Istria')
    h = r*high
    n = 9
    profile = [(z+drum+h*sin(pi/2*i/n),1.03*r*cos(pi/2*i/n)) for i in range(n)]
    lathe(q,u,v,[*profile,(z+drum+h,.12*r)],lead,sides)
    for i in range(16):
        a = 2*pi*i/16
        pts = [(u+1.012*k*cos(a),v+1.012*k*sin(a),e+.004) for e,k in profile[::2]]
        for s,e in zip(pts,pts[1:]):
            q.tube(s,e,.014+.008*r,'Piombo chiaro',n=3)
    t, k = z+drum+h, lantern*r
    lathe(q,u,v,[(t-.04,.26*k),(t+.05*k,.26*k),(t+.05*k,.2*k),(t+.4*k,.2*k),(t+.4*k,.25*k),(t+.46*k,.25*k)],'Istria',10)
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
        f.face([(1.05*a,1.05*b,z1),(1.05*c,1.05*e,z1),(1.05*c,1.05*e,z1+.07),(1.05*a,1.05*b,z1+.07)],'Istria')
        f.face([(a,b,z1),(c,e,z1),(1.05*c,1.05*e,z1),(1.05*a,1.05*b,z1)][::-1],'Istria')
        f.face([(1.05*a,1.05*b,z1+.07),(1.05*c,1.05*e,z1+.07),(0.,0.,z1+.07+.42*r)],roof)
    for i in range(lights):
        g = Plot(f,0,0,0,(i-(lights-1)/2)*pi/(lights+.4))
        finestrone(g,0.,-r*.99,z0+.46*(z1-z0),.24*r,.36*(z1-z0),b=.035,n=6)


giustina = 1.05, 12.5, -.7, .87


def basilica():
    p = city_parts()
    g = Plot(p,giustina[0],giustina[1],0.,*giustina[2:])
    # The steps in front of the unfinished brick front.
    for i in range(6):
        g.block(0,-.75+.12*i,.035+.035*i,4.2-.05*i,1.5-.24*i,.07+.07*i,'Istria' if i%2 else 'Trachite chiara')
    base = .28
    # Aisles with chapels, the nave above them.
    g.block(0,4.1,.9,3.9,7.9,1.8,'Cotto')
    g.block(0,4.0,1.55,2.05,7.8,3.1,'Cotto')
    for s in (-1,1):
        a, b = s*1.0, s*2.03
        pts = [(b,.12,1.78),(b,8.1,1.78),(a,8.1,2.12),(a,.12,2.12)]
        g.face(pts if s > 0 else pts[::-1],'Coppo antico')
    falde(Plot(g,0,3.95,0.),2.05,7.75,3.1,.36,'Coppo','Cotto',.08)
    for k,f,span,y in lati(Plot(g,0,4.1,0.),3.9,7.9):
        if k%2 == 0:
            continue
        for i in range(5):
            u = (i-2)*1.42
            f.block(u-.71,y-.05,.95,.16,.12,1.9,'Cotto scuro')
            lunetta(f,u,y,1.02,.74)
        f.block(0,y-.03,1.77,span,.12,.08,'Istria')
        f.block(0,y-.03,.08,span+.05,.1,.16,'Pietra antica')
    for k,f,span,y in lati(Plot(g,0,4.0,0.),2.05,7.8):
        if k%2 == 0:
            continue
        for i in range(5):
            lunetta(f,(i-2)*1.42,y,2.38,.7)
        f.block(0,y-.02,3.05,span,.09,.08,'Istria')
    # The front, left without its marble.
    f = Plot(g,0,0,0,0.)
    polygon(f,[(-1.98,0.),(1.98,0.),(1.98,2.0),(1.18,2.42),(1.18,3.2),(0.,3.62),(-1.18,3.2),(-1.18,2.42),(-1.98,2.0)],0.,.24,'Cotto rosato')
    for u in (-1.86,-1.1,1.1,1.86):
        f.block(u,-.05,.98 if abs(u) > 1.5 else 1.55,.17,.12,1.96 if abs(u) > 1.5 else 3.1,'Cotto')
    for z,w in ((.62,3.9),(2.05,2.36),(3.12,2.36)):
        f.block(0,-.03,z,w,.08,.055,'Cotto scuro')
    for u,w,h in ((0.,.52,1.02),(-1.48,.34,.74),(1.48,.34,.74)):
        arch(f,u,-.02,base-.02,w+.18,h+.12,w/2+.09,'Istria',10)
        arch(f,u,-.032,base,w,h,w/2,'timber',10)
    for u in (-1.48,1.48):
        lunetta(f,u,0.,1.42,.42)
    for s in (-1,1):
        finestrone(f,s*.62,0.,1.5,.3,.82,'Cotto scuro')
    pts = [(.36*cos(2*pi*i/20),2.62+.36*sin(2*pi*i/20)) for i in range(20)]
    polygon(f,pts,-.03,.05,'Istria')
    polygon(f,[(.78*u,2.62+.78*(z-2.62)) for u,z in pts],-.045,.05,'smoke')
    # The two griffins of the older church guard the steps.
    for s in (-1,1):
        o = Plot(g,s*2.3,-1.15,0.)
        o.block(0,0,.13,.3,.55,.26,'Pietra antica')
        o.block(0,.04,.38,.17,.36,.2,'Cotto rosato')
        o.tube((0,-.1,.42),(0,-.2,.62),.075,'Cotto rosato',.05,6)
        o.tube((0,-.2,.6),(0,-.31,.6),.05,'Cotto rosato',.02,5)
        for w in (-1,1):
            o.face([(w*.08,-.02,.42),(w*.1,.2,.44),(w*.13,.24,.72),(w*.1,.02,.62)][::w],'Cotto rosato')
    # Transept with an apse at each end, choir with a deep apse.
    g.block(0,9.0,1.5,6.2,2.5,3.,'Cotto')
    g.block(0,11.1,1.5,2.7,2.4,3.,'Cotto')
    for s in (-1,1):
        abside(g,s*3.1,9.0,1.05,0.,2.7,s*pi/2)
        falde(Plot(g,s*2.1,9.0,0.,pi/2),2.5,2.1,3.,.34,'Coppo antico','Cotto',.08)
        abside(g,s*2.15,10.2,.62,0.,1.9,pi)
    abside(g,0.,12.3,1.2,0.,2.7,pi)
    falde(Plot(g,0,11.2,0.),2.7,2.3,3.,.34,'Coppo antico','Cotto',.08)
    g.block(0,9.0,3.06,6.24,2.54,.1,'Istria')
    for k,f,span,y in lati(Plot(g,0,9.0,0.),6.2,2.5):
        if k%2 == 0:
            for s in (-1,1):
                lunetta(f,s*2.1,y,2.05,.86)
                finestrone(f,s*2.1,y,.9,.3,.72)
    # Four large domes, four small ones in the corners between the arms.
    for s in (-1,1):
        cupola(g,s*2.25,9.0,3.05,.86,.92)
        for v in (7.55,10.45):
            cupola(g,s*1.42,v,3.0,.42,.46,sides=16,bays=6)
    cupola(g,0.,11.35,3.05,.86,.92)
    t = cupola(g,0.,9.0,3.05,1.16,1.42,high=1.08,sides=28,bays=12,lantern=.98)
    figura(Plot(g,0.,9.0,t-.02),.42,Random(3),'Piombo chiaro')
    # The bell tower beside the choir.
    c = Plot(g,2.05,11.9,0.,0.,.95)
    c.block(0,0,2.95,1.06,1.06,5.9,'Cotto')
    for i,z in enumerate((.9,2.3,3.7,5.1)):
        c.block(0,0,z,1.13,1.13,.07,'Istria')
    for u in (-.5,.5):
        for v in (-.5,.5):
            c.block(u,v,2.95,.14,.14,5.9,'Cotto scuro')
    c.block(0,0,5.93,1.24,1.24,.1,'Istria')
    c.block(0,0,6.5,1.0,1.0,1.1,'Cotto')
    for k,f,span,y in lati(c,1.0,1.0):
        for i in (-1,1):
            finestrone(f,i*.22,y,6.1,.24,.72,glass='smoke',b=.04)
        for z in (1.4,2.8,4.2):
            quad(f,0.,y-.045,z,.09,.34,'smoke')
        quad(f,0.,y-.045,5.35,.4,.4,'Istria')
    c.block(0,0,7.08,1.2,1.2,.1,'Istria')
    lathe(c,0,0,[(7.1,.46),(7.62,.46),(7.62,.52),(7.68,.52)],'Cotto rosato',8,pi/8)
    for i in range(8):
        f = Plot(c,0,0,0,i*pi/4)
        finestrone(f,0.,-.426,7.18,.14,.36,b=.03,n=5)
    lathe(c,0,0,[(7.68,.5),(7.86,.44),(8.04,.3),(8.18,.12),(8.3,.03)],'Piombo',8,pi/8)
    lathe(c,0,0,[(8.28,.02),(8.32,.05),(8.4,.05),(8.44,.01)],'Oro',6)
    c.block(0,0,8.56,.02,.02,.26,'Oro')
    c.block(0,0,8.6,.13,.02,.02,'Oro')
    p.draw('Santa Giustina',0,0,0)
    return g


g = basilica()
for v,w,l in ((4.,4.4,9.4),(9.5,8.6,4.6),(12.,5.6,3.),(-1.,5.2,2.2)):
    x, d, _ = g.point(0,v)
    plots.reserve(x,d,w*giustina[3],l*giustina[3],giustina[2],fixed=True)


# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Case')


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
    f.block(u,y-reach/2,z-.02,w,reach,.045,'Istria')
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
    lathe(q,u+.1*w,v,[(z+.29,.11),(z+.305,.11)],'Istria',8)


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


def casa(p, x, d, z, w, l, floors, turn=0., k=1., *, s=.5, wall='Intonaco ocra', roof='Coppo', trim='Istria', style='padiglione',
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
             trim=r.choice(('Istria','Istria','Pietra antica')),style=r.choice(styles),shutter=r.choice(imposte),
             arcade=max(2,round(w1/.62)) if r.random() < arcades else 0,detail=detail,balcony=r.choice((0,0,1,2)),
             stacks=r.choice((1,1,2,2)),blind=blind,extra=r.choice(('altana','abbaino','abbaino')) if r.random() < extras else None)
    for start,stop,x,d,k,w1,l1,t in row:
        q = Plot(p,x,d,0.,t,k)
        q.block(0,-l1/2-.17,.015,w1+.02,.34,.05,'Trachite chiara')
        q.block(0,-l1/2-.355,.015,w1+.02,.03,.056,'Istria')
    p.draw(name,0,0,0)
    return row


def griglia(o, e, n):
    """A street grid: s metres along the street, t metres across it."""
    return lambda s,t: (o[0]+s*e[0]+t*n[0], o[1]+s*e[1]+t*n[1])


lens = bd.Lens()
ovest = griglia((-5.,-10.6),(-.7467,.6652),(-.6652,-.7467))      # behind the western side of the square
mezzo = griglia((2.2,-17.),(.656,-.755),(-.755,-.656))           # along Corso Vittorio Emanuele II, on its left
sud = griglia((5.6,-14.4),(.7186,.6954),(.6954,-.7186))          # behind the southern side
corso = [(3.4+.656*s,-15.9-.755*s) for s in (0.,6.,12.,18.,24.,30.,36.,42.)]
via = [(-2.3,-56.),(-2.5,-44.),(-2.9,-34.),(-3.7,-24.),(-4.6,-16.),(-5.3,-9.6)]


def corsia(points, half):
    """Keep a street free of houses."""
    for (x,d),(u,v) in zip(points,points[1:]):
        n = round(hypot(u-x,v-d)/1.6)+1
        for i in range(n):
            t = (i+.5)/n
            e = d+(v-d)*t
            plots.reserve(x+(u-x)*t,e,2*half*grande(e),hypot(u-x,v-d)/n+.2,atan2(x-u,v-d),fixed=True)


corsia(corso,1.35)
corsia(via,.74)
corsia([(2.2,-13.4),(3.4,-15.9)],1.5)

occidente = [ovest(s,0.) for s in (-8.6,0.,6.4)]+[(-15.,.4),(-17.8,6.4)]
schiera('Prato • ponente',11,occidente,floors=(3,3,4))
schiera('Corso • levante',13,[mezzo(1.6,-3.7),mezzo(12.,-4.),mezzo(44.,-5.2)],floors=(3,3,4),arcades=.85)
schiera('Prato • mezzogiorno',12,[sud(34.,0.),sud(17.2,0.)],floors=(3,3,4))
for name,seed,grid,front,a,b,floors in (
        ('Borgo ovest',21,ovest,8.8,-9.,38.,(2,3,3)), ('Borgo di mezzo',23,mezzo,9.4,.5,46.,(2,3,3)),
        ('Borgo ovest basso',25,ovest,19.4,-16.,42.,(2,3,3)), ('Borgo di mezzo basso',27,mezzo,21.8,4.,50.,(2,3)),
        ('Borgo ovest estremo',37,ovest,32.,-26.,42.,(2,3)), ('Borgo sud',29,sud,21.4,2.,40.,(2,3,3)),
        ('Borgo sud basso',31,sud,35.,2.,40.,(2,3,3)), ('Via Cavazzana',33,lambda s,t: (14.6+.7186*s,1.6+.6954*s),0.,0.,24.,(2,3,3))):
    ahead = [grid(a,front),grid(b,front)]
    schiera(name,seed,ahead[::-1] if grid is ovest else ahead,arcades=.5,floors=floors)
schiera('Via • ponente',15,[(x-.86*grande(d),d) for x,d in via],floors=(2,3,3),arcades=.6)
schiera('Via • levante',16,[(x+.86*grande(d),d) for x,d in via[::-1]],floors=(2,3,3))


def palazzo(p, x, d, z, w, l, floors, turn, *, arcade, s=.6, wall='Intonaco giallo', trim='Istria', roof='Coppo', bays=None,
            pediment=0., balcony=True, windows='tondo'):
    """A palace on the square with an arcade, a tall main floor and a moulded cornice."""
    q = Plot(p,x,d,z,turn)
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
                        finestra(f,u,y,b+.06,.22,.6*s,trim,None,2)
                        polygon(f,[(u-.2,b+.74*s),(u+.2,b+.74*s),(u,b+.9*s)],y-.04,.05,trim)
                else:
                    finestra(f,u,y,j*s+.24*s+.08,.2,(.34 if j == floors-1 else .5)*s,trim,None,1)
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


def nordest(x):
    """The front line of the palaces on the north-eastern side of the square."""
    return 13.7+.13*(x+8.)


palazzi = [(-24.6,3.6,2.5,3,6,'Intonaco giallo',{}), (-21.1,3.,2.5,3,5,'Intonaco salvia',dict(windows='piano')),
           (-17.4,3.8,2.6,3,6,'Intonaco rosa',{}), (-13.95,3.,2.5,3,5,'Intonaco ocra',dict(windows='piano')),
           (-10.75,3.3,2.6,4,5,'Intonaco crema',dict(s=.56)), (-2.75,3.3,2.6,3,5,'Intonaco bianco',dict(s=.62,pediment=1.1))]
p = city_parts()
for x,w,l,floors,arcade,wall,kw in palazzi:
    palazzo(p,x,nordest(x)+l/2,0.,w,l,floors,.13,arcade=arcade,wall=wall,**kw)
    plots.reserve(x,nordest(x)+l/2,w,l,.13,fixed=True)
p.draw('Palazzi del Prato',0,0,0)
schiera('Via Umberto I',18,[(-17.9,7.),(-30.,4.4)],floors=(3,3,4))


def foro(p, s0, s1):
    """The former cattle market on the southern side. Its gate looks at the square, its halls at the car park."""
    q = Plot(p,*sud((s0+s1)/2,1.5),0.,atan2(.6954,.7186))
    w = s1-s0
    # v points to the square, the camera sees the side at -v.
    q.block(0,0,.6,w,2.5,1.4,'Intonaco crema')
    for side,f,span,y in lati(q,w,2.5):
        n = max(2,round(span/.92))
        for i in range(n):
            u = ((i+.5)/n-.5)*span*.98
            finestrone(f,u,y,.2,.5,.84,'Istria',caso.choice(('cool','smoke','amber','cool')),.06,9)
            f.block(((i+1)/n-.5)*span*.98,y-.03,.62,.12,.09,1.24,'Intonaco bianco')
        f.block(0,y-.03,1.24,span+.1,.12,.1,'Istria')
        f.block(0,y-.03,.08,span+.06,.08,.16,'Pietra antica')
    tetto(q,w,2.5,1.3,.5,'Coppo','padiglione',.12,None,'Coppo chiaro')
    for s in (-1,1):
        e = Plot(q,s*(w/2-.9),0.)
        e.block(0,0,.9,1.9,2.9,1.8,'Intonaco crema')
        for side,f,span,y in lati(e,1.9,2.9):
            for i in range(2 if side%2 == 0 else 3):
                u = ((i+.5)/(2 if side%2 == 0 else 3)-.5)*span*.96
                finestrone(f,u,y,.28,.4,.86,'Istria','cool',.05,8)
            f.block(0,y-.03,1.72,span+.12,.14,.12,'Istria')
        tetto(e,1.9,2.9,1.8,.42,'Coppo nuovo','padiglione',.12,None,'Coppo chiaro')
    m = Plot(q,0.,.1)
    m.block(0,0,1.15,2.9,3.,2.3,'Intonaco giallo')
    for side,f,span,y in lati(m,2.9,3.):
        if side%2 == 0:
            arch(f,0.,y-.02,0.,1.44,1.76,.72,'Istria',14)
            arch(f,0.,y-.035,0.,1.16,1.6,.58,'Portico buio',14)
            f.block(0,y-.05,1.72,.16,.08,.2,'Istria')
            for s in (-1,1):
                for u in (.86,1.3):
                    f.block(s*u,y-.05,1.02,.17,.13,1.84,'Istria')
                    f.block(s*u,y-.06,.06,.23,.17,.12,'Pietra antica')
                    f.block(s*u,y-.06,1.94,.22,.17,.07,'Istria')
                finestrone(f,s*1.08,y,.5,.2,.6,'Istria','smoke',.03,7)
                quad(f,s*1.08,y-.02,1.36,.24,.3,'Pietra antica')
            for w,h,z,m2 in ((span+.1,.07,2.02,'Istria'),(span-.06,.14,2.13,'Intonaco bianco'),(span+.26,.08,2.24,'Istria')):
                f.block(0,y-.05,z,w,.16,h,m2)
            f.block(0,y+.12,2.5,1.5,.24,.46,'Intonaco giallo')
            polygon(f,[(-.84,2.73),(.84,2.73),(0.,2.98)],y-.03,.32,'Istria')
            pts = [(.15*cos(2*pi*i/14),2.5+.15*sin(2*pi*i/14)) for i in range(14)]
            polygon(f,pts,y-.03,.04,'Tela')
            quad(f,0.,y-.04,2.5,.016,.12,'Ferro')
            quad(f,.03,y-.04,2.49,.07,.016,'Ferro')
        else:
            for s in (-1,1):
                finestrone(f,s*.7,y,.9,.36,.8,'Istria','smoke',.05,8)
            f.block(0,y-.05,2.24,span+.16,.16,.08,'Istria')
    tetto(m,2.9,3.,2.3,.42,'Coppo','padiglione',.02,None,'Coppo chiaro')


p = city_parts()
foro(p,1.8,15.4)
p.draw('Foro Boario',0,0,0)
plots.reserve(*sud(8.6,1.5),13.8,3.2,atan2(.6954,.7186),fixed=True)


# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Abbazia e orto')
prati = city_parts()      # lawns in yards and gardens
verdi = []                # trees of the gardens: x, d, height, kind


def aiuola(points, z=.03, m='Orto'):
    prati.face([(x,d,z) for x,d in points],m)


def chiostro(p, frame, u, v, w, l, wing=1.35, h=1.25, wall='Intonaco crema', roof='Coppo', floors=2):
    """Four wings round a green court with arcades, laid out in the axes of the church."""
    q = Plot(frame,u,v,0.) if p is None else Plot(p,*frame.point(u,v)[:2],0.,frame.turn,frame.k)
    s, rise = h/floors, .19*wing+.1
    o, top = .1, h+rise
    a, b = w/2, l/2
    out = [(-a-o,-b-o),(a+o,-b-o),(a+o,b+o),(-a-o,b+o)]
    ridge = [(i*(a-wing/2),j*(b-wing/2)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    hole = [(i*(a-wing-o+.2),j*(b-wing-o+.2)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for k in range(4):
        e = (k+1)%4
        q.face([(*out[k],h),(*out[e],h),(*ridge[e],top),(*ridge[k],top)],roof)
        q.face([(*ridge[k],top),(*ridge[e],top),(*hole[e],h),(*hole[k],h)],roof)
        q.face([(*out[k],h-.05),(*out[e],h-.05),(*out[e],h),(*out[k],h)],roof)
        q.tube((*ridge[k],top),(*ridge[e],top),.04,'Coppo chiaro',n=5)
        q.tube((*out[k],h),(*ridge[k],top),.034,'Coppo chiaro',n=5)
    for k,f,span,y in lati(q,w,l,True):
        f.face([(-span/2,y,-.3),(span/2,y,-.3),(span/2,y,h),(-span/2,y,h)],wall)
        seen = f.point(0,1)[1] > f.point(0,0)[1]
        if seen:
            n = round(span/.66)
            for j in range(floors):
                for i in range(n):
                    finestra(f,((i+.5)/n-.5)*span*.97,y,j*s+.24*s,.2,.46*s,'Istria',None,1)
            f.block(0,y-.02,h-.03,span+.06,.08,.06,'Istria')
            f.block(0,y,s,span+.03,.04,.04,'Istria')
        else:
            # The far wings turn an arcade to the court, and to the camera.
            i = Plot(q,0,0,0,(k+2)*pi/2)
            e, plane = span-2*wing+.2, (b if k%2 == 0 else a)-wing
            i.face([(-e/2,plane,0.),(e/2,plane,0.),(e/2,plane,h),(-e/2,plane,h)],wall)
            n = max(3,round(e/.42))
            for c in range(n):
                x = ((c+.5)/n-.5)*e
                arch(i,x,plane-.014,0.,.78*e/n,.92*s,.39*e/n,'Istria',8)
                arch(i,x,plane-.026,0.,.6*e/n,.82*s,.3*e/n,'Portico buio',8)
                for j in range(1,floors):
                    quad(i,x,plane-.02,j*s+.24*s,.15,.4*s,caso.choice(panes))
    q.block(0,0,.0,w-2*wing,l-2*wing,.05,'Prato inglese')
    q.block(0,0,.02,.26,l-2*wing,.05,'Ghiaia')
    q.block(0,0,.02,w-2*wing,.26,.05,'Ghiaia')
    lathe(q,0,0,[(.0,.3),(.08,.3),(.08,.2),(.3,.17),(.34,.22),(.38,.22)],'Istria',10)
    for i in (-1,1):
        q.tube((i*.17,0,.36),(i*.14,0,.68),.012,'Ferro',n=4)
    q.tube((-.15,0,.68),(.15,0,.68),.014,'Ferro',n=4)
    x, d, _ = frame.point(u,v)
    plots.reserve(x,d,w*frame.k,l*frame.k,frame.turn,fixed=True)
    for i,j in ((-1,1),(1,1),(1,-1),(-1,-1)):
        a1, b1, _ = frame.point(u+i*(w/2-wing)*.5,v+j*(l/2-wing)*.5)
        verdi.append((a1,b1,.75 if (i+j) else .95,'cipresso' if i == j else 'albero'))


p = city_parts()
abbey = Plot(p,giustina[0],giustina[1],0.,*giustina[2:])
chiostro(None,abbey,5.2,4.5,6.2,5.6)
chiostro(None,abbey,11.4,5.2,5.7,5.2,1.3,1.2,'Intonaco giallo','Coppo antico')
chiostro(None,abbey,7.2,11.2,7.4,5.4,1.35,1.3,'Intonaco ocra','Coppo nuovo')
p.draw('Abbazia di Santa Giustina',0,0,0)

# The oldest botanical garden: a ring wall around the beds, palms, and the long new glasshouse behind the church.
orto = 1.35, 21.8
p = city_parts()
q = Plot(p,*orto,.0,.2)
for i in range(28):
    a, b = 2*pi*i/28, 2*pi*(i+1)/28
    f = Plot(q,0,0,0,(a+b)/2+pi/2)
    f.block(0,-1.9,.16,.44,.09,.36,'Cotto rosato')
    f.block(0,-1.9,.36,.46,.13,.05,'Istria')
    if i%4 == 0:
        f.block(0,-1.9,.3,.14,.16,.62,'Istria')
        lathe(f,0,-1.9,[(.6,.03),(.65,.08),(.73,.08),(.79,.02)],'Istria',6)
lathe(q,0,0,[(.0,1.86),(.03,1.86)],'Orto',28)
for i in range(4):
    f = Plot(q,0,0,0,i*pi/2)
    f.block(0,-.95,.03,.2,1.9,.05,'Ghiaia')
    for j in range(3):
        lathe(f,.62,-.62,[(.03,.52-.17*j),(.07+.02*j,.5-.17*j)],('Orto','Tela ocra','Prato inglese')[j],12)
lathe(q,0,0,[(.03,.3),(.16,.3),(.16,.24)],'Istria',12)
# Goethe's palm has its own octagonal glasshouse, the tender plants a long one by the gate.
o = Plot(q,-1.05,1.15)
lathe(o,0,0,[(.0,.47),(.1,.47)],'Istria',8,pi/8)
lathe(o,0,0,[(.1,.44),(1.08,.44)],'cool',8,pi/8)
lathe(o,0,0,[(1.08,.49),(1.14,.49),(1.2,.44),(1.44,.2),(1.5,.17),(1.72,.01)],'Piombo chiaro',8,pi/8)
for i in range(8):
    a = i*pi/4+pi/8
    o.vertical(.45*cos(a),.45*sin(a),.08,1.1,.022,'Istria',n=4)
    f = Plot(o,0,0,0,i*pi/4)
    f.block(0,-.415,.6,.34,.02,.02,'Istria')
o = Plot(q,-1.1,-2.75)
o.block(0,0,.09,2.6,.8,.18,'Intonaco bianco')
o.block(0,0,.42,2.56,.74,.5,'cool')
for s in (-1,1):
    pts = [(-1.32,s*.42,.66),(1.32,s*.42,.66),(1.32,0,.92),(-1.32,0,.92)]
    o.face(pts if s < 0 else pts[::-1],'cool')
    for i in range(10):
        u = (i/9-.5)*2.6
        o.tube((u,s*.43,.67),(u,0,.93),.014,'Istria',n=4)
        o.vertical(u,s*.385,.16,.67,.016,'Istria',n=4)
    o.block(0,s*.4,.67,2.66,.05,.04,'Istria')
o.block(0,0,.93,2.66,.06,.04,'Istria')
p.draw('Orto botanico',0,0,0)
plots.reserve(*orto,4.2,4.2,.2,fixed=True)


# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Basilica di Sant’Antonio')
town = bd.City('Centro storico',1222,near=17.6,far=104.,top=.42,level=0.,turn=.34,shrink=.42,cell=(7.4,6.2),
               storey=.44,pitch=.33,street=.5,warp=.2,haze=(.03,.44),paint=62.,start=16.6)
for x,w,l,*_ in palazzi:
    town.reserve(x,nordest(x)+l/2,w+.2,l+.5,.13)
for u,v,w,l in ((0.,4.,4.4,9.4),(0.,9.5,8.6,4.6),(0.,12.,5.6,3.),(5.2,4.5,6.4,5.8),(11.4,5.2,5.9,5.4),(7.2,11.2,7.6,5.6)):
    x, d, _ = g.point(u,v)
    town.reserve(x,d,w*giustina[3],l*giustina[3],giustina[2])
town.reserve(*orto,4.6,4.6,.2)
p = city_parts()
# Up to the first street it covers the ragged edge of the city's floor, further back it lies below it.
steps = [(15.2,0.),(16.4,.02)]+[(d,town.base(d)+(.03 if d < 19. else -.06)) for d in (17.6,18.2,18.9,19.,19.8,20.8,22.,23.4,25.,27.,29.)]
for (a,z),(b,w) in zip(steps,steps[1:]):
    p.face([(-40.,a,z),(40.,a,z),(40.,b,w),(-40.,b,w)],'Piazza')
p.draw('Road bed • nord',0,0,0)


def luogo(u, top):
    """The ground at u and top in the frame. The tops were noted for a city that starts at .487."""
    return town.spot(u,.42+1.22*(top-.42))


def in_piano(parts, x, d, turn, scale=1., **options):
    """Stand a building level with the middle of its front. The ground of the kit falls away behind it."""
    a, b, p, q = (f(v[i] for v in parts.vs)*scale for f,i in ((min,0),(min,1),(max,0),(max,1)))
    c, s = cos(turn), sin(turn)
    low = min(town.ground(x+u*c-v*s,d+u*s+v*c) for u in (a,p) for v in (b,q))
    town.put(parts,x,d,turn,scale=scale,sink=low-town.ground(x,d),**options)


def santo():
    """Saint Anthony's in Padua. The front is at the origin and the choir points along v."""
    b = city_parts()
    q = Plot(b)
    brick, white, lead = 'Cotto', 'Istria', 'Piombo'
    q.block(0,5.55,-1.5,3.3,10.5,3.,brick)
    q.block(0,6.9,-1.5,5.4,1.9,3.,brick)
    q.block(0,3.45,.85,3.3,6.5,1.7,brick)
    q.block(0,3.4,1.35,1.9,6.4,2.7,brick)
    for s in (-1,1):
        pts = [(s*1.72,.1,1.68),(s*1.72,6.6,1.68),(s*.94,6.6,2.05),(s*.94,.1,2.05)]
        q.face(pts if s > 0 else pts[::-1],'Coppo antico')
    falde(Plot(q,0,3.3),1.9,6.5,2.7,.34,'Coppo',brick,.06)
    # Four deep pointed arches and a gallery of small columns below the gable.
    f = Plot(q)
    polygon(f,[(-1.85,0.),(1.85,0.),(1.85,1.95),(1.3,1.95),(0.,3.0),(-1.3,1.95),(-1.85,1.95)],0.,.2,'Cotto rosato')
    for u,w,h in ((-1.36,.52,1.12),(-.56,.62,1.28),(.56,.62,1.28),(1.36,.52,1.12)):
        for o,m,y in ((.09,white,-.02),(0.,'reveal',-.034)):
            e = w/2+o
            pts = [(u-e,0.),(u+e,0.)]+[(u+e*cos(pi*i/12),h-.36+(.36+o)*sin(pi*i/12)**.8) for i in range(13)]
            polygon(f,pts,y,.02,m)
    f.block(0,-.04,.3,.36,.06,.62,white)
    f.block(0,-.055,.27,.24,.05,.52,'timber')
    f.block(0,-.06,1.42,3.7,.14,.05,white)
    f.block(0,-.06,1.78,3.7,.14,.05,white)
    for i in range(19):
        f.vertical((i/18-.5)*3.6,-.09,1.44,1.76,.022,white,n=5)
        if i < 18:
            quad(f,((i+.5)/18-.5)*3.6,-.025,1.45,.13,.28,'reveal')
    pts = [(.24*cos(2*pi*i/16),2.36+.24*sin(2*pi*i/16)) for i in range(16)]
    polygon(f,pts,-.03,.04,white)
    polygon(f,[(.7*u,2.36+.7*(z-2.36)) for u,z in pts],-.045,.04,'smoke')
    lathe(f,0.,.1,[(2.85,.17),(3.45,.17),(3.45,.21),(3.5,.21),(3.92,.01)],white,8)
    # Transept and choir with its wreath of chapels.
    q.block(0,6.9,1.45,5.4,1.9,2.9,brick)
    falde(Plot(q,0,6.9,0.,pi/2),1.9,5.4,2.9,.3,'Coppo',brick,.06)
    q.block(0,8.8,1.35,2.1,2.4,2.7,brick)
    for i in range(9):
        a = -.12*pi+1.24*pi*i/8
        x, y = 1.95*cos(a), 9.3+1.85*sin(a)
        lathe(q,x,y,[(0.,.5),(1.35,.5),(1.35,.54),(1.42,.54),(1.75,.02)],brick,8)
    lathe(q,0,9.3,[(0.,1.9),(1.55,1.9),(1.62,1.95),(2.1,1.05),(2.75,1.05),(2.8,1.12),(3.05,.1)],brick,20)
    for k,f,span,y in lati(Plot(q,0,3.4),3.3,6.6,True):
        if k%2:
            for i in range(5):
                f.block((i-2)*1.3-.65,y-.05,.95,.14,.14,1.9,brick)
                finestrone(f,(i-2)*1.3,y,.55,.26,.72,white,b=.03,n=6)
            f.block(0,y-.03,1.66,span,.08,.06,white)
    for k,f,span,y in lati(Plot(q,0,6.9),5.4,1.9,True):
        if k%2:
            finestrone(f,0.,y,1.1,.5,1.1,white,b=.05)
            f.block(0,y-.03,2.86,span,.08,.06,white)
        else:
            for s in (-1,1):
                finestrone(f,s*1.9,y,1.1,.3,.9,white,b=.03,n=6)
    for v,r in ((1.45,.8),(3.7,.8)):
        cupola(q,0.,v,2.72,r,.86,bays=10,lantern=.55)
    for s in (-1,1):
        cupola(q,s*1.85,6.9,2.95,.76,.8,bays=10,lantern=.55)
    cupola(q,0.,8.75,2.75,.74,1.,bays=10,lantern=.55)
    cupola(q,0.,10.15,2.6,.6,.7,bays=8,lantern=.55,sides=18)
    lathe(q,0,12.1,[(0.,.95),(1.7,.95),(1.76,1.)],white,16)
    cupola(q,0.,12.1,1.7,.72,.7,bays=8,lantern=.75)
    # The cupola of the Angel, over the crossing, is a cone.
    lathe(q,0,6.6,[(2.8,.88),(3.95,.88),(3.95,.96),(4.04,.96)],brick,16)
    lathe(q,0,6.6,[(4.04,.95),(5.5,.18),(5.55,.2),(5.62,.2)],lead,16)
    for i in range(12):
        f = Plot(q,0,6.6,0.,2*pi*i/12)
        finestrone(f,0.,-.865,3.1,.22,.66,white,b=.03,n=6)
    figura(Plot(q,0,6.6,5.6),.62,Random(1),'Oro')
    for s in (-1,1):
        t = Plot(q,s*1.32,7.95)
        t.block(0,0,1.7,.72,.72,3.4,brick)
        lathe(t,0,0,[(3.3,.4),(4.5,.38),(4.5,.44),(4.56,.44),(4.56,.35),(5.4,.34),(5.4,.4),(5.46,.4),(5.46,.3),(6.2,.29),(6.2,.35),(6.27,.35)],brick,8,pi/8)
        for z,r in ((4.53,.45),(5.43,.41),(6.24,.36),(3.42,.42)):
            lathe(t,0,0,[(z-.04,r),(z+.04,r)],white,8,pi/8)
        for i in range(8):
            f = Plot(t,0,0,0.,i*pi/4)
            for z,r,h in ((3.62,.375,.62),(4.68,.33,.52),(5.56,.28,.44)):
                finestrone(f,0.,-r*.985,z,.12,h,white,'reveal',.028,5)
        lathe(t,0,0,[(6.27,.32),(6.5,.27),(7.15,.02)],lead,8,pi/8)
        lathe(t,0,0,[(7.12,.02),(7.17,.05),(7.24,.05),(7.28,.01)],'Oro',6)
    return b


saint = *luogo(-7.1,.4675), -.7
in_piano(santo(),*saint,.82,name='Sant’Antonio',haze=.06,flood=.45)
# The square in front of the basilica stays open, so that its front can be seen from the Prato.
p = city_parts()
n = 12
for i in range(n):
    for j in range(n):
        def at(u, v):
            # Across the front line and up to the wall of the church.
            x = -9.2+5.*u
            y = 17.1+v*(saint[1]+.4-1.05*(x-saint[0])-17.1)
            return x, y, town.ground(x,y)+.032+.03*min(1.,3.*v)
        p.face([at(i/n,j/n),at((i+1)/n,j/n),at((i+1)/n,(j+1)/n),at(i/n,(j+1)/n)],'Selciato')
p.draw('Open forum • Santo',0,0,0)
# Donatello's Gattamelata on his tall pedestal.
p = city_parts()
x, d = saint[0]+.6, saint[1]-2.5
q = Plot(p,x,d,town.ground(x,d),-.5,.8)
q.block(0,0,.05,.6,1.,.14,'Istria')
q.block(0,0,.5,.36,.72,.8,'Istria')
q.block(0,0,.92,.44,.8,.06,'Istria')
for u in (-.07,.07):
    for v in (-.2,.2):
        q.tube((u,v,.94),(u,v+.02,1.2),.024,'bronze',n=5)
q.tube((0,-.24,1.28),(0,.24,1.28),.1,'bronze',.09,8)
q.tube((0,-.22,1.32),(0,-.37,1.56),.07,'bronze',.045,7)
q.tube((0,-.36,1.55),(0,-.5,1.48),.045,'bronze',.03,6)
q.tube((0,.25,1.32),(0,.33,1.1),.03,'bronze',.02,5)
q.tube((0,.02,1.34),(0,.02,1.66),.065,'bronze',.08,7)
lathe(q,0,.02,[(1.66,.03),(1.7,.055),(1.76,.055),(1.8,.02)],'bronze',7)
q.tube((.05,0,1.56),(.13,-.34,1.62),.014,'bronze',n=4)
p.draw('Gattamelata',0,0,0)
town.reserve(-5.9,20.,7.4,9.6,0.)

group('14  •  Città')


def ragione():
    """The hall of the medieval law courts: two storeys of loggias under a roof like the keel of a ship."""
    b = city_parts()
    q = Plot(b)
    w, l = 8.1, 2.8
    q.block(0,0,.3,w,l,3.6,'Intonaco crema')
    for k,f,span,y in lati(q,w,l,True):
        n = round(span/.34)
        for i in range(n):
            u = ((i+.5)/n-.5)*span
            arch(f,u,y-.012,.06,.24,.62,.12,'Portico buio',6)
            arch(f,u,y-.012,.86,.2,.5,.1,'Portico buio',6)
        for z in (.76,1.46,2.06):
            f.block(0,y-.03,z,span+.1,.08,.07,'Istria')
        for i in range(max(2,n//5)):
            quad(f,((i+.5)/max(2,n//5)-.5)*span,y-.02,1.64,.13,.26,'smoke')
    # The hull rises steeply and rounds off towards the ridge.
    m = 9
    rows = []
    for i in range(m+1):
        a = pi/2*i/m
        c, h = cos(a)**.8, sin(a)
        rows.append([(s*(w/2+.08-1.15*(1-c)),t*(l/2+.08)*c,2.1+1.95*h) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))])
    rings(q,rows,'Piombo')
    for i in range(24):
        u = ((i+.5)/24-.5)*(w-1.)
        for s in (-1,1):
            pts = [(u,s*((l/2+.1)*cos(pi/2*j/m)**.8),2.13+1.95*sin(pi/2*j/m)) for j in range(m+1)]
            for e,o in zip(pts,pts[1:]):
                q.tube(e,o,.024,'Piombo chiaro',n=3)
    for s in (-1,1):
        lathe(q,s*(w/2-1.1),0,[(3.98,.12),(4.3,.1),(4.36,.16),(4.4,.02)],'Istria',6)
    return b


def specola():
    """The observatory in the old castle tower: brick with battlements, and white rooms for the telescopes on top."""
    b = city_parts()
    q = Plot(b)
    q.block(0,0,1.6,1.5,1.5,4.8,'Cotto scuro')
    q.block(0,0,4.02,1.72,1.72,.12,'Istria')
    for k,f,span,y in lati(q,1.72,1.72,True):
        for i in range(5):
            f.block((i-2)*.39,y+.05,4.2,.22,.1,.26,'Cotto')
        for z in (1.,2.1,3.2):
            quad(f,0.,y+.1,z,.2,.34,'smoke')
    lathe(q,0,0,[(4.08,.66),(4.86,.66),(4.86,.74),(4.94,.74),(4.94,.5),(5.3,.5),(5.36,.42),(5.56,.2),(5.6,.03)],'Intonaco bianco',8,pi/8)
    for i in range(8):
        f = Plot(q,0,0,0,i*pi/4)
        finestrone(f,0.,-.612,4.2,.26,.54,'Istria','cool',.03,6)
    q.block(1.7,.4,.4,2.4,1.5,2.4,'Intonaco ocra')
    falde(Plot(q,1.7,.4,0.,pi/2),1.5,2.4,1.6,.3,'Coppo','Intonaco ocra')
    return b


in_piano(ragione(),*luogo(-15.6,.4555),-.16,.84,name='Palazzo della Ragione',haze=.1,flood=.4)


def campanile(h, w, tip='cono', wall='Cotto'):
    """A square brick bell tower with an open belfry under a cone, a pyramid or an onion."""
    b = city_parts()
    q = Plot(b)
    q.block(0,0,.36*h,w,w,.72*h,wall)
    for z in (.24,.48,.7):
        q.block(0,0,z*h,1.06*w,1.06*w,.05,'Istria')
    q.block(0,0,.79*h,.94*w,.94*w,.18*h,wall)
    q.block(0,0,.885*h,1.12*w,1.12*w,.07,'Istria')
    for k,f,span,y in lati(q,.94*w,.94*w,True):
        for s in (-1,1):
            finestrone(f,s*.2*w,y,.725*h,.22*w,.13*h,'Istria','reveal',.03,6)
        quad(f,0.,y-.04*w,.33*h,.12*w,.07*h,'reveal')
        quad(f,0.,y-.04*w,.56*h,.12*w,.07*h,'reveal')
    z = .885*h+.03
    if tip == 'cono':
        lathe(q,0,0,[(z,.46*w),(z+.05*h,.46*w),(z+.05*h,.42*w),(z+.24*h,.02)],'Cotto rosato',8,pi/8)
    elif tip == 'piramide':
        lathe(q,0,0,[(z,.76*w),(z+.17*h,.02)],'Piombo',4,pi/4)
    elif tip == 'merli':
        for k,f,span,y in lati(q,1.12*w,1.12*w,True):
            for i in range(4):
                u = (i-1.5)*.28*w
                polygon(f,[(u-.09*w,z),(u+.09*w,z),(u+.09*w,z+.22*w),(u,z+.12*w),(u-.09*w,z+.22*w)],y,.06*w,wall)
    else:
        lathe(q,0,0,[(z,.4*w),(z+.07*h,.4*w),(z+.07*h,.46*w),(z+.11*h,.5*w),(z+.15*h,.34*w),(z+.19*h,.1*w),(z+.25*h,.02)],'Piombo',8,pi/8)
    return b


town.put(campanile(4.9,.86,'merli','Cotto scuro'),*luogo(-12.3,.4495),.2,name='Torre degli Anziani',haze=.17)
in_piano(specola(),*luogo(-20.2,.461),.3,.92,name='Specola',haze=.08,flood=.3)
town.put(bd.domed(3.4,2.2,wall='cream',cap='slate',portico=False),*luogo(-18.4,.4475),.2,name='Duomo',haze=.18)
for name,u,top,h,w,tip,haze in (('San Francesco',-9.6,.4405,4.5,.8,'cono',.26),('Eremitani',-13.4,.4335,3.6,.66,'piramide',.38),
        ('Santa Sofia',1.1,.4385,4.4,.8,'cono',.28),('Ognissanti',12.4,.442,4.7,.84,'cipolla',.24),
        ('San Gaetano',-5.9,.4325,3.4,.62,'cipolla',.4),('San Massimo',8.9,.4345,3.8,.68,'cono',.36)):
    town.put(campanile(h,w,tip),*luogo(u,top),.3,name=name,haze=haze)
for u,top,h,w in ((14.6,.4335,2.2,2.),(15.9,.435,2.7,1.3),(17.1,.4325,1.9,2.1)):
    town.put(bd.skyscraper(h,w,.9,style='slab',pitch=.24,storey=.26),*luogo(u,top),.3)
red = bd.skyscraper(4.1,1.05,.8,style='ribbon',tone='b5402f',pitch=.24,storey=.28,podium=False)
red.vs = [(x+.17*z,y,z) for x,y,z in red.vs]
town.put(red,*luogo(19.4,.434),.2,name='Net Center',haze=.3)
town.avenue([(-19.4,14.),(-14.6,28.),(-9.,52.),(-6.,90.)],1.2,trees=False)
town.avenue([(10.4,24.),(14.,40.),(20.,74.)],1.2,trees=False)


def quartiere(x, d):
    r = town.rng.random()
    if d < 48:
        return 'old' if r < .52 else 'quarter' if r < .94 else 'park'
    if d < 74:
        return 'quarter' if r < .46 else 'old' if r < .6 else 'park' if r < .73 else 'villas'
    return 'villas' if r < .5 else 'estate' if r < .62 else 'industry' if r < .72 else 'park'


town.fill(quartiere,walls=('f3dfb6','eac68c','f0d79c','e2b196','d99c78','f2e8d4','dccfba'),
          roofs=('bd7049','a95f3f','c98158','93543c'),roof=('hip','gable','hip'),old=('gable','hip','gabled'),rise=.18,
          lamps=0,glow=1.2,lit=.34,cypress=.16,pines=.08,slabs=(4,5,6,7),apron=.5)


# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Pianura, laguna e Dolomiti')
bd.air(day='9dbcdc',evening='b3a4c6')
land = bd.plain('Pianura veneta',7,near=100.,far=168.,level=town.base(100.)-.05,top=.4075,haze=(.34,.64),paint=60.,fill=False)
land.fill(kinds=lambda x,d: 'field' if x > 6. and d > 108. else land.farmland(x,d),paving='93905a',lamps=0,glow=.12,leafy=.42,cypress=.4,
          roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e'))
bd.water('Laguna',near=160.,far=190.,level=land.base(160.)+.06,top=.4015,left=7.4,right=34.,deep='3f7d98',haze=(.1,.3),glitter=0)
bd.mountains('Dolomiti',[(-40,2.2),(-31,2.5),(-26,2.9),(-23.4,2.5),(-21.2,3.1),(-19.4,2.6),(-17.6,3.2),(-16.3,2.7),(-14.4,3.),(-12.6,2.3),
    (-10.8,2.6),(-9.2,2.),(-7.4,2.2),(-5.8,1.5),(-4.,1.55),(-2.,1.),(.4,.9),(3.,.5),(6.,.2),(8.,-.3),(11.,-1.6),(40,-2.)],
    d=196.,foot=.4085,haze=.66,sky=.2,rugged=.6,snow=1.9,rock=('c6bcc4','9d98a8'),treeline=.12,seed=5,detail=.7)


# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Giardini e viali')
r = Random(1545)


def via_at(d):
    return linea([(q[1],q[0]) for q in via],d)


def libero(x, d, side):
    """True beside the streets. side says on which side of the middle street a garden lies."""
    k = grande(d)
    if side and side*(x-via_at(d)) < 1.02*k:
        return False
    s, t = (x-3.4)*.656-(d+15.9)*.755, (x-3.4)*.755+(d+15.9)*.656
    return s < -1. or abs(t) > 1.72*k


def giardino(grid, side, s0, s1, t0, t1, n, h=(1.45,2.1), kinds=('albero',)*5+('cipresso','magnolia'), lawn='Orto'):
    """A green strip between two streets with its trees."""
    m = 10
    lo = []
    for i in range(m+1):
        t, s = t0+(t1-t0)*i/m, s0
        while s < s1 and not libero(*grid(s,t),side):
            s += .06
        lo.append((s,t))
    for (a,t),(b,e) in zip(lo,lo[1:]):
        corners = [grid(a,t),grid(s1,t),grid(s1,e),grid(b,e)]
        area = sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(corners,corners[1:]+corners[:1]))
        aiuola(corners if area > 0 else corners[::-1],.03,lawn)
    for i in range(n):
        for _ in range(12):
            s, t = s0+(s1-s0)*(i+r.random())/n, r.uniform(t0+.2,t1-.2)
            x, d = grid(s,t)
            k = grande(d)
            if plots.fits(x,d,.9*k,.9*k) and libero(x,d,side) and abs(x) < lens.reach(d)+1. and d > -50.:
                verdi.append((x,d,k*r.uniform(*h),r.choice(kinds)))
                plots.reserve(x,d,.8*k,.8*k)
                break


def muro(p, a, b, h=.36, w=.1, m='Cotto rosato'):
    l = hypot(b[0]-a[0],b[1]-a[1])
    q = Plot(p,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0]))
    q.block(0,0,h/2,l,w,h,m)
    q.block(0,0,h+.02,l+.04,w+.06,.045,'Istria')


mura = city_parts()
for grid,side,s0,s1,t0,t1,n in ((mezzo,1,.6,42.,.5,5.6,26), (ovest,-1,-7.,30.,3.1,5.4,14), (ovest,-1,-13.,34.,11.,15.6,20),
                                (mezzo,1,1.,44.,11.9,17.4,18), (ovest,-1,-20.,34.,22.2,28.,18), (ovest,-1,-30.,10.,34.4,40.,14),
                                (sud,0,17.6,33.,3.4,8.8,12), (sud,0,3.,34.,23.6,29.4,14)):
    giardino(grid,side,s0,s1,t0,t1,n)
for s in range(14):
    # Garden walls along the left pavement of the corso, with gaps for the gates.
    a, b = mezzo(1.+3.*s,.42), mezzo(3.6+3.*s,.42)
    muro(mura,a,b,.34*grande(a[1]))
for grid,t,s0,s1 in ((ovest,10.9,-13.,24.),(mezzo,11.8,4.4,40.),(ovest,22.1,-20.,20.)):
    n = int((s1-s0)/3.4)
    for i in range(n):
        a, b = grid(s0+3.4*i,t), grid(s0+3.4*i+2.9,t)
        x, d = (a[0]+b[0])/2, (a[1]+b[1])/2
        if plots.fits(x,d,2.6,.2,atan2(b[1]-a[1],b[0]-a[0])) and abs(x-via_at(d)) > 2.6*grande(d):
            muro(mura,a,b,.36*grande(d))
mura.draw('Muri dei giardini',0,0,0)

# The car park behind the cattle market.
p = city_parts()
q = Plot(p,*sud(9.2,6.9),0.,atan2(.6954,.7186))
q.block(0,0,.012,12.6,6.,.024,'Asfalto')
for j in (-1.7,1.7):
    for i in range(15):
        q.block((i-7)*.78,j,.026,.03,1.3,.01,'Istria')
p.draw('Service lane',0,0,0)
for i,s in enumerate((3.4,6.2,9.1,12.,14.8)):
    for t in (4.1,9.6):
        verdi.append((*sud(s+.4*(t > 5),t),r.uniform(1.4,1.8),'albero'))

# A small planted square where via Umberto I leaves.
for x,d,h in ((-20.4,.9,1.5),(-22.2,-.1,1.7),(-24.2,-.6,1.5),(-26.2,-1.4,1.6),(-19.,2.4,1.4)):
    if plots.fits(x,d,.6,.6):
        verdi.append((x,d,h,'albero'))
        plots.reserve(x,d,.6,.6)

# Lime trees on the island, in the gardens of the abbey and around the botanical garden.
for t,k in ((.2,.84),(.5,.74),(.8,.86),(1.16,.84),(1.98,.84),(2.32,.86),(2.62,.7),(2.92,.86),(3.34,.86),(3.6,.8)):
    verdi.append((*ovale(t,7.1*k,3.5*k),r.uniform(1.3,1.65),'albero'))
for u,v in ((13.6,9.4),(12.6,11.2),(14.8,11.4),(13.4,13.),(15.6,9.2),(16.2,12.8),(12.4,14.2),(15.,14.6),(17.2,10.8),(17.6,14.2)):
    x, d, _ = g.point(u,v)
    if plots.fits(x,d,.6,.6):
        verdi.append((x,d,r.uniform(1.3,1.9),'albero' if u < 17 else 'cipresso'))
aiuola([g.point(u,v)[:2] for u,v in ((11.6,8.4),(18.4,8.4),(18.4,15.),(11.6,15.))],.03)
for a,b,h,kind in ((-1.5,-1.,1.5,'magnolia'),(1.4,1.3,2.3,'palma'),(.7,1.9,2.6,'palma'),(1.9,.5,2.,'palma'),(-.2,2.4,2.9,'palma'),
                   (-2.2,.4,1.9,'albero'),(-1.9,2.1,2.2,'albero'),(2.4,2.1,2.3,'albero'),(.9,3.,2.5,'albero'),(-.9,3.2,2.2,'cipresso')):
    verdi.append((orto[0]+a,orto[1]+b,h,kind))


# A planted island where the corso opens into the square, a tram shelter and a row of taxis.
isola = [(5.6,-11.6),(3.9,-13.3),(1.1,-10.6),(1.5,-9.2),(4.4,-8.9)]
cx, cd = sum(q[0] for q in isola)/5, sum(q[1] for q in isola)/5
p = city_parts()
for (a,b),(c,e) in zip(isola,isola[1:]+isola[:1]):
    for k0,k1,z0,z1,m in ((1.,1.,0.,.07,'Istria'),(1.,.93,.07,.07,'Istria')):
        p.face([(cx+(c-cx)*k0,cd+(e-cd)*k0,z0),(cx+(a-cx)*k0,cd+(b-cd)*k0,z0),(cx+(a-cx)*k1,cd+(b-cd)*k1,z1),(cx+(c-cx)*k1,cd+(e-cd)*k1,z1)],m)
p.draw('Aiuola • cordolo',0,0,0)
pts = [(cx+(a-cx)*.93,cd+(b-cd)*.93) for a,b in isola]
area = sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(pts,pts[1:]+pts[:1]))
aiuola(pts if area > 0 else pts[::-1],.06,'Prato inglese')
for x,d,h in ((4.5,-11.,1.35),(2.4,-10.6,1.25),(3.9,-12.3,1.2)):
    verdi.append((x,d,h,'albero'))
p = city_parts()
q = Plot(p,5.3,-14.1,0.,atan2(-.755,.656)+pi)
q.block(0,0,.03,1.5,.42,.06,'Trachite chiara')
q.block(0,-.14,.36,1.3,.03,.5,'cool')
for s in (-1,1):
    q.block(s*.64,0,.33,.03,.3,.6,'Ferro')
q.block(0,.02,.65,1.44,.44,.04,'Piombo')
q.block(0,-.05,.17,.9,.12,.03,'Legno')
p.draw('Fermata del tram',0,0,0)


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
    span.finish()


def palma(x, d, z, h):
    """Arching feathered fronds on a tall stem."""
    span = TreeSpan(x,d,z,crowns,twigs)
    top = xyz(x+.03*h,d,z+.78*h)
    twigs.tube((x,d,z-.1),(x+.03*h,d,z+.78*h),.022*h,'Bark',.017*h,7)
    for j in range(17):
        a, rise = 2.4*j, 1.05-1.5*((j+.5)/17)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        l = .25*h*bosco.uniform(.88,1.1)
        spine = [top+out*l*t+up*l*(rise*t-.9*t*t) for t in (0.,.25,.5,.75,1.)]
        for i in range(12):
            t = (i+.8)/12.2
            k = min(3,int(4*t))
            c = spine[k].lerp(spine[k+1],4*t-k)
            w = l*.34*sin(pi*(.12+.84*t))
            for s in (-1,1):
                e = c+side*s*w+out*w*.55-up*w*.5
                n = out*l*.05
                crowns.face([c-n,e,c+n] if s < 0 else [c+n,e,c-n],felce[(i+j)%4])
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
        albero(x,d,0.,h,r.uniform(.94,1.12),tiglio,*((25,12,.74) if d < -14. else (20,10,.8)))
    elif kind == 'magnolia':
        albero(x,d,0.,h*.9,.8,magnolia,22,11,.76)
    elif kind == 'cipresso':
        cipresso(x,d,0.,h*1.25)
    else:
        palma(x,d,0.,h)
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
group('17  •  Mercato, tram e passanti')


def ombrellone(p, x, d, r, tela, h=.52, turn=0.):
    """A square market umbrella with a valance."""
    q = Plot(p,x,d,0.,turn)
    q.vertical(0,0,0.,h+.2,.014,'Legno',n=5)
    ring = [(-r,-r),(r,-r),(r,r),(-r,r)]
    for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
        q.face([(a,b,h),(c,e,h),(0.,0.,h+.24)],tela)
        q.face([(a,b,h-.06),(c,e,h-.06),(c,e,h),(a,b,h)],tela)
        q.face([(c,e,h),(a,b,h),(0.,0.,h+.22)],'Tela')


def banco(p, x, d, turn, tela, r, w=.95):
    """A stall with a striped awning over crates of fruit."""
    q = Plot(p,x,d,0.,turn)
    for i in (-1,1):
        for j in (-1,1):
            q.block(i*(w/2-.03),j*.24,.26+.03*j,.025,.025,.52+.06*j,'Legno')
    n = 7
    for k in range(n):
        a, b = (w+.1)*(k/n-.5), (w+.1)*((k+1)/n-.5)
        m = 'Tela' if k%2 else tela
        q.face([(a,-.38,.42),(b,-.38,.42),(b,.28,.6),(a,.28,.6)],m)
        q.face([(a,.28,.59),(b,.28,.59),(b,-.38,.41),(a,-.38,.41)],m)
        q.face([(a,-.38,.35),(b,-.38,.35),(b,-.38,.42),(a,-.38,.42)],m)
    q.block(0,-.08,.16,w-.06,.38,.05,'Legno')
    quad(q,0,-.275,.0,w-.06,.17,'Tela')
    for k in range(5):
        for j in range(2):
            q.block((k-2)*.17,-.18+.18*j,.21,.15,.15,.06,r.choice(('e08a2e','e8c23c','c23b2c','5f9a3f','d9532f','8f3560','efe3c4')))


tende = ('Tela','Tela','Tela ocra','Tela','Tela verde','Tela rossa','Tela celeste')
mercato = []


def fuori(x, d, w):
    """True outside the ring road, w metres from the canal."""
    u, v = (x-heart[0])*cos(bearing)+(d-heart[1])*sin(bearing), (d-heart[1])*cos(bearing)-(x-heart[0])*sin(bearing)
    return (u/(outer[0]+w))**2+(v/(outer[1]+w))**2 > 1.


def posto(p, x, d, turn, i, w=3.5):
    if fuori(x,d,w) and plots.fits(x,d,.72,.72):
        if i%3:
            banco(p,x,d,turn,r.choice(('Tela rossa','Tela verde','Tela celeste','Tela ocra')),r)
        else:
            ombrellone(p,x,d,.42,r.choice(tende),turn=turn)
        mercato.append((x,d))


p = city_parts()
# Lanes of stalls in front of the palaces, on the western side and below the abbey.
for i in range(15):
    x = -20.+1.16*i
    if not -9. < x < -5.2:
        posto(p,x,nordest(x)-1.95,.13,i)
for j in range(4):
    for i in range(9):
        x = -19.6+1.12*i+.3*(j%2)
        posto(p,x,nordest(x)-3.5-1.28*j,.13,i+j)
for j in range(5):
    for i in range(7):
        posto(p,*sud(12.6+1.15*i+.3*(j%2),-2.4-1.35*j),.77,i+j,3.5)
p.draw('Mercato',0,0,0)


def tavolini(p, x, d, k, turn, tela):
    """A cafe table with two chairs under a parasol."""
    ombrellone(p,x,d,.3*k,tela,.46*k,turn)
    q = Plot(p,x,d,0.,turn,k)
    lathe(q,0,0,[(.17,.12),(.185,.12)],'Istria',8)
    for s in (-1,1):
        q.block(s*.2,0,.09,.09,.09,.018,'Legno')
        q.block(s*.24,0,.15,.016,.09,.12,'Legno')


def panni_stesi(p, a, b, z, k):
    """Washing on a line."""
    p.tube((*a,z),(*b,z),.006*k,'Ferro',n=3)
    for q in (a,b):
        p.vertical(*q,0.,z+.03,.014*k,'Legno',n=4)
    n = 7
    for i in range(n):
        if r.random() < .84:
            s, e = (i+.16)/n, (i+.86)/n
            u, v = ((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in (s,e))
            h = r.uniform(.15,.27)*k
            m = r.choice(('Tela','Tela','Tela celeste','e8c9c0','Tela rossa','c9d6c4'))
            for pts in ([(*u,z-h),(*v,z-h),(*v,z),(*u,z)],[(*v,z-h),(*u,z-h),(*u,z),(*v,z)]):
                p.face(pts,m)


# Tables along the streets and in the gardens, washing, beds of vegetables.
p = city_parts()
for d in [-13.-1.9*i for i in range(18)]:
    k = grande(d)
    for s in (-1,1):
        x = via_at(d)+s*.6*k
        if r.random() < .3:
            tavolini(p,x,d,k,r.uniform(0.,1.),r.choice(('Tela','Tela ocra','Tela verde')))
orti = []
for i in range(60):
    grid, side, s, t = r.choice(((mezzo,1,r.uniform(1.,34.),r.uniform(1.,5.2)),(ovest,-1,r.uniform(-12.,26.),r.uniform(11.4,15.2)),
                                 (mezzo,1,r.uniform(3.,34.),r.uniform(12.4,17.)),(ovest,-1,r.uniform(-18.,20.),r.uniform(22.8,27.4))))
    x, d = grid(s,t)
    k, a = grande(d), atan2(grid(1.,0.)[1]-grid(0.,0.)[1],grid(1.,0.)[0]-grid(0.,0.)[0])
    if abs(x) > lens.reach(d) or d < -47. or not libero(x,d,side) or not plots.fits(x,d,1.7*k,1.*k,a):
        continue
    plots.reserve(x,d,1.7*k,1.*k,a)
    q = Plot(p,x,d,.03,a,k)
    if i%4 == 0:
        panni_stesi(p,q.point(-.7,0)[:2],q.point(.7,0)[:2],.62*k,k)
    elif i%4 == 1:
        tavolini(p,x,d,k,a,r.choice(('Tela','Tela ocra')))
        lathe(q,0,0,[(.0,.62),(.012,.62)],'Ghiaia',14)
    else:
        q.block(0,0,.01,1.5,.84,.05,'timber')
        for j in range(4):
            orti.append((q,-.66,.66,(j-1.5)*.2,(i+j)%3))
p.draw('Cortili • tavoli e panni',0,0,0)
siepi = Batch([foliage('Siepe '+h,h) for h in ('39592f','5b7f3c','8a9c43','7c4a3c')])
for q,a,b,v,kind in orti:
    for i in range(12):
        c = xyz(*q.point(a+(b-a)*(i+.5)/12,v,.03))
        for j in range(5):
            t = 2.4*j+i
            o, e = xyz(cos(t),sin(t),0)*.075*q.k, xyz(-sin(t),cos(t),0)*.034*q.k
            siepi.face([c,c+o*.6-e+up*.06*q.k,c+o*1.2+up*.08*q.k,c+o*.6+e+up*.06*q.k],(kind+j%2)%4)
siepi.flush('Clipped hedges')


def tram(p, x, d, turn, k):
    """Padua's tram runs on rubber tyres along a single rail."""
    q = Plot(p,x,d,.02,turn,k)
    for i in range(3):
        u = (i-1)*1.02
        q.block(u,0,.21,.94,.3,.27,'Tela')
        q.block(u,0,.24,.945,.306,.13,'smoke' if i%2 else 'cool')
        q.block(u,0,.1,.95,.31,.05,'3f7fae')
        q.block(u,0,.36,.9,.25,.04,'Trachite')
        for s in (-.3,0.,.3):
            q.block(u+s,0,.24,.04,.312,.14,'Tela')
        if i:
            q.block(u-.51,0,.21,.08,.25,.24,'Ferro')
    for s in (-1,1):
        q.block(s*1.5,0,.2,.06,.27,.22,'smoke')
        q.block(s*1.53,0,.09,.05,.28,.08,'Tela')
        for v in (-.1,.1):
            q.block(s*1.565,v,.11,.02,.05,.04,'opal' if s > 0 else 'b43020')
    q.tube((-.1,0,.38),(.12,0,.5),.01,'Ferro',n=3)
    q.tube((.12,0,.5),(-.04,0,.6),.01,'Ferro',n=3)


def auto(p, x, d, turn, k, tone):
    """A small parked car, nose along u."""
    q = Plot(p,x,d,.0,turn,k)
    for sections,m in ((((0,.235,.09,.05),(0,.25,.098,.1),(-.01,.235,.096,.145)),tone),(((-.02,.17,.09,.143),(-.035,.11,.076,.215)),'cool'),
                       (((-.035,.112,.078,.212),(-.036,.1,.07,.226)),tone)):
        rings(q,[[(c+a*w,b*e,z) for a,b in ((-1,-.75),(-.93,-1),(.93,-1),(1,-.75),(1,.75),(.93,1),(-.93,1),(-1,.75))] for c,w,e,z in sections],m)
    for s in (-1,1):
        for v in (-1,1):
            q.tube((s*.15,v*.075,.04),(s*.15,v*.102,.04),.04,'iron',n=7)


def corso_at(s, t):
    """A point on the corso: s metres from the square, t metres to the right of its middle."""
    x, d = 3.4+.656*s, -15.9-.755*s
    k = grande(d)
    return x+.755*t*k, d+.656*t*k, k


p = city_parts()
along = atan2(-.755,.656)
n = 30
for a,b,z,m in ((-1.36,1.36,.02,'Asfalto'),):
    for i in range(n):
        s, e = 42.*i/n, 42.*(i+1)/n
        p.face([(*corso_at(q,t)[:2],z) for q,t in ((s,a),(e,a),(e,b),(s,b))],m)
p.draw('Service lane • corso',0,0,0)
p = city_parts()
for i in range(n):
    s, e = 42.*i/n, 42.*(i+1)/n
    for a,b,z,m in ((-1.62,-1.32,.05,'Trachite chiara'),(1.32,1.74,.05,'Trachite chiara'),(-.5,-.44,.028,'Ferro'),(.44,.5,.028,'Ferro')):
        p.face([(*corso_at(q,t)[:2],z) for q,t in ((s,a),(e,a),(e,b),(s,b))],m)
    if i%2:
        p.face([(*corso_at(q,t)[:2],.027) for q,t in ((s,-.03),(e,-.03),(e,.03),(s,.03))],'Istria')
p.draw('Corso • marciapiedi',0,0,0)
p = city_parts()
x, d, k = corso_at(4.7,-.47)
tram(p,x,d,along+pi,1.05*k)
p.draw('Tram',0,0,0)

paint = ('b8473d','e9dcc4','35506e','d9d9d6','6f8f8a','f2efe8','4a4f57','8b9590','c9a24f')
p = city_parts()
for i in range(15):
    for j,t in ((-1.7,5.2),(1.7,8.6)):
        if r.random() < .8:
            x, d = sud(9.2+(i-7)*.78+.39,6.9-j)
            auto(p,x,d,atan2(.6954,.7186)+pi/2*(1 if r.random() < .5 else -1),1.05,r.choice(paint))
for s,t,flip in ((3.2,.62,0),(18.,.62,0),(22.5,-.66,1),(27.,.66,0),(16.2,-.66,1),(31.,-.62,1)):
    x, d, k = corso_at(s,t*1.32)
    auto(p,x,d,along+(0. if flip else pi),1.15*k,r.choice(paint))
for t,flip in ((.35,0),(1.7,1),(2.3,0),(3.6,1),(4.4,0),(5.4,1),(5.75,0)):
    x, d = ovale(t,*wider(outer,2.5 if flip else 1.85))
    e = ovale(t+.02,*wider(outer,2.5 if flip else 1.85))
    auto(p,x,d,atan2(e[1]-d,e[0]-x)+(pi if flip else 0.),1.05,r.choice(paint))
p.draw('Automobili',0,0,0)

panni = ('b8473d','e9dcc4','35506e','d9a441','6f8f6a','f2efe8','8d5a78','4a4f57','c77f5b','7fb0c4')
gente = Random(59)
passanti = [(x+gente.uniform(-.5,.5),d-gente.uniform(.42,.75),0.,gente.choice((1,2,2,3))) for x,d in mercato]
for _ in range(46):
    a = gente.uniform(0,2*pi)
    passanti.append((*ovale(a,*wider(outer,gente.uniform(.5,1.4))),.02,gente.choice((1,2,2,3))))
for _ in range(30):
    a = gente.uniform(0,2*pi)
    k = gente.uniform(.9,1.02)
    passanti.append((*ovale(a,7.7*k,4.1*k),.02,gente.choice((1,2,2))))
for _ in range(16):
    a = gente.uniform(0,2*pi)
    passanti.append((heart[0]+1.55*cos(a),heart[1]+1.55*sin(a),.09,gente.choice((1,2,2))))
for _ in range(12):
    u, v = gente.uniform(-2.,2.), gente.uniform(-2.6,-1.6)
    passanti.append((*g.point(u,v)[:2],0.,gente.choice((1,2,3))))
strollers('Gente • Prato',61,passanti,panni,.27)
for j,(a,b) in enumerate(((-22.,-10.),(-34.,-22.),(-52.,-34.))):
    folk = []
    for _ in range(13):
        d = gente.uniform(a,b)
        folk.append((linea([(q[1],q[0]) for q in via],d)+gente.uniform(-.5,.5)*grande(d),d,.0,gente.choice((1,2,2,3))))
    for s in range(42):
        for t in (-1.48,1.55):
            x, d, k = corso_at(s,t)
            if a < d < b and gente.random() < .42:
                folk.append((x,d,.05,gente.choice((1,2,2))))
    strollers(f'Gente • strade {j}',70+j,folk,panni,.28*grande((a+b)/2))


# ---------------------------------------------------------------------------------------------------------------------
group('18  •  Luci')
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
for i in range(20):
    t = 2*pi*(i+.5)/20
    x, d = ovale(t,*wider(outer,1.42))
    lampione(p,x,d,1.05,34.,2,bearing+t)
for i in range(4):
    for s in (-1,1):
        t = i*pi/2
        a, b = ovale(t,5.2,2.7)
        lampione(p,a+s*.62*cos(bearing+t+pi/2),b+s*.62*sin(bearing+t+pi/2),.9,24. if s > 0 else 0.)
for i,x in enumerate((-16.4,-13.,-9.8,-4.6,-1.4)):
    lampione(p,x,nordest(x)-.85,1.05,30. if i%2 == 0 else 0.)
for i in range(13):
    for t,off in ((-1.45,0.),(1.5,1.6)):
        x, d, k = corso_at(2.+3.2*i+off,t)
        lampione(p,x,d,1.12*k,(30. if (i+(t > 0))%2 == 0 and i < 10 else 0.))
for i,d in enumerate((-13.4,-17.4,-21.8,-26.4,-31.4,-36.8,-42.4)):
    x, k = linea([(q[1],q[0]) for q in via],d), grande(d)
    lampione(p,x+(.6 if i%2 else -.6)*k,d,1.1*k,40.)
for grid,t,s0,step,count in ((ovest,9.4,-7.,4.4,7),(mezzo,10.2,4.,5.,6),(ovest,20.6,-13.,5.4,5),(mezzo,22.8,8.,6.,4),(sud,10.2,3.6,3.6,5),(sud,22.4,5.,5.,4)):
    for i in range(count):
        x, d = grid(s0+step*i,t)
        if abs(x) < lens.reach(d) and d > -48. and plots.fits(x,d,.3,.3):
            lampione(p,x,d,1.1*grande(d),32. if i%2 == 0 else 0.)
p.draw('Lampioni',0,0,0)
for at,watts,size in lumi:
    lamp('Padova • lampione',xyz(*at),watts,size,'ffc47c')


def illumina(name, q, spots, tint='ffcf98', size=.4):
    """Floodlights in the frame of a building: from (u, v, w) to (u, v, w) with their power."""
    for a,b,power in spots:
        lamp(name+' • proiettore',xyz(*q.point(*a)),power,size,tint,xyz(*q.point(*b)))


illumina('Santa Giustina',g,[((-1.2,-2.4,.3),(-.7,0.,1.7),46.),((1.2,-2.4,.3),(.7,0.,1.7),46.),((2.9,3.4,3.3),(1.,3.8,3.1),18.),
                             ((-2.4,6.4,4.2),(-.6,8.6,4.9),44.),((1.9,6.2,4.4),(.5,8.6,5.),44.),((3.6,10.2,4.6),(2.4,11.9,6.),40.),
                             ((.4,11.2,6.6),(2.,11.9,7.4),20.)])
illumina('Fontana',Plot(city_parts(),*heart,0.,0.),[((.0,-.5,.5),(0.,0.,1.3),6.)],'e8f1ff',.2)
