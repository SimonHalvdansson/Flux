"""Ljubljana. The Triple Bridge and the Franciscan church from the castle hill, below the Kamnik Alps."""
from math import atan2, cos, exp, hypot, log, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 17., 234., 4.7
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, color, foliage

plots = Plots()
paint = Random(1701)
water_level, terrace = -.86, -.44

for name,tone,shade in (
        ('Omet smetana','f6e8cb','dcc49b'), ('Omet rumen','f3d48d','d6ab5e'), ('Omet marelica','efbf92','d09768'),
        ('Omet roza','e8b6a2','c98d7b'), ('Omet siv','ddd4c8','b9ac9c'), ('Omet zelen','cdd5b6','a3ae8a'),
        ('Omet moder','c2ced2','94a5ad'), ('Omet bel','f9f1e2','ddd0bb'),
        ('Štukatura','fcf4e6','e6d9c4'), ('Frančiškani','dd8371','bd5f51'), ('Niša','a94c42','7f3532'),
        ('Granit','a79c92','877b72'), ('Granit svetel','d3c8ba','b3a798'), ('Granit temen','867c77','68605d'),
        ('Kocke','968b82','72685f'), ('Trava','86994f','5d7539')):
    surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Kamen','d8cfbf','ab9f8c'), ('Kamen svetel','eee6d7','cdc2ae'), ('Kamen siv','b9b2a8','8b847b')):
    surface(name,tone,.7,texture=(shade,(2.6,2.8,3.1),.015))
city_bond(material('Kamen'),True)
for name,tone,shade in (('Opeka','b45c43','7c3b2d'), ('Opeka temna','934838','633029'), ('Opeka svetla','c47d5a','975238'),
                        ('Opeka stara','a4705a','6e4539'), ('Opeka rjava','86594b','573a35'), ('Skril','626b76','414a55')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
surface('Baker','8fbba6',.5,.2,('57897a',(3.1,3.3,1.4),.012))
surface('Bron','6f5c47',.42,.5,('3f342a',(3.,3.,2.),.012))
surface('Zlato','edbd5a',.3,.65)
surface('Litina','2f3c39',.45,.35)
surface('Les','7d5236',.6,texture=('513322',(4.,4.,.6),.012))
surface('Platno','fbf3e0',.7)
surface('Krogla','ffe6b0',.3,glow=5.4)
roofs = ('Opeka','Opeka temna','Opeka svetla','Opeka stara','Opeka rjava')
plasters = ('Omet smetana','Omet rumen','Omet marelica','Omet roza','Omet siv','Omet zelen','Omet smetana','Omet moder','Omet bel')


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def soft(t, w):
    """A ramp that starts at zero with a bend of width w."""
    return t if t > 30*w else w*log(1+exp(t/w))


def far(x):
    """The street edge above the north-western bank of the Ljubljanica."""
    return -.7-.95*soft(-x-5.6,1.6)-.13*soft(x-6.,3.)


def near(x):
    """The street edge of the old town."""
    return -9.4-1.02*soft(-x-4.6,1.8)-.2*soft(x-6.,2.5)


def lane(d):
    """Middle of Stritarjeva, the gap that leads down to the bridges."""
    return .35*sin((d+24.)*.11)


def ribbon(p, xs, lo, hi, z, m, sub=1):
    for a,b in zip(xs,xs[1:]):
        for k in range(sub):
            p.face([(x,lo(x)+(hi(x)-lo(x))*t/sub,z) for x,t in ((a,k),(b,k),(b,k+1),(a,k+1))],m)


def bank_wall(p, xs, edge, z0, z1, m):
    for a,b in zip(xs,xs[1:]):
        p.face([(a,edge(a),z0),(b,edge(b),z0),(b,edge(b),z1),(a,edge(a),z1)],m)


group('09  •  Ljubljanica')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .022
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .1
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('235a4e'), color('6da484')


def wave(i, j):
    x = -62.+i*.3
    lo, hi = near(x)-.4, far(x)-.7
    d = lo+(hi-lo)*j/36
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    h = .012*cos(1.9*x-.7*d+t)+.006*sin(4.1*x+1.3*d+.6*t)+.004*sin(2.3*x-6.2*d)
    return xyz(x,d,water_level+h)


grid_mesh('Ljubljanica',414,36,wave,'Fjord')

shore = [-62.+.8*i for i in range(156)]
p = city_parts()
bank_wall(p,shore,lambda x: far(x),terrace,0.,'Kamen')
ribbon(p,shore,lambda x: far(x)-1.1,far,terrace,'Granit')
bank_wall(p,shore,lambda x: far(x)-1.1,water_level-.4,terrace,'Kamen')
p.draw('Nabrežje • zidovi',0,0,0)
p = city_parts()
ribbon(p,shore,far,lambda x: 13.4,0.,'Kocke',3)
ribbon(p,shore,lambda x: -92.,near,0.,'Kocke',5)
p.draw('Road bed',0,0,0)
p = city_parts()
for a,b in zip(shore,shore[1:]):
    p.face([(b,near(b),water_level-.4),(a,near(a),water_level-.4),(a,near(a),0.),(b,near(b),0.)],'Kamen')
    for edge,s in ((far,1),(near,-1)):
        if (edge is near and -4.2 < a < 4.) or (edge is far and -6.8 < a < 6.):
            continue
        t = atan2(edge(b)-edge(a),b-a)
        q = Plot(p,(a+b)/2,(edge(a)+edge(b))/2+s*.13,0.,t)
        q.block(0,0,.03,hypot(b-a,edge(b)-edge(a))+.01,.34,.1,'Kamen svetel')
p.draw('Nabrežje • robniki',0,0,0)


group('10  •  Tromostovje')
glows = []


def svetilka(p, x, y, z, h=1.1, heads=1, r=.105):
    """Plečnik's lamp: a slender post with one or three opal globes."""
    lathe(p,x,y,[(z,.075),(z+.07,.07),(z+.12,.034),(z+h-.1,.022)],'Litina',6)
    for k in range(heads):
        u, top = (k-(heads-1)/2)*.27, z+h+(.12 if heads > 1 and k == 1 else 0.)
        if heads > 1:
            p.block(x+u/2,y,z+h-.14,abs(u)+.03,.03,.03,'Litina')
        lathe(p,x+u,y,[(top-.12,.03),(top-.08,.8*r),(top,r),(top+.07,.76*r),(top+.105,.25*r)],'Krogla',8)


def stebricek(p, x, y, z, h=.42):
    p.block(x,y,z+h/2,.2,.2,h,'Kamen svetel')
    p.block(x,y,z+h+.02,.27,.27,.06,'Kamen svetel')


def ograja(p, a, b, step=.155, h=.36):
    """A run of Plečnik's balustrade between two posts, from point a to point b."""
    (x,y,z),(X,Y,Z) = a, b
    L = hypot(X-x,Y-y)
    q, k = Plot(p,x,y,z,atan2(Y-y,X-x)), (Z-z)/L
    for lo,hi,w in ((0.,.06,.17),(h-.065,h,.2)):
        q.add([(u,v,k*u+t) for t in (lo,hi) for v in (-w/2,w/2) for u in (0.,L)],
              [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],'Kamen svetel')
    n = max(2,round(L/step))
    for i in range(n):
        u = (i+.5)*L/n
        lathe(q,u,0.,[(k*u+t,r) for t,r in ((.06,.05),(.085,.026),(.15,.056),(.25,.024),(h-.065,.048))],
              'Kamen svetel',5,caps=False)


def most(p, a, b, w, hump=.16, posts=7, lamps=(), heads=1):
    """One of the three bridges, on two arches. Local v runs from a to b."""
    L = hypot(b[0]-a[0],b[1]-a[1])
    q = Plot(p,*a,0.,atan2(a[0]-b[0],b[1]-a[1]))
    def deck(v):
        return .02+hump*4*(v/L)*(1-v/L)
    def soffit(v):
        t = abs(2*v/L-1)
        t = (t-.07)/.79
        return -1.2 if not 0 < t < 1 else -.78+(.62+.5*hump)*sqrt(1-(2*t-1)**2)
    n = 36
    for i in range(n):
        s, t = L*i/n, L*(i+1)/n
        q.face([(-w/2,s,deck(s)),(w/2,s,deck(s)),(w/2,t,deck(t)),(-w/2,t,deck(t))],'Granit')
        q.face([(w/2,s,soffit(s)),(w/2,t,soffit(t)),(w/2,t,deck(t)),(w/2,s,deck(s))],'Kamen')
        q.face([(-w/2,t,soffit(t)),(-w/2,s,soffit(s)),(-w/2,s,deck(s)),(-w/2,t,deck(t))],'Kamen')
        q.face([(-w/2,t,soffit(t)),(w/2,t,soffit(t)),(w/2,s,soffit(s)),(-w/2,s,soffit(s))],'Kamen')
    for s in (-1,1):
        u = s*(w/2-.08)
        for i in range(posts):
            v = L*(.02+.96*i/(posts-1))
            stebricek(q,u,v,deck(v)-.02)
            if i:
                o = L*(.02+.96*(i-1)/(posts-1))
                ograja(q,(u,o+.1,deck(o+.1)),(u,v-.1,deck(v-.1)))
            if i in lamps:
                svetilka(q,u,v,deck(v)+.44,.98,heads)
                glows.append((q.point(u,v,deck(v)+1.45),(1. if i in (lamps[0],lamps[-1]) else 0.)*(1+.3*(heads-1))))
    return q


p = city_parts()
bridges = [((.35,-9.75),(-.15,.45),2.5), ((3.35,-9.75),(5.3,-.35),1.55), ((-2.75,-9.95),(-5.3,-1.2),1.55)]
most(p,*bridges[0],.2,7,(0,2,4,6),3)
for a,b,w in bridges[1:]:
    most(p,a,b,w,.15,7,(0,2,4,6))
p.draw('Tromostovje',0,0,0)


def stairs(p, x, d, turn, s):
    """A flight from the street down to the lower terrace, along the bank wall."""
    q = Plot(p,x,d,0.,turn)
    for i in range(8):
        h = terrace*(i+1)/8
        q.block(s*(.1+.19*i),-.36,(h+terrace-.1)/2,.19,.7,h-terrace+.1,'Granit svetel')
    for i in range(3):
        a, b = .02+i*.55, .02+(i+1)*.55
        ograja(q,(s*a,-.75,terrace*a/1.62),(s*b,-.75,terrace*b/1.62)) if s > 0 else \
            ograja(q,(s*b,-.75,terrace*b/1.62),(s*a,-.75,terrace*a/1.62))
    stebricek(q,-s*.1,-.75,0.)
    stebricek(q,s*1.72,-.75,terrace)


p = city_parts()
stairs(p,6.5,far(6.5),-.06,1)
stairs(p,-6.5,far(-6.5),.5,-1)
for a,b,d in ((-4.4,-1.5,far(0.)),(1.2,4.4,far(0.)),(-1.9,-.95,near(0.)),(1.65,2.55,near(0.))):
    for x in (a,b):
        stebricek(p,x,d+.1,0.)
    ograja(p,(a+.1,d+.1,0.),(b-.1,d+.1,0.))
p.draw('Tromostovje • stopnice',0,0,0)


group('11  •  Prešernov trg')
centre, radius = (.7,3.5), 3.25
p = city_parts()
rings_at = [0.,.5,.62,1.2,1.32,1.9,2.02,2.6,2.72,3.14,radius]
n = 48
for k,(r,R) in enumerate(zip(rings_at,rings_at[1:])):
    for i in range(n):
        a, b = 2*pi*i/n, 2*pi*(i+1)/n
        ray = i%4 == 0
        m = 'Granit svetel' if k%2 or ray else ('Granit','Granit temen')[(i//4+k//2)%2]
        pts = [(centre[0]+q*cos(t),centre[1]+q*sin(t),.02) for q,t in ((r,a),(R,a),(R,b),(r,b))]
        p.face(pts if r else pts[:3],m)
p.draw('Plain',0,0,0)


group('12  •  Frančiškanska cerkev')
church = 2., 8., 0., -.35


def dvokapnica(q, w, l, h, rise, m, wall, over=.12, verge=.08, trim='Štukatura'):
    """A gabled roof with its ridge along u over a body w x l. h is the wall plate."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.07),(s*A,s*-B,e-.07),(s*A,s*-B,e),(-s*A,s*-B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wall)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.07),(s*A,0,top-.07),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],trim)


def kip(q, u, v, w, h, m='Štukatura'):
    """A robed statue, tall h."""
    lathe(q,u,v,[(w,.2*h),(w+.1*h,.19*h),(w+.5*h,.11*h),(w+.68*h,.15*h),(w+.8*h,.06*h)],m,7)
    lathe(q,u,v,[(w+.78*h,.04*h),(w+.84*h,.075*h),(w+.93*h,.075*h),(w+h,.03*h)],m,6)


def disc(q, u, v, w, r, m, n=14):
    q.face([(u+r*cos(2*pi*i/n),v,w+r*sin(2*pi*i/n)) for i in range(n)],m)


def niche(q, u, y, bottom, w, h, figure=.72):
    arch(q,u,y-.012,bottom,w,h,w/2,'Niša',8)
    archivolt(q,u,y-.06,bottom+h-w/2,w/2,w/2,.07,.06,'Štukatura',8)
    for s in (-1,1):
        q.block(u+s*(w/2+.035),y-.03,bottom+(h-w/2)/2,.07,.06,h-w/2,'Štukatura')
    q.block(u,y-.07,bottom-.04,w+.24,.16,.08,'Štukatura')
    kip(q,u,y-.07,bottom,figure*h)


def pilaster(q, u, y, z0, z1, w):
    q.block(u,y-.05,(z0+z1)/2,w,.12,z1-z0,'Štukatura')
    q.block(u,y-.07,z0+.08,w*1.3,.18,.16,'Štukatura')
    q.block(u,y-.065,z1-.17,w*1.12,.16,.05,'Štukatura')
    q.block(u,y-.08,z1-.06,w*1.42,.22,.12,'Štukatura')


def zvonik(t, wall):
    """A square bell tower under a curved copper helm with a lantern."""
    t.block(0,0,2.95,1.42,1.42,5.9,wall)
    for i in (-1,1):
        for j in (-1,1):
            t.block(i*.63,j*.63,2.95,.22,.22,5.9,'Štukatura')
            t.block(i*.58,j*.58,6.42,.18,.18,1.04,'Štukatura')
    for z,w in ((3.7,1.56),(5.84,1.6)):
        t.block(0,0,z,w,w,.12,'Štukatura')
    t.block(0,0,6.42,1.28,1.28,1.04,wall)
    for k in range(4):
        f = Plot(t,0,0,0,k*pi/2)
        arch(f,0,-.652,5.98,.5,.84,.25,'reveal',8)
        archivolt(f,0,-.7,6.57,.25,.25,.06,.05,'Štukatura',8)
        disc(f,0,-.73,5.2,.34,'Štukatura')
        disc(f,0,-.742,5.2,.29,'Omet bel')
        f.block(.05,-.75,5.26,.03,.01,.24,'Litina')
        f.block(.1,-.75,5.2,.18,.01,.03,'Litina')
        for z in (1.2,2.6,4.1):
            arch(f,0,-.722,z,.28,.62,.14,'reveal',6)
    frieze(t,0,0,[(6.94,1.38,1.38),(7.,1.52,1.52),(7.08,1.72,1.72),(7.13,1.68,1.68)],'Štukatura')
    frieze(t,0,0,[(7.13,1.6,1.6),(7.24,1.46,1.46),(7.44,1.28,1.28),(7.62,1.02,1.02),(7.75,.72,.72),(7.82,.56,.56)],'Baker')
    lathe(t,0,0,[(7.82,.25),(8.12,.25)],'Štukatura',8,pi/8)
    for k in range(8):
        f = Plot(t,0,0,0,k*pi/4)
        f.face([(-.06,-.236,7.88),(.06,-.236,7.88),(.06,-.236,8.08),(-.06,-.236,8.08)],'reveal')
    lathe(t,0,0,[(8.12,.33),(8.17,.31),(8.27,.2),(8.36,.1),(8.6,.02)],'Baker',8,pi/8)
    lathe(t,0,0,[(8.58,.02),(8.63,.055),(8.69,.055),(8.74,.02)],'Zlato',7)
    t.block(0,0,8.87,.028,.028,.28,'Zlato')
    t.block(0,0,8.91,.15,.028,.028,'Zlato')


p = city_parts()
c = Plot(p,*church)
for i in range(9):
    v = -1.9+.19*i
    c.block(0,v/2,.025+.05*i,5.3-.12*i,-v,.05,'Kamen svetel' if i%2 else 'Granit svetel')
c.block(0,.4,.24,5.92,.92,.48,'Kamen siv')
c.block(0,.4,1.88,5.72,.8,2.84,'Frančiškani')
for u in (-2.68,-2.24,-.96,.96,2.24,2.68):
    pilaster(c,u,0.,.48,3.06,.24)
c.block(0,.38,3.17,5.9,.96,.22,'Štukatura')
frieze(c,0,.4,[(3.28,5.94,1.),(3.35,6.1,1.16),(3.44,6.26,1.32),(3.5,6.2,1.26)],'Štukatura')
c.block(0,.42,4.42,3.64,.74,1.84,'Frančiškani')
for u in (-1.66,-.86,.86,1.66):
    pilaster(c,u,.05,3.5,5.18,.22)
c.block(0,.4,5.26,3.8,.86,.18,'Štukatura')
frieze(c,0,.42,[(5.34,3.76,.88),(5.41,3.92,1.04),(5.5,4.1,1.2),(5.55,4.04,1.14)],'Štukatura')
polygon(c,[(-1.86,5.55),(1.86,5.55),(0,6.3)],.02,.76,'Frančiškani')
polygon(c,[(-2.04,5.55),(-1.78,5.55),(0,6.26),(0,6.44)],-.12,.98,'Štukatura')
polygon(c,[(1.78,5.55),(2.04,5.55),(0,6.44),(0,6.26)],-.12,.98,'Štukatura')
disc(c,0,.005,5.86,.17,'Štukatura')
disc(c,0,-.004,5.86,.12,'smoke')
c.block(0,.34,6.46,.42,.42,.24,'Štukatura')
kip(c,0,.34,6.58,.86,'Zlato')
for s in (-1,1):
    curve = [(s*(2.86+1.*cos(t)),4.86+1.12*sin(t)) for t in (pi+i*pi/16 for i in range(9))]
    outline = [(s*1.82,3.5),(s*2.86,3.5)]+curve[::-1]+[(s*1.82,4.86)]
    polygon(c,outline if s > 0 else outline[::-1],.12,.42,'Štukatura')
    inner = [(s*1.86,3.56),(s*2.6,3.56)]+[(s*(2.76+.98*cos(t)),4.74+1.06*sin(t)) for t in (1.42*pi,1.3*pi,1.18*pi,1.05*pi)]
    c.face([(u,.108,w) for u,w in (inner if s > 0 else inner[::-1])],'Frančiškani')
    c.tube((s*2.74,.06,3.72),(s*2.74,.6,3.72),.2,'Štukatura',n=10)
    kip(c,s*2.86,.3,3.9,.62)
    niche(c,s*1.6,0.,1.18,.52,1.2)
    c.block(s*.62,-.06,1.2,.16,.2,1.44,'Štukatura')
arch(c,0,-.014,.48,.86,1.52,.43,'Les',10)
archivolt(c,0,-.1,1.57,.43,.43,.13,.1,'Štukatura',10)
for s in (-1,1):
    c.block(s*.495,-.05,1.03,.13,.1,1.1,'Štukatura')
    c.block(s*.22,-.022,1.0,.02,.02,.98,'Niša')
polygon(c,[(-.86,2.16),(.86,2.16),(0,2.5)],-.16,.16,'Štukatura')
niche(c,0,0.,2.46,.44,.58)
niche(c,0,.05,3.78,.62,1.24)
c.block(0,5.05,1.6,5.36,8.6,3.2,'Frančiškani')
c.block(0,5.05,.2,5.5,8.7,.4,'Kamen siv')
c.block(0,5.05,3.1,5.62,8.7,.2,'Štukatura')
dvokapnica(Plot(c,0,5.05,0.,pi/2),8.6,5.62,3.2,1.86,'Opeka','Frančiškani',.1,.05)
flank = Plot(c,0,0,0,pi/2)
for i in range(6):
    v = 1.7+1.02*i
    arch(flank,v,-2.7,1.5,.5,1.2,.25,('cool','curtain','cool')[i%3],8)
    archivolt(flank,v,-2.74,2.45,.25,.25,.06,.05,'Štukatura',8)
    flank.block(v+.51,-2.7,1.72,.2,.08,2.9,'Štukatura')
for s in (-1,1):
    zvonik(Plot(c,s*1.98,8.),'Frančiškani')
c.block(0,11.05,1.5,3.36,3.4,3.,'Frančiškani')
c.block(0,11.05,2.94,3.56,3.6,.16,'Štukatura')
rings(c,[[(u*1.84,11.05+v*1.86,3.) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],
         [(0-.01,9.3,4.62),(.01,9.3,4.62),(.01,11.6,4.62),(-.01,11.6,4.62)]],'Opeka')
p.draw('Frančiškanska cerkev',0,0,0)
plots.reserve(*c.point(0,5.6)[:2],6.1,14.6,church[3],fixed=True)


group('13  •  Hiše')
panes = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber')
attic = ('cool','smoke','honey','cool','amber')


def okno(f, u, y, z, w, h, trim, detail):
    """A casement in the wall v = y."""
    k = .036
    f.face([(u+a*(w/2+k),y-.012,z+b) for a,b in ((-1,-k),(1,-k),(1,h+k),(-1,h+k))],trim)
    f.face([(u+a*w/2,y-.022,z+b) for a,b in ((-1,0),(1,0),(1,h),(-1,h))],paint.choice(panes))
    if detail > 1:
        f.block(u,y-.04,z-.055,w+.15,.08,.04,trim)
        f.block(u,y-.04,z+h+.06,w+.13,.08,.05,trim)
        f.block(u,y-.028,z+h/2,.024,.014,h,trim)
        f.block(u,y-.028,z+.64*h,w,.014,.024,trim)


def frcada(q, u, b, h, k, t, w, f, wall, roof):
    """A gabled dormer on the slope above v = -b. k is the slope, t its place on the way up."""
    v = -b*(1-t)
    z, crest = h+k*(v+b), f+.4*w
    back, far_ = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    q.face([(u-.33*w,v-.012,z+.12*f),(u+.33*w,v-.012,z+.12*f),(u+.33*w,v-.012,z+.94*f),(u-.33*w,v-.012,z+.94*f)],
           paint.choice(attic))
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.05, z+f-.04
    q.face([(u+e,v-.06,o),(u+e,back,o),(u,far_,z+crest+.02),(u,v-.06,z+crest+.02)],roof)
    q.face([(u,v-.06,z+crest+.02),(u,far_,z+crest+.02),(u-e,back,o),(u-e,v-.06,o)],roof)


def dimnik(q, u, v, z0, z1, w=.2):
    q.block(u,v,(z0+z1)/2,w,w*1.25,z1-z0,paint.choice(('Omet bel','Omet siv','brick','Omet smetana')))
    q.block(u,v,z1,w*1.35,w*1.6,.05,'Kamen siv')
    for s in (-1,1):
        q.block(u,v+s*.055,z1+.07,.07,.07,.1,'Opeka temna')


def hisa(p, x, d, z, w, l, h, floors, wall, roof, turn=0., style='gable', rise=None, *, bays=None,
         shop=False, dormers=0, stacks=1, detail=1, trim='Štukatura'):
    """A town house, w x l on plan and h to the eaves. Its front looks towards -v."""
    q = Plot(p,x,d,z,turn)
    s, a, b = h/floors, w/2, l/2
    bays = bays or max(2,round(w/(.86*s)))
    q.block(0,0,h/2,w,l,h,wall)
    for side,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        if facing < .08:
            continue
        span, out = (l,a) if side%2 else (w,b)
        n = max(1,round(span*bays/w)) if side%2 else bays
        f, t = Plot(q,0,0,0,side*pi/2), span/n
        f.block(0,-out,.05*s,span+.02,.05,.1*s,'Kamen siv')
        for j in range(floors):
            for i in range(n):
                u = (i+.5)*t-span/2
                if j == 0 and shop and side == 0:
                    g = paint.choice(('honey','amber','cool','honey','smoke'))
                    k = .36*t
                    f.face([(u-k-.04,-out-.012,.02),(u+k+.04,-out-.012,.02),(u+k+.04,-out-.012,.78*s),(u-k-.04,-out-.012,.78*s)],trim)
                    f.face([(u-k,-out-.022,.05*s),(u+k,-out-.022,.05*s),(u+k,-out-.022,.72*s),(u-k,-out-.022,.72*s)],g)
                else:
                    okno(f,u,-out,(j+.24)*s,min(.42*t,.36*s),.52*s,trim,detail if side == 0 else min(detail,1))
        if floors > 2:
            f.block(0,-out,s*.99,span+.04,.09,.06,trim)
    q.block(0,0,h-.05,w+.1,l+.1,.1,trim)
    rise = rise or min(.5*l,1.5*s)
    top = h+rise
    if style == 'front':
        dvokapnica(Plot(q,0,0,0,pi/2),l,w,h,rise,roof,wall,trim=trim)
        f = Plot(q,0,0,0,0. if cos(turn) > 0 else pi)
        okno(f,0,-b,h+.2*rise,.26*s,.42*s,trim,detail)
        k = 0.
    elif style == 'hip':
        o, k = .1, 2*rise/l
        e = max(.02,a-.9*b)
        base = [(-a-o,-b-o),(a+o,-b-o),(a+o,b+o),(-a-o,b+o)]
        rings(q,[[(u,v,h-.06) for u,v in base],[(u,v,h) for u,v in base],
                 [(-e,-.01,top),(e,-.01,top),(e,.01,top),(-e,.01,top)]],roof)
    elif style == 'mansard':
        k, knee = 0., h+.72*rise
        rings(q,[[(u*(a+m),v*(b+m),t) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                 for t,m in ((h-.05,.12),(h+.02,.1),(knee,-.26))]
                +[[(u*(a-.8*b),v*.01,top) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]],roof)
    else:
        k = 2*rise/l
        dvokapnica(q,w,l,h,rise,roof,wall,trim=trim)
    for i in range(dormers if k else 0):
        width = min(.5*s,.6*w/dormers)
        room = 2*a-1.5*b if style == 'hip' else w*.9
        for g,facing in ((q,cos(turn)),(Plot(q,0,0,0,pi),-cos(turn))):
            if facing > .2:
                frcada(g,((i+.5)/dormers-.5)*room,b,h,k,.24,width,.42*s,wall,roof)
    if k and not dormers and detail > 1 and style == 'gable':
        for u in paint.sample((-.36,-.12,.14,.37),paint.choice((1,2,2,3))):
            v = -b*paint.uniform(.42,.62)
            n = hypot(k,1.)
            for o,m,j in ((.02,'Litina',.17),(.032,paint.choice(('cool','cool','honey')),.135)):
                q.face([(u*w+i_*j,v+t*1.35*j/n-o*k/n,h+k*(v+t*1.35*j/n+b)+o/n) for i_,t in ((-1,-1),(1,-1),(1,1),(-1,1))],m)
    for i in range(stacks):
        u = (.3 if i else -.34)*w*paint.uniform(.7,1.15) if style != 'front' else paint.choice((-.24,.24))*w
        v = paint.uniform(.12,.3)*l if style != 'front' else paint.uniform(-.2,.35)*l
        dimnik(q,u,v,h,top+paint.uniform(.08,.34)*s,.2 if s < .9 else .24)


def vrsta(name, seed, x0, x1, line, w=(2.5,3.8), l=(3.,3.7), h=(2.5,3.3), *, detail=1, shop=False, gaps=.08,
          styles=('gable','gable','hip','gable','front'), skip=None, steep=.52, wings=0., keep=()):
    """Houses side by side along the curve d = line(x), from x0 towards x1."""
    r, p = Random(seed), city_parts()
    x, way, last = x0, 1 if x1 > x0 else -1, (None,None)
    while way*(x1-x) > 0:
        k, m, e = r.uniform(*w), r.uniform(*l), r.uniform(*h)
        t = atan2(line(x+way*1.3+.3)-line(x+way*1.3-.3),.6)
        a = x+way*k/2*cos(t)
        b = line(a)
        if abs(a) > 33.+.1*b:
            break
        x += way*(k*cos(t)+(r.uniform(.9,1.7) if r.random() < gaps else 0.))
        if (skip and skip(a,b,k)) or not plots.fits(a,b,.84*k,.84*m,t):
            continue
        plots.reserve(a,b,k,m,t,fixed=True)
        b += r.uniform(-.28,.28)
        style = r.choice(styles)
        last = r.choice([q for q in plasters if q != last[0]]), r.choice([q for q in roofs if q != last[1]])
        hisa(p,a,b,0.,k,m,e,max(2,round(e/.82)),*last,t,style,
             (steep*(k if style == 'front' else m))*r.uniform(.86,1.1),shop=shop,detail=detail,
             dormers=r.choice((0,0,1,2,2,3)) if style != 'front' else 0,stacks=r.choice((1,1,2,2)))
        if r.random() < wings:
            # A lower wing reaches into the courtyard.
            n, o = r.uniform(1.2,1.7), r.uniform(1.3,1.9)
            u, v = r.uniform(-.5,.5)*(k-n), -(m+o)/2
            u, v = a+u*cos(t)-v*sin(t), b+u*sin(t)+v*cos(t)
            if all(hypot(u-i,v-j) > 1.75 for i,j,_ in keep):
                hisa(p,u,v,0.,n,o+.06,e*r.uniform(.5,.72),2,r.choice(plasters),r.choice(roofs),t,
                     'front',r.uniform(.5,.75),bays=2,stacks=r.choice((0,1)),detail=detail)
    p.draw(name,0,0,0)


def hauptmann(p):
    """The narrow corner house with its bands of coloured tile and a wide flat roof."""
    q = Plot(p,-7.6,1.35,0.,.42)
    q.block(0,0,2.05,2.1,2.3,4.1,'Omet bel')
    for a,span,out in ((0.,2.1,1.15),(-pi/2,2.3,1.05),(pi/2,2.3,1.05)):
        f = Plot(q,0,0,0,a)
        n = 4 if a else 3
        for j in range(5):
            z = .8*j
            for i in range(n):
                u = ((i+.5)/n-.5)*span
                if j:
                    okno(f,u,-out,z+.14,.3,.46,'Omet zelen',2)
                else:
                    f.face([(u+b*.26,-out-.02,w) for b,w in ((-1,.04),(1,.04),(1,.62),(-1,.62))],paint.choice(('honey','amber','cool')))
            f.block(0,-out,z+.76,span+.02,.03,.13,'5f8f8c')
            for i in range(9):
                f.block(((i+.5)/9-.5)*span,-out-.02,z+.76,.09,.02,.08,('b5523f','e2b04e','3f6f8f')[i%3])
    q.block(0,0,4.2,2.9,3.1,.1,'Štukatura')
    q.block(0,0,4.27,2.7,2.9,.06,'Skril')
    q.block(.1,.3,4.5,1.2,1.2,.5,'Omet bel')


def urbanc(p):
    """The Centromerkur department store. Its cut corner carries a fan of glass."""
    q = Plot(p,9.4,7.7,0.,-.35)
    plan = [(-.75,-1.95),(1.8,-1.95),(1.8,1.95),(-1.8,1.95),(-1.8,-.9)]
    for z0,z1,o,m in ((0.,3.5,0.,'Omet siv'),(.98,1.08,.05,'Štukatura'),(3.4,3.56,.1,'Štukatura')):
        rings(q,[[(u*(1+o/1.8),v*(1+o/1.9),z) for u,v in plan] for z in (z0,z1)],m)
    rings(q,[[(u*k,v*k,z) for u,v in plan] for z,k in ((3.56,1.04),(4.2,.8),(4.26,.76))],'Skril')
    for (a,b),(e,g) in zip(plan,plan[1:]+plan[:1]):
        L = hypot(e-a,g-b)
        f = Plot(q,(a+e)/2,(b+g)/2,0.,atan2(g-b,e-a))
        n = max(1,round(L/.72))
        for j in range(3):
            for i in range(n):
                okno(f,((i+.5)/n-.5)*L,0.,.14 if j == 0 else 1.2+(j-1)*1.12,.48 if j else .5,.68 if j else .7,'Štukatura',2)
    f = Plot(q,-1.275,-1.425,0.,atan2(-1.05,1.05))
    for i in range(8):
        a, b = pi+i*pi/8, pi+(i+1)*pi/8
        f.face([(0,0,1.16),(.8*cos(a),.8*sin(a),1.02),(.8*cos(b),.8*sin(b),1.02)],'cool' if i%2 else 'honey')
        f.tube((.8*cos(a),.8*sin(a),1.02),(.8*cos(b),.8*sin(b),1.02),.03,'Litina',n=4)
    f.block(0,.3,4.3,.5,.4,.3,'Štukatura')
    kip(f,0,.25,4.42,.6,'Bron')


def union(p):
    """Grand Hotel Union on Miklošičeva, white stucco under a mansard with two green cupolas."""
    q = Plot(p,10.,25.6,town.ground(10.,25.6)-.2,-.3)
    hisa(q,0,0,0.,6.4,4.4,4.5,5,'Omet bel','Skril',0.,'mansard',1.3,bays=9,stacks=3,detail=2)
    for u in (-2.75,2.75):
        q.block(u,-2.1,2.5,1.05,.5,5.,'Štukatura')
        for j in range(4):
            okno(q,u,-2.35,.5+1.05*j,.42,.62,'Kamen svetel',1)
        lathe(q,u,-1.95,[(5.,.62),(5.1,.7),(5.3,.62),(5.6,.44),(5.8,.2),(6.2,.03)],'Baker',10)
    polygon(q,[(-.9,4.5),(.9,4.5),(.6,5.1),(0,5.35),(-.6,5.1)],-2.32,.3,'Štukatura')


def zadruzna(p):
    """Ivan Vurnik's Cooperative Bank: red, white and blue triangles and stripes."""
    q = Plot(p,14.9,20.6,town.ground(14.9,20.6)-.2,-.12)
    q.block(0,0,2.4,4.3,3.,4.8,'c4473a')
    for j in range(6):
        q.block(0,-1.5,.78*(j+1),4.32,.06,.07,'Omet bel')
        q.block(0,-1.5,.78*(j+1)-.12,4.32,.05,.07,'3d5f9b')
    for i in range(7):
        u = (i-3)*.6
        for j in range(5):
            okno(q,u,-1.52,.18+.78*j+.1,.3,.42,'Omet bel',1)
        for s in (-1,1):
            q.block(u+s*.27,-1.52,2.35,.06,.05,4.3,('Omet bel','3d5f9b')[i%2])
        q.face([(u-.28,-1.545,4.5),(u+.28,-1.545,4.5),(u,-1.545,4.76)],'Omet bel')
    for u in (-1.5,1.5):
        q.block(u,-1.6,2.6,.8,.3,3.4,'d8d2ce')
        for j in range(4):
            okno(q,u,-1.755,1.05+.8*j,.5,.5,'c4473a',1)
            q.face([(u-.36,-1.76,1.62+.8*j),(u+.36,-1.76,1.62+.8*j),(u,-1.76,1.8+.8*j)],'3d5f9b')
    q.block(0,0,4.88,4.6,3.3,.16,'Omet bel')
    q.block(0,.2,5.1,3.4,2.2,.34,'Skril')


def nebo():
    """Nebotičnik, the skyscraper of 1933 with its colonnaded lantern."""
    b = city_parts()
    wall = bd.facade('e4d2b4',.3,.42,pane=(.62,.56),lit=.36)
    b.block(0,0,2.,4.2,1.7,4.,wall)
    b.block(0,0,4.04,4.3,1.8,.12,'stone')
    b.block(.7,0,3.1,2.1,2.,6.2,wall)
    b.block(.7,0,6.25,2.24,2.14,.14,'stone')
    b.block(.7,0,6.6,1.7,1.6,.6,wall)
    b.block(.7,0,6.94,1.84,1.74,.1,'stone')
    lathe(b,.7,0,[(6.98,.78),(7.1,.78)],'stone',16)
    for i in range(12):
        a = pi*i/6
        b.vertical(.7+.66*cos(a),.66*sin(a),7.08,7.74,.06,'white',n=5)
    lathe(b,.7,0,[(7.08,.4),(7.72,.4)],'honey',12)
    lathe(b,.7,0,[(7.72,.84),(7.82,.84),(7.86,.64),(8.,.52),(8.04,.1)],'stone',16)
    b.vertical(.7,0,7.9,9.1,.03,'iron',n=4)
    return b


# The square and the streets that leave it.
town = bd.City('Center',911,near=13.4,far=104.,top=.45,level=0.,turn=.32,shrink=.42,cell=(9.6,8.2),
               storey=.62,pitch=.46,haze=(.05,.5),paint=58.)
p = city_parts()
hauptmann(p)
urbanc(p)
union(p)
zadruzna(p)
hisa(p,8.7,1.75,0.,3.6,3.1,3.2,3,'Omet bel','Opeka',-.05,'hip',1.2,bays=5,shop=True,dormers=2,stacks=2,detail=2)
hisa(p,-3.4,9.6,0.,3.3,3.2,3.,3,'Omet rumen','Opeka',-.3,'gable',1.7,bays=4,shop=True,dormers=2,detail=2)
hisa(p,-7.4,6.6,0.,3.4,3.2,3.2,4,'Omet smetana','Opeka temna',.25,'gable',1.6,bays=4,shop=True,dormers=2,detail=2)
hisa(p,-2.9,14.6,0.,3.2,5.4,2.9,3,'Omet marelica','Opeka stara',-.35,'front',1.4,bays=3,stacks=2)
p.draw('Prešernov trg • palače',0,0,0)
for x,d,w,l,t in ((-7.6,1.35,2.1,2.3,.42),(8.7,1.75,3.6,3.1,-.05),(9.4,7.7,3.6,3.9,-.35),(-3.4,9.6,3.3,3.2,-.3),
                  (-7.4,6.6,3.4,3.2,.25),(-2.9,14.6,3.2,5.4,-.35),(10.,25.6,6.6,4.6,-.3),(14.9,20.6,4.4,3.2,-.12),
                  (14.6,17.,3.6,3.,-.12)):
    plots.reserve(x,d,w,l,t,fixed=True)
    town.reserve(x,d,w+.3,l+.3,t)
plots.reserve(*centre,6.6,6.6,fixed=True)
town.reserve(*c.point(0,5.6)[:2],6.6,15.,church[3])
for k in range(9):
    vrsta(f'Hribarjevo nabrežje {k}',300+k,-8.9 if k == 0 else -9.5+k*.4,-46.,lambda x: far(x)+4.4+4.9*k,
          shop=k == 0,skip=lambda x,d,w: d > 11.4,h=(2.7,3.5),detail=2 if k == 0 else 1)
for k in range(3):
    vrsta(f'Petkovškovo nabrežje {k}',340+k,10.7+.6*k,52.,lambda x: far(x)+3.7+4.7*k,
          shop=k == 0,h=(2.5,3.2),detail=2 if k == 0 else 1,skip=lambda x,d,w: k == 2 and 11.5 < x < 17.)


group('14  •  Staro mesto')
def row(k):
    return lambda x: -26.6-6.1*k-.95*soft(-x-11.,3.)-.16*soft(x-8.,3.)


def hrib(x, d):
    """The foot of the castle hill, rising towards the viewer on both sides of the lane."""
    t = min(1.,max(0.,(abs(x)-9.)/4.))
    return .02+.2*soft(row(4)(x)-2.7-d,.3)*t*t*(3-2*t)


# Courtyard trees, kept clear of the wings behind the houses.
yards = [(x,row(k)(x),h) for x,k,h in (
    (4.6,1.45,4.7),(-5.2,2.5,4.9),(8.6,2.55,5.),(-9.4,1.5,4.8),(6.8,3.5,4.9),(-3.9,3.5,4.6),(-14.6,1.5,4.8),(14.2,2.5,5.),
    (-18.,2.5,5.),(20.4,2.55,4.8),(-11.6,3.5,5.),(13.4,3.5,4.9),(-23.6,1.45,4.8))]
stolnica = 21.2, -28.6, -1.36
plots.reserve(*stolnica[:2],7.,13.,stolnica[2],fixed=True)
p = city_parts()
for s,m in ((-1,'Omet smetana'),(1,'Omet bel')):
    hisa(p,s*5.35,-26.6,0.,6.4,4.2,3.3,4,m,'Opeka temna',0.,'hip',1.15,bays=8,dormers=4,stacks=2,detail=2)
    plots.reserve(s*5.35,-26.6,6.4,4.2,fixed=True)
    t = Plot(p,s*2.5,-24.75)
    lathe(t,0,0,[(0,.66),(3.9,.66)],m,12)
    lathe(t,0,0,[(3.72,.72),(3.8,.78),(3.9,.78)],'Štukatura',12)
    lathe(t,0,0,[(3.9,.84),(3.98,.8),(4.24,.72),(4.5,.52),(4.7,.26),(5.1,.05)],'Baker',12)
    lathe(t,0,0,[(5.06,.06),(5.16,.08),(5.4,.01)],'Zlato',6)
p.draw('Kresija in Filipov dvorec',0,0,0)
p = city_parts()
q = Plot(p,*stolnica[:2],0.,stolnica[2],1.02)
for s in (-1,1):
    zvonik(Plot(q,s*1.5,-5.3),'Omet rumen')
q.block(0,.6,1.7,3.9,11.4,3.4,'Omet rumen')
q.block(0,1.9,1.7,6.2,2.8,3.4,'Omet rumen')
q.block(0,-5.35,2.2,2.2,.9,4.4,'Omet rumen')
for w,l,v in ((4.1,11.6,.6),(6.4,3.,1.9)):
    q.block(0,v,3.32,w,l,.18,'Štukatura')
dvokapnica(Plot(q,0,.6,0.,pi/2),11.4,4.1,3.4,1.5,'Opeka','Omet rumen',.08,.05)
dvokapnica(Plot(q,0,1.9),6.3,3.,3.4,1.2,'Opeka','Omet rumen',.08,.05)
for a,o in ((pi/2,1.95),(-pi/2,1.95)):
    f = Plot(q,0,0,0,a)
    for i in range(7):
        u = -4.4+1.42*i
        if abs(u*(1 if a > 0 else -1)-1.9) < 1.5:
            continue
        arch(f,u,-o-.012,1.,.56,1.6,.28,'cool' if i%2 else 'curtain',8)
        archivolt(f,u,-o-.05,2.32,.28,.28,.07,.05,'Štukatura',8)
        f.block(u+.7,-o-.03,1.65,.2,.1,3.3,'Štukatura')
f = Plot(q,0,1.9,0.,pi/2)
arch(f,0,-3.112,1.,.8,1.7,.4,'cool',8)
archivolt(f,0,-3.15,2.3,.4,.4,.08,.05,'Štukatura',8)
lathe(q,0,1.9,[(3.6,1.5),(5.5,1.5)],'Omet rumen',16)
lathe(q,0,1.9,[(5.36,1.58),(5.5,1.66),(5.58,1.64)],'Štukatura',16)
for i in range(8):
    arch(Plot(q,0,1.9,0.,i*pi/4+pi/8),0,-1.49,4.7,.3,.62,.15,'cool',6)
lathe(q,0,1.9,[(5.58,1.56)]+[(5.58+1.75*sin(t),1.54*cos(t)) for t in (.25,.5,.75,1.,1.2,1.35)],'Baker',16)
lathe(q,0,1.9,[(7.26,.36),(7.8,.34)],'Štukatura',8)
lathe(q,0,1.9,[(7.8,.44),(7.9,.4),(8.05,.2),(8.35,.03)],'Baker',8)
lathe(q,0,1.9,[(8.3,.03),(8.38,.08),(8.46,.08),(8.6,.01)],'Zlato',6)
p.draw('Stolnica sv. Nikolaja',0,0,0)
for k in range(6):
    for s in (-1,1):
        vrsta(f'Staro mesto {k}',400+10*k+s,lane(row(k)(0.))+s*(1.5 if k else 8.7),s*46.,row(k),(2.6,4.),(3.3,4.2),(2.4,3.5),
              detail=2,gaps=.05,skip=lambda x,d,w: (x > 9. and d > -36.) or (k == 5 and abs(x) > 9.8),steep=.6,wings=.42,keep=yards)
for edge in (-9.,32.):
    def slope(i, j):
        x = edge-.5*i
        d = row(4)(x)-2.5-.5*j
        return xyz(x,d,hrib(x,d))
    grid_mesh('Castle hill',46,30,slope,'Trava')
q = city_parts()
r = Plot(q,3.4,-45.2)
r.block(0,0,2.6,1.1,1.1,5.2,'Omet bel')
for a in (0.,-pi/2,pi/2):
    disc(Plot(r,0,0,0,a),0,-.57,4.7,.32,'Štukatura')
    disc(Plot(r,0,0,0,a),0,-.58,4.7,.27,'2f3c39')
frieze(r,0,0,[(5.2,1.3,1.3),(5.3,1.24,1.24),(5.6,.9,.9),(5.7,.6,.6)],'Skril')
lathe(r,0,0,[(5.7,.24),(6.,.24)],'Štukatura',8)
lathe(r,0,0,[(6.,.34),(6.1,.3),(6.3,.12),(6.6,.02)],'Baker',8)
q.draw('Magistrat • ura',0,0,0)

p = city_parts()
steps = [-9.6-.9*i for i in range(58)]
for d,e in zip(steps,steps[1:]):
    a, b = lane(d) if d < -24 else lane(d)*exp((d+24)*-.2), lane(e) if e < -24 else lane(e)*exp((e+24)*-.2)
    for u,v,m in ((-1.3,-1.1,'Granit svetel'),(-1.1,1.1,'Granit'),(1.1,1.3,'Granit svetel')):
        p.face([(b+u,e,.02),(b+v,e,.02),(a+v,d,.02),(a+u,d,.02)],m)
p.draw('Towpath',0,0,0)


def robba(p, x, d):
    """The fountain of the three Carniolan rivers."""
    q = Plot(p,x,d)
    for i in range(3):
        a = pi/6+i*2*pi/3
        lathe(q,.42*cos(a),.42*sin(a),[(0,.62),(.2,.66),(.26,.66),(.27,.58),(.2,.56)],'Štukatura',12,caps=False)
        disc_ = [(.42*cos(a)+.56*cos(t*pi/6),.42*sin(a)+.56*sin(t*pi/6),.21+.002*i) for t in range(12)]
        q.face(disc_,'Fjord')
        kip(q,.36*cos(a),.36*sin(a),.3,.62)
    frieze(q,0,0,[(.1,.5,.5),(.9,.42,.42),(.95,.5,.5),(1.05,.34,.34),(2.6,.16,.16),(2.75,.01,.01)],'Štukatura')


p = city_parts()
robba(p,lane(-38.),-38.)
p.draw('Robbov vodnjak',0,0,0)


group('15  •  Center in Bežigrad')
town.avenue([(7.2,8.),(11.8,20.),(17.5,36.),(25.,58.),(32.,80.)],1.7)
town.avenue([(-30.,8.),(-19.,24.),(-9.,44.),(0.,70.),(4.,100.)],1.8)
town.put(nebo(),*town.spot(-7.4,.462),.2,name='Nebotičnik',haze=.14,flood=.25)
for s in (-1,1):
    town.put(bd.skyscraper(7.4,2.2,1.7,style='ribbon',crown='slope',tone='7d7f86',pitch=.34,storey=.4,podium=False),
             *town.spot(-14.4+s*1.35,.458),s*.4,name='TR3',haze=.2)
town.put(bd.skyscraper(8.6,1.8,1.4,style='glass',crown='notch',tone='33434f',pitch=.3,storey=.4),
         *town.spot(18.6,.456),.5,name='Kristalna palača',haze=.28)
for u,top,h,style in ((12.2,.462,3.8,'slab'),(13.7,.458,4.6,'slab'),(15.4,.463,3.7,'slab'),(3.5,.46,4.,'glass'),(-10.8,.46,3.4,'stone')):
    town.put(bd.skyscraper(h,1.5,1.2,style=style,pitch=.28,storey=.36),*town.spot(u,top),.3)
town.put(bd.stadium(5.,4.,1.3,masts=0,tone='d5d6d8',roof='e9eaec'),*town.spot(-2.9,.456),.2,name='Stožice',haze=.34)


def district(x, d):
    r = town.rng.random()
    if x < -13-.3*(d-30) and d > 38:
        return 'park' if r < .8 else 'villas'
    if d < 40:
        return 'quarter'
    if d < 66:
        return 'quarter' if r < .54 else 'estate' if r < .66 else 'park' if r < .8 else 'villas'
    return 'villas' if r < .56 else 'estate' if r < .68 else 'industry' if r < .76 else 'park'


town.fill(district,walls=('f3dfba','e8c79a','efe3cc','d9c7ac','e6b99c','d8d3c4','cfd0b8'),
          roofs=('b0563c','9c4936','bd6a49','8a4d3e'),roof=('gable','hip','gable','mansard'),lamps=5,glow=1.5,lit=.34)


group('16  •  Kamniško-Savinjske in Julijske Alpe')
bd.air(day='93b5de',evening='a49cc2')
bd.mountains('Julijske Alpe',[(-40,2.4),(-30,3.),(-24,3.3),(-19,3.1),(-15.5,3.6),(-12,3.4),(-9.8,3.7),(-8.2,3.4),(-7.2,3.7),
    (-6.6,4.35),(-6.25,4.15),(-5.75,5.05),(-5.25,4.3),(-4.9,4.55),(-4.3,3.7),(-3.6,3.2),(-2.8,3.5),(-1.8,3.1),(0,2.8),(8,2.),(40,1.6)],
    d=172.,foot=.453,haze=.49,sky=.12,rugged=.7,snow=3.5,rock=('b9b4bd','8d8a9a'),treeline=.2,seed=4,detail=.7)
bd.mountains('Kamniško-Savinjske Alpe',[(u,h*1.31) for u,h in ((-40,.9),(-14,1.1),(-8,1.3),(-4,1.5),(-1.6,2.1),(-.5,2.9),(.3,3.5),
    (.95,3.),(2.2,2.6),(3.4,2.75),(4.6,3.1),(5.6,3.),(6.3,3.5),(7.,4.2),(7.5,3.9),(8.2,4.45),(8.8,3.95),(9.3,4.05),(10.,4.3),
    (10.7,3.8),(11.3,3.95),(12.4,3.5),(13.,3.2),(13.7,3.65),(14.7,2.8),(15.5,3.3),(16.3,3.95),(17.2,3.5),(18.2,3.85),
    (19.2,3.),(20.5,2.5),(22,2.3),(27,2.2),(34,1.9),(40,1.7))],
    d=158.,foot=.454,haze=.25,sky=.06,snow=4.3,rock=('bbb7ba','86838f'),treeline=.36,seed=9,detail=.9)
woods = '27433b','486040'
bd.hills('Krvavec in Rašica',[(-40,1.6),(-20,1.9),(-9,2.),(-4,2.),(1,2.),(3,2.4),(4.8,3.),(6.4,2.8),(8.5,2.4),(11,2.8),
    (14,2.4),(17,2.9),(21,3.1),(25,2.7),(40,2.2)],d=142.,foot=.453,haze=.32,detail=.6,seed=3,woods=woods)
gora = bd.hills('Šmarna gora',[(-40,.5),(-12,.6),(-8,.8),(-6,1.3),(-4.6,2.3),(-3.4,3.1),(-2.7,2.8),(-2.1,2.5),(-1.2,3.25),
    (-.3,2.7),(1.3,1.5),(3.,.9),(8,.7),(40,.6)],d=128.,foot=.452,haze=.2,detail=.6,seed=6,woods=woods)
roznik = bd.hills('Rožnik',[(-40,2.7),(-30,3.),(-24,3.3),(-20,2.7),(-16.5,3.1),(-13,2.4),(-11,1.6),(-9,.9),(-7.4,.4),(0,-.2),(40,-.3)],
    d=112.,foot=.453,haze=.14,canopy=.14,detail=.6,seed=8,woods=('2f4b36','587039'))
bd.put(bd.church(1.15,2,wall='white',head='onion',nave=.9),'Sveta Marija',*gora.crest(-1.2),1.1,haze=.16,paint=True)
bd.put(bd.church(.9,1,wall='white',head='spire',nave=.8),'Cankarjev vrh',*roznik.crest(-16.5),.8,haze=.12,paint=True)


group('17  •  Plečnikove tržnice')
market = Random(88)


def senca(p, x, y, r=.5, h=.86, m='Platno', z=0.):
    """A parasol."""
    p.vertical(x,y,z,z+h,.018,'Litina',n=4)
    lathe(p,x,y,[(z+h-.2,r),(z+h-.15,r),(z+h,.03)],m,8,pi/8,caps=False)


def miza(p, x, y, a, z=0.):
    q = Plot(p,x,y,z,a)
    q.vertical(0,0,0,.17,.02,'Litina',n=4)
    q.vertical(0,0,.16,.18,.13,'Štukatura',n=8)
    for s in (-1,1):
        q.block(s*.24,0,.1,.12,.12,.02,'Les')
        q.block(s*.29,0,.17,.02,.12,.14,'Les')


def stojnica(p, x, y, a, m):
    """A market stall with a gabled canopy."""
    q = Plot(p,x,y,0.,a)
    q.block(0,0,.14,.86,.42,.28,'Les')
    for i in range(6):
        q.block((i-2.5)*.14,0,.31,.12,.36,.07,market.choice(('c8452f','e4a23a','6f9a3f','f1d9a0','8a3f5c','e06f3a')))
    for u in (-.42,.42):
        for v in (-.26,.26):
            q.block(u,v,.34,.025,.025,.68,'Štukatura')
    frieze(q,0,0,[(.62,1.02,.72),(.67,1.02,.72),(.86,1.02,.02)],m)


def trznica(p, x0, x1):
    """Plečnik's market hall: a colonnade towards the square, closed towards the river."""
    def line(x):
        return near(x)-1.7
    n = max(1,round((x1-x0)/2.9))
    for i in range(n):
        a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n
        L, t = hypot(b-a,line(b)-line(a)), atan2(line(b)-line(a),b-a)
        q = Plot(p,(a+b)/2,(line(a)+line(b))/2,0.,t)
        q.block(0,.25,.5,L,1.05,1.,'Kamen svetel')
        q.block(0,-.55,.03,L,.8,.06,'Granit svetel')
        for j in range(5):
            u = ((j+.5)/5-.5)*L
            q.vertical(u,-.76,.06,.92,.07,'Štukatura',.058,n=7)
            q.block(u,-.76,.95,.2,.2,.07,'Štukatura')
            g = u+.5*L/5
            if j < 4:
                q.face([(g+s*.19,-.29,z) for s,z in ((-1,.08),(1,.08),(1,.72),(-1,.72))],market.choice(('honey','amber','cool','honey')))
            q.face([(u+s*.12,-.745,z) for s,z in ((-1,1.26),(1,1.26),(1,1.5),(-1,1.5))],market.choice(('cool','smoke','honey')))
        q.block(0,-.04,1.06,L+.02,1.7,.14,'Kamen svetel')
        q.block(0,.02,1.36,L,1.5,.5,'Omet bel')
        dvokapnica(q,L+.02,1.5,1.6,.42,'Opeka stara','Omet bel',.12,0.)


p = city_parts()
trznica(p,8.6,14.3)
trznica(p,17.8,38.)
q = Plot(p,6.9,-11.5,0.,-.03)
q.block(0,.1,.62,1.5,1.1,1.24,'Kamen svetel')
q.block(0,-.2,.04,1.9,1.7,.08,'Granit svetel')
for i in range(4):
    q.vertical((i-1.5)*.46,-.84,.08,1.2,.075,'Štukatura',.06,n=7)
q.block(0,-.2,1.3,1.8,1.6,.16,'Kamen svetel')
dvokapnica(Plot(q,0,-.2,0.,pi/2),1.6,1.8,1.38,.45,'Opeka stara','Kamen svetel',.06,.06)
q.face([(s*.3,-.46,z) for s,z in ((-1,.08),(1,.08),(1,.9),(-1,.9))],'honey')
for i in range(6):
    for j in range(4):
        x, d = 9.6+1.5*i+market.uniform(-.1,.1), -15.6-1.45*j-.2*i+market.uniform(-.1,.1)
        stojnica(p,x,d,-.12,market.choice(('b8402f','Platno','3f6f52','Platno','c9862f')))
p.draw('Plečnikove tržnice',0,0,0)


def zmaj(p, x, y, z, turn, k):
    """One of the four copper dragons."""
    q = Plot(p,x,y,z,turn,k)
    spine = [(.75,.1,.03),(.55,.1,.07),(.3,.24,.13),(.02,.42,.19),(-.16,.68,.15),(-.24,.92,.09),(-.34,1.06,.1),(-.56,1.02,.05)]
    for (a,b,r),(e,g,s) in zip(spine,spine[1:]):
        q.tube((0,a,b),(0,e,g),r,'Baker',s,n=6)
    for s in (-1,1):
        q.tube((s*.1,-.1,.5),(s*.16,-.28,.02),.06,'Baker',.04,n=5)
        wing = [(s*.08,.05,.62),(s*.5,.2,1.32),(s*.92,.42,1.2),(s*.74,.44,.86),(s*.5,.4,.72),(s*.3,.3,.5)]
        q.face(wing,'Baker')


def prek(x):
    """The point on both banks where a bridge at x crosses the river square on."""
    t = atan2(far(x+.5)-far(x-.5),1.)
    a, d = x, near(x)
    while d < far(a):
        a, d = a-.05*sin(t), d+.05*cos(t)
    return (x,near(x)-.15), (a,d+.15)


p = city_parts()
a, b = prek(16.)
q = most(p,a,b,2.7,.12,2)
L = hypot(b[0]-a[0],b[1]-a[1])
for s in (-1,1):
    for v,t in ((.25,0.),(L-.25,pi)):
        q.block(s*1.27,v,.42,.62,.9,.8,'Kamen svetel')
        q.block(s*1.27,v,.85,.74,1.02,.08,'Kamen svetel')
        zmaj(q,s*1.27,v,.88,t,.95)
    for v in (.3*L,.5*L,.7*L):
        svetilka(q,s*1.27,v,.5,.8,1,.08)
a, b = prek(-13.5)
q = most(p,a,b,2.5,.08,7)
L = hypot(b[0]-a[0],b[1]-a[1])
for s in (-1,1):
    for i in range(1,6):
        v = L*(.02+.96*i/6)
        q.vertical(s*1.17,v,.4,1.42,.075,'Kamen svetel',.06,n=8)
        q.block(s*1.17,v,1.45,.2,.2,.07,'Kamen svetel')
        lathe(q,s*1.17,v,[(1.48,.04),(1.54,.11),(1.62,.11),(1.7,.03)],'Kamen svetel' if i%2 else 'Krogla',7)
p.draw('Zmajski in Čevljarski most',0,0,0)


group('18  •  Pesnik in kavarne')
p = city_parts()
q = Plot(p,5.1,3.3,0.,-.35,1.12)
lathe(q,0,0,[(0,1.),(.08,1.),(.081,.84),(.16,.84),(.161,.68),(.24,.68)],'Granit svetel',20)
q.block(0,.05,.62,.78,.66,.78,'Kamen siv')
q.block(0,.05,1.03,.9,.78,.07,'Kamen siv')
for a,o in ((0.,.3),(pi/2,.41),(-pi/2,.41)):
    Plot(q,0,.05,0.,a).block(0,-o-.03,.64,.44,.03,.34,'Bron')
lathe(q,-.08,-.05,[(1.06,.17),(1.16,.19),(1.5,.13),(1.74,.17),(1.84,.13),(1.89,.05)],'Bron',9)
lathe(q,-.08,-.06,[(1.87,.05),(1.94,.085),(2.04,.085),(2.1,.03)],'Bron',7)
q.block(.16,.22,1.36,.4,.34,.62,'Kamen siv')
lathe(q,.18,.2,[(1.66,.2),(1.76,.19),(1.92,.1),(2.04,.13),(2.12,.05)],'Bron',8)
lathe(q,.18,.17,[(2.1,.04),(2.16,.07),(2.24,.07),(2.29,.02)],'Bron',6)
q.tube((.14,.15,2.05),(-.05,.0,2.3),.035,'Bron',.025,n=5)
p.draw('Prešernov spomenik',0,0,0)

p, r = city_parts(), Random(61)
cafes = [(x,far(x)+1.25,r.uniform(0,3)) for x in (-10.,-11.1,-12.2,-15.3,-16.4,-17.5,-21.,-22.1,-23.2,-24.3)]
cafes += [(x,far(x)+1.,r.uniform(0,3)) for x in (12.4,13.5,18.6,19.7,20.8,24.)]
cafes += [(x,near(x)-o,r.uniform(0,3)) for x in (-9.5,-10.7,-11.9,-14.6,-15.8,-17.,-20.4,-21.6) for o in (1.5,2.7)]
cafes += [(-5.6,4.3,.2),(-4.6,5.2,.8),(-6.3,3.4,.4)]
cafes += [(lane(d)+s*.86,d,1.) for s,d in ((1,-29.6),(1,-30.8),(-1,-32.4),(-1,-41.8),(-1,-43.),(1,-47.6),(1,-48.8))]
for x,d,a in cafes:
    senca(p,x,d,.52,.88,r.choice(('Platno','Platno','Platno','b8402f','Platno')))
    miza(p,x-.02,d-.06,a)
    miza(p,x+r.choice((-.55,.55)),d+r.uniform(-.2,.2),a+1.2)
p.draw('Kavarne',0,0,0)


def ladja(p, x, d, turn, L, hull, cover):
    """A tour boat with a canvas canopy."""
    q = Plot(p,x,d,water_level,turn)
    form = [(-.5,.62),(-.42,.86),(-.2,1.),(.1,1.),(.3,.82),(.42,.5),(.5,.06)]
    def ring(k, z):
        side = [(u*L*(1-.03*(1-k)),w*.155*L*k,z+.05*max(0.,u)**2*4) for u,w in form]
        return [(u,-w,z) for u,w,z in side]+[(u,w,z) for u,w,z in side[::-1]]
    rings(q,[ring(.74,-.12),ring(.95,.08),ring(1.,.2)],hull,False)
    rings(q,[ring(1.,.2),ring(1.04,.23),ring(.92,.23)],'Štukatura',False)
    q.face(ring(.9,.13),'Les')
    for i in range(5):
        q.block((-.34+.13*i)*L,0,.2,.05*L,.2*L,.09,'Les')
    if cover:
        for i in range(4):
            for s in (-1,1):
                q.block((-.42+.2*i)*L,s*.13*L,.42,.02,.02,.5,'Štukatura')
        rings(q,[[(a*.36*L-.11*L,b*w,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
                 for z,w in ((.66,.16*L),(.7,.165*L),(.78,.05*L))],cover)
    for i,m in enumerate(('d0402f','3d5f9b','Omet bel')):
        q.block(-.56*L,0,.42+.06*i,.22,.012,.06,m)
    q.vertical(-.5*L,0,.2,.62,.012,'Štukatura',n=4)


p = city_parts()
for x,o,L,hull,cover in ((9.6,.42,3.,'2f5a48','Platno'),(-9.2,.44,2.8,'7d3b2c','Platno'),(20.6,.3,3.2,'34506b','Platno'),
                         (-18.4,.55,2.6,'2f5a48','Omet zelen'),(6.6,.72,1.5,'8a5a3a',None),(-15.4,.76,1.5,'8a5a3a',None)):
    d = near(x)+(far(x)-1.1-near(x))*o
    ladja(p,x,d,atan2(far(x+.5)-far(x-.5),1.)+(pi if L < 2.9 else 0.),L,hull,cover)
p.draw('Ladjice',0,0,0)


def kavalir(p, x, d, turn):
    """The small green electric cart that gives free rides in the old town."""
    q = Plot(p,x,d,.02,turn)
    q.block(0,0,.13,.76,.29,.14,'4f9a56')
    q.block(0,0,.27,.7,.26,.16,'cool')
    q.block(0,0,.365,.8,.31,.035,'Omet bel')
    for u in (-.34,0.,.34):
        q.block(u,0,.27,.035,.275,.17,'4f9a56')
    for u in (-.25,.25):
        q.tube((u,-.155,.06),(u,.155,.06),.06,'Litina',n=8)


p = city_parts()
for x,d,turn in ((lane(-20.6)-.45,-20.6,pi/2),(lane(-50.2)-.5,-50.2,-pi/2),(12.6,far(12.6)+1.6,-.1),(-12.8,far(-12.8)+1.5,.75)):
    kavalir(p,x,d,turn)
p.draw('Kavalir',0,0,0)


group('19  •  Topoli, vrbe in kostanji')
crowns = Batch([foliage('Listje '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f')])
twigs, wood = city_parts(), Random(5150)
linden, poplar, willow, chestnut, birch = (0,1,2,3), (1,10,2,3), (5,6,7,8), (0,1,10,3), (10,3,4,7)


def sprig(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def drevo(x, d, z, h, spread=1., shade=linden, sprigs=18, n=9, leaf=1.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        sprig(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def topol(x, d, z, h):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.8*h),.02*h,'Bark',.004*h,5)
    for j in range(58):
        t, a = (j+.5)/58, 2.4*j
        w = h*.085*min(1.,3.4*(t+.08))*(1.08-t)**.55
        sprig(xyz(x+w*cos(a),d+w*sin(a),z+h*(.09+.85*t)),h*.066*(1.15-.6*t),h*.085,poplar,8)
    span.finish()


def vrba(x, d, z, h, lean=0.):
    """A weeping willow. The strands hang almost to the water."""
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+lean*h*.5, d-.06*h
    twigs.tube((x,d,z-.05),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(18):
        a, w = 2.4*j, h*.32*sqrt((j+.5)/18)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.014*h,'Bark',.005*h,4)
        sprig(xyz(*c),.13*h,.1*h,willow,8)
    for j in range(96):
        a, w = 2.4*j+wood.uniform(-.2,.2), h*wood.uniform(.16,.46)
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.93-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        shade = wood.choice(willow)
        for i in range(wood.randint(7,12)):
            e = q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],shade if i%3 else wood.choice(willow))
            q = e
    span.finish()


def gaj():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


for x,d,h in ((-6.95,-.55,4.3),(7.1,.35,4.5),(-8.1,-1.55,3.7),(8.0,-.15,3.8)):
    topol(x,d,0.,h)
for x,h,o in ((-10.6,2.7,.45),(-14.2,3.,.5),(-19.4,2.9,.5),(9.7,2.7,.5),(13.6,2.9,.5),(19.4,3.,.5),(23.4,2.8,.5)):
    vrba(x,far(x)-o,terrace,h,.1)
for x,d,h in ((6.3,4.5,2.5),(5.7,5.3,2.8),(7.,5.2,2.4)):
    drevo(x,d,0.,h,.72,birch,13,7)
for x in (-13.7,-19.2,-20.1,-26.4,-28.):
    drevo(x,far(x)+1.1,0.,wood.uniform(1.9,2.4))
for x in (11.3,15.2,16.8,22.5,25.6):
    drevo(x,far(x)+.9,0.,wood.uniform(1.8,2.3))
gaj()
for x in (-11.4,-13.1,-18.6,-23.4,-25.8):
    drevo(x,near(x)-1.1,0.,wood.uniform(1.6,2.1))
for i in range(7):
    drevo(9.2+2.4*i,-22.1-.2*i,0.,wood.uniform(1.8,2.4))
gaj()
for d,s in ((-33.6,1),(-35.2,-1),(-40.2,1),(-45.6,-1),(-51.4,1),(-54.6,-1)):
    drevo(lane(d)+s*1.02,d,0.,wood.uniform(1.4,1.8),.9,linden,12)
gaj()
for x,d,h in yards:
    drevo(x,d,0.,h,1.05,linden,32,19,.66)
gaj()
for x,d,h in ((-7.2,-61.6,5.2),(7.4,-61.8,5.4),(-3.2,-63.6,4.4),(3.4,-63.8,4.6),(10.6,-57.4,5.4),(-10.4,-60.6,5.6),
              (13.6,-59.8,6.),(17.2,-56.8,5.8),(20.6,-59.4,6.2),(24.4,-57.6,6.),(11.2,-62.8,5.6),(16.6,-62.4,6.),
              (-13.6,-59.4,5.6),(-14.2,-64.2,6.),(-17.4,-62.,6.2),(-20.8,-65.6,6.),(-23.6,-68.,6.)):
    drevo(x,d,hrib(x,d)-.03,h,1.12,chestnut,48,22,.62)
gaj()


group('20  •  Ljudje in luči')
r = Random(404)
summer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
walks = [(centre[0]+radius*1.1*sqrt(r.random())*cos(a),centre[1]+radius*1.05*sqrt(r.random())*sin(a),0.02,r.choice((1,2,2,3)))
         for a in (r.uniform(0,2*pi) for _ in range(26))]
walks += [(4.4+r.uniform(-.5,1.6),2.3+r.uniform(-.6,.5),0.,2) for _ in range(4)]
for a,b,w in bridges:
    hump = .2 if w > 2 else .15
    for _ in range(9 if w > 2 else 5):
        t, o = r.uniform(.05,.95), r.uniform(-.34,.34)*(w-.5)
        walks.append((a[0]+(b[0]-a[0])*t+o,a[1]+(b[1]-a[1])*t,.02+hump*4*t*(1-t),r.choice((1,2,2))))
for i in range(5):
    u, k = r.uniform(-1.9,1.9), r.choice((2,4,6))
    walks.append((*c.point(u,-1.9+.19*k)[:2],.05*(k+1),r.choice((1,2))))
walks += [(r.uniform(-4.,5.),r.uniform(-12.6,-10.4),0.,r.choice((1,2,2,3))) for _ in range(12)]
walks += [(lane(d)+r.uniform(-.75,.75),d,.02,r.choice((1,2,2,3))) for d in (r.uniform(-60.,-13.) for _ in range(34))]
walks += [(x,far(x)+r.uniform(.5,2.),0.,2) for x in [r.uniform(-28.,-9.) for _ in range(14)]+[r.uniform(8.,28.) for _ in range(11)]]
walks += [(x,near(x)-r.uniform(.6,3.6),0.,2) for x in (r.uniform(-28.,-7.) for _ in range(14))]
walks += [(x,far(x)-.55,terrace,r.choice((1,2))) for x in (-4.,-3.2,2.4,3.1,11.4,-12.4,16.5)]
walks += [(r.uniform(9.,19.),r.uniform(-22.,-14.6),0.,r.choice((1,2,2,3))) for _ in range(22)]
strollers('Meščani',9,walks,summer,.36)

p = city_parts()
posts = [(x,far(x)+.36,0.,1.3) for x in (-9.6,-13.,-16.6,-20.,-24.,8.9,12.,15.,18.2,21.4,25.)]
posts += [(x,near(x)-.45,0.,1.3) for x in (-6.,-9.,-12.4,-16.,-20.,-24.5,5.8)]
posts += [(lane(d)+s*1.18,d,.02,1.8) for d,s in ((-13.4,-1),(-17.6,1),(-22.4,-1),(-29.,-1),(-34.6,1),(-40.8,-1),(-46.4,1),(-52.6,-1),(-57.6,1))]
posts += [(x,d,0.,1.2) for x,d in ((-2.7,2.6),(-1.6,6.2),(4.6,5.6),(6.3,1.4),(-6.3,.4),(-5.4,7.6),(12.,-17.4),(16.,-20.3),(8.6,-21.),(19.4,-22.3))]
posts += [(x,d,hrib(x,d),1.7) for x,d in ((-12.2,-58.2),(12.2,-56.4),(18.8,-57.6),(-16.,-60.4))]
for i,(x,d,z,k) in enumerate(posts):
    svetilka(p,x,d,z,1.12,1,.085)
    glows.append(((x,d,z+1.02),0. if i%5 == 3 else k))
for x,d,h in yards[:11]:
    svetilka(p,x+.75,d-.3,0.,1.5,1,.09)
    glows.append(((x+.75,d-.3,1.75),1.5))
p.draw('Luči',0,0,0)
for (x,d,z),power in glows:
    if power:
        lamp('Tromostovje • luč',xyz(x,d,z),34.*power,.1,'ffc47c')
for x,d in ((17.6,-35.4),(23.4,-35.8)):
    lamp('Stolnica • reflektor',xyz(x,d,.5),70.,.5,'ffd9a8',xyz(x,-30.,3.2))
for u,w,watts in ((-2.4,.3,60.),(2.4,.3,60.),(0.,3.6,26.)):
    x, d, z = c.point(u,-3.2,w)
    lamp('Cerkev • reflektor',xyz(x,d,z),watts,.5,'ffd9a8',xyz(*c.point(.4*u,0.,3.4)))
